"""The sets and cast of "100 días escondido en un centro comercial": the hall (H) with the claw machine and the dinner,
the shop window (W), the bed shop (B) and the camping shop (C)."""

from __future__ import annotations

import math
import random

import bpy

from film3d.bunker import room as R
from film3d.carcel import cast as CC
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P

V, FAR = K.V, R.FAR
W, H, B, C = V((0, 0, 0)), V((30, 0, 0)), V((60, 0, 0)), V((90, 0, 0))
CLAW = H + V((0, -9, 0))  # its own dark corner of the hall
YOU = {**R.YOU, "top": "#2f74b5", "trousers": "#39404f", "shoes": "#e9e4da", "sole": "#d8432e", "scarf": "#d23a2a"}
PYJ = {**CC.GUARD, "name": "pyj", "top": "#8fc4e8", "trousers": "#8fc4e8", "shoes": "#f0a8b8", "sole": "#d98a9c"}
DUM = {**P.DAD, "skin": "#e9dcc8", "shoes": "#e9dcc8", "sole": "#d8c8b0", "stache": False, "beard": False, "hand": 1.35}
DUM1 = {**DUM, "name": "dum1", "top": "#f2b530", "trousers": "#7a3f8f", "hatc": "#c93a5a"}
DUM2 = {**DUM, "name": "dum2", "top": "#e2574c", "trousers": "#2f6f6a", "hatc": "#2f8f8a"}


class You(R.Soldier):
    def _hair_dad(self, R_):
        super()._hair_dad(R_)
        for o in [*self.helmet.children, self.helmet]:
            bpy.data.objects.remove(o)
        n = self.c["name"]
        e = self.helmet = K.empty(n + "_hat", (0, 0.05 * R_, 0.46 * R_), self.hroot)
        e.rotation_euler = (math.radians(-10), 0, 0)
        if n == "you":  # a woollen hat with a pompom
            m, lt = P.cloth_mat("beanie", "#e8a92e", "knit"), P.cloth_mat("beanie2", "#f4e6c4", "knit")
            K.lathe("bn", [(0, 0.72), (0.45, 0.66), (0.85, 0.44), (1.04, 0.12), (1.06, -0.02)], (0, 0, 0), m, e, scale=R_)
            K.lathe("bnr", [(1.02, -0.10), (1.13, -0.06), (1.14, 0.12), (1.04, 0.17)], (0, 0, 0), lt, e, scale=R_)
            K.ball("bnp", 0.24 * R_, (0, 0, 0.84 * R_), lt, e)
        else:  # the night cap, hanging to one side
            m, lt = P.cloth_mat("ncap", "#8fc4e8", "knit"), P.cloth_mat("beanie2", "#f4e6c4", "knit")
            K.clay("nc", [("ball", (0, 0, 0.12 * R_), (1.04 * R_, 1.0 * R_, 0.50 * R_)), ("caps", (0, 0, 0.4 * R_), (0.75 * R_, 0, 0.95 * R_), 0.55 * R_, 0.30 * R_), ("caps", (0.75 * R_, 0, 0.95 * R_), (1.35 * R_, -0.1 * R_, 0.45 * R_), 0.30 * R_, 0.12 * R_)], m, voxel=0.035 * R_, smooth_it=6, parent=e)
            K.lathe("ncr", [(1.02, -0.14), (1.14, -0.10), (1.14, 0.10), (1.02, 0.14)], (0, 0, 0), lt, e, scale=R_)
            K.ball("ncp", 0.20 * R_, (1.40 * R_, -0.1 * R_, 0.34 * R_), lt, e)

    def dress(self):
        if self.c["name"] == "you":
            super().dress()

    def _body(self):
        super()._body()
        if self.c["name"] == "pyj":
            for q in ("_top", "_tro"):
                BL.stripes(bpy.data.materials["pyj" + q], "#5f9fd0", "#e8f2f8", 8)


class Dummy(P.Person):
    """A shop dummy: no hair, no brows, a hat."""

    def _hair_dad(self, R_):
        m = P.cloth_mat("dh" + self.c["name"], self.c["hatc"], "knit")
        K.ball("dbase", (0.97 * R_, 0.94 * R_, 0.86 * R_), (0, 0.10 * R_, 0.20 * R_), K.mat("dskin", "#e9dcc8", 0.35, coat=0.3), self.hroot)
        e = K.empty("dhat", (0, 0.04 * R_, 0.52 * R_), self.hroot)
        e.rotation_euler = (math.radians(-10), math.radians(9), 0)
        K.lathe("dh", [(0, 0.62), (0.6, 0.60), (0.86, 0.48), (0.98, 0.05), (1.62, -0.06), (1.62, -0.10), (0.95, -0.03)], (0, 0, 0), m, e, scale=R_)
        self.beards = []

    def dress(self):
        for b in self.brows.values():
            for o in [b, *b.children_recursive]:
                o.scale = (0.001,) * 3


def checker(name, a, b, size, rough=0.16):
    m = K.mat(name, a, rough, coat=0.25)
    nt = m.node_tree
    tc, ch = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = 1 / size
    ch.inputs["Color1"].default_value, ch.inputs["Color2"].default_value = (*K.lin(a), 1), (*K.lin(b), 1)
    ad = nt.nodes.new("ShaderNodeVectorMath")
    ad.inputs[1].default_value = (0.013, 0.013, 0.37)
    nt.links.new(tc.outputs["Object"], ad.inputs[0])
    nt.links.new(ad.outputs[0], ch.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def quiet(m):
    m.cycles.emission_sampling = "NONE"
    return m


def teddy(name, colour, parent=None):
    """Sits looking along -y, 0.34 tall."""
    f, l_ = K.mat("td" + colour[1:], colour, 0.9, sheen=0.8, bump=(45, 0.5)), K.mat("tdl", "#f0dcb8", 0.9, sheen=0.6)
    e = K.empty(name, FAR, parent)
    K.clay(name + "b", [("ball", (0, 0, 0.09), (0.085, 0.075, 0.095)), ("ball", (0, -0.01, 0.235), (0.080, 0.072, 0.072)), *[q for k in (-1, 1) for q in (("ball", (k * 0.062, 0, 0.300), (0.030, 0.016, 0.030)), ("caps", (k * 0.07, -0.02, 0.14), (k * 0.13, -0.07, 0.09), 0.032, 0.030), ("caps", (k * 0.05, -0.04, 0.035), (k * 0.085, -0.14, 0.035), 0.040, 0.038))]], f, voxel=0.007, smooth_it=4, parent=e)
    K.ball("tdm", (0.036, 0.028, 0.028), (0, -0.076, 0.218), l_, e, seg=16)
    bk = K.mat("blackb", "#17151a", 0.35, coat=0.4)
    K.ball("tdn", (0.013, 0.009, 0.010), (0, -0.103, 0.228), bk, e, seg=12)
    for k in (-1, 1):
        K.ball("tde", 0.0105, (k * 0.030, -0.072, 0.252), bk, e, seg=12)
    return e


def copy(src, at, yaw=0, s=1.0, pitch=0, roll=0):
    """The same meshes again, as one more object tree."""
    e = K.empty(src.name + "c", at)
    e.rotation_euler, e.scale = (pitch, roll, yaw), (s, s, s)
    for o in src.children:
        n = o.copy()
        K.link(n, e)
    return e


def popcorn(m):
    ob = K.clay("corn", [("ball", (0, 0, 0), 0.013), ("ball", (0.012, 0.004, 0.004), 0.011), ("ball", (-0.008, 0.010, 0.005), 0.012), ("ball", (0.0, -0.010, 0.009), 0.011)], m, voxel=0.0035, smooth_it=1)
    ob.location = FAR
    return ob


def bucket(corn, full=True):
    e = K.empty("bucket", FAR)
    m = K.mat("bucketm" + str(full), "#d8322a", 0.5, coat=0.2)
    pr = [(0.0, 0.0), (0.095, 0.0), (0.135, 0.26), (0.142, 0.265), (0.135, 0.255), (0.09, 0.012), (0, 0.012)]
    o = K.lathe("bk", pr, (0, 0, 0), m, e, seg=48)
    nt = m.node_tree  # red and white stripes round it
    tc, gr, mu, fr, mx = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeTexGradient", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMix"))
    gr.gradient_type, mu.operation, mu.inputs[1].default_value, fr.operation, mx.data_type = "RADIAL", "MULTIPLY", 9, "PINGPONG", "RGBA"
    fr.inputs[1].default_value = 0.5
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation, lt.inputs[1].default_value = "GREATER_THAN", 0.25
    for a, b in ((tc.outputs["Object"], gr.inputs[0]), (gr.outputs["Fac"], mu.inputs[0]), (mu.outputs[0], fr.inputs[0]), (fr.outputs[0], lt.inputs[0]), (lt.outputs[0], mx.inputs["Factor"])):
        nt.links.new(a, b)
    mx.inputs[6].default_value, mx.inputs[7].default_value = (*K.lin("#d8322a"), 1), (*K.lin("#fbf3e2"), 1)
    nt.links.new(mx.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])
    rng = random.Random(4)
    pile = K.empty("pile", (0, 0, 0), e)
    for i in range(110 if full else 0):
        a, q = rng.uniform(0, 6.283), math.sqrt(rng.random())
        c = corn.copy()
        c.location = (0.128 * q * math.cos(a), 0.128 * q * math.sin(a), 0.245 + 0.075 * (1 - q * q) + rng.uniform(-0.01, 0.01))
        c.rotation_euler = [rng.uniform(0, 6) for _ in range(3)]
        c.scale = (1.35,) * 3
        K.link(c, pile)
    _ = o
    return e, pile


# ---------------------------------------------------------------- the hall


def shopfront(m, y, side, col, k):
    """One shop on the side wall: a lit window with things in it, an awning, and a dim floor above."""
    rng = random.Random(k)
    x = 3.0 * side
    o = H + V((x, y, 0))
    s = side
    for dy in (-1.6, 1.6):
        K.box("pil", (0.34, 0.30, 7.4), o + V((0.02 * s, dy, 3.7)), m["cream"], 0.05)
    K.box("sill", (0.35, 2.9, 0.45), o + V((0.1 * s, 0, 0.22)), m["wood"], 0.03)
    g = quiet(K.glow("sh" + col[1:], col, 1.15))
    K.box("backg", (0.05, 2.9, 2.2), o + V((1.0 * s, 0, 1.5)), g, 0)
    K.box("inf", (1.0, 2.9, 0.05), o + V((0.5 * s, 0, 0.46)), m["cream"], 0)
    K.box("lint", (0.5, 3.1, 0.55), o + V((0.12 * s, 0, 2.95)), m["cream"], 0.05)
    K.area("shl", o + V((0.35 * s, 0, 2.5)), o + V((-2.2 * s, 0, 0)), 1.6, 42, col, "SQUARE")
    ds = [K.mat(f"disp{i}", c, 0.45, coat=0.3) for i, c in enumerate(("#d8432e", "#f2b530", "#2f8f8a", "#7a4fa8", "#f0e6d2", "#e879a0"))]
    for i in range(5):  # what they sell: round, square and tall things
        yy, d = -1.15 + 0.57 * i, rng.choice(ds)
        z = rng.uniform(0.16, 0.34)
        p = o + V((rng.uniform(0.3, 0.6) * s, yy, 0.49))
        q = (i + k) % 3
        if q == 0:
            K.ball("d", z, p + V((0, 0, z)), d, seg=24)
        elif q == 1:
            K.box("d", (z * 1.6,) * 3, p + V((0, 0, z * 0.8)), d, 0.03, rot=(0, 0, rng.uniform(-0.5, 0.5)))
        else:
            K.lathe("d", [(0, 0), (z * 0.6, 0), (z * 0.75, 0.3), (z * 0.25, 0.65), (z * 0.4, 0.8), (0, 0.8)], p, d, seg=24)
    aw = K.sheet("awn", lambda u, v: (x + H.x - s * (0.15 + 0.75 * v), H.y + y + (u - 0.5) * 3.0, 2.95 - 0.42 * v - 0.05 * (v > 0.95) * abs(math.sin(u * math.pi * 9))), 54, 6, P.cloth_mat("aw" + str(k), col), thick=0.012, sub=0)
    aw.data.materials.append(m["white"])
    for p in aw.data.polygons:
        p.material_index = (p.index % 54) // 6 % 2
    K.box("slab", (1.0, 3.2, 0.22), o + V((-0.25 * s, 0, 3.55)), m["cream"], 0.04)
    K.tube("rail", [o + V((-0.7 * s, -1.6, 4.55)), o + V((-0.7 * s, 1.6, 4.55))], 0.035, m["gold"], kind="POLY")
    for i in range(9):
        K.tube("bal", [o + V((-0.7 * s, -1.6 + 0.4 * i, 3.66)), o + V((-0.7 * s, -1.6 + 0.4 * i, 4.55))], 0.014, m["gold"], kind="POLY", res=2)
    K.box("upw", (0.05, 2.5, 1.9), o + V((0.12 * s, 0, 5.0)), quiet(K.glow("up" + str(k % 3), ("#ffb35c", "#5f7fd8", "#d86a9c")[k % 3], 0.55)), 0)
    K.box("wallu", (0.1, 3.2, 3.9), o + V((0.2 * s, 0, 5.5)), m["cream"], 0)


def hall(m, r):
    fl = K.box("floorh", (6.2, 30, 0.1), H + V((0, 4, -0.05)), checker("tiles", "#efe3cf", "#3f8f8a", 0.62), 0)
    _ = fl
    cols = ("#ffb14a", "#ff6f91", "#5fd0c8", "#b48cff", "#ffd75a", "#ff8a5a", "#7fb8ff", "#9be07a")
    for i in range(4):
        for s in (-1, 1):
            shopfront(m, 1.6 + 3.2 * i, s, cols[(2 * i + (s > 0)) % 8], 2 * i + (s > 0))
    # the ceiling: a night sky behind the beams
    K.box("skyh", (6.4, 24, 0.05), H + V((0, 7, 8.6)), quiet(K.glow("nightsky", "#16265a", 1.0)), 0)
    star = quiet(K.glow("starh", "#fff6d8", 9))
    rng = random.Random(3)
    for _ in range(60):
        K.ball("st", rng.uniform(0.012, 0.03), H + V((rng.uniform(-3, 3), rng.uniform(-3, 17), 8.5)), star, seg=8)
    for i in range(9):
        K.box("rib", (6.2, 0.10, 0.22), H + V((0, -0.2 + 2.0 * i, 7.5)), m["cream"], 0.03)
    # the far end: glass doors, a shutter that comes down, a clock
    K.box("endw", (6.4, 0.2, 5.2), H + V((0, 14.7, 5.9)), m["cream"], 0)
    K.box("street", (6.4, 0.05, 3.4), H + V((0, 15.6, 1.7)), quiet(K.glow("streetg", "#ffc27a", 1.6)), 0)
    r["shutter"] = K.empty("shutter", H + V((0, 14.55, 0)))
    for i in range(18):
        K.box("sl", (6.2, 0.06, 0.18), (0, 0, 0.095 + 0.19 * i), m["steel"], 0.025, r["shutter"])
    K.lathe("clock", [(0, 0.06), (0.72, 0.06), (0.80, 0.10), (0.84, 0.0)], H + V((0, 14.55, 4.7)), quiet(K.glow("clockg", "#fff0cf", 1.6)), rot=(math.pi / 2, 0, 0))
    K.box("h1", (0.05, 0.04, 0.42), H + V((0, 14.44, 4.88)), m["black"], 0.01)
    K.box("h2", (0.05, 0.04, 0.55), H + V((0.2, 14.44, 4.85)), m["black"], 0.01, rot=(0, 0.9, 0))
    # strings of bulbs across the hall
    bl = quiet(K.glow("bulbh", "#ffcf7a", 14))
    for i in range(6):
        y = 0.6 + 2.2 * i
        K.tube("wire", [H + V((-2.8, y, 5.4)), H + V((0, y, 4.75)), H + V((2.8, y, 5.4))], 0.008, m["black"], res=2)
        for j in range(13):
            u = -1 + j / 6
            K.ball("bb", 0.035, H + V((2.75 * u, y, 5.02 + 0.36 * u * u)), bl, seg=10)
    # two big pots
    for x, y in ((-1.95, 0.1), (2.35, 3.3), (-2.35, 6.4)):
        K.lathe("pot", [(0, 0), (0.30, 0), (0.40, 0.55), (0.43, 0.6), (0.37, 0.58), (0, 0.55)], H + V((x, y, 0)), K.mat("potm", "#d8643a", 0.5, coat=0.2))
        lf = K.mat("leafb", "#4fae3a", 0.4, coat=0.25, sss=0.12)
        for i in range(16):
            a = i * 2.4
            h, w = 0.55 + 0.5 * ((i * 0.37) % 1), 0.28 + 0.35 * ((i * 0.61) % 1)
            K.sheet("lfh", lambda u, v, a=a, h=h, w=w: (H.x + x + math.cos(a) * w * v * 1.5 - math.sin(a) * (u - 0.5) * 0.24 * math.sin(math.pi * min(1, v + 0.03)), H.y + y + math.sin(a) * w * v * 1.5 + math.cos(a) * (u - 0.5) * 0.24 * math.sin(math.pi * min(1, v + 0.03)), 0.55 + h * v * (1.7 - 0.8 * v)), 4, 8, lf)  # noqa: B023
    trolley(m, r)
    hedge(m, r)
    table(m, r)
    claw(m, r)


def trolley(m, r):
    """Rolls towards -y. Its handle is at (0, 0.62, 1.02)."""
    e = r["trolley"] = K.empty("trolley", FAR)
    st, red = m["steel"], K.mat("trred", "#e23b2e", 0.35, coat=0.4)
    t = lambda pts, rad=0.009, mt=st: K.tube("tr", pts, rad, mt, e, kind="POLY", res=3)  # noqa: E731
    lo, hi = (0.20, -0.42, 0.42, 0.52), (0.27, -0.55, 0.52, 0.92)
    ring = lambda q: [(-q[0], q[1], q[3]), (q[0], q[1], q[3]), (q[0], q[2], q[3]), (-q[0], q[2], q[3]), (-q[0], q[1], q[3])]  # noqa: E731
    for i in range(6):
        u = i / 5
        t(ring([K.mix(a, b, u) for a, b in zip(lo, hi)]), 0.013 if i == 5 else 0.006)
    a, b = ring(lo), ring(hi)
    for i in range(4):
        for j in range(8):
            u = j / 8
            t([K.mix(V(a[i]), V(a[i + 1]), u), K.mix(V(b[i]), V(b[i + 1]), u)], 0.005)
    t([(-0.27, 0.62, 1.02), (0.27, 0.62, 1.02)], 0.021, red)
    for k in (-1, 1):
        t([(k * 0.27, 0.52, 0.92), (k * 0.27, 0.62, 1.02)], 0.012)
        t([(k * 0.22, 0.42, 0.52), (k * 0.24, 0.55, 0.16), (k * 0.20, -0.45, 0.16)], 0.014)
        for y in (0.5, -0.42):
            K.lathe("wh", [(0, -0.018), (0.06, -0.018), (0.065, 0), (0.06, 0.018), (0, 0.018)], (k * 0.22, y, 0.068), m["black"], e, rot=(0, math.pi / 2, 0), seg=24)
    t([(-0.24, 0.55, 0.16), (0.24, 0.55, 0.16)], 0.016)
    for i, c in enumerate(("#f2b530", "#2f8f8a", "#e879a0")):  # the shopping
        K.box("sb", (0.18, 0.22, 0.30), (-0.13 + 0.14 * i, 0.15 - 0.2 * (i % 2), 0.72), K.mat("sb" + c[1:], c, 0.5), 0.03, e, rot=(0.1 * i, 0.12 * i - 0.1, 0.4 * i))


def hedge(m, r):
    """The planter you hide behind when they lock up."""
    e = r["hedge"] = K.empty("hedge", FAR)
    K.box("hdb", (1.15, 0.40, 0.62), (0, 0, 0.31), K.mat("hdm", "#f2b530", 0.45, coat=0.3), 0.05, e)
    lf, rng = K.mat("leafb", "#4fae3a", 0.4, coat=0.25, sss=0.12), random.Random(9)
    for _ in range(46):
        x, y, a, h, w = rng.uniform(-0.5, 0.5), rng.uniform(-0.12, 0.12), rng.uniform(0, 6.28), rng.uniform(0.22, 0.38), rng.uniform(0.10, 0.2)
        K.sheet("hdl", lambda u, v, a=a, h=h, w=w, x=x, y=y: (x + math.cos(a) * w * v * 1.3 - math.sin(a) * (u - 0.5) * 0.13 * math.sin(math.pi * min(1, v + 0.03)), y + math.sin(a) * w * v - 0.0 + math.cos(a) * (u - 0.5) * 0.13 * math.sin(math.pi * min(1, v + 0.03)), 0.58 + h * v * (1.6 - 0.7 * v)), 3, 6, lf, e, thick=0.004)


def table(m, r):
    e = r["table"] = K.empty("table", H + V((0, 1.7, 0)))
    cl = P.cloth_mat("cloth", "#d8322a")
    n = 60

    def f(u, v):
        a = 2 * math.pi * u
        if v < 0.6:
            q = v / 0.6
            return (0.84 * q * math.cos(a), 0.62 * q * math.sin(a), 0.80)
        q = (v - 0.6) / 0.4
        w = 1 + 0.05 * q * math.sin(a * 11) + 0.04 * q
        return (0.84 * w * math.cos(a), 0.62 * w * math.sin(a), 0.80 - 0.42 * q)

    K.sheet("clt", f, n * 2, 15, cl, e, thick=0.006)
    pl = K.mat("plate", "#f8f3ea", 0.15, coat=0.6)
    for x, y in ((-0.52, 0.10), (0.52, 0.10)):
        K.lathe("pl", [(0, 0.004), (0.09, 0.004), (0.15, 0.025), (0.15, 0.03), (0.09, 0.012), (0, 0.012)], (x, y, 0.805), pl, e)
    dough, cheese, sal = K.mat("dough", "#d89a4a", 0.7, bump=(20, 0.4)), K.mat("cheese", "#f6c64a", 0.35, coat=0.3, bump=(14, 0.5)), K.mat("salami", "#b8321f", 0.4, coat=0.3)
    K.lathe("pz", [(0, 0.02), (0.27, 0.02), (0.30, 0.045), (0.32, 0.03), (0.30, 0), (0, 0)], (0, -0.16, 0.805), dough, e)
    K.lathe("pzc", [(0, 0.032), (0.24, 0.032), (0.275, 0.022)], (0, -0.16, 0.805), cheese, e)
    for i in range(9):
        a = i * 2.4
        K.lathe("ps", [(0, 0.012), (0.034, 0.012), (0.038, 0.0)], (0.225 * math.sqrt(i / 9 + 0.05) * math.cos(a), -0.16 + 0.225 * math.sqrt(i / 9 + 0.05) * math.sin(a), 0.834), sal, e, seg=18)
    r["flames"] = []
    for x in (-0.30, 0.30):
        K.lathe("cs", [(0, 0), (0.07, 0), (0.02, 0.03), (0.018, 0.12), (0.035, 0.14), (0, 0.14)], (x, 0.24, 0.80), m["gold"], e, seg=24)
        K.lathe("cd", [(0, 0), (0.018, 0), (0.017, 0.2), (0, 0.205)], (x, 0.24, 0.94), pl, e, seg=16)
        fl = K.lathe("fl", [(0, 0), (0.012, 0.015), (0.010, 0.035), (0, 0.07)], (x, 0.24, 1.15), quiet(K.glow("flame", "#ffb84a", 25)), e, seg=14)
        r["flames"].append(fl)
    for x, y in ((-0.80, 0.56), (0.80, 0.56)):  # two stools
        K.lathe("stool", [(0, 0), (0.2, 0), (0.05, 0.05), (0.05, 0.40), (0.22, 0.43), (0.22, 0.48), (0, 0.49)], (x, y, 0), m["wood"], e)
    r["plates"] = []
    for _i in range(2):
        r["plates"].append(K.lathe("plm", [(0, 0.004), (0.09, 0.004), (0.15, 0.025), (0.15, 0.03), (0.09, 0.012), (0, 0.012)], FAR, pl))


def claw(m, r):
    """The machine with the soft toys. Its glass looks along -y."""
    o = CLAW
    pk, ye = K.mat("clp", "#e8357a", 0.3, coat=0.6), K.mat("cly", "#ffc83a", 0.3, coat=0.5)
    K.box("clb", (1.7, 1.3, 0.85), o + V((0, 0, 0.42)), pk, 0.07)
    K.box("clt", (1.7, 1.3, 0.5), o + V((0, 0, 2.55)), pk, 0.07)
    K.box("clk", (1.6, 0.04, 1.6), o + V((0, 0.60, 1.55)), K.mat("clbk", "#4a2f8f", 0.5), 0)
    for x in (-0.80, 0.80):
        for y in (-0.60, 0.60):
            K.box("clc", (0.09, 0.09, 1.6), o + V((x, y, 1.55)), ye, 0.03)
    K.box("panel", (0.55, 0.22, 0.10), o + V((0.4, -0.70, 0.74)), ye, 0.04, rot=(0.3, 0, 0))
    K.tube("joy", [o + V((0.3, -0.72, 0.78)), o + V((0.33, -0.74, 0.92))], 0.012, m["black"], kind="POLY")
    K.ball("joyb", 0.035, o + V((0.33, -0.74, 0.93)), K.mat("jr", "#e02a1c", 0.2, coat=0.7))
    K.ball("btn", (0.04, 0.03, 0.03), o + V((0.52, -0.76, 0.78)), K.glow("btng", "#7affc0", 3))
    r["mbulbs"] = []
    for i in range(24):  # running bulbs round the top
        g = quiet(K.glow(f"mb{i % 3}", ("#ffe08a", "#ff9ac8", "#9ae8ff")[i % 3], 8))
        x = -0.78 + 1.56 * (i % 12) / 11
        r["mbulbs"].append(K.ball("mb", 0.032, o + V((x, -0.66, 2.36 + 0.37 * (i // 12))), g, seg=12))
    e = r["clawarm"] = K.empty("clawarm", o + V((0, -0.15, 2.3)))
    K.tube("cr", [(0, 0, 0), (0, 0, -0.30)], 0.012, m["steel"], e, kind="POLY")
    K.lathe("ch", [(0, 0), (0.07, 0), (0.08, -0.08), (0.03, -0.12), (0, -0.12)], (0, 0, -0.28), m["steel"], e, seg=24)
    for i in range(3):
        a = i * 2.094 + 0.5
        c, s = math.cos(a), math.sin(a)
        K.tube("cf", [(0.05 * c, 0.05 * s, -0.37), (0.15 * c, 0.15 * s, -0.44), (0.14 * c, 0.14 * s, -0.56), (0.05 * c, 0.05 * s, -0.62)], 0.012, m["steel"], e)
    rng = random.Random(6)
    src = [teddy(f"td{i}", c) for i, c in enumerate(("#a8693a", "#e8a0b8", "#7fb0e0", "#f0c04a", "#8fcf8a", "#b48cd8"))]
    r["teddy"] = teddy("tdx", "#a8693a")
    spots = [(x, y, z) for z, xs, ys in ((0.86, (-0.6, -0.32, 0.32, 0.6), (-0.42, 0.0, 0.35)), (1.08, (-0.62, -0.40, 0.42, 0.62), (-0.35, 0.05, 0.38)), (1.30, (-0.60, 0.60), (-0.20, 0.25))) for x in xs for y in ys]
    spots += [(x, -0.46, 0.86) for x in (-0.12, 0.12)] + [(x, -0.40, 1.02) for x in (-0.24, 0.02, 0.24)] + [(-0.35, 0.42, 1.5), (0.35, 0.42, 1.5)]
    r["heap"] = []
    for i, (x, y, z) in enumerate(spots):
        r["heap"].append(copy(src[(i * 5 + i // 6) % 6], o + V((x + rng.uniform(-0.04, 0.04), y, z)), rng.uniform(-0.6, 0.6), rng.uniform(0.95, 1.15), rng.uniform(-0.25, 0.1), rng.uniform(-0.3, 0.3)))
    # what is behind it: a dark hall with lights far away
    K.box("cbf", (9, 9, 0.1), o + V((0, 1.5, -0.05)), checker("tiles2", "#5f4f8f", "#2a2450", 0.62), 0)
    for i in range(26):
        K.ball("bok", rng.uniform(0.06, 0.13), o + V((rng.uniform(-3.4, 3.4), 4.6 + rng.uniform(-0.6, 0.4), rng.uniform(0.6, 4.8))), quiet(K.glow(f"bok{i % 4}", ("#ff7ab0", "#ffc25a", "#5fd8ff", "#a884ff")[i % 4], 3)), seg=12)
    K.box("cbw", (12, 0.1, 9), o + V((0, 5.2, 4)), quiet(K.glow("cbwm", "#241a52", 0.55)), 0)


# ---------------------------------------------------------------- the shop window, the beds, the tent


def window(m, r):
    K.box("wf", (4.4, 2.0, 0.42), W + V((0, 0.4, 0.21)), m["wood"], 0.02)
    K.box("wb", (6.4, 0.1, 6.3), W + V((0, 1.35, 3.0)), K.mat("wbk", "#2f8f92", 0.6), 0)
    for i, (x, z, q, c) in enumerate(((-1.35, 2.2, 0.62, "#ffcf5a"), (0.3, 2.0, 0.95, "#ff9a86"), (1.6, 2.5, 0.5, "#ffe9c4"))):
        K.lathe("disc", [(0, 0), (q, 0), (q, 0.03), (0, 0.04)], W + V((x, 1.28 - 0.01 * i, z)), K.mat("dc" + c[1:], c, 0.6), rot=(math.pi / 2, 0, 0), seg=64)
    for x in (-2.2, 2.2):
        K.box("wj", (0.22, 0.3, 4.2), W + V((x, -0.62, 1.8)), m["cream"], 0.04)
    K.box("wt", (6.8, 0.3, 2.45), W + V((0, -0.62, 4.6)), m["cream"], 0.04)
    K.box("wo", (9, 5, 0.1), W + V((0, -3, -0.05)), checker("tiles3", "#efe3cf", "#3f8f8a", 0.62), 0)
    for i, x in enumerate((-1.75, 1.75)):
        for j in range(3):
            K.box("bx", (0.5 - 0.1 * j, 0.42 - 0.08 * j, 0.24), W + V((x, 0.85, 0.54 + 0.24 * j)), K.mat(f"gift{(i + j) % 3}", ("#e2574c", "#f2b530", "#f4ead6")[(i + j) % 3], 0.45, coat=0.2), 0.02, rot=(0, 0, 0.3 * j))
    e = r["torch"] = K.empty("torch", FAR)
    K.lathe("tb", [(0, 0), (0.026, 0), (0.026, 0.17), (0.045, 0.21), (0.045, 0.25), (0.036, 0.25), (0, 0.235)], (0, 0, 0), m["black"], e, rot=(math.pi / 2, 0, 0), seg=24)
    K.ball("tg", (0.036, 0.01, 0.036), (0, -0.245, 0), K.glow("tgl", "#fff2c8", 30), e, seg=16)
    li = bpy.data.lights.new("torchL", "SPOT")
    li.spot_size, li.spot_blend, li.shadow_soft_size, li.color = math.radians(30), 0.35, 0.03, K.lin("#fff0c8")
    s = r["torchL"] = K.link(bpy.data.objects.new("torchL", li), e)
    s.location, s.rotation_euler = (0, -0.27, 0), (math.pi / 2, 0, 0)
    s.rotation_euler = V((0, -1, 0)).to_track_quat("-Z", "Y").to_euler()
    s.visible_camera = False
    bm = r["beam"] = BL.beam("beamT", (0, -0.27, 0), (0, -3.2, 0), 0.04, 0.62, "#fff0c8", 0.35)
    bm.parent = e


def beds(m, r):
    o = B
    K.box("bf", (8, 6, 0.1), o + V((0, 1, -0.05)), K.scan("bwood", "wood_floor_deck", 1.6, fallback="#a8743f", rough=0.35), 0)
    K.box("bw", (9, 0.1, 8), o + V((0, 2.35, 4)), K.mat("bwall", "#5b3f86", 0.75), 0)
    head = K.mat("headb", "#e2a12f", 0.45, sheen=0.5)
    for i in range(5):  # a padded golden headboard
        K.box("hb", (0.42, 0.16, 1.15 + 0.35 * math.sin(math.pi * (i + 0.5) / 5)), o + V((-0.88 + 0.44 * i, 2.14, 1.0 + 0.17 * math.sin(math.pi * (i + 0.5) / 5))), head, 0.07)
    K.box("bed", (2.3, 2.3, 0.34), o + V((0, 0.95, 0.24)), head, 0.06)
    lin = K.mat("linb", "#f6efe2", 0.8, sheen=0.4)
    K.box("mat", (2.2, 2.2, 0.30), o + V((0, 0.95, 0.52)), lin, 0.12, seg=5)
    for x in (-0.5, 0.52):
        K.clay("pilb", [("ball", (x, 1.88, 0.86), (0.44, 0.16, 0.27), (0.35, 0, 0)), ("caps", (x - 0.25, 1.85, 0.75), (x + 0.25, 1.85, 0.75), 0.13, 0.13)], lin, voxel=0.03, smooth_it=5).location = o
    qm = P.cloth_mat("duvet", "#d23f5f")

    def duv(u, v):
        x, y = (u - 0.5) * 2.75, -0.40 + 1.72 * v
        z = 0.72 + 0.03 * math.sin(x * 5 + y * 2) + 0.025 * math.sin(y * 9 - x * 3)
        b = math.exp(-(((x + 0.42) / 0.30) ** 2))
        z += b * (0.20 + 0.20 * math.exp(-(((y - 0.55) / 0.28) ** 2))) * K.ss(y, -0.35, 0.1)
        ex = max(0, abs(x) - 1.13)
        z -= ex * 1.9 + max(0, -0.18 - y) * 1.8
        return (x if abs(x) < 1.13 else math.copysign(1.13 + 0.25 * ex, x), max(y, -0.24 + 0.1 * (y + 0.4)), z)

    K.sheet("duv", duv, 60, 40, qm, thick=0.05).location = o
    K.tube("fold", [(-1.18, 1.32, 0.72), (-0.72, 1.33, 0.82), (-0.42, 1.34, 0.98), (-0.1, 1.33, 0.82), (0.5, 1.32, 0.78), (1.18, 1.32, 0.72)], 0.075, lin).location = o
    # lamps, a night table, a price tag as big as the bed deserves
    for x in (-1.75, 1.75):
        K.box("nt", (0.62, 0.55, 0.62), o + V((x, 1.75, 0.31)), m["wood"], 0.04)
    K.lathe("lb", [(0, 0), (0.11, 0), (0.03, 0.05), (0.03, 0.30), (0, 0.30)], o + V((1.75, 1.85, 0.62)), m["gold"])
    K.lathe("ls", [(0.13, 0.52), (0.24, 0.26), (0.235, 0.26), (0.125, 0.52)], o + V((1.75, 1.85, 0.62)), quiet(K.glow("shade", "#ffcf8a", 3.2)))
    for i in range(5):
        x, z = -2.4 + 1.2 * i, 2.9 - 0.25 * (i % 2)
        K.tube("pw", [o + V((x, 1.9, 4)), o + V((x, 1.9, z))], 0.006, m["black"], kind="POLY", res=2)
        K.ball("pb", 0.14, o + V((x, 1.9, z)), quiet(K.glow(f"pend{i % 3}", ("#ffb45a", "#ff8fa8", "#8fd8e8")[i % 3], 3.0)), seg=24)
    tg = r["tag"] = K.empty("tag", o + V((0.98, 2.02, 1.72)))
    K.tube("ts", [(0, 0, 0), (0.03, -0.12, -0.2), (0, -0.17, -0.32)], 0.006, m["white"], tg)
    K.box("tc", (0.44, 0.014, 0.30), (0, -0.18, -0.48), m["white"], 0.03, tg)
    for i in range(5):  # one coin after another
        K.lathe("coin", [(0, 0.008), (0.05, 0.008), (0.056, 0.012), (0.06, 0)], (-0.13 + 0.065 * i, -0.19 - 0.004 * i, -0.48), K.mat("coinm", "#f2a91c", 0.4, coat=0.5), tg, rot=(math.pi / 2, 0, 0), seg=28)


def camp(m, r):
    o = C
    gm = K.mat("turf", "#4f9a3a", 0.95, sheen=0.6, bump=(120, 1.0))
    K.box("cf", (18, 14, 0.1), o + V((0, -1, -0.05)), gm, 0)
    K.box("cw", (18, 0.1, 10), o + V((0, 3.6, 5)), K.mat("cwall", "#2a5a8a", 0.8), 0)
    mo = K.mat("mount", "#2f5f7f", 0.8)
    for x, h in ((-2.4, 1.9), (-0.2, 2.6), (2.2, 2.1)):
        BL.mesh("mt", [(x - 1.6, 3.5, 0), (x + 1.6, 3.5, 0), (x, 3.5, h)], [(0, 1, 2)], mo, smooth=False).location = o
        BL.mesh("mts", [(x - 0.32, 3.48, h * 0.8), (x - 0.1, 3.48, h * 0.74), (x + 0.1, 3.48, h * 0.8), (x + 0.32, 3.48, h * 0.8), (x, 3.48, h)], [(0, 1, 2, 3, 4)], m["white"], smooth=False).location = o
    K.lathe("moon", [(0, 0), (0.42, 0), (0.42, 0.04), (0, 0.05)], o + V((1.6, 3.5, 3.5)), quiet(K.glow("moonc", "#ffeec0", 2.2)), rot=(math.pi / 2, 0, 0))
    st, rg = quiet(K.glow("starc", "#fff3cf", 6)), random.Random(2)
    for _ in range(40):
        K.ball("sc", rg.uniform(0.012, 0.03), o + V((rg.uniform(-4, 4), 3.5, rg.uniform(2.2, 6))), st, seg=8)
    pg, tr = K.mat("pine", "#2f7f4a", 0.85, sheen=0.4, bump=(40, 0.8)), m["wood"]
    for x, y, s in ((-2.3, 2.3, 1.25), (2.35, 2.2, 1.4), (-1.75, 3.0, 1.0), (3.1, 1.0, 1.1)):
        K.tube("ptr", [o + V((x, y, 0)), o + V((x, y, 0.5 * s))], 0.07 * s, tr, kind="POLY")
        for i in range(4):
            z, q = 0.35 + 0.42 * i, 0.62 - 0.13 * i
            K.lathe("pn", [(0, (z + 0.62) * s), (q * 0.45 * s, (z + 0.25) * s), (q * s, z * s), (q * 0.9 * s, (z - 0.03) * s), (0, (z + 0.06) * s)], o + V((x, y, 0)), pg, seg=18)
    # the tent: two sloping sides, a back, two flaps that open
    tm = bpy.data.materials.new("tentm")
    tm.use_nodes = True
    nt = tm.node_tree
    nt.nodes.clear()
    df, tl, mx, ou = (nt.nodes.new(x) for x in ("ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    df.inputs[0].default_value, tl.inputs[0].default_value, mx.inputs[0].default_value = (*K.lin("#f08a2c"), 1), (*K.lin("#ffa83f"), 1), 0.6
    for a, b in ((df.outputs[0], mx.inputs[1]), (tl.outputs[0], mx.inputs[2]), (mx.outputs[0], ou.inputs[0])):
        nt.links.new(a, b)
    hw, top, y0, y1 = 1.25, 2.05, 0.0, 2.3
    for s in (-1, 1):
        K.sheet("side", lambda u, v, s=s: (s * hw * v - s * 0.10 * math.sin(math.pi * v), K.mix(y0 - 0.12, y1, u), top * (1 - v)), 12, 10, tm).location = o
    K.sheet("backt", lambda u, v: ((u - 0.5) * 2 * hw * v, y1, top * (1 - v)), 8, 8, tm).location = o
    r["flaps"] = []
    for s in (-1, 1):
        ob = K.sheet("flap", lambda u, v, s=s: (s * hw * v * u, y0, top * (1 - v)), 10, 12, tm)
        ob.location = o
        ob.shape_key_add(name="Basis")
        k = ob.shape_key_add(name="open")
        for i, q in enumerate(k.data):
            u, v = (i % 11) / 10, (i // 11) / 12
            g = 0.72 * math.sin(math.pi * min(1, 0.15 + v * 0.75)) ** 0.8
            u2 = K.mix(u, 1.0, g + 0.2 * v)
            q.co = (s * hw * v * min(1, u2), y0 - 0.10 * (1 - u) * v - 0.03 * math.sin(u * 14), top * (1 - v))
        r["flaps"].append(ob)
    K.tube("ridge", [o + V((0, y0 - 0.2, top + 0.02)), o + V((0, y1 + 0.1, top + 0.02))], 0.03, m["wood"], kind="POLY")
    K.box("mattent", (1.9, 1.9, 0.08), o + V((0, 1.2, 0.04)), P.cloth_mat("mt2", "#b83a4a"), 0.03)
    for x, y in ((-1.6, -0.35), (1.65, -0.2)):  # lanterns
        K.lathe("ln", [(0, 0), (0.09, 0), (0.09, 0.03), (0.075, 0.04)], o + V((x, y, 0)), m["black"], seg=24)
        K.lathe("lg", [(0.07, 0.04), (0.08, 0.13), (0.07, 0.22)], o + V((x, y, 0)), quiet(K.glow("lng", "#ffc56a", 6)), seg=24)
        K.lathe("lt", [(0.08, 0.22), (0.05, 0.28), (0, 0.30)], o + V((x, y, 0)), m["black"], seg=24)
        K.point("lnl", o + V((x, y - 0.15, 0.25)), 9, "#ffb865", 0.08)
    corn = r["corn"]
    rng = random.Random(12)
    for i in range(46):  # the trail
        u = i / 45
        c = corn.copy()
        c.location = o + V((-1.55 + 1.6 * u + 0.35 * math.sin(u * 5) + rng.uniform(-0.09, 0.09), -2.3 + 2.25 * u + rng.uniform(-0.09, 0.09), 0.018))
        c.rotation_euler = [rng.uniform(0, 6) for _ in range(3)]
        c.scale = (1.9,) * 3
        K.link(c)


def build():
    r = {}
    m = {"cream": K.mat("creamh", "#efdfc6", 0.55), "white": K.mat("whiteh", "#faf6ee", 0.6), "wood": K.scan("woodb", "rough_wood", 1.0, tint="#d8a878", fallback="#7a5434"), "gold": K.mat("goldm", "#e3ad3c", 0.22, metal=1.0), "steel": K.mat("steelc", "#c8c4ba", 0.28, metal=1.0), "black": K.mat("blackb", "#17151a", 0.35, coat=0.4)}
    r["mouse"] = R.mouse(m)
    r["corn"] = popcorn(K.mat("cornm", "#fff0c0", 0.8, sss=0.2))
    r["bucket"], r["pile"] = bucket(r["corn"])
    hall(m, r)
    window(m, r)
    beds(m, r)
    camp(m, r)
    A = K.area
    r["lamps"] = {
        "claw": A("claw", CLAW + V((0, -0.42, 2.27)), CLAW + V((0, 0.1, 1.3)), 0.9, 0, "#fff0d8"),
        "clawk": A("clawk", CLAW + V((-1.6, -2.4, 2.4)), CLAW + V((0, 0, 1.4)), 1.0, 0, "#ff9ad0"),
        "hallk": A("hallk", H + V((0, -1.5, 6.6)), H + V((0, 3.5, 0)), 4.0, 0, "#8fa8ff"),
        "dine": A("dine", H + V((0.4, 0.2, 3.6)), H + V((0, 1.8, 1.0)), 0.9, 0, "#ffd09a"),
        "win": A("win", W + V((-0.8, -0.45, 3.35)), W + V((0, 0.5, 1.2)), 1.2, 0, "#ffe2b8"),
        "winc": A("winc", W + V((2.6, -3.4, 2.8)), W + V((0, 0, 1.2)), 1.6, 0, "#7f9cff"),
        "bedk": A("bedk", B + V((-1.9, -0.8, 2.9)), B + V((-0.3, 1.4, 0.9)), 1.2, 0, "#ffd8a8"),
        "bedc": A("bedc", B + V((2.4, -1.0, 2.6)), B + V((0, 1.2, 0.9)), 1.4, 0, "#8f9cff"),
        "campk": A("campk", C + V((-2.6, -2.6, 3.2)), C + V((0, 0, 0.8)), 1.5, 0, "#8fb0ff"),
        "tent": K.point("tentl", C + V((0, 2.0, 0.75)), 0, "#ffc070", 0.10),
        "tent2": K.point("tentl2", C + V((0, -0.15, 1.65)), 0, "#ffc890", 0.10),
        "char": K.point("char", FAR, 0, "#ffd9a8", 0.12),
    }
    return m, r
