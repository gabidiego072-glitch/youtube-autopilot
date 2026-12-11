"""'¿Qué pasaría si tu CALABAZA no parara de CRECER?' (Dec 11, for Dec 12: something from a garden everybody knows
with a big visible change; an idea that has never been on either channel). In the FARM world (worlds.farm):
  you water a little pumpkin -> it starts to GROW -> it is bigger than you -> it lifts the tractor -> it is bigger
  than the barn -> it breaks loose and rolls down the road -> it bowls the hay bales over -> it stops right at the
  windmill -> you cut a door in it: your new house -> ...but you still have one more seed.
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

STAGES = ("hook", "seed", "grow", "tractor", "barn", "roll", "bales", "mill", "house", "again")
PATCH = Vector((18.0, -14.0, 0.0))  # the pumpkin patch, on the grass between the road and the crops


def _pumpkin(name: str, r: float, centred: bool = False, seed: int = 0):
    """A ribbed orange pumpkin of radius r: ten lobes round a short green stalk. The origin sits under it on the
    ground (so scaling it makes it grow up from the soil) or, with centred=True, in its middle (so it can roll)."""
    rng = random.Random(seed)
    z = 0.0 if centred else 0.78 * r
    lobes = []
    for k in range(10):
        a = k / 10 * 2 * math.pi
        w = r * rng.uniform(0.46, 0.52)
        lobes.append((0.5 * r * math.cos(a), 0.5 * r * math.sin(a), z, w, w, 0.78 * r))
    body = W.spheres(name, P.mat("pk_orange", "#ff8c1a", 0.45, emit=0.9), lobes, 3)
    stalk = W.cones(
        f"{name}_stalk", P.mat("pk_stalk", "#4f7a2a", 0.8), [(0, 0, z + 0.62 * r, 0.12 * r, 0.07 * r, 0.4 * r)]
    )
    stalk.parent = body
    return body


def _size(ob, frames) -> None:
    for f, s in frames:
        key(ob, "scale", f, (s, s, s))


def _roll(ob, r: float, path, f_a: int, f_b: int, steps: int = 12, ease: bool = False) -> None:
    """Roll a centred pumpkin of radius r along the straight line path[0] -> path[1] (turning as it goes)."""
    a, b = Vector(path[0]), Vector(path[1])
    d = b - a
    axis = Vector((-d.y, d.x, 0)).normalized() if d.length else Vector((0, 1, 0))
    for j in range(steps + 1):
        u = j / steps
        e = 1 - (1 - u) ** 2 if ease else u
        p = a + d * e
        key(ob, "location", int(f_a + (f_b - f_a) * u), (p.x, p.y, r * 0.78))
        turn = d.length * e / r
        key(ob, "rotation_euler", int(f_a + (f_b - f_a) * u), tuple(axis * turn))


def _can(loc):
    """A green watering can held out in front of you, with water pouring from its spout."""
    x, y, z = loc
    P._mesh_object(
        "pk_can",
        [
            (P.mat("pk_can", "#3aa35b", 0.4, metal=0.3), [((x, y, z), (0.7, 0.45, 0.55))]),
            (P.mat("pk_can_spout", "#2f8a4c", 0.4), [((x + 0.6, y, z + 0.25), (0.7, 0.1, 0.1))]),
        ],
    )
    return Vector((x + 0.95, y, z + 0.25))


def _pour(spout, f0: int, f1: int, n: int = 40, seed: int = 2) -> None:
    rng = random.Random(seed)
    mat = P.mat("pk_water", "#59b9f2", 0.1, emit=0.3)
    span = max(2, (f1 - f0) // 3)
    for i in range(n):
        ob = W.spheres(f"pk_water{i}", mat, [(0, 0, 0, 0.06, 0.06, 0.1)], 1)
        t = f0 + rng.randrange(max(1, f1 - f0 - span))
        key(ob, "location", t, tuple(spout))
        key(
            ob, "location", t + span, tuple(spout + Vector((0.5 + rng.uniform(0, 0.4), rng.uniform(-0.15, 0.15), -1.6)))
        )


def _bales(centre, f_hit: int, fps_span: int, n: int = 7, seed: int = 9) -> None:
    """Round hay bales lying on the road that are thrown up and away when the pumpkin hits them."""
    rng = random.Random(seed)
    mat = P.mat("pk_hay", "#d9b44a", 1.0)
    for i in range(n):
        b = W.cones(f"pk_bale{i}", mat, [(0, 0, -0.7, 0.9, 0.9, 1.4)], 14)
        x, y = centre.x + rng.uniform(-3, 3), centre.y + rng.uniform(-2.5, 2.5)
        b.rotation_euler = (math.pi / 2, 0, rng.uniform(0, math.pi))
        key(b, "location", f_hit + i, (x, y, 0.9))
        top = (x - rng.uniform(4, 9), y + rng.uniform(-8, 8), rng.uniform(6, 12))
        key(b, "location", f_hit + i + fps_span // 2, top)
        key(b, "location", f_hit + i + fps_span, (top[0] - 4, top[1] * 1.3, 0.9))
        key(b, "rotation_euler", f_hit + i + fps_span, (math.pi / 2 + rng.uniform(3, 7), rng.uniform(-3, 3), 0))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "barn")
    stage = stage if stage in STAGES else "barn"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.farm(scene)
    barn = world["landmark"]

    if stage == "hook":  # a pumpkin taller than the barn beside it, still swelling
        pk = _pumpkin("pk_giant", 11.0, seed=1)
        pk.location = (6.0, 26.0, 0.0)
        _size(pk, ((f0, 0.82), (f1, 1.0)))
        you = _hero((10.0, 4.0, 0.0), 0.0, f0)
        you.raise_arm(f0, at(0.15), "R", hold=50)
        you.look_at(at(0.2), (6.0, 26.0, 14.0))
        _camera(scene, (14.0, -10.0, 1.6), (9.0, 20.0, 9.5), 20, f0, f1, 0.25)
    elif stage == "seed":  # you water it... and suddenly it starts to GROW
        you = _hero((PATCH.x - 2.4, PATCH.y, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        spout = _can((PATCH.x - 1.6, PATCH.y + 0.1, 1.3))
        _pour(spout, f0, at(0.6))
        pk = _pumpkin("pk_small", 1.0, seed=2)
        pk.location = (PATCH.x + 0.4, PATCH.y, 0.0)
        _size(pk, ((f0, 0.3), (at(0.3), 0.45), (f1, 1.5)))
        you.look_at(at(0.3), (PATCH.x + 0.4, PATCH.y, 1.0))
        _camera(scene, (PATCH.x - 2.0, PATCH.y - 7.5, 2.4), (PATCH.x - 1.0, PATCH.y, 1.1), 24, f0, f1, 0.3)
    elif stage == "grow":  # it is bigger than you
        you = _hero((PATCH.x - 3.0, PATCH.y, 0.0), -math.pi / 2, f0)
        key(you.root, "location", at(0.4), (PATCH.x - 3.0, PATCH.y, 0.0))
        key(you.root, "location", f1, (PATCH.x - 5.0, PATCH.y - 0.4, 0.0))
        you.look_at(at(0.4), (PATCH.x + 1.5, PATCH.y, 4.0))
        pk = _pumpkin("pk_mid", 2.6, seed=3)
        pk.location = (PATCH.x + 1.5, PATCH.y, 0.0)
        _size(pk, ((f0, 0.45), (f1, 1.0)))
        _camera(scene, (PATCH.x - 3.0, PATCH.y - 10.0, 2.2), (PATCH.x - 1.2, PATCH.y, 2.4), 24, f0, f1, 0.25)
    elif stage == "tractor":  # it grows right under the tractor and lifts it up
        tx, ty = 8.0, -2.4
        pk = _pumpkin("pk_lift", 4.0, seed=4)
        pk.location = (tx, ty, 0.0)
        _size(pk, ((f0, 0.15), (f1, 1.0)))
        for name in ("w_tractor", "w_tractor_wheels"):
            ob = bpy.data.objects.get(name)
            if ob:
                base = Vector(ob.location)
                for f, s in ((f0, 0.15), (at(0.5), 0.575), (f1, 1.0)):
                    key(ob, "location", f, tuple(base + Vector((0, 0, max(0.0, 1.56 * 4.0 * s - 0.6)))))
        _camera(scene, (tx - 3.0, ty - 15.0, 1.5), (tx, ty, 3.6), 22, f0, f1, 0.25)
    elif stage == "barn":  # bigger than the barn
        pk = _pumpkin("pk_barn", 9.0, seed=5)
        pk.location = (6.0, 26.0, 0.0)
        _size(pk, ((f0, 0.45), (f1, 1.0)))
        you = _hero((14.0, 2.5, 0.0), 0.0, f0)
        you.look_at(at(0.3), (6.0, 26.0, 10.0))
        _camera(scene, (20.0, -14.0, 2.0), (16.0, 20.0, 7.0), 22, f0, f1, 0.25)
    elif stage == "roll":  # it breaks loose and rolls down the road, right at the camera
        pk = _pumpkin("pk_roll", 5.0, centred=True, seed=6)
        _roll(pk, 5.0, ((60.0, 0.0), (22.0, 0.0)), f0, f1)
        _camera(scene, (6.0, -7.0, 1.5), (30.0, 0.0, 4.0), 22, f0, f1, 0.2)
    elif stage == "bales":  # it bowls the hay bales over
        pk = _pumpkin("pk_bowl", 5.0, centred=True, seed=7)
        _roll(pk, 5.0, ((30.0, 0.0), (-14.0, 0.0)), f0, f1)
        _bales(Vector((4.0, 0.0, 0.0)), at(0.45), max(12, (f1 - f0) // 2))
        _camera(scene, (-2.0, -22.0, 2.5), (6.0, 0.0, 3.5), 24, f0, f1, 0.25)
    elif stage == "mill":  # it stops right at the windmill, and the blades stop too
        wx, wy = -40.0, 30.0
        pk = _pumpkin("pk_mill", 6.0, centred=True, seed=8)
        _roll(pk, 6.0, ((wx + 30.0, wy - 26.0), (wx + 8.5, wy - 7.0)), f0, at(0.7), ease=True)
        bl = bpy.data.objects.get("w_blades")
        if bl:
            bl.animation_data_clear()
            key(bl, "rotation_euler", f0, (0, 0, 0))
            key(bl, "rotation_euler", at(0.7), (0, 1.6, 0))
            key(bl, "rotation_euler", f1, (0, 1.65, 0))
        _camera(scene, (wx + 22.0, wy - 34.0, 2.5), (wx + 6.0, wy - 3.0, 8.0), 22, f0, f1, 0.25)
    elif stage == "house":  # you cut a door in it: your new house
        c = Vector((-4.0, 26.0, 0.0))
        _pumpkin("pk_house", 7.0, seed=9).location = c
        front = c + Vector((0, -7.0 * 0.9, 0))
        P._mesh_object(
            "pk_door",
            [
                (P.mat("pk_door", "#5a3218", 0.8), [((front.x, front.y - 0.3, 0.0), (2.2, 0.6, 3.4))]),
                (
                    P.mat("pk_window", "#ffd36b", 0.5, emit=2.0),
                    [((front.x + dx, front.y + 0.4, 6.5), (1.6, 0.6, 1.4)) for dx in (-3.2, 3.2)],
                ),
            ],
        )
        you = _hero((front.x + 2.4, front.y - 2.0, 0.0), math.pi, f0)
        you.raise_arm(at(0.2), at(0.35), "L", hold=40)
        _camera(scene, (front.x + 4.0, front.y - 13.0, 2.6), (front.x + 1.2, front.y, 4.2), 24, f0, f1, 0.25)
    else:  # "again": ...but you still have one more seed
        you = _hero((PATCH.x - 2.4, PATCH.y, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        spout = _can((PATCH.x - 1.6, PATCH.y + 0.1, 1.3))
        _pour(spout, f0, f1, 30, 5)
        pk = _pumpkin("pk_seedling", 1.0, seed=10)
        pk.location = (PATCH.x + 0.4, PATCH.y, 0.0)
        _size(pk, ((f0, 0.05), (f1, 0.45)))
        big = _pumpkin("pk_far", 7.0, seed=9)
        big.location = (6.0, 26.0, 0.0)
        you.look_at(at(0.3), (PATCH.x + 0.4, PATCH.y, 0.4))
        _camera(scene, (PATCH.x - 2.5, PATCH.y - 8.0, 2.4), (PATCH.x - 1.0, PATCH.y + 6.0, 1.6), 24, f0, f1, 0.25)
    _ = barn
