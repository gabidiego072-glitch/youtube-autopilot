"""'What if you flew to school on a GIANT paper plane?' (Dec 3, the owner: "no quiero que se repitan los vídeos": an
idea that has never been on either channel). ONE plane, ONE flight, each part caused by the last:

  you fold a giant paper plane on your hill -> you climb on and run off the edge -> it glides over the park ->
  over the road -> low over the river -> a gust throws you up into the clouds -> you dive down to the school ->
  you land on the football pitch -> then you remember... it was your homework.

params: stage (one of STAGES). The hill, the town and the school are the zipline video's (zipline.py), with a new
story and new shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import zipline as Z
from render_engines.custom.ramp import _camera, _hero

SEED = 1304
STAGES = ("hook", "fold", "launch", "park", "road", "river", "gust", "dive", "land", "homework")
LENGTH, SPAN, KEEL = 12.0, 9.0, 1.6
PITCH = Vector((Z.SCHOOL_X + 22, 75.0, 0.0))  # the school's football pitch


def hill_z(x: float, y: float) -> float:
    """The ground height on the hill (a flattened sphere, see zipline._hill); 0 off it."""
    r2 = (x * x + y * y) / 80.0**2
    return max(0.0, Z.HILL_TOP - 21.6 + 21.6 * math.sqrt(max(0.0, 1 - r2)))


def _plane():
    """A giant paper plane (a classic dart): two wings and a keel, nose along +x. Returns its root."""
    v = [(LENGTH / 2, 0, 0), (-LENGTH / 2, 0, 0), (-LENGTH / 2, SPAN / 2, 0.5), (-LENGTH / 2, -SPAN / 2, 0.5),
         (-LENGTH / 2, 0, -KEEL), (LENGTH / 2 - 1.0, 0, -0.25)]  # fmt: skip
    faces = [(0, 2, 1), (0, 1, 3), (5, 1, 4)]
    mesh = bpy.data.meshes.new("paper_plane")
    mesh.from_pydata(v, [], faces)
    mesh.materials.append(P.mat("paper", "#f7f4ea", rough=0.8))
    body = bpy.data.objects.new("paper_plane", mesh)
    bpy.context.scene.collection.objects.link(body)
    lines = P.mat("paper_lines", "#7fa7d9", rough=0.8)
    ruled = []
    for k in range(1, 6):  # the ruled lines of the page, on both wings
        t = k / 6
        x = LENGTH / 2 - LENGTH * t
        w = SPAN / 2 * t
        for s in (1, -1):
            ruled.append(((x - 0.15, s * w * 0.55, 0.5 * t + 0.02), (0.08, w * 0.9, 0.02)))
    P._mesh_object("paper_ruled", [(lines, ruled)]).parent = body
    root = P._empty("plane")
    body.parent = root
    return root


def _rider(plane, name: str = "you"):
    """You, standing on the plane like a surfer, arms out."""
    you = build_character(name, {"body": "#f07c22", "accent": "#1f2a44", "hair": "#2b1a10"}, (0, 0, 0), hat=False)
    you.root.parent = plane
    you.root.location = (-1.6, 0, 0.12)
    you.root.rotation_euler = (0, 0, -math.pi / 2)
    for side, s in (("L", 1), ("R", -1)):
        you.arms[side].rotation_euler = (0, math.radians(80 * s), 0)
        you.legs[side].rotation_euler = (math.radians(12 * s), 0, 0)
    return you


def _glide(plane, f0: int, f1: int, a, b, bank: float = 0.12) -> None:
    """Glide from a to b, nose along the path, rocking gently from wing to wing."""
    a, b = Vector(a), Vector(b)
    d = b - a
    yaw = math.atan2(d.y, d.x)
    pitch = -math.atan2(d.z, max(0.1, d.xy.length))
    for i in range(9):
        t = i / 8
        f = f0 + round((f1 - f0) * t)
        key(plane, "location", f, tuple(a.lerp(b, t)))
        key(plane, "rotation_euler", f, (bank * math.sin(i * 1.1), pitch * 0.7, yaw))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "park")
    stage = stage if stage in STAGES else "park"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = scene.render.fps or 24
    rng = random.Random(Z.SEED)

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    Z._sky(scene)
    Z._town(rng)
    Z._hill()
    Z._house()
    Z._school()
    plane = _plane()
    dur = (f1 - f0) / fps
    speed = 22.0

    if stage == "fold":  # on your hill, you fold the biggest paper plane ever
        spot = Vector((18.0, 9.0, 0))
        spot.z = hill_z(spot.x, spot.y) + KEEL - 0.2
        plane.location = spot
        plane.rotation_euler = (0, 0, 0.3)
        key(plane, "scale", f0, (1, 0.05, 1))  # the wings unfold
        key(plane, "scale", at(0.6), (1, 1, 1))
        you = _hero((spot.x - 2, spot.y - 6.5, hill_z(spot.x - 2, spot.y - 6.5)), math.pi, f0)
        you.look_at(f0, tuple(spot))
        you.raise_arm(at(0.6), at(0.7), "R", hold=40)
        _camera(scene, (spot.x + 8, spot.y - 15, spot.z + 3.5), (spot.x - 1, spot.y, spot.z), 22, f0, f1, 0.05)

    elif stage == "launch":  # you climb on and run off the edge of the hill
        _rider(plane)
        a = Vector((10.0, 0.0, hill_z(10, 0) + KEEL))
        b = Vector((72.0, 0.0, 34.0))
        _glide(plane, at(0.15), f1, a, b, bank=0.05)
        key(plane, "location", f0, tuple(a))
        _camera(scene, (34, -26, 30), (34, 0, 30), 22, f0, f1, 0.04)

    elif stage in ("park", "hook"):  # over the park; people look up
        x0 = 120.0 if stage == "park" else 140.0
        _rider(plane)
        _glide(plane, f0, f1, (x0, 0, 30), (x0 + speed * dur, 0, 27))
        for i in range(5):
            x = x0 + 12 + 14 * i
            p = _hero((x, rng.uniform(-14, 14), 0.18), math.pi / 2, f0)
            p.look_at(f0, (x + 20, 0, 28))
            if i % 2:
                p.raise_arm(at(0.3), at(0.4), "R", hold=40)
        if stage == "park":
            _camera(scene, (-16, -7, 4), (6, 0, -3), 22, f0, f1, follow=plane)
        else:  # from the front, low: you come straight at the camera
            _camera(scene, (16, 3, -2), (0, 0, 0.6), 18, f0, f1, follow=plane)

    elif stage == "road":  # over the road; the traffic stops
        _rider(plane)
        _glide(plane, f0, f1, (Z.ROAD_X - 40, 0, 24), (Z.ROAD_X - 40 + speed * dur, 0, 20))
        cols = ["#d63a2f", "#2f7fd6", "#2ecc71", "#ecf0f1", "#8e44ad", "#f6c21a"]
        for i in range(14):
            lane = 3.0 if i % 2 else -3.0
            P.car(f"car{i}", (Z.ROAD_X + lane, -90 + i * 13, 0), math.pi / 2 if lane > 0 else -math.pi / 2,
                  "sedan" if i % 3 else "taxi", cols[i % 6])  # fmt: skip
        _camera(scene, (-14, -6, 9), (10, 0, -14), 20, f0, f1, follow=plane)

    elif stage == "river":  # low over the river, almost touching the water
        _rider(plane)
        _glide(plane, f0, f1, (Z.RIVER[0] - 10, 0, 6), (Z.RIVER[0] - 10 + speed * dur, 0, 4.5))
        _camera(scene, (-7, -5, 3), (0, 0, 0.3), 24, f0, f1, follow=plane)

    elif stage == "gust":  # a gust throws you up into the clouds
        _rider(plane)
        _glide(plane, f0, f1, (480, 0, 8), (480 + speed * dur, 10, 85), bank=0.25)
        P.clouds("cl", (520, 0), 220, 16, 95, 130, seed=SEED, size=(14, 26))
        _camera(scene, (-14, -10, 10), (8, 4, -20), 20, f0, f1, follow=plane)

    elif stage == "dive":  # you dive down towards the school
        _rider(plane)
        _glide(plane, f0, f1, (Z.SCHOOL_X - 130, 30, 70), (Z.SCHOOL_X - 130 + speed * dur, 40, 40))
        _camera(scene, (-16, -2, 6), (24, 4, -8), 20, f0, f1, follow=plane)

    elif stage == "land":  # and you land right on the football pitch
        _rider(plane)
        touch = at(0.7)
        _glide(plane, f0, touch, PITCH + Vector((-70, -14, 16)), PITCH + Vector((-6, 0, KEEL)), bank=0.05)
        key(plane, "location", f1, tuple(PITCH + Vector((4, 0, KEEL))))
        key(plane, "rotation_euler", f1, (0, 0, 0))
        for i in range(4):  # your classmates
            p = _hero((PITCH.x - 10 + 6 * i, PITCH.y + 12, 0.18), math.pi, f0)
            p.look_at(f0, tuple(PITCH))
            p.raise_arm(at(0.75), at(0.85), "R" if i % 2 else "L", hold=40)
        _camera(scene, (-14, 10, 4), (10, -14, 0), 20, f0, f1, follow=plane)

    elif stage == "homework":  # ...then you remember: it was your homework
        plane.location = PITCH + Vector((4, 0, KEEL))
        you = _hero((PITCH.x + 3, PITCH.y - 6.5, 0.18), 0.0, f0)
        you.look_at(f0, tuple(plane.location))
        you.raise_arm(at(0.4), at(0.5), "R", hold=60)
        you.raise_arm(at(0.45), at(0.55), "L", hold=60)
        _camera(scene, (PITCH.x + 10, PITCH.y - 12, 4), (PITCH.x + 3, PITCH.y - 2, 1.2), 26, f0, f1, 0.06)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
