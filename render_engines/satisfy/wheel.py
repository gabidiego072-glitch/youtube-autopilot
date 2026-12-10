"""A big wooden paddle wheel turned by falling marbles, four times, more each time: 1 marble, 10, 100, then 1000.
Real rigid-body physics (Bullet): the wheel is free on its axle (a hinge), the marbles pour out of a chute onto its
paddles and push it round, faster and faster the more of them there are, then tumble off into a long box below.
Every marble takes the colour of where it ends up along the box, so the box finishes as a rainbow from left to
right (Dec 8: "deberían al menos acabar perfectamente sorted por colores"). The first marble is already falling in
the first frame. Made Dec 10 for "cada día algo diferente" (Dec 12).
"""

from __future__ import annotations

import colorsys
import math
import random

import bpy
from mathutils import Vector

from render_engines.satisfy.crush import _sphere_mesh
from render_engines.satisfy.galton import _clear, _mat, _rigid

FPS = 30
GRAV = 98.1  # same scale as the other kinds
MARBLES = (1, 10, 100, 1000)
SEGS = (3.5, 4.5, 6.5, 12.0)  # seconds per round
FEED = (0.0, 1.0, 3.0, 7.0)  # seconds the stream of marbles lasts in each round
R = 0.38  # marble radius
AX_Z = 14.0  # the axle's height
HUB_R, PADDLE_R = 1.4, 6.0  # the hub and the paddles' tips
PADDLES = 8
DEPTH = 1.6  # half the depth (along y) of the wheel, the chute and the box
BOX_W = 15.0  # half the box's length
GAP_X = 60.0
SECTORS = 12


def plan(seed: int) -> dict:
    return {"rounds": [f"{n} MARBLE" + ("S" if n > 1 else "") for n in MARBLES]}


def starts() -> list[int]:
    out, t = [], 0.0
    for s in SEGS:
        out.append(1 if t == 0 else round(t * FPS))
        t += s
    return out + [round(t * FPS)]


def _box(name, loc, size, mat, shape="BOX", kind="PASSIVE", friction=0.4, bounce=0.2, show=True):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        ob.data.materials.append(mat)
    if kind:
        _rigid(ob, kind, shape, friction=friction, bounce=bounce)
    if not show:
        ob.visible_camera = ob.visible_shadow = False
    return ob


def _wheel(cx: float, wood, paint, steel):
    """The paddle wheel: one rigid body (a compound of a hub and 8 paddles) hinged on a fixed axle."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=HUB_R, depth=2 * DEPTH, location=(cx, 0, AX_Z))
    hub = bpy.context.object
    hub.name = f"wheel{int(cx)}"
    hub.rotation_euler = (math.pi / 2, 0, 0)
    hub.data.materials.append(paint)
    _rigid(hub, "ACTIVE", "COMPOUND", friction=0.4, bounce=0.1)
    hub.rigid_body.mass = 0.6
    hub.rigid_body.angular_damping, hub.rigid_body.linear_damping = 0.15, 0.0
    sub = _box(f"wheel{int(cx)}_hubshape", (cx, 0, AX_Z), (2 * HUB_R, 2 * DEPTH, 2 * HUB_R), None, "CYLINDER",
               "ACTIVE")  # fmt: skip
    sub.visible_camera = sub.visible_shadow = False
    sub.parent = hub
    sub.matrix_parent_inverse = hub.matrix_world.inverted()
    length = PADDLE_R - HUB_R + 0.3
    for k in range(PADDLES):
        a = 2 * math.pi * k / PADDLES + math.pi / PADDLES
        mid = (HUB_R + PADDLE_R) / 2
        p = _box(f"wheel{int(cx)}_paddle{k}", (cx + mid * math.cos(a), 0, AX_Z + mid * math.sin(a)),
                 (length, 2 * DEPTH - 0.1, 0.3), wood, "BOX", "ACTIVE")  # fmt: skip
        p.rotation_euler = (0, -a, 0)
        bpy.context.view_layer.update()
        p.parent = hub
        p.matrix_parent_inverse = hub.matrix_world.inverted()
    for s in (-1, 1):  # round side plates (just for the look), the axle and the two posts
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=HUB_R + 1.2, depth=0.15, location=(cx, s * DEPTH, AX_Z))
        plate = bpy.context.object
        plate.rotation_euler = (math.pi / 2, 0, 0)
        plate.data.materials.append(paint)
        bpy.context.view_layer.update()
        plate.parent = hub
        plate.matrix_parent_inverse = hub.matrix_world.inverted()
        _box(f"post{int(cx)}{s}", (cx, s * (DEPTH + 0.6), AX_Z / 2), (0.7, 0.5, AX_Z), wood, kind=None)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.3, depth=2 * DEPTH + 1.6, location=(cx, 0, AX_Z))
    axle = bpy.context.object
    axle.rotation_euler = (math.pi / 2, 0, 0)
    axle.data.materials.append(steel)
    anchor = bpy.data.objects.new(f"hinge{int(cx)}", None)
    bpy.context.scene.collection.objects.link(anchor)
    anchor.location = (cx, 0, AX_Z)
    anchor.rotation_euler = (math.pi / 2, 0, 0)  # the hinge turns about the anchor's z: the y axis here
    bpy.context.view_layer.objects.active = anchor
    bpy.ops.rigidbody.constraint_add(type="HINGE")
    c = anchor.rigid_body_constraint
    c.object1, c.object2 = axle, hub
    _rigid(axle, "PASSIVE", "CYLINDER")
    axle.rigid_body.collision_collections[0] = False
    axle.rigid_body.collision_collections[19] = True  # nothing else is in this collection: it never touches
    return hub


def _scenery(cx: float, wood, board) -> None:
    """The chute the marbles pour out of (right of the axle), the long box below and invisible side walls."""
    chute_x = cx + (HUB_R + PADDLE_R) / 2 + 0.4
    _box(f"chute{int(cx)}", (chute_x, 0, AX_Z + 9.0), (2.4, 2 * DEPTH + 0.6, 0.3), board)
    for s in (-1, 1):
        _box(f"chute{int(cx)}w{s}", (chute_x + s * 1.35, 0, AX_Z + 9.6), (0.3, 2 * DEPTH + 0.6, 1.5), board)
    bz = 0.2
    _box(f"box{int(cx)}", (cx, 0, bz), (2 * BOX_W, 2 * DEPTH, 0.4), wood, friction=0.5)
    for s in (-1, 1):
        _box(f"box{int(cx)}end{s}", (cx + s * (BOX_W + 0.2), 0, 2.2), (0.4, 2 * DEPTH, 4.0), board)
        _box(f"box{int(cx)}side{s}", (cx, s * (DEPTH + 0.2), 2.2), (2 * BOX_W, 0.4, 4.0), board, show=s > 0)
        # tall clear walls front and back (physics only) so nothing leaves the wheel's plane
        _box(f"wall{int(cx)}{s}", (cx, s * (DEPTH + 0.3), 15.0), (2 * BOX_W, 0.2, 22.0), None, show=False)


def _rainbow(k: int):
    rgb = colorsys.hsv_to_rgb(k / SECTORS, 0.85, 0.9)
    return tuple(c**2.2 for c in rgb)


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
    rbw.substeps_per_frame, rbw.solver_iterations = 10, 12
    rbw.point_cache.frame_start, rbw.point_cache.frame_end = 1, end
    bpy.ops.mesh.primitive_plane_add(size=600, location=(GAP_X * 1.5, 0, 0))
    fl = bpy.context.object
    fl.data.materials.append(_mat("floor", (0.3, 0.29, 0.28), rough=0.8))
    _rigid(fl, "PASSIVE", "BOX", friction=0.6, bounce=0.3)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(GAP_X * 1.5, 30, 20))
    wall = bpy.context.object
    wall.scale = (600, 1, 60)
    wall.data.materials.append(_mat("wall", (0.62, 0.58, 0.52), rough=0.9))
    paint = _mat("press_paint", (0.55, 0.06, 0.04), rough=0.2)  # a glossy red hub and side plates
    wood = _mat("block", (0.45, 0.28, 0.14), rough=0.4)  # ash veneer (look.py scans it)
    board = _mat("board", (0.25, 0.12, 0.05), rough=0.4)
    steel = _mat("steel", (0.6, 0.6, 0.62), rough=0.25, metal=0.9)
    mats = [_mat(f"glass_marble{k}", _rainbow(k), rough=0.06) for k in range(SECTORS)]
    mesh = _sphere_mesh("marble", R, 2, mats[0])
    rng = random.Random(seed)
    for i, n in enumerate(MARBLES):
        cx = i * GAP_X
        _wheel(cx, wood, paint, steel)
        _scenery(cx, wood, board)
        f0 = st[i]
        chute_x = cx + (HUB_R + PADDLE_R) / 2 + 0.4
        for b in range(n):
            ball = bpy.data.objects.new(f"ball{i}_{b}", mesh)
            sc.collection.objects.link(ball)
            ball.material_slots[0].link = "OBJECT"
            ball.material_slots[0].material = mats[rng.randrange(SECTORS)]
            _rigid(ball, "ACTIVE", "SPHERE", friction=0.3, bounce=0.3)
            ball.rigid_body.mass = 0.02
            ball.rigid_body.linear_damping, ball.rigid_body.angular_damping = 0.05, 0.2
            ball.rigid_body.kinematic = True
            go = f0 + 2 + round(FEED[i] * FPS * b / max(1, n - 1))
            # out of the chute from 12 slots used in turn, already falling fast (two never start inside each other)
            slot = b % 12
            x = chute_x + 0.7 * (slot % 3 - 1) + rng.uniform(-0.05, 0.05)
            y = 0.7 * (slot // 3) - 1.05
            zz = AX_Z + 7.6 + 0.5 * (slot % 2)
            ball.location = (x, y - 400, zz)  # waiting out of sight until its turn
            ball.keyframe_insert("location", frame=1)
            ball.keyframe_insert("rigid_body.kinematic", frame=1)
            ball.location = (x, y, zz + 0.6)
            ball.keyframe_insert("location", frame=go - 1)
            ball.location = (x, y, zz)
            ball.keyframe_insert("location", frame=go)
            ball.rigid_body.kinematic = False
            ball.keyframe_insert("rigid_body.kinematic", frame=go + 1)
    for ob in sc.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT" if fc.data_path.endswith("kinematic") or kp.co.x < 2 else "LINEAR"
                if not fc.data_path.endswith("kinematic"):
                    fc.keyframe_points[0].interpolation = "CONSTANT"
    bpy.ops.ptcache.bake_all(bake=True)
    _sort_rainbow(st, mats)
    return {"count": len(MARBLES), "rounds": p["rounds"], "frames": end, "fps": FPS}


def _sort_rainbow(st: list[int], mats) -> None:
    """Each marble gets the colour of where it settles along the box (the physics is untouched): a rainbow."""
    sc = bpy.context.scene
    for i, _n in enumerate(MARBLES):
        cx = i * GAP_X
        sc.frame_set(st[i + 1] - 2)
        for ob in [o for o in sc.objects if o.name.startswith(f"ball{i}_")]:
            v = ob.matrix_world.translation - Vector((cx, 0, 0))
            if abs(v.x) > BOX_W + 0.5 or v.z > 6.0:
                continue  # one that bounced out (or is still on the wheel) keeps its random colour
            k = min(SECTORS - 1, max(0, int((v.x + BOX_W) / (2 * BOX_W) * SECTORS)))
            ob.material_slots[0].material = mats[k]


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """A wooden 'clack' whenever a marble suddenly changes speed: a hit on a paddle, the box or another marble."""
    sc = bpy.context.scene
    balls = [o for o in sc.objects if o.name.startswith("ball")]
    events: list = []
    prev = prev2 = None
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        p = [o.matrix_world.translation.copy() for o in balls]
        if prev2 is not None:
            for a, b, c in zip(prev2, prev, p, strict=True):
                if abs(b.y) > 300:
                    continue
                v1, v2 = b - a, c - b
                dv = (v2 - v1).length
                if dv > 0.35 and v1.length > 0.15:
                    events.append([round((f - 1) / fps, 3), min(1.0, dv / 1.5), 0.0, "clink"])
        prev2, prev = prev, p
    return sorted(events), sc.frame_end


def stage(seed: int = 1, end: int | None = None) -> None:
    """Soft light and a camera in front of the wheel (a slow push in), with the count at the top."""
    sc = bpy.context.scene
    p = plan(seed)
    st = starts()
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.72, 0.68, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 3.5, math.radians(6)
    sun.rotation_euler = (math.radians(45), 0, math.radians(-35))
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 35, "VERTICAL", 36
    sc.camera = cam
    aim = bpy.data.objects.new("aim", None)
    sc.collection.objects.link(aim)
    track = cam.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    label_bg = _mat("label_bg", (0.15, 0.3, 0.28), rough=0.6)
    white = _mat("label", (1, 1, 1), emit=1.5)
    for i, label in enumerate(p["rounds"]):
        cx = i * GAP_X
        f0, f1 = st[i], st[i + 1]
        aim.location = (cx + 1.5, 0, AX_Z * 0.68)
        aim.keyframe_insert("location", frame=f0)
        cam.location = (cx + 3, -44, AX_Z + 2)
        cam.keyframe_insert("location", frame=f0)
        aim.location = (cx + 1.5, 0, AX_Z * 0.66)  # a slow push in
        aim.keyframe_insert("location", frame=f1 - 1)
        last = i == len(p["rounds"]) - 1
        cam.location = (cx + 2, -39, AX_Z + 1.5)
        cam.keyframe_insert("location", frame=f1 - 1 - (75 if last else 0))
        if last:  # the end: down onto the rainbow in the box
            aim.keyframe_insert("location", frame=f1 - 76)
            aim.location = (cx, 0.0, 2.5)
            aim.keyframe_insert("location", frame=f1 - 1)
            cam.location = (cx + 1, -30, 6.0)
            cam.keyframe_insert("location", frame=f1 - 1)
        txt = bpy.data.curves.new(f"label{i}", "FONT")
        txt.body, txt.align_x, txt.size, txt.extrude = label, "CENTER", 1.1, 0.02
        t = bpy.data.objects.new(f"label{i}", txt)
        t.data.materials.append(white)
        sc.collection.objects.link(t)
        t.parent = cam
        t.location = (0, 6.2, -14)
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
    for ob in (cam, aim):
        for fc in ob.animation_data.action.fcurves:
            pts = fc.keyframe_points
            cuts = {st[k + 1] - 1 for k in range(len(st) - 2)}
            for kp in pts:
                kp.interpolation = "CONSTANT" if round(kp.co.x) in cuts else "LINEAR"  # a hard cut between rounds
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
