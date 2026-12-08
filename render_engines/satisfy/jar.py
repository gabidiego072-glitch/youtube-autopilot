"""Marbles poured into a big glass jar, four times, more each time: 1 marble, 10, 100, then 1000, and the 1000 fill
the jar right up to the brim. Real rigid-body physics (Bullet). Every marble takes the colour of the layer it ends
up in, so the full jars finish as perfect rainbow stripes (Dec 8: "deberían al menos acabar perfectamente sorted
por colores"). The first marble is already falling in the first frame. Made Dec 8 for "cada día algo diferente"
(Dec 10).
"""

from __future__ import annotations

import colorsys
import math
import random

import bmesh
import bpy
from mathutils import Vector

from render_engines.satisfy.crush import _sphere_mesh
from render_engines.satisfy.galton import _clear, _glass, _mat, _rigid

FPS = 30
GRAV = 98.1  # same scale as the other kinds
MARBLES = (1, 10, 100, 1000)  # Dec 8: absurd jumps, from 1 to 1000
SEGS = (3.0, 3.5, 4.5, 7.0)  # seconds per round: a bigger pour takes longer to settle
POUR = (0.0, 0.5, 1.5, 3.6)  # seconds the stream of marbles lasts in each round
R = 0.5  # marble radius
JAR_R, JAR_H = 4.8, 14.5  # inside radius and height: 1000 marbles fill it nearly to the brim
GAP_X = 60.0
STAVES = 28
LAYERS = 7


def plan(seed: int) -> dict:
    return {"rounds": [f"{n} MARBLE" + ("S" if n > 1 else "") for n in MARBLES]}


def starts() -> list[int]:
    out, t = [], 0.0
    for s in SEGS:
        out.append(1 if t == 0 else round(t * FPS))
        t += s
    return out + [round(t * FPS)]


def _jar(cx: float, glass) -> None:
    """A glass jar on a wooden table: one visible glass shell; the physics uses invisible staves and a base."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=JAR_R + 0.15, depth=JAR_H, location=(cx, 0, JAR_H / 2))
    shell = bpy.context.object
    shell.name = f"jar{int(cx)}"
    bm_faces = shell.data.polygons
    top = max(bm_faces, key=lambda p: p.center.z)
    bm = bmesh.new()
    bm.from_mesh(shell.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[top.index]], context="FACES_ONLY")
    bm.to_mesh(shell.data)
    bm.free()
    # one thin glass surface (Dec 8: a Solidify shell rendered as black glass at 16 samples)
    for p in shell.data.polygons:
        p.use_smooth = True
    shell.data.materials.append(glass)
    for k in range(STAVES):
        a = 2 * math.pi * k / STAVES
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(cx + (JAR_R + 0.25) * math.cos(a), (JAR_R + 0.25) * math.sin(a), JAR_H / 2)
        )
        st = bpy.context.object
        st.name = f"stave{int(cx)}_{k}"
        st.scale = (0.5, 2 * math.pi * (JAR_R + 0.5) / STAVES + 0.2, JAR_H)
        st.rotation_euler = (0, 0, a)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        _rigid(st, "PASSIVE", "BOX", friction=0.3, bounce=0.4)
        st.hide_render = True
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, 0, 0.15))
    base = bpy.context.object
    base.name = f"jarbase{int(cx)}"
    base.scale = (2 * JAR_R + 1, 2 * JAR_R + 1, 0.3)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _rigid(base, "PASSIVE", "BOX", friction=0.4, bounce=0.4)
    base.hide_render = True


def _rainbow(k: int):
    rgb = colorsys.hsv_to_rgb(0.83 * k / (LAYERS - 1), 0.85, 0.9)  # red at the bottom -> violet at the top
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
    fl.data.materials.append(_mat("table", (0.25, 0.13, 0.06), rough=0.4))
    _rigid(fl, "PASSIVE", "BOX", friction=0.6, bounce=0.4)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(GAP_X * 1.5, 30, 20))
    wall = bpy.context.object
    wall.scale = (600, 1, 60)
    wall.data.materials.append(_mat("wall", (0.62, 0.58, 0.52), rough=0.9))
    glass = _glass("glass_jar", (0.92, 0.96, 1.0), 1.0)
    glass.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.2  # less milky sky in the glass
    mats = [_mat(f"glass_marble{k}", _rainbow(k), rough=0.06) for k in range(LAYERS)]
    mesh = _sphere_mesh("marble", R, 2, mats[0])
    rng = random.Random(seed)
    for i, n in enumerate(MARBLES):
        cx = i * GAP_X
        _jar(cx, glass)
        f0 = st[i]
        for b in range(n):
            ball = bpy.data.objects.new(f"ball{i}_{b}", mesh)
            sc.collection.objects.link(ball)
            ball.material_slots[0].link = "OBJECT"
            ball.material_slots[0].material = mats[rng.randrange(LAYERS)]
            _rigid(ball, "ACTIVE", "SPHERE", friction=0.3, bounce=0.1)
            ball.rigid_body.mass = 0.02
            ball.rigid_body.kinematic = True
            go = f0 + 2 + round(POUR[i] * FPS * b / max(1, n - 1))
            a, r = rng.uniform(0, 2 * math.pi), (1.3 if n > 10 else 0.8) * math.sqrt(rng.random())
            x, y = cx + r * math.cos(a), r * math.sin(a)
            z = JAR_H + 4 + rng.uniform(0, 2.5)
            ball.location = (x, y - 400, z)  # waiting out of sight until its turn
            ball.keyframe_insert("location", frame=1)
            ball.keyframe_insert("rigid_body.kinematic", frame=1)
            ball.location = (x, y, z + 1.5)
            ball.keyframe_insert("location", frame=go - 1)
            ball.location = (x, y, z)  # already moving down when it is let go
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
    _sort_layers(st, mats)
    return {"count": len(MARBLES), "rounds": p["rounds"], "frames": end, "fps": FPS}


def _sort_layers(st: list[int], mats) -> None:
    """Each marble gets the colour of the layer it settles in (the physics is untouched): rainbow stripes."""
    sc = bpy.context.scene
    for i, _n in enumerate(MARBLES):
        sc.frame_set(st[i + 1] - 2)
        cx = i * GAP_X
        balls = [o for o in sc.objects if o.name.startswith(f"ball{i}_")]
        out = [o for o in balls if (o.matrix_world.translation.xy - Vector((cx, 0))).length > JAR_R + 0.5]
        balls = [o for o in balls if o not in out]  # a marble that bounced out keeps its random colour
        balls.sort(key=lambda o: o.matrix_world.translation.z)
        for k, ob in enumerate(balls):
            ob.material_slots[0].material = mats[min(LAYERS - 1, k * LAYERS // max(1, len(balls)))]


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """One glassy 'clink' for every marble that hits the jar or the pile: when it suddenly stops falling."""
    sc = bpy.context.scene
    balls = [o for o in sc.objects if o.name.startswith("ball")]
    events: list = []
    prev = prev2 = None
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        z = [o.matrix_world.translation.z for o in balls]
        if prev2 is not None:
            for a, b, c in zip(prev2, prev, z, strict=True):
                fall, now = a - b, b - c
                if fall > 0.25 and now < fall * 0.4 and b < JAR_H + 1:  # was falling fast, now stopped: a hit
                    events.append([round((f - 1) / fps, 3), min(1.0, fall / 2.0), 0.0, "clink"])
        prev2, prev = prev, z
    return sorted(events), sc.frame_end


def stage(seed: int = 1, end: int | None = None) -> None:
    """Soft light and a camera in front of each jar (a slow push in), with the count at the top."""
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
        aim.location = (cx, 0, JAR_H * 0.55)
        aim.keyframe_insert("location", frame=f0)
        cam.location = (cx + 3, -36, JAR_H + 10)
        cam.keyframe_insert("location", frame=f0)
        cam.location = (cx + 1.5, -30, JAR_H + 8)  # a slow push in while the jar fills
        cam.keyframe_insert("location", frame=f1 - 1)
        aim.keyframe_insert("location", frame=f1 - 1)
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
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
        for fc in ob.animation_data.action.fcurves:  # a hard cut between jars, not a slide
            pts = fc.keyframe_points
            for k in range(1, len(pts), 2):
                pts[k].interpolation = "CONSTANT"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
