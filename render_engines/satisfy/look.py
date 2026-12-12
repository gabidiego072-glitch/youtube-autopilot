"""The finishing pass for every Satisfy video (Dec 7: "solo son cilindros y bolas planas"): a real sky, rounded
edges, smooth shading, real materials (fuzzy tennis felt, labelled cans, lacquered bowling balls, brushed steel,
textured floors and walls), depth of field on the action and the same colour grade as the stories.
It only changes how things look: the physics is already baked, so nothing moves differently.
"""

from __future__ import annotations

import contextlib
import math

import bpy
from mathutils import Vector

from render_engines.core import assets
from render_engines.custom import polish

# Dec 8: real scanned surfaces (Poly Haven, CC0). name -> (texture, scene units per copy, tint, rotation).
# The scenes are built about 10 units to the metre.
SCANS = {
    "floor": ("herringbone_parquet", 22.0, None, 0.0),
    "lane": ("laminate_floor_02", 24.0, None, math.pi / 2),
    "concrete": ("concrete_floor_02", 30.0, None, 0.0),
    "wall": ("painted_plaster_wall", 12.0, None, 0.0),
    "stairs": ("oak_veneer_01", 14.0, None, math.pi / 2),
    "block": ("ash_veneer", 8.0, None, 0.0),
    "table": ("wood_table_001", 20.0, None, 0.0),
    "bench": ("wood_table_001", 20.0, None, 0.0),
    "board": ("wood_planks", 20.0, None, 0.0),
}
SKY_HDRI = "kloofendal_48d_partly_cloudy_puresky"

SKIP = ("glass", "juice", "water", "milk", "liquid", "label", "checker", "pool")  # pool: polished resin balls


def _bsdf(m):
    if not m or not m.use_nodes:
        return None
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def _inp(b, name, value):
    with contextlib.suppress(KeyError, TypeError):
        b.inputs[name].default_value = value


def sky(scene) -> None:
    """A flat blue background becomes a physical sky, lit from where the sun lamp shines."""
    w = scene.world
    if not w or not w.use_nodes or any(n.type == "TEX_SKY" for n in w.node_tree.nodes):
        return
    bg = w.node_tree.nodes.get("Background")
    if not bg or bg.inputs[0].is_linked:
        return
    sun = next((o for o in scene.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)
    if assets.sky(scene, SKY_HDRI, strength=0.9):  # a photographed sky: real light, real clouds
        if sun:
            sun.data.energy *= 0.8
            sun.data.angle = max(sun.data.angle, math.radians(1.5))
        return
    elev, rot = 40.0, 0.0
    if sun:
        d = sun.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        elev = max(15.0, min(70.0, math.degrees(math.asin(max(-1.0, min(1.0, -d.z))))))
        rot = math.degrees(math.atan2(-d.y, -d.x)) - 90
        sun.data.angle = max(sun.data.angle, math.radians(2.5))  # soft-edged shadows
    nt = w.node_tree
    tex = nt.nodes.new("ShaderNodeTexSky")
    tex.sky_type = "NISHITA"
    tex.sun_elevation, tex.sun_rotation = math.radians(elev), math.radians(rot)
    tex.sun_disc = False
    tex.air_density, tex.dust_density = 1.0, 1.5
    nt.links.new(tex.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.25
    if sun:
        sun.data.energy *= 1.25  # a little more contrast between sun and shade


def shading(scene) -> None:
    """Smooth shading with sharp corners kept sharp, and slightly rounded edges on boxes."""
    done = set()
    for ob in scene.objects:
        if ob.type != "MESH" or ob.data in done:
            continue
        me = ob.data
        done.add(me)
        n = len(me.polygons)
        if n == 0 or any(m and m.name.startswith(SKIP) for m in me.materials):
            continue
        me.polygons.foreach_set("use_smooth", [True] * n)
        if n > 40:  # a curved thing (a can, a ball): smooth, but its rims stay crisp
            with contextlib.suppress(Exception):
                me.set_sharp_from_angle(angle=math.radians(40))
    for ob in scene.objects:
        if ob.type != "MESH" or len(ob.data.polygons) > 12 or any(md.type == "BEVEL" for md in ob.modifiers):
            continue
        if any(m and m.name.startswith(SKIP) for m in ob.data.materials):
            continue
        dims = sorted(ob.dimensions)
        if dims[0] <= 0 or dims[2] > 300:  # planes and the huge floor stay as they are
            continue
        bev = ob.modifiers.new("round", "BEVEL")
        s = max(ob.scale) or 1.0
        bev.width = min(0.06, dims[0] * 0.06) / s
        bev.segments, bev.limit_method, bev.harden_normals = 3, "ANGLE", True


def _tree(m):
    return m.node_tree.nodes, m.node_tree.links


def felt(m) -> None:
    """A tennis ball: fuzzy (sheen + fine bump) with its curved white seam."""
    b = _bsdf(m)
    nodes, links = _tree(m)
    _inp(b, "Roughness", 0.95)
    _inp(b, "Sheen Weight", 1.0)
    _inp(b, "Sheen Roughness", 0.35)
    _inp(b, "Sheen Tint", (1.0, 1.0, 0.85, 1))
    coord = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 60.0
    noise.inputs["Detail"].default_value = 8.0
    links.new(coord.outputs["Object"], noise.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], b.inputs["Normal"])
    # the seam: where z is close to 0.55*r*cos(2*angle around z) (a saddle curve, like the real one)
    sep = nodes.new("ShaderNodeSeparateXYZ")
    nrm = nodes.new("ShaderNodeVectorMath")
    nrm.operation = "NORMALIZE"
    links.new(coord.outputs["Object"], nrm.inputs[0])
    links.new(nrm.outputs["Vector"], sep.inputs[0])
    ang = nodes.new("ShaderNodeMath")
    ang.operation = "ARCTAN2"
    links.new(sep.outputs["Y"], ang.inputs[0])
    links.new(sep.outputs["X"], ang.inputs[1])
    two = nodes.new("ShaderNodeMath")
    two.operation, two.inputs[1].default_value = "MULTIPLY", 2.0
    links.new(ang.outputs[0], two.inputs[0])
    cos = nodes.new("ShaderNodeMath")
    cos.operation = "COSINE"
    links.new(two.outputs[0], cos.inputs[0])
    amp = nodes.new("ShaderNodeMath")
    amp.operation, amp.inputs[1].default_value = "MULTIPLY", 0.55
    links.new(cos.outputs[0], amp.inputs[0])
    diff = nodes.new("ShaderNodeMath")
    diff.operation = "SUBTRACT"
    links.new(sep.outputs["Z"], diff.inputs[0])
    links.new(amp.outputs[0], diff.inputs[1])
    ab = nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    links.new(diff.outputs[0], ab.inputs[0])
    line = nodes.new("ShaderNodeMath")
    line.operation, line.inputs[1].default_value = "LESS_THAN", 0.045
    links.new(ab.outputs[0], line.inputs[0])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = tuple(b.inputs["Base Color"].default_value)
    mix.inputs["B"].default_value = (0.85, 0.85, 0.8, 1)
    links.new(line.outputs[0], mix.inputs["Factor"])
    links.new(mix.outputs["Result"], b.inputs["Base Color"])


def can(m) -> None:
    """The painted side of a can gets a printed label: a white band with a stripe, a darker shoulder, a gloss coat."""
    b = _bsdf(m)
    nodes, links = _tree(m)
    paint = tuple(b.inputs["Base Color"].default_value)
    dark = (paint[0] * 0.35, paint[1] * 0.35, paint[2] * 0.35, 1)
    coord = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Generated"], sep.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    cr.elements[0].position, cr.elements[0].color = 0.0, dark
    for pos, col in ((0.1, paint), (0.38, (0.92, 0.92, 0.9, 1)), (0.47, dark), (0.53, (0.92, 0.92, 0.9, 1)),
                     (0.62, paint), (0.9, dark)):  # fmt: skip
        e = cr.elements.new(pos)
        e.color = col
    links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    _inp(b, "Metallic", 0.35)
    _inp(b, "Roughness", 0.22)
    _inp(b, "Coat Weight", 0.6)
    _inp(b, "Coat Roughness", 0.05)


def bowling(m) -> None:
    """A black ball becomes a lacquered bowling ball with deep blue-purple swirls."""
    b = _bsdf(m)
    nodes, links = _tree(m)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 6.0
    with contextlib.suppress(KeyError):
        noise.inputs["Distortion"].default_value = 4.0
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.01, 0.01, 0.03, 1)
    ramp.color_ramp.elements[1].color = (0.08, 0.03, 0.25, 1)
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.4, 0.7
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    _inp(b, "Roughness", 0.12)
    _inp(b, "Coat Weight", 1.0)
    _inp(b, "Coat Roughness", 0.02)


def steel(m) -> None:
    """Brushed metal: fine streaks in the roughness, so it catches light like the real thing."""
    b = _bsdf(m)
    nodes, links = _tree(m)
    _inp(b, "Metallic", 1.0)
    coord = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (40.0, 1.0, 1.0)
    links.new(coord.outputs["Object"], mp.inputs["Vector"])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    rng = nodes.new("ShaderNodeMapRange")
    rng.inputs["To Min"].default_value, rng.inputs["To Max"].default_value = 0.15, 0.38
    links.new(noise.outputs["Fac"], rng.inputs["Value"])
    links.new(rng.outputs["Result"], b.inputs["Roughness"])


def _base(m):
    b = _bsdf(m)
    if b.inputs["Base Color"].is_linked:  # a wood texture: take its middle tone
        ramp = next((n for n in m.node_tree.nodes if n.type == "VALTORGB"), None)
        if ramp:
            a, c = ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[-1].color
            return tuple((a[i] + c[i]) / 2 for i in range(3))
        return (0.3, 0.17, 0.08)
    return tuple(b.inputs["Base Color"].default_value)[:3]


def _grain(nodes, links, vec, stretch, light, dark):
    """Wood grain: noise stretched hard along one axis, between two tones."""
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    links.new(vec, mp.inputs["Vector"])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.5
    noise.inputs["Detail"].default_value = 10.0
    with contextlib.suppress(KeyError):
        noise.inputs["Distortion"].default_value = 1.5
    links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*dark, 1), (*light, 1)
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.3, 0.7
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    return ramp.outputs["Color"], noise.outputs["Fac"]


def planks(m, length=14.0, width=1.4, along_y=False) -> None:
    """A real wooden floor: staggered planks, each a slightly different tone, with grain and dark joints."""
    b = _bsdf(m)
    base = _base(m)
    nodes, links = _tree(m)
    for ln in list(b.inputs["Base Color"].links):
        links.remove(ln)
    coord = nodes.new("ShaderNodeTexCoord")
    vec = coord.outputs["Object"]
    if along_y:  # a bowling lane: long narrow boards running the way the ball rolls
        rot = nodes.new("ShaderNodeMapping")
        rot.inputs["Rotation"].default_value = (0, 0, math.pi / 2)
        links.new(vec, rot.inputs["Vector"])
        vec = rot.outputs["Vector"]
    light = tuple(min(1.0, c * 1.35) for c in base)
    dark = tuple(c * 0.6 for c in base)
    grain, gfac = _grain(nodes, links, vec, (0.08, 2.0, 1.0), light, dark)
    brick = nodes.new("ShaderNodeTexBrick")
    brick.offset, brick.squash_frequency = 0.37, 1
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = length
    brick.inputs["Row Height"].default_value = width
    brick.inputs["Mortar Size"].default_value = 0.035
    brick.inputs["Mortar Smooth"].default_value = 0.3
    brick.inputs["Bias"].default_value = 0.0
    brick.inputs["Color1"].default_value = (0.8, 0.8, 0.8, 1)
    brick.inputs["Color2"].default_value = (1.15, 1.15, 1.15, 1)
    brick.inputs["Mortar"].default_value = (0.25, 0.25, 0.25, 1)
    links.new(vec, brick.inputs["Vector"])
    mul = nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    links.new(grain, mul.inputs["A"])
    links.new(brick.outputs["Color"], mul.inputs["B"])
    links.new(mul.outputs["Result"], b.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    inv = nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    links.new(brick.outputs["Fac"], inv.inputs[1])
    links.new(inv.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], b.inputs["Normal"])
    _inp(b, "Roughness", 0.4)
    _inp(b, "Coat Weight", 0.35)
    _inp(b, "Coat Roughness", 0.12)


def boards(m) -> None:
    """Stair treads and risers: one varnished board each, its grain running across the stairs."""
    b = _bsdf(m)
    base = _base(m)
    nodes, links = _tree(m)
    coord = nodes.new("ShaderNodeTexCoord")
    grain, gfac = _grain(
        nodes, links, coord.outputs["Object"], (2.0, 0.06, 2.0), tuple(min(1.0, c * 1.5) for c in base), base
    )
    links.new(grain, b.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    links.new(gfac, bump.inputs["Height"])
    links.new(bump.outputs["Normal"], b.inputs["Normal"])
    _inp(b, "Roughness", 0.3)
    _inp(b, "Coat Weight", 0.6)
    _inp(b, "Coat Roughness", 0.06)


def concrete(m) -> None:
    """Polished concrete: cloudy tones, tiny pores, faint saw-cut joints every few metres."""
    b = _bsdf(m)
    base = _base(m)
    nodes, links = _tree(m)
    coord = nodes.new("ShaderNodeTexCoord")
    cloud = nodes.new("ShaderNodeTexNoise")
    cloud.inputs["Scale"].default_value = 0.05
    cloud.inputs["Detail"].default_value = 8.0
    links.new(coord.outputs["Object"], cloud.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*(c * 0.4 for c in base), 1)  # darker than before: the toys stand out
    ramp.color_ramp.elements[1].color = (*(c * 0.75 for c in base), 1)
    links.new(cloud.outputs["Fac"], ramp.inputs["Fac"])
    pores = nodes.new("ShaderNodeTexVoronoi")
    pores.inputs["Scale"].default_value = 6.0
    links.new(coord.outputs["Object"], pores.inputs["Vector"])
    joints = nodes.new("ShaderNodeTexBrick")
    joints.offset = 0.0
    joints.inputs["Brick Width"].default_value = 30.0
    joints.inputs["Row Height"].default_value = 30.0
    joints.inputs["Mortar Size"].default_value = 0.08
    joints.inputs["Color1"].default_value = joints.inputs["Color2"].default_value = (1, 1, 1, 1)
    joints.inputs["Mortar"].default_value = (0.45, 0.45, 0.45, 1)
    links.new(coord.outputs["Object"], joints.inputs["Vector"])
    mul = nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    links.new(ramp.outputs["Color"], mul.inputs["A"])
    links.new(joints.outputs["Color"], mul.inputs["B"])
    links.new(mul.outputs["Result"], b.inputs["Base Color"])
    rough = nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value, rough.inputs["To Max"].default_value = 0.55, 0.85
    links.new(cloud.outputs["Fac"], rough.inputs["Value"])
    links.new(rough.outputs["Result"], b.inputs["Roughness"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    links.new(pores.outputs["Distance"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], b.inputs["Normal"])


def plaster(m) -> None:
    """A painted wall: soft blotches and a fine orange-peel bump, not a flat sheet."""
    with contextlib.suppress(Exception):
        polish._texture(m, bump=True)
    for n in m.node_tree.nodes:
        if n.type == "BUMP":
            n.inputs["Strength"].default_value = 0.35
        if n.type == "TEX_NOISE" and n.inputs["Scale"].default_value > 1:
            n.inputs["Scale"].default_value = 4.0


def gloss(m) -> None:
    """Coloured plastic or varnish (stairs, dominoes, marbles): a thin clear coat."""
    b = _bsdf(m)
    _inp(b, "Coat Weight", 0.5)
    _inp(b, "Coat Roughness", 0.08)


def marble(m) -> None:
    """Dec 10 ("se tiene que ver mucho mejor"): real glass marbles, see-through and tinted, not plastic beads."""
    b = _bsdf(m)
    _inp(b, "Transmission Weight", 1.0)
    _inp(b, "Roughness", 0.02)
    _inp(b, "IOR", 1.52)
    _inp(b, "Coat Weight", 0.3)
    r, g, bl, _a = b.inputs["Base Color"].default_value
    top = max(r, g, bl, 1e-3)
    b.inputs["Base Color"].default_value = (r / top, g / top, bl / top, 1)  # a clean, saturated tint


def materials(scene) -> None:
    for m in bpy.data.materials:
        b = _bsdf(m)
        if b and m.name.startswith("glass_marble"):
            marble(m)
            continue
        if not b or m.name.startswith(SKIP):
            continue
        name = m.name.split(".")[0]
        if name in SCANS:
            asset, size, tint, rot = SCANS[name]
            if assets.scanned(m, asset, size, tint=tint, rotate=rot, bump=0.3 if name == "wall" else 1.0):
                if name in ("stairs", "block", "table", "bench", "lane", "floor", "board"):
                    gloss(m)  # varnished wood
                continue
        if name in ("floor", "lane"):
            planks(m, *((40.0, 1.0, True) if name == "lane" else ()))
            continue
        if b.inputs["Base Color"].is_linked:  # already textured (wood): only a soft varnish
            if name in ("block", "board", "lane", "bench", "table", "frame"):
                gloss(m)
            continue
        if name == "stairs":
            boards(m)
        elif name == "felt":
            felt(m)
        elif name == "paint":
            can(m)
        elif name == "ball":
            bowling(m)
        elif name in ("steel", "anvil", "alu", "plate", "press_paint"):
            steel(m) if name != "press_paint" else gloss(m)
        elif name in ("dom_dark", "dom_light", "bead", "marble_base", "domino_base"):
            gloss(m)
        elif name == "concrete":
            concrete(m)
        elif name == "wall":
            plaster(m)
        elif not polish._skip(m) and b.inputs["Metallic"].default_value < 0.5:
            polish._texture(m, bump=True)  # anything else (fruit, toys): a little texture, never a flat colour


def focus(scene) -> None:
    """Depth of field on what the camera follows: the background melts a little, like a real lens."""
    cam = scene.camera
    if not cam:
        return
    target = next((c.target for c in cam.constraints if c.type == "TRACK_TO" and c.target), None)
    if not target:
        return
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = 0.9  # the scenes are built ~10x real size, so a wide aperture reads as f/8


def apply(scene=None) -> None:
    scene = scene or bpy.context.scene
    for step in (sky, shading, materials, focus):
        try:
            step(scene)
        except Exception as e:  # noqa: BLE001 - a look step never stops a video
            print("look:", step.__name__, "skipped:", e)
    try:
        polish.grade(scene, haze=False, ao=0.35, saturation=1.12, vignette=0.3)
    except Exception as e:  # noqa: BLE001
        print("look: grade skipped:", e)
