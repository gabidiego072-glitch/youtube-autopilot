"""A Galton board: hundreds of marbles pour through a triangle of pegs into bins and pile up into a bell curve.

Real rigid-body physics (Blender's Bullet), baked once; every render shard loads the same baked .blend. The world is
built at 10x scale with 10x gravity: Bullet is stable with big objects and the motion still reads as real.
"""

from __future__ import annotations

import colorsys
import math
import random

import bmesh
import bpy

FPS = 30
SCALE_G = 98.1
W, H = 40.0, 72.0  # the board (x across, z up), 9:16-ish
BALL_R = 0.62
PEG_R = 0.42
GAP = 1.6  # board depth: balls stay in one plane between the back and the glass
COLOURS = 12


def _clear() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _mat(name, rgb, rough=0.25, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def _box(name, loc, size, mat, rot=(0, 0, 0), passive=True, visible=True, friction=0.3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location, ob.scale, ob.rotation_euler = loc, size, rot
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    if passive:
        _rigid(ob, "PASSIVE", "BOX", friction=friction)
    ob.hide_render = not visible
    return ob


def _rigid(ob, kind, shape, friction=0.3, bounce=0.35):
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.rigidbody.object_add(type=kind)
    rb = ob.rigid_body
    rb.collision_shape = shape
    rb.friction, rb.restitution = friction, bounce
    rb.collision_margin = 0.02
    ob.select_set(False)


def build(seed: int = 1, balls: int = 380, frames: int = 720, hue: float = 0.0) -> dict:
    """Builds and bakes the scene. Returns facts for the soundtrack and the title."""
    _clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, frames
    sc.gravity = (0, 0, -SCALE_G)
    bpy.ops.rigidbody.world_add()
    rbw = sc.rigidbody_world
    rbw.substeps_per_frame, rbw.solver_iterations = 20, 20
    rbw.point_cache.frame_start, rbw.point_cache.frame_end = 1, frames
    rng = random.Random(seed)

    wood = _mat("board", (0.035, 0.03, 0.06), rough=0.6)
    frame_m = _mat("frame", (0.85, 0.86, 0.9), rough=0.2, metal=0.8)
    # back panel, glass (invisible, collides), side walls, floor
    tall = H + 16  # the back, the glass and the sides go above the hopper: no marble can fall out of the board
    # no friction on the back and the glass: marbles rubbing on them would jam in the hopper
    _box("back", (0, GAP / 2 + 0.2, tall / 2), (W + 2, 0.4, tall + 2), wood, friction=0.0)
    _box("glass", (0, -GAP / 2 - 0.2, tall / 2), (W + 2, 0.4, tall + 2), None, visible=False, friction=0.0)
    for s in (-1, 1):
        _box(f"side{s}", (s * (W / 2 + 0.5), 0, tall / 2), (1.0, GAP + 0.8, tall + 2), frame_m)
    _box("floor", (0, 0, -0.5), (W + 2, GAP + 0.8, 1.0), frame_m)
    # funnel at the top: a steep V whose mouth lets ~3 marbles through side by side
    theta, gap, mouth_z = math.radians(42), 4.4, H - 14
    length = (W / 2 - gap / 2) / math.cos(theta) + 1.0
    for s in (-1, 1):
        cx = s * (gap / 2 + (length / 2) * math.cos(theta))
        cz = mouth_z + (length / 2) * math.sin(theta)
        _box(f"funnel{s}", (cx, 0, cz), (length, GAP + 0.8, 0.8), frame_m, rot=(0, -s * theta, 0), friction=0.05)
    # pegs: staggered rows across the whole width (no corners for marbles to get stuck in)
    dx = 3.0  # gap between pegs ~1.7 marbles: they bounce through, never bridge
    top = mouth_z - 6
    rows = 13
    bin_top = top - rows * dx * 0.87 - 1.0
    for r in range(rows):
        z = top - r * dx * 0.87
        x = -W / 2 + (dx / 2 if r % 2 else dx)
        while x < -W / 2 + 1.9:  # never a peg so close to a wall that a marble cannot pass
            x += dx
        k = 0
        while x < W / 2 - 1.9:
            peg = bpy.data.objects.new(f"peg{r}_{k}", _cyl_mesh())
            peg.location, peg.rotation_euler = (x, 0, z), (math.pi / 2, 0, 0)
            sc.collection.objects.link(peg)
            _rigid(peg, "PASSIVE", "CYLINDER", bounce=0.25)
            x += dx
            k += 1
        if r % 3 == 1:  # deflectors on both walls push marbles back into the pegs (a bell, not two side columns)
            for s in (-1, 1):
                _box(f"defl{r}{s}", (s * (W / 2 - 1.0), 0, z - 0.6), (2.6, GAP + 0.8, 0.35), frame_m,
                     rot=(0, s * math.radians(-40), 0))  # fmt: skip
    # bins
    nbins = 13
    for k in range(1, nbins):
        x = (k - nbins / 2) * (W / nbins)
        _box(f"bin{k}", (x, 0, bin_top / 2), (0.3, GAP + 0.8, bin_top), frame_m)
    # the marbles, stacked in the hopper above the funnel, coloured in bands (the pile becomes a rainbow)
    sphere = _sphere_mesh()
    mats = [
        _mat(f"marble{c}", colorsys.hsv_to_rgb((c / COLOURS + hue) % 1.0, 0.85, 1.0), rough=0.08)
        for c in range(COLOURS)
    ]
    # marbles stacked inside the V, row by row from the mouth up, as wide as the V is at each height
    placed, z = 0, mouth_z + 2.0
    while placed < balls and z < H + 12:
        half = gap / 2 + (z - mouth_z) / math.tan(theta) - BALL_R * 1.6
        n = max(1, int(2 * half / (BALL_R * 2.15)))
        for c in range(n):
            if placed >= balls:
                break
            x = (c - (n - 1) / 2) * (BALL_R * 2.15) + rng.uniform(-0.05, 0.05)
            b = bpy.data.objects.new(f"ball{placed}", sphere)
            b.location = (x, rng.uniform(-0.05, 0.05), z)
            sc.collection.objects.link(b)
            b.material_slots[0].link = "OBJECT"  # one shared mesh, a colour per marble
            b.material_slots[0].material = mats[(placed * COLOURS // balls) % COLOURS]
            _rigid(b, "ACTIVE", "SPHERE", friction=0.1, bounce=0.25)
            placed += 1
        z += BALL_R * 2.1
    bpy.ops.ptcache.bake_all(bake=True)
    return {"balls": balls, "frames": frames, "fps": FPS}


_CYL = None
_SPH = None


def _cyl_mesh():
    global _CYL
    if _CYL is None or _CYL.name not in bpy.data.meshes:
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=PEG_R, radius2=PEG_R, depth=GAP + 0.6)
        _CYL = bpy.data.meshes.new("peg")
        bm.to_mesh(_CYL)
        bm.free()
        _CYL.polygons.foreach_set("use_smooth", [True] * len(_CYL.polygons))
        _CYL.materials.append(_mat("pegm", (0.95, 0.95, 0.97), rough=0.15, metal=0.9))
    return _CYL


def _sphere_mesh():
    global _SPH
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=BALL_R)
    _SPH = bpy.data.meshes.new("marble")
    bm.to_mesh(_SPH)
    bm.free()
    _SPH.polygons.foreach_set("use_smooth", [True] * len(_SPH.polygons))
    _SPH.materials.append(_mat("marble_base", (1, 1, 1)))
    return _SPH


def stage(seed: int = 1) -> None:
    """Camera, lights and world for the baked scene (portrait 9:16)."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.015, 0.04, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.location = (0, -112, H / 2 + 5)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    cam.data.lens = 50
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 36
    sc.camera = cam
    aim = bpy.data.objects.new("aim", None)
    aim.location = (0, 0, H / 2)
    sc.collection.objects.link(aim)
    for loc, e, c in (((25, -40, 70), 60000, (1, 0.92, 0.85)), ((-30, -45, 20), 30000, (0.6, 0.7, 1))):
        light = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
        light.data.energy, light.data.size, light.data.color = e, 25, c
        light.location = loc
        sc.collection.objects.link(light)
        track = light.constraints.new("TRACK_TO")
        track.target, track.track_axis = aim, "TRACK_NEGATIVE_Z"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920


def impacts(frames: int, fps: int = FPS, per_frame: int = 5, threshold: float = 9.0) -> tuple[list, int]:
    """From the baked motion: the strongest hits of every frame (time, strength 0-1, x -1..1, kind) and the last
    frame where anything still moves. Kinds: 'peg' up in the pegs, 'pile' on the floor or in the bins."""
    sc = bpy.context.scene
    balls = [o for o in sc.objects if o.name.startswith("ball")]
    prev = prev_v = None
    events, last_motion = [], 1
    for f in range(1, frames + 1):
        sc.frame_set(f)
        pos = [o.matrix_world.translation.copy() for o in balls]
        if prev is not None:
            vel = [(p - q) * fps for p, q in zip(pos, prev, strict=True)]
            if max(v.length for v in vel) > 2.0:
                last_motion = f
            if prev_v is not None:
                hits = []
                for p, v, w in zip(pos, vel, prev_v, strict=True):
                    dv = (v - w).length
                    if dv > threshold:
                        hits.append((dv, p))
                hits.sort(key=lambda h: -h[0])
                for dv, p in hits[:per_frame]:
                    kind = "pile" if p.z < 17 else "peg"
                    events.append([round(f / fps, 3), round(min(1.0, dv / 60.0), 3), round(p.x / (W / 2), 3), kind])
            prev_v = vel
        prev = pos
    return events, last_motion
