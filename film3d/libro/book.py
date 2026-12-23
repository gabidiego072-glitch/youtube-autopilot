"""Paper and the book: cards cut from polygons, layers that fold like real pop-ups, boards, desk and room."""

from __future__ import annotations

import math
import random

import bpy

from film3d.lib import kit as K
from film3d.libro import folio as T

V = K.V
W, D = 0.86, 0.86  # a page is W wide and 2 D deep
TOP = 0.0  # the desk
HB, GAP = 0.013, 0.010  # a board, and what a closed spread takes
FAR = V((0, 0, -40))
S = T.math.sin(T.DELTA), T.math.cos(T.DELTA), T.math.tan(T.DELTA)


def paper(name, colour, glow=0.0, through=0.22, foil=False):
    """Card with fibres; light goes through it a little."""
    if foil:
        return K.mat(name, colour, 0.30, metal=0.9, bump=(60, 0.06))
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = K.mat(name, colour, 0.88, bump=(90, 0.22), emit=glow)
    nt = m.node_tree
    b, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    tr, mx = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
    tr.inputs["Color"].default_value = (*K.lin(colour), 1)
    mx.inputs[0].default_value = through
    # paper is never one flat colour
    tc, nz, mr, hs = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeHueSaturation"))
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 26, 6
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.86, 1.12
    hs.inputs["Color"].default_value = (*K.lin(colour), 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], hs.inputs["Value"])
    nt.links.new(hs.outputs[0], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def cut(pts, side):
    """The part of a polygon on one side of the fold (u > 0 for side 1)."""
    out = []
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        a, b = p[0] * side, q[0] * side
        if a >= 0:
            out.append(p)
        if (a > 0 > b) or (a < 0 < b):
            f = a / (a - b)
            out.append((0.0, p[1] + (q[1] - p[1]) * f))
    return out if len(out) > 2 and max(abs(p[0]) for p in out) > 1e-4 else None


def card(name, pts, mat, parent=None, w=0.0, thick=0.0065, edge=None):
    """A piece of card: polygon in (u, v), standing in the xz plane; w moves it towards the viewer."""
    n = len(pts)
    if sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) < 0:
        pts = pts[::-1]
    y0, y1 = -w - thick / 2, -w + thick / 2
    me = bpy.data.meshes.new(name)
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    me.from_pydata([(p[0], y0, p[1]) for p in pts] + [(p[0], y1, p[1]) for p in pts], [], fs)
    me.materials.append(mat)
    me.materials.append(edge or paper("edge", "#f4ead8"))
    for i, p in enumerate(me.polygons):
        p.material_index = int(i > 1)
    return K.link(bpy.data.objects.new(name, me), parent)


class Layer:
    """Cards glued across the gutter of spread k, at depth y; it folds towards s (1 back, -1 front)."""

    all: list[Layer] = []

    def __init__(self, k, y, s, sway=None):
        self.k, self.y, self.s, self.sway = k, y, s, sway
        self.h = {q: K.empty(f"half{k}", FAR) for q in (1, -1)}
        for e in self.h.values():
            e.rotation_mode = "QUATERNION"
        Layer.all.append(self)

    def add(self, pts, mat, w=0.0, split=True, thick=0.0065):
        """A card. Pieces that do not reach the fold belong to one half."""
        us = [p[0] for p in pts]
        if min(us) >= 0 or max(us) <= 0 or not split:
            q = 1 if sum(us) >= 0 else -1
            return card("card", pts, mat, self.h[q], w, thick)
        for q in (1, -1):
            c = cut(pts, q)
            if c:
                card("card", c, mat, self.h[q], w, thick)
        return None

    def rider(self, u, v, w=0.0):
        """Something that moves by itself: an empty on one half, at (u, v)."""
        return K.empty("rider", (u, -w, v), self.h[1 if u >= 0 else -1])

    def pose(self, B, f, t, ang, z):
        op = ang[self.k] - ang[self.k + 1]
        if op < 1.2:
            for e in self.h.values():
                B.put(e, "location", f, FAR)
                B.put(e, "rotation_quaternion", f, (1, 0, 0, 0))
            return
        a = math.radians((180 - op) / 2)
        a = a + math.radians(T.jiggle(t)) * (op > 150)
        m = math.radians((ang[self.k] + ang[self.k + 1]) / 2)
        ez, ex = V((math.cos(m), 0, math.sin(m))), V((math.sin(m), 0, -math.cos(m)))
        ey = V((0, 1, 0))
        sd, cd, td = S
        c = V((0, self.s * math.sin(a), td)).normalized()
        C = ey * c.y + ez * c.z
        sw = self.sway(t) * K.ss(op, 140, 178) if self.sway else V((0, 0, 0))
        for q, e in self.h.items():
            R = ex * (q * cd * math.cos(a)) + ey * (-self.s * sd) + ez * (cd * math.sin(a))
            x, zz = R * q, C
            y = zz.cross(x)
            M = K.Matrix((x, y, zz)).transposed()
            B.put(e, "location", f, V((0, self.y, z)) + ez * 0.004 + sw)
            qn = M.to_quaternion()
            old = getattr(self, f"_q{q}", None)
            if old is not None and old.dot(qn) < 0:
                qn.negate()
            setattr(self, f"_q{q}", qn.copy())
            B.put(e, "rotation_quaternion", f, qn)


def heights(ang):
    """Height of the hinge of every board: closed spreads under it hold it up."""
    n = len(ang)
    r = [(n - 1 - i) * (HB + GAP) for i in range(n)]
    left = [i * (HB + GAP) for i in range(n)]
    return [HB / 2 + 0.012 + r[i] + (left[i] - r[i]) * K.ss(ang[i], 0, 180) for i in range(n)]


def gold():
    return K.mat("goldleaf", "#e8b04c", 0.22, metal=1.0, bump=(50, 0.05))


def star(r, n=5, q=0.42, a0=math.pi / 2):
    return [((r if i % 2 == 0 else r * q) * math.cos(a0 + i * math.pi / n), (r if i % 2 == 0 else r * q) * math.sin(a0 + i * math.pi / n)) for i in range(2 * n)]


def flat(name, pts, mat, parent, z, thick=0.004):
    """A card lying on a board (u, v are x, y)."""
    o = card(name, pts, mat, parent, 0, thick, edge=mat)
    o.rotation_euler, o.location = (-math.pi / 2, 0, 0), (0, 0, z)
    o.scale = (1, 1, -1) if False else (1, 1, 1)
    return o


def boards():
    """Cover, two leaves and back, hinged on the y axis; page colours on both sides."""
    cloth = K.mat("cloth", "#6a1420", 0.70, sheen=0.12, bump=(220, 0.35))
    g = gold()
    pages = [paper("page1", "#a9cf8a"), paper("page2", "#2f8fb0"), paper("page3", "#6a5a9a")]
    core = paper("edge", "#f4ead8")
    out = []
    for i in range(4):
        e = K.empty(f"board{i}")
        hard = i in (0, 3)
        w, d = (W + 0.035, D + 0.035) if hard else (W, D)
        K.box("bd", (w, 2 * d, HB * (1.5 if hard else 0.8)), (w / 2, 0, 0), cloth if hard else core, 0.005, e)
        z = HB * (0.75 if hard else 0.4) + 0.0015
        if i > 0:  # the face that looks up when it lies to the right
            K.box("pg", (W - 0.004, 2 * D - 0.01, 0.002), (W / 2, 0, z), pages[i - 1], 0.0, e)
        if i < 3:
            K.box("pg", (W - 0.004, 2 * D - 0.01, 0.002), (W / 2, 0, -z), pages[i], 0.0, e)
        out.append(e)
    # gold on the front
    c, z = out[0], HB * 0.75 + 0.002
    x0, x1, y1 = 0.06, W - 0.02, D - 0.05
    for q, r in ((0.0, 0.008), (0.035, 0.0035)):
        K.tube("frame", [(x0 + q, -y1 + q, z), (x1 - q, -y1 + q, z), (x1 - q, y1 - q, z), (x0 + q, y1 - q, z)], r, g, c, cyclic=True, kind="POLY")
    cx = (x0 + x1) / 2
    for r, q in ((0.315, 0.007), (0.290, 0.003)):
        K.tube("ring", [(cx + r * math.cos(a), r * math.sin(a), z) for a in [i * math.pi / 36 for i in range(72)]], q, g, c, cyclic=True, kind="POLY")
    sp = [(cx + (0.03 + 0.205 * u) * math.cos(1.2 + 11.5 * u), (0.03 + 0.205 * u) * math.sin(1.2 + 11.5 * u), z + 0.004) for u in [i / 90 for i in range(91)]]
    K.tube("coil", sp, 0.016, g, c, radii=[0.25 + 1.0 * math.sin(math.pi * min(1, 0.12 + 0.80 * i / 90)) for i in range(91)])
    hx, hy, _ = sp[-1]
    for k in (-1, 1):  # two horns
        K.tube("horn", [(hx, hy, z + 0.004), (hx + 0.02 * k + 0.01, hy + 0.04, z + 0.004), (hx + 0.035 * k + 0.03, hy + 0.055, z + 0.004)], 0.006, g, c, radii=[1.2, 0.9, 0.2])
    K.ball("eye", (0.030, 0.026, 0.012), (hx, hy, z + 0.004), g, c)
    for i in range(24):
        a = i * math.pi / 12
        r = 0.355 if i % 2 else 0.375
        flat("ray", [(cx + 0.333 * math.cos(a - 0.05), 0.333 * math.sin(a - 0.05)), (cx + 0.333 * math.cos(a + 0.05), 0.333 * math.sin(a + 0.05)), (cx + r * math.cos(a), r * math.sin(a))], g, c, z)
    for sx in (-1, 1):
        for sy in (-1, 1):
            X, Y = cx + sx * 0.27, sy * 0.63
            flat("st", [(X + p[0], Y + p[1]) for p in star(0.052)], g, c, z)
            for q in (0.085, 0.115):
                K.tube("arc", [(X + q * math.cos(a), Y + q * math.sin(a), z) for a in [i * math.pi / 12 for i in range(24)]], 0.0022, g, c, cyclic=True, kind="POLY")
        flat("st", [(cx + p[0], sx * 0.52 + p[1]) for p in star(0.034, 4, 0.35)], g, c, z)
        flat("st", [(cx + p[0], sx * 0.70 + p[1]) for p in star(0.024, 4, 0.35)], g, c, z)
    spine = K.box("spine", (0.02, 2 * D + 0.07, 1.0), (0, 0, 0.5), cloth, 0.004)
    return out, spine


def room():
    """A desk at night in front of shelves, out of focus."""
    r = {}
    wood = K.scan("desk", "oak_veneer_01", 1.6, tint="#a8764c", fallback="#5e3c22", rough=0.42, coat=0.25)
    dark = K.scan("shelfw", "rough_wood", 1.4, tint="#7a5238", fallback="#3a2416")
    K.box("desk", (9, 6.0, 0.12), (0, -0.9, -0.06), wood, 0.02)
    rng = random.Random(8)
    y = 4.6
    K.box("wall", (14, 0.1, 11), (0, y + 0.45, 2.5), dark, 0.0)
    cols = [K.mat("bk" + c[1:], c, 0.6, bump=(60, 0.2)) for c in ("#7a2a2a", "#2a4a6a", "#3a6048", "#a8783a", "#5a3a6a", "#c8b088", "#2a2a3a", "#8a4a2a")]
    for z in (-1.0, 0.05, 1.1, 2.15, 3.2, 4.25, 5.3):
        K.box("shelf", (12, 0.5, 0.07), (0, y + 0.18, z), dark, 0.0)
        x = -4.8
        while x < 4.8:
            w, h = rng.uniform(0.07, 0.19), rng.uniform(0.55, 0.88)
            if rng.random() < 0.90:
                K.box("bk", (w * 0.95, 0.36, h), (x + w / 2, y + 0.1, z + 0.035 + h / 2), rng.choice(cols), 0.008, rot=(0, rng.choice((0, 0, 0, 0.08)), 0), seg=1)
            x += w
    bulb = K.glow("fairy", "#ffc46a", 30)
    for i in range(40):  # a string of small lights along the shelves
        x = -4.0 + 0.206 * i
        K.ball("fl", 0.028, (x, y - 0.18, 2.08 - 0.20 * abs(math.sin(i * 0.52))), bulb, seg=10)
        K.ball("fl", 0.028, (x + 0.1, y - 0.18, -0.02 + 1.04 - 0.18 * abs(math.sin(i * 0.47 + 1))), bulb, seg=10)
    wax, brass = K.mat("wax", "#f6e6c4", 0.45, sss=0.6), K.mat("brassb", "#c8963e", 0.28, metal=1.0)
    r["fl"] = []
    for x, yy, h in ((-1.32, 0.72, 0.42), (-1.55, 0.42, 0.28), (1.42, 0.82, 0.36)):
        K.lathe("dish", [(0, 0), (0.12, 0.0), (0.15, 0.03), (0.14, 0.035), (0.06, 0.02), (0, 0.02)], (x, yy, 0), brass)
        K.lathe("candle", [(0, 0.02), (0.052, 0.02), (0.050, h - 0.01), (0.043, h), (0.03, h - 0.015), (0, h - 0.02)], (x, yy, 0), wax)
        fl = K.lathe("flame", [(0, 0), (0.012, 0.012), (0.016, 0.032), (0.009, 0.062), (0, 0.092)], (x, yy, h + 0.008), K.glow("flamem", "#ffb347", 34))
        r["fl"].append((fl, K.point("candleL", (x, yy - 0.05, h + 0.10), 5, "#ff9f45", 0.03)))
    for i, (w, d, c) in enumerate(((0.62, 0.44, 0), (0.55, 0.40, 3), (0.48, 0.36, 1))):  # a pile of old books
        K.box("pile", (w, d, 0.085), (1.62, 0.30, 0.045 + 0.09 * i), cols[c], 0.012, rot=(0, 0, 0.3 - 0.22 * i))
        K.box("pilep", (w - 0.03, d - 0.02, 0.06), (1.605, 0.285, 0.045 + 0.09 * i), paper("edge", "#f4ead8"), 0.0, rot=(0, 0, 0.3 - 0.22 * i))
    K.lathe("ink", [(0, 0), (0.075, 0), (0.08, 0.05), (0.05, 0.085), (0.035, 0.09), (0.035, 0.11), (0.045, 0.115), (0.03, 0.115), (0, 0.10)], (-1.28, 0.05, 0), K.mat("inkg", "#101a3a", 0.08, coat=1.0))
    K.tube("quill", [(-1.27, 0.05, 0.06), (-1.36, 0.10, 0.30), (-1.52, 0.16, 0.52)], 0.006, K.mat("quillm", "#f0e8da", 0.7), radii=[0.7, 1, 0.3])
    fe = [(0.0, 0.0), (0.05, 0.08), (0.058, 0.20), (0.03, 0.32), (0.0, 0.38), (-0.028, 0.30), (-0.045, 0.18), (-0.03, 0.06)]
    q = card("feather", fe, K.mat("quillm", "#f0e8da", 0.7), None, 0, 0.003)
    q.location, q.rotation_euler = (-1.34, 0.09, 0.22), (-0.2, -0.52, 0.3)
    # what the maker of the book left on the desk
    cut_ = [K.mat("goldleaf", "#e8b04c", 0.22, metal=1.0, bump=(50, 0.05)), paper("p_red", "#e24a3a"), paper("p_b3", "#4fb8d6"), paper("p_cream", "#fff2dc")]
    for i in range(26):
        x, yy = rng.uniform(-1.25, 1.25), rng.uniform(-1.95, -1.08)
        o = card("scr", [(p[0], p[1]) for p in star(rng.uniform(0.018, 0.040), rng.choice((4, 5, 6)), 0.5)], cut_[i % 4], None, 0, 0.003, edge=cut_[i % 4])
        o.rotation_euler, o.location = (-math.pi / 2, 0, rng.uniform(0, 6)), (x, yy, 0.003)
    for i, (x, yy, a, c) in enumerate(((-0.62, -1.42, 0.5, "#e24a3a"), (-0.50, -1.50, 0.32, "#2b8fc0"), (0.72, -1.38, 2.5, "#e8b04c"))):
        dx, dy = math.cos(a), math.sin(a)
        K.tube("pencil", [(x - 0.30 * dx, yy - 0.30 * dy, 0.018), (x + 0.24 * dx, yy + 0.24 * dy, 0.018)], 0.018, K.mat(f"pen{i}", c, 0.35, coat=0.5), kind="POLY")
        K.tube("tip", [(x + 0.24 * dx, yy + 0.24 * dy, 0.018), (x + 0.31 * dx, yy + 0.31 * dy, 0.018)], 0.018, paper("p_cream", "#fff2dc"), radii=[1, 0.12], kind="POLY")
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*K.lin("#2a3352"), 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    r["key"] = K.area("key", (-1.9, -1.5, 2.9), (0, 0, 0.4), 0.9, 120, "#ffd9a8")
    r["rim"] = K.area("rim", (2.4, 1.7, 2.6), (0, 0, 0.6), 1.0, 95, "#8fb2ff")
    r["fill"] = K.area("fill", (0.8, -3.2, 1.4), (0, 0, 0.6), 1.6, 26, "#ffe8d0")
    for q in ("rim", "fill"):
        r[q].visible_glossy = False
    K.area("wash", (0, 3.2, 3.6), (0, 4.8, 1.6), 2.0, 30, "#ffb070")
    return r
