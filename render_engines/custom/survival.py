# ruff: noqa: E501
"""SUPERVIVENCIA: one big world for "¿Qué pasaría si tuvieras que sobrevivir…?" videos (Dec 18, the owner: "añade
supervivencia y construir… nuevos mundos… con dos con varios elementos sirve"). Four zones, each a set of its own
that any number of videos can reuse:
  island: a 3 m sand island with a leaning palm, coconuts, shells and driftwood in a clear sea; a solar still (a
          plastic sheet over a sand ring: the sun lifts water out of the damp sand, it condenses under the sheet and
          drips into a cup) and a log raft you tie with vines and paddle away on.
  mud:    a muddy field between two grassy banks, a little wooden hut slowly sinking into it, and planks you lay
          down to spread your weight.
  lava:   a living room where the floor is lava (the game): sofa, coffee table, stool, bookshelf, a lamp; cushions
          thrown down to make a path, hopped on all the way to the hall.
  school: a classroom locked at night: desks, chalkboard, moonlit windows, a locked door; a torch that signals SOS
          out of the window and the night caretaker who comes with the keys.
The sample story goes through the four zones like the levels of a game (STAGES). params: stage (one of STAGES) and,
optionally, zone (island, mud, lava, school): a zone's set shown with a stage from another zone's part of the story
just has you looking around it. Kid-safe: nobody is hurt, nobody carries weapons; the story is our own. Textures,
people's details and water come from finish.py.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Matrix, Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key, set_interpolation
from render_engines.core.colors import hex_to_linear
from render_engines.custom import cookies as C
from render_engines.custom import finish as F
from render_engines.custom import parts as P
from render_engines.custom import santa as S
from render_engines.custom import worlds as W
from render_engines.custom.hideout import _box, _detail_everyone, _light, _minus
from render_engines.custom.ramp import _camera

STAGES = ("hook", "island", "raft", "mud", "boards", "lava", "hop", "school", "escape")
ZONES = {
    "island": ("hook", "island", "raft"),
    "mud": ("mud", "boards"),
    "lava": ("lava", "hop"),
    "school": ("school", "escape"),
}
ZONE_OF = {s: z for z, stages in ZONES.items() for s in stages}
FACE_CAM = math.pi  # yaw that faces the camera (-y)

# island: a sand mound 3.2 m across rising 0.3 m out of the sea
ISLE_R, ISLE_TOP = 1.6, 0.55
PALM = (-0.55, 0.45)
STILL = (0.25, -0.45)  # the solar still
RAFT_X = [1.12 + 0.15 * k for k in range(6)]  # the raft's logs, at the water's edge

# mud: the left bank ends at MUD[0], the right bank starts at MUD[1]
MUD = (-4.6, 2.6)
BANK = 0.12  # banks' height over the mud
HUT = (-3.0, 5.4)

# lava: hop path (x, y, height of what you stand on): sofa, cushion, table, cushion, stool, cushion, hall
HOPS = [
    (-2.1, 2.95, 0.55),
    (-1.15, 2.3, 0.12),
    (0.1, 2.0, 0.48),
    (1.25, 1.65, 0.12),
    (2.25, 1.2, 0.44),
    (3.25, 1.55, 0.12),
    (4.9, 1.8, 0.02),
]
CUSHIONS = (1, 3, 5)  # which hops are cushions
ROOM = (-4.2, 4.2, -1.5, 4.2)  # x0, x1, y0, y1 of the room
LAVA_Y0 = -3.6  # the lava runs on out of the cut-open front

# school: desks in three rows, the door in the back wall, two windows in the left wall
DESKS = [(x, y) for y in (0.7, 2.0, 3.3) for x in (-2.2, -0.4, 1.4)]
DOOR = (2.0, 3.0)  # x span, in the back wall (y = BACK)
BACK = 5.2
WINDOWS = [(0.6, 2.0), (2.8, 4.2)]  # y spans, in the left wall (x = -4.2)
SILL = (0.95, 2.3)
CARETAKER = {"body": "#2f4f7f", "accent": "#f2c14e", "hair": "#7a7a7a", "legs": "#22324f", "boots": "#222222"}


def _m(name, colour, rough=0.7, emit=0.0, metal=0.0):
    return P.mat(f"sv_{name}", colour, rough, emit=emit, metal=metal)


def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def _yaw(src, dst) -> float:
    return math.atan2(dst[1] - src[1], dst[0] - src[0]) - math.pi / 2


def _keep(ob, parent) -> None:
    """Parent without moving: the parent is an empty that has only been placed (no rotation or scale yet)."""
    ob.parent = parent
    ob.matrix_parent_inverse = Matrix.Translation(-Vector(parent.location))


def _bubble(name, at, text, frame, colour, towards=None, until=None) -> None:
    """cookies.py's thought bubble, turned to face a camera at `towards` (by default it faces -y)."""
    C._bubble(name, at, text, frame, colour)
    if until is not None:  # and goes away again
        key(bpy.data.objects[name], "scale", until, (1, 1, 1))
        key(bpy.data.objects[name], "scale", until + 4, (0.001,) * 3)
    if towards is not None:
        bpy.data.objects[name].rotation_euler.z = math.atan2(towards[1] - at[1], towards[0] - at[0]) + math.pi / 2


def _slide(nt, coord, tex, f0, f1, drift) -> None:
    """Slide a texture over the shot (waves on the sea, lava creeping)."""
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(coord.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    loc = mp.inputs["Location"]
    loc.default_value = (0, 0, 0)
    loc.keyframe_insert("default_value", frame=f0)
    loc.default_value = drift
    loc.keyframe_insert("default_value", frame=f1)


def _clear(name, colour, rough=0.05, ior=1.45, coat=0.0):
    m = _m(name, colour, rough)
    b = _bsdf(m)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.05
    return m


def _see_through(name, colour, alpha, emit=0.0):
    """A faint glow you can see through (a torch beam, steam)."""
    m = _m(name, colour, 0.5, emit=emit)
    _bsdf(m).inputs["Alpha"].default_value = alpha
    return m


def _ring(name, mat, at, major, minor, squash=1.0):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor, location=tuple(at), major_segments=40, minor_segments=10
    )
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(mat)
    ob.scale.z = squash
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def _floorboards(name):
    """Wooden floorboards (a brick pattern stretched into planks)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = P.mat(name, "#c99462", 0.4)
    nt, b = m.node_tree, _bsdf(m)
    coord, brick = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    for key_, value in (("Scale", 1.0), ("Mortar Size", 0.006), ("Brick Width", 1.4), ("Row Height", 0.2)):
        brick.inputs[key_].default_value = value
    brick.inputs["Color1"].default_value = hex_to_linear("#c99462")
    brick.inputs["Color2"].default_value = hex_to_linear("#b07c4a")
    brick.inputs["Mortar"].default_value = hex_to_linear("#6e4a2c")
    nt.links.new(coord.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], b.inputs["Base Color"])
    return m


def _pop(ob, frame, size=1.0) -> None:
    key(ob, "scale", max(1, frame - 1), (0.001,) * 3)
    key(ob, "scale", frame + 3, (size * 1.15,) * 3)
    key(ob, "scale", frame + 6, (size,) * 3)


def _blink(ob, f_a, f_b, period, offset=0, size=1.0) -> None:
    """Pop up and burst again and again (bubbles in mud or lava)."""
    for f in range(f_a + offset, f_b, period):
        key(ob, "scale", f, (0.001,) * 3)
        key(ob, "scale", f + period // 2, (size,) * 3)
        key(ob, "scale", f + period // 2 + 2, (0.001,) * 3)


def _walk(person, f_a, f_b, src, dst, fps, z0=0.0, z1=0.0) -> None:
    """A walk that starts and ends at given heights (a bank, a sofa)."""
    person.walk(f_a, f_b, src, dst, fps)
    key(person.root, "location", f_a, (src[0], src[1], z0))
    key(person.root, "location", f_b, (dst[0], dst[1], z1))
    set_interpolation(person.root, "LINEAR", "location")


def _torch(person, side="R", beam_len=3.2):
    """A torch in the hand: a spot light shining along the arm and a faint beam you can see."""
    arm = person.arms[side]
    body = W.cones(f"{person.root.name}_torch", _m("torch", "#e2462f", 0.4), [(0, 0, -0.72, 0.045, 0.055, 0.22)], 14)
    lens = W.cones(
        f"{person.root.name}_lens", _m("lens", "#fff6c8", 0.2, emit=4.0), [(0, 0, -0.74, 0.05, 0.05, 0.02)], 14
    )
    beam = W.cones(
        f"{person.root.name}_beam",
        _see_through("beam", "#fff1b0", 0.2, emit=3.0),
        [(0, 0, -0.74 - beam_len, 0.38, 0.05, beam_len)],
        24,
    )
    spot = bpy.data.objects.new(f"{person.root.name}_spot", bpy.data.lights.new(f"{person.root.name}_spot", "SPOT"))
    spot.data.spot_size, spot.data.spot_blend, spot.data.shadow_soft_size = math.radians(32), 0.35, 0.02
    spot.data.color = (1.0, 0.93, 0.75)
    spot.location = (0, 0, -0.76)
    bpy.context.scene.collection.objects.link(spot)
    for ob in (body, lens, beam, spot):
        ob.parent = arm
    return spot, beam


def _switch(spot, beam, frame, on: bool, energy=180.0, first=False) -> None:
    """Torch on or off at `frame` (first: the state it starts the shot in)."""
    for f, state in ((frame, on),) if first else ((frame - 1, not on), (frame, on)):
        spot.data.energy = energy if state else 0.0
        spot.data.keyframe_insert("energy", frame=f)
        key(beam, "scale", f, (1, 1, 1) if state else (0.001,) * 3)


# ================================================================ zone 1: the island


def _sand_z(x, y) -> float:
    r = math.hypot(x, y)
    return -0.25 + ISLE_TOP * math.sqrt(max(0.0, 1 - (r / ISLE_R) ** 2))


def _sand():
    """Dry sand with grain, darker and wet near the water line."""
    m = bpy.data.materials.get("sv_sand")
    if m:
        return m
    m = F.tex_mat("sv_sand", "#f1dba6", "#dcc089", scale=9.0, rough=0.9, bump=0.25)
    nt, b = m.node_tree, _bsdf(m)
    ramp = next(n for n in nt.nodes if n.type == "VALTORGB")
    coord = next(n for n in nt.nodes if n.type == "TEX_COORD")
    sep, wet, mix = (
        nt.nodes.new("ShaderNodeSeparateXYZ"),
        nt.nodes.new("ShaderNodeMapRange"),
        nt.nodes.new("ShaderNodeMix"),
    )
    nt.links.new(coord.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], wet.inputs["Value"])
    wet.inputs["From Min"].default_value, wet.inputs["From Max"].default_value = 0.03, 0.12
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = hex_to_linear("#b89a68")
    nt.links.new(wet.outputs["Result"], mix.inputs[0])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def _sea(f0, f1) -> None:
    """A clear turquoise sea with moving ripples, sand shallows round the island and deep blue further out."""
    m = bpy.data.materials.get("sv_sea")
    if m is None:
        m = P.mat("sv_sea", "#20b2c9", 0.03)
        b, nt = _bsdf(m), m.node_tree
        b.inputs["Transmission Weight"].default_value = 0.72
        b.inputs["IOR"].default_value = 1.33
        b.inputs["Coat Weight"].default_value = 0.2
        coord, noise, bump = (
            nt.nodes.new("ShaderNodeTexCoord"),
            nt.nodes.new("ShaderNodeTexNoise"),
            nt.nodes.new("ShaderNodeBump"),
        )
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 1.3, 3.0
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.3, 0.15
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        _slide(nt, coord, noise, f0, f1, (0.5, 0.25, 0.6))
    P._mesh_object("sv_sea", [(m, [((0, 0, -0.04), (600, 600, 0.04))])])
    bed = F.tex_mat("sv_seabed", "#0f7593", "#0a5672", scale=0.5, rough=0.9, bump=0.1)
    P._mesh_object("sv_seabed", [(bed, [((0, 0, -1.4), (600, 600, 0.1))])])
    W.spheres(
        "sv_shallows",
        F.tex_mat("sv_shallow", "#ecd7a6", "#cfb27b", scale=3.0, rough=0.9, bump=0.2),
        [(0, 0, -1.6, 4.2, 4.2, 1.3)],
        4,
    )
    blobs = []
    for k in range(22):  # broken foam along the water line, breathing in and out
        a, s = k * 2 * math.pi / 22 + 0.3 * math.sin(k * 1.7), 0.6 + 0.4 * ((k * 0.618) % 1.0)
        blobs.append((1.44 * math.cos(a), 1.44 * math.sin(a), 0.0, 0.11 * s, 0.11 * s, 0.01))
    foam = W.spheres("sv_foam", _see_through("surf", "#f6fdff", 0.4), blobs, 2)
    for k, f in enumerate(range(f0, f1 + 1, 18)):
        key(foam, "scale", f, (1.0 + 0.03 * (k % 2), 1.0 + 0.03 * (k % 2), 1.0))
    clouds = []
    for cx, cy, cz, s in ((-30, 90, 18, 1.0), (25, 110, 26, 1.4), (60, 95, 14, 0.8), (-70, 120, 30, 1.2)):
        clouds += [
            (cx + dx * s, cy, cz + dz * s, r * s, r * s * 0.6, r * s * 0.7)
            for dx, dz, r in ((0, 0, 6), (6, -1, 4.5), (-6, -1.5, 4), (2, 2.5, 4))
        ]
    W.spheres("sv_clouds", _m("cloud", "#ffffff", 0.9, emit=0.25), clouds, 2)
    W.spheres(
        "sv_far_isle",
        F.tex_mat("sv_far", "#4f9a55", "#3b7f44", scale=0.3, rough=0.9, bump=0.0),
        [(-45, 140, -2, 22, 10, 7), (-28, 145, -2, 12, 8, 9)],
        3,
    )


def _palm(x, y) -> Vector:
    """A leaning palm: ringed trunk, drooping fronds of leaflets, coconuts. Returns the top of the trunk."""
    z0 = _sand_z(x, y) - 0.05
    bark_a = F.tex_mat("sv_bark", "#a27b50", "#86623d", scale=25.0, rough=0.85, bump=0.4)
    bark_b = F.tex_mat("sv_bark2", "#8a6741", "#6f5032", scale=25.0, rough=0.85, bump=0.4)
    lean = [0.006 * k**1.5 for k in range(19)]
    segs = [(x + lean[k], y, z0 + 0.15 * k, 0.135 - 0.0025 * k, 0.1325 - 0.0025 * k, 0.16) for k in range(18)]
    for ob in (W.cones("sv_trunk_a", bark_a, segs[0::2], 16), W.cones("sv_trunk_b", bark_b, segs[1::2], 16)):
        for poly in ob.data.polygons:
            poly.use_smooth = abs(poly.normal.z) < 0.5  # round sides, flat (hidden) joints
    top = Vector((x + lean[18], y, z0 + 2.7))
    leaf = F.tex_mat("sv_leaf", "#52b04f", "#2f8a3c", scale=12.0, rough=0.6, bump=0.1)
    rib = _m("rib", "#7d9a3e", 0.7)
    for i in range(8):
        leaflets, ribs = [], []
        for j in range(1, 19):
            d, z, w = 0.08 * j, 0.0733 * j - 0.00644 * j * j, 0.3 - 0.0127 * j
            leaflets += [(d, s * w * 0.5, z - 0.03 - 0.25 * w, 0.075, w * 0.55, 0.014) for s in (-1, 1)]
            ribs.append((d, 0, z, 0.07, 0.02, 0.02))
        frond = W.spheres(f"sv_frond{i}", leaf, leaflets, 2)
        stem = W.spheres(f"sv_rib{i}", rib, ribs, 1)
        for ob in (frond, stem):
            ob.location, ob.rotation_euler = top, (0, 0, i / 8 * 2 * math.pi + 0.3)
    nut = F.tex_mat("sv_coconut", "#6b4a2b", "#523620", scale=30.0, rough=0.8, bump=0.4)
    W.spheres(
        "sv_coconuts",
        nut,
        [
            (top.x + 0.11 * math.cos(a), top.y + 0.11 * math.sin(a), top.z - 0.1, 0.085, 0.085, 0.095)
            for a in (0.4, 2.5, 4.4)
        ],
    )
    return top


def _beach_bits(stage: str, f0: int, f1: int) -> None:
    """Shells, a starfish, a little crab scuttling sideways, and (except when the raft is being built) driftwood."""
    shells = _m("shell", "#f7e1d2", 0.4)
    W.spheres(
        "sv_shells",
        shells,
        [(x, y, _sand_z(x, y), 0.035, 0.03, 0.02) for x, y in ((0.7, -0.9), (-0.9, -0.6), (0.95, 0.35), (-0.2, -1.15))],
    )
    star = _m("starfish", "#ff8a4c", 0.6)
    sx, sy = -0.75, -0.95
    W.spheres(
        "sv_starfish",
        star,
        [
            (
                sx + 0.06 * math.cos(a),
                sy + 0.06 * math.sin(a),
                _sand_z(sx, sy) + 0.005,
                0.07 * abs(math.cos(a)) + 0.02,
                0.07 * abs(math.sin(a)) + 0.02,
                0.015,
            )
            for a in [k * 2 * math.pi / 5 for k in range(5)]
        ],
    )
    crab = P._empty("sv_crab", (0.6, -1.0, _sand_z(0.6, -1.0)))
    red = _m("crab", "#e0482f", 0.5)
    parts = [W.spheres("sv_crab_body", red, [(0, 0, 0.04, 0.07, 0.05, 0.035)]),
             W.spheres("sv_crab_claws", red, [(s * 0.09, -0.05, 0.05, 0.03, 0.025, 0.02) for s in (-1, 1)]),
             W.spheres("sv_crab_eyes", _m("crab_eye", "#111111", 0.2), [(s * 0.025, -0.04, 0.085, 0.012, 0.012, 0.012) for s in (-1, 1)])]  # fmt: skip
    for ob in parts:
        ob.parent = crab
    for k, f in enumerate(range(f0, f1, 12)):
        x = 0.6 - 0.05 * k
        key(crab, "location", f, (x, -1.0 + 0.02 * (k % 2), _sand_z(x, -1.0)))
    if stage != "raft":
        for k, (x, y, a) in enumerate(((1.0, 0.55, 0.3), (1.15, 0.2, -0.2), (0.85, 0.85, 0.8))):
            log = _log(f"sv_drift{k}")
            log.location, log.rotation_euler = (x, y, _sand_z(x, y) + 0.05), (math.radians(90), 0, a)
        _ring("sv_vines", _m("vine", "#5f7f2e", 0.8), (0.55, 0.85, _sand_z(0.55, 0.85) + 0.02), 0.12, 0.025, 0.5)


def _log(name, length=1.2, r=0.07):
    wood = F.tex_mat("sv_log", "#a07a4c", "#7a5634", scale=18.0, rough=0.8, bump=0.3, kind="wave")
    ends = _m("log_end", "#d8b483", 0.8)
    ob = W.cones(name, wood, [(0, 0, -length / 2, r, r * 0.92, length)], 14)
    caps = W.cones(
        f"{name}_ends",
        ends,
        [(0, 0, -length / 2 - 0.005, r * 0.9, r * 0.9, 0.01), (0, 0, length / 2 - 0.005, r * 0.85, r * 0.85, 0.01)],
        14,
    )
    caps.parent = ob
    return ob


def _still(f0, f1, at) -> object:
    """The solar still: a sand ring with a cup inside and a clear sheet over it, a pebble at its lowest point.
    Water rises from the damp sand, beads under the sheet, runs down to the pebble and drips into the cup."""
    cx, cy = STILL
    z = _sand_z(cx, cy)
    _ring(
        "sv_still_rim",
        F.tex_mat("sv_dry", "#f1dba6", "#dcc089", scale=9.0, rough=0.9, bump=0.25),
        (cx, cy, z + 0.07),
        0.38,
        0.1,
        0.6,
    )
    W.spheres(
        "sv_still_floor",
        F.tex_mat("sv_damp", "#a7885c", "#8f7249", scale=14.0, rough=0.6, bump=0.3),
        [(cx, cy, z - 0.01, 0.34, 0.34, 0.03)],
    )
    W.cones("sv_cup", _m("cup", "#2f86d6", 0.35), [(cx, cy, z - 0.04, 0.07, 0.085, 0.09)], 20)
    drink = W.cones("sv_cup_water", F.water_mat(), [(0, 0, 0, 0.068, 0.068, 0.06)], 20)
    drink.location = (cx, cy, z - 0.035)
    key(drink, "scale", f0, (1, 1, 0.1))
    key(drink, "scale", at(0.25), (1, 1, 0.15))
    key(drink, "scale", f1, (1, 1, 1.0))
    tip, rim_r, depth = z + 0.1, 0.44, 0.08
    plastic = _m("plastic", "#ffffff", 0.08)
    _bsdf(plastic).inputs["Alpha"].default_value = 0.3
    _bsdf(plastic).inputs["Coat Weight"].default_value = 1.0
    sheet = _bowl("sv_sheet", (cx, cy, tip), rim_r, depth, plastic)
    stones = F.tex_mat("sv_pebble", "#a7a196", "#7e786d", scale=20.0, rough=0.8, bump=0.5)
    W.spheres(
        "sv_still_stones",
        stones,
        [
            (cx + 0.4 * math.cos(a), cy + 0.4 * math.sin(a), z + 0.17, 0.05, 0.045, 0.035)
            for a in [k * 2 * math.pi / 8 + 0.2 for k in range(8)]
        ],
    )
    pebble = W.spheres("sv_pebble", stones, [(0, 0, 0, 0.03, 0.028, 0.022)])
    water = F.water_mat()
    beads = []
    for k in range(46):  # condensation beading under the sheet
        rho, a = 0.07 + 0.33 * ((k * 0.618) % 1.0), k * 2.4
        beads.append(
            (
                cx + rho * math.cos(a),
                cy + rho * math.sin(a),
                tip + depth * (rho / rim_r) ** 1.3 - 0.01,
                0.009,
                0.009,
                0.007,
            )
        )
    bead = W.spheres("sv_beads", water, beads, 1)
    key(bead, "scale", f0, (1, 1, 0.3))
    key(bead, "scale", at(0.5), (1, 1, 1))
    for k in range(5):  # drops running down to the pebble and falling into the cup
        drop = W.spheres(f"sv_drop{k}", water, [(0, 0, 0, 0.014, 0.014, 0.018)])
        a = k * 1.3
        for f in range(at(0.2) + 5 * k, f1 - 16, 22):
            key(drop, "scale", f - 1, (0.001,) * 3)
            key(drop, "scale", f, (1, 1, 1))
            key(drop, "location", f, (cx + 0.36 * math.cos(a), cy + 0.36 * math.sin(a), tip + depth * 0.78 - 0.012))
            key(drop, "location", f + 10, (cx, cy, tip - 0.012))
            key(drop, "location", f + 14, (cx, cy, z + 0.01))
            key(drop, "scale", f + 14, (1.2, 1.2, 0.5))
            key(drop, "scale", f + 15, (0.001,) * 3)
    steam = _see_through("vapour", "#ffffff", 0.14, emit=0.2)
    for k in range(6):  # the sun warms the damp sand: vapour rising
        puff = W.spheres(f"sv_vapour{k}", steam, [(0, 0, 0, 0.022, 0.022, 0.022)], 1)
        a = k * 1.05
        for f in range(f0 + 3 * k, f1 - 12, 18):
            key(puff, "location", f, (cx + 0.2 * math.cos(a), cy + 0.2 * math.sin(a), z + 0.02))
            key(puff, "location", f + 12, (cx + 0.24 * math.cos(a), cy + 0.24 * math.sin(a), tip + 0.04))
            key(puff, "scale", f, (0.5, 0.5, 0.5))
            key(puff, "scale", f + 10, (1.4, 1.4, 1.4))
            key(puff, "scale", f + 12, (0.001,) * 3)
    pebble.location = (cx, cy, tip + 0.02)
    return sheet, pebble


def _bowl(name, at, r, depth, mat, n=36):
    """A sagging sheet: a thin surface from a low point up to a round rim."""
    verts, faces, rings = [(0.0, 0.0, 0.0)], [], 5
    for i in range(1, rings + 1):
        rho = r * i / rings
        verts += [
            (rho * math.cos(2 * math.pi * k / n), rho * math.sin(2 * math.pi * k / n), depth * (i / rings) ** 1.3)
            for k in range(n)
        ]
    for k in range(n):
        faces.append((0, 1 + k, 1 + (k + 1) % n))
    for i in range(rings - 1):
        a, b = 1 + i * n, 1 + (i + 1) * n
        faces += [(a + k, b + k, b + (k + 1) % n, a + (k + 1) % n) for k in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = tuple(at)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _paddle(person, side="R"):
    hand = person.arms[side]
    wood = F.tex_mat("sv_paddle", "#c79a5e", "#a67b45", scale=14.0, rough=0.6, bump=0.1, kind="wave")
    stick = W.cones(f"{person.root.name}_paddle", wood, [(0, 0, -1.4, 0.022, 0.022, 0.95)], 10)
    blade = W.spheres(f"{person.root.name}_pblade", wood, [(0, 0, -1.45, 0.11, 0.02, 0.2)])
    for ob in (stick, blade):
        ob.parent = hand
    return blade


def _island(stage, scene, f0, f1, at, fps):
    W.sky(scene, "#fff2d6", "#58aee8", sun=3.4, sun_dir=(48, -35))
    _sea(f0, f1)
    W.spheres("sv_island", _sand(), [(0, 0, -0.25, ISLE_R, ISLE_R, ISLE_TOP)], 5)
    _palm(*PALM)
    _beach_bits(stage, f0, f1)
    if stage == "island":  # close up: the solar still fills the cup
        sheet, pebble = _still(f0, f1, at)
        kid = (-0.15, 0.62)
        you = S._you((*kid, _sand_z(*kid)), _yaw(kid, STILL), f0)
        you.reach(at(0.04), at(0.1), "R", hold=at(0.16) - at(0.1))
        key(pebble, "location", at(0.1), (STILL[0] - 0.12, STILL[1] + 0.3, sheet.location.z + 0.35))
        key(pebble, "location", at(0.16), tuple(pebble.location))
        you.look_at(at(0.3), (STILL[0], STILL[1], 0.3))
        you.raise_arm(at(0.78), at(0.84), "R", hold=f1 - at(0.84))
        cam = _camera(scene, (0.95, -1.6, 1.3), (0.1, 0.0, 0.55), 26, f0, f1, 0.14)
        S._dof(cam, sheet, 2.8)
        return you
    if stage == "raft":  # you drag the driftwood together, tie it with vines and paddle off
        raft = P._empty("sv_raft", (0, 0, 0))
        starts = [
            (-0.3, -0.8, 0.4),
            (0.35, 0.75, -0.6),
            (-0.95, -0.25, 1.1),
            (0.75, -0.7, 0.2),
            (-0.1, 0.95, -0.9),
            (-0.8, 0.75, 0.5),
        ]
        for k, (sx, sy, a) in enumerate(starts):
            log = _log(f"sv_raftlog{k}")
            log.parent = raft
            f = at(0.05 + 0.055 * k)
            key(log, "location", f, (sx, sy, _sand_z(sx, sy) + 0.06))
            key(log, "rotation_euler", f, (math.radians(90), 0, a))
            key(log, "location", f + 9, (RAFT_X[k], -0.1, 0.07))
            key(log, "rotation_euler", f + 9, (math.radians(90), 0, 0))
        vine = _m("vine", "#5f7f2e", 0.8)
        for k, y in enumerate((-0.55, 0.35)):
            band = W.cones(f"sv_band{k}", vine, [(0, 0, -0.5, 0.024, 0.024, 1.0)], 10)
            band.rotation_euler = (0, math.radians(90), 0)
            band.location = (sum(RAFT_X) / 6, y, 0.14)
            band.parent = raft
            _pop(band, at(0.42) + 4 * k)
        you = S._you((0.35, -0.1, _sand_z(0.35, -0.1)), math.radians(-90), f0)
        for k in range(6):
            you.reach(at(0.05 + 0.055 * k), at(0.05 + 0.055 * k) + 4, "R" if k % 2 else "L", hold=3)
        board, push = at(0.5), at(0.58)
        on = (sum(RAFT_X) / 6 - 0.15, -0.1, 0.14)
        key(you.root, "location", board, (0.35, -0.1, _sand_z(0.35, -0.1)))
        key(you.root, "location", board + 8, on)
        you.jump(board, 0.3, fps)
        _paddle(you)
        drift = Vector((3.0, 0.4, 0.0))
        key(raft, "location", push, (0, 0, 0))
        key(raft, "location", f1, tuple(drift))
        key(you.root, "location", push, on)
        key(you.root, "location", f1, tuple(Vector(on) + drift))
        for k, f in enumerate(range(push, f1 + 1, 10)):
            key(
                raft,
                "rotation_euler",
                f,
                (math.radians(1.5 * math.sin(k * 1.7)), math.radians(1.5 * math.cos(k * 1.3)), 0),
            )
            key(you.arms["R"], "rotation_euler", f, (math.radians(70 if k % 2 else 15), 0, math.radians(20)))
        water = F.water_mat()
        for k in range(4):  # the wake
            f = push + 8 + 8 * k
            x = 1.5 + 0.75 * k
            ring = _ring(f"sv_wake{k}", _m("foam", "#f6fdff", 0.6), (x, -0.1, 0.0), 0.5, 0.02, 0.3)
            key(ring, "scale", f - 1, (0.001,) * 3)
            key(ring, "scale", f, (0.3, 0.3, 0.3))
            key(ring, "scale", f + 16, (1.6, 1.6, 0.3))
            key(ring, "scale", f + 20, (0.001,) * 3)
            splash = W.spheres(
                f"sv_splash{k}",
                water,
                [(x + 0.2 * math.cos(a), -0.1 + 0.2 * math.sin(a), 0.08, 0.03, 0.03, 0.04) for a in range(5)],
            )
            key(splash, "scale", f - 1, (0.001,) * 3)
            key(splash, "scale", f, (1, 1, 1))
            key(splash, "scale", f + 5, (0.001,) * 3)
        cam = _camera(scene, (2.4, -6.2, 1.7), (2.1, 0.2, 0.45), 26, f0, f1, 0.1)
        S._dof(cam, you.root, 8.0)
        return you
    # hook (and any other stage shown here): alone on a tiny island, sea all around
    you = S._you((0.15, -0.2, _sand_z(0.15, -0.2)), FACE_CAM, f0)
    you.look_at(at(0.12), (-3.0, -3.0, 1.0))
    you.look_at(at(0.45), (3.0, -3.0, 1.0))
    _bubble("sv_b_where", (0.15, -0.2, 1.75), "?", at(0.55), "#7b52c9")
    cam = _camera(scene, (3.0, -6.8, 3.3), (0.0, 0.0, 0.95), 30, f0, f1, 0.3)
    S._dof(cam, you.root, 9.0)
    return you


# ================================================================ zone 2: the mud field


def _hut(f0, f1, sink):
    """A little wooden hut standing in the mud, sinking and tilting over the shot (sink: (z at f0, z at f1))."""
    hx, hy = HUT
    hut = P._empty("sv_hut", (hx, hy, 0.0))
    planks = F.tex_mat("sv_planks", "#b07d4f", "#8c5e37", scale=9.0, rough=0.75, bump=0.25, kind="wave")
    dark = F.tex_mat("sv_door", "#6d4428", "#57341d", scale=9.0, rough=0.7, bump=0.2, kind="wave")
    walls = _box("sv_hut_walls", planks, hx - 1.1, hx + 1.1, hy - 0.95, hy + 0.95, -1.5, 1.7)
    door = _box("sv_hut_door", dark, hx - 0.32, hx + 0.32, hy - 0.99, hy - 0.94, 0.0, 1.25)
    glow = _box(
        "sv_hut_window", _m("hut_glow", "#ffe2a0", 0.4, emit=2.0), hx + 0.45, hx + 0.85, hy - 0.98, hy - 0.94, 0.75, 1.2
    )
    frame = P._mesh_object(
        "sv_hut_frame",
        [
            (
                _m("hut_trim", "#f3efe6", 0.5),
                [
                    ((hx + 0.65, hy - 0.99, 0.72), (0.48, 0.04, 0.05)),
                    ((hx + 0.65, hy - 0.99, 1.2), (0.48, 0.04, 0.05)),
                    ((hx + 0.65, hy - 0.99, 0.72), (0.04, 0.04, 0.5)),
                ],
            )
        ],
    )
    chimney = _box(
        "sv_hut_chimney",
        F.tex_mat("sv_brick", "#a8553d", "#8a4130", scale=12.0, rough=0.8, bump=0.3),
        hx + 0.45,
        hx + 0.8,
        hy + 0.1,
        hy + 0.45,
        1.9,
        2.7,
    )
    W._gable("sv_hut_roof", hx, hy, 2.2, 1.9, 1.7, 0.8, "#a33f2f")
    roof = bpy.data.objects["sv_hut_roof"]
    knob = W.spheres(
        "sv_hut_knob", _m("brass", "#d4a83a", 0.3, metal=1.0), [(hx + 0.2, hy - 1.0, 0.62, 0.03, 0.03, 0.03)]
    )
    for ob in (walls, door, glow, frame, chimney, roof, knob):
        _keep(ob, hut)
        if ob.type == "MESH" and ob is not roof:
            P._bevel(ob, 0.015)
    key(hut, "location", f0, (hx, hy, sink[0]))
    key(hut, "location", f1, (hx, hy, sink[1]))
    key(hut, "rotation_euler", f0, (math.radians(-2 * sink[0]), math.radians(-6 * sink[0]), 0))
    key(hut, "rotation_euler", f1, (math.radians(-2 * sink[1]), math.radians(-6 * sink[1]), 0))
    ooze = _m("ooze", "#3c2a1c", 0.15)
    W.spheres("sv_hut_ooze", ooze, [(hx, hy, 0.0, 1.55, 1.35, 0.05)], 3)
    for k in range(5):
        bub = W.spheres(f"sv_glug{k}", ooze, [(hx - 1.2 + 0.6 * k, hy - 1.15 - 0.1 * (k % 2), 0.02, 0.06, 0.06, 0.05)])
        _blink(bub, f0, f1, 16, 3 * k)
    return hut


def _field(f0, f1) -> None:
    """Mud between two grassy banks: reeds, puddles, bubbles, a warning sign."""
    mud = F.tex_mat("sv_mud", "#77583e", "#3a281a", scale=2.6, rough=0.55, bump=0.9)
    b = _bsdf(mud)
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = 0.2, 0.3
    grass = F.tex_mat("sv_grass", "#78b85a", "#5c9a44", scale=5.0, rough=0.9, bump=0.2)
    soil = F.tex_mat("sv_soil", "#7a5638", "#5b3e26", scale=4.0, rough=0.95, bump=0.4)
    _box("sv_mud", mud, MUD[0] - 0.2, MUD[1] + 0.2, -8, 16, -0.5, 0.0)
    _box("sv_bank_l", grass, -18, MUD[0], -8, 16, -0.5, BANK)
    _box("sv_bank_r", grass, MUD[1], 18, -8, 16, -0.5, BANK)
    _box("sv_edge_l", soil, MUD[0], MUD[0] + 0.08, -8, 16, -0.3, BANK - 0.03)
    _box("sv_edge_r", soil, MUD[1] - 0.08, MUD[1], -8, 16, -0.3, BANK - 0.03)
    tufts, reeds, heads = [], [], []
    for k in range(260):
        t = (k * 0.618034) % 1.0
        side = -1 if k % 2 else 1
        x = (MUD[0] - 0.2 - 7 * t) if side < 0 else (MUD[1] + 0.2 + 7 * t)
        y = -4 + 18 * ((k * 0.381966) % 1.0)
        tufts.append((x, y, BANK, 0.03, 0.0, 0.12 + 0.08 * ((k * 0.7) % 1)))
    for k in range(40):
        side = -1 if k % 2 else 1
        x = (MUD[0] - 0.05 + 0.12 * math.sin(k)) if side < 0 else (MUD[1] + 0.05 + 0.12 * math.sin(k))
        y = -3 + 0.45 * k
        h = 0.8 + 0.4 * ((k * 0.618) % 1)
        reeds.append((x, y, 0.0, 0.018, 0.008, h))
        if k % 3 == 0:
            heads.append((x, y, h - 0.1, 0.035, 0.035, 0.1))
    W.cones("sv_tufts", F.tex_mat("sv_blade", "#5aa845", "#86cf5f", scale=30.0, rough=0.7, bump=0.0), tufts, 4)
    W.cones("sv_reeds", _m("reed", "#7f9a4a", 0.7), reeds, 5)
    W.spheres("sv_cattails", _m("cattail", "#6b4325", 0.8), heads, 1)
    puddle = _clear("puddle", "#5e4b37", 0.03, ior=1.33, coat=0.8)
    _bsdf(puddle).inputs["Transmission Weight"].default_value = 0.4
    W.spheres(
        "sv_puddles",
        puddle,
        [
            (x, y, 0.0, rx, ry, 0.015)
            for x, y, rx, ry in (
                (-1.2, -1.2, 0.6, 0.35),
                (1.4, 2.6, 0.5, 0.4),
                (-0.4, 3.8, 0.7, 0.3),
                (0.8, -0.3, 0.3, 0.2),
            )
        ],
    )
    for k in range(8):
        x, y = MUD[0] + 0.8 + 0.85 * k, -0.9 + 1.7 * ((k * 0.618) % 1.0) + (1.6 if k % 2 else 0)
        bub = W.spheres(f"sv_bubble{k}", _m("ooze", "#3c2a1c", 0.15), [(x, y, 0.01, 0.05, 0.05, 0.04)])
        _blink(bub, f0, f1, 20, 5 * k)
    wood = F.tex_mat("sv_post", "#9c6b3f", "#7a5030", scale=14.0, rough=0.6, bump=0.15, kind="wave")
    sx, sy = MUD[0] - 0.9, 2.2
    W.cones("sv_signpost", wood, [(sx, sy, BANK - 0.1, 0.04, 0.04, 1.3)], 10)
    board = _box(
        "sv_signboard",
        F.tex_mat("sv_signwood", "#e2c18f", "#c9a46e", scale=10.0, rough=0.6, bump=0.1, kind="wave"),
        sx - 0.42,
        sx + 0.42,
        sy - 0.07,
        sy - 0.03,
        0.9,
        1.3,
    )
    P._bevel(board, 0.01)
    S._text("sv_sign_txt", (sx, sy - 0.075, 1.1), "¡BARRO!", 0.17, "#7a2418")


def _planks(name, x0, y):
    wood = F.tex_mat("sv_plank", "#d1a46c", "#b08250", scale=8.0, rough=0.7, bump=0.15, kind="wave")
    ob = _box(name, wood, -0.62, 0.62, -0.25, 0.25, 0.0, 0.05)
    ob.location = (x0, y, 0.0)
    P._bevel(ob, 0.012)
    return ob


def _mud(stage, scene, f0, f1, at, fps):
    W.sky(scene, "#ece6d2", "#9cb4c8", sun=2.4, sun_dir=(42, -40))
    _field(f0, f1)
    stack = [_planks(f"sv_stack{k}", MUD[0] - 1.2, -0.5) for k in range(5 if stage == "mud" else 0)]
    for k, ob in enumerate(stack):
        ob.location.z = BANK + 0.05 * k
        ob.rotation_euler.z = 0.05 * math.sin(3 * k)
    if stage == "mud":  # you step off the bank and sink to your knees (close up, low)
        _hut(f0, f1, (-0.2, -0.6))
        kx = MUD[0] + 1.4
        you = S._you((MUD[0] - 1.0, 0.6, BANK), math.radians(-90), f0)
        _walk(you, f0, at(0.25), (MUD[0] - 1.0, 0.6), (kx, 0.6), fps, BANK, 0.0)
        key(you.root, "location", at(0.28), (kx, 0.6, 0.0))
        key(you.root, "location", at(0.62), (kx, 0.6, -0.42))
        key(you.root, "location", f1, (kx, 0.6, -0.47))
        you.raise_arm(at(0.36), at(0.42), "R", hold=f1 - at(0.42))
        you.raise_arm(at(0.38), at(0.44), "L", hold=f1 - at(0.44))
        ooze = _m("ooze", "#3c2a1c", 0.15)
        splat = _ring("sv_splat", F.tex_mat("sv_mud", "#77583e", "#3a281a"), (kx, 0.6, -0.01), 0.3, 0.07, 0.35)
        key(splat, "scale", at(0.27), (0.3, 0.3, 0.5))
        key(splat, "scale", f1, (1.3, 1.3, 0.5))
        for k in range(8):  # mud flying up as you step in
            clod = W.spheres(f"sv_clod{k}", F.tex_mat("sv_mud", "#6e513a", "#3f2c1d"), [(0, 0, 0, 0.035, 0.035, 0.03)])
            a = k * 0.785
            f = at(0.27)
            key(clod, "scale", f - 1, (0.001,) * 3)
            key(clod, "scale", f, (1, 1, 1))
            key(clod, "location", f, (kx, 0.6, 0.05))
            key(clod, "location", f + 5, (kx + 0.3 * math.cos(a), 0.6 + 0.3 * math.sin(a), 0.35))
            key(clod, "location", f + 10, (kx + 0.45 * math.cos(a), 0.6 + 0.45 * math.sin(a), 0.0))
            key(clod, "scale", f + 12, (0.001,) * 3)
        cam = _camera(scene, (MUD[0] + 2.2, -1.9, 0.55), (kx, 0.9, 0.35), 30, f0, f1, 0.15)
        S._dof(cam, you.root, 3.5)
        return you
    if stage == "boards":  # planks down one after another: your weight spreads out and you walk across
        _hut(f0, f1, (-0.6, -1.1))
        xs = [MUD[0] + 0.6 + 1.2 * k for k in range(6)]
        t0, t1, sx, ex = 0.12, 0.86, MUD[0] - 0.8, MUD[1] + 0.7
        you = S._you((sx, 0.6, BANK), math.radians(-90), f0)
        _walk(you, at(t0), at(t1), (sx, 0.6), (ex, 0.6), fps, BANK, BANK)
        ooze = _m("ooze", "#3c2a1c", 0.15)
        for k, x in enumerate(xs):
            tl = 0.06 + 0.11 * k
            f = at(tl)
            hand = sx + max(0.0, tl - 0.05 - t0) / (t1 - t0) * (ex - sx) + 0.4
            plank = _planks(f"sv_plank{k}", x, 0.6)
            key(plank, "scale", f - 9, (0.001,) * 3)
            key(plank, "scale", f - 8, (1, 1, 1))
            key(plank, "location", f - 8, (hand, 0.6, 0.85))
            key(plank, "rotation_euler", f - 8, (0, math.radians(-25), 0))
            key(plank, "location", f, (x, 0.6, 0.0))
            key(plank, "rotation_euler", f, (0, 0, 0))
            key(plank, "location", f1, (x, 0.6, -0.025))
            you.reach(f - 10, f - 7, "R", hold=2)
            ring = _ring(f"sv_psplat{k}", ooze, (x, 0.6, 0.0), 0.7, 0.04, 0.4)
            ring.scale = (1.0, 0.45, 0.4)
            key(ring, "scale", f - 1, (0.001,) * 3)
            key(ring, "scale", f, (0.8, 0.4, 0.4))
            key(ring, "scale", f + 10, (1.15, 0.6, 0.4))
        _bubble("sv_b_ok", (ex, 0.6, 1.85), "!", at(0.88), "#2e9d4f")
        you.raise_arm(at(0.88), at(0.93), "R", hold=f1 - at(0.93))
        rig = P._empty("sv_track", (sx + 1.6, 0, 0))
        key(rig, "location", at(t0), (sx + 1.6, 0, 0))
        key(rig, "location", at(t1), (ex - 1.0, 0, 0))
        set_interpolation(rig, "LINEAR")
        cam = _camera(scene, (0.3, -3.9, 3.5), (0.5, 1.5, 0.0), 22, f0, f1, follow=rig)
        S._dof(cam, you.root, 9.0)
        return you
    _hut(f0, f1, (-0.3, -0.4))
    you = S._you((MUD[0] - 1.0, 0.6, BANK), FACE_CAM, f0)
    you.look_at(at(0.2), (0.0, 0.0, 0.5))
    cam = _camera(scene, (-1.2, -5.4, 3.3), (-1.0, 1.4, 0.2), 20, f0, f1, 0.1)
    S._dof(cam, you.root, 9.0)
    return you


# ================================================================ zone 3: the floor is lava


def _lava_mat(f0, f1):
    """Glowing lava with a darker crust that creeps across it."""
    m = bpy.data.materials.get("sv_lava")
    if m:
        return m
    m = P.mat("sv_lava", "#ff5a00", 0.45)
    b, nt = _bsdf(m), m.node_tree
    coord, noise, ramp = (
        nt.nodes.new("ShaderNodeTexCoord"),
        nt.nodes.new("ShaderNodeTexNoise"),
        nt.nodes.new("ShaderNodeValToRGB"),
    )
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 0.9, 6.0
    noise.inputs["Distortion"].default_value = 0.8
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.46, hex_to_linear("#1e0a05")
    els[1].position, els[1].color = 0.56, hex_to_linear("#b52200")
    hot = els.new(0.7)
    hot.color = hex_to_linear("#ff7a10")
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.2
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    _slide(nt, coord, noise, f0, f1, (0.35, -0.2, 0.25))
    return m


def _room(f0, f1) -> None:
    """A living room cut open at the front, its floor a lake of lava; the hall through the door on the right is safe."""
    x0, x1, y0, y1 = ROOM
    paper = F.tex_mat("sv_wallpaper", "#f5e6c6", "#eadab9", scale=20.0, rough=0.85, bump=0.05)
    cut = _m("cut", "#f4f1ea", 0.6)
    _box("sv_lava", _lava_mat(f0, f1), x0 - 0.2, x1 + 0.2, LAVA_Y0, y1, -0.12, 0.0)
    _box("sv_slab", cut, x0 - 0.2, x1 + 0.2, LAVA_Y0, y1, -0.6, -0.12)
    W.ground("#78b85a")
    bpy.data.objects["w_ground"].location.z = -0.5
    wh, wx = 5.0, (-1.3, 0.5)  # wall height, window x span
    back = [(a, b, c, d) for a, b, c, d in _minus((x0 - 0.2, x1 + 0.2, -0.12, wh), [(wx[0], wx[1], 1.0, 2.4)])]
    P._mesh_object("sv_back", [(paper, [(((a + b) / 2, y1 + 0.1, c), (b - a, 0.2, d - c)) for a, b, c, d in back])])
    _box("sv_left", paper, x0 - 0.2, x0, y0, y1 + 0.2, -0.12, wh)
    right = _minus((y0, y1 + 0.2, -0.12, wh), [(1.2, 2.4, -0.12, 2.2)])
    P._mesh_object("sv_right", [(paper, [((x1 + 0.1, (a + b) / 2, c), (0.2, b - a, d - c)) for a, b, c, d in right])])
    trim = _m("trim", "#ffffff", 0.45)
    P._mesh_object("sv_window", [(trim, [(((wx[0] + wx[1]) / 2, y1 + 0.05, 1.0), (wx[1] - wx[0] + 0.1, 0.3, 0.06)), (((wx[0] + wx[1]) / 2, y1 + 0.1, 2.38), (wx[1] - wx[0] + 0.1, 0.2, 0.06)),
                                         ((wx[0], y1 + 0.1, 1.0), (0.06, 0.2, 1.4)), ((wx[1], y1 + 0.1, 1.0), (0.06, 0.2, 1.4)), (((wx[0] + wx[1]) / 2, y1 + 0.1, 1.0), (0.04, 0.2, 1.4)), (((wx[0] + wx[1]) / 2, y1 + 0.1, 1.7), (wx[1] - wx[0], 0.2, 0.04))])])  # fmt: skip
    _box("sv_view", _m("view", "#a9dcff", 0.5, emit=1.4), -6, 6, y1 + 2.0, y1 + 2.1, -1, 6)
    W.spheres(
        "sv_view_tree",
        F.tex_mat("sv_bush", "#3f8f3a", "#2e6f2b", scale=8.0, rough=0.8, bump=0.3),
        [(-0.6, y1 + 1.6, 1.6, 0.9, 0.3, 0.9), (0.3, y1 + 1.7, 1.2, 0.7, 0.3, 0.7)],
    )
    curtain = F.tex_mat("sv_curtain", "#c0392b", "#9e2d22", scale=6.0, rough=0.9, bump=0.2, kind="wave")
    P._mesh_object(
        "sv_curtains",
        [
            (
                curtain,
                [
                    ((wx[0] - 0.2, y1 - 0.05, 0.6), (0.32, 0.08, 2.1)),
                    ((wx[1] + 0.2, y1 - 0.05, 0.6), (0.32, 0.08, 2.1)),
                ],
            )
        ],
    )
    # the hall, safe floor
    floor = _floorboards("sv_hallfloor")
    _box("sv_hall_floor", floor, x1 + 0.2, x1 + 4.0, y0, y1 + 0.2, -0.6, 0.02)
    _box("sv_hall_back", paper, x1 + 0.2, x1 + 4.0, y1, y1 + 0.2, 0.02, wh)
    leaf = _box(
        "sv_door",
        F.tex_mat("sv_doorwood", "#f1ece2", "#e2dbcd", scale=8.0, rough=0.5, bump=0.05),
        0.0,
        1.15,
        -0.03,
        0.03,
        0.02,
        2.18,
    )
    leaf.location, leaf.rotation_euler = (x1 + 0.25, 1.2, 0.0), (0, 0, math.radians(-90))
    P._mesh_object(
        "sv_rail",
        [
            (
                trim,
                [((0, y1 - 0.02, 2.9), (2 * x1, 0.06, 0.08)), ((x0 + 0.02, (y0 + y1) / 2, 2.9), (0.06, y1 - y0, 0.08))],
            )
        ],
    )
    _light("sv_hall_light", (x1 + 1.6, 1.8, 2.4), 80)
    # furniture
    fabric = F.tex_mat("sv_sofa", "#3f938d", "#2f7671", scale=40.0, rough=0.95, bump=0.25)
    sofa = P._mesh_object("sv_sofa", [(fabric, [((-2.6, 3.35, -0.1), (2.0, 1.1, 0.52)), ((-2.6, 3.78, 0.42), (2.0, 0.34, 0.58)), ((-3.65, 3.35, -0.1), (0.2, 1.1, 0.8)), ((-1.55, 3.35, -0.1), (0.2, 1.1, 0.8))]),
                                          (F.tex_mat("sv_seat", "#4aa39c", "#3a8882", scale=40.0, rough=0.95, bump=0.25), [((-3.07, 3.2, 0.42), (0.92, 0.8, 0.13)), ((-2.13, 3.2, 0.42), (0.92, 0.8, 0.13))])])  # fmt: skip
    P._bevel(sofa, 0.05, 3)
    wood = F.tex_mat("sv_wood", "#a8743f", "#8a5a2e", scale=10.0, rough=0.5, bump=0.1, kind="wave")
    table = P._mesh_object("sv_table", [(wood, [((0.1, 2.0, 0.42), (1.2, 0.7, 0.06))])])
    P._bevel(table, 0.02)
    W.cones("sv_table_legs", wood, [(x, y, -0.1, 0.03, 0.03, 0.52) for x in (-0.42, 0.62) for y in (1.72, 2.28)], 8)
    W.cones("sv_mug", _m("mug", "#e94e77", 0.4), [(-0.35, 1.78, 0.48, 0.045, 0.045, 0.1)], 16)
    _box("sv_book", _m("book", "#3867d6", 0.6), 0.38, 0.62, 2.12, 2.3, 0.48, 0.52)
    W.cones(
        "sv_stool",
        F.tex_mat("sv_ochre", "#e3a33b", "#c98a2a", scale=40.0, rough=0.95, bump=0.25),
        [(2.25, 1.2, -0.1, 0.33, 0.31, 0.54)],
        28,
    )
    arm = F.tex_mat("sv_ochre", "#e3a33b", "#c98a2a")
    chair = P._mesh_object(
        "sv_armchair",
        [
            (
                arm,
                [
                    ((2.9, 3.4, -0.1), (1.0, 0.9, 0.52)),
                    ((2.9, 3.78, 0.42), (1.0, 0.25, 0.55)),
                    ((2.45, 3.4, -0.1), (0.15, 0.9, 0.75)),
                    ((3.35, 3.4, -0.1), (0.15, 0.9, 0.75)),
                ],
            )
        ],
    )
    P._bevel(chair, 0.05, 3)
    shelf = P._mesh_object("sv_shelf", [(wood, [((1.5, 4.05, -0.1), (1.2, 0.3, 0.05)), ((1.5, 4.05, 0.6), (1.2, 0.3, 0.04)), ((1.5, 4.05, 1.25), (1.2, 0.3, 0.04)), ((1.5, 4.05, 1.9), (1.2, 0.3, 0.04)),
                                                 ((0.92, 4.05, -0.1), (0.04, 0.3, 2.04)), ((2.08, 4.05, -0.1), (0.04, 0.3, 2.04))])])  # fmt: skip
    P._bevel(shelf, 0.01)
    colours = ("#e74c3c", "#3498db", "#f1c40f", "#2ecc71", "#9b59b6", "#e67e22")
    for k, z in enumerate((0.64, 1.29)):
        books = [((1.0 + 0.11 * j + 0.05, 4.05, z), (0.09, 0.22, 0.42 - 0.06 * (j % 3))) for j in range(9)]
        P._mesh_object(f"sv_books{k}", [(_m(f"book{c}", colours[c], 0.6), books[c::6]) for c in range(6)])
    W.spheres("sv_shelf_plant", F.tex_mat("sv_bush", "#3f8f3a", "#2e6f2b"), [(1.5, 4.05, 2.15, 0.22, 0.16, 0.2)])
    W.cones(
        "sv_shelf_pot",
        F.tex_mat("sv_clay", "#c8693a", "#a9532c", scale=12.0, rough=0.7, bump=0.2),
        [(1.5, 4.05, 1.94, 0.1, 0.13, 0.16)],
        16,
    )
    W.cones("sv_lamp", _m("lamp_pole", "#333333", 0.3, metal=0.8), [(-3.85, 1.5, -0.1, 0.03, 0.03, 1.7)], 10)
    W.cones("sv_shade", _m("shade", "#fff3d6", 0.6, emit=1.2), [(-3.85, 1.5, 1.55, 0.26, 0.16, 0.32)], 24)
    _light("sv_lamp_light", (-3.85, 1.5, 1.6), 40)
    P._mesh_object(
        "sv_pictures",
        [(trim, [((2.9, y1 - 0.02, 1.35), (0.8, 0.04, 0.62)), ((-3.3, y1 - 0.02, 1.5), (0.6, 0.04, 0.8))])],
    )
    P._mesh_object(
        "sv_canvas",
        [
            (_m("canvas_a", "#7ec8e3", 0.7), [((2.9, y1 - 0.05, 1.41), (0.68, 0.02, 0.5))]),
            (_m("canvas_b", "#f6d365", 0.7), [((-3.3, y1 - 0.05, 1.56), (0.48, 0.02, 0.68))]),
        ],
    )
    W.spheres("sv_canvas_sun", _m("canvas_sun", "#ffb347", 0.6), [(2.75, y1 - 0.07, 1.8, 0.09, 0.01, 0.09)])
    for k, (x, y) in enumerate(
        ((-2.0, 0.6), (1.0, 0.3), (-0.9, -0.6), (3.3, 0.2), (0.6, 3.1), (-3.6, -0.5), (2.0, 2.6), (-1.6, 1.3))
    ):
        bub = W.spheres(f"sv_lbub{k}", _lava_mat(f0, f1), [(x, y, 0.0, 0.08, 0.08, 0.07)])
        _blink(bub, f0, f1, 18, 4 * k, 1.0)
    steam = _see_through("steam", "#ffffff", 0.18)
    for k in range(6):
        puff = W.spheres(f"sv_steam{k}", steam, [(0, 0, 0, 0.12, 0.12, 0.12)], 1)
        x, y = -3.0 + 1.3 * k, 0.4 + 0.5 * (k % 3)
        for f in range(f0 + 4 * k, f1 - 14, 24):
            key(puff, "location", f, (x, y, 0.05))
            key(puff, "location", f + 24, (x + 0.15, y, 1.2))
            key(puff, "scale", f, (0.4, 0.4, 0.4))
            key(puff, "scale", f + 22, (1.6, 1.6, 1.6))
            key(puff, "scale", f + 24, (0.001,) * 3)
    for k, (x, y) in enumerate(((-2.0, 0.8), (2.0, 0.8), (0.0, 3.0))):
        _light(f"sv_lava_glow{k}", (x, y, 0.35), 90, colour=(1.0, 0.45, 0.12), size=0.6)


def _cushion(name, colour):
    ob = _box(
        name,
        F.tex_mat(f"sv_cush_{colour[1:]}", colour, colour, scale=50.0, rough=0.95, bump=0.25),
        -0.29,
        0.29,
        -0.29,
        0.29,
        -0.04,
        0.12,
    )
    P._bevel(ob, 0.06, 3)
    return ob


def _lava(stage, scene, f0, f1, at, fps):
    W.sky(scene, "#fff1d6", "#8fc3ff", sun=2.8, sun_dir=(50, -30))
    _room(f0, f1)
    colours = ("#ff6f91", "#4dabf7", "#ffd43b")
    if stage == "lava":  # standing on the sofa, you throw the sofa cushions down to make a path
        you = S._you((-2.4, 3.15, 0.55), _yaw((-2.4, 3.15), HOPS[6]), f0)
        _bubble("sv_b_lava", (-2.4, 3.15, 2.2), "!", at(0.06), "#e8590c", until=at(0.3))
        for k, h in enumerate(CUSHIONS):
            x, y, _z = HOPS[h]
            c = _cushion(f"sv_cushion{k}", colours[k])
            f = at(0.24 + 0.17 * k)
            start = (-3.05 + 0.45 * k, 3.72, 0.95)
            c.location, c.rotation_euler = start, (math.radians(70), 0, 0)
            you.reach(f - 8, f - 2, "R" if k % 2 == 0 else "L", hold=2)
            key(c, "location", f - 3, start)
            key(c, "rotation_euler", f - 3, (math.radians(70), 0, 0))
            key(c, "location", f + 4, ((start[0] + x) / 2, (start[1] + y) / 2, 1.75))
            key(c, "location", f + 11, (x, y, 0.0))
            key(c, "rotation_euler", f + 11, (0, 0, math.radians(20 * k)))
            for j, g in enumerate(range(f + 15, f1 + 1, 8)):
                key(c, "location", g, (x, y, -0.025 if j % 2 == 0 else 0.0))
        cam = _camera(scene, (-0.5, -2.0, 4.8), (-0.4, 2.3, 0.3), 20, f0, f1, 0.1)
        S._dof(cam, you.root, 9.0)
        return you
    cushions = []
    for k, h in enumerate(CUSHIONS):
        x, y, _z = HOPS[h]
        c = _cushion(f"sv_cushion{k}", colours[k])
        c.location, c.rotation_euler = (x, y, 0.0), (0, 0, math.radians(20 * k))
        cushions.append(c)
    if stage == "hop":  # close, low and following: cushion, table, cushion, stool, cushion, the hall
        you = S._you(HOPS[0], _yaw(HOPS[0], HOPS[1]), f0)
        rig = P._empty("sv_track", (HOPS[0][0], HOPS[0][1], 0.0))
        n = len(HOPS) - 1
        span = (0.06, 0.82)
        d = (span[1] - span[0]) / n
        for i in range(n):
            a, b = HOPS[i], HOPS[i + 1]
            s, m, e = at(span[0] + d * i), at(span[0] + d * (i + 0.45)), at(span[0] + d * (i + 0.8))
            you.set_yaw(s, _yaw(a, b), turn_frames=3)
            key(you.root, "location", s, a)
            key(you.root, "location", m, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(a[2], b[2]) + 0.45))
            key(you.root, "location", e, b)
            key(rig, "location", s, (a[0], a[1], 0.0))
            key(rig, "location", e, (b[0], b[1], 0.0))
            for side, sign in (("L", -1), ("R", 1)):
                key(you.arms[side], "rotation_euler", s, (math.radians(-20), 0, 0))
                key(you.arms[side], "rotation_euler", m, (math.radians(140), 0, math.radians(20 * sign)))
                key(you.arms[side], "rotation_euler", e, (math.radians(20), 0, 0))
                key(you.legs[side], "rotation_euler", s, (0, 0, 0))
                key(you.legs[side], "rotation_euler", m, (math.radians(35), 0, 0))
                key(you.legs[side], "rotation_euler", e, (0, 0, 0))
            if i + 1 in CUSHIONS:
                c = cushions[CUSHIONS.index(i + 1)]
                key(c, "location", e - 1, (b[0], b[1], 0.0))
                key(c, "location", e + 3, (b[0], b[1], -0.06))
                key(c, "location", e + 8, (b[0], b[1], 0.0))
        set_interpolation(rig, "LINEAR")
        you.raise_arm(at(0.86), at(0.9), "R", hold=f1 - at(0.9))
        you.raise_arm(at(0.86), at(0.9), "L", hold=f1 - at(0.9))
        cam = _camera(scene, (0.9, -2.5, 0.8), (0.0, 0.4, 0.35), 24, f0, f1, follow=rig)
        S._dof(cam, you.root, 4.0)
        return you
    you = S._you((-2.4, 3.15, 0.55), FACE_CAM, f0)
    you.look_at(at(0.2), (2.0, 0.0, 0.5))
    cam = _camera(scene, (-0.5, -2.0, 4.8), (-0.4, 2.3, 0.3), 20, f0, f1, 0.1)
    S._dof(cam, you.root, 9.0)
    return you


# ================================================================ zone 4: the school at night


def _checker(name, c1, c2, scale):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = P.mat(name, c1, 0.35)
    nt, b = m.node_tree, _bsdf(m)
    coord, chk = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = scale
    chk.inputs["Color1"].default_value, chk.inputs["Color2"].default_value = hex_to_linear(c1), hex_to_linear(c2)
    nt.links.new(coord.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], b.inputs["Base Color"])
    return m


def _classroom(f0, f1):
    """A classroom cut open at the front: desks and chairs, chalkboard and clock, teacher's desk with a globe,
    two windows with the moon outside, a locked door to the dark corridor. Returns the door (it pivots on its
    hinge)."""
    x0, x1, y0, wh = -4.2, 4.2, -1.0, 5.0
    paint = F.tex_mat("sv_schoolwall", "#dfe8cf", "#d0dbbf", scale=14.0, rough=0.85, bump=0.05)
    cut = _m("cut", "#f4f1ea", 0.6)
    _box("sv_floor", _checker("sv_tiles", "#d8d2c2", "#b9b2a1", 10.0), x0, x1, y0, BACK, -0.1, 0.0)
    _box("sv_floor_slab", cut, x0 - 0.2, x1 + 0.2, y0, BACK + 0.2, -0.6, -0.1)
    back = _minus((x0 - 0.2, x1 + 0.2, -0.1, wh), [(DOOR[0], DOOR[1], -0.1, 2.15)])
    P._mesh_object("sv_back", [(paint, [(((a + b) / 2, BACK + 0.1, c), (b - a, 0.2, d - c)) for a, b, c, d in back])])
    left = _minus((y0, BACK + 0.2, -0.1, wh), [(a, b, SILL[0], SILL[1]) for a, b in WINDOWS])
    P._mesh_object("sv_left", [(paint, [((x0 - 0.1, (a + b) / 2, c), (0.2, b - a, d - c)) for a, b, c, d in left])])
    _box("sv_right", paint, x1, x1 + 0.2, y0, BACK + 0.2, -0.1, wh)
    trim = _m("trim", "#ffffff", 0.45)
    bars = []
    for a, b in WINDOWS:
        m = (a + b) / 2
        bars += [((x0 - 0.1, m, SILL[0] - 0.05), (0.32, b - a + 0.1, 0.06)), ((x0 - 0.1, m, SILL[1] - 0.03), (0.22, b - a + 0.1, 0.06)),
                 ((x0 - 0.1, a, SILL[0]), (0.22, 0.06, SILL[1] - SILL[0])), ((x0 - 0.1, b, SILL[0]), (0.22, 0.06, SILL[1] - SILL[0])),
                 ((x0 - 0.1, m, SILL[0]), (0.22, 0.04, SILL[1] - SILL[0])), ((x0 - 0.1, m, (SILL[0] + SILL[1]) / 2), (0.22, b - a, 0.04))]  # fmt: skip
    P._mesh_object("sv_window_frames", [(trim, bars)])
    _box(
        "sv_glass",
        _see_through("glass", "#a9c2e0", 0.06),
        x0 - 0.12,
        x0 - 0.08,
        WINDOWS[0][0],
        WINDOWS[1][1],
        SILL[0],
        SILL[1],
    )
    # chalkboard, chalk, clock
    _box(
        "sv_board",
        F.tex_mat("sv_chalkboard", "#2f4b3b", "#263e31", scale=6.0, rough=0.9, bump=0.05),
        -1.7,
        1.7,
        BACK - 0.06,
        BACK,
        1.0,
        2.25,
    )
    wood = F.tex_mat("sv_wood", "#a8743f", "#8a5a2e", scale=10.0, rough=0.5, bump=0.1, kind="wave")
    P._mesh_object(
        "sv_board_frame",
        [
            (
                wood,
                [
                    ((0, BACK - 0.05, 0.94), (3.5, 0.12, 0.06)),
                    ((0, BACK - 0.03, 2.25), (3.5, 0.06, 0.06)),
                    ((-1.73, BACK - 0.03, 1.0), (0.06, 0.06, 1.25)),
                    ((1.73, BACK - 0.03, 1.0), (0.06, 0.06, 1.25)),
                ],
            )
        ],
    )
    S._text("sv_chalk1", (-0.75, BACK - 0.07, 1.85), "2 + 2 = 4", 0.26, "#f4f4ee")
    S._text("sv_chalk2", (0.85, BACK - 0.07, 1.4), "ABC", 0.3, "#f4f4ee")
    W.spheres("sv_chalk_sun", _m("chalk_y", "#ffe680", 0.9), [(-1.15, BACK - 0.07, 1.3, 0.13, 0.01, 0.13)])
    clock = W.cones("sv_clock", _m("clock", "#fbfbf7", 0.4), [(0, 0, 0, 0.24, 0.24, 0.04)], 32)
    clock.rotation_euler, clock.location = (math.radians(90), 0, 0), (0, BACK - 0.01, 2.65)
    _ring("sv_clock_rim", _m("clock_rim", "#333333", 0.4), (0, BACK - 0.03, 2.65), 0.24, 0.02).rotation_euler = (
        math.radians(90),
        0,
        0,
    )
    P._mesh_object(
        "sv_clock_hands",
        [
            (
                _m("clock_rim", "#333333", 0.4),
                [((0, BACK - 0.06, 2.65), (0.02, 0.01, 0.16)), ((0.05, BACK - 0.06, 2.62), (0.12, 0.01, 0.02))],
            )
        ],
    )
    # desks, chairs, backpacks
    top = F.tex_mat("sv_desk", "#d9b27c", "#c49a62", scale=8.0, rough=0.5, bump=0.05, kind="wave")
    steel = _m("steel", "#8a939b", 0.35, metal=0.9)
    plastic = _m("chair", "#3b7dd8", 0.45)
    tops, legs, seats = [], [], []
    for x, y in DESKS:
        tops.append(((x, y, 0.7), (0.9, 0.55, 0.04)))
        legs += [(x + sx * 0.4, y + sy * 0.22, 0.0, 0.018, 0.018, 0.7) for sx in (-1, 1) for sy in (-1, 1)]
        seats += [((x, y - 0.5, 0.42), (0.42, 0.4, 0.04)), ((x, y - 0.71, 0.46), (0.42, 0.03, 0.36))]
        legs += [(x + sx * 0.18, y - 0.5 + sy * 0.17, 0.0, 0.014, 0.014, 0.42) for sx in (-1, 1) for sy in (-1, 1)]
    desks = P._mesh_object("sv_desks", [(top, tops), (plastic, seats)])
    P._bevel(desks, 0.012)
    W.cones("sv_desk_legs", steel, legs, 8)
    bags = [(-2.2, 0.2, 0.47, "#e8590c"), (1.4, 1.5, 0.47, "#2b8a3e"), (-0.4, 2.8, 0.47, "#c2255c")]
    for k, (x, y, z, c) in enumerate(bags):
        bag = _box(f"sv_bag{k}", _m(f"bag{k}", c, 0.7), x - 0.16, x + 0.16, y - 0.1, y + 0.1, z, z + 0.32)
        P._bevel(bag, 0.06, 3)
    books = [((x + 0.15, y + 0.05, 0.74), (0.22, 0.3, 0.03)) for x, y in DESKS[::2]]
    P._mesh_object("sv_desk_books", [(_m("book_red", "#d6336c", 0.6), books)])
    # teacher's desk: globe, apple, books
    tx, ty = -2.7, 4.35
    tdesk = P._mesh_object(
        "sv_tdesk", [(wood, [((tx, ty, 0.0), (1.6, 0.75, 0.76)), ((tx, ty, 0.76), (1.7, 0.82, 0.05))])]
    )
    P._bevel(tdesk, 0.015)
    W.spheres(
        "sv_globe",
        F.tex_mat("sv_globe", "#3a86d6", "#4caf50", scale=3.0, rough=0.4, bump=0.0),
        [(tx + 0.5, ty, 1.12, 0.2, 0.2, 0.2)],
        3,
    )
    W.cones("sv_globe_stand", _m("brass", "#d4a83a", 0.3, metal=1.0), [(tx + 0.5, ty, 0.81, 0.09, 0.03, 0.12)], 16)
    W.spheres("sv_apple", _m("apple", "#d62828", 0.35), [(tx - 0.3, ty - 0.15, 0.87, 0.07, 0.07, 0.065)])
    _box("sv_tbooks", _m("book_blue", "#1971c2", 0.6), tx - 0.1, tx + 0.2, ty + 0.05, ty + 0.3, 0.81, 0.93)
    bunting = [((-3.6 + 0.6 * k, BACK - 0.03, 3.05), (0.36, 0.03, 0.36)) for k in range(13)]
    colours = ("#ff6b6b", "#ffd43b", "#69db7c", "#4dabf7", "#b197fc")
    P._mesh_object("sv_bunting", [(_m(f"card{c}", colours[c], 0.6), bunting[c::5]) for c in range(5)])
    P._mesh_object("sv_bunting_line", [(_m("string", "#666666", 0.6), [((0, BACK - 0.02, 3.4), (8.0, 0.01, 0.015))])])
    # posters on the right wall
    for k, (y, c) in enumerate(((0.8, "#ffd43b"), (2.2, "#74c0fc"), (3.6, "#ff8787"))):
        _box(f"sv_poster{k}", _m(f"poster{k}", c, 0.7), x1 - 0.02, x1, y - 0.4, y + 0.4, 1.2, 2.1)
    # the door to the corridor, locked
    door = P._empty("sv_door_hinge", (DOOR[0], BACK + 0.1, 0.0))
    leaf = _box(
        "sv_door",
        F.tex_mat("sv_doorwood", "#b5824f", "#98683a", scale=9.0, rough=0.6, bump=0.15, kind="wave"),
        DOOR[0] + 0.02,
        DOOR[1] - 0.02,
        BACK + 0.04,
        BACK + 0.12,
        0.0,
        2.13,
    )
    pane = _box(
        "sv_door_pane",
        _m("door_pane", "#2a3550", 0.1, emit=0.3),
        DOOR[0] + 0.3,
        DOOR[1] - 0.3,
        BACK + 0.03,
        BACK + 0.13,
        1.35,
        1.85,
    )
    knob = W.spheres(
        "sv_door_knob", _m("brass", "#d4a83a", 0.3, metal=1.0), [(DOOR[1] - 0.15, BACK + 0.01, 1.0, 0.04, 0.04, 0.04)]
    )
    for ob in (leaf, pane, knob):
        _keep(ob, door)
    _box("sv_corridor", _m("corridor", "#20283a", 0.9), DOOR[0] - 0.5, DOOR[1] + 0.5, BACK + 0.9, BACK + 1.0, -0.1, 2.6)
    return door


def _night_outside() -> None:
    """Outside the windows: dark lawn, trees, a street lamp, the moon and stars."""
    _box(
        "sv_lawn",
        F.tex_mat("sv_nightgrass", "#24412d", "#1b3323", scale=3.0, rough=0.95, bump=0.2),
        -80,
        -4.4,
        -40,
        60,
        -0.5,
        -0.02,
    )
    leaf = F.tex_mat("sv_nighttree", "#1f4a2c", "#163a22", scale=4.0, rough=0.9, bump=0.3)
    trunk = _m("trunk", "#3e2a1e", 0.8)
    for k, (x, y, s) in enumerate(((-11, 1.0, 1.4), (-14, 5.5, 1.8), (-9.5, 8.0, 1.2), (-16, -2.0, 1.6))):
        W.cones(f"sv_ntrunk{k}", trunk, [(x, y, 0.0, 0.18 * s, 0.14 * s, 2.2 * s)], 8)
        W.spheres(
            f"sv_ncrown{k}",
            leaf,
            [(x, y, 2.6 * s, 1.3 * s, 1.3 * s, 1.1 * s), (x + 0.6 * s, y, 2.2 * s, 0.9 * s, 0.9 * s, 0.8 * s)],
            2,
        )
    W.cones("sv_streetlamp", _m("lamp_pole", "#333333", 0.3, metal=0.8), [(-7.5, -0.6, 0.0, 0.06, 0.05, 3.2)], 10)
    W.spheres("sv_streetbulb", _m("streetbulb", "#ffd98a", 0.3, emit=8.0), [(-7.5, -0.6, 3.25, 0.16, 0.16, 0.12)])
    _light("sv_street_light", (-7.5, -0.6, 3.0), 260, size=0.2)
    W.spheres("sv_moon", _m("moon", "#fdf6dc", 0.6, emit=6.0), [(-70, 18, 26, 4.0, 4.0, 4.0)], 3)
    stars = [(-90, -40 + 100 * ((k * 0.618) % 1.0), 6 + 50 * ((k * 0.381) % 1.0), 0.12, 0.12, 0.12) for k in range(90)]
    W.spheres("sv_stars", _m("star", "#ffffff", 0.5, emit=10.0), stars, 1)


def _caretaker(at_xy, yaw, f0):
    guard = build_character("caretaker", CARETAKER, (at_xy[0], at_xy[1], 0.0), hat=False, scale=0.95)
    guard.set_yaw(f0, yaw, turn_frames=0)
    cap = _m("cap", "#1f2f4f", 0.6)
    crown = W.spheres("caretaker_cap", cap, [(0, 0, 0.3, 0.19, 0.2, 0.1)])
    brim = W.spheres("caretaker_brim", cap, [(0, 0.12, 0.27, 0.15, 0.13, 0.02)])
    for ob in (crown, brim):
        ob.parent = guard.neck
    gold = _m("keys", "#e9c46a", 0.25, metal=1.0)
    keys = P._mesh_object(
        "caretaker_keys",
        [
            (
                gold,
                [
                    ((0.0, 0.0, -0.78), (0.03, 0.02, 0.14)),
                    ((0.04, 0.0, -0.8), (0.03, 0.02, 0.12)),
                    ((-0.04, 0.0, -0.76), (0.03, 0.02, 0.13)),
                ],
            )
        ],
    )
    ring = _ring("caretaker_keyring", gold, (0, 0, -0.66), 0.05, 0.008)
    ring.rotation_euler = (math.radians(90), 0, 0)
    for ob in (keys, ring):
        ob.parent = guard.arms["R"]
    return guard


def _school(stage, scene, f0, f1, at, fps):
    W.sky(scene, "#1c2a4a", "#060a18", sun=0.25, sun_dir=(55, 70))
    bpy.data.objects["w_sun"].data.color = (0.6, 0.7, 1.0)
    door = _classroom(f0, f1)
    _night_outside()
    moon = bpy.data.objects.new("sv_moonlight", bpy.data.lights.new("sv_moonlight", "AREA"))
    moon.data.energy, moon.data.size, moon.data.color = 650, 5.0, (0.55, 0.68, 1.0)
    moon.location, moon.rotation_euler = (-6.5, 2.4, 2.8), (0, math.radians(-68), 0)
    moon.visible_camera = False
    bpy.context.scene.collection.objects.link(moon)
    fill = bpy.data.objects.new("sv_nightfill", bpy.data.lights.new("sv_nightfill", "AREA"))
    fill.data.energy, fill.data.size, fill.data.color = 140, 8.0, (0.45, 0.55, 0.9)
    fill.location = (0.0, -3.5, 4.5)
    fill.rotation_euler = (math.radians(35), 0, 0)
    bpy.context.scene.collection.objects.link(fill)
    if stage == "school":  # you wake at your desk: dark, everyone gone; the door is locked; the torch goes on
        start = (0.5, 1.5)
        you = S._you((*start, 0.0), 0.0, f0)
        key(you.neck, "rotation_euler", f0, (math.radians(45), 0, 0))
        key(you.neck, "rotation_euler", at(0.1), (math.radians(45), 0, 0))
        key(you.neck, "rotation_euler", at(0.16), (0, 0, 0))
        you.position = (*start, 0.0)
        _bubble("sv_b_dark", (start[0], start[1], 1.75), "?", at(0.16), "#7b52c9", until=at(0.3))
        mid, door_at = (0.5, 4.2), (DOOR[1] - 0.2, BACK - 0.45)
        you.walk(at(0.26), at(0.44), start, mid, fps)
        you.walk(at(0.45), at(0.56), mid, door_at, fps)
        you.set_yaw(at(0.58), 0.0, turn_frames=4)
        you.reach(at(0.56), at(0.6), "R", hold=at(0.74) - at(0.6))
        for k, f in enumerate(range(at(0.6), at(0.74), 3)):  # rattle: locked
            key(door, "rotation_euler", f, (0, 0, math.radians(0.8 if k % 2 else -0.4)))
        key(door, "rotation_euler", at(0.75), (0, 0, 0))
        _bubble("sv_b_locked", (door_at[0], door_at[1], 1.75), "!", at(0.66), "#e03131")
        spot, beam = _torch(you, "L")
        _switch(spot, beam, f0, False, first=True)
        you.reach(at(0.78), at(0.83), "L", hold=f1 - at(0.83))
        _switch(spot, beam, at(0.84), True)
        cam = _camera(scene, (0.3, -2.0, 4.8), (0.3, 2.8, 0.2), 20, f0, f1, 0.1)
        S._dof(cam, you.root, 9.0)
        return you
    if stage == "escape":  # close, over your shoulder at the window: S-O-S with the torch; the caretaker comes
        kx, ky = -3.55, sum(WINDOWS[0]) / 2
        you = S._you((kx, ky, 0.0), math.radians(90), f0)
        you.reach(f0, f0 + 4, "R", hold=at(0.8) - f0 - 4)
        key(
            you.arms["R"], "rotation_euler", f0 + 4, (math.radians(98), 0, math.radians(8))
        )  # aimed a bit up, out of the window
        key(you.arms["R"], "rotation_euler", at(0.8), (math.radians(98), 0, math.radians(8)))
        spot, beam = _torch(you, "R", beam_len=5.0)
        unit = max(2, int((f1 - f0) * 0.52 / 28))
        f, on = at(0.04), []
        for letter in ("...", "---", "..."):
            for sign in letter:
                length = unit if sign == "." else 3 * unit
                on.append((f, f + length))
                f += length + unit
            f += 2 * unit
        _switch(spot, beam, f0, False, first=True)
        for a, b in on:
            _switch(spot, beam, a, True)
            _switch(spot, beam, b, False)
        _switch(spot, beam, f + unit, True)
        cam_at = (-1.5, -0.45, 1.8)
        guard = _caretaker((-10.0, 5.0), _yaw((-10.0, 5.0), (-5.3, ky)), f0)
        guard.walk(at(0.48), at(0.76), (-10.0, 5.0), (-5.3, ky + 0.3), fps)
        gspot, gbeam = _torch(guard, "L", beam_len=2.5)
        _switch(gspot, gbeam, f0, False, first=True)
        _switch(gspot, gbeam, at(0.5), True, energy=140.0)
        guard.reach(at(0.5), at(0.54), "L", hold=at(0.78) - at(0.54))
        guard.set_yaw(at(0.8), _yaw((-5.3, ky), (kx, ky)), turn_frames=4)
        guard.raise_arm(at(0.8), at(0.85), "R", hold=f1 - at(0.85))
        _bubble("sv_b_keys", (-5.3, ky + 0.3, 2.35), "!", at(0.84), "#2e9d4f", towards=cam_at)
        you.wave(at(0.86), f1, "L")
        cam = _camera(scene, cam_at, (-4.9, ky + 0.45, 1.25), 26, f0, f1, 0.12)
        S._dof(cam, you.root, 5.0)
        return you
    you = S._you((0.5, 1.5, 0.0), FACE_CAM, f0)
    you.look_at(at(0.2), (-4.0, 1.3, 1.2))
    cam = _camera(scene, (0.3, -2.0, 4.8), (0.3, 2.8, 0.2), 20, f0, f1, 0.1)
    S._dof(cam, you.root, 9.0)
    return you


# ================================================================ the scene


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "hook")
    stage = stage if stage in STAGES else "hook"
    zone = params.get("zone") if params.get("zone") in ZONES else ZONE_OF[stage]
    if stage not in ZONES[zone]:
        stage = "look"  # another part of the story: you just look around this zone
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = ctx.fps

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    {"island": _island, "mud": _mud, "lava": _lava, "school": _school}[zone](stage, scene, f0, f1, at, fps)
    _detail_everyone()
