"""'¿Qué pasaría si agitaras tu BOLA DE NIEVE… y nevara en TODO el planeta?' (Dec 14, for Dec 15: an everyday
object with a planet-scale result, the formula of the channel's best video; an idea never used on either channel).
It travels through the new worlds (worlds.py), each one turning white while the snow falls:
  hook: a giant snow globe in the desert -> you shake it in your room and it starts to SNOW -> the farm -> the beach
  -> even the desert -> the funfair -> the jungle waterfall freezes -> the whole planet turns white -> everyone builds
  snowmen on the beach -> ...but you can shake it again.
params: stage (one of STAGES).
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.core.colors import hex_to_linear
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "shake", "farm", "beach", "desert", "fair", "jungle", "planet", "snowman", "again")
ROOM = (0.0, 0.0, 0.0)
SNOW = "#f4f8ff"
KEEP = ("sea", "lake", "sky", "lamp", "glass", "sg_", "foam", "cloud")


def _whiten(f0: int, f1: int, amount: float = 0.85, water: bool = False) -> None:
    """Snow settles on everything already in the scene: every material fades toward white between f0 and f1
    (the sea, the sky and the globe keep their colours; with `water` the rivers freeze to pale ice)."""
    white = hex_to_linear(SNOW)
    for m in list(bpy.data.materials):
        if not m.use_nodes or any(k in m.name for k in KEEP):
            continue
        if not water and ("river" in m.name or "fall" in m.name):
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if not b:
            continue
        for name in ("Base Color", "Emission Color"):
            inp = b.inputs[name]
            c = list(inp.default_value)
            inp.keyframe_insert("default_value", frame=f0)
            inp.default_value = [c[i] + (white[i] - c[i]) * amount for i in range(3)] + [1.0]
            inp.keyframe_insert("default_value", frame=f1)
        r = b.inputs["Roughness"]
        r.keyframe_insert("default_value", frame=f0)
        r.default_value = 0.85
        r.keyframe_insert("default_value", frame=f1)


def _flakes(name: str, c, half: float, top: float, n: int, size: float, f0: int, f1: int, seed: int = 0):
    """Snow falling: n flakes in a box 2*half wide around c, from the ground up to 1.6*top, sliding down by
    0.6*top during the shot so the air stays full of falling snow."""
    rng = random.Random(seed)
    items = []
    for _ in range(n):
        r = size * rng.uniform(0.6, 1.3)
        items.append((rng.uniform(-half, half), rng.uniform(-half, half), rng.uniform(0, 1.6 * top), r, r, r))
    ob = W.spheres(name, P.mat("sg_flake", "#ffffff", 0.9, emit=1.2), items, 1)
    key(ob, "location", f0, (c[0], c[1], c[2]))
    key(ob, "location", f1, (c[0] + 0.1 * half, c[1], c[2] - 0.6 * top))
    return ob


def _globe(name: str, s: float):
    """A snow globe `s` across: a glass ball on a wooden base with a little house, a pine and snow inside.
    The origin is under its base, so scaling it grows it from the ground."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    r = 0.5 * s
    base = W.cones(
        f"{name}_base",
        P.mat("sg_wood", "#7a4a2a", 0.5),
        [(0, 0, 0, 0.62 * s, 0.5 * s, 0.22 * s), (0, 0, 0.22 * s, 0.5 * s, 0.46 * s, 0.06 * s)],
        32,
    )
    glass = P.mat("sg_glass", "#e8f6ff", 0.03, emit=0.08)
    bsdf = glass.node_tree.nodes["Principled BSDF"]
    for k, v in (("Transmission Weight", 0.95), ("IOR", 1.2), ("Coat Weight", 0.8)):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = v
    ball = W.spheres(f"{name}_glass", glass, [(0, 0, 0.28 * s + r * 0.92, r, r, r)], 3)
    inside = [
        (P.mat("sg_snowbed", "#ffffff", 0.9, emit=0.4), [((0, 0, 0.28 * s), (0.8 * s, 0.8 * s, 0.04 * s))]),
        (P.mat("sg_house", "#d9534f", 0.7), [((-0.1 * s, 0.05 * s, 0.32 * s), (0.22 * s, 0.18 * s, 0.16 * s))]),
        (
            P.mat("sg_roof", "#ffffff", 0.9, emit=0.3),
            [((-0.1 * s, 0.05 * s, 0.48 * s), (0.26 * s, 0.22 * s, 0.04 * s))],
        ),
    ]
    scene_in = P._mesh_object(f"{name}_inside", inside)
    tree = W.cones(
        f"{name}_tree",
        P.mat("sg_pine", "#1f7a4a", 0.8),
        [(0.17 * s, -0.05 * s, 0.32 * s + 0.1 * s * k, 0.12 * s - 0.03 * s * k, 0.0, 0.16 * s) for k in range(3)],
        12,
    )
    rng = random.Random(len(name))
    dots = []
    for _ in range(60):
        a, z, d = rng.uniform(0, 2 * math.pi), rng.uniform(0.34, 1.0), rng.uniform(0.1, 0.8)
        q = 0.012 * s
        dots.append((d * r * math.cos(a), d * r * math.sin(a), 0.28 * s + z * 1.6 * r, q, q, q))
    flakes = W.spheres(f"{name}_snowin", P.mat("sg_flake", "#ffffff", 0.9, emit=1.2), dots, 1)
    for ob in (base, ball, scene_in, tree, flakes):
        ob.parent = root
    return root, flakes


def _snowman(name: str, loc, s: float = 1.0) -> None:
    x, y, z = loc
    body = [(x, y, z + 0.45 * s, 0.5 * s, 0.5 * s, 0.45 * s), (x, y, z + 1.15 * s, 0.36 * s, 0.36 * s, 0.33 * s)]
    body.append((x, y, z + 1.65 * s, 0.25 * s, 0.25 * s, 0.24 * s))
    W.spheres(name, P.mat("sg_snowman", "#ffffff", 0.9, emit=0.5), body, 2)
    nose = W.cones(f"{name}_nose", P.mat("sg_carrot", "#f08a24", 0.6), [(0, 0, 0, 0.06 * s, 0, 0.3 * s)])
    nose.rotation_euler = (math.pi / 2, 0, 0)
    nose.location = (x, y - 0.2 * s, z + 1.62 * s)
    eyes = [(x + dx * s, y - 0.21 * s, z + 1.72 * s, 0.04 * s, 0.04 * s, 0.04 * s) for dx in (-0.08, 0.08)]
    W.spheres(f"{name}_eyes", P.mat("sg_coal", "#1b1b1b", 0.8), eyes, 1)


def _planet(f0: int, f1: int) -> None:
    """The Earth seen from space: blue seas, green and brown land, white caps that spread over everything."""
    W.sky(bpy.context.scene, "#05070f", "#010205", sun=4.5, sun_dir=(60, 40))
    rng = random.Random(15)
    root = bpy.data.objects.new("sg_earth", None)
    bpy.context.scene.collection.objects.link(root)
    sea = W.spheres("sg_earth_sea", P.mat("earth_ocean", "#1f6fd1", 0.4, emit=0.15), [(0, 0, 0, 10, 10, 10)], 4)
    land = []
    for _ in range(48):
        th, ph = rng.uniform(0, 2 * math.pi), rng.uniform(-1.1, 1.1)
        r = rng.uniform(2.6, 4.4)
        p = Vector((math.cos(ph) * math.cos(th), math.cos(ph) * math.sin(th), math.sin(ph))) * (10.25 - r)
        land.append((p.x, p.y, p.z, r, r, r))
    ground = W.spheres("sg_earth_land", P.mat("earth_land", "#4caf50", 0.9, emit=0.1), land, 3)
    caps = W.spheres(
        "sg_earth_caps",
        P.mat("earth_caps", "#ffffff", 0.9, emit=0.4),
        [(0, 0, 10.15 - 4.0, 4.0, 4.0, 4.0), (0, 0, -(10.15 - 4.0), 4.0, 4.0, 4.0)],
        3,
    )
    for ob in (sea, ground, caps):
        ob.parent = root
    key(root, "rotation_euler", f0, (0.35, 0, 0))
    key(root, "rotation_euler", f1, (0.35, 0, 1.0))
    _whiten(f0 + (f1 - f0) // 6, f1, 0.9)
    stars = [(rng.uniform(-200, 200), 120.0, rng.uniform(-200, 200), 0.25, 0.25, 0.25) for _ in range(200)]
    W.spheres("sg_stars", P.mat("sg_star", "#ffffff", 0.5, emit=3.0), stars, 0)


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "beach")
    stage = stage if stage in STAGES else "beach"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    if stage == "hook":  # a giant snow globe in the middle of the desert, snow pouring over the cactus
        pts = W.desert(scene)
        _whiten(f0, f1, 0.75)
        g, inner = _globe("sg_giant", 14.0)
        g.location = (30.0, 14.0, 0.0)
        key(g, "rotation_euler", f0, (0.0, 0.06, 0.0))
        key(g, "rotation_euler", at(0.25), (0.0, -0.06, 0.2))
        key(g, "rotation_euler", at(0.5), (0.0, 0.0, 0.3))
        _flakes("sg_hook_snow", (22.0, 4.0, 0.0), 22.0, 16.0, 900, 0.16, f0, f1, 1)
        you = _hero(tuple(pts["spot"]), 0.6, f0)
        you.raise_arm(f0, at(0.15), "R", hold=60)
        you.look_at(at(0.2), (30.0, 14.0, 9.0))
        _camera(scene, (6.0, -18.0, 1.6), (24.0, 10.0, 6.0), 20, f0, f1, 0.3)
    elif stage in ("shake", "again"):  # your room: the globe on the desk; snow falls from the ceiling
        room = P.bedroom("room", ROOM, seed=15)
        desk = Vector((2.0, 1.6, 0.75))
        g, inner = _globe("sg_small", 0.5)
        g.location = tuple(desk)
        you = _hero((0.6, 0.6, 0.0), -0.9, f0)
        you.look_at(at(0.2), tuple(desk + Vector((0, 0, 0.2))))
        if stage == "shake":
            you.raise_arm(f0, at(0.1), "R", hold=60)
            for f, z, rx in ((f0, 0.0, 0.0), (at(0.1), 0.25, 0.3), (at(0.2), 0.15, -0.3), (at(0.3), 0.3, 0.3)):
                key(g, "location", f, tuple(desk + Vector((-0.2, -0.3, z))))
                key(g, "rotation_euler", f, (rx, 0.0, 0.0))
            key(g, "location", at(0.45), tuple(desk))
            key(g, "rotation_euler", at(0.45), (0.0, 0.0, 0.0))
            _flakes("sg_room_snow", (0.6, 0.4, 0.0), 2.8, 2.6, 500, 0.025, at(0.3), f1, 2)
            _whiten(at(0.4), f1, 0.55)
            _camera(scene, (-0.6, -2.4, 1.5), (1.5, 1.3, 1.05), 22, f0, f1, 0.3)
        else:
            you.raise_arm(at(0.3), at(0.5), "R", hold=40)
            key(inner, "location", f0, (0.0, 0.0, 0.0))
            key(inner, "location", f1, (0.0, 0.0, -0.05))
            _camera(scene, (0.0, -1.9, 1.4), (1.7, 1.4, 1.0), 24, f0, f1, 0.35)
        del room
    elif stage == "farm":  # the snow pours out of the window and covers the whole farm
        pts = W.farm(scene)
        _whiten(f0, f1, 0.85)
        _flakes("sg_farm_snow", (10.0, 6.0, 0.0), 30.0, 18.0, 1100, 0.18, f0, f1, 3)
        mark = pts["landmark"]
        _camera(scene, (mark.x - 8.0, -34.0, 6.0), (mark.x - 18.0, mark.y, 5.0), 20, f0, f1, 0.3)
    elif stage in ("beach", "snowman"):  # snow on the palm trees and the umbrellas; then everyone builds snowmen
        W.beach(scene)
        if stage == "beach":
            _whiten(f0, f1, 0.85)
            _flakes("sg_beach_snow", (22.0, -12.0, 0.0), 26.0, 16.0, 1000, 0.16, f0, f1, 4)
            _camera(scene, (0.0, -52.0, 12.0), (34.0, -10.0, 2.0), 20, f0, f1, 0.3)
        else:
            _whiten(f0, f0 + 1, 0.85)
            _flakes("sg_man_snow", (20.0, -14.0, 0.0), 14.0, 9.0, 600, 0.08, f0, f1, 5)
            rng = random.Random(9)
            for k in range(7):
                _snowman(f"sg_man{k}", (rng.uniform(14, 34), rng.uniform(-30, 6), 0.0), rng.uniform(1.4, 2.6))
            _snowman("sg_mine", (20.0, -9.0, 0.0), 1.6)
            you = _hero((22.0, -10.5, 0.0), 0.8, f0)
            you.raise_arm(f0, at(0.2), "L", hold=60)
            you.look_at(at(0.25), (14.0, -18.0, 1.7))
            _camera(scene, (16.0, -19.0, 1.6), (23.0, -7.0, 1.6), 22, f0, f1, 0.3)
    elif stage == "desert":  # even the desert: snow on the cactus and the red rock
        pts = W.desert(scene)
        _whiten(f0, f1, 0.85)
        _flakes("sg_desert_snow", (10.0, 4.0, 0.0), 24.0, 14.0, 1000, 0.14, f0, f1, 6)
        you = _hero(tuple(pts["spot"]), 0.3, f0)
        you.raise_arm(f0, at(0.15), "R", hold=60)
        you.raise_arm(f0, at(0.15), "L", hold=60)
        you.look_at(at(0.2), (20.0, 30.0, 12.0))
        _camera(scene, (4.0, -20.0, 1.4), (18.0, 8.0, 3.0), 20, f0, f1, 0.3)
    elif stage == "fair":  # the Ferris wheel under the snow
        pts = W.fair(scene)
        _whiten(f0, f1, 0.8)
        _flakes("sg_fair_snow", (0.0, 14.0, 0.0), 26.0, 26.0, 1100, 0.2, f0, f1, 7)
        hub = pts["landmark"]
        _camera(scene, (10.0, -16.0, 2.0), (hub.x, hub.y, hub.z * 0.8), 20, f0, f1, 0.3)
    elif stage == "jungle":  # even the jungle waterfall freezes
        W.jungle(scene)
        _whiten(f0, f1, 0.8, water=True)
        _flakes("sg_jungle_snow", (-36.0, -10.0, 0.0), 26.0, 30.0, 1100, 0.2, f0, f1, 8)
        _camera(scene, (-18.0, -34.0, 3.0), (-58.0, 0.0, 14.0), 20, f0, f1, 0.3)
    else:  # "planet": the whole Earth turns white
        _planet(f0, f1)
        _camera(scene, (0.0, -36.0, 5.0), (0.0, 0.0, 0.0), 30, f0, f1, 0.3)
