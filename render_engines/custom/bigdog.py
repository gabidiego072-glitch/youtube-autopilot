"""'¿Qué pasaría si tu perro fuera del tamaño de un EDIFICIO?' (Dec 5, for Dec 6; the owner: "no quiero que se repitan
los vídeos": an idea that has never been on either channel). ONE dog, ONE day, each part caused by the last:

  your dog on the pavement -> it grows, and grows, as tall as the buildings -> it looks down at you, tongue out ->
  it walks down the street, the cars drive between its legs -> it chases a yellow van like a ball -> you ride on its
  head over the roofs -> it sits in the middle of the crossing and the whole city stops -> it lies down for a nap...
  and tomorrow, your cat?

params: stage (one of STAGES). The street and the city are the ramp video's (ramp.py), with a new story and new
shots; the dog is built here from soft shapes (render_engines/custom/parts.py).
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

SEED = 613
STAGES = ("hook", "small", "grow", "look", "walk", "chase", "ride", "sit", "nap", "city")
SMALL = 0.045  # your dog, normal size
LEG = 10.0  # hip to paw, at full size
HIPS = ((8.0, 4.0), (8.0, -4.0), (-8.0, 4.0), (-8.0, -4.0))  # front-left, front-right, back-left, back-right


def _dog(name: str = "dog"):
    """A golden dog of soft shapes, nose along +x, its origin on the ground under the middle of its body.
    Returns (root, head, tail, legs)."""
    root = P._empty(name)
    blob = P.ball_mesh("dog_blob", 1.0, 1.0, subdivisions=3)
    fur, light = P.mat("dog_fur", "#d9a05b", rough=0.9), P.mat("dog_light", "#f1d6a8", rough=0.9)
    dark, black = P.mat("dog_ear", "#8a5a2b", rough=0.9), P.mat("dog_nose", "#1b1b1b", rough=0.3)

    def part(n, mat, loc, size, parent, rot=(0, 0, 0)):
        o = P.instance(f"{name}_{n}", blob, mat, loc, size, parent=parent)
        o.rotation_euler = rot
        return o

    part("body", fur, (0, 0, 13), (13, 6, 6), root)
    part("belly", light, (1, 0, 11.2), (10, 5.2, 4.6), root)
    part("chest", light, (9, 0, 14), (6, 5.5, 6.5), root)
    part("neck", fur, (12.5, 0, 18), (4.5, 4, 5.5), root, (0, -0.5, 0))
    head = P._empty(f"{name}_head")
    head.parent = root
    head.location = (16, 0, 22)
    part("skull", fur, (0, 0, 0), (5.5, 4.8, 4.8), head)
    part("snout", light, (5, 0, -1.5), (3.6, 2.6, 2.2), head)
    part("nose", black, (8.4, 0, -0.8), (1.0, 1.2, 0.9), head)
    part("tongue", P.mat("dog_tongue", "#e8627a", rough=0.5), (6.2, 0, -3.4), (1.7, 1.1, 0.4), head)
    for s in (1, -1):
        part(f"eye{s}", black, (3.6, s * 2.5, 1.3), (0.75, 0.75, 0.85), head)
        part(f"ear{s}", dark, (-0.6, s * 4.6, 0.2), (1.6, 1.0, 4.4), head, (s * 0.25, 0, 0))
    tail = P._empty(f"{name}_tail")
    tail.parent = root
    tail.location = (-12.5, 0, 16)
    part("tail", fur, (-3, 0, 2.2), (4.5, 1.3, 1.3), tail, (0, -0.6, 0))
    legs = []
    for i, (x, y) in enumerate(HIPS):
        hip = P._empty(f"{name}_hip{i}")
        hip.parent = root
        hip.location = (x, y, LEG)
        part(f"leg{i}", fur, (0, 0, -5), (1.9, 1.9, 5.5), hip)
        part(f"paw{i}", light, (0.8, 0, -LEG + 0.8), (2.5, 2.0, 1.0), hip)
        legs.append(hip)
    return root, head, tail, legs


def _wag(tail, f0: int, f1: int, every: int = 6, amp: float = 0.6) -> None:
    for k, f in enumerate(range(f0, f1 + 1, every)):
        key(tail, "rotation_euler", f, (0, 0, amp * (1 if k % 2 else -1)))


def _walk(root, legs, f0: int, f1: int, start, yaw: float, fps: int, stride: float = 9.0, period: float = 0.6):
    """Trot from `start` along `yaw`: diagonal legs together, a little bounce on every step."""
    T = max(6, round(fps * period))
    d = Vector((math.cos(yaw), math.sin(yaw), 0))
    for k in range((f1 - f0) // T + 2):
        f = f0 + k * T
        p = Vector((start[0], start[1], 0.0)) + d * stride * k
        key(root, "location", f, tuple(p))
        key(root, "location", f + T // 2, tuple(p + d * stride * 0.5 + Vector((0, 0, 0.6))))
        key(root, "rotation_euler", f, (0, 0, yaw))
        for i, hip in enumerate(legs):
            fwd = (k % 2 == 0) == (i in (0, 3))
            key(hip, "rotation_euler", f, (0, -0.45 if fwd else 0.45, 0))


def _cars(x0: float, f0: int, f1: int, n: int = 5, distance: float = 60.0) -> None:
    cols = ["#d63a2f", "#ecf0f1", "#2f7fd6", "#f6c21a", "#2ecc71"]
    for i in range(n):
        c = P.car(f"dc{i}", (x0 + 12 * i, 0, 0), math.pi, "taxi" if i == 2 else "sedan", cols[i % len(cols)])
        P.drive(c, f0, f1, distance)


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "walk")
    stage = stage if stage in STAGES else "walk"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = scene.render.fps or 24

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    B._sky(scene, "mid")
    R._streets()
    R._city(random.Random(R.SEED))
    R._house()
    H = R.HOUSE
    dog, head, tail, legs = _dog()
    _wag(tail, f0, f1)

    if stage == "small":  # your dog, on the pavement in front of your house
        dog.location = (H.x + 1.5, -8.6, 0.18)
        # It already starts: two jolts bigger in the second half, so the shot after the hook is never still.
        jolts = ((f0, SMALL), (at(0.45), SMALL), (at(0.55), 0.07), (at(0.62), 0.062), (at(0.78), 0.095), (f1, 0.09))
        for f, sc in jolts:
            key(dog, "scale", f, (sc,) * 3)
        you = _hero((H.x - 0.8, -9.4, 0.18), 0.0, f0)
        you.look_at(f0, (H.x + 1.5, -8.6, 0.5))
        you.look_at(at(0.6), (H.x + 1.5, -8.6, 2.0))
        _camera(scene, (H.x + 4.5, -5.2, 0.9), (H.x + 0.6, -8.8, 0.7), 22, f0, f1, 0.25)
    elif stage == "grow":  # it grows, and grows, as tall as the buildings
        dog.location = (H.x + 4, 0, 0)
        for f, s in ((f0, SMALL), (at(0.15), SMALL), (at(0.5), 0.4), (at(0.85), 1.0), (at(0.9), 1.05), (f1, 1.0)):
            key(dog, "scale", f, (s, s, s))
        you = _hero((H.x - 2, -9.4, 0.18), 0.0, f0)
        you.look_at(at(0.4), (H.x + 4, 0, 20))
        you.cover(at(0.55), f1)
        _camera(scene, (H.x - 34, -7, 1.6), (H.x + 4, 0, 14), 18, f0, f1, 0.0)
    elif stage == "look":  # it looks down at you, tongue out
        dog.location = (H.x - 14, 0, 0)
        key(head, "rotation_euler", f0, (0, 0.2, 0))
        key(head, "rotation_euler", at(0.5), (0, 0.55, 0.15))
        key(head, "rotation_euler", f1, (0, 0.5, -0.1))
        you = _hero((H.x + 2, -7.0, 0.18), math.pi * 0.85, f0)
        you.look_at(f0, (H.x, 0, 22))
        you.wave(at(0.4), f1, "R")
        _camera(scene, (H.x + 6, -9.5, 1.2), (H.x, 0, 16), 16, f0, f1, 0.03)
    elif stage in ("walk", "hook"):  # down the street; the cars drive between its legs
        x0 = 20.0 if stage == "walk" else 90.0
        _walk(dog, legs, f0, f1, (x0, 0), 0.0, fps)
        _cars(x0 + 46, f0, f1)
        if stage == "walk":
            _camera(scene, (x0 + 50, -8, 1.2), (x0 + 16, 0, 10), 16, f0, f1, 0.03)
        else:  # right in its way: it trots straight at you
            _camera(scene, (x0 + 60, -2.5, 1.6), (x0 + 20, 0, 16), 18, f0, f1, 0.03)
    elif stage == "chase":  # it chases a yellow van like a ball
        x0 = 40.0
        van = P.car("van", (x0 + 30, -2.6, 0), 0.0, "van", "#f6c21a")
        P.drive(van, f0, f1, 90.0)
        _walk(dog, legs, f0, f1, (x0, 0), 0.0, fps, stride=14.0, period=0.42)
        key(head, "rotation_euler", f0, (0, 0.25, 0))
        _camera(scene, (-30, -8, 4), (10, 0, 12), 20, f0, f1, follow=dog)
    elif stage == "ride":  # you ride on its head over the roofs
        x0 = 120.0
        _walk(dog, legs, f0, f1, (x0, 0), 0.0, fps, stride=8.0, period=0.7)
        you = _hero((0, 0, 0), -math.pi / 2, f0)
        you.root.parent = head
        you.root.location = (-1.0, 0, 4.4)
        you.raise_arm(at(0.2), at(0.3), "R", hold=60)
        _camera(scene, (-10, -9, 29), (14, 0, 22), 20, f0, f1, follow=dog)
    elif stage == "sit":  # it sits in the middle of the crossing; the whole city stops
        X = R.CROSS_X
        dog.location = (X, 0, 0)
        key(dog, "rotation_euler", f0, (0, 0, 0))
        key(dog, "rotation_euler", at(0.4), (0, -0.45, 0))  # the back drops, the chest stays up
        key(dog, "location", at(0.4), (X, 0, -3.0))
        for i, hip in enumerate(legs):
            key(hip, "rotation_euler", f0, (0, 0, 0))
            key(hip, "rotation_euler", at(0.4), (0, 1.3 if i >= 2 else 0.45, 0))
        for i, (x, y, yaw) in enumerate(((X - 30, -2.6, 0), (X + 30, 2.6, math.pi), (X - 2.6, -30, math.pi / 2),
                                         (X + 2.6, 30, -math.pi / 2), (X - 40, 2.6, 0))):  # fmt: skip
            P.car(f"stop{i}", (x, y, 0), yaw, "sedan", ["#d63a2f", "#ecf0f1", "#2f7fd6", "#f6c21a", "#2ecc71"][i])
        for i in range(4):
            p = _hero((X - 14 + 4 * i, -11, 0.18), math.pi / 2, f0)
            p.look_at(f0, (X, 0, 18))
        _camera(scene, (X - 5, -44, 3), (X, 0, 12), 20, f0, f1, 0.03)
    elif stage in ("nap", "city"):  # it lies down for a nap... and tomorrow, your cat?
        x0 = 200.0
        dog.location = (x0, 0, -4.2)
        for i, hip in enumerate(legs):  # legs stretched out, front forward, back behind
            hip.rotation_euler = (0, -1.4 if i < 2 else 1.4, 0)
        head.rotation_euler = (0, 0.35, 0)
        for s in (1, -1):  # eyes closed
            eye = bpy.data.objects.get(f"dog_eye{s}")
            if eye is not None:
                eye.scale.z = 0.12
        key(dog, "scale", f0, (1, 1, 1))
        for k, f in enumerate(range(f0, f1 + 1, int(fps * 1.2))):  # it breathes
            key(dog, "scale", f, (1, 1, 1.03 if k % 2 else 1.0))
        if stage == "nap":
            you = _hero((x0 + 26, -5, 0.18), math.pi, f0)
            you.look_at(f0, (x0 + 16, 0, 10))
            _camera(scene, (x0 + 44, -7, 1.6), (x0 + 6, 0, 6), 20, f0, f1, 0.04)
        else:  # high over the city: a dog asleep across the whole street
            _camera(scene, (x0 - 60, -6, 70), (x0, 0, 2), 24, f0, f1, 0.06)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
