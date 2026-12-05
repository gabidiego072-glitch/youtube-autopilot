"""A hydraulic press crushing four everyday things, one after the other: some spring back (a rubber ball, a jelly), some
stay flat for ever (a can, a candle, a lump of clay), an orange bursts. Steel press, workshop light, the name of each
thing big at the top. Animated by hand (squash and stretch that keeps the volume), not simulated.
"""

from __future__ import annotations

import math
import random

import bpy

from render_engines.satisfy.galton import _box, _clear, _mat, _wood
from render_engines.satisfy.liquids import _cylinder, _sphere, _splash

FPS = 30
SEG = 4.0  # seconds per object
LEAD = 0.1  # Dec 5: the ram already moves in the first frames (an idle first second makes people swipe)
TOP = 22.0  # where the press plate waits
BASE = 1.0  # the top of the anvil
# name: (shape, size, colour, roughness, transmission, how flat it gets (0-1 of its height), springs back, bursts)
THINGS = {
    "rubber ball": ("ball", 3.0, (0.7, 0.04, 0.03), 0.45, 0.0, 0.25, True, False),
    "jelly": ("cube", 5.0, (0.75, 0.05, 0.1), 0.05, 0.7, 0.3, True, False),
    "soda can": ("can", (1.6, 6.5), (0.75, 0.76, 0.8), 0.25, 0.0, 0.12, False, False),
    "candle": ("can", (1.3, 7.5), (0.92, 0.88, 0.8), 0.5, 0.15, 0.15, False, False),
    "clay": ("ball", 2.8, (0.75, 0.42, 0.35), 0.8, 0.0, 0.2, False, False),
    "orange": ("ball", 2.6, (0.9, 0.35, 0.02), 0.6, 0.0, 0.18, False, True),
    "tennis ball": ("ball", 2.2, (0.75, 0.85, 0.1), 0.9, 0.0, 0.3, True, False),
}
_EVENTS: list = []
_END = [1]


def pick(seed: int) -> list:
    """Four things: something that springs back first, something that bursts or stays flat last."""
    rng = random.Random(seed * 17 + 2)
    springy = [n for n, t in THINGS.items() if t[6]]
    flat = [n for n, t in THINGS.items() if not t[6]]
    a = rng.sample(springy, 2)
    b = rng.sample(flat, 2)
    return [a[0], b[0], a[1], b[1]]


def _thing(name: str, i: int, x: float):
    shape, size, rgb, rough, trans, *_ = THINGS[name]
    m = _mat(f"thing_{i}", rgb, rough=rough, metal=0.8 if name == "soda can" else 0.0)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = trans
    if shape == "ball":
        o = _sphere(f"thing{i}", size, m, subdiv=4)
        o.location = (x, 0, size)
        h = 2 * size
    elif shape == "cube":
        o = _cylinder(f"thing{i}", size * 0.72, size, 0.0, m, segments=4)
        o.rotation_euler.z = math.pi / 4
        o.location = (x, 0, 0)
        h = size
    else:
        r, h = size
        o = _cylinder(f"thing{i}", r, h, 0.0, m, segments=48)
        o.location = (x, 0, 0)
    # squash about the bottom: move the origin to the base
    if shape == "ball":
        o.data.transform(__import__("mathutils").Matrix.Translation((0, 0, size)))
    o.location.z = BASE
    return o, h


def build(seed: int = 1, frames: int = 900) -> dict:
    _clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, frames
    rng = random.Random(seed)
    names = pick(seed)
    steel = _mat("steel", (0.55, 0.56, 0.6), rough=0.3, metal=1.0)
    paint = _mat("press_paint", (0.75, 0.32, 0.03), rough=0.4)  # the classic orange press frame
    _box("bench", (90, 0, -1.0), (500, 120, 2.0), _wood("bench", (0.32, 0.17, 0.07), (0.16, 0.07, 0.025), 0.5),
         passive=False)  # fmt: skip
    _EVENTS.clear()
    for i, name in enumerate(names):
        x = i * 60.0  # each on its own press, far apart: the camera cuts between them
        _cylinder(f"anvil{i}", 7.0, BASE, 0.0, _mat("anvil", (0.3, 0.31, 0.33), rough=0.5, metal=0.8)).location.x = x
        for sd in (1, -1):
            _box(f"post{i}{sd}", (x + sd * 9, 0, 16), (2.2, 3.0, 34), paint, passive=False)
        _box(f"crown{i}", (x, 0, 33), (20.4, 3.4, 4), paint, passive=False)
        ram = _cylinder(f"ram{i}", 1.4, 12.0, 0.0, steel)
        plate = _cylinder(f"plate{i}", 6.0, 1.2, 0.0, steel)
        plate.parent = ram
        ram.location = (x, 0, TOP)
        o, h = _thing(name, i, x)
        _, _, _, _, _, flat, springs, bursts = THINGS[name]
        t0 = LEAD + SEG * i
        touch, crush, up, done = t0 + 1.0, t0 + 2.2, t0 + 3.0, t0 + SEG
        fr = lambda t: round(t * FPS)  # noqa: E731
        ram.keyframe_insert("location", frame=fr(t0))
        ram.location.z = BASE + h
        ram.keyframe_insert("location", frame=fr(touch))
        ram.location.z = BASE + max(0.3, h * flat)
        ram.keyframe_insert("location", frame=fr(crush))
        ram.location.z = TOP
        ram.keyframe_insert("location", frame=fr(done))
        o.keyframe_insert("scale", frame=fr(touch))
        sz = max(0.3, h * flat) / h
        wide = 1 / math.sqrt(sz)  # keeps the volume
        o.scale = (wide, wide, sz)
        o.keyframe_insert("scale", frame=fr(crush))
        _EVENTS.append([round(touch, 3), 0.5, 0.0, "pile"])
        _EVENTS.append([round((touch + crush) / 2, 3), 0.8, 0.0, "plop" if bursts else "pile"])
        if springs:  # it springs back, wobbling, as the press lifts
            o.scale = (1, 1, 1)
            o.keyframe_insert("scale", frame=fr(up))
            for k, s in enumerate((1.18, 0.9, 1.05, 1.0)):
                o.scale = (1 / math.sqrt(s), 1 / math.sqrt(s), s)
                o.keyframe_insert("scale", frame=fr(up) + 4 * (k + 1))
            _EVENTS.append([round(up, 3), 0.6, 0.0, "peg"])
        else:
            o.keyframe_insert("scale", frame=fr(done))
        if bursts:  # juice everywhere
            _splash(f"juice{i}", __import__("mathutils").Vector((x, 0, BASE + 1.0)), fr(touch + 0.3),
                    _mat("juice", (0.95, 0.5, 0.05), rough=0.1), 0.9, rng)  # fmt: skip
    for ob in sc.objects:  # the plate and the thing must move together: no easing on either
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    _END[0] = min(frames, round((LEAD + SEG * len(names) + 0.8) * FPS))
    sc.frame_end = _END[0]
    return {"count": len(names), "things": names, "frames": _END[0], "fps": FPS}


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    return sorted(_EVENTS), _END[0]


def stage(seed: int = 1, end: int | None = None) -> None:
    """Workshop light, a camera that cuts from press to press, and the name of each thing big at the top."""
    sc = bpy.context.scene
    names = pick(seed)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.12, 0.11, 0.1, 1)
    _box("wall", (90, 40, 40), (400, 2, 100), _mat("wall", (0.35, 0.36, 0.38), rough=0.9), passive=False)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 50, "VERTICAL", 36
    sc.camera = cam
    white, bg = _mat("label", (1, 1, 1), emit=1.5), _mat("label_bg", (0.08, 0.08, 0.09), rough=0.6)
    for i, name in enumerate(names):
        x = i * 60.0
        light = bpy.data.objects.new(f"light{i}", bpy.data.lights.new(f"light{i}", "AREA"))
        light.data.energy, light.data.size, light.data.color = 9000, 14, (1, 0.93, 0.84)
        light.location, light.rotation_euler = (x + 10, -22, 30), (math.radians(40), 0, math.radians(25))
        sc.collection.objects.link(light)
        f0 = 1 if i == 0 else round((LEAD + SEG * i) * FPS)
        f1 = round((LEAD + SEG * (i + 1)) * FPS) - 1
        cam.location, cam.rotation_euler = (x + 3, -32, 10), (math.radians(85), 0, math.radians(5))
        cam.keyframe_insert("location", frame=f0)
        cam.keyframe_insert("rotation_euler", frame=f0)
        cam.location = (x + 2.4, -27, 9.5)  # a slow push in
        cam.keyframe_insert("location", frame=f1)
        txt = bpy.data.curves.new(f"label{i}", "FONT")
        txt.body, txt.align_x, txt.size, txt.extrude = name.upper(), "CENTER", 0.8, 0.02
        t = bpy.data.objects.new(f"label{i}", txt)
        t.data.materials.append(white)
        sc.collection.objects.link(t)
        t.parent = cam
        t.location = (0, 3.75, -14)
        plate = bpy.data.objects.new(f"label_bg{i}", bpy.data.meshes.new(f"label_bg{i}"))
        plate.data.from_pydata([(-2.6, -0.3, -0.05), (2.6, -0.3, -0.05), (2.6, 1.0, -0.05), (-2.6, 1.0, -0.05)], [],
                               [(0, 1, 2, 3)])  # fmt: skip
        plate.data.materials.append(bg)
        sc.collection.objects.link(plate)
        plate.parent = t
        for obj in (t, plate):
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=1)
            obj.hide_render = False
            obj.keyframe_insert("hide_render", frame=f0)
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=f1 + 1)
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
