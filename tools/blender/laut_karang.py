"""Karang Rempah: gugusan pulau tropis, benteng tua, kampung nelayan, pohon kelapa, bangkai kapal layar."""
from lautkit import *
TEMA.update(lantai='pasir', reruntuhan=[('benteng', 'd8cfbd'), ('batupasir', 'd8c8ac'), ('benteng', 'c9bfae')])
def pasang(s):
    f = lambda x, y: (s * x, s * y); r = 0 if s > 0 else pi; sd = 3 if s > 0 else 8
    pulau(*f(-44, 20), 15, 8.6, 6.5, sd, .3, 1.3); pulau(*f(-37, 22), 7, 5, 4, sd + 5); pulau(*f(-75, 20), 8, 7.5, 4.2, sd + 1, .4); pulau(*f(-74, -21), 7, 6, 3.4, sd + 2, .45); pulau(*f(-20, 11.6), 4, 3, 2.2, sd + 3, .5); pulau(*f(-20, 28.4), 4.4, 3.2, 2.6, sd + 4, .5); pulau(*f(-24, 59), 14, 5.6, 5, sd + 6, .32); pulau(*f(46, 61), 17, 6.4, 6, sd + 7, .3); pulau(*f(4, 64), 8, 5, 3, sd + 9); pulau(*f(-86, 66), 20, 9, 7, sd + 10, .3); pulau(*f(-128, 30), 14, 16, 8, sd + 11); pulau(*f(-130, -22), 13, 14, 7, sd + 12); pulau(*f(88, 73), 26, 10, 8, sd + 13)
[pasang(s) for s in (1, -1)]; darat()
def isi(s):
    f = lambda x, y: (s * x, s * y); r = 0 if s > 0 else pi; sd = 11 if s > 0 else 23
    if s > 0:
        b = f(-45, 20); z = float(np.median(tinggi(b[0] + np.linspace(-4, 4, 9), np.full(9, b[1])))) - .5; T = benteng(*b, z, 4.6, 2.2, .35, 5); ASAP.append((*f(-29.5, 15.5), 5.2, 0)); pipa('papan', [T(2, 1.6, .6), T(2, 1.6, 5.4)], .07, '7a6248', 6); add('polos', [q for w in [[T(2, 1.6, 5.2), T(2, 1.6, 4.2), T(3.9, 1.9, 4.1), T(3.9, 1.9, 5.0)]] for q in (w, w[::-1])], 'c23a2c')
    else:
        [rumah(*letak(*f(a, b), -.1), 2.4, 1.6, 1.0, c, ['d8ccb4', 'c9d4cc', 'e0cdb0'][i % 3]) for i, (a, b, c) in enumerate(((-47, 21, .2), (-43.5, 23, -.3), (-41, 19.6, .5), (-50, 18.4, 1.2)))]; ASAP.append((*f(-29.5, 15.5), 5.2, 0)); mercusuar(*letak(*f(-53, 21), -.2), 8.5)
    for i, (a, b, c) in enumerate(((-34.5, 16.6, .1), (-31.6, 19.4, -.4))): rumah(*f(a, b), .2, 1.9, 1.4, .8, c, 'b8926a', .9, 'papan', 'papan', 'd8c090')
    titian(*f(-35, 17), *f(-33.4, 12.2)); titian(*f(-70, 15), *f(-68.6, 10.4), 1.1)
    bangkai(*f(-24, 51.6), .15, r + .5, 9, 2.5, 2.2, .55, .12, sd, False, 'b09878', layar=True); [bangkai(*f(60, 53.2), .1, r - .3, 7, 2.2, 1.9, -.5, .1, sd + 3, False, 'a08a6c')]
    for cx, cy, rx, ry, n, m in ((-44, 20, 14, 8, 34, 20), (-75, 20, 7, 6.6, 13, 9), (-74, -21, 6, 5, 11, 7), (-20, 11.6, 3, 2, 3, 2), (-20, 28.4, 3.4, 2.4, 4, 3), (-24, 59, 12, 5, 14, 9), (46, 61, 15, 6, 17, 12), (4, 64, 7, 4, 6, 4), (-86, 66, 16, 8, 13, 9)): sebar(n, *f(cx, cy), rx, ry, .45, 3.2, palem, sd + int(cx + 200), 1.15); sebar(m, *f(cx, cy), rx * .7, ry * .7, 1.3, 9, pohon, sd + int(cy + 90), 1.35); sebar(m, *f(cx, cy), rx * .85, ry * .85, .9, 9, semak, sd + 5 + int(cx + 200), .9)
    for i, (a, b, q) in enumerate(((-57.6, 25.4, 1.1), (-30, 27.4, 1.3), (-15.2, 9.6, .8), (-67, 24.6, 1.0), (-66.6, -17.2, 1.0), (-10.6, 57, 1.2), (-38, 56, 1.0), (30.4, 57.4, 1.2), (-52, 11.4, .9))): [batu('tebing', (*(np.array(f(a, b)) + R.uniform(-1, 1, 2) * q), R.uniform(-.2, .3)), (q * R.uniform(.6, 1.1), q * R.uniform(.5, .9), q * R.uniform(.6, 1.2)), 'b8aea0', 7, seed=i + k) for k in range(3)]
[isi(s) for s in (1, -1)]; [ASAP.append((x, y, r, 0)) for x, y, r in ((-60, -24, 5.5), (60, 24, 5.5), (0, 58, 5.5), (0, -58, 5.5), (-58, 52, 5), (58, -52, 5))]
jauh(26, (6, 22), (.17, .27, .24), sun=(.45, -.35, .8), bentuk='gunung')
selesai(((.45, -.38, .80), 3.6, (1, .95, .84)), .9, [((-70, -14, 26), (-30, 14, 0)), ((-60, 2, 16), (-40, 20, 2)), ((20, 4, 14), (44, -20, 2)), ((0, -20, 120), (0, 0, 0))], dict(langit='karang'), 0)
