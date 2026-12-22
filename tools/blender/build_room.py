"""Bangun kamar anak, bake lightmap (Cycles), ekspor GLB + SDF tabrakan.
python build_room.py <tex_dir> <out_dir> <lm_size> <samples> [--preview file.png] [--nobake]"""
import bpy, bmesh, sys, os, math, json, gzip, time, numpy as np
from mathutils import Vector, Matrix, Euler, noise as mnoise
TEX, OUT, LM, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
PREV = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None; NOBAKE = '--nobake' in sys.argv
os.makedirs(OUT, exist_ok=True); T0 = time.time(); log = lambda *a: print(f'[{time.time() - T0:.0f}s]', *a, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = np.random.default_rng(7)
X, Y, Z = 4.2, 3.4, 3.1; SUN = Vector((-.84, -.17, -.44)).normalized()
WY, WZ0, WZ1 = 1.55, .85, 2.65   # jendela di dinding +X
def lin(h): return tuple(((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
# nama: (albedo, normal, rough, metal, meter/tile, normalscale)
MATS = dict(floor=('floor', 'floor', .42, 0, 1.7), wall=('plaster', 'plaster', .85, 0, 1.4), wallpaper=('wallpaper', 'plaster', .8, 0, 2.4), fabric=('fabric', 'fabric', .95, 0, .34), knit=('knit', 'knit', .95, 0, .5),
  birch=('birch', 'birch', .5, 0, .9), walnut=('walnut', 'birch', .45, 0, .9), duvet=('duvet', 'fabric', .92, 0, 1.0), rug=('rug', 'rug', .97, 0, 1), posters=('posters', None, .35, 0, 1), books=('books', None, .55, 0, 1), blocks=('blocks', None, .5, 0, 1), globe=('globe', None, .25, 0, 1),
  gloss=(None, None, .22, 0, 1), matte=(None, None, .6, 0, 1), chrome=(None, None, .22, 1, 1), emit=(None, None, .6, 0, 1), glass=(None, None, .05, 0, 1), outside=('outside', None, 1, 0, 1))
mats = {}
for n, (alb, nor, ro, me, tile) in MATS.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = ro; p.inputs['Metallic'].default_value = me
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; src = vc.outputs[0]
    if alb:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEX}/{alb}_albedo.png'); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; nt.links.new(uv.outputs[0], t.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(vc.outputs[0], mx.inputs[7]); src = mx.outputs[2]
    nt.links.new(src, p.inputs['Base Color'])
    if n in ('emit', 'outside'): nt.links.new(src, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 3.0 if n == 'emit' else 1.6
    if n == 'glass': p.inputs['Transmission Weight'].default_value = 1; p.inputs['Alpha'].default_value = .08
    mats[n] = m
objs = []
def fin(me, mat, col, p=(0, 0, 0), rot=(0, 0, 0), smooth=True, ang=35, uv=None, sharp=True):
    """uv: None = proyeksi kotak skala meter; array per-loop = khusus"""
    n = len(me.loops)
    if uv is None:
        vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); ext = np.ptp(co, axis=0); L = int(np.argmax(ext)); co = co[vi]; t = MATS[mat][4]; uv = np.empty((n, 2)); o = R.uniform(0, 1, 2) if mat in ('birch', 'walnut', 'fabric', 'knit') else (0, 0)
        for f in me.polygons:
            a = int(np.argmax(np.abs(f.normal))); ax = [k for k in range(3) if k != a]
            if mat in ('wallpaper', 'wall') and 2 in ax: v = 2; u = ax[0]
            elif L in ax: v = L; u = ax[0] if ax[1] == L else ax[1]
            else: u, v = ax
            s = slice(f.loop_start, f.loop_start + f.loop_total); uv[s, 0] = co[s, u] / t + o[0]; uv[s, 1] = co[s, v] / t + o[1]
    lay = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c = np.ones((n, 4), np.float32); c[:, :3] = lin(col) if isinstance(col, str) else 1; ca.data.foreach_set('color', c.ravel())
    me.materials.append(mats[mat]); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    if smooth and sharp: me.set_sharp_from_angle(angle=math.radians(ang))
    o = bpy.data.objects.new(mat, me); o.location = p; o.rotation_euler = rot; bpy.context.collection.objects.link(o); objs.append(o); return o
def bm2(bm): me = bpy.data.meshes.new('m'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return me
def box(p, s, mat, col=None, bev=.004, rot=(0, 0, 0), seg=2, uvf=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(s) * .45), segments=seg, affect='EDGES', profile=.5)
    me = bm2(bm); return fin(me, mat, col, p, rot, uv=uvf(me) if uvf else None)
def cyl(p, r, h, mat, col=None, r2=None, rot=(0, 0, 0), seg=28, bev=.003):
    r2 = r if r2 is None else r2; b = min(bev, h * .4, r * .4); return lathe(p, [(0, 0), (r - b, 0), (r, b), (r2, h - b), (max(r2 - b, .0005), h), (0, h)], mat, col, rot, seg)
def lathe(p, prof, mat, col=None, rot=(0, 0, 0), seg=28, uvsph=False, ang=35, f=None):
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False); V = []; F = []; idx = []
    for r, z in prof:
        if r < 1e-6: idx.append([len(V)] * seg); V.append((0, 0, z))
        else: idx.append(list(range(len(V), len(V) + seg))); V += [(r * math.cos(q), r * math.sin(q), z) for q in a]
    for i in range(len(prof) - 1):
        for j in range(seg):
            k = (j + 1) % seg; q = [idx[i][j], idx[i][k], idx[i + 1][k], idx[i + 1][j]]; q = [v for n, v in enumerate(q) if v not in q[:n]]
            if len(q) > 2: F.append(q)
    if f: V = [f(v) for v in V]
    me = bpy.data.meshes.new('l'); me.from_pydata(V, [], F); me.update(); uv = None
    if uvsph:
        uv = []; zs = [v[2] for v in V]; z0, z1 = min(zs), max(zs)
        for pl in me.polygons:
            us = [(math.atan2(V[v][1], V[v][0]) / (2 * math.pi)) % 1 if abs(V[v][0]) + abs(V[v][1]) > 1e-6 else None for v in pl.vertices]; kn = [u for u in us if u is not None]; wr = max(kn) - min(kn) > .5; us = [((u + 1) if wr and u < .5 else u) if u is not None else np.mean([(q + 1) if wr and q < .5 else q for q in kn]) for u in us]
            uv += [(u, math.acos(np.clip(1 - 2 * (V[v][2] - z0) / (z1 - z0), -1, 1)) / math.pi) for u, v in zip(us, pl.vertices)]
    return fin(me, mat, col, p, rot, ang=ang, uv=uv)
def ball(p, r, mat, col=None, sc3=(1, 1, 1), rot=(0, 0, 0), n=16, amp=0, fr=3, uvsph=False):
    t = np.linspace(0, math.pi, n); f = None
    def f(v):
        k = 1 + (amp * mnoise.noise(Vector(v) * fr / r + Vector(p)) if amp else 0); return (v[0] * k * sc3[0], v[1] * k * sc3[1], v[2] * k * sc3[2])
    return lathe(p, [(r * math.sin(q) if 0 < i < n - 1 else 0, -r * math.cos(q)) for i, q in enumerate(t)], mat, col, rot, n * 2, uvsph, 180, f)
def sheet(P, mat, col=None, uv=None, tile=None, closed=False):
    P = np.asarray(P, float); r, c, _ = P.shape; F = [(i * c + j, i * c + (j + 1) % c, (i + 1) * c + (j + 1) % c, (i + 1) * c + j) for i in range(r - 1) for j in range(c if closed else c - 1)]
    me = bpy.data.meshes.new('s'); me.from_pydata(P.reshape(-1, 3).tolist(), [], F); me.update(); q = None
    if tile:
        du = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P.mean(0), axis=0), axis=1))]) if c > 1 else [0]; dv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, c // 2], axis=0), axis=1))]); q = []
        lu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[r // 2], axis=0), axis=1))]); step = lu[1] if c > 1 else 0
        for i in range(r - 1):
            for j in range(c if closed else c - 1): q += [(lu[j] / tile, dv[i] / tile), ((lu[j + 1] if j + 1 < c else lu[-1] + step) / tile, dv[i] / tile), ((lu[j + 1] if j + 1 < c else lu[-1] + step) / tile, dv[i + 1] / tile), (lu[j] / tile, dv[i + 1] / tile)]
    elif uv is not None: q = [uv[v] for f in F for v in f]
    return fin(me, mat, col, uv=q, ang=60)
def tube(pts, r, mat, col=None, seg=8, closed=False):
    pts = [Vector(p) for p in pts]; n = len(pts); rows = []; up = Vector((0, 0, 1))
    for i, p in enumerate(pts):
        t = (pts[(i + 1) % n if closed else min(i + 1, n - 1)] - pts[(i - 1) % n if closed else max(i - 1, 0)]).normalized(); a = t.cross(up if abs(t.z) < .95 else Vector((1, 0, 0))).normalized(); b = t.cross(a); rows.append([p + (a * math.cos(q) + b * math.sin(q)) * r for q in np.linspace(0, 2 * math.pi, seg, endpoint=False)])
    if closed: rows.append(rows[0])
    return sheet(rows, mat, col, closed=True)
def extr(poly, depth, mat, col, p, rot=(0, 0, 0), bev=.003):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -depth / 2, z)) for x, z in poly]); g = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[v for v in g['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bev: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6], offset=bev, segments=2, affect='EDGES')
    return fin(bm2(bm), mat, col, p, rot)
def quad(a, b, c, d, mat, col=None, uv=None, tile=None):
    A_, B_, D_ = Vector(a), Vector(b), Vector(d)   # selalu menghadap ke dalam kamar
    if (B_ - A_).cross(D_ - A_).dot(Vector((0, 0, 1.5)) - A_) < 0: a, b, c, d = d, c, b, a; uv = uv[::-1] if uv else None
    me = bpy.data.meshes.new('q'); me.from_pydata([a, b, c, d], [], [(0, 1, 2, 3)]); me.update(); return fin(me, mat, col, uv=uv, smooth=False)
WHITE, CREAM = 'f3f1ec', 'e9e2d3'

# ===== cangkang kamar =====
quad((-X, -Y, 0), (X, -Y, 0), (X, Y, 0), (-X, Y, 0), 'floor'); quad((-X, Y, Z), (X, Y, Z), (X, -Y, Z), (-X, -Y, Z), 'wall', 'f4f3ef')
PC = 'b9cdd3'
quad((X, Y, 0), (-X, Y, 0), (-X, Y, Z), (X, Y, Z)[:3], 'wallpaper'); quad((-X, Y, 0), (-X, -Y, 0), (-X, -Y, Z), (-X, Y, Z), 'wall', PC); quad((-X, -Y, 0), (X, -Y, 0), (X, -Y, Z), (-X, -Y, Z), 'wall', PC)
for y0, y1, z0, z1 in ((-Y, -WY, 0, Z), (WY, Y, 0, Z), (-WY, WY, 0, WZ0), (-WY, WY, WZ1, Z)): quad((X, y0, z0), (X, y1, z0), (X, y1, z1), (X, y0, z1), 'wall', PC)
D = .16   # tebal kusen
for a, b in (((X, -WY, WZ0), (X + D, -WY, WZ0)), ((X, WY, WZ0), (X + D, WY, WZ0))): quad((*a[:2], WZ0), (*b[:2], WZ0), (*b[:2], WZ1), (*a[:2], WZ1), 'matte', WHITE)
quad((X, -WY, WZ1), (X + D, -WY, WZ1), (X + D, WY, WZ1), (X, WY, WZ1), 'matte', WHITE)
box((X - .03, 0, WZ0 - .015), (.36, 2 * WY + .16, .035), 'matte', WHITE, .008)
for y in (-WY + .03, -WY / 3, WY / 3, WY - .03): box((X + .1, y, (WZ0 + WZ1) / 2), (.05, .06, WZ1 - WZ0), 'matte', WHITE)
for z in (WZ0 + .03, WZ0 + 1.25, WZ1 - .03): box((X + .1, 0, z), (.046, 2 * WY, .055), 'matte', WHITE)
for y, w in ((-WY - .05, .1), (WY + .05, .1)): box((X - .008, y, (WZ0 + WZ1) / 2), (.02, w, WZ1 - WZ0 + .2), 'matte', WHITE)
box((X - .008, 0, WZ1 + .06), (.024, 2 * WY + .24, .12), 'matte', WHITE)
quad((X + .1, -WY, WZ0), (X + .1, WY, WZ0), (X + .1, WY, WZ1), (X + .1, -WY, WZ1), 'glass', 'ffffff')
a = np.linspace(-1.0, 1.0, 13); sheet([[(X + 1.2 + 4 * math.cos(q) * .6, 7 * math.sin(q) * 1.1, z) for q in a] for z in (-1.8, 5.2)], 'outside', uv=[(i / 12, j) for j in (0, 1) for i in range(13)])
# panel kayu bawah + lis
def wains(p0, p1, nrm, skip=()):
    p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); d = (p1 - p0) / L; n = int(L / .14); w = L / n; ang = math.atan2(d[1], d[0]); nr = np.array(nrm)
    for i in range(n):
        c = p0 + d * (i + .5) * w; t = (i + .5) * w
        if any(a < t < b for a, b in skip): continue
        box((*(c + nr * .006), .5), (w - .002, .018, .82), 'matte', WHITE, .004, (0, 0, ang), 1)
    for a, b in ([(0, L)] if not skip else [(0, skip[0][0]), (skip[0][1], L)]):
        if b - a < .05: continue
        c = p0 + d * (a + b) / 2; box((*(c + nr * .012), .07), (b - a, .032, .14), 'matte', WHITE, .006, (0, 0, ang)); box((*(c + nr * .016), .925), (b - a, .044, .035), 'matte', WHITE, .008, (0, 0, ang))
wains((-X, Y), (-X, -Y), (1, 0)); wains((-X, -Y), (X, -Y), (0, 1), [(.55, 1.6)]); wains((X, -Y), (X, Y), (-1, 0)); box((0, Y - .012, .07), (2 * X, .03, .14), 'matte', WHITE, .006)
for p, s in (((0, Y - .03, Z - .04), (2 * X, .07, .08)), ((0, -Y + .03, Z - .04), (2 * X, .07, .08)), ((-X + .03, 0, Z - .04), (.07, 2 * Y, .08)), ((X - .03, 0, Z - .04), (.07, 2 * Y, .08))): box(p, s, 'matte', WHITE, .02)
# pintu
dx = -3.12; box((dx, -Y + .02, 1.05), (.92, .045, 2.1), 'matte', 'ece8df', .006)
for z, h in ((.5, .7), (1.45, .95)):
    for q in (-.2, .2): box((dx + q, -Y + .045, z), (.3, .012, h), 'matte', WHITE, .006)
for q in (-.51, .51): box((dx + q, -Y + .02, 1.08), (.09, .07, 2.18), 'matte', WHITE)
box((dx, -Y + .02, 2.17), (1.12, .07, .1), 'matte', WHITE); cyl((dx + .37, -Y + .04, 1.0), .012, .06, 'chrome', 'c9c4b8', rot=(-math.pi / 2, 0, 0)); box((dx + .32, -Y + .1, 1.0), (.12, .018, .02), 'chrome', 'c9c4b8', .006)
box((-2.2, -Y + .006, 1.15), (.08, .012, .12), 'matte', WHITE)

# ===== tempat tidur =====
bx, by = -3.48, 2.26; W2, L2 = .6, 1.04
for sx in (-1, 1):
    for sy in (-1, 1): box((bx + sx * (W2 - .035), by + sy * (L2 + .02), .25 if sy < 0 else .52), (.07, .07, .5 if sy < 0 else 1.04), 'birch', None, .012)
    box((bx + sx * (W2 - .02), by, .36), (.035, 2 * L2, .15), 'birch', None, .008)
box((bx, by + L2 + .02, .72), (2 * W2 - .1, .035, .5), 'birch', None, .012); box((bx, by - L2 - .02, .36), (2 * W2 - .1, .035, .2), 'birch', None, .008)
for i in range(9): box((bx, by - .95 + i * .238, .33), (2 * W2 - .06, .08, .02), 'birch', None, .003, seg=1)
box((bx, by, .47), (2 * W2 - .08, 2 * L2 - .03, .2), 'fabric', 'e6e1d6', .05, seg=4)
def pillow(p, s, mat, col, rot):
    n = 26; u = np.linspace(-1, 1, n); G = []
    for sg in (1, -1):
        g = []
        for v in u:
            row = []
            for q in u:
                e = max(0, (1 - abs(q) ** 3.2) * (1 - abs(v) ** 3.2)) ** .42; pin = 1 - .07 * (1 - e); w = .10 * mnoise.noise(Vector((q * 2.4, v * 2.4, sg + p[0]))) * e
                row.append((q * s[0] * pin, v * s[1] * pin, sg * s[2] * (e + w)))
            g.append(row if sg > 0 else row[::-1])
        o = sheet(g, mat, col, tile=MATS[mat][4]); o.location = p; o.rotation_euler = rot
pillow((bx - .02, by + .74, .655), (.36, .24, .09), 'fabric', 'f1eee6', (.22, 0, .03)); pillow((bx + .16, by + .5, .67), (.19, .19, .075), 'knit', 'e0a94a', (.55, .1, -.25))
# selimut: simulasi kain
def cloth():
    n = 74; bpy.ops.mesh.primitive_grid_add(x_subdivisions=n, y_subdivisions=n, size=1, location=(bx + .06, by - .42, .72)); o = bpy.context.object; o.scale = (1.62, 1.5, 1); o.rotation_euler = (0, 0, .05); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for v in o.data.vertices: v.co.z += .035 * mnoise.noise(v.co * 3.1) + .02 * mnoise.noise(v.co * 7)
    cs = []
    for p, s in (((bx, by, .47), (2 * W2 - .06, 2 * L2 - .02, .21)), ((bx, by, .36), (2 * W2 + .03, 2 * L2 + .02, .15)), ((bx, by, -.05), (4, 4, .1))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=p); q = bpy.context.object; q.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.03, segments=3, affect='EDGES'); bm.to_mesh(q.data); bm.free(); m = q.modifiers.new('c', 'COLLISION'); q.collision.thickness_outer = .012; q.collision.cloth_friction = 25; cs.append(q)
    m = o.modifiers.new('cl', 'CLOTH'); s = m.settings; s.quality = 6; s.mass = .5; s.bending_stiffness = 2.5; s.tension_stiffness = 14; s.compression_stiffness = 10; s.shear_stiffness = 5; s.air_damping = 2; m.collision_settings.distance_min = .01; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .008; m.point_cache.frame_end = 55
    for f in range(1, 56): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
    vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); rest = np.array([v.co[:] for v in o.data.vertices])[:, :2][vi]
    for q in cs + [o]: bpy.data.objects.remove(q)
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    w = fin(me, 'duvet', None, uv=rest * .95 + .5, ang=180); md = w.modifiers.new('s', 'SOLIDIFY'); md.thickness = .022; md.offset = 1; sc.frame_set(1)
cloth(); log('kain ok')
# ===== nakas + lampu =====
nx, ny = -2.55, 3.1
box((nx, ny, .5), (.46, .42, .03), 'birch', None, .008)
for q in (-.21, .21): box((nx + q, ny, .29), (.025, .4, .42), 'birch', None, .004)
box((nx, ny, .1), (.44, .4, .025), 'birch'); box((nx, ny - .19, .4), (.39, .02, .15), 'matte', '5e8aa0', .006); ball((nx, ny - .212, .4), .014, 'chrome', 'd8b36a', n=8); box((nx, ny + .19, .29), (.42, .01, .4), 'birch')
lathe((nx + .06, ny + .05, .515), [(0, 0), (.075, 0), (.08, .008), (.03, .022), (.05, .07), (.062, .11), (.04, .17), (.012, .2), (.012, .27), (0, .27)], 'gloss', 'dfe6e4')
lathe((nx + .06, ny + .05, .74), [(.13, 0), (.085, .17), (.083, .17), (.128, 0)], 'emit', 'ffdba6')
box((nx - .12, ny - .06, .53), (.14, .19, .028), 'gloss', 'a63d40', .003, (0, 0, .25)); box((nx - .11, ny - .06, .556), (.13, .18, .022), 'gloss', '2d5d7b', .003, (0, 0, -.1))
# ===== meja belajar =====
ex, ey = 3.8, -2.45; box((ex, ey, .745), (.72, 1.6, .035), 'birch', None, .008)
for sx in (-.31, .31):
    for sy in (-.74, .74): box((ex + sx, ey + sy, .365), (.05, .05, .73), 'matte', WHITE, .006)
box((ex + .31, ey, .65), (.02, 1.44, .14), 'matte', WHITE); box((ex, ey - .5, .64), (.6, .42, .16), 'matte', WHITE); box((ex - .305, ey - .5, .64), (.02, .39, .13), 'matte', 'e0a94a', .006); ball((ex - .325, ey - .5, .64), .014, 'chrome', 'd8b36a', n=8)
lathe((ex + .12, ey + .5, .763), [(0, 0), (.09, 0), (.09, .012), (.02, .02), (.015, .06), (0, .06)], 'walnut'); ball((ex + .12, ey + .5, .96), .125, 'globe', None, rot=(.41, 0, .6), n=20, uvsph=True)
tube([(ex + .12 + .145 * math.sin(t) * .92, ey + .5 + .145 * math.sin(t) * .4, .96 - .145 * math.cos(t)) for t in np.linspace(-.1, math.pi + .1, 18)], .006, 'chrome', 'd8b36a')
box((ex - .02, ey - .1, .772), (.24, .34, .014), 'chrome', '9aa0a6', .005); box((ex + .15, ey - .1, .885), (.012, .34, .225), 'chrome', '9aa0a6', .005, (0, .28, 0)); box((ex + .142, ey - .1, .885), (.004, .315, .2), 'gloss', '10151c', .001, (0, .28, 0)); box((ex - .05, ey - .1, .7805), (.1, .29, .003), 'matte', '20242a', .001)
lathe((ex + .2, ey - .62, .763), [(0, .004), (.036, .004), (.036, .1), (.04, .1), (.04, 0), (0, 0)][::-1], 'gloss', '3f7d8c')
for i in range(7): t = R.uniform(-.22, .22, 2); cyl((ex + .2 + t[0] * .04, ey - .62 + t[1] * .04, .77), .0036, .17, 'gloss', ['c8553d', '2f6690', 'e0a030', '4f8a5b', '7a5c99', 'f0e6d0', 'd9713c'][i], rot=(t[1], t[0], 0), seg=6)
lathe((ex + .18, ey - .4, .763), [(0, 0), (.075, 0), (.075, .015), (.012, .02), (0, .02)], 'gloss', 'c8453a'); tube([(ex + .18, ey - .4, .78), (ex + .24, ey - .4, 1.0), (ex + .1, ey - .38, 1.2)], .008, 'gloss', 'c8453a'); lathe((ex + .06, ey - .375, 1.14), [(.075, 0), (.05, .05), (.02, .09), (0, .095)], 'gloss', 'c8453a', (.15, .5, 0))
# kursi
kx, ky = 3.0, -2.35; box((kx, ky, .44), (.4, .4, .03), 'gloss', '5e8aa0', .014, (0, 0, .25), 4)
for a in (0, 1):
    for b in (0, 1): q = Matrix.Rotation(.25, 3, 'Z') @ Vector(((a - .5) * .32, (b - .5) * .32, 0)); cyl((kx + q.x * 1.12, ky + q.y * 1.12, 0), .012, .435, 'birch', None, .016, rot=(q.y * .35, -q.x * .35, 0), seg=12)
q = Matrix.Rotation(.25, 3, 'Z') @ Vector((-.19, 0, 0)); box((kx + q.x, ky + q.y, .72), (.025, .38, .24), 'gloss', '5e8aa0', .012, (0, -.12, .25), 4)
for b in (-.13, .13): q = Matrix.Rotation(.25, 3, 'Z') @ Vector((-.185, b, 0)); cyl((kx + q.x, ky + q.y, .45), .009, .2, 'chrome', 'b9bdc1', seg=10)
# ===== rak buku =====
def book(p, th, h, dp, i, rot=(0, 0, 0)):
    def uvf(me):
        uv = np.empty((len(me.loops), 2)); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); co = np.array([v.co[:] for v in me.vertices])[vi]
        for f in me.polygons:
            s = slice(f.loop_start, f.loop_start + f.loop_total)
            if f.normal.y > .7: uv[s, 0] = (i + .04 + .92 * (.5 - co[s, 0] / th)) / 16; uv[s, 1] = .5 + co[s, 2] / h
            elif abs(f.normal.z) > .7 or f.normal.y < -.7: uv[s] = ((4 + .04) / 16, .12)
            else: uv[s] = ((i + .03) / 16, .12)
        return uv
    return box(p, (th, dp, h), 'books', None, .0015, rot, 1, uvf)
def books(x0, x1, y, z, hmax):
    x = x0
    while x < x1 - .02:
        th = R.uniform(.018, .042); h = min(R.uniform(.17, .27), hmax); lean = 0
        if x + th > x1: break
        book((x + th / 2, y - R.uniform(0, .015), z + h / 2), th - .001, h, R.uniform(.15, .2), int(R.integers(0, 16))); x += th
sx0, sx1, sy = -1.95, -.05, -Y + .2; sw = (sx1 - sx0)
for q in range(4): box((sx0 + sw * q / 3, sy, 1.0), (.025, .34, 2.0), 'matte', WHITE, .003)
zs = [.06, .46, .86, 1.24, 1.62, 1.99]
for z in zs: box(((sx0 + sx1) / 2, sy, z), (sw, .34, .025), 'matte', WHITE, .003)
box(((sx0 + sx1) / 2, sy - .165, 1.0), (sw, .008, 1.96), 'matte', 'dfe5e4', 0)
cell = lambda i, j: (sx0 + sw * i / 3 + .02, sx0 + sw * (i + 1) / 3 - .02, sy + .02, zs[j] + .0135)
for i, j, a, b in ((0, 1, 0, 1), (1, 1, 0, .55), (0, 3, 0, .8), (1, 2, .3, 1), (2, 3, 0, 1), (2, 1, .35, 1), (1, 4, 0, .7), (2, 4, .4, 1), (0, 2, 0, .4)): c = cell(i, j); w = c[1] - c[0]; books(c[0] + w * a, c[0] + w * b, c[2], c[3], .33)
for i, col in ((0, 'e0a94a'), (1, '5e8aa0'), (2, 'c0665a')):
    c = cell(i, 0); m = (c[0] + c[1]) / 2; w = (c[1] - c[0]) * .9
    for s in ((w, .012, .26, 0, .14), (w, .012, .26, 0, -.14), (.012, .28, .26, w / 2, 0), (.012, .28, .26, -w / 2, 0)): box((m + s[3], sy + s[4], .075 + s[2] / 2), s[:3], 'fabric', col, .005)
    ball((m - .1, sy, .3), .1, 'gloss', ['c8453a', '4f8a5b', '2f6690'][i], n=10); ball((m + .11, sy + .02, .29), .085, 'gloss', ['2f6690', 'e0a030', 'c8453a'][i], n=10)
# ===== lemari =====
lx = 1.65; box((lx, -Y + .3, 1.1), (1.3, .58, 2.16), 'birch', None, .008); box((lx, -Y + .3, 2.2), (1.36, .62, .04), 'birch', None, .01)
for q in (-1, 1): box((lx + q * .322, -Y + .6, 1.14), (.625, .02, 1.98), 'matte', 'dfe5e4' if q > 0 else 'dfe5e4', .006); box((lx + q * .322, -Y + .612, 1.14), (.47, .012, 1.78), 'matte', 'eef0ee', .008); box((lx + q * .06, -Y + .635, 1.1), (.014, .02, .2), 'chrome', 'd8b36a', .005)
for i, (w, h, col) in enumerate(((.5, .24, 'c9a77a'), (.38, .18, '7f97a3'))): box((lx - .25 + i * .55, -Y + .3, 2.22 + h / 2), (w, .4, h), 'matte', col, .006, (0, 0, .08 * (i * 2 - 1)))
# ===== karpet =====
rc, ra = (.05, -.15), .1; n = 33; u = np.linspace(-1, 1, n); P = []; UV = []
for v in u:
    row = []
    for q in u: x, y = q * 1.4, v * 1.05; row.append((rc[0] + x * math.cos(ra) - y * math.sin(ra), rc[1] + x * math.sin(ra) + y * math.cos(ra), .012 + .0015 * mnoise.noise(Vector((x * 3, y * 3, 0))))); UV.append((q * .5 + .5, v * .5 + .5))
    P.append(row)
sheet(P, 'rug', uv=UV); e = [P[0][i] for i in range(n)] + [P[i][-1] for i in range(1, n)] + [P[-1][i] for i in range(n - 2, -1, -1)] + [P[i][0] for i in range(n - 2, 0, -1)]; tube([(p[0], p[1], .007) for p in e], .0075, 'fabric', '2f4858', 6, True)
RUN = Matrix.Rotation(ra, 3, 'Z') @ Vector(((1020 / 2048 - .5) * 2.8, (.5 - 1367 / 1536) * 2.1, 0))
# ===== balok huruf & kastil =====
def cube(p, s, i, rz):
    def uvf(me):
        uv = np.empty((len(me.loops), 2)); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); co = np.array([v.co[:] for v in me.vertices])[vi]
        for k, f in enumerate(me.polygons):
            a = int(np.argmax(np.abs(f.normal))); ax = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[a]; c = (i + a * 5 + (3 if f.normal[a] > 0 else 0)) % 16; sg = f.normal[a] * (1 if a != 1 else -1); l = slice(f.loop_start, f.loop_start + f.loop_total)
            uv[l, 0] = (c % 4 + .5 + np.clip(co[l, ax[0]] / s * (1 if sg > 0 else -1), -.49, .49)) / 4; uv[l, 1] = 1 - (c // 4 + .5 - np.clip(co[l, ax[1]] / s, -.49, .49)) / 4
        return uv
    box(p, (s,) * 3, 'blocks', None, .006, (0, 0, rz), 2, uvf)
S_ = .115
for i, (x, y, z, r) in enumerate([(-1.75, .55, 0, .3), (-1.61, .62, 0, .1), (-1.68, .58, 1, .5), (-1.35, .9, 0, -.4), (1.75, -.2, 0, .7), (1.95, .1, 0, .2), (1.86, -.02, 0, 1.1), (1.88, .0, 1, .2), (1.87, 0, 2, .6), (-.9, 1.55, 0, .3), (2.2, -1.1, 0, .9)]): cube((x, y, S_ / 2 + z * S_), S_, i * 3, r)
def castle(cx, cy, rz):
    M_ = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(rz, 4, 'Z'); g = lambda x, y, z: tuple(M_ @ Vector((x, y, z))); cs = ['c8553d', '2f6690', 'e0a030', '4f8a5b', 'efe4cd', 'd9713c']
    def arch(x, y, z, w, h, d, col, r=0): t = np.linspace(0, math.pi, 15); ri = w * .34; extr([(-w / 2, 0), (-ri, 0)] + [(-ri * math.cos(q), h * .42 + ri * math.sin(q)) for q in t] + [(ri, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], d, 'birch', col, g(x, y, z), (0, 0, rz + r))
    bk = lambda x, y, z, s, col, r=0, mt='birch': box(g(x, y, z + s[2] / 2), s, mt, col, .006, (0, 0, rz + r))
    arch(0, 0, 0, .78, .5, .16, 'e9d3ad'); bk(0, 0, .5, (.9, .18, .07), cs[1])
    for s in (-1, 1):
        for k in range(4): bk(s * .56, 0, k * .16, (.18, .18, .158), [cs[0], 'e9d3ad', cs[3], 'e9d3ad'][k], R.uniform(-.06, .06))
        bk(s * .56, 0, .64, (.24, .24, .045), cs[2]); lathe(g(s * .56, 0, .685), [(0, 0), (.115, 0), (.11, .01), (.004, .25), (0, .25)], 'gloss', cs[0], seg=32)
        for k in range(3): cyl(g(s * .3, .5 + k * .0, k * .15), .065, .149, 'birch', [cs[1], 'e9d3ad', cs[5]][k])
        bk(s * .3, .5, .45, (.17, .17, .04), 'e9d3ad'); lathe(g(s * .3, .5, .49), [(0, 0), (.08, 0), (.003, .17), (0, .17)], 'gloss', cs[1])
        bk(s * .52, .26, 0, (.12, .32, .24), 'e9d3ad'); 
        for k in range(3): bk(s * .52, .15 + k * .11, .24, (.12, .05, .05), cs[2])
    arch(0, .5, 0, .42, .3, .13, cs[3]); bk(0, .5, .3, (.44, .13, .06), 'e9d3ad'); arch(0, 0, .57, .4, .26, .15, cs[0]); extr([(-.24, 0), (.24, 0), (0, .19)], .16, 'birch', cs[3], g(0, 0, .83), (0, 0, rz))
castle(1.35, 2.05, -.32)
# ===== rel & kereta =====
tx, ty = -2.75, -1.45; RL, RR = .52, .5
def rail(t):
    s = (t % 1) * (4 * RL + 2 * math.pi * RR); L = 2 * RL; c = math.pi * RR
    if s < L: return (tx - RL + s, ty - RR, 0.)
    s -= L
    if s < c: a = -math.pi / 2 + s / RR; return (tx + RL + RR * math.cos(a), ty + RR * math.sin(a), a + math.pi / 2)
    s -= c
    if s < L: return (tx + RL - s, ty + RR, math.pi)
    s -= L; a = math.pi / 2 + s / RR; return (tx - RL + RR * math.cos(a), ty + RR * math.sin(a), a + math.pi / 2)
prof = [(-.045, 0), (-.045, .012), (-.03, .012), (-.03, .008), (-.02, .008), (-.02, .012), (.02, .012), (.02, .008), (.03, .008), (.03, .012), (.045, .012), (.045, 0)]; rows = []
for i in range(97): x, y, a = rail(i / 96); rows.append([(x + w * math.sin(a), y - w * math.cos(a), h + .001) for w, h in prof])
sheet(rows, 'birch', None, tile=.9)
for k, col in enumerate(('c8453a', '2f6690', '4f8a5b', 'e0a030')):
    x, y, a = rail(.19 - k * .037); r = (0, 0, a); g = lambda u, w, z: (x + u * math.cos(a) - w * math.sin(a), y + u * math.sin(a) + w * math.cos(a), z)
    box(g(0, 0, .035), (.15, .062, .02), 'gloss', '2a2d31', .004, r)
    for u in (-.05, .05):
        for w in (-.031, .031): cyl(g(u, w - .005 * math.copysign(1, 1), .024), .016, .01, 'gloss', 'e0a030' if k else '1d1f22', rot=(-math.pi / 2, 0, a), seg=16)
    if k == 0: box(g(-.04, 0, .085), (.065, .062, .08), 'gloss', col, .006, r); box(g(-.04, 0, .13), (.08, .074, .012), 'gloss', '2a2d31', .004, r); lathe(g(-.01, 0, .078), [(0, 0), (.028, 0), (.028, .08), (0, .084)], 'gloss', col, (0, math.pi / 2, a)); cyl(g(.05, 0, .1), .009, .04, 'gloss', '2a2d31', .014)
    else: box(g(0, 0, .075), (.14, .064, .06), 'gloss', col, .006, r); box(g(0, 0, .109), (.146, .07, .01), 'gloss', 'efe4cd', .004, r)
# ===== tenda teepee =====
qx, qy = 3.05, 2.35; H = 1.75; hb = .72; ap = Vector((qx, qy, H)); cr = [Vector((qx + a * hb, qy + b * hb, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for i, p in enumerate(cr): d = (ap - p); tube([p, p + d * 1.2], .014, 'birch', None, 10)
def side(a, b, cut=None):
    n = 21; rows = []
    for k in range(n):
        t = k / (n - 1) * .93; l = a.lerp(ap, t); r = b.lerp(ap, t); row = []
        for u in np.linspace(0, 1, 21): sag = -.05 * math.sin(math.pi * u) * math.sin(math.pi * min(1, t + .15)); m = (a + b) / 2 - Vector((qx, qy, 0)); m.normalize(); p = l.lerp(r, u) + m * (sag + .008 * math.sin(u * 26 + k * .4) * (1 - t)); p.z = max(p.z, .01); row.append(p)
        rows.append(row)
    if not cut: sheet(rows, 'fabric', 'ece4d4', tile=.34); return
    for s in (0, 1):   # bukaan
        R2 = [];
        for k, row in enumerate(rows): f = k / (n - 1); e = .5 - .40 * max(0, 1 - f * 1.35) ** .8; seg = np.linspace(0, e, 9) if s == 0 else np.linspace(1 - e, 1, 9); a0, b0 = row[0], row[-1]; R2.append([a0.lerp(b0, q) + Vector((-1, 0, 0)) * (.015 * math.sin(q * 60) * (1 - f)) for q in seg])
        sheet(R2, 'fabric', 'ece4d4', tile=.34)
side(cr[0], cr[1]); side(cr[1], cr[2]); side(cr[2], cr[3]); side(cr[3], cr[0], True); box((qx, qy, .03), (1.2, 1.2, .05), 'fabric', '7f97a3', .02); pillow((qx + .3, qy + .2, .13), (.2, .2, .07), 'knit', 'c0665a', (0, 0, .5))
# ===== beanbag + beruang =====
gx, gy = -3.35, .25; ball((gx, gy, .27), .42, 'fabric', '6f93a0', (1, 1, .68), n=26, amp=.10, fr=2.2)
def bear(p, s, rz):
    M_ = Matrix.Translation(p) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4); g = lambda *v: tuple(M_ @ Vector(v)); c1, c2 = 'a87545', 'd9b98c'; e = lambda v, r, k=(1, 1, 1), c=c1, m='knit', a=.03: ball(g(*v), r * s, m, c, k, (0, 0, rz), 12, a, 5)
    e((0, 0, .17), .15, (1, .88, 1.08)); e((0, -.07, .16), .11, (.95, .75, 1.05), c2); e((0, -.02, .4), .115, (1.05, .95, .95)); e((0, -.115, .375), .05, (1.1, .9, .8), c2); e((0, -.16, .392), .015, (1.2, .8, .9), '2a1c14', 'gloss', 0)
    for q in (-1, 1): e((q * .095, 0, .49), .042, (1, .6, 1)); e((q * .042, -.118, .425), .011, (1, 1, 1), '15100c', 'gloss', 0); e((q * .165, -.06, .22), .055, (.8, 1, 1.7)); e((q * .1, -.19, .06), .062, (.95, 1.75, .95)); e((q * .1, -.3, .07), .05, (1, .45, 1.15), c2)
    e((0, -.1, .285), .035, (1.6, .5, .8), 'c0453a', 'fabric', 0)
bear((gx + .02, gy - .02, .47), .95, 1.15)
# ===== peti mainan, bola, roket, mobil, cincin =====
hx, hy = 3.85, .65; box((hx, hy, .22), (.46, .95, .4), 'birch', None, .008); box((hx, hy, .435), (.5, 1.0, .035), 'matte', '5e8aa0', .01)
for q in (-.2, .2): box((hx - .235, hy + q, .24), (.015, .28, .24), 'matte', 'e9d3ad', .006)
pillow((hx, hy + .15, .5), (.2, .2, .06), 'knit', 'dfe5e4', (0, 0, .2))
def beach(p, r):
    for k, col in enumerate(('c8453a', WHITE, '2f6690', WHITE, 'e0a030', WHITE)):
        a = np.linspace(k * math.pi / 3, (k + 1) * math.pi / 3, 7); th = np.linspace(.001, math.pi - .001, 19); o = sheet([[(r * math.sin(t) * math.cos(q), r * math.sin(t) * math.sin(q), -r * math.cos(t)) for q in a] for t in th], 'gloss', col); o.location = p; o.rotation_euler = (.5, .3, .2)
beach((2.35, .95, .17), .17); ball((2.05, -2.0, .09), .09, 'gloss', 'e0a030', n=14)
rx, ry = -1.05, 2.95; lathe((rx, ry, .16), [(0, 0), (.09, 0), (.1, .03), (.15, .2), (.17, .42), (.155, .62), (.125, .75)], 'gloss', WHITE, seg=36); lathe((rx, ry, .91), [(.125, 0), (.08, .13), (.025, .22), (0, .235)], 'gloss', 'c8453a', seg=36); lathe((rx, ry, .7), [(.1475, -.02), (.147, .0), (.143, .025), (.139, .05), (.135, .05), (.14, -.02)], 'gloss', '2f6690', seg=36); lathe((rx, ry, .06), [(.05, 0), (.085, .0), (.07, .1), (0, .1)], 'chrome', '8d9298')
ball((rx, ry - .155, .55), .055, 'chrome', 'c9c4b8', (1, .35, 1)); ball((rx, ry - .168, .55), .04, 'gloss', '7fc4e0', (1, .4, 1))
for k in range(4): a = k * math.pi / 2 + .785; extr([(.1, .1), (.25, -.16), (.27, -.16), (.27, -.02), (.16, .3)], .022, 'gloss', 'c8453a', (rx, ry, .16), (0, 0, a), .006)
def car(p, rz, col, s=1.):
    M_ = Matrix.Translation(p) @ Matrix.Rotation(rz, 4, 'Z'); g = lambda x, y, z: tuple(M_ @ Vector((x * s, y * s, z * s)))
    pr = [(-.17, .035), (-.175, .07), (-.16, .095), (-.09, .1), (-.055, .145), (.045, .147), (.09, .1), (.165, .085), (.178, .06), (.172, .035)]; extr([(a * s, b * s) for a, b in pr], .15 * s, 'gloss', col, g(0, 0, 0), (0, 0, rz), .009 * s); extr([(a * s, b * s) for a, b in [(-.075, .1), (-.05, .138), (.04, .14), (.075, .1)]], .153 * s, 'gloss', '11161d', g(0, 0, 0), (0, 0, rz), .001)
    for a in (-.105, .105):
        for b in (-1, 1): cyl(g(a, b * .075 + .014, .036), .036 * s, .028 * s, 'matte', '1b1c1f', rot=(math.pi / 2, 0, rz), seg=20, bev=.005); cyl(g(a, b * .075 + (.0155 if b > 0 else -.0005), .036), .019 * s, .031 * s, 'chrome', 'c9ccd0', rot=(math.pi / 2, 0, rz), seg=14)
car((.35, .55, .013), .5, 'c8453a'); car((2.75, -.75, 0), 2.2, '3f7d58', 1.15)
for k, col in enumerate(('c8453a', 'd9713c', 'e0a030', '4f8a5b', '2f6690')): r = .1 - k * .013; tube([((-.62) + r * .68 * math.cos(t), -2.05 + r * .68 * math.sin(t), .03 + k * .042) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)], .024 - k * .0012, 'gloss', col, 10, True)
cyl((-.62, -2.05, 0), .012, .25, 'birch')
# ===== rak dinding =====
for z, y in ((1.42, -.95), (1.85, -1.35)): box((-X + .11, y, z), (.2, .95, .025), 'birch', None, .005)
for i in range(3): box((-X + .012, -1.0 + 0 * i, 1.38), (.02, .05, .08), 'chrome', '9aa0a6')
car((-X + .12, -.72, 1.433), 1.4, '2f6690', .62); car((-X + .12, -1.1, 1.433), 1.75, 'e0a030', .62)
for i in range(7): b = book((-X + .11, -1.72 + i * .034, 1.863 + .1), .03, .2 + .02 * (i % 3), .15, (i * 5) % 16, (0, 0, -math.pi / 2))
bear((-X + .12, -1.12, 1.863), .5, 1.57)
# ===== poster & jam =====
def poster(c, w, h, i, ax, sg):
    u0, v0 = (i % 2) * .5, .5 - (i // 2) * .5; e = .004; uv = [(u0 + e, v0 + e), (u0 + .5 - e, v0 + e), (u0 + .5 - e, v0 + .5 - e), (u0 + e, v0 + .5 - e)]; c = Vector(c); r = Vector((1, 0, 0)) * sg if ax == 'x' else Vector((0, 1, 0)) * sg; up = Vector((0, 0, 1)); n = r.cross(up); f = c + n * .017
    quad(*[tuple(f + r * a * w / 2 + up * b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'posters', uv=uv); s = (w + .04, .025, h + .04) if ax == 'x' else (.025, w + .04, h + .04); box(tuple(c), s, 'walnut' if i % 2 else 'matte', None if i % 2 else WHITE, .003)
poster((-.05, Y - .015, 1.72), .8, .8, 1, 'x', 1); poster((-3.45, Y - .015, 1.85), .62, .62, 3, 'x', 1); poster((-X + .015, 1.2, 1.75), .75, .75, 0, 'y', 1); poster((-X + .015, 2.25, 1.8), .6, .6, 2, 'y', 1)
cyl((.55, -Y, 2.35), .17, .035, 'gloss', 'c8453a', rot=(-math.pi / 2, 0, 0), seg=40, bev=.01); cyl((.55, -Y + .02, 2.35), .148, .018, 'matte', WHITE, rot=(-math.pi / 2, 0, 0), seg=40)
for k in range(12): a = k * math.pi / 6; box((.55 + .125 * math.sin(a), -Y + .04, 2.35 + .125 * math.cos(a)), (.008, .003, .022), 'matte', '26323a', 0, (0, a, 0))
for a, l in ((1.0, .07), (-1.35, .105)): box((.55 + l / 2 * math.sin(a), -Y + .043, 2.35 + l / 2 * math.cos(a)), (.009, .004, l), 'matte', '26323a', 0, (0, a, 0))
# ===== lampu gantung, planet gantung, lampu tali =====
tube([(.1, .1, Z), (.1, .1, 2.72)], .004, 'matte', '26323a', 6); lathe((.1, .1, Z - .03), [(0, 0), (.05, 0), (.05, .03)], 'matte', WHITE)
t = np.linspace(.12, math.pi - .12, 41); lathe((.1, .1, 2.46), [((.27 + (.006 if i % 2 else 0)) * math.sin(q), .25 * math.cos(q)) for i, q in enumerate(t)], 'emit', 'fff0d8', seg=40, ang=10)
for x, y, z, r, col in ((-1.5, 1.3, 2.35, .1, 'c1553a'), (-1.05, 1.75, 2.1, .075, '3f86c9'), (-.75, 1.2, 2.3, .06, 'a49a8e'), (-1.95, 1.8, 2.2, .15, 'c99a6b'), (-1.45, 2.3, 2.45, .12, 'dcc080'), (-.65, 2.2, 2.2, .085, '8fd0d8')):
    ball((x, y, z), r, 'matte', col, n=18, amp=.01); tube([(x, y, z + r), (x, y, Z)], .0022, 'matte', 'd8d8d4', 5)
    if col == 'dcc080': o = lathe((x, y, z), [(.15, 0), (.21, 0), (.21, .004), (.15, .004), (.15, 0)], 'matte', 'e8d7a0', (.35, .2, 0), 40)
pts = [];
for k in range(6):
    for q in np.linspace(0, 1, 12, endpoint=False): pts.append((-2.0 + (k + q) * 1.0, Y - .04, 2.72 - .17 * math.sin(math.pi * q)))
tube(pts, .004, 'matte', '3a3f38', 5)
for i in range(3, len(pts), 5): p = pts[i]; cyl((p[0], p[1] - .003, p[2] - .03), .008, .026, 'matte', '3a3f38', seg=8); ball((p[0], p[1] - .003, p[2] - .045), .019, 'emit', 'ffd38a', (1, 1, 1.25), n=8)
# ===== tirai =====
def curtain(y0, y1, sd):
    n = 100; rows = []
    for z in np.linspace(.12, WZ1 + .2, 26):
        f = (z - .12) / WZ1; row = []
        for i in range(n): u = i / (n - 1); a = u * math.pi * 2 * 6.5 + .35 * math.sin(z * 1.7 + u * 5); row.append((X - .13 - .05 * math.sin(a) * (1 - .25 * f) - .012 * math.sin(a * 2.3 + z * 3), y0 + (y1 - y0) * u + sd * .05 * math.sin(z * 1.3) * (1 - f), z))
        rows.append(row[::-1])
    sheet(rows, 'fabric', 'dcd3bf', tile=.34)
curtain(-2.05, -1.42, -1); curtain(1.42, 2.05, 1); tube([(X - .13, -2.2, WZ1 + .22), (X - .13, 2.2, WZ1 + .22)], .013, 'walnut', None, 12)
for y in (-2.22, 2.22): ball((X - .13, y, WZ1 + .22), .028, 'walnut', None, n=10)
for y in (-2.0, 0, 2.0): box((X - .06, y, WZ1 + .22), (.13, .02, .02), 'walnut')
log('objek', len(objs))

# ===== gabung =====
nob = [o for o in objs if o.data.materials[0].name in ('glass', 'outside')]; bk = [o for o in objs if o not in nob]
bpy.ops.object.select_all(action='DESELECT')
for o in bk + nob: o.select_set(True)
bpy.context.view_layer.objects.active = bk[0]; bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
for o in bk: o.select_set(True)
bpy.context.view_layer.objects.active = bk[0]; bpy.ops.object.join(); room = bpy.context.object; room.name = 'room'; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
room.data.calc_loop_triangles(); log('segitiga', len(room.data.loop_triangles))
bm = bmesh.new(); bm.from_mesh(room.data); lay = bm.loops.layers.uv.new('Lightmap')
# buang muka yang menempel lantai (tak terlihat)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.9 and f.calc_center_median().z < .006], context='FACES'); bm.to_mesh(room.data); bm.free()
room.data.uv_layers.active = room.data.uv_layers['Lightmap']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0006, margin_method='ADD', area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); log('uv lightmap')
U = np.empty(len(room.data.loops) * 2, np.float32); room.data.uv_layers['Lightmap'].data.foreach_get('uv', U); log('rentang uv', U.min(), U.max())

# ===== cahaya =====
sl = bpy.data.lights.new('sun', 'SUN'); sl.energy = 13; sl.angle = .012; sl.color = (1, .83, .62); so = bpy.data.objects.new('sun', sl); so.rotation_euler = SUN.to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(so)
al = bpy.data.lights.new('sky', 'AREA'); al.shape = 'RECTANGLE'; al.size = WZ1 - WZ0; al.size_y = 2 * WY; al.energy = 150; al.color = (.72, .86, 1); ao = bpy.data.objects.new('sky', al); ao.location = (X + .17, 0, (WZ0 + WZ1) / 2); ao.rotation_euler = (0, math.radians(90), 0); bpy.context.collection.objects.link(ao)
for p, e, r, c in (((nx + .06, ny + .05, .82), 5, .04, (1, .72, .42)), ((.1, .1, 2.46), 34, .24, (1, .84, .62))):
    pl = bpy.data.lights.new('l', 'POINT'); pl.energy = e; pl.shadow_soft_size = r; pl.color = c; po = bpy.data.objects.new('l', pl); po.location = p; bpy.context.collection.objects.link(po)
em = [n for n in mats['emit'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0
for o in nob: o.visible_shadow = False; o.visible_diffuse = False; o.visible_transmission = False
room.visible_shadow = True
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.max_bounces = 7; cy.diffuse_bounces = 6; cy.sample_clamp_indirect = 6; cy.caustics_reflective = cy.caustics_refractive = False
# lampu titik tidak boleh terhalang kap lampunya sendiri: kap (emit) dipisah dari bayangan
def split_emit():
    bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active = room; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); room.active_material_index = [m.name for m in room.data.materials].index('emit'); bpy.ops.object.material_slot_select(); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); e = [o for o in bpy.context.selected_objects if o != room][0]; e.name = 'emit'; e.visible_shadow = False; return e
emit = split_emit()
if PREV:
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.lens = 17; bpy.context.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1500, 850; cy.use_denoising = True; cy.samples = 24; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .4
    for i, (p, t) in enumerate((((-.3, -3.1, 1.9), (.1, 1.4, .7)), ((2.6, 3.0, 2.0), (-1.2, -1.6, .6)), ((-3.9, -2.9, 1.9), (2.4, 1.2, .8)))): cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = PREV.replace('.png', f'{i}.png'); bpy.ops.render.render(write_still=True); log('pratinjau', i)
if not NOBAKE:
    im = bpy.data.images.new('lm', LM, LM, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'
    for m in room.data.materials:
        nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'Lightmap'; nt.links.new(u.outputs[0], n.inputs[0]); nt.nodes.active = n
    bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active = room; room.data.uv_layers.active = room.data.uv_layers['Lightmap']
    cy.samples = SPP; log('mulai bake'); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=max(3, LM // 512), use_clear=True, target='IMAGE_TEXTURES'); a = np.empty(LM * LM * 4, np.float32); im.pixels.foreach_get(a); np.save(f'{OUT}/lm_raw.npy', a.reshape(LM, LM, 4)[::-1, :, :3].astype(np.float16)); log('bake selesai')
# ===== ekspor =====
for o in (room, emit): o.data.uv_layers.active = o.data.uv_layers['UVMap']
for nme in mats.values():   # ekspor tanpa tekstur; tekstur dipasang di game
    nt = nme.node_tree
    for n in list(nt.nodes):
        if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'): nt.nodes.remove(n)
bpy.ops.object.select_all(action='DESELECT')
for o in [room, emit] + nob: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/room.glb', export_format='GLB', use_selection=True, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_yup=True, export_apply=False); log('glb')
from mathutils.bvhtree import BVHTree
V = []; F = []
for o in [room, emit] + nob[:1]:
    k = len(V); V += [v.co[:] for v in o.data.vertices]; F += [[k + i for i in p.vertices] for p in o.data.polygons]
bv = BVHTree.FromPolygons(V, F); c = .06; nx_, ny_, nz_ = int(2 * X / c) + 1, int(2 * Y / c) + 1, int(Z / c) + 2; G = np.empty((ny_, nz_, nx_), np.uint8)   # indeks [z_game, y_game, x]
for j in range(ny_):
    for k in range(nz_):
        for i in range(nx_): d = bv.find_nearest((-X + i * c, Y - j * c, k * c), 1.02)[3]; G[j, k, i] = min(255, int((d if d is not None else 1.02) * 250 + .5))
open(f'{OUT}/sdf.bin', 'wb').write(G.tobytes()); json.dump(dict(dim=[nx_, nz_, ny_], cell=c * 10, origin=[-X * 10, 0, -Y * 10], scale=10 / 250, size=[X * 10, Z * 10, Y * 10], sun=[SUN.x, SUN.z, -SUN.y], runway=[(rc[0] + RUN.x) * 10, .13, -(rc[1] + RUN.y) * 10, ra]), open(f'{OUT}/room.json', 'w')); log('sdf', G.shape, G.min(), G.max())
