"""Laut Beku: gunung es, lapisan es apung, pangkalan kutub yang ditinggalkan, hutan pinus."""
from lautkit import *
TEMA.update(lantai='salju', atas='salju', dinding=[('betonlapis', 'c3c6c8'), ('batalama', 'cdbdb4'), ('plester', 'b9c3c6'), ('betonlapis', 'a8b0b2')], reruntuhan=[('betonretak', 'c4c6c8'), ('es', 'ffffff'), ('betonlapis', 'b9bcbd')])
def es(x, y, r, h, sd): # gunung es: beberapa bongkah lancip
    g = np.random.default_rng(sd); batu('es', (x, y, h * .15), (r, r * .8, h * .8), 'f2f8fc', 12, .75, .42, sd, atas='salju'); [batu('es', (x + math.cos(a) * r * .55, y + math.sin(a) * r * .5, h * .05), (r * g.uniform(.35, .6), r * g.uniform(.3, .5), h * g.uniform(.4, .9)), 'eaf4fa', 9, .8, .5, sd + i, atas='salju') for i, a in enumerate(g.uniform(0, 6.28, 4))]; solid(x, y, 0, h * .7, r * .55, r * .4)
def lempeng(x, y, r, sd):
    g = np.random.default_rng(sd); n = 11; a = np.linspace(0, 2 * pi, n + 1); rr = r * g.uniform(.7, 1.12, n + 1); rr[-1] = rr[0]; T = [(x + q * math.cos(b), y + q * math.sin(b) * .8, .34) for b, q in zip(a, rr)]; D = [(p[0] + (p[0] - x) * .04, p[1] + (p[1] - y) * .04, -.6) for p in T]; grid('es', [T, D], 'e4f2fa', luar=(x, y, -.3)); add_luar('salju', [[(x, y, .37), T[i], T[i + 1], T[min(i + 2, n)]] for i in range(0, n, 2)], 'ffffff', (x, y, -9))
def pasang(s):
    f = lambda x, y: (s * x, s * y); sd = 5 if s > 0 else 12; pulau(*f(-43, 20), 14, 8.2, 5, sd, .22, 1.1); pulau(*f(-74, 21), 8, 6.6, 5.5, sd + 1, .2); pulau(*f(-28, 63), 18, 6.4, 6, sd + 2, .2); pulau(*f(52, 64), 20, 7, 8, sd + 3, .2); pulau(*f(-90, 70), 26, 11, 10, sd + 4, .2); pulau(*f(-130, 26), 13, 17, 12, sd + 5, .2); pulau(*f(-130, -24), 13, 14, 10, sd + 6, .2)
[pasang(s) for s in (1, -1)]; darat(('b8ccd6', 'e2e8ee', '6f7680'), (.5, .66))
def isi(s):
    f = lambda x, y: (s * x, s * y); r = 0 if s > 0 else pi; sd = 41 if s > 0 else 67; g0 = lambda x, y, d=0: letak(*f(x, y), d)
    if s > 0:
        z = float(tinggi(*f(-46, 20))); [(HINDAR.append((*f(a, b), q)), pipa('seng', [(*f(a, b), z - 1.5), (*f(a, b), z + h)], q * .8, 'c4c8ca', 22), pipa('salju', [(*f(a, b), z + h), (*f(a, b), z + h + .35), (*f(a, b), z + h + .55)], q * .82, 'ffffff', 22, .1), solid(*f(a, b), 0, z + h, q * .6, q * .6)) for a, b, q, h in ((-50, 21, 1.5, 3.0), (-46.6, 22, 1.5, 2.6))]; hanggar(*f(-41.6, 19.6), 6.4, 2.3, .2, sd, tinggi=1.1); HINDAR.append((*f(-41.6, 19.6), 3.6)); solid(*f(-41.6, 19.6), 0, z + 2, 3, 2, .2)
        for i, (a, b) in enumerate(((-36.6, 21.4), (-47, 17.4))): p = g0(a, b); [pipa('karat', [np.array(p) + [math.cos(k) * .7, math.sin(k) * .7, 0], np.array(p) + [0, 0, 6.4]], .05, 'a04a3a', 5) for k in (0, 2.1, 4.2)]; [pipa('karat', [np.array(p) + [math.cos(k) * .7 * (1 - u), math.sin(k) * .7 * (1 - u), 6.4 * u] for k in (0, 2.1, 4.2, 6.28)], .035, 'c8c4bc' if j % 2 else 'a04a3a', 4) for j, u in enumerate((.15, .35, .55, .75))]; box('pijar', np.array(p) + [0, 0, 6.5], (.16, .16, .16), 'ff5040')
    else:
        p = g0(-45, 20.4, -.3); HINDAR.append((*p[:2], 3)); pipa('betonlapis', [p, np.array(p) + [0, 0, 1.6]], 1.5, 'c9ccce', 20, 1.3); th = np.linspace(0, 2 * pi, 19); D = np.array([[np.array(p) + [2.2 * q * math.cos(a), 2.2 * q * math.sin(a) * .8 - q * 0, 2.2 + 1.1 * q * q + 1.5 * q * math.sin(a) * .6] for a in th] for q in (0.02, .4, .75, 1)]); grid('seng', D, 'e2e6e8'); grid('seng', D[::-1] - [0, 0, .06], 'aab0b4'); solid(*p[:2], 0, p[2] + 3, 1.4, 1.4)
        [rumah(*g0(a, b, -.1), 2.6, 1.5, 1.0, c, d, .2, 'seng', 'salju') for a, b, c, d in ((-40, 18.6, .3, 'a04a3a'), (-39, 22, -.2, '3f6a80'), (-50, 18, .8, 'c8a03a'))]
    kuai(*f(-33.4, 14), 7, 3.6, .9, 'c9ced2', r); drum(*f(-33, 14), 4); petik(*f(-35, 14), .2, .5, 3); HINDAR.append((*f(-33.4, 14), 3))
    es(*f(-20, 12), 2.6, 4.2, sd); es(*f(-21, 28), 3.0, 5.4, sd + 1); es(*f(-72, -20.5), 4.4, 7.0, sd + 2); es(*f(-65, -25), 2.0, 3.2, sd + 3); es(*f(12, 60), 3.6, 6, sd + 4); es(*f(-60.5, 26), 1.7, 2.6, sd + 5); es(*f(80, 55.6), 3, 5, sd + 6); es(*f(-58, 57.6), 2.6, 4.4, sd + 7); es(*f(26, 57.4), 2, 3, sd + 8)
    [lempeng(*f(a, b), q, sd + i) for i, (a, b, q) in enumerate(((-29.4, 25.6, 1.4), (-57.4, 13.4, 1.1), (-26, 13.4, 1.0), (-64.6, 14.6, 1.3), (-79, -15.4, 1.5), (-66.6, -16.2, 1.1), (6, 55.6, 1.6), (18, 62, 2.0), (-44, 55, 1.5), (34, 55, 1.4), (70, 57, 1.6), (-14, 29.6, 1.0)))]
    bangkai(*f(-60, 55), .2, r + .4, 10, 2.5, 2.2, .5, .12, sd, True, '7a6a64')
    for cx, cy, rx, ry, n in ((-43, 20, 13, 7.4, 22), (-74, 21, 7, 6, 13), (-28, 63, 16, 6, 24), (52, 64, 18, 7, 28), (-90, 70, 22, 10, 22)): sebar(n, *f(cx, cy), rx, ry, .7, 7, lambda x, y, z, g: pinus_(x, y, z, g), sd + int(cx + 300), 1.5)
def pinus_(x, y, z, g):
    n = {k: len(v['P']) for k, v in ACC.items()}; pinus(x, y, g.uniform(2.6, 5.2), True, g.random() < .1)
    for k, v in ACC.items():
        for i in range(n[k], len(v['P'])): v['P'][i] = v['P'][i] + [0, 0, z - .15]
[isi(s) for s in (1, -1)]; [ASAP.append((s * x, s * y, r, 0)) for x, y, r in ((-29, 20, 5.4), (-60, 20, 5), (-60, -20, 5.5), (0, 57, 5), (-44, 57, 5)) for s in (1, -1)]
jauh(80, (10, 34), (.40, .45, .52), sun=(-.5, .4, .55), bentuk='gunung')
selesai(((-.5, .42, .56), 2.1, (1, .94, .86)), 1.0, [((-70, -14, 26), (-30, 14, 0)), ((-60, 2, 14), (-40, 20, 2)), ((-10, 34, 16), (20, 62, 2)), ((0, -20, 120), (0, 0, 0))], dict(langit='beku'), .1)
