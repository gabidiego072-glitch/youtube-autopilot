# ruff: noqa: E501
"""Realism for the cut-open house scenes (Dec 19, the owner: "necesito mucho más realismo en los gráficos… lo
máximo que podrías hacer"). Opt-in: a module calls apply() at the end of its build.

  scans(scene)  photographed PBR textures (Poly Haven, CC0, cached by render_engines/core/assets.py) on our
                materials by name: the excavated soil of the cut, strata of other soils, rough wooden props, the
                house's plank floor and plaster walls (each wall keeps its colour), turf (real grass detail in our
                green, soil on the cut sides), real stone, terracotta, a woven rug;
  sky(scene)    the photographed sky lights the scene, turned so its sun agrees with the sun lamp's shadows;
  smoke()       the smoke puffs become real volumetric smoke (soft, wispy, lit by the bulbs), same animation;
  dust(bounds)  a faint haze in the tunnel, so every bulb glows in the air and light falls in soft beams;
  water()       glassier water with small ripples that catch the light.
Every step is skipped quietly when its files are not available (no network): the procedural look stays.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Matrix, Vector

from render_engines.core import assets
from render_engines.custom import parts as P

SKY_HDRI = "kloofendal_48d_partly_cloudy_puresky"  # the same photographed sky as polish.py
# (material names, Poly Haven texture, metres per copy, tint: None = the photo's own colour, "keep" = the
# material's colour (the photo gives only light and detail), a number = the photo darkened/brightened)
SCANS = (
    (("hd_soil",), "excavated_soil_wall", 2.0, None, 1.0),
    (("hd_soil_deep", "hd_soil_back"), "excavated_soil_wall", 1.7, 0.72, 1.0),
    (("dc_band0",), "gravel_ground_01", 1.2, "keep", 1.0),
    (("dc_band1",), "brown_mud_rocks_01", 1.2, None, 1.0),
    (("dc_band2",), "red_dirt_mud_01", 1.2, None, 1.0),
    (("dc_band3",), "brown_mud_rocks_01", 0.9, 1.15, 1.0),
    (("hd_prop", "fx_handle", "dc_wood", "dc_step"), "rough_wood", 0.9, "keep", 0.8),
    (("ck_floor",), "wood_floor", 1.6, None, 0.6),
    (
        ("ck_wall_k", "ck_wall_l", "ck_wall_b", "ck_wall_h", "ck_cut", "ck_ext"),
        "painted_plaster_wall",
        3.0,
        "keep",
        0.5,
    ),
    (("hd_stone", "dc_stone_g", "dc_stone_s", "dc_stone_d"), "rock_04", 0.45, "keep", 1.0),
    (("hd_clay",), "clay_plaster", 0.6, "keep", 0.6),
    (("hd_rug", "dc_rug_b", "dc_mat_k", "dc_bath_mat"), "quatrefoil_jacquard_fabric", 0.45, "keep", 0.6),
)


def _bsdf(mat):
    return (
        next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat and mat.use_nodes else None
    )


def _colour(mat):
    """The material's own colour: its flat base colour, or the middle of its colour ramp (finish.tex_mat)."""
    bsdf = _bsdf(mat)
    if bsdf is None:
        return (0.5, 0.5, 0.5)
    ramp = next((n for n in mat.node_tree.nodes if n.type == "VALTORGB"), None)
    if bsdf.inputs["Base Color"].is_linked and ramp:
        els = ramp.color_ramp.elements
        return tuple(sum(e.color[i] for e in els) / len(els) for i in range(3))
    return tuple(bsdf.inputs["Base Color"].default_value)[:3]


def _scan(mat, asset: str, size: float, tint, bump: float) -> bool:
    if tint == "keep":
        base = _colour(mat)
        top = max(base) or 1.0
        tint = tuple(min(1.0, c / top * 1.05) for c in base)  # brightness comes from the photo, hue from us
    elif isinstance(tint, (int, float)):
        tint = (tint,) * 3
    return assets.scanned(mat, asset, size, tint=tint, bump=bump)


def _mean_light(image) -> float:
    """Average brightness of a photo (to turn it into a detail layer around 1.0)."""
    try:
        import numpy as np

        px = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)
        image.pixels.foreach_get(px)
        rgb = px.reshape(-1, 4)[::7, :3]
        return float((rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)).mean()) or 0.25
    except Exception:  # noqa: BLE001
        return 0.25


def _turf(mat, sides: bool) -> bool:
    """Lawn: the grass photo's light and shade in our own bright green (a photo of real grass reads olive and dull
    on a kids' channel), with a little of its real colour; when `sides`, the cut sides of the slab are soil."""
    grass, soil = assets.texture_maps("leafy_grass"), assets.texture_maps("excavated_soil_wall")
    bsdf = _bsdf(mat)
    full = ("diff", "rough", "nor")
    if bsdf is None or not grass or not all(k in grass for k in full):
        return False
    if sides and (not soil or not all(k in soil for k in full)):
        return False
    green = _colour(mat)
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    for sock in ("Base Color", "Roughness", "Normal"):
        for ln in list(bsdf.inputs[sock].links):
            links.remove(ln)
    coord = nodes.new("ShaderNodeTexCoord")

    def img(path, colour: bool, size: float):
        mp = nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / size,) * 3
        links.new(coord.outputs["Object"], mp.inputs["Vector"])
        n = nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(path), check_existing=True)
        n.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        n.projection, n.projection_blend = "BOX", 0.2
        links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    def mix(fac, a, b, blend="MIX"):
        m = nodes.new("ShaderNodeMix")
        m.data_type, m.blend_type = "RGBA", blend
        if isinstance(fac, float):
            m.inputs["Factor"].default_value = fac
        else:
            links.new(fac, m.inputs["Factor"])
        for sock, v in (("A", a), ("B", b)):
            if isinstance(v, tuple):
                m.inputs[sock].default_value = (*v, 1)
            else:
                links.new(v, m.inputs[sock])
        return m.outputs["Result"]

    photo = img(grass["diff"], True, 1.5)
    shade = nodes.new("ShaderNodeRGBToBW")
    links.new(photo.outputs["Color"], shade.inputs[0])
    gain = nodes.new("ShaderNodeMath")
    gain.operation = "MULTIPLY"
    gain.inputs[1].default_value = 1.0 / _mean_light(photo.image)
    links.new(shade.outputs[0], gain.inputs[0])
    ours = mix(1.0, green, gain.outputs[0], "MULTIPLY")
    colour = mix(0.2, ours, photo.outputs["Color"])
    rough, nor = img(grass["rough"], False, 1.5).outputs["Color"], img(grass["nor"], False, 1.5).outputs["Color"]
    if sides:
        geo, sep = nodes.new("ShaderNodeNewGeometry"), nodes.new("ShaderNodeSeparateXYZ")
        links.new(geo.outputs["Normal"], sep.inputs[0])
        top = nodes.new("ShaderNodeMapRange")  # 1 on the top face, 0 on the cut sides
        top.inputs["From Min"].default_value, top.inputs["From Max"].default_value = 0.5, 0.8
        links.new(sep.outputs["Z"], top.inputs["Value"])
        colour = mix(top.outputs["Result"], img(soil["diff"], True, 1.6).outputs["Color"], colour)
        rough = mix(top.outputs["Result"], img(soil["rough"], False, 1.6).outputs["Color"], rough)
        nor = mix(top.outputs["Result"], img(soil["nor"], False, 1.6).outputs["Color"], nor)
    links.new(colour, bsdf.inputs["Base Color"])
    links.new(rough, bsdf.inputs["Roughness"])
    nm = nodes.new("ShaderNodeNormalMap")
    links.new(nor, nm.inputs["Color"])
    links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return True


def scans(scene) -> int:
    """Photographed materials on everything the table names. Returns how many materials changed."""
    used = {m for ob in scene.objects if ob.type == "MESH" for m in ob.data.materials if m}
    done = 0
    for mat in used:
        if mat.get("real_done"):
            continue
        ok = False
        if mat.name in ("hd_grass", "w_ground"):
            ok = _turf(mat, sides=mat.name == "hd_grass")
        else:
            pick = next((row for row in SCANS if mat.name in row[0]), None)
            if pick:
                ok = _scan(mat, *pick[1:])
        if ok:
            mat["real_done"] = True
            done += 1
    return done


# Everything else in the set (furniture, toys, clothes, plants...): by a word in its material name, the light and
# shade of a real photographed surface in the material's own colour (so a red sofa stays the same red, but now has
# real velvet in it), its real roughness and fine relief. (words, Poly Haven texture, metres per copy, relief)
DETAILS = (
    (("trousers",), "denim_fabric_03", 0.22, 0.6),
    (("boots", "sole", "toecap"), "brown_leather", 0.25, 0.5),
    (
        (
            "body",
            "coat",
            "cloth",
            "curtain",
            "duvet",
            "pillow",
            "cushion",
            "cush",
            "towel",
            "seat_pad",
            "sofa",
            "plush",
            "teddy",
            "foam",
            "bed",
            "rug",
            "flag",
            "bow",
            "cap",
            "shade",
            "helmet",
            "hair",
            "roll",
            "trim",
        ),
        "velour_velvet",
        0.3,
        0.5,
    ),
    (
        (
            "table",
            "shelf",
            "unit",
            "chest",
            "toybox",
            "birdhouse",
            "swing",
            "peg",
            "picket",
            "console",
            "chair",
            "frame",
            "edging",
            "skirting",
            "pencils",
            "cork",
            "wicker",
            "rod",
            "pole",
            "pad",
            "block",
            "door",
        ),
        "wood_table_001",
        0.8,
        0.4,
    ),
    (("roof",), "clay_roof_tiles", 1.2, 1.0),
    (("bark", "root", "stem", "burrow"), "bark_brown_01", 0.5, 0.8),
)
METALS = ("steel", "pan", "can", "kettle", "gold", "trophy", "ring", "crown", "lid", "blade", "knob", "mailbox")
GLAZED = ("pot", "vase", "mug", "cup", "bowl", "porcelain", "jar", "bath", "tile", "_top", "bottle")
PLANTS = ("leaf", "bush", "plant", "flower", "petal", "fruit", "apple", "banana")
SKIP = (
    "eye",
    "mouth",
    "screen",
    "poster",
    "art",
    "paper",
    "note",
    "draw",
    "win_view",
    "win_hills",
    "dust",
    "bulb",
    "lamp",
    "glass",
    "water",
    "mirror",
    "crystal",
    "bubble",
    "smoke",
    "face",
    "hole",
    "dark",
    "line",
    "lace",
)


def _link_or_value(_nt, sock):
    return sock.links[0].from_socket if sock.is_linked else None


def _math(nodes, links, op, a, b):
    m = nodes.new("ShaderNodeMath")
    m.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            links.new(v, m.inputs[i])
    return m.outputs[0]


def _detail(mat, asset: str, size: float, relief: float, strength: float = 0.85) -> bool:
    """Our colour times the photo's light and shade (around 1.0), the photo's roughness around ours, its relief."""
    maps = assets.texture_maps(asset)
    bsdf = _bsdf(mat)
    if bsdf is None or not maps or not all(k in maps for k in ("diff", "rough", "nor")):
        return False
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    coord, mp = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / size,) * 3
    links.new(coord.outputs["Object"], mp.inputs["Vector"])

    def img(path, colour: bool):
        n = nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(path), check_existing=True)
        n.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        n.projection, n.projection_blend = "BOX", 0.25
        links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    photo = img(maps["diff"], True)
    bw = nodes.new("ShaderNodeRGBToBW")
    links.new(photo.outputs["Color"], bw.inputs[0])
    shade = _math(nodes, links, "MULTIPLY", bw.outputs[0], strength / _mean_light(photo.image))
    shade = _math(nodes, links, "ADD", shade, 1.0 - strength)
    mix = nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    base = bsdf.inputs["Base Color"]
    src = _link_or_value(nt, base)
    if src is not None:
        links.new(src, mix.inputs["A"])
    else:
        mix.inputs["A"].default_value = base.default_value
    links.new(shade, mix.inputs["B"])
    links.new(mix.outputs["Result"], base)
    if not bsdf.inputs["Roughness"].is_linked:
        r = bsdf.inputs["Roughness"].default_value
        rng = nodes.new("ShaderNodeMapRange")
        links.new(img(maps["rough"], False).outputs["Color"], rng.inputs["Value"])
        rng.inputs["To Min"].default_value, rng.inputs["To Max"].default_value = r * 0.75, min(1.0, r * 1.25 + 0.05)
        links.new(rng.outputs["Result"], bsdf.inputs["Roughness"])
    if not bsdf.inputs["Normal"].is_linked and relief > 0:
        nm = nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = relief
        links.new(img(maps["nor"], False).outputs["Color"], nm.inputs["Color"])
        links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return True


def _rough_noise(mat, lo: float, hi: float, scale: float = 6.0) -> None:
    """Real surfaces are never evenly shiny: smudges and wear as patches of rougher and smoother."""
    bsdf = _bsdf(mat)
    if bsdf is None or bsdf.inputs["Roughness"].is_linked:
        return
    nt = mat.node_tree
    coord, noise = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 8.0
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = 0.35, 0.65
    rng.inputs["To Min"].default_value, rng.inputs["To Max"].default_value = lo, hi
    nt.links.new(noise.outputs["Fac"], rng.inputs["Value"])
    nt.links.new(rng.outputs["Result"], bsdf.inputs["Roughness"])


def _ao(mat, amount: float = 0.55, distance: float = 0.35) -> None:
    """Contact shadows: corners, creases and the ground under things get darker, as in a real photo."""
    bsdf = _bsdf(mat)
    if bsdf is None or mat.get("real_ao"):
        return
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples, ao.inputs["Distance"].default_value = 6, distance
    rng = nodes.new("ShaderNodeMapRange")
    rng.inputs["To Min"].default_value = 1.0 - amount
    links.new(ao.outputs["AO"], rng.inputs["Value"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    base = bsdf.inputs["Base Color"]
    src = _link_or_value(nt, base)
    if src is not None:
        links.new(src, mix.inputs["A"])
    else:
        mix.inputs["A"].default_value = base.default_value
    links.new(rng.outputs["Result"], mix.inputs["B"])
    links.new(mix.outputs["Result"], base)
    mat["real_ao"] = True


def _clear(mat) -> bool:
    bsdf = _bsdf(mat)
    return (
        bsdf is None
        or bsdf.inputs["Emission Strength"].default_value > 0.05
        or bsdf.inputs["Transmission Weight"].default_value > 0.5
        or bsdf.inputs["Alpha"].default_value < 0.99
    )


def props(scene) -> int:
    """Real surfaces on everything the photographed scans did not cover; skin that lets light in; contact shadows
    on the set (not on the characters' faces and clothes, which stay clean and readable)."""
    used = {m for ob in scene.objects if ob.type == "MESH" for m in ob.data.materials if m}
    done = 0
    for mat in used:
        name = mat.name.lower()
        person = name.startswith(("hero_", "soldier", "look_", "fx_sole"))
        if not mat.get("real_done") and not _clear(mat):
            bsdf = _bsdf(mat)
            if "skin" in name:
                bsdf.inputs["Subsurface Weight"].default_value = 0.15
                bsdf.inputs["Subsurface Scale"].default_value = 0.02
                bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
                _rough_noise(mat, 0.38, 0.55, 40.0)
            elif any(w in name for w in SKIP):
                pass
            elif any(w in name for w in METALS):
                bsdf.inputs["Metallic"].default_value = 1.0
                _rough_noise(mat, 0.18, 0.45, 9.0)
            elif any(w in name for w in GLAZED):
                bsdf.inputs["Coat Weight"].default_value = 0.35
                _rough_noise(mat, 0.12, 0.3, 5.0)
            elif any(w in name for w in PLANTS):
                bsdf.inputs["Subsurface Weight"].default_value = 0.12
                bsdf.inputs["Subsurface Scale"].default_value = 0.01
                _rough_noise(mat, 0.4, 0.7, 12.0)
            else:
                pick = next((row for row in DETAILS if any(w in name for w in row[0])), None)
                if not (pick and _detail(mat, *pick[1:])):
                    _rough_noise(mat, 0.3, 0.6, 7.0)  # painted toys and plastic
            mat["real_done"] = True
            done += 1
        if not person and not _clear(mat) and not any(w in name for w in ("smoke", "dust", "eye", "mouth")):
            _ao(mat)
    return done


def _sun_lamp(scene):
    return next((ob for ob in scene.objects if ob.type == "LIGHT" and ob.data.type == "SUN"), None)


def _hdri_sun_heading(image) -> float | None:
    """The compass heading (atan2(y, x) in the world) of the brightest spot of an equirectangular sky."""
    try:
        import numpy as np

        w, h = image.size
        px = np.empty(w * h * 4, dtype=np.float32)
        image.pixels.foreach_get(px)
        lum = px.reshape(h, w, 4)[:, :, :3].sum(axis=2)
        row, col = divmod(int(lum.argmax()), w)
    except Exception:  # noqa: BLE001
        return None
    return (0.5 - (col + 0.5) / w) * 2 * math.pi  # Cycles: u = 0.5 - atan2(d.y, d.x) / 2pi


def sky(scene, strength: float = 1.0, sun_scale: float = 0.7) -> bool:
    """The photographed sky instead of the painted one; turned so its sun stands where the sun lamp shines
    from (one set of shadows), and the lamp turned down a little because the sky now brings light too."""
    if not assets.sky(scene, SKY_HDRI, strength=strength):
        return False
    nodes = scene.world.node_tree.nodes
    env = next(n for n in nodes if n.type == "TEX_ENVIRONMENT")
    mp = next(n for n in nodes if n.type == "MAPPING")
    sun = _sun_lamp(scene)
    if sun is not None:
        to_sun = sun.matrix_world.to_quaternion() @ Vector((0, 0, 1))
        heading = _hdri_sun_heading(env.image)
        if heading is not None:
            mp.inputs["Rotation"].default_value[2] = heading - math.atan2(to_sun.y, to_sun.x)
        sun.data.energy *= sun_scale
    return True


def _volume_mat(name: str, colour, density: float, anisotropy: float, wispy: bool):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out, vol = nodes.new("ShaderNodeOutputMaterial"), nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*colour, 1)
    vol.inputs["Anisotropy"].default_value = anisotropy
    links.new(vol.outputs["Volume"], out.inputs["Volume"])
    if not wispy:  # an even haze: Cycles renders a constant density much faster
        vol.inputs["Density"].default_value = density
        return mat
    coord = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.6
    links.new(coord.outputs["Object"], noise.inputs["Vector"])
    shape = nodes.new("ShaderNodeMapRange")  # wisps: thin where the noise is low
    shape.inputs["From Min"].default_value, shape.inputs["From Max"].default_value = 0.36, 0.62
    links.new(noise.outputs["Fac"], shape.inputs["Value"])
    dist = nodes.new("ShaderNodeVectorMath")
    dist.operation = "LENGTH"
    links.new(coord.outputs["Object"], dist.inputs[0])
    edge = nodes.new("ShaderNodeMapRange")  # soft round edge instead of the sphere's skin
    edge.inputs["From Min"].default_value, edge.inputs["From Max"].default_value = 0.3, 0.08
    links.new(dist.outputs["Value"], edge.inputs["Value"])
    mul = nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    links.new(shape.outputs["Result"], mul.inputs[0])
    links.new(edge.outputs["Result"], mul.inputs[1])
    amount = nodes.new("ShaderNodeMath")
    amount.operation = "MULTIPLY"
    amount.inputs[1].default_value = density
    links.new(mul.outputs["Value"], amount.inputs[0])
    links.new(amount.outputs["Value"], vol.inputs["Density"])
    return mat


def smoke(prefix: str = "hd_smoke", density: float = 30.0) -> int:
    """The puffs made of spheres become soft volumetric smoke (same objects, same animation)."""
    mat = _volume_mat("re_smoke", (0.82, 0.81, 0.8), density, 0.25, wispy=True)
    n = 0
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.startswith(prefix) and ob.name[len(prefix) :].isdigit():
            if not ob.data.get(
                "real_grown"
            ):  # a soft volume reads smaller than a solid: grow the mesh (the scale is keyed)
                ob.data.transform(Matrix.Diagonal((1.25, 1.25, 1.25, 1)))
                ob.data["real_grown"] = True
            ob.data.materials.clear()
            ob.data.materials.append(mat)
            n += 1
    return n


def _shade_smoke(scene, glow: float) -> None:
    """The puffs drift right through the bare bulbs, and a lamp inside smoke burns it into a white fireball: the
    bulbs (point lamps) skip the smoke (light linking) and a wide soft twin of each lights it instead; the bulbs
    also light the haze a little more gently."""
    puffs = [
        ob
        for ob in scene.objects
        if ob.type == "MESH" and ob.data.materials and ob.data.materials[0] and ob.data.materials[0].name == "re_smoke"
    ]
    lamps = [ob for ob in scene.objects if ob.type == "LIGHT" and ob.data.type == "POINT"]
    for lamp in lamps:
        lamp.data.volume_factor = glow
        lamp.data.shadow_soft_size = max(lamp.data.shadow_soft_size, 0.06)  # a real bulb's size: soft shadow edges
    if not puffs or not lamps:
        return
    coll = bpy.data.collections.get("re_no_bulb") or bpy.data.collections.new("re_no_bulb")  # not linked to the scene
    for ob in puffs:
        if ob.name not in coll.objects:
            coll.objects.link(ob)
    for item in coll.collection_objects:
        item.light_linking.link_state = "EXCLUDE"
    only = bpy.data.collections.get("re_smoke_only") or bpy.data.collections.new("re_smoke_only")
    for ob in puffs:
        if ob.name not in only.objects:
            only.objects.link(ob)
    for k, lamp in enumerate(lamps):
        lamp.light_linking.receiver_collection = coll
        # ...and a big soft twin of each bulb that lights only the smoke: warm and bright, but a wide lamp has no
        # burning point at its centre, so a puff drifting through it glows instead of flashing white
        twin = bpy.data.objects.new(f"re_smokefill{k}", bpy.data.lights.new(f"re_smokefill{k}", "POINT"))
        twin.data.energy, twin.data.color = lamp.data.energy * 0.8, lamp.data.color
        twin.data.shadow_soft_size = 0.5
        twin.parent = lamp
        scene.collection.objects.link(twin)
        twin.light_linking.receiver_collection = only


def dust(bounds, density: float = 0.07) -> None:
    """A faint warm haze filling (x0, x1, y0, y1, z0, z1): the bulbs glow in the air, light comes in beams."""
    x0, x1, y0, y1, z0, z1 = bounds
    mat = _volume_mat("re_dust", (1.0, 0.93, 0.82), density, 0.45, wispy=False)
    ob = P._mesh_object("re_dust", [(mat, [(((x0 + x1) / 2, (y0 + y1) / 2, z0), (x1 - x0, y1 - y0, z1 - z0))])])
    ob.visible_shadow = False


def water(names=("fx_water",)) -> int:
    """Wetter water: clearer and glassier, with small ripples that catch the light (same blue, so it still reads
    as water at a glance)."""
    n = 0
    for name in names:
        mat = bpy.data.materials.get(name)
        bsdf = _bsdf(mat)
        if bsdf is None or mat.get("real_done"):
            continue
        bsdf.inputs["Transmission Weight"].default_value = 0.85
        bsdf.inputs["Roughness"].default_value = 0.02
        bsdf.inputs["IOR"].default_value = 1.33
        nt = mat.node_tree
        coord, noise = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 9.0
        noise.inputs["Detail"].default_value = 3.0
        nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.25
        bump.inputs["Distance"].default_value = 0.01
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        mat["real_done"] = True
        n += 1
    return n


def apply(scene, tunnel=None, bulb_glow: float = 0.6) -> dict:
    """Everything above; tunnel = (x0, x1, y0, y1, z0, z1) of the dug space for the haze (None: no haze)."""
    out = {"scans": 0, "sky": False, "smoke": 0, "water": 0}
    try:
        out["scans"] = scans(scene)
    except Exception as e:  # noqa: BLE001 - an odd material: the rest still gets done
        print("real: scans skipped:", e)
    try:
        out["sky"] = sky(scene)
    except Exception as e:  # noqa: BLE001
        print("real: sky skipped:", e)
    try:
        out["props"] = props(scene)
    except Exception as e:  # noqa: BLE001
        print("real: props skipped:", e)
    out["smoke"] = smoke()
    _shade_smoke(scene, bulb_glow)
    out["water"] = water()
    if tunnel:
        dust(tunnel)
    scene.cycles.volume_step_rate = 2.0  # the haze and smoke are soft: coarser steps cost less, look the same
    print("real:", out)
    return out
