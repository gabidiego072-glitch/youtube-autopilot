"""'¿Qué pasaría si tu coche tuviera HÉLICES?' (Dec 3, the owner: "no quiero que se repitan los vídeos": an idea that
has never been on either channel). ONE car, ONE flight, each part caused by the last:

  you're stuck in an endless traffic jam -> you press a button you'd never seen -> four propellers fold out -> you
  take off -> everyone gets out to look -> over the whole jam -> straight over the crossing -> over your own house,
  where your neighbour can't believe it -> so high you see the whole city -> battery: 1%... where would you land?

params: stage (one of STAGES). The street and the city are the ramp video's (ramp.py), with a new story and new
shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.core.blender.animation import fcurves, key
from render_engines.custom import balloons as B
from render_engines.custom import parts as P
from render_engines.custom import ramp as R
from render_engines.custom.ramp import _camera, _hero

SEED = 1303
STAGES = ("hook", "jam", "props", "lift", "look", "over", "cross", "house", "high", "battery")
YOU = Vector((20.0, -2.6, 0.0))  # your car, in the jam, right lane
CRUISE = 18.0  # flying height over the street
COLS = ["#d63a2f", "#2f7fd6", "#2ecc71", "#ecf0f1", "#8e44ad", "#34495e"]


def _jam(rng: random.Random) -> list:
    """Two full lanes of stopped cars from the back of the street to the crossing; a gap where yours is."""
    cars = []
    for lane in (-2.6, 2.6):
        x = -120.0
        while x < R.CROSS_X - 14:
            if lane == YOU.y and abs(x - YOU.x) < 8:  # your car, and an empty slot in front of it
                x += 6.4
                continue
            kind = rng.choices(("sedan", "taxi", "van"), (6, 2, 1))[0]
            colour = rng.choice(COLS) if kind == "sedan" else None
            cars.append(P.car(f"jam{len(cars)}", (x, lane, 0), 0.0, kind, colour))
            x += 6.4 if kind != "van" else 7.2
    return cars


def _spin(obj, f0: int, f1: int, turns: float) -> None:
    key(obj, "rotation_euler", f0, (0, 0, 0))
    key(obj, "rotation_euler", f1, (0, 0, 2 * math.pi * turns))
    for fc in fcurves(obj):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def _flyer(f0: int, f1: int, out: int | None = None, rps: float = 9.0):
    """Your red car with four propellers on arms at its corners. They fold out at `out` (already out if None) and
    spin `rps` turns a second. Returns the car's root."""
    car = P.car("you_car", tuple(YOU), 0.0, "sedan", "#e0302a")
    metal, blade = P.mat("prop_arm", "#2b2f36", metal=0.6, rough=0.4), P.mat("prop_blade", "#f2f2f2", rough=0.3)
    fps = bpy.context.scene.render.fps or 24
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        arm = P._mesh_object(f"prop_arm{i}", [(metal, [((0, sy * 0.8, 0), (0.25, 1.6, 0.18)), ((0, sy * 1.6, 0),
                             (0.3, 0.3, 0.5))])])  # fmt: skip
        arm.parent = car
        arm.location = (sx * 1.6, sy * 0.85, 1.55)
        hub = P._mesh_object(f"prop{i}", [(blade, [((0, 0, 0), (3.4, 0.32, 0.05)), ((0, 0, 0), (0.32, 3.4, 0.05))])])
        hub.parent = arm
        hub.location = (0, sy * 1.6, 0.5)
        if out is not None:
            R._grow(arm, out, out + 12, axis="y")
        _spin(hub, f0, f1, rps * (f1 - f0) / fps * (1 if sx * sy > 0 else -1))
    return car


def _fly(car, f0: int, f1: int, a, b, tilt: float = -0.12) -> None:
    """Fly from a to b, nose a little down (like a drone), with a gentle bob."""
    a, b = Vector(a), Vector(b)
    yaw = math.atan2(b.y - a.y, b.x - a.x) if (b - a).xy.length > 0.5 else 0.0
    for i in range(9):
        t = i / 8
        p = a.lerp(b, t) + Vector((0, 0, 0.3 * math.sin(i * 1.3)))
        f = f0 + round((f1 - f0) * t)
        key(car, "location", f, tuple(p))
        key(car, "rotation_euler", f, (0.04 * math.sin(i), tilt, yaw))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "jam")
    stage = stage if stage in STAGES else "jam"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = scene.render.fps or 24
    rng = random.Random(SEED)

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    B._sky(scene, "high" if stage in ("high", "battery") else "mid")
    R._streets()
    R._city(random.Random(R.SEED))
    R._house()
    if stage not in ("high", "battery"):
        _jam(rng)
    speed = 16.0  # metres a second in the air

    if stage == "jam":  # an endless jam; you're somewhere in the middle
        car = P.car("you_car", tuple(YOU), 0.0, "sedan", "#e0302a")
        _camera(scene, (-40, 0.0, 12), (YOU.x, YOU.y, 0), 26, f0, f1, 0.08)

    elif stage == "props":  # you press a button... and four propellers fold out
        car = _flyer(f0, f1, out=at(0.25))
        _camera(scene, (YOU.x + 10, 0.0, 4.5), (YOU.x, YOU.y, 1.6), 24, f0, f1, 0.04)

    elif stage == "lift":  # and you take off, straight up out of the jam
        car = _flyer(f0, f1)
        go = at(0.15)
        key(car, "location", f0, tuple(YOU))
        key(car, "location", go, tuple(YOU))
        key(car, "location", f1, tuple(YOU + Vector((0, 0, 12))))
        _camera(scene, (YOU.x - 14, 0.0, 2.2), (YOU.x, YOU.y, 6), 20, f0, f1, 0.03)

    elif stage == "look":  # everyone gets out of their cars to look up
        car = _flyer(f0, f1)
        _fly(car, f0, f1, YOU + Vector((0, 0, 12)), YOU + Vector((0, 0, CRUISE)), tilt=0.0)
        for i in range(4):
            p = _hero((YOU.x - 30 + 7 * i, 0.0, 0.18), math.pi / 2, f0)
            p.look_at(f0, (YOU.x, YOU.y, CRUISE))
            if i % 2:
                p.raise_arm(at(0.3), at(0.4), "R", hold=50)
        _camera(scene, (YOU.x - 48, 0.6, 1.3), (YOU.x - 10, -1, 9), 22, f0, f1, 0.05)

    elif stage in ("over", "hook"):  # over the whole jam
        x0 = YOU.x if stage == "over" else 50.0
        car = _flyer(f0, f1)
        _fly(car, f0, f1, (x0, 0, CRUISE), (x0 + speed * (f1 - f0) / fps, 0, CRUISE))
        if stage == "over":
            _camera(scene, (-13, 3.5, 4.5), (8, 0, -2), 22, f0, f1, follow=car)
        else:  # from the street, right under it as it passes overhead
            _camera(scene, (9, 3.5, -9), (0, 0, 0.5), 20, f0, f1, follow=car)

    elif stage == "cross":  # straight over the crossing, from high above
        car = _flyer(f0, f1)
        _fly(car, f0, f1, (R.CROSS_X - 40, 0, CRUISE), (R.CROSS_X - 40 + speed * (f1 - f0) / fps, 0, CRUISE))
        for i in range(6):  # cross traffic, waiting at the lights
            y = (16 + 8 * (i // 2)) * (1 if i % 2 else -1)
            P.car(f"x{i}", (R.CROSS_X + (2.6 if y < 0 else -2.6), y, 0), math.pi / 2 if y < 0 else -math.pi / 2,
                  "sedan", COLS[i % len(COLS)])  # fmt: skip
        _camera(scene, (R.CROSS_X - 30, -30, 46), (R.CROSS_X, 0, 6), 24, f0, f1, 0.05)

    elif stage == "house":  # over your own house: your neighbour can't believe it
        car = _flyer(f0, f1)
        hx = R.HOUSE.x
        _fly(car, f0, f1, (hx - 30, -8.0, 15), (hx + 20, -8.0, 15))
        n = _hero((hx + 3, R.HOUSE.y, R.ROOF_Z + 4.0), 0.0, f0)  # on the roof ridge
        n.look_at(f0, (hx, -8, 15))
        n.raise_arm(at(0.25), at(0.35), "R", hold=60)
        n.raise_arm(at(0.3), at(0.4), "L", hold=60)
        _camera(scene, (hx + 8, 2.0, 16), (hx, -17, 11), 22, f0, f1, 0.04)

    elif stage == "high":  # so high you see the whole city
        car = _flyer(f0, f1)
        _fly(car, f0, f1, (60, 0, 90), (60 + 10 * (f1 - f0) / fps, 0, 130), tilt=-0.05)
        P.clouds("cl", (100, 0), 260, 18, 150, 190, seed=SEED, size=(16, 30))
        _camera(scene, (-16, -12, 9), (10, 6, -30), 20, f0, f1, follow=car)

    elif stage == "battery":  # battery: 1%. The propellers slow down...
        car = _flyer(f0, f1, rps=3.0)
        _fly(car, f0, f1, (80, 0, 130), (90, 0, 124), tilt=0.0)
        P.clouds("cl", (100, 0), 260, 18, 150, 190, seed=SEED, size=(16, 30))
        warn = P._mesh_object("battery", [(P.mat("warn", "#ff2b2b", emit=4.0), [((0, 0, 0), (0.5, 0.5, 0.5))])])
        warn.parent = car
        warn.location = (0.4, 0, 1.6)
        for k, f in enumerate(range(f0, f1, 8)):  # a red light blinking on the roof
            key(warn, "scale", f, (1, 1, 1) if k % 2 else (0.01, 0.01, 0.01))
        _camera(scene, (9, -5, 2.4), (0, 0, 0.6), 24, f0, f1, follow=car)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
