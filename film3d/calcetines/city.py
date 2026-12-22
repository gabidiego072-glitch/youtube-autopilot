"""The world of "adónde van los calcetines": a boy's bedroom at night (y < 0) and, behind a tiny door in the skirting
board, the town the lost socks have built inside the wall (y > 0) out of everything that ever went missing.
Everything is at its real size: a sock is 18 cm tall, the door 22 cm."""

from __future__ import annotations

import math
import random
from pathlib import Path

import bpy

from film3d.escondite import house as EH
from film3d.lib import kit as K
from film3d.lib import people
from film3d.lib import socks as X

V = K.V
HERE = Path(__file__).parent
DOOR = V((0.0, 0.0, 0.0))  # the middle of the doorway
DW, DH = 0.19, 0.235
WHEEL = V((0.62, 2.05, 0.62))
WR = 0.42
BENCH = V((-0.52, 0.62, 0.0))
WOOLS = ("#d8332b", "#2d8a80", "#e8a62e", "#3d6fb5", "#7a4fa3", "#e2703a", "#5d9c4a", "#c23a62", "#f0e0c0", "#2b3f73")


def lathe_wool(name, prof, loc, mat, parent=None, seg=48, scale=1.0, vs=1.0):
    ob = K.lathe(name, prof, loc, mat, parent, seg=seg, scale=scale)
    X.wool(ob, len(prof), seg, vs)
    return ob


def palette():
    m = {}
    m["floor"] = K.scan("floor", "wood_floor", 0.9, tint="#ffd9b0", fallback="#a9764a", rough=0.5)
    m["wall"] = K.scan("wall", "painted_plaster_wall", 1.6, tint="#7f9fe0", fallback="#4a62a0", rough=0.8)
    m["white"] = K.mat("whitep", "#f4eee0", 0.45, coat=0.2, bump=(40, 0.05))
    m["oak"] = K.scan("oak", "oak_veneer_01", 0.8, tint="#c98a55", fallback="#7a4a28", rough=0.4, coat=0.2)
    m["rough"] = K.scan("roughwood", "rough_wood", 0.6, tint="#e0b58c", fallback="#6a4a30")
    m["brick"] = K.scan("brick", "brick_4", 0.9, tint="#e8b8a8", fallback="#7a4a3a")
    m["brass"] = K.mat("brass", "#d6a04a", 0.25, metal=1.0)
    m["steel"] = K.mat("steel", "#c9ced6", 0.28, metal=1.0)
    m["dark"] = K.mat("blackp", "#1b1a20", 0.35, coat=0.4)
    m["card"] = K.mat("card", "#b98a5c", 0.85, bump=(30, 0.12))
    m["string"] = K.mat("stringm", "#e8dcc0", 0.8)
    m["cream"] = K.mat("cream", "#efe4cf", 0.6, bump=(30, 0.08))
    m["win"] = K.glow("win", "#ffb95a", 3.2)
    m["win2"] = K.glow("win2", "#ffd890", 2.0)
    return m


# ------------------------------------------------------------------ things that went missing


def button(loc, r, colour, rot=(0, 0, 0), parent=None):
    mm = K.mat("btn" + colour[1:], colour, 0.3, coat=0.6)
    p = [(0, 0.10), (0.55, 0.10), (0.66, 0.24), (0.86, 0.26), (1.0, 0.14), (0.94, 0.0), (0, 0)]
    o = K.lathe("button", p, loc, mm, parent, seg=28, rot=rot, scale=r)
    hole = K.mat("btnhole", "#201512", 0.9)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        K.ball(
            "bh",
            (0.12 * r, 0.12 * r, 0.03 * r),
            (0.24 * r * math.cos(a), 0.24 * r * math.sin(a), 0.105 * r),
            hole,
            o,
            seg=10,
        )
    return o


def pencil(a, b, r, colour, parent=None, tip=True):
    a, b = V(a), V(b)
    d = b - a
    L = d.length
    e = K.empty("pencil", a, parent)
    e.rotation_mode = "QUATERNION"
    e.rotation_quaternion = d.to_track_quat("Z", "Y")
    K.lathe(
        "pb",
        [(0, 0.03), (r, 0.03), (r, L - 0.05 if tip else L), (0, L - 0.05 if tip else L)],
        (0, 0, 0),
        K.mat("pen" + colour[1:], colour, 0.35, coat=0.5),
        e,
        seg=6,
    ).modifiers.clear()
    K.lathe(
        "pr",
        [(0, 0), (r * 0.95, 0), (r, 0.02), (r, 0.03), (0, 0.03)],
        (0, 0, 0),
        K.mat("rubber", "#e8848a", 0.7),
        e,
        seg=16,
    )
    if tip:
        K.lathe(
            "pt",
            [(r, L - 0.05), (r * 0.35, L - 0.015), (0, L - 0.015)],
            (0, 0, 0),
            K.mat("penwood", "#e8c493", 0.7),
            e,
            seg=16,
        )
        K.lathe("pl", [(r * 0.35, L - 0.015), (0, L)], (0, 0, 0), K.mat("lead" + colour[1:], colour, 0.5), e, seg=12)
    return e


def marble(loc, r, colour, parent=None, lit=0.0):
    m = bpy.data.materials.get("marb" + colour[1:] + str(lit))
    if not m:
        m = K.mat("marb" + colour[1:] + str(lit), colour, 0.04, coat=1.0)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Transmission Weight"].default_value = 0.0 if lit else 0.55
        if lit:
            b.inputs["Emission Color"].default_value = (*K.lin(colour), 1)
            b.inputs["Emission Strength"].default_value = lit
    o = K.ball("marble", r, loc, m, parent, seg=28)
    return o


def window(m, loc, w, h, rot=0.0, parent=None, mat=None, bars=True):
    """A lit window with a frame, looking along -y before rot (radians, about z)."""
    e = K.empty("win", loc, parent)
    e.rotation_euler = (0, 0, rot)
    K.box("wg", (w, 0.004, h), (0, 0, 0), mat or m["win"], 0.0, e)
    for x in (-w / 2, w / 2) + ((0,) if bars else ()):
        K.box("wfr", (0.007 if x else 0.004, 0.012, h + 0.007), (x, -0.003, 0), m["white"], 0.002, e)
    for z in (-h / 2, h / 2) + ((0,) if bars else ()):
        K.box("wfr", (w + 0.012, 0.012, 0.007 if z else 0.004), (0, -0.003, z), m["white"], 0.002, e)
    return e


def hat_house(m, loc, s, base, second, pattern="stripes", rot=0.0, seed=1):
    """A woolly hat, a round door, lit windows and a chimney made from a thimble."""
    e = K.empty("hat", loc)
    e.rotation_euler, e.scale = (0, 0, rot), (s, s, s)
    w = X.knit("hat" + base[1:] + pattern, base, pattern, second, second, rows=46, cols=60, freq=5)
    rim = X.knit("rim" + second[1:], second, "plain", second, None, rows=10, cols=60, trims=False)
    prof = [
        (0.150 + 0.0 * i, 0.06)
        if i == 0
        else (0.158 * math.cos(i / 14 * math.pi / 2) ** 0.62, 0.06 + 0.215 * math.sin(i / 14 * math.pi / 2))
        for i in range(15)
    ]
    prof[-1] = (0.0, 0.275)
    lathe_wool("hatb", prof, (0, 0, 0), w, e)
    lathe_wool(
        "hatr", [(0.150, 0.0), (0.176, 0.006), (0.183, 0.035), (0.176, 0.068), (0.150, 0.074)], (0, 0, 0), rim, e
    )
    pom = K.mat("pom" + second[1:], second, 0.95, sheen=0.8, bump=(24, 1.0))
    rng = random.Random(seed)
    K.clay(
        "pom",
        [("ball", (0, 0, 0.30), 0.036)]
        + [
            (
                "ball",
                V((0, 0, 0.30)) + V((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * 0.034,
                0.012,
            )
            for _ in range(46)
        ],
        pom,
        voxel=0.0045,
        smooth_it=1,
        parent=e,
    )
    # the door and two round windows, following the wall
    K.box("hd", (0.075, 0.03, 0.105), (0, -0.172, 0.055), m["oak"], 0.012, e)
    K.ball("hdt", (0.0375, 0.015, 0.03), (0, -0.172, 0.105), m["oak"], e, seg=20)
    K.ball("hk", 0.006, (0.024, -0.190, 0.055), m["brass"], e, seg=12)
    for a in (-52, 52):
        q = math.radians(a)
        p = V((0.150 * math.sin(q), -0.150 * math.cos(q), 0.135))
        K.ball("hw", (0.026, 0.008, 0.026), p, m["win"], e, seg=20, rot=(0, 0, q))
        K.tube(
            "hwr",
            [
                p
                + V((0.028 * math.cos(b) * math.cos(q), 0.028 * math.cos(b) * math.sin(q), 0.028 * math.sin(b)))
                + V((math.sin(q), -math.cos(q), 0)) * 0.006
                for b in [i * math.pi / 5 for i in range(10)]
            ],
            0.0045,
            m["white"],
            e,
            cyclic=True,
            res=3,
        )
    return e


def box_house(m, loc, size, colour, rot=0.0, seed=1, lid="#ffffff"):
    """A shoe box standing on end, windows cut in it, its lid for a roof."""
    w, d, h = size
    e = K.empty("shoebox", loc)
    e.rotation_euler = (0, 0, rot)
    c = K.mat("sbx" + colour[1:], colour, 0.75, bump=(26, 0.10))
    K.box("sb", size, (0, 0, h / 2), c, 0.005, e)
    K.box(
        "sl", (w + 0.03, d + 0.03, 0.045), (0, 0, h + 0.012), K.mat("sbl" + lid[1:], lid, 0.7, bump=(26, 0.1)), 0.006, e
    )
    rng = random.Random(seed)
    nx, nz = max(1, round(w / 0.115)), max(1, round((h - 0.1) / 0.125))
    for i in range(nx):
        for j in range(nz):
            x, z = (i - (nx - 1) / 2) * w / nx, 0.155 + j * (h - 0.11) / nz
            if z > h - 0.05:
                continue
            window(
                m, (x, -d / 2 - 0.003, z), 0.052, 0.066, parent=e, mat=m["win"] if rng.random() < 0.72 else m["win2"]
            )
            if rng.random() < 0.5:
                K.box("shut", (0.066, 0.02, 0.008), (x, -d / 2 - 0.012, z - 0.043), m["oak"], 0.002, e)
    K.box("sdoor", (0.062, 0.012, 0.095), (rng.choice((-1, 1)) * w * 0.22, -d / 2 - 0.004, 0.05), m["oak"], 0.004, e)
    return e


def mug_house(m, loc, s, colour, rot=0.0):
    e = K.empty("mug", loc)
    e.rotation_euler, e.scale = (0, 0, rot), (s, s, s)
    g = K.mat("mug" + colour[1:], colour, 0.15, coat=0.8)
    K.lathe(
        "mugb",
        [(0, 0), (0.095, 0), (0.105, 0.01), (0.108, 0.21), (0.103, 0.215), (0.098, 0.21), (0.096, 0.02), (0, 0.02)],
        (0, 0, 0),
        g,
        e,
    )
    K.tube(
        "mugh", [(0.10, 0, 0.17), (0.165, 0, 0.18), (0.185, 0, 0.115), (0.155, 0, 0.05), (0.10, 0, 0.045)], 0.014, g, e
    )
    r = K.mat("teabagr", "#d9573f", 0.8, bump=(30, 0.2))
    K.lathe("mroof", [(0.145, 0.20), (0.14, 0.215), (0.08, 0.27), (0.0, 0.335)], (0, 0, 0), r, e)
    K.ball("mknob", 0.016, (0, 0, 0.335), m["brass"], e, seg=16)
    for a, z in ((0, 0.14), (-0.75, 0.10), (0.75, 0.14)):
        window(m, (0.110 * math.sin(a), -0.110 * math.cos(a), z), 0.042, 0.052, a, e)
    K.box("mdoor", (0.05, 0.014, 0.075), (0, -0.108, 0.04), m["oak"], 0.005, e)
    return e


def lamp(m, loc, h, colour, r):
    """A street lamp: a pencil with a glowing marble in a bottle cap."""
    x, y, z = loc
    pencil((x, y, z - 0.02), (x, y, z + h), 0.0075, colour, tip=False)
    K.lathe("cap", [(0, 0), (0.017, 0), (0.021, 0.010), (0.018, 0.012), (0, 0.006)], (x, y, z + h), m["steel"], seg=20)
    marble((x, y, z + h + 0.024), 0.019, "#ffca7a", lit=9)
    r["lamps"].append(K.point("L_lamp", (x, y, z + h + 0.024), 0.9, "#ffb866", 0.02))


def balloon(m, s, cols, pattern):
    """A hot-air balloon knitted from a sock, with a thimble for a basket."""
    e = K.empty("balloon")
    e.scale = (s, s, s)
    w = X.knit("bal" + cols[0][1:] + pattern, cols[0], pattern, cols[1], cols[2], rows=58, cols=64, freq=6)
    prof = []
    for i in range(22):
        a = i / 21 * math.pi
        rr = 0.17 * math.sin(a) ** 0.85 if 0 < i < 21 else 0.0
        z = 0.30 - 0.185 * math.cos(a)
        if a < 1.1:
            rr = max(rr * 0.92, 0.040)
        prof.append((rr, z))
    prof[-1] = (0, 0.485)
    ob = lathe_wool("balb", prof, (0, 0, 0), w, e)
    for i, x in enumerate(ob.data.attributes["trim"].data):
        x.value = 1.0 if (i % 22) < 5 else 0.0
    K.lathe(
        "thim",
        [
            (0, -0.075),
            (0.028, -0.075),
            (0.038, -0.02),
            (0.041, -0.016),
            (0.041, -0.010),
            (0.036, -0.012),
            (0.027, -0.068),
            (0, -0.068),
        ],
        (0, 0, 0),
        m["brass"],
        e,
        seg=28,
    )
    for i in range(6):
        a = i * math.pi / 3
        K.tube(
            "rope",
            [(0.037 * math.cos(a), 0.037 * math.sin(a), -0.012), (0.045 * math.cos(a), 0.045 * math.sin(a), 0.13)],
            0.0016,
            m["string"],
            e,
            res=2,
            kind="POLY",
        )
    K.ball("fire", (0.012, 0.012, 0.022), (0, 0, 0.085), K.glow("fire", "#ff9a3a", 14), e, seg=14)
    return e


def ferris(m, r):
    """The big wheel: two sewing hoops, knitting-needle spokes, bottle caps for cabins and a bulb on every joint."""
    hub = r["wheel"] = K.empty("wheel", WHEEL)
    hoop = K.mat("hoop", "#d9a765", 0.4, coat=0.4, bump=(50, 0.1))
    for y in (-0.045, 0.045):
        K.tube(
            "hoop",
            [(WR * math.cos(a), y, WR * math.sin(a)) for a in [i * math.pi / 16 for i in range(32)]],
            0.0085,
            hoop,
            hub,
            cyclic=True,
            res=4,
        )
        K.tube(
            "hoop2",
            [(WR * 0.55 * math.cos(a), y, WR * 0.55 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]],
            0.005,
            hoop,
            hub,
            cyclic=True,
            res=3,
        )
    r["cabins"] = []
    cols = ("#ff6b5a", "#ffd35a", "#5ac8ff", "#8be07a", "#ff9ad0")
    for i in range(10):
        a = i * math.pi / 5
        d = V((math.cos(a), 0, math.sin(a)))
        for y in (-0.045, 0.045):
            K.tube("spoke", [V((0, y, 0)), d * WR + V((0, y, 0))], 0.0036, m["steel"], hub, res=3, kind="POLY")
        K.tube(
            "axle", [d * WR + V((0, -0.05, 0)), d * WR + V((0, 0.05, 0))], 0.004, m["brass"], hub, res=3, kind="POLY"
        )
        c = K.empty("cabin", d * WR, hub)
        col = WOOLS[i % len(WOOLS)]
        cm = K.mat("cab" + col[1:], col, 0.3, coat=0.6)
        K.lathe(
            "cup",
            [(0, -0.125), (0.045, -0.125), (0.055, -0.115), (0.058, -0.07), (0.054, -0.07), (0.05, -0.11), (0, -0.112)],
            (0, 0, 0),
            cm,
            c,
            seg=26,
        )
        for k in (-1, 1):
            K.tube("hang", [(k * 0.052, 0, -0.075), (k * 0.045, 0, -0.03), (0, 0, 0)], 0.003, m["brass"], c, res=3)
        K.lathe("roofc", [(0.064, -0.022), (0.03, 0.006), (0, 0.014)], (0, 0, 0), cm, c, seg=24)
        r["cabins"].append(c)
        for q in (0, 0.5):
            b = a + q * math.pi / 5
            K.ball(
                "wb",
                0.0085,
                (WR * math.cos(b), -0.058, WR * math.sin(b)),
                K.glow("wb" + cols[(i + int(q * 2)) % 5][1:], cols[(i + int(q * 2)) % 5], 11),
                hub,
                seg=10,
            )
    button(V((0, -0.06, 0)), 0.055, "#e04a3a", (math.pi / 2, 0, 0), hub)
    for k in (-1, 1):  # the legs are two rulers
        for y in (-0.085, 0.085):
            a, b = WHEEL + V((k * 0.27, y, -WHEEL.z)), WHEEL + V((0, y, 0.02))
            c = (a + b) / 2
            K.box(
                "ruler",
                (0.032, 0.006, (b - a).length),
                c,
                K.mat("rulerm", "#f0c452", 0.4, coat=0.3),
                0.002,
                rot=(0, math.atan2(b.x - a.x, b.z - a.z), 0),
            )
    r["wheelL"] = K.point("L_wheel", WHEEL + V((0, -0.35, 0.05)), 5, "#ffc27a", 0.12)


def remote_tower(m, loc, rot, r):
    """The TV remote nobody could find is the tallest building in town."""
    e = K.empty("remote", loc)
    e.rotation_euler = (0, 0, rot)
    K.box("rc", (0.15, 0.062, 0.62), (0, 0, 0.31), K.mat("rcb", "#23232b", 0.35, coat=0.4), 0.022, e, seg=5)
    cols = ("#ff5a4a", "#7ad8ff", "#ffe08a", "#9ae88a")
    K.ball("rp", (0.016, 0.006, 0.016), (-0.042, -0.031, 0.57), K.glow("rcred", "#ff4a3a", 9), e, seg=16)
    for j in range(6):
        for i in range(3):
            K.box(
                "rb",
                (0.030, 0.010, 0.020),
                ((i - 1) * 0.042, -0.032, 0.20 + j * 0.038),
                K.glow("rk" + str((i * 7 + j * 5) % 4), cols[(i * 7 + j * 5) % 4], 2.6),
                0.004,
                e,
            )
    K.lathe(
        "rd",
        [(0, 0), (0.040, 0), (0.044, 0.006), (0.040, 0.011), (0.022, 0.011), (0.020, 0.007), (0, 0.007)],
        (0, -0.029, 0.485),
        K.mat("rdm", "#5a5a68", 0.3, coat=0.5),
        e,
        rot=(math.pi / 2, 0, 0),
        seg=28,
    )
    K.box("rdoor", (0.05, 0.02, 0.08), (0, -0.030, 0.045), m["win"], 0.006, e)
    window(m, (-0.045, -0.034, 0.13), 0.028, 0.034, parent=e)
    window(m, (0.045, -0.034, 0.13), 0.028, 0.034, parent=e)


def clock_tower(m, loc, r):
    """Four pencils and grandad's lost pocket watch."""
    x, y, z = loc
    for i, (dx, dy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        pencil(
            (x + dx * 0.05, y + dy * 0.05, z),
            (x + dx * 0.05, y + dy * 0.05, z + 0.62),
            0.012,
            ("#e8b32e", "#d8332b", "#3d8a5a", "#3d6fb5")[i],
        )
    K.box("ctf", (0.15, 0.15, 0.03), (x, y, z + 0.36), m["oak"], 0.005)
    K.box("ctf", (0.17, 0.17, 0.025), (x, y, z + 0.09), m["oak"], 0.005)
    w = K.empty("watch", (x, y - 0.075, z + 0.475))
    K.lathe(
        "wc",
        [(0, 0), (0.085, 0), (0.095, 0.012), (0.090, 0.026), (0.080, 0.024), (0.078, 0.018), (0, 0.018)],
        (0, 0, 0),
        m["brass"],
        w,
        rot=(math.pi / 2, 0, 0),
    )
    K.lathe(
        "wf",
        [(0, 0.019), (0.078, 0.019)],
        (0, 0, 0),
        K.mat("wface", "#fff3d6", 0.6, emit=0.9),
        w,
        rot=(math.pi / 2, 0, 0),
    ).modifiers.clear()
    for i in range(12):
        a = i * math.pi / 6
        K.box(
            "tk",
            (0.005, 0.003, 0.014 if i % 3 == 0 else 0.007),
            (0.064 * math.sin(a), -0.021, 0.064 * math.cos(a)),
            m["dark"],
            0.0,
            w,
            rot=(0, a, 0),
        )
    for L, a, wd in ((0.036, 5.5, 0.007), (0.056, 0.3, 0.005)):
        K.box(
            "hand", (wd, 0.003, L), (L / 2 * math.sin(a), -0.024, L / 2 * math.cos(a)), m["dark"], 0.0, w, rot=(0, a, 0)
        )
    K.tube(
        "wring",
        [(0.018 * math.cos(b), 0, 0.110 + 0.018 * math.sin(b)) for b in [i * math.pi / 5 for i in range(10)]],
        0.004,
        m["brass"],
        w,
        cyclic=True,
    )


def key(m, loc, s, rot):
    e = K.empty("key", loc)
    e.rotation_euler, e.scale = rot, (s, s, s)
    K.tube(
        "kb",
        [(0.035 * math.cos(b), 0, 0.035 * math.sin(b)) for b in [i * math.pi / 6 for i in range(12)]],
        0.009,
        m["brass"],
        e,
        cyclic=True,
    )
    K.tube("ks", [(0, 0, -0.035), (0, 0, -0.19)], 0.0075, m["brass"], e, kind="POLY")
    for z in (-0.185, -0.16):
        K.box("kt", (0.04, 0.012, 0.014), (0.022, 0, z), m["brass"], 0.003, e)
    return e


def toy_brick(loc, colour, rot, n=2):
    e = K.empty("brickt", loc)
    e.rotation_euler = (0, 0, rot)
    mm = K.mat("tb" + colour[1:], colour, 0.25, coat=0.6)
    K.box("tb", (0.045 * n, 0.06, 0.05), (0, 0, 0.025), mm, 0.004, e)


def die(m, loc, s, rot):
    e = K.empty("die", loc)
    e.rotation_euler = rot
    K.box("dieb", (s, s, s), (0, 0, 0), m["white"], s * 0.16, e, seg=5)
    for p in (
        (0, -1, 0),
        (0.25, -1, 0.25),
        (-0.25, -1, -0.25),
        (-0.25, 0.25, 1),
        (0.25, -0.25, 1),
        (1, 0.25, 0.25),
        (1, -0.25, -0.25),
        (1, 0.25, -0.25),
        (1, -0.25, 0.25),
    ):
        q = V(p) * s / 2
        K.ball("pip", 1, q, m["dark"], e, seg=12).scale = [s * (0.03 if abs(c) == 1 else 0.10) for c in p]


def tree(m, loc, r):
    """Their Christmas tree: a tower of green wool, buttons for baubles, a paper-clip star of brass."""
    x, y, z = loc
    g = X.knit("treew", "#2f7a45", "stripes", "#276a3c", None, rows=30, cols=70, freq=3, trims=False)
    for i in range(4):
        R, h = 0.185 - 0.042 * i, 0.07 + 0.115 * i
        lathe_wool(
            "tr",
            [
                (0.02, h + 0.005),
                (R * 0.9, h - 0.008),
                (R, h),
                (R * 0.88, h + 0.03),
                (R * 0.42, h + 0.12),
                (0.012, h + 0.165),
            ],
            (x, y, z),
            g,
            vs=0.6,
        )
    K.lathe("trk", [(0, 0), (0.035, 0), (0.035, 0.09), (0, 0.09)], (x, y, z), m["rough"], seg=16)
    cols = ("#ff5a4a", "#ffd35a", "#5ac8ff", "#ffa04a")
    for i in range(46):
        u = i / 46
        a, R, h = u * 6 * 2 * math.pi, 0.18 * (1 - u) + 0.02, 0.08 + 0.45 * u
        K.ball(
            "tb",
            0.0075,
            (x + R * math.cos(a), y + R * math.sin(a), z + h),
            K.glow("wb" + cols[i % 4][1:], cols[i % 4], 11),
            seg=8,
        )
    pts = []
    for i in range(10):
        a, R = math.pi / 2 + i * math.pi / 5, 0.045 if i % 2 == 0 else 0.018
        pts.append((R * math.cos(a), R * math.sin(a)))
    me = bpy.data.meshes.new("star")
    me.from_pydata(
        [(p[0], -0.006, p[1]) for p in pts] + [(p[0], 0.006, p[1]) for p in pts],
        [],
        [tuple(range(10)), tuple(range(19, 9, -1))] + [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)],
    )
    me.materials.append(K.glow("starm", "#ffd35a", 7))
    K.link(bpy.data.objects.new("star", me)).location = (x, y, z + 0.60)
    r["treeL"] = K.point("L_tree", (x, y - 0.24, z + 0.28), 2.2, "#ffcf8a", 0.08)


def string_lights(a, b, sag, n, colour="#ffc06a", strength=9):
    a, b = V(a), V(b)
    pts = [a.lerp(b, i / n) - V((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    K.tube("sl", pts, 0.0016, K.mat("slm", "#2a221c", 0.7), res=2)
    for p in pts[1:-1]:
        K.ball(
            "slb", (0.0075, 0.0075, 0.010), p - V((0, 0, 0.010)), K.glow("slb" + colour[1:], colour, strength), seg=8
        )


# ------------------------------------------------------------------ the town


def town(m, r):
    rng = random.Random(5)
    r["lamps"] = []
    K.box("tfloor", (4.6, 4.0, 0.03), (0, 2.06, -0.016), m["rough"], 0.0)
    K.box("tback", (4.6, 0.1, 2.6), (0, 3.9, 1.2), m["brick"], 0.0)
    for k in (-1, 1):
        K.box("tside", (0.1, 4.0, 2.6), (k * 2.2, 2.06, 1.2), m["brick"], 0.0)
    K.box("ttop", (4.6, 4.0, 0.1), (0, 2.06, 2.45), m["rough"], 0.0)
    for x in (-1.5, -0.5, 0.5, 1.5):
        K.box("beam", (0.09, 3.9, 0.13), (x, 2.05, 2.36), m["rough"], 0.01)
    # houses round the square
    hat_house(m, (-0.40, 0.86 + 0.42, 0), 1.0, "#c9402f", "#f6ead2", "stripes", 0.55, 1)
    hat_house(m, (0.60, 1.10, 0), 1.08, "#2d7f8f", "#ffd35a", "zig", -0.62, 2)
    hat_house(m, (-0.78, 1.95, 0), 1.35, "#6a4a9a", "#8fd0e8", "dots", 0.4, 3)
    hat_house(m, (1.28, 1.62, 0), 1.25, "#d98a2a", "#f6ead2", "argyle", -0.6, 4)
    mug_house(m, (0.42, 0.62, 0), 0.92, "#e8e2d2", -0.75)
    mug_house(m, (-1.05, 1.28, 0), 1.25, "#5aa08a", 0.8)
    for x, y, s, c, ro, l in ((-1.30, 2.55, (0.34, 0.24, 0.62), "#c8643c", 0.25, "#f2e6cc"), (-0.62, 2.85, (0.30, 0.22, 0.86), "#3f7f9f", 0.1, "#ffd27a"), (-0.18, 3.05, (0.36, 0.24, 0.60), "#d8a23a", 0.0, "#b8402f"),
                              (1.32, 2.75, (0.34, 0.24, 0.78), "#7a9f4a", -0.25, "#f2e6cc"), (0.30, 3.20, (0.34, 0.22, 0.98), "#b84a5a", 0.0, "#f2e6cc"), (-1.72, 1.95, (0.32, 0.26, 0.92), "#4a5a9a", 0.7, "#ffd27a"), (1.78, 2.05, (0.32, 0.26, 0.66), "#c8643c", -0.7, "#3f7f9f"),
                              (0.88, 3.25, (0.32, 0.22, 0.70), "#4f8f7f", 0.0, "#ffd27a"), (-1.05, 3.35, (0.30, 0.22, 1.12), "#a8583a", 0.1, "#f2e6cc"), (1.62, 3.30, (0.32, 0.22, 1.02), "#5a6fb0", -0.2, "#ffd27a")):  # fmt: skip
        box_house(m, (x, y, 0), s, c, ro, int(abs(x * 100)), l)
    # hats on the roofs further up, so the town climbs the wall
    hat_house(m, (-0.62, 2.85, 0.90), 0.85, "#e2703a", "#f6ead2", "stripes", 0.0, 6)
    hat_house(m, (0.30, 3.20, 1.02), 0.85, "#3d8a5a", "#ffd35a", "dots", 0.0, 7)
    remote_tower(m, (-0.98, 0.86, 0), 0.62, r)
    clock_tower(m, (0.10, 2.52, 0), r)
    tree(m, (0.0, 1.42, 0), r)
    ferris(m, r)
    for x, y, c in (
        (-0.17, 0.42, "#e8b32e"),
        (0.17, 0.78, "#d8332b"),
        (-0.30, 0.98, "#3d8a5a"),
        (0.44, 1.62, "#3d6fb5"),
        (-0.46, 1.68, "#e8b32e"),
        (0.98, 1.30, "#d8332b"),
    ):
        lamp(m, (x, y, 0), 0.30, c, r)
    # the lost and found
    r["key"] = key(m, (-0.80, 0.66, 0.225), 1.0, (0.1, 0.0, 0.5))
    r["marble"] = K.empty("bigmarble")
    glass = marble((0, 0, 0), 0.062, "#8fd6ff", r["marble"])
    glass.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.92
    for i, c in enumerate(("#ff6a2a", "#ffd21f", "#e0305a")):  # the coloured twist inside
        K.sheet(
            "twist",
            lambda u, v, i=i: (
                0.040 * (u - 0.5) * 2 * math.cos(v * 3.4 + i * 1.05) * math.sin(v * math.pi),
                0.040 * (u - 0.5) * 2 * math.sin(v * 3.4 + i * 1.05) * math.sin(v * math.pi),
                0.050 * (2 * v - 1),
            ),
            4,
            18,
            K.mat("tw" + c[1:], c, 0.4),
            r["marble"],
            thick=0.003,
        )
    for i, (x, y, rr, c) in enumerate(
        (
            (-0.40, 0.50, 0.030, "#3aa0e8"),
            (-0.33, 0.45, 0.024, "#e8503a"),
            (-0.36, 0.55, 0.020, "#6ad07a"),
            (0.30, 0.40, 0.028, "#ffb03a"),
            (0.36, 0.45, 0.020, "#a86ae0"),
            (-0.66, 0.45, 0.034, "#e8d03a"),
        )
    ):
        marble((x, y, rr), rr, c)
    for x, y, c, ro, n in (
        (0.60, 0.42, "#d8332b", 0.3, 3),
        (0.64, 0.42, "#3d6fb5", 0.3, 2),
        (-1.22, 0.62, "#e8b32e", -0.2, 3),
        (-1.24, 0.62, "#5d9c4a", -0.2, 2),
    ):
        toy_brick((x, y, 0.05 if n == 2 else 0), c, ro, n)
    die(m, (0.26, 0.98, 0.035), 0.07, (0, 0, 0.5))
    die(m, (0.30, 0.95, 0.105), 0.07, (0, 0, 0.9))
    for i in range(7):  # a stack of coins
        K.lathe(
            "coin",
            [(0, 0), (0.031, 0), (0.032, 0.003), (0.031, 0.006), (0.027, 0.0062), (0.026, 0.005), (0, 0.005)],
            (-0.62 + 0.003 * math.sin(i * 2), 0.98, 0.0065 * i),
            m["brass"],
            seg=28,
        )
    for a, b, s, n in (
        ((-1.3, 1.0, 1.05), (0.95, 0.95, 1.1), 0.22, 26),
        ((-1.7, 1.75, 1.45), (1.5, 1.7, 1.35), 0.25, 34),
        ((-1.2, 0.55, 0.85), (0.8, 1.3, 0.95), 0.16, 24),
        ((-1.9, 2.5, 1.75), (1.9, 2.5, 1.7), 0.25, 38),
    ):
        string_lights(a, b, s, n)
    # the street: buttons for cobbles from the door to the square
    cols = ("#c9b48c", "#a98f6b", "#d8c7a4", "#8f7b62", "#b85a48", "#4f7f86", "#d9a03c", "#e8dcc0")
    pts = []
    for _ in range(5200):
        x, y = rng.uniform(-0.95, 0.95), rng.uniform(0.12, 2.4)
        q = V((x, (y - 1.25), 0))
        if not (abs(x - 0.03 * math.sin(y * 6)) < 0.115 or q.length < 0.62):
            continue
        s = rng.choice((0.018, 0.022, 0.027, 0.033))
        if all((V((x, y, 0)) - p).length > s + t + 0.001 for p, t in pts):
            pts.append((V((x, y, 0)), s))
    for p, s in pts:
        c = rng.choice(cols[:4]) if rng.random() < 0.72 else rng.choice(cols[4:])
        mm = K.mat("btn" + c[1:], c, 0.3, coat=0.6)
        K.lathe(
            "cob",
            [(0, 0.10), (0.55, 0.10), (0.66, 0.24), (0.86, 0.26), (1.0, 0.14), (0.94, 0.0)],
            p,
            mm,
            seg=18,
            scale=s,
        ).modifiers.clear()
        for a in (0.785, 2.356, 3.927, 5.498):
            K.ball(
                "cobh",
                1,
                p + V((0.24 * s * math.cos(a), 0.24 * s * math.sin(a), 0.105 * s)),
                K.mat("btnhole", "#201512", 0.9),
                seg=8,
            ).scale = (0.11 * s, 0.11 * s, 0.02 * s)
    # pinpricks of light in the roof for stars
    st = K.glow("pin", "#cfe0ff", 6)
    for _ in range(150):
        K.ball(
            "pin",
            rng.uniform(0.002, 0.006),
            (rng.uniform(-2.1, 2.1), rng.uniform(2.2, 3.84), rng.uniform(1.5, 2.28)),
            st,
            seg=6,
        )
    bench(m, r)
    r["balloons"] = [
        balloon(m, 1.0, ("#d8332b", "#fff1dc", "#ffd35a"), "stripes"),
        balloon(m, 0.9, ("#3d6fb5", "#ffd35a", "#fff1dc"), "dots"),
        balloon(m, 0.8, ("#e8a62e", "#2d8a80", "#c23a2a"), "zig"),
    ]
    train(m, r)
    props(m, r)


def bench(m, r):
    """A reel of thread for a seat, and the framed photograph."""
    b = BENCH
    K.box("bs", (0.26, 0.085, 0.014), b + V((0, 0, 0.066)), m["oak"], 0.004)
    K.box("bb", (0.26, 0.012, 0.075), b + V((0, 0.046, 0.125)), m["oak"], 0.004)
    for k in (-1, 1):
        for z, rr in ((0.0, 0.034), (0.050, 0.034)):
            K.lathe("reel", [(0, 0), (rr, 0), (rr, 0.009), (0, 0.009)], b + V((k * 0.095, 0, z)), m["oak"], seg=24)
        t = K.mat("thr%d" % k, "#c23a2a" if k > 0 else "#3d6fb5", 0.7, bump=(1, 0.0))
        K.lathe("thr", [(0.026, 0.009), (0.029, 0.03), (0.026, 0.05)], b + V((k * 0.095, 0, 0)), t, seg=24)
        K.box("bp", (0.010, 0.010, 0.14), b + V((k * 0.10, 0.046, 0.10)), m["oak"], 0.003)


def photo_mat():
    """The photograph of the two of them (render.py --photo makes it)."""
    f = HERE / "photo.jpg"
    m = K.mat("photom", "#e8d8b8", 0.35, coat=0.5)
    if f.exists():
        nt = m.node_tree
        im, uv = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexCoord")
        im.image = bpy.data.images.load(str(f))
        nt.links.new(uv.outputs["UV"], im.inputs[0])
        b = nt.nodes["Principled BSDF"]
        nt.links.new(im.outputs[0], b.inputs["Base Color"])
        nt.links.new(im.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 0.12
    return m


def props(m, r):
    """The photo in its lolly-stick frame, and button confetti."""
    e = r["photo"] = K.empty("photo")
    w, h = 0.074, 0.062
    me = bpy.data.meshes.new("pic")
    me.from_pydata(
        [(-w / 2, -0.0032, -h / 2), (w / 2, -0.0032, -h / 2), (w / 2, -0.0032, h / 2), (-w / 2, -0.0032, h / 2)],
        [],
        [(0, 1, 2, 3)],
    )
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    me.materials.append(photo_mat())
    K.link(bpy.data.objects.new("pic", me), e)
    K.box("pbk", (w, 0.004, h), (0, 0, 0), m["card"], 0.001, e)
    for x in (-w / 2, w / 2):
        K.box("pfr", (0.0065, 0.008, h + 0.012), (x, 0, 0), m["oak"], 0.002, e)
    for z in (-h / 2, h / 2):
        K.box("pfr", (w + 0.012, 0.009, 0.0065), (0, 0, z), m["oak"], 0.002, e)
    rng = random.Random(6)
    r["confetti"] = []
    cols = ("#ff5a4a", "#ffd35a", "#5ac8ff", "#8be07a", "#f4eee0", "#c85ad8")
    for i in range(110):
        o = button((0, 0, -30), rng.uniform(0.007, 0.012), cols[i % 6])
        r["confetti"].append((o, (rng.uniform(-0.42, 0.42), rng.uniform(-0.10, 0.42), rng.uniform(0.42, 0.78))))


def train(m, r):
    """A matchbox train on button wheels."""
    r["train"] = []
    for i, c in enumerate(("#c23a2a", "#3d6fb5", "#e8a62e")):
        e = K.empty("car")
        mm = K.mat("car" + c[1:], c, 0.55, bump=(30, 0.1), coat=0.2)
        for y in (-0.036, 0.036):
            K.box("cw", (0.13, 0.005, 0.05), (0, y, 0.055), mm, 0.002, e)
        for x in (-0.0625, 0.0625):
            K.box("cw", (0.005, 0.077, 0.05), (x, 0, 0.055), mm, 0.002, e)
        K.box("cf", (0.13, 0.077, 0.006), (0, 0, 0.033), m["card"], 0.0, e)
        if i == 0:
            K.lathe(
                "chim",
                [(0, 0), (0.017, 0), (0.020, 0.05), (0.026, 0.065), (0, 0.06)],
                (0.04, 0, 0.08),
                m["steel"],
                e,
                seg=18,
            )
            K.box("eng", (0.06, 0.066, 0.05), (0.03, 0, 0.075), mm, 0.006, e)
            K.ball("hl", 0.011, (0.066, 0, 0.075), K.glow("hl", "#fff0c0", 14), e, seg=12)
        ws = []
        for x in (-0.04, 0.04):
            for y in (-0.046, 0.046):
                ws.append(button(V((x, y, 0.022)), 0.022, "#f0e0c0", (math.pi / 2, 0, 0), e))
        r["train"].append((e, ws))


# ------------------------------------------------------------------ the bedroom


def room(m, r):
    K.box("rfloor", (5.0, 3.6, 0.03), (0, -1.76, -0.016), m["floor"], 0.0)
    T = 0.045  # the wall between both worlds
    for size, c in (
        ((2.4 - DW / 2, T, 2.5), (-(2.4 + DW / 2) / 2, 0.0, 1.25)),
        ((2.4 - DW / 2, T, 2.5), ((2.4 + DW / 2) / 2, 0.0, 1.25)),
        ((DW, T, 2.5 - DH), (0, 0.0, (2.5 + DH) / 2)),
    ):
        K.box("rwall", size, c, m["wall"], 0.0)
        K.box("rwallb", (size[0], 0.01, size[2]), (c[0], T / 2 + 0.004, c[2]), m["brick"], 0.0)
    for k in (-1, 1):
        K.box("rside", (0.05, 3.6, 2.5), (k * 2.42, -1.76, 1.25), m["wall"], 0.0)
        w = 2.4 - DW / 2
        K.box("skirt", (w, 0.022, 0.13), (k * (DW / 2 + w / 2), -T / 2 - 0.010, 0.065), m["white"], 0.006)
        K.box("skirt2", (w, 0.030, 0.018), (k * (DW / 2 + w / 2), -T / 2 - 0.012, 0.135), m["white"], 0.006)
    # the door: two lolly sticks for a frame, a match for a lintel, planks and a brass drawing pin
    for k in (-1, 1):
        K.box("jamb", (0.022, 0.075, DH + 0.012), (k * (DW / 2 + 0.006), 0, (DH + 0.012) / 2), m["oak"], 0.005)
    K.box("lint", (DW + 0.07, 0.085, 0.024), (0, 0, DH + 0.012), m["oak"], 0.006)
    d = r["door"] = K.empty("door", (-DW / 2 + 0.006, -0.028, 0.0))
    for i in range(5):
        K.box(
            "plank",
            (0.0345, 0.012, DH - 0.008 - 0.004 * (i % 2)),
            (0.0178 + i * 0.0355, 0, DH / 2),
            K.mat("dplank%d" % (i % 2), ("#a8432f", "#b84c34")[i % 2], 0.6, bump=(14, 0.25)),
            0.003,
            d,
        )
    for z in (0.045, 0.185):
        K.box("dbar", (0.165, 0.008, 0.018), (0.089, -0.009, z), m["oak"], 0.003, d)
    K.ball("knob", 0.0095, (0.155, -0.016, 0.115), m["brass"], d, seg=18)
    K.ball("peep", (0.011, 0.004, 0.011), (0.089, -0.008, 0.155), m["win"], d, seg=16)
    K.tube(
        "peepr",
        [
            (0.089 + 0.0135 * math.cos(b), -0.009, 0.155 + 0.0135 * math.sin(b))
            for b in [i * math.pi / 5 for i in range(10)]
        ],
        0.0028,
        m["brass"],
        d,
        cyclic=True,
        res=3,
    )
    # bed (left), window, basket, rug, shelf: a lived-in room
    wood = m["oak"]
    bx, by = -1.55, -0.72
    K.box("bedf", (1.5, 1.0, 0.12), (bx, by, 0.30), wood, 0.03)
    for sx in (-0.68, 0.68):
        for sy in (-0.44, 0.44):
            K.lathe(
                "bedl",
                [(0, 0), (0.035, 0), (0.045, 0.06), (0.03, 0.1), (0.045, 0.3), (0, 0.3)],
                (bx + sx, by + sy, 0),
                wood,
                seg=16,
            )
    K.box("matt", (1.44, 0.95, 0.17), (bx, by, 0.44), m["white"], 0.06, seg=5)
    du = K.mat("duvet", "#d9883a", 0.88, sheen=0.7, bump=(14, 0.35))

    def dv(u, v):
        t = v * 1.5 - 0.22
        yy, zz = by - 0.52 + 1.02 * K.clamp(t), 0.56
        if t < 0:
            yy, zz = by - 0.53 - 0.03 * math.sin(u * 17), zz + t * 0.95 + 0.02
        puff = 0.035 * abs(math.sin(u * 4 * math.pi)) ** 0.5 * abs(math.sin(K.clamp(t) * 3 * math.pi)) ** 0.5
        return bx - 0.35 + 1.12 * u, yy, zz + puff + 0.012 * math.sin(u * 9 + v * 5)

    K.sheet("duvet", dv, 48, 40, du, thick=0.03)
    # window with the moon
    cx, cz = -0.95, 1.45
    K.box("sky", (0.72, 0.01, 0.82), (cx, -0.026, cz), K.glow("skyw", "#1c3a86", 0.9), 0.0)
    rng = random.Random(3)
    for _ in range(18):
        K.ball(
            "st",
            rng.uniform(0.002, 0.004),
            (cx + rng.uniform(-0.33, 0.33), -0.033, cz + rng.uniform(-0.38, 0.38)),
            K.glow("pin", "#cfe0ff", 6),
            seg=6,
        )
    K.ball("mo", (0.075, 0.003, 0.075), (cx + 0.18, -0.033, cz + 0.2), K.glow("moonw", "#fff3d0", 4), seg=28)
    for x in (-0.37, 0, 0.37):
        K.box("wf", (0.045 if x else 0.025, 0.05, 0.88), (cx + x, -0.045, cz), m["white"], 0.008)
    for z in (-0.42, 0.0, 0.42):
        K.box("wf", (0.80, 0.05, 0.045 if z else 0.025), (cx, -0.045, cz + z), m["white"], 0.008)
    K.box("sill", (0.92, 0.12, 0.03), (cx, -0.075, cz - 0.45), m["white"], 0.008)
    cb = K.mat("curtc", "#c23a4a", 0.8, sheen=0.7)
    EH.curtain(m, "cl", cx - 0.62, cx - 0.36, 3, 0.75, 1.98, -0.10, cb)
    EH.curtain(m, "cr", cx + 0.36, cx + 0.62, 3, 0.75, 1.98, -0.10, cb)
    K.tube("rod", [(cx - 0.68, -0.10, 1.99), (cx + 0.68, -0.10, 1.99)], 0.012, m["brass"], kind="POLY")
    basket(m, r)
    # chest of drawers on the right, an open drawer full of socks, a lamp on top
    x0 = 1.30
    K.box("chest", (0.92, 0.42, 0.86), (x0, -0.26, 0.45), wood, 0.02)
    for i in range(3):
        out = 0.17 if i == 2 else 0.0
        K.box("drw", (0.84, 0.03, 0.235), (x0, -0.482 - out, 0.18 + i * 0.265), wood, 0.012)
        for k in (-1, 1):
            K.ball("dk", 0.017, (x0 + k * 0.22, -0.51 - out, 0.18 + i * 0.265), m["brass"], seg=16)
    K.box("drb", (0.82, 0.18, 0.02), (x0, -0.57, 0.64), wood, 0.0)
    rr = random.Random(2)
    for i in range(12):
        c = WOOLS[i % len(WOOLS)]
        a = V((x0 - 0.36 + i * 0.065, -0.56 + rr.uniform(-0.04, 0.03), 0.72 + rr.uniform(0, 0.05)))
        w = X.knit("fold" + c[1:], c, "plain", c, None, rows=20, cols=24, trims=False)
        lathe_wool(
            "roll", [(0, -0.05), (0.03, -0.048), (0.042, -0.02), (0.044, 0.02), (0.032, 0.048), (0, 0.05)], a, w, seg=24
        ).rotation_euler = (rr.uniform(1, 2), rr.uniform(-1, 1), 0)
    K.lathe(
        "nl",
        [(0, 0), (0.07, 0), (0.06, 0.03), (0.014, 0.05), (0.014, 0.20), (0, 0.20)],
        (x0 + 0.22, -0.24, 0.88),
        m["brass"],
        seg=24,
    )
    K.lathe(
        "nls", [(0.14, 0.17), (0.085, 0.33)], (x0 + 0.22, -0.24, 0.88), K.mat("shade", "#ffe2b0", 0.7, emit=1.3), seg=32
    )
    r["night"] = K.point("L_night", (x0 + 0.22, -0.28, 1.14), 13, "#ffb066", 0.06)
    EH.picture({**m, "dark": m["oak"]}, 0.42, 1.62, 0.42, 0.5, -0.035, ("#1d3557", "#f1faee", "#e63946", "#e9c46a"), 7)
    EH.picture({**m, "dark": m["oak"]}, 1.02, 1.72, 0.3, 0.38, -0.035, ("#f4a261", "#264653", "#2a9d8f"), 8)
    K.lathe(
        "rug",
        [(0, 0.012), (0.62, 0.012), (0.64, 0.003)],
        (0.15, -1.25, 0),
        K.mat("rugb", "#2f7f86", 0.95, sheen=0.6, bump=(170, 0.4)),
        seg=56,
    )
    K.lathe(
        "rug2",
        [(0, 0.016), (0.44, 0.016), (0.45, 0.006)],
        (0.15, -1.25, 0),
        K.mat("rugc", "#b98a52", 0.95, sheen=0.6, bump=(170, 0.4)),
        seg=56,
    )


def basket(m, r):
    """The laundry basket: woven, with clothes hanging over the rim."""
    c = r["basket"] = V((-0.42, -0.62, 0))
    rope = K.mat("wicker", "#c9975a", 0.75, bump=(60, 0.35))
    for j in range(11):
        z, R = 0.014 + j * 0.026, 0.150 + 0.004 * j
        K.tube(
            "wk",
            [
                c
                + V(
                    (
                        (R + 0.004 * (-1) ** (i + j)) * math.cos(i * math.pi / 14),
                        (R + 0.004 * (-1) ** (i + j)) * math.sin(i * math.pi / 14),
                        z,
                    )
                )
                for i in range(28)
            ],
            0.0135,
            rope,
            cyclic=True,
            res=3,
        )
    K.lathe("wkin", [(0, 0.01), (0.14, 0.01), (0.175, 0.28)], c, K.mat("wkd", "#5a3c20", 0.9), seg=28)
    for i, (a, co) in enumerate(((0.5, "#3d6fb5"), (2.2, "#f0e0c0"), (3.6, "#5d9c4a"), (5.2, "#e8a62e"))):
        q = V((math.cos(a), math.sin(a), 0))
        K.clay(
            "cloth%d" % i,
            [
                ("ball", c + q * 0.07 + V((0, 0, 0.27)), (0.085, 0.075, 0.045), (0.3 * q.y, -0.3 * q.x, a)),
                ("caps", c + q * 0.12 + V((0, 0, 0.29)), c + q * 0.19 + V((0, 0, 0.285)), 0.035, 0.03),
                ("caps", c + q * 0.19 + V((0, 0, 0.285)), c + q * 0.215 + V((0, 0, 0.19 - 0.02 * i)), 0.03, 0.026),
            ],
            people.cloth_mat("cl" + co[1:], co),
            voxel=0.007,
            smooth_it=6,
        )


def build(town_on=True, room_on=True):
    m, r = palette(), {}
    if town_on:
        town(m, r)
    room(m, r)
    EH.torch({"black": m["dark"]}, r)
    w = bpy.data.worlds.new("night")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*K.lin("#22346e"), 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.10
    # the room
    r["moon"] = K.area("L_moon", (-1.7, -2.6, 2.3), (0.0, -0.5, 0.1), 0.7, 40, "#86a8ff", spread=80)
    r["roomf"] = K.area("L_roomf", (0.9, -2.9, 1.5), (0.1, -0.4, 0.3), 1.6, 16, "#ffdcb8", spread=90)
    # the light that pours out of the little door
    r["gold"] = K.area("L_gold", (0, 0.16, 0.24), (0, -0.6, 0.0), 0.14, 0, "#ffb650")
    # the town
    r["tkey"] = K.area("L_tkey", (-1.2, 0.35, 1.9), (0.1, 1.5, 0.2), 0.9, 34, "#ffd2a0")
    r["tcool"] = K.area("L_tcool", (1.6, 2.6, 2.2), (0, 1.3, 0.2), 0.9, 26, "#6f9cff")
    r["tback"] = K.area("L_tback", (0, 3.0, 2.2), (0, 3.6, 0.6), 1.6, 18, "#8a6aff")
    r["tfront"] = K.area("L_tfront", (0.3, 0.10, 0.75), (0, 1.0, 0.1), 0.35, 5, "#ffe6c8")
    r["lonely"] = K.area(
        "L_lonely", BENCH + V((-0.15, -0.35, 0.75)), BENCH + V((0, 0, 0.1)), 0.10, 1, "#9dbcff", spread=40
    )
    r["photoL"] = K.point("L_photo", (-0.44, 0.28, 0.24), 1, "#ffd9a8", 0.03)
    r["charL"] = K.point("L_char", (0, 0, -9), 1, "#ffe2c0", 0.07)  # stays by whoever the camera looks at
    r["charL"].visible_glossy = False
    for n in ("tkey", "tcool", "tback", "tfront", "moon", "roomf"):
        r[n].visible_glossy = False
    return m, r
