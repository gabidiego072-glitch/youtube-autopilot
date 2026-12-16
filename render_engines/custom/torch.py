"""'¿Qué pasaría si tu LINTERNA fuera tan potente que llegara a la LUNA?' (Dec 16, for Dec 17: an everyday object with
a planet-scale result you SEE in the first frame; an idea never used on either channel). On the BEACH at night
(worlds.beach under a twilight sky):
  a beam from the beach hits the Moon (hook) -> you click your torch and the beam shoots across the bay -> it outshines
  the lighthouse -> it lights up a boat far out at sea -> it punches a hole through the clouds -> but then... it
  reaches the MOON in about a second -> from space, a line of light from the Earth to the Moon -> the whole beach is
  as bright as day -> but if you switch it off... (loop).
params: stage (one of STAGES).
"""

from __future__ import annotations

import math

import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "click", "lighthouse", "boat", "clouds", "moon", "space", "day", "again")
YOU = Vector((24.0, -10.0, 0.0))
LAMP = Vector((24.9, -9.6, 1.35))  # the torch in your raised hand
MOON = Vector((360.0, 180.0, 330.0))
LH = Vector((168.0, 0.0, 14.0))
BOAT = Vector((120.0, 60.0, 0.6))


def _night(scene, glow: float = 0.0) -> None:
    """Twilight over the beach: deep blue sky, a soft moonlight so the beach still reads; `glow` brightens it."""
    for ob in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
        bpy.data.objects.remove(ob)  # the beach's daylight sun
    if scene.world and scene.world.use_nodes:
        nodes = scene.world.node_tree.nodes
        for n in [n for n in nodes if n.type in ("VALTORGB", "TEX_COORD", "SEPXYZ", "SEPARATE_XYZ")]:
            nodes.remove(n)
    low = "#3a4f8f" if not glow else "#8fb4e8"
    high = "#0b1233" if not glow else "#4f7fd0"
    W.sky(scene, low, high, sun=0.9 + 2.6 * glow, sun_dir=(60, 140))


def _beam_mat(name: str = "tr_beam", strength: float = 6.0):
    """A glowing, see-through beam of light."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, mix = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeMixShader")
    em, tr = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeBsdfTransparent")
    em.inputs["Color"].default_value = (1.0, 0.93, 0.62, 1.0)
    em.inputs["Strength"].default_value = strength
    mix.inputs["Fac"].default_value = 0.45
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (1.0, 0.93, 0.62, 0.5)
    return m


def _beam(name: str, src, dst, r0: float, r1: float, f_on: int | None = None, f_full: int | None = None):
    """A cone of light from `src` to `dst` (radius r0 at the torch, r1 at the far end); it can shoot out over frames."""
    src, dst = Vector(src), Vector(dst)
    d = dst - src
    ob = W.cones(name, _beam_mat(), [(0, 0, 0, r0, r1, 1.0)], 24)
    ob.location = tuple(src)
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    ob.visible_shadow = False
    if f_on is None:
        ob.scale = (1.0, 1.0, d.length)
    else:
        key(ob, "scale", f_on, (0.2, 0.2, 0.01))
        key(ob, "scale", f_full, (1.0, 1.0, d.length))
    return ob


def _glow(name: str, at, r: float, strength: float = 5.0, f0: int | None = None, f1: int | None = None):
    """A bright patch where the beam lands."""
    ob = W.spheres(name, P.mat(name, "#fff2b0", 0.5, emit=strength), [(0, 0, 0, 1, 1, 1)], 2)
    ob.location = tuple(at)
    ob.visible_shadow = False
    if f0 is None:
        ob.scale = (r, r, r)
    else:
        key(ob, "scale", f0, (0.0, 0.0, 0.0))
        key(ob, "scale", f1, (r, r, r))
    return ob


def _torch(name: str, at, aim, s: float = 1.0):
    """A small yellow torch with a glowing lens, pointing from `at` towards `aim`."""
    body = W.cones(f"{name}_body", P.mat("tr_body", "#ffc93c", 0.4), [(0, 0, -0.22 * s, 0.035 * s, 0.035 * s, 0.2 * s)])
    head = W.cones(f"{name}_head", P.mat("tr_head", "#2d3436", 0.5), [(0, 0, -0.04 * s, 0.04 * s, 0.06 * s, 0.05 * s)])
    lens = W.cones(
        f"{name}_lens", P.mat("tr_lens", "#fff6c8", 0.3, emit=8.0), [(0, 0, 0.0, 0.055 * s, 0.055 * s, 0.01 * s)]
    )
    root = P._empty(name, tuple(at))
    for ob in (body, head, lens):
        ob.parent = root
    root.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat("Z", "Y").to_euler()
    return root


def _moon(lit: float = 0.0, f0: int | None = None, f1: int | None = None, at=MOON, r: float = 48.0):
    """The Moon with a few craters; `lit` makes it glow (keyed from f0 to f1 if given)."""
    m = P.mat("tr_moon", "#eef0f4", 0.9, emit=1.2)
    moon = W.spheres("tr_moon", m, [(0, 0, 0, r, r, r)], 4)
    craters = [
        (x * r / 70, -0.97 * r, z * r / 70, c * r / 70, 1.2, c * r / 70)
        for x, z, c in ((-20, 15, 12), (18, -20, 9), (25, 22, 7), (-8, -30, 8), (0, 4, 5))
    ]
    cr = W.spheres("tr_craters", P.mat("tr_crater", "#c3c7cf", 0.9, emit=0.8), craters, 2)
    cr.parent = moon
    moon.location = tuple(at)
    moon.rotation_euler = (0, 0, math.atan2(-at[0], at[1]) if Vector(at).length > 1 else 0)
    em = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    if f0 is not None:
        em.default_value = 1.2
        em.keyframe_insert("default_value", frame=f0)
        em.default_value = 1.2 + 6.0 * lit
        em.keyframe_insert("default_value", frame=f1)
    else:
        em.default_value = 1.2 + 6.0 * lit
    return moon


def _you(f0: int, f1: int, aim, raise_at: int):
    you = _hero(tuple(YOU), 0.35, f0)
    you.raise_arm(f0, raise_at, "R", hold=max(40, f1 - f0))
    you.look_at(f0, tuple(aim))
    return you


def _stars(n: int = 120) -> None:
    import random

    rng = random.Random(17)
    pts = []
    for _ in range(n):
        a, e = rng.uniform(-0.6, 1.6), rng.uniform(0.25, 1.2)
        pts.append((800 * math.cos(e) * math.cos(a), 800 * math.cos(e) * math.sin(a), 800 * math.sin(e), 1.4, 1.4, 1.4))
    W.spheres("tr_stars", P.mat("tr_star", "#ffffff", 0.5, emit=4.0), pts, 0)


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "hook")
    stage = stage if stage in STAGES else "hook"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    if stage == "space":  # from space: a thin line of light from the Earth all the way to the Moon
        from render_engines.custom.frisbee import _earth

        _earth(f0, f1, 0.2)
        src = Vector((-6.2, -5.6, 5.0))
        moon_at = Vector((48.0, 56.0, 20.0))
        _moon(1.0, at=moon_at, r=3.2)
        _beam("tr_space_beam", src, moon_at, 0.06, 0.5, f0, at(0.55))
        _glow("tr_space_spot", moon_at + (src - moon_at).normalized() * 3.1, 1.0, 8.0, at(0.5), at(0.6))
        _camera(scene, (-30.0, -45.0, 14.0), (26.0, 30.0, 10.0), 26, f0, f1, 0.12)
        return

    pts = W.beach(scene)
    del pts
    glow = 1.0 if stage == "day" else 0.0
    _night(scene, glow)
    _stars()
    sky_moon = _moon(
        1.0 if stage in ("hook", "moon", "day") else 0.0, *((at(0.35), at(0.6)) if stage == "moon" else (None, None))
    )
    del sky_moon

    if stage == "hook":  # a beam of light from the beach right up to the Moon
        _you(f0, f1, MOON, f0 + 1)
        _torch("tr_torch", LAMP, MOON)
        _beam("tr_beam_moon", LAMP, MOON, 0.06, 26.0)
        _glow("tr_moon_spot", MOON + (LAMP - MOON).normalized() * 47.0, 22.0, 7.0)
        _camera(scene, (16.5, -16.0, 1.4), (36.0, -2.0, 10.0), 16, f0, f1, 0.15)
    elif stage == "click":  # close: you click it on and the beam shoots out over the bay
        aim = Vector((300.0, 40.0, 30.0))
        _you(f0, f1, aim, at(0.05))
        _torch("tr_torch", LAMP, aim)
        _beam("tr_beam_click", LAMP, aim, 0.06, 9.0, at(0.25), at(0.6))
        _camera(scene, (21.6, -13.6, 1.55), (26.0, -8.5, 1.5), 22, f0, f1, 0.3)
    elif stage == "lighthouse":  # it outshines the lighthouse
        _you(f0, f1, LH, f0 + 1)
        _torch("tr_torch", LAMP, LH)
        _beam("tr_beam_lh", LAMP, LH, 0.06, 3.2)
        _glow("tr_lh_spot", LH + Vector((-2.4, -0.4, 0.0)), 3.0, 6.0, f0, at(0.4))
        _camera(scene, (100.0, -40.0, 6.0), (168.0, 0.0, 14.0), 30, f0, f1, 0.2)
    elif stage == "boat":  # it lights up a boat far out at sea like daytime
        W.cones("tr_boat_mast", P.mat("w_mast", "#8a6b3d"), [(BOAT.x, BOAT.y, 0.8, 0.12, 0.12, 9.0)], 6)
        P._mesh_object(
            "tr_boat",
            [
                (P.mat("w_hull", "#f2f2f2", 0.5), [((BOAT.x, BOAT.y, -0.4), (9.0, 3.2, 1.6))]),
                (P.mat("tr_boat_red", "#e63946", 0.6), [((BOAT.x - 1.0, BOAT.y, 1.2), (3.4, 2.4, 1.6))]),
            ],
        )
        aim = BOAT + Vector((0, 0, 2.0))
        _you(f0, f1, aim, f0 + 1)
        _torch("tr_torch", LAMP, aim)
        _beam("tr_beam_boat", LAMP, aim + Vector((-2.0, 0.0, 0.5)), 0.06, 1.6, f0, at(0.4))
        _glow("tr_boat_spot", aim + Vector((-2.2, 0.0, 0.5)), 1.4, 4.0, at(0.38), at(0.5))
        _camera(scene, (134.0, 36.0, 4.0), (BOAT.x - 4.0, BOAT.y, 2.5), 26, f0, f1, 0.25)
    elif stage == "clouds":  # straight up through the clouds, punching a bright hole in them
        aim = Vector((90.0, 60.0, 400.0))
        P.clouds("tr_clouds", (60.0, 40.0), 90.0, 14, 70.0, 90.0, seed=5, size=(12, 24))
        _you(f0, f1, aim, f0 + 1)
        _torch("tr_torch", LAMP, aim)
        _beam("tr_beam_up", LAMP, aim, 0.06, 14.0)
        hole = LAMP + (aim - LAMP) * (80.0 / (aim.z - LAMP.z))
        _glow("tr_cloud_spot", hole, 12.0, 5.0, f0, at(0.5))
        _camera(scene, (6.0, -40.0, 1.5), (40.0, 20.0, 60.0), 16, f0, f1, 0.15)
    elif stage == "moon":  # but then... it reaches the MOON in about a second: it lights up
        _you(f0, f1, MOON, f0 + 1)
        _torch("tr_torch", LAMP, MOON)
        _beam("tr_beam_moon", LAMP, MOON, 0.06, 26.0, f0, at(0.35))
        _glow("tr_moon_spot", MOON + (LAMP - MOON).normalized() * 47.0, 9.0, 5.0, at(0.33), at(0.45))
        _camera(scene, (240.0, 300.0, 250.0), tuple(MOON), 32, f0, f1, 0.2)
    elif stage == "day":  # the whole beach glows as bright as day in the middle of the night
        _you(f0, f1, MOON, f0 + 1)
        _torch("tr_torch", LAMP, MOON)
        _beam("tr_beam_moon", LAMP, MOON, 0.06, 26.0)
        _glow("tr_moon_spot", MOON + (LAMP - MOON).normalized() * 47.0, 22.0, 7.0)
        _camera(scene, (-20.0, -90.0, 24.0), (40.0, 0.0, 4.0), 20, f0, f1, 0.25)
    else:  # "again": you look at your little torch... and switch it off (loops into the hook)
        aim = Vector((60.0, 30.0, 40.0))
        _you(f0, f1, aim, f0 + 1)
        _torch("tr_torch", LAMP, aim)
        b = _beam("tr_beam_end", LAMP, aim, 0.06, 5.0)
        key(b, "scale", at(0.55), tuple(b.scale))
        key(b, "scale", at(0.6), (0.0, 0.0, 0.0))
        _camera(scene, (21.4, -14.0, 1.6), (26.0, -8.0, 2.0), 24, f0, f1, 0.3)
