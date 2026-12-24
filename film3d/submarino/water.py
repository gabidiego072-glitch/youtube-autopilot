"""Water above and inside: the open sea with its giant wave, and the leaks, floods and drops inside the submarine."""

from __future__ import annotations

import math
import random

import bpy
import numpy as np

from film3d.bunker import room as R
from film3d.lib import kit as K
from film3d.submarino import boat as T
from film3d.submarino import sea as W

V, FAR = K.V, T.FAR
TOP = V((-120, 0, 0))  # where the surface scene lives; the water is at z = 0 there


def falling(name, rep=(5, 1.6), cut=(0.40, 0.62), colour="#bfeaf2", emit=0.25):
    """Rushing water on a sheet with (u, v): streaks along v that run with the `run` value."""
    m = K.mat(name, colour, 0.08, coat=0.5)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N = lambda t: nt.nodes.new(t)  # noqa: E731
    at, sep, com, mu, run, nz, mr, bp = N("ShaderNodeAttribute"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeCombineXYZ"), N("ShaderNodeMath"), N("ShaderNodeValue"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange"), N("ShaderNodeBump")
    at.attribute_name, run.name = "uvw", "run"
    nt.links.new(at.outputs["Vector"], sep.inputs[0])
    # around: a circle, so the sheet has no seam
    c, s, a = N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath")
    a.operation, a.inputs[1].default_value = "MULTIPLY", 2 * math.pi
    c.operation, s.operation = "COSINE", "SINE"
    nt.links.new(sep.outputs["X"], a.inputs[0])
    for q, sock in ((c, "X"), (s, "Y")):
        nt.links.new(a.outputs[0], q.inputs[0])
        nt.links.new(q.outputs[0], com.inputs[sock])
    mu.operation, mu.inputs[1].default_value = "MULTIPLY_ADD", rep[1] * 0.25
    nt.links.new(sep.outputs["Y"], mu.inputs[0])
    nt.links.new(run.outputs[0], mu.inputs[2])
    nt.links.new(mu.outputs[0], com.inputs["Z"])
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = rep[0] * 0.55, 3
    nt.links.new(com.outputs[0], nz.inputs["Vector"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = cut
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.12, 0.95
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], b.inputs["Alpha"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.7, 0.05
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Emission Color"].default_value = (*K.lin(colour), 1)
    b.inputs["Emission Strength"].default_value = emit
    return W.quiet(m)


LEAKS = (  # origin, direction, reach, radius
    (V((-1.10, T.BACK - 0.02, 1.56)), V((0.10, -1.0, 0.10)), 1.15, 0.040),
    (V((1.05, T.BACK - 0.02, 2.02)), V((-0.10, -1.0, 0.15)), 1.0, 0.032),
    (V((-0.20, T.BACK - 0.02, 1.00)), V((-0.05, -1.0, 0.45)), 0.95, 0.036),
    (V((0.98, T.BACK - 0.02, 0.98)), V((0.20, -1.0, 0.40)), 0.95, 0.034),
)


def leak_path(o, d, reach, s):
    d = d.normalized()
    t = s * 0.85
    p = o + d * (reach * 2.1 * t) + V((0, 0, -3.4 * t * t))
    return p


def inside(r):
    """Flood, waterfall of the hatch, leaks, drops and mist."""
    fm = T.water_mat("floodm", "#2f97a0", alpha=0.74, rough=0.05, bump=3.2, emit=0.05)
    r["floodm"] = W.quiet(fm)
    o = K.sheet("flood", lambda u, v: (-2.1 + 4.2 * u, T.BACK - 6.6 * v, 0.012 * math.sin(u * 31 + v * 17) + 0.012 * math.sin(v * 47 - u * 9)), 60, 90, fm, sub=0)
    r["flood"] = o
    m = falling("fallm", emit=0.12)
    r["fallm"] = m
    x, y, z = T.HATCH

    def fall(u, v):
        a = 2 * math.pi * u
        q = 0.135 + 0.03 * math.sin(3 * a + v * 9) + 0.09 * v * v
        return (q * math.cos(a), q * math.sin(a), -(z + 0.25) * v)

    r["fall"] = W.uvgrid("fall", fall, 36, 30, m)
    m2 = falling("fallm2", (3, 2.4), (0.42, 0.66), "#bfe9f2", 0.14)
    r["fallm2"] = m2
    r["fall2"] = W.uvgrid("fall2", lambda u, v: tuple(c * k for c, k in zip(fall(u, v), (0.6, 0.6, 1), strict=True)), 30, 30, m2)
    r["leaks"] = []
    for o_, d, reach, rad in LEAKS:

        def jet(u, v, o_=o_, d=d, reach=reach, rad=rad):
            p, q = leak_path(o_, d, reach, v), leak_path(o_, d, reach, v + 0.02)
            t = (q - p).normalized()
            a = t.orthogonal().normalized()
            b = t.cross(a)
            w = 2 * math.pi * u
            k = rad * (0.40 + 1.5 * v)
            return p - o_ + a * (k * math.cos(w)) + b * (k * math.sin(w))

        g = W.uvgrid("leak", jet, 14, 26, m2)
        r["leaks"].append(g)
    v, f = W.ico(2)
    dm = K.mat("dropm", "#7fc3d2", 0.03, coat=1.0, alpha=0.55)
    dm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.35, 0.75, 0.9, 1)
    dm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.10
    r["drops"] = W.Swarm("drops", v, f, 520, W.quiet(dm))
    mm = W.smoke("mistm", "#eafaff", soft=1.5, ns=1.8)
    nt = mm.node_tree  # indoors there is no sea in between
    q = nt.nodes["sea"]
    di = next(n for n in nt.nodes if n.type == "BSDF_DIFFUSE")
    mx = next(n for n in nt.nodes if n.type == "MIX_SHADER")
    nt.links.new(di.outputs[0], mx.inputs[2])
    nt.nodes.remove(q)
    r["mist"] = [W.puff("mist", mm, i * 2.3) for i in range(16)]


def spray(t, emit, floor=0.0):
    """Drops thrown from points: (origin, velocity, spread, n per second, size, start, stop, life)."""
    P, S = [], []
    for q, (o, v, sp, rate, size, a, b, life) in enumerate(emit):
        n = int(rate * (b - a))
        j = np.arange(n)
        h = lambda k, j=j, q=q: np.modf(np.abs(np.sin((j + 1) * (12.9898 + k * 7.13) + q * 5.1)) * 43758.5453)[0]  # noqa: E731
        t0 = a + (j + h(0)) / rate
        g = t - t0
        on = (g >= 0) & (g < life)
        if not on.any():
            continue
        g = g[on]
        vel = np.array(V(v))[None] + sp * np.stack([h(k)[on] * 2 - 1 for k in (1, 2, 3)], -1)
        p = np.array(V(o))[None] + vel * g[:, None]
        p[:, 2] -= 4.9 * g * g
        ok = p[:, 2] > floor
        s = size * (0.35 + 0.9 * h(4)[on] ** 2)
        P.append(p[ok])
        S.append(s[ok])
    return (np.vstack(P), np.concatenate(S)) if P else (np.zeros((0, 3)), np.zeros(0))


# ---------------------------------------------------------------- the open sea


def sea_mat():
    m = K.mat("oceanm", "#0c5a78", 0.06, coat=0.3)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    at, mx, rp, lw, mx2, r2 = (nt.nodes.new(x) for x in ("ShaderNodeAttribute", "ShaderNodeMix", "ShaderNodeValToRGB", "ShaderNodeSeparateXYZ", "ShaderNodeMix", "ShaderNodeMapRange"))
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    at.attribute_name = "foam"
    e = rp.color_ramp.elements
    e[0].position, e[1].position = 0.10, 0.75
    nt.links.new(at.outputs["Fac"], rp.inputs[0])
    nt.links.new(geo.outputs["Position"], lw.inputs[0])
    r2.inputs["From Min"].default_value, r2.inputs["From Max"].default_value = -0.5, 1.1
    nt.links.new(lw.outputs["Z"], r2.inputs["Value"])
    for q in (mx, mx2):
        q.data_type = "RGBA"
    nt.links.new(r2.outputs[0], mx2.inputs["Factor"])
    mx2.inputs["A"].default_value, mx2.inputs["B"].default_value = (*K.lin("#084a66"), 1), (*K.lin("#22b3b8"), 1)
    nt.links.new(rp.outputs[0], mx.inputs["Factor"])
    nt.links.new(mx2.outputs["Result"], mx.inputs["A"])
    mx.inputs["B"].default_value = (0.92, 0.97, 1, 1)
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    nz, bp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 2.6, 4
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.35, 0.08
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def wave_mat():
    """The wall of water: dark at the foot, turquoise where the sun goes through, white at the lip."""
    m = K.mat("wavem", "#0c5a78", 0.10, coat=0.3)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N = lambda t: nt.nodes.new(t)  # noqa: E731
    at, sep, rp, mp, nz, r2, mx, bp, off = N("ShaderNodeAttribute"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange"), N("ShaderNodeMix"), N("ShaderNodeBump"), N("ShaderNodeMath")
    at.attribute_name, mp.name = "uvw", "offset"
    nt.links.new(at.outputs["Vector"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*K.lin("#04263c"), 1)
    e[1].position, e[1].color = 0.70, (*K.lin("#43d6c4"), 1)
    e.new(0.40).color = (*K.lin("#0a6480"), 1)
    mp.inputs["Scale"].default_value = (90, 5, 1)
    nt.links.new(at.outputs["Vector"], mp.inputs[0])
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.0, 6
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    # streaks everywhere, solid foam towards the lip
    off.operation = "MULTIPLY_ADD"
    q = N("ShaderNodeMapRange")
    q.inputs["From Min"].default_value, q.inputs["From Max"].default_value, q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = 0.35, 0.70, -0.10, 0.42
    nt.links.new(sep.outputs["Y"], q.inputs["Value"])
    nt.links.new(nz.outputs["Fac"], off.inputs[0])
    off.inputs[1].default_value = 1.0
    nt.links.new(q.outputs[0], off.inputs[2])
    r2.inputs["From Min"].default_value, r2.inputs["From Max"].default_value = 0.52, 0.72
    nt.links.new(off.outputs[0], r2.inputs["Value"])
    mx.data_type = "RGBA"
    nt.links.new(r2.outputs[0], mx.inputs["Factor"])
    nt.links.new(rp.outputs[0], mx.inputs["A"])
    mx.inputs["B"].default_value = (0.95, 0.99, 1, 1)
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.13
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 0.35
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return W.quiet(m)


PROFILE = ((0.0, 9.0, 0.0), (0.10, 3.5, 0.10), (0.22, 0.6, 0.8), (0.36, -1.6, 3.2), (0.50, -2.0, 6.4), (0.62, -0.6, 9.4), (0.72, 2.0, 11.3), (0.80, 4.9, 11.6), (0.86, 6.6, 10.4), (0.90, 5.2, 11.9), (0.95, 0.0, 13.2), (1.0, -16.0, 0.0))
NU, NV = 150, 74


def wave_verts(t, h=1.0):
    """The giant wave coming towards +y, its lip rolling over: h is its height."""
    u, v = np.meshgrid(np.linspace(0, 1, NU + 1), np.linspace(0, 1, NV + 1))
    p = np.array(PROFILE)
    # smooth the profile
    d = np.interp(v, p[:, 0], p[:, 1])
    z = np.interp(v, p[:, 0], p[:, 2])
    k = np.ones(5) / 5
    for a in (d, z):
        for c in range(0, NU + 1):
            q = np.concatenate((np.full(2, a[0, c]), a[:, c], np.full(2, a[-1, c])))
            a[:, c] = np.convolve(q, k, "valid")
    x = -46 + 92 * u
    side = 1 - 0.30 * np.abs(2 * u - 1) ** 2 + 0.05 * np.sin(u * 21 + t * 1.2) + 0.03 * np.sin(u * 47 - t * 2)
    hh = h * side
    lip = np.clip((v - 0.66) / 0.18, 0, 1) * np.clip((0.97 - v) / 0.06, 0, 1)
    y = d * (0.35 + 0.65 * h) + 2.2 * np.sin(u * 7 + 0.6) + lip * (0.7 * np.sin(u * 60 + t * 5) + 0.45 * np.sin(u * 131 - t * 7))
    z = z * hh - lip * (0.35 + 0.35 * np.sin(u * 83 + t * 6) + 0.25 * np.sin(u * 190)) * h
    n = np.sin(x * 0.7 + v * 13 - t * 5) * 0.16 + np.sin(x * 1.9 - v * 21 + t * 6) * 0.08
    return np.stack((x, y + n * (v < 0.9), z + n * 0.6), -1).reshape(-1, 3)


def surface(r):
    m = sea_mat()
    r["oceanm"] = m
    me = bpy.data.meshes.new("ocean")
    o = K.link(bpy.data.objects.new("ocean", me))
    q = o.modifiers.new("o", "OCEAN")
    q.geometry_mode, q.resolution, q.viewport_resolution, q.spatial_size = "GENERATE", 13, 13, 34
    q.repeat_x = q.repeat_y = 3
    q.wave_scale, q.choppiness, q.wind_velocity, q.wave_scale_min = 1.15, 1.25, 9, 0.05
    q.use_foam, q.foam_layer_name, q.foam_coverage, q.random_seed = True, "foam", 0.08, 4
    o.location = TOP + V((-34, -34, 0))
    me.materials.append(m)
    sm = o.modifiers.new("n", "WEIGHTED_NORMAL")
    o.modifiers.remove(sm)
    r["ocean"] = q
    wm = wave_mat()
    vs = wave_verts(0.0)
    n = NU + 1
    me = bpy.data.meshes.new("wave")
    me.from_pydata(vs.tolist(), [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(NV) for i in range(NU)])
    K.smooth(me)
    me.materials.append(wm)
    a = me.attributes.new("uvw", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", np.array([(i / NU, j / NV, 0) for j in range(NV + 1) for i in range(NU + 1)], np.float32).ravel())
    r["wave"] = K.link(bpy.data.objects.new("wave", me))
    r["wavem"] = wm
    sk = R.sky("seasky", ((0.44, "#fff0c8"), (0.52, "#a9ddf2"), (0.62, "#5db4e6"), (0.85, "#2476c0"), (1.0, "#1b5ea6")), "#ffffff", 0.50)
    sk.location, sk.scale = TOP + V((0, 0, -4)), (62, 62, 62)
    W.quiet(sk.data.materials[0])
    r["seasky"] = sk
    li = bpy.data.lights.new("sunT", "SUN")
    li.energy, li.color, li.angle = 4.6, K.lin("#ffe9c0"), math.radians(1.2)
    s = K.link(bpy.data.objects.new("sunT", li))
    s.rotation_euler = V((-0.55, -0.62, -0.62)).to_track_quat("-Z", "Y").to_euler()
    r["sunT"] = s
    r["skyF"] = K.area("skyF", TOP + V((6, 14, 12)), TOP + V((0, 0, 2)), 12, 2600, "#cfeaff")
    # foam for the lip and for where things break the water
    fm = W.smoke("foamp", "#ffffff", soft=0.9, ns=2.6)
    r["lip"] = [W.puff("lip", fm, i * 1.3) for i in range(26)]
    v, f = W.ico(2)
    r["sprayT"] = W.Swarm("sprayT", v, f, 700, K.mat("sprm", "#f4fdff", 0.25, sss=0.2))
    rg = random.Random(5)
    r["lipr"] = [(rg.random(), rg.random(), rg.random()) for _ in r["lip"]]


# ---------------------------------------------------------------- what is fished


def dinner():
    """The fish of the torpedo tube: fat, silver blue, with a foolish face. It looks to -y."""
    e = K.empty("dinner", FAR)
    m = K.mat("dinnerm", "#5a9fd0", 0.22, coat=0.8, sss=0.1, bump=(46, 0.35))
    pale = K.mat("dinnerp", "#f1ead6", 0.3, coat=0.6)
    fin = K.mat("dinnerf", "#f08a3c", 0.4, coat=0.4, sss=0.2)
    K.clay("dinb", [("ball", (0, 0, 0), (0.075, 0.17, 0.105)), ("caps", (0, 0.10, 0), (0, 0.24, 0.005), 0.062, 0.022), ("ball", (0, -0.12, 0.0), (0.066, 0.09, 0.085))], m, voxel=0.008, smooth_it=4, parent=e)
    K.ball("dinbe", (0.060, 0.135, 0.060), (0, -0.02, -0.050), pale, e, seg=24)
    for k in (-1, 1):
        K.ball("dineye", 0.030, (k * 0.056, -0.130, 0.040), K.mat("dinw", "#fffdf5", 0.1, coat=1), e, seg=20)
        K.ball("dinpu", 0.015, (k * 0.078, -0.144, 0.043), K.mat("dink", "#0a0a0c", 0.1, coat=1), e, seg=16)
        K.ball("dinfin", (0.055, 0.040, 0.008), (k * 0.10, -0.01, -0.03), fin, e, rot=(0.3, k * 0.6, k * 0.5), seg=16)
    K.tube("dinlip", [(0.034 * math.cos(a), -0.205, -0.012 + 0.024 * math.sin(a)) for a in np.linspace(0, 6.283, 14, endpoint=False)], 0.011, fin, e, cyclic=True)
    K.ball("dinmo", (0.026, 0.008, 0.016), (0, -0.205, -0.012), K.mat("dink", "#0a0a0c", 0.1), e, seg=16)
    K.ball("dintop", (0.008, 0.085, 0.055), (0, 0.02, 0.105), fin, e, seg=20)
    tl = K.empty("dintail", (0, 0.24, 0.005), e)
    for k in (-1, 1):
        K.ball("dint", (0.008, 0.075, 0.032), (0, 0.055, k * 0.040), fin, tl, rot=(k * 0.65, 0, 0), seg=20)
    return e, tl


def rod():
    """A broom stick with a string: `rod` along +z, and a string that is stretched between two points."""
    e = K.empty("rod", FAR)
    K.tube("rods", [(0, 0, 0), (0, 0, 0.6), (0, 0.015, 1.15)], 0.013, K.mat("rodm", "#8a5a34", 0.6, bump=(30, 0.3)), e, radii=[1.2, 1.0, 0.6])
    st = K.tube("string", [(0, 0, 0), (0, 0, 1)], 0.0028, K.mat("strm", "#f4f0e2", 0.7), kind="POLY", res=2)
    st.rotation_mode = "QUATERNION"
    return e, st
