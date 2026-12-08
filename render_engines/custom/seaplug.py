"""'¿Qué pasaría si quitaras el TAPÓN del mar?' (Dec 8, for Dec 9: an everyday thing, the bath plug, with a
visible physical change; an idea that has never been on either channel). In the BEACH world (worlds.beach):
  you find a giant plug at the water's edge and pull its chain -> the sea starts to DRAIN, a whirlpool spins ->
  the boats sink down onto the sand -> the pier stands on tall legs over nothing -> fish flapping on the seabed ->
  everybody walks on the bottom of the sea -> the lighthouse on a tower of rock -> you put the plug back and the
  sea rushes in -> full again... and now you know.
params: stage (one of STAGES).
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "plug", "whirl", "boats", "pier", "fish", "walk", "lighthouse", "refill", "again")
SHORE_X = 40.0  # the sea starts here
BED = -10.0  # the bottom of the sea
HOLE = Vector((70.0, -26.0, BED))
LEG_TOP = 1.5
PLUG = Vector((46.0, -14.0, 0.0))  # the giant plug sits in the shallows


def _seabed() -> None:
    """Replaces the flat ground with a beach, a slope and a seabed 10 m down (wet sand, rocks, weed)."""
    g = bpy.data.objects.get("w_ground")
    if g:
        bpy.data.objects.remove(g, do_unlink=True)
    sand = P.mat("sp_sand", "#d6b06e", 1.0)
    wet = P.mat("sp_wet_sand", "#9c7f52", 0.9)
    P._mesh_object("sp_beach", [(sand, [((SHORE_X / 2 - 1500, 0, -0.12), (3000 + SHORE_X, 6000, 0.1))])])
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((SHORE_X, -3000, -0.07), (SHORE_X, 3000, -0.07), (SHORE_X + 18, 3000, BED),
                                   (SHORE_X + 18, -3000, BED))]  # fmt: skip
    bm.faces.new(v)
    me = bpy.data.meshes.new("sp_slope")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(wet)
    ob = bpy.data.objects.new("sp_slope", me)
    bpy.context.scene.collection.objects.link(ob)
    P._mesh_object("sp_bed", [(wet, [((SHORE_X + 18 + 1500, 0, BED - 0.05), (3000, 6000, 0.1))])])
    rng = random.Random(21)
    rocks = [(rng.uniform(62, 260), rng.uniform(-150, 150), BED, rng.uniform(1, 3), rng.uniform(1, 3),
              rng.uniform(0.6, 1.8)) for _ in range(60)]  # fmt: skip
    W.spheres("sp_rocks", P.mat("w_rock", "#7d7a74", 0.95), rocks, 1)
    weed = [(rng.uniform(62, 200), rng.uniform(-120, 120), BED, 0.25, 0.05, rng.uniform(1.5, 3.5)) for _ in range(120)]
    W.cones("sp_weed", P.mat("sp_weed", "#3d7a3a", 0.8), weed, 5)
    # the pier's real legs, all the way down, and the lighthouse rock's tower
    # they hang from the top down to the water line (their origin is at the top; _sea_level stretches them), so
    # only the part above the water is ever drawn
    legs = [(x, s * 2.2, BED - LEG_TOP, 0.3, 0.3, LEG_TOP - BED) for x in range(42, 160, 6) for s in (1, -1)]
    W.cones("sp_pier_legs", P.mat("w_post", "#6b4a2e"), legs, 6).location.z = LEG_TOP
    W.cones("sp_lh_rock", P.mat("sp_lh_rock", "#a39c90"), [(168, 0, BED, 13, 10, -BED)], 14).location.z = 0.0


def _sea_level(f_pairs) -> None:
    """Keys the sea (and the foam line) to a list of (frame, z); the pier legs and the lighthouse rock show down to
    the water line only, the seabed's rocks and weed only once the water has gone."""
    legs, rock = bpy.data.objects.get("sp_pier_legs"), bpy.data.objects.get("sp_lh_rock")
    for f, z in f_pairs:
        if legs:
            key(legs, "scale", f, (1, 1, max(0.001, (LEG_TOP - z) / (LEG_TOP - BED))))
        if rock:
            key(rock, "scale", f, (1, 1, max(0.001, -z / -BED)))
        for name in ("sp_rocks", "sp_weed"):
            ob = bpy.data.objects.get(name)
            if ob:
                ob.hide_render = z > BED + 2.5
                key(ob, "hide_render", f, ob.hide_render)
    for name in ("w_sea", "w_foam"):
        ob = bpy.data.objects.get(name)
        if not ob:
            continue
        for f, z in f_pairs:
            key(ob, "location", f, (0, 0, z))
            if name == "w_foam":
                key(ob, "scale", f, (1, 1, 1) if z > -0.5 else (0.001, 1, 1))


def _boats_down(f_pairs) -> None:
    for name in ("w_hulls", "w_masts", "w_sails"):
        ob = bpy.data.objects.get(name)
        if ob:
            for f, z in f_pairs:
                key(ob, "location", f, (0, 0, max(BED + 0.5, z)))


def _plug(loc, out_at: int | None = None, to=None):
    """A giant red rubber bath plug with a steel ring and a chain up the beach."""
    plug = W.cones("sp_plug", P.mat("sp_rubber", "#c62828", 0.45), [(0, 0, -1.0, 1.7, 2.3, 1.6)], 28)
    ring = W.cones("sp_ring", P.mat("sp_steel", "#c9ced6", 0.25, metal=1.0), [(0, 0, 0.6, 0.5, 0.5, 0.7)], 16)
    ring.parent = plug
    plug.location = tuple(loc)
    chain = P.rope("sp_chain", [(loc.x, loc.y, loc.z + 1.2), (loc.x - 4, loc.y - 1, 0.3), (loc.x - 7, loc.y - 2, 0.9)],
                   0.12, P.mat("sp_steel", "#c9ced6"))  # fmt: skip
    if out_at is not None and to is not None:
        key(plug, "location", out_at, tuple(loc))
        key(plug, "location", out_at + 12, tuple(Vector(to) + Vector((0, 0, 3))))
        key(plug, "location", out_at + 20, tuple(to))
        key(plug, "rotation_euler", out_at, (0, 0, 0))
        key(plug, "rotation_euler", out_at + 20, (0.9, 0, 0))
        chain.hide_render = False
        key(chain, "hide_render", out_at, False)
        chain.hide_render = True
        key(chain, "hide_render", out_at + 1, True)
    return plug


def _whirl(centre, z_pairs, f0: int, f1: int) -> None:
    """A spinning whirlpool: two white spiral arms of foam over a dark funnel, turning faster and faster."""
    bm = bmesh.new()
    for arm in range(2):
        prev = None
        for k in range(60):
            t = k / 59
            a = arm * math.pi + t * 4 * math.pi
            r = 1.0 + 22 * t
            p = (r * math.cos(a), r * math.sin(a), 0.0)
            q = ((r + 0.8 + 1.5 * t) * math.cos(a), (r + 0.8 + 1.5 * t) * math.sin(a), 0.0)
            cur = (bm.verts.new(p), bm.verts.new(q))
            if prev:
                bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            prev = cur
    me = bpy.data.meshes.new("sp_whirl")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(P.mat("sp_foam_whirl", "#eaf6ff", 0.5))
    spiral = bpy.data.objects.new("sp_whirl", me)
    bpy.context.scene.collection.objects.link(spiral)
    hole = W.cones("sp_hole", P.mat("sp_deep", "#0b2c4a", 0.2), [(0, 0, -0.02, 9, 9, 0.02)], 32)
    hole.parent = spiral
    for f, z in z_pairs:
        key(spiral, "location", f, (centre.x, centre.y, z + 0.05))
    key(spiral, "rotation_euler", f0, (0, 0, 0))
    key(spiral, "rotation_euler", f1, (0, 0, -14))


def _fish(n: int, f0: int, f1: int, area, seed: int = 4) -> None:
    """Orange fish flapping and hopping on the wet sand."""
    rng = random.Random(seed)
    body_m, fin_m = P.mat("sp_fish", "#ff8c1a", 0.4), P.mat("sp_fin", "#ffd166", 0.5)
    eye_m, pupil_m = P.mat("sp_eye", "#ffffff", 0.3), P.mat("sp_pupil", "#111111", 0.2)
    (x0, x1), (y0, y1) = area
    for i in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        fish = W.spheres(f"sp_fish{i}", body_m, [(0, 0, 0, 1.0, 0.28, 0.5)], 2)
        eyes = W.spheres(f"sp_eye{i}", eye_m, [(0.62, s * 0.24, 0.12, 0.13, 0.06, 0.13) for s in (1, -1)], 1)
        eyes.parent = fish
        pupils = W.spheres(f"sp_pupil{i}", pupil_m, [(0.66, s * 0.29, 0.12, 0.07, 0.03, 0.07) for s in (1, -1)], 1)
        pupils.parent = fish
        tail = W.cones(f"sp_tail{i}", fin_m, [(0, 0, -0.35, 0.45, 0.0, 0.7)], 3)
        tail.parent = fish
        tail.location, tail.rotation_euler = (-1.1, 0, 0), (0, math.pi / 2, 0)
        fish.rotation_euler = (0, 0, rng.uniform(0, 6))
        for k, f in enumerate(range(f0 + rng.randrange(8), f1, 7)):
            up = k % 2 == 0
            key(fish, "location", f, (x, y, BED + (1.2 if up else 0.35)))
            key(fish, "rotation_euler", f, (1.2 if up else 1.57, 0, fish.rotation_euler.z))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "boats")
    stage = stage if stage in STAGES else "boats"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = scene.render.fps or 24

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.beach(scene)
    _seabed()
    lh = world["landmark"]

    if stage == "hook":  # the sea draining in a giant whirlpool, the boats going down with it
        _sea_level([(f0, -3.0), (f1, -6.5)])
        _boats_down([(f0, -3.0), (f1, -6.5)])
        _whirl(HOLE, [(f0, -3.0), (f1, -6.5)], f0, f1)
        _camera(scene, (44.0, -62.0, 12.0), (72.0, -24.0, -6.0), 22, f0, f1, 0.25)
    elif stage == "plug":  # you pull the chain... and the sea starts to DRAIN
        _plug(PLUG, at(0.25), (PLUG.x - 6.0, PLUG.y + 4.0, 0.6))
        _sea_level([(f0, 0.0), (at(0.3), 0.0), (f1, -1.8)])
        you = _hero((PLUG.x - 8.0, PLUG.y - 2.0, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.2), "R", hold=10)
        you.jump(at(0.3), 0.4, fps)
        _camera(scene, (PLUG.x + 7.0, PLUG.y - 13.0, 3.2), (PLUG.x - 5.0, PLUG.y - 0.5, 1.0), 30, f0, f1, 0.3)
    elif stage == "whirl":  # a whirlpool spins where the plug was
        _sea_level([(f0, -1.0), (f1, -3.5)])
        _whirl(HOLE, [(f0, -1.0), (f1, -3.5)], f0, f1)
        _camera(scene, (HOLE.x - 26, HOLE.y - 30, 14.0), (HOLE.x, HOLE.y, -2.0), 24, f0, f1, 0.25)
    elif stage == "boats":  # the boats sink down onto the sand
        _sea_level([(f0, BED + 1.0), (at(0.3), BED - 1.0)])
        _boats_down([(f0, BED + 1.0), (at(0.3), BED)])
        _camera(scene, (60.0, -70.0, 6.0), (110.0, -20.0, -6.0), 24, f0, f1, 0.25)
    elif stage == "pier":  # the pier stands on tall legs over nothing
        _sea_level([(f0, BED - 1)])
        _boats_down([(f0, BED)])
        _camera(scene, (78.0, -26.0, -7.5), (100.0, 0.0, -1.0), 22, f0, f1, 0.3)
    elif stage == "fish":  # fish flapping on the seabed
        _sea_level([(f0, BED - 1)])
        _boats_down([(f0, BED)])
        _fish(18, f0, f1, ((64, 78), (-32, -20)))
        _camera(scene, (60.0, -38.0, BED + 3.2), (71.0, -26.0, BED + 0.6), 26, f0, f1, 0.25)
    elif stage == "walk":  # everybody walks on the bottom of the sea
        _sea_level([(f0, BED - 1)])
        _boats_down([(f0, BED)])
        floor = P._empty("sp_floor", (0, 0, BED))
        for i in range(5):
            p = _hero((0, 0, 0), -math.pi / 2, f0)
            p.root.parent = floor
            y = -22 - 3.0 * i
            p.walk(f0, f1, (66 + 1.5 * (i % 2), y), (78 + 1.5 * (i % 2), y + 1), fps)
        _camera(scene, (80.0, -19.0, BED + 2.2), (72.0, -29.0, BED + 1.1), 26, f0, f1, 0.3)
    elif stage == "lighthouse":  # the lighthouse on a tower of rock
        _sea_level([(f0, BED - 1)])
        _boats_down([(f0, BED)])
        _camera(scene, (lh.x - 36, lh.y - 30, -6.0), (lh.x, lh.y, 2.0), 26, f0, f1, 0.25)
    elif stage == "refill":  # you put the plug back... and the sea rushes back in
        _plug(Vector((PLUG.x + 6, PLUG.y - 2, BED + 1.0)))
        _sea_level([(f0, BED - 1), (at(0.2), BED - 1), (f1, -1.0)])
        _boats_down([(f0, BED), (at(0.2), BED), (f1, -1.0)])
        _camera(scene, (40.0, -40.0, 6.0), (70.0, -20.0, -5.0), 24, f0, f1, 0.25)
    else:  # "again": full again, the boats bobbing... and you holding the chain
        _sea_level([(f0, 0.0)])
        _plug(PLUG)
        you = _hero((PLUG.x - 8.0, PLUG.y - 2.0, 0.0), -math.pi * 0.25, f0)
        you.raise_arm(at(0.3), at(0.45), "L", hold=40)
        _camera(scene, (PLUG.x - 16.0, PLUG.y - 10.0, 1.8), (PLUG.x - 4.0, PLUG.y, 1.4), 26, f0, f1, 0.25)
