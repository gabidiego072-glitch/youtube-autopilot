"""A steel ball dropped on a cube made of a thousand small metal beads, three times, each ball heavier: 1 kg barely
dents it, the next one sinks in, the last one blows the cube apart. The weight is shown big at the top. Real
rigid-body physics (Bullet), the beads asleep until something hits them, so the cube stands still until then.
Reference from the owner (Dec 3): a TikTok "1 KG / 5 KG / 10 KG" ball-on-a-cube simulation.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy

from render_engines.satisfy.galton import _clear, _mat, _rigid

FPS = 30
GRAV = 98.1  # 10x scale, like the Galton board: Bullet is stable with big objects
BEAD_R = 0.5
N = 9  # beads per side
GLUE = float(__import__("os").environ.get("CRUSH_GLUE", "0.6"))  # how hard the magnetic beads hold on (impulse)
SEG = 4.2  # seconds per drop
GAP_X = 120.0  # the three cubes stand far apart in the same world
DROP_Z = 34.0
# bead colours (linear RGB) for a metallic look; one set per video
BEADS = {
    "teal": (0.02, 0.32, 0.26),
    "gold": (0.8, 0.55, 0.18),
    "silver": (0.8, 0.8, 0.82),
    "red": (0.55, 0.03, 0.03),
    "blue": (0.03, 0.12, 0.5),
}
ROUNDS = {  # label and ball mass (the beads weigh 0.02 each); ball radius grows a little with the mass
    0: [("1 KG", 2.0, 2.4), ("5 KG", 12.0, 2.8), ("10 KG", 60.0, 3.2)],
    1: [("1 KG", 2.0, 2.4), ("10 KG", 20.0, 2.9), ("100 KG", 200.0, 3.6)],
}
_EVENTS: list = []


def plan(seed: int) -> dict:
    colour = sorted(BEADS)[seed % len(BEADS)]
    return {"colour": colour, "rounds": ROUNDS[seed % len(ROUNDS)]}


def _sphere_mesh(name, r, subdiv, mat):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    return me


def _floor():
    m = bpy.data.materials.new("checker")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = 60.0
    ch.inputs["Color1"].default_value = (0.8, 0.8, 0.8, 1)
    ch.inputs["Color2"].default_value = (0.04, 0.045, 0.06, 1)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(coord.outputs["Generated"], ch.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.15
    bpy.ops.mesh.primitive_plane_add(size=800, location=(GAP_X, 0, 0))
    fl = bpy.context.object
    fl.data.materials.append(m)
    _rigid(fl, "PASSIVE", "BOX", friction=0.6, bounce=0.2)


_TEMPLATES: dict = {}


def _template_constraint():
    """One FIXED joint made with the operator; every other joint is a copy of it (the operator is far too slow to
    call thousands of times: it rebuilds the scene each call)."""
    if "joint" not in _TEMPLATES:
        e = bpy.data.objects.new("joint_tpl", None)
        bpy.context.scene.collection.objects.link(e)
        bpy.context.view_layer.objects.active = e
        bpy.ops.rigidbody.constraint_add(type="FIXED")
        e.rigid_body_constraint.use_breaking = True
        e.rigid_body_constraint.breaking_threshold = GLUE
        e.rigid_body_constraint.enabled = False  # the template itself holds nothing
        _TEMPLATES["joint"] = e
    return _TEMPLATES["joint"]


def _glue(grid: dict, name: str) -> None:
    """Magnetic beads: each one held to its neighbours by a joint that breaks under a hard enough hit."""
    sc = bpy.context.scene
    tpl = _template_constraint()
    joints = sc.rigidbody_world.constraints
    k = 0
    for (a, b, c), o in grid.items():
        for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            other = grid.get((a + d[0], b + d[1], c + d[2]))
            if other is None:
                continue
            e = tpl.copy()
            e.name = f"{name}_{k}"
            e.location = (o.location + other.location) / 2
            sc.collection.objects.link(e)
            if e.name not in joints.objects:
                joints.objects.link(e)
            rc = e.rigid_body_constraint
            rc.enabled = True
            rc.object1, rc.object2 = o, other
            k += 1


def _bead_template(mesh):
    if "bead" not in _TEMPLATES:
        o = bpy.data.objects.new("bead_tpl", mesh)
        bpy.context.scene.collection.objects.link(o)
        _rigid(o, "ACTIVE", "SPHERE", friction=0.5, bounce=0.1)
        o.rigid_body.mass = 0.05
        o.rigid_body.use_deactivation = True
        o.rigid_body.use_start_deactivated = True  # asleep: the cube stands until it is hit
        o.location = (0, 0, -500)  # out of sight, under the floor, and far from everything
        o.rigid_body.enabled = False
        o.hide_render = True
        _TEMPLATES["bead"] = o
    return _TEMPLATES["bead"]


def build(seed: int = 1, frames: int = 600) -> dict:
    _clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    p = plan(seed)
    rounds = p["rounds"]
    end = round((0.6 + SEG * len(rounds)) * FPS)
    sc.frame_start, sc.frame_end = 1, end
    sc.gravity = (0, 0, -GRAV)
    bpy.ops.rigidbody.world_add()
    rbw = sc.rigidbody_world
    rbw.substeps_per_frame, rbw.solver_iterations = 10, 10
    rbw.point_cache.frame_start, rbw.point_cache.frame_end = 1, end
    _floor()
    bead_mat = _mat("bead", BEADS[p["colour"]], rough=0.18, metal=0.9)
    bead = _sphere_mesh("bead", BEAD_R, 2, bead_mat)
    steel = _mat("steel", (0.85, 0.85, 0.87), rough=0.05, metal=1.0)
    rng = random.Random(seed)
    _EVENTS.clear()
    _TEMPLATES.clear()
    for i, (_label, mass, radius) in enumerate(rounds):
        cx = i * GAP_X
        side = N * 2 * BEAD_R
        grid = {}
        for a in range(N):
            for b in range(N):
                for c in range(N):
                    o = _bead_template(bead).copy()
                    o.name = f"bead{i}_{a}_{b}_{c}"
                    o.rigid_body.enabled, o.hide_render = True, False
                    o.location = (cx - side / 2 + BEAD_R + a * 2 * BEAD_R, -side / 2 + BEAD_R + b * 2 * BEAD_R,
                                  BEAD_R + c * 2 * BEAD_R * 0.999)  # fmt: skip
                    sc.collection.objects.link(o)
                    if o.name not in sc.rigidbody_world.collection.objects:
                        sc.rigidbody_world.collection.objects.link(o)
                    grid[a, b, c] = o
        _glue(grid, f"glue{i}")
        ball = bpy.data.objects.new(f"ball{i}", _sphere_mesh(f"ballm{i}", radius, 4, steel))
        sc.collection.objects.link(ball)
        drop = round((0.6 + SEG * i + 0.6) * FPS)
        ball.location = (cx + rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), DROP_Z + 400)  # waiting high above
        _rigid(ball, "ACTIVE", "SPHERE", friction=0.4, bounce=0.1)
        ball.rigid_body.mass = mass
        ball.rigid_body.kinematic = True  # held by hand until its turn...
        ball.keyframe_insert("location", frame=1)
        ball.keyframe_insert("rigid_body.kinematic", frame=drop - 1)
        ball.location.z = DROP_Z
        ball.keyframe_insert("location", frame=drop - 2)
        ball.keyframe_insert("location", frame=drop - 1)
        ball.rigid_body.kinematic = False  # ...then let go
        ball.keyframe_insert("rigid_body.kinematic", frame=drop)
        fall = math.sqrt(2 * (DROP_Z - side - radius) / GRAV)
        _EVENTS.append([round(drop / FPS + fall, 3), min(1.0, 0.5 + mass / 120), 0.0, "plop"])
    for ob in sc.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
    bpy.ops.ptcache.bake_all(bake=True)
    return {"count": len(rounds), "rounds": [r[0] for r in rounds], "colour": p["colour"], "frames": end, "fps": FPS}


def impacts(frames: int, fps: int = FPS) -> tuple[list, int]:
    """The ball's thud, then a rattle of clacks as the beads scatter (how many move each frame)."""
    sc = bpy.context.scene
    beads = [o for o in sc.objects if o.name.startswith("bead") and "tpl" not in o.name]
    prev = None
    events = list(_EVENTS)
    for f in range(1, sc.frame_end + 1, 2):
        sc.frame_set(f)
        pos = [o.matrix_world.translation.z for o in beads]
        if prev is not None:
            moving = sum(1 for a, b in zip(pos, prev, strict=True) if abs(a - b) > 0.15)
            for k in range(min(3, moving // 12)):
                events.append([round((f + k * 0.6) / fps, 3), min(1.0, moving / 300), 0.0, "pile"])
        prev = pos
    return sorted(events), sc.frame_end


def stage(seed: int = 1, end: int | None = None) -> None:
    """Sky, sun and a camera that cuts from cube to cube, with the weight written big at the top."""
    sc = bpy.context.scene
    p = plan(seed)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.68, 0.85, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 4.0, math.radians(3)
    sun.rotation_euler = (math.radians(40), 0, math.radians(35))
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 50, "VERTICAL", 36
    cam.data.dof.use_dof, cam.data.dof.aperture_fstop = True, 2.8
    sc.camera = cam
    label_bg = _mat("label_bg", (0.15, 0.3, 0.28), rough=0.6)
    white = _mat("label", (1, 1, 1), emit=1.5)
    for i, (label, _mass, _r) in enumerate(p["rounds"]):
        cx = i * GAP_X
        f0 = 1 if i == 0 else round((0.6 + SEG * i) * FPS)
        cam.location = (cx + 14, -46, 18)
        cam.rotation_euler = (math.radians(77), 0, math.radians(17))
        cam.keyframe_insert("location", frame=f0)
        cam.keyframe_insert("rotation_euler", frame=f0)
        cam.location = (cx + 12, -40, 16)  # a slow push in
        cam.keyframe_insert("location", frame=round((0.6 + SEG * (i + 1)) * FPS) - 1)
        cam.data.dof.focus_distance = 44
        # the weight, big at the top of the frame, only during its round
        txt = bpy.data.curves.new(f"label{i}", "FONT")
        txt.body, txt.align_x, txt.size, txt.extrude = label, "CENTER", 1.1, 0.02
        t = bpy.data.objects.new(f"label{i}", txt)
        t.data.materials.append(white)
        sc.collection.objects.link(t)
        t.parent = cam
        t.location = (0, 3.6, -14)
        bg = bpy.data.objects.new(f"label_bg{i}", bpy.data.meshes.new(f"label_bg{i}"))
        bg.data.from_pydata([(-2.0, -0.35, -0.05), (2.0, -0.35, -0.05), (2.0, 1.25, -0.05), (-2.0, 1.25, -0.05)], [],
                            [(0, 1, 2, 3)])  # fmt: skip
        bg.data.materials.append(label_bg)
        sc.collection.objects.link(bg)
        bg.parent = t
        f1 = round((0.6 + SEG * (i + 1)) * FPS)
        for obj in (t, bg):
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=1)
            obj.hide_render = False
            obj.keyframe_insert("hide_render", frame=f0)
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=f1)
    for fc in cam.animation_data.action.fcurves:  # a steady push; the jump to the next cube lasts one frame: a cut
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
