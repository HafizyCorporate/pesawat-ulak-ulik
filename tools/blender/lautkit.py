"""Alat bangun medan laut. Satuan = satuan game, X = arah jalur, Y = lintas jalur (game: -z), Z = atas, laut di z = 0.
Tiap medan: python laut_<nama>.py <tex_dir> <out_dir> <lm_size> <samples> [--preview file.png] [--nobake]"""
import bpy, bmesh, sys, os, math, json, time, numpy as np
from mathutils import Vector
from scipy.ndimage import map_coordinates
TEX, OUT, LM, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); NAMA = os.path.basename(sys.argv[0])[5:-3]
PREV = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None; NOBAKE = '--nobake' in sys.argv
os.makedirs(OUT, exist_ok=True); T0 = time.time(); log = lambda *a: print(f'[{time.time() - T0:.0f}s]', *a, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = np.random.default_rng(11); pi = math.pi
X, Y, Z = 118., 66., 44.; LANE = (-40., 0., 40.)
def lin(h): return np.array([((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))])
# nama: (tekstur, satuan per ubin)
MATS = dict(darat=(None, 9), rumput=('rumput', 11), daun=('daun', 3), benteng=('benteng', 4), papan=('papan', 2.4), cadas=('cadas', 10), es=('es', 9), aspal=('aspal', 7), puing=('puing', 9), hangus=('hangus', 8), plester=('plester', 6), batalama=('batalama', 4.5), betonlapis=('betonlapis', 5), betonretak=('betonretak', 6), pasir=('pasir', 10), batupasir=('batupasir', 5), tebing=('tebing', 11), kerikil=('kerikil', 10), salju=('salju', 9), seng=('seng', 3.4), kontainer=('kontainer', 3), karat=('karat', 4), genteng=('genteng', 5), polos=(None, 1), logam=(None, 1), kaca=(None, 1), pijar=(None, 1), air=(None, 1))
_vol = np.random.default_rng(3).random((48, 48, 48)).astype(np.float32)
def derau(P, f, o=3):
    """derau nilai 3D bertingkat, 0..1"""
    s = 0; a = 1; t = 0; P = np.asarray(P, float).reshape(-1, 3)
    for i in range(o): s = s + a * map_coordinates(_vol, ((P * f * 2 ** i + 7.3 * i).T) % 48, order=1, mode='grid-wrap'); t += a; a *= .5
    return s / t
ACC = {m: dict(P=[], U=[], C=[]) for m in MATS}; SOLID = []; ASAP = []; API = []; LAMPU = []; JAUH = []
def add(mat, P, col='ffffff', U=None, kotor=1.):
    """P: (n,4,3) segi empat; U: posisi untuk uv (bawaan = P) atau uv jadi (n,4,2)"""
    P = np.asarray(P, float).reshape(-1, 4, 3); c = lin(col) if isinstance(col, str) else np.asarray(col, float); Q = P if U is None else np.asarray(U, float)
    if Q.shape[-1] == 3:
        N = np.abs(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); a = N.argmax(1); u = np.where(a[:, None] == 0, Q[..., 1], Q[..., 0]); v = np.where(a[:, None] == 2, Q[..., 1], Q[..., 2]); Q = np.stack([u, v], -1) / MATS[mat][1]
    d = derau(P, .11, 4).reshape(-1, 4, 1); e = derau(P, .9, 2).reshape(-1, 4, 1); low = np.clip(1 - P[..., 2:3] / 2.2, 0, 1); k = 1 + kotor * ((d - .5) * .95 + (e - .5) * .3 - .16 * low)
    ACC[mat]['P'].append(P); ACC[mat]['U'].append(Q); ACC[mat]['C'].append(np.clip(np.broadcast_to(c, P.shape) * k, .004, 1.6))
def rz_(a): c, s = math.cos(a), math.sin(a); return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
_BX = np.array([[[-1, -1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1]], [[1, 1, -1], [-1, 1, -1], [-1, 1, 1], [1, 1, 1]], [[1, -1, -1], [1, 1, -1], [1, 1, 1], [1, -1, 1]], [[-1, 1, -1], [-1, -1, -1], [-1, -1, 1], [-1, 1, 1]], [[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], [[-1, 1, -1], [1, 1, -1], [1, -1, -1], [-1, -1, -1]]], float) * .5
def box(mat, p, s, col='ffffff', rz=0, M=None, atas=None, bawah=True, kotor=1.):
    L = _BX * np.array(s, float); W = L @ (rz_(rz) if M is None else M) + np.array(p, float); n = 6 if bawah else 5; U = L + np.array(p, float)
    if atas: add(mat, W[[0, 1, 2, 3] + ([5] if bawah else [])], col, U[[0, 1, 2, 3] + ([5] if bawah else [])], kotor); add(atas, W[4:5], 'ffffff', U[4:5], kotor * .6)
    else: add(mat, W[:n], col, U[:n], kotor)
def acakM(r=1.): a, b, c = R.uniform(-1, 1, 3) * r * np.array([pi, 1, 1]); ca, sa, cb, sb, cc, sc_ = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c); return (np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, cc, -sc_], [0, sc_, cc]])).T
def grid(mat, P, col='ffffff', uv=None, kotor=1., flip=False, luar=None):
    P = np.asarray(P, float); q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 3); u = None
    if uv is not None: uv = np.asarray(uv, float); u = np.stack([uv[:-1, :-1], uv[:-1, 1:], uv[1:, 1:], uv[1:, :-1]], 2).reshape(-1, 4, 2)
    if flip: q = q[:, ::-1]; u = u[:, ::-1] if u is not None else None
    if luar is not None:   # semua muka menjauhi titik ini
        N = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); b = (N * (q.mean(1) - np.array(luar))).sum(1) < 0; q = np.where(b[:, None, None], q[:, ::-1], q)
    add(mat, q, col, u, kotor)
def pipa(mat, pts, r, col='ffffff', n=8, r2=None, kotor=1.):
    pts = np.asarray(pts, float); rows = []; m = len(pts); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    for i, p in enumerate(pts): t = pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]; t /= np.linalg.norm(t); a = np.cross(t, (0, 0, 1) if abs(t[2]) < .95 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(t, a); q = np.linspace(0, 2 * pi, n + 1)[:, None]; rr = r if r2 is None else r + (r2 - r) * i / (m - 1); rows.append(p + (a * np.cos(q) + b * np.sin(q)) * rr)
    T = MATS[mat][1]; k = max(1, round(2 * pi * r / T)); grid(mat, rows, col, [[(j / n * k, l / T) for j in range(n + 1)] for l in L], kotor)
def tabung(mat, p, r, h, col='ffffff', n=20, r2=None, tutup=True, atas=None):
    r2 = r if r2 is None else r2; pipa(mat, [(p[0], p[1], p[2]), (p[0], p[1], p[2] + h * .5), (p[0], p[1], p[2] + h)], r, col, n, r2)
    if tutup: a = np.linspace(0, 2 * pi, n + 1); c = np.array(p) + [0, 0, h]; add(atas or mat, [[c, c + [r2 * math.cos(a[i]), r2 * math.sin(a[i]), 0], c + [r2 * math.cos(a[i + 1]), r2 * math.sin(a[i + 1]), 0], c + [r2 * math.cos(a[min(i + 2, n)]), r2 * math.sin(a[min(i + 2, n)]), 0]] for i in range(0, n, 2)], col)
def solid(cx, cy, z0, z1, hx, hy, rz=0): SOLID.append((cx, cy, z0, z1, hx, hy, rz))
def batu(mat, p, s, col='ffffff', n=12, amp=.55, f=.5, seed=0, atas=None):
    """bongkah batu: bola berderau; s = setengah ukuran"""
    a, b = np.meshgrid(np.linspace(0, 2 * pi, 2 * n + 1), np.linspace(-pi / 2, pi / 2, n + 1)); D = np.stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)], -1); D[:, -1] = D[:, 0]; k = 1 + amp * 2 * (derau(D * 2.2 + seed * 3.7 + 9, f * 1.6, 3).reshape(D.shape[:2] + (1,)) - .5); k = np.round(k * 7) / 7 * .5 + k * .5; P = D * k * np.array(s) + np.array(p); q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 3)
    if atas: N = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); up = N[:, 2] / np.maximum(np.linalg.norm(N, axis=1), 1e-6) > .55; add(atas, q[up], 'ffffff', kotor=.5) if up.any() else 0; q = q[~up]
    add(mat, q, col)
TEMA = dict(lantai='puing', atas=None, dinding=[('plester', 'cfc4b4'), ('plester', 'b7b9b4'), ('batalama', 'e2d8d0'), ('betonlapis', 'cfcac2')], slab='betonretak', reruntuhan=[('betonretak', 'c9c4bb'), ('batalama', 'd8c8bc'), ('plester', 'c4beb4')])
TEMA['atas'] = None
def puing(x, y, r, h, n=26, api=False):
    """gundukan reruntuhan + bongkahan + besi beton"""
    a = np.linspace(0, 2 * pi, 19); rr = np.linspace(0, 1, 6); P = np.array([[(x + r * q * math.cos(t) * (1 + .22 * math.sin(3 * t + x)), y + r * q * math.sin(t) * (1 + .2 * math.cos(2 * t + y)), h * (1 - q) ** 1.25 - .05) for t in a] for q in rr[::-1]]); P[..., 2] += (derau(P, .7, 2).reshape(P.shape[:2]) - .5) * h * .5 * (rr[::-1, None] < .95); P[:, -1] = P[:, 0]; grid(TEMA['atas'] or 'puing', P, 'ffffff')
    for i in range(n):
        q = R.uniform(0, 1) ** .7; t = R.uniform(0, 2 * pi); s = R.uniform(.25, 1.0) * (1.25 - .7 * q) * min(1.4, r / 5 + .4); m, c = TEMA['reruntuhan'][R.integers(len(TEMA['reruntuhan']))]; box(m, (x + r * q * math.cos(t), y + r * q * math.sin(t), h * (1 - q) ** 1.25 + s * .1), (s * R.uniform(.8, 2.4), s * R.uniform(.6, 1.4), s * R.uniform(.25, .7)), c, M=acakM(.55), atas=TEMA['atas'])
    for i in range(n // 4): q = R.uniform(0, .7) * r; t = R.uniform(0, 2 * pi); b = np.array([x + q * math.cos(t), y + q * math.sin(t), h * .4]); d = R.uniform(-1, 1, 3) * [1.4, 1.4, .5] + [0, 0, 1.6]; pipa('logam', [b, b + d * .6, b + d + R.uniform(-.4, .4, 3)], .035, '4a3428', 4)
    if api: API.append((x, y, h * .8, min(2.4, r * .4))); LAMPU.append(((x, y, h + 1.6), 900, 1.0, (1, .42, .12)))
BAY, LT = 1.25, 1.2
def add_luar(m, P, col, c):
    P = np.asarray(P, float).reshape(-1, 4, 3); N = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); b = (N * (P.mean(1) - np.array(c))).sum(1) < 0; add(m, np.where(b[:, None, None], P[:, ::-1], P), col)
def gedung(x, y, nx, ny, nf, gaya=0, rusak=.5, seed=1, arah=None, col=None, jendela=(.62, .68), balkon=False, sisi='NSEW', gosong=.25, atap=None):
    """gedung dari sel: sel padat, sel terbuka (dinding jebol, lantai kelihatan), dan sel yang runtuh"""
    g = np.random.default_rng(seed); m, c0 = TEMA['dinding'][gaya % len(TEMA['dinding'])]; c0 = col or c0; I, J = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij'); ci, cj = arah if arah else (g.choice([0, nx - 1]), g.choice([0, ny - 1])); d = np.hypot((I - ci) / nx, (J - cj) / ny); h = np.clip(np.round(nf * (1 - rusak * 1.25 * np.exp(-(d / (.28 + .4 * rusak)) ** 2)) + g.uniform(-.7, .7, d.shape) * (rusak > .15)), 1, nf).astype(int)
    S = np.arange(nf)[None, None] < h[..., None]; O = np.zeros_like(S); dd = d[..., None] + g.uniform(-.12, .12, S.shape); O |= S & (dd < .30 + .25 * rusak) & (np.arange(nf)[None, None] > 0) if rusak > .1 else False
    for _ in range(int(rusak * nx * ny * nf * .02) + (rusak > .2)): i, j, k = g.integers(nx), g.integers(ny), g.integers(1, max(2, nf)); O[max(0, i - 1):i + 1, max(0, j - 1):j + 1, k:k + 2] = True
    O &= S; D = S & ~O; x0, y0 = x - nx * BAY / 2, y - ny * BAY / 2; w, hh = jendela; W_, F_, K_, IN = [], [], [], {}; soot = []; ip = [('d8cba8'), ('9fb3b0'), ('c9a68c'), ('c8c4bb'), ('a7ad92')]
    get = lambda A, i, j, k: 0 <= i < nx and 0 <= j < ny and 0 <= k < nf and A[i, j, k]
    for i in range(nx):
        for j in range(ny):
            for k in range(nf):
                if not S[i, j, k]: continue
                cx, cy, z = x0 + (i + .5) * BAY, y0 + (j + .5) * BAY, k * LT
                if O[i, j, k]:
                    if get(D, i, j, k + 1): box(TEMA['slab'], (cx, cy, z + LT - .08), (BAY, BAY, .16), 'b5afa4')
                    if k: box(TEMA['slab'], (cx, cy, z), (BAY, BAY, .24), 'cfc9be')
                    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        if g.random() < .4: box(TEMA['slab'], (cx + sx * (BAY / 2 - .12), cy + sy * (BAY / 2 - .12), z + LT / 2), (.22, .22, LT), 'c4beb3', bawah=False)
                    continue
                for (di, dj, nm) in ((1, 0, 'E'), (-1, 0, 'W'), (0, 1, 'N'), (0, -1, 'S')):
                    if get(D, i + di, j + dj, k): continue
                    n = np.array([di, dj, 0.]); t = np.array([-dj, di, 0.]); up = np.array([0, 0, 1.]); o = np.array([cx, cy, z + LT / 2]) + n * BAY / 2; q = lambda a, b, e=0.: o + t * a + up * b + n * e; a, b = BAY / 2, LT / 2
                    if get(O, i + di, j + dj, k) or (0 <= i + di < nx and 0 <= j + dj < ny): IN.setdefault(ip[(i * 3 + j * 5 + k) % 5], []).append([q(-a, -b), q(a, -b), q(a, b), q(-a, b)]); continue
                    if nm not in sisi: W_.append([q(-a, -b), q(a, -b), q(a, b), q(-a, b)]); continue
                    ww, wh = w / 2 * (1.0 if k else 1.25), hh / 2 * (1 if k else 1.15); br = g.random() < .12 + .3 * rusak; r = .3
                    if br: ww *= g.uniform(1.1, 1.5); wh *= g.uniform(1.0, 1.35)
                    ww = min(ww, a - .1); wh = min(wh, b - .1); W_ += [[q(-a, -b), q(a, -b), q(a, -wh), q(-a, -wh)], [q(-a, wh), q(a, wh), q(a, b), q(-a, b)], [q(-a, -wh), q(-ww, -wh), q(-ww, wh), q(-a, wh)], [q(ww, -wh), q(a, -wh), q(a, wh), q(ww, wh)]]
                    F_ += [[q(-ww, -wh), q(ww, -wh), q(ww, -wh, -r), q(-ww, -wh, -r)], [q(-ww, wh, -r), q(ww, wh, -r), q(ww, wh), q(-ww, wh)], [q(-ww, -wh, -r), q(-ww, wh, -r), q(-ww, wh), q(-ww, -wh)], [q(ww, -wh), q(ww, wh), q(ww, wh, -r), q(ww, -wh, -r)]]; K_.append([q(-ww, -wh, -r), q(ww, -wh, -r), q(ww, wh, -r), q(-ww, wh, -r)])
                    if br and g.random() < gosong: soot.append([q(-ww * 1.25, wh * .9, .02), q(ww * 1.25, wh * .9, .02), q(ww * 1.5, b + .7, .02), q(-ww * 1.5, b + .7, .02)])
                    if not br and k and g.random() < .8: box('polos', q(0, 0, -r + .04), (.07 if di else ww * 2, ww * 2 if di else .07, .06), '3a3833', bawah=False)
                    if balkon and k and (i + j) % 2 == 0 and g.random() > rusak * .7: box(TEMA['slab'], q(0, -b + .1, .42), (.85 if di else 1.7, 1.7 if di else .85, .14), 'cfc9be', atas=TEMA['atas']); box('logam', q(0, -b + .5, .82), (.05 if di else 1.7, 1.7 if di else .05, .7), '3b3a38')
                if not get(S, i, j, k + 1): box(TEMA['slab'], (cx, cy, z + LT - .06), (BAY + .02, BAY + .02, .26), 'bdb7ac', atas=TEMA['atas'] or atap)
                if not get(S, i, j, k + 1) and rusak > .2 and g.random() < .5:
                    e = g.uniform(.3, 1.2); [pipa('logam', [(cx + u, cy + v, z + LT), (cx + u * 1.1 + g.uniform(-.2, .2), cy + v * 1.1, z + LT + e)], .03, '4a3428', 4) for u, v in g.uniform(-.8, .8, (2, 2))]; m2, c2 = TEMA['reruntuhan'][0]; box(m2, (cx + g.uniform(-.5, .5), cy + g.uniform(-.5, .5), z + LT + .15), (g.uniform(.4, 1.3), g.uniform(.3, .8), g.uniform(.2, .6)), c2, M=acakM(.4), atas=TEMA['atas'])
    for i in range(nx):
        for j in range(ny):
            if D[i, j].any(): t = np.nonzero(D[i, j])[0]; [solid(x0 + (i + .5) * BAY, y0 + (j + .5) * BAY, k * LT, (k + 1) * LT, BAY / 2, BAY / 2) for k in t]
    if W_: add(m, W_, c0)
    if F_: add(m, F_, lin(c0) * .8)
    if K_: add('kaca', K_, '14171a', kotor=.6)
    if soot: add('hangus', soot, '6b6661')
    for c, q in IN.items(): add('plester', q, c)
    # lis lantai dasar + lis atap bagian yang utuh
    zt = LT * 1.02
    for sx, sy, lx, ly in ((0, -1, nx, 0), (0, 1, nx, 0), (-1, 0, 0, ny), (1, 0, 0, ny)):
        for k in range(lx or ly):
            i, j = (k, 0 if sy < 0 else ny - 1) if lx else (0 if sx < 0 else nx - 1, k)
            if get(D, i, j, 0) and get(D, i, j, 1): box(TEMA['slab'], (x0 + (i + .5) * BAY + sx * (BAY / 2 + .08), y0 + (j + .5) * BAY + sy * (BAY / 2 + .08), zt), (BAY if lx else .22, BAY if ly else .22, .22), 'd8d2c6', atas=TEMA['atas'])
            if h[i, j] >= nf - 1 and get(D, i, j, h[i, j] - 1): z = h[i, j] * LT; box(m, (x0 + (i + .5) * BAY + sx * (BAY / 2 - .1), y0 + (j + .5) * BAY + sy * (BAY / 2 - .1), z + .4), (BAY if lx else .3, BAY if ly else .3, .8), c0, atas=TEMA['atas']); box(TEMA['slab'], (x0 + (i + .5) * BAY + sx * (BAY / 2 + .12), y0 + (j + .5) * BAY + sy * (BAY / 2 + .12), z - .05), (BAY if lx else .34, BAY if ly else .34, .3), 'd8d2c6')
    if rusak > .3: puing(x0 + (ci + .5) * BAY + (1.6 if ci else -1.6), y0 + (cj + .5) * BAY + (1.6 if cj else -1.6), 3.2 + 2.2 * rusak, 1.2 + 1.6 * rusak, 22)
    for _ in range(2 + nx * ny // 12):
        i, j = g.integers(nx), g.integers(ny)
        if h[i, j] >= nf - 1 and D[i, j, h[i, j] - 1]: z = h[i, j] * LT + .1; k = g.integers(3); p = (x0 + (i + .5) * BAY, y0 + (j + .5) * BAY); box('seng', (*p, z + .45), (1.3, 1.0, .9), 'a9aca8', atas=TEMA['atas']) if k == 0 else tabung('karat', (*p, z), .6, 1.4, 'd8c8b8', 14, atas=TEMA['atas']) if k == 1 else pipa('logam', [(*p, z), (*p, z + g.uniform(2, 4))], .05, '33312e', 5)
def hanggar(x, y, L, r, rz=0, seed=1, mat='seng', col='b9bdb8', lubang=.1, tinggi=1.0, karat=.25):
    """hanggar lengkung terbuka dua ujung (terowongan)"""
    g = np.random.default_rng(seed); M = rz_(rz); T = lambda a, b, z: np.array([a, b, 0]) @ M + [x, y, z]; nl = round(L / 2.5); na = 14; an = np.linspace(0, pi, na + 1); hole = g.random((nl, na)) < lubang * 2 * (derau(np.stack(np.meshgrid(np.arange(na), np.arange(nl)), -1).reshape(-1, 2) @ np.array([[1, 0, 0], [0, 1, 0]]) + seed, .35, 2).reshape(nl, na) > .5); hole[:, :2] = hole[:, -2:] = False
    Q = {'a': [], 'b': []}; UQ = {'a': [], 'b': []}
    for i in range(nl):
        for j in range(na):
            if hole[i, j]: continue
            l0, l1 = -L / 2 + i * L / nl, -L / 2 + (i + 1) * L / nl; P = lambda l, q, k: T(l, -k * math.cos(an[q]), k * math.sin(an[q]) * tinggi); t = 'b' if g.random() < karat else 'a'; u0, u1 = an[j] * r / 3.4, an[j + 1] * r / 3.4; uv = [(u0, l0 / 3.4), (u0, l1 / 3.4), (u1, l1 / 3.4), (u1, l0 / 3.4)]
            Q[t] += [[P(l0, j, r), P(l1, j, r), P(l1, j + 1, r), P(l0, j + 1, r)], [P(l0, j, r - .12), P(l0, j + 1, r - .12), P(l1, j + 1, r - .12), P(l1, j, r - .12)]]; UQ[t] += [uv, [uv[0], uv[3], uv[2], uv[1]]]
    for t, m, c in (('a', mat, col), ('b', 'karat', 'ffffff')):
        if Q[t]:
            q = np.array(Q[t]); N = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); up = (N[:, 2] / np.linalg.norm(N, axis=1) > .6) & (np.arange(len(q)) % 2 == 0)
            if TEMA['atas'] and up.any(): add(TEMA['atas'], q[up] + [0, 0, .1], 'ffffff', kotor=.5)
            add(m, q, c, np.array(UQ[t]))
    for e in (-1, 1): add('karat', [[T(e * L / 2, -(r - .12) * math.cos(a), (r - .12) * math.sin(a) * tinggi), T(e * L / 2, -r * math.cos(a), r * math.sin(a) * tinggi), T(e * L / 2, -r * math.cos(b), r * math.sin(b) * tinggi), T(e * L / 2, -(r - .12) * math.cos(b), (r - .12) * math.sin(b) * tinggi)][::e] for a, b in zip(an[:-1], an[1:])], 'ffffff')
    for i in range(0, nl + 1, 2): l = -L / 2 + i * L / nl; pipa('logam', [T(l, -(r - .25) * math.cos(a), (r - .25) * math.sin(a) * tinggi) for a in np.linspace(0, pi, 13)], .16, '4a4a46', 6)
    for s in (-1, 1): box(TEMA['slab'], T(0, s * r, .5), (L, .7, 1.0), 'bdb7ac', rz)
def drum(x, y, n=3):
    for i in range(n): p = (x + R.uniform(-1, 1), y + R.uniform(-1, 1), 0); c = ['8a3a2c', '3e5146', '8c7a3a'][R.integers(3)]; tabung('karat', p, .32, .95, c, 14); [pipa('karat', [(p[0], p[1], z), (p[0], p[1], z + .05)], .345, c, 14) for z in (.3, .62)]
def petik(x, y, rz, w=1.2, n=3):
    for i in range(n): box('karat' if i == 2 else 'polos', (x + R.uniform(-.7, .7), y + R.uniform(-.7, .7), w * .3 + (i == 2) * w * .62), (w * 1.5, w * .8, w * .62), ['5b5a3c', '4a4c38', '6a6148'][i % 3], rz + R.uniform(-.3, .3), atas=TEMA['atas'])
def kontainer(x, y, z, rz, col, buka=False, L=6.4, w=2.6, h=2.8):
    M = rz_(rz); T = lambda a, b, c: np.array([a, b, 0]) @ M + [x, y, z + c]; t = .07
    if not buka: box('kontainer', T(0, 0, h / 2), (L, w, h), col, rz, atas=TEMA['atas']); solid(x, y, z, z + h, L / 2, w / 2, rz)
    else: [box('kontainer', T(0, s * w / 2, h / 2), (L, t, h), col, rz) for s in (-1, 1)]; box('kontainer', T(0, 0, h), (L, w, t), col, rz); box('karat', T(0, 0, .05), (L, w, .1), 'ffffff', rz)
    for a in (-1, 1):
        for b in (-1, 1): box('kontainer', T(a * L / 2, b * w / 2, h / 2), (.18, .18, h + .06), lin(col) * .7, rz)
        [box('kontainer', T(0, a * w / 2, c), (L, .16, .16), lin(col) * .7, rz) for c in (.05, h)]
    if not buka: box('kontainer', T(L / 2 + .02, 0, h / 2), (.04, .08, h - .3), lin(col) * .5, rz); [box('logam', T(L / 2 + .05, b, h / 2), (.05, .05, h - .3), '8d9093', rz) for b in (-.7, -.4, .4, .7)]
def pinus(x, y, h, salju=True, gosong=False):
    pipa('polos', [(x, y, 0), (x, y, h * .5), (x, y, h)], .035 * h, '3a2a20' if not gosong else '1c1917', 7, .01)
    if gosong: [pipa('polos', [(x, y, z), (x + math.cos(a) * (h - z) * .22, y + math.sin(a) * (h - z) * .22, z + .3)], .05, '1c1917', 4, .01) for z in np.linspace(h * .25, h * .9, 9) for a in [R.uniform(0, 6.28)]]; return
    for i in range(7):
        z = h * (.16 + .115 * i); r = h * .27 * (1 - i / 7.6); a = np.linspace(0, 2 * pi, 15); j = 1 + .28 * np.where(np.arange(15) % 2, 1, -1) * 1.; j[-1] = j[0]; w = R.uniform(0, 6)
        P = np.array([[(x + r * k * jj * math.cos(b + w), y + r * k * jj * math.sin(b + w), z + h * .2 * (1 - k) - (.03 * h if k == 1 and q % 2 else 0)) for q, (b, jj) in enumerate(zip(a, j))] for k in (1, .55, .04)]); grid('salju' if salju and i % 2 else 'polos', P, 'e8eef4' if salju and i % 2 else '2c3d2e'); PI = (P[:2] - [x, y, 0]) * [.985, .985, 1] + [x, y, -.05]; grid('polos', PI[::-1], '1d2a20')
def cerobong(x, y, h, r=1.5, patah=False, m='batalama', col='d8c8bc'): tabung(m, (x, y, 0), r, h, col, 22, r * .72, True, 'kaca'); [pipa('betonretak', [(x, y, z), (x, y, z + .4)], r * (1 - .28 * z / h) + .1, 'cfc9be', 22) for z in (h * .3, h * .6, h - .6)]; solid(x, y, 0, h, r * .7, r * .7)
def jauh(n=150, h=(6, 34), col=(.10, .085, .075), haze=(.6, .42, .3), sun=(.3, .5, .4), seed=5, bentuk='kota', tanah_=(.09, .075, .065)):
    """siluet di kejauhan: tanpa lightmap, warna dihitung langsung"""
    g = np.random.default_rng(seed); s = np.array(sun) / np.linalg.norm(sun); Q = []
    for i in range(n):
        a = g.uniform(0, 2 * pi); d = g.uniform(1.75, 3.1); x, y = X * d * math.cos(a) * 1.12, Y * d * math.sin(a) * 1.35
        if abs(x) < X + 40 and abs(y) < Y + 42: continue
        w, e, hh = g.uniform(5, 14), g.uniform(5, 14), g.uniform(*h) * (.7 + .5 * g.random())
        if bentuk == 'kota':
            r = g.uniform(-.2, .2); P = _BX[:5] * [w, e, hh] @ rz_(r) + [x, y, hh / 2 - .5]; tp = g.uniform(.55, 1, 4); P[..., 2] = np.where(P[..., 2] > 0, P[..., 2] * np.where(P[..., 0] > x, tp[0], tp[1]) * np.where(P[..., 1] > y, tp[2], 1), P[..., 2])
        else: t = np.linspace(0, 2 * pi, 11); z = np.linspace(0, 1, 5); q = np.array([[(x + w * 2 * (1 - u ** 1.3 * .93) * math.cos(b) * (1 + .2 * math.sin(3 * b + i)), y + e * 2 * (1 - u ** 1.3 * .93) * math.sin(b), hh * u * (1 + .12 * math.sin(2 * b + i)) - 1) for b in t] for u in z]); P = np.concatenate([np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], 2).reshape(-1, 4, 3), [[q[-1, 0], q[-1, 3], q[-1, 5], q[-1, 8]]]])
        N = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); l = .55 + .9 * np.clip(N @ s, 0, 1) + .15 * N[:, 2]; Q.append((P, np.repeat((np.array(col) * g.uniform(.8, 1.25) * l[:, None])[:, None], 4, 1)))
    JAUH.append((np.concatenate([q[0] for q in Q]), np.concatenate([q[1] for q in Q])))
PULAU = []
def pulau(cx, cy, rx, ry, h, seed=0, landai=.35, tajam=1.2, rz=0): PULAU.append((cx, cy, rx, ry, h, seed, landai, tajam, rz))
def tinggi(x, y):
    """ketinggian daratan di titik x,y (bisa larik)"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); G = np.stack([x, y, np.zeros_like(x)], -1); H = np.full(x.shape, -3.); n1 = derau(G, .16, 3).reshape(x.shape) - .5; n2 = derau(G + 50, .5, 3).reshape(x.shape) - .5
    for cx, cy, rx, ry, h, sd, ld, tj, rz in PULAU: u, v = x - cx, y - cy; c, s = math.cos(rz), math.sin(rz); u, v = u * c + v * s, -u * s + v * c; q = np.hypot(u / rx, v / ry); a = np.arctan2(v / ry, u / rx); q = q * (1 + .10 * np.sin(3 * a + sd) + .06 * np.sin(5 * a + sd * 2.3)) + n1 * .34; t = np.clip(1 - q, -1, 1); d = np.where(t < ld, t / ld * .9, .9 + (h - .9) * (1 - (1 - np.clip((t - ld) / (1 - ld), 0, 1)) ** tj)); d = d + n2 * h * .28 * np.clip((t - ld * .7) * 4, 0, 1); d = np.where(t < 0, t * 9, d); H = np.maximum(H, d)
    return H
def darat(warna=('d9c79a', '5c6b34', '7d776a'), batas=(1.0, .62)):
    """jaring pulau; bahan 'darat' dicampur di game menurut ketinggian dan kemiringan. warna = (bawah, tengah, tebing) untuk pantulan cahaya"""
    gx = np.arange(-X - 34, X + 34.1, 1.); gy = np.arange(-Y - 34, Y + 34.1, 1.); A, B = np.meshgrid(gx, gy); H = tinggi(A, B); P = np.dstack([A, B, H]); q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 3); q = q[q[..., 2].max(1) > -1.1]; N = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); ny = N[:, 2] / np.linalg.norm(N, axis=1); z = q[..., 2].mean(1); w = np.array([lin(c) for c in warna]); c = np.where((z < batas[0])[:, None], w[0], w[1]); c = np.where((ny < batas[1])[:, None], w[2], c); add('darat', q, c[:, None], kotor=.0); return q
def letak(x, y, dz=0): return (x, y, float(tinggi(x, y)) + dz)
def sebar(n, cx, cy, rx, ry, zmin, zmax, fn, seed=1, jarak=1.2, lereng=.9):
    """taburkan benda di daratan antara ketinggian zmin..zmax"""
    g = np.random.default_rng(seed); T = []
    for _ in range(n * 14):
        if len(T) >= n: break
        a = g.uniform(0, 2 * pi); r = math.sqrt(g.random()); x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a); z = float(tinggi(x, y))
        if not zmin < z < zmax or any(math.hypot(x - t[0], y - t[1]) < jarak for t in T + HINDAR_(x, y)): continue
        if abs(float(tinggi(x + .5, y)) - z) + abs(float(tinggi(x, y + .5)) - z) > lereng: continue
        T.append((x, y)); fn(x, y, z, g)
HINDAR = []
def HINDAR_(x, y): return [(x, y)] if any(math.hypot(x - a, y - b) < r for a, b, r in HINDAR) else []
def palem(x, y, z, g, h=None):
    h = h or g.uniform(2.6, 4.6); a = g.uniform(0, 2 * pi); m = g.uniform(.1, .45) * h; t = np.linspace(0, 1, 6); P = [(x + math.cos(a) * m * u * u, y + math.sin(a) * m * u * u, z - .2 + h * u) for u in t]; pipa('polos', P, .13, '6d5a44', 6, .07); T = np.array(P[-1]); Q = []; n = 9
    for i in range(n):
        b = i * 2 * pi / n + g.uniform(-.25, .25); l = g.uniform(1.25, 1.75) * (.75 + h * .08); e = g.uniform(.1, .5); d = np.array([math.cos(b), math.sin(b), 0]); s = np.array([-d[1], d[0], 0]); k = np.linspace(0, 1, 6); C = [T + d * l * u + np.array([0, 0, e * l * u * 1.3 - l * .95 * u * u]) for u in k]; w = [.05, .26, .33, .29, .18, .02]
        for j in range(5):
            for sg in (-1, 1): A = C[j]; B = C[j + 1]; q = [A, B, B + s * sg * w[j + 1] + [0, 0, -w[j + 1] * .55], A + s * sg * w[j] + [0, 0, -w[j] * .55]]; Q += [q, q[::-1]]
    c = lin(['5f8f3a', '4f8238', '7a9a44'][int(g.integers(3))]) * 2.4; add('daun', Q, c, kotor=.4)
def semak(x, y, z, g, s=None, col=None): s = s or g.uniform(.45, 1.0); batu('daun', (x, y, z + s * .35), (s, s * g.uniform(.8, 1.1), s * .8), lin(col or ['7fa05a', '6b9050', '8aa860'][int(g.integers(3))]) * 1.9, 5, .5, .8, int(g.integers(99)))
def pohon(x, y, z, g, s=None, col=None):
    s = s or g.uniform(.8, 1.4); pipa('polos', [(x, y, z - .2), (x + .1 * s, y, z + 1.3 * s)], .12 * s, '5a4634', 6, .08 * s); [batu('daun', (x + g.uniform(-.5, .5) * s, y + g.uniform(-.5, .5) * s, z + (1.5 + i * .5) * s), (s * (.95 - i * .2), s * (.9 - i * .2), s * .62), lin(col or ['5f8a44', '6f9a4c', '55803e'][int(g.integers(3))]) * 1.9, 6, .5, .8, int(g.integers(99))) for i in range(3)]
def mercusuar(x, y, z, h=9, r=1.05, nyala=True, col=('e8e4da', 'b23a2c'), patah=False):
    n = 6; f = lambda u: r * (1 - .38 * u); [pipa('plester', [(x, y, z + h * i / n), (x, y, z + h * (i + 1) / n)], f(i / n), col[i % 2], 22, f((i + 1) / n)) for i in range(n - (2 if patah else 0))]; tabung('betonlapis', (x, y, z - .6), r * 1.5, .9, 'c9c4b8', 22); HINDAR.append((x, y, r * 2.2)); solid(x, y, 0, h, r * .9, r * .9)
    if patah: [box('plester', (x + r * math.cos(a) * .8, y + r * math.sin(a) * .8, z + h * .67 + R.uniform(0, .5)), (.5, .35, R.uniform(.4, 1.2)), col[0], a) for a in np.linspace(0, 5.6, 7)]; puing(x + r * 2, y, 2, .8, 14); return
    tabung('logam', (x, y, z + h), r * 1.05, .14, '3a3d40', 22); [pipa('logam', [(x + r * math.cos(a), y + r * math.sin(a), z + h + .1), (x + r * math.cos(a), y + r * math.sin(a), z + h + .55)], .02, '3a3d40', 4) for a in np.linspace(0, 2 * pi, 13)[:-1]]; pipa('logam', [(x + r * math.cos(a), y + r * math.sin(a), z + h + .55) for a in np.linspace(0, 2 * pi, 19)], .025, '3a3d40', 4); tabung('pijar' if nyala else 'kaca', (x, y, z + h + .14), r * .42, .75, 'ffd9a0' if nyala else '1a2024', 14); pipa('polos', [(x, y, z + h + .85), (x, y, z + h + 1.0), (x, y, z + h + 1.5)], r * .62, col[1], 18, .03)
    if nyala: LAMPU.append(((x, y, z + h + .5), 900, .3, (1, .8, .5))); LAMPU.append(((x + r * 2.4, y, z + 2), 160, .3, (1, .8, .5)))
def benteng(cx, cy, z, r=5, h=2.2, rz=0, seed=1, col='d8cfbd', jebol=(1,)):
    """benteng tua: empat bastion berlian, tembok bergerigi, sebagian jebol"""
    M = rz_(rz); T = lambda a, b, c: np.array([a, b, 0]) @ M + [cx, cy, z + c]; HINDAR.append((cx, cy, r * 1.55)); g = np.random.default_rng(seed)
    def dinding(P, zz=h):
        n = len(P); C = np.mean(P, 0)
        for i in range(n): a, b = np.array(P[i]), np.array(P[(i + 1) % n]); add_luar('benteng', [[T(*(C + (a - C) * 1.1), -1.4), T(*(C + (b - C) * 1.1), -1.4), T(*b, zz), T(*a, zz)]], col, T(*C, 0)); L_ = np.linalg.norm(b - a); m = max(2, int(L_ / .62)); [box('benteng', T(*(a + (b - a) * (k + .5) / m), zz + .16), (.32, .22, .36), col, rz + math.atan2(*(b - a)[::-1])) for k in range(m) if g.random() < .86]
        add_luar('batupasir', [[T(*P[0], zz), T(*P[1], zz), T(*P[2], zz), T(*P[3], zz)]] + ([[T(*P[0], zz), T(*P[3], zz), T(*P[4], zz), T(*P[4], zz)]] if n > 4 else []), 'cfc4ae', T(*C, -9))
    w = .9; dinding([(-r, -r), (r, -r), (r, r), (-r, r)], h * .3)
    for i in range(4):
        a = i * pi / 2; c, s = math.cos(a), math.sin(a); Q = lambda u, v: (u * c - v * s, u * s + v * c)
        if i in jebol: puing(*T(*Q(r - .6, 1.2), 0)[:2], 2.4, 1.6, 26); dinding([Q(r - w, -r * .55), Q(r, -r * .55), Q(r, -1.2), Q(r - w, -.6)], h * .92)
        else: dinding([Q(r - w, -r * .6), Q(r, -r * .6), Q(r, r * .6), Q(r - w, r * .6)])
        dinding([Q(r * .55, r * .55), Q(r * 1.02, r * .5), Q(r * 1.32, r * 1.32), Q(r * .5, r * 1.02)], h * 1.12); u = T(*Q(r * .95, r * .95), h * 1.12); d = np.array([*(np.array(Q(1, 1)) @ M[:2, :2]) / 1.414, .05]); pipa('logam', [u + [0, 0, .3] - d * .5, u + [0, 0, .3] + d * .6], .11, '2a2a2a', 9, .07); box('papan', u + [0, 0, .12], (.6, .4, .22), '8a6a48', rz + a + pi / 4)
    b = T(-r * .25, -r * .2, h * .3); box('plester', b + [0, 0, .7], (r * .8, r * .5, 1.5), 'e0d4bc', rz); [box('kaca', b + np.array([q * r * .14, sg * r * .255, 0]) @ M + [0, 0, .85], (.3, .05, .5), '15181a', rz) for q in (-2, -.7, .7, 2) for sg in (-1, 1)]; atap(b + [0, 0, 1.45], r * .92, r * .62, .9, rz); solid(*b[:2], 0, z + h * .3 + 2, r * .4, r * .25, rz); return T
def atap(p, L_, W, h, rz, m='genteng', col='ffffff'):
    M = rz_(rz); T = lambda a, b, c: np.array([a, b, 0]) @ M + np.array(p) + [0, 0, c]; q = L_ * .28; add_luar(m, [[T(-L_ / 2, -W / 2, 0), T(L_ / 2, -W / 2, 0), T(q, 0, h), T(-q, 0, h)], [T(-L_ / 2, W / 2, 0), T(L_ / 2, W / 2, 0), T(q, 0, h), T(-q, 0, h)], [T(-L_ / 2, -W / 2, 0), T(-L_ / 2, W / 2, 0), T(-q, 0, h), T(-q, 0, h)], [T(L_ / 2, -W / 2, 0), T(L_ / 2, W / 2, 0), T(q, 0, h), T(q, 0, h)]], col, T(0, 0, -3))
def rumah(x, y, z, L_=2.2, W=1.5, h=1.0, rz=0, col='d8ccb4', panggung=0, m='plester', at='genteng', acol='ffffff'):
    M = rz_(rz); HINDAR.append((x, y, L_ * .8)); p = np.array([x, y, z + panggung]); [pipa('papan', [p + np.array([a * L_ * .42, b * W * .4, 0]) @ M - [0, 0, panggung + .8], p + np.array([a * L_ * .42, b * W * .4, 0]) @ M], .06, '7a6248', 5) for a in (-1, 0, 1) for b in (-1, 1)] if panggung else 0; box(m, p + [0, 0, h / 2], (L_, W, h), col, rz); [box('kaca', p + np.array([a * L_ * .28, b * W * .505, 0]) @ M + [0, 0, h * .55], (.3, .04, .42), '16181a', rz) for a in (-1, 0, 1) for b in (-1, 1)]; atap(p + [0, 0, h], L_ * 1.25, W * 1.35, h * .8, rz, at, acol)
def titian(x0, y0, x1, y1, w=1.0, z=.75, rusak=.1):
    """dermaga kayu bertiang"""
    L_ = math.hypot(x1 - x0, y1 - y0); n = int(L_ / .42); d = np.array([(x1 - x0) / L_, (y1 - y0) / L_]); r = math.atan2(d[1], d[0]); s = np.array([-d[1], d[0]])
    for i in range(n):
        if R.random() < rusak: continue
        c = np.array([x0, y0]) + d * (i + .5) * L_ / n; box('papan', (*c, z + R.uniform(-.02, .02)), (.38, w * R.uniform(.95, 1.05), .08), 'd8c4a8', r + R.uniform(-.03, .03))
        if i % 5 == 0: [pipa('papan', [(*(c + s * q * w * .46), -1.4), (*(c + s * q * w * .46), z + .32)], .08, '7a6654', 6) for q in (-1, 1)]
def kuai(x, y, w, d, h=1.05, col='c4c0b6', rz=0):
    """dermaga beton dengan bantalan ban dan tonggak tambat"""
    M = rz_(rz); box('betonlapis', (x, y, h / 2 - .8), (w, d, h + 1.6), col, rz, atas='betonretak'); T = lambda a, b, c: tuple(np.array([a, b, 0]) @ M + [x, y, c])
    for s in (-1, 1):
        [pipa('polos', [T(a, s * (d / 2 + .02), h * .45), T(a, s * (d / 2 + .2), h * .45)], .27, '1a1a1b', 10) for a in np.arange(-w / 2 + 1.2, w / 2 - 1, 2.6)]; [tabung('logam', T(a, s * (d / 2 - .35), h), .13, .32, '3a3632', 9, .17) for a in np.arange(-w / 2 + 1.2, w / 2 - 1, 5.2)]
        [pipa('polos', [T(s * (w / 2 + .02), b, h * .45), T(s * (w / 2 + .2), b, h * .45)], .27, '1a1a1b', 10) for b in np.arange(-d / 2 + 1.2, d / 2 - 1, 2.6)]
def bangkai(x, y, z, rz, L_=11, B=2.6, H=2.4, roll=.5, pitch=.1, seed=1, besi=True, col='9a6a58', api=False, layar=False):
    """bangkai kapal: lambung berlubang, gading-gading, miring setengah tenggelam"""
    g = np.random.default_rng(seed); cr, sr = math.cos(roll), math.sin(roll); cp, sp = math.cos(pitch), math.sin(pitch); M = (rz_(rz).T @ np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]]) @ np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]])).T; T = lambda a, b, c: np.array([a, b, c]) @ M + [x, y, z]; m = 'karat' if besi else 'papan'; n = 18; k = 11; A = np.linspace(-.5, .5, n); P = np.zeros((n, k, 3)); Q = P.copy()
    for i, u in enumerate(A):
        w = B / 2 * (1 - max(0, (u - .05) / .45) ** 2) * (1 - .35 * max(0, (-.3 - u) / .2)) + .04
        for j, t in enumerate(np.linspace(-1, 1, k)): c = (1 - abs(t) ** 2.4) ** .5 if besi else (1 - abs(t) ** 2) ** .6; P[i, j] = (u * L_ + (.12 * L_ * max(0, u - .3) if abs(t) > .5 else 0), w * np.sign(t) * abs(t) ** .55, H * (1 + .35 * max(0, u * 2 - .3)) * (1 - c) - H * .4)
    W_ = np.array([[T(*q) for q in r] for r in P]); I_ = np.array([[T(q[0], q[1] * .93, q[2] + .06) for q in r] for r in P]); h = derau(P.reshape(-1, 3) + seed * 7, .5, 2).reshape(n, k); ok = [(i, j) for i in range(n - 1) for j in range(k - 1) if h[i, j] < (.60 if besi else .53)]
    for S_, bl in ((W_, False), (I_, True)):
        q = np.array([[S_[i, j], S_[i + 1, j], S_[i + 1, j + 1], S_[i, j + 1]] for i, j in ok]); cc = np.array([T((A[i] + .5 / n) * L_, 0, H * .2) for i, j in ok]); N = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); b = (N * (q.mean(1) - cc)).sum(1) < 0; b = ~b if bl else b; add(m, np.where(b[:, None, None], q[:, ::-1], q), lin(col) * (.45 if bl else 1.))
    [pipa(m, [I_[i, j] for j in range(k)], .07 if besi else .09, lin(col) * .7, 5) for i in range(1, n - 1, 2)]
    dk = lambda u, v: T(u * L_, v * B / 2, H * .45)
    for i in range(n - 1):
        u0, u1 = A[i], A[i + 1]
        if g.random() < (.72 if besi else .45): w0, w1 = abs(P[i, 0, 1]) * .92, abs(P[i + 1, 0, 1]) * .92; q = [T(u0 * L_, -w0, H * .42), T(u1 * L_, -w1, H * .42), T(u1 * L_, w1, H * .42), T(u0 * L_, w0, H * .42)]; add('papan' if not besi else 'karat', [q, q[::-1]], 'b0a090')
    bx = lambda a, b, c, d, cl=col, mm=m: box(mm, T(*a), d, cl, M=M)
    if besi: bx((-.05 * L_, 0, H * .42 + .5), 0, 0, (L_ * .24, B * .6, 1.0), 'a89a8c', 'kontainer'); bx((.0, 0, H * .42 + 1.35), 0, 0, (L_ * .13, B * .5, .8), 'a89a8c', 'kontainer'); pipa('karat', [T(-.14 * L_, 0, H * .4 + .8), T(-.15 * L_, 0, H * .4 + 2.6)], .38, '6a4a40', 14); pipa('logam', [T(.02 * L_, 0, H * .4 + 1.6), T(.02 * L_, 0, H * .4 + 3.8)], .05, '3a3432', 5); bx((.26 * L_, 0, H * .42 + .3), 0, 0, (1.5, 1.3, .6), '8a7a6c', 'kontainer'); [pipa('logam', [T(.28 * L_, s * .22, H * .42 + .4), T(.44 * L_, s * .22, H * .42 + .7)], .08, '4a4240', 8) for s in (-1, 1)]
    else:
        for u, hh in ((.2, 1.5), (-.12, 3.6)): pipa('papan', [T(u * L_, 0, -.2), T(u * L_ - .1, 0, H * .4 + hh)], .14, '8a7058', 7, .09); hh > 2 and pipa('papan', [T(u * L_, -1.6, H * .4 + hh * .72), T(u * L_, 1.6, H * .4 + hh * .78)], .06, '8a7058', 5); (layar and hh > 2) and add('polos', [w_ for a, b in ((-1.5, -.5), (.1, 1.3)) for q in [[T(u * L_ + .1, a, H * .4 + hh * .7), T(u * L_ + .1, b, H * .4 + hh * .74), T(u * L_ + .5, b - .3, H * .4 + hh * .25), T(u * L_ + .4, a + .1, H * .4 + hh * .32)]] for w_ in (q, q[::-1])], 'b8ab90')
    solid(x, y, 0, max(1.2, H * .5 + z), L_ * .43, B * .36, rz)
    if api: API.append((*T(-.05 * L_, 0, H * .5 + 1), 1.8)); LAMPU.append((tuple(T(0, 0, H + 2.4)), 700, 1., (1, .42, .12)))
def derek(x, y, z0=1.05, rz=0, h=22, col='c07a26', k=.42):
    M = rz_(rz); T = lambda a, b, z: (np.array([a, b, 0]) @ M + [0, 0, z]) * k + [x, y, z0]; box = lambda m, p, s, c, r: globals()['box'](m, p, tuple(q * k for q in s), c, r); pipa = lambda m, p, r, c, n: globals()['pipa'](m, p, r * k, c, n)
    for a in (-5, 5):
        for b in (-6, 6): box('karat', T(a, b, h / 2), (.9, .9, h), col, rz); box('polos', T(a, b, .5), (1.8, 1.4, 1), '2a2a2c', rz)
        box('karat', T(a, 0, h * .55), (.7, 12, .7), col, rz); pipa('karat', [T(a, -6, h * .1), T(a, 6, h * .55)], .25, col, 6)
    for b in (-6, 6): box('karat', T(0, b, h), (11, .9, .9), col, rz); pipa('karat', [T(-5, b, h * .55), T(5, b, h)], .22, col, 6)
    for a in (-1.6, 1.6): box('karat', T(a, 3, h + .9), (.7, 34, 1.0), col, rz); pipa('karat', [T(a, 20, h + 1.4), T(0, 0, h + 7), T(a, -13.5, h + 1.4)], .16, col, 5)
    [box('karat', T(0, b, h + .9), (3.4, .3, .4), col, rz) for b in np.arange(-13, 20, 3.)]; pipa('karat', [T(0, 0, h + 1), T(0, 0, h + 7)], .3, col, 8); box('seng', T(0, -9, h + 2.6), (3.2, 5, 2.6), 'c8ccd0', rz); box('polos', T(0, 11, h - .3), (2.2, 2.2, 1.4), '34383c', rz); [pipa('logam', [T(u, 11, h - 1), T(u, 11, h - 8)], .04, '1a1a1c', 4) for u in (-.8, .8)]; box('karat', T(0, 11, h - 8.2), (6, 2.4, .5), 'c8a030', rz); box('pijar', T(0, -6.6, h * .55), (1.6, .2, .3), 'dfe9ff', rz); LAMPU.append((tuple(T(0, -4, h * .5)), 260, .3, (1, .82, .6)))
def rata(P, C, nm, mat):
    n = len(P); me = bpy.data.meshes.new(nm); me.from_pydata(P.reshape(-1, 3), [], np.arange(n * 4).reshape(n, 4)); me.update(); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c = np.ones((n * 4, 4), np.float32); c[:, :3] = C.reshape(-1, 3); ca.data.foreach_set('color', c.ravel()); me.materials.append(mat); o = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(o); return o
def selesai(sun, langit=1., cams=(), meta={}, expo=0.):
    mats = {}
    for n, (alb, t) in MATS.items():
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .85; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; src = vc.outputs[0]
        if alb: tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(f'{TEX}/{alb}_albedo.png'); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; nt.links.new(uv.outputs[0], tx.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(tx.outputs[0], mx.inputs[6]); nt.links.new(src, mx.inputs[7]); src = mx.outputs[2]
        nt.links.new(src, p.inputs['Base Color'])
        if n == 'pijar': nt.links.new(src, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 6
        if n == 'kaca': p.inputs['Roughness'].default_value = .15
        mats[n] = m
    obs = []; tot = 0
    for n, a in ACC.items():
        if not a['P']: continue
        P = np.concatenate(a['P']); U = np.concatenate(a['U']); C = np.concatenate(a['C']); N = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); ok = np.linalg.norm(N, axis=1) > 1e-5; P, U, C, N = P[ok], U[ok], C[ok], N[ok]; bw = (N[:, 2] < -.9 * np.linalg.norm(N, axis=1)) & (P[..., 2].mean(1) < .3); P, U, C = P[~bw], U[~bw], C[~bw]; o = rata(P, C, n, mats[n]); l = o.data.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', U.reshape(-1, 2).astype(np.float32).ravel()); obs.append(o); tot += len(P) * 2
    log('segitiga', tot, {o.name: len(o.data.polygons) * 2 for o in obs})
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); room = bpy.context.object; room.name = 'room'; bm = bmesh.new(); bm.from_mesh(room.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bm.to_mesh(room.data); bm.free(); far = rata(JAUH[0][0], JAUH[0][1], 'jauh', mats['polos']) if JAUH else None
    S_ = Vector(sun[0]).normalized(); sl = bpy.data.lights.new('sun', 'SUN'); sl.energy = sun[1]; sl.angle = .02; sl.color = sun[2]; so = bpy.data.objects.new('sun', sl); so.rotation_euler = (-S_).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(so)
    for p, e, r, c in LAMPU: pl = bpy.data.lights.new('l', 'POINT'); pl.energy = e; pl.shadow_soft_size = r; pl.color = c; po = bpy.data.objects.new('l', pl); po.location = p; bpy.context.collection.objects.link(po)
    w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{TEX}/langit_{NAMA}.png'); e.image.colorspace_settings.name = 'sRGB'; nt.links.new(e.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = 2 * langit
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.max_bounces = 5; cy.diffuse_bounces = 4; cy.sample_clamp_indirect = 5; cy.sample_clamp_direct = 30; cy.caustics_reflective = cy.caustics_refractive = False
    if '--balik' in sys.argv:   # cek: muka terbalik tampil merah muda
        for m in mats.values(): nt = m.node_tree; g = nt.nodes.new('ShaderNodeNewGeometry'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, .8, 1); e.inputs[1].default_value = 3; mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(g.outputs['Backfacing'], mx.inputs[0]); nt.links.new(nt.nodes['Principled BSDF'].outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    if PREV:
        cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.lens = 20; cam.data.clip_end = 900; bpy.context.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 720, 405; cy.use_denoising = True; cy.samples = 4 if '--balik' in sys.argv else 8; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = expo
        pil = [int(q) for q in sys.argv[sys.argv.index('--cam') + 1].split(',')] if '--cam' in sys.argv else range(len(cams))
        for i, (p, t) in enumerate(cams):
            if i not in pil: continue
            cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = PREV.replace('.png', f'{i}.png'); bpy.ops.render.render(write_still=True); log('pratinjau', i)
    if PREV and NOBAKE: return
    me = room.data; me.uv_layers.new(name='Lightmap'); me.uv_layers.active = me.uv_layers['Lightmap']; bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active = room; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0004, margin_method='ADD', area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); log('uv lightmap')
    if not NOBAKE:
        im = bpy.data.images.new('lm', LM, LM, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'
        for m in me.materials: nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'Lightmap'; nt.links.new(u.outputs[0], n.inputs[0]); nt.nodes.active = n
        cy.samples = SPP; log('mulai bake'); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=3, use_clear=True, target='IMAGE_TEXTURES'); a = np.empty(LM * LM * 4, np.float32); im.pixels.foreach_get(a); np.save(f'{OUT}/lm_raw.npy', a.reshape(LM, LM, 4)[::-1, :, :3].astype(np.float16)); log('bake selesai')
    # ===== peta laut 2D: jarak bertanda ke pantai, tinggi daratan, bayangan matahari di permukaan =====
    from mathutils.bvhtree import BVHTree
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    nm = [m.name for m in me.materials]; co = [v.co[:] for v in me.vertices]; F = [(nm[p.material_index], tuple(p.vertices)) for p in me.polygons]; al = BVHTree.FromPolygons(co, [f for m, f in F]); bv = BVHTree.FromPolygons(co, [f for m, f in F if m not in ('daun', 'pijar')]); c = .5; nx, ny = int(2 * X / c) + 1, int(2 * Y / c) + 1; H = np.zeros((ny, nx)); D = np.zeros((ny, nx), bool); dn = Vector((0, 0, -1)); hs = Vector(sun[0]).normalized()
    for j in range(ny):
        for i in range(nx):
            q = (-X + i * c, Y - j * c); r = bv.ray_cast((*q, 2.2), dn, 2.6)[0]; t = al.ray_cast((*q, 90), dn, 95)[0]; D[j, i] = r is not None and r.z > .12; H[j, i] = t.z if t is not None and t.z > .12 else 0
    gx = -X + np.arange(nx) * c; gy = Y - np.arange(ny) * c; A, B = np.meshgrid(gx, gy)
    for cx, cy_, z0, z1, hx, hy, rz in SOLID: u, v = A - cx, B - cy_; ca, sa = math.cos(rz), math.sin(rz); m2 = (np.abs(u * ca + v * sa) < hx) & (np.abs(-u * sa + v * ca) < hy); D |= m2; H = np.where(m2, np.maximum(H, z1), H)
    jr = (np.where(D, 0, distance_transform_edt(~D)) - np.where(D, distance_transform_edt(D), 0)) * c; jr = np.clip(gaussian_filter(jr, .8), -60, 60)[::2, ::2]; H = np.where(D, H, 0)[::2, ::2]; gx, gy = gx[::2], gy[::2]; by = np.array([[1. if al.ray_cast((x + hs.x * .3, y + hs.y * .3, .6), hs, 150)[0] is None else 0 for x in gx] for y in gy]); by = gaussian_filter(by, .7); nz, nx = jr.shape
    open(f'{OUT}/laut.bin', 'wb').write((jr * 100).astype('<i2').tobytes() + np.clip(H * 4, 0, 255).astype(np.uint8).tobytes() + (by * 255).astype(np.uint8).tobytes()); log('laut', jr.shape, 'daratan', round(float(D.mean()), 3))
    for l in LANE:
        k = int(round((Y - l))); q = jr[k, 24:-24]; print('jalur', l, 'jarak terdekat', round(float(q.min()), 2), 'di x', -X + 24 + int(q.argmin()))
    # ===== ekspor (dipotong per petak supaya bagian di luar layar tidak digambar) =====
    me.uv_layers.active = me.uv_layers['UVMap']
    for m in mats.values():
        for n in list(m.node_tree.nodes):
            if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'): m.node_tree.nodes.remove(n)
    pc = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', pc); pc = pc.reshape(-1, 3); tile = np.clip(((pc[:, 0] + X) / (2 * X) * 4).astype(int), 0, 3) + 4 * np.clip(((pc[:, 1] + Y) / (2 * Y) * 3).astype(int), 0, 2); parts = []
    for t in range(12):
        o = room.copy(); o.data = me.copy(); o.name = f'petak{t}'; bpy.context.collection.objects.link(o); b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[f for f, q in zip(b.faces, tile) if q != t], context='FACES'); b.to_mesh(o.data); b.free(); parts.append(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts + ([far] if far else []): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/room.glb', export_format='GLB', use_selection=True, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_yup=True, export_apply=False)
    g2 = lambda p: [round(float(p[0]), 2), round(-float(p[1]), 2)]; json.dump(dict(nx=nx, nz=nz, hx=X, hz=Y, sun=[S_.x, S_.z, -S_.y], kabut=[[*g2(a), a[2]] for a in ASAP], api=[[round(float(a[0]), 2), round(float(a[2]), 2), round(-float(a[1]), 2), a[3]] for a in API], **meta), open(f'{OUT}/laut.json', 'w')); log('selesai')
