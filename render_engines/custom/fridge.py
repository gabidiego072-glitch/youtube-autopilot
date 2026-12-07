"""'¿Qué pasaría si tu NEVERA lo congelara TODO?' (Dec 7: an everyday thing at home with a visible physical change,
like the house on wheels, the channel's best video; an idea that has never been on either channel). ONE fridge,
ONE big freeze, each part caused by the last:
  you open the fridge and the cold pours out -> your house freezes, icicles grow -> the ice runs down the street ->
  the cars slide on it -> you skate down the middle of the road -> the whole traffic jam frozen -> it snows on the
  city -> the neighbours build a giant snowman -> you close the fridge and it all melts... and now you know.
params: stage (one of STAGES). The street, the city and your house are the ramp video's (ramp.py), with a new story
and new shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import balloons as B
from render_engines.custom import parts as P
from render_engines.custom import ramp as R
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "open", "house", "street", "cars", "skate", "jam", "snow", "snowman", "again")
FRIDGE = Vector((R.HOUSE.x, -8.6, 0.18))  # on the pavement in front of your house, its door facing the street
ICE_Z = 0.2  # the ice sheet lies just over the pavement


def _ice_mat():
    return P.mat("fr_ice", "#b9e2fb", rough=0.04)


def _snow_mat():
    return P.mat("fr_snow", "#f7fbff", rough=0.9)


def _fridge(open_from: int | None, open_to: int | None, close: tuple | None = None):
    """A tall white fridge; its door swings open on its left hinge. Returns the door."""
    white, grey = P.mat("fr_white", "#eef1f4", rough=0.35), P.mat("fr_grey", "#9aa3ab", rough=0.4, metal=0.6)
    inside = P.mat("fr_inside", "#dff3ff", rough=0.5, emit=0.6)
    P._mesh_object(
        "fridge",
        [
            (
                white,
                [
                    ((FRIDGE.x, FRIDGE.y - 0.4, FRIDGE.z), (1.0, 0.1, 2.1)),
                    ((FRIDGE.x - 0.47, FRIDGE.y, FRIDGE.z), (0.06, 0.8, 2.1)),
                    ((FRIDGE.x + 0.47, FRIDGE.y, FRIDGE.z), (0.06, 0.8, 2.1)),
                    ((FRIDGE.x, FRIDGE.y, FRIDGE.z + 2.05), (1.0, 0.8, 0.06)),
                    ((FRIDGE.x, FRIDGE.y, FRIDGE.z), (1.0, 0.8, 0.06)),
                ],
            ),
            (inside, [((FRIDGE.x, FRIDGE.y - 0.3, FRIDGE.z + 0.06), (0.86, 0.04, 1.98))]),
        ],
    )
    hinge = P._empty("fr_hinge", (FRIDGE.x - 0.5, FRIDGE.y + 0.42, FRIDGE.z))
    door = P._mesh_object(
        "fr_door", [(white, [((0.5, 0.03, 0.0), (1.0, 0.08, 2.1))]), (grey, [((0.88, 0.1, 0.9), (0.05, 0.06, 0.6))])]
    )
    door.parent = hinge
    if open_from is None:
        key(hinge, "rotation_euler", 1, (0, 0, 1.9))  # wide open
    else:
        key(hinge, "rotation_euler", open_from, (0, 0, 0.25))  # already ajar: the cold is coming out
        key(hinge, "rotation_euler", open_to, (0, 0, 1.9))
    if close:
        key(hinge, "rotation_euler", close[0], (0, 0, 1.9))
        key(hinge, "rotation_euler", close[1], (0, 0, 0))
    return door


def _mist(f0: int, f1: int, n: int = 14, seed: int = 0) -> None:
    """White puffs of cold air rolling out of the fridge along the ground."""
    rng = random.Random(seed)
    me = P.ball_mesh("fr_puff", 1.0, 0.6, 2)
    m = P.mat("fr_mist", "#ffffff", rough=1.0, emit=0.3)
    for i in range(n):
        a = rng.uniform(math.pi * 0.15, math.pi * 0.85)  # out of the door, towards the street
        start = f0 + int((f1 - f0) * rng.uniform(0, 0.5))
        p = P.instance(f"fr_puff{i}", me, m, FRIDGE + Vector((0, 0.6, 0.6)), 0.2)
        d = rng.uniform(4, 9)
        key(p, "location", f0, tuple(FRIDGE + Vector((0, 0.6, 0.6))))
        key(p, "scale", f0, (0.01, 0.01, 0.01))
        key(p, "scale", start, (0.3, 0.3, 0.3))
        key(p, "location", start, tuple(FRIDGE + Vector((0, 0.6, 0.6))))
        key(p, "location", f1, tuple(FRIDGE + Vector((d * math.cos(a), d * math.sin(a), 0.4))))
        key(p, "scale", f1, (rng.uniform(0.6, 1.0),) * 3)


def _ice_disc(f0: int, f1: int, r0: float, r1: float):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.0, depth=0.04, location=(FRIDGE.x, FRIDGE.y + 0.5, ICE_Z))
    disc = bpy.context.object
    disc.name = "fr_ice_disc"
    disc.data.materials.append(_ice_mat())
    key(disc, "scale", f0, (r0, r0, 1))
    key(disc, "scale", f1, (r1, r1, 1))
    return disc


def _ice_street(x0: float, f0: int, f1: int, l0: float, l1: float):
    """A sheet of ice over the street, growing along +x from x0."""
    sheet = P._mesh_object("fr_ice_street", [(_ice_mat(), [((0.5, 0, 0), (1.0, 22, 0.04))])])
    sheet.location = (x0, 0, ICE_Z)
    key(sheet, "scale", f0, (l0, 1, 1))
    key(sheet, "scale", f1, (l1, 1, 1))
    return sheet


def _icicles(name: str, x0: float, x1: float, y: float, z: float, f0: int, f1: int, seed: int = 0) -> None:
    rng = random.Random(seed)
    m = _ice_mat()
    for i, x in enumerate([x0 + k * (x1 - x0) / 11 for k in range(12)]):
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.18, radius2=0.0, depth=1.0, location=(x, y, z))
        c = bpy.context.object
        c.name = f"{name}{i}"
        c.rotation_euler = (math.pi, 0, 0)  # pointing down
        c.data.materials.append(m)
        ln = rng.uniform(0.6, 1.6)
        key(c, "scale", f0, (1, 1, 0.02))
        key(c, "scale", f0 + int((f1 - f0) * rng.uniform(0.2, 0.6)), (1, 1, 0.02))
        key(c, "scale", f1, (1, 1, ln))
        c.location.z = z - 0.0


def _snow_caps(cars) -> None:
    """A layer of snow on each car's roof and bonnet."""
    snow = _snow_mat()
    for c in cars:
        cap = P._mesh_object(
            f"{c.name}_snow", [(snow, [((0, 0, 1.45), (2.2, 1.6, 0.14)), ((1.5, 0, 0.82), (1.1, 1.7, 0.1))])]
        )
        cap.parent = c


def _flakes(centre, f0: int, f1: int, n: int = 160, spread: float = 30.0, top: float = 26.0, seed: int = 0) -> None:
    rng = random.Random(seed)
    me = P.ball_mesh("fr_flake", 0.22, 1.0, 1)
    m = _snow_mat()
    c = Vector(centre)
    for i in range(n):
        x, y = c.x + rng.uniform(-spread, spread), c.y + rng.uniform(-spread, spread)
        z = rng.uniform(0, top)
        f = P.instance(f"fr_flake{i}", me, m, (x, y, z), 1.0)
        fall = (f1 - f0) / 30 * 2.2  # about 2 metres a second, drifting
        key(f, "location", f0, (x, y, z + fall))
        key(f, "location", f1, (x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), z))
        for fc in f.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def _slide(root, f0: int, f1: int, a, b, spin: float, wobble: float = 0.0) -> None:
    """A car (or you) sliding from a to b on the ice, turning by `spin` radians as it goes."""
    a, b = Vector(a), Vector(b)
    for k in range(9):
        u = k / 8
        f = f0 + round((f1 - f0) * u)
        p = a.lerp(b, u)
        p.y += wobble * math.sin(u * math.pi * 2)
        key(root, "location", f, tuple(p))
        key(root, "rotation_euler", f, (0, 0, spin * u * u))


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

    if stage == "open":  # you open the fridge and the cold pours out: the ice is already spreading
        _fridge(f0, at(0.25))
        _mist(f0, f1, 7)
        _ice_disc(f0, f1, 0.6, 9.0)
        you = _hero((FRIDGE.x + 1.3, FRIDGE.y + 1.4, 0.18), math.pi, f0)
        you.look_at(at(0.3), (FRIDGE.x + 4, FRIDGE.y + 5, 0.2))
        you.raise_arm(at(0.35), at(0.5), "R", hold=40)
        _camera(scene, (FRIDGE.x + 3.8, FRIDGE.y + 5.2, 1.5), (FRIDGE.x - 0.3, FRIDGE.y, 1.2), 26, f0, f1, 0.25)
    elif stage == "house":  # your house freezes: the ice spreads, icicles grow from the roof
        _fridge(None, None)
        _mist(f0, f1, 8, seed=1)
        _ice_disc(f0, f1, 9.0, 26.0)
        _icicles("fr_icicle", R.HOUSE.x - 6, R.HOUSE.x + 6, R.HOUSE.y + 5.2, R.ROOF_Z - 0.2, f0, f1)
        _camera(scene, (R.HOUSE.x + 16, 6.0, 3.0), (R.HOUSE.x, R.HOUSE.y + 3, 4.0), 22, f0, f1, 0.2)
    elif stage == "street":  # the ice runs down the street, faster than you can run
        _fridge(None, None)
        _ice_disc(f0, f0 + 1, 26.0, 26.0)
        _ice_street(R.HOUSE.x, f0, f1, 10.0, 120.0)
        _camera(scene, (R.HOUSE.x + 4, -4.5, 3.5), (R.HOUSE.x + 50, 0.0, 0.0), 22, f0, f1, 0.15)
    elif stage == "cars":  # the cars slide on it
        _ice_street(-100.0, f0, f1, 300.0, 300.0)
        cols = ["#d63a2f", "#2f7fd6", "#f6c21a", "#2ecc71"]
        for i, col in enumerate(cols):
            c = P.car(
                f"fr_car{i}", (40 + 14 * i, 2.6 * (1 if i % 2 else -1), 0.2), 0.0, "taxi" if i == 2 else "sedan", col
            )
            _slide(
                c,
                f0,
                f1,
                (40 + 14 * i, 2.6 * (1 if i % 2 else -1), 0.2),
                (60 + 14 * i, 0.8 * (-1 if i % 2 else 1), 0.2),
                (1.6 + 0.5 * i) * (1 if i % 2 else -1),
            )
        _camera(scene, (35.0, -7.5, 1.4), (62.0, 0.0, 0.6), 22, f0, f1, 0.25)
    elif stage in ("skate", "hook"):  # you skate down the middle of the frozen road
        _ice_street(-100.0, f0, f1, 300.0, 300.0)
        you = _hero((40.0, 0.0, 0.2), -math.pi / 2, f0)
        _slide(you.root, f0, f1, (40.0, 0.0, 0.2), (70.0, 0.0, 0.2), 0.0, wobble=1.2)
        you.set_yaw(f0, -math.pi / 2, turn_frames=0)
        for side in ("L", "R"):
            you.arms[side].rotation_euler = (0, 0, math.radians(70 if side == "L" else -70))  # arms out for balance
        if stage == "hook":
            _camera(scene, (-2.6, -2.6, 0.5), (2.0, 0.0, 0.8), 22, f0, f1, follow=you.root)
        else:
            _camera(scene, (3.0, -3.6, 0.8), (-1.0, 0.0, 0.9), 22, f0, f1, follow=you.root)
    elif stage == "jam":  # the whole traffic jam, frozen solid
        _ice_street(R.JAM_X0 - 20, f0, f1, 200.0, 200.0)
        cars = R._jam(random.Random(R.SEED + 1), f0)
        _snow_caps(cars)
        _icicles("fr_jam_icicle", R.JAM_X0, R.JAM_X0 + 30, -11.5, 4.0, f0, f1, seed=2)
        _camera(scene, (R.JAM_X0 - 6, -6.5, 2.2), (R.JAM_X0 + 20, 0.0, 0.5), 22, f0, f1, 0.3)
    elif stage == "snow":  # it starts to snow on the whole city
        _ice_street(-100.0, f0, f1, 300.0, 300.0)
        _flakes((62.0, -2.0, 0.0), f0, f1, n=260, spread=14.0, top=16.0)
        for i in range(4):
            p = _hero((58 + 3 * i, 1.0 + 1.5 * (i % 2), 0.2), math.pi / 2, f0)
            p.look_at(f0, (55 + 6 * i, 0, 30))
            if i % 2:
                p.raise_arm(at(0.2), at(0.35), "R", hold=50)
        _camera(scene, (60.0, -9.5, 1.4), (63.0, 4.0, 7.0), 22, f0, f1, 0.2)
    elif stage == "snowman":  # the neighbours build a GIANT snowman at the crossing
        _ice_street(-100.0, f0, f1, 300.0, 300.0)
        snow = _snow_mat()
        parts = [(0, 3.2), (5.2, 2.3), (9.0, 1.6)]
        for i, (z, r) in enumerate(parts):
            s = P._sphere(f"fr_snowman{i}", r, snow, (R.CROSS_X, 0.0, z + r))
            key(s, "scale", f0, (1, 1, 1) if i == 0 else (0.01, 0.01, 0.01))  # rolled up, one ball at a time
            key(s, "scale", at(0.15 + 0.25 * i), (0.01, 0.01, 0.01) if i else (1, 1, 1))
            key(s, "scale", at(0.3 + 0.25 * i), (1, 1, 1))
        nose = bpy.ops.mesh.primitive_cone_add(
            vertices=12,
            radius1=0.35,
            radius2=0.0,
            depth=1.6,
            location=(R.CROSS_X, -1.9, 10.6),
            rotation=(math.pi / 2, 0, 0),
        )
        nose = bpy.context.object
        nose.data.materials.append(P.mat("fr_carrot", "#f07c22", rough=0.6))
        key(nose, "scale", at(0.8) - 1, (0.01, 0.01, 0.01))
        key(nose, "scale", at(0.85), (1, 1, 1))
        for i in range(3):
            p = _hero((R.CROSS_X - 6 + 6 * i, -6.0, 0.2), math.pi / 2 if i != 1 else math.pi * 0.6, f0)
            p.raise_arm(at(0.85), at(0.95), "R" if i % 2 else "L", hold=30)
        _camera(scene, (R.CROSS_X - 9, -22.0, 2.0), (R.CROSS_X, 0.0, 6.0), 22, f0, f1, 0.2)
    else:  # "again": you close the fridge... and it all melts
        _fridge(None, None, close=(f0, at(0.3)))
        disc = _ice_disc(f0, f1, 26.0, 0.3)
        key(disc, "scale", at(0.3), (26.0, 26.0, 1))
        you = _hero((FRIDGE.x + 1.3, FRIDGE.y + 1.4, 0.18), math.pi, f0)
        you.raise_arm(at(0.6), at(0.75), "L", hold=40)
        _camera(scene, (FRIDGE.x + 7.0, FRIDGE.y + 8.0, 1.4), (FRIDGE.x, FRIDGE.y + 0.5, 1.1), 24, f0, f1, 0.3)
