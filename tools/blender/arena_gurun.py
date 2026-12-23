"""Badai Gurun: kota lumpur, lengkung batu, menara minyak, bangkai kendaraan di pasir."""
from arenakit import *
TEMA.update(lantai='pasir', jalan='kerikil', atas=None, dinding=[('batupasir', 'ffffff'), ('plester', 'd9bd92'), ('batupasir', 'e8d2ae'), ('plester', 'e2cba4')], slab='betonretak', reruntuhan=[('batupasir', 'f0dcb8'), ('plester', 'd2b48a'), ('batupasir', 'd8c09a')])
KAWAH.extend(KAWAH_BAKU)
def bukit(G, H): ln = np.min([np.abs(G[..., 1] - l) for l in LANE], 0); k = np.clip((ln - 9) / 6, 0, 1) * np.clip((78 - np.abs(G[..., 0])) / 6, 0, 1); return H + k * 1.1 * np.sin(G[..., 0] * .22 + np.sin(G[..., 1] * .16) * 2)
tanah(bukit=bukit); dasar(False, False, None, 'e8d8bc')
TB = 'f2d6b4'
def lengkung(x, y, rz, L=13, h=13, sd=1):
    M = rz_(rz); T = lambda a, b: tuple(np.array([a, b, 0]) @ M + [x, y, 0])
    for s in (-1, 1): p = T(s * L / 2, 0); batu('tebing', (p[0], p[1], h * .4), (3.6, 3.8, h * .62), TB, 16, .5, .4, sd + s); solid(p[0], p[1], 0, h * .7, 1.8, 1.8); batu('tebing', (p[0] + 2.6 * s, p[1] + 1.5, 1), (3, 3, 2.4), TB, 10, .5, .5, sd + 5 * s)
    a = np.linspace(-1, 1, 17); an = np.linspace(0, 2 * pi, 15); P = np.array([[np.array(T(q * L * .56, (2.3 + .8 * q * q) * math.cos(b) * (1 + .18 * math.sin(5 * q + 2 * b + sd)))) + [0, 0, h * (.98 - .22 * q * q) + (1.7 + q * q) * math.sin(b) * (1 + .16 * math.sin(3 * b + 7 * q))] for b in an] for q in a]); P[:, -1] = P[:, 0]; grid('tebing', P, TB)
def menara_minyak(x, y, h=20, w=6):
    k = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; P = lambda i, u: np.array([x + k[i % 4][0] * w / 2 * (1 - .78 * u), y + k[i % 4][1] * w / 2 * (1 - .78 * u), .4 + h * u]); U = np.linspace(0, 1, 7)
    for i in range(4):
        pipa('karat', [P(i, 0), P(i, .5), P(i, 1)], .2, 'd8b8a8', 6)
        for a, b in zip(U[:-1], U[1:]): pipa('karat', [P(i, a), P(i + 1, b)], .1, 'c8a898', 5); pipa('karat', [P(i + 1, a), P(i, b)], .1, 'c8a898', 5); pipa('karat', [P(i, b), P(i + 1, b)], .12, 'c8a898', 5)
    box('polos', (x, y, h + .7), (2.2, 2.2, .3), '4a4038'); box('betonretak', (x, y, .3), (w + 2, w + 2, .8), 'e0cfb0'); API.append((x, y, h * .12, 2.4)); LAMPU.append(((x, y, 4), 1400, 1, (1, .42, .12)))
def tangki(x, y, r=3.4, h=5, api=False): tabung('karat', (x, y, 0), r, h, 'e8d8c8', 28); [pipa('logam', [(x, y, z), (x, y, z + .14)], r + .05, '6b5a48', 28) for z in (1.6, 3.3, h - .1)]; solid(x, y, 0, h, r * .72, r * .72); API.append((x + r * .4, y, h, 2.2)) if api else None
def blok(cx, cy, tipe, sd, fl):
    f = lambda a, b: (cx + fl * a, cy + fl * b); g = np.random.default_rng(sd)
    if tipe == 'kampung':
        for i, (a, b, nx, ny, nf) in enumerate(((-10, 9, 4, 4, 4), (-2, 10, 3, 4, 6), (7, 9, 5, 4, 3), (-11, -1, 3, 4, 5), (-9.5, -10.5, 5, 3, 3), (2.5, -10, 4, 4, 7), (11, -9, 3, 5, 4), (11.5, 1, 2, 3, 3))): gedung(*f(a, b), nx, ny, nf, sd + i, g.uniform(.3, .75), sd + i * 3, jendela=(.7, .9))
        ASAP.append((*f(1, 0), 4, 7.5)); [pipa('polos', [(*f(a, b), 0), (*f(a, b), 3)], .08, '4a3a28', 5) for a, b in ((-3, -3), (4, -3), (4, 3), (-3, 3))]; box('karat', (*f(.5, 0), 3), (7.6, 6.4, .1), 'c8a070', .0); drum(*f(-5, 3), 4)
    if tipe == 'lengkung':
        lengkung(*f(-5, 0), .35, 14, 14, sd); lengkung(*f(8, 5), 1.5, 12, 11, sd + 3); [batu('tebing', (*f(a, b), .5), (s * 1.3, s, s * 1.2), TB, 11, .5, .5, i + sd) for i, (a, b, s) in enumerate(((-13, 11, 4.5), (0, 12, 3.4), (12, -9, 5), (-1, -11, 3.5), (-13, -10, 4)))]; solid(*f(12, -9), 0, 5, 3, 2.6); solid(*f(-13, 11), 0, 4.5, 3, 2.4); ASAP.append((*f(-4, 0), 5, 7)); truk(*f(4, -4), 1.2, '8a7a5a')
    if tipe == 'minyak':
        menara_minyak(*f(-9, 6)); menara_minyak(*f(6, -6), 17); tangki(*f(9, 8), api=True); tangki(*f(1.5, 9.5), 2.8, 4.4); tangki(*f(-11, -8.5), 3.6, 5.4); pipa('karat', [(*f(9, 8), 1), (*f(0, 2), 1), (*f(-11, -8.5), 1)], .28, 'c8a898', 10); hanggar(*f(-1, -2.5), 13, 5.6, .5, sd, 'karat', 'd8b8a0', .16, 1.2); ASAP.append((*f(-1, -2.5), 4, 6.5)); drum(*f(11, 1), 5)
    if tipe == 'reruntuh':
        rangka(*f(-4, 1), 20, 18, 2, 7.8, sd, col='f0dcba', lubang=.2); gedung(*f(11, 7), 3, 5, 6, sd, .7, sd); gedung(*f(10.5, -8.5), 4, 4, 4, sd + 1, .7, sd + 1); puing(*f(9, 0), 4, 1.8, 26, True); mobil(*f(-6, 3), .4, bakar=True); ASAP.append((*f(-4, 1), 4, 7.5))
susun(blok, ('kampung', 'lengkung', 'reruntuh', 'minyak'), 60)
def tepi(x, s):
    if R.random() < .45 and abs(x + 7) < X - 16: batu('tebing', (x + 7, s * 68, 2), (8, 5.5, R.uniform(8, 16)), TB, 15, .5, .4, int(R.integers(99))); solid(x + 7, s * 68, 0, 7, 5, 3.6); return 14
    n = int(R.integers(4, 7)); w = n * BAY
    if abs(x + w / 2) < X - 16: gedung(x + w / 2, s * 66, n, 3, int(R.integers(3, 7)), int(R.integers(4)), R.uniform(.25, .7), int(R.integers(999)), sisi='S' if s > 0 else 'N', jendela=(.7, .9))
    return w + 1.5
pagar_tepi(tepi); markas(lambda y, s: gedung(s * 103, y, 3, 4, int(R.integers(3, 6)), int(R.integers(4)), R.uniform(.2, .6), int(R.integers(999)), sisi='W' if s > 0 else 'E', jendela=(.7, .9))); isi_jalur(8, 0, 36., 12)
lengkung(-20, 0, 1.57, 17, 13, 2); lengkung(20, 0, 1.57, 17, 13, 6); ASAP.extend(ASAP_BAKU)
jauh(150, (8, 30), (.44, .29, .17), sun=(.35, -.5, .5), bentuk='gunung', tanah_=(.50, .36, .22))
selesai(((-.5, .5, .62), 4.6, (1, .82, .58)), .95, [((-88, -8, 9), (0, 4, 5)), ((-36, -4, 9), (-14, 24, 7)), ((-80, 10, 16), (-55, 26, 3)), ((-6, -44, 12), (-22, -20, 3))], dict(langit='gurun'), 0)
