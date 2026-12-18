"""'¿Qué pasaría si intentaras coger las GALLETAS que esconde tu madre?' (Dec 18: a new look for the Spanish
channel, asked for by the owner: a little house cut open like a doll's house, so you see every room at once and
follow one plan after another; the story and the plans are our own). ONE jar of cookies on top of the tallest
kitchen cupboard, three plans:
  the cut-open house, the jar glowing on the top shelf (hook) -> plan A: a fishing rod through a hole in your
  bedroom floor -> you almost have it... but mum hears something -> plan B: a tower of boxes -> it wobbles and mum
  walks in -> plan C: you hide in a box and creep across the kitchen -> at last you open the jar... EMPTY -> mum was
  eating them on the sofa -> and in the end she gives you one (loop to the wide house).
params: stage (one of STAGES). The house is built here from boxes (render_engines/custom/parts.py).
"""

from __future__ import annotations

import math

import bpy
from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import HERO_COLOURS, _camera

STAGES = ("hook", "rod", "almost", "tower", "wobble", "box", "empty", "sofa", "share")

W2, D, H, SLAB = 6.0, 5.0, 3.4, 0.25  # half width, depth, storey height, floor thickness
UP = H + SLAB  # the upstairs floor level
CUP = Vector((5.0, 4.35, 0.0))  # the tall cupboard (centre of its base)
CUP_H = 2.6
JAR = Vector((CUP.x, CUP.y, CUP_H))  # base of the cookie jar on top of it
SOFA = Vector((-3.2, 3.9, 0.0))
MUM_COLOURS = {"body": "#8e5cd6", "accent": "#2f2a44", "hair": "#5a3420"}


def _m(name: str, colour: str, rough: float = 0.7, emit: float = 0.0):
    return P.mat(f"ck_{name}", colour, rough, emit=emit)


# ---------------------------------------------------------------- the house (the same in every scene)


def _house() -> None:
    white, wood, ext = _m("cut", "#f7f4ee", 0.8), _m("floor", "#b9814f", 0.6), _m("ext", "#e9dcc8", 0.9)
    kitchen, living, bedroom, hall = (
        _m("wall_k", "#f3ead2", 0.9),
        _m("wall_l", "#a9cbe8", 0.9),
        _m("wall_b", "#bfe3c4", 0.9),
        _m("wall_h", "#f2c9b4", 0.9),
    )
    slabs, floors = [], []
    for z in (0.0, UP, 2 * UP):
        slabs.append(((0, D / 2, z - SLAB), (2 * W2 + 0.4, D + 0.2, SLAB)))
        if z < 2 * UP:
            floors.append(((0, D / 2, z), (2 * W2, D, 0.03)))
    walls = {kitchen: [], living: [], bedroom: [], hall: []}
    for z, right, left in ((0.0, kitchen, living), (UP, bedroom, hall)):
        walls[right].append(((W2 / 2, D + 0.1, z), (W2, 0.2, H)))
        walls[left].append(((-W2 / 2, D + 0.1, z), (W2, 0.2, H)))
    cut = [((sx * (W2 + 0.1), D / 2, z), (0.2, D + 0.2, H)) for sx in (-1, 1) for z in (0.0, UP)]
    # the middle wall, with a doorway near the front on each floor
    cut += [((0, 3.4, z), (0.2, 3.2, H)) for z in (0.0, UP)] + [((0, 0.4, z), (0.2, 0.8, H)) for z in (0.0, UP)]
    cut += [((0, 1.4, z + 2.2), (0.2, 1.2, H - 2.2)) for z in (0.0, UP)]
    P._mesh_object("ck_house", [(white, slabs + cut), (wood, floors), *[(m, b) for m, b in walls.items()]])
    # a roof and the outside
    W._gable("ck_roof", 0.0, D / 2, 2 * W2 - 0.2, D - 0.6, 2 * UP - SLAB, 2.2, "#c0553d")
    P._mesh_object("ck_ext", [(ext, [((0, D + 0.5, -0.5), (2 * W2 + 0.6, 0.6, 2 * UP + 0.5))])])
    W.ground("#7cbf62")
    P._mesh_object("ck_base", [(_m("base", "#d9d4cb", 0.9), [((0, D / 2, -1.6), (2 * W2 + 0.6, D + 0.4, 1.6 - SLAB))])])
    _kitchen()
    _living()
    _bedroom()
    _hall()
    for x, z, e in ((3.0, H, 420), (-3.0, H, 380), (3.0, UP + H, 400), (-3.0, UP + H, 320)):
        light = bpy.data.objects.new("ck_room_light", bpy.data.lights.new("ck_room_light", "AREA"))
        light.data.energy, light.data.size, light.location = e, 3.5, (x, 2.5, z - 0.15)
        light.data.color = (1.0, 0.93, 0.82)
        bpy.context.scene.collection.objects.link(light)
    fill = bpy.data.objects.new("ck_fill", bpy.data.lights.new("ck_fill", "AREA"))
    fill.data.energy, fill.data.size, fill.location = 2600, 14.0, (0.0, -12.0, 5.0)
    fill.rotation_euler = (math.radians(70), 0, 0)
    bpy.context.scene.collection.objects.link(fill)


def _kitchen() -> None:
    white, grey, dark = _m("units", "#ffffff", 0.5), _m("top", "#5d6470", 0.4), _m("dark", "#2c2f36", 0.5)
    wood, red = _m("cup", "#d9b48a", 0.6), _m("pot", "#e0463a", 0.4)
    P._mesh_object(
        "ck_kitchen",
        [
            (white, [((2.2, 4.65, 0), (3.0, 0.6, 0.88)), ((2.2, 4.8, 1.6), (3.0, 0.35, 0.7)),
                     ((0.75, 4.55, 0), (0.85, 0.75, 1.95))]),  # counter, wall cupboards, fridge
            (grey, [((2.2, 4.62, 0.88), (3.1, 0.66, 0.06))]),
            (dark, [((0.75, 4.17, 1.0), (0.04, 0.03, 0.5)), ((2.9, 4.62, 0.94), (0.5, 0.4, 0.02))]),
            (wood, [((CUP.x, CUP.y, 0), (1.1, 0.8, CUP_H))]),  # THE tall cupboard
            (_m("cup_line", "#a9825c", 0.6), [((CUP.x, CUP.y - 0.41, 0.1), (0.02, 0.02, CUP_H - 0.2)),
                                               ((CUP.x - 0.2, CUP.y - 0.41, 1.2), (0.03, 0.03, 0.3)),
                                               ((CUP.x + 0.2, CUP.y - 0.41, 1.2), (0.03, 0.03, 0.3))]),
            (red, [((1.7, 4.6, 0.94), (0.42, 0.42, 0.25))]),
            (_m("table", "#c8955f", 0.6), [((2.6, 2.0, 0.72), (1.4, 0.9, 0.06))]
             + [((2.6 + sx * 0.6, 2.0 + sy * 0.35, 0), (0.07, 0.07, 0.72)) for sx in (-1, 1) for sy in (-1, 1)]),
        ],
    )  # fmt: skip
    _jar("ck_jar", JAR)


def _cookie_mat():
    return _m("cookie", "#c98a45", 0.8), _m("chip", "#4a2a17", 0.6)


def _cookies(name: str, centre, count: int, r: float = 0.07) -> list:
    """Little cookies in a stack (a few chocolate chips each)."""
    dough, chip = _cookie_mat()
    items = [(centre[0], centre[1], centre[2] + k * 0.032, r, r, 0.028) for k in range(count)]
    chips = [(centre[0] + dx * r, centre[1] - r * 0.95, centre[2] + k * 0.032 + 0.01, 0.012, 0.012, 0.012)
             for k in range(count) for dx in (-0.4, 0.3)]  # fmt: skip
    return [W.cones(name, dough, items, 20), W.cones(f"{name}_chips", chip, chips, 6)]


def _jar(name: str, at, cookies: bool = True):
    """The cookie jar: glass, a red lid, cookies inside, and a warm glow so you see it from across the house."""
    root = P._empty(name, tuple(at))
    glass = W.cones(f"{name}_glass", P.clear_glass("ck_glass"), [(0, 0, 0, 0.19, 0.19, 0.36)], 32)
    lid = W.cones(f"{name}_lid", _m("lid", "#e53935", 0.35), [(0, 0, 0.36, 0.21, 0.21, 0.06)], 32)
    knob = W.spheres(f"{name}_knob", _m("lid", "#e53935", 0.35), [(0, 0, 0.45, 0.05, 0.05, 0.05)])
    lid_root = P._empty(f"{name}_lidroot", (0, 0, 0))
    lid_root.parent = root
    for ob in (lid, knob):
        ob.parent = lid_root
    glass.parent = root
    parts = [glass]
    if cookies:
        for k, (dx, dy) in enumerate(((0, 0), (0.07, -0.06), (-0.07, 0.05))):
            for ob in _cookies(f"{name}_c{k}", (dx, dy, 0.02 + k * 0.01), 7 - k):
                ob.parent = root
    glow = bpy.data.objects.new(f"{name}_glow", bpy.data.lights.new(f"{name}_glow", "POINT"))
    glow.data.energy, glow.data.color, glow.data.shadow_soft_size = 60, (1.0, 0.75, 0.4), 0.3
    glow.location = (0, -0.4, 0.4)
    glow.parent = root
    bpy.context.scene.collection.objects.link(glow)
    return root, lid_root, parts


def _living() -> None:
    sofa, cushion = _m("sofa", "#3d6fb6", 0.8), _m("cushion", "#f2b541", 0.8)
    x, y = SOFA.x, SOFA.y
    P._mesh_object(
        "ck_living",
        [
            (sofa, [((x, y + 0.45, 0), (2.6, 0.35, 1.0)), ((x, y, 0), (2.6, 1.0, 0.45)),
                    ((x - 1.4, y, 0), (0.3, 1.0, 0.7)), ((x + 1.4, y, 0), (0.3, 1.0, 0.7))]),
            (cushion, [((x - 0.8, y + 0.25, 0.45), (0.5, 0.15, 0.45)), ((x + 0.8, y + 0.25, 0.45), (0.5, 0.15, 0.45))]),
            (_m("rug", "#e05a4f", 1.0), [((x, 2.0, 0.03), (3.2, 2.0, 0.02))]),
            (_m("lamp", "#ffe2a8", 0.5, emit=2.0), [((-5.4, 4.5, 1.5), (0.5, 0.5, 0.4))]),
            (_m("pole", "#333333"), [((-5.4, 4.5, 0), (0.05, 0.05, 1.5))]),
            (_m("frame", "#2b2b2b"), [((x, D - 0.02, 1.55), (1.3, 0.04, 0.85))]),
            (_m("art", "#ffcc80", 0.6, emit=0.4), [((x, D - 0.05, 1.62), (1.1, 0.04, 0.7))]),
            (_m("plant", "#3d9a4f", 0.8), [((-1.0, 4.5, 0.5), (0.5, 0.5, 0.7))]),
            (_m("pot2", "#b5653a", 0.8), [((-1.0, 4.5, 0), (0.4, 0.4, 0.5))]),
        ],
    )  # fmt: skip


def _bedroom() -> None:
    z = UP
    P._mesh_object(
        "ck_bedroom",
        [
            (_m("bed", "#6b4a2e", 0.6), [((1.8, 3.9, z), (2.2, 1.5, 0.4))]),
            (_m("duvet", "#ff8a3d", 0.8), [((1.8, 3.9, z + 0.4), (2.2, 1.5, 0.12))]),
            (_m("pillow", "#ffffff", 0.9), [((0.9, 3.9, z + 0.52), (0.4, 1.0, 0.16))]),
            (_m("poster", "#7e57c2", 0.8), [((2.0, D - 0.02, z + 1.6), (1.0, 0.04, 0.8))]),
            (_m("hole", "#111111", 1.0), [((CUP.x, CUP.y, z + 0.02), (0.75, 0.75, 0.02))]),
            (_m("shelf", "#ffd54f", 0.7), [((4.0, D - 0.15, z + 1.9), (1.4, 0.3, 0.06))]),
        ],
    )


def _hall() -> None:
    z = UP
    P._mesh_object(
        "ck_hall",
        [
            (_m("bath", "#ffffff", 0.3), [((-4.0, 4.2, z), (2.4, 1.1, 0.6))]),
            (_m("water", "#8fd3ff", 0.1), [((-4.0, 4.2, z + 0.55), (2.2, 0.9, 0.04))]),
            (_m("mirror", "#d8f0ff", 0.1, emit=0.3), [((-1.5, D - 0.02, z + 1.3), (0.8, 0.04, 1.0))]),
            (_m("towel", "#26a69a", 0.9), [((-5.85, 3.0, z + 0.9), (0.05, 0.6, 0.9))]),
        ],
    )


# ---------------------------------------------------------------- people, props and little extras


def _you(location, yaw: float, frame: int):
    you = build_character("hero", HERO_COLOURS, tuple(location), hat=False, scale=0.78)
    you.set_yaw(frame, yaw, turn_frames=0)
    return you


def _mum(location, yaw: float, frame: int):
    mum = build_character("mama", MUM_COLOURS, tuple(location), hat=False)
    mum.set_yaw(frame, yaw, turn_frames=0)
    return mum


def _bubble(name: str, at, text: str, frame: int, colour: str = "#222222") -> None:
    """A thought bubble ('?', '!') that pops up over someone's head at `frame`."""
    root = P._empty(name, tuple(at))
    disc = W.cones(f"{name}_disc", _m("bubble", "#ffffff", 0.6, emit=0.6), [(0, 0, -0.03, 0.4, 0.4, 0.06)], 32)
    disc.rotation_euler = (math.radians(90), 0, 0)
    disc.parent = root
    curve = bpy.data.curves.new(f"{name}_txt", "FONT")
    curve.body, curve.size, curve.align_x, curve.align_y = text, 0.5 if len(text) < 3 else 0.3, "CENTER", "CENTER"
    curve.extrude = 0.01
    txt = bpy.data.objects.new(f"{name}_txt", curve)
    txt.data.materials.append(P.mat(f"ck_bubble_txt_{colour[1:]}", colour, 0.5))
    txt.rotation_euler = (math.radians(90), 0, 0)
    txt.location = (0, -0.06, 0)
    txt.parent = root
    bpy.context.scene.collection.objects.link(txt)
    key(root, "scale", max(1, frame - 1), (0.001, 0.001, 0.001))
    key(root, "scale", frame + 4, (1.2, 1.2, 1.2))
    key(root, "scale", frame + 7, (1.0, 1.0, 1.0))


def _heart(name: str, at, frame: int) -> None:
    red = _m("heart", "#ff3d6e", 0.4, emit=0.8)
    root = P._empty(name, tuple(at))
    parts = [
        W.spheres(f"{name}_l", red, [(-0.09, 0, 0.05, 0.11, 0.11, 0.11)]),
        W.spheres(f"{name}_r", red, [(0.09, 0, 0.05, 0.11, 0.11, 0.11)]),
    ]
    tip = P._mesh_object(f"{name}_tip", [(red, [((0, 0, -0.08), (0.2, 0.2, 0.2))])])
    tip.rotation_euler = (0, math.radians(45), 0)
    for ob in (*parts, tip):
        ob.parent = root
    key(root, "scale", max(1, frame - 1), (0.001, 0.001, 0.001))
    key(root, "scale", frame + 5, (1.3, 1.3, 1.3))
    key(root, "scale", frame + 9, (1.0, 1.0, 1.0))
    key(root, "location", frame, tuple(at))
    key(root, "location", frame + 40, (at[0], at[1], at[2] + 0.4))


def _boxes(name: str, base, count: int, frames=None):
    """Cardboard boxes stacked into a tower (each appears at its frame, if given); returns the boxes."""
    card, tape = _m("card", "#c79a5b", 0.9), _m("tape", "#e8d3a6", 0.7)
    out = []
    for k in range(count):
        s = 0.62 - 0.04 * k
        ob = P._mesh_object(
            f"{name}{k}",
            [(card, [((0, 0, 0), (s, s, 0.6))]), (tape, [((0, -s / 2 - 0.005, 0.25), (s, 0.01, 0.08))])],
        )
        ob.location = (base[0] + (0.04 if k % 2 else -0.03), base[1], base[2] + 0.6 * k)
        ob.rotation_euler = (0, 0, 0.12 * (1 if k % 2 else -1))
        if frames:
            key(ob, "location", max(1, frames[k] - 1), (ob.location.x, ob.location.y, base[2] + 0.6 * k + 3.0))
            key(ob, "location", frames[k] + 6, (ob.location.x, ob.location.y, base[2] + 0.6 * k))
        out.append(ob)
    return out


def _sit(person, frame: int, seat_z: float) -> None:
    """On the sofa: the 'sit' pose, lifted onto the seat."""
    person.sit(frame)
    person.root.location.z = seat_z - person.SIT_HIPS + 0.05
    key(person.root, "location", frame, tuple(person.root.location))


def _eat(person, start: int, end: int, side: str = "R") -> None:
    """Hand to the mouth and back, again and again (eating cookies)."""
    arm = person.arms[side]
    inward = math.radians(40 if side == "R" else -40)
    f = start
    while f < end - 10:
        key(arm, "rotation_euler", f, (math.radians(40), 0, 0))
        key(arm, "rotation_euler", f + 8, (math.radians(125), 0, inward))
        key(arm, "rotation_euler", f + 16, (math.radians(125), 0, inward))
        f += 24


def _rod(you_hand, tip, hook_z_keys):
    """A fishing rod from your hand to its tip, and the line hanging down to the hook (keys: [(frame, z)])."""
    dark, line = _m("rod", "#263238", 0.4), _m("line", "#fafafa", 0.3, emit=0.5)
    a, b = Vector(you_hand), Vector(tip)
    mid, d = (a + b) / 2, b - a
    rod = W.cones("ck_rod", dark, [(0, 0, -d.length / 2, 0.025, 0.012, d.length)], 8)
    rod.location = mid
    rod.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    string = W.cones("ck_line", line, [(0, 0, -1.0, 0.008, 0.008, 1.0)], 6)  # 1 m long, hangs from its top
    string.location = b
    hook = W.cones("ck_hook", _m("hookm", "#9e9e9e", 0.3, emit=0.2), [(0, 0, -0.06, 0.03, 0.01, 0.08)], 8)
    for f, z in hook_z_keys:
        key(string, "scale", f, (1, 1, max(0.01, b.z - z)))
        key(hook, "location", f, (b.x, b.y, z))
    return hook


# ---------------------------------------------------------------- the scenes


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "hook")
    stage = stage if stage in STAGES else "hook"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = ctx.fps

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    W.sky(scene, "#ffe7c7", "#8fc3ff", sun=2.2, sun_dir=(55, -35))
    _house()

    kcam = ((3.0, -6.4, 3.6), (3.0, 2.5, 3.4))  # the kitchen with your bedroom above it, floor to roof
    if stage == "hook":  # the house cut open; the jar glows on the tallest cupboard and you spot it
        you = _you((2.2, 1.6, 0), math.radians(-150), f0)
        you.look_at(at(0.15), tuple(JAR), 10)
        _bubble("ck_b_hook", (2.2, 1.5, 1.95), "!", at(0.35), "#e53935")
        _camera(scene, (3.4, -9.0, 4.0), (3.6, 2.5, 2.4), 30, f0, f1, 0.25)
    elif stage in ("rod", "almost"):  # plan A: a fishing rod through a hole in your bedroom floor
        you = _you((3.9, 3.7, UP), math.radians(-90), f0)
        you.reach(f0, f0 + 6, "R", hold=f1 - f0)
        mum = _mum((1.5, 2.4, 0), math.radians(160), f0)
        lift = JAR.z + 0.55
        if stage == "rod":
            _rod((4.25, 3.65, UP + 1.0), (CUP.x, CUP.y, UP + 1.9), [(f0, UP + 1.0), (at(0.7), lift)])
        else:  # the jar comes up on the hook... and mum hears something
            root = [o for o in bpy.data.objects if o.name == "ck_jar"][0]
            ks = [(f0, 0.0), (at(0.4), 0.3), (at(0.62), 0.3), (at(0.7), 0.0)]
            _rod((4.25, 3.65, UP + 1.0), (CUP.x, CUP.y, UP + 1.9), [(f, lift + dz) for f, dz in ks])
            for f, dz in ks:
                key(root, "location", f, tuple(JAR + Vector((0, 0, dz))))
            mum.look_at(at(0.45), (CUP.x, CUP.y, 3.0), 8)
            _bubble("ck_b_mum", (1.5, 2.3, 2.25), "?", at(0.5))
        _camera(scene, *kcam, 26, f0, f1, 0.08)
    elif stage in ("tower", "wobble", "empty"):  # plan B: a tower of boxes up to the cupboard
        base = (CUP.x - 1.05, CUP.y - 0.1, 0.0)
        frames = [at(0.05 + 0.12 * k) for k in range(3)] if stage == "tower" else None
        boxes = _boxes("ck_box", base, 3, frames)
        top = Vector((base[0], base[1] - 0.05, 1.8))
        you = _you(top if stage != "tower" else (2.6, 3.4, 0), math.radians(-90), f0)
        if stage == "tower":
            key(you.root, "location", at(0.5), (2.6, 3.4, 0))
            key(you.root, "location", at(0.8), tuple(top))
            you.jump(at(0.5), 0.4, fps)
            you.reach(at(0.82), at(0.9), "R", hold=f1 - at(0.9))
            _camera(scene, (3.2, -6.0, 3.0), (3.4, 2.5, 2.5), 26, f0, f1, 0.1)
        elif stage == "wobble":  # it wobbles... and mum walks into the kitchen
            pivot = P._empty("ck_pivot", base)
            for ob in [*boxes, you.root]:
                loc = ob.matrix_world.translation.copy() if ob is you.root else ob.location.copy()
                ob.parent = pivot
                ob.location = loc - Vector(base)
            key(you.root, "location", f0, tuple(top - Vector(base)))
            for k, f in enumerate(range(f0, f1, 6)):
                key(pivot, "rotation_euler", f, (0, math.radians(7 * (1 if k % 2 else -1) * min(1, k / 4)), 0))
            you.cover(at(0.5), f1)
            mum = _mum((-1.8, 1.6, 0), math.radians(-90), f0)
            mum.walk(at(0.25), at(0.7), (-1.8, 1.6), (1.2, 1.9), fps)
            _bubble("ck_b_mum2", (1.2, 1.9, 2.3), "!", at(0.72), "#e53935")
            _camera(scene, (2.4, -6.4, 3.0), (2.4, 2.5, 2.5), 26, f0, f1, 0.08)
        else:  # stage "empty": at last you open the jar... EMPTY
            for ob in list(bpy.data.objects):
                if ob.name.startswith("ck_jar"):
                    bpy.data.objects.remove(ob, do_unlink=True)
            root, lid, _ = _jar("ck_jar", JAR, cookies=False)
            crumbs = _cookie_mat()[0]
            W.cones(
                "ck_crumbs",
                crumbs,
                [
                    (JAR.x + dx, JAR.y + dy, JAR.z + 0.01, 0.015, 0.015, 0.012)
                    for dx, dy in ((0.05, 0), (-0.06, 0.04), (0.0, -0.07), (0.08, 0.06))
                ],
                6,
            )
            key(lid, "location", at(0.15), (0, 0, 0))
            key(lid, "location", at(0.35), (-0.25, -0.1, 0.35))
            key(lid, "rotation_euler", at(0.35), (0, math.radians(-30), 0))
            you.reach(f0, at(0.15), "R", hold=at(0.5) - at(0.15))
            you.look_at(at(0.1), tuple(JAR), 8)
            you.touch_throat(at(0.6), f1, "L")
            _bubble("ck_b_empty", (top.x - 0.1, top.y - 0.2, top.z + 1.75), "!?", at(0.55), "#e53935")
            _camera(scene, (3.2, 0.4, 3.15), (JAR.x - 0.5, JAR.y, JAR.z + 0.05), 20, f0, f1, 0.1)
    elif stage == "box":  # plan C: you hide in a box and creep across the kitchen, mum at the sink
        mum = _mum((2.6, 4.0, 0), 0.0, f0)
        card = _m("card", "#c79a5b", 0.9)
        crate = P._mesh_object(
            "ck_hide",
            [
                (card, [((0, 0, 0.08), (0.95, 0.95, 1.05))]),
                (_m("slit", "#1a1a1a", 1.0), [((0, -0.48, 0.85), (0.5, 0.02, 0.08))]),
            ],
        )
        feet = P._mesh_object(
            "ck_feet",
            [(_m("shoe", "#3a2a20", 0.7), [((-0.18, 0, 0), (0.2, 0.32, 0.1)), ((0.18, 0, 0), (0.2, 0.32, 0.1))])],
        )
        feet.parent = crate
        x0, x1 = -0.4, 4.0
        steps = 4
        for k in range(steps + 1):
            f, x = at(0.05 + 0.8 * k / steps), x0 + (x1 - x0) * k / steps
            key(crate, "location", f, (x, 1.6, 0))
            if k < steps:
                key(crate, "location", f + 8, (x, 1.6, 0))
        mum.look_at(at(0.82), (x1, 1.6, 1.0), 10)
        _bubble("ck_b_box", (2.6, 4.0, 2.3), "?", at(0.88))
        _camera(scene, (2.2, -6.4, 3.0), (2.2, 2.5, 2.5), 26, f0, f1, 0.08)
    else:  # "sofa" (mum was eating them on the sofa) and "share" (and in the end she gives you one)
        mum = _mum(SOFA + Vector((0.5, -0.2, 0)), math.pi, f0)
        _sit(mum, f0, 0.45)
        plate = W.cones(
            "ck_plate", _m("plate", "#ffffff", 0.3), [(SOFA.x + 0.5, SOFA.y - 0.75, 0.62, 0.22, 0.2, 0.03)], 24
        )
        _cookies("ck_on_plate", (SOFA.x + 0.5, SOFA.y - 0.75, 0.65), 5)
        if stage == "sofa":
            _eat(mum, f0, f1)
            _bubble("ck_b_yum", (SOFA.x + 0.5, SOFA.y - 0.2, 1.75), "mmm", at(0.3), "#8e5cd6")
            _camera(scene, (-2.8, -4.6, 2.4), (-2.9, 3.0, 1.9), 26, f0, f1, 0.15)
        else:
            you = _you(SOFA + Vector((-0.6, -0.2, 0)), math.pi, f0)
            _sit(you, f0, 0.45)
            mum.reach(at(0.1), at(0.25), "L", hold=f1 - at(0.25))
            you.reach(at(0.25), at(0.35), "R", hold=f1 - at(0.35))
            _heart("ck_heart", (SOFA.x, SOFA.y - 0.3, 1.9), at(0.45))
            cam = _camera(scene, (-2.8, -4.6, 2.4), (-2.9, 3.0, 1.9), 26, f0, f1, 0.0)
            key(cam, "location", at(0.55), (-2.8, -4.6, 2.4))
            key(cam, "location", f1, (-1.2, -12.0, 3.0))
        del plate
