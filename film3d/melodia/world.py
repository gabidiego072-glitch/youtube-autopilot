"""A giant Christmas tree in a dark living room, with a xylophone wound round it like a staircase."""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Matrix

from film3d.escondite import house as EH
from film3d.lib import kit as K
from film3d.melodia import score as N

V = K.V
BALL = 0.037
HUE = {0: "#ff3b30", 2: "#ff8a1f", 4: "#ffd21f", 5: "#3fd35a", 7: "#22b8e6", 9: "#5b6bff", 11: "#b45cff", 6: "#7ddc4a"}
TOP = V((0, 0, 2.46))  # the star


def lit(name, colour, rough=0.25, strength=6.0, coat=0.6, wood=False):
    """A material that glows as much as the object's colour says (0 = off), so one key per object lights it."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = K.mat(name, colour, rough, coat=coat)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    oi, mu = nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = strength
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(oi.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], mu.inputs[0])
    b.inputs["Emission Color"].default_value = (*K.lin(colour), 1)
    nt.links.new(mu.outputs[0], b.inputs["Emission Strength"])
    if wood:
        w = nt.nodes.new("ShaderNodeTexWave")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        w.inputs["Scale"].default_value, w.inputs["Distortion"].default_value, w.inputs["Detail"].default_value = (
            9,
            7,
            3,
        )
        w.bands_direction = "Y"
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        c = K.lin(colour)
        mx.inputs["A"].default_value, mx.inputs["B"].default_value = (*[x * 0.55 for x in c], 1), (*c, 1)
        nt.links.new(w.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


def branch(m, seed):
    """One fir twig, 1 unit long along +x: a stem, side shoots and a few hundred needles."""
    rng = random.Random(seed)
    vs, fs = [], []

    def needle(p, d, L, w):
        s = d.cross(V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))).normalized() * w
        i = len(vs)
        vs.extend((p - s, p + s, p + d * L * 0.7 + s * 0.7, p + d * L, p + d * L * 0.7 - s * 0.7))
        fs.append((i, i + 1, i + 2, i + 3, i + 4))

    shoots = [(V((0, 0, 0)), V((1, 0, 0.10)), 1.0)]
    for k in range(5):
        x = 0.22 + 0.14 * k
        for s in (-1, 1):
            shoots.append(
                (V((x, 0, 0.1 * x)), V((0.72, s * 0.62, 0.02 + rng.uniform(-0.1, 0.1))).normalized(), 0.46 - 0.055 * k)
            )
    for a, d, L in shoots:
        d = d.normalized()
        n = int(105 * L)
        for i in range(n):
            u = i / n
            p = a + d * (L * u) + V((0, 0, -0.10 * u * u * L))
            q = rng.uniform(0, 6.283)
            o = d.orthogonal().normalized()
            r = Matrix.Rotation(q, 3, d) @ o
            needle(
                p,
                (d * 0.75 + r * 0.8 + V((0, 0, 0.18))).normalized(),
                rng.uniform(0.085, 0.125) * (1 - 0.35 * u),
                0.0058,
            )
        i = len(vs)
        o, e = d.orthogonal().normalized() * 0.010, d.cross(d.orthogonal()).normalized() * 0.010
        vs.extend((a + o, a + e, a - o, a - e, a + d * L + V((0, 0, -0.1 * L))))
        fs.extend(((i, i + 1, i + 4), (i + 1, i + 2, i + 4), (i + 2, i + 3, i + 4), (i + 3, i, i + 4)))
    me = bpy.data.meshes.new(f"branch{seed}")
    me.from_pydata([tuple(v) for v in vs], [], fs)
    me.materials.append(m)
    return me


def cone_r(z):
    """Outline of the tree at height z."""
    u = K.clamp((z - 0.34) / 2.02)
    return 0.92 * (1 - u) ** 0.92 + 0.02


def tree(r):
    rng = random.Random(4)
    g = K.mat("needles", "#1f6a3a", 0.55, sheen=0.2)
    g2 = K.mat("needles2", "#2f8648", 0.55, sheen=0.2)
    bm = [branch(g, 1), branch(g2, 2), branch(g, 3)]
    K.lathe(
        "trunk",
        [(0, 0.05), (0.07, 0.05), (0.05, 1.2), (0.015, 2.36), (0, 2.36)],
        (0, 0, 0),
        K.scan("bark", "rough_wood", 0.5, tint="#8a5a3a", fallback="#5a3a24"),
    )
    n = 760
    for i in range(n):
        u = (i + 0.5) / n
        z = 0.40 + 1.94 * (1 - (1 - u) ** 0.62)
        a = i * 2.39996 + rng.uniform(-0.2, 0.2)
        L = max(0.11, cone_r(z) * rng.uniform(0.90, 1.06))
        s = min(L, 0.50)
        o = bpy.data.objects.new("br", bm[i % 3])
        K.link(o)
        d = V((math.cos(a), math.sin(a), 0))
        o.location = d * (L - s) + V((0, 0, z + 0.10 * s))
        o.rotation_euler = (rng.uniform(-0.25, 0.25), 0.34 - 0.55 * u + rng.uniform(-0.08, 0.08), a)
        o.scale = (s, s * 0.95, s)
    # fairy lights in a spiral and glass baubles; each comes on when the ball has passed
    r["bulbs"], r["baubles"] = [], []
    warm = ("#ffb14a", "#ffb14a", "#ff5a3a", "#ffb14a", "#4ac0ff", "#ffb14a", "#ffd84a", "#6ae06a")
    for i in range(330):
        u = (i + 0.5) / 330
        z = 0.42 + 1.92 * (1 - (1 - u) ** 0.66)
        a = i * 2.39996
        R = cone_r(z) * 1.03
        o = K.ball(
            "fairy",
            (0.0085, 0.0085, 0.012),
            (R * math.cos(a), R * math.sin(a), z),
            lit("fl" + warm[i % 8][1:], warm[i % 8], strength=26),
            seg=10,
        )
        o.color = (0, 0, 0, 1)
        r["bulbs"].append((o, z, a))
    cols = ("#d42a2a", "#e8b23a", "#2a6ad4", "#e8e4dc", "#b43ad4", "#2aa86a")
    for i in range(74):
        u = (i + 0.5) / 74
        z = 0.44 + 1.70 * (1 - (1 - u) ** 0.66)
        a = i * 2.39996 * 1.7 + 0.6
        R, q = cone_r(z) * 1.0, rng.uniform(0.030, 0.046)
        c = cols[i % 6]
        b = K.mat("glb" + c[1:], c, 0.08, metal=0.75, coat=1.0)
        p = V((R * math.cos(a), R * math.sin(a), z - 0.03))
        K.ball("bauble", q, p, b, seg=28)
        K.lathe(
            "cap",
            [(0, 0), (0.008, 0), (0.008, 0.010), (0, 0.012)],
            p + V((0, 0, q - 0.002)),
            K.mat("brass", "#d6a04a", 0.25, metal=1.0),
            seg=12,
        )
    star(r)


def star(r):
    e = r["star"] = K.empty("star", TOP)
    m = lit("starm", "#ffb21f", 0.2, strength=5)
    pts = []
    for i in range(10):
        a, R = math.pi / 2 + i * math.pi / 5, 0.150 if i % 2 == 0 else 0.066
        pts.append(V((R * math.cos(a), 0, R * math.sin(a))))
    vs = [tuple(p) for p in pts] + [(0, -0.045, 0), (0, 0.045, 0)]
    fs = [(i, (i + 1) % 10, 10) for i in range(10)] + [((i + 1) % 10, i, 11) for i in range(10)]
    me = bpy.data.meshes.new("star")
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    o = r["starm"] = K.link(bpy.data.objects.new("starm", me), e)
    o.color = (0.05, 0, 0, 1)
    r["starL"] = K.point("L_star", TOP + V((0, 0, 0.0)), 0, "#ffc860", 0.12)
    r["starL"].visible_glossy = False
    # the little brass cup the ball rests in, on top of the star
    K.lathe(
        "cup",
        [(0.0, 0.0), (0.020, 0.003), (0.038, 0.022), (0.042, 0.022), (0.022, -0.004), (0, -0.007)],
        TOP + V((0, 0, 0.150)),
        K.mat("brass", "#d6a04a", 0.25, metal=1.0),
        seg=28,
    )


def rainbow(u):
    import colorsys

    return "#" + "".join(f"{round(x * 255):02x}" for x in colorsys.hsv_to_rgb(u % 1.0, 0.86, 0.95))


def bar(r, t, midi, size, kind, u=0.0):
    """One xylophone bar, tangent across the path, held by a curved brass arm that comes out of the tree."""
    dr = {"mel": 0.0, "sec": 0.24, "bas": 0.50}[kind]
    (x, y, z), a = N.helix(t, dr, {"mel": 0.0, "sec": -0.05, "bas": -0.12}[kind])
    L, w, h = size
    e = K.empty("bar", (x, y, z))
    e.rotation_euler = (0, 0, a)
    c = {"mel": rainbow(u), "sec": "#cfe4ff", "bas": "#ff5a3a"}[kind]  # a rainbow winds down the tree
    m = lit("bar" + c[1:] + kind, c, 0.22, strength=2.2, wood=True)
    b = K.box("barw", (L, w, h), (0, 0, -h / 2), m, 0.007, e, seg=4)
    b.color = (0, 0, 0, 1)
    br = K.mat("brass", "#d6a04a", 0.25, metal=1.0)
    for k in (-1, 1):
        K.ball("nail", (0.0085, 0.0085, 0.005), (k * L * 0.36, 0, 0.0005), br, e, seg=14)
    inner = -(math.hypot(x, y) - max(0.05, cone_r(z - 0.12) * 0.8))
    K.tube(
        "arm",
        [
            (L * 0.36, 0, -h),
            (L * 0.30, 0, -h - 0.035),
            (0, 0, -h - 0.055),
            (inner * 0.6, 0, -h - 0.075),
            (inner, 0, -h - 0.14),
        ],
        0.0058,
        br,
        e,
        res=4,
    )
    K.tube("arm2", [(-L * 0.36, 0, -h), (-L * 0.36, 0, -h - 0.058)], 0.0045, br, e, res=3, kind="POLY")
    return e, b


def room(r):
    fl = K.scan("floor", "herringbone_parquet", 1.6, tint="#e8b890", fallback="#8a5a35", rough=0.4, coat=0.15)
    K.box("floor", (11, 11, 0.04), (0, 0, -0.02), fl, 0.0)
    wall = K.scan("wall", "painted_plaster_wall", 2.4, tint="#3f7a78", fallback="#244f54", rough=0.85)
    white, wood = (
        K.mat("whitep", "#efe6d2", 0.5, coat=0.2),
        K.scan("oak", "oak_veneer_01", 1.0, tint="#b87a48", fallback="#7a4a28", rough=0.4, coat=0.2),
    )
    S = 3.6
    for i in range(4):
        a = i * math.pi / 2
        d = V((math.cos(a), math.sin(a), 0))
        e = K.empty("side", d * S)
        e.rotation_euler = (0, 0, a - math.pi / 2)  # local: the wall is at y=0, the room towards -y
        K.box("wall", (2 * S, 0.1, 3.4), (0, 0.05, 1.7), wall, 0.0, e)
        for x in range(-11, 12):
            K.box("pan", (0.29, 0.025, 0.92), (x * 0.312, -0.012, 0.50), white, 0.010, e)
        K.box("rail", (2 * S, 0.06, 0.05), (0, -0.03, 0.99), white, 0.012, e)
        K.box("skirt", (2 * S, 0.05, 0.13), (0, -0.03, 0.065), white, 0.012, e)
        K.box("corn", (2 * S, 0.12, 0.12), (0, -0.05, 3.32), white, 0.03, e)
        if i in (0, 2):  # tall windows on a snowy blue night
            for wx in (-1.55, 1.55):
                K.box("sky", (1.15, 0.02, 1.75), (wx, -0.02, 2.02), K.glow("skyw", "#2a55c0", 1.5), 0.0, e)
                for k in (-0.58, 0, 0.58):
                    K.box("wf", (0.07 if k else 0.035, 0.07, 1.84), (wx + k, -0.05, 2.02), white, 0.01, e)
                for k in (-0.88, -0.29, 0.29, 0.88):
                    K.box("wf", (1.24, 0.07, 0.07 if abs(k) > 0.5 else 0.035), (wx, -0.05, 2.02 + k), white, 0.01, e)
                rng = random.Random(i * 7 + int(wx))
                for _ in range(26):
                    K.ball(
                        "fl",
                        rng.uniform(0.008, 0.02),
                        (wx + rng.uniform(-0.54, 0.54), -0.04, 2.02 + rng.uniform(-0.84, 0.84)),
                        K.glow("flk", "#e6efff", 2.2),
                        e,
                        seg=8,
                    )
        if i == 1:  # the fireplace
            br = K.scan("brick", "brick_4", 1.2, tint="#e8b0a0", fallback="#8a4a35")
            for x in (-0.72, 0.72):
                K.box("fp", (0.42, 0.5, 1.15), (x, -0.25, 0.575), br, 0.01, e)
            K.box("fp", (1.86, 0.5, 0.32), (0, -0.25, 1.24), br, 0.01, e)
            K.box("mantel", (2.1, 0.62, 0.09), (0, -0.30, 1.44), wood, 0.02, e)
            K.box("fpb", (1.1, 0.03, 1.1), (0, -0.03, 0.55), K.mat("soot", "#15100e", 0.95), 0.0, e)
            for j, (x, h) in enumerate(((-0.22, 0.34), (-0.08, 0.50), (0.07, 0.42), (0.21, 0.30))):
                K.lathe(
                    "flame",
                    [(0, 0), (0.07, 0.05), (0.085, 0.12), (0.05, 0.26), (0, h)],
                    (x, -0.24, 0.13),
                    K.glow("fire%d" % (j % 2), ("#ff7a1f", "#ffb03a")[j % 2], 10),
                    e,
                    seg=14,
                )
            for x in (-0.15, 0.12):
                K.tube(
                    "log",
                    [(x - 0.25, -0.2, 0.09), (x + 0.28, -0.3, 0.12)],
                    0.06,
                    K.scan("bark", "rough_wood", 0.5, tint="#8a5a3a"),
                    e,
                )
            for j, c in enumerate(("#c93a34", "#2f7f86", "#d9a032")):  # knitted stockings
                x = -0.6 + 0.6 * j
                K.clay(
                    "stock",
                    [
                        ("caps", (x, -0.62, 1.38), (x, -0.62, 1.12), 0.065, 0.06),
                        ("caps", (x, -0.62, 1.10), (x + 0.11, -0.62, 1.06), 0.062, 0.05),
                    ],
                    K.mat("stk" + c[1:], c, 0.9, sheen=0.5, bump=(60, 0.4)),
                    voxel=0.012,
                    smooth_it=3,
                    parent=e,
                )
                K.box("cuffs", (0.16, 0.15, 0.07), (x, -0.62, 1.39), white, 0.03, e)
            r["fire"] = K.point("L_fire", e.matrix_basis @ V((0, -0.55, 0.45)), 60, "#ff8a3a", 0.18)
        if i == 3:
            EH.bookcase  # noqa: B018  (the back of the camera most of the time: two pictures are enough)
            for x, w, h, cs in (
                (-1.3, 0.8, 0.95, ("#1d3557", "#f1faee", "#e63946", "#e9c46a")),
                (0.1, 0.6, 0.7, ("#f4a261", "#264653", "#2a9d8f")),
                (1.3, 0.8, 0.95, ("#2a6f5a", "#f1e2b8", "#e76f51")),
            ):
                K.box("fr", (w + 0.1, 0.05, h + 0.1), (x, -0.03, 1.95), wood, 0.015, e)
                K.box("fm", (w, 0.02, h), (x, -0.06, 1.95), K.mat("pp" + cs[0][1:], cs[0], 0.7), 0.0, e)
                for j, c in enumerate(cs[1:]):
                    K.ball(
                        "fd",
                        (0.16, 0.004, 0.16),
                        (x + (j - 1) * 0.13, -0.075 - 0.002 * j, 1.95 + 0.12 * (-1) ** j),
                        K.mat("pp" + c[1:], c, 0.7),
                        e,
                        seg=24,
                    )
        # garlands of warm bulbs: far away they become big soft circles
        for q in range(2):
            pts = [
                (-S + 2 * S * k / 26, -0.10, 3.10 - 0.42 * q - 0.16 * abs(math.sin(k / 26 * math.pi * 4)))
                for k in range(27)
            ]
            K.tube("gar", pts, 0.005, K.mat("wire", "#1c2a1c", 0.7), e, res=2)
            for p in pts[1:-1]:
                K.ball(
                    "gl", 0.021, V(p) - V((0, 0, 0.02)), K.glow("gl%d" % q, ("#ffb45a", "#ffcf8a")[q], 14), e, seg=10
                )
    K.box("ceil", (2 * S, 2 * S, 0.1), (0, 0, 3.45), K.mat("ceilm", "#17323a", 0.9), 0.0)
    K.lathe(
        "rug",
        [(0, 0.012), (1.30, 0.012), (1.34, 0.004)],
        (0, 0, 0),
        K.mat("rugr", "#e9dfc8", 0.95, sheen=0.5, bump=(150, 0.4)),
        seg=72,
    )
    K.lathe(
        "rug2",
        [(1.14, 0.017), (1.23, 0.017)],
        (0, 0, 0),
        K.mat("rugg", "#a8323a", 0.95, sheen=0.5, bump=(150, 0.4)),
        seg=72,
    ).modifiers.clear()
    K.lathe(
        "potb",
        [(0, 0.012), (0.20, 0.012), (0.25, 0.26), (0.27, 0.27), (0.27, 0.31), (0.23, 0.31), (0, 0.29)],
        (0, 0, 0),
        K.mat("pot", "#b5862f", 0.3, metal=0.9),
        seg=48,
    )


def gifts():
    rng = random.Random(12)
    cols = (
        ("#c4303a", "#f0d9a0"),
        ("#1f6a6a", "#f0e6d0"),
        ("#e0a83a", "#a02838"),
        ("#2f4f9a", "#e8c25a"),
        ("#efe6d4", "#c4303a"),
        ("#6a3a8a", "#f0d9a0"),
    )
    for i in range(13):
        a = i * 2 * math.pi / 13 + rng.uniform(-0.12, 0.12)
        R = rng.uniform(0.52, 0.74)
        w, d, h = rng.uniform(0.15, 0.27), rng.uniform(0.15, 0.24), rng.uniform(0.10, 0.21)
        e = K.empty("gift", (R * math.cos(a), R * math.sin(a), 0.014))
        e.rotation_euler = (0, 0, a + rng.uniform(-0.6, 0.6))
        c, q = cols[i % 6]
        K.box("g", (w, d, h), (0, 0, h / 2), K.mat("gf" + c[1:], c, 0.35, coat=0.35, bump=(8, 0.06)), 0.006, e)
        rb = K.mat("rb" + q[1:], q, 0.25, coat=0.6, sheen=0.3)
        K.box("r1", (0.026, d + 0.004, h + 0.004), (0, 0, h / 2), rb, 0.003, e)
        K.box("r2", (w + 0.004, 0.026, h + 0.004), (0, 0, h / 2), rb, 0.003, e)
        for k in range(6):
            b = k * math.pi / 3
            v = V((math.cos(b), math.sin(b), 0))
            K.tube(
                "bow",
                [
                    V((0, 0, h)),
                    v * 0.035 + V((0, 0, h + 0.045)),
                    v * 0.068 + V((0, 0, h + 0.028)),
                    v * 0.04 + V((0, 0, h + 0.006)),
                    V((0, 0, h + 0.004)),
                ],
                0.0085,
                rb,
                e,
                res=3,
            )


def balls(r):
    g = K.mat("goldball", "#ffb52a", 0.12, metal=1.0, coat=0.5)
    g.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*K.lin("#ff9a1f"), 1)
    g.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.20
    s = K.mat("silverball", "#e6ecf4", 0.08, metal=1.0, coat=0.5)
    c = K.mat("redball", "#e01f2a", 0.12, metal=0.35, coat=1.0)
    r["ball"] = [
        K.ball("bgold", BALL, (0, 0, -9), g, seg=48),
        K.ball("bsilver", BALL * 0.85, (0, 0, -9), s, seg=40),
        K.ball("bred", BALL * 1.25, (0, 0, -9), c, seg=40),
    ]


def spring(r):
    """The big red cushion at the bottom that throws the ball back to the star."""
    (x, y, z), a = N.helix(N.JUMP)
    e = r["pad"] = K.empty("pad", (x, y, 0.012))
    br = K.mat("brass", "#d6a04a", 0.25, metal=1.0)
    K.lathe("base", [(0, 0), (0.13, 0), (0.13, 0.02), (0.10, 0.035), (0, 0.035)], (0, 0, 0), br, e, seg=40)
    pts = [(0.062 * math.cos(i * 0.55), 0.062 * math.sin(i * 0.55), 0.035 + 0.0036 * i) for i in range(70)]
    r["coil"] = K.tube("coil", pts, 0.0075, K.mat("steel", "#cfd4dc", 0.22, metal=1.0), e, res=4)
    H = z - 0.012
    k = (H - 0.05) / 0.2864
    r["coil"].scale = (1, 1, k)
    r["coilk"] = k
    d = r["drum"] = K.lathe(
        "drum",
        [(0, -0.05), (0.125, -0.05), (0.14, -0.035), (0.14, -0.012), (0.125, 0.0), (0, 0.0)],
        (0, 0, H),
        lit("drumm", "#ff2f3a", 0.2, 5),
        e,
        seg=48,
    )
    d.color = (0, 0, 0, 1)
    r["padH"] = H


def dustfall(r):
    """Golden sparks that burst from the star at the end."""
    rng = random.Random(3)
    r["sparks"] = []
    m = [K.glow("spk%d" % i, c, 16) for i, c in enumerate(("#ffd35a", "#fff0c8", "#ff9a4a"))]
    for i in range(150):
        o = K.ball("spk", rng.uniform(0.0035, 0.009), (0, 0, -9), m[i % 3], seg=6)
        v = V((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.45, 0.8))).normalized() * rng.uniform(0.7, 2.2)
        r["sparks"].append((o, v))


def build():
    r = {}
    room(r)
    tree(r)
    gifts()
    r["bars"] = []
    for kind, notes, size in (
        ("mel", N.MELODY, (0.19, 0.070, 0.022)),
        ("sec", N.SECOND, (0.15, 0.060, 0.020)),
        ("bas", N.BASS, (0.21, 0.105, 0.030)),
    ):
        for i, (t, mm, lv) in enumerate(notes):
            sz = size if lv >= 0.6 or kind != "mel" else (0.15, 0.058, 0.020)
            r["bars"].append((*bar(r, t, mm, sz, kind, round(i * 1.6 / len(notes), 2)), t, mm))
    spring(r)
    balls(r)
    dustfall(r)
    w = bpy.data.worlds.new("night")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*K.lin("#2a3a70"), 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
    r["key"] = K.area("L_key", (0, 0, 3.3), (0, 0, 1.0), 1.0, 60, "#ffd9b0")
    r["key"].rotation_mode = r["key"].rotation_mode
    r["rim"] = K.area("L_rim", (0, 0, 3), (0, 0, 1), 0.8, 90, "#7fa6ff")
    for n in ("key", "rim"):
        r[n].visible_glossy = False
        r[n].rotation_mode = "QUATERNION"
    r["ballL"] = K.point("L_ball", (0, 0, -9), 0.9, "#ffca7a", 0.05)
    r["ballL"].visible_glossy = False
    # lamps hidden among the branches: the tree itself gets brighter, turn after turn
    r["glow"] = []
    for i in range(14):
        t = N.T0 + (N.JUMP - N.T0) * (i + 0.5) / 14
        (x, y, z), a = N.helix(t, -0.10, 0.10)
        r["glow"].append((K.point("L_g", (x, y, z), 0, "#ffb050", 0.05), t))
    return r
