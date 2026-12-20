# ruff: noqa: E501
"""'¿Qué pasaría si entraras EXCAVANDO en un museo… de noche?' (Dec 20, idea of the owner: a hide-out story, obstacle
-> solution until you are caught; the story is our own, nothing is stolen: you bring BACK the tooth the T-rex is
missing). One cut-open world, like an ant farm: your bedroom on the left, the street with its water main under it,
and the museum hall on the right (fossil sandpit, lasers, a camera between two columns, a motion sensor, a gallery of
statues, the T-rex at the end). Every stage shows exactly what its line says, and the world stays the same between
stages (the tunnel you dug is still there, the spade lies where you left it).
  hook: the T-rex in the dark museum, a tooth missing; you at your window with that very tooth
  dig: the rug comes off, you dig down and along under the street
  pipe: a water main blocks the way: clang! you dig down and pass under it
  sand: you dig up and pop out in the museum's fossil sandpit (no door, no window: their alarms stay quiet)
  lasers: you throw sand into the air, the beams show, you crouch under them
  camera: a camera sweeps the hall; you wait behind one column, then dash to the next
  sensor: the motion sensor; you go slower than a snail (the snail overtakes you)
  guard: the guard's torch; you stand on an empty plinth, still as a statue
  caught: you put the tooth back; every light comes on
  ending: the guard shakes your hand: thank you!
params: stage (one of STAGES).
"""

from __future__ import annotations

import math

import bpy
from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key, set_interpolation
from render_engines.custom import finish as F
from render_engines.custom import hideout as H
from render_engines.custom import look as L
from render_engines.custom import parts as P
from render_engines.custom import real as R
from render_engines.custom import santa as S
from render_engines.custom import worlds as W
from render_engines.custom.gaming import _area, _point
from render_engines.custom.ramp import _camera

STAGES = ("hook", "dig", "pipe", "sand", "lasers", "camera", "sensor", "guard", "caught", "ending")

TOP = -0.25  # where the soil starts under floors and street
CAV_Y = (0.2, 1.0)  # the tunnel's depth behind the cut (y)
FRONT = (-0.1, 0.2)  # the slice of soil in front of the tunnel
TUN = (-1.9, -0.45)  # tunnel floor and roof
HOUSE = (-5.0, 0.0, 3.6, 2.6)  # your bedroom: x0, x1, depth, height
WIN = (1.1, 2.5, 0.9, 2.0)  # the window in the street-side wall: y0, y1, z0, z1
SHAFT = (-1.7, -0.9)  # the hole under your rug (x)
PIPE = (4.0, -1.15, 0.4)  # the water main under the street: x, z of its axis, radius (it runs along y)
A_END = 3.5  # the first stretch of tunnel stops at the pipe
DIP = (3.0, 5.0, -3.05)  # the dip under the pipe: x0, x1, floor
B = (4.85, 10.5)  # the second stretch, under the museum
EXIT = (9.7, 10.5)  # up through the sandpit (x)
SAND = (9.1, 11.3, 1.7, 0.2)  # the fossil sandpit: x0, x1, depth (y1), sand top
MUSEUM = (8.0, 29.0, 7.0, 5.5)  # the hall: x0, x1, back wall (y), height
COLS = (15.0, 16.8)  # two columns (x), at y COL_Y
COL_Y = 1.95
BEAMS = ((12.3, 1.12), (12.9, 1.42), (13.5, 1.12))  # the laser beams: x, height (they run along y)
SECCAM = (15.9, MUSEUM[2] - 0.12, 3.9)  # the security camera on the back wall
SENSOR = (18.2, MUSEUM[2] - 0.05, 2.3)
PLINTHS = (19.5, 20.6, 21.7)  # the statues' plinths; the middle one is empty
PLINTH_H = 0.5
REX = (22.6, 28.6, 1.0, 4.6, 0.3)  # the T-rex's platform: x0, x1, y0, y1, height
TEETH_X = (23.06, 23.17, 23.28, 23.39, 23.5, 23.61)
GAP = 1  # the missing tooth (near side)
REX_Y, TOOTH_Z = 2.4, 1.62  # skull's middle (y); tips of the upper teeth
GUARD = {"body": "#2f3e66", "accent": "#22304f", "hair": "#3b2a20", "legs": "#263252", "boots": "#151515"}
STONE = {
    "body": "#c9c4bb",
    "accent": "#bdb8ae",
    "hair": "#c9c4bb",
    "legs": "#c9c4bb",
    "boots": "#b5b0a6",
    "skin": "#c9c4bb",
}
KID_SCALE = 0.78


def _m(name, colour, rough=0.6, emit=0.0, metal=0.0):
    return P.mat(name, colour, rough, emit=emit, metal=metal)


_box = H._box  # a box with its origin at the middle of its base (it scales in place)


def _slab(name, mat, x0, x1, y0, y1, z0, z1, hole=None, front=False):
    """A slab, optionally with a hole (hx0, hx1) through it over the tunnel's depth (CAV_Y)."""
    if hole is None:
        return P._mesh_object(name, [(mat, [(((x0 + x1) / 2, (y0 + y1) / 2, z0), (x1 - x0, y1 - y0, z1 - z0))])])
    hx0, hx1 = hole
    ya, yb = (y0 - 0.01 if front else CAV_Y[0]), CAV_Y[1]
    boxes = [((x0 + hx0) / 2, x0, hx0, y0, y1), ((hx1 + x1) / 2, hx1, x1, y0, y1),
             ((hx0 + hx1) / 2, hx0, hx1, y0, ya), ((hx0 + hx1) / 2, hx0, hx1, yb, y1)]  # fmt: skip
    return P._mesh_object(
        name,
        [
            (
                mat,
                [
                    ((cx, (a + b) / 2, z0), (r - le, b - a, z1 - z0))
                    for cx, le, r, a, b in boxes
                    if r - le > 1e-3 and b - a > 1e-3
                ],
            )
        ],
    )


def _glow(name, colour, strength, alpha=1.0):
    """An emissive material (lasers, LEDs, the camera's view); alpha < 1 lets you see through it."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*_rgb(colour), 1)
    em.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if alpha < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def _rgb(hexs):
    from render_engines.core.blender.materials import hex_to_linear

    return tuple(hex_to_linear(hexs))[:3]


def _strength(mat, frame, value):
    em = next(n for n in mat.node_tree.nodes if n.type == "EMISSION")
    em.inputs["Strength"].default_value = value
    em.inputs["Strength"].keyframe_insert("default_value", frame=frame)


def _show(ob, frame, shown):
    """Hidden before/after a frame (keyed visibility)."""
    for f, hide in ((frame - 1, shown), (frame, not shown)):
        key(ob, "hide_render", max(1, f), hide)
        key(ob, "hide_viewport", max(1, f), hide)


# ---------------------------------------------------------------- the cut: your house, the street, the ground


def _openings(stage):
    """(dug before this shot, dug during it) as rectangles (x0, x1, z0, z1) of the cut."""
    t0, t1 = TUN
    shaft, a = (SHAFT[0], SHAFT[1], t0, TOP), (SHAFT[1], A_END, t0, t1)
    down, under, up = (
        (DIP[0], DIP[0] + 0.6, DIP[2], t0),
        (DIP[0] + 0.6, DIP[1], DIP[2], t0),
        (B[0], B[0] + 0.95, t0, t1),
    )
    rest = (B[0] + 0.95, B[1], t0, t1)
    exit_soil, exit_sand = (EXIT[0], EXIT[1], t1 - 0.01, TOP), (EXIT[0], EXIT[1], TOP, SAND[3])
    if stage == "hook":
        return [], []
    if stage == "dig":
        return [], [shaft, a]
    if stage == "pipe":
        return [shaft, a], [down, under, up]
    if stage == "sand":
        return [shaft, a, down, under, up, rest, (EXIT[0], EXIT[1], t0, t1)], [exit_soil, exit_sand]
    return [shaft, a, down, under, up, rest, exit_soil, exit_sand], []


def _ground(stage, at):
    soil = F.tex_mat("hd_soil", "#86593a", "#5c3b22", scale=2.6, rough=0.95, bump=0.5)
    deep = F.tex_mat("hd_soil_deep", "#6b4529", "#4b301c", scale=2.0, rough=0.95, bump=0.4)
    back = F.tex_mat("hd_soil_back", "#7a5132", "#563720", scale=3.5, rough=1.0, bump=0.6)
    xl, xr = -9.0, 33.0
    dug, digging = _openings(stage)
    under = [o for o in dug + digging if o[2] < TOP - 0.005]  # the parts below the floors and the street
    clip = [(a, b, c, min(d, TOP)) for a, b, c, d in under]
    front = H._minus((xl, xr, -7.0, TOP), clip)
    P._mesh_object(
        "hd_front",
        [(soil, [(((a + b) / 2, sum(FRONT) / 2, c), (b - a, FRONT[1] - FRONT[0], d - c)) for a, b, c, d in front])],
    )
    P._mesh_object("hd_back", [(deep, [(((xl + xr) / 2, 3.1, -7.0), (xr - xl, 3.8, 7.0 + TOP))]),
                               (back, [(((a + b) / 2, sum(CAV_Y) / 2, c), (b - a, CAV_Y[1] - CAV_Y[0] + 0.02, d - c)) for a, b, c, d in H._minus((xl, xr, -7.0, TOP), clip)]
                                + [(((xl + xr) / 2, CAV_Y[1] + 0.05, -7.0), (xr - xl, 0.1, 7.0 + TOP))])])  # fmt: skip
    # the water main (along y, in the cut) and two cables just under the asphalt
    pipe = W.cones(
        "mu_pipe_steel", _m("mu_pipe_steel", "#2f5372", 0.45, metal=0.8), [(0, 0, 0, PIPE[2], PIPE[2], 7.0)], 32
    )
    pipe.rotation_euler = (math.radians(-90), 0, 0)
    pipe.location = (PIPE[0], FRONT[0] - 0.02, PIPE[1])
    rim = W.cones(
        "mu_pipe_rim_steel",
        _m("mu_pipe_rim_steel", "#3d6a90", 0.35, metal=0.6),
        [(0, 0, 0, PIPE[2] + 0.04, PIPE[2] + 0.04, 0.12)],
        32,
    )
    rim.rotation_euler, rim.location = (math.radians(-90), 0, 0), (PIPE[0], FRONT[0] - 0.04, PIPE[1])
    hole = W.spheres(
        "mu_pipe_hole", _m("mu_pipe_hole", "#0d1a26", 0.9), [(0, 0, 0, PIPE[2] - 0.06, 0.01, PIPE[2] - 0.06)], 3
    )
    hole.location = (PIPE[0], FRONT[0] - 0.17, PIPE[1])
    cables = W.cones(
        "mu_cables", _m("mu_cable_rubber", "#e0a020", 0.5), [(x, 0, 0, 0.035, 0.035, 7.0) for x in (2.25, 2.4)], 12
    )
    cables.rotation_euler, cables.location = (math.radians(-90), 0, 0), (0, FRONT[0] - 0.02, -0.36)
    stone = F.tex_mat("hd_stone", "#a49d94", "#7d766e", scale=9.0, rough=0.8, bump=0.6)
    W.spheres("hd_stones", stone, [(x, FRONT[0] - 0.005, z, r, 0.05, r * 0.7) for x, z, r in
                                   ((-3.6, -2.4, 0.14), (1.6, -2.7, 0.1), (6.4, -3.3, 0.16), (7.6, -1.0, 0.08),
                                    (12.4, -2.6, 0.18), (14.8, -1.3, 0.11), (-6.5, -1.2, 0.12), (2.3, -3.9, 0.13))])  # fmt: skip
    # a fossil shell and a bone in the soil face, for the curious
    W.spheres(
        "mu_fossil_bone",
        _m("mu_fossil_bone", "#e9dcc0", 0.7),
        [
            (13.6, FRONT[0] - 0.01, -3.0, 0.22, 0.04, 0.05),
            (13.4, FRONT[0] - 0.01, -3.0, 0.06, 0.05, 0.07),
            (13.8, FRONT[0] - 0.01, -3.0, 0.06, 0.05, 0.07),
        ],
    )
    lamp = bpy.data.objects.new("hd_tlight", bpy.data.lights.new("hd_tlight", "AREA"))
    lamp.data.energy, lamp.data.size, lamp.location = 260, 16.0, (4.5, -1.4, -1.6)
    lamp.data.color = (1.0, 0.86, 0.68)
    lamp.rotation_euler = (math.radians(90), 0, 0)
    lamp.visible_camera = False
    bpy.context.scene.collection.objects.link(lamp)
    # props in the tunnel (wooden frames, each with a bulb) wherever it is dug by now
    beam = F.tex_mat("hd_prop", "#c08a52", "#9c6a3a", scale=10.0, rough=0.6, bump=0.15, kind="wave")
    t0, t1 = TUN
    open_x = [(a, b) for a, b, c, d in dug if d >= t1 - 0.02 and c <= t0 + 0.02]
    for k, x in enumerate((0.9, 2.5, 6.4, 8.4)):
        if any(a + 0.4 < x < b - 0.4 for a, b in open_x):
            P._mesh_object(f"hd_frame{k}", [(beam, [((x - 0.42, 0.95, t0), (0.09, 0.09, t1 - t0)), ((x + 0.42, 0.95, t0), (0.09, 0.09, t1 - t0)),
                                                   ((x, 0.95, t1 - 0.09), (0.95, 0.1, 0.09))])])  # fmt: skip
            _point(f"hd_bulb{k}", (x, 0.55, t1 - 0.25), 45, (1.0, 0.8, 0.55))
            W.spheres(f"hd_bulbg{k}", _m("hd_bulb", "#ffd98a", 0.3, emit=6.0), [(x, 0.9, t1 - 0.2, 0.05, 0.05, 0.07)])
    for k, (x0, x1, z0, z1) in enumerate(digging):  # what you dig in this shot vanishes block by block
        vertical = (z1 - z0) > (x1 - x0)
        upward = stage == "sand"
        n = max(1, round((z1 - z0 if vertical else x1 - x0) / 0.5))
        span = _dig_span(stage, k, len(digging))
        mat = bpy.data.materials["mu_sand"] if z0 >= TOP - 0.01 else soil
        for j in range(n):
            if vertical and not upward:
                a, b, c, d = x0, x1, z1 - (z1 - z0) * (j + 1) / n, z1 - (z1 - z0) * j / n
            elif vertical:
                a, b, c, d = x0, x1, z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
            else:
                a, b, c, d = x0 + (x1 - x0) * j / n, x0 + (x1 - x0) * (j + 1) / n, z0, z1
            ob = _box(
                f"hd_dig{k}_{j}", mat, a, b + 0.005, FRONT[0], CAV_Y[1] if z0 >= TOP - 0.01 else FRONT[1], c, d + 0.005
            )
            f = at(span[0] + (span[1] - span[0]) * j / n)
            key(ob, "scale", f, (1, 1, 1))
            key(ob, "scale", f + 3, (1, 1, 0.001) if vertical else (0.001, 1, 1))
            clods = W.spheres(
                f"hd_clods{k}_{j}", mat, [(0.1 * i - 0.15, 0.0, 0.07 * (i % 2), 0.055, 0.055, 0.045) for i in range(4)]
            )
            mid = Vector(((a + b) / 2, 0.86, (c + d) / 2))
            key(clods, "scale", f - 1, (0.001,) * 3)
            key(clods, "scale", f + 1, (1, 1, 1))
            key(clods, "location", f, tuple(mid))
            fall = Vector((-0.5 if not vertical else -0.15, 0, 0.25))
            key(clods, "location", f + 5, tuple(mid + fall))
            key(
                clods,
                "location",
                f + 10,
                (mid.x + 2 * fall.x, 0.86, max(c, TUN[0]) + 0.04 if not upward else TUN[0] + 0.04),
            )
            key(clods, "scale", f + 10, (1, 1, 1))
            key(clods, "scale", f + 13, (0.001,) * 3)
    return dug + digging


def _dig_span(stage, k, n):
    """Shares of the shot when opening k of n (dug in this shot) goes."""
    spans = {
        "dig": ((0.1, 0.34), (0.36, 0.92)),
        "pipe": ((0.24, 0.42), (0.46, 0.66), (0.72, 0.92)),
        "sand": ((0.04, 0.24), (0.24, 0.36)),
    }[stage]
    return spans[min(k, len(spans) - 1)]


def _house(stage):
    x0, x1, dp, h = HOUSE
    wall = _m("ck_wall_k", "#9ec1e6", 0.85)
    floor = _m("ck_floor", "#b08560", 0.5)
    white = _m("ck_cut", "#efece6", 0.8)
    hole = SHAFT if stage != "hook" else None
    _slab("mu_house_slab", white, x0 - 0.15, x1 + 0.15, FRONT[0], dp + 0.15, TOP, -0.03, hole)
    _slab("mu_house_floor", floor, x0, x1, FRONT[0], dp, -0.03, 0.0, hole)
    _box("mu_house_back", wall, x0 - 0.15, x1 + 0.15, dp, dp + 0.15, 0.0, h)
    _box("mu_house_left", wall, x0 - 0.15, x0, FRONT[0], dp, 0.0, h)
    y0, y1, z0, z1 = WIN
    parts = [(FRONT[0], y0, 0.0, h), (y1, dp, 0.0, h), (y0, y1, 0.0, z0), (y0, y1, z1, h)]
    P._mesh_object(
        "mu_house_right", [(wall, [((x1 + 0.075, (a + b) / 2, c), (0.15, b - a, d - c)) for a, b, c, d in parts])]
    )
    _box("mu_house_ceil", white, x0 - 0.15, x1 + 0.15, FRONT[0], dp + 0.15, h, h + 0.15)
    roof = P._mesh_object(
        "mu_roof_tiles",
        [(_m("mu_roof", "#8d3b2f", 0.8), [(((x0 + x1) / 2, dp / 2, h + 0.15), (x1 - x0 + 0.8, dp + 0.4, 0.25))])],
    )
    del roof
    frame = _m("mu_winframe_wood", "#f4f1ea", 0.5)
    P._mesh_object("mu_winframe", [(frame, [((x1 - 0.02, (y0 + y1) / 2, z0 - 0.05), (0.2, y1 - y0 + 0.1, 0.05)), ((x1 - 0.02, (y0 + y1) / 2, z1), (0.2, y1 - y0 + 0.1, 0.05)),
                                            ((x1 - 0.02, (y0 + y1) / 2, z0), (0.06, 0.05, z1 - z0))])])  # fmt: skip
    # bed, bedside lamp, a shelf with your dinosaur books, a poster-sized drawing of a T-rex
    _box(
        "mu_bed_frame_wood", _m("mu_bed_frame_wood", "#8d6e63", 0.6), x0 + 0.1, x0 + 2.1, dp - 2.0, dp - 0.05, 0.0, 0.4
    )
    _box("mu_bed_cushion", _m("mu_bed_cushion", "#5c8fd6", 0.9), x0 + 0.12, x0 + 2.08, dp - 1.98, dp - 0.07, 0.4, 0.58)
    W.spheres(
        "mu_pillow_cushion", _m("mu_pillow_cushion", "#ffffff", 0.9), [(x0 + 1.1, dp - 0.35, 0.66, 0.42, 0.18, 0.09)]
    )
    _box(
        "mu_nightstand_wood",
        _m("mu_bed_frame_wood", "#8d6e63", 0.6),
        x0 + 2.25,
        x0 + 2.75,
        dp - 0.55,
        dp - 0.05,
        0.0,
        0.55,
    )
    W.spheres(
        "mu_lamp_shade", _m("mu_lamp_shade", "#ffe0a8", 0.5, emit=3.0), [(x0 + 2.5, dp - 0.3, 0.75, 0.13, 0.13, 0.11)]
    )
    _point("mu_bedside", (x0 + 2.5, dp - 0.6, 1.0), 35, (1.0, 0.72, 0.45), 0.2)
    _box("mu_shelf_wood", _m("mu_bed_frame_wood", "#8d6e63", 0.6), x0 + 2.9, x0 + 4.2, dp - 0.3, dp - 0.02, 1.45, 1.49)
    books = [("#e53935", 0.06), ("#43a047", 0.05), ("#fdd835", 0.07), ("#1e88e5", 0.05), ("#8e24aa", 0.06)]
    x = x0 + 3.0
    for k, (c, w) in enumerate(books):
        _box(
            f"mu_book{k}_paper",
            _m(f"mu_book{k}_paper", c, 0.7),
            x,
            x + w,
            dp - 0.27,
            dp - 0.05,
            1.49,
            1.49 + 0.22 + 0.02 * (k % 2),
        )
        x += w + 0.01
    W.spheres(
        "mu_toy_dino",
        _m("mu_toy_dino", "#66bb6a", 0.6),
        [
            (x0 + 3.85, dp - 0.16, 1.58, 0.1, 0.05, 0.07),
            (x0 + 3.97, dp - 0.16, 1.68, 0.05, 0.04, 0.06),
            (x0 + 3.72, dp - 0.16, 1.56, 0.08, 0.025, 0.025),
        ],
    )
    _rug(stage)


def _rug(stage):
    rug = _box(
        "hd_rug",
        F.tex_mat("hd_rug", "#c0392b", "#9b2a20", scale=40.0, rough=0.95, bump=0.2),
        SHAFT[0] - 0.3,
        SHAFT[1] + 0.3,
        0.05,
        1.15,
        0.0,
        0.02,
    )
    if stage != "hook":  # pulled aside (dig: during the shot)
        aside = (SHAFT[0] - 1.65, 0.6, 0.0)
        rug.location = aside
        return rug, aside
    return rug, None


def _street():
    asphalt = F.tex_mat("mu_asphalt", "#3c3f45", "#2c2e33", scale=30.0, rough=0.9, bump=0.3)
    kerb = F.tex_mat("mu_kerb_stone", "#b9b4ab", "#a19c93", scale=12.0, rough=0.85, bump=0.3)
    _box("mu_road", asphalt, 1.7, 6.6, FRONT[0], 60.0, TOP, 0.0)
    _box("mu_walk_l", kerb, HOUSE[1] + 0.15, 1.7, FRONT[0], 60.0, TOP, 0.12)
    _box("mu_walk_r", kerb, 6.6, MUSEUM[0] - 0.25, FRONT[0], 60.0, TOP, 0.12)
    _box("mu_lines_paint", _m("mu_lines_paint", "#f2f2f2", 0.6), 4.1, 4.2, 0.5, 60.0, 0.0, 0.004)
    _box("mu_lawn_far", _m("mu_lawn_far", "#2f4a2c", 0.9), -40.0, HOUSE[1] + 0.15, HOUSE[2] + 0.15, 60.0, TOP, 0.0)
    _box("mu_lawn_far2", _m("mu_lawn_far", "#2f4a2c", 0.9), MUSEUM[0] - 0.25, 60.0, MUSEUM[2] + 0.25, 60.0, TOP, 0.0)
    steel = _m("mu_lamppost_steel", "#3a3f47", 0.4, metal=0.8)
    W.cones("mu_lamppost_steel", steel, [(1.05, 2.6, 0.12, 0.06, 0.045, 4.2)], 16)
    _box("mu_lamparm_steel", steel, 1.05, 1.8, 2.57, 2.63, 4.25, 4.3)
    W.spheres(
        "mu_streetlamp_bulb", _m("mu_streetlamp_bulb", "#ffe3a3", 0.3, emit=12.0), [(1.75, 2.6, 4.18, 0.12, 0.12, 0.08)]
    )
    _point("mu_streetlamp", (1.75, 2.6, 4.05), 260, (1.0, 0.78, 0.5), 0.15)
    # a parked car across the street, far back (under the lamp's light)
    body = _m("mu_car_paint", "#c62828", 0.3, metal=0.4)
    P._mesh_object("mu_car", [(body, [((5.6, 9.0, 0.25), (1.7, 3.9, 0.6)), ((5.6, 9.2, 0.85), (1.5, 2.0, 0.45))])])
    W.cones(
        "mu_car_wheels",
        _m("mu_tyre_rubber", "#151515", 0.8),
        [(5.6 + sx * 0.86, 9.0 + sy * 1.3, 0.0, 0.3, 0.3, 0.2) for sx in (-1, 1) for sy in (-1, 1)],
        16,
    )


def _museum():
    x0, x1, dp, h = MUSEUM
    floor = F.tex_mat("mu_floor_marble", "#b9b2a6", "#a39b8e", scale=3.0, rough=0.35, bump=0.05)
    wall = _m("ck_wall_l", "#3c5560", 0.85)
    white = _m("ck_cut", "#efece6", 0.8)
    sand = F.tex_mat("mu_sand", "#e8c98a", "#d1ac66", scale=14.0, rough=0.95, bump=0.5)
    del sand
    sx0, sx1, sdp, stop = SAND
    _slab("mu_slab", white, x0 - 0.25, sx0, FRONT[0], dp + 0.25, TOP, -0.03)
    _slab("mu_slab2", white, sx1, x1 + 0.25, FRONT[0], dp + 0.25, TOP, -0.03)
    _slab("mu_slab3", white, sx0, sx1, sdp, dp + 0.25, TOP, -0.03)
    _slab("mu_floor_marble", floor, x0, sx0, FRONT[0], dp, -0.03, 0.0)
    _slab("mu_floor_marble2", floor, sx1, x1, FRONT[0], dp, -0.03, 0.0)
    _slab("mu_floor_marble3", floor, sx0, sx1, sdp, dp, -0.03, 0.0)
    _box("mu_backwall", wall, x0 - 0.25, x1 + 0.25, dp, dp + 0.25, 0.0, h)
    _box("mu_rightwall", wall, x1, x1 + 0.25, FRONT[0], dp, 0.0, h)
    # the street side: big wooden doors and two tall windows, each with a little red alarm light
    parts = [
        (FRONT[0], 1.2, 0.0, h),
        (1.2, 3.0, 2.9, h),
        (3.0, 4.2, 0.0, 1.0),
        (3.0, 4.2, 3.6, h),
        (4.2, 5.0, 0.0, h),
        (5.0, 6.2, 0.0, 1.0),
        (5.0, 6.2, 3.6, h),
        (6.2, dp + 0.25, 0.0, h),
    ]
    P._mesh_object(
        "mu_leftwall", [(wall, [((x0 - 0.125, (a + b) / 2, c), (0.25, b - a, d - c)) for a, b, c, d in parts])]
    )
    P._mesh_object(
        "mu_door_wood",
        [
            (
                _m("mu_door_wood", "#6d4426", 0.55),
                [((x0 - 0.1, 1.65, 0.0), (0.12, 0.88, 2.9)), ((x0 - 0.1, 2.55, 0.0), (0.12, 0.88, 2.9))],
            )
        ],
    )
    for k, yy in enumerate((3.6, 5.6)):
        _box(
            f"mu_window{k}_glass",
            _glow(f"mu_window{k}_glass", "#20304a", 0.6),
            x0 - 0.13,
            x0 - 0.09,
            yy - 0.6,
            yy + 0.6,
            1.0,
            3.6,
        )
    leds = [(x0 + 0.03, 2.1, 3.05), (x0 + 0.03, 3.6, 3.75), (x0 + 0.03, 5.6, 3.75)]
    W.spheres(
        "mu_alarm_bulb", _glow("mu_alarm_bulb", "#ff2020", 9.0), [(x, y, z, 0.05, 0.05, 0.05) for x, y, z in leds]
    )
    _box("mu_ceiling", white, x0 - 0.25, x1 + 0.25, FRONT[0], dp + 0.25, h, h + 0.2)
    # outside: a classical front (columns and a pediment) on the street side
    marble = _m("mu_column_marble", "#e9e4da", 0.5)
    W.cones("mu_portico_marble", marble, [(x0 - 0.55, y, 0.12, 0.2, 0.18, h - 0.12) for y in (0.7, 3.0, 4.6, 6.6)], 20)
    _box("mu_pediment_marble", marble, x0 - 0.9, x0 + 0.1, FRONT[0], dp + 0.25, h, h + 0.6)
    roof = P._mesh_object(
        "mu_museum_roof",
        [(_m("mu_museum_roof", "#5d6a70", 0.7), [(((x0 + x1) / 2, dp / 2, h + 0.2), (x1 - x0 + 1.2, dp + 0.6, 0.35))])],
    )
    del roof
    # inside: the columns, paintings, the fossil sandpit, plinths and statues' places, the T-rex's platform
    W.cones("mu_column_marble", marble, [(x, COL_Y, 0.0, 0.32, 0.29, h) for x in COLS], 32)
    W.cones("mu_column_base_marble", marble, [(x, COL_Y, 0.0, 0.42, 0.42, 0.22) for x in COLS], 32)
    for k, (x, c) in enumerate(((10.4, "#b5651d"), (13.0, "#2e7d32"), (18.4, "#1565c0"))):
        if abs(x - SENSOR[0]) < 0.8:
            x += 1.3
        _box(
            f"mu_painting{k}_frame",
            _m("mu_painting_frame", "#b8860b", 0.4, metal=0.7),
            x - 0.6,
            x + 0.6,
            dp - 0.06,
            dp,
            1.5,
            2.9,
        )
        _box(f"mu_painting{k}_art", _m(f"mu_painting{k}_art", c, 0.8), x - 0.5, x + 0.5, dp - 0.08, dp - 0.06, 1.6, 2.8)
    border = F.tex_mat("mu_border_wood", "#a0703f", "#7d5530", scale=10.0, rough=0.6, bump=0.15, kind="wave")
    P._mesh_object("mu_sandpit_wood", [(border, [((sx0 - 0.06, (FRONT[0] + sdp) / 2, -0.03), (0.12, sdp - FRONT[0], 0.32)), ((sx1 + 0.06, (FRONT[0] + sdp) / 2, -0.03), (0.12, sdp - FRONT[0], 0.32)),
                                                 (((sx0 + sx1) / 2, sdp + 0.06, -0.03), (sx1 - sx0 + 0.24, 0.12, 0.32))])])  # fmt: skip
    W.spheres(
        "mu_sand_bones",
        _m("mu_fossil_bone", "#e9dcc0", 0.7),
        [
            (10.95, 1.35, stop, 0.2, 0.05, 0.04),
            (9.45, 1.4, stop, 0.05, 0.16, 0.035),
            (10.7, 0.3, stop, 0.04, 0.04, 0.03),
            (9.25, 0.45, stop + 0.01, 0.11, 0.035, 0.03),
        ],
    )
    W.cones("mu_brush_wood", _m("mu_brush_wood", "#c49a6c", 0.6), [(9.4, 1.0, stop, 0.012, 0.012, 0.05)], 8)
    plinth = _m("mu_plinth_marble", "#dcd6cb", 0.45)
    for k, x in enumerate(PLINTHS):
        _box(f"mu_plinth{k}_marble", plinth, x - 0.36, x + 0.36, 1.05, 1.75, 0.0, PLINTH_H)
    rx0, rx1, ry0, ry1, rz = REX
    _box(
        "mu_rex_plinth_stone",
        F.tex_mat("mu_rex_plinth_stone", "#6d6a66", "#5a5753", scale=6.0, rough=0.7, bump=0.2),
        rx0,
        rx1,
        ry0,
        ry1,
        0.0,
        rz,
    )
    # the motion sensor and the laser posts
    W.spheres(
        "mu_sensor_case", _m("mu_sensor_case", "#f5f5f5", 0.4), [(SENSOR[0], SENSOR[1], SENSOR[2], 0.13, 0.08, 0.1)]
    )
    posts = _m("mu_laserpost_steel", "#2b2f36", 0.35, metal=0.8)
    for k, (x, _z) in enumerate(BEAMS):
        _box(f"mu_laserpost{k}_steel", posts, x - 0.05, x + 0.05, 3.5, 3.6, 0.0, 1.6)
    # night light: a little blue through the windows, an exhibit light on the T-rex
    _area("mu_night", ((x0 + x1) / 2, dp / 2, h - 0.1), (0, 0, 0), 220, (0.45, 0.55, 1.0), 20.0, dp)
    spot = bpy.data.objects.new("mu_rexspot", bpy.data.lights.new("mu_rexspot", "SPOT"))
    spot.data.energy, spot.data.color, spot.data.spot_size, spot.data.spot_blend = (
        600,
        (1.0, 0.85, 0.65),
        math.radians(50),
        0.6,
    )
    spot.location = (25.0, 1.2, h - 0.2)
    spot.rotation_euler = (math.radians(30), 0, 0)
    bpy.context.scene.collection.objects.link(spot)


def _sand(stage, at):
    """The sand in the pit, cut open in front like the ground, with your way up through it."""
    sand = bpy.data.materials["mu_sand"]
    sx0, sx1, sdp, stop = SAND
    hole = stage not in ("hook", "dig", "pipe")
    _slab("mu_sandfill", sand, sx0, sx1, FRONT[0], sdp, TOP, stop, EXIT if hole else None, front=True)
    if hole:  # a little rim of thrown-out sand round the hole
        W.spheres(
            "mu_sand_heap",
            sand,
            [(EXIT[0] - 0.2, 0.6, stop, 0.25, 0.4, 0.07), (EXIT[1] + 0.25, 0.55, stop, 0.3, 0.45, 0.09)],
        )


def _spade_left():
    """Your spade, left lying in the tunnel under the sandpit (museum stages)."""
    wood = bpy.data.materials.get("fx_handle") or F.tex_mat(
        "fx_handle", "#9c6b3f", "#7a5030", scale=14.0, rough=0.6, bump=0.1, kind="wave"
    )
    handle = W.cones("mu_spade_handle", wood, [(0, 0, 0, 0.022, 0.022, 0.75)], 10)
    handle.rotation_euler, handle.location = (0, math.radians(80), 0), (EXIT[0] - 0.95, 0.55, TUN[0] + 0.03)
    blade = P._mesh_object(
        "mu_spade_blade",
        [(P.mat("fx_steel", "#9aa4ad", 0.3, metal=1.0), [((EXIT[0] - 0.12, 0.55, TUN[0]), (0.24, 0.2, 0.03))])],
    )
    del blade


# ---------------------------------------------------------------- the exhibits that act


def _rex():
    """The T-rex skeleton, head down towards you, one upper tooth missing on the near side. Returns the gap's
    tooth (hidden until you put it back)."""
    bone = _m("mu_rex_bone", "#e6d7b8", 0.65)
    dark = _m("mu_rex_hole", "#2a2118", 0.9)
    y = REX_Y
    W.spheres(
        "mu_rex_skull",
        bone,
        [(23.65, y, 1.88, 0.5, 0.2, 0.23), (23.25, y, 1.8, 0.3, 0.15, 0.15), (24.0, y, 1.98, 0.22, 0.22, 0.22)],
    )
    W.spheres("mu_rex_jaw", bone, [(23.6, y, 1.5, 0.48, 0.16, 0.08)])
    W.spheres(
        "mu_rex_hole",
        dark,
        [
            (23.88, y - 0.19, 2.0, 0.075, 0.03, 0.06),
            (24.12, y - 0.2, 1.9, 0.07, 0.03, 0.1),
            (23.13, y - 0.12, 1.86, 0.03, 0.02, 0.025),
        ],
    )
    upper = [
        (x, y + sy * 0.13, TOOTH_Z, 0.006, 0.03, 0.12)
        for x in TEETH_X
        for sy in (-1, 1)
        if not (sy == -1 and x == TEETH_X[GAP])
    ]
    W.cones("mu_rex_teeth_bone", _m("mu_rex_tooth_bone", "#f4ecd8", 0.5), upper, 10)
    lower = [(x + 0.05, y + sy * 0.12, 1.53, 0.025, 0.005, 0.09) for x in TEETH_X[:-1] for sy in (-1, 1)]
    W.cones("mu_rex_lteeth_bone", _m("mu_rex_tooth_bone", "#f4ecd8", 0.5), lower, 10)
    back = [(24.35, 2.1, 0.11), (24.6, 2.3, 0.12), (24.85, 2.5, 0.13), (25.15, 2.68, 0.14), (25.5, 2.8, 0.15), (25.85, 2.88, 0.15), (26.2, 2.92, 0.16),
            (26.55, 2.9, 0.15), (26.9, 2.8, 0.13), (27.25, 2.62, 0.115), (27.6, 2.4, 0.1), (27.9, 2.15, 0.085), (28.15, 1.9, 0.07), (28.35, 1.66, 0.055), (28.5, 1.45, 0.04)]  # fmt: skip
    W.spheres("mu_rex_spine", bone, [(x, y, z, r * 1.1, r, r) for x, z, r in back])
    W.cones(
        "mu_rex_ribs",
        bone,
        [
            (x, y + sy * 0.2, 2.75 - 0.75 - 0.15 * abs(x - 25.7), 0.022, 0.03, 0.75 + 0.15 * abs(x - 25.7) - 0.1)
            for x in (25.1, 25.35, 25.6, 25.85, 26.1)
            for sy in (-1, 1)
        ],
        8,
    )
    W.spheres("mu_rex_pelvis", bone, [(26.4, y, 2.6, 0.38, 0.24, 0.22)])
    legs = []
    for sy in (-1, 1):
        yy = y + sy * 0.28
        legs += [(26.35, yy, 1.55, 0.09, 0.14, 1.05), (26.1, yy, 0.62, 0.06, 0.09, 0.95)]
    W.cones("mu_rex_legs", bone, legs, 12)
    W.spheres(
        "mu_rex_feet",
        bone,
        [(25.88, y + sy * 0.28, 0.36, 0.3, 0.1, 0.06) for sy in (-1, 1)]
        + [(26.32, y + sy * 0.28, 1.55, 0.13, 0.13, 0.13) for sy in (-1, 1)],
    )
    W.cones("mu_rex_arms", bone, [(24.95, y + sy * 0.22, 1.95, 0.025, 0.035, 0.32) for sy in (-1, 1)], 8)
    W.cones(
        "mu_rex_rods_steel",
        _m("mu_rod_steel", "#555b63", 0.3, metal=0.9),
        [(24.5, y + 0.25, REX[4], 0.015, 0.015, 1.75), (27.2, y + 0.25, REX[4], 0.015, 0.015, 2.3)],
        8,
    )
    gap = W.cones("mu_rex_newtooth_bone", _m("mu_rex_tooth_bone", "#f4ecd8", 0.5), [(0, 0, 0, 0.006, 0.03, 0.12)], 10)
    gap.location = (TEETH_X[GAP], y - 0.13, TOOTH_Z)
    return gap


def _tooth(person, side="L"):
    """The big tooth (a T-rex tooth can be as long as a banana) in your hand."""
    tooth = W.cones(
        f"{person.root.name}_tooth_bone", _m("mu_rex_tooth_bone", "#f4ecd8", 0.5), [(0, 0, 0, 0.05, 0.005, 0.24)], 12
    )
    tooth.parent = person.arms[side]
    tooth.location = (0, 0.06, -0.6)
    tooth.rotation_euler = (math.radians(70), 0, 0)
    return tooth


def _lasers(at, thrown):
    """The beams, faint until the sand thrown into the air shows them (then bright)."""
    mat = _glow("mu_laser_bulb", "#ff1a1a", 0.4, alpha=0.5)
    for k, (x, z) in enumerate(BEAMS):
        b = W.cones(f"mu_laser{k}", mat, [(0, 0, 0, 0.007, 0.007, 3.45)], 8)
        b.rotation_euler, b.location = (math.radians(-90), 0, 0), (x, 0.05, z)
    W.spheres(
        "mu_laser_dots_bulb",
        _glow("mu_laser_dot_bulb", "#ff4040", 12.0),
        [(x, 3.48, z, 0.025, 0.025, 0.025) for x, z in BEAMS],
    )
    if thrown is None:
        _strength(mat, 1, 6.0)
        return
    _strength(mat, thrown - 1, 0.4)
    _strength(mat, thrown + 4, 9.0)
    dust = _m("mu_sand_dust", "#e8c98a", 1.0)
    for k in range(9):  # the sand cloud drifting through the beams
        puff = W.spheres(f"mu_puff{k}", dust, [(0, 0, 0, 0.045, 0.045, 0.045)])
        a = Vector((11.6 + 0.05 * k, 0.9, 1.0))
        b = Vector((12.0 + 0.22 * k, 0.6 + 0.25 * (k % 4), 0.9 + 0.12 * (k % 3)))
        key(puff, "scale", thrown - 2, (0.001,) * 3)
        key(puff, "scale", thrown, (0.6,) * 3)
        key(puff, "location", thrown - 2, tuple(a))
        key(puff, "location", thrown + 12, tuple(b))
        key(puff, "scale", thrown + 12, (1.6,) * 3)
        key(puff, "location", thrown + 40, tuple(b + Vector((0.2, 0.1, -0.35))))
        key(puff, "scale", thrown + 40, (0.001,) * 3)


def _seccam(f0, f1, sweep):
    """The security camera on the back wall, its red view sweeping the floor: sweep = [(frame, degrees), ...]
    (0 looks straight at the front, + to the right)."""
    pivot = P._empty("mu_seccam_pivot", SECCAM)
    body = _m("mu_seccam_case", "#e8e8e8", 0.4)
    head = P._mesh_object("mu_seccam_case", [(body, [((0, -0.2, -0.12), (0.18, 0.38, 0.2))])])
    lens = W.spheres(
        "mu_seccam_lens_glass", _glow("mu_seccam_led_bulb", "#ff3030", 6.0), [(0, -0.4, -0.02, 0.05, 0.02, 0.05)]
    )
    _box(
        "mu_seccam_arm_steel",
        _m("mu_rod_steel", "#555b63", 0.3, metal=0.9),
        SECCAM[0] - 0.03,
        SECCAM[0] + 0.03,
        SECCAM[1] - 0.05,
        SECCAM[1] + 0.12,
        SECCAM[2] - 0.02,
        SECCAM[2] + 0.04,
    )
    floor_y = 1.0
    dy, dz = SECCAM[1] - floor_y, SECCAM[2]
    tilt = math.atan2(dz, dy)
    length = math.hypot(dy, dz)
    rot = (-(math.pi / 2 - tilt), 0, 0)
    cone = W.cones(
        "mu_seccam_view_glass",
        _glow("mu_seccam_view_glass", "#ff3b3b", 0.9, alpha=0.12),
        [(0, 0, -length, 0.85, 0.02, length)],
        32,
    )
    spot = bpy.data.objects.new("mu_seccam_spot", bpy.data.lights.new("mu_seccam_spot", "SPOT"))
    spot.data.energy, spot.data.color, spot.data.spot_size, spot.data.spot_blend = (
        2600,
        (1.0, 0.25, 0.22),
        math.radians(17),
        0.25,
    )
    bpy.context.scene.collection.objects.link(spot)
    for ob in (head, lens, cone, spot):
        ob.parent = pivot
    for ob in (cone, spot):
        ob.rotation_euler = rot
    head.rotation_euler = (-(math.pi / 2 - tilt) + math.pi / 2, 0, 0)
    lens.rotation_euler = head.rotation_euler
    for f, deg in sweep:
        key(pivot, "rotation_euler", f, (0, 0, math.radians(deg)))
    del f0, f1
    return pivot


def _snail(x0, x1, f0, f1):
    shell = _m("mu_snail_shell", "#b5651d", 0.5)
    body = _m("mu_snail_body", "#e2c79a", 0.6)
    root = P._empty("mu_snail", (x0, 0.45, 0.0))
    parts = [
        W.spheres("mu_snail_shell", shell, [(0, 0, 0.11, 0.1, 0.07, 0.1)]),
        W.spheres("mu_snail_swirl", _m("mu_snail_swirl", "#7b3f12", 0.5), [(0, -0.07, 0.11, 0.05, 0.01, 0.05)]),
        W.spheres("mu_snail_body", body, [(0.04, 0, 0.025, 0.16, 0.05, 0.03), (0.17, 0, 0.06, 0.045, 0.04, 0.05)]),
        W.cones("mu_snail_horns", body, [(0.19, sy * 0.025, 0.09, 0.008, 0.005, 0.07) for sy in (-1, 1)], 6),
        W.spheres(
            "mu_snail_eyes",
            _m("mu_snail_eye", "#1a1a1a", 0.3),
            [(0.19, sy * 0.025, 0.165, 0.012, 0.012, 0.012) for sy in (-1, 1)],
        ),
    ]
    for ob in parts:
        ob.parent = root
    key(root, "location", f0, (x0, 0.45, 0.0))
    key(root, "location", f1, (x1, 0.45, 0.0))
    set_interpolation(root, "LINEAR", "location")
    return root


def _guard(loc, yaw, f0):
    g = build_character("guard", GUARD, (loc[0], loc[1], loc[2] if len(loc) > 2 else 0.0), hat=False)
    g.set_yaw(f0, yaw, turn_frames=0)
    navy = _m("mu_cap_cloth", "#1f2a47", 0.6)
    cap = W.cones("guard_helmet", navy, [(0, 0.0, 0.28, 0.19, 0.2, 0.11)], 24)
    visor = W.spheres("guard_rim", _m("mu_visor", "#111111", 0.3), [(0, 0.15, 0.29, 0.13, 0.09, 0.015)])
    badge = W.spheres(
        "guard_badge_gold", _m("mu_badge_gold", "#d4af37", 0.3, metal=1.0), [(0, 0.19, 0.36, 0.03, 0.01, 0.03)]
    )
    for ob in (cap, visor, badge):
        ob.parent = g.neck
    torch = W.cones(
        "guard_torch_steel", _m("mu_torch_steel", "#30343a", 0.3, metal=0.8), [(0, 0, -0.74, 0.03, 0.038, 0.24)], 12
    )
    torch.parent = g.arms["R"]
    lamp = bpy.data.objects.new("guard_torchlight", bpy.data.lights.new("guard_torchlight", "SPOT"))
    lamp.data.energy, lamp.data.color, lamp.data.spot_size, lamp.data.spot_blend = (
        120,
        (1.0, 0.93, 0.78),
        math.radians(28),
        0.35,
    )
    lamp.parent = g.arms["R"]
    lamp.location = (0, 0, -0.78)
    bpy.context.scene.collection.objects.link(lamp)
    W.spheres(
        "guard_torch_bulb", _glow("mu_torch_bulb", "#fff6dc", 15.0), [(0, 0, -0.75, 0.032, 0.032, 0.012)]
    ).parent = g.arms["R"]
    return g


def _statues(f0):
    out = []
    poses = {0: ((150, 12), (20, -10)), 1: ((95, 30), (95, -30))}
    for k, x in ((0, PLINTHS[0]), (1, PLINTHS[2])):
        s = build_character(f"statue{k}", STONE, (x, 1.4, PLINTH_H), hat=False, scale=0.95)
        s.set_yaw(f0, math.radians(180), turn_frames=0)
        (ra, rs), (la, ls) = poses[k]
        key(s.arms["R"], "rotation_euler", f0, (math.radians(ra), 0, math.radians(rs)))
        key(s.arms["L"], "rotation_euler", f0, (math.radians(la), 0, math.radians(ls)))
        out.append(s)
    return out


def _stone_statues():
    """After look.everyone: every part of the statues turns to marble (no eyes, no colours)."""
    stone = F.tex_mat("mu_statue_marble", "#d8d3ca", "#c4beb3", scale=8.0, rough=0.5, bump=0.1)
    for ob in bpy.data.objects:
        if ob.name.startswith("statue") and ob.type in ("MESH", "CURVE"):
            if not ob.data.materials:
                ob.data.materials.append(stone)
            for i in range(len(ob.data.materials)):
                ob.data.materials[i] = stone


# ---------------------------------------------------------------- moves


def _you(loc, yaw, f0, spade=False, tooth=True):
    you = S._you(loc, yaw, f0, scale=KID_SCALE)
    if spade:
        F.shovel(you)
        for side in ("R", "L"):
            key(
                you.arms[side],
                "rotation_euler",
                f0,
                (math.radians(H.SPADE_REST), 0, math.radians(6 if side == "R" else -6)),
            )
    tooth_ob = _tooth(you, "L") if tooth and not spade else None
    return you, tooth_ob


def _path(ob, keys):
    for f, p in keys:
        key(ob, "location", f, p)
    set_interpolation(ob, "LINEAR", "location")


def _cam(scene, loc, target, lens, f0, f1, push=0.08, dof=None, fstop=4.0, follow=None):
    cam = _camera(scene, loc, target, lens, f0, f1, push, follow=follow)
    if dof is not None:
        S._dof(cam, dof, fstop)
    return cam


def _cut_cam(scene, cx, cz, span, f0, f1, dof=None, lens=30.0, push=0.06):
    """Square-on to the cut, `span` metres tall around (cx, cz) (the frame is upright, 9:16)."""
    d = span / 2 * lens / 18.0
    return _cam(scene, (cx, 0.6 - d, cz + 0.1), (cx, 0.6, cz), lens, f0, f1, push, dof, 8.0)


def _night(scene):
    scene.world = bpy.data.worlds.new("mu_night")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.012, 0.02, 0.05, 1)
    bg.inputs["Strength"].default_value = 1.0
    W.spheres("mu_moon_bulb", _glow("mu_moon_bulb", "#f3f0e2", 6.0), [(-14.0, 80.0, 30.0, 2.2, 2.2, 2.2)])
    stars = [((-40 + (k * 37) % 90), 85.0, 14 + (k * 13) % 40, 0.12, 0.12, 0.12) for k in range(40)]
    W.spheres("mu_stars_bulb", _glow("mu_stars_bulb", "#ffffff", 4.0), stars, 1)
    moon = bpy.data.objects.new("mu_moonlight", bpy.data.lights.new("mu_moonlight", "SUN"))
    moon.data.energy, moon.data.color = 0.35, (0.6, 0.7, 1.0)
    moon.rotation_euler = (math.radians(50), math.radians(-25), 0)
    bpy.context.scene.collection.objects.link(moon)
    # a soft cool fill from the front, so the cut-open world reads at night
    _area("mu_front_fill", (10.0, -9.0, 3.0), (90, 0, 0), 420, (0.6, 0.7, 1.0), 26.0, 12.0)


# ---------------------------------------------------------------- the stages


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage") if params.get("stage") in STAGES else "hook"
    f0, f1, fps = ctx.frame_start, ctx.frame_end, ctx.fps

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    _night(scene)
    _house(stage)
    _street()
    _museum()
    _sand(stage, at)
    openings = _ground(stage, at)
    gap_tooth = _rex()
    statues = _statues(f0)
    if stage not in ("hook", "dig", "pipe", "sand"):
        _spade_left()
    t0, t1 = TUN
    shots, faces = [], []  # faces: (frame, person prefix, expression, hold)
    gap_tooth.hide_render = stage != "ending"
    _lasers(at, None if stage != "lasers" else at(0.2))
    if stage == "camera":
        sweep = [(f0, -32), (at(0.3), 6), (at(0.42), 6), (at(0.66), 34), (at(0.75), 34), (f1, 2)]
    else:
        sweep = [(f0, -38), (f0 + 72, -20), (f0 + 144, -38)]
    _seccam(f0, f1, sweep)
    led = _glow("mu_sensor_led_bulb", "#33ff66", 8.0)
    W.spheres("mu_sensor_led_bulb", led, [(SENSOR[0], SENSOR[1] - 0.08, SENSOR[2] - 0.02, 0.022, 0.012, 0.022)])
    guard = None
    if stage == "hook":  # the T-rex in the dark, a tooth missing… and you have it, at your window across the street
        you, tooth = _you((-0.75, 1.75, 0.0), math.radians(-90), f0)
        key(you.arms["L"], "rotation_euler", f0, (math.radians(95), 0, math.radians(-12)))  # holding it up to look
        you.look_at(at(0.62), (9.0, 2.5, 2.0), 10)
        faces += [(at(0.5), "hero", "surprise", 0), (at(0.75), "hero", "smile", 0)]
        rexcam = _cam(scene, (22.35, 0.75, 1.72), (23.35, REX_Y - 0.1, 1.68), 34, f0, at(0.45), 0.12, gap_tooth, 3.0)
        room = _cam(scene, (-2.95, 0.15, 1.35), (0.6, 2.05, 1.2), 20, at(0.45), f1, 0.08, you.neck, 4.5)
        shots = [(f0, rexcam), (at(0.45), room)]
    elif stage == "dig":  # rug aside, then down and along under the street with your spade
        rug = bpy.data.objects["hd_rug"]
        aside = tuple(rug.location)
        key(rug, "location", at(0.02), (sum(SHAFT) / 2, 0.6, 0.0))
        key(rug, "location", at(0.08), aside)
        you, _ = _you((SHAFT[0] - 0.4, 0.6, 0.0), math.radians(-90), f0, spade=True)
        mid = sum(SHAFT) / 2
        down = at(0.34)
        _path(you.root, [(at(0.1), (mid, 0.6, 0.0)), (down, (mid, 0.6, t0)), (at(0.92), (A_END - 1.0, 0.6, t0))])
        H._dig(you, at(0.1), down, lo=12.0, hi=40.0, period=8)
        H._dig(you, down, at(0.92), period=9)
        faces += [(at(0.06), "hero", "focus", 0)]
        rig = P._empty("mu_track", (mid, 0, -0.9))
        _path(rig, [(at(0.1), (mid, 0, -0.6)), (down, (mid + 0.5, 0, -1.0)), (at(0.92), (A_END - 1.0, 0, -1.0))])
        d = 5.0 / 2 * 24.0 / 18.0
        cam = _cam(scene, (0, 0.6 - d, 0.1), (0, 0.6, 0), 24, f0, f1, 0.0, you.root, 8.0, follow=rig)
        shots = [(f0, cam)]
    elif stage == "pipe":  # clang! the water main; you dig down, pass under it and come up the other side
        you, _ = _you((A_END - 1.0, 0.6, t0), math.radians(-90), f0, spade=True)
        x_hit = A_END - 0.45
        _path(you.root, [(f0, (A_END - 1.0, 0.6, t0)), (at(0.1), (x_hit, 0.6, t0)), (at(0.24), (x_hit, 0.6, t0)),
                         (at(0.42), (DIP[0] + 0.3, 0.6, DIP[2])), (at(0.66), (DIP[1] - 0.45, 0.6, DIP[2])), (at(0.74), (B[0] + 0.25, 0.6, t0)),
                         (at(0.92), (B[0] + 0.55, 0.6, t0))])  # fmt: skip
        H._dig(you, f0, at(0.12), period=8)
        for side in ("R", "L"):  # the spade bounces off the pipe
            sp = math.radians(6 if side == "R" else -6)
            key(you.arms[side], "rotation_euler", at(0.12), (math.radians(60), 0, sp))
            key(you.arms[side], "rotation_euler", at(0.15), (math.radians(110), 0, sp))
            key(you.arms[side], "rotation_euler", at(0.22), (math.radians(H.SPADE_REST), 0, sp))
        H._dig(you, at(0.24), at(0.42), lo=12.0, hi=40.0, period=8)
        H._dig(you, at(0.44), at(0.66), period=9)
        H._dig(you, at(0.7), at(0.92), period=9)
        faces += [(at(0.13), "hero", "surprise", 0), (at(0.22), "hero", "worried", 0), (at(0.68), "hero", "smile", 0)]
        drops = W.spheres(
            "mu_drops_water",
            F.water_mat(),
            [(PIPE[0] - 0.3 + 0.05 * k, 0.55, PIPE[1] - PIPE[2] - 0.05, 0.02, 0.02, 0.03) for k in range(3)],
        )
        key(drops, "location", at(0.14), (0, 0, 0))
        key(drops, "location", at(0.3), (0, 0, -0.3))
        rig = P._empty("mu_track", (3.2, 0, -1.7))
        _path(
            rig,
            [
                (at(0.1), (3.1, 0, -1.7)),
                (at(0.42), (3.6, 0, -2.0)),
                (at(0.66), (4.4, 0, -2.0)),
                (at(0.92), (5.4, 0, -1.4)),
            ],
        )
        d = 4.4 / 2 * 24.0 / 18.0
        cam = _cam(scene, (0, 0.6 - d, 0.1), (0, 0.6, 0), 24, f0, f1, 0.0, you.root, 8.0, follow=rig)
        shots = [(f0, cam)]
    elif stage == "sand":  # you dig up and pop out in the fossil sandpit; the doors and windows keep their alarms
        you, _ = _you((sum(EXIT) / 2, 0.6, t0), math.radians(-90), f0, spade=True)
        mid = sum(EXIT) / 2
        _path(you.root, [(f0, (mid, 0.6, t0)), (at(0.06), (mid, 0.6, t0)), (at(0.36), (mid, 0.6, -0.9)), (at(0.5), (mid, 0.6, SAND[3])),
                         (at(0.64), (mid, 0.6, SAND[3])), (at(0.88), (SAND[1] + 0.35, 0.6, 0.0))])  # fmt: skip
        H._dig(you, at(0.04), at(0.36), lo=95.0, hi=150.0, period=8)  # digging up over your head
        for ob in bpy.data.objects:
            if ob.name in ("hero_shovel", "hero_blade"):
                _show(ob, at(0.5), False)
        for side in ("R", "L"):  # out! arms up
            key(you.arms[side], "rotation_euler", at(0.42), (math.radians(40), 0, 0))
            key(
                you.arms[side],
                "rotation_euler",
                at(0.5),
                (math.radians(160), 0, math.radians(25 if side == "R" else -25)),
            )
            key(you.arms[side], "rotation_euler", at(0.62), (0, 0, 0))
        tooth = _tooth(you, "L")
        _show(tooth, at(0.5), True)
        sand = bpy.data.materials["mu_sand"]
        for k in range(8):
            g = W.spheres(f"mu_spray{k}", sand, [(0, 0, 0, 0.05, 0.05, 0.05)])
            a = Vector((mid, 0.6, SAND[3]))
            b = a + Vector((0.6 * math.cos(k * 0.8), -0.15 + 0.1 * (k % 3), 0.5 + 0.08 * (k % 4)))
            key(g, "scale", at(0.42), (0.001,) * 3)
            key(g, "scale", at(0.44), (1, 1, 1))
            key(g, "location", at(0.42), tuple(a))
            key(g, "location", at(0.52), tuple(b))
            key(g, "location", at(0.62), tuple(b + Vector((0.2 * math.cos(k * 0.8), 0, -0.6))))
            key(g, "scale", at(0.62), (0.001,) * 3)
        you.look_at(at(0.62), (8.0, 3.5, 2.5), 8)
        faces += [(at(0.08), "hero", "focus", 0), (at(0.52), "hero", "laugh", 0), (at(0.74), "hero", "smile", 0)]
        up = _cut_cam(scene, mid, -0.7, 3.4, f0, at(0.4), you.root, lens=28.0)
        hall = _cam(scene, (12.6, -2.6, 1.7), (9.6, 2.2, 1.2), 20, at(0.4), f1, 0.06, you.neck, 5.0)
        shots = [(f0, up), (at(0.4), hall)]
    elif stage == "lasers":  # sand thrown into the air: the beams show; you crouch and slide under them
        you, tooth = _you((11.6, 0.95, 0.0), math.radians(-90), f0)
        H._arm(you, "R", at(0.06), 130.0, 2)
        H._kneel(you, at(0.3), None, k=0.42, lean=22.0)
        _path(you.root, [(at(0.36), (11.6, 0.95, 0.0)), (at(0.96), (14.1, 0.95, 0.0))])
        faces += [(at(0.28), "hero", "surprise", 0), (at(0.42), "hero", "focus", 0)]
        cam = _cam(scene, (10.2, -2.3, 2.1), (13.0, 1.7, 0.8), 18, f0, f1, 0.07, you.neck, 6.0)
        shots = [(f0, cam)]
    elif stage == "camera":  # the camera sweeps; you hide behind a column, then dash to the next when it looks away
        you, tooth = _you((COLS[0], 1.15, 0.0), math.radians(-90), f0)
        you.walk(at(0.42), at(0.62), (COLS[0], 1.15), (COLS[1], 1.15), fps, stride_hz=3.0)
        faces += [(f0 + 2, "hero", "worried", 0), (at(0.4), "hero", "focus", 0), (at(0.8), "hero", "smile", 0)]
        cam = _cam(scene, (15.9, -3.9, 1.9), (15.9, 2.2, 1.6), 22, f0, f1, 0.06, you.root, 6.0)
        shots = [(f0, cam)]
    elif stage == "sensor":  # the motion sensor: you go slower than a snail (it overtakes you)
        you, tooth = _you((17.3, 1.1, 0.0), math.radians(-90), f0)
        you.walk(f0 + 2, f1, (17.3, 1.1), (17.85, 1.1), fps, stride_hz=0.45)
        _snail(16.9, 18.6, f0, f1)
        for f in range(f0, f1, 12):  # the sensor's light blinks green (calm)
            _strength(led, f, 8.0)
            _strength(led, f + 6, 1.5)
        faces += [(f0 + 2, "hero", "focus", 0), (at(0.7), "hero", "surprise", 0)]
        cam = _cam(scene, (18.6, -1.6, 0.75), (17.7, 1.2, 0.95), 26, f0, f1, 0.05, you.neck, 3.5)
        shots = [(f0, cam)]
    elif stage == "guard":  # you jump on the empty plinth and freeze, a statue; his torch passes over you
        x = PLINTHS[1]
        you, tooth = _you((x - 0.7, 1.4, 0.0), math.radians(180), f0)
        _path(
            you.root,
            [
                (f0, (x - 0.7, 1.4, 0.0)),
                (at(0.06), (x - 0.4, 1.4, 0.35)),
                (at(0.12), (x, 1.4, PLINTH_H + 0.12)),
                (at(0.15), (x, 1.4, PLINTH_H)),
            ],
        )
        key(you.arms["L"], "rotation_euler", at(0.13), (0, 0, 0))
        key(
            you.arms["L"], "rotation_euler", at(0.2), (math.radians(165), 0, math.radians(-8))
        )  # holding the tooth up, like a statue's torch
        key(you.arms["R"], "rotation_euler", at(0.2), (math.radians(-25), 0, math.radians(35)))
        guard = _guard((24.2, 2.7), math.radians(90), f0)
        guard.walk(at(0.12), at(0.5), (24.2, 2.7), (x + 1.05, 2.7), fps)
        guard.look_at(at(0.5), (x, 1.4, 1.6), 8)
        key(guard.arms["R"], "rotation_euler", at(0.52), (math.radians(20), 0, 0))
        key(guard.arms["R"], "rotation_euler", at(0.6), (math.radians(78), 0, math.radians(-40)))  # torch on you
        key(guard.arms["R"], "rotation_euler", at(0.72), (math.radians(78), 0, math.radians(-40)))
        for side, sx in (("R", 1), ("L", -1)):  # a shrug
            key(guard.arms[side], "rotation_euler", at(0.76), (math.radians(30), 0, math.radians(40 * sx)))
            key(guard.arms[side], "rotation_euler", at(0.84), (0, 0, 0))
        guard.walk(at(0.86), f1 + 30, (x + 1.05, 2.7), (17.0, 2.7), fps)
        faces += [(at(0.2), "hero", "worried", 0), (at(0.55), "guard", "focus", 0), (at(0.9), "hero", "smile", 0)]
        cam = _cam(scene, (x + 0.3, -3.6, 2.3), (x + 0.5, 2.0, 1.45), 22, f0, f1, 0.07, you.neck, 5.0)
        shots = [(f0, cam)]
    elif stage in ("caught", "ending"):
        you, tooth = _you((REX[0] + 0.32, REX_Y - 0.62, REX[4]), math.radians(-90), f0)
        guard = _guard((REX[0] - 1.2, 1.0) if stage == "caught" else (REX[0] - 0.55, 1.15), math.radians(-90), f0)
        if stage == "caught":  # the tooth back in; then the lights come on and there he is
            push = at(0.36)
            key(you.arms["L"], "rotation_euler", at(0.04), (0, 0, 0))
            key(you.arms["L"], "rotation_euler", at(0.22), (math.radians(118), 0, math.radians(14)))
            key(you.arms["L"], "rotation_euler", push, (math.radians(128), 0, math.radians(14)))
            key(you.arms["L"], "rotation_euler", push + 8, (math.radians(30), 0, 0))
            _show(tooth, push, False)
            _show(gap_tooth, push, True)
            gap_tooth.hide_render = False
            _show(gap_tooth, push, True)
            on = at(0.56)
            you.set_yaw(on + 8, math.radians(150), turn_frames=8)
            key(guard.arms["R"], "rotation_euler", f0, (math.radians(70), 0, 0))
            faces += [
                (at(0.12), "hero", "focus", 0),
                (at(0.4), "hero", "laugh", 0),
                (on + 4, "hero", "surprise", 0),
                (on + 2, "guard", "surprise", 0),
            ]
            close = _cam(scene, (23.95, 1.05, 1.45), (23.2, REX_Y - 0.2, 1.62), 28, f0, at(0.46), 0.1, gap_tooth, 3.2)
            wide = _cam(scene, (21.6, -3.6, 1.8), (23.2, 1.8, 1.35), 22, at(0.46), f1, 0.06, you.neck, 6.0)
            shots = [(f0, close), (at(0.46), wide)]
        else:  # no telling-off: a handshake, a thank-you, a laugh under the T-rex's full smile
            you.set_yaw(f0, math.radians(150), turn_frames=0)
            guard.set_yaw(f0, math.radians(-60), turn_frames=0)
            you.reach(at(0.12), at(0.24), "R", hold=at(0.6) - at(0.24))
            guard.reach(at(0.12), at(0.24), "R", hold=at(0.6) - at(0.24))
            for f in range(at(0.26), at(0.58), 6):  # shaking
                key(you.arms["R"], "rotation_euler", f, (math.radians(72 + 10 * ((f // 6) % 2)), 0, math.radians(8)))
                key(guard.arms["R"], "rotation_euler", f, (math.radians(72 + 10 * ((f // 6) % 2)), 0, math.radians(8)))
            guard.raise_arm(at(0.66), at(0.76), "L", hold=60)
            faces += [
                (f0 + 2, "hero", "smile", 0),
                (f0 + 2, "guard", "smile", 0),
                (at(0.62), "hero", "laugh", 0),
                (at(0.6), "guard", "laugh", 0),
            ]
            cam = _cam(scene, (21.4, -2.9, 1.75), (22.75, 1.75, 1.45), 22, f0, f1, 0.08, you.neck, 5.0)
            shots = [(f0, cam)]
        lights = [
            _area(f"mu_hall_on{k}", (x, MUSEUM[2] / 2, MUSEUM[3] - 0.15), (0, 0, 0), 0.0, (1.0, 0.9, 0.75), 4.0, 5.0)
            for k, x in enumerate((19.0, 23.5))
        ]
        on = at(0.56) if stage == "caught" else f0
        for lamp in lights:
            key(lamp.data, "energy", max(f0, on - 1), 0.0 if stage == "caught" else 450.0)
            key(lamp.data, "energy", on + 2, 450.0)
        torchlight = bpy.data.objects.get("guard_torchlight")
        if torchlight and stage == "ending":
            torchlight.data.energy = 0.0
    L.everyone()
    _stone_statues()
    for f, who, kind, hold in faces:
        L.expression(who, f, kind, hold)
    R.scans(scene)
    R.props(scene)
    for f, cam in shots:
        scene.timeline_markers.new(f"shot_{f}", frame=f).camera = cam
    if shots:
        scene.camera = shots[0][1]
    L.polish(scene, bloom=0.7, vignette=0.2, saturation=1.08)
    scene.view_settings.exposure = 0.6
    del statues, openings, guard, t1, spec
