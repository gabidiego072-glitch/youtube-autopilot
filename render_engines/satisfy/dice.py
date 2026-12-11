"""Dice poured into a wooden dice tray on green casino felt, three times, ten times more each time: 6 dice, 60, then
600, the last ones piling up in a heap. Real dice (rounded white, red and black cubes with sunk pips, opposite faces
adding up to 7) and real rigid-body physics (Bullet). The first dice are already tumbling in the first frame.
Made Dec 11 for Dec 13 ("cada día algo diferente", "cosas más reales").
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Vector

from render_engines.satisfy.galton import _clear, _mat, _rigid

FPS = 30
GRAV = 98.1  # same scale as the other kinds (about 10x real size)
DICE = (6, 60, 600)
SEGS = (3.6, 4.6, 7.4)  # seconds per round: a bigger pour takes longer to settle
POUR = (0.0, 0.8, 3.6)  # seconds the stream of dice lasts
S = 1.6  # a die: 16 mm
TRAY_W, TRAY_D, WALL = 26.0, 18.0, 4.5  # inside of the tray, and its wall height
GAP_X = 80.0
# (body, pips): classic white with black pips, casino red with white pips, black with white pips
COLOURS = (
    ((0.86, 0.85, 0.82), (0.02, 0.02, 0.02)),
    ((0.55, 0.02, 0.02), (0.9, 0.9, 0.88)),
    ((0.02, 0.02, 0.025), (0.9, 0.9, 0.88)),
)
PIPS = {
    1: [(0, 0)],
    2: [(-1, -1), (1, 1)],
    3: [(-1, -1), (0, 0), (1, 1)],
    4: [(-1, -1), (-1, 1), (1, -1), (1, 1)],
    5: [(-1, -1), (-1, 1), (1, -1), (1, 1), (0, 0)],
    6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)],
}
# face normal -> (pips, u axis, v axis): opposite faces add up to 7, like real dice
FACES = (
    ((0, 0, 1), 1, (1, 0, 0), (0, 1, 0)),
    ((0, 0, -1), 6, (1, 0, 0), (0, 1, 0)),
    ((1, 0, 0), 2, (0, 1, 0), (0, 0, 1)),
    ((-1, 0, 0), 5, (0, 1, 0), (0, 0, 1)),
    ((0, 1, 0), 3, (1, 0, 0), (0, 0, 1)),
    ((0, -1, 0), 4, (1, 0, 0), (0, 0, 1)),
)


def plan(seed: int) -> dict:
    return {"rounds": [f"{n} DICE" for n in DICE]}


def starts() -> list[int]:
    out, t = [], 0.0
    for s in SEGS:
        out.append(1 if t == 0 else round(t * FPS))
        t += s
    return out + [round(t * FPS)]


def _die_mesh(name: str, body, pip):
    """A rounded cube with 21 dark round pips sunk a little into its faces (pips are material 1)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=S)
    bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=0.17 * S, segments=3, affect="EDGES")
    h, step, pr = S / 2, 0.27 * S, 0.085 * S
    for n, count, u, v in FACES:
        n, u, v = Vector(n), Vector(u), Vector(v)
        for a, b in PIPS[count]:
            c = n * (h + 0.003) + u * a * step + v * b * step
            ring = [
                bm.verts.new(c + (u * math.cos(t) + v * math.sin(t)) * pr) for t in (k * math.pi / 5 for k in range(10))
            ]
            f = bm.faces.new(ring if (u.cross(v)).dot(n) > 0 else ring[::-1])
            f.material_index = 1
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [p.material_index == 0 for p in me.polygons])
    me.materials.append(body)
    me.materials.append(pip)
    return me


def _tray(cx: float, wood) -> None:
    """A wooden dice tray: a base and four walls, all solid for the physics."""
    parts = [
        ((cx, 0, -0.3), (TRAY_W + 2, TRAY_D + 2, 0.6)),
        ((cx - TRAY_W / 2 - 0.5, 0, WALL / 2), (1.0, TRAY_D + 2, WALL)),
        ((cx + TRAY_W / 2 + 0.5, 0, WALL / 2), (1.0, TRAY_D + 2, WALL)),
        ((cx, -TRAY_D / 2 - 0.5, WALL / 2), (TRAY_W, 1.0, WALL)),
        ((cx, TRAY_D / 2 + 0.5, WALL / 2), (TRAY_W, 1.0, WALL)),
    ]
    for k, (loc, size) in enumerate(parts):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        ob = bpy.context.object
        ob.name = f"tray{int(cx)}_{k}"
        ob.scale = size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bev = ob.modifiers.new("bevel", "BEVEL")
        bev.width, bev.segments = 0.15, 2
        ob.data.materials.append(wood)
        _rigid(ob, "PASSIVE", "BOX", friction=0.5, bounce=0.3)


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
    bpy.ops.mesh.primitive_plane_add(size=600, location=(GAP_X, 0, -0.6))
    fl = bpy.context.object
    baize = _mat("baize", (0.02, 0.2, 0.08), rough=0.95)
    baize.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.8  # soft cloth
    fl.data.materials.append(baize)
    _rigid(fl, "PASSIVE", "BOX", friction=0.8, bounce=0.2)
    wood = _mat("table", (0.3, 0.15, 0.06), rough=0.35)  # look.py: a photographed wood table, varnished
    meshes = []
    for k, (body, pip) in enumerate(COLOURS):
        bm = _mat(f"dice_body{k}", body, rough=0.25)
        bsdf = bm.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Coat Weight"].default_value = 0.5  # glossy plastic
        bsdf.inputs["Coat Roughness"].default_value = 0.05
        meshes.append(_die_mesh(f"die{k}", bm, _mat(f"dice_pip{k}", pip, rough=0.5)))
    rng = random.Random(seed)
    for i, n in enumerate(DICE):
        cx = i * GAP_X
        _tray(cx, wood)
        f0 = st[i]
        for d in range(n):
            mesh = meshes[0] if i == 0 else meshes[1] if i == 1 and d % 3 else meshes[rng.randrange(3)]
            if i == 1 and d % 3 == 0:
                mesh = meshes[0]
            die = bpy.data.objects.new(f"die{i}_{d}", mesh)
            sc.collection.objects.link(die)
            _rigid(die, "ACTIVE", "BOX", friction=0.45, bounce=0.35)
            die.rigid_body.mass = 0.05
            die.rigid_body.collision_margin = 0.02
            die.rigid_body.kinematic = True
            go = f0 + 1 + round(POUR[i] * FPS * d / max(1, n - 1))
            if i == 0:  # thrown in from the side, already tumbling
                x, y, z = cx - 9 + d * 1.9, rng.uniform(-5, 5), 6 + rng.uniform(0, 3)
                vel = Vector((rng.uniform(1.0, 2.0), rng.uniform(-0.4, 0.4), -0.3))
            else:  # poured from above in a thick stream
                a, r = rng.uniform(0, 2 * math.pi), (2.5 if n > 100 else 1.6) * math.sqrt(rng.random())
                x, y, z = cx + r * math.cos(a), r * math.sin(a), 20 + rng.uniform(0, 4)
                vel = Vector((0, 0, -1.6))
            rot = (rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3))
            spin = Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4)))
            die.location = (x, y - 400, z)  # waiting out of sight until its turn
            die.rotation_euler = rot
            die.keyframe_insert("location", frame=1)
            die.keyframe_insert("rotation_euler", frame=1)
            die.keyframe_insert("rigid_body.kinematic", frame=1)
            die.location = Vector((x, y, z)) - vel
            die.rotation_euler = rot
            die.keyframe_insert("location", frame=go - 1)
            die.keyframe_insert("rotation_euler", frame=go - 1)
            die.location = (x, y, z)  # already moving (and turning) when it is let go
            die.rotation_euler = Vector(rot) + spin
            die.keyframe_insert("location", frame=go)
            die.keyframe_insert("rotation_euler", frame=go)
            die.rigid_body.kinematic = False
            die.keyframe_insert("rigid_body.kinematic", frame=go + 1)
    for ob in sc.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT" if fc.data_path.endswith("kinematic") or kp.co.x < 2 else "LINEAR"
                if not fc.data_path.endswith("kinematic"):
                    fc.keyframe_points[0].interpolation = "CONSTANT"
    bpy.ops.ptcache.bake_all(bake=True)
    return {"count": len(DICE), "rounds": p["rounds"], "frames": end, "fps": FPS}


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """A plastic 'clack' for every die that hits the tray, the felt or the pile: when it suddenly stops falling."""
    sc = bpy.context.scene
    dice = [o for o in sc.objects if o.name.startswith("die")]
    events: list = []
    prev = prev2 = None
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        pos = [o.matrix_world.translation.copy() for o in dice]
        if prev2 is not None:
            for a, b, c in zip(prev2, prev, pos, strict=True):
                fall, now = a.z - b.z, b.z - c.z
                if fall > 0.3 and now < fall * 0.4 and b.z < 15 and abs(b.y) < 100:
                    pan = max(-1.0, min(1.0, (b.x - round(b.x / GAP_X) * GAP_X) / (TRAY_W / 2)))
                    events.append([round((f - 1) / fps, 3), min(1.0, fall / 2.0), round(0.6 * pan, 2), "dice"])
        prev2, prev = prev, pos
    return sorted(events), sc.frame_end


def stage(seed: int = 1, end: int | None = None) -> None:
    """Warm light like a games table, a camera looking down into each tray (a slow push in), the count on top."""
    sc = bpy.context.scene
    p = plan(seed)
    st = starts()
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.7, 0.66, 0.6, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 3.5, math.radians(8)
    sun.rotation_euler = (math.radians(35), 0, math.radians(-30))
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
    near = ((-22, 20), (-26, 24), (-34, 30))  # (y, z) of the camera at the start of each round
    for i, label in enumerate(p["rounds"]):
        cx = i * GAP_X
        f0, f1 = st[i], st[i + 1]
        aim.location = (cx, 0, 1.0 + i)
        aim.keyframe_insert("location", frame=f0)
        y, z = near[i]
        cam.location = (cx + 2, y, z)
        cam.keyframe_insert("location", frame=f0)
        cam.location = (cx + 1, 0.85 * y, 0.85 * z)  # a slow push in while the dice settle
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
            [(-3.0, -0.35, -0.05), (3.0, -0.35, -0.05), (3.0, 1.25, -0.05), (-3.0, 1.25, -0.05)], [], [(0, 1, 2, 3)]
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
        for fc in ob.animation_data.action.fcurves:  # a hard cut between trays, not a slide
            pts = fc.keyframe_points
            for k in range(1, len(pts), 2):
                pts[k].interpolation = "CONSTANT"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
