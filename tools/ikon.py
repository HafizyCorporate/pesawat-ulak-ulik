"""Membuat ikon dan splash Android/iOS dari dua render pesawat (latar hitam dan latar putih) dan satu potret medan.
Pakai: python tools/ikon.py hitam.png putih.png medan.png"""
import sys, glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
b, w = (np.asarray(Image.open(p).convert('RGB'), np.float32) / 255 for p in sys.argv[1:3])
a = np.clip(1 - (w - b).mean(2), 0, 1); rgb = np.clip(b / np.maximum(a, .02)[..., None], 0, 1) ** .8
jet = Image.fromarray((np.dstack([rgb, a]) * 255).astype('uint8'), 'RGBA'); jet = jet.crop(Image.fromarray(((a > .05) * 255).astype('uint8')).getbbox())

LATAR = Image.open(sys.argv[3]).convert('RGB')
def langit(W, H):   # potret medan perang, dipotong sesuai ukuran, tepinya digelapkan
    k = max(W / LATAR.width, H / LATAR.height); im = LATAR.resize((int(LATAR.width * k + 1), int(LATAR.height * k + 1)), Image.LANCZOS); x, y = (im.width - W) // 2, (im.height - H) // 2
    c = np.asarray(im.crop((x, y, x + W, y + H)), np.float32); s = min(W, H); yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / s, (yy - H / 2) / s)
    return Image.fromarray(np.clip(c * (1.12 - .75 * np.clip(r - .15, 0, .9))[..., None], 0, 255).astype('uint8')).convert('RGBA')

def pesawat(im, f, bayang=True):
    W, H = im.size; n = int(min(W, H) * f); j = jet.copy(); j = j.resize((n, int(n * j.height / j.width)), Image.LANCZOS); p = ((W - j.width) // 2, (H - j.height) // 2)
    if bayang:
        s = Image.new('RGBA', im.size); s.paste((6, 6, 10, 170), (p[0] + n // 22, p[1] + n // 14), j.getchannel('A')); im = Image.alpha_composite(im, s.filter(ImageFilter.GaussianBlur(n / 45)))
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
