# ruff: noqa: E501
"""'¿Qué pasaría si te hicieras una habitación GAMING secreta… para que tu padre no te pillara?' (Dec 19, idea of
the owner; the story is our own). Your bedroom at night: the wardrobe hides a whole gaming corner (LED strips, a
big screen, a gaming chair); the clothes rail slides aside. Stage "caught" is the key moment: you are playing with
your headset on, and the door opens: your dad, in the light of the hall.
params: stage (one of STAGES).
"""

from __future__ import annotations

import math

import bpy
from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key, set_interpolation
from render_engines.custom import cookies as C
from render_engines.custom import look as L
from render_engines.custom import parts as P
from render_engines.custom import real as R
from render_engines.custom import worlds as W
from render_engines.custom.build import _pop
from render_engines.custom.ramp import HERO_COLOURS, _camera

STAGES = ("hook", "sneak", "setup", "light", "noise", "check", "cable", "caught", "ending")

RW, RD, RH = 5.2, 4.0, 2.6  # the room: width (x), depth (y, back wall), height
WARD = (0.4, 2.3, 0.66, 2.25)  # wardrobe x0, x1, depth, height (against the back wall)
DOOR = (3.3, 4.1, 2.1)  # the bedroom door in the back wall: x0, x1, height
WIN = (4.32, 4.92, 1.1, 2.05)  # the window: x0, x1, z0, z1
DAD = {"body": "#a1887f", "accent": "#8d6e63", "hair": "#4e342e", "legs": "#607d8b", "boots": "#3e2723"}


def _m(name, colour, rough=0.6, emit=0.0, metal=0.0):
    return P.mat(name, colour, rough, emit=emit, metal=metal)


def _box(name, mat, x0, x1, y0, y1, z0, z1):
    return P._mesh_object(name, [(mat, [(((x0 + x1) / 2, (y0 + y1) / 2, z0), (x1 - x0, y1 - y0, z1 - z0))])])


def _area(name, at, rot, energy, colour, size, size_y=None):
    lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    lamp.data.energy, lamp.data.color = energy, colour
    if size_y:
        lamp.data.shape, lamp.data.size, lamp.data.size_y = "RECTANGLE", size, size_y
    else:
        lamp.data.size = size
    lamp.location, lamp.rotation_euler = at, tuple(math.radians(a) for a in rot)
    lamp.visible_camera = False
    bpy.context.scene.collection.objects.link(lamp)
    return lamp


def _point(name, at, energy, colour, size=0.1):
    lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    lamp.data.energy, lamp.data.color, lamp.data.shadow_soft_size = energy, colour, size
    lamp.location = at
    bpy.context.scene.collection.objects.link(lamp)
    return lamp


def _game_image(w=480, h=270):
    """What is on the screen: a bright platform game (hills, blocks, coins, a little hero mid-jump)."""
    import numpy as np

    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = y / h  # 0 at the bottom row (Blender images start at the bottom)
    img = np.zeros((h, w, 4), np.float32)
    img[..., 0] = 0.25 + 0.35 * v
    img[..., 1] = 0.55 + 0.3 * v
    img[..., 2] = 0.95
    img[..., 3] = 1
    hills = 70 + 28 * np.sin(x / 38.0) + 12 * np.sin(x / 13.0 + 1)
    far = 120 + 30 * np.sin(x / 61.0 + 2)
    img[y < far] = (0.35, 0.7, 0.55, 1)
    img[y < hills] = (0.3, 0.8, 0.25, 1)
    img[y < 40] = (0.55, 0.33, 0.18, 1)
    img[(y < 44) & (y >= 40)] = (0.4, 0.9, 0.3, 1)
    for bx in (150, 180, 210):  # floating blocks
        m = (x >= bx) & (x < bx + 28) & (y >= 140) & (y < 168)
        img[m] = (0.95, 0.6, 0.15, 1)
    for cx, cy in ((100, 120), (300, 150), (330, 150), (360, 150), (195, 195)):  # coins
        img[(x - cx) ** 2 + ((y - cy) * 1.3) ** 2 < 70] = (1.0, 0.85, 0.1, 1)
    hx, hy = 255, 105  # the little hero, mid-jump
    img[(x >= hx) & (x < hx + 18) & (y >= hy) & (y < hy + 26)] = (0.9, 0.15, 0.2, 1)
    img[(x - hx - 9) ** 2 + (y - hy - 34) ** 2 < 90] = (1.0, 0.8, 0.6, 1)
    img[(x >= 20) & (x < 120) & (y >= 240) & (y < 256)] = (1, 1, 1, 1)  # the score bar
    img[(x >= 22) & (x < 90) & (y >= 242) & (y < 254)] = (1.0, 0.3, 0.4, 1)
    im = bpy.data.images.new("gm_game", w, h)
    im.pixels.foreach_set(img.ravel())
    im.pack()
    return im


def _screen_mat():
    m = bpy.data.materials.new("gm_screen")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = _game_image()
    co = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(co.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], tex.inputs["Vector"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.1
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def _room():
    floor = _m("ck_floor", "#b08560", 0.5)
    wall = _m("ck_wall_b", "#7f9cc4", 0.85)
    side = _m("ck_wall_l", "#88a6cc", 0.85)
    ceil = _m("gm_ceiling", "#e8e6e0", 0.9)
    trim = _m("gm_skirting", "#f1efe8", 0.5)
    _box("gm_floor", floor, -0.3, RW + 0.3, -1.5, RD + 0.15, -0.1, 0.0)
    _box("gm_ceil", ceil, -0.3, RW + 0.3, -1.5, RD + 0.15, RH, RH + 0.1)
    _box("gm_lwall", side, -0.15, 0.0, -1.5, RD, 0.0, RH)
    _box("gm_rwall", side, RW, RW + 0.15, -1.5, RD, 0.0, RH)
    # the back wall with holes for the window and the door
    parts = [
        (0.0, DOOR[0], 0.0, RH),
        (DOOR[0], DOOR[1], DOOR[2], RH),
        (DOOR[1], WIN[0], 0.0, RH),
        (WIN[0], WIN[1], 0.0, WIN[2]),
        (WIN[0], WIN[1], WIN[3], RH),
        (WIN[1], RW, 0.0, RH),
    ]
    P._mesh_object(
        "gm_backwall", [(wall, [(((a + b) / 2, RD + 0.075, c), (b - a, 0.15, d - c)) for a, b, c, d in parts])]
    )
    P._mesh_object(
        "gm_trim",
        [(trim, [((x0 / 2 + x1 / 2, RD - 0.012, 0.0), (x1 - x0, 0.025, 0.1)) for x0, x1 in ((WARD[1], DOOR[0]), (DOOR[1], RW - 1.05))]
          + [((0.012, RD / 2 - 0.75, 0.0), (0.025, RD + 1.5, 0.1)), ((RW - 0.012, RD / 2 - 0.75, 0.0), (0.025, RD + 1.5, 0.1))]
          + [((WIN[0] - 0.04, RD - 0.02, WIN[2] - 0.04), (0.06, 0.06, WIN[3] - WIN[2] + 0.08)),
             ((WIN[1] + 0.04, RD - 0.02, WIN[2] - 0.04), (0.06, 0.06, WIN[3] - WIN[2] + 0.08)),
             (((WIN[0] + WIN[1]) / 2, RD - 0.05, WIN[2] - 0.06), (WIN[1] - WIN[0] + 0.2, 0.14, 0.05)),
             (((WIN[0] + WIN[1]) / 2, RD - 0.02, WIN[3]), (WIN[1] - WIN[0] + 0.14, 0.06, 0.06)),
             (((WIN[0] + WIN[1]) / 2, RD + 0.07, WIN[2]), (0.04, 0.04, WIN[3] - WIN[2])),
             ((DOOR[0] - 0.04, RD - 0.02, 0.0), (0.07, 0.05, DOOR[2] + 0.06)),
             ((DOOR[1] + 0.04, RD - 0.02, 0.0), (0.07, 0.05, DOOR[2] + 0.06)),
             (((DOOR[0] + DOOR[1]) / 2, RD - 0.02, DOOR[2]), (DOOR[1] - DOOR[0] + 0.16, 0.05, 0.07))])],
    )  # fmt: skip
    # the night outside: a dark blue sky, the moon, a few stars, the roofs over the road
    _box(
        "gm_night",
        _m("gm_win_view", "#0d1b3d", 0.9, emit=0.35),
        DOOR[1] + 0.25,
        WIN[1] + 1,
        RD + 1.6,
        RD + 1.7,
        0.0,
        RH + 1,
    )
    W.spheres(
        "gm_moon",
        _m("gm_bulb_moon", "#fff6d8", 0.5, emit=6.0),
        [(WIN[0] + 0.5, RD + 1.55, WIN[3] - 0.2, 0.11, 0.02, 0.11)],
    )
    W.spheres(
        "gm_stars",
        _m("gm_bulb_star", "#ffffff", 0.5, emit=8.0),
        [
            (WIN[0] + dx, RD + 1.55, WIN[2] + dz, 0.012, 0.01, 0.012)
            for dx, dz in ((0.15, 0.7), (0.3, 0.9), (0.6, 0.55), (0.1, 0.4), (0.45, 0.35))
        ],
    )
    _box(
        "gm_roofs",
        _m("gm_dark_roofs", "#0a0f1c", 0.9),
        DOOR[1] + 0.25,
        WIN[1] + 1,
        RD + 1.4,
        RD + 1.5,
        0.0,
        WIN[2] + 0.18,
    )
    _box("gm_glass", _m("gm_glass", "#cfe3ff", 0.05), WIN[0], WIN[1], RD + 0.11, RD + 0.12, WIN[2], WIN[3])
    glass = bpy.data.materials["gm_glass"]
    b = next(n for n in glass.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.02
    # curtains, half drawn
    cur = _m("gm_curtain", "#3f51b5", 0.9)
    _box("gm_curtain_l", cur, WIN[0] - 0.18, WIN[0] + 0.05, RD - 0.12, RD - 0.06, WIN[2] - 0.25, WIN[3] + 0.3)
    _box("gm_curtain_r", cur, WIN[1] - 0.05, WIN[1] + 0.2, RD - 0.12, RD - 0.06, WIN[2] - 0.25, WIN[3] + 0.3)
    W.cones(
        "gm_rod",
        _m("gm_steel_rod", "#9e9e9e", 0.3, metal=1.0),
        [(((WIN[0] + WIN[1]) / 2 - 0.6), RD - 0.09, WIN[3] + 0.33, 0.015, 0.015, 1.2)],
        8,
    ).rotation_euler = (0, math.radians(90), 0)
    rod = bpy.data.objects["gm_rod"]
    rod.location = (WIN[0] - 0.4, 0, 0)
    # the moonlight through the window, and a little ambient fill
    _area("gm_moonlight", (WIN[0] + 0.4, RD + 0.9, WIN[3] + 0.6), (-58, 0, 12), 120, (0.55, 0.68, 1.0), 0.8)
    _area("gm_fill", (RW / 2, 0.6, RH - 0.05), (0, 0, 0), 2, (0.6, 0.7, 1.0), 3.0, 2.0)


def _hall():
    """The hall behind the door: bright and warm; the door swung open into the room."""
    hx0, hx1 = DOOR[0] - 1.4, DOOR[1] + 0.12
    _box("gm_hall_floor", _m("ck_floor", "#b08560"), hx0, hx1, RD + 0.15, RD + 2.2, -0.1, 0.0)
    _box("gm_hall_wall", _m("gm_hall_wall", "#efd9b4", 0.9), hx0, hx1, RD + 2.2, RD + 2.35, 0.0, RH)
    _box("gm_hall_ceil", _m("gm_ceiling", "#e8e6e0"), hx0, hx1, RD + 0.15, RD + 2.35, RH, RH + 0.1)
    _box("gm_hall_side", _m("gm_hall_wall", "#efd9b4"), hx0 - 0.1, hx0, RD + 0.15, RD + 2.35, 0.0, RH)
    _box("gm_hall_side_r", _m("gm_hall_wall", "#efd9b4"), hx1, hx1 + 0.1, RD + 0.15, RD + 2.35, 0.0, RH)
    _box("gm_hall_frame", _m("gm_frame_pic", "#8d6e63"), DOOR[0] - 0.2, DOOR[0] + 0.5, RD + 2.18, RD + 2.2, 1.3, 1.8)
    _area("gm_hall_light", ((DOOR[0] + DOOR[1]) / 2, RD + 1.2, RH - 0.05), (0, 0, 0), 450, (1.0, 0.78, 0.5), 0.9)
    _point("gm_hall_bulb", ((DOOR[0] + DOOR[1]) / 2 + 0.4, RD + 1.4, RH - 0.25), 90, (1.0, 0.8, 0.55), 0.08)
    hinge = P._empty("gm_door_hinge", (DOOR[1] - 0.02, RD, 0.0))
    door = P._mesh_object(
        "gm_door",
        [(_m("gm_door_paint", "#f4efe6", 0.45), [((-(DOOR[1] - DOOR[0]) / 2, -0.025, 0.05), (DOOR[1] - DOOR[0] - 0.02, 0.045, DOOR[2] - 0.07))]),
         (_m("gm_door_panel", "#e9e2d6", 0.5), [((-(DOOR[1] - DOOR[0]) / 2, -0.052, z), (DOOR[1] - DOOR[0] - 0.24, 0.012, 0.75)) for z in (0.2, 1.15)]),
         (_m("gm_knob", "#c9a227", 0.25, metal=1.0), [((-(DOOR[1] - DOOR[0]) + 0.1, -0.08, 1.0), (0.05, 0.06, 0.05))])],
    )  # fmt: skip
    P._bevel(door, 0.01)
    door.parent = hinge


def _wardrobe():
    """The wardrobe with both doors wide open: inside, a whole gaming corner."""
    x0, x1, dep, hgt = WARD
    y0 = RD - dep
    wood = _m("gm_unit_wood", "#d9c4a5", 0.55)
    dark = _m("gm_inside_dark", "#1a1a24", 0.7)
    P._mesh_object(
        "gm_wardrobe",
        [(wood, [((x0 + 0.02, RD - dep / 2, 0.0), (0.04, dep, hgt)), ((x1 - 0.02, RD - dep / 2, 0.0), (0.04, dep, hgt)),
                 (((x0 + x1) / 2, RD - dep / 2, hgt - 0.04), (x1 - x0, dep, 0.04)), (((x0 + x1) / 2, RD - dep / 2, 0.0), (x1 - x0, dep, 0.06)),
                 (((x0 + x1) / 2, RD - dep / 2, hgt), (x1 - x0 + 0.04, dep + 0.03, 0.04))]),
         (dark, [(((x0 + x1) / 2, RD - 0.02, 0.06), (x1 - x0 - 0.08, 0.02, hgt - 0.1))])],
    )  # fmt: skip
    for k, (hx, sgn) in enumerate(((x0, 1), (x1, -1))):  # the two doors (closed; build() opens them)
        hinge = P._empty(f"gm_wdoor_hinge{k}", (hx, y0, 0.0))
        d = P._mesh_object(
            f"gm_wdoor{k}",
            [(wood, [((sgn * (x1 - x0) / 4, -0.015, 0.03), ((x1 - x0) / 2 - 0.01, 0.03, hgt - 0.06))]),
             (_m("gm_mirror", "#bcd0e0", 0.03, metal=1.0), [((sgn * (x1 - x0) / 4, 0.003, 0.35), ((x1 - x0) / 2 - 0.2, 0.006, hgt - 0.75))]),
             (_m("gm_knob", "#c9a227", 0.25, metal=1.0), [((sgn * ((x1 - x0) / 2 - 0.07), -0.04, 1.0), (0.03, 0.03, 0.12))])],
        )  # fmt: skip
        P._bevel(d, 0.008)
        d.parent = hinge
    # the LED strips round the inside, purple up the sides and cyan along the top and the desk edge
    purple = _m("gm_bulb_led_purple", "#b04dff", 0.4, emit=9.0)
    cyan = _m("gm_bulb_led_cyan", "#27e1ff", 0.4, emit=9.0)
    pink = _m("gm_bulb_led_pink", "#ff3fa4", 0.4, emit=7.0)
    P._mesh_object(
        "gm_led_sides",
        [
            (
                purple,
                [
                    ((x0 + 0.065, y0 + 0.04, 0.08), (0.012, 0.012, hgt - 0.16)),
                    ((x1 - 0.065, y0 + 0.04, 0.08), (0.012, 0.012, hgt - 0.16)),
                ],
            )
        ],
    )
    P._mesh_object("gm_led_top", [(cyan, [(((x0 + x1) / 2, y0 + 0.04, hgt - 0.07), (x1 - x0 - 0.14, 0.012, 0.012))])])
    P._mesh_object("gm_led_back", [(pink, [(((x0 + x1) / 2, RD - 0.035, 1.75), (x1 - x0 - 0.5, 0.01, 0.015))])])
    # the desk shelf, with its own cyan edge
    dz = 0.74
    _box(
        "gm_desk_table", _m("gm_desk_table", "#2b2b33", 0.35), x0 + 0.06, x1 - 0.06, y0 + 0.02, RD - 0.04, dz - 0.04, dz
    )
    _box("gm_led_desk", cyan, x0 + 0.08, x1 - 0.08, y0 + 0.012, y0 + 0.02, dz - 0.03, dz - 0.015)
    # the big screen, a little speaker each side, a keyboard glowing in rainbow keys and a mouse
    cx = (x0 + x1) / 2
    P._mesh_object(
        "gm_monitor",
        [
            (
                _m("gm_dark_bezel", "#0c0c10", 0.3),
                [
                    ((cx, RD - 0.22, dz + 0.16), (1.18, 0.04, 0.62)),
                    ((cx, RD - 0.16, dz), (0.08, 0.08, 0.18)),
                    ((cx, RD - 0.18, dz), (0.35, 0.18, 0.015)),
                ],
            )
        ],
    )
    P._mesh_object("gm_monitor_screen", [(_screen_mat(), [((cx, RD - 0.245, dz + 0.19), (1.12, 0.01, 0.56))])])
    for sx in (-1, 1):
        P._mesh_object(f"gm_speaker{sx}", [(_m("gm_dark_spk", "#15151b", 0.4), [((cx + sx * 0.78, RD - 0.2, dz), (0.13, 0.13, 0.26))]),
                                            (_m("gm_bulb_led_pink", "#ff3fa4"), [((cx + sx * 0.78, RD - 0.27, dz + 0.02), (0.1, 0.01, 0.012))])])  # fmt: skip
    keys = [(_m("gm_dark_kb", "#111116", 0.4), [((cx - 0.05, y0 + 0.2, dz), (0.6, 0.2, 0.025))])]
    rainbow = ("#ff3b3b", "#ffb13b", "#f6ff3b", "#3bff6e", "#3bd8ff", "#7b3bff", "#ff3bd5")
    for i, c in enumerate(rainbow):
        keys.append(
            (
                _m(f"gm_bulb_key{i}", c, 0.4, emit=4.0),
                [
                    (
                        (cx - 0.32 + 0.0385 * (i * 2 + r % 2) + 0.03, y0 + 0.13 + 0.045 * r, dz + 0.025),
                        (0.03, 0.03, 0.01),
                    )
                    for r in range(4)
                ],
            )
        )
    P._mesh_object("gm_keyboard", keys)
    W.spheres("gm_mouse", _m("gm_dark_mouse", "#15151b", 0.3), [(cx + 0.42, y0 + 0.22, dz + 0.02, 0.035, 0.055, 0.02)])
    _box("gm_mousepad", _m("gm_cushion_pad", "#311b4f", 0.9), cx + 0.3, cx + 0.56, y0 + 0.1, y0 + 0.36, dz, dz + 0.004)
    # posters and a shelf with figures and a trophy, the clothes pushed to one end of the rail
    _box(
        "gm_poster1", _m("gm_poster_a", "#ff7043", 0.7, emit=0.15), x0 + 0.15, x0 + 0.55, RD - 0.05, RD - 0.04, 1.2, 1.7
    )
    _box(
        "gm_poster2",
        _m("gm_poster_b", "#26c6da", 0.7, emit=0.15),
        x1 - 0.55,
        x1 - 0.15,
        RD - 0.05,
        RD - 0.04,
        1.15,
        1.6,
    )
    _box("gm_shelf_top", wood, x0 + 0.06, x1 - 0.06, RD - 0.3, RD - 0.03, 1.86, 1.9)
    W.spheres(
        "gm_figures",
        _m("gm_toy_fig", "#43a047", 0.4),
        [(x0 + 0.3 + 0.18 * k, RD - 0.16, 1.96, 0.05, 0.05, 0.07) for k in range(4)],
    )
    W.cones(
        "gm_trophy",
        _m("gm_gold_trophy", "#ffc107", 0.25, metal=1.0),
        [(x1 - 0.35, RD - 0.16, 1.9, 0.04, 0.07, 0.17)],
        16,
    )
    W.cones("gm_rail", _m("gm_steel_rail", "#b0bec5", 0.25, metal=1.0), [(0, 0, 0, 0.012, 0.012, x1 - x0 - 0.12)], 8)
    rail = bpy.data.objects["gm_rail"]
    rail.location, rail.rotation_euler = (x0 + 0.06, y0 + 0.3, hgt - 0.14), (0, math.radians(90), 0)
    shirts = ("#e53935", "#fdd835", "#1e88e5", "#43a047", "#8e24aa")
    for k, c in enumerate(shirts):
        P._mesh_object(
            f"gm_shirt{k}",
            [(_m(f"gm_cloth{k}", c, 0.9), [((x1 - 0.12 - 0.07 * k, y0 + 0.3, hgt - 0.72), (0.05, 0.42, 0.58))])],
        )
    # the light the corner throws: the screen on your face, the LEDs on the walls
    _area("gm_screen_glow", (cx, RD - 0.3, dz + 0.2), (90, 0, 0), 30, (0.55, 0.85, 1.0), 1.0, 0.5)
    _point("gm_led_light_p", (x0 + 0.15, y0 + 0.12, 1.2), 22, (0.7, 0.3, 1.0), 0.3)
    _point("gm_led_light_c", (x1 - 0.15, y0 + 0.12, 1.2), 18, (0.2, 0.85, 1.0), 0.3)
    _point("gm_led_light_k", (cx, y0 + 0.05, hgt - 0.12), 14, (0.2, 0.85, 1.0), 0.2)
    return cx, y0


def _chair(cx, y):
    red, black = _m("gm_cushion_red", "#d32f2f", 0.55), _m("gm_cushion_black", "#1c1c22", 0.5)
    root = P._empty("gm_chair_root", (cx, y, 0.0))
    seat = P._mesh_object(
        "gm_gamechair",
        [(black, [((0, 0, 0.42), (0.52, 0.5, 0.1)), ((0, -0.27, 0.48), (0.5, 0.1, 0.72)), ((0, -0.29, 1.18), (0.3, 0.1, 0.18))]),
         (red, [((-0.21, -0.215, 0.5), (0.08, 0.02, 0.66)), ((0.21, -0.215, 0.5), (0.08, 0.02, 0.66)), ((0, 0.0, 0.52), (0.3, 0.44, 0.012)),
                ((-0.29, 0.0, 0.6), (0.05, 0.36, 0.04)), ((0.29, 0.0, 0.6), (0.05, 0.36, 0.04))])],
    )  # fmt: skip
    P._bevel(seat, 0.03)
    seat.parent = root
    steel = _m("gm_steel_base", "#2a2a2e", 0.3, metal=0.8)
    W.cones("gm_chair_post", steel, [(0, 0, 0.08, 0.03, 0.03, 0.34)], 12).parent = root
    W.cones(
        "gm_chair_arms_post", steel, [(sx * 0.29, 0.1, 0.42, 0.015, 0.015, 0.18) for sx in (-1, 1)], 8
    ).parent = root
    P._mesh_object(
        "gm_chair_star", [(steel, [((0, 0, 0.06), (0.62, 0.05, 0.04)), ((0, 0, 0.06), (0.05, 0.62, 0.04))])]
    ).parent = root
    W.spheres(
        "gm_chair_wheels",
        black,
        [(sx * 0.3, sy * 0.3, 0.035, 0.035, 0.035, 0.035) for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1))],
    ).parent = root
    return root


def _headset(you):
    """Gaming headphones with a glowing ear and a little mic."""
    band = _m("gm_dark_headset", "#141418", 0.35)
    glow = _m("gm_bulb_led_headset", "#27e1ff", 0.4, emit=6.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.175, minor_radius=0.016, major_segments=40, minor_segments=8)
    ring = bpy.context.active_object
    ring.name = "gm_headset_band"
    ring.data.materials.append(band)
    ring.parent = you.neck
    ring.location, ring.rotation_euler = (0, -0.01, 0.2), (0, math.radians(90), 0)
    bpy.ops.object.shade_smooth()
    cups = W.spheres("gm_headset_cups", band, [(sx * 0.165, -0.01, 0.17, 0.035, 0.075, 0.085) for sx in (-1, 1)])
    cups.parent = you.neck
    lights = W.spheres("gm_headset_glow", glow, [(sx * 0.2, -0.01, 0.17, 0.006, 0.05, 0.06) for sx in (-1, 1)])
    lights.parent = you.neck
    mic = W.cones("gm_headset_mic", band, [(0, 0, 0, 0.007, 0.007, 0.16)], 6)
    mic.parent, mic.location, mic.rotation_euler = (
        you.neck,
        (0.17, 0.02, 0.13),
        (math.radians(-70), 0, math.radians(-25)),
    )


def _bed():
    """Your bed by the right wall: pillows under the duvet in the shape of you sleeping (the decoy)."""
    x0, x1, y0, y1 = RW - 1.05, RW - 0.05, 1.7, RD - 0.05
    wood = _m("gm_frame_bed", "#c49a6c", 0.55)
    P._mesh_object(
        "gm_bedframe",
        [
            (
                wood,
                [
                    (((x0 + x1) / 2, (y0 + y1) / 2, 0.0), (x1 - x0, y1 - y0, 0.3)),
                    (((x0 + x1) / 2, y1 - 0.04, 0.0), (x1 - x0, 0.08, 0.95)),
                ],
            )
        ],
    )
    _box("gm_mattress", _m("gm_bed_sheet", "#f5f5f5", 0.9), x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.1, 0.3, 0.48)
    duvet = P._mesh_object(
        "gm_duvet",
        [(_m("gm_duvet", "#5c6bc0", 0.9), [(((x0 + x1) / 2, y0 + 0.75, 0.46), (x1 - x0 + 0.06, 1.55, 0.06))])],
    )
    P._bevel(duvet, 0.03)
    W.spheres(
        "gm_decoy",
        _m("gm_duvet", "#5c6bc0"),
        [((x0 + x1) / 2, y0 + 0.85, 0.5, 0.3, 0.65, 0.17), ((x0 + x1) / 2 + 0.02, y0 + 1.55, 0.52, 0.17, 0.15, 0.14)],
    )
    W.spheres("gm_pillow", _m("gm_pillow", "#e3f2fd", 0.9), [((x0 + x1) / 2, y1 - 0.3, 0.55, 0.32, 0.15, 0.08)])
    W.spheres(
        "gm_teddy",
        _m("gm_teddy", "#a1887f", 0.9),
        [(x0 + 0.2, y1 - 0.25, 0.68, 0.09, 0.08, 0.11), (x0 + 0.2, y1 - 0.27, 0.83, 0.07, 0.07, 0.07)],
    )
    # the bedside table with a dead lamp and an alarm clock that says it's late
    bx = x0 - 0.5
    _box("gm_bedside_table", _m("gm_table_side", "#c49a6c", 0.55), bx, bx + 0.42, RD - 0.45, RD - 0.04, 0.0, 0.5)
    W.cones("gm_lamp_shade", _m("gm_shade", "#fff3e0", 0.8), [(bx + 0.13, RD - 0.25, 0.62, 0.11, 0.07, 0.17)], 20)
    W.cones(
        "gm_lamp_foot",
        _m("gm_steel_lamp", "#9e9e9e", 0.3, metal=1.0),
        [(bx + 0.13, RD - 0.25, 0.5, 0.05, 0.015, 0.12)],
        12,
    )
    _box("gm_clock", _m("gm_dark_clock", "#212121", 0.4), bx + 0.25, bx + 0.39, RD - 0.3, RD - 0.22, 0.5, 0.58)
    _box(
        "gm_clock_digits",
        _m("gm_bulb_clock", "#ff1744", 0.4, emit=10.0),
        bx + 0.27,
        bx + 0.37,
        RD - 0.305,
        RD - 0.3,
        0.52,
        0.56,
    )


def _floor_things():
    # shoes, a backpack with school books, a basketball, a cable to the wardrobe
    W.spheres("gm_ball", _m("gm_toy_ball", "#ef6c00", 0.6), [(4.55, 0.55, 0.12, 0.12, 0.12, 0.12)])
    W.spheres(
        "gm_sneakers",
        _m("gm_cloth_shoes", "#eceff1", 0.6),
        [(3.0, 0.62, 0.05, 0.05, 0.12, 0.05), (3.15, 0.67, 0.05, 0.05, 0.12, 0.05)],
    )
    P._mesh_object(
        "gm_backpack",
        [
            (_m("gm_cloth_bag", "#00897b", 0.8), [((4.55, 1.2, 0.0), (0.34, 0.2, 0.42))]),
            (_m("gm_book_math", "#e53935", 0.6), [((4.2, 1.05, 0.0), (0.24, 0.32, 0.04))]),
        ],
    )
    # a desk for homework on the left wall (the cover story), lamp off
    _box("gm_hw_table", _m("gm_table_hw", "#c49a6c", 0.55), 0.0, 0.6, 0.2, 1.3, 0.72, 0.76)
    P._mesh_object(
        "gm_hw_legs",
        [
            (
                _m("gm_table_hw", "#c49a6c"),
                [((0.05 + 0.5 * i, 0.25 + 1.0 * j, 0.0), (0.05, 0.05, 0.72)) for i in (0, 1) for j in (0, 1)],
            )
        ],
    )
    _box("gm_hw_book", _m("gm_paper_open", "#fafafa", 0.8), 0.12, 0.5, 0.55, 0.95, 0.76, 0.78)


GEAR = (
    "gm_led_",
    "gm_monitor",
    "gm_speaker",
    "gm_keyboard",
    "gm_mouse",
    "gm_poster",
    "gm_figures",
    "gm_trophy",
    "gm_desk_table",
    "gm_shelf_top",
    "gm_chair",
)
GEAR_LAMPS = ("gm_screen_glow", "gm_led_light")
LONG = ("caught", "ending")


def _recentre(ob):
    """Move the origin of an object built in world coordinates to the middle of its base (so it pops in place)."""
    if ob.type != "MESH" or not ob.data.vertices:
        return ob
    vs = [v.co for v in ob.data.vertices]
    c = Vector((sum(v.x for v in vs) / len(vs), sum(v.y for v in vs) / len(vs), min(v.z for v in vs)))
    for v in ob.data.vertices:
        v.co -= c
    ob.location = ob.location + c
    return ob


def _gear():
    obs = [ob for ob in bpy.data.objects if ob.name.startswith(GEAR) and ob.parent is None]
    lamps = [ob for ob in bpy.data.objects if ob.name.startswith(GEAR_LAMPS)]
    return obs, lamps


def _gear_off(stay_dark=True):
    obs, lamps = _gear()
    for ob in obs:
        ob.hide_render = True
        for ch in ob.children_recursive:
            ch.hide_render = True
    for lamp in lamps:
        lamp.data.energy = 0.0


def _lamp_on(lamp, frame, energy):
    lamp.data.energy = 0.0
    lamp.data.keyframe_insert("energy", frame=max(1, frame - 1))
    lamp.data.energy = energy
    lamp.data.keyframe_insert("energy", frame=frame + 3)


def _wardrobe_doors(angle_l, angle_r, frame=None, at_frame=None):
    hl, hr = bpy.data.objects["gm_wdoor_hinge0"], bpy.data.objects["gm_wdoor_hinge1"]
    if frame is None:
        hl.rotation_euler = (0, 0, math.radians(-angle_l))
        hr.rotation_euler = (0, 0, math.radians(angle_r))
        return
    key(hl, "rotation_euler", frame, (0, 0, 0))
    key(hr, "rotation_euler", frame, (0, 0, 0))
    key(hl, "rotation_euler", at_frame, (0, 0, math.radians(-angle_l)))
    key(hr, "rotation_euler", at_frame, (0, 0, math.radians(angle_r)))


def _shirts(spread: bool):
    x0 = WARD[0]
    for k in range(5):
        ob = _recentre(bpy.data.objects[f"gm_shirt{k}"])
        if spread:
            ob.location.x = x0 + 0.3 + 0.35 * k
    return [bpy.data.objects[f"gm_shirt{k}"] for k in range(5)]


def _door(deg, frames=None):
    """The bedroom door: 0 closed, negative swung into the hall."""
    h = bpy.data.objects["gm_door_hinge"]
    if frames is None:
        h.rotation_euler = (0, 0, math.radians(deg))
        return h
    for f, d in frames:
        key(h, "rotation_euler", f, (0, 0, math.radians(d)))
    return h


def _rug(lift_frames=None):
    """The rug, on a hinge at its left edge (it lifts like a page to hide the cable)."""
    x0, x1, y0, y1 = 0.6, 4.05, 1.0, 3.25
    pivot = P._empty("gm_rug_pivot", (x0, (y0 + y1) / 2, 0.0))
    rug = P._mesh_object(
        "gm_rug", [(_m("hd_rug", "#7e57c2", 0.95), [(((x1 - x0) / 2, 0, 0.012), (x1 - x0, y1 - y0, 0.016))])]
    )
    rug.parent = pivot
    if lift_frames:  # (frame, how much is unrolled 0..1): a roll travels to the right and leaves the rug flat
        roll = W.cones("gm_rug_roll", _m("hd_rug", "#7e57c2"), [(0, 0, 0, 0.09, 0.09, y1 - y0)], 20)
        roll.rotation_euler = (math.radians(90), 0, 0)
        for f, a in lift_frames:
            key(pivot, "scale", f, (max(a, 0.002), 1, 1))
            key(roll, "location", f, (x0 + a * (x1 - x0), y1, 0.09))
            key(roll, "scale", f, (1.0 - 0.5 * a, 1.0 - 0.5 * a, 1) if a < 0.999 else (0.001, 0.001, 0.001))
    return pivot


def _cable(tidy_frame=None):
    """The cable from the wardrobe to the socket on the left wall. First it lies across the floor (you'd trip on
    it, and anyone would see it); then it runs tidy along the skirting inside a white cable channel (safe: a cable
    is never hidden under a rug)."""
    white = _m("gm_cable_white", "#f2f2f2", 0.35)
    sy = 2.55  # the socket, low on the left wall
    _box("gm_socket", _m("gm_socket_plate", "#f5f5f5", 0.4), 0.0, 0.02, sy - 0.08, sy + 0.08, 0.24, 0.38)

    def path(name, pts, thick, z0=0.0):
        boxes = [
            (((ax + bx) / 2, (ay + by) / 2, z0), (abs(bx - ax) + thick, abs(by - ay) + thick, thick))
            for (ax, ay), (bx, by) in zip(pts, pts[1:], strict=False)
        ]
        return _recentre(P._mesh_object(name, [(white, boxes)]))

    loose = path("gm_cable_loose", [(2.15, 3.36), (2.15, 1.55), (0.55, 1.55), (0.55, sy), (0.02, sy)], 0.025, 0.026)
    tidy = path("gm_cable_channel", [(0.45, RD - 0.03), (0.035, RD - 0.03), (0.035, sy)], 0.045, 0.1)
    if tidy_frame is None:
        loose.hide_render = True
        return
    key(loose, "scale", tidy_frame - 1, (1, 1, 1))
    key(loose, "scale", tidy_frame + 3, (0.001, 0.001, 0.001))
    _pop(tidy, tidy_frame + 2)


def _kid_sit(you, f, arms=62):
    you.sit(f)
    you.root.location.z = 0.56 - you.SIT_HIPS * 0.78
    for side, sign in (("L", 1), ("R", -1)):
        key(you.legs[side], "rotation_euler", f, (math.radians(78), 0, math.radians(5 * sign)))
        key(you.arms[side], "rotation_euler", f, (math.radians(arms), 0, math.radians(14 * sign)))
    key(you.hips, "rotation_euler", f, (math.radians(4), 0, 0))


def _typing(you, f_a, f_b, step=4):
    for i, f in enumerate(range(f_a, f_b, step)):
        for side, sign in (("L", 1), ("R", -1)):
            lift = 6 if (i + (side == "L")) % 2 else 0
            key(you.arms[side], "rotation_euler", f, (math.radians(62 + lift), 0, math.radians(14 * sign)))


def _rings(name, at, frames, colour="#ffffff"):
    """Sound: rings that grow from a point and fade (one per frame in frames)."""
    mat = _m(f"gm_bulb_ring_{colour[1:]}", colour, 0.4, emit=4.0)
    for k, f in enumerate(frames):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.006, major_segments=32, minor_segments=6)
        ring = bpy.context.active_object
        ring.name = f"{name}{k}"
        ring.data.materials.append(mat)
        ring.location, ring.rotation_euler = at, (math.radians(90), 0, 0)
        key(ring, "scale", max(1, f - 1), (0.001,) * 3)
        key(ring, "scale", f + 2, (1.0,) * 3)
        key(ring, "scale", f + 9, (3.2,) * 3)
        key(ring, "scale", f + 10, (0.001,) * 3)


def _marker(scene, cam, frame):
    scene.timeline_markers.new(f"shot_{frame}", frame=frame).camera = cam


def _cam(scene, loc, target, lens, f0, f1, push=0.08, dof=None, fstop=4.0):
    cam = _camera(scene, loc, target, lens, f0, f1, push)
    if dof is not None:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_object = dof
        cam.data.dof.aperture_fstop = fstop
    return cam


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage") if params.get("stage") in STAGES else "caught"
    f0, f1, fps = ctx.frame_start, ctx.frame_end, ctx.fps

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    _room()
    _hall()
    cx, y0 = _wardrobe()
    _bed()
    _floor_things()
    chair = _chair(cx, y0 - 0.72)
    chair.rotation_euler = (0, 0, math.radians(180 - 30))
    for ob in list(bpy.data.objects):
        if ob.name.startswith(GEAR) and ob.parent is None and ob.type == "MESH":
            _recentre(ob)
    seat = (cx, y0 - 0.74, 0.0)
    door_mid = (DOOR[0] + DOOR[1]) / 2
    built = stage not in ("hook", "sneak", "setup")
    decoy = bpy.data.objects["gm_decoy"]
    decoy.hide_render = stage in ("hook", "sneak", "setup")
    _shirts(spread=not built and stage != "setup")
    if built and stage != "check":
        _wardrobe_doors(100, 172)
    if stage in ("cable", "caught", "ending"):
        _cable(at(0.5) if stage == "cable" else None)
    _rug()
    you = dad = None
    cam = None
    if stage in ("hook", "sneak", "setup"):  # the ceiling lamp is still on (it's only evening)
        _area("gm_ceiling_lamp", (RW / 2, 1.9, RH - 0.06), (0, 0, 0), 160, (1.0, 0.86, 0.68), 0.5)
        W.cones(
            "gm_ceil_shade", _m("gm_bulb_ceil", "#fff3e0", 0.4, emit=6.0), [(RW / 2, 1.9, RH - 0.1, 0.3, 0.3, 0.08)], 32
        )
    if stage == "hook":  # a normal bedroom at night; dad walks by in the hall; you look at the wardrobe… idea!
        _gear_off()
        _wardrobe_doors(0, 0)
        _door(-100)
        _point("gm_bedside_on", (RW - 1.4, RD - 0.3, 0.75), 40, (1.0, 0.75, 0.45), 0.15)
        you = build_character("hero", HERO_COLOURS, (2.2, 1.6, 0.0), facing_deg=150, hat=False, scale=0.78)
        you.set_yaw(at(0.45), math.radians(170), turn_frames=8)
        you.look_at(at(0.45), (WARD[0] + 0.9, RD, 1.2), duration=10)
        C._bubble("gm_b_idea", (2.2, 1.6, 1.75), "!", at(0.62), "#e91e63")
        dad = build_character("dad", DAD, (door_mid - 1.3, RD + 1.0, 0.0), facing_deg=-90, hat=False)
        dad.walk(f0, at(0.75), (door_mid - 1.3, RD + 1.0, 0), (door_mid + 1.3, RD + 1.0, 0), fps)
        cam = _cam(scene, (2.35, -0.2, 1.45), (2.3, 3.2, 0.62), 17, f0, f1, 0.1, you.neck)
    elif stage == "sneak":  # you bring the screen in… inside the laundry basket
        _gear_off()
        _wardrobe_doors(0, 0)
        _door(-100)
        _point("gm_bedside_on", (RW - 1.4, RD - 0.3, 0.75), 40, (1.0, 0.75, 0.45), 0.15)
        you = build_character("hero", HERO_COLOURS, (door_mid, RD + 0.6, 0.0), hat=False, scale=0.78)
        you.walk(f0, at(0.8), (door_mid, RD + 0.6, 0), (1.9, 2.1, 0), fps, stride_hz=1.6)
        you.reach(f0, f0 + 3, "R", hold=f1 - f0)
        you.reach(f0, f0 + 3, "L", hold=f1 - f0)
        basket = P._mesh_object(
            "gm_basket",
            [(_m("gm_wicker_basket", "#c8a26b", 0.8), [((0, 0, 0), (0.5, 0.36, 0.34))]),
             (_m("gm_dark_bezel", "#0c0c10"), [((0, 0.02, 0.18), (0.42, 0.04, 0.3))]),
             (_m("gm_cloth_sock", "#e57373", 0.9), [((-0.12, -0.08, 0.3), (0.16, 0.14, 0.08)), ((0.1, -0.1, 0.31), (0.18, 0.12, 0.07))])],
        )  # fmt: skip
        basket.parent = you.root
        basket.location = (0, 0.42, 0.52)
        C._bubble("gm_b_shh", (door_mid + 0.6, RD + 1.0, 1.7), "...", at(0.35), "#455a64")
        dad = build_character("dad", DAD, (door_mid + 1.0, RD + 1.4, 0.0), facing_deg=-60, hat=False)
        key(dad.neck, "rotation_euler", f0, (math.radians(25), 0, 0))  # reading his phone
        dad.raise_arm(f0, f0 + 2, "R", hold=f1 - f0)
        cam = _cam(scene, (2.9, 0.35, 1.3), (2.6, 2.9, 0.7), 21, f0, f1, 0.12, you.neck)
        _shirts(spread=True)
    elif stage == "setup":  # the clothes slide aside, the LEDs and the screen come on
        _wardrobe_doors(100, 172, at(0.02), at(0.16))
        shirts = _shirts(spread=True)
        for k, ob in enumerate(shirts):
            key(ob, "location", at(0.16), tuple(ob.location))
            key(ob, "location", at(0.3), (WARD[1] - 0.12 - 0.07 * k, ob.location.y, ob.location.z))
        obs, lamps = _gear()
        order = sorted(obs, key=lambda o: (o.name != "gm_desk_table", o.name.startswith("gm_led"), o.name))
        for k, ob in enumerate(order):
            _pop(ob, at(0.3) + int(k * (at(0.8) - at(0.3)) / max(1, len(order))))
        for lamp in lamps:
            _lamp_on(lamp, at(0.72), lamp.data.energy)
        you = build_character("hero", HERO_COLOURS, (cx + 0.95, y0 - 1.25, 0.0), facing_deg=25, hat=False, scale=0.78)
        you.raise_arm(at(0.8), at(0.86), "R", hold=f1 - at(0.86))
        you.raise_arm(at(0.8), at(0.86), "L", hold=f1 - at(0.86))
        _point("gm_setup_fill", (cx + 0.6, y0 - 2.2, 1.9), 30, (0.8, 0.85, 1.0), 0.6)
        cam = _cam(scene, (cx + 0.2, y0 - 3.0, 1.35), (cx, RD, 0.95), 20, f0, f1, 0.16, you.neck)
    elif stage == "light":  # in the hall: the glow under the door gives you away; a towel blocks it
        _door(0)
        glow = _box(
            "gm_bulb_floorglow",
            _m("gm_bulb_floorglow", "#b04dff", 0.5, emit=2.2),
            DOOR[0] + 0.03,
            DOOR[1] - 0.03,
            RD + 0.002,
            RD + 0.45,
            0.0,
            0.003,
        )
        slit = _area("gm_slit_light", (door_mid, RD - 0.05, 0.03), (-90, 0, 0), 25, (0.7, 0.35, 1.0), 0.75, 0.04)
        towel = _box(
            "gm_towel", _m("gm_towel", "#26a69a", 0.95), DOOR[0] + 0.02, DOOR[1] - 0.02, RD - 0.55, RD - 0.25, 0.0, 0.06
        )
        t_in = at(0.5)
        towel, glow = _recentre(towel), _recentre(glow)
        glow.location.y = RD + 0.002
        for v in glow.data.vertices:
            v.co.y += 0.45 / 2
        key(towel, "location", t_in - 8, (towel.location.x, RD - 0.6, 0.0))
        key(towel, "location", t_in, (towel.location.x, RD - 0.18, 0.0))
        key(glow, "scale", t_in - 1, (1, 1, 1))
        key(glow, "scale", t_in + 2, (1, 0.001, 1))
        slit.data.keyframe_insert("energy", frame=t_in - 1)
        slit.data.energy = 0.0
        slit.data.keyframe_insert("energy", frame=t_in + 2)
        dad = build_character("dad", DAD, (door_mid - 1.4, RD + 0.7, 0.0), facing_deg=-90, hat=False)
        dad.walk(at(0.15), at(0.95), (door_mid - 1.4, RD + 0.7, 0), (door_mid + 1.3, RD + 0.7, 0), fps, stride_hz=1.3)
        cam = _cam(scene, (door_mid + 0.55, RD + 2.0, 0.42), (door_mid - 0.1, RD, 0.18), 24, f0, f1, 0.18)
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = 2.0
        cam.data.dof.aperture_fstop = 2.8
    elif stage == "noise":  # the clicks are loud… a soft mat and the headset
        _door(0)
        you = build_character("hero", HERO_COLOURS, seat, facing_deg=-30, hat=False, scale=0.78)
        _kid_sit(you, f0)
        _typing(you, f0, f1)
        kb = (cx - 0.05, y0 + 0.2, 0.8)
        _rings("gm_click", kb, [at(0.06), at(0.16), at(0.26), at(0.36)])
        mat = _box(
            "gm_foam_mat", _m("gm_cushion_foam", "#5e35b1", 0.95), cx - 0.4, cx + 0.3, y0 + 0.05, y0 + 0.4, 0.74, 0.755
        )
        _pop(_recentre(mat), at(0.45))
        _headset(you)
        hs = [bpy.data.objects[n] for n in ("gm_headset_band", "gm_headset_cups", "gm_headset_glow", "gm_headset_mic")]
        for ob in hs:
            base = tuple(ob.location)
            key(ob, "location", at(0.55), (base[0], base[1], base[2] + 0.6))
            key(ob, "location", at(0.64), base)
        _rings("gm_quiet", kb, [at(0.75)], "#7e57c2")
        bpy.data.objects["gm_quiet0"].keyframe_insert("scale", frame=at(0.75) + 9)
        cam = _cam(scene, (cx - 0.75, y0 - 1.05, 1.3), (cx - 0.05, y0 + 0.25, 0.85), 30, f0, f1, 0.18, you.neck, 3.0)
    elif stage == "check":  # dad looks in: the wardrobe is shut, the bed has a 'you' made of cushions
        _gear_off()
        _wardrobe_doors(0, 0)
        _door(0, [(f0, 0), (at(0.15), 0), (at(0.3), -38), (at(0.75), -38), (at(0.92), 0)])
        dad = build_character("dad", DAD, (door_mid + 0.1, RD + 0.45, 0.0), facing_deg=170, hat=False)
        key(dad.root, "location", at(0.22), (door_mid + 0.1, RD + 0.45, 0))
        key(dad.root, "location", at(0.34), (door_mid + 0.05, RD + 0.12, 0))
        key(dad.root, "location", at(0.7), (door_mid + 0.05, RD + 0.12, 0))
        key(dad.root, "location", at(0.82), (door_mid + 0.1, RD + 0.6, 0))
        dad.look_at(at(0.35), (RW - 0.55, 2.5, 0.5), duration=10)
        C._bubble("gm_b_zz", (RW - 0.55, 2.6, 1.15), "zZ", at(0.42), "#3949ab")
        _point("gm_check_wedge", (door_mid, RD + 0.3, 1.6), 60, (1.0, 0.8, 0.55), 0.2)
        cam = _cam(scene, (1.3, 0.2, 1.3), (RW - 1.0, 3.2, 0.62), 20, f0, f1, 0.1)
    elif stage == "cable":  # the cable across the floor would give you away: you run it along the wall
        _door(0)
        you = build_character("hero", HERO_COLOURS, (0.75, 1.75, 0.0), facing_deg=60, hat=False, scale=0.78)
        you.reach(at(0.3), at(0.42), "R", hold=at(0.55) - at(0.42))
        you.reach(at(0.3), at(0.42), "L", hold=at(0.55) - at(0.42))
        you.wave(at(0.72), at(0.92), "R")
        _point("gm_torch", (1.6, 0.9, 2.1), 60, (0.85, 0.9, 1.0), 0.5)
        _rings("gm_ok", (0.1, 2.9, 0.12), [at(0.56)], "#27e1ff")
        cam = _cam(scene, (2.4, 0.2, 2.05), (0.7, 2.6, 0.2), 19, f0, f1, 0.12, you.neck, 6.0)
    if stage in ("caught", "ending"):
        you = build_character("hero", HERO_COLOURS, seat, facing_deg=-30, hat=False, scale=0.78)
        _kid_sit(you, f0)
        _headset(you)
        if stage == "caught":  # one night you forget the headset is on full… the door opens
            _typing(you, f0, at(0.4))
            _door(0, [(f0, 0), (at(0.3), 0), (at(0.42), -105)])
            key(you.neck, "rotation_euler", at(0.44), (math.radians(-4), 0, 0))
            key(you.neck, "rotation_euler", at(0.5), (math.radians(-6), 0, math.radians(-62)))
            _rings("gm_loud", (cx, RD - 0.3, 1.0), [at(0.05), at(0.14), at(0.23)], "#ff3fa4")
            dad = build_character("dad", DAD, (door_mid - 0.05, RD - 0.05, 0.0), facing_deg=143, hat=False)
            key(dad.root, "location", at(0.34), (door_mid - 0.05, RD + 0.6, 0))
            key(dad.root, "location", at(0.46), (door_mid - 0.05, RD - 0.05, 0))
            key(dad.arms["L"], "rotation_euler", at(0.46), (math.radians(35), 0, math.radians(-25)))
            key(dad.neck, "rotation_euler", at(0.46), (math.radians(6), 0, math.radians(-8)))
            C._bubble("gm_b_caught", (cx - 0.25, y0 - 0.7, 1.85), "!", at(0.52), "#e53935")
            C._bubble("gm_b_dad", (door_mid - 0.1, RD - 0.1, 2.25), "?", at(0.56), "#3949ab")
            _point("gm_dad_face", (door_mid - 0.5, RD - 1.0, 1.75), 45, (1.0, 0.9, 0.8), 0.4)
            wide = _cam(scene, (2.35, -0.1, 1.6), (2.3, 3.3, 0.62), 17, f0, at(0.5), 0.06, you.neck)
            close = _cam(
                scene, (cx + 1.25, y0 - 2.0, 1.15), (cx + 0.05, y0 - 0.74, 0.98), 32, at(0.5), f1, 0.12, you.neck, 2.8
            )
            _marker(scene, wide, f0)
            _marker(scene, close, at(0.5))
            scene.camera = wide
        else:  # no punishment: dad sits down and plays with you
            _door(-105)
            key(you.neck, "rotation_euler", f0, (math.radians(-4), 0, math.radians(-25)))
            dad = build_character("dad", DAD, (cx + 0.85, y0 - 0.85, 0.12), facing_deg=-20, hat=False)
            dad.sit(f0)
            for side, sign in (("L", 1), ("R", -1)):
                key(dad.arms[side], "rotation_euler", f0, (math.radians(60), 0, math.radians(18 * sign)))
            bean = W.spheres(
                "gm_beanbag", _m("gm_cushion_bean", "#ff7043", 0.9), [(cx + 0.85, y0 - 0.95, 0.18, 0.42, 0.42, 0.22)]
            )
            del bean
            pads = W.spheres(
                "gm_pads", _m("gm_dark_pad", "#1d1d24", 0.4), [(cx + 0.83, y0 - 0.5, 0.55, 0.09, 0.05, 0.04)]
            )
            pads.parent = None
            for k in range(3):
                _typing(you, f0 + k, f1, 5)
            C._bubble("gm_b_gg", (cx + 0.45, y0 - 0.75, 2.0), "GG", at(0.55), "#43a047")
            _point("gm_end_fill", (cx + 0.6, y0 - 2.0, 1.8), 30, (0.9, 0.85, 1.0), 0.6)
            cam = _cam(scene, (2.1, 0.2, 1.5), (cx + 0.45, y0 - 0.5, 0.85), 22, f0, f1, 0.14, you.neck, 4.0)
    if stage in ("hook", "sneak", "check", "light", "noise", "cable") and not built:
        pass
    if stage not in ("light", "check") and dad is None:
        pass
    L.everyone()
    scene.world = bpy.data.worlds.new("gm_night")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.01, 0.015, 0.035, 1)
    bg.inputs["Strength"].default_value = 1.0
    R.scans(scene)
    R.props(scene)
    if cam is not None:
        scene.camera = cam
    _box(
        "gm_led_ceiling",
        _m("gm_bulb_led_ceiling", "#b04dff", 0.4, emit=5.0),
        0.05,
        RW - 0.05,
        RD - 0.03,
        RD - 0.01,
        RH - 0.03,
        RH - 0.01,
    ).hide_render = not built
    L.polish(scene, bloom=0.8, vignette=0.18, saturation=1.1)
    scene.view_settings.exposure = 0.75 if stage in ("check", "cable") else 0.55
    set_interpolation  # noqa: B018 - kept for the stage animations that need linear keys
