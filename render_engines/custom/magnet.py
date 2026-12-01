"""'What if a GIANT magnet switched on over your city?' (Dec 1, the owner: "no quiero que se repitan los vídeos": an
idea that has never been on either channel). ONE street, ONE magnet, ONE afternoon, each part caused by the last:

  a giant magnet hangs over your street -> it switches on -> the keys fly out of your pocket -> bikes and bins -> the
  cars slide... and fall UP -> every car sticks to it -> you don't move: people aren't magnetic -> it switches off ->
  every car in the city in one pile. Good luck finding yours.

params: stage (one of STAGES). The street and the city are the ramp video's (ramp.py), the sky the balloon video's
(balloons.py), with a new story and new shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import balloons as B
from render_engines.custom import parts as P
from render_engines.custom import ramp as R
from render_engines.custom.ramp import _camera, _hero

SEED = 1201
STAGES = ("hook", "street", "on", "bins", "slide", "fly", "stuck", "you", "off", "pile")
M = Vector((R.CROSS_X, 0.0, 72.0))  # the bottom of the magnet's two poles
YOU = Vector((-20.0, -8.5, 0.18))  # on the pavement
N_CARS = 44
COLS = ["#d63a2f", "#2f7fd6", "#2ecc71", "#ecf0f1", "#8e44ad", "#34495e", "#f6c21a"]


def _magnet(on_frame: int | None = None, off_frame: int | None = None) -> None:
    """A giant red horseshoe magnet, poles down, the two legs side by side across the street."""
    red, steel = P.mat("mag_red", "#d32f2f", rough=0.45), P.mat("mag_steel", "#cfd8dc", rough=0.3, metal=0.7)
    P._mesh_object(
        "magnet",
        [
            (red, [((M.x, s * 12, M.z + 5), (9, 9, 27)) for s in (1, -1)] + [((M.x, 0, M.z + 32), (9, 33, 9))]),
            (steel, [((M.x, s * 12, M.z), (9.2, 9.2, 5)) for s in (1, -1)]),
            (P.mat("mag_cable", "#2b2b2b", 0.5), [((M.x, 0, M.z + 41), (0.6, 0.6, 400))]),
        ],
    )  # fmt: skip
    if on_frame is None:
        return
    glow = P._mesh_object(
        "mag_glow",
        [(P.mat("mag_glow", "#4fc3f7", emit=6.0), [((M.x, s * 12, M.z - 0.3), (9.6, 9.6, 0.3)) for s in (1, -1)])],
    )
    key(glow, "scale", on_frame - 1, (0.001, 0.001, 0.001))
    key(glow, "scale", on_frame, (1, 1, 1))
    if off_frame is not None:
        key(glow, "scale", off_frame - 1, (1, 1, 1))
        key(glow, "scale", off_frame, (0.001, 0.001, 0.001))


def _street_spots(rng: random.Random) -> list:
    """Where each car starts: the two lanes of the main street and the cross street."""
    out = []
    for i in range(N_CARS):
        if i % 3 == 2:
            out.append(Vector((R.CROSS_X + (2.6 if i % 2 else -2.6), rng.uniform(-160, 160), 0)))
        else:
            out.append(Vector((rng.uniform(-90, 300), 2.6 if i % 2 else -2.6, 0)))
    return out


def _stuck_spots(rng: random.Random) -> list:
    """Where each car ends up: piled on the two poles, a ball under each one."""
    out = []
    for i in range(N_CARS):
        s = 1 if i % 2 else -1
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(1.5, 8.5)
        z = M.z - 2 - rng.uniform(0, 9 - r * 0.6)
        at = Vector((M.x + math.cos(a) * r, s * 12 + math.sin(a) * r * 0.8, z))
        out.append((at, (rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4), rng.uniform(0, 6.3))))
    return out


def _pile_spots(rng: random.Random) -> list:
    out = []
    for _ in range(N_CARS):
        a, r = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random()) * 13
        z = max(0.0, 7.5 - r * 0.6) * rng.uniform(0.5, 1.0) + rng.uniform(0, 0.6)
        out.append((Vector((M.x + math.cos(a) * r, math.sin(a) * r, z)),
                    (rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), rng.uniform(0, 6.3))))  # fmt: skip
    return out


def _cars(n: int = N_CARS) -> list:
    rng = random.Random(SEED + 1)
    return [P.car(f"car{i}", (0, 0, -50), 0.0, rng.choices(("sedan", "taxi", "van"), (6, 2, 1))[0],
                  COLS[i % len(COLS)]) for i in range(n)]  # fmt: skip


def _pose(car, frame: int, at, rot) -> None:
    key(car, "location", frame, tuple(at))
    key(car, "rotation_euler", frame, tuple(rot))


def _up(car, f0: int, f1: int, a: Vector, yaw: float, b: Vector, rot, n: int = 8) -> None:
    """From the street up to the magnet, faster and faster, turning as it goes."""
    for i in range(n + 1):
        t = i / n
        u = t * t
        p = a.lerp(b, u)
        p.z = a.z + (b.z - a.z) * u
        r = (rot[0] * u, rot[1] * u, yaw + (rot[2] - yaw) * u)
        _pose(car, f0 + round((f1 - f0) * t), p, r)


def _bits(
    f0: int, f1: int, at, n: int, seed: int, size: float = 0.12, colour: str = "#9aa3ad", rise: float = 70
) -> None:
    """Small steel things (keys, coins, cans) leaving the ground and flying up toward the magnet."""
    rng = random.Random(seed)
    steel = P.mat(f"bit_{colour}", colour, rough=0.3, metal=0.8)
    for i in range(n):
        b = P._mesh_object(f"bit{seed}_{i}", [(steel, [((0, 0, 0), (size * 2, size, size * 0.4))])])
        start = Vector(at) + Vector((rng.uniform(-4, 4), rng.uniform(-3, 3), rng.uniform(0, 1.0)))
        go = f0 + rng.randint(0, max(1, (f1 - f0) // 3))
        key(b, "location", f0, tuple(start))
        key(b, "location", go, tuple(start))
        end = start.lerp(Vector((M.x, 0, M.z)), rise / 100)
        key(b, "location", f1 + 20, tuple(end))
        key(b, "rotation_euler", f1 + 20, (rng.uniform(5, 20), rng.uniform(5, 20), rng.uniform(0, 6)))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "street")
    stage = stage if stage in STAGES else "street"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = scene.render.fps or 24

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    B._sky(scene, "mid")
    R._streets()
    R._city(random.Random(R.SEED))
    R._house()
    rng = random.Random(SEED)
    street, stuck, pile = _street_spots(rng), _stuck_spots(rng), _pile_spots(rng)

    def yaw(i: int) -> float:
        return (math.pi / 2 if street[i].x == R.CROSS_X + 2.6 or street[i].x == R.CROSS_X - 2.6 else 0.0) + (
            math.pi if street[i].y < 0 and street[i].x not in (R.CROSS_X + 2.6, R.CROSS_X - 2.6) else 0.0
        )

    if stage == "street":  # an ordinary afternoon... with a giant magnet over the street
        _magnet()
        for i, car in enumerate(_cars(16)):
            car.location, car.rotation_euler = tuple(street[i]), (0, 0, yaw(i))
            P.drive(car, f0, f1, 20)
        you = _hero(YOU, 0.0, f0)
        you.look_at(at(0.3), M)
        _camera(scene, (YOU.x - 14, -5.5, 1.8), (M.x, 0, 46), 20, f0, f1, 0.04)

    elif stage == "on":  # it switches on: the keys fly out of your pocket
        on = at(0.3)
        _magnet(on)
        you = _hero(YOU, -math.pi / 2, f0)
        you.look_at(on, M)
        you.raise_arm(on + 8, on + 14, "R", hold=60)
        _bits(on, f1, YOU + Vector((0, 0, 0.9)), 6, SEED + 2, size=0.06, rise=4)
        _bits(on, f1, YOU + Vector((6, 1.5, 0.2)), 14, SEED + 3, size=0.08, rise=6)
        cam = _camera(scene, (YOU.x + 3.2, YOU.y - 3.0, 1.5), (YOU.x, YOU.y, 1.6), 24, f0, f1, 0.04)
        P.shake(cam, on, fps, strength=0.1, seconds=1.0)

    elif stage == "bins":  # then the bins, the bikes, the street signs
        _magnet(f0 - 40)
        rng2 = random.Random(SEED + 4)
        bin_m, bike_m = P.mat("bin", "#2e7d32", 0.6), P.mat("bike", "#1565c0", 0.4, metal=0.5)
        for i in range(10):
            x, y = -30 + 7 * i, -8.5 + rng2.uniform(-1.2, 1.2)
            bin_part = [(bin_m, [((0, 0, 0), (0.7, 0.7, 1.1))])]
            bike_part = [(bike_m, [((0, 0, 0.5), (1.7, 0.08, 0.08)), ((0, 0, 0), (0.08, 0.08, 0.9))])]
            obj = P._mesh_object(f"thing{i}", bin_part if i % 2 else bike_part)
            go = f0 + rng2.randint(0, (f1 - f0) // 2)
            key(obj, "location", f0, (x, y, 0.18))
            key(obj, "location", go, (x, y, 0.18))
            key(obj, "location", f1, (x + 6, y + 3, 9 + rng2.uniform(0, 8)))
            key(obj, "rotation_euler", f1, (rng2.uniform(0, 3), rng2.uniform(0, 3), 0))
        you = _hero(YOU + Vector((-6, -0.5, 0)), -math.pi / 2, f0)
        you.cover(at(0.2), f1 + 10)
        _camera(scene, (-33, -4.0, 2.0), (-8, -8, 2.2), 22, f0, f1, 0.05)

    elif stage == "slide":  # the cars start to slide toward the magnet
        _magnet(f0 - 80)
        for i, car in enumerate(_cars(18)):
            s, a = street[i], (0, 0, yaw(i))
            _pose(car, f0, s, a)
            toward = Vector((M.x, 0, 0)) - s
            toward.z = 0
            end = s + toward.normalized() * min(toward.length, 14) + Vector((0, 0, 1.4 * (i % 3)))
            for k in range(7):
                t = k / 6
                _pose(
                    car,
                    f0 + round((f1 - f0) * t),
                    s.lerp(end, t * t),
                    (0.08 * t * (i % 2), 0.05 * t, a[2] + 0.3 * t * t),
                )
        _camera(scene, (40, -6, 1.6), (100, 0, 3.0), 20, f0, f1, 0.04)

    elif stage in ("fly", "hook"):  # ...and then they fall UP
        _magnet(f0 - 120)
        cars = _cars()
        for i, car in enumerate(cars):
            delay = (i * 7) % 30
            a = street[i] + Vector((0, 0, 0.4))
            if stage == "hook":  # already on the way up, right past the camera
                a = a.lerp(stuck[i][0], 0.25)
            _up(car, f0 - delay, f1 + 60 - delay, a, yaw(i), stuck[i][0], stuck[i][1])
        if stage == "hook":
            _camera(scene, (M.x - 3, -34, 2.5), (M.x, 0, 44), 16, f0, f1, 0.06)
        else:
            _camera(scene, (M.x - 90, -6, 2.0), (M.x, 0, 40), 22, f0, f1, 0.04)

    elif stage == "stuck":  # every car in the city, stuck to the magnet
        _magnet(f0 - 200)
        for i, car in enumerate(_cars()):
            _pose(car, f0, stuck[i][0], stuck[i][1])
        _camera(scene, (M.x - 52, -36, 56), (M.x, 0, 66), 24, f0, f1, 0.08)

    elif stage == "you":  # you don't move: people aren't magnetic
        _magnet(f0 - 300)
        you = _hero(YOU + Vector((20, 4.0, -0.18)), -math.pi / 2, f0)  # in the middle of the empty street
        you.look_at(f0, M)
        you.raise_arm(at(0.4), at(0.5), "L", hold=40)
        _camera(scene, (YOU.x + 26, YOU.y + 1.0, 1.4), (YOU.x + 20, YOU.y + 4.0, 1.7), 24, f0, f1, 0.05)

    elif stage == "off":  # then it switches off
        off = at(0.25)
        _magnet(f0 - 400, off)
        fall = max(8, int(fps * 1.7))
        for i, car in enumerate(_cars()):
            a, ra = stuck[i]
            b, rb = pile[i]
            _pose(car, f0, a, ra)
            d = off + (i * 3) % 8
            _pose(car, d, a, ra)
            for k in range(1, 7):
                t = k / 6
                p = a.lerp(b, t)
                p.z = a.z - (a.z - b.z) * t * t
                _pose(car, d + round(fall * t), p, tuple(ra[j] + (rb[j] - ra[j]) * t for j in range(3)))
        cam = _camera(scene, (M.x - 3, -44, 3.0), (M.x, 0, 32), 18, f0, f1, 0.03)
        P.shake(cam, off + fall, fps, strength=0.25)

    elif stage == "pile":  # every car in the city, in one pile. Good luck finding yours.
        _magnet()
        for i, car in enumerate(_cars()):
            _pose(car, f0, pile[i][0], pile[i][1])
        P.landing("dust", (M.x, 0, 0), f0 - 6, fps, size=10.0, seed=SEED)
        you = _hero((M.x - 22, -3.0, 0.0), -math.pi / 2, f0)
        you.look_at(f0, (M.x, 0, 3))
        you.raise_arm(at(0.3), at(0.4), "R", hold=50)
        _camera(scene, (M.x - 30, -9, 2.2), (M.x - 4, 0, 3.0), 22, f0, f1, 0.05)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
