"""A bowling ball rolling into pyramids of soda cans, three times, each pyramid bigger: 10 cans, 21 cans, then 55.
Real rigid-body physics (Bullet), the cans asleep until something hits them. The ball is already rolling in the first
frame (Dec 5: an idle first second makes people swipe). Made Dec 6 for "cada día algo diferente".
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy

from render_engines.satisfy.crush import _sphere_mesh
from render_engines.satisfy.galton import _clear, _mat, _rigid, _wood

FPS = 30
GRAV = 98.1  # 10x scale, like the other kinds: Bullet is stable with big objects
CAN_R, CAN_H = 1.0, 3.7  # a real can's proportions (6.6 cm wide, 12.2 cm tall)
BALL_R = 3.3  # a bowling ball is about 3.3 times a can's radius
SEG = 4.2  # seconds per pyramid
GAP_X = 160.0  # the pyramids stand far apart in the same world
START_Y, SPEED = -20.0, 26.0  # where the ball is in the first frame, and how fast it is moved (Bullet then
# carries on at about 3x that: ~75 units/s, measured Dec 6)
ROWS = (4, 6, 10)  # 10, 21 and 55 cans
# can paint (linear RGB): real soda colours, one per video
PAINTS = {"red": (0.6, 0.02, 0.02), "blue": (0.02, 0.08, 0.45), "green": (0.02, 0.28, 0.06), "orange": (0.8, 0.22, 0.0)}
_EVENTS: list = []


def _floor():
    """A polished wooden lane, like a bowling alley (Dec 3: "cosas más reales")."""
    bpy.ops.mesh.primitive_plane_add(size=900, location=(GAP_X, 0, 0))
    fl = bpy.context.object
    fl.data.materials.append(_wood("lane", (0.62, 0.42, 0.22), (0.38, 0.22, 0.1), scale=6.0, rough=0.18))
    _rigid(fl, "PASSIVE", "BOX", friction=0.6, bounce=0.2)


def plan(seed: int) -> dict:
    return {"paint": sorted(PAINTS)[seed % len(PAINTS)], "rounds": [f"{r * (r + 1) // 2} CANS" for r in ROWS]}


def _can_mesh(paint, metal):
    """A can: painted side, bare aluminium top and bottom."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=CAN_R, radius2=CAN_R, depth=CAN_H)
    me = bpy.data.meshes.new("can")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(paint)
    me.materials.append(metal)
    for poly in me.polygons:
        poly.material_index = 1 if abs(poly.normal.z) > 0.9 else 0
        poly.use_smooth = abs(poly.normal.z) <= 0.9
    return me


def build(seed: int = 1) -> dict:
    _clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    p = plan(seed)
    end = round((0.1 + SEG * len(ROWS)) * FPS)
    sc.frame_start, sc.frame_end = 1, end
    sc.gravity = (0, 0, -GRAV)
    bpy.ops.rigidbody.world_add()
    rbw = sc.rigidbody_world
    rbw.substeps_per_frame, rbw.solver_iterations = 10, 10
    rbw.point_cache.frame_start, rbw.point_cache.frame_end = 1, end
    _floor()
    can = _can_mesh(_mat("paint", PAINTS[p["paint"]], rough=0.3, metal=0.6), _mat("alu", (0.8, 0.8, 0.82), 0.2, 1.0))
    ball_mat = _mat("ball", (0.02, 0.02, 0.03), rough=0.08)
    rng = random.Random(seed)
    _EVENTS.clear()
    for i, rows in enumerate(ROWS):
        cx = i * GAP_X
        step = 2 * CAN_R * 1.02
        for row in range(rows):  # bottom row first, each row one can shorter
            n = rows - row
            for k in range(n):
                o = bpy.data.objects.new(f"can{i}_{row}_{k}", can)
                o.location = (cx + (k - (n - 1) / 2) * step, 0.0, CAN_H / 2 + row * CAN_H * 1.001)
                sc.collection.objects.link(o)
                _rigid(o, "ACTIVE", "CYLINDER", friction=0.5, bounce=0.2)
                o.rigid_body.mass = 0.4
                o.rigid_body.use_deactivation = True
                o.rigid_body.use_start_deactivated = True  # asleep: the pyramid stands until it is hit
        ball = bpy.data.objects.new(f"ball{i}", _sphere_mesh(f"ballm{i}", BALL_R, 4, ball_mat))
        sc.collection.objects.link(ball)
        _rigid(ball, "ACTIVE", "SPHERE", friction=0.3, bounce=0.1)
        ball.rigid_body.mass = 60.0
        ball.rigid_body.kinematic = True  # moved by hand at first: it is already rolling when its shot starts
        f0 = 1 if i == 0 else round((0.1 + SEG * i) * FPS)
        go = f0 + 3  # moved by hand for three frames, at full speed, then let go
        aim = rng.uniform(-0.6, 0.6)
        if i > 0:  # waiting far away, out of sight, until its turn
            ball.location = (cx + aim, START_Y - 400, BALL_R)
            ball.keyframe_insert("location", frame=1)
        ball.location = (cx + aim, START_Y - 3 * SPEED / FPS, BALL_R)
        ball.keyframe_insert("location", frame=f0)
        ball.keyframe_insert("rigid_body.kinematic", frame=f0)
        ball.location = (cx + aim, START_Y, BALL_R)
        ball.keyframe_insert("location", frame=go)
        ball.rigid_body.kinematic = False  # then let go: Bullet keeps the speed it was moved at
        ball.keyframe_insert("rigid_body.kinematic", frame=go + 1)
    for ob in sc.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT" if fc.data_path.endswith("kinematic") or kp.co.x < 2 else "LINEAR"
    bpy.ops.ptcache.bake_all(bake=True)
    return {"count": len(ROWS), "rounds": p["rounds"], "paint": p["paint"], "frames": end, "fps": FPS}


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """The ball's hit, then the clatter of cans (how many move each frame)."""
    sc = bpy.context.scene
    cans = [o for o in sc.objects if o.name.startswith("can")]
    prev = None
    events = list(_EVENTS)
    hit: set = set()
    for f in range(1, sc.frame_end + 1, 2):
        sc.frame_set(f)
        pos = [o.matrix_world.translation.copy() for o in cans]
        if prev is not None:
            moved = [o.name.split("_")[0] for o, a, b in zip(cans, pos, prev, strict=True) if (a - b).length > 0.25]
            for r in set(moved) - hit:  # the first can of a pyramid to move: the ball has just hit it
                hit.add(r)
                events.append([round(f / fps, 3), 1.0, 0.0, "thud"])
            moving = len(moved)
            for k in range(min(3, (moving + 3) // 4)):
                events.append([round((f + k * 0.6) / fps, 3), min(1.0, moving / 20), 0.0, "can"])
        prev = pos
    return sorted(events), sc.frame_end


def stage(seed: int = 1, end: int | None = None) -> None:
    """Sky, sun and a low camera beside the lane, cutting from pyramid to pyramid, with the count at the top."""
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
        cx, rows = i * GAP_X, ROWS[i]
        top = rows * CAN_H
        f0 = 1 if i == 0 else round((0.1 + SEG * i) * FPS)
        f1 = round((0.1 + SEG * (i + 1)) * FPS)
        dist = 30 + 4.5 * rows
        cam.location = (cx + 0.45 * dist, -dist, 0.45 * top + 4)
        cam.rotation_euler = (math.radians(84), 0, math.radians(24))
        cam.keyframe_insert("location", frame=f0)
        cam.keyframe_insert("rotation_euler", frame=f0)
        cam.location = (cx + 0.4 * dist, -0.88 * dist, 0.45 * top + 4)  # a slow push in
        cam.keyframe_insert("location", frame=f1 - 1)
        txt = bpy.data.curves.new(f"label{i}", "FONT")
        txt.body, txt.align_x, txt.size, txt.extrude = label, "CENTER", 1.1, 0.02
        t = bpy.data.objects.new(f"label{i}", txt)
        t.data.materials.append(white)
        sc.collection.objects.link(t)
        t.parent = cam
        t.location = (0, 3.6, -14)
        bg = bpy.data.objects.new(f"label_bg{i}", bpy.data.meshes.new(f"label_bg{i}"))
        bg.data.from_pydata([(-2.6, -0.35, -0.05), (2.6, -0.35, -0.05), (2.6, 1.25, -0.05), (-2.6, 1.25, -0.05)], [],
                            [(0, 1, 2, 3)])  # fmt: skip
        bg.data.materials.append(label_bg)
        sc.collection.objects.link(bg)
        bg.parent = t
        # only this round's cans and ball are seen: the others (and balls rolled away) would show in the distance
        for obj in [o for o in sc.objects if o.name.startswith((f"can{i}_", f"ball{i}"))]:
            obj.hide_render = i > 0
            obj.keyframe_insert("hide_render", frame=1)
            obj.hide_render = False
            obj.keyframe_insert("hide_render", frame=f0)
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=f1)
        for obj in (t, bg):
            obj.visible_shadow = False  # the label rides with the camera: no shadow of it on the lane
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=1)
            obj.hide_render = False
            obj.keyframe_insert("hide_render", frame=f0)
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=f1)
    for fc in cam.animation_data.action.fcurves:  # a steady push; the jump to the next pyramid is one frame: a cut
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
