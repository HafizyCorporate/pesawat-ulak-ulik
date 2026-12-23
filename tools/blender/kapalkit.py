"""Alat bangun kapal. x = kanan, y = haluan, z = atas, garis air di z = 0, satuan = satuan game.
Tiap kapal terdiri dari bagian: badan (diam), k0.. (kubah meriam berputar), layar (berkibar), dayung (kiri/kanan), putar (radar), kipas."""
import bpy, math, json, os, sys, numpy as np
pi = math.pi; R = np.random.default_rng(7)
# lapisan bahan: 0 polos, 1 pelat baja, 2 papan lambung, 3 papan geladak, 4 kain, 5 logam senjata, 6 geladak baja, 7 kaca, 8 lampu, 9 kulit/organik, 10 emas
POLOS, PELAT, KAYU, GELADAK, KAIN, LOGAM, BAJA, KACA, PIJAR, ORG, EMAS = range(11)
# slot cat: 0 warna sendiri, 1 lambung, 2 bangunan atas, 3 layar/aksen, 4 geladak
def lin(h): return [((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]
class Kapal:
    def __init__(s, nm): s.nm = nm; s.B = {}; s.bag = 'badan'; s.piv = {}; s.info = dict(kubah=[], sisi=[], asap=[], dayung=[], lampu=[]); s.M = None
    def add(s, V, F, col, lap=0, slot=0, halus=False, bag=None):
        V = np.asarray(V, float).reshape(-1, 3)
        F = [tuple(f) for f in F]; t = np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]); a, b, c = V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]; m = V.mean(0)
        if np.einsum('ij,ij->i', np.cross(a - m, b - m), c - m).sum() < 0: F = [f[::-1] for f in F]
        if s.M is not None: V = s.M(V)
        s.B.setdefault(bag or s.bag, []).append((V, F, lin(col) if isinstance(col, str) else col, lap, slot, halus))
    # ===== bentuk dasar =====
    def kotak(s, p, d, col='808080', lap=1, slot=0, rz=0, atas=(1, 1), geser=0, rx=0, bag=None):
        """atas = penyusutan sisi atas (x, y); geser = sisi atas mundur ke y"""
        x, y, z = [q / 2 for q in d]; ax, ay = atas; V = np.array([[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z], [-x * ax, -y * ay + geser, z], [x * ax, -y * ay + geser, z], [x * ax, y * ay + geser, z], [-x * ax, y * ay + geser, z]], float)
        if rx: c, q = math.cos(rx), math.sin(rx); V = V @ np.array([[1, 0, 0], [0, c, q], [0, -q, c]])
        if rz: c, q = math.cos(rz), math.sin(rz); V = V @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]])
        s.add(V + np.array(p, float), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], col, lap, slot, bag=bag)
    def prisma(s, pts, z0, z1, col='808080', lap=1, slot=0, atas=1., geser=(0, 0), bag=None, sumbu='z'):
        """alas segi banyak (x,y) ditarik ke z; sumbu 'x' = profil samping (y,z) ditarik ke kiri-kanan"""
        n = len(pts); P = np.array(pts, float); c = P.mean(0)
        if sumbu == 'x': V = [[z0, *p] for p in P] + [[z1, *(c + (p - c) * atas)] for p in P]
        else: V = [[*p, z0] for p in P] + [[*(c + (p - c) * atas + np.array(geser)), z1] for p in P]
        s.add(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], col, lap, slot, bag=bag)
    def tab(s, a, b, r, r2=None, n=10, col='808080', lap=1, slot=0, tutup=True, bag=None):
        """tabung/kerucut dari a ke b"""
        a, b = np.array(a, float), np.array(b, float); t = b - a; t /= np.linalg.norm(t); u = np.cross(t, (0, 0, 1) if abs(t[2]) < .95 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(t, u); r2 = r if r2 is None else r2; k = np.arange(n) * 2 * pi / n; C = np.cos(k)[:, None] * u + np.sin(k)[:, None] * v
        s.add(np.concatenate([a + C * r, b + C * max(r2, 1e-4)]), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + ([tuple(range(n))[::-1], tuple(range(n, 2 * n))] if tutup else []), col, lap, slot, True, bag)
    def pipa(s, pts, r, n=5, r2=None, col='2c2a28', lap=0, slot=0, bag=None):
        P = np.array(pts, float); m = len(P); V = []; r2 = r if r2 is None else r2
        for i, p in enumerate(P): t = P[min(i + 1, m - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t); u = np.cross(t, (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(t, u); k = np.arange(n) * 2 * pi / n; V.append(p + (np.cos(k)[:, None] * u + np.sin(k)[:, None] * v) * (r + (r2 - r) * i / max(1, m - 1)))
        s.add(np.concatenate(V), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))], col, lap, slot, True, bag)
    def tali(s, a, b, col='4a4034', r=.012): s.pipa([a, b], r, 3, col=col)
    def bola(s, p, d, col='808080', lap=0, slot=0, n=10, atas=False, bag=None):
        d = np.array([d] * 3 if np.isscalar(d) else d, float); m = max(3, n // 2); V = []; lat = np.linspace(0 if atas else -pi / 2, pi / 2, m + 1)
        for q in lat: V += [[math.cos(q) * math.cos(k), math.cos(q) * math.sin(k), math.sin(q)] for k in np.arange(n) * 2 * pi / n]
        s.add(np.array(V) * d + np.array(p, float), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)], col, lap, slot, True, bag)
    def kisi(s, P, col, lap, slot=0, bag=None, tebal=0):
        P = np.asarray(P, float); a, b = P.shape[:2]; F = [(i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j) for i in range(a - 1) for j in range(b - 1)]; V = P.reshape(-1, 3)
        if s.M is not None: V = s.M(V)
        s.B.setdefault(bag or s.bag, []).append((V, F, lin(col) if isinstance(col, str) else col, lap, slot, True))
    def cermin(s, f):
        """jalankan f(+1) dan f(-1) untuk benda kanan-kiri"""
        f(1); f(-1)
    # ===== lambung =====
    def lambung(s, L, B, F, D, haluan=.38, eh=1.5, buritan=.25, eb=.55, lb=.55, rake=.5, rakeb=0., flare=.25, sheer=(.25, .1), tumble=0., lap=1, papan=.12, geladak=BAJA, gcol='808080', gslot=4, n=30, m=9, pel=0., bulat=2.6, col='808080', slot=1, dx=0., tutup=True, y0=0., hy=None, dekz=None):
        """L panjang, B lebar, F tinggi lambung bebas, D kedalaman; lb = lebar buritan; rake = miring haluan; sheer = naiknya geladak (haluan, buritan)"""
        u = np.linspace(0, 1, n); u = u * .75 + .25 * (3 * u ** 2 - 2 * u ** 3); half = lambda q: min((lb + (1 - lb) * min(1, q / buritan) ** eb) if q < buritan else 1, (max(0, 1 - ((q - (1 - haluan)) / haluan) ** eh) if q > 1 - haluan else 1)); H = lambda q: F * (1 + sheer[0] * max(0, (q - .55) / .45) ** 2 + sheer[1] * max(0, (.35 - q) / .35) ** 2); s.H = lambda y: H((y - y0) / L + .5); s.W = lambda y: half(min(1, max(0, (y - y0) / L + .5))) * B / 2; s.L = L; V = []
        for q in u:
            b, h = half(q) * B / 2, H(q); d = D * (1 - max(0, (q - .82) / .18) ** 2 * .75) * (1 - max(0, (.12 - q) / .12) ** 2 * .35); f = flare * max(0, (q - .5) / .5) ** 1.5; row = []
            for t in np.linspace(0, 1, m):
                z = h - (h + d) * t; w = (1 - t ** (bulat * (1.15 - .55 * max(0, (q - .6) / .4)))) ** (1 / 1.9) if t < 1 else 0; w *= 1 - f * min(1, t * 1.6) ; w *= 1 - tumble * max(0, 1 - abs(t - .62) / .62) * 0 if tumble <= 0 else (1 - tumble * max(0, z / max(h, 1e-3))) ; e = max(0, (q - .7) / .3); y = y0 + (q - .5) * L + rake * e ** 2 * (z / max(h, 1e-3) if z > 0 else z / D * .6) - rakeb * max(0, (.15 - q) / .15) * (z / h if z > 0 else z / D); y += pel * max(0, (q - .9) / .1) * math.exp(-((z + .12 * D) / (.45 * D)) ** 2); row.append((b * w + (.02 if t < 1 else 0), y, z))
            V.append(row)
        V = np.array(V); K = V * [-1, 1, 1]; A = np.concatenate([V, K[:, -2::-1]], 1); k = A.shape[1]; Vv = A.reshape(-1, 3) + [dx, 0, 0]; Fc = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]; Fc += [tuple(range(k))[::-1], tuple(range((n - 1) * k, n * k))]; s.add(Vv, Fc, col, lap, slot, True)
        if tutup:
            gz = [(dekz if dekz is not None else r[0][2] - papan) for r in V]; G = [[(-r[0][0] + .03 + dx, r[0][1], z), (dx, r[0][1], z + .015), (r[0][0] - .03 + dx, r[0][1], z)] for r, z in zip(V, gz)]; G = np.array(G); s.kisi(G, gcol, geladak, gslot)
            if papan > 0: # bagian dalam pagar lambung + bibir atas
                for sg in (0, 2): E = np.array([[(r[0][0] * (1 if sg else -1) + dx, r[0][1], r[0][2] + .015), (r[0][0] * (.94 if sg else -.94) + dx, r[0][1], r[0][2] + .015), (r[0][0] * (.94 if sg else -.94) + dx, r[0][1], z)] for r, z in zip(V, gz)]); s.kisi(E, col, lap, slot)
        s.dek = lambda y: H((y - y0) / L + .5) - papan if dekz is None else dekz; return V
    def pagar(s, y0, y1, z=None, n=14, t=.22, col='b8bcbe', inset=.06):
        for sg in (-1, 1):
            Y = np.linspace(y0, y1, n); P = [(sg * (s.W(y) - inset), y, (z if z is not None else s.dek(y)) + t) for y in Y]; s.pipa(P, .008, 3, col=col); s.pipa([(a, b, c - t * .5) for a, b, c in P], .006, 3, col=col)
            for a, b, c in P: s.tab((a, b, c - t), (a, b, c), .008, n=3, col=col, lap=0, tutup=False)
    def jendela(s, x0, x1, y, z, n, w=.1, h=.09, arah='y', col='10161c'):
        for i in range(n): u = x0 + (x1 - x0) * (i + .5) / n; s.kotak((u, y, z) if arah == 'y' else (y, u, z), (w, .02, h) if arah == 'y' else (.02, w, h), col, KACA)
    # ===== meriam =====
    def kubah(s, y, z, n=2, sk=1., pj=1.1, gaya='persegi', x=0, arah=1, cal=.06, col='808080', slot=2, tinggi=.42, sep=None):
        """kubah berputar; asal bagian = poros"""
        i = len(s.info['kubah']); g = f'k{i}'; s.piv[g] = (x, y, z); M0 = s.M; s.M = lambda V: V * sk; w = .3 + .24 * n; h = tinggi; ox = [(j - (n - 1) / 2) * (sep or .26) for j in range(n)]
        s.tab((0, 0, -.12), (0, 0, .06), .46 if gaya != 'kecil' else .2, n=16, col=col, lap=PELAT, slot=slot, bag=g)
        if gaya == 'persegi': s.prisma([(-w * .72, .62), (w * .72, .62), (w, .1), (w * .92, -.62), (-w * .92, -.62), (-w, .1)], .05, h, col, PELAT, slot, .84, (0, -.05), g); s.kotak((0, -.36, h + .03), (w * 1.9, .1, .09), col, PELAT, slot, bag=g); fy = .58
        elif gaya == 'bulat': s.tab((0, 0, .05), (0, 0, h + .12), .62, .6, 22, col, PELAT, slot, bag=g); s.pipa([(.55 * math.cos(a), .55 * math.sin(a), h + .13) for a in np.linspace(0, 2 * pi, 17)], .02, 4, col=col, lap=1, slot=slot, bag=g); fy = .5
        elif gaya == 'modern': s.prisma([(-.34, .5), (.34, .5), (.4, -.1), (.36, -.55), (-.36, -.55), (-.4, -.1)], .05, h + .1, col, PELAT, slot, .66, (0, -.06), g); fy = .42
        elif gaya == 'siluman': s.prisma([(-.3, .62), (.3, .62), (.42, 0), (.3, -.62), (-.3, -.62), (-.42, 0)], .02, h, col, PELAT, slot, .42, (0, 0), g); fy = .4
        elif gaya == 'terbuka': s.kotak((0, .1, .32), (w * 1.5, .06, .5), col, PELAT, slot, bag=g, atas=(.8, 1)); s.kotak((0, -.2, .15), (.3, .7, .16), '4a4e50', LOGAM, bag=g); fy = .12
        else: s.kotak((0, 0, .18), (.24, .3, .22), col, PELAT, slot, bag=g); fy = .1
        zl = h * .58 if gaya not in ('kecil', 'terbuka') else .3 if gaya == 'terbuka' else .22; e = []
        for a in ox: s.tab((a, fy - .1, zl), (a, fy + pj * .45, zl + pj * .03), cal * 1.25, cal, 10, '4e5356', LOGAM, bag=g); s.tab((a, fy + pj * .45, zl + pj * .03), (a, fy + pj, zl + pj * .07), cal * .92, cal * .72, 10, '4e5356', LOGAM, bag=g); s.tab((a, fy + pj * .97, zl + pj * .068), (a, fy + pj + .02, zl + pj * .07), cal * .95, cal * .95, 10, '2a2c2e', LOGAM, bag=g); e.append([round(a * sk, 3), round((fy + pj) * sk, 3), round((zl + pj * .07) * sk, 3)])
        s.M = M0; s.info['kubah'].append(dict(p=[x, y, z], arah=arah, laras=e)); return g
    def aa(s, x, y, z, sg=1, sk=.5, col='808080'):
        """meriam kecil hiasan (tidak berputar)"""
        s.tab((x, y, z), (x, y, z + .14 * sk * 2), .16 * sk, .13 * sk, 8, col, PELAT, 2); s.kotak((x, y, z + .4 * sk), (.34 * sk, .3 * sk, .24 * sk), col, PELAT, 2, atas=(.8, .8)); [s.tab((x + o * sk, y, z + .42 * sk), (x + o * sk + sg * .38 * sk, y + .18 * sk, z + .75 * sk), .035 * sk, .028 * sk, 6, '3a3e40', LOGAM) for o in (-.07, .07)]
    def meriam_sisi(s, ys, z, r=.05, pj=.34, pintu='7a2a20', masuk=0., lub=.19):
        """lubang meriam lambung kiri-kanan"""
        for y in ys:
            for sg in (1, -1): x = s.W(y) - masuk; s.kotak((sg * (x - .02), y, z), (.09, lub, lub), '0c0b0a', POLOS); s.tab((sg * (x - .1), y, z), (sg * (x + pj), y, z + .02), r * 1.15, r, 8, '2a2826', LOGAM); s.tab((sg * (x + pj - .05), y, z + .02), (sg * (x + pj), y, z + .02), r * 1.3, r * 1.3, 8, '2a2826', LOGAM); s.info['sisi'].append([round(sg * (x + pj), 3), round(y, 3), round(z, 3)]); pintu and s.kotak((sg * (x + .07), y, z + lub * .68), (.16, lub, .025), pintu, KAYU, rx=0)
    # ===== layar, tiang, tali =====
    def tiang(s, x, y, z0, z1, r, col='6b4a2c', puncak=None): s.tab((x, y, z0), (x, y + (puncak or 0), z1), r, r * .5, 9, col, KAYU)
    def layar(s, p, w, h, w2=None, gembung=.35, arah=1, rz=0, col='d8cdb2', motif=None, nx=8, nz=6, lengkung=.12):
        """layar segi empat: p = tengah tiang rentang atas; w bawah, w2 atas"""
        w2 = w2 or w * .86; P = np.zeros((nz + 1, nx + 1, 3)); c, q = math.cos(rz), math.sin(rz)
        for i in range(nz + 1):
            for j in range(nx + 1): v = i / nz; u = j / nx * 2 - 1; ww = (w2 + (w - w2) * v) / 2; g = gembung * math.sin(pi * min(1, v * .92 + .08)) ** .8 * (1 - .75 * u * u); lx = ww * u; ly = .06 + g * arah; P[i, j] = (p[0] + lx * c - ly * q, p[1] + lx * q + ly * c, p[2] - h * v + lengkung * h * v ** 4 * (1 - u * u) * 1.)
        s.kisi(P, col, KAIN, 3, 'layar'); s.pipa([(p[0] - w2 * .54 * c, p[1] - w2 * .54 * q, p[2] + .02), (p[0], p[1], p[2] + .03), (p[0] + w2 * .54 * c, p[1] + w2 * .54 * q, p[2] + .02)], .035, 6, col='5a3e26', lap=KAYU)
        if motif: [s.kisi(P[:, a:b + 1] + [0, .012 * arah, 0], motif, KAIN, 0, 'layar') or s.kisi(P[:, a:b + 1] - [0, .012 * arah, 0], motif, KAIN, 0, 'layar') for a, b in ((1, 2), (3, 4), (5, 6))]
    def segitiga(s, a, b, c, g=.2, col='d8cdb2', n=6, bag='layar'):
        """layar segitiga a-b (sisi tegak), c = ujung bawah; menggembung ke kanan"""
        a, b, c = map(lambda q: np.array(q, float), (a, b, c)); P = np.array([[(a + (b - a) * i / n) * (1 - j / n) + c * j / n + [g * math.sin(pi * j / n) * math.sin(pi * (.15 + .7 * i / n)), 0, 0] for j in range(n + 1)] for i in range(n + 1)]); s.kisi(P, col, KAIN, 3, bag)
    def jung_layar(s, y, z, w, h, col='b98a52', miring=.12, bil=7, x=.12):
        """layar jung berbilah bambu"""
        n = bil * 2; P = np.zeros((n + 1, 7, 3))
        for i in range(n + 1): v = i / n; ww = w * (.72 + .28 * math.sin(pi * (.25 + .6 * v))); P[i] = [(x + .1 * math.sin(pi * j / 6) + .05 * (i % 2), y - ww * .34 + ww * j / 6 - miring * h * (1 - v) * (j / 6) , z + h * (1 - v) + .22 * h * (1 - v) * (j / 6 - .4) * 1.) for j in range(7)]
        s.kisi(P[:, ::-1], col, KAIN, 3, 'layar'); [s.pipa([P[i, 0], P[i, 3] + [.03, 0, 0], P[i, 6]], .02, 4, col='4a3018', lap=KAYU, bag='layar') for i in range(0, n + 1, 2)]
    def tangga_tali(s, x, y, z0, z1, xt=0., dy=.28, n=7):
        for sg in (-1, 1):
            for k in (-1, 0, 1): s.tali((sg * x, y + k * dy, z0), (sg * xt, y, z1))
            for i in range(1, n): t = i / n; s.tali((sg * (x + (xt - x) * t), y - dy * (1 - t), z0 + (z1 - z0) * t), (sg * (x + (xt - x) * t), y + dy * (1 - t), z0 + (z1 - z0) * t), r=.009)
    def dayung(s, ys, x, z, pj=1.7, turun=None, col='a67c4e', pol=.03):
        """dayung: satu bagian per sisi, mengayun bersama; asal = lubang dayung tengah"""
        for sg, nm in ((1, 'dayung_ka'), (-1, 'dayung_ki')):
            for y in ys: xx = x if np.isscalar(x) else x(y); b = (sg * (xx + pj * .9), y, z - (turun or z + .12)); s.pipa([(sg * (xx - .2), y, z + .04), b], pol, 4, col=col, lap=KAYU, bag=nm); d = np.array(b) - np.array([sg * xx, y, z]); d /= np.linalg.norm(d); s.pipa([np.array(b) - d * .1, np.array(b) + d * .3], pol * 2.1, 4, col=col, lap=KAYU, bag=nm)
        s.piv['dayung_ka'] = (x if np.isscalar(x) else x(ys[len(ys) // 2]), 0, z); s.piv['dayung_ki'] = (-(x if np.isscalar(x) else x(ys[len(ys) // 2])), 0, z)
    def orang(s, p, col='8a3a2a', sk=1., kulit='9a6a48', topi=None):
        x, y, z = p; s.tab((x, y, z), (x, y, z + .17 * sk), .05 * sk, .065 * sk, 6, '3a3630', 0); s.tab((x, y, z + .15 * sk), (x, y, z + .34 * sk), .068 * sk, .05 * sk, 6, col, 4); s.bola((x, y, z + .4 * sk), .045 * sk, kulit, 0, n=6); topi and s.tab((x, y, z + .42 * sk), (x, y, z + .47 * sk), .055 * sk, .02 * sk, 6, topi, 0)
    def cerobong(s, y, z, h, r, col='808080', slot=2, miring=0, oval=1.5, pita=None, x=0):
        k = np.arange(16) * 2 * pi / 16; P = [(x + r * math.cos(a), y + r * oval * math.sin(a)) for a in k]; s.prisma(P, z, z + h * .88, col, PELAT, slot, .97, (0, -miring * .88)); s.prisma([(a, b - miring * .88) for a, b in P], z + h * .86, z + h, '1a1b1c', PELAT, 0, .95, (0, -miring * .12)); s.info['asap'].append([x, round(y - miring, 3), round(z + h, 3), r]); pita and s.prisma([(a * 1.02, (b - y) * 1.02 + y - miring * .6) for a, b in P], z + h * .6, z + h * .72, pita, PELAT, 0, 1)
    def radar(s, y, z, w=.7, h=.3, x=0, col='5a6062', gaya='piring'):
        s.piv['putar'] = (x, y, z); s.tab((0, 0, 0), (0, 0, .1), .03, n=6, col=col, bag='putar')
        if gaya == 'piring': P = np.array([[(w * (j / 6 - .5), .08 + .1 * (1 - ((j - 3) / 3) ** 2) * -1 + .05, .1 + h * i / 2) for j in range(7)] for i in range(3)]); s.kisi(P, col, 0, bag='putar'); [s.pipa([P[i, 0], P[i, 3], P[i, 6]], .012, 3, col=col, bag='putar') for i in range(3)]
        else: s.kotak((0, 0, .18), (w, .07, h * .5), 'd8dcdd', 0, bag='putar')
    def tiang_radio(s, y, z, h, x=0, palang=2, col='6b7275', kaki=0, w=.6):
        s.tab((x, y, z), (x, y, z + h), .04, .018, 7, col, 1); [s.tab((x + a, y - .4 * kaki, z), (x, y, z + h * .7), .025, .02, 5, col, 1) for a in ((-.28 * kaki, .28 * kaki) if kaki else ())]
        for i in range(palang): q = z + h * (.55 + .3 * i / max(1, palang - 1) if palang > 1 else .7); s.tab((x - w / 2 * (1 - .3 * i), y, q), (x + w / 2 * (1 - .3 * i), y, q), .012, n=4, col=col, lap=0)
    def sekoci(s, x, y, z, sk=1., col='d8d4c8'): s.bola((x, y, z), (.12 * sk, .36 * sk, .1 * sk), col, 2, n=8); s.kotak((x, y, z + .06 * sk), (.16 * sk, .5 * sk, .03 * sk), '6a5a44', 4)
    def silo(s, x, y, z, nx, ny, d=.17, col='7d868a'):
        """tutup peluncur tegak di geladak"""
        s.kotak((x, y, z + .03), (nx * d + .08, ny * d + .08, .06), col, PELAT, 2); [s.kotak((x + (i - (nx - 1) / 2) * d, y + (j - (ny - 1) / 2) * d, z + .07), (d * .82, d * .82, .03), 'a9b0b2', BAJA) for i in range(nx) for j in range(ny)]
    def helipad(s, y, z, r, col='e8ebea'): s.kisi([[(q * math.cos(a), y + q * math.sin(a), z + .012) for a in np.linspace(0, 2 * pi, 25)] for q in (r, r * .9)], col, 0); s.garis(0, y, z, .05, r * 1.2, col); [s.garis(sg * r * .32, y, z, .05, r * .9, col) for sg in (-1, 1)]; s.garis(0, y, z, r * .64, .05, col)
    def garis(s, x, y, z, w, l, col='e8ebea', rz=0): c, q = math.cos(rz), math.sin(rz); s.kisi([[(x + a * w / 2 * c - b * l / 2 * q, y + a * w / 2 * q + b * l / 2 * c, z + .012) for a in (-1, 1)] for b in (-1, 1)], col, 0)
    def ciws(s, x, y, z, k=.5): s.tab((x, y, z), (x, y, z + .3 * k), .2 * k, .17 * k, 10, 'c9ced0', PELAT, 2); s.tab((x, y, z + .3 * k), (x, y, z + .8 * k), .17 * k, n=10, col='e9ecec'); s.bola((x, y, z + .8 * k), .17 * k, 'e9ecec', n=10); s.tab((x, y, z + .5 * k), (x, y + .55 * k, z + .52 * k), .045 * k, n=7, col='2a2c2e', lap=LOGAM)
    def kubah_radar(s, x, y, z, r, col='e4e7e6'): s.tab((x, y, z), (x, y, z + r * .5), r * .5, r * .7, 9, col, PELAT, 2); s.bola((x, y, z + r), r, col, n=12)
    def tabung_torpedo(s, x, y, z, n, pj=1.1, rz=0, col='5a6366'):
        M0 = s.M; c, q = math.cos(rz), math.sin(rz); s.M = lambda V: V @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]]) + [x, y, z]; s.tab((0, 0, 0), (0, 0, .1), .16, n=10, col=col); [s.tab(((i - (n - 1) / 2) * .13, -pj / 2, .18), ((i - (n - 1) / 2) * .13, pj / 2, .18), .06, n=9, col=col, lap=LOGAM) for i in range(n)]; s.M = M0
    def tabung_rudal(s, x, y, z, n=4, pj=.9, rz=.9, naik=.35, col='8b959a'):
        M0 = s.M; c, q = math.cos(rz), math.sin(rz); s.M = lambda V: V @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]]) + [x, y, z]; [s.tab(((i % 2 - .5) * .16, -pj / 2, .12 + .15 * (i // 2)), ((i % 2 - .5) * .16, pj / 2, .12 + .15 * (i // 2) + naik * pj * .5), .07, n=9, col=col, lap=PELAT, slot=2) for i in range(n)]; s.kotak((0, 0, .08), (.34, pj * .5, .16), '5a6366'); s.M = M0
    def heli(s, x, y, z, k=1., col='c8ced0', pita='c8261e'):
        M0 = s.M; s.M = lambda V: V * k + [x, y, z]; s.bola((0, .15, .28), (.17, .42, .19), col, 1, n=10); s.tab((0, -.1, .32), (0, -1.0, .42), .09, .03, 7, col, 1); s.kotak((0, -1.0, .55), (.03, .2, .3), col, 1); s.bola((0, .4, .32), (.13, .2, .12), '16222c', KACA, n=8); s.tab((0, .1, .45), (0, .1, .58), .03, n=5, col='3a3e40'); [s.kotak((0, .1, .58), (.05, 2.0, .012), '2a2c2e', rz=a) for a in (.5, .5 + pi / 2)]; [s.pipa([(sg * .16, .4, .05), (sg * .16, -.2, .05)], .015, 4, col='3a3e40') for sg in (-1, 1)]; s.kotak((0, .1, .3), (.35, .1, .16), pita); s.M = M0
    def jet(s, x, y, z, k=1., rz=0, col='8d979c'):
        M0 = s.M; c, q = math.cos(rz), math.sin(rz); s.M = lambda V: (V * k) @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]]) + [x, y, z]; s.pipa([(0, .8, .16), (0, .35, .19), (0, -.6, .18)], .02, 7, .09, col, 1); s.tab((0, .3, .19), (0, -.65, .18), .1, .085, 8, col, 1); s.prisma([(0, .2), (.52, -.35), (.5, -.5), (.1, -.42), (.28, -.72), (.2, -.78), (-.2, -.78), (-.28, -.72), (-.1, -.42), (-.5, -.5), (-.52, -.35)], .16, .19, col, 1); [s.kotak((sg * .13, -.6, .32), (.02, .2, .26), col, 1, geser=-.08) for sg in (-1, 1)]; s.bola((0, .3, .26), (.05, .16, .06), '16222c', KACA, n=7); s.M = M0
    # ===== simpan =====
    def simpan(s, out, ao=1024, spp=24, pratinjau=None, skala=1.):
        if hasattr(s, 'W') and 'gambar' not in s.info: s.info['gambar'] = [round(s.L * .3, 2), round(s.H(s.L * .3) * .55, 2), round(float(s.W(s.L * .3)), 2)]; s.info['garis'] = [[round(float(y), 2), round(float(s.W(y)), 3), round(float(s.H(y)), 3)] for y in np.linspace(-s.L * .5, s.L * .5, 13)]
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ob = []
        for g, L in s.B.items():
            V = []; F = []; C = []; A = []; H = []; o = 0; pv = np.array(s.piv.get(g, (0, 0, 0)), float); geser = 0 if g[0] == 'k' and g[1:].isdigit() or g in ('putar', 'kipas') or g[:2] == 'x_' else pv
            for v, f, c, lap, sl, hl in L: V.append(v - geser); F += [tuple(i + o for i in q) for q in f]; C.append(np.tile(c, (len(v), 1))); A.append(np.tile([lap / 16, sl / 8, 0], (len(v), 1))); H += [hl] * len(f); o += len(v)
            V = np.concatenate(V); me = bpy.data.meshes.new(g); me.from_pydata(V.tolist(), [], F); me.update(); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.concatenate([np.concatenate(C), np.ones((len(V), 1))], 1).astype(np.float32).ravel()); a = me.attributes.new('_LS', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.concatenate(A).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.set_sharp_from_angle(angle=math.radians(38)); m = bpy.data.materials.new(g); m.use_nodes = True; me.materials.append(m); x = bpy.data.objects.new(g, me); x.location = pv; bpy.context.collection.objects.link(x); ob.append(x)
            for i, h in enumerate(H): me.polygons[i].use_smooth = h or True
        bpy.context.view_layer.update(); bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active = ob[0]
        for x in ob: x.data.uv_layers.new(name='UVMap')
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0015, margin_method='ADD', area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        tri = sum(len(p.vertices) - 2 for x in ob for p in x.data.polygons); W = np.concatenate([np.array([x.matrix_world @ v.co for v in x.data.vertices]) for x in ob]); lo = W.min(0); hi = W.max(0); s.info.update(tri=tri, lo=[round(float(v), 2) for v in lo], hi=[round(float(v), 2) for v in hi])
        if ao:
            sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = spp; w = sc.world = bpy.data.worlds.new('w'); w.light_settings.distance = 1.6; im = bpy.data.images.new('ao', ao, ao, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
            for x in ob: nt = x.data.materials[0].node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t
            for x in ob:
                if x.name == 'layar' or x.name.startswith('dayung'): x.hide_render = True
            for x in ob: x.select_set(not x.hide_render)
            bpy.context.view_layer.objects.active = [x for x in ob if not x.hide_render][0]; bpy.ops.object.bake(type='AO', margin=4, use_clear=True); a = np.empty(ao * ao * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(ao, ao, 4)[::-1, :, 0]
            # sapu noise ringan, isi piksel kosong putih
            import cv2; a = np.where(a <= 0.001, np.nan, a); a = np.nan_to_num(a, nan=1.); a = cv2.bilateralFilter(a.astype(np.float32), 5, .12, 2); cv2.imwrite(f'{out}/{s.nm}_ao.png', (np.clip(a, 0, 1) * 255).astype(np.uint8))
            for x in ob: x.hide_render = False; nt = x.data.materials[0].node_tree; [nt.nodes.remove(n) for n in list(nt.nodes) if n.type == 'TEX_IMAGE']
        bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=f'{out}/{s.nm}.glb', export_format='GLB', use_selection=True, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_attributes=True, export_yup=True, export_materials='PLACEHOLDER'); json.dump(s.info, open(f'{out}/{s.nm}.json', 'w')); print(s.nm, 'segitiga', tri, 'ukuran', s.info['lo'], s.info['hi'], flush=True)
        if pratinjau: s.potret(ob, pratinjau, hi, lo)
    def potret(s, ob, file, hi, lo):
        from mathutils import Vector
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .65, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
        for x in ob: nt = x.data.materials[0].node_tree; p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; nt.links.new(v.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .6
        l = bpy.data.lights.new('s', 'SUN'); l.energy = 4; l.angle = .03; o = bpy.data.objects.new('s', l); o.rotation_euler = (.7, .25, .9); bpy.context.collection.objects.link(o); bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 0)); pl = bpy.context.object; m = bpy.data.materials.new('air'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.02, .09, .12, 1); q.inputs['Roughness'].default_value = .25; pl.data.materials.append(m); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.collection.objects.link(c); sc.camera = c; c.data.lens = 50; L = hi[1] - lo[1]; T = Vector(((hi[0] + lo[0]) / 2, (hi[1] + lo[1]) / 2, hi[2] * .32)); D = max(L, hi[2] * 1.5) * 1.42; p = Vector((D * .72, D * .62, D * .36)); c.location = T + p; c.rotation_euler = (-p).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = 560, 380; sc.render.filepath = file; bpy.ops.render.render(write_still=True)
