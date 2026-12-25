"""The cast of "100 días en una isla desierta": you, barefoot, and a hermit crab who changes house every time you look away."""

from __future__ import annotations

import math

from mathutils import Euler, Matrix

from film3d.bunker import room as R
from film3d.isla import island as G
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P

V, FAR = K.V, G.FAR
SIDES = P.SIDES
YOU = {**R.YOU, "top": "#efe9da", "trousers": "#8a6a44", "scarf": "#d23a2a", "barefoot": True, "helmet": "none"}


class Castaway(R.Soldier):
    """You without a helmet: striped shirt, a beard that grows, a hat of palm leaves. rig = (pivot, degrees about y) turns all of you."""

    def _hair_dad(self, R_):
        c, n = self.c, self.c["name"]
        P.Person._hair_dad(self, R_)
        hm = P.hair_mat(n + "_hair", c["hair"])
        self.beards = []
        bp = []
        for q in range(3):  # a shadow
            for i in range(33):
                a = math.radians(-100 + 6.25 * i)
                e = abs(math.sin(a)) ** 2.5
                bp.append(("ball", V(((0.875 - 0.035 * q) * R_ * math.sin(a), (-0.13 - (0.69 - 0.05 * q) * math.cos(a)) * R_, (-0.84 - 0.07 * q + (0.72 - 0.02 * q) * e) * R_)), 0.062 * R_))
        self.beards.append(K.clay(n + "_stubble", bp, hm, voxel=0.025 * R_, smooth_it=1, parent=self.hroot))
        for q, (r, dz) in enumerate(((0.15, 0.16), (0.21, 0.52))):
            bp = []
            for i in range(15):
                a = math.radians(-98 + 14 * i)
                e = abs(math.sin(a)) ** 2.5
                p = V((0.86 * R_ * math.sin(a), (-0.13 - 0.66 * math.cos(a)) * R_, (-0.90 + 0.72 * e) * R_))
                bp += [("caps", p, p + V((0, -0.05 * R_, -(0.02 + dz * (1 - e) * (0.8 + 0.3 * (i % 2))) * R_)), r * R_, 0.6 * r * R_)]
            self.beards.append(K.clay(f"{n}_beard{q}", bp, hm, voxel=0.03 * R_, smooth_it=2, parent=self.hroot))
        self.hpivot = K.empty(n + "_hp", (0, 0.05 * R_, 0.56 * R_), self.hroot)
        self.helmet = self.hpivot

    def _glasses(self, *_a):
        """They are at the bottom of the sea."""

    def _body(self):
        super()._body()
        import bpy

        BL.stripes(bpy.data.materials[self.c["name"] + "_top"], "#efe9da", "#2f6fa8", 9.5)

    def dress(self):
        """A rope instead of a belt, the scarf, and the hat."""
        import bpy

        m = G.mats_small()
        c, n, s = self.c, self.c["name"], self.c["R"]
        super().dress()
        for o in list(bpy.data.objects):  # nothing of the soldier's belt
            if any(o.name.startswith(n + q) for q in ("_belt", "_buckle", "_pouch", "_pk")):
                bpy.data.objects.remove(o, do_unlink=True)
        bx, by = c["belly"]
        z = c["hip"] + 0.03
        rope = K.sheet(n + "_rope", lambda u, v: ((1.05 * bx + 0.016 * math.cos(2 * math.pi * v)) * math.cos(2 * math.pi * u), (1.10 * by + 0.016 * math.cos(2 * math.pi * v)) * math.sin(2 * math.pi * u), z + 0.016 * math.sin(2 * math.pi * v)), 60, 8, m["rope"], sub=0)
        self._apply(rope)
        self._bind(rope, ["hips", "chest"])
        for k in (-1, 1):
            q = self._tomesh(K.tube(n + "_knot", [(0, 0, 0), (k * 0.03, -0.012, -0.05), (k * 0.045, -0.008, -0.13)], 0.012, m["rope"]))
            self._put(q, (0.02, -1.16 * by, z), "hips")
        h = self.hpivot
        K.lathe("hatc", [(0, 0.98), (0.30, 0.96), (0.62, 0.80), (0.92, 0.46), (1.08, 0.05), (1.12, -0.02), (1.62, -0.22), (1.90, -0.42), (1.86, -0.46), (1.58, -0.28), (1.06, -0.08), (0.9, 0.3), (0, 0.9)], (0, 0, 0), m["straw"], h, scale=s, seg=56)
        for i in range(15):  # its frayed edge
            a = i * 2 * math.pi / 15 + 0.1
            K.tube("fray", [(1.80 * s * math.cos(a), 1.80 * s * math.sin(a), -0.38 * s), (2.12 * s * math.cos(a + 0.07), 2.12 * s * math.sin(a + 0.07), (-0.52 - 0.07 * (i % 3)) * s)], 0.026 * s, m["straw"], h, radii=[1, 0.4], kind="POLY")
        K.sheet("band", lambda u, v: (1.10 * s * math.cos(2 * math.pi * u), 1.10 * s * math.sin(2 * math.pi * u), (0.02 + 0.16 * v) * s), 40, 3, P.cloth_mat("hband", "#d23a2a", "knit"), h, thick=0.02 * s, sub=0)
        self.rig = K.empty(n + "_rig")
        for o in bpy.data.objects:  # the clothes go with the bones
            if o.parent is None and o is not self.arm and any(q.type == "ARMATURE" and q.object is self.arm for q in o.modifiers):
                o.parent = self.arm
        self.arm.parent = self.hroot.parent = self.rig

    def extras(self, B, f, P_):
        for i, b in enumerate(self.beards):
            B.put(b, "hide_render", f, 0.0 if i == int(P_.get("beard", 0)) else 1.0)
        for o in self.hpivot.children:
            B.put(o, "hide_render", f, 0.0 if P_.get("hat") else 1.0)
        B.put(self.hpivot, "rotation_euler", f, (math.radians(-10 + P_.get("hatr", 0)), 0, math.radians(8)))
        p, a = P_.get("rig", ((0, 0, 0), 0))
        p, M = V(p), Matrix.Rotation(math.radians(a), 3, "Y")
        self.turn = (p, M)
        B.put(self.rig, "location", f, p - M @ p)
        B.put(self.rig, "rotation_euler", f, (0, math.radians(a), 0))


class Crab:
    """A hermit crab, 0.3 m of opinions. Looks along -y. pose: at, yaw, pitch, roll, s, hide 0..1 (inside), claws ((up, out, open) left, right),
    look (x, z), stalk (tilt of the eyes), lid 0..1 or (l, r), step (phase), brow, house: 'shell' 'boot' 'coco' 'bottle' or None, bob."""

    HOUSES = ("shell", "boot", "coco", "bottle")

    def __init__(self, m):
        red = K.mat("crabA", "#ee5426", 0.38, coat=0.45, sss=0.12, bump=(34, 0.25))
        pale, tip = K.mat("crabB", "#ffb27a", 0.45, coat=0.2, sss=0.2, bump=(30, 0.15)), K.mat("crabC", "#8a2416", 0.35, coat=0.5)
        blk = m["black"]
        self.root = K.empty("crab", FAR)
        self.body = K.empty("crabb", (0, 0, 0.085), self.root)
        K.clay("crabm", [("ball", (0, 0.01, 0), (0.088, 0.085, 0.056)), ("ball", (0, -0.045, 0.012), (0.074, 0.052, 0.048)), ("caps", (0, 0.05, 0.0), (0, 0.13, 0.02), 0.062, 0.040)], red, voxel=0.006, smooth_it=4, parent=self.body)
        K.ball("crabt", (0.066, 0.05, 0.034), (0, -0.048, -0.022), pale, self.body, seg=24)
        self.tail = K.clay("crabtail", [("ball", (0, 0.15, 0.03), (0.050, 0.06, 0.046)), ("ball", (0.02, 0.205, 0.055), (0.036, 0.045, 0.034)), ("ball", (0.045, 0.24, 0.085), (0.024, 0.028, 0.024))], pale, voxel=0.005, smooth_it=3, parent=self.body)
        self.mouth = K.empty("crabmoe", (0, -0.0975, -0.004), self.body)
        K.ball("crabmo", (0.020, 0.010, 0.010), (0, 0, 0), K.mat("crabmoM", "#5a1510", 0.5), self.mouth, seg=14)
        self.eyes = []
        for k in (-1, 1):
            st = K.empty("stalk", (k * 0.036, -0.060, 0.040), self.body)
            K.tube("stk", [(0, 0, 0), (k * 0.008, -0.004, 0.055), (k * 0.012, -0.006, 0.090)], 0.0105, red, st)
            e = K.empty("ceye", (k * 0.012, -0.006, 0.105), st)
            K.ball("cew", 0.036, (0, 0, 0), K.mat("peyew", "#ffffff", 0.18, coat=0.6), e, seg=28)
            g = K.empty("cgaze", (0, 0, 0), e)
            K.ball("cep", (0.0205, 0.010, 0.0215), (0, -0.0305, 0), blk, g, seg=22)
            K.ball("ces", 0.0058, (-0.007, -0.0395, 0.008), K.glow("sparkm", "#ffffff", 2.0), g, seg=8)
            ld = K.empty("clid", (0, 0, 0), e)
            K.sheet("clidm", lambda u, v: (0.0392 * math.cos(math.pi * v), 0.0392 * math.sin(math.pi * v) * math.cos(math.pi * u), 0.0392 * math.sin(math.pi * v) * math.sin(math.pi * u)), 16, 14, red, ld, thick=0.002)
            self.eyes.append((st, g, ld, k))
        self.claws = {}
        for s, k, q in (("L", 1, 1.05), ("R", -1, 1.40)):
            a = K.empty("cl1", (k * 0.066, -0.052, 0.004), self.body)
            K.clay("clm1", [("caps", (0, 0, 0), (0, -0.088, 0), 0.021, 0.018)], red, voxel=0.004, smooth_it=3, parent=a)
            b = K.empty("cl2", (0, -0.090, 0), a)
            K.clay("clm2", [("caps", (0, 0, 0), (0, -0.050, 0.0), 0.019, 0.022)], red, voxel=0.004, smooth_it=3, parent=b)
            c = K.empty("cl3", (0, -0.062, 0), b)
            c.scale = (q, q, q)
            K.clay("clm3", [("ball", (0, -0.045, 0.0), (0.040, 0.056, 0.030)), ("caps", (-k * 0.020, -0.075, 0), (-k * 0.012, -0.140, 0.0), 0.022, 0.008)], red, voxel=0.004, smooth_it=3, parent=c)
            K.ball("cltip", (0.011, 0.018, 0.010), (-k * 0.0125, -0.139, 0), tip, c, seg=12)
            d = K.empty("cl4", (k * 0.024, -0.070, 0), c)
            K.clay("clm4", [("caps", (0, 0, 0), (-k * 0.004, -0.062, 0), 0.018, 0.008)], red, voxel=0.004, smooth_it=3, parent=d)
            K.ball("cltip2", (0.010, 0.016, 0.009), (-k * 0.004, -0.062, 0), tip, d, seg=12)
            self.claws[s] = (a, b, d, k)
        self.legs = []
        for k in (-1, 1):
            for i in range(3):
                g = K.empty("cleg", (k * 0.066, -0.02 + 0.036 * i, -0.012), self.body)
                g.rotation_mode = "XYZ"
                an = math.radians(-24 + 30 * i)
                o = V((k * math.cos(an), math.sin(an), 0))
                K.tube("clegm", [(0, 0, 0), o * 0.070 + V((0, 0, 0.040)), o * 0.115 + V((0, 0, 0.004)), o * 0.135 + V((0, 0, -0.070))], 0.0125, red, g, radii=[1, 0.9, 0.75, 0.25])
                self.legs.append((g, k, i))
        # the houses, behind the body
        self.home = {}
        sh = self.home["shell"] = K.empty("hshell", (0, 0.10, 0.045), self.body)
        sm = BL.vary(K.mat("shellH", "#e9b98a", 0.35, coat=0.5, bump=(18, 0.2)), 0.8, 1.1, 0.02)
        dk = K.mat("shellH2", "#a9603a", 0.4, coat=0.4)
        for i in range(58):
            u = i / 57
            a = u * 4.6 * math.pi
            rr = (0.088 * (1 - u) ** 1.15 + 0.006) * (1.0 + 0.05 * math.sin(i * 2.1))
            q = 0.075 * (1 - u) ** 1.3
            K.ball("shb", (rr, rr, rr), (q * math.sin(a), 0.03 + 0.165 * u, 0.035 + q * math.cos(a) * 0.8 + 0.09 * u), dk if i % 6 > 3 else sm, sh, seg=24)
        bt = self.home["boot"] = K.empty("hboot", (0, 0.300, 0.060), self.body)
        b = G.boot(m, bt)
        b.location, b.rotation_euler = (0, 0.02, 0.0), (math.pi / 2 + 0.28, 0, 0)
        b.rotation_euler = (Euler((-0.30, 0, 0)).to_matrix() @ Matrix.Rotation(math.pi, 3, "Y") @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler()
        co = self.home["coco"] = K.empty("hcoco", (0, 0.055, 0.075), self.body)
        h = G.half(m, co)
        h.location, h.rotation_euler, h.scale = (0, 0, 0.0), (math.pi - 0.42, 0, 0), (1.12, 1.12, 1.12)
        bo = self.home["bottle"] = K.empty("hbottle", (0, 0.055, 0.030), self.body)
        g = G.bottle(m, bo)
        g.location, g.rotation_euler, g.scale = (0, 0.06, 0.012), (-0.10, 0, 0), (1.20, 1.15, 1.20)

    def pose(self, B, f, q):
        q = q or {}
        at, s = q.get("at", FAR), q.get("s", 1.75)
        hd = q.get("hide", 0.0)
        B.put(self.root, "location", f, at)
        B.put(self.root, "rotation_euler", f, tuple(math.radians(q.get(k, 0)) for k in ("pitch", "roll", "yaw")))
        B.put(self.root, "scale", f, (s, s, s))
        st = q.get("step", None)
        B.put(self.body, "location", f, (0, 0.03 * hd, 0.085 - 0.045 * hd + q.get("bob", 0) + (0.008 * abs(math.sin(st)) if st is not None else 0)))
        B.put(self.body, "rotation_euler", f, (math.radians(q.get("lean", 0)), math.radians(4 * math.sin(st) if st is not None else 0), 0))
        lids = q.get("lid", 0.12)
        for i, (sk, g, ld, k) in enumerate(self.eyes):
            tl = q.get("stalk", 0)
            B.put(sk, "rotation_euler", f, (math.radians(10 + tl + 60 * hd), math.radians(k * (6 - 10 * q.get("near", 0))), 0))
            B.put(sk, "scale", f, (1, 1, (1 - 0.55 * hd) * (1 + 0.22 * q.get("wow", 0))))
            lx, lz = q.get("look", (0, 0))
            B.put(g, "rotation_euler", f, (math.radians(-34 * lz), 0, math.radians(38 * lx)))
            w = lids[i] if isinstance(lids, tuple) else lids
            B.put(ld, "rotation_euler", f, (math.radians(K.mix(-78, 88, w)), 0, math.radians(-k * 22 * q.get("angry", 0))))
        for i, sd in enumerate(("L", "R")):
            a, b, d, k = self.claws[sd]
            up, out, op = (q.get("claws") or ((0, 0.35, 0.2), (0, 0.35, 0.2)))[i]
            up, out = K.mix(up, 0.0, hd), K.mix(out, -0.25, hd)
            B.put(a, "rotation_euler", f, (math.radians(-10 - 62 * up), 0, math.radians(k * (62 * out + 8))))
            B.put(b, "rotation_euler", f, (math.radians(-6 - 55 * up), 0, math.radians(-k * 46 * out)))
            B.put(d, "rotation_euler", f, (0, 0, math.radians(k * 52 * op)))
        for g, k, i in self.legs:
            w = (st or 0) + i * 2.1 + (math.pi if k > 0 else 0)
            m = 1 if st is not None else 0
            B.put(g, "rotation_euler", f, (0, math.radians(-k * (14 * max(0, math.sin(w)) * m + 34 * hd + q.get("legs", 0))), math.radians(k * 20 * math.cos(w) * m)))
        B.put(self.mouth, "scale", f, (1 + 0.8 * q.get("mouth", 0), 1, 0.5 + 2.2 * q.get("mouth", 0)))
        h = q.get("house", "shell")
        for nm, e in self.home.items():
            for o in _tree(e):
                B.put(o, "hide_render", f, 0.0 if nm == h else 1.0)
        B.put(self.tail, "hide_render", f, 0.0 if h in (None, "bottle") else 1.0)


def _tree(e):
    out = []
    for c in e.children:
        if c.type != "EMPTY":
            out.append(c)
        out += _tree(c)
    return out
