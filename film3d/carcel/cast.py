"""The cast of "100 días en la cárcel con una cuchara": the prisoner (the "you" of the series), the guard, the old man
with the fork and the pigeon."""

from __future__ import annotations

import math

import bpy

from film3d.bunker import room as R
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P
from film3d.submarino import boat as T

V, FAR = K.V, R.FAR
SIDES = P.SIDES
BARS = dict(top="#e9e4d6", trousers="#e9e4d6", shoes="#33353d", sole="#17181c", hand=1.35)
YOU = {**R.YOU, **BARS, "hat": "convict", "scarf": None}
GUARD = {**R.SARGE, "name": "guard", "top": "#2c4a7c", "trousers": "#1d2a44", "shoes": "#1c1a1c", "sole": "#0f0e10", "hair": "#2a1a12", "skin": "#e2a07c", "belly": (0.262, 0.215), "hat": "guard", "scarf": None, "hand": 1.4}
GRANDPA = {**P.DAD, **BARS, "name": "abu", "hair": "#e6e3dc", "skin": "#e8ad8a", "iris": "#3d6f8f", "hat": None, "beard": False, "stache": True, "belly": (0.175, 0.14), "scarf": None}


def convict_cap(name, R_, parent):
    e = K.empty(name, (0, 0.03 * R_, 0.50 * R_), parent)
    m = P.cloth_mat("capc", "#e9e4d6", "knit")
    BL.stripes(m, "#24262e", "#efe9da", 2.5)
    K.lathe(name + "_c", [(0, 0.62), (0.5, 0.62), (0.92, 0.56), (1.03, 0.44), (1.07, 0.10), (1.05, 0.0), (1.0, 0.02)], (0, 0, 0), m, e, scale=R_)
    return e


def guard_cap(name, R_, parent):
    e = T.cap(name, R_, parent, "captain")
    navy = K.mat("capguard", "#223a66", 0.75, sheen=0.4)
    for o in e.children:
        if "_crown" in o.name:
            o.data.materials.clear()
            o.data.materials.append(navy)
    return e


class Inmate(R.Soldier):
    """Any of the three men. The stripes are painted on the cloth; the cap depends on who he is."""

    def _hair_dad(self, R_):
        c, n = self.c, self.c["name"]
        self.beards = []
        if n == "abu":
            hm = P.hair_mat(n + "_hair", c["hair"])
            parts = []
            for k in (-1, 1):  # bald, with two tufts
                for i in range(7):
                    a = math.radians(-20 + 24 * i)
                    p = V((k * 0.93 * R_ * math.cos(a * 0.55), (-0.12 + 0.95 * math.sin(a * 0.62)) * R_, (0.22 - 0.02 * i) * R_))
                    parts += [("ball", p, 0.20 * R_), ("caps", p, p + V((k * 0.22 * R_, 0.05 * R_, (0.18 - 0.09 * (i % 3)) * R_)), 0.15 * R_, 0.03 * R_)]
            K.clay(n + "_tufts", parts, hm, voxel=0.03 * R_, smooth_it=3, parent=self.hroot)
            self._stache(n, hm, R_ * 1.12)
            bp = []
            for i in range(13):  # a beard down to the belt
                a = math.radians(-84 + 14 * i)
                e = abs(math.sin(a)) ** 2
                p = V((0.80 * R_ * math.sin(a), (-0.16 - 0.66 * math.cos(a)) * R_, (-0.72 + 0.55 * e) * R_))
                L = 2.5 * (1 - e) ** 0.8 + 0.25
                m = p + V((-0.10 * p.x, -0.10 * R_, -0.5 * L * R_))
                q = p + V((-0.62 * p.x + 0.05 * R_ * math.sin(i * 2.1), 0.02 * R_, -L * R_ * (0.92 + 0.10 * (i % 2))))
                bp += [("caps", p, m, 0.25 * R_, 0.22 * R_), ("caps", m, q, 0.22 * R_, 0.05 * R_)]
            K.clay(n + "_beardlong", bp, hm, voxel=0.03 * R_, smooth_it=3, parent=self.hroot)
            self._glasses(n, K.mat("wire", "#c9a24a", 0.25, metal=1.0), 0.16 * R_, R_)
            return
        super()._hair_dad(R_)
        if self.beards:  # the first one: just a shadow of stubble, not a string of beads
            bp = []
            for q in range(3):
                for i in range(33):
                    a = math.radians(-100 + 6.25 * i)
                    e = abs(math.sin(a)) ** 2.5
                    bp.append(("ball", V(((0.875 - 0.035 * q) * R_ * math.sin(a), (-0.13 - (0.69 - 0.05 * q) * math.cos(a)) * R_, (-0.84 - 0.07 * q + (0.72 - 0.02 * q) * e) * R_)), 0.062 * R_))
            o = K.clay(n + "_stubble", bp, self.beards[0].data.materials[0], voxel=0.025 * R_, smooth_it=1, parent=self.hroot)
            bpy.data.objects.remove(self.beards[0])
            self.beards[0] = o
        for o in [*self.helmet.children, self.helmet]:
            bpy.data.objects.remove(o)
        self.helmet = (guard_cap if c["hat"] == "guard" else convict_cap)(n + "_cap", R_, self.hroot)
        self.helmet.rotation_euler = (math.radians(-9), 0, math.radians(5))

    def _body(self):
        super()._body()
        n = self.c["name"]
        if n != "guard":
            for part, k in (("_top", 8.5), ("_tro", 7.5)):
                BL.stripes(bpy.data.materials[n + part], "#262833", "#efe9da", k)
            for q in ("_rib",):
                bpy.data.materials[n + q].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*K.lin("#262833"), 1)

    def dress(self):
        c, n = self.c, self.c["name"]
        if n != "guard":
            return
        gold, black = K.mat("goldm", "#e3ad3c", 0.22, metal=1.0), K.mat("beltg", "#17151a", 0.35, coat=0.4)
        bx, by = c["belly"]
        z = c["hip"] + 0.03
        belt = K.sheet(n + "_belt", lambda u, v: (1.05 * bx * math.cos(2 * math.pi * u), 1.10 * by * math.sin(2 * math.pi * u), z + 0.05 * (v - 0.5)), 48, 2, black, thick=0.012)
        self._apply(belt)
        self._bind(belt, ["hips", "chest"])
        self._put(K.box(n + "_buckle", (0.085, 0.018, 0.065), (0, 0, 0), gold, 0.01), (0, -1.14 * by, z), "hips")
        for k in (-1, 1):  # epaulettes, pockets
            self._put(K.box(n + "_ep", (0.10, 0.075, 0.018), (0, 0, 0), gold, 0.008), (k * 0.195, 0.0, c["sh"][1] + 0.088), "chest")
            self._put(K.box(n + "_pk", (0.095, 0.02, 0.10), (0, 0, 0), bpy.data.materials[n + "_rib"], 0.008), (k * 0.115, -0.97 * by, c["hip"] + 0.36), "chest")
        star = []
        for i in range(10):
            a, r = math.pi / 2 + i * math.pi / 5, (0.042, 0.018)[i % 2]
            star.append((r * math.cos(a), 0, r * math.sin(a)))
        st = BL.mesh(n + "_star", [(0, -0.010, 0), *star, (0, 0.008, 0)], [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)] + [(11, 1 + (i + 1) % 10, 1 + i) for i in range(10)], gold, smooth=False)
        self._put(st, (0.115, -1.04 * by - 0.012, c["hip"] + 0.40), "chest")
        ring = V((0.20, -0.16, z - 0.04))  # the keys
        kr = self._tomesh(K.tube(n + "_kring", [(0.045 * math.cos(a), 0, 0.045 * math.sin(a) - 0.045) for a in [i * math.pi / 6 for i in range(12)]], 0.005, gold, cyclic=True))
        self._put(kr, ring, "hips")
        for i in range(3):
            q = -0.35 + 0.35 * i
            ky = K.clay(n + "_key", [("caps", (0.05 * math.sin(q), 0, -0.085), (0.16 * math.sin(q), 0, -0.085 - 0.10 * math.cos(q)), 0.007, 0.007), ("ball", (0.05 * math.sin(q), 0, -0.09), (0.017, 0.006, 0.017)), ("ball", (0.16 * math.sin(q) + 0.012, 0, -0.18 * math.cos(q)), (0.016, 0.005, 0.010))], gold, voxel=0.003, smooth_it=2)
            self._put(ky, ring, "hips")


# ---------------------------------------------------------------- the pigeon


class Pigeon:
    """A round city pigeon with a tired look. Looks along -y, feet at z = 0, 0.36 m tall.
    pose(B, f, dict): at, yaw, pitch, roll, head (pitch, yaw, roll), neck (forward 0..1), wings (0 folded .. 1 spread),
    flap (deg), lid 0..1, look (x, z), beak 0..1, feet (bool), s"""

    def __init__(self):
        g = K.mat("pg_body", "#8f9bb0", 0.7, sheen=0.5, sss=0.05, bump=(40, 0.35))
        dark = K.mat("pg_dark", "#4d5668", 0.65, sheen=0.5, bump=(40, 0.35))
        pale = K.mat("pg_pale", "#c3cad6", 0.7, sheen=0.5, bump=(40, 0.35))
        self.iri = iri = K.mat("pg_iri", "#3f7f78", 0.32, coat=0.5, sheen=0.4, bump=(36, 0.35))
        nt = iri.node_tree  # the shiny neck: green that turns purple
        b, lw, rp = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeValToRGB")
        lw.inputs["Blend"].default_value = 0.35
        e = rp.color_ramp.elements
        e[0].color, e[1].color = (*K.lin("#2f8f7c"), 1), (*K.lin("#9a5fb8"), 1)
        e[0].position, e[1].position = 0.15, 0.65
        nt.links.new(lw.outputs["Facing"], rp.inputs[0])
        nt.links.new(rp.outputs[0], b.inputs["Base Color"])
        pink = K.mat("pg_foot", "#e0705f", 0.45, sss=0.2)
        beakm = K.mat("pg_beak", "#3a3436", 0.4, coat=0.3)
        self.root = K.empty("pigeon", FAR)
        r = self.root
        K.clay("pg_bodym", [("ball", (0, 0.02, 0.145), (0.088, 0.125, 0.092), (0.25, 0, 0)), ("ball", (0, -0.055, 0.165), (0.078, 0.080, 0.085)), ("caps", (0, 0.10, 0.125), (0, 0.17, 0.115), 0.045, 0.028)], g, voxel=0.006, smooth_it=6, parent=r)
        for i in range(5):  # tail
            a = (i - 2) * 0.16
            K.clay("pg_tail", [("ball", (0, 0.055, 0), (0.021, 0.075, 0.006))], dark if i % 2 else g, voxel=0.004, smooth_it=2, parent=r).matrix_local = K.Matrix.Translation((0, 0.145, 0.118 + 0.002 * i)) @ K.Euler((-0.06, 0, -a)).to_matrix().to_4x4()
        self.neck = K.empty("pg_neck", (0, -0.075, 0.205), r)
        K.clay("pg_neckm", [("ball", (0, 0.0, -0.028), (0.066, 0.062, 0.050)), ("caps", (0, 0.0, -0.01), (0, -0.012, 0.075), 0.056, 0.044)], iri, voxel=0.005, smooth_it=5, parent=self.neck)
        self.head = h = K.empty("pg_head", (0, -0.016, 0.108), self.neck)
        K.clay("pg_headm", [("ball", (0, 0, 0), (0.054, 0.056, 0.052)), ("ball", (0, -0.03, -0.006), (0.038, 0.036, 0.034))], g, voxel=0.004, smooth_it=5, parent=h)
        self.beak = K.empty("pg_beakl", (0, -0.052, -0.012), h)
        K.clay("pg_beakm", [("caps", (0, -0.048, -0.006), (0, -0.100, -0.016), 0.0155, 0.006)], beakm, voxel=0.0025, smooth_it=3, parent=h)
        K.clay("pg_beaklow", [("caps", (0, 0, -0.006), (0, -0.040, -0.011), 0.0115, 0.005)], beakm, voxel=0.0025, smooth_it=3, parent=self.beak)
        K.clay("pg_cere", [("ball", (0.007, -0.062, 0.006), (0.009, 0.012, 0.008)), ("ball", (-0.007, -0.062, 0.006), (0.009, 0.012, 0.008))], pale, voxel=0.002, smooth_it=3, parent=h)
        self.eyes, self.lids = {}, {}
        em = P.eye_mat("pg_eye", "#8a3a08")
        for s, k in SIDES:
            p = V((k * 0.0345, -0.030, 0.016))
            ey = K.ball("pg_eye" + s, 0.0205, p, em, h, seg=36)
            self.eyes[s] = ey
            K.ball("pg_catch", 0.0034, p + V((-0.006, -0.0195, 0.0085)), K.glow("catch", "#fffaf0", 5.0), h, seg=8)
            sock = K.empty("pg_sock", p, h)
            sock.rotation_euler = (0, 0, k * 0.35)
            lid = K.lathe("pg_lid" + s, [(0.0225 * math.cos(a), 0.0225 * math.sin(a)) for a in [i * math.pi / 2 / 10 for i in range(11)]], (0, 0, 0), g, sock, seg=28)
            self.lids[s] = lid
        self.leg = {}
        for s, k in SIDES:
            lg = K.empty("pg_leg" + s, (k * 0.036, 0.0, 0.075), r)
            K.tube("pg_shin", [(0, 0, 0.01), (0, 0.004, -0.066)], 0.0075, pink, lg, kind="POLY")
            for a in (-0.5, 0, 0.5, math.pi):
                K.tube("pg_toe", [(0, 0.004, -0.068), (0.036 * math.sin(a), 0.004 - 0.036 * math.cos(a), -0.071)], 0.0062, pink, lg, kind="POLY", radii=[1.1, 0.6])
            self.leg[s] = lg
        # wings: folded against the body, or open like a hand of feathers
        self.fold, self.wing = {}, {}
        for s, k in SIDES:
            f = K.empty("pg_fold" + s, (k * 0.070, -0.02, 0.175), r)
            K.clay("pg_foldm", [("ball", (k * 0.012, 0.045, -0.022), (0.022, 0.095, 0.058), (0.28, 0, k * 0.10)), ("caps", (k * 0.006, 0.09, -0.032), (-k * 0.012, 0.175, -0.050), 0.030, 0.010)], g, voxel=0.005, smooth_it=5, parent=f)
            for q in range(2):
                K.clay("pg_band", [("ball", (k * 0.026, 0.055 + 0.045 * q, -0.030 - 0.006 * q), (0.012, 0.013, 0.050), (0.45, 0, k * 0.10))], dark, voxel=0.004, smooth_it=3, parent=f)
            self.fold[s] = f
            w = K.empty("pg_wing" + s, (k * 0.062, -0.005, 0.205), r)
            K.clay("pg_arm", [("caps", (0, 0, 0), (k * 0.13, -0.02, 0.0), 0.030, 0.022), ("caps", (k * 0.13, -0.02, 0), (k * 0.20, 0.0, 0), 0.022, 0.014)], g, voxel=0.005, smooth_it=4, parent=w)
            for i in range(9):
                t = i / 8
                a0 = V((k * (0.03 + 0.17 * t), 0.0 - 0.012 * math.sin(math.pi * t), -0.003 - 0.0015 * i))
                d = V((k * math.sin(math.radians(4 + 78 * t ** 1.5)), math.cos(math.radians(4 + 78 * t ** 1.5)), 0))
                L = 0.125 + 0.075 * t
                c = a0 + d * L * 0.5
                fe = K.clay("pg_fea", [("ball", (0, 0, 0), (0.021, L * 0.56, 0.0045))], dark if i % 2 else g if i < 6 else pale, voxel=0.004, smooth_it=1, parent=w)
                fe.matrix_local = K.Matrix.Translation(c) @ K.Euler((0, 0, -math.atan2(d.x, d.y))).to_matrix().to_4x4()
            self.wing[s] = w
        self.vis = {s: ([o for o in self.fold[s].children_recursive], [o for o in self.wing[s].children_recursive]) for s, _ in SIDES}

    def pose(self, B, f, q):
        q = q or dict(at=FAR)
        rad = math.radians
        B.put(self.root, "location", f, V(q.get("at", FAR)))
        B.put(self.root, "rotation_euler", f, (rad(q.get("pitch", 0)), rad(q.get("roll", 0)), rad(q.get("yaw", 0))))
        s_ = q.get("s", 1.25)
        sq = q.get("squash", 0)
        B.put(self.root, "scale", f, (s_ * (1 + 0.5 * sq), s_ * (1 + 0.5 * sq), s_ * (1 - sq)))
        n = q.get("neck", 0)
        B.put(self.neck, "location", f, (0, -0.075 - 0.045 * n, 0.205 - 0.012 * abs(n)))
        B.put(self.neck, "rotation_euler", f, (rad(12 * n), 0, 0))
        hp, hy, hr = q.get("head", (0, 0, 0))
        B.put(self.head, "rotation_euler", f, (rad(hp - 12 * n), rad(hr), rad(hy)))
        B.put(self.beak, "rotation_euler", f, (rad(30 * q.get("beak", 0)), 0, 0))
        lx, lz = q.get("look", (0, 0))
        lid = q.get("lid", 0.35)
        for s, k in SIDES:
            B.put(self.eyes[s], "rotation_euler", f, (rad(-lz * 22), 0, rad(lx * 30 + k * 14)))
            B.put(self.lids[s], "rotation_euler", f, (rad(K.mix(-38, 88, K.clamp(lid))), 0, 0))
        op = q.get("wings", 0)
        fl = q.get("flap", 0)
        for s, k in SIDES:
            for o in self.vis[s][0]:
                B.put(o, "hide_render", f, 1.0 if op > 0.05 else 0.0)
            for o in self.vis[s][1]:
                B.put(o, "hide_render", f, 0.0 if op > 0.05 else 1.0)
            B.put(self.wing[s], "rotation_euler", f, (rad(q.get("wpitch", 0)), rad(-k * fl), rad(-k * 60 * (1 - op))))
            z = 0.35 + 0.65 * op
            B.put(self.wing[s], "scale", f, (z, z, 1))
            st = q.get("legs", {}).get(s, 0)
            B.put(self.leg[s], "rotation_euler", f, (rad(st), 0, 0))
