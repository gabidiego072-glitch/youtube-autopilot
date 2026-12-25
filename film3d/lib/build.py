"""Building blocks shared by the film3d sets (Dec 25): stone walls block by block, earth cut open like a doll's house,
beams of light, striped cloth. Everything in world coordinates, so the scanned textures run on across the pieces."""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector, noise

from film3d.lib import kit as K

V = K.V


def mesh(name, vs, fs, mat, smooth=True, mi=None, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    for m in mat if isinstance(mat, (list, tuple)) else (mat,):
        me.materials.append(m)
    if mi:
        me.polygons.foreach_set("material_index", mi)
    if smooth:
        K.smooth(me)
    return K.link(bpy.data.objects.new(name, me), parent)


def _axis(h, r):
    r = min(r, h * 0.9)
    m = max(1, round((h - r) / 0.09))
    mid = [-(h - r) + 2 * (h - r) * i / (2 * m) for i in range(2 * m + 1)]
    return [-h, -h + 0.32 * r, *mid, h - 0.32 * r, h], r


def block(vs, fs, c, h, r=0.03, rough=0.008, seed=0.0, freq=5.0, rot=0.0):
    """Adds one worn, rounded block (centre c, half sizes h) to the lists of a mesh."""
    ax, r0 = zip(*[_axis(q, r) for q in h], strict=True)
    n0 = [len(a) for a in ax]
    cs, sn = math.cos(rot), math.sin(rot)
    idx = {}

    def vert(i, j, k):
        key = (i, j, k)
        if key in idx:
            return idx[key]
        p = [ax[0][i], ax[1][j], ax[2][k]]
        q = [K.clamp(p[a], -(h[a] - r0[a]), h[a] - r0[a]) for a in range(3)]
        d = Vector([p[a] - q[a] for a in range(3)])
        if d.length > 1e-9:
            d = Vector([d[a] / r0[a] for a in range(3)])
            d = d.normalized() if d.length > 1 else d
            m = max(abs(x) for x in d)
            d = d.normalized() if m > 0.6 else d
        w = Vector([q[a] + d[a] * r0[a] for a in range(3)])
        e = noise.noise(Vector((w.x * freq + seed * 7.3, w.y * freq + seed * 3.1, w.z * freq - seed * 5.7))) * rough * 1.6
        e += noise.noise(Vector((w.x * freq * 3 + seed, w.y * freq * 3, w.z * freq * 3 + seed * 2))) * rough * 0.7
        o = d.normalized() if d.length > 1e-6 else Vector((0, 0, 0))
        w = w + o * e
        x, y = w.x * cs - w.z * sn, w.x * sn + w.z * cs
        idx[key] = len(vs)
        vs.append((c[0] + x, c[1] + w.y, c[2] + y))
        return idx[key]

    nx, ny, nz = n0
    for i in range(nx - 1):
        for j in range(ny - 1):
            fs.append((vert(i, j, 0), vert(i, j + 1, 0), vert(i + 1, j + 1, 0), vert(i + 1, j, 0)))
            fs.append((vert(i, j, nz - 1), vert(i + 1, j, nz - 1), vert(i + 1, j + 1, nz - 1), vert(i, j + 1, nz - 1)))
        for k in range(nz - 1):
            fs.append((vert(i, 0, k), vert(i + 1, 0, k), vert(i + 1, 0, k + 1), vert(i, 0, k + 1)))
            fs.append((vert(i, ny - 1, k), vert(i, ny - 1, k + 1), vert(i + 1, ny - 1, k + 1), vert(i + 1, ny - 1, k)))
    for j in range(ny - 1):
        for k in range(nz - 1):
            fs.append((vert(0, j, k), vert(0, j, k + 1), vert(0, j + 1, k + 1), vert(0, j + 1, k)))
            fs.append((vert(nx - 1, j, k), vert(nx - 1, j + 1, k), vert(nx - 1, j + 1, k + 1), vert(nx - 1, j, k + 1)))


def courses(u0, u1, z0, z1, h=0.25, w=(0.36, 0.56), seed=1, holes=()):
    """Rows of blocks (u0, u1, z0, z1) laid in running bond; blocks are cut at the rectangles in `holes`."""
    rng = random.Random(seed)
    out, z = [], z0
    while z < z1 - 0.02:
        zt = min(z1, z + h)
        cuts = sorted([(a, b) for a, b, c, d in holes if c < zt - 0.01 and d > z + 0.01])
        spans, u = [], u0
        for a, b in cuts:
            if a > u + 0.01:
                spans.append((u, a))
            u = max(u, b)
        if u < u1 - 0.01:
            spans.append((u, u1))
        for a, b in spans:
            u = a
            first = True
            while u < b - 0.01:
                q = rng.uniform(*w) * (rng.uniform(0.45, 0.9) if first else 1)
                first = False
                e = u + q
                if b - e < w[0] * 0.55:
                    e = b
                out.append((u, min(e, b), z, zt))
                u = e
        z = zt
    return out


def wall(name, rects, y, depth, mat, gap=0.006, r=0.028, rough=0.009, jut=0.018, seed=0, side=None):
    """Blocks along x at `y` (their face looks to -y). side = x: the wall runs along y at that x, facing +x or -x
    by the sign of depth."""
    rng = random.Random(seed)
    vs, fs = [], []
    for a, b, z0, z1 in rects:
        j = rng.uniform(-jut, jut)
        hx, hz = (b - a) / 2 - gap, (z1 - z0) / 2 - gap
        if side is None:
            block(vs, fs, ((a + b) / 2, y + depth / 2 + j, (z0 + z1) / 2), (hx, depth / 2, hz), r, rough, rng.random() * 90)
        else:
            block(vs, fs, (side + depth / 2 + j, (a + b) / 2, (z0 + z1) / 2), (abs(depth) / 2, hx, hz), r, rough, rng.random() * 90)
    return mesh(name, vs, fs, mat)


def vary(mat, lo=0.72, hi=1.15, warm=0.0):
    """Every loose piece of a mesh (each stone) gets its own shade."""
    nt = mat.node_tree
    if nt.nodes.get("isle"):
        return mat
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    g = nt.nodes.new("ShaderNodeNewGeometry")
    g.name = "isle"
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = lo, hi
    nt.links.new(g.outputs["Random Per Island"], mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 1
    src = b.inputs["Base Color"]
    if src.links:
        nt.links.new(src.links[0].from_socket, mx.inputs["A"])
    else:
        mx.inputs["A"].default_value = src.default_value
    cb = nt.nodes.new("ShaderNodeCombineColor")
    for i, q in enumerate(("Red", "Green", "Blue")):
        if warm and i == 2:
            mm = nt.nodes.new("ShaderNodeMath")
            mm.operation = "MULTIPLY"
            mm.inputs[1].default_value = 1 - warm
            nt.links.new(mr.outputs[0], mm.inputs[0])
            nt.links.new(mm.outputs[0], cb.inputs[q])
        else:
            nt.links.new(mr.outputs[0], cb.inputs[q])
    nt.links.new(cb.outputs[0], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], src)
    return mat


def stripes(mat, dark, light, n, axis="Z", coord="Generated", share=0.5):
    """Paints bands on a cloth material, keeping its folds."""
    nt = mat.node_tree
    if nt.nodes.get("bands"):
        return mat
    b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
    tc, sp, mu, fr, gt, mx, ml = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMix", "ShaderNodeMix"))
    tc.name = "bands"
    mu.operation, fr.operation, gt.operation = "MULTIPLY", "FRACT", "GREATER_THAN"
    mu.inputs[1].default_value, gt.inputs[1].default_value = n, share
    nt.links.new(tc.outputs[coord], sp.inputs[0])
    nt.links.new(sp.outputs[axis], mu.inputs[0])
    nt.links.new(mu.outputs[0], fr.inputs[0])
    nt.links.new(fr.outputs[0], gt.inputs[0])
    mx.data_type = ml.data_type = "RGBA"
    mx.inputs["A"].default_value, mx.inputs["B"].default_value = (*K.lin(dark), 1), (*K.lin(light), 1)
    nt.links.new(gt.outputs[0], mx.inputs["Factor"])
    # the folds: whatever was plugged in, turned into light and shade
    src = b.inputs["Base Color"]
    if src.links:
        bw, mr = nt.nodes.new("ShaderNodeRGBToBW"), nt.nodes.new("ShaderNodeMapRange")
        nt.links.new(src.links[0].from_socket, bw.inputs[0])
        old = src.links[0].from_node
        lo = hi = 0.5
        if old.type == "MIX":
            lum = lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]  # noqa: E731
            lo, hi = lum(old.inputs["A"].default_value), lum(old.inputs["B"].default_value)
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = lo, max(hi, lo + 1e-3)
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.68, 1.06
        nt.links.new(bw.outputs[0], mr.inputs["Value"])
        ml.blend_type = "MULTIPLY"
        ml.inputs["Factor"].default_value = 1
        nt.links.new(mx.outputs["Result"], ml.inputs["A"])
        nt.links.new(mr.outputs[0], ml.inputs["B"])
        nt.links.new(ml.outputs["Result"], src)
    else:
        nt.links.new(mx.outputs["Result"], src)
    return mat


def beam_mat(name, colour, strength):
    """Light you can see in the dusty air: bright at the start, nothing at the end, soft at the sides (UV: v along)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    uv, sp, inv, lw, pw, mu, em, tr, ad, out = (nt.nodes.new(x) for x in ("ShaderNodeUVMap", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeLayerWeight", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))  # fmt: skip
    inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
    nt.links.new(uv.outputs[0], sp.inputs[0])
    nt.links.new(sp.outputs["Y"], inv.inputs[1])
    lw.inputs["Blend"].default_value = 0.5
    pw.operation, pw.inputs[1].default_value = "POWER", 2.0
    f1 = nt.nodes.new("ShaderNodeMath")
    f1.operation, f1.inputs[0].default_value = "SUBTRACT", 1.0
    nt.links.new(lw.outputs["Facing"], f1.inputs[1])
    nt.links.new(f1.outputs[0], pw.inputs[0])
    mu.operation = "MULTIPLY"
    nt.links.new(inv.outputs[0], mu.inputs[0])
    nt.links.new(pw.outputs[0], mu.inputs[1])
    ms = nt.nodes.new("ShaderNodeMath")
    ms.operation, ms.name = "MULTIPLY", "power"
    ms.inputs[1].default_value = strength
    ge, fr, mf = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
    fr.operation, fr.inputs[0].default_value, mf.operation = "SUBTRACT", 1.0, "MULTIPLY"  # nothing from inside the cone
    nt.links.new(ge.outputs["Backfacing"], fr.inputs[1])
    nt.links.new(fr.outputs[0], mf.inputs[0])
    nt.links.new(mu.outputs[0], mf.inputs[1])
    nt.links.new(mf.outputs[0], ms.inputs[0])
    em.inputs["Color"].default_value = (*K.lin(colour), 1)
    nt.links.new(ms.outputs[0], em.inputs["Strength"])
    nt.links.new(em.outputs[0], ad.inputs[0])
    nt.links.new(tr.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def puff_mat(name, colour, density=0.5):
    """A soft ball of dust: thick in the middle, nothing at the edge. Its density: nodes['power'].inputs[1]."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    lw, inv, pw, tc, nz, m1, m2, df, tr, mx, out = N("ShaderNodeLayerWeight"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeBsdfPrincipled"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial")
    lw.inputs["Blend"].default_value = 0.5
    inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
    pw.operation, pw.inputs[1].default_value = "POWER", 2.6
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.6, 4
    m1.operation = m2.operation = "MULTIPLY"
    m2.name, m2.inputs[1].default_value = "power", density
    df.inputs["Base Color"].default_value = (*K.lin(colour), 1)
    df.inputs["Roughness"].default_value = 1.0
    df.inputs["Subsurface Weight"].default_value = 0.0
    df.inputs["Emission Color"].default_value = (*K.lin(colour), 1)
    df.inputs["Emission Strength"].default_value = 0.10
    ln = nt.links.new
    ln(lw.outputs["Facing"], inv.inputs[1])
    ln(inv.outputs[0], pw.inputs[0])
    ln(tc.outputs["Object"], nz.inputs["Vector"])
    ln(pw.outputs[0], m1.inputs[0])
    ln(nz.outputs["Fac"], m1.inputs[1])
    ln(m1.outputs[0], m2.inputs[0])
    ln(m2.outputs[0], mx.inputs["Fac"])
    ln(tr.outputs[0], mx.inputs[1])
    ln(df.outputs[0], mx.inputs[2])
    ln(mx.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def puffs(name, colour, n=12):
    """A cloud of dust in n soft balls; place it with cloud()."""
    m = puff_mat(name + "_m", colour)
    out = []
    for _i in range(n):
        b = K.ball(name, 1.0, (0, -50, 0), m, seg=20)
        for q in ("visible_shadow", "visible_diffuse", "visible_glossy"):
            setattr(b, q, False)
        out.append(b)
    return out


def cloud(B, balls, f, t, dust, away):
    """dust: (centre, size, density) or None. The balls drift round the centre with t."""
    on = bool(dust) and dust[2] > 0.02
    for i, b in enumerate(balls):
        if not on:
            B.put(b, "location", f, away)
            continue
        a, r = i * 2.399 + 0.5 * t, dust[1] * (0.25 + 0.75 * ((i * 0.618) % 1))
        q = dust[1] * (0.42 + 0.34 * ((i * 0.414) % 1))
        B.put(b, "location", f, V(dust[0]) + V((r * math.cos(a), 0.5 * r * math.sin(a * 1.7), 0.75 * r * math.sin(a) + 0.12 * t * dust[1])))
        B.put(b, "scale", f, (q, q, q * 0.9))
    if on:
        B.put(balls[0].data.materials[0].node_tree, 'nodes["power"].inputs[1].default_value', f, 0.8 * dust[2])


def beam(name, a, b, ra, rb, colour, strength, seg=24, mat=None):
    """A cone of dusty light from a to b. Its power: material.node_tree.nodes['power'].inputs[1]."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)
    vs, fs = [], []
    for q, r, c in ((0, ra, a), (1, rb, b)):
        vs += [tuple(c + (x * math.cos(w) + y * math.sin(w)) * r) for w in [2 * math.pi * i / seg for i in range(seg)]]
        _ = q
    fs = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
    m = mat or beam_mat(name + "_m", colour, strength)
    ob = mesh(name, vs, fs, m)
    uv = ob.data.uv_layers.new(name="UVMap")
    for lp in ob.data.loops:
        uv.data[lp.index].uv = (0.5, 1.0 if lp.vertex_index >= seg else 0.0)
    for q in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission"):
        setattr(ob, q, False)
    return ob


def rocks(name, spots, mat, seed=0):
    """Loose pebbles in one mesh: (centre, radius, squash)."""
    rng = random.Random(seed)
    vs, fs = [], []
    for c, r, sq in spots:
        block(vs, fs, c, (r * rng.uniform(0.8, 1.2), r * rng.uniform(0.7, 1.0), r * sq), r * 0.62, r * 0.16, rng.random() * 90, 2.2 / max(r, 0.01), rng.uniform(-0.6, 0.6))
    return mesh(name, vs, fs, mat)
