"""Langit medan laut dari HDRI CC0 Poly Haven.  python langit.py <folder_hdr> <folder_keluar>
Keluar: langit_<arena>.png (sRGB, nilai asli dibagi 2)"""
import sys, cv2, numpy as np
IN, OUT = sys.argv[1:3]
def noise(h, w, s, b=2.2):
    r = np.random.default_rng(s); fx, fy = np.meshgrid(np.fft.fftfreq(w) * w, np.fft.fftfreq(h) * h * 2); q = np.hypot(fx, fy); q[0, 0] = 1; a = q ** (-b / 2 - .5); a[0, 0] = 0; o = np.fft.ifft2(np.fft.fft2(r.standard_normal((h, w))) * a).real; return o / o.std()
# arena: (hdri, median tujuan, tint, warna kabut cakrawala, tebal kabut, asap gelap, bara cakrawala, putar)
M = dict(karang=('kloofendal_48d_partly_cloudy_puresky', .62, (.90, 1.0, 1.12), (.80, .88, .95), .55, .0, .0, 0), dermaga=('belfast_sunset_puresky', .32, (1.12, .92, .76), (.66, .45, .31), .8, .7, .9, 0), beku=('kloofendal_overcast_puresky', .52, (.93, .98, 1.08), (.64, .69, .76), .9, .0, .0, 0), badai=('kloppenheim_02_puresky', .085, (.62, .86, 1.35), (.10, .15, .22), .8, .15, .25, 0))
for n, (f, med, tint, haze, hk, sm, em, _) in M.items():
    a = cv2.imread(f'{IN}/{f}.hdr', -1)[..., ::-1].astype(np.float32); a = a * med / np.median(a[:512]); a = a / (1 + np.clip(a - .7, 0, None) * .55); a *= np.array(tint); h, w, _c = a.shape; el = (h / 2 - np.arange(h)[:, None] - .5) / (h / 2); up = np.clip(el, 0, 1)
    N = noise(h, w, 5); N2 = noise(h, w, 9, 1.8); k = np.exp(-(up / (.10 + .035 * N2)).clip(0, 9) ** 1.1) * hk; a = a * (1 - k[..., None]) + np.array(haze) * k[..., None]
    if em: g = np.exp(-(up / .07) ** 1.3) * (np.clip(noise(1, w, 21, 1.2)[0] * .6 + .35, 0, 1.4)[None]) * em; a += g[..., None] * np.array((.75, .24, .05)) * (.6 if n != 'badai' else .35)
    for i, (u, W, H) in enumerate(((.13, .020, .75), (.36, .014, .5), (.61, .024, .85), (.84, .013, .45))):   # kolom asap jauh
        x = np.arange(w)[None] / w; d = (x - u - .06 * up / H * (1 + .3 * np.sin(up * 9)) + .006 * N2) ; ww = W * (.35 + 2.6 * up / H); s = np.exp(-(d / ww) ** 2) * np.clip(1 - up / H, 0, 1) ** .6 * np.clip(.75 + .33 * N, 0, 1) * sm; s = s * (el > 0); a = a * (1 - s[..., None] * .82) + np.array(haze) * .16 * s[..., None]
    gr = np.array(haze) * .55; b = np.clip(-el / .05, 0, 1)[..., None]; a = a * (1 - b) + gr * b; a = np.clip(a / 2, 0, 1); s = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); s += np.random.default_rng(1).uniform(-.6, .6, s.shape) / 255; cv2.imwrite(f'{OUT}/langit_{n}.png', (np.clip(s, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])
