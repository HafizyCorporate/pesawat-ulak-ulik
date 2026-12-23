"""Membuat ikon dan splash Android/iOS dari dua potret kapal di dalam game: satu persegi, satu lebar.
Pakai: python tools/ikon.py kotak.png lebar.png"""
import sys, glob, os
import numpy as np
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); kotak, lebar = (Image.open(p).convert('RGB') for p in sys.argv[1:3])

def warna(im, k=.55):   # kontras film: bayangan kebiruan, cahaya hangat, tepi gelap
    a = np.asarray(im, np.float32) / 255; l = a.mean(2, keepdims=True); a = l + (a - l) * 1.25; a = np.clip(a, 0, 1); a = a * a * (3 - 2 * a) * .6 + a * .4
    a = a + (1 - l) ** 2 * np.array([-.035, .0, .045]) + l ** 2 * np.array([.05, .012, -.04]); H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx / W - .5), (yy / H - .5)); return Image.fromarray((np.clip(a * (1.06 - k * np.clip(r - .3, 0, 1))[..., None] * 1.05, 0, 1) * 255).astype('uint8'))
def potong(im, W, H, cx=.5, cy=.5, z=1.):   # penuhi W x H; cx, cy = pusat, z = perbesaran
    k = max(W / im.width, H / im.height) * z; w, h = W / k, H / k; x = min(max(im.width * cx - w / 2, 0), im.width - w); y = min(max(im.height * cy - h / 2, 0), im.height - h); return im.crop((round(x), round(y), round(x + w), round(y + h))).resize((W, H), Image.LANCZOS)

full, dasar = warna(potong(kotak, 1024, 1024, .565, .585, 1.42)), warna(potong(kotak, 864, 864, .565, .585, 1.15), .3); res = R + '/android/app/src/main/res/'
full.save(R + '/ios/App/App/Assets.xcassets/AppIcon.appiconset/AppIcon-512@2x.png')
for d, k in (('mdpi', 1), ('hdpi', 1.5), ('xhdpi', 2), ('xxhdpi', 3), ('xxxhdpi', 4)):
    m, n, q = f'{res}mipmap-{d}/', int(48 * k), int(108 * k); i = full.resize((n, n), Image.LANCZOS)
    for nama, rad in (('ic_launcher', .2), ('ic_launcher_round', .5)):
        z = Image.new('L', (n * 4, n * 4)); ImageDraw.Draw(z).rounded_rectangle([0, 0, n * 4 - 1, n * 4 - 1], n * 4 * rad, fill=255); o = i.copy(); o.putalpha(z.resize((n, n), Image.LANCZOS)); o.save(m + nama + '.png')
    Image.new('RGBA', (q, q)).save(m + 'ic_launcher_foreground.png'); dasar.resize((q, q), Image.LANCZOS).save(m + 'ic_launcher_background.png')
for f in glob.glob(res + 'drawable*/splash.png') + glob.glob(R + '/ios/App/App/Assets.xcassets/Splash.imageset/*.png'):
    W, H = Image.open(f).size; warna(potong(lebar, W, H) if W > H else potong(kotak, W, H, .565, .55)).quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(f, optimize=True)
full.resize((192, 192), Image.LANCZOS).save(R + '/public/ikon.png')
