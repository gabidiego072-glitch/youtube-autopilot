"""A finishing pass over every hand-made scene (Dec 7, the owner: "mejora los gráficos de todos los mundos
bastante más"). Run after the kit has built its scene, so every world gets it at once:

- surfaces: big flat-coloured things (ground, roads, walls, roofs, mountains, cars) get a soft procedural colour
  variation and, when rough, a fine bump, so they stop looking like plastic;
- edges: boxy objects get a small bevel that catches the light;
- light: softer sun shadows and a little more sky light, so shadows are never dead flat;
- sky: a few far clouds when the sky is empty;
- depth: atmospheric haze in the distance (the mist pass, mixed in the compositor), so far things fade into the
  sky like in a real photo.
Characters and small props are left as they are (noise on a face looks like dirt).
"""

from __future__ import annotations

import contextlib
import math
import os
import random

import bpy

BIG = 3.0  # metres: anything this size or bigger gets the surface variation
BUMPY = 6.0  # ...and this size or bigger, if rough, a fine bump too
MAX_BEVEL_FACES = 3000  # big batched meshes (cities) are skipped: the bevel would multiply their faces


def _skip(mat) -> bool:
    if not mat or not mat.use_nodes:
        return True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None or bsdf.inputs["Base Color"].links:
        return True  # already textured (wood, ice with a texture, ...)
    if bsdf.inputs["Emission Strength"].default_value > 0.05:
        return True  # lamps, screens, labels
    if bsdf.inputs["Transmission Weight"].default_value > 0.5 or bsdf.inputs["Alpha"].default_value < 0.99:
        return True
    r, g, b, _a = bsdf.inputs["Base Color"].default_value
    if min(r, g, b) > 0.7:
        return True  # snow and white paint stay clean
    return any(
        w in mat.name.lower()
        for w in (
            "glass",
            "water",
            "sea",
            "river",
            "lake",
            "ice",
            "cloud",
            "puff",
            "mist",
            "smoke",
            "label",
            "sky",
            "line",
            "snow",
        )
    )


def _texture(mat, bump: bool) -> None:
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    base = tuple(bsdf.inputs["Base Color"].default_value)
    coord = nodes.new("ShaderNodeTexCoord")
    big = nodes.new("ShaderNodeTexNoise")  # large soft patches: wear, dirt, sun-bleached areas
    big.inputs["Scale"].default_value = 0.08
    big.inputs["Detail"].default_value = 4.0
    small = nodes.new("ShaderNodeTexNoise")  # fine grain
    small.inputs["Scale"].default_value = 1.4
    small.inputs["Detail"].default_value = 6.0
    for n in (big, small):
        links.new(coord.outputs["Object"], n.inputs["Vector"])
    mix_n = nodes.new("ShaderNodeMath")
    mix_n.operation = "MULTIPLY_ADD"  # big * 0.7 + small * 0.3
    links.new(big.outputs["Fac"], mix_n.inputs[0])
    mix_n.inputs[1].default_value = 0.7
    sm = nodes.new("ShaderNodeMath")
    sm.operation = "MULTIPLY"
    links.new(small.outputs["Fac"], sm.inputs[0])
    sm.inputs[1].default_value = 0.3
    links.new(sm.outputs[0], mix_n.inputs[2])
    rng = nodes.new("ShaderNodeMapRange")
    links.new(mix_n.outputs[0], rng.inputs["Value"])
    rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = 0.3, 0.7
    rng.inputs["To Min"].default_value, rng.inputs["To Max"].default_value = 0.72, 1.16
    mul = nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    mul.inputs[6].default_value = base  # A
    links.new(rng.outputs["Result"], mul.inputs[7])  # B (a grey)
    links.new(mul.outputs[2], bsdf.inputs["Base Color"])
    if bump:
        b = nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = 0.2
        b.inputs["Distance"].default_value = 0.05
        links.new(small.outputs["Fac"], b.inputs["Height"])
        links.new(b.outputs["Normal"], bsdf.inputs["Normal"])


def surfaces(scene) -> int:
    seen: dict = {}
    for ob in scene.objects:
        if ob.type != "MESH" or not ob.material_slots:
            continue
        size = max(ob.dimensions) if ob.dimensions else 0.0
        if size < BIG:
            continue
        for slot in ob.material_slots:
            m = slot.material
            if m is not None:
                seen[m.name] = max(seen.get(m.name, 0.0), size)
    done = 0
    for name, size in seen.items():
        m = bpy.data.materials[name]
        if _skip(m):
            continue
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        _texture(m, bump=size >= BUMPY and bsdf.inputs["Roughness"].default_value >= 0.6)
        done += 1
    return done


def edges(scene) -> None:
    for ob in scene.objects:
        if ob.type != "MESH" or not ob.data or len(ob.data.polygons) > MAX_BEVEL_FACES or ob.modifiers:
            continue
        if max(ob.dimensions) < 0.8 or any(w in ob.name.lower() for w in ("ground", "sea", "river", "lake", "road")):
            continue
        if len(ob.data.polygons) and all(len(p.vertices) == 4 for p in ob.data.polygons[:24]):  # boxy
            mod = ob.modifiers.new("polish_bevel", "BEVEL")
            mod.width, mod.segments, mod.limit_method, mod.angle_limit = 0.04, 1, "ANGLE", 0.6
            with contextlib.suppress(AttributeError):
                mod.harden_normals = False


NO_OUTLINE = ("ground", "sea", "river", "lake", "road", "walk", "grass", "flower", "cloud", "sky", "label", "glass",
              "puff", "mist", "smoke", "line", "foam", "water", "shadow", "w_ground")  # fmt: skip


def _outline_material():
    m = bpy.data.materials.get("polish_outline")
    if m:
        return m
    m = bpy.data.materials.new("polish_outline")
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    nodes.clear()
    geo = nodes.new("ShaderNodeNewGeometry")
    clear = nodes.new("ShaderNodeBsdfTransparent")
    ink = nodes.new("ShaderNodeEmission")
    ink.inputs["Color"].default_value = (0.012, 0.01, 0.018, 1)
    mix = nodes.new("ShaderNodeMixShader")
    out = nodes.new("ShaderNodeOutputMaterial")
    links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    # the shell's normals are flipped: from outside the camera sees its BACK faces (make them invisible) and only
    # around the silhouette its front faces show behind the object: those are the ink line
    links.new(ink.outputs["Emission"], mix.inputs[1])
    links.new(clear.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def outlines(scene) -> int:
    """Dec 8 ("hay cosas que ni se diferencian de qué son"): a thin dark cartoon outline around every object
    (an inverted shell), so each thing reads at a glance against the others. Stylised, not realistic."""
    ink = _outline_material()
    done = 0
    for ob in scene.objects:
        if ob.type != "MESH" or not ob.data or not ob.data.polygons or len(ob.data.polygons) > 60000:
            continue
        name = ob.name.lower()
        if (
            any(w in name for w in NO_OUTLINE)
            or any(m and any(w in m.name.lower() for w in NO_OUTLINE) for m in ob.data.materials if m)
            and len(ob.data.materials) == 1
        ):
            continue  # fmt: skip
        size = max(ob.dimensions)
        if size < 0.15 or size > 400:
            continue
        me = ob.data
        if ink.name not in me.materials:
            me.materials.append(ink)
        idx = list(me.materials).index(ink)
        sol = ob.modifiers.new("polish_outline", "SOLIDIFY")
        sol.thickness = max(0.02, min(0.14, 0.012 * size)) / (max(ob.scale) or 1.0)
        sol.offset, sol.use_flip_normals, sol.use_rim = 1.0, True, False
        sol.material_offset = idx
        with contextlib.suppress(AttributeError):
            sol.use_quality_normals = True
        done += 1
    return done


def light(scene) -> None:
    for ob in scene.objects:
        if ob.type == "LIGHT" and ob.data.type == "SUN":
            ob.data.angle = max(ob.data.angle, 0.05)  # about 3 degrees: soft shadow edges, like a real sun
    w = scene.world
    if w and w.use_nodes and "Background" in w.node_tree.nodes:
        bg = w.node_tree.nodes["Background"].inputs[1]
        bg.default_value = max(bg.default_value, 1.15)


def sky(scene, seed: int = 7) -> None:
    """Far clouds around the scene, when it has none, so the sky is not an empty gradient."""
    if any("cloud" in o.name.lower() or "puff" in o.name.lower() for o in scene.objects):
        return
    from render_engines.custom import parts as P

    rng = random.Random(seed)
    cam = scene.camera
    c = cam.matrix_world.translation if cam else (0, 0, 0)
    me = P.ball_mesh("polish_cloud", 1.0, 0.45, 2)
    white = P.mat("polish_cloud_white", "#ffffff", rough=1.0, emit=0.25)
    for k in range(18):
        a = k / 18 * 6.283 + rng.uniform(-0.15, 0.15)
        r = rng.uniform(900, 1400)
        z = rng.uniform(160, 320)
        s = rng.uniform(50, 110)
        for j in range(rng.randint(3, 5)):
            o = P.instance(
                f"polish_cloud{k}_{j}",
                me,
                white,
                (
                    c[0] + r * math.cos(a) + rng.uniform(-1, 1) * s,
                    c[1] + r * math.sin(a) + rng.uniform(-0.5, 0.5) * s,
                    z + rng.uniform(-0.1, 0.2) * s,
                ),
                s * rng.uniform(0.5, 1.0),
            )
            o.visible_shadow = False
            o.visible_diffuse = False


def _node(tree, kind: str, **inputs):
    n = tree.nodes.new(kind)
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def grade(
    scene,
    haze: bool = True,
    start: float = 80.0,
    depth: float = 1400.0,
    amount: float = 0.45,
    ao: float = 0.45,
    saturation: float = 1.18,
    vignette: float = 0.28,
    glow: bool = True,
) -> None:
    """The look of a real camera, in the compositor: contact shadows (ambient occlusion) in every crease,
    atmospheric haze far away (never on the sky), a soft glow on the brightest highlights, a little more colour,
    and a gentle vignette that pulls the eye to the middle."""
    from render_engines.core.blender.scene import _set

    layer = scene.view_layers[0]
    layer.use_pass_mist = haze
    layer.use_pass_z = True
    layer.use_pass_ambient_occlusion = ao > 0
    w = scene.world
    colour = (0.78, 0.86, 0.94, 1.0)
    if w is not None:
        w.mist_settings.start, w.mist_settings.depth, w.mist_settings.falloff = start, depth, "QUADRATIC"
        if w.use_nodes:
            ramp = next((n for n in w.node_tree.nodes if n.type == "VALTORGB"), None)
            if ramp is not None:  # the gradient skies: haze in their horizon colour
                colour = tuple(ramp.color_ramp.elements[0].color)
    scene.use_nodes = True
    tree = scene.node_tree
    rl = next((n for n in tree.nodes if n.type == "R_LAYERS"), None) or tree.nodes.new("CompositorNodeRLayers")
    comp = next((n for n in tree.nodes if n.type == "COMPOSITE"), None) or tree.nodes.new("CompositorNodeComposite")
    img = rl.outputs["Image"]
    solid = _node(tree, "CompositorNodeMath")  # 1 on geometry, 0 on the sky (the sky has no depth)
    solid.operation = "LESS_THAN"
    solid.inputs[1].default_value = 20000.0
    tree.links.new(rl.outputs["Depth"], solid.inputs[0])
    if ao > 0 and "AO" in rl.outputs:
        occl = _node(tree, "CompositorNodeMixRGB")
        occl.blend_type = "MULTIPLY"
        occl.inputs[0].default_value = ao
        tree.links.new(img, occl.inputs[1])
        tree.links.new(rl.outputs["AO"], occl.inputs[2])
        img = occl.outputs[0]
    if haze and "Mist" in rl.outputs:
        scale = _node(tree, "CompositorNodeMath")
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = amount
        tree.links.new(rl.outputs["Mist"], scale.inputs[0])
        only = _node(tree, "CompositorNodeMath")
        only.operation = "MULTIPLY"
        tree.links.new(scale.outputs[0], only.inputs[0])
        tree.links.new(solid.outputs[0], only.inputs[1])
        mix = _node(tree, "CompositorNodeMixRGB")
        mix.inputs[2].default_value = colour
        tree.links.new(only.outputs[0], mix.inputs[0])
        tree.links.new(img, mix.inputs[1])
        img = mix.outputs[0]
    if glow:
        g = tree.nodes.new("CompositorNodeGlare")
        with contextlib.suppress(Exception):
            _set(g, "Glare_type", "FOG_GLOW")
            _set(g, "glare_type", "FOG_GLOW")
        for name, value in (
            ("Threshold", 0.9),
            ("threshold", 0.9),
            ("Mix", -0.75),
            ("mix", -0.75),
            ("Strength", 0.25),
            ("Size", 7),
            ("size", 7),
        ):
            with contextlib.suppress(Exception):
                _set(g, name, value)
        tree.links.new(img, g.inputs["Image"])
        img = g.outputs["Image"]
    sat = _node(tree, "CompositorNodeHueSat")
    sat.inputs["Saturation"].default_value = saturation
    tree.links.new(img, sat.inputs["Image"])
    img = sat.outputs[0]
    if vignette > 0:
        mask = tree.nodes.new("CompositorNodeEllipseMask")
        mask.width, mask.height = 0.95, 0.75
        with contextlib.suppress(Exception):
            mask.inputs["Value"].default_value = 1.0
        blur = tree.nodes.new("CompositorNodeBlur")
        with contextlib.suppress(Exception):
            blur.use_relative = True
            blur.factor_x = blur.factor_y = 25
        with contextlib.suppress(Exception):
            blur.size_x = blur.size_y = 200
        tree.links.new(mask.outputs[0], blur.inputs[0])
        dark = _node(tree, "CompositorNodeMath")  # 1 in the middle, 1 - vignette at the corners
        dark.operation = "MULTIPLY_ADD"
        dark.inputs[1].default_value = vignette
        dark.inputs[2].default_value = 1.0 - vignette
        tree.links.new(blur.outputs[0], dark.inputs[0])
        vig = _node(tree, "CompositorNodeMixRGB")
        vig.blend_type = "MULTIPLY"
        vig.inputs[0].default_value = 1.0
        tree.links.new(img, vig.inputs[1])
        tree.links.new(dark.outputs[0], vig.inputs[2])
        img = vig.outputs[0]
    for link in list(comp.inputs["Image"].links):
        tree.links.remove(link)
    tree.links.new(img, comp.inputs["Image"])


GRASSY = ("grass", "w_ground", "hill_grass", "pitch")


def _is_green(m) -> bool:
    if not m or not m.use_nodes:
        return False
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return False
    r, g, b, _a = bsdf.inputs["Base Color"].default_value if not bsdf.inputs["Base Color"].links else (0, 0, 0, 0)
    return g > r * 1.25 and g > b * 1.25


def grass(scene, count: int = 7000, radius: float = 60.0, seed: int = 11) -> None:
    """Tufts of grass and a few flowers on green ground around where the camera looks, one batched mesh: the
    lawns stop looking like painted plastic. Placed by casting rays down, so they sit on hills too."""
    import bmesh
    from mathutils import Matrix, Vector

    cam = scene.camera
    if cam is None:
        return
    deps = bpy.context.evaluated_depsgraph_get()
    f_mid = (scene.frame_start + scene.frame_end) // 2
    scene.frame_set(f_mid)
    deps.update()
    origin = cam.matrix_world.translation.copy()
    look = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    rng = random.Random(seed)
    blades, flowers = bmesh.new(), bmesh.new()
    placed = 0
    for _ in range(count * 3):
        if placed >= count:
            break
        d = rng.uniform(2.0, radius) ** 1.0
        a = rng.uniform(-0.75, 0.75)
        fx, fy = look.x, look.y
        n = math.hypot(fx, fy) or 1.0
        fx, fy = fx / n, fy / n
        x = origin.x + d * (fx * math.cos(a) - fy * math.sin(a))
        y = origin.y + d * (fx * math.sin(a) + fy * math.cos(a))
        hit, loc, _nrm, _i, ob, _m = scene.ray_cast(deps, Vector((x, y, origin.z + 400)), Vector((0, 0, -1)))
        if not hit or not ob or not ob.material_slots:
            continue
        m = ob.material_slots[0].material
        if not (_is_green(m) or (m and m.name.split(".")[0] in GRASSY and _is_green(m))):
            continue
        h = rng.uniform(0.12, 0.3)
        target = flowers if rng.random() < 0.03 else blades
        g = bmesh.ops.create_cone(
            target,
            cap_ends=False,
            segments=3,
            radius1=rng.uniform(0.04, 0.08),
            radius2=0.0,
            depth=h if target is blades else 0.06,
        )
        z = loc.z + (h / 2 if target is blades else 0.2)
        bmesh.ops.transform(
            target,
            matrix=Matrix.Translation((loc.x, loc.y, z)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, "Z"),
            verts=g["verts"],
        )
        placed += 1
    for name, bm, colour in (("polish_grass", blades, "#3f8f37"), ("polish_flowers", flowers, "#f4f1ea")):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        if not me.polygons:
            continue
        from render_engines.custom import parts as P

        me.materials.append(P.mat(name, colour, rough=0.9))
        obj = bpy.data.objects.new(name, me)
        scene.collection.objects.link(obj)


# Dec 8: real scanned surfaces (Poly Haven, CC0) for the worlds. keyword in the material name -> (texture,
# metres per copy, keep the material's own colour). The worlds are built about 1 unit to the metre.
SCANS = (
    (("road", "asphalt"), "asphalt_02", 6.0, False),
    (("walk", "pavement", "w_path"), "brick_pavement_02", 3.0, False),
    (("sand", "shore"), "coast_sand_01", 5.0, False),
    (("dirt", "field"), "dirt", 5.0, False),
    (("mtn_rock", "w_rock", "mesa"), "aerial_rocks_02", 40.0, True),
    (("brick", "chimney"), "brick_4", 2.5, False),
    (("roof",), "clay_roof_tiles", 3.0, True),
    (("trunk", "bark"), "bark_brown_02", 1.5, False),
    (("plank", "post", "fence", "bench", "barn_wood", "deck"), "wood_planks", 3.0, False),
    (("wall", "bld_body", "kiosk", "station", "cabin"), "painted_plaster_wall", 4.0, True),
)
GROUNDS = {"green": ("sparse_grass", 6.0), "sand": ("coast_sand_01", 5.0), "desert": ("dry_ground_01", 6.0)}
SKY_HDRI = "kloofendal_48d_partly_cloudy_puresky"


def _day_sky(world) -> bool:
    """True for a plain daytime sky (a colour or a gradient) that a photographed sky can replace."""
    if not world or not world.use_nodes:
        return False
    nodes = world.node_tree.nodes
    if any(n.type in ("TEX_SKY", "TEX_ENVIRONMENT") for n in nodes):
        return False
    ramp = next((n for n in nodes if n.type == "VALTORGB"), None)
    if ramp:
        c = ramp.color_ramp.elements[-1].color
    else:
        bg = nodes.get("Background")
        if not bg or bg.inputs[0].is_linked:
            return False
        c = bg.inputs[0].default_value
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2] > 0.08  # not night


def photo_sky(scene) -> bool:
    from render_engines.core import assets

    if not _day_sky(scene.world) or not assets.sky(scene, SKY_HDRI, strength=1.0):
        return False
    for ob in scene.objects:
        if ob.type == "LIGHT" and ob.data.type == "SUN":
            ob.data.energy *= 0.75  # the photographed sky already brings light
    return True


def _ground_kind(rgb) -> str:
    r, g, b = rgb[:3]
    if min(r, g, b) > 0.55:
        return "snow"
    if g > r and g > b:
        return "green"
    return "sand" if g / max(r, 1e-3) > 0.6 else "desert"  # (linear colour) beach sand is yellower


def scans(scene) -> int:
    """Swaps flat colours for real photographed materials where the name says what the thing is."""
    from render_engines.core import assets

    done = 0
    seen = set()
    for ob in scene.objects:
        if ob.type != "MESH":
            continue
        for m in ob.data.materials:
            if not m or m in seen or _skip(m) and m.name not in ("grass", "w_ground"):
                continue
            seen.add(m)
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf is None or bsdf.inputs["Base Color"].is_linked:
                continue
            base = tuple(bsdf.inputs["Base Color"].default_value)[:3]
            name = m.name.lower()
            pick = None
            if name in ("grass", "w_ground", "st_grass") or name.endswith("_ground"):
                kind = _ground_kind(base)
                pick = (*GROUNDS[kind], False) if kind in GROUNDS else None  # snow stays clean white
            else:
                pick = next(((t, sz, keep) for keys, t, sz, keep in SCANS if any(k in name for k in keys)), None)
            if not pick:
                continue
            tex, size, keep = pick
            tint = None
            if keep:  # plaster and tiles take the material's own colour, so the town keeps its colours
                top = max(base) or 1.0
                tint = tuple(min(1.0, c / top * 1.05) for c in base)
            if assets.scanned(m, tex, size, tint=tint):
                done += 1
    return done


def apply(scene, params: dict | None = None) -> None:
    params = params or {}
    if params.get("polish") is False or os.environ.get("POLISH") == "0":  # off for one scene, or for an A/B test
        return
    with contextlib.suppress(Exception):
        grass(scene)
    if params.get("scans"):  # photographed textures: off in the stories (Dec 8: the cartoon look is the point)
        try:
            scans(scene)
        except Exception as e:  # no network or an odd material: the procedural look stays
            print("polish: scans skipped:", e)
    surfaces(scene)
    edges(scene)
    if params.get("outlines", True):
        try:
            outlines(scene)
        except Exception as e:  # noqa: BLE001
            print("polish: outlines skipped:", e)
    light(scene)
    try:
        real_sky = photo_sky(scene)
    except Exception as e:  # noqa: BLE001
        print("polish: photo sky skipped:", e)
        real_sky = False
    if not real_sky:
        sky(scene)
    try:  # the compositor API moves between Blender versions
        grade(scene)
    except Exception as e:  # a plain render is still a render
        print("polish: grade skipped:", e)
