"""The set of "tanques en tu ciudad": an old town street at night with a bakery, a fountain-less pedestal, a cellar, a
bell tower and its roofs, and three big tanks of an army that does not exist. The street runs along +y from the origin."""

from __future__ import annotations

import math
import random

import bpy

from film3d.bunker import room as BR
from film3d.lib import kit as K
from film3d.lib import people as P

V = K.V
FAR = V((0, 0, -60))
SX = 4.0  # half the width of the street
PED = V((1.75, 5.2, 0))
BAKE = V((-SX, 7.5, 0))
CELL = V((2.55, 10.6, 0))
TOWER = V((0, 32, 0))
RIDGE = V((0, -16, 7.4))
BIG = 1.35  # the biggest tank

GREY = dict(top="#6a5f80", trousers="#4d4660", shoes="#2a2430", sole="#1c1820", hand=1.35, scarf=None, beard=False)
KID = {**P.KID, "name": "kid", "top": "#e9ae2a", "trousers": "#2f6f78", "hair": "#2a1a14", "skin": "#e8a878", "iris": "#4a2c12", "shoes": "#c8402c", "sole": "#f4eee0"}
GUARD = {**P.DAD, **GREY, "name": "guard", "hair": "#2a2020", "skin": "#e8a98a", "helmet": "#584f72", "stache": True, "belly": (0.24, 0.185)}
GUARD2 = {**GUARD, "name": "guard2", "hair": "#8a4a22", "skin": "#f0bc9c", "stache": False, "iris": "#3a6a9a", "belly": (0.19, 0.15)}
WHITE = {**GUARD, "name": "white", "top": "#e8e2d8", "trousers": "#d8d2c8", "hair": "#f4f0e8", "skin": "#efe4d8", "helmet": "#ece6dc"}
BAKER = {**P.DAD, "name": "baker", "hair": "#b5602a", "skin": "#eeb595", "iris": "#3a6a3a", "top": "#d86a7a", "trousers": "#5a4a6a", "belly": (0.225, 0.175), "hand": 1.25}
NEIGH = {**P.DAD, "name": "neigh", "glasses": True}


class Kid(P.Person):
    def _hair_kid(self, R):
        """Short hair under a flat cap."""
        parts = [("ball", (0, 0.1 * R, 0.24 * R), (1.0 * R, 0.98 * R, 0.86 * R))]
        for i in range(8):
            x = -0.70 + i * 0.2
            p = V((x * 0.95 * R, -0.60 * R - 0.22 * R * math.cos(x * 1.5), 0.78 * R - 0.2 * abs(x) * R))
            parts += [("caps", p, p + V((0.10 * R, -0.07 * R, (-0.22 - 0.07 * (i % 3)) * R)), 0.12 * R, 0.02 * R)]
        for k in (-1, 1):
            parts += [("caps", (k * 0.93 * R, 0.0, 0.35 * R), (k * 0.98 * R, -0.1 * R, 0.0), 0.12 * R, 0.03 * R)]
        for i in range(7):  # tufts behind the ears
            a = math.radians(-70 + 23 * i)
            p = V((0.95 * R * math.sin(a), 0.1 * R + 0.88 * R * math.cos(a), 0.0))
            parts += [("caps", p, p * 1.12 + V((0, 0, -0.22 * R)), 0.16 * R, 0.03 * R)]
        self._hairmesh(parts, R, lambda v: v.y < -0.42 * R and v.z < 0.42 * R or v.z < -0.12 * R - 0.35 * max(0, v.y))
        m = P.cloth_mat("capm", "#7a4a34", "knit")
        cap = K.clay("cap", [("ball", (0, 0.10 * R, 0.86 * R), (1.17 * R, 1.16 * R, 0.36 * R)), ("ball", (0, 0.04 * R, 0.74 * R), (1.05 * R, 1.06 * R, 0.24 * R)),
                             ("ball", (0, -0.98 * R, 0.70 * R), (0.62 * R, 0.42 * R, 0.07 * R), (0.32, 0, 0))], m, voxel=0.03 * R, smooth_it=4, parent=self.hroot)  # fmt: skip
        cap.rotation_euler = (-0.05, 0.05, 0)
        K.ball("capb", (0.09 * R, 0.09 * R, 0.05 * R), (0, 0.10 * R, 1.23 * R), m, cap)


class Baker(P.Person):
    def _hair_dad(self, R):
        n = self.c["name"]
        parts = [("ball", (0, 0.12 * R, 0.22 * R), (1.03 * R, 1.0 * R, 0.9 * R)), ("ball", (0, 1.12 * R, 0.15 * R), (0.42 * R, 0.36 * R, 0.4 * R))]
        for i in range(7):
            x = -0.62 + 0.2 * i
            parts += [("caps", (x * R, -0.68 * R, 0.80 * R), ((x * 1.25) * R, -0.86 * R + 0.3 * x * x * R, 0.52 * R), 0.15 * R, 0.06 * R)]
        for k in (-1, 1):
            parts += [("caps", (k * 0.96 * R, -0.05 * R, 0.4 * R), (k * 1.0 * R, -0.12 * R, -0.45 * R), 0.15 * R, 0.05 * R)]
        self._hairmesh(parts, R, lambda v: v.y < -0.45 * R and v.z < 0.45 * R or v.z < -0.5 * R)
        w = P.cloth_mat("chefhat", "#fbf5ea", "knit")
        lob = [("caps", (0, 0.05 * R, 0.85 * R), (0, 0.06 * R, 1.25 * R), 0.86 * R, 0.80 * R)]
        lob += [("ball", (0.55 * R * math.cos(a), 0.06 * R + 0.55 * R * math.sin(a), 1.75 * R), (0.55 * R, 0.55 * R, 0.42 * R)) for a in [i * math.pi / 3 for i in range(6)]]
        K.clay("hat", lob, w, voxel=0.035 * R, smooth_it=3, parent=self.hroot)

    def dress(self):
        bx, by = self.c["belly"]
        z0, z1 = self.c["hip"] - 0.30, self.c["neck"] - 0.13

        def f(u, v):
            a = math.radians(-90 + (u - 0.5) * 128 * (1.0 if v < 0.55 else 0.62))
            return (1.16 * bx * math.cos(a), 1.16 * by * math.sin(a), z0 + (z1 - z0) * v)

        ap = K.sheet("apron", f, 24, 20, P.cloth_mat("apronm", "#fbf5ea", "knit"), thick=0.010)
        self._apply(ap)
        self._bind(ap, ["hips", "chest"])


def tank(m, name, colour):
    """A plump cartoon tank looking along -y. Returns its moving parts; the links of its tracks are moved by before()."""
    b = K.mat("tank" + colour[1:], colour, 0.42, coat=0.35, bump=(7, 0.35))
    d = K.mat("tankd" + colour[1:], "#3a3548", 0.5, coat=0.2, bump=(30, 0.2))
    root = K.empty(name, FAR)
    body = K.empty(name + "_b", (0, 0, 0), root)
    K.box("low", (1.65, 3.9, 0.72), (0, 0, 0.80), d, 0.10, body)
    K.box("up", (2.62, 3.75, 0.46), (0, 0.08, 1.22), b, 0.14, body, seg=5)
    K.box("glacis", (1.72, 1.05, 0.40), (0, -1.86, 0.98), b, 0.12, body, rot=(0.55, 0, 0), seg=5)
    for k in (-1, 1):
        K.box("fender", (0.60, 4.35, 0.10), (k * 1.10, 0, 1.06), b, 0.045, body)
        K.tube("exh", [(k * 0.85, 1.75, 1.3), (k * 0.85, 2.05, 1.35), (k * 0.85, 2.15, 1.75)], 0.08, m["rust"], body)
        K.box("tool", (0.10, 1.1, 0.08), (k * 1.22, 0.65, 1.50), m["wood"], 0.03, body)
        for i in range(7):
            K.ball("rv", (0.035, 0.035, 0.02), (k * 1.18, -1.55 + 0.52 * i, 1.455), m["steel"], body, seg=10)
    lamps = []
    for k in (-1, 1):  # headlights that frown
        K.lathe("lampc", [(0.0, -0.10), (0.15, -0.09), (0.19, 0.0), (0.205, 0.05), (0.175, 0.055), (0.16, 0.02)], (k * 0.78, -2.06, 1.32), d, body, rot=(math.pi / 2, 0, 0))
        K.ball("lampg", (0.165, 0.05, 0.165), (k * 0.78, -2.09, 1.32), m["head"], body, seg=24)
        K.box("lampb", (0.46, 0.20, 0.09), (k * 0.78, -2.12, 1.49), b, 0.03, body, rot=(0.1, k * -0.38, 0))
        lamps.append((k * 0.78, -2.16, 1.32))
    for i in range(6):  # a grille like clenched teeth
        K.box("tooth", (0.13, 0.06, 0.20), (-0.375 + 0.15 * i, -2.33, 0.83), m["steel"], 0.02, body, rot=(0.55, 0, 0))
    tur = K.empty(name + "_t", (0, 0.10, 1.44), body)
    K.lathe("ring", [(0, 0), (0.98, 0), (0.98, 0.07), (0, 0.07)], (0, 0, 0), d, tur, seg=48)
    t = K.lathe("dome", [(0.98, 0.06), (1.05, 0.16), (1.02, 0.42), (0.86, 0.64), (0.55, 0.75), (0.0, 0.77)], (0, 0, 0), b, tur, seg=56)
    t.scale = (0.98, 1.10, 1.0)
    for i in range(12):
        a = i * math.pi / 6 + 0.2
        K.ball("rv2", 0.032, (1.02 * math.cos(a), 1.14 * math.sin(a), 0.26), m["steel"], tur, seg=10)
    for k in (-1, 1):  # the emblem of nowhere: an orange zigzag
        K.tube("zig", [(k * 1.045, -0.36 + 0.18 * i, 0.30 + 0.13 * (i % 2)) for i in range(5)], 0.030, m["orange"], tur, kind="POLY")
    K.lathe("hatch", [(0.42, 0), (0.44, 0.02), (0.44, 0.10), (0.36, 0.11), (0.36, 0.03)], (0.12, 0.25, 0.74), d, tur, seg=32)
    lid = K.empty(name + "_lid", (0.12, 0.66, 0.84), tur)
    K.lathe("lidm", [(0, 0.05), (0.38, 0.04), (0.43, 0.0), (0.43, -0.04), (0, -0.03)], (0, -0.42, 0), b, lid, seg=32)
    K.tube("ant", [(-0.6, 0.6, 0.55), (-0.62, 0.62, 1.7)], 0.012, m["steel"], tur, kind="POLY")
    K.box("flag", (0.02, 0.34, 0.20), (-0.62, 0.80, 1.58), m["orange"], 0.004, tur)
    gun = K.empty(name + "_g", (0, -0.98, 0.36), tur)
    K.ball("mantle", (0.36, 0.30, 0.30), (0, 0, 0), d, gun)
    K.lathe("cannon", [(0.0, 0.0), (0.20, 0.0), (0.20, 0.5), (0.16, 0.6), (0.155, 1.95), (0.23, 2.0), (0.24, 2.38), (0.20, 2.42), (0.15, 2.40), (0.145, 1.7), (0, 1.7)], (0, 0, 0), b, gun, seg=36, rot=(math.pi / 2, 0, 0))
    bul = K.ball("bulge", (0.01, 0.01, 0.01), (0, -1.0, 0), b, gun)
    wheels, links = [], []
    lm = bpy.data.meshes.get("linkm")
    if not lm:
        src = K.box("linksrc", (0.50, 0.245, 0.075), FAR, m["track"], 0.022)
        lm = src.data
        lm.name = "linkm"
    for k in (-1, 1):
        for i in range(6):
            y, r = -1.70 + 0.68 * i, 0.335
            w = K.lathe("whl", [(0, -0.13), (0.30, -0.13), (0.335, -0.10), (0.335, 0.10), (0.28, 0.13), (0.22, 0.06), (0.10, 0.06), (0.08, 0.14), (0, 0.14)], (k * 1.10, y, 0.42), d, body, seg=28, rot=(0, k * math.pi / 2, 0))
            for q in range(5):
                a = q * 1.2566
                K.ball("nut", 0.03, (0.17 * math.cos(a), 0.17 * math.sin(a), 0.07), m["steel"], w, seg=8)
            w.rotation_mode = "ZYX"
            wheels.append((w, k, r))
        for i in range(34):
            o = K.link(bpy.data.objects.new("link", lm), body)
            links.append((o, k, i))
    return dict(root=root, body=body, tur=tur, gun=gun, lid=lid, bulge=bul, wheels=wheels, links=links)


TRACK_L, TRACK_R, TRACK_S = 3.5, 0.42, 34
TRACK_P = 2 * TRACK_L + 2 * math.pi * TRACK_R


def track_at(s):
    """Point (y, z) and tilt of a track of tank length at distance s along it (bottom, back, top, front)."""
    s %= TRACK_P
    h, r = TRACK_L / 2, TRACK_R
    if s < TRACK_L:
        return -h + s, 0.04, 0.0
    s -= TRACK_L
    if s < math.pi * r:
        a = s / r
        return h + r * math.sin(a), 0.04 + r - r * math.cos(a), a
    s -= math.pi * r
    if s < TRACK_L:
        return h - s, 0.04 + 2 * r, math.pi
    a = (s - TRACK_L) / r
    return -h - r * math.sin(a), 0.04 + r + r * math.cos(a), math.pi + a


def plane(m, name):
    """A plump twin-engine plane, nose along -y. Returns root and propellers."""
    b = K.mat("planem", "#5f5a78", 0.42, coat=0.35, bump=(7, 0.3))
    d = K.mat("planed", "#37334a", 0.5, coat=0.2)
    r = K.empty(name, FAR)
    K.clay("fus", [("caps", (0, -1.3, 0), (0, 0.4, 0.03), 0.42, 0.40), ("caps", (0, 0.4, 0.03), (0, 2.1, 0.20), 0.40, 0.14), ("ball", (0, -1.62, -0.02), (0.36, 0.40, 0.36))], b, voxel=0.035, smooth_it=4, parent=r)
    K.ball("cock", (0.27, 0.42, 0.24), (0, -1.10, 0.33), K.mat("glassp", "#ffd890", 0.1, coat=1.0, emit=0.6), r)
    K.clay("wing", [("caps", (-2.5, -0.15, 0.10), (0, -0.35, -0.02), 0.09, 0.15), ("caps", (2.5, -0.15, 0.10), (0, -0.35, -0.02), 0.09, 0.15), ("caps", (-2.4, 0.25, 0.10), (0, 0.35, -0.02), 0.07, 0.11), ("caps", (2.4, 0.25, 0.10), (0, 0.35, -0.02), 0.07, 0.11), ("caps", (-2.45, 0.05, 0.10), (0, 0.0, -0.02), 0.09, 0.14), ("caps", (2.45, 0.05, 0.10), (0, 0.0, -0.02), 0.09, 0.14)], b, voxel=0.035, smooth_it=5, parent=r)  # fmt: skip
    K.box("tailw", (1.7, 0.5, 0.07), (0, 1.95, 0.24), b, 0.03, r)
    K.box("tailf", (0.07, 0.62, 0.75), (0, 2.0, 0.60), b, 0.03, r, rot=(0.25, 0, 0))
    pr = []
    disc = K.mat("disc", "#c8c4d8", 0.4, alpha=0.16)
    for k in (-1, 1):
        K.lathe("nac", [(0, -0.75), (0.13, -0.72), (0.25, -0.5), (0.27, 0.0), (0.14, 0.8), (0, 0.85)], (k * 1.15, -0.45, 0.02), d, r, rot=(math.pi / 2, 0, 0)).scale = (1, 1, -1)
        q = K.empty("prop", (k * 1.15, -1.24, 0.02), r)
        K.ball("spin", (0.09, 0.14, 0.09), (0, 0, 0), m["orange"], q)
        for a in range(3):
            K.box("blade", (0.09, 0.025, 0.62), (0.31 * math.sin(a * 2.094), 0, 0.31 * math.cos(a * 2.094)), d, 0.01, q, rot=(0, a * 2.094, 0))
        K.lathe("dsc", [(0.0, 0), (0.62, 0)], (0, -0.01, 0), disc, q, rot=(math.pi / 2, 0, 0))
        pr.append(q)
        K.tube("zigp", [(k * (1.65 + 0.14 * i), -0.10 + 0.22 * (i % 2), 0.215) for i in range(5)], 0.035, m["orange"], r, kind="POLY")
        K.ball("nav", 0.06, (k * 2.55, 0.05, 0.10), K.glow("navr" if k < 0 else "navg", "#ff3a2a" if k < 0 else "#3aff7a", 12), r, seg=12)
    return r, pr


def para(m, name, hat, suit):
    """A parachute with a small soldier hanging from it; his feet are at the origin."""
    r = K.empty(name, FAR)
    c1, c2 = P.cloth_mat("chuteA", "#e8dcc4", "knit"), P.cloth_mat("chuteB", "#f08a24", "knit")
    n = 10
    for i in range(n):
        a0 = 2 * math.pi * i / n

        def f(u, v, a0=a0):
            a = a0 + 2 * math.pi / n * u
            e = v * 1.45
            q = 1.25 * math.cos(e) * (1 + 0.05 * math.sin(math.pi * u))
            return (q * math.cos(a), q * math.sin(a), 2.55 + 0.85 * math.sin(e) + 0.05 * math.sin(math.pi * u))

        K.sheet("gore", f, 6, 10, c2 if i % 2 else c1, r, thick=0.012)
        K.tube("cord", [(1.25 * math.cos(a0), 1.25 * math.sin(a0), 2.55), (0.10 * math.cos(a0), 0.06 * math.sin(a0), 1.12)], 0.008, m["trim"], r, kind="POLY")
    K.clay("pbody", [("ball", (0, 0, 0.82), (0.20, 0.16, 0.26)), ("caps", (-0.09, 0, 0.62), (-0.12, -0.10, 0.10), 0.08, 0.07), ("caps", (0.09, 0, 0.62), (0.13, 0.04, 0.12), 0.08, 0.07), ("caps", (-0.17, 0, 0.98), (-0.15, -0.02, 1.36), 0.06, 0.05), ("caps", (0.17, 0, 0.98), (0.15, -0.02, 1.36), 0.06, 0.05)], suit, voxel=0.018, smooth_it=4, parent=r)  # fmt: skip
    sk = P.skin_mat("pskin", "#e8a98a", 0.17)
    K.ball("phead", (0.17, 0.165, 0.17), (0, 0, 1.22), sk, r)
    K.ball("pnose", 0.04, (0, -0.17, 1.20), sk, r, seg=16)
    for k in (-1, 1):
        K.ball("peye", 0.045, (k * 0.062, -0.135, 1.26), K.mat("peyew", "#ffffff", 0.2), r, seg=16)
        K.ball("ppup", 0.022, (k * 0.062, -0.172, 1.25), m["black"], r, seg=12)
        K.ball("pboot", (0.08, 0.13, 0.07), (k * 0.125, -0.10 if k < 0 else 0.0, 0.06), m["black"], r)
    K.lathe("phelm", [(0.25, 0), (0.245, 0.02), (0.20, 0.04), (0.17, 0.12), (0.10, 0.18), (0, 0.20)], (0, 0, 1.30), hat, r)
    return r


def neighbour(m, name, skin, hair, top, trousers, tall=1.0, bun=False):
    """A simple townsperson with both arms up, for the crowd at the end. Feet at the origin."""
    r = K.empty(name, FAR)
    K.clay("nb", [("ball", (0, 0, 0.98), (0.21, 0.17, 0.30)), ("caps", (-0.19, 0, 1.18), (-0.33, -0.05, 1.50), 0.065, 0.055), ("caps", (0.19, 0, 1.18), (0.33, -0.05, 1.50), 0.065, 0.055)], P.cloth_mat(name + "t", top, "knit"), voxel=0.018, smooth_it=4, parent=r)
    K.clay("nl", [("caps", (-0.09, 0, 0.78), (-0.11, 0, 0.12), 0.095, 0.07), ("caps", (0.09, 0, 0.78), (0.11, 0, 0.12), 0.095, 0.07)], P.cloth_mat(name + "l", trousers, "knit"), voxel=0.018, smooth_it=4, parent=r)
    sk = P.skin_mat(name + "s", skin, 0.2)
    K.ball("nh", (0.20, 0.19, 0.205), (0, 0, 1.50), sk, r)
    K.ball("nn", 0.045, (0, -0.20, 1.48), sk, r, seg=16)
    hm = P.hair_mat(name + "h", hair)
    K.clay("nhair", [("ball", (0, 0.05, 1.56), (0.205, 0.185, 0.18)), ("ball", (0, 0.10 if bun else 0.06, 1.80 if bun else 1.60), (0.09, 0.09, 0.08))], hm, voxel=0.014, smooth_it=3, parent=r)
    K.ball("nmouth", (0.062, 0.02, 0.05), (0, -0.182, 1.395), m["black"], r, seg=16)
    for k in (-1, 1):
        K.ball("nhand", 0.062, (k * 0.34, -0.06, 1.57), sk, r, seg=20)
        K.ball("nshoe", (0.075, 0.13, 0.06), (k * 0.11, -0.04, 0.06), m["black"], r)
        K.ball("neye", 0.048, (k * 0.07, -0.158, 1.545), K.mat("peyew", "#ffffff", 0.2), r, seg=16)
        K.ball("npup", 0.023, (k * 0.07, -0.198, 1.542), m["black"], r, seg=12)
    r.scale = (tall,) * 3
    return r


def warkit(m, r):
    """Planes, parachutes, bombs that go off, wire, sandbags and tank traps."""
    r["planes"] = [plane(m, f"plane{i}") for i in range(3)]
    suit, hat = P.cloth_mat("psuit", GREY["top"], "knit"), K.mat("phat", GUARD["helmet"], 0.4, coat=0.3)
    r["paras"] = [para(m, f"para{i}", hat, suit) for i in range(4)]
    look = (("#f0bc9c", "#d8b050", "#4a7ac0", "#3a3a50", 1.0, True), ("#8a5a3c", "#1c1412", "#e0a030", "#5a3a2a", 1.06, False), ("#e8a98a", "#e8e4dc", "#7a4a9a", "#4a4a4a", 0.96, True), ("#f0c4a4", "#a04a20", "#3a9a6a", "#2a3a6a", 0.72, False), ("#c88a60", "#2a1a14", "#d85a4a", "#3a4a3a", 1.03, True), ("#eeb18d", "#4a2a18", "#f0e0c0", "#6a4a2a", 0.70, True), ("#a06a44", "#141010", "#4ab0b8", "#4a3a5a", 1.08, False))  # fmt: skip
    r["crowd"] = [neighbour(m, f"nb{i}", *q) for i, q in enumerate(look)]
    puffm = [K.mat("puffc" + c[1:], c, 0.95, sss=0.1, bump=(12, 0.5)) for c in ("#a89a94", "#7a6e70")]
    r["boom"] = []
    for b in range(3):
        rg = random.Random(47 + b)
        blobs = []
        for i in range(9):
            a, e = rg.uniform(0, 6.28), rg.uniform(0.05, 1.5)
            o = K.ball("puff", 1.0, FAR, puffm[i % 2], seg=20)
            blobs.append((o, V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * rg.uniform(1.0, 1.35), rg.uniform(0.10, 0.22)))
        lobes = [("ball", (0, 0, 0.45), (0.62, 0.62, 0.6))]
        for n_, d_, lo, hi in ((40, 0.66, 0.14, 0.28), (110, 0.86, 0.06, 0.15)):
            for _ in range(n_):
                a, e = rg.uniform(0, 6.28), rg.uniform(-0.1, 1.5)
                lobes.append(("ball", V((math.cos(a) * math.cos(e) * d_, math.sin(a) * math.cos(e) * d_, 0.4 + 1.05 * d_ * math.sin(e))), rg.uniform(lo, hi)))
        cl = K.clay(f"cloudb{b}", lobes, puffm[0], voxel=0.028, smooth_it=2)
        cl.location = FAR
        blobs.append((cl, V((0, 0, 0)), 1.0))
        clods = [(K.box("clod", (q, q * 0.9, q * 0.7), FAR, m["pave"], q * 0.25, seg=1), V((rg.uniform(-2.4, 2.4), rg.uniform(-2.6, 0.8), rg.uniform(3.2, 6.0)))) for q in [rg.uniform(0.06, 0.20) for _ in range(18)]]
        r["boom"].append(dict(puffs=blobs, clods=clods, core=K.ball("core", 1.0, FAR, K.glow("corem", "#ffb03a", 14.0), seg=20), light=K.point(f"boomL{b}", FAR, 0, "#ff9a48", 0.4)))
    # the wire he crawls under: posts and coils, brought in for that scene only
    w = K.empty("wireset", FAR)
    for j, y in enumerate((-0.6, 0.55, 1.7, 2.85, 4.0)):
        for k in (-1, 1):
            K.box("wpost", (0.09, 0.09, 1.05), (k * 1.55, y, 0.5), m["wood"], 0.012, w, rot=(0, k * 0.12, 0))
        for h in (0.86, 0.70):
            K.tube("wline", [(-1.6, y, h), (0, y + 0.03, h - 0.03), (1.6, y, h)], 0.008, m["steel"], w)
        K.tube("coil", [(-1.7 + 3.4 * i / 260, y + 0.17 * math.cos(i * 0.42 + j), 0.86 + 0.17 * math.sin(i * 0.42 + j)) for i in range(261)], 0.0085, m["steel"], w, kind="POLY")
        for i in range(17):  # barbs
            x = -1.5 + 3.0 * i / 16
            for q in (0.7, -0.7):
                K.box("barb", (0.055, 0.007, 0.007), (x, y, 0.835), m["steel"], 0.0, w, rot=(0, q, 0.5), seg=1)
    r["wire"] = w
    # sandbags and tank traps along the pavements
    rng = random.Random(5)
    bg = [("ball", (x * 0.13, y * 0.06, 0), (0.17, 0.13, 0.085)) for x in (-1, 0, 1) for y in (-1, 1)]
    bag = K.clay("sbag", bg, P.cloth_mat("sbagm", "#a8946c", "knit"), voxel=0.012, smooth_it=5)
    bag.location = FAR
    for x0, y0, n, yw in ((-3.3, 9.7, 4, 0.0), (3.3, 13.6, 4, -0.1), (-3.2, 16.6, 5, 0.0), (3.15, 17.8, 4, 0.1), (3.35, 1.6, 3, 0)):
        for z in range(n):
            for i in range(5 - (z % 2)):
                o = K.link(bpy.data.objects.new("sb", bag.data))
                o.location = (x0 + rng.uniform(-0.02, 0.02) + 0.03 * z * (1 if x0 > 0 else -1), y0 + (i + 0.5 * (z % 2)) * 0.50, 0.19 + 0.155 * z)
                o.rotation_euler = (rng.uniform(-0.06, 0.06), rng.uniform(-0.05, 0.05), math.pi / 2 + yw + rng.uniform(-0.08, 0.08))
    for x, y, a in ((-2.5, 15.3, 0.3), (-2.45, 19.5, 1.0), (2.35, 15.6, 0.7), (-2.6, 1.0, 0.5)):
        h = K.empty("hedge", (x, y, 0.50))
        h.rotation_euler = (0.615, 0.785, a)
        for rot in ((0, 0, 0), (math.pi / 2, 0, 0), (0, math.pi / 2, 0)):
            q = K.empty("beamh", (0, 0, 0), h)
            q.rotation_euler = rot
            K.box("web", (0.03, 0.13, 1.45), (0, 0, 0), m["rust"], 0.006, q, seg=1)
            for k in (-1, 1):
                K.box("flange", (0.13, 0.03, 1.45), (0, k * 0.065, 0), m["rust"], 0.006, q, seg=1)
    # the helmet he borrows
    r["khelm"] = BR.helmet("khelm", GUARD["helmet"], 0.265, None)
    r["khelm"].rotation_mode = "QUATERNION"


def mats():
    m = {}
    m["cob"] = K.scan("cob", "cobblestone_floor_04", 2.6, tint="#c8c4d0", fallback="#4a4a55", rough=0.5)
    m["pave"] = K.scan("pavem", "square_cobblestone", 1.5, tint="#d8d0c8", fallback="#6a6664", rough=0.6)
    m["stone"] = K.scan("stonem", "stone_brick_wall_001", 2.2, tint="#e8dcc8", fallback="#8a8070", rough=0.8)
    m["roof"] = K.scan("roofm", "clay_roof_tiles", 1.5, tint="#e8907a", fallback="#8a3f30")
    m["roof2"] = K.scan("roofm2", "clay_roof_tiles", 1.5, tint="#8a94b8", fallback="#4a5068")
    m["wood"] = K.scan("woodt", "rough_wood", 1.0, tint="#d8a878", fallback="#7a5434")
    m["oak"] = K.scan("oakt", "oak_veneer_01", 0.9, tint="#c98a55", fallback="#7a4a28", rough=0.45, coat=0.15)
    m["rust"] = K.scan("rustt", "rusty_metal_02", 0.8, tint="#c8a890", fallback="#6a4a38", rough=0.55)
    m["plas"] = [K.scan("pl" + c[1:], "painted_plaster_wall", 2.6, tint=c, fallback=c, rough=0.85) for c in ("#e8b878", "#d88a70", "#8fb0b8", "#e0cfa8", "#a8b888", "#c890a0")]
    m["trim"] = K.mat("trim", "#efe6d4", 0.6, bump=(30, 0.1))
    m["dark"] = K.mat("darkg", "#141a2c", 0.12, coat=1.0)
    m["shut"] = [K.mat("sh" + c[1:], c, 0.6, bump=(40, 0.15)) for c in ("#2f5f5a", "#7a3428", "#3a4f7a", "#5a6a34")]
    m["on"] = K.glow("won", "#ffb964", 5.0)
    m["late"] = K.glow("wlate", "#ffc070", 0.0)
    m["steel"] = K.mat("steelt", "#c0bcc4", 0.3, metal=1.0)
    m["black"] = K.mat("blackt", "#17151a", 0.35, coat=0.4)
    m["track"] = K.mat("trackm", "#2c2830", 0.55, metal=0.4, bump=(20, 0.3))
    m["head"] = K.glow("headm", "#ffe9b8", 12.0)
    m["orange"] = K.mat("orangez", "#f08a24", 0.5, coat=0.3)
    m["flour"] = K.mat("flour", "#fffaf0", 0.95, sss=0.1, bump=(40, 0.4))
    m["sack"] = P.cloth_mat("sackt", "#e6d6b4", "knit")
    m["crust"] = K.mat("crust", "#c8782a", 0.5, coat=0.15, bump=(14, 0.6))
    m["crumb"] = K.mat("crumb", "#f6e2b4", 0.9, bump=(50, 0.5))
    m["brass"] = K.mat("brasst", "#d6a04a", 0.25, metal=1.0)
    return m


def prism(name, w, d, h, loc, mat, parent):
    """A pitched roof with its ridge along x, eaves included."""
    a, b = w / 2, d / 2
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, 0, h), (a, 0, h)], [], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)])
    me.materials.append(mat)
    ob = K.link(bpy.data.objects.new(name, me), parent)
    ob.location = loc
    return ob


def house(m, rng, loc, w, d, h, yaw, style, ground=True, lit=0.22, door=True):
    """A house whose front looks along its local -y; yaw in degrees."""
    r = K.empty("house", loc)
    r.rotation_euler = (0, 0, math.radians(yaw))
    pl = m["plas"][style % len(m["plas"])]
    z0 = 0.0 if ground else 2.75
    K.box("wall", (w, d, h - z0), (0, 0, z0 + (h - z0) / 2), pl, 0.0, r)
    f = -d / 2
    K.box("corn", (w + 0.1, 0.22, 0.16), (0, f - 0.02, h - 0.05), m["trim"], 0.03, r)
    if ground:
        K.box("base", (w + 0.02, 0.10, 0.55), (0, f - 0.02, 0.27), m["stone"], 0.02, r)
    prism("roof", w + 0.35, d + 0.7, 1.5 + 0.25 * (style % 3), (0, 0, h), m["roof"] if style % 3 else m["roof2"], r)
    ch = rng.uniform(-w * 0.3, w * 0.3)
    K.box("chim", (0.45, 0.45, 1.5), (ch, -d * 0.18, h + 1.1), m["stone"], 0.03, r)
    K.box("chimt", (0.56, 0.56, 0.10), (ch, -d * 0.18, h + 1.86), m["trim"], 0.02, r)
    n = max(2, round(w / 1.45))
    sh = m["shut"][rng.randrange(4)]
    z = 1.55 if ground else 3.9
    first = ground
    while z < h - 0.9:
        for i in range(n):
            x = -w / 2 + (i + 0.5) * w / n
            if first and door and i == n // 2:
                K.box("door", (0.92, 0.10, 2.05), (x, f - 0.02, 1.02), sh, 0.02, r)
                K.box("doorf", (1.12, 0.08, 2.2), (x, f - 0.005, 1.1), m["trim"], 0.02, r)
                K.ball("knobd", 0.035, (x + 0.32, f - 0.10, 1.0), m["brass"], r, seg=12)
                continue
            u = rng.random()
            g = m["on"] if u < lit else m["late"] if u < 0.93 else m["dark"]
            K.box("pane", (0.66, 0.03, 1.02), (x, f - 0.012, z), m["dark"] if g is m["late"] else g, 0.0, r)
            if g is m["late"]:
                K.box("panel", (0.655, 0.004, 1.015), (x, f - 0.0295, z), g, 0.0, r)["late"] = True
            for q in ((0.76, 0.07, 0.07, 0, 0.53), (0.86, 0.13, 0.08, 0, -0.55), (0.07, 0.07, 1.1, 0.36, 0), (0.07, 0.07, 1.1, -0.36, 0), (0.04, 0.05, 1.02, 0, 0), (0.66, 0.05, 0.04, 0, 0.12)):
                K.box("frm", q[:3], (x + q[3], f - 0.03, z + q[4]), m["trim"], 0.01, r, seg=1)
            for k in (-1, 1):
                K.box("shut", (0.36, 0.045, 1.08), (x + k * 0.58, f - 0.045, z), sh, 0.012, r, rot=(0, 0, k * rng.uniform(0.0, 0.35)), seg=1)
        z += 1.95 if not first else 2.35
        first = False
    return r


def loafmesh(m):
    P_ = [("caps", (-0.20, 0, 0), (0.20, 0, 0), 0.050, 0.050), ("ball", (0, 0, 0.004), (0.26, 0.058, 0.052))]
    o = K.clay("loaf", P_, m["crust"], voxel=0.008, smooth_it=4)
    for i in range(5):
        K.tube("cut", [(-0.17 + 0.08 * i, -0.030, 0.047), (-0.13 + 0.08 * i, 0.030, 0.050)], 0.010, m["crumb"], o, radii=[0.4, 0.8])
    return o


def dove(m):
    r = K.empty("dove", FAR)
    g, w = K.mat("doveg", "#8f95a8", 0.7, sheen=0.4), K.mat("dovew", "#5a6078", 0.7, sheen=0.4)
    K.clay("doveb", [("ball", (0, 0, 0.075), (0.052, 0.082, 0.055), (0.35, 0, 0)), ("ball", (0, -0.062, 0.135), (0.034, 0.036, 0.036)), ("caps", (0, -0.05, 0.10), (0, -0.06, 0.13), 0.036, 0.030), ("caps", (0, 0.07, 0.05), (0, 0.155, 0.03), 0.028, 0.018)], g, voxel=0.005, smooth_it=4, parent=r)  # fmt: skip
    for k in (-1, 1):
        K.ball("wing", (0.016, 0.075, 0.038), (k * 0.050, 0.02, 0.08), w, r, rot=(0.35, 0, k * 0.1))
        K.ball("deye", 0.009, (k * 0.026, -0.082, 0.143), m["black"], r, seg=12)
        K.tube("dleg", [(k * 0.02, 0, 0.03), (k * 0.02, -0.005, 0.0)], 0.005, m["orange"], r)
    K.tube("beak", [(0, -0.092, 0.132), (0, -0.118, 0.124)], 0.009, m["orange"], r, radii=[1.1, 0.3])
    return r


def beam(name, r1, length, strength, fac):
    """A visible beam of light: an open cone along -z."""
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    nt = mt.node_tree
    nt.nodes.clear()
    tr, em, mx, out, lw, mu, tc, sp, mr = (nt.nodes.new(x) for x in ("ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeOutputMaterial", "ShaderNodeLayerWeight", "ShaderNodeMath", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange"))  # fmt: skip
    em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (*K.lin("#ffeec8"), 1), strength
    lw.inputs["Blend"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -length, 0.0
    mr.inputs["To Max"].default_value = fac
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])  # soft at the edges
    mu.operation = "MULTIPLY"
    nt.links.new(inv.outputs[0], mu.inputs[0])
    nt.links.new(mr.outputs["Result"], mu.inputs[1])
    nt.links.new(mu.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    n = 40
    vs = [(0.12 * math.cos(2 * math.pi * i / n), 0.12 * math.sin(2 * math.pi * i / n), 0) for i in range(n)] + [(r1 * math.cos(2 * math.pi * i / n), r1 * math.sin(2 * math.pi * i / n), -length) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    K.smooth(me)
    me.materials.append(mt)
    o = K.link(bpy.data.objects.new(name, me))
    o.rotation_mode, o.visible_shadow = "QUATERNION", False
    o.visible_diffuse = o.visible_glossy = False
    return o


def build():
    m, r = mats(), {}
    rng = random.Random(9)
    # moving things
    r["tanks"] = [tank(m, f"tank{i}", c) for i, c in enumerate(("#6d6688", "#5f6a80", "#75647c"))]
    sk = [("ball", (0, 0, 0.17), (0.17, 0.13, 0.19)), ("ball", (0, 0, 0.09), (0.18, 0.14, 0.10)), ("caps", (0, 0, 0.34), (0, 0, 0.40), 0.045, 0.085)]
    r["sack"] = K.clay("sack", sk, m["sack"], voxel=0.010, smooth_it=4)
    K.tube("tie", [(0.055 * math.cos(a), 0.055 * math.sin(a), 0.352) for a in [i * math.pi / 6 for i in range(12)]], 0.012, m["orange"], r["sack"], cyclic=True)
    K.tube("ear", [(-0.03, -0.128, 0.10), (-0.03, -0.140, 0.20), (0.05, -0.138, 0.13), (0.0, -0.142, 0.15)], 0.006, m["orange"], r["sack"])
    r["loaf"] = loafmesh(m)
    r["dove"] = dove(m)
    # the barrel, open below so that two feet can walk
    b = K.empty("barrel", FAR)
    prof = [(0.27, 0.0), (0.335, 0.20), (0.36, 0.45), (0.335, 0.70), (0.27, 0.90), (0.25, 0.90), (0.31, 0.70), (0.335, 0.45), (0.31, 0.20), (0.25, 0.0)]
    K.lathe("barr", prof, (0, 0, 0), m["oak"], b, seg=48)
    for z, q in ((0.10, 0.312), (0.30, 0.355), (0.60, 0.355), (0.80, 0.312)):
        K.tube("hoop", [(q * math.cos(a), q * math.sin(a), z) for a in [i * math.pi / 16 for i in range(32)]], 0.013, m["steel"], b, cyclic=True)
    lid = K.empty("blid", (0, 0, 0.90), b)
    K.lathe("blidm", [(0, 0.03), (0.27, 0.03), (0.285, 0.01), (0.27, -0.01), (0, -0.01)], (0, 0, 0), m["wood"], lid)
    K.box("slot", (0.24, 0.03, 0.075), (0, -0.345, 0.60), m["black"], 0.012, b)
    r["peep"] = [K.ball("peep", (0.028, 0.012, 0.032), (k * 0.055, -0.362, 0.60), K.glow("peepm", "#fff6e6", 1.6), b, seg=16) for k in (-1, 1)]
    for k, e in zip((-1, 1), r["peep"], strict=True):
        K.ball("peepp", (0.42, 0.5, 0.42), (0, -0.75, 0), m["black"], e, seg=12)
    r["barrel"], r["blid"] = b, lid
    pans = []
    for i in range(2):
        q = K.empty("pan", FAR)
        K.lathe("panm", [(0, 0), (0.13, 0), (0.16, 0.05), (0.15, 0.05), (0.12, 0.012), (0, 0.012)], (0, 0, 0), m["steel"], q)
        K.tube("panh", [(0.15, 0, 0.035), (0.36, 0, 0.05)], 0.014, m["black"], q)
        pans.append(q)
    r["pans"] = pans
    to = K.empty("torch", FAR)
    to.rotation_mode = "QUATERNION"
    K.lathe("torchm", [(0, -0.12), (0.024, -0.12), (0.024, 0.05), (0.042, 0.09), (0.042, 0.12), (0.03, 0.12), (0, 0.11)], (0, 0, 0), m["black"], to)
    K.ball("torchg", (0.036, 0.036, 0.008), (0, 0, 0.115), K.glow("torchgm", "#fff0c8", 25), to)
    sp = bpy.data.lights.new("torchs", "SPOT")
    sp.spot_size, sp.spot_blend, sp.shadow_soft_size, sp.color = math.radians(38), 0.5, 0.03, K.lin("#fff0cc")
    so = K.link(bpy.data.objects.new("torchs", sp), to)
    so.location, so.rotation_euler = (0, 0, 0.13), (math.pi, 0, 0)
    r["torch"], r["torchs"] = to, so
    # the ground
    K.box("street", (2 * SX, 52, 0.2), (0, 18, -0.10), m["cob"], 0.0)
    for k in (-1, 1):
        K.box("walk", (1.0, 52, 0.28), (k * (SX - 0.5 + 0.02), 18, -0.03), m["pave"], 0.03)
    # houses on both sides; the bakery is on the left
    y = 0.2
    i = 0
    for w, h in ((5.0, 7.4), (4.6, 6.4), (4.4, 8.2), (5.0, 6.8), (4.6, 7.8), (5.2, 6.6)):
        house(m, rng, V((-SX - 1.8, y + w / 2, 0)), w, 3.6, h, 90, i, ground=not (y < BAKE.y < y + w))
        if y < BAKE.y < y + w:
            r["bakeY"] = (y, y + w)
        y += w + 0.02
        i += 1
    y = -0.6
    for w, h in ((4.6, 6.8), (5.0, 8.0), (4.8, 6.6), (4.6, 7.6), (5.0, 7.0), (5.0, 8.0)):
        house(m, rng, V((SX + 1.8, y + w / 2, 0)), w, 3.6, h, -90, i + 2)
        y += w + 0.02
        i += 1
    for x, w, h in ((-7.4, 6.5, 8.0), (7.4, 6.5, 7.4)):  # the square at the end
        house(m, rng, V((x, 34, 0)), w, 4, h, 0, i)
        i += 1
    bakery(m, r)
    tower(m, r)
    # a pedestal without a statue
    K.box("ped1", (1.15, 1.15, 0.22), PED + V((0, 0, 0.11)), m["stone"], 0.03)
    K.box("ped2", (0.80, 0.80, 0.58), PED + V((0, 0, 0.48)), m["stone"], 0.03)
    K.box("ped3", (0.96, 0.96, 0.10), PED + V((0, 0, 0.80)), m["trim"], 0.03)
    K.box("plate", (0.46, 0.02, 0.20), PED + V((0, -0.41, 0.50)), m["brass"], 0.01)
    # the cellar
    K.box("cel", (1.15, 0.95, 0.34), CELL + V((0, 0, 0.15)), m["stone"], 0.03)
    K.box("celb", (0.86, 0.68, 0.012), CELL + V((0, 0, 0.325)), m["black"], 0.0)
    for k in (-1, 1):
        K.box("celd", (0.46, 0.76, 0.05), CELL + V((k * 0.66, 0, 0.53)), m["oak"], 0.012, rot=(0, k * -1.15, 0))
    # street lamps
    r["lamps"] = []
    for x, y in ((-2.85, 2.8), (2.85, 8.4), (-2.85, 14.0), (2.85, 19.5)):
        K.tube("post", [(x, y, 0), (x, y, 2.9)], 0.05, m["black"], kind="POLY")
        K.lathe("postb", [(0, 0), (0.14, 0), (0.13, 0.12), (0.07, 0.25), (0.05, 0.4)], (x, y, 0), m["black"])
        K.lathe("lant", [(0.05, 0), (0.15, 0.06), (0.19, 0.38), (0.23, 0.40), (0.06, 0.56), (0, 0.62)], (x, y, 2.88), m["black"], seg=6)
        K.ball("lglow", (0.155, 0.155, 0.15), (x, y, 3.12), K.glow("lampgm", "#ffc068", 14))
        r["lamps"].append(K.point("lampL", (x * 0.94, y - 0.02, 2.80), 85, "#ffb866", 0.12))
    # crates that the first tank sends flying
    r["crates"] = []
    for i, (x, y, z, q) in enumerate(((-0.9, 9.6, 0, 0.62), (-0.2, 9.5, 0, 0.62), (0.5, 9.7, 0, 0.62), (1.15, 9.6, 0, 0.55), (-0.55, 9.6, 0.62, 0.58), (0.15, 9.6, 0.62, 0.58), (0.8, 9.6, 0.62, 0.52))):
        c = K.empty("crate", (x, y, z + q / 2))
        K.box("crb", (q * 0.92,) * 3, (0, 0, 0), m["wood"], 0.01, c)
        for k in (-1, 1):
            for u in (-1, 1):
                K.box("crs", (q, 0.03, 0.09), (0, u * q * 0.47, k * q * 0.44), m["oak"], 0.008, c, seg=1)
                K.box("crs2", (0.03, q, 0.09), (u * q * 0.47, 0, k * q * 0.44), m["oak"], 0.008, c, seg=1)
            K.box("crd", (q * 1.2, 0.025, 0.08), (0, k * q * 0.475, 0), m["oak"], 0.006, c, rot=(0, 0.78, 0), seg=1)
        r["crates"].append((c, V((x, y, z + q / 2)), V((rng.uniform(-3.4, 3.4), rng.uniform(-5.5, -1.5), rng.uniform(2.2, 5.5)))))
    r["pebbles"] = [(K.box("peb", (q, q * 0.8, q * 0.6), FAR, m["stone"], q * 0.25, seg=1), rng.uniform(-1.3, 1.3), rng.uniform(0.2, 3.6), rng.uniform(0, 6.28)) for q in [rng.uniform(0.025, 0.07) for _ in range(46)]]
    roofs(m, r, rng)
    warkit(m, r)
    # flour: clouds and flakes
    r["clouds"] = []
    for b_ in range(5):
        rg = random.Random(70 + b_)
        lobes = [("ball", (0, 0, 0), (0.62, 0.62, 0.55))]
        for n_, d_, lo, hi in ((26, 0.62, 0.20, 0.32), (110, 0.84, 0.07, 0.17), (150, 0.96, 0.03, 0.09)):
            for _ in range(n_):
                a, e = rg.uniform(0, 6.28), rg.uniform(-1.3, 1.5)
                q = d_ * rg.uniform(0.9, 1.1)
                lobes.append(("ball", V((math.cos(a) * math.cos(e) * q, math.sin(a) * math.cos(e) * q, 0.88 * q * math.sin(e))), rg.uniform(lo, hi)))
        c = K.clay(f"fcloud{b_}", lobes, m["flour"], voxel=0.026, smooth_it=2)
        c.location = FAR
        r["clouds"].append(c)
    fm = K.ball("flk", 0.014, FAR, m["flour"], seg=8).data
    r["flakes"] = []
    for _ in range(420):
        o = K.link(bpy.data.objects.new("flake", fm))
        q = 0.014 * rng.uniform(0.6, 1.7)
        o.location, o.scale = FAR, (q, q, q)
        r["flakes"].append((o, rng.random(), rng.random(), rng.random(), rng.uniform(0.3, 0.75)))
    # sky, moon and the lights that move
    sk = BR.sky("skynight", [(0.0, "#1a2440"), (0.485, "#c0603c"), (0.52, "#7a4468"), (0.58, "#38427c"), (0.70, "#18265a"), (1.0, "#0a1130")], "#5a6496", 0.56)
    sk.location, sk.scale = (0, 8, -3), (62, 62, 62)
    r["moon"] = K.ball("moon", 4.2, (9.5, 54, 25), moonmat(), seg=48)
    r["moon"].visible_shadow = False
    s = bpy.data.lights.new("moonL", "SUN")
    s.angle, s.color, s.energy = math.radians(2), K.lin("#a8c0ff"), 1.5
    r["moonL"] = K.link(bpy.data.objects.new("moonL", s))
    r["moonL"].rotation_euler = V((-0.35, -0.80, -0.75)).to_track_quat("-Z", "Y").to_euler()
    r["beams"] = [beam(f"beam{i}", 1.7, 34, 1.6, 0.11) for i in range(3)]
    r["hbeams"] = [beam(f"hbeam{i}", 0.85, 6, 1.6, 0.07) for i in range(2)]
    r["hspots"] = []
    for _ in range(2):
        q = bpy.data.lights.new("hspot", "SPOT")
        q.spot_size, q.spot_blend, q.shadow_soft_size, q.color = math.radians(46), 0.6, 0.10, K.lin("#ffe6b4")
        o = K.link(bpy.data.objects.new("hspot", q))
        o.rotation_mode = "QUATERNION"
        r["hspots"].append(o)
    q = bpy.data.lights.new("search", "SPOT")
    q.spot_size, q.spot_blend, q.shadow_soft_size, q.color = math.radians(7), 0.35, 0.15, K.lin("#fff2d0")
    r["search"] = K.link(bpy.data.objects.new("search", q))
    r["search"].rotation_mode = "QUATERNION"
    r["fill"] = K.area("fill", FAR, FAR + V((0, 1, 0)), 1.6, 0, "#c8d4ff")
    r["charL"] = K.point("charL", FAR, 0, "#ffe2c4", 0.16)
    r["pumL"] = K.point("pumL", FAR, 0, "#fff0d8", 0.4)
    r["paraL"] = K.point("paraL", FAR, 0, "#ffe6c0", 1.0)
    r["tankL"] = K.point("tankL", FAR, 0, "#cfd4ff", 0.5)
    r["latem"] = m["late"]
    return m, r


def moonmat():
    mt = K.glow("moonm", "#fff3d6", 2.6)
    nt = mt.node_tree
    e = nt.nodes["Emission"]
    tc, nz, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 3.2, 3
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.38, 0.56
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*K.lin("#d8c8a8"), 1), (*K.lin("#fff6e0"), 1)
    nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], rp.inputs[0])
    nt.links.new(rp.outputs["Color"], e.inputs["Color"])
    return mt


def bakery(m, r):
    """Ground floor of the bakery: a wide counter window open to the street, warm shelves inside."""
    a, b = r["bakeY"]
    x, c = -SX, BAKE.y
    pl = m["plas"][1]
    H = 2.75
    for y0, y1, z0, z1 in ((a, c - 1.15, 0, H), (c + 1.15, b, 0, H), (c - 1.15, c + 1.15, 0, 0.72), (c - 1.15, c + 1.15, 2.32, H)):
        K.box("bw", (0.2, y1 - y0, z1 - z0), (x - 0.10, (y0 + y1) / 2, (z0 + z1) / 2), pl, 0.0)
    K.box("bback", (0.1, b - a, H), (x - 2.1, (a + b) / 2, H / 2), pl, 0.0)
    for y in (a + 0.05, b - 0.05):
        K.box("bside", (2.2, 0.1, H), (x - 1.1, y, H / 2), pl, 0.0)
    K.box("bfl", (2.2, b - a, 0.1), (x - 1.1, (a + b) / 2, -0.02), m["oak"], 0.0)
    K.box("bce", (2.2, b - a, 0.1), (x - 1.1, (a + b) / 2, H), m["trim"], 0.0)
    K.box("counter", (0.62, 2.5, 0.09), (x + 0.02, c, 0.76), m["oak"], 0.02)
    for y in (c - 1.18, c + 1.18):
        K.box("bfr", (0.28, 0.12, 1.72), (x - 0.06, y, 1.55), m["oak"], 0.02)
    K.box("bfr2", (0.28, 2.5, 0.12), (x - 0.06, c, 2.36), m["oak"], 0.02)
    red, cream = P.cloth_mat("stripe", "#c8402c", "knit"), P.cloth_mat("cream", "#f4e8d0", "knit")
    for i in range(9):  # a striped awning
        K.box("awn", (0.95, 0.345, 0.03), (x + 0.44, c - 1.4 + 0.35 * i, 2.52), red if i % 2 else cream, 0.008, rot=(0, 0.42, 0))
    lf = loafmesh(m)
    lf.location = FAR
    rng = random.Random(4)
    for z in (1.05, 1.48, 1.91):
        K.box("bsh", (0.35, 3.4, 0.04), (x - 1.85, c, z), m["oak"], 0.008)
        for i in range(12):
            if rng.random() < 0.9:
                o = K.link(bpy.data.objects.new("lf", lf.data))
                o.location, o.rotation_euler = (x - 1.80, c - 1.45 + 0.26 * i, z + 0.075), (rng.uniform(-0.2, 0.2), 0, rng.uniform(-0.3, 0.3))
    K.ball("blamp", 0.07, (x - 0.9, c + 0.7, 2.35), m["on"])
    r["bakeL"] = K.point("bakeL", (x - 0.75, c + 0.35, 2.25), 90, "#ffb060", 0.10)
    r["bakeF"] = K.area("bakeF", (x + 0.9, c - 1.6, 2.2), (x, c, 1.2), 0.7, 14, "#ffd8b0")


def tower(m, r):
    o = TOWER
    K.box("twr", (3.4, 3.4, 10.2), o + V((0, 0, 5.1)), m["stone"], 0.0)
    K.box("twc", (3.8, 3.8, 0.3), o + V((0, 0, 10.2)), m["trim"], 0.05)
    for x in (-1.4, 1.4):
        for y in (-1.4, 1.4):
            K.box("pil", (0.5, 0.5, 3.4), o + V((x, y, 12.0)), m["stone"], 0.03)
    K.box("twc2", (3.9, 3.9, 0.35), o + V((0, 0, 13.85)), m["trim"], 0.05)
    me = bpy.data.meshes.new("spire")
    a = 2.1
    me.from_pydata([(-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0), (0, 0, 4.6)], [], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    me.materials.append(m["roof2"])
    K.link(bpy.data.objects.new("spire", me)).location = o + V((0, 0, 14.0))
    K.lathe("clock", [(0, 0.06), (0.85, 0.06), (0.95, 0.03), (0.95, 0), (0, 0)], o + V((0, -1.72, 8.2)), K.glow("clockm", "#ffe2a8", 1.2), rot=(math.pi / 2, 0, 0))
    for a_, l_ in ((0.4, 0.5), (2.2, 0.75)):
        K.box("hand", (0.07, 0.03, l_), o + V((math.sin(a_) * l_ / 2, -1.80, 8.2 + math.cos(a_) * l_ / 2)), m["black"], 0.01, rot=(0, a_, 0))
    K.box("tdoor", (1.2, 0.1, 2.3), o + V((0, -1.72, 1.15)), m["oak"], 0.03)
    bl = K.empty("bell", o + V((0, -0.2, 13.55)))
    K.lathe("bellm", [(0, 0), (0.16, -0.01), (0.34, -0.10), (0.44, -0.30), (0.50, -0.65), (0.62, -1.0), (0.78, -1.22), (0.80, -1.28), (0.72, -1.28), (0.55, -1.0), (0.42, -0.6), (0.34, -0.3), (0, -0.12)], (0, 0, -0.1), m["brass"], bl, seg=56)
    K.tube("clap", [(0, 0, -0.3), (0, 0, -1.35)], 0.05, m["black"], bl, radii=[0.6, 1.8])
    r["bell"] = bl
    r["rope"] = K.empty("rope", FAR)
    K.tube("ropem", [(0, 0, 0), (0, 0, -1.9)], 0.022, m["sack"], r["rope"], kind="POLY")
    r["bellL"] = K.point("bellL", o + V((1.0, -2.6, 12.3)), 0, "#ffc070", 0.2)


def roofs(m, r, rng):
    """The ridge he runs along, and the roofs of the old town between it and the street."""
    prism("ridge", 26, 6.4, 2.6, RIDGE - V((0, 0, 2.6)), m["roof"], None)
    K.box("ridgeb", (26, 5.6, 5), RIDGE - V((0, 0, 5.05)), m["plas"][3], 0.0)
    for i in range(52):  # ridge tiles
        K.lathe("rt", [(0.11, -0.27), (0.125, -0.26), (0.115, 0.26), (0.10, 0.27)], RIDGE + V((-12.9 + 0.5 * i, 0, -0.03)), m["roof"], seg=14, rot=(0, math.pi / 2, 0))
    ch = RIDGE + V((0.95, 0.35, 0))
    K.box("bigch", (0.78, 0.6, 1.9), ch + V((0, 0, 0.35)), m["stone"], 0.03)
    K.box("bigct", (0.94, 0.76, 0.12), ch + V((0, 0, 1.32)), m["trim"], 0.02)
    for k in (-1, 1):
        K.lathe("pot", [(0.11, 0), (0.10, 0.3), (0.125, 0.32), (0.125, 0.36), (0.09, 0.36), (0.085, 0)], ch + V((k * 0.18, 0, 1.38)), m["roof"], seg=20)
    j = 0
    for x in (-19, -13.6, -8.4, 8.4, 13.6, 19):
        house(m, rng, V((x, -7.0, 0)), 5.0, 4.5, rng.uniform(4.6, 6.4), 0, j, door=False, lit=0.35)
        j += 1
    for x in (-22, -16.5, -11.5, 11.5, 16.5, 22):
        for y in (4, 14, 25):
            house(m, rng, V((x, y, 0)), 5.0, 4.5, rng.uniform(5.8, 8.6), 0, j, door=False, lit=0.3)
            j += 1
