"""Ruang keluarga malam hari: perapian bata, sofa kulit, TV, karpet persia, kota menyala di luar."""
from roomkit import *
X, Y, Z = 4.5, 3.6, 3.2; WIN = (-1.9, 1.9, .55, 2.75); BR = 'd8b36a'; NV = '2f4858'
shell(X, Y, Z, WIN, 'parket', None, 'wall', NV, None, 'ece7dc'); window(X, WIN, 3, 1, '2a2d30'); outside(X); trim(X, Y, .13, 'e9e4d8', Z, [(-3.65, -2.55)]); door(-3.1, Y, 'e9e4d8', 'e9e4d8')
# ===== perapian bata (dinding utara) =====
fx, fy = -.4, Y; box((fx, fy - .2, 1.6), (1.9, .4, 3.2), 'bata', None, .002)
box((fx, fy - .5, .06), (2.2, .5, .12), 'bata', None, .004); box((fx, fy - .36, 1.42), (2.15, .5, .09), 'walnut', None, .012)
quad((fx - .5, fy - .403, .12), (fx + .5, fy - .403, .12), (fx + .5, fy - .403, .95), (fx - .5, fy - .403, .95), 'matte', '0c0a09')
for a, w in ((-.56, .12), (.56, .12)): box((fx + a, fy - .47, .54), (w, .16, .84), 'bata', None, .003)
box((fx, fy - .47, 1.02), (1.24, .16, .14), 'bata', None, .003); box((fx, fy - .56, .14), (.9, .24, .03), 'chrome', '26292c', .004)
for i, (a, b, z, r) in enumerate(((-.2, -.5, .2, .06), (.15, -.52, .2, .065), (0, -.6, .19, .055), (-.05, -.53, .3, .055))): cyl((fx + a - .24, fy + b, z), r, .5, 'walnut', None, r * .9, rot=(0, math.pi / 2, (i - 1.5) * .18), seg=16)
for i in range(13):
    a = -.34 + i * .057; h = .16 + .22 * (1 - abs(i - 6) / 7) + R.uniform(-.04, .06); x, y = fx + a, fy - .52 + R.uniform(-.05, .05); w = .045
    sheet([[(x + math.sin(z * 9 + i) * .022 * z / h - w * math.sin(math.pi * min(1, .18 + z / h * .82)) ** .7, y, .27 + z), (x + math.sin(z * 9 + i) * .022 * z / h, y - .025 * (1 - z / h), .27 + z), (x + math.sin(z * 9 + i) * .022 * z / h + w * math.sin(math.pi * min(1, .18 + z / h * .82)) ** .7, y, .27 + z)] for z in np.linspace(0, h, 7)], 'emit', ['ff8a2a', 'ffb347', 'ff6a1a'][i % 3])
for q in (-1, 1): tube([(fx + q * .42, fy - .72, .12), (fx + q * .42, fy - .72, .38)], .016, 'chrome', '26292c', 8); ball((fx + q * .42, fy - .72, .4), .03, 'chrome', BR, n=8)
for i in range(4): tube([(fx + .78 + i * .035, fy - .58, .14), (fx + .78 + i * .035, fy - .5, .72)], .007, 'chrome', '26292c', 6)
lathe((-1.62, fy - .5, .0), [(0, .01), (.2, .01), (.24, .3), (.25, .31), (.23, .3), (.19, .02), (0, .02)][::-1], 'chrome', BR, seg=36, ang=60); [cyl((-1.62 - .2 + (i % 2) * .02, fy - .62 + (i % 3) * .11, .2 + (i // 3) * .1), .05, .4, 'walnut', None, rot=(0, math.pi / 2, (i % 2 - .5) * .3), seg=14) for i in range(6)]
# di atas perapian
poster((fx, fy - .415, 2.2), 1.05, 1.05, 0, 'x', 1, 'lukis')
[cyl((fx + a, fy - .4, 1.465), .035, h, 'gloss', 'f3ead6', seg=20) or ball((fx + a, fy - .4, 1.465 + h + .025), .014, 'emit', 'ffb75e', (1, 1, 2), n=8) for a, h in ((-.92, .16), (-.82, .1), (-.72, .21))]; lathe((fx + .85, fy - .4, 1.465), [(0, 0), (.06, 0), (.1, .1), (.05, .24), (.035, .3), (.05, .33), (.04, .33), (0, .2)], 'gloss', 'c0665a', seg=36); box((fx + .55, fy - .4, 1.56), (.18, .1, .19), 'walnut', None, .03); cyl((fx + .55, fy - .455, 1.57), .07, .008, 'gloss', 'f7f4ea', rot=(math.pi / 2, 0, 0), seg=28)
# ===== rak buku kiri-kanan perapian =====
def rak(x0, x1, zs, y=Y):
    w = x1 - x0; xc = (x0 + x1) / 2
    for x in (x0, xc, x1): box((x, y - .17, 1.35), (.035, .34, 2.7), 'matte', 'e9e4d8', .004)
    for z in zs: box((xc, y - .17, z), (w, .34, .035), 'matte', 'e9e4d8', .004)
    box((xc, y - .01, 1.35), (w, .02, 2.7), 'matte', '263a48', 0); box((xc, y - .2, 2.74), (w + .1, .42, .08), 'matte', 'e9e4d8', .015); box((xc, y - .19, .06), (w + .04, .38, .12), 'matte', 'e9e4d8', .004)
Zs = (.14, .56, .98, 1.4, 1.82, 2.24); rak(.75, 2.75, Zs)
bk = ['a63d40', '2f6690', 'e0a94a', '3f7d58', '5b4a72', 'c0665a', '20363f', 'd9c9a8', '7f9fb0', '8a5a3a']
for zi, z in enumerate(Zs):
    for c0 in (.78, 1.78):
        x = c0 + .02; n = R.integers(12, 19)
        for i in range(n):
            t = R.uniform(.022, .048); h = R.uniform(.22, .34); 
            if x + t > c0 + (.94 if (zi + int(c0)) % 3 else .55): break
            box((x + t / 2, Y - .16, z + .018 + h / 2), (t - .002, R.uniform(.18, .23), h), 'matte', bk[int(R.integers(0, 10))], .004); x += t
        if (zi + int(c0)) % 3 == 0:
            q = c0 + .77
            if zi % 3 == 0: plant((q, Y - .2, z + .018), .27, zi + 3, ['c0665a', 'f4f1ea', 'e0a94a'][zi % 3], 11)
            elif zi % 3 == 1: ball((q, Y - .18, z + .16), .11, 'globe', None, n=20); lathe((q, Y - .18, z + .018), [(0, 0), (.07, 0), (.02, .03), (0, .04)], 'chrome', BR)
            else: car((q, Y - .18, z + .018), .3, 'c8453a', .9)
# ===== TV + kabinet (dinding barat) =====
ty = .35; box((-X + .24, ty, .3), (.44, 2.3, .4), 'walnut', None, .008); [box((-X + .47, ty - .76 + i * .76, .3), (.02, .73, .36), 'walnut', None, .006) for i in range(3)]; [cyl((-X + .24 + a, ty + b, 0), .02, .1, 'walnut') for a in (-.15, .15) for b in (-1.05, 1.05)]
box((-X + .06, ty, 1.35), (.05, 1.86, 1.08), 'gloss', '0b0d0f', .008); quad((-X + .087, ty + .905, .845), (-X + .087, ty - .905, .845), (-X + .087, ty - .905, 1.855), (-X + .087, ty + .905, 1.855), 'layar', uv=[(1, .06), (0, .06), (0, .94), (1, .94)])
box((-X + .22, ty, .53), (.1, .9, .06), 'matte', '15181b', .015); box((-X + .24, ty - .8, .535), (.26, .3, .055), 'gloss', '15181b', .012); box((-X + .37, ty - .75, .54), (.004, .03, .008), 'emit', '7fc8ff', 0); plant((-X + .24, ty + .95, .5), .5, 14, 'f4f1ea', 16); [box((-X + .32, ty - .45 + q, .52), (.1, .15, .035), 'gloss', c, .015, (0, 0, .3 * q)) for q, c in ((-.12, 'f1f2f2'), (.12, '20262b'))]
# ===== sofa =====
def cush(p, s, col, rot=(0, 0, 0), mat='kulit', b=.07): return box(p, s, mat, col, b, rot, 5)
def sofa(p, rz, w, n, col):
    g = rot2(p, rz); r = (0, 0, rz); cush(g(0, 0, .2), (w, .9, .24), col, r, b=.04)
    for i in range(n): u = (w - .44) / n; x = -(w - .44) / 2 + u * (i + .5); cush(g(x, -.06, .40), (u - .01, .74, .2), col, r); cush(g(x, .30, .66), (u - .01, .22, .46), col, (-.16, 0, rz))
    cush(g(0, .4, .45), (w, .16, .72), col, r)
    for q in (-1, 1): cush(g(q * (w / 2 - .11), -.02, .38), (.22, .88, .52), col, r); [cyl(g(q * (w / 2 - .12), b, 0), .022, .09, 'walnut') for b in (-.36, .36)]
sofa((1.15, .35, 0), -math.pi / 2, 2.5, 3, '9a5a34'); sofa((-.9, -2.35, 0), math.pi, 1.75, 2, '9a5a34')
for p, c, r, m in (((1.25, 1.12, .66), 'c0665a', (.3, .25, -1.3), 'knit'), ((1.2, .78, .66), 'e0a94a', (.25, .1, -1.7), 'fabric'), ((1.25, -.42, .66), '5e8aa0', (.3, -.2, -1.5), 'knit'), ((-1.3, -2.5, .66), 'e9e2d3', (-.3, .1, .2), 'knit'), ((-.45, -2.5, .66), 'c0665a', (-.3, -.15, -.2), 'fabric')): pillow(p, (.2, .2, .075), m, c, r)
n = 22; sheet([[(1.0 + .03 * math.sin(v * 9) + (u - .5) * .9, -.62 + v * .55 + .01 * math.sin(u * 20), .56 + .012 * math.sin(u * 17 + v * 5) + (.12 * max(0, u - .72) / .28 if u > .72 else 0) * 1.4) for u in np.linspace(0, .86, n)] for v in np.linspace(0, 1, n)], 'knit', 'e9e2d3', tile=.25)
# ===== karpet persia, meja kopi =====
rx, ry = -.75, -.1; n = 41; u = np.linspace(-1, 1, n); sheet([[(rx + p * 1.75, ry + q * 1.2, .012 + .003 * mnoise.noise(Vector((p * 5, q * 5, 1)))) for p in u] for q in u], 'persia', uv=[((i + 1) / 2, (j + 1) / 2) for j in u for i in u])
for i in range(70): 
    for s in (-1, 1): y = ry - 1.18 + i * 2.36 / 69; box((rx + s * 1.79, y, .008), (.07, .012, .006), 'matte', 'e3cfa4', 0, (0, 0, R.uniform(-.25, .25)))
mx, my = -.75, -.1; lathe((mx, my, 0), [(0, .38), (.56, .38), (.58, .395), (.58, .42), (.56, .435), (0, .435)], 'walnut', None, seg=60); [tube([(mx + .4 * math.cos(a), my + .4 * math.sin(a), .39), (mx + .5 * math.cos(a), my + .5 * math.sin(a), 0)], .02, 'walnut', None, 10) for a in np.arange(.4, 6.5, 2.094)]
lathe((mx - .24, my + .22, .436), [(0, 0), (.09, 0), (.16, .06), (.155, .062), (.085, .01), (0, .008)], 'gloss', '7f9fb0', seg=36); [ball((mx - .24 + R.uniform(-.09, .09), my + .22 + R.uniform(-.09, .09), .48 + R.uniform(0, .04)), .022, 'matte', 'f3e6b8', (1, 1.1, .9), n=7, amp=.5) for _ in range(34)]
for i, (a, b, c, k) in enumerate(((.3, .25, 'c0665a', 0), (-.3, -.25, '5e8aa0', 0))): lathe((mx + a, my + b, .436), [(0, .004), (.034, .004), (.04, .09), (.045, .09), (.043, 0), (0, 0)][::-1], 'gloss', c); tube([(mx + a + .04, my + b, .515), (mx + a + .075, my + b, .5), (mx + a + .072, my + b, .465), (mx + a + .038, my + b, .455)], .006, 'gloss', c, 8)
[box((mx - .06, my - .32, .455 + i * .035), (.28 - i * .03, .2 - i * .01, .032), 'matte', c, .004, (0, 0, .3 + i * .2)) for i, c in enumerate(('2f6690', 'e0a94a'))]; box((mx + .1, my - .02, .447), (.055, .19, .02), 'gloss', '15181b', .008, (0, 0, .8))
# ===== kursi baca + lampu lantai + jendela =====
ax, ay = 3.1, 2.1; g = rot2((ax, ay, 0), 2.5 - math.pi); r = (0, 0, 2.5 - math.pi)
cush(g(0, .0, .34), (.66, .66, .2), '3f6b5f', r, 'fabric'); cush(g(0, .32, .74), (.72, .16, .86), '3f6b5f', (-.18, 0, r[2]), 'fabric'); [cush(g(q * .37, .02, .46), (.13, .66, .4), '3f6b5f', r, 'fabric', .05) for q in (-1, 1)]; [tube([g(a * .28, b * .26, .24), g(a * .32, b * .3, 0)], .018, 'walnut', None, 8) for a in (-1, 1) for b in (-1, 1)]; pillow(g(0, .16, .62), (.19, .19, .07), 'knit', 'e0a94a', (.9, 0, r[2]))
lx, ly = 3.95, 3.0; lathe((lx, ly, 0), [(0, 0), (.16, 0), (.16, .02), (.02, .04), (0, .04)], 'chrome', BR); tube([(lx, ly, .03), (lx, ly, 1.6)], .012, 'chrome', BR, 10); lathe((lx, ly, 1.5), [(.24, 0), (.17, .3)], 'emit', 'ffd9a0', seg=44)
lx2, ly2 = -2.6, -2.95; box((lx2, ly2, .27), (.5, .5, .5), 'walnut', None, .01); lathe((lx2, ly2, .52), [(0, 0), (.08, 0), (.11, .08), (.09, .2), (.02, .28), (.012, .38), (0, .38)], 'gloss', 'c0665a', seg=36); lathe((lx2, ly2, .86), [(.21, 0), (.14, .24)], 'emit', 'ffd9a0', seg=44)
curtain(X, 2.9, -2.75, -1.9, -1, 'c8a24a'); curtain(X, 2.9, 1.9, 2.75, 1, 'c8a24a'); tube([(X - .13, -2.9, 2.98), (X - .13, 2.9, 2.98)], .015, 'chrome', BR, 12); plant((3.9, -2.95, 0), 1.35, 31, 'c8b8a0', 24); box((X - .3, 0, .22), (.5, 3.2, .4), 'matte', 'e9e4d8', .008); cush((X - .3, 0, .46), (.48, 3.1, .1), '5e8aa0', mat='fabric', b=.04); [pillow((X - .2, y, .64), (.19, .19, .07), 'knit', c, (.35, .1, -math.pi / 2)) for y, c in ((-1.25, 'e0a94a'), (1.25, 'c0665a'))]
# ===== piano tegak (dinding selatan) =====
px, py = 1.9, -Y + .32; box((px, py, .62), (1.5, .3, 1.2), 'gloss', '17120f', .012); box((px, py + .25, .66), (1.46, .36, .08), 'gloss', '17120f', .01); box((px, py + .3, .715), (1.26, .16, .02), 'gloss', 'f7f5ee', .002); [box((px - .62 + i * .0247 * 1.02, py + .27, .73), (.013, .1, .02), 'gloss', '101010', .002) for i in range(50) if i % 7 not in (2, 6)]; [box((px + q * .7, py + .28, .32), (.06, .3, .62), 'gloss', '17120f', .008) for q in (-1, 1)]
box((px, py + .16, .92), (.5, .012, .3), 'matte', 'f7f4ea', .002, (-.2, 0, 0)); [box((px - .12 + .24 * (i % 2), py + .172, .84 + .035 * (i // 2)), (.2, .004, .003), 'matte', '2a2d30', 0, (-.2, 0, 0)) for i in range(8)]; box((px, py + .85, .46), (.7, .34, .08), 'kulit', '2a2522', .03, seg=4); [cyl((px + a * .3, py + .85 + b * .12, 0), .018, .43, 'gloss', '17120f') for a in (-1, 1) for b in (-1, 1)]
[cyl((px + a, py, 1.22), .03, h, 'gloss', 'f3ead6') or ball((px + a, py, 1.245 + h), .013, 'emit', 'ffb75e', (1, 1, 2), n=8) for a, h in ((-.6, .14), (-.5, .2))]; [(box((px + a, py + .02, 1.22 + h / 2), (w, .02, h), 'chrome', BR, .004, (-.1, 0, 0)), box((px + a, py + .034, 1.22 + h / 2), (w - .03, .008, h - .03), 'matte', c, 0, (-.1, 0, 0))) for a, w, h, c in ((.1, .2, .26, '8fa889'), (.38, .16, .2, 'c98a5b'))]
poster((px + .1, -Y + .015, 2.15), .95, .95, 1, 'x', -1, 'lukis'); poster((-.9, -Y + .015, 1.95), .85, .85, 2, 'x', -1, 'lukis')
# ===== mainan, lampu gantung =====
bear((.25, -1.9, 0), 1.0, .6)
castle_ = [((-2.55, 1.9), .2), ((-2.42, 1.93), .5), ((-2.5, 2.05), 1.1), ((-2.3, 2.1), .1)]; [cube((x, y, .0575), .115, i * 3, r) for i, ((x, y), r) in enumerate(castle_)]; cube((-2.485, 1.92, .1725), .115, 7, .3); car((-1.9, 1.55, 0), 2.2, '2f6690', 1.4); car((.1, -.95, .015), .7, 'e0a030', 1.1)
cx, cy = -.75, -.1; tube([(cx, cy, 2.72), (cx, cy, Z)], .01, 'chrome', BR, 8); ball((cx, cy, 2.7), .05, 'chrome', BR, n=10)
for i in range(6): a = i * math.pi / 3; tube([(cx, cy, 2.7), (cx + .3 * math.cos(a), cy + .3 * math.sin(a), 2.66), (cx + .48 * math.cos(a), cy + .48 * math.sin(a), 2.74)], .008, 'chrome', BR, 8); ball((cx + .48 * math.cos(a), cy + .48 * math.sin(a), 2.81), .065, 'emit', 'ffe2b0', n=14)
P = [(X - .16, -2.7 + 5.4 * t, 2.9 - .16 * abs(math.sin(t * math.pi * 4))) for t in np.linspace(0, 1, 90)]; tube(P, .003, 'matte', '26323a', 4); [ball((p[0], p[1], p[2] - .02), .014, 'emit', ['ffcf7a', 'ff9d6a', 'ffe9b8'][i % 3], n=6) for i, p in enumerate(P[2::4])]
paperplane((1.4, 1.5, 2.45), .17, (.3, .2, 2.2)); tube([(1.4, 1.5, 2.47), (1.4, 1.5, Z)], .002, 'matte', 'd8d8d4', 4); paperplane((1.0, 2.1, 2.2), .14, (-.3, .1, .6), 'e0a94a'); tube([(1.0, 2.1, 2.22), (1.0, 2.1, Z)], .002, 'matte', 'd8d8d4', 4)
log('objek', len(objs))
finish(X, Y, Z, [], None, [(*WIN, 16, (.42, .55, 1))], [((cx, cy, 2.6), 80, .3, (1, .74, .45)), ((lx, ly, 1.66), 34, .1, (1, .70, .40)), ((lx2, ly2, .98), 22, .09, (1, .70, .40)), ((fx, fy - .72, .42), 34, .12, (1, .46, .16)), ((-X + .55, ty, 1.35), 12, .35, (.5, .72, 1)), ((1.75, 2.95, 3.0), 12, .12, (1, .78, .5)), ((px, -3.0, 2.9), 12, .12, (1, .78, .5))],
  (mx + .02, my + .02, .437, .5), (((3.6, -3.0, 2.3), (-1.4, 1.2, .8)), ((-3.9, -2.6, 2.1), (1.6, 1.4, .8)), ((-2.6, 3.0, 2.2), (1.4, -1.4, .7))), dict(sunCol=[1, .74, .45], sunI=0, out=[1.5, 1.5, 1.7]))
