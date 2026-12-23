"""A lantern dragon of folded paper: 60 bellows on an invisible string, a head cut and folded from card."""

from __future__ import annotations

import math

import bpy

from film3d.lib import kit as K
from film3d.libro import book as B
from film3d.libro import folio as T

V, paper = K.V, B.paper
N = 64
NECK = 0.24
STEP = (T.LONG - NECK) / N


def facets(name, vs, fs, mat, parent):
    """Folded card, mirrored in x."""
    n = len(vs)
    allv = vs + [(-x, y, z) for x, y, z in vs]
    allf = fs + [tuple(n + i for i in f[::-1]) for f in fs]
    me = bpy.data.meshes.new(name)
    me.from_pydata(allv, [], allf)
    me.materials.append(mat)
    ob = K.link(bpy.data.objects.new(name, me), parent)
    m = ob.modifiers.new("s", "SOLIDIFY")
    m.thickness, m.offset = 0.004, 0
    b = ob.modifiers.new("b", "BEVEL")
    b.width, b.segments = 0.0022, 1
    return ob


def bellow(r0, r1, mat, parent):
    """One fold of the body: narrow, wide, narrow, with twelve pleats."""
    m = 24
    vs, fs = [], []
    for y, q, p in ((-0.62, 0.70, 0.10), (0.0, 1.0, 0.16), (0.62, 0.70, 0.10)):
        r = (r0 if y > 0 else r1) * q
        for i in range(m):
            a = math.tau * i / m
            k = r * (1 + (p if i % 2 else -p) * 0.6)
            vs.append((k * math.cos(a), y * STEP * 1.02, 0.94 * k * math.sin(a)))
    for j in range(2):
        for i in range(m):
            fs.append((j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i))
    me = bpy.data.meshes.new("bellow")
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    return K.link(bpy.data.objects.new("bellow", me), parent)


def girth(x):
    """Thickness along the body, 0 = neck, 1 = tail."""
    return 0.118 * (0.80 + 0.35 * math.sin(math.pi * min(1, x * 1.5 + 0.08))) * (1 - x**2.2) + 0.010


def fin(pts, mat, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    """A card in the plane of symmetry: pts are (forward, up)."""
    o = B.card("fin", pts, mat, parent, 0, 0.004)
    e = K.empty("fe", loc, parent)
    e.rotation_euler = rot
    o.parent = e
    o.rotation_euler = (0, 0, math.pi / 2)
    return e


def head():
    r = K.empty("dhead", B.FAR)
    r.rotation_mode = "QUATERNION"
    red, deep = paper("d_red", "#d8232e", 0.35, 0.35), paper("d_deep", "#9c1424", 0.2, 0.3)
    gold, cream = paper("d_gold", "#f4b23c", 0.45, 0.3), paper("d_cream", "#ffe6b8", 0.4)
    # skull and snout: y forward, z up
    vs = [(0.0, 0.225, 0.028), (0.050, 0.215, 0.010), (0.058, 0.200, -0.018), (0.0, 0.110, 0.060), (0.058, 0.105, 0.040), (0.074, 0.095, -0.020), (0.0, 0.055, 0.105), (0.070, 0.045, 0.088), (0.104, 0.030, 0.010), (0.092, 0.020, -0.045), (0.0, -0.070, 0.115), (0.075, -0.075, 0.085), (0.100, -0.080, 0.010), (0.070, -0.080, -0.055), (0.0, 0.225, -0.018), (0.0, 0.050, -0.040), (0.0, -0.08, -0.07)]  # fmt: skip
    fs = [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 7, 6), (4, 5, 8, 7), (5, 9, 8), (6, 7, 11, 10), (7, 8, 12, 11), (8, 9, 13, 12), (0, 14, 2, 1), (14, 15, 5, 2), (15, 9, 5), (15, 16, 13, 9)]
    facets("skull", vs, fs, red, r)
    jaw = K.empty("jaw", (0, 0.0, -0.045), r)
    jv = [(0.0, 0.195, -0.018), (0.042, 0.185, 0.004), (0.066, 0.05, 0.004), (0.072, -0.03, 0.006), (0.0, 0.05, -0.042), (0.0, -0.04, -0.045), (0.0, 0.188, 0.004), (0.0, -0.03, 0.006)]
    facets("jawm", jv, [(0, 1, 2, 4), (4, 2, 3, 5), (0, 6, 1)], deep, jaw)
    facets("tongue", [(0.0, 0.150, 0.016), (0.024, 0.140, 0.014), (0.030, 0.0, 0.008), (0.0, 0.0, 0.010)], [(0, 1, 2, 3)], paper("d_tongue", "#ff7a8a", 0.4), jaw)
    ink, white = K.mat("d_ink", "#160c10", 0.25, coat=1.0), K.mat("d_white", "#fff8ea", 0.3, coat=0.6, emit=0.5)
    for k in (-1, 1):
        for i in range(5):  # teeth
            y = 0.195 - 0.032 * i
            t = B.card("tooth", [(-0.010, 0), (0.010, 0), (0, -0.026 if i else -0.036)], cream, r, 0, 0.003)
            t.location, t.rotation_euler = (k * (0.054 + 0.004 * i), y, -0.018), (0, 0, math.pi / 2)
            if i < 4:
                t = B.card("tooth", [(-0.008, 0), (0.008, 0), (0, 0.020)], cream, jaw, 0, 0.003)
                t.location, t.rotation_euler = (k * (0.046 + 0.005 * i), y - 0.02, 0.004), (0, 0, math.pi / 2)
        K.ball("eyew", (0.036, 0.036, 0.038), (k * 0.076, 0.058, 0.066), white, r, seg=28)
        K.ball("iris", (0.021, 0.021, 0.022), (k * 0.089, 0.076, 0.069), K.mat("d_iris", "#1fa06a", 0.2, coat=1.0, emit=0.3), r, seg=24)
        K.ball("pupil", (0.012, 0.012, 0.015), (k * 0.096, 0.086, 0.070), ink, r, seg=20)
        b = B.card("brow", [(-0.055, -0.004), (0.052, -0.026), (0.050, 0.004), (0.0, 0.034), (-0.075, 0.046)], gold, r, 0, 0.006)
        b.location, b.rotation_euler = (k * 0.090, 0.055, 0.103), (0.0, k * -0.5, math.pi / 2)
        K.ball("nost", (0.015, 0.012, 0.012), (k * 0.030, 0.216, 0.030), gold, r, seg=16)
        # horns with two points
        K.tube("horn", [(k * 0.045, -0.010, 0.105), (k * 0.070, -0.075, 0.180), (k * 0.085, -0.165, 0.215), (k * 0.110, -0.250, 0.275)], 0.0135, gold, r, radii=[1.2, 1.0, 0.75, 0.15])
        K.tube("horn2", [(k * 0.074, -0.090, 0.185), (k * 0.110, -0.105, 0.225), (k * 0.125, -0.130, 0.265)], 0.009, gold, r, radii=[1.1, 0.8, 0.15])
        # ears and mane
        e = B.card("ear", [(0, 0), (0.030, 0.045), (0.130, 0.085), (0.075, 0.005)], deep, r, 0, 0.004)
        e.location, e.rotation_euler = (k * 0.085, -0.035, 0.060), (0.2, 0, math.radians(-52) if k > 0 else math.radians(-128))
    for j, (rr, m, ln) in enumerate(((0.100, gold, 0.150), (0.088, paper("d_or", "#f0702c", 0.4, 0.3), 0.205))):
        for i in range(13):
            a = math.radians(-60 + 25 * i) + 0.2 * j
            o = K.empty("mane", (rr * math.cos(a), -0.070 - 0.02 * j, 0.010 + rr * math.sin(a)), r)
            o.rotation_euler = (0, math.pi / 2 - a, 0)
            f = B.card("mn", [(-0.024, 0), (0.024, 0), (0.030, ln * 0.45), (0.010, ln), (-0.016, ln * 0.55)], m, o, 0, 0.003)
            f.rotation_euler = (math.radians(34 + 16 * j), 0, 0)
    wh = []
    for k in (-1, 1):
        w = K.empty("whisk", (k * 0.052, 0.200, 0.012), r)
        K.tube("whm", [(0, 0, 0), (k * 0.07, 0.03, 0.02), (k * 0.14, -0.05, 0.035), (k * 0.17, -0.18, 0.0), (k * 0.155, -0.30, 0.035)], 0.0055, gold, w, radii=[1.2, 1.0, 0.8, 0.6, 0.2])
        wh.append((w, k))
    beard = K.empty("beard", (0, 0.15, -0.018), jaw)
    for i in range(3):
        f = B.card("bd", [(-0.014, 0), (0.014, 0), (0.004, -0.095 - 0.02 * (i == 1))], gold, beard, 0, 0.003)
        f.location, f.rotation_euler = (0.018 * (i - 1), -0.03, -0.01), (0.55, 0.25 * (1 - i), 0)
    return r, jaw, wh


def build():
    red, gold = paper("d_red", "#d8232e", 0.35, 0.35), paper("d_gold", "#f4b23c", 0.45, 0.3)
    orange = paper("d_or", "#f0702c", 0.4, 0.3)
    r = {}
    r["head"], r["jaw"], r["wh"] = head()
    seg = []
    for i in range(N):
        e = K.empty("seg", B.FAR)
        e.rotation_mode = "QUATERNION"
        a, b = girth(i / N), girth((i + 1) / N)
        bellow(a, b, gold if i % 6 == 5 else orange if i % 6 == 2 else red, e)
        if i % 2 == 0:
            h = 0.040 + 0.5 * a
            fin([(-0.030, 0), (0.030, 0), (-0.030, h), (-0.040, h * 0.9)], gold, e, (0, 0, a * 0.86))
        if i in (9, 30):  # legs with claws
            for k in (-1, 1):
                leg = K.empty("leg", (k * a * 0.8, 0, -a * 0.35), e)
                leg.rotation_euler = (0, k * -0.35, 0)
                K.tube("thigh", [(0, 0, 0), (k * 0.045, -0.045, -0.055), (k * 0.055, 0.02, -0.120)], 0.021, red, leg, radii=[1.4, 1.1, 0.7])
                for c in (-1, 0, 1):
                    K.tube("claw", [(k * 0.055, 0.02, -0.120), (k * 0.055 + 0.024 * c, 0.055, -0.128), (k * 0.055 + 0.034 * c, 0.078, -0.158)], 0.0085, gold, leg, radii=[1.1, 0.9, 0.1])
        if i == N - 1:
            for j, (g, m) in enumerate(((0.0, gold), (0.55, orange), (-0.55, orange), (1.05, gold), (-1.05, gold))):
                f = fin([(0.0, 0.0), (-0.10, 0.045), (-0.24 + 0.05 * (j > 2), 0.0), (-0.10, -0.040)], m, e, (0, -0.02, 0))
                f.rotation_euler = (g, 0, 0)
        seg.append(e)
    r["seg"] = seg
    r["L"] = K.point("dragonL", B.FAR, 0, "#ff8a3c", 0.10)
    r["bed"] = K.point("bedL", (0, -0.14, 0.10), 0, "#ffb04a", 0.05)
    r["L"].visible_glossy = r["bed"].visible_glossy = False
    r["q"] = {}
    return r


REF = V((0, 0.35, 1.0)).normalized()


def frame(g, roll=0.0):
    g = V(g).normalized()
    up = (REF - g * REF.dot(g)).normalized()
    x = g.cross(up)
    q = K.Matrix((x, g, up)).transposed().to_quaternion()
    return q @ K.Quaternion((0, 1, 0), roll)


def pose(r, Bk, f, t):
    def put(e, back, look=None):
        p, s = T.body(t, back)
        if s < T.S_OUT - 0.30 or s > T.S_IN + 0.32 or t < T.BIRTH - 0.45:
            Bk.put(e, "location", f, B.FAR)
            Bk.put(e, "rotation_quaternion", f, (1, 0, 0, 0))
            Bk.put(e, "scale", f, (1e-3,) * 3)
            return None
        a, _ = T.body(t, back - 0.03)
        b, _ = T.body(t, back + 0.03)
        q = frame(a - b)
        if look is not None:
            q = q.slerp(look[0], look[1])
        old = r["q"].get(e.name)
        if old is not None and old.dot(q) < 0:
            q.negate()
        r["q"][e.name] = q.copy()
        z = K.ss(p[2], -0.06, 0.22)  # it unfolds as it leaves the page
        z = max(1e-3, z)
        Bk.put(e, "location", f, p)
        Bk.put(e, "rotation_quaternion", f, q)
        big = 1.42 if look is not None else 1.0
        Bk.put(e, "scale", f, (z * big, big if z > 0.02 else z, z * big))
        return V(p)

    # near the end of its flight it looks at us
    lk = K.ss(t, 15.05, 15.6) * (1 - K.ss(t, 16.45, 16.9))
    hp = put(r["head"], 0.10, (frame(V((0.05, -1.0, -0.02 + 0.08 * math.sin(5 * t))), 0.16 * math.sin(3.1 * t)), 0.88 * lk))
    op = 0.10 + 0.16 * abs(math.sin(2.3 * t)) + 0.38 * K.ss(t, 15.55, 15.75) * (1 - K.ss(t, 16.35, 16.6)) + 0.35 * K.ss(t, 11.0, 11.3) * (1 - K.ss(t, 11.9, 12.3))
    Bk.put(r["jaw"], "rotation_euler", f, (-op, 0, 0))
    for w, k in r["wh"]:
        Bk.put(w, "rotation_euler", f, (0.25 * math.sin(4.2 * t + k), 0.18 * math.sin(3.3 * t), k * 0.22 * math.sin(3.7 * t + 1)))
    for i, e in enumerate(r["seg"]):
        put(e, NECK + STEP * i)
    Bk.put(r["L"], "location", f, hp + V((0, -0.15, -0.28)) if hp else B.FAR)
    Bk.put(r["L"].data, "energy", f, 5.0 if hp else 0)
    b = K.ss(t, T.BIRTH - 0.55, T.BIRTH - 0.1) * (1 - K.ss(t, 13.4, 14.2)) + K.ss(t, 17.6, 18.1) * (1 - K.ss(t, T.DIVE - 0.2, T.DIVE + 0.2))
    Bk.put(r["bed"].data, "energy", f, 9 * b)
