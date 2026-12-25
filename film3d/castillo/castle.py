"""The set of "100 días de asedio": a front wall you can walk on, a gate, a courtyard with a back door, the camp of the army
outside, snow, fire, soup, a catapult that throws pumpkins. The wall runs along x; outside is -y."""

from __future__ import annotations

import math
import random

import bpy

from film3d.castillo import cast as C
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P
from render_engines.core import assets

V, FAR = K.V, C.FAR
WALK, SILL, TOP = 4.0, 4.72, 5.45  # heights: the walk, the gaps between merlons, the merlons
PER, GAP = 1.6, 0.78  # one merlon and one gap; the gaps are centred on x = 0, 1.6...
DEEP = 2.2  # thickness of the wall
GATE, GH = 1.15, 2.7  # half width and height of the gate
BACK = 13.0  # y of the back wall
GAPS = [-6.4, -4.8, -3.2, -1.6, 0.0, 1.6, 3.2, 4.8, 6.4]


def mats():
    m = {}
    m["stone"] = BL.vary(K.scan("stoneC", "rock_04", 1.5, tint="#f2dfc4", fallback="#9a8f7e", rough=0.85), 0.70, 1.12, 0.05)
    m["stone2"] = BL.vary(K.scan("stoneD", "rock_04", 1.5, tint="#d8cbb8", fallback="#8a8072", rough=0.85), 0.72, 1.12)
    m["cobble"] = K.scan("cobble", "cobblestone_floor_04", 3.0, tint="#f0e0c8", fallback="#8a8072", rough=0.8)
    m["walk"] = K.scan("walkf", "square_cobblestone", 2.2, tint="#efe0c8", fallback="#8a8072", rough=0.8)
    m["grass"] = K.scan("grass", "sparse_grass", 5.0, tint="#d8e0a8", fallback="#6a7a3a", rough=0.95)
    m["dirt"] = K.scan("dirtC", "brown_mud_leaves_01", 3.5, tint="#f0d8b8", fallback="#7a5c3c", rough=0.95)
    m["wood"] = K.scan("woodC", "rough_wood", 1.0, tint="#dca878", fallback="#7a5434")
    m["plank"] = K.scan("plankC", "wood_planks_dirt", 1.3, tint="#e0b484", fallback="#7a5434", rough=0.7)
    m["dark"] = K.scan("darkC", "dark_wood", 1.0, tint="#b08a68", fallback="#4a3020", rough=0.6)
    m["iron"] = K.mat("ironC", "#4a4c54", 0.42, metal=0.9, bump=(24, 0.25))
    m["snow"] = K.mat("snowC", "#eef4ff", 0.75, sss=0.25, bump=(40, 0.35))
    m["tile"] = K.scan("tileC", "clay_roof_tiles", 2.0, tint="#e08a70", fallback="#9a4a34", rough=0.7)
    m["linen"] = K.mat("linen", "#d8ccb0", 0.9, sheen=0.3, bump=(20, 0.2))
    m["steel"] = C.steel()
    m["straw"] = K.mat("strawC", "#c2923a", 0.85, bump=(60, 0.6))
    m["rope"] = P.cloth_mat("ropeC", "#c9a468", "rib")
    m["soup"] = K.mat("soupC", "#f08a1e", 0.18, coat=0.6, sss=0.3)
    m["cheese"] = K.mat("cheeseC", "#f3c13c", 0.42, sss=0.35, coat=0.2)
    m["rind"] = K.mat("rindC", "#c9402c", 0.4, coat=0.35)
    m["pump"] = K.mat("pumpC", "#e85a05", 0.42, coat=0.15, bump=(24, 0.12))
    m["stalk"] = K.mat("stalkC", "#5f7a34", 0.7)
    m["black"] = K.mat("blackb", "#17151a", 0.35, coat=0.4)
    m["paper"] = K.mat("paperC", "#ecdcb0", 0.85, bump=(14, 0.25))
    return m


def stones(m):
    """The front wall: outer face, passage, merlons, the walk; two towers and the inside of the court."""
    arch = [(-GATE, GATE, 0.0, GH + 0.01)]
    BL.wall("front", BL.courses(-7.5, 7.5, 0.0, WALK + 0.02, 0.45, (0.55, 0.95), 3, arch), 0.0, 0.55, m["stone"], jut=0.03, seed=2)
    BL.wall("inner", BL.courses(-7.5, 7.5, 0.0, WALK - 0.02, 0.45, (0.55, 0.95), 4, arch), DEEP - 0.5, 0.5, m["stone2"], jut=0.02, seed=5)
    for k in (-1, 1):
        BL.wall("pass", BL.courses(0.55, DEEP - 0.5, 0.0, GH, 0.45, (0.5, 0.8), 6), 0, k * 0.4, m["stone2"], seed=7, side=k * GATE)
    K.box("passtop", (2 * GATE + 0.3, DEEP - 0.06, 0.4), (0, DEEP / 2, GH + 0.2), m["stone2"], 0.02)
    vs, fs = [], []  # the voussoirs over the gate
    for i in range(9):
        a = math.radians(-64 + 16 * i)
        R_ = 1.62
        BL.block(vs, fs, (R_ * math.sin(a) * 0.98, -0.045, GH - 0.62 + R_ * math.cos(a) * 0.62), (0.185, 0.10, 0.25), 0.03, 0.01, i * 7.1, 5.0, -a)
    BL.mesh("arch", vs, fs, m["stone"])
    K.box("walkway", (15.4, DEEP - 0.42, 0.16), (0, 0.42 + (DEEP - 0.42) / 2, WALK - 0.08), m["walk"], 0.02)
    BL.wall("parapet", BL.courses(-7.5, 7.5, WALK, SILL, 0.36, (0.5, 0.9), 8), 0.0, 0.42, m["stone"], jut=0.012, seed=9)
    rc, sills = [], []
    for i in range(10):
        x = -7.2 + PER * i
        w = (PER - GAP) / 2
        rc += BL.courses(x - w, x + w, SILL, TOP, 0.37, (0.4, 0.85), 20 + i)
        sills.append((x - w - 0.03, x + w + 0.03, TOP, TOP + 0.10))
    BL.wall("merlons", rc, 0.0, 0.42, m["stone"], jut=0.012, seed=12)
    BL.wall("caps", sills, -0.04, 0.50, m["stone"], jut=0.0, r=0.035, seed=13)
    for x in range(-7, 8, 1):  # the wooden rail on the inner side
        K.box("post", (0.09, 0.09, 0.95), (x, DEEP - 0.08, WALK + 0.47), m["wood"], 0.015)
    for z in (0.45, 0.90):
        K.box("rail", (15.0, 0.06, 0.10), (0, DEEP - 0.08, WALK + z), m["wood"], 0.015)
    # towers at the corners
    for k in (-1, 1):
        q = K.empty("tower", (k * 9.0, 0.9, 0))
        vs, fs = [], []
        R_ = 2.0
        for r in range(17):
            n = 13
            for i in range(n):
                a = 2 * math.pi * (i + 0.5 * (r % 2)) / n
                if math.sin(a) > 0.75:
                    continue
                n0 = len(vs)
                BL.block(vs, fs, (0, 0, 0), (math.pi * R_ / n - 0.008, 0.16, 0.222), 0.03, 0.012, r * 13 + i, 5.0)
                c, s = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2)
                for j in range(n0, len(vs)):
                    x, y, z = vs[j]
                    vs[j] = (x * c - y * s + R_ * math.cos(a), x * s + y * c + R_ * math.sin(a), z + 0.225 + 0.45 * r)
        BL.mesh("towerm", vs, fs, m["stone"], parent=q)
        K.lathe("towerc", [(1.93, 0.0), (1.93, 7.8)], (0, 0, 0), m["stone2"], q, seg=40)
        K.lathe("troof", [(0, 3.0), (0.06, 2.95), (1.1, 1.3), (2.45, -0.08), (2.45, -0.16), (0, -0.1)], (0, 0, 7.75), m["tile"], q, seg=28)
        for z in (3.2, 5.6):
            K.box("slit", (0.16, 0.2, 0.85), (-k * 0.5, -1.98, z), m["black"], 0.02, q)
        K.tube("tpole", [(0, 0, 10.6), (0, 0, 12.2)], 0.03, m["iron"], q, kind="POLY")
    # the court
    K.box("passf", (2 * GATE + 0.4, 3.2, 0.2), (0, 0.95, -0.098), m["cobble"], 0)
    K.box("court", (15.0, BACK - DEEP + 0.5, 0.2), (0, (DEEP + BACK) / 2, -0.1), m["cobble"], 0)
    BL.wall("backw", BL.courses(-7.5, 7.5, 0.0, 4.4, 0.45, (0.55, 0.95), 14, [(-1.25, 1.25, 0.0, 2.71)]), BACK, 0.5, m["stone2"], jut=0.03, seed=15)
    for k in (-1, 1):
        BL.wall("sidew", BL.courses(DEEP, BACK, 0.0, 4.4, 0.45, (0.55, 0.95), 16 + k), 0, k * 0.5, m["stone2"], jut=0.03, seed=17, side=k * 7.0)
    K.box("field2", (40, 26, 0.2), (0, BACK + 13.2, -0.11), m["grass"], 0)
    # the keep, far side of the court
    BL.wall("keep", BL.courses(-6.9, -2.6, 0.0, 10.4, 0.52, (0.6, 1.1), 21, [(-5.1, -4.4, 5.0, 6.2), (-5.1, -4.4, 7.8, 8.8)]), BACK - 2.6, 0.6, m["stone"], jut=0.03, seed=22)
    BL.wall("keeps", BL.courses(BACK - 2.6, BACK + 2.0, 0.0, 10.4, 0.52, (0.6, 1.1), 23), 0, -0.6, m["stone"], jut=0.03, seed=24, side=-2.6)
    for z in (5.6, 8.3):
        K.box("kwin", (1.3, 0.1, 1.9), (-4.75, BACK - 2.05, z), K.glow("kwinm", "#c8742a", 0.7), 0)
    rc = []
    for i in range(5):
        rc += [(-6.9 + 0.98 * i, -6.9 + 0.98 * i + 0.55, 10.4, 11.1)]
    BL.wall("keepm", rc, BACK - 2.6, 0.5, m["stone"], seed=25)


def pumpkin(m):
    def f(u, v):
        a, b = 2 * math.pi * u, math.pi * v
        r = 1 - 0.13 * abs(math.cos(4.5 * a)) ** 0.6 * math.sin(b) ** 0.7
        return (math.sin(b) * math.cos(a) * r, math.sin(b) * math.sin(a) * r, 0.80 * math.cos(b) * (1 - 0.16 * math.exp(-((math.sin(b) / 0.32) ** 2))))

    o = [K.sheet("pk", f, 72, 28, m["pump"], sub=0), K.tube("pks", [(0, 0, 0.62), (0.03, 0, 0.86), (0.12, 0.02, 1.02)], 0.10, m["stalk"], radii=[1.3, 0.9, 1.0])]
    bpy.context.view_layer.update()
    return C.fuse("pumpkin", o)


def fire(name, s=1.0, energy=60):
    """Flames, logs and a lamp. Keys: flick() in shots."""
    r = K.empty(name, FAR)
    lg = K.scan("logC", "bark_brown_02", 0.7, tint="#c89a70", fallback="#5a3a24")
    for i in range(5):
        a = i * 2 * math.pi / 5
        K.tube("log", [(0.30 * math.cos(a), 0.30 * math.sin(a), 0.03), (-0.08 * math.cos(a + 0.3), -0.08 * math.sin(a + 0.3), 0.16)], 0.045, lg, r, kind="POLY")
    fl = []
    for i, (c, e, z, w) in enumerate((("#ff6a1a", 5, 0.62, 0.17), ("#ffa62e", 9, 0.46, 0.12), ("#ffe08a", 14, 0.28, 0.075))):
        g = K.glow(f"flame{i}", c, e)
        g.cycles.emission_sampling = "NONE"
        for j in range(3 if i == 0 else 1):
            q = K.empty("flame", ((0, 0.10, -0.09)[j], (0, 0.05, 0.03)[j], 0.05), r)
            zz = z * (1, 0.66, 0.72)[j]
            K.lathe("fl", [(0, zz), (w * 0.22, zz * 0.72), (w * 0.72, zz * 0.36), (w * 0.9, zz * 0.16), (w * 0.5, 0.0), (0, -0.02)], (0, 0, 0), g, q, seg=14)
            fl.append(q)
    li = K.point(name + "L", (0, 0, 0.55), energy, "#ff9a4a", 0.10, r)
    r.scale = (s, s, s)
    return dict(root=r, flames=fl, light=li, energy=energy, scale=s)


def build():
    m, r = mats(), {}
    rng = random.Random(4)
    stones(m)
    # ---- outside: field, road, hills, camp
    from mathutils import noise

    def field(u, v):
        x, y = -60 + 120 * u, 0.3 - 74 * v
        d = max(0, -y - 6)
        z = 0.10 * noise.noise(V((x * 0.35, y * 0.35, 0))) + 0.4 * noise.noise(V((x * 0.07, y * 0.07, 3))) * min(1, d / 20) + 7.5 * K.ss(-y, 44, 74) + 2.5 * K.ss(abs(x), 26, 60)
        return (x, y, z - 0.02 if y < -0.8 else -0.03)

    r["field"] = K.sheet("field", field, 160, 110, m["grass"], sub=0)
    r["road"] = K.sheet("road", lambda u, v: ((u - 0.5) * (2.6 + 0.5 * math.sin(v * 9)) + 0.9 * math.sin(v * 3.2) * v, 0.6 - 46 * v, 0.055 + 0.10 * noise.noise(V((0, -46 * v * 0.35, 0))) + 0.4 * noise.noise(V((0, -46 * v * 0.07, 3))) * K.clamp((46 * v - 6) / 20) + 0.02 * math.sin(math.pi * u)), 8, 90, m["dirt"], sub=0)
    r["snowf"] = K.sheet("snowf", lambda u, v: (lambda p: (p[0], p[1], p[2] + 0.10 + 0.05 * noise.noise(V((p[0] * 0.9, p[1] * 0.9, 7)))))(field(u, v)), 160, 110, m["snow"], sub=0)
    army = C.pawns()
    r["army"] = C.ranks("army", army, 11, 22, -13.5, gap=1.6, seed=3)
    r["army2"] = C.ranks("horde", army, 13, 44, -33.0, dx=1.25, dy=1.7, seed=8)  # the ones at the end
    stripe = [P.cloth_mat("tentA", "#f0e6d0", "knit"), P.cloth_mat("tentR", "#b0302c", "knit"), P.cloth_mat("tentB", "#c99a2e", "knit")]
    camp = K.empty("camp")
    for i, (x, y, s) in enumerate(((-13, -15, 1.0), (13.5, -16, 1.1), (-17, -23, 1.2), (17.5, -25, 1.0), (-9.5, -32, 1.3), (8.5, -33, 1.5), (0.5, -36, 1.7), (-19, -34, 1.2), (20, -36, 1.3))):
        t = K.empty("tent", (x, y, 0.1), camp)
        t.scale = (s, s, s)
        n = 12
        for j in range(n):
            a0 = 2 * math.pi * j / n
            K.sheet("gore", lambda u, v, a0=a0: (lambda a, q: (q * math.cos(a), q * math.sin(a), 1.35 + 1.75 * (1 - v) ** 1.25 if v < 1 else 1.35))(a0 + 2 * math.pi / n * u, 0.05 + 1.75 * v), 3, 5, stripe[(j % 2) * (1 + i % 2)], t, sub=0)
            K.sheet("skirt", lambda u, v, a0=a0: (lambda a, q: (q * math.cos(a), q * math.sin(a), 1.36 * (1 - v)))(a0 + 2 * math.pi / n * u, 1.80 + 0.12 * v), 3, 2, stripe[(j % 2) * (1 + i % 2)], t, sub=0)
        K.tube("tp", [(0, 0, 3.0), (0, 0, 4.1)], 0.03, m["wood"], t, kind="POLY")
    r["flags"] = []
    red = P.cloth_mat("tentR", "#b0302c", "knit")
    for i, (x, y, z, s) in enumerate(((-9.0, 0.9, 12.1, 1.2), (9.0, 0.9, 12.1, 1.2), (-3.4, -13.2, 4.2, 0.95), (3.2, -13.4, 4.2, 0.95), (-7.6, -16, 4.6, 1.0), (8.2, -17, 4.6, 1.0), (0.5, -36, 7.0, 1.2))):
        e = K.empty("flag", (x, y, z))
        if 1 < i < 6:
            K.tube("fp", [(0, 0, -z), (0, 0, 0.1)], 0.035, m["wood"], e, kind="POLY")
        mt = P.cloth_mat("flagG", "#4f7a3a", "knit") if i < 2 else red
        fl = K.sheet("flagm", lambda u, v: (-1.5 * u, 0, -0.85 * v * (1 - 0.35 * u)), 18, 6, mt, e, thick=0.01, sub=1)
        for j, (ax, wl, ht) in enumerate((("Y", 0.75, 0.13),)):
            w = fl.modifiers.new("w", "WAVE")
            w.use_normal, w.use_x, w.use_y = False, True, False
            w.height, w.width, w.narrowness, w.speed = ht, wl, 3.0, 0.05
            _ = j, ax
        fl.modifiers.remove(fl.modifiers["w"])  # (waves along z only: the flags are swung by hand instead)
        e.scale = (s, s, s)
        r["flags"].append((e, fl))
    # ---- the gate: two leaves that open inwards, the bar, the back door
    r["leaf"], r["bleaf"] = [], []
    for k in (-1, 1):
        for nm, y, key in (("leaf", DEEP + 0.02, "leaf"), ("bleaf", BACK - 0.05, "bleaf")):
            w = GATE + (0.08 if nm == "leaf" else 0.18)
            h = K.empty(nm, (k * w, y, 0))
            for i in range(5):
                K.box("pl", (w / 5 - 0.008, 0.075, GH + 0.05), (-k * (w / 5) * (i + 0.5), 0.04, GH / 2 + 0.03), m["plank"], 0.012, h)
            for z in (0.5, 1.45, 2.4):
                K.box("band", (w - 0.04, 0.10, 0.11), (-k * w / 2, 0.04, z), m["iron"], 0.012, h)
                for i in range(5):
                    for q in (-1, 1):
                        K.ball("stud", 0.026, (-k * (w / 5) * (i + 0.5), 0.04 + q * 0.055, z), m["iron"], h, seg=12)
            r[key].append((h, k))
    r["bar"] = K.box("bar", (2.9, 0.15, 0.20), FAR, m["dark"], 0.02)
    for k in (-1, 1):
        K.box("brk", (0.10, 0.30, 0.10), (k * 1.38, DEEP + 0.18, 1.18), m["iron"], 0.02)
        K.box("brk2", (0.10, 0.07, 0.28), (k * 1.38, DEEP + 0.33, 1.28), m["iron"], 0.02)
    # ---- the court: well, hay, barrels, a stair, a kitchen corner
    w = K.empty("well", (4.7, 9.6, 0))
    vs, fs = [], []
    for q in range(3):
        for i in range(11):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / 11
            n0 = len(vs)
            BL.block(vs, fs, (0, 0, 0), (0.225, 0.13, 0.14), 0.03, 0.01, q * 11 + i, 5.0)
            c, s = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2)
            for j in range(n0, len(vs)):
                x, y, z = vs[j]
                vs[j] = (x * c - y * s + 0.80 * math.cos(a), x * s + y * c + 0.80 * math.sin(a), z + 0.145 + 0.29 * q)
    BL.mesh("wellm", vs, fs, m["stone"], parent=w)
    for k in (-1, 1):
        K.box("wp", (0.10, 0.10, 2.0), (k * 0.86, 0, 1.0), m["wood"], 0.02, w)
        K.box("wr", (1.15, 1.5, 0.05), (k * 0.50, 0, 2.18), m["plank"], 0.01, w, rot=(0, k * 0.62, 0))
    K.tube("wroll", [(-0.9, 0, 1.6), (0.9, 0, 1.6)], 0.07, m["wood"], w, kind="POLY")
    for (x, y, z, a) in ((-5.6, 9.2, 0.34, 0.2), (-4.7, 9.5, 0.34, -0.1), (-5.2, 9.3, 0.98, 0.1), (-5.8, 8.2, 0.34, 1.4)):
        q = K.clay("hay", [("ball", (0, 0, 0), (0.50, 0.32, 0.30)), ("ball", (0.2, 0, 0.02), (0.40, 0.33, 0.31)), ("ball", (-0.2, 0, 0.0), (0.40, 0.33, 0.31))], m["straw"], voxel=0.03, smooth_it=3)
        q.location, q.rotation_euler = (x, y, z), (0, 0, a)
    bar = [(0.27, 0.0), (0.335, 0.20), (0.36, 0.45), (0.335, 0.70), (0.27, 0.90), (0.25, 0.90), (0.25, 0.84), (0, 0.84)]
    for (x, y) in ((5.9, 5.2), (6.2, 6.1), (5.6, 5.9), (-6.3, 4.4), (-6.2, 5.3)):
        b = K.lathe("barr", bar, (x, y, 0), m["plank"], seg=32)
        for z, q in ((0.10, 0.312), (0.30, 0.355), (0.60, 0.355), (0.80, 0.312)):
            K.tube("hoop", [(q * math.cos(a), q * math.sin(a), z) for a in [i * math.pi / 10 for i in range(20)]], 0.012, m["iron"], b, cyclic=True, res=3)
    for i in range(12):  # the stair up to the walk
        K.box("st", (1.0, 0.36, 0.33 * (i + 1)), (6.35, DEEP + 5.0 - 0.36 * i, 0.165 * (i + 1)), m["stone2"], 0.02)
    # ---- things
    r["table"] = K.empty("table", FAR)
    K.box("tt", (1.7, 0.85, 0.07), (0, 0, 0.80), m["plank"], 0.015, r["table"])
    for x in (-0.72, 0.72):
        for y in (-0.32, 0.32):
            K.box("tl", (0.09, 0.09, 0.78), (x, y, 0.39), m["wood"], 0.015, r["table"])
    ch = K.empty("cheese", FAR)
    prof = [(0, 0.17), (0.20, 0.17), (0.235, 0.15), (0.245, 0.085), (0.235, 0.02), (0.20, 0.0), (0, 0)]
    vs, fs, mi = [], [], []
    seg = 44
    for i in range(seg + 1):
        a = math.radians(-60 + 300 * i / seg)
        vs += [(q * math.cos(a), q * math.sin(a), z) for q, z in prof]
    n = len(prof)
    for i in range(seg):
        for j in range(n - 1):
            fs.append((i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1))
            mi.append(0)
    fs += [tuple(range(n)), tuple(range(seg * n, seg * n + n))]
    mi += [1, 1]
    BL.mesh("wheel", vs, fs, [m["rind"], m["cheese"]], smooth=False, mi=mi, parent=ch)
    hole = K.mat("holeC", "#c98f1e", 0.6)
    for (a, q, z, s) in ((-60, 0.10, 0.10, 0.017), (-60, 0.17, 0.05, 0.022), (-60, 0.18, 0.12, 0.012), (240, 0.08, 0.05, 0.018), (240, 0.16, 0.11, 0.020), (240, 0.19, 0.05, 0.011)):
        A = math.radians(a)
        K.ball("hole", (s, s, s), (q * math.cos(A), q * math.sin(A), z), hole, ch, seg=14)
    r["cheese"] = ch
    r["broom"] = []
    for i in range(5):
        b = K.empty("broom", FAR)
        K.tube("bs", [(0, 0, 0), (0, 0, 1.30)], 0.019, m["wood"], b, kind="POLY")
        K.clay("bb", [("caps", (0, 0, 1.27), (0, 0, 1.40), 0.045, 0.09), ("caps", (0, 0, 1.40), (0, 0, 1.66), 0.10, 0.155)], m["straw"], voxel=0.010, smooth_it=1, parent=b)
        for j in range(46):
            a, q = rng.uniform(0, 6.28), rng.uniform(0.6, 1)
            K.tube("bt", [(0.06 * q * math.cos(a), 0.06 * q * math.sin(a), 1.35), (0.165 * q * math.cos(a), 0.165 * q * math.sin(a), 1.64 + rng.uniform(0, 0.12))], 0.0075, m["straw"], b, res=1, kind="POLY")
        K.tube("btie", [(0.075 * math.cos(a), 0.075 * math.sin(a), 1.335) for a in [q * math.pi / 6 for q in range(12)]], 0.012, K.mat("tieC", "#b0302c", 0.8), b, cyclic=True)
        h = K.empty("bh", (0, 0, 1.70), b)
        C.helm(("nasal", "kettle0", "nasal", "kettle0", "nasal")[i], 0.165, h)
        if i in (0, 2, 4):  # a sad little coat
            K.clay("coat", [("caps", (-0.20, 0, 1.08), (0.20, 0, 1.08), 0.06, 0.06), ("caps", (0, 0, 1.05), (0, 0, 0.62), 0.12, 0.17)], P.cloth_mat("coat%d" % i, ("#4f7a3a", "", "#8a5a2c", "", "#3f5f8a")[i], "knit"), voxel=0.014, smooth_it=4, parent=b)
        r["broom"].append((b, h))
    pk = pumpkin(m)
    r["pumps"] = []
    for i in range(12):
        o = K.link(bpy.data.objects.new("pump", pk))
        s = (0.20, 0.17, 0.23, 0.19)[i % 4]
        o.scale = (s, s, s)
        r["pumps"].append((o, s))
    # cauldron and soup (origin = its bottom)
    ca = K.empty("cauldron", FAR)
    K.lathe("caum", [(0, 0.0), (0.18, 0.01), (0.33, 0.10), (0.40, 0.28), (0.37, 0.46), (0.345, 0.52), (0.40, 0.55), (0.40, 0.585), (0.33, 0.57), (0.32, 0.50), (0.36, 0.28), (0.28, 0.12), (0, 0.05)], (0, 0, 0), m["iron"], ca, seg=48)
    for k in (-1, 1):
        K.tube("cah", [(k * 0.385, -0.08, 0.44), (k * 0.50, -0.08, 0.46), (k * 0.50, 0.08, 0.46), (k * 0.385, 0.08, 0.44)], 0.02, m["iron"], ca)
    r["soup"] = K.lathe("soupm", [(0, 0.012), (0.20, 0.008), (0.345, 0.0)], (0, 0, 0.47), m["soup"], ca)
    r["cauldron"] = ca
    r["trivet"] = K.empty("trivet", FAR)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        K.tube("tr", [(0.32 * math.cos(a), 0.32 * math.sin(a), 0.36), (0.44 * math.cos(a), 0.44 * math.sin(a), 0.0)], 0.018, m["iron"], r["trivet"], kind="POLY")
    K.tube("trr", [(0.34 * math.cos(a), 0.34 * math.sin(a), 0.36) for a in [q * math.pi / 10 for q in range(20)]], 0.018, m["iron"], r["trivet"], cyclic=True)
    # bucket on a rope (origin = where the rope is tied), full of soup or of firewood
    bu = K.empty("bucket", FAR)
    K.lathe("bum", [(0, -0.50), (0.145, -0.50), (0.185, -0.20), (0.170, -0.20), (0.135, -0.47), (0, -0.47)], (0, 0, 0), m["plank"], bu, seg=32)
    for z, q in ((-0.45, 0.156), (-0.26, 0.182)):
        K.tube("buh", [(q * math.cos(a), q * math.sin(a), z) for a in [i * math.pi / 10 for i in range(20)]], 0.011, m["iron"], bu, cyclic=True, res=3)
    K.tube("bua", [(-0.18, 0, -0.22), (-0.15, 0, -0.06), (0, 0, 0.0), (0.15, 0, -0.06), (0.18, 0, -0.22)], 0.010, m["iron"], bu)
    r["busoup"] = K.lathe("bus", [(0, 0.008), (0.10, 0.006), (0.172, 0.0)], (0, 0, -0.235), m["soup"], bu)
    r["wood"] = K.empty("firewood", (0, 0, -0.30), bu)
    lg = K.scan("logC", "bark_brown_02", 0.7, tint="#c89a70", fallback="#5a3a24")
    for (x, y, a, b, h) in ((-0.06, -0.03, -0.20, 0.10, 0.42), (0.06, -0.05, 0.16, 0.12, 0.38), (0.0, 0.05, 0.02, -0.12, 0.46), (0.09, 0.05, 0.28, -0.08, 0.34), (-0.09, 0.05, -0.30, -0.05, 0.33)):
        K.tube("lg", [(x, y, -0.1), (x + a * 0.5, y - b * 0.5, h)], 0.042, lg, r["wood"], kind="POLY")
        q = V((a * 0.5, -b * 0.5, h + 0.1)).normalized()
        K.lathe("lge", [(0, 0.003), (0.040, 0.0)], V((x + a * 0.5, y - b * 0.5, h)) + q * 0.002, K.mat("cutC", "#e2b27a", 0.7), r["wood"], rot=q.to_track_quat("Z", "Y").to_euler(), seg=16)
    fl = K.empty("daisy", (0.03, -0.13, 0.26), r["wood"])
    K.tube("ds", [(0, 0, -0.25), (0.01, -0.01, 0.0)], 0.005, m["stalk"], fl)
    for i in range(8):
        a = i * math.pi / 4
        K.ball("dp", (0.030, 0.012, 0.006), (0.036 * math.cos(a) + 0.01, -0.012, 0.036 * math.sin(a)), K.mat("petal", "#ffffff", 0.6, sss=0.2), fl, seg=12, rot=(math.pi / 2, -a, 0) if False else (0, -a, 0))
    K.ball("dc", (0.018, 0.010, 0.018), (0.01, -0.018, 0), K.mat("dcen", "#f6b51e", 0.6), fl, seg=14)
    r["bucket"] = bu
    r["rope"] = K.tube("ropem", [(0, 0, 0), (0, 0, 1)], 0.013, m["rope"], kind="POLY")
    # ladle, spoons
    la = K.empty("ladle", FAR)
    K.tube("lad", [(0, 0, -0.07), (0, 0, 0.34), (0, -0.01, 0.40)], 0.012, m["wood"], la)
    K.lathe("lab", [(0, -0.058), (0.045, -0.045), (0.066, 0.0), (0.060, 0.002), (0.040, -0.036), (0, -0.046)], (0, -0.03, 0.455), m["wood"], la, rot=(math.radians(68), 0, 0), seg=24, scale=1.25)
    r["ladle"] = la
    r["spoons"] = []
    for i in range(4):
        sp = K.empty("spoon", FAR)
        K.tube("sph", [(0, 0, 0.0), (0, 0, 0.62)], 0.017, m["wood"], sp, radii=[0.9, 1.1], kind="POLY")
        K.ball("spb", (0.085, 0.030, 0.115), (0, 0, 0.70), m["wood"], sp)
        r["spoons"].append(sp)
    # the ram: a trunk with an iron nose, and its ropes
    ra = K.empty("ram", FAR)
    K.tube("ramt", [(0, -1.9, 0), (0, 1.75, 0)], 0.20, lg, ra, kind="POLY")
    K.lathe("ramh", [(0, 0.42), (0.07, 0.40), (0.20, 0.18), (0.235, 0.0), (0.235, -0.30), (0.2, -0.32)], (0, 1.75, 0), m["iron"], ra, rot=(-math.pi / 2, 0, 0))
    for y in (-1.3, -0.35, 0.6, 1.3):
        K.tube("ramr", [(0.215 * math.cos(a), y, 0.215 * math.sin(a)) for a in [q * math.pi / 6 for q in range(12)]], 0.022, m["rope"], ra, cyclic=True, res=3)
    r["ram"] = ra
    # the catapult (origin on the ground, throws towards +y)
    cp = K.empty("catapult", FAR)
    for k in (-1, 1):
        K.box("cb", (0.18, 3.0, 0.20), (k * 0.62, 0, 0.42), m["wood"], 0.03, cp)
        K.tube("cu", [(k * 0.62, 0.75, 0.45), (k * 0.62, 0.35, 1.75)], 0.085, m["wood"], cp, kind="POLY")
        K.tube("cu2", [(k * 0.62, -0.45, 0.45), (k * 0.62, 0.35, 1.75)], 0.075, m["wood"], cp, kind="POLY")
        for y in (-1.15, 1.15):
            K.lathe("cw", [(0.0, 0.07), (0.07, 0.07), (0.09, 0.03), (0.34, 0.035), (0.40, 0.055), (0.42, 0.03), (0.42, -0.03), (0.40, -0.055), (0.34, -0.035), (0.09, -0.03), (0, -0.07)], (k * 0.80, y, 0.42), m["plank"], cp, rot=(0, math.pi / 2, 0), seg=28)
    for y in (-1.35, 1.35):
        K.box("cx", (1.3, 0.16, 0.18), (0, y, 0.42), m["wood"], 0.03, cp)
    K.tube("ctop", [(-0.75, 0.35, 1.72), (0.75, 0.35, 1.72)], 0.10, m["wood"], cp, kind="POLY")
    K.tube("cax", [(-0.7, 0.35, 0.62), (0.7, 0.35, 0.62)], 0.10, m["rope"], cp, kind="POLY")
    arm = K.empty("carm", (0, 0.35, 0.62), cp)
    K.tube("cam", [(0, 0, 0), (0, -2.35, 0.0)], 0.085, m["wood"], arm, kind="POLY")
    K.lathe("cbowl", [(0, 0.0), (0.18, 0.02), (0.30, 0.13), (0.33, 0.20), (0.30, 0.20), (0.16, 0.06), (0, 0.045)], (0, -2.45, 0.04), m["plank"], arm, seg=28)
    r["catapult"], r["carm"] = cp, arm
    # lantern, spyglass, map
    ln = K.empty("lantern", FAR)
    K.lathe("lnb", [(0, 0), (0.07, 0), (0.075, 0.015), (0.06, 0.02), (0, 0.02)], (0, 0, 0), m["iron"], ln)
    K.lathe("lnt", [(0, 0.235), (0.02, 0.23), (0.07, 0.18), (0.075, 0.17), (0, 0.17)], (0, 0, 0), m["iron"], ln)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        K.tube("lnp", [(0.055 * math.cos(a), 0.055 * math.sin(a), 0.01), (0.055 * math.cos(a), 0.055 * math.sin(a), 0.175)], 0.005, m["iron"], ln, kind="POLY")
    K.lathe("lnf", [(0, 0.12), (0.012, 0.09), (0.020, 0.055), (0.012, 0.03), (0, 0.025)], (0, 0, 0.015), K.glow("lnfm", "#ffc46a", 22), ln, seg=12)
    r["lanL"] = K.point("lanL", (0, 0, 0.32), 5, "#ffab55", 0.03, ln)
    r["lantern"] = ln
    sg = K.empty("spy", FAR)
    brass = K.mat("brass", "#d6a04a", 0.25, metal=1.0)
    K.lathe("spm", [(0, 0), (0.020, 0), (0.020, 0.13), (0.026, 0.13), (0.026, 0.25), (0.033, 0.25), (0.033, 0.37), (0.038, 0.38), (0.038, 0.40), (0, 0.40)], (0, 0, 0), brass, sg, rot=(math.pi / 2, 0, 0), seg=24)
    r["spy"] = sg
    mp = K.empty("map", FAR)
    K.sheet("mapm", lambda u, v: ((u - 0.5) * 0.95, (v - 0.5) * 0.62, 0.004 + 0.02 * (max(0, abs(u - 0.5) - 0.42) / 0.08) ** 2), 24, 12, m["paper"], mp, thick=0.003)
    ink = K.mat("inkC", "#6a3a22", 0.9)
    K.tube("mapc", [(-0.16, 0.10, 0.008), (-0.16, 0.22, 0.008), (0.16, 0.22, 0.008), (0.16, 0.10, 0.008), (0.03, 0.10, 0.008)], 0.005, ink, mp, kind="POLY")
    K.tube("mapr", [(0, 0.10, 0.008), (0.05, -0.02, 0.008), (-0.03, -0.12, 0.008), (0.02, -0.26, 0.008)], 0.004, ink, mp)
    r["map"] = mp
    r["peb"] = [K.ball("peb", (0.026, 0.024, 0.017), FAR, K.mat("peb%d" % (i > 0), "#3f8a4a" if i == 0 else "#b0302c", 0.5, coat=0.3), seg=18) for i in range(8)]
    # ---- fires, snow, dust
    r["fires"] = [fire("fireA", 0.9, 90), fire("fireB", 1.3, 420), fire("fireC", 1.3, 260)]
    r["torches"] = []
    tg = K.glow("torchd", "#ffa040", 26)
    tg.cycles.emission_sampling = "NONE"
    tb = K.link(bpy.data.objects.new("torches", bpy.data.meshes.new("torches")))
    vs, fs = [], []
    q = random.Random(5)
    for e in r["army2"]:
        for o in e.children:
            if q.random() < 0.30:
                x, y = o.location.x + 0.35, o.location.y + 0.2
                z = 2.35 + (field(K.clamp((x + 60) / 120), K.clamp((0.3 - y) / 74))[2])
                n0 = len(vs)
                vs += [(x, y, z + 0.34), (x + 0.10, y, z), (x, y + 0.10, z), (x - 0.10, y, z), (x, y - 0.10, z), (x, y, z - 0.12)]
                fs += [(n0, n0 + 1 + i, n0 + 1 + (i + 1) % 4) for i in range(4)] + [(n0 + 5, n0 + 1 + (i + 1) % 4, n0 + 1 + i) for i in range(4)]
    tb.data.from_pydata(vs, [], fs)
    tb.data.materials.append(tg)
    r["torch"] = tb
    for e in (*r["army"], *r["army2"]):  # the figures stand on the hills
        for o in e.children:
            o.location.z = field(K.clamp((o.location.x + 60) / 120), K.clamp((0.3 - o.location.y) / 74))[2] + 0.01
    caps = []
    for i in range(10):
        x = -7.2 + PER * i
        caps.append(("caps", (x - 0.30, 0.19, TOP + 0.11), (x + 0.30, 0.19, TOP + 0.11), 0.12, 0.12))
    r["snowc"] = [K.clay("snowcap", caps, m["snow"], voxel=0.04, smooth_it=5), K.clay("snowsill", [("caps", (x - 0.24, 0.06, SILL + 0.0), (x + 0.24, 0.06, SILL + 0.0), 0.06, 0.06) for x in GAPS] + [("caps", (x - 0.24, 0.34, SILL + 0.0), (x + 0.24, 0.34, SILL + 0.0), 0.05, 0.05) for x in GAPS], m["snow"], voxel=0.03, smooth_it=4)]
    r["snowc"] += [K.box("snoww", (15.0, 1.5, 0.05), (0, 1.32, WALK + 0.012), m["snow"], 0.02), K.sheet("snowy", lambda u, v: (-7 + 14 * u, 2.3 + 10.7 * v, 0.05 + 0.04 * noise.noise(V((14 * u, 11 * v, 1)))), 70, 50, m["snow"], sub=0)]
    fk = K.mat("flakeC", "#ffffff", 0.9, emit=0.35)
    r["flakes"] = []
    for i in range(240):
        o = K.ball("flake", rng.uniform(0.010, 0.022), FAR, fk, seg=8)
        r["flakes"].append((o, rng.random(), rng.random(), rng.random(), rng.uniform(0.7, 1.2)))
    r["puffs"], r["puffs2"] = BL.puffs("duster", "#cbb48e", 12), BL.puffs("steam", "#f4f4f8", 10)
    # ---- light
    assets.sky(bpy.context.scene, "kloofendal_48d_partly_cloudy_puresky", 1.0)
    w = bpy.context.scene.world
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    env = next(n for n in nt.nodes if n.type == "TEX_ENVIRONMENT")
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type, mx.blend_type, mx.name = "RGBA", "MULTIPLY", "tint"
    mx.inputs["Factor"].default_value = 1.0
    nt.links.new(env.outputs["Color"], mx.inputs["A"])
    nt.links.new(mx.outputs["Result"], bg.inputs["Color"])
    r["world"], r["tint"], r["bg"] = nt, next(i for i, s in enumerate(mx.inputs) if s.name == "B" and s.type == "RGBA"), bg.name
    r["sun"] = K.link(bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")))
    r["sun"].data.angle = 0.02
    r["char"] = K.area("char", FAR, (0, 0, 0), 0.9, 10, "#ffe8d0")
    r["fill"] = K.area("fill", FAR, (0, 0, 0), 3.0, 40, "#dfe8ff")
    r["warm"] = K.area("warm", (0, 7.5, 3.4), (0, 5, 0), 3.0, 0, "#ffb870")
    # stars and a moon, for the quiet night
    sm = K.glow("starC", "#ffffff", 6)
    sm.cycles.emission_sampling = "NONE"
    vs, fs = [], []
    for _i in range(420):
        a, h = rng.uniform(0, 2 * math.pi), rng.uniform(0.05, 1.35)
        d = V((math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h)))
        c, s = d * 260, rng.uniform(0.16, 0.46)
        x = d.orthogonal().normalized()
        y = d.cross(x)
        n0 = len(vs)
        vs += [tuple(c + x * s), tuple(c + y * s), tuple(c - x * s), tuple(c - y * s)]
        fs += [(n0, n0 + 1, n0 + 2, n0 + 3)]
    r["stars"] = BL.mesh("stars", vs, fs, sm, smooth=False)
    r["moon"] = K.ball("moonC", 9, (-70, 235, 95), K.glow("moonm", "#fff4d8", 3.2))
    for o in (r["stars"], r["moon"]):
        o.visible_shadow = o.visible_diffuse = False
    return r
