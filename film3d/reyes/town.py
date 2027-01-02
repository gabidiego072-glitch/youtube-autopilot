"""The set and cast of "¿Y si los Reyes Magos se pierden y llaman a tu puerta?": a living room on the night of January the 5th
(origin; back wall at y = WY with the street door at x = DX), the street outside (STR), three kings and their camel."""

from __future__ import annotations

import math
import random
from pathlib import Path

import bpy

from film3d.bunker import room as R
from film3d.faro import tower as F
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P
from film3d.piramide import tomb as W
from film3d.tanques import city as CT

V, FAR = K.V, R.FAR
WY, DX, DW, DH = 2.6, -1.15, 0.80, 2.62  # back wall, middle of the door, half its width, its height
TABLE, SOFA, CLOCK = V((1.0, -0.35, 0)), V((1.25, 1.95, 0)), V((0.14, WY - 0.05, 2.12))
STR = V((100, 0, 0))
YOU = {**R.YOU, "top": "#ff8f3a", "trousers": "#ff8f3a", "shoes": "#4f8fe0", "sole": "#2f5fa8", "scarf": None, "hand": 1.35}
KING = {**R.SARGE, "scarf": None, "stache": True, "beard": True, "hand": 1.35}
MEL = {**KING, "name": "mel", "skin": "#f0bf9d", "hair": "#f4f1ea", "iris": "#3f7fb8", "top": "#c9182f", "trousers": "#8a1022", "shoes": "#d8a63a", "sole": "#7a4a1a", "belly": (0.245, 0.195)}
GAS = {**KING, "name": "gas", "skin": "#e5a37e", "hair": "#a8481c", "iris": "#3f7f3a", "top": "#159a5c", "trousers": "#0d6a40", "shoes": "#8a4b32", "sole": "#4a2a1a", "belly": (0.20, 0.15)}
BAL = {**KING, "name": "bal", "skin": "#7a4a2e", "hair": "#1d1512", "iris": "#4a2a14", "top": "#3b49d8", "trousers": "#2733a0", "shoes": "#d8a63a", "sole": "#7a4a1a", "belly": (0.215, 0.165)}
BEARD = {"mel": 2, "gas": 1, "bal": 0}


class Me(R.Soldier):
    """You, in pyjamas."""

    def _hair_dad(self, R_):
        super()._hair_dad(R_)
        for o in [*self.helmet.children, self.helmet]:
            bpy.data.objects.remove(o)
        m, lt = P.cloth_mat("ncapR", "#ff8f3a", "knit"), P.cloth_mat("ncapL", "#fff2d6", "knit")
        e = self.helmet = K.empty("you_cap", (0, 0.05 * R_, 0.46 * R_), self.hroot)
        e.rotation_euler = (math.radians(-10), 0, 0)
        K.clay("nc", [("ball", (0, 0, 0.12 * R_), (1.04 * R_, 1.0 * R_, 0.50 * R_)), ("caps", (0, 0, 0.4 * R_), (0.75 * R_, 0, 0.95 * R_), 0.55 * R_, 0.30 * R_), ("caps", (0.75 * R_, 0, 0.95 * R_), (1.35 * R_, -0.1 * R_, 0.45 * R_), 0.30 * R_, 0.12 * R_)], m, voxel=0.035 * R_, smooth_it=6, parent=e)
        K.lathe("ncr", [(1.02, -0.14), (1.14, -0.10), (1.14, 0.10), (1.02, 0.14)], (0, 0, 0), lt, e, scale=R_)
        K.ball("ncp", 0.20 * R_, (1.40 * R_, -0.1 * R_, 0.34 * R_), lt, e)

    def dress(self):
        pass

    def _body(self):
        super()._body()
        for q in ("_top", "_tro"):
            BL.stripes(bpy.data.materials["you" + q], "#f0762a", "#ffe9c4", 8)


class King(R.Soldier):
    """A king: crown (Baltasar's on a turban), long beard, a robe to the ground and a cape."""

    def _hair_dad(self, R_):
        super()._hair_dad(R_)
        n = self.c["name"]
        for o in [*self.helmet.children, self.helmet]:
            bpy.data.objects.remove(o)
        for i, b in enumerate(self.beards):
            b.hide_render = i != BEARD[n]
        e = self.helmet = K.empty(n + "_crown", (0, 0.05 * R_, 0.52 * R_), self.hroot)
        e.rotation_euler = (math.radians(-9), 0, 0)
        s = 1.0
        if n == "bal":
            cl, c2 = P.cloth_mat("turban", "#f6ecd8", "knit"), P.cloth_mat("turban2", "#3b49d8", "knit")
            for i, (z, r_, tx, ty) in enumerate(((0.0, 1.06, 6, 5), (0.20, 1.04, -7, -8), (0.40, 0.92, 8, -5), (0.58, 0.72, -5, 7))):
                t = K.tube("turb", [(r_ * R_ * math.cos(a), r_ * R_ * math.sin(a), z * R_) for a in [q * math.pi / 12 for q in range(24)]], 0.20 * R_, (cl, c2)[i == 1], e, cyclic=True)
                t.rotation_euler = (math.radians(tx), math.radians(ty), 0)
            K.ball("turbt", (0.72 * R_, 0.72 * R_, 0.42 * R_), (0, 0, 0.50 * R_), cl, e)
            s, z0 = 0.66, 0.74
        else:
            z0 = 0.02
            K.ball(n + "_velvet", (0.86 * R_, 0.86 * R_, 0.62 * R_), (0, 0, 0.18 * R_), K.mat(n + "_velv", {"mel": "#7a1fa0", "gas": "#c9182f"}[n], 0.8, sheen=0.9), e)
        crown(n, e, R_ * s, z0 * R_, {"mel": "#e0203a", "gas": "#22b06a", "bal": "#3f6bff"}[n])

    def dress(self):
        n, c = self.c["name"], self.c
        self.robe = K.empty(n + "_robe", FAR)
        m, trim = P.cloth_mat(n + "_robem", c["top"], "knit"), K.mat("goldtrim", "#f0b93a", 0.3, metal=0.8, bump=(60, 0.3))
        bx, by = c["belly"]

        def skirt(u, v, k=1.0):
            a = 2 * math.pi * u
            w = v**0.75
            f = 1 + 0.055 * w * math.sin(9 * a)
            return ((bx * 1.08 + 0.15 * w) * k * f * math.cos(a), (by * 1.12 + 0.17 * w) * k * f * math.sin(a), 0.10 - 0.84 * v)

        K.sheet(n + "_skirt", skirt, 72, 16, m, self.robe, thick=0.014)
        K.tube(n + "_hem", [skirt(i / 72, 0.985, 1.015) for i in range(72)], 0.026, trim, self.robe, cyclic=True)
        K.tube(n + "_sash", [(bx * 1.12 * math.cos(a), by * 1.18 * math.sin(a), 0.09) for a in [i * math.pi / 18 for i in range(36)]], 0.034, trim, self.robe, cyclic=True)
        K.sheet(n + "_front", lambda u, v: V(skirt(0.75 + 0.05 * (u - 0.5) * (1 + v), v, 1.045)), 6, 16, trim, self.robe, thick=0.006)
        cm = K.mat(n + "_capem", {"mel": "#7a1fa0", "gas": "#d9772a", "bal": "#d31f4a"}[n], 0.75, sheen=0.9)
        self.cape = cape(n + "_cape", cm)


def crown(n, parent, R_, z0, gem):
    g, j = K.mat("kgold", "#ffc93c", 0.34, metal=0.75, emit=0.22), K.mat("gem" + gem[1:], gem, 0.05, coat=1.0, emit=0.25)
    pts, N = [], 8
    K.lathe(n + "_band", [(1.00, 0.0), (1.10, 0.0), (1.11, 0.30), (1.03, 0.30)], (0, 0, z0), g, parent, scale=R_, seg=64)
    for z in (0.02, 0.28):
        K.tube(n + "_rim", [(1.09 * R_ * math.cos(a), 1.09 * R_ * math.sin(a), z0 + z * R_) for a in [i * math.pi / 16 for i in range(32)]], 0.045 * R_, g, parent, cyclic=True)
    for i in range(N):
        a = 2 * math.pi * i / N - math.pi / 2
        c, t = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        vs = []
        for dr in (-0.035, 0.035):
            vs += [tuple((c * (1.07 + dr) + t * x + V((0, 0, z))) * R_ + V((0, 0, z0))) for x, z in ((-0.36, 0.26), (0.36, 0.26), (0.0, 0.92))]
        BL.mesh(n + "_pt", vs, [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], g, smooth=False, parent=parent)
        K.ball(n + "_tip", 0.085 * R_, c * 1.07 * R_ + V((0, 0, z0 + 0.95 * R_)), g, parent, seg=16)
        K.ball(n + "_gem", (0.10 * R_, 0.10 * R_, 0.10 * R_), c * 1.11 * R_ + V((0, 0, z0 + 0.15 * R_)), j, parent, seg=16)
    _ = pts


def cape(name, m):
    e = K.empty(name, FAR)
    ln, wd = 1.16, 0.33

    def fn(u, v):
        q = min(1, 2.6 * v) ** 0.6
        a = (2 * u - 1) * (2.05 - 0.75 * v)
        return ((0.16 + (wd - 0.16) * q + 0.12 * v) * math.sin(a), 0.02 + (0.13 + 0.15 * q + 0.20 * v * v) * math.cos(a) + 0.02 * math.sin(18 * u) * v, 0.02 - 0.16 * min(1, 2.6 * v) ** 1.5 * abs(math.sin((2 * u - 1) * 1.5)) ** 1.5 - ln * v)

    K.sheet(name + "m", fn, 44, 20, m, e, thick=0.02)
    fur = K.mat("ermine", "#fffaf0", 0.95, sheen=0.9, bump=(50, 0.8))
    K.tube(name + "h", [fn(i / 40, 1.0) for i in range(41)], 0.045, fur, e)
    K.tube(name + "c", [V(fn(i / 20, 0.02)) + V((0, 0, 0.01)) for i in range(21)], 0.055, fur, e)
    return e


def gift(name, c, rib, s=(0.3, 0.3, 0.26)):
    e = K.empty(name, FAR)
    a, b = K.mat("gf" + c[1:], c, 0.35, coat=0.4), K.mat("rb" + rib[1:], rib, 0.3, coat=0.5)
    x, y, z = s
    K.box(name + "b", s, (0, 0, z / 2), a, 0.012, e)
    K.box(name + "l", (x * 1.05, y * 1.05, z * 0.24), (0, 0, z * 0.90), a, 0.010, e)
    for q in ((x * 1.07, y * 0.17, z * 1.06), (x * 0.17, y * 1.07, z * 1.06)):
        K.box(name + "r", q, (0, 0, z * 0.52), b, 0.004, e)
    bow(name + "w", b, (0, 0, z * 1.04), 0.34 * x, e)
    return e


def bow(n, m, at, s, parent):
    e = K.empty(n, at, parent)
    for k in (-1, 1):
        K.clay(n + "l", [("caps", (0, 0, 0.2 * s), (k * 0.9 * s, 0, 0.75 * s), 0.16 * s, 0.34 * s), ("caps", (0, 0, 0.1 * s), (k * 0.75 * s, 0, 0.10 * s), 0.12 * s, 0.17 * s)], m, voxel=0.07 * s, smooth_it=2, parent=e)
    K.ball(n + "k", 0.27 * s, (0, 0, 0.24 * s), m, e, seg=16)
    return e


def sofa(c, at):
    m = K.mat("sofam", c, 0.9, sheen=0.7, bump=(70, 0.4))
    e = K.empty("sofa", at)
    K.box("s1", (2.05, 0.85, 0.30), (0, 0, 0.27), m, 0.07, e)
    K.box("s2", (2.05, 0.24, 0.62), (0, 0.36, 0.66), m, 0.10, e)
    for k in (-1, 1):
        K.box("s3", (0.24, 0.88, 0.56), (k * 1.08, 0, 0.36), m, 0.10, e)
        K.box("s4", (0.92, 0.66, 0.16), (k * 0.475, -0.06, 0.46), m, 0.06, e)
        for y in (-0.33, 0.33):
            K.lathe("sl", [(0, 0), (0.03, 0), (0.04, 0.13), (0, 0.13)], (k * 1.0, y, 0), K.mat("leg", "#5a3420", 0.4), e, seg=12)


def tree(at, m):
    g = K.mat("fir", "#1f6a3a", 0.85, sheen=0.3, bump=(18, 1.0))
    rng = random.Random(5)
    K.lathe("trunk", [(0, 0), (0.06, 0), (0.05, 0.5), (0, 0.5)], at, K.mat("trunkm", "#6a4226", 0.8), seg=12)
    vs, fs = [], []
    for i in range(1500):  # needles in bunches
        h = rng.random() ** 1.25
        a = rng.uniform(0, 6.283)
        r = (1 - h) * 0.66 * (0.55 + 0.45 * ((h * 7) % 1)) + 0.02
        c = at + V((r * math.cos(a), r * math.sin(a), 0.38 + 1.70 * h))
        o, sd = V((math.cos(a), math.sin(a), -0.35)).normalized(), V((-math.sin(a), math.cos(a), 0))
        n0 = len(vs)
        L = 0.13 + 0.07 * (1 - h)
        vs += [tuple(c + sd * 0.045), tuple(c - sd * 0.045), tuple(c + o * L), tuple(c + V((0, 0, 0.05)))]
        fs += [(n0, n0 + 1, n0 + 2), (n0, n0 + 2, n0 + 3), (n0 + 1, n0 + 3, n0 + 2)]
    BL.mesh("needles", vs, fs, g, smooth=False)
    K.lathe("core", [(0, 0.34), (0.44, 0.38), (0.30, 1.0), (0.12, 1.7), (0, 2.05)], at, g, seg=24)
    cs = ("#ff3b4e", "#ffc53a", "#3fb4ff", "#ff7ad0")
    for i in range(46):
        h = (i + 0.5) / 46
        a = i * 2.39996
        r = (1 - h) * 0.66 + 0.06
        p = at + V((r * math.cos(a), r * math.sin(a), 0.36 + 1.66 * h))
        if i % 2:
            K.ball("bulbT", 0.022, p, F.quiet(K.glow("bt" + str(i % 4), cs[i // 2 % 4], 9)), seg=10)
        else:
            K.ball("baubT", 0.052, p, K.mat("bb" + str(i // 2 % 4), cs[i // 2 % 4], 0.12, metal=0.5, coat=1.0), seg=20)
    star("tstar", at + V((0, 0, 2.20)), 0.15, F.quiet(K.glow("tstar", "#ffd45a", 6)))


def star(n, at, s, m, pts=5, k=0.45, parent=None):
    v = [(s * (1 if i % 2 == 0 else k) * math.sin(math.pi * i / pts), 0, s * (1 if i % 2 == 0 else k) * math.cos(math.pi * i / pts)) for i in range(2 * pts)]
    vs = [(x, 0, z) for x, _y, z in v] + [(0, -0.28 * s, 0), (0, 0.28 * s, 0)]
    N = 2 * pts
    o = BL.mesh(n, vs, [(i, (i + 1) % N, N) for i in range(N)] + [((i + 1) % N, i, N + 1) for i in range(N)], m, smooth=False, parent=parent)
    o.location = at
    return o


def home(m, r):
    wall = K.mat("wallpaper", "#2f8a92", 0.9, bump=(120, 0.1))
    BL.stripes(wall, "#2a7f88", "#37969c", 9, "X", "Object", 0.5)
    wh, oak = K.mat("whitew", "#f4ecdc", 0.45, coat=0.2), K.scan("oakR", "oak_veneer_01", 0.9, tint="#d99a60", fallback="#9a6434", rough=0.35, coat=0.3)
    x0, x1, H = -3.1, 3.3, 3.0
    a, b = DX - DW, DX + DW
    wx, wz, ww, wh_ = 1.25, 1.62, 1.25, 1.25  # window
    for p, q, c, d in ((x0, a, 0, H), (a, b, DH, H), (b, wx - ww / 2, 0, H), (wx + ww / 2, x1, 0, H), (wx - ww / 2, wx + ww / 2, 0, wz - wh_ / 2), (wx - ww / 2, wx + ww / 2, wz + wh_ / 2, H)):
        K.box("bw", (q - p, 0.16, d - c), ((p + q) / 2, WY + 0.08, (c + d) / 2), wall, 0.0)
    for x in (x0, x1):
        K.box("sw", (0.16, 7.2, H), (x, -0.9, H / 2), wall, 0.0)
    K.box("ceil", (6.6, 7.4, 0.1), (0.1, -0.9, H + 0.05), wh, 0.0)
    n = 16
    for i in range(n):
        K.box("plank", (6.4 / n - 0.006, 7.2, 0.08), (x0 + 6.4 / n * (i + 0.5), -0.9, -0.04), oak, 0.004)
    for p, q in ((x0, a - 0.12), (b + 0.12, x1)):  # skirting and dado
        K.box("sk", (q - p, 0.05, 0.16), ((p + q) / 2, WY - 0.02, 0.08), wh, 0.012)
        K.box("da", (q - p, 0.045, 0.06), ((p + q) / 2, WY - 0.02, 0.92), wh, 0.012)
        K.box("dp", (q - p, 0.02, 0.78), ((p + q) / 2, WY - 0.008, 0.53), wh, 0.0)
    K.box("cor", (6.4, 0.10, 0.12), (0.1, WY - 0.04, H - 0.06), wh, 0.03)
    for k in (-1, 1):  # door case
        K.box("jm", (0.12, 0.26, DH + 0.06), (DX + k * (DW + 0.05), WY + 0.04, DH / 2), wh, 0.015)
    K.box("jt", (2 * DW + 0.24, 0.26, 0.13), (DX, WY + 0.04, DH + 0.05), wh, 0.015)
    d = r["door"] = K.empty("doorR", (a + 0.02, WY - 0.02, 0))
    dm = K.mat("doorred", "#d3262f", 0.35, coat=0.5)
    K.box("dl", (2 * DW - 0.05, 0.07, DH - 0.03), (DW - 0.02, 0, DH / 2), dm, 0.01, d)
    for z, h in ((0.62, 0.86), (1.82, 1.14)):
        for k in (-1, 1):
            K.box("dpn", (0.56, 0.09, h), (DW - 0.02 + k * 0.35, 0, z), dm, 0.03, d)
    K.ball("dk", 0.045, (2 * DW - 0.18, -0.09, 1.15), m["gold"], d)
    wreath = K.empty("wreath", (DW - 0.02, -0.07, 1.78), d)
    K.tube("wr", [(0.24 * math.cos(q), 0, 0.24 * math.sin(q)) for q in [i * math.pi / 10 for i in range(20)]], 0.075, K.mat("fir", "#1f6a3a"), wreath, cyclic=True)
    # window: frame, curtains
    for p, s in (((0, 0, 0.62), (1.33, 0.1, 0.07)), ((0, 0, -0.62), (1.40, 0.2, 0.07)), ((0.62, 0, 0), (0.07, 0.1, 1.27)), ((-0.62, 0, 0), (0.07, 0.1, 1.27)), ((0, 0, 0), (0.045, 0.06, 1.24)), ((0, 0, 0.12), (1.24, 0.06, 0.045))):
        K.box("wf", s, V((wx, WY + 0.03, wz)) + V(p), wh, 0.01)
    cu = K.mat("curt", "#f2b431", 0.9, sheen=0.7, bump=(80, 0.3))
    for k in (-1, 1):
        K.sheet("curt", lambda u, v, k=k: (wx + k * (0.80 - 0.34 * u * (1 - 0.55 * math.sin(math.pi * min(1, v * 1.3)) ** 2)), WY - 0.12 + 0.035 * math.sin(26 * u), 2.50 - 1.66 * v), 50, 14, cu, thick=0.01)
    K.tube("rod", [(wx - 0.95, WY - 0.12, 2.52), (wx + 0.95, WY - 0.12, 2.52)], 0.018, m["gold"], kind="POLY")
    sofa("#e2574c", SOFA)
    for x, c in ((0.55, "#ffd23f"), (1.95, "#37b6c8")):
        K.box("cush", (0.40, 0.16, 0.38), V((x, 2.02, 0.74)), K.mat("cu" + c[1:], c, 0.9, sheen=0.8), 0.07, rot=(-0.25, 0.1, 0))
    tree(V((2.72, 1.95, 0)), m)
    rm = K.mat("rugR", "#b3253a", 0.95, sheen=0.8, bump=(90, 0.5))
    K.lathe("rug", [(0, 0.012), (1.75, 0.012), (1.78, 0.0)], (0.35, 0.1, 0), rm, seg=72)
    K.lathe("rug2", [(1.50, 0.015), (1.62, 0.015), (1.62, 0.01)], (0.35, 0.1, 0), K.mat("rugR2", "#f6dca0", 0.95, sheen=0.8), seg=72)
    # a round table with the cake
    before = set(bpy.data.objects)
    K.lathe("tab", [(0, 0.80), (0.80, 0.80), (0.83, 0.78), (0.80, 0.745), (0, 0.745)], TABLE, oak, seg=64)
    K.lathe("tabl", [(0.34, 0), (0.30, 0.04), (0.07, 0.10), (0.06, 0.5), (0.12, 0.75), (0, 0.75)], TABLE, oak, seg=32)
    K.lathe("cloth", [(0, 0.808), (0.60, 0.808), (0.60, 0.802)], TABLE, K.mat("clothw", "#fff6e6", 0.9, sheen=0.5), seg=48)
    K.lathe("plate", [(0, 0.815), (0.30, 0.815), (0.40, 0.84), (0.39, 0.85), (0.30, 0.828), (0, 0.825)], TABLE, K.mat("plateR", "#f4f7fb", 0.12, coat=1.0), seg=48)
    r["roscon"] = roscon(TABLE + V((0, 0, 0.83)))
    for x, y, c in ((-0.52, -0.16, "#37b6c8"), (0.55, 0.05, "#ffd23f"), (0.34, -0.42, "#e2574c")):
        mug(TABLE + V((x, y, 0.81)), c)
    r["table"] = K.empty("tableE")
    for o in set(bpy.data.objects) - before - {r["table"]}:
        if o.parent is None:
            o.parent = r["table"]
    # clock
    K.lathe("ckr", [(0.27, -0.05), (0.325, -0.05), (0.34, 0.0), (0.325, 0.05), (0.27, 0.05)], CLOCK, K.mat("ckred", "#d3262f", 0.3, coat=0.8), rot=(math.pi / 2, 0, 0), seg=64)
    K.lathe("ckf", [(0, 0.015), (0.285, 0.015), (0.285, 0), (0, 0)], CLOCK, K.mat("ckw", "#fffaf0", 0.4), rot=(math.pi / 2, 0, 0), seg=64)
    for i in range(12):
        q = math.pi * i / 6
        K.box("ckt", (0.028 if i % 3 == 0 else 0.014, 0.012, 0.055 if i % 3 == 0 else 0.035), CLOCK + V((0.235 * math.sin(q), -0.022, 0.235 * math.cos(q))), m["black"], 0.002, rot=(0, q, 0))
    r["hands"] = []
    for ln, w in ((0.13, 0.030), (0.195, 0.020)):
        h = K.empty("ckh", CLOCK + V((0, -0.030 - w * 0.3, 0)))
        K.box("ckhm", (w, 0.008, ln), (0, 0, ln / 2 - 0.02), m["black"], 0.003, h)
        r["hands"].append(h)
    K.ball("ckc", (0.022, 0.02, 0.022), CLOCK + V((0, -0.035, 0)), m["gold"], seg=16)
    # lamps
    for p in ((-2.65, 1.9), (3.05, -0.6)):
        K.lathe("lps", [(0, 0), (0.17, 0), (0.16, 0.03), (0.02, 0.05), (0.02, 1.45), (0, 1.45)], (*p, 0), m["gold"], seg=24)
        K.lathe("lph", [(0.26, 1.34), (0.15, 1.70), (0.145, 1.70), (0.255, 1.34)], (*p, 0), F.quiet(K.glow("lampsh", "#ffc27a", 3.2)), seg=40)
    r["slip"] = K.empty("slip", FAR)
    for k in (-1, 1):
        K.clay("slipm", [("caps", (k * 0.09, 0.08, 0.035), (k * 0.10, -0.10, 0.035), 0.05, 0.058), ("ball", (k * 0.10, -0.09, 0.06), (0.06, 0.075, 0.05))], K.mat("slm", "#4f8fe0", 0.9, sheen=0.9), voxel=0.008, smooth_it=3, parent=r["slip"])


def mug(at, c):
    m = K.mat("mg" + c[1:], c, 0.2, coat=0.8)
    K.lathe("mg", [(0, 0), (0.05, 0), (0.055, 0.01), (0.055, 0.11), (0.048, 0.11), (0.046, 0.02), (0, 0.02)], at, m, seg=28)
    K.lathe("mgc", [(0, 0.095), (0.047, 0.095), (0.047, 0.09)], at, K.mat("choco", "#5a2a14", 0.25, coat=0.5), seg=24)


def roscon(at):
    e = K.empty("roscon", at)
    dough, cream = K.mat("dough", "#d98a3a", 0.45, coat=0.35, sss=0.1, bump=(12, 0.5)), K.mat("cream", "#fff6e2", 0.6, sss=0.2)
    N = 40
    ring = lambda R_, z, n=N: [(R_ * math.cos(2 * math.pi * i / n), R_ * math.sin(2 * math.pi * i / n), z) for i in range(n)]  # noqa: E731
    K.tube("rs1", ring(0.245, 0.045), 0.068, dough, e, cyclic=True)
    K.tube("rs2", ring(0.245, 0.082), 0.066, cream, e, cyclic=True)
    K.tube("rs3", ring(0.245, 0.120), 0.072, dough, e, cyclic=True)
    rng = random.Random(4)
    for i in range(18):
        a = 2 * math.pi * i / 18
        K.ball("fr", (0.034, 0.022, 0.014), (0.245 * math.cos(a), 0.245 * math.sin(a), 0.193), K.mat("fru" + str(i % 3), ("#e0202c", "#2fae4a", "#ffb01f")[i % 3], 0.12, coat=1.0, sss=0.2), e, seg=16, rot=(0, 0, a + rng.uniform(-0.6, 0.6)))
    for _i in range(70):
        a, q = rng.uniform(0, 6.28), rng.uniform(-0.05, 0.05)
        K.box("sug", (0.010,) * 3, ((0.245 + q) * math.cos(a), (0.245 + q) * math.sin(a), 0.120 + math.sqrt(0.072**2 - q * q) + 0.002), K.mat("sugar", "#ffffff", 0.4), 0.002, e, rot=(q * 9, a, 0), seg=1)
    return e


def slice_(n):
    e = K.empty(n, FAR)
    d, c = K.mat("dough", "#d98a3a"), K.mat("cream", "#fff6e2")
    K.clay(n + "a", [("caps", (-0.05, 0, 0), (0.05, 0, 0), 0.046, 0.046)], d, voxel=0.01, smooth_it=3, parent=e)
    K.clay(n + "b", [("caps", (-0.055, 0, 0.040), (0.055, 0, 0.040), 0.040, 0.040)], c, voxel=0.01, smooth_it=3, parent=e)
    K.clay(n + "c", [("caps", (-0.05, 0, 0.080), (0.05, 0, 0.080), 0.046, 0.046)], d, voxel=0.01, smooth_it=3, parent=e)
    K.ball(n + "d", (0.025, 0.018, 0.012), (0, 0, 0.126), K.mat("fru0", "#e0202c"), e, seg=14)
    return e


def street(m, r):
    c = CT.mats()
    rng = random.Random(12)
    o = STR
    K.box("stF", (9.0, 60, 0.2), o + V((0, 18, -0.10)), c["cob"], 0.0)
    for k in (-1, 1):
        K.box("stW", (0.95, 60, 0.28), o + V((k * 3.0, 18, -0.03)), c["pave"], 0.03)
        y = -7.0
        for i, (w, h) in enumerate(((4.8, 6.6), (4.6, 7.8), (5.0, 6.2), (4.6, 8.2), (5.0, 6.8), (4.8, 7.6), (5.0, 6.4), (5.2, 8.0))):
            CT.house(c, rng, o + V((k * 5.15, y + w / 2, 0)), w, 3.6, h, -90 * k, i + 2 * (k > 0), lit=0.42)
            y += w + 0.02
    for x, w, h in ((-5, 6.5, 7.6), (1.6, 6.4, 6.8), (8, 6, 7.9)):
        CT.house(c, rng, o + V((x, 36, 0)), w, 4, h, 0, 3, lit=0.5)
    cs = ("#ff4a4a", "#ffc53a", "#45c8ff", "#6ee06a")  # strings of light from house to house
    for j in range(6):
        y = -3 + 5.2 * j
        pts = [o + V((-3.3 + 6.6 * i / 20, y, 5.1 - 0.75 * math.sin(math.pi * i / 20))) for i in range(21)]
        K.tube("wire", pts, 0.012, c["black"])
        for i, p in enumerate(pts[1:-1]):
            K.ball("lb", 0.065, p + V((0, 0, -0.08)), F.quiet(K.glow("lb" + str(i % 4), cs[i % 4], 10)), seg=12)
    # what you see from the door of the house
    K.box("stH", (40, 16, 0.2), (0, 11.0, -0.16), c["cob"], 0.0)
    for x, w, h in ((-9.2, 5, 6.6), (-4.1, 5, 7.4), (0.9, 4.8, 6.2), (5.9, 5, 7.6)):
        CT.house(c, rng, V((x, 13, -0.1)), w, 3.6, h, 0, int(x) % 6, lit=0.5)
    r["star"] = star("guide", FAR, 1.0, F.quiet(K.glow("guide", "#fff0b0", 14)), 4, 0.22)


def build():
    r = {}
    m = {
        "gold": K.mat("goldm", "#f0b93a", 0.22, metal=1.0),
        "black": K.mat("blackb", "#17151a", 0.35, coat=0.4),
        "red": K.mat("camrug", "#c9182f", 0.85, sheen=0.7, bump=(40, 0.3)),
        "onyx": K.mat("onyx", "#1b1a20", 0.22, coat=0.6),
    }
    r["mouse"] = R.mouse(m)
    h = r["mouse"]["helm"]
    for o in h.children:
        bpy.data.objects.remove(o)
    e = K.empty("mcrown", FAR)  # the mouse is a king too
    crown("mc", e, 0.030, 0.010, "#e0203a")
    bpy.data.objects.remove(h)
    r["mouse"]["helm"] = e
    home(m, r)
    street(m, r)
    r["camel"] = W.Camel(m)
    nk = r["camel"].neck
    for z, s in ((0.34, 0.150), (0.42, 0.145)):
        K.tube("collar", [(s * math.cos(a), -0.30 + s * math.sin(a), z) for a in [i * math.pi / 10 for i in range(20)]], 0.022, m["gold"], nk, cyclic=True)
    r["bow"] = bow("cbow", K.mat("bowred", "#ff2f4e", 0.3, coat=0.6), (0, -0.50, 0.34), 0.26, nk)
    # the map
    e = r["map"] = K.empty("map", FAR)
    mm = K.mat("mapm", "#ffffff", 0.8)
    nt = mm.node_tree
    im, tc, mp = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    im.image = bpy.data.images.load(str(Path(__file__).parent / "map.jpg"))
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    mp.inputs["Rotation"].default_value = (-math.pi / 2, 0, 0)
    nt.links.new(mp.outputs[0], im.inputs[0])
    nt.links.new(im.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    K.sheet("mapp", lambda u, v: (0.92 * (u - 0.5), 0.035 * math.sin(3 * math.pi * u) * 0.5, 0.66 * (v - 0.5)), 30, 6, mm, e, thick=0.004)
    for k in (-1, 1):
        K.tube("mapr", [(k * 0.47, 0, -0.35), (k * 0.47, 0, 0.35)], 0.024, K.mat("mapw", "#8a4f24", 0.5), e, kind="POLY")
        for z in (-0.37, 0.37):
            K.ball("mapk", 0.035, (k * 0.47, 0, z), m["gold"], e, seg=16)
    r["slices"] = [slice_(f"sl{i}") for i in range(3)]
    r["bean"] = K.clay("bean", [("caps", (-0.022, 0, 0), (0.022, 0, 0.0), 0.024, 0.024), ("ball", (0, 0, 0.010), (0.03, 0.02, 0.02))], K.mat("beanm", "#b9803c", 0.25, coat=0.9), voxel=0.005, smooth_it=3)
    cs = (("#e2352f", "#ffd23f"), ("#2f8fe0", "#ffffff"), ("#35b26a", "#ff4f7a"), ("#ffb52e", "#7a2bd0"), ("#a04be0", "#ffe14a"), ("#ff6fae", "#ffffff"))
    rng = random.Random(7)
    r["gifts"] = [gift(f"gift{i}", *cs[i % 6], s=(rng.uniform(0.26, 0.40), rng.uniform(0.26, 0.36), rng.uniform(0.18, 0.30))) for i in range(22)]
    F.world(r)
    A = K.area
    r["lamps"] = {
        "room": A("roomL", (0.3, -0.6, 2.9), (0.3, 0.8, 0.8), 2.6, 0, "#ffe8cc"),
        "side": A("sideL", (-2.6, -2.2, 2.2), (0.2, 1.0, 1.2), 1.4, 0, "#ffc488"),
        "door": A("doorL", (DX, WY + 1.9, 2.5), (DX, WY - 1.0, 0.9), 1.5, 0, "#8fb0ff"),
        "fill": A("fillL", FAR, (0, 0, 0), 2.0, 0, "#c9d4ff"),
        "char": K.point("charF", FAR, 0, "#ffdcb0", 0.14),
        "st": A("stL", STR + V((0, 8, 6.5)), STR + V((0, 8, 0)), 6.0, 0, "#ffd0a0"),
        "back": A("backL", FAR, (0, 0, 0), 1.6, 0, "#ffc890"),
    }
    K.point("treeL", (2.3, 1.3, 1.4), 22, "#ffb070", 0.2)
    r["sun"] = K.link(bpy.data.objects.new("sunF", bpy.data.lights.new("sunF", "SUN")))
    r["sun"].data.angle = 0.02
    return m, r
