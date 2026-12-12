"""The break shot on a pool table, three times, each rack bigger: 15 balls (a real rack), 105, then 1035. The white
cue ball is already rolling in the first frame and smashes into the point of the triangle; the balls scatter over the
green cloth and bounce off the wooden cushions. Real pool balls (glossy solids and stripes, the black 8) and real
rigid-body physics (Bullet), the rack asleep until it is hit. Made Dec 12 for Dec 14 ("cada día algo diferente",
"cosas más reales").
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy

from render_engines.satisfy.galton import _clear, _mat, _rigid

FPS = 30
GRAV = 98.1  # 10x scale, like the other kinds
R = 2.86  # a pool ball is 57 mm across
ROWS = (5, 14, 45)  # 15, 105 and 1035 balls
SEGS = (4.0, 5.0, 7.0)  # seconds per break
SPEED = (110.0, 380.0, 900.0)  # cue ball speed (units/s): a hard break is about 10 m/s; the big racks get a
# much harder shot so the break reaches deep into the triangle
GAP_X = 500.0
# the real ball colours (linear RGB): 1 yellow, 2 blue, 3 red, 4 purple, 5 orange, 6 green, 7 maroon
COLOURS = (
    (0.9, 0.6, 0.02),
    (0.01, 0.05, 0.5),
    (0.6, 0.01, 0.01),
    (0.12, 0.02, 0.3),
    (0.9, 0.2, 0.01),
    (0.01, 0.25, 0.06),
    (0.25, 0.02, 0.02),
)


def plan(seed: int) -> dict:
    return {"rounds": [f"{r * (r + 1) // 2} BALLS" for r in ROWS]}


def starts() -> list[int]:
    out, t = [], 0.0
    for s in SEGS:
        out.append(1 if t == 0 else round(t * FPS))
        t += s
    return out + [round(t * FPS)]


def _ball_mesh(name: str, colour, white, stripe: bool):
    """A ball: a solid colour, or white with a wide coloured band round its middle (a stripe)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=R)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(colour)
    me.materials.append(white)
    for p in me.polygons:
        p.use_smooth = True
        p.material_index = 1 if stripe and abs(p.center.z) > 0.45 * R else 0
    return me


def _table(cx: float, rows: int, near: float, cloth, wood) -> tuple[float, float]:
    """The cloth (a passive floor) and four wooden cushions round a table sized to the rack, reaching back `near`
    units behind its point so the cue ball starts on the cloth."""
    w = max(140.0, rows * 2 * R * 2.4)
    far = max(120.0, rows * 2 * R * 2.2)
    d = near + far
    y0 = (far - near) / 2
    bpy.ops.mesh.primitive_plane_add(size=1, location=(cx, y0, 0))
    fl = bpy.context.object
    fl.name = f"cloth{int(cx)}"
    fl.scale = (w, d, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    fl.data.materials.append(cloth)
    _rigid(fl, "PASSIVE", "BOX", friction=0.25, bounce=0.3)
    for k, (loc, size) in enumerate(
        (
            ((cx - w / 2 - 3, y0, 2.0), (6, d + 12, 4.0)),
            ((cx + w / 2 + 3, y0, 2.0), (6, d + 12, 4.0)),
            ((cx, y0 - d / 2 - 3, 2.0), (w, 6, 4.0)),
            ((cx, y0 + d / 2 + 3, 2.0), (w, 6, 4.0)),
        )
    ):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        ob = bpy.context.object
        ob.name = f"rail{int(cx)}_{k}"
        ob.scale = size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bev = ob.modifiers.new("bevel", "BEVEL")
        bev.width, bev.segments = 0.8, 3
        ob.data.materials.append(wood)
        _rigid(ob, "PASSIVE", "BOX", friction=0.2, bounce=0.75)  # rubber cushions: a lively bounce
    return w, d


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
    cloth = _mat("baize", (0.004, 0.085, 0.03), rough=0.95)
    cloth.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.8
    wood = _mat("table", (0.3, 0.15, 0.06), rough=0.35)  # look.py: photographed varnished wood
    mats = []
    for k, c in enumerate((*COLOURS, (0.01, 0.01, 0.012), (0.85, 0.83, 0.78))):  # ... 8 black, the white cue ball
        m = _mat(f"pool_ball{k}", c, rough=0.08)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Coat Weight"].default_value = 1.0  # polished resin
        b.inputs["Coat Roughness"].default_value = 0.03
        mats.append(m)
    white = mats[8]
    meshes = [_ball_mesh(f"solid{k}", mats[k], white, False) for k in range(8)]
    meshes += [_ball_mesh(f"stripe{k}", mats[k], white, True) for k in range(7)]
    cue_mesh = _ball_mesh("cue", white, white, False)
    rng = random.Random(seed)
    for i, rows in enumerate(ROWS):
        cx = i * GAP_X
        _table(cx, rows, 0.35 * SPEED[i] + 3 * SPEED[i] / FPS + 40, cloth, wood)
        step = 2 * R * 1.012  # a hair apart, like a real rack: the hit runs through as clicks, not one push
        apex = 0.0
        for row in range(rows):  # row 0 is the point of the triangle, facing the cue ball
            for k in range(row + 1):
                idx = rng.randrange(len(meshes))
                if rows == 5:  # the real rack: the 8 in the middle of the third row
                    idx = 7 if (row, k) == (2, 1) else rng.choice([j for j in range(15) if j != 7])
                o = bpy.data.objects.new(f"pool{i}_{row}_{k}", meshes[idx])
                o.location = (cx + (k - row / 2) * step, apex + row * step * math.sqrt(3) / 2, R)
                o.rotation_euler = (rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3))
                sc.collection.objects.link(o)
                _rigid(o, "ACTIVE", "SPHERE", friction=0.2, bounce=0.92)
                o.rigid_body.mass = 0.17
                o.rigid_body.linear_damping, o.rigid_body.angular_damping = 0.18, 0.4  # the cloth slows them
                o.rigid_body.use_deactivation = True
                o.rigid_body.use_start_deactivated = True  # asleep: the rack stands until it is hit
        cue = bpy.data.objects.new(f"cue{i}", cue_mesh)
        sc.collection.objects.link(cue)
        _rigid(cue, "ACTIVE", "SPHERE", friction=0.2, bounce=0.92)
        cue.rigid_body.mass = 0.17
        cue.rigid_body.linear_damping, cue.rigid_body.angular_damping = 0.1, 0.4
        cue.rigid_body.kinematic = True  # moved by hand at first: already rolling when the shot starts
        f0 = st[i]
        go = f0 + 3
        v = SPEED[i]
        y_go = -0.35 * v  # about a third of a second from the rack when it is let go
        aim = rng.uniform(-0.15, 0.15)
        if i > 0:
            cue.location = (cx + aim, y_go - 600, R)
            cue.keyframe_insert("location", frame=1)
        cue.location = (cx + aim, y_go - 3 * v / FPS, R)
        cue.rotation_euler = (0, 0, 0)
        cue.keyframe_insert("location", frame=f0)
        cue.keyframe_insert("rotation_euler", frame=f0)
        cue.keyframe_insert("rigid_body.kinematic", frame=f0)
        cue.location = (cx + aim, y_go, R)
        cue.rotation_euler = (3 * v / FPS / R, 0, 0)  # rolling, not sliding
        cue.keyframe_insert("location", frame=go)
        cue.keyframe_insert("rotation_euler", frame=go)
        cue.rigid_body.kinematic = False
        cue.keyframe_insert("rigid_body.kinematic", frame=go + 1)
    for ob in sc.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT" if fc.data_path.endswith("kinematic") or kp.co.x < 2 else "LINEAR"
    bpy.ops.ptcache.bake_all(bake=True)
    return {"count": len(ROWS), "rounds": p["rounds"], "frames": end, "fps": FPS}


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """A sharp 'clack' whenever a ball suddenly changes speed: it was hit, or it hit a cushion."""
    sc = bpy.context.scene
    balls = [o for o in sc.objects if o.name.startswith(("pool", "cue"))]
    events: list = []
    prev = prev2 = None
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        pos = [o.matrix_world.translation.copy() for o in balls]
        if prev2 is not None:
            n = 0
            for a, b, c in zip(prev2, prev, pos, strict=True):
                if abs(b.y) > 1000 or n >= 12:
                    continue
                v0, v1 = b - a, c - b
                dv = (v1 - v0).length
                if dv > 0.6:
                    n += 1
                    cx = round(b.x / GAP_X) * GAP_X
                    pan = max(-1.0, min(1.0, (b.x - cx) / 60.0))
                    events.append([round((f - 1) / fps, 3), min(1.0, dv / 4.0), round(0.6 * pan, 2), "pool"])
        prev2, prev = prev, pos
    return sorted(events), sc.frame_end


def stage(seed: int = 1, end: int | None = None) -> None:
    """A dark billiard room with a warm lamp over the table; a low camera behind the cue ball for each break, rising
    a little as the balls spread, with the count at the top."""
    sc = bpy.context.scene
    p = plan(seed)
    st = starts()
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    rgb = w.node_tree.nodes.new("ShaderNodeRGB")  # linked: look.sky leaves an indoor room dark (no outdoor sky)
    rgb.outputs[0].default_value = (0.05, 0.035, 0.025, 1)
    w.node_tree.links.new(rgb.outputs[0], w.node_tree.nodes["Background"].inputs[0])
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 3.2, math.radians(12)
    sun.rotation_euler = (math.radians(20), 0, math.radians(-20))
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 32, "VERTICAL", 36
    sc.camera = cam
    aim = bpy.data.objects.new("aim", None)
    sc.collection.objects.link(aim)
    track = cam.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    label_bg = _mat("label_bg", (0.15, 0.3, 0.28), rough=0.6)
    white = _mat("label", (1, 1, 1), emit=1.5)
    for i, label in enumerate(p["rounds"]):
        cx, rows = i * GAP_X, ROWS[i]
        f0, f1 = st[i], st[i + 1]
        depth = rows * 2 * R * math.sqrt(3) / 2
        aim.location = (cx, 0.45 * depth, 0)
        aim.keyframe_insert("location", frame=f0)
        back, up = 40 + 1.4 * depth, 18 + 0.8 * depth
        cam.location = (cx + 6, -back, up)
        cam.keyframe_insert("location", frame=f0)
        cam.location = (cx + 3, -0.8 * back, 1.15 * up)  # pushes in and rises as the balls spread
        cam.keyframe_insert("location", frame=f1 - 1)
        aim.location = (cx, 0.6 * depth, 0)
        aim.keyframe_insert("location", frame=f1 - 1)
        lamp = bpy.data.objects.new(f"lamp{i}", bpy.data.lights.new(f"lamp{i}", "AREA"))
        lamp.data.energy = 9000.0 * (1 + rows / 10) ** 2
        lamp.data.size = 40 + depth
        lamp.data.color = (1.0, 0.86, 0.68)
        lamp.location = (cx, 0.4 * depth, 60 + depth)
        sc.collection.objects.link(lamp)
        txt = bpy.data.curves.new(f"label{i}", "FONT")
        txt.body, txt.align_x, txt.size, txt.extrude = label, "CENTER", 1.1, 0.02
        t = bpy.data.objects.new(f"label{i}", txt)
        t.data.materials.append(white)
        sc.collection.objects.link(t)
        t.parent = cam
        t.location = (0, 6.2, -14)
        bg = bpy.data.objects.new(f"label_bg{i}", bpy.data.meshes.new(f"label_bg{i}"))
        bg.data.from_pydata(
            [(-3.4, -0.35, -0.05), (3.4, -0.35, -0.05), (3.4, 1.25, -0.05), (-3.4, 1.25, -0.05)], [], [(0, 1, 2, 3)]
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
            pts = fc.keyframe_points
            for k in range(1, len(pts), 2):  # a hard cut between tables
                pts[k].interpolation = "CONSTANT"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
