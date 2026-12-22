"""Ganti tekstur utama dengan foto dari Poly Haven (CC0).  python photo_textures.py <tex_dir>"""
import json, sys, io, urllib.request, numpy as np
from PIL import Image
OUT = sys.argv[1]
def g(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=60).read()
def maps(n, res, *ks): f = json.loads(g('https://api.polyhaven.com/files/' + n)); return [Image.open(io.BytesIO(g(f[k][res]['jpg']['url']))) for k in ks]
def tone(im, mean, contrast=1.0):
    a = np.asarray(im.convert('RGB')).astype(float) / 255; m = a.mean((0, 1)); return Image.fromarray((np.clip((a / m - 1) * contrast + 1, 0, 3) * np.array(mean)).clip(0, 1).__mul__(255).astype(np.uint8))
d, n, r = maps('wood_floor', '2k', 'Diffuse', 'nor_gl', 'Rough'); tone(d, (.52, .355, .235), 1.15).save(f'{OUT}/floor_albedo.png'); n.convert('RGB').save(f'{OUT}/floor_normal.png'); r.convert('RGB').resize((1024, 1024)).save(f'{OUT}/floor_rough.png')
d, n = maps('oak_veneer_01', '1k', 'Diffuse', 'nor_gl'); tone(d, (.87, .765, .62), .8).save(f'{OUT}/birch_albedo.png'); n.convert('RGB').resize((512, 512)).save(f'{OUT}/birch_normal.png')
d, n = maps('rough_linen', '1k', 'Diffuse', 'nor_gl'); tone(d.convert('L'), (.84, .84, .84), .9).save(f'{OUT}/fabric_albedo.png'); n.convert('RGB').save(f'{OUT}/fabric_normal.png'); print('foto ok')
