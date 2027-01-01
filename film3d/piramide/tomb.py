"""The set and cast of "100 días atrapado en una pirámide": one long corridor with a door at its end (origin, x +-1.4, the door at
y = DOOR, the desert behind it), the chamber of the mummy (C) with its upright coffin, and a mummy who is cold."""

from __future__ import annotations

import math
import random

import bpy
import numpy as np
from mathutils import geometry as G
from mathutils.bvhtree import BVHTree

from film3d.bunker import room as R
from film3d.faro import tower as F
from film3d.isla import island as I
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P

V, FAR = K.V, R.FAR
W, HC, Y0, DOOR = 1.45, 3.5, -15.0, 4.0  # the corridor: half width, height, far end, the face of the door wall
DW, DH = 0.86, 2.62  # half width and height of the doorway
C = V((80, 0, 0))  # the chamber: back wall at y 2.6
COF = C + V((0, 1.95, 0.16))  # the coffin stands on a step; its floor
TORCH = [V((k * (W - 0.13), y, 2.02)) for y in (2.2, -1.6, -5.4, -9.2, -13.0) for k in (-1, 1)] + [C + V((k * 1.62, 2.35, 2.05)) for k in (-1, 1)]
CHEST = C + V((-1.22, 0.30, 0.0))  # where the blanket was
YOU = {**R.YOU, "top": "#2f6fd6", "trousers": "#6a5a3c", "shoes": "#5a3a26", "sole": "#2c1c14", "scarf": "#f2e6c8", "hand": 1.35}
MUM = {**R.SARGE, "name": "mum", "skin": "#efe3c6", "top": "#efe3c6", "trousers": "#e6d8b6", "shoes": "#e9dcbc", "sole": "#cbb98e", "hair": "#9a8058", "iris": "#e8a21c", "scarf": None, "stache": False, "beard": False, "belly": (0.235, 0.18), "hand": 1.35}


class Explorer(R.Soldier):
    """You: a straw-coloured explorer's hat instead of the helmet."""

    def _hair_dad(self, R_):
        super()._hair_dad(R_)
        for o in [*self.helmet.children, self.helmet]:
            bpy.data.objects.remove(o)
        m = P.cloth_mat("exphat", "#e2c48c", "knit")
        e = self.helmet = K.empty("exph", (0, 0.05 * R_, 0.46 * R_), self.hroot)
        e.rotation_euler = (math.radians(-10), 0, 0)
        K.lathe("exc", [(0, 0.92), (0.30, 0.93), (0.66, 0.80), (0.93, 0.45), (1.06, 0.06), (1.10, 0.0), (1.62, -0.10), (1.72, -0.06), (1.72, -0.11), (1.60, -0.16), (1.06, -0.07)], (0, 0, 0), m, e, scale=R_, seg=44)
        K.tube("exb", [(1.07 * R_ * math.cos(a), 1.07 * R_ * math.sin(a), 0.10 * R_) for a in [i * math.pi / 12 for i in range(24)]], 0.075 * R_, K.mat("exband", "#7a4526", 0.6), e, cyclic=True)


class Mummy(R.Soldier):
    """Plump, wrapped from head to toe, a loose end at the back of the head."""

    def _hair_dad(self, R_):
        n = self.c["name"]
        self.beards, self.helmet = [], None
        wrap = self.wrap = BL.stripes(P.cloth_mat("wrapm", "#f0e4c8", "knit"), "#d9c79c", "#f6ecd4", 1, "Z", "Object", 0.0)
        head = next(o for o in self.hroot.children if o.name.startswith(n + "_headm"))
        for o in list(self.hroot.children):
            if o.name.startswith((n + "_ear", n + "_nose")):
                bpy.data.objects.remove(o)
        bpy.context.view_layer.update()
        me = head.data
        bvh = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        #      z     half width  tilt x  tilt y
        for i, (z, hw, tx, ty) in enumerate(((1.0, 0.16, 20, 8), (0.86, 0.16, -8, -14), (0.66, 0.15, 4, 10), (0.74, 0.14, -22, -5), (0.50, 0.13, 22, 3), (-0.17, 0.115, -5, 6), (-0.24, 0.12, 9, -8), (-0.86, 0.15, 8, 6), (-0.98, 0.15, -6, -9), (-0.60, 0.13, 26, 0))):
            E_ = K.Euler((math.radians(tx), math.radians(ty), 0)).to_matrix()
            N = 48

            def q(u, v, z=z, hw=hw, E_=E_, i=i):
                a = 2 * math.pi * u
                c = V((0, 0.02 * R_, 0))
                d = E_ @ V((math.cos(a), math.sin(a), 0))
                o = c + V((0, 0, (z + hw * (2 * v - 1)) * R_))
                h = bvh.ray_cast(o + d * 3 * R_, -d)
                p = h[0] if h[0] is not None else o + d * 0.2 * R_
                return p + d * (0.030 + 0.010 * (i % 3) + 0.012 * math.sin(math.pi * v)) * R_

            K.sheet(n + "_wr", q, N, 4, wrap, self.hroot, thick=0.022 * R_)
        t = self.tail = K.empty(n + "_tail", (0.10 * R_, 0.98 * R_, 0.45 * R_), self.hroot)
        K.sheet(n + "_tl", lambda u, v: ((u - 0.5) * 0.26 * R_ + 0.12 * R_ * math.sin(5 * v), (0.10 + 1.9 * v) * R_, (0.15 * math.sin(7 * v) - 0.9 * v * v) * R_), 4, 20, wrap, t, thick=0.02 * R_)
        # sunglasses, for later
        g = self.glasses = K.empty(n + "_gl", (0, 0, 0), self.hroot)
        bk = K.mat("glassB", "#0c0c12", 0.08, coat=1.0)
        for k in (-1, 1):
            K.clay("gll", [("ball", (k * 0.36 * R_, -1.06 * R_, 0.13 * R_), (0.31 * R_, 0.06 * R_, 0.25 * R_))], bk, voxel=0.02 * R_, smooth_it=2, parent=g)
            K.tube("glt", [(k * 0.62 * R_, -1.0 * R_, 0.2 * R_), (k * 0.98 * R_, -0.65 * R_, 0.2 * R_), (k * 1.08 * R_, 0.0, 0.18 * R_)], 0.04 * R_, bk, g)
        K.tube("glb", [(-0.12 * R_, -1.08 * R_, 0.22 * R_), (0, -1.10 * R_, 0.25 * R_), (0.12 * R_, -1.08 * R_, 0.22 * R_)], 0.045 * R_, bk, g)

    def skin2(self):
        return K.mat("mumhand", "#f2e6ca", 0.8, sheen=0.3, bump=(40, 0.5))

    def dress(self):
        c, n = self.c, self.c["name"]
        for nm in ("_top", "_trousers", "_tro"):
            m = bpy.data.materials.get(n + nm)
            if m:
                BL.stripes(m, "#cdb988", "#f6ecd4", 15, "Z", "Object", 0.13)
        bx, by = c["belly"]
        z0 = c["hip"]
        for i, (z, s, ty) in enumerate(((0.02, 1.07, 0.10), (0.13, 1.10, -0.16), (0.24, 1.07, 0.20), (0.34, 1.00, -0.12), (0.42, 0.95, 0.16))):
            b = K.sheet(n + "_bd", lambda u, v, z=z, s=s, ty=ty, i=i: (s * bx * math.cos(2 * math.pi * u), 1.06 * s * by * math.sin(2 * math.pi * u), z0 + z + 0.085 * (v - 0.5) + ty * 0.3 * math.cos(2 * math.pi * u + i)), 48, 2, self.wrap, thick=0.012)
            self._apply(b)
            self._bind(b, ["hips", "chest"])


# ---------------------------------------------------------------- pieces


def shape(name, loops, mat, at, scale=1.0, rot=0.0, parent=None):
    """Flat paint on a wall that looks to -y: each loop a closed outline of (x, z)."""
    vs, fs = [], []
    c, s = math.cos(rot), math.sin(rot)
    for lp in loops:
        t = G.tessellate_polygon([[V((x, 0, z)) for x, z in lp]])
        o = len(vs)
        vs += [((x * c - z * s) * scale, 0, (x * s + z * c) * scale) for x, z in lp]
        fs += [tuple(o + q for q in f) for f in t]
    ob = BL.mesh(name, vs, fs, mat, smooth=False, parent=parent)
    ob.location = at
    return ob


def disc(x, z, r, rz=None, n=24, a0=0.0, a1=2 * math.pi):
    return [(x + r * math.cos(a), z + (rz or r) * math.sin(a)) for a in np.linspace(a0, a1, n, endpoint=a1 - a0 < 6.28)]


def curve(ps, n=6):
    """A closed Catmull-Rom line."""
    out = []
    for i in range(len(ps)):
        a, b, c, d = (V((*ps[(i + k) % len(ps)], 0)) for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n
            q = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            out.append((q.x, q.y))
    return out


CAT = [curve([(-0.20, 0), (-0.22, 0.25), (-0.10, 0.55), (-0.13, 0.72), (-0.12, 0.92), (-0.02, 0.83), (0.06, 0.92), (0.08, 0.72), (0.06, 0.56), (0.20, 0.3), (0.24, 0.0)]), curve([(0.18, 0.0), (0.36, 0.08), (0.36, 0.34), (0.30, 0.36), (0.29, 0.12), (0.18, 0.08)])]
MOUSE = [disc(0, 0.24, 0.24, 0.20), disc(-0.22, 0.40, 0.13), disc(-0.16, 0.53, 0.09), curve([(0.2, 0.12), (0.42, 0.10), (0.52, 0.32), (0.47, 0.32), (0.38, 0.15), (0.2, 0.18)])]
EYE = [[*disc(0, 0.0, 0.42, 0.22, 20, 0, math.pi), *disc(0, 0.0, 0.42, 0.20, 20, math.pi, 2 * math.pi)]]
WAVE = [[*[(-0.45 + 0.9 * i / 24, 0.07 * math.sin(i * 1.05) + z) for i in range(25)], *[(0.45 - 0.9 * i / 24, 0.07 * math.sin((24 - i) * 1.05) + z - 0.07) for i in range(25)]] for z in (0.16, 0.0, -0.16)]
TRI = [[(-0.42, 0), (0, 0.62), (0.42, 0)]]
SUN = [disc(0, 0, 0.20), *[[(0.27 * math.cos(a - 0.13), 0.27 * math.sin(a - 0.13)), (0.42 * math.cos(a), 0.42 * math.sin(a)), (0.27 * math.cos(a + 0.13), 0.27 * math.sin(a + 0.13))] for a in [i * math.pi / 5 for i in range(10)]]]
MAN = [disc(0, 1.0, 0.13), curve([(-0.16, 0.0), (-0.20, 0.5), (-0.17, 0.84), (0.17, 0.84), (0.20, 0.5), (0.16, 0.0)]), [(-0.18, 0.80), (-0.52, 0.72), (-0.52, 0.62), (-0.18, 0.66)]]
RUG = [[(-0.78, 0.12), (-0.78, 0.76), (-0.44, 0.76), (-0.44, 0.12)]]


def flame(name, parent, s=1.0):
    fl = []
    for i, (c, e, z, w) in enumerate((("#ff6a1a", 5, 0.42, 0.105), ("#ffa62e", 9, 0.31, 0.075), ("#ffe08a", 14, 0.19, 0.046))):
        g = F.quiet(K.glow(f"flameT{i}", c, e))
        q = K.empty("flame", (0, 0, 0.0), parent)
        K.lathe(name, [(0, z), (w * 0.22, z * 0.72), (w * 0.72, z * 0.36), (w * 0.9, z * 0.16), (w * 0.5, 0.0), (0, -0.02)], (0, 0, 0), g, q, seg=14, scale=s)
        fl.append(q)
    return fl


def torch(name, m, hand=False):
    """The flame sits at the origin."""
    e = K.empty(name, FAR)
    K.lathe("tch", [(0, -0.50), (0.020, -0.50), (0.026, -0.10), (0.045, -0.06), (0.062, -0.01), (0.060, 0.03), (0, 0.03)], (0, 0, 0), m["beam"], e, seg=20)
    K.tube("tcb", [(0.052 * math.cos(a), 0.052 * math.sin(a), -0.045 + 0.006 * a) for a in np.linspace(0, 12, 40)], 0.010, m["rope"], e)
    return e, flame("fl" + name, e, 1.15 if hand else 1.0)


def cushion(at, m, s=(0.5, 0.36, 0.16)):
    o = K.clay("cush", [("ball", (0, 0, 0), s)], m, voxel=0.03, smooth_it=3)
    o.location = at
    return o


def column(m, at):
    K.lathe("col", [(0.42, 0), (0.42, 0.18), (0.30, 0.22), (0.29, 0.6), (0.27, 2.45), (0.34, 2.62), (0.52, 2.95), (0.56, 3.0), (0.40, 3.04), (0.40, 3.5)], at, m["stone1"], seg=40)
    for z, c in ((0.50, "blue"), (0.62, "gold"), (0.74, "red"), (2.10, "red"), (2.22, "gold"), (2.34, "blue")):
        r = K.mix(0.29, 0.272, z / 2.45) + 0.008
        K.lathe("colb", [(r - 0.02, -0.05), (r, -0.045), (r, 0.045), (r - 0.02, 0.05)], at + V((0, 0, z)), m[c], seg=40)
    for i in range(10):  # petals
        a = 2 * math.pi * i / 10
        K.sheet("pet", lambda u, v, a=a: ((0.285 + 0.26 * v**2.2) * math.cos(a + (u - 0.5) * 0.55 * math.sin(math.pi * (0.25 + 0.72 * v)) * 1.1), (0.285 + 0.26 * v**2.2) * math.sin(a + (u - 0.5) * 0.55 * math.sin(math.pi * (0.25 + 0.72 * v)) * 1.1), 2.50 + 0.44 * v), 6, 8, m["blue" if i % 2 else "red"], thick=0.015).location = at


def cat(m, at, yaw=0.0, s=1.0):
    """A black stone cat with a gold collar."""
    e = K.empty("cat", at)
    e.rotation_euler, e.scale = (0, 0, math.radians(yaw)), (s, s, s)
    K.clay("catm", [("ball", (0, 0.10, 0.22), (0.19, 0.24, 0.22)), ("caps", (0, 0.04, 0.35), (0, -0.05, 0.70), 0.155, 0.10), ("ball", (0, -0.09, 0.84), (0.135, 0.135, 0.12)), ("ball", (0, -0.20, 0.80), (0.055, 0.06, 0.045)),
                    *[("caps", (k * 0.085, -0.10, 0.50), (k * 0.085, -0.16, 0.04), 0.06, 0.045) for k in (-1, 1)], *[("ball", (k * 0.085, -0.20, 0.03), (0.055, 0.08, 0.035)) for k in (-1, 1)],
                    *[("caps", (k * 0.08, -0.06, 0.92), (k * 0.11, -0.05, 1.07), 0.055, 0.012) for k in (-1, 1)], ("caps", (0.16, 0.24, 0.06), (0.24, -0.08, 0.05), 0.04, 0.03)], m["onyx"], voxel=0.014, smooth_it=3, parent=e)
    K.tube("catc", [(0.125 * math.cos(a), -0.045 + 0.125 * math.sin(a), 0.645 + 0.045 * math.sin(a)) for a in [i * math.pi / 10 for i in range(20)]], 0.028, m["gold"], e, cyclic=True)
    for k in (-1, 1):
        K.ball("cate", (0.030, 0.014, 0.022), (k * 0.055, -0.212, 0.865), m["gold"], e, rot=(0, k * 0.3, k * 0.25), seg=16)
    K.box("catb", (0.56, 0.70, 0.22), (0, 0.02, -0.11), m["stone2"], 0.03, e)
    return e


def hw(z):  # half width of the coffin at height z
    return float(np.interp(z, [0, 0.06, 0.5, 1.05, 1.45, 1.62, 1.72, 2.0, 2.22, 2.32], [0.58, 0.64, 0.74, 0.86, 0.90, 0.84, 0.62, 0.60, 0.44, 0.0]))


def hws(z):
    return sum(hw(z + d) for d in (-0.08, -0.04, 0, 0.04, 0.08)) / 5 if 0.05 < z < 2.24 else hw(z)


def coffin(m, r):
    """Upright and wide enough for two. Its door hangs from the left side (-x): rotate r['lid'] about z (negative opens it)."""
    o = COF
    zs = [*np.linspace(0, 2.24, 40), 2.28, 2.31, 2.32]
    Z = lambda v: float(np.interp(v, np.linspace(0, 1, len(zs)), zs))  # noqa: E731
    K.sheet("cfi", lambda u, v: ((2 * u - 1) * hws(Z(v)), 0.30 * (1 - abs(2 * u - 1) ** 5), Z(v)), 24, 42, m["lining"], thick=0.02, sub=0).location = o + V((0, 0.10, 0))
    pts = [(-hws(z), z) for z in zs] + [(hws(z), z) for z in zs[-2::-1]]
    for w, y0, y1, mt in ((0.07, -0.16, 0.42, "blue"), (0.055, -0.20, -0.14, "gold")):  # the sides and a gold rim
        vs, fs = [], []
        for i, (x, z) in enumerate(pts):
            d = V((pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0], 0, pts[min(i + 1, len(pts) - 1)][1] - pts[max(i - 1, 0)][1])).normalized()
            n = V((-d.z, 0, d.x))
            for q, y in ((0, y0), (w, y0), (w, y1), (0, y1)):
                vs.append((x + n.x * q, y, z + n.z * q))
            if i:
                a = 4 * (i - 1)
                fs += [(a + j, a + (j + 1) % 4, a + 4 + (j + 1) % 4, a + 4 + j) for j in range(4)]
        BL.mesh("cfs", vs, fs, m[mt], smooth=False).location = o
    K.box("cfb", (1.50, 0.66, 0.12), o + V((0, 0.10, -0.03)), m["gold"], 0.03)
    K.box("cfstep", (2.3, 1.25, 0.16), o + V((0, -0.05, -0.08)), m["stone2"], 0.03)
    # the door: a bulging shell with a sleeping golden face
    L = r["lid"] = K.empty("cflid", o + V((-0.90, -0.19, 0)))
    e = K.empty("cfl", (0.90, 0, 0), L)
    bulge = lambda x, z: -0.05 - 0.24 * math.sqrt(max(0, 1 - (x / max(hws(z), 0.05)) ** 2)) * min(1, (2.34 - z) / 0.35)  # noqa: E731
    K.sheet("cfd", lambda u, v: ((2 * u - 1) * hws(Z(v)), bulge((2 * u - 1) * hws(Z(v)), Z(v)), Z(v)), 30, 42, m["nemes"], e, thick=0.05, sub=0)
    K.box("cfback", (1.1, 0.03, 1.9), (0, -0.03, 1.02), m["lining"], 0.0, e)
    f = V((0, bulge(0, 1.84) - 0.02, 1.84))
    K.clay("cfface", [("ball", f, (0.23, 0.13, 0.27)), ("ball", f + V((0, -0.12, -0.02)), (0.030, 0.045, 0.060)), *[("ball", f + V((k * 0.245, 0.03, 0.0)), (0.035, 0.03, 0.07)) for k in (-1, 1)]], m["gold"], voxel=0.012, smooth_it=3, parent=e)
    for k in (-1, 1):  # closed eyes, a smile, two arms crossed on the chest
        K.tube("cfey", [f + V((k * 0.10 + 0.060 * math.cos(a), -0.126 + 0.05 * abs(math.cos(a)) * (k * math.cos(a) > 0), 0.045 + 0.030 * math.sin(a))) for a in np.linspace(math.pi, 2 * math.pi, 8)], 0.011, m["onyx"], e)
        K.tube("cfbr", [f + V((k * 0.10 + 0.075 * math.cos(a), -0.110 + 0.05 * abs(math.cos(a)) * (k * math.cos(a) > 0), 0.085 + 0.035 * math.sin(a))) for a in np.linspace(0, math.pi, 8)], 0.011, m["onyx"], e)
        K.clay("cfarm", [("caps", (k * 0.58, bulge(k * 0.58, 1.2) + 0.02, 1.18), (-k * 0.16, bulge(0.16, 1.34) - 0.01, 1.34), 0.085, 0.07), ("ball", (-k * 0.20, bulge(0.2, 1.35) - 0.03, 1.355), (0.085, 0.07, 0.08))], m["gold"], voxel=0.02, smooth_it=3, parent=e)
    K.tube("cfmo", [f + V((0.055 * math.cos(a), -0.118, -0.115 + 0.026 * math.sin(a))) for a in np.linspace(math.pi, 2 * math.pi, 8)], 0.010, m["onyx"], e)
    for z, c in ((0.98, "gold"), (0.90, "red"), (0.50, "gold"), (0.42, "red")):
        K.tube("cfbd", [(x, bulge(x, z) - 0.012, z) for x in np.linspace(-0.97, 0.97, 21) * hws(z)], 0.030, m[c], e)
    K.sheet("cfsun", lambda u, v: (0.55 * (2 * u - 1) * (0.3 + 0.7 * math.sin(math.pi * u)), bulge(0.55 * (2 * u - 1), 0.7) - 0.03, 0.70 + 0.10 * (2 * v - 1) * math.sin(math.pi * u)), 20, 3, m["gold"], e, thick=0.02)


def rugmat():
    """The little blanket: wide knitted stripes."""
    m = BL.stripes(P.cloth_mat("rugm", "#2fa39a", "knit"), "#1f9c98", "#ffd24a", 5.5, "Z", "Object", 0.62)
    return m


def blankets(r):
    m, fr = rugmat(), K.mat("fringe", "#fff1d2", 0.9, sheen=0.4)
    # folded
    a = r["fold"] = K.empty("rugf", FAR)
    for i in range(4):
        q = K.clay("rf", [("caps", (-0.20, y, 0), (0.20, y, 0), 0.045, 0.045) for y in (-0.15, -0.07, 0.0, 0.07, 0.15)], (m, m, m, m)[i], voxel=0.014, smooth_it=4, parent=a)
        q.location = (0, 0, 0.045 + 0.082 * i)
        q.scale = (1, 1, 0.95)
    # a cape: its neck at the origin, hanging 1.0 down the back of somebody who looks to -y
    def cape(name, ln, wd):
        e = K.empty(name, FAR)
        K.sheet(name + "m", lambda u, v: ((0.16 + (wd - 0.16) * min(1, 2.6 * v) ** 0.6 + 0.10 * v) * math.sin((2 * u - 1) * (2.05 - 0.55 * v)), 0.02 + (0.13 + 0.14 * min(1, 2.6 * v) ** 0.6 + 0.18 * v * v) * math.cos((2 * u - 1) * (2.05 - 0.55 * v)) + 0.018 * math.sin(16 * u) * v, 0.02 - 0.16 * min(1, 2.6 * v) ** 1.5 * abs(math.sin((2 * u - 1) * 1.5)) ** 1.5 - ln * v), 44, 20, m, e, thick=0.022)
        for i in range(19):
            u = (i + 0.5) / 19
            an = (2 * u - 1) * 1.5
            p = V(((wd + 0.10) * math.sin(an), 0.02 + 0.45 * math.cos(an), 0.02 - 0.16 * abs(math.sin((2 * u - 1) * 1.5)) ** 1.5 - ln))
            K.tube("frg", [p + V((0, 0, 0.02)), p + V((0.008 * (i % 3 - 1), 0.01, -0.075))], 0.011, fr, e, kind="POLY")
        return e

    r["cape"] = cape("capeY", 1.02, 0.30)
    r["capem"] = cape("capeM", 0.98, 0.36)
    # a bundle to hug
    h = r["hug"] = K.empty("rugh", FAR)
    K.clay("rh", [("ball", (0, 0, 0), (0.24, 0.13, 0.21)), ("ball", (-0.16, -0.01, 0.10), (0.11, 0.09, 0.12)), ("ball", (0.15, -0.02, 0.11), (0.12, 0.09, 0.11)), ("ball", (0.02, -0.05, -0.17), (0.17, 0.09, 0.10)), ("caps", (0.10, -0.04, -0.15), (0.16, -0.05, -0.42), 0.085, 0.05)], m, voxel=0.016, smooth_it=4, parent=h)
    # over two sleepers, hung between x -0.66 and 0.66, its top edge at the origin
    b = r["bed"] = K.empty("rugb", FAR)
    K.sheet("rb", lambda u, v: ((2 * u - 1) * (0.72 + 0.04 * v), -0.10 - 0.16 * max(0, math.sin(math.pi * (2 * u % 1.0))) ** 0.7 * (1 - 0.35 * v) + 0.02 * math.sin(20 * u) * v + 0.14 * abs(2 * u - 1) ** 6, 0.02 * math.sin(9 * u) - 1.02 * v - 0.03 * math.sin(4 * math.pi * u) * v), 44, 18, m, b, thick=0.03)
    K.tube("rbh", [((2 * u - 1) * 0.72, -0.12 - 0.16 * max(0, math.sin(math.pi * (2 * u % 1.0))) ** 0.7 + 0.14 * abs(2 * u - 1) ** 6, 0.02 * math.sin(9 * u)) for u in np.linspace(0, 1, 30)], 0.035, fr, b)


def pot(m, at, s=1.0, c="gold"):
    K.lathe("pot", [(0, 0), (0.12, 0), (0.15, 0.03), (0.24, 0.20), (0.25, 0.34), (0.16, 0.50), (0.10, 0.56), (0.15, 0.64), (0.13, 0.645), (0.08, 0.57), (0, 0.55)], at, m[c], seg=36, scale=s)


def corridor(m, r):
    door = (-DW, DW, -0.1, DH)
    BL.wall("dwall", BL.courses(-W - 0.3, W + 0.3, 0, HC + 0.1, 0.5, (0.7, 1.05), 3, (door,)), DOOR, 0.55, m["stone1"], seed=5, r=0.035)
    for k, sd in ((-1, -W), (1, W)):
        BL.wall("cw", BL.courses(Y0, DOOR, 0, HC, 0.58, (0.85, 1.35), 7 + k), 0, 0.4 * k, m["stone1"], seed=9 + k, side=sd, r=0.035)
    BL.wall("cend", BL.courses(-W, W, 0, HC, 0.58, (0.85, 1.35), 31), Y0 - 0.4, 0.4, m["stone1"], seed=3)
    for a, b in (((3.6, 20.6, 0.1), (0, -5.3, -0.07)), ((3.6, 20.6, 0.1), (0, -5.3, HC + 0.09)), ((3.6, 0.1, 4.0), (0, Y0 - 0.46, 1.8)), ((1.2, 0.1, 4.0), (-1.5, DOOR + 0.5, 1.8)), ((1.2, 0.1, 4.0), (1.5, DOOR + 0.5, 1.8))):
        K.box("back", a, b, m["floor"], 0.0)  # nothing black in the joints
    rng = random.Random(5)
    for i in range(20):
        y = Y0 + 0.5 + 1.0 * i
        K.box("cf", (1.44, 0.985, 0.2), (-0.73 + rng.uniform(-0.01, 0.01), y, -0.10 + rng.uniform(-0.008, 0.004)), m["floor"], 0.025)
        K.box("cf", (1.44, 0.985, 0.2), (0.73, y + 0.5, -0.10 + rng.uniform(-0.008, 0.004)), m["floor"], 0.025)
        K.box("cc", (3.4, 0.97, 0.3), (0, y, HC + 0.15 + rng.uniform(-0.02, 0.02)), m["stone2"], 0.03)
    K.box("thr", (2.2, 2.2, 0.22), (0, DOOR + 0.95, -0.115), m["floor"], 0.03)
    # paint: bands and pictures along both walls
    for k in (-1, 1):
        x = k * (W - 0.028)
        for z, h, c in ((2.72, 0.07, "red"), (2.82, 0.07, "gold2"), (2.92, 0.07, "blue"), (0.62, 0.06, "blue"), (0.54, 0.05, "gold2")):
            K.box("band", (0.03, DOOR - Y0, h), (x, (DOOR + Y0) / 2, z), m[c], 0.0)
        pics = ((SUN, "red"), (CAT, "ink"), (WAVE, "blue"), (TRI, "gold2"), (MOUSE, "ink"), (EYE, "blue"))
        for i in range(18):
            y = Y0 + 0.9 + 1.02 * i
            if min(abs(y - t.y) for t in TORCH[:10]) < 0.42:
                continue
            p, c = pics[(i * 5 + (k > 0) * 3) % 6]
            low = 0.0 if p in (CAT, MOUSE, TRI) else 0.35
            o = shape("pic", p, m[c], (x - k * 0.008, y, 1.30 + low), 0.80)
            o.rotation_euler = (0, 0, k * math.pi / 2)
    for x, y, s in ((-1.1, -2.9, 1.0), (1.15, -7.4, 0.9), (1.1, 0.4, 0.8), (-1.15, 1.2, 0.7)):
        pot(m, (x, y, 0), s, ("gold", "clay")[int(s * 10) % 2])
    for x, y, a, b, h in ((-1.35, 3.6, 0.9, 1.0, 0.34), (1.4, 3.7, 0.7, 0.9, 0.26), (-1.45, -5.0, 0.6, 1.3, 0.22), (1.45, -3.6, 0.5, 1.2, 0.20), (-1.4, -10.5, 0.6, 1.2, 0.25)):
        K.ball("sandh", (a, b, h), (x, y, -0.02), m["sand"], seg=32)
    # the door: a slab on its left side, a gold ring on the right. Rotate r['door'] about z: negative comes inside
    d = r["door"] = K.empty("doorp", (-DW + 0.02, DOOR + 0.20, 0))
    K.box("dslab", (2 * DW - 0.05, 0.20, DH - 0.03), (DW - 0.02, 0, DH / 2), m["slab"], 0.03, d)
    for z in (0.35, DH - 0.35):
        K.box("dbar", (2 * DW - 0.10, 0.05, 0.16), (DW - 0.02, -0.11, z), m["gold"], 0.015, d)
    shape("dsun", SUN, m["red"], (DW - 0.02, -0.108, 1.72), 1.3, parent=d)
    K.ball("dboss", (0.07, 0.05, 0.07), (1.34, -0.12, 1.12), m["gold"], d)
    K.tube("dring", [(1.34 + 0.13 * math.sin(a), -0.17, 1.00 + 0.13 * math.cos(a)) for a in [i * math.pi / 12 for i in range(24)]], 0.024, m["gold"], d, cyclic=True)


RING = V((1.34, -0.17, 0.87))  # the bottom of the ring, from the hinge of the door


def chamber(m, r):
    o = C
    BL.wall("chw", BL.courses(-3.6, 3.6, 0, 3.9, 0.62, (0.9, 1.4), 12), 0, 0.5, m["stone1"], seed=15, r=0.035).location = o + V((0, 2.6, 0))
    for k in (-1, 1):
        BL.wall("chs", BL.courses(-4.5, 2.6, 0, 3.9, 0.62, (0.9, 1.4), 14 + k), 0, 0.5 * k, m["stone1"], seed=17 + k, side=3.5 * k, r=0.035).location = o
    rng = random.Random(2)
    for i in range(7):
        for j in range(8):
            K.box("chf", (1.03, 0.98, 0.2), o + V((-3.12 + 1.04 * i, -4.6 + 1.0 * j + 0.0, -0.10 + rng.uniform(-0.008, 0.004))), m["floor"], 0.025)
    for j in range(8):
        K.box("chc", (7.4, 0.97, 0.3), o + V((0, -4.6 + 1.0 * j, 3.72 + rng.uniform(-0.02, 0.02))), m["stone2"], 0.03)
    for k in (-1, 1):
        column(m, o + V((k * 2.35, 1.55, 0)))
    for z, h, c in ((3.02, 0.08, "red"), (3.13, 0.08, "gold2"), (3.24, 0.08, "blue")):
        K.box("cband", (7.0, 0.03, h), o + V((0, 2.575, z)), m[c], 0.0)
    # the picture that gives it away: a mummy with a blanket, then a hand that takes it
    for x, p, c, s in ((-1.30, MAN, "ink", 0.0), (1.30, CAT, "ink", 0.72), (1.95, MOUSE, "ink", 0.6), (-2.9, EYE, "blue", 0.8), (2.95, SUN, "red", 0.8)):
        if s:
            shape("cpic", p, m[c], o + V((x, 2.560, 0.90 if x == 1.30 else 1.45)), s)
    cat(m, o + V((1.28, 1.35, 0.22)), 8, 0.92)
    cat(m, o + V((-1.95, 0.55, 0.22)), -22, 0.80)
    K.box("chest", (0.72, 0.52, 0.42), CHEST + V((0, 0, 0.21)), m["blue"], 0.03)
    for k in (-1, 1):
        K.box("chestb", (0.08, 0.55, 0.45), CHEST + V((k * 0.27, 0, 0.215)), m["gold"], 0.015)
    for x, y, s, c in ((1.95, 0.75, 1.0, "gold"), (2.35, 0.35, 0.7, "clay"), (-2.55, 0.75, 1.1, "clay"), (1.62, 0.55, 0.55, "gold")):
        pot(m, o + V((x, y, 0)), s, c)
    vs, fs = [], []
    for _i in range(150):  # coins
        a, q = rng.uniform(0, 6.28), rng.uniform(0, 1) ** 0.6
        c = V((2.45 + 0.62 * q * math.cos(a), 1.0 + 0.5 * q * math.sin(a), 0.02 + 0.30 * (1 - q) ** 1.2 + rng.uniform(0, 0.03)))
        E_ = K.Euler((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 0)).to_matrix()
        n0 = len(vs)
        for h in (-0.008, 0.008):
            vs += [tuple(c + E_ @ V((0.055 * math.cos(w), 0.055 * math.sin(w), h))) for w in [2 * math.pi * j / 14 for j in range(14)]]
        fs += [tuple(n0 + 14 + j for j in range(14)), tuple(n0 + 13 - j for j in range(14))] + [(n0 + j, n0 + (j + 1) % 14, n0 + 14 + (j + 1) % 14, n0 + 14 + j) for j in range(14)]
    BL.mesh("coins", vs, fs, m["gold"], smooth=False).location = o
    for x, y, a, b, h in ((-3.2, 1.9, 0.9, 1.0, 0.5), (3.3, 2.2, 1.0, 0.8, 0.4), (-3.3, -0.6, 0.6, 1.3, 0.3)):
        K.ball("sandc", (a, b, h), o + V((x, y, -0.02)), m["sand"], seg=32)


def dune(x, y):
    d = max(0.0, y - DOOR - 7)
    h = 1.0 - math.exp(-d / 14)
    return h * (2.2 + 3.0 * math.sin(0.050 * x + 0.02 * y + 0.8) * math.sin(0.055 * y + 0.3) + 1.1 * math.sin(0.11 * x - 0.07 * y)) - 0.22 + 0.05 * math.sin(0.9 * x + 0.4 * y) * math.sin(0.7 * y)


def outside(m, r):
    """The pyramid above and around the door (it looks to +y), and the desert."""
    vs, fs = [], []
    rng = random.Random(6)
    n = 27
    for i in range(n):
        z0, z1 = 0.72 * i - 0.1, 0.72 * (i + 1) - 0.1
        yf = DOOR + 0.95 - 0.50 * i
        half = 15.2 - 0.55 * i
        holes = ((-W - 0.15, W + 0.15, -1, 2.95),) if i < 5 else ()
        for a, b, c, d in BL.courses(-half, half, z0, z1, 0.72, (1.2, 2.0), 40 + i, holes):
            j = rng.uniform(-0.05, 0.05)
            dp = 0.60
            BL.block(vs, fs, ((a + b) / 2, yf - dp / 2 + j, (c + d) / 2), ((b - a) / 2 - 0.008, dp / 2, (d - c) / 2 - 0.008), 0.05, 0.02, rng.random() * 90, freq=2.0)
    BL.mesh("pyr", vs, fs, m["stoneo"])
    for k in (-1, 1):  # the portal
        K.box("jamb", (0.42, 0.90, 2.72), (k * (DW + 0.24), DOOR + 0.95, 1.34), m["stoneo2"], 0.05)
        K.box("plin", (0.60, 0.9, 0.42), (k * 1.95, DOOR + 1.75, 0.12), m["stoneo2"], 0.04)
    K.box("lint", (2.9, 1.0, 0.52), (0, DOOR + 0.97, 2.96), m["stoneo2"], 0.05)
    o = shape("lsun", SUN, m["gold"], (0, DOOR + 1.48, 2.96), 0.52)
    o.rotation_euler = (0, 0, math.pi)
    for k in (-1, 1):
        c = cat(m, (k * 1.95, DOOR + 1.75, 0.34), 180, 1.05)
        _ = c
    N = 110
    K.sheet("dunes", lambda u, v: (-170 + 340 * u, DOOR + 1.0 + 220 * v**2.0, dune(-170 + 340 * u, DOOR + 1.0 + 220 * v**2.0)), N, N, m["sand"], sub=1)
    K.sheet("dunesb", lambda u, v: (-170 + 340 * u, DOOR + 1.0 - 130 * v, -0.5), 30, 10, m["sand"], sub=0)
    K.ball("sdr", (1.5, 1.2, 0.30), (-2.9, DOOR + 2.0, -0.15), m["sand"], seg=32)
    K.ball("sdr", (1.3, 1.0, 0.26), (3.1, DOOR + 2.2, -0.15), m["sand"], seg=32)


class Camel:
    """Looks along -y, 2.1 tall at the head. pose: at, yaw, neck (pitch), head (pitch, yaw), jaw, blink."""

    def __init__(self, m):
        fur, dk, bk = K.mat("camf", "#d9a766", 0.9, sheen=0.5, bump=(60, 0.5)), K.mat("camd", "#a87442", 0.9, sheen=0.5), m["onyx"]
        e = self.root = K.empty("cam", FAR)
        P_ = [("ball", (0, 0.45, 1.18), (0.36, 0.66, 0.36)), ("ball", (0, 0.45, 1.56), (0.20, 0.30, 0.30)), ("caps", (0, -0.05, 1.16), (0, -0.42, 1.02), 0.25, 0.17)]
        for k in (-1, 1):
            for y in (0.02, 0.92):
                P_ += [("caps", (k * 0.20, y, 1.0), (k * 0.20, y - 0.02, 0.52), 0.13, 0.075), ("caps", (k * 0.20, y - 0.02, 0.52), (k * 0.20, y, 0.06), 0.075, 0.060), ("ball", (k * 0.20, y - 0.04, 0.05), (0.095, 0.12, 0.055))]
        K.clay("camb", P_, fur, voxel=0.028, smooth_it=4, parent=e)
        K.clay("camh", [("ball", (0, 0.45, 1.78), (0.15, 0.20, 0.10))], dk, voxel=0.03, smooth_it=3, parent=e)
        K.tube("camt", [(0, 1.08, 1.25), (0, 1.18, 1.0), (0, 1.16, 0.72)], 0.03, fur, e)
        bl = m["red"]
        K.sheet("camr", lambda u, v: (0.40 * math.sin((2 * u - 1) * 1.45), 0.18 + 0.54 * v, 1.16 + 0.50 * math.cos((2 * u - 1) * 1.45) ** 1.0 * (0.72 + 0.28 * math.sin(math.pi * v))), 20, 8, bl, e, thick=0.03)
        n = self.neck = K.empty("camn", (0, -0.42, 1.02), e)
        K.clay("camnk", [("caps", (0, 0.06, 0.0), (0, -0.28, 0.18), 0.18, 0.13), ("caps", (0, -0.28, 0.18), (0, -0.36, 0.88), 0.13, 0.10)], fur, voxel=0.022, smooth_it=4, parent=n)
        h = self.head = K.empty("camhd", (0, -0.36, 0.95), n)
        K.clay("camhm", [("ball", (0, 0, 0.05), (0.145, 0.17, 0.145)), ("caps", (0, -0.10, 0.03), (0, -0.36, -0.05), 0.105, 0.095), ("ball", (0, -0.41, -0.03), (0.10, 0.07, 0.07)), *[("caps", (k * 0.12, 0.08, 0.14), (k * 0.20, 0.10, 0.24), 0.035, 0.022) for k in (-1, 1)]], fur, voxel=0.014, smooth_it=3, parent=h)
        K.clay("camtf", [("ball", (0, 0.02, 0.20), (0.10, 0.11, 0.07)), ("ball", (0, -0.06, 0.20), (0.06, 0.06, 0.05))], dk, voxel=0.02, smooth_it=2, parent=h)
        self.lids = []
        for k in (-1, 1):
            p = V((k * 0.105, -0.095, 0.115))
            K.ball("came", 0.055, p, K.mat("peyew", "#ffffff", 0.18, coat=0.6), h, seg=24)
            K.ball("camp", 0.034, p + V((k * 0.012, -0.030, 0.0)), bk, h, seg=20)
            K.ball("camg", 0.008, p + V((k * 0.012 - 0.01, -0.062, 0.014)), K.glow("sparkm", "#ffffff", 2.0), h, seg=8)
            K.ball("camno", (0.012, 0.016, 0.010), (k * 0.045, -0.468, -0.005), bk, h, seg=12)
            ld = K.empty("camld", p, h)
            K.sheet("camldm", lambda u, v: (0.060 * math.cos(math.pi * v), 0.060 * math.sin(math.pi * v) * math.cos(math.pi * u), 0.060 * math.sin(math.pi * v) * math.sin(math.pi * u)), 14, 12, fur, ld, thick=0.003)
            K.tube("camls", [(0.062 * math.cos(a), -0.062 * math.sin(a), 0.0) for a in np.linspace(0.3, math.pi - 0.3, 9)], 0.007, bk, ld)
            self.lids.append(ld)
        j = self.jaw = K.empty("camj", (0, -0.14, -0.07), h)
        K.clay("camjm", [("caps", (0, 0, 0), (0, -0.24, -0.045), 0.07, 0.062)], fur, voxel=0.014, smooth_it=3, parent=j)
        for i in range(2):
            K.box("camto", (0.036, 0.015, 0.045), (-0.02 + 0.04 * i, -0.285, 0.02), K.mat("tooth", "#fff6e0", 0.35, coat=0.3), 0.008, j)

    def pose(self, B, f, q):
        q = q or {}
        g = math.radians
        B.put(self.root, "location", f, q.get("at", FAR))
        B.put(self.root, "rotation_euler", f, (0, 0, g(q.get("yaw", 0))))
        B.put(self.neck, "rotation_euler", f, (g(q.get("neck", 0)), 0, g(q.get("nyaw", 0))))
        hp, hy = q.get("head", (0, 0))
        B.put(self.head, "rotation_euler", f, (g(hp), g(q.get("tilt", 0)), g(hy)))
        B.put(self.jaw, "rotation_euler", f, (g(16 * q.get("jaw", 0)), 0, g(14 * q.get("grind", 0))))
        for ld in self.lids:
            B.put(ld, "rotation_euler", f, (g(K.mix(-70, 50, q.get("blink", 0.35))), 0, 0))


def build():
    r = {}
    S = K.scan
    sand = K.mat("sandP", "#e9bd7c", 0.95, bump=(900, 0.25))
    m = {
        "gold": K.mat("goldm", "#e9b23c", 0.24, metal=1.0, bump=(20, 0.25)),
        "stone1": BL.vary(S("stone1", "rock_04", 1.9, tint="#ffd9a0", fallback="#c9a36a", rough=0.85, bump=0.5), 1.35, 1.95, 0.02),
        "stone2": BL.vary(S("stone2", "rock_04", 1.9, tint="#f2c48c", fallback="#b08a58", rough=0.85, bump=0.5), 1.20, 1.70, 0.02),
        "stoneo": BL.vary(S("stoneo", "rock_04", 2.6, tint="#ffdba6", fallback="#d8b47a", rough=0.9, bump=0.5), 1.75, 2.45, 0.02),
        "stoneo2": BL.vary(S("stoneo2", "rock_04", 2.2, tint="#ffe2b4", fallback="#d8b47a", rough=0.85, bump=0.5), 1.9, 2.3, 0.02),
        "floor": BL.vary(S("floorp", "rock_04", 2.4, tint="#f0c896", fallback="#a8854f", rough=0.7, bump=0.5), 1.2, 1.5, 0.02),
        "slab": BL.vary(S("slabp", "rock_04", 2.0, tint="#e0b890", fallback="#a0784a", rough=0.8, bump=0.4), 1.5, 1.6),
        "sand": sand,
        "blue": K.mat("lapis", "#1f4fb0", 0.35, coat=0.4, bump=(30, 0.3)),
        "red": K.mat("ochre", "#c23a22", 0.6, bump=(30, 0.3)),
        "gold2": K.mat("ochrey", "#eeb13a", 0.55, bump=(30, 0.3)),
        "ink": K.mat("inkp", "#33241c", 0.7),
        "onyx": K.mat("onyx", "#1b1a20", 0.22, coat=0.6),
        "black": K.mat("blackb", "#17151a", 0.35, coat=0.4),
        "clay": K.mat("clayp", "#c8683c", 0.75, bump=(40, 0.3)),
        "lining": K.mat("lining", "#7a2432", 0.8, sheen=0.5, bump=(60, 0.3)),
        "beam": S("beamT", "rough_wood", 0.8, tint="#b07a48", fallback="#5a3820", rough=0.7),
        "rope": K.mat("ropeF", "#c9a468", 0.9, bump=(80, 0.8)),
    }
    m["nemes"] = BL.stripes(K.mat("nemes", "#e9b23c", 0.28, metal=0.6, coat=0.3), "#1f4fb0", "#efb840", 7.0, "Z", "Object", 0.42)
    r["mouse"] = R.mouse(m)
    r["mouse"]["helm"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*K.lin("#e2c48c"), 1)
    corridor(m, r)
    chamber(m, r)
    coffin(m, r)
    outside(m, r)
    blankets(r)
    r["torches"] = []
    for i, p in enumerate(TORCH):
        e, fl = torch(f"tw{i}", m)
        e.location = p
        K.tube("tbr", [p + V((0, 0, -0.16)), p + (V((0.12 if p.x > 0 else -0.12, 0, -0.24)) if i < 10 else V((0, 0.22, -0.24)))], 0.022, m["gold"], kind="POLY")
        r["torches"].append(fl)
    r["hand"], fl = torch("th", m, True)
    r["torches"].append(fl)
    F.world(r)
    dm = F.quiet(K.mat("grainS", "#f2cf94", 0.9))
    r["drops"] = I.Drops("grains", dm, 1600)
    r["dust"] = BL.puffs("dustP", "#f0d2a0", 12)
    b = BL.beam("rayP", (0.3, DOOR + 0.2, 1.6), (0.1, DOOR - 6.5, 0.2), 0.75, 1.5, "#ffe2a8", 0.0)
    r["ray"] = b
    A = K.area
    r["lamps"] = {
        "t0": K.point("t0", FAR, 0, "#ffd0a0", 0.09),
        "t1": K.point("t1", FAR, 0, "#ffd0a0", 0.09),
        "t2": K.point("t2", FAR, 0, "#ffd0a0", 0.09),
        "hand": K.point("handL", FAR, 0, "#ffcc98", 0.07),
        "fill": A("fillL", FAR, (0, 0, 0), 2.0, 0, "#a8b4ff"),
        "char": K.point("charF", FAR, 0, "#ffdcb0", 0.14),
        "door": A("doorL", (0, DOOR + 1.6, 1.9), (0, DOOR - 2.5, 0.4), 1.5, 0, "#ffe6b8"),
        "cof": K.point("cofL", COF + V((0, 0.05, 1.2)), 0, "#9affc8", 0.10),
    }
    r["sun"] = K.link(bpy.data.objects.new("sunF", bpy.data.lights.new("sunF", "SUN")))
    r["sun"].data.angle = 0.02
    return m, r
