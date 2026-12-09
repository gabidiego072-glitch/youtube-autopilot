"""'¿Qué pasaría si tu SECADOR de pelo fuera GIGANTE?' (Dec 9, for Dec 10: an everyday thing at home with a visible
physical change; an idea that has never been on either channel). In the SNOW world (worlds.snow), never used before:
  you switch on a giant hair dryer in a snowy valley -> the snowman melts -> the icicles drip and fall -> the snow
  slides off the roofs -> you try to ski, on grass -> the frozen lake melts in clouds of steam -> grass and flowers come
  up everywhere -> even the mountains lose their snow -> you switch it off... and it starts snowing again.
params: stage (one of STAGES).
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "switch", "snowman", "icicles", "roofs", "skis", "lake", "flowers", "mountains", "again")
DRYER = Vector((6.0, -4.0, 0.0))  # it stands on the path, blowing towards +x (the snowman, the lake)
SNOWMAN = Vector((20.0, -8.0, 0.0))  # worlds.snow puts its snowman here


def _rgba(hexcol: str):
    h = hexcol.lstrip("#")
    return (*(((int(h[i : i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)), 1.0)


def _recolour(mat_name: str, frames_hex) -> None:
    """Keys a material's colour: [(frame, "#rrggbb"), ...] (snow -> grass, ice -> water, white roofs -> wood).
    The colour is each object's own colour (Object Info), keyed on the objects that use the material: keys on a
    material's socket did not reach the render (Dec 9)."""
    m = bpy.data.materials.get(mat_name)
    if not m or not m.use_nodes:
        return
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        return
    if not b.inputs["Base Color"].is_linked:
        info = m.node_tree.nodes.new("ShaderNodeObjectInfo")
        m.node_tree.links.new(info.outputs["Color"], b.inputs["Base Color"])
    users = [
        o for o in bpy.context.scene.objects if o.type == "MESH" and m.name in [x.name for x in o.data.materials if x]
    ]
    for ob in users:
        for f, c in frames_hex:
            ob.color = _rgba(c)
            ob.keyframe_insert("color", frame=f)


def _dryer(loc, yaw: float = 0.0):
    """A giant hair dryer on a stand: a pink barrel, a dark nozzle, a grill at the back and a handle with a switch."""
    root = P._empty("hd_root", tuple(loc))
    root.rotation_euler = (0, 0, yaw)
    pink, dark, grey = (
        P.mat("hd_pink", "#ff5c8a", 0.35),
        P.mat("hd_dark", "#2b2d33", 0.4),
        P.mat("hd_grey", "#c8ccd2", 0.3),
    )
    barrel = W.cones("hd_barrel", pink, [(0, 0, -4.0, 2.2, 2.2, 7.0)], 32)
    nozzle = W.cones("hd_nozzle", dark, [(0, 0, 3.0, 2.0, 1.4, 2.6)], 32)
    grill = W.cones("hd_grill", grey, [(0, 0, -4.4, 2.0, 2.0, 0.4)], 32)
    for ob in (barrel, nozzle, grill):
        ob.parent = root
        ob.location, ob.rotation_euler = (0, 0, 6.5), (0, math.pi / 2, 0)  # lying along +x
    handle = P._mesh_object(
        "hd_handle", [(pink, [((-1.2, 0, 3.0), (1.8, 1.6, 4.6))]), (dark, [((-0.3, 0, 3.6), (0.3, 0.7, 1.0))])]
    )
    handle.parent = root
    stand = W.cones("hd_stand", grey, [(-1.2, 0, 0, 2.6, 0.5, 0.7)], 24)
    stand.parent = root
    return root


def _blast(origin, direction, f0: int, f1: int, n: int = 60, length: float = 60.0, seed: int = 2) -> None:
    """Hot wind: warm, faint puffs streaming out of the nozzle and spreading (they have no outline)."""
    rng = random.Random(seed)
    d = Vector(direction).normalized()
    side = Vector((-d.y, d.x, 0))
    mat = P.mat("hd_puff_heat", "#ffd7a8", 0.9, emit=0.6)
    me = W.spheres("hd_puff_src", mat, [(0, 0, 0, 1, 1, 0.8)], 2).data
    bpy.data.objects.remove(bpy.data.objects["hd_puff_src"], do_unlink=True)
    period = 18
    for i in range(n):
        ob = bpy.data.objects.new(f"hd_puff{i}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.visible_shadow = False
        lat, up = rng.uniform(-1, 1), rng.uniform(-0.6, 0.6)
        start = f0 - period + rng.randrange(period)
        while start < f1:
            a = Vector(origin)
            b = Vector(origin) + d * length + side * lat * length * 0.25 + Vector((0, 0, up * length * 0.12))
            key(ob, "location", start, tuple(a))
            key(ob, "scale", start, (0.6, 0.6, 0.6))
            key(ob, "location", start + period, tuple(b))
            key(ob, "scale", start + period, (3.5, 3.5, 3.0))
            start += period
        if ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def _steam(centre, spread: float, f0: int, f1: int, n: int = 40, seed: int = 3) -> None:
    """White steam rising off melting ice."""
    rng = random.Random(seed)
    mat = P.mat("hd_puff_steam", "#ffffff", 0.9, emit=0.4)
    for i in range(n):
        x, y = centre.x + rng.uniform(-spread, spread), centre.y + rng.uniform(-spread * 0.6, spread * 0.6)
        r = rng.uniform(1.2, 3.0)
        ob = W.spheres(f"hd_steam{i}", mat, [(0, 0, 0, r, r, r * 0.8)], 2)
        ob.visible_shadow = False
        t = f0 + rng.randrange(max(1, (f1 - f0) // 2))
        key(ob, "location", f0, (x, y, -3))
        key(ob, "location", t, (x, y, 0.3))
        key(ob, "location", f1, (x + rng.uniform(-2, 2), y, 0.3 + (f1 - t) * 0.12))
        key(ob, "scale", t, (0.3, 0.3, 0.3))
        key(ob, "scale", f1, (1.4, 1.4, 1.4))


def _icicles(x: float, y: float, f_melt: int, f_end: int, seed: int = 0):
    """A row of icicles under a cabin roof edge; they shrink (from the top: their origin is at the roof) and drip."""
    rng = random.Random(seed)
    s = 1 if y > 0 else -1
    edge_y = y - s * 4.0
    items = [
        (dx, 0, -h, 0.0, rng.uniform(0.18, 0.3), h)
        for dx in [k * 0.9 - 4.5 for k in range(11)]
        for h in [rng.uniform(0.8, 2.2)]
    ]
    ice = W.cones(f"hd_icicles{seed}", P.mat("hd_icicle", "#dff3ff", 0.1), items, 6)
    ice.location = (x, edge_y, 4.5)
    key(ice, "scale", f_melt, (1, 1, 1))
    key(ice, "scale", f_end, (1, 1, 0.05))
    drop = P.mat("hd_drop", "#bfe8ff", 0.05)
    for k in range(6):
        d = W.spheres(f"hd_drop{seed}_{k}", drop, [(0, 0, 0, 0.12, 0.12, 0.18)], 1)
        dx = rng.uniform(-4.5, 4.5)
        t = f_melt + rng.randrange(max(1, f_end - f_melt - 8))
        key(d, "location", t, (x + dx, edge_y, 2.5))
        key(d, "location", t + 8, (x + dx, edge_y, 0.0))
        key(d, "scale", t - 1, (0, 0, 0))
        key(d, "scale", t, (1, 1, 1))
        key(d, "scale", t + 8, (1, 1, 1))
        key(d, "scale", t + 9, (0, 0, 0))
    return ice


def _flowers(centre, spread: float, f0: int, f1: int, n: int = 140, seed: int = 6) -> None:
    """Flowers popping up out of the green grass, in a wave moving away from the dryer."""
    rng = random.Random(seed)
    stems = P.mat("hd_stem", "#3f9b45", 0.8)
    colours = ["#ff4d6d", "#ffd23f", "#ffffff", "#c77dff", "#ff8c42"]
    heads = [P.mat(f"hd_petal{k}", c, 0.6) for k, c in enumerate(colours)]
    for i in range(n):
        x, y = centre.x + rng.uniform(0, spread), centre.y + rng.uniform(-spread * 0.6, spread * 0.6)
        h = rng.uniform(0.6, 1.3)
        stem = W.cones(f"hd_stem{i}", stems, [(0, 0, 0, 0.06, 0.05, h)], 5)
        head = W.spheres(f"hd_head{i}", heads[i % len(heads)], [(0, 0, h, 0.32, 0.32, 0.16)], 1)
        head.parent = stem
        stem.location = (x, y, 0)
        t = f0 + int((f1 - f0) * 0.7 * (x - centre.x) / spread)
        key(stem, "scale", t, (0.01, 0.01, 0.01))
        key(stem, "scale", t + 8, (1.2, 1.2, 1.2))
        key(stem, "scale", t + 12, (1, 1, 1))


def _snowfall(centre, f0: int, f1: int, n: int = 160, seed: int = 9) -> None:
    rng = random.Random(seed)
    mat = P.mat("hd_puff_flake", "#ffffff", 0.8, emit=0.5)
    for i in range(n):
        ob = W.spheres(f"hd_flake{i}", mat, [(0, 0, 0, 0.12, 0.12, 0.12)], 1)
        x, y = centre.x + rng.uniform(-14, 14), centre.y + rng.uniform(-10, 10)
        z0 = rng.uniform(2, 16)
        key(ob, "location", f0, (x, y, z0 + 6))
        key(ob, "location", f1, (x + rng.uniform(-1, 1), y, max(0.1, z0 - 6)))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "lake")
    stage = stage if stage in STAGES else "lake"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.snow(scene)
    sm = bpy.data.objects.get("w_snowman")
    if sm:  # a bright snowman, even in its own shadow
        sm.data.materials[0] = P.mat("hd_snowman_snow", "#ffffff", 0.9, emit=0.6)
    caps = bpy.data.objects.get("w_mountain_snow")
    if caps:  # its own material, so its colour can be keyed
        caps.data.materials[0] = P.mat("hd_caps_snow", "#fbfdff", 0.8)
    lake = world["landmark"]
    nozzle = DRYER + Vector((6.0, 0, 6.5))
    melted = {"w_ground": "#7cc25a", "w_snowcap": "#2f6b3a", "w_lake_ice": "#2f86c0", "hd_caps_snow": "#4f7d3a"}

    def melt(names, a: int, b: int) -> None:
        for n in names:
            start = {"w_ground": "#f2f6fa", "w_snowcap": "#f7fbff", "w_lake_ice": "#bfe3f5", "hd_caps_snow": "#fbfdff"}[
                n
            ]
            _recolour(n, [(a, start), (b, melted[n])])

    def done(names) -> None:
        for n in names:
            _recolour(n, [(f0, melted[n])])

    if stage == "hook":  # the frozen lake melting in clouds of steam, the dryer blasting on the shore
        _dryer(lake + Vector((-48, -18, 0)), math.radians(20))
        _blast(lake + Vector((-41, -15.5, 6.5)), (0.94, 0.34, -0.06), f0, f1, 50, 50)
        done(["w_ground", "w_snowcap"])
        melt(["w_lake_ice"], f0, at(0.8))
        _steam(lake, 26, f0, f1, 45)
        _camera(scene, (20.0, -14.0, 9.0), (70.0, 26.0, 1.0), 24, f0, f1, 0.25)
    elif stage == "switch":  # you switch it on... and the snow starts to MELT
        _dryer(DRYER)
        you = _hero((DRYER.x - 2.0, DRYER.y - 3.0, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.15), "R", hold=12)
        _blast(nozzle, (1, -0.15, -0.08), at(0.15), f1, 50, 40)
        patch = W.cones("hd_patch", P.mat("hd_grass_patch", "#7cc25a", 0.9), [(0, 0, -0.03, 14, 14, 0.06)], 40)
        patch.location = (DRYER.x + 20, DRYER.y - 2, 0)
        key(patch, "scale", at(0.2), (0.01, 0.01, 1))
        key(patch, "scale", f1, (1, 0.7, 1))
        sm = bpy.data.objects.get("w_snowman")
        if sm:
            sm.location = (0, 0, 0)
            key(sm, "scale", at(0.3), (1, 1, 1))
            key(sm, "scale", f1, (1.15, 1.15, 0.6))
        _camera(scene, (DRYER.x + 11.0, DRYER.y - 17.0, 4.5), (DRYER.x + 7.0, DRYER.y - 1.0, 2.5), 24, f0, f1, 0.3)
    elif stage == "snowman":  # the snowman melts into a puddle
        _blast(Vector((SNOWMAN.x - 12, SNOWMAN.y, 4.0)), (1, 0, -0.1), f0, f1, 40, 30)
        sm = bpy.data.objects.get("w_snowman")
        if sm:  # its mesh is at x=20 already: shrink it from the ground by keying the object about its base
            for v in sm.data.vertices:
                v.co.x -= SNOWMAN.x
                v.co.y -= SNOWMAN.y
            sm.location = (SNOWMAN.x, SNOWMAN.y, 0)
            key(sm, "scale", f0, (1, 1, 0.8))
            key(sm, "scale", f1, (1.6, 1.6, 0.12))
        nose = W.cones("hd_carrot", P.mat("hd_carrot", "#ff7f11", 0.5), [(0, 0, 0, 0.18, 0.0, 1.0)], 8)
        nose.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
        key(nose, "location", f0, (SNOWMAN.x - 0.6, SNOWMAN.y, 3.4))
        key(nose, "location", f1, (SNOWMAN.x - 1.5, SNOWMAN.y, 0.25))
        puddle = W.cones("hd_puddle", P.mat("hd_drop", "#bfe8ff", 0.05), [(0, 0, 0, 2.5, 2.5, 0.03)], 24)
        puddle.location = (SNOWMAN.x, SNOWMAN.y, 0.0)
        key(puddle, "scale", f0, (0.3, 0.3, 1))
        key(puddle, "scale", f1, (1.3, 1.3, 1))
        _camera(scene, (SNOWMAN.x - 7.0, SNOWMAN.y - 10.0, 2.6), (SNOWMAN.x, SNOWMAN.y, 1.8), 26, f0, f1, 0.25)
    elif stage == "icicles":  # the icicles drip and shrink
        done(["w_ground"])
        _icicles(12, -12, f0, f1, 1)
        _icicles(-12, -12, f0, f1, 2)
        _blast(Vector((-4, -26, 4.0)), (0.3, 1, 0), f0, f1, 30, 25)
        _camera(scene, (8.0, -24.0, 2.2), (12.0, -16.0, 3.4), 26, f0, f1, 0.25)
    elif stage == "roofs":  # the snow on the roofs turns to wood as it slides off
        done(["w_ground"])
        roofs = [o for o in bpy.data.objects if o.name.startswith("w_cabin_roof")]
        for k, r in enumerate(roofs):
            if r.data.materials:
                m = r.data.materials[0].copy()
                r.data.materials[0] = m
                _recolour(m.name, [(at(0.1 + 0.08 * k), "#f7fbff"), (at(0.3 + 0.08 * k), "#8a4b2a")])
        rng = random.Random(8)
        snow = P.mat("hd_puff_snow", "#ffffff", 0.9, emit=0.3)
        for i in range(30):  # lumps of snow sliding off the edges and falling
            x = rng.uniform(-60, 60)
            y = 12 if rng.random() < 0.5 else -12
            s = 1 if y > 0 else -1
            ob = W.spheres(f"hd_lump{i}", snow, [(0, 0, 0, 0.9, 0.7, 0.5)], 2)
            t = at(rng.uniform(0.1, 0.6))
            key(ob, "location", t, (x, y, 7.0))
            key(ob, "location", t + 8, (x, y - s * 5.0, 4.6))
            key(ob, "location", t + 16, (x, y - s * 6.5, 0.4))
        _camera(scene, (-8.0, -38.0, 6.0), (2.0, -4.0, 4.5), 24, f0, f1, 0.25)
    elif stage == "skis":  # you try to ski... on grass: you stop dead
        done(["w_ground", "w_snowcap"])
        you = _hero((0.0, -20.0, 0.0), -math.pi / 2, f0)
        skis = P._mesh_object(
            "hd_skis",
            [(P.mat("hd_ski", "#e63946", 0.4), [((0.3, s * 0.25, 0.05), (2.6, 0.18, 0.08)) for s in (1, -1)])],
        )
        skis.parent = you.root
        for f, x in ((f0, -8.0), (at(0.35), 0.0), (at(0.45), 1.2)):
            key(you.root, "location", f, (x, -20.0, 0.0))
        key(you.root, "rotation_euler", at(0.45), (0, 0, -math.pi / 2))
        key(you.root, "rotation_euler", at(0.55), (0, 0.5, -math.pi / 2))  # tips forward as the skis stop
        key(you.root, "rotation_euler", at(0.7), (0, 0.1, -math.pi / 2))
        you.raise_arm(at(0.45), at(0.55), "L", hold=20)
        you.raise_arm(at(0.45), at(0.55), "R", hold=20)
        _camera(scene, (-4.0, -30.0, 2.4), (0.0, -20.0, 1.2), 26, f0, f1, 0.3)
    elif stage == "lake":  # the frozen lake melts in clouds of steam
        done(["w_ground", "w_snowcap"])
        melt(["w_lake_ice"], f0, at(0.7))
        _steam(lake, 26, f0, f1, 50)
        _camera(scene, (lake.x - 24, lake.y - 40, 5.0), (lake.x, lake.y, 1.5), 24, f0, f1, 0.25)
    elif stage == "flowers":  # grass and flowers everywhere
        done(["w_ground", "w_snowcap", "w_lake_ice"])
        _flowers(Vector((12, -14, 0)), 30, f0, f1)
        _camera(scene, (8.0, -22.0, 2.0), (26.0, -10.0, 1.0), 24, f0, f1, 0.25)
    elif stage == "mountains":  # even the mountains lose their snow
        done(["w_ground", "w_snowcap", "w_lake_ice"])
        melt(["hd_caps_snow"], f0, at(0.8))
        _camera(scene, (0.0, -20.0, 4.0), (0.0, 300.0, 90.0), 24, f0, f1, 0.2)
    else:  # "again": you switch it off... and it starts snowing again
        _dryer(DRYER)
        you = _hero((DRYER.x - 2.0, DRYER.y - 3.0, 0.0), -math.pi / 2, f0)
        you.raise_arm(at(0.1), at(0.25), "R", hold=8)
        _recolour("w_ground", [(f0, "#7cc25a"), (at(0.35), "#f2f6fa")])
        _snowfall(DRYER + Vector((4, 0, 0)), f0, f1)
        you.look_at(at(0.4), (DRYER.x, DRYER.y, 12))
        _camera(scene, (DRYER.x - 6.0, DRYER.y - 16.0, 4.0), (DRYER.x + 2.0, DRYER.y - 2.0, 3.5), 24, f0, f1, 0.25)
