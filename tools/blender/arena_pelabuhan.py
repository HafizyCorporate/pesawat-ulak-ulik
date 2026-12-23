"""Pelabuhan Malam: ngarai kontainer, derek raksasa, kapal kargo patah, gudang, lampu sorot, cahaya bulan."""
from arenakit import *
TEMA.update(lantai='betonretak', jalan='aspal', dinding=[('betonlapis', 'aeb4ba'), ('batalama', 'c0a89c'), ('plester', '9fb0b4'), ('betonlapis', 'c0bcb2')])
KAWAH.extend(KAWAH_BAKU); tanah(col='7f8488'); dasar()
KC = ['8e3a2e', '2f5672', 'b07a2c', '3f6a4c', '9a9a94', '6b2f3a', '2e6b70']
def tumpuk(x, y, rz, pola, sd):
    """pola: tinggi tiap kolom"""
    g = np.random.default_rng(sd); M = rz_(rz)
    for i, h in enumerate(pola):
        for k in range(h): q = np.array([(i - (len(pola) - 1) / 2) * 6.6 + g.uniform(-.25, .25), g.uniform(-.2, .2), 0]) @ M; kontainer(x + q[0], y + q[1], k * 2.86 + .05, rz + g.uniform(-.03, .03), KC[g.integers(7)])
def derek(x, y, rz=0, h=22, col='c07a26'):
    M = rz_(rz); T = lambda a, b, z: np.array([a, b, 0]) @ M + [x, y, z]
    for a in (-5, 5):
        for b in (-6, 6): box('karat', T(a, b, h / 2), (.9, .9, h), col, rz); box('polos', T(a, b, .5), (1.8, 1.4, 1), '2a2a2c', rz)
        box('karat', T(a, 0, h * .55), (.7, 12, .7), col, rz); pipa('karat', [T(a, -6, h * .1), T(a, 6, h * .55)], .25, col, 6)
    for b in (-6, 6): box('karat', T(0, b, h), (11, .9, .9), col, rz); pipa('karat', [T(-5, b, h * .55), T(5, b, h)], .22, col, 6)
    for a in (-1.6, 1.6): box('karat', T(a, 3, h + .9), (.7, 34, 1.0), col, rz); pipa('karat', [T(a, 20, h + 1.4), T(0, 0, h + 7), T(a, -13.5, h + 1.4)], .16, col, 5)
    [box('karat', T(0, b, h + .9), (3.4, .3, .4), col, rz) for b in np.arange(-13, 20, 3.)]; pipa('karat', [T(0, 0, h + 1), T(0, 0, h + 7)], .3, col, 8); box('seng', T(0, -9, h + 2.6), (3.2, 5, 2.6), 'c8ccd0', rz); box('polos', T(0, 11, h - .3), (2.2, 2.2, 1.4), '34383c', rz); [pipa('logam', [T(u, 11, h - 1), T(u, 11, h - 8)], .04, '1a1a1c', 4) for u in (-.8, .8)]; box('karat', T(0, 11, h - 8.2), (6, 2.4, .5), 'c8a030', rz); box('pijar', T(0, -6.6, h * .55), (1.6, .2, .3), 'dfe9ff', rz); LAMPU.append((tuple(T(0, -4, h * .5)), 1500, .5, (.75, .86, 1)))
def kapal(x, y, rz, fl):
    """dua potong lambung kapal kargo, di tengahnya celah buat diterobos"""
    M = rz_(rz); T = lambda a, b, z: np.array([a, b, 0]) @ M + [x, y, z]; W = 5.6; H = 9
    def lambung(a0, a1, haluan):
        A = np.linspace(a0, a1, 13); rows = []
        for a in A: u = (a - a0) / (a1 - a0); w = W * (1 - max(0, (u - .55) / .45) ** 2.2 * .96) if haluan else W * (1 - .12 * max(0, .3 - u)); rake = 1 + (.10 * u if haluan else 0); rows.append([T(a * rake if z > .5 else a, s * w * k, z) for s, z, k in ((-1, H, 1), (-1, H * .55, .98), (-1, .3 * H, .93), (-1, 0, .75), (1, 0, .75), (1, .3 * H, .93), (1, H * .55, .98), (1, H, 1))])
        R_ = np.array(rows); L_ = tuple(T((a0 + a1) / 2, 0, H * .55)); grid('karat', R_[:, 2:6], 'c86a58', luar=L_); grid('kontainer', R_[:, 0:3], '55788c', luar=L_); grid('kontainer', R_[:, 5:8], '55788c', luar=L_); C = (R_[:, 0] + R_[:, 7]) / 2; ins = lambda q: C[:, None] + (R_[:, [0, 7]] - C[:, None]) * q; d0 = ins(.965) - [0, 0, 1.2]; grid('kontainer', np.stack([ins(1.)[:, 0], ins(.965)[:, 0]], 1), '8aa4b2', luar=tuple(T((a0 + a1) / 2, 0, -50))); grid('kontainer', np.stack([ins(1.)[:, 1], ins(.965)[:, 1]], 1), '8aa4b2', luar=tuple(T((a0 + a1) / 2, 0, -50))); grid('karat', d0, 'a08070', luar=tuple(T((a0 + a1) / 2, 0, -50))); A0 = tuple(T((a0 + a1) / 2, -90, H)); A1 = tuple(T((a0 + a1) / 2, 90, H)); grid('kontainer', np.stack([ins(.965)[:, 0], d0[:, 0]], 1), '55788c', luar=A0); grid('kontainer', np.stack([d0[:, 1], ins(.965)[:, 1]], 1), '55788c', luar=A1); return R_
    lambung(3.2, 17, True); lambung(-3.2, -15.5, False); solid(*T(9, 0, 0)[:2], 0, 7.4, 4.6, 4.6, rz); solid(*T(-9.4, 0, 0)[:2], 0, 7.6, 6, 5, rz)
    for s in (3.2, -3.2): [pipa('logam', [T(s, b, z), T(s - .9 * np.sign(s) * R.uniform(.3, 1.2), b + R.uniform(-.4, .4), z + R.uniform(-.4, .4))], .06, '4a3428', 4) for b in np.linspace(-5, 5, 8) for z in (2, 5, 7.6)]; add('kaca', [[T(s + .05 * np.sign(s), -5.2, .2), T(s + .05 * np.sign(s), 5.2, .2), T(s + .05 * np.sign(s), 5.4, 7.7), T(s + .05 * np.sign(s), -5.4, 7.7)][::int(np.sign(-s))]], '0c0d0f')
    for k, (w, d, h) in enumerate(((9, 5, 2.4), (8.4, 4.4, 2.2), (7.6, 3.8, 2.2), (9.8, 3.2, 1.8))): z = 7.8 + sum((2.4, 2.2, 2.2, 1.8)[:k]); box('polos', T(-12, 0, z + h / 2), (d, w, h), 'b8b6ae', rz); [box('kaca', T(-12 + q * (d / 2 + .02), b, z + h * .6), (.05, .8, .7), '101418', rz) for q in (-1, 1) for b in np.linspace(-w / 2 + 1, w / 2 - 1, 6)]
    tabung('karat', T(-14, 0, 16), 1.0, 3.6, '7a2f28', 16); solid(*T(-12, 0, 0)[:2], 7.6, 16, 2.2, 4.2, rz); API.append((*T(-9, 2, 0)[:2], 8, 2.4)); LAMPU.append((tuple(T(-8, 2, 11)), 1500, .8, (1, .42, .12))); [kontainer(*T(a, b, 0)[:2], 7.85 + k * 2.86, rz, KC[int(a + b + k + 20) % 7]) for a, b, k in ((7.4, -2.6, 0), (7.4, 2.6, 0), (7.4, 2.6, 1))]
def blok(cx, cy, tipe, sd, fl):
    f = lambda a, b: (cx + fl * a, cy + fl * b); g = np.random.default_rng(sd)
    if tipe == 'kontainer':
        for i, (b, pl) in enumerate(((11.5, (3, 4, 2, 4)), (3.9, (4, 2, 0, 3)), (-3.9, (2, 0, 3, 5)), (-11.5, (4, 3, 5, 2)))): tumpuk(*f(0, b), 0, pl[::fl], sd + i)
        kontainer(*f(-3.3, -3.9), 0, .0, KC[3], True); kontainer(*f(3.3, 3.9), 0, .3, KC[0], True); ASAP.append((*f(-3.3, -3.9), 4, 6)); ASAP.append((*f(3.3, 3.9), 4, 6)); drum(*f(-1, 0), 3)
    if tipe == 'derek':
        derek(*f(-3, -2), 0 if fl > 0 else pi, 21); derek(*f(9, 0), 0 if fl > 0 else pi, 17, '3f6a80'); tumpuk(*f(-8, 11.5), 0, (3, 2), sd); tumpuk(*f(-12.4, -3), pi / 2, (2, 3), sd + 1); puing(*f(2, 8), 4, 1.6, 26, True); ASAP.append((*f(-2, 0), 4, 7)); truk(*f(2, -9), .4)
    if tipe == 'gudang':
        hanggar(*f(0, 6.4), 28, 7.4, 0, sd, tinggi=1.15, col='9fb0b8'); hanggar(*f(-5, -9), 18, 5.4, 0, sd + 1, tinggi=1.4, col='b0a898'); gedung(*f(11, -9), 4, 5, 7, sd, .5, sd); ASAP.append((*f(0, 6.4), 4, 7)); petik(*f(5, 3), .2, 1.3, 4); petik(*f(-6, 9), .7, 1.3, 4); tabung('pijar', (*f(3, 6.4), 7.6), .3, .1, 'ffdca0', 10); LAMPU.append(((*f(3, 6.4), 6.8), 700, .3, (1, .8, .5)))
    if tipe == 'kapal':
        kapal(*f(0, -1), .16 if fl > 0 else pi + .16, fl); puing(*f(1, 9.5), 4, 1.6, 26); tumpuk(*f(-8, 12), 0, (2, 3), sd); ASAP.append((*f(0, -1), 4, 6.5)); drum(*f(10, 9), 5)
susun(blok, ('kontainer', 'derek', 'gudang', 'kapal'), 80); tepi_gedung((4, 9)); markas(); isi_jalur(8, .85, 18., 9)
jembatan(-20, -15, 15, 11.5, 9, (-3, 5), 'b0b4b8', (-11, 11)); jembatan(20, -15, 15, 11.5, 9, (-5, 3), 'b0b4b8', (-11, 11)); ASAP.extend(ASAP_BAKU)
jauh(170, (6, 26), (.016, .021, .032), sun=(.3, -.5, .5), tanah_=(.018, .026, .038))
selesai(((-.2, .72, .55), .9, (.62, .76, 1)), 0.9, [((-88, -8, 9), (0, 4, 5)), ((-34, -20, 16), (-18, 26, 8)), ((-6, -44, 13), (-20, -22, 5)), ((-80, 24, 9), (-50, 26, 6))], dict(langit='pelabuhan'), 1.6)
