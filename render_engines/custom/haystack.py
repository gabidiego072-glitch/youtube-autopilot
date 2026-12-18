"""'¿Qué pasaría si te escondieras del EJÉRCITO SOVIÉTICO en un pajar?' (Dec 18: the owner's idea, in the
cut-open look they asked for: a haystack and the ground below it cut in half, so you see your hiding place while the
soldiers search outside; a hide-and-seek story, nobody gets hurt). Each search is beaten by an upgrade:
  you curl up inside the haystack (hook) -> they poke it with pitchforks... just missed -> so you dig a wooden box
  under it -> they bring a dog... you throw pepper -> a T-34 tank rolls over... the box holds -> they flood the
  hay... you breathe through a hollow reed -> a bomb falls... into a puddle -> you dig a tunnel to the barn -> and
  you come out among the pigs (end).
params: stage (one of STAGES). The farm is worlds.farm, with the ground in front cut away to show the soil.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import HERO_COLOURS, _camera

STAGES = ("hook", "forks", "box", "dog", "tank", "flood", "bomb", "tunnel", "pigs")
CX, Y0 = 22.0, 14.0  # the haystack's centre (x) and the cut plane (y): the camera looks from y < Y0
HAY_W, HAY_H, HAY_D = 5.0, 4.2, 4.5
PIT = (20.8, 23.2, -2.4)  # x0, x1, floor z of the box under the haystack
TUN = (23.2, 34.0, -2.4, -1.3)  # the tunnel: x0, x1, z0, z1
EXIT = (34.0, 35.2)  # the shaft up into the pig pen
SOLDIER = {"body": "#5f6448", "accent": "#3b3d2c", "hair": "#2b2620", "boots": "#2a2420"}
SOIL_LOW = -9.0


def _m(name: str, colour: str, rough: float = 0.8, emit: float = 0.0):
    return P.mat(f"hs_{name}", colour, rough, emit=emit)


# ---------------------------------------------------------------- the farm, cut open


def _arch(name: str, cx: float, y0: float, depth: float, w: float, h: float, t: float, material, back: bool = True):
    """A hollow arch (two walls and a round top, `t` thick) from y0 to y0 + depth, open at the front."""
    r = w / 2
    wall = h - r

    def profile(rr: float) -> list:
        pts = [(cx - rr, 0.0), (cx - rr, wall)]
        pts += [
            (cx - rr * math.cos(a), wall + rr * math.sin(a) * (h - wall) / r)
            for a in [math.pi * k / 16 for k in range(1, 16)]
        ]
        return pts + [(cx + rr, wall), (cx + rr, 0.0)]

    outer, inner = profile(r), profile(r - t)
    verts, faces = [], []
    n = len(outer)
    for y in (y0, y0 + depth):
        verts += [(x, y, z) for x, z in outer] + [(x, y, z) for x, z in inner]
    o0, i0, o1, i1 = 0, n, 2 * n, 3 * n
    for k in range(n - 1):
        faces.append((o0 + k, o0 + k + 1, o1 + k + 1, o1 + k))  # outside
        faces.append((i0 + k + 1, i0 + k, i1 + k, i1 + k + 1))  # inside
        faces.append((o0 + k + 1, o0 + k, i0 + k, i0 + k + 1))  # the cut face at the front
    if back:
        faces.append(tuple(range(o1, o1 + n))[::-1])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _holes(stage: str) -> list:
    holes = []
    if stage != "hook" and stage != "forks":
        holes.append((PIT[0], PIT[1], PIT[2], 0.0))
    if stage in ("tunnel", "pigs"):
        holes += [(TUN[0], TUN[1], TUN[2], TUN[3]), (EXIT[0], EXIT[1], TUN[2], 0.0)]
    return holes


def _soil(stage: str) -> None:
    """The ground cut open in front of the camera: grass on top, layers of soil, water at the bottom."""
    for name in ("w_ground", "w_dirt_road", "w_fence", "w_bales", "w_tractor", "w_tractor_wheels"):
        ob = bpy.data.objects.get(name)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)
    for ob in [o for o in bpy.data.objects if o.name.startswith("w_crop")]:
        bpy.data.objects.remove(ob, do_unlink=True)
    holes = _holes(stage)
    soil, deep, grass = _m("soil", "#7a5233", 1.0), _m("deep", "#5b3c25", 1.0), _m("grass", "#79c25f", 1.0)
    front, front_deep, tops = [], [], []
    x, step = -20.0, 0.4
    while x < 70.0:
        z = -0.4
        while z > SOIL_LOW:
            cxm, czm = x + step / 2, z + 0.2
            if not any(h[0] <= cxm <= h[1] and h[2] <= czm <= h[3] for h in holes):
                (front if z > -4.0 else front_deep).append(((cxm, Y0 + 1.25, z), (step, 2.5, 0.4)))
            z -= 0.4
        if not any(h[0] <= x + step / 2 <= h[1] and h[3] >= 0.0 for h in holes):
            tops.append(((x + step / 2, Y0 + 1.25, -0.06), (step, 2.5, 0.1)))
        x += step
    P._mesh_object("hs_soil", [(soil, front), (deep, front_deep), (grass, tops)])
    P._mesh_object(
        "hs_back",
        [
            (deep, [((25, Y0 + 2.5 + 40, SOIL_LOW), (200, 80, -SOIL_LOW - 0.08))]),
            (grass, [((25, Y0 + 2.5 + 200, -0.08), (600, 400, 0.08))]),
        ],
    )
    water = P.mat("hs_water", "#3f8fd0", 0.15)
    P._mesh_object("hs_table", [(water, [((25, Y0 + 1.25, SOIL_LOW - 1.2), (100, 2.6, 1.2))])])


def _haystack() -> None:
    hay = _m("hay", "#e3b955", 1.0)
    _arch("hs_hay", CX, Y0, HAY_D, HAY_W, HAY_H, 0.7, hay)
    P._mesh_object(
        "hs_hay_floor", [(_m("straw", "#c99a3e", 1.0), [((CX, Y0 + HAY_D / 2, 0), (HAY_W - 1.4, HAY_D, 0.12))])]
    )
    # loose straw sticking out of the roof
    rng = random.Random(4)
    tufts = [
        (
            CX + rng.uniform(-2.2, 2.2),
            Y0 + rng.uniform(0.2, HAY_D),
            HAY_H - 0.2 + rng.uniform(-0.3, 0.1),
            0.05,
            0.01,
            rng.uniform(0.3, 0.6),
        )
        for _ in range(40)
    ]
    W.cones("hs_tufts", hay, tufts, 4)


def _box_walls() -> None:
    """The wooden box lining the pit under the haystack, with a trapdoor up into the hay."""
    wood, dark = _m("plank", "#a9773f", 0.7), _m("plank_dark", "#6e4a26", 0.7)
    x0, x1, z0 = PIT
    lines = [((x0 + 0.1, Y0 + 1.9, z0), (0.12, 1.2, -z0)), ((x1 - 0.1, Y0 + 1.9, z0), (0.12, 1.2, -z0))]
    lines += [
        (((x0 + x1) / 2, Y0 + 2.45, z0), (x1 - x0, 0.1, -z0)),
        (((x0 + x1) / 2, Y0 + 1.9, z0), (x1 - x0, 1.2, 0.1)),
    ]
    lines += [(((x0 + x1) / 2, Y0 + 1.9, -0.25), (x1 - x0, 1.2, 0.12))]  # the lid
    seams = [(((x0 + x1) / 2, Y0 + 2.39, z), (x1 - x0, 0.02, 0.03)) for z in (-0.6, -1.2, -1.8)]
    P._mesh_object("hs_box", [(wood, lines), (dark, seams)])
    lamp = _m("lamp", "#ffcf6b", 0.4, emit=6.0)
    W.spheres("hs_lamp", lamp, [(x1 - 0.35, Y0 + 2.2, z0 + 1.5, 0.08, 0.08, 0.1)])
    light = bpy.data.objects.new("hs_glow", bpy.data.lights.new("hs_glow", "POINT"))
    light.data.energy, light.data.color, light.location = 70, (1.0, 0.78, 0.45), (x1 - 0.5, Y0 + 1.2, z0 + 1.5)
    bpy.context.scene.collection.objects.link(light)


# ---------------------------------------------------------------- people, animals and things


def _you(location, yaw: float, frame: int, sit: bool = False):
    you = build_character("hero", HERO_COLOURS, tuple(location), hat=False)
    you.set_yaw(frame, yaw, turn_frames=0)
    if sit:
        you.sit(frame)
    return you


def _soldier(name: str, location, yaw: float, frame: int):
    s = build_character(name, SOLDIER, tuple(location), hat=True)
    s.set_yaw(frame, yaw, turn_frames=0)
    star = W.spheres(f"{name}_star", _m("star", "#d32f2f", 0.5, emit=0.6), [(0, 0, 0, 0.04, 0.02, 0.04)])
    star.parent = s.root
    star.location = (0, -0.2, 1.72)
    return s


def _fork(name: str, base, tip):
    """A pitchfork from `base` (the handle end) to `tip` (the prongs)."""
    root = P._empty(name, tuple(base))
    d = Vector(tip) - Vector(base)
    root.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    W.cones(f"{name}_pole", _m("pole", "#8a6038", 0.7), [(0, 0, 0, 0.03, 0.03, d.length - 0.4)], 8).parent = root
    prongs = W.cones(
        f"{name}_prongs",
        _m("steel", "#b0b6bd", 0.3),
        [(dx, 0, d.length - 0.45, 0.012, 0.006, 0.45) for dx in (-0.1, 0, 0.1)],
        6,
    )
    prongs.parent = root
    bar = P._mesh_object(
        f"{name}_bar", [(_m("steel", "#b0b6bd", 0.3), [((0, 0, d.length - 0.47), (0.24, 0.03, 0.03))])]
    )
    bar.parent = root
    return root


def _dog(name: str, at, yaw: float = 0.0):
    tan, dark = _m("dog", "#b5772f", 0.8), _m("dog_dark", "#3a2717", 0.8)
    body = [((0, 0, 0.35), (0.9, 0.32, 0.3)), ((0.5, 0, 0.55), (0.3, 0.26, 0.26))]
    body += [((dx, dy, 0), (0.08, 0.08, 0.36)) for dx in (-0.35, 0.35) for dy in (-0.11, 0.11)]
    root = P._mesh_object(
        name,
        [
            (tan, body),
            (
                dark,
                [
                    ((0.67, 0, 0.6), (0.12, 0.14, 0.1)),
                    ((0.4, 0, 0.78), (0.08, 0.2, 0.12)),
                    ((-0.5, 0, 0.55), (0.25, 0.05, 0.05)),
                ],
            ),
        ],
    )
    root.location, root.rotation_euler = tuple(at), (0, 0, yaw)
    return root


def _tank(name: str, at):
    """A T-34 style tank: hull, turret, gun, tracks and a red star."""
    green, dark, track = _m("tank", "#4e5d37", 0.7), _m("tank_dark", "#36402a", 0.7), _m("track", "#26282a", 0.9)
    root = P._mesh_object(
        name,
        [
            (green, [((0, 0, 0.55), (6.0, 3.0, 1.0)), ((0.2, 0, 1.55), (2.6, 2.2, 0.9))]),
            (dark, [((2.9, 0, 1.9), (3.4, 0.22, 0.22))]),
            (track, [((0, sy * 1.45, 0), (6.4, 0.6, 1.0)) for sy in (-1, 1)]),
            (_m("star", "#d32f2f", 0.5, emit=0.6), [((0.2, -1.11, 1.85), (0.4, 0.02, 0.4))]),
        ],
    )
    root.location = tuple(at)
    W.cones(
        f"{name}_wheels",
        track,
        [(x, sy * 1.76, 0.4, 0.4, 0.4, 0.05) for x in (-2.2, -1.1, 0, 1.1, 2.2) for sy in (-1, 1)],
        16,
    ).parent = root
    for ob in bpy.data.objects:
        if ob.name == f"{name}_wheels":
            ob.rotation_euler = (math.radians(90), 0, 0)
    return root


def _puff(name: str, centre, colour: str, f_start: int, f_end: int, n: int = 14, size: float = 0.35, seed: int = 0):
    """A cloud (pepper, dust, smoke) puffing out and fading by growing."""
    rng = random.Random(seed)
    items = [
        (
            centre[0] + rng.uniform(-0.5, 0.5),
            centre[1] + rng.uniform(-0.3, 0.3),
            centre[2] + rng.uniform(-0.2, 0.5),
            size,
            size,
            size,
        )
        for _ in range(n)
    ]
    ob = W.spheres(name, _m(f"puff_{colour[1:]}", colour, 1.0), items, 1)
    ob.location = (0, 0, 0)
    key(ob, "scale", max(1, f_start - 1), (0.01, 0.01, 0.01))
    key(ob, "scale", f_end, (1.6, 1.6, 1.6))
    return ob


def _crawl(you, f0: int, f1: int, x0: float, x1: float, z: float) -> None:
    """Lying flat and crawling along the tunnel (x0 -> x1)."""
    you.root.rotation_euler = (0, 0, 0)
    key(you.root, "rotation_euler", f0, (math.radians(-90), 0, math.radians(-90)))
    key(you.root, "location", f0, (x0, Y0 + 1.25, z))
    key(you.root, "location", f1, (x1, Y0 + 1.25, z))
    for k, f in enumerate(range(f0, f1, 8)):
        s = 1 if k % 2 else -1
        key(you.arms["L"], "rotation_euler", f, (math.radians(150 + 20 * s), 0, 0))
        key(you.arms["R"], "rotation_euler", f, (math.radians(150 - 20 * s), 0, 0))
        key(you.legs["L"], "rotation_euler", f, (math.radians(15 * s), 0, 0))
        key(you.legs["R"], "rotation_euler", f, (math.radians(-15 * s), 0, 0))


# ---------------------------------------------------------------- the scenes


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "hook")
    stage = stage if stage in STAGES else "hook"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = ctx.fps

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    W.farm(scene)
    _soil(stage)
    _haystack()
    if stage not in ("hook", "forks"):
        _box_walls()
    inside = Vector((CX, Y0 + 1.6, 0.0))  # in the hay
    below = Vector((CX - 0.3, Y0 + 1.6, PIT[2]))  # in the box under it
    near = Vector((CX + 3.4, Y0 + 0.6, 0.0))  # a soldier just outside the hay
    column = ((CX, Y0 - 12.0, 1.2), (CX, Y0 + 2.0, 0.3))  # the haystack and the box below, top to bottom

    if stage == "hook":  # you curl up inside the haystack; soldiers outside
        _you(inside, math.pi, f0, sit=True)
        a = _soldier("hs_sold_a", near, math.radians(100), f0)
        a.look_at(at(0.3), tuple(inside), 10)
        _soldier("hs_sold_b", (CX + 5.5, Y0 + 3.0, 0), math.radians(140), f0)
        _dog("hs_dog", (CX + 4.6, Y0 + 1.4, 0), math.pi)
        _camera(scene, (CX + 1.5, Y0 - 13.0, 2.6), (CX + 1.5, Y0 + 2.0, 1.6), 32, f0, f1, 0.2)
    elif stage == "forks":  # they poke the hay with pitchforks... just missed
        you = _you(inside, math.pi, f0, sit=True)
        you.cover(at(0.4), f1)
        s = _soldier("hs_sold_a", near, math.radians(100), f0)
        s.reach(f0, at(0.15), "R", hold=f1 - at(0.15))
        fork = _fork("hs_fork", (CX + 4.2, Y0 + 1.2, 1.2), (CX + 1.2, Y0 + 1.6, 1.0))
        key(fork, "location", at(0.2), (CX + 4.6, Y0 + 1.2, 1.2))
        key(fork, "location", at(0.4), (CX + 3.2, Y0 + 1.2, 1.2))
        key(fork, "location", at(0.75), (CX + 3.2, Y0 + 1.2, 1.2))
        key(fork, "location", at(0.9), (CX + 4.6, Y0 + 1.2, 1.2))
        _camera(scene, *column, 34, f0, f1, 0.1)
    elif stage == "box":  # so you dig a wooden box under the haystack
        you = _you(below + Vector((0, 0, 3.0)), math.pi, f0)
        key(you.root, "location", f0, tuple(below + Vector((0, 0, 2.4))))
        key(you.root, "location", at(0.35), tuple(below))
        you.sit(at(0.45))
        _camera(scene, *column, 34, f0, f1, 0.12)
    elif stage == "dog":  # they bring a dog... you throw pepper through a crack
        _you(below, math.pi, f0, sit=True)
        dog = _dog("hs_dog", (CX + 4.0, Y0 + 0.9, 0), math.pi)
        key(dog, "location", f0, (CX + 4.0, Y0 + 0.9, 0))
        key(dog, "location", at(0.4), (CX + 2.9, Y0 + 0.9, 0))
        key(dog, "location", at(0.75), (CX + 2.9, Y0 + 0.9, 0))
        key(dog, "location", f1, (CX + 6.0, Y0 + 0.9, 0))
        _puff("hs_pepper", (CX + 2.7, Y0 + 0.2, 0.7), "#b08a62", at(0.45), at(0.8), 18, 0.3, 3)
        _soldier("hs_sold_a", (CX + 4.6, Y0 + 1.6, 0), math.radians(120), f0)
        _camera(scene, (CX + 2.2, Y0 - 12.0, 1.0), (CX + 2.2, Y0 + 2.0, 0.2), 30, f0, f1, 0.1)
    elif stage == "tank":  # a T-34 rolls over the haystack... and the box holds
        _you(below, math.pi, f0, sit=True).cover(at(0.3), f1)
        tank = _tank("hs_tank", (CX + 14.0, Y0 + 1.7, 0.0))
        key(tank, "location", f0, (CX + 14.0, Y0 + 1.7, 0.0))
        key(tank, "location", f1, (CX - 12.0, Y0 + 1.7, 0.0))
        key(tank, "rotation_euler", f0, (0, 0, math.pi))
        hay = bpy.data.objects["hs_hay"]
        bpy.data.objects.remove(bpy.data.objects["hs_tufts"], do_unlink=True)
        key(hay, "scale", at(0.35), (1, 1, 1))
        key(hay, "scale", at(0.5), (1.15, 1, 0.12))
        _camera(scene, (CX, Y0 - 16.0, 1.0), (CX, Y0 + 2.0, 0.2), 32, f0, f1, 0.08)
    elif stage == "flood":  # they flood the hay... you breathe through a hollow reed
        you = _you(below, math.pi, f0, sit=True)
        water = P._mesh_object(
            "hs_flood",
            [(P.mat("hs_flood", "#5fb0e8", 0.1), [((CX, Y0 + 1.25, PIT[2]), (PIT[1] - PIT[0] - 0.3, 2.3, 1.0))])],
        )
        key(water, "scale", f0, (1, 1, 0.05))
        key(water, "scale", at(0.6), (1, 1, 2.2))
        reed = W.cones("hs_reed", _m("reed", "#8fb34a", 0.7), [(CX - 0.3, Y0 + 1.5, PIT[2] + 1.2, 0.03, 0.03, 3.6)], 8)
        key(reed, "scale", f0, (1, 1, 0.01))
        key(reed, "scale", at(0.3), (1, 1, 1))
        you.raise_arm(at(0.2), at(0.3), "R", hold=f1 - at(0.3))
        _soldier("hs_sold_a", near, math.radians(100), f0).raise_arm(f0, at(0.2), "R", hold=f1)
        _camera(scene, *column, 34, f0, f1, 0.1)
    elif stage == "bomb":  # a bomb falls... into a puddle, and fizzles out
        _you(below, math.pi, f0, sit=True).cover(at(0.2), f1)
        puddle = (CX + 5.0, Y0 + 1.0, 0.0)
        W.cones("hs_puddle", P.mat("hs_water2", "#5aa9e6", 0.05), [(puddle[0], puddle[1], 0.0, 1.6, 1.6, 0.05)], 32)
        bomb = W.spheres("hs_bomb", _m("bomb", "#2b2d30", 0.4), [(0, 0, 0, 0.3, 0.3, 0.45)])
        key(bomb, "location", f0, (puddle[0] - 3, puddle[1], 14.0))
        key(bomb, "location", at(0.4), (puddle[0], puddle[1], 0.0))
        key(bomb, "scale", at(0.4), (1, 1, 1))
        key(bomb, "scale", at(0.45), (0.01, 0.01, 0.01))
        splash = W.cones(
            "hs_splash",
            P.mat("hs_splash", "#e6f5ff", 0.2, emit=0.6),
            [
                (puddle[0] + 0.6 * math.cos(a), puddle[1] + 0.6 * math.sin(a), 0, 0.12, 0.02, 1.4)
                for a in [k * math.pi / 5 for k in range(10)]
            ],
            6,
        )
        key(splash, "scale", at(0.4), (1, 1, 0.01))
        key(splash, "scale", at(0.5), (1, 1, 1.6))
        key(splash, "scale", at(0.8), (1, 1, 0.01))
        _puff("hs_steam", (puddle[0], puddle[1], 0.4), "#f2f2f2", at(0.5), f1, 12, 0.4, 7)
        _camera(scene, (CX + 2.4, Y0 - 14.0, 1.6), (CX + 2.4, Y0 + 2.0, 0.8), 30, f0, f1, 0.1)
    elif stage == "tunnel":  # you dig a tunnel to the barn
        you = _you(below, math.pi, f0)
        _crawl(you, f0, f1, PIT[1] - 0.6, TUN[1] - 1.2, TUN[2] + 0.35)
        lamp = _m("lamp", "#ffcf6b", 0.4, emit=6.0)
        W.spheres("hs_t_lamps", lamp, [(x, Y0 + 2.3, TUN[3] - 0.15, 0.06, 0.06, 0.08) for x in (25, 28, 31)])
        for x in (25, 28, 31):
            light = bpy.data.objects.new("hs_t_glow", bpy.data.lights.new("hs_t_glow", "POINT"))
            light.data.energy, light.data.color, light.location = 25, (1.0, 0.78, 0.45), (x, Y0 + 1.2, TUN[3] - 0.3)
            bpy.context.scene.collection.objects.link(light)
        _camera(scene, (0.0, -10.5, 0.6), (0.0, 0.5, 0.2), 30, f0, f1, 0.0, follow=you.root)
    else:  # "pigs": you come out in the pig pen; the soldiers walk away
        pink = _m("pig", "#f4a3b4", 0.7)
        pigs = []
        for dx, dy in ((-1.0, 1.2), (1.4, 0.8), (0.3, 2.4), (2.6, 2.0)):
            x, y = EXIT[0] + dx, Y0 + 0.6 + dy
            pigs += [((x, y, 0.2), (1.0, 0.55, 0.55)), ((x + 0.55, y, 0.35), (0.3, 0.4, 0.35))]
        P._mesh_object("hs_pigs", [(pink, pigs)])
        fence = [((EXIT[0] + dx, Y0 + 3.6, 0), (0.12, 0.12, 0.9)) for dx in (-2.4, -0.8, 0.8, 2.4, 4.0)]
        fence += [((EXIT[0] + 0.8, Y0 + 3.6, z), (6.6, 0.06, 0.1)) for z in (0.4, 0.75)]
        P._mesh_object(
            "hs_pen",
            [
                (_m("pen", "#9b7653", 0.8), fence),
                (_m("mud", "#6b4a2e", 1.0), [((EXIT[0] + 0.8, Y0 + 2.0, 0.0), (7.0, 3.6, 0.03))]),
            ],
        )
        you = _you((sum(EXIT) / 2, Y0 + 1.25, TUN[2]), math.pi, f0)
        key(you.root, "location", f0, ((EXIT[0] + EXIT[1]) / 2, Y0 + 1.25, TUN[2]))
        key(you.root, "location", at(0.35), ((EXIT[0] + EXIT[1]) / 2, Y0 + 1.25, -0.6))
        you.wave(at(0.5), f1, "R")
        for k in range(3):
            s = _soldier(f"hs_sold_{k}", (CX - 1 - k * 1.5, Y0 + 3.5 + k * 0.6, 0), math.radians(-90), f0)
            s.walk(at(0.2), f1, (CX - 1 - k * 1.5, Y0 + 3.5 + k * 0.6), (CX - 12 - k * 1.5, Y0 + 5.0 + k * 0.6), fps)
        _camera(scene, (EXIT[0] + 0.6, Y0 - 9.0, 1.3), (EXIT[0] + 0.6, Y0 + 2.0, 0.0), 34, f0, f1, 0.12)
