"""Garis Beku: kawasan pabrik bersalju, cerobong, hutan pinus, silo, dan rel kereta."""
from arenakit import *
TEMA.update(lantai='salju', jalan='puing', atas='salju', dinding=[('betonlapis', 'c3c6c8'), ('batalama', 'cdbdb4'), ('plester', 'b9c3c6'), ('betonlapis', 'a8b0b2')], reruntuhan=[('betonretak', 'c4c6c8'), ('batalama', 'cbb8ae'), ('betonlapis', 'b9bcbd')])
KAWAH.extend(KAWAH_BAKU); tanah(); dasar(False, False, None, 'b9c2cc')
def gerbong(x, y, rz, col, terguling=False):
    M = rz_(rz); T = lambda a, b, z: np.array([a, b, 0]) @ M + [x, y, z]; box('karat', T(0, 0, 1.75), (7.4, 2.3, 2.5), col, rz, atas='salju'); [box('karat', T(a, s * 1.17, 1.75), (.16, .1, 2.5), '6b5a50', rz) for a in np.linspace(-3.6, 3.6, 7) for s in (-1, 1)]; box('polos', T(0, 0, .45), (7.0, 1.6, .3), '26282a', rz); [pipa('logam', [T(a, -.95, .42), T(a, .95, .42)], .4, '3a3432', 14) for a in (-2.7, -1.8, 1.8, 2.7)]
def rel(x0, x1, y):
    [box('polos', (x, y, .12), (.35, 2.5, .16), '3b2f28') for x in np.arange(x0, x1, .95)]; [box('logam', ((x0 + x1) / 2, y + q, .28), (x1 - x0, .1, .18), '6b6a68') for q in (-.75, .75)]
def silo(x, y, h=13, r=2.7): tabung('seng', (x, y, 0), r, h, 'c4c8ca', 26, None, False); tabung('salju', (x, y, h), r * 1.02, 1.6, 'ffffff', 26, .5); [pipa('logam', [(x, y, z), (x, y, z + .16)], r + .06, '55585a', 26) for z in np.arange(1.5, h, 2.3)]; solid(x, y, 0, h, r * .7, r * .7)
def blok(cx, cy, tipe, sd, fl):
    f = lambda a, b: (cx + fl * a, cy + fl * b)
    if tipe == 'pabrik':
        gedung(*f(-7, 9), 8, 6, 7, sd, .45, sd, jendela=(1.3, 1.3)); hanggar(*f(1, -7), 26, 7.2, 0, sd, lubang=.13, tinggi=1.1); cerobong(*f(6, 7), 27, 1.8); cerobong(*f(11, 9), 22, 1.6); puing(*f(9, 2.6), 4, 1.8, 26, True); ASAP.append((*f(1, -7), 4, 7)); petik(*f(5, -10), .2); drum(*f(-6, -4), 4)
    if tipe == 'silo':
        [silo(*f(a, b), h) for a, b, h in ((-11, 9, 15), (-4.5, 9, 13), (-11, -9, 12), (9.5, 10, 14))]; pipa('logam', [(*f(-11, 9), 15.5), (*f(-4.5, 9), 14), (*f(9.5, 10), 15.5)], .3, '6b6e70', 10); rangka(*f(4, -4), 16, 14, 2, 7.6, sd, lubang=.2); ASAP.append((*f(4, -4), 4, 7.5)); ASAP.append((*f(-10, 0), 4, 5.5)); puing(*f(-6, -2), 3.4, 1.4, 20, True)
    if tipe == 'hutan':
        g = np.random.default_rng(sd)
        for a, b in g.uniform((-14, -13), (14, 13), (46, 2)):
            if math.hypot(a, b) > 5.5 and abs(b - a * .3) > 2.6: pinus(*f(a, b), g.uniform(7, 14), True, g.random() < .22)
        ASAP.append((*f(0, 0), 4.5, 7.5)); truk(*f(-1, 2), .4, bakar=True); [batu('betonlapis', (*f(a, b), .4), (1.8, 1.4, 1.5), 'a9adb0', 9, atas='salju', seed=i) for i, (a, b) in enumerate(((-6, 5), (7, -5), (11, 2)))]
    if tipe == 'stasiun':
        rel(cx - 15, cx + 15, cy + fl * 1); rel(cx - 15, cx + 15, cy - fl * 4); gerbong(*f(-8, 1), 0, '8a5a4a'); gerbong(*f(.3, 1), .04, '5a6a62'); gerbong(*f(8, -4.4), .13, '8a5a4a'); gedung(*f(-3, 10.5), 10, 4, 5, sd, .5, sd); gedung(*f(10.5, 9), 4, 6, 9, sd + 1, .5, sd + 2); gedung(*f(-9, -11), 6, 4, 7, sd + 2, .6, sd + 1); puing(*f(4, -10), 5, 2.4, 34, True); ASAP.append((*f(5, 2), 4.5, 7))
susun(blok, ('pabrik', 'silo', 'hutan', 'stasiun'), 40); tepi_gedung((4, 10)); markas(); isi_jalur(7, .35, 18., 10); [pinus(R.uniform(-80, 80), R.choice([-1, 1]) * R.uniform(59.5, 62), R.uniform(6, 11), True, R.random() < .3) for _ in range(34)]
jembatan(-20, -15, 15, 11.5, 9, (-3, 5), 'b9bdc0', (-11, 11)); jembatan(20, -15, 15, 11.5, 9, (-5, 3), 'b9bdc0', (-11, 11)); ASAP.extend(ASAP_BAKU)
jauh(170, (6, 24), (.36, .40, .45), sun=(.3, -.5, .5), bentuk='gunung', tanah_=(.52, .56, .62))
selesai(((-.5, .55, .5), 1.6, (1, .93, .84)), 1.0, [((-88, -8, 9), (0, 4, 5)), ((-34, -20, 16), (-18, 26, 8)), ((-75, -40, 9), (-45, -20, 4)), ((-8, -44, 9), (-25, -20, 3))], dict(langit='salju'), 0)
