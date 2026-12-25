"""The sets of "100 días en la cárcel": the cell (back wall at y = BACK, bars at y = FRONT), the earth cut open with the
tunnel in it (T), the shaft that goes up (U) and the guard's office (G)."""

from __future__ import annotations

import math
import random

import bpy

from film3d.carcel import cast as C
from film3d.lib import build as BL
from film3d.lib import kit as K

V, FAR = K.V, C.FAR
ROLLS = 9
BACK, FRONT, W, TOP = 3.2, -1.1, 2.1, 3.0
HOLE = V((0.55, BACK, 0.98))
WIN = (-1.30, -0.40, 1.98, 2.66)
BED = V((-1.52, 1.95, 0))
T = V((30, 0, 0))
U = V((45, 0, 0))
G = V((60, 0, 0))


def mats():
    m = {}
    m["stone"] = BL.vary(K.scan("stonew", "concrete_wall_007", 1.7, tint="#c9c0b2", fallback="#8f887c", rough=0.85), 0.62, 1.12, 0.10)
    m["joint"] = K.mat("joint", "#4a443d", 0.95, bump=(30, 0.5))
    m["slab"] = BL.vary(K.scan("slabw", "concrete_wall_007", 2.1, tint="#a8a39c", fallback="#7a756c", rough=0.6), 0.7, 1.1, 0.05)
    m["iron"] = K.scan("ironw2", "rusty_metal_02", 0.9, tint="#7f8a98", fallback="#4a5260", rough=0.4)
    m["steel"] = K.mat("steelc", "#c8c4ba", 0.22, metal=1.0)
    m["wood"] = K.scan("woodb", "rough_wood", 1.0, tint="#d8a878", fallback="#7a5434")
    m["earth"] = K.scan("earthm", "brown_mud_02", 2.2, tint="#d8b08c", fallback="#6a4a30", rough=0.95)
    m["paper"] = K.mat("paperb", "#f0e6cc", 0.85)
    m["chalk"] = K.mat("chalk", "#f6efdf", 0.9, emit=0.22)
    m["linen"] = K.mat("linen", "#d8ccb0", 0.9, sheen=0.3, bump=(20, 0.2))
    m["black"] = K.mat("blackb", "#17151a", 0.35, coat=0.4)
    m["gold"] = K.mat("goldm", "#e3ad3c", 0.22, metal=1.0)
    m["dark"] = K.mat("darkh", "#1a120c", 1.0)
    m["bone"] = K.mat("bone", "#efe2c2", 0.6, sss=0.1, bump=(25, 0.3))
    return m


# ---------------------------------------------------------------- props


def spoon(name, m, L=0.20, bowl=0.028, mat=None, half=None):
    """Handle along +z from 0, bowl at the top. half: 'low' or 'top' piece of the broken one."""
    e = K.empty(name, FAR)
    mt = mat or m["steel"]
    z1 = L - bowl * 1.5
    if half != "top":
        K.tube(name + "_h", [(0, 0, 0), (0, 0.002, z1 * 0.5), (0, -0.002, z1 if half is None else z1 * 0.62)], bowl * 0.17, mt, e, radii=[1.7, 0.9, 0.95])
    if half != "low":

        def f(u, v):
            a, r = 2 * math.pi * u, v
            w, h = bowl * 0.82 * r, bowl * 1.55 * r
            return (w * math.cos(a), 0.40 * bowl * (r * r - 1) * -1 - 0.0, L + h * math.sin(a))

        K.sheet(name + "_b", f, 26, 8, mt, e, thick=bowl * 0.07)
        if half == "top":
            K.tube(name + "_n", [(0, -0.002, z1 * 0.64), (0, 0, L - bowl * 1.3)], bowl * 0.16, mt, e)
    return e


def ladle(m):
    """The big one: handle along +z, the bowl to -y at the top."""
    e = K.empty("ladle", FAR)
    K.tube("la_h", [(0, 0, 0), (0, 0, 0.30), (0, 0.004, 0.50), (0, -0.012, 0.60)], 0.0115, m["steel"], e, radii=[1.3, 0.9, 0.9, 1.0])
    K.tube("la_hook", [(0, 0, 0.0), (0, 0.012, -0.03), (0, 0.032, -0.025), (0, 0.034, 0.0)], 0.0085, m["steel"], e)
    R_ = 0.088
    pr = [(R_ * math.sin(a), -R_ * math.cos(a)) for a in [i * 1.45 / 9 for i in range(10)]]
    pr += [(R_ * 1.05, -R_ * 0.08), (R_ * 1.02, -R_ * 0.05)] + [(0.93 * r, 0.93 * z) for r, z in reversed(pr)]
    K.lathe("la_b", pr, (0, -0.095, 0.625), m["steel"], e, seg=36, rot=(-0.35, 0, 0))
    return e


def fork(m):
    e = K.empty("fork", FAR)
    K.tube("fo_h", [(0, 0, 0), (0, 0.003, 0.08), (0, 0, 0.155)], 0.0052, m["steel"], e, radii=[1.7, 0.9, 1.0])
    K.clay("fo_n", [("caps", (-0.012, 0, 0.170), (0.012, 0, 0.170), 0.006, 0.006), ("caps", (0, 0, 0.150), (0, 0, 0.170), 0.006, 0.009)], m["steel"], voxel=0.0016, smooth_it=3, parent=e)
    for i in range(4):
        x = -0.0145 + 0.0097 * i
        K.tube("fo_t", [(x, 0, 0.170), (x, -0.004, 0.20), (x, 0.0, 0.232)], 0.0030, m["steel"], e, radii=[1.1, 1.0, 0.4])
    return e


def poster(m):
    """A beach nobody in here will see soon. Hangs from its top edge and rolls up like a blind."""
    e = K.empty("poster", V((HOLE.x, BACK - 0.045, 1.62)))
    w, h = 0.92, 1.22
    n, k = 18, 26

    def flat(u, v):
        x, z = (u - 0.5) * w, -h * v
        c = 0.03 * max(0, abs(u - 0.5) - 0.36) * 8 * max(0, v - 0.78) * 4
        return (x, -0.004 - c - 0.004 * math.sin(u * 7 + v * 5), z)

    def rolled(q):  # like a blind, from the bottom; q: how much of it is in the roll
        def fn(u, v):
            x, y, z = flat(u, v)
            v0 = 1 - q
            if v <= v0:
                return (x, y * (1 - q), -h * v)
            s = (v - v0) * h
            r0 = 0.075
            a = s / r0
            r = r0 - 0.0016 * a
            tilt = 0.05 * (u - 0.5) * q
            return (x, -r0 + r * math.cos(a) - 0.004, -h * v0 - r * math.sin(a) + tilt)

        return fn

    cols = {"sky": "#58b7e6", "sea": "#1f86b8", "sand": "#f0d28a", "sun": "#ffd84a", "edge": "#f4ecd8", "leaf": "#2f8f4a", "trunk": "#8a5a34", "foam": "#e8f6fa"}
    ms = [K.mat("po_" + q, c, 0.7, coat=0.15) for q, c in cols.items()]
    key = list(cols)

    def colour(u, v):
        x, y = u, v
        if min(x, 1 - x) < 0.05 or min(y, 1 - y) < 0.04:
            return "edge"
        px = 0.30 + 0.12 * (0.86 - y) ** 1.4
        for a in (-2.75, -2.2, -1.2, -0.55, 0.05, 2.9):  # the palm
            tx, ty = 0.36, 0.335
            dx, dy = (x - tx) * 0.75, y - ty
            s = dx * math.cos(a) + dy * math.sin(a)
            q = -dx * math.sin(a) + dy * math.cos(a) - 1.1 * s * s
            if 0 < s < 0.24 and abs(q) < 0.026 * math.sin(math.pi * min(1, s / 0.24)) + 0.004:
                return "leaf"
        if 0.33 < y < 0.88 and abs(x - px) < 0.018:
            return "trunk"
        if (x - 0.72) ** 2 * 0.56 + (y - 0.22) ** 2 < 0.0062:
            return "sun"
        if y > 0.78 + 0.03 * math.sin(x * 9):
            return "sand"
        if y > 0.755 + 0.03 * math.sin(x * 9):
            return "foam"
        if y > 0.52:
            return "foam" if abs((y * 14 + 0.25 * math.sin(x * 22)) % 1 - 0.5) < 0.05 and (x * 5 + y * 3) % 1 < 0.6 else "sea"
        return "sky"

    N, M = n * 5, k * 5
    vs = [flat(i / N, j / M) for j in range(M + 1) for i in range(N + 1)]
    fs, mi = [], []
    for j in range(M):
        for i in range(N):
            fs.append((j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i))
            mi.append(key.index(colour((i + 0.5) / N, (j + 0.5) / M)))
    ob = BL.mesh("posterm", vs, fs, ms, mi=mi, parent=e)
    ob.shape_key_add(name="Basis")
    for k_ in range(1, ROLLS + 1):
        fn = rolled(0.74 * k_ / ROLLS)
        sk = ob.shape_key_add(name=f"roll{k_}")
        for i_, p in enumerate(sk.data):
            p.co = fn((i_ % (N + 1)) / N, (i_ // (N + 1)) / M)
    for x in (-0.42, 0.42):
        K.ball("pin", 0.014, (x, -0.012, -0.03), K.mat("pinr", "#d8362a", 0.3, coat=0.6), e, seg=14)
    return e, ob


def marks(m):
    """A hundred days scratched under the window, in fives."""
    rng, out = random.Random(3), []
    for g in range(20):
        c, q = g % 4, g // 4
        x0, z = -1.32 + 0.27 * c, 1.78 - 0.205 * q
        for i in range(5):
            if i < 4:
                a, b = V((x0 + 0.044 * i + rng.uniform(-0.005, 0.005), 0, z + 0.07)), V((x0 + 0.044 * i + rng.uniform(-0.008, 0.008), 0, z - 0.07))
            else:
                a, b = V((x0 - 0.028, 0, z - 0.05)), V((x0 + 0.165, 0, z + 0.045))
            t = K.tube("mark", [a, a.lerp(b, 0.5), b], 0.0085, m["chalk"], res=2, radii=[0.7, 1.1, 0.6])
            t.location.y = BACK - 0.028
            out.append(t)
    return out


def mattress(m):
    """One rounded, buttoned mattress of unit height: its z scale is the earth hidden inside."""
    e = K.empty("matt", BED + V((0, 0, 0.36)))
    vs, fs = [], []
    hx, hy = 0.40, 0.93
    nu, nv = 60, 22
    for j in range(nv + 1):
        a = -math.pi / 2 + math.pi * j / nv
        ca, sa = max(0.0, math.cos(a)) ** 0.42, math.copysign(abs(math.sin(a)) ** 0.62, math.sin(a))
        for i in range(nu):
            b = 2 * math.pi * i / nu
            cx, cy = math.copysign(abs(math.cos(b)) ** 0.42, math.cos(b)), math.copysign(abs(math.sin(b)) ** 0.30, math.sin(b))
            bul = 1 + 0.05 * math.sin(3 * b + 1) * math.cos(a) + 0.03 * math.sin(5 * b)
            vs.append((hx * cx * ca * bul, hy * cy * ca * bul, 0.5 + 0.5 * sa))
    for j in range(nv):
        for i in range(nu):
            fs.append((j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i))
    mt = K.mat("ticking", "#e9e0cc", 0.9, sheen=0.4, bump=(30, 0.25))
    BL.stripes(mt, "#4a6d96", "#efe6d2", 11, axis="Y", coord="Generated", share=0.30)
    BL.mesh("mattm", vs, fs, mt, parent=e)
    return e


# ---------------------------------------------------------------- the cell


def cell(m, r):
    st = m["stone"]
    hx0, hx1, hz0, hz1 = 0.20, 0.92, 0.75, 1.25
    rects = BL.courses(-W, W, 0, TOP, 0.25, seed=4, holes=((WIN[0], WIN[1], WIN[2] - 0.0, WIN[3]), (hx0, hx1, hz0, hz1)))
    BL.wall("back", rects, BACK, 0.34, st, seed=2)
    for z in (0.25 * i for i in range(1, 12)):
        _ = z
    # mortar: a sheet just behind the faces, open at the window and at the hole
    for x0, x1, z0, z1 in ((-W, WIN[0], 0, TOP), (WIN[0], WIN[1], 0, WIN[2]), (WIN[0], WIN[1], WIN[3], TOP), (WIN[1], hx0, 0, TOP), (hx0, hx1, 0, hz0), (hx0, hx1, hz1, TOP), (hx1, W, 0, TOP)):
        K.box("mort", (x1 - x0, 0.26, z1 - z0), ((x0 + x1) / 2, BACK + 0.17, (z0 + z1) / 2), m["joint"], 0.0)
    BL.wall("left", BL.courses(FRONT, BACK, 0, TOP, 0.25, seed=8), 0, -0.3, st, seed=5, side=-W)
    BL.wall("right", BL.courses(FRONT, BACK, 0, TOP, 0.25, seed=9), 0, 0.3, st, seed=6, side=W)
    for x in (-W - 0.17, W + 0.17):
        K.box("mort", (0.26, BACK - FRONT, TOP), (x, (BACK + FRONT) / 2, TOP / 2), m["joint"], 0.0)
    vs, fs, rng = [], [], random.Random(6)
    for i in range(8):  # floor slabs, also in the corridor
        for j in range(15):
            x0, y0 = -W - 0.2 + 0.58 * i + (0.29 if j % 2 else 0) - 0.3, FRONT - 3.4 + 0.52 * j
            BL.block(vs, fs, (x0 + 0.29, y0 + 0.26, -0.05 + rng.uniform(-0.006, 0.006)), (0.284, 0.254, 0.05), 0.016, 0.006, rng.random() * 80)
    BL.mesh("floor", vs, fs, m["slab"])
    K.box("under", (6, 9, 0.05), (0, 0, -0.09), m["joint"], 0.0)
    K.box("ceil", (4.6, BACK - FRONT + 0.5, 0.2), (0, (BACK + FRONT) / 2, TOP + 0.1), m["joint"], 0.0)
    for y in (0.2, 1.5, 2.8):
        K.box("beam", (4.3, 0.20, 0.22), (0, y, TOP - 0.08), m["wood"], 0.02)
    # the blocks of the hole, by stage: whole, with a finger hole, gone
    whole = [(hx0, 0.55, 0.75, 1.0), (0.55, hx1, 0.75, 1.0), (hx0, 0.38, 1.0, 1.25), (0.38, 0.74, 1.0, 1.25), (0.74, hx1, 1.0, 1.25)]
    s0 = K.empty("stage0")
    BL.wall("st0", whole, BACK, 0.34, st, seed=3).parent = s0
    s1 = K.empty("stage1")
    BL.wall("st1", [q for i, q in enumerate(whole) if i != 3], BACK, 0.34, st, seed=3).parent = s1

    def crater(u, v):
        x, z = 0.386 + 0.348 * u, 1.006 + 0.238 * v
        dx, dz = x - HOLE.x - 0.005, z - 1.12
        a = math.atan2(dz, dx)
        d = math.hypot(dx, dz) / (1 + 0.16 * math.sin(3 * a + 1) + 0.10 * math.sin(5 * a))
        y = 0.012 * math.exp(-((d - 0.055) / 0.02) ** 2) * -0.3 + 0.022 * (1 - K.ss(d, 0.032, 0.075)) + 0.26 * (1 - K.ss(d, 0.018, 0.034))
        e = max(0, abs(u - 0.5) - 0.46) + max(0, abs(v - 0.5) - 0.44)
        return (x, BACK - 0.004 + y + 0.6 * e + 0.004 * math.sin(x * 60) * math.sin(z * 75), z)

    K.sheet("crater", crater, 70, 54, st, s1, sub=0)
    s2 = K.empty("stage2")
    vs, fs, rng = [], [], random.Random(11)
    for i in range(11):  # what is left round the big hole: broken stones
        a = 2 * math.pi * i / 11 + 0.2
        cx, cz = HOLE.x + 0.008 + 0.355 * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), 1.0 + 0.245 * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))
        BL.block(vs, fs, (cx, BACK + 0.16, cz), (rng.uniform(0.055, 0.10), 0.15, rng.uniform(0.045, 0.075)), 0.02, 0.016, rng.random() * 90, 7, rng.uniform(-0.5, 0.5))
    BL.mesh("st2", vs, fs, st, parent=s2)

    def bore(u, v):
        a = 2 * math.pi * u
        q = 1 + 0.07 * math.sin(3 * a + v * 9) + 0.05 * math.sin(5 * a - v * 7)
        return (HOLE.x + 0.36 * q * math.cos(a), BACK + 0.10 + 1.5 * v, 1.0 - 0.10 * v + 0.27 * q * math.sin(a))

    K.sheet("bore", bore, 40, 20, m["earth"], s2, sub=0)
    K.box("boreend", (0.9, 0.02, 0.8), (HOLE.x, BACK + 1.55, 0.95), m["dark"], 0.0, s2)
    r["stages"] = [s0, s1, s2]
    # window: sill, bars, the sky behind
    x0, x1, z0, z1 = WIN
    for i in range(4):
        K.tube("wbar", [(x0 + 0.18 * (i + 1), BACK + 0.12, z0 - 0.03), (x0 + 0.18 * (i + 1), BACK + 0.12, z1 + 0.03)], 0.021, m["iron"], kind="POLY")
    BL.wall("sill", [(x0 - 0.10, x1 + 0.10, z0 - 0.11, z0)], BACK - 0.09, 0.40, st, seed=9)
    r["skyw"] = K.glow("skywin", "#ffffff", 1.0)
    K.box("skyb", (3.4, 0.02, 2.6), (-0.85, BACK + 1.6, 2.9), r["skyw"], 0.0)
    # the bed
    for x in (BED.x - 0.42, BED.x + 0.42):
        for y in (BED.y - 0.96, BED.y + 0.96):
            K.tube("post", [(x, y, 0), (x, y, 0.92 if y > BED.y else 0.66)], 0.024, m["iron"], kind="POLY")
            K.ball("knob", 0.036, (x, y, 0.94 if y > BED.y else 0.68), m["iron"], seg=16)
        K.box("rail", (0.03, 1.9, 0.06), (x, BED.y, 0.33), m["iron"], 0.008)
    for y, zz in ((BED.y + 0.96, 0.86), (BED.y - 0.96, 0.60)):
        for z in (zz, 0.34):
            K.tube("rung", [(BED.x - 0.42, y, z), (BED.x + 0.42, y, z)], 0.018, m["iron"], kind="POLY")
        for i in range(1, 5):
            K.tube("rung", [(BED.x - 0.42 + 0.168 * i, y, 0.34), (BED.x - 0.42 + 0.168 * i, y, zz)], 0.012, m["iron"], kind="POLY")
    r["matt"] = mattress(m)
    r["pillow"] = K.box("pillow", (0.56, 0.32, 0.14), BED + V((0, 0.70, 0.60)), m["linen"], 0.06)
    # a stool with the tin plate and the cup, a bucket
    s = K.empty("stool", (1.55, 2.45, 0))
    K.lathe("sttop", [(0, 0.46), (0.17, 0.46), (0.185, 0.445), (0.185, 0.42), (0.17, 0.41), (0, 0.41)], (0, 0, 0), m["wood"], s)
    for i in range(3):
        a = i * 2.094 + 0.4
        K.tube("stleg", [(0.11 * math.cos(a), 0.11 * math.sin(a), 0.42), (0.18 * math.cos(a), 0.18 * math.sin(a), 0)], 0.02, m["wood"], s, kind="POLY")
    K.lathe("plate", [(0, 0.475), (0.09, 0.475), (0.115, 0.495), (0.135, 0.50), (0.133, 0.492), (0.11, 0.482), (0, 0.465)], (0, 0, 0), m["steel"], s)
    b = K.empty("bucket", (1.72, 1.55, 0))
    K.lathe("bk", [(0, 0.005), (0.11, 0.0), (0.115, 0.01), (0.155, 0.28), (0.163, 0.285), (0.155, 0.292), (0.146, 0.28), (0.108, 0.02), (0, 0.02)], (0, 0, 0), m["steel"], b)
    K.tube("bkh", [(-0.155, 0, 0.27), (-0.15, -0.09, 0.20), (0, -0.17, 0.12), (0.15, -0.09, 0.20), (0.155, 0, 0.27)], 0.006, m["steel"], b)
    r["poster"], r["posterm"] = poster(m)
    r["roll"] = K.empty("roll", FAR)  # the poster on the floor, later on
    K.sheet("rollm", lambda u, v: ((u - 0.5) * 0.92, (0.030 + 0.010 * v) * math.cos(v * 15), 0.042 + (0.030 + 0.010 * v) * math.sin(v * 15)), 4, 60, K.mat("po_edge", "#f4ecd8", 0.7), r["roll"], thick=0.003)
    r["marks"] = marks(m)
    # rubble under the hole, more every time
    rng = random.Random(21)
    r["rubble"] = []
    for q, n in enumerate((16, 34)):
        sp = []
        for _ in range(n):
            a, d = rng.uniform(math.pi, 2 * math.pi), rng.uniform(0.02, 0.14 + 0.16 * q) ** 0.9
            rr = rng.uniform(0.007, 0.020 + 0.012 * q)
            sp.append(((HOLE.x + 1.6 * d * math.cos(a), BACK - 0.07 + d * math.sin(a), rr * 0.5), rr, 0.7))
        r["rubble"].append(BL.rocks(f"rubble{q}", sp, m["stone"], q))
    r["crumbs"] = [BL.rocks("crumb", [((0, 0, 0), q, 0.8)], m["stone"], i) for i, q in enumerate([rng.uniform(0.006, 0.017) for _ in range(34)])]
    r["dust"] = BL.puffs("dust", "#cdb89c", 12)
    # the bars between the cell and the corridor; the door slides
    y = FRONT
    door = r["door"] = K.empty("door", (0, y, 0))
    for i in range(22):
        x = -W + 0.20 * i
        on = -0.55 < x < 0.55
        K.tube("bar", [(x, 0 if on else y, 0.05 if on else 0), (x, 0 if on else y, 2.18 if on else TOP)], 0.021, m["iron"], door if on else None, kind="POLY", res=8)
    for z in (0.06, 1.02, 2.18):
        K.box("drail", (1.10, 0.05, 0.075), (0.0, 0, z), m["iron"], 0.012, door)
    for z in (0.05, 1.02, 2.27):
        for a, b_ in ((-W, -0.60), (0.60, W)):
            K.box("rail", (b_ - a, 0.055, 0.075), ((a + b_) / 2, y, z), m["iron"], 0.012)
    K.box("rail", (2 * W, 0.075, 0.085), (0, y, 2.27), m["iron"], 0.012)
    K.box("lockb", (0.15, 0.09, 0.24), (0.50, -0.01, 1.02), m["iron"], 0.02, door)
    K.ball("lockh", (0.030, 0.012, 0.036), (0.50, -0.058, 1.03), m["gold"], door, seg=20)
    K.box("lockk", (0.009, 0.02, 0.034), (0.50, -0.062, 1.025), m["black"], 0.003, door)


# ---------------------------------------------------------------- the earth, cut open


def seg_d(x, z, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = K.clamp(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz + 1e-9))
    return math.hypot(x - a[0] - t * dx, z - a[1] - t * dz)


def cut(name, O, m, lines, box, extras=(), deep=1.0, n=(260, 330), top=None):
    """The earth in front of us, with tunnels carved in it. lines: (points, radius); box: x0, x1, z0, z1."""
    x0, x1, z0, z1 = box

    def f(u, v):
        x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * v
        d = 9.0
        for pts, rad in lines:
            for a, b in zip(pts, pts[1:], strict=False):
                d = min(d, seg_d(x, z, a, b) - rad)
        for cx, cz, rx, rz in extras:
            d = min(d, (math.hypot((x - cx) / rx, (z - cz) / rz) - 1) * min(rx, rz))
        d += 0.035 * math.sin(x * 9 + z * 4) * math.cos(z * 8 - x * 3) + 0.018 * math.sin(x * 23 + 1) * math.sin(z * 21)
        y = deep * (1 - K.ss(d, -0.20, 0.05)) ** 0.75
        y += 0.018 * math.sin(x * 13 + z * 5) * math.sin(z * 17 + 2) + 0.03 * math.sin(x * 3.1) * math.sin(z * 2.7)
        if top is not None:
            y += 0.0
        return (O.x + x, O.y + y, O.z + z)

    return K.sheet(name, f, *n, m["strata"], sub=0)


def strata(m):
    """Earth in layers: the same scanned mud, darker and lighter in wavy bands, deeper and redder inside the tunnel."""
    e = K.scan("stratam", "brown_mud_02", 1.9, tint="#ffffff", fallback="#7a5638", rough=0.95)
    nt = e.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc, sp, nz, ad, rp, mx = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeValToRGB", "ShaderNodeMix"))
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 0.8, 2
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.9
    nt.links.new(nz.outputs["Fac"], ad.inputs[0])
    nt.links.new(sp.outputs["Z"], ad.inputs[2])
    dv = nt.nodes.new("ShaderNodeMath")
    dv.operation, dv.inputs[1].default_value = "DIVIDE", 5.2
    nt.links.new(ad.outputs[0], dv.inputs[0])
    nt.links.new(dv.outputs[0], rp.inputs[0])
    el = rp.color_ramp.elements
    stops = [(0.0, "#c98a5a"), (0.17, "#a8623c"), (0.20, "#e0b07c"), (0.27, "#d39a66"), (0.30, "#8a5a40"), (0.46, "#b87a4e"), (0.49, "#e8c08c"), (0.54, "#c08a5c"), (0.57, "#7a5238"), (0.75, "#a06a44"), (0.78, "#d8a878"), (0.90, "#5a4030")]
    while len(el) < len(stops):
        el.new(0.5)
    for q, (p, c) in zip(el, stops, strict=True):
        q.position, q.color = p, (*K.lin(c), 1)
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 1
    src = b.inputs["Base Color"]
    if src.links:
        nt.links.new(src.links[0].from_socket, mx.inputs["A"])
    else:
        mx.inputs["A"].default_value = (1, 1, 1, 1)
    gain = nt.nodes.new("ShaderNodeMix")
    gain.data_type, gain.blend_type = "RGBA", "MULTIPLY"
    gain.clamp_result = False
    gain.inputs["Factor"].default_value = 1
    gain.inputs["B"].default_value = (4.4, 4.0, 3.6, 1)
    nt.links.new(rp.outputs[0], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], gain.inputs["A"])
    nt.links.new(gain.outputs["Result"], src)
    m["strata"] = e


def bones(m, O, at, s=1.0, rot=0.0, flip=1):
    """A little dinosaur asleep in the rock."""
    e = K.empty("dino", O + V(at))
    e.rotation_euler = (0, rot, 0)
    e.scale = (s * flip, s, s)
    b = m["bone"]
    K.clay("d_skull", [("ball", (-0.40, 0, 0.12), (0.12, 0.05, 0.09)), ("caps", (-0.42, 0, 0.10), (-0.60, 0, 0.04), 0.06, 0.038), ("caps", (-0.44, 0, 0.02), (-0.58, 0, -0.035), 0.028, 0.018)], b, voxel=0.007, smooth_it=4, parent=e)
    K.ball("d_eye", (0.030, 0.02, 0.030), (-0.40, -0.045, 0.14), m["dark"], e, seg=14)
    for i in range(6):
        K.ball("d_tooth", (0.008, 0.008, 0.016), (-0.47 - 0.022 * i, -0.034, 0.030 - 0.007 * i), b, e, seg=8)
    sp = [(-0.30 + 0.075 * i, 0.10 + 0.10 * math.sin(i * 0.30) - 0.016 * max(0, i - 8) ** 1.5) for i in range(17)]
    for i, (x, z) in enumerate(sp):
        q = 1 - 0.045 * max(0, i - 5)
        K.ball("d_vert", (0.028 * q, 0.022 * q, 0.034 * q), (x, 0, z), b, e, seg=12)
        K.ball("d_sp", (0.010 * q, 0.010, 0.030 * q), (x + 0.006, 0, z + 0.045 * q), b, e, seg=8)
        if 2 <= i <= 8:
            h = 0.23 * math.sin(math.pi * (i - 0.5) / 9)
            K.tube("d_rib", [(x, -0.012, z - 0.02), (x + 0.045, -0.026, z - 0.5 * h), (x + 0.005, -0.012, z - h)], 0.0105, b, e, radii=[1.2, 1.0, 0.6])
    for x, z, k in ((-0.10, 0.02, 1), (0.36, 0.05, -1)):
        K.clay("d_leg", [("caps", (x, -0.01, z), (x + 0.07 * k, -0.02, z - 0.17), 0.024, 0.018), ("caps", (x + 0.07 * k, -0.02, z - 0.17), (x - 0.02 * k, -0.02, z - 0.31), 0.018, 0.014), ("caps", (x - 0.02 * k, -0.02, z - 0.31), (x - 0.09 * k, -0.02, z - 0.33), 0.014, 0.010)], b, voxel=0.006, smooth_it=3, parent=e)
    return e


def sprinkle(name, O, m, box, avoid, n, seed, rmin=0.012, rmax=0.055):
    rng = random.Random(seed)
    sp = []
    while len(sp) < n:
        x, z = rng.uniform(box[0], box[1]), rng.uniform(box[2], box[3])
        if avoid(x, z) < 0.10:
            continue
        r = rmin + (rmax - rmin) * rng.random() ** 2.5
        sp.append((O + V((x, -0.002, z)), r, rng.uniform(0.6, 0.95)))
    return BL.rocks(name, sp, m["stone"], seed)


def worm(m, O, at, yaw=0.0, col="#e58a7c"):
    e = K.empty("worm", O + V(at))
    e.rotation_euler = (0, yaw, 0)
    sk = K.mat("wormm", col, 0.35, coat=0.4, sss=0.3)
    K.clay("w_b", [("caps", (0.0, 0, 0), (0.05, -0.02, 0.035), 0.020, 0.021), ("caps", (0.05, -0.02, 0.035), (0.10, -0.03, 0.02), 0.021, 0.021), ("caps", (0.10, -0.03, 0.02), (0.135, -0.04, 0.075), 0.021, 0.024)], sk, voxel=0.004, smooth_it=4, parent=e)
    for k in (-1, 1):
        K.ball("w_e", 0.012, (0.135 + 0.011 * k, -0.060, 0.085), K.mat("wwhite", "#ffffff", 0.2, coat=1), e, seg=16)
        K.ball("w_p", 0.0062, (0.135 + 0.011 * k, -0.0695, 0.085), m["black"], e, seg=12)
    K.tube("w_s", [(0.122, -0.063, 0.066), (0.135, -0.066, 0.061), (0.148, -0.063, 0.066)], 0.0022, m["black"], e)
    return e


def candle(m, name="candle"):
    e = K.empty(name, FAR)
    K.lathe(name + "_c", [(0, 0), (0.028, 0), (0.028, 0.075), (0.022, 0.085), (0, 0.080)], (0, 0, 0), K.mat("wax", "#f2e4c0", 0.4, sss=0.4), e, seg=20)
    fl = K.empty(name + "_f", (0, 0, 0.115), e)
    K.lathe(name + "_fl", [(0, -0.022), (0.011, -0.008), (0.010, 0.008), (0.004, 0.026), (0, 0.036)], (0, 0, 0), K.glow("flame2", "#ffb04a", 34.0), fl, seg=14)
    li = K.point(name + "L", (0, -0.03, 0.14), 14, "#ff9a48", 0.03, e)
    return e, fl, li


TA = [((0.22, 1.62), (1.0, 1.66), (2.6, 1.86))]  # your tunnel, coming from the right
TB = [((-0.62, 1.60), (-1.4, 1.56), (-3.0, 1.40))]  # the old man's
RT = 0.69


def tunnel(m, r):
    box = (-2.6, 2.6, -1.3, 5.2)
    room = (-0.55, 0.45, 0.30, 0.20)  # the worms' living room
    chest = (0.66, 3.42, 0.27, 0.20)
    av = lambda x, z: min(seg_d(x, z, *TA[0][:2]) - RT, seg_d(x, z, *TA[0][1:]) - RT, seg_d(x, z, *TB[0][:2]) - RT, seg_d(x, z, *TB[0][1:]) - RT, math.hypot((x - room[0]) / 0.36, (z - room[1]) / 0.26) - 1, math.hypot((x - chest[0]) / 0.34, (z - chest[1]) / 0.27) - 1, math.hypot((x + 0.05) / 0.85, (z - 2.86) / 0.42) - 1)  # noqa: E731
    r["cutA"] = cut("cutA", T, m, [(TA[0], RT)], box, (room, chest))
    r["cutB"] = cut("cutB", T, m, [(TA[0], RT), (TB[0], RT), (((-0.7, 1.60), (0.3, 1.62)), 0.52)], box, (room, chest))
    sprinkle("peb", T, m, box, av, 210, 5)
    bones(m, T, (-0.02, -0.01, 2.84), 1.05, 0.08)
    # the worms at home: a lamp, a rug and a picture
    o = T + V((room[0], 0.16, room[1] - 0.17))
    r["worms"] = [worm(m, o, (-0.20, -0.02, 0.02)), worm(m, o, (0.06, -0.05, 0.02), col="#e8a05a")]
    K.tube("wl", [o + V((0, 0.02, 0.36)), o + V((0, 0, 0.27))], 0.003, m["black"], kind="POLY")
    K.lathe("wls", [(0.008, 0.02), (0.035, -0.012), (0.033, -0.012), (0.006, 0.012)], o + V((0, 0, 0.26)), K.mat("wshade", "#d8362a", 0.5, coat=0.4))
    K.ball("wlb", 0.013, o + V((0, 0, 0.243)), K.glow("wbulb", "#ffd08a", 30), seg=12)
    K.point("wormL", o + V((0, -0.06, 0.20)), 2.2, "#ffc27a", 0.02)
    # the chest
    c = T + V((chest[0], 0.10, chest[1] - 0.13))
    K.box("ch", (0.26, 0.16, 0.12), c + V((0, 0, 0.06)), m["wood"], 0.012)
    lid = K.box("chl", (0.27, 0.17, 0.05), c + V((0, 0.095, 0.185)), m["wood"], 0.02)
    lid.rotation_euler = (-1.1, 0, 0)
    for x in (-0.09, 0.09):
        K.box("chb", (0.022, 0.172, 0.13), c + V((x, 0, 0.06)), m["gold"], 0.004)
    rng = random.Random(4)
    for _ in range(26):
        K.lathe("coin", [(0, 0.004), (0.017, 0.004), (0.018, 0), (0.017, -0.004), (0, -0.004)], c + V((rng.uniform(-0.10, 0.10), rng.uniform(-0.06, 0.05), 0.125 + rng.uniform(0, 0.025))), m["gold"], seg=16, rot=(rng.uniform(-1, 1), rng.uniform(-1, 1), 0))
    for x, L in ((-1.05, 0.55), (0.15, 0.40), (1.0, 0.7), (1.35, 0.4)):  # roots
        K.tube("root", [T + V((x, -0.02, 5.1)), T + V((x + 0.08, -0.05, 5.0 - L * 0.5)), T + V((x - 0.05, -0.02, 4.9 - L)), T + V((x + 0.04, 0, 4.8 - L * 1.3))], 0.035, m["wood"], radii=[1.4, 1.0, 0.6, 0.2])
    # the plug between the two tunnels, in pieces that fly
    r["plug"] = []
    for i in range(46):
        q = rng.uniform(0.05, 0.12)
        o = BL.rocks("plugp", [((0, 0, 0), q, 0.85)], m["strata"], i)
        a, d = rng.uniform(0, 6.28), 0.60 * math.sqrt(rng.random())
        r["plug"].append((o, V((-0.20 + rng.uniform(-0.12, 0.10), 0.10 + 0.62 * rng.random(), 1.61 + d * math.sin(a))), V((rng.uniform(0.6, 2.6), rng.uniform(-1.6, 0.4), rng.uniform(0.2, 2.4)))))
    r["crumbsT"] = [BL.rocks("crumbT", [((0, 0, 0), q, 0.8)], m["strata"], i) for i, q in enumerate([rng.uniform(0.010, 0.030) for _ in range(40)])]


UZ = 4.05  # height of the office floor over the bottom of the shaft


def shaft(m, r):
    line = [((-2.6, 0.42), (-0.6, 0.50), (0.0, 0.62)), ((0.0, 0.55), (0.02, 2.2), (0.0, 4.3))]
    box = (-2.1, 2.1, -0.7, UZ - 0.10)
    r["cutU"] = cut("cutU", U, m, [(line[0], 0.52), (line[1], 0.50)], box, ((-1.12, 2.35, 0.22, 0.17),))
    av = lambda x, z: min(seg_d(x, z, *line[0][:2]) - 0.52, seg_d(x, z, *line[1][:2]) - 0.5, seg_d(x, z, *line[1][1:]) - 0.5, math.hypot((x + 1.12) / 0.3, (z - 2.35) / 0.25) - 1, math.hypot((x - 1.2) / 0.5, (z - 1.6) / 0.7) - 1)  # noqa: E731
    sprinkle("pebU", U, m, box, av, 170, 15)
    r["worms"].append(worm(m, U + V((-1.12, 0.14, 2.35 - 0.13)), (-0.08, 0, 0)))
    for i in range(3):  # shells of the old sea
        p = ((1.05, 1.9), (1.45, 1.2), (1.4, 2.6))[i]
        K.tube("ammon", [U + V((p[0] + 0.02 * math.exp(0.19 * k) * math.cos(k * 0.6), -0.02, p[1] + 0.02 * math.exp(0.19 * k) * math.sin(k * 0.6))) for k in range(17)], 0.042, m["bone"], radii=[0.10 * math.exp(0.15 * k) for k in range(17)])
    # the tiled floor above, seen from below and in section; one tile opens
    tile = [K.mat("tileA", "#e8dcc4", 0.25, coat=0.4), K.mat("tileB", "#9a3f36", 0.25, coat=0.4)]
    for i in range(-5, 6):
        for j in range(0, 4):
            if i == 0 and j == 1:
                continue
            K.box("tl", (0.415, 0.415, 0.05), U + V((i * 0.42, -0.21 + j * 0.42, UZ - 0.03)), tile[(i + j) % 2], 0.006)
    K.box("tlc", (6, 0.05, 1.6), U + V((0, -0.44, UZ + 0.77)), m["wood"], 0.01)
    r["lidU"] = K.empty("lidU", U + V((-0.21, 0.21, UZ - 0.03)))
    K.box("lidt", (0.41, 0.41, 0.05), (0.21, 0, 0), tile[1], 0.006, r["lidU"])
    r["upglow"] = K.glow("upglow", "#ffe2a8", 6.0)
    K.box("upg", (1.2, 2.0, 0.02), U + V((0, 0.62, UZ + 0.22)), r["upglow"], 0.0)
    r["beamU"] = BL.beam("beamU", U + V((0, 0.21, UZ)), U + V((-0.05, 0.10, 0.4)), 0.17, 0.50, "#ffe0a0", 1.5)
    r["crumbsU"] = [BL.rocks("crumbU", [((0, 0, 0), q, 0.8)], m["strata"], i) for i, q in enumerate([random.Random(i).uniform(0.010, 0.032) for i in range(40)])]


# ---------------------------------------------------------------- the office


def office(m, r):
    tile = [K.mat("tileA", "#e8dcc4", 0.25, coat=0.4), K.mat("tileB", "#9a3f36", 0.25, coat=0.4)]
    skip = {(0, 0), (1, 0), (0, 1), (1, 1)}
    vs = [[], []]
    fs = [[], []]
    for i in range(-6, 8):
        for j in range(-8, 9):
            if (i, j) in skip:
                continue
            k = (i + j) % 2
            BL.block(vs[k], fs[k], G + V((i * 0.42 - 0.21, j * 0.42 - 0.21, -0.03)), (0.207, 0.207, 0.03), 0.008, 0.001, i * 3 + j)
    for k in (0, 1):
        BL.mesh("otile", vs[k], fs[k], tile[k])
    for x0, x1, y0, y1 in ((-3, -0.42, -4, 6), (0.42, 3, -4, 6), (-0.42, 0.42, -4, -0.42), (-0.42, 0.42, 0.42, 6)):
        K.box("ounder", (x1 - x0, y1 - y0, 0.04), G + V(((x0 + x1) / 2, (y0 + y1) / 2, -0.08)), m["joint"], 0.0)
    K.sheet("obore", lambda u, v: tuple(G + V((0.52 * math.copysign(abs(math.cos(6.283 * u)) ** 0.6, math.cos(6.283 * u)) * (1 + 0.05 * math.sin(20 * u)), 0.50 * math.copysign(abs(math.sin(6.283 * u)) ** 0.6, math.sin(6.283 * u)) * (1 + 0.05 * math.sin(25 * u)), -0.05 - 1.8 * v))), 40, 10, m["earth"], sub=0)
    r["tiles"] = [K.box("otl", (0.41, 0.41, 0.05), FAR, tile[(i + j) % 2], 0.008) for i, j in skip]
    wallm = K.scan("officew", "painted_plaster_wall", 2.0, tint="#9fc4b0", fallback="#8fb8a0", rough=0.8)
    K.box("owall", (6, 0.1, 3.2), G + V((0, 2.85, 1.6)), wallm, 0.0)
    K.box("owallL", (0.1, 7, 3.2), G + V((-2.3, 0, 1.6)), wallm, 0.0)
    K.box("owallR", (0.1, 7, 3.2), G + V((2.5, 0, 1.6)), wallm, 0.0)
    wd = K.scan("deskm", "oak_veneer_01", 1.2, tint="#c98a5a", fallback="#8a5a34", rough=0.45, coat=0.2)
    K.box("wains", (6, 0.05, 0.9), G + V((0, 2.78, 0.45)), wd, 0.01)
    K.box("wainst", (6, 0.09, 0.06), G + V((0, 2.76, 0.92)), wd, 0.015)
    for i in range(14):
        K.box("wpan", (0.34, 0.02, 0.62), G + V((-2.8 + 0.43 * i, 2.75, 0.46)), wd, 0.02)
    cl = K.mat("oceil", "#e6dcc6", 0.9)
    K.box("oceilb", (6, 8, 0.1), G + V((0, 0.5, 2.95)), cl, 0.0)
    for y in (0.4, 1.7):
        K.box("obeam", (5, 0.18, 0.18), G + V((0, y, 2.84)), wd, 0.02)
    K.tube("ocord", [G + V((-0.95, 1.6, 2.85)), G + V((-0.95, 1.6, 2.45))], 0.008, m["black"], kind="POLY")
    K.lathe("oshade", [(0.03, 0.14), (0.05, 0.13), (0.20, 0.0), (0.192, 0.0), (0.03, 0.12)], G + V((-0.95, 1.6, 2.32)), K.mat("lsh", "#1f7a55", 0.3, coat=0.6, emit=0.25))
    K.ball("obulb", 0.05, G + V((-0.95, 1.6, 2.35)), K.glow("deskb", "#ffd9a0", 22), seg=16)
    K.point("obulbL", G + V((-0.95, 1.6, 2.25)), 40, "#ffcf98", 0.06)
    # the wall of trophies: a hundred spoons that did not make it
    bd = K.box("board", (2.5, 0.05, 1.42), G + V((0.1, 2.76, 1.86)), wd, 0.02)
    _ = bd
    K.box("felt", (2.36, 0.02, 1.28), G + V((0.1, 2.73, 1.86)), K.mat("felt", "#7a2430", 0.95, sheen=0.8, bump=(80, 0.3)), 0.0)
    rng = random.Random(9)
    src = [spoon("sp_src", m, 0.20, 0.030), fork(m)]
    for i in range(12):
        for j in range(4):
            x, z = -1.0 + 0.2 * i, 1.34 + 0.315 * j
            s = src[1] if rng.random() < 0.22 else src[0]
            e = K.empty("tro", G + V((x, 2.705, z)))
            e.rotation_euler = (0, rng.uniform(-0.10, 0.10), math.pi)
            for c in s.children:
                o = bpy.data.objects.new("tr", c.data)
                for md in c.modifiers:
                    n = o.modifiers.new(md.name, md.type)
                    if md.type == "SOLIDIFY":
                        n.thickness, n.offset = md.thickness, md.offset
                    elif md.type == "SUBSURF":
                        n.levels = n.render_levels = 1
                K.link(o, e)
    # the desk, his coffee, a doughnut, a lamp
    dk = K.empty("desk", G + V((0.95, 1.55, 0)))
    K.box("dtop", (1.35, 0.66, 0.055), (0, 0, 0.76), wd, 0.012, dk)
    K.box("dfront", (1.25, 0.04, 0.60), (0, -0.26, 0.45), wd, 0.01, dk)
    for x in (-0.60, 0.60):
        K.box("dside", (0.05, 0.60, 0.74), (x, 0, 0.37), wd, 0.01, dk)
    K.lathe("mug", [(0, 0), (0.045, 0), (0.05, 0.01), (0.05, 0.10), (0.046, 0.104), (0.043, 0.10), (0.043, 0.012), (0, 0.012)], (0.10, -0.08, 0.79), K.mat("mugr", "#e8e2d4", 0.2, coat=0.8), dk)
    K.lathe("coffee", [(0, 0.085), (0.043, 0.085)], (0.10, -0.08, 0.79), K.mat("coffee", "#2a160c", 0.1, coat=1), dk)
    K.tube("mughan", [(0.148, -0.08, 0.875), (0.185, -0.08, 0.87), (0.185, -0.08, 0.82), (0.148, -0.08, 0.81)], 0.008, K.mat("mugr", "#e8e2d4", 0.2, coat=0.8), dk)
    K.lathe("dplate", [(0, 0.0), (0.08, 0.0), (0.11, 0.014), (0.108, 0.018), (0.075, 0.006), (0, 0.006)], (-0.20, -0.10, 0.79), K.mat("mugr", "#e8e2d4", 0.2, coat=0.8), dk)
    K.tube("dough", [(-0.20 + 0.045 * math.cos(a), -0.10 + 0.045 * math.sin(a), 0.822) for a in [i * math.pi / 6 for i in range(12)]], 0.026, K.mat("dough", "#d89a52", 0.6, sss=0.1), dk, cyclic=True)
    K.tube("icing", [(-0.20 + 0.045 * math.cos(a), -0.10 + 0.045 * math.sin(a), 0.829 + 0.003 * math.sin(a * 5)) for a in [i * math.pi / 6 for i in range(12)]], 0.0245, K.mat("icing", "#f27aa8", 0.25, coat=0.8, sss=0.2), dk, cyclic=True)
    lp = K.empty("dlamp", (-0.50, 0.08, 0.79), dk)
    K.lathe("lb", [(0, 0), (0.075, 0), (0.078, 0.012), (0.03, 0.025), (0.012, 0.04), (0.012, 0.28), (0, 0.28)], (0, 0, 0), m["gold"], lp)
    K.lathe("ls", [(0.045, 0.40), (0.05, 0.40), (0.125, 0.27), (0.12, 0.27), (0.04, 0.395)], (0, 0, 0), K.mat("lsh", "#1f7a55", 0.3, coat=0.6, emit=0.25), lp)
    K.ball("lbu", 0.03, (0, 0, 0.30), K.glow("deskb", "#ffd9a0", 22), lp, seg=16)
    K.point("deskL", (0, 0, 0.25), 26, "#ffc98a", 0.05, lp)
    # a sunny window at the left with the sea far away: so near
    K.box("owf", (0.06, 1.1, 1.3), G + V((-2.24, 1.3, 1.75)), K.mat("mugr", "#e8e2d4", 0.2), 0.01)
    K.box("owg", (0.07, 0.96, 1.16), G + V((-2.23, 1.3, 1.75)), K.glow("owin", "#bfe4ff", 3.2), 0.0)


# ---------------------------------------------------------------- everything


def build():
    m, r = mats(), {}
    strata(m)
    cell(m, r)
    tunnel(m, r)
    shaft(m, r)
    office(m, r)
    r["spoon"] = spoon("spoon", m, 0.20, 0.030)
    r["spoonlow"], r["spoontop"] = spoon("spoonlow", m, 0.20, 0.030, half="low"), spoon("spoontop", m, 0.20, 0.030, half="top")
    r["ladle"], r["fork"] = ladle(m), fork(m)
    r["candle"], r["flame"], r["candleL"] = candle(m)
    r["torch"] = K.empty("torch", FAR)  # the guard's: along -y
    K.lathe("to_b", [(0, 0), (0.021, 0), (0.021, 0.13), (0.034, 0.17), (0.036, 0.20), (0.030, 0.20), (0, 0.185)], (0, 0, 0), m["black"], r["torch"], rot=(math.pi / 2, 0, 0))
    K.ball("to_g", (0.029, 0.006, 0.029), (0, -0.196, 0), K.glow("torchg", "#fff0c8", 40), r["torch"], seg=16)
    s = bpy.data.lights.new("torchS", "SPOT")
    s.spot_size, s.spot_blend, s.color, s.energy, s.shadow_soft_size = math.radians(46), 0.5, K.lin("#ffe6b8"), 0, 0.03
    r["torchL"] = K.link(bpy.data.objects.new("torchS", s), r["torch"])
    r["torchL"].location, r["torchL"].rotation_euler = (0, -0.21, 0), (-math.pi / 2, 0, 0)
    r["beamT"] = BL.beam("beamT", (0, -0.21, 0), (0, -3.2, 0), 0.03, 0.95, "#ffe6b8", 0.5)
    r["beamT"].parent = r["torch"]
    # light: the window, a soft fill, one lamp in the corridor, a friendly one for the faces
    cx, cz = (WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2
    r["sun"] = K.area("sun", (cx - 0.55, BACK + 1.25, cz + 1.0), (cx + 0.55, 1.6, 0.4), 0.55, 0, "#ffdca8", shape="SQUARE", spread=40)
    r["beamW"] = BL.beam("beamW", (cx, BACK + 0.05, cz), (cx + 1.25, 0.75, 0.0), 0.36, 0.62, "#ffe0b0", 0.5)
    r["fill"] = K.area("fill", (0.3, -0.75, 2.75), (0.1, 2.4, 0.9), 1.5, 0, "#ffe8d2")
    r["cool"] = K.area("cool", (-1.7, 0.0, 2.6), (0.5, 2.6, 0.9), 0.9, 0, "#8fb8ff")
    r["hall"] = K.area("hall", (1.2, FRONT - 1.7, 2.8), (-0.1, FRONT + 0.3, 1.1), 0.9, 0, "#ffcf98")
    r["char"] = K.point("charL", FAR, 0, "#ffe8d6", 0.18)
    r["tkey"] = K.area("tkey", T + V((-0.7, -2.6, 3.9)), T + V((0, 0.2, 1.6)), 1.7, 0, "#ffe2c0")
    r["ukey"] = K.area("ukey", U + V((-1.2, -2.8, 2.6)), U + V((0, 0.2, 1.7)), 1.8, 0, "#ffe2c0")
    r["uspot"] = K.area("uspot", U + V((0, 0.21, UZ + 0.5)), U + V((0, 0.12, 0)), 0.36, 0, "#ffdc9a", spread=70)
    r["okey"] = K.area("okey", G + V((-1.5, -1.6, 2.9)), G + V((0.2, 1.0, 0.8)), 1.5, 0, "#fff0dc")
    r["orim"] = K.area("orim", G + V((-2.1, 1.3, 1.9)), G + V((0.4, 0.4, 0.8)), 0.9, 0, "#bfe0ff")
    return m, r
