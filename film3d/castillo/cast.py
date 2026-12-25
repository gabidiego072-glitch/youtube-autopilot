"""The cast of "100 días de asedio": you (with a cooking pot for a helmet), a hen who ends up a general, the captain and his
knights, and the little figures that make an army in the distance."""

from __future__ import annotations

import math
import random

import bpy

from film3d.bunker import room as R
from film3d.lib import kit as K
from film3d.lib import people as P

V, FAR = K.V, K.V((0, 0, -60))
SIDES = P.SIDES
YOU = {**R.YOU, "top": "#4f7a3a", "trousers": "#7a5a38", "shoes": "#4a2f20", "helmet": "pot", "scarf": "#d23a2a"}
MAIL = dict(trousers="#6b6f78", shoes="#3a2a20", sole="#241a15", hand=1.35, scarf=None, beard=False)
CAP = {**P.DAD, **MAIL, "name": "cap", "top": "#b0302c", "hair": "#2a1a14", "skin": "#d99a74", "iris": "#3a5a8a", "helmet": "kettle", "stache": True, "belly": (0.262, 0.212)}
KN = [
    {**P.DAD, **MAIL, "name": "kn0", "top": "#b0302c", "hair": "#d9a24a", "skin": "#f0bf9d", "iris": "#2a6a9a", "helmet": "nasal", "stache": False},
    {**P.DAD, **MAIL, "name": "kn1", "top": "#b0302c", "hair": "#5a3a20", "skin": "#b87850", "iris": "#4a3020", "helmet": "kettle0", "stache": False, "belly": (0.21, 0.165)},
    {**P.DAD, **MAIL, "name": "kn2", "top": "#b0302c", "hair": "#8a8a90", "skin": "#e2aa86", "iris": "#4a6a4a", "helmet": "nasal", "stache": True},
]


def steel():
    return K.mat("armour", "#b9bec8", 0.30, metal=1.0, bump=(26, 0.10))


def helm(kind, R_, parent):
    """pot: a cooking pot upside down; kettle: a wide iron hat; nasal: a round helmet with a bar over the nose."""
    m, s = steel(), R_
    if kind == "pot":
        iron = K.mat("potm", "#8f5a34", 0.32, metal=0.85, bump=(18, 0.16))
        h = K.lathe("pot", [(0.0, 1.06), (0.90, 1.06), (1.06, 1.0), (1.13, 0.86), (1.16, 0.2), (1.19, 0.06), (1.27, 0.02), (1.27, -0.05), (1.17, -0.05), (1.10, 0.1), (1.07, 0.8), (0.9, 0.96), (0, 0.98)], (0, 0, 0), iron, parent, scale=s)
        for k in (-1, 1):
            K.tube("poth", [(k * 1.15 * s, -0.24 * s, 0.62 * s), (k * 1.50 * s, -0.26 * s, 0.60 * s), (k * 1.50 * s, 0.26 * s, 0.60 * s), (k * 1.15 * s, 0.24 * s, 0.62 * s)], 0.07 * s, iron, h)
        return h
    if kind.startswith("kettle"):
        h = K.lathe("kettle", [(0.0, 1.05), (0.28, 1.02), (0.66, 0.90), (0.98, 0.58), (1.10, 0.20), (1.12, 0.04), (1.52, -0.12), (1.55, -0.17), (1.50, -0.18), (1.08, -0.04), (1.02, 0.2), (0.6, 0.8), (0, 0.95)], (0, 0, 0), m, parent, scale=s)
        K.box("ridge", (0.05 * s, 1.75 * s, 0.10 * s), (0, 0, 0.98 * s), m, 0.02 * s, h).scale = (1, 0.72, 1)
    else:
        h = K.lathe("nasal", [(0.0, 1.22), (0.12, 1.16), (0.5, 0.96), (0.9, 0.60), (1.10, 0.18), (1.13, -0.02), (1.17, -0.04), (1.17, -0.12), (1.08, -0.12), (1.03, 0.1), (0.8, 0.6), (0, 1.05)], (0, 0, 0), m, parent, scale=s)
        K.box("nose", (0.17 * s, 0.05 * s, 0.62 * s), (0, -1.16 * s, -0.22 * s), m, 0.02 * s, h, rot=(-0.05, 0, 0))
    brass = K.mat("brass", "#d6a04a", 0.25, metal=1.0)
    K.tube("rim", [(1.125 * s * math.cos(a), 1.125 * s * math.sin(a), 0.03 * s) for a in [i * math.pi / 12 for i in range(24)]], 0.035 * s, brass, h, cyclic=True)
    if kind == "kettle":  # the captain's plume
        fe = P.cloth_mat("plume", "#f0b429", "knit")
        K.clay("plume", [("caps", (0, 0.05 * s, 1.0 * s), (0, 0.25 * s, 1.55 * s), 0.10 * s, 0.20 * s), ("caps", (0, 0.25 * s, 1.55 * s), (0, 0.85 * s, 1.62 * s), 0.20 * s, 0.22 * s), ("caps", (0, 0.85 * s, 1.62 * s), (0, 1.30 * s, 1.15 * s), 0.22 * s, 0.08 * s)], fe, voxel=0.05 * s, smooth_it=3, parent=h)
    return h


class Folk(R.Soldier):
    """You and the knights: beard, moustache, helmet; the knights wear a hood of mail and a tabard."""

    def _hair_dad(self, R_):
        c, n = self.c, self.c["name"]
        parts = [("ball", (0, 0.12 * R_, 0.22 * R_), (1.0 * R_, 0.97 * R_, 0.86 * R_))]
        for k in (-1, 1):
            parts += [("caps", (k * 0.95 * R_, -0.04 * R_, 0.4 * R_), (k * 0.96 * R_, -0.1 * R_, -0.16 * R_), 0.11 * R_, 0.05 * R_)]
        for i in range(5):
            x = -0.45 + 0.2 * i
            parts += [("caps", (x * R_, -0.78 * R_, 0.78 * R_), ((x + 0.12) * R_, -0.93 * R_, (0.56 - 0.05 * (i % 2)) * R_), 0.11 * R_, 0.03 * R_)]
        self._hairmesh(parts, R_, lambda v: v.y < -0.45 * R_ and v.z < 0.36 * R_ or v.z < -0.15 * R_ - 0.35 * max(0, v.y))
        hm = P.hair_mat(n + "_hair", c["hair"])
        if c["stache"]:
            self._stache(n, hm, R_)
        self.hpivot = K.empty(n + "_hp", (0, 0.03 * R_, 0.50 * R_), self.hroot)
        self.helmet = helm(c["helmet"], R_, self.hpivot)
        self.beards = []
        if c["beard"]:
            for q, (r, dz) in enumerate(((0.09, 0.0), (0.15, 0.16), (0.21, 0.46))):
                bp = []
                for i in range(15):
                    a = math.radians(-98 + 14 * i)
                    e = abs(math.sin(a)) ** 2.5
                    p = V((0.86 * R_ * math.sin(a), (-0.13 - 0.66 * math.cos(a)) * R_, (-0.90 + 0.72 * e) * R_))
                    bp += [("caps", p, p + V((0, -0.05 * R_, -(0.02 + dz * (1 - e) * (0.8 + 0.3 * (i % 2))) * R_)), r * R_, 0.6 * r * R_)]
                self.beards.append(K.clay(f"{n}_beard{q}", bp, hm, voxel=0.03 * R_, smooth_it=2, parent=self.hroot))
        if c["helmet"] != "pot":  # the mail: a hood round the face, down to the shoulders
            mm = K.mat("mail", "#8c919c", 0.42, metal=0.9, bump=(150, 0.9))
            mp = []
            for i in range(17):
                a = math.radians(-120 + 15 * i)
                mp += [("ball", (1.02 * R_ * math.sin(a), (0.02 - 0.92 * math.cos(a) * (0.78 if abs(a) < 1 else 1)) * R_, (-0.98 + 0.55 * abs(math.sin(a))) * R_), (0.17 * R_, 0.17 * R_, 0.24 * R_))]
            mp += [("ball", (0, 0.38 * R_, -0.25 * R_), (1.03 * R_, 0.82 * R_, 0.85 * R_))]
            K.clay(n + "_mail", mp, mm, voxel=0.045 * R_, smooth_it=4, parent=self.hroot)

    def dress(self):
        super().dress()
        c, n = self.c, self.c["name"]
        if c["helmet"] == "pot":
            return
        bx, by = c["belly"]
        z0, z1 = c["hip"], c["neck"]
        mm = K.mat("mail", "#8c919c", 0.42, metal=0.9, bump=(150, 0.9))
        col = K.clay(n + "_col", [("ball", (0.13 * math.cos(a), 0.10 * math.sin(a), z1 - 0.01), (0.075, 0.07, 0.05)) for a in [i * math.pi / 8 for i in range(16)]], mm, voxel=0.012, smooth_it=4)
        self._rigid(col, "chest")
        gold = K.mat("goldc", "#f0b429", 0.7, sheen=0.4, bump=(80, 0.15))  # a tower on the chest
        zc = z0 + 0.62 * (z1 - z0)
        for (x, z, w, h) in ((0, -0.02, 0.10, 0.13), (-0.036, 0.062, 0.026, 0.035), (0, 0.062, 0.026, 0.035), (0.036, 0.062, 0.026, 0.035)):
            q = K.box(n + "_crest", (w, 0.012, h), (0, 0, 0), gold, 0.004)
            self._put(q, (x, -by * 1.10, zc + z), "chest")
        sk = P.cloth_mat(n + "_top", c["top"], "knit")  # the skirt of the tabard
        for k in (-1, 1):
            fl = K.sheet(n + "_skirt", lambda u, v, k=k: (bx * 0.98 * (u - 0.5) * 1.7, k * by * (1.10 + 0.10 * v) * math.sqrt(max(0.1, 1 - ((u - 0.5) * 1.5) ** 2)), z0 + 0.03 - 0.30 * v + 0.012 * math.sin(u * 19)), 24, 8, sk, thick=0.014)
            self._apply(fl)
            self._bind(fl, ["hips"])

    def extras(self, B, f, P_):
        """helmet: (slide down, tilt) of the pot; beard: 0..2; off: no helmet."""
        d, a = P_.get("helm", (0, 0))
        R_ = self.c["R"]
        B.put(self.hpivot, "location", f, (0, 0.03 * R_ - 0.10 * R_ * d, (0.50 - 0.55 * d) * R_))
        B.put(self.hpivot, "rotation_euler", f, (math.radians(-7 + a), math.radians(P_.get("helmr", 0)), 0))
        for i, b in enumerate(self.beards):
            B.put(b, "hide_render", f, 0.0 if i == int(P_.get("beard", 0)) else 1.0)


class Hen:
    """A white hen with opinions. pose: at (feet), yaw, s, neck (stretch 0..1), nod, turn, tilt, flap 0..1, sit 0..1, lid 0..1, angry,
    hat 0 none / 1 little helmet / 2 general, beak 0..1, lean."""

    def __init__(self):
        fe = P.cloth_mat("feather", "#f4efe4", "fluff")
        red, orange = K.mat("comb", "#d8231f", 0.45, sss=0.2, coat=0.2, bump=(30, 0.3)), K.mat("beakm", "#f0961e", 0.4, coat=0.3)
        blk = K.mat("blackb", "#17151a", 0.35, coat=0.4)
        self.root = K.empty("hen", FAR)
        self.body = K.empty("henb", (0, 0, 0.20), self.root)
        K.clay("henbody", [("ball", (0, 0.02, 0.06), (0.125, 0.165, 0.125)), ("ball", (0, -0.075, 0.075), (0.105, 0.105, 0.115)), ("caps", (0, 0.10, 0.10), (0, 0.215, 0.235), 0.075, 0.045), ("caps", (0.03, 0.12, 0.10), (0.055, 0.225, 0.205), 0.05, 0.03), ("caps", (-0.03, 0.12, 0.10), (-0.055, 0.225, 0.205), 0.05, 0.03)], fe, voxel=0.008, smooth_it=4, parent=self.body)
        self.wings = []
        for k in (-1, 1):
            w = K.empty("henw", (k * 0.105, -0.03, 0.115), self.body)
            K.clay("wing", [("ball", (k * 0.012, 0.045, -0.045), (0.03, 0.085, 0.062)), ("caps", (k * 0.014, 0.07, -0.05), (k * 0.012, 0.155, -0.035), 0.036, 0.016), ("caps", (k * 0.014, 0.06, -0.075), (k * 0.012, 0.135, -0.075), 0.030, 0.014)], fe, voxel=0.006, smooth_it=3, parent=w)
            self.wings.append((w, k))
        self.neck = K.empty("henn", (0, -0.095, 0.125), self.body)
        self.nk = K.clay("neckm", [("caps", (0, 0.02, -0.04), (0, -0.015, 0.12), 0.078, 0.052)], fe, voxel=0.007, smooth_it=3, parent=self.neck)
        self.head = K.empty("henh", (0, -0.02, 0.145), self.neck)
        K.clay("henhead", [("ball", (0, -0.005, 0.0), (0.058, 0.064, 0.060))], fe, voxel=0.006, smooth_it=2, parent=self.head)
        K.clay("combm", [("ball", (0, -0.045 + 0.030 * i, 0.066 + (0.010, 0.022, 0.018, 0.004)[i]), (0.012, 0.020, 0.027)) for i in range(4)], red, voxel=0.004, smooth_it=2, parent=self.head)
        K.clay("wattle", [("ball", (k * 0.012, -0.062, -0.058), (0.012, 0.012, 0.024)) for k in (-1, 1)], red, voxel=0.004, smooth_it=2, parent=self.head)
        up = K.clay("beaku", [("caps", (0, -0.050, 0.0), (0, -0.108, -0.012), 0.022, 0.006)], orange, voxel=0.004, smooth_it=2, parent=self.head)
        up.scale = (1, 1, 0.85)
        self.jaw = K.empty("henj", (0, -0.050, -0.012), self.head)
        K.clay("beakl", [("caps", (0, 0.0, 0.0), (0, -0.044, -0.004), 0.015, 0.005)], orange, voxel=0.004, smooth_it=2, parent=self.jaw)
        self.lids, self.brows = [], []
        for k in (-1, 1):
            K.ball("heneye", 0.0225, (k * 0.036, -0.044, 0.016), K.mat("peyew", "#ffffff", 0.2), self.head, seg=20)
            K.ball("henpup", 0.0125, (k * 0.0405, -0.0590, 0.017), blk, self.head, seg=16)
            K.ball("henspark", 0.0035, (k * 0.0395, -0.0705, 0.0235), K.glow("sparkm", "#ffffff", 2.0), self.head, seg=8)
            ld = K.empty("henlid", (k * 0.036, -0.044, 0.016), self.head)
            K.sheet("lidm", lambda u, v, k=k: (0.0245 * math.sin(math.pi * v) * math.cos(math.pi * u), 0.0245 * math.cos(math.pi * v) * -1 * 1.0, 0.0245 * math.sin(math.pi * v) * math.sin(math.pi * u)), 12, 10, K.mat("henlidm", "#e9b9a0", 0.6), ld, thick=0.002)
            self.lids.append(ld)
            self.brows.append((K.box("henbrow", (0.040, 0.010, 0.010), (k * 0.036, -0.068, 0.046), blk, 0.004, self.head), k))
        self.legs = []
        for k in (-1, 1):
            g = K.empty("henleg", (k * 0.052, 0.01, 0.20), self.root)
            K.tube("shank", [(0, 0, 0), (0, 0.012, -0.10), (0, 0, -0.190)], 0.0095, orange, g, kind="POLY")
            for a in (-32, 0, 32, 180):
                q = math.radians(a)
                K.tube("toe", [(0, 0, -0.190), (0.045 * math.sin(q), -0.045 * math.cos(q), -0.193), (0.062 * math.sin(q), -0.062 * math.cos(q), -0.197)], 0.0075, orange, g, kind="POLY")
            self.legs.append((g, k))
        # hats
        s = steel()
        self.h1 = K.lathe("henhelm", [(0, 0.072), (0.03, 0.068), (0.055, 0.045), (0.066, 0.010), (0.088, 0.0), (0.090, -0.006), (0.062, -0.004), (0.05, 0.035), (0, 0.062)], (0, 0.004, 0.036), s, self.head)
        self.h2 = K.empty("henhat", (0, 0.004, 0.040), self.head)
        navy, gold = P.cloth_mat("navy", "#24386e", "knit"), K.mat("brass", "#d6a04a", 0.25, metal=1.0)
        K.clay("bicorne", [("ball", (0, 0.0, 0.028), (0.105, 0.030, 0.052)), ("ball", (0.075, 0, 0.012), (0.05, 0.024, 0.022)), ("ball", (-0.075, 0, 0.012), (0.05, 0.024, 0.022)), ("ball", (0, 0, 0.006), (0.066, 0.066, 0.020))], navy, voxel=0.005, smooth_it=3, parent=self.h2)
        K.tube("braid", [(-0.118, -0.018, 0.016), (-0.06, -0.034, 0.030), (0, -0.036, 0.022), (0.06, -0.034, 0.030), (0.118, -0.018, 0.016)], 0.0065, gold, self.h2)
        K.clay("cock", [("caps", (0.0, -0.025, 0.06), (0.012, -0.02, 0.125), 0.012, 0.020)], P.cloth_mat("plume2", "#d23a2a", "knit"), voxel=0.004, smooth_it=2, parent=self.h2)
        self.sash = K.empty("sash", (0, 0, 0), self.body)
        K.tube("sashm", [(-0.105, -0.055, 0.16), (-0.03, -0.172, 0.115), (0.075, -0.155, 0.025), (0.118, -0.02, -0.02)], 0.013, P.cloth_mat("sashc", "#d23a2a", "knit"), self.sash)
        K.lathe("medal", [(0, 0.004), (0.020, 0.004), (0.024, 0), (0.020, -0.004), (0, -0.004)], (0.045, -0.176, 0.050), gold, self.sash, rot=(1.45, 0, 0.3))

    def pose(self, B, f, q):
        q = q or {}
        at = q.get("at", FAR)
        s, sit = q.get("s", 1.0), q.get("sit", 0.0)
        B.put(self.root, "location", f, at)
        B.put(self.root, "rotation_euler", f, (0, math.radians(q.get("roll", 0)), math.radians(q.get("yaw", 0))))
        B.put(self.root, "scale", f, (s, s, s))
        B.put(self.body, "location", f, (0, 0, 0.20 - 0.135 * sit + q.get("bob", 0)))
        B.put(self.body, "rotation_euler", f, (math.radians(q.get("lean", 0)), 0, 0))
        n = q.get("neck", 0.0)
        B.put(self.nk, "scale", f, (1 - 0.12 * n, 1 - 0.12 * n, 1 + 0.75 * n))
        B.put(self.head, "location", f, (0, -0.02 - 0.03 * n + q.get("peck", 0) * -0.05, 0.145 + 0.10 * n - q.get("tuck", 0) * 0.06))
        B.put(self.neck, "rotation_euler", f, (math.radians(q.get("bow", 0)), 0, 0))
        B.put(self.head, "rotation_euler", f, tuple(math.radians(x) for x in (q.get("nod", 0), q.get("tilt", 0), q.get("turn", 0))))
        B.put(self.jaw, "rotation_euler", f, (math.radians(26 * q.get("beak", 0)), 0, 0))
        for w, k in self.wings:
            fl = q.get("flap", 0.0)
            B.put(w, "rotation_euler", f, (0, -k * math.radians(95 * fl), k * math.radians(-25 * fl)))
        for (g, k) in self.legs:
            st = q.get("step", 0.0)
            B.put(g, "rotation_euler", f, (math.radians(28 * math.sin(st + (0 if k > 0 else math.pi))), 0, 0))
            B.put(g, "scale", f, (1, 1, 1 - 0.70 * sit))
            B.put(g, "location", f, (k * 0.052, 0.01, 0.20 - 0.138 * sit))
        for ld in self.lids:
            B.put(ld, "rotation_euler", f, (math.radians(K.mix(-75, 8, K.clamp(q.get("lid", 0.1)))), 0, 0))
        for b, k in self.brows:
            a = q.get("angry", 0.0)
            B.put(b, "rotation_euler", f, (0, math.radians(k * 30 * a), 0))
            B.put(b, "location", f, (k * 0.036, -0.066, 0.049 - 0.010 * abs(a) * (a > 0) + 0.008 * q.get("wow", 0)))
        h = q.get("hat", 0)
        B.put(self.h1, "hide_render", f, 0.0 if h == 1 else 1.0)
        for o in (*self.h2.children, *self.sash.children):
            B.put(o, "hide_render", f, 0.0 if h == 2 else 1.0)


# ---------------------------------------------------------------- the army
def fuse(name, obs):
    """One mesh from several objects (their modifiers applied), with all their materials."""
    dg = bpy.context.evaluated_depsgraph_get()
    vs, fs, mi, mats = [], [], [], []
    for o in obs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        n0 = len(vs)
        M = o.matrix_world
        vs += [tuple(M @ v.co) for v in me.vertices]
        for m in o.data.materials:
            if m not in mats:
                mats.append(m)
        for p in me.polygons:
            fs.append([n0 + i for i in p.vertices])
            mi.append(mats.index(o.data.materials[p.material_index]) if o.data.materials else 0)
        ev.to_mesh_clear()
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mi)
    K.smooth(me)
    for o in obs:
        bpy.data.objects.remove(o, do_unlink=True)
    return me


def pawns():
    """Four little soldiers to repeat: spear, spear and shield, banner, axe."""
    red, blue, st, wood = K.mat("p_red", "#b0302c", 0.8), K.mat("p_blue", "#8c2a3a", 0.8), steel(), K.mat("p_wood", "#7a5230", 0.7)
    sk, gold, dark = K.mat("p_skin", "#e2a985", 0.6), K.mat("p_gold", "#f0b429", 0.6), K.mat("p_dark", "#4a4d56", 0.6)
    out = []
    for i in range(4):
        o = [K.clay("b", [("ball", (0, 0, 1.02), (0.23, 0.17, 0.32)), ("caps", (0, 0, 0.95), (0, 0, 0.70), 0.20, 0.25)], red if i % 2 == 0 else blue, voxel=0.03, smooth_it=3)]
        o += [K.clay("l", [("caps", (k * 0.10, 0, 0.7), (k * 0.12, 0, 0.10), 0.09, 0.08) for k in (-1, 1)] + [("ball", (k * 0.12, -0.05, 0.05), (0.07, 0.13, 0.055)) for k in (-1, 1)], dark, voxel=0.03, smooth_it=2)]
        o += [K.clay("a", [("caps", (-0.22, 0, 1.22), (-0.34, -0.14, 1.02), 0.07, 0.06), ("caps", (0.22, 0, 1.22), (0.32, -0.10, 0.92), 0.07, 0.06)], dark, voxel=0.03, smooth_it=2)]
        o += [K.ball("h", (0.185, 0.18, 0.19), (0, 0, 1.52), sk, seg=16), K.lathe("k", [(0, 0.20), (0.12, 0.17), (0.20, 0.06), (0.21, 0.0), (0.30, -0.03), (0.30, -0.05), (0.2, -0.03)], (0, 0, 1.62), st, seg=16)]
        H = (2.55, 2.35, 3.6, 1.95)[i]
        o += [K.tube("s", [(-0.36, -0.17, 0.02), (-0.36, -0.17, H)], 0.018, wood, res=2, kind="POLY")]
        if i < 2:
            o += [K.lathe("t", [(0, 0.22), (0.035, 0.05), (0.0, -0.02)], (-0.36, -0.17, H), st, seg=8)]
        if i == 1:
            o += [K.lathe("sh", [(0, 0.05), (0.18, 0.035), (0.27, 0.0), (0.26, -0.02), (0, 0.02)], (0.34, -0.20, 1.0), gold, rot=(1.45, 0, 0.2), seg=16)]
        if i == 2:
            o += [K.sheet("f", lambda u, v: (-0.36 - 0.75 * u, -0.17 + 0.06 * math.sin(u * 7) * u, H - 0.05 - 0.55 * v * (1 - 0.25 * u)), 10, 3, gold, thick=0.01, sub=0)]
        if i == 3:
            o += [K.box("x", (0.24, 0.03, 0.22), (-0.46, -0.17, H - 0.12), st, 0.01)]
        for q in o:
            q.parent = None
        bpy.context.view_layer.update()
        out.append(fuse(f"pawn{i}", o))
    return out


def ranks(name, meshes, rows, cols, y0, dx=1.35, dy=1.45, gap=0, seed=1, parent=None, x0=0.0):
    """Rows of pawns facing +y (the castle). Each row hangs from its own empty, so the rows can stir."""
    rng = random.Random(seed)
    out = []
    for r in range(rows):
        e = K.empty(f"{name}{r}", (0, 0, 0), parent)
        for c in range(cols):
            x = x0 + (c - (cols - 1) / 2) * dx + (0.5 * dx if r % 2 else 0)
            if gap and abs(x - x0) < gap:
                continue
            o = K.link(bpy.data.objects.new(name, meshes[rng.choices(range(4), (5, 4, 1, 2))[0]]), e)
            o.location = (x + rng.uniform(-0.16, 0.16), y0 - r * dy + rng.uniform(-0.18, 0.18), 0)
            o.rotation_euler = (0, 0, math.pi + rng.uniform(-0.25, 0.25))
            o.scale = (rng.uniform(0.94, 1.08),) * 3
        out.append(e)
    return out
