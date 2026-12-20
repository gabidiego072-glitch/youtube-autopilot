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

from render_engines.cinematic.character import build_character
from render_engines.custom import look as L
from render_engines.custom import parts as P
from render_engines.custom import real as R
from render_engines.custom import worlds as W
from render_engines.custom.ramp import HERO_COLOURS, _camera

STAGES = ("caught",)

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
        WIN[0] - 1,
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
        "gm_roofs", _m("gm_dark_roofs", "#0a0f1c", 0.9), WIN[0] - 1, WIN[1] + 1, RD + 1.4, RD + 1.5, 0.0, WIN[2] + 0.18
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
    hx0, hx1 = DOOR[0] - 1.2, DOOR[1] + 1.2
    _box("gm_hall_floor", _m("ck_floor", "#b08560"), hx0, hx1, RD + 0.15, RD + 2.2, -0.1, 0.0)
    _box("gm_hall_wall", _m("gm_hall_wall", "#efd9b4", 0.9), hx0, hx1, RD + 2.2, RD + 2.35, 0.0, RH)
    _box("gm_hall_ceil", _m("gm_ceiling", "#e8e6e0"), hx0, hx1, RD + 0.15, RD + 2.35, RH, RH + 0.1)
    _box("gm_hall_side", _m("gm_hall_wall", "#efd9b4"), hx0 - 0.1, hx0, RD + 0.15, RD + 2.35, 0.0, RH)
    _box("gm_hall_frame", _m("gm_frame_pic", "#8d6e63"), DOOR[0] - 0.2, DOOR[0] + 0.5, RD + 2.18, RD + 2.2, 1.3, 1.8)
    _area("gm_hall_light", ((DOOR[0] + DOOR[1]) / 2, RD + 1.2, RH - 0.05), (0, 0, 0), 450, (1.0, 0.78, 0.5), 0.9)
    _point("gm_hall_bulb", ((DOOR[0] + DOOR[1]) / 2 + 0.4, RD + 1.4, RH - 0.25), 90, (1.0, 0.8, 0.55), 0.08)
    hinge = P._empty("gm_door_hinge", (DOOR[1] - 0.02, RD, 0.0))
    door = P._mesh_object(
        "gm_door",
        [(_m("gm_door_paint", "#f4efe6", 0.45), [((-(DOOR[1] - DOOR[0]) / 2, -0.025, 0.0), (DOOR[1] - DOOR[0] - 0.02, 0.045, DOOR[2] - 0.02))]),
         (_m("gm_door_panel", "#e9e2d6", 0.5), [((-(DOOR[1] - DOOR[0]) / 2, -0.052, z), (DOOR[1] - DOOR[0] - 0.24, 0.012, 0.75)) for z in (0.2, 1.15)]),
         (_m("gm_knob", "#c9a227", 0.25, metal=1.0), [((-(DOOR[1] - DOOR[0]) + 0.1, -0.08, 1.0), (0.05, 0.06, 0.05))])],
    )  # fmt: skip
    P._bevel(door, 0.01)
    door.parent = hinge
    hinge.rotation_euler = (0, 0, math.radians(-105))  # swung open into the hall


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
    for k, (hx, sgn) in enumerate(
        ((x0, 1),)
    ):  # (the right door was taken off for the build)  # the two doors, swung wide open
        hinge = P._empty(f"gm_wdoor_hinge{k}", (hx, y0, 0.0))
        d = P._mesh_object(
            f"gm_wdoor{k}",
            [(wood, [((sgn * (x1 - x0) / 4, -0.015, 0.03), ((x1 - x0) / 2 - 0.01, 0.03, hgt - 0.06))]),
             (_m("gm_mirror", "#bcd0e0", 0.03, metal=1.0), [((sgn * (x1 - x0) / 4, 0.003, 0.35), ((x1 - x0) / 2 - 0.2, 0.006, hgt - 0.75))]),
             (_m("gm_knob", "#c9a227", 0.25, metal=1.0), [((sgn * ((x1 - x0) / 2 - 0.07), -0.04, 1.0), (0.03, 0.03, 0.12))])],
        )  # fmt: skip
        P._bevel(d, 0.008)
        d.parent = hinge
        hinge.rotation_euler = (0, 0, math.radians(-sgn * (100 if sgn > 0 else 172)))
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
    _box("gm_rug", _m("hd_rug", "#7e57c2", 0.95), 0.7, 3.4, 1.4, 3.15, 0.0, 0.012)
    # shoes, a backpack with school books, a basketball, a cable to the wardrobe
    W.spheres("gm_ball", _m("gm_toy_ball", "#ef6c00", 0.6), [(3.55, 1.15, 0.12, 0.12, 0.12, 0.12)])
    W.spheres(
        "gm_sneakers",
        _m("gm_cloth_shoes", "#eceff1", 0.6),
        [(2.85, 1.55, 0.05, 0.05, 0.12, 0.05), (3.0, 1.6, 0.05, 0.05, 0.12, 0.05)],
    )
    P._mesh_object(
        "gm_backpack",
        [
            (_m("gm_cloth_bag", "#00897b", 0.8), [((3.35, 2.75, 0.0), (0.34, 0.2, 0.42))]),
            (_m("gm_book_math", "#e53935", 0.6), [((3.6, 2.6, 0.0), (0.24, 0.32, 0.04))]),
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


def build(spec: dict, ctx, scene, params: dict) -> None:
    f0, f1 = ctx.frame_start, ctx.frame_end
    _room()
    _hall()
    cx, y0 = _wardrobe()
    _bed()
    _floor_things()
    chair = _chair(cx, y0 - 0.72)
    chair.rotation_euler = (0, 0, math.radians(180 - 30))  # facing the screen, turned a little towards the door
    # you, on the gaming chair, playing, headset on
    you = build_character("hero", HERO_COLOURS, (cx, y0 - 0.74, 0.0), facing_deg=-30, hat=False, scale=0.78)
    you.sit(f0)
    s = 0.78
    you.root.location.z = 0.56 - you.SIT_HIPS * s
    for side, sign in (("L", 1), ("R", -1)):
        key(you.legs[side], "rotation_euler", f0, (math.radians(78), 0, math.radians(5 * sign)))
        key(you.arms[side], "rotation_euler", f0, (math.radians(62), 0, math.radians(14 * sign)))
    key(you.hips, "rotation_euler", f0, (math.radians(4), 0, 0))
    key(you.neck, "rotation_euler", f0, (math.radians(-6), 0, math.radians(-62)))  # eyes off the screen: the door!
    _headset(you)
    # your dad in the doorway, one hand still on the knob
    dad = build_character(
        "dad", DAD, ((DOOR[0] + DOOR[1]) / 2 - 0.05, RD - 0.05, 0.0), facing_deg=143, hat=False, scale=1.0
    )
    dad.set_yaw(f0, math.radians(143), turn_frames=0)
    key(dad.arms["L"], "rotation_euler", f0, (math.radians(35), 0, math.radians(-25)))
    key(dad.arms["R"], "rotation_euler", f0, (math.radians(8), 0, math.radians(8)))
    key(dad.neck, "rotation_euler", f0, (math.radians(6), 0, math.radians(-8)))
    # the light from the hall falls on him, and the screen glow catches his face
    _area("gm_dad_key", (DOOR[0] - 0.6, RD - 1.4, 1.9), (55, 0, -150), 40, (0.6, 0.8, 1.0), 0.8)
    _area("gm_door_spill", ((DOOR[0] + DOOR[1]) / 2, RD + 0.4, 2.0), (-35, 0, 0), 120, (1.0, 0.78, 0.5), 0.7)
    # a controller, a bag of crisps and a can on the rug
    P._mesh_object("gm_pad", [(_m("gm_dark_pad", "#1d1d24", 0.4), [((2.3, 1.35, 0.0), (0.22, 0.12, 0.05))]),
                              (_m("gm_bulb_pad", "#27e1ff", 0.4, emit=5.0), [((2.3, 1.29, 0.04), (0.05, 0.005, 0.01))])])  # fmt: skip
    W.cones("gm_can", _m("gm_can_drink", "#e53935", 0.25), [(2.05, 1.05, 0.0, 0.035, 0.035, 0.12)], 16)
    _point("gm_dad_face", ((DOOR[0] + DOOR[1]) / 2 - 0.5, RD - 1.0, 1.75), 45, (1.0, 0.9, 0.8), 0.4)
    _box(
        "gm_led_ceiling",
        _m("gm_bulb_led_ceiling", "#b04dff", 0.4, emit=5.0),
        0.05,
        RW - 0.05,
        RD - 0.03,
        RD - 0.01,
        RH - 0.03,
        RH - 0.01,
    )
    L.everyone()
    scene.world = bpy.data.worlds.new("gm_night")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.01, 0.015, 0.035, 1)
    bg.inputs["Strength"].default_value = 1.0
    R.scans(scene)
    R.props(scene)
    cam = _camera(scene, (2.35, -0.1, 1.6), (2.3, 3.3, 0.62), 17, f0, f1, 0.06)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = you.neck
    cam.data.dof.aperture_fstop = 4.0
    L.polish(scene, bloom=0.8, vignette=0.18, saturation=1.1)
    scene.view_settings.exposure = 0.45


def key(ob, path, frame, value):
    from render_engines.core.blender.animation import key as _key

    _key(ob, path, frame, value)
