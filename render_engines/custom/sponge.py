"""'What if your SPONGE soaked up EVERYTHING?' (Dec 13, for Dec 14: a kitchen sponge everybody knows with a big
visible change; an idea that has never been on either channel). In the FARM world (worlds.farm):
  you mop up a spilt bucket with a little sponge -> it starts to GROW -> it is bigger than you -> it drinks the cows'
  water trough -> it drinks the whole pond -> it is bigger than the barn -> the tractor drives onto it and squeezes it
  -> a wave of water rushes down the road -> the fields are soaked -> ...so you grab a new one.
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

STAGES = ("hook", "spill", "bigger", "trough", "pond", "barn", "tractor", "wave", "fields", "again")
SPOT = Vector((14.0, -12.0, 0.0))  # on the grass between the road and the crops
POND = Vector((-14.0, -14.0, 0.0))  # on the grass strip between the fence and the crops


def _sponge(name: str, s: float, seed: int = 0):
    """A kitchen sponge `s` long: a soft yellow block with dark pores and a green scouring pad on top. The origin is
    under its middle on the ground, so scaling it makes it swell up from where it lies."""
    rng = random.Random(seed)
    w, d, h = s, 0.62 * s, 0.32 * s
    body = P._mesh_object(
        name,
        [
            (P.mat("sp_yellow", "#ffe14d", 0.9, emit=1.0), [((0, 0, 0), (w, d, h))]),
            (P.mat("sp_green", "#2f9e44", 0.9, emit=0.2), [((0, 0, h), (w * 1.0, d * 1.0, 0.09 * s))]),
        ],
    )
    pores = []
    for _ in range(60):
        side = rng.choice((-1, 1))
        if rng.random() < 0.5:
            pores.append(
                (
                    rng.uniform(-w / 2, w / 2) * 0.95,
                    side * d / 2,
                    rng.uniform(0.1, 0.9) * h,
                    0.03 * s,
                    0.012 * s,
                    0.03 * s,
                )
            )
        else:
            pores.append(
                (
                    side * w / 2,
                    rng.uniform(-d / 2, d / 2) * 0.95,
                    rng.uniform(0.1, 0.9) * h,
                    0.012 * s,
                    0.03 * s,
                    0.03 * s,
                )
            )
    holes = W.spheres(f"{name}_pores", P.mat("sp_pore", "#d9a92a", 0.9, emit=0.4), pores, 1)
    holes.parent = body
    return body


def _size(ob, frames) -> None:
    for f, k in frames:
        key(ob, "scale", f, (k, k, k))


def _pond(name: str, c, r: float, frames):
    """A round pond (blue disc) that shrinks as it is drunk: keyed as (frame, scale)."""
    ob = W.cones(name, P.mat("lake_pond", "#3f9ad6", 0.05, emit=0.3), [(0, 0, 0.0, r, r, 0.06)], 40)
    ob.location = (c.x, c.y, 0.02)
    for f, k in frames:
        key(ob, "scale", f, (k, k, 1.0))
    return ob


def _water(name: str, frames, y: float = 0.0):
    """The flood on the road: a flat blue sheet keyed as (frame, x_from, x_to, width)."""
    ob = P._mesh_object(name, [(P.mat("lake_flood", "#4aa8e0", 0.05, emit=0.35), [((0, 0, 0), (1.0, 1.0, 0.06))])])
    for f, a, b, wd in frames:
        key(ob, "location", f, ((a + b) / 2, y, 0.05))
        key(ob, "scale", f, (max(0.01, b - a), wd, 1.0))
    return ob


def _jet(c, top: float, f0: int, f1: int, n: int = 50, seed: int = 4) -> None:
    """Water squirting out of the squeezed sponge in every direction."""
    rng = random.Random(seed)
    mat = P.mat("lake_drop", "#7cc8f5", 0.05, emit=0.5)
    span = max(4, (f1 - f0) // 3)
    for i in range(n):
        ob = W.spheres(f"sp_drop{i}", mat, [(0, 0, 0, 0.5, 0.5, 0.7)], 1)
        t = f0 + rng.randrange(max(1, f1 - f0 - span))
        a = rng.uniform(0, 2 * math.pi)
        key(ob, "location", t, (c.x, c.y, top))
        key(ob, "location", t + span // 2, (c.x + 9 * math.cos(a), c.y + 9 * math.sin(a), top + rng.uniform(4, 10)))
        key(ob, "location", t + span, (c.x + 16 * math.cos(a), c.y + 16 * math.sin(a), 0.0))


def _bucket(loc):
    """A tipped-over metal bucket lying on its side."""
    b = W.cones("sp_bucket", P.mat("sp_bucket", "#9aa3ad", 0.4, metal=0.6), [(0, 0, -0.35, 0.35, 0.45, 0.7)], 16)
    b.rotation_euler = (0, math.pi / 2, 0)
    b.location = (loc[0], loc[1], 0.42)
    return b


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "barn")
    stage = stage if stage in STAGES else "barn"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.farm(scene)
    barn = world["landmark"]

    if stage == "hook":  # a sponge bigger than the barn, water pouring out as it is squeezed
        c = Vector((6.0, 24.0, 0.0))
        sp = _sponge("sp_hook", 30.0, 1)
        sp.location = tuple(c)
        for f, k in ((f0, 1.0), (f1, 0.75)):
            key(sp, "scale", f, (1.0, 1.0, k))
        _jet(c, 9.0, f0, f1, 60, 1)
        _water("sp_hook_flood", ((f0, -10.0, 20.0, 9.0), (f1, -40.0, 50.0, 9.0)))
        you = _hero((12.0, -6.0, 0.0), 0.0, f0)
        you.raise_arm(f0, at(0.15), "R", hold=50)
        you.look_at(at(0.2), (6.0, 24.0, 8.0))
        _camera(scene, (18.0, -20.0, 1.8), (10.0, 18.0, 7.0), 20, f0, f1, 0.25)
    elif stage == "spill":  # you mop up a spilt bucket... and suddenly the sponge starts to GROW
        you = _hero((SPOT.x - 2.2, SPOT.y, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        _bucket((SPOT.x + 1.9, SPOT.y + 0.6, 0.0))
        _pond("sp_puddle", SPOT + Vector((0.6, 0, 0)), 1.4, ((f0, 1.0), (at(0.6), 0.2), (f1, 0.01)))
        sp = _sponge("sp_small", 0.5, 2)
        sp.location = (SPOT.x + 0.3, SPOT.y, 0.05)
        _size(sp, ((f0, 1.0), (at(0.2), 1.1), (f1, 5.0)))
        you.look_at(at(0.3), (SPOT.x + 0.3, SPOT.y, 0.2))
        _camera(scene, (SPOT.x - 1.6, SPOT.y - 6.5, 1.9), (SPOT.x - 0.6, SPOT.y, 0.9), 24, f0, f1, 0.3)
    elif stage == "bigger":  # it is bigger than you
        you = _hero((SPOT.x - 3.6, SPOT.y, 0.0), -math.pi / 2, f0)
        key(you.root, "location", at(0.4), (SPOT.x - 3.6, SPOT.y, 0.0))
        key(you.root, "location", f1, (SPOT.x - 5.2, SPOT.y - 0.5, 0.0))
        you.look_at(at(0.4), (SPOT.x + 1.6, SPOT.y, 2.0))
        sp = _sponge("sp_mid", 6.0, 3)
        sp.location = (SPOT.x + 1.6, SPOT.y, 0.0)
        _size(sp, ((f0, 0.5), (f1, 1.0)))
        _camera(scene, (SPOT.x - 3.0, SPOT.y - 10.0, 1.9), (SPOT.x - 0.6, SPOT.y, 1.8), 24, f0, f1, 0.25)
    elif stage == "trough":  # it drinks the cows' water trough dry
        tx, ty = -70.0, 10.0
        P._mesh_object("sp_trough", [(P.mat("sp_trough", "#8a6b3d", 0.8), [((tx, ty, 0), (6.0, 1.8, 1.0))])])
        wt = P._mesh_object(
            "sp_trough_water", [(P.mat("lake_trough", "#3f9ad6", 0.05, emit=0.3), [((0, 0, 0), (5.6, 1.4, 0.05))])]
        )
        wt.location = (tx, ty, 0.9)
        key(wt, "location", f0, (tx, ty, 0.9))
        key(wt, "location", f1, (tx, ty, 0.15))
        sp = _sponge("sp_trough", 7.0, 4)
        sp.location = (tx, ty - 6.0, 0.0)
        _size(sp, ((f0, 0.85), (f1, 1.15)))
        _camera(scene, (tx + 12.0, ty - 22.0, 2.4), (tx - 1.0, ty - 2.0, 2.0), 22, f0, f1, 0.25)
    elif stage == "pond":  # it drinks the whole pond
        _pond("sp_pond", POND, 6.5, ((f0, 1.0), (f1, 0.25)))
        sp = _sponge("sp_pond_sp", 14.0, 5)
        sp.location = (POND.x + 11.0, POND.y, 0.0)
        _size(sp, ((f0, 0.8), (f1, 1.1)))
        you = _hero((POND.x - 4.0, POND.y - 5.0, 0.0), -0.6, f0)
        you.look_at(at(0.3), (POND.x + 11.0, POND.y, 3.0))
        _camera(scene, (POND.x - 14.0, POND.y - 20.0, 4.0), (POND.x + 4.0, POND.y, 1.5), 22, f0, f1, 0.25)
    elif stage == "barn":  # bigger than the barn
        sp = _sponge("sp_barn", 28.0, 6)
        sp.location = (barn.x - 30.0, barn.y - 4.0, 0.0)
        _size(sp, ((f0, 0.6), (f1, 1.0)))
        you = _hero((barn.x - 14.0, -3.0, 0.0), 0.0, f0)
        you.look_at(at(0.3), (barn.x - 30.0, barn.y, 6.0))
        _camera(scene, (barn.x - 4.0, -24.0, 2.0), (barn.x - 16.0, barn.y, 6.0), 22, f0, f1, 0.25)
    elif stage == "tractor":  # the tractor drives onto it and squeezes it: water squirts everywhere
        c = Vector((-14.0, 20.0, 0.0))
        sp = _sponge("sp_squeeze", 22.0, 7)
        sp.location = tuple(c)
        for f, k in ((f0, 1.0), (at(0.5), 0.6), (f1, 0.5)):
            key(sp, "scale", f, (1.0, 1.0, k))
        for name in ("w_tractor", "w_tractor_wheels"):
            ob = bpy.data.objects.get(name)
            if ob:
                base = Vector(ob.location)
                for f, dz, dx in ((f0, 7.2, -30.0), (at(0.5), 4.4, -22.0), (f1, 3.8, -20.0)):
                    key(ob, "location", f, tuple(base + Vector((dx, 20.0, dz))))
        _jet(c, 5.0, at(0.2), f1, 70, 7)
        _camera(scene, (c.x + 26.0, c.y - 30.0, 3.0), (c.x, c.y, 4.0), 22, f0, f1, 0.25)
    elif stage == "wave":  # a wave of water rushes down the road, right at the camera
        _water("sp_wave", ((f0, -60.0, 4.0, 10.0), (f1, -60.0, 40.0, 12.0)))
        front = W.spheres(
            "sp_cloud_foam",
            P.mat("cloud_foam", "#f4fbff", 1.0, emit=0.6),
            [(0, y, 0.6, 1.4, 1.4, 1.0) for y in range(-5, 6, 2)],
            2,
        )
        key(front, "location", f0, (4.0, 0.0, 0.0))
        key(front, "location", f1, (40.0, 0.0, 0.0))
        _camera(scene, (60.0, -9.0, 8.0), (12.0, 0.0, 0.0), 22, f0, f1, 0.25)
    elif stage == "fields":  # the fields are soaked, seen from high up
        _water("sp_fields", ((f0, -150.0, 150.0, 30.0), (f1, -200.0, 200.0, 60.0)))
        sp = _sponge("sp_flat", 22.0, 8)
        sp.location = (-14.0, 20.0, 0.0)
        key(sp, "scale", f0, (1.0, 1.0, 0.45))
        _camera(scene, (40.0, -80.0, 40.0), (0.0, 10.0, 0.0), 24, f0, f1, 0.25)
    else:  # "again": ...so you grab a new one
        you = _hero((SPOT.x - 2.2, SPOT.y, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        sp = _sponge("sp_new", 0.5, 9)
        key(sp, "location", f0, (SPOT.x - 1.3, SPOT.y, 1.1))
        key(sp, "location", f1, (SPOT.x - 1.3, SPOT.y, 1.3))
        big = _sponge("sp_far", 22.0, 7)
        big.location = (-14.0, 20.0, 0.0)
        big.scale = (1.0, 1.0, 0.5)
        you.look_at(at(0.3), (SPOT.x - 1.3, SPOT.y, 1.1))
        _camera(scene, (SPOT.x - 2.0, SPOT.y - 7.0, 1.9), (SPOT.x - 0.8, SPOT.y + 6.0, 1.4), 24, f0, f1, 0.25)
