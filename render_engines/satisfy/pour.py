"""Four things poured onto plates, one after the other, from the thickest to the runniest: a thick paste stacks up in
tight coils, honey folds into a loose rope, syrup coils once and spreads, and water just splashes flat. The camera
moves along the table from one pour to the next, then pulls back for all four. Real-looking materials; the coiling
is drawn by hand along a growing curve, not simulated.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.satisfy.galton import _box, _clear, _mat, _wood
from render_engines.satisfy.liquids import _cylinder, _splash

FPS = 30
NOZZLE = 26.0  # how high it pours from
SPACING = 11.0
POUR_S = 4.2  # seconds each pour lasts
# name: (colour, transmission, roughness, stream radius, coil radius, coil turns, puddle radius, splash)
SUBSTANCES = {
    "peanut butter": ((0.42, 0.2, 0.06), 0.0, 0.55, 0.55, 0.9, 9, 0.0, 0.0),
    "caramel": ((0.55, 0.22, 0.03), 0.3, 0.2, 0.45, 1.3, 7, 1.2, 0.0),
    "slime": ((0.25, 0.75, 0.3), 0.5, 0.15, 0.45, 1.2, 7, 1.0, 0.0),
    "honey": ((0.85, 0.45, 0.03), 0.8, 0.06, 0.32, 1.6, 5, 2.4, 0.0),
    "chocolate syrup": ((0.1, 0.035, 0.015), 0.0, 0.12, 0.3, 1.8, 3, 3.2, 0.05),
    "maple syrup": ((0.5, 0.16, 0.02), 0.75, 0.05, 0.25, 1.8, 2, 3.6, 0.1),
    "milk": ((0.92, 0.9, 0.86), 0.0, 0.2, 0.22, 0.0, 0, 4.2, 0.5),
    "water": ((0.45, 0.72, 0.95), 0.6, 0.02, 0.2, 0.0, 0, 4.6, 0.8),
}
ORDER = list(SUBSTANCES)  # thickest first
_EVENTS: list = []
_END = [1]


def pick(seed: int) -> list:
    """Four substances, always one thick, one in between and the runniest last; which ones depends on the seed."""
    rng = random.Random(seed * 13 + 1)
    names = [rng.choice(ORDER[0:3]), rng.choice(ORDER[3:5]), rng.choice(ORDER[5:7]), "water"]
    return sorted(names, key=ORDER.index)


def _material(name):
    rgb, trans, rough = SUBSTANCES[name][:3]
    m = _mat(f"sub_{name}", rgb, rough=rough)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = 1.4
    return m


def _coil(name, at: Vector, r_stream, r_coil, turns, f0, f1, mat):
    """A rope of paste folding on itself: a helix that stacks up, drawn as it grows."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = r_stream, 4, True
    sp = cu.splines.new("POLY")
    n = max(2, turns * 24)
    sp.points.add(n - 1)
    rise = r_stream * 1.7
    for k in range(n):
        t = k / 24
        r = r_coil * (1 - 0.25 * k / n)  # each turn a little tighter, like a real pile
        sp.points[k].co = (at.x + r * math.cos(t * 2 * math.pi), at.y + r * math.sin(t * 2 * math.pi),
                           at.z + r_stream + rise * t, 1)  # fmt: skip
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(mat)
    cu.bevel_factor_end = 0.0
    cu.keyframe_insert("bevel_factor_end", frame=f0)
    cu.bevel_factor_end = 1.0
    cu.keyframe_insert("bevel_factor_end", frame=f1)
    return at.z + r_stream * 2 + rise * turns


def build(seed: int = 1, frames: int = 900) -> dict:
    _clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, frames
    rng = random.Random(seed)
    _box("table", (0, 0, -1.0), (300, 120, 2.0), _wood("table", (0.32, 0.17, 0.07), (0.16, 0.07, 0.025), 0.5),
         passive=False)  # fmt: skip
    plate = _mat("plate", (0.06, 0.07, 0.085), rough=0.2)  # dark slate plates: milk and water show on them
    steel = _mat("steel", (0.75, 0.75, 0.78), rough=0.15, metal=1.0)
    names = pick(seed)
    _EVENTS.clear()
    t = 1.0
    for i, name in enumerate(names):
        x = (i - 1.5) * SPACING
        _cylinder(f"plate{i}", 4.6, 0.25, 0.0, plate).location.x = x
        _cylinder(f"rim{i}", 5.0, 0.12, 0.25, plate).location.x = x
        top = Vector((x, 0, 0.3))
        mat = _material(name)
        _, _, _, r_s, r_c, turns, puddle, splash = SUBSTANCES[name]
        f0, f1 = round(t * FPS), round((t + POUR_S) * FPS)
        fall = math.sqrt(2 * NOZZLE / 60.0)
        land = f0 + round(fall * FPS)
        # the spout: a steel jug lip above the plate
        _cylinder(f"spout{i}", 1.0, 2.0, NOZZLE, steel).location.x = x
        # the falling stream: grows down from the spout, then stays until the pour ends, then lets go
        stream = _cylinder(f"stream{i}", r_s * 0.8, NOZZLE, 0.0, mat, segments=16)
        stream.location = (x, 0, 0)
        stream.scale = (1, 1, 0.001)
        stream.location.z = NOZZLE
        stream.keyframe_insert("scale", frame=f0)
        stream.keyframe_insert("location", frame=f0)
        stream.scale = (1, 1, 1)
        stream.location.z = 0
        stream.keyframe_insert("scale", frame=land)
        stream.keyframe_insert("location", frame=land)
        stream.keyframe_insert("scale", frame=f1)
        stream.keyframe_insert("location", frame=f1)
        stream.scale = (1, 1, 0.001)
        stream.keyframe_insert("scale", frame=f1 + round(fall * FPS))
        _EVENTS.append([round(land / FPS, 3), 0.4 + splash * 0.5, (i - 1.5) / 1.5, "plop"])
        if puddle:  # it spreads into a puddle
            pool = _cylinder(f"puddle{i}", 1.0, 0.25, 0.3, mat, segments=48)
            pool.location.x = x
            pool.scale = (0.05, 0.05, 1)
            pool.keyframe_insert("scale", frame=land)
            pool.scale = (puddle, puddle, 1)
            pool.keyframe_insert("scale", frame=f1 + 20)
        if turns:
            _coil(f"coil{i}", top, r_s, r_c, turns, land, f1, mat)
            for k in range(turns):  # a soft note for every fold
                _EVENTS.append([round((land + (f1 - land) * k / turns) / FPS, 3), 0.35, (i - 1.5) / 1.5, "peg"])
        if splash:
            _splash(f"s{i}", top + Vector((0, 0, 0.2)), land, mat, splash, rng)
        t += POUR_S + 0.6
    _END[0] = min(frames, round((t + 2.5) * FPS))
    sc.frame_end = _END[0]
    return {"count": len(names), "liquids": names, "frames": _END[0], "fps": FPS}


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    return sorted(_EVENTS), _END[0]


def stage(seed: int = 1, end: int | None = None) -> None:
    """Warm light; the camera moves along the table from pour to pour, then pulls back for all four."""
    sc = bpy.context.scene
    end = end or sc.frame_end
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.18, 0.16, 1)
    _box("wall", (0, 45, 40), (300, 2, 100), _mat("wall", (0.55, 0.5, 0.44), rough=0.9), passive=False)
    aim = bpy.data.objects.new("aim", None)
    sc.collection.objects.link(aim)
    for loc, e, c in (((25, -30, 45), 32000, (1, 0.92, 0.82)), ((-30, -20, 15), 12000, (0.85, 0.9, 1)),
                      ((0, 30, 30), 15000, (1, 1, 1))):  # fmt: skip
        light = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
        light.data.energy, light.data.size, light.data.color = e, 22, c
        light.location = loc
        sc.collection.objects.link(light)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 45, "VERTICAL", 36
    track = cam.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    sc.camera = cam
    t = 1.0
    for i in range(4):  # close on each pour while it happens
        x = (i - 1.5) * SPACING
        for f, dz in ((round((t - 0.4) * FPS), 0), (round((t + POUR_S) * FPS), -2)):
            cam.location = (x + 3, -30, 13 + dz)
            cam.keyframe_insert("location", frame=max(1, f))
            aim.location = (x, 0, 9 + dz)
            aim.keyframe_insert("location", frame=max(1, f))
        t += POUR_S + 0.6
    cam.location = (-40, -22, 16)  # all four at the end, along the table
    cam.keyframe_insert("location", frame=min(end, round((t + 1.0) * FPS)))
    aim.location = (-2, 0, 2)
    aim.keyframe_insert("location", frame=min(end, round((t + 1.0) * FPS)))
    for li in [o for o in sc.objects if o.type == "LIGHT"]:
        tr = li.constraints.new("TRACK_TO")
        tr.target, tr.track_axis = aim, "TRACK_NEGATIVE_Z"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
