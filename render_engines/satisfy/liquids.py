"""Steel balls dropped into glasses of different liquids, one after the other: water swallows it at once, oil slows
it, honey takes forever... and on mercury the ball just floats (steel is lighter than mercury). Real-looking glass,
liquids and a wooden table; animated by hand from each liquid's drag (terminal speed), not simulated.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Vector

from render_engines.satisfy.galton import _box, _clear, _mat, _wood

FPS = 30
R_GLASS, H_GLASS, FILL = 2.1, 22.0, 17.0
BALL_R = 1.0
DROP_Z = 34.0
G = 60.0  # the fall looks right at this scale
# name: (colour, transmission, roughness, metallic, speed in the liquid (units/s; 0 = it floats), splash)
LIQUIDS = {
    "water": ((0.55, 0.8, 0.95), 0.97, 0.02, 0.0, 26.0, 1.0),
    "oil": ((0.85, 0.6, 0.08), 0.9, 0.04, 0.0, 9.0, 0.6),
    "milk": ((0.92, 0.9, 0.86), 0.0, 0.25, 0.0, 14.0, 0.8),
    "maple syrup": ((0.45, 0.13, 0.02), 0.75, 0.06, 0.0, 3.5, 0.3),
    "honey": ((0.8, 0.42, 0.03), 0.8, 0.08, 0.0, 1.4, 0.15),
    "mercury": ((0.8, 0.8, 0.82), 0.0, 0.05, 1.0, 0.0, 0.35),
}
_EVENTS: list = []  # (time, strength, x, kind) for the soundtrack
_END = [1]


def pick(seed: int) -> list:
    """Four liquids for this video, thinnest first: the slowest (or the floating one) is the finale."""
    rng = random.Random(seed * 11 + 5)
    names = rng.sample(sorted(LIQUIDS), 4)
    return sorted(names, key=lambda n: -LIQUIDS[n][4] if LIQUIDS[n][4] else 1.0)


def _cylinder(name, r, h, z0, mat, segments=48, cap=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=segments, radius1=r, radius2=r, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, z0 + h / 2))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _sphere(name, r, mat, subdiv=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _liquid_mat(name):
    rgb, trans, rough, metal, _, _ = LIQUIDS[name]
    m = _mat(f"liq_{name}", rgb, rough=rough, metal=metal)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = 1.33 if trans else 1.45
    return m


def _splash(name, at: Vector, frame: int, mat, power: float, rng) -> None:
    """A crown of droplets thrown up and out, and a ring spreading on the surface."""
    if power <= 0.05:
        return
    for k in range(int(10 + 14 * power)):
        a = k / (10 + 14 * power) * 2 * math.pi + rng.uniform(-0.2, 0.2)
        d = _sphere(f"{name}_drop{k}", rng.uniform(0.12, 0.25), mat, subdiv=1)
        out, up = rng.uniform(0.8, 1.6) * power * 6, rng.uniform(0.7, 1.3) * power * 22
        d.scale = (0.01, 0.01, 0.01)
        d.keyframe_insert("scale", frame=frame - 1)
        d.location = at
        d.keyframe_insert("location", frame=frame)
        d.scale = (1, 1, 1)
        d.keyframe_insert("scale", frame=frame)
        steps = 6
        t_end = 2 * up / G
        for s in range(1, steps + 1):
            t = t_end * s / steps
            p = at + Vector((math.cos(a) * out * t, math.sin(a) * out * t, max(-0.5, up * t - G / 2 * t * t)))
            d.location = p
            d.keyframe_insert("location", frame=frame + round(t * FPS))
        d.scale = (0.01, 0.01, 0.01)
        d.keyframe_insert("scale", frame=frame + round(t_end * FPS) + 1)


def build(seed: int = 1, frames: int = 720) -> dict:
    _clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, frames
    rng = random.Random(seed)
    _box("table", (0, 0, -1.0), (200, 120, 2.0), _wood("table", (0.32, 0.17, 0.07), (0.16, 0.07, 0.025), 0.5),
         passive=False)  # fmt: skip
    glass = _mat("glass", (0.95, 0.97, 1.0), rough=0.01)
    glass.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1.0
    glass.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.02  # a thin glass: shine, no lens
    steel = _mat("steel", (0.75, 0.75, 0.78), rough=0.12, metal=1.0)
    names = pick(seed)
    spacing = 5.2
    _EVENTS.clear()
    end = 0.0
    for i, name in enumerate(names):
        x = (i - 1.5) * spacing
        cup = _cylinder(f"glass{i}", R_GLASS, H_GLASS, 0.0, glass)
        cup.location.x = x
        base = _cylinder(f"glass_base{i}", R_GLASS + 0.12, 0.3, 0.0, glass)
        base.location.x = x
        mat = _liquid_mat(name)
        liq = _cylinder(f"liquid{i}", R_GLASS - 0.12, FILL - 0.3, 0.3, mat)
        liq.location.x = x
        speed, splash = LIQUIDS[name][4], LIQUIDS[name][5]
        t0 = 1.0 + 2.6 * i  # one at a time, left to right
        ball = _sphere(f"ball{i}", BALL_R, steel)
        fall = math.sqrt(2 * (DROP_Z - FILL) / G)
        for s in range(9):  # free fall to the surface
            t = fall * s / 8
            ball.location = (x, 0, DROP_Z - G / 2 * t * t)
            ball.keyframe_insert("location", frame=round((t0 + t) * FPS))
        hit = t0 + fall
        surface = Vector((x, 0, FILL))
        _splash(f"s{i}", surface, round(hit * FPS), mat, splash, rng)
        _EVENTS.append([round(hit, 3), 0.5 + 0.5 * splash, (i - 1.5) / 1.5, "plop"])
        v_in = G * fall
        if speed == 0:  # it floats: a bob or two, then rests half under
            for dt, dz in ((0.12, -0.9), (0.35, 0.25), (0.6, -0.3), (0.9, 0.0)):
                ball.location = (x, 0, FILL + dz)
                ball.keyframe_insert("location", frame=round((hit + dt) * FPS))
            end = max(end, hit + 1.2)
            _EVENTS.append([round(hit + 0.35, 3), 0.5, (i - 1.5) / 1.5, "peg"])
            continue
        depth = FILL - 0.3 - BALL_R
        z, t, v = FILL, 0.0, v_in
        while z > BALL_R + 0.3:  # drag: the speed falls quickly to the liquid's terminal speed
            v = speed + (v - speed) * math.exp(-8 / FPS)
            z = max(BALL_R + 0.3, z - v / FPS)
            t += 1 / FPS
            if int(t * FPS) % 3 == 0 or z <= BALL_R + 0.3:
                ball.location = (x, 0, z)
                ball.keyframe_insert("location", frame=round((hit + t) * FPS))
        for bub in range(int(depth / max(speed, 1.0) * 2) if speed > 5 else 2):  # a few bubbles rise behind it
            b = _sphere(f"bub{i}_{bub}", rng.uniform(0.1, 0.22), glass, subdiv=1)
            b0 = hit + rng.uniform(0.05, 0.4)
            b.location = (x + rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), FILL - rng.uniform(1, 4))
            b.keyframe_insert("location", frame=round(b0 * FPS))
            b.location.z = FILL - 0.2
            b.keyframe_insert("location", frame=round((b0 + 0.8) * FPS))
        _EVENTS.append([round(hit + t, 3), 0.6, (i - 1.5) / 1.5, "peg"])  # it reaches the bottom: a clink
        end = max(end, hit + t)
    _END[0] = min(frames, round((end + 2.0) * FPS))
    sc.frame_end = _END[0]
    for ob in sc.objects:  # keyframes ease by default: a fall must not
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    return {"count": len(names), "liquids": names, "frames": _END[0], "fps": FPS}


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    return list(_EVENTS), _END[0]


def stage(seed: int = 1, end: int | None = None) -> None:
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.18, 0.16, 1)
    _box("wall", (0, 40, 40), (200, 2, 100), _mat("wall", (0.55, 0.5, 0.44), rough=0.9), passive=False)
    aim = bpy.data.objects.new("aim", None)
    aim.location = (0, 0, 17.5)
    sc.collection.objects.link(aim)
    for loc, e, c in (((20, -30, 45), 30000, (1, 0.92, 0.82)), ((-25, -20, 15), 12000, (0.85, 0.9, 1)),
                      ((0, 30, 30), 15000, (1, 1, 1))):  # fmt: skip
        light = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
        light.data.energy, light.data.size, light.data.color = e, 20, c
        light.location = loc
        sc.collection.objects.link(light)
        track = light.constraints.new("TRACK_TO")
        track.target, track.track_axis = aim, "TRACK_NEGATIVE_Z"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 45, "VERTICAL", 36
    cam.location = (0, -50, 20)
    track = cam.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
