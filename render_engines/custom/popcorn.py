"""'What if your popcorn popped GIANT?' (Dec 8, for Dec 9: an everyday thing at home with a visible physical
change; an idea that has never been on either channel). In the FARM world (worlds.farm), never used before:
  you heat the corn and the first kernel pops GIANT -> popcorn bursts out of the barn -> the whole field starts
  popping -> the cows are buried in it -> the tractor ploughs through it like snow -> the silo fills and overflows
  -> the windmill blows it all over the farm -> it rains popcorn on everything -> you take one bite... and that's...
params: stage (one of STAGES).
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "pop", "barn", "field", "cows", "tractor", "silo", "windmill", "rain", "again")
POT = Vector((14.0, -4.0, 0.0))


def _pop_mesh():
    """One piece of popcorn: a lumpy cluster of puffs (about 1 unit across), with a little golden hull."""
    me = bpy.data.meshes.get("pc_pop")
    if me:
        return me
    rng = random.Random(4)
    bm = bmesh.new()
    for _k in range(6):
        a, b = rng.uniform(0, 2 * math.pi), rng.uniform(-0.6, 0.9)
        c = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * 0.32
        r = rng.uniform(0.28, 0.4)
        geom = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        bmesh.ops.transform(
            bm, matrix=Matrix.Translation(c) @ Matrix.Diagonal((r, r, r * 0.85, 1)), verts=geom["verts"]
        )
    me = bpy.data.meshes.new("pc_pop")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(P.mat("pc_puff_popcorn", "#fff6e0", 0.8, emit=0.35))  # "puff": no grain, no outline
    return me


def _piece(name: str, loc, size: float, spin=(0, 0, 0)):
    o = bpy.data.objects.new(name, _pop_mesh())
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = tuple(loc), spin
    o.scale = (size, size, size)
    return o


def _rain(f0: int, f1: int, centre, spread: float, n: int, size=(1.2, 2.6), top: float = 30.0, seed: int = 0):
    """Popcorn falling from the sky and landing: each piece starts at a different moment."""
    rng = random.Random(seed)
    c = Vector(centre)
    for i in range(n):
        s = rng.uniform(*size)
        x, y = c.x + rng.uniform(-spread, spread), c.y + rng.uniform(-spread, spread)
        start = f0 + int(rng.uniform(-0.6, 0.7) * (f1 - f0))
        land = start + int(0.35 * (f1 - f0))
        o = _piece(f"pc_rain{seed}_{i}", (x, y, top), s, (rng.uniform(0, 6), rng.uniform(0, 6), 0))
        key(o, "location", start, (x, y, top + rng.uniform(0, 8)))
        key(o, "location", land, (x, y, 0.4 * s))
        key(o, "rotation_euler", start, (0, 0, 0))
        key(o, "rotation_euler", land, (rng.uniform(2, 6), rng.uniform(2, 6), 0))


def _pile(centre, spread: float, n: int, f0: int, f1: int, size=(1.0, 2.2), seed: int = 1, height: float = 3.0):
    """A pile that grows: pieces pop into being, one after another, up to `height`."""
    rng = random.Random(seed)
    c = Vector(centre)
    for i in range(n):
        s = rng.uniform(*size)
        r = spread * math.sqrt(rng.random())
        a = rng.uniform(0, 2 * math.pi)
        z = max(0.3 * s, height * (1 - r / spread) * rng.uniform(0.3, 1.0))
        o = _piece(f"pc_pile{seed}_{i}", (c.x + r * math.cos(a), c.y + r * math.sin(a), z), s,
                   (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6)))  # fmt: skip
        t = f0 + int((f1 - f0) * 0.85 * i / n)
        key(o, "scale", t, (0.01, 0.01, 0.01))
        key(o, "scale", t + 4, (s * 1.25, s * 1.25, s * 1.25))  # POP!
        key(o, "scale", t + 8, (s, s, s))


def _stream(src, dst, f0: int, f1: int, n: int, size=(1.0, 2.0), seed: int = 2, arc: float = 6.0):
    """Popcorn shooting from src to dst in an arc (out of a door, over a field, off the silo)."""
    rng = random.Random(seed)
    a, b = Vector(src), Vector(dst)
    for i in range(n):
        s = rng.uniform(*size)
        jitter = Vector((rng.uniform(-4, 4), rng.uniform(-4, 4), 0))
        start = f0 + int((f1 - f0) * 0.75 * i / n)
        dur = int(0.35 * (f1 - f0))
        o = _piece(f"pc_str{seed}_{i}", a, s)
        for k in range(5):
            u = k / 4
            p = a.lerp(b + jitter, u)
            p.z += arc * 4 * u * (1 - u)
            key(o, "location", start + int(dur * u), tuple(p))
        key(o, "scale", start - 1, (0.01, 0.01, 0.01))
        key(o, "scale", start, (s, s, s))
        key(o, "rotation_euler", start, (0, 0, 0))
        key(o, "rotation_euler", start + dur, (rng.uniform(3, 8), rng.uniform(3, 8), 0))


def _pot(f_pop: int | None):
    """A black pot on a little camp fire; its lid flies off when the corn pops."""
    W.cones("pc_pot", P.mat("pc_pot", "#2b2b2e", 0.35, metal=0.6), [(POT.x, POT.y, 0.4, 0.8, 0.8, 0.9)], 20)
    W.cones("pc_fire", P.mat("pc_fire", "#ff8a1e", 0.5, emit=4.0), [(POT.x, POT.y, 0.0, 0.6, 0.0, 0.5)], 8)
    lid = W.cones("pc_lid", P.mat("pc_pot", "#2b2b2e"), [(0, 0, 0, 0.85, 0.2, 0.15)], 20)
    lid.location = (POT.x, POT.y, 1.3)
    if f_pop:
        key(lid, "location", f_pop, (POT.x, POT.y, 1.3))
        key(lid, "location", f_pop + 18, (POT.x - 3, POT.y - 2, 7))
        key(lid, "location", f_pop + 36, (POT.x - 6, POT.y - 4, 0.1))
        key(lid, "rotation_euler", f_pop, (0, 0, 0))
        key(lid, "rotation_euler", f_pop + 36, (5, 2, 0))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "barn")
    stage = stage if stage in STAGES else "barn"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.farm(scene)
    barn, mill = world["landmark"], world["windmill"]
    silo = Vector((barn.x + 13, barn.y + 2, 17.0))

    if stage == "hook":  # giant popcorn raining on the whole farm
        _rain(f0, f1, (30, 10, 0), 26, 70, size=(1.5, 3.2), seed=1)
        _pile((30, 4, 0), 18, 50, f0 - 10, f0, seed=11, height=2.5)
        _camera(scene, (4.0, -26.0, 3.0), (28.0, 10.0, 8.0), 22, f0, f1, 0.25)
    elif stage == "pop":  # you heat the corn... and the first kernel pops GIANT
        _pot(at(0.15))
        big = _piece("pc_first", (POT.x, POT.y, 1.4), 0.05)
        key(big, "scale", at(0.15), (0.05, 0.05, 0.05))
        key(big, "scale", at(0.25), (3.4, 3.4, 3.4))
        key(big, "scale", at(0.3), (3.0, 3.0, 3.0))
        key(big, "location", at(0.15), (POT.x, POT.y, 1.4))
        key(big, "location", at(0.3), (POT.x, POT.y, 3.6))
        you = _hero((POT.x - 3.0, POT.y - 1.5, 0.0), -math.pi * 0.35, f0)
        you.look_at(at(0.2), (POT.x, POT.y, 3))
        you.raise_arm(at(0.25), at(0.35), "L", hold=40)
        you.raise_arm(at(0.25), at(0.35), "R", hold=40)
        _camera(scene, (POT.x - 9.0, POT.y - 10.0, 2.0), (POT.x - 0.5, POT.y, 2.2), 26, f0, f1, 0.3)
    elif stage == "barn":  # popcorn bursts out of the barn doors
        door = Vector((barn.x, barn.y - 6.2, 2.5))
        _stream(door, (barn.x, barn.y - 26, 0.8), f0, f1, 60, seed=3, arc=5)
        _pile((barn.x, barn.y - 14, 0), 9, 40, f0, f1, seed=12, height=3.5)
        _camera(scene, (barn.x - 14, barn.y - 40, 3.0), (barn.x, barn.y - 6, 5.0), 24, f0, f1, 0.25)
    elif stage == "field":  # the whole field starts popping
        rng = random.Random(5)
        pieces = 90
        for i in range(pieces):
            x, y = 60 + rng.uniform(-38, 38), -60 + rng.uniform(-36, 36)
            s = rng.uniform(1.2, 2.4)
            o = _piece(f"pc_field{i}", (x, y, 0.8), s, (rng.uniform(0, 6), rng.uniform(0, 6), 0))
            t = f0 + int((f1 - f0) * 0.8 * ((60 + 38 - x) / 76))  # a wave of pops rolling across the field
            key(o, "scale", t, (0.01, 0.01, 0.01))
            key(o, "location", t, (x, y, 0.4))
            key(o, "scale", t + 4, (s * 1.3, s * 1.3, s * 1.3))
            key(o, "location", t + 6, (x, y, 2.5 + rng.uniform(0, 2)))
            key(o, "scale", t + 9, (s, s, s))
            key(o, "location", t + 16, (x, y, 0.5 * s))
        _camera(scene, (52.0, -22.0, 4.5), (64.0, -55.0, 1.5), 22, f0, f1, 0.25)
    elif stage == "cows":  # the cows are buried in popcorn
        _rain(f0, f1, (-90, 32, 0), 30, 60, seed=4)
        _pile((-90, 32, 0), 30, 80, f0, f1, seed=13, height=2.0)
        _camera(scene, (-96.0, -2.0, 3.0), (-90.0, 30.0, 1.5), 24, f0, f1, 0.25)
    elif stage == "tractor":  # the tractor ploughs through it like snow
        tractor = bpy.data.objects.get("w_tractor")
        wheels = bpy.data.objects.get("w_tractor_wheels")
        rng = random.Random(6)
        for ob in (tractor, wheels):
            if ob:
                key(ob, "location", f0, (0, 0, 0) if ob is wheels else (8, -2.4, 0))
                key(ob, "location", f1, (30, 0, 0) if ob is wheels else (38, -2.4, 0))
        for i in range(60):  # popcorn on the road, flung aside as the tractor reaches it
            x = rng.uniform(14, 44)
            y = -2.4 + rng.uniform(-3, 3)
            s = rng.uniform(0.9, 1.8)
            o = _piece(f"pc_road{i}", (x, y, 0.4 * s), s)
            reach = f0 + int((f1 - f0) * (x - 12) / 30)
            key(o, "location", min(reach, f1), (x, y, 0.4 * s))
            side = 1 if y > -2.4 else -1
            key(o, "location", min(reach + 10, f1 + 10), (x + 2, y + side * rng.uniform(4, 8), rng.uniform(2, 5)))
            key(o, "location", min(reach + 22, f1 + 22), (x + 3, y + side * rng.uniform(7, 11), 0.4 * s))
        _camera(scene, (16.0, -16.0, 2.5), (26.0, -2.0, 1.5), 24, f0, f1, 0.25)
    elif stage == "silo":  # the silo fills up and overflows
        _stream(silo + Vector((0, 0, 1.5)), silo + Vector((-10, -12, -16.5)), f0, f1, 50, seed=7, arc=4)
        _stream(silo + Vector((0, 0, 1.5)), silo + Vector((8, -10, -16.5)), f0, f1, 40, seed=8, arc=4)
        _pile((silo.x - 2, silo.y - 8, 0), 9, 40, f0, f1, seed=14, height=3)
        _camera(scene, (silo.x - 22, silo.y - 38, 6.0), (silo.x - 2, silo.y, 11.0), 24, f0, f1, 0.25)
    elif stage == "windmill":  # the windmill blows it all over the farm
        rng = random.Random(9)
        for i in range(70):
            s = rng.uniform(1.0, 2.0)
            y = mill.y - rng.uniform(4, 10)
            z = rng.uniform(3, 18)
            start = f0 + int((f1 - f0) * 0.6 * rng.random())
            o = _piece(f"pc_wind{i}", (mill.x - 12, y, z), s)
            key(o, "location", start, (mill.x - 16, y, z))
            key(
                o,
                "location",
                start + int(0.5 * (f1 - f0)),
                (mill.x + 34, y - rng.uniform(0, 8), z + rng.uniform(-3, 4)),
            )
            key(o, "rotation_euler", start, (0, 0, 0))
            key(o, "rotation_euler", start + int(0.5 * (f1 - f0)), (rng.uniform(4, 9), rng.uniform(4, 9), 0))
        _camera(scene, (mill.x + 2, mill.y - 42, 6.0), (mill.x, mill.y, 10.0), 24, f0, f1, 0.25)
    elif stage == "rain":  # it rains popcorn on everything... and you catch one
        _rain(f0, f1, (POT.x, POT.y, 0), 16, 70, seed=10, top=24)
        you = _hero((POT.x, POT.y + 2, 0.0), math.pi, f0)
        you.look_at(f0, (POT.x, POT.y + 2, 20))
        you.raise_arm(at(0.2), at(0.3), "L", hold=60)
        you.raise_arm(at(0.2), at(0.3), "R", hold=60)
        _camera(scene, (POT.x - 4.0, POT.y - 7.0, 1.0), (POT.x, POT.y + 2, 2.5), 22, f0, f1, 0.25)
    else:  # "again": you take one bite...
        _pile((POT.x + 3, POT.y + 14, 0), 8, 50, f0 - 60, f0 - 1, seed=15, height=2.5)
        you = _hero((POT.x, POT.y, 0.0), math.pi, f0)
        bite = _piece("pc_bite", (POT.x + 0.4, POT.y - 0.5, 1.55), 0.5)
        key(bite, "location", f0, (POT.x + 0.6, POT.y - 0.6, 1.2))
        key(bite, "location", at(0.4), (POT.x + 0.1, POT.y - 0.35, 1.62))
        key(bite, "scale", at(0.45), (0.5, 0.5, 0.5))
        key(bite, "scale", at(0.55), (0.25, 0.25, 0.25))  # CRUNCH
        you.raise_arm(f0, at(0.3), "R", hold=40)
        _camera(scene, (POT.x + 1.5, POT.y - 4.5, 1.7), (POT.x, POT.y, 1.5), 30, f0, f1, 0.2)
