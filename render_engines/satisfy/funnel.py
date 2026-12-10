"""Marbles spinning round and round a giant funnel before they drop through the hole, four times, more each time:
1 marble, 10, 100, then 1000. Real rigid-body physics (Bullet): each marble rolls in along the rim, circles faster
and faster as it slides down the curve, and falls into a round tray below. Every marble takes the colour of where it
ends up around the tray, so the tray finishes as a perfect rainbow wheel (Dec 8: "deberían al menos acabar
perfectamente sorted por colores"). The first marble is already rolling in the first frame. Made Dec 9 for "cada
día algo diferente" (Dec 11).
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
MARBLES = (1, 10, 100, 1000)
SEGS = (3.5, 4.5, 6.5, 12.0)  # seconds per round
FEED = (0.0, 0.8, 2.5, 6.5)  # seconds the stream of marbles lasts in each round
R = 0.38  # marble radius
RIM_R, HOLE_R = 13.0, 2.2  # the funnel's rim and the hole at the bottom
RIM_Z, HOLE_Z = 12.0, 4.0
TRAY_R = 9.0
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


def _profile(r: float) -> float:
    """Height of the funnel surface at radius r: a gravity-well curve, flat near the rim, steep near the hole."""
    k = (1 / r - 1 / RIM_R) / (1 / HOLE_R - 1 / RIM_R)
    return RIM_Z - (RIM_Z - HOLE_Z) * k


def _funnel(cx: float, shell, wood) -> None:
    """The funnel (one revolved mesh, used as is by the physics), its stand, and a round tray with a rim below."""
    seg, rings = 96, 40
    bm = bmesh.new()
    rows = []
    for j in range(rings + 1):
        r = HOLE_R + (RIM_R - HOLE_R) * (j / rings) ** 1.6
        z = _profile(r)
        rows.append([bm.verts.new((cx + r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z))
                     for i in range(seg)])  # fmt: skip
    for j in range(rings):
        for i in range(seg):
            bm.faces.new((rows[j][i], rows[j][(i + 1) % seg], rows[j + 1][(i + 1) % seg], rows[j + 1][i]))
    ang = [2 * math.pi * i / seg for i in range(seg)]
    lip = [bm.verts.new((cx + (RIM_R + 0.1) * math.cos(a), (RIM_R + 0.1) * math.sin(a), RIM_Z + 1.2)) for a in ang]
    for i in range(seg):  # a low lip round the rim, so nothing rolls off the edge
        bm.faces.new((rows[rings][i], rows[rings][(i + 1) % seg], lip[(i + 1) % seg], lip[i]))
    me = bpy.data.meshes.new(f"funnel{int(cx)}")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(f"funnel{int(cx)}", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(shell)
    _rigid(ob, "PASSIVE", "MESH", friction=0.15, bounce=0.2)
    ob.rigid_body.mesh_source = "BASE"
    sol = ob.modifiers.new("shell", "SOLIDIFY")  # only for the picture
    sol.thickness, sol.offset = 0.2, -1.0
    for k in range(3):  # three wooden legs
        a = math.pi / 2 + 2 * math.pi * k / 3  # one at the back, two at the sides: the front stays clear
        lx, ly = cx + (RIM_R - 0.6) * math.cos(a), (RIM_R - 0.6) * math.sin(a)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.35, depth=RIM_Z, location=(lx, ly, RIM_Z / 2))
        bpy.context.object.data.materials.append(wood)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=TRAY_R, depth=0.4, location=(cx, 0, 0.2))
    floor = bpy.context.object
    floor.name = f"tray{int(cx)}"
    floor.data.materials.append(wood)
    _rigid(floor, "PASSIVE", "BOX", friction=0.5, bounce=0.2)
    rim_m = _mat("board", (0.25, 0.12, 0.05), rough=0.4)
    for k in range(36):
        a = 2 * math.pi * k / 36
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(cx + (TRAY_R + 0.2) * math.cos(a), (TRAY_R + 0.2) * math.sin(a), 0.8)
        )
        st = bpy.context.object
        st.name = f"rim{int(cx)}_{k}"
        st.scale = (0.4, 2 * math.pi * (TRAY_R + 0.4) / 36 + 0.1, 1.6)
        st.rotation_euler = (0, 0, a)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        st.data.materials.append(rim_m)
        _rigid(st, "PASSIVE", "BOX", friction=0.4, bounce=0.2)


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
    shell = _mat("paint", (0.05, 0.25, 0.55), rough=0.15)  # a glossy blue funnel: every marble shows on it
    wood = _mat("block", (0.45, 0.28, 0.14), rough=0.4)  # ash veneer (look.py scans it)
    mats = [_mat(f"glass_marble{k}", _rainbow(k), rough=0.06) for k in range(SECTORS)]
    mesh = _sphere_mesh("marble", R, 2, mats[0])
    rng = random.Random(seed)
    for i, n in enumerate(MARBLES):
        cx = i * GAP_X
        _funnel(cx, shell, wood)
        f0 = st[i]
        for b in range(n):
            ball = bpy.data.objects.new(f"ball{i}_{b}", mesh)
            sc.collection.objects.link(ball)
            ball.material_slots[0].link = "OBJECT"
            ball.material_slots[0].material = mats[rng.randrange(SECTORS)]
            _rigid(ball, "ACTIVE", "SPHERE", friction=0.3, bounce=0.3)
            ball.rigid_body.mass = 0.02
            ball.rigid_body.linear_damping, ball.rigid_body.angular_damping = 0.2, 0.2
            ball.rigid_body.kinematic = True
            go = f0 + 2 + round(FEED[i] * FPS * b / max(1, n - 1))
            # dropped in over the rim from 48 slots used in turn (two marbles never start inside each other),
            # already moving sideways so they circle round and round
            slot = b % 48
            a = 2 * math.pi * (slot % 24) / 24 + rng.uniform(-0.05, 0.05)
            r = RIM_R - 1.5 - 1.4 * (slot // 24)
            x, y, zz = cx + r * math.cos(a), r * math.sin(a), RIM_Z + 2.5 + 1.2 * (slot % 2)  # dropped in from above
            ball.location = (x, y - 400, zz)  # waiting out of sight until its turn
            ball.keyframe_insert("location", frame=1)
            ball.keyframe_insert("rigid_body.kinematic", frame=1)
            tang = Vector((-math.sin(a), math.cos(a), 0.0))
            prev = Vector((x, y, zz)) - tang * rng.uniform(0.25, 0.35)  # about 9 units/s round the rim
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
    _sort_wheel(st, mats)
    return {"count": len(MARBLES), "rounds": p["rounds"], "frames": end, "fps": FPS}


def _sort_wheel(st: list[int], mats) -> None:
    """Each marble gets the colour of where it settles around the tray (the physics is untouched): a colour wheel."""
    sc = bpy.context.scene
    for i, _n in enumerate(MARBLES):
        cx = i * GAP_X
        sc.frame_set(st[i + 1] - 2)
        for ob in [o for o in sc.objects if o.name.startswith(f"ball{i}_")]:
            v = ob.matrix_world.translation - Vector((cx, 0, 0))
            if v.xy.length > TRAY_R + 0.5:
                continue  # one that bounced out keeps its random colour
            k = int(((math.atan2(v.y, v.x) + math.pi) / (2 * math.pi)) * SECTORS) % SECTORS
            ob.material_slots[0].material = mats[k]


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
        aim.location = (cx, 0, RIM_Z * 0.45)
        aim.keyframe_insert("location", frame=f0)
        cam.location = (cx + 3, -36, RIM_Z + 20)
        cam.keyframe_insert("location", frame=f0)
        aim.location = (cx, 0, RIM_Z * 0.4)  # a slow push in
        aim.keyframe_insert("location", frame=f1 - 1)
        last = i == len(p["rounds"]) - 1
        cam.location = (cx + 2, -31, RIM_Z + 17)
        cam.keyframe_insert("location", frame=f1 - 1 - (75 if last else 0))
        if last:  # the end: down under the funnel, onto the rainbow wheel in the tray
            aim.keyframe_insert("location", frame=f1 - 76)
            aim.location = (cx, -1.0, 1.0)
            aim.keyframe_insert("location", frame=f1 - 1)
            cam.location = (cx + 1, -22, 7.0)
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
