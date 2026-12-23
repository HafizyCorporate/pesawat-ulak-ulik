"""Suara perang. Semua dibuat dari nol: ledakan laras berlapis (retakan, badan, bas, mekanik) + gema kota lewat konvolusi.
python suara.py <folder_kerja> <folder_keluar>   -> efek.mp3 + efek.json (letak tiap suara), putaran *.mp3
Suara radio dibaca espeak-ng (bahasa Indonesia) lalu dilewatkan filter radio lapangan."""
import sys, os, json, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.io import wavfile
W, OUT = sys.argv[1:3]; os.makedirs(W, exist_ok=True); os.makedirs(OUT, exist_ok=True); SR = 44100; g = np.random.default_rng(4)
T = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, min(hi, SR * .49)], 'band', fs=SR, output='sos'), x)
    return sosfilt(butter(o, lo or hi, 'high' if lo else 'low', fs=SR, output='sos'), x)
ns = lambda d: g.standard_normal(int(d * SR))
def merah(d): x = np.cumsum(ns(d)); x = bp(x, 18); return x / np.abs(x).max()
env = lambda t, a, d: np.minimum(t / max(a, 1e-5), 1) * np.exp(-np.maximum(t - a, 0) / d)
def camp(*xs):
    n = max(int(o * SR) + len(x) for o, x in xs); y = np.zeros(n)
    for o, x in xs: i = int(o * SR); y[i:i + len(x)] += x
    return y
sat = lambda x, k: np.tanh(x * k) / np.tanh(k)
def norm(x, p=.95): return x / max(np.abs(x).max(), 1e-9) * p
def ir(d=1.5, dekat=.03, jauh=.3, n=26, redup=3800, seed=1):
    """gema jalanan kota: pantulan tembok lalu ekor yang makin gelap"""
    q = np.random.default_rng(seed); t = T(d); y = np.zeros(len(t)); s = np.sort(q.uniform(dekat, jauh, n))
    for k in s: i = int(k * SR); m = 90; y[i:i + m] += q.choice([-1, 1]) * np.hanning(m) * (dekat / k) ** .8 * q.uniform(.4, 1)
    ek = q.standard_normal(len(t)); a = bp(ek, 250, redup) * np.exp(-t / (d * .16)); b = bp(ek, 60, 700) * np.exp(-t / (d * .27)); y += (a * .05 + b * .10) * np.minimum(t / .06, 1); return y / np.sqrt((y ** 2).sum())
KOTA, LEBAR, RUANG = ir(), ir(2.8, .09, .7, 30, 2200, 2), ir(.5, .008, .07, 30, 6000, 3)
def gema(x, I=KOTA, basah=.35): return camp((0, x), (0, fftconvolve(x, I) * basah))
def friedlander(d, lebar, k=1.): t = T(d); return (1 - t / lebar) * np.exp(-k * t / lebar)
def tembak(retak=1., badan=(180, 1500), bt=.045, bas=70, bd=.09, bg=1., mek=.25, keras=3., basah=.4, I=KOTA, geser=1.):
    """satu letusan senjata"""
    v = lambda a=.06: 1 + g.uniform(-a, a); d = .5; t = T(d); r = camp((0, friedlander(.03, .0011 * v()) * 1.2), (.0004, bp(ns(.05), 2200, 12000) * env(T(.05), .0002, .006)))
    b = bp(ns(d), badan[0] * geser * v(), badan[1] * geser * v()) * env(t, .0008, bt * v()) * 1.6; f = bas * (1 + 2.4 * np.exp(-t / .014)) * v(.04); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, .0015, bd); des = bp(ns(d), 3000, 9000) * env(t, .002, bt * 1.4) * .22; m = camp((.028 * v(), bp(ns(.03), 1800, 5200) * env(T(.03), .0005, .004)), (.052 * v(), bp(ns(.03), 1200, 3600) * env(T(.03), .0005, .006) * .7))
    x = camp((0, r * retak * 1.1), (0, b), (0, s * bg * 1.3), (0, des * retak), (0, m * mek)); x = sat(x, keras); x = x + bp(np.concatenate([x[:int(.12 * SR)] * np.linspace(1, 0, int(.12 * SR)), np.zeros(len(x) - int(.12 * SR))]), 2600) * 2.6 * retak; return norm(gema(x, I, basah))
def ledak(d=2.2, bas=42, berat=1., api=1., puing=.5, I=LEBAR, basah=.55, keras=3.2):
    t = T(d); f = bas * (1 + 2.2 * np.exp(-t / .05)) * (1 - .25 * np.minimum(t / d, 1)); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, .004, .30 * berat); a = bp(merah(d), 25, 260) * env(t, .003, .42 * berat) * 3.4; b = bp(ns(d), 200, 2400) * env(t, .002, .14 * berat) * 1.5; c = bp(ns(d), 1500, 9000) * env(t, .001, .035) * .9; m = np.interp(t, np.linspace(0, d, 60), g.uniform(.3, 1, 60)); r = bp(ns(d), 90, 900) * m * env(t, .08, .55 * berat) * .5 * api
    x = camp((0, friedlander(.05, .003) * 1.6), (0, s * 1.6), (0, a), (0, b), (0, c), (0, r))
    for _ in range(int(34 * puing)): o = g.uniform(.12, d * .85); k = g.uniform(.01, .05); x[int(o * SR):int(o * SR) + int(k * SR)] += (bp(ns(k), g.uniform(500, 1800), g.uniform(2500, 7000)) * env(T(k), .0005, k * .25) * g.uniform(.05, .22))[:len(x[int(o * SR):int(o * SR) + int(k * SR)])]
    return norm(gema(sat(x, keras), I, basah))
def jauhkan(x, hi=520, basah=1.6): return norm(gema(bp(x, None, hi), LEBAR, basah))
def desing(d, f0, f1, q=.5, puncak=.4, a=1.):
    t = T(d); x = ns(d); f = np.interp(t, [0, puncak * d, d], [f0 * .8, f0, f1]); y = np.zeros(len(t)); z1 = z2 = 0.
    k = 2 * np.sin(np.pi * f / SR); lo = bd = 0.   # filter state-variable yang frekuensinya bergerak
    for i in range(len(t)): lo += k[i] * bd; hi = x[i] - lo - q * bd; bd += k[i] * hi; y[i] = bd
    e = np.exp(-((t - puncak * d) / (d * .19)) ** 2); return norm(y * e) * a
def nada(fs, d, a=.004, r=.1, w=(1, .3, .12)): t = T(d); return sum(k * np.sin(2 * np.pi * f * (i + 1) * t) for f in fs for i, k in enumerate(w)) * env(t, a, r)
def logam(f, d=.35, r=.07): t = T(d); return sum(np.sin(2 * np.pi * f * k * t + g.uniform(0, 6)) * env(t, .0004, r * q) * w for k, q, w in ((1, 1, 1), (1.51, .7, .7), (2.33, .5, .6), (3.17, .35, .4), (4.61, .2, .3)))
def sapu(f0, f1, d, bentuk=np.sin, e=1.): t = T(d); return bentuk(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** ((t / d) ** e)) / SR)
gerg = lambda p: 2 * ((p / (2 * np.pi)) % 1) - 1
F = {}
for i in range(4): F[f'senapan{i}'] = tembak(1, (260, 2600), .034, 105, .055, .8, .3, 3.4, .36)
for i in range(4): F[f'gatling{i}'] = tembak(1.1, (320, 3200), .026, 120, .04, .9, .1, 4.2, .24, RUANG)
for i in range(3): F[f'meriam{i}'] = tembak(1.2, (120, 1500), .075, 58, .15, 1.7, .35, 3.8, .5)
for i in range(3): F[f'sebar{i}'] = camp((0, tembak(1.3, (150, 2400), .08, 66, .13, 1.5, 0, 4.5, .45)), (.21, bp(ns(.05), 900, 4200) * env(T(.05), .001, .01) * .25), (.29, bp(ns(.05), 700, 3200) * env(T(.05), .001, .012) * .3))
for i in range(3): F[f'gunship{i}'] = tembak(1.4, (80, 1100), .13, 40, .28, 2.2, .3, 4., .7, LEBAR)
for i in range(2): F[f'tank{i}'] = tembak(1.2, (90, 1200), .10, 46, .22, 1.9, .2, 3.6, .6, LEBAR)
for i in range(2): F[f'menara{i}'] = camp((0, tembak(1.1, (140, 1800), .05, 74, .1, 1.3, .2, 3.6, .4)), (.075, tembak(1.1, (140, 1800), .05, 70, .1, 1.3, .2, 3.6, .4) * .9))
def enerji(f0, f1, d, bas, kotor=.4): x = sapu(f0, f1, d, lambda p: gerg(p) * .6 + np.sin(p * .5) * .6, .45) * env(T(d), .001, d * .3); return norm(gema(sat(camp((0, x), (0, bp(ns(d), 1500, 9000) * env(T(d), .0005, .02) * kotor), (0, np.sin(2 * np.pi * np.cumsum(bas * (1 + 3 * np.exp(-T(.25) / .02))) / SR) * env(T(.25), .001, .06) * 1.1)), 2.4), KOTA, .3))
for i in range(3): F[f'laser{i}'] = enerji(3200 + 300 * i, 260, .22, 90)
for i in range(2): F[f'plasma{i}'] = enerji(900 + 90 * i, 110, .42, 55, .7)
t = T(1.6); F['rel'] = norm(gema(sat(camp((0, tembak(1.6, (300, 5200), .06, 48, .26, 2, 0, 4, .3)), (.0, sapu(5200, 180, .9, gerg, .3) * env(T(.9), .001, .18) * .45), (0, bp(ns(1.2), 2500, 11000) * env(T(1.2), .001, .22) * .3)), 2.2), LEBAR, .6))
x = np.zeros(int(.5 * SR))
for _ in range(60): o = int(g.uniform(0, .38) * SR); k = int(g.uniform(.002, .012) * SR); x[o:o + k] += bp(ns(k / SR + .001)[:k], 1200, 12000) * np.hanning(k) * g.uniform(.3, 1)
F['tesla0'] = norm(gema(sat(camp((0, x), (0, gerg(2 * np.pi * 118 * T(.4)) * env(T(.4), .001, .12) * .5), (0, friedlander(.02, .001) * 2)), 3), KOTA, .4)); F['tesla1'] = norm(np.interp(np.arange(0, len(F['tesla0']), 1.13), np.arange(len(F['tesla0'])), F['tesla0']))
F['granat'] = norm(gema(sat(camp((0, np.sin(2 * np.pi * np.cumsum(120 * (1 + 2 * np.exp(-T(.2) / .012))) / SR) * env(T(.2), .001, .045) * 1.5), (0, bp(ns(.2), 200, 1200) * env(T(.2), .001, .04))), 2.5), KOTA, .4))
def luncur(d, k=1.): t = T(d); a = bp(ns(d), 300 * k, 5200 * k) * env(t, .012, d * .36); b = bp(merah(d), 60, 420) * env(t, .01, d * .4) * 3; m = np.interp(t, np.linspace(0, d, 160), g.uniform(.55, 1, 160)); return norm(gema(sat(camp((0, (a + b) * m), (0, tembak(.8, (160, 1600), .05, 70, .1, 1.2, 0, 3, .2)[:int(.4 * SR)] * 1.1)), 2.4), LEBAR, .4))
for i in range(2): F[f'rudal{i}'] = luncur(1.35 + .1 * i); F[f'roket{i}'] = luncur(.75, 1.35)
for i in range(3): F[f'ledak{i}'] = ledak(1.5, 58, .7, .7, .5, KOTA, .5)
for i in range(3): F[f'ledakbesar{i}'] = ledak(2.6, 38, 1.35, 1.2, 1.1)
for i in range(4): F[f'jauh{i}'] = jauhkan(ledak(1.6, g.uniform(36, 56), g.uniform(.7, 1.3), .5, 0), g.uniform(260, 620))
F['runtuh'] = norm(camp((0, ledak(3.2, 34, 1.7, 1.4, 2.4)), (.35, ledak(2.4, 46, 1.1, 1, 2) * .7), (.9, bp(merah(2.6), 40, 700) * env(T(2.6), .3, .8) * 1.6)))
for i, f in enumerate((1150, 1480, 890)): F[f'kenabadan{i}'] = norm(sat(camp((0, logam(f, .3, .05)), (0, bp(ns(.08), 900, 6000) * env(T(.08), .0004, .01) * 1.6), (0, np.sin(2 * np.pi * 150 * T(.08)) * env(T(.08), .0006, .02) * 1.2)), 2.4))
for i in range(3): F[f'desing{i}'] = norm(gema(sapu(g.uniform(3800, 5200), g.uniform(900, 1500), .34, np.sin, .7) * env(T(.34), .002, .1) + bp(ns(.34), 2500, 8000) * env(T(.34), .001, .03) * .5, KOTA, .5))
F['kena'] = norm(camp((0, bp(ns(.05), 2600, 7000) * env(T(.05), .0003, .007)), (0, nada([1900], .06, .0005, .012) * .7), (0, np.sin(2 * np.pi * 240 * T(.05)) * env(T(.05), .0005, .012) * .6)))
F['kritis'] = norm(camp((0, F['kena']), (.0, logam(2100, .3, .07) * .45), (.045, F['kena'] * .8)))
F['bunuh'] = norm(sat(camp((0, np.sin(2 * np.pi * np.cumsum(95 * (1 + 1.6 * np.exp(-T(.5) / .02))) / SR) * env(T(.5), .001, .13) * 1.5), (0, logam(620, .7, .2) * .4), (.03, logam(930, .7, .22) * .35), (0, bp(ns(.12), 1500, 7000) * env(T(.12), .0005, .02))), 2))
F['lewat0'] = norm(gema(desing(1.5, 1900, 420, .9) + bp(merah(1.5), 60, 500) * np.exp(-((T(1.5) - .65) / .24) ** 2) * 1.6, KOTA, .4)); F['lewat1'] = norm(gema(desing(.42, 3800, 1100, .5), KOTA, .3))
# kemampuan
F['perisai'] = norm(gema(camp((0, sapu(180, 720, .5, np.sin, .5) * env(T(.5), .02, .2)), (.05, sum(np.sin(2 * np.pi * f * T(.9)) * env(T(.9), .03, .25) for f in (440, 661, 882, 1320)) * .35), (0, bp(ns(.6), 1500, 6000) * env(T(.6), .1, .15) * .4)), KOTA, .4))
F['sembuh'] = norm(gema(camp(*[(i * .07, nada([f], .7, .01, .2)) for i, f in enumerate((392, 494, 587, 784))]), KOTA, .5)); F['halimun'] = norm(gema(desing(.9, 2600, 300, .4, .25) + sapu(900, 90, .9, np.sin, .6) * env(T(.9), .02, .3) * .5, LEBAR, .6))
F['kilat'] = norm(sat(camp((0, luncur(.8, .9)), (.02, np.sin(2 * np.pi * np.cumsum(60 * (1 + 3 * np.exp(-T(.6) / .03))) / SR) * env(T(.6), .002, .16) * 1.5)), 2)); F['emp'] = norm(gema(sat(camp((0, sapu(1800, 45, .9, gerg, .4) * env(T(.9), .002, .25)), (0, np.sin(2 * np.pi * np.cumsum(38 * (1 + 4 * np.exp(-T(1.2) / .05))) / SR) * env(T(1.2), .002, .35) * 1.6), (0, F['tesla0'] * .5)), 2.4), LEBAR, .7))
F['asap'] = norm(camp((0, F['granat'] * .8), (.05, bp(ns(1.3), 1200, 7000) * env(T(1.3), .03, .32) * .6))); F['siul'] = norm(sapu(2600, 620, 1.1, np.sin, 1.3) * np.interp(T(1.1), [0, .15, 1, 1.1], [0, .5, 1, 0]) + desing(1.1, 1800, 700, .6, .8) * .4); F['ranjau'] = norm(camp((0, logam(700, .3, .04)), (.09, nada([1650], .09, .001, .03) * .6), (.2, nada([1650], .09, .001, .03) * .6)))
F['suar'] = norm(camp(*[(i * .07, bp(ns(.5), 700, 5200) * env(T(.5), .004, .09) + np.concatenate([F['granat'][:int(.2 * SR)] * .6, np.zeros(int(.5 * SR) - int(.2 * SR))])) for i in range(4)])); F['tandai'] = norm(gema(camp((0, nada([1320], .5, .002, .12)), (.12, nada([1760], .6, .002, .16))), LEBAR, .6))
# antarmuka
F['klik'] = norm(camp((0, nada([1250], .05, .0008, .009)), (0, bp(ns(.03), 2500, 8000) * env(T(.03), .0004, .004) * .4))) * .7; F['geser'] = norm(nada([720], .06, .001, .012)) * .5; F['pilih'] = norm(gema(camp((0, nada([523, 784], .5, .003, .13)), (.06, nada([1047], .5, .003, .15) * .7), (0, np.sin(2 * np.pi * 65 * T(.4)) * env(T(.4), .003, .1))), RUANG, .5)); F['beli'] = norm(gema(camp(*[(i * .06, nada([f], .5, .002, .14)) for i, f in enumerate((659, 880, 1319))]), RUANG, .5)); F['gagal'] = norm(camp((0, nada([196], .16, .002, .05)), (.1, nada([165], .2, .002, .06))))
F['naik'] = norm(gema(camp(*[(i * .08, nada([f, f * 1.5], .9, .005, .24)) for i, f in enumerate((294, 392, 587))]), LEBAR, .6)); F['siap'] = norm(camp((0, nada([1568], .12, .001, .03)), (.07, nada([2093], .2, .001, .05)))) * .7; F['kunci'] = norm(nada([2350], .045, .001, .02)) * .7; F['kuncijadi'] = norm(np.sign(np.sin(2 * np.pi * 1480 * T(.22))) * np.interp(T(.22), [0, .004, .2, .22], [0, 1, 1, 0])) * .5; F['bahaya'] = norm(np.concatenate([np.sign(np.sin(2 * np.pi * f * T(.07))) * np.interp(T(.07), [0, .003, .06, .07], [0, 1, 1, 0]) for f in (1180, 880)])) * .55
F['klakson'] = norm(gema(sat(sum(gerg(2 * np.pi * f * T(1.6)) for f in (110, 110.8, 165)) * np.interp(T(1.6), [0, .08, 1.3, 1.6], [0, 1, 1, 0]), 1.2), LEBAR, .8))
# suara radio
KATA = dict(mulai='Semua unit, serang!', markas='Pertahankan markas!', jatuh1='Musuh jatuh!', jatuh2='Dua musuh jatuh!', jatuh3='Tiga musuh jatuh! Luar biasa!', jatuh4='Tak terhentikan!', rontok='Kamu tertembak. Bersiap kembali.', teman='Rekan kita jatuh!', menara='Menara musuh hancur!', menarakita='Menara kita hancur!', markaskita='Markas diserang! Mundur, bertahan!', menang='Misi selesai. Kita menang!', kalah='Markas hilang. Mundur semua unit.', rudal='Rudal! Rudal! Buang suar!', kiriman='Kiriman udara datang!', ulti='Jurus pamungkas siap!', serbu='Tank kita maju!', pertama='Tembakan pertama masuk!')
def radio(k, s):
    f = f'{W}/{k}.wav'; subprocess.run(['espeak-ng', '-v', 'id+m3', '-s', '168', '-p', '28', '-a', '180', '-w', f, s], check=True); r, x = wavfile.read(f); x = resample_poly(x.astype(float), SR, r); x = norm(x); i = np.nonzero(np.abs(x) > .02)[0]; x = x[i[0]:i[-1]]; low = np.interp(np.arange(0, len(x)), np.arange(len(x)), x); x = bp(x, 380, 3100, 3); x = sat(norm(x), 4.5) * .8 + bp(low, 150, 420) * .25
    x = x + bp(ns(len(x) / SR + .001)[:len(x)], 800, 3400) * .035; sq = bp(ns(.09), 900, 3600) * np.interp(T(.09), [0, .005, .07, .09], [0, 1, .6, 0]) * .35; return norm(gema(camp((0, sq), (.09, x), (.1 + len(x) / SR, sq * .8)), RUANG, .12))
for k, s in KATA.items(): F['r_' + k] = radio(k, s)
# ===== satu berkas, dengan ketukan penanda di awal =====
A = [np.zeros(int(.1 * SR))]; A[0][int(.05 * SR):int(.05 * SR) + 40] = .95; at = .1; tab = {}
for k, x in F.items():
    e = np.nonzero(np.abs(x) > .0035)[0]; x = x[:e[-1] + 200] if len(e) else x; n = min(300, len(x)); x[-n:] *= np.linspace(1, 0, n); tab[k] = [round(at, 4), round(len(x) / SR, 4)]; pad = np.zeros(int(.06 * SR)); A += [x, pad]; at += len(x) / SR + len(pad) / SR
def tulis(x, nm, kb): wavfile.write(f'{W}/{nm}.wav', SR, (np.clip(x, -1, 1) * 32000).astype(np.int16)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{W}/{nm}.wav', '-b:a', f'{kb}k', f'{OUT}/{nm}.mp3'], check=True); print(nm, round(len(x) / SR, 1), 'dtk', os.path.getsize(f'{OUT}/{nm}.mp3') // 1024, 'KB')
at0 = sum(len(a) for a in A) / SR; tulis(np.concatenate(A), 'efek', 112); json.dump(dict(tanda=.05, s=tab), open(f'{OUT}/efek.json', 'w'))
# ===== putaran =====
def lingkar(x, d, f=.8):
    n, m = int(d * SR), int(f * SR); y = x[:n].copy(); w = np.linspace(0, 1, m); y[:m] = y[:m] * np.sqrt(w) + x[n:n + m] * np.sqrt(1 - w); return y
def simpan(x, nm, d, st=False, kb=96):   # 0,1 dtk bantalan di dua ujung supaya sambungan mulus
    p = int(.1 * SR); x = norm(x, .85); tulis(np.concatenate([x[-p:], x, x[:p]]), nm, kb)
D = 24; t = T(D + 1); x = bp(merah(D + 1), 25, 160) * .5 + bp(ns(D + 1), 250, 900) * np.interp(t, np.linspace(0, D + 1, 14), g.uniform(.015, .05, 14))
for _ in range(17): o = g.uniform(0, D - 3); x = camp((0, x), (o, F[f'jauh{g.integers(4)}'] * g.uniform(.2, .85)))[:len(x)]
for _ in range(9):
    o = g.uniform(0, D - 2.5); r = g.uniform(.07, .12); q = jauhkan(tembak(1, (200, 1800), .04, 90, .06, 1, 0, 3, .3), 1300, 1.2) * g.uniform(.07, .2)
    for k in range(g.integers(4, 13)): x = camp((0, x), (o + k * r, q))[:len(x)]
for o in (6.5,): s = np.sin(2 * np.pi * np.cumsum(420 + 170 * np.sin(2 * np.pi * T(9) / 4.5 - 1.5)) / SR) * np.interp(T(9), [0, 2, 7, 9], [0, 1, 1, 0]); x = camp((0, x), (o, gema(bp(s, 300, 1100), LEBAR, 1.4) * .035))[:len(x)]
simpan(lingkar(x, D), 'medan', D)
D = 4; t = T(D + 1); kr = ns(D + 1); kr = np.sign(kr) * np.abs(kr) ** 1.7; x = bp(kr, 60, 480) * 1.0 + bp(merah(D + 1), 28, 130) * 3.2 + bp(ns(D + 1), 1700, 2700, 1) * .12 + (np.sin(2 * np.pi * 2380 * t) + .6 * np.sin(2 * np.pi * 3170 * t)) * .035 * (1 + .1 * np.sin(2 * np.pi * 1.25 * t)); simpan(sat(lingkar(norm(x), D), 1.6), 'mjet', D)
def mesin(f, D, cyl): t = T(D); ph = 2 * np.pi * f * t; p = (np.sin(ph / 2 * 1) * .25 + 1) * np.exp(-6 * ((ph / (2 * np.pi)) % 1)); n = np.tile(ns(.5), int(D * 2) + 1)[:len(t)]; return sat(norm(bp(np.tile(p, 2), 45, 1500)[len(t):] + bp(np.tile(n * p, 2), 200, 2600)[len(t):] * .5 + np.sin(ph) * .4 + np.sin(ph * cyl) * .1), 2.2)
simpan(mesin(92, 4, 3), 'mprop', 4)
t = T(4); b = (t * 12) % 1; x = np.tile(ns(1), 5)[:len(t)]; x = bp(np.tile(x * np.exp(-((b - .15) / .09) ** 2), 2), 50, 900)[len(t):] * 1.6 + np.sin(2 * np.pi * 24 * t) * np.exp(-b * 3) * 1.2 + np.sin(2 * np.pi * 640 * t) * .05 + bp(np.tile(np.tile(ns(1), 5)[:len(t)], 2), 800, 3000)[len(t):] * .07; simpan(sat(norm(x), 2), 'mheli', 4)
t = T(2.); x = gerg(2 * np.pi * 95 * t) * .5 + gerg(2 * np.pi * 142.5 * t) * .35 + np.sin(2 * np.pi * 1180 * t + 3 * np.sin(2 * np.pi * 21 * t)) * .3 + bp(np.tile(ns(1), 4), 2500, 9000)[2 * SR:4 * SR] * .18; simpan(sat(norm(x), 1.8), 'sinar', 2)
t = T(3.); x = bp(np.tile(ns(1.5), 4), 200, 2400)[3 * SR:6 * SR] * (1 + .5 * np.interp(t % 1.5, np.linspace(0, 1.5, 25), np.r_[g.uniform(-1, 1, 24), 0])) ; cr = np.zeros(3 * SR)
for _ in range(90): o = g.integers(0, 3 * SR - 900); k = g.integers(40, 700); cr[o:o + k] += ns(k / SR + .001)[:k] * np.exp(-np.arange(k) / (k * .2)) * g.uniform(.4, 2.5)
simpan(sat(norm(x * .35 + cr * .5), 1.4), 'api', 3)
