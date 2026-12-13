"""'¿Qué pasaría si tu PATITO DE GOMA fuera GIGANTE?' (Dec 13, for Dec 14: a bath toy everybody knows with a big
visible change; an idea that has never been on either channel). In the new JUNGLE world (worlds.jungle):
  you put your rubber duck in the old bathtub at the camp -> it starts to GROW -> it is bigger than you -> it slides
  into the river and floats away -> it reaches the edge of the waterfall -> it goes over -> a giant splash in the
  pool -> it pops straight back up and floats -> it squeezes under the rope bridge -> ...but you still have another
  duck in the tub.
params: stage (one of STAGES).
"""

from __future__ import annotations

import math

from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "bath", "bigger", "river", "edge", "fall", "splash", "float", "bridge", "again")


def _duck(name: str, s: float):
    """A yellow rubber duck `s` tall: a round body with a raised tail, a big head, an orange beak and shiny black
    eyes. The origin is under its middle, on the water line (so it can float and grow from there)."""
    yellow = P.mat("duck_rubber", "#ffd21f", 0.35, emit=0.6)
    body = W.spheres(
        name,
        yellow,
        [(0, 0, 0.28 * s, 0.5 * s, 0.36 * s, 0.28 * s), (-0.36 * s, 0, 0.42 * s, 0.16 * s, 0.14 * s, 0.14 * s)],
        3,
    )
    head = W.spheres(f"{name}_head", yellow, [(0.26 * s, 0, 0.74 * s, 0.24 * s, 0.24 * s, 0.24 * s)], 3)
    beak = W.spheres(
        f"{name}_beak",
        P.mat("duck_beak", "#ff7a1a", 0.4, emit=0.5),
        [(0.5 * s, 0, 0.7 * s, 0.13 * s, 0.1 * s, 0.05 * s)],
        2,
    )
    eyes = W.spheres(
        f"{name}_eyes",
        P.mat("duck_eye", "#111111", 0.1),
        [(0.42 * s, sy * 0.12 * s, 0.82 * s, 0.035 * s, 0.035 * s, 0.045 * s) for sy in (-1, 1)],
        2,
    )
    for ob in (head, beak, eyes):
        ob.parent = body
    return body


def _size(ob, frames) -> None:
    for f, k in frames:
        key(ob, "scale", f, (k, k, k))


def _path(ob, frames) -> None:
    """Keys (frame, (x, y, z), yaw, pitch) on the duck."""
    for f, loc, yaw, pitch in frames:
        key(ob, "location", f, loc)
        key(ob, "rotation_euler", f, (0.0, pitch, yaw))


def _stand(you, loc, f0: int, f1: int) -> None:
    """Pin you at loc (the plateau is high: the hero's own height would put you on the valley floor)."""
    key(you.root, "location", f0, loc)
    key(you.root, "location", f1, loc)


def _splash(c, f_a: int, f_b: int, r: float) -> None:
    drops = [(r * math.cos(a), r * math.sin(a), 0.5, 1.6, 1.6, 1.2) for a in [k / 14 * 2 * math.pi for k in range(14)]]
    ring = W.spheres("duck_cloud_splash", P.mat("cloud_splash", "#f4fbff", 1.0, emit=0.8), drops, 2)
    ring.location = (c.x, c.y, 0.0)
    for f, k, z in ((f_a, 0.2, 0.0), ((f_a + f_b) // 2, 1.0, 6.0), (f_b, 1.4, 2.0)):
        key(ring, "scale", f, (k, k, 1.0 + z / 6))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "fall")
    stage = stage if stage in STAGES else "fall"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.jungle(scene)
    top = world["top"]
    tub, pool, bridge = world["tub"], world["pool"], world["bridge"]

    if stage == "hook":  # a duck as tall as the trees tipping over the waterfall
        d = _duck("duck_hook", 18.0)
        _path(d, ((f0, (-66.0, 0.0, top), 0.0, 0.25), (f1, (-60.5, 0.0, top - 2.0), 0.0, 0.75)))
        _camera(scene, (-30.0, -42.0, 6.0), (-62.0, 0.0, top + 2.0), 22, f0, f1, 0.25)
    elif stage == "bath":  # you put it in the bathtub... and suddenly it starts to GROW
        you = _hero((tub.x - 3.0, tub.y - 1.0, top), -math.pi / 2, f0)
        _stand(you, (tub.x - 3.0, tub.y - 1.0, top), f0, f1)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        d = _duck("duck_bath", 0.4)
        _path(d, ((f0, (tub.x - 0.6, tub.y, tub.z + 0.6), 0.3, 0.0), (at(0.2), (tub.x, tub.y, tub.z), 0.0, 0.0)))
        _size(d, ((at(0.2), 1.0), (f1, 5.5)))
        you.look_at(at(0.3), (tub.x, tub.y, tub.z + 0.5))
        _camera(scene, (tub.x - 4.0, tub.y - 7.5, top + 2.2), (tub.x - 1.6, tub.y, top + 1.3), 24, f0, f1, 0.3)
    elif stage == "bigger":  # bigger than you, the tub overflowing
        you = _hero((tub.x - 5.0, tub.y - 1.0, top), -math.pi / 2, f0)
        _stand(you, (tub.x - 5.0, tub.y - 1.0, top), f0, at(0.4))
        key(you.root, "location", f1, (tub.x - 6.6, tub.y - 1.6, top))
        d = _duck("duck_big", 4.0)
        d.location = (tub.x, tub.y, tub.z)
        _size(d, ((f0, 0.6), (f1, 1.0)))
        you.look_at(at(0.4), (tub.x, tub.y, tub.z + 3.0))
        _camera(scene, (tub.x - 3.0, tub.y - 12.0, top + 2.0), (tub.x - 1.5, tub.y, top + 2.8), 24, f0, f1, 0.25)
    elif stage == "river":  # it slides into the river and floats away towards the edge
        d = _duck("duck_river", 7.0)
        _path(d, ((f0, (-118.0, 0.0, top), 0.0, 0.0), (f1, (-84.0, 1.0, top), 0.05, 0.0)))
        you = _hero((-112.0, 10.0, top), -math.pi / 2, f0)
        _stand(you, (-112.0, 10.0, top), f0, f1)
        you.raise_arm(at(0.2), at(0.35), "R", hold=40)
        _camera(scene, (-128.0, -14.0, top + 3.0), (-98.0, 0.0, top + 3.0), 22, f0, f1, 0.25)
    elif stage == "edge":  # right at the edge of the waterfall
        d = _duck("duck_edge", 9.0)
        _path(
            d,
            (
                (f0, (-74.0, 0.0, top), 0.0, 0.0),
                (at(0.8), (-63.5, 0.0, top), 0.0, 0.08),
                (f1, (-61.5, 0.0, top), 0.0, 0.3),
            ),
        )
        _camera(scene, (-86.0, -13.0, top + 4.0), (-64.0, 0.0, top + 2.5), 22, f0, f1, 0.25)
    elif stage == "fall":  # it goes over: seen from the pool, looking up
        d = _duck("duck_fall", 9.0)
        _path(
            d,
            (
                (f0, (-60.5, 0.0, top - 1.0), 0.0, 0.6),
                (at(0.5), (-57.0, 0.0, top * 0.55), 0.0, 1.4),
                (f1, (-53.0, 0.0, 2.0), 0.0, 2.2),
            ),
        )
        _camera(scene, (-18.0, -34.0, 3.0), (-58.0, 0.0, top * 0.5), 20, f0, f1, 0.25)
    elif stage == "splash":  # a giant splash in the pool
        d = _duck("duck_splash", 9.0)
        _path(
            d,
            (
                (f0, (pool.x - 4.0, 0.0, 2.0), 0.0, 2.6),
                (at(0.4), (pool.x - 1.0, 0.0, -2.0), 0.0, 3.0),
                (f1, (pool.x, 0.0, -2.6), 0.0, 3.1),
            ),
        )
        _splash(Vector((pool.x, 0.0, 0.0)), f0, f1, 9.0)
        _camera(scene, (pool.x + 26.0, -34.0, 4.0), (pool.x - 2.0, 0.0, 6.0), 22, f0, f1, 0.25)
    elif stage == "float":  # it pops straight back up and floats
        d = _duck("duck_float", 9.0)
        _path(
            d,
            (
                (f0, (pool.x, 0.0, -6.0), 0.0, 0.2),
                (at(0.35), (pool.x + 1.0, 0.0, 1.0), 0.0, -0.15),
                (at(0.6), (pool.x + 2.0, 0.0, -0.6), 0.0, 0.06),
                (f1, (pool.x + 4.0, 0.0, 0.0), 0.05, 0.0),
            ),
        )
        _camera(scene, (pool.x + 22.0, -26.0, 3.0), (pool.x + 1.0, 0.0, 4.0), 22, f0, f1, 0.25)
    elif stage == "bridge":  # it squeezes right under the rope bridge
        d = _duck("duck_bridge", 4.5)
        _path(d, ((f0, (bridge.x - 22.0, 0.0, 0.0), 0.0, 0.0), (f1, (bridge.x + 4.0, 0.5, 0.0), 0.04, 0.0)))
        you = _hero((bridge.x, -6.0, 3.0), math.pi, f0)
        _stand(you, (bridge.x, -6.0, 2.9), f0, f1)
        you.raise_arm(at(0.1), at(0.25), "R", hold=50)
        _camera(scene, (bridge.x + 22.0, -16.0, 3.5), (bridge.x - 2.0, 0.0, 3.0), 22, f0, f1, 0.25)
    else:  # "again": ...but you still have another duck in the tub
        you = _hero((tub.x - 3.0, tub.y - 1.0, top), -math.pi / 2, f0)
        _stand(you, (tub.x - 3.0, tub.y - 1.0, top), f0, f1)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        d = _duck("duck_again", 0.4)
        _path(d, ((f0, (tub.x - 0.6, tub.y, tub.z + 0.6), 0.3, 0.0), (at(0.4), (tub.x, tub.y, tub.z), 0.0, 0.0)))
        you.look_at(at(0.3), (tub.x, tub.y, tub.z + 0.3))
        _camera(scene, (tub.x - 2.0, tub.y - 7.0, top + 2.2), (tub.x - 0.6, tub.y + 6.0, top + 1.2), 24, f0, f1, 0.25)
