"""The set and cast of "100 días de polizón en un barco pirata": the hold (H) with its barrels, the ship from outside, moored
all the time (origin, deck at z=D), four stowaways and a captain who is a parrot."""

from __future__ import annotations

import math
import random

import bpy
import numpy as np

from film3d.bunker import room as R
from film3d.faro import tower as F
from film3d.isla import island as I
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P

V, FAR = K.V, R.FAR
H = V((200, 0, 8))  # the hold: floor at z 0, back wall at y 2.6
WALL = 2.6
D = 2.7  # the deck of the ship outside
RIM, BR = 1.0, 0.44
BAR = [H + V(p) for p in ((0, 0, 0), (1.10, 0.12, 0), (-1.12, 0.18, 0), (0.55, 1.20, 0.55))]
WHEEL = V((-4.9, 0, D + 1.05))
DOCK, BOLL = 1.75, V((1.15, -7.3, 1.75))
_c = dict(shoes="#3a2a20", sole="#241a15", hand=1.35, stache=False, beard=False, scarf=None)
YOU = {**R.YOU, "top": "#2f6fb0", "trousers": "#7a5a38", "shoes": "#4a2f20", "scarf": None, "kerchief": "#d8342c", "bands": ("#2f6fb0", "#f6f0e2")}
BIG = {**R.SARGE, **_c, "name": "big", "top": "#c8452f", "trousers": "#4a4438", "hair": "#d8622a", "skin": "#e0a07c", "stache": True, "belly": (0.235, 0.18), "kerchief": "#1f9a8a"}
SLIM = {**R.BLUE, **_c, "name": "slim", "top": "#e0a83a", "trousers": "#3f5a6a", "hair": "#e6c06a", "skin": "#f0bf9d", "kerchief": "#5a8a3a"}
OLD = {**R.BLUE, **_c, "name": "old", "top": "#7a5aa8", "trousers": "#4a4a5a", "hair": "#ece6da", "skin": "#8a5a3e", "iris": "#3a2414", "beard": True, "kerchief": "#f0b429"}


class Stow(R.Soldier):
    """A stowaway: a kerchief tied at the back, no pouches."""

    def _hair_dad(self, R_):
        super()._hair_dad(R_)
        for o in [*self.helmet.children, self.helmet]:
            bpy.data.objects.remove(o)
        n, c = self.c["name"], self.c["kerchief"]
        m = P.cloth_mat(n + "_ker", c, "knit")
        e = self.helmet = K.empty(n + "_hat", (0, 0.05 * R_, 0.40 * R_), self.hroot)
        e.rotation_euler = (math.radians(-14), 0, 0)
        K.lathe("kc", [(0, 0.80), (0.30, 0.785), (0.62, 0.66), (0.90, 0.40), (1.07, 0.08), (1.10, -0.06), (1.05, -0.08)], (0, 0, 0), m, e, scale=R_)
        K.tube("kb", [(1.09 * R_ * math.cos(a), 1.09 * R_ * math.sin(a), -0.03 * R_) for a in [i * math.pi / 12 for i in range(24)]], 0.065 * R_, m, e, cyclic=True)
        K.ball("kk", (0.17 * R_, 0.13 * R_, 0.15 * R_), (0, 1.16 * R_, -0.03 * R_), m, e, seg=20)
        for k in (-1, 1):
            K.sheet("kt", lambda u, v, k=k: ((k * 0.55 * v + 0.24 * (u - 0.5) * (0.4 + v)) * R_, (1.18 + 0.25 * v) * R_, (-0.05 - 0.75 * v + 0.10 * math.sin(6 * v)) * R_), 6, 10, m, e, thick=0.03 * R_)
        rng = random.Random(3)
        if self.c.get("bands"):
            for i in range(26):  # white dots
                a, h = i * 2.4, 0.10 + 0.62 * rng.random()
                rr = float(np.interp(h, [-0.06, 0.08, 0.40, 0.66, 0.785], [1.10, 1.07, 0.90, 0.62, 0.30]))
                K.ball("kd", 0.050 * R_, (0.975 * rr * R_ * math.cos(a), 0.975 * rr * R_ * math.sin(a), h * R_), K.mat("dotm", "#fff6e6", 0.8), e, seg=12)

    def dress(self):
        super().dress()
        q = self.c.get("bands")
        if q:
            BL.stripes(bpy.data.materials[self.c["name"] + "_top"], q[0], q[1], 11, "Z", "Object", 0.5)


class Parrot:
    """The captain, 0.55 tall, looking along -y, standing at `at`. pose: at, yaw, lean, head (p, y, r), beak, wing (l, r) 0..1, hat (drop, tilt), blink, s, off."""

    def __init__(self):
        red, blue, yel, wh, bk = K.mat("prr", "#e8291c", 0.75, sheen=0.5, bump=(40, 0.4)), K.mat("prb", "#1f62d8", 0.7, sheen=0.4, bump=(40, 0.4)), K.mat("pry", "#ffc21f", 0.7, sheen=0.4), K.mat("prw", "#fff8ee", 0.8, sheen=0.4), K.mat("blackb", "#17151a", 0.35, coat=0.4)
        horn, dark, gold = K.mat("prk", "#2a2830", 0.35, coat=0.5), P.cloth_mat("prhat", "#1d1c26"), K.mat("goldm", "#e3ad3c", 0.22, metal=1.0)
        e = self.root = K.empty("prt", FAR)
        b = self.body = K.empty("prtb", (0, 0, 0.13), e)
        K.clay("prbody", [("ball", (0, 0.01, 0.10), (0.105, 0.105, 0.135)), ("ball", (0, -0.005, 0.22), (0.083, 0.083, 0.09)), ("caps", (0, 0.06, 0.02), (0, 0.16, -0.08), 0.06, 0.04)], red, voxel=0.009, smooth_it=5, parent=b)
        K.ball("prbel", (0.080, 0.050, 0.105), (0, -0.063, 0.10), yel, b)
        for i in range(3):
            K.clay("prtail", [("caps", (0.022 * (i - 1), 0.13, -0.04), (0.045 * (i - 1), 0.33, -0.20 + 0.02 * abs(i - 1)), 0.032, 0.018)], (blue, red, yel)[i], voxel=0.008, smooth_it=3, parent=b)
        # a little coat: collar and buttons
        K.tube("prcol", [(0.088 * math.cos(a), 0.088 * math.sin(a), 0.215) for a in [i * math.pi / 8 for i in range(16)]], 0.018, P.cloth_mat("prcoat", "#23306e"), b, cyclic=True)
        for i in range(2):
            K.ball("prbut", 0.011, (0, -0.112, 0.135 - 0.055 * i), gold, b, seg=12)
        self.wings = []
        for k in (-1, 1):
            w = K.empty("prw", (k * 0.092, 0.0, 0.185), b)
            K.sheet("prwm", lambda u, v, k=k: (k * (0.012 + 0.014 * math.sin(math.pi * v)), 0.02 + (u - 0.5) * 0.15 * (1 - 0.55 * v**2) + 0.05 * v, -0.23 * v), 10, 10, red, w, thick=0.02)
            K.sheet("prwy", lambda u, v, k=k: (k * (0.026 + 0.012 * math.sin(math.pi * v)), 0.025 + (u - 0.5) * 0.14 * (1 - 0.5 * v) + 0.05 * v, -0.09 - 0.08 * v), 10, 6, yel, w, thick=0.016)
            K.sheet("prwb", lambda u, v, k=k: (k * (0.020 + 0.010 * math.sin(math.pi * v)), 0.045 + (u - 0.5) * 0.13 * (1 - 0.7 * v) + 0.06 * v, -0.15 - 0.15 * v), 10, 8, blue, w, thick=0.02)
            self.wings.append((w, k))
        # one foot and a wooden leg
        K.tube("prleg", [(-0.045, 0, 0.16), (-0.045, 0, 0.02)], 0.013, horn, e)
        for a in (-0.5, 0, 0.5, math.pi):
            K.tube("prtoe", [(-0.045, 0, 0.015), (-0.045 + 0.055 * math.sin(a), -0.055 * math.cos(a), 0.010)], 0.010, horn, e)
        K.lathe("prpeg", [(0, 0), (0.012, 0), (0.016, 0.09), (0.030, 0.12), (0.030, 0.16), (0, 0.16)], (0.045, 0, 0), K.mat("pegm", "#b9803f", 0.6, bump=(60, 0.4)), e, seg=20)
        # head
        h = self.head = K.empty("prh", (0, -0.01, 0.285), b)
        K.ball("prhd", (0.098, 0.100, 0.096), (0, 0, 0.055), red, h)
        self.lids = []
        for k in (-1, 1):
            K.ball("prface", (0.030, 0.058, 0.056), (k * 0.070, -0.042, 0.052), wh, h, rot=(0, 0, k * 0.55))
            q = V((k * 0.082, -0.060, 0.070))
            K.ball("preye", 0.027, q, K.mat("peyew", "#ffffff", 0.18, coat=0.6), h, seg=24)
            d = V((k * 0.55, -0.80, 0.05)).normalized()
            K.ball("prpup", 0.0155, q + d * 0.0165, bk, h, seg=20)
            K.ball("prcat", 0.0042, q + d * 0.030 + V((-0.005, 0, 0.008)), K.glow("sparkm", "#ffffff", 2.0), h, seg=8)
            ld = K.empty("prld", q, h)
            K.sheet("prldm", lambda u, v: (0.0295 * math.cos(math.pi * v), 0.0295 * math.sin(math.pi * v) * math.cos(math.pi * u), 0.0295 * math.sin(math.pi * v) * math.sin(math.pi * u)), 14, 12, wh, ld, thick=0.002)
            self.lids.append(ld)
        K.clay("prbk", [("caps", (0, -0.075, 0.062), (0, -0.135, 0.045), 0.044, 0.034), ("caps", (0, -0.135, 0.045), (0, -0.158, -0.010), 0.032, 0.008)], horn, voxel=0.005, smooth_it=4, parent=h)
        j = self.jaw = K.empty("prj", (0, -0.070, 0.022), h)
        K.clay("prjm", [("caps", (0, 0, 0.0), (0, -0.052, -0.006), 0.028, 0.014)], horn, voxel=0.005, smooth_it=3, parent=j)
        # the hat: much too big. Two brims turned up, a skull, gold trim and a feather
        a = self.hat = K.empty("prhatp", (0, 0.01, 0.10), h)
        K.lathe("phc", [(0, 0.135), (0.07, 0.130), (0.115, 0.09), (0.130, 0.0), (0.122, -0.02)], (0, 0, 0), dark, a, seg=36)
        for k in (-1, 1):
            top = lambda x: 0.10 + 0.135 * max(0, math.cos(x * math.pi / 2)) ** 0.8  # noqa: E731
            q = lambda u, v, k=k: ((2 * u - 1) * 0.29, k * (0.135 * math.sqrt(max(0, 1 - (2 * u - 1) ** 2)) + 0.030 * v * (1 - (2 * u - 1) ** 2)), -0.012 + 0.03 * abs(2 * u - 1) ** 2 + v * (top(2 * u - 1) - 0.09 * abs(2 * u - 1) ** 3))  # noqa: E731
            K.sheet("phb", q, 40, 8, dark, a, thick=0.014)
            K.tube("phg", [q(i / 24, 1.0) for i in range(25)], 0.009, gold, a)
        s = K.empty("phs", (0, -0.176, 0.115), a)
        K.clay("phsk", [("ball", (0, 0, 0.012), (0.044, 0.014, 0.038)), ("ball", (0, 0, -0.026), (0.024, 0.012, 0.018))], wh, voxel=0.004, smooth_it=3, parent=s)
        for k in (-1, 1):
            K.ball("phse", (0.012, 0.006, 0.013), (k * 0.017, -0.012, 0.010), bk, s, seg=16)
            K.clay("phbn", [("caps", (-0.068, 0.006, -k * 0.040), (0.068, 0.006, k * 0.040), 0.009, 0.009)], wh, voxel=0.004, smooth_it=1, parent=s)
        K.sheet("phf", lambda u, v: (0.10 + 0.20 * v**1.2 + 0.06 * (u - 0.5) * math.sin(math.pi * min(1, v * 0.9 + 0.1)), 0.05 + 0.10 * v, 0.10 + 0.24 * math.sin(2.1 * v) + 0.10 * (u - 0.5) * math.sin(math.pi * min(1, v * 0.9 + 0.1))), 8, 16, K.mat("phfm", "#ffffff", 0.8, sheen=0.6), a, thick=0.012)

    def pose(self, B, f, q):
        q = q or {}
        g = math.radians
        s = q.get("s", 1.0)
        B.put(self.root, "location", f, q.get("at", FAR))
        B.put(self.root, "rotation_euler", f, (0, g(q.get("roll", 0)), g(q.get("yaw", 0))))
        B.put(self.root, "scale", f, (s, s, s))
        B.put(self.body, "rotation_euler", f, (g(q.get("lean", 0)), 0, 0))
        hp, hy, hr = q.get("head", (0, 0, 0))
        B.put(self.head, "rotation_euler", f, (g(hp), g(hr), g(hy)))
        B.put(self.jaw, "rotation_euler", f, (g(30 * q.get("beak", 0)), 0, 0))
        for (w, k), x in zip(self.wings, q.get("wing", (0, 0)), strict=True):
            B.put(w, "rotation_euler", f, (0, -k * (0.10 + 1.9 * x), 0))
        for ld in self.lids:
            B.put(ld, "rotation_euler", f, (g(K.mix(-85, 60, q.get("blink", 0.12))), 0, 0))
        dr, ti = q.get("hat", (0, 0))
        if dr is None:  # the hat has gone its own way: ti = (offset, rotation)
            B.put(self.hat, "location", f, V((0, 0.01, 0.10)) + V(ti[0]))
            B.put(self.hat, "rotation_euler", f, ti[1])
        else:
            B.put(self.hat, "location", f, (0, 0.01 - 0.045 * dr, 0.105 - 0.070 * dr))
            B.put(self.hat, "rotation_euler", f, (g(-6 + 16 * dr), g(ti), 0))


def barrel(name, wood, hoop, parent=None):
    """RIM high, open at the top; the staves run up and down."""
    e = parent or K.empty(name, FAR)
    N = 20
    r = lambda z: BR + 0.085 * math.sin(math.pi * min(1, max(0, z / RIM)))  # noqa: E731
    vs, fs = [], []
    n = 13
    for i in range(N):
        for j in range(n):
            z = RIM * j / (n - 1)
            for q, w in ((0.035, 0), (0.965, 0)):
                a = 2 * math.pi * (i + q) / N
                for d in (0.0, 0.040):
                    rr = r(z) - d - (0.006 if j in (0, n - 1) else 0)
                    vs.append((rr * math.cos(a), rr * math.sin(a), z + 0.004 * math.sin(i * 7.1) * (j == n - 1)))
            _ = w
        o = i * n * 4
        for j in range(n - 1):
            a, b = o + 4 * j, o + 4 * (j + 1)
            fs += [(a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3), (a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2)]
        t = o + 4 * (n - 1)
        fs += [(t, t + 2, t + 3, t + 1)]
    ob = BL.mesh(name + "st", vs, fs, wood, smooth=False, parent=e)
    ob.modifiers.new("bv", "BEVEL").width = 0.004
    K.lathe(name + "in", [(BR - 0.03 + 0.085 * math.sin(math.pi * z), z * RIM) for z in (0, 0.25, 0.5, 0.75, 0.97)], (0, 0, 0), K.mat("barin", "#1d120b", 0.9), e, seg=30)
    for z in (0.09, 0.30, 0.70, 0.91):
        K.lathe(name + "hp", [(r(z - 0.03) - 0.004, z - 0.030), (r(z - 0.03) + 0.010, z - 0.028), (r(z + 0.03) + 0.010, z + 0.028), (r(z + 0.03) - 0.004, z + 0.030)], (0, 0, 0), hoop, e, seg=48)
    return e


def lid(name, wood, hoop):
    e = K.empty(name, FAR)
    for i in range(6):
        x = (i - 2.5) * 0.150
        w = 2 * math.sqrt(max(0.02, 0.455**2 - x * x))
        K.box(name + "p", (0.146, w, 0.034), (x, 0, 0), wood, 0.012, e)
    K.lathe(name + "r", [(0.445, -0.022), (0.468, -0.022), (0.468, 0.022), (0.445, 0.022)], (0, 0, 0), hoop, e, seg=48)
    K.box(name + "b", (0.62, 0.075, 0.03), (0, 0, 0.030), wood, 0.010, e)
    return e


def shade_mat():
    """The dark of a shadow on a wall: nodes['dens'] is how dark."""
    m = bpy.data.materials.new("shadowm")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    v, tr, em, mx, ou = N("ShaderNodeValue"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial")
    v.name = "dens"
    em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (0.012, 0.008, 0.012, 1), 1
    nt.links.new(v.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], ou.inputs[0])
    return F.quiet(m)


def shadow():
    """The captain's shadow, about 2.2 tall, its feet at the origin, looking to the left (-x); and an arm with a hook."""
    m = shade_mat()
    import mathutils.geometry as G

    def poly(name, pts, parent, y=0.0):
        t = G.tessellate_polygon([[V((x, 0, z)) for x, z in pts]])
        o = BL.mesh(name, [(x, y, z) for x, z in pts], [tuple(q) for q in t], m, smooth=False, parent=parent)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        return o

    def curve(ps, n=10):  # a closed Catmull-Rom line
        out = []
        for i in range(len(ps)):
            a, b, c, d = (V((*ps[(i + k) % len(ps)], 0)) for k in (-1, 0, 1, 2))
            for j in range(n):
                t = j / n
                q = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
                out.append((q.x, q.y))
        return out

    e = K.empty("shad", FAR)
    # one outline, so that nothing overlaps: hem, chest, hooked nose, hat, feather, back
    out = [(-0.42, -0.6), (-0.46, 0.2), (-0.50, 0.75), (-0.42, 1.08), (-0.34, 1.20), (-0.40, 1.27), (-0.56, 1.24), (-0.66, 1.10), (-0.70, 1.22), (-0.66, 1.42), (-0.46, 1.54), (-0.62, 1.60), (-0.98, 1.60), (-0.86, 1.78), (-0.45, 2.02), (0.05, 2.16), (0.30, 2.12), (0.52, 2.44), (0.86, 2.54), (1.06, 2.38), (0.86, 2.30), (0.60, 2.05), (0.66, 1.84), (0.98, 1.62), (0.62, 1.58), (0.42, 1.46), (0.40, 1.20), (0.52, 1.02), (0.58, 0.6), (0.62, 0.1), (0.70, -0.6)]
    poly("shb", curve(out, 8), e)
    a = K.empty("sharm", (-0.44, 0.0, 0.92), e)
    n, pts, th = 26, [], 0.045
    q = [V((-0.62, 0, 0)) + V((0, 0, 0))]
    line = [V((-0.55, 0.0, 0)), V((-0.70, 0.02, 0))] + [V((-0.80 + 0.13 * math.cos(w), 0.15 + 0.13 * math.sin(w), 0)) for w in np.linspace(-1.0, 3.4, n)]
    up, lo = [], []
    for i, p in enumerate(line):
        d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        k = V((-d.y, d.x, 0)) * (th * (1 - 0.85 * i / len(line)))
        up.append(p + k)
        lo.append(p - k)
    pts = [(p.x, p.y) for p in up + lo[::-1]]
    poly("shh", pts, a, 0.002)
    poly("sha", [(-0.03, -0.17), (-0.03, 0.15), (-0.45, 0.12), (-0.56, 0.13), (-0.56, -0.12), (-0.45, -0.10)], a, 0.004)
    _ = q
    return e, a, m


def cheese():
    e = K.empty("chs", FAR)
    y = K.mat("chsm", "#ffc93a", 0.45, sss=0.25, coat=0.2)
    vs = [(-0.15, 0, -0.055), (0.12, -0.10, -0.055), (0.12, 0.10, -0.055), (-0.15, 0, 0.055), (0.12, -0.10, 0.055), (0.12, 0.10, 0.055)]
    o = BL.mesh("chw", vs, [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], y, smooth=False, parent=e)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = 0.012, 3
    h = K.mat("chsh", "#e09a1c", 0.6)
    for p, r in (((0.02, -0.0635, 0.01), 0.022), ((0.075, -0.083, -0.022), 0.016), ((-0.05, -0.038, -0.018), 0.014), ((0.122, 0.03, 0.012), 0.024), ((0.122, -0.045, -0.02), 0.015), ((0.04, 0.0, 0.056), 0.018), ((0.09, 0.05, 0.056), 0.013)):
        K.ball("chh", r, p, h, e, seg=16)
    return e


def lantern(name):
    """Hangs from its ring."""
    ir = K.mat("ironF", "#23303f", 0.4, coat=0.4)
    e = K.empty(name, FAR)
    m = F.lamp_mat(name + "g", "#ffc65a")
    K.lathe("lb", [(0, -0.40), (0.105, -0.40), (0.115, -0.37), (0.085, -0.34), (0, -0.34)], (0, 0, 0), ir, e, seg=28)
    K.lathe("lg", [(0.070, -0.34), (0.088, -0.25), (0.070, -0.16)], (0, 0, 0), m, e, seg=28)
    K.lathe("lt", [(0.095, -0.17), (0.090, -0.14), (0.045, -0.09), (0.04, -0.06), (0, -0.05)], (0, 0, 0), ir, e, seg=28)
    K.tube("lh", [(-0.09, 0, -0.18), (-0.085, 0, -0.06), (0, 0, 0.0), (0.085, 0, -0.06), (0.09, 0, -0.18)], 0.008, ir, e)
    return e, m


def hold(m, r):
    o, pl, bm = H, m["plank"], m["beam"]
    rng = random.Random(4)
    for i in range(13):  # the side of the ship, plank over plank
        K.box("hw", (11.0, 0.12, 0.285), o + V((0.0, WALL + 0.06 + rng.uniform(-0.012, 0.012), 0.10 + 0.30 * i)), pl, 0.018)
    for i in range(24):
        K.box("hf", (0.44, 8.6, 0.10), o + V((-5.2 + 0.452 * i, -1.6, -0.05 + rng.uniform(-0.006, 0.004))), pl, 0.014)
    for x in (-4.1, -2.05, 2.05, 4.1):  # ribs, knees and the beams overhead
        K.box("rib", (0.24, 0.26, 3.8), o + V((x, WALL - 0.10, 1.7)), bm, 0.05)
        K.box("bem", (0.26, 8.0, 0.28), o + V((x, -1.3, 3.22)), bm, 0.05)
        K.clay("knee", [("caps", (x, WALL - 0.15, 2.45), (x, WALL - 0.75, 3.12), 0.13, 0.13)], bm, voxel=0.03, smooth_it=2).location = o
    for i in range(20):
        K.box("hc", (11.0, 0.40, 0.08), o + V((0, WALL - 0.2 - 0.42 * i, 3.40)), pl, 0.012)
    glass = r["portm"] = F.quiet(K.glow("portg", "#7fa8ff", 2.2))
    for x in (-3.05, 3.05):
        K.lathe("pg", [(0, 0), (0.27, 0)], o + V((x, WALL - 0.03, 1.95)), glass, seg=36, rot=(math.pi / 2, 0, 0))
        K.lathe("pr", [(0.26, -0.02), (0.27, 0.07), (0.36, 0.07), (0.38, -0.02)], o + V((x, WALL, 1.95)), m["gold"], seg=40, rot=(math.pi / 2, 0, 0))
        for a in (0, math.pi / 2):
            K.tube("px", [o + V((x + 0.27 * math.cos(a), WALL - 0.06, 1.95 + 0.27 * math.sin(a))), o + V((x - 0.27 * math.cos(a), WALL - 0.06, 1.95 - 0.27 * math.sin(a)))], 0.014, m["gold"], kind="POLY")
    # what a hold is full of
    for x, y, z, s, a in ((0.55, 1.25, 0.27, 0.95, 0.05), (-1.9, 1.75, 0.40, 0.80, 0.2), (-2.75, 1.80, 0.36, 0.72, -0.1), (-2.2, 1.85, 1.08, 0.56, 0.35), (2.35, 1.80, 0.42, 0.84, -0.15), (3.3, 1.6, 0.36, 0.72, 0.2)):
        h = 0.54 if x == 0.55 else s
        K.box("cr", (s, s, h), o + V((x, y, h / 2 if x == 0.55 else z)), m["crate"], 0.02, rot=(0, 0, a))
        for k in (-1, 1):
            for q in (-1, 1):
                ca, sa = math.cos(a), math.sin(a)
                dx, dy = k * (s / 2 - 0.05), -s / 2 - 0.012
                K.box("cs", (0.10, 0.03, h + 0.01), o + V((x + dx * ca - dy * sa, y + dx * sa + dy * ca, h / 2 if x == 0.55 else z)), bm, 0.008, rot=(0, 0, a))
                dx = 0
                K.box("ct", (s, 0.03, 0.10), o + V((x - dy * sa, y + dy * ca, (h / 2 if x == 0.55 else z) + q * (h / 2 - 0.05))), bm, 0.008, rot=(0, 0, a))
    sk = P.cloth_mat("sackP", "#c9a56a", "knit")
    for x, y, z, a in ((1.75, 0.95, 0.2, 0.3), (2.05, 1.05, 0.5, 1.2), (-1.85, 0.85, 0.2, 0.9)):
        K.clay("sk", [("ball", (0, 0, 0), (0.30, 0.24, 0.22)), ("caps", (0.24, 0, 0.05), (0.38, 0, 0.12), 0.10, 0.07)], sk, voxel=0.025, smooth_it=4).location = o + V((x, y, z))
        bpy.context.scene.objects[-1].rotation_euler = (0, 0, a)
    rp = m["rope"]
    for i in range(3):
        K.tube("coil", [o + V((-3.6 + (0.34 - 0.02 * i) * math.cos(q), 0.8 + (0.34 - 0.02 * i) * math.sin(q), 0.05 + 0.085 * i)) for q in np.linspace(0, 6.1, 22)], 0.045, rp)


def hullw(x):
    u = (x + 8) / 16
    return 2.35 * (1 - abs(2 * u - 1) ** 3.0) + 0.06


def sheer(x):  # the deck line rises at both ends
    return 0.95 * abs(x / 8) ** 2.6


def ship(m, r):
    hull, dk, gold = m["hull"], m["plank"], m["gold"]

    def side(u, v):
        x = -8 + 16 * u
        a = math.pi * v
        s = math.sin(a)
        ex = abs(2 * u - 1) ** 3
        return (x + (1.6 if u > 0.5 else -0.7) * (1 - s) * ex, hullw(x) * math.copysign(abs(math.cos(a)) ** 0.55, math.cos(a)), D + 0.95 + sheer(x) - (D + 2.2 + sheer(x)) * s**0.9)

    K.sheet("hullp", side, 72, 28, hull, thick=0.10)
    K.sheet("deckp", lambda u, v: (-7.7 + 15.4 * u, (hullw(-7.7 + 15.4 * u) - 0.03) * (2 * v - 1), D + sheer(-7.7 + 15.4 * u) * 0.7), 40, 6, dk, thick=0.06, sub=0)
    for dz, w, mt in ((0.98, 0.075, m["trim"]), (0.02, 0.055, gold), (-0.75, 0.065, m["trim"])):
        for k in (-1, 1):
            pts = []
            for i in range(41):
                x = -7.95 + 15.9 * i / 40
                q = 1.0 if dz > 0 else 0.985 if dz > -0.5 else 0.94
                pts.append((x + (1.4 if x > 0 else -0.6) * abs(x / 8) ** 3 * (1 if dz > 0.5 else 0.75 if dz > -0.5 else 0.4), k * (hullw(x) * q + 0.07), D + sheer(x) + dz))
            K.tube("trimp", pts, w, mt)
    for x in (-5.0, -3.0, -1.0, 1.0, 3.0, 5.0):  # portholes
        y = -(hullw(x) + 0.02)
        K.lathe("shp", [(0, 0.05), (0.19, 0.05)], (x, y, D - 0.38), F.quiet(K.glow("shipwin", "#ffc060", 3.0)), seg=28, rot=(math.pi / 2, 0, 0))
        K.lathe("shr", [(0.18, 0), (0.19, 0.09), (0.26, 0.09), (0.28, 0)], (x, y, D - 0.38), gold, seg=32, rot=(math.pi / 2, 0, 0))
    K.tube("sprit", [(8.6, 0, D + 1.6), (13.2, 0, D + 3.9)], 0.16, m["beam"], kind="POLY")
    sail = P.cloth_mat("sailp", "#f6ead0")
    yw = math.radians(-38)
    for x, h in ((-2.2, 13.2), (3.6, 12.4)):
        K.tube("mastp", [(x, 0, D - 0.3), (x, 0, h)], 0.17, m["beam"], kind="POLY")
        for z0, z1, w in ((D + 3.0, D + 6.4, 3.1), (D + 6.8, D + 9.0, 2.3)):
            s = K.sheet("sailp", lambda u, v, z0=z0, z1=z1, w=w: (0.35 + 0.95 * math.sin(math.pi * v) * (1 - (2 * u - 1) ** 2 * 0.6), (2 * u - 1) * K.mix(w, w * 0.86, v), K.mix(z0, z1, v) + 0.18 * (1 - v) * (2 * u - 1) ** 2), 18, 12, sail, thick=0.03)
            s.location, s.rotation_euler = (x, 0, 0), (0, 0, yw)
            c, q = math.cos(yw), math.sin(yw)
            K.tube("yardp", [(x + 0.25 * c + w * q, 0.25 * q - w * c, z1), (x + 0.25 * c - w * q, 0.25 * q + w * c, z1)], 0.09, m["beam"], kind="POLY")
        K.lathe("nest", [(0, 0), (0.42, 0), (0.55, 0.55), (0.51, 0.55), (0.40, 0.05)], (x, 0, D + 9.4), m["crate"], seg=24)
        for k in (-1, 1):  # shrouds
            for j in range(3):
                K.tube("shroud", [(x - 0.7 + 0.7 * j, k * (hullw(x) + 0.08), D + 0.9), (x, 0, D + 7.0)], 0.022, m["rope"], kind="POLY")
            for i in range(9):
                f = i / 9
                a, b = (V((x + s_ * 0.7, k * (hullw(x) + 0.08), D + 0.9)).lerp(V((x, 0, D + 7.0)), 0.04 + 0.85 * f) for s_ in (-1, 1))
                K.tube("ratl", [a, b], 0.014, m["rope"], kind="POLY")
    # the flag: a parrot's skull would give it away, so plain black with a bone-white heart... no: crossed bones
    fl = K.empty("flagp", (-2.2, 0, 13.0))
    K.sheet("flagm", lambda u, v: (-2.3 * u, 0.22 * math.sin(6 * u) * u, -1.4 * v * (1 - 0.1 * u)), 20, 8, P.cloth_mat("flagc", "#1b1a22"), fl, thick=0.02)
    for k in (-1, 1):
        K.clay("flagb", [("caps", (-0.6, 0, -0.68 - k * 0.32), (-1.7, 0, -0.68 + k * 0.32), 0.09, 0.09)], K.mat("prw", "#fff8ee", 0.8, sheen=0.4), voxel=0.03, smooth_it=1, parent=fl)
    K.ball("flags", (0.30, 0.20, 0.30), (-1.15, 0, -0.60), K.mat("prw", "#fff8ee", 0.8), fl, seg=24)
    # the wheel, its axle along x, on a post
    w = r["wheel"] = K.empty("wheel", WHEEL)
    wd = m["wheelw"]
    for rr, t in ((0.52, 0.045), (0.16, 0.05)):
        K.tube("whr", [(0, rr * math.cos(2 * math.pi * i / 32), rr * math.sin(2 * math.pi * i / 32)) for i in range(32)], t, wd, w, cyclic=True)
    for i in range(8):
        a = 2 * math.pi * i / 8
        c, s = math.cos(a), math.sin(a)
        K.tube("whs", [(0, 0.05 * c, 0.05 * s), (0, 0.56 * c, 0.56 * s), (0, 0.66 * c, 0.66 * s), (0, 0.78 * c, 0.78 * s)], 0.026, wd, w, radii=[1, 1, 1.5, 1.1])
    K.ball("whc", (0.09, 0.10, 0.10), (0, 0, 0), gold, w, seg=24)
    K.box("whp", (0.26, 0.30, 1.05), WHEEL + V((-0.26, 0, -0.52)), m["beam"], 0.05)
    # the plank
    p = r["plank"] = K.empty("plankp", (0, 0, 0))
    K.box("pk", (0.46, 3.9, 0.075), (0.9, -3.75, D + 0.99), m["crate"], 0.02, p)


def harbour(m, r):
    rng = random.Random(8)
    e = r["dock"] = K.empty("dock", (0, 0, 0))
    for i in range(34):
        K.box("dk", (0.42, 3.9, 0.10), (-7.6 + 0.445 * i, -8.4 + rng.uniform(-0.03, 0.03), DOCK - 0.05 + rng.uniform(-0.008, 0.006)), m["plank"], 0.018, e)
    for x in (-6.2, -2.4, 1.15, 4.8):
        K.tube("pile", [(x, -6.40, -1.5), (x, -6.40, DOCK - 0.1)], 0.17, m["beam"], e, kind="POLY")
    K.box("dkb", (15.4, 0.20, 0.26), (0, -6.52, DOCK - 0.22), m["beam"], 0.04, e)
    ir = K.mat("bollm", "#2c3a48", 0.38, metal=0.6, coat=0.4)
    K.lathe("boll", [(0, 0), (0.26, 0), (0.25, 0.05), (0.145, 0.10), (0.135, 0.36), (0.20, 0.44), (0.235, 0.52), (0.19, 0.60), (0, 0.63)], BOLL, ir, e, seg=40)
    rp = m["rope"]
    for i in range(3):
        K.tube("knot", [BOLL + V((0.185 * math.cos(q), 0.185 * math.sin(q), 0.16 + 0.080 * i + 0.012 * q)) for q in np.linspace(0, 6.28, 20)], 0.045, rp, e)
    a, b = BOLL + V((0.17, 0.10, 0.28)), V((3.3, -hullw(3.3) - 0.10, D + 0.85))
    K.tube("moor", [a.lerp(b, t) + V((0, 0, -0.55 * 4 * t * (1 - t) * 0.5)) for t in [i / 14 for i in range(15)]], 0.048, rp, e)
    for i in range(3):
        K.tube("coil2", [V((2.3 + (0.40 - 0.03 * i) * math.cos(q), -7.6 + (0.40 - 0.03 * i) * math.sin(q), DOCK + 0.05 + 0.085 * i)) for q in np.linspace(0, 6.1, 22)], 0.045, rp, e)
    # the town on the other side of the harbour
    t = r["town"] = K.empty("town", (0, 0, 0))
    gr = K.mat("hillp", "#6f9a4a", 0.95, bump=(18, 0.6))
    for x, y, a, b_, h in ((-30, 66, 30, 14, 13), (2, 74, 34, 16, 18), (36, 66, 32, 14, 12), (-70, 72, 34, 16, 9), (76, 74, 34, 16, 10)):
        K.ball("hill", (a, b_, h), (x, y, -1), gr, t, seg=48)
    K.box("quay", (120, 6, 2.6), (0, 47, 0.2), K.mat("quaym", "#b9a48a", 0.8, bump=(30, 0.4)), 0.1, t)
    wg = F.quiet(K.glow("townw", "#ffd070", 2.6))
    roof = [K.mat(f"rf{i}", c, 0.7, bump=(40, 0.5)) for i, c in enumerate(("#c4492f", "#a83a30", "#d0673a"))]
    wal = [K.mat(f"wl{i}", c, 0.8) for i, c in enumerate(("#fff1d8", "#ffd9a0", "#f6b7a0", "#bfe0e8", "#fbe28a", "#f2a58a"))]
    x = -42.0
    i = 0
    while x < 42:
        for row, (y, z) in enumerate(((49.5, 1.4), (55.0, 5.2))):
            w, h = rng.uniform(3.4, 5.0), rng.uniform(4.0, 6.6)
            xx = x + row * 2.2
            c = V((xx, y, z))
            K.box("hs", (w, 4, h), c + V((0, 0, h / 2)), wal[(i * 2 + row) % 6], 0.05, t)
            K.sheet("hr", lambda u, v, w=w: ((2 * u - 1) * (w / 2 + 0.3), -2.4 + 4.8 * v, 1.9 * (1 - abs(2 * u - 1))), 2, 2, roof[(i + row) % 3], t, thick=0.25, sub=0).location = c + V((0, 0, h))
            for a in (-0.25, 0.25):
                for q in (0.32, 0.72):
                    K.box("hwn", (0.75, 0.1, 1.05), c + V((a * w, -2.03, q * h)), wg if rng.random() < 0.6 else K.mat("winb", "#4a6a80", 0.2, coat=0.6), 0.02, t)
            i += 1
        x += rng.uniform(4.4, 5.6)


class Sea(I.Sea):
    """The same water, with a ship in it."""

    def set(self, t, c=(0, 0), amp=0.5, rings=()):
        x, y = self.x + c[0], self.y + c[1]
        z = I.sea_height(x, y, t, amp, self.gap)
        crest = np.clip((z - 0.42 * max(amp, 0.6)) / (0.35 * max(amp, 0.6)), 0, 1)
        w = 2.1 * np.clip(1 - np.abs(np.clip(x / 8.2, -1, 1)) ** 3, 0, 1)
        d = np.hypot(np.maximum(np.abs(x) - 8.0, 0), np.maximum(np.abs(y) - w, 0))
        fo = 0.25 * crest + 0.45 * np.exp(-((d / 0.7) ** 2)) * (0.7 + 0.3 * np.sin(4 * d - 2 * t))
        for q in rings:
            g = np.exp(-(((np.hypot(x - q[0], y - q[1]) - q[2]) / q[3]) ** 2))
            fo += q[4] * g
            z += 0.10 * q[4] * g
        me = self.ob.data
        me.vertices.foreach_set("co", np.stack((x, y, z), -1).astype(np.float32).ravel())
        at = me.attributes
        for nm, q in (("foam", np.clip(fo, 0, 1)), ("deep", np.ones_like(z) * 0.8), ("glow", 0 * z), ("thin", np.ones_like(z))):
            at[nm].data.foreach_set("value", q.astype(np.float32).ravel())
        me.update()
        self.nt.nodes["time"].outputs[0].default_value = 0.35 * t


def build():
    r = {}
    S = K.scan
    m = {
        "gold": K.mat("goldm", "#e3ad3c", 0.22, metal=1.0),
        "black": K.mat("blackb", "#17151a", 0.35, coat=0.4),
        "plank": S("plankP", "wood_planks", 1.9, tint="#ffd9ac", fallback="#9a6a3c", rough=0.55),
        "beam": S("beamP", "rough_wood", 1.3, tint="#d09a68", fallback="#5a3820", rough=0.6),
        "crate": S("crateP", "rough_wood", 0.9, tint="#ffd49a", fallback="#b98a50", rough=0.6),
        "hull": S("hullP", "wood_planks", 3.2, tint="#c88a56", fallback="#7a4a28", rough=0.45, coat=0.2),
        "bar": S("barP", "rough_wood", 0.7, tint="#ffc888", fallback="#a0672f", rough=0.5, coat=0.15),
        "wheelw": K.mat("wheelm", "#8a4a22", 0.35, coat=0.5, bump=(60, 0.3)),
        "hoop": K.mat("hoopm", "#5a6470", 0.38, metal=0.8, bump=(50, 0.3)),
        "trim": K.mat("trimP", "#b8302a", 0.4, coat=0.4),
        "rope": K.mat("ropeF", "#c9a468", 0.9, bump=(80, 0.8)),
    }
    r["mouse"] = R.mouse(m)
    for o in (r["mouse"]["helm"],):
        b = o.data.materials[0].node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*K.lin("#20202a"), 1)
    hold(m, r)
    r["bars"], r["lids"] = [], []
    for i, p in enumerate(BAR):
        b = barrel(f"bar{i}", m["bar"], m["hoop"])
        b.location, b.rotation_euler = p, (0, 0, 0.7 * i)
        r["bars"].append(b)
        r["lids"].append(lid(f"lid{i}", m["bar"], m["hoop"]))
    r["parrot"] = Parrot()
    r["shad"], r["sharm"], r["shadm"] = shadow()
    r["cheese"] = cheese()
    r["lant"], r["lantm"] = lantern("lantern")
    ship(m, r)
    harbour(m, r)
    F.world(r)
    r["sea"] = Sea()
    r["drops"] = I.Drops("drops", F.quiet(K.mat("dropF", "#d8f4fa", 0.06, coat=1.0, emit=0.10)), 1200)
    r["gull"] = F.gull()
    fm = K.mat("finm", "#5f7486", 0.35, coat=0.5)
    r["fins"] = []
    for i in range(3):
        e = K.empty(f"fin{i}", FAR)
        K.sheet("finp", lambda u, v: (0.05 * math.sin(math.pi * u) * (1 - v), (u - 0.5) * 0.95 * (1 - v) ** 0.8 + 0.42 * v**1.3, -0.35 + 1.15 * v), 14, 14, fm, e, thick=0.09)
        r["fins"].append(e)
    s = r["sword"] = K.empty("sword", FAR)  # its point at the origin, the blade along +y
    K.sheet("swbl", lambda u, v: (0.005 * math.sin(math.pi * u), 1.15 * v, (u - 0.5) * 0.085 * min(1, 0.05 + 5 * v) + 0.16 * v * v), 6, 24, K.mat("steelp", "#dfe6ee", 0.16, metal=1.0), s, thick=0.012)
    A = K.area
    r["lamps"] = {
        "lant": K.point("lantL", FAR, 0, "#ffb866", 0.07),
        "moon": A("moonL", H + V((-2.3, -3.4, 2.3)), H + V((0.2, 0.2, 0.9)), 1.8, 0, "#b9b4ff"),
        "back": A("backL", H + V((2.9, 1.4, 3.0)), H + V((0, 0.2, 1.0)), 1.0, 0, "#8fb0ff"),
        "wall": A("wallL", H + V((0.0, 0.6, 3.15)), H + V((0, 2.6, 1.5)), 1.8, 0, "#ffb060"),
        "key": A("keyF", FAR, (0, 0, 0), 9.0, 0, "#9fc0ff"),
        "char": K.point("charF", FAR, 0, "#ffd9a8", 0.12),
    }
    r["lamps"]["key"].visible_glossy = False
    r["sun"] = K.link(bpy.data.objects.new("sunF", bpy.data.lights.new("sunF", "SUN")))
    r["sun"].data.angle = 0.03
    return m, r
