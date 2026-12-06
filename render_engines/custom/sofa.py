"""'¿Qué pasaría si tu SOFÁ pudiera VOLAR?' (Dec 6: an everyday thing at home with a visible physical change, like
the house on wheels, the channel's best video; an idea that has never been on either channel). ONE sofa, ONE flight,
each part caused by the last:
  your sofa is already floating, with you on it -> up past the roof -> down the street over the cars -> low over the
  traffic jam -> a banking turn at the cross street -> up above every building -> a dive back down -> it lands in front
  of your house... and now you know.
params: stage (one of STAGES). The street, the city and your house are the ramp video's (ramp.py), with a new story
and new shots; built from render_engines/custom/parts.py.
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

STAGES = ("hook", "lift", "roof", "street", "cars", "turn", "high", "dive", "land", "again")
SEAT = 0.45  # top of the seat cushions above the sofa's base
DOOR = Vector((R.HOUSE.x, -9.0, 0.0))  # the pavement in front of your house


def _sofa():
    """A three-seat sofa in red fabric on short wooden feet, you sitting on it facing +x. Returns (rig, you)."""
    rig = P._empty("sofa_rig")
    fabric, cushion = P.mat("sf_fabric", "#b8322a", rough=0.95), P.mat("sf_cushion", "#d4473c", rough=0.95)
    wood = P.mat("sf_wood", "#6b4423", rough=0.6)
    body = P._mesh_object(
        "sofa",
        [
            (fabric, [((0.0, 0.0, 0.12), (0.95, 2.3, 0.3)), ((-0.42, 0.0, 0.12), (0.22, 2.3, 0.95)),
                      ((0.0, 1.1, 0.12), (0.95, 0.24, 0.62)), ((0.0, -1.1, 0.12), (0.95, 0.24, 0.62))]),
            (cushion, [((0.05, y, 0.42), (0.78, 0.66, 0.16)) for y in (-0.68, 0.0, 0.68)]),
            (wood, [((x, y, 0.0), (0.08, 0.08, 0.12)) for x in (-0.4, 0.4) for y in (-1.05, 1.05)]),
        ],
    )  # fmt: skip
    body.parent = rig
    you = _hero((0, 0, 0), -math.pi / 2, 1)
    you.root.parent = rig
    you.root.location = (0.05, 0.0, SEAT)
    you.sit(1)
    return rig, you


def _path(rig, keys: list) -> None:
    """keys: [(frame, (x, y, z))]; the sofa faces where it goes and banks into turns."""
    pts = [(f, Vector(p)) for f, p in keys]
    yaws = []
    for i, (_f, p) in enumerate(pts):
        q = pts[min(i + 1, len(pts) - 1)][1] if i + 1 < len(pts) else p + (p - pts[i - 1][1])
        d = q - p
        yaws.append(math.atan2(d.y, d.x) if d.xy.length > 1e-3 else (yaws[-1] if yaws else 0.0))
    for i, (f, p) in enumerate(pts):
        turn = yaws[min(i + 1, len(yaws) - 1)] - yaws[max(i - 1, 0)]
        turn = (turn + math.pi) % (2 * math.pi) - math.pi
        key(rig, "location", f, tuple(p))
        key(rig, "rotation_euler", f, (-0.5 * turn, 0.0, yaws[i]))


def _bob(rig, f0: int, f1: int, base, amp: float = 0.25, yaw: float = 0.0) -> None:
    """Floating in place: a slow bob and a wobble, never still."""
    base = Vector(base)
    for k, f in enumerate(range(f0, f1 + 1, 6)):
        key(rig, "location", f, tuple(base + Vector((0, 0, amp * math.sin(k * 1.1)))))
        key(rig, "rotation_euler", f, (0.06 * math.sin(k * 0.9), 0.05 * math.cos(k * 1.3), yaw))


def _cars(x0: float, f0: int, f1: int, n: int = 6, lane: float = 2.6, distance: float = 70.0) -> None:
    cols = ["#d63a2f", "#ecf0f1", "#2f7fd6", "#f6c21a", "#2ecc71", "#34495e"]
    for i in range(n):
        c = P.car(f"sc{i}", (x0 + 13 * i, lane, 0), 0.0, "taxi" if i == 2 else "sedan", cols[i % len(cols)])
        P.drive(c, f0, f1, distance)


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "street")
    stage = stage if stage in STAGES else "street"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    B._sky(scene, "mid")
    R._streets()
    R._city(random.Random(R.SEED))
    R._house()
    rig, you = _sofa()

    if stage == "lift":  # it is already floating, with you on it, and keeps rising
        for k, f in enumerate(range(f0, f1 + 1, 5)):
            u = (f - f0) / max(1, f1 - f0)
            key(rig, "location", f, (DOOR.x, DOOR.y, 0.2 + 2.6 * u + 0.15 * math.sin(k * 1.4)))
            key(rig, "rotation_euler", f, (0.08 * math.sin(k * 1.1), 0.06 * math.cos(k * 1.7), 0.0))
        you.raise_arm(at(0.3), at(0.45), "R", hold=40)
        _camera(scene, (DOOR.x + 7.5, DOOR.y + 6.0, 0.8), (DOOR.x, DOOR.y, 1.8), 22, f0, f1, 0.25)
    elif stage == "roof":  # up past the roof of your house
        _path(rig, [(f0, (DOOR.x, DOOR.y, 3.0)), (at(0.5), (DOOR.x + 1.5, DOOR.y + 1.0, 8.5)),
                    (f1, (DOOR.x + 4.0, DOOR.y + 3.0, 14.0))])  # fmt: skip
        _camera(scene, (DOOR.x + 9, DOOR.y + 9, 3.0), (DOOR.x + 2, DOOR.y + 1, 8.5), 20, f0, f1, 0.15)
    elif stage in ("street", "hook"):  # down the street at roof height, the cars driving under you
        _cars(10.0, f0, f1)
        _path(rig, [(f0, (30.0, 0.0, 9.0)), (at(0.5), (52.0, 1.5, 8.0)), (f1, (74.0, 0.0, 9.0))])
        if stage == "hook":
            _camera(scene, (-4.5, -4.0, -1.0), (2.0, 0.0, 0.4), 20, f0, f1, follow=rig)
        else:
            _camera(scene, (6.0, -9.0, 1.0), (-1.0, 0.0, 0.0), 22, f0, f1, follow=rig)
    elif stage == "cars":  # low over the traffic jam
        R._jam(random.Random(R.SEED + 1), f0)
        _path(rig, [(f0, (R.JAM_X0 + 4, 0.0, 4.2)), (at(0.5), (R.JAM_X0 + 22, -1.0, 3.8)),
                    (f1, (R.JAM_X0 + 40, 0.0, 4.4))])  # fmt: skip
        _camera(scene, (-9.0, 1.5, 1.6), (4.0, 0.0, -0.5), 20, f0, f1, follow=rig)
    elif stage == "turn":  # a banking turn into the cross street
        c = Vector((R.CROSS_X, 0.0, 8.0))
        pts = []
        for k in range(9):
            a = -math.pi / 2 + k / 8 * math.pi / 2  # a quarter circle: from along the street to along the cross street
            pts.append((f0 + round((f1 - f0) * k / 8), (c.x - 14 + 14 * math.cos(a), 14 + 14 * math.sin(a), 8.0)))
        _path(rig, pts)
        _camera(scene, (-3.0, -6.0, 1.5), (2.0, 1.0, 0.0), 20, f0, f1, follow=rig)
    elif stage == "high":  # up above every building: the whole city below
        _path(rig, [(f0, (60.0, 0.0, 12.0)), (at(0.5), (72.0, 0.0, 30.0)), (f1, (84.0, 0.0, 46.0))])
        _camera(scene, (-8.0, -10.0, 4.0), (2.0, 0.0, -2.0), 20, f0, f1, follow=rig)
    elif stage == "dive":  # a dive back down to the street
        _path(rig, [(f0, (90.0, 0.0, 40.0)), (at(0.6), (70.0, 0.0, 14.0)), (f1, (50.0, 0.0, 6.0))])
        _camera(scene, (-9.0, 4.0, 3.0), (2.0, 0.0, -1.0), 20, f0, f1, follow=rig)
    elif stage == "land":  # it lands softly in front of your house, with a bounce
        _path(rig, [(f0, (DOOR.x + 14, DOOR.y + 4, 5.0)), (at(0.6), (DOOR.x, DOOR.y, 0.0)),
                    (at(0.75), (DOOR.x, DOOR.y, 0.5)), (f1, (DOOR.x, DOOR.y, 0.0))])  # fmt: skip
        key(rig, "rotation_euler", at(0.75), (0, 0, 0))
        key(rig, "rotation_euler", f1, (0, 0, 0))
        you.raise_arm(at(0.7), at(0.82), "L", hold=40)
        _camera(scene, (DOOR.x + 9, DOOR.y + 7, 1.2), (DOOR.x + 2, DOOR.y, 1.0), 22, f0, f1, 0.2)
    else:  # "again": back on the pavement... and it starts to float again
        _bob(rig, f0, f1, (DOOR.x, DOOR.y, 0.6), amp=0.35)
        you.raise_arm(at(0.2), at(0.35), "R", hold=50)
        _camera(scene, (DOOR.x + 6.5, DOOR.y + 5.0, 1.0), (DOOR.x, DOOR.y, 1.2), 24, f0, f1, 0.3)
