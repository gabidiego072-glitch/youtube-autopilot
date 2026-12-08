"""Tennis balls bouncing down a long wooden staircase, three times, more each time: 1 ball, 12 balls, then 60.
Real rigid-body physics (Bullet), real tennis-ball bounce. The balls are already rolling off the top step in the first
frame (Dec 5: an idle first second makes people swipe). Made Dec 7 for "cada día algo diferente" (Dec 9).
"""

from __future__ import annotations

import math
import random

import bpy

from render_engines.satisfy.crush import _sphere_mesh
from render_engines.satisfy.galton import _clear, _mat, _rigid

FPS = 30
GRAV = 98.1  # same scale as the other kinds
STEPS = 12
RISE, RUN, WIDTH = 1.7, 2.8, 10.0  # one step (a real stair: 17 cm up, 28 cm deep)
BALL_R = 0.33  # a tennis ball: 6.7 cm across
SEG = 4.2
GAP_X = 160.0
BALLS = (1, 10, 100, 1000)  # Dec 8: absurd jumps, from 1 to 1000
SPEED = 9.0  # how fast they roll off the top step (Bullet keeps it once they are let go)
FELTS = {"yellow": "#d4e23a", "green": "#b9d83a"}
TOP = STEPS * RISE


def plan(seed: int) -> dict:
    return {"felt": sorted(FELTS)[seed % len(FELTS)], "rounds": [f"{n} BALL" + ("S" if n > 1 else "") for n in BALLS]}


def _linear(hexcol: str):
    h = hexcol.lstrip("#")
    return tuple(((int(h[i : i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4))


def _stairs(cx: float, wood, wall):
    """Steps going DOWN along +x, from the landing at the top to the floor; a wall on the far side."""
    for k in range(STEPS):
        h = TOP - k * RISE
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx + (k + 0.5) * RUN, 0, h / 2))
        st = bpy.context.object
        st.scale = (RUN, WIDTH, h)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)  # the grain is not stretched
        st.data.materials.append(wood)
        _rigid(st, "PASSIVE", "BOX", friction=0.6, bounce=0.6)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx - 4, 0, TOP / 2))  # the landing at the top
    land = bpy.context.object
    land.scale = (8, WIDTH, TOP)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    land.data.materials.append(wood)
    _rigid(land, "PASSIVE", "BOX", friction=0.6, bounce=0.6)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx + STEPS * RUN / 2, WIDTH / 2 + 0.3, TOP / 2 + 3))
    w = bpy.context.object
    w.scale = (STEPS * RUN + 16, 0.6, TOP + 6)
    w.data.materials.append(wall)
    _rigid(w, "PASSIVE", "BOX", friction=0.4, bounce=0.5)


def build(seed: int = 1) -> dict:
    _clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    p = plan(seed)
    end = round((0.1 + SEG * len(BALLS)) * FPS)
    sc.frame_start, sc.frame_end = 1, end
    sc.gravity = (0, 0, -GRAV)
    bpy.ops.rigidbody.world_add()
    rbw = sc.rigidbody_world
    rbw.substeps_per_frame, rbw.solver_iterations = 10, 10
    rbw.point_cache.frame_start, rbw.point_cache.frame_end = 1, end
    bpy.ops.mesh.primitive_plane_add(size=900, location=(GAP_X, 0, 0))
    fl = bpy.context.object
    fl.data.materials.append(_mat("floor", (0.3, 0.29, 0.28), rough=0.8))
    _rigid(fl, "PASSIVE", "BOX", friction=0.7, bounce=0.6)
    wood = _mat("stairs", (0.22, 0.11, 0.04), rough=0.3)  # varnished oak (the grain texture zigzags on risers)
    wall = _mat("wall", (0.6, 0.57, 0.52), rough=0.9)
    felt = _mat("felt", _linear(FELTS[p["felt"]]), rough=1.0)
    rng = random.Random(seed)
    for i, n in enumerate(BALLS):
        cx = i * GAP_X
        _stairs(cx, wood, wall)
        f0 = 1 if i == 0 else round((0.1 + SEG * i) * FPS)
        go = f0 + 3
        for b in range(n):
            ball = bpy.data.objects.new(f"ball{i}_{b}", _sphere_mesh(f"bm{i}_{b}", BALL_R, 3, felt))
            sc.collection.objects.link(ball)
            _rigid(ball, "ACTIVE", "SPHERE", friction=0.5, bounce=0.75)  # a tennis ball keeps ~3/4 of its bounce
            ball.rigid_body.mass = 0.06
            ball.rigid_body.kinematic = True
            # dropped in a loose cloud over the top steps, already falling and moving down the stairs
            x = cx + rng.uniform(-1.0, (3 if n > 5 else 1) * RUN)
            y = rng.uniform(-WIDTH / 2 + 1, WIDTH / 2 - 1)
            step = max(0, math.floor((x - cx) / RUN))
            z = TOP - step * RISE + BALL_R + rng.uniform(0.5, 3.5 + n / 25)  # a big crowd falls as a tall cloud
            v = SPEED * rng.uniform(0.8, 1.2)
            if i > 0:
                ball.location = (x, y - 400, z)
                ball.keyframe_insert("location", frame=1)
            ball.location = (x - 3 * v / FPS, y, z)
            ball.keyframe_insert("location", frame=f0)
            ball.keyframe_insert("rigid_body.kinematic", frame=f0)
            ball.location = (x, y, z)
            ball.keyframe_insert("location", frame=go)
            ball.rigid_body.kinematic = False
            ball.keyframe_insert("rigid_body.kinematic", frame=go + 1)
    for ob in sc.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT" if fc.data_path.endswith("kinematic") or kp.co.x < 2 else "LINEAR"
    bpy.ops.ptcache.bake_all(bake=True)
    return {"count": len(BALLS), "rounds": p["rounds"], "felt": p["felt"], "frames": end, "fps": FPS}


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """One soft 'tock' for every bounce: when a ball stops falling and starts going up again."""
    sc = bpy.context.scene
    balls = [o for o in sc.objects if o.name.startswith("ball")]
    events: list = []
    prev = prev2 = None
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        z = [o.matrix_world.translation.z for o in balls]
        if prev2 is not None:
            for a, b, c in zip(prev2, prev, z, strict=True):
                fall = a - b
                if fall > 0.08 and c - b > 0.02:  # was falling, now rising: a bounce
                    events.append([round((f - 1) / fps, 3), min(1.0, fall / 1.2), 0.0, "tock"])
        prev2, prev = prev, z
    return sorted(events), sc.frame_end


def stage(seed: int = 1, end: int | None = None) -> None:
    """Sky light, sun and a camera beside the stairs, cutting from round to round, with the count at the top."""
    sc = bpy.context.scene
    p = plan(seed)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.68, 0.85, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 4.0, math.radians(3)
    sun.rotation_euler = (math.radians(40), 0, math.radians(-30))
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 30, "VERTICAL", 36
    sc.camera = cam
    aim = bpy.data.objects.new("aim", None)
    sc.collection.objects.link(aim)
    track = cam.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    label_bg = _mat("label_bg", (0.15, 0.3, 0.28), rough=0.6)
    white = _mat("label", (1, 1, 1), emit=1.5)
    for i, label in enumerate(p["rounds"]):
        cx = i * GAP_X
        f0 = 1 if i == 0 else round((0.1 + SEG * i) * FPS)
        f1 = round((0.1 + SEG * (i + 1)) * FPS)
        # beside the stairs, close: it rides down the stairs with the balls (a crowd goes down slower: they bump
        # into each other), measured Dec 7
        speed = (20.0, 10.0, 7.0, 5.0)[i]
        for k in range(5):
            f = f0 + round((f1 - 1 - f0) * k / 4)
            ax = min(STEPS * RUN + 4, 2 + speed * (f - f0) / FPS)
            az = max(1.0, TOP - ax / RUN * RISE + 1)
            aim.location = (cx + ax, 0, az)
            aim.keyframe_insert("location", frame=f)
            cam.location = (cx + ax - 4, -17, az + 4)
            cam.keyframe_insert("location", frame=f)
        txt = bpy.data.curves.new(f"label{i}", "FONT")
        txt.body, txt.align_x, txt.size, txt.extrude = label, "CENTER", 1.1, 0.02
        t = bpy.data.objects.new(f"label{i}", txt)
        t.data.materials.append(white)
        sc.collection.objects.link(t)
        t.parent = cam
        t.location = (0, 6.2, -14)
        bg = bpy.data.objects.new(f"label_bg{i}", bpy.data.meshes.new(f"label_bg{i}"))
        bg.data.from_pydata(
            [(-2.8, -0.35, -0.05), (2.8, -0.35, -0.05), (2.8, 1.25, -0.05), (-2.8, 1.25, -0.05)], [], [(0, 1, 2, 3)]
        )
        bg.data.materials.append(label_bg)
        sc.collection.objects.link(bg)
        bg.parent = t
        for obj in [o for o in sc.objects if o.name.startswith(f"ball{i}_")]:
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
    for ob in (cam, aim):
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
