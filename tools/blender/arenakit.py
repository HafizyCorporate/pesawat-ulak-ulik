"""Alat bangun medan perang luar ruangan. Satuan = satuan game, X = arah jalur, Y = lintas jalur (game: -z), Z = atas.
Tiap arena: python arena_<nama>.py <tex_dir> <out_dir> <lm_size> <samples> [--preview file.png] [--nobake]"""
import bpy, bmesh, sys, os, math, json, time, numpy as np
from mathutils import Vector
from scipy.ndimage import map_coordinates
TEX, OUT, LM, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); NAMA = os.path.basename(sys.argv[0])[6:-3]
PREV = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None; NOBAKE = '--nobake' in sys.argv
os.makedirs(OUT, exist_ok=True); T0 = time.time(); log = lambda *a: print(f'[{time.time() - T0:.0f}s]', *a, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = np.random.default_rng(11); pi = math.pi
X, Y, Z = 108., 74., 44.; LANE = (-50., 0., 50.)
def lin(h): return np.array([((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))])
# nama: (tekstur, satuan per ubin)
MATS = dict(aspal=('aspal', 7), puing=('puing', 9), hangus=('hangus', 8), plester=('plester', 6), batalama=('batalama', 4.5), betonlapis=('betonlapis', 5), betonretak=('betonretak', 6), pasir=('pasir', 10), batupasir=('batupasir', 5), tebing=('tebing', 11), kerikil=('kerikil', 10), salju=('salju', 9), seng=('seng', 3.4), kontainer=('kontainer', 3), karat=('karat', 4), genteng=('genteng', 5), polos=(None, 1), logam=(None, 1), kaca=(None, 1), pijar=(None, 1), air=(None, 1))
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
TEMA = dict(lantai='puing', jalan='aspal', atas=None, dinding=[('plester', 'cfc4b4'), ('plester', 'b7b9b4'), ('batalama', 'e2d8d0'), ('betonlapis', 'cfcac2')], slab='betonretak', reruntuhan=[('betonretak', 'c9c4bb'), ('batalama', 'd8c8bc'), ('plester', 'c4beb4')])
TEMA['atas'] = None
def puing(x, y, r, h, n=26, api=False):
    """gundukan reruntuhan + bongkahan + besi beton"""
    a = np.linspace(0, 2 * pi, 19); rr = np.linspace(0, 1, 6); P = np.array([[(x + r * q * math.cos(t) * (1 + .22 * math.sin(3 * t + x)), y + r * q * math.sin(t) * (1 + .2 * math.cos(2 * t + y)), h * (1 - q) ** 1.25 - .05) for t in a] for q in rr[::-1]]); P[..., 2] += (derau(P, .7, 2).reshape(P.shape[:2]) - .5) * h * .5 * (rr[::-1, None] < .95); P[:, -1] = P[:, 0]; grid(TEMA['atas'] or 'puing', P, 'ffffff')
    for i in range(n):
        q = R.uniform(0, 1) ** .7; t = R.uniform(0, 2 * pi); s = R.uniform(.25, 1.0) * (1.25 - .7 * q) * min(1.4, r / 5 + .4); m, c = TEMA['reruntuhan'][R.integers(len(TEMA['reruntuhan']))]; box(m, (x + r * q * math.cos(t), y + r * q * math.sin(t), h * (1 - q) ** 1.25 + s * .1), (s * R.uniform(.8, 2.4), s * R.uniform(.6, 1.4), s * R.uniform(.25, .7)), c, M=acakM(.55), atas=TEMA['atas'])
    for i in range(n // 4): q = R.uniform(0, .7) * r; t = R.uniform(0, 2 * pi); b = np.array([x + q * math.cos(t), y + q * math.sin(t), h * .4]); d = R.uniform(-1, 1, 3) * [1.4, 1.4, .5] + [0, 0, 1.6]; pipa('logam', [b, b + d * .6, b + d + R.uniform(-.4, .4, 3)], .035, '4a3428', 4)
    if api: API.append((x, y, h * .8, min(2.4, r * .4))); LAMPU.append(((x, y, h + 1.6), 900, 1.0, (1, .42, .12)))
def kawah(H, G, x, y, r, d):
    q = np.hypot(G[..., 0] - x, G[..., 1] - y) / r; H += np.where(q < 1, -d * np.clip(1 - q * q, 0, 1) ** 1.2, 0) + d * .32 * np.exp(-((q - 1.12) / .22) ** 2); return H
KAWAH = []
def tanah(mat=None, bukit=None, col='ffffff'):
    """medan utama, jalan 3 jalur + 3 jalan lintang, tepi luar"""
    gx = np.arange(-X - 10, X + 10.1, 2.); gy = np.arange(-Y - 10, Y + 10.1, 2.); G = np.stack(np.meshgrid(gx, gy), -1); H = np.zeros(G.shape[:2]); P3 = np.dstack([G, H]); H = (derau(P3, .06, 4).reshape(H.shape) - .5) * 1.5
    lane = np.min([np.abs(G[..., 1] - l) for l in LANE], 0); H *= np.clip((lane - 6.5) / 5, .06, 1) * np.clip((X - 16 - np.abs(G[..., 0])) / 6, .06, 1)
    for k in KAWAH: H = kawah(H, G, *k)
    if bukit: H = bukit(G, H)
    P = np.dstack([G, H]); grid(mat or TEMA['lantai'], P, col); return P
def jalan(x0, y0, x1, y1, w, mat=None, col='ffffff', garis=True, z=.09):
    L = math.hypot(x1 - x0, y1 - y0); n = int(L / 2.4); t = np.linspace(0, 1, n + 1); d = np.array([(x1 - x0) / L, (y1 - y0) / L]); nr = np.array([-d[1], d[0]]); rows = []; v = np.linspace(-1, 1, 9)
    for i, u in enumerate(t): c = np.array([x0, y0]) + d * L * u; rows.append([(c[0] + nr[0] * w * q * (1 + (.05 * math.sin(i * 1.7) + .05 * math.sin(i * .63 + 1)) * (abs(q) > .95)), c[1] + nr[1] * w * q * (1 + (.05 * math.sin(i * 1.7)) * (abs(q) > .95)), z - .16 * (abs(q) > .95)) for q in v])
    P = np.array(rows)
    for kx, ky, r, dd in KAWAH: q = np.hypot(P[..., 0] - kx, P[..., 1] - ky) / r; P[..., 2] += np.where(q < 1, -dd * np.clip(1 - q * q, 0, 1) ** 1.2, 0) + dd * .32 * np.exp(-((q - 1.12) / .22) ** 2)
    P = P.transpose(1, 0, 2); Pq = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 3); N = np.cross(Pq[:, 2] - Pq[:, 0], Pq[:, 3] - Pq[:, 1])
    if N[:, 2].mean() < 0: Pq = Pq[:, ::-1]
    add(mat or TEMA['jalan'], Pq, col, kotor=.8)
    if garis:
        for i in range(int(L / 7)):
            if R.random() < .72: c = np.array([x0, y0]) + d * (3 + i * 7); box('polos', (*c, z + .02), (3.0 if abs(d[0]) > .5 else .28, .28 if abs(d[0]) > .5 else 3.0, .02), 'a8a294', bawah=False)
BAY, LT = 1.9, 1.9
def gedung(x, y, nx, ny, nf, gaya=0, rusak=.5, seed=1, arah=None, col=None, jendela=(.98, 1.12), balkon=False, sisi='NSEW', gosong=.25, atap=None):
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
def rangka(x, y, w, d, nl=3, gap=7.5, seed=1, rz=0, lubang=.14, col='c9c3b8', dinding=.12):
    """gedung setengah jadi: lantai lebar + tiang, bisa diterobos pesawat"""
    g = np.random.default_rng(seed); M = rz_(rz); T = lambda a, b, z: tuple(np.array([a, b, 0]) @ M + [x, y, z]); nx, ny = max(2, round(w / 4)), max(2, round(d / 4)); sx, sy = w / nx, d / ny; s = TEMA['slab']
    for k in range(1, nl + 1):
        z = k * gap; hole = g.random((nx, ny)) < lubang * (1 + .8 * (k == nl)); ci, cj = g.choice([0, nx - 1]), g.choice([0, ny - 1])
        if k == nl: hole |= np.hypot(np.arange(nx)[:, None] - ci, np.arange(ny)[None] - cj) < 1.7
        for i in range(nx):
            for j in range(ny):
                p = T(-w / 2 + (i + .5) * sx, -d / 2 + (j + .5) * sy, z)
                if hole[i, j]:
                    [pipa('logam', [np.array(p) + [u, sy / 2, .1], np.array(p) + [u + g.uniform(-.3, .3), sy / 2 - 1.2, -.3 - g.random()]], .035, '4a3428', 4) for u in np.linspace(-sx / 2, sx / 2, 5)]; continue
                box(s, p, (sx + .02, sy + .02, .5), col, rz, atas=TEMA['atas'] if k == nl else None)
                if g.random() < .3: box(*[(TEMA['reruntuhan'][0][0]), tuple(np.array(p) + [g.uniform(-1, 1), g.uniform(-1, 1), .4]), (g.uniform(.4, 1.2), g.uniform(.3, .8), .4), TEMA['reruntuhan'][0][1]], M=acakM(.3))
    for i in range(0, nx + 1, 2 if nx > 3 else 1):
        for j in range(0, ny + 1, 2 if ny > 3 else 1):
            h = nl * gap; a, b = -w / 2 + min(max(i * sx, .5), w - .5), -d / 2 + min(max(j * sy, .5), d - .5); box(s, T(a, b, h / 2), (.95, .95, h), col, rz); p = T(a, b, h); [pipa('logam', [np.array(p) + [u, v, .2], np.array(p) + [u * 1.3, v * 1.3, 1.4 + g.random()]], .04, '4a3428', 4) for u in (-.3, .3) for v in (-.3, .3)]
    for k in range(nl):
        for i in range(nx):
            for sd in (-1, 1):
                if g.random() < dinding: m, c = TEMA['dinding'][2 % len(TEMA['dinding'])]; hh = gap * g.uniform(.3, .75); box(m, T(-w / 2 + (i + .5) * sx, sd * (d / 2 - .3), k * gap + .25 + hh / 2), (sx, .4, hh), c, rz)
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
def jembatan(x, y0, y1, z=11, w=9, putus=None, col='bdb7ac', tiang=()):
    s = TEMA['slab']; n = round((y1 - y0) / 4)
    for i in range(n):
        a = y0 + (i + .5) * (y1 - y0) / n
        if putus and putus[0] < a < putus[1]: [pipa('logam', [(x + u, a + (-2 if a < (putus[0] + putus[1]) / 2 else 2), z), (x + u, a + (-1 if a < (putus[0] + putus[1]) / 2 else 1), z - R.uniform(0, .9))], .05, '4a3428', 4) for u in np.linspace(-w / 2 + .4, w / 2 - .4, 9)]; continue
        box(s, (x, a, z), (w, (y1 - y0) / n + .02, .7), col); box('aspal', (x, a, z + .38), (w - 1.6, (y1 - y0) / n + .02, .08), 'ffffff', bawah=False, atas=TEMA['atas'])
        for q in (-1, 1): box(s, (x + q * (w / 2 - .25), a, z + .8), (.4, (y1 - y0) / n + .02, 1.0), 'cfc9be', atas=TEMA['atas']) if R.random() < .85 else 0; box(s, (x + q * w * .28, a, z - .8), (.9, (y1 - y0) / n + .02, 1.1), col)
    for a in tiang: box(s, (x, a, z / 2 - .7), (2.0, 1.4, z - 1.4), col); box(s, (x, a, z - 1.5), (w - .6, 1.7, .9), col)
def add_luar(m, P, col, c):
    P = np.asarray(P, float).reshape(-1, 4, 3); N = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); b = (N * (P.mean(1) - np.array(c))).sum(1) < 0; add(m, np.where(b[:, None, None], P[:, ::-1], P), col)
def mobil(x, y, rz, col='4b4640', bakar=False, besar=1.):
    add = lambda m, P, c: add_luar(m, P, c, (x, y, .5 * besar)); M = rz_(rz); T = lambda a, b, z: tuple(np.array([a, b, 0]) * besar @ M + [x, y, z * besar]); c = '2a2623' if bakar else col; m = 'karat' if bakar else 'polos'; Mm = M
    prof = [(-1.05, .24), (-1.08, .5), (-.95, .62), (-.55, .64), (-.32, .96), (.28, .97), (.58, .66), (1.0, .58), (1.08, .42), (1.05, .24)]; w = .46
    for s in (-1, 1): add(m, [[T(prof[i][0], s * w, prof[i][1]), T(prof[i + 1][0], s * w, prof[i + 1][1]), T(prof[8 - i][0], s * w, prof[8 - i][1]), T(prof[9 - i][0], s * w, prof[9 - i][1])][::-s] for i in range(4)], c); add('kaca', [[T(-.42, s * (w + .01), .68), T(.42, s * (w + .01), .68), T(.24, s * (w - .02), .92), T(-.28, s * (w - .02), .92)][::s]], '0e1012')
    q = [[T(prof[i][0], -w, prof[i][1]), T(prof[i + 1][0], -w, prof[i + 1][1]), T(prof[i + 1][0], w, prof[i + 1][1]), T(prof[i][0], w, prof[i][1])] for i in range(9)]; add(m, q[:3] + q[4:5] + q[6:], c); add('kaca', [q[3], q[5]], '0e1012')
    for a in (-.64, .66):
        for s in (-1, 1): pipa('polos', [T(a, s * .32, .2), T(a, s * .48, .2)], .2 * besar, '17171a', 12); add('polos', [[T(a + .2 * math.cos(k + e), s * .48, .2 + .2 * math.sin(k + e)) for e in (0, 1.05, 2.1, 3.14)][::s] for k in (0, pi)], '2a2a2c')
    if bakar: API.append((x, y, .8 * besar, 1.0 * besar)); LAMPU.append(((x, y, 2.4), 260, .7, (1, .42, .12)))
def truk(x, y, rz, col='4d5340', bakar=False):
    add = lambda m, P, c: add_luar(m, P, c, (x, y, .9)); M = rz_(rz); T = lambda a, b, z: tuple(np.array([a, b, 0]) @ M + [x, y, z]); m = 'karat' if bakar else 'polos'; box(m, T(1.7, 0, 1.0), (1.0, 1.3, 1.1), col, rz, atas=TEMA['atas']); box('kaca', T(2.21, 0, 1.2), (.03, 1.1, .45), '101214', rz); box(m, T(-.5, 0, .72), (3.3, 1.4, .3), '3a3a38', rz); add(m, [[T(-2.1 + 3.2 * i / 1, .7 * math.cos(a0), .9 + 1.2 * math.sin(a0) ** .5), T(-2.1 + 3.2, .7 * math.cos(a0), .9 + 1.2 * math.sin(a0) ** .5), T(-2.1 + 3.2, .7 * math.cos(a1), .9 + 1.2 * math.sin(a1) ** .5), T(-2.1, .7 * math.cos(a1), .9 + 1.2 * math.sin(a1) ** .5)] for i in (0,) for a0, a1 in zip(np.linspace(0, pi, 9)[:-1], np.linspace(0, pi, 9)[1:])], col)
    for e in (-2.1, 1.1): add('polos', [[T(e, .7 * math.cos(a0), .9 + 1.2 * math.sin(a0) ** .5), T(e, .7 * math.cos(a1), .9 + 1.2 * math.sin(a1) ** .5), T(e, .7 * math.cos(a1), .85), T(e, .7 * math.cos(a0), .85)] for a0, a1 in zip(np.linspace(0, pi, 9)[:-1], np.linspace(0, pi, 9)[1:])], '2c2f26')
    for a in (-1.6, -.9, 1.6):
        for s in (-1, 1): pipa('polos', [T(a, s * .45, .34), T(a, s * .72, .34)], .34, '17171a', 14); add('polos', [[T(a + .34 * math.cos(k + e), s * .72, .34 + .34 * math.sin(k + e)) for e in (0, 1.05, 2.1, 3.14)][::s] for k in (0, pi)], '2a2a2c')
    if bakar: API.append((x, y, 1.4, 1.5)); LAMPU.append(((x, y, 3.2), 420, .8, (1, .42, .12)))
def pembatas(x, y, rz, n=4):
    M = rz_(rz)
    for i in range(n):
        if R.random() < .16: continue
        a = (i - (n - 1) / 2) * 1.75; p = np.array([a, R.uniform(-.12, .12), 0]) @ M + [x, y, 0]; r = rz + R.uniform(-.08, .08); prof = [(-.36, 0), (-.34, .22), (-.14, .4), (-.1, .95), (.1, .95), (.14, .4), (.34, .22), (.36, 0)]; Q = rz_(r); T = lambda u, v, z: np.array([u, v, 0]) @ Q + p + [0, 0, z]; add('betonretak', [[T(-.82, prof[k][0], prof[k][1]), T(.82, prof[k][0], prof[k][1]), T(.82, prof[k + 1][0], prof[k + 1][1]), T(-.82, prof[k + 1][0], prof[k + 1][1])] for k in range(7)], 'd2cdc2'); [add('betonretak', [[T(e * .82, *prof[k]), T(e * .82, *prof[k + 1]), T(e * .82, *prof[6 - k]), T(e * .82, *prof[7 - k])][::-e] for k in range(3)], 'd2cdc2') for e in (-1, 1)]
def tiang(x, y, h=7, rz=0, miring=0, nyala=False):
    d = np.array([math.cos(rz), math.sin(rz), 0]); t = np.array([math.cos(rz + 1), math.sin(rz + 1), 0]) * miring; f = lambda z, e=0: np.array([x, y, 0]) + t * (z / h) ** 2 * h + d * e + [0, 0, z * (1 - .3 * miring)]; pipa('logam', [f(0), f(h * .5), f(h * .85), f(h, .5), f(h * 1.03, 1.6)], .11, '3c3d3e', 7, .06); box('logam', f(h * 1.02, 1.9), (.9, .3, .14), '2c2d2e', rz)
    if nyala: box('pijar', f(h * 1.0, 1.9), (.7, .24, .08), 'ffd9a0', rz); LAMPU.append((tuple(f(h * .96, 1.9)), 420, .3, (1, .78, .48)))
def karung(x, y, r, a0, a1, lap=3):
    n = max(2, int(abs(a1 - a0) * r / .85))
    for l in range(lap):
        for i in range(n - (l > 1)): a = a0 + (a1 - a0) * (i + .5 + .5 * (l % 2)) / n; batu('puing' if not TEMA['atas'] else TEMA['atas'], (x + r * math.cos(a), y + r * math.sin(a), .16 + l * .27), (.24, .48, .18) if abs(math.cos(a)) > .7 else (.48, .24, .18) if abs(math.sin(a)) > .7 else (.38, .38, .18), 'e0cfa8', 4, .08)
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
def pagar_tepi(fn):
    """gedung pinggir: di luar jalur atas & bawah"""
    for s in (-1, 1):
        x = -X + 14
        while x < X - 14: w = fn(x, s); x += w
def jauh(n=150, h=(6, 34), col=(.10, .085, .075), haze=(.6, .42, .3), sun=(.3, .5, .4), seed=5, bentuk='kota', tanah_=(.09, .075, .065)):
    """siluet kota di kejauhan: tanpa lightmap, warna dihitung langsung"""
    g = np.random.default_rng(seed); s = np.array(sun) / np.linalg.norm(sun); Q = []
    for i in range(n):
        a = g.uniform(0, 2 * pi); d = g.uniform(1.18, 2.5); x, y = X * d * math.cos(a) * 1.12, Y * d * math.sin(a) * 1.35
        if abs(x) < X + 14 and abs(y) < Y + 14: continue
        w, e, hh = g.uniform(5, 14), g.uniform(5, 14), g.uniform(*h) * (.7 + .5 * g.random())
        if bentuk == 'kota':
            r = g.uniform(-.2, .2); P = _BX[:5] * [w, e, hh] @ rz_(r) + [x, y, hh / 2 - .5]; tp = g.uniform(.55, 1, 4); P[..., 2] = np.where(P[..., 2] > 0, P[..., 2] * np.where(P[..., 0] > x, tp[0], tp[1]) * np.where(P[..., 1] > y, tp[2], 1), P[..., 2])
        else: t = np.linspace(0, 2 * pi, 11); z = np.linspace(0, 1, 5); q = np.array([[(x + w * 2 * (1 - u ** 1.3 * .93) * math.cos(b) * (1 + .2 * math.sin(3 * b + i)), y + e * 2 * (1 - u ** 1.3 * .93) * math.sin(b), hh * u * (1 + .12 * math.sin(2 * b + i)) - 1) for b in t] for u in z]); P = np.concatenate([np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], 2).reshape(-1, 4, 3), [[q[-1, 0], q[-1, 3], q[-1, 5], q[-1, 8]]]])
        N = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); l = .55 + .9 * np.clip(N @ s, 0, 1) + .15 * N[:, 2]; Q.append((P, np.repeat((np.array(col) * g.uniform(.8, 1.25) * l[:, None])[:, None], 4, 1)))
    a, b = X + 9, Y + 9; F = 900.; gr = np.array([[[-F, -F], [F, -F], [F, -b], [-F, -b]], [[-F, b], [F, b], [F, F], [-F, F]], [[-F, -b], [-a, -b], [-a, b], [-F, b]], [[a, -b], [F, -b], [F, b], [a, b]]]); gr = np.concatenate([gr, np.full((4, 4, 1), -.25)], -1); Q.append((gr, np.broadcast_to(np.array(tanah_), (4, 4, 3)) * 1.))
    JAUH.append((np.concatenate([q[0] for q in Q]), np.concatenate([q[1] for q in Q])))
def dasar(garis=True, trotoar=True, jl=None, jcol='ffffff', lintang=True):
    """3 jalur + jalan lintang + landasan markas"""
    for l in LANE: jalan(-X + 6, l, X - 6, l, 7.4, jl, jcol, garis)
    if lintang:
        for x in (-40, 0, 40): jalan(x, -56, x, 56, 5.2, jl, jcol, False, .05)
    for s in (-1, 1): jalan(s * 86, -58, s * 86, 58, 6.5, jl, jcol, False, .06); box('betonretak', (s * 95, 0, .06), (20, 34, .16), 'c4c0b6', bawah=False)
    if trotoar:
        for l in LANE:
            for s in (-1, 1):
                for x in np.arange(-76, 77, 4.):
                    if min(abs(x - q) for q in (-40, 0, 40)) > 7 and R.random() < .82: box('betonretak', (x, l + s * 8.6, .12), (3.96, 1.8, .3), 'cbc6bb', bawah=False, atas=TEMA['atas'])
def markas(fn=None):
    for s in (-1, 1):
        for y in (-26, 26): box('betonretak', (s * 95, y, 2), (18, 1.6, 4), 'c9c4b9', atas=TEMA['atas']); solid(s * 95, y, 0, 4, 9, .8)
        for y in np.arange(-64, 65, 8.):
            if abs(y) > 28: (fn or (lambda y, s: gedung(s * 103, y, 3, 4, int(R.integers(4, 9)), int(R.integers(4)), R.uniform(.2, .6), int(R.integers(999)), sisi='W' if s > 0 else 'E')))(y, s)
        karung(s * 80, 0, 4, (pi if s > 0 else 0) - .9, (pi if s > 0 else 0) + .9)
def kosong(x, y, r=4.6):
    """titik menara: A di x<0 (y = jalur - 5,8), B di x>0 (y = jalur + 5,8)"""
    return all(math.hypot(x - s * a, y - (l + s * 5.8)) > r for l in LANE for s in (-1, 1) for a in (34, 64))
def isi_jalur(n=9, lampu=.3, tl=18., puingan=14):
    for l in LANE:
        for i in range(n): x = R.uniform(-74, 74); y = l + R.choice([-1, 1]) * R.uniform(4.6, 6.4); k = R.integers(5); r = R.uniform(0, 6.3); k = k if kosong(x, y) else 9; mobil(x, y, r, ['5b3a30', '3f4a52', '6b6456', '39443a'][R.integers(4)]) if k < 2 else mobil(x, y, r, bakar=True) if k == 2 else pembatas(x, y, R.choice([0, .3, pi / 2]), 3) if k == 3 else truk(x, y, r, bakar=R.random() < .4) if k == 4 else None
        if tl:
            for x in np.arange(-72, 73, tl): s = R.choice([-1, 1]); s = s if kosong(x + 4, l + s * 8.2, 4) else -s; tiang(x + 4, l + s * 8.2, 7, -s * pi / 2, R.uniform(0, .35), R.random() < lampu)
    for i in range(puingan):
        x, y, q = R.uniform(-78, 78), R.choice(LANE) + R.choice([-1, 1]) * 10.4, R.uniform(1.6, 3)
        if kosong(x, y, 6.5): puing(x, y, q, R.uniform(.6, 1.3), 14, i % 5 == 0)
def tepi_gedung(nf=(5, 13), gaya=4):
    def fn(x, s):
        n = int(R.integers(5, 9)); w = n * BAY
        if abs(x + w / 2) < X - 16: gedung(x + w / 2, s * 66.5, n, 3, int(R.integers(*nf)), int(R.integers(gaya)), R.uniform(.25, .7), int(R.integers(999)), (int(R.integers(n)), 0 if s > 0 else 2), sisi='S' if s > 0 else 'N')
        return w + (1.2 if R.random() < .7 else 5)
    pagar_tepi(fn)
KAWAH_BAKU = ((-52, 3, 3.4, 1.0), (52, -3, 3.4, 1.0), (-12, -52, 4, 1.2), (12, 52, 4, 1.2), (-8, 2, 2.6, .8), (44, 47, 3, .9), (-44, -47, 3, .9), (26, -53, 2.6, .8), (-26, 53, 2.6, .8), (-20, 22, 4, 1.3), (20, -22, 4, 1.3), (70, 25, 4, 1.2), (-70, -25, 4, 1.2))
ASAP_BAKU = ((-31, 57, 3, 5.5), (31, -57, 3, 5.5), (-4, -56.5, 3.5, 5.5), (4, 56.5, 3.5, 5.5))
def susun(blok, tipe, sd=20):
    for i, ((cx, cy), t) in enumerate(zip(((-59, 25), (-20, 25), (-59, -25), (-20, -25)), tipe)): blok(cx, cy, t, sd + i * 7, 1); blok(-cx, -cy, t, sd + 3 + i * 7, -1)
def pinus(x, y, h, salju=True, gosong=False):
    pipa('polos', [(x, y, 0), (x, y, h * .5), (x, y, h)], .035 * h, '3a2a20' if not gosong else '1c1917', 7, .01)
    if gosong: [pipa('polos', [(x, y, z), (x + math.cos(a) * (h - z) * .22, y + math.sin(a) * (h - z) * .22, z + .3)], .05, '1c1917', 4, .01) for z in np.linspace(h * .25, h * .9, 9) for a in [R.uniform(0, 6.28)]]; return
    for i in range(7):
        z = h * (.16 + .115 * i); r = h * .27 * (1 - i / 7.6); a = np.linspace(0, 2 * pi, 15); j = 1 + .28 * np.where(np.arange(15) % 2, 1, -1) * 1.; j[-1] = j[0]; w = R.uniform(0, 6)
        P = np.array([[(x + r * k * jj * math.cos(b + w), y + r * k * jj * math.sin(b + w), z + h * .2 * (1 - k) - (.03 * h if k == 1 and q % 2 else 0)) for q, (b, jj) in enumerate(zip(a, j))] for k in (1, .55, .04)]); grid('salju' if salju and i % 2 else 'polos', P, 'e8eef4' if salju and i % 2 else '2c3d2e'); PI = (P[:2] - [x, y, 0]) * [.985, .985, 1] + [x, y, -.05]; grid('polos', PI[::-1], '1d2a20')
def cerobong(x, y, h, r=1.5, patah=False, m='batalama', col='d8c8bc'): tabung(m, (x, y, 0), r, h, col, 22, r * .72, True, 'kaca'); [pipa('betonretak', [(x, y, z), (x, y, z + .4)], r * (1 - .28 * z / h) + .1, 'cfc9be', 22) for z in (h * .3, h * .6, h - .6)]; solid(x, y, 0, h, r * .7, r * .7)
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
    # ===== peta jarak bertanda =====
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); c = 1.; mxd = 8.; nx, ny, nz = int(2 * X / c) + 1, int(2 * Y / c) + 1, int(Z / c) + 1; G = np.empty((ny, nz, nx), np.float32); f = bv.find_nearest
    for j in range(ny):
        for k in range(nz):
            for i in range(nx): d = f((-X + i * c, Y - j * c, k * c), mxd)[3]; G[j, k, i] = d if d is not None else mxd
    gx = -X + np.arange(nx) * c; gy = Y - np.arange(ny) * c; gz = np.arange(nz) * c; A, B = np.meshgrid(gx, gy)
    for cx, cy_, z0, z1, hx, hy, rz in SOLID: u, v = A - cx, B - cy_; ca, sa = math.cos(rz), math.sin(rz); m2 = (np.abs(u * ca + v * sa) < hx + .1) & (np.abs(-u * sa + v * ca) < hy + .1); ks = np.nonzero((gz >= z0 - .1) & (gz < z1))[0]; [G[:, k, :].__setitem__(m2, 0) for k in ks]
    G8 = np.clip(G / mxd * 250 + .5, 0, 255).astype(np.uint8); open(f'{OUT}/sdf.bin', 'wb').write(G8.tobytes()); log('sdf', G.shape)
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
    g3 = lambda p: [round(float(p[0]), 2), round(float(p[2]), 2), round(-float(p[1]), 2)]
    json.dump(dict(dim=[nx, nz, ny], cell=c, origin=[-X, 0, -Y], scale=mxd / 250, size=[X, Z, Y], sun=[S_.x, S_.z, -S_.y], asap=[[*g3(a), a[3]] for a in ASAP], api=[[*g3(a), a[3]] for a in API], **meta), open(f'{OUT}/room.json', 'w')); log('selesai')
