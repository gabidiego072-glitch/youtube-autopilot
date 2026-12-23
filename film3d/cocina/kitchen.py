"""The real kitchen seen by someone ten centimetres tall (1 unit = 10 cm). The worktop is z = 0, x to the right,
the tiled wall at y = 5, the room (and the baker) at y < -5."""

import math
import random
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from film3d.lib import kit as K
from render_engines.core import assets

V = Vector
H = Path(__file__).parent
BOARD = V((-2.6, 1.2, 0))
BOARD_TOP = 0.82
BOWL = V((-6.5, 1.2, 0))
PIVOT = V((0.6, 1.2, 0))  # the lime under the spoon
PIV_H, ARM_B, ARM_H = 0.52, 1.90, 0.88  # height of the pivot, spoon arm to the bowl end and to the handle end
A_REST, A_FIRE = math.asin(PIV_H / ARM_B), -math.asin(0.50 / ARM_H)  # + = bowl end down
CAKE = V((6.4, 1.3, 1.42))
CS = 1.5
PAN = V((11.2, 4.1, 5.4))
BIS = (0.09, 0.56, 0.76)
BIS_X = [-4.15 + 0.30 * i for i in range(10)]
LEMON = V((-0.72, 1.2, BOARD_TOP + 0.33))


def props():
    with bpy.data.libraries.load(str(H / "props.blend")) as (s, d):
        d.objects = s.objects
    return {o.name[2:]: o for o in d.objects}


def put(P, n, loc, rot=(0, 0, 0), s=1.0, name=None):
    o = bpy.data.objects.new(name or "k_" + n, P[n].data)
    o.location, o.rotation_euler = loc, rot
    o.scale = (s, s, s) if isinstance(s, (int, float)) else s
    K.smooth(o.data)
    return K.link(o)


def strawberry(name, parent=None, s=1.0):
    r = K.empty(name, (0, 0, 0), parent)
    m = K.mat("berry", "#d4121b", 0.28, coat=0.6, sss=0.25, bump=(18, 0.25))
    seed, leaf = K.mat("seed", "#e8c25a", 0.4), K.mat("leaf", "#3f8f2c", 0.5, sss=0.2)
    pr = [(0.001, 0.0), (0.09, 0.03), (0.17, 0.12), (0.235, 0.25), (0.265, 0.38), (0.24, 0.48), (0.15, 0.545), (0.001, 0.555)]
    b = K.lathe(name + "_b", pr, (0, 0, 0), m, r, seg=40)
    rnd = random.Random(4)
    vs, fs = [], []
    for i in range(7):
        z = 0.06 + i * 0.066
        rad = next(a[0] + (c[0] - a[0]) * (z - a[1]) / (c[1] - a[1]) for a, c in zip(pr, pr[1:]) if a[1] <= z <= c[1])
        n = max(5, round(rad * 48))
        for q in range(n):
            t = 2 * math.pi * (q + 0.5 * (i % 2)) / n + rnd.uniform(-0.05, 0.05)
            c = V((rad * math.cos(t), rad * math.sin(t), z)) * 0.985
            c.z = z
            u, w, o = V((-math.sin(t), math.cos(t), 0)), V((0, 0, 1)), V((math.cos(t), math.sin(t), 0))
            k = len(vs)
            vs += [c + u * 0.010, c + w * 0.017, c - u * 0.010, c - w * 0.013, c + o * 0.005]
            fs += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
    me = bpy.data.meshes.new(name + "_s")
    me.from_pydata(vs, [], fs)
    me.materials.append(seed)
    K.link(bpy.data.objects.new(name + "_s", me), r)
    for i in range(8):
        a = i * math.pi / 4 + 0.2

        def lf(u, v, a=a):
            w = 0.055 * math.sin(math.pi * min(1, u * 1.05 + 0.08)) * (v - 0.5) * 2
            d = 0.01 + 0.23 * u
            z = 0.56 + 0.05 * math.sin(u * 2.6) - 0.09 * u * u + abs(v - 0.5) * 0.02
            return (d * math.cos(a) - w * math.sin(a), d * math.sin(a) + w * math.cos(a), z)

        K.sheet(f"{name}_l{i}", lf, 8, 4, leaf, r, thick=0.008)
    K.tube(name + "_st", [(0, 0, 0.55), (0.01, 0, 0.62), (0.04, 0.01, 0.69)], 0.018, leaf, r)
    r.scale = (s, s, s)
    return r


def biscuit(name):
    """A butter biscuit with a wavy edge and holes, standing: thickness along x, centre at its middle."""
    me = bpy.data.meshes.get("biscuit")
    if not me:
        t, w, h = BIS
        n = 96
        out = []
        for i in range(n):  # rounded rectangle with waves
            a = 2 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            r = 1 / (abs(c / (w / 2)) ** 7 + abs(s / (h / 2)) ** 7) ** (1 / 7)
            r -= 0.012 * (0.5 + 0.5 * math.cos(a * 24))
            out.append((r * c, r * s))
        vs, fs = [], []
        R = [(1.0, 0.32), (0.975, 0.47), (0.93, 0.5), (0.5, 0.485), (0.0001, 0.48)]
        for sg in (1, -1):
            for k, x in R:
                vs += [(sg * x * t, y * k, z * k) for y, z in out]
        L = len(R)
        for q in range(n):
            j = (q + 1) % n
            for k in range(L - 1):
                for o, flip in ((0, 0), (L, 1)):
                    f = [(o + k) * n + q, (o + k) * n + j, (o + k + 1) * n + j, (o + k + 1) * n + q]
                    fs.append(f[::-1] if flip else f)
            fs.append((q, L * n + q, L * n + j, j))
        me = bpy.data.meshes.new("biscuit")
        me.from_pydata(vs, [], fs)
        K.smooth(me)
        m = K.mat("biscuit", "#d9a052", 0.62, sss=0.15, bump=(34, 0.35))
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        g, sp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(g.outputs["Object"], sp.inputs[0])

        def mth(op, *a):
            q = nt.nodes.new("ShaderNodeMath")
            q.operation = op
            for i, v in enumerate(a):
                if isinstance(v, (int, float)):
                    q.inputs[i].default_value = v
                else:
                    nt.links.new(v, q.inputs[i])
            return q.outputs[0]

        ey = mth("DIVIDE", mth("ABSOLUTE", sp.outputs["Y"]), w / 2)
        ez = mth("DIVIDE", mth("ABSOLUTE", sp.outputs["Z"]), h / 2)
        e = mth("POWER", mth("MAXIMUM", ey, ez), 9.0)  # toasted rim
        cy = mth("SUBTRACT", mth("PINGPONG", mth("ADD", sp.outputs["Y"], 5.0), 0.065), 0.0)
        cz = mth("PINGPONG", mth("ADD", sp.outputs["Z"], 5.0 + 0.035), 0.065)
        d = mth("SQRT", mth("ADD", mth("MULTIPLY", cy, cy), mth("MULTIPLY", cz, cz)))
        hole = mth("MULTIPLY", mth("LESS_THAN", d, 0.013), mth("LESS_THAN", mth("MAXIMUM", ey, ez), 0.80))
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value, mix.inputs[7].default_value = (*K.lin("#e0ab60"), 1), (*K.lin("#8a4d1c"), 1)
        nt.links.new(mth("MINIMUM", mth("ADD", mth("MULTIPLY", e, 0.75), mth("MULTIPLY", hole, 0.85)), 1.0), mix.inputs[0])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        me.materials.append(m)
    return K.link(bpy.data.objects.new(name, me))


def outside():
    """What the window shows: a sunny garden far out of focus."""
    m = bpy.data.materials.new("garden")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    tc, n, r, e, o = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"), N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 0.10, 0.5
    sp, ad = N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath")
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = 0.020
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], ad.inputs[0])
    nt.links.new(n.outputs["Fac"], ad.inputs[2])
    c = r.color_ramp
    c.elements[0].position, c.elements[0].color = 0.40, (*K.lin("#7f9c66"), 1)
    c.elements[1].position, c.elements[1].color = 0.95, (*K.lin("#e9f4ff"), 1)
    for p, h in ((0.56, "#b9cb96"), (0.70, "#f3edcf")):
        q = c.elements.new(p)
        q.color = (*K.lin(h), 1)
    nt.links.new(ad.outputs[0], r.inputs[0])
    nt.links.new(r.outputs[0], e.inputs[0])
    e.inputs[1].default_value = 2.1
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def build():
    r = {}
    P = props()
    rnd = random.Random(7)
    top = K.scan("counter", "oak_veneer_01", 5.5, tint="#ead2ae", fallback="#c89a68", rough=0.36, coat=0.25)
    white = [K.mat(f"tile{i}", c, 0.18, coat=0.5, bump=(3, 0.05)) for i, c in enumerate(("#5f938b", "#6a9d94", "#568a84", "#73a398"))]
    grout, wood = K.mat("grout", "#d8d4c6", 0.9), K.scan("wwood", "oak_veneer_01", 6.0, tint="#f1eee6", fallback="#f0ede4", rough=0.45)
    K.box("counter", (90, 9.8, 0.9), (-10, 0.2, -0.45), top, 0.10)
    K.box("cabinet", (44, 9.0, 8), (2, 0.5, -5), K.mat("cab", "#5d7f78", 0.45), 0.05)
    # the wall, with a window over the worktop
    wx0, wx1, wz0, wz1 = -5.6, 3.0, 2.3, 10.5
    for n, a, b, c, d in (("a", -60, wx0, 0, 26), ("b", wx1, 40, 0, 26), ("c", wx0, wx1, 0, wz0), ("d", wx0, wx1, wz1, 26)):
        K.box("wall" + n, (b - a, 0.6, d - c), ((a + b) / 2, 5.45, (c + d) / 2), grout, 0)
    vs, fs, tw, th = [], [], 1.50, 0.75
    me = bpy.data.meshes.new("tiles")
    for j in range(34):
        for i in range(-40, 26):
            x0, z0 = i * tw + (j % 2) * tw / 2, j * th
            x1, z1 = x0 + tw - 0.035, z0 + th - 0.035
            if x1 > wx0 and x0 < wx1 and z1 > wz0 and z0 < wz1:
                if wx0 - 0.05 < x0 or x1 < wx1 + 0.05:
                    if x0 >= wx0 - 0.05 and x1 <= wx1 + 0.05:
                        continue
                    if x0 < wx0:
                        x1 = wx0
                    else:
                        x0 = wx1
                else:
                    continue
            if x1 - x0 < 0.05:
                continue
            k, y, b, t = len(vs), 5.12, 0.03, rnd.uniform(-0.006, 0.006)
            vs += [(x0, y + 0.06, z0), (x1, y + 0.06, z0), (x1, y + 0.06, z1), (x0, y + 0.06, z1), (x0 + b, y + t, z0 + b), (x1 - b, y - t, z0 + b), (x1 - b, y - t, z1 - b), (x0 + b, y + t, z1 - b)]
            fs += [(k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
    me.from_pydata(vs, [], fs)
    for q in white:
        me.materials.append(q)
    for i, q in enumerate(me.polygons):
        q.material_index = (i // 5) * 7 % 11 % 4
    K.link(bpy.data.objects.new("tiles", me))
    for n, a, b, c, d in (("l", wx0 - 0.1, wx0 + 0.3, wz0, wz1), ("r", wx1 - 0.3, wx1 + 0.1, wz0, wz1), ("m", -1.45, -1.15, wz0, wz1), ("t", wx0, wx1, wz1 - 0.3, wz1 + 0.1), ("b", wx0, wx1, wz0, wz0 + 0.3), ("h", wx0, wx1, 6.6, 6.85)):
        K.box("win" + n, (b - a, 0.35 + 0.04 * "lrmtbh".index(n), d - c), ((a + b) / 2, 5.4, (c + d) / 2), wood, 0.04)
    K.box("skirt", (100, 0.16, 0.30), (-10, 5.06, 0.10), wood, 0.03)
    K.box("sill", (wx1 - wx0 + 0.8, 1.0, 0.18), ((wx0 + wx1) / 2, 4.95, wz0 - 0.02), wood, 0.05)
    g = K.box("garden", (120, 0.1, 110), (0, 30, 20), outside(), 0)
    g.visible_diffuse = g.visible_shadow = False
    # rail with hanging pans on the right
    brass = K.mat("brass", "#c89245", 0.25, 1.0)
    K.tube("rail", [(5.0, 4.62, 7.6), (18.0, 4.62, 7.6)], 0.07, brass, kind="POLY")
    r["pan"] = K.empty("panhook", (PAN.x, 4.35, 7.5))
    r["pan"].rotation_mode = "XYZ"
    q = put(P, "pan", (0, 0, -2.75), (math.pi / 2, 0, 0), 1.25, "bigpan")  # its inside faces the room
    q.parent = r["pan"]
    for x, n, s in ((14.6, "pan", 1.0),):
        q = put(P, n, (x, 4.45, 7.5 - 2.25 * s), (math.pi / 2, 0, 0), s, f"pan{x}")
    # the things on the worktop
    K.sheet("cloth0", lambda u, v: (9.2 + 4.4 * u, -0.4 + 3.6 * v, 0.02 + 0.03 * math.sin(u * 9) * math.sin(v * 7)), 30, 24, K.mat("linen", "#c9d8da", 0.9, sheen=0.4, bump=(120, 0.5)), thick=0.03)
    put(P, "teapot", (11.0, 1.6, 0.06), (0, 0, 0.9), 1.25)
    put(P, "lid", (11.0, 1.6, 0.06), (0, 0, 0.9), 1.25)
    put(P, "saucer", (9.9, 0.3, 0.06), (0, 0, 0.3))
    put(P, "cup", (9.9, 0.3, 0.14), (0, 0, 2.6))
    put(P, "jug", (14.6, 3.2, 0), (0, 0, 0.4), 1.1)
    put(P, "pot", (-10.4, 3.2, 0), (0, 0, 0.5), 1.1)
    put(P, "potlid", (-10.4, 3.2, 0), (0, 0, 0.5), 1.1)
    put(P, "bananas", (-9.7, 0.2, 0.02), (0, 0, 0.7), 1.1)
    for n in ("plant_pot", "plant", "plant_ground"):
        put(P, n, (3.9, 4.3 if n else 0, 2.37 - 2.37), (0, 0, 0.3), 1.0, "k2_" + n)
        put(P, n, (-4.4, 4.95, 2.38), (0, 0, 1.9), 0.8, "k3_" + n)
    put(P, "lime", (1.6, 4.9, 2.38), (0, 0, 0), 1.0, "k_lime3")
    put(P, "lemon", (2.2, 5.0, 2.7), (1.5, 0, 0.6), 1.0, "k_lem3")
    put(P, "croissant", (13.2, -1.2, 0.05), (0, 0, 0.5), 1.1)
    put(P, "croissant", (14.6, 0.0, 0.05), (0, 0, 2.2), 1.05, "k_cro2")
    put(P, "apple", (-8.6, 3.0, 0), (0, 0, 1.0), 1.0, "k_app2")
    put(P, "lime", (-8.0, 3.7, 0.31), (math.pi / 2, 0, 1.0), 1.0, "k_lime2")
    # jar of wooden spoons
    K.lathe("jar", [(0.001, 0.0), (0.72, 0.0), (0.78, 0.08), (0.78, 1.5), (0.82, 1.6), (0.76, 1.62), (0.70, 1.5), (0.70, 0.1), (0.001, 0.08)], (-0.9, 3.9, 0), K.mat("stone", "#d8d2c4", 0.5, coat=0.3, bump=(30, 0.2)))
    for i, (a, b) in enumerate(((0.2, 0.12), (-0.18, 0.2), (0.02, -0.22))):
        put(P, "spoon", (-0.9 - 0.3 * a, 3.9 + b, 1.75), (-math.pi / 2, a, 0.4 * i), 1.15, f"k_sp{i}")
    # flour bowl
    put(P, "bowl", BOWL, (0, 0, 2.3))
    fl = K.mat("flour", "#f6f2ea", 0.95, sss=0.2, bump=(40, 0.5))
    from mathutils import noise as NZ

    def heap(u, v):
        a, d = 2 * math.pi * u, 1.24 * v
        p = V((d * math.cos(a), d * math.sin(a), 0))
        return (p.x * 0.97, p.y * 0.97, 0.68 + 0.17 * (1 - v) - 0.22 * v**7 + 0.07 * NZ.noise(p * 2.2 + V((3, 1, 0))) + 0.03 * NZ.noise(p * 7))

    h = K.sheet("heap", heap, 72, 26, fl)
    h.location = BOWL
    h.shape_key_add(name="b")
    k = h.shape_key_add(name="hole")
    for i, v in enumerate(h.data.vertices):
        d = V((v.co.x, v.co.y, 0)).length
        k.data[i].co = v.co + V((0, 0, -0.42 * math.exp(-((d / 0.42) ** 4)) + 0.17 * math.exp(-(((d - 0.62) / 0.17) ** 2))))
    r["heap"] = k
    for i in range(70):  # spilled flour and crumbs on the wood
        a, d = rnd.uniform(0, 6.28), abs(rnd.gauss(0, 1.3)) + 1.7
        b = K.ball(f"sp{i}", rnd.uniform(0.008, 0.030), (BOWL.x + d * math.cos(a), BOWL.y + d * math.sin(a), 0.005), fl, seg=8)
        b.scale.z *= 0.6
    dust = K.sheet("dust", lambda u, v: (BOWL.x + 2.6 * v * math.cos(6.2832 * u) * (1 + 0.3 * math.sin(5 * 6.2832 * u)), BOWL.y - 0.5 + 2.4 * v * math.sin(6.2832 * u), 0.004 + 0.0005 * v), 64, 12, dusting(), sub=0)
    dust.visible_shadow = False
    # boards, dominoes, lemon, spoon on its lime
    put(P, "board", BOARD)
    put(P, "board", BOARD + V((0, 0, 0.41)), (0, 0, math.pi), 1.0, "k_board2")
    r["bis"] = [biscuit(f"bis{i}") for i in range(len(BIS_X))]
    for b, x in zip(r["bis"], BIS_X):
        b.location = (x, 1.2, BOARD_TOP + BIS[2] / 2)
    r["lemon"] = o = put(P, "lemon", LEMON, (math.pi / 2, 0, 0))
    o.rotation_mode = "QUATERNION"
    o.data = o.data.copy()
    o.data.transform(Matrix.Translation((0, 0, -0.475)))
    put(P, "lime", PIVOT + V((0, 0.33, 0.265)), (math.pi / 2, 0, 0), 0.87)
    s = r["spoon"] = K.empty("spoonpiv", PIVOT + V((0, 0, PIV_H)))
    s.rotation_mode = "XYZ"
    q = put(P, "spoon", (0.51, 0, 0.0), (0, 0, math.pi / 2), 1.0, "bigspoon")
    q.parent = s
    r["apple"] = put(P, "apple", (0, -2.4, 0.42), s=1.22)
    r["apple"].data = r["apple"].data.copy()
    r["apple"].data.transform(Matrix.Translation((0, 0, -0.425)))
    r["apple"].rotation_mode = "QUATERNION"
    # the cake on its stand, all under one empty: the baker lifts it at the end
    c = r["cake"] = K.empty("cakeroot", CAKE)
    por = K.mat("porcelain", "#f7f4ee", 0.12, coat=0.6)
    K.lathe("stand", [(0.001, -1.42), (0.95, -1.42), (1.0, -1.36), (0.8, -1.26), (0.34, -1.05), (0.22, -0.75), (0.26, -0.45), (0.5, -0.2), (1.2, -0.10), (2.12, -0.06), (2.20, 0.0), (2.16, 0.05), (2.05, 0.0), (0.001, 0.0)], (0, 0, 0), por, c, seg=72)
    K.tube("standrim", [(2.17 * math.cos(a), 2.17 * math.sin(a), 0.03) for a in [i * math.pi / 12 for i in range(24)]], 0.018, brass, c, cyclic=True)
    ck = put(P, "cake", (0, 0, 0.0), (0, 0, 0.0), CS)
    ck.parent = c
    vv = [CS * v.co for v in P["cake"].data.vertices]
    r["bvh"] = BVHTree.FromPolygons(vv, [tuple(p.vertices) for p in P["cake"].data.polygons])
    r["berry"] = strawberry("topberry", None, 1.25)
    r["berry"].rotation_mode = "QUATERNION"
    for i in range(26):  # berries around the stand
        a = 2 * math.pi * i / 26
        if i % 2 == 0:
            K.ball(f"blue{i}", 0.10, (1.98 * math.cos(a), 1.98 * math.sin(a), 0.10), K.mat("blueb", "#2b3566", 0.5, sheen=0.5), c, 16)
        else:
            q = strawberry(f"small{i}", c, 0.42)
            q.location, q.rotation_euler = (1.96 * math.cos(a), 1.96 * math.sin(a), 0.03), (0.25 * math.sin(i), 0.2, i)
    # sugar cubes, in a loose pile
    sug = K.mat("sugar", "#fbfaf6", 0.6, sss=0.3, bump=(70, 0.6))
    for i, (x, y, z, a) in enumerate(((3.4, -0.35, 0, 0.3), (3.75, -0.1, 0, -0.2), (3.55, -0.22, 1, 0.6), (4.3, -0.7, 0, 0.9), (-8.4, -1.6, 0, 0.4), (8.3, -1.2, 0, 0.5), (8.6, -0.8, 0, 1.1))):
        K.box(f"sug{i}", (0.30, 0.30, 0.24), (x, y, 0.12 + 0.24 * z), sug, 0.02, rot=(0, 0, a))
    lights(r)
    return r


def dusting():
    m = K.mat("dusting", "#f8f5ee", 0.95)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc, n, rr = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapRange")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = 1.6, 8, 0.7
    rr.inputs[1].default_value, rr.inputs[2].default_value, rr.inputs[4].default_value = 0.56, 0.70, 0.7
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], rr.inputs[0])
    nt.links.new(rr.outputs[0], b.inputs["Alpha"])
    return m


def room():
    """The other side of the kitchen, always out of focus behind the baker."""
    wall = K.mat("rwall", "#d9b48c", 0.8)
    c1, c2 = K.mat("rcab", "#7fa39a", 0.5), K.mat("rwood", "#a97a4c", 0.6)
    lamp = K.glow("rlamp", "#ffca7a", 22)
    obs = [K.box("rw", (120, 0.3, 90), (6, -34, 20), wall, 0)]
    for i in range(7):
        obs.append(K.box(f"rc{i}", (5.6, 2, 9), (-14 + 6 * i, -32.5, -3), c1, 0.05))
        obs.append(K.box(f"ru{i}", (5.6, 2, 6), (-14 + 6 * i, -33, 13), c1 if i % 3 else c2, 0.05))
    obs.append(K.box("rt", (44, 3, 0.6), (4, -32.5, 1.8), c2, 0.05))
    for i in range(12):
        obs.append(K.ball(f"rj{i}", (0.7, 0.7, 1.1), (-12 + 3.1 * i, -32, 3.1), [c2, K.mat("rj1", "#e8e2d2", 0.4), K.mat("rj2", "#c4523a", 0.5)][i % 3], seg=16))
    for x, z in ((-2, 9), (4.5, 8.4), (11, 9), (17, 8.6)):
        obs.append(K.ball(f"rl{x}", 0.75, (x, -26, z), lamp, seg=16))
    for o in obs:
        o.visible_shadow = o.visible_diffuse = False
    K.area("rfill", (6, -14, 14), (6, -33, 5), 14, 5200, "#ffdcae")


def lights(r):
    room()
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    try:
        e, m, tc = nt.nodes.new("ShaderNodeTexEnvironment"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexCoord")
        e.image = bpy.data.images.load(str(H / "room.hdr"))
        m.inputs["Rotation"].default_value = (0, 0, r.get("turn", 0.0))
        nt.links.new(tc.outputs["Generated"], m.inputs[0])
        nt.links.new(m.outputs[0], e.inputs[0])
        nt.links.new(e.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 0.55
    except RuntimeError:
        bg.inputs[0].default_value = (0.5, 0.5, 0.55, 1)
    s = bpy.data.lights.new("sun", "SUN")
    s.energy, s.angle, s.color = 7.5, math.radians(1.2), K.lin("#ffd9a0")
    o = K.link(bpy.data.objects.new("sun", s))
    o.rotation_euler = V((4.2, -5.6, -4.6)).to_track_quat("-Z", "Y").to_euler()  # through the window, over the worktop
    K.area("sky", (-1.3, 4.7, 6.4), (-0.5, -2, 0.5), 7.5, 260, "#d6e6ff", "SQUARE")
    K.area("room", (3, -11, 10), (1, 1, 0.5), 9, 520, "#ffe6c8").visible_glossy = False
    r["key"] = K.area("keyL", (0, -5, 4), (0, 0, 1), 2.2, 120, "#ffefd8")  # follows whoever is being filmed
    r["key"].visible_glossy = False


def surface(r, x, y):
    """Height of the top of the cake (in the cake's own space)."""
    h = r["bvh"].ray_cast(V((x, y, 5)), V((0, 0, -1)))
    return h[0].z if h[0] else 0.0


_ = assets


def baker(p, root):
    """Hat, moustache, neckerchief and buttons: the only grown-up of the film."""
    from film3d.lib import stick as T

    p.root = root
    head, body = p.o["head"], p.o["body"]
    cloth = K.mat("bak_hatcloth", "#fbfaf5", 0.8, sheen=0.5)
    red, dark = K.mat("bak_red", "#d3232f", 0.7, sheen=0.4), K.mat("bak_hairm", "#3a2415", 0.5, coat=0.2)
    h = K.empty("bak_hat", (0, 0.015, 0.128), head)
    h.rotation_euler = (-0.10, 0, 0)
    K.lathe("bak_band", [(0.142, -0.02), (0.150, -0.015), (0.153, 0.05), (0.150, 0.085), (0.140, 0.09)], (0, 0, 0), cloth, h, seg=48)
    parts = [("ball", (0, 0, 0.13), (0.150, 0.150, 0.085))]
    for i in range(9):
        a = 2 * math.pi * i / 9
        parts.append(("ball", (0.118 * math.cos(a), 0.118 * math.sin(a), 0.165 + 0.012 * (i % 2)), (0.078, 0.078, 0.070)))
    K.clay("bak_puffy", parts + [("ball", (0, 0, 0.20), (0.13, 0.13, 0.055))], cloth, 0.008, 4, h)
    for k in (1, -1):  # moustache
        T.patch("bak_mo" + "LR"[k < 0], [(k * x, z) for x, z in ((0.002, -0.028), (0.030, -0.018), (0.062, -0.026), (0.090, -0.030), (0.112, -0.012), (0.106, -0.040), (0.082, -0.056), (0.046, -0.058), (0.014, -0.050), (0.002, -0.042))][:: k], dark, lift=0.022, parent=head)
    n = K.ball("bak_nose", (0.022, 0.022, 0.020), (0, -0.192, -0.012), K.mat("bak_nosem", "#f0b7a0", 0.45, sss=0.2), head, 24)
    _ = n
    K.clay("bak_scarf", [("ball", (0, 0, 0.268), (0.082, 0.080, 0.022)), ("caps", (0.0, -0.075, 0.262), (0.030, -0.105, 0.205), 0.018, 0.008), ("caps", (0.0, -0.075, 0.262), (-0.026, -0.105, 0.200), 0.018, 0.008)], red, 0.006, 4, body)
    for s in (1, -1):
        for z in (0.06, 0.12, 0.18):
            K.ball(f"bak_bt{s}{z}", (0.011, 0.007, 0.011), (0.032 * s, -0.086, z), K.mat("bak_btn", "#2c2c30", 0.35, coat=0.4), body, 16)
