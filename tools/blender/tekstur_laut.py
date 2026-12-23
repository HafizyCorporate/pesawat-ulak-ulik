"""Tekstur medan laut dan rincian kapal dari foto Poly Haven (CC0).  python tekstur_laut.py <folder_tekstur> [nama...]
rincian.png = lapisan bahan kapal bertumpuk (R = terang-gelap, GB = arah tonjolan): 0 cat halus, 1 pelat baja, 2 papan lambung, 3 papan geladak, 4 kain layar"""
import json, sys, io, os, urllib.request, concurrent.futures as cf, numpy as np
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
def g(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=60).read()
# nama: (foto, rata-rata warna, saturasi, kontras)
T = dict(rumput=('aerial_grass_rock', (.33, .37, .19), .5, 1.15), daun=('leafy_grass', (.20, .31, .13), .35, 1.7), benteng=('coral_fort_wall_01', (.60, .56, .49), .9, 1.05), papan=('weathered_planks', (.40, .33, .27), 1.1, 1.3), cadas=('aerial_rocks_02', (.42, .40, .33), .4, 1.15), es=('rock_face_03', (.66, .80, .88), .12, .55),
  aspal=('asphalt_02', (.25, .25, .26), .5, 1.2), puing=('brown_mud_03', (.40, .375, .35), .45, 1.05), hangus=('burned_ground_01', (.17, .155, .145), .55, 1.15), plester=('rebar_reinforced_concrete', (.62, .60, .57), .28, 1.05), batalama=('red_brick_plaster_patch_02', (.47, .37, .31), .8, 1.0), betonlapis=('concrete_layers_02', (.5, .49, .47), 1, 1.35), betonretak=('cracked_concrete_02', (.42, .41, .39), .6, 1.25),
  pasir=('aerial_sand', (.66, .52, .37), .9, 1.0), batupasir=('sandstone_blocks_05', (.66, .55, .41), .9, 1.0), kerikil=('dry_ground_rocks', (.56, .44, .31), .8, 1.1), salju=('aerial_sand', (.84, .86, .89), .1, .55), seng=('corrugated_iron_02', (.55, .56, .57), .5, 1.2), kontainer=('container_side', (.62, .62, .62), 0, 1.25), karat=('rusty_painted_metal', (.40, .25, .18), .9, 1.1), tebing=('rock_face', (.60, .46, .33), .75, 1.25), genteng=('roof_tiles_14', (.40, .29, .23), .7, 1.0))
def one(k):
    src, mean, sat, con = T[k]; f = json.loads(g('https://api.polyhaven.com/files/' + src)); im = Image.open(io.BytesIO(g(f['Diffuse']['1k']['jpg']['url']))).convert('RGB').resize((1024, 1024)); a = np.asarray(im).astype(float) / 255; l = a.mean(2, keepdims=True); a = l + (a - l) * sat; a = (a / a.mean((0, 1)) - 1) * con + 1
    Image.fromarray((np.clip(a * np.array(mean), 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{k}_albedo.png'); Image.open(io.BytesIO(g(f['nor_gl']['1k']['jpg']['url']))).convert('RGB').resize((1024, 1024)).save(f'{OUT}/{k}_normal.png'); return k
def rincian():
    L = []
    for src, putar, con in (('green_metal_rust', 0, .7), ('metal_plate_02', 0, 1.0), ('dark_wooden_planks', 0, 1.1), ('brown_planks_09', 0, 1.15), ('rough_linen', 0, 1.3)):
        f = json.loads(g('https://api.polyhaven.com/files/' + src)); a = np.asarray(Image.open(io.BytesIO(g(f['Diffuse']['1k']['jpg']['url']))).convert('L').resize((512, 512), Image.LANCZOS)).astype(float); a = a / a.mean() * .5; a = np.clip((a - .5) * con + .5, 0, 1); n = np.asarray(Image.open(io.BytesIO(g(f['nor_gl']['1k']['jpg']['url']))).convert('RGB').resize((512, 512), Image.LANCZOS)); L.append(np.dstack([(a * 255).astype(np.uint8), n[..., 0], n[..., 1]]))
    Image.fromarray(np.concatenate(L)).save(f'{OUT}/rincian.png')
if not sys.argv[2:] or 'rincian' in sys.argv: rincian()
with cf.ThreadPoolExecutor(6) as ex: print(*ex.map(one, [k for k in sys.argv[2:] if k in T] or ([] if sys.argv[2:] else T)))
