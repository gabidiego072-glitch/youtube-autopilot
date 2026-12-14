"""'What if your SANDCASTLE never stopped GROWING?' (Dec 14, for Dec 15: an everyday beach toy with a big visible
change, a huge shot in the middle and a twist; an idea never used on either channel). On the BEACH (worlds.beach):
  you pat the last tower and it starts to GROW -> it is bigger than you -> its towers rise above the palm trees -> it
  is taller than the lighthouse -> but then... the tide comes in -> the waves crash into the walls -> the whole castle
  melts into the sea -> ...so you grab your bucket.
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

STAGES = ("hook", "pat", "grow", "towers", "giant", "tide", "waves", "melt", "again")
C = Vector((26.0, -30.0, 0.0))  # where the castle stands, on the sand near the water (the sea starts at x = 40)
B = Vector((0.0, -40.0, 0.0))  # where the GIANT castle stands: its walls reach x = 35, just short of the sea
BIG = 60.0


def _castle(name: str, s: float):
    """A sandcastle `s` wide: a keep, four round towers with cone roofs, battlements, a gate, little windows and a red
    flag. The origin is under its middle on the sand, so scaling it makes it grow from the ground."""
    sand, wet = P.mat("sc_sand", "#fbe3ae", 0.95, emit=0.8), P.mat("sc_sand_dark", "#e8bd77", 0.95, emit=0.6)
    h = 0.45 * s
    body = P._mesh_object(
        name,
        [
            (wet, [((0, 0, 0), (1.15 * s, 1.15 * s, 0.08 * s))]),
            (sand, [((0, 0, 0.08 * s), (0.7 * s, 0.7 * s, h))]),
            (
                P.mat("sc_door", "#5a3d22", 0.9),
                [((0, -0.351 * s, 0.08 * s), (0.16 * s, 0.02 * s, 0.2 * s))]
                + [((dx * s, -0.351 * s, 0.34 * s), (0.06 * s, 0.02 * s, 0.08 * s)) for dx in (-0.18, 0.18)],
            ),
            (
                sand,
                [
                    ((dx * s, dy * s, 0.08 * s + h), (0.08 * s, 0.08 * s, 0.07 * s))
                    for dx, dy in [(x / 10, y) for x in range(-3, 4, 2) for y in (-0.31, 0.31)]
                    + [(x, y / 10) for x in (-0.31, 0.31) for y in range(-3, 4, 2)]
                ],
            ),
        ],
    )
    towers = [(dx * s, dy * s, 0.08 * s, 0.17 * s, 0.15 * s, 0.62 * s) for dx in (-0.36, 0.36) for dy in (-0.36, 0.36)]
    towers.append((0, 0, 0.08 * s + h, 0.18 * s, 0.16 * s, 0.38 * s))
    tw = W.cones(f"{name}_towers", sand, towers, 20)
    roofs = [(x, y, z + hh, r2 * 1.25, 0.0, 0.22 * s) for x, y, z, _r1, r2, hh in towers]
    rf = W.cones(f"{name}_roofs", wet, roofs, 20)
    top = towers[-1][2] + towers[-1][5] + 0.22 * s
    pole = W.cones(
        f"{name}_pole", P.mat("sc_stick", "#8a6b3d", 0.8), [(0, 0, top - 0.02 * s, 0.01 * s, 0.01 * s, 0.25 * s)], 6
    )
    flag = P._mesh_object(
        f"{name}_flag",
        [
            (
                P.mat("sc_flag", "#e63946", 0.6, emit=0.4),
                [((0.07 * s, 0, top + 0.15 * s), (0.14 * s, 0.01 * s, 0.09 * s))],
            )
        ],
    )
    shells = [(dx * s, -0.42 * s, 0.1 * s, 0.03 * s, 0.03 * s, 0.015 * s) for dx in (-0.25, -0.1, 0.05, 0.2)]
    sh = W.spheres(f"{name}_shells", P.mat("sc_shell", "#f7d6e0", 0.5, emit=0.3), shells, 1)
    for ob in (tw, rf, pole, flag, sh):
        ob.parent = body
    return body


def _grow(ob, frames) -> None:
    for f, k in frames:
        key(ob, "scale", f, (k, k, k))


def _tide(name: str, frames, y: float, width: float):
    """The sea rushing up the beach: a blue sheet keyed as (frame, x_front) from the water's edge (x = 40)."""
    ob = P._mesh_object(name, [(P.mat("lake_tide", "#2288bd", 0.05, emit=0.12), [((0, 0, 0), (1.0, 1.0, 0.25))])])
    for f, x in frames:
        key(ob, "location", f, ((x + 42.0) / 2, y, 0.0))
        key(ob, "scale", f, (max(0.01, 42.0 - x), width, 1.0))
    return ob


def _foam(name: str, frames, y: float, width: float, r: float = 1.2):
    """A white line of foam at the wave's front, keyed as (frame, x)."""
    items = [
        (0, yy, 0.4, r, r * 1.1, r * 0.7)
        for yy in [y - width / 2 + k * r * 1.6 for k in range(int(width / (r * 1.6)) + 1)]
    ]
    ob = W.spheres(name, P.mat("cloud_tidefoam", "#f4fbff", 1.0, emit=0.7), items, 2)
    for f, x in frames:
        key(ob, "location", f, (x, 0.0, 0.0))
    return ob


def _spray(c, top: float, f0: int, f1: int, n: int = 60, seed: int = 3, reach: float = 14.0) -> None:
    """Water exploding upward where a wave hits the walls."""
    rng = random.Random(seed)
    mat = P.mat("cloud_spray", "#e9f7ff", 0.3, emit=0.6)
    span = max(6, (f1 - f0) // 2)
    for i in range(n):
        ob = W.spheres(f"sc_spray{seed}_{i}", mat, [(0, 0, 0, 0.9, 0.9, 0.9)], 1)
        t = f0 + rng.randrange(max(1, f1 - f0 - span))
        a = rng.uniform(-1.2, 1.2)
        key(ob, "location", t, (c.x + 4.0, c.y + rng.uniform(-8, 8), 1.0))
        key(
            ob,
            "location",
            t + span // 2,
            (c.x + reach * math.cos(a) * 0.3, c.y + reach * math.sin(a), top * rng.uniform(0.6, 1.1)),
        )
        key(ob, "location", t + span, (c.x - reach * 0.4, c.y + reach * math.sin(a) * 1.4, 0.0))
        key(ob, "scale", t + span, (0.2, 0.2, 0.2))


def _bucket(name: str, loc, s: float = 1.0):
    b = W.cones(name, P.mat("sc_bucket", "#ff7f11", 0.5, emit=0.3), [(0, 0, 0, 0.18 * s, 0.24 * s, 0.32 * s)], 16)
    b.location = loc
    return b


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "giant")
    stage = stage if stage in STAGES else "giant"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    pts = W.beach(scene)
    light = pts["landmark"]

    if stage == "hook":  # a castle taller than the lighthouse, a wave smashing into its walls
        cs = _castle("sc_hook", BIG)
        cs.location = tuple(B)
        _tide("sc_hook_tide", ((f0, 60.0), (f1, 36.0)), B.y, 1200.0)
        _foam("sc_hook_foam", ((f0, 60.0), (f1, 36.0)), B.y, 1200.0, 1.8)
        _spray(B + Vector((32.0, 0, 0)), 34.0, f0, f1, 100, 1, 34.0)
        _camera(scene, (66.0, -126.0, 3.0), (26.0, -40.0, 20.0), 18, f0, f1, 0.3)
    elif stage == "pat":  # you pat the last tower... and it starts to GROW
        cs = _castle("sc_small", 0.8)
        cs.location = (C.x, C.y, 0.0)
        _grow(cs, ((f0, 1.0), (at(0.35), 1.0), (f1, 2.6)))
        you = _hero((C.x - 1.4, C.y - 0.9, 0.0), -1.1, f0)
        you.raise_arm(f0, at(0.12), "R", hold=12)
        you.look_at(at(0.1), (C.x, C.y, 0.4))
        _bucket("sc_pail", (C.x + 1.1, C.y - 0.9, 0.0))
        _camera(scene, (C.x - 1.0, C.y - 5.2, 1.3), (C.x, C.y, 0.8), 24, f0, f1, 0.35)
    elif stage == "grow":  # it is already bigger than you
        cs = _castle("sc_mid", 6.0)
        cs.location = tuple(C)
        _grow(cs, ((f0, 0.55), (f1, 1.0)))
        you = _hero((C.x - 4.5, C.y - 4.0, 0.0), -1.6, f0)
        key(you.root, "location", f1, (C.x - 6.0, C.y - 5.0, 0.0))
        you.look_at(at(0.3), (C.x, C.y, 3.5))
        _camera(scene, (C.x - 6.0, C.y - 12.0, 1.4), (C.x - 1.0, C.y, 2.6), 22, f0, f1, 0.3)
    elif stage == "towers":  # its towers rise above the palm trees
        cs = _castle("sc_tall", 20.0)
        cs.location = tuple(C)
        _grow(cs, ((f0, 0.6), (f1, 1.0)))
        _camera(scene, (C.x - 40.0, C.y - 26.0, 2.0), (C.x, C.y, 9.0), 20, f0, f1, 0.3)
    elif stage == "giant":  # now it is taller than the lighthouse
        cs = _castle("sc_giant", BIG)
        cs.location = tuple(B)
        _grow(cs, ((f0, 0.7), (f1, 1.0)))
        you = _hero((-8.0, -104.0, 0.0), -0.2, f0)
        you.look_at(at(0.2), tuple(B + Vector((0, 0, 40))))
        _camera(scene, (-2.0, -176.0, 1.8), (60.0, -20.0, 28.0), 18, f0, f1, 0.3)
    elif stage == "tide":  # but then... the tide comes in
        cs = _castle("sc_tide", BIG)
        cs.location = tuple(B)
        _tide("sc_tide_sheet", ((f0, 90.0), (at(0.6), 50.0), (f1, 37.0)), B.y, 1200.0)
        _foam("sc_tide_foam", ((f0, 90.0), (at(0.6), 50.0), (f1, 37.0)), B.y, 1200.0, 2.0)
        _camera(scene, (90.0, -150.0, 14.0), (30.0, -40.0, 10.0), 20, f0, f1, 0.3)
    elif stage == "waves":  # the waves crash into the walls
        cs = _castle("sc_waves", BIG)
        cs.location = tuple(B)
        _tide("sc_waves_sheet", ((f0, 36.0), (f1, 30.0)), B.y, 1200.0)
        _foam("sc_waves_foam", ((f0, 40.0), (f1, 36.0)), B.y, 300.0, 2.4)
        _spray(B + Vector((32.0, 0, 0)), 40.0, f0, f1, 110, 2, 40.0)
        _camera(scene, (70.0, -130.0, 4.0), (30.0, -40.0, 18.0), 18, f0, f1, 0.3)
    elif stage == "melt":  # the whole castle melts into the sea
        cs = _castle("sc_melt", BIG)
        cs.location = tuple(B)
        for f, k in ((f0, 1.0), (at(0.5), 0.55), (f1, 0.12)):
            key(cs, "scale", f, (1.0 + (1.0 - k) * 0.25, 1.0 + (1.0 - k) * 0.25, k))
        _tide("sc_melt_sheet", ((f0, 30.0), (f1, -10.0)), B.y, 1200.0)
        _camera(scene, (90.0, -170.0, 50.0), (10.0, -40.0, 4.0), 22, f0, f1, 0.3)
    else:  # "again": ...so you grab your bucket
        you = _hero((C.x - 1.0, C.y - 1.0, 0.0), -1.2, f0)
        you.raise_arm(f0, at(0.2), "R", hold=60)
        b = _bucket("sc_pail_up", (C.x - 0.4, C.y - 1.3, 0.9))
        key(b, "location", f0, (C.x - 0.4, C.y - 1.3, 0.6))
        key(b, "location", f1, (C.x - 0.4, C.y - 1.3, 1.1))
        mound = W.spheres("sc_mound", P.mat("sc_sand_dark", "#c79a55"), [(C.x + 1.5, C.y + 2.0, 0, 2.5, 2.5, 0.5)], 2)
        del mound
        you.look_at(at(0.3), (light.x, light.y, 10.0))
        _camera(scene, (C.x - 1.8, C.y - 6.5, 1.5), (C.x + 2.0, C.y + 4.0, 1.4), 24, f0, f1, 0.3)
