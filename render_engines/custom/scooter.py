"""'¿Qué pasaría si tu patinete no tuviera FRENOS?' (Dec 1, the owner: "no quiero que se repitan los vídeos": an idea
that has never been on either channel). ONE hill, ONE scooter, ONE ride, each part caused by the last:

  you live on top of a hill -> one little push -> faster and faster -> the hill gets steeper and you take off -> through
  the park -> across the road -> a wooden pier like a ramp -> over the river -> SPLASH. And the school is on the other
  side.

params: stage (one of STAGES). The town, the hill and the river are the zipline video's world (zipline.py), with a new
story and new shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import zipline as Z
from render_engines.custom.ramp import _camera, _hero

SEED = 112
STAGES = ("hook", "top", "push", "hill", "steep", "park", "road", "pier", "fly", "splash")
HILL_R, HILL_H, HILL_BASE = 80.0, 60 * 0.36, Z.HILL_TOP - 60 * 0.36  # the zipline hill: a flattened sphere
PIER = (372.0, 396.0, 2.4)  # a wooden pier that rises toward the river: x0, x1, height at its end
SPLASH = Vector((438.0, 0.0, -0.1))
DECK = 0.16  # the top of the deck above the ground


def ground(x: float) -> float:
    """The height of the ground under the scooter's line (y = 0)."""
    if abs(x) < HILL_R - 0.5:
        return max(0.0, HILL_BASE + HILL_H * math.sqrt(1 - (x / HILL_R) ** 2))
    if PIER[0] <= x <= PIER[1]:
        return PIER[2] * (x - PIER[0]) / (PIER[1] - PIER[0])
    return 0.0


def _scooter(name: str = "scooter"):
    """A kick scooter with you standing on it, both hands on the bar. Returns (root, you)."""
    root = P._empty(name)
    metal, grip = P.mat("sc_metal", "#00acc1", 0.35, metal=0.5), P.mat("sc_grip", "#222222", 0.7)
    P._mesh_object(
        f"{name}_body",
        [
            (metal, [((0, 0, 0.1), (0.95, 0.2, 0.06)), ((0.5, 0, 0.1), (0.06, 0.06, 0.95))]),
            (grip, [((0.5, 0, 1.05), (0.06, 0.6, 0.06))]),
            (P.mat("sc_wheel", "#f6c21a", 0.5), [((x, 0, 0), (0.2, 0.08, 0.2)) for x in (-0.42, 0.5)]),
        ],
    ).parent = root
    you = _hero((0, 0, 0), -math.pi / 2, 1)  # facing +x, the way you ride
    you.root.parent = root
    you.root.location = (-0.15, 0, DECK)
    for side in ("L", "R"):
        you.arms[side].rotation_euler = (math.radians(62), 0, 0)  # hands forward on the bar
    you.legs["R"].rotation_euler = (math.radians(-18), 0, 0)  # back foot ready to push
    return root, you


def _ride(root, f0: int, f1: int, x0: float, x1: float, ease: float = 1.0, n: int = 12, lift=None) -> None:
    """Along the ground from x0 to x1 (t**ease: >1 speeds up), nose following the slope."""
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t**ease
        z = ground(x) + (lift(t) if lift else 0.0)
        slope = (ground(x + 0.6) - ground(x - 0.6)) / 1.2
        f = f0 + round((f1 - f0) * t)
        key(root, "location", f, (x, 0.0, z))
        key(root, "rotation_euler", f, (0.0, -math.atan(slope), 0.0))


def _pier() -> None:
    """A wooden pier as one sloped deck (no steps), with posts down into the ground."""
    x0, x1, h = PIER
    verts = [(x0, -2, 0), (x1, -2, 0), (x1, 2, 0), (x0, 2, 0), (x1, -2, h), (x1, 2, h)]
    mesh = bpy.data.meshes.new("pier")
    mesh.from_pydata(verts, [], [(0, 3, 2, 1), (0, 1, 4), (3, 5, 2), (1, 2, 5, 4), (0, 4, 5, 3)])
    mesh.materials.append(P.mat("pier_wood", "#a0764b", 0.8))
    obj = bpy.data.objects.new("pier", mesh)
    bpy.context.scene.collection.objects.link(obj)
    gaps = [((x, 0, ground(x) + 0.01), (0.08, 4.0, 0.03)) for x in range(int(x0) + 1, int(x1), 1)]  # plank lines
    rails = [
        ((x, s * 2.0, 0), (0.25, 0.25, ground(x) + 0.9)) for x in range(int(x0) + 4, int(x1) + 1, 4) for s in (1, -1)
    ]
    P._mesh_object("pier_lines", [(P.mat("pier_gap", "#6b4a2e", 0.8), gaps + rails)])


def _splash(at: Vector, frame: int, fps: int, n: int = 22) -> None:
    rng = random.Random(SEED + 5)
    water = P._soft("splash", "#d6eefc")
    for i in range(n):
        a = i / n * 2 * math.pi
        p = P._sphere(f"sp{i}", 0.3, water, tuple(at))
        p.visible_shadow = False
        P._appear(p, frame)
        key(p, "location", frame, tuple(at + Vector((math.cos(a) * 1.2, math.sin(a) * 1.0, 0.5))))
        key(p, "location", frame + int(fps * 0.6),
            tuple(at + Vector((math.cos(a) * 3.0, math.sin(a) * 2.4, rng.uniform(2.0, 3.5)))))  # fmt: skip
        key(p, "scale", frame, (0.35, 0.35, 0.35))
        key(p, "scale", frame + int(fps * 0.6), (0.6, 0.6, 0.6))
        key(p, "scale", frame + int(fps * 1.1), (0.001, 0.001, 0.001))


def _cars(f0: int, f1: int) -> None:
    """Traffic timed so that a car passes just behind you (from -y) and one just in front (from +y)."""
    cols = ["#d63a2f", "#2f7fd6", "#2ecc71", "#ecf0f1", "#8e44ad", "#f6c21a"]
    for i in range(8):
        lane = 3.0 if i % 2 else -3.0
        k = i // 2
        y = (-15.5 - 14 * k) if lane > 0 else (17.0 + 14 * k)
        c = P.car(f"car{i}", (Z.ROAD_X + lane, y, 0), math.pi / 2 if lane > 0 else -math.pi / 2,
                  "sedan" if i % 3 else "taxi", cols[i % 6])  # fmt: skip
        P.drive(c, f0, f1, 22)


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "top")
    stage = stage if stage in STAGES else "top"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = scene.render.fps or 24

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    Z._sky(scene)
    Z._town(random.Random(Z.SEED))
    Z._hill()
    Z._house()
    Z._school()
    _pier()
    root, you = _scooter()

    def jump(t: float) -> float:  # off the end of the pier and down into the river
        return 9.0 * t * (1 - t) * 4 * 0.55 - (PIER[2] + 0.4) * t * t

    if stage == "top":  # on top of your hill, the whole town below
        _ride(root, f0, f1, 7.0, 7.0, n=1)
        you.look_at(at(0.2), (300, 0, 0))
        _camera(scene, (2.8, -4.2, 1.9), (-0.5, 0, 0.9), 22, f0, f1, follow=root)

    elif stage == "push":  # one little push...
        key(you.legs["R"], "rotation_euler", f0, (math.radians(-18), 0, 0))
        for k, f in enumerate(range(f0 + 6, at(0.55), 8)):
            key(you.legs["R"], "rotation_euler", f, (math.radians(-35 if k % 2 else 10), 0, 0))
        key(you.legs["R"], "rotation_euler", at(0.6), (math.radians(-10), 0, 0))
        _ride(root, f0, f1, 7.0, 15.0, ease=1.8)
        _camera(scene, (1.5, -4.0, 0.9), (-0.5, 0, 0.9), 24, f0, f1, follow=root)

    elif stage == "hill":  # faster and faster, down the hill
        _ride(root, f0, f1, 16.0, 58.0, ease=1.4)
        _camera(scene, (-4.5, -2.0, 1.6), (6, 0, -1.0), 20, f0, f1, follow=root)
        P.shake(scene.camera, f0 + 2, fps, strength=0.05, seconds=float(f1 - f0) / fps)

    elif stage == "steep":  # the hill gets steeper... and you take off
        edge = 77.0

        def hop(t: float) -> float:
            return 0.0 if t < 0.5 else 3.5 * math.sin((t - 0.5) / 0.5 * math.pi) * (1 - (t - 0.5))

        _ride(root, f0, f1, 60.0, 96.0, ease=1.1, n=16, lift=hop)
        for i in range(3):  # the grass at the bottom
            p = _hero((edge + 18 + 6 * i, 9 + 2 * i, 0.18), math.pi, f0)
            p.look_at(f0, (edge, 0, 4))
        _camera(scene, (3.0, -4.5, 1.4), (-0.5, 0, 0.4), 20, f0, f1, follow=root)

    elif stage == "park":  # through the park, between the trees
        _ride(root, f0, f1, 112.0, 196.0, ease=1.0)
        for i, x in enumerate((140, 158, 176)):  # people on the path jump out of the way
            s = 1 if i % 2 else -1
            p = _hero((x, 3.2 * s, 0.18), math.pi / 2 if s < 0 else -math.pi / 2, f0)
            hit = f0 + int((f1 - f0) * (x - 112) / 84)
            p.cover(max(f0, hit - 10), hit + 30)
        _camera(scene, (-5.0, -2.2, 1.7), (8, 0, 0.6), 20, f0, f1, follow=root)

    elif stage == "road":  # across the road, between the cars
        _ride(root, f0, f1, 296.0, 344.0)
        _cars(f0, f1)
        _camera(scene, (-4.0, 6.0, 4.8), (2, -4, 0.0), 18, f0, f1, follow=root)

    elif stage == "pier":  # a wooden pier that rises like a ramp, the river behind it
        _ride(root, f0, f1, 352.0, 395.0, ease=1.0)
        _camera(scene, (-6.0, -3.0, 1.8), (8, 0, 1.2), 22, f0, f1, follow=root)

    elif stage in ("fly", "hook"):  # over the river
        if stage == "fly":
            _ride(root, f0, f1, PIER[1], PIER[1] + 30, n=12, lift=lambda t: PIER[2] + jump(t * 0.75))
            _camera(scene, (-2.2, -3.0, 1.6), (0.5, 0, 0.6), 20, f0, f1, follow=root)
        else:
            _ride(root, f0, f1, PIER[1] + 6, PIER[1] + 24, n=12, lift=lambda t: PIER[2] + jump(0.2 + t * 0.4))
            _camera(scene, (2.2, -2.4, 1.3), (-0.3, 0, 0.8), 18, f0, f1, follow=root)
        for side in ("L", "R"):
            key(you.arms[side], "rotation_euler", f0, (math.radians(62), 0, 0))
            key(you.arms[side], "rotation_euler", f0 + 8, (math.radians(150), 0, math.radians(20)))

    elif stage == "splash":  # SPLASH. And the school is on the other side.
        hit = at(0.3)
        key(root, "location", f0, tuple(SPLASH + Vector((-8, 0, 5))))
        key(root, "rotation_euler", f0, (0, 0.5, 0))
        key(root, "location", hit, tuple(SPLASH + Vector((0, 0, -0.9))))
        key(root, "location", f1, tuple(SPLASH + Vector((0.5, 0, -0.75))))
        key(root, "rotation_euler", hit, (0, 0.1, 0))
        _splash(SPLASH, hit, fps)
        for side in ("L", "R"):
            key(you.arms[side], "rotation_euler", hit + 10, (math.radians(150), 0, math.radians(20)))
        cam = _camera(scene, (SPLASH.x - 4.2, SPLASH.y - 3.2, 1.3), (SPLASH.x, 0, 0.7), 22, f0, f1, 0.04)
        P.shake(cam, hit, fps, strength=0.2)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
    bpy.context.view_layer.update()
