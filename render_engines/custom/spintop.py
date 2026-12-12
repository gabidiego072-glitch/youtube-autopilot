"""'What if your spinning top was GIANT?' (Dec 12, for Dec 13: a toy everybody knows with a big visible change; an
idea that has never been on either channel). In the FAIR world (worlds.fair):
  you pull the string and your top starts to spin -> it starts to GROW -> it is bigger than you -> it races
  along the stalls and the prizes fly -> it spins next to the carousel -> it shoots under the roller coaster ->
  it is almost as tall as the Ferris wheel -> it slows down and starts to wobble -> it falls over with a huge
  thud -> ...so you wind the string again.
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

STAGES = ("hook", "spin", "bigger", "stalls", "carousel", "coaster", "wheel", "wobble", "fall", "again")
SPOT = Vector((4.0, -2.0, 0.0))  # the open square in front of the Ferris wheel
BANDS = ("#e63946", "#ffb703", "#219ebc", "#8ac926", "#ff70a6", "#9b5de5")


def _linear(ob) -> None:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def _top(name: str, h: float, seed: int = 0):
    """A wooden spinning top `h` tall: a pointed tip, a wide painted body with big coloured spots round its rim (so
    you can see it spin) and a stem on top. Returns (root, spinner): the root's origin is the tip on the ground
    (tilt it to wobble), the spinner turns about its own axis."""
    r = 0.45 * h
    root = P._empty(f"{name}_root", (0, 0, 0))
    spin = P._empty(f"{name}_spin", (0, 0, 0))
    spin.parent = root
    wood = P.mat("st_wood", "#e9c08a", 0.45)
    parts = [
        W.cones(f"{name}_tip", P.mat("st_tip", "#3a3a3a", 0.4, metal=0.5), [(0, 0, 0, 0.0, 0.08 * r, 0.06 * h)], 12),
        W.cones(f"{name}_low", wood, [(0, 0, 0.06 * h, 0.08 * r, r, 0.38 * h)], 32),
        W.cones(f"{name}_band", P.mat("st_red", "#d62828", 0.35), [(0, 0, 0.44 * h, r, r, 0.1 * h)], 32),
        W.cones(f"{name}_up", wood, [(0, 0, 0.54 * h, r, 0.28 * r, 0.22 * h)], 32),
        W.cones(f"{name}_stem", P.mat("st_stem", "#8b5a2b", 0.5), [(0, 0, 0.76 * h, 0.1 * r, 0.1 * r, 0.24 * h)], 12),
    ]
    rng = random.Random(seed)
    for k, c in enumerate(BANDS):
        dots = []
        for j in range(2):
            a = (k + j * len(BANDS)) / (2 * len(BANDS)) * 2 * math.pi + rng.uniform(-0.05, 0.05)
            rr = 0.72 * r
            dots.append((rr * math.cos(a), rr * math.sin(a), 0.6 * h, 0.13 * r, 0.13 * r, 0.05 * h))
        parts.append(W.spheres(f"{name}_dot{k}", P.mat(f"st_dot{k}", c, 0.4, emit=0.4), dots, 1))
    for ob in parts:
        ob.parent = spin
    return root, spin


def _spin(spin, f_a: int, f_b: int, turns: float, start: float = 0.0) -> None:
    key(spin, "rotation_euler", f_a, (0, 0, start))
    key(spin, "rotation_euler", f_b, (0, 0, start + turns * 2 * math.pi))
    _linear(spin)


def _wobble(root, f_a: int, f_b: int, tilt0: float, tilt1: float, laps: float, steps: int = 24) -> None:
    """Precession: the top leans by a tilt (radians, growing from tilt0 to tilt1) that circles round as it spins."""
    for j in range(steps + 1):
        u = j / steps
        t = tilt0 + (tilt1 - tilt0) * u
        a = laps * 2 * math.pi * u
        key(root, "rotation_euler", int(f_a + (f_b - f_a) * u), (t * math.cos(a), t * math.sin(a), 0))


def _size(ob, frames) -> None:
    for f, s in frames:
        key(ob, "scale", f, (s, s, s))


def _prizes(centre, f_hit: int, span: int, n: int = 14, seed: int = 4) -> None:
    """Prize balls and teddy-coloured blobs knocked off the stall counters, flying up and away."""
    rng = random.Random(seed)
    for i in range(n):
        c = BANDS[i % len(BANDS)]
        ob = W.spheres(f"st_prize{i}", P.mat(f"st_dot{i % len(BANDS)}", c), [(0, 0, 0, 0.35, 0.35, 0.35)], 2)
        x = centre.x + rng.uniform(-4, 4)
        t = f_hit + rng.randrange(max(1, span // 3))
        key(ob, "location", f_hit - 1, (x, centre.y, 1.4))
        key(ob, "location", t, (x, centre.y, 1.4))
        top = (x + rng.uniform(-3, 3), centre.y - rng.uniform(3, 8), rng.uniform(4, 8))
        key(ob, "location", t + span // 2, top)
        key(ob, "location", t + span, (top[0] + rng.uniform(-2, 2), top[1] - 3, 0.35))


def _string(hand, f0: int, f1: int) -> None:
    """The pull string flying off as you yank it."""
    pts = [(hand[0] - 0.3 * k, hand[1], hand[2] - 0.05 * k * k) for k in range(6)]
    s = P.rope("st_string", pts, 0.02, P.mat("st_string", "#f4f1ea", 0.8))
    key(s, "location", f0, (0, 0, 0))
    key(s, "location", f1, (-0.8, 0, -0.3))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "wheel")
    stage = stage if stage in STAGES else "wheel"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.fair(scene)
    hub = world["landmark"]

    if stage == "hook":  # a top taller than the stalls, whirling in front of the Ferris wheel
        root, spin = _top("st_hook", 16.0, 1)
        root.location = (4.0, 20.0, 0.0)
        _spin(spin, f0, f1, 9)
        _wobble(root, f0, f1, 0.06, 0.1, 0.8)
        you = _hero((10.5, -1.0, 0.0), 0.0, f0)
        you.raise_arm(f0, at(0.15), "R", hold=50)
        you.look_at(at(0.2), (4.0, 20.0, 9.0))
        _camera(scene, (13.0, -8.5, 1.6), (6.0, 18.0, 8.5), 18, f0, f1, 0.25)
    elif stage == "spin":  # you pull the string... and suddenly it starts to GROW
        you = _hero((SPOT.x - 2.2, SPOT.y, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        _string((SPOT.x - 1.4, SPOT.y, 1.1), f0, at(0.25))
        root, spin = _top("st_small", 0.5, 2)
        root.location = (SPOT.x + 0.4, SPOT.y, 0.0)
        _spin(spin, f0, f1, 14)
        _size(root, ((f0, 1.0), (at(0.25), 1.0), (f1, 4.0)))
        you.look_at(at(0.3), (SPOT.x + 0.4, SPOT.y, 0.6))
        _camera(scene, (SPOT.x - 1.4, SPOT.y - 6.5, 1.8), (SPOT.x - 0.6, SPOT.y, 1.0), 24, f0, f1, 0.3)
    elif stage == "bigger":  # it is bigger than you
        you = _hero((SPOT.x - 3.6, SPOT.y, 0.0), -math.pi / 2, f0)
        key(you.root, "location", at(0.4), (SPOT.x - 3.6, SPOT.y, 0.0))
        key(you.root, "location", f1, (SPOT.x - 5.2, SPOT.y - 0.5, 0.0))
        you.look_at(at(0.4), (SPOT.x + 1.2, SPOT.y, 3.0))
        root, spin = _top("st_mid", 4.0, 3)
        root.location = (SPOT.x + 1.2, SPOT.y, 0.0)
        _spin(spin, f0, f1, 8)
        _size(root, ((f0, 0.5), (f1, 1.0)))
        _camera(scene, (SPOT.x - 3.0, SPOT.y - 10.0, 1.9), (SPOT.x - 1.0, SPOT.y, 2.4), 24, f0, f1, 0.25)
    elif stage == "stalls":  # it races along the stalls and the prizes fly
        y = world["stalls_y"] + 6.0
        root, spin = _top("st_race", 6.0, 4)
        key(root, "location", f0, (30.0, y, 0.0))
        key(root, "location", f1, (-16.0, y, 0.0))
        _linear(root)
        _spin(spin, f0, f1, 10)
        _prizes(Vector((8.0, world["stalls_y"] + 1.6, 0.0)), at(0.45), max(12, (f1 - f0) // 2))
        _prizes(Vector((-4.0, world["stalls_y"] + 1.6, 0.0)), at(0.7), max(12, (f1 - f0) // 2), 10, 5)
        _camera(scene, (-6.0, y + 16.0, 2.2), (6.0, y - 2.0, 2.8), 22, f0, f1, 0.25)
    elif stage == "carousel":  # it spins right next to the carousel, faster than the carousel
        cx, cy = world["carousel"].x, world["carousel"].y
        root, spin = _top("st_car", 9.0, 5)
        root.location = (cx + 14.0, cy - 2.0, 0.0)
        _spin(spin, f0, f1, 9)
        _wobble(root, f0, f1, 0.04, 0.06, 0.6)
        _camera(scene, (cx + 12.0, cy - 20.0, 2.2), (cx + 9.0, cy, 4.5), 18, f0, f1, 0.25)
    elif stage == "coaster":  # it shoots right under the roller coaster
        co = world["coaster"]
        root, spin = _top("st_coaster", 8.0, 10)
        key(root, "location", f0, (co.x - 26.0, co.y - 16.0, 0.0))
        key(root, "location", f1, (co.x + 2.0, co.y - 4.0, 0.0))
        _linear(root)
        _spin(spin, f0, f1, 9)
        _wobble(root, f0, f1, 0.05, 0.05, 0.8)
        _camera(scene, (co.x - 20.0, co.y - 34.0, 1.8), (co.x - 6.0, co.y - 6.0, 5.0), 22, f0, f1, 0.25)
    elif stage == "wheel":  # it is as tall as the Ferris wheel
        root, spin = _top("st_wheel", 36.0, 6)
        root.location = (hub.x + 24.0, hub.y - 4.0, 0.0)
        _spin(spin, f0, f1, 5)
        _size(root, ((f0, 0.75), (f1, 1.0)))
        you = _hero((hub.x + 7.0, -2.0, 0.0), 0.0, f0)
        you.look_at(at(0.3), (hub.x + 24.0, hub.y - 4.0, 20.0))
        _camera(scene, (hub.x + 4.0, -8.5, 2.0), (hub.x + 14.0, hub.y, 15.0), 16, f0, f1, 0.25)
    elif stage == "wobble":  # it slows down and starts to wobble
        root, spin = _top("st_wob", 14.0, 7)
        root.location = (SPOT.x, SPOT.y + 14.0, 0.0)
        _spin(spin, f0, f1, 2.5)
        _wobble(root, f0, f1, 0.08, 0.32, 1.6)
        you = _hero((SPOT.x + 5.0, SPOT.y, 0.0), 0.3, f0)
        you.look_at(at(0.3), (SPOT.x, SPOT.y + 14.0, 7.0))
        _camera(scene, (SPOT.x + 9.0, SPOT.y - 6.5, 1.8), (SPOT.x + 2.0, SPOT.y + 12.0, 6.0), 18, f0, f1, 0.25)
    elif stage == "fall":  # it falls over with a huge thud and rolls round on its side
        root, spin = _top("st_fall", 14.0, 8)
        root.location = (SPOT.x, SPOT.y + 14.0, 0.0)
        _spin(spin, f0, at(0.5), 0.8)
        for f, t, a in ((f0, 0.35, 0.0), (at(0.35), 1.15, 0.6), (at(0.45), 1.2, 0.7), (f1, 1.2, 1.4)):
            key(root, "rotation_euler", f, (t * math.cos(a), t * math.sin(a), 0))
        dust = W.spheres(
            "st_puff_dust",
            P.mat("st_puff_dust", "#e8dcc4", 1.0, emit=0.3),
            [
                (SPOT.x + dx, SPOT.y + 14.0 + dy, 0.6, 1.6, 1.6, 1.0)
                for dx, dy in ((-4, 2), (3, 4), (0, -3), (6, 0), (-6, -1))
            ],
            1,
        )
        _size(dust, ((at(0.33), 0.01), (at(0.4), 1.0), (f1, 1.6)))
        _camera(scene, (SPOT.x + 10.0, SPOT.y - 6.5, 2.0), (SPOT.x, SPOT.y + 12.0, 4.0), 18, f0, f1, 0.3)
    else:  # "again": ...so you wind the string round a new little top
        you = _hero((SPOT.x - 2.2, SPOT.y, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        root, spin = _top("st_new", 0.5, 9)
        key(root, "location", f0, (SPOT.x - 1.4, SPOT.y, 1.1))
        key(root, "location", f1, (SPOT.x - 1.4, SPOT.y, 1.3))
        _spin(spin, f0, f1, 1.5)
        big, _s = _top("st_lying", 14.0, 8)
        big.location = (SPOT.x + 2.0, SPOT.y + 24.0, 0.0)
        big.rotation_euler = (1.2, 0.0, 0.0)
        you.look_at(at(0.3), (SPOT.x - 1.4, SPOT.y, 1.1))
        _camera(scene, (SPOT.x - 2.0, SPOT.y - 7.0, 1.9), (SPOT.x - 0.8, SPOT.y + 6.0, 1.4), 24, f0, f1, 0.25)
