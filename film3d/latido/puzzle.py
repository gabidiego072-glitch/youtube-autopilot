"""The set of latido: the pieces (thick, with rounded edges), their enamel, the light and the dark under them."""

import math
from pathlib import Path

import bpy
import numpy as np

from film3d.lib import kit as K
from film3d.latido import score as T

HERE = Path(__file__).parent
V = K.V
H = T.THICK


def normals(p):
    """Unit vectors that point inside a closed outline that runs against the clock."""
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    return np.stack([-t[:, 1], t[:, 0]], 1)


def round_edge(b, top=True, n=5):
    """(inset, height under the top) of a quarter of a circle, from the wall to the top."""
    a = np.linspace(0, math.pi / 2, n + 1)
    return [(b * (1 - math.cos(x)), -b * (1 - math.sin(x))) for x in a]


def slab(name, outline, centre, mats, bevel=0.032):
    """One piece: outline in the coordinates of the puzzle, origin in the middle of its thickness. Material 0 is the side
    with the drawing, 1 the red back."""
    p = np.asarray(outline, float)
    if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) < 0:
        p = p[::-1]
    p = p + normals(p) * 0.0085  # the cut
    nn = normals(p)
    prof = [(d, H / 2 + z) for d, z in round_edge(bevel)]
    prof = [(d, -z) for d, z in reversed(prof)] + [(0, 0.0)] + prof
    prof = [(bevel + 0.006, -H / 2)] + prof + [(bevel + 0.006, H / 2)]
    n = len(p)
    vs = np.concatenate([np.c_[p + nn * d - centre, np.full(n, z)] for d, z in prof])
    uv = np.concatenate([p + nn * d for d, _ in prof]) / T.SPAN + 0.5
    fs, mi = [], []
    for r in range(len(prof) - 1):
        m = 1 if prof[r + 1][1] <= 0 else 0
        for i in range(n):
            j = (i + 1) % n
            fs.append((r * n + i, r * n + j, (r + 1) * n + j, (r + 1) * n + i))
            mi.append(m)
    fs.append(tuple(range(n))[::-1])
    mi.append(1)
    e = (len(prof) - 1) * n
    fs.append(tuple(range(e, e + n)))
    mi.append(0)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs.tolist(), [], fs)
    me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", [len(f) == 4 for f in fs])  # (the big flat faces stay flat)
    la = me.uv_layers.new(name="home")
    vi = np.empty(len(me.loops), "i4")
    me.loops.foreach_get("vertex_index", vi)
    la.data.foreach_set("uv", uv[vi].ravel())
    for m in mats:
        me.materials.append(m)
    me.update()
    return me


def enamel(name, back=False, white="#fdf8ef", red="#c0061c", rough=0.12):
    """Glossy enamel. The front has the heart. Two properties of each object: `glow` lights the red from inside and
    `tone` makes it a little lighter or darker than its neighbours."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links.new
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.04
    b.inputs["Emission Color"].default_value = (1.0, 0.006, 0.004, 1)

    def attr(n):
        at = N.new("ShaderNodeAttribute")
        at.attribute_type, at.attribute_name = "OBJECT", n
        return at.outputs["Fac"]

    gl = N.new("ShaderNodeMath")
    gl.operation, gl.inputs[1].default_value = "MULTIPLY", 1.0
    L(attr("glow"), gl.inputs[0])
    L(gl.outputs[0], b.inputs["Emission Strength"])
    hs = N.new("ShaderNodeHueSaturation")
    hs.inputs["Color"].default_value = (*K.lin(red), 1)
    L(attr("tone"), hs.inputs["Value"])
    L(hs.outputs[0], b.inputs["Base Color"])
    if back:
        return m
    mr = heart_mask(nt)
    mx = N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["A"].default_value, mx.inputs["B"].default_value = (*K.lin(white), 1), (*K.lin(red), 1)
    L(mr, mx.inputs["Factor"])
    L(mx.outputs["Result"], hs.inputs["Color"])
    L(mr, gl.inputs[1])
    return m


def heart_mask(nt, soft=0.006, uv="home"):
    """1 inside the heart, 0 outside, with a sharp edge at any distance."""
    N, L = nt.nodes, nt.links.new
    co, im, mr = N.new("ShaderNodeUVMap"), N.new("ShaderNodeTexImage"), N.new("ShaderNodeMapRange")
    co.uv_map = uv
    im.image = bpy.data.images.load(str(HERE / "heart.png"), check_existing=True)
    im.image.colorspace_settings.name = "Non-Color"
    im.interpolation, im.extension = "Cubic", "EXTEND"
    L(co.outputs[0], im.inputs["Vector"])
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.5 - soft / 2, 0.5 + soft / 2
    L(im.outputs["Color"], mr.inputs["Value"])
    return mr.outputs[0]


def ember():
    """The light under the heart: it is seen through the cuts while the heart is whole, and it comes out when it bursts.
    front = how far it has spread (units of the heart), power = how strong."""
    me = bpy.data.meshes.new("ember")
    h = T.SPAN / 2
    me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
    la = me.uv_layers.new(name="home")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        la.data[i].uv = c
    m = bpy.data.materials.new("ember")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links.new
    N.clear()
    em, o = N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial")

    def attr(n):
        at = N.new("ShaderNodeAttribute")
        at.attribute_type, at.attribute_name = "OBJECT", n
        return at.outputs["Fac"]

    def math_(op, x, y):
        k = N.new("ShaderNodeMath")
        k.operation = op
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                k.inputs[i].default_value = v
            else:
                L(v, k.inputs[i])
        return k.outputs[0]

    co, ln, mr, rgb = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeVectorMath"), N.new("ShaderNodeMapRange"), N.new("ShaderNodeCombineXYZ")
    ln.operation = "LENGTH"
    L(co.outputs["Object"], ln.inputs[0])
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.8
    L(math_("SUBTRACT", attr("front"), ln.outputs["Value"]), mr.inputs["Value"])
    heat = math_("MULTIPLY", math_("MULTIPLY", mr.outputs[0], attr("power")), heart_mask(nt, 0.3))
    # it cools like iron: yellow, orange, red, out
    for i, (g, e) in enumerate(((5.2, 1.6), (2.1, 2.8), (0.34, 4.5))):
        L(math_("MULTIPLY", math_("POWER", heat, e), g), rgb.inputs[i])
    L(rgb.outputs[0], em.inputs["Color"])
    L(em.outputs[0], o.inputs[0])
    me.materials.append(m)
    ob = K.link(bpy.data.objects.new("ember", me))
    ob["front"], ob["power"] = 0.0, 0.0
    return ob


def world(strength=1.0):
    """A studio without walls: bright and soft high up behind, dark in front, and nothing at all under the puzzle."""
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    N, L = nt.nodes, nt.links.new
    bg = N["Background"]
    tc, sp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ")
    L(tc.outputs["Generated"], sp.inputs[0])

    def spot(direction, a, z, v):
        """v in this direction, fading from the cosine z to the cosine a."""
        dt, mr = N.new("ShaderNodeVectorMath"), N.new("ShaderNodeMapRange")
        dt.operation, dt.inputs[1].default_value = "DOT_PRODUCT", V(direction).normalized()
        L(tc.outputs["Generated"], dt.inputs[0])
        L(dt.outputs["Value"], mr.inputs["Value"])
        mr.interpolation_type = "SMOOTHERSTEP"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = a, z
        mr.inputs["To Max"].default_value = v
        return mr.outputs[0]

    tot = spot((0, 0, 1), -0.2, 1.0, 0.10 * strength)
    # what flat enamel mirrors (behind, 15 to 50 degrees from straight up) is dark, so the red is deep; the lights wait
    # just outside, and flash when a piece tilts
    for d, a, z, v in (((0, -0.02, 1), 0.955, 0.992, 1.7), ((0.0, 1.0, 0.24), 0.80, 0.97, 1.6), ((-1, 0.25, 0.75), 0.80, 1.0, 2.0), ((1, 0.15, 0.65), 0.80, 1.0, 1.3), ((0, -1, 0.4), 0.7, 1.0, 0.7)):
        ad = N.new("ShaderNodeMath")
        L(tot, ad.inputs[0])
        L(spot(d, a, z, v * strength), ad.inputs[1])
        tot = ad.outputs[0]
    up, mu = N.new("ShaderNodeMath"), N.new("ShaderNodeMath")
    up.operation, up.inputs[1].default_value, mu.operation = "GREATER_THAN", 0.0, "MULTIPLY"
    L(sp.outputs["Z"], up.inputs[0])
    L(up.outputs[0], mu.inputs[0])
    L(tot, mu.inputs[1])
    L(mu.outputs[0], bg.inputs["Strength"])
    bg.inputs["Color"].default_value = (*K.lin("#fff4ea"), 1)


def lights():
    """One window on the left, low enough that no flat piece mirrors it: it draws the edges and the shadows."""
    K.area("key", (-13.0, 4.5, 12.5), (0, 0, 0), 3.4, 5200, "#fff6ea", "SQUARE")


def build():
    front, back = enamel("front"), enamel("back", back=True)
    me = [slab(f"p{i}", T.turn(o["p"]), T.C[i], (front, back)) for i, o in enumerate(T.D["pieces"])]
    me.append(slab("mid", T.turn(T.D["mid"]), np.zeros(2), (front, back)))
    obs = {}
    for lev in ("old", "now", "new"):
        obs[lev] = []
        for i, m in enumerate(me):
            ob = K.link(bpy.data.objects.new(f"{lev}{i}", m))
            ob.rotation_mode = "QUATERNION"
            ob["glow"], ob["tone"] = 0.0, float(T.TONE[i])
            obs[lev].append(ob)
    world()
    lights()
    return obs, ember()
