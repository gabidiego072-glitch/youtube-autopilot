"""'¿Qué pasaría si tu CUBITO DE HIELO fuera GIGANTE?' (Dec 12, for Dec 13: something from the kitchen everybody
knows with a big visible change; an idea that has never been on either channel). In the DESERT world (worlds.desert):
  you drop an ice cube from your glass onto the hot road -> it starts to GROW -> it is bigger than you -> bigger
  than the petrol station -> the sun starts to melt it -> a river runs down the road -> the cactus are standing in
  water -> a lake in the middle of the desert -> what is left of it floats -> ...and your glass still has one more.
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

STAGES = ("hook", "drop", "grow", "station", "melt", "river", "cactus", "lake", "float", "again")
SPOT = Vector((-6.0, -3.0, 0.0))  # where the cube lands: on the road, left of the petrol station (x = 20)


def _ice(name: str, size: float, seed: int = 0):
    """A clear pale-blue ice cube with rounded edges and a few bubbles frozen inside; the origin sits under it on
    the ground, so scaling it makes it grow up from the road. 'glass' in the names: no outline."""
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    ob = bpy.context.active_object
    ob.name = name
    ob.location = (0, 0, 0)
    for v in ob.data.vertices:
        v.co.z += 0.5
    ob.scale = (1, 1, 1)
    bev = ob.modifiers.new("round", "BEVEL")
    bev.width, bev.segments = 0.12, 4
    m = bpy.data.materials.get("ice_glass")
    if not m:
        m = P.mat("ice_glass", "#d8f3ff", 0.05, emit=0.25)
        b = m.node_tree.nodes["Principled BSDF"]
        for k, v in (("Transmission Weight", 0.85), ("IOR", 1.31), ("Coat Weight", 0.6)):
            if k in b.inputs:
                b.inputs[k].default_value = v
    ob.data.materials.append(m)
    rng = random.Random(seed)
    bubbles = [
        (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0.2, 0.8), r, r, r)
        for r in [rng.uniform(0.02, 0.06) for _ in range(14)]
    ]
    bub = W.spheres(f"{name}_bubbles", P.mat("ice_glass_bubble", "#ffffff", 0.2, emit=0.6), bubbles, 1)
    bub.parent = ob
    holder = P._empty(f"{name}_root", (0, 0, 0))
    ob.parent = holder
    ob.scale = (size, size, size)
    return holder


def _size(ob, frames) -> None:
    for f, s in frames:
        key(ob, "scale", f, (s, s, s))


def _melt(ob, frames) -> None:
    """Melting: the cube sinks and spreads a little (wide and low), keyed as (frame, scale, squash)."""
    for f, s, q in frames:
        key(ob, "scale", f, (s * (1 + 0.15 * q), s * (1 + 0.15 * q), s * (1 - 0.6 * q)))


def _water(name: str, centre, size, frames, z: float = 0.02, deep: bool = False):
    """A flat blue pool (a puddle, the river on the road, a lake) that spreads out: keyed as (frame, sx, sy)."""
    m = P.mat("lake_deep", "#1f6fb8", 0.05, emit=0.15) if deep else P.mat("lake_water", "#3fa3e8", 0.05, emit=0.35)
    ob = P._mesh_object(name, [(m, [((0, 0, 0), (1.0, 1.0, 0.04))])])
    ob.location = (centre[0], centre[1], z)
    for f, sx, sy in frames:
        key(ob, "scale", f, (size[0] * sx, size[1] * sy, 1.0))
    return ob


def _drips(centre, top: float, f0: int, f1: int, n: int = 40, spread: float = 4.0, seed: int = 3) -> None:
    """Drops of melt water running off the cube's edges and falling to the ground."""
    rng = random.Random(seed)
    mat = P.mat("lake_drop", "#7cc8f5", 0.05, emit=0.4)
    span = max(3, (f1 - f0) // 4)
    for i in range(n):
        ob = W.spheres(f"ice_drop{i}", mat, [(0, 0, 0, 0.12, 0.12, 0.2)], 1)
        t = f0 + rng.randrange(max(1, f1 - f0 - span))
        a = rng.uniform(0, 2 * math.pi)
        x, y = centre.x + spread * math.cos(a), centre.y + spread * math.sin(a)
        key(ob, "location", t, (x, y, top * rng.uniform(0.5, 1.0)))
        key(ob, "location", t + span, (x * 1.0, y, 0.0))


def _glass(loc):
    """Your glass of water, held out in front of you."""
    x, y, z = loc
    P._mesh_object(
        "ice_cup",
        [
            (P.mat("ice_glass_cup", "#e8f7ff", 0.05, emit=0.3), [((x, y, z), (0.36, 0.36, 0.55))]),
            (P.mat("lake_cup_water", "#5ab4ee", 0.1, emit=0.3), [((x, y, z + 0.05), (0.32, 0.32, 0.35))]),
        ],
    )


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "station")
    stage = stage if stage in STAGES else "station"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    W.desert(scene)
    gx = 20.0  # the petrol station canopy is at (gx, 12), 5 m up

    if stage == "hook":  # a cube taller than the petrol station, dripping in the sun
        c = _ice("ice_hook", 14.0, seed=1)
        c.location = (-2.0, 14.0, 0.0)
        _size(c, ((f0, 0.9), (f1, 1.0)))
        _water("ice_pool_hook", (-2.0, 14.0), (20.0, 20.0), ((f0, 1.0, 1.0), (f1, 1.25, 1.25)))
        _drips(Vector((-2.0, 14.0, 0)), 13.0, f0, f1, 50, 7.5, 1)
        you = _hero((6.0, -4.0, 0.0), 0.0, f0)
        you.raise_arm(f0, at(0.15), "R", hold=50)
        you.look_at(at(0.2), (-2.0, 14.0, 10.0))
        _camera(scene, (12.0, -18.0, 1.6), (2.0, 12.0, 8.0), 20, f0, f1, 0.25)
    elif stage == "drop":  # it falls out of your glass... and suddenly it starts to GROW
        you = _hero((SPOT.x - 2.4, SPOT.y, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        _glass((SPOT.x - 1.7, SPOT.y, 1.15))
        c = _ice("ice_small", 0.35, seed=2)
        key(c, "location", f0, (SPOT.x - 1.4, SPOT.y, 1.3))
        key(c, "location", at(0.22), (SPOT.x - 0.2, SPOT.y, 0.0))
        key(c, "rotation_euler", f0, (0.0, 0.0, 0.0))
        key(c, "rotation_euler", at(0.22), (0.0, 0.0, 0.5))
        _size(c, ((at(0.22), 1.0), (f1, 4.2)))
        you.look_at(at(0.3), (SPOT.x + 0.3, SPOT.y, 0.6))
        _camera(scene, (SPOT.x - 1.6, SPOT.y - 7.0, 1.9), (SPOT.x - 0.6, SPOT.y, 1.0), 24, f0, f1, 0.3)
    elif stage == "grow":  # it is bigger than you
        you = _hero((SPOT.x - 3.6, SPOT.y, 0.0), -math.pi / 2, f0)
        key(you.root, "location", at(0.4), (SPOT.x - 3.6, SPOT.y, 0.0))
        key(you.root, "location", f1, (SPOT.x - 5.4, SPOT.y - 0.4, 0.0))
        you.look_at(at(0.4), (SPOT.x + 1.0, SPOT.y, 3.0))
        c = _ice("ice_mid", 3.0, seed=3)
        c.location = (SPOT.x + 1.0, SPOT.y, 0.0)
        _size(c, ((f0, 0.45), (f1, 1.0)))
        _camera(scene, (SPOT.x - 3.0, SPOT.y - 10.0, 1.9), (SPOT.x - 1.0, SPOT.y, 2.0), 24, f0, f1, 0.25)
    elif stage == "station":  # bigger than the petrol station
        c = _ice("ice_big", 12.0, seed=4)
        c.location = (gx - 16.0, 14.0, 0.0)
        _size(c, ((f0, 0.5), (f1, 1.0)))
        you = _hero((gx - 2.0, -4.0, 0.0), 0.0, f0)
        you.look_at(at(0.3), (gx - 16.0, 14.0, 9.0))
        _camera(scene, (gx + 6.0, -20.0, 1.8), (gx - 6.0, 10.0, 6.5), 22, f0, f1, 0.25)
    elif stage == "melt":  # the sun starts to melt it: water pours off every edge
        p = Vector((gx - 16.0, 14.0, 0.0))
        c = _ice("ice_melt", 12.0, seed=4)
        c.location = tuple(p)
        _melt(c, ((f0, 1.0, 0.0), (f1, 1.0, 0.3)))
        _drips(p, 12.0, f0, f1, 70, 6.5, 4)
        _water("ice_pool", (p.x, p.y), (16.0, 16.0), ((f0, 0.9, 0.9), (f1, 1.6, 1.6)))
        _camera(scene, (p.x + 14.0, p.y - 26.0, 2.0), (p.x, p.y, 5.0), 24, f0, f1, 0.25)
    elif stage == "river":  # a river runs down the road, right at the camera
        p = Vector((gx - 16.0, 14.0, 0.0))
        c = _ice("ice_river", 12.0, seed=4)
        c.location = tuple(p)
        _melt(c, ((f0, 1.0, 0.35), (f1, 1.0, 0.45)))
        _water("ice_pool_r", (p.x, p.y), (16.0, 16.0), ((f0, 1.7, 1.7), (f1, 1.9, 1.9)))
        r = _water("ice_road_river", (p.x - 20.0, 0.0), (40.0, 9.0), ((f0, 0.1, 1.0), (f1, 1.0, 1.0)), z=0.03)
        key(r, "location", f0, (p.x - 2.0, 0.0, 0.03))
        key(r, "location", f1, (p.x - 20.0, 0.0, 0.03))
        _camera(scene, (p.x - 44.0, -6.0, 1.5), (p.x - 10.0, 2.0, 2.5), 22, f0, f1, 0.25)
    elif stage == "cactus":  # the cactus are standing in water
        _water("ice_flood", (-30.0, -20.0), (90.0, 70.0), ((f0, 0.6, 0.6), (f1, 1.0, 1.0)), z=0.05)
        W.cones(
            "ice_cactus",
            P.mat("w_cactus", "#3f8a4a", 0.8),
            [(x, y, 0, 0.5, 0.5, h) for x, y, h in ((-24, -16, 5.5), (-30, -24, 4.0), (-18, -26, 6.5))]
            + [(x, y, h, 0.5, 0.0, 0.5) for x, y, h in ((-24, -16, 5.5), (-30, -24, 4.0), (-18, -26, 6.5))],
            10,
        )
        you = _hero((-20.0, -33.0, 0.0), 0.0, f0)
        you.look_at(at(0.2), (-24.0, -16.0, 3.0))
        key(you.root, "location", f0, (-20.0, -33.0, 0.0))
        key(you.root, "location", f1, (-20.0, -31.0, 0.0))
        _camera(scene, (-14.0, -44.0, 1.6), (-22.0, -20.0, 3.0), 22, f0, f1, 0.25)
    elif stage == "lake":  # a lake in the middle of the desert, seen from high up
        p = Vector((gx - 16.0, 14.0, 0.0))
        _water("ice_lake", (p.x - 10.0, 0.0), (140.0, 110.0), ((f0, 0.75, 0.75), (f1, 1.0, 1.0)), z=0.05, deep=True)
        c = _ice("ice_lake_cube", 7.0, seed=5)
        c.location = tuple(p)
        _melt(c, ((f0, 1.0, 0.4), (f1, 1.0, 0.5)))
        _camera(scene, (p.x + 30.0, p.y - 62.0, 16.0), (p.x - 4.0, p.y + 10.0, 3.0), 22, f0, f1, 0.25)
    elif stage == "float":  # what is left of it floats on the lake (ice floats on water)
        p = Vector((gx - 18.0, 6.0, 0.0))
        _water("ice_lake_f", (p.x - 10.0, 0.0), (140.0, 110.0), ((f0, 1.0, 1.0), (f1, 1.0, 1.0)), z=0.05)
        c = _ice("ice_float", 5.0, seed=6)
        for f, dx, z, rz in ((f0, 0.0, -0.4, 0.0), (at(0.5), 1.5, -0.25, 0.12), (f1, 3.0, -0.4, 0.25)):
            key(c, "location", f, (p.x + dx, p.y, z))
            key(c, "rotation_euler", f, (0.05 * math.sin(rz * 20), 0.0, rz))
        you = _hero((p.x - 9.0, p.y - 8.0, 0.0), -0.6, f0)
        you.raise_arm(at(0.2), at(0.35), "R", hold=40)
        _camera(scene, (p.x - 6.0, p.y - 22.0, 2.4), (p.x + 1.0, p.y, 2.0), 22, f0, f1, 0.25)
    else:  # "again": ...but your glass still has one more cube
        you = _hero((SPOT.x - 2.4, SPOT.y, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        _glass((SPOT.x - 1.7, SPOT.y, 1.15))
        c = _ice("ice_last", 0.35, seed=7)
        key(c, "location", at(0.3), (SPOT.x - 1.7, SPOT.y, 1.5))
        key(c, "location", f1, (SPOT.x - 0.6, SPOT.y, 0.0))
        _water("ice_lake_back", (SPOT.x + 30.0, 40.0), (90.0, 60.0), ((f0, 1.0, 1.0), (f1, 1.0, 1.0)), z=0.05)
        you.look_at(at(0.3), (SPOT.x - 0.6, SPOT.y, 0.4))
        _camera(scene, (SPOT.x - 2.0, SPOT.y - 7.5, 2.0), (SPOT.x - 0.4, SPOT.y + 6.0, 1.2), 24, f0, f1, 0.25)
