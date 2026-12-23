"""Malam Badai: karang tajam, mercusuar menyala, kuburan kapal segala zaman, sinar bulan."""
from lautkit import *
TEMA.update(lantai='kerikil', reruntuhan=[('tebing', '8a8a90'), ('betonretak', 'a0a0a4'), ('papan', '8a8078')])
def taring(x, y, r, h, sd): [batu('tebing', (x + math.cos(a) * r * k, y + math.sin(a) * r * k, h * .1), (r * (.75 - .3 * k), r * (.6 - .25 * k), h * (1 - .4 * k)), '8f8d92', 9, .85, .5, sd + i) for i, (a, k) in enumerate(((0, 0), (1.1, .8), (3.0, .9), (4.8, .8)))]; solid(x, y, 0, h * .8, r * .5, r * .4)
def pasang(s):
    f = lambda x, y: (s * x, s * y); sd = 6 if s > 0 else 15; pulau(*f(-44, 20), 13, 8, 6, sd, .16, .9); pulau(*f(-74, 20), 7.6, 6, 5, sd + 1, .16, .9); pulau(*f(-74, -21), 6, 5, 3.6, sd + 2, .2); pulau(*f(-30, 62), 17, 6, 7, sd + 3, .16, .9); pulau(*f(50, 63), 19, 7, 8, sd + 4, .16, .9); pulau(*f(-88, 70), 24, 11, 10, sd + 5, .16); pulau(*f(-130, 24), 13, 16, 11, sd + 6, .2); pulau(*f(-130, -24), 13, 14, 9, sd + 7, .2)
[pasang(s) for s in (1, -1)]; darat(('5a5650', '4a5240', '4a484c'), (.7, .72))
def isi(s):
    f = lambda x, y: (s * x, s * y); r = 0 if s > 0 else pi; sd = 71 if s > 0 else 97; g0 = lambda x, y, d=0: letak(*f(x, y), d)
    if s > 0: mercusuar(*g0(-46, 20, -.3), 10, 1.15); rumah(*g0(-41.6, 21, -.1), 2.6, 1.7, 1.1, .3, 'c0bab0'); LAMPU.append((tuple(np.array(g0(-41.6, 19.4)) + [0, 0, 1.2]), 70, .2, (1, .7, .38)))
    else: mercusuar(*g0(-46, 20, -.3), 10, 1.15, patah=True); rumah(*g0(-41, 20, -.1), 2.4, 1.6, 1.0, -.4, 'a8a49c'); API.append((*g0(-48.5, 18, .4)[:2], g0(-48.5, 18)[2] + .4, 1.2)); LAMPU.append((g0(-48.5, 18, 1.6), 500, .6, (1, .42, .12)))
    [taring(*f(a, b), q, h, sd + i) for i, (a, b, q, h) in enumerate(((-20, 11.8, 2.0, 3.0), (-17, 14, 1.1, 2.0), (-21, 28.6, 2.2, 3.4), (-60, 26, 1.4, 2.2), (-31.6, 13, 1.2, 2.0), (-66, -26, 1.3, 2.4), (12, 60, 2.6, 4.2), (4, 57, 1.2, 2), (78, 55.6, 2, 3.4), (-60, 57.4, 2, 3.2), (-51, 11.8, 1.1, 1.6)))]
    bangkai(*f(-29.2, 22.6), .0, r + .9, 9, 2.4, 2.1, .5, .16, sd, False, '8a7a68', layar=True); bangkai(*f(-62, 17.6), .1, r - .6, 8.4, 2.3, 2.1, -.5, .1, sd + 1, True, '6a5a54'); bangkai(*f(-73.4, -18), .4, r + .2, 11, 2.7, 2.5, .42, .12, sd + 2, True, '6a5650'); bangkai(*f(-14, 57.4), .1, r - .3, 10, 2.5, 2.2, .6, .14, sd + 3, False, '7a6c5c', layar=True); bangkai(*f(28, 57), .1, r + .3, 12, 2.8, 2.6, -.42, .1, sd + 4, True, '6a5a54', s < 0); bangkai(*f(-20.4, 21), -.3, r + 2.0, 7, 2.0, 1.8, .7, .2, sd + 5, False, '7a6c5c')
    for cx, cy, rx, ry, n in ((-44, 20, 11, 6, 8), (-74, 20, 6, 5, 5), (-30, 62, 14, 5, 9), (50, 63, 16, 6, 11)): sebar(n, *f(cx, cy), rx, ry, 1.2, 8, lambda x, y, z, g: mati_(x, y, z, g), sd + int(cx + 200), 1.6); sebar(n * 2, *f(cx, cy), rx, ry, .8, 8, lambda x, y, z, g: semak(x, y, z, g, g.uniform(.3, .6), '5a6048'), sd + int(cx + 201), 1.0)
def mati_(x, y, z, g):
    h = g.uniform(2, 3.6); a = g.uniform(-.25, .25, 2); top = np.array([x + a[0] * h, y + a[1] * h, z + h]); pipa('polos', [(x, y, z - .3), (x + a[0] * h * .4, y + a[1] * h * .3, z + h * .5), top], .13, '3a3330', 6, .03)
    for i in range(6): u = g.uniform(.4, .95); b = g.uniform(0, 6.28); p = np.array([x, y, z]) + (top - [x, y, z]) * u; l = (1 - u) * h * .8 + .3; e = p + np.array([math.cos(b) * l, math.sin(b) * l, l * .6]); pipa('polos', [p, e], .045, '3a3330', 4, .012); pipa('polos', [e, e + np.array([math.cos(b + 1) * l * .4, math.sin(b + 1) * l * .4, l * .25])], .02, '3a3330', 4, .008)
[isi(s) for s in (1, -1)]; [ASAP.append((s * x, s * y, r, 0)) for x, y, r in ((-28, 27, 5), (-60, 21, 5.4), (-58, -21, 5.8), (0, 56, 5.4), (-44, 57, 5), (-12, 20, 4.4)) for s in (1, -1)]
jauh(60, (10, 32), (.020, .026, .038), sun=(-.4, -.5, .7), bentuk='gunung')
selesai(((-.42, -.46, .60), .95, (.62, .76, 1)), 1.0, [((-70, -14, 26), (-30, 14, 0)), ((-60, 2, 14), (-40, 20, 2)), ((-10, 34, 16), (20, 62, 2)), ((0, -20, 120), (0, 0, 0))], dict(langit='badai'), 2.2)
