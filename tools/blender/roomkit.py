"""Alat bangun ruangan: bahan, bentuk dasar, bake lightmap, ekspor GLB + SDF.
Tiap arena: python build_<nama>.py <tex_dir> <out_dir> <lm_size> <samples> [--preview file.png] [--nobake]"""
import bpy, bmesh, sys, os, math, json, time, numpy as np
from mathutils import Vector, Matrix, Euler, noise as mnoise
TEX, OUT, LM, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
PREV = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None; NOBAKE = '--nobake' in sys.argv
os.makedirs(OUT, exist_ok=True); T0 = time.time(); log = lambda *a: print(f'[{time.time() - T0:.0f}s]', *a, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = np.random.default_rng(7)
def lin(h): return tuple(((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
OUTSIDE = 'outside' + (('_' + os.path.basename(sys.argv[0])[6:-3]) if os.path.basename(sys.argv[0]) != 'build_room.py' else '')   # pemandangan luar per arena
# nama: (albedo, normal, rough, metal, meter/tile, normalscale)
MATS = dict(floor=('floor', 'floor', .42, 0, 1.7), wall=('plaster', 'plaster', .85, 0, 1.4), wallpaper=('wallpaper', 'plaster', .8, 0, 2.4), fabric=('fabric', 'fabric', .95, 0, .34), knit=('knit', 'knit', .95, 0, .5),
  birch=('birch', 'birch', .5, 0, .9), walnut=('walnut', 'birch', .45, 0, .9), duvet=('duvet', 'fabric', .92, 0, 1.0), rug=('rug', 'rug', .97, 0, 1), posters=('posters', None, .35, 0, 1), books=('books', None, .55, 0, 1), blocks=('blocks', None, .5, 0, 1), globe=('globe', None, .25, 0, 1),
  tegel=('tegel', 'tegel', .16, 0, 1.2), catur=('catur', 'catur', .3, 0, 1.6), terakota=('terakota', 'terakota', .5, 0, 1.5), parket=('parket', 'parket', .4, 0, 1.6), bata=('bata', 'bata', .85, 0, 1.5), kulit=('kulit', 'kulit', .5, 0, .6), beton=('beton', 'beton', .7, 0, 2.2), pelat=('pelat', None, .45, .3, 1.5), marmer=('marmer', None, .14, 0, 1.3), persia=('persia', 'rug', .97, 0, 1), label=('label', None, .4, 0, 1), lukis=('lukis', None, .3, 0, 1), layar=('layar', None, .2, 0, 1), air=(None, None, .06, 0, 1),
  gloss=(None, None, .22, 0, 1), matte=(None, None, .6, 0, 1), chrome=(None, None, .22, 1, 1), emit=(None, None, .6, 0, 1), glass=(None, None, .05, 0, 1), outside=('outside', None, 1, 0, 1))
mats = {}
for n, (alb, nor, ro, me, tile) in MATS.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = ro; p.inputs['Metallic'].default_value = me
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; src = vc.outputs[0]
    if alb:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEX}/{OUTSIDE if n == "outside" else alb}_albedo.png') if os.path.exists(f'{TEX}/{OUTSIDE if n == "outside" else alb}_albedo.png') else None; uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; nt.links.new(uv.outputs[0], t.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(vc.outputs[0], mx.inputs[7]); src = mx.outputs[2]
    nt.links.new(src, p.inputs['Base Color'])
    if n in ('emit', 'outside', 'layar'): nt.links.new(src, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 3.0 if n == 'emit' else 1.6
    if n == 'glass': p.inputs['Transmission Weight'].default_value = 1; p.inputs['Alpha'].default_value = .08
    mats[n] = m
objs = []; WHITE, CREAM = 'f3f1ec', 'e9e2d3'
def fin(me, mat, col, p=(0, 0, 0), rot=(0, 0, 0), smooth=True, ang=35, uv=None, sharp=True):
    """uv: None = proyeksi kotak skala meter; array per-loop = khusus"""
    n = len(me.loops)
    if uv is None:
        vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); ext = np.ptp(co, axis=0); L = int(np.argmax(ext)); co = co[vi]; t = MATS[mat][4]; uv = np.empty((n, 2)); o = R.uniform(0, 1, 2) if mat in ('birch', 'walnut', 'fabric', 'knit', 'kulit') else (0, 0)
        for f in me.polygons:
            a = int(np.argmax(np.abs(f.normal))); ax = [k for k in range(3) if k != a]
            if mat in ('wallpaper', 'wall', 'tegel', 'bata') and 2 in ax: v = 2; u = ax[0]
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
def cube(p, s, i, rz):
    def uvf(me):
        uv = np.empty((len(me.loops), 2)); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); co = np.array([v.co[:] for v in me.vertices])[vi]
        for k, f in enumerate(me.polygons):
            a = int(np.argmax(np.abs(f.normal))); ax = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[a]; c = (i + a * 5 + (3 if f.normal[a] > 0 else 0)) % 16; sg = f.normal[a] * (1 if a != 1 else -1); l = slice(f.loop_start, f.loop_start + f.loop_total)
            uv[l, 0] = (c % 4 + .5 + np.clip(co[l, ax[0]] / s * (1 if sg > 0 else -1), -.49, .49)) / 4; uv[l, 1] = 1 - (c // 4 + .5 - np.clip(co[l, ax[1]] / s, -.49, .49)) / 4
        return uv
    box(p, (s,) * 3, 'blocks', None, .006, (0, 0, rz), 2, uvf)
def bear(p, s, rz):
    M_ = Matrix.Translation(p) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4); g = lambda *v: tuple(M_ @ Vector(v)); c1, c2 = 'a87545', 'd9b98c'; e = lambda v, r, k=(1, 1, 1), c=c1, m='knit', a=.03: ball(g(*v), r * s, m, c, k, (0, 0, rz), 12, a, 5)
    e((0, 0, .17), .15, (1, .88, 1.08)); e((0, -.07, .16), .11, (.95, .75, 1.05), c2); e((0, -.02, .4), .115, (1.05, .95, .95)); e((0, -.115, .375), .05, (1.1, .9, .8), c2); e((0, -.16, .392), .015, (1.2, .8, .9), '2a1c14', 'gloss', 0)
    for q in (-1, 1): e((q * .095, 0, .49), .042, (1, .6, 1)); e((q * .042, -.118, .425), .011, (1, 1, 1), '15100c', 'gloss', 0); e((q * .165, -.06, .22), .055, (.8, 1, 1.7)); e((q * .1, -.19, .06), .062, (.95, 1.75, .95)); e((q * .1, -.3, .07), .05, (1, .45, 1.15), c2)
    e((0, -.1, .285), .035, (1.6, .5, .8), 'c0453a', 'fabric', 0)
def beach(p, r):
    for k, col in enumerate(('c8453a', WHITE, '2f6690', WHITE, 'e0a030', WHITE)):
        a = np.linspace(k * math.pi / 3, (k + 1) * math.pi / 3, 7); th = np.linspace(.001, math.pi - .001, 19); o = sheet([[(r * math.sin(t) * math.cos(q), r * math.sin(t) * math.sin(q), -r * math.cos(t)) for q in a] for t in th], 'gloss', col); o.location = p; o.rotation_euler = (.5, .3, .2)
def car(p, rz, col, s=1.):
    M_ = Matrix.Translation(p) @ Matrix.Rotation(rz, 4, 'Z'); g = lambda x, y, z: tuple(M_ @ Vector((x * s, y * s, z * s)))
    pr = [(-.17, .035), (-.175, .07), (-.16, .095), (-.09, .1), (-.055, .145), (.045, .147), (.09, .1), (.165, .085), (.178, .06), (.172, .035)]; extr([(a * s, b * s) for a, b in pr], .15 * s, 'gloss', col, g(0, 0, 0), (0, 0, rz), .009 * s); extr([(a * s, b * s) for a, b in [(-.075, .1), (-.05, .138), (.04, .14), (.075, .1)]], .153 * s, 'gloss', '11161d', g(0, 0, 0), (0, 0, rz), .001)
    for a in (-.105, .105):
        for b in (-1, 1): cyl(g(a, b * .075 + .014, .036), .036 * s, .028 * s, 'matte', '1b1c1f', rot=(math.pi / 2, 0, rz), seg=20, bev=.005); cyl(g(a, b * .075 + (.0155 if b > 0 else -.0005), .036), .019 * s, .031 * s, 'chrome', 'c9ccd0', rot=(math.pi / 2, 0, rz), seg=14)
def poster(c, w, h, i, ax, sg, mat='posters'):
    u0, v0 = (i % 2) * .5, .5 - (i // 2) * .5; e = .004; uv = [(u0 + e, v0 + e), (u0 + .5 - e, v0 + e), (u0 + .5 - e, v0 + .5 - e), (u0 + e, v0 + .5 - e)]; c = Vector(c); r = Vector((1, 0, 0)) * sg if ax == 'x' else Vector((0, 1, 0)) * sg; up = Vector((0, 0, 1)); n = r.cross(up); f = c + n * .017
    quad(*[tuple(f + r * a * w / 2 + up * b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat, uv=uv); s = (w + .04, .025, h + .04) if ax == 'x' else (.025, w + .04, h + .04); box(tuple(c), s, 'walnut' if i % 2 else 'matte', None if i % 2 else WHITE, .003)
def curtain(X, WZ1, y0, y1, sd, col='dcd3bf'):
    n = 100; rows = []
    for z in np.linspace(.12, WZ1 + .2, 26):
        f = (z - .12) / WZ1; row = []
        for i in range(n): u = i / (n - 1); a = u * math.pi * 2 * 6.5 + .35 * math.sin(z * 1.7 + u * 5); row.append((X - .13 - .05 * math.sin(a) * (1 - .25 * f) - .012 * math.sin(a * 2.3 + z * 3), y0 + (y1 - y0) * u + sd * .05 * math.sin(z * 1.3) * (1 - f), z))
        rows.append(row[::-1])
    sheet(rows, 'fabric', col, tile=.34)
def shell(X, Y, Z, win, floor='floor', fcol=None, wall='wall', col='e9e4da', accent=None, ceil='f4f3ef', low=None):
    """lantai, plafon, 4 dinding; win = (y0, y1, z0, z1) lubang di dinding +X; low = (bahan, tinggi, warna) lapisan bawah dinding"""
    quad((-X, -Y, 0), (X, -Y, 0), (X, Y, 0), (-X, Y, 0), floor, fcol); quad((-X, Y, Z), (X, Y, Z), (X, -Y, Z), (-X, -Y, Z), 'wall', ceil)
    def w(a, b, z0, z1, n):
        cuts = [(z0, z1, wall if n != 'N' or not accent else accent[0], col if n != 'N' or not accent else accent[1])]
        if low and z0 < low[1] and not (n == 'N' and accent): h = min(z1, low[1]); cuts = [(z0, h, low[0], low[2])] + ([(h, z1, wall, col)] if z1 > h else [])
        for p, q, m, c in cuts: quad((*a, p), (*b, p), (*b, q), (*a, q), m, c)
    w((X, Y), (-X, Y), 0, Z, 'N'); w((-X, Y), (-X, -Y), 0, Z, 'W'); w((-X, -Y), (X, -Y), 0, Z, 'S'); y0, y1, z0, z1 = win
    for a, b, c, d in ((-Y, y0, 0, Z), (y1, Y, 0, Z), (y0, y1, 0, z0), (y0, y1, z1, Z)):
        if b - a > .01 and d - c > .01: w((X, a), (X, b), c, d, 'E')
def window(X, win, nx=2, nz=1, col=WHITE, sill=True, D=.16):
    y0, y1, z0, z1 = win; yc, zc = (y0 + y1) / 2, (z0 + z1) / 2
    for y in (y0, y1): quad((X, y, z0), (X + D, y, z0), (X + D, y, z1), (X, y, z1), 'matte', col)
    for z in (z0, z1): quad((X, y0, z), (X + D, y0, z), (X + D, y1, z), (X, y1, z), 'matte', col)
    if sill: box((X - .03, yc, z0 - .015), (.36, y1 - y0 + .16, .035), 'matte', col, .008)
    for i in range(nx + 1): box((X + .1, y0 + .03 + (y1 - y0 - .06) * i / nx, zc), (.05, .06, z1 - z0), 'matte', col)
    for i in range(nz + 1): box((X + .1, yc, z0 + .03 + (z1 - z0 - .06) * i / nz), (.046, y1 - y0, .055), 'matte', col)
    for y in (y0 - .05, y1 + .05): box((X - .008, y, zc), (.02, .1, z1 - z0 + .2), 'matte', col)
    box((X - .008, yc, z1 + .06), (.024, y1 - y0 + .24, .12), 'matte', col); quad((X + .1, y0, z0), (X + .1, y1, z0), (X + .1, y1, z1), (X + .1, y0, z1), 'glass', 'ffffff')
def outside(X, z0=-1.8, z1=5.2): a = np.linspace(-1., 1., 13); sheet([[(X + 1.2 + 2.4 * math.cos(q), 7.7 * math.sin(q), z) for q in a] for z in (z0, z1)], 'outside', uv=[(i / 12, j) for j in (0, 1) for i in range(13)])
def trim(X, Y, h=.1, col=WHITE, crown=None, gap=()):
    """lis lantai (gap = rentang x pintu di dinding -Y) dan lis plafon"""
    box((0, Y - .012, h / 2), (2 * X, .024, h), 'matte', col, .006); box((-X + .012, 0, h / 2), (.024, 2 * Y, h), 'matte', col, .006); box((X - .012, 0, h / 2), (.024, 2 * Y, h), 'matte', col, .006)
    x = -X
    for a, b in [*gap, (X, X)]:
        if a - x > .05: box(((x + a) / 2, -Y + .012, h / 2), (a - x, .024, h), 'matte', col, .006)
        x = b
    if crown:
        for p, s in (((0, Y - .03, crown - .04), (2 * X, .07, .08)), ((0, -Y + .03, crown - .04), (2 * X, .07, .08)), ((-X + .03, 0, crown - .04), (.07, 2 * Y, .08)), ((X - .03, 0, crown - .04), (.07, 2 * Y, .08))): box(p, s, 'matte', col, .02)
def door(x, Y, col='ece8df', fr=WHITE):
    box((x, -Y + .02, 1.05), (.92, .045, 2.1), 'matte', col, .006)
    for z, h in ((.5, .7), (1.45, .95)):
        for q in (-.2, .2): box((x + q, -Y + .045, z), (.3, .012, h), 'matte', col, .006)
    for q in (-.51, .51): box((x + q, -Y + .02, 1.08), (.09, .07, 2.18), 'matte', fr)
    box((x, -Y + .02, 2.17), (1.12, .07, .1), 'matte', fr); cyl((x + .37, -Y + .04, 1.0), .012, .06, 'chrome', 'c9c4b8', rot=(-math.pi / 2, 0, 0)); box((x + .32, -Y + .1, 1.0), (.12, .018, .02), 'chrome', 'c9c4b8', .006)
def atlas(me, i, n=4, face=None, s=None):
    """uv: sisi depan memakai gambar ke-i dari atlas n x n, sisi lain warna tepinya"""
    uv = np.empty((len(me.loops), 2)); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); co = np.array([v.co[:] for v in me.vertices]); mn, mx = co.min(0), co.max(0); q = ((co - mn) / np.maximum(mx - mn, 1e-6))[vi]; e = .02
    for f in me.polygons:
        l = slice(f.loop_start, f.loop_start + f.loop_total); a = int(np.argmax(np.abs(f.normal))); u = (q[l, 0] if a != 0 else q[l, 1]); u = 1 - u if (a == 1 and f.normal.y > 0) or (a == 0 and f.normal.x < 0) else u; v = q[l, 2] if a != 2 else np.full(f.loop_total, .97); u = u if a != 2 else np.full(f.loop_total, .5)
        uv[l, 0] = (i % n + e + u * (1 - 2 * e)) / n; uv[l, 1] = 1 - (i // n + 1 - e - v * (1 - 2 * e)) / n
    return uv
def carton(p, s, i, rz=0): return box((p[0], p[1], p[2] + s[2] / 2), s, 'label', None, .002, (0, 0, rz), 1, lambda me: atlas(me, i))
def can(p, r, h, i, rz=0, cap='c9ccd0', mat='label'):
    """kaleng / botol berlabel: label melilit"""
    n = 24; o = sheet([[(p[0] + r * math.cos(a + rz), p[1] + r * math.sin(a + rz), p[2] + z) for a in np.linspace(0, 2 * math.pi, n + 1)] for z in (.004, h - .004)], 'label', uv=[((i % 4 + .02 + .96 * ((k / n * 2) % 1.0001)) / 4, 1 - (i // 4 + .98 - .96 * j) / 4) for j in (0, 1) for k in range(n + 1)])
    lathe((p[0], p[1], p[2] + h - .006), [(0, 0), (r * 1.02, 0), (r * 1.02, .006), (r * .92, .008), (r * .9, .004), (0, .004)], 'chrome', cap, seg=24); return o
def bottle(p, r, h, col, cap='f3f1ec', lab=None, pump=False):
    lathe(p, [(0, 0), (r * .92, 0), (r, .006), (r, h * .66), (r * .8, h * .76), (r * .34, h * .82), (r * .34, h * .86), (0, h * .86)], 'gloss', col, seg=22); lathe((p[0], p[1], p[2] + h * .85), [(0, 0), (r * .42, 0), (r * .42, h * .13), (0, h * .14)], 'gloss', cap, seg=16)
    if lab is not None: n = 22; sheet([[(p[0] + r * 1.012 * math.cos(a), p[1] + r * 1.012 * math.sin(a), p[2] + z) for a in np.linspace(0, 2 * math.pi, n + 1)] for z in (h * .14, h * .56)], 'label', uv=[((lab % 4 + .02 + .96 * ((k / n * 2) % 1.0001)) / 4, 1 - (lab // 4 + .98 - .96 * j) / 4) for j in (0, 1) for k in range(n + 1)])
    if pump: tube([(p[0], p[1], p[2] + h * .97), (p[0], p[1], p[2] + h * 1.12), (p[0] + r * 1.1, p[1], p[2] + h * 1.12)], r * .13, 'chrome', 'd9dcdf', 8)
def plant(p, s, seed=1, pot='c8b8a0', n=16, leaf='4f7d47'):
    r = np.random.default_rng(seed); lathe(p, [(0, 0), (.1 * s, 0), (.135 * s, .22 * s), (.145 * s, .22 * s), (.145 * s, .25 * s), (.12 * s, .25 * s), (.115 * s, .2 * s), (0, .2 * s)], 'gloss', pot, seg=28)
    for i in range(n):
        a = i * 2.4 + r.uniform(-.3, .3); L = s * r.uniform(.45, .8); el = r.uniform(.55, 1.25); w = L * r.uniform(.13, .19); c = Vector((p[0], p[1], p[2] + .2 * s)); d = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-d.y, d.x, 0)); rows = []
        for t in np.linspace(0, 1, 9): q = c + d * (L * t * math.cos(el * (1 - .75 * t))) + Vector((0, 0, L * (math.sin(el) * t - .42 * t * t))); ww = w * math.sin(math.pi * min(1, .1 + t * .9)) ** .8 * (t > .16) + .004 * s; rows.append([q - sd * ww + Vector((0, 0, ww * .3)), q, q + sd * ww + Vector((0, 0, ww * .3))])
        k = int(r.integers(-12, 20)); sheet(rows, 'gloss', ''.join('%02x' % max(0, min(255, int(leaf[j:j + 2], 16) + k)) for j in (0, 2, 4)))
def cloth_hang(p, w, h, mat, col, ax='y', wave=.012, tile=.3, d=.05):
    """kain tergantung di batang: p = tengah atas"""
    rows = []; n = 24
    for z in np.linspace(-h, 0, 14):
        f = -z / h; rows.append([(p[0] + (d if ax == 'y' else 0) * 0 + (wave * math.sin(u * 13 + z * 6) * f + d if ax == 'y' else u * w), p[1] + (u * w if ax == 'y' else wave * math.sin(u * 13 + z * 6) * f + d), p[2] + z) for u in np.linspace(-.5, .5, n)])
    o = sheet(rows, mat, col, tile=tile); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .012; m.offset = 0; return o

def loft(st, mat, col, rot=(0, 0, 0), p=(0, 0, 0), N=40, R=40, caps=True):
    """badan halus sepanjang x: st = (x, y, lebar/2, z bawah, z atas, pangkat superelips), dihaluskan"""
    from scipy.interpolate import PchipInterpolator as I
    st = np.array(st, float); f = [I(st[:, 0], st[:, k]) for k in range(1, 6)]; rows = []; a = np.linspace(0, 2 * math.pi, N, endpoint=False)
    for x in np.linspace(st[0, 0], st[-1, 0], R):
        yc, w, z0, z1, n = (float(g(x)) for g in f); rows.append([(x, yc + w * np.sign(math.cos(t)) * abs(math.cos(t)) ** (2 / n), (z0 + z1) / 2 + (z1 - z0) / 2 * np.sign(math.sin(t)) * abs(math.sin(t)) ** (2 / n)) for t in a])
    if caps:
        for i in (0, -1): c0 = np.mean(rows[i], 0); cap = [[tuple(c0 + (np.array(q) - c0) * k) for q in rows[i]] for k in ((.02, .6) if i == 0 else (.6, .02))]; rows = cap + rows if i == 0 else rows + cap
    o = sheet([r[::-1] for r in rows], mat, col, tile=MATS[mat][4], closed=True); o.location = p; o.rotation_euler = rot; return o
def rot2(p, rz): M_ = Matrix.Translation(p) @ Matrix.Rotation(rz, 4, 'Z'); return lambda x, y, z: tuple(M_ @ Vector((x, y, z)))
def chair(p, rz, col=None, mat='birch', seat='5e8aa0', h=.45):
    g = rot2(p, rz); box(g(0, 0, h), (.42, .42, .035), mat if not seat else 'gloss', seat or col, .012, (0, 0, rz), 3)
    for a in (-.17, .17):
        for b in (-.17, .17): L = h if b < 0 else .92; cyl(g(a, b, 0), .017, L, mat, col, .014, seg=12)
    for z in (.62, .74, .86): box(g(0, .17, z), (.34, .018, .06), mat, col, .006, (0, 0, rz))
def duck(p, s, rz=0, col='f2c21e'):
    g = rot2(p, rz); e = lambda v, r, k, c: ball(g(*(q * s for q in v)), r * s, 'gloss', c, k, (0, 0, rz), 14)
    e((0, 0, .05), .07, (1.25, .95, .8), col); e((.045, 0, .125), .046, (1, 1, 1), col); e((.092, 0, .118), .02, (1.3, 1.1, .45), 'e2661c'); e((-.08, 0, .075), .03, (1.2, .7, .7), col)
    for q in (-1, 1): e((.075, q * .025, .137), .008, (1, 1, 1), '15100c'); e((-.01, q * .064, .06), .035, (1.3, .35, .8), col)
def paperplane(p, s, rot, col='f4f3ee'):
    M_ = Matrix.Translation(p) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(s, 4); g = lambda *v: tuple(M_ @ Vector(v))
    for q in (-1, 1): sheet([[g(1, 0, 0), g(1, .001 * q, 0)], [g(-1, 0, 0), g(-1, .62 * q, .1)]], 'matte', col); sheet([[g(1, 0, 0), g(.98, 0, -.01)], [g(-1, .02 * q, 0), g(-1, .01 * q, -.3)]], 'matte', col)
def pendant(x, y, z, Z, r, col, e='fff0d8'): tube([(x, y, z + r * .9), (x, y, Z)], .005, 'matte', '26323a', 6); lathe((x, y, z), [(r, 0), (r * .92, r * .35), (r * .45, r * .75), (r * .12, r * .95), (0, r * .96), (0, r * .9), (r * .4, r * .7), (r * .86, r * .33), (r * .96, 0)], 'gloss', col, seg=36); ball((x, y, z + r * .28), r * .3, 'emit', e, n=12)
def hadap_luar(obs):
    """balik pulau muka yang menghadap ke dalam (mis. profil bubut terbalik): bake mengambil cahaya dari sisi normal, jadi yang terbalik akan hitam"""
    dep = bpy.context.evaluated_depsgraph_get(); n = 0
    for o in obs:
        if o.data.materials[0].name in ('glass', 'outside', 'emit') or o.type != 'MESH': continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen = set(); flip = []
        for f0 in bm.faces:
            if f0 in seen: continue
            st = [f0]; seen.add(f0); isl = []
            while st:
                f = st.pop(); isl.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in seen: seen.add(g); st.append(g)
            vs = {v for f in isl for v in f.verts}; P = np.array([v.co[:] for v in vs]); ext = np.ptp(P, axis=0); c = Vector((P.min(0) + P.max(0)) / 2); box = float(np.prod(np.maximum(ext, 1e-9))); vol = 0
            for f in isl:
                q = [v.co - c for v in f.verts]; vol += sum(q[0].dot(q[i].cross(q[i + 1])) for i in range(1, len(q) - 1)) / 6
            if vol < -.06 * box and min(ext) > 1e-4: flip += isl
        if flip and len(flip) == len(bm.faces): n += 1; print('balik', o.data.materials[0].name, len(flip), 'dari', len(bm.faces), 'di', [round(x, 2) for x in (o.matrix_world @ c)], flush=True); bmesh.ops.reverse_faces(bm, faces=flip); bm.to_mesh(o.data); o.data.update()
        bm.free()
    log('hadap luar, objek dibalik', n)
def finish(X, Y, Z, win, sun, sky, lamps, stand, cams, meta):
    """gabung, uv lightmap, cahaya, bake, ekspor. win = bukaan tempat matahari masuk; stand = (x, y, z, putar) dudukan pajangan"""
    hadap_luar(objs)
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
    if sun:
        SUN = Vector(sun[0]).normalized(); sl = bpy.data.lights.new('sun', 'SUN'); sl.energy = sun[1]; sl.angle = .012; sl.color = sun[2]; so = bpy.data.objects.new('sun', sl); so.rotation_euler = SUN.to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(so)
    for y0, y1, z0, z1, e, c in sky:
        al = bpy.data.lights.new('sky', 'AREA'); al.shape = 'RECTANGLE'; al.size = z1 - z0; al.size_y = y1 - y0; al.energy = e; al.color = c; ao = bpy.data.objects.new('sky', al); ao.location = (X + .17, (y0 + y1) / 2, (z0 + z1) / 2); ao.rotation_euler = (0, math.radians(90), 0); bpy.context.collection.objects.link(ao)
    for p, e, r, c in lamps:
        pl = bpy.data.lights.new('l', 'POINT'); pl.energy = e; pl.shadow_soft_size = r; pl.color = c; po = bpy.data.objects.new('l', pl); po.location = p; bpy.context.collection.objects.link(po)
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0
    for o in nob: o.visible_shadow = False; o.visible_diffuse = False; o.visible_transmission = False
    room.visible_shadow = True
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.max_bounces = 7; cy.diffuse_bounces = 6; cy.sample_clamp_indirect = 6; cy.caustics_reflective = cy.caustics_refractive = False
    # lampu titik tidak boleh terhalang kap lampunya sendiri: kap (emit) dipisah dari bayangan
    def split_emit():
        bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active = room; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); room.active_material_index = [m.name for m in room.data.materials].index('emit'); bpy.ops.object.material_slot_select(); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); e = [o for o in bpy.context.selected_objects if o != room][0]; e.name = 'emit'; e.visible_shadow = False; return e
    emit = split_emit()
    if PREV:
        cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.lens = 17; bpy.context.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1100, 620; cy.use_denoising = True; cy.samples = 14; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .4
        for i, (p, t) in enumerate(cams): cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = PREV.replace('.png', f'{i}.png'); bpy.ops.render.render(write_still=True); log('pratinjau', i)
    if not NOBAKE:
        im = bpy.data.images.new('lm', LM, LM, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'
        for m in room.data.materials:
            nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'Lightmap'; nt.links.new(u.outputs[0], n.inputs[0]); nt.nodes.active = n
        bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active = room; room.data.uv_layers.active = room.data.uv_layers['Lightmap']
        cy.samples = SPP
        for m in room.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0   # logam tidak punya cahaya difus; tanpa ini lightmap-nya hitam
        log('mulai bake'); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=max(3, LM // 512), use_clear=True, target='IMAGE_TEXTURES'); a = np.empty(LM * LM * 4, np.float32); im.pixels.foreach_get(a); np.save(f'{OUT}/lm_raw.npy', a.reshape(LM, LM, 4)[::-1, :, :3].astype(np.float16)); log('bake selesai')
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
    for o in [room, emit] + [o for o in nob if o.data.materials[0].name == 'glass']:
        k = len(V); V += [v.co[:] for v in o.data.vertices]; F += [[k + i for i in p.vertices] for p in o.data.polygons]
    bv = BVHTree.FromPolygons(V, F); c = .06; nx_, ny_, nz_ = int(2 * X / c) + 1, int(2 * Y / c) + 1, int(Z / c) + 2; G = np.empty((ny_, nz_, nx_), np.uint8)   # indeks [z_game, y_game, x]
    for j in range(ny_):
        for k in range(nz_):
            for i in range(nx_): d = bv.find_nearest((-X + i * c, Y - j * c, k * c), 1.02)[3]; G[j, k, i] = min(255, int((d if d is not None else 1.02) * 250 + .5))
    open(f'{OUT}/sdf.bin', 'wb').write(G.tobytes()); json.dump(dict(dim=[nx_, nz_, ny_], cell=c * 10, origin=[-X * 10, 0, -Y * 10], scale=10 / 250, size=[X * 10, Z * 10, Y * 10], sun=[SUN.x, SUN.z, -SUN.y] if sun else None, win=[[-w[1] * 10, -w[0] * 10, w[2] * 10, w[3] * 10] for w in win], runway=[stand[0] * 10, stand[2] * 10, -stand[1] * 10, stand[3]], **meta), open(f'{OUT}/room.json', 'w')); log('sdf', G.shape, G.min(), G.max())
