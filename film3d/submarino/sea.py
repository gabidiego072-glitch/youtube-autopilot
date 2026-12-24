"""Under the sea: water that hides what is far, moving light on the sand, the outside of the submarine, rocks, corals,
kelp, fish, bubbles, the ship that passes above and its depth charges. Axes of the submarine as inside it (bow at +y)."""

from __future__ import annotations

import math
import random

import bpy
import numpy as np

from film3d.lib import kit as K
from film3d.submarino import boat as T

V, FAR = K.V, T.FAR
SO = V((80, 0, 0))  # where the outside lives; the seabed is at z = -1.45 there
BED = -1.45
SURF = 21.0  # height of the surface over it
IN = V((0, 0, 0))


# ---------------------------------------------------------------- water


def water_group():
    """Shader in, shader out: the farther from the camera, the more it becomes the colour of the water behind it."""
    g = bpy.data.node_groups.get("SEA")
    if g:
        return g
    g = bpy.data.node_groups.new("SEA", "ShaderNodeTree")
    g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Tint", in_out="INPUT", socket_type="NodeSocketColor")
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    N = lambda t, n=None: _new(g, t, n)  # noqa: E731
    gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
    geo, sep, mr, ramp = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMapRange"), N("ShaderNodeValToRGB")
    g.links.new(geo.outputs["Incoming"], sep.inputs[0])
    g.links.new(sep.outputs["Z"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 1, -1
    el = ramp.color_ramp.elements
    stops = ((0.0, "#01131f"), (0.42, "#04364f"), (0.53, "#086a8c"), (0.70, "#1b9dbf"), (0.86, "#5fd6e2"), (1.0, "#c9fbf4"))
    while len(el) < len(stops):
        el.new(0.5)
    for e, (p, c) in zip(el, stops, strict=False):
        e.position, e.color = p, (*K.lin(c), 1)
    g.links.new(mr.outputs[0], ramp.inputs[0])
    day = N("ShaderNodeValue", "day")
    day.outputs[0].default_value = 1.0
    em = N("ShaderNodeEmission")
    g.links.new(ramp.outputs[0], em.inputs[0])
    g.links.new(day.outputs[0], em.inputs[1])
    # how much water there is in between
    cd, d1, d2, d3, d4 = N("ShaderNodeCameraData"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath")
    see = N("ShaderNodeValue", "see")
    see.outputs[0].default_value = 24.0
    d1.operation, d2.operation, d3.operation, d4.operation = "DIVIDE", "POWER", "EXPONENT", "SUBTRACT"
    d2.inputs[1].default_value, d4.inputs[0].default_value = 1.35, 1.0
    g.links.new(cd.outputs["View Distance"], d1.inputs[0])
    g.links.new(see.outputs[0], d1.inputs[1])
    g.links.new(d1.outputs[0], d2.inputs[0])
    neg = N("ShaderNodeMath")
    neg.operation, neg.inputs[1].default_value = "MULTIPLY", -1
    g.links.new(d2.outputs[0], neg.inputs[0])
    g.links.new(neg.outputs[0], d3.inputs[0])
    g.links.new(d3.outputs[0], d4.inputs[1])
    # the net of light that the waves draw on whatever looks up
    tm, vo, nz, mp, add = N("ShaderNodeValue", "time"), N("ShaderNodeTexVoronoi"), N("ShaderNodeTexNoise"), N("ShaderNodeMapping"), N("ShaderNodeVectorMath")
    mp.inputs["Scale"].default_value = (0.55, 0.55, 0.16)
    g.links.new(geo.outputs["Position"], mp.inputs[0])
    # flat pattern, time as the third axis (a smooth 4D one costs ten times more on every hit)
    s2, c2 = N("ShaderNodeSeparateXYZ"), N("ShaderNodeCombineXYZ")
    g.links.new(mp.outputs[0], s2.inputs[0])
    for q in "XY":
        g.links.new(s2.outputs[q], c2.inputs[q])
    g.links.new(tm.outputs[0], c2.inputs["Z"])
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.1, 1
    g.links.new(c2.outputs[0], nz.inputs["Vector"])
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = (0.75, 0.75, 0.0)
    g.links.new(nz.outputs["Color"], add.inputs[0])
    g.links.new(c2.outputs[0], add.inputs[2])
    g.links.new(add.outputs[0], vo.inputs["Vector"])
    pw, ns, up, mu, mu2 = N("ShaderNodeMath"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath")
    pw.operation, pw.inputs[1].default_value = "POWER", 5.0
    g.links.new(vo.outputs["Distance"], pw.inputs[0])
    g.links.new(geo.outputs["Normal"], ns.inputs[0])
    up.operation, up.inputs[1].default_value = "MAXIMUM", 0.0
    g.links.new(ns.outputs["Z"], up.inputs[0])
    mu.operation = mu2.operation = "MULTIPLY"
    g.links.new(pw.outputs[0], mu.inputs[0])
    g.links.new(up.outputs[0], mu.inputs[1])
    ca = N("ShaderNodeValue", "net")
    ca.outputs[0].default_value = 7.0
    g.links.new(mu.outputs[0], mu2.inputs[0])
    g.links.new(ca.outputs[0], mu2.inputs[1])
    e2, a1, mx = N("ShaderNodeEmission"), N("ShaderNodeAddShader"), N("ShaderNodeMixShader")
    g.links.new(gi.outputs["Tint"], e2.inputs[0])
    g.links.new(mu2.outputs[0], e2.inputs[1])
    g.links.new(gi.outputs["Shader"], a1.inputs[0])
    g.links.new(e2.outputs[0], a1.inputs[1])
    g.links.new(d4.outputs[0], mx.inputs[0])
    g.links.new(a1.outputs[0], mx.inputs[1])
    g.links.new(em.outputs[0], mx.inputs[2])
    g.links.new(mx.outputs[0], go.inputs[0])
    return g


def _new(g, t, n=None):
    q = g.nodes.new(t)
    if n:
        q.name = n
    return q


def wet(m, net=1.0):
    """Puts a material under water."""
    nt = m.node_tree
    if "sea" in nt.nodes:
        return m
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    q = nt.nodes.new("ShaderNodeGroup")
    q.name, q.node_tree = "sea", water_group()
    nt.links.new(src, q.inputs["Shader"])
    tint = (0.5, 0.5, 0.5, 1)
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b and net:
        s = b.inputs["Base Color"]
        if s.is_linked:
            nt.links.new(s.links[0].from_socket, q.inputs["Tint"])
        else:
            q.inputs["Tint"].default_value = s.default_value
    else:
        q.inputs["Tint"].default_value = (0, 0, 0, 1) if not net else tint
    nt.links.new(q.outputs[0], out.inputs["Surface"])
    return quiet(m)


def quiet(m):
    """Its glow is only seen: with millions of shining triangles Cycles would spend the day choosing lamps."""
    m.cycles.emission_sampling = "NONE"
    return m


def wmat(name, *a, **k):
    return wet(K.mat("w_" + name, *a, **k))


def additive(name, colour, strength, fade):
    """Light in the water (beams, rings): adds itself to what is behind. fade: 'beam', 'ray' or 'ring'."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = lambda t: nt.nodes.new(t)  # noqa: E731
    tr, em, ad, out, uv, sep, p1, mu = N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeAddShader"), N("ShaderNodeOutputMaterial"), N("ShaderNodeAttribute"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath"), N("ShaderNodeMath")
    em.name = "em"
    em.inputs[0].default_value = (*K.lin(colour), 1)
    uv.attribute_name = "uvw"
    nt.links.new(uv.outputs["Vector"], sep.inputs[0])
    k = N("ShaderNodeValue")
    k.name, k.outputs[0].default_value = "k", strength
    if fade == "beam":  # y: 0 at the lamp .. 1 at the end; soft at the rim
        lw, f2 = N("ShaderNodeLayerWeight"), N("ShaderNodeMath")
        lw.inputs[0].default_value = 0.5
        f2.operation, f2.inputs[1].default_value = "POWER", 1.6
        inv = N("ShaderNodeMath")
        inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
        nt.links.new(lw.outputs["Facing"], inv.inputs[1])
        nt.links.new(inv.outputs[0], f2.inputs[0])
        rim = f2.outputs[0]
        p1.operation, p1.inputs[1].default_value = "POWER", 2.0
        i2 = N("ShaderNodeMath")
        i2.operation, i2.inputs[0].default_value = "SUBTRACT", 1.0
        nt.links.new(sep.outputs["Y"], i2.inputs[1])
        nt.links.new(i2.outputs[0], p1.inputs[0])
    else:  # x: across, bright in the middle; y: along
        mr = N("ShaderNodeValToRGB")
        el = mr.color_ramp.elements
        el[0].position, el[0].color = 0.0, (0, 0, 0, 1)
        el[1].position, el[1].color = 1.0, (0, 0, 0, 1)
        el.new(0.5).color = (1, 1, 1, 1)
        mr.color_ramp.interpolation = "EASE"
        nt.links.new(sep.outputs["X"], mr.inputs[0])
        rim = mr.outputs[0]
        p1.operation, p1.inputs[1].default_value = "POWER", 1.2 if fade == "ray" else 0.0
        nt.links.new(sep.outputs["Y"], p1.inputs[0])
    mu.operation = "MULTIPLY"
    nt.links.new(rim, mu.inputs[0])
    nt.links.new(p1.outputs[0], mu.inputs[1])
    m2 = N("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(mu.outputs[0], m2.inputs[0])
    nt.links.new(k.outputs[0], m2.inputs[1])
    nt.links.new(m2.outputs[0], em.inputs[1])
    nt.links.new(tr.outputs[0], ad.inputs[0])
    nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs[0])
    return quiet(m)


def uvgrid(name, fn, nu, nv, material, parent=None):
    """A sheet that carries its (u, v) for the additive materials; it neither shades nor hides."""
    o = K.sheet(name, fn, nu, nv, material, parent, sub=0)
    a = o.data.attributes.new("uvw", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", np.array([(i / nu, j / nv, 0) for j in range(nv + 1) for i in range(nu + 1)], np.float32).ravel())
    for q in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission"):
        setattr(o, q, False)
    return o


def smoke(name, colour, rough=1.0, soft=1.7, ns=2.2):
    """Soft puffs: a ball that fades towards its rim and has holes."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = lambda t: nt.nodes.new(t)  # noqa: E731
    di, tr, mx, out, lw, pw, nz, tc, mr, mu, al, m3 = N("ShaderNodeBsdfDiffuse"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial"), N("ShaderNodeLayerWeight"), N("ShaderNodeMath"), N("ShaderNodeTexNoise"), N("ShaderNodeTexCoord"), N("ShaderNodeMapRange"), N("ShaderNodeMath"), N("ShaderNodeAttribute"), N("ShaderNodeMath")
    di.inputs[0].default_value = (*K.lin(colour), 1)
    lw.inputs[0].default_value = 0.5
    inv = N("ShaderNodeMath")
    inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw.operation, pw.inputs[1].default_value = "POWER", soft
    nt.links.new(inv.outputs[0], pw.inputs[0])
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = ns, 5
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.30, 0.62
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    mu.operation = m3.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], mu.inputs[0])
    nt.links.new(mr.outputs[0], mu.inputs[1])
    al.attribute_type, al.attribute_name = "OBJECT", "a"  # each puff has its own opacity
    nt.links.new(mu.outputs[0], m3.inputs[0])
    nt.links.new(al.outputs["Fac"], m3.inputs[1])
    nt.links.new(m3.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    q = nt.nodes.new("ShaderNodeGroup")
    q.name, q.node_tree = "sea", water_group()
    q.inputs["Tint"].default_value = (0, 0, 0, 1)
    nt.links.new(di.outputs[0], q.inputs["Shader"])
    nt.links.new(q.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return quiet(m)


def puff(name, material, seed, parent=None):
    o = K.ball(name, 1.0, FAR, material, parent, seg=32)
    c = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", c)
    c = c.reshape(-1, 3)
    d = 1 + 0.16 * np.sin(c[:, 0] * 3.1 + seed) + 0.14 * np.sin(c[:, 1] * 3.7 + seed * 2) + 0.12 * np.sin(c[:, 2] * 4.3 + seed * 3) + 0.06 * np.sin(c @ np.array([7.0, 6, 8]) + seed)
    o.data.vertices.foreach_set("co", (c * d[:, None]).astype(np.float32).ravel())
    o["a"] = 1.0
    o.visible_shadow = False
    return o


def bubble_mat(name="bubm", glow_=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = lambda t: nt.nodes.new(t)  # noqa: E731
    tr, gl, em, ad, mx, fr, out = N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeEmission"), N("ShaderNodeAddShader"), N("ShaderNodeMixShader"), N("ShaderNodeLayerWeight"), N("ShaderNodeOutputMaterial")
    tr.inputs[0].default_value = (0.93, 0.99, 1.0, 1)
    gl.inputs["Roughness"].default_value = 0.05
    em.inputs[0].default_value, em.inputs[1].default_value = (*K.lin("#bff4ff"), 1), 0.55 + glow_
    fr.inputs[0].default_value = 0.42
    pw = N("ShaderNodeMath")
    pw.operation, pw.inputs[1].default_value = "POWER", 1.7
    nt.links.new(fr.outputs["Facing"], pw.inputs[0])
    nt.links.new(gl.outputs[0], ad.inputs[0])
    nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(ad.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return quiet(m)


class Swarm:
    """Many copies of a small mesh in one object, placed with numpy: bubbles, drops, fish."""

    def __init__(self, name, verts, faces, n, material, flat=False):
        self.v, self.n = np.asarray(verts, float), n
        m = len(self.v)
        me = bpy.data.meshes.new(name)
        me.from_pydata(np.zeros((n * m, 3)).tolist(), [], [tuple(q + i * m for q in f) for i in range(n) for f in faces])
        if not flat:
            K.smooth(me)
        for mt in material if isinstance(material, (list, tuple)) else (material,):
            me.materials.append(mt)
        self.ob = K.link(bpy.data.objects.new(name, me))
        self.ob.visible_shadow = False

    def set(self, pos, size, frames=None, verts=None):
        """pos (k,3), size (k,) or (k,3); frames (k,3,3) with the axes as columns; the rest are hidden."""
        k = min(len(pos), self.n)
        c = np.full((self.n, len(self.v), 3), -500.0)
        if k:
            v = self.v[None] if verts is None else verts[:k]
            s = np.asarray(size, float)[:k]
            v = v * (s[:, None, None] if s.ndim == 1 else s[:, None, :])
            if frames is not None:
                v = np.einsum("kij,kvj->kvi", np.asarray(frames)[:k], v)
            c[:k] = v + np.asarray(pos, float)[:k, None]
        self.ob.data.vertices.foreach_set("co", c.astype(np.float32).ravel())
        self.ob.data.update()


def ico(sub=2):
    import bmesh

    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    bm.verts.ensure_lookup_table()
    v, f = [tuple(x.co) for x in bm.verts], [tuple(x.index for x in p.verts) for p in bm.faces]
    bm.free()
    return v, f


# ---------------------------------------------------------------- the submarine from outside


def paint(sub):
    """Ochre above, red keel, a cream line in between."""
    m = K.scan("w_hull", "painted_plaster_wall", 3.2, tint="#ffc018", fallback="#d9982a", rough=0.40, bump=0.5, coat=0.35)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    old = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
    tc, sep, rp, mx = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeMix")
    tc.object = sub
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -1.5, 3.5
    el = rp.color_ramp.elements
    rp.color_ramp.interpolation = "CONSTANT"
    el[0].position, el[0].color = 0.0, (*K.lin("#e0452e"), 1)
    el[1].position, el[1].color = 0.345, (1, 1, 1, 1)
    e = el.new(0.315)
    e.color = (1.0, 1.7, 4.5, 1)
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], rp.inputs[0])
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 1.0
    if old:
        nt.links.new(old, mx.inputs["A"])
    else:
        mx.inputs["A"].default_value = (*K.lin("#d9982a"), 1)
    nt.links.new(rp.outputs[0], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return wet(m)


def plate(name, y, r, th, material, holes, parent):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", th / 2
    for x, z, q in [(0, T.Z0, r), *holes]:
        sp = cu.splines.new("POLY")
        pts = [(x + q * math.cos(a), z + q * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
        sp.points.add(len(pts) - 1)
        for w, p in zip(sp.points, pts, strict=True):
            w.co = (*p, 0, 1)
        sp.use_cyclic_u = True
    ob = K.link(bpy.data.objects.new(name, cu))
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    me.transform(K.Matrix.Translation((0, y, 0)) @ K.Matrix.Rotation(math.radians(90), 4, "X"))
    me.materials.clear()
    me.materials.append(material)
    return K.link(bpy.data.objects.new(name, me), parent)


BOWY = 3.42


def metals():
    return wmat("brass", "#e09a30", 0.32, metal=0.55, coat=0.3), wmat("dark", "#20262c", 0.5), wmat("red", "#c22a1e", 0.35, coat=0.4), wmat("grey", "#7c8a90", 0.4, metal=0.3)


def submarine(r):
    s = K.empty("sub", SO)
    p = paint(s)
    brass, dark, red, grey = metals()
    ax = (-math.pi / 2, 0, 0)
    c = (0, 0, T.Z0)
    K.lathe("hullx", [(0.05, -7.6), (0.30, -7.5), (0.62, -6.7), (1.25, -5.5), (1.90, -4.1), (2.25, -2.7), (2.36, -1.0), (2.36, 1.2), (2.30, 2.2), (2.18, 2.9), (2.02, 3.32), (1.93, 3.44)], c, p, s, seg=64, rot=ax)
    plate("bowx", BOWY, 1.95, 0.08, p, [(T.PORT.x, T.PORT.z, T.PR), (T.TUBE.x, T.TUBE.z, 0.27), (-T.TUBE.x, T.TUBE.z, 0.27)], s)
    K.tube("bowring", [(1.97 * math.cos(a), BOWY, T.Z0 + 1.97 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], 0.075, brass, s, cyclic=True)
    for y in (-4.1, -2.7, -1.0, 1.2, 2.55):  # bands with rivets
        q = {-4.1: 1.90, -2.7: 2.25, -1.0: 2.36, 1.2: 2.36, 2.55: 2.25}[y]
        K.tube("band", [(q * math.cos(a), y, T.Z0 + q * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], 0.035, p, s, cyclic=True)
        for a in np.linspace(0, 2 * math.pi, 40, endpoint=False):
            for dy in (-0.12, 0.12):
                K.ball("rv", 0.034, (q * math.cos(a), y + dy, T.Z0 + q * math.sin(a)), brass, s, seg=10)
    for a in np.linspace(0, 2 * math.pi, 30, endpoint=False):
        K.ball("rv", 0.036, (1.78 * math.cos(a), BOWY + 0.04, T.Z0 + 1.78 * math.sin(a)), brass, s, seg=10)
    # the round window, the tubes and their doors
    T.ring("portx", T.PR - 0.02, 0.17, 0.10, (T.PORT.x, BOWY + 0.03, T.PORT.z), brass, s, bolts=16, bolt=dark, rot=(-90, 0, 0), h=0.07)
    gl = K.lathe("panex", [(0, 0), (T.PR, 0)], (T.PORT.x, BOWY - 0.02, T.PORT.z), T.glass(), s, rot=(math.pi / 2, 0, 0), seg=48)
    gl.visible_shadow = False
    for k in (-1, 1):
        T.ring("tubx", 0.25, 0.10, 0.10, (k * T.TUBE.x, BOWY + 0.03, T.TUBE.z), grey, s, bolts=8, bolt=dark, rot=(-90, 0, 0), h=0.05)
        q = K.lathe("tubxi", [(0.27, 0.0), (0.27, -1.0), (0, -1.0)], (k * T.TUBE.x, BOWY, T.TUBE.z), dark, s, rot=ax, seg=32)
        q.modifiers.clear()
        cap_ = K.empty("tubcap", (k * (T.TUBE.x + 0.30), BOWY + 0.12, T.TUBE.z), s)
        K.lathe("tubcapl", [(0, 0.10), (0.16, 0.08), (0.29, 0.03), (0.31, 0.0), (0, -0.02)], (-k * 0.30, 0, 0), red, cap_, rot=ax, seg=36)
        if k > 0:
            r["xcap"] = cap_
    # a glimpse of the room behind the window
    teal, warm = K.mat("xteal", "#e8c89a", 0.6), K.glow("xwarm", "#ffbe72", 6)
    q = K.lathe("xroom", [(1.9, 3.3), (1.95, 1.2), (0.0, 1.1)], c, teal, s, seg=40, rot=ax)
    q.modifiers.clear()
    for x, z, rr in ((-0.7, 2.3, 0.07), (0.95, 2.35, 0.05), (1.2, 2.2, 0.03)):
        K.tube("xpipe", [(x, 1.2, z), (x, 3.3, z)], rr, K.mat("copperw", "#c9744a", 0.28, metal=1.0), s, kind="POLY")
    K.ball("xbulb", 0.09, (0.05, 1.5, 2.42), warm, s, seg=20)
    r["xbulbm"] = warm
    r["xlamp"] = K.point("xlamp", (0.35, 2.75, 2.45), 90, "#ffc98a", 0.12, s)
    # tower
    e = K.empty("tower", (T.HATCH.x, 1.15, 0), s)
    e.scale = (1, 1.75, 1)
    K.lathe("tow", [(1.02, 2.9), (0.98, 3.4), (0.92, 4.5), (0.90, 4.62), (0.98, 4.66), (0.98, 4.74), (0.86, 4.76), (0.84, 4.60), (0, 4.56)], (0, 0, 0), p, e, seg=56)
    for x in (-1, 1):
        for yy in (0.45, 1.15, 1.85):
            sx = 0.94 * math.sqrt(max(0, 1 - ((yy - 1.15) / (0.94 * 1.75)) ** 2))
            pw = K.empty("twp", (T.HATCH.x + x * sx, yy, 4.05), s)
            K.ball("twg", (0.05, 0.16, 0.16), (0, 0, 0), K.glow("w_lit", "#ffc070", 5.0), pw, seg=24)
            K.tube("twr", [(0, 0.17 * math.cos(a), 0.17 * math.sin(a)) for a in np.linspace(0, 6.283, 20, endpoint=False)], 0.035, brass, pw, cyclic=True)
    r["xlid"] = K.empty("xlid", (T.HATCH.x - 0.42, 1.95, 4.62), s)
    K.lathe("xlidl", [(0, 0.16), (0.25, 0.14), (0.42, 0.07), (0.46, 0.0), (0, -0.02)], (0.42, 0, 0), red, r["xlid"], seg=40)
    K.tube("per", [(T.HATCH.x, 0.25, 4.5), (T.HATCH.x, 0.25, 6.1)], 0.075, grey, s, kind="POLY")
    K.tube("per2", [(T.HATCH.x, 0.25, 6.05), (T.HATCH.x, 0.27, 6.2), (T.HATCH.x, 0.55, 6.22)], 0.10, grey, s)
    K.ball("per3", (0.09, 0.03, 0.09), (T.HATCH.x, 0.60, 6.22), K.glow("w_lens", "#9fe8ff", 2.5), s, seg=20)
    K.tube("rail", [(T.HATCH.x + 0.95 * math.sin(a), 1.15 - 1.65 * math.cos(a), 5.15) for a in np.linspace(0.4, 5.88, 22)], 0.028, brass, s)
    for a in np.linspace(0.45, 5.83, 8):
        K.tube("railp", [(T.HATCH.x + 0.95 * math.sin(a), 1.15 - 1.65 * math.cos(a), 4.70), (T.HATCH.x + 0.95 * math.sin(a), 1.15 - 1.65 * math.cos(a), 5.15)], 0.022, brass, s, kind="POLY")
    # fins, screw and its ring
    for k in (-1, 1):
        K.box("fin", (1.15, 1.0, 0.13), (k * 2.80, 1.55, 1.15), p, 0.06, s, rot=(0.0, k * 0.10, 0))
        K.box("fins", (1.25, 0.95, 0.13), (k * 1.25, -6.35, T.Z0), p, 0.06, s)
        K.box("finv", (0.13, 0.95, 1.25), (0, -6.35, T.Z0 + k * 1.25), p, 0.06, s)
        for yy in (-2.0, -0.2):
            q = K.empty("sp", (k * 2.27, yy, 1.62), s)
            q.rotation_euler = (0, k * 0.27, 0)
            K.ball("spg", (0.05, 0.27, 0.27), (0, 0, 0), K.glow("w_lit", "#ffc070", 5.0), q, seg=24)
            K.tube("spr", [(0.02 * k, 0.30 * math.cos(a), 0.30 * math.sin(a)) for a in np.linspace(0, 6.283, 24, endpoint=False)], 0.06, brass, q, cyclic=True)
    K.lathe("shroud", [(1.22, -0.35), (1.30, -0.33), (1.30, 0.33), (1.22, 0.35), (1.16, 0.0), (1.22, -0.35)], (0, -7.45, T.Z0), brass, s, rot=ax, seg=48)
    pr = K.empty("prop", (0, -7.55, T.Z0), s)
    K.ball("phub", (0.24, 0.36, 0.24), (0, 0, 0), brass, pr)
    for i in range(4):
        b = K.empty("pbl", (0, 0, 0), pr)
        b.rotation_euler = (0, i * math.pi / 2, 0)
        q = K.ball("pblade", (0.26, 0.04, 0.50), (0, 0, 0.60), brass, b, rot=(0, 0, 0.7), seg=24)
        _ = q
    r["prop"] = pr
    # headlamps and their beams
    r["beams"], r["heads"] = [], []
    bm = additive("beamm", "#fff0c0", 0.34, "beam")
    r["beamm"] = bm
    lens = K.glow("w_head", "#fff3cf", 16.0)
    r["headm"] = lens
    for k in (-1, 1):
        h = K.empty("hlamp", (k * 0.62, 2.72, 3.36), s)
        h.rotation_euler = (math.radians(-9), 0, math.radians(-k * 4))
        K.lathe("hl", [(0, -0.34), (0.16, -0.30), (0.23, 0.0), (0.24, 0.16), (0.20, 0.17), (0.19, 0.10), (0, 0.10)], (0, 0, 0), brass, h, rot=ax, seg=32)
        K.ball("hlg", (0.18, 0.05, 0.18), (0, 0.12, 0), lens, h, seg=24)
        b = uvgrid("beam", lambda u, v: ((0.18 + 2.3 * v) * math.cos(u * 2 * math.pi), 0.2 + 11 * v, (0.18 + 2.3 * v) * math.sin(u * 2 * math.pi)), 40, 10, bm, h)
        r["beams"].append(b)
        li = bpy.data.lights.new("headL", "SPOT")
        li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = 2200, K.lin("#ffedc4"), math.radians(42), 0.6, 0.15
        o = K.link(bpy.data.objects.new("headL", li), h)
        o.location, o.rotation_euler = (0, 0.25, 0), (math.radians(90), 0, 0)
        r["heads"].append(o)
    r["sub"] = s
    return s


# ---------------------------------------------------------------- the seabed


def height(x, y):
    d = np.hypot(x, y + 1.0)
    far = np.clip((d - 11) / 22, 0, 1) ** 1.6
    return BED + 0.10 * np.sin(x * 0.9 + 1) * np.cos(y * 0.7) + 0.05 * np.sin(x * 2.1 + y * 1.3) + far * (2.2 + 2.2 * np.sin(x * 0.21 + 0.5) * np.cos(y * 0.17 + 1))


def bed(name, org, half, n):
    m = K.scan("w_sand", "coast_sand_01", 3.4, tint="#ffe9bf", fallback="#c9b183", rough=0.85, bump=1.6)
    wet(m)
    g = np.linspace(-1, 1, n)
    g = np.sign(g) * np.abs(g) ** 1.25 * half
    X, Y = np.meshgrid(g, g)
    Z = height(X, Y)
    me = bpy.data.meshes.new(name)
    fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    me.from_pydata(np.stack((X, Y, Z), -1).reshape(-1, 3).tolist(), [], fs)
    K.smooth(me)
    me.materials.append(m)
    o = K.link(bpy.data.objects.new(name, me))
    o.location = org
    return o


CORAL = ("#ff6f8a", "#ff9a3c", "#b06bd6", "#ffd24a", "#ff5a4a", "#58c7b0")


def brain_mat():
    m = K.mat("w_cor2", CORAL[1], 0.6, sss=0.15)
    nt = m.node_tree
    if "sea" in nt.nodes:
        return m
    tc, nz, vo, bp, rp = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeTexVoronoi", "ShaderNodeBump", "ShaderNodeValToRGB"))
    vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 5.0
    nz.inputs["Scale"].default_value = 3.0
    ad = nt.nodes.new("ShaderNodeVectorMath")
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", (0.5, 0.5, 0.5)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Color"], ad.inputs[0])
    nt.links.new(tc.outputs["Object"], ad.inputs[2])
    nt.links.new(ad.outputs[0], vo.inputs["Vector"])
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*K.lin("#a8431f"), 1), (*K.lin("#ffb060"), 1)
    rp.color_ramp.elements[1].position = 0.20
    nt.links.new(vo.outputs["Distance"], rp.inputs[0])
    nt.links.new(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.10
    nt.links.new(rp.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return wet(m)


def corals(rng):
    """Five kinds of coral, once each; the scene uses copies."""
    out = []
    # antlers
    parts = []
    r2 = random.Random(8)

    def branch(p, d, le, ra, depth):
        q = p + d * le
        parts.append(("caps", tuple(p), tuple(q), ra, ra * 0.78))
        if depth:
            for _ in range(3 if depth > 1 else 2):
                e = (d + V((r2.uniform(-0.8, 0.8), r2.uniform(-0.8, 0.8), r2.uniform(0.0, 0.5)))).normalized()
                branch(q, e, le * 0.72, ra * 0.76, depth - 1)

    branch(V((0, 0, -0.1)), V((0, 0, 1)), 0.42, 0.10, 3)
    out.append(K.clay("cor0", parts, wmat("cor0", CORAL[0], 0.6, sss=0.2, bump=(40, 0.4)), voxel=0.028, smooth_it=2))
    # tubes
    e = [("caps", (x, y, -0.1), (x * 1.5, y * 1.5, h), q, q * 1.15) for x, y, h, q in ((0, 0, 1.0, 0.13), (0.22, 0.05, 0.72, 0.11), (-0.2, 0.1, 0.82, 0.12), (0.05, -0.22, 0.6, 0.10), (-0.12, -0.2, 0.45, 0.09))]
    o = K.clay("cor1", e, wmat("cor1", CORAL[2], 0.6, sss=0.2, bump=(30, 0.5)), voxel=0.03, smooth_it=3)
    out.append(o)
    # brain
    b = K.ball("cor2", (0.62, 0.62, 0.42), (0, 0, 0), brain_mat(), seg=48)
    out.append(b)
    # fan
    fan = []
    for i in range(9):
        a = math.radians(-62 + 15.5 * i)
        d = V((math.sin(a), 0, math.cos(a)))
        fan.append(("caps", (0, 0, 0), tuple(d * 0.55 + V((0, 0.02, 0))), 0.035, 0.028))
        for w in (-0.13, 0, 0.13):
            d2 = V((math.sin(a + w), 0, math.cos(a + w)))
            fan.append(("caps", tuple(d * 0.5), tuple(d2 * (1.05 + 0.1 * math.sin(i * 2))), 0.026, 0.020))
    out.append(K.clay("cor3", fan, wmat("cor3", CORAL[4], 0.6, sss=0.2), voxel=0.022, smooth_it=1))
    # anemone
    an = [("ball", (0, 0, 0.08), (0.28, 0.28, 0.16))]
    for i in range(34):
        a, q = i * 2.4, 0.05 + 0.20 * math.sqrt(i / 34)
        an.append(("caps", (q * math.cos(a), q * math.sin(a), 0.15), (q * 2.1 * math.cos(a + 0.2), q * 2.1 * math.sin(a + 0.2), 0.50 - q * 0.7), 0.032, 0.040))
    out.append(K.clay("cor4", an, wmat("cor4", CORAL[3], 0.45, sss=0.3), voxel=0.022, smooth_it=1))
    for o in out:
        o.location = FAR
    return out


def copy(o, loc, rz=0.0, k=1.0, parent=None):
    n = bpy.data.objects.new(o.name, o.data)
    for md in o.modifiers:
        q = n.modifiers.new(md.name, md.type)
        if md.type == "SUBSURF":
            q.levels = q.render_levels = md.render_levels
    n.location, n.rotation_euler = loc, (0, 0, rz)
    n.scale = V(o.scale) * k
    return K.link(n, parent)


def kelp(spots):
    """Every kelp of the scene in one mesh: (points at rest, root, height along the stalk)."""
    vs, fs, ro, hh, ph = [], [], [], [], []
    rng = random.Random(12)
    for x, y, z, h, k in spots:
        n = 26
        o = len(vs)
        w = 0.05 * k
        for i in range(n + 1):
            u = i / n
            for sx in (-1, 1):
                vs.append((x + sx * w * (1 - 0.6 * u), y, z + h * u))
                ro.append((x, y, z))
                hh.append(h * u)
                ph.append(x * 1.7 + y)
        fs += [(o + 2 * i, o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2) for i in range(n)]
        for i in range(2, int(h / 0.24)):  # leaves
            zz, a, le = i * 0.24, i * 2.4 + rng.uniform(-0.4, 0.4), k * rng.uniform(0.45, 0.8) * (1 - 0.45 * i * 0.24 / h)
            dx, dy = math.cos(a), math.sin(a)
            o = len(vs)
            for q in range(6):
                t = q / 5
                ww = 0.10 * k * math.sin(math.pi * (0.12 + 0.88 * t) ** 0.8) * (1 if q < 5 else 0.05)
                c = (x + dx * le * t, y + dy * le * t, z + zz + le * (0.75 * t - 0.85 * t * t))
                for sx in (-1, 1):
                    vs.append((c[0] - dy * ww * sx, c[1] + dx * ww * sx, c[2] + 0.02 * sx * math.sin(q * 2)))
                    ro.append((x, y, z))
                    hh.append(zz + 0.3 * le * t)
                    ph.append(x * 1.7 + y + 0.5 * t)
            fs += [(o + 2 * q, o + 2 * q + 1, o + 2 * q + 3, o + 2 * q + 2) for q in range(5)]
    m = wmat("kelp", "#7f9a2c", 0.45, sss=0.25, coat=0.2)
    me = bpy.data.meshes.new("kelp")
    me.from_pydata(vs, [], fs)
    K.smooth(me)
    me.materials.append(m)
    ob = K.link(bpy.data.objects.new("kelp", me))
    return dict(ob=ob, v=np.array(vs), h=np.array(hh), p=np.array(ph))


def sway(kp, t):
    h, p = kp["h"], kp["p"]
    a = 0.030 * h**1.45
    v = kp["v"].copy()
    v[:, 0] += a * (np.sin(t * 1.15 + p * 0.3 - h * 0.45) + 0.4 * np.sin(t * 2.1 + p - h * 0.8))
    v[:, 1] += a * 0.7 * np.sin(t * 0.9 + p * 0.5 - h * 0.5 + 1)
    kp["ob"].data.vertices.foreach_set("co", v.astype(np.float32).ravel())
    kp["ob"].data.update()


def fish_mesh():
    """A little fish swimming to -y: rings of the body, then the fins. The third list says which part is striped."""
    prof = [(-0.50, 0.02, 0.03), (-0.42, 0.055, 0.09), (-0.25, 0.085, 0.17), (-0.02, 0.085, 0.21), (0.20, 0.055, 0.15), (0.36, 0.022, 0.065), (0.42, 0.015, 0.05)]
    vs, fs = [], []
    n = 10
    for y, a, b in prof:
        vs += [(a * math.sin(2 * math.pi * j / n), y, b * math.cos(2 * math.pi * j / n)) for j in range(n)]
    for i in range(len(prof) - 1):
        fs += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    fs += [tuple(range(n)), tuple((len(prof) - 1) * n + j for j in range(n))]
    o = len(vs)
    vs += [(0, 0.40, 0.03), (0, 0.40, -0.03), (0, 0.66, 0.21), (0, 0.57, 0.0), (0, 0.66, -0.21), (0, -0.15, 0.19), (0, 0.22, 0.13), (0, 0.18, 0.30)]
    fs += [(o, o + 2, o + 3), (o, o + 3, o + 1), (o + 1, o + 3, o + 4), (o + 5, o + 7, o + 6)]
    return vs, fs


def fish_mat():
    m = wmat("fish", "#f7c233", 0.3, coat=0.4)
    return m


# ---------------------------------------------------------------- the ship above, its rings and its charges


def ship(r):
    s = K.empty("ship", FAR)
    dk, rd = wmat("shipk", "#10181e", 0.6), wmat("shipr", "#7d2318", 0.6)

    def hull(u, v):  # u along, v across from rail to rail
        y = -13 + 26 * u
        w = 2.9 * (min(1, 0.72 + 1.6 * u) if u < 0.55 else max(0.02, 1 - ((u - 0.55) / 0.45) ** 1.9))  # flat stern, sharp bow
        a = math.pi * v
        return (w * math.cos(a), y, -2.3 * math.sin(a) ** 0.55 * (min(1, 0.35 + 3 * u) if u < 0.6 else 1 - 0.25 * ((u - 0.6) / 0.4) ** 3) + 0.6)

    K.sheet("shull", hull, 60, 20, rd, s)
    K.box("skeel", (0.25, 20, 0.7), (0, -1, -1.9), dk, 0.05, s)
    for k in (-1, 1):
        K.box("srud", (0.12, 0.9, 1.5), (k * 0.8, -12.4, -1.5), dk, 0.03, s)
        for i in range(3):
            K.ball("sprop", (0.12, 0.06, 0.55), (k * 0.8, -11.4, -1.5), wmat("brass"), s, rot=(0, i * 2.094, 0), seg=16)
    r["ship"] = s
    wk = additive("wakem", "#e8fdff", 0.8, "ray")  # the foam it leaves behind
    q = uvgrid("wake", lambda u, v: ((u - 0.5) * (5.5 + 9 * (1 - v)), -46 + 36 * v, 0.55 + 0.20 * math.sin(u * 9 + v * 40)), 14, 40, wk, s)
    _ = q
    rm = additive("ringm", "#7ff6ff", 1.6, "ring")
    r["ringm"] = rm
    r["rings"] = [uvgrid("sonar", lambda u, v: ((0.93 + 0.07 * u) * math.cos(v * 2 * math.pi), (0.93 + 0.07 * u) * math.sin(v * 2 * math.pi), 0), 4, 72, rm) for _ in range(4)]
    r["charges"] = []
    for _ in range(6):
        c = K.empty("charge", FAR)
        K.lathe("chb", [(0, -0.42), (0.27, -0.42), (0.30, -0.38), (0.30, 0.38), (0.27, 0.42), (0, 0.42)], (0, 0, 0), dk, c, seg=28)
        for z in (-0.2, 0.2):
            K.lathe("chr", [(0.30, z - 0.04), (0.33, z - 0.04), (0.33, z + 0.04), (0.30, z + 0.04)], (0, 0, 0), wmat("red"), c, seg=28)
        r["charges"].append(c)
    # one explosion = flash, bubble cloud and a lamp
    r["blast"] = []
    cl = smoke("blastm", "#a9e2f0", soft=1.9, ns=2.4)
    fl = K.glow("flashm", "#fff1bf", 60.0)
    for b in range(5):
        r["blast"].append(dict(puffs=[puff("blp", cl, b * 9 + i) for i in range(7)], core=K.ball("blc", 1.0, FAR, fl, seg=24), light=K.point("blL", FAR, 0, "#ffe2a0", 0.4)))
        for o in r["blast"][-1]["puffs"]:
            for q in o.data.materials:
                _ = q


def rays(r):
    m = additive("raym", "#a8f2f0", 0.20, "ray")
    r["raym"] = m
    r["rays"] = []
    rng = random.Random(2)
    for i in range(6):
        x, w = -15 + 5.6 * i + rng.uniform(-1, 1), rng.uniform(0.8, 2.2)
        y = -9 + rng.uniform(-5, 5)
        o = uvgrid("ray", lambda u, v, x=x, w=w, y=y: (x + (u - 0.5) * w * (1.7 - 0.7 * v) + (1 - v) * -5.0, y, -1 + 23 * v), 12, 8, m)
        o.location = SO
        r["rays"].append(o)


def by_window(r, pr, cs):
    """What is seen from the room through the round window."""
    bed("bed2", V((0, 12.5, 0.15)), 16, 60)
    for x, y, n, k in ((-2.6, 9.0, "rock1", 0.6), (3.4, 10.5, "rock2", 0.8), (0.9, 13.5, "boulder3", 1.1), (-4.5, 14, "rock3", 1.2)):
        T.put(pr, n, V((x, y, BED + 0.0)), (0, 0, x * 50), k)
    for x, y, i, k in ((-1.0, 7.0, 0, 1.1), (1.5, 7.6, 3, 1.3), (2.4, 8.4, 1, 1.4), (-1.9, 8.2, 2, 1.0), (0.4, 9.5, 4, 1.5)):
        copy(cs[i], V((x, y, BED + 0.12)), x, k)
    d2 = K.ball("dome2", 30, V((0, 24.0, 2)), wet(K.glow("domem", "#000000", 0.0), 0), seg=40)
    d2.visible_shadow = False
    d2.scale = (30, 20.4, 30)
    import bmesh  # open towards the submarine: its near side would hide the sea

    bm = bmesh.new()
    bm.from_mesh(d2.data)
    bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.calc_center_median().y < -0.80], context="FACES")
    bm.to_mesh(d2.data)
    bm.free()
    r["insea"] = K.area("insea", V((1.5, 9.0, 9.0)), V((0, 8, 0)), 5, 1500, "#bff4ff")


def shared(r):
    """What swims anywhere: kelp, fish and bubbles."""
    r["kelp"] = kelp(r["kelps"])
    v, fc = fish_mesh()
    r["school"] = Swarm("school", v, fc, 70, fish_mat())
    v, fc = ico(2)
    r["bub"] = Swarm("bubbles", v, fc, 420, bubble_mat())


def outside(r, pr):
    """Everything under the sea. Fills the rig."""
    rng = random.Random(21)
    metals()
    r["dome"] = K.ball("dome", 68, SO, wet(K.glow("domem", "#000000", 0.0), 0), seg=48)
    r["dome"].visible_shadow = False
    bed("bed", SO, 62, 150)
    for n, mt in (("rock1", 0), ("rock2", 0), ("rock3", 0), ("boulder2", 0), ("boulder3", 0), ("boulder5", 0), ("chestlow", 0), ("chestlid", 0), ("cannon", 0), ("shell", 0)):
        _ = mt
        for q in pr[n].data.materials:
            wet(q)
    spots = []
    for i in range(46):  # rocks in a ring around the clear lane
        a, d = rng.uniform(0, 6.283), rng.uniform(6.5, 30) if i > 14 else rng.uniform(5.6, 9.5)
        x, y = d * math.cos(a) * 0.9, d * math.sin(a) - 1.0
        if abs(x) < 4.2 and y > 0:
            continue
        k = rng.uniform(0.45, 0.95) * (1 + d / 22)
        n = rng.choice(("rock1", "rock2", "rock3", "boulder2", "boulder3", "boulder5"))
        z = float(height(np.array(x), np.array(y)))
        T.put(pr, n, SO + V((x, y, z - 0.25 * k)), (rng.uniform(-8, 8), rng.uniform(-8, 8), rng.uniform(0, 360)), k)
        spots.append((x, y, z, k))
    cs = corals(rng)
    for i in range(84):
        if i % 2 and spots:
            x, y, _z, k = rng.choice(spots)
            a = rng.uniform(0, 6.283)
            x, y = x + 1.5 * k * math.cos(a), y + 1.5 * k * math.sin(a)
        else:
            a, d = rng.uniform(0, 6.283), rng.uniform(4.2, 17)
            x, y = d * math.cos(a), d * math.sin(a) - 1
        if abs(x) < 3.1 and -8.5 < y < 11:
            continue
        z = float(height(np.array(x), np.array(y)))
        copy(rng.choice(cs if d < 0 or y < 5 else [cs[0], cs[1], cs[3], cs[4]]), SO + V((x, y, z)), rng.uniform(0, 6.28), rng.uniform(0.7, 1.7))
    # a wreck's treasure and its cannon
    for n, dz in (("chestlow", 0), ("chestlid", 0.40)):
        T.put(pr, n, SO + V((-3.3, 6.2, BED - 0.05 + dz)), (0 if dz == 0 else -38, 0, 25), 1.25)
    T.put(pr, "cannon", SO + V((4.6, 5.0, BED - 0.10)), (4, 8, -130), 1.2)
    ks = []
    for _ in range(44):
        a, d = rng.uniform(0, 6.283), rng.uniform(6.5, 24)
        x, y = d * math.cos(a), d * math.sin(a) - 1
        if y > 3 or (abs(x) < 4.6 and y > -4):
            continue
        ks.append((SO.x + x, SO.y + y, float(height(np.array(x), np.array(y))) - 0.1, rng.uniform(3.5, 10.0), rng.uniform(0.9, 1.6)))
    ks += [(x, y, BED, h, 1.0) for x, y, h in ((-2.2, 10, 6), (-1.3, 11.5, 8), (2.7, 11, 7), (1.9, 13, 9), (4.0, 12, 8))]
    r["kelps"] = ks
    ship(r)
    rays(r)
    sd = smoke("sandp", "#e8d3a2")
    r["dust"] = [puff("dust", sd, i * 1.7) for i in range(26)]
    # the surface from below
    sm = K.glow("undersurf", "#8fe9ee", 1.0)
    nt = sm.node_tree
    em = nt.nodes["Emission"]
    tc, mp, nz, rp = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeValToRGB"))
    mp.name = "offset"
    nz.noise_dimensions, nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = "4D", 0.35, 3, 1.4
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.36, (*K.lin("#1684a6"), 1)
    e[1].position, e[1].color = 0.66, (4.2, 5.0, 4.6, 1)
    e.new(0.52).color = (*K.lin("#6fe0e6"), 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs[0])
    nt.links.new(rp.outputs[0], em.inputs[0])
    wet(sm, 0)
    su = K.sheet("under", lambda u, v: (-60 + 120 * u, -60 + 120 * v, 0.35 * math.sin(u * 60) * math.cos(v * 52)), 90, 90, sm, sub=0)
    su.location, su.visible_shadow = SO + V((0, 0, SURF)), False
    r["under"], r["underm"] = su, nz
    # lamps of the sea
    r["sunw"] = K.area("sunw", SO + V((-5, 4, 17)), SO + V((0, 0, 0)), 9, 9000, "#bff4ff")
    r["rimw"] = K.area("rimw", SO + V((9, -9, 7)), SO + V((0, 0, 3)), 6, 3000, "#58d0ff")
    r["warmw"] = K.area("warmw", SO + V((4, 11, 6)), SO + V((0, 1, 2)), 5, 900, "#ffe3c0")
    return cs


def beads(t, emit):
    """Positions and sizes of bubbles. emit: (origin, n, spread, size, speed, start, stop, life)."""
    P, S = [], []
    for q, (o, n, sp, size, v, a, b, life) in enumerate(emit):
        j = np.arange(n)
        h = lambda k, j=j, q=q: np.modf(np.sin((j + 1) * (12.9898 + k * 7.13) + q * 3.7) * 43758.5453)[0] % 1.0  # noqa: E731
        t0 = a + (b - a) * j / max(1, n) if b < 50 else a + h(1) * life
        age = t - t0
        if b >= 50:  # a stream that never ends
            age = np.where(age >= 0, age % life, -1)
        on = (age >= 0) & (age < life)
        if not on.any():
            continue
        g = age[on]
        base = np.array([V(o(x) if callable(o) else o) for x in (t - g)]) if callable(o) else np.array(V(o))[None]
        ph = h(2)[on] * 6.283
        r_ = sp * np.sqrt(h(3)[on]) * (0.35 + 0.65 * np.minimum(1, g * 1.5))
        p = base + np.stack((r_ * np.cos(ph) + 0.10 * np.sin(g * 5 + ph), r_ * np.sin(ph) + 0.10 * np.cos(g * 4.3 + ph), v * g * (0.75 + 0.5 * h(4)[on])), -1)
        s = size * (0.35 + 0.9 * h(5)[on] ** 2) * np.minimum(1, g * 6) * np.minimum(1, (life - g) * 4)
        P.append(p)
        S.append(s)
    return (np.vstack(P), np.concatenate(S)) if P else (np.zeros((0, 3)), np.zeros(0))
