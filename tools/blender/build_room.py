"""Kamar anak. python build_room.py <tex_dir> <out_dir> <lm_size> <samples> [--preview file.png] [--nobake]"""
from roomkit import *
X, Y, Z = 4.2, 3.4, 3.1
WY, WZ0, WZ1 = 1.55, .85, 2.65   # jendela di dinding +X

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
bear((gx + .02, gy - .02, .47), .95, 1.15)
# ===== peti mainan, bola, roket, mobil, cincin =====
hx, hy = 3.85, .65; box((hx, hy, .22), (.46, .95, .4), 'birch', None, .008); box((hx, hy, .435), (.5, 1.0, .035), 'matte', '5e8aa0', .01)
for q in (-.2, .2): box((hx - .235, hy + q, .24), (.015, .28, .24), 'matte', 'e9d3ad', .006)
pillow((hx, hy + .15, .5), (.2, .2, .06), 'knit', 'dfe5e4', (0, 0, .2))
beach((2.35, .95, .17), .17); ball((2.05, -2.0, .09), .09, 'gloss', 'e0a030', n=14)
rx, ry = -1.05, 2.95; lathe((rx, ry, .16), [(0, 0), (.09, 0), (.1, .03), (.15, .2), (.17, .42), (.155, .62), (.125, .75)], 'gloss', WHITE, seg=36); lathe((rx, ry, .91), [(.125, 0), (.08, .13), (.025, .22), (0, .235)], 'gloss', 'c8453a', seg=36); lathe((rx, ry, .7), [(.1475, -.02), (.147, .0), (.143, .025), (.139, .05), (.135, .05), (.14, -.02)], 'gloss', '2f6690', seg=36); lathe((rx, ry, .06), [(.05, 0), (.085, .0), (.07, .1), (0, .1)], 'chrome', '8d9298')
ball((rx, ry - .155, .55), .055, 'chrome', 'c9c4b8', (1, .35, 1)); ball((rx, ry - .168, .55), .04, 'gloss', '7fc4e0', (1, .4, 1))
for k in range(4): a = k * math.pi / 2 + .785; extr([(.1, .1), (.25, -.16), (.27, -.16), (.27, -.02), (.16, .3)], .022, 'gloss', 'c8453a', (rx, ry, .16), (0, 0, a), .006)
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
curtain(X, WZ1, -2.05, -1.42, -1); curtain(X, WZ1, 1.42, 2.05, 1); tube([(X - .13, -2.2, WZ1 + .22), (X - .13, 2.2, WZ1 + .22)], .013, 'walnut', None, 12)
for y in (-2.22, 2.22): ball((X - .13, y, WZ1 + .22), .028, 'walnut', None, n=10)
for y in (-2.0, 0, 2.0): box((X - .06, y, WZ1 + .22), (.13, .02, .02), 'walnut')
log('objek', len(objs))

W_ = (-WY, WY, WZ0, WZ1)
finish(X, Y, Z, [(-1.52, 1.52, .87, 2.62)], ((-.84, -.17, -.44), 13, (1, .83, .62)), [(*W_, 150, (.72, .86, 1))], [((nx + .06, ny + .05, .82), 5, .04, (1, .72, .42)), ((.1, .1, 2.46), 34, .24, (1, .84, .62))],
  (rc[0] + RUN.x, rc[1] + RUN.y, .013, ra), (((-.3, -3.1, 1.9), (.1, 1.4, .7)), ((2.6, 3.0, 2.0), (-1.2, -1.6, .6)), ((-3.9, -2.9, 1.9), (2.4, 1.2, .8))), dict(sunCol=[1, .83, .62], sunI=13, out=[2.3, 2.25, 2.1]))
