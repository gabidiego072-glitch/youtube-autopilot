"""'What if you had a GIANT vacuum cleaner?' (Dec 7: an everyday thing at home with a visible physical change, like
the house on wheels, the best video of both channels; an idea that has never been on either channel). ONE vacuum,
ONE afternoon, each part caused by the last:
  you switch it on and everything starts flying in -> the leaves off every tree -> the balls and benches in the park ->
  the cars off the road -> the river, straight up the hose -> the bag swells bigger than your house -> a cloud out of
  the sky -> the bag bursts and it all rains back down... and that's what happens.
params: stage (one of STAGES). The hill, the town, the river and the school are the zipline video's (zipline.py), with
a new story and new shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import zipline as Z
from render_engines.custom.ramp import _camera, _hero
from render_engines.custom.wheels import _cylinder, ground_z

SEED = 808
STAGES = ("hook", "switch", "leaves", "park", "cars", "river", "bag", "cloud", "burst", "again")
CAN_X = 30.0  # the vacuum stands on the hill, beside your house
HOSE_R = 0.9


def _vacuum(bag_from: float = 1.0, bag_to: float = 1.0, f0: int = 1, f1: int = 2):
    """A giant red canister vacuum on wheels with a swelling grey bag on top. Returns the bag."""
    z = ground_z(CAN_X)
    red, black = P.mat("vc_red", "#c8202a", rough=0.35), P.mat("vc_black", "#1d1f22", rough=0.6)
    body = _cylinder("vc_body", 4.0, 9.0, red, 32)
    body.rotation_euler = (0, math.pi / 2, 0)
    body.location = (CAN_X, 0, z + 4.4)
    for y in (-3.6, 3.6):
        w = _cylinder(f"vc_wheel{y}", 1.6, 0.8, black, 20)
        w.rotation_euler = (math.pi / 2, 0, 0)
        w.location = (CAN_X - 3, y, z + 1.6)
    bag = P.instance(
        "vc_bag",
        P.ball_mesh("vc_bagm", 3.6, 0.8, 3),
        P.mat("vc_cloth", "#8f9499", rough=0.95),
        (CAN_X - 1, 0, z + 8.6),
        1.0,
    )
    key(bag, "scale", f0, (bag_from,) * 3)
    key(bag, "scale", f1, (bag_to,) * 3)
    return bag


def _hose(nozzle) -> None:
    """The long ribbed hose from the vacuum down to the nozzle, and the wide nozzle itself."""
    z = ground_z(CAN_X)
    a, b = Vector((CAN_X + 4.6, 0, z + 4.4)), Vector(nozzle)
    pts = []
    for k in range(25):
        u = k / 24
        p = a.lerp(b, u)
        p.z = max(p.z + 6 * math.sin(math.pi * u), ground_z(p.x) + HOSE_R) if u < 0.95 else p.z
        pts.append(tuple(p))
    P.rope("vc_hose", pts, HOSE_R, P.mat("vc_hose", "#3a3d42", rough=0.5))
    P._mesh_object("vc_nozzle", [(P.mat("vc_red", "#c8202a"), [((b.x + 1.2, b.y, b.z - 1.2), (2.4, 6.0, 2.4))])])


def _suck(obj, f0: int, f1: int, mouth, start: int | None = None, arc: float = 3.0) -> None:
    """obj flies from where it is into the nozzle's mouth, spinning and shrinking as it goes in."""
    a, b = obj.location.copy(), Vector(mouth)
    s0 = obj.scale.copy()
    start = f0 if start is None else start
    key(obj, "location", f0, tuple(a))
    key(obj, "location", start, tuple(a))
    key(obj, "scale", start, tuple(s0))
    n = 8
    for k in range(1, n + 1):
        u = k / n
        p = a.lerp(b, u * u)  # slow at first, then faster and faster
        p.z += arc * math.sin(math.pi * u)
        f = start + round((f1 - start) * u)
        key(obj, "location", f, tuple(p))
        key(obj, "rotation_euler", f, (2.0 * u, 3.0 * u, 1.0 * u))
    key(obj, "scale", start + round((f1 - start) * 0.8), tuple(s0))
    key(obj, "scale", f1, (0.01, 0.01, 0.01))


def _stream(mouth, f0: int, f1: int, n: int, src, spread: float, colours, size=0.35, seed: int = 0) -> None:
    """Little things (leaves, grass, dust) streaming into the nozzle, one after another."""
    rng = random.Random(seed)
    me = P.ball_mesh("vc_bit", 1.0, 0.4, 1)
    src = Vector(src)
    for i in range(n):
        p = src + Vector((rng.uniform(-spread, spread), rng.uniform(-spread, spread), rng.uniform(0, spread * 0.4)))
        o = P.instance(
            f"vc_bit{i}",
            me,
            P.mat(f"vc_bit_{colours[i % len(colours)]}", colours[i % len(colours)]),
            p,
            size * rng.uniform(0.6, 1.4),
        )
        start = f0 + int((f1 - f0) * rng.uniform(-0.6, 0.5))  # some are already on their way in frame 1
        end = start + int((f1 - f0) * 0.5)
        if start < f0:  # already flying: begin partway along
            u = (f0 - start) / (end - start)
            o.location = p.lerp(Vector(mouth), u * u)
            start = f0
        _suck(o, f0, max(start + 2, end), mouth, start, arc=rng.uniform(1, 4))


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

    if stage == "switch":  # you switch it on: grass and dust already flying in
        bag = _vacuum(1.0, 1.08, f0, f1)
        nozzle = (CAN_X + 18, 0, ground_z(CAN_X + 18) + 1.4)
        _hose(nozzle)
        mouth = (nozzle[0] + 2.4, 0, nozzle[2] - 1.0)
        _stream(mouth, f0, f1, 40, (nozzle[0] + 14, 0, ground_z(nozzle[0] + 14)), 8, ["#5fb24a", "#8a6b3d"], 0.3)
        you = _hero((CAN_X + 6, -5.0, ground_z(CAN_X + 6)), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.15), "R", hold=60)
        key(bag, "location", f0, tuple(bag.location))
        _camera(
            scene,
            (CAN_X + 20, -14, ground_z(CAN_X + 20) + 2.5),
            (CAN_X + 6, 0, ground_z(CAN_X) + 3.5),
            22,
            f0,
            f1,
            0.25,
        )
    elif stage == "leaves":  # every leaf off the trees in the park
        x = Z.PARK[0] + 20
        nozzle = (x, 0, 2.2)
        _hose(nozzle)
        mouth = (x + 2.4, 0, 1.0)
        _stream(mouth, f0, f1, 90, (x + 20, 0, 6), 12, ["#3f9b3f", "#5fb24a", "#e0a32a"], 0.45, seed=1)
        _camera(scene, (x + 32, -11, 7.0), (x + 8, 0, 3.0), 22, f0, f1, 0.2)
    elif stage == "park":  # the balls and benches in the park
        x = Z.PARK[0] + 40
        nozzle = (x, 0, 2.2)
        _hose(nozzle)
        mouth = (x + 2.4, 0, 1.0)
        bench = P.mat("vc_bench", "#7a4f2a")
        for i in range(4):
            b = P._mesh_object(
                f"vc_bench{i}",
                [
                    (
                        bench,
                        [
                            ((0, 0, 0.45), (2.2, 0.6, 0.12)),
                            ((0, 0.3, 0.8), (2.2, 0.1, 0.5)),
                            ((-0.9, 0, 0), (0.1, 0.5, 0.45)),
                            ((0.9, 0, 0), (0.1, 0.5, 0.45)),
                        ],
                    )
                ],
            )
            b.location = (x + 10 + 5 * i, rng.uniform(-8, 8), 0)
            _suck(b, f0, at(0.45 + 0.13 * i), mouth, f0 + int((f1 - f0) * 0.1 * i))
        for i, c in enumerate(["#d63a2f", "#2f7fd6", "#f6c21a", "#2ecc71", "#ecf0f1"]):
            ball = P._sphere(
                f"vc_ball{i}", 0.45, P.mat(f"vc_ball{i}", c, rough=0.4), (x + 8 + 4 * i, rng.uniform(-6, 6), 0.45)
            )
            _suck(ball, f0, at(0.3 + 0.12 * i), mouth, f0, arc=2)
        _camera(scene, (x + 26, -14, 2.2), (x + 8, 0, 1.6), 22, f0, f1, 0.25)
    elif stage in ("cars", "hook"):  # the cars come off the road
        x = Z.ROAD_X - 20
        nozzle = (x, 0, 3.0)
        _hose(nozzle)
        mouth = (x + 2.4, 0, 1.8)
        cols = ["#d63a2f", "#2f7fd6", "#2ecc71", "#ecf0f1", "#f6c21a"]
        for i in range(5):
            c = P.car(f"vc_car{i}", (Z.ROAD_X + (3 if i % 2 else -3), -24 + 12 * i, 0), math.pi / 2, "sedan", cols[i])
            _suck(c, f0, at(0.4 + 0.14 * i), mouth, f0 + int((f1 - f0) * 0.08 * i), arc=4)
        if stage == "hook":
            _camera(scene, (x + 34, -15, 1.6), (x + 14, 0, 3.5), 22, f0, f1, 0.2)
        else:
            _camera(scene, (Z.ROAD_X + 14, -22, 4.0), (x + 8, 0, 2.0), 22, f0, f1, 0.2)
    elif stage == "river":  # the river goes straight up the hose
        x = Z.RIVER[0] - 6
        nozzle = (x, 0, 6.0)
        _hose(nozzle)
        water = P.mat("vc_water", "#3a8fd0", rough=0.1)
        col = _cylinder("vc_column", 2.2, 1.0, water, 24)
        col.location = (x + 2.4, 0, 0.0)
        col.rotation_euler = (0, 0, 0)
        key(col, "scale", f0, (1, 1, 0.5))
        key(col, "scale", at(0.3), (1, 1, 5.0))  # a tower of water rising into the nozzle
        key(col, "scale", f1, (0.8, 0.8, 5.0))
        _stream((x + 2.4, 0, 4.8), f0, f1, 50, (x + 16, 0, 0.5), 10, ["#3a8fd0", "#6fb6e8"], 0.35, seed=3)
        _camera(scene, (x + 24, -16, 2.0), (x + 4, 0, 3.5), 22, f0, f1, 0.2)
    elif stage == "bag":  # the bag swells bigger than your house
        _vacuum(1.2, 3.2, f0, f1)
        _hose((CAN_X + 18, 0, ground_z(CAN_X + 18) + 1.4))
        you = _hero((CAN_X + 14, -9.0, ground_z(CAN_X + 14)), math.pi * 0.75, f0)
        you.look_at(f0, (CAN_X, 0, ground_z(CAN_X) + 14))
        _camera(scene, (CAN_X + 30, -26, ground_z(CAN_X + 30) + 3.0), (CAN_X, 0, ground_z(CAN_X) + 10), 22, f0, f1, 0.2)
    elif stage == "cloud":  # you point it at the sky and suck in a cloud
        nozzle = (CAN_X + 30, 0, ground_z(CAN_X + 30) + 3.0)
        _hose(nozzle)
        me = P.ball_mesh("vc_puff", 1.0, 0.7, 2)
        white = P.mat("vc_cloud", "#ffffff", rough=1.0, emit=0.2)
        mouth = (nozzle[0] + 2.4, 0, nozzle[2] + 1.0)
        for i in range(14):
            p = P.instance(
                f"vc_puff{i}",
                me,
                white,
                (nozzle[0] + 30 + rng.uniform(-6, 6), rng.uniform(-6, 6), nozzle[2] + 26 + rng.uniform(-3, 3)),
                rng.uniform(3, 6),
            )
            _suck(p, f0, at(0.55 + 0.03 * i), mouth, f0 + int((f1 - f0) * 0.02 * i), arc=0)
        _camera(scene, (nozzle[0] - 8, -18, nozzle[2] + 1.0), (nozzle[0] + 18, 0, nozzle[2] + 9), 20, f0, f1, 0.15)
    elif stage == "burst":  # the bag bursts: everything rains back down
        z = ground_z(CAN_X)
        bag = _vacuum(3.2, 3.4, f0, at(0.12))
        key(bag, "scale", at(0.12) + 1, (0.01, 0.01, 0.01))
        me = P.ball_mesh("vc_bit", 1.0, 0.4, 1)
        cols = ["#3f9b3f", "#e0a32a", "#d63a2f", "#2f7fd6", "#8f9499", "#ffffff"]
        for i in range(120):
            o = P.instance(
                f"vc_rain{i}", me, P.mat(f"vc_bit_{cols[i % 6]}", cols[i % 6]), (CAN_X - 1, 0, z + 8.6), 0.01
            )
            a = rng.uniform(0, 2 * math.pi)
            d = rng.uniform(8, 40)
            top = Vector((CAN_X - 1 + d * 0.5 * math.cos(a), d * 0.5 * math.sin(a), z + 8.6 + rng.uniform(8, 20)))
            land = Vector((CAN_X - 1 + d * math.cos(a), d * math.sin(a), 0))
            land.z = ground_z(land.x) + 0.3
            key(o, "location", at(0.12), (CAN_X - 1, 0, z + 8.6))
            key(o, "scale", at(0.12), (0.01,) * 3)
            key(o, "scale", at(0.14), (rng.uniform(0.3, 0.8),) * 3)
            key(o, "location", at(0.4), tuple(top))
            key(o, "location", f1, tuple(land))
        _camera(scene, (CAN_X + 40, -34, z + 4.0), (CAN_X, 0, z + 10), 22, f0, f1, 0.2)
    else:  # "again": you switch it back on...
        bag = _vacuum(1.0, 1.1, f0, f1)
        nozzle = (CAN_X + 18, 0, ground_z(CAN_X + 18) + 1.4)
        _hose(nozzle)
        _stream(
            (nozzle[0] + 2.4, 0, nozzle[2] - 1.0),
            f0,
            f1,
            30,
            (nozzle[0] + 12, 0, ground_z(nozzle[0] + 12)),
            7,
            ["#5fb24a", "#8a6b3d"],
            0.3,
            seed=5,
        )
        you = _hero((CAN_X + 6, -5.0, ground_z(CAN_X + 6)), -math.pi / 2, f0)
        you.raise_arm(at(0.1), at(0.25), "R", hold=60)
        _camera(
            scene, (CAN_X + 24, -17, ground_z(CAN_X + 24) + 3.0), (CAN_X + 7, 0, ground_z(CAN_X) + 4.0), 24, f0, f1, 0.3
        )
