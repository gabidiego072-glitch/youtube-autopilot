"""1000 glass marbles vs a bowling ball on a giant brass balance. The bowling ball sits in the left pan, so the beam
rests tipped to the left; marbles pour into the right pan, faster and faster (the count at the top: 100, 500, 1000),
and only when the pile is as heavy as the ball does the beam swing over (wait for it). Real rigid-body physics
(Bullet): the beam and its two pans are one body on a hinge, every marble is its own ball. Marbles are already
pouring in the first frame. Made Dec 14 for Dec 16 ("cada día algo diferente", "cosas más reales").
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.satisfy.crush import _sphere_mesh
from render_engines.satisfy.galton import _clear, _mat, _rigid

FPS = 30
GRAV = 98.1  # same scale as the other kinds
N = 1000
R = 0.38  # marble radius
MARBLE_KG = 0.02
BALL_R = 3.0
BALL_KG = 0.78 * N * MARBLE_KG  # a little lighter than all the marbles: the beam tips near the end of the pour
ARM = 18.0  # pivot to each pan's centre
PIVOT_Z = 34.0
PAN = 13.0  # inside width of each square pan
PAN_DROP = 14.0  # the pans hang this far under the beam
WALL = 4.5
TILT = math.radians(9)  # how far the beam can swing either way
COUNTS = (100, 500, N)
TIMES = (0.0, 3.5, 8.5, 14.5)  # when the count passes 0, 100, 500 and 1000 (seconds)
TAIL = 4.0  # seconds after the last marble: the beam swings over and settles
COLOURS = [
    (0.65, 0.04, 0.03),
    (0.02, 0.18, 0.6),
    (0.03, 0.4, 0.08),
    (0.85, 0.5, 0.02),
    (0.55, 0.55, 0.58),
    (0.25, 0.03, 0.35),
]


def plan(seed: int) -> dict:
    return {"rounds": [f"{n} MARBLES" for n in COUNTS]}


def starts() -> list[int]:
    cuts = [1 + round(t * FPS) for t in TIMES[:-1]]
    return cuts + [1 + round((TIMES[-1] + TAIL) * FPS)]


def _drop_frame(b: int) -> int:
    """When marble b leaves the spout: evenly within each stretch of the count (100 in 3.5 s, 400 in 5 s...)."""
    edges = (0, *COUNTS)
    for k in range(len(COUNTS)):
        if b < edges[k + 1]:
            f = (b - edges[k]) / (edges[k + 1] - edges[k])
            return 2 + round((TIMES[k] + f * (TIMES[k + 1] - TIMES[k])) * FPS)
    return 2 + round(TIMES[-1] * FPS)


def _box(name, loc, size, mat, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(mat)
    if parent is not None:
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def _rod(name, a: Vector, b: Vector, r: float, mat, parent):
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=12, location=(a + b) / 2)
    ob = bpy.context.object
    ob.name = name
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    ob.data.materials.append(mat)
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def _balance(brass, dark, wood) -> bpy.types.Object:
    """The beam and both pans as ONE rigid body (a compound of boxes), hinged on the pivot; the post and base are
    still. Returns the beam."""
    sc = bpy.context.scene
    _box("base", (0, 0, 1.0), (16, 12, 2.0), wood)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=PIVOT_Z - 2.0, vertices=32, location=(0, 0, PIVOT_Z / 2 + 1))
    bpy.context.object.data.materials.append(brass)
    bpy.context.object.name = "post"
    beam = _box("beam", (0, 0, PIVOT_Z), (2 * ARM + 4, 1.6, 1.6), brass)
    _rigid(beam, "ACTIVE", "COMPOUND", friction=0.5, bounce=0.1)
    beam.rigid_body.mass = 6.0
    beam.rigid_body.angular_damping = 0.6
    parts = []
    for side in (-1, 1):
        cx = side * ARM
        fz = PIVOT_Z - PAN_DROP
        half = PAN / 2 + 0.3
        parts.append(_box(f"pan{side}", (cx, 0, fz), (PAN + 1.2, PAN + 1.2, 0.6), brass, beam))
        for k, (dx, dy, sx, sy) in enumerate(
            (
                (half, 0, 0.6, PAN + 1.2),
                (-half, 0, 0.6, PAN + 1.2),
                (0, half, PAN + 1.2, 0.6),
                (0, -half, PAN + 1.2, 0.6),
            )
        ):
            parts.append(_box(f"pan{side}_wall{k}", (cx + dx, dy, fz + WALL / 2), (sx, sy, WALL), brass, beam))
        for sx in (-1, 1):
            for sy in (-1, 1):
                top = Vector((cx, 0, PIVOT_Z))
                low = Vector((cx + sx * half, sy * half, fz + WALL))
                _rod(f"chain{side}{sx}{sy}", top, low, 0.12, dark, beam)
    for p in parts:
        _rigid(p, "ACTIVE", "BOX", friction=0.5, bounce=0.1)
        p.rigid_body.mass = 1.0
    # the hinge on the pivot, its axis along y; the beam can swing TILT either way
    hinge = bpy.data.objects.new("hinge", None)
    hinge.location = (0, 0, PIVOT_Z)
    hinge.rotation_euler = (math.pi / 2, 0, 0)
    sc.collection.objects.link(hinge)
    bpy.context.view_layer.objects.active = hinge
    hinge.select_set(True)
    bpy.ops.rigidbody.constraint_add(type="HINGE")
    c = hinge.rigid_body_constraint
    c.object1, c.object2 = beam, bpy.data.objects["post_anchor"]
    c.use_limit_ang_z, c.limit_ang_z_lower, c.limit_ang_z_upper = True, -2 * TILT, 0.0  # from its tipped start
    hinge.select_set(False)
    return beam


def build(seed: int = 1) -> dict:
    _clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    p = plan(seed)
    st = starts()
    end = st[-1]
    sc.frame_start, sc.frame_end = 1, end
    sc.gravity = (0, 0, -GRAV)
    bpy.ops.rigidbody.world_add()
    rbw = sc.rigidbody_world
    rbw.substeps_per_frame, rbw.solver_iterations = 10, 14
    rbw.point_cache.frame_start, rbw.point_cache.frame_end = 1, end
    # a workshop: concrete floor, a plaster wall
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, 0))
    fl = bpy.context.object
    fl.data.materials.append(_mat("concrete", (0.32, 0.31, 0.3), rough=0.8))
    _rigid(fl, "PASSIVE", "BOX", friction=0.6, bounce=0.2)
    _box("backwall", (0, 60, 40), (600, 1, 80), _mat("wall", (0.58, 0.55, 0.5), rough=0.9))
    brass = _mat("brass", (0.8, 0.55, 0.22), rough=0.22, metal=1.0)
    dark = _mat("steel", (0.2, 0.2, 0.22), rough=0.35, metal=1.0)
    wood = _mat("block", (0.45, 0.28, 0.14), rough=0.4)
    anchor = _box("post_anchor", (0, 0, PIVOT_Z), (0.2, 0.2, 0.2), dark)
    anchor.hide_render = True
    _rigid(anchor, "PASSIVE", "BOX")
    beam = _balance(brass, dark, wood)
    # start tipped to the left (the bowling ball's side down)
    beam.rotation_euler = (0, -TILT, 0)
    bpy.context.view_layer.update()
    # the bowling ball in the left pan
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=BALL_R)
    ball = bpy.context.object
    ball.name = "bowling"
    left = beam.matrix_world @ Vector((-ARM, 0, -PAN_DROP + 0.3 + BALL_R + 0.05))
    ball.location = left
    for poly in ball.data.polygons:
        poly.use_smooth = True
    ball.data.materials.append(_mat("ball", (0.05, 0.08, 0.35), rough=0.1))
    _rigid(ball, "ACTIVE", "SPHERE", friction=0.6, bounce=0.05)
    ball.rigid_body.mass = BALL_KG
    ball.rigid_body.angular_damping = 0.5
    # the marbles, dropped one by one from a spout over the right pan
    mats = [_mat(f"glass_marble{k}", c, rough=0.06) for k, c in enumerate(COLOURS)]
    mesh = _sphere_mesh("marble", R, 2, mats[0])
    rng = random.Random(seed)
    right = beam.matrix_world @ Vector((ARM, 0, -PAN_DROP))
    for b in range(N):
        m = bpy.data.objects.new(f"ball_{b}", mesh)
        sc.collection.objects.link(m)
        m.material_slots[0].link = "OBJECT"
        m.material_slots[0].material = mats[rng.randrange(len(mats))]
        _rigid(m, "ACTIVE", "SPHERE", friction=0.3, bounce=0.25)
        m.rigid_body.mass = MARBLE_KG
        m.rigid_body.linear_damping, m.rigid_body.angular_damping = 0.1, 0.3
        m.rigid_body.kinematic = True
        go = _drop_frame(b)
        slot = b % 25  # a 5 x 5 spout: two marbles never start inside each other
        x = right.x + (slot % 5 - 2) * 1.0 + rng.uniform(-0.08, 0.08)
        y = (slot // 5 - 2) * 1.0 + rng.uniform(-0.08, 0.08)
        z = PIVOT_Z + 4.0
        m.location = (x, y - 400, z)  # waiting out of sight until its turn
        m.keyframe_insert("location", frame=1)
        m.keyframe_insert("rigid_body.kinematic", frame=1)
        m.location = (x, y, z + 0.6)
        m.keyframe_insert("location", frame=go - 1)
        m.location = (x, y, z)
        m.keyframe_insert("location", frame=go)
        m.rigid_body.kinematic = False
        m.keyframe_insert("rigid_body.kinematic", frame=go + 1)
    for ob in sc.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT" if fc.data_path.endswith("kinematic") or kp.co.x < 2 else "LINEAR"
                if not fc.data_path.endswith("kinematic"):
                    fc.keyframe_points[0].interpolation = "CONSTANT"
    bpy.ops.ptcache.bake_all(bake=True)
    return {"count": len(COUNTS), "rounds": p["rounds"], "frames": end, "fps": FPS, "tip": tip_frame()}


def tip_frame() -> int | None:
    """The frame the beam crosses level on its way over to the right (None if it never does)."""
    sc = bpy.context.scene
    beam = bpy.data.objects["beam"]
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        if beam.matrix_world.to_euler().y > 0.0:
            return f
    return None


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """A glass 'clink' whenever a marble suddenly changes speed, and a heavy metal thud when the beam hits its stop."""
    sc = bpy.context.scene
    balls = [o for o in sc.objects if o.name.startswith("ball_")]
    beam = bpy.data.objects["beam"]
    events: list = []
    prev = prev2 = None
    ang = []
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        ang.append(beam.matrix_world.to_euler().y)
        p = [o.matrix_world.translation.copy() for o in balls]
        if prev2 is not None:
            n = 0
            for a, b, c in zip(prev2, prev, p, strict=True):
                if abs(b.y) > 300:
                    continue
                v1, v2 = b - a, c - b
                dv = (v2 - v1).length
                if dv > 0.4 and v1.length > 0.2 and n < 6:
                    events.append([round((f - 1) / fps, 3), min(1.0, dv / 2.0), 0.3, "clink"])
                    n += 1
        prev2, prev = prev, p
    for f in range(2, len(ang) - 1):
        w0, w1 = ang[f] - ang[f - 1], ang[f + 1] - ang[f]
        if w0 > 0.004 and w1 < w0 * 0.3 and ang[f] > TILT * 0.8:
            events.append([round(f / fps, 3), 1.0, 0.2, "steel"])
    return sorted(events), sc.frame_end


def stage(seed: int = 1, end: int | None = None) -> None:
    """Warm workshop light, a camera in front of the balance (a slow push in, a different angle at each count),
    the count at the top."""
    sc = bpy.context.scene
    p = plan(seed)
    st = starts()
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    rgb = w.node_tree.nodes.new("ShaderNodeRGB")  # linked: look.sky keeps this an indoor room (no outdoor sky)
    rgb.outputs[0].default_value = (0.3, 0.28, 0.26, 1)
    w.node_tree.links.new(rgb.outputs[0], w.node_tree.nodes["Background"].inputs[0])
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 3.0, math.radians(8)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    sc.collection.objects.link(sun)
    lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA"))
    lamp.data.energy, lamp.data.size, lamp.data.color = 90000.0, 30.0, (1.0, 0.88, 0.7)
    lamp.location = (-30, -40, 80)
    lamp.rotation_euler = (math.radians(35), math.radians(-20), 0)
    sc.collection.objects.link(lamp)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 35, "VERTICAL", 36
    sc.camera = cam
    aim = bpy.data.objects.new("aim", None)
    sc.collection.objects.link(aim)
    aim.location = (2, 0, PIVOT_Z - 7)
    track = cam.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    label_bg = _mat("label_bg", (0.15, 0.3, 0.28), rough=0.6)
    white = _mat("label", (1, 1, 1), emit=1.5)
    views = ((6, -96, 58), (18, -90, 56), (-6, -98, 52))  # high: you see into both pans
    for i, label in enumerate(p["rounds"]):
        f0, f1 = st[i], st[i + 1]
        x, y, z = views[i]
        cam.location = (x, y, z)
        cam.keyframe_insert("location", frame=f0)
        cam.location = (0.9 * x, 0.88 * y, z)  # a slow push in
        cam.keyframe_insert("location", frame=f1 - 1)
        txt = bpy.data.curves.new(f"label{i}", "FONT")
        txt.body, txt.align_x, txt.size, txt.extrude = label, "CENTER", 1.1, 0.02
        t = bpy.data.objects.new(f"label{i}", txt)
        t.data.materials.append(white)
        sc.collection.objects.link(t)
        t.parent = cam
        t.location = (0, 4.9, -14)
        bg = bpy.data.objects.new(f"label_bg{i}", bpy.data.meshes.new(f"label_bg{i}"))
        bg.data.from_pydata(
            [(-3.2, -0.35, -0.05), (3.2, -0.35, -0.05), (3.2, 1.25, -0.05), (-3.2, 1.25, -0.05)], [], [(0, 1, 2, 3)]
        )
        bg.data.materials.append(label_bg)
        sc.collection.objects.link(bg)
        bg.parent = t
        for obj in (t, bg):
            obj.visible_shadow = False
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=1)
            obj.hide_render = False
            obj.keyframe_insert("hide_render", frame=f0)
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=f1)
    for fc in cam.animation_data.action.fcurves:
        pts = fc.keyframe_points
        for kp in pts:
            kp.interpolation = "LINEAR"
        for k in range(1, len(pts), 2):  # a hard cut between rounds
            pts[k].interpolation = "CONSTANT"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
