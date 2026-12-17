"""'¿Qué pasaría si tu REGADERA hiciera llover en TODO el planeta?' (Dec 17, for Dec 18: an everyday object with a
planet-scale result you SEE in the first frame; an idea never used on either channel). On the FARM (worlds.farm,
the day after the beach at night):
  a giant watering can in the sky pours rain over the whole farm (hook) -> you tip your little can and a flood gushes
  out -> you water a flower and it shoots up taller than the barn -> the cows need umbrellas -> the fields grow in
  seconds -> a giant rainbow -> but then... it rains over the WHOLE planet (from space) -> even the desert turns
  green -> but if you empty it... (loop).
params: stage (one of STAGES).
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "tip", "flower", "cows", "fields", "rainbow", "planet", "desert", "again")
YOU = Vector((14.0, -6.0, 0.0))
HAND = Vector((14.9, -5.6, 1.35))  # the can in your raised hand
SKY_CAN = Vector((-10.0, 70.0, 70.0))  # the giant can over the farm


def _water_mat(name: str = "wc_water", strength: float = 0.6):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = P.mat(name, "#d6f1ff", 0.1, emit=strength * 3)
    m.diffuse_color = (0.56, 0.83, 1.0, 0.7)
    return m


def _can(name: str, at, s: float = 1.0, tilt: float = 0.0, yaw: float = 0.0, colour: str = "#3fbf6a"):
    """A watering can (body, rim, spout with a rose, handle); tilt (radians) tips it forward to pour."""
    green, dark = P.mat(f"wc_can_{colour[1:]}", colour, 0.35, metal=0.2), P.mat("wc_can_dark", "#2a7a45", 0.4)
    root = P._empty(name, tuple(at))
    body = W.cones(f"{name}_body", green, [(0, 0, 0, 0.16 * s, 0.14 * s, 0.26 * s)], 24)
    rim = W.cones(f"{name}_rim", dark, [(0, 0, 0.25 * s, 0.15 * s, 0.15 * s, 0.025 * s)], 24)
    spout = W.cones(f"{name}_spout", green, [(0, 0, 0, 0.03 * s, 0.022 * s, 0.34 * s)], 12)
    spout.location = (0.12 * s, 0, 0.06 * s)
    spout.rotation_euler = (0, math.radians(55), 0)
    rose = W.cones(f"{name}_rose", dark, [(0, 0, 0, 0.03 * s, 0.07 * s, 0.05 * s)], 16)
    rose.location = (0.12 * s + 0.28 * s, 0, 0.06 * s + 0.2 * s)
    rose.rotation_euler = (0, math.radians(55), 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1 * s, minor_radius=0.014 * s, location=(-0.13 * s, 0, 0.2 * s))
    handle = bpy.context.object
    handle.name = f"{name}_handle"
    handle.rotation_euler = (math.radians(90), 0, 0)
    handle.data.materials.append(dark)
    for ob in (body, rim, spout, rose, handle):
        ob.parent = root
    root.rotation_euler = (0, tilt, yaw)
    return root, rose


def _rose_point(root, rose) -> Vector:
    bpy.context.view_layer.update()
    return (root.matrix_world @ rose.matrix_basis).translation.copy()


def _rain(name: str, centre, radius: float, top: float, f0: int, f1: int, n: int = 500, seed: int = 3, w: float = 0.06):
    """Falling streaks in a column (radius, from the ground to `top`), falling all shot long."""
    rng = random.Random(seed)
    length = top * 0.06 + 0.4
    items = []
    for _ in range(n):
        a, r = rng.uniform(0, 2 * math.pi), radius * math.sqrt(rng.random())
        z = rng.uniform(0, 2 * top)
        items.append((centre[0] + r * math.cos(a), centre[1] + r * math.sin(a), z, w, w * 0.4, length))
    ob = W.cones(name, _water_mat(), items, 5)
    ob.visible_shadow = False
    key(ob, "location", f0, (0, 0, 0))
    key(ob, "location", f1, (0, 0, -top * 1.0))
    for fc in ob.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    return ob


def _jet(name: str, src, dst, r0: float, r1: float, f_on: int | None = None, f_full: int | None = None):
    """A gush of water from `src` to `dst` (it can shoot out over frames)."""
    src, dst = Vector(src), Vector(dst)
    d = dst - src
    ob = W.cones(name, _water_mat("wc_jet", 0.8), [(0, 0, 0, r0, r1, 1.0)], 20)
    ob.location = tuple(src)
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    ob.visible_shadow = False
    if f_on is None:
        ob.scale = (1.0, 1.0, d.length)
    else:
        key(ob, "scale", f_on, (0.2, 0.2, 0.01))
        key(ob, "scale", f_full, (1.0, 1.0, d.length))
    return ob


def _flower(name: str, at, h: float, f0: int | None = None, f1: int | None = None):
    """A daisy-like flower: green stem, two leaves, white petals round a yellow middle; grows from 0 to h."""
    root = P._empty(name, tuple(at))
    stem = W.cones(f"{name}_stem", P.mat("wc_stem", "#3f9a3f", 0.7), [(0, 0, 0, 0.05, 0.04, 1.0)], 10)
    leaves = W.spheres(
        f"{name}_leaves",
        P.mat("wc_leaf", "#56b84a", 0.7),
        [(0.18, 0, 0.35, 0.2, 0.05, 0.08), (-0.16, 0, 0.55, 0.18, 0.05, 0.07)],
        2,
    )
    petals = [
        (0.16 * math.cos(k / 8 * 2 * math.pi), -0.03, 1.02 + 0.16 * math.sin(k / 8 * 2 * math.pi), 0.11, 0.035, 0.11)
        for k in range(8)
    ]
    pet = W.spheres(f"{name}_petals", P.mat("wc_petal", "#ffffff", 0.6), petals, 2)
    mid = W.spheres(f"{name}_mid", P.mat("wc_mid", "#ffc93c", 0.6), [(0, -0.06, 1.02, 0.08, 0.05, 0.08)], 2)
    for ob in (stem, leaves, pet, mid):
        ob.parent = root
    if f0 is None:
        root.scale = (h, h, h)
    else:
        key(root, "scale", f0, (0.25, 0.25, 0.25))
        key(root, "scale", f1, (h, h, h))
    return root


def _rainbow(centre, r: float, yaw: float = 0.0):
    cols = ("#e63946", "#f4a261", "#f9e04b", "#5cc65f", "#4aa3ff", "#7b5cd6")
    for k, c in enumerate(cols):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r - k * r * 0.03,
            minor_radius=r * 0.016,
            major_segments=96,
            minor_segments=8,
            location=tuple(centre),
        )
        ob = bpy.context.object
        ob.name = f"wc_rainbow{k}"
        ob.rotation_euler = (math.radians(90), 0, yaw)
        ob.data.materials.append(P.mat(f"wc_rb{k}", c, 0.5, emit=1.6))
        ob.visible_shadow = False


def _you(f0: int, f1: int, aim, raise_at: int):
    you = _hero(tuple(YOU), 0.35, f0)
    you.raise_arm(f0, raise_at, "R", hold=max(40, f1 - f0))
    you.look_at(f0, tuple(aim))
    return you


def _grey_sky(scene) -> None:
    W.sky(scene, "#dfe6ee", "#8fa9c6", sun=2.6, sun_dir=(50, -30))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "hook")
    stage = stage if stage in STAGES else "hook"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    if stage == "planet":  # from space: a giant can pours rain over the whole Earth
        from render_engines.custom.frisbee import _earth

        _earth(f0, f1, 0.3)
        P.clouds("wc_space_clouds", (0.0, 0.0), 9.0, 10, 9.5, 10.8, seed=8, size=(2, 4))
        root, rose = _can("wc_space_can", (-4.0, -2.0, 16.0), 26.0, math.radians(38), math.radians(-20))
        src = _rose_point(root, rose)
        _jet("wc_space_jet", src, (0.0, 0.0, 9.0), 0.8, 7.0, f0, at(0.45))
        _camera(scene, (-8.0, -42.0, 10.0), (0.0, 0.0, 6.0), 30, f0, f1, 0.1)
        return

    if stage == "desert":  # even the desert turns green: grass spreading, a lake, flowers
        W.desert(scene)
        rng = random.Random(21)
        grass = [
            (rng.uniform(-10, 60), rng.choice((-1, 1)) * rng.uniform(8, 60), 0.0, r, r * 0.8, 0.12)
            for r in [rng.uniform(3, 9) for _ in range(60)]
        ]
        g = W.cones("wc_green", P.mat("wc_grass", "#5cc65f", 0.9), grass, 16)
        key(g, "scale", f0, (0.05, 0.05, 1.0))
        key(g, "scale", at(0.8), (1.0, 1.0, 1.0))
        lake = W.cones("wc_lake", _water_mat("wc_lake", 0.3), [(30.0, 30.0, 0.0, 14.0, 14.0, 0.15)], 40)
        key(lake, "scale", at(0.2), (0.05, 0.05, 1.0))
        key(lake, "scale", at(0.9), (1.0, 1.0, 1.0))
        for k in range(14):
            _flower(
                f"wc_df{k}", (rng.uniform(0, 40), rng.uniform(-12, -4), 0), 1.4, at(0.3 + 0.03 * k), at(0.55 + 0.03 * k)
            )
        _rain("wc_desert_rain", (25.0, 10.0), 40.0, 40.0, f0, f1, 700, 9, 0.08)
        _camera(scene, (-6.0, -26.0, 4.5), (25.0, 10.0, 1.0), 22, f0, f1, 0.15)
        return

    W.farm(scene)
    if stage != "rainbow":
        _grey_sky(scene)

    if stage == "hook":  # a GIANT watering can in the sky pours rain over the whole farm
        root, rose = _can("wc_sky_can", SKY_CAN, 120.0, math.radians(40), math.radians(-60))
        src = _rose_point(root, rose)
        _jet("wc_sky_jet", src, src + Vector((6.0, -4.0, -18.0)), 1.2, 6.0)
        _rain("wc_sky_rain", (20.0, 30.0), 30.0, 60.0, f0, f1, 900, 4, 0.1)
        _you(f0, f1, SKY_CAN, f0 + 1)
        _can("wc_can", HAND, 1.0, 0.0, 0.35)
        _camera(scene, (12.0, -10.5, 1.3), (16.0, 30.0, 28.0), 16, f0, f1, 0.12)
    elif stage == "tip":  # close: you tip your little can... and a flood gushes out
        aim = Vector((22.0, 4.0, 0.0))
        _you(f0, f1, aim, f0 + 1)
        root, rose = _can("wc_can", HAND, 1.0, 0.0, 0.35)
        key(root, "rotation_euler", f0, (0, 0, 0.35))
        key(root, "rotation_euler", at(0.3), (0, math.radians(45), 0.35))
        src = _rose_point(root, rose)
        _jet("wc_flood", src, aim, 0.05, 3.5, at(0.3), at(0.6))
        _camera(scene, (11.2, -3.0, 1.6), (15.0, -5.8, 1.2), 22, f0, f1, 0.3)
    elif stage == "flower":  # a flower shoots up taller than the barn
        at_f = Vector((22.0, 16.0, 0.0))
        _you(f0, f1, at_f + Vector((0, 0, 10)), f0 + 1)
        _can("wc_can", HAND, 1.0, math.radians(40), 0.6)
        _flower("wc_big_flower", at_f, 16.0, at(0.1), at(0.7))
        _rain("wc_flower_rain", at_f, 4.0, 20.0, f0, f1, 150, 5)
        _camera(scene, (-2.0, -2.0, 2.5), (22.0, 16.0, 9.0), 18, f0, f1, 0.15)
    elif stage == "cows":  # the cows need umbrellas
        rng = random.Random(7)
        tops, poles, bodies, patches = [], [], [], []
        for k in range(9):  # our own little herd right in front of the camera, each under a red umbrella
            x, y = -96.0 + (k % 3) * 6.0 + rng.uniform(-1, 1), 16.0 + (k // 3) * 6.0 + rng.uniform(-1, 1)
            tops.append((x, y, 3.0, 2.6, 0.1, 1.0))
            poles.append((x, y, 0.0, 0.06, 0.06, 3.1))
            bodies += [((x, y, 0.8), (2.4, 1.0, 1.1)), ((x + 1.4, y, 1.4), (0.7, 0.6, 0.6))]
            bodies += [((x + dx, y + dy, 0), (0.22, 0.22, 0.8)) for dx in (-0.9, 0.9) for dy in (-0.35, 0.35)]
            patches.append(((x + rng.uniform(-0.6, 0.6), y - 0.51, 1.1), (0.8, 0.04, 0.6)))
        P._mesh_object(
            "wc_cows", [(P.mat("w_cow", "#f4f1ea", 0.9), bodies), (P.mat("w_cow_patch", "#2b2b2b", 0.9), patches)]
        )
        W.cones("wc_umbrellas", P.mat("wc_umbrella", "#e63946", 0.5), tops, 12)
        W.cones("wc_poles", P.mat("wc_pole", "#2b2b2b", 0.5), poles, 6)
        _rain("wc_cow_rain", (-90.0, 22.0), 22.0, 30.0, f0, f1, 700, 6)
        _camera(scene, (-86.0, 2.0, 3.0), (-90.0, 24.0, 2.0), 24, f0, f1, 0.2)
    elif stage == "fields":  # the fields grow in seconds: tall green crops rising out of the ground
        rng = random.Random(11)
        stalks = [(rng.uniform(60, 160), rng.uniform(-40, -10), 0.0, 0.25, 0.05, rng.uniform(3, 5)) for _ in range(500)]
        crops = W.cones("wc_crops", P.mat("wc_crop", "#4caf50", 0.8), stalks, 6)
        key(crops, "scale", f0, (1.0, 1.0, 0.05))
        key(crops, "scale", at(0.75), (1.0, 1.0, 1.0))
        _rain("wc_field_rain", (110.0, -25.0), 50.0, 40.0, f0, f1, 1000, 7)
        _camera(scene, (70.0, -60.0, 3.5), (110.0, -20.0, 2.0), 22, f0, f1, 0.15)
    elif stage == "rainbow":  # the rain stops... and a GIANT rainbow over the farm
        _rainbow((30.0, 160.0, -10.0), 120.0, math.radians(0))
        _you(f0, f1, (30.0, 160.0, 60.0), f0 + 1)
        _can("wc_can", HAND, 1.0, 0.0, 0.35)
        _camera(scene, (8.0, -22.0, 1.8), (24.0, 60.0, 30.0), 16, f0, f1, 0.1)
    else:  # "again": you look into your little can... the last drop falls (loops into the hook)
        aim = Vector((16.0, -3.0, 0.4))
        _you(f0, f1, aim, f0 + 1)
        root, rose = _can("wc_can", HAND, 1.0, math.radians(50), 0.35)
        src = _rose_point(root, rose)
        drop = W.spheres("wc_drop", _water_mat("wc_drop", 0.8), [(0, 0, 0, 0.03, 0.03, 0.045)], 2)
        key(drop, "location", at(0.3), tuple(src))
        key(drop, "location", at(0.7), (src.x, src.y, 0.02))
        _camera(scene, (11.4, -3.2, 1.5), (14.9, -5.7, 1.1), 26, f0, f1, 0.3)
