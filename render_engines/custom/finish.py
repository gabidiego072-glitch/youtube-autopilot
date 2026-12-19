"""Finishing touches for the soft 3D look (Dec 18, the owner: "mucho mejores gráficos… que los elementos se vean
mucho mejor"): textured materials instead of flat colours (soil with grain and lumps, grass, wood grain, wet cloth,
see-through water), a few more details on the people (nose, ears, brows, shoe soles, smoother bodies), grass blades,
a shovel and a proper digging motion, and a dog. Opt-in helpers: modules that call them change, nothing else does.
"""

from __future__ import annotations

import math

import bpy

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.parts import hex_to_linear


def tex_mat(
    name: str, c1: str, c2: str, scale: float = 4.0, rough: float = 0.85, bump: float = 0.3, kind: str = "noise"
):
    """A material whose colour wanders between c1 and c2 (noise: soil, grass, plaster; wave: wood grain) with a
    matching bump, so surfaces stop looking like plastic."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = P.mat(name, c1, rough)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    if kind == "wave":
        tex = nt.nodes.new("ShaderNodeTexWave")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Distortion"].default_value = 6.0
        tex.inputs["Detail"].default_value = 3.0
    else:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 8.0
        tex.inputs["Roughness"].default_value = 0.6
    nt.links.new(coord.outputs["Object"], tex.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hex_to_linear(c1)
    ramp.color_ramp.elements[1].color = hex_to_linear(c2)
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.3, 0.75
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    if bump:
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        nt.links.new(tex.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def water_mat(name: str = "fx_water"):
    """Clear blue water you can see into."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = P.mat(name, "#4fb3f6", 0.04)
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Transmission Weight"].default_value = 0.65
    bsdf.inputs["IOR"].default_value = 1.33
    bsdf.inputs["Coat Weight"].default_value = 0.4
    return m


def wet_cloth(name: str, colour: str):
    """A soaked towel: darker, shiny where wet, with a woven bump."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = tex_mat(name, colour, colour, scale=60.0, rough=0.25, bump=0.15)
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Coat Weight"].default_value = 0.6
    bsdf.inputs["Coat Roughness"].default_value = 0.1
    return m


def detail_person(prefix: str) -> None:
    """A nose, ears, eyebrows and white shoe soles on a cinematic character, and smoother body parts."""
    obs = bpy.data.objects
    neck = obs.get(f"{prefix}_neck")
    if neck is None:
        return
    skin = obs[f"{prefix}_head"].active_material
    hair = bpy.data.materials.get(f"{prefix}_hair") or skin
    nose = W.spheres(f"{prefix}_nose", skin, [(0, 0.152, 0.15, 0.024, 0.03, 0.03)])
    ears = W.spheres(f"{prefix}_ears", skin, [(sx * 0.148, 0.0, 0.18, 0.025, 0.04, 0.05) for sx in (-1, 1)])
    brows = P._mesh_object(
        f"{prefix}_brows", [(hair, [((sx * 0.06, 0.142, 0.245), (0.06, 0.015, 0.016)) for sx in (-1, 1)])]
    )
    for ob in (nose, ears, brows):
        ob.parent = neck
    sole = P.mat("fx_sole", "#f2f2f2", 0.5)
    for side in ("L", "R"):
        hip = obs.get(f"{prefix}_hip_{side}")
        if hip is not None:
            s = P._mesh_object(f"{prefix}_sole_{side}", [(sole, [((0, 0.06, -0.79), (0.15, 0.26, 0.035))])])
            s.parent = hip
            P._bevel(s, 0.012)
    for part in ("head", "torso", "pelvis", "arm_L", "arm_R", "forearm_L", "forearm_R", "leg_L", "leg_R"):
        ob = obs.get(f"{prefix}_{part}")
        if ob is not None and ob.type == "MESH" and not any(md.type == "SUBSURF" for md in ob.modifiers):
            md = ob.modifiers.new("smooth", "SUBSURF")
            md.levels = md.render_levels = 1
            for poly in ob.data.polygons:
                poly.use_smooth = True


def grass_blades(name: str, x0: float, x1: float, y: float, z: float, n: int = 160):
    """A fringe of grass blades along the cut edge of a lawn."""
    green = tex_mat("fx_blade", "#5aa845", "#86cf5f", scale=30.0, rough=0.7, bump=0.0)
    blades = []
    for k in range(n):
        t = (k * 0.618034) % 1.0
        x = x0 + (x1 - x0) * (k + 0.5) / n
        blades.append((x + 0.03 * math.sin(k * 2.3), y + 0.04 * t, z, 0.012, 0.004, 0.07 + 0.07 * t))
    return W.cones(name, green, blades, 4)


def shovel(person, side: str = "R"):
    """A spade in the hand: wooden handle along the arm, steel blade at the end."""
    hand = person.arms[side]
    wood = tex_mat("fx_handle", "#9c6b3f", "#7a5030", scale=14.0, rough=0.6, bump=0.1, kind="wave")
    handle = W.cones(f"{person.root.name}_shovel", wood, [(0, 0, -1.15, 0.022, 0.022, 0.7)], 10)
    blade = P._mesh_object(
        f"{person.root.name}_blade",
        [(P.mat("fx_steel", "#9aa4ad", 0.3, metal=1.0), [((0, 0, -1.38), (0.2, 0.03, 0.24))])],
    )
    P._bevel(blade, 0.02)
    for ob in (handle, blade):
        ob.parent = hand
    return blade


def dig_motion(person, f_a: int, f_b: int, period: int = 8) -> None:
    """Both arms on the spade: push it in low and forward, then lever the soil up and back."""
    for f in range(f_a, f_b - period + 1, period):
        for side in ("R", "L"):
            arm = person.arms[side]
            spread = math.radians(6 if side == "R" else -6)
            key(arm, "rotation_euler", f, (math.radians(35), 0, spread))
            key(arm, "rotation_euler", f + period // 2, (math.radians(75), 0, spread))
            key(arm, "rotation_euler", f + period, (math.radians(35), 0, spread))
    for side in ("R", "L"):
        key(person.arms[side], "rotation_euler", f_b + 6, (0, 0, 0))


def dog(name: str, at, colour: str = "#b07a45"):
    """A friendly sniffer dog (spheres and cones, like the cat): returns its root, facing +y."""
    fur, dark = P.mat(f"{name}_fur", colour, 0.8), P.mat(f"{name}_dark", "#3b2a1e", 0.6)
    root = P._empty(f"{name}_root", tuple(at))
    head = P._empty(f"{name}_head", (0, 0.36, 0.42))
    head.parent = root
    parts = [
        W.spheres(f"{name}_body", fur, [(0, 0, 0.36, 0.17, 0.34, 0.16)]),
        W.cones(
            f"{name}_legs", fur, [(sx * 0.1, sy * 0.22, 0.0, 0.045, 0.04, 0.3) for sx in (-1, 1) for sy in (-1, 1)], 8
        ),
        W.cones(f"{name}_tail", fur, [(0, -0.36, 0.42, 0.03, 0.015, 0.25)], 8),
    ]
    for ob in parts:
        ob.parent = root
    face = [
        W.spheres(f"{name}_skull", fur, [(0, 0, 0, 0.13, 0.13, 0.12)]),
        W.spheres(f"{name}_snout", fur, [(0, 0.14, -0.04, 0.07, 0.1, 0.06)]),
        W.spheres(f"{name}_nose", dark, [(0, 0.24, -0.02, 0.03, 0.025, 0.025)]),
        W.spheres(f"{name}_ears", dark, [(sx * 0.11, -0.02, 0.02, 0.04, 0.03, 0.1) for sx in (-1, 1)]),
        W.spheres(f"{name}_eyes", dark, [(sx * 0.055, 0.1, 0.05, 0.02, 0.012, 0.022) for sx in (-1, 1)]),
    ]
    for ob in face:
        ob.parent = head
    return root, head
