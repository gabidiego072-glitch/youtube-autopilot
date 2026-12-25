"""The train that can't stop, and the country it goes round. Everything is in the train's own metres: the carriage that is
being filmed stays at the origin looking along +x, and it is the country that turns (round C, on its left)."""

from __future__ import annotations

import math
import random

import bmesh
import bpy
import numpy as np

from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P
from film3d.submarino import sea as W

V, FAR = K.V, K.V((0, 0, -400))
R = 16.0  # of the track
C = V((0, R, 0))
FLOOR, CABZ, ROOF = 0.95, 1.10, 3.30  # floors of a carriage and of the cab, top of a roof
CAR = 5.9  # from one carriage to the next
S20 = 20.0  # one toy metre is five centimetres


def arc(s, y=0.0, z=0.0):
    """A point s metres ahead along the track, y to its left; and the turn of the track there (radians)."""
    a = s / R
    r = R - y
    return V((r * math.sin(a), R - r * math.cos(a), z)), a


def polar(r, deg, z=0.0):
    a = math.radians(deg)
    return V((r * math.cos(a), r * math.sin(a), z))


def tin(name, colour, coat=0.9, rough=0.28):
    return K.mat(name, colour, rough, coat=coat, bump=(18, 0.02))


def mats():
    m = {}
    for n, c in (("red", "#c9221a"), ("blue", "#1f5fa8"), ("green", "#1f7a54"), ("yellow", "#f2b02a"), ("cream", "#f6e9cc"), ("dark", "#24262e"), ("orange", "#ec6a24")):
        m[n] = tin("tin_" + n, c)
    m["brass"] = K.mat("brassT", "#e0a83e", 0.18, metal=1.0)
    m["steel"] = K.mat("steelT", "#cfd3d8", 0.22, metal=1.0)
    m["black"] = K.mat("blackT", "#15151a", 0.35, coat=0.5)
    m["wood"] = K.scan("woodT", "oak_veneer_01", 1.6, tint="#e2b27a", fallback="#c08a50", rough=0.45, coat=0.3)
    m["plank"] = K.scan("plankT", "plank_flooring_02", 1.6, tint="#d6a878", fallback="#9a6a40", rough=0.55)
    m["seat"] = P.cloth_mat("seatT", "#b03a4a")
    m["coal"] = K.mat("coalT", "#17161a", 0.35, coat=0.3, bump=(6, 0.8))
    m["paper"] = K.mat("paperT", "#f7edd2", 0.8)
    m["fire"] = W.quiet(K.glow("fireT", "#ff8a1e", 9.0))
    m["fire2"] = W.quiet(K.glow("fireT2", "#ffd35a", 14.0))
    m["glass"] = K.mat("lampT", "#fff2cc", 0.1, emit=3.0)
    m["leather"] = K.scan("leatherT", "brown_leather", 0.5, tint="#c07a44", fallback="#8a4f28", rough=0.45)
    return m


def group(name, parent=None):
    return K.empty(name, (0, 0, 0), parent)


def one(ob, name=None):
    """All the meshes under an empty as one mesh, kept under it (faster to draw and to copy)."""
    obs = [o for o in ob.children_recursive if o.type in ("MESH", "CURVE")]
    bpy.context.view_layer.update()
    inv = ob.matrix_world.inverted()
    bm, mats_, dg = bmesh.new(), [], bpy.context.evaluated_depsgraph_get()
    for o in obs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        idx = []
        for q in me.materials:
            if q not in mats_:
                mats_.append(q)
            idx.append(mats_.index(q))
        me.transform(inv @ o.matrix_world)
        n0 = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]:
            f.material_index = idx[f.material_index] if idx else 0
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new((name or ob.name) + "_m")
    bm.to_mesh(me)
    bm.free()
    for q in mats_:
        me.materials.append(q)
    for o in [o for o in ob.children_recursive]:
        bpy.data.objects.remove(o, do_unlink=True)
    new = K.link(bpy.data.objects.new((name or ob.name) + "_o", me), ob)
    return new


def copy(ob, parent, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    o = K.link(bpy.data.objects.new(ob.name, ob.data), parent)
    o.location, o.rotation_euler, o.scale = loc, rot, (s, s, s) if isinstance(s, (int, float)) else s
    return o


def wheel(m, r, rim, spokes=8):
    """A tin wheel turning about y."""
    g = group("wheelsrc")
    K.lathe("rim", [(0.80 * r, -0.07), (0.98 * r, -0.07), (r, -0.03), (r, 0.05), (1.10 * r, 0.06), (1.10 * r, 0.10), (0.80 * r, 0.10), (0.80 * r, -0.07)], (0, 0, 0), rim, g, seg=48, rot=(math.pi / 2, 0, 0))
    K.lathe("hub", [(0, -0.12), (0.20 * r, -0.11), (0.24 * r, -0.06), (0.24 * r, 0.08), (0, 0.09)], (0, 0, 0), m["brass"], g, seg=24, rot=(math.pi / 2, 0, 0))
    for i in range(spokes):
        a = i * 2 * math.pi / spokes
        K.box("sp", (0.85 * r, 0.05, 0.10 * r), (0.45 * r * math.cos(a), 0.01, -0.45 * r * math.sin(a)), rim, 0.012, g, rot=(0, a, 0))
    o = one(g, "wheel")
    o.parent = None
    o.location = FAR
    return o


def roof(name, L, w, z, rise, mat, parent, over=0.16):
    return K.sheet(name, lambda u, v: ((u - 0.5) * (L + 2 * over), (v - 0.5) * (w + 2 * over), z + rise * (1 - (2 * v - 1) ** 2)), 12, 24, mat, parent, thick=0.07, sub=0)


# ---------------------------------------------------------------- a carriage
WIN = [(-2.05, -1.15), (-0.92, -0.02), (0.21, 1.11), (1.34, 2.05)]  # its windows, along x


def carriage(m, colour, name="car", inside=False, balcony=False):
    """5.2 m of carriage. Returns dict(root, near: the wall towards -y (to look inside), wheels)."""
    g = group(name)
    body, near = group(name + "b", g), group(name + "n", g)
    col, cr = m[colour], m["cream"]
    L, y = (4.2, 1.16) if balcony else (5.2, 1.16)
    x0 = (5.2 - L) / 2
    K.box("chassis", (5.2, 2.0, 0.18), (0, 0, 0.78), m["dark"], 0.04, body)
    K.box("flr", (5.2, 2.36, 0.10), (0, 0, 0.90), m["plank"], 0.02, body)
    for k, q in ((-1, near), (1, body)):
        K.box("low", (L, 0.08, 0.92), (x0, k * y, 1.40), col, 0.02, q)
        K.box("lowstripe", (L + 0.02, 0.10, 0.07), (x0, k * y, 1.72), m["brass"], 0.02, q)
        K.box("lowstripe", (L + 0.02, 0.10, 0.05), (x0, k * y, 1.02), m["brass"], 0.02, q)
        K.box("top", (L, 0.08, 0.34), (x0, k * y, 2.84), cr, 0.02, q)
        wn = [(a, b) for a, b in WIN if a > x0 - L / 2]
        xs = [x0 - L / 2] + [q_ for ab in wn for q_ in ab] + [x0 + L / 2]
        for a, b in zip(xs[::2], xs[1::2], strict=True):
            K.box("post", (b - a, 0.08, 0.86), ((a + b) / 2, k * y, 2.27), cr, 0.015, q)
        for a, b in wn:
            K.tube("wf", [(a, k * (y + 0.03), 1.87), (b, k * (y + 0.03), 1.87), (b, k * (y + 0.03), 2.66), (a, k * (y + 0.03), 2.66)], 0.028, m["wood"], q, cyclic=True, kind="POLY")
    for k in (-1, 1):  # ends, with a door hole
        x = x0 + k * L / 2
        for s in (-1, 1):
            K.box("end", (0.08, 0.80, 1.98), (x, s * 0.78, 1.95), col, 0.015, body)
        K.box("endt", (0.08, 2.34, 0.22), (x, 0, 2.90), col, 0.015, body)
    roof("roof", L, 2.4, 3.0, 0.26, m["red"] if colour != "red" else m["dark"], body)
    for i in range(3):
        K.box("vent", (0.5, 0.30, 0.10), (x0 - 1.4 + 1.4 * i, 0, 3.30), m["brass"], 0.03, body)
    if balcony:  # at the back (-x)
        for k in (-1, 1):
            K.tube("rail", [(-1.62, k * 1.12, 1.95), (-2.55, k * 1.12, 1.95), (-2.55, 0, 1.95)], 0.035, m["brass"], body, kind="POLY")
            for x, yy in ((-1.85, 1.12), (-2.2, 1.12), (-2.55, 1.12), (-2.55, 0.75), (-2.55, 0.38), (-2.55, 0.0)):
                K.tube("bal", [(x, k * yy, 0.95), (x, k * yy, 1.95)], 0.024, m["brass"], body, kind="POLY")
        roof("roof2", 1.0, 2.2, 2.98, 0.24, m["red"], body).location.x = -2.1
        for k in (-1, 1):
            K.tube("post2", [(-2.5, k * 1.08, 1.95), (-2.5, k * 1.08, 3.02)], 0.03, m["brass"], body, kind="POLY")
    if inside:
        for k, q in ((-1, near), (1, body)):  # panels of light wood
            K.box("pan", (L - 0.1, 0.03, 0.90), (x0, k * (y - 0.06), 1.41), m["wood"], 0.01, q)
        for k in (-1, 1):
            for s in (-1, 1):
                K.box("pane", (0.03, 0.72, 1.90), (x0 + k * (L / 2 - 0.06), s * 0.76, 1.95), m["cream"], 0.01, body)
        roof("ceil", L - 0.12, 2.2, 2.93, 0.25, m["cream"], body, 0.0)
        K.box("bench", (4.4, 0.52, 0.12), (x0, 0.78, FLOOR + 0.45), m["seat"], 0.05, body)
        K.box("benchb", (4.4, 0.12, 0.62), (x0, 1.04, FLOOR + 0.80), m["seat"], 0.05, body)
        for i in range(4):
            K.box("leg", (0.09, 0.42, 0.42), (x0 - 2.1 + 1.4 * i, 0.80, FLOOR + 0.2), m["wood"], 0.02, body)
        for i in range(9):
            K.ball("btn", 0.022, (x0 - 2.0 + 0.5 * i, 0.972, FLOOR + 0.86), m["brass"], body, seg=10)
        for x in (-1.0, 1.25):
            K.tube("lmp", [(x, 0, 3.2), (x, 0, 3.10)], 0.02, m["brass"], body)
            K.ball("lmpb", 0.10, (x, 0, 3.06), m["glass"], body, seg=16)
    return dict(root=g, body=one(body, name + "body"), near=one(near, name + "near"))


def loco(m):
    g = group("loco")
    b, near = group("locob", g), group("locon", g)
    red, gr, br, dk = m["red"], m["green"], m["brass"], m["dark"]
    K.box("frame", (5.3, 1.7, 0.24), (0.0, 0, 0.92), red, 0.05, b)
    K.box("bufferb", (0.16, 2.2, 0.34), (2.72, 0, 0.95), red, 0.05, b)
    for k in (-1, 1):
        K.lathe("buffer", [(0, 0.26), (0.20, 0.25), (0.22, 0.20), (0.08, 0.18), (0.08, 0)], (2.80, k * 0.72, 0.98), br, b, seg=24, rot=(0, math.pi / 2, 0))
    K.lathe("boiler", [(0, 0), (0.82, 0), (0.86, 0.06), (0.86, 3.12), (0.80, 3.18), (0, 3.20)], (-0.62, 0, 2.02), gr, b, seg=64, rot=(0, math.pi / 2, 0))
    K.lathe("smokebox", [(0, 0), (0.90, 0), (0.90, 0.62), (0.84, 0.70), (0.62, 0.74), (0, 0.78)], (1.98, 0, 2.02), dk, b, seg=64, rot=(0, math.pi / 2, 0))
    for x in (-0.55, 0.30, 1.15, 1.95):
        K.lathe("band", [(0.86, 0), (0.895, 0.0), (0.895, 0.08), (0.86, 0.08)], (x, 0, 2.02), br, b, seg=64, rot=(0, math.pi / 2, 0))
    # a friendly face of tin: the lamp, and the door of the smoke box
    K.lathe("lampb", [(0, 0), (0.27, 0.0), (0.30, 0.08), (0.30, 0.34), (0.25, 0.36)], (2.55, 0, 2.95), br, b, seg=40, rot=(0, math.pi / 2, 0))
    K.lathe("lampg", [(0, 0.40), (0.15, 0.385), (0.25, 0.33), (0.25, 0.30), (0, 0.30)], (2.55, 0, 2.95), m["glass"], b, seg=40, rot=(0, math.pi / 2, 0))
    K.lathe("knob", [(0, 0.12), (0.06, 0.10), (0.08, 0.04), (0.05, 0), (0, 0)], (2.76, 0, 2.02), br, b, seg=20, rot=(0, math.pi / 2, 0))
    K.lathe("chim", [(0.24, 0), (0.22, 0.25), (0.24, 0.62), (0.40, 0.88), (0.42, 0.98), (0.36, 1.0), (0.28, 0.90), (0.18, 0.5)], (1.85, 0, 2.80), dk, b, seg=48)
    K.lathe("chimr", [(0.41, 0.0), (0.45, 0.03), (0.45, 0.09), (0.41, 0.12)], (1.85, 0, 3.68), br, b, seg=48)
    K.lathe("dome", [(0.34, 0), (0.33, 0.20), (0.28, 0.36), (0.15, 0.46), (0, 0.49)], (0.75, 0, 2.80), br, b, seg=40)
    K.lathe("whis", [(0.05, 0), (0.05, 0.18), (0.09, 0.20), (0.09, 0.40), (0.03, 0.46), (0, 0.47)], (0.02, 0, 2.84), br, b, seg=20)
    for i in range(7):  # cow catcher
        yy = -0.84 + 0.28 * i
        K.tube("cow", [(2.86, yy, 0.86), (3.42 - 0.55 * abs(yy), yy * 1.05, 0.20)], 0.055, red, b, kind="POLY")
    K.tube("cowb", [(3.42 - 0.55 * 0.88, -0.90, 0.22), (3.44, 0, 0.20), (3.42 - 0.55 * 0.88, 0.90, 0.22)], 0.06, red, b)
    for k in (-1, 1):
        K.box("runb", (3.3, 0.34, 0.07), (1.05, k * 0.98, 1.36), red, 0.02, b)
        K.tube("handr", [(-0.5, k * 0.98, 2.32), (2.3, k * 0.98, 2.32)], 0.028, br, b, kind="POLY")
        K.lathe("cyl", [(0, 0), (0.25, 0), (0.27, 0.04), (0.27, 0.72), (0.25, 0.76), (0, 0.76)], (1.85, k * 1.08, 0.86), red, b, seg=32, rot=(0, math.pi / 2, 0))
    # the cab
    K.box("cabf", (2.15, 2.36, 0.12), (-1.68, 0, CABZ - 0.06), m["plank"], 0.02, b)
    for k, q in ((-1, near), (1, b)):
        K.box("cabl", (2.0, 0.08, 1.0), (-1.62, k * 1.16, 1.58), red, 0.03, q)
        K.box("cabt", (2.0, 0.08, 0.26), (-1.62, k * 1.16, 3.06), red, 0.02, q)
        for x in (-2.54, -0.70):
            K.box("cabp", (0.16, 0.08, 0.90), (x, k * 1.16, 2.50), red, 0.02, q)
        K.tube("cabw", [(-2.46, k * 1.20, 2.09), (-0.78, k * 1.20, 2.09), (-0.78, k * 1.20, 2.93), (-2.46, k * 1.20, 2.93)], 0.032, br, q, cyclic=True, kind="POLY")
        K.box("cabs", (1.5, 0.10, 0.05), (-1.62, k * 1.17, 1.20), br, 0.02, q)
        K.box("num", (0.62, 0.05, 0.62), (-1.62, k * 1.20, 1.62), br, 0.05, q)
        K.ball("num2", (0.20, 0.03, 0.20), (-1.62, k * 1.23, 1.62), red, q, seg=24)
        K.tube("step", [(-2.70, k * 1.16, 1.25), (-2.70, k * 1.16, 2.75)], 0.03, br, q, kind="POLY")
        K.box("step2", (0.55, 0.36, 0.05), (-2.42, k * 1.18, 0.62), dk, 0.02, q)
    K.box("front", (0.10, 2.36, 0.98), (-0.62, 0, 1.58), red, 0.02, b)
    for k in (-1, 1):
        K.box("front2", (0.10, 0.30, 1.0), (-0.62, k * 1.02, 2.56), red, 0.02, b)
    roof("cabr", 2.35, 2.42, 3.16, 0.30, dk, b, 0.10).location.x = -1.62
    # the back of the boiler: the fire door, dials, pipes
    K.lathe("backh", [(0, 0), (0.88, 0), (0.90, -0.05), (0.86, -0.10), (0, -0.11)], (-0.64, 0, 2.02), dk, b, seg=48, rot=(0, math.pi / 2, 0))
    for yy, z, r in ((-0.34, 2.52, 0.13), (0.34, 2.52, 0.13), (0.0, 2.66, 0.10)):
        K.lathe("dial", [(0, 0.05), (r, 0.05), (1.2 * r, 0.03), (1.2 * r, 0), (0, 0)], (-0.75, yy, z), br, b, seg=28, rot=(0, -math.pi / 2, 0))
        K.lathe("dialf", [(0, 0.056), (0.9 * r, 0.056), (0.9 * r, 0.05), (0, 0.05)], (-0.75, yy, z), m["cream"], b, seg=28, rot=(0, -math.pi / 2, 0))
        K.box("needle", (0.008, 0.014, 0.8 * r), (-0.812, yy + 0.2 * r, z + 0.3 * r), red, 0.002, b, rot=(0.6, 0, 0))
    for yy in (-0.62, 0.62):
        K.tube("pipe", [(-0.76, yy, 1.2), (-0.80, yy, 1.8), (-0.76, yy * 0.8, 2.3), (-0.72, yy * 0.5, 2.8)], 0.03, br, b)
        K.lathe("valve", [(0.10, -0.015), (0.125, 0), (0.10, 0.015), (0.085, 0)], (-0.86, yy, 1.95), red, b, seg=24, rot=(0, math.pi / 2, 0))
    # moving parts
    out = dict(root=g)
    hole = K.empty("firebox", (-0.75, 0, 1.72), g)
    K.box("hole", (0.03, 0.62, 0.46), (0, 0, 0), K.glow("holeT", "#ff5a10", 5.0), 0.10, hole)
    K.tube("holer", [(-0.02, -0.33, -0.25), (-0.02, 0.33, -0.25), (-0.02, 0.33, 0.25), (-0.02, -0.33, 0.25)], 0.035, br, hole, cyclic=True, kind="POLY")
    out["flames"] = [K.lathe("flame", [(0, 0), (0.075, 0.05), (0.09, 0.12), (0.055, 0.25), (0, 0.40)], (-0.04 - 0.03 * (i % 3), -0.24 + 0.08 * i, -0.22), m["fire" if i % 2 else "fire2"], hole, seg=16) for i in range(7)]
    d = K.empty("fdoor", (-0.80, 0.36, 1.72), g)
    K.box("fdoorm", (0.05, 0.70, 0.54), (0, -0.36, 0), dk, 0.06, d)
    K.tube("fdoorh", [(-0.05, -0.62, -0.10), (-0.10, -0.62, 0), (-0.05, -0.62, 0.10)], 0.018, br, d)
    out["door"] = d
    # the key at its side: what is that for?
    ky = K.empty("key", (1.0, -0.86, 2.06), g)
    K.lathe("keyh", [(0.16, 0), (0.18, 0.04), (0.10, 0.07), (0.07, 0.07), (0.07, 0.66), (0, 0.66)], (0, 0, 0), br, ky, seg=24, rot=(math.pi / 2, 0, 0))
    for k in (-1, 1):
        K.tube("keyr", [(k * (0.34 + 0.25 * math.cos(a)), -0.60, 0.27 * math.sin(a)) for a in [i * math.pi / 8 for i in range(16)]], 0.055, br, ky, cyclic=True)
    K.box("keym", (0.30, 0.10, 0.16), (0, -0.60, 0), br, 0.04, ky)
    one(ky, "keyall")
    out["key"] = ky
    wd, ws = wheel(m, 0.60, m["red"], 10), wheel(m, 0.34, m["red"], 6)
    out["wheels"] = []
    for x, r, src in ((-1.55, 0.60, wd), (-0.15, 0.60, wd), (1.25, 0.60, wd), (2.30, 0.34, ws)):
        for k in (-1, 1):
            out["wheels"].append((copy(src, g, (x, k * 0.78, 0.30 + r), (0, 0, 0 if k < 0 else math.pi)), r, k))
    out["rods"] = []
    for k in (-1, 1):
        q = K.empty("rod", (0, 0, 0), g)
        K.box("rodm", (3.0, 0.05, 0.12), (-0.15, k * 0.96, 0), m["steel"], 0.02, q)
        for x in (-1.55, -0.15, 1.25):
            K.lathe("pin", [(0, -0.05), (0.10, -0.05), (0.10, 0.05), (0, 0.05)], (x, k * 0.98, 0), br, q, seg=20, rot=(math.pi / 2, 0, 0))
        one(q, "rodall")
        out["rods"].append(q)
    out["body"], out["near"] = one(b, "locobody"), one(near, "loconear")
    return out


def tender(m):
    g = group("tender")
    b = group("tenderb", g)
    K.box("tfr", (3.0, 1.9, 0.2), (0, 0, 0.82), m["red"], 0.04, b)
    K.box("tb", (2.9, 2.2, 1.05), (0, 0, 1.45), m["green"], 0.08, b)
    for k in (-1, 1):
        K.box("ts", (2.92, 0.06, 0.08), (0, k * 1.11, 1.90), m["brass"], 0.02, b)
        K.box("ts", (2.92, 0.06, 0.06), (0, k * 1.11, 1.08), m["brass"], 0.02, b)
    K.box("tin", (2.6, 1.9, 0.05), (0, 0, 1.96), m["dark"], 0.02, b)
    heap = group("heap", g)
    rnd = random.Random(3)
    BL.rocks("coalr", [((rnd.uniform(-1.1, 1.1), rnd.uniform(-0.75, 0.75), 2.02 + rnd.uniform(0, 0.35)), rnd.uniform(0.14, 0.26), 0.8) for _ in range(70)], m["coal"], 2).parent = heap
    return dict(root=g, body=one(b, "tenderbody"), heap=heap)


# ---------------------------------------------------------------- the country (round 0, 0; it turns with r["world"])
COW, TUNNEL = 40.0, 150.0  # degrees


def pillow(name, loc, size, colour, turn, parent, tilt=(0, 0)):
    """A cushion: far away, a hill."""
    m = P.cloth_mat("pil" + colour[1:], colour, "knit")

    def fn(u, v):
        a, b = 2 * math.pi * u, math.pi * (v - 0.5)
        c = math.cos(b)
        x, y = math.cos(a), math.sin(a)
        k = 1 / max(abs(x), abs(y)) ** 0.62
        e = c**0.55
        return (x * k * e, y * k * e, math.sin(b) * (0.42 + 0.10 * (1 - e)))

    o = K.sheet(name, fn, 64, 32, m, parent, sub=0)
    o.location, o.scale, o.rotation_euler = loc, size, (tilt[0], tilt[1], turn)
    K.ball(name + "b", (0.10, 0.10, 0.05), (0, 0, 0.42), K.mat("pilbtn", "#f6e9cc", 0.4, coat=0.5), o, seg=20)
    return o


def country(m, r):
    w = r["world"] = K.empty("world", C)
    wood = K.scan("roomfloor", "laminate_floor_02", 26.0, tint="#e8b988", fallback="#b98a5a", rough=0.35, coat=0.25)
    K.box("floorR", (150, 150, 0.4), (0, 0, -0.62), wood, 0.0, w)
    rugc = P.cloth_mat("rugT", "#5d9a3c", "knit")
    K.lathe("rug", [(0, 0.0), (27.0, 0.0), (27.4, -0.10), (27.5, -0.25), (27.4, -0.42), (0, -0.42)], (0, 0, 0), rugc, w, seg=128)
    K.lathe("rugr", [(24.6, 0.06), (25.0, 0.16), (25.8, 0.16), (26.2, 0.06)], (0, 0, 0), P.cloth_mat("rugT2", "#f3dfae", "knit"), w, seg=128)
    # its wool: three slices of 5 degrees, laid 24 times each
    for q in range(3):
        me = wool(q)
        for i in range(24):
            o = K.link(bpy.data.objects.new("wool", me), w)
            o.rotation_euler = (0, 0, math.radians(5 * (3 * i + q)))
    # the track
    for q in (R - 0.78, R + 0.78):
        K.lathe("railr", [(q - 0.05, 0.12), (q - 0.05, 0.27), (q + 0.05, 0.27), (q + 0.05, 0.12), (q - 0.05, 0.12)], (0, 0, 0), m["steel"], w, seg=160)
    sl = K.box("sleeper", (2.5, 0.34, 0.14), (0, 0, 0), m["wood"], 0.03)
    for i in range(112):
        copy(sl, w, polar(R, i * 360 / 112, 0.07), (0, 0, i * 2 * math.pi / 112))
    sl.location = FAR
    # trees of wood, on their little discs
    tr = {}
    for q, cs in enumerate((("#2f8a4a", "#257040"), ("#7ab03a", "#649a2e"), ("#e0862a", "#c86f1e"))):
        g = group("treesrc")
        K.lathe("disc", [(0, 0.12), (0.55, 0.12), (0.60, 0.08), (0.60, 0), (0, 0)], (0, 0, 0), m["wood"], g, seg=32)
        K.lathe("trunk", [(0.15, 0), (0.13, 0.9), (0, 0.9)], (0, 0, 0.1), m["wood"], g, seg=20)
        for i in range(3):
            K.lathe("cone", [(0, 0), (1.05 - 0.22 * i, 0), (1.08 - 0.22 * i, 0.06), (0.10, 1.25), (0, 1.28)], (0, 0, 0.85 + 0.75 * i), tin("leaf" + cs[i % 2][1:], cs[i % 2], 0.4, 0.45), g, seg=40)
        tr[q] = one(g, "tree")
        tr[q].parent = None
        tr[q].location = FAR
    rnd = random.Random(11)
    spots = []
    for i in range(46):
        rr = rnd.choice((rnd.uniform(20.6, 24.0), rnd.uniform(3.5, 12.0), rnd.uniform(8, 12.4)))
        dg = rnd.uniform(0, 360)
        p = polar(rr, dg)
        if any((p - s).length < 2.6 for s in spots) or abs((dg - TUNNEL + 180) % 360 - 180) < 26 and rr > 11:
            continue
        spots.append(p)
        o = copy(tr[rnd.choice((0, 0, 1, 1, 2))], w, p, (0, 0, rnd.uniform(0, 6)), rnd.uniform(0.85, 1.35))
        r.setdefault("treesout" if rr > 16 else "treesin", []).append(o)
    # houses made of blocks
    cols = ("cream", "yellow", "blue", "orange", "red")
    for i, (rr, dg, s) in enumerate(((9.6, 12, 1.0), (10.6, 70, 1.1), (7.0, 100, 1.4), (9.8, 205, 1.05), (10.4, 262, 1.15), (6.4, 300, 1.35), (10.2, 330, 0.95))):
        g = K.empty("house", polar(rr, dg), w)
        g.rotation_euler, g.scale = (0, 0, math.radians(dg + 90 + 8 * (i % 3 - 1))), (s, s, s)
        K.box("hb", (2.6, 2.2, 2.0), (0, 0, 1.0), m[cols[i % 5]], 0.10, g)
        rf = m[cols[(i + 4) % 5]]
        BL.mesh("hr", [(-1.5, -1.3, 2.0), (1.5, -1.3, 2.0), (1.5, 1.3, 2.0), (-1.5, 1.3, 2.0), (-1.5, 0, 3.3), (1.5, 0, 3.3)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], rf, smooth=False, parent=g)
        for k in (-1, 1):
            K.box("hw", (0.6, 0.06, 0.6), (k * 0.75, k * 1.1, 1.25), m["dark"], 0.03, g)
            K.box("hw", (0.6, 0.06, 0.6), (-k * 0.75, k * 1.1, 1.25), m["dark"], 0.03, g)
            K.box("hd", (0.55, 0.07, 1.05), (0, k * 1.1, 0.55), m["wood"], 0.04, g)
        K.box("hc", (0.4, 0.4, 0.9), (0.8, 0.4, 3.0), m["red"], 0.04, g)
    # a town of blocks: a pile of big cubes in the middle
    for i, (x, y, z, c, a) in enumerate(((0, 0, 0, "red", 0.1), (2.3, 0.3, 0, "blue", 0.5), (0.3, 2.4, 0, "yellow", -0.2), (1.1, 1.0, 2, "green", 0.3), (0.9, 0.7, 4, "orange", 0.8), (-2.4, 0.6, 0, "cream", 0.2))):
        g = K.empty("blk", (x, y, z + 1), w)
        g.rotation_euler = (0, 0, a)
        K.box("cube", (2, 2, 2), (0, 0, 0), m[c], 0.12, g)
        for q in range(4):
            K.box("sq", (1.45, 0.04, 1.45), (1.0 * math.sin(q * math.pi / 2), -1.0 * math.cos(q * math.pi / 2), 0), m["cream" if c != "cream" else "red"], 0.02, g, rot=(0, 0, q * math.pi / 2))
            K.ball("dot", (0.42, 0.05, 0.42), (1.02 * math.sin(q * math.pi / 2), -1.02 * math.cos(q * math.pi / 2), 0), m[c], g, seg=24, rot=(0, 0, q * math.pi / 2))
    # hills
    r["hills"] = []
    for loc, size, c, a, tl in (
        (polar(37, 20, 1.6), (9, 8, 7), "#e08a3a", 0.3, (0.1, 0.05)),
        (polar(39, 62, 2.0), (10, 9, 8), "#4f9ab0", 0.9, (-0.08, 0.1)),
        (polar(36, 118, 1.4), (8, 8, 6.5), "#c9506a", 0.1, (0.05, -0.1)),
        (polar(41, 292, 2.0), (10, 9, 8), "#6a9a4a", 0.5, (0.1, 0.0)),
        (polar(36, 338, 1.4), (8, 7.5, 6.5), "#7a5fb0", 0.2, (0.0, 0.1)),
    ):
        r["hills"].append(pillow("pillow", loc, size, c, a, w, tl))
    # a ball
    bl = K.ball("ball", 4.2, polar(33, 90, 3.8), m["cream"], w, seg=64, rot=(0.5, 0.4, 0))
    bl.name = "ballT"
    be = K.empty("ballband", polar(33, 90, 3.8), w)
    be.rotation_euler = (0.5, 0.4, 0)
    K.lathe("ballr", [(4.22 * math.cos(q), 4.22 * math.sin(q)) for q in [math.radians(-15 + 3 * j) for j in range(11)]], (0, 0, 0), m["red"], be, seg=96)
    # a bear, as tall as a mountain
    fur = K.mat("bearT", "#a86a38", 0.95, sheen=0.6, bump=(60, 0.5))
    fur2 = K.mat("bearT2", "#ecc890", 0.95, sheen=0.5, bump=(60, 0.4))
    bg = K.empty("bear", polar(43, 158, -0.4), w)
    bg.rotation_euler = (0, 0, math.radians(158 - 90))
    K.clay("bearm", [("ball", (0, 0, 6.0), (6.2, 5.4, 6.6)), ("ball", (0, -0.8, 15.2), (5.2, 4.8, 4.7)), ("ball", (3.9, -0.4, 19.0), (1.9, 1.1, 1.9)), ("ball", (-3.9, -0.4, 19.0), (1.9, 1.1, 1.9)), ("caps", (5.2, -1.6, 9.6), (7.4, -5.0, 4.6), 2.1, 1.9), ("caps", (-5.2, -1.6, 9.6), (-7.4, -5.0, 4.6), 2.1, 1.9), ("caps", (3.2, -3.5, 2.4), (5.6, -9.5, 2.3), 2.5, 2.3), ("caps", (-3.2, -3.5, 2.4), (-5.6, -9.5, 2.3), 2.5, 2.3)], fur, voxel=0.35, smooth_it=5, parent=bg)
    for q, s in (((0, -4.9, 14.1), (2.1, 1.6, 1.6)), ((0, -4.4, 6.0), (3.6, 1.6, 4.0)), ((5.7, -11.4, 2.4), (1.6, 0.7, 1.6)), ((-5.7, -11.4, 2.4), (1.6, 0.7, 1.6)), ((3.9, -1.3, 19.0), (1.1, 0.5, 1.1)), ((-3.9, -1.3, 19.0), (1.1, 0.5, 1.1))):
        K.ball("bearp", s, q, fur2, bg, seg=32)
    K.ball("bearn", (0.8, 0.5, 0.55), (0, -6.4, 14.7), m["black"], bg, seg=24)
    for k in (-1, 1):
        K.ball("beare", 0.55, (k * 1.9, -5.0, 16.3), m["black"], bg, seg=24)
    # the walls: a sky of paper, with clouds stuck on it
    paper = K.mat("wallpaper", "#62b3ea", 0.85, bump=(200, 0.05))
    cl = K.mat("cloudp", "#ffffff", 0.85)
    skirt = K.mat("skirt", "#fbf6ea", 0.4, coat=0.4)
    H = 58
    rnd = random.Random(21)
    for i in range(4):
        g = K.empty("wallg", (0, 0, 0), w)
        g.rotation_euler = (0, 0, i * math.pi / 2)
        K.box("wall", (124, 1, H), (0, 61.5, H / 2 - 0.4), paper, 0.0, g)
        K.box("skirt", (124, 0.6, 3.2), (0, 60.8, 1.2), skirt, 0.15, g)
        for q in range(7):
            x, z = -51 + 17 * q + rnd.uniform(-3, 3), (12.5, 30.0, 20.5)[q % 3] + rnd.uniform(-2, 2) + (0 if q % 2 else 14)
            s = rnd.uniform(0.8, 1.25)
            pts = [(-3.6, 0, 1.7), (-1.6, 1.1, 2.4), (1.1, 1.5, 2.9), (3.5, 0.3, 2.0), (0, -0.3, 2.0)]
            for bx, bz, br in pts:
                K.lathe("cld", [(0, 0.10), (br * s, 0.10), (br * s, 0), (0, 0)], (x + bx * s, 60.93 + 0.01 * (br % 1), z + bz * s), cl, g, seg=40, rot=(math.pi / 2, 0, 0))
    K.box("ceil", (124, 124, 0.5), (0, 0, H), K.mat("ceilT", "#eef4fa", 0.9), 0.0, w)
    r["room"] = [o for o in w.children_recursive if o.name.startswith(("wall", "ceil", "skirt", "cld")) and o.type == "MESH"]
    sk = K.empty("skyr", (0, 0, 0), w)
    n, zs = 96, (-0.6, 6, 14, 26, 42, 62, 90)
    BL.mesh("skyc", [(59 * math.cos(2 * math.pi * i / n), 59 * math.sin(2 * math.pi * i / n), z) for z in zs for i in range(n)], [(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for q in range(len(zs) - 1) for i in range(n)], skypaper(), parent=sk)
    rnd = random.Random(5)
    for q in range(26):
        dg, z, s = q * 360 / 26 + rnd.uniform(-3, 3), (13, 27, 20, 38)[q % 4] + rnd.uniform(-2, 2), rnd.uniform(0.8, 1.35)
        g = K.empty("cg", polar(58.4, dg, z), sk)
        g.rotation_euler = (0, 0, math.radians(dg - 90))
        for bx, bz, br in ((-3.6, 0, 1.7), (-1.6, 1.1, 2.4), (1.1, 1.5, 2.9), (3.5, 0.3, 2.0), (0, -0.3, 2.0)):
            K.lathe("cldr", [(0, 0.10), (br * s, 0.10), (br * s, 0), (0, 0)], (bx * s, 0.01 * (br % 1), bz * s), cl, g, seg=40, rot=(math.pi / 2, 0, 0))
    r["round"] = [o for o in sk.children_recursive if o.type == "MESH"]
    for o in r["room"] + r["round"]:
        o.visible_shadow = False
    late = set(bpy.data.objects)
    # a bed at one side
    bd = K.empty("bed", (0, 0, 0), w)
    bd.rotation_euler = (0, 0, math.radians(222))
    K.box("bedb", (26, 40, 4.0), (50, 0, 6.0), m["wood"], 0.4, bd)
    for y in (-18, 18):
        K.box("bedl", (2.2, 2.2, 5), (39, y, 2.0), m["wood"], 0.4, bd)
    K.box("matt", (25, 39, 5), (50, 0, 10.4), K.mat("mattT", "#f7f3ea", 0.9, sheen=0.3), 1.8, bd)
    K.box("quilt", (26.6, 30, 6.4), (50, -5.4, 10.6), P.cloth_mat("quiltT", "#4a78c0"), 2.2, bd)
    r["late"] = [o for o in bpy.data.objects if o not in late and o.type == "MESH"] + [o for o in bg.children_recursive if o.type == "MESH"]
    # the tunnel: a cardboard box with stones drawn on it
    card = K.scan("cardT", "brown_leather", 6.0, tint="#d8a468", fallback="#c0905a", rough=0.9)
    card = K.mat("cardB", "#c8955a", 0.9, bump=(50, 0.10))
    ink = K.mat("inkT", "#3a5fae", 0.8)
    tg = r["tunnel"] = K.empty("tunnel", polar(R, TUNNEL), w)
    tg.rotation_euler = (0, 0, math.radians(TUNNEL + 90))  # its +x: the way of the train
    hw, hh, half, top = 3.7, 7.2, 1.75, 4.9
    for x in (-4.0, 4.0):
        arch = [(-half, 0.0), (-half, 3.2)] + [(-half * math.cos(q), 3.2 + (top - 3.2) * math.sin(q)) for q in [i * math.pi / 14 for i in range(1, 14)]] + [(half, 3.2), (half, 0.0)]
        vs, fs = [], []
        n = len(arch)
        for xx in (-0.06, 0.06):
            vs += [(x + xx, y, z) for y, z in arch]
            vs += [(x + xx, K.clamp(y * 3, -hw, hw) if 0 < z < 3.3 or i in (0, n - 1) else y * hw / half, hh if 3.3 <= z else z * hh / 3.3) for i, (y, z) in enumerate(arch)]
        for q in (0, 2 * n):
            fs += [(q + i, q + i + 1, q + n + i + 1, q + n + i) for i in range(n - 1)]
        fs += [(i, i + 1, 2 * n + i + 1, 2 * n + i) for i in range(n - 1)] + [(n + i, n + i + 1, 3 * n + i + 1, 3 * n + i) for i in range(n - 1)]
        BL.mesh("tunf", vs, fs, card, smooth=False, parent=tg)
        for i in range(11):  # the stones, with a felt pen
            q = math.pi * i / 10
            y, z = -(half + 0.42) * math.cos(q), 3.2 + (top - 3.2 + 0.42) * math.sin(q)
            K.tube("ink", [(x + (0.08 if x > 0 else -0.08), y + 0.26 * math.cos(b) * (1 + 0.1 * math.sin(3 * b)), z + 0.24 * math.sin(b)) for b in [j * math.pi / 5 for j in range(10)]], 0.03, ink, tg, cyclic=True)
        for z in (0.6, 1.4, 2.2):
            for k in (-1, 1):
                K.tube("ink", [(x + (0.08 if x > 0 else -0.08), k * (half + 0.42) + 0.30 * math.cos(b), z + 0.28 * math.sin(b)) for b in [j * math.pi / 5 for j in range(10)]], 0.03, ink, tg, cyclic=True)
    for k in (-1, 1):
        K.box("tuns", (8.0, 0.12, hh), (0, k * hw, hh / 2), card, 0.02, tg)
    K.box("tunt", (8.0, 2 * hw + 0.1, 0.12), (0, 0, hh), card, 0.02, tg)
    K.box("tape", (8.3, 0.9, 0.05), (0, 0, hh + 0.08), K.mat("tapeT", "#e8d5a0", 0.25, coat=0.6), 0.02, tg)
    # the cow
    cg = r["cow"] = K.empty("cow", polar(R + 2.75, COW, 0.0), w)
    cg.rotation_euler = (0, 0, math.radians(COW + 90))
    cow(m, cg)
    return w


def wool(seed, deg=5.0, n=2100):
    """A slice of the rug from its centre to its edge, except where the track is; each tuft is six strands of wool."""
    rng = np.random.default_rng(seed + 5)
    q = np.sqrt(rng.uniform(0, 1, n)) * 24.6
    near = rng.random(n) < 0.5  # more of it by the track
    q[near] = np.abs(rng.normal(0, 2.4, near.sum())) * np.where(rng.random(near.sum()) < 0.5, 1, -1) + 16
    a = np.radians(rng.uniform(0, deg, n))
    ok = (np.abs(q - 16) > 1.10) & (q < 24.6) & (q > 0.2)
    q, a = q[ok], a[ok]
    n = len(q)
    ns = 6
    root = np.stack([q * np.cos(a), q * np.sin(a), np.full(n, -0.03)], 1)
    size = rng.uniform(0.75, 1.3, n)
    th = rng.uniform(0, 2 * np.pi, (n, 1)) + np.arange(ns) * 2 * np.pi / ns + rng.uniform(-0.4, 0.4, (n, ns))
    ln, spread = rng.uniform(0.13, 0.22, (n, ns)), rng.uniform(0.05, 0.13, (n, ns))
    vs, sides, rings = [], 5, (0.0, 0.45, 0.85)
    for u in rings:  # rings along each strand, bending outwards
        r0 = 0.045 + spread * u**1.4
        cx, cy, cz = r0 * np.cos(th), r0 * np.sin(th), ln * u
        rr = 0.030 * (1 - 0.30 * u)
        for k in range(sides):
            b = 2 * np.pi * k / sides
            vs.append(np.stack([cx + rr * np.cos(b), cy + rr * np.sin(b), cz], -1))
    r0 = 0.045 + spread * 1.05
    vs.append(np.stack([r0 * np.cos(th), r0 * np.sin(th), ln], -1))
    v = np.stack(vs, 2) * size[:, None, None, None] + root[:, None, None, :]  # tuft, strand, vertex
    nv = v.shape[2]
    f = []
    for j in range(len(rings) - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            f += [(j * sides + k, j * sides + k2, (j + 1) * sides + k2), (j * sides + k, (j + 1) * sides + k2, (j + 1) * sides + k)]
    f += [((len(rings) - 1) * sides + k, (len(rings) - 1) * sides + (k + 1) % sides, nv - 1) for k in range(sides)]
    f = np.array(f)
    F = (f[None] + (np.arange(n * ns) * nv)[:, None, None]).reshape(-1, 3)
    me = bpy.data.meshes.new("wool")
    me.vertices.add(n * ns * nv)
    me.vertices.foreach_set("co", v.reshape(-1).astype("f4"))
    me.loops.add(len(F) * 3)
    me.loops.foreach_set("vertex_index", F.ravel().astype("i4"))
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 3, 3, dtype="i4"))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.attributes.new("rnd", "FLOAT", "POINT").data.foreach_set("value", np.repeat(rng.random(n), ns * nv).astype("f4"))
    me.update()
    me.materials.append(woolmat())
    return me


def woolmat():
    """Green wool: each tuft a little different."""
    m = bpy.data.materials.get("woolT")
    if m:
        return m
    m = K.mat("woolT", "#6cab42", 0.95, sheen=0.7)
    nt = m.node_tree
    b, at, rp = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeValToRGB")
    at.attribute_name = "rnd"
    el = rp.color_ramp.elements
    el[0].color, el[1].color = (*K.lin("#4b8a30"), 1), (*K.lin("#93c456"), 1)
    nt.links.new(at.outputs["Fac"], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    return m


def skypaper():
    """Pale at the bottom, blue at the top."""
    m = K.mat("skypaper", "#62b3ea", 0.9)
    nt = m.node_tree
    b, ge, sx, rp = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (*K.lin("#d9efff"), 1)
    el[1].position, el[1].color = 0.55, (*K.lin("#4fa4e4"), 1)
    nt.links.new(ge.outputs["Generated"], sx.inputs[0])
    nt.links.new(sx.outputs["Z"], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.22
    m.cycles.emission_sampling = "NONE"
    return m


def cow(m, g):
    """A plastic cow on a green base. It has never moved."""
    wh, bk, pk = tin("cowW", "#fbf7ee", 0.8, 0.3), tin("cowB", "#1d1b20", 0.8, 0.3), tin("cowP", "#f2a0a0", 0.7, 0.35)
    K.lathe("cbase", [(0, 0.14), (1.05, 0.14), (1.12, 0.09), (1.12, 0), (0, 0)], (0, 0, 0), tin("cbase", "#3f9a3a", 0.8), g, seg=48)
    # along x, looking towards -y with its head
    K.clay("cowm", [("ball", (0.45, 0, 1.18), (0.52, 0.40, 0.44)), ("ball", (-0.40, 0, 1.20), (0.55, 0.42, 0.46)), ("ball", (0, 0, 1.15), (0.6, 0.41, 0.44))]
           + [("caps", (x, y, 0.95), (x * 1.04, y, 0.16), 0.14, 0.105) for x in (-0.68, 0.62) for y in (-0.22, 0.22)]
           + [("caps", (0.72, 0, 1.36), (1.02, -0.06, 1.62), 0.25, 0.19)], wh, voxel=0.035, smooth_it=5, parent=g)  # fmt: skip
    for p, s in (((-0.42, -0.385, 1.30), (0.26, 0.09, 0.22)), ((0.30, -0.38, 1.12), (0.20, 0.08, 0.17)), ((-0.05, -0.34, 1.44), (0.13, 0.10, 0.10)), ((-0.80, -0.24, 1.05), (0.10, 0.14, 0.14))):
        K.ball("cowp", s, p, bk, g, seg=24)
        K.ball("cowp", s, (-0.8 * p[0], -p[1], p[2] - 0.05), bk, g, seg=24)
    K.ball("udder", (0.17, 0.16, 0.12), (-0.38, 0, 0.74), pk, g, seg=20)
    h = K.empty("cowh", (1.10, -0.14, 1.72), g)
    h.rotation_euler = (0, 0, math.radians(24))
    K.clay("cowhm", [("ball", (0, 0, 0), (0.21, 0.24, 0.22)), ("caps", (0, -0.1, -0.02), (0, -0.34, -0.10), 0.17, 0.155)], wh, voxel=0.025, smooth_it=4, parent=h)
    K.ball("cowsn", (0.175, 0.12, 0.13), (0, -0.41, -0.13), pk, h, seg=24)
    K.ball("cowpt", (0.10, 0.12, 0.12), (0.12, -0.10, 0.10), bk, h, seg=20)
    for k in (-1, 1):
        K.ball("cown", (0.022, 0.02, 0.028), (k * 0.07, -0.522, -0.11), bk, h, seg=10)
        K.ball("cowe", (0.062, 0.05, 0.072), (k * 0.105, -0.215, 0.075), tin("cowEW", "#ffffff", 1, 0.2), h, seg=20)
        K.ball("cowe2", (0.034, 0.03, 0.042), (k * 0.105, -0.248, 0.072), bk, h, seg=16)
        K.ball("cowea", (0.15, 0.035, 0.075), (k * 0.29, 0.03, 0.10), wh if k > 0 else bk, h, seg=20, rot=(0, k * 0.3, 0))
        K.tube("cowho", [(k * 0.12, 0.02, 0.18), (k * 0.17, 0.0, 0.29), (k * 0.13, -0.03, 0.36)], 0.035, m["cream"], h, radii=[1, 0.8, 0.35])
    K.tube("cowtl", [(-0.92, 0, 1.38), (-1.06, 0.02, 1.0), (-1.02, 0.04, 0.62)], 0.032, wh, g)
    K.ball("cowtt", (0.07, 0.07, 0.12), (-1.02, 0.04, 0.56), bk, g, seg=14)


# ---------------------------------------------------------------- small things
def things(m):
    r = {}
    lv = r["lever"] = K.empty("lever", FAR)
    K.tube("lvs", [(0, 0, 0), (0, 0, 1.02)], 0.028, m["steel"], lv, kind="POLY")
    K.tube("lvh", [(0, 0, 0.92), (0, 0, 1.24)], 0.048, m["red"], lv, kind="POLY")
    K.ball("lvk", 0.068, (0, 0, 1.27), m["red"], lv, seg=24)
    b = r["leverb"] = K.empty("leverb", FAR)
    K.box("lvb", (0.46, 0.26, 0.18), (0, 0, 0.09), m["brass"], 0.03, b)
    K.box("lvb2", (0.30, 0.10, 0.10), (0, 0, 0.21), m["dark"], 0.03, b)
    r["tickets"] = []
    for i in range(5):
        t = K.empty("ticket", FAR)
        K.box("tk", (0.13, 0.004, 0.075), (0, 0, 0), K.mat("tkm%d" % (i % 3), ("#f6c94a", "#f08a7a", "#8fd0c0")[i % 3], 0.8), 0.001, t)
        K.box("tk2", (0.09, 0.006, 0.012), (0, 0, 0.012), m["dark"], 0.001, t)
        r["tickets"].append(t)
    mp = r["map"] = K.empty("map", FAR)
    K.sheet("mapm", lambda u, v: ((u - 0.5) * 0.62, 0.030 * abs(((u * 4) % 1) - 0.5) * 2, (v - 0.5) * 0.42), 48, 4, m["paper"], mp, thick=0.003, sub=0)
    K.tube("mapl", [(0.19 * math.cos(a), -0.012, 0.13 * math.sin(a)) for a in [i * math.pi / 10 for i in range(20)]], 0.009, m["red"], mp, cyclic=True)  # the line: a circle
    K.ball("mapt", (0.022, 0.012, 0.022), (0.19, -0.014, 0), m["blue"], mp, seg=12)
    r["scarf"] = []
    sm = P.cloth_mat("scarfT", "#d23a2a", "knit")
    for _ in range(6):
        e = K.empty("scarfs", FAR)
        e.rotation_mode = "QUATERNION"
        K.sheet("scf", lambda u, v: (0.055 * math.cos(2 * math.pi * u), 0.018 * math.sin(2 * math.pi * u), v), 16, 2, sm, e, sub=0)
        r["scarf"].append(e)
    su = r["case"] = []
    for i, c in enumerate(("leather", "green")):
        e = K.empty("case", FAR)
        K.box("csb", (0.62, 0.22, 0.42), (0, 0, 0), m[c], 0.04, e)
        for x in (-0.18, 0.18):
            K.box("css", (0.05, 0.235, 0.435), (x, 0, 0), m["dark" if i else "brass"], 0.01, e)
        K.tube("csh", [(-0.09, 0, 0.21), (-0.08, 0, 0.27), (0.08, 0, 0.27), (0.09, 0, 0.21)], 0.016, m["dark"], e)
        su.append(one(e, "casem"))
        su[-1] = e
    ch = r["chair"] = K.empty("chair", FAR)
    K.box("chs", (0.62, 0.50, 0.12), (0, 0, 0), m["seat"], 0.05, ch)
    K.box("chb", (0.62, 0.12, 0.62), (0, 0.24, 0.34), m["seat"], 0.05, ch)
    for x in (-0.26, 0.26):
        for y in (-0.2, 0.2):
            K.tube("chl", [(x, y, 0), (x, y, -0.36)], 0.028, m["wood"], ch, kind="POLY")
    st = r["stool"] = K.empty("stool", FAR)
    K.lathe("sts", [(0, 0.08), (0.24, 0.08), (0.27, 0.05), (0.25, 0), (0, 0)], (0, 0, 0.60), m["seat"], st, seg=32)
    for i in range(3):
        a = i * 2 * math.pi / 3 + 0.3
        K.tube("stl", [(0.12 * math.cos(a), 0.12 * math.sin(a), 0.6), (0.24 * math.cos(a), 0.24 * math.sin(a), 0)], 0.03, m["wood"], st, kind="POLY")
    sp = r["spy"] = K.empty("spy", FAR)
    sp.rotation_mode = "QUATERNION"
    K.lathe("spy1", [(0.030, 0), (0.034, 0.02), (0.034, 0.16), (0.044, 0.17), (0.044, 0.32), (0.052, 0.33), (0.052, 0.36), (0.0, 0.35)], (0, 0, 0), m["brass"], sp, seg=28)
    cap = r["cap"] = K.empty("capT", FAR)
    capm(cap, "#27406e", 1.0)
    # steam: soft balls the engine leaves behind
    sm2 = W.smoke("steamT", "#ffffff", 1.0, 1.7, 2.2)
    r["steam"] = [W.puff("steam", sm2, i, None) for i in range(16)]
    for o in r["steam"]:
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    r["dust"] = BL.puffs("dustT", "#e8dcc0", 8)
    return r


def capm(parent, colour, s):
    """An engine driver's cap (radius of the head = s)."""
    m = P.cloth_mat("capm" + colour[1:], colour)
    K.lathe("capc", [(0, 1.06), (0.55, 1.05), (0.98, 0.94), (1.16, 0.74), (1.13, 0.56), (1.04, 0.44), (1.03, 0.16), (0.98, 0.16), (0.98, 0.5), (0, 0.9)], (0, 0, 0), m, parent, scale=s, seg=48)
    K.sheet("capb", lambda u, v: ((1.05) * s * math.cos(2 * math.pi * u), 1.05 * s * math.sin(2 * math.pi * u), (0.16 + 0.24 * v) * s), 48, 3, P.cloth_mat("capb", "#16203a"), parent, thick=0.03 * s, sub=0)
    K.sheet("capv", lambda u, v: ((1.02 + 0.52 * v) * s * math.sin(math.radians(-62 + 124 * u)), -(1.02 + 0.52 * v * math.cos(math.radians(-62 + 124 * u)) ** 0.7) * s * math.cos(math.radians(-62 + 124 * u)), (0.20 - 0.16 * v) * s), 30, 8, K.mat("capvis", "#15151a", 0.25, coat=0.8), parent, thick=0.035 * s, sub=0)
    K.ball("capk", (0.13 * s, 0.05 * s, 0.13 * s), (0, -1.10 * s, 0.34 * s), K.mat("brassT", "#e0a83e", 0.18, metal=1.0), parent, seg=20)


def build():
    m = mats()
    r = things(m)
    r["m"] = m
    r["loco"], r["tender"] = loco(m), tender(m)
    r["cars"] = [carriage(m, c, f"car{i}", inside=i == 0, balcony=i == 3) for i, c in enumerate(("blue", "yellow", "orange", "green"))]
    ws = wheel(m, 0.40, m["dark"], 6)
    r["wheels"] = []
    for g, xs in [(r["tender"], (-0.95, 0.95))] + [(c, (-1.75, 1.75)) for c in r["cars"]]:
        for x in xs:
            for k in (-1, 1):
                r["wheels"].append((copy(ws, g["root"], (x, k * 0.78, 0.68), (0, 0, 0 if k < 0 else math.pi)), 0.40, k))
        for x in (-2.75, 2.75):
            if g is not r["tender"]:
                K.tube("coup", [(x - 0.25, 0, 0.8), (x + 0.25, 0, 0.8)], 0.06, m["steel"], g["root"], kind="POLY")
    country(m, r)
    sc = bpy.context.scene
    wd = bpy.data.worlds.new("w")
    sc.world = wd
    wd.use_nodes = True
    r["world_"] = wd.node_tree
    wd.node_tree.nodes["Background"].inputs[0].default_value = (*K.lin("#cfe4ff"), 1)
    sun = bpy.data.lights.new("sun", "SUN")
    sun.angle = math.radians(3.0)
    r["sun"] = K.link(bpy.data.objects.new("sun", sun))
    r["char"] = K.area("char", FAR, (0, 0, 0), 0.9, 10, "#ffe6c8")
    r["fill"] = K.area("fill", FAR, (0, 0, 0), 1.6, 10, "#d8e8ff")
    r["inl"] = K.point("inl", FAR, 0, "#ffca86", 0.12)
    r["fire"] = K.point("firel", FAR, 0, "#ff7a22", 0.18)
    return r
