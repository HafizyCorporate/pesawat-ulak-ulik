"""Suara perang laut, dirakit dari REKAMAN ASLI berlisensi bebas (daftar pembuat: LISENSI-SUARA.md).
python suara.py <folder_sumber> <folder_kerja> <folder_keluar>
folder_sumber berisi hasil ekstrak paket Ubuntu: ufoai-sound (ufo/), openttd-opensfx (sfx/NN.wav), unknown-horizons (uh/), megaglest-data (mg/), endless-sky-data (es/)."""
import sys, os, json, subprocess, functools, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
Q, W, OUT = sys.argv[1:4]; os.makedirs(W, exist_ok=True); os.makedirs(OUT, exist_ok=True); SR = 44100; g = np.random.default_rng(11)
@functools.lru_cache(None)
def muat(f):
    p = next(f'{Q}/{f}{e}' for e in ('', '.ogg', '.wav') if os.path.isfile(f'{Q}/{f}{e}')); a, sr = sf.read(p, always_2d=True); a = a.mean(1)
    if sr != SR: a = resample_poly(a, SR, sr)
    return a / (np.abs(a).max() + 1e-9)
def lp(x, f, n=2): return sosfilt(butter(n, f / (SR / 2), output='sos'), x)
def hp(x, f, n=2): return sosfilt(butter(n, f / (SR / 2), 'high', output='sos'), x)
def laju(x, r): return np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)
def R(f, a=0., b=None, r=1., lo=None, hi=None, g=1., pudar=.08, awal=True, naik=.001):
    """potongan rekaman: a..b detik, r = laju, lo/hi = saring; awal = potong diam di depan supaya pukulannya tepat waktu"""
    x = muat(f)
    if awal: i = np.nonzero(np.abs(x) > (.3 if f.endswith(('-impact', '01', '02', '03', '04')) and 'thunder' not in f and 'click' not in f else .06))[0][0]; x = x[max(0, i - 90):]
    x = x[int(a * SR):None if b is None else int(b * SR)]; x = laju(x, r) if r != 1 else x.copy()
    if lo: x = hp(x, lo)
    if hi: x = lp(x, hi)
    n = min(len(x) // 2, int(pudar * SR)); x[len(x) - n:] *= np.linspace(1, 0, n) ** 1.5; m = max(8, int(naik * SR)); x[:m] *= np.linspace(0, 1, m); return x / (np.abs(x).max() + 1e-9) * g
def camp(*L):
    n = max(int(o * SR) + len(x) for o, x in L); y = np.zeros(n)
    for o, x in L: i = int(o * SR); y[i:i + len(x)] += x
    return y
def luruh(x, t0, tau): t = np.arange(len(x)) / SR; return x * np.where(t < t0, 1, np.exp(-(t - t0) / tau))
def padat(x, k=1.6): # padatkan, dan angkat gertakan di atas 260 Hz supaya tetap menendang di pengeras suara HP
    x = hp(x, 38); x = x + 1.1 * hp(x, 260); x = x / (np.abs(x).max() + 1e-9); return np.tanh(x * k) / np.tanh(k)
def gema(x, k=1., f=1300): # pantulan dari pulau dan lambung kapal lain: datang terlambat dan redup
    y = lp(x, f); z = lp(x, f * .5); return camp((0, x), (.21, y * .16 * k), (.47, z * .15 * k), (.83, z * .09 * k), (1.3, z * .05 * k))
U, X, E, H, MG = 'ufo/', 'sfx/', 'es/', 'uh/', 'mg/'; F = {}
# ---------- meriam ----------
KANON = U + 'weapons/ugv-cannon-fire'
for i, r in enumerate((1.12, 1.02, 1.22)): F[f'mkecil{i + 1}'] = padat(gema(camp((0, R(KANON, r=r, lo=60)), (0, R(U + 'weapons/bullet-shotgun', 0, .16, r=.95, lo=500, g=.5)), (.004, R(U + 'geoscape/combat-gun', r=.9, g=.55)), (.03, luruh(R(U + 'weapons/explosion-rocket', .3, 1.6, r=1.1, hi=1800, g=.3, naik=.03), .2, .35))), .8), 2.1)
for i, r in enumerate((.72, .66, .78)): F[f'mbesar{i + 1}'] = padat(gema(camp((0, R(KANON, r=r, lo=35)), (0, R(U + 'weapons/bullet-sniper', 0, .22, r=.7, lo=350, g=.42)), (0, R(U + 'geoscape/combat-gun', r=.62, g=.75)), (.02, luruh(R(U + 'weapons/explosion', .2, 2.2, r=.85, hi=2600, g=.62, naik=.02), .5, .6)), (.12, luruh(R(U + 'ambience/thunder3', .02, 4, r=1.05, hi=900, g=.5, naik=.05), .6, .9))), 1.2), 2.3)
for i, r in enumerate((.86, .94, .8)): F[f'mkuno{i + 1}'] = padat(gema(camp((0, R(KANON, r=r, hi=5200)), (0, R(U + 'weapons/bullet-shotgun', 0, .2, r=.62, hi=5000, g=.5)), (.015, luruh(R(U + 'weapons/explosion-grenade', .35, 1.7, r=1.05, hi=1500, g=.55, naik=.015), .25, .4))), 1.), 1.9)
for i, r in enumerate((1.32, 1.48)): F[f'cetbang{i + 1}'] = padat(gema(camp((0, R(KANON, r=r, hi=6500)), (0, R(U + 'weapons/grenade-launcher', 0, .4, r=.8, g=.55))), .7), 1.8)
for i, (f, r) in enumerate((('weapons/bullet-hmg-5x', .74), ('weapons/bullet-hmg-5x', .82))): F[f'kanon{i + 1}'] = padat(gema(camp((0, R(U + f, r=r, lo=70)), (0, R(U + f, r=r * .55, hi=420, g=.4))), .5), 1.9)
for i in range(3): F[f'panah{i + 1}'] = camp((0, R(MG + f'archer_attack{(4, 2, 3)[i]}', g=.8)), (.05, R(MG + 'archer_attack3', r=1.1, g=.45)), (0, R(MG + 'archer_attack1', r=1.2, g=.25)), (.09, R(MG + 'archer_attack4', r=.9, g=.4)))
ROKET = U + 'weapons/rocket-human'
F['roket1'] = padat(camp(*[(k * .13, R(ROKET, 0, 1.3, r=1.15 + .05 * (k % 3), g=.6 + .1 * (k % 2), pudar=.6)) for k in range(5)]), 1.7)
F['rudal1'] = padat(camp((0, R(ROKET, r=.82, pudar=.8)), (0, R(U + 'weapons/explosion-rocket', .25, 1.2, r=1.3, hi=1500, g=.4, naik=.02)), (.1, luruh(R(X + '59', .6, 3.2, r=1.1, g=.4, naik=.3), 1, .5))), 1.7)
F['rudal2'] = padat(camp((0, R(ROKET, r=.9, pudar=.8)), (.05, luruh(R(X + '61', .8, 3, r=1.2, g=.4, naik=.3), .9, .5))), 1.7)
F['laser1'] = camp((0, luruh(R(X + '12', .3, 1.1, r=1.25, lo=300, g=.7), .25, .15)), (0, luruh(R(U + 'weapons/ugv-lasercannon-fire', .1, 1, r=1.3, g=.6), .2, .2)))
F['petir1'] = padat(camp((0, R(X + '12', .1, 1.3, r=.95, g=.8, pudar=.5)), (0, R(U + 'misc/breakelectric01', 1.3, 2.2, g=.6, naik=.004)), (0, luruh(R(U + 'ambience/thunder3', .02, 1.6, r=1.6, g=.55), .1, .3))), 1.6)
F['rel1'] = padat(gema(camp((0, R(U + 'weapons/bullet-gauss', r=.7)), (0, R(U + 'weapons/bullet-sniper', r=.8, g=.7)), (.02, luruh(R(U + 'ambience/thunder3', .02, 2.4, r=1.2, hi=1800, g=.6), .3, .5)), (0, luruh(R(X + '12', .3, 1, r=1.4, g=.3), .1, .1))), 1.), 2.)
# ---------- kena, ledakan, air ----------
AIR = U + 'impact/water-impact'
for i in (1, 2, 3): F[f'kenabesi{i}'] = padat(camp((0, R(U + 'impact/bullet-impact', r=.55 + .06 * i, g=.7)), (0, luruh(R(U + f'misc/breakmetal0{(1, 4, 2)[i - 1]}', 0, 1.2, r=.8, g=.75), .12, .25)), (0, R(KANON, 0, .5, r=1.5, hi=1500, g=.4))), 1.6)
for i in (1, 2, 3): F[f'kenakayu{i}'] = padat(camp((0, R(U + f'misc/breakwood0{(2, 4, 3)[i - 1]}', .1, 1.2, r=1. + .06 * i, pudar=.5)), (0, R(U + 'impact/bullet-impact', r=.5, g=.5))), 1.5)
for i in (1, 2): F[f'kenabatu{i}'] = camp((0, R(X + ('31', '15')[i - 1], 0, .7, r=.9, g=.6)), (0, R(U + 'impact/bullet-impact', r=.7, g=.6)))
F['kritis1'] = padat(camp((0, R(U + 'misc/breakmetal01', r=1.1, g=.7)), (0, R(U + 'seq/sword-hit', r=.6, g=.3)), (0, R(KANON, 0, .4, r=1.4, hi=1200, g=.7))), 1.5); F['kena1'] = R(U + 'impact/bullet-impact', r=.9, hi=3500)
F['kandas1'] = padat(camp((0, R(X + '16', r=.6, hi=3000, g=.8)), (.05, R(U + 'misc/breakwood05', .3, 1.7, r=.7, hi=2500, g=.6))), 1.4); F['tubruk1'] = padat(gema(camp((0, R(X + '17', r=.72)), (0, R(U + 'misc/breakwood04', .2, 1.5, r=.7, g=.8)), (0, R(U + 'geoscape/combat-gun', r=.6, g=.6))), .7), 1.8)
for i, (f, r) in enumerate((('weapons/explosion-rocket', 1.12), ('weapons/explosion-grenade', 1.18), ('weapons/explosion', 1.1))): F[f'ledak{i + 1}'] = padat(gema(camp((0, R(U + f, .27, 2.6, r=r, naik=.006, pudar=.8)), (0, R(KANON, 0, .4, r=.95, g=.5)), (.1, luruh(R(U + 'misc/breakmetal03', .8, 2.4, g=.18), .3, .4))), .8), 2.)
for i, (f, r) in enumerate(((MG + 'building_fall2', 1.), (MG + 'building_fall1', .9))): F[f'ledakbesar{i + 1}'] = padat(gema(camp((0, R(U + 'weapons/explosion-rocket', .25, 3.3, r=.74, pudar=1.2)), (0, R(KANON, r=.6, g=.7)), (.05, R(U + 'geoscape/combat-explosion', .2, 3, r=1.4, g=.5, naik=.02)), (.25, luruh(R(f, 0, 3.6, r=r, g=.45), 1, 1)), (.3, luruh(R(U + 'ambience/thunder3', .02, 5, hi=700, g=.4), 1, 1.2))), 1.2), 2.2)
def cebur(r, b): return camp((0, R(AIR, 0, 1.4, r=r)), (.03, luruh(R(U + 'ambience/waterfontain', 3 + b, 5.6 + b, r=.8, lo=120, hi=5200, g=.55, naik=.09, awal=False), .15 + .25 * b, .22 + .3 * b)), (0, R(U + 'weapons/explosion-grenade', .3, 1., r=1.1, hi=420, g=.25 + .5 * b, naik=.01)))
for i in (1, 2, 3): F[f'cebur{i}'] = padat(cebur(.85 + .1 * i, .1), 1.4)
for i in (1, 2): F[f'ceburbesar{i}'] = padat(cebur(.5 + .08 * i, 1.), 1.7)
F['ledakair1'] = padat(gema(camp((0, R(U + 'weapons/explosion-rocket', .27, 2.6, r=.7, hi=950)), (.05, cebur(.5, 1.3) * .8), (0, R(KANON, r=.55, hi=900, g=.8))), 1.), 2.)
F['torpedo1'] = padat(camp((0, R(X + '13', 0, .9, r=.9, g=.6, pudar=.5)), (.32, cebur(.8, .4) * .8)), 1.4); F['siul1'] = luruh(R(U + 'seq/humanflyby', 0, 1.6, r=1.35, lo=300, awal=False), 1, .2); F['desing1'] = luruh(R(U + 'seq/humanflyby', 0, 1.1, r=1.9, lo=400, awal=False), .5, .15)
F['suar1'] = camp((0, R(U + 'weapons/grenade-launcher', r=1.3, g=.7)), (.08, luruh(R(ROKET, .2, 1.6, r=1.5, lo=500, g=.5), .5, .3)))
F['guruh1'] = luruh(R(U + 'ambience/thunder3', 0, 9, pudar=2), 3, 2.2); F['guruh2'] = luruh(R(U + 'ambience/thunder1', 0, 10, r=1.25, pudar=2, hi=2000), 3, 2.); F['guruh2'] = padat(hp(F['guruh2'], 45), 2.2)
F['karam1'] = padat(camp((0, F['ledakbesar1'] * .8), (.9, luruh(R(U + 'misc/breakmetal02', .8, 3.9, r=.55, g=.6, naik=.1), 1.6, .8)), (1.2, luruh(R(U + 'ambience/alienbase-bubbles', 0, 4, r=.8, hi=1800, g=.5, naik=.4, awal=False), 1.8, .8)), (.7, cebur(.45, 1.5) * .5)), 1.5)
F['runtuh1'] = padat(gema(camp((0, F['ledakbesar2'] * .7), (.2, R(MG + 'building_fall5', r=.85, g=.9)), (.9, R(MG + 'building_fall3', r=.9, g=.6)), (1.4, cebur(.5, 1.) * .6)), .6), 1.8)
# ---------- kapal dan jurus ----------
F['lonceng1'] = camp((0, R(H + 'ships_bell', r=.62)), (.55, R(H + 'ships_bell', r=.62, g=.8))); F['klakson1'] = R(X + '06', pudar=.5); F['klakson2'] = R(X + '07', pudar=.5); F['peluit1'] = R(X + '03', r=1.25, pudar=.5)
F['selam1'] = padat(camp((0, R(X + '06', 0, .55, r=1.5, g=.7)), (.62, R(X + '06', 0, .6, r=1.5, g=.7)), (.8, luruh(R(U + 'ambience/alienbase-bubbles', 0, 3, r=.9, g=.7, naik=.3, awal=False), 1.4, .5)), (1., cebur(.6, .8) * .5)), 1.3)
F['layarkembang1'] = camp((0, R(X + '52', 0, 1.8, g=.6, naik=.2)), (.1, R(X + '32', r=.5, hi=2500, g=.8)), (.2, luruh(R(U + 'ambience/waterfontain', 4, 6, hi=4000, g=.4, naik=.3, awal=False), 1, .3))); F['mesinnaik1'] = padat(camp((0, R(U + 'ugv/diesel-move', 1.2, 3.6, r=1.7, lo=50, naik=.2, pudar=.8)), (.1, luruh(R(U + 'ambience/waterfontain', 6, 8.4, hi=4000, g=.45, naik=.4, awal=False), 1.2, .4))), 2.6)
F['asap1'] = luruh(R(U + 'weapons/explosion-smoke', 0, 2.6, pudar=.8), 1.2, .6); F['halimun1'] = R(X + '57', 0, 2.2, r=.8, hi=1600, naik=.5, pudar=1.); F['pusaran1'] = padat(camp((0, R(U + 'ambience/waterfontain', 1, 4.6, r=.5, hi=1800, naik=.8, pudar=1.4, awal=False)), (.2, R(X + '57', 0, 2.6, r=.55, hi=900, g=.7, naik=.6, pudar=1.))), 1.6)
F['perisai1'] = padat(camp((0, R(U + 'misc/breakmetal04', .4, 1.8, r=.7, g=.8, pudar=.6)), (0, R(U + 'doors/door2-close', r=.8, g=.6))), 1.4); F['emp1'] = camp((0, luruh(R(X + '12', .2, 2., r=.7, g=.8), .5, .3)), (0, R(U + 'weapons/ugv-lasercannon-fire', r=.8, g=.5, pudar=.7)))
F['rantai1'] = camp((0, R(U + 'weapons/reload-rocket', r=.75, g=.7)), (.12, R(X + '15', r=1.3, g=.5)), (.3, R(U + 'weapons/reload-sniper', r=.7, g=.5))); F['sorak1'] = R(X + '29', .2, 2.9, naik=.15, pudar=.9); F['pesawat1'] = R(X + '08', .4, 3.1, r=1.1, naik=.5, pudar=.9)
F['sonar1'] = luruh(R(H + 'ships_bell', r=.36, hi=1500), .1, .5); F['api1'] = luruh(R(U + 'weapons/flamer-big', 0, 3, r=.95, pudar=.6), 2, .5); F['sembuh1'] = camp((0, R(X + '39', 0, 1.1, r=1.1, g=.7, pudar=.4)), (.1, R(H + 'ships_bell', r=.75, g=.25)))
# ---------- isyarat ----------
F['naik1'] = camp((0, R(H + 'ships_bell', r=.75, g=.5)), (.16, R(H + 'ships_bell', r=1., g=.5))); F['siap1'] = R(H + 'ships_bell', 0, .7, r=1.12, g=.6, pudar=.4); F['bunuh1'] = padat(camp((0, R(KANON, 0, .7, r=.7, hi=1600, g=.8)), (.02, R(H + 'ships_bell', r=.5, g=.7))), 1.4); F['gagal1'] = R(U + 'ui/click_down', r=.5, g=.8); F['kunci1'] = R(U + 'ui/click4', r=.6, g=.6); F['kuncijadi1'] = camp((0, R(U + 'ui/click4', r=.8, g=.7)), (.07, R(U + 'ui/click4', r=1.1, g=.7)))
F['bahaya1'] = camp((0, R(H + 'ships_bell', 0, .16, r=1.35, g=.6, pudar=.06)), (.14, R(H + 'ships_bell', 0, .5, r=1.35, g=.6, pudar=.3))); F['beli1'] = R(X + '20', g=.8); F['klik1'] = R(U + 'ui/click_up', r=.8, g=.8); F['geser1'] = R(U + 'ui/click_up', r=1.25, g=.5); F['pilih1'] = camp((0, R(U + 'ui/click_up', r=.7, g=.8)), (.03, R(U + 'ui/click4', r=.7, g=.3)))
# ---------- satu berkas dengan ketukan penanda ----------
KERAS = dict(mbesar=.97, ledakbesar=.97, ledakair=.95, mkuno=.92, mkecil=.86, ledak=.9, karam=.95, runtuh=.95, klik=.5, geser=.4, kunci=.4, kuncijadi=.45, siap=.4, bahaya=.55, kena=.6, panah=.75, sonar=.6)
def simpan(x, nm, kb): sf.write(f'{W}/{nm}.wav', np.clip(x, -1, 1), SR); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{W}/{nm}.wav', '-b:a', f'{kb}k', f'{OUT}/{nm}.mp3'], check=True); print(nm, round(len(x) / SR, 1), 'dtk', os.path.getsize(f'{OUT}/{nm}.mp3') // 1024, 'KB')
def berkas(F, nm, kb, keras=.85):
    A = [np.zeros(int(.1 * SR))]; A[0][int(.05 * SR):int(.05 * SR) + 40] = .95; at = .1; tab = {}
    for k, x in F.items():
        x = hp(x, 28); p = np.abs(x).max(); assert np.isfinite(p) and p > 0, k; x = x / p * KERAS.get(k.rstrip('0123456789'), keras); e = np.nonzero(np.abs(x) > .006)[0]; x = x[:e[-1] + 300]; n = min(900, len(x) // 3); x[-n:] *= np.linspace(1, 0, n); tab[k] = [round(at, 4), round(len(x) / SR, 4)]; pad = np.zeros(int(.06 * SR)); A += [x, pad]; at += len(x) / SR + len(pad) / SR
    simpan(np.concatenate(A), nm, kb); json.dump(dict(tanda=.05, s=tab), open(f'{OUT}/{nm}.json', 'w')); return tab
if __name__ == '__main__':
    berkas(F, 'efek', 112)
    # ---------- putaran ----------
    def L(f, d, a=0., r=1., lo=None, hi=None, g=1.): # ambil d+1 detik; diulang silang kalau rekamannya pendek
        x = laju(muat(f)[int(a * SR):], r) if r != 1 else muat(f)[int(a * SR):].copy(); n = int((d + 1) * SR); s = int(.35 * SR)
        while len(x) < n: w = np.linspace(0, 1, s); x = np.concatenate([x[:-s], x[-s:] * np.sqrt(1 - w) + x[:s] * np.sqrt(w), x[s:]])
        x = x[:n]; x = hp(x, lo) if lo else x; x = lp(x, hi) if hi else x; return x / (np.sqrt((x * x).mean()) + 1e-9) * g
    def putar(x, nm, d, kb=80, k=.8):
        n, m = int(d * SR), int(.8 * SR); y = x[:n].copy(); w = np.linspace(0, 1, m); y[:m] = y[:m] * np.sqrt(w) + x[n:n + m] * np.sqrt(1 - w); y = np.tanh(y / (np.quantile(np.abs(y), .9995) + 1e-9) * 1.1) * k; p = int(.1 * SR); simpan(np.concatenate([y[-p:], y, y[:p]]), nm, kb)
    OMBAK = H + 'waves'; D = 20; n = int((D + 1) * SR)
    def selip(x, *L):
        for o, y in L: y = y[:n - int(o * SR)]; x[int(o * SR):int(o * SR) + len(y)] += y
        return x
    putar(selip(L(OMBAK, D, 20, hi=5000) + L(U + 'ambience/water01', D, g=.35), (4, R(X + '66', g=.9)), (13, R(X + '72', g=.8))), 'laut_karang', D)
    putar(selip(L(OMBAK, D, 60, hi=3000) + L(U + 'ambience/fire03', D, lo=150, g=.4), (3, R(U + 'geoscape/combat-explosion', r=.9, g=1.6, naik=.2)), (12, R(U + 'geoscape/combat-explosion', r=.75, g=1.2, naik=.2)), (16, R(X + '07', r=.8, hi=700, g=.8))), 'laut_dermaga', D)
    putar(L(OMBAK, D, 100, hi=1800, g=.7) + L(U + 'ambience/arcticwind', D, 2, lo=60, g=.9), 'laut_beku', D)
    putar(L(OMBAK, D, 180) + L(MG + 'rain', D, lo=250, g=.6) + L(U + 'ambience/arcticwind', D, 12, lo=60, g=.6), 'laut_badai', D)
    D = 8; n = int((D + 1) * SR); DM = U + 'ugv/diesel-move'
    putar(L(U + 'ambience/water01', D, g=.8) + L(OMBAK, D, 33, lo=200, g=.6) + L(H + 'windmill', D, 1, r=.8, lo=120, hi=2500, g=.5), 'mlayar', D)
    putar(np.tanh(L(DM, D, 1, r=.62, lo=40, g=1.6)) + L(X + '13', D, .1, r=.6, hi=1600, g=.25) + L(U + 'ambience/water01', D, g=.12), 'muap', D); putar(np.tanh(L(DM, D, 1, r=1., lo=45, g=2)) + L(OMBAK, D, 40, lo=200, hi=3000, g=.2), 'mdiesel', D)
    putar(L(X + '09', D, .5, r=.7, hi=1500, g=.55) + np.tanh(L(DM, D, 2, r=1.4, lo=60, g=1.6)) * .5 + L(OMBAK, D, 50, lo=200, hi=3000, g=.25), 'mturbin', D); putar(L(DM, D, 1, r=1.9, lo=60, hi=420) + L(U + 'ambience/alienbase-bubbles', D, 0, r=.7, hi=500, g=.35), 'mselam', D); D = 5; putar(L(U + 'weapons/flamer-big', D, .5, g=.7) + L(U + 'ambience/fire', D, 1, lo=100, g=.6), 'api', D)
