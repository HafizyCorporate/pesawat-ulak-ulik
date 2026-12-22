"""Membuat ikon dan splash Android/iOS dari dua render pesawat (latar hitam dan latar putih).
Pakai: python tools/ikon.py hitam.png putih.png"""
import sys, glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
b, w = (np.asarray(Image.open(p).convert('RGB'), np.float32) / 255 for p in sys.argv[1:3])
a = np.clip(1 - (w - b).mean(2), 0, 1); rgb = np.clip(b / np.maximum(a, .02)[..., None], 0, 1) ** .8
jet = Image.fromarray((np.dstack([rgb, a]) * 255).astype('uint8'), 'RGBA'); jet = jet.crop(Image.fromarray(((a > .05) * 255).astype('uint8')).getbbox())

def langit(W, H):
    t = (np.linspace(0, 1, H)[:, None] + np.linspace(0, .35, W)[None]) / 1.35
    c = np.array([38, 92, 130.])[None, None] * (1 - t[..., None]) + np.array([160, 200, 214.])[None, None] * t[..., None]
    im = Image.fromarray(c.astype('uint8')).convert('RGBA'); s = min(W, H); k = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(k)
    for x, y, r in ((.2, .77, .2), (.84, .25, .14)):   # awan kertas seperti motif wallpaper
        x, y, r = W / 2 + (x - .5) * s, H / 2 + (y - .5) * s, r * s
        for dx, dy, q in ((-.75, .12, .42), (-.2, -.2, .62), (.45, 0, .5), (.9, .2, .32)): d.ellipse([x + (dx - q) * r, y + (dy - q) * r, x + (dx + q) * r, y + (dy + q) * r], fill=(240, 246, 247, 255))
        d.rounded_rectangle([x - 1.15 * r, y + .1 * r, x + 1.2 * r, y + .54 * r], .22 * r, fill=(240, 246, 247, 255))
    return Image.alpha_composite(im, k)

def pesawat(im, f, bayang=True):
    W, H = im.size; n = int(min(W, H) * f); j = jet.copy(); j = j.resize((n, int(n * j.height / j.width)), Image.LANCZOS); p = ((W - j.width) // 2, (H - j.height) // 2)
    if bayang:
        s = Image.new('RGBA', im.size); s.paste((10, 34, 52, 120), (p[0] + n // 22, p[1] + n // 14), j.getchannel('A')); im = Image.alpha_composite(im, s.filter(ImageFilter.GaussianBlur(n / 45)))
    k = Image.new('RGBA', im.size); k.paste(j, p); return Image.alpha_composite(im, k)

full = pesawat(langit(1024, 1024), .72); res = R + '/android/app/src/main/res/'
full.convert('RGB').save(R + '/ios/App/App/Assets.xcassets/AppIcon.appiconset/AppIcon-512@2x.png')
fg, bg = pesawat(Image.new('RGBA', (864, 864)), .58), langit(864, 864)
for d, k in (('mdpi', 1), ('hdpi', 1.5), ('xhdpi', 2), ('xxhdpi', 3), ('xxxhdpi', 4)):
    m, n, q = f'{res}mipmap-{d}/', int(48 * k), int(108 * k); i = full.resize((n, n), Image.LANCZOS)
    for nama, rad in (('ic_launcher', .2), ('ic_launcher_round', .5)):
        z = Image.new('L', (n * 4, n * 4)); ImageDraw.Draw(z).rounded_rectangle([0, 0, n * 4 - 1, n * 4 - 1], n * 4 * rad, fill=255); o = i.copy(); o.putalpha(z.resize((n, n), Image.LANCZOS)); o.save(m + nama + '.png')
    fg.resize((q, q), Image.LANCZOS).save(m + 'ic_launcher_foreground.png'); bg.convert('RGB').resize((q, q), Image.LANCZOS).save(m + 'ic_launcher_background.png')
for f in glob.glob(res + 'drawable*/splash.png') + glob.glob(R + '/ios/App/App/Assets.xcassets/Splash.imageset/*.png'):
    W, H = Image.open(f).size; pesawat(langit(W, H), .5 if W != H else .3).convert('RGB').save(f, optimize=True)
full.resize((192, 192), Image.LANCZOS).convert('RGB').save(R + '/public/ikon.png')
