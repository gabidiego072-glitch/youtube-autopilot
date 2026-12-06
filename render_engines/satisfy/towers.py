"""A steel wrecking ball swinging through towers of wooden blocks (crossed layers of three, like the stacking-block
game), three times, each tower taller. Real rigid-body physics (Bullet), the blocks asleep until something hits them.
The ball is already swinging in the first frame (Dec 5: an idle first second makes people swipe). Made Dec 6 for
"cada día algo diferente" (Dec 8).
"""

from __future__ import annotations

import math
import random

import bpy

from render_engines.satisfy.crush import _sphere_mesh
from render_engines.satisfy.galton import _clear, _mat, _rigid, _wood

FPS = 30
GRAV = 98.1  # same scale as the other kinds
BL, BW, BH = 4.5, 1.5, 0.9  # a block: 3 x 1 x 0.6, like the real game's 7.5 x 2.5 x 1.5 cm
BALL_R = 2.4
ROPE = 40.0  # the ball hangs this far below its pivot
SWING = 0.75  # how far it swings, in radians
SEG = 4.2  # seconds per tower
GAP_X = 160.0
LAYERS = (8, 14, 20)  # 24, 42 and 60 blocks
HIT_AT = (0.15, 0.4, 0.4)  # seconds into each round when the ball reaches the tower (the first: the ball is
# already in the shot in frame 1)
WOODS = {"pine": ((0.75, 0.55, 0.32), (0.5, 0.32, 0.15)), "maple": ((0.82, 0.66, 0.45), (0.6, 0.44, 0.26))}


def plan(seed: int) -> dict:
    return {"wood": sorted(WOODS)[seed % len(WOODS)], "rounds": [f"{3 * n} BLOCKS" for n in LAYERS]}


def _floor():
    """A concrete floor: grey, slightly rough (Dec 3: "cosas más reales")."""
    bpy.ops.mesh.primitive_plane_add(size=900, location=(GAP_X, 0, 0))
    fl = bpy.context.object
    fl.data.materials.append(_mat("concrete", (0.32, 0.31, 0.3), rough=0.85))
    _rigid(fl, "PASSIVE", "BOX", friction=0.7, bounce=0.1)


def _block_mesh(wood):
    me = bpy.data.meshes.new("block")
    x, y, z = BL / 2, BW / 2, BH / 2
    v = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(v, [], f)
    me.materials.append(wood)
    return me


def _pivot(i: int):
    rows = LAYERS[i]
    low = 0.45 * rows * BH * 1.001  # the bottom of the swing: a little below the tower's middle
    return (i * GAP_X, 0.0, low + ROPE)


def _angle(t: float, hit: float) -> float:
    """The swing: a real pendulum's angle, 0 (straight down, at the tower) at HIT_AT."""
    w = math.sqrt(GRAV / ROPE)
    return SWING * math.sin(w * (t - hit))


def build(seed: int = 1) -> dict:
    _clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    p = plan(seed)
    end = round((0.1 + SEG * len(LAYERS)) * FPS)
    sc.frame_start, sc.frame_end = 1, end
    sc.gravity = (0, 0, -GRAV)
    bpy.ops.rigidbody.world_add()
    rbw = sc.rigidbody_world
    rbw.substeps_per_frame, rbw.solver_iterations = 10, 10
    rbw.point_cache.frame_start, rbw.point_cache.frame_end = 1, end
    _floor()
    light, dark = WOODS[p["wood"]]
    block = _block_mesh(_wood("block", light, dark, scale=3.0, rough=0.5))
    steel = _mat("steel", (0.25, 0.25, 0.27), rough=0.3, metal=1.0)
    rng = random.Random(seed)
    for i, rows in enumerate(LAYERS):
        cx = i * GAP_X
        for layer in range(rows):
            across = layer % 2  # each layer crosses the one under it: long side along y, blocks side by side along x
            for k in (-1, 0, 1):
                o = bpy.data.objects.new(f"blk{i}_{layer}_{k}", block)
                off = k * BW * 1.01
                o.location = (cx + (off if across else 0), 0 if across else off, BH / 2 + layer * BH * 1.001)
                o.rotation_euler = (0, 0, math.pi / 2 if across else 0)
                o.rotation_euler.z += rng.uniform(-0.01, 0.01)
                sc.collection.objects.link(o)
                _rigid(o, "ACTIVE", "BOX", friction=0.6, bounce=0.1)
                o.rigid_body.mass = 0.3
                o.rigid_body.collision_margin = 0.01
                o.rigid_body.use_deactivation = True
                o.rigid_body.use_start_deactivated = True  # asleep: the tower stands until it is hit
        pivot = _pivot(i)
        ball = bpy.data.objects.new(f"ball{i}", _sphere_mesh(f"ballm{i}", BALL_R, 4, steel))
        sc.collection.objects.link(ball)
        _rigid(ball, "ACTIVE", "SPHERE", friction=0.3, bounce=0.1)
        ball.rigid_body.kinematic = True  # a wrecking ball: nothing stops it, it swings on through
        cable = bpy.data.curves.new(f"cable{i}", "CURVE")
        cable.dimensions, cable.bevel_depth = "3D", 0.12
        sp = cable.splines.new("POLY")
        sp.points.add(1)
        sp.points[0].co, sp.points[1].co = (0, 0, 0, 1), (0, 0, ROPE, 1)
        co = bpy.data.objects.new(f"cable{i}", cable)
        co.data.materials.append(steel)
        sc.collection.objects.link(co)
        co.parent = ball
        f0 = 1 if i == 0 else round((0.1 + SEG * i) * FPS)
        f1 = round((0.1 + SEG * (i + 1)) * FPS)
        for f in range(f0, f1 + 1):
            t = (f - f0) / FPS
            a = _angle(t, HIT_AT[i])
            ball.location = (pivot[0] + ROPE * math.sin(a), pivot[1], pivot[2] - ROPE * math.cos(a))
            ball.rotation_euler = (0, -a, 0)  # the cable stays on the line to the pivot
            ball.keyframe_insert("location", frame=f)
            ball.keyframe_insert("rotation_euler", frame=f)
    bpy.ops.ptcache.bake_all(bake=True)
    return {"count": len(LAYERS), "rounds": p["rounds"], "wood": p["wood"], "frames": end, "fps": FPS}


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """The ball's hit, then the clatter of wooden blocks (how many move each frame)."""
    sc = bpy.context.scene
    blocks = [o for o in sc.objects if o.name.startswith("blk")]
    prev = None
    events: list = []
    hit: set = set()
    for f in range(1, sc.frame_end + 1, 2):
        sc.frame_set(f)
        pos = [o.matrix_world.translation.copy() for o in blocks]
        if prev is not None:
            moved = [o.name.split("_")[0] for o, a, b in zip(blocks, pos, prev, strict=True) if (a - b).length > 0.2]
            for r in set(moved) - hit:
                hit.add(r)
                events.append([round(f / fps, 3), 1.0, 0.0, "thud"])
            moving = len(moved)
            for k in range(min(3, (moving + 3) // 4)):
                events.append([round((f + k * 0.6) / fps, 3), min(1.0, moving / 20), 0.0, "block"])
        prev = pos
    return sorted(events), sc.frame_end


def stage(seed: int = 1, end: int | None = None) -> None:
    """Sky, sun and a camera beside the towers, cutting from tower to tower, with the count at the top."""
    sc = bpy.context.scene
    p = plan(seed)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.68, 0.85, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 4.0, math.radians(3)
    sun.rotation_euler = (math.radians(40), 0, math.radians(35))
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 40, "VERTICAL", 36
    sc.camera = cam
    label_bg = _mat("label_bg", (0.15, 0.3, 0.28), rough=0.6)
    white = _mat("label", (1, 1, 1), emit=1.5)
    for i, label in enumerate(p["rounds"]):
        cx, rows = i * GAP_X, LAYERS[i]
        top = rows * BH
        f0 = 1 if i == 0 else round((0.1 + SEG * i) * FPS)
        f1 = round((0.1 + SEG * (i + 1)) * FPS)
        dist = 14 + 1.6 * rows
        cam.location = (cx + 0.3 * dist, -dist, 0.5 * top + 2)
        cam.rotation_euler = (math.radians(86), 0, math.radians(17))
        cam.keyframe_insert("location", frame=f0)
        cam.keyframe_insert("rotation_euler", frame=f0)
        cam.location = (cx + 0.27 * dist, -0.88 * dist, 0.5 * top + 2)  # a slow push in
        cam.keyframe_insert("location", frame=f1 - 1)
        txt = bpy.data.curves.new(f"label{i}", "FONT")
        txt.body, txt.align_x, txt.size, txt.extrude = label, "CENTER", 1.1, 0.02
        t = bpy.data.objects.new(f"label{i}", txt)
        t.data.materials.append(white)
        sc.collection.objects.link(t)
        t.parent = cam
        t.location = (0, 3.6, -14)
        bg = bpy.data.objects.new(f"label_bg{i}", bpy.data.meshes.new(f"label_bg{i}"))
        bg.data.from_pydata([(-3.0, -0.35, -0.05), (3.0, -0.35, -0.05), (3.0, 1.25, -0.05), (-3.0, 1.25, -0.05)], [],
                            [(0, 1, 2, 3)])  # fmt: skip
        bg.data.materials.append(label_bg)
        sc.collection.objects.link(bg)
        bg.parent = t
        mine = [o for o in sc.objects if o.name.startswith((f"blk{i}_", f"ball{i}", f"cable{i}"))]
        for obj in mine:  # only this round's tower and ball are seen
            obj.hide_render = i > 0
            obj.keyframe_insert("hide_render", frame=1)
            obj.hide_render = False
            obj.keyframe_insert("hide_render", frame=f0)
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=f1)
        for obj in (t, bg):
            obj.visible_shadow = False
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=1)
            obj.hide_render = False
            obj.keyframe_insert("hide_render", frame=f0)
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=f1)
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
