"""A spiral of real-looking dominoes: the first one tips over and the wave runs all the way to the centre, the camera
riding just behind the front, then rising for the full spiral at the end. Sizes in cm (a real domino), the wave at
about real speed; animated by hand (see build()).
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Vector

from render_engines.satisfy.galton import _box, _clear, _mat, _wood

FPS = 30
THICK, WIDE, TALL = 0.75, 2.4, 4.8  # a real domino, in cm
SPACING = 3.0
R_OUT, R_IN, PITCH = 52.0, 9.0, 7.5
COLOURS = 12
_TOPPLE: list = []  # (frame, position) of each domino as it falls, filled by impacts() for stage()


def spiral(seed: int) -> list:
    """(x, y, angle along the path) of each domino, from the outside in, one every SPACING along the spiral."""
    out, theta = [], 0.0
    turn = 1 if seed % 2 else -1
    while True:
        r = R_OUT - PITCH * theta / (2 * math.pi)
        if r < R_IN:
            return out
        a = turn * theta
        x, y = r * math.cos(a), r * math.sin(a)
        dx = -r * math.sin(a) * turn - PITCH / (2 * math.pi) * math.cos(a)  # d/dtheta of (x, y)
        dy = r * math.cos(a) * turn - PITCH / (2 * math.pi) * math.sin(a)
        out.append((x, y, math.atan2(dy, dx)))
        theta += SPACING / math.hypot(dx, dy)


def build(seed: int = 1, frames: int = 720, hue: float = 0.0) -> dict:
    """Builds the spiral and animates the wave: each domino pivots on its front edge, hits the next one and comes to
    rest leaning on it (shingled), the last one flat on the floor. Keyframed, not simulated: Bullet's tall thin boxes
    jittered and fell on their own (Dec 1), and a chain must never stop halfway."""
    _clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, frames
    floor = _wood("floor", (0.32, 0.17, 0.07), (0.16, 0.07, 0.025), scale=0.3)  # a wooden table
    _box("floor", (0, 0, -1.0), (400, 400, 2.0), floor, passive=False)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.08, segments=2, affect="EDGES")
    bmesh.ops.translate(bm, verts=bm.verts, vec=(-0.5, 0, 0.5))  # pivot on the front bottom edge
    mesh = bpy.data.meshes.new("domino")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(_mat("domino_base", (1, 1, 1)))
    path = spiral(seed)
    n = len(path)
    rate = 20.0 + (seed % 5)  # dominoes a second
    hit = math.degrees(math.asin((SPACING - THICK) / TALL))  # where its top touches the next one
    rest = math.degrees(math.acos(THICK / SPACING))  # lying on the next one, all parallel
    sets = [  # real domino sets, no rainbow: (light tone, dark tone) per set, chosen by the seed
        ((0.85, 0.8, 0.68), (0.02, 0.02, 0.02)),  # ivory and black
        ((0.6, 0.38, 0.19), (0.2, 0.1, 0.045)),  # maple and walnut
        ((0.85, 0.8, 0.68), (0.45, 0.04, 0.03)),  # ivory and deep red
    ]
    light, dark = sets[seed % len(sets)]
    mats = [_mat("dom_light", light, rough=0.3), _mat("dom_dark", dark, rough=0.3)]
    _TOPPLE.clear()
    for i, (x, y, a) in enumerate(path):
        d = bpy.data.objects.new(f"dom{i:04d}", mesh)
        d.scale = (THICK, WIDE, TALL)
        fx, fy = math.cos(a) * THICK / 2, math.sin(a) * THICK / 2
        d.location = (x + fx, y + fy, 0)
        sc.collection.objects.link(d)
        d.material_slots[0].link = "OBJECT"
        d.material_slots[0].material = mats[(i // 12) % 2]  # bands of twelve, light and dark
        f0 = 10 + i / rate * FPS
        last = i == n - 1
        for df, ang in ((0, 0.0), (0.17 * FPS, hit), (0.45 * FPS, 89.0 if last else rest)):
            d.rotation_euler = (0, math.radians(ang), a)
            d.keyframe_insert("rotation_euler", frame=f0 + df)
        _TOPPLE.append((f0 + 0.17 * FPS, Vector((x, y, 0))))
    return {"count": n, "frames": frames, "fps": FPS}


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """One wooden clack per domino as it hits the next, and a soft note on every fourth, climbing the scale as the
    wave runs to the centre. Returns (events, the frame the last one landed)."""
    n = len(_TOPPLE)
    events = []
    for i, (f, _p) in enumerate(_TOPPLE):
        t = round(f / fps, 3)
        events.append([t, 0.55, 0.0, "pile"])
        if i % 4 == 0:
            events.append([t, 0.45, round(2 * i / max(1, n - 1) - 1, 3), "peg"])
    return events, int(_TOPPLE[-1][0] + 0.3 * fps) if _TOPPLE else 1


def stage(seed: int = 1, end: int | None = None) -> None:
    """Lights, a dark world, and a camera riding behind the wave front, then rising over the whole spiral."""
    sc = bpy.context.scene
    end = end or sc.frame_end
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.18, 0.16, 1)
    for loc, e, c in (((40, -60, 90), 250000, (1, 0.93, 0.85)), ((-70, 40, 50), 120000, (0.6, 0.7, 1))):
        light = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
        light.data.energy, light.data.size, light.data.color = e, 60, c
        light.location = loc
        light.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(light)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 30, "VERTICAL", 36
    cam.data.clip_end = 2000
    aim = bpy.data.objects.new("aim", None)
    sc.collection.objects.link(aim)
    track = cam.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    sc.camera = cam
    topple = list(_TOPPLE) or [(1, Vector((R_OUT, 0, 0)))]
    last_fall = topple[-1][0]
    front = topple[0][1].copy()
    k = 0
    for f in range(1, end + 1, 6):  # follow the front, smoothed
        while k + 1 < len(topple) and topple[k + 1][0] <= f + 8:
            k += 1
        front = front.lerp(topple[k][1], 0.5)
        if f > last_fall + 10:
            break
        out = Vector((front.x, front.y, 0)).normalized() if front.length > 1 else Vector((1, 0, 0))
        cam.location = front + out * 26 + Vector((0, 0, 22))
        cam.keyframe_insert("location", frame=f)
        aim.location = front * 0.85 + Vector((0, 0, 2))
        aim.keyframe_insert("location", frame=f)
    rise = min(end, max(last_fall + 12, 1) + int(2.5 * FPS))
    cam.location = (0, -0.01, 175)  # the whole spiral from above
    cam.keyframe_insert("location", frame=rise)
    aim.location = (0, 0, 0)
    aim.keyframe_insert("location", frame=rise)
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
