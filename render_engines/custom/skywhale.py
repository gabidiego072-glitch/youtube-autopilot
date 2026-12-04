"""'What if a GIANT whale swam through the sky?' (Dec 4, the owner: "no quiero que se repitan los vídeos": an idea that
has never been on either channel). ONE whale, ONE afternoon, each part caused by the last:

  a huge shadow slides over your street -> you look up: a whale, swimming in the air -> it passes just over your
  roof -> its tail swishes over you -> it blows: it rains on the whole street -> it lowers its head and you climb on
  -> up through the clouds -> it drops you by the lake with a giant splash -> and tomorrow... it brings its family.

params: stage (one of STAGES). The neighbourhood, the sky and the lake are the balloon video's (balloons.py), with a
new story and new shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key
from render_engines.custom import balloons as B
from render_engines.custom import parts as P
from render_engines.custom.ramp import _camera, _hero

SEED = 1404
STAGES = ("hook", "shadow", "look", "house", "tail", "spray", "climb", "clouds", "lake", "family")
LEN = 60.0  # the whale, nose to tail


def _whale(name: str = "whale", scale: float = 1.0, f0: int = 1, f1: int = 100):
    """A blue whale built from soft shapes: body, pale belly, flippers, eyes and a tail that beats up and down.
    Nose along +x. Returns its root."""
    root = P._empty(name)
    skin, belly = P.mat("whale_skin", "#3d5a7a", rough=0.5), P.mat("whale_belly", "#d8dee6", rough=0.6)
    blob = P.ball_mesh("whale_blob", 1.0, 1.0, subdivisions=3)
    s = LEN / 60.0 * scale

    def part(n, mat, loc, size, rot=(0, 0, 0), parent=root):
        o = P.instance(f"{name}_{n}", blob, mat, (0, 0, 0), 1.0, parent=parent)
        o.location, o.scale, o.rotation_euler = tuple(v * s for v in loc), tuple(v * s for v in size), rot
        return o

    part("body", skin, (0, 0, 0), (30, 8.5, 7.5))
    part("belly", belly, (4, 0, -2.6), (25, 7.0, 5.2))
    part("head", skin, (17, 0, 0.4), (12, 7.6, 6.4))
    for sd in (1, -1):
        part(f"fin{sd}", skin, (8, sd * 9, -3.5), (7, 2.2, 0.6), (sd * 0.4, 0.2, sd * -0.5))
        part(f"eye{sd}", P.mat("whale_eye", "#0b0b0b", rough=0.2), (21, sd * 6.6, -0.6), (0.7, 0.7, 0.7))
    tail = P._empty(f"{name}_tail")
    tail.parent = root
    tail.location = (-26 * s, 0, 0)
    part("stock", skin, (-6, 0, 0), (9, 3.2, 3.0), parent=tail)
    for sd in (1, -1):
        part(f"fluke{sd}", skin, (-13, sd * 4.5, 0), (5, 6, 0.7), (0, 0, sd * 0.5), parent=tail)
    fps = bpy.context.scene.render.fps or 24
    for k, f in enumerate(range(f0, f1 + 1, max(1, fps // 2))):  # the tail beats, slow and heavy
        key(tail, "rotation_euler", f, (0, 0.28 * (1 if k % 2 else -1), 0))
    return root


def _swim(root, f0: int, f1: int, a, b, roll: float = 0.05) -> None:
    a, b = Vector(a), Vector(b)
    d = b - a
    yaw = math.atan2(d.y, d.x)
    pitch = -math.atan2(d.z, max(0.1, d.xy.length))
    for i in range(7):
        t = i / 6
        f = f0 + round((f1 - f0) * t)
        p = a.lerp(b, t) + Vector((0, 0, 1.2 * math.sin(i * 1.1)))
        key(root, "location", f, tuple(p))
        key(root, "rotation_euler", f, (roll * math.sin(i * 0.9), pitch, yaw))


def _spray(at: Vector, f0: int, fps: int, rng: random.Random, count: int = 60) -> None:
    """The blow: a fountain of water drops from the blowhole that falls back as rain."""
    water = P.mat("spray", "#d6ecfa", rough=0.1)
    drop = P.ball_mesh("drop", 0.35, 1.6, subdivisions=1)
    for k in range(count):
        o = P.instance(f"drop{k}", drop, water, tuple(at), 1.0)
        go = f0 + rng.randint(0, fps)
        v = Vector((rng.uniform(-4, 4), rng.uniform(-4, 4), rng.uniform(16, 26)))
        key(o, "location", go - 1, tuple(at + Vector((0, 0, -50))))  # hidden inside the whale until it blows
        for s in range(6):
            t = s * 0.5
            key(o, "location", go + round(t * fps), tuple(at + v * t + Vector((0, 0, -4.9 * t * t))))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "look")
    stage = stage if stage in STAGES else "look"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = scene.render.fps or 24
    rng = random.Random(SEED)

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    B._sky(scene, "high" if stage == "clouds" else "low")
    B._ground(random.Random(B.SEED))
    B._house()
    S = B.STREET_Y
    whale = _whale(f0=f0, f1=f1)

    if stage == "shadow":  # a huge shadow slides over your street
        _swim(whale, f0, f1, (-90, 10, 55), (40, 10, 55))
        for i in range(3):
            p = _hero((-6 + 6 * i, S + 3.5, 0.18), 0.0, f0)
            p.look_at(at(0.5), (0, S, 50))
        _camera(scene, (24, S - 2.0, 2.0), (-10, S + 2, 2.5), 22, f0, f1, 0.04)
    elif stage in ("look", "hook"):  # you look up: a whale, swimming in the air
        _swim(whale, f0, f1, (-40, 0, 40), (30, 4, 42))
        you = _hero((10, S - 4.0, 0.18), math.pi, f0)
        you.look_at(f0, (0, 0, 40))
        if stage == "look":
            _camera(scene, (16, S - 9.0, 1.2), (0, 2, 36), 18, f0, f1, 0.03)
        else:  # right under its belly, very close
            _camera(scene, (-6, -14, -22), (6, 0, 0), 16, f0, f1, follow=whale)
    elif stage == "house":  # it passes just over your roof
        _swim(whale, f0, f1, (-60, -4, 26), (50, -2, 24))
        you = _hero((2, B.D / 2 + 2.2, 0.18), 0.0, f0)
        you.look_at(f0, (0, 0, 25))
        you.raise_arm(at(0.4), at(0.5), "R", hold=50)
        _camera(scene, (22, S + 6, 3.0), (0, 0, 14), 20, f0, f1, 0.04)
    elif stage == "tail":  # its tail swishes over you
        _swim(whale, f0, f1, (40, S, 16), (90, S - 2, 18))
        for i in range(3):
            p = _hero((40 + 4 * i, S + 4.5, 0.18), math.pi / 2, f0)
            p.cover(at(0.3), f1)
        _camera(scene, (30, S - 3, 1.6), (48, S + 2, 12), 20, f0, f1, 0.03)
    elif stage == "spray":  # it blows: it rains on the whole street
        whale.location = (10, S - 30, 34)
        whale.rotation_euler = (0, 0, 0.3)
        _spray(whale.location + Vector((14, 4, 8)), at(0.15), fps, rng)
        for i in range(4):
            p = _hero((-8 + 5 * i, S + 4.0, 0.18), math.pi, f0)
            p.cover(at(0.45), f1)
        _camera(scene, (-2, S + 12, 3.0), (10, S - 20, 24), 20, f0, f1, 0.04)
    elif stage in ("climb", "clouds"):  # you ride on its back, up through the clouds
        rider = build_character("you", {"body": "#f07c22", "accent": "#1f2a44", "hair": "#2b1a10"}, (0, 0, 0),
                                hat=False)  # fmt: skip
        rider.root.parent = whale
        rider.root.location = (8, 0, 7.6)
        rider.root.rotation_euler = (0, 0, -math.pi / 2)
        for sd in ("L", "R"):
            rider.arms[sd].rotation_euler = (math.radians(160), 0, 0)
        if stage == "climb":
            _swim(whale, f0, f1, (-20, -30, 22), (40, -30, 40))
            _camera(scene, (14, -26, 4), (6, 0, 6), 22, f0, f1, follow=whale)
        else:
            _swim(whale, f0, f1, (100, -60, 170), (200, -40, 210))
            P.clouds("cl", (150, -50), 260, 22, 160, 230, seed=SEED)
            _camera(scene, (-30, -22, 14), (8, 0, 4), 22, f0, f1, follow=whale)
    elif stage == "lake":  # it drops you by the lake... with a giant splash
        L = B.LAKE
        hit = at(0.45)
        _swim(whale, f0, hit, L + Vector((-80, -10, 40)), L + Vector((0, 0, -2)))
        key(whale, "location", f1, tuple(L + Vector((20, 0, -20))))
        P.landing("splash", (L.x, L.y, 0), hit, fps, size=18.0, seed=SEED, ground="#d6ecfa")
        you = _hero((L.x - 40, L.y - 44, 0.18), math.pi / 2, f0)
        you.look_at(f0, tuple(L))
        you.raise_arm(hit, hit + 6, "R", hold=60)
        cam = _camera(scene, (L.x - 48, L.y - 58, 4.0), (L.x - 4, L.y, 8), 22, f0, f1, 0.04)
        P.shake(cam, hit, fps, strength=0.3)
    elif stage == "family":  # and tomorrow... it brings its family
        for k, (pos, sc) in enumerate((((-30, -10, 60), 1.0), ((10, 20, 72), 0.7), ((-60, 30, 80), 0.5))):
            w = whale if k == 0 else _whale(f"whale{k}", sc, f0, f1)
            w.scale = (sc, sc, sc) if k == 0 else (1, 1, 1)
            _swim(w, f0, f1, pos, (pos[0] + 40, pos[1] + 6, pos[2] + 4))
        you = _hero((6, S - 4.0, 0.18), math.pi, f0)
        you.look_at(f0, (-20, 10, 60))
        _camera(scene, (18, S - 2, 1.4), (-10, 6, 52), 18, f0, f1, 0.03)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
