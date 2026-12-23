"""Bangun 25 pesawat + aksesoris + kokpit -> GLB.  python build_jets.py <out_dir> [preview.png] [--only nama,nama|stores]
Koordinat Blender: +Y hidung, +X kanan, +Z atas (glTF: hidung = -Z)."""
import bpy, sys, os, json, math, numpy as np
from mathutils import Vector
from scipy.interpolate import PchipInterpolator
from PIL import Image, ImageDraw
OUT = sys.argv[1]; PREV = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2].endswith('.png') else None; ONLY = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
os.makedirs(OUT, exist_ok=True)
MATS = ['skin', 'cockpit', 'metal', 'dark', 'glow', 'glass', 'pilot', 'white', 'frame', 'accent', 'screen']
M = {n: i for i, n in enumerate(MATS)}

class B:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.flat = []
    def grid(s, P, mat, closed=True, flip=False, cap0=False, cap1=False, matf=None):
        """P: (rows, cols, 3)"""
        P = np.asarray(P, float); r, c, _ = P.shape; o = len(s.v); s.v += [tuple(p) for p in P.reshape(-1, 3)]
        for i in range(r - 1):
            for j in range(c if closed else c - 1):
                k = (j + 1) % c; q = [o + i * c + j, o + i * c + k, o + (i + 1) * c + k, o + (i + 1) * c + j]
                ctr = (P[i, j] + P[i, k] + P[i + 1, k] + P[i + 1, j]) / 4
                s.f.append(q[::-1] if flip else q); s.m.append(matf(ctr) if matf else mat)
        for cap, i in ((cap0, 0), (cap1, r - 1)):
            if cap:
                q = [o + i * c + j for j in range(c)]
                if (i == 0) != flip: q = q[::-1]
                s.f.append(q); s.m.append(mat if cap is True else cap)
    def ring(s, cx, cy, zt, zb, w, n, N, zc=None):
        a = np.linspace(0, 2 * np.pi, N, endpoint=False) + np.pi / N
        ca, sa = np.cos(a), np.sin(a); zc = (zt + zb) / 2 if zc is None else zc
        x = cx + w * np.sign(ca) * np.abs(ca) ** (2 / n); z = zc + np.where(sa > 0, zt - zc, zc - zb) * np.sign(sa) * np.abs(sa) ** (2 / n)
        return np.stack([x, np.full(N, cy), z], 1)
    def loft(s, st, mat=0, cx=0, N=40, R=70, mouth=None, matf=None, rake=0, cxs=None, cap1=True, zcf=None):
        """st: (y, w, ztop, zbot, n) dari hidung (y besar) ke ekor"""
        st = np.array(st, float); y = -st[:, 0]; f = [PchipInterpolator(y, st[:, k]) for k in range(1, 5)]
        t = np.linspace(0, 1, R); yy = y[0] + (y[-1] - y[0]) * (t if mouth else t ** 1.35 if st[0, 1] < .1 else t)
        fc = PchipInterpolator(y, cxs) if cxs is not None else (lambda q: cx)
        rows = []
        for q in yy:
            w, zt, zb, n = [float(g(q)) for g in f]; rg = s.ring(float(fc(q)), -q, zt, zb, w, n, N)
            if rake: k = max(0, 1 - (q - yy[0]) / 1.6); rg[:, 1] += rake * k * (rg[:, 2] - zb)
            rows.append(rg)
        rows = np.array(rows); s.grid(rows, mat, cap0=not mouth, cap1=cap1, matf=matf, flip=True)
        if mouth:
            c0 = rows[0].mean(0); inn = []
            for d, k in ((0, 1), (.03, .93), (.35, .86), (mouth, .74)):
                g = c0 + (rows[0] - c0) * [k, 1, k]; g[:, 1] -= d; inn.append(g)
            inn[1][:, 1] += .06
            s.grid(inn[:2], M['frame'], flip=False); s.grid(inn[1:], M['dark'], flip=False, cap1=M['dark'])
        return rows
    def panel(s, rl, rt, tl, tt, th=.045, nrm=(0, 0, 1), mat=0, nc=14, ns=9, thtip=None, bow=None):
        """sayap: titik LE/TE akar & ujung"""
        rl, rt, tl, tt, nrm = [np.array(q, float) for q in (rl, rt, tl, tt, nrm)]; nrm /= np.linalg.norm(nrm)
        c = (1 - np.cos(np.linspace(0, np.pi, nc))) / 2
        t = 5 * (.2969 * np.sqrt(c) - .126 * c - .3516 * c ** 2 + .2843 * c ** 3 - .1036 * c ** 4); t[-1] = .012
        rows = []
        for i, u in enumerate(np.concatenate([np.linspace(0, .985, ns), [1.0]])):
            le = rl + (tl - rl) * u; te = rt + (tt - rt) * u
            if bow is not None: le = le + np.array(bow) * 4 * u * (1 - u)
            ch = np.linalg.norm(te - le); k = (th + ((thtip or th * .8) - th) * u) * ch * (1 if i < ns else .15)
            P = le + (te - le) * c[:, None]
            rows.append(np.concatenate([P + nrm * (t * k)[:, None], (P - nrm * (t * k)[:, None])[::-1][1:-1]]))
        rows = np.array(rows); side = np.dot(np.cross(tl - rl, rt - rl), nrm)
        s.grid(rows, mat, flip=side < 0, cap1=True)
    def rev(s, prof, c, mat, N=24, axis='y', petals=0, matf=None, flip=False, cap0=False, cap1=False):
        """benda putar: prof [(y, r)]"""
        a = np.linspace(0, 2 * np.pi, N, endpoint=False); rows = []
        for y, r in prof:
            rr = r * (1 + (petals and .018 * np.sign(np.sin(a * petals)))); rows.append(np.stack([c[0] + rr * np.cos(a), np.full(N, c[1] + y), c[2] + rr * np.sin(a)], 1))
        s.grid(rows, mat, flip=not flip, cap0=cap0, cap1=cap1, matf=matf)
    def ell(s, c, r, mat, n=12):
        t = np.linspace(.02, np.pi - .02, n); s.rev([(math.cos(q) , math.sin(q)) for q in t], (0, 0, 0), mat, N=n * 2, cap0=True, cap1=True)
        k = n * n * 2
        for i in range(len(s.v) - k, len(s.v)): v = s.v[i]; s.v[i] = (c[0] + v[0] * r[0], c[1] + v[1] * r[1], c[2] + v[2] * r[2])
    def box(s, c, h, mat):
        x, y, z = h; P = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        o = len(s.v); s.v += [tuple(np.array(c) + p) for p in P]
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): s.f.append([o + i for i in q]); s.m.append(mat)
    def nozzle(s, x, y, z, r, L):
        s.rev([(0, r * 1.02), (-.12 * L, r * 1.04), (-.14 * L, r), (-.5 * L, r * .95), (-L, r * .72)], (x, y, z), M['metal'], N=36, petals=12)
        s.rev([(-L, r * .72), (-L * .98, r * .66), (-.55 * L, r * .74), (.1 * L, r * .7)], (x, y, z), M['dark'], N=36, petals=12, flip=False)
        s.rev([(-.2 * L, r * .72), (-.22 * L, .02)], (x, y, z), M['glow'], N=24)
        for q in (.25, .5): s.rev([(-.28 * L, r * (q + .04)), (-.28 * L - .06, r * q), (-.28 * L, r * (q - .04))], (x, y, z), M['metal'], N=24)
    def canopy(s, y0, y1, w, zb, peak, pk=.42, seat=True):
        t = np.linspace(0, 1, 26); rows = []; fr = []; N = 17
        e = lambda u: (np.where(u < pk, np.sin(np.pi / 2 * np.clip(u / pk, 0, 1)) ** .75, np.cos(np.pi / 2 * np.clip((u - pk) / (1 - pk), 0, 1)) ** .8))
        for u in t:
            h = float(e(u)); a = np.linspace(0, np.pi, N); ww = w * (.18 + .82 * h ** .55); hh = (peak - zb) * h + .015
            rows.append(np.stack([ww * np.cos(a), np.full(N, y0 + (y1 - y0) * u), zb + hh * np.sin(a) ** .85], 1))
        rows = np.array(rows); s.grid(rows, M['glass'], closed=False, flip=True)
        k = 9; c = rows[k:k + 2].copy(); mid = c.mean((0, 1)); out = (c - [0, 0, zb]) * [1.012, 1, 1.012] + [0, 0, zb]; s.grid(out, M['frame'], closed=False, flip=True)
        for sd in (0, -1):
            rail = rows[:, sd]; s.grid(np.stack([rail + [0, 0, -.05], rail + [np.sign(rail[5, 0]) * .02, 0, .045]], 1), M['frame'], closed=False, flip=sd == 0)
        ys = y0 + (y1 - y0) * .5; sc = (peak - zb)
        s.box((0, ys - .28, zb + .30 * sc), (w * .42, .10, sc * .42), M['cockpit']); s.box((0, ys - .24, zb + .74 * sc), (w * .26, .09, sc * .09), M['accent'])
        s.ell((0, ys + .02, zb + .22 * sc), (w * .48, .2, sc * .36), M['pilot']); s.ell((0, ys + .04, zb + .63 * sc), (w * .30, .21, sc * .23), M['white'])
        s.ell((0, ys + .12, zb + .63 * sc), (w * .25, .16, sc * .15), M['dark']); s.box((0, ys + .95, zb + .22 * sc), (w * .6, .28, sc * .2), M['cockpit'])
        s.box((0, ys + .78, zb + .55 * sc), (w * .2, .015, sc * .13), M['glass'])
    def rod(s, p, q, r, mat, N=8, r2=None):
        p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); a = np.linspace(0, 2 * np.pi, N, endpoint=False)
        s.grid([[c + (u * math.cos(t) + v * math.sin(t)) * k for t in a] for c, k in ((p, r), (q, r2 or r))], mat, cap0=True, cap1=True, flip=False)
    def wheel(s, c, r, w, mat=None, hub=None):
        a = np.linspace(0, 2 * np.pi, 22, endpoint=False); mat = M['dark'] if mat is None else mat
        for m, pr in ((mat, [(-.5, .55), (-.5, .85), (-.3, 1), (.3, 1), (.5, .85), (.5, .55)]), (M['metal'] if hub is None else hub, [(-.42, .02), (-.42, .56), (.42, .56), (.42, .02)])): s.grid([[(c[0] + w * x, c[1] + r * k * math.cos(t), c[2] + r * k * math.sin(t)) for t in a] for x, k in pr], m, flip=False)
    def pilot(s, y, z, k=1.):
        s.ell((0, y, z), (.2 * k, .16 * k, .28 * k), M['pilot']); s.ell((0, y + .02, z + .36 * k), (.145 * k, .165 * k, .165 * k), M['accent']); s.ell((0, y + .11 * k, z + .37 * k), (.12 * k, .1 * k, .08 * k), M['dark'])

def mesh(b, name):
    me = bpy.data.meshes.new(name); me.from_pydata(b.v, [], b.f); me.update()
    for n in MATS: me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
    me.polygons.foreach_set('material_index', b.m); me.polygons.foreach_set('use_smooth', [True] * len(b.f))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.validate(); me.set_sharp_from_angle(angle=math.radians(38)); return o

def both(f):
    for sx in (1, -1): f(sx)

# ================= JET =================
def f16():
    b = B(); cp = (5.1, 1.5)
    ck = lambda c: M['cockpit'] if cp[1] + 1.3 < c[1] < cp[0] - .5 and c[2] > .4 and abs(c[0]) < .43 else 0
    b.loft([(7.5, .015, .02, -.02, 2), (7.0, .17, .15, -.2, 2), (6.2, .37, .31, -.38, 2), (5.2, .52, .47, -.5, 2.1), (4.4, .6, .56, -.56, 2.2), (3.0, .66, .62, -.6, 2.3), (1.6, .76, .86, -.64, 2.2), (.3, .92, .98, -.68, 2.1), (-2, 1.02, .86, -.76, 2.2), (-4.5, .8, .72, -.72, 2.1), (-5.95, .62, .6, -.62, 2)], matf=ck, R=90)
    b.canopy(*cp, .54, .42, 1.28, .40)
    b.loft([(3.15, .74, -.55, -1.36, 3), (2, .8, -.45, -1.38, 2.8), (0, .84, -.3, -1.3, 2.5), (-2.4, .8, -.3, -1.0, 2.3), (-4.4, .55, -.3, -.74, 2.2)], mouth=1.5, R=40, rake=.25)
    b.nozzle(0, -5.95, 0, .6, 1.2)
    def s(q):
        b.panel((q * .45, 4.3, .12), (q * .45, -1.2, .12), (q * 1.35, 1.35, .05), (q * 1.35, -1.2, .05), .035, bow=(q * .0, -.55, 0))
        b.panel((q * .7, 1.75, .05), (q * .7, -3.3, .05), (q * 4.65, -1.9, .03), (q * 4.65, -3.15, .03), .045)
        b.panel((q * .55, -1.0, 0), (q * .55, -6.35, 0), (q * 1.12, -2.2, -.02), (q * 1.12, -6.45, -.02), .075)
        b.panel((q * 1.0, -4.25, -.04), (q * 1.0, -6.75, -.04), (q * 2.85, -5.95, -.3), (q * 2.85, -6.95, -.3), .04)
        b.panel((q * .55, -3.2, -.6), (q * .55, -4.8, -.6), (q * .95, -3.8, -1.35), (q * .95, -4.7, -1.35), .05, nrm=(1, 0, q * .5))
        b.rev([(1.0, .02), (.85, .055), (-1.2, .055), (-1.25, .02)], (q * 4.72, -2.35, .03), 0, N=10, cap0=True, cap1=True)
    both(s)
    b.panel((0, -1.4, .8), (0, -6.2, .55), (0, -2.9, 1.35), (0, -6.25, 1.35), .055, nrm=(1, 0, 0)); b.panel((0, -2.85, 1.3), (0, -6.2, 1.3), (0, -5.15, 3.45), (0, -6.55, 3.45), .055, nrm=(1, 0, 0))
    b.box((0, -6.35, 1.2), (.09, .3, .13), 0)
    return b, dict(len=15, muzzle=[[-.62, 3.0, .35]], nozzle=[[0, -7.1, 0, .44]], tip=[4.72, -2.4, .03], tipRail=1, pyl=[[1.95, -1.6, -.16], [3.05, -2.0, -.14], [3.95, -2.3, -.1]], belly=[0, -.6, -1.36], cheek=[.8, 2.3, -1.15], cock=[0, 3.4, 1.0], fin=[0, -5.3, 2.6], nose=[.52, 5.0, .1])
def su35():
    b = B(); cp = (8.35, 4.4)
    ck = lambda c: M['cockpit'] if cp[1] + 1.5 < c[1] < cp[0] - .6 and c[2] > .5 and abs(c[0]) < .5 else 0
    b.loft([(11.0, .015, -.4, -.44, 2), (10.2, .32, -.12, -.76, 2), (9.0, .6, .22, -1.02, 2), (7.5, .78, .52, -1.1, 2.1), (6, .86, .72, -1.08, 2.2), (4.3, .96, 1.08, -1.0, 2.2), (2, 1.25, 1.08, -.75, 2.1), (0, 1.5, .9, -.5, 2.1), (-3, 1.3, .62, -.38, 2.1), (-6, .85, .45, -.32, 2.1), (-9, .42, .32, -.3, 2), (-10.9, .16, .14, -.14, 2)], matf=ck, R=96)
    b.canopy(*cp, .64, .5, 1.52, .42)
    def s(q):
        b.loft([(2.9, .7, -.22, -1.72, 6), (1.5, .76, -.1, -1.75, 5), (-1, .78, .1, -1.6, 3.4), (-4, .76, .3, -1.2, 2.4), (-7, .74, .42, -1.02, 2), (-8.7, .7, .38, -.98, 2)], cxs=[q * 1.5] * 6, mouth=2, R=44, rake=.35)
        b.nozzle(q * 1.5, -8.7, -.3, .7, 1.6)
        b.panel((q * .6, 7.0, .1), (q * .6, -6, .1), (q * 1.7, 3.3, .1), (q * 1.7, -6, .1), .028, bow=(0, -.5, 0)); b.panel((q * 1.68, 3.35, .1), (q * 1.68, -7.3, .1), (q * 2.75, 1.2, .08), (q * 2.75, -7.3, .08), .03, bow=(0, -.12, 0))
        b.panel((q * 2.3, 1.75, .08), (q * 2.3, -5.4, .08), (q * 7.35, -2.85, .0), (q * 7.35, -5.15, .0), .042)
        b.panel((q * 2.0, -4.5, .05), (q * 2.0, -9.4, .05), (q * 2.95, -5.2, .02), (q * 2.95, -9.6, .02), .05)
        b.panel((q * 2.8, -6.7, 0), (q * 2.8, -10.0, 0), (q * 4.95, -8.95, -.02), (q * 4.95, -10.6, -.02), .04)
        b.panel((q * 2.4, -4.3, .1), (q * 2.4, -8.6, .1), (q * 2.45, -7.2, 4.15), (q * 2.45, -9.15, 4.15), .045, nrm=(1, 0, 0)); b.panel((q * 2.5, -5.8, 0), (q * 2.5, -8.0, 0), (q * 2.6, -6.9, -1.25), (q * 2.6, -8.1, -1.25), .045, nrm=(1, 0, 0))
        b.rev([(1.2, .02), (1.0, .07), (-1.5, .07), (-1.6, .02)], (q * 7.42, -3.6, 0), 0, N=10, cap0=True, cap1=True)
    both(s); b.ell((0, 8.55, .52), (.13, .16, .15), M['dark']); b.rev([(0, .035), (1.0, .01)][::-1], (0, 10.95, -.42), M['metal'], N=8)
    return b, dict(len=21.9, muzzle=[[1.05, 5.6, .35]], nozzle=[[1.5, -10.2, -.3, .52], [-1.5, -10.2, -.3, .52]], tip=[7.42, -3.7, 0], tipRail=1, pyl=[[3.3, -1.7, -.22], [4.6, -2.4, -.18], [5.9, -3.2, -.13]], belly=[0, -1, -.62], cheek=[1.5, .3, -1.82], cock=[0, 6.6, 1.15], fin=[2.45, -7.6, 3.2], nose=[.74, 7.6, -.2])
def rafale():
    b = B(); cp = (5.55, 2.1)
    ck = lambda c: M['cockpit'] if cp[1] + 1.25 < c[1] < cp[0] - .5 and c[2] > .4 and abs(c[0]) < .45 else 0
    b.loft([(7.65, .015, -.1, -.14, 2), (7.1, .19, .1, -.32, 2), (6.2, .4, .3, -.52, 2), (5, .56, .48, -.66, 2.1), (3.6, .68, .62, -.74, 2.2), (2.1, .86, 1.0, -.8, 2.2), (0, 1.16, 1.06, -.9, 2.3), (-3, 1.24, .9, -.88, 2.5), (-5.2, 1.1, .7, -.72, 2.6), (-6.3, 1.02, .56, -.56, 2.6)], matf=ck, R=90)
    b.canopy(*cp, .55, .42, 1.36, .40)
    def s(q):
        b.loft([(2.75, .42, .02, -.98, 3), (1.6, .5, .1, -1.02, 2.8), (0, .52, .15, -1.02, 2.5), (-2.4, .4, .1, -.9, 2.3), (-3.6, .2, 0, -.7, 2)], cxs=[q * .92, q * .95, q * .95, q * .9, q * .85], mouth=1.4, R=36, rake=.12)
        b.nozzle(q * .54, -6.2, 0, .5, 1.25)
        b.panel((q * .8, 2.2, -.12), (q * .8, -5.7, -.12), (q * 1.5, .75, -.12), (q * 1.5, -5.7, -.12), .03); b.panel((q * 1.1, 1.3, -.12), (q * 1.1, -5.6, -.12), (q * 5.2, -4.1, -.2), (q * 5.2, -5.75, -.2), .036)
        b.panel((q * .8, 3.05, .55), (q * .8, 1.35, .55), (q * 2.55, 1.05, .62), (q * 2.55, .55, .62), .045)
        b.rev([(1.0, .02), (.85, .055), (-1.0, .055), (-1.05, .02)], (q * 5.28, -4.8, -.2), 0, N=10, cap0=True, cap1=True)
    both(s); b.panel((0, -1.0, .9), (0, -6.5, .5), (0, -2.6, 1.4), (0, -6.4, 1.4), .05, nrm=(1, 0, 0)); b.panel((0, -2.55, 1.35), (0, -6.35, 1.35), (0, -5.3, 3.9), (0, -6.7, 3.9), .05, nrm=(1, 0, 0)); b.box((0, -5.9, 3.5), (.1, .6, .1), 0)
    b.rev([(1.5, .02), (1.45, .06), (1.2, .05), (0, .055), (-.2, .02)], (.36, 5.2, .52), 0, N=10, cap0=True)
    return b, dict(len=15.3, muzzle=[[1.3, 1.6, -.6]], nozzle=[[.54, -7.4, 0, .36], [-.54, -7.4, 0, .36]], tip=[5.28, -4.8, -.2], tipRail=1, pyl=[[2.2, -2.2, -.34], [3.2, -3.1, -.32], [4.1, -3.8, -.3]], belly=[0, -1.4, -.92], cheek=[.95, 1.0, -1.06], cock=[0, 4.0, 1.0], fin=[0, -5.4, 2.9], nose=[.54, 5.0, 0])
def f22():
    b = B(); cp = (7.3, 3.3)
    ck = lambda c: M['cockpit'] if cp[1] + 1.6 < c[1] < cp[0] - .6 and c[2] > .5 and abs(c[0]) < .5 else 0
    b.loft([(9.45, .015, -.02, -.06, 1.7), (8.7, .34, .16, -.34, 1.7), (7.4, .74, .46, -.6, 1.75), (5.8, 1.02, .64, -.78, 1.8), (4, 1.25, .82, -.9, 1.9), (2.4, 1.6, 1.08, -.98, 2.1), (0, 2.1, 1.06, -1.02, 2.5), (-3, 2.15, .86, -1.0, 2.8), (-5.4, 1.75, .62, -.8, 2.9), (-7, 1.3, .42, -.5, 3)], matf=ck, R=90)
    b.canopy(*cp, .6, .52, 1.52, .40)
    def s(q):
        b.loft([(3.7, .56, .42, -.86, 5), (2.4, .66, .62, -.95, 4.5), (.5, .75, .7, -1.0, 4), (-2, .6, .6, -.95, 3.4), (-4, .3, .4, -.7, 3)], cxs=[q * 1.62, q * 1.66, q * 1.62, q * 1.5, q * 1.3], mouth=1.8, R=36, rake=-.35)
        # nosel datar 2D
        b.loft([(-6.0, .64, .46, -.56, 6), (-7.2, .62, .4, -.5, 8), (-8.5, .56, .2, -.3, 8)], M['metal'], cxs=[q * .74] * 3, R=10, cap1=False)
        c0 = np.array([q * .74, -8.5, -.05]); rg = b.ring(q * .74, -8.5, .2, -.3, .56, 8, 40); inn = []
        for d, k in ((0, 1), (.02, .9), (1.2, 1.25)): g = c0 + (rg - c0) * [min(k, 1), 1, k]; g[:, 1] += d; inn.append(g)
        b.grid(inn, M['dark'], cap1=M['glow'])
        b.panel((q * 1.6, 2.6, .05), (q * 1.6, -5.4, .05), (q * 2.2, 1.75, .04), (q * 2.2, -5.4, .04), .05); b.panel((q * 1.9, 2.0, .04), (q * 1.9, -5.35, .04), (q * 6.75, -2.6, -.12), (q * 6.75, -4.05, -.12), .036)
        b.panel((q * 1.2, -4.5, -.05), (q * 1.2, -8.0, -.05), (q * 2.2, -4.7, -.05), (q * 2.2, -8.2, -.05), .07)
        b.panel((q * 2.0, -5.3, -.05), (q * 2.0, -8.5, -.05), (q * 4.5, -7.7, -.08), (q * 4.5, -9.1, -.08), .036)
        b.panel((q * 1.95, -2.9, .4), (q * 1.95, -7.3, .3), (q * 3.4, -5.2, 3.3), (q * 3.4, -6.85, 3.3), .042, nrm=(1, 0, -q * .5))
    both(s)
    return b, dict(len=18.9, muzzle=[[1.5, 3.0, .75]], nozzle=[[.74, -8.4, -.05, .4], [-.74, -8.4, -.05, .4]], tip=[6.75, -3.3, -.12], tipRail=0, pyl=[[2.9, -1.3, -.3], [4.0, -2.0, -.26], [5.1, -2.7, -.2]], belly=[0, -.6, -1.05], cheek=[1.62, 1.6, -1.02], cock=[0, 5.4, 1.15], fin=[3.05, -5.9, 2.6], nose=[.82, 6.6, .1])

# ---- baling-baling & serang darat ----
def p51():
    b = B(); cp = (1.35, -1.35); ck = lambda c: M['cockpit'] if cp[1] + .7 < c[1] < cp[0] - .35 and c[2] > .5 and abs(c[0]) < .33 else M['accent'] if c[1] > 3.55 else 0
    b.loft([(4.5, .37, .31, -.45, 2), (3.9, .43, .42, -.58, 2.2), (2.6, .48, .54, -.74, 2.4), (1.3, .5, .62, -.8, 2.3), (-.4, .5, .72, -.84, 2.2), (-2.0, .4, .52, -.72, 2.1), (-3.6, .23, .34, -.3, 2), (-4.95, .06, .2, .02, 2)], matf=ck, R=74)
    b.rev([(.78, .01), (.7, .1), (.52, .2), (.28, .31), (0, .385)], (0, 4.52, -.07), M['accent'], N=26); b.canopy(*cp, .42, .6, 1.2, .36)
    b.loft([(.5, .3, -.74, -1.16, 3), (-.4, .34, -.7, -1.24, 2.8), (-1.6, .3, -.6, -1.1, 2.5), (-2.9, .12, -.45, -.66, 2)], mouth=.7, R=26, N=28)
    for i in range(6):
        for q in (-1, 1): b.rod((q * .43, 3.75 - i * .24, .2), (q * .53, 3.62 - i * .24, .2), .055, M['dark'], r2=.05)
    def s(q):
        b.panel((q * .3, 2.0, -.55), (q * .3, -1.3, -.55), (q * 1.3, 1.45, -.46), (q * 1.3, -1.15, -.46), .15, thtip=.14); b.panel((q * 1.3, 1.45, -.46), (q * 1.3, -1.15, -.46), (q * 5.6, .62, -.08), (q * 5.6, -.72, -.08), .14, thtip=.1)
        b.panel((q * .15, -3.35, .22), (q * .15, -4.75, .22), (q * 2.0, -3.75, .24), (q * 2.0, -4.6, .24), .09)
        for k in range(3): b.rod((q * (1.95 + k * .18), .9, -.36 + k * .015), (q * (1.95 + k * .18), 1.62 - k * .08, -.36 + k * .015), .035, M['dark'])
    both(s); b.panel((0, -2.2, .45), (0, -4.2, .3), (0, -3.6, .75), (0, -4.3, .75), .05, nrm=(1, 0, 0)); b.panel((0, -3.3, .3), (0, -5.0, .1), (0, -4.25, 1.75), (0, -5.05, 1.75), .09, nrm=(1, 0, 0))
    return b, dict(len=9.9, prop=[[0, 4.72, -.07, 1.72]], blades=4, muzzle=[[2.1, 1.7, -.36], [-2.1, 1.7, -.36]], nozzle=[[0, -4.9, .1, .16]], tip=[5.62, -.1, -.08], tipRail=0, pyl=[[2.7, .2, -.5], [3.4, .1, -.42], [4.2, 0, -.34]], belly=[0, .6, -.86], cheek=[1.6, .2, -.62], cock=[0, .1, .95], fin=[0, -4.4, 1.3], nose=[.49, 2.6, -.1], cft=[.3, -.2, .42])
def tucano():
    b = B(); cp = (2.75, -1.75); ck = lambda c: M['cockpit'] if cp[1] + 1.1 < c[1] < cp[0] - .5 and c[2] > .5 and abs(c[0]) < .36 else 0
    b.loft([(5.3, .3, .24, -.36, 2), (4.6, .38, .38, -.56, 2.1), (3.4, .46, .52, -.7, 2.2), (2.2, .5, .62, -.76, 2.3), (.4, .5, .72, -.78, 2.3), (-1.6, .48, .74, -.72, 2.2), (-3.2, .32, .5, -.46, 2.1), (-5.4, .1, .28, -.02, 2)], matf=ck, R=80)
    b.rev([(.85, .01), (.76, .09), (.5, .2), (.22, .29), (0, .33)], (0, 5.3, -.06), M['frame'], N=26)
    t = np.linspace(0, 1, 34); rows = []   # kanopi tandem dua undak
    for u in t:
        y = cp[0] + (cp[1] - cp[0]) * u; h = min(1, (u / .2) ** .6) * min(1, ((1 - u) / .3) ** .7); hh = .5 * h * (1 + .22 * (1 / (1 + math.exp(-(u - .46) * 22)))) + .012; a = np.linspace(0, np.pi, 17); ww = .43 * (.2 + .8 * h ** .6); rows.append(np.stack([ww * np.cos(a), np.full(17, y), .6 + hh * np.sin(a) ** .85], 1))
    rows = np.array(rows); b.grid(rows, M['glass'], closed=False, flip=True)
    for k in (7, 15, 25): b.grid((rows[k:k + 2] - [0, 0, .6]) * [1.015, 1, 1.02] + [0, 0, .6], M['frame'], closed=False, flip=True)
    for sd in (0, -1): b.grid(np.stack([rows[:, sd] + [0, 0, -.05], rows[:, sd] + [np.sign(rows[9, sd, 0]) * .02, 0, .045]], 1), M['frame'], closed=False, flip=sd == 0)
    b.pilot(1.25, .72); b.pilot(-.35, .84); b.box((0, 1.0, .85), (.2, .07, .3), M['cockpit']); b.box((0, -.62, .97), (.2, .07, .32), M['cockpit']); b.box((0, 1.85, .72), (.3, .22, .1), M['cockpit']); b.box((0, .3, .86), (.28, .2, .12), M['cockpit'])
    for q in (-1, 1): b.rod((q * .36, 4.35, .02), (q * .52, 4.0, -.02), .1, M['dark'], N=12, r2=.09)
    b.loft([(4.75, .2, -.5, -.76, 3), (3.8, .24, -.55, -.86, 3), (2.6, .1, -.6, -.76, 2)], mouth=.5, R=18, N=22)
    def s(q):
        b.panel((q * .35, 1.55, -.55), (q * .35, -1.05, -.55), (q * 5.5, .72, -.05), (q * 5.5, -.55, -.05), .14, thtip=.11); b.panel((q * .1, -4.0, .28), (q * .1, -5.35, .28), (q * 2.3, -4.45, .3), (q * 2.3, -5.25, .3), .09)
        b.rod((q * 1.7, 1.0, -.42), (q * 1.7, 1.75, -.42), .04, M['dark']); b.rev([(.6, .02), (.4, .06), (-.6, .05), (-.7, .01)], (q * 5.52, .1, -.04), 0, N=10, cap0=True, cap1=True)
    both(s); b.panel((0, -2.6, .62), (0, -5.0, .3), (0, -4.2, .85), (0, -5.1, .85), .05, nrm=(1, 0, 0)); b.panel((0, -3.95, .3), (0, -5.7, .1), (0, -5.0, 2.15), (0, -5.85, 2.15), .09, nrm=(1, 0, 0))
    return b, dict(len=11.8, prop=[[0, 5.52, -.06, 1.35]], blades=5, muzzle=[[1.7, 1.8, -.42], [-1.7, 1.8, -.42]], nozzle=[[0, -5.4, .1, .16]], tip=[5.55, .1, -.05], tipRail=0, pyl=[[2.2, .2, -.5], [3.1, .1, -.42], [4.0, .05, -.34]], belly=[0, .4, -.8], cheek=[1.2, .4, -.62], cock=[0, 1.3, 1.0], fin=[0, -5.2, 1.6], nose=[.47, 3.2, 0], cft=[.3, -.4, .4])
def biplane():
    b = B(); ck = lambda c: M['cockpit'] if -.75 < c[1] < .1 and c[2] > .3 and abs(c[0]) < .27 else 0
    b.loft([(2.35, .44, .44, -.48, 2), (1.8, .47, .5, -.52, 2.2), (.6, .45, .5, -.52, 2.6), (-.4, .4, .48, -.5, 2.6), (-2, .26, .32, -.32, 2.4), (-3.7, .06, .16, -.06, 2)], matf=ck, R=60)
    b.rev([(.0, .3), (.06, .47), (0, .55), (-.2, .58), (-.75, .56), (-.8, .5)], (0, 2.75, 0), M['accent'], N=34); b.rev([(-.05, .5), (-.12, .02)], (0, 2.75, 0), M['dark'], N=30)
    for i in range(9): a = i * 2 * math.pi / 9; b.rod((.14 * math.cos(a), 2.68, .14 * math.sin(a)), (.42 * math.cos(a), 2.68, .42 * math.sin(a)), .075, M['metal'], N=8, r2=.085)
    b.rev([(.34, .01), (.3, .07), (.1, .12), (0, .13)], (0, 2.72, 0), M['metal'], N=18)
    b.pilot(-.3, .52, .95); b.rev([(.05, .3), (0, .33), (-.05, .3)], (0, -.32, .47), M['cockpit'], N=4); b.grid([[(x, .22 - .1 * (1 - abs(x) * 2), .46) for x in np.linspace(-.24, .24, 7)], [(x * .8, .1 - .1 * (1 - abs(x) * 2), .76) for x in np.linspace(-.24, .24, 7)]], M['glass'], closed=False)
    for q in (-1, 1): b.rod((q * .14, .1, .55), (q * .14, 1.35, .57), .035, M['dark'])
    W = lambda y, z, sp, d: [b.panel((q * .0, y + .72, z), (q * .0, y - .68, z), (q * sp * .82, y + .72, z + d * .82), (q * sp * .82, y - .68, z + d * .82), .09) or b.panel((q * sp * .82, y + .72, z + d * .82), (q * sp * .82, y - .68, z + d * .82), (q * sp, y + .3, z + d), (q * sp, y - .62, z + d), .09, thtip=.05) for q in (-1, 1)]
    W(1.05, 1.42, 4.35, .12); W(.45, -.42, 4.1, .3)
    for q in (-1, 1):
        for x in (1.35, 3.3): z0, z1 = -.42 + .3 * x / 4.1, 1.42 + .12 * x / 4.35; [b.rod((q * x, .45 + dy, z0), (q * x, 1.05 + dy, z1), .035, M['frame'], N=8) for dy in (.42, -.42)]
        b.rod((q * 1.35, .9, -.3), (q * 3.3, 1.1, 1.5), .008, M['metal'], N=5); b.rod((q * 1.35, 1.1, 1.45), (q * 3.3, .9, -.18), .008, M['metal'], N=5); b.rod((q * .4, .9, -.42), (q * 1.35, 1.1, 1.45), .008, M['metal'], N=5)
        [b.rod((q * .3, y, .42), (q * .52, y + .35, 1.42), .03, M['frame']) for y in (1.1, .3)]
        b.rod((q * .3, 1.3, -.42), (q * .82, 1.15, -1.18), .035, M['frame']); b.rod((q * .3, .5, -.42), (q * .82, 1.05, -1.18), .035, M['frame']); b.wheel((q * .92, 1.1, -1.2), .36, .13, None, M['accent'])
        b.panel((q * .05, -2.75, .14), (q * .05, -3.95, .14), (q * 1.35, -3.05, .16), (q * 1.35, -3.9, .16), .05)
    b.rod((-.9, 1.1, -1.2), (.9, 1.1, -1.2), .03, M['metal']); b.panel((0, -2.9, .1), (0, -4.1, .05), (0, -3.5, .95), (0, -4.15, .8), .05, nrm=(1, 0, 0)); b.rod((0, -3.4, -.1), (0, -3.75, -.42), .035, M['metal'])
    return b, dict(len=7.2, prop=[[0, 2.9, 0, 1.28]], blades=2, muzzle=[[.14, 1.45, .57], [-.14, 1.45, .57]], nozzle=[[0, -3.9, .05, .12]], tip=[4.36, .85, 1.52], tipRail=0, pyl=[[1.6, .35, -.42], [2.4, .35, -.36], [3.1, .35, -.3]], belly=[0, .2, -.54], cheek=[.75, .4, -.42], cock=[0, -.1, 1.05], fin=[0, -3.7, .65], nose=[.46, 1.4, 0], cft=[.2, -.8, .18])
def a10():
    b = B(); cp = (6.25, 3.0); ck = lambda c: M['cockpit'] if cp[1] + 1.1 < c[1] < cp[0] - .5 and c[2] > .5 and abs(c[0]) < .46 else 0
    b.loft([(7.95, .18, .0, -.42, 2), (7.5, .42, .2, -.68, 2), (6.5, .6, .46, -.86, 2.2), (5, .7, .72, -.95, 2.4), (3, .74, .92, -.98, 2.6), (0, .74, .86, -.95, 2.7), (-3, .66, .8, -.72, 2.6), (-6, .4, .6, -.2, 2.4), (-8.2, .12, .4, .1, 2)], matf=ck, R=84); b.canopy(*cp, .62, .58, 1.62, .4)
    b.rev([(1.0, .05), (.98, .14), (0, .16)], (.0, 7.45, -.5), M['metal'], N=20, cap0=True)
    for i in range(7): a = i * 2 * math.pi / 7; b.rod((.09 * math.cos(a), 7.6, -.5 + .09 * math.sin(a)), (.09 * math.cos(a), 8.75, -.5 + .09 * math.sin(a)), .032, M['dark'], N=8)
    def s(q):
        b.panel((q * .5, 1.9, -.55), (q * .5, -1.35, -.55), (q * 3.4, 1.9, -.55), (q * 3.4, -1.35, -.55), .15); b.panel((q * 3.4, 1.9, -.55), (q * 3.4, -1.35, -.55), (q * 8.6, 1.0, .1), (q * 8.6, -1.1, .1), .14, thtip=.11); b.panel((q * 8.6, 1.0, .1), (q * 8.6, -1.1, .1), (q * 8.85, .5, -.3), (q * 8.85, -1.1, -.3), .1)
        b.rev([(-.1, .62), (.05, .72), (-.1, .8), (-.8, .86), (-1.9, .82), (-2.9, .66)], (q * 1.42, -2.3, 1.45), 0, N=34); b.rev([(-.1, .62), (-.6, .6), (-.62, .2), (-.25, .02)], (q * 1.42, -2.3, 1.45), M['dark'], N=30); b.rev([(-2.9, .66), (-2.95, .6), (-2.4, .56), (-2.42, .3)], (q * 1.42, -2.3, 1.45), M['metal'], N=30); b.rev([(-2.0, .42), (-3.2, .26), (-3.22, .02)], (q * 1.42, -2.3, 1.45), M['glow'], N=24)
        b.panel((q * .5, -2.6, .75), (q * .5, -4.6, .75), (q * 1.0, -2.7, 1.2), (q * 1.0, -4.6, 1.2), .2, nrm=(-q * .7, 0, .7))
        b.loft([(1.9, .1, -.5, -.9, 2.4), (1.2, .3, -.45, -1.12, 2.6), (-.6, .32, -.45, -1.15, 2.6), (-2.2, .08, -.5, -.8, 2.2)], cx=q * 2.7, R=20, N=22); b.wheel((q * 2.7, .5, -1.1), .34, .2)
        b.panel((q * .1, -6.6, .3), (q * .1, -8.3, .3), (q * 2.85, -6.6, .3), (q * 2.85, -8.3, .3), .1); b.panel((q * 2.88, -5.9, .2), (q * 2.88, -8.2, .2), (q * 2.88, -6.8, 2.35), (q * 2.88, -8.35, 2.35), .08, nrm=(1, 0, 0)); b.panel((q * 2.88, -6.0, .22), (q * 2.88, -8.2, .22), (q * 2.88, -6.7, -.5), (q * 2.88, -8.1, -.5), .08, nrm=(1, 0, 0))
    both(s)
    return b, dict(len=16.4, muzzle=[[0, 8.9, -.5]], nozzle=[[1.42, -5.4, 1.45, .3], [-1.42, -5.4, 1.45, .3]], tip=[8.85, -.4, -.1], tipRail=0, pyl=[[3.7, .1, -.75], [5.0, .1, -.56], [6.4, .1, -.38]], belly=[0, .2, -1.0], cheek=[1.6, .3, -.74], cock=[0, 4.6, 1.2], fin=[2.9, -7.6, 1.6], nose=[.7, 5.0, 0], cft=[.36, -.8, .5])
def p38():
    b = B(); cp = (1.6, -.95); ck = lambda c: M['cockpit'] if cp[1] + .7 < c[1] < cp[0] - .3 and c[2] > .4 and abs(c[0]) < .36 else 0
    b.loft([(4.0, .04, -.1, -.2, 2), (3.6, .26, .14, -.42, 2), (2.6, .46, .4, -.62, 2.1), (1.2, .52, .55, -.7, 2.2), (-.4, .5, .6, -.62, 2.2), (-1.8, .3, .34, -.34, 2), (-2.5, .05, .06, -.06, 2)], matf=ck, R=60); b.canopy(*cp, .46, .52, 1.22, .42)
    for x, z in ((-.12, -.02), (.12, -.02), (-.05, .1), (.05, .1)): b.rod((x, 3.4, z - .1), (x, 4.35, z - .1), .032, M['dark'])
    def s(q):
        X = 2.45; b.loft([(3.3, .33, .26, -.42, 2), (2.7, .4, .36, -.56, 2.1), (1.2, .44, .4, -.62, 2.3), (-.8, .38, .4, -.5, 2.2), (-2.4, .3, .26, -.3, 2.1), (-5.6, .12, .2, -.1, 2)], cx=q * X, R=52, N=30, matf=lambda c: M['accent'] if c[1] > 2.95 else 0)
        b.rev([(.7, .01), (.6, .11), (.35, .24), (0, .34)], (q * X, 3.32, -.08), M['accent'], N=24)
        for d in (-1, 1): b.loft([(-1.0, .1, .16, -.26, 3), (-1.6, .17, .2, -.32, 3), (-2.8, .05, .1, -.16, 2)], cx=q * X + d * .4, mouth=.4, R=14, N=18)
        b.ell((q * X, .2, .42), (.17, .26, .08), M['metal'])
        b.panel((q * .3, 1.3, -.12), (q * .3, -1.35, -.12), (q * X, 1.2, -.1), (q * X, -1.2, -.1), .15); b.panel((q * X, 1.2, -.1), (q * X, -1.2, -.1), (q * 7.7, .3, .3), (q * 7.7, -.6, .3), .14, thtip=.1)
        b.panel((0, -4.7, .12), (0, -5.75, .12), (q * X, -4.7, .12), (q * X, -5.75, .12), .08); b.panel((q * X, -4.75, .12), (q * X, -5.75, .12), (q * (X + .95), -4.95, .12), (q * (X + .95), -5.65, .12), .08)
        b.panel((q * X, -4.4, .1), (q * X, -5.9, .1), (q * X, -4.95, 1.15), (q * X, -5.85, 1.0), .08, nrm=(1, 0, 0)); b.panel((q * X, -4.4, .1), (q * X, -5.9, .1), (q * X, -4.95, -.75), (q * X, -5.8, -.65), .08, nrm=(1, 0, 0))
    both(s)
    return b, dict(len=10.6, prop=[[2.45, 3.5, -.08, 1.62], [-2.45, 3.5, -.08, 1.62]], blades=3, muzzle=[[.1, 4.4, -.05], [-.1, 4.4, -.05]], nozzle=[[2.45, -5.7, .05, .14], [-2.45, -5.7, .05, .14]], tip=[7.7, -.1, .3], tipRail=0, pyl=[[1.35, .2, -.36], [3.6, .1, -.24], [4.7, 0, -.16]], belly=[0, .2, -.7], cheek=[.95, .3, -.36], cock=[0, .4, .95], fin=[2.45, -5.4, .7], nose=[.44, 2.6, -.1], cft=[.26, -.5, .35])
def apache():
    b = B(); b.loft([(6.6, .2, .0, -.5, 2.4), (6.2, .34, .12, -.62, 2.8), (5.2, .44, .24, -.78, 3), (3.6, .5, .5, -.9, 3), (1.6, .56, .95, -.95, 3), (0, .62, 1.0, -.95, 3), (-1.8, .56, .92, -.7, 2.8), (-3.4, .32, .7, -.1, 2.4), (-6.4, .2, .5, .06, 2.2), (-7.6, .14, .5, .2, 2)], R=80, matf=lambda c: M['cockpit'] if 1.9 < c[1] < 5.0 and c[2] > .2 and abs(c[0]) < .36 else 0)
    # kanopi bersegi dua undak
    P = [(5.55, .05, .22), (5.05, .52, .3), (4.05, .78, .4), (3.7, .8, .42), (3.35, 1.16, .44), (2.3, 1.34, .46), (1.6, 1.02, .4)]; base = [.16, .22, .36, .42, .5, .72, .92]
    rows = [[(w * 1.12, y, zb), (w * 1.1, y, zb + (z - zb) * .55), (w * .62, y, z), (-w * .62, y, z), (-w * 1.1, y, zb + (z - zb) * .55), (-w * 1.12, y, zb)] for (y, z, w), zb in zip(P, base)]; b.grid(rows, M['glass'], closed=False, flip=True)
    for r in rows: [b.rod(r[i], r[i + 1], .022, M['frame'], N=6) for i in range(5)]
    for i in range(6): [b.rod(rows[i][j], rows[i + 1][j], .022, M['frame'], N=6) for j in range(6)]
    b.pilot(4.2, .3, .95); b.pilot(2.55, .72, .95); b.box((0, 3.95, .4), (.2, .06, .28), M['cockpit']); b.box((0, 2.25, .85), (.2, .06, .3), M['cockpit'])
    b.rev([(.34, .06), (.3, .2), (0, .24), (-.3, .2)], (0, 6.75, -.28), M['frame'], N=18, cap0=True, cap1=True); b.ell((0, 7.0, -.3), (.13, .1, .13), M['glass']); b.ell((0, 6.55, .06), (.16, .2, .14), M['frame'])
    b.box((0, 4.3, -1.0), (.14, .3, .14), M['frame']); b.rod((0, 4.4, -1.08), (0, 6.15, -1.08), .045, M['dark']); b.rod((0, 5.95, -1.08), (0, 6.2, -1.08), .07, M['dark'])
    b.loft([(1.2, .2, 1.45, .9, 3), (.4, .34, 1.62, .9, 3), (-1, .32, 1.55, .85, 3), (-2.4, .1, 1.05, .8, 2)], R=18, N=22); b.rod((0, -.1, 1.5), (0, -.1, 2.1), .11, M['metal'], N=14); b.rev([(.2, .02), (.16, .3), (-.16, .3), (-.2, .02)], (0, -.1, 2.02), M['metal'], N=16)
    def s(q):
        b.loft([(1.7, .2, .9, .34, 3.2), (.9, .34, 1.0, .22, 3.2), (-.8, .34, .95, .2, 3), (-2.0, .24, .85, .34, 2.6)], cx=q * .92, mouth=.5, R=24, N=26); b.rev([(0, .25), (-.35, .24), (-.36, .03)], (q * .95, -1.95, .6), M['dark'], N=18)
        b.panel((q * .5, .9, -.2), (q * .5, -.45, -.2), (q * 2.7, .75, -.3), (q * 2.7, -.35, -.3), .14); b.panel((q * .1, -6.6, .28), (q * .1, -7.5, .28), (q * 1.6, -6.7, .28), (q * 1.6, -7.5, .28), .08)
        b.rod((q * .5, 1.9, -.7), (q * 1.0, 1.75, -1.55), .07, 0); b.rod((q * .55, .9, -.6), (q * 1.0, 1.7, -1.5), .05, 0); b.wheel((q * 1.1, 1.72, -1.62), .36, .2)
        b.loft([(4.6, .06, -.2, -.6, 3), (4.0, .16, -.12, -.72, 3.4), (1.6, .18, -.05, -.75, 3.4), (.9, .04, -.2, -.5, 2.4)], cx=q * .55, R=20, N=20)
    both(s); b.panel((0, -6.4, .4), (0, -7.8, .3), (0, -7.6, 2.3), (0, -8.35, 2.3), .12, nrm=(1, 0, 0)); b.rod((0, -7.2, .2), (0, -7.6, -.45), .045, M['frame']); b.wheel((0, -7.65, -.5), .2, .1); b.rod((0, -7.75, 1.75), (-.32, -7.75, 1.75), .07, M['metal'])
    return b, dict(len=15.2, rotor=[[0, -.1, 2.14, 5.7]], trotor=[[-.34, -7.75, 1.75, 1.15]], blades=4, muzzle=[[0, 6.3, -1.08]], nozzle=[[.95, -2.2, .6, .18], [-.95, -2.2, .6, .18]], tip=[2.75, .2, -.3], tipRail=1, pyl=[[1.45, .1, -.42], [2.2, .1, -.46]], belly=[0, .2, -.98], cheek=[.95, 2.6, -.7], cock=[0, 3.6, .95], fin=[0, -7.6, 1.5], nose=[.52, 3.2, -.1], cft=[.4, -2.2, .72])

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jets_baru.py')).read())

# ================= AKSESORIS =================
def fins4(b, y, r, sp, ch, mat, sweep=.5, rot=45, x=0, z=0):
    for k in range(4):
        a = math.radians(rot + 90 * k); d = np.array([math.cos(a), 0, math.sin(a)]); n = (-math.sin(a), 0, math.cos(a)); o = np.array([x, y, z])
        b.panel(o + d * r * .8, o + d * r * .8 + [0, -ch, 0], o + d * (r + sp) + [0, -ch * sweep, 0], o + d * (r + sp) + [0, -ch, 0], .05, nrm=n, mat=mat, nc=6, ns=2)
def og(L, r, nose, tail=0, n=9):
    p = [(L / 2 - nose * (1 - math.cos(t)), max(.004, r * math.sin(t))) for t in np.linspace(.03, math.pi / 2, n)]
    return p + [(-L / 2 + tail, r)] + ([(-L / 2 + tail * (1 - math.sin(t)), max(.01, r * math.cos(t))) for t in np.linspace(.1, 1.5, 7)] if tail else [(-L / 2, r * .92)])
def st_ir():
    b = B(); w, d = M['white'], M['dark']; b.rev(og(3.0, .065, .1), (0, 0, 0), w, N=16, cap1=d, matf=lambda c: d if c[1] > 1.36 else w); fins4(b, 1.25, .065, .16, .3, d); fins4(b, -1.0, .065, .25, .5, w, .55); b.rev([(.9, .067), (.8, .067)], (0, 0, 0), M['accent'], N=16); return b
def st_radar():
    b = B(); w = M['white']; b.rev(og(3.6, .09, .55), (0, 0, 0), w, N=18, cap1=M['dark'], matf=lambda c: M['frame'] if c[1] > 1.25 else w); fins4(b, .15, .09, .2, .5, w, .8); fins4(b, -1.4, .09, .22, .38, w, .6); b.rev([(1.0, .092), (.92, .092)], (0, 0, 0), M['accent'], N=18); return b
def st_tank():
    b = B(); b.rev(og(5.2, .33, 1.7, 1.9, 14), (0, 0, -.42), 0, N=26, cap0=True, cap1=True); b.panel((0, .8, -.02), (0, -1.0, -.02), (0, .7, -.2), (0, -1.0, -.2), .08, nrm=(1, 0, 0)); fins4(b, -1.7, .2, .28, .6, 0, .5, 0, 0, -.42); return b
def st_pod():   # pod pembidik
    b = B(); f = M['frame']; b.rev(og(2.4, .19, .2), (0, 0, -.3), 0, N=22, cap1=M['dark']); b.ell((0, 1.16, -.3), (.185, .2, .185), M['glass']); b.rev([(1.02, .197), (.9, .197)], (0, 0, -.3), f, N=22); b.rev([(-.3, .197), (-.38, .197)], (0, 0, -.3), f, N=22); b.box((0, 0, -.06), (.05, .5, .08), 0); return b
def st_ecm():
    b = B(); b.loft([(1.7, .06, -.24, -.36, 2.5), (1.45, .17, -.12, -.5, 3), (0, .19, -.1, -.52, 3.4), (-1.4, .18, -.12, -.5, 3.4), (-1.7, .1, -.2, -.42, 2.5)], N=24, R=24); b.box((0, 0, -.04), (.05, .6, .08), 0)
    for y in (1.0, .4, -.5, -1.1): b.box((0, y, -.53), (.09, .14, .02), M['dark'])
    return b
def st_smoke():
    b = B(); a = M['accent']; q = og(2.9, .075, .3); q = q[:-2] + [(y, .075) for y in np.arange(1.1, -1.4, -.1923)] + q[-1:]; b.rev(q, (0, 0, 0), a, N=16, cap1=M['dark'], matf=lambda c: M['white'] if (int((c[1] + 9) * 2.6) % 2) else a); fins4(b, -1.0, .075, .2, .42, a, .55); return b
def st_pylon():
    b = B(); b.panel((0, .75, .06), (0, -.75, .06), (0, .6, -.2), (0, -.7, -.2), .09, nrm=(1, 0, 0), ns=2); b.box((0, -.02, -.2), (.045, .75, .035), M['frame']); return b
def st_flare():
    b = B(); b.box((0, 0, 0), (.1, .22, .05), M['frame'])
    for i in range(6): b.rev([(0, .03), (-.02, .001)], (-.06 + .06 * (i % 3), .24, -.02 + .04 * (i // 3)), M['dark'], N=8)
    return b
def st_cft():   # tangki konformal
    b = B(); b.loft([(2.4, .04, .02, -.05, 2), (1.6, .3, .2, -.12, 2.1), (0, .42, .3, -.15, 2.3), (-2, .4, .26, -.15, 2.3), (-3.2, .1, .02, -.08, 2)], N=22, R=30); return b

def st_rocket():   # tabung roket
    b = B(); b.rev([(1.0, .2), (.96, .215), (-.95, .215), (-1.0, .19)], (0, 0, -.3), 0, N=26, cap1=M['dark']); b.rev([(1.0, .2), (.985, .02)], (0, 0, -.3), M['frame'], N=26); b.box((0, 0, -.06), (.05, .5, .06), 0)
    for i in range(7): a = i * math.pi / 3; r = .125 if i < 6 else 0; b.rev([(1.0, .042), (.9, .04)], (r * math.cos(a), .01, -.3 + r * math.sin(a)), M['metal'], N=12, flip=True); b.rev([(1.02, .004), (.93, .033)], (r * math.cos(a), .0, -.3 + r * math.sin(a)), M['accent'], N=10)
    return b
def st_bomb():
    b = B(); b.rev(og(2.0, .165, .8, .7, 14), (0, 0, -.26), M['frame'], N=24, cap1=True); fins4(b, -.62, .1, .16, .36, M['frame'], .4, 45, 0, -.26); b.rev([(.55, .168), (.5, .168)], (0, 0, -.26), M['accent'], N=24); b.box((0, 0, -.06), (.04, .4, .06), 0); return b
def st_gun():   # kanon tempel
    b = B(); b.rev([(1.3, .1), (1.25, .15), (.6, .2), (-.9, .2), (-1.4, .1)], (0, 0, -.3), 0, N=22, cap0=M['dark'], cap1=True); b.box((0, 0, -.06), (.05, .6, .06), 0)
    for i in range(3): a = i * 2.094; b.rod((.05 * math.cos(a), 1.25, -.3 + .05 * math.sin(a)), (.05 * math.cos(a), 1.85, -.3 + .05 * math.sin(a)), .026, M['dark'])
    return b
def st_lamp():   # lampu sorot tempel
    b = B(); b.rev([(.5, .16), (.4, .19), (0, .16), (-.5, .05)], (0, 0, -.24), M['frame'], N=20, cap1=True); b.rev([(.49, .155), (.47, .01)], (0, 0, -.24), M['glow'], N=20); b.box((0, 0, -.05), (.04, .2, .05), 0); return b

# ================= KOKPIT (mata pilot di titik nol, satuan meter) =================
def rbox(b, c, h, mat, r=.01, T=None):
    """kotak bersudut bulat (superelips) - panjang di sumbu y; T = putar terhadap x"""
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False) + np.pi / 20; e = lambda q: np.sign(q) * np.abs(q) ** .22; rows = []
    for y, k in ((-1, .0), (-1, 1 - r / min(h[0], h[2])), (-1 + r / h[1], 1), (1 - r / h[1], 1), (1, 1 - r / min(h[0], h[2])), (1, .0)): rows.append(np.stack([h[0] * k * e(np.cos(a)), np.full(20, y * h[1]), h[2] * k * e(np.sin(a))], 1))
    P = np.array(rows)
    if T: ca, sa = math.cos(T), math.sin(T); P = np.stack([P[..., 0], P[..., 1] * ca - P[..., 2] * sa, P[..., 1] * sa + P[..., 2] * ca], -1)
    b.grid(P + np.array(c), mat, flip=False)
def scr(b, c, w, h, tilt, cell, round_=False, sub=(0, 0, 1, 1)):
    """layar / jam: muka menghadap pilot (-y), miring tilt; cell = petak kanvas 3x2"""
    u = np.array([1., 0, 0]); v = np.array([0, math.sin(tilt), math.cos(tilt)]); c = np.array(c, float); o = len(b.v); n = 28 if round_ else 4
    P = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)] if round_ else [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    b.v += [tuple(c + u * x * w + v * y * h) for x, y in P]; b.f.append(list(range(o, o + n))); b.m.append(M['screen']); cx, cy = cell % 3, cell // 3; b.uv = getattr(b, 'uv', {}); b.uv[len(b.f) - 1] = [((cx + sub[0] + (x * .5 + .5) * (sub[2] - sub[0])) / 3, 1 - (cy + 1 - sub[1] - (y * .5 + .5) * (sub[3] - sub[1])) / 2) for x, y in P]
def arch(b, y, w, z0, h, r, mat, rake=0., n=26, p=.8):
    a = np.linspace(0, np.pi, n); P = [np.array((w * math.cos(t), y - rake * math.sin(t), z0 + h * math.sin(t) ** p)) for t in a]; rows = []
    for i, q in enumerate(P):
        d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); s_ = np.array([0, 1., 0]); k = np.cross(d, s_); rows.append([q + s_ * math.cos(t) * r * 1.5 + k * math.sin(t) * r for t in np.linspace(0, 2 * np.pi, 8, endpoint=False)])
    b.grid(rows, mat, cap0=True, cap1=True)
def konsol(b, seed):
    r = np.random.default_rng(seed); C, D, Mt, A, W = M['cockpit'], M['dark'], M['metal'], M['accent'], M['white']
    for q in (-1, 1):
        rbox(b, (q * .39, .2, -.56), (.105, .5, .1), C, .012); rbox(b, (q * .5, .2, -.36), (.02, .62, .16), C, .01)
        for y in np.arange(-.05, .6, .092):
            rbox(b, (q * .39, y, -.458), (.092, .04, .006), D, .003)
            for x in np.linspace(-.066, .066, 4):
                k = r.integers(0, 4); p = (q * .39 + x, y + r.uniform(-.014, .014))
                if k == 0: b.rod((*p, -.455), (*p, -.432), .011, C, 12, .009); b.rod((*p, -.432), (*p, -.4305), .006, W, 8)
                elif k == 1: b.rod((*p, -.455), (p[0], p[1] + .008, -.428), .0035, Mt, 7, .0045)
                elif k == 2: rbox(b, (*p, -.449), (.010, .010, .005), [A, W, C][int(r.integers(0, 3))], .002)
                else: b.rod((*p, -.455), (*p, -.440), .013, Mt, 12, .011)
    rbox(b, (0, .02, -.66), (.2, .24, .08), C, .03); b.grid([[(x, .76, z) for x in (-.6, .6)] for z in (-1, -.215)], D, closed=False); b.grid([[(x, y, -.72) for x in (-.6, .6)] for y in (-.4, .8)], D, closed=False)
def tongkat(b, x, y, thr=True):
    C, D, A, Mt = M['cockpit'], M['dark'], M['accent'], M['metal']
    b.rod((x, y + .05, -.62), (x, y, -.42), .012, Mt, 10); b.rev([(-.03, .03), (0, .034), (.03, .02)], (x, y + .05, -.6), D, N=14)
    for a, z, r_ in ((0, -.44, .019), (.004, -.41, .022), (.008, -.375, .02), (.014, -.345, .023), (.02, -.322, .025)): b.ell((x, y + a, z), (r_, r_ * 1.15, .026), D, 9)
    b.rod((x + .01, y - .004, -.31), (x + .012, y - .012, -.297), .006, A, 8); b.rod((x - .012, y - .002, -.31), (x - .014, y - .008, -.299), .005, M['white'], 8); rbox(b, (x, y + .05, -.355), (.006, .006, .014), A, .002)
    if thr:
        for q in (-.028, .028): rbox(b, (-.36 + q, .24, -.41), (.02, .035, .028), D, .012); b.rod((-.36 + q, .24, -.47), (-.36 + q, .24, -.42), .008, Mt, 8)
def kok_jet(heli=False):
    b = B(); C, D, F, Mt, G, A, W = M['cockpit'], M['dark'], M['frame'], M['metal'], M['glass'], M['accent'], M['white']; ti = .30
    rbox(b, (0, .69, -.40), (.36, .05, .2), C, .02, -ti)   # papan utama
    f = lambda z: .628 + (z + .40) * math.tan(ti)   # muka papan pada tinggi z
    for x, z, w, c in ((-.235, -.35, .088, 0), (.235, -.35, .088, 1), (0, -.44, .078, 2)):
        rbox(b, (x, f(z) + .004, z), (w + .02, .014, w + .02), D, .006, -ti); scr(b, (x, f(z) - .013, z), w, w, ti, c)
        for i in range(5):
            u = (-.8 + .4 * i) * w
            for dx, dz in ((u, w + .011), (u, -w - .011), (w + .011, u), (-w - .011, u)): rbox(b, (x + dx, f(z + dz) - .012, z + dz), (.0065, .005, .0045) if abs(dz) > abs(dx) else (.0045, .005, .0065), C, .002)
    rbox(b, (0, f(-.27) + .0, -.275), (.082, .02, .062), D, .008, -ti); scr(b, (0, f(-.25) - .022, -.237), .066, .018, ti, 3, sub=(0, .72, 1, 1))
    for i in range(12): x, z = -.05 + (i % 4) * .0333, -.272 - (i // 4) * .023; rbox(b, (x, f(z) - .021, z), (.0125, .005, .0085), [C, C, C, A][i % 4] if i // 4 == 2 else C, .002)
    for i, (x, z) in enumerate(((-.115, -.255), (.115, -.255), (-.115, -.5), (.115, -.5))): b.rod((x, f(z) - .004, z), (x, f(z) - .024, z), .011, C, 12, .009)
    # tudung silau
    n = 25; X = np.linspace(-1, 1, n); top = lambda x, y: -.155 + .035 * (1 - x * x) - .02 * max(0, y - .6)
    b.grid([[(x * .43, y - .05 * abs(x) ** 3, top(x, y) + dz) for x in X] for y, dz in ((.60, -.035), (.585, -.018), (.60, .0), (.68, .008), (.82, .0), (.98, -.04), (1.1, -.12))], C, closed=False, flip=False); b.grid([[(x * .43, .60 - .05 * abs(x) ** 3 + k * .12, top(x, .6) - .035 - k * .02) for x in X] for k in (0, 1)], D, closed=False, flip=False)
    # HUD
    rbox(b, (0, .70, -.115), (.085, .09, .03), D, .012); b.grid([[(x, .72, -.07 + .0) for x in (-.07, .07)], [(x, .82, .085) for x in (-.07, .07)]], G, closed=False)
    for q in (-1, 1): b.rod((q * .073, .715, -.09), (q * .073, .82, .088), .0045, F, 8)
    b.rod((-.073, .82, .088), (.073, .82, .088), .003, F, 8)
    konsol(b, 3); tongkat(b, 0 if heli else .0, .3)
    if heli:
        for x in (-.52, .52):
            b.rod((x, 1.0, -.26), (x * .82, .72, .44), .017, F, 8); b.rod((x * .82, .72, .44), (x * .82, -.4, .5), .02, F, 8); b.rod((x, 1.0, -.26), (x, -.4, -.2), .025, F, 8); b.rod((x, .1, -.22), (x * .82, .05, .48), .017, F, 8)
        b.rod((-.43, .72, .44), (.43, .72, .44), .02, F, 8); b.rod((-.43, .1, .49), (.43, .1, .49), .02, F, 8); b.rod((-.52, 1.0, -.26), (.52, 1.0, -.26), .02, F, 8)
        rbox(b, (.0, .76, .37), (.05, .015, .02), D, .006)
    else:
        arch(b, .74, .52, -.2, .60, .017, F, .16); arch(b, .72, .5, -.2, .585, .006, D, .16)
        for q in (-1, 1): b.grid([[(q * .52, y, -.2), (q * .5, y, -.17), (q * .47, y, -.2), (q * .47, y, -.26)] for y in (.95, .3, -.4)], F, closed=False, flip=q < 0)
        for q in (-1, 1): rbox(b, (q * .30, .70, .285), (.05, .012, .032), D, .01); b.grid([[(q * .30 - .043, .687, .26), (q * .30 + .043, .687, .26)], [(q * .30 - .043, .687, .31), (q * .30 + .043, .687, .31)]], Mt, closed=False)
    return b
def kok_prop():
    b = B(); C, D, F, Mt, G, A, W = M['cockpit'], M['dark'], M['frame'], M['metal'], M['glass'], M['accent'], M['white']; ti = .16
    rbox(b, (0, .66, -.38), (.37, .035, .2), C, .03, -ti); f = lambda z: .622 + (z + .38) * math.tan(ti)
    for i in range(6):
        x, z = (i % 3 - 1) * .165, (-.285, -.45)[i // 3]; y = f(z); b.rev([(.0, .078), (-.012, .078), (-.016, .072), (-.004, .068)], (x, y, z), Mt if i % 2 == 0 else F, N=30); scr(b, (x, y - .005, z), .069, .069, ti, i, True)
        [b.rod((x + .083 * math.cos(a), y - .001, z + .083 * math.sin(a)), (x + .083 * math.cos(a), y - .006, z + .083 * math.sin(a)), .0045, Mt, 6) for a in np.arange(.785, 6, 1.571)]
    for x, z in ((-.29, -.3), (.29, -.3), (-.29, -.38), (.29, -.38), (-.29, -.46), (.29, -.46)): b.rod((x, f(z), z), (x, f(z) - .02, z), .013, [A, Mt, W][int(abs(z * 100)) % 3], 12, .011)
    n = 21; X = np.linspace(-1, 1, n); b.grid([[(x * .41, y, -.15 - .035 * x * x + dz) for x in X] for y, dz in ((.56, -.03), (.545, -.015), (.56, 0), (.66, .006), (.8, -.01))], D, closed=False, flip=False)
    # hidung mesin
    b.grid([[(x, y, z) for x, z in [(w * math.cos(t), zt - h + h * math.sin(t) ** .8) for t in np.linspace(0, np.pi, 25)]] for y, w, zt, h in ((.78, .46, -.16, .32), (1.4, .44, -.18, .34), (2.3, .40, -.24, .36), (2.9, .34, -.30, .34), (3.0, .3, -.34, .3))], 0, closed=False, flip=True)
    for q in (-1, 1):
        for i in range(6): b.rod((q * .43, 1.5 + i * .2, -.31), (q * .50, 1.42 + i * .2, -.31), .035, D, 8)
    # bidikan reflektor
    rbox(b, (0, .6, -.115), (.04, .05, .03), D, .012); b.rod((0, .6, -.085), (0, .6, -.072), .03, Mt, 18); b.grid([[(x, .59, -.06) for x in (-.05, .05)], [(x, .67, .055) for x in (-.05, .05)]], G, closed=False)
    for q in (-1, 1): b.rod((q * .052, .585, -.07), (q * .052, .67, .058), .0035, Mt, 8)
    b.rod((0, 2.75, -.25), (0, 2.75, -.215), .006, A, 8, .004)
    konsol(b, 8); tongkat(b, 0, .3); arch(b, .80, .47, -.2, .50, .016, F, .22); arch(b, .16, .5, -.2, .66, .015, F, 0)
    for q in (-1, 1): b.rod((q * .24, .82, -.15), (q * .19, .60, .27), .011, F, 8); b.grid([[(q * .52, y, -.22), (q * .5, y, -.19), (q * .47, y, -.22), (q * .47, y, -.28)] for y in (.95, .3, -.4)], F, closed=False, flip=q < 0)
    return b

# ================= TEKSTUR PANEL =================
def skin_tex(name, L, hs, seed, extra):
    """3 lajur: atas | bawah | samping.  R=garis/kusam(perkalian), G=roughness, B=kotoran/jelaga"""
    S = 2048; r = np.random.default_rng(seed); W3 = S / 3; img = Image.new('L', (S * 2, S * 2), 255); d = ImageDraw.Draw(img); tone = Image.new('L', (S, S), 128); td = ImageDraw.Draw(tone); px = S / L
    riv = []
    def rec(x0, y0, x1, y1, dep):
        w, h = x1 - x0, y1 - y0
        if dep == 0 or (max(w, h) < 95) or (dep < 3 and r.random() < .16):
            td.rectangle([x0, y0, x1, y1], fill=int(np.clip(128 + r.normal(0, 7), 100, 156))); d.rectangle([x0 * 2, y0 * 2, x1 * 2, y1 * 2], outline=70, width=3)
            if min(w, h) > 26 and r.random() < .8:
                for t in np.arange(8, w - 4, 11): riv.append((x0 + t, y0 + 5)); riv.append((x0 + t, y1 - 5))
                for t in np.arange(8, h - 4, 11): riv.append((x0 + 5, y0 + t)); riv.append((x1 - 5, y0 + t))
            if min(w, h) > 50 and r.random() < .34:
                cx, cy = x0 + w * r.uniform(.3, .7), y0 + h * r.uniform(.3, .7); a, bb = r.uniform(9, 20, 2); d.rounded_rectangle([(cx - a) * 2, (cy - bb) * 2, (cx + a) * 2, (cy + bb) * 2], 7, outline=85, width=3)
            return
        if h > w * r.uniform(.7, 1.2): m = y0 + h * r.uniform(.35, .65); rec(x0, y0, x1, m, dep - 1); rec(x0, m, x1, y1, dep - 1)
        else: m = x0 + w * r.uniform(.35, .65); rec(x0, y0, m, y1, dep - 1); rec(m, y0, x1, y1, dep - 1)
    for k in range(3): rec(k * W3, 0, (k + 1) * W3 - 1, S - 1, 8)
    for kind, pts in extra:   # garis bidang kendali: (lajur, [(u meter, y meter)])
        P = [((kind * W3 + u / hs * W3) * 2, (L / 2 - y) * px * 2) for u, y in pts]; d.line(P, fill=25, width=7)
    for x, y in riv: d.ellipse([x * 2 - 2, y * 2 - 2, x * 2 + 2, y * 2 + 2], fill=165)
    ln = np.asarray(img.resize((S, S), Image.LANCZOS)).astype(float) / 255; tn = (np.asarray(tone).astype(float) - 128) / 128
    def nz(b, sx, sy, sd):
        f = np.fft.fftfreq(S) * S; fx, fy = np.meshgrid(f * sx, f * sy); q = np.sqrt(fx ** 2 + fy ** 2); q[0, 0] = 1; a = q ** (-b / 2); a[0, 0] = 0
        o = np.fft.ifft2(np.fft.fft2(np.random.default_rng(sd).standard_normal((S, S))) * a).real; return o / o.std()
    streak = nz(1.5, 1, 14, seed + 1); cloud = nz(2.2, 1, 1, seed + 2); fine = nz(.6, 1, 1, seed + 3)
    y = np.linspace(0, 1, S)[:, None]; import cv2
    dirt = cv2.GaussianBlur(1 - ln, (0, 0), 7, sigmaY=16) * 2.4
    R = ln * .55 + .45; R = R * (1 + tn * .5 + cloud * .022 + streak * .028 + fine * .01) * (1 - dirt * .22) * .86
    G = .46 + streak * .035 + cloud * .03 + dirt * .22 - tn * .3
    soot = np.clip((y - .80) / .2, 0, 1) ** 1.5 * (.5 + .22 * streak); Bc = np.clip(dirt * .55 + soot + np.clip(streak - 1, 0, 3) * .06, 0, 1)
    Image.fromarray((np.clip(np.stack([R, G, Bc], -1), 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{name}_skin.webp', quality=80, method=6)

def set_uv(o, L, hs, zl, zh):
    me = o.data; uv = me.uv_layers.new(name='UVMap'); n = len(me.loops); vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]
    U = np.empty((n, 2)); V = 1 - (L / 2 - co[:, 1]) / L; m = .004
    for p in me.polygons:
        s = slice(p.loop_start, p.loop_start + p.loop_total); nz = p.normal.z
        k, a = (0, np.abs(co[s, 0]) / hs) if nz > .55 else (1, np.abs(co[s, 0]) / hs) if nz < -.55 else (2, (co[s, 2] - zl) / (zh - zl))
        U[s, 0] = (k + np.clip(a, m, 1 - m)) / 3; U[s, 1] = V[s]
    uv.data.foreach_set('uv', U.ravel())

def ao(o, dist):
    """AO per-vertex lewat ray (hemisfer)"""
    from mathutils.bvhtree import BVHTree
    me = o.data; op = [p.vertices[:] for p in me.polygons if me.materials[p.material_index].name != 'glass']; bv = BVHTree.FromPolygons([v.co for v in me.vertices], op)
    r = np.random.default_rng(1); D = r.standard_normal((40, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; D = [Vector(q) for q in D]
    at = me.color_attributes.new('AO', 'BYTE_COLOR', 'POINT'); col = np.ones((len(me.vertices), 4), np.float32)
    for i, v in enumerate(me.vertices):
        n = v.normal; h = t = 0; p = v.co + n * .02
        for q in D:
            c = q.dot(n)
            if c < .08: continue
            t += c; hit = bv.ray_cast(p, q, dist)
            if hit[0] is not None: h += c * (1 - hit[3] / dist) ** .5
        a = 1 - .85 * h / max(t, .01); col[i, :3] = a
    at.data.foreach_set('color', col.ravel())

bpy.ops.wm.read_factory_settings(use_empty=True)
def export(o, path):
    bpy.ops.object.select_all(action='DESELECT')
    for q in (o if isinstance(o, list) else [o]): q.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_materials='EXPORT', export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_yup=True, export_apply=True)
ctl = {  # garis flap, aileron, kemudi
 'elang': [(k, l) for k in (0, 1) for l in ([(1.3, -2.45), (3.6, -2.65), (3.6, -3.4)], [(1.0, 1.1), (4.7, -2.15)], [(1.3, -2.45), (1.3, -3.4)])] + [(2, [(2.05, -5.5), (4.6, -6.05)])],
 'rajawali': [(k, l) for k in (0, 1) for l in ([(2.6, -4.2), (5.6, -4.3), (5.6, -5.6)], [(5.6, -4.3), (7.2, -4.4)], [(2.6, 1.0), (7.3, -3.2)])] + [(2, [(2.3, -7.6), (5.8, -8.55)])],
 'garuda': [(k, l) for k in (0, 1) for l in ([(1.5, -4.8), (5.1, -5.05)], [(3.2, -4.9), (3.2, -5.8)], [(1.4, .55), (5.1, -4.3)])] + [(2, [(2.2, -5.7), (5.0, -6.2)])],
 'siluman': [(k, l) for k in (0, 1) for l in ([(2.3, -4.1), (4.2, -3.9), (6.6, -3.5)], [(4.2, -3.9), (4.2, -4.9)], [(2.3, 1.2), (6.7, -2.9)])] + [(2, [(1.6, -6.2), (4.3, -6.2)])]}
ctl.update(cocor=[(k, l) for k in (0, 1) for l in ([(1.2, -.55), (3.1, -.45), (3.1, -1.0)], [(3.1, -.4), (5.4, -.4)])] + [(2, [(.6, -4.55), (2.2, -4.6)])], tukan=[(k, l) for k in (0, 1) for l in ([(1, -.55), (3, -.4), (3, -.9)], [(3, -.35), (5.3, -.25)])], capung=[(k, [(x, 1.7), (x, .4)]) for k in (0, 1) for x in np.arange(.5, 4.2, .45)], badak=[(k, l) for k in (0, 1) for l in ([(1, -.6), (4.6, -.6), (4.6, -1.3)], [(4.7, -.5), (8.4, -.4)])], kilat=[(k, l) for k in (0, 1) for l in ([(3, -.7), (4.8, -.6), (4.8, -1)], [(4.9, -.5), (7.5, -.25)])], belalang=[])
info = json.load(open(f'{OUT}/jets.json')) if ONLY and os.path.exists(f'{OUT}/jets.json') else {}; objs = []
for i, (nm, fn, hs, zl, zh, T) in enumerate([('elang', f16, 5, -1.5, 3.6, 1.35), ('rajawali', su35, 7.6, -2, 4.3, 1.68), ('garuda', rafale, 5.5, -1.2, 4, 1.4), ('siluman', f22, 6.9, -1.2, 3.5, 1.6), ('cocor', p51, 5.7, -1.4, 1.9, 1.2), ('tukan', tucano, 5.7, -1, 2.3, 1.28), ('capung', biplane, 4.5, -1.7, 1.7, 1.0), ('badak', a10, 9, -1.6, 2.6, 1.5), ('kilat', p38, 7.8, -1, 1.4, 1.22), ('belalang', apache, 3, -2.1, 2.5, 1.42), *BARU]):
    if ONLY and nm not in ONLY: continue
    b, inf = fn(); o = mesh(b, nm); L = inf['len'] + .1; set_uv(o, L, hs, zl, zh); ao(o, 2.2); k = T / inf['len']
    PREV and ONLY or skin_tex(nm, L, hs, 40 + i * 7, ctl.get(nm, [])); o.scale = (k,) * 3; export(o, f'{OUT}/{nm}.glb'); o.scale = (1, 1, 1)
    g = lambda p: [round(p[0] * k, 4), round(p[2] * k, 4), round(-p[1] * k, 4)] + [round(q * k, 4) for q in p[3:]]
    info[nm] = {a: (v if a in ('len', 'tipRail', 'blades') else [g(q) for q in v] if isinstance(v[0], list) else g(v)) for a, v in inf.items()}; info[nm].update(scale=round(k, 5), tris=sum(len(f) - 2 for f in b.f)); objs.append(o); print(nm, info[nm]['tris'])
json.dump(info, open(f'{OUT}/jets.json', 'w'), indent=1)
st = []
for nm, fn in dict(ir=st_ir, radar=st_radar, tank=st_tank, pod=st_pod, ecm=st_ecm, smoke=st_smoke, pylon=st_pylon, flare=st_flare, cft=st_cft, roket=st_rocket, bom=st_bomb, kanon=st_gun, sorot=st_lamp).items():
    o = mesh(fn(), nm); set_uv(o, 15, 5, -1, 1); st.append(o)
export(st, f'{OUT}/stores.glb')
al = []
for nm, fn in ALAT.items(): b = fn(); o = mesh(b, nm); set_uv(o, 30, 10, -1, 1); ao(o, 1.2); al.append(o); print('alat', nm, sum(len(f) - 2 for f in b.f))
export(al, f'{OUT}/alat.glb')
if '--alat' in sys.argv: sys.exit()
kk = []
for nm, fn in dict(jet=kok_jet, heli=lambda: kok_jet(True), prop=kok_prop).items():
    b = fn(); o = mesh(b, nm); set_uv(o, 4, 1, -1, 1); uv = o.data.uv_layers['UVMap'].data; ao(o, .3); kk.append(o); print('kokpit', nm, sum(len(f) - 2 for f in b.f))
    for i, q in b.uv.items():
        p = o.data.polygons[i]
        for j, l in enumerate(p.loop_indices): uv[l].uv = q[b.f[i].index(o.data.loops[l].vertex_index)]
export(kk, f'{OUT}/kokpit.glb')
if '--kokpit' in sys.argv:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1000, 560
    for n, c, r, me_ in (('skin', (.4, .1, .08), .4, 0), ('cockpit', (.07, .075, .08), .6, 0), ('metal', (.5, .5, .5), .35, 1), ('dark', (.015, .015, .017), .5, 0), ('white', (.8, .8, .8), .5, 0), ('frame', (.12, .13, .14), .5, 0), ('accent', (.6, .08, .05), .5, 0), ('screen', (.05, .4, .2), .3, 0), ('glass', (.7, .8, .8), .05, 0)):
        m = bpy.data.materials[n]; m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = r; p.inputs['Metallic'].default_value = me_
        if n == 'glass': p.inputs['Alpha'].default_value = .15
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .85, 1); l = bpy.data.lights.new('s', 'SUN'); l.energy = 3; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.6, .5, 0); bpy.context.collection.objects.link(lo)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.angle = math.radians(88); c.data.clip_start = .02; c.rotation_euler = (math.radians(84), 0, 0); bpy.context.collection.objects.link(c); sc.camera = c
    for o in kk:
        for q in [*kk, *st, *objs]: q.hide_render = q is not o
        sc.render.filepath = f'{OUT}/pv_{o.name}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()

if PREV:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1800, 1200
    def mt(n, col, rough=.5, met=0, em=0, tr=0):
        m = bpy.data.materials[n]; m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = met; p.inputs['Transmission Weight'].default_value = tr
        if em: p.inputs['Emission Color'].default_value = (1, .4, .1, 1); p.inputs['Emission Strength'].default_value = em
    mt('skin', (.33, .36, .4)); mt('cockpit', (.03, .03, .035)); mt('metal', (.25, .23, .21), .35, 1); mt('dark', (.012, .012, .014)); mt('glow', (1, .3, .1), em=3); mt('glass', (.7, .75, .8), .03, tr=1); mt('pilot', (.12, .15, .08)); mt('white', (.8, .8, .8)); mt('frame', (.12, .13, .14)); mt('accent', (.6, .08, .05))
    for i, o in enumerate(objs): o.location = ((i % 5) * 24 - 48, -(i // 5) * 26 + 24, 4); o.rotation_euler = (0, 0, math.radians(205))
    for i, o in enumerate(st): o.location = (-20 + i * 3.2, -44, 1.5); o.scale = (1.4,) * 3; o.rotation_euler = (0, 0, math.radians(215))
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.5)); sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .85, 1); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .6
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 3; l.angle = .05; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.7, .4, 0); bpy.context.collection.objects.link(lo)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.lens = 48; c.location = (0, -92, 66); bpy.context.collection.objects.link(c); sc.camera = c; c.rotation_euler = (Vector((0, -3, 0)) - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = PREV; bpy.ops.render.render(write_still=True)
