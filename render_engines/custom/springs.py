"""'What if your shoes had SPRINGS?' (Dec 6: an everyday thing with a visible physical change, like the house on
wheels, the best video of both channels; an idea that has never been on either channel). ONE pair of shoes, ONE trip
to school, each part caused by the last:
  you are already bouncing in front of your house -> one bounce higher than the roof -> across the park in giant hops
  -> right over the road and the cars -> one huge bounce over the river -> faster and faster hops -> you land at
  school -> everyone wants a pair... and that's what happens.
params: stage (one of STAGES). The hill, the town, the river and the school are the zipline video's (zipline.py), with
a new story and new shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import zipline as Z
from render_engines.custom.ramp import _camera, _hero
from render_engines.custom.wheels import ground_z

SEED = 707
STAGES = ("hook", "boing", "higher", "park", "road", "river", "faster", "school", "friends", "again")
SPRING_H = 0.55  # the springs under your shoes, at rest
HOME_X = 12.0  # in front of your house, on the hill
COLOURS = {"body": "#f07c22", "accent": "#1f2a44", "hair": "#2b1a10"}


def _spring(name: str):
    """A steel coil spring: a helix with a round section."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.028, 3
    sp = cu.splines.new("POLY")
    n = 6 * 16
    sp.points.add(n)
    for i in range(n + 1):
        a = i / 16 * 2 * math.pi
        sp.points[i].co = (0.11 * math.cos(a), 0.11 * math.sin(a), SPRING_H * i / n, 1)
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(P.mat("spring_steel", "#c9ced6", rough=0.25, metal=1.0))
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _hopper(name: str = "you", colours: dict | None = None):
    """You on two springs, facing +x. Returns (root, person, springs); the root sits on the ground."""
    root = P._empty(f"{name}_hop")
    person = build_character(name, colours or COLOURS, (0, 0, 0), hat=False)
    person.root.parent = root
    person.root.location = (0, 0, SPRING_H)
    person.set_yaw(1, -math.pi / 2, turn_frames=0)
    springs = []
    for y in (0.12, -0.12):
        s = _spring(f"{name}_spring{y:+.2f}")
        s.parent = root
        s.location = (0, y, 0)
        springs.append(s)
    for side in ("L", "R"):  # arms out for balance
        person.arms[side].rotation_euler = (0, 0, math.radians(70 if side == "L" else -70))
    return root, person, springs


def _squash(person, springs, frame: int, k: float) -> None:
    """k = 1 at rest, < 1 squashed, > 1 stretched."""
    for s in springs:
        key(s, "scale", frame, (1, 1, k))
    key(person.root, "location", frame, (0, 0, SPRING_H * k))


def _hops(root, person, springs, f0: int, f1: int, xs: list, apex, y: float = 0.0) -> None:
    """Bounce from xs[0] to xs[1] to ... between two frames; `apex` is a height or a list of heights, one per hop."""
    hops = len(xs) - 1
    apexes = apex if isinstance(apex, list) else [apex] * hops
    span = (f1 - f0) / hops
    for h in range(hops):
        fa, fb = f0 + round(span * h), f0 + round(span * (h + 1))
        a = Vector((xs[h], y, ground_z(xs[h])))
        b = Vector((xs[h + 1], y, ground_z(xs[h + 1])))
        squash = max(1, round(span * 0.12))
        key(root, "location", fa, tuple(a))
        _squash(person, springs, fa, 0.45)  # pressed down...
        _squash(person, springs, fa + squash, 1.35)  # ...and off it goes, stretched
        n = 10
        for i in range(1, n + 1):
            t = i / n
            p = a.lerp(b, t)
            p.z += 4 * apexes[h] * t * (1 - t)
            key(root, "location", fa + squash + round((fb - fa - squash) * t), tuple(p))
        _squash(person, springs, fb - squash, 1.0)
    _squash(person, springs, f1, 0.5)


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "park")
    stage = stage if stage in STAGES else "park"
    f0, f1 = ctx.frame_start, ctx.frame_end
    rng = random.Random(SEED)

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    Z._sky(scene)
    Z._town(random.Random(Z.SEED))
    Z._hill()
    Z._house()
    Z._school()
    root, you, springs = _hopper()

    if stage == "boing":  # already bouncing in front of your house, higher each time
        _hops(root, you, springs, f0, f1, [HOME_X, HOME_X + 1, HOME_X + 2, HOME_X + 3], [1.5, 3.0, 4.5])
        z = ground_z(HOME_X)
        _camera(scene, (HOME_X + 5.5, -4.5, z + 0.9), (HOME_X + 1.5, 0, z + 2.0), 24, f0, f1, 0.25)
    elif stage == "higher":  # one bounce higher than your roof
        _hops(root, you, springs, f0, f1, [HOME_X + 3, HOME_X + 30], 16.0)
        _camera(scene, (-5.0, -7.0, 2.0), (1.5, 0, -2.5), 22, f0, f1, follow=root)
    elif stage == "park":  # across the park in giant hops, people looking up
        for i in range(5):
            x = 130 + 18 * i
            p = _hero((x, rng.uniform(-14, 14), 0.18), math.pi / 2, f0)
            p.look_at(f0, (x + 10, 0, 10))
            if i % 2:
                p.raise_arm(at(0.3), at(0.4), "R", hold=40)
        _hops(root, you, springs, f0, f1, [110.0, 145.0, 180.0, 215.0], 10.0)
        _camera(scene, (-4.0, -6.5, 2.0), (1.5, 0, -1.5), 22, f0, f1, follow=root)
    elif stage == "road":  # right over the road and its cars
        cols = ["#d63a2f", "#2f7fd6", "#2ecc71", "#ecf0f1", "#8e44ad", "#f6c21a"]
        for i in range(12):
            lane = 3.0 if i % 2 else -3.0
            c = P.car(f"car{i}", (Z.ROAD_X + lane, -70 + i * 12, 0), math.pi / 2 if lane > 0 else -math.pi / 2,
                      "sedan" if i % 3 else "taxi", cols[i % 6])  # fmt: skip
            P.drive(c, f0, f1, 16)
        _hops(root, you, springs, f0, f1, [Z.ROAD_X - 24, Z.ROAD_X + 24], 14.0)
        _camera(scene, (-4.0, -6.0, 1.0), (2.0, 0, -1.0), 22, f0, f1, follow=root)
    elif stage in ("river", "hook"):  # one huge bounce over the river
        _hops(root, you, springs, f0, f1, [Z.RIVER[0] - 20, Z.RIVER[1] + 20], 30.0)
        if stage == "hook":
            _camera(scene, (-3.5, -4.5, 0.8), (2.0, 0, 0.0), 22, f0, f1, follow=root)
        else:
            _camera(scene, (-5.0, -7.0, 1.5), (3.0, 0, -2.0), 22, f0, f1, follow=root)
    elif stage == "faster":  # faster and faster hops towards the school
        xs = [500.0]
        for step in (26, 22, 18, 15, 12, 10):
            xs.append(xs[-1] + step)
        _hops(root, you, springs, f0, f1, xs, [7, 6, 5, 4, 3.2, 2.5])
        _camera(scene, (2.5, -5.0, 0.8), (0.5, 0, 0.9), 22, f0, f1, follow=root)
    elif stage == "school":  # you land in front of the school
        _hops(root, you, springs, f0, f1, [Z.SCHOOL_X - 70, Z.SCHOOL_X - 40, Z.SCHOOL_X - 22], [8.0, 3.0])
        you.raise_arm(at(0.85), at(0.95), "R", hold=30)
        _camera(scene, (Z.SCHOOL_X - 38, -8.0, 1.5), (Z.SCHOOL_X - 26, 0, 2.2), 26, f0, f1, 0.2)
    elif stage == "friends":  # everyone at school wants a pair
        kid_cols = ["#2f7fd6", "#2ecc71", "#d63a2f", "#8e44ad"]
        for i, c in enumerate(kid_cols):
            r, p, s = _hopper(f"kid{i}", {"body": c, "accent": "#1f2a44", "hair": "#2b1a10"})
            x = Z.SCHOOL_X - 34 + 4 * i
            yk = -4.0 + 2.5 * (i % 2)
            span = (f1 - f0) / 3
            start = f0 + round(span * (i % 3) / 3)
            _hops(r, p, s, start, f1, [x, x + 0.5, x + 1.0], [1.5 + 0.4 * i, 2.0 + 0.3 * i], y=yk)
        _hops(root, you, springs, f0, f1, [Z.SCHOOL_X - 24, Z.SCHOOL_X - 23, Z.SCHOOL_X - 22], [2.5, 3.0], y=2.0)
        _camera(scene, (Z.SCHOOL_X - 37, -8.0, 1.6), (Z.SCHOOL_X - 28, -1.0, 1.8), 24, f0, f1, 0.2)
    else:  # "again": bouncing in front of the school, higher and higher
        _hops(root, you, springs, f0, f1, [Z.SCHOOL_X - 26, Z.SCHOOL_X - 25, Z.SCHOOL_X - 24], [3.0, 6.0])
        _camera(scene, (Z.SCHOOL_X - 31, -5.0, 1.2), (Z.SCHOOL_X - 25, 0, 2.5), 24, f0, f1, 0.25)
