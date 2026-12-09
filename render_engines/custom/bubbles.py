"""'What if your bubbles were GIANT?' (Dec 9, for Dec 10: an everyday toy with a visible physical change; an idea
that has never been on either channel). In the DESERT world (worlds.desert), never used before:
  you blow through a giant bubble wand on the desert road -> a bubble swallows a cactus and lifts it -> another one
  lifts a car off the road -> bubbles drift over the petrol station -> hundreds fill the sky -> you float up inside
  one -> high over the red mesas -> it pops and you drift down... you blow another one... and that's...
params: stage (one of STAGES).
"""

from __future__ import annotations

import math
import random

from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "blow", "cactus", "car", "station", "sky", "you", "mesas", "pop", "again")
WAND = Vector((12.0, -6.0, 0.0))
TINTS = ("#e8f7ff", "#ffe8fb", "#f0ffe8", "#fff6e0")


def _film(k: int):
    """A soap film: clear, with a faint coloured tint (each bubble its own)."""
    return P.clear_glass(f"bub_glass{k}", TINTS[k % len(TINTS)])


def _bubble(name: str, r: float, k: int = 0):
    ob = W.spheres(name, _film(k), [(0, 0, 0, 1, 1, 1)], 3)
    ob.scale = (r, r, r)
    ob.visible_shadow = False
    return ob


def _wand(loc):
    """A giant bubble wand standing in the sand: a ring on a stick (bright plastic)."""
    plastic = P.mat("bub_wand", "#ff3d7f", 0.4)
    stick = W.cones("bub_stick", plastic, [(0, 0, 0, 0.18, 0.18, 4.0)], 12)
    stick.location = tuple(loc)
    torus = W.cones("bub_ringband", plastic, [(0, 0, -0.18, 2.45, 2.45, 0.36), (0, 0, -0.18, 2.05, 2.05, 0.36)], 48)
    hole = W.cones("bub_ringfilm", _film(0), [(0, 0, -0.02, 2.05, 2.05, 0.04)], 48)
    for ob in (torus, hole):
        ob.parent = stick
        ob.location, ob.rotation_euler = (0, 0, 6.2), (math.pi / 2, 0, 0)
    return stick


def _float(ob, path, frames) -> None:
    for f, p in zip(frames, path, strict=True):
        key(ob, "location", f, tuple(p))


def _many(n: int, f0: int, f1: int, centre, spread: float, rmin: float, rmax: float, seed: int = 1) -> None:
    rng = random.Random(seed)
    for i in range(n):
        r = rng.uniform(rmin, rmax)
        b = _bubble(f"bub_many{i}", r, i)
        x, y = centre.x + rng.uniform(-spread, spread), centre.y + rng.uniform(-spread, spread)
        z0 = rng.uniform(1.5, spread * 0.5)
        drift = Vector((rng.uniform(2, 6), rng.uniform(-2, 2), rng.uniform(1, 4)))
        _float(b, [(x, y, z0), Vector((x, y, z0)) + drift], [f0, f1])


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "car")
    stage = stage if stage in STAGES else "car"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.desert(scene)
    station = world["landmark"]

    if stage == "hook":  # a car floating up the road inside a giant bubble, the mesas behind
        car = P.car("bub_car", (40.0, 0.0, 0.0), 0.0, "sedan", "#2e86de")
        b = _bubble("bub_carbubble", 4.2, 1)
        _float(car, [(40, 0, 1.0), (44, 0, 7.0)], [f0, f1])
        _float(b, [(40, 0, 2.6), (44, 0, 8.6)], [f0, f1])
        key(car, "rotation_euler", f0, (0, 0.1, 0))
        key(car, "rotation_euler", f1, (0.15, -0.2, 0.4))
        _many(12, f0, f1, Vector((46, 4, 0)), 14, 0.8, 2.2, seed=2)
        _camera(scene, (22.0, -18.0, 3.0), (42.0, 0.0, 5.5), 24, f0, f1, 0.25)
    elif stage == "blow":  # you blow... and a GIANT bubble starts to grow out of the wand
        _wand(WAND)
        you = _hero((WAND.x - 3.0, WAND.y - 1.0, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        b = _bubble("bub_first", 0.5, 0)
        key(b, "location", f0, (WAND.x, WAND.y, 6.2))
        key(b, "scale", f0, (0.4, 0.4, 0.4))
        key(b, "location", at(0.7), (WAND.x + 4.5, WAND.y, 6.6))
        key(b, "scale", at(0.7), (4.2, 4.0, 4.0))
        key(b, "location", f1, (WAND.x + 6.0, WAND.y, 7.8))
        key(b, "scale", f1, (4.4, 4.4, 4.4))
        _camera(scene, (WAND.x - 9.0, WAND.y - 14.0, 3.5), (WAND.x + 1.5, WAND.y, 4.5), 24, f0, f1, 0.3)
    elif stage == "cactus":  # a bubble swallows a cactus and lifts it out of the sand
        c = Vector((26.0, -14.0, 0.0))
        cac = W.cones(
            "bub_cactus",
            P.mat("w_cactus", "#3f8a4a", 0.8),
            [(0, 0, 0, 0.5, 0.5, 4.5), (0, 0, 4.5, 0.5, 0.0, 0.5), (1.4, 0, 2.0, 0.35, 0.35, 1.6)],
            10,
        )
        arm = P._mesh_object("bub_cactus_arm", [(P.mat("w_cactus", "#3f8a4a"), [((0.8, 0, 2.1), (1.4, 0.6, 0.6))])])
        arm.parent = cac
        b = _bubble("bub_cactusbubble", 3.6, 2)
        _float(cac, [c, c, c + Vector((1, 0, 6))], [f0, at(0.3), f1])
        _float(b, [c + Vector((-6, 0, 3)), c + Vector((0, 0, 2.6)), c + Vector((1, 0, 8.6))], [f0, at(0.3), f1])
        _camera(scene, (c.x - 6.0, c.y - 15.0, 3.0), (c.x, c.y, 4.0), 24, f0, f1, 0.25)
    elif stage == "car":  # another lifts a car off the road
        car = P.car("bub_car", (30.0, 0.0, 0.0), 0.0, "pickup" if "pickup" in P.CAR_KINDS else "sedan", "#e74c3c")
        b = _bubble("bub_carbubble", 4.4, 3)
        _float(car, [(30, 0, 0), (30, 0, 0), (32, 0, 5)], [f0, at(0.25), f1])
        _float(b, [(24, 0, 4), (30, 0, 2.0), (32, 0, 7.0)], [f0, at(0.25), f1])
        _camera(scene, (20.0, -16.0, 2.2), (30.0, 0.0, 3.0), 24, f0, f1, 0.25)
    elif stage == "station":  # bubbles drifting over the petrol station
        _many(26, f0, f1, Vector((station.x, station.y - 4, 0)), 14, 1.0, 3.0, seed=4)
        _camera(scene, (station.x - 14, station.y - 26, 3.0), (station.x, station.y, 5.0), 24, f0, f1, 0.25)
    elif stage == "sky":  # hundreds of bubbles fill the sky over the road
        _many(140, f0, f1, Vector((40, 0, 0)), 40, 0.8, 3.5, seed=5)
        _camera(scene, (0.0, -6.0, 2.0), (40.0, 0.0, 12.0), 22, f0, f1, 0.2)
    elif stage == "you":  # you float up inside one
        you = _hero((0, 0, 0), -math.pi / 2, f0)
        b = _bubble("bub_you", 2.4, 1)
        p0 = Vector((WAND.x + 4, WAND.y, 0))
        _float(you.root, [p0, p0 + Vector((1, 0, 6))], [f0, f1])
        _float(b, [p0 + Vector((0, 0, 1.6)), p0 + Vector((1, 0, 7.6))], [f0, f1])
        you.raise_arm(at(0.2), at(0.35), "L", hold=40)
        you.raise_arm(at(0.2), at(0.35), "R", hold=40)
        _camera(scene, (p0.x - 6.0, p0.y - 11.0, 2.5), (p0.x, p0.y, 3.5), 24, f0, f1, 0.3)
    elif stage == "mesas":  # high over the red mesas
        you = _hero((0, 0, 0), -math.pi / 2, f0)
        b = _bubble("bub_you", 2.4, 1)
        p0 = Vector((60.0, 60.0, 45.0))
        _float(you.root, [p0 - Vector((0, 0, 1.6)), p0 + Vector((8, 4, -0.6))], [f0, f1])
        _float(b, [p0, p0 + Vector((8, 4, 1))], [f0, f1])
        _camera(scene, (p0.x - 6.0, p0.y - 13.0, p0.z + 3.0), (p0.x + 2.0, p0.y + 4.0, p0.z - 4.0), 20, f0, f1, 0.2)
    elif stage == "pop":  # it pops... and you drift down onto the sand
        you = _hero((0, 0, 0), -math.pi / 2, f0)
        p0 = Vector((WAND.x + 6, WAND.y + 2, 0))
        b = _bubble("bub_you", 2.4, 1)
        _float(b, [p0 + Vector((0, 0, 5.6)), p0 + Vector((0, 0, 5.2))], [f0, at(0.25)])
        key(b, "scale", at(0.25), (2.4, 2.4, 2.4))
        key(b, "scale", at(0.27), (3.0, 3.0, 3.0))
        key(b, "scale", at(0.28), (0.0, 0.0, 0.0))
        rng = random.Random(7)
        drop = P.mat("bub_glass_drop", "#e8f7ff", 0.05)
        for i in range(24):  # the spray of a popped bubble
            d = W.spheres(f"bub_drop{i}", drop, [(0, 0, 0, 0.12, 0.12, 0.12)], 1)
            v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 1))).normalized() * 3.5
            key(d, "location", at(0.27), tuple(p0 + Vector((0, 0, 5.4))))
            key(d, "location", at(0.4), tuple(p0 + Vector((0, 0, 5.4)) + v))
            key(d, "scale", at(0.26), (0, 0, 0))
            key(d, "scale", at(0.27), (1, 1, 1))
            key(d, "scale", at(0.4), (0, 0, 0))
        _float(you.root, [p0 + Vector((0, 0, 4.0)), p0 + Vector((0, 0, 4.0)), p0], [f0, at(0.27), at(0.7)])
        you.raise_arm(f0, at(0.1), "L", hold=60)
        _camera(scene, (p0.x - 7.0, p0.y - 12.0, 3.0), (p0.x, p0.y, 3.2), 24, f0, f1, 0.25)
    else:  # "again": you blow another one...
        _wand(WAND)
        you = _hero((WAND.x - 3.0, WAND.y - 1.0, 0.0), -math.pi / 2, f0)
        you.raise_arm(at(0.2), at(0.3), "R", hold=60)
        b = _bubble("bub_next", 0.5, 2)
        key(b, "location", at(0.3), (WAND.x, WAND.y, 6.2))
        key(b, "scale", at(0.3), (0.2, 0.2, 0.2))
        key(b, "location", f1, (WAND.x + 3.0, WAND.y, 6.4))
        key(b, "scale", f1, (2.8, 2.6, 2.6))
        _camera(scene, (WAND.x - 5.0, WAND.y - 14.0, 4.0), (WAND.x + 1.0, WAND.y, 5.0), 24, f0, f1, 0.25)
