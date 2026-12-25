"""The places of "100 días solo en la Luna": the grey plain with its dust (which keeps footprints, furrows and the clean
stripes of the robot), the dome outside and inside, the rocket, a hatch, and a garden on the Earth."""

from __future__ import annotations

import math
import random

import bpy
import numpy as np

from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import people as P
from film3d.luna import cast as C

V, FAR = K.V, C.FAR
I = V((60, 0, 2.6))  # noqa: E741  inside the dome
F0 = V((0, 300, 0))  # the big field, seen from above
T = V((-100, 0, 0))  # the garden on the Earth
DOME = V((-6.6, 10.5, 0))
AREA = (-26, 26, -26, 26)


# ---------------------------------------------------------------- dust
def regolith(name="regolith", dyn=False):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, ln = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.08
    tc = N("ShaderNodeNewGeometry")
    n1, n2, n3 = N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise"), N("ShaderNodeTexVoronoi")
    for n, s, d in ((n1, 0.35, 5), (n2, 26, 5)):
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = s, d
        ln(tc.outputs["Position"], n.inputs["Vector"])
    n3.inputs["Scale"].default_value = 60
    ln(tc.outputs["Position"], n3.inputs["Vector"])
    rp = N("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[1].position = 0.30, 0.72
    e[0].color, e[1].color = (*K.lin("#77777c"), 1), (*K.lin("#a3a19f"), 1)
    ln(n1.outputs["Fac"], rp.inputs[0])
    mx = N("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.55
    cr = N("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.32, (0.45, 0.45, 0.47, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.62, (1.1, 1.1, 1.1, 1)
    ln(n2.outputs["Fac"], cr.inputs[0])
    ln(rp.outputs[0], mx.inputs["A"])
    ln(cr.outputs[0], mx.inputs["B"])
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.55, 0.02
    hs = N("ShaderNodeMath")
    hs.operation, hs.inputs[1].default_value = "MULTIPLY_ADD", 0.35
    ln(n3.outputs["Distance"], hs.inputs[0])
    ln(n2.outputs["Fac"], hs.inputs[2])
    ln(hs.outputs[0], bp.inputs["Height"])
    ln(bp.outputs[0], b.inputs["Normal"])
    if dyn:  # where it has been swept the dust is smooth and pale
        at = N("ShaderNodeAttribute")
        at.attribute_name = "clean"
        m2 = N("ShaderNodeMix")
        m2.data_type = "RGBA"
        m2.inputs["B"].default_value = (*K.lin("#d3d0ca"), 1)
        mf = N("ShaderNodeMath")
        mf.operation, mf.inputs[1].default_value = "MULTIPLY", 0.80
        ln(at.outputs["Fac"], mf.inputs[0])
        ln(mf.outputs[0], m2.inputs["Factor"])
        ln(mx.outputs["Result"], m2.inputs["A"])
        ln(m2.outputs["Result"], b.inputs["Base Color"])
        iv = N("ShaderNodeMath")
        iv.operation, iv.inputs[0].default_value = "MULTIPLY_ADD", -0.45
        iv.inputs[1].default_value, iv.inputs[2].default_value = 1, 0.55
        ln(at.outputs["Fac"], iv.inputs[1])
        ln(iv.outputs[0], bp.inputs["Strength"])
    else:
        ln(mx.outputs["Result"], b.inputs["Base Color"])
    return m


def relief(X, Y, seed, area, density=5.0, span=1.0, small=0.05):
    """Small ups and downs plus little craters, in metres. It depends only on the place, so two meshes agree."""
    rng = np.random.default_rng(seed)
    Z = np.zeros_like(X)
    for f, a in ((0.5, 0.030), (1.1, 0.018), (2.7, 0.009), (6.1, 0.005), (13.0, 0.003)):
        for _ in range(4):
            t, p = rng.uniform(0, 2 * np.pi), rng.uniform(0, 2 * np.pi)
            if a > 0.007 or small < 0.1:
                Z += a * 0.5 * np.sin(2 * np.pi * f * (X * np.cos(t) + Y * np.sin(t)) * 0.5 / span + p + 1.7 * np.sin(1.3 * f / span * (Y * np.cos(t) - X * np.sin(t)) + p))
    Z *= span
    ax, ay = X[0], Y[:, 0]
    n = int(density * (area[1] - area[0]) * (area[3] - area[2]) / span**2)
    for q, u, v in rng.random((n, 3)):
        r = (0.05 + 0.32 * q**5) * span
        if r < small:
            continue
        cx, cy = area[0] + u * (area[1] - area[0]), area[2] + v * (area[3] - area[2])
        k = (slice(*np.searchsorted(ay, (cy - 2 * r, cy + 2 * r))), slice(*np.searchsorted(ax, (cx - 2 * r, cx + 2 * r))))
        if Z[k].size:
            d = np.hypot(X[k] - cx, Y[k] - cy) / r
            Z[k] += r * 0.26 * np.where(d < 1, 0.75 * d * d - 0.55, 0.20 * np.exp(-((d - 1) * 3.2) ** 2))
    return Z


def along(X, Y, pts):
    """For every point: distance to the line, and how far along the line one first comes within reach of it."""
    pts = np.asarray(pts, float)
    D, U = np.full(X.shape, 9e9), np.zeros(X.shape)
    run = 0.0
    for a, b in zip(pts[:-1], pts[1:], strict=True):
        d = b - a
        L = float(np.hypot(*d))
        if L < 1e-9:
            continue
        t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (L * L), 0, 1)
        q = np.hypot(X - a[0] - t * d[0], Y - a[1] - t * d[1])
        m = q < D
        D[m], U[m] = q[m], (run + t * L)[m]
        run += L
    return D, U, run


class Dust:
    """A square of ground whose heights change from frame to frame."""

    def __init__(self, name, at, sx, sy, step, seed, area, span=1.0, density=5.0, calm=None):
        nx, ny = round(sx / step) + 1, round(sy / step) + 1
        x, y = np.linspace(-sx / 2, sx / 2, nx), np.linspace(-sy / 2, sy / 2, ny)
        self.X, self.Y = np.meshgrid(x, y)
        self.R = relief(self.X, self.Y, seed, area, density, span)
        if calm:  # flatter where somebody walks
            self.R *= 1 - 0.55 * np.exp(-((np.hypot(self.X, self.Y) / calm) ** 4))
        e = np.minimum(np.minimum(self.X + sx / 2, sx / 2 - self.X), np.minimum(self.Y + sy / 2, sy / 2 - self.Y))
        wavy = 0.40 + 0.16 * np.sin(1.9 * self.X + 0.7 * self.Y) + 0.12 * np.sin(4.3 * self.Y - 2.1 * self.X) + 0.08 * np.sin(9.1 * self.X + 7.7 * self.Y)
        self.edge = -0.14 * np.clip(1 - (e - wavy) / 0.45, 0, 1) ** 2
        me = bpy.data.meshes.new(name)
        n = nx * ny
        co = np.stack([self.X.ravel(), self.Y.ravel(), self.R.ravel()], 1)
        idx = np.arange(n).reshape(ny, nx)
        q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
        me.vertices.add(n)
        me.vertices.foreach_set("co", co.ravel())
        me.loops.add(q.size)
        me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32))
        me.polygons.add(len(q))
        me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
        me.update()
        me.attributes.new("clean", "FLOAT", "POINT")
        me.materials.append(regolith("regolith_dyn", True))
        self.ob = K.link(bpy.data.objects.new(name, me))
        self.ob.location = at
        self.co, self.n, self.memo = co, n, {}
        self.last = None

    def set(self, spec):
        """spec: dict(sweeps=[(pts, travelled, width)], grooves=[(pts, width, depth, travelled)], prints=[(x, y, yaw)], flat=(x, y, r, amount, depth))"""
        key = repr(spec)
        if key == self.last:
            return
        self.last = key
        Z, clean = self.R + self.edge, np.zeros_like(self.R)
        for pts, w, dep, go in spec.get("grooves", ()):
            D, U, _ = self._along(pts)
            on = U <= go
            q = D / (w / 2)
            Z = Z + on * (-dep * np.clip(1.15 - q**4, 0, 1) + 0.38 * dep * np.exp(-((q - 1.35) * 2.6) ** 2)) + on * (q < 1) * (-0.6 * self.R)
        for x, y, yaw in spec.get("prints", ()):
            a = math.radians(yaw)
            dx, dy = self.X - x, self.Y - y
            u, v = dx * math.cos(a) + dy * math.sin(a), -(dx * math.sin(a) - dy * math.cos(a))
            r = np.sqrt((u / (0.066 + 0.012 * np.clip(v / 0.1, -1, 1))) ** 2 + (v / 0.165) ** 2)
            tread = 0.006 * np.sign(np.sin(v * 150))
            Z = np.where(r < 1, -0.030 + tread, Z + 0.014 * np.exp(-((r - 1.2) * 5) ** 2))
        for pts, go, w in spec.get("sweeps", ()):
            D, U, _ = self._along(pts)
            q = D / (w / 2)
            on = 1 / (1 + np.exp(np.clip((U - go) * 40, -50, 50)))
            c = on * np.clip((1.06 - q) * 9, 0, 1)
            Z = Z * (1 - c) + c * (-0.022 + 0.0025 * np.sin(D * 260)) + on * 0.022 * np.exp(-((q - 1.16) * 7) ** 2)
            clean = np.maximum(clean, c)
        fl = spec.get("flat")
        if fl:
            d = np.hypot(self.X - fl[0], self.Y - fl[1]) / fl[2]
            c = np.clip((1.04 - d) * 9, 0, 1) * fl[3]
            Z = Z * (1 - c) + c * -fl[4] + fl[3] * 0.05 * np.exp(-((d - 1.14) * 8) ** 2)
            clean = np.maximum(clean, c * 0.8)
        self.co[:, 2] = Z.ravel()
        me = self.ob.data
        me.vertices.foreach_set("co", self.co.ravel())
        me.attributes["clean"].data.foreach_set("value", clean.ravel().astype(np.float32))
        me.update()

    def _along(self, pts):
        k = (len(pts), tuple(map(float, pts[0])), tuple(map(float, pts[-1])), tuple(map(float, pts[len(pts) // 2])))
        if k not in self.memo:
            self.memo[k] = along(self.X, self.Y, pts)
        return self.memo[k]


def far_ground():
    """Hills and big craters out to the horizon; it sinks a little under the square of live dust."""
    rng = np.random.default_rng(11)
    u = np.linspace(-1, 1, 380)
    ax = np.sign(u) * (np.abs(u) ** 3.2 * 180 + np.abs(u) * 20)
    X, Y = np.meshgrid(ax, ax)
    r = np.hypot(X, Y)
    Z = np.zeros_like(X)
    for f, a in ((0.012, 2.6), (0.03, 1.1), (0.08, 0.30), (0.21, 0.09), (0.5, 0.04)):
        for _ in range(4):
            t, p = rng.uniform(0, 2 * np.pi, 2)
            Z += a * np.sin(2 * np.pi * f * (X * np.cos(t) + Y * np.sin(t)) + p + np.sin(0.7 * f * 6 * (Y * np.cos(t) - X * np.sin(t))))
    hills = 7.5 * np.exp(-((np.hypot(X + 34, Y - 88) / 26) ** 2)) + 10 * np.exp(-((np.hypot(X - 46, Y - 118) / 34) ** 2)) + 5 * np.exp(-((np.hypot(X - 6, Y - 150) / 40) ** 2)) + 9 * np.exp(-((np.hypot(X + 95, Y - 100) / 38) ** 2))
    Z = Z * np.clip((r - 9) / 42, 0, 1) + hills
    for cx, cy, R in ((13, 21, 4.2), (-17, 26, 6.0), (3, 38, 5.0), (27, 47, 9.0), (-34, 52, 8.5), (-10, 60, 7.0), (12, 74, 8.0), (-13, 4, 2.0), (12, 7, 1.7), (20, -14, 5), (-18, -16, 6)):
        d = np.hypot(X - cx, Y - cy) / R
        Z += R * 0.17 * np.where(d < 1, 1.2 * d * d - 1.0, 0.20 * np.exp(-((d - 1) * 2.4) ** 2))
    Z += relief(X, Y, 4, AREA, small=0.16) * np.clip((24 - r) / 10, 0, 1)
    Z -= 0.16 * (np.maximum(np.abs(X), np.abs(Y)) < 7.0)
    vs = [tuple(p) for p in np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)]
    n = len(ax)
    fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    ob = BL.mesh("far", vs, fs, regolith())
    return ob, (ax, Z)


def height(g, x, y):
    ax, Z = g
    i, j = int(np.searchsorted(ax, x)), int(np.searchsorted(ax, y))
    return float(Z[min(j, len(ax) - 1), min(i, len(ax) - 1)])


# ---------------------------------------------------------------- the sky
def sky():
    w = bpy.data.worlds.new("space")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    N, ln = nt.nodes.new, nt.links.new
    bg = nt.nodes["Background"]
    tc, vo, rp, nz, mu = N("ShaderNodeTexCoord"), N("ShaderNodeTexVoronoi"), N("ShaderNodeValToRGB"), N("ShaderNodeTexNoise"), N("ShaderNodeMath")
    vo.inputs["Scale"].default_value = 90
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (1, 1, 1, 1), 0.085, (0, 0, 0, 1)
    nz.inputs["Scale"].default_value = 2.5
    ln(tc.outputs["Generated"], vo.inputs["Vector"])
    ln(tc.outputs["Generated"], nz.inputs["Vector"])
    ln(vo.outputs["Distance"], rp.inputs[0])
    sp = N("ShaderNodeSeparateColor")
    ln(vo.outputs["Color"], sp.inputs[0])
    pw = N("ShaderNodeMath")
    pw.operation, pw.inputs[1].default_value = "POWER", 3.0
    ln(sp.outputs[0], pw.inputs[0])
    mu.operation = "MULTIPLY"
    ln(rp.outputs[0], mu.inputs[0])
    ln(pw.outputs[0], mu.inputs[1])
    cm = N("ShaderNodeMix")
    cm.data_type = "RGBA"
    cm.inputs["A"].default_value, cm.inputs["B"].default_value = (0.0012, 0.0016, 0.0035, 1), (3.2, 3.3, 3.8, 1)
    ln(mu.outputs[0], cm.inputs["Factor"])
    ln(cm.outputs["Result"], bg.inputs[0])
    bg.inputs[1].default_value = 1.0
    return w


def earth(name, at, r, tilt=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, ln = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    tc, a, c, ra, rc, mx = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"), N("ShaderNodeValToRGB"), N("ShaderNodeMix")
    a.inputs["Scale"].default_value, a.inputs["Detail"].default_value, a.inputs["Distortion"].default_value = 1.25, 7, 0.4
    c.inputs["Scale"].default_value, c.inputs["Detail"].default_value, c.inputs["Distortion"].default_value = 2.3, 8, 1.1
    ln(tc.outputs["Object"], a.inputs["Vector"])
    mp = N("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 2.1)
    mq = N("ShaderNodeMapping")
    mq.inputs["Scale"].default_value = (1, 1, 1)
    ln(tc.outputs["Object"], mq.inputs["Vector"])
    ln(tc.outputs["Object"], mp.inputs["Vector"])
    ln(mq.outputs[0], a.inputs["Vector"])
    ln(mp.outputs[0], c.inputs["Vector"])
    e = ra.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*K.lin("#0b3f8f"), 1)
    e[1].position, e[1].color = 1.0, (*K.lin("#c9a86a"), 1)
    for p_, q in ((0.50, "#1460b8"), (0.535, "#2f8fd0"), (0.545, "#4f9a4a"), (0.66, "#7f9a4e")):
        x = e.new(p_)
        x.color = (*K.lin(q), 1)
    ln(a.outputs["Fac"], ra.inputs[0])
    rc.color_ramp.elements[0].position, rc.color_ramp.elements[1].position = 0.52, 0.66
    ln(c.outputs["Fac"], rc.inputs[0])
    mx.data_type = "RGBA"
    mx.inputs["B"].default_value = (0.95, 0.96, 1.0, 1)
    ln(rc.outputs[0], mx.inputs["Factor"])
    ln(ra.outputs[0], mx.inputs["A"])
    ln(mx.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    lw, em = N("ShaderNodeLayerWeight"), N("ShaderNodeMath")
    lw.inputs["Blend"].default_value = 0.22
    em.operation, em.inputs[1].default_value = "MULTIPLY", 0.28
    b.inputs["Emission Color"].default_value = (*K.lin("#5fb4ff"), 1)
    ln(lw.outputs["Facing"], em.inputs[0])
    ln(em.outputs[0], b.inputs["Emission Strength"])
    ob = K.ball(name, r, at, m, seg=96, rot=(tilt, 0.2, 0.9))
    halo = bpy.data.materials.new(name + "_halo")
    halo.use_nodes = True
    n2 = halo.node_tree
    n2.nodes.clear()
    lw, pw, em, tr, ad, out = (n2.nodes.new(x) for x in ("ShaderNodeLayerWeight", "ShaderNodeMath", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))
    lw.inputs["Blend"].default_value = 0.5
    iv = n2.nodes.new("ShaderNodeMath")
    iv.operation, iv.inputs[0].default_value = "SUBTRACT", 1.0
    n2.links.new(lw.outputs["Facing"], iv.inputs[1])
    pw.operation, pw.inputs[1].default_value = "POWER", 3.0
    n2.links.new(iv.outputs[0], pw.inputs[0])
    n2.links.new(pw.outputs[0], em.inputs["Strength"])
    em.inputs["Color"].default_value = (*K.lin("#3f9cff"), 1)
    n2.links.new(em.outputs[0], ad.inputs[0])
    n2.links.new(tr.outputs[0], ad.inputs[1])
    n2.links.new(ad.outputs[0], out.inputs[0])
    halo.cycles.emission_sampling = "NONE"
    h = K.ball(name + "_h", r * 1.10, at, halo, seg=64)
    h.visible_shadow = h.visible_diffuse = False
    m.cycles.emission_sampling = "NONE"
    return ob, h


# ---------------------------------------------------------------- the dome
def geodesic(name, R_, at, frame, panel, window, wins, thick=0.05, inset=0.965, skip=lambda c: False):
    import bmesh

    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, -1), clear_outer=True)
    e = K.empty(name, at)
    vs, fs, mi, ws, wf = [], [], [], [], []
    for f in bm.faces:
        c = sum((v.co for v in f.verts), V((0, 0, 0))) / len(f.verts)
        if skip(c):
            continue
        win = wins(c)
        A, Q = (ws, wf) if win else (vs, fs)
        o = len(A)
        pts = [c + (v.co - c) * inset for v in f.verts]
        nm = c.normalized()
        n = len(pts)
        A += [tuple(p * R_) for p in pts] + [tuple((c + (p - c) * 0.90 - nm * (0 if win else thick * 0.6)) * R_) for p in pts]
        Q.append(tuple(range(o + n, o + 2 * n)))
        Q += [(o + i, o + (i + 1) % n, o + n + (i + 1) % n, o + n + i) for i in range(n)]
    if fs:
        BL.mesh(name + "_p", vs, fs, panel, smooth=False, parent=e)
    if wf:
        q = BL.mesh(name + "_w", ws, wf, window, smooth=False, parent=e)
        q.visible_shadow = False
    seen = set()
    cu = bpy.data.curves.new(name + "_f", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.030 * R_ / 3.2, 2
    for ed in bm.edges:
        a, b = ed.verts
        if skip((a.co + b.co) / 2):
            continue
        k = tuple(sorted((a.index, b.index)))
        if k in seen:
            continue
        seen.add(k)
        sp = cu.splines.new("POLY")
        sp.points.add(1)
        sp.points[0].co, sp.points[1].co = (*(a.co * R_), 1), (*(b.co * R_), 1)
    cu.materials.append(frame)
    K.link(bpy.data.objects.new(name + "_f", cu), e)
    bm.free()
    return e


def outside():
    white, steel, dark = K.mat("hull", "#e4e2db", 0.5, coat=0.1, bump=(20, 0.1)), K.mat("suitmetal", "#b9bec8", 0.28, metal=1.0), K.mat("suitdark", "#3b404c", 0.5)
    warm, orange = K.glow("domewin", "#ffc274", 3.2), K.mat("suitorange", "#e8792b", 0.45, coat=0.3)
    warm.cycles.emission_sampling = "NONE"
    e = geodesic("dome", 3.3, DOME, steel, white, warm, lambda c: 0.25 < c.z < 0.62 and c.y < 0.25 and (c.x * 7.3 + c.z * 5.1) % 1 < 0.55)
    K.lathe("dome_base", [(3.34, -0.4), (3.42, -0.4), (3.42, 0.16), (3.30, 0.20)], (0, 0, 0), dark, e, seg=64)
    tn = K.empty("tunnel", (1.6, -2.9, 0), e)
    tn.rotation_euler = (0, 0, math.radians(29))
    K.lathe("tun", [(1.02, 0), (1.02, 1.7), (1.10, 1.7), (1.10, 1.9), (0.9, 1.9), (0.9, 1.7)], (0, 0.6, 0.55), white, tn, rot=(math.pi / 2, 0, 0), seg=48)
    K.lathe("tund", [(0, 1.78), (0.86, 1.78), (0.90, 1.70)], (0, 0.6, 0.55), orange, tn, rot=(math.pi / 2, 0, 0), seg=48)
    K.lathe("tunw", [(0, 1.80), (0.26, 1.80), (0.30, 1.77)], (0, 0.6, 0.85), warm, tn, rot=(math.pi / 2, 0, 0), seg=32)
    # a dish and two solar panels
    d = K.empty("dish", (3.6, 1.0, 0), e)
    K.tube("mast", [(0, 0, 0), (0, 0, 2.4)], 0.05, steel, d)
    K.lathe("dishb", [(0, 0), (0.5, 0.08), (0.9, 0.28), (1.02, 0.42), (1.0, 0.44), (0.5, 0.12), (0, 0.04)], (0, 0, 2.5), white, d, rot=(math.radians(52), 0, math.radians(18)))
    cell = K.mat("cells", "#16306e", 0.18, metal=0.4, coat=1.0)
    for i in range(2):
        q = K.empty("sol", (-4.6 + 0.2 * i, -1.2 - 2.3 * i, 1.25), e)
        q.rotation_euler = (math.radians(48), 0, math.radians(-12))
        K.box("solp", (2.0, 1.3, 0.05), (0, 0, 0), steel, 0.01, q)
        for a in range(4):
            for b in range(3):
                K.box("cell", (0.45, 0.38, 0.02), (-0.72 + 0.48 * a, -0.41 + 0.41 * b, 0.03), cell, 0.004, q)
        K.tube("solm", [(0, 0, 0), (0, 0.5, -1.5)], 0.05, steel, q)


def rocket():
    white, orange, steel, dark = K.mat("hull2", "#efece4", 0.32, coat=0.5), K.mat("suitorange", "#e8792b", 0.45, coat=0.3), K.mat("suitmetal", "#b9bec8", 0.28, metal=1.0), K.mat("suitdark", "#3b404c", 0.5)
    r = K.empty("rocket", FAR)
    prof = [(0.55, 1.05), (0.95, 1.15), (1.22, 1.9), (1.38, 3.0), (1.36, 4.2), (1.18, 5.4), (0.86, 6.5), (0.44, 7.4), (0.12, 7.95), (0, 8.05)]
    K.lathe("rk_body", prof, (0, 0, 0), white, r, seg=72)
    K.lathe("rk_nose", [(0.875, 6.50), (0.46, 7.42), (0.14, 7.98), (0.03, 8.1), (0.03, 8.7), (0, 8.7)], (0, 0, 0), orange, r, seg=72)
    for z, q in ((2.2, 1.30), (4.75, 1.32)):
        K.lathe("rk_band", [(q - 0.03, z - 0.09), (q + 0.02, z - 0.08), (q + 0.02, z + 0.08), (q - 0.04, z + 0.09)], (0, 0, 0), orange if z > 3 else dark, r, seg=72)
    K.lathe("rk_noz", [(0.40, 1.15), (0.50, 0.95), (0.72, 0.62), (0.68, 0.62), (0.40, 1.0)], (0, 0, 0), dark, r, seg=48)
    for i in range(3):
        a = math.radians(90 + 120 * i)
        q = K.empty("rk_fin", (0, 0, 0), r)
        q.rotation_euler = (0, 0, a)
        pr = [(1.0, 2.9), (1.55, 2.0), (1.98, 0.9), (2.10, 0.05), (1.86, 0.05), (1.62, 0.75), (1.0, 1.35)]
        vs = [(x, y, z) for y in (-0.07, 0.07) for x, z in pr]
        n = len(pr)
        fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(j, (j + 1) % n + 0, (j + 1) % n + n, j + n) for j in range(n)]
        fin = BL.mesh("rk_finm", vs, [tuple(reversed(f_)) for f_ in fs], orange, smooth=False, parent=q)
        bv = fin.modifiers.new("b", "BEVEL")
        bv.width, bv.segments = 0.035, 3
        K.lathe("rk_foot", [(0, 0), (0.30, 0), (0.33, 0.05), (0.15, 0.12), (0, 0.12)], (1.98, 0, 0), steel, q, seg=32)
    win, wm = K.lathe("rk_win", [(0, 0.05), (0.34, 0.05), (0.36, 0.02)], (0, -1.30, 4.0), K.glow("rkwin", "#ffd38a", 4), r, rot=(math.pi / 2 - 0.02, 0, 0), seg=48), None
    K.lathe("rk_winr", [(0.33, 0.02), (0.33, 0.12), (0.45, 0.12), (0.47, 0.0)], (0, -1.30, 4.0), steel, r, rot=(math.pi / 2 - 0.02, 0, 0), seg=48)
    # the door, its light and the ladder
    dl = K.sheet("rk_dlight", lambda u, v: (1.345 * math.sin((u - 0.5) * 0.62), -1.345 * math.cos((u - 0.5) * 0.62) * (1 - 0.012 * v), 1.95 + 1.35 * v), 10, 6, K.glow("rkdoor", "#ffdf9f", 6), r)
    door = K.empty("rk_door", (-0.42, -1.28, 0), r)
    K.sheet("rk_doorm", lambda u, v: (0.84 * u, -0.10 * math.sin(math.pi * u) - 0.012, 1.93 + 1.39 * v), 10, 6, orange, door, thick=0.05)
    ld = K.empty("rk_ladder", (0, -1.36, 0), r)
    for k in (-1, 1):
        K.tube("rk_rail", [(k * 0.26, 0, 1.95), (k * 0.26, -0.55, 0.0)], 0.035, steel, ld)
    for i in range(6):
        z = 0.25 + 0.32 * i
        K.tube("rk_rung", [(-0.26, -0.55 * (1 - z / 1.95), z), (0.26, -0.55 * (1 - z / 1.95), z)], 0.026, steel, ld)
    # fire
    fl = K.empty("rk_fire", (0, 0, 0.70), r)
    fires = []
    for nme, col, st, sc in (("a", "#ff8a2a", 7, 1.0), ("b", "#ffe9b0", 22, 0.6)):
        g = K.glow("fire" + nme, col, st)
        g.cycles.emission_sampling = "NONE"
        o = K.lathe("rk_f" + nme, [(0.52 * sc, 0.0), (0.72 * sc, -0.6 * sc), (0.66 * sc, -1.5 * sc), (0.36 * sc, -2.7 * sc), (0.0, -3.9 * sc)], (0, 0, 0), g, fl, seg=32)
        o.visible_shadow = o.visible_diffuse = False
        fires.append(o)
    li = K.point("rk_light", (0, -0.4, 0.2), 0, "#ff9a4a", 0.6, r)
    return dict(root=r, door=door, fire=fl, fires=fires, flight=li, dlight=dl, ladder=ld, win=win, _w=wm)


def hatch():
    """A round door in the ground, with a wheel, a rim of light and a porthole."""
    st, dk = K.scan("hatchm", "metal_plate", 1.1, tint="#8f9aa6", fallback="#7b8794", rough=0.45), K.mat("suitdark", "#3b404c", 0.5)
    ye = K.mat("hatchy", "#e0a92c", 0.5, coat=0.2)
    r = K.empty("hatch", FAR)
    K.lathe("ha_rim", [(0.60, -0.3), (0.60, 0.05), (0.63, 0.075), (0.74, 0.075), (0.78, 0.04), (0.78, -0.3)], (0, 0, 0), dk, r, seg=72)
    for i in range(12):
        a = i * math.pi / 6
        K.lathe("ha_bolt", [(0, 0.03), (0.026, 0.03), (0.034, 0.0)], (0.695 * math.cos(a), 0.695 * math.sin(a), 0.072), st, r, seg=6)
    glow = K.glow("ha_glow", "#5dffc0", 0.0)
    K.lathe("ha_seam", [(0.55, 0.02), (0.605, 0.025)], (0, 0, 0), glow, r, seg=72)
    lid = K.empty("ha_lid", (0, 0, 0), r)
    K.lathe("ha_lidm", [(0, 0.085), (0.42, 0.080), (0.46, 0.092), (0.54, 0.085), (0.572, 0.055), (0.572, 0.0)], (0, 0, 0), st, lid, seg=72)
    K.lathe("ha_ring", [(0.43, 0.082), (0.44, 0.100), (0.50, 0.100), (0.51, 0.088)], (0, 0, 0), ye, lid, seg=72)
    wh = K.empty("ha_wheel", (0, 0, 0.19), lid)
    K.tube("ha_w", [(0.22 * math.cos(a), 0.22 * math.sin(a), 0) for a in [i * math.pi / 12 for i in range(24)]], 0.024, ye, wh, cyclic=True)
    for i in range(3):
        a = i * math.pi / 3
        K.tube("ha_s", [(-0.22 * math.cos(a), -0.22 * math.sin(a), 0), (0.22 * math.cos(a), 0.22 * math.sin(a), 0)], 0.017, ye, wh)
    K.lathe("ha_hub", [(0, 0.03), (0.05, 0.03), (0.06, 0.0), (0.05, -0.10), (0.0, -0.10)], (0, 0, 0), dk, wh, seg=24)
    li = K.point("ha_light", (0, 0, 0.35), 0, "#5dffc0", 0.35, r)
    return dict(root=r, lid=lid, wheel=wh, glow=glow, light=li)


# ---------------------------------------------------------------- broccoli
def broccoli(name="broc", s=1.0, seed=3):
    rng = random.Random(seed)
    e = K.empty(name, FAR)
    st, hd = K.mat("br_stem", "#a9cf72", 0.5, sss=0.2), K.mat("br_head", "#3f8f34", 0.75, sss=0.08, bump=(26, 1.0))
    K.clay(name + "_s", [("caps", (0, 0, -0.075 * s), (0, 0, 0.0), 0.022 * s, 0.026 * s)] + [("caps", (0, 0, -0.02 * s), (0.045 * s * math.cos(a), 0.045 * s * math.sin(a), 0.035 * s), 0.018 * s, 0.018 * s) for a in [i * 1.257 for i in range(5)]], st, voxel=0.004 * s, smooth_it=3, parent=e)
    parts = [("ball", (0, 0, 0.055 * s), 0.052 * s)]
    for i in range(46):
        a, z = rng.uniform(0, 6.283), rng.uniform(-0.15, 1)
        q = math.sqrt(max(0, 1 - z * z))
        parts.append(("ball", (0.066 * s * q * math.cos(a), 0.066 * s * q * math.sin(a), (0.048 + 0.042 * z) * s), rng.uniform(0.014, 0.022) * s))
    K.clay(name + "_h", parts, hd, voxel=0.0042 * s, smooth_it=2, parent=e)
    return e


def can_mesh():
    """One tin of broccoli as a single mesh with several materials: linked copies cost nothing."""
    st, gr, cr, dk = K.mat("tin", "#c9ccd2", 0.25, metal=1.0), K.mat("lab_g", "#2f8a45", 0.45, coat=0.3), K.mat("lab_c", "#f3ecd2", 0.5), K.mat("br_head", "#3f8f34", 0.75, sss=0.08)
    ob = [K.lathe("can_b", [(0, 0), (0.048, 0), (0.052, 0.004), (0.050, 0.012), (0.050, 0.122), (0.052, 0.130), (0.049, 0.134), (0.046, 0.128), (0, 0.127)], (0, 0, 0), st, seg=28),
          K.lathe("can_l", [(0.0508, 0.014), (0.0512, 0.016), (0.0512, 0.118), (0.0508, 0.120)], (0, 0, 0), gr, seg=28)]  # fmt: skip
    ob.append(K.sheet("can_c", lambda u, v: ((0.0522) * math.sin((u - 0.5) * 1.9), -0.0522 * math.cos((u - 0.5) * 1.9), 0.066 + 0.036 * (2 * v - 1) * math.sqrt(max(0, 1 - (2 * u - 1) ** 2))), 16, 4, cr))
    for x, z, q in ((0, 0.078, 0.014), (-0.014, 0.072, 0.012), (0.014, 0.072, 0.012), (-0.007, 0.088, 0.011), (0.008, 0.088, 0.011)):
        b = K.ball("can_d", 1.0, (0, 0, 0), dk, seg=12)
        b.data.transform(K.Matrix.Translation((x, -0.0515 + abs(x) * 0.15, z)) @ K.Matrix.Diagonal((q, 0.005, q, 1)))
        b.scale = (1, 1, 1)
        ob.append(b)
    ob.append(K.box("can_t", (0.010, 0.006, 0.026), (0, -0.0520, 0.050), K.mat("br_stem", "#a9cf72", 0.5, sss=0.2), 0.002))
    dg = bpy.context.evaluated_depsgraph_get()
    vs, fs, mi, mats = [], [], [], []
    for o in ob:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        n0 = len(vs)
        M = o.matrix_world
        vs += [tuple(M @ v.co) for v in me.vertices]
        m = o.data.materials[0]
        if m not in mats:
            mats.append(m)
        for p in me.polygons:
            fs.append(tuple(n0 + i for i in p.vertices))
            mi.append(mats.index(m))
        o.hide_render = True
        o.location = FAR
    r = BL.mesh("can", vs, fs, mats, mi=mi)
    r.location = FAR
    return r


def inside(can):
    white, steel, dark = K.mat("pad", "#d8d4c8", 0.8, sheen=0.3, bump=(12, 0.25)), K.mat("suitmetal", "#b9bec8", 0.28, metal=1.0), K.mat("suitdark", "#3b404c", 0.5)
    wood = K.scan("in_floor", "rough_wood", 1.4, tint="#8a7460", fallback="#7a6248", rough=0.6)
    g = C.glass("window")
    geodesic("indome", 3.25, I, steel, white, g, lambda c: c.y > 0.15 and 0.30 < c.z < 0.86 and abs(c.x) < 0.62, thick=0.02, skip=lambda c: c.y < -0.42)
    K.sheet("in_wall", lambda u, v: (I.x + 3.27 * math.sin(math.radians(-125 + 250 * u)), I.y + 3.27 * math.cos(math.radians(-125 + 250 * u)), I.z - 0.05 + 0.32 * v), 60, 2, dark, thick=0.05)
    vs, fs = [], []
    for i in range(24):  # planks
        x = -3.45 + 0.30 * i
        L = math.sqrt(max(0.3, 3.45**2 - x * x))
        BL.block(vs, fs, (I.x + x + 0.15, I.y, I.z - 0.03), (0.146, L, 0.03), 0.008, 0.002, i)
    BL.mesh("in_planks", vs, fs, wood)
    # shelves bent along the wall, full of tins
    sh = K.mat("shelf", "#5a6272", 0.4, metal=0.6)
    rng = random.Random(5)
    n = 0
    for lv in range(6):
        z = 0.10 + 0.235 * lv
        r = 2.72 - 0.045 * lv * lv * 0.55
        K.sheet("in_sh", lambda u, v, r=r, z=z: (I.x + (r + 0.30 * v) * math.sin(math.radians(-58 + 116 * u)), I.y + (r + 0.30 * v) * math.cos(math.radians(-58 + 116 * u)), I.z + z), 40, 2, sh, thick=0.018)
        for ro in range(2):
            rr = r + 0.07 + 0.115 * ro
            m = int(rr * math.radians(114) / 0.112)
            for i in range(m):
                if rng.random() < 0.04:
                    continue
                a = math.radians(-57 + 114 * (i + 0.5) / m)
                q = K.link(bpy.data.objects.new("can_i", can.data))
                q.location = (I.x + rr * math.sin(a), I.y + rr * math.cos(a), I.z + z + 0.010)
                q.rotation_euler = (0, 0, -a + rng.uniform(-0.35, 0.35))
                n += 1
    for a in (-58, -29, 0, 29, 58):
        w = math.radians(a)
        K.box("in_post", (0.04, 0.30, 1.36), (I.x + 2.80 * math.sin(w), I.y + 2.80 * math.cos(w), I.z + 0.68), sh, 0.006, rot=(0, 0, -w))
    # a bunk on the left, a table with a lamp and a plant on the right
    b = K.empty("bunk", I + V((-2.05, 0.25, 0)))
    b.rotation_euler = (0, 0, math.radians(18))
    K.box("bk_f", (0.86, 1.95, 0.12), (0, 0, 0.36), steel, 0.02, b)
    for x in (-0.38, 0.38):
        for y in (-0.88, 0.88):
            K.tube("bk_l", [(x, y, 0), (x, y, 0.36)], 0.025, steel, b)
    K.clay("bk_m", [("caps", (-0.30, y, 0.47), (0.30, y, 0.47), 0.085, 0.085) for y in [-0.85 + 0.17 * i for i in range(11)]], K.mat("mattress", "#e9dfc6", 0.9, sheen=0.3), voxel=0.02, smooth_it=4, parent=b)
    K.clay("bk_p", [("ball", (0, 0.74, 0.60), (0.32, 0.17, 0.085))], P.cloth_mat("pillow", "#f4efe2", "knit"), voxel=0.015, smooth_it=4, parent=b)
    K.sheet("bk_b", lambda u, v: (-0.46 + 0.92 * u, -0.95 + 1.15 * v, 0.565 + 0.02 * math.sin(9 * u + 6 * v) + 0.015 * math.sin(17 * v - 5 * u) - 0.20 * max(0, abs(2 * u - 1) - 0.82) / 0.18), 40, 40, P.cloth_mat("bkblanket", "#c8552e", "knit"), b, thick=0.02)
    t = K.empty("table", I + V((2.05, 0.55, 0)))
    K.lathe("tb_t", [(0, 0.70), (0.48, 0.70), (0.50, 0.72), (0.48, 0.745), (0, 0.745)], (0, 0, 0), white, t, seg=48)
    K.tube("tb_l", [(0, 0, 0), (0, 0, 0.7)], 0.05, steel, t)
    K.lathe("tb_pot", [(0, 0), (0.08, 0), (0.105, 0.14), (0.095, 0.14), (0.085, 0.12), (0, 0.12)], (-0.12, -0.05, 0.745), K.mat("pot", "#c96f45", 0.7), t)
    lf = K.mat("leaf", "#4f9a48", 0.5, sss=0.15)
    for i in range(9):
        a, h = i * 2.4, 0.16 + 0.03 * (i % 4)
        K.tube("tb_leaf", [(-0.12, -0.05, 0.86), (-0.12 + 0.06 * math.cos(a), -0.05 + 0.06 * math.sin(a), 0.90 + h), (-0.12 + 0.18 * math.cos(a), -0.05 + 0.18 * math.sin(a), 0.86 + h)], 0.020, lf, t, radii=[0.3, 1.0, 0.1])
    for i in range(3):
        q = K.link(bpy.data.objects.new("can_t", can.data), t)
        q.location = (0.16 - 0.10 * i, 0.16 + 0.05 * (i % 2), 0.745)
    # a hanging lamp
    cb = K.tube("lamp_c", [I + V((0.25, 0.4, 3.2)), I + V((0.25, 0.4, 2.62))], 0.010, dark)
    sh_ = K.lathe("lamp_s", [(0.05, 0.20), (0.10, 0.17), (0.26, 0.0), (0.25, 0.0), (0.09, 0.15), (0.04, 0.18)], I + V((0.25, 0.4, 2.42)), K.mat("suitorange", "#e8792b", 0.45, coat=0.3), seg=48)
    bulb = K.glow("bulb", "#ffe0a8", 8)
    K.ball("lamp_b", 0.055, I + V((0.25, 0.4, 2.47)), bulb)
    return dict(n=n, bulb=bulb, _=(cb, sh_))


# ---------------------------------------------------------------- the Moon seen from the Earth
def face_image(n=1024):
    """The drawing on the Moon: two eyes, a very sad mouth and a tear."""
    v, u = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    M = np.zeros((n, n))

    def stroke(pts, w):
        nonlocal M
        D, _, _ = along(u, v, pts)
        M = np.maximum(M, np.clip((w - D) / 0.012 + 0.5, 0, 1))

    for pts in FACE:
        stroke(pts, 0.036)
    im = bpy.data.images.new("face", n, n, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    px = np.ones((n, n, 4), np.float32)
    px[..., :3] = M[..., None]
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def _arc(cx, cy, rx, ry, a, b, n=40):
    return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


# in units of the Moon's radius, y up
FACE = [_arc(0, 0.02, 0.66, 0.66, 90, 450, 90), _arc(-0.24, 0.20, 0.10, 0.14, 0, 360), _arc(0.24, 0.20, 0.10, 0.14, 0, 360), _arc(0, -0.45, 0.25, 0.20, 160, 20), [(-0.37, 0.03), (-0.43, -0.11), *_arc(-0.37, -0.13, 0.06, 0.065, 170, 370, 14), (-0.37, 0.03)]]


def moon(at, r):
    m = bpy.data.materials.new("moonm")
    m.use_nodes = True
    nt = m.node_tree
    N, ln = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 1
    tc, mp, n1, n2, rp, vo, bp = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"), N("ShaderNodeTexVoronoi"), N("ShaderNodeBump")
    mp.inputs["Scale"].default_value = (1, 1, 1)
    ln(tc.outputs["Object"], mp.inputs["Vector"])
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 1.7, 6
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 16, 6
    vo.feature, vo.inputs["Scale"].default_value = "SMOOTH_F1", 7
    for q in (n1, n2, vo):
        ln(mp.outputs[0], q.inputs["Vector"])
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.40, (*K.lin("#8d8c90"), 1), 0.60, (*K.lin("#d9d4c8"), 1)
    ln(n1.outputs["Fac"], rp.inputs[0])
    ad = N("ShaderNodeMath")
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.5
    ln(n2.outputs["Fac"], ad.inputs[0])
    ln(vo.outputs["Distance"], ad.inputs[2])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.35, 0.05 * r
    ln(ad.outputs[0], bp.inputs["Height"])
    ln(bp.outputs[0], b.inputs["Normal"])
    im = N("ShaderNodeTexImage")
    im.image, im.extension = face_image(), "CLIP"
    sp, cb, mr = N("ShaderNodeSeparateXYZ"), N("ShaderNodeCombineXYZ"), []
    ln(mp.outputs[0], sp.inputs[0])
    for a, q in (("X", 0), ("Z", 1)):
        h = N("ShaderNodeMath")
        h.operation, h.inputs[1].default_value, h.inputs[2].default_value = "MULTIPLY_ADD", 0.5, 0.5
        ln(sp.outputs[a], h.inputs[0])
        ln(h.outputs[0], cb.inputs[q])
        mr.append(h)
    ln(cb.outputs[0], im.inputs["Vector"])
    fr = N("ShaderNodeMath")
    fr.operation, fr.inputs[1].default_value = "LESS_THAN", 0.0
    ln(sp.outputs["Y"], fr.inputs[0])
    mu = N("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    ln(im.outputs["Color"], mu.inputs[0])
    ln(fr.outputs[0], mu.inputs[1])
    mx = N("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["B"].default_value = (*K.lin("#3d3b44"), 1)
    ln(mu.outputs[0], mx.inputs["Factor"])
    ln(rp.outputs[0], mx.inputs["A"])
    ln(mx.outputs["Result"], b.inputs["Base Color"])
    ln(mx.outputs["Result"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.55
    m.cycles.emission_sampling = "NONE"
    ob = K.ball("moon", r, at, m, seg=96, rot=(math.radians(32), 0, -math.radians(5.4)))
    ob.visible_shadow = False
    return ob


def garden():
    """A hill at night: grass, a fence, a little house with its window lit, a telescope."""
    gr = K.mat("grassy", "#3f6b3a", 0.95, sheen=0.2)
    rng = random.Random(8)
    vs, fs = [], []
    n = 60
    hz = lambda x, y: 0.35 * math.exp(-((x * x + (y - 0.5) ** 2) / 9)) - 0.035 * max(0, y - 2) ** 1.4 + 0.03 * math.sin(3 * x + 2 * y)  # noqa: E731
    for j in range(n):
        for i in range(n):
            x, y = -9 + 18 * i / (n - 1), -4 + 20 * j / (n - 1)
            vs.append((T.x + x, T.y + y, hz(x, y)))
    fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    BL.mesh("lawn", vs, fs, gr)
    # blades of grass: one mesh of thin triangles
    vs, fs = [], []
    bl = K.mat("blade", "#5c9a4a", 0.6, sss=0.1)
    BL.vary(bl, 0.6, 1.25)
    for _ in range(26000):
        x, y = rng.gauss(0, 2.3), rng.uniform(-3.4, 5.5)
        z, a, h = hz(x, y), rng.uniform(0, 6.283), rng.uniform(0.05, 0.14)
        dx, dy = 0.006 * math.cos(a), 0.006 * math.sin(a)
        bx, by = rng.gauss(0, 0.035), rng.gauss(0, 0.035)
        o = len(vs)
        vs += [(T.x + x - dx, T.y + y - dy, z - 0.01), (T.x + x + dx, T.y + y + dy, z - 0.01), (T.x + x + bx * 0.4 + dx * 0.7, T.y + y + by * 0.4 + dy * 0.7, z + h * 0.6), (T.x + x + bx, T.y + y + by, z + h)]
        fs += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
    BL.mesh("blades", vs, fs, bl, smooth=False)
    # the house far away on the left, two round trees
    h = K.empty("house", T + V((-3.4, 9.5, -0.55)))
    h.rotation_euler = (0, 0, math.radians(20))
    K.box("ho_w", (2.6, 2.2, 1.9), (0, 0, 0.95), K.mat("ho_wall", "#c9b79a", 0.85), 0.03, h)
    roof = K.mat("ho_roof", "#8a3f33", 0.7)
    for k in (-1, 1):
        K.box("ho_r", (1.75, 2.6, 0.10), (k * 0.70, 0, 2.38), roof, 0.02, h, rot=(0, k * math.radians(37), 0))
    K.box("ho_g", (1.8, 2.1, 0.9), (0, 0.0, 2.0), K.mat("ho_wall", "#c9b79a", 0.85), 0.02, h, rot=(0, 0, 0)).hide_render = True
    K.box("ho_win", (0.62, 0.05, 0.62), (0.45, -1.10, 1.05), K.glow("ho_light", "#ffc56a", 7), 0.01, h)
    for a in ((0.70, 0.05), (0.05, 0.70)):
        K.box("ho_fr", (a[0], 0.07, a[1]), (0.45, -1.12, 1.05), K.mat("ho_white", "#efe9dc", 0.6), 0.006, h)
    for x, y, q in ((3.4, 8.0, 1.0), (4.8, 10.0, 1.3), (-5.8, 8.0, 0.9)):
        tr = K.empty("tree", T + V((x, y, hz(x, y))))
        K.tube("tr_t", [(0, 0, 0), (0.03, 0, 0.9 * q), (0, 0, 1.6 * q)], 0.11 * q, K.mat("bark", "#4a3626", 0.9), tr)
        K.clay("tr_l", [("ball", (rng.gauss(0, 0.42) * q, rng.gauss(0, 0.42) * q, (1.9 + rng.gauss(0, 0.35)) * q), rng.uniform(0.34, 0.55) * q) for _ in range(16)], K.mat("leaves", "#2f5a34", 0.85, bump=(20, 1.0)), voxel=0.05, smooth_it=2, parent=tr)
    for i in range(15):
        x = -5.6 + 0.8 * i
        K.box("fence", (0.11, 0.035, 0.75), (T.x + x, T.y + 5.6, hz(x, 5.6) + 0.32), K.mat("ho_white", "#efe9dc", 0.6), 0.012)
    K.box("fencer", (12, 0.03, 0.08), (T.x, T.y + 5.63, hz(0, 5.6) + 0.45), K.mat("ho_white", "#efe9dc", 0.6), 0.012)
    # the telescope
    br, dk = K.mat("brass2", "#d9a441", 0.22, metal=1.0), K.mat("tele", "#24406e", 0.35, coat=0.6)
    tl = K.empty("tele", T + V((0.30, 0.10, 0.36)))
    for i in range(3):
        a = math.radians(90 + 120 * i)
        K.tube("tl_leg", [(0, 0, 0.72), (0.34 * math.cos(a), 0.34 * math.sin(a), 0)], 0.020, K.mat("tl_wood", "#8a5a34", 0.6), tl)
    K.lathe("tl_head", [(0, 0.70), (0.05, 0.70), (0.055, 0.78), (0, 0.80)], (0, 0, 0), br, tl)
    tl.scale = (1.3, 1.3, 1.3)
    tb = K.empty("tl_tube", (0, 0, 0.84), tl)
    tb.rotation_euler = V((9, 95, 60)).to_track_quat("Z", "Y").to_euler()
    K.lathe("tl_b", [(0, -0.38), (0.032, -0.38), (0.036, -0.30), (0.036, -0.12), (0.050, -0.10), (0.050, 0.18), (0.064, 0.20), (0.064, 0.52), (0.058, 0.52), (0.055, 0.40), (0, 0.40)], (0, 0, 0), dk, tb, seg=40)
    for z, q in ((-0.37, 0.040), (-0.11, 0.054), (0.19, 0.068), (0.51, 0.068)):
        K.lathe("tl_r", [(q - 0.012, z - 0.014), (q, z - 0.012), (q, z + 0.012), (q - 0.012, z + 0.014)], (0, 0, 0), br, tb, seg=40)
    return dict(tele=tb, hz=hz)


def football():
    e = K.empty("ball", FAR)
    K.ball("fb", 0.115, (0, 0, 0), K.mat("fb_w", "#f4f2ea", 0.45, coat=0.3), e, seg=40)
    bk = K.mat("fb_k", "#22242a", 0.45, coat=0.3)
    ph = (1 + 5**0.5) / 2
    for a, b, c in [(0, s1, s2 * ph) for s1 in (-1, 1) for s2 in (-1, 1)]:
        for d in (V((a, b, c)), V((b, c, a)), V((c, a, b))):
            d = d.normalized()
            x = d.orthogonal().normalized()
            y = d.cross(x)
            vs = [tuple(d * 0.1175)] + [tuple((d + (x * math.cos(w) + y * math.sin(w)) * 0.36).normalized() * 0.1172) for w in [2 * math.pi * i / 5 for i in range(5)]]
            BL.mesh("fb_p", vs, [(0, 1 + i, 1 + (i + 1) % 5) for i in range(5)], bk, parent=e)
    return e


def build():
    r = {}
    r["far"], g = far_ground()
    r["patch"] = Dust("patch", (0, 0, 0), 16.0, 16.0, 0.042, 4, AREA, calm=2.2)
    r["field"] = Dust("field", F0, 46, 74, 0.15, 9, (-23, 23, -37, 37), span=5.0, density=2.2)
    rng = random.Random(21)
    spots = []
    for _ in range(230):
        a, d = rng.uniform(0, 6.283), 3.0 + 60 * rng.random() ** 2.4
        x, y = d * math.cos(a), d * math.sin(a)
        if (V((x, y, 0)) - DOME).length < 4.6 or abs(x) < 1.6 and -7 < y < 3 or (abs(x - 3.0) < 2.4 and 9 < y < 16):
            continue
        q = rng.uniform(0.04, 0.16) + 0.55 * rng.random() ** 6 * min(1, d / 12)
        spots.append(((x, y, height(g, x, y) + q * 0.25), q, rng.uniform(0.55, 0.85)))
    rk = K.mat("moonrock", "#86858a", 0.95, bump=(7, 0.8))
    BL.vary(rk, 0.75, 1.1)
    BL.rocks("rocks", spots, rk, 3)
    r["space"] = sky()
    r["earth"] = earth("earth", (-20, 132, 74), 15.0)
    outside()
    r["rocket"], r["hatch"] = rocket(), hatch()
    can = can_mesh()
    r["in"] = inside(can)
    r["can"] = can
    r["open"] = K.link(bpy.data.objects.new("can_o", can.data))
    r["broc"] = [broccoli(f"broc{i}", (0.95, 0.75, 0.62)[i], 3 + i) for i in range(3)]
    r["moon"] = moon(T + V((9, 95, 60)), 15.0)
    r["garden"] = garden()
    r["ball"] = football()
    # small things in the hand
    st, dk, ye = K.mat("suitmetal", "#b9bec8", 0.28, metal=1.0), K.mat("suitdark", "#3b404c", 0.5), K.mat("suitorange", "#e8792b", 0.45, coat=0.3)
    ph = K.empty("phone", FAR)
    K.box("ph_b", (0.085, 0.011, 0.170), (0, 0, 0), dk, 0.005, ph)
    K.box("ph_s", (0.076, 0.002, 0.155), (0, 0.0065, 0), K.glow("phscreen", "#bfe0ff", 1.2), 0.002, ph)
    r["phone"] = ph
    sp = K.empty("spoon", FAR)
    K.clay("sp_b", [("ball", (0, 0, 0.125), (0.023, 0.008, 0.031)), ("caps", (0, 0, 0.10), (0, 0, -0.06), 0.0055, 0.0075)], st, voxel=0.0028, smooth_it=2, parent=sp)
    r["spoon"] = sp
    pole = K.empty("pole", FAR)
    K.tube("po_m", [(0, 0, -0.4), (0, 0, 1.0)], 0.014, st, pole)
    K.tube("po_g", [(0, 0, -0.42), (0, 0, -0.14)], 0.021, ye, pole)
    r["pole"] = pole
    r["string"] = K.tube("bait", [(0, 0, 0), (0, 0, -1)], 0.004, K.mat("cord", "#e9dfc6", 0.8), kind="POLY")
    r["string"].location = FAR
    r["puffs"] = BL.puffs("dustcloud", "#b4b0a8", 14)
    r["puffs2"] = BL.puffs("dustcloud2", "#b4b0a8", 9)
    # lamps
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.angle, sun.color = 5, math.radians(0.9), K.lin("#fff3df")
    r["sun"] = K.link(bpy.data.objects.new("sun", sun))
    r["fill"] = K.area("fill", (3, -7, 4), (0, 0, 1), 5, 0, "#8fb4ff")
    r["rim"] = K.area("rim", (-3, 5, 4), (0, 0, 1.2), 2.5, 0, "#bcd6ff")
    r["lamp"] = K.point("lamp", I + V((0.25, 0.4, 2.36)), 0, "#ffcf8f", 0.10)
    r["ikey"] = K.area("ikey", I + V((1.8, -2.4, 2.3)), I + V((0, 0.2, 1.2)), 1.4, 0, "#fff0dc")
    r["inight"] = K.area("inight", I + V((-1.4, 2.6, 2.9)), I + V((0, 0, 0.6)), 1.6, 0, "#6f9cff")
    r["gkey"] = K.area("gkey", T + V((4, 5, 6)), T + V((0, 0, 1)), 3.0, 0, "#9db8ff")
    r["gwarm"] = K.area("gwarm", T + V((-2.6, -1.6, 1.8)), T + V((0, 0, 1)), 1.0, 0, "#ffcf98")
    r["char"] = K.area("char", (0, 0, 0), (0, 1, 0), 0.7, 0, "#fff2e2")
    return r


_ = UP = V((0, 0, 1))
