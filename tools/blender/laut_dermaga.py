"""Dermaga Hancur: pelabuhan kota bekas perang saat senja; kuai retak, derek tumbang, gudang bolong, kapal perang karam dan terbakar."""
from lautkit import *
TEMA.update(lantai='puing', dinding=[('plester', 'cfc4b4'), ('batalama', 'd8c4b8'), ('betonlapis', 'cfcac2'), ('plester', 'b7b9b4')])
KC = ['8e3a2e', '2f5672', 'b07a2c', '3f6a4c', '9a9a94', '6b2f3a']
def tumpuk(x, y, rz, pola, sd, z=1.05):
    g = np.random.default_rng(sd); M = rz_(rz)
    for i, h in enumerate(pola):
        for k in range(h): q = np.array([(i - (len(pola) - 1) / 2) * 2.9 + g.uniform(-.1, .1), g.uniform(-.1, .1), 0]) @ M; kontainer(x + q[0], y + q[1], z + k * 1.16, rz + g.uniform(-.04, .04), KC[g.integers(6)], L=2.7, w=1.15, h=1.13)
def pasang(s):
    f = lambda x, y: (s * x, s * y); sd = 4 if s > 0 else 9; pulau(*f(-46, 28.6), 5, 2.6, 1.4, sd); pulau(*f(-33, 14.8), 4.6, 2.6, 1.4, sd + 1); pulau(*f(-75, 25.4), 5, 3, 1.6, sd + 2); pulau(*f(-73, -20), 7, 5.6, 2.2, sd + 3, .4); pulau(*f(-20, 27.6), 4, 3, 1.5, sd + 4); pulau(*f(30, 60), 10, 3.6, 1.6, sd + 5)
[pasang(s) for s in (1, -1)]; darat(('8a8070', '7a7266', '6f6a62'), (.9, .6))
def isi(s):
    f = lambda x, y: (s * x, s * y); r = 0 if s > 0 else pi; sd = 31 if s > 0 else 57
    # kuai besar di antara jalur
    kuai(*f(-44, 20), 24, 11, rz=r); derek(*f(-50, 21), 1.05, r + (0 if s > 0 else .2), 20); derek(*f(-38.5, 20.4), 1.05, r + pi, 16, '4a6a80'); hanggar(*f(-44.4, 22.4), 6, 2.2, r, sd, tinggi=1.15); solid(*f(-44.4, 22.4), 0, 2.6, 3, 2.1, r); tumpuk(*f(-47, 16.8), r, (2, 3, 1), sd); tumpuk(*f(-36, 16.6), r, (1, 2), sd + 1); puing(*f(-33.6, 22.6), 2.4, 1.6, 26, True); petik(*f(-41.4, 18), .3, .5, 5); drum(*f(-40, 23.6), 5)
    kuai(*f(-76, 19.6), 11, 9, rz=r); gedung(*f(-77.6, 19.6), 5, 4, 5, sd % 4, .55, sd, jendela=(.62, .68)); tumpuk(*f(-72.4, 21), pi / 2, (2, 1), sd + 4); API.append((*f(-75, 17), 3.4, 1.2))
    bangkai(*f(-20, 12.4), .3, r + .35, 11, 2.7, 2.5, .5, .10, sd, True, '8a6a5c', True); bangkai(*f(-20.5, 27.8), .1, r - .5, 8, 2.2, 2.0, -.7, .16, sd + 1, True, '7a6a60'); bangkai(*f(-72, -21), .5, r + 1.0, 9, 2.4, 2.2, .45, .1, sd + 2, True, '8a5a4a')
    # tepi kota
    x = -112
    while x < 112:
        w = float(R.uniform(9, 17)); c = x + w / 2; q = (c * s + 400) % 1; kuai(*f(c, 71.5), w + .1, 17 + R.uniform(-1.5, 1.5), 1.05, ['c4c0b6', 'b4b0a6', 'cbc4b6'][int(R.integers(3))]); t = int(R.integers(4)); y = 68.5
        if t < 2: n = max(3, int(w / BAY) - 2); gedung(*f(c, y + 1.5), n, 4, int(R.integers(3, 8)), int(R.integers(4)), R.uniform(.35, .7), int(R.integers(999)), sisi='NSEW')
        elif t == 2: hanggar(*f(c, y), w - 2, 2.9, 0, int(R.integers(99)), tinggi=1.1, lubang=.14); derek(*f(c + 1, y - 2), 1.05, 0 if s > 0 else pi, 18, 'b0742c') if w > 12 else None
        else: tumpuk(*f(c, y - 1), 0, tuple(int(v) for v in R.integers(1, 4, 3)), int(R.integers(99))); puing(*f(c + 2, y + 2), 3, 2, 24, bool(R.random() < .5)); cerobong(*f(c - 3, y + 3), 11, .8)
        x += w + (0 if R.random() < .6 else 3)
    for a, b in ((-58, 58), (0, 59), (62, 58.6)): titian(*f(a, b + 6), *f(a + R.uniform(-1, 1), b - 1.4), 1.3, .85, .25)
    bangkai(*f(33, 58.4), .2, r + .1, 13, 3.0, 2.8, .38, -.08, sd + 5, True, '7a5a4c', True); bangkai(*f(-86, 58), .1, r - .2, 8, 2.2, 2, .6, .1, sd + 6, True, '8a6a5c'); [box('karat', (*f(a, b), .1), (.24, .24, 2.6), '8a6a5a', R.uniform(0, 1), M=acakM(.25)) for a, b in ((-58, 15), (-59, 17), (-30, 26), (-29, 24.4), (-64, -24), (-12, 56))]
[isi(s) for s in (1, -1)]; [ASAP.append((s * x, s * y, r, 0)) for x, y, r in ((-29, 21, 5), (-61, 21, 5), (-58, -22, 5.5), (12, 57, 5)) for s in (1, -1)]
jauh(150, (8, 34), (.12, .095, .08), sun=(-.7, .5, .35), bentuk='kota')
selesai(((-.62, .46, .42), 3.4, (1, .68, .40)), 1.0, [((-70, -14, 26), (-30, 14, 0)), ((-60, 4, 14), (-40, 20, 2)), ((-10, 36, 16), (20, 66, 2)), ((0, -20, 120), (0, 0, 0))], dict(langit='dermaga'), .2)
