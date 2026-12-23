"""Kapal zaman dayung dan layar.  python kapal_kayu.py <keluar> [nama,...] [--foto] [--ao N]"""
from kapalkit import *
def trirem():
    k = Kapal('trirem'); L = 8.6; k.lambung(L, 1.25, .62, .32, haluan=.3, eh=1.7, buritan=.28, lb=.12, rake=-.25, rakeb=.4, flare=.0, sheer=(.05, .7), lap=KAYU, papan=.08, geladak=GELADAK, gcol='a9814f', col='7a4b2a', bulat=2.2)
    for sg in (-1, 1): # kotak pendayung menjorok
        Y = np.linspace(-3.0, 2.9, 14); k.kisi([[(sg * (k.W(y) + d), y, z) for y in Y] for d, z in ((.0, .3), (.24, .5), (.24, .78), (.0, .8))], '8a5830', KAYU, 0); k.kisi([[(sg * (k.W(y) + .245), y, z) for y in Y] for z in (.6, .7)], 'b8372a', 0, 3)
    k.kotak((0, -.1, .92), (.95, 5.4, .06), 'a9814f', GELADAK, 4); [k.tab((sg * .42, y, .5), (sg * .42, y, .9), .025, n=5, col='7a5430', lap=KAYU) for sg in (-1, 1) for y in np.linspace(-2.6, 2.4, 9)]
    k.prisma([(3.6, -.18), (3.6, .12), (4.55, .06), (5.0, .0), (5.0, -.07), (4.5, -.14)], -.13, .13, 'b07a34', EMAS, 0, sumbu='x'); [k.kotak((0, 4.75, z), (.34, .42, .035), 'b07a34', EMAS) for z in (-.09, .0, .06)]
    k.pipa([(0, 4.1, .55), (0, 4.45, .95), (0, 4.42, 1.35), (0, 4.2, 1.55)], .1, 7, .05, '7a4b2a', KAYU, 1); [k.bola((sg * (k.W(3.75) + .01), 3.78, .42), (.03, .13, .1), 'efe8d6', 0, n=10) or k.bola((sg * (k.W(3.75) + .03), 3.8, .42), (.03, .06, .06), '1a2a4a', 0, n=8) for sg in (-1, 1)]
    for q in (-.1, 0, .1): k.pipa([(q, -4.0, .9), (q * 1.2, -4.45, 1.4), (q * 1.8, -4.3, 1.95), (q * 2.6, -3.75, 2.15)], .06, 6, .025, 'a9814f', KAYU, 0)
    k.dayung(np.linspace(-2.8, 2.7, 17), lambda y: k.W(y) + .24, .62, 1.5); k.dayung(np.linspace(-2.65, 2.55, 16), lambda y: k.W(y) + .12, .42, 1.35)
    k.tiang(0, .5, .5, 3.5, .06); k.layar((0, .55, 3.2), 2.5, 1.9, 2.7, .32, 1, col='ded2b4', motif=None); [k.tali((0, .5, 3.45), (0, y, .9)) for y in (4.1, -3.7)]; k.tangga_tali(.5, .3, .9, 2.9, n=5)
    for sg in (-1, 1): k.pipa([(sg * .45, -3.5, 1.1), (sg * .68, -3.9, .0), (sg * .7, -4.05, -.3)], .035, 5, .07, '8a5830', KAYU)
    for i, (x, y) in enumerate([(.25, 2.1), (-.25, 1.5), (.28, .1), (-.28, -.6), (.2, -1.4), (-.2, -2.1), (0, 2.5)]): k.orang((x, y, .95), 'a3352a' if i % 2 else 'c8a25a', 1.1, topi='b07a34'); k.tab((x + .1, y + .02, 1.18), (x + .13, y + .02, 1.2), .11, n=12, col='b8372a', lap=0)
    k.orang((0, -3.3, 1.05), 'e8e0cc', 1.1); k.info.update(anjungan=[0, -2.6, 1.75], bendera=[0, .5, 3.55], ujung=[0, 4.3, .7]); return k
def naga():
    k = Kapal('naga'); L = 7.4; k.lambung(L, 1.35, .46, .24, haluan=.42, eh=1.8, buritan=.42, eb=.7, lb=.06, rake=.35, rakeb=.3, flare=.1, sheer=(1.5, 1.4), lap=KAYU, papan=.16, geladak=GELADAK, gcol='8a6238', col='5b3a22', bulat=2.0)
    for z in (.12, .26, .4):
        for sg in (-1, 1): k.pipa([(sg * (k.W(y) + .015), y, z * k.H(y) / .46) for y in np.linspace(-3.3, 3.3, 16)], .012, 3, col='3a2414', lap=KAYU)
    k.pipa([(0, 3.5, .7), (0, 4.0, 1.25), (0, 4.12, 1.8), (0, 3.98, 2.2), (0, 4.1, 2.45)], .12, 8, .08, '6b4426', KAYU, 1); k.prisma([(3.98, 2.35), (4.02, 2.66), (4.3, 2.62), (4.62, 2.46), (4.6, 2.38), (4.3, 2.4), (4.55, 2.28), (4.5, 2.22), (4.2, 2.24)], -.08, .08, '6b4426', KAYU, 1, sumbu='x'); [k.bola((sg * .08, 4.25, 2.54), .035, 'e8b84a', EMAS, n=6) or k.pipa([(sg * .05, 4.08, 2.62), (sg * .12, 3.88, 2.78), (sg * .1, 3.74, 2.72)], .035, 5, .01, 'c8a25a', EMAS) for sg in (-1, 1)]; [k.kotak((0, 4.0 - .12 * abs(i - 2) + .1, 1.35 + i * .22), (.04, .22, .12), 'b5302a', 0, 0, rx=.4) for i in range(5)]
    k.pipa([(0, -3.5, .7), (0, -4.0, 1.25), (0, -4.1, 1.75), (0, -3.85, 2.1), (0, -3.62, 2.0), (0, -3.72, 1.82)], .11, 7, .035, '6b4426', KAYU, 1)
    for i, y in enumerate(np.linspace(-2.5, 2.4, 13)):
        for sg in (-1, 1): x = sg * (k.W(y) + .05); z = k.H(y) + .02; c = ['b5302a', 'e0c068', '2e4a5a'][(i + (sg > 0)) % 3]; k.tab((x, y, z), (x + sg * .04, y, z), .2, n=14, col=c, lap=KAYU); k.tab((x + sg * .03, y, z), (x + sg * .08, y, z), .06, .03, 8, '9aa0a3', LOGAM)
    k.dayung(np.linspace(-2.4, 2.3, 12), lambda y: k.W(y), .42, 1.6); k.tiang(0, .1, .2, 4.0, .07); k.layar((0, .16, 3.75), 3.1, 2.55, 2.9, .5, 1, col='d8cdb2', motif='b5302a'); [k.tali((0, .1, 3.95), (0, y, z)) for y, z in ((3.6, 1.0), (-3.6, 1.0))]; k.tangga_tali(.62, -.1, .45, 3.5, n=4)
    for y in np.linspace(-2.2, 2.1, 7): [k.orang((sg * .3, y, .22), ['6a4a30', '3a4a52', '7a3a2a'][int(R.integers(3))], 1.05, 'c89a78', '8a8f92') for sg in (-1, 1)]
    k.orang((0, -3.0, .5), '2e4a5a', 1.2, 'c89a78'); k.pipa([(.5, -3.0, .9), (.62, -3.1, -.3)], .04, 5, .09, '6b4426', KAYU); k.info.update(anjungan=[0, -2.1, 1.45], bendera=[0, .1, 4.05], ujung=[0, 4.1, 1.6]); return k
def kora():
    k = Kapal('kora'); L = 7.8; k.lambung(L, 1.15, .5, .28, haluan=.42, eh=1.7, buritan=.42, eb=.7, lb=.06, rake=.5, rakeb=.5, flare=.1, sheer=(2.0, 2.0), lap=KAYU, papan=.1, geladak=GELADAK, gcol='c08a3e', col='8b3a22', bulat=2.2)
    for sg in (-1, 1):
        k.pipa([(0, sg * 3.9, 1.1), (0, sg * 4.45, 1.9), (0, sg * 4.6, 2.6), (0, sg * 4.45, 3.1)], .13, 8, .04, '8b3a22', KAYU, 1); [k.pipa([(0, sg * (4.35 + .06 * i), 1.8 + i * .28), (0, sg * (4.78 + .04 * i), 2.0 + i * .28)], .05, 5, .015, 'e0b23c', EMAS) for i in range(4)]; k.kisi([[(x, sg * (4.5 + .02 * j), 2.6 - .5 * j / 3 + (.08 if x else 0)) for j in range(4)] for x in (-.18, 0, .18)], 'c83a2a', KAIN, 3, 'layar')
        for x in (1.35, 2.0): k.pipa([(sg * x, y, .1 + .12 * (abs(y) / 2.8) ** 2) for y in np.linspace(-2.8, 2.8, 9)], .055, 6, col='b98a52', lap=KAYU)
        for x in (1.05, 1.68): k.kotak((sg * x, 0, .3), (.22, 4.6, .03), 'b98a52', GELADAK, 0); [k.orang((sg * x, y, .3), ['c83a2a', 'e0b23c', '2f6a4a'][(i + (x > 1.3)) % 3], .92, '7a4a30', 'e0b23c' if i % 2 else 'c83a2a') for i, y in enumerate(np.linspace(-2.0, 2.0, 8))]
    [k.pipa([(-2.1, y, .12), (-1.3, y, .34), (0, y, .52), (1.3, y, .34), (2.1, y, .12)], .045, 6, col='8a6238', lap=KAYU) for y in np.linspace(-2.2, 2.2, 5)]
    k.dayung(np.linspace(-2.1, 2.0, 10), 1.9, .5, .95, pol=.025); k.kotak((0, -.1, .92), (1.35, 2.6, .05), 'c08a3e', GELADAK, 4); [k.tab((sg * .6, y, .5), (sg * .6, y, 1.75), .03, n=6, col='8a6238', lap=KAYU) for sg in (-1, 1) for y in (-1.25, 0, 1.05)]
    k.prisma([(-.9, 1.7), (0, 2.2), (.9, 1.7), (.86, 1.64), (0, 2.1), (-.86, 1.64)], 0, 0, sumbu='z') if False else None
    for sg in (-1, 1): P = np.array([[(sg * .85 * j / 5, y, 2.2 - .52 * (j / 5) ** .8) for j in range(6)] for y in np.linspace(-1.55, 1.35, 6)]); k.kisi(P, 'a8762f', KAIN, 0); k.kisi(P - [0, 0, .04], '6a4a20', KAIN, 0)
    k.tab((-.18, .5, .95), (-.18, .5, 1.3), .16, n=12, col='7a2a1c', lap=KAYU); k.tab((-.18, .5, 1.3), (-.18, .5, 1.32), .16, n=12, col='e6dcc0', lap=4); k.orang((-.18, .15, .95), 'e0b23c', 1.1, '7a4a30', 'c83a2a'); k.orang((.25, .8, .95), 'c83a2a', 1.15, '7a4a30', 'e0b23c'); k.orang((.2, -.8, .95), '2f6a4a', 1.1, '7a4a30')
    k.info.update(anjungan=[0, -.6, 1.55], bendera=[0, -1.2, 2.2], ujung=[0, 4.3, 1.4]); return k
def rig(k, masts, bow, stern, col='e2d6b8'):
    """masts: (y, tinggi, r, [(z, w, h)...])"""
    for y, h, r, Ls in masts: z = k.dek(y); k.tiang(0, y, z - .2, h, r); [k.layar((0, y + .1, a), w, hh, w * .82, hh * .24, 1, col=col) for a, w, hh in Ls]; k.tangga_tali(k.W(y) + .02, y - .15, k.H(y), h * .62, n=8); k.tab((0, y, h * .6), (0, y, h * .63), .17, n=10, col='6b4a2c', lap=KAYU); k.tab((0, y, h * .56), (0, y, h * .6), .12, .17, n=10, col='6b4a2c', lap=KAYU)
    P = [bow] + [(0, m[0], m[1] * .95) for m in masts[::-1]] + [stern]; [k.tali(a, b) for a, b in zip(P[:-1], P[1:])]; [k.tali((0, masts[i][0], masts[i][1] * .6), (0, masts[i + 1][0], k.dek(masts[i + 1][0]) + .3)) for i in range(len(masts) - 1)]
def hias_buritan(k, y, z, w, h, n=5, baris=2, col='6e4524', emas='d8a83a'):
    """dinding buritan berjendela emas"""
    for b in range(baris):
        zz = z + h * (b + .5) / baris; k.kotak((0, y - .02, zz + h / baris * .46), (w * 1.05, .1, .05), emas, EMAS); [k.kotak((x, y - .02, zz), (w / n * .58, .05, h / baris * .56), 'ffce7a', PIJAR) or k.kotak((x, y - .045, zz), (.018, .03, h / baris * .56), emas, EMAS) for x in np.linspace(-w * .4, w * .4, n)]
    k.kotak((0, y - .02, z), (w * 1.02, .1, .05), emas, EMAS); [k.tab((x, y - .08, z + h + .06), (x, y - .08, z + h + .34), .07, .05, 6, emas, EMAS) or k.bola((x, y - .08, z + h + .2), (.055, .055, .09), 'ffb84a', PIJAR, n=6) for x in (-w * .42, 0, w * .42)]
def jung():
    k = Kapal('jung'); L = 9.8; k.lambung(L, 2.7, 1.05, .7, haluan=.34, eh=1.9, buritan=.3, eb=.6, lb=.55, rake=.9, rakeb=.4, flare=.15, sheer=(.55, .75), lap=KAYU, papan=.16, geladak=GELADAK, gcol='94683a', col='6b3f22', bulat=2.4)
    for z in (.3, .62, .9): [k.pipa([(sg * (k.W(y) * (1.0) + .02), y, z * k.H(y) / 1.05) for y in np.linspace(-4.7, 4.0, 16)], .03, 4, col='3a2212', lap=KAYU) for sg in (-1, 1)]
    k.kotak((0, -3.55, 1.95), (1.95, 2.3, .7), '7a4c28', KAYU, 2); hias_buritan(k, -4.72, 1.6, 1.8, .62, 4, 1, emas='c08a3a'); [k.prisma([(-1.1 * (1 - i * .1), 2.3 + i * .0), (0, 2.72), (1.1, 2.3)], 0, 0) for i in ()]
    for sg in (-1, 1): k.kisi(np.array([[(sg * 1.2 * j / 6, y, 2.85 - .55 * (j / 6) ** .7 + .12 * (j / 6) ** 6 + .1 * ((y + 3.5) / 1.3) ** 2) for j in range(7)] for y in np.linspace(-4.85, -2.25, 7)]), '4a2c18', KAYU, 0)
    k.pipa([(0, y, 2.9 + .1 * ((y + 3.5) / 1.3) ** 2) for y in np.linspace(-4.9, -2.2, 7)], .05, 5, col='c08a3a', lap=EMAS); k.kotak((0, 1.0, 1.25), (1.2, 1.8, .4), '7a4c28', KAYU, 2); k.kotak((0, 1.0, 1.48), (1.35, 1.95, .06), '94683a', GELADAK, 4)
    for y, h, w, s in ((2.9, 3.0, 1.9, 2.0), (.2, 4.2, 2.5, 2.15), (-2.0, 3.1, 1.8, 2.3)): z = k.dek(y); k.tiang(0, y, z - .2, z + h + .5, .1); k.jung_layar(y, z + s - 1.35, w, h * .78, 'b98a52', bil=6); [k.tali((0, y, z + h + .4), (sg * k.W(y), y + d, k.H(y))) for sg in (-1, 1) for d in (-.6, .5)]
    k.pipa([(0, 4.3, 1.5), (0, 5.8, 2.25)], .07, 6, .04, '6b4a2c', KAYU); [k.pipa([(sg * .95, -4.0, 1.4), (sg * 1.35, -4.4, .0), (sg * 1.38, -4.6, -.6)], .07, 6, .16, '5a3a20', KAYU) for sg in (-1, 1)]
    for y in np.linspace(-1.9, 3.2, 6):
        for sg in (-1, 1): x = sg * (k.W(y) - .08); z = k.H(y); k.tab((x, y, z - .05), (x, y, z + .14), .03, n=5, col='4a3018', lap=KAYU); k.tab((x - sg * .25, y, z + .17), (x + sg * .34, y, z + .22), .07, .05, 9, 'b07a34', EMAS); k.info['sisi'].append([round(x + sg * .34, 3), round(float(y), 3), round(z + .22, 3)])
    for i, (x, y) in enumerate([(.7, 2.2), (-.7, 1.6), (.75, -.6), (-.7, -1.0), (.5, 3.2), (-.4, 3.4), (0, 1.1)]): k.orang((x, y, k.dek(y) + (.42 if i == 6 else 0)), ['a3352a', '3a5a4a', 'c8a25a'][i % 3], 1.15, '8a5a3a', 'c8a25a')
    [k.bola((sg * (k.W(3.7) + .0), 3.75, .95), (.05, .2, .17), 'efe8d6', 0, n=10) or k.bola((sg * (k.W(3.7) + .04), 3.8, .95), (.05, .09, .09), '14120f', 0, n=8) for sg in (-1, 1)]; k.info.update(anjungan=[0, -2.0, 2.75], bendera=[0, .2, 5.95], ujung=[0, 4.9, 1.5]); return k
def kura():
    k = Kapal('kura'); L = 7.; k.lambung(L, 2.45, .72, .4, haluan=.22, eh=2.6, buritan=.2, eb=.7, lb=.62, rake=.3, rakeb=.2, flare=0, sheer=(.12, .15), lap=KAYU, papan=.0, geladak=GELADAK, gcol='7a5430', col='5a3a22', bulat=3.2)
    na = 11; Y = np.linspace(-3.3, 3.3, 14); akh = lambda y: 1 - .45 * abs(y / 3.4) ** 5; P = np.array([[(1.42 * math.cos(a) * akh(y), y, .72 + (.22 if 0 < i < na - 1 else 0) + 1.0 * math.sin(a) ** .85 * akh(y)) for i, a in enumerate(np.linspace(0, pi, na))] for y in Y]); k.kisi(P, '3f4a45', PELAT, 2); [k.add(P[e], [tuple(range(na))], '4a3420', KAYU, 0) for e in (0, -1)]
    for i in range(1, 13):
        for j in range(1, na - 1):
            if (i + j) % 2 == 0: n = np.array([math.cos(pi * j / (na - 1)), 0, math.sin(pi * j / (na - 1))]); k.tab(P[i, j], P[i, j] + n * .3, .05, .004, 5, 'a8aeb0', LOGAM)
    [k.pipa([P[i, j] * 1.0 + [0, 0, .01] for j in range(na)], .02, 4, col='20282a', lap=LOGAM) for i in range(0, 14, 2)]; k.kotak((0, 0, 1.96), (.34, 5.9, .06), '6a4a2a', KAYU)
    for y in np.linspace(-2.6, 2.6, 7): [k.kotak((sg * 1.38, y, .84), (.12, .26, .2), '0c0b0a', 0) or k.tab((sg * 1.3, y, .84), (sg * 1.78, y, .87), .06, .05, 9, '3a3632', LOGAM) or k.info['sisi'].append([sg * 1.78, round(float(y), 3), .87]) for sg in (-1, 1)]
    # kepala naga
    k.pipa([(0, 3.2, .8), (0, 3.7, 1.2), (0, 3.95, 1.75), (0, 4.2, 2.0)], .26, 9, .19, '2f6a4a', ORG, 1); k.prisma([(4.0, 1.9), (4.0, 2.28), (4.35, 2.34), (4.85, 2.2), (4.95, 2.08), (4.4, 2.04)], -.2, .2, '2f6a4a', ORG, 1, sumbu='x'); k.prisma([(4.1, 1.78), (4.1, 1.92), (4.75, 1.88), (4.7, 1.8)], -.16, .16, 'b5302a', ORG, 0, sumbu='x'); [k.bola((sg * .19, 4.4, 2.3), .07, 'ffd23a', PIJAR, n=8) or k.pipa([(sg * .12, 4.1, 2.3), (sg * .24, 3.85, 2.6), (sg * .2, 3.6, 2.72)], .05, 6, .012, 'd8a83a', EMAS) or [k.tab((sg * .13, y, 2.05), (sg * .13, y + .02, 1.93), .025, .003, 4, 'f2ecd8', 0) for y in (4.45, 4.6, 4.75)] for sg in (-1, 1)]; [k.kotak((0, 3.45 + i * .16, 1.55 + i * .2), (.05, .2, .2), 'c0a25a', EMAS, rx=.7) for i in range(4)]
    k.pipa([(0, -3.3, .9), (0, -3.9, 1.1), (0, -4.3, 1.55), (0, -4.2, 1.9)], .16, 7, .03, '2f6a4a', ORG, 1); k.dayung(np.linspace(-2.3, 2.3, 9), 1.28, .5, 1.4, pol=.04); [k.tiang(0, y, 1.7, h, .06) or k.jung_layar(y, 2.35, 1.7, h - 2.75, 'c0a25a', bil=5) for y, h in ((1.2, 5.0), (-1.5, 4.5))]
    k.info.update(anjungan=[0, -1.9, 2.35], bendera=[0, 1.2, 5.05], ujung=[0, 4.4, 2.0], api=[0, 4.95, 2.0]); return k
def galiung():
    k = Kapal('galiung'); L = 8.6; k.lambung(L, 2.45, 1.0, .75, haluan=.36, eh=2.0, buritan=.3, eb=.6, lb=.55, rake=.7, flare=.12, sheer=(.35, .3), tumble=.12, lap=KAYU, papan=.18, geladak=GELADAK, gcol='9c7440', col='6e4524', bulat=2.4)
    for z, c in ((.42, '2f241a'), (.95, 'c0322a')): [k.pipa([(sg * (k.W(y) * (1 - .12 * z) + .03), y, z * k.H(y)) for y in np.linspace(-4.2, 3.4, 14)], .035, 4, col=c, lap=KAYU) for sg in (-1, 1)]
    for (y0, y1, z0, z1, w) in ((-4.3, -1.5, 1.05, 1.75, 1.0), (-4.45, -2.6, 1.7, 2.4, .92), (-4.55, -3.5, 2.35, 2.85, .82)): ym = (y0 + y1) / 2; b = k.W(ym) * 2 * w; k.prisma([(-b * .42, y0), (b * .42, y0), (b / 2, y1), (-b / 2, y1)], z0, z1, '7a4e2a', KAYU, 1, .97); k.prisma([(-b * .41, y0 + .03), (b * .41, y0 + .03), (b * .49, y1 - .03), (-b * .49, y1 - .03)], z1 - .02, z1 + .03, '9c7440', GELADAK, 4, .97); [k.pipa([(sg * b * .42, y0, z1 + .16), (sg * b * .49, y1, z1 + .16)], .03, 5, col='c0322a', lap=KAYU) or [k.tab((sg * b * (.42 + .07 * t), y0 + (y1 - y0) * t, z1), (sg * b * (.42 + .07 * t), y0 + (y1 - y0) * t, z1 + .16), .02, n=4, col='d8a83a', lap=EMAS) for t in np.linspace(0, 1, 6)] for sg in (-1, 1)]
    k.prisma([(-.95, 2.2), (.95, 2.2), (.5, 3.7), (-.5, 3.7)], 1.15, 1.75, '7a4e2a', KAYU, 1, .97); hias_buritan(k, -4.55, 1.15, 1.55, 1.55, 5, 3); k.pipa([(0, 3.9, 1.35), (0, 5.8, 2.35)], .09, 7, .05, '6b4a2c', KAYU); k.prisma([(3.6, 1.0), (4.9, 1.35), (4.9, 1.5), (3.6, 1.4)], -.22, .22, '7a4e2a', KAYU, 1, sumbu='x'); k.bola((0, 4.95, 1.5), (.1, .16, .16), 'd8a83a', EMAS, n=8)
    k.meriam_sisi(np.linspace(-2.8, 2.6, 7), .56, masuk=.06); k.meriam_sisi(np.linspace(-1.2, 1.8, 4), 1.0, .04, masuk=.12, pintu=None, lub=.14)
    rig(k, [(-2.9, 4.9, .07, [(4.6, 1.5, 1.4)]), (-.4, 6.6, .1, [(3.9, 2.9, 2.1), (6.1, 2.2, 1.9)]), (2.4, 5.8, .09, [(3.5, 2.5, 1.6), (5.4, 1.9, 1.6)])], (0, 5.8, 2.3), (0, -4.5, 3.1)); k.layar((0, 5.1, 2.0), 1.3, .8, 1.3, .2, 1, col='e2d6b8'); k.pipa([(0, -4.6, 0.9), (0, -4.62, -.6)], .1, 5, col='5a3a22', lap=KAYU)
    k.kisi([[(x * (1 - .0) , -.4 + .1 + .02 + .0, z) for x in (-.09, .09)] for z in (3.5, 2.2)], 'b5302a', KAIN, 0, 'layar') if False else None
    for i, (x, y) in enumerate([(.6, .6), (-.6, 1.2), (.5, -.9), (-.55, -.6)]): k.orang((x, y, k.dek(y)), ['c8a25a', 'a3352a', 'e8e0cc'][i % 3], 1.1, 'c89a78')
    k.orang((0, -3.0, 2.43), '1f3f7a', 1.15, 'c89a78', '1a1a1a'); k.info.update(anjungan=[0, -2.9, 3.1], bendera=[0, -.4, 6.7], ujung=[0, 4.95, 1.4]); return k
def bajak():
    k = Kapal('bajak'); L = 6.6; k.lambung(L, 1.75, .72, .5, haluan=.4, eh=1.9, buritan=.3, eb=.6, lb=.5, rake=.6, flare=.14, sheer=(.3, .3), lap=KAYU, papan=.2, geladak=GELADAK, gcol='7a5835', col='3a2a20', bulat=2.3)
    [k.pipa([(sg * (k.W(y) + .02), y, z * k.H(y)) for y in np.linspace(-3.2, 2.7, 12)], .025, 4, col=c, lap=KAYU) for z, c in ((.95, 'a3322a'), (.5, '1a1310')) for sg in (-1, 1)]; k.prisma([(-.62, -3.2), (.62, -3.2), (.8, -1.7), (-.8, -1.7)], .7, 1.22, '4a3424', KAYU, 1, .97); k.prisma([(-.6, -3.17), (.6, -3.17), (.77, -1.72), (-.77, -1.72)], 1.2, 1.24, '7a5835', GELADAK, 4, .97); hias_buritan(k, -3.22, .78, 1.05, .44, 4, 1); [k.pipa([(sg * .6, -3.17, 1.42), (sg * .77, -1.72, 1.42)], .025, 5, col='a3322a', lap=KAYU) or [k.tab((sg * (.6 + .17 * t), -3.17 + 1.45 * t, 1.2), (sg * (.6 + .17 * t), -3.17 + 1.45 * t, 1.42), .02, n=4, col='7a5835', lap=KAYU) for t in np.linspace(0, 1, 5)] for sg in (-1, 1)]
    k.meriam_sisi(np.linspace(-1.3, 1.6, 4), .5, .05, masuk=.03); k.tiang(0, .55, .4, 5.6, .09, puncak=-.12); k.tangga_tali(.88, .4, .85, 3.9, n=9); k.tab((0, .5, 3.9), (0, .5, 3.95), .2, n=10, col='4a3424', lap=KAYU); k.tab((0, .5, 3.95), (0, .5, 4.15), .19, .2, 10, '4a3424', KAYU, tutup=False)
    c = '26262a'; P = np.array([[np.array([.16 * math.sin(pi * j / 7) * math.sin(pi * (.15 + .7 * i / 7)) + .06, 0, 0]) + (np.array([0, .42, 1.45]) * (1 - i / 7) + np.array([0, .44, 3.7]) * (i / 7)) * (1 - j / 7) + (np.array([0, -3.4, 1.6]) * (1 - i / 7) + np.array([0, -2.0, 4.9]) * (i / 7)) * (j / 7) for j in range(8)] for i in range(8)]); k.kisi(P, c, KAIN, 3, 'layar'); k.pipa([(0, .42, 1.42), (0, -3.6, 1.56)], .05, 6, col='5a3e26', lap=KAYU); k.pipa([(0, .5, 3.72), (0, -2.1, 5.0)], .04, 6, col='5a3e26', lap=KAYU)
    k.layar((0, .62, 5.1), 1.9, 1.3, 1.5, .3, 1, col=c); k.pipa([(0, 2.7, .95), (0, 4.6, 1.5)], .07, 6, .04, '5a3e26', KAYU); k.segitiga((0, 1.0, 1.4), (0, .7, 4.3), (0, 4.3, 1.45), .3, c); k.tali((0, .5, 5.4), (0, 4.55, 1.5)); k.tali((0, .5, 5.4), (0, -3.6, 1.6)); k.segitiga((0, 3.0, 1.3), (0, .8, 5.0), (0, 4.55, 1.55), .22, c) if False else None
    for i, (x, y) in enumerate([(.45, 1.5), (-.45, .9), (.5, -.4), (-.5, -.9), (.1, 2.2)]): k.orang((x, y, k.dek(y)), ['a3352a', 'e8e0cc', '3a4a52'][i % 3], 1.15, 'c89a78', ['1a1a1a', 'a3352a'][i % 2])
    k.orang((0, -2.3, 1.24), '4a1a1a', 1.25, 'c89a78', '141414'); [k.bola((sg * .5, -3.0, 1.5), .07, 'ffb84a', PIJAR, n=6) for sg in (-1, 1)]; k.info.update(anjungan=[0, -1.9, 2.0], bendera=[0, .42, 5.7], ujung=[0, 3.3, 1.0]); return k
def tigadek():
    k = Kapal('tigadek'); L = 9.7; k.lambung(L, 2.5, 1.55, .85, haluan=.28, eh=2.3, buritan=.25, eb=.6, lb=.6, rake=.4, flare=.08, sheer=(.12, .2), tumble=.1, lap=KAYU, papan=.2, geladak=GELADAK, gcol='9c7440', col='2a2624', bulat=2.8, n=34)
    for z in (.42, .85, 1.27): # pita kuning tua sepanjang geladak meriam
        for sg in (-1, 1): Y = np.linspace(-4.7, 4.2, 26); k.kisi([[(sg * (k.W(y) * (1 - .1 * max(0, zz / 1.55)) * (.985 if y < 2 else .985 - .03 * (y - 2)) + .035), y, zz * k.H(y) / 1.55) for y in Y] for zz in (z - .1, z + .1)], 'd0a040', KAYU, 2)
        k.meriam_sisi(np.linspace(-3.9, 3.3, 12), z, .04, .26, '2a2624', masuk=.1 * z / 1.55 * 1.2 - .02, lub=.15)
    k.prisma([(-.85, -4.75), (.85, -4.75), (1.08, -2.2), (-1.08, -2.2)], 1.5, 2.1, '2a2624', KAYU, 1, .95); k.prisma([(-.82, -4.72), (.82, -4.72), (1.03, -2.23), (-1.03, -2.23)], 2.08, 2.12, '9c7440', GELADAK, 4, .95); k.kotak((0, -4.0, 2.3), (1.4, 1.3, .36), '2a2624', KAYU, 1); hias_buritan(k, -4.82, .7, 1.75, 1.5, 7, 3)
    k.prisma([(4.3, 1.1), (5.4, 1.75), (5.45, 1.95), (4.3, 1.7)], -.2, .2, '2a2624', KAYU, 1, sumbu='x'); k.bola((0, 5.45, 1.75), (.13, .16, .26), 'd8a83a', EMAS, n=8); k.pipa([(0, 4.4, 1.8), (0, 6.9, 2.9)], .1, 7, .05, 'c89a4a', KAYU)
    rig(k, [(-3.1, 6.6, .08, [(3.9, 1.9, 1.2), (5.4, 1.6, 1.3), (6.4, 1.2, .85)]), (-.3, 8.4, .12, [(4.3, 3.2, 1.9), (6.4, 2.7, 1.95), (7.9, 2.0, 1.35)]), (2.9, 7.6, .11, [(4.0, 2.9, 1.7), (5.9, 2.4, 1.75), (7.2, 1.8, 1.2)])], (0, 6.85, 2.85), (0, -4.7, 2.6), 'e6dfca'); [k.segitiga((0, 3.4 + i * .55, 2.3 + i * .15), (0, 3.0 + i * .25, 5.6 - i * .5), (0, 5.8 + i * .5, 2.55 + i * .2), .2, 'e6dfca') for i in (0, 1)]
    for i, (x, y) in enumerate([(.6, 1.2), (-.6, .6), (.5, -1.2), (-.6, -1.5), (.4, 2.2), (-.4, 3.4)]): k.orang((x, y, k.dek(y)), ['1f3f7a', 'e8e0cc', 'a3352a'][i % 3], 1., 'c89a78', '1a1a1a')
    k.orang((.2, -3.0, 2.12), '1f3f7a', 1.05, 'c89a78', '1a1a1a'); [k.sekoci(0, y, 1.62, 1.1, '8a6238') for y in (.9,)]; k.info.update(anjungan=[0, -2.5, 2.75], bendera=[0, -.3, 8.5], ujung=[0, 5.3, 1.8]); return k
SEMUA = [trirem, naga, kora, jung, kura, galiung, bajak, tigadek]
def utama(S):
    out = sys.argv[1]; pil = sys.argv[2].split(',') if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else None; ao = int(sys.argv[sys.argv.index('--ao') + 1]) if '--ao' in sys.argv else 1024; os.makedirs(out, exist_ok=True)
    for f in S:
        if pil and f.__name__ not in pil: continue
        f().simpan(out, ao, pratinjau=f'{out}/{f.__name__}.png' if '--foto' in sys.argv else None)
if __name__ == '__main__': utama(SEMUA)
