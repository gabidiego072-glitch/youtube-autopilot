"""A finer look for the soft 3D scenes (Dec 19, the owner: "necesito más calidad aún, bastante más").

Opt-in, like finish.py: a scene module calls these at the end of its build() and nothing else changes.
  person(prefix)  a cinematic character (build_character) with painted eyes (iris, pupil, sparkle, lashes),
                  rosy cheeks, a smile, hair with strands and a sheen, arched brows, fabric clothes with hems and
                  cuffs, softer skin, mitten hands with a thumb and trainers with a toe cap and laces
  everyone()      person() for every character in the scene
  world(scene)    a physically based sky (Nishita) with a soft, warm sun: a drop-in for worlds.sky(...)
  polish(scene)   cheap render settings that look better: fewer fireflies, cleaner glass and water, a little
                  bloom on lamps, a touch more colour and a soft vignette
Animation keeps working: every new part hangs from the pivot that moves it (neck, torso, shoulder, hip) and the
eyes are painted on the existing eyeballs, so blinking still closes them.
"""

from __future__ import annotations

import math

import bmesh
import bpy

from render_engines.custom import finish as F
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.parts import hex_to_linear

IRIS = ("#7a4a26", "#4b2e1a", "#8a6a2f", "#3f6fa8", "#4f7d4a", "#6b4a2b")


def _seed(name: str) -> int:
    return sum(ord(c) * (i + 1) for i, c in enumerate(name))


def _bsdf(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def _rgb(mat) -> tuple:
    return tuple(_bsdf(mat).inputs["Base Color"].default_value)


def _shade(rgb, k: float) -> tuple:
    return (min(1.0, rgb[0] * k), min(1.0, rgb[1] * k), min(1.0, rgb[2] * k), 1.0)


def _flat(name: str, rgb, rough: float = 0.6):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        _bsdf(m).inputs["Base Color"].default_value = rgb
        _bsdf(m).inputs["Roughness"].default_value = rough
        m.diffuse_color = rgb
    return m


def _mix(nt, fac, a, b):
    """Colour a where fac is 0, b where it is 1 (fac and the colours are sockets or values)."""
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    for i, v in ((0, fac), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, mix.inputs[i])
        else:
            mix.inputs[i].default_value = v
    return mix.outputs[2]


def _math(nt, op: str, a, b=0.0, clamp: bool = False):
    node = nt.nodes.new("ShaderNodeMath")
    node.operation, node.use_clamp = op, clamp
    for i, v in ((0, a), (1, b)):
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, node.inputs[i])
        else:
            node.inputs[i].default_value = v
    return node.outputs[0]


def _ramp(nt, value, lo: float, hi: float):
    """1 below lo, 0 above hi, a smooth edge between (for painted discs)."""
    node = nt.nodes.new("ShaderNodeMapRange")
    node.interpolation_type = "SMOOTHSTEP"
    nt.links.new(value, node.inputs["Value"])
    node.inputs["From Min"].default_value, node.inputs["From Max"].default_value = lo, hi
    node.inputs["To Min"].default_value, node.inputs["To Max"].default_value = 1.0, 0.0
    return node.outputs["Result"]


def _dist2(nt, xyz, cx: float, cz: float, sz: float = 1.0):
    """Distance in the x-z plane from (cx, cz), z stretched by sz (the eyeballs are taller than wide)."""
    dx = _math(nt, "SUBTRACT", xyz.outputs["X"], cx)
    dz = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", xyz.outputs["Z"], sz), cz)
    return _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dx, dx), _math(nt, "MULTIPLY", dz, dz)))


# ---------------------------------------------------------------- the face


def _eye_mat(prefix: str, iris_hex: str):
    """Sclera, a coloured iris (lighter in the middle, a dark ring round it), the pupil, a sparkle and a lash line,
    painted on the eyeball (object coordinates of a 0.046 ball, z stretched 1.12 by the object)."""
    name = f"{prefix}_eyepaint"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = _bsdf(m)
    coord, xyz = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Object"], xyz.inputs[0])
    front = _math(nt, "GREATER_THAN", xyz.outputs["Y"], 0.004)
    r = _dist2(nt, xyz, 0.0, -0.002, 1.12)
    top = _math(nt, "DIVIDE", xyz.outputs["Z"], 0.046)  # -1 at the bottom of the ball, 1 at the top
    sclera = _mix(
        nt, _math(nt, "MULTIPLY", _ramp(nt, top, 0.75, 0.1), -1.0), (0.9, 0.88, 0.86, 1), (0.96, 0.95, 0.93, 1)
    )
    shade = _math(nt, "SUBTRACT", 1.0, _ramp(nt, top, 0.2, 0.8))  # the lid's shadow on the white
    sclera = _mix(nt, _math(nt, "MULTIPLY", shade, 0.3), sclera, (0.7, 0.62, 0.6, 1))
    iris_rgb = hex_to_linear(iris_hex)
    light, dark = _shade(iris_rgb, 1.9), _shade(iris_rgb, 0.45)
    iris = _mix(nt, _ramp(nt, r, 0.004, 0.02), dark, light)
    iris = _mix(nt, _ramp(nt, r, 0.0185, 0.0235), (0.06, 0.04, 0.03, 1), iris)  # the dark rim
    col = _mix(nt, _math(nt, "MULTIPLY", _ramp(nt, r, 0.0235, 0.025), front), sclera, iris)
    col = _mix(nt, _math(nt, "MULTIPLY", _ramp(nt, r, 0.0105, 0.012), front), col, (0.01, 0.01, 0.012, 1))
    lash = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, _ramp(nt, top, 0.8, 0.86)), front)
    col = _mix(nt, lash, col, (0.05, 0.03, 0.025, 1))
    nt.links.new(col, bsdf.inputs["Base Color"])
    spark = _math(nt, "MULTIPLY", _ramp(nt, _dist2(nt, xyz, 0.011, 0.012, 1.12), 0.004, 0.0065), front)
    spark2 = _math(nt, "MULTIPLY", _ramp(nt, _dist2(nt, xyz, -0.008, -0.009, 1.12), 0.0015, 0.003), front)
    glow = _math(nt, "ADD", spark, _math(nt, "MULTIPLY", spark2, 0.6))
    bsdf.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    nt.links.new(_math(nt, "MULTIPLY", glow, 6.0), bsdf.inputs["Emission Strength"])
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Coat Weight"].default_value = 0.5
    bsdf.inputs["Coat Roughness"].default_value = 0.05
    m.diffuse_color = (0.95, 0.95, 0.95, 1)
    return m


def _face_mat(prefix: str, skin):
    """The head's own copy of the skin: soft subsurface, a little blotchiness and rosy cheeks."""
    name = f"{prefix}_face"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = skin.copy()
    m.name = name
    nt = m.node_tree
    bsdf = _bsdf(m)
    base = _rgb(skin)
    coord, absv = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeVectorMath")
    absv.operation = "ABSOLUTE"
    nt.links.new(coord.outputs["Object"], absv.inputs[0])
    xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(absv.outputs[0], xyz.inputs[0])
    # cheek: about 2 cm out from the eyes and down, on the front of a 0.155 ball (object coordinates)
    dx = _math(nt, "SUBTRACT", xyz.outputs["X"], 0.097)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Object"], sep.inputs[0])
    dz = _math(nt, "SUBTRACT", sep.outputs["Z"], -0.068)
    front = _math(nt, "GREATER_THAN", sep.outputs["Y"], 0.06)
    d = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dx, dx), _math(nt, "MULTIPLY", dz, dz)))
    blush = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _ramp(nt, d, 0.006, 0.036), front), 0.55)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 45.0
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    col = _mix(nt, noise.outputs["Fac"], _shade(base, 0.94), _shade(base, 1.05))
    col = _mix(nt, blush, col, (0.95, 0.42, 0.4, 1))
    nt.links.new(col, bsdf.inputs["Base Color"])
    return m


def _soft_skin(skin) -> None:
    b = _bsdf(skin)
    b.inputs["Subsurface Weight"].default_value = 0.2
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.4, 0.22)
    b.inputs["Subsurface Scale"].default_value = 0.025
    b.inputs["Roughness"].default_value = 0.5


def _smile(prefix: str, neck) -> None:
    """A curved smile following the front of the head instead of a dark dot."""
    a, c = 0.155 * 0.95, 0.155 * 1.08
    pts = []
    for k in range(11):
        x = -0.03 + 0.06 * k / 10
        z = 0.101 + 10.0 * x * x
        y = a * math.sqrt(max(0.0, 1 - (x / a) ** 2 - ((z - 0.18) / c) ** 2)) + 0.0015
        pts.append((x, y, z))
    curve = bpy.data.curves.new(f"{prefix}_smile", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps = 0.0055, 3, True
    spline = curve.splines.new("POLY")
    spline.points.add(len(pts) - 1)
    for p, (x, y, z) in zip(spline.points, pts, strict=True):
        p.co = (x, y, z, 1.0)
        p.radius = 0.75 + 0.25 * math.sin(math.pi * (x + 0.03) / 0.06)
    curve.materials.append(_flat("look_lips", hex_to_linear("#7a2e2c"), 0.45))
    ob = bpy.data.objects.new(f"{prefix}_smile", curve)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = neck


# ---------------------------------------------------------------- hair and clothes


def _hair_mat(hair) -> None:
    """Strands running front to back, darker at the roots, and a ring of sheen round the head."""
    if hair.get("look_done"):
        return
    hair["look_done"] = True
    nt = hair.node_tree
    bsdf = _bsdf(hair)
    base = _rgb(hair)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type, wave.bands_direction = "BANDS", "X"
    wave.inputs["Scale"].default_value = 30.0
    wave.inputs["Distortion"].default_value = 4.0
    wave.inputs["Detail"].default_value = 3.0
    wave.inputs["Detail Roughness"].default_value = 0.6
    wave.inputs["Detail Scale"].default_value = 1.5
    nt.links.new(coord.outputs["Object"], wave.inputs["Vector"])
    lighter = max(0.02, max(base[:3]))
    lift = min(2.2, 0.18 / lighter + 1.2)  # very dark hair still shows its strands
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = _shade(base, 0.7)
    ramp.color_ramp.elements[1].color = _shade(base, lift)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    tangent = nt.nodes.new("ShaderNodeTangent")
    tangent.direction_type, tangent.axis = "RADIAL", "Z"
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(tangent.outputs["Tangent"], bsdf.inputs["Tangent"])
    bsdf.inputs["Anisotropic"].default_value = 0.6
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Specular IOR Level"].default_value = 0.5
    bsdf.inputs["Sheen Weight"].default_value = 0.3


def _fabric(mat, weave: float = 420.0) -> None:
    """Cloth: the colour wanders a little, a fine weave and soft fuzz (sheen) instead of plastic."""
    if mat is None or mat.get("look_done"):
        return
    mat["look_done"] = True
    nt = mat.node_tree
    bsdf = _bsdf(mat)
    base = _rgb(mat)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 3.0
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(_mix(nt, noise.outputs["Fac"], _shade(base, 0.92), _shade(base, 1.06)), bsdf.inputs["Base Color"])
    threads = []
    for axis in ("X", "Z"):
        w = nt.nodes.new("ShaderNodeTexWave")
        w.wave_type, w.bands_direction = "BANDS", axis
        w.inputs["Scale"].default_value = weave
        nt.links.new(coord.outputs["Object"], w.inputs["Vector"])
        threads.append(w.outputs["Fac"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(_math(nt, "MULTIPLY", threads[0], threads[1]), bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.78
    bsdf.inputs["Sheen Weight"].default_value = 0.6
    bsdf.inputs["Sheen Roughness"].default_value = 0.45


def _band(name: str, mat, parent, z0: float, z1: float, r: float, sy: float = 1.0, sx: float = 1.0):
    """A soft ring of cloth round a limb (cuff, hem), hanging from the pivot that moves the limb."""
    ob = W.cones(name, mat, [(0, 0, z0, r, r, z1 - z0)], 28)
    ob.scale = (sx, sy, 1.0)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    P._bevel(ob, min(0.008, (z1 - z0) * 0.3), 3)
    ob.parent = parent
    return ob


def _collar(name: str, mat, parent, z: float):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.068, minor_radius=0.012, major_segments=32, minor_segments=10)
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(mat)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    ob.location, ob.scale = (0, 0.004, z), (1.12, 0.78, 1.0)
    ob.parent = parent
    return ob


def _brows(prefix: str, hair, neck) -> None:
    """Soft arched brows (curves on the forehead) instead of the little blocks."""
    old = bpy.data.objects.get(f"{prefix}_brows")
    if old is not None:
        old.hide_render = old.hide_viewport = True
    a, c = 0.155 * 0.95, 0.155 * 1.08
    cap = bpy.data.objects.get(f"{prefix}_hair") is not None
    curve = bpy.data.curves.new(f"{prefix}_brow", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps = 0.008, 3, True
    for sx in (-1, 1):
        spline = curve.splines.new("POLY")
        spline.points.add(6)
        for k, p in enumerate(spline.points):
            t = k / 6
            x = sx * (0.028 + 0.062 * t)
            z = 0.252 + 0.012 * math.sin(math.pi * t) - 0.006 * t
            y = a * math.sqrt(max(0.0, 1 - (x / a) ** 2 - ((z - 0.18) / c) ** 2))
            if cap:  # over the hair cap's fringe, as the blocks were
                y = max(y, 0.1685 * math.sqrt(max(0.0, 1 - (x / 0.1685) ** 2 - ((z - 0.24) / 0.1296) ** 2)) - 0.02)
            y += 0.004
            p.co, p.radius = (x, y, z, 1.0), 0.55 + 0.45 * math.sin(math.pi * (0.25 + 0.75 * t))
    curve.materials.append(_flat(f"{prefix}_browhair", _shade(_rgb(hair), 0.55), 0.55))
    ob = bpy.data.objects.new(f"{prefix}_brow", curve)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = neck


# ---------------------------------------------------------------- hands and shoes


def _hands(prefix: str, skin) -> None:
    obs = bpy.data.objects
    for side in ("L", "R"):
        hand = obs.get(f"{prefix}_hand_{side}")
        if hand is None or hand.parent is None:
            continue
        if hand.data.users == 1:  # a mitten rather than a ball
            from mathutils import Matrix

            hand.data.transform(Matrix.Diagonal((0.86, 0.78, 1.12, 1.0)))
        thumb = W.spheres(f"{prefix}_thumb_{side}", skin, [(0.0, 0.04, -0.475, 0.02, 0.022, 0.027)])
        thumb.parent = hand.parent


def _shoes(prefix: str) -> None:
    obs = bpy.data.objects
    cap = _flat("look_toecap", hex_to_linear("#f1ede6"), 0.5)
    lace = _flat("look_lace", hex_to_linear("#fbfbfb"), 0.6)
    boots = bpy.data.materials.get(f"{prefix}_boots")
    if boots is not None and not boots.get("look_done"):
        boots["look_done"] = True
        b = _bsdf(boots)
        b.inputs["Roughness"].default_value = 0.45
        b.inputs["Coat Weight"].default_value = 0.25
    for side in ("L", "R"):
        hip = obs.get(f"{prefix}_hip_{side}")
        if hip is None:
            continue
        toe = W.spheres(f"{prefix}_toe_{side}", cap, [(0.0, 0.125, -0.742, 0.07, 0.055, 0.04)])
        laces = P._mesh_object(
            f"{prefix}_laces_{side}",
            [(lace, [((0.0, 0.05 - 0.028 * k, -0.674 + 0.003 * k), (0.07, 0.012, 0.012)) for k in range(3)])],
        )
        for ob in (toe, laces):
            ob.parent = hip


# ---------------------------------------------------------------- the body (Dec 19: "even better graphics")


def _loft(rings, top=None, bottom=None, seg: int = 32):
    """A soft closed solid through cross-sections, top to bottom: rings = [(z, rx, ry, y_off, power, folds), ...]
    (power > 2 squares the section off a little, folds = (amplitude, count, phase) for cloth bunching), capped by
    a single point at z top / bottom (None: the first / last ring's z)."""
    bm = bmesh.new()
    loops = []
    for z, rx, ry, yo, pw, folds in rings:
        amp, count, phase = folds or (0.0, 0, 0.0)
        loop = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            c, s_ = math.cos(a), math.sin(a)
            e = 2.0 / pw
            wob = 1.0 + amp * math.sin(count * a + phase + 9.0 * z)
            x = rx * wob * math.copysign(abs(c) ** e, c)
            y = ry * wob * math.copysign(abs(s_) ** e, s_) + yo
            loop.append(bm.verts.new((x, y, z)))
        loops.append(loop)
    for la, lb in zip(loops, loops[1:], strict=False):
        for k in range(seg):
            bm.faces.new((la[k], la[(k + 1) % seg], lb[(k + 1) % seg], lb[k]))
    first, last = rings[0], rings[-1]
    t = bm.verts.new((0.0, first[3], first[0] if top is None else top))
    b = bm.verts.new((0.0, last[3], last[0] if bottom is None else bottom))
    for k in range(seg):
        bm.faces.new((t, loops[0][(k + 1) % seg], loops[0][k]))
        bm.faces.new((b, loops[-1][k], loops[-1][(k + 1) % seg]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _reshape(ob, bm, location=None, scale=None) -> None:
    """Give a body part a new mesh (same object, pivot, materials, modifiers and animation)."""
    if ob is None or ob.type != "MESH":
        bm.free()
        return
    me = bpy.data.meshes.new(f"{ob.name}_look")
    bm.to_mesh(me)
    bm.free()
    for m in ob.data.materials:
        me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob.data = me
    if location is not None:
        ob.location = location
    if scale is not None:
        ob.scale = scale
    if not any(md.type == "SUBSURF" for md in ob.modifiers):
        md = ob.modifiers.new("smooth", "SUBSURF")
        md.levels = md.render_levels = 1


def _torso_rings():
    """A sweater/T-shirt body hanging from the neck: sloping shoulders, a little chest, a waist and a hem."""
    sq, fold = 2.6, (0.012, 7, 0.4)
    return [
        (0.0, 0.088, 0.072, 0.0, 2.0, None),
        (-0.02, 0.13, 0.095, 0.0, 2.2, None),
        (-0.055, 0.195, 0.118, 0.002, sq, None),
        (-0.1, 0.232, 0.133, 0.004, sq, None),
        (-0.16, 0.236, 0.14, 0.008, sq, None),
        (-0.24, 0.222, 0.142, 0.01, 2.5, None),
        (-0.32, 0.204, 0.133, 0.006, 2.4, None),
        (-0.4, 0.19, 0.126, 0.002, 2.3, fold),
        (-0.47, 0.195, 0.128, 0.0, 2.3, fold),
        (-0.53, 0.203, 0.133, 0.0, 2.3, (0.008, 9, 1.0)),
        (-0.56, 0.19, 0.124, 0.0, 2.2, None),
    ]


def _body(prefix: str, uniform: bool) -> None:
    """Shaped clothes instead of a ball and tubes: a sweater body with shoulders, sleeves that taper to a cuff,
    forearms with a wrist, trousers with seat, knees, a bit of bagginess and folds at the ankle, a neck that sits in
    the collar. Every part keeps its object, so walking, digging, sitting and waving move it exactly as before."""
    obs = bpy.data.objects
    _reshape(obs.get(f"{prefix}_torso"), _loft(_torso_rings(), top=-0.006, bottom=-0.575))
    _reshape(
        obs.get(f"{prefix}_pelvis"),
        _loft(
            [
                (0.14, 0.19, 0.124, 0.0, 2.3, None),
                (0.06, 0.2, 0.133, -0.004, 2.3, None),
                (-0.02, 0.197, 0.135, -0.01, 2.3, None),
                (-0.08, 0.17, 0.118, -0.008, 2.2, None),
            ],
            bottom=-0.13,
        ),
        location=(0, 0, 0),
        scale=(1, 1, 1),
    )
    neck = obs.get(f"{prefix}_neck_m")
    if neck is not None:
        _reshape(neck, _loft([(0.11, 0.048, 0.046, 0.0, 2.0, None), (0.0, 0.052, 0.05, 0.0, 2.0, None),
                              (-0.05, 0.058, 0.055, 0.0, 2.0, None)]), location=(0, 0, 0))  # fmt: skip
    for side in ("L", "R"):
        sleeve = [
            (0.03, 0.045, 0.044, 0.0, 2.0, None),
            (0.0, 0.06, 0.058, 0.0, 2.0, None),
            (-0.05, 0.063, 0.06, 0.0, 2.0, None),
            (-0.13, 0.061, 0.059, 0.0, 2.0, (0.02, 5, 0.3)),
            (-0.2, 0.062, 0.06, 0.0, 2.0, (0.025, 6, 1.1)),
            (-0.235, 0.066, 0.063, 0.0, 2.0, None),
        ]
        _reshape(obs.get(f"{prefix}_arm_{side}"), _loft(sleeve, top=0.05, bottom=-0.24))
        forearm = [
            (-0.23, 0.05, 0.05, 0.0, 2.0, None),
            (-0.3, 0.053, 0.051, 0.002, 2.0, None),
            (-0.38, 0.047, 0.044, 0.0, 2.0, None),
            (-0.46, 0.04, 0.036, 0.0, 2.0, None),
            (-0.49, 0.039, 0.035, 0.0, 2.0, None),
        ]
        _reshape(obs.get(f"{prefix}_forearm_{side}"), _loft(forearm, bottom=-0.5), location=(0, 0, 0))
        leg = [
            (0.06, 0.07, 0.07, 0.0, 2.0, None),
            (0.0, 0.094, 0.1, -0.004, 2.0, None),
            (-0.09, 0.096, 0.1, 0.0, 2.0, None),
            (-0.2, 0.089, 0.092, 0.002, 2.0, None),
            (-0.33, 0.08, 0.083, 0.006, 2.0, (0.02, 5, 0.7)),
            (-0.46, 0.078, 0.08, 0.0, 2.0, None),
            (-0.56, 0.081, 0.083, 0.0, 2.0, (0.03, 6, 2.0)),
            (-0.615, 0.085, 0.087, 0.0, 2.0, (0.02, 7, 0.4)),
        ]
        _reshape(obs.get(f"{prefix}_leg_{side}"), _loft(leg, top=0.1, bottom=-0.625))
        hip = obs.get(f"{prefix}_hip_{side}")
        if hip is not None:  # a sock between the trouser and the shoe
            sock = W.cones(f"{prefix}_sock_{side}", _flat("look_sock", hex_to_linear("#f4f1ea"), 0.8),
                           [(0, 0.01, -0.69, 0.046, 0.05, 0.08)], 20)  # fmt: skip
            sock.parent = hip
    torso = obs.get(f"{prefix}_torso")
    if uniform and torso is not None:  # a soldier's shirt: belt and buckle, chest pockets with flaps, epaulettes
        body = bpy.data.materials.get(f"{prefix}_body")
        dark = _flat(f"{prefix}_strap", _shade(_rgb(body), 0.55) if body else hex_to_linear("#2e3a1e"), 0.6)
        brass = P.mat("look_brass", "#c9a227", 0.35, metal=0.9)
        _band(f"{prefix}_belt", dark, torso, -0.5, -0.455, 0.2, sy=0.675, sx=1.0)
        buckle = P._mesh_object(f"{prefix}_buckle", [(brass, [((0, 0.136, -0.5), (0.06, 0.014, 0.05))])])
        pockets = P._mesh_object(
            f"{prefix}_pockets",
            [(body or dark, [((sx * 0.09, 0.132, -0.26), (0.08, 0.016, 0.085)) for sx in (-1, 1)]),
             (dark, [((sx * 0.09, 0.14, -0.19), (0.086, 0.02, 0.028)) for sx in (-1, 1)]
                    + [((sx * 0.2, 0.0, -0.095), (0.07, 0.14, 0.016)) for sx in (-1, 1)])],
        )  # fmt: skip
        buttons = W.spheres(
            f"{prefix}_buttons", brass, [(sx * 0.09, 0.152, -0.205, 0.008, 0.006, 0.008) for sx in (-1, 1)]
        )
        for ob in (buckle, pockets, buttons):
            P._bevel(ob, 0.004) if ob is not buttons else None
            ob.parent = torso


# ---------------------------------------------------------------- one person, everyone


def person(prefix: str) -> None:
    """Everything above on the character built as build_character(prefix, ...)."""
    obs = bpy.data.objects
    neck = obs.get(f"{prefix}_neck")
    head = obs.get(f"{prefix}_head")
    if neck is None or head is None or neck.get("look_done"):
        return
    neck["look_done"] = True
    if obs.get(f"{prefix}_nose") is None:
        F.detail_person(prefix)
    skin = head.active_material
    face = _face_mat(prefix, skin)
    head.material_slots[0].material = face
    nose = obs.get(f"{prefix}_nose")
    if nose is not None:
        nose.material_slots[0].material = face
    _soft_skin(skin)
    _soft_skin(face)
    eye_mat = _eye_mat(prefix, IRIS[_seed(prefix) % len(IRIS)])
    for sx in (-1, 1):
        eye, pupil = obs.get(f"{prefix}_eye_{sx}"), obs.get(f"{prefix}_pupil_{sx}")
        if eye is not None:
            eye.material_slots[0].material = eye_mat
        if pupil is not None:
            pupil.hide_render = pupil.hide_viewport = True
    mouth = obs.get(f"{prefix}_mouth")
    if mouth is not None:
        mouth.hide_render = mouth.hide_viewport = True
        _smile(prefix, neck)
    hair = bpy.data.materials.get(f"{prefix}_hair")
    if hair is not None:
        _hair_mat(hair)
        _brows(prefix, hair, neck)
    body, legs = bpy.data.materials.get(f"{prefix}_body"), bpy.data.materials.get(f"{prefix}_trousers")
    _fabric(body)
    _fabric(legs, 300.0)
    _fabric(bpy.data.materials.get(f"{prefix}_accent"))
    uniform = obs.get(f"{prefix}_helmet") is not None
    _body(prefix, uniform)
    torso = obs.get(f"{prefix}_torso")
    if body is not None and torso is not None:
        trim = _flat(f"{prefix}_trim", _shade(_rgb(body), 0.72), 0.8)
        _fabric(trim, 520.0)
        collar = _collar(f"{prefix}_collar", trim, torso, -0.004)
        collar.scale = (1.3, 1.1, 1.15)
        if not uniform:
            _band(f"{prefix}_hem", trim, torso, -0.56, -0.525, 0.205, sy=0.66, sx=1.0)
        for side in ("L", "R"):
            shoulder = obs.get(f"{prefix}_shoulder_{side}")
            if shoulder is not None:
                _band(f"{prefix}_cuff_{side}", trim, shoulder, -0.252, -0.222, 0.069)
    if legs is not None:
        roll = _flat(f"{prefix}_roll", _shade(_rgb(legs), 0.8), 0.85)
        _fabric(roll, 360.0)
        for side in ("L", "R"):
            hip = obs.get(f"{prefix}_hip_{side}")
            if hip is not None:
                _band(f"{prefix}_rollup_{side}", roll, hip, -0.642, -0.6, 0.091)
    _hands(prefix, skin)
    _shoes(prefix)


def everyone() -> None:
    for ob in list(bpy.data.objects):
        if ob.name.endswith("_neck") and ob.type == "EMPTY":
            person(ob.name[: -len("_neck")])


# ---------------------------------------------------------------- sky and render


def world(
    scene,
    sun_elev: float | None = None,
    sun_rot: float | None = None,
    strength: float = 0.32,
    sun: float = 3.4,
    sun_dir=(55, -35),
    angle: float = 4.0,
) -> None:
    """A physically based sky (Nishita, its own sun disc off) and a soft warm sun lamp pointing the same way.
    sun_dir is worlds.sky's (tilt from straight down, turn) in degrees, so world(scene, sun=2.6, sun_dir=(55, -35))
    replaces worlds.sky(scene, low, high, sun=2.6, sun_dir=(55, -35)); sun_elev / sun_rot override it."""
    from render_engines.core.blender.scene import set_sky

    for ob in list(bpy.data.objects):
        if ob.name.startswith("w_sun") and ob.type == "LIGHT":
            bpy.data.objects.remove(ob, do_unlink=True)
    tilt = 90.0 - sun_elev if sun_elev is not None else sun_dir[0]
    turn = sun_rot if sun_rot is not None else sun_dir[1]
    a, b = math.radians(tilt), math.radians(turn)
    towards = (math.sin(a) * math.sin(b), -math.sin(a) * math.cos(b))  # where the sun is, seen from above
    sky, _ = set_sky(
        scene,
        90.0 - tilt,
        math.degrees(math.atan2(towards[1], towards[0])) - 90.0,
        strength=strength,
        air=1.0,
        dust=0.6,
    )
    del sky
    s = bpy.data.objects.new("w_sun", bpy.data.lights.new("w_sun", "SUN"))
    s.data.energy, s.data.angle, s.data.color = sun, math.radians(angle), (1.0, 0.94, 0.84)
    s.rotation_euler = (a, 0, b)
    scene.collection.objects.link(s)


def polish(scene, bloom: float = 0.6, vignette: float = 0.12, saturation: float = 1.07) -> None:
    """Fewer fireflies (indirect light clamped), deeper glass and water, a slightly sharper pixel filter, and,
    when nothing else uses the compositor, a little bloom on bright lamps, a touch more colour and a soft vignette."""
    c = scene.cycles
    c.sample_clamp_indirect = 8.0
    c.glossy_bounces = max(c.glossy_bounces, 3)
    c.transmission_bounces = max(c.transmission_bounces, 6)
    c.transparent_max_bounces = max(c.transparent_max_bounces, 8)
    c.filter_width = 1.2
    if scene.render.use_motion_blur:
        scene.render.motion_blur_shutter = 0.5
    if scene.use_nodes and scene.node_tree and len(scene.node_tree.nodes) > 2:
        return  # a module already grades this scene: leave its compositor alone

    def put(node, name: str, value) -> None:
        if name in node.inputs:  # Blender 4.5: options are input sockets
            node.inputs[name].default_value = value

    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    layers = tree.nodes.new("CompositorNodeRLayers")
    out = tree.nodes.new("CompositorNodeComposite")
    img = layers.outputs["Image"]
    if bloom > 0:
        glare = tree.nodes.new("CompositorNodeGlare")
        glare.glare_type, glare.quality = "FOG_GLOW", "MEDIUM"
        put(glare, "Threshold", 1.0)
        put(glare, "Strength", 0.4 * bloom)
        put(glare, "Size", 0.55)
        tree.links.new(img, glare.inputs["Image"])
        img = glare.outputs["Image"]
    if saturation != 1.0:
        hsv = tree.nodes.new("CompositorNodeHueSat")
        put(hsv, "Saturation", saturation)
        tree.links.new(img, hsv.inputs["Image"])
        img = hsv.outputs["Image"]
    if vignette > 0:
        mask = tree.nodes.new("CompositorNodeEllipseMask")
        put(mask, "Size", (1.0, 1.0))
        blur = tree.nodes.new("CompositorNodeBlur")
        blur.filter_type = "FAST_GAUSS"
        px = 0.22 * max(scene.render.resolution_x, scene.render.resolution_y) * scene.render.resolution_percentage / 100
        put(blur, "Size", (px, px))
        tree.links.new(mask.outputs["Mask"], blur.inputs["Image"])
        dark = tree.nodes.new("CompositorNodeMapRange")
        for name, v in (("From Min", 0.0), ("From Max", 1.0), ("To Min", 1.0 - vignette), ("To Max", 1.0)):
            put(dark, name, v)
        tree.links.new(blur.outputs["Image"], dark.inputs["Value"])
        mul = tree.nodes.new("CompositorNodeMixRGB")
        mul.blend_type = "MULTIPLY"
        mul.inputs[0].default_value = 1.0
        tree.links.new(img, mul.inputs[1])
        tree.links.new(dark.outputs["Value"], mul.inputs[2])
        img = mul.outputs["Image"]
    tree.links.new(img, out.inputs["Image"])


# ---------------------------------------------------------------- faces that act (Dec 20: "mejora las personitas")

EXPRESSIONS = ("smile", "surprise", "laugh", "worried", "focus")


def _open_mouth(prefix: str):
    ob = bpy.data.objects.get(f"{prefix}_omouth")
    if ob is None:
        neck = bpy.data.objects.get(f"{prefix}_neck")
        if neck is None:
            return None
        inside = _flat("look_mouth_inside", hex_to_linear("#4a1414"), 0.5)
        ob = W.spheres(f"{prefix}_omouth", inside, [(0, 0, 0, 0.021, 0.012, 0.026)])
        ob.parent = neck
        ob.location = (0, 0.128, 0.112)
        ob.scale = (0.001, 0.001, 0.001)
    return ob


def expression(prefix: str, frame: int, kind: str = "smile", hold: int = 0) -> None:
    """Change a face from `frame` (after look.person ran on it): a smile, a surprised O mouth with raised brows,
    a big open laugh, a worried look (brows up in the middle, small mouth), a focused look (brows down, lips
    pressed). hold > 0 goes back to a smile after hold frames."""
    smile, brow, mouth = (bpy.data.objects.get(f"{prefix}_{n}") for n in ("smile", "brow", "omouth"))
    mouth = mouth or _open_mouth(prefix)
    if smile is None or brow is None or mouth is None:
        return
    shapes = {  # smile scale, open mouth scale, brow lift (m) and brow tilt (rad)
        "smile": ((1, 1, 1), (0.001, 0.001, 0.001), 0.0),
        "surprise": ((0.001, 0.001, 0.001), (1.0, 1.0, 1.1), 0.016),
        "laugh": ((1.15, 1, 1.1), (1.5, 1.0, 0.75), 0.008),
        "worried": ((0.55, 1, 0.6), (0.001, 0.001, 0.001), 0.012),
        "focus": ((0.7, 1, 0.35), (0.001, 0.001, 0.001), -0.008),
    }
    s_scale, m_scale, lift = shapes.get(kind, shapes["smile"])
    base = brow.get("look_z", brow.location.z)
    brow["look_z"] = base
    for f, (ss, ms, lz) in ((frame, (s_scale, m_scale, lift)),) + (
        ((frame + hold, shapes["smile"]),) if hold > 0 else ()
    ):
        if f - 3 > 0 and not (smile.animation_data and smile.animation_data.action):
            for ob, v in ((smile, (1, 1, 1)), (mouth, mouth.scale[:]), (brow, None)):
                if v is not None:
                    ob.keyframe_insert("scale", frame=max(1, f - 3))
            brow.keyframe_insert("location", frame=max(1, f - 3))
        smile.scale = ss
        smile.keyframe_insert("scale", frame=f)
        mouth.scale = ms
        mouth.keyframe_insert("scale", frame=f)
        brow.location.z = base + lz
        brow.keyframe_insert("location", frame=f)
