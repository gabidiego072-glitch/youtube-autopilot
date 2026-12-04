"""'¿Qué pasaría si las calles fueran RÍOS?' (Dec 4, the owner: "no quiero que se repitan los vídeos": an idea that has
never been on either channel). ONE morning, ONE ride, each part caused by the last:

  you open the door: your street is a river -> the cars float away -> you jump into a rubber ring -> you float down
  the street -> your neighbours row past in their bathtubs -> someone fishes from a window -> the crossing is a
  lake -> the current speeds up -> the whole city is water... and tomorrow, will it be lava?

params: stage (one of STAGES). The street and the city are the ramp video's (ramp.py), with a new story and new
shots; built from render_engines/custom/parts.py.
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

SEED = 1403
STAGES = ("hook", "door", "cars", "ring", "float", "bath", "fish", "cross", "fast", "city")
WATER_Z = 0.7
COLS = ["#d63a2f", "#2f7fd6", "#2ecc71", "#ecf0f1", "#8e44ad", "#34495e", "#f6c21a"]


def _water() -> None:
    """Water over every street, up to the doors."""
    m = P.mat("street_water", "#2a7fb8", rough=0.08)
    P._mesh_object("river_main", [(m, [((0, 0, 0), (1600, 24, WATER_Z))])])
    P._mesh_object("river_cross", [(m, [((R.CROSS_X, 0, 0.002), (24, 1600, WATER_Z))])])
    foam = P.mat("foam", "#e8f4fb", rough=0.6)
    rng = random.Random(SEED)
    bits = [((rng.uniform(-300, 320), rng.uniform(-10, 10), WATER_Z), (rng.uniform(1.5, 4), 0.25, 0.02))
            for _ in range(260)]  # fmt: skip
    P._mesh_object("foam", [(foam, bits)])


def _ring(name: str = "ring"):
    """A red and white rubber ring. Returns it (its centre at the water line)."""
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.38, major_segments=32, minor_segments=12)
    ring = bpy.context.object
    ring.name = name
    ring.data.materials.append(P.mat("ring_red", "#e5322d", rough=0.35))
    for p in ring.data.polygons:
        p.use_smooth = True
    return ring


def _rider(x: float, y: float, f0: int, f1: int, dx: float, bob: float = 0.12):
    """You in a rubber ring, waist-deep, drifting `dx` metres along the street."""
    ring = _ring()
    you = _hero((x, y, WATER_Z - 0.9), -math.pi / 2, f0)
    for i in range(9):
        t = i / 8
        f = f0 + round((f1 - f0) * t)
        p = (x + dx * t, y + 0.5 * math.sin(i), WATER_Z + bob * math.sin(i * 1.7))
        key(ring, "location", f, p)
        key(ring, "rotation_euler", f, (0.05 * math.sin(i), 0.05 * math.cos(i), 0.2 * t))
        key(you.root, "location", f, (p[0], p[1], p[2] - 0.9))
    for sd in ("L", "R"):
        you.arms[sd].rotation_euler = (0, math.radians(70 if sd == "L" else -70), 0)  # arms on the ring
    return ring, you


def _floating_cars(rng: random.Random, f0: int, f1: int, drift: float, x0: float = -60, x1: float = 100) -> None:
    for i, x in enumerate(range(int(x0), int(x1), 9)):
        lane = 2.8 if i % 2 else -2.8
        car = P.car(f"car{i}", (x, lane, WATER_Z - 0.35), rng.uniform(-0.6, 0.6), "sedan" if i % 3 else "taxi",
                    COLS[i % len(COLS)])  # fmt: skip
        yaw = car.rotation_euler.z
        for k in range(5):
            t = k / 4
            f = f0 + round((f1 - f0) * t)
            key(car, "location", f, (x + drift * t, lane + math.sin(k + i), WATER_Z - 0.35 + 0.1 * math.sin(k * 2 + i)))
            key(car, "rotation_euler", f, (0.06 * math.sin(k + i), 0.05 * math.cos(k), yaw + 0.3 * t))


def _bathtub(name: str, at, f0: int, f1: int, dx: float):
    shell = (P.mat("tub", "#f4f6f8", rough=0.2), [((0, 0, -0.4), (2.6, 1.3, 0.9))])
    inside = (P.mat("tub_in", "#cfe3ef", rough=0.2), [((0, 0, 0.45), (2.3, 1.0, 0.06))])
    tub = P._mesh_object(name, [shell, inside])
    rower = _hero((0, 0, 0), -math.pi / 2, f0)
    rower.root.parent = tub
    rower.root.location = (0, 0, -0.6)
    key(tub, "location", f0, tuple(at))
    key(tub, "location", f1, tuple(Vector(at) + Vector((dx, 0, 0))))
    for k, f in enumerate(range(f0, f1, 12)):  # rowing
        for sd in ("L", "R"):
            key(rower.arms[sd], "rotation_euler", f, (math.radians(60 if k % 2 else 10), 0, 0))
    return tub


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "float")
    stage = stage if stage in STAGES else "float"
    f0, f1 = ctx.frame_start, ctx.frame_end
    rng = random.Random(SEED)

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    B._sky(scene, "mid")
    R._streets()
    R._city(random.Random(R.SEED))
    R._house()
    _water()
    H = R.HOUSE  # your house, its door on the street side (y = H.y + 6)

    if stage == "door":  # you open the door: your street is a river
        you = _hero((H.x, H.y + 6.6, WATER_Z), math.pi, f0)  # on your doorstep, just above the water
        you.look_at(f0, (H.x - 20, 0, 0))
        you.raise_arm(at(0.4), at(0.5), "R", hold=50)
        _floating_cars(rng, f0, f1, 6, H.x - 30, H.x + 30)
        _camera(scene, (H.x + 6, 4.0, 2.4), (H.x - 1, H.y + 6, 1.6), 22, f0, f1, 0.04)
    elif stage == "cars":  # the cars float away
        _floating_cars(rng, f0, f1, 18)
        _camera(scene, (-80, 0.0, 6), (0, 0, 0), 24, f0, f1, 0.06)
    elif stage == "ring":  # you jump into a rubber ring
        ring = _ring()
        key(ring, "location", f0, (H.x, H.y + 9.5, WATER_Z))
        you = _hero((H.x, H.y + 6.6, WATER_Z), math.pi, f0)
        go = at(0.3)
        key(you.root, "location", go, (H.x, H.y + 6.6, WATER_Z))
        key(you.root, "location", go + 8, (H.x, H.y + 8.2, WATER_Z + 1.8))
        key(you.root, "location", go + 16, (H.x, H.y + 9.5, WATER_Z - 0.9))
        you.raise_arm(go, go + 6, "R", hold=60)
        you.raise_arm(go, go + 6, "L", hold=60)
        _camera(scene, (H.x + 9, 3.0, 2.2), (H.x, H.y + 8, 1.2), 22, f0, f1, 0.04)
    elif stage in ("float", "hook"):  # you float down the street
        x0 = 30.0 if stage == "float" else 60.0
        ring, you = _rider(x0, -1.0, f0, f1, 7.0)
        _floating_cars(rng, f0, f1, 6, x0 - 20, x0 + 40)
        if stage == "float":
            _camera(scene, (6, -3.5, 2.2), (-2, 0, 0.8), 22, f0, f1, follow=ring)
        else:  # from just above the water, low and close
            _camera(scene, (-4.5, 2.5, 0.9), (2, 0, 1.4), 18, f0, f1, follow=ring)
    elif stage == "bath":  # your neighbours row past in their bathtubs
        for i in range(3):
            _bathtub(f"tub{i}", (40 + 9 * i, -3 + 3 * (i % 2), WATER_Z + 0.1), f0, f1, 8)
        _camera(scene, (78, -6, 2.0), (48, 0, 1.0), 22, f0, f1, 0.04)
    elif stage == "fish":  # someone fishes from a first-floor window
        x, y = 60.0, -11.6
        p = _hero((x, y, 4.2), 0.0, f0)
        rod = P._mesh_object("rod", [(P.mat("rod", "#6b4a2e"), [((0, 0, 0), (0.08, 0.08, 4.0))])])
        rod.location, rod.rotation_euler = (x, y + 0.8, 5.4), (math.radians(-55), 0, 0)
        line = P._mesh_object("fishing_line", [(P.mat("line_w", "#f2f2f2"), [((0, 0, 0), (0.03, 0.03, 6.0))])])
        line.location = (x, y + 4.2, WATER_Z)
        p.raise_arm(f0, f0 + 4, "R", hold=120)
        P._mesh_object("sill", [(P.mat("sill", "#c9c3b8"), [((x, y - 0.4, 3.8), (3.0, 1.2, 0.4))])])
        _camera(scene, (x + 9, 0.0, 3.0), (x, y + 1.5, 4.2), 22, f0, f1, 0.04)
    elif stage == "cross":  # the crossing is a lake
        ring, you = _rider(R.CROSS_X - 14, 0.0, f0, f1, 10.0)
        for i in range(4):
            _bathtub(f"tub{i}", (R.CROSS_X + 6 - 4 * i, -14 + 9 * i, WATER_Z + 0.1), f0, f1, 3)
        _camera(scene, (R.CROSS_X - 22, -9, 12), (R.CROSS_X, 2, 0), 22, f0, f1, 0.05)
    elif stage == "fast":  # the current speeds up
        ring, you = _rider(150, 1.0, f0, f1, 40.0, bob=0.3)
        _camera(scene, (8, -3.0, 2.4), (-4, 0, 0.6), 20, f0, f1, follow=ring)
    elif stage == "city":  # the whole city is water... and tomorrow?
        ring, you = _rider(200, 0.0, f0, f1, 10.0)
        _camera(scene, (120, -40, 70), (230, 0, 0), 22, f0, f1, 0.05)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
