"""Bersihkan noise lightmap lalu simpan WebP.  python lightmap.py lm_raw.npy keluar.webp [kualitas]
Nilai disimpan sebagai sRGB(nilai / 8); game mengalikannya kembali."""
import sys, os, bpy, numpy as np
from PIL import Image
a = np.load(sys.argv[1]).astype(np.float32); h, w, _ = a.shape; out = sys.argv[2]; print('rentang', a.min(), a.max(), 'median', np.median(a[a > 0]))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
im = bpy.data.images.new('n', w, h, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; px = np.ones((h, w, 4), np.float32); px[..., :3] = a[::-1]; im.pixels.foreach_set(px.ravel()); im.update(); tmp = os.path.dirname(os.path.abspath(sys.argv[1]))
im.filepath_raw = tmp + '/n.exr'; im.file_format = 'OPEN_EXR'; im.save(); im = bpy.data.images.load(tmp + '/n.exr')
t = bpy.data.node_groups.new('c', 'CompositorNodeTree'); sc.compositing_node_group = t; t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); i = t.nodes.new('CompositorNodeImage'); i.image = im; d = t.nodes.new('CompositorNodeDenoise'); o = t.nodes.new('NodeGroupOutput'); t.links.new(i.outputs[0], d.inputs[0]); t.links.new(d.outputs[0], o.inputs[0])
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.device = 'CPU'; r.use_compositing = True; r.compositor_device = 'CPU'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.filepath = tmp + '/d.exr'; sc.camera = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(sc.camera); bpy.ops.render.render(write_still=True)
q = bpy.data.images.load(tmp + '/d.exr'); q.colorspace_settings.name = 'Non-Color'; b = np.empty(w * h * 4, np.float32); q.pixels.foreach_get(b); b = b.reshape(h, w, 4)[::-1, :, :3]; print('hasil', b.shape, b.min(), b.max(), 'beda rata2', np.abs(b - a).mean())
b = np.clip(b / 8, 0, 1); s = np.where(b <= .0031308, b * 12.92, 1.055 * np.power(np.maximum(b, 1e-8), 1 / 2.4) - .055); s += np.random.default_rng(1).uniform(-.5, .5, s.shape) / 255
Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8)).save(out, quality=int(sys.argv[3]) if len(sys.argv) > 3 else 88, method=5); print(out, os.path.getsize(out) / 1e6, 'MB')
