"""'What if your water gun was GIANT?' (Dec 10, for Dec 11: a toy everybody knows, scaled up, with a big visible
effect; an idea that has never been on either channel). On the BEACH (worlds.beach):
  you pump a giant water gun -> it blasts a sandcastle flat -> it shoots a beach ball into the sky -> the umbrellas
  fly off -> it pushes a sailboat across the sea -> the spray makes a giant rainbow -> it reaches the top of the
  lighthouse -> it pushes YOU backwards across the sand -> it runs dry, you fill it up in the sea... and aim again.
params: stage (one of STAGES).
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "pump", "castle", "ball", "umbrellas", "boat", "rainbow", "lighthouse", "back", "again")
SPOT = Vector((18.0, -12.0, 0.0))  # you stand on the sand, facing the sea (+x)
NOZZLE = Vector((3.2, 0.0, 0.0))  # the gun's muzzle in its own frame (it points along +x)


def _linear(ob) -> None:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def _gun(loc, yaw: float = 0.0):
    """A giant toy water gun: an orange body, a see-through blue tank on top, a green pump grip, a yellow muzzle."""
    root = P._empty("wg_root", tuple(loc))
    root.rotation_euler = (0, 0, yaw)
    root.scale = (0.7, 0.7, 0.7)
    orange, green, yellow = (
        P.mat("wg_orange", "#ff8c1a", 0.4),
        P.mat("wg_green", "#3ddc84", 0.4),
        P.mat("wg_yellow", "#ffd23f", 0.4),
    )
    body = P._mesh_object(
        "wg_body",
        [
            (orange, [((0.6, 0, -0.4), (2.2, 0.7, 0.8)), ((-0.2, 0, -1.1), (0.35, 0.3, 0.8))]),
            (green, [((2.0, 0, -0.55), (0.8, 0.45, 0.35))]),
        ],
    )
    barrel = W.cones("wg_barrel", orange, [(0, 0, 1.7, 0.26, 0.26, 1.3)], 16)
    tip = W.cones("wg_tip", yellow, [(0, 0, 3.0, 0.3, 0.2, 0.2)], 16)
    for ob in (barrel, tip):
        ob.rotation_euler = (0, math.pi / 2, 0)
        ob.location = (-0.0, 0, 0)
    tank = W.spheres("wg_tank", P.clear_glass("wg_tank_glass", "#bfe9ff"), [(0.4, 0, 0.75, 0.95, 0.45, 0.45)], 2)
    water = W.spheres("wg_tank_water", P.mat("wg_water", "#36a9e1", 0.1, emit=0.2), [(0, 0, 0, 0.85, 0.38, 0.38)], 2)
    water.location = (0.4, 0, 0.75)
    for ob in (body, barrel, tip, tank, water):
        ob.parent = root
    return root, water


def _jet(origin, target, apex: float, f_a: int, f_b: int, n: int = 70, period: int = 14, seed: int = 1, spread=0.6):
    """A stream of water drops flying from `origin` to `target` in an arc `apex` metres high, over and over."""
    rng = random.Random(seed)
    o, t = Vector(origin), Vector(target)
    me = W.spheres(
        "wg_drop_src", P.mat("wg_water_jet", "#3fb4f5", 0.1, emit=0.4), [(0, 0, 0, 0.28, 0.28, 0.28)], 2
    ).data
    bpy.data.objects.remove(bpy.data.objects["wg_drop_src"], do_unlink=True)
    for i in range(n):
        ob = bpy.data.objects.new(f"wg_water_drop{i}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.visible_shadow = False
        off = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * spread
        start = f_a - period + rng.randrange(period)
        key(ob, "scale", f_a - 1, (0, 0, 0))
        while start < f_b:
            for j in range(6):
                u = j / 5
                p = o.lerp(t + off * u * 4, u) + Vector((0, 0, apex * 4 * u * (1 - u)))
                f = start + int(period * u)
                if f >= f_a:
                    key(ob, "location", f, tuple(p))
                    s = 0.8 + 1.6 * u
                    key(ob, "scale", f, (s, s, s))
            start += period
        key(ob, "scale", f_b, (0, 0, 0))
        _linear(ob)


def _splash(at, f_a: int, f_b: int, n: int = 30, seed: int = 2, size: float = 1.0, colour: str = "#e8f8ff") -> None:
    """Spray (or sand) bursting up and out of a point."""
    rng = random.Random(seed)
    mat = P.mat(f"wg_puff{colour[1:]}", colour, 0.8, emit=0.4)
    for i in range(n):
        ob = W.spheres(f"wg_puff_spray{seed}_{i}", mat, [(0, 0, 0, 0.3 * size, 0.3 * size, 0.3 * size)], 2)
        ob.visible_shadow = False
        t = f_a + rng.randrange(max(1, f_b - f_a - 10))
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.6, 1.6))) * size * 3
        key(ob, "scale", t - 1, (0, 0, 0))
        key(ob, "location", t, tuple(Vector(at)))
        key(ob, "scale", t, (1, 1, 1))
        key(ob, "location", t + 10, tuple(Vector(at) + d))
        key(ob, "scale", t + 10, (1.6, 1.6, 1.6))
        key(ob, "scale", t + 12, (0, 0, 0))


def _castle(loc):
    x, y, _ = loc
    sand, top = P.mat("wg_sand", "#e3c17f", 0.95), P.mat("wg_sand_dark", "#c9a463", 0.95)
    base = P._mesh_object("wg_castle", [(sand, [((0, 0, 0), (4.0, 4.0, 1.4)), ((0, 0, 1.4), (2.0, 2.0, 1.4))])])
    towers = W.cones(
        "wg_towers", sand, [(sx * 1.8, sy * 1.8, 0, 0.6, 0.6, 2.4) for sx in (-1, 1) for sy in (-1, 1)], 16
    )
    roofs = W.cones("wg_roofs", top, [(sx * 1.8, sy * 1.8, 2.4, 0.7, 0.0, 0.9) for sx in (-1, 1) for sy in (-1, 1)], 16)
    flag = P._mesh_object("wg_flag", [(P.mat("wg_red", "#e63946", 0.5), [((0.4, 0, 3.6), (0.8, 0.05, 0.5))])])
    pole = W.cones("wg_flagpole", P.mat("w_pole", "#ecf0f1"), [(0, 0, 2.8, 0.04, 0.04, 1.4)], 6)
    root = P._empty("wg_castle_root", (x, y, 0))
    for ob in (base, towers, roofs, flag, pole):
        ob.parent = root
    return root


def _ball(name: str):
    ball = W.spheres(name, P.mat("wg_ball_red", "#e63946", 0.4), [(0, 0, 0, 0.9, 0.9, 0.9)], 3)
    band = W.cones(f"{name}_band", P.mat("wg_ball_white", "#ffffff", 0.4), [(0, 0, -0.3, 0.93, 0.93, 0.6)], 24)
    cap = W.cones(f"{name}_cap", P.mat("wg_ball_blue", "#219ebc", 0.4), [(0, 0, 0.5, 0.75, 0.4, 0.32)], 24)
    band.parent = cap.parent = ball
    return ball


def _umbrella(name: str, loc, colour: str):
    root = P._empty(name, tuple(loc))
    pole = W.cones(f"{name}_pole", P.mat("w_pole", "#ecf0f1"), [(0, 0, 0, 0.06, 0.06, 2.4)], 6)
    top = W.cones(f"{name}_top", P.mat(f"wg_umb{colour[1:]}", colour, 0.7), [(0, 0, 2.0, 1.8, 0.0, 0.7)], 12)
    pole.parent = top.parent = root
    return root


def _boat(name: str):
    root = P._empty(name)
    hull = P._mesh_object(f"{name}_hull", [(P.mat("w_hull", "#f2f2f2", 0.5), [((0, 0, -0.4), (6.5, 2.4, 1.2))])])
    mast = W.cones(f"{name}_mast", P.mat("w_mast", "#8a6b3d"), [(0, 0, 0.8, 0.08, 0.08, 7.0)], 6)
    me = bpy.data.meshes.new(f"{name}_sail")
    me.from_pydata([(0.2, 0, 1.6), (0.2, 0, 7.2), (-3.2, 0, 1.6)], [], [(0, 1, 2)])
    me.materials.append(P.mat("wg_sail", "#ff70a6", 0.9))
    sail = bpy.data.objects.new(f"{name}_sail", me)
    bpy.context.scene.collection.objects.link(sail)
    for ob in (hull, mast, sail):
        ob.parent = root
    return root


def _rainbow(centre, radius: float, f_a: int, f_b: int, yaw: float = 0.0):
    """A rainbow of seven bands in a vertical half circle; it grows up out of the spray."""
    root = P._empty("wg_rainbow", tuple(centre))
    root.rotation_euler = (0, 0, yaw)
    colours = ["#ff3b3b", "#ff9f1c", "#ffe14d", "#4cd964", "#2fa8ff", "#5856d6", "#b45cff"]
    for k, c in enumerate(colours):
        r = radius - k * radius * 0.035
        pts = [(r * math.cos(a / 40 * math.pi), 0, r * math.sin(a / 40 * math.pi)) for a in range(41)]
        band = P.rope(f"wg_puff_bow{k}", pts, radius * 0.018, P.mat(f"wg_puff_bow{k}", c, 0.6, emit=1.2))
        band.parent = root
        band.visible_shadow = False
    key(root, "scale", f_a, (1, 1, 0.01))
    key(root, "scale", f_b, (1, 1, 1))
    return root


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "lighthouse")
    stage = stage if stage in STAGES else "lighthouse"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.beach(scene)
    lamp = world["landmark"] + Vector((0, 0, 11))

    def holding(loc, yaw: float = -math.pi / 2):
        """You at `loc` facing the way the gun points (yaw -pi/2 = +x), the gun at your left hip (the camera side is
        your right, so you never hide behind it)."""
        you = _hero(tuple(loc), yaw, f0)
        fwd = Vector((-math.sin(yaw), math.cos(yaw), 0))
        side = Vector((math.cos(yaw), math.sin(yaw), 0))
        gun, water = _gun(Vector(loc) + fwd * 0.2 - side * 0.5 + Vector((0, 0, 1.15)), yaw + math.pi / 2)
        return you, gun, water

    def muzzle(gun) -> Vector:
        bpy.context.view_layer.update()
        return gun.matrix_world @ NOZZLE

    if stage == "hook":  # the jet arcing all the way out to the top of the lighthouse, a rainbow in the spray
        you, gun, _w = holding(SPOT + Vector((22, 0, 0)))
        gun.rotation_euler = (0, -0.35, gun.rotation_euler.z)
        _jet(muzzle(gun), lamp, 60, f0, f1, 110, 22, 3, 1.4)
        _splash(lamp, f0, f1, 40, 4, 2.0)
        _rainbow(Vector((90, 6, 0)), 46, f0, at(0.6), 0.0)
        _camera(scene, (SPOT.x + 14, SPOT.y - 14, 2.0), (90.0, 0.0, 22.0), 20, f0, f1, 0.25)
    elif stage == "pump":  # you pump it... and a GIANT jet of water blasts out
        you, gun, water = holding(SPOT)
        grip = bpy.data.objects["wg_body"]
        for f, dx in ((f0, 0.0), (at(0.1), -0.5), (at(0.2), 0.0), (at(0.3), -0.5), (at(0.4), 0.0)):
            key(grip, "location", f, (dx, 0, 0))
        key(water, "scale", at(0.4), (1, 1, 1))
        key(water, "scale", f1, (0.8, 1, 0.6))
        o = muzzle(gun)
        _jet(o, o + Vector((34, 2, -o.z)), 6, at(0.42), f1, 150, 12, 5, 0.35)
        _splash(o + Vector((34, 2, -o.z)), at(0.55), f1, 25, 6, 1.0)
        you.look_at(at(0.4), tuple(o + Vector((10, 0, 0))))
        _camera(scene, (SPOT.x - 6.0, SPOT.y - 7.5, 2.0), (SPOT.x + 2.5, SPOT.y, 1.5), 24, f0, f1, 0.35)
    elif stage == "castle":  # it blasts a sandcastle flat
        c = SPOT + Vector((14, 2, 0))
        castle = _castle(c)
        you, gun, _w = holding(SPOT)
        o = muzzle(gun)
        _jet(o, c + Vector((0, 0, 1.5)), 2.5, f0, f1, 120, 10, 7, 0.3)
        key(castle, "scale", at(0.25), (1, 1, 1))
        key(castle, "scale", at(0.7), (1.5, 1.5, 0.12))
        _splash(c + Vector((0, 0, 1.0)), at(0.2), f1, 40, 8, 1.0, "#e3c17f")
        _camera(scene, (SPOT.x - 6.0, SPOT.y - 8.5, 2.2), (SPOT.x + 3.0, SPOT.y, 1.3), 22, f0, f1, 0.25)
    elif stage == "ball":  # it shoots a beach ball high into the sky
        b0 = SPOT + Vector((7, 0, 0.9))
        ball = _ball("wg_ball")
        you, gun, _w = holding(SPOT)
        gun.rotation_euler = (0, -0.5, gun.rotation_euler.z)
        o = muzzle(gun)
        key(ball, "location", f0, tuple(b0))
        key(ball, "location", at(0.15), tuple(b0))
        key(ball, "location", f1, tuple(b0 + Vector((9, 0, 30))))
        key(ball, "rotation_euler", at(0.15), (0, 0, 0))
        key(ball, "rotation_euler", f1, (6, 3, 0))
        _jet(o, b0 + Vector((5, 0, 16)), 3, at(0.1), f1, 70, 10, 9, 0.6)
        _camera(scene, (SPOT.x + 1.0, SPOT.y - 12.0, 1.4), (SPOT.x + 9.0, SPOT.y, 8.0), 22, f0, f1, 0.25)
    elif stage == "umbrellas":  # the umbrellas fly off down the beach
        you, gun, _w = holding(SPOT, 0.0)  # facing +y, along the beach
        o = muzzle(gun)
        cols = ["#e74c3c", "#f1c40f", "#3498db", "#2ecc71", "#ecf0f1"]
        rng = random.Random(11)
        for k in range(5):
            p = SPOT + Vector((rng.uniform(-3, 3), 9 + 4 * k, 0))
            u = _umbrella(f"wg_umb{k}", p, cols[k])
            t = at(0.1 + 0.1 * k)
            key(u, "location", t, tuple(p))
            key(u, "location", t + 30, tuple(p + Vector((rng.uniform(-6, 6), 25, 14))))
            key(u, "rotation_euler", t, (0, 0, 0))
            key(u, "rotation_euler", t + 30, (rng.uniform(1, 2), 0, rng.uniform(2, 5)))
        _jet(o, SPOT + Vector((0, 22, 3)), 3, f0, f1, 120, 12, 12, 0.5)
        _camera(scene, (SPOT.x + 2.5, SPOT.y - 8.0, 2.2), (SPOT.x, SPOT.y + 6.0, 2.2), 22, f0, f1, 0.25)
    elif stage == "boat":  # it pushes a sailboat across the sea
        you, gun, _w = holding(Vector((38.0, -16.0, 0.0)))
        boat = _boat("wg_boat")
        o = muzzle(gun)
        key(boat, "location", f0, (58, -14, 0))
        key(boat, "location", f1, (90, -12, 0))
        _jet(o, Vector((60, -14, 3)), 4, f0, at(0.5), 60, 10, 13, 0.5)
        _jet(o, Vector((75, -13, 3)), 6, at(0.5), f1, 60, 12, 14, 0.5)
        _splash(Vector((62, -14, 0.5)), f0, f1, 30, 15, 1.2)
        _camera(scene, (28.0, -20.0, 2.4), (48.0, -15.0, 2.0), 22, f0, f1, 0.25)
    elif stage == "rainbow":  # the spray makes a giant rainbow
        you, gun, _w = holding(SPOT)
        gun.rotation_euler = (0, -0.7, gun.rotation_euler.z)
        o = muzzle(gun)
        _jet(o, o + Vector((30, 0, -o.z)), 22, f0, f1, 90, 18, 16, 2.5)
        _rainbow(Vector((50, -4, 0)), 34, f0, at(0.7), 0.0)
        _camera(scene, (SPOT.x - 10.0, SPOT.y - 22.0, 1.6), (45.0, 0.0, 14.0), 20, f0, f1, 0.25)
    elif stage == "lighthouse":  # it reaches the top of the lighthouse
        _jet(Vector((120, -6, 4)), lamp, 24, f0, f1, 70, 14, 17, 0.9)
        _splash(lamp, f0, f1, 50, 18, 1.6)
        _camera(scene, (140.0, -30.0, 4.0), (166.0, 0.0, 20.0), 24, f0, f1, 0.25)
    elif stage == "back":  # every push has a push back: it shoves YOU backwards across the sand
        you, gun, _w = holding(SPOT)
        o = muzzle(gun)
        _jet(o, o + Vector((26, 0, -o.z)), 5, f0, f1, 120, 10, 19, 0.35)
        for ob in (you.root, gun):
            p = Vector(ob.location)
            key(ob, "location", f0, tuple(p))
            key(ob, "location", f1, tuple(p - Vector((9, 0, 0))))
        furrow = P._mesh_object("wg_furrow", [(P.mat("wg_sand_dark", "#c9a463"), [((-0.5, 0, 0.0), (1.0, 1.4, 0.03))])])
        furrow.location = SPOT + Vector((0.3, 0, 0))
        key(furrow, "scale", f0, (0.01, 1, 1))
        key(furrow, "scale", f1, (9, 1, 1))
        _splash(SPOT + Vector((-0.5, 0, 0.2)), f0, f1, 30, 20, 0.6, "#e3c17f")
        _camera(scene, (SPOT.x - 6.0, SPOT.y - 11.0, 1.8), (SPOT.x - 4.0, SPOT.y, 1.4), 24, f0, f1, 0.25)
    else:  # "again": it runs dry, you fill it up in the sea... and aim again
        pos = Vector((41.0, -12.0, 0.0))
        you, gun, water = holding(pos)
        gun.rotation_euler = (0, 0.5, gun.rotation_euler.z)
        key(gun, "rotation_euler", at(0.6), (0, 0.5, gun.rotation_euler.z))
        key(gun, "rotation_euler", at(0.8), (0, -0.2, gun.rotation_euler.z))
        key(water, "scale", f0, (1, 1, 0.05))
        key(water, "scale", at(0.6), (1, 1, 1))
        _splash(pos + Vector((2.8, 0.5, 0.1)), f0, at(0.6), 25, 21, 0.5)
        _camera(scene, (pos.x - 5.0, pos.y - 9.0, 1.8), (pos.x + 2.0, pos.y, 1.2), 24, f0, f1, 0.25)
