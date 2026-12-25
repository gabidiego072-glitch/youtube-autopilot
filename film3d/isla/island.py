"""The set of "100 días en una isla desierta": a sea made of numbers, a sand island with one palm tree, a storm, a ship...
and what is under the sand. Everything on the island stays where it is: when "the island moves", it is the sea that goes down."""

from __future__ import annotations

import math
import random

import bpy
import mathutils
import numpy as np

from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P
from film3d.submarino import sea as W
from render_engines.core import assets

V, FAR = K.V, K.V((0, 0, -80))
PALM = V((-1.55, 0.95, 0))
NSEG, SEG = 16, 0.335
SHIP = V((10.5, 58, 0))


# ---------------------------------------------------------------- the shape of the island
def shore(a):
    """How far the water is, in the direction a."""
    return 4.3 + 0.30 * np.sin(2 * a + 1.0) + 0.18 * np.sin(3 * a + 0.4)


def ground(x, y):
    """Height of the sand (arrays or numbers)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.hypot(x, y)
    q = r / shore(np.arctan2(y, x))
    z = np.where(q < 1.05, 0.74 * (1 - q * q), 0.74 * (1 - 1.05**2) - 2.3 * (q - 1.05))
    return z + (0.045 * np.sin(x * 1.7 + 0.6) * np.sin(y * 1.9) + 0.02 * np.sin(x * 4.1 + y * 2.3)) * np.clip(1.25 - q, 0, 1)


def on(x, y, dz=0.0):
    return V((x, y, float(ground(x, y)) + dz))


# ---------------------------------------------------------------- the sea
_rg = np.random.default_rng(7)
WAVES = [(ln, math.radians(-68 + a), ph) for ln, a, ph in zip((13.0, 8.7, 6.1, 4.4, 3.3, 2.5, 1.85, 1.4, 1.05, 0.8), _rg.uniform(-55, 55, 10), _rg.uniform(0, 6.28, 10), strict=True)]
WG = (0.22, 0.17, 0.12, 0.085, 0.06, 0.042, 0.028, 0.020, 0.014, 0.010)


def sea_height(x, y, t, amp=1.0, gap=None):
    """(height, crest 0..1) of the open sea; gap: size of the mesh there, to leave out the waves that do not fit."""
    z = np.zeros_like(x, dtype=float)
    for (ln, a, ph), g in zip(WAVES, WG, strict=True):
        k = 2 * math.pi / ln
        w = 1.0 if gap is None else np.clip((ln / gap - 2.2) / 3.0, 0, 1)
        s = np.sin(k * (x * math.cos(a) + y * math.sin(a)) - math.sqrt(9.8 * k) * t * 0.8 + ph)
        z += g * w * (s + 0.28 * (s * s - 0.5) * 2)
    return z * amp


def sea_at(x, y, t, amp=1.0, level=0.0):
    r = math.hypot(x, y)
    k = float(np.clip((r - 4.2) / 5.5, 0, 1))
    return level + float(sea_height(np.array(x, float), np.array(y, float), t, amp)) * (0.16 + 0.84 * k)


class Sea:
    """A round mesh, fine in the middle and very coarse at the horizon, moved to wherever the camera needs it."""

    NR, NA = 330, 380

    def __init__(self):
        i, j = np.meshgrid(np.arange(self.NR), np.arange(self.NA), indexing="ij")
        self.r = 2.6 * (np.exp(0.0187 * i) - 1) + 0.01
        a = 2 * np.pi * (j + 0.5 * (i % 2)) / self.NA
        self.x, self.y = self.r * np.cos(a), self.r * np.sin(a)
        self.gap = np.maximum(np.gradient(self.r, axis=0), self.r * 2 * np.pi / self.NA)
        me = bpy.data.meshes.new("sea")
        n = self.NA
        fs = [(p * n + q, (p + 1) * n + q, (p + 1) * n + (q + 1) % n, p * n + (q + 1) % n) for p in range(self.NR - 1) for q in range(n)]
        me.from_pydata(np.zeros((self.NR * n, 3)).tolist(), [], fs)
        K.smooth(me)
        for nm in ("foam", "deep", "glow", "thin"):
            me.attributes.new(nm, "FLOAT", "POINT")
        self.m = self.mat()
        me.materials.append(self.m)
        self.ob = K.link(bpy.data.objects.new("sea", me))
        self.ob.visible_shadow = False

    def mat(self):
        m = K.mat("seaM", "#0c5a78", 0.07, coat=0.0)
        nt = m.node_tree
        b, N, ln = nt.nodes["Principled BSDF"], nt.nodes.new, nt.links.new
        at = {q: N("ShaderNodeAttribute") for q in ("foam", "deep", "glow", "thin")}
        for q, o in at.items():
            o.attribute_name = q
        geo, nz, nb, bp = N("ShaderNodeNewGeometry"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise"), N("ShaderNodeBump")
        tm = N("ShaderNodeValue")
        tm.name = "time"
        rp = N("ShaderNodeValToRGB")
        e = rp.color_ramp.elements
        e[0].position, e[0].color = 0.0, (*K.lin("#9fe8d4"), 1)
        e[1].position, e[1].color = 1.0, (*K.lin("#06466f"), 1)
        for p, c in ((0.16, "#35c9c6"), (0.42, "#109bbd"), (0.72, "#0a6a99")):
            q = rp.color_ramp.elements.new(p)
            q.color = (*K.lin(c), 1)
        ln(at["deep"].outputs["Fac"], rp.inputs[0])
        nz.noise_dimensions = nb.noise_dimensions = "4D"
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Roughness"].default_value = 2.3, 6, 0.62
        nb.inputs["Scale"].default_value, nb.inputs["Detail"].default_value = 3.1, 4
        for q in (nz, nb):
            ln(geo.outputs["Position"], q.inputs["Vector"])
            ln(tm.outputs[0], q.inputs["W"])
        fm, mr = N("ShaderNodeMath"), N("ShaderNodeMapRange")  # foam eats the noise: lace at the edges, white where thick
        fm.operation = "ADD"
        ln(at["foam"].outputs["Fac"], fm.inputs[0])
        ln(nz.outputs["Fac"], fm.inputs[1])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.92, 1.12
        ln(fm.outputs[0], mr.inputs["Value"])
        mx = N("ShaderNodeMix")
        mx.data_type = "RGBA"
        ln(mr.outputs[0], mx.inputs["Factor"])
        ln(rp.outputs[0], mx.inputs["A"])
        mx.inputs["B"].default_value = (0.90, 0.96, 0.98, 1)
        ln(mx.outputs["Result"], b.inputs["Base Color"])
        ro = N("ShaderNodeMapRange")
        ro.inputs["To Min"].default_value, ro.inputs["To Max"].default_value = 0.07, 0.75
        ln(mr.outputs[0], ro.inputs["Value"])
        ln(ro.outputs[0], b.inputs["Roughness"])
        al = N("ShaderNodeMath")
        al.operation = "MAXIMUM"
        ln(at["thin"].outputs["Fac"], al.inputs[0])
        ln(mr.outputs[0], al.inputs[1])
        ln(al.outputs[0], b.inputs["Alpha"])
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.30, 0.10
        ln(nb.outputs["Fac"], bp.inputs["Height"])
        ln(bp.outputs["Normal"], b.inputs["Normal"])
        gl, gm = N("ShaderNodeMath"), N("ShaderNodeMath")  # the sea that lights up at night
        gl.operation = gm.operation = "MULTIPLY"
        gm.name, gm.inputs[1].default_value = "shine", 0.0
        ln(at["glow"].outputs["Fac"], gl.inputs[0])
        ln(nz.outputs["Fac"], gl.inputs[1])
        ln(gl.outputs[0], gm.inputs[0])
        b.inputs["Emission Color"].default_value = (*K.lin("#22d8ff"), 1)
        ln(gm.outputs[0], b.inputs["Emission Strength"])
        m.cycles.emission_sampling = "NONE"
        self.nt = nt
        return m

    def set(self, t, c=(0, 0), amp=1.0, level=0.0, foam=(), glow=0.0, dry=0.0):
        x, y = self.x + c[0], self.y + c[1]
        r = np.hypot(x, y)
        a = np.arctan2(y, x)
        sh = shore(a) + 4.6 * np.clip(-level / 1.5, 0, 1)  # with the sea low the water meets the shell further away
        d = r - sh
        k = np.clip((d + 0.1) / 5.5, 0, 1)
        z = sea_height(x, y, t, amp, self.gap) * (0.16 + 0.84 * k)
        near = np.exp(-((np.clip(d, 0, None) / 3.4) ** 2)) * np.clip(1.2 - self.gap / 0.5, 0, 1)
        ph = 2.6 * d + 1.55 * t + 0.6 * np.sin(3 * a + 0.4 * t)
        roll = np.clip(np.sin(ph), 0, 1) ** 3
        z += near * 0.075 * roll * min(amp, 1.5) + near * 0.035 * math.sin(1.55 * t)
        bed = ground(x, y) if level > -0.05 else np.where(r < 9, shell_z(r), -9.0)
        depth = z + level - bed
        fo = 0.62 * near * roll ** 1.5 + 0.60 * np.exp(-((depth - 0.03) / 0.07) ** 2) * (r < 11)
        crest = np.clip((z - 0.42 * max(amp, 0.6)) / (0.35 * max(amp, 0.6)), 0, 1)
        fo += 0.42 * crest * (amp > 1.3) + 0.10 * crest
        gw = 0.9 * near * roll + 0.35 * np.exp(-((depth - 0.05) / 0.12) ** 2) * (r < 11) + 0.55 * np.clip((z - 0.18 * amp) / (0.30 * amp), 0, 1) ** 2 * np.exp(-r / 26)
        for q in foam:
            if q[0] == "ring":  # x, y, radius, width, strength
                w = np.exp(-(((np.hypot(x - q[1], y - q[2]) - q[3]) / q[4]) ** 2))
                fo += q[5] * w
                gw += 1.4 * q[5] * w
                z += 0.07 * q[5] * w
            else:  # a wake: from (x0, y0) to (x1, y1), width at both ends, strength at both ends
                _n, x0, y0, x1, y1, w0, w1, g0, g1 = q
                ex, ey = x1 - x0, y1 - y0
                L = math.hypot(ex, ey) + 1e-6
                s = ((x - x0) * ex + (y - y0) * ey) / (L * L)
                e = np.abs((x - x0) * ey - (y - y0) * ex) / L
                sc = np.clip(s, 0, 1)
                w = np.exp(-((e / (w0 + (w1 - w0) * sc)) ** 2)) * np.clip((s + 0.02) / 0.02, 0, 1) * np.clip((1 - s) / 0.15, 0, 1)
                fo += (g0 + (g1 - g0) * sc) * w
                z += 0.05 * w * np.sin(sc * 40 - 9 * t) * (1 - sc)
        me = self.ob.data
        me.vertices.foreach_set("co", np.stack((x, y, z + level), -1).astype(np.float32).ravel())
        at = me.attributes
        at["foam"].data.foreach_set("value", np.clip(fo, 0, 1).astype(np.float32).ravel())
        at["deep"].data.foreach_set("value", np.clip((d - 0.1) / 11 + 0.10 * np.sin(x * 0.31) * np.sin(y * 0.27) * np.clip(d / 6, 0, 1), 0, 1).astype(np.float32).ravel())
        at["glow"].data.foreach_set("value", np.clip(gw, 0, 2).astype(np.float32).ravel())
        at["thin"].data.foreach_set("value", np.clip(0.22 + depth / 0.75, 0.22, 1).astype(np.float32).ravel())
        me.update()
        self.nt.nodes["time"].outputs[0].default_value = 0.35 * t
        self.nt.nodes["shine"].inputs[1].default_value = glow


# ---------------------------------------------------------------- under the sand
def shell_z(r):
    return 0.86 - 0.050 * np.asarray(r, float) ** 2


def shell(m):
    """A dome of plates: ten big ones, and a rim of twenty-two."""
    na, nr = 440, 96
    j, i = np.meshgrid(np.arange(na), np.arange(nr + 1))
    a, r = 2 * np.pi * j / na, 2.2 + 6.4 * i / nr
    z = shell_z(r)
    inn = r < 6.55
    fr = np.where(inn, (r - 2.2) / 4.35, (r - 6.55) / 2.05)
    n = np.where(inn, 10, 22)
    fa = (a / (2 * np.pi) * n + np.where(inn, 0.0, 0.25)) % 1
    e = np.maximum(np.abs(2 * fa - 1) ** 7, np.abs(2 * fr - 1) ** np.where(inn, 9, 5))
    z = z + np.where(inn, 0.26, 0.15) * (1 - e) + 0.025 * np.sin(18 * np.maximum(np.abs(2 * fa - 1), np.abs(2 * fr - 1))) * (e < 0.6)
    z = np.where(r > 8.2, z - 1.5 * (r - 8.2), z)
    vs = np.stack((r * np.cos(a), r * np.sin(a), z), -1).reshape(-1, 3)
    fs, mi = [], []
    for p in range(nr):
        for q in range(na):
            q2 = (q + 1) % na
            fs.append((p * na + q, (p + 1) * na + q, (p + 1) * na + q2, p * na + q2))
            mi.append(1 if e[p, q] > 0.72 else 0 if inn[p, q] else 2)
    return BL.mesh("shell", vs.tolist(), fs, m, mi=mi)


class Turtle:
    """What the island is. pose: rise 0..1 (the head out of the water), yaw, pitch, turn, lid 0..1, smile 0..1, look (x, z), flip."""

    BASE = V((-1.6, -7.2, -1.9))

    def __init__(self):
        skin = BL.vary(K.scan("tskin", "brown_leather", 1.6, tint="#b9d67c", fallback="#7f9a4a", rough=0.5), 0.75, 1.12, 0.03)
        pale = K.mat("tpale", "#e3dca0", 0.5, sss=0.2, bump=(6, 0.5))
        self.root = K.empty("turtle", FAR)
        h = self.root
        K.clay("thead", [("ball", (0, 0.15, 0.10), (1.22, 1.45, 1.12)), ("ball", (0, -0.95, -0.02), (0.98, 0.92, 0.80)), ("ball", (0, -1.55, -0.12), (0.60, 0.50, 0.52)), ("caps", (0, -1.70, -0.10), (0, -1.98, -0.50), 0.30, 0.12), ("ball", (0.72, -0.62, 0.52), (0.52, 0.55, 0.50)), ("ball", (-0.72, -0.62, 0.52), (0.52, 0.55, 0.50)), ("ball", (0.72, -0.9, -0.28), (0.45, 0.55, 0.34)), ("ball", (-0.72, -0.9, -0.28), (0.45, 0.55, 0.34))], skin, voxel=0.045, smooth_it=5, parent=h)
        self.jaw = K.empty("tjaw", (0, -0.2, -0.45), h)
        K.clay("tjawm", [("ball", (0, -0.55, -0.12), (0.88, 0.95, 0.38)), ("ball", (0, -1.18, -0.06), (0.62, 0.50, 0.28))], pale, voxel=0.04, smooth_it=5, parent=self.jaw)
        dark = K.mat("tdark", "#3b4a22", 0.6)
        for k in (-1, 1):  # nostrils, freckles, the corner of a smile
            K.ball("tnos", (0.055, 0.05, 0.035), (k * 0.17, -2.02, 0.10), dark, h, seg=16)
            for x, y, z, s in ((0.55, -1.30, 0.40, 0.10), (0.30, -1.18, 0.62, 0.08), (0.75, 0.2, 0.92, 0.20), (0.35, 0.0, 1.14, 0.17), (1.10, 0.35, 0.50, 0.17), (0.95, -0.15, 0.95, 0.12)):
                K.ball("tfrk", (s, s, s * 0.45), (k * x, y, z), dark, h, seg=16, rot=(0.3, k * 0.6, 0))
        self.smile = []
        for k in (-1, 1):
            q = K.empty("tsm", (k * 1.02, -0.72, -0.42), h)
            K.tube("tsmm", [(0, -0.42, -0.04), (k * 0.10, -0.10, 0.0), (k * 0.10, 0.16, 0.14)], 0.045, dark, q)
            self.smile.append((q, k))
        self.eyes, self.lids = [], []
        iris, pup = K.mat("tiris", "#c8862a", 0.18, coat=1.0, bump=(9, 0.2)), K.mat("tpup", "#0e0c10", 0.08, coat=1.0)
        lidm = K.mat("tlid", "#98b45e", 0.55, bump=(9, 0.4))
        for k in (-1, 1):
            e = K.empty("teye", (k * 0.88, -0.82, 0.58), h)
            e.rotation_euler = (0, 0, k * 0.55)
            K.ball("tew", 0.43, (0, 0, 0), K.mat("tewm", "#f8f4e6", 0.12, coat=1.0), e, seg=48)
            g = K.empty("tgaze", (0, 0, 0), e)
            K.ball("tei", (0.275, 0.07, 0.275), (0, -0.385, 0), iris, g, seg=40)
            K.ball("tep", (0.165, 0.05, 0.175), (0, -0.425, 0), pup, g, seg=32)
            for x, z, s in ((-0.075, 0.085, 0.055), (0.07, -0.07, 0.025)):
                K.ball("tes", s, (x, -0.465, z), K.glow("tesm", "#ffffff", 1.6), g, seg=12)
            self.eyes.append((g, k))
            for up in (1, -1):
                ld = K.empty("tlide", (0, 0, 0), e)
                K.sheet("tlidm", lambda u, v, up=up: (0.462 * math.cos(math.pi * v), 0.462 * math.sin(math.pi * v) * math.cos(math.pi * u), up * 0.462 * math.sin(math.pi * v) * math.sin(math.pi * u)), 28, 20, lidm, ld, thick=0.02)
                self.lids.append((ld, up))
        self.neck = [K.clay("tneck", [("ball", (0, 0, 0), (1.12, 0.62, 1.08)), ("ball", (0, 0.22, 0), (1.18, 0.30, 1.14))], skin, voxel=0.06, smooth_it=4) for _ in range(9)]
        self.flip = []
        for k in (-1, 1):
            q = K.empty("tflip", (k * 6.6, -5.0, -1.9))
            K.clay("tflipm", [("caps", (0, 0, 0), (k * 2.2, -0.9, 0), 0.75, 0.62), ("caps", (k * 2.2, -0.9, 0), (k * 4.6, 0.2, 0), 0.62, 0.16)], skin, voxel=0.07, smooth_it=5, parent=q).scale = (1, 1, 0.34)
            self.flip.append((q, k))

    def pose(self, B, f, q):
        if not q:
            for o in (self.root, *self.neck, *[a for a, _ in self.flip]):
                B.put(o, "location", f, FAR)
            return
        c, yaw = V(q["at"]), math.radians(q.get("yaw", 0))
        B.put(self.root, "location", f, c)
        B.put(self.root, "rotation_euler", f, (math.radians(q.get("pitch", 0)), math.radians(q.get("tilt", 0)), yaw))
        back = c + V((-math.sin(yaw) * 0.9, math.cos(yaw) * 0.9, -0.35))
        a, b2 = self.BASE, back + V((-math.sin(yaw) * 1.4, math.cos(yaw) * 1.4, -1.0))
        for i, o in enumerate(self.neck):
            u = i / (len(self.neck) - 1)
            p = a * (1 - u) ** 2 + b2 * (2 * u * (1 - u)) + back * u * u
            d = ((b2 - a) * (1 - u) + (back - b2) * u).normalized()
            B.put(o, "location", f, p)
            B.put(o, "rotation_euler", f, (-d).to_track_quat("Y", "Z").to_euler())
            s = 1.16 - 0.18 * u
            B.put(o, "scale", f, (s, s, s))
        for (g, k) in self.eyes:
            lx, lz = q.get("look", (0, 0))
            B.put(g, "rotation_euler", f, (math.radians(-24 * lz), 0, math.radians(26 * lx - k * 12)))
        ll = q.get("lid", 0.15)
        for i, (ld, up) in enumerate(self.lids):
            w = ll[i // 2] if isinstance(ll, tuple) else ll
            B.put(ld, "rotation_euler", f, (up * math.radians(K.mix(-62, 6, w)), 0, 0))
        s = q.get("smile", 0.5)
        B.put(self.jaw, "rotation_euler", f, (math.radians(3 + 13 * q.get("mouth", 0)), 0, 0))
        for g, _k in self.smile:
            B.put(g, "rotation_euler", f, (math.radians(-26 * s), 0, 0))
        for g, k in self.flip:
            fl = q.get("flip", 0)
            B.put(g, "location", f, (k * 6.6, -5.0, -1.8 + 0.3 * fl))
            B.put(g, "rotation_euler", f, (0, -k * math.radians(10 + 26 * fl), 0))


# ---------------------------------------------------------------- the palm tree
def bend(w):
    """Angles (degrees from the vertical, towards +x) of the pieces of the trunk for a wind w (0..1)."""
    a0, k = K.mix(-17, 6, w), K.mix(2.1, 4.9, w)
    return [a0 + k * i for i in range(NSEG + 1)]


def trunk(w, q):
    """Where the trunk is at q (0..1) of its length."""
    p, a = V(on(PALM.x, PALM.y, -0.12)), bend(w)
    n = q * NSEG
    for i in range(NSEG):
        u = min(1.0, max(0.0, n - i))
        r = math.radians(a[i])
        p = p + V((math.sin(r), 0, math.cos(r))) * SEG * u
    return p


class Palm:
    def __init__(self, m):
        self.root = K.empty("palm", on(PALM.x, PALM.y, -0.12))
        self.seg, par = [], self.root
        for i in range(NSEG):
            e = K.empty("pseg", (0, 0, 0 if i == 0 else SEG), par)
            r = K.mix(0.185, 0.105, i / NSEG) * (1.25 if i == 0 else 1)
            K.lathe("pring", [(r * 0.90, -0.05), (r * 0.94, 0.10), (r * 1.02, SEG * 0.72), (r * 1.17, SEG * 0.93), (r * 1.10, SEG + 0.015), (r * 0.7, SEG + 0.02)], (0, 0, 0), m["trunk"], e, seg=26)
            self.seg.append(e)
            par = e
        self.top = K.empty("crown", (0, 0, SEG), par)
        K.clay("heart", [("ball", (0, 0, 0.05), (0.15, 0.15, 0.20))], m["trunk"], voxel=0.02, smooth_it=3, parent=self.top)
        lf = leaf(m["leaf"])
        self.leaves = []
        rng = random.Random(3)
        for i in range(13):
            o = K.link(bpy.data.objects.new("frond", lf), self.top)
            o.location = (0, 0, 0.14)
            o.rotation_mode = "QUATERNION"
            s = rng.uniform(0.88, 1.08) * (1 if i < 9 else 0.80)
            o.scale = (s, s, s)
            self.leaves.append((o, i * 2.399 + 0.3, rng.uniform(-6, 12) if i < 9 else rng.uniform(26, 44), rng.uniform(0, 6)))
        self.nuts = []
        for i in range(3):
            a = i * 2.1 + 3.6
            self.nuts.append((nut(m, self.top), V((0.17 * math.cos(a), 0.17 * math.sin(a), -0.09))))
        self.q = {}

    def pose(self, B, f, t, w=0.0, shake=0.0, nuts=()):
        a = bend(w)
        s = 2.4 * w * math.sin(t * 9) + shake * 5 * math.sin(t * 31)
        for i, e in enumerate(self.seg):
            d = a[i] - (a[i - 1] if i else 0)
            B.put(e, "rotation_euler", f, (math.radians(0.5 * shake * math.sin(t * 27 + i) + 0.12 * math.sin(t * 0.9)), math.radians(d + s / NSEG + 0.10 * math.sin(t * 1.1)), 0))
        top = mathutils.Matrix.Rotation(math.radians(a[-2] + s), 3, "Y")
        for i, (o, az, el, ph) in enumerate(self.leaves):
            fl = (0.6 + 7 * w) * math.sin(t * (1.5 + 15 * w) + ph) + 6 * shake * math.sin(t * 33 + ph)
            e = mathutils.Euler((math.radians(0.6 * fl), math.radians(-el + fl), az), "XYZ").to_matrix()
            if w > 0.01:  # everything streams with the wind
                u = mathutils.Euler((math.radians(30 * math.sin(ph) + 2 * fl), math.radians(-24 * math.sin(ph * 1.7) + fl), math.radians(26 * math.sin(ph * 2.3 + 1) + fl)), "XYZ").to_matrix()
                wq = (top.transposed() @ u).to_quaternion()
                e = e.to_quaternion().slerp(wq, min(1, w * 1.2)).to_matrix()
            q = e.to_quaternion()
            if i in self.q and self.q[i].dot(q) < 0:
                q.negate()
            self.q[i] = q
            B.put(o, "rotation_quaternion", f, q)
        for i, (o, p) in enumerate(self.nuts):
            B.put(o, "location", f, FAR if i in nuts else p)


def leaf(mat):
    vs, fs = [], []
    n = 30

    def spine(s):
        return V((2.25 * s - 0.35 * s * s, 0, 0.62 * s - 1.45 * s * s))

    for i in range(24):  # the rib
        c, r = spine(i / 23), 0.024 * (1 - 0.85 * i / 23)
        for a in range(5):
            vs.append((c.x, r * math.cos(a * 1.2566), c.z + r * math.sin(a * 1.2566)))
    for i in range(23):
        for a in range(5):
            fs.append((i * 5 + a, i * 5 + (a + 1) % 5, i * 5 + 5 + (a + 1) % 5, i * 5 + 5 + a))
    rng = random.Random(1)
    for k in (-1, 1):
        for i in range(n):
            s = 0.10 + 0.90 * i / (n - 1)
            c, d = spine(s), (spine(min(1.02, s + 0.01)) - spine(s - 0.01)).normalized()
            L = 0.78 * math.sin(math.pi * (0.12 + 0.80 * s)) ** 0.7 * rng.uniform(0.92, 1.06)
            fw = K.mix(0.35, 1.5, s)
            o = (d * fw + V((0, k, 0.10))).normalized()
            w = d * 0.040
            n0 = len(vs)
            for j in range(5):
                u = j / 4
                p = c + o * L * u + V((0, 0, -0.42 * L * u * u))
                q = w * (1 - u) ** 0.6 * (0.75 + 0.5 * u)
                vs += [tuple(p - q), tuple(p + V((0, 0, 0.012 * (1 - u)))), tuple(p + q)]
            for j in range(4):
                a = n0 + 3 * j
                fs += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    me = bpy.data.meshes.new("frond")
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    K.smooth(me)
    return me


def nut(m, parent=None):
    e = K.empty("nut", FAR, parent)
    K.ball("nutm", (0.118, 0.118, 0.135), (0, 0, 0), m["husk"], e, seg=28)
    for a in (0, 2.09, 4.19):
        K.ball("nute", (0.017, 0.017, 0.008), (0.042 * math.cos(a), 0.042 * math.sin(a), 0.124), m["black"], e, seg=12)
    return e


def half(m, parent=None, name="half"):
    """Half a coconut, open upwards."""
    e = K.empty(name, FAR, parent)
    K.lathe("hu", [(0, -0.128), (0.05, -0.122), (0.092, -0.085), (0.116, -0.035), (0.120, 0.0), (0.112, 0.004)], (0, 0, 0), m["husk"], e, seg=32)
    K.lathe("wh", [(0.112, 0.004), (0.094, 0.002), (0.088, -0.030), (0.066, -0.075), (0, -0.098)], (0, 0, 0), m["meat"], e, seg=32)
    return e


def boot(m, parent=None):
    """Opening upwards, toe towards -y, the sole at z = 0."""
    e = K.empty("boot", FAR, parent)
    K.clay("bootf", [("ball", (0, -0.115, 0.058), (0.062, 0.085, 0.046)), ("ball", (0, -0.03, 0.062), (0.052, 0.080, 0.052)), ("ball", (0, 0.035, 0.066), (0.056, 0.055, 0.058)), ("caps", (0, -0.03, 0.085), (0, 0.015, 0.125), 0.050, 0.056)], m["boot"], voxel=0.007, smooth_it=4, parent=e)
    K.lathe("boots", [(0.060, 0.09), (0.062, 0.14), (0.066, 0.215), (0.074, 0.222), (0.074, 0.238), (0.064, 0.240), (0.056, 0.232), (0.052, 0.14), (0.048, 0.10), (0, 0.095)], (0, 0.020, 0), m["boot"], e, seg=28)
    K.clay("bootso", [("ball", (0, -0.10, 0.012), (0.066, 0.092, 0.015)), ("ball", (0, 0.02, 0.012), (0.055, 0.085, 0.015))], m["sole"], voxel=0.006, smooth_it=3, parent=e)
    for i in range(4):
        z = 0.105 + 0.028 * i
        K.tube("lace", [(-0.030, -0.045 + 0.006 * i, z), (0, -0.054 + 0.006 * i, z + 0.008), (0.030, -0.045 + 0.006 * i, z)], 0.0055, m["lace"], e)
    return e


def bottle(m, parent=None, paper=False):
    """Lying along y, its mouth towards -y; centre at the origin."""
    e = K.empty("bottle", FAR, parent)
    prof = [(0, -0.17), (0.085, -0.168), (0.100, -0.150), (0.102, 0.05), (0.095, 0.085), (0.062, 0.120), (0.052, 0.140), (0.052, 0.180), (0.060, 0.184), (0.060, 0.200), (0.050, 0.202)]
    K.lathe("glass", prof, (0, 0, 0), m["glass"], e, rot=(math.pi / 2, 0, 0), seg=40)
    if paper:
        K.lathe("roll", [(0, -0.10), (0.030, -0.10), (0.030, 0.12), (0.0, 0.12)], (0, 0, -0.02), m["paper"], e, rot=(math.pi / 2, 0, 0), seg=20)
        K.lathe("cork", [(0, 0.17), (0.050, 0.17), (0.056, 0.225), (0, 0.23)], (0, 0, 0), m["cork"], e, rot=(math.pi / 2, 0, 0), seg=20)
    return e


def mats():
    m = {}
    m["sand"] = K.scan("sandI", "coast_sand_01", 2.6, tint="#fff0cc", fallback="#e8cf9a", rough=0.92)
    b = m["sand"].node_tree.nodes["Principled BSDF"]
    nt = m["sand"].node_tree  # wet near the water
    src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
    if src:
        geo, sp, mr, mx = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMix")
        nt.links.new(geo.outputs["Position"], sp.inputs[0])
        nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.10, 0.20
        mx.data_type, mx.blend_type = "RGBA", "MIX"
        nt.links.new(mr.outputs[0], mx.inputs["Factor"])
        dk = nt.nodes.new("ShaderNodeMix")
        dk.data_type, dk.blend_type = "RGBA", "MULTIPLY"
        dk.inputs["Factor"].default_value = 1.0
        dk.inputs["B"].default_value = (0.42, 0.36, 0.30, 1)
        nt.links.new(src, dk.inputs["A"])
        nt.links.new(dk.outputs["Result"], mx.inputs["A"])
        nt.links.new(src, mx.inputs["B"])
        nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    m["trunk"] = K.scan("trunkI", "bark_brown_01", 0.9, tint="#e8c49a", fallback="#8a6a48", rough=0.85)
    m["leaf"] = K.mat("leafI", "#4f9a2c", 0.42, sss=0.12, coat=0.15, bump=(20, 0.2))
    m["dry"] = K.mat("dryI", "#b08a4a", 0.8, bump=(20, 0.3))
    m["husk"] = P.cloth_mat("huskI", "#6b4424", "knit")
    m["meat"] = K.mat("meatI", "#fbf7ee", 0.45, sss=0.3)
    m["black"] = K.mat("blackI", "#17120f", 0.4)
    m["boot"] = K.scan("bootI", "brown_leather", 0.7, tint="#c98a4a", fallback="#7a4a26", rough=0.5)
    m["sole"] = K.mat("soleI", "#2a1d16", 0.7)
    m["lace"] = K.mat("laceI", "#f0e2c0", 0.8)
    m["glass"] = K.mat("glassI", "#7fd0a0", 0.03, coat=1.0, alpha=0.24)
    m["cork"] = K.mat("corkI", "#c79a62", 0.9, bump=(60, 0.5))
    m["paper"] = K.mat("paperI", "#efe0b4", 0.85, bump=(14, 0.25))
    m["rock"] = K.scan("rockI", "aerial_rocks_02", 1.6, tint="#d8d0c0", fallback="#8a8478", rough=0.85)
    m["wood"] = K.scan("woodI", "rough_wood", 0.9, tint="#e0c49a", fallback="#9a7a50")
    m["bamboo"] = K.mat("bambooI", "#c9b25a", 0.4, coat=0.3, bump=(8, 0.2))
    m["rope"] = P.cloth_mat("ropeI", "#c9a468", "rib")
    m["scute"] = BL.vary(K.scan("scuteA", "brown_leather", 1.8, tint="#c8a25a", fallback="#7a5c30", rough=0.45), 0.7, 1.15, 0.06)
    m["scute2"] = BL.vary(K.scan("scuteB", "brown_leather", 1.4, tint="#a9c46a", fallback="#5f7a34", rough=0.5), 0.7, 1.15, 0.05)
    m["groove"] = K.mat("grooveI", "#2f3a1c", 0.8, bump=(8, 0.5))
    m["straw"] = K.mat("strawI", "#dcb968", 0.75, bump=(70, 0.7))
    return m


def ship(m):
    e = K.empty("ship", FAR)
    hull, trim, sail = K.scan("hullI", "wood_planks", 3.0, tint="#c08a5a", fallback="#7a5030"), K.mat("trimI", "#e8c04a", 0.4), P.cloth_mat("sailI", "#fbf4e2", "knit")

    def f(u, v):
        x = -8 + 16 * u
        w = 2.1 * (1 - abs(2 * u - 1) ** 3.2) + 0.05
        a = math.pi * v
        return (x + (1.5 if u > 0.5 else -0.4) * (1 - math.sin(a)) * abs(2 * u - 1) ** 3, w * math.cos(a) * (1.0 if math.sin(a) < 0.3 else 1.0), 2.3 + 1.0 * (2 * u - 1) ** 2 - 3.1 * math.sin(a) ** 0.8)

    K.sheet("hull", f, 40, 16, hull, e, sub=1)
    K.sheet("deck", lambda u, v: (-7.4 + 14.8 * u, 2.0 * (1 - abs(2 * u - 1) ** 3.2) * (2 * v - 1), 2.0 + 0.9 * (2 * u - 1) ** 2), 24, 4, hull, e, sub=0)
    for z in (1.9, 2.35):
        K.tube("trim", [(-8 + 16 * i / 20, -(2.12 * (1 - abs(2 * i / 20 - 1) ** 3.2) + 0.08) * (0.97 if z > 2 else 0.9), z + 1.0 * (2 * i / 20 - 1) ** 2) for i in range(21)], 0.10, trim, e)
    K.tube("sprit", [(7.4, 0, 3.2), (11.5, 0, 5.2)], 0.13, hull, e, kind="POLY")
    for x, h in ((-4.6, 10), (0.2, 12.5), (4.6, 10.5)):
        K.tube("mast", [(x, 0, 1.5), (x, 0, h)], 0.15, hull, e, kind="POLY")
        for z0, z1, w in ((3.6, 6.9, 2.9), (7.1, 9.4, 2.2)) + (((9.6, 11.4, 1.6),) if h > 12 else ()):
            K.sheet("sail", lambda u, v, x=x, z0=z0, z1=z1, w=w: (x + 1.15 * math.sin(math.pi * v) * (1 - (2 * u - 1) ** 2 * 0.55) + 0.2, (2 * u - 1) * K.mix(w, w * 0.8, v), K.mix(z0, z1, v)), 14, 10, sail, e, thick=0.03).rotation_euler = (0, 0, 0.0)
            K.tube("yard", [(x + 0.15, -w * 0.88, z1), (x + 0.15, w * 0.88, z1)], 0.08, hull, e, kind="POLY")
    K.sheet("jib", lambda u, v: (5.0 + 5.8 * u * (1 - v), 0.35 * math.sin(math.pi * u) * (1 - v), 4.9 + 5.0 * v * (1 - 0.2 * u) - 0.1 * u), 10, 10, sail, e, thick=0.03)
    K.sheet("shipflag", lambda u, v: (0.2 - 2.2 * u, 0.2 * math.sin(6 * u), 13.2 - 1.0 * v * (1 - 0.3 * u)), 12, 4, P.cloth_mat("sflagI", "#d23a2a", "knit"), e, thick=0.03)
    return e


class Drops:
    """Drops thrown from springs: (origin, velocity, spread, how many a second, size, start, stop, life)."""

    def __init__(self, name, mat, n=900):
        v, f = W.ico(1)
        self.s = W.Swarm(name, v, f, n, mat)

    def set(self, t, springs):
        ps, ss = [], []
        for w, (o, v, sp, rate, size, a, b, life) in enumerate(springs):
            i0, i1 = max(0, math.ceil((t - life - a) * rate)), math.floor((min(t, b) - a) * rate)
            if i1 < i0:
                continue
            i = np.arange(i0, i1 + 1)
            u = t - (a + i / rate)
            h = np.stack([np.modf(np.abs(np.sin((i + 1) * (12.9898 + 7.1 * q) + 78.2 * w + q)) * 43758.5453)[0] for q in range(5)], -1)
            vel = np.asarray(v, float) + (h[:, :3] - 0.5) * 2 * np.asarray(sp, float)
            p = np.asarray(o, float) + (h[:, 2:5] - 0.5) * 0.12 + vel * u[:, None] + np.stack((0 * u, 0 * u, -4.9 * u * u), -1)
            ps.append(p)
            ss.append(size * (0.45 + 1.0 * h[:, 3] ** 2) * np.clip((life - u) / (0.25 * life), 0, 1))
        if ps:
            self.s.set(np.concatenate(ps), np.concatenate(ss))
        else:
            self.s.set(np.zeros((0, 3)), np.zeros(0))


class Rain:
    def __init__(self, n=620):
        L, w = 0.46, 0.0035
        d = np.array([0.62, 0.05, -0.80])
        d /= np.linalg.norm(d)
        x = np.array([0.8, 0, 0.62]) * w
        y = np.array([0, 1, 0]) * w
        vs = [x, y, -x - y, x * 0.2 + d * L, y * 0.2 + d * L, -(x + y) * 0.2 + d * L]
        self.d = d
        self.s = W.Swarm("rain", vs, [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], n, W.quiet(K.mat("rainM", "#dfeeff", 0.2, emit=0.5, alpha=0.55)))
        self.h = np.random.default_rng(3).random((n, 4))

    def set(self, t, c):
        if c is None:
            self.s.set(np.zeros((0, 3)), np.zeros(0))
            return
        h, H = self.h, 7.0
        u = (h[:, 2] + t * (1.5 + 0.35 * h[:, 3])) % 1
        p = np.stack((c[0] - 6 + 12 * h[:, 0], c[1] - 3.2 + 8.5 * h[:, 1], np.full(len(h), 5.6)), -1) + self.d * (u * H / 0.8)[:, None]
        self.s.set(p, 0.75 + 0.5 * h[:, 3])


def build():
    from mathutils import noise

    m, r = mats(), {}
    rng = random.Random(9)
    r["m"] = m

    def sand(u, v):
        a, q = 2 * math.pi * u, 6.6 * v**0.85
        x, y = q * math.cos(a), q * math.sin(a)
        n = noise.noise(V((x * 1.1, y * 1.1, 2))) * 0.05 + noise.noise(V((x * 4.2, y * 4.2, 5))) * 0.014
        return (x, y, float(ground(x, y)) + n * max(0.0, 1 - q / 5.2) if q > 0.05 else 0.74)

    r["sand"] = K.sheet("sand", sand, 220, 110, m["sand"], sub=0)
    r["sand2"] = K.sheet("sand2", lambda u, v: sand(u, 0.36 * v), 120, 40, m["sand"], sub=0)
    r["shell"] = shell([m["scute"], m["groove"], m["scute2"]])
    r["sea"] = Sea()
    r["palm"] = Palm(m)
    r["turtle"] = Turtle()
    r["ship"] = ship(m)
    # rocks, shells, a starfish, a bit of wood
    for x, y, s in ((3.15, 0.7, 0.42), (3.55, 0.15, 0.27), (2.95, 1.25, 0.22), (-3.3, -1.3, 0.25), (-3.55, -0.95, 0.16)):
        q = K.clay("rock", [("ball", (rng.uniform(-0.4, 0.4) * s, rng.uniform(-0.4, 0.4) * s, rng.uniform(-0.1, 0.3) * s), (s * rng.uniform(0.6, 1), s * rng.uniform(0.6, 1), s * rng.uniform(0.5, 0.8))) for _ in range(5)], m["rock"], voxel=0.03, smooth_it=2)
        q.location = on(x, y)
    st = K.mat("starI", "#ee6a3a", 0.6, sss=0.2, bump=(40, 0.5))
    for x, y, s, a in ((1.55, -2.55, 0.15, 0.4), (-2.2, -2.7, 0.11, 1.0)):
        q = K.clay("star", [("caps", (0, 0, 0), (math.cos(a + i * 1.2566), math.sin(a + i * 1.2566), -0.05), 0.30, 0.10) for i in range(5)], st, voxel=0.06, smooth_it=3)
        q.scale, q.location = (s, s, s * 0.7), on(x, y, 0.02)
    for i in range(16):
        x, y = rng.uniform(-3.4, 3.4), rng.uniform(-3.4, 1)
        if abs(x) < 1.0:
            continue
        K.lathe("sh", [(0, 0.03), (0.02, 0.026), (0.035, 0.0)], on(x, y, 0.005), K.mat("shl%d" % (i % 3), ("#f6e6d8", "#f0b8a0", "#fff6ea")[i % 3], 0.4, coat=0.4), seg=12, scale=rng.uniform(0.6, 1.2), rot=(rng.uniform(-0.3, 0.3), 0, 0))
    tuft = K.mat("tuftI", "#6f9a3a", 0.6)
    vs, fs = [], []
    for cx, cy in ((-2.3, 1.7), (-0.8, 1.9), (0.9, 2.3), (-2.6, 0.3), (2.2, 2.0)):
        for _ in range(46):
            a, L = rng.uniform(0, 6.28), rng.uniform(0.16, 0.42)
            p = on(cx + rng.gauss(0, 0.16), cy + rng.gauss(0, 0.16), -0.01)
            o, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)) * 0.011
            n0 = len(vs)
            for j in range(4):
                u = j / 3
                c = p + o * 0.55 * L * u * u + V((0, 0, L * u * (1 - 0.25 * u)))
                vs += [tuple(c - w * (1 - u)), tuple(c + w * (1 - u))]
            fs += [(n0 + 2 * j, n0 + 2 * j + 1, n0 + 2 * j + 3, n0 + 2 * j + 2) for j in range(3)]
    BL.mesh("tufts", vs, fs, tuft)
    # a shelter of sticks and leaves (from day forty), with the other boot on a stick
    hut = r["hut"] = K.empty("hut", FAR)
    for k in (-1, 1):
        K.tube("hs", [(k * 0.75, -0.2, -0.2), (k * 0.70, -0.1, 1.35)], 0.035, m["wood"], hut, kind="POLY")
    K.tube("hb", [(-0.95, -0.1, 1.33), (0.95, -0.1, 1.33)], 0.035, m["wood"], hut, kind="POLY")
    lf = bpy.data.objects["frond"].data
    dry = lf.copy()
    dry.materials.clear()
    dry.materials.append(m["dry"])
    for i in range(9):
        o = K.link(bpy.data.objects.new("roof", dry if i % 2 else lf), hut)
        o.location = (-0.85 + 0.21 * i, -0.25, 1.36)
        o.rotation_euler = (0.2 * math.sin(i * 2), math.radians(14), math.pi / 2 + 0.12 * math.sin(i * 3.1))
        o.scale = (0.72, 0.42, 0.62)
    r["sign"] = K.empty("sign", FAR)
    K.tube("ss", [(0, 0, -0.3), (0, 0, 0.92)], 0.030, m["wood"], r["sign"], kind="POLY")
    b2 = boot(m, r["sign"])
    b2.location, b2.rotation_euler = (0, 0.0, 1.10), (math.pi, 0, 0.4)
    # loose things
    r["boot"] = [boot(m), boot(m)]
    r["nut"], r["half"] = nut(m), [half(m), half(m)]
    r["slab"] = K.clay("slab", [("ball", (0, 0, 0), (0.42, 0.30, 0.17)), ("ball", (0.15, 0.05, 0.02), (0.3, 0.26, 0.16)), ("ball", (-0.15, -0.04, 0.02), (0.3, 0.24, 0.16))], m["rock"], voxel=0.025, smooth_it=3)
    r["stone"] = [K.clay("stoneh", [("ball", (k * 0.035, 0, 0), (0.095, 0.105, 0.12)), ("ball", (k * 0.075, 0.02, 0.02), (0.07, 0.08, 0.08))], m["rock"], voxel=0.012, smooth_it=2) for k in (-1, 1)]
    r["stars"] = [K.clay("dizzy", [("caps", (0, 0, 0), (0.055 * math.cos(i * 1.2566 + 1.57), 0, 0.055 * math.sin(i * 1.2566 + 1.57)), 0.022, 0.006) for i in range(5)], K.mat("dizzyM", "#ffd23a", 0.4, emit=0.9), voxel=0.006, smooth_it=2) for _ in range(4)]
    r["bottle"] = bottle(m, None, True)
    # the message: a drawing of a pizza on a sheet that unrolls (origin: the middle; it looks towards -y)
    pg = r["page"] = K.empty("page", FAR)
    K.sheet("pagem", lambda u, v: ((u - 0.5) * 0.46, 0.02 * math.sin(u * 5) + 0.10 * max(0, abs(v - 0.5) - 0.44) * -8 * abs(v - 0.5), (v - 0.5) * 0.60), 16, 24, m["paper"], pg, thick=0.003)
    crust, che, pep, grn, ink = (K.mat("pz%d" % i, c, 0.6) for i, c in enumerate(("#c9813a", "#f7c84a", "#c8321e", "#3f8a34", "#b0321e")))
    disc = lambda r_, x, z, y, mt: K.lathe("pzd", [(0, 0.0), (r_, 0.0), (r_, -0.003)], (x, y, z), mt, pg, rot=(math.pi / 2, 0, 0), seg=36)  # noqa: E731
    disc(0.165, 0, 0.055, -0.016, crust)
    disc(0.145, 0, 0.055, -0.020, che)
    for i in range(7):
        a = i * 2.399
        q = 0.032 + 0.085 * ((i * 0.618) % 1)
        disc(0.026, q * math.cos(a), 0.055 + q * math.sin(a), -0.024, pep)
        K.ball("olive", (0.012, 0.003, 0.007), (0.10 * math.cos(a + 1.1), -0.024, 0.055 + 0.10 * math.sin(a + 1.1)), grn, pg, seg=10, rot=(0, a, 0))
    for i in range(6):  # the border and some scribbles instead of words
        x = -0.135 + 0.054 * i
        K.tube("scr", [(x, -0.018, -0.185 + 0.012 * (i % 2)), (x + 0.016, -0.018, -0.160), (x + 0.030, -0.018, -0.195)], 0.006, ink, pg)
    K.tube("bord", [(-0.20, -0.018, -0.235), (0.20, -0.018, -0.235), (0.20, -0.018, 0.255), (-0.20, -0.018, 0.255)], 0.006, ink, pg, cyclic=True, kind="POLY")
    # fishing: a cane that bends, the line, the plank, the fish
    r["rod"] = []
    par = r["rodroot"] = K.empty("rod", FAR)
    for i in range(9):
        e = K.empty("rs", (0, 0, 0 if i == 0 else 0.26), par)
        K.tube("rt", [(0, 0, 0), (0, 0, 0.265)], 0.017 * (1 - 0.085 * i), m["bamboo"], e, kind="POLY")
        r["rod"].append(e)
        par = e
    r["line"] = K.tube("line", [(0, 0, 0), (0, 0, 1)], 0.0045, K.mat("lineM", "#ffffff", 0.4, emit=0.3), kind="POLY")
    r["line"].rotation_mode = "QUATERNION"
    r["plank"] = K.box("plank", (0.42, 1.25, 0.055), FAR, m["wood"], 0.02)
    fi = r["fish"] = K.empty("fish", FAR)
    fm, fp, ff = K.mat("fishA", "#2f7fc0", 0.22, coat=0.8, bump=(30, 0.35)), K.mat("fishB", "#eef2ea", 0.3, coat=0.6), K.mat("fishC", "#f2b430", 0.4, coat=0.4)
    K.clay("fishb", [("ball", (0, 0, 0), (0.30, 0.80, 0.42)), ("caps", (0, 0.5, 0), (0, 1.15, 0.02), 0.26, 0.09), ("ball", (0, -0.5, -0.02), (0.26, 0.42, 0.34))], fm, voxel=0.035, smooth_it=4, parent=fi)
    K.ball("fishbe", (0.245, 0.70, 0.25), (0, -0.08, -0.20), fp, fi, seg=32)
    r["ftail"] = K.empty("ftail", (0, 1.12, 0), fi)
    K.clay("ftailm", [("caps", (0, 0, 0), (0, 0.42, 0.42), 0.10, 0.05), ("caps", (0, 0, 0), (0, 0.42, -0.42), 0.10, 0.05), ("caps", (0, 0, 0), (0, 0.28, 0.0), 0.10, 0.06)], ff, voxel=0.025, smooth_it=3, parent=r["ftail"]).scale = (0.45, 1, 1)
    K.clay("fdors", [("caps", (0, -0.15, 0.36), (0, 0.30, 0.66), 0.08, 0.03), ("caps", (0, 0.05, 0.36), (0, 0.42, 0.52), 0.08, 0.03)], ff, voxel=0.02, smooth_it=3, parent=fi).scale = (0.5, 1, 1)
    for k in (-1, 1):
        K.clay("fpec", [("caps", (k * 0.26, -0.25, -0.10), (k * 0.62, 0.10, -0.22), 0.07, 0.025)], ff, voxel=0.02, smooth_it=3, parent=fi)
        K.ball("fe", 0.105, (k * 0.205, -0.66, 0.11), K.mat("few", "#ffffff", 0.15, coat=1.0), fi, seg=24)
        K.ball("fep", 0.055, (k * 0.275, -0.705, 0.125), m["black"], fi, seg=16)
    K.ball("fmo", (0.10, 0.06, 0.045), (0, -0.90, -0.05), K.mat("fmo", "#7a2a2a", 0.5), fi, seg=16)
    # the raft and its oar
    rf = r["raft"] = K.empty("raft", FAR)
    lg = K.scan("logI", "bark_brown_02", 0.8, tint="#e0b484", fallback="#7a5a3a")
    for i in range(6):
        x = -0.75 + 0.30 * i
        K.tube("rl", [(x, -1.35 + 0.08 * (i % 2), 0), (x, 1.30 - 0.07 * (i % 3), 0)], 0.155, lg, rf, kind="POLY")
        for y, s in ((-1.35 + 0.08 * (i % 2), 1), (1.30 - 0.07 * (i % 3), -1)):
            K.lathe("rle", [(0, 0.004), (0.150, 0.0)], (x, y - 0.003 * s, 0), K.mat("cutI", "#e8c08a", 0.7), rf, rot=(s * math.pi / 2, 0, 0), seg=20)
    for y in (-0.95, 0.90):
        K.tube("rb", [(-1.0, y, 0.17), (1.0, y, 0.17)], 0.055, m["wood"], rf, kind="POLY")
        for i in range(6):
            x = -0.75 + 0.30 * i
            K.tube("rr", [(x - 0.10, y - 0.07, 0.13), (x, y, 0.24), (x + 0.10, y + 0.07, 0.13)], 0.018, m["rope"], rf)
    oa = r["oar"] = K.empty("oar", FAR)
    oa.rotation_mode = "QUATERNION"
    K.tube("oas", [(0, 0, 0.9), (0, 0, -0.75)], 0.026, m["wood"], oa, kind="POLY")
    o = K.link(bpy.data.objects.new("oab", lf), oa)
    o.location, o.rotation_euler, o.scale = (0, 0, -0.55), (0, math.pi / 2 + 0.25, 0), (0.36, 0.50, 0.36)
    # a flag of palm leaf to wave at the ship
    r["wave"] = K.empty("wave", FAR)
    r["wave"].rotation_mode = "QUATERNION"
    o = K.link(bpy.data.objects.new("wl", lf), r["wave"])
    o.rotation_euler, o.scale = (0, -math.pi / 2 + 0.2, 0), (0.62, 0.62, 0.62)
    r["fallen"] = [nut(m), nut(m)]
    em = r["empty"] = K.empty("empty", FAR)
    sm = BL.vary(K.mat("shellH", "#e9b98a", 0.35, coat=0.5, bump=(18, 0.2)), 0.8, 1.1, 0.02)
    for i in range(58):  # the crab's old house
        u = i / 57
        a = u * 4.6 * math.pi
        rr, q = (1.0 + 0.05 * math.sin(i * 2.1)) * 0.154 * (1 - u) ** 1.15 + 0.010, 0.131 * (1 - u) ** 1.3
        K.ball("she", rr, (q * math.sin(a), 0.28 * u, 0.13 + q * math.cos(a) * 0.8 + 0.04 * u), K.mat("shellH2", "#a9603a", 0.4, coat=0.4) if i % 6 > 3 else sm, em, seg=24)
    # the little light in the crab's bottle
    r["glowb"] = K.ball("glowb", 0.035, FAR, K.glow("glowbM", "#7dffd0", 5.0), seg=16)
    r["lamp"] = K.point("lampb", FAR, 0, "#7dffd0", 0.05)
    # drops, rain, foam, bubbles
    dm = K.mat("dropI", "#d8f4fa", 0.06, coat=1.0, sss=0.1, emit=0.10)
    r["drops"], r["rain"] = Drops("drops", W.quiet(dm)), Rain()
    r["foamp"] = BL.puffs("foamp", "#ffffff", 12)
    r["bubs"] = [K.ball("bub", 1.0, FAR, W.bubble_mat("bubI", 0.35), seg=28) for _ in range(12)]
    # ---- light: two skies, a sun, a moon
    sc = bpy.context.scene
    assets.sky(sc, "kloofendal_48d_partly_cloudy_puresky", 1.0, rotation=2.2)
    nt = sc.world.node_tree
    bg, env = (next(n for n in nt.nodes if n.type == q) for q in ("BACKGROUND", "TEX_ENVIRONMENT"))
    e2 = nt.nodes.new("ShaderNodeTexEnvironment")
    pth = assets.hdri_file("kloofendal_misty_morning_puresky")
    if pth:
        e2.image = bpy.data.images.load(str(pth), check_existing=True)
    nt.links.new(env.inputs["Vector"].links[0].from_socket, e2.inputs["Vector"])
    mm, mx = nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeMix")
    mm.data_type = mx.data_type = "RGBA"
    mm.name, mx.name, mx.blend_type = "storm", "tint", "MULTIPLY"
    mm.inputs["Factor"].default_value, mx.inputs["Factor"].default_value = 0.0, 1.0
    nt.links.new(env.outputs["Color"], mm.inputs["A"])
    nt.links.new(e2.outputs["Color"], mm.inputs["B"])
    nt.links.new(mm.outputs["Result"], mx.inputs["A"])
    nt.links.new(mx.outputs["Result"], bg.inputs["Color"])
    r["world"], r["tint"], r["bg"] = nt, next(i for i, s in enumerate(mx.inputs) if s.name == "B" and s.type == "RGBA"), bg.name
    r["sun"] = K.link(bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")))
    r["sun"].data.angle = 0.02
    r["char"] = K.area("char", FAR, (0, 0, 0), 0.9, 10, "#fff0dc")
    r["fill"] = K.area("fill", FAR, (0, 0, 0), 3.0, 40, "#dff2ff")
    r["blue"] = K.area("blueL", (0, -5.6, 0.25), (0, 0, 0.9), 5.0, 0, "#3fdcff")
    sm = K.glow("starsM", "#ffffff", 6)
    sm.cycles.emission_sampling = "NONE"
    vs, fs = [], []
    for _i in range(520):
        a, h = rng.uniform(0, 2 * math.pi), rng.uniform(0.03, 1.35)
        d = V((math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h)))
        c, s = d * 700, rng.uniform(0.4, 1.25)
        x = d.orthogonal().normalized()
        y = d.cross(x)
        n0 = len(vs)
        vs += [tuple(c + x * s), tuple(c + y * s), tuple(c - x * s), tuple(c - y * s)]
        fs += [(n0, n0 + 1, n0 + 2, n0 + 3)]
    r["nstars"] = BL.mesh("nstars", vs, fs, sm, smooth=False)
    r["moon"] = K.ball("moonI", 26, (150, 560, 250), K.glow("moonIm", "#fff4d8", 3.0))
    for o in (r["nstars"], r["moon"]):
        o.visible_shadow = o.visible_diffuse = False
    return r


def mats_small():
    """The few materials the clothes need, before the set exists."""
    return dict(rope=P.cloth_mat("ropeI", "#c9a468", "rib"), straw=K.mat("strawI", "#dcb968", 0.75, bump=(70, 0.7)))
