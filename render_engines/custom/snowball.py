"""'What if your snowball never stopped ROLLING?' (Dec 11, for Dec 12: a snow day everybody knows with a big visible
change; an idea that has never been on either channel). In the SNOW world (worlds.snow):
  you push a little snowball -> it starts to GROW -> it is bigger than you -> it swallows the snowman -> pine trees
  get stuck in it -> it is bigger than the cabins -> it slides across the frozen lake -> from above it is as big as a
  hill -> it stops and you climb to the top -> ...and you start a new one.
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

STAGES = ("hook", "push", "bigger", "snowman", "pines", "cabin", "lake", "valley", "top", "again")


def _ball(name: str, seed: int = 0):
    """A lumpy snowball of radius 1 with its origin in the middle (scale it to make it bigger)."""
    rng = random.Random(seed)
    lumps = [(0, 0, 0, 1, 1, 1)]
    for _ in range(9):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        d = d.normalized() * 0.86 if d.length > 1e-3 else Vector((0, 0, 0.86))
        r = rng.uniform(0.18, 0.28)
        lumps.append((d.x, d.y, d.z, r, r, r))
    return W.spheres(name, P.mat("sb_snow_puffball", "#f7fbff", 0.7, emit=1.0), lumps, 3)


def _roll(ob, path, radii, f_a: int, f_b: int, steps: int = 14, ease: bool = False) -> None:
    """Roll the ball along the line path[0] -> path[1] while its radius goes from radii[0] to radii[1]: it sits on
    the snow, grows, and turns by the distance it has covered over its (growing) radius."""
    a, b = Vector(path[0]), Vector(path[1])
    d = b - a
    axis = Vector((-d.y, d.x, 0)).normalized() if d.length else Vector((0, 1, 0))
    turn, last = 0.0, 0.0
    for j in range(steps + 1):
        u = j / steps
        e = 1 - (1 - u) ** 2 if ease else u
        r = radii[0] + (radii[1] - radii[0]) * u
        turn += d.length * (e - last) / max(r, 0.05)
        last = e
        p = a + d * e
        f = int(f_a + (f_b - f_a) * u)
        key(ob, "location", f, (p.x, p.y, r * 0.95))
        key(ob, "scale", f, (r, r, r))
        key(ob, "rotation_euler", f, tuple(axis * turn))


def _stuck_pines(ball, n: int = 7, seed: int = 3) -> None:
    """Pine trees stuck in the snowball, sticking out of it (parented: they roll with it)."""
    rng = random.Random(seed)
    green, trunk = P.mat("sb_pine", "#1f5a3a", 0.8), P.mat("bark_sb", "#6b4a2b", 0.9)
    for i in range(n):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 0.6))).normalized()
        tree = W.cones(f"sb_tree{i}", green, [(0, 0, 0.2, 0.12, 0.0, 0.3), (0, 0, 0.1, 0.16, 0.0, 0.24)], 8)
        W.cones(f"sb_trunk{i}", trunk, [(0, 0, 0, 0.025, 0.025, 0.16)], 6).parent = tree
        tree.parent = ball
        tree.location = d * 0.92
        tree.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()


def _snowman(frame: int) -> None:
    """Swap the world's snowman for one whose origin is at its feet, and squash it flat when the ball hits it."""
    old = bpy.data.objects.get("w_snowman")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    man = W.spheres(
        "sb_snowman",
        P.mat("w_snowball", "#fbfdff", 0.9),
        [(0, 0, 1.2, 1.2, 1.2, 1.2), (0, 0, 3.0, 0.85, 0.85, 0.85), (0, 0, 4.3, 0.6, 0.6, 0.6)],
    )
    nose = W.cones("sb_nose", P.mat("sb_carrot", "#ff7a1a", 0.6), [(0, 0, 0, 0.12, 0.0, 0.6)], 8)
    nose.parent = man
    nose.location, nose.rotation_euler = (0, -0.55, 4.3), (math.pi / 2, 0, 0)
    man.location = (20.0, -8.0, 0.0)
    key(man, "scale", frame - 2, (1, 1, 1))
    key(man, "scale", frame + 2, (1.6, 1.6, 0.02))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "cabin")
    stage = stage if stage in STAGES else "cabin"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.snow(scene)
    lake = world["landmark"]

    if stage == "hook":  # a snowball as big as a house rolling down the path between the cabins, at you
        b = _ball("sb_giant", 1)
        _stuck_pines(b, 9, 11)
        _roll(b, ((30.0, 0.0), (0.0, 0.0)), (7.0, 8.0), f0, f1)
        you = _hero((-16.0, -2.5, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.15), "R", hold=50)
        _camera(scene, (-20.0, -8.0, 1.8), (4.0, 0.0, 6.5), 20, f0, f1, 0.25)
    elif stage == "push":  # you push it... and suddenly it starts to GROW
        b = _ball("sb_small", 2)
        _roll(b, ((0.0, 0.0), (6.0, 0.0)), (0.35, 1.1), f0, f1)
        you = _hero((-1.0, -0.3, 0.0), -math.pi / 2, f0)
        key(you.root, "location", f1, (4.0, -0.3, 0.0))
        you.raise_arm(f0, at(0.1), "R", hold=60)
        you.raise_arm(f0, at(0.1), "L", hold=60)
        _camera(scene, (1.0, -7.0, 1.8), (3.0, 0.0, 0.9), 24, f0, f1, 0.3)
    elif stage == "bigger":  # it is bigger than you
        b = _ball("sb_mid", 3)
        _roll(b, ((2.0, 0.0), (9.0, 0.0)), (1.4, 2.6), f0, f1)
        you = _hero((-1.2, -1.2, 0.0), -math.pi / 2, f0)
        key(you.root, "location", f1, (4.5, -1.4, 0.0))
        you.raise_arm(f0, at(0.1), "R", hold=60)
        _camera(scene, (0.0, -11.0, 1.6), (4.0, 0.0, 2.2), 24, f0, f1, 0.25)
    elif stage == "snowman":  # it swallows the snowman
        b = _ball("sb_man", 4)
        _roll(b, ((6.0, -6.0), (34.0, -10.0)), (3.0, 3.6), f0, f1)
        _snowman(at(0.42))
        _camera(scene, (22.0, -24.0, 2.0), (19.0, -8.0, 3.0), 24, f0, f1, 0.25)
    elif stage == "pines":  # pine trees get stuck in it
        b = _ball("sb_pines", 5)
        _stuck_pines(b, 8, 21)
        _roll(b, ((-30.0, 0.0), (2.0, 0.0)), (4.0, 4.8), f0, f1)
        _camera(scene, (4.0, -10.0, 2.0), (-10.0, 0.0, 4.0), 22, f0, f1, 0.25)
    elif stage == "cabin":  # bigger than the cabins
        b = _ball("sb_cabin", 6)
        _stuck_pines(b, 9, 31)
        _roll(b, ((52.0, 0.0), (6.0, 0.0)), (6.5, 7.5), f0, f1)
        _camera(scene, (-8.0, -20.0, 2.0), (20.0, 0.0, 6.0), 22, f0, f1, 0.25)
    elif stage == "lake":  # it slides across the frozen lake
        b = _ball("sb_lake", 7)
        _stuck_pines(b, 9, 41)
        a = Vector((lake.x - 30.0, lake.y - 18.0, 0))
        _roll(b, ((a.x, a.y), (lake.x + 18.0, lake.y + 6.0)), (8.0, 8.4), f0, f1, ease=True)
        _camera(scene, (lake.x - 26.0, lake.y - 40.0, 3.0), (lake.x - 4.0, lake.y - 6.0, 6.0), 22, f0, f1, 0.25)
    elif stage == "valley":  # from above it is as big as a hill
        b = _ball("sb_hill", 8)
        _stuck_pines(b, 12, 51)
        _roll(b, ((30.0, 0.0), (-10.0, 0.0)), (14.0, 15.0), f0, f1)
        _camera(scene, (-30.0, -70.0, 46.0), (8.0, 4.0, 6.0), 24, f0, f1, 0.2)
    elif stage == "top":  # it stops... and you climb to the top
        b = _ball("sb_stop", 9)
        r = 7.0
        b.location, b.scale = (0.0, 6.0, r * 0.95), (r, r, r)
        b.rotation_euler = (0.4, 0.2, 0.0)
        you = _hero((0.0, 6.0, r * 0.95 + r * 1.06), math.pi, f0)
        key(you.root, "location", f0, (0.0, 6.0, r * 0.95 + r * 1.06))
        you.raise_arm(f0, at(0.15), "R", hold=50)
        you.raise_arm(at(0.1), at(0.25), "L", hold=40)
        _camera(scene, (6.0, -17.0, 5.0), (0.3, 6.0, 11.5), 24, f0, f1, 0.25)
    else:  # "again": ...and you start a new one
        b = _ball("sb_new", 10)
        _roll(b, ((0.0, 0.0), (3.0, 0.0)), (0.2, 0.55), f0, f1)
        you = _hero((-1.0, -0.3, 0.0), -math.pi / 2, f0)
        key(you.root, "location", f1, (2.0, -0.3, 0.0))
        you.raise_arm(f0, at(0.1), "R", hold=60)
        big = _ball("sb_behind", 9)
        _stuck_pines(big, 10, 61)
        big.location, big.scale = (14.0, 18.0, 6.6), (7.0, 7.0, 7.0)
        _camera(scene, (-1.0, -7.0, 1.8), (2.5, 4.0, 1.6), 24, f0, f1, 0.25)
