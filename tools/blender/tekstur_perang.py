"""Tekstur medan perang dari foto Poly Haven (CC0).  python tekstur_perang.py <folder_tekstur>"""
import json, sys, io, os, urllib.request, concurrent.futures as cf, numpy as np
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
def g(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=60).read()
# nama: (foto, rata-rata warna, saturasi, kontras)
T = dict(aspal=('asphalt_02', (.25, .25, .26), .5, 1.2), puing=('brown_mud_03', (.40, .375, .35), .45, 1.05), hangus=('burned_ground_01', (.17, .155, .145), .55, 1.15), plester=('rebar_reinforced_concrete', (.62, .60, .57), .28, 1.05), batalama=('red_brick_plaster_patch_02', (.47, .37, .31), .8, 1.0), betonlapis=('concrete_layers_02', (.5, .49, .47), 1, 1.35), betonretak=('cracked_concrete_02', (.42, .41, .39), .6, 1.25),
  pasir=('aerial_sand', (.66, .52, .37), .9, 1.0), batupasir=('sandstone_blocks_05', (.66, .55, .41), .9, 1.0), kerikil=('dry_ground_rocks', (.56, .44, .31), .8, 1.1), salju=('aerial_sand', (.84, .86, .89), .1, .55), seng=('corrugated_iron_02', (.55, .56, .57), .5, 1.2), kontainer=('container_side', (.62, .62, .62), 0, 1.25), karat=('rusty_painted_metal', (.40, .25, .18), .9, 1.1), tebing=('rock_face', (.60, .46, .33), .75, 1.25), genteng=('roof_tiles_14', (.40, .29, .23), .7, 1.0))
def one(k):
    src, mean, sat, con = T[k]; f = json.loads(g('https://api.polyhaven.com/files/' + src)); im = Image.open(io.BytesIO(g(f['Diffuse']['1k']['jpg']['url']))).convert('RGB').resize((1024, 1024)); a = np.asarray(im).astype(float) / 255; l = a.mean(2, keepdims=True); a = l + (a - l) * sat; a = (a / a.mean((0, 1)) - 1) * con + 1
    Image.fromarray((np.clip(a * np.array(mean), 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{k}_albedo.png'); Image.open(io.BytesIO(g(f['nor_gl']['1k']['jpg']['url']))).convert('RGB').resize((1024, 1024)).save(f'{OUT}/{k}_normal.png'); return k
with cf.ThreadPoolExecutor(6) as ex: print(*ex.map(one, sys.argv[2:] or T))
