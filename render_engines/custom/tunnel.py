"""'What if you dug a hole straight through the Earth?' (Dec 2, the owner: "no quiero que se repitan los vídeos": an
idea that has never been on either channel). ONE hole, ONE fall, each part caused by the last:

  you dig in your backyard -> straight down, all the way through -> you jump in -> the crust rushes past -> the
  mantle glows -> the core: weightless at 8 km a second -> you slow down -> you pop out on a beach on the other side
  of the world, 42 minutes later -> and you fall back in. Forever.

params: stage (one of STAGES). The backyard is the balloon video's neighbourhood (balloons.py), the beach the doors
video's (doors.py); the tunnel is new. Built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import balloons as B
from render_engines.custom import doors as DR
from render_engines.custom import parts as P
from render_engines.custom.ramp import _camera, _hero

SEED = 1202
STAGES = ("hook", "yard", "deep", "jump", "crust", "mantle", "core", "slow", "pop", "back")
HOLE = Vector((0.0, -15.0, 0.0))  # in your backyard, behind the balloon video's house
R = 1.6  # the hole's radius
TUBE = Vector((0.0, 0.0, -3000.0))  # the tunnel is built far below everything, one section per stage
LAYERS = {  # wall colours (two bands for the sense of speed), glow, and the light in the tunnel
    "crust": ("#7a5a3c", "#5c4330", 0.0, "#ffe2b8"),
    "mantle": ("#c2410c", "#7c2d12", 0.9, "#ff9a4a"),
    "core": ("#f59e0b", "#a1460a", 1.0, "#fff0b0"),
    "slow": ("#4b5a6b", "#323d4a", 0.0, "#d8e6ff"),
}


def _hole(at: Vector, radius: float = R, rim: str = "#6b4a2e") -> None:
    """A round black hole in the ground with a ring of dug-out earth around it."""
    P._mesh_object(
        f"hole_{at.x:.0f}",
        [(P.mat("hole_dark", "#050505", rough=1.0), [((at.x, at.y, -0.02), (2 * radius, 2 * radius, 0.06))])],
    )
    dirt = P.mat("dirt", rim, rough=1.0)
    rng = random.Random(SEED)
    lumps = []
    for k in range(16):
        a = k / 16 * 2 * math.pi
        r = radius + rng.uniform(0.4, 1.4)
        lumps.append(
            (
                (at.x + math.cos(a) * r, at.y + math.sin(a) * r, 0),
                (rng.uniform(0.8, 1.4),) * 2 + (rng.uniform(0.3, 0.6),),
            )
        )
    P._mesh_object(f"dirt_{at.x:.0f}", [(dirt, lumps)])


def _tube(layer: str, length: float = 900.0) -> None:
    """A section of the tunnel at TUBE: rings of rock in two tones, rough bumps, and a light that rides with you."""
    a, b, glow, light_c = LAYERS[layer]
    ma = P.mat(f"rock_{layer}_a", a, rough=0.9, emit=glow)
    mb = P.mat(f"rock_{layer}_b", b, rough=0.9, emit=glow * 0.6)
    rng = random.Random(SEED + len(layer))
    n = 12  # wall panels around the ring
    rings = {0: [], 1: []}
    for k in range(int(length / 3)):
        z = TUBE.z + length / 2 - 3 * k
        for j in range(n):
            ang = j / n * 2 * math.pi
            rr = R + 0.25 + rng.uniform(0, 0.35)
            cx, cy = TUBE.x + math.cos(ang) * rr, TUBE.y + math.sin(ang) * rr
            rings[(k + j // 3) % 2].append(((cx, cy, z), (0.9 + rng.uniform(0, 0.3), 0.9 + rng.uniform(0, 0.3), 3.0)))
    P._mesh_object(f"tube_{layer}", [(ma, rings[0]), (mb, rings[1])])
    if not glow:
        lamp = bpy.data.objects.new("tube_light", bpy.data.lights.new("tube_light", "POINT"))
        lamp.data.energy, lamp.data.color = 900, tuple(int(light_c[i : i + 2], 16) / 255 for i in (1, 3, 5))
        bpy.context.scene.collection.objects.link(lamp)
        return


def _faller(f0: int, f1: int, z0: float, z1: float, spin: float = 1.0):
    """You, falling feet first, arms up, turning slowly, from z0 to z1 in the tube."""
    you = _hero((TUBE.x, TUBE.y, z0), 0.0, f0)
    for side in ("L", "R"):
        you.arms[side].rotation_euler = (math.radians(160), 0, math.radians(25 if side == "R" else -25))
    you.legs["L"].rotation_euler = (math.radians(20), 0, 0)
    you.legs["R"].rotation_euler = (math.radians(-15), 0, 0)
    for i in range(9):
        t = i / 8
        f = f0 + round((f1 - f0) * t)
        key(you.root, "location", f, (TUBE.x, TUBE.y, z0 + (z1 - z0) * t))
        key(you.root, "rotation_euler", f, (0.12 * math.sin(i), 0.1 * math.cos(i), spin * t * 1.5))
    return you


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "yard")
    stage = stage if stage in STAGES else "yard"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    if stage in ("yard", "deep", "jump"):  # your backyard
        B._sky(scene, "low")
        B._ground(random.Random(B.SEED))
        B._house()
        _hole(HOLE)
        spade = P.mat("spade", "#9aa3ad", metal=0.6)
        if stage == "yard":  # you start digging
            you = _hero(HOLE + Vector((2.6, 0.4, 0.18)), math.pi / 2, f0)
            for k, f in enumerate(range(f0, f1, 10)):  # digging: arms down and up
                for side in ("L", "R"):
                    key(you.arms[side], "rotation_euler", f, (math.radians(70 if k % 2 else 20), 0, 0))
            tool = P._mesh_object(
                "shovel", [(spade, [((0, 0, 0), (0.08, 0.08, 1.4)), ((0, 0, -0.2), (0.5, 0.1, 0.5))])]
            )
            tool.location = HOLE + Vector((1.6, 0.4, 0.6))
            tool.rotation_euler = (0, 0.5, 0)
            _camera(scene, (HOLE.x + 7, HOLE.y - 6, 3.0), (HOLE.x + 1, HOLE.y, 0.6), 24, f0, f1, 0.06)
        elif stage == "deep":  # all the way down: from above, a perfect black circle
            you = _hero(HOLE + Vector((2.4, 0, 0.18)), math.pi / 2, f0)
            you.look_at(f0, tuple(HOLE))
            _camera(scene, (HOLE.x + 0.5, HOLE.y - 2.5, 11.0), (HOLE.x + 0.6, HOLE.y, 0), 22, f0, f1, 0.2)
        else:  # you jump in
            you = _hero(HOLE + Vector((2.6, 0, 0.18)), math.pi / 2, f0)
            go = at(0.3)
            key(you.root, "location", f0, tuple(HOLE + Vector((2.6, 0, 0.18))))
            key(you.root, "location", go, tuple(HOLE + Vector((2.6, 0, 0.18))))
            key(you.root, "location", go + 8, tuple(HOLE + Vector((1.0, 0, 1.6))))
            key(you.root, "location", go + 16, tuple(HOLE + Vector((0, 0, 0.0))))
            key(you.root, "location", f1, tuple(HOLE + Vector((0, 0, -9.0))))
            you.raise_arm(go, go + 6, "R", hold=60)
            you.raise_arm(go, go + 6, "L", hold=60)
            _camera(scene, (HOLE.x + 6, HOLE.y - 7, 2.4), (HOLE.x + 0.5, HOLE.y, 0.4), 22, f0, f1, 0.05)

    elif stage in ("crust", "mantle", "core", "slow", "hook"):  # inside the Earth
        layer = "mantle" if stage == "hook" else stage
        scene.world = scene.world or bpy.data.worlds.new("tn_world")
        scene.world.use_nodes = True
        scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
        _tube(layer)
        drop = {"crust": 300, "mantle": 420, "core": 520, "slow": 140, "hook": 420}[stage]
        you = _faller(f0, f1, TUBE.z + 220, TUBE.z + 220 - drop, spin=1.0 if stage != "slow" else 0.3)
        lamp = bpy.data.objects.get("tube_light")
        if lamp is not None:
            lamp.parent = you.root
            lamp.location = (0, 0, 3.0)
        if stage == "core":  # weightless at the centre: you float, spread out
            for side in ("L", "R"):
                you.legs[side].rotation_euler = (math.radians(25 if side == "L" else -25), 0, 0)
        if stage in ("hook", "mantle"):
            _camera(scene, (0.4, -1.0, -3.2), (0, 0, 1.0), 16, f0, f1, follow=you.root)  # below you, looking up
        elif stage == "slow":
            _camera(scene, (0.6, -1.1, 3.4), (0, 0, 0.6), 18, f0, f1, follow=you.root)  # above you, looking down
        else:
            _camera(scene, (0.3, -1.2, 3.6), (0, 0, 0.4), 16, f0, f1, follow=you.root)

    elif stage in ("pop", "back"):  # the other side of the world: a beach
        o = DR.SETS["beach"]
        DR._beach(o, random.Random(SEED))
        spot = o + Vector((3.0, 2.0, 0))
        _hole(spot, rim="#c9a35e")
        you = _hero(spot, math.pi, f0)
        for side in ("L", "R"):
            you.arms[side].rotation_euler = (math.radians(160), 0, 0)
        if stage == "pop":  # out of the sand, up to the top... and it stops there
            top = at(0.55)
            key(you.root, "location", f0, tuple(spot + Vector((0, 0, -6))))
            key(you.root, "location", top, tuple(spot + Vector((0, 0, 2.2))))
            key(you.root, "location", f1, tuple(spot + Vector((0, 0, 2.0))))
            for i in range(2):
                p = _hero(o + Vector((-4 + 2 * i, -3.5, 0)), math.pi / 2, f0)
                p.look_at(f0, tuple(spot))
                p.raise_arm(at(0.5), at(0.6), "R", hold=40)
        else:  # ...and you fall back in
            fall = at(0.4)
            key(you.root, "location", f0, tuple(spot + Vector((0, 0, 2.0))))
            key(you.root, "location", fall, tuple(spot + Vector((0, 0, 1.6))))
            key(you.root, "location", f1, tuple(spot + Vector((0, 0, -12))))
            you.look_at(f0, (o.x, o.y - 30, 0))
        _camera(scene, (spot.x + 4, spot.y + 8, 2.4), (spot.x, spot.y - 2, 1.6), 24, f0, f1, 0.05)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
