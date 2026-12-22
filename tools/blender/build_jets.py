"""Bangun 4 jet + aksesoris -> GLB.  python build_jets.py <out_dir> [preview.png]
Koordinat Blender: +Y hidung, +X kanan, +Z atas (glTF: hidung = -Z)."""
import bpy, sys, os, json, math, numpy as np
from mathutils import Vector
from scipy.interpolate import PchipInterpolator
from PIL import Image, ImageDraw
OUT = sys.argv[1]; PREV = sys.argv[2] if len(sys.argv) > 2 else None
os.makedirs(OUT, exist_ok=True)
MATS = ['skin', 'cockpit', 'metal', 'dark', 'glow', 'glass', 'pilot', 'white', 'frame', 'accent']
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
    Image.fromarray((np.clip(np.stack([R, G, Bc], -1), 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{name}_skin.webp', quality=88, method=6)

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
info = {}; objs = []
for i, (nm, fn, hs, zl, zh, T) in enumerate([('elang', f16, 5, -1.5, 3.6, 1.35), ('rajawali', su35, 7.6, -2, 4.3, 1.68), ('garuda', rafale, 5.5, -1.2, 4, 1.4), ('siluman', f22, 6.9, -1.2, 3.5, 1.6)]):
    b, inf = fn(); o = mesh(b, nm); L = inf['len'] + .1; set_uv(o, L, hs, zl, zh); ao(o, 2.2); k = T / inf['len']
    skin_tex(nm, L, hs, 40 + i * 7, ctl[nm]); o.scale = (k,) * 3; export(o, f'{OUT}/{nm}.glb'); o.scale = (1, 1, 1)
    g = lambda p: [round(p[0] * k, 4), round(p[2] * k, 4), round(-p[1] * k, 4)] + [round(q * k, 4) for q in p[3:]]
    info[nm] = {a: (v if a in ('len', 'tipRail') else [g(q) for q in v] if isinstance(v[0], list) else g(v)) for a, v in inf.items()}; info[nm].update(scale=round(k, 5), tris=sum(len(f) - 2 for f in b.f)); objs.append(o); print(nm, info[nm]['tris'])
json.dump(info, open(f'{OUT}/jets.json', 'w'), indent=1)
st = []
for nm, fn in dict(ir=st_ir, radar=st_radar, tank=st_tank, pod=st_pod, ecm=st_ecm, smoke=st_smoke, pylon=st_pylon, flare=st_flare, cft=st_cft).items():
    o = mesh(fn(), nm); set_uv(o, 15, 5, -1, 1); st.append(o)
export(st, f'{OUT}/stores.glb')

if PREV:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1800, 1200
    def mt(n, col, rough=.5, met=0, em=0, tr=0):
        m = bpy.data.materials[n]; m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = met; p.inputs['Transmission Weight'].default_value = tr
        if em: p.inputs['Emission Color'].default_value = (1, .4, .1, 1); p.inputs['Emission Strength'].default_value = em
    mt('skin', (.33, .36, .4)); mt('cockpit', (.03, .03, .035)); mt('metal', (.25, .23, .21), .35, 1); mt('dark', (.012, .012, .014)); mt('glow', (1, .3, .1), em=3); mt('glass', (.7, .75, .8), .03, tr=1); mt('pilot', (.12, .15, .08)); mt('white', (.8, .8, .8)); mt('frame', (.12, .13, .14)); mt('accent', (.6, .08, .05))
    for i, o in enumerate(objs): o.location = ((i % 2) * 19 - 9, -(i // 2) * 24 + 12, 2); o.rotation_euler = (0, 0, math.radians(205))
    for i, o in enumerate(st): o.location = (-14 + i * 3.4, -26, 1.5); o.scale = (1.4,) * 3; o.rotation_euler = (0, 0, math.radians(215))
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.5)); sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .85, 1); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .6
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 3; l.angle = .05; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.7, .4, 0); bpy.context.collection.objects.link(lo)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.lens = 48; c.location = (0, -62, 34); bpy.context.collection.objects.link(c); sc.camera = c; c.rotation_euler = (Vector((0, -3, 0)) - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = PREV; bpy.ops.render.render(write_still=True)
