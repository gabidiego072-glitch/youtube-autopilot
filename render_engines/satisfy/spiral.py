"""Glass marbles racing down a giant helter-skelter: a spiral slide that winds two and a half times round a wooden
pole, three times, more each time: 10 marbles, 100, then 400. Real rigid-body physics (Bullet): each marble rolls
down the banked track, rides up the outer wall as it speeds up, shoots off the bottom and rolls out over a round
tray. Every marble takes the colour of how far from the pole it ends up, so the tray finishes in rainbow rings.
The first marbles are already rolling in the first frame. Made Dec 16-17 for "cada día algo diferente".
"""

from __future__ import annotations

import colorsys
import math
import random

import bmesh
import bpy
from mathutils import Vector

from render_engines.satisfy.crush import _sphere_mesh
from render_engines.satisfy.galton import _clear, _mat, _rigid

FPS = 30
GRAV = 98.1  # same scale as the other kinds
MARBLES = (10, 100, 400)
SEGS = (6.0, 8.0, 13.0)  # seconds per round
FEED = (0.8, 3.0, 6.0)  # seconds the stream of marbles lasts in each round
R = 0.38  # marble radius
RC, WIDTH = 7.5, 3.4  # the track's centre radius and width
TOP_Z, BOT_Z, TURNS = 22.0, 3.2, 1.75
A0 = -math.pi / 2  # the track starts at the front, facing the camera: marbles show from the first frame
TRAY_R = 16.0
GAP_X = 70.0
RINGS = 6


def plan(seed: int) -> dict:
    return {"rounds": [f"{n} MARBLE" + ("S" if n > 1 else "") for n in MARBLES]}


def starts() -> list[int]:
    out, t = [], 0.0
    for s in SEGS:
        out.append(1 if t == 0 else round(t * FPS))
        t += s
    return out + [round(t * FPS)]


def _at(u: float):
    """Angle and floor height of the track's centre line, u from 0 (top) to 1 (bottom); it turns anticlockwise."""
    return A0 + 2 * math.pi * TURNS * u, TOP_Z + (BOT_Z - TOP_Z) * u


def _track(cx: float, shell, wood) -> None:
    """The spiral (one mesh: a banked floor, a low inner wall and a tall outer wall), the pole, the tray."""
    n = 360
    bm = bmesh.new()
    prof = [(-WIDTH / 2, 1.1), (-WIDTH / 2, 0.0), (WIDTH / 2, 0.35), (WIDTH / 2, 2.0)]  # (offset, height) across
    rows = []
    for j in range(n + 1):
        a, z = _at(j / n)
        rows.append([bm.verts.new((cx + (RC + o) * math.cos(a), (RC + o) * math.sin(a), z + h)) for o, h in prof])
    for j in range(n):
        for k in range(len(prof) - 1):
            bm.faces.new((rows[j][k], rows[j][k + 1], rows[j + 1][k + 1], rows[j + 1][k]))
    me = bpy.data.meshes.new(f"spiral{int(cx)}")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(f"spiral{int(cx)}", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(shell)
    _rigid(ob, "PASSIVE", "MESH", friction=0.05, bounce=0.15)
    ob.rigid_body.mesh_source = "BASE"
    ob.rigid_body.collision_margin = 0.02
    sol = ob.modifiers.new("shell", "SOLIDIFY")  # only for the picture
    sol.thickness, sol.offset = 0.25, -1.0
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=RC - WIDTH / 2 - 0.2, depth=TOP_Z + 3, location=(cx, 0, (TOP_Z + 3) / 2)
    )
    pole = bpy.context.object
    pole.data.materials.append(wood)
    _rigid(pole, "PASSIVE", "CYLINDER", friction=0.3, bounce=0.2)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=RC - WIDTH / 2 + 0.6, depth=2.5, location=(cx, 0, TOP_Z + 4.2))
    bpy.context.object.data.materials.append(_mat("roof", (0.6, 0.05, 0.05), rough=0.3))
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=TRAY_R, depth=0.4, location=(cx, 0, 0.2))
    floor = bpy.context.object
    floor.name = f"tray{int(cx)}"
    floor.data.materials.append(wood)
    _rigid(floor, "PASSIVE", "BOX", friction=0.5, bounce=0.2)
    floor.rigid_body.collision_shape = "CONVEX_HULL"
    rim_m = _mat("board", (0.25, 0.12, 0.05), rough=0.4)
    for k in range(48):
        a = 2 * math.pi * k / 48
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(cx + (TRAY_R + 0.2) * math.cos(a), (TRAY_R + 0.2) * math.sin(a), 0.8)
        )
        st = bpy.context.object
        st.name = f"rim{int(cx)}_{k}"
        st.scale = (0.4, 2 * math.pi * (TRAY_R + 0.4) / 48 + 0.1, 1.6)
        st.rotation_euler = (0, 0, a)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        st.data.materials.append(rim_m)
        _rigid(st, "PASSIVE", "BOX", friction=0.4, bounce=0.2)


def _ring_colour(k: int):
    rgb = colorsys.hsv_to_rgb(k / (RINGS - 1) * 0.78, 0.85, 0.9)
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
    shell = _mat("paint", (0.93, 0.93, 0.9), rough=0.2)  # a glossy cream slide: every marble shows on it
    wood = _mat("block", (0.45, 0.28, 0.14), rough=0.4)  # ash veneer (look.py scans it)
    mats = [_mat(f"glass_marble{k}", _ring_colour(k), rough=0.06) for k in range(RINGS)]
    mesh = _sphere_mesh("marble", R, 2, mats[0])
    rng = random.Random(seed)
    for i, n in enumerate(MARBLES):
        cx = i * GAP_X
        _track(cx, shell, wood)
        f0 = st[i]
        for b in range(n):
            ball = bpy.data.objects.new(f"ball{i}_{b}", mesh)
            sc.collection.objects.link(ball)
            ball.material_slots[0].link = "OBJECT"
            ball.material_slots[0].material = mats[rng.randrange(RINGS)]
            _rigid(ball, "ACTIVE", "SPHERE", friction=0.3, bounce=0.3)
            ball.rigid_body.mass = 0.02
            ball.rigid_body.linear_damping, ball.rigid_body.angular_damping = 0.2, 0.2
            ball.rigid_body.kinematic = True
            go = f0 + 2 + round(FEED[i] * FPS * b / max(1, n - 1))
            # dropped in at the top of the slide in 3 lanes, a little apart in time, already rolling down
            lane = b % 3
            a, z = _at(0.0)
            r = RC + (lane - 1) * 0.95
            x, y, zz = cx + r * math.cos(a), r * math.sin(a), z + R + 0.25 + 0.2 * lane
            ball.location = (x, y - 400, zz)  # waiting out of sight until its turn
            ball.keyframe_insert("location", frame=1)
            ball.keyframe_insert("rigid_body.kinematic", frame=1)
            tang = Vector((-math.sin(a), math.cos(a), (BOT_Z - TOP_Z) / (2 * math.pi * TURNS * RC))).normalized()
            prev = Vector((x, y, zz)) - tang * rng.uniform(0.18, 0.24)  # about 6 units/s down the slide
            ball.location = tuple(prev)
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
    _sort_rings(st, mats)
    return {"count": len(MARBLES), "rounds": p["rounds"], "frames": end, "fps": FPS}


def _sort_rings(st: list[int], mats) -> None:
    """Each marble gets the colour of how far from the pole it settles (the physics is untouched): a bullseye."""
    sc = bpy.context.scene
    for i, _n in enumerate(MARBLES):
        cx = i * GAP_X
        sc.frame_set(st[i + 1] - 2)
        landed = []
        for ob in [o for o in sc.objects if o.name.startswith(f"ball{i}_")]:
            v = ob.matrix_world.translation - Vector((cx, 0, 0))
            if v.xy.length <= TRAY_R + 0.5 and v.z <= 2.0:  # one still on the slide keeps its random colour
                landed.append((v.xy.length, ob))
        landed.sort(key=lambda d: d[0])
        for k, (_d, ob) in enumerate(landed):  # as many of each colour: the rings run red to violet outwards
            ob.material_slots[0].material = mats[k * RINGS // max(1, len(landed))]


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """A wooden 'clack' whenever a marble suddenly changes speed: a hit on the gutter, the tray or another marble."""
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
    """Soft light and a camera high in front of the funnel (a slow push in), with the count at the top."""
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
        aim.location = (cx, 0, TOP_Z * 0.5)
        aim.keyframe_insert("location", frame=f0)
        cam.location = (cx + 3, -46, TOP_Z + 9)
        cam.keyframe_insert("location", frame=f0)
        aim.location = (cx, 0, TOP_Z * 0.42)  # a slow push in
        aim.keyframe_insert("location", frame=f1 - 1)
        last = i == len(p["rounds"]) - 1
        cam.location = (cx + 2, -40, TOP_Z + 6)
        cam.keyframe_insert("location", frame=f1 - 1 - (75 if last else 0))
        if last:  # the end: up over the tray, onto the bullseye of coloured rings
            aim.keyframe_insert("location", frame=f1 - 76)
            aim.location = (cx, -9.0, 0.5)
            aim.keyframe_insert("location", frame=f1 - 1)
            cam.location = (cx + 1, -40, 30.0)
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
