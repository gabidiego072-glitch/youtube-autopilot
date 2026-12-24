"""The attic: one room with its roof, its furniture and its lamps, drawn once and used at every size."""

from __future__ import annotations

import math
import random
from pathlib import Path

import bmesh
import bpy
import numpy as np

from film3d.casa import plan as P
from film3d.lib import kit as K

V = K.V
W2, D, E, R, T, SL = P.W / 2, P.D, P.EAVE, P.RIDGE, P.WALL, P.SLAB
SLOPE = math.atan2(R - E, W2)  # of the roof
LOFT, LY = 2.62, 2.78  # height of the loft's floor, and where it begins
WIN = (1.12, 2.10, 1.05, 2.30)  # the window of the left wall: y0, y1, z0, z1
LEVELS = range(-3, 4)


def collection(name):
    return bpy.data.collections.new(name)


def move(obs, col):
    for o in obs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)


# ---------------------------------------------------------------- materials


def by_object(m, prop, sock="Emission Strength", a=0.0, b=1.0, order=False):
    """An input of the material that follows a number of the object (and, along a string, the place of each bulb)."""
    nt = m.node_tree
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type, at.attribute_name = "OBJECT", prop
    mr = nt.nodes.new("ShaderNodeMapRange")
    val = at.outputs["Fac"]
    if order:  # 1 where the light has already passed
        oa = nt.nodes.new("ShaderNodeAttribute")
        oa.attribute_type, oa.attribute_name = "GEOMETRY", "order"
        su = nt.nodes.new("ShaderNodeMath")
        su.operation = "SUBTRACT"
        nt.links.new(val, su.inputs[0])
        nt.links.new(oa.outputs["Fac"], su.inputs[1])
        ga = nt.nodes.new("ShaderNodeMath")
        ga.operation, ga.use_clamp = "MULTIPLY", True
        nt.links.new(su.outputs[0], ga.inputs[0])
        ga.inputs[1].default_value = 30.0
        val = ga.outputs[0]
    nt.links.new(val, mr.inputs["Value"])
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = a, b
    nt.links.new(mr.outputs["Result"], nt.nodes["Principled BSDF"].inputs[sock])
    return m


def paper():
    """Cream wallpaper with fine stripes and little sprigs."""
    m = K.mat("wallpaper", "#e9dcc3", 0.72)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    add = nt.nodes.new("ShaderNodeMath")  # x + y: works on every wall
    nt.links.new(sep.outputs[0], add.inputs[0])
    nt.links.new(sep.outputs[1], add.inputs[1])
    pp = nt.nodes.new("ShaderNodeMath")
    pp.operation, pp.inputs[1].default_value = "PINGPONG", 0.075
    nt.links.new(add.outputs[0], pp.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation, gt.inputs[1].default_value = "GREATER_THAN", 0.045
    nt.links.new(pp.outputs[0], gt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(gt.outputs[0], mx.inputs["Factor"])
    mx.inputs["A"].default_value = (*K.lin("#e6d8bd"), 1)
    mx.inputs["B"].default_value = (*K.lin("#cfd6c0"), 1)
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


def tiles():
    """Scalloped roof tiles, each of its own shade."""
    m = K.mat("tiles", "#a4523f", 0.55)
    nt = m.node_tree
    g, ramp = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(g.outputs["Random Per Island"], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].color, e[1].color = (*K.lin("#8e4a3c"), 1), (*K.lin("#c47a5e"), 1)
    nt.links.new(ramp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def enamel():
    m = K.mat("enamel", "#ffffff", 0.16, coat=0.6)
    nt = m.node_tree
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(oi.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


JEWELS = ["#e8142c", "#ff5a0a", "#ffb400", "#6cc21a", "#00a86b", "#00a6c8", "#1a5fe6", "#6a2be0", "#d81a9a"]


def jewel(i):
    """Colour of domino i: once round the wheel per room."""
    x = ((i + 31) % P.N) / P.N * len(JEWELS)  # warm ones in the dark, cool ones in the lit room
    a, b = JEWELS[int(x)], JEWELS[(int(x) + 1) % len(JEWELS)]
    f = K.ss(x % 1, 0, 1)
    return tuple(p + (q - p) * f for p, q in zip(K.lin(a), K.lin(b)))


# ---------------------------------------------------------------- shapes


def slabs(name, boxes, material, flat=True):
    """Many boxes in one mesh: (centre, size, 3x3 matrix or None)."""
    vs, fs = [], []
    for c, s, m in boxes:
        o = len(vs)
        for x in (-0.5, 0.5):
            for y in (-0.5, 0.5):
                for z in (-0.5, 0.5):
                    p = np.array((x * s[0], y * s[1], z * s[2]))
                    vs.append(tuple((m @ p if m is not None else p) + np.asarray(c)))
        fs += [tuple(o + k for k in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(material)
    return K.link(bpy.data.objects.new(name, me))


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array(((c, 0, s), (0, 1, 0), (-s, 0, c)))


def pentagon(name, y, th, material, hole=None):
    """The back wall: the outline of the house, with a round hole (x, z, radius)."""
    out = [(-W2 - T, -SL), (W2 + T, -SL), (W2 + T, E - 0.02), (0, R + 0.02 + T * 0.4), (-W2 - T, E - 0.02)]
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", th / 2
    for pts in [out] + ([[(hole[0] + hole[2] * math.cos(a), hole[1] + hole[2] * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]] if hole else []):
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for q, p in zip(sp.points, pts):
            q.co = (*p, 0, 1)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    me.transform(K.Matrix.Translation((0, y, 0)) @ K.Matrix.Rotation(math.radians(90), 4, "X"))
    me.materials.clear()
    me.materials.append(material)
    return K.link(bpy.data.objects.new(name, me))


def roof():
    white = K.scan("ceil_planks", "painted_plaster_wall", 1.6, tint="#f3ece0", fallback="#efe6d6", rough=0.7)
    oak = K.scan("beam", "oak_veneer_01", 1.2, tint="#d8b48c", fallback="#a9774a", rough=0.5)
    L = math.hypot(W2, R - E)
    over, front = 0.26, 0.10
    y0, y1 = -front, D + T + front
    for sg in (-1, 1):
        a = sg * SLOPE  # rotation about y that lays x along the slope
        m = ry(a)
        d = m @ np.array((sg * 1.0, 0, 0))  # down the slope
        n = m @ np.array((0, 0, 1.0))
        top = np.array((0, 0, R))
        c = top + d * (L + over) / 2 + n * 0.055
        K.box(f"slope{sg}", (L + over + 0.05, y1 - y0, 0.10), (c[0], (y0 + y1) / 2, c[2]), white, 0.01, rot=(0, a, 0))
        # planks inside: thin grooves are drawn by narrow boards
        bs = []
        for k in range(int(L / 0.24)):
            q = top + d * (0.12 + 0.24 * k) - n * 0.004
            bs.append((np.array((q[0], D / 2, q[2])), (0.228, D, 0.02), m))
        slabs(f"boards{sg}", bs, white)
        for y in (0.95, 2.05, 3.15, 4.1):
            q = top + d * (L / 2) - n * 0.06
            K.box(f"rafter{sg}{y}", (L, 0.12, 0.13), (q[0], y, q[2]), oak, 0.012, rot=(0, a, 0))
        shingles(f"tiles{sg}", top, d, n, L + over, y0, y1)
    # a chimney at the back
    brick = K.scan("brick", "brick_4", 0.9, fallback="#9a5a48", rough=0.85)
    K.box("chim", (0.46, 0.46, 1.5), (-1.05, 3.5, 5.15), brick, 0.01)
    K.box("chimtop", (0.58, 0.58, 0.10), (-1.05, 3.5, 5.92), K.mat("trim", "#f2ebdf", 0.38, coat=0.15), 0.02)
    K.lathe("pot", [(0.0, 0.0), (0.13, 0.0), (0.11, 0.24), (0.14, 0.26), (0.14, 0.30), (0.09, 0.30), (0.08, 0.05), (0, 0.05)], (-1.05, 3.5, 5.96), K.mat("tiles"), seg=24)
    K.box("ridgebeam", (0.13, D, 0.18), (0, D / 2, R - 0.16), oak, 0.014)
    K.tube("ridge", [(0, y0 - 0.02, R + 0.13), (0, D / 2, R + 0.13), (0, y1 + 0.02, R + 0.13)], 0.075, tiles(), kind="POLY")


def shingles(name, top, d, n, length, y0, y1):
    """Rows of rounded tiles from the eaves to the ridge."""
    w, step, th = 0.17, 0.165, 0.022
    shape = [(-0.5, 0.0), (0.5, 0.0)] + [(0.5 * math.cos(t), 0.72 + 0.42 * math.sin(t)) for t in np.linspace(0, math.pi, 9)]
    rng = random.Random(4)
    vs, fs = [], []
    rows = int(length / step) + 1
    for r in range(rows):
        s = length - 0.02 - (r + 1) * step + 0.0
        off = (r % 2) * w / 2
        for k in range(-1, int((y1 - y0) / w) + 1):
            y = y0 + (k + 0.5) * w + off
            if not y0 - 0.02 < y < y1 + 0.02:
                continue
            o = len(vs)
            lift = rng.uniform(0, 0.006)
            for up in (0, 1):
                for px, pz in shape:
                    along = max(s, 0.0) + pz * (step + 0.06)
                    q = top + d * along + n * (0.108 + 0.034 * pz + th * up + lift)
                    vs.append((q[0], y + px * (w - 0.008), q[2]))
            c = len(shape)
            fs.append(tuple(range(o + c, o + 2 * c)))
            fs += [(o + i, o + (i + 1) % c, o + c + (i + 1) % c, o + c + i) for i in range(c)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(tiles())
    return K.link(bpy.data.objects.new(name, me))


def walls():
    wall = paper()
    trim = K.mat("trim", "#f2ebdf", 0.38, coat=0.15)
    side = K.mat("clapboard", "#8fb3a6", 0.5, coat=0.1, bump=(60, 0.05))
    dado = K.mat("dado", "#eee6d8", 0.42, coat=0.1)
    y0, y1, z0, z1 = WIN
    for sg in (-1, 1):
        x = sg * (W2 + T / 2)
        parts = [(0, D, -SL, E)] if sg > 0 else [(0, y0, -SL, E), (y1, D, -SL, E), (y0, y1, -SL, z0), (y0, y1, z1, E)]
        for i, (a, b, c, d) in enumerate(parts):
            K.box(f"wall{sg}{i}", (T, b - a, d - c), (x, (a + b) / 2, (c + d) / 2), wall, 0)
        rows = []  # boards outside
        z = -SL + 0.02
        while z < E - 0.06:
            for a, b in [(0, D + T)] if sg > 0 or not (z + 0.15 > z0 - 0.02 and z < z1 + 0.02) else [(0, y0), (y1, D + T)]:
                rows.append((np.array((sg * (W2 + T + 0.018), (a + b) / 2, z + 0.085)), (0.022, b - a, 0.185), ry(-sg * 0.10)))
            z += 0.165
        slabs(f"clap{sg}", rows, side)
        # dado, rail and skirting inside
        K.box(f"dado{sg}", (0.025, D, 0.86), (sg * (W2 - 0.012), D / 2, 0.43), dado, 0.004)
        K.box(f"rail{sg}", (0.05, D, 0.05), (sg * (W2 - 0.025), D / 2, 0.88), trim, 0.012)
        K.box(f"skirt{sg}", (0.045, D, 0.13), (sg * (W2 - 0.022), D / 2, 0.065), trim, 0.012)
        for k in range(5):
            K.box(f"panel{sg}{k}", (0.03, 0.70, 0.52), (sg * (W2 - 0.024), 0.48 + 0.87 * k, 0.46), dado, 0.018)
    pentagon("back", D + T / 2, T, wall, (0, 4.22, 0.40))
    K.box("dadoB", (P.W, 0.025, 0.86), (0, D - 0.012, 0.43), dado, 0.004)
    K.box("railB", (P.W, 0.05, 0.05), (0, D - 0.025, 0.88), trim, 0.012)
    K.box("skirtB", (P.W, 0.045, 0.13), (0, D - 0.022, 0.065), trim, 0.012)
    for k in range(5):
        K.box(f"panelB{k}", (0.70, 0.03, 0.52), (-1.74 + 0.87 * k, D - 0.024, 0.46), dado, 0.018)
    # round window of the gable
    K.lathe("rose", [(0.38, -0.09), (0.47, -0.09), (0.49, -0.07), (0.49, 0.07), (0.47, 0.09), (0.38, 0.09), (0.36, 0.07), (0.36, -0.07), (0.38, -0.09)], (0, D + T / 2, 4.22), trim, rot=(math.radians(90), 0, 0), seg=48)
    K.box("rose1", (0.74, 0.03, 0.03), (0, D + T / 2, 4.22), trim, 0.006)
    K.box("rose2", (0.03, 0.03, 0.74), (0, D + T / 2, 4.22), trim, 0.006)
    # window of the left wall, with its sill and shutters
    x, yc, zc = -W2 - T / 2, (y0 + y1) / 2, (z0 + z1) / 2
    for i, (dy, dz, sy, sz) in enumerate(((0, z1 - zc, y1 - y0 + 0.16, 0.09), (0, z0 - zc, y1 - y0 + 0.16, 0.09), (y1 - yc, 0, 0.09, z1 - z0), (y0 - yc, 0, 0.09, z1 - z0))):
        K.box(f"frame{i}", (T + 0.10, sy, sz), (x, yc + dy, zc + dz), trim, 0.012)
    K.box("mull1", (0.035, 0.035, z1 - z0), (x, yc, zc), trim, 0.006)
    for i in (-1, 1):
        K.box(f"mull2{i}", (0.035, y1 - y0, 0.03), (x, yc, zc + i * 0.21), trim, 0.006)
    K.box("sill", (0.24, y1 - y0 + 0.24, 0.045), (-W2 + 0.05, yc, z0 - 0.03), trim, 0.012)
    shut = K.mat("shutter", "#c7654f", 0.45, coat=0.15)
    for i in (-1, 1):
        K.box(f"shut{i}", (0.035, 0.44, z1 - z0 + 0.06), (-W2 - T - 0.055, yc + i * (0.5 * (y1 - y0) + 0.29), zc), shut, 0.01)
        slabs(f"slats{i}", [(np.array((-W2 - T - 0.078, yc + i * (0.5 * (y1 - y0) + 0.29), z0 + 0.08 + 0.085 * k)), (0.02, 0.34, 0.06), ry(0.5)) for k in range(14)], shut)
    # the front: white boards that draw the outline of the house, and corner posts
    for sg in (-1, 1):
        K.box(f"post{sg}", (T + 0.07, 0.07, E + SL + 0.02), (sg * (W2 + T / 2), -0.02, (E - SL) / 2), trim, 0.014)
        L = math.hypot(W2, R - E) + 0.30
        a = sg * SLOPE
        d = ry(a) @ np.array((sg * 1.0, 0, 0))
        n = ry(a) @ np.array((0, 0, 1.0))
        c = np.array((0, 0, R)) + d * (L / 2 - 0.02) + n * 0.02
        K.box(f"barge{sg}", (L, 0.05, 0.22), (c[0], -0.125, c[2]), trim, 0.014, rot=(0, a, 0))
    K.box("base", (P.W + 2 * T + 0.10, D + T + 0.10, SL), (0, (D + T) / 2 - 0.01, -SL / 2), trim, 0.02)


def floor():
    wood = K.scan("floor", "herringbone_parquet", 1.7, tint="#ffffff", fallback="#b8844f", rough=0.35, bump=0.6, coat=0.25)
    for n in wood.node_tree.nodes:
        if n.type == "MIX":  # a clear honey oak: the dominoes stand out on it
            n.clamp_result = False
            n.inputs["B"].default_value = (1.22, 0.98, 0.72, 1)
    wood.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = 0.12
    K.box("floor", (P.W, D, 0.02), (0, D / 2, -0.01 + 0.0005), wood, 0)


def loft():
    oak = K.scan("beam", "oak_veneer_01", 1.2)
    trim = K.mat("trim")
    K.box("loft", (P.W, D - LY, 0.09), (0, (D + LY) / 2, LOFT - 0.045), oak, 0.008)
    K.box("loftbeam", (P.W, 0.12, 0.17), (0, LY - 0.03, LOFT - 0.075), oak, 0.016)
    for x in (-1.45, 0.0, 1.45):
        K.box(f"joist{x}", (0.09, D - LY - 0.1, 0.10), (x, (D + LY) / 2, LOFT - 0.13), oak, 0.01)
    x0, x1 = -W2, 1.35
    K.box("handrail", (x1 - x0, 0.07, 0.05), ((x0 + x1) / 2, LY + 0.02, LOFT + 0.62), trim, 0.014)
    for k in range(18):
        x = x0 + 0.09 + (x1 - x0 - 0.14) * k / 17
        K.lathe(f"bal{k}", [(0.020, 0.0), (0.020, 0.07), (0.013, 0.09), (0.021, 0.20), (0.024, 0.30), (0.013, 0.42), (0.020, 0.47), (0.020, 0.60)], (x, LY + 0.02, LOFT), trim, seg=12)
    K.box("newel", (0.08, 0.08, 0.74), (x1 + 0.02, LY + 0.02, LOFT + 0.37), trim, 0.014)
    # ladder on the right
    a, b = V((1.72, 1.98, 0.0)), V((1.72, LY - 0.09, LOFT + 0.42))
    d = b - a
    tilt = math.atan2(d.y, d.z)
    for dx in (-0.21, 0.21):
        c = (a + b) / 2 + V((dx, 0, 0))
        K.box(f"stile{dx}", (0.045, 0.085, d.length), c, oak, 0.012, rot=(-tilt, 0, 0))
    for k in range(10):
        c = a + d * ((k + 0.8) / 11.2)
        K.box(f"rung{k}", (0.40, 0.095, 0.03), c, oak, 0.01)


def bed():
    """A mattress on the loft with a thick quilt and pillows."""
    linen = K.scan("linen", "rough_linen", 0.7, tint="#f1ebe0", fallback="#ece4d6", rough=0.85)
    quilt = K.scan("quilt", "fabric_pattern_05", 0.8, tint="#e8b9a8", fallback="#c98f80", rough=0.9)
    x0, x1, y0, y1, z = -0.95, 1.05, 3.20, 4.30, LOFT
    K.box("matt", (x1 - x0, y1 - y0, 0.26), ((x0 + x1) / 2, (y0 + y1) / 2, z + 0.14), linen, 0.09, seg=5)

    def fn(u, v):
        x, y = x0 + 0.55 + (x1 - x0 - 0.50) * u, y0 - 0.16 + (y1 - y0 + 0.2) * v
        fall = max(0.0, (y0 + 0.02 - y) / 0.18)
        puff = 0.035 * abs(math.sin(math.pi * 5 * u)) ** 0.5 * abs(math.sin(math.pi * 4 * v)) ** 0.5
        wave = 0.018 * math.sin(9 * x + 3 * y) * math.cos(5 * y - 2 * x)
        return (x, max(y, y0 - 0.05), z + 0.30 + puff + wave - 0.22 * fall)

    K.sheet("quilt", fn, 80, 48, quilt, thick=0.03, sub=1)


def teddy(loc, rot, k):
    fur = K.mat("fur", "#b27a45", 0.95, sheen=0.9, bump=(90, 0.5))
    pale = K.mat("furpale", "#e3c79f", 0.95, sheen=0.9, bump=(90, 0.4))
    dark = K.mat("nose", "#1b1412", 0.25, coat=0.5)
    e = K.empty("teddy", loc)
    e.rotation_euler, e.scale = rot, (k, k, k)
    K.clay("tbody", [
        ("ball", (0, 0, 0.30), (0.21, 0.18, 0.26)), ("ball", (0, -0.03, 0.68), (0.20, 0.18, 0.18)),
        ("ball", (-0.16, 0.0, 0.84), (0.075, 0.045, 0.075)), ("ball", (0.16, 0.0, 0.84), (0.075, 0.045, 0.075)),
        ("caps", (-0.19, -0.04, 0.46), (-0.27, -0.20, 0.25), 0.075, 0.07), ("caps", (0.19, -0.04, 0.46), (0.27, -0.20, 0.25), 0.075, 0.07),
        ("caps", (-0.13, -0.10, 0.11), (-0.20, -0.42, 0.09), 0.10, 0.09), ("caps", (0.13, -0.10, 0.11), (0.20, -0.42, 0.09), 0.10, 0.09),
    ], fur, voxel=0.014, smooth_it=6, parent=e)  # fmt: skip
    K.ball("tsnout", (0.095, 0.085, 0.075), (0, -0.185, 0.645), pale, e)
    K.ball("tbelly", (0.15, 0.06, 0.18), (0, -0.145, 0.30), pale, e)
    for sg in (-1, 1):
        K.ball(f"tfoot{sg}", (0.075, 0.03, 0.075), (sg * 0.20, -0.505, 0.10), pale, e)
        K.ball(f"tear{sg}", (0.045, 0.025, 0.045), (sg * 0.16, -0.035, 0.84), pale, e)
        K.ball(f"teye{sg}", 0.021, (sg * 0.075, -0.195, 0.735), dark, e)
    K.ball("tnose", (0.034, 0.024, 0.026), (0, -0.262, 0.68), dark, e)
    bow = K.mat("bow", "#c22a35", 0.55, sheen=0.4)
    for sg in (-1, 1):
        K.ball(f"tbow{sg}", (0.075, 0.03, 0.045), (sg * 0.07, -0.20, 0.50), bow, e, rot=(0, sg * 0.35, 0))
    K.ball("tknot", 0.03, (0, -0.215, 0.50), bow, e)


def props():
    p = str(Path(__file__).parent / "props.blend")
    with bpy.data.libraries.load(p) as (s, d):
        d.objects = [n for n in s.objects if n.startswith("P_")]
    return {o.name[2:]: o for o in d.objects}


def furniture():
    pr = props()

    def put(n, loc, rot=0.0, k=1.0, tilt=(0, 0)):
        o = bpy.data.objects.new(n, pr[n].data)
        o.location, o.scale = loc, (k, k, k)
        o.rotation_euler = (tilt[0], tilt[1], math.radians(rot))
        return K.link(o)

    y = D - 0.21
    sx = 1.02
    put("shelf", (sx, y, 0), 0, 1.12)
    # books and toys on it: cells of 0.36 m, floors every 0.385 m
    cell = lambda c, r: (sx - 0.385 + 0.385 * c, y - 0.02, 0.055 + 0.43 * r)  # noqa: E731
    for c, r, n in ((0, 1, "books_0"), (1, 2, "books_3"), (2, 1, "books_2"), (0, 3, "books_5"), (2, 3, "books_1"), (1, 1, "encyclopedia")):
        x, yy, z = cell(c, r)
        put(n, (x, yy - 0.02, z), 0, 0.58 if n == "encyclopedia" else 1.0)
    for c, r, n, k, rot in ((1, 3, "elephant", 2.0, -30), (0, 2, "horse", 1.25, 25), (2, 2, "clock", 1.5, -10)):
        x, yy, z = cell(c, r)
        put(n, (x, yy - 0.05, z), rot, k)
    put("ship", (sx - 0.18, y, 1.745), 90, 1.0)
    put("vase", (sx + 0.38, y, 1.745), 0, 0.85)
    put("chair", (-1.36, 3.42, 0), 38, 0.95)
    put("pillow_b", (-1.40, 3.50, 0.47), 38, 0.8, (math.radians(-18), 0))
    put("plant", (1.78, 0.62, 0), 40, 0.92)
    put("bigleaf", (-1.80, 1.58, 0), 0, 0.88)
    put("night", (1.93, 1.42, 0), 90, 0.82)
    put("basket", (-0.62, 4.05, 0), 12, 1.25)
    put("football", (-0.70, 4.03, 0.05), 0, 0.95)
    put("duck", (-0.42, 3.98, 0.06), -160, 0.8)
    put("ukulele", (-1.98, 2.42, 0), 90, 1.7, (math.radians(-9), 0))
    put("lantern", (1.95, 1.42, 0.505), 60, 0.72)
    put("paint_b", (-0.72, D - 0.055, 1.28), 0, 1.0)
    put("paint_a", (W2 - 0.02, 1.35, 1.35), -90, 1.35)
    put("oval", (-W2 + 0.025, 2.72, 1.32), 90, 1.1)
    put("pillow_a", (0.72, 3.98, LOFT + 0.27), 100, 0.9, (math.radians(-10), 0))
    teddy((-1.26, 3.24, 0.44), (math.radians(-6), 0, math.radians(38)), 0.72)


def melt(col):
    """One mesh out of all the things of a collection: rays cross the rooms inside rooms much faster. Each thing keeps
    its own texture coordinates in the attribute `lc` (moved at random, so two boards never look the same)."""
    bpy.context.view_layer.update()
    sc = bpy.context.scene.collection
    for o in col.objects:
        sc.objects.link(o)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    rng = random.Random(3)
    new = []
    for o in [o for o in col.objects if o.type in ("MESH", "CURVE")]:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        n = len(me.vertices)
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        whole = me.materials and me.materials[0] and me.materials[0].name in ("wallpaper", "floor", "clapboard")
        mw = np.array(o.matrix_world)
        lc = co @ mw[:3, :3].T + mw[:3, 3] if whole else co * np.array(o.matrix_world.to_scale()) + np.array([rng.uniform(0, 9) for _ in range(3)])
        if me.materials and me.materials[0] and me.materials[0].name == "beam":  # the grain runs along each piece of wood
            size = np.ptp(co * np.array(o.matrix_world.to_scale()), axis=0)
            long, uv = int(size.argmax()), me.uv_layers.new(name="UVMap")
            du, dv = rng.uniform(0, 9), rng.uniform(0, 9)
            for f in me.polygons:
                cross = next(k for k in np.argsort([abs(x) for x in f.normal]) if k != long)
                for li in f.loop_indices:
                    c = co[me.loops[li].vertex_index]
                    uv.data[li].uv = (c[cross] + du, c[long] + dv)
        at = me.attributes.new("lc", "FLOAT_VECTOR", "POINT")
        at.data.foreach_set("vector", lc.astype(np.float32).ravel())
        me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            me.flip_normals()
        q = bpy.data.objects.new("m", me)
        sc.objects.link(q)
        new.append(q)
        if me.uv_layers:
            me.uv_layers.active.name = "UVMap"
    with bpy.context.temp_override(active_object=new[0], selected_editable_objects=new, object=new[0]):
        bpy.ops.object.join()
    one = new[0]
    one.name = "ROOMMESH"
    for o in list(col.objects):
        bpy.data.objects.remove(o)
    move([one], col)
    for m in one.data.materials:
        if not m or not m.use_nodes:
            continue
        nt = m.node_tree
        if m.name == "beam":
            for x in nt.nodes:
                if x.type == "TEX_IMAGE":
                    x.projection = "FLAT"
                elif x.type == "MAPPING":
                    uv = nt.nodes.new("ShaderNodeUVMap")
                    uv.uv_map = "UVMap"
                    nt.links.new(uv.outputs[0], x.inputs["Vector"])
            continue
        for tc in [x for x in nt.nodes if x.type == "TEX_COORD"]:
            for name in ("Object", "Generated"):
                for ln in list(tc.outputs[name].links):
                    a = nt.nodes.new("ShaderNodeAttribute")
                    a.attribute_type, a.attribute_name = "GEOMETRY", "lc"
                    nt.links.new(a.outputs["Vector"], ln.to_socket)
    print("room", len(one.data.polygons), "faces", len(one.data.materials), "materials", flush=True)


# ---------------------------------------------------------------- light and what changes from room to room


def outline(step=0.215):
    """Places of the bulbs: from the button's corner up the front, over the roof and down the other side."""
    x, z = W2 + T / 2, E + 0.02
    pts = [V((x, -0.075, 0.12)), V((x, -0.075, z - 0.12)), V((0, -0.175, R + 0.02)), V((-x, -0.075, z - 0.12)), V((-x, -0.075, 0.12))]
    res = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, round((b - a).length / step))
        for k in range(n):
            u = k / n
            q = a.lerp(b, u)
            slack = 0.045 * abs(math.sin(math.pi * u * max(1, round((b - a).length / 0.86))))
            q.z -= slack if abs(b.x - a.x) > 0.1 else 0
            q.x += 0.35 * slack * (1 if k % 2 else -1) if abs(b.x - a.x) <= 0.1 else 0
            res.append(q)
    return [*res, pts[-1]]


def loftline():
    return [V((-W2 + 0.05 + (P.W - 0.1) * k / 22, LY - 0.115, LOFT - 0.05 - 0.10 * abs(math.sin(math.pi * k / 22 * 4)))) for k in range(23)]


def bulbs():
    """(bulbs mesh with their place along the string, wire)."""
    m = K.mat("bulb", "#ffd9a0", 0.25)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*K.lin("#ff9d3a"), 1)
    by_object(m, "run", a=0.0, b=17.0, order=True)
    m.cycles.emission_sampling = "NONE"
    pts = [(p, i / 62) for i, p in enumerate(outline())]
    pts += [(p, 0.25 + 0.6 * i / 22) for i, p in enumerate(loftline())]
    bm = bmesh.new()
    lay = bm.verts.layers.float.new("order")
    for p, o in pts:
        r = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.030)
        for v in r["verts"]:
            v.co = V((v.co.x, v.co.y, v.co.z * 1.25)) + p
            v[lay] = min(o, 0.96)
    me = bpy.data.meshes.new("bulbs")
    bm.to_mesh(me)
    bm.free()
    K.smooth(me)
    me.materials.append(m)
    return me


def wires(col):
    w = K.mat("wire", "#2b2a26", 0.5)
    a = K.tube("wire1", [(p.x, p.y + 0.012, p.z + 0.03) for p in outline()], 0.007, w, kind="POLY", res=2)
    b = K.tube("wire2", [(p.x, p.y + 0.012, p.z + 0.03) for p in loftline()], 0.007, w, kind="POLY", res=2)
    bx, by, bz, br = P.side()[1]
    c = V((bx, by, bz)) + V(P.C)
    e = V((W2 - 0.06, 0.10, 0.012))
    pts = [c + V((br * 0.9, 0, 0.014)), c + V((0.35, -0.06, 0.012)), c + V((0.8, 0.05, 0.012)), V((1.5, 0.10, 0.012)), e, V((W2 + 0.02, 0.0, 0.03)), V((W2 + T / 2, -0.07, 0.12))]
    d = K.tube("cord", pts, 0.011, w, res=3)
    return [a, b, d]


def button(col):
    """Its fixed part. The cap is made once per room (it goes down and lights up)."""
    bx, by, _, r = P.side()[1]
    c = V((bx, by, 0)) + V((P.C[0], P.C[1], 0))
    brass = K.mat("brass", "#d9a441", 0.22, metal=1.0)
    ob = K.lathe("ring", [(0, 0), (1.18 * r, 0), (1.22 * r, 0.02 * r), (1.22 * r, 0.16 * r), (1.12 * r, 0.24 * r), (0.98 * r, 0.24 * r), (0.95 * r, 0.12 * r), (0, 0.12 * r)], c, brass, seg=48)
    return [ob], c, r


def cap(r):
    m = K.mat("cap", "#e01522", 0.2, coat=0.6)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*K.lin("#ff2418"), 1)
    by_object(m, "lamp", a=0.55, b=3.0)  # it waits glowing in the dark
    m.cycles.emission_sampling = "NONE"
    ob = K.lathe("cap", [(0, 0.52 * r), (0.35 * r, 0.50 * r), (0.68 * r, 0.42 * r), (0.86 * r, 0.28 * r), (0.90 * r, 0.10 * r), (0.90 * r, -0.05 * r), (0, -0.05 * r)], (0, 0, 0), m, seg=40)
    me = ob.data
    bpy.data.objects.remove(ob)
    return me


GLOBE = V((-0.25, 1.62, 3.62))


def globe():
    m = K.mat("opal", "#fff4e2", 0.35)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*K.lin("#ffc27a"), 1)
    by_object(m, "lamp", a=0.0, b=7.0)
    m.cycles.emission_sampling = "NONE"
    ob = K.ball("globe", 0.23, (0, 0, 0), m, seg=48)
    me = ob.data
    me.transform(K.Matrix.Scale(0.23, 4))
    bpy.data.objects.remove(ob)
    return me


def dominoes():
    """Twelve real dominoes with white dots, standing on the middle of the front edge of their base; height 1."""
    en, dot = enamel(), K.mat("dot", "#fffaf0", 0.3, coat=0.4)
    w, d = P.WD, P.TH
    spots = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (-1, -1), (1, -1), (0, 0)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}
    rng = random.Random(8)
    res = []
    for k in range(13):
        ww = w * 2.35 if k == 12 else w
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(d, ww, 1.0), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(-d / 2, 0, 0.5), verts=bm.verts)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.028, segments=4, profile=0.6, affect="EDGES")
        for f in bm.faces:
            f.smooth = True
        a, b = rng.randint(1, 6), rng.randint(1, 6)
        for face, x in ((1, 0.0), (-1, -d)):
            marks = [(sy, sz, 0.048) for half, n in ((0.25, a), (0.75, b)) for sy, sz in [(q[0] * 0.125, half + q[1] * 0.125) for q in spots[n]]]
            for y, z, r in marks:
                ring = [bm.verts.new((x + face * 0.004, y + r * math.cos(t), z + r * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
                f = bm.faces.new(ring if face > 0 else ring[::-1])
                f.material_index = 1
            hw, hz = ww * 0.36, 0.008
            q = [bm.verts.new((x + face * 0.004, sy * hw, 0.5 + sz * hz)) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = bm.faces.new(q if face > 0 else q[::-1])
            f.material_index = 1
        me = bpy.data.meshes.new(f"domino{k}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(en)
        me.materials.append(dot)
        res.append(me)
    return res


def build():
    """Everything. Returns what the camera script has to move at each frame."""
    for f in (floor, walls, roof, loft, bed, furniture):
        f()
    room = collection("ROOM")
    room.instance_offset = V(P.C)
    fixed, bc, br = button(room)
    wires(room)
    move(list(bpy.context.scene.collection.objects), room)
    brass = K.mat("brass")
    cord = [K.lathe("collar", [(0, 0.30), (0.05, 0.30), (0.075, 0.22), (0.075, 0.19), (0, 0.19)], GLOBE, brass, seg=32), K.tube("flex", [GLOBE + V((0, 0, 0.28)), V((GLOBE.x, GLOBE.y, R - 0.45))], 0.009, K.mat("wire"), kind="POLY")]
    move(cord, room)
    melt(room)
    # per room: the instance, the bulbs, the globe, the cap and its lights
    mb, mg, mc = bulbs(), globe(), cap(br)
    lev = {}
    for n in LEVELS:
        e = K.empty(f"L{n}")
        e.rotation_mode = "QUATERNION"
        i = bpy.data.objects.new(f"room{n}", None)
        i.instance_type, i.instance_collection = "COLLECTION", room
        K.link(i, e)
        o = {"root": e}
        for k, me, loc in (("bulbs", mb, V((0, 0, 0))), ("globe", mg, GLOBE), ("cap", mc, bc)):
            q = bpy.data.objects.new(f"{k}{n}", me)
            q.location = loc - V(P.C)
            q["run"], q["lamp"] = 0.0, 0.0
            o[k] = K.link(q, e)
        o["cap0"] = o["cap"].location.copy()
        o["lights"] = lights(n, e)
        o["lamps"] = [x for x in e.children if x.type == "LIGHT"]
        lev[n] = o
    meshes = dominoes()
    line = {}
    for i in range(-2 * P.N, 3 * P.N):
        ob = bpy.data.objects.new(f"d{i}", meshes[12 if i % P.N == P.SPLIT else (i % P.N * 7) % 12])
        ob.color = (*jewel(i), 1)
        ob.rotation_mode = "QUATERNION"
        line[i] = K.link(ob)
    sides = {}
    for n in (-2, -1, 0, 1, 2):
        for k in range(P.SIDE):
            ob = bpy.data.objects.new(f"s{n}_{k}", meshes[(k * 5 + 3) % 12])
            ob.color = (*jewel(P.SPLIT + 1 + k), 1)
            ob.rotation_mode = "QUATERNION"
            sides[n, k] = K.link(ob)
    return lev, line, sides


def only_window(li, turn, src):
    """The moon shines through the window only: without this it paints a round spot on the wall outside."""
    li.use_nodes = True
    nt = li.node_tree
    new, link = nt.nodes.new, nt.links.new
    way = new("ShaderNodeTexCoord").outputs["Normal"]

    def math_(op, a, b):
        q = new("ShaderNodeMath")
        q.operation = op
        for k, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                q.inputs[k].default_value = v
            else:
                link(v, q.inputs[k])
        return q.outputs[0]

    d = []
    for r in turn:  # the direction of the ray, in the room
        q = new("ShaderNodeVectorMath")
        q.operation = "DOT_PRODUCT"
        link(way, q.inputs[0])
        q.inputs[1].default_value = r
        d.append(q.outputs["Value"])
    far, tot = -W2 - T - src.x, 1.0
    for axis, lo, hi in ((1, WIN[0], WIN[1]), (2, WIN[2], WIN[3])):  # where it goes through the wall
        off = math_("MULTIPLY", math_("DIVIDE", d[axis], d[0]), far)
        off = math_("ABSOLUTE", math_("SUBTRACT", off, (lo + hi) / 2 - src[axis]), 0.0)
        q = new("ShaderNodeMapRange")
        q.interpolation_type = "SMOOTHSTEP"
        link(off, q.inputs["Value"])
        q.inputs["From Min"].default_value, q.inputs["From Max"].default_value = (hi - lo) / 2 - 0.05, (hi - lo) / 2
        q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = 1.0, 0.0
        tot = math_("MULTIPLY", q.outputs["Result"], tot)
    link(tot, nt.nodes["Emission"].inputs["Strength"])


def lights(n, root):
    """[(light, energy for a room of size 1, 'moon' or 'lamp' or 'string')]. They hang from the room, turned with it."""
    c = V(P.C)
    y, z = (WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2
    res = []
    w = V((-W2 - T / 2, y, z))
    aim = V((0.62, 1.42, 0.0))
    src = w + (w - aim).normalized() * 3.0
    li = bpy.data.lights.new(f"moon{n}", "SPOT")
    li.spot_size, li.spot_blend, li.color, li.shadow_soft_size = math.radians(33), 0.25, K.lin("#6592ff"), 0.035
    ob = K.link(bpy.data.objects.new(f"moon{n}", li), root)
    ob.location = src - c
    ob.rotation_euler = (aim - src).to_track_quat("-Z", "Y").to_euler()
    only_window(li, ob.rotation_euler.to_matrix(), src)
    res.append((li, 7000.0, "moon"))
    f = K.area(f"sky{n}", V((0.2, -0.9, 4.6)) - c, V((0, 2.4, 0.6)) - c, 2.6, 1.0, "#5f8cff", parent=root)
    f.visible_glossy = False
    res.append((f.data, 150.0, "moon"))
    g = K.area(f"rose{n}", V((0, D + T + 0.35, 4.6)) - c, V((0, 1.2, 1.2)) - c, 0.7, 1.0, "#9dbcff", parent=root)
    g.visible_glossy = False
    res.append((g.data, 120.0, "moon"))
    p = K.point(f"lamp{n}", GLOBE - c, 1.0, "#ffcf9c", 0.23, parent=root)
    p.visible_glossy = False
    res.append((p.data, 270.0, "lamp"))
    for sg in (-1, 1):
        a = V((sg * W2 * 0.5, 0.05, (E + R) / 2 - 0.10))
        q = K.area(f"gable{n}{sg}", a - c, V((0, 1.6, 0.6)) - c, 0.12, 1.0, "#ffbd78", "RECTANGLE", root)
        q.data.size, q.data.size_y = 3.0, 0.10
        q.rotation_euler = V((0, 1.0, -1.25)).to_track_quat("-Z", "Y").to_euler()
        q.visible_glossy = False
        res.append((q.data, 60.0, "string"))
    q = K.area(f"under{n}", V((0, LY - 0.16, LOFT - 0.16)) - c, V((0, LY + 0.5, 0.3)) - c, 0.12, 1.0, "#ffbd78", "RECTANGLE", root)
    q.data.size, q.data.size_y = 4.0, 0.08
    q.visible_glossy = False
    res.append((q.data, 85.0, "string"))
    return res
