"""The set and cast of "100 días solo en un faro": a lighthouse in the open sea (axis at the origin, the gallery 11 m up),
the bedroom with its round window (B), a gull, and the lantern fish that thinks the lighthouse is one of its own."""

from __future__ import annotations

import math
import random

import bpy
import numpy as np

from film3d.bunker import room as R
from film3d.isla import island as I
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P

V, FAR = K.V, R.FAR
G = 11.0  # the deck
LAMP = V((0, 0, G + 1.55))
B = V((200, 0, 6))
WIN, WR = B + V((0.42, 2.25, 2.00)), 0.62
YOU = {**R.YOU, "top": "#f2b51f", "trousers": "#2f4a6a", "shoes": "#d8432e", "sole": "#f4e6c4", "scarf": "#d23a2a"}
OILY = K.lin("#e2574c")


def quiet(m):
    m.cycles.emission_sampling = "NONE"
    return m


class Keeper(R.Soldier):
    """You, in a yellow oilskin and a sou'wester."""

    def _hair_dad(self, R_):
        super()._hair_dad(R_)
        for o in [*self.helmet.children, self.helmet]:
            bpy.data.objects.remove(o)
        n = self.c["name"]
        e = self.helmet = K.empty(n + "_hat", (0, 0.05 * R_, 0.46 * R_), self.hroot)
        e.rotation_euler = (math.radians(-12), 0, 0)
        m = K.mat("oilhat", "#f4b81e", 0.32, coat=0.5, bump=(20, 0.2))
        K.sheet("swb", lambda u, v: ((1.02 + 0.46 * v + 0.34 * v * max(0, math.sin(2 * math.pi * u))) * math.cos(2 * math.pi * u) * R_, (1.02 + 0.46 * v + 0.42 * v * max(0, math.sin(2 * math.pi * u))) * math.sin(2 * math.pi * u) * R_, (0.06 - 0.20 * v - 0.22 * v * max(0, math.sin(2 * math.pi * u)) + 0.05 * math.sin(6 * math.pi * u) * v) * R_), 48, 6, m, e, thick=0.05 * R_)
        K.lathe("swc", [(0, 0.80), (0.35, 0.76), (0.75, 0.58), (1.00, 0.24), (1.06, 0.02), (1.02, -0.02)], (0, 0, 0), m, e, scale=R_)
        K.lathe("sws", [(1.03, 0.02), (1.09, 0.03), (1.08, 0.15), (1.02, 0.16)], (0, 0, 0), P.cloth_mat("swband", "#d23a2a", "knit"), e, scale=R_)


class Sea(I.Sea):
    """The same water, with no island in it: only the rock, and once a wave as high as the tower."""

    def set(self, t, c=(0, 0), amp=1.0, wave=None, rings=(), glow=0.0):
        x, y = self.x + c[0], self.y + c[1]
        r = np.hypot(x, y)
        z = I.sea_height(x, y, t, amp, self.gap)
        crest = np.clip((z - 0.42 * max(amp, 0.6)) / (0.35 * max(amp, 0.6)), 0, 1)
        fo = 0.50 * crest * (amp > 1.2) + 0.10 * crest
        d = r - 3.9 - 0.5 * np.sin(3 * np.arctan2(y, x) + 1)
        fo += 0.55 * np.exp(-((d / 1.3) ** 2)) * (0.75 + 0.25 * np.sin(2.4 * d - 2 * t))
        gw = 0.4 * fo
        deep = np.ones_like(z)
        for q in rings:  # x, y, radius, width, strength
            w = np.exp(-(((np.hypot(x - q[0], y - q[1]) - q[2]) / q[3]) ** 2))
            fo += q[4] * w
            gw += q[4] * w
            z += 0.10 * q[4] * w
        dx = 0
        if wave:  # where its crest is, how high
            xw, h = wave
            xw = xw + 0.7 * np.sin(y * 0.16) + 0.020 * y * y
            u = x - xw
            w = np.where(u > 0, np.exp(-((u / 3.0) ** 2)), np.exp(-((u / 7.5) ** 2))) * np.exp(-((y / 13) ** 2))
            z += h * w * (1 + 0.05 * np.sin(y * 0.7 + 2 * t))
            dx = 3.0 * w**3
            streak = 0.5 + 0.5 * np.sin(y * 2.6 + 1.3 * np.sin(y * 0.9) + 0.15 * z)
            fo += 1.0 * np.clip((w - 0.80) / 0.10, 0, 1) + (0.12 + 0.36 * streak) * np.clip(w * 1.6 - 0.25, 0, 1) * (u > -1)
            deep = 1 - 0.85 * np.clip(w, 0, 1) * (u > -2.5)
        me = self.ob.data
        me.vertices.foreach_set("co", np.stack((x + dx, y, z), -1).astype(np.float32).ravel())
        at = me.attributes
        for nm, q in (("foam", np.clip(fo, 0, 1)), ("deep", np.clip(deep, 0, 1)), ("glow", np.clip(gw, 0, 2)), ("thin", np.ones_like(z))):
            at[nm].data.foreach_set("value", q.astype(np.float32).ravel())
        me.update()
        self.nt.nodes["time"].outputs[0].default_value = 0.35 * t
        self.nt.nodes["shine"].inputs[1].default_value = glow


def heart(name, m, s=1.0, parent=None):
    """Upright, facing -y, about 2 s wide."""
    o = K.clay(name, [("ball", (-0.42, 0, 0.30), (0.52, 0.32, 0.50)), ("ball", (0.42, 0, 0.30), (0.52, 0.32, 0.50)), ("caps", (-0.40, 0, 0.12), (0, 0, -0.72), 0.40, 0.12), ("caps", (0.40, 0, 0.12), (0, 0, -0.72), 0.40, 0.12)], m, voxel=0.05, smooth_it=5, parent=parent)
    o.scale = (s, s, s)
    return o


def lamp_mat(name, colour):
    m = quiet(K.mat(name, colour, 0.25, coat=0.4))
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*K.lin(colour), 1)
    return m


def shine(B_, m, f, x):
    B_.put(m.node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', f, x)


ER = 0.27


class Fish:
    """A lantern fish of radius 1, looking along -y. pose: at, s, yaw, pitch, roll, jaw 0..1, lid 0..1 or (l, r), look (x, z),
    hearts, rod (nod, sway), light, fin (phase), wow."""

    TIP = V((0, -1.34, 1.46))
    ROD = V((0, -0.52, 0.82))

    def __init__(self, n, skin, belly, bulb, bands=None):
        self.n = n
        self.root = K.empty(n, FAR)
        m = K.mat(n + "S", skin, 0.42, coat=0.35, sss=0.06, bump=(26, 0.35))
        if bands:
            BL.stripes(m, bands[0], bands[1], 2.3, "Z", "Object", 0.5)
        else:
            self._paint(m, skin, belly)
        fin = K.mat(n + "F", bands[0] if bands else belly, 0.5, coat=0.3, sss=0.2)
        dark, tooth = K.mat("fmouth", "#5a1226", 0.6), K.mat("ftooth", "#fff6dc", 0.25, coat=0.5)
        zl = lambda a: -0.16 + 0.27 * (abs(a) / 1.3) ** 2  # the smile  # noqa: E731

        def cav(a, e):
            return K.ss(math.cos(a), 0.14, 0.34) * K.ss(zl(a) - math.sin(e), 0.0, 0.07)

        def skinp(a, e, r):
            x, y, z = r * math.sin(a) * math.cos(e), -r * math.cos(a) * math.cos(e), r * math.sin(e)
            q = 1 - 0.22 * max(0, y) ** 1.5
            return (x * q, y * 1.06, z * 0.94 * q)

        nu, nv = 84, 56
        f = lambda u, v: skinp(2 * math.pi * (u - 0.5), math.pi * (v - 0.5) * 0.998, 1 - 0.42 * cav(2 * math.pi * (u - 0.5), math.pi * (v - 0.5)))  # noqa: E731
        b = K.sheet(n + "b", f, nu, nv, m, self.root)
        b.data.materials.append(dark)
        for i, p in enumerate(b.data.polygons):
            u, v = (i % nu + 0.5) / nu, (i // nu + 0.5) / nv
            p.material_index = int(cav(2 * math.pi * (u - 0.5), math.pi * (v - 0.5)) > 0.3)
        # the jaw: a bowl on a hinge
        hz = V((0, -0.10, -0.15))
        self.jaw = K.empty(n + "j", hz, self.root)

        def bowl(u, v):
            a = 2.62 * (u - 0.5)
            return V(skinp(a, K.mix(-1.45, math.asin(zl(a)) - 0.005, v), 1.035)) - hz

        K.sheet(n + "jm", bowl, 44, 20, m, self.jaw, thick=0.07)
        K.ball(n + "tong", (0.40, 0.42, 0.10), V((0, -0.42, -0.50)) - hz, K.mat("ftong", "#ee7f8c", 0.45, coat=0.4, sss=0.2), self.jaw)
        lip = K.mat(n + "L", bands[1] if bands else "#c779b8", 0.4, coat=0.4, sss=0.1)
        for nm, r0, dz, par, o in (("u", 1.0, 0.012, self.root, V((0, 0, 0))), ("l", 1.05, 0.0, self.jaw, hz)):
            pts = []
            for i in range(25):
                a = 2.5 * (i / 24 - 0.5)
                pts.append(V(skinp(a, math.asin(zl(a)) + dz, r0)) - o)
            K.tube(n + "lip" + nm, pts, 0.042, lip, par, radii=[0.4] + [1.0] * 23 + [0.4])
        for i in range(7):  # the lower teeth stick out, like the real ones
            a = -0.93 + 0.31 * i
            h = 0.20 if i % 2 else 0.13
            p = V(skinp(a, math.asin(zl(a)), 1.055)) - hz
            K.lathe(n + "tl", [(0.052, -0.04), (0.046, 0.05), (0.026, h * 0.8), (0, h)], p, tooth, self.jaw, seg=16, rot=(0.14 * math.cos(a), 0.10 * math.sin(a), 0))
        for i in range(6):
            a = -0.78 + 0.312 * i
            h = 0.15 if i % 2 else 0.11
            K.lathe(n + "tu", [(0, -h), (0.024, -h * 0.8), (0.042, -0.04), (0.048, 0.04)], V(skinp(a, math.asin(zl(a)), 0.955)), tooth, self.root, seg=16)
        # cheeks, eyes
        for k in (-1, 1):
            K.ball(n + "ck", (0.13, 0.05, 0.085), V(skinp(k * 0.98, 0.26, 0.985)), K.mat("fcheek", "#ff7f8f", 0.6, sss=0.2), self.root, rot=(0, 0, k * 0.98), seg=20)
        self.eyes = []
        blk = K.mat("blackb", "#17151a", 0.35, coat=0.4)
        hm = K.mat("fheart", "#ff2f5e", 0.3, emit=0.5, coat=0.6)
        for k in (-1, 1):
            e = K.empty(n + "e", (k * 0.385, -0.78, 0.55), self.root)
            K.ball(n + "ew", ER, (0, 0, 0), K.mat("feyew", "#fff7d8", 0.16, coat=0.7, emit=0.22), e, seg=40)
            g = K.empty(n + "g", (0, 0, 0), e)
            pu = K.empty(n + "pu", (0, 0, 0), g)
            K.ball(n + "ei", (0.172, 0.07, 0.172), (0, -0.215, 0), K.mat("firis", "#f59a1c", 0.3, coat=0.5, emit=0.18), pu, seg=32)
            K.ball(n + "ep", (0.118, 0.05, 0.122), (0, -0.252, 0), blk, pu, seg=28)
            for sx, sz, r_ in ((-0.045, 0.055, 0.034), (0.04, -0.05, 0.016)):
                K.ball(n + "es", r_, (sx, -0.292, sz), K.glow("sparkm", "#ffffff", 2.0), pu, seg=12)
            hh = K.empty(n + "hh", (0, -0.265, 0.01), g)
            heart(n + "hh", hm, 0.165, hh)
            ld = K.empty(n + "ld", (0, 0, 0), e)
            q = ER * 1.075
            K.sheet(n + "ldm", lambda u, v, q=q: (q * math.cos(math.pi * v), q * math.sin(math.pi * v) * math.cos(math.pi * u), q * math.sin(math.pi * v) * math.sin(math.pi * u)), 20, 18, lip if bands else m, ld, thick=0.012)
            self.eyes.append((e, g, pu, hh, ld, k))
        # fins
        self.fins = []
        for k in (-1, 1):
            e = K.empty(n + "fn", (k * 0.93, 0.18, -0.12), self.root)
            K.sheet(n + "fm", lambda u, v, k=k: (k * (0.02 + 0.52 * v * (1 - 0.16 * math.cos(10 * math.pi * (u - 0.5)) * v)), 0.24 * v, (u - 0.5) * (0.20 + 0.62 * v)), 24, 8, fin, e, thick=0.03)
            self.fins.append((e, k))
        self.tail = K.empty(n + "ta", (0, 0.98, 0.05), self.root)
        K.sheet(n + "tam", lambda u, v: (0.02 * math.sin(9 * u), 0.62 * v * (1 + 0.55 * abs(2 * u - 1) ** 1.6), (u - 0.5) * (0.24 + 1.15 * v)), 24, 8, fin, self.tail, thick=0.04)
        for i in range(5):
            K.tube(n + "sp", [(0, -0.18 + 0.24 * i, 0.86 - 0.05 * i * i * 0.35), (0, -0.05 + 0.27 * i, 1.10 - 0.05 * i * i * 0.45)], 0.055, fin, self.root, radii=[1.5, 0.5])
        # the rod and its lantern
        self.rod = K.empty(n + "ro", self.ROD, self.root)
        o = self.ROD
        K.tube(n + "rm", [V(q) - o for q in ((0, -0.50, 0.78), (0, -0.52, 1.10), (0, -0.70, 1.52), (0, -1.08, 1.78), (0, -1.34, 1.62), tuple(self.TIP + V((0, 0, 0.10))))], 0.036, m if not bands else lip, self.rod, radii=[1.7, 1.2, 1, 0.9, 0.85, 0.8])
        self.bulb = lamp_mat(n + "bulb", bulb)
        K.ball(n + "bu", (0.155, 0.155, 0.175), self.TIP - o, self.bulb, self.rod, seg=32)
        K.lathe(n + "bc", [(0.035, 0.20), (0.10, 0.17), (0.115, 0.11), (0.10, 0.10)], self.TIP - o, fin, self.rod, seg=24)

    def _paint(self, m, skin, belly):
        nt = m.node_tree
        b, N, ln = nt.nodes["Principled BSDF"], nt.nodes.new, nt.links.new
        tc, sp, mr, nz, r2, m1, m2 = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMapRange"), N("ShaderNodeTexVoronoi"), N("ShaderNodeMapRange"), N("ShaderNodeMix"), N("ShaderNodeMix")
        ln(tc.outputs["Object"], sp.inputs[0])
        ln(sp.outputs["Z"], mr.inputs["Value"])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.55, 0.10
        nz.inputs["Scale"].default_value = 3.6
        ln(tc.outputs["Object"], nz.inputs["Vector"])
        r2.inputs["From Min"].default_value, r2.inputs["From Max"].default_value = 0.20, 0.25
        ln(nz.outputs["Distance"], r2.inputs["Value"])
        m1.data_type = m2.data_type = "RGBA"
        c = K.lin(skin)
        m1.inputs["A"].default_value, m1.inputs["B"].default_value = (min(1, c[0] * 1.9), min(1, c[1] * 1.9), min(1, c[2] * 1.5), 1), (*c, 1)
        ln(r2.outputs[0], m1.inputs["Factor"])
        m2.inputs["A"].default_value = (*K.lin(belly), 1)
        ln(mr.outputs[0], m2.inputs["Factor"])
        ln(m1.outputs["Result"], m2.inputs["B"])
        ln(m2.outputs["Result"], b.inputs["Base Color"])

    def pose(self, B_, f, q):
        q = q or {}
        at, s = V(q.get("at", FAR)), q.get("s", 1.0)
        rot = tuple(math.radians(q.get(k, 0)) for k in ("pitch", "roll", "yaw"))
        B_.put(self.root, "location", f, at)
        B_.put(self.root, "rotation_euler", f, rot)
        w = q.get("sq", 0)
        B_.put(self.root, "scale", f, (s * (1 - 0.5 * w), s * (1 - 0.5 * w), s * (1 + w)))
        B_.put(self.jaw, "rotation_euler", f, (math.radians(34 * q.get("jaw", 0)), 0, 0))
        lids = q.get("lid", 0.12)
        for i, (_e, g, pu, hh, ld, k) in enumerate(self.eyes):
            lx, lz = q.get("look", (0, 0))
            B_.put(g, "rotation_euler", f, (math.radians(-30 * lz), 0, math.radians(36 * lx)))
            h = q.get("hearts", 0)
            B_.put(pu, "scale", f, (max(0.01, 1 - h),) * 3)
            B_.put(hh, "scale", f, (max(0.01, h),) * 3)
            x = lids[i] if isinstance(lids, tuple) else lids
            B_.put(ld, "rotation_euler", f, (math.radians(K.mix(-88, 74, x)), math.radians(k * q.get("brow", 0) * 16), 0))
        ph = q.get("fin", 0)
        for e, k in self.fins:
            B_.put(e, "rotation_euler", f, (0.25 * math.sin(ph), k * (0.35 * math.sin(ph) - q.get("finup", 0)), k * 0.35))
        B_.put(self.tail, "rotation_euler", f, (0, 0, 0.35 * math.sin(ph * 0.8 + 1)))
        nod, sway = q.get("rod", (0, 0))
        E = K.Euler((math.radians(nod), math.radians(sway), 0))
        B_.put(self.rod, "rotation_euler", f, tuple(E))
        shine(B_, self.bulb, f, q.get("light", 6.0))
        M = K.Matrix.Translation(at) @ K.Euler(rot).to_matrix().to_4x4() @ K.Matrix.Diagonal((s, s, s, 1))
        return M @ (self.ROD + E.to_matrix() @ (self.TIP - self.ROD))


def gull():
    wh, gr, ye, bk = K.mat("gullw", "#fbfaf4", 0.75, sheen=0.5), K.mat("gullg", "#8f9cab", 0.75, sheen=0.4), K.mat("gully", "#f5a81c", 0.4, coat=0.4), K.mat("blackb", "#17151a", 0.35, coat=0.4)
    e = K.empty("gull", FAR)
    K.clay("gb", [("ball", (0, 0.02, 0), (0.12, 0.23, 0.11)), ("ball", (0, -0.24, 0.10), (0.095, 0.10, 0.092)), ("caps", (0, -0.12, 0.02), (0, -0.22, 0.09), 0.09, 0.08), ("caps", (0, 0.2, 0.02), (0, 0.40, 0.03), 0.07, 0.035)], wh, voxel=0.012, smooth_it=5, parent=e)
    r = dict(root=e, wings=[], beak=[])
    for z, a in ((0.090, 0), (0.075, 1)):
        q = K.empty("gbk", (0, -0.31, z), e)
        K.lathe("gbm", [(0.034, 0), (0.028, 0.07), (0.013, 0.14), (0, 0.155)], (0, 0, 0), ye, q, seg=16, rot=(math.pi / 2, 0, 0), scale=1 - 0.2 * a)
        r["beak"].append(q)
    for k in (-1, 1):
        K.ball("ge", 0.034, (k * 0.060, -0.305, 0.135), K.mat("peyew", "#ffffff", 0.18, coat=0.6), e, seg=20)
        K.ball("gp", 0.018, (k * 0.066, -0.332, 0.137), bk, e, seg=14)
        K.box("gbr", (0.075, 0.02, 0.018), (k * 0.055, -0.325, 0.170), gr, 0.008, e, rot=(0, -k * 0.42, 0))
        K.tube("gl", [(k * 0.05, 0.10, -0.08), (k * 0.055, 0.26, -0.10)], 0.012, ye, e)
        w1 = K.empty("gw", (k * 0.08, -0.02, 0.05), e)
        w = lambda u, v, k=k: (k * 0.40 * u, (v - 0.45) * (0.26 - 0.03 * u) + 0.02 * u, 0.02 * math.sin(math.pi * v))  # noqa: E731
        K.sheet("gwm", w, 10, 6, gr, w1, thick=0.02)
        w2 = K.empty("gw2", (k * 0.40, 0.02, 0), w1)
        K.sheet("gwn", lambda u, v, k=k: (k * 0.46 * u, (v - 0.45) * (0.23 * (1 - u) + 0.025) + 0.12 * u * u, 0.02 * math.sin(math.pi * v) * (1 - u)), 10, 6, gr, w2, thick=0.018)
        K.ball("gwt", (0.09, 0.03, 0.012), (k * 0.41, 0.115, 0), bk, w2, seg=14)
        r["wings"].append((w1, w2, k))
    return r


def sandwich():
    e = K.empty("sand", FAR)
    br, fi = K.mat("breadm", "#d9963f", 0.7, bump=(30, 0.4), sss=0.1), K.mat("fishfry", "#6fa3c4", 0.35, coat=0.6)
    for z, s in ((0.040, 1), (-0.034, 0.8)):
        K.clay("brd", [("caps", (-0.14, 0, z), (0.14, 0, z), 0.056 * s, 0.056 * s)], br, voxel=0.008, smooth_it=4, parent=e).scale = (1, 1.15, 0.8)
    K.sheet("let", lambda u, v: ((u - 0.5) * 0.40, (v - 0.5) * 0.17, 0.004 + 0.012 * math.sin(u * 40) * abs(v - 0.5) * 2), 40, 6, K.mat("lett", "#6fbf3f", 0.5, sss=0.2), e, thick=0.006)
    K.clay("ff", [("ball", (0, 0, 0.006), (0.20, 0.050, 0.030)), ("caps", (0.18, 0, 0.006), (0.25, 0, 0.006), 0.018, 0.012), ("caps", (0.25, 0, 0.006), (0.31, 0, 0.055), 0.014, 0.022), ("caps", (0.25, 0, 0.006), (0.31, 0, -0.045), 0.014, 0.022)], fi, voxel=0.008, smooth_it=3, parent=e)
    for k in (-1, 1):
        K.ball("fe", 0.013, (-0.215, k * 0.028, 0.018), K.mat("peyew", "#ffffff", 0.18, coat=0.6), e, seg=12)
    return e


def tower(m, r):
    pl = BL.stripes(K.mat("plaster", "#ffffff", 0.7, bump=(60, 0.35)), "#d8342c", "#fbf4e6", 1 / 3.6, "Z", "Object", 0.5)
    dk, br, gl = m["iron"], m["gold"], quiet(K.glow("winglow", "#ffb84a", 5.0))
    prof = [(2.35, 0.4), (2.15, 1.5), (1.85, 4.0), (1.60, 7.2), (1.46, 10.0), (1.50, 10.35), (1.80, 10.62), (2.02, 10.72)]
    K.lathe("tower", prof, (0, 0, 0), pl, seg=72)
    K.lathe("deck", [(0, G - 0.28), (2.30, G - 0.28), (2.44, G - 0.22), (2.44, G - 0.04), (2.38, G), (0, G)], (0, 0, 0), K.mat("deckm", "#b9b2a4", 0.6, bump=(50, 0.4)), seg=72)
    for i in range(16):  # corbels
        a = 2 * math.pi * i / 16
        K.box("corb", (0.16, 0.55, 0.34), (1.86 * math.cos(a), 1.86 * math.sin(a), G - 0.44), K.mat("corbm", "#fbf4e6", 0.7), 0.04, rot=(0, 0, a - math.pi / 2))
    ring = lambda rr, z: [(rr * math.cos(2 * math.pi * i / 48), rr * math.sin(2 * math.pi * i / 48), z) for i in range(48)]  # noqa: E731
    for z, w in ((G + 0.98, 0.036), (G + 0.66, 0.018), (G + 0.34, 0.018)):
        K.tube("rail", ring(2.28, z), w, dk, cyclic=True, kind="POLY")
    for i in range(22):
        a = 2 * math.pi * (i + 0.5) / 22
        x, y = 2.28 * math.cos(a), 2.28 * math.sin(a)
        K.tube("post", [(x, y, G - 0.05), (x, y, G + 1.0)], 0.022, dk, kind="POLY")
        K.ball("knob", 0.042, (x, y, G + 1.03), br, seg=16)
    # the lantern room
    K.lathe("lwall", [(1.16, G), (1.16, G + 0.52), (1.22, G + 0.56), (1.22, G + 0.62), (0, G + 0.62)], (0, 0, 0), K.mat("lwall", "#d8342c", 0.45, coat=0.3), seg=60)
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12
        x, y = 1.12 * math.cos(a), 1.12 * math.sin(a)
        K.tube("mull", [(x, y, G + 0.6), (x, y, G + 2.55)], 0.026, dk, kind="POLY")
    for z in (G + 1.58,):
        K.tube("mring", [(1.12 * math.cos(2 * math.pi * i / 48), 1.12 * math.sin(2 * math.pi * i / 48), z) for i in range(48)], 0.016, dk, cyclic=True, kind="POLY")
    rf = K.mat("roofm", "#c22e2a", 0.35, coat=0.5)
    K.lathe("roof", [(1.05, G + 2.50), (1.42, G + 2.50), (1.46, G + 2.58), (1.25, G + 2.72), (0.95, G + 3.10), (0.45, G + 3.42), (0.16, G + 3.50), (0.16, G + 3.62), (0, G + 3.62)], (0, 0, 0), rf, seg=60)
    K.ball("rball", 0.21, (0, 0, G + 3.76), br, seg=24)
    K.tube("rod", [(0, 0, G + 3.9), (0, 0, G + 4.6)], 0.022, dk, kind="POLY")
    # the great lamp: stacked glass rings
    r["lampm"] = lamp_mat("biglamp", "#ffd98a")
    K.lathe("lens", [q for i in range(9) for q in ((0.30 + 0.24 * math.sin(math.pi * (i + 0.2) / 9), -0.62 + 0.138 * i), (0.36 + 0.24 * math.sin(math.pi * (i + 0.5) / 9), -0.62 + 0.138 * i + 0.07))], LAMP, r["lampm"], seg=48)
    K.lathe("lfoot", [(0, -0.95), (0.42, -0.95), (0.34, -0.7), (0.30, -0.62), (0, -0.62)], LAMP, br, seg=36)
    # windows and a door
    for z, a in ((4.6, -100), (7.6, -70), (6.1, 160)):
        rr = float(np.interp(z, [q[1] for q in prof], [q[0] for q in prof]))
        a = math.radians(a)
        e = K.empty("w", (rr * math.cos(a), rr * math.sin(a), z))
        e.rotation_euler = (0, 0, a + math.pi / 2)
        K.lathe("wg", [(0, 0.05), (0.27, 0.05), (0.27, -0.1)], (0, 0, 0), gl, e, seg=36, rot=(math.pi / 2, 0, 0))
        K.lathe("wf", [(0.26, 0.0), (0.27, 0.09), (0.36, 0.09), (0.38, 0.0)], (0, 0, 0), br, e, seg=36, rot=(math.pi / 2, 0, 0))
    K.clay("door", [("caps", (0, 0, 0.0), (0, 0, 1.2), 0.48, 0.48)], K.mat("doorm", "#2f6f8a", 0.5, coat=0.3), voxel=0.05, smooth_it=1).location = (0.0, -2.02, 1.7)
    rng = random.Random(5)
    parts = [("ball", (0, 0, 0.1), (3.0, 2.9, 1.5))]
    for i in range(26):
        a, q = rng.uniform(0, 6.283), rng.uniform(1.9, 3.7)
        s = rng.uniform(0.5, 1.15)
        parts.append(("ball", (q * math.cos(a), q * math.sin(a), rng.uniform(-0.2, 0.9) * (3.9 - q) / 2), (s, s * rng.uniform(0.7, 1.1), s * rng.uniform(0.6, 1.0)), (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0)))
    K.clay("rock", parts, K.mat("rockF", "#4c5262", 0.65, coat=0.35, bump=(26, 1.0)), voxel=0.11, smooth_it=2)


def bedroom(m, r):
    o = B
    w = WIN - o
    wm = K.mat("bedwall", "#2f6f8a", 0.75, bump=(30, 0.2))

    def wall(u, v):
        a, q = 2 * math.pi * u, K.mix(WR, 5.5, v**1.6)
        return w + V((q * math.cos(a), 0, q * math.sin(a)))

    K.sheet("bw", wall, 64, 10, wm, thick=0.30).location = o + V((0, 0.12, 0))
    ring = [w + V((WR * math.cos(2 * math.pi * i / 48), -0.06, WR * math.sin(2 * math.pi * i / 48))) for i in range(48)]
    K.tube("bwr", ring, 0.075, m["gold"], cyclic=True, kind="POLY").location = o
    for i in range(10):
        a = 2 * math.pi * i / 10
        K.ball("bolt", 0.026, o + w + V((WR * math.cos(a), -0.135, WR * math.sin(a))), m["iron"], seg=12)
    K.box("bf", (9, 7, 0.1), o + V((0, 0, -0.05)), K.scan("bwoodF", "wood_floor_deck", 1.6, fallback="#a8743f", rough=0.4), 0)
    wd = K.scan("bwoodH", "rough_wood", 1.0, tint="#d8a878", fallback="#8a5a34")
    for i in range(6):
        K.box("hb", (0.35, 0.10, 1.15 + 0.10 * math.sin(math.pi * (i + 0.5) / 6)), o + V((-1.32 + 0.36 * i, 2.06, 0.72)), wd, 0.04)
    K.box("bed", (2.3, 2.3, 0.34), o + V((-0.42, 0.95, 0.24)), wd, 0.05)
    lin = K.mat("linb", "#f6efe2", 0.8, sheen=0.4)
    K.box("mat", (2.2, 2.2, 0.30), o + V((-0.42, 0.95, 0.52)), lin, 0.12, seg=5)
    K.clay("pilb", [("ball", (0, 1.86, 0.90), (0.50, 0.16, 0.30), (0.35, 0, 0))], lin, voxel=0.03, smooth_it=5).location = o + V((-0.42, 0, 0))
    q = P.cloth_mat("quiltF", "#e0a020")
    BL.stripes(q, "#d8432e", "#f4e2b8", 9, "X", "Generated", 0.5)

    def duv(u, v):
        x, y = (u - 0.5) * 2.75, -0.40 + 1.72 * v
        z = 0.72 + 0.03 * math.sin(x * 5 + y * 2) + 0.025 * math.sin(y * 9 - x * 3)
        b = math.exp(-((x / 0.30) ** 2))
        z += b * (0.20 + 0.20 * math.exp(-(((y - 0.55) / 0.28) ** 2))) * K.ss(y, -0.35, 0.1)
        ex = max(0, abs(x) - 1.13)
        z -= ex * 1.9 + max(0, -0.18 - y) * 1.8
        return (x if abs(x) < 1.13 else math.copysign(1.13 + 0.25 * ex, x), max(y, -0.24 + 0.1 * (y + 0.4)), z)

    K.sheet("duv", duv, 60, 40, q, thick=0.05).location = o + V((-0.42, 0, 0))
    K.box("nt", (0.62, 0.50, 0.70), o + V((1.35, 1.85, 0.35)), wd, 0.04)
    c = o + V((1.35, 1.80, 0.70))
    K.lathe("cd", [(0, 0), (0.12, 0), (0.13, 0.03), (0.04, 0.03), (0.035, 0.2), (0, 0.2)], c, m["gold"], seg=28)
    K.lathe("cf", [(0, 0.20), (0.018, 0.225), (0.012, 0.27), (0, 0.31)], c, quiet(K.glow("candle", "#ffc060", 14)), seg=16)
    r["candle"] = K.point("candleL", c + V((0, -0.05, 0.32)), 0, "#ffb060", 0.05)
    # a picture of a mouse sailor? no: an anchor, ropes and a barometer
    for i, x in enumerate((-1.55, -2.1)):
        K.tube("rope", [o + V((x + 0.16 * math.cos(q_ / 3), 2.02 - 0.004 * q_, 2.35 + 0.24 * math.sin(q_ / 3) - 0.3 * i)) for q_ in range(38)], 0.024, K.mat("ropeF", "#c9a468", 0.9, bump=(80, 0.8)), kind="POLY")


def world(r):
    """A sky of two colours that can change with the hour, stars and a moon."""
    sc = bpy.context.scene
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    nt = sc.world.node_tree
    nt.nodes.clear()
    N, ln = nt.nodes.new, nt.links.new
    tc, sp, mr, mx, bg, ou, hz, zn = (N(q) for q in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeMix", "ShaderNodeBackground", "ShaderNodeOutputWorld", "ShaderNodeRGB", "ShaderNodeRGB"))
    hz.name, zn.name, bg.name = "hor", "zen", "bg"
    ln(tc.outputs["Generated"], sp.inputs[0])
    ln(sp.outputs["Z"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.02, 0.55
    mr.interpolation_type = "SMOOTHERSTEP"
    mx.data_type = "RGBA"
    ln(mr.outputs[0], mx.inputs["Factor"])
    ln(hz.outputs[0], mx.inputs["A"])
    ln(zn.outputs[0], mx.inputs["B"])
    ln(mx.outputs["Result"], bg.inputs["Color"])
    ln(bg.outputs[0], ou.inputs[0])
    r["world"] = nt
    rng = random.Random(9)
    sm = quiet(K.glow("starsF", "#ffffff", 5))
    vs, fs = [], []
    for _i in range(620):
        a, h = rng.uniform(0, 2 * math.pi), rng.uniform(0.05, 1.35)
        d = V((math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h)))
        c, s = d * 700, rng.uniform(0.5, 1.7)
        x = d.orthogonal().normalized()
        y = d.cross(x)
        n0 = len(vs)
        vs += [tuple(c + x * s), tuple(c + y * s), tuple(c - x * s), tuple(c - y * s)]
        fs += [(n0, n0 + 1, n0 + 2, n0 + 3)]
    r["stars"] = BL.mesh("starsF", vs, fs, sm, smooth=False)
    r["moon"] = K.ball("moonF", 30, FAR, quiet(K.glow("moonFm", "#fff0c8", 2.6)), seg=48)
    # clouds: soft lumps along the horizon
    cm = r["cloudm"] = quiet(K.mat("cloudF", "#8f9fc8", 1.0, sss=0.0))
    for i in range(30):
        a = 2 * math.pi * i / 30 + rng.uniform(-0.1, 0.1)
        d = rng.uniform(420, 600)
        c = V((d * math.cos(a), d * math.sin(a), rng.uniform(4, 26)))
        for _j in range(4):
            o = K.ball("cl", (rng.uniform(26, 60), rng.uniform(26, 60), rng.uniform(9, 22)), c + V((rng.uniform(-60, 60) * math.sin(a), rng.uniform(-60, 60) * math.cos(a), rng.uniform(-6, 12))), cm, seg=20)
            o.visible_shadow = False
    for o in (r["stars"], r["moon"]):
        o.visible_shadow = o.visible_diffuse = False


def build():
    r = {}
    m = {"iron": K.mat("ironF", "#23303f", 0.4, coat=0.4), "gold": K.mat("goldm", "#e3ad3c", 0.22, metal=1.0), "black": K.mat("blackb", "#17151a", 0.35, coat=0.4)}
    r["mouse"] = R.mouse(m)
    tower(m, r)
    bedroom(m, r)
    world(r)
    r["sea"] = Sea()
    dm = quiet(K.mat("dropF", "#d8f4fa", 0.06, coat=1.0, emit=0.10))
    r["drops"], r["rain"] = I.Drops("drops", dm, 1500), I.Rain()
    r["fish"] = Fish("fish", "#6a45b4", "#ffb69a", "#ffd75a")
    r["kids"] = [Fish(f"kid{i}", "#ffffff", "#ffffff", c, ("#dc3a30", "#fff6e8")) for i, c in enumerate(("#ffd75a", "#ffe07a", "#ffcf4a", "#ffdf6a"))]
    r["gull"], r["sandwich"] = gull(), sandwich()
    hm = quiet(K.mat("lovem", "#ff3f68", 0.3, emit=0.7, coat=0.6))
    r["hearts"] = [K.empty(f"love{i}", FAR) for i in range(8)]
    for e in r["hearts"]:
        heart("lv", hm, 1.0, e)
    # the hand lantern: hangs from its ring
    e = r["lantern"] = K.empty("lantern", FAR)
    r["lantm"] = lamp_mat("lantglow", "#ffc65a")
    K.lathe("lb", [(0, -0.40), (0.105, -0.40), (0.115, -0.37), (0.085, -0.34), (0, -0.34)], (0, 0, 0), m["iron"], e, seg=28)
    K.lathe("lg", [(0.070, -0.34), (0.088, -0.25), (0.070, -0.16)], (0, 0, 0), r["lantm"], e, seg=28)
    K.lathe("lt", [(0.095, -0.17), (0.090, -0.14), (0.045, -0.09), (0.04, -0.06), (0, -0.05)], (0, 0, 0), m["iron"], e, seg=28)
    K.tube("lh", [(-0.09, 0, -0.18), (-0.085, 0, -0.06), (0, 0, 0.0), (0.085, 0, -0.06), (0.09, 0, -0.18)], 0.008, m["iron"], e)
    # a starfish, the answer on the horizon, the beam
    r["star"] = K.clay("starF", [("caps", (0, 0, 0), (math.cos(i * 1.2566), math.sin(i * 1.2566), -0.05), 0.30, 0.10) for i in range(5)], K.mat("starFm", "#ff7a3a", 0.6, sss=0.2, bump=(40, 0.5)), voxel=0.06, smooth_it=3)
    r["answm"] = lamp_mat("answm", "#ffd75a")
    r["answer"] = K.ball("answer", 1.0, FAR, r["answm"], seg=24)
    r["beam"] = K.empty("beam", LAMP)
    BL.beam("bm", (0, -0.6, 0), (0, -46, 0), 0.42, 5.2, "#ffe2a0", 0.85).parent = r["beam"]
    r["beamm"] = bpy.data.materials["bm_m"]
    A = K.area
    r["lamps"] = {
        "big": K.point("bigL", LAMP, 0, "#ffd08a", 0.45),
        "lant": K.point("lantL", FAR, 0, "#ffc070", 0.07),
        "answ": K.point("answL", FAR, 0, "#ffd060", 0.6),
        "key": A("keyF", FAR, (0, 0, 0), 9.0, 0, "#9fc0ff"),
        "room": A("roomF", B + V((-1.6, -1.6, 3.4)), B + V((0, 1.4, 1.0)), 1.6, 0, "#7f9cff"),
        "char": K.point("charF", FAR, 0, "#ffd9a8", 0.12),
    }
    r["sun"] = K.link(bpy.data.objects.new("sunF", bpy.data.lights.new("sunF", "SUN")))
    r["sun"].data.angle = 0.03
    return m, r
