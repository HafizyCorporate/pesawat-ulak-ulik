"""Tekstur untuk arena kamar mandi, dapur, ruang keluarga, garasi.  python textures_arena.py <tex_dir>
Foto & HDRI: Poly Haven (CC0). Ubin, karpet, label, lukisan: dibuat di sini."""
import sys, os, json, io, urllib.request, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; sys.argv = [sys.argv[0], OUT, 'tidak-ada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import noise, smooth, mix, c, normal, save, plane_icon, star, rng, FONT
def g(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=60).read()
def files(n): return json.loads(g('https://api.polyhaven.com/files/' + n))
def foto(n, out, res, mean=None, con=1., nor=True, size=1024, sat=1.):
    f = files(n); a = np.asarray(Image.open(io.BytesIO(g(f['Diffuse'][res]['jpg']['url']))).convert('RGB').resize((size, size), Image.LANCZOS)).astype(float) / 255
    if mean is not None: m = a.mean((0, 1)); a = np.clip((a / m - 1) * con + 1, 0, 3); l = a.mean(-1, keepdims=True); a = (l + (a - l) * sat) * np.array(mean)
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{out}_albedo.png')
    if nor: Image.open(io.BytesIO(g(f['nor_gl'][res]['jpg']['url']))).convert('RGB').resize((size, size), Image.LANCZOS).save(f'{OUT}/{out}_normal.png')
    print(out)
foto('floor_tiles_06', 'catur', '2k', size=1536, mean=(.62, .60, .59), con=1.35)
foto('patterned_terracotta_tiling', 'terakota', '2k', size=1536, mean=(.50, .34, .25), con=1.05, sat=.8)
foto('herringbone_parquet', 'parket', '2k', size=2048, mean=(.46, .30, .18), con=1.2); foto('red_brick', 'bata', '2k', size=1536, mean=(.55, .34, .26), con=1.1)
foto('brown_leather', 'kulit', '1k', mean=(.5, .5, .5), con=1.2, sat=0.); foto('concrete_floor_worn_001', 'beton', '2k', size=2048, mean=(.47, .465, .45), con=2.6); foto('blue_metal_plate', 'pelat', '1k', mean=(.6, .6, .6), con=1.1, sat=0., nor=False)
def luar(n, out, x0, x1, y0, y1, gain, blur, tint=(1, 1, 1), sat=1.):
    a = cv2.imdecode(np.frombuffer(g(files(n)['hdri']['2k']['hdr']['url']), np.uint8), -1)[..., ::-1]; a = np.roll(a, -int(x0 * 2048), 1)[int(y0 * 1024):int(y1 * 1024), :int((x1 - x0) * 2048)]
    a = np.clip(a * gain * np.array(tint), 0, 1.4); l = a.mean(-1, keepdims=True); a = np.clip(l + (a - l) * sat, 0, 1.4) ** (1 / 2.2); im = cv2.GaussianBlur(cv2.resize(a.astype(np.float32), (1536, 1024), interpolation=cv2.INTER_CUBIC), (0, 0), blur); Image.fromarray((im.clip(0, 1) * 255).astype(np.uint8)).save(f'{OUT}/outside_{out}_albedo.png'); print('luar', out)
luar('symmetrical_garden_02', 'mandi', .30, .72, .24, .68, .8, 16); luar('venice_sunset', 'dapur', .36, .82, .16, .60, .42, 4, (1.15, .95, .72)); luar('wide_street_01', 'garasi', .02, .46, .22, .66, .5, 4)
luar('shanghai_bund', 'keluarga', .44, .86, .20, .60, .5, 3, (.8, .85, 1.1), .9)
# ubin dinding bevel 7.5 x 15 cm
n = 1536; k = 8; y, x = np.mgrid[0:n, 0:n] / n; row = np.floor(y * k * 2); u = (x * k + (row % 2) * .5) % 1; v = (y * k * 2) % 1; id_ = (np.floor(x * k + (row % 2) * .5) % k) * 31 + row
e = np.minimum(np.minimum(u, 1 - u) * 2, np.minimum(v, 1 - v)); gr = smooth(.025, .05, e); bev = smooth(.03, .17, e); tone = np.random.default_rng(4).uniform(-1, 1, 2000)[id_.astype(int)]
wob = noise(n, 2.6, 1, 1, 61) * .5; alb = (.93 + tone * .045 + wob * .012) * (gr * .16 + .84); save('tegel_albedo', np.stack([alb * (1 - .05 * (1 - gr)), alb * (1 - .04 * (1 - gr)), alb * (1 - .09 * (1 - gr))], -1)); save('tegel_normal', normal(bev * 5 + wob * 1.3 + gr * 1.5, .9))
# marmer putih
def fbm(s): return noise(1024, 2.6, 1, 1, s)
q = np.abs(np.sin((x[:1024, :1024] * 1536 / 1024 * 2 + y[:1024, :1024] * 3) * 3.1416 * 2 + fbm(71) * 1.7)); ven = np.exp(-q * 13) * smooth(-1, 1.2, fbm(72)) + np.exp(-np.abs(fbm(73)) * 24) * .5 * smooth(-.4, 1.6, fbm(74)); m = .92 + fbm(75) * .018 - ven * .42; save('marmer_albedo', np.stack([m, m * .995, m * .985], -1))
# karpet persia
W, H = 1536, 1024; im = Image.new('RGB', (W * 2, H * 2), '#7c1f22'); d = ImageDraw.Draw(im); T = 2
def rc(i, col): d.rectangle([i * T, i * T, (W - i) * T - 1, (H - i) * T - 1], fill=col)
for i, col in ((0, '#e3cfa4'), (14, '#1d2b48'), (26, '#b98a45'), (32, '#7c1f22'), (120, '#b98a45'), (126, '#1d2b48'), (142, '#e3cfa4'), (148, '#8b2527')): rc(i, col)
def flo(x, y, r, a, b, cc, p=8):
    for t in range(p): an = t * 6.2832 / p; d.ellipse([(x + np.cos(an) * r * .62 - r * .34) * T, (y + np.sin(an) * r * .62 - r * .34) * T, (x + np.cos(an) * r * .62 + r * .34) * T, (y + np.sin(an) * r * .62 + r * .34) * T], fill=a)
    d.ellipse([(x - r * .45) * T, (y - r * .45) * T, (x + r * .45) * T, (y + r * .45) * T], fill=b); d.ellipse([(x - r * .2) * T, (y - r * .2) * T, (x + r * .2) * T, (y + r * .2) * T], fill=cc)
for i in range(19):
    for yy in (76, H - 76): flo(76 + i * (W - 152) / 18, yy, 26 if i % 2 else 17, '#e3cfa4' if i % 2 else '#c98a3b', '#1d2b48', '#c04a3a')
for i in range(1, 12):
    for xx in (76, W - 76): flo(xx, 76 + i * (H - 152) / 12, 26 if i % 2 else 17, '#e3cfa4' if i % 2 else '#c98a3b', '#1d2b48', '#c04a3a')
cx, cy = W / 2, H / 2
for r, col in ((1., '#1d2b48'), (.93, '#b98a45'), (.89, '#23365a'), (.6, '#e3cfa4'), (.55, '#8b2527'), (.26, '#b98a45'), (.22, '#1d2b48')):
    P = [];
    for t in np.linspace(0, 6.2832, 361): s = 1 + .075 * np.cos(t * 16); P.append(((cx + np.cos(t) * 430 * r * s) * T, (cy + np.sin(t) * 285 * r * s) * T))
    d.polygon(P, fill=col)
for t in range(16): a = t * 6.2832 / 16; flo(cx + np.cos(a) * 325, cy + np.sin(a) * 215, 25, '#e3cfa4', '#8b2527', '#d9a441'); flo(cx + np.cos(a + .2) * 165, cy + np.sin(a + .2) * 110, 15, '#1d2b48', '#d9a441', '#8b2527', 6)
flo(cx, cy, 52, '#e3cfa4', '#8b2527', '#d9a441', 12)
for sx in (-1, 1):
    for sy in (-1, 1):
        for i in range(5): flo(cx + sx * (560 - i * 72), cy + sy * (318 - (i * 5 % 3) * 30), 22 - i * 2, '#d9a441', '#1d2b48', '#e3cfa4')
a = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(float) / 255; nz = np.random.default_rng(2).normal(0, .05, (H, W, 1)); a = a * (1 + nz) * (.93 + .07 * np.sin(np.arange(H) * 1.9)[:, None, None]); save('persia_albedo', a)
# label produk 4x4 (merek karangan)
N = 512; im = Image.new('RGB', (N * 4, N * 4)); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(FONT, s)
def tx(x, y, s, f, col, w=0, wc=None, ang=0):
    t = Image.new('RGBA', (N, N)); ImageDraw.Draw(t).multiline_text((N / 2, N / 2), s, font=F(f), fill=col, anchor='mm', align='center', stroke_width=w, stroke_fill=wc, spacing=2); t = t.rotate(ang, resample=Image.BICUBIC); im.paste(t, (int(x - N / 2), int(y - N / 2)), t)
L = [('SEREAL\nJAGOAN', '#e0452f', '#ffd23f', 'b'), ('SUSU\nSEGAR', '#f4f6f8', '#2467b0', 'w'), ('TEPUNG\nSERBAGUNA', '#f0e3c4', '#8a4a22', 'g'), ('TEH\nSORE', '#1f6b45', '#f3e2b0', 'l'), ('TOMAT\nUTUH', '#f5efe0', '#c22a22', 'o'), ('KOPI\nTUBRUK', '#3a2116', '#e9b75c', 'g'), ('SHAMPO\nBUIH', '#36a3b8', '#ffffff', 'b'), ('SABUN\nMELATI', '#f7f1f5', '#b04a80', 'f'), ('OLI\nMESIN', '#171a1d', '#f2b01e', 'd'), ('CAT\nTEMBOK', '#ffffff', '#e2632b', 's'), ('JUS\nJERUK', '#f59a1f', '#ffffff', 'o'), ('BISKUIT\nKELAPA', '#c43a5c', '#fff0c9', 'o'), ('MI\nKUAH', '#f4c41f', '#c3261e', 'w'), ('ODOL\nMINT', '#ffffff', '#1f8f7a', 'w'), ('DETERJEN\nKINCLONG', '#1d5fc2', '#ffe14a', 's'), ('SEKRUP\n4 x 40', '#e9e4d8', '#2d3740', 'd')]
for i, (s, bg, fg, kd) in enumerate(L):
    X, Y = i % 4 * N, i // 4 * N; d.rectangle([X, Y, X + N, Y + N], fill=bg); mx = X + N / 2
    if kd == 'b': [d.ellipse([X + a, Y + b, X + a + q, Y + b + q], fill=fg) for a, b, q in ((30, 330, 150), (170, 380, 110), (300, 320, 170), (90, 430, 70), (430, 300, 60))]
    if kd == 'w': d.polygon([(X, Y + 340)] + [(X + t, Y + 340 + 26 * np.sin(t / 40)) for t in range(0, N + 1, 8)] + [(X + N, Y + N), (X, Y + N)], fill=fg)
    if kd == 'g': [d.line([(mx + q * 26, Y + 500), (mx + q * 60, Y + 330)], fill=fg, width=9) for q in range(-4, 5)]; [d.ellipse([mx + q * 60 - 15, Y + 300, mx + q * 60 + 15, Y + 345], fill=fg) for q in range(-4, 5)]
    if kd == 'l': [d.ellipse([mx + q * 80 - 60, Y + 370 - abs(q) * 20, mx + q * 80 + 60, Y + 420 - abs(q) * 20], fill=fg) for q in (-2, -1, 0, 1, 2)]
    if kd == 'o': [d.ellipse([mx + q * 130 - 72, Y + 330, mx + q * 130 + 72, Y + 474], fill=fg if q else '#ffd9a0', outline=bg, width=8) for q in (-1, 1, 0)]
    if kd == 'f': [d.ellipse([mx + np.cos(t) * 55 - 34, Y + 400 + np.sin(t) * 55 - 34, mx + np.cos(t) * 55 + 34, Y + 400 + np.sin(t) * 55 + 34], fill=fg) for t in np.arange(0, 6.2, 1.256)]
    if kd == 'd': [d.polygon([(X + q * 90 - 90, Y + N), (X + q * 90 - 40, Y + N), (X + q * 90 + 40, Y + 360), (X + q * 90 - 10, Y + 360)], fill=fg) for q in range(0, 8)]
    if kd == 's': star(d, mx, Y + 400, 105, fg, 0, 12, .7)
    tc = fg if bg != fg else '#000'; tx(mx, Y + 165, s, 92 if max(map(len, s.split('\n'))) < 7 else 74, tc, 5, bg); d.rectangle([X + 40, Y + 40, X + N - 40, Y + 52], fill=fg)
save('label_albedo', np.asarray(im.resize((1024, 1024), Image.LANCZOS)) / 255.)
# lukisan & papan 2x2
N = 1024; im = Image.new('RGB', (N * 2, N * 2)); d = ImageDraw.Draw(im)
def grad(x0, y0, a, b, h=N): [d.line([(x0, y0 + t), (x0 + N, y0 + t)], fill=tuple(int(p + (q - p) * t / h) for p, q in zip(a, b))) for t in range(h)]
grad(0, 0, (246, 196, 120), (232, 120, 84)); d.ellipse([610, 180, 800, 370], fill='#fff1c9')
for b, col, am, s in ((520, '#8a5a78', 150, 3), (640, '#4d4a70', 110, 5), (760, '#2b5a52', 60, 7)): d.polygon([(0, N)] + [(t, b - am * abs(np.sin(t / N * s + s)) - 18 * np.sin(t / 37 + s)) for t in range(0, N + 1, 4)] + [(N, N)], fill=col)
for j in range(6): d.arc([-200 + j * 30, 800 + j * 34, N + 200 - j * 40, 1100 + j * 40], 180, 360, fill='#8fc07a', width=9)
d.rectangle([N, 0, 2 * N, N], fill='#efe7d8'); [d.ellipse([N + a, b, N + a + q, b + q], fill=f) for a, b, q, f in ((120, 160, 460, '#d9713c'), (430, 380, 420, '#2f6690'))]; d.pieslice([N + 200, 480, N + 700, 980], 180, 360, fill='#e0a94a'); d.rectangle([N + 640, 120, N + 820, 420], fill='#26323a'); d.line([(N + 100, 900), (N + 900, 200)], fill='#26323a', width=14)
d.rectangle([0, N, N, 2 * N], fill='#1c3f5a'); d.rectangle([40, N + 40, N - 40, 2 * N - 40], outline='#f0c14b', width=14); plane_icon(d, 512, N + 420, 270, '#f3efe4', .6); d.ellipse([200, N + 110, 824, N + 734], outline='#c8453a', width=16)
d.text((512, N + 830), 'BENGKEL', font=F(120), fill='#f0c14b', anchor='mm'); d.text((512, N + 930), 'ULAK-ULIK', font=F(70), fill='#f3efe4', anchor='mm')
d.rectangle([N, N, 2 * N, 2 * N], fill='#22292b'); d.text((N + 512, N + 150), 'MENU HARI INI', font=F(92), fill='#f4f1e8', anchor='mm'); [d.text((N + 130, N + 300 + i * 120), t, font=F(66), fill=q) for i, (t, q) in enumerate((('nasi goreng', '#f0c14b'), ('sayur sop', '#8fd0a0'), ('ayam bakar', '#f08a6a'), ('es jeruk', '#f4f1e8')))]; star(d, N + 820, N + 420, 80, '#f0c14b', .2); plane_icon(d, N + 810, N + 760, 90, '#8fd0d8', .8)
save('lukis_albedo', np.asarray(im.resize((1536, 1536), Image.LANCZOS)) / 255.)
# layar TV: adegan duel udara
sk = cv2.imdecode(np.frombuffer(g(files('golden_gate_hills')['hdri']['2k']['hdr']['url']), np.uint8), -1)[40:560, 100:1024, ::-1]; sk = np.clip(sk * .5, 0, 1) ** (1 / 2.2); im = Image.fromarray((cv2.resize(sk.astype(np.float32), (1024, 576)) * 255).clip(0, 255).astype(np.uint8)); tr = Image.new('RGBA', im.size); d = ImageDraw.Draw(tr)
for x0, y0, x1, y1 in ((80, 520, 600, 190), (300, 560, 820, 120), (900, 420, 400, 80)): d.line([(x0, y0), (x1, y1)], fill=(255, 255, 255, 130), width=9)
im.paste(tr, (0, 0), tr.filter(ImageFilter.GaussianBlur(4))); d = ImageDraw.Draw(im); plane_icon(d, 600, 190, 74, '#33404a', 1.0); plane_icon(d, 820, 120, 50, '#33404a', .95); plane_icon(d, 400, 80, 40, '#5c2a26', -1.0); d.rectangle([0, 0, 1024, 34], fill='#000'); d.rectangle([0, 542, 1024, 576], fill='#000'); im.save(f'{OUT}/layar_albedo.png'); print('beres')
