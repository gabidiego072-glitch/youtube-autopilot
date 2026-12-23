"""A muddy field at dawn: ground, puddles, straw, bare trees far away in the fog, banners, and what flies about."""

from __future__ import annotations

import math
import random

import bpy
import numpy as np

from film3d.lib import kit as K
from render_engines.core import assets

V = K.V


def high(x, y):
    """Height of the ground."""
    z = 0.020 * np.sin(1.3 * x + 0.6 * y) + 0.016 * np.sin(2.9 * y - 1.1 * x + 1) + 0.011 * np.sin(5.3 * x + 4.1 * y + 2)
    z += 0.007 * np.sin(11 * x - 7 * y) + 0.006 * np.sin(9 * x + 13 * y + 0.5) + 0.004 * np.sin(23 * x + 17 * y)
    return z - 0.004


def ground():
    mud = K.scan("mud", "brown_mud_leaves_01", 2.6, tint="#b8a894", fallback="#3a2c20", rough=0.6, bump=1.6, coat=0.22)
    b = mud.node_tree.nodes["Principled BSDF"]
    b.inputs["Coat Roughness"].default_value = 0.25
    dry = K.scan("dry", "brown_mud_leaves_01", 2.6, tint="#a89a86", fallback="#3a2c20", rough=0.9, bump=1.2)
    for name, half, n, z in (("near", 14, 560, 0.0), ("far", 130, 200, -0.03)):
        g = np.linspace(-half, half, n + 1)
        X, Y = np.meshgrid(g, g)
        Z = high(X, Y) + z
        if name == "near":  # prints of a thousand boots
            rng = np.random.default_rng(4)
            step = g[1] - g[0]
            for _ in range(1500):
                x, y, a = rng.uniform(-half, half), rng.uniform(-half, half), rng.uniform(0, 6.3)
                i, j = int((y + half) / step), int((x + half) / step)
                s = slice(max(0, i - 5), i + 6), slice(max(0, j - 5), j + 6)
                dx, dy = X[s] - x, Y[s] - y
                u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
                d = np.hypot(u / 0.145, v / 0.06)
                Z[s] += -0.022 * np.exp(-(d**4)) + 0.010 * np.exp(-(((d - 1.35) / 0.3) ** 2))
            edge = np.clip((half - np.maximum(abs(X), abs(Y))) / 1.5, 0, 1)
            Z = Z * edge + 0.004 * (1 - edge)
        co = np.stack([X, Y, Z], -1).reshape(-1, 3)
        i = np.arange(n)[:, None] * (n + 1) + np.arange(n)[None]
        f = np.stack([i, i + 1, i + n + 2, i + n + 1], -1).reshape(-1, 4)
        me = bpy.data.meshes.new(name)
        me.from_pydata(co, [], f)
        me.materials.append(mud if name == "near" else dry)
        me.polygons.foreach_set("use_smooth", [True] * len(f))
        K.link(bpy.data.objects.new(name, me))
    water = K.mat("water", "#17130e", 0.035, coat=0.0)
    water.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.7
    me = bpy.data.meshes.new("water")
    me.from_pydata([(-14, -14, -0.030), (14, -14, -0.030), (14, 14, -0.030), (-14, 14, -0.030)], [], [(0, 1, 2, 3)])
    me.materials.append(water)
    K.link(bpy.data.objects.new("water", me))


def straw():
    rng = random.Random(3)
    ms = [K.mat(f"straw{i}", c, 0.8, sheen=0.2) for i, c in enumerate(("#8a7648", "#6e6238", "#57552c"))]
    tufts = []
    for k in range(6):
        co, fs, mi = [], [], []
        for _ in range(46):
            a, r = rng.uniform(0, 6.3), rng.uniform(0, 0.07)
            p = V((r * math.cos(a), r * math.sin(a), -0.01))
            d = V((math.cos(a) * rng.uniform(0.1, 0.9), math.sin(a) * rng.uniform(0.1, 0.9), 1)).normalized()
            h, w = rng.uniform(0.07, 0.30), rng.uniform(0.0012, 0.0028)
            s = V((-math.sin(a), math.cos(a), 0)) * w
            k0 = len(co)
            for q in range(4):
                t = q / 3
                c = p + d * h * t + V((d.x, d.y, -0.55)) * h * 0.55 * t * t
                co += [c - s * (1 - 0.8 * t), c + s * (1 - 0.8 * t)]
            fs += [(k0 + 2 * q, k0 + 2 * q + 1, k0 + 2 * q + 3, k0 + 2 * q + 2) for q in range(3)]
            mi += [rng.randrange(3)] * 3
        me = bpy.data.meshes.new(f"tuft{k}")
        me.from_pydata(co, [], fs)
        for m in ms:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", mi)
        tufts.append(me)
    for _ in range(3600):
        q = rng.random() ** 0.7 * 34
        a = rng.uniform(0, 6.3)
        x, y = q * math.cos(a), q * math.sin(a)
        if math.sin(0.7 * x + 1) * math.sin(0.8 * y) < -0.1:
            continue
        o = K.link(bpy.data.objects.new("tuft", rng.choice(tufts)))
        o.location = (x, y, float(high(x, y)) - 0.005)
        o.rotation_euler = (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, 6.3))
        o.scale = (rng.uniform(0.7, 1.5),) * 3


def trees():
    rng = random.Random(9)
    bark = K.mat("bark", "#1c1712", 0.95)
    kinds = []
    for k in range(5):
        cu = bpy.data.curves.new(f"tree{k}", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 1.0, 0

        def grow(p, d, ln, r, lv, cu=cu):
            n = 6
            s = cu.splines.new("POLY")
            s.points.add(n)
            q = V(p)
            for i in range(n + 1):
                s.points[i].co = (*q, 1)
                s.points[i].radius = r * (1 - 0.55 * i / n)
                d = (d + V((rng.gauss(0, 0.16), rng.gauss(0, 0.16), 0.05))).normalized()
                if lv < 4 and i > (1 if lv else 2):
                    for _ in range(2 if lv < 3 else 1):
                        a = rng.uniform(0, 6.3)
                        e = (d * 0.75 + V((math.cos(a), math.sin(a), 0.25)) * rng.uniform(0.6, 1.0)).normalized()
                        grow(q, e, ln * rng.uniform(0.42, 0.66), r * 0.45 * (1 - 0.5 * i / n), lv + 1)
                q = q + d * ln / n

        grow((0, 0, -0.2), V((0, 0, 1)), rng.uniform(6, 8), 0.24, 1)
        cu.materials.append(bark)
        kinds.append(cu)
    for i in range(120):
        a, q = i / 120 * 6.283 + rng.uniform(-0.03, 0.03), rng.uniform(42, 85)
        o = K.link(bpy.data.objects.new("tree", rng.choice(kinds)))
        o.location = (q * math.cos(a), q * math.sin(a), 0)
        s = rng.uniform(0.9, 1.7)
        o.rotation_euler, o.scale = (0, 0, rng.uniform(0, 6.3)), (s, s, s)


def banner(name, cols, kind=0, h=4.2, size=(1.1, 1.7)):
    """A pole with a flag that the wind moves."""
    e = K.empty(name)
    wood = K.mat("polew", "#4a3522", 0.8, bump=(40, 0.4))
    K.tube("pole", [(0, 0, -0.1), (0, 0, h)], 0.018, wood, e)
    K.tube("tip", [(0, 0, h), (0, 0, h + 0.05), (0, 0, h + 0.24)], 0.02, K.mat("tipm", "#8d9094", 0.35, metal=1.0), e, radii=[0.8, 1.3, 0.05])
    nx, nz = 60, 90
    co = [(size[0] * i / nx, 0, h - 0.08 - size[1] * j / nz * (1 - 0.26 * (1 - abs(2 * i / nx - 1)) * (j / nz) ** 2)) for j in range(nz + 1) for i in range(nx + 1)]
    fs, mi = [], []
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            fs.append((a, a + 1, a + nx + 2, a + nx + 1))
            u, v = i / nx - 0.5, j / nz - 0.34
            k = v + 0.03 - 0.62 * abs(u) if kind else abs(u) * 1.5 + abs(v)  # chevrons, or a lozenge
            mi.append(int((0 < k % 0.17 < 0.085 and -0.2 < k < 0.14) if kind else 0.17 < k < 0.36))
    me = bpy.data.meshes.new(name)
    me.from_pydata(co, [], fs)
    for c in cols:
        me.materials.append(cloth(c))
    me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", [True] * len(fs))
    o = K.link(bpy.data.objects.new(name + "f", me), e)
    o.shape_key_add(name="Basis")
    return e, o, np.array(co), size


def flap(b, t, ph=0.0):
    """The flag at t seconds: a wave that grows towards the free edge."""
    _e, o, co, size = b
    u = co[:, 0] / size[0]
    z = co[:, 2]
    y = (0.16 * np.sin(5.2 * u * 1.3 - 7.5 * t + 1.3 * z + ph) + 0.06 * np.sin(11 * u - 12 * t + 3 * z + 2 * ph)) * u**0.8
    out = co.copy()
    out[:, 1] += y
    out[:, 0] *= 0.93 + 0.04 * np.sin(3 * t + ph)
    out[:, 2] -= 0.12 * u * (1 + 0.4 * np.sin(2.3 * t + ph)) * 1.0
    return o, out


def cloth(c):
    m = bpy.data.materials.get("flag" + c)
    if m:
        return m
    m = K.scan("flag" + c, "rough_linen", 0.5, tint=c, fallback=c, rough=0.9)
    nt = m.node_tree
    b, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    tr, mx = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
    tr.inputs[0].default_value = (*K.lin(c), 1)
    mx.inputs[0].default_value = 0.35
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


class Bits:
    """Things that fly: clods of mud, or sparks. throw(t0, place, n, speed) and they follow the laws of falling."""

    def __init__(self, name, n, mat, size, streak=False):
        self.o, self.rng, self.sz, self.streak = [], random.Random(len(name)), [], streak
        for i in range(n):
            r = size * self.rng.uniform(0.35, 1.2)
            o = K.ball(name, (r, r * self.rng.uniform(0.6, 1), r * self.rng.uniform(0.6, 1)), (0, 0, -9), mat, seg=8)
            o.rotation_mode = "QUATERNION"
            self.o.append(o)
            self.sz.append(tuple(o.scale))
        self.th, self.i = [None] * n, 0

    def clear(self):
        self.th, self.i = [None] * len(self.o), 0

    def throw(self, t0, p, n, speed, up=0.6, side=(0, 0, 0), life=9.0):
        for _ in range(n):
            a = self.rng.uniform(0, 6.3)
            v = V((math.cos(a), math.sin(a), 0)) * self.rng.uniform(0.1, 1) * speed * (1 - up) + V((0, 0, self.rng.uniform(0.25, 1.15) * speed * up)) + V(side) * self.rng.uniform(0.4, 1.2)
            self.th[self.i % len(self.th)] = (t0 + self.rng.uniform(0, 0.03), V(p), v, life * self.rng.uniform(0.4, 1))
            self.i += 1

    def pose(self, B, f, t):
        for o, s, h in zip(self.o, self.sz, self.th):
            p, k, q = V((0, 0, -9)), 1.0, (1, 0, 0, 0)
            if h and 0 <= t - h[0] < h[3]:
                u = t - h[0]
                p = h[1] + h[2] * u + V((0, 0, -4.9 * u * u))
                if p.z < -0.02 and u > 0.05:
                    p = V((0, 0, -9))
                if self.streak:
                    vv = h[2] + V((0, 0, -9.8 * u))
                    q, k = vv.to_track_quat("Y", "Z"), 1 - u / h[3]
            B.put(o, "location", f, p)
            B.put(o, "rotation_quaternion", f, q)
            B.put(o, "scale", f, (s[0] * k, s[1] * k * (7 if self.streak else 1), s[2] * k))


def smoke(name, n=5):
    """Puffs of breath: soft cards that face the camera."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc, gr, nz, mu, rp, em, tr, mx, out, inf = (nt.nodes.new("ShaderNode" + x) for x in ("TexCoord", "TexGradient", "TexNoise", "Math", "MapRange", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial", "ObjectInfo"))
    mp = nt.nodes.new("ShaderNodeMapping")
    gr.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], gr.inputs[0])
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(inf.outputs["Random"], mp.inputs["Location"])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.7, 5
    mu.operation = "MULTIPLY"
    nt.links.new(gr.outputs[1], mu.inputs[0])
    nt.links.new(nz.outputs[0], mu.inputs[1])
    rp.inputs["From Min"].default_value, rp.inputs["From Max"].default_value = 0.06, 0.75
    nt.links.new(mu.outputs[0], rp.inputs["Value"])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(rp.outputs[0], m2.inputs[0])
    nt.links.new(inf.outputs["Alpha"], m2.inputs[1])
    em.inputs[0].default_value, em.inputs[1].default_value = (0.75, 0.78, 0.82, 1), 0.75
    nt.links.new(m2.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    os = []
    for _ in range(n):
        o = K.link(bpy.data.objects.new(name, me.copy()))
        o.rotation_mode = "QUATERNION"
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        os.append(o)
    return os


def light(sun_dir=(0.55, 1.0, 0.24)):
    sc = bpy.context.scene
    if not sc.world:
        sc.world = bpy.data.worlds.new("w")
    assets.sky(sc, "kloofendal_misty_morning_puresky", 0.62, 2.4)
    d = bpy.data.lights.new("sun", "SUN")
    d.energy, d.angle, d.color = 3.4, math.radians(4), (1.0, 0.80, 0.58)
    o = K.link(bpy.data.objects.new("sun", d))
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = V(sun_dir).to_track_quat("Z", "Y")
    return o


def glare(n=1):
    """The low sun seen through the mist: a soft disc far away that only the camera sees."""
    m = bpy.data.materials.new("glare")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc, gr, pw, em, tr, ad, out = (nt.nodes.new("ShaderNode" + x) for x in ("TexCoord", "TexGradient", "Math", "Emission", "BsdfTransparent", "AddShader", "OutputMaterial"))
    gr.gradient_type, pw.operation = "SPHERICAL", "POWER"
    pw.inputs[1].default_value = 3.2
    mu = nt.nodes.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = 30
    for a, b in ((tc.outputs["Object"], gr.inputs[0]), (gr.outputs[1], pw.inputs[0]), (pw.outputs[0], mu.inputs[0]), (mu.outputs[0], em.inputs[1]), (em.outputs[0], ad.inputs[0]), (tr.outputs[0], ad.inputs[1]), (ad.outputs[0], out.inputs[0])):
        nt.links.new(a, b)
    em.inputs[0].default_value = (1.0, 0.72, 0.42, 1)
    me = bpy.data.meshes.new("glare")
    me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    o = K.link(bpy.data.objects.new("glare", me))
    o.rotation_mode, o.scale = "QUATERNION", (34, 34, 34)
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    return o


def fog(start=4.0, depth=74.0):
    """Mist by distance, added after the render: clean and quick."""
    sc = bpy.context.scene
    sc.world.mist_settings.start, sc.world.mist_settings.depth, sc.world.mist_settings.falloff = start, depth, "LINEAR"
    sc.view_layers[0].use_pass_mist = True
    nt = sc.node_tree
    rl = nt.nodes["Render Layers"]
    gl = next(n for n in nt.nodes if n.bl_idname == "CompositorNodeGlare")
    mx, cv = nt.nodes.new("CompositorNodeMixRGB"), nt.nodes.new("CompositorNodeCurveRGB")
    c = cv.mapping.curves[3]
    c.points[0].location, c.points[1].location = (0, 0), (1, 0.74)
    c.points.new(0.25, 0.40)
    c.points.new(0.60, 0.74)
    cv.mapping.update()
    dn = nt.nodes.new("CompositorNodeDenoise")  # the mist comes with grain, most of all around lashes and blurred edges
    dn.use_hdr = False
    nt.links.new(rl.outputs["Mist"], dn.inputs["Image"])
    nt.links.new(dn.outputs[0], cv.inputs["Image"])
    nt.links.new(cv.outputs[0], mx.inputs[0])
    nt.links.new(rl.outputs["Image"], mx.inputs[1])
    nt.links.new(mx.outputs[0], gl.inputs["Image"])
    return mx.inputs[2]
