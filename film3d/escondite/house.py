"""The set of "el escondite perfecto": a two-storey house cut open like a doll's house on a snowy night. Living room
(left) | bookcase, one half of it a secret door | the hidden nook (right); the bedroom is upstairs."""

from __future__ import annotations

import math
import random
from pathlib import Path

import bpy
from mathutils import Euler, Matrix

from film3d.lib import kit as K

V = K.V
HERE = Path(__file__).parent
X0, X1, D, H = -3.6, 1.9, 3.0, 2.5  # left wall, right wall, depth, room height
UP = 2.66  # upstairs floor
HINGE = V((-0.32, 1.55, 0.0))
BOOKS = (
    "#b3392f",
    "#23566b",
    "#d99a32",
    "#3f6b45",
    "#7a3f5c",
    "#e3d3b0",
    "#c4622d",
    "#2f3e63",
    "#8f2b34",
    "#5f8a86",
    "#e0b45a",
    "#4a3527",
)
PHOTO = V((1.2, 2.53, 1.2))


def M():
    """The palette of materials."""
    m = {}
    m["floor"] = K.scan("floor", "herringbone_parquet", 1.5, tint="#ffd9b5", fallback="#8a5a35", rough=0.55, coat=0.05)
    m["floor2"] = K.scan("floor2", "wood_floor", 1.6, tint="#ffdcb8", fallback="#a9764a")
    m["oak"] = K.scan("oak", "oak_veneer_01", 1.1, tint="#c98a55", fallback="#7a4a28", rough=0.4, coat=0.2)
    m["dark"] = K.scan("darkwood", "ash_veneer", 0.9, tint="#8a5030", fallback="#4a2c1a", rough=0.4, coat=0.25)
    m["rough"] = K.scan("roughwood", "rough_wood", 1.3, tint="#e0b58c", fallback="#6a4a30")
    m["brick"] = K.scan("brick", "brick_4", 1.5, tint="#ffd0b8", fallback="#8a4a35")
    m["wall"] = K.scan("wall", "painted_plaster_wall", 2.0, tint="#4f8f94", fallback="#2f6a72", rough=0.8)
    m["wall2"] = K.scan("wall2", "painted_plaster_wall", 2.0, tint="#7f8fd0", fallback="#5a68a8", rough=0.8)
    m["cream"] = K.mat("cream", "#efe4cf", 0.6, bump=(30, 0.08))
    m["cut"] = K.mat("cut", "#a98f72", 0.85, bump=(40, 0.15))
    m["brass"] = K.mat("brass", "#d6a04a", 0.25, metal=1.0)
    m["snow"] = K.mat("snow", "#eef4ff", 0.6, sss=0.3, bump=(120, 0.2))
    m["velvet"] = K.mat("velvet", "#c4572f", 0.7, sheen=0.35, bump=(25, 0.12))
    m["shade"] = K.mat("shade", "#ffe2b0", 0.7, emit=1.6)
    m["leaf"] = K.mat("leaf", "#2f7d46", 0.4, coat=0.2)
    m["pot"] = K.mat("pot", "#c96f4a", 0.7)
    m["white"] = K.mat("whitep", "#f6f1e6", 0.45, coat=0.2)
    m["black"] = K.mat("blackp", "#17151a", 0.35, coat=0.4)
    m["roof"] = K.scan("roof", "clay_roof_tiles", 1.6, tint="#e08a70", fallback="#8a3f30")
    return m


def books(m, parent, y0, y1, x, z, hmax, rng, face=-1, gap=0.1):
    """A row of books along y, spines at x (facing -x), with little gaps and leaning ones."""
    y = y0
    while y < y1 - 0.03:
        if rng.random() < gap:
            y += rng.uniform(0.05, 0.14)
            continue
        w, h, d = rng.uniform(0.02, 0.05), hmax * rng.uniform(0.62, 0.93), rng.uniform(0.15, 0.2)
        if y + w > y1:
            break
        c = rng.choice(BOOKS)
        cm = K.mat("bk" + c[1:], c, 0.6, coat=0.1, bump=(50, 0.12))
        lean = rng.uniform(0.05, 0.16) if rng.random() < 0.08 else 0.0
        K.box(
            "book",
            (d, w, h),
            (x + d / 2, y + w / 2 + lean * h / 2, z + h / 2),
            cm,
            0.004,
            parent,
            rot=(-lean, 0, 0),
            seg=2,
        )
        if rng.random() < 0.55:
            for q in (0.2, 0.8):
                K.box("band", (0.004, w * 0.9, 0.008), (x - 0.0005, y + w / 2, z + h * q), m["brass"], 0.0, parent)
        y += w + 0.0015 + lean * h


def bookcase(m, parent, off, y0, y1, seed):
    """An oak bookcase from y0 to y1, front at x=-0.32. `off` is subtracted (the parent's position)."""
    rng = random.Random(seed)
    W, Hc = y1 - y0, 2.02
    o = V(off)

    def b(size, c, mm=None, bev=0.01):
        return K.box("case", size, V(c) - o, mm or m["oak"], bev, parent)

    yc = (y0 + y1) / 2
    for y in (y0 + 0.02, y1 - 0.02):
        b((0.3, 0.04, Hc), (-0.17, y, Hc / 2))
    b((0.02, W - 0.02, Hc - 0.04), (-0.03, yc, Hc / 2), m["dark"])
    levels = [0.1, 0.5, 0.88, 1.25, 1.62, 1.99]
    for z in levels:
        b((0.3, W - 0.03, 0.035), (-0.17, yc, z))
    b((0.32, W - 0.03, 0.1), (-0.17, yc, 0.045))
    b((0.36, W + 0.02, 0.05), (-0.18, yc, 2.03))
    for i, z in enumerate(levels[:-1]):
        books(
            m,
            parent,
            y0 + 0.05 - o.y,
            y1 - 0.05 - o.y,
            -0.29 - o.x,
            z + 0.018 - o.z,
            levels[i + 1] - z - 0.04,
            rng,
            gap=0.04 + 0.05 * (i == 2),
        )


def plant(m, loc, s, parent=None, seed=1, n=14):
    rng = random.Random(seed)
    K.lathe(
        "pot",
        [
            (0.0, 0),
            (0.09, 0),
            (0.11, 0.05),
            (0.13, 0.17),
            (0.14, 0.18),
            (0.14, 0.2),
            (0.12, 0.2),
            (0.12, 0.17),
            (0, 0.17),
        ],
        loc,
        m["pot"],
        parent,
        scale=s,
    )
    for _ in range(n):
        a, L, lift = rng.uniform(0, 6.28), rng.uniform(0.25, 0.5) * s, rng.uniform(0.5, 1.2)
        base = V(loc) + V((0, 0, 0.17 * s))
        dx = V((math.cos(a), math.sin(a), 0))

        def leaf(u, v, a=a, L=L, lift=lift, dx=dx, base=base):
            w = 0.05 * s * math.sin(math.pi * min(1, v * 0.92 + 0.06)) * (u - 0.5) * 2
            p = base + dx * (L * v * 0.9) + V((0, 0, L * lift * (v - 0.62 * v * v)))
            sd = V((-dx.y, dx.x, 0))
            return p + sd * w + V((0, 0, abs(w) * 0.35))

        K.sheet("leaf", leaf, 4, 8, m["leaf"], parent)


def picture(m, x, z, w, h, y, colours, seed, rot=(0, 0, 0)):
    K.box("frame", (w + 0.07, 0.035, h + 0.07), (x, y, z), m["dark"], 0.01)
    K.box("mount", (w, 0.012, h), (x, y - 0.016, z), m["cream"], 0.002)
    rng = random.Random(seed)
    K.box("art", (w * 0.76, 0.006, h * 0.76), (x, y - 0.022, z), K.mat("art" + colours[0][1:], colours[0], 0.8), 0.0)
    for i, c in enumerate(colours[1:]):
        r = rng.uniform(0.12, 0.2) * min(w, h)
        K.ball(
            "artd",
            (r * rng.uniform(1, 1.5), 0.003, r),
            (x + rng.uniform(-0.2, 0.2) * w, y - 0.026 - 0.001 * i, z + rng.uniform(-0.2, 0.2) * h),
            K.mat("art" + c[1:], c, 0.8),
            seg=24,
        )


def shell(m):
    mid, wid = (X0 + X1) / 2, X1 - X0
    b = K.box
    b("slab0", (wid + 0.3, D + 0.15, 0.16), (mid, D / 2 + 0.07, -0.085), m["cut"], 0.01)
    b("fl_liv", (3.6, D, 0.02), (-1.8, D / 2, -0.002), m["floor"], 0.0)
    b("fl_nook", (1.9, D - 0.4, 0.02), (0.95, D / 2 - 0.2, -0.002), m["rough"], 0.0)
    b("slab1", (wid + 0.3, D + 0.15, 0.14), (mid, D / 2 + 0.07, H + 0.072), m["cut"], 0.01)
    b("fl_bed", (wid, D, 0.02), (mid, D / 2, UP - 0.008), m["floor2"], 0.0)
    b("slab2", (wid + 0.3, D + 0.15, 0.14), (mid, D / 2 + 0.07, UP + H + 0.07), m["cut"], 0.01)
    for x, z in (
        (X0 - 0.075, H / 2 - 0.08),
        (X0 - 0.075, UP + H / 2),
        (X1 + 0.075, H / 2 - 0.08),
        (X1 + 0.075, UP + H / 2),
    ):
        b("side", (0.15, D + 0.15, H + 0.18), (x, D / 2 + 0.07, z), m["cut"], 0.01)
        s = 1 if x < 0 else -1
        up = z > UP
        b(
            "sidein",
            (0.01, D, H),
            (x + s * 0.08, D / 2, z + (0 if up else 0.08)),
            m["wall2"] if up else m["wall"] if x < 0 else m["rough"],
            0.0,
        )
    # back walls: living with a window (x -2.75..-1.75, z 0.5..2.05), nook (brick, nearer), bedroom with a round-ish window
    for name, mm, xa, xb, z, (wx0, wx1, wz0, wz1) in (
        ("bl", m["wall"], X0, -0.3, 0.0, (-2.75, -1.75, 0.55, 2.05)),
        ("bb", m["wall2"], X0, X1, UP, (-0.6, 0.5, 0.9, 1.95)),
    ):
        y = D + 0.05
        b(name, (wx0 - xa, 0.1, H), ((xa + wx0) / 2, y, z + H / 2), mm, 0.0)
        b(name, (xb - wx1, 0.1, H), ((xb + wx1) / 2, y, z + H / 2), mm, 0.0)
        b(name, (wx1 - wx0, 0.1, wz0), ((wx0 + wx1) / 2, y, z + wz0 / 2), mm, 0.0)
        b(name, (wx1 - wx0, 0.1, H - wz1), ((wx0 + wx1) / 2, y, z + (H + wz1) / 2), mm, 0.0)
        cx, cz, ww, wh = (wx0 + wx1) / 2, z + (wz0 + wz1) / 2, wx1 - wx0, wz1 - wz0
        for dx in (-ww / 2, 0, ww / 2):
            b("wf", (0.05 if dx else 0.03, 0.09, wh + 0.05), (cx + dx, D + 0.02, cz), m["white"], 0.008)
        for dz in (-wh / 2, 0.05, wh / 2):
            b("wf", (ww + 0.08, 0.09, 0.05 if abs(dz) > 0.1 else 0.03), (cx, D + 0.02, cz + dz), m["white"], 0.008)
        b("sill", (ww + 0.2, 0.2, 0.04), (cx, D - 0.04, cz - wh / 2 - 0.03), m["white"], 0.01)
        K.box("snowsill", (ww - 0.05, 0.1, 0.05), (cx, D + 0.12, cz - wh / 2 + 0.03), m["snow"], 0.024)
    b("bn", (2.2, 0.1, H), (0.8, 2.63, H / 2), m["brick"], 0.0)
    # wainscot and skirting in the living room, skirting upstairs
    for i in range(18):
        x = X0 + 0.1 + i * 0.185
        if not (-0.35 < x):
            b(
                "wain",
                (0.172, 0.025, 0.42 if -2.85 < x < -1.65 else 0.78),
                (x, D - 0.01, 0.21 if -2.85 < x < -1.65 else 0.39),
                m["cream"],
                0.008,
            )
    b("rail", (3.3, 0.05, 0.04), (-1.95, D - 0.02, 0.44 if False else 0.8), m["cream"], 0.01) if False else None
    b("skirt", (wid, 0.03, 0.12), (mid, D - 0.012, UP + 0.06), m["white"], 0.008)
    b("cornice", (3.3, 0.06, 0.07), (-1.95, D - 0.03, H - 0.035), m["cream"], 0.02)
    # partition above the bookcases, with the slot the periscope peeks through
    b("part", (0.3, D, 0.2), (-0.17, D / 2, H - 0.1), m["wall"], 0.0)
    b("post", (0.3, 0.05, H), (-0.17, 1.575, H / 2), m["oak"], 0.008)
    # the bit of wall by the cut, seen in section; the slot above it lets the periscope look out
    b("cutw", (0.29, 0.44, 2.05), (-0.17, 0.22, 1.025), m["cut"], 0.004)
    b("cutwf", (0.01, 0.43, 2.05), (-0.319, 0.225, 1.025), m["wall"], 0.0)
    b("cutww", (0.02, 0.43, 0.78), (-0.328, 0.225, 0.39), m["cream"], 0.004)
    b("postb", (0.28, 0.1, H), (-0.17, D - 0.03, H / 2), m["wall"], 0.0)


def roof(m):
    mid, z0 = (X0 + X1) / 2, UP + H + 0.14
    half, rise = (X1 - X0) / 2 + 0.45, 2.1
    L = math.hypot(half, rise)
    a = math.atan2(rise, half)
    for s in (-1, 1):
        c = V((mid + s * half / 2, D / 2 + 0.05, z0 + rise / 2 + 0.03))
        K.box("roof", (L + 0.1, D + 0.6, 0.12), c, m["roof"], 0.02, rot=(0, s * a, 0))

        def sn(u, v, s=s):
            q = u * (L + 0.12)
            edge = min(u, 1 - u, v, 1 - v)
            h = 0.26 * min(1, edge * 9) ** 0.5 + 0.03 * math.sin(u * 13 + v * 7) * min(1, edge * 6)
            p = V((mid + s * (half + 0.03) * (1 - u), -0.33 + (D + 0.72) * v, z0 + rise * u + 0.10))
            _ = q
            return p + V((s * math.sin(a), 0, math.cos(a))) * h + V((0, 0, -0.10 * max(0, 0.06 - u) / 0.06))

        K.sheet("roofsnow", sn, 40, 24, m["snow"], sub=1)
    # gable boards and the little attic window
    me = bpy.data.meshes.new("gable")
    me.from_pydata(
        [(mid - half + 0.35, 0.03, z0), (mid + half - 0.35, 0.03, z0), (mid, 0.03, z0 + rise - 0.26)], [], [(0, 1, 2)]
    )
    me.materials.append(m["rough"])
    K.link(bpy.data.objects.new("gable", me)).modifiers.new("s", "SOLIDIFY").thickness = 0.05
    ring = K.tube(
        "attic",
        [
            (mid + 0.3 * math.cos(i * math.pi / 8), -0.02, z0 + 0.75 + 0.3 * math.sin(i * math.pi / 8))
            for i in range(16)
        ],
        0.035,
        m["white"],
        cyclic=True,
    )
    K.ball("atticg", (0.29, 0.02, 0.29), (mid, -0.01, z0 + 0.75), K.glow("atticg", "#ffc36b", 2.2))
    K.box("chim", (0.5, 0.5, 1.3), (mid + 1.55, 1.9, z0 + 1.35), m["brick"], 0.02)
    K.box("chims", (0.6, 0.6, 0.14), (mid + 1.55, 1.9, z0 + 2.05), m["snow"], 0.06)
    _ = ring


def outside(m):
    rng = random.Random(9)

    def g(u, v):
        x, y = -16 + 32 * u, -14 + 40 * v
        d = max(0, abs(x + 0.85) - 3.0) + max(0, y - 3.2) * 0.6 + max(0, -y - 0.4) * 0.5
        return (
            x,
            y,
            -0.16
            + min(1, d * 0.3) * (0.28 * math.sin(x * 0.55 + 1) * math.cos(y * 0.4) + 0.16 * math.sin(x * 1.3 + y)),
        )

    K.sheet("ground", g, 90, 90, m["snow"])
    green = K.mat("pine", "#1f4a3c", 0.8, bump=(18, 0.5))
    for i in range(26):
        x = rng.uniform(-13, 11)
        y = rng.uniform(5.5, 17)
        if i < 6:
            x, y = (-5.4, 1.6, -6.6, 4.2, 5.4, -7.6)[i], (2.2, 9, 5, 3.2, 6, 3)[i]
        if -4.4 < x < 2.6 and y < 5.5:
            continue
        s = rng.uniform(1.6, 3.2)
        K.lathe(
            "trunk", [(0.0, -0.2), (0.09, -0.2), (0.07, 0.5), (0, 0.5)], (x, y, 0), m["rough"], scale=s * 0.8, seg=10
        )
        for k in range(5):
            r = (0.62 - 0.11 * k) * s * 0.75
            z = (0.35 + 0.33 * k) * s * 0.8
            K.lathe(
                "pine",
                [
                    (0, 0.1 * s),
                    (r * 0.6, 0.03 * s),
                    (r, -0.02 * s),
                    (r * 0.93, 0.05 * s),
                    (r * 0.42, 0.26 * s),
                    (0, 0.46 * s),
                ],
                (x, y, z),
                green,
                seg=14,
            )
            K.lathe(
                "pinesnow",
                [(r * 0.80, 0.11 * s), (r * 0.78, 0.15 * s), (r * 0.40, 0.31 * s), (0, 0.49 * s)],
                (x, y, z),
                m["snow"],
                seg=14,
            )
    for i in range(16):  # a picket fence at the sides
        for sx in (-1, 1):
            x = (X0 - 0.5 - i * 0.24) if sx < 0 else X1 + 0.5 + i * 0.24
            K.box("picket", (0.1, 0.035, 0.62), (x, 0.7, 0.2), m["white"], 0.02)
            K.box("psnow", (0.12, 0.06, 0.04), (x, 0.7, 0.53), m["snow"], 0.018)
    for sx, x in ((-1, X0 - 2.3), (1, X1 + 2.3)):
        K.box("fr", (3.8, 0.03, 0.06), (x, 0.74, 0.35), m["white"], 0.01)
    # stars and moon
    w = bpy.data.worlds.new("night")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc, sep, ramp = (
        nt.nodes.new("ShaderNodeTexCoord"),
        nt.nodes.new("ShaderNodeSeparateXYZ"),
        nt.nodes.new("ShaderNodeValToRGB"),
    )
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*K.lin("#5a78b8"), 1)
    e[1].position, e[1].color = 0.55, (*K.lin("#0c1638"), 1)
    e.new(0.18).color = (*K.lin("#2c4688"), 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.55
    st = K.glow("star", "#dfe8ff", 6)
    me = bpy.data.meshes.new("stars")
    vs, fs = [], []
    for _ in range(260):
        a, el = rng.uniform(0.15, 2.99), rng.uniform(0.06, 1.2)
        c = V((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))) * 90
        r = 0.05 + 0.13 * rng.random() ** 4
        i = len(vs)
        vs += [c + V((r, 0, 0)), c + V((0, 0, r)), c + V((-r, 0, 0)), c + V((0, 0, -r))]
        fs.append((i, i + 1, i + 2, i + 3))
    me.from_pydata([tuple(v) for v in vs], [], fs)
    me.materials.append(st)
    K.link(bpy.data.objects.new("stars", me))
    K.ball("moon", 2.6, (-13, 70, 32), K.glow("moon", "#fff3d6", 5))
    flakes(m)


def flakes(m):
    """Snowflakes: two layers that fall and drift (animated by shots.py)."""
    rng = random.Random(2)
    fl = K.glow("flake", "#e8f0ff", 0.9)
    for q in range(2):
        me = bpy.data.meshes.new("flakes")
        vs, fs = [], []
        for _ in range(420):
            c = V((rng.uniform(-8, 7), rng.uniform(-9, -0.8), rng.uniform(-2, 16)))
            r = rng.uniform(0.010, 0.022)
            i = len(vs)
            vs += [c + V(d) * r for d in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            fs += [
                (i, i + 1, i + 4),
                (i + 1, i + 2, i + 4),
                (i + 2, i + 3, i + 4),
                (i + 3, i, i + 4),
                (i + 1, i, i + 5),
                (i + 2, i + 1, i + 5),
                (i + 3, i + 2, i + 5),
                (i, i + 3, i + 5),
            ]
        me.from_pydata([tuple(v) for v in vs], [], fs)
        K.smooth(me)
        me.materials.append(fl)
        K.link(bpy.data.objects.new(f"flakes{q}", me))


def curtain(m, name, xa, xb, folds, z0, z1, y, mat, bulge=None):
    w = xb - xa

    def fn(u, v, b=0.0):
        x = xa + w * u
        amp = 0.045 * (0.55 + 0.45 * (1 - v))
        yy = y + amp * math.sin(u * folds * 6.283) + 0.012 * math.sin(u * 23 + v * 4)
        yy -= (
            b * 0.415 * math.exp(-(((x - bulge) / 0.36) ** 4)) * math.exp(-(((v - 0.40) / (0.35 if v > 0.4 else 0.62)) ** 4))
            if bulge is not None
            else 0
        )
        return x + 0.01 * math.sin(v * 9 + u * 30), yy, z0 + (z1 - z0) * v

    ob = K.sheet(name, fn, int(folds * 12), 30, mat, sub=1)
    if bulge is not None:
        ob.shape_key_add(name="Basis")
        kb = ob.shape_key_add(name="bulge")
        nu, nv = int(folds * 12), 30
        for j in range(nv + 1):
            for i in range(nu + 1):
                kb.data[j * (nu + 1) + i].co = fn(i / nu, j / nv, 1.0)
    return ob


def living(m, r):
    rug = K.mat("rug", "#a8362f", 0.95, sheen=0.08, bump=(160, 0.4))
    rug2 = K.mat("rug2", "#efd9ab", 0.95, sheen=0.08, bump=(160, 0.4))
    c = (-1.75, 1.35, 0)
    for k, (rr, mm) in enumerate(((1.12, rug), (1.02, rug2), (0.96, rug), (0.5, rug2), (0.44, rug))):
        K.lathe("rug", [(0, 0.012 + 0.003 * k), (rr * 0.98, 0.012 + 0.003 * k), (rr, 0.004)], c, mm, seg=64)
    # armchair
    ch = K.empty("armchair", (-2.95, 1.75, 0))
    ch.rotation_euler = (0, 0, math.radians(38))
    vel = m["velvet"]
    K.box("seat", (0.62, 0.62, 0.2), (0, -0.02, 0.36), vel, 0.08, ch, seg=5)
    K.box("base", (0.78, 0.66, 0.2), (0, 0.02, 0.21), vel, 0.05, ch, seg=4)
    K.box("back", (0.76, 0.2, 0.78), (0, 0.32, 0.68), vel, 0.095, ch, rot=(-0.14, 0, 0), seg=6)
    for s in (-1, 1):
        K.box("arm", (0.17, 0.68, 0.4), (s * 0.39, 0.0, 0.42), vel, 0.08, ch, seg=5)
        for y in (-0.25, 0.27):
            K.lathe("leg", [(0, 0), (0.018, 0), (0.03, 0.12), (0, 0.12)], (s * 0.32, y, 0), m["dark"], ch, seg=12)
    K.box(
        "cush",
        (0.36, 0.12, 0.34),
        (0.05, 0.17, 0.62),
        K.mat("cush", "#e8b04a", 0.8, sheen=0.6, bump=(60, 0.3)),
        0.058,
        ch,
        rot=(-0.3, 0.1, 0.1),
        seg=5,
    )
    # lamp
    lx, ly = -3.25, 2.55
    K.lathe(
        "lampb",
        [(0, 0), (0.15, 0), (0.15, 0.02), (0.02, 0.04), (0.014, 0.06), (0.014, 1.5), (0, 1.5)],
        (lx, ly, 0),
        m["brass"],
    )
    K.lathe("lamps", [(0.25, 1.38), (0.15, 1.72)], (lx, ly, 0), m["shade"])
    r["lamp"] = K.point("L_lamp", (lx, ly, 1.52), 45, "#ffc080", 0.07)
    # side table, clock, pictures, plant
    K.lathe(
        "table",
        [
            (0, 0),
            (0.14, 0),
            (0.13, 0.03),
            (0.025, 0.05),
            (0.02, 0.45),
            (0.2, 0.47),
            (0.22, 0.48),
            (0.22, 0.5),
            (0, 0.5),
        ],
        (-2.35, 2.35, 0),
        m["dark"],
    )
    K.lathe(
        "mug",
        [(0, 0), (0.035, 0), (0.04, 0.01), (0.04, 0.085), (0.035, 0.085), (0.034, 0.015), (0, 0.015)],
        (-2.3, 2.27, 0.5),
        m["white"],
    )
    for i, cc in enumerate(("#23566b", "#d99a32", "#8f2b34")):
        K.box(
            "tb",
            (0.2 - 0.02 * i, 0.15, 0.028),
            (-2.42, 2.4, 0.515 + 0.029 * i),
            K.mat("bk" + cc[1:], cc, 0.6),
            0.005,
            rot=(0, 0, 0.3 * i - 0.2),
        )
    plant(m, (-1.35, 2.68, 0), 1.35, seed=5, n=16)
    picture(m, -1.05, 1.62, 0.42, 0.52, D - 0.02, ("#e9c46a", "#264653", "#e76f51", "#2a9d8f"), 1)
    picture(m, -0.62, 1.38, 0.26, 0.32, D - 0.02, ("#457b9d", "#f1faee", "#e63946"), 2)
    picture(m, -3.2, 1.98, 0.36, 0.3, D - 0.02, ("#6a994e", "#f2e8cf", "#bc4749"), 3)
    cu = K.mat("curt", "#b8352a", 0.8, sheen=0.12, bump=(70, 0.15))
    K.tube("rod", [(-3.02, D - 0.12, 2.2), (-1.3, D - 0.12, 2.2)], 0.016, m["brass"], kind="POLY")
    curtain(m, "curtL", -3.0, -2.62, 4, 0.12, 2.2, D - 0.20, cu)
    r["curt"] = curtain(m, "curtR", -2.18, -1.36, 7, 0.12, 2.2, D - 0.205, cu, bulge=-1.78)
    # on top of the bookcases: a box, a globe, a small plant (they hide the periscope's head)
    K.box("hat", (0.24, 0.34, 0.17), (-0.18, 2.35, 2.14), K.mat("hatb", "#e3d3b0", 0.8), 0.02)
    K.ball("globe", 0.09, (-0.2, 1.85, 2.2), K.mat("globe", "#3f8fb0", 0.3, coat=0.6))
    K.lathe(
        "gst",
        [(0, 0), (0.06, 0), (0.05, 0.02), (0.012, 0.03), (0.012, 0.07), (0, 0.07)],
        (-0.2, 1.85, 2.055),
        m["brass"],
        seg=20,
    )


def nook(m, r):
    """Behind the bookcase: bricks, planks, fairy lights, cushions, comics, a lantern and an old photograph."""
    # plank wall on the right is the side wall; sloped under-stairs beams above
    for i in range(6):
        K.box("beam", (0.09, 2.3, 0.09), (0.15 + i * 0.34, 1.4, 2.40 - 0.0 * i), m["dark"], 0.012)
    for i in range(5):  # the underside of a staircase, coming down on the right
        K.box("stair", (0.34, 2.2, 0.05), (1.75 - 0.0 - i * 0.24, 1.45, 1.62 + i * 0.2), m["rough"], 0.01)
        K.box("riser", (0.03, 2.2, 0.2), (1.88 - i * 0.24, 1.45, 1.53 + i * 0.2), m["rough"], 0.006)
    rng = random.Random(3)
    cols = ("#3d7f8a", "#e3a23c", "#b8452f", "#5c4a86", "#dcc79a")
    for i, (x, y, rz, s) in enumerate(
        (
            (1.45, 2.05, 0.2, 1.15),
            (1.05, 2.25, -0.2, 1.0),
            (1.55, 1.45, 1.2, 1.05),
            (0.62, 2.3, 0.1, 0.95),
            (1.32, 1.75, 0.5, 0.9),
        )
    ):
        K.box(
            "cushion",
            (0.52 * s, 0.5 * s, 0.17 * s),
            (x, y, 0.09 * s + (0.12 if i == 4 else 0)),
            K.mat("cs" + cols[i][1:], cols[i], 0.85, sheen=0.7, bump=(45, 0.35)),
            0.08 * s,
            rot=(rng.uniform(-0.1, 0.1) + (0.9 if i in (1, 3) else 0), rng.uniform(-0.1, 0.1), rz),
            seg=6,
        )
    # a knitted blanket on the floor
    K.sheet(
        "blanket",
        lambda u, v: (
            0.25 + 1.4 * u,
            0.6 + 1.5 * v,
            0.026 + 0.010 * math.sin(u * 11) * math.sin(v * 9) + 0.008 * math.sin(v * 25),
        ),
        40,
        40,
        K.mat("blanket", "#d8c39a", 0.95, sheen=0.7, bump=(200, 0.5)),
        thick=0.014,
    )
    # crate with the lantern, comics, a toy robot
    for k in range(3):
        K.box("crate", (0.42, 0.03, 0.09), (0.62, 1.84, 0.06 + 0.11 * k), m["rough"], 0.008)
        K.box("crate", (0.03, 0.3, 0.09), (0.42, 1.98, 0.06 + 0.11 * k), m["rough"], 0.008)
        K.box("crate", (0.03, 0.3, 0.09), (0.82, 1.98, 0.06 + 0.11 * k), m["rough"], 0.008)
    K.box("cratet", (0.46, 0.36, 0.025), (0.62, 1.98, 0.345), m["rough"], 0.006)
    glass = K.mat("glass", "#ffffff", 0.05, alpha=0.18, coat=1.0)
    lp = (0.56, 1.95, 0.358)
    K.lathe("lant", [(0, 0), (0.07, 0), (0.075, 0.02), (0.05, 0.035), (0, 0.035)], lp, m["brass"], seg=24)
    K.lathe("lantg", [(0.05, 0.035), (0.068, 0.08), (0.06, 0.15), (0.04, 0.17)], lp, glass, seg=24)
    K.lathe("lantt", [(0.045, 0.168), (0.05, 0.18), (0.02, 0.21), (0, 0.215)], lp, m["brass"], seg=24)
    K.tube(
        "lanth",
        [
            (lp[0] - 0.05, lp[1], lp[2] + 0.17),
            (lp[0] - 0.05, lp[1], lp[2] + 0.27),
            (lp[0] + 0.05, lp[1], lp[2] + 0.27),
            (lp[0] + 0.05, lp[1], lp[2] + 0.17),
        ],
        0.005,
        m["brass"],
    )
    K.ball("flame", (0.016, 0.016, 0.034), (lp[0], lp[1], lp[2] + 0.09), K.glow("flame", "#ffb04a", 30), seg=16)
    r["lantern"] = K.point("L_lantern", (lp[0], lp[1] - 0.02, lp[2] + 0.1), 11, "#ffab60", 0.03)
    for i in range(7):
        c = cols[i % 5]
        K.box(
            "comic",
            (0.2, 0.27, 0.012),
            (1.02 + rng.uniform(-0.02, 0.02), 1.12, 0.036 + 0.0125 * i),
            K.mat("bk" + c[1:], c, 0.5, coat=0.3),
            0.003,
            rot=(0, 0, rng.uniform(-0.25, 0.25)),
        )
    rob = K.empty("robot", (0.76, 1.98, 0.358))
    rm, rd = K.mat("robm", "#8fb6bd", 0.3, metal=0.7), K.mat("robr", "#d8472f", 0.4, coat=0.5)
    K.box("rb", (0.07, 0.05, 0.08), (0, 0, 0.075), rm, 0.012, rob)
    K.box("rh", (0.058, 0.048, 0.045), (0, 0, 0.145), rm, 0.012, rob)
    for s in (-1, 1):
        K.box("rl", (0.024, 0.035, 0.04), (s * 0.018, 0, 0.02), rd, 0.006, rob)
        K.box("ra", (0.018, 0.022, 0.06), (s * 0.047, -0.004, 0.08), rd, 0.006, rob)
        K.ball("re", 0.008, (s * 0.013, -0.025, 0.15), K.glow("robe", "#ffe08a", 6), rob, seg=12)
    # shelf with jars, drawings pinned on the bricks
    K.box("shelf", (0.62, 0.17, 0.03), (0.52, 2.48, 1.32), m["rough"], 0.008)
    for i, c in enumerate(("#e76f51", "#e9c46a", "#7fb069", "#5aa9c9")):
        x = 0.3 + i * 0.14
        K.lathe(
            "jar",
            [(0, 0), (0.042, 0), (0.046, 0.01), (0.046, 0.09), (0.034, 0.105), (0.034, 0.12)],
            (x, 2.47, 1.336),
            glass,
            seg=20,
        )
        for q in range(9):
            K.ball(
                "marble",
                0.0125,
                (x + 0.024 * math.cos(q * 2.4), 2.47 + 0.024 * math.sin(q * 2.4), 1.352 + 0.0085 * q),
                K.mat("mar" + c[1:], c, 0.15, coat=1),
                seg=12,
            )
        K.lathe("lid", [(0, 0.118), (0.038, 0.118), (0.038, 0.135), (0, 0.137)], (x, 2.47, 1.336), m["brass"], seg=20)
    draw(m)
    # the old photograph in its frame
    p = PHOTO
    K.box("phf", (0.36, 0.035, 0.45), p + V((0, 0.01, 0)), m["dark"], 0.014, rot=(0, 0.05, 0))
    ph = K.sheet("photo", lambda u, v: ((u - 0.5) * 0.28, 0, (v - 0.5) * 0.37), 2, 2, photo_mat(), sub=0)
    uv = ph.data.uv_layers.new()
    for poly in ph.data.polygons:
        for li in poly.loop_indices:
            co = ph.data.vertices[ph.data.loops[li].vertex_index].co
            uv.data[li].uv = (co.x / 0.28 + 0.5, co.z / 0.37 + 0.5)
    ph.location, ph.rotation_euler = p + V((0, -0.0095, 0)), (0, 0.05, 0)
    K.ball("nail", 0.01, p + V((0, -0.01, 0.27)), m["brass"], seg=12)
    # fairy lights: strands along the beams and down the bricks; each bulb's object colour is its brightness
    r["bulbs"] = []
    wire = K.mat("wire", "#2a221c", 0.6)
    bulb = bulb_mat()
    strands = [
        [(0.02, 0.5, 2.3), (0.5, 0.62, 2.12), (1.0, 0.5, 2.28), (1.45, 0.62, 2.1), (1.8, 0.5, 2.1)],
        [(0.02, 1.4, 2.32), (0.45, 1.5, 2.08), (0.95, 1.4, 2.28), (1.35, 1.5, 2.02), (1.75, 1.4, 1.95)],
        [(0.0, 2.5, 2.3), (0.35, 2.52, 1.95), (0.8, 2.54, 2.2), (1.25, 2.52, 1.75), (1.6, 2.5, 1.95), (1.8, 2.5, 1.5)],
    ]
    for st in strands:
        pts = []
        for a, b in zip(st, st[1:]):
            for i in range(6):
                t = i / 6
                q = V(a).lerp(V(b), t)
                q.z -= 0.09 * math.sin(math.pi * t) * 1.0
                pts.append(q)
        pts.append(V(st[-1]))
        K.tube("wire", pts, 0.004, wire, res=2)
        for i, q in enumerate(pts[1::2]):
            o = K.ball("bulb", (0.017, 0.017, 0.024), q + V((0, -0.004, -0.026)), bulb, seg=14)
            o.color = (1, 1, 1, 1)
            r["bulbs"].append(o)
    r["fairy"] = [
        K.point("L_fairy", p, 10, "#ffcf9c", 0.12) for p in ((0.45, 0.75, 1.98), (1.35, 1.0, 1.9), (0.9, 2.2, 1.8))
    ]
    periscope(m, r)


def bulb_mat():
    m = bpy.data.materials.new("bulb")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    oi, e, o, mm = (
        nt.nodes.new(x)
        for x in ("ShaderNodeObjectInfo", "ShaderNodeEmission", "ShaderNodeOutputMaterial", "ShaderNodeMath")
    )
    mm.operation = "MULTIPLY"
    mm.inputs[1].default_value = 12
    nt.links.new(oi.outputs["Color"], mm.inputs[0])
    e.inputs[0].default_value = (*K.lin("#ffc06a"), 1)
    nt.links.new(mm.outputs[0], e.inputs[1])
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def photo_mat():
    m = K.mat("photo", "#c9b08a", 0.6)
    f = HERE / "photo.jpg"
    if f.exists() and not m.node_tree.nodes.get("img"):
        n = m.node_tree.nodes.new("ShaderNodeTexImage")
        n.name = "img"
        n.image = bpy.data.images.load(str(f))
        m.node_tree.links.new(n.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def draw(m):
    """Children's drawings on paper, pinned to the bricks: a rocket, a sun and a house, a dinosaur."""
    paper = K.mat("paper", "#f7efdc", 0.85, bump=(30, 0.1))
    ink = {c: K.mat("ink" + c[1:], c, 0.8) for c in ("#d8472f", "#2f6db0", "#e8a830", "#3b8c4d", "#3a3038")}

    def pg(x, z, rot, strokes):
        o = K.empty("page", (x, 2.565, z))
        o.rotation_euler = (0, rot, 0)
        K.box("pap", (0.24, 0.004, 0.3), (0, 0, 0), paper, 0.0, o)
        K.ball("pin", 0.011, (0, -0.008, 0.135), ink["#d8472f"], o, seg=12)
        for c, pts in strokes:
            K.tube("ink", [(a * 0.1, -0.004, b * 0.1) for a, b in pts], 0.0032, ink[c], o, res=2)

    circ = lambda x, y, r, n=12: [
        (x + r * math.cos(i * 6.283 / n), y + r * math.sin(i * 6.283 / n)) for i in range(n + 1)
    ]  # noqa: E731
    pg(
        0.92,
        1.0,
        0.08,
        [
            ("#d8472f", [(0, 1), (-0.35, 0.3), (-0.35, -0.6), (0.35, -0.6), (0.35, 0.3), (0, 1)]),
            ("#2f6db0", circ(0, 0.2, 0.15)),
            ("#e8a830", [(-0.2, -0.65), (-0.1, -1.1), (0, -0.75), (0.1, -1.15), (0.2, -0.65)]),
        ],
    )
    pg(
        1.58,
        1.12,
        -0.1,
        [
            ("#e8a830", circ(-0.5, 0.75, 0.22)),
            ("#3a3038", [(-0.6, -0.9), (-0.6, 0), (0, 0.45), (0.65, 0), (0.65, -0.9), (-0.6, -0.9)]),
            ("#2f6db0", [(-0.1, -0.9), (-0.1, -0.4), (0.2, -0.4), (0.2, -0.9)]),
        ],
    )
    pg(
        0.28,
        0.95,
        -0.06,
        [
            (
                "#3b8c4d",
                [
                    (-0.9, -0.5),
                    (-0.4, -0.1),
                    (0, 0.1),
                    (0.3, 0.6),
                    (0.7, 0.7),
                    (0.75, 0.45),
                    (0.45, 0.35),
                    (0.4, -0.2),
                    (0.4, -0.8),
                    (0.2, -0.8),
                    (0.1, -0.4),
                    (-0.2, -0.8),
                    (-0.35, -0.4),
                    (-0.9, -0.5),
                ],
            )
        ],
    )


def periscope(m, r):
    """A wooden square tube through the slot above the bookcase, its front cut open: two mirrors at 45 degrees."""
    root = r["peri"] = K.empty("peri", (0, 0, 0))
    y, w = 0.62, 0.15
    zt, zb = 2.13, 0.93
    xt = 0.12
    red = K.mat("perir", "#c23b2c", 0.4, coat=0.5)
    b = K.box
    b("pt", (0.012, w, zt - zb + w - 0.0), (xt + w / 2, y, (zt + zb) / 2 - w * 0.0 + 0.0), red, 0.003, root)
    root["zb"], root["zt"], root["x"], root["y"] = zb, zt, xt, y
    # the wall on the kid's side is open at the bottom; the wall on the living side is open at the top
    ob = bpy.data.objects["pt"]
    ob.scale.z = (zt - zb) / (zt - zb + w)
    ob.location.z = (zt + zb) / 2 + w / 2
    b("pt2", (0.012, w, zt - zb), (xt - w / 2, y, (zt + zb) / 2 - w / 2), red, 0.003, root)
    b("ptb", (w + 0.012, 0.012, zt - zb + w), (xt, y + w / 2, (zt + zb) / 2), red, 0.003, root)
    b("ptop", (w + 0.03, w + 0.02, 0.014), (xt, y, zt + w / 2 + 0.006), m["brass"], 0.004, root)
    b("pbot", (w + 0.03, w + 0.02, 0.014), (xt, y, zb - w / 2 - 0.006), m["brass"], 0.004, root)
    mir = K.mat("mirror", "#f4f8ff", 0.01, metal=1.0)
    for z in (zt, zb):
        b("mir", (w * 1.32, w * 0.94, 0.008), (xt, y, z), mir, 0.0, root, rot=(0, math.radians(-45), 0))
        b(
            "mirb",
            (w * 1.36, w * 0.96, 0.01),
            V((xt, y, z)) + V((0.0065, 0, 0.0065)) * (1 if z == zt else -1),
            m["brass"],
            0.002,
            root,
            rot=(0, math.radians(-45), 0),
        )
    K.tube(
        "eyep",
        [
            (xt + w / 2 + 0.028, y + 0.055 * math.cos(i * 6.283 / 12), zb + 0.055 * math.sin(i * 6.283 / 12))
            for i in range(12)
        ],
        0.012,
        m["black"],
        root,
        cyclic=True,
    )
    # the light that travels through it
    lm = K.glow("ray", "#ffe39a", 7)
    pts = [V((-1.7, y - 0.04, 1.75)), V((xt, y - 0.04, zt)), V((xt, y - 0.04, zb)), V((0.36, y - 0.04, zb + 0.0))]
    r["ray"] = []
    for a, c in zip(pts, pts[1:]):
        o = K.tube("ray", [(0, 0, 0), (0, 0, 1)], 0.006, lm, kind="POLY", res=3)
        o.location = a
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = V((0, 0, 1)).rotation_difference((c - a).normalized())
        o["len"] = (c - a).length
        r["ray"].append(o)


def bedroom(m, r):
    z = UP
    wood = m["oak"]
    # the bed: a high frame, so there is room underneath
    bx, by = -2.35, 1.85
    K.box("bedf", (1.95, 1.15, 0.13), (bx, by, z + 0.72), wood, 0.03)
    for sx in (-0.92, 0.92):
        for sy in (-0.52, 0.52):
            K.lathe(
                "bedl",
                [(0, 0), (0.045, 0), (0.05, 0.06), (0.035, 0.1), (0.045, 0.7), (0, 0.7)],
                (bx + sx, by + sy, z),
                wood,
                seg=16,
            )
    K.box("head", (0.09, 1.2, 0.95), (bx - 0.98, by, z + 1.0), wood, 0.035)
    K.box("matt", (1.85, 1.08, 0.2), (bx, by, z + 0.86), m["white"], 0.07, seg=5)
    du = K.mat("duvet", "#3f74b8", 0.85, sheen=0.7, bump=(14, 0.35))

    def dv(u, v):
        x = bx - 0.42 + 1.4 * u
        t = v * 1.56 - 0.2
        yy, zz = by - 0.6 + 1.16 * K.clamp(t), z + 1.0
        if t < 0:
            yy, zz = by - 0.605 - 0.02 * math.sin(u * 20), zz + t * 0.95 + 0.02
        if t > 1:
            yy, zz = by + 0.59, zz - (t - 1) * 0.6
        puff = 0.035 * abs(math.sin(u * 4 * math.pi)) ** 0.5 * abs(math.sin(K.clamp(t) * 3 * math.pi)) ** 0.5
        return x, yy, zz + puff + 0.012 * math.sin(u * 9 + v * 5)

    K.sheet("duvet", dv, 48, 40, du, thick=0.03)
    K.box(
        "pill",
        (0.36, 0.68, 0.16),
        (bx - 0.68, by, z + 1.05),
        K.mat("pill", "#fff7ea", 0.85, sheen=0.5, bump=(12, 0.3)),
        0.075,
        rot=(0, -0.25, 0),
        seg=6,
    )
    K.lathe(
        "rug3",
        [(0, 0.014), (0.78, 0.014), (0.8, 0.004)],
        (-0.75, 1.1, z),
        K.mat("rugb", "#e9b44c", 0.95, sheen=0.6, bump=(170, 0.4)),
        seg=48,
    )
    K.lathe(
        "rug4",
        [(0, 0.018), (0.55, 0.018), (0.56, 0.006)],
        (-0.75, 1.1, z),
        K.mat("rugc", "#f6ecd2", 0.95, sheen=0.6, bump=(170, 0.4)),
        seg=48,
    )
    # wardrobe, toy chest, desk lamp, globe, bunting
    K.box("ward", (0.95, 0.55, 1.95), (1.35, 2.65, z + 0.98), wood, 0.025)
    for s in (-1, 1):
        K.box("wdoor", (0.43, 0.03, 1.75), (1.35 + s * 0.225, 2.365, z + 1.0), m["dark"], 0.012)
        K.ball("knob", 0.02, (1.35 + s * 0.04, 2.34, z + 1.0), m["brass"], seg=16)
    tc = K.mat("toyc", "#d8573a", 0.5, coat=0.3)
    K.box("toy", (0.7, 0.42, 0.36), (0.4, 2.6, z + 0.19), tc, 0.03)
    for i, c in enumerate(("#e9c46a", "#5aa9c9", "#7fb069", "#b8452f")):
        K.ball(
            "toyb",
            0.09,
            (0.18 + 0.15 * i, 2.58 + 0.05 * (i % 2), z + 0.42 + 0.02 * (i % 2)),
            K.mat("toy" + c[1:], c, 0.4, coat=0.6),
            seg=20,
        )
    K.box("night", (0.36, 0.34, 0.5), (-1.02, 2.72, z + 0.25), wood, 0.02)
    K.lathe(
        "nl",
        [(0, 0), (0.06, 0), (0.05, 0.03), (0.012, 0.05), (0.012, 0.18), (0, 0.18)],
        (-1.02, 2.7, z + 0.5),
        m["brass"],
        seg=20,
    )
    K.lathe("nls", [(0.12, 0.15), (0.07, 0.29)], (-1.02, 2.7, z + 0.5), m["shade"], seg=24)
    r["night"] = K.point("L_night", (-1.02, 2.68, z + 0.72), 32, "#ffb066", 0.06)
    picture(m, -2.35, z + 1.75, 0.5, 0.4, D - 0.02, ("#1d3557", "#f1faee", "#e63946", "#e9c46a"), 7)
    picture(m, -1.55, z + 1.7, 0.3, 0.4, D - 0.02, ("#f4a261", "#264653", "#2a9d8f"), 8)
    cols = ("#e76f51", "#e9c46a", "#2a9d8f", "#457b9d", "#d8573a")
    K.tube(
        "bstr",
        [(X0 + 0.1 + i * 0.27, 2.9, z + 2.3 - 0.1 * math.sin(math.pi * ((i % 7) / 7))) for i in range(20)],
        0.005,
        m["white"],
        res=2,
    )
    for i in range(19):
        x = X0 + 0.23 + i * 0.27
        zz = z + 2.3 - 0.1 * math.sin(math.pi * (((i + 0.5) % 7) / 7))
        K.sheet(
            "flag",
            lambda u, v, x=x, zz=zz: (x + (u - 0.5) * 0.2 * (1 - v), 2.89, zz - 0.2 * v),
            2,
            3,
            K.mat("flg" + cols[i % 5][1:], cols[i % 5], 0.8),
            sub=0,
        )
    cb = K.mat("curtb", "#e9b44c", 0.75, sheen=0.7)
    curtain(m, "cb1", -0.95, -0.55, 4, z + 0.75, z + 2.12, D - 0.12, cb)
    curtain(m, "cb2", 0.45, 0.85, 4, z + 0.75, z + 2.12, D - 0.12, cb)
    K.tube("rodb", [(-1.0, D - 0.12, z + 2.12), (0.9, D - 0.12, z + 2.12)], 0.014, m["brass"], kind="POLY")


def cat(r):
    """An orange tabby, sitting; its head, tail and one front paw move."""
    from film3d.lib import people

    f = K.mat("fur", "#e58a35", 0.8, sheen=0.6)
    nt = f.node_tree
    b = nt.nodes["Principled BSDF"]
    tc, w, rp = (
        nt.nodes.new("ShaderNodeTexCoord"),
        nt.nodes.new("ShaderNodeTexWave"),
        nt.nodes.new("ShaderNodeValToRGB"),
    )
    w.bands_direction = "Z"
    w.inputs["Scale"].default_value, w.inputs["Distortion"].default_value, w.inputs["Detail"].default_value = 9, 5, 2
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = 0.25, (*K.lin("#b45a1c"), 1)
    rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = 0.5, (*K.lin("#ec9a45"), 1)
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    nt.links.new(w.outputs["Fac"], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    cream, pink = K.mat("furc", "#fbe9cf", 0.8, sheen=0.6), K.mat("catp", "#e88a86", 0.5)
    root = r["cat"] = K.empty("cat")
    K.clay(
        "catb",
        [
            ("ball", (0, 0.03, 0.13), (0.105, 0.125, 0.13)),
            ("ball", (0, -0.02, 0.22), (0.075, 0.08, 0.11)),
            ("ball", (0.075, 0.03, 0.075), (0.055, 0.095, 0.075)),
            ("ball", (-0.075, 0.03, 0.075), (0.055, 0.095, 0.075)),
            ("caps", (0.038, -0.07, 0.2), (0.038, -0.095, 0.025), 0.032, 0.026),
            ("ball", (0.038, -0.112, 0.02), (0.03, 0.04, 0.02)),
        ],
        f,
        voxel=0.008,
        parent=root,
        smooth_it=5,
    )
    K.clay("catch", [("ball", (0, -0.075, 0.22), (0.046, 0.03, 0.075))], cream, voxel=0.008, parent=root, smooth_it=3)
    h = r["cath"] = K.empty("cathead", (0, -0.045, 0.36), root)
    R = 0.105
    K.clay(
        "cathm",
        [
            ("ball", (0, 0, 0), (R * 1.08, R * 0.92, R * 0.9)),
            ("ball", (0.045, -0.055, -0.03), (0.05, 0.05, 0.04)),
            ("ball", (-0.045, -0.055, -0.03), (0.05, 0.05, 0.04)),
            *[("caps", (k * 0.062, 0.0, 0.06), (k * 0.085, 0.0, 0.135), 0.04, 0.008) for k in (-1, 1)],
        ],
        f,
        voxel=0.006,
        parent=h,
        smooth_it=4,
    )
    K.clay(
        "catmz",
        [
            ("ball", (0.022, -0.098, -0.035), (0.028, 0.02, 0.022)),
            ("ball", (-0.022, -0.098, -0.035), (0.028, 0.02, 0.022)),
            ("ball", (0, -0.09, -0.055), (0.02, 0.016, 0.014)),
        ],
        cream,
        voxel=0.004,
        parent=h,
        smooth_it=3,
    )
    K.ball("catn", (0.012, 0.008, 0.009), (0, -0.119, -0.02), pink, h, seg=16)
    em = people.eye_mat("cateye", "#5f8a1c")
    r["cateyes"] = []
    for k in (-1, 1):
        e = K.ball("cate", 0.031, (k * 0.044, -0.078, 0.022), em, h, seg=32)
        r["cateyes"].append(e)
        K.ball("catc", 0.0045, (k * 0.044 - 0.009, -0.109, 0.034), K.glow("catch", "#fffaf0", 5.0), h, seg=10)
        K.sheet(
            "cate2",
            lambda u, v, k=k: (k * (0.075 + (u - 0.5) * 0.04 * (1 - v)), -0.028 + 0.006 * v, 0.085 + 0.045 * v),
            2,
            4,
            pink,
            h,
        )
        for j in range(3):
            K.tube(
                "whisk",
                [
                    (k * 0.03, -0.112, -0.032 + 0.006 * j),
                    (k * 0.09, -0.115, -0.03 + 0.014 * j),
                    (k * 0.14, -0.1, -0.034 + 0.02 * j),
                ],
                0.0012,
                cream,
                h,
                res=1,
            )
    pw = r["catpaw"] = K.empty("catpaw", (-0.038, -0.07, 0.2), root)
    K.clay(
        "catpawm",
        [("caps", (0, 0, 0), (0, -0.025, -0.175), 0.032, 0.026), ("ball", (0, -0.042, -0.18), (0.03, 0.04, 0.02))],
        f,
        voxel=0.007,
        parent=pw,
        smooth_it=3,
    )
    t = r["cattail"] = K.empty("cattail", (0, 0.13, 0.04), root)
    K.tube(
        "catt",
        [(0, 0, 0), (0.06, 0.08, 0.0), (0.16, 0.08, 0.03), (0.2, 0.05, 0.13), (0.17, 0.05, 0.24), (0.2, 0.05, 0.3)],
        0.026,
        f,
        t,
        radii=[1.1, 1, 1, 0.95, 0.9, 0.5],
    )


def torch(m, r):
    o = r["torch"] = K.empty("torch")
    o.rotation_mode = "QUATERNION"
    K.lathe(
        "torchb",
        [(0, -0.09), (0.017, -0.09), (0.017, 0.04), (0.03, 0.075), (0.03, 0.095), (0.026, 0.095), (0.0, 0.085)],
        (0, 0, 0),
        m["black"],
        o,
        seg=20,
    )
    K.ball("torchl", (0.025, 0.025, 0.004), (0, 0, 0.092), K.glow("torchl", "#fff2cf", 25), o, seg=16)
    li = bpy.data.lights.new("L_torch", "SPOT")
    li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = (
        0,
        K.lin("#ffeec4"),
        math.radians(38),
        0.5,
        0.02,
    )
    s = r["torchspot"] = K.link(bpy.data.objects.new("L_torch", li), o)
    s.location, s.rotation_euler = (0, 0, 0.11), (math.pi, 0, 0)


def dust(m, r):
    rng = random.Random(8)
    me = bpy.data.meshes.new("dust")
    vs, fs = [], []
    for _ in range(80):
        c = V((rng.uniform(-1.5, 1.7), rng.uniform(-0.3, 2.3), rng.uniform(0.2, 2.3)))
        s = rng.uniform(0.0012, 0.0026)
        i = len(vs)
        vs += [c + V(d) * s for d in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        fs += [
            (i, i + 1, i + 4),
            (i + 1, i + 2, i + 4),
            (i + 2, i + 3, i + 4),
            (i + 3, i, i + 4),
            (i + 1, i, i + 5),
            (i + 2, i + 1, i + 5),
            (i + 3, i + 2, i + 5),
            (i, i + 3, i + 5),
        ]
    me.from_pydata([tuple(v) for v in vs], [], fs)
    K.smooth(me)
    me.materials.append(K.glow("dustm", "#ffd9a0", 1.3))
    r["dust"] = K.link(bpy.data.objects.new("dust", me))


def haze():
    """A thin mist in the rooms, so the light from the lamps, the moon and the torch can be seen."""
    m = bpy.data.materials.new("haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    v, o = nt.nodes.new("ShaderNodeVolumePrincipled"), nt.nodes.new("ShaderNodeOutputMaterial")
    v.inputs["Density"].default_value = 0.02
    v.inputs["Anisotropy"].default_value = 0.45
    nt.links.new(v.outputs[0], o.inputs["Volume"])
    K.box("haze", (X1 - X0, 4.4, UP + H), ((X0 + X1) / 2, 0.7, (UP + H) / 2), m, 0.0)


def build(outdoors=True):
    m, r = M(), {}
    shell(m)
    living(m, r)
    nook(m, r)
    door = r["door"] = K.empty("door", HINGE)
    bookcase(m, door, HINGE, 0.45, 1.55, 11)
    bookcase(m, None, (0, 0, 0), 1.6, 2.94, 12)
    for z in (0.35, 1.0, 1.65):  # the secret side of the door: planks, a brace and an iron ring
        K.box("batten", (0.03, 1.0, 0.1), V((0.0, 1.0, z)) - HINGE, m["rough"], 0.01, door)
    K.box("brace", (0.028, 1.45, 0.09), V((0.004, 1.0, 1.0)) - HINGE, m["rough"], 0.01, door, rot=(0.92, 0, 0))
    K.tube(
        "ring",
        [
            V((0.03, 0.6, 1.08)) - HINGE + V((0, 0.05 * math.sin(i * 0.785), 0.05 * math.cos(i * 0.785)))
            for i in range(8)
        ],
        0.007,
        m["brass"],
        door,
        cyclic=True,
    )
    # THE book: red with gold bands, at the kid's height
    bk = r["book"] = K.empty("bookroot", V((-0.32, 1.0, 1.0)) - HINGE, door)
    K.box("thebook", (0.21, 0.055, 0.27), (0.085, 0, 0.0), K.mat("thebook", "#d42a22", 0.4, coat=0.5), 0.006, bk)
    for q in (-0.09, -0.07, 0.07, 0.09):
        K.box("tb", (0.006, 0.057, 0.007), (-0.021, 0, q), m["brass"], 0.0, bk)
    K.ball("tbs", (0.004, 0.016, 0.016), (-0.021, 0, 0), m["brass"], bk, seg=16)
    bedroom(m, r)
    cat(r)
    torch(m, r)
    dust(m, r)
    if outdoors:
        roof(m)
        outside(m)
    # light rigs; shots.py sets their energy shot by shot
    r["moonL"] = K.area("L_moonliv", (-3.0, 5.2, 3.6), (-1.6, 1.0, 0.2), 0.9, 150, "#9db8ff", spread=60)
    r["moonL"].visible_glossy = False  # its mirror image burned a white patch on the parquet
    r["moonB"] = K.area("L_moonbed", (-0.6, 5.2, UP + 3.4), (-0.6, 1.0, UP), 0.9, 300, "#7fa6ff", spread=60)
    r["fillL"] = K.area("L_fillL", (-1.8, -2.4, 1.9), (-1.8, 1.5, 1.0), 2.2, 40, "#ffe4c8", spread=70)
    r["fillN"] = K.area("L_fillN", (0.95, -2.0, 1.7), (0.95, 1.2, 0.9), 1.4, 13, "#ffe6d0", spread=70)
    r["coolN"] = K.area("L_coolN", (2.6, -2.2, 2.3), (0.8, 1.2, 0.8), 0.9, 17, "#8fb8ff", spread=70)
    r["fillB"] = K.area("L_fillB", (-1.2, -2.4, UP + 1.9), (-1.2, 1.5, UP + 0.9), 2.4, 60, "#ffe4c8", spread=70)
    r["ext"] = K.area("L_ext", (-6, -9, 9), (-0.8, 0, 2.5), 6, 260, "#8fb0ff")
    r["gold"] = K.area("L_gold", (0.55, 1.0, 1.5), (-1.4, 1.0, 0.8), 0.7, 0, "#ffb24d")
    return m, r


_ = (Euler, Matrix)
