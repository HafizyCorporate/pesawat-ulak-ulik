"""Tekstur prosedural untuk kamar (semua dibuat dari nol, bebas lisensi).
Pakai: python textures.py <folder_output> [nama ...]"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]; ONLY = set(sys.argv[2:])
os.makedirs(OUT, exist_ok=True)
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
FONTR = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'

def rng(s): return np.random.default_rng(s)
def noise(n, beta=2.0, sx=1.0, sy=1.0, seed=0, lo=0):
    """noise periodik (tileable) spektrum 1/f^beta, sx/sy = peregangan"""
    f = np.fft.fftfreq(n) * n
    fx, fy = np.meshgrid(f * sx, f * sy)
    r = np.sqrt(fx * fx + fy * fy); r[0, 0] = 1
    a = r ** (-beta / 2); a[0, 0] = 0; a[r < lo] = 0
    w = np.fft.fft2(rng(seed).standard_normal((n, n)))
    o = np.fft.ifft2(w * a).real
    return (o - o.mean()) / (o.std() + 1e-9)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]
def c(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255
def normal(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    z = np.ones_like(h); l = np.sqrt(dx * dx + dy * dy + 1)
    return np.stack([-dx / l, dy / l, z / l], -1) * .5 + .5
def save(name, a, size=None, q=90):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    if size: im = im.resize((size, size), Image.LANCZOS)
    im.save(f'{OUT}/{name}.png'); print(name, im.size)
def want(n): return not ONLY or n in ONLY

def grain(n, seed, stretch=14, rings=9):
    """serat kayu sepanjang sumbu-Y. return tone 0..1, pori 0..1"""
    warp = noise(n, 3.0, 1.0, 5.0, seed, 0) * .035 + noise(n, 2.4, 1, stretch, seed + 1) * .012
    x = np.linspace(0, 1, n, endpoint=False)[None, :] + warp
    ring = .5 + .5 * np.sin(2 * np.pi * x * rings + noise(n, 3, 1, 8, seed + 2) * .9)
    ring = ring ** 1.6
    fine = noise(n, .8, 1, 60, seed + 3); pore = smooth(1.25, 2.4, noise(n, .35, 1, 42, seed + 4))
    return np.clip(.5 + (ring - .5) * .42 + fine * .11 + noise(n, 2, 1, 6, seed + 5) * .10, 0, 1), pore

# ---- lantai kayu oak ----
if want('floor'):
    N = 2048; cols = 8; W = N // cols
    alb = np.zeros((N, N, 3)); H = np.zeros((N, N)); R = np.zeros((N, N))
    gs = [grain(N, 100 + k * 10, rings=7 + k) for k in range(4)]
    r = rng(5)
    dark, light = c('7a5232'), c('c79a67')
    for i in range(cols):
        off = int(r.integers(0, N)); cuts = [off, off + N // 2 + int(r.integers(-250, 250))]
        ys = (np.arange(N) - off) % N; L = cuts[1] - off
        for b in range(2):
            g, p = gs[r.integers(0, 4)]
            sx, sy = r.integers(0, N, 2)
            sel = ys < L if b == 0 else ys >= L
            loc = ys[sel] if b == 0 else ys[sel] - L; Ln = L if b == 0 else N - L
            gy = (np.where(sel)[0] + sy) % N; gx = (np.arange(W) + sx) % N
            t = g[np.ix_(gy, gx)]; pp = p[np.ix_(gy, gx)]
            tone = r.uniform(-.17, .15); hue = r.uniform(-.02, .02)
            col = mix(dark[None, None], light[None, None], np.clip(t + tone, 0, 1)) + np.array([hue, 0, -hue])
            col *= (1 - .42 * pp)[..., None]
            ex = np.minimum(np.arange(W), W - 1 - np.arange(W))[None, :]; ey = np.minimum(loc, Ln - 1 - loc)[:, None]
            e = np.minimum(ex, ey).astype(float); gap = smooth(0, 5, e)
            col *= (.22 + .78 * smooth(0, 3.2, e))[..., None]
            rows = np.where(sel)[0]
            alb[rows, i * W:(i + 1) * W] = col
            H[rows, i * W:(i + 1) * W] = gap * 3 + t * .35 - pp * .5
            R[rows, i * W:(i + 1) * W] = .36 + .14 * (1 - t) + .25 * pp + .3 * (1 - gap)
    R += noise(N, 2.2, 1, 1, 77) * .035
    scr = smooth(2.2, 3.4, noise(N, .5, 30, 1, 78)) * .10; R += scr
    save('floor_albedo', alb); save('floor_normal', normal(H, .55)); save('floor_rough', np.clip(R, .2, .95), 1024)

# ---- kayu birch furnitur ----
if want('birch'):
    g, p = grain(1024, 900, rings=5)
    col = mix(c('c9a67a')[None, None], c('ecd6b2')[None, None], g) * (1 - .22 * p)[..., None]
    save('birch_albedo', col); save('birch_normal', normal(g * .3 - p * .5, .6), 512)
if want('walnut'):
    g, p = grain(1024, 950, rings=7)
    save('walnut_albedo', mix(c('4a2f1e')[None, None], c('8d6240')[None, None], g) * (1 - .4 * p)[..., None])

# ---- cat tembok ----
if want('plaster'):
    h = noise(1024, 1.1, 1, 1, 21, 6) * .5 + noise(1024, 2.2, 1, 1, 22) * .5
    save('plaster_normal', normal(h, .10)); save('plaster_albedo', np.repeat((.93 + .012 * noise(1024, 2, 1, 1, 23))[..., None], 3, 2), 512)

# ---- kain tenun & rajut ----
def weave(n, k):
    y, x = np.mgrid[0:n, 0:n] / n
    a = np.sin(np.pi * 2 * k * x); b = np.sin(np.pi * 2 * k * y)
    chk = (np.floor(x * k * 2) + np.floor(y * k * 2)) % 2
    h = np.where(chk > 0, np.abs(a), np.abs(b)) ** .6
    return h
if want('fabric'):
    h = weave(1024, 64); m = noise(1024, 1.2, 1, 1, 31)
    v = .72 + .2 * h + .035 * m
    save('fabric_albedo', np.repeat(v[..., None], 3, 2)); save('fabric_normal', normal(h + .15 * m, 1.1))
if want('knit'):
    n = 1024; k = 24; y, x = np.mgrid[0:n, 0:n] / n
    u = x * k; f = u - np.floor(u); s = np.where(f < .5, f * 2, 2 - f * 2)
    v = (y * k * 1.5 + s * .7) % 1
    h = np.sqrt(np.clip(1 - (2 * v - 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - (2 * np.abs(f * 2 % 1 - .5)) ** 2, 0, 1))
    h = h + noise(n, .6, 1, 1, 32) * .05
    save('knit_albedo', np.repeat((.45 + .5 * h)[..., None], 3, 2)); save('knit_normal', normal(h, 3.5))

# ---- sprei motif ----
def paper(draw_fn, n, bg, ss=2):
    im = Image.new('RGB', (n * ss, n * ss), bg); d = ImageDraw.Draw(im); draw_fn(d, n * ss, im)
    return np.asarray(im.resize((n, n), Image.LANCZOS)).astype(float) / 255
def star(d, x, y, r, f, rot=0, pts=5, k=.42):
    P = [(x + np.sin(rot + i * np.pi / pts) * r * (1 if i % 2 == 0 else k), y - np.cos(rot + i * np.pi / pts) * r * (1 if i % 2 == 0 else k)) for i in range(pts * 2)]
    d.polygon(P, fill=f)
def plane_icon(d, x, y, s, f, a=0):
    P = [(0, -1), (.09, -.72), (.11, -.25), (.85, .32), (.85, .48), (.12, .28), (.1, .62), (.36, .86), (.36, .97), (0, .88)]
    P = P + [(-u, v) for u, v in P[::-1]]
    ca, sa = np.cos(a), np.sin(a)
    d.polygon([(x + s * (u * ca - v * sa), y + s * (u * sa + v * ca)) for u, v in P], fill=f)
if want('duvet'):
    def f(d, n, im):
        r = rng(3); k = 4
        for i in range(k):
            for j in range(k):
                x = (i + .5 + (j % 2) * .5) % k * n / k; y = (j + .5) * n / k
                for ox in (-n, 0, n):
                    (plane_icon(d, x + ox, y, n * .068, '#e9eef2', r.uniform(-.7, .7)) if (i + j) % 2 else star(d, x + ox, y, n * .045, '#f2c14e', .2))
        for _ in range(90):
            x, y = r.uniform(.02, .98, 2) * n; q = n * r.uniform(.002, .005); d.ellipse([x - q, y - q, x + q, y + q], fill='#b8cbd8')
    a = paper(f, 1024, '#2c4a66'); w = weave(1024, 128)
    save('duvet_albedo', a * (.86 + .14 * w)[..., None])
# ---- wallpaper dinding aksen ----
if want('wallpaper'):
    def f(d, n, im):
        r = rng(8)
        for i in range(6):
            for j in range(6):
                x = (i + (j % 2) * .5 + .25) * n / 6; y = (j + .5) * n / 6
                for ox in (-n, 0):
                    if (i * 2 + j) % 3 == 0: plane_icon(d, x + ox, y, n * .032, '#8fa9b8', .8)
                    elif (i * 2 + j) % 3 == 1: star(d, x + ox, y, n * .014, '#d8b26a', r.uniform(0, 1))
                    else:
                        for (dx, dy, q) in ((-.018, .004, .012), (0, -.004, .017), (.02, .003, .013)):
                            d.ellipse([x + ox + (dx - q) * n, y + (dy - q) * n, x + ox + (dx + q) * n, y + (dy + q * .7) * n], fill='#f3f6f7')
    a = paper(f, 2048, '#c5d5dc', 1); save('wallpaper_albedo', a * (.985 + .012 * noise(2048, 1.0, 1, 1, 41))[..., None])

# ---- karpet kota ----
if want('rug'):
    W, Hh = 2048, 1536; ss = 2
    im = Image.new('RGB', (W * ss, Hh * ss), '#6f9e58'); d = ImageDraw.Draw(im); S = ss
    def P(l): return [(x * S, y * S) for x, y in l]
    road = [[(-50, 380), (2100, 380)], [(-50, 1160), (2100, 1160)], [(480, -50), (480, 1600)], [(1560, -50), (1560, 1600)], [(480, 770), (1560, 770)], [(1020, 380), (1020, 1160)]]
    r = rng(12)
    d.polygon(P([(1650, 480), (1890, 520), (1960, 700), (1900, 960), (1720, 1010), (1640, 800)]), fill='#d9c98f')
    d.polygon(P([(1680, 520), (1860, 550), (1920, 700), (1870, 920), (1740, 970), (1670, 790)]), fill='#5fa3c4')
    for (x, y, w, h, col) in [(60, 60, 330, 240, '#c9b48a'), (560, 60, 380, 240, '#b5b9bd'), (1100, 60, 380, 240, '#d0a58a'), (60, 480, 330, 260, '#86b56a'), (60, 840, 330, 240, '#c9b48a'), (570, 470, 360, 210, '#b5b9bd'), (1110, 470, 360, 210, '#86b56a'), (570, 860, 360, 210, '#d0a58a'), (1110, 860, 360, 210, '#b5b9bd'), (60, 1250, 330, 230, '#b5b9bd'), (560, 1250, 920, 230, '#8b9298'), (1650, 60, 330, 240, '#b5b9bd'), (1650, 1250, 330, 230, '#c9b48a')]:
        d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], 24 * S, fill=col)
    for l in road: d.line(P(l), fill='#d8d8d2', width=132 * S)
    for l in road: d.line(P(l), fill='#4b4f55', width=112 * S)
    for l in road:
        (x0, y0), (x1, y1) = l; n = int(max(abs(x1 - x0), abs(y1 - y0)) / 70)
        for i in range(n):
            a, b = i / n, (i + .5) / n
            d.line(P([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)]), fill='#f0e6c0', width=6 * S)
    for x in (480, 1560, 1020):
        for y in (380, 1160, 770):
            if (x != 1020 or y != 0): d.rectangle([(x - 54) * S, (y - 54) * S, (x + 54) * S, (y + 54) * S], fill='#4b4f55')
    houses = ['#c0504a', '#3f6f9f', '#d99a3a', '#7a5a8c', '#4d8a80', '#e4ddcf']
    for (x, y) in [(110, 110), (250, 170), (620, 110), (780, 130), (1160, 110), (1330, 140), (110, 890), (260, 930), (620, 510), (780, 520), (620, 900), (790, 920), (1160, 900), (1320, 920), (110, 1290), (260, 1330), (1700, 110), (1840, 150), (1700, 1290), (1830, 1330)]:
        w, h = r.integers(80, 125, 2); col = houses[r.integers(0, 6)]
        d.rectangle([(x + 9) * S, (y + 9) * S, (x + w + 9) * S, (y + h + 9) * S], fill='#5b6a52'); d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=col)
        d.line(P([(x, y + h / 2), (x + w, y + h / 2)]), fill='#3a3a3a', width=4 * S)
    d.rectangle([600 * S, 1335 * S, 1440 * S, 1400 * S], fill='#54595f')   # landasan pacu
    for i in range(12): d.rectangle([(625 + i * 68) * S, 1364 * S, (660 + i * 68) * S, 1371 * S], fill='#f4f4ee')
    plane_icon(d, 720 * S, 1295 * S, 34 * S, '#f4f4ee', 1.57); plane_icon(d, 900 * S, 1295 * S, 34 * S, '#c0504a', 1.57)
    for _ in range(150):
        x, y = r.uniform(0, W), r.uniform(0, Hh); px = im.getpixel((int(x * S), int(y * S)))
        if px in ((111, 158, 88), (134, 181, 106)):
            q = r.uniform(12, 22); d.ellipse([(x - q + 5) * S, (y - q + 5) * S, (x + q + 5) * S, (y + q + 5) * S], fill='#4c7340'); d.ellipse([(x - q) * S, (y - q) * S, (x + q) * S, (y + q) * S], fill='#3f7a3d'); d.ellipse([(x - q * .6) * S, (y - q * .7) * S, (x + q * .3) * S, (y + q * .2) * S], fill='#5b9a50')
    d.rectangle([0, 0, W * S - 1, Hh * S - 1], outline='#2f4858', width=26 * S)
    a = np.asarray(im.resize((W, Hh), Image.LANCZOS)).astype(float) / 255
    y, x = np.mgrid[0:Hh, 0:W]; loop = (np.sin(x * np.pi / 3.0 + (y // 6 % 2) * np.pi) * .5 + .5) * (np.sin(y * np.pi / 3) * .5 + .5)
    nn = noise(2048, .7, 1, 1, 51)[:Hh, :W]
    a = a * (.76 + .22 * loop + .022 * nn)[..., None]; a = a * .92 + .02
    save('rug_albedo', a); hh = loop + nn * .3; save('rug_normal', normal(hh, .8)[:512, :512])

# ---- poster (atlas 2x2) ----
def shade_ball(d, x, y, r, col, S=1):
    b = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)])
    for k in range(28):
        t = k / 27; q = r * (1 - t * .92); cc = tuple(int(v) for v in np.clip(b * (.35 + .85 * t), 0, 255))
        d.ellipse([x - q - r * .32 * t, y - q - r * .32 * t, x + q - r * .32 * t, y + q - r * .32 * t], fill=cc)
if want('posters'):
    n = 1024; big = Image.new('RGB', (2 * n, 2 * n)); r = rng(4)
    def font(s, p=FONT): return ImageFont.truetype(p, s)
    # 1 tata surya
    im = Image.new('RGB', (n, n), '#0c1430'); d = ImageDraw.Draw(im)
    for _ in range(500): x, y = r.uniform(0, n, 2); q = r.uniform(.5, 2.2); d.ellipse([x - q, y - q, x + q, y + q], fill='#c9d4ee')
    shade_ball(d, -60, 520, 300, '#f3a52c')
    for x, q, cc in [(300, 20, '#a49a8e'), (380, 34, '#d9b26a'), (470, 36, '#3f86c9'), (556, 26, '#c1553a'), (670, 74, '#c99a6b'), (810, 58, '#dcc080'), (905, 36, '#8fd0d8'), (978, 34, '#3f5fc0')]:
        d.arc([-60 - (x + 60), 520 - (x + 60) * .8, x, 520 + (x + 60) * .8], -60, 60, fill='#33406a', width=2); shade_ball(d, x, 520, q, cc)
    d.ellipse([810 - 100, 520 - 22, 810 + 100, 520 + 22], outline='#e8d7a0', width=7)
    d.text((n / 2, 110), 'TATA SURYA', font=font(96), fill='#f4efe0', anchor='mm'); big.paste(im, (0, 0))
    # 2 cetak biru pesawat
    im = Image.new('RGB', (n, n), '#1f4e79'); d = ImageDraw.Draw(im)
    for i in range(0, n, 32): d.line([(i, 0), (i, n)], fill='#2b5c89', width=1 + (i % 128 == 0)); d.line([(0, i), (n, i)], fill='#2b5c89', width=1 + (i % 128 == 0))
    plane_icon(d, 512, 500, 330, '#dfeaf2', 0); plane_icon(d, 512, 502, 321, '#28608f', 0)
    for y in (300, 420, 560, 700): d.line([(140, y), (884, y)], fill='#8db4d2', width=2)
    d.line([(512, 120), (512, 860)], fill='#8db4d2', width=2); d.ellipse([486, 260, 538, 400], outline='#dfeaf2', width=5)
    d.text((512, 930), 'PESAWAT TEMPUR', font=font(70), fill='#e8f0f6', anchor='mm'); big.paste(im, (n, 0))
    # 3 alfabet
    im = Image.new('RGB', (n, n), '#f3ead7'); d = ImageDraw.Draw(im); cs = ['#c8553d', '#2f6690', '#e0a030', '#4f8a5b', '#7a5c99']
    for i, ch in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
        x, y = 120 + (i % 5) * 196, 100 + (i // 5) * 165; d.text((x, y), ch, font=font(130), fill=cs[(i * 2 + i // 5) % 5], anchor='mm')
    big.paste(im, (0, n))
    # 4 gunung
    im = Image.new('RGB', (n, n)); a = np.linspace(0, 1, n)[:, None, None]; sky = c('f6b26b') * a + c('2a5f86') * (1 - a)
    im = Image.fromarray((np.repeat(sky, n, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.ellipse([610, 360, 790, 540], fill='#fbe3b0')
    for lv, cc in enumerate(['#56788f', '#3d5d74', '#294657', '#1b313d']):
        pts = [(0, n)]; y0 = 560 + lv * 105; w = r.uniform(0, 6, 3)
        for x in range(0, n + 9, 8): pts.append((x, y0 - 90 * abs(np.sin(x / 150 + w[0])) - 36 * np.sin(x / 47 + w[1]) - 7 * np.sin(x / 13 + w[2])))
        d.polygon(pts + [(n, n)], fill=cc)
    for x, y, s in ((300, 260, 60), (180, 360, 44), (430, 350, 44)): plane_icon(d, x, y, s, '#f7f3ea', 1.1)
    big.paste(im, (n, n)); big.save(f'{OUT}/posters_albedo.png'); print('posters')

# ---- punggung buku (atlas 16 kolom) ----
if want('books'):
    n = 2048; im = Image.new('RGB', (n, 512), '#888'); d = ImageDraw.Draw(im); r = rng(9)
    pal = ['#a63d40', '#2d5d7b', '#e0a83e', '#3f7d58', '#e8e0cf', '#6b4e71', '#d9713c', '#24394a', '#88a9b5', '#c9b79c']
    tt = ['DINO', 'ROKET', 'LAUT', 'KANCIL', 'BINTANG', 'ROBOT', 'HUTAN', 'PILOT', 'KERETA', 'PLANET', 'SINGA', 'AWAN', 'HUJAN', 'KAPAL', 'GAJAH', 'PETA']
    for i in range(16):
        x = i * 128; b = pal[i % 10]; d.rectangle([x, 0, x + 127, 511], fill=b); lt = b not in ('#e8e0cf', '#e0a83e', '#c9b79c', '#88a9b5')
        fg = '#f4eddc' if lt else '#26323a'
        t = Image.new('L', (420, 120), 0); ImageDraw.Draw(t).text((210, 60), tt[i], font=ImageFont.truetype(FONT, 62 + int(r.integers(0, 14))), fill=255, anchor='mm')
        t = t.rotate(90, expand=True); im.paste(Image.new('RGB', t.size, fg), (x + 4, 60), t)
        d.rectangle([x, 26, x + 127, 36], fill=fg); d.rectangle([x, 480, x + 127, 486], fill=fg)
    a = np.asarray(im).astype(float) / 255; a *= (.95 + .03 * noise(2048, 1.2, 1, 1, 61)[:512])[..., None]; save('books_albedo', a)
# ---- balok huruf (atlas 4x4) ----
if want('blocks'):
    n = 1024; g, p = grain(n, 960, rings=8); base = mix(c('d2ad7c')[None, None], c('efd8b4')[None, None], g)
    im = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); q = 256
    cs = ['#b8433a', '#2b6a9e', '#d99a26', '#3f8553']
    for i, ch in enumerate('ABCDEFGHJKMNPRST'):
        x, y = (i % 4) * q, (i // 4) * q; cc = cs[(i + i // 4) % 4]
        d.rounded_rectangle([x + 22, y + 22, x + q - 22, y + q - 22], 18, outline=cc, width=12); d.text((x + q / 2, y + q / 2), ch, font=ImageFont.truetype(FONT, 150), fill=cc, anchor='mm')
    im.save(f'{OUT}/blocks_albedo.png'); print('blocks')
# ---- bola dunia ----
if want('globe'):
    n = 1024; h = noise(n, 3.1, 1, 1, 71)[:512]; e = noise(n, 1.6, 1, 1, 72)[:512]
    land = smooth(.35, .42, h + e * .12); y = np.abs(np.linspace(-1, 1, 512))[:, None] * np.ones((1, n))
    col = mix(c('2f7fae')[None, None] * np.ones((512, n, 1)), mix(c('d8c27a')[None, None], c('6d9a53')[None, None], smooth(-.5, .8, e)), land); col = mix(col, np.ones((512, n, 3)) * .93, smooth(.86, .93, y + e * .02))
    for i in range(0, n, 85): col[:, i:i + 2] *= .8
    for j in range(0, 512, 64): col[j:j + 2] *= .8
    save('globe_albedo', col)
