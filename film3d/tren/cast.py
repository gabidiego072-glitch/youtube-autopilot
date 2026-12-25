"""The cast of "100 días en un tren que no puede parar": you, the driver (a goat) and the owner of the railway."""

from __future__ import annotations

import math

import bpy
from mathutils import Matrix

from film3d.bunker import room as RM
from film3d.isla.cast import Castaway
from film3d.lib import kit as K
from film3d.lib import people as P
from film3d.tren import tren as G

V, FAR, SIDES = K.V, G.FAR, P.SIDES
YOU = {**RM.YOU, "top": "#e8a92e", "trousers": "#3c4a66", "shoes": "#7a4428", "scarf": "#d23a2a", "helmet": "none"}
GIRL = {**P.KID, "name": "girl", "hair": "#2a1810", "skin": "#c98a62", "iris": "#4a2c14", "top": "#38b0a0", "trousers": "#f2c14a", "shoes": "#f4f1ea", "sole": "#e2493b", "hood": False}


def rigged(p, name, scale=1.0):
    """Everything of a person under one empty, which can be moved, turned and scaled."""
    p.rig = K.empty(name + "_rig")
    for o in bpy.data.objects:
        if o.parent is None and o is not p.arm and any(q.type == "ARMATURE" and q.object is p.arm for q in o.modifiers):
            o.parent = p.arm
    p.arm.parent = p.hroot.parent = p.rig
    p.rig.scale = (scale,) * 3


class Traveller(Castaway):
    """You: a mustard jumper, a red scarf and an engine driver's cap. pose adds beard 0..2, cap, scarf."""

    def _body(self):
        P.Person._body(self)

    def dress(self):
        n = self.c["name"]
        RM.Soldier.dress(self)
        self.scarf = []
        for o in list(bpy.data.objects):
            if any(o.name.startswith(n + q) for q in ("_belt", "_buckle", "_pouch", "_pk")):
                bpy.data.objects.remove(o, do_unlink=True)
            elif o.name.startswith(n + "_scarfm"):
                self.scarf.append(o)
        G.capm(self.hpivot, "#27406e", self.c["R"])
        rigged(self, n)

    def extras(self, B, f, P_):
        for i, b in enumerate(self.beards):
            B.put(b, "hide_render", f, 0.0 if i == int(P_.get("beard", 0)) else 1.0)
        for o in self.hpivot.children:
            B.put(o, "hide_render", f, 0.0 if P_.get("cap") else 1.0)
        for o in self.scarf:
            B.put(o, "hide_render", f, 0.0 if P_.get("scarf") else 1.0)
        B.put(self.hpivot, "rotation_euler", f, (math.radians(-6 + P_.get("capr", 0)), 0, math.radians(6)))


class Girl(P.Person):
    """She is not a giant: the train is small."""

    def _hair_kid(self, R):
        """Combed, with a fringe."""
        hm = P.hair_mat("girl_hair", self.c["hair"])
        pt = [("ball", (0, 0.13 * R, 0.24 * R), (1.03 * R, 0.99 * R, 0.90 * R)), ("ball", (0, 0.45 * R, -0.15 * R), (0.86 * R, 0.66 * R, 0.80 * R))]
        for i in range(9):
            x = -0.62 + 0.155 * i
            y = -math.sqrt(max(0, 1.0 - 0.9 * x * x))
            q = [(0.45 * x, -0.10, 0.98), (0.80 * x, 0.62 * y - 0.05, 0.80 - 0.16 * x * x), (x, 0.97 * y, 0.46 + 0.04 * (i % 2) - 0.10 * x * x)]
            q = [K.V(v) * R for v in q]
            pt += [("caps", q[0], q[1], 0.12 * R, 0.13 * R), ("caps", q[1], q[2], 0.13 * R, 0.07 * R)]
        for k in (-1, 1):
            pt.append(("caps", (k * 0.90 * R, -0.18 * R, 0.55 * R), (k * 0.97 * R, -0.10 * R, 0.0), 0.15 * R, 0.07 * R))
        self._hairmesh(pt, R, lambda v: v.y < -0.42 * R and v.z < 0.34 * R or v.z < -0.75 * R)

    def dress(self):
        R = self.c["R"]
        hm = P.hair_mat("girl_hair", self.c["hair"])
        for k in (-1, 1):
            K.clay("girl_tail", [("ball", (k * 1.12 * R, 0.22 * R, 0.30 * R), 0.20 * R), ("caps", (k * 1.20 * R, 0.22 * R, 0.26 * R), (k * 1.52 * R, 0.20 * R, -0.35 * R), 0.30 * R, 0.24 * R), ("caps", (k * 1.52 * R, 0.20 * R, -0.35 * R), (k * 1.50 * R, 0.10 * R, -0.95 * R), 0.24 * R, 0.07 * R)], hm, voxel=0.05 * R, smooth_it=3, parent=self.hroot)
            for q in (-1, 1):
                K.ball("girl_bob", 0.13 * R, (k * 1.13 * R, 0.10 * R, (0.42 + 0.10 * q) * R), K.mat("bobble", "#e8402e", 0.25, coat=0.8), self.hroot, seg=20)
        rigged(self, "girl", G.S20)

    def place(self, B, f, at, turn=0.0):
        B.put(self.rig, "location", f, at)
        B.put(self.rig, "rotation_euler", f, (0, 0, math.radians(turn)))


def bone(o, a, b, up=V((0, 0, 1))):
    d = V(b) - V(a)
    return V(a), up.rotation_difference(d), d.length


def ik(a, b, l1, l2, pole):
    """The knee of a two part leg from a to b."""
    a, b = V(a), V(b)
    d = b - a
    L = min(d.length, (l1 + l2) * 0.999)
    e = d.normalized()
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    h = math.sqrt(max(0, l1 * l1 - x * x))
    p = V(pole) - e * V(pole).dot(e)
    p = p.normalized() if p.length > 1e-5 else V((0, 0, 1))
    return a + e * x + p * h, a + e * L


class Goat:
    """The driver. pose: at (between its feet, on the floor), yaw, h (height of the hips), pitch (0 on four legs, 80 sitting up), head (pitch, yaw, roll),
    neck (metres), feet: up to 4 points (fl, fr, bl, br) or None, jaw 0..1, slide -1..1, lid (l, r), look (x, z), brow, ears (l, r), cap, tail, scarf."""

    L1, L2 = 0.27, 0.27

    def __init__(self):
        coat = K.mat("goatA", "#f6eee0", 0.95, sheen=0.9, bump=(46, 0.55))
        tan = K.mat("goatB", "#b98352", 0.95, sheen=0.7, bump=(46, 0.5))
        horn = K.mat("goatC", "#8c7a62", 0.55, bump=(30, 0.5))
        hoof = K.mat("goatD", "#3a2f2a", 0.5, coat=0.2)
        pink = K.mat("goatE", "#d98a80", 0.45, coat=0.3, sss=0.2)
        blk = K.mat("blackT", "#15151a", 0.35, coat=0.5)
        self.root = K.empty("goat", FAR)
        self.body = K.empty("goatb", (0, 0, 0), self.root)
        # the body lies along y; its back end is at the origin, the chest at -y
        K.clay("goatm", [("ball", (0, 0.00, 0.02), (0.205, 0.23, 0.215)), ("ball", (0, -0.28, 0.0), (0.225, 0.27, 0.225)), ("ball", (0, -0.52, 0.04), (0.185, 0.20, 0.215)), ("ball", (0, -0.30, -0.10), (0.18, 0.24, 0.16))], coat, voxel=0.018, smooth_it=4, parent=self.body)
        # its uniform
        navy = P.cloth_mat("goatV", "#27406e")
        self.vest = [K.clay("goatv", [("ball", (0, -0.14, 0.0), (0.232, 0.12, 0.232)), ("ball", (0, -0.28, 0.0), (0.243, 0.26, 0.243)), ("ball", (0, -0.50, 0.04), (0.205, 0.17, 0.232))], navy, voxel=0.016, smooth_it=4, parent=self.body)]
        for q in range(4):
            self.vest.append(K.ball("goatvb", (0.017, 0.017, 0.010), (0, -0.20 - 0.10 * q, -0.243 + 0.006 * q * q), K.mat("brassT", "#e0a83e", 0.18, metal=1.0), self.body, seg=14))
        self.horns = []
        self.tail = K.empty("goatt", (0, 0.20, 0.12), self.body)
        K.clay("goattm", [("caps", (0, 0, 0), (0, 0.08, 0.13), 0.052, 0.022)], coat, voxel=0.008, smooth_it=3, parent=self.tail)
        self.neck = K.empty("goatn", FAR, self.root)
        self.neck.rotation_mode = "QUATERNION"
        K.lathe("goatnm", [(0, -0.10), (0.11, -0.07), (0.142, 0.02), (0.118, 0.4), (0.092, 0.8), (0.086, 1.0), (0.05, 1.06), (0, 1.07)], (0, 0, 0), coat, self.neck, seg=28)
        self.legs = []
        for i in range(4):
            up, lo, ho = (K.empty(q, FAR, self.root) for q in ("gup", "glo", "gho"))
            up.rotation_mode = lo.rotation_mode = "QUATERNION"
            K.lathe("gupm", [(0, -0.06), (0.07, -0.05), (0.098 if i > 1 else 0.085, 0.05), (0.056, 0.80), (0.05, 1.0), (0, 1.03)], (0, 0, 0), navy if i < 2 else coat, up, seg=22)
            K.lathe("glom", [(0, -0.04), (0.045, -0.02), (0.050, 0.05), (0.038, 0.5), (0.043, 0.95), (0, 0.98)], (0, 0, 0), coat, lo, seg=20)
            for k in (-1, 1):
                K.clay("ghom", [("caps", (k * 0.022, 0.012, 0.045), (k * 0.024, -0.035, 0.022), 0.030, 0.024)], hoof, voxel=0.006, smooth_it=2, parent=ho)
            self.legs.append((up, lo, ho))
        # the head, a bit too big
        h = self.head = K.empty("goath", FAR, self.root)
        h.scale = (1.22,) * 3
        K.clay("goathm", [("ball", (0, 0, 0), (0.135, 0.145, 0.145)), ("caps", (0, -0.06, -0.02), (0, -0.225, -0.070), 0.108, 0.078), ("ball", (0, -0.235, -0.066), (0.082, 0.066, 0.062)), ("ball", (0.055, -0.09, -0.06), (0.06, 0.08, 0.06)), ("ball", (-0.055, -0.09, -0.06), (0.06, 0.08, 0.06))], coat, voxel=0.011, smooth_it=4, parent=h)
        nz = K.mat("goatN", "#8a5a54", 0.35, coat=0.5, sss=0.1)
        K.clay("goatnose", [("caps", (-0.026, -0.286, -0.036), (0.026, -0.286, -0.036), 0.017, 0.017), ("caps", (0, -0.292, -0.045), (0, -0.288, -0.078), 0.014, 0.006)], nz, voxel=0.004, smooth_it=3, parent=h)
        for k in (-1, 1):
            K.ball("goatnst", (0.013, 0.006, 0.0055), (k * 0.024, -0.302, -0.037), blk, h, seg=12, rot=(0, k * -0.55, 0))
            K.tube("goatlip", [(0, -0.296, -0.082), (k * 0.024, -0.286, -0.094), (k * 0.052, -0.252, -0.092)], 0.0035, nz, h, radii=[1, 0.9, 0.3])
        K.clay("goatpat", [("ball", (0.075, -0.035, 0.055), (0.078, 0.085, 0.090))], tan, voxel=0.010, smooth_it=3, parent=h)
        j = self.jaw = K.empty("goatj", (0, -0.07, -0.085), h)
        K.clay("goatjm", [("caps", (0, 0, 0), (0, -0.165, -0.030), 0.062, 0.050)], coat, voxel=0.010, smooth_it=3, parent=j)
        K.ball("goatj2", (0.045, 0.030, 0.012), (0, -0.165, 0.012), pink, j, seg=18)
        for x in (-0.016, 0.016):
            K.box("goattooth", (0.026, 0.012, 0.030), (x, -0.195, 0.026), K.mat("toothT", "#fbf6e6", 0.3, coat=0.4), 0.005, j)
        K.clay("goatbeard", [("caps", (0, -0.14, -0.05), (0, -0.155, -0.20), 0.042, 0.010), ("caps", (0.018, -0.13, -0.05), (0.022, -0.13, -0.16), 0.030, 0.008), ("caps", (-0.018, -0.13, -0.05), (-0.020, -0.135, -0.17), 0.030, 0.008)], coat, voxel=0.007, smooth_it=2, parent=j)
        self.ears, self.eyes, self.brows = [], [], []
        for k in (-1, 1):
            self.horns += [K.tube("ghorn", [(k * 0.050, -0.015, 0.125), (k * 0.070, 0.005, 0.215), (k * 0.100, 0.075, 0.290), (k * 0.125, 0.165, 0.300)], 0.030, horn, h, radii=[1.0, 0.88, 0.62, 0.22])]
            e = K.empty("gear", (k * 0.120, 0.015, 0.045), h)
            K.clay("gearm", [("ball", (k * 0.105, 0, -0.012), (0.105, 0.022, 0.044))], coat if k < 0 else tan, voxel=0.008, smooth_it=2, parent=e)
            K.ball("gearp", (0.080, 0.010, 0.027), (k * 0.108, -0.016, -0.012), pink, e, seg=20)
            self.ears.append((e, k))
            ey = K.empty("geye", (k * 0.072, -0.098, 0.052), h)
            ey.rotation_euler = (0, 0, k * 0.30)
            K.ball("geyeb", 0.050, (0, 0, 0), K.mat("goatEye", "#ffffff", 0.16, coat=0.8), ey, seg=30)
            g = K.empty("ggaze", (0, 0, 0), ey)
            K.lathe("giris", [(0, 0.0502), (0.018, 0.0482), (0.032, 0.0415), (0.0335, 0.038)], (0, 0, 0), K.mat("goatIris", "#e8a81e", 0.2, coat=0.8), g, seg=28, rot=(math.pi / 2, 0, 0))
            K.box("gpup", (0.036, 0.012, 0.013), (0, -0.0465, 0), blk, 0.004, g)
            K.ball("gspk", 0.0055, (-0.011, -0.0515, 0.013), K.glow("sparkm", "#ffffff", 2.0), g, seg=8)
            r_ = 0.0535
            ld = K.empty("glid", (0, 0, 0), ey)
            K.sheet("glidm", lambda u, v: (r_ * math.cos(math.pi * v), r_ * math.sin(math.pi * v) * math.cos(math.pi * u), r_ * math.sin(math.pi * v) * math.sin(math.pi * u)), 16, 14, coat if k < 0 else tan, ld, thick=0.003)
            self.eyes.append((g, ld, k))
            br = K.empty("gbrow", (k * 0.078, -0.105, 0.112), h)
            K.clay("gbrowm", [("caps", (-0.030, 0, 0), (0.030, 0, 0), 0.012, 0.011)], K.mat("goatF", "#8a5a34", 0.95, sheen=0.5), voxel=0.004, smooth_it=1, parent=br)
            self.brows.append((br, k))
        self.cap = K.empty("goatcap", (0, -0.015, 0.105), h)
        self.cap.rotation_euler = (math.radians(4), 0, math.radians(-9))
        G.capm(self.cap, "#27406e", 0.108)
        self.sc = K.empty("goatsc", FAR, self.root)
        self.sc.rotation_mode = "QUATERNION"
        K.lathe("goatscm", [(0.10, -0.05), (0.155, -0.045), (0.170, 0.0), (0.155, 0.045), (0.10, 0.05)], (0, 0, 0), P.cloth_mat("scarfT", "#d23a2a", "knit"), self.sc, seg=36)
        self.mouth = V(FAR)

    def pose(self, B, f, P_):
        vis = lambda o, on: B.put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
        if not P_:
            B.put(self.root, "location", f, FAR)
            return
        yaw, at = math.radians(P_.get("yaw", 0)), V(P_["at"])
        B.put(self.root, "location", f, at)
        B.put(self.root, "rotation_euler", f, (0, 0, yaw))
        h, pit = P_.get("h", 0.56), math.radians(P_.get("pitch", 0))
        rl = math.radians(P_.get("roll", 0))
        off = V(P_.get("off", (0, 0, 0)))
        M = Matrix.Translation(V((0, 0.24 * math.cos(pit), h)) + off) @ Matrix.Rotation(-pit, 4, "X") @ Matrix.Rotation(rl, 4, "Y")
        B.put(self.body, "location", f, M.to_translation())
        B.put(self.body, "rotation_euler", f, M.to_euler())
        B.put(self.tail, "rotation_euler", f, (0.2 * math.sin(P_.get("tail", 0) * 1.3), 0.7 * math.sin(P_.get("tail", 0)), 0))
        n0 = M @ V((0, -0.56, 0.12))
        nd = (M.to_3x3() @ V((0, -0.45, 1.0))).normalized() * (1 - math.sin(pit)) + V((0, -0.30, 1.0)).normalized() * math.sin(pit)
        hp, hy, hr = (math.radians(q) for q in P_.get("head", (0, 0, 0)))
        nl = P_.get("neck", 0.30) * 0.82
        hc = n0 + nd.normalized() * nl + V(P_.get("reach", (0, 0, 0)))
        a, q, d = bone(None, n0 - nd.normalized() * 0.04, hc + V((0, 0.03, -0.05)))
        B.put(self.neck, "location", f, a)
        B.put(self.neck, "rotation_quaternion", f, q)
        B.put(self.neck, "scale", f, (1, 1, d))
        vis(self.sc.children[0], P_.get("scarf"))
        B.put(self.sc, "location", f, a + (hc - a) * 0.42)
        B.put(self.sc, "rotation_quaternion", f, q)
        H = Matrix.Translation(hc) @ Matrix.Rotation(hy, 4, "Z") @ Matrix.Rotation(hp, 4, "X") @ Matrix.Rotation(hr, 4, "Y")
        B.put(self.head, "location", f, hc)
        B.put(self.head, "rotation_euler", f, H.to_euler())
        jw, sl = P_.get("jaw", 0.0), P_.get("slide", 0.0)
        B.put(self.jaw, "rotation_euler", f, (math.radians(24 * jw), 0, math.radians(9 * sl)))
        B.put(self.jaw, "location", f, (0.022 * sl, -0.07, -0.085 - 0.014 * jw))
        W = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
        self.mouth, self.headpos = W @ H @ (V((0, -0.27, -0.115)) * 1.22), W @ hc
        self.headm = W @ H
        for (e, k), v in zip(self.ears, P_.get("ears", (0, 0)), strict=True):
            B.put(e, "rotation_euler", f, (0, math.radians(k * (12 - 45 * v)), math.radians(k * -14)))
        ld = P_.get("lid", 0.15)
        ld = ld if isinstance(ld, tuple) else (ld, ld)
        lx, lz = P_.get("look", (0, 0))
        for (g, o, _k), v in zip(self.eyes, ld, strict=True):
            B.put(g, "rotation_euler", f, (math.radians(-26 * lz), 0, math.radians(26 * lx)))
            B.put(o, "rotation_euler", f, (math.radians(K.mix(-70, 28, v)), 0, 0))
        bw = P_.get("brow", (0, 0))
        for br, k in self.brows:
            B.put(br, "location", f, (k * 0.078, -0.105, 0.112 + 0.018 * bw[0]))
            B.put(br, "rotation_euler", f, (0, math.radians(k * bw[1] * 24), 0))
        for o in [*self.horns, *(c for e, _k in self.ears for c in e.children)]:  # not from behind, not yet
            vis(o, not P_.get("disguise"))
        for o in self.cap.children:
            vis(o, P_.get("cap", True))
        ft = P_.get("feet") or [None] * 4
        for i, (u, lo, ho) in enumerate(self.legs):
            k, fr = (1, -1)[i % 2], i < 2
            hip = M @ V((k * 0.115, -0.50 if fr else 0.02, -0.06 if fr else -0.04))
            tg = ft[i]
            tg = V((k * 0.115, hip.y + (0 if fr else 0.03), 0.045)) if tg is None else W.inverted() @ V(tg) + V((0, 0, 0.045))
            kn, en = ik(hip, tg, self.L1, self.L2, (0, 1, 0.1) if fr and pit < 0.5 else (0, -1, 0.25) if not fr or pit < 0.5 else (k * 0.7, 0.7, -0.4))
            for o, p, q_ in ((u, hip, kn), (lo, kn, en)):
                a, q, d = bone(None, p, q_)
                B.put(o, "location", f, a)
                B.put(o, "rotation_quaternion", f, q)
                B.put(o, "scale", f, (1, 1, d))
            dn = (en - kn).normalized()
            B.put(ho, "location", f, en + V((0, 0, -0.045)) if dn.z < -0.6 else en - V((0, 0, 0.03)))
            B.put(ho, "rotation_euler", f, (0, 0, 0) if dn.z < -0.6 else (math.radians(-60) if not fr else math.radians(35), 0, 0))
