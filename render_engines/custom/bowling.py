"""'¿Qué pasaría si una bola de bolos GIGANTE cayera en tu calle?' (Dec 2, the owner: "no quiero que se repitan los
vídeos": an idea that has never been on either channel). ONE street, ONE ball, ONE roll, each part caused by the last:

  a giant bowling ball falls from the sky -> it lands in your street -> it starts to roll -> the cars fly like pins
  -> it passes right behind you -> through the crossing -> at the end of the street: ten giant pins -> STRIKE ->
  so... who threw it?

params: stage (one of STAGES). The street and the city are the ramp video's (ramp.py), with a new story and new
shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import balloons as B
from render_engines.custom import parts as P
from render_engines.custom import ramp as R
from render_engines.custom.ramp import _camera, _hero

SEED = 1203
STAGES = ("hook", "sky", "land", "roll", "cars", "you", "cross", "pins", "strike", "who")
BALL_R = 4.0
LAND_X = -60.0
PINS_X = 250.0  # the head pin
PIN_H = 14.0
COLS = ["#d63a2f", "#2f7fd6", "#2ecc71", "#ecf0f1", "#8e44ad", "#34495e", "#f6c21a"]


def _ball():
    """A glossy dark-blue bowling ball with three finger holes. Returns its root (roll it about y)."""
    root = P._empty("bowl")
    mesh = P.ball_mesh("bowl_mesh", BALL_R, 1.0, subdivisions=4)
    body = P.instance("bowl_body", mesh, P.mat("bowl", "#1b2a6b", rough=0.15), (0, 0, 0), 1.0)
    body.data.polygons.foreach_set("use_smooth", [True] * len(body.data.polygons))
    body.parent = root
    holes = P.mat("bowl_hole", "#050505", rough=1.0)
    for k, (a, b) in enumerate(((0.35, 0.0), (0.55, 0.25), (0.55, -0.25))):
        h = P._mesh_object(f"bowl_hole{k}", [(holes, [((0, 0, -0.2), (0.7, 0.7, 0.4))])])
        h.parent = root
        d = Vector((math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b))).normalized()
        h.location = tuple(d * (BALL_R - 0.05))
        h.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return root


def _roll(root, f0: int, f1: int, x0: float, x1: float, y: float = 0.0, ease: float = 1.0) -> None:
    for i in range(11):
        t = i / 10
        x = x0 + (x1 - x0) * t**ease
        f = f0 + round((f1 - f0) * t)
        key(root, "location", f, (x, y, BALL_R))
        key(root, "rotation_euler", f, (0, (x - LAND_X) / BALL_R, 0))


def _pin_mesh():
    """A bowling pin turned on a lathe: a profile spun round the z axis."""
    prof = [(0.0, 0.0), (1.55, 0.0), (2.15, 2.6), (2.25, 4.2), (1.7, 6.6), (0.95, 8.6), (0.9, 9.6), (1.2, 11.4),
            (1.15, 12.6), (0.75, 13.6), (0.0, PIN_H)]  # fmt: skip
    bm = bmesh.new()
    seg = 20
    rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z))
                      for k in range(seg)])  # fmt: skip
    for a, b in zip(rings, rings[1:], strict=False):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    mesh = bpy.data.meshes.new("pin")
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.materials.append(P.mat("pin_white", "#f6f4ef", rough=0.3))
    return mesh


def _pins(hit: int | None, fps: int) -> list:
    """Ten giant pins in a triangle at the end of the street, the head pin toward the ball. On `hit` they fly."""
    mesh = _pin_mesh()
    red = P.mat("pin_red", "#d32f2f", rough=0.4)
    rng = random.Random(SEED + 9)
    pins = []
    for row in range(4):
        for k in range(row + 1):
            x, y = PINS_X + row * 7.5, (k - row / 2) * 8.6
            pin = bpy.data.objects.new(f"pin{len(pins)}", mesh)
            bpy.context.scene.collection.objects.link(pin)
            pin.location = (x, y, 0)
            for z in (9.0, 9.9):
                band = P._mesh_object(f"band{len(pins)}_{z}", [(red, [((0, 0, z), (2.0, 2.0, 0.45))])])
                band.parent = pin
            if hit is not None:
                go = hit + int(row * 2.5)
                out = Vector((x - PINS_X + 6, y * 1.6 + rng.uniform(-4, 4), 0)).normalized()
                key(pin, "location", go, (x, y, 0))
                key(pin, "rotation_euler", go, (0, 0, 0))
                for s in range(1, 6):
                    t = s / 5 * 1.4
                    p = Vector((x, y, 0)) + out * (28 * t) + Vector((0, 0, max(0.0, 22 * t - 4.9 * 3 * t * t)))
                    key(pin, "location", go + int(t * fps), tuple(p))
                    key(pin, "rotation_euler", go + int(t * fps),
                        (rng.uniform(1, 3) * t, rng.uniform(1, 3) * t, rng.uniform(-1, 1) * t))  # fmt: skip
            pins.append(pin)
    return pins


def _street_cars(f0: int, f1: int, hit_x: tuple, fps: int, rng: random.Random) -> None:
    """Parked and stopped cars along the street; those the ball reaches between f0 and f1 fly off like pins."""
    x0, x1 = hit_x
    for i, x in enumerate(range(-40, 240, 11)):
        lane = 2.6 if i % 2 else -2.6
        car = P.car(
            f"car{i}", (x + rng.uniform(-2, 2), lane, 0), 0.0, "sedan" if i % 3 else "taxi", COLS[i % len(COLS)]
        )
        if x0 <= x <= x1:
            hit = f0 + int((f1 - f0) * (x - x0) / max(1.0, x1 - x0))
            side = 1 if lane > 0 else -1
            start = Vector(car.location)
            key(car, "location", hit, tuple(start))
            key(car, "rotation_euler", hit, (0, 0, 0))
            for s in range(1, 6):
                t = s / 5 * 1.2
                p = start + Vector((14 * t, side * 16 * t, max(0.0, 16 * t - 4.9 * 2 * t * t)))
                key(car, "location", hit + int(t * fps), tuple(p))
                key(car, "rotation_euler", hit + int(t * fps), (side * 4 * t, 2 * t, side * 3 * t))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "roll")
    stage = stage if stage in STAGES else "roll"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = scene.render.fps or 24
    rng = random.Random(SEED)

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    B._sky(scene, "mid")
    R._streets()
    R._city(random.Random(R.SEED))
    R._house()
    ball = _ball()
    speed = 34.0  # metres a second once it rolls
    dur = (f1 - f0) / fps

    if stage == "sky":  # a giant bowling ball, falling out of the sky
        key(ball, "location", f0, (LAND_X, 0, 160))
        key(ball, "location", f1, (LAND_X, 0, 60))
        key(ball, "rotation_euler", f1, (0.4, 0.6, 0))
        you = _hero((LAND_X - 30, -8.5, 0.18), -math.pi / 2, f0)
        you.look_at(f0, (LAND_X, 0, 100))
        you.raise_arm(at(0.3), at(0.4), "R", hold=60)
        _camera(scene, (LAND_X - 38, -6.0, 1.6), (LAND_X, 0, 70), 20, f0, f1, 0.03)

    elif stage == "land":  # BOOM, in the middle of the street
        hit = at(0.3)
        key(ball, "location", f0, (LAND_X, 0, 60))
        key(ball, "location", hit, (LAND_X, 0, BALL_R))
        key(ball, "location", hit + 6, (LAND_X, 0, BALL_R + 1.2))
        key(ball, "location", hit + 12, (LAND_X, 0, BALL_R))
        P.landing("crater", (LAND_X, 0, 0), hit, fps, size=10.0, seed=SEED)
        cam = _camera(scene, (LAND_X - 30, -6.5, 2.0), (LAND_X, 0, 5), 22, f0, f1, 0.04)
        P.shake(cam, hit, fps, strength=0.3)

    elif stage == "roll":  # ...and it starts to roll down the street
        _roll(ball, f0, f1, LAND_X, LAND_X + 0.5 * speed * dur, ease=2.0)
        _camera(scene, (LAND_X + 40, 5.5, 1.4), (LAND_X, 0, 4), 24, f0, f1, 0.02)

    elif stage in ("cars", "hook"):  # the cars fly off like pins
        a, b = (0.0, speed * dur) if stage == "cars" else (40.0, 40.0 + speed * dur)
        _roll(ball, f0, f1, a, b)
        _street_cars(f0, f1, (a + BALL_R, b + BALL_R), fps, rng)
        if stage == "cars":
            _camera(scene, (-10, 4.0, 1.5), (12, 0, 3), 22, f0, f1, follow=ball)
        else:
            _camera(scene, (16, -6.0, -2.4), (0, 0, 0), 18, f0, f1, follow=ball)

    elif stage == "you":  # it passes right behind you
        _roll(ball, f0, f1, 70.0, 70.0 + speed * dur)
        you = _hero((110, -8.5, 0.18), 0.0, f0)
        you.walk(f0, at(0.6), (110, -8.5), (110, -12.0), fps)
        you.cover(at(0.55), f1)
        _camera(scene, (104, -11.5, 1.7), (110, -6.0, 2.6), 22, f0, f1, 0.03)

    elif stage == "cross":  # straight through the crossing, from high above
        _roll(ball, f0, f1, R.CROSS_X - 45, R.CROSS_X - 45 + speed * dur)
        for i in range(6):  # cross traffic stops just in time
            y = (16 + 8 * (i // 2)) * (1 if i % 2 else -1)
            P.car(f"x{i}", (R.CROSS_X + (2.6 if y < 0 else -2.6), y, 0), math.pi / 2 if y < 0 else -math.pi / 2,
                  "sedan", COLS[i % len(COLS)])  # fmt: skip
        _camera(scene, (R.CROSS_X - 26, -30, 34), (R.CROSS_X, 0, 0), 24, f0, f1, 0.05)

    elif stage == "pins":  # at the end of the street: ten giant pins
        _pins(None, fps)
        _roll(ball, f0, f1, PINS_X - 150, PINS_X - 150 + speed * dur)
        _camera(scene, (PINS_X - 30, -7.0, 2.0), (PINS_X + 8, 0, 9), 22, f0, f1, 0.05)

    elif stage == "strike":  # STRIKE
        hit = at(0.35)
        _pins(hit, fps)
        _roll(ball, f0, f1, PINS_X - 34 * (hit - f0) / fps - BALL_R, PINS_X + 34 * (f1 - hit) / fps * 0.7)
        cam = _camera(scene, (PINS_X - 40, 9.0, 4.0), (PINS_X + 10, 0, 6), 22, f0, f1, 0.04)
        P.shake(cam, hit, fps, strength=0.25)

    elif stage == "who":  # so... who threw it?
        pins = _pins(None, fps)
        for pin in pins:  # lying all over the street
            pin.location = (PINS_X + rng.uniform(-10, 60), rng.uniform(-9, 9), 2.0)
            pin.rotation_euler = (math.pi / 2, 0, rng.uniform(0, 6.3))
        ball.location = (PINS_X + 70, 3, BALL_R)
        you = _hero((PINS_X - 26, -6.5, 0.18), -math.pi / 2, f0)
        you.look_at(f0, (LAND_X, 0, 200))
        you.raise_arm(at(0.4), at(0.5), "R", hold=50)
        _camera(scene, (PINS_X - 34, -9.5, 1.5), (PINS_X - 10, 0, 16), 20, f0, f1, 0.05)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
