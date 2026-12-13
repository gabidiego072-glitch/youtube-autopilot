"""A Newton's cradle on a wooden desk: five polished chrome balls on V-shaped strings. Four rounds: 1 ball, then 2,
3 and 4 balls swing in, and exactly as many fly out on the other side (momentum and energy are both kept), with the
click of steel on steel at every hit and the swing dying away very slowly. Animated from the pendulum's own equation
(period 2π√(L/g), amplitude losing 3 % a hit): no simulation needed, the motion is exact. The first balls are already
swinging in the first frame. Made Dec 13 for Dec 15 ("cada día algo diferente", "cosas más reales").
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Vector

from render_engines.satisfy.galton import _clear, _mat

FPS = 30
GRAV = 98.1  # 10 units to the metre... at the scale of the other kinds
N = 5
R = 2.0  # ball radius
L = 18.0  # string length (pivot to ball centre)
BASE_TOP = 2.0
H = BASE_TOP + 3.0 + R + L  # height of the pivots
LIFT = (1, 2, 3, 4)
SEG = 5.2  # seconds per round
THETA = math.radians(38)
LOSS = 0.97  # amplitude kept at each hit
PERIOD = 2 * math.pi * math.sqrt(L / GRAV)
WIDE = 4.0  # the strings run to front and back bars at y = +-WIDE


def plan(seed: int) -> dict:
    return {"rounds": [f"{k} BALL" + ("S" if k > 1 else "") for k in LIFT]}


def starts() -> list[int]:
    return [1 + round(i * SEG * FPS) for i in range(len(LIFT))] + [1 + round(len(LIFT) * SEG * FPS)]


def _phase(t: float) -> float:
    """The swing angle at time t after the round starts: positive = the right-hand group is out, negative = the
    left-hand group. It starts mid-swing (the left group already falling in) and loses a little at every hit."""
    t = t + PERIOD * 3 / 8  # start between the top of the swing and the first hit
    hits = int(t // (PERIOD / 2))
    return -THETA * LOSS**hits * math.sin(2 * math.pi * t / PERIOD)


def _rod(name: str, a: Vector, b: Vector, r: float, mat):
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=12, location=(a + b) / 2)
    ob = bpy.context.object
    ob.name = name
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def _sphere(name: str, mat):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=R)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    return me


def build(seed: int = 1) -> dict:
    _clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    st = starts()
    end = st[-1]
    sc.frame_start, sc.frame_end = 1, end
    p = plan(seed)
    # the desk, the wall behind it, the cradle's wooden base
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
    bpy.context.object.data.materials.append(_mat("table", (0.3, 0.15, 0.06), rough=0.35))
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 70, 100), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(_mat("wall", (0.55, 0.5, 0.44), rough=0.9))
    span = N * 2 * R
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, BASE_TOP / 2))
    base = bpy.context.object
    base.scale = (span + 12, 2 * WIDE + 6, BASE_TOP)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev = base.modifiers.new("bevel", "BEVEL")
    bev.width, bev.segments = 0.4, 3
    base.data.materials.append(_mat("block", (0.08, 0.05, 0.03), rough=0.3))
    # the steel frame: four posts and two top bars
    frame = _mat("steel", (0.75, 0.75, 0.78), rough=0.25, metal=1.0)
    x0 = span / 2 + 3
    for sy in (-1, 1):
        for sx in (-1, 1):
            _rod(f"post{sx}{sy}", Vector((sx * x0, sy * WIDE, BASE_TOP)), Vector((sx * x0, sy * WIDE, H)), 0.3, frame)
        _rod(f"bar{sy}", Vector((-x0, sy * WIDE, H)), Vector((x0, sy * WIDE, H)), 0.3, frame)
    # the balls, each hanging from a pivot on the frame's axis by two strings
    chrome = _mat("pool_chrome", (0.9, 0.9, 0.92), rough=0.03, metal=1.0)
    cord = _mat("cord", (0.03, 0.03, 0.03), rough=0.6)
    ball = _sphere("ball_mesh", chrome)
    pivots = []
    for i in range(N):
        x = (i - (N - 1) / 2) * 2 * R
        piv = bpy.data.objects.new(f"pivot{i}", None)
        piv.location = (x, 0, H)
        sc.collection.objects.link(piv)
        b = bpy.data.objects.new(f"cball{i}", ball)
        sc.collection.objects.link(b)
        b.parent, b.location = piv, (0, 0, -L)
        for sy in (-1, 1):
            s = _rod(f"string{i}{sy}", Vector((x, sy * WIDE, H)), Vector((x, 0, H - L + R * 0.9)), 0.04, cord)
            s.parent = piv
            s.matrix_parent_inverse = piv.matrix_world.inverted()
        pivots.append(piv)
    # the swing, round by round: the k balls on the left and the k on the right take turns
    for r, k in enumerate(LIFT):
        f0, f1 = st[r], st[r + 1]
        for f in range(f0, f1 + (1 if r == len(LIFT) - 1 else 0)):
            a = _phase((f - f0) / FPS)
            for i, piv in enumerate(pivots):
                out = (a < 0 and i < k) or (a > 0 and i >= N - k)
                piv.rotation_euler = (0, -a if out else 0.0, 0)
                piv.keyframe_insert("rotation_euler", frame=f)
    return {"count": len(LIFT), "rounds": p["rounds"], "frames": end, "fps": FPS}


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """A steel click at every hit: each time the swing passes through the middle."""
    st = starts()
    events = []
    for r, k in enumerate(LIFT):
        dur = (st[r + 1] - st[r]) / fps
        t = PERIOD / 8  # the first hit (the round starts 3/8 of a period in)
        n = 0
        while t < dur:
            side = -1 if n % 2 == 0 else 1  # the left group hits first, then the right
            loud = min(1.0, 0.55 + 0.12 * k) * LOSS**n
            events.append([round((st[r] - 1) / fps + t, 3), round(loud, 3), round(0.25 * side, 2), "click"])
            t += PERIOD / 2
            n += 1
    return sorted(events), st[-1]


def stage(seed: int = 1, end: int | None = None) -> None:
    """A desk lamp's warm light, a soft window light, and a low camera in front of the cradle with a slow push in
    each round, the count at the top."""
    sc = bpy.context.scene
    p = plan(seed)
    st = starts()
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    rgb = w.node_tree.nodes.new("ShaderNodeRGB")  # linked: look.sky keeps this an indoor room (no outdoor sky)
    rgb.outputs[0].default_value = (0.32, 0.3, 0.28, 1)
    w.node_tree.links.new(rgb.outputs[0], w.node_tree.nodes["Background"].inputs[0])
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 2.5, math.radians(10)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
    sc.collection.objects.link(sun)
    lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA"))
    lamp.data.energy, lamp.data.size, lamp.data.color = 60000.0, 20.0, (1.0, 0.85, 0.65)
    lamp.location = (-30, -20, 60)
    lamp.rotation_euler = (math.radians(30), math.radians(-25), 0)
    sc.collection.objects.link(lamp)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 40, "VERTICAL", 36
    sc.camera = cam
    aim = bpy.data.objects.new("aim", None)
    sc.collection.objects.link(aim)
    aim.location = (0, 0, BASE_TOP + 3 + R + 4)
    track = cam.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    label_bg = _mat("label_bg", (0.15, 0.3, 0.28), rough=0.6)
    white = _mat("label", (1, 1, 1), emit=1.5)
    views = ((12, -88, 16), (-14, -84, 12), (16, -80, 20), (0, -86, 14))
    for i, label in enumerate(p["rounds"]):
        f0, f1 = st[i], st[i + 1]
        x, y, z = views[i]
        cam.location = (x, y, z)
        cam.keyframe_insert("location", frame=f0)
        cam.location = (0.85 * x, 0.82 * y, z)  # a slow push in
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
            [(-2.8, -0.35, -0.05), (2.8, -0.35, -0.05), (2.8, 1.25, -0.05), (-2.8, 1.25, -0.05)], [], [(0, 1, 2, 3)]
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
