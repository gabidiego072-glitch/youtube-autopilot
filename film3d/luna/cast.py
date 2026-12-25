"""The cast of "100 días solo en la Luna": the astronaut (the "you" of the series), a very old robot vacuum cleaner and
the child who looks at the Moon."""

from __future__ import annotations

import math

import bpy

from film3d.bunker import room as R
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P

V, FAR = K.V, K.V((0, 0, -60))
SIDES = P.SIDES
YOU = {**R.YOU, "top": "#e9e6dc", "trousers": "#e9e6dc", "shoes": "#5d626e", "sole": "#e8792b", "belly": (0.245, 0.205), "limb": (0.088, 0.074), "legr": (0.112, 0.092), "hand": 1.55, "helmet": None, "scarf": None, "hat": None, "beard": True, "stache": False}  # fmt: skip
NIGHTKID = {**P.KID, "name": "niña", "top": "#4a6fb5", "trousers": "#4a6fb5", "hair": "#2a1c16", "skin": "#c98a62"}


def glass(name="bubble", tint="#cfe6ff"):
    """A thin glass that costs nothing: clear in the middle, a reflection towards the rim, no shadow."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = nt.nodes.new, nt.links.new
    tr, gl, mx, lw, mr, out = N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeMixShader"), N("ShaderNodeLayerWeight"), N("ShaderNodeMapRange"), N("ShaderNodeOutputMaterial")
    gl.inputs["Roughness"].default_value = 0.03
    gl.inputs["Color"].default_value = (*K.lin(tint), 1)
    lw.inputs["Blend"].default_value = 0.35
    mr.inputs["From Min"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.25, 0.035, 0.75
    ln(lw.outputs["Facing"], mr.inputs["Value"])
    ln(mr.outputs[0], mx.inputs["Fac"])
    ln(tr.outputs[0], mx.inputs[1])
    ln(gl.outputs[0], mx.inputs[2])
    ln(mx.outputs[0], out.inputs[0])
    return m


class Astronaut(P.Person):
    """A person in a space suit; the glass helmet comes off (key "helmet" of the pose)."""

    def __init__(self, cfg):
        for part, ribs, deep in (("_top", 11, 0.35), ("_tro", 15, 0.75)):  # padded cloth with soft ribs across
            m = P.cloth_mat(cfg["name"] + part, cfg["top"], "knit")
            w = next(n for n in m.node_tree.nodes if n.type == "TEX_WAVE")
            w.bands_direction, w.inputs["Scale"].default_value, w.inputs["Distortion"].default_value = "Z", ribs / 6.283 * 2, 0.6
            for n in m.node_tree.nodes:
                if n.type == "BUMP" and n.inputs["Distance"].default_value < 0.01:
                    n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = deep, 0.02
            mx = next(n for n in m.node_tree.nodes if n.type == "MIX")
            mx.inputs["A"].default_value = (*[x * 0.80 for x in K.lin(cfg["top"])], 1)
        super().__init__(cfg)

    def skin2(self):
        return K.mat("glove", "#e07a30", 0.6, sheen=0.3, bump=(30, 0.25))

    def _hair_dad(self, R_):
        c, n = self.c, self.c["name"]
        parts = [("ball", (0, 0.12 * R_, 0.24 * R_), (1.0 * R_, 0.97 * R_, 0.88 * R_))]
        for i in range(9):  # a fringe that nobody has combed
            u = i / 8
            x = -0.62 + 1.24 * u
            p = V((x * 0.9 * R_, -0.60 * R_ + 0.34 * x * x * R_, (0.90 - 0.42 * x * x) * R_))
            tip = p + V(((0.10 - 0.24 * (i % 2)) * R_, -0.10 * R_, (0.30 + 0.06 * (i % 3)) * R_))
            parts += [("caps", p, p.lerp(tip, 0.6), 0.14 * R_, 0.10 * R_), ("caps", p.lerp(tip, 0.6), tip + V((0.05 * R_, 0.14 * R_, 0.02 * R_)), 0.10 * R_, 0.02 * R_)]
        for k in (-1, 1):
            parts += [("caps", (k * 0.95 * R_, -0.02 * R_, 0.35 * R_), (k * 0.96 * R_, -0.1 * R_, -0.22 * R_), 0.11 * R_, 0.05 * R_)]
        self._hairmesh(parts, R_, lambda v: v.y < -0.45 * R_ and v.z < 0.45 * R_ or v.z < -0.15 * R_ - 0.35 * max(0, v.y))
        hm = P.hair_mat(n + "_hair", c["hair"])
        self.beards = []
        for q, (r, dz) in enumerate(((0.09, 0.0), (0.15, 0.16), (0.21, 0.40))):
            bp = []
            for i in range(15):
                a = math.radians(-98 + 14 * i)
                e = abs(math.sin(a)) ** 2.5
                p = V((0.86 * R_ * math.sin(a), (-0.13 - 0.66 * math.cos(a)) * R_, (-0.90 + 0.72 * e) * R_))
                bp += [("caps", p, p + V((0, -0.05 * R_, -(0.02 + dz * (1 - e) * (0.8 + 0.3 * (i % 2))) * R_)), r * R_, 0.6 * r * R_)]
            self.beards.append(K.clay(f"{n}_beard{q}", bp, hm, voxel=0.03 * R_, smooth_it=2, parent=self.hroot))

    def _put(self, ob, at, bone):
        ob.modifiers.clear()
        ob.data.transform(K.Matrix.Translation(at))
        self._rigid(ob, bone)

    def dress(self):
        c, n, R_ = self.c, self.c["name"], self.c["R"]
        bx, by = c["belly"]
        zn, zh = c["neck"], c["hip"]
        steel, orange, dark = K.mat("suitmetal", "#b9bec8", 0.28, metal=1.0), K.mat("suitorange", "#e8792b", 0.45, coat=0.3), K.mat("suitdark", "#3b404c", 0.5)
        white = K.mat("suitshell", "#f1efe8", 0.35, coat=0.4)
        # neck ring
        rg = self._tomesh(K.tube(n + "_ring", [(0.178 * math.cos(a), 0.012 + 0.165 * math.sin(a), zn + 0.012) for a in [i * math.pi / 12 for i in range(24)]], 0.024, steel, cyclic=True))
        self._rigid(rg, "chest")
        rg = self._tomesh(K.tube(n + "_ring2", [(0.192 * math.cos(a), 0.012 + 0.178 * math.sin(a), zn - 0.028) for a in [i * math.pi / 12 for i in range(24)]], 0.022, orange, cyclic=True))
        self._rigid(rg, "chest")
        # the box on the chest, with its three lights and a dial
        bz, y = zn - 0.235, -by * 1.12
        self._put(K.box(n + "_box", (0.215, 0.075, 0.135), (0, 0, 0), white, 0.018), (0, y, bz), "chest")
        self._put(K.box(n + "_boxf", (0.18, 0.012, 0.10), (0, 0, 0), dark, 0.008), (0, y - 0.040, bz), "chest")
        for i, col in enumerate(("#ff5a3c", "#ffd23c", "#4fe08a")):
            b = K.ball(n + "_led", 1.0, (0, 0, 0), K.glow("led" + col[1:], col, 3.0), seg=16)
            b.data.transform(K.Matrix.Diagonal((0.013, 0.008, 0.013, 1)))
            b.scale = (1, 1, 1)
            self._put(b, (-0.055 + 0.035 * i, y - 0.048, bz + 0.022), "chest")
        d = K.lathe(n + "_dial", [(0.0, 0.0), (0.024, 0.0), (0.028, 0.006), (0.0, 0.010)], (0, 0, 0), steel, seg=24)
        d.data.transform(K.Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4())
        self._put(d, (0.052, y - 0.046, bz + 0.012), "chest")
        # the backpack and two hoses
        pk = K.clay(n + "_pack", [("ball", (0, by * 1.05 + 0.10, zn - 0.24), (0.215, 0.12, 0.30)), ("caps", (-0.13, by + 0.09, zn - 0.06), (0.13, by + 0.09, zn - 0.06), 0.10, 0.10), ("caps", (-0.13, by + 0.09, zn - 0.44), (0.13, by + 0.09, zn - 0.44), 0.10, 0.10)], white, voxel=0.012, smooth_it=6)  # fmt: skip
        self._rigid(pk, "chest")
        for k in (-1, 1):
            t = K.lathe(n + "_tank", [(0, -0.17), (0.045, -0.165), (0.058, -0.13), (0.058, 0.13), (0.045, 0.165), (0.016, 0.175), (0.016, 0.20), (0, 0.20)], (0, 0, 0), orange, seg=24)
            self._put(t, (k * 0.085, by * 1.05 + 0.225, zn - 0.24), "chest")
            h = self._tomesh(K.tube(n + "_hose", [(k * 0.07, y - 0.01, bz - 0.05), (k * 0.17, y - 0.045, bz - 0.09), (k * 0.27, -0.06, bz - 0.06), (k * 0.25, by * 0.9, bz - 0.02)], 0.014, dark))
            self._rigid(h, "chest")
        # belt, straps on thighs and arms
        belt = K.sheet(n + "_belt", lambda u, v: (1.10 * bx * math.cos(2 * math.pi * u), 1.16 * by * math.sin(2 * math.pi * u), zh + 0.06 + 0.05 * (v - 0.5)), 48, 2, dark, thick=0.014)
        self._apply(belt)
        self._bind(belt, ["hips", "chest"])
        j = self.rest
        for s, _k in SIDES:
            for a, b, f, r, bone, m in (("sh", "el", 0.72, c["limb"][0] * 1.10, "ua", orange), ("el", "wr", 0.88, c["limb"][1] * 1.22, "fa", steel), ("hp", "kn", 0.55, c["legr"][0] * 1.0, "th", dark), ("kn", "an", 0.80, c["legr"][1] * 1.12, "sn", orange)):
                p, q = j[a + s], j[b + s]
                dr = (q - p).normalized()
                x = dr.orthogonal().normalized()
                w = dr.cross(x)
                o = p.lerp(q, f)
                rr = self._tomesh(K.tube(n + "_band", [o + (x * math.cos(t) + w * math.sin(t)) * r for t in [i * math.pi / 10 for i in range(20)]], 0.012, m, cyclic=True))
                self._rigid(rr, bone + s)
        # the helmet
        self.bub = K.empty(n + "_bubble", (0, 0.05 * R_, 0.10 * R_), self.hroot)
        rb = 1.56 * R_
        g = K.lathe(n + "_glass", [(rb * math.cos(math.radians(e)), rb * math.sin(math.radians(e))) for e in range(-54, 91, 6)], (0, 0, 0), glass(), self.bub, seg=64)
        g.visible_shadow = False
        K.tube(n + "_rimb", [(rb * 0.60 * math.cos(a), rb * 0.60 * math.sin(a), -0.80 * rb) for a in [i * math.pi / 16 for i in range(32)]], 0.020, steel, self.bub, cyclic=True)
        # a white band over the top with two lamps
        K.sheet(n + "_crest", lambda u, v: (0.18 * rb * (v - 0.5) * 2, 1.012 * rb * math.sin(math.radians(-32 + 150 * u)), 1.012 * rb * math.cos(math.radians(-32 + 150 * u))), 40, 4, white, self.bub, thick=0.014)
        self.lamps = []
        for k in (-1, 1):
            K.lathe(n + "_lamp", [(0, -0.035), (0.034, -0.03), (0.042, 0.0), (0.042, 0.035), (0.036, 0.036), (0.034, 0.024), (0, 0.024)], (k * 0.99 * rb, -0.18 * rb, 0.30 * rb), white, self.bub, rot=(math.pi / 2, 0, 0))
            K.lathe(n + "_lampg", [(0, 0.026), (0.034, 0.026), (0.034, 0.024), (0, 0.022)], (k * 0.99 * rb, -0.18 * rb, 0.30 * rb), K.glow("lampg", "#fff1cf", 5), self.bub, rot=(math.pi / 2, 0, 0))
        self.bubs = [o for o in bpy.data.objects if o.parent == self.bub]

    def extras(self, B, f, P_):
        on = P_.get("helmet", 1)
        for o in self.bubs:
            B.put(o, "hide_render", f, 0.0 if on else 1.0)
        for q, o in enumerate(self.beards):
            B.put(o, "hide_render", f, 0.0 if P_.get("beard", 0) == q + 1 else 1.0)


class Bot:
    """A round robot vacuum cleaner, eleven years on the Moon: two lights for eyes, two brushes, a bag full of dust and an
    electric stove on its back. Looks along -y, wheels at z = 0, 0.62 m wide.
    pose: at, yaw, pitch, roll, lid (0..1), look -1..1, up, brow, happy 0..1, spin (rad), heat 0..1, bag, s"""

    def __init__(self):
        shell = K.mat("bot_shell", "#dcd9cf", 0.42, coat=0.35, bump=(9, 0.12))
        worn, orange = K.mat("bot_grey", "#7d828d", 0.5, metal=0.4), K.mat("bot_orange", "#e2702a", 0.4, coat=0.4)
        black, rub = K.mat("bot_glass", "#0c0e13", 0.08, coat=1.0), K.mat("bot_rubber", "#26282e", 0.7)
        self.root = r = K.empty("bot", FAR)
        self.body = b = K.empty("bot_body", (0, 0, 0), r)
        K.lathe("bot_disc", [(0, 0.030), (0.24, 0.030), (0.285, 0.050), (0.300, 0.085), (0.300, 0.150), (0.285, 0.185), (0.240, 0.205), (0.17, 0.212), (0.165, 0.222), (0, 0.222)], (0, 0, 0), shell, b, seg=72)
        K.lathe("bot_bump", [(0.302, 0.070), (0.316, 0.078), (0.316, 0.105), (0.302, 0.113)], (0, 0, 0), rub, b, seg=72)
        K.lathe("bot_stripe", [(0.288, 0.183), (0.291, 0.186), (0.262, 0.202), (0.258, 0.200)], (0, 0, 0), orange, b, seg=72)
        # the visor and the eyes on it
        rv = 0.306
        K.sheet("bot_visor", lambda u, v: (rv * math.sin(math.radians(-66 + 132 * u)), -rv * math.cos(math.radians(-66 + 132 * u)), 0.150 + 0.074 * (v - 0.5) * 2 * (1 - 0.35 * abs(2 * u - 1) ** 3)), 40, 6, black, b, thick=0.012)
        K.clay("bot_brow", [("ball", (rv * 0.95 * math.sin(a), -rv * 0.95 * math.cos(a), 0.226), (0.035, 0.030, 0.014)) for a in [math.radians(-60 + 10 * i) for i in range(13)]], shell, voxel=0.008, smooth_it=5, parent=b)
        self.glowm = K.glow("bot_eye", "#7df0ff", 6.0)
        self.eyes, self.arcs = {}, {}
        for s, k in SIDES:
            e = K.empty("bot_eye" + s, (0, 0, 0.152), b)
            q = K.clay("bot_pill" + s, [("caps", (0, -rv - 0.012, -0.014), (0, -rv - 0.012, 0.014), 0.0235, 0.0235)], self.glowm, voxel=0.004, smooth_it=2, parent=e)
            q.scale = (1, 1, 1)
            a = K.tube("bot_arc" + s, [(0.032 * math.cos(w), -rv - 0.012, -0.012 + 0.032 * math.sin(w)) for w in [math.pi * i / 8 for i in range(9)]], 0.0085, self.glowm, e)
            self.eyes[s], self.arcs[s] = (e, q), a
            w = K.empty("bot_wheel", (k * 0.235, 0.05, 0.062), b)
            K.lathe("bot_tyre", [(0, -0.026), (0.052, -0.026), (0.062, -0.016), (0.062, 0.016), (0.052, 0.026), (0, 0.026)], (0, 0, 0), rub, w, rot=(0, math.pi / 2, 0))
        # brushes
        self.brush = {}
        for s, k in SIDES:
            q = K.empty("bot_brush" + s, (k * 0.215, -0.215, 0.030), b)
            K.lathe("bot_hub", [(0, -0.012), (0.030, -0.012), (0.034, 0.0), (0.020, 0.018), (0, 0.018)], (0, 0, 0), orange, q)
            for i in range(6):
                a = i * math.pi / 3
                for j in range(5):
                    c = a + (j - 2) * 0.07
                    K.tube("bot_hair", [(0.028 * math.cos(a), 0.028 * math.sin(a), 0), (0.085 * math.cos(c), 0.085 * math.sin(c), -0.006), (0.145 * math.cos(c - 0.12), 0.145 * math.sin(c - 0.12), -0.022)], 0.0032, rub, q, kind="POLY", res=2)
            self.brush[s] = q
        # the stove on its back, a button, an antenna
        self.coil = K.glow("bot_coil", "#ff6a1e", 0.02)
        K.lathe("bot_stove", [(0, 0.223), (0.125, 0.223), (0.132, 0.230), (0.125, 0.236), (0, 0.232)], (0, 0.035, 0), worn, b, seg=48)
        K.tube("bot_coilm", [((0.018 + 0.0145 * w / math.pi) * math.cos(w), 0.035 + (0.018 + 0.0145 * w / math.pi) * math.sin(w), 0.241) for w in [i * math.pi / 7 for i in range(48)]], 0.0075, self.coil, b, kind="POLY")
        K.tube("bot_ant", [(0.17, 0.17, 0.20), (0.175, 0.175, 0.33), (0.165, 0.18, 0.46)], 0.006, worn, b)
        K.ball("bot_antb", 0.018, (0.165, 0.18, 0.47), orange, b, seg=20)
        # the bag
        self.bag = K.empty("bot_bag", (0, 0.27, 0.16), b)
        cl = K.mat("bot_bagm", "#8f8371", 0.95, sheen=0.4, bump=(16, 0.6))
        K.clay("bot_bagc", [("ball", (0, 0.13, 0.03), (0.155, 0.135, 0.13)), ("ball", (0.03, 0.17, -0.02), (0.13, 0.11, 0.10)), ("caps", (0, -0.01, 0), (0, 0.06, 0.02), 0.045, 0.10)], cl, voxel=0.008, smooth_it=5, parent=self.bag)
        K.tube("bot_tie", [(0.052 * math.cos(a), 0.006, 0.052 * math.sin(a)) for a in [i * math.pi / 8 for i in range(16)]], 0.011, orange, self.bag, cyclic=True)
        tp = K.mat("bot_tape", "#c9b27e", 0.6)  # it has been mended
        for a in (0.55, -0.55):
            t = K.box("bot_tape", (0.10, 0.004, 0.026), (0.292 * math.sin(1.25), 0.302 * math.cos(1.25) * 1.0, 0.125), tp, 0.002, b, rot=(0, a, 1.25 - math.pi / 2 + math.pi / 2))
            t.rotation_euler = (0, a, math.pi / 2 - 0.32)
        self.heat = K.point("bot_heat", (0, 0.03, 0.36), 0, "#ff7a2c", 0.09, b)

    def pose(self, B, f, d):
        s = d.get("s", 1.0)
        B.put(self.root, "location", f, d["at"])
        B.put(self.root, "scale", f, (s, s, s))
        B.put(self.root, "rotation_euler", f, (0, 0, math.radians(d.get("yaw", 0))))
        B.put(self.body, "rotation_euler", f, (math.radians(d.get("pitch", 0)), math.radians(d.get("roll", 0)), 0))
        B.put(self.body, "location", f, (0, 0, d.get("lift", 0)))
        hp = d.get("happy", 0) > 0.5
        for sd, k in SIDES:
            e, q = self.eyes[sd]
            B.put(e, "rotation_euler", f, (0, 0, k * 0.235 + 0.42 * d.get("look", 0)))
            B.put(e, "location", f, (0, 0, 0.152 + 0.022 * d.get("up", 0)))
            o = 1 - 0.92 * K.clamp(d.get("lid", 0))
            wd = 1 + 0.25 * d.get("wide", 0)
            B.put(q, "scale", f, (wd, 1, o * wd))
            B.put(q, "rotation_euler", f, (0, k * math.radians(d.get("brow", 0)), 0))
            B.put(q, "hide_render", f, 1.0 if hp else 0.0)
            B.put(self.arcs[sd], "hide_render", f, 0.0 if hp else 1.0)
            B.put(self.brush[sd], "rotation_euler", f, (0, 0, k * d.get("spin", 0)))
        g = d.get("bag", 1.0)
        B.put(self.bag, "scale", f, (g, g, g))
        h = d.get("heat", 0)
        B.put(self.coil.node_tree, 'nodes["Emission"].inputs[1].default_value', f, 0.03 + 9 * h)
        B.put(self.heat.data, "energy", f, 26 * h)


_ = BL
