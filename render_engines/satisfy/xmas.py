"""Christmas theme for the marble board (Dec 8: "en vez de normales, bolas de navidad... todo navidad").
Applied after the bake: it only changes how things look. The marbles become shiny Christmas ornaments (with
their little gold cap), the pins turn gold, the frame becomes a candy cane, the back is a starry winter night,
fairy lights run up both sides and snow falls in front of the board.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy

# ornament colours (linear RGB): red, gold, green, silver, deep blue
ORNAMENTS = {
    "red": (0.55, 0.01, 0.015),
    "gold": (0.85, 0.55, 0.12),
    "green": (0.02, 0.28, 0.06),
    "silver": (0.8, 0.82, 0.86),
    "blue": (0.02, 0.06, 0.4),
}
BULBS = ((1.0, 0.12, 0.05), (0.1, 1.0, 0.2), (1.0, 0.7, 0.15), (0.15, 0.35, 1.0))


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def _set(b, name, value):
    if name in b.inputs:
        b.inputs[name].default_value = value


def ornament(name, rgb, glitter: bool):
    """A glass bauble with a metallic finish; some are glittery (tiny sparkling flakes)."""
    m, nodes, links, b = _new(f"xmas_orn_{name}{'_glit' if glitter else ''}")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.32 if glitter else 0.08
    _set(b, "Coat Weight", 1.0)
    _set(b, "Coat Roughness", 0.02)
    if glitter:
        coord = nodes.new("ShaderNodeTexCoord")
        vor = nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 30.0
        links.new(coord.outputs["Object"], vor.inputs["Vector"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.6
        links.new(vor.outputs["Distance"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def _gold(name="xmas_gold"):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m, _n, _l, b = _new(name)
    b.inputs["Base Color"].default_value = (0.9, 0.62, 0.2, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.22
    return m


def candy_cane():
    """Red and white diagonal stripes, glossy like sugar."""
    m, nodes, links, b = _new("xmas_candy")
    coord = nodes.new("ShaderNodeTexCoord")
    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_type, wave.bands_direction = "BANDS", "DIAGONAL"
    wave.inputs["Scale"].default_value = 0.35
    wave.inputs["Distortion"].default_value = 0.0
    links.new(coord.outputs["Object"], wave.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    cr.elements[0].color = (0.9, 0.88, 0.85, 1)
    cr.elements[1].position, cr.elements[1].color = 0.5, (0.6, 0.01, 0.02, 1)
    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.18
    _set(b, "Coat Weight", 0.8)
    _set(b, "Coat Roughness", 0.05)
    return m


def night_sky():
    """The back of the board: a deep winter-night blue with tiny twinkling stars."""
    m, nodes, links, b = _new("xmas_night")
    coord = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Generated"], sep.inputs[0])
    grad = nodes.new("ShaderNodeValToRGB")
    grad.color_ramp.elements[0].color = (0.002, 0.005, 0.022, 1)
    grad.color_ramp.elements[1].color = (0.008, 0.025, 0.08, 1)
    links.new(sep.outputs["Z"], grad.inputs["Fac"])
    links.new(grad.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7
    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 0.9
    links.new(coord.outputs["Object"], vor.inputs["Vector"])
    star = nodes.new("ShaderNodeMath")
    star.operation, star.inputs[1].default_value = "LESS_THAN", 0.06
    links.new(vor.outputs["Distance"], star.inputs[0])
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (1.0, 0.92, 0.75, 1)
        amp = nodes.new("ShaderNodeMath")
        amp.operation, amp.inputs[1].default_value = "MULTIPLY", 6.0
        links.new(star.outputs[0], amp.inputs[0])
        links.new(amp.outputs[0], b.inputs["Emission Strength"])
    return m


def _bulb_mats():
    out = []
    for i, c in enumerate(BULBS):
        m, _n, _l, b = _new(f"xmas_bulb{i}")
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = 18.0
        out.append(m)
    return out


def _sphere(name, r, mat, subdiv=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    return me


def _cap_mesh():
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.17, radius2=0.17, depth=0.16)
    ring = bmesh.ops.create_cone(bm, cap_ends=False, segments=10, radius1=0.07, radius2=0.07, depth=0.04)
    bmesh.ops.translate(bm, verts=ring["verts"], vec=(0, 0, 0.12))
    me = bpy.data.meshes.new("xmas_cap")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(_gold())
    return me


def fairy_lights(sc, width: float, height: float, front_y: float) -> None:
    """A string of coloured bulbs up each side of the board, on a dark green wire."""
    mats = _bulb_mats()
    meshes = [_sphere(f"xmas_bulbm{i}", 0.32, m) for i, m in enumerate(mats)]
    wire_m, _n, _l, wb = _new("xmas_wire")
    wb.inputs["Base Color"].default_value = (0.01, 0.05, 0.02, 1)
    for s in (-1, 1):
        x = s * (width / 2 + 0.5)
        k, z = 0, 1.0
        pts = []
        while z < height:
            sway = 0.35 * math.sin(z * 0.6)
            o = bpy.data.objects.new(f"xmas_bulb{s}_{k}", meshes[k % len(meshes)])
            o.location = (x + sway, front_y, z)
            sc.collection.objects.link(o)
            pts.append((x + sway, front_y + 0.2, z))
            k, z = k + 1, z + 2.6
        cu = bpy.data.curves.new(f"xmas_wire{s}", "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", 0.05
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, (px, py, pz) in zip(sp.points, pts, strict=True):
            p.co = (px, py, pz, 1)
        wo = bpy.data.objects.new(f"xmas_wire{s}", cu)
        wo.data.materials.append(wire_m)
        sc.collection.objects.link(wo)


def snow(sc, width: float, height: float, frames: int, seed: int = 5) -> None:
    """Soft snowflakes drifting down in front of the board, the whole video long."""
    m, _n, _l, b = _new("xmas_snow")
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    b.inputs["Emission Strength"].default_value = 0.6
    me = _sphere("xmas_flake", 0.16, m, subdiv=1)
    rng = random.Random(seed)
    span = frames / 30.0
    for i in range(140):
        o = bpy.data.objects.new(f"xmas_flake{i}", me)
        sc.collection.objects.link(o)
        x, y = rng.uniform(-width / 2 - 2, width / 2 + 2), rng.uniform(-9, -2.5)
        speed = rng.uniform(3.0, 6.0)  # units per second
        z0 = rng.uniform(0, height + 20)
        drift = rng.uniform(-0.6, 0.6)
        for sec in range(int(span) + 2):
            t = sec
            z = height + 12 - ((height + 12 - z0 + speed * t) % (height + 14))
            o.location = (x + drift * math.sin(t * 1.3 + i), y, z)
            o.keyframe_insert("location", frame=1 + sec * 30)
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
        o.visible_shadow = False


def apply(sc, width: float, height: float, gap: float, frames: int, seed: int = 1, recolour: bool = True) -> None:
    rng = random.Random(seed * 11 + 1)
    names = sorted(ORNAMENTS)
    mats = [ornament(n, ORNAMENTS[n], glitter=False) for n in names]
    mats += [ornament(n, ORNAMENTS[n], glitter=True) for n in ("red", "gold", "silver")]
    cap = _cap_mesh()
    for ob in [o for o in sc.objects if o.name.startswith("ball")]:
        if recolour:
            ob.material_slots[0].link = "OBJECT"
            ob.material_slots[0].material = rng.choice(mats)
        c = bpy.data.objects.new(f"cap_{ob.name}", cap)
        sc.collection.objects.link(c)
        c.parent = ob
        c.location = (0, 0, 0.6)  # on top of the bauble; it tumbles with it
        c.rotation_euler = (0, 0, rng.uniform(0, math.pi))
    candy, night = candy_cane(), night_sky()
    pins, _n, _l, pb = _new("xmas_pin")
    pb.inputs["Base Color"].default_value = (0.92, 0.94, 0.97, 1)
    pb.inputs["Roughness"].default_value = 0.35
    for ob in sc.objects:
        if ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            m = slot.material
            if not m:
                continue
            base = m.name.split(".")[0]
            if base == "frame":
                slot.material = candy
            elif base == "board":
                slot.material = night
            elif base == "pegm":
                slot.material = pins  # snow-white pins: they never look like one of the baubles
    fairy_lights(sc, width, height + 14, -gap / 2 - 0.9)
    snow(sc, width, height, frames)
    # a warm, dim room around it (it shows in the reflections of every bauble)
    w = sc.world
    if w and w.use_nodes:
        bg = w.node_tree.nodes.get("Background")
        if bg:
            warm = w.node_tree.nodes.new("ShaderNodeRGB")  # linked, so the finishing pass keeps this room
            warm.outputs[0].default_value = (0.25, 0.1, 0.04, 1)
            w.node_tree.links.new(warm.outputs[0], bg.inputs[0])
            bg.inputs[1].default_value = 0.6
