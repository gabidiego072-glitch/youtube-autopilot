"""What is under all that mud? blender -b --python film3d/elefante/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import os
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.elefante import score as N  # noqa: E402
from film3d.lib import build as BL  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402
from film3d.submarino import sea as W  # noqa: E402
from render_engines.core import assets  # noqa: E402

V, ss, FAR = K.V, N.ss, K.V((0, 0, -60))
T0 = time.time()
ST.reset()
cam = ST.camera(exposure=0.12, bloom=0.30, bounces=7, blur=0.0, clip=0.05)
cam.data.clip_end = 100
S = bpy.context.scene


def lin(c):
    return np.array(K.lin(c))


# ------------------------------------------------------------------ the elephant
o0 = K.clay("elephant", N.parts(), K.mat("tmp", "#7fc4ee", 0.4), voxel=0.0125, smooth_it=5)
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(o0.evaluated_get(dg))
bpy.data.objects.remove(o0)
n = len(me.vertices)
R, NR = np.empty(n * 3, "f4"), np.empty(n * 3, "f4")
me.vertices.foreach_get("co", R)
me.vertices.foreach_get("normal", NR)
R, NR = R.reshape(-1, 3).astype(float), NR.reshape(-1, 3).astype(float)
if os.environ.get("SKIN"):  # for audio.py
    np.savez(os.environ["SKIN"], R=R, N=NR)
skin = N.Skin(R, NR)
print("elephant", n, round(time.time() - T0, 1), flush=True)
w = N.wash(skin)
Tc, Pc, Tm = w["Tc"], w["Pc"], w["Tm"]
print("wash", round(time.time() - T0, 1), flush=True)


def paint():
    """The colours of its skin."""
    x, y, z = R.T
    ax = np.abs(x)
    c = np.tile(lin("#58aeea"), (n, 1))
    mix = lambda c, col, a: c * (1 - a[:, None]) + lin(col) * a[:, None]  # noqa: E731
    c = mix(c, "#4a9adb", ss(skin.lo, 0.1, 1.0) * 0.5)
    belly = ss(-NR[:, 1], 0.45, 0.95) * (1 - ss(z, 1.12, 1.38)) * (1 - ss(ax, 0.40, 0.62)) * (skin.wa < 0.2) * (y > -0.95) * ss(z, 0.10, 0.30)
    c = mix(c, "#a9dcfb", belly * 0.75)
    under = ss(-NR[:, 2], 0.2, 0.9) * (skin.wt > 0.5)
    c = mix(c, "#8accf4", under * 0.7)
    ear = (skin.we > 0.6) * ss(-NR[:, 1], 0.55, 0.92) * (1 - ss(np.hypot((ax - 1.00) / 0.56, (z - 1.92) / 0.74), 0.72, 0.90)) * ss(ax, 0.66, 0.80)
    c = mix(c, "#ff9fb4", ear)
    for k in (-1, 1):
        ck = np.exp(-(((x - k * 0.47) / 0.12) ** 2) - ((z - 1.80) / 0.09) ** 2) * (y < -0.45) * (skin.wt < 0.3)
        c = mix(c, "#ff8fa6", ck * 0.75)
        sole = (np.hypot(x - k * 0.61, z - 0.30) < 0.185 + 0.012 * skin.hi) & (y < -1.0)
        c = mix(c, "#ff9fb4", sole * 1.0)
        for q in (-1, 0, 1):
            a = q * 0.62
            d = np.linalg.norm((R - [k * 0.61 + 0.255 * math.sin(a), -1.12, 0.33 + 0.265 * math.cos(a)]) / [0.085, 0.085, 0.070], axis=1)
            c = mix(c, "#fff3e2", (d < 0.98) * 1.0)
            d = np.linalg.norm((R - [N.HA[k][0] + 0.115 * q, N.HA[k][1] - 0.165 + 0.03 * abs(q), N.HA[k][2] - 0.10]) / [0.058, 0.060, 0.062], axis=1)
            c = mix(c, "#fff3e2", (d < 0.98) * 1.0)
        nst = np.hypot(x - k * 0.036, z - 1.835) < 0.024
        c = mix(c, "#2c4f73", (nst & (y < N.A0[1] - N.TL * 0.985)) * 1.0)
    return c


for nm, ty, val in (("col", "FLOAT_VECTOR", paint()), ("rest", "FLOAT_VECTOR", R)):
    me.attributes.new(nm, ty, "POINT").data.foreach_set("vector", val.astype("f4").ravel())
me.attributes.new("m", "FLOAT", "POINT")
me.attributes.new("film", "FLOAT", "POINT")
ob = K.link(bpy.data.objects.new("elephant", me))
K.smooth(me)


def mudmat(name="mud", masked=False):
    """Wet chocolate brown mud; masked: over the skin where the attribute m says so."""
    m = K.mat(name, "#4a2a18", 0.30, coat=0.35)
    nt = m.node_tree
    L, new = nt.links.new, nt.nodes.new
    b = nt.nodes["Principled BSDF"]
    at = new("ShaderNodeAttribute")
    at.attribute_name = "rest"
    vec = at.outputs["Vector"] if masked else new("ShaderNodeTexCoord").outputs["Object"]
    n1, n2, rp, bp = new("ShaderNodeTexNoise"), new("ShaderNodeTexNoise"), new("ShaderNodeValToRGB"), new("ShaderNodeBump")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 5.5, 6
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 26, 5
    for q in (n1, n2):
        L(vec, q.inputs["Vector"])
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.32, (*K.lin("#3a1f10"), 1)
    el[1].position, el[1].color = 0.68, (*K.lin("#7a4a28"), 1)
    L(n1.outputs["Fac"], rp.inputs[0])
    L(rp.outputs[0], b.inputs["Base Color"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.55, 0.03
    L(n2.outputs["Fac"], bp.inputs["Height"])
    L(bp.outputs[0], b.inputs["Normal"])
    mr = new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.18, 0.55
    L(n2.outputs["Fac"], mr.inputs["Value"])
    L(mr.outputs[0], b.inputs["Roughness"])
    if not masked:
        return m
    s = new("ShaderNodeBsdfPrincipled")
    co, fm, fr, mx = new("ShaderNodeAttribute"), new("ShaderNodeAttribute"), new("ShaderNodeMix"), new("ShaderNodeMixShader")
    co.attribute_name, fm.attribute_name = "col", "film"
    fr.data_type = "RGBA"
    L(fm.outputs["Fac"], fr.inputs["Factor"])
    L(co.outputs["Vector"], fr.inputs["A"])
    fr.inputs["B"].default_value = (*K.lin("#5a3a20"), 1)
    L(fr.outputs["Result"], s.inputs["Base Color"])
    s.inputs["Roughness"].default_value = 0.34
    s.inputs["Coat Weight"].default_value, s.inputs["Coat Roughness"].default_value = 0.85, 0.06
    s.inputs["Subsurface Weight"].default_value = 0.12
    s.inputs["Subsurface Radius"].default_value = (0.5, 0.25, 0.2)
    s.inputs["Subsurface Scale"].default_value = 0.12
    # wrinkles
    vo, b2, n3 = new("ShaderNodeTexVoronoi"), new("ShaderNodeBump"), new("ShaderNodeTexNoise")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 17
    n3.inputs["Scale"].default_value, n3.inputs["Detail"].default_value = 60, 3
    L(vec, vo.inputs["Vector"])
    L(vec, n3.inputs["Vector"])
    cl, ad = new("ShaderNodeMapRange"), new("ShaderNodeMath")
    cl.inputs["From Max"].default_value = 0.10
    L(vo.outputs["Distance"], cl.inputs["Value"])
    ad.operation = "MULTIPLY_ADD"
    L(n3.outputs["Fac"], ad.inputs[0])
    ad.inputs[1].default_value = 0.5
    L(cl.outputs[0], ad.inputs[2])
    b2.inputs["Strength"].default_value, b2.inputs["Distance"].default_value = 0.16, 0.012
    L(ad.outputs[0], b2.inputs["Height"])
    L(b2.outputs[0], s.inputs["Normal"])
    # the edge: sharp and ragged
    ma, ed, su = new("ShaderNodeAttribute"), new("ShaderNodeMapRange"), new("ShaderNodeMath")
    ma.attribute_name = "m"
    su.operation = "MULTIPLY_ADD"
    L(n2.outputs["Fac"], su.inputs[0])
    su.inputs[1].default_value = 0.55
    L(ma.outputs["Fac"], su.inputs[2])
    ed.inputs["From Min"].default_value, ed.inputs["From Max"].default_value = 0.66, 0.82
    L(su.outputs[0], ed.inputs["Value"])
    L(ed.outputs[0], mx.inputs[0])
    L(s.outputs[0], mx.inputs[1])
    L(b.outputs[0], mx.inputs[2])
    L(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


me.materials.clear()
me.materials.append(mudmat("skin", True))
MUD = mudmat()

# its eyes
white, black = K.mat("eyew", "#fffdf6", 0.10, coat=1.0), K.mat("eyeb", "#0c0807", 0.06, coat=1.0)
eyes = []
near = []
for k in (-1, 1):
    e = K.empty("eye", N.EYE[k])
    e.rotation_mode = "QUATERNION"
    g = K.empty("ball", (0, 0, 0), e)
    r = 0.150
    K.ball("eyew", r, (0, 0, 0), white, g, seg=40)
    # iris and pupil: slices of slightly larger balls, looking at -y
    for a, rr, mt in ((0.92, 1.006, K.mat("iris", "#6b3b1c", 0.15, coat=1.0)), (0.70, 1.012, black)):
        K.lathe("pup", [(rr * r * math.sin(a * i / 10), rr * r * math.cos(a * i / 10)) for i in range(11)], (0, 0, 0), mt, g, seg=40, rot=(math.pi / 2, 0, 0))
    glint = K.empty("glint", (0, 0, 0), e)
    K.ball("catch", 0.034, (-0.045, -r * 0.935, 0.062), K.glow("catch", "#ffffff", 3.0), glint, seg=16)
    K.ball("catch", 0.015, (0.050, -r * 0.955, -0.040), K.glow("catch", "#ffffff", 3.0), glint, seg=12)
    lm = K.mat("lid", "#58aeea", 0.35, coat=0.7)
    lid = K.empty("lid", (0, 0, 0), e)
    K.lathe("lidm", [(1.055 * r * math.sin(q * math.pi / 28), 1.055 * r * math.cos(q * math.pi / 28)) for q in range(15)], (0, 0, 0), lm, lid, seg=40)
    eyes.append((e, g, lid, glint))
    near.append(np.nonzero(np.linalg.norm(R - N.EYE[k], axis=1) < 0.22)[0])
lidb = lm.node_tree.nodes["Principled BSDF"]
mouth = K.empty("mouth")
mouth.rotation_mode = "QUATERNION"
K.ball("mouthd", 1.0, (0, 0, 0), K.mat("mouthD", "#7a1f35", 0.35, coat=0.5), mouth, seg=32)
K.ball("tongue", (0.72, 0.75, 0.55), (0, -0.35, -0.52), K.mat("tongueD", "#ff7d95", 0.3, coat=0.6), mouth, seg=28)

# ------------------------------------------------------------------ the shower: tiles
rng = np.random.default_rng(12)


def tiles(name, nx, ny, size, place, mat, gap=0.035, tilt=0.010, thick=0.08):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(size - gap, size - gap, thick), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.022, segments=3, affect="EDGES", profile=0.5)
    bm.verts.ensure_lookup_table()
    v = np.array([x.co for x in bm.verts])
    f = [tuple(x.index for x in p.verts) for p in bm.faces]
    bm.free()
    vs, fs, rd = [], [], []
    for i in range(nx):
        for j in range(ny):
            a, b = rng.normal(0, tilt, 2)
            q = v.copy()
            q[:, 2] += q[:, 0] * a + q[:, 1] * b + rng.normal(0, 0.004) - thick / 2
            q[:, 0] += (i - (nx - 1) / 2) * size
            q[:, 1] += (j - (ny - 1) / 2) * size
            o = len(vs) * len(v)
            vs.append(q)
            fs += [tuple(z + o for z in p) for p in f]
            rd += [rng.random()] * len(v)
    X = np.concatenate(vs)
    t = bpy.data.meshes.new(name)
    t.from_pydata(X.tolist(), [], fs)
    K.smooth(t)
    t.attributes.new("rnd", "FLOAT", "POINT").data.foreach_set("value", np.array(rd, "f4"))
    t.materials.append(mat)
    o = K.link(bpy.data.objects.new(name, t))
    o.matrix_world = place
    return o


def glaze(name, a, b, rough=0.12):
    m = K.mat(name, a, rough, coat=1.0, bump=(3.5, 0.10))
    nt = m.node_tree
    at, rp = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeValToRGB")
    at.attribute_name = "rnd"
    el = rp.color_ramp.elements
    el[0].color, el[1].color = (*K.lin(a), 1), (*K.lin(b), 1)
    nt.links.new(at.outputs["Fac"], rp.inputs[0])
    nt.links.new(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


BACK = N.WALL
tiles("floor", 26, 24, 0.40, Matrix.Translation((0, BACK - 4.8, 0)), glaze("tileF", "#f3ead9", "#fff8ec"))
tiles("wall", 26, 22, 0.40, Matrix.Translation((0, BACK, 4.4)) @ Matrix.Rotation(math.pi / 2, 4, "X"), glaze("tileW", "#f58f86", "#ffb3a4"))
K.box("grout", (12, 12, 0.1), (0, BACK - 5, -0.075), K.mat("grout", "#d9cbb8", 0.9), 0.0)
K.box("grout2", (12, 0.1, 10), (0, BACK + 0.085, 4.5), K.mat("grout2", "#ffe2d8", 0.9), 0.0)
# a rubber duck and a bucket
yel, orn = K.mat("duckY", "#ffc91f", 0.25, coat=0.7, sss=0.1), K.mat("duckO", "#ff7a1a", 0.3, coat=0.6)
duck = K.empty("duck", (1.38, -1.52, 0.0))
duck.rotation_euler = (0, 0, math.radians(-38))
K.clay("duckb", [("ball", (0, 0.02, 0.17), (0.20, 0.25, 0.17)), ("ball", (0, 0.22, 0.27), (0.09, 0.12, 0.09)), ("ball", (0, -0.12, 0.42), (0.145, 0.14, 0.14)), ("ball", (0.17, 0.05, 0.20), (0.05, 0.15, 0.09)), ("ball", (-0.17, 0.05, 0.20), (0.05, 0.15, 0.09))], yel, voxel=0.012, smooth_it=5, parent=duck)
K.clay("duckbk", [("ball", (0, -0.265, 0.405), (0.075, 0.075, 0.022)), ("ball", (0, -0.250, 0.380), (0.06, 0.06, 0.018))], orn, voxel=0.007, smooth_it=3, parent=duck)
for k in (-1, 1):
    K.ball("ducke", 0.024, (k * 0.075, -0.225, 0.465), black, duck, seg=14)
tin = K.mat("tin", "#c9d3d6", 0.28, metal=1.0, bump=(9, 0.05))
bk = K.empty("bucket", (-1.62, -0.55, 0))
K.lathe("bkt", [(0, 0.0), (0.30, 0.0), (0.31, 0.02), (0.40, 0.62), (0.425, 0.635), (0.425, 0.66), (0.395, 0.66), (0.30, 0.04), (0, 0.04)], (0, 0, 0), tin, bk, seg=48)
for i in range(46):
    a, q = rng.uniform(0, 6.28), math.sqrt(rng.uniform(0, 1)) * 0.34
    K.ball("foam", float(rng.uniform(0.05, 0.12)), (q * math.cos(a), q * math.sin(a), 0.62 + 0.20 * (1 - (q / 0.36) ** 2) + float(rng.uniform(-0.03, 0.05))), K.mat("foamM", "#ffffff", 0.35, sss=0.3), bk, seg=18)

# the lance: whoever is holding it is us
lance = K.empty("lance")
lance.rotation_mode = "QUATERNION"
br = K.mat("brassE", "#e6ac45", 0.18, metal=1.0)
K.lathe("tip", [(0, 0.0), (0.030, 0.0), (0.045, -0.03), (0.050, -0.10), (0.050, -0.16), (0.068, -0.165), (0.068, -0.23), (0.045, -0.235), (0.045, -0.30), (0, -0.30)], (0, 0, 0), br, lance, seg=32)
K.lathe("tube", [(0, -0.28), (0.032, -0.28), (0.032, -1.3), (0, -1.3)], (0, 0, 0), K.mat("steelE", "#dfe5ea", 0.16, metal=1.0), lance, seg=28)
K.lathe("grip", [(0, -0.72), (0.055, -0.73), (0.068, -0.78), (0.062, -1.0), (0.070, -1.2), (0.065, -2.6), (0, -2.6)], (0, 0, 0), K.mat("gripE", "#ffb400", 0.40, coat=0.4), lance, seg=28)
for q in range(4):
    K.lathe("ring", [(0.060, -0.80 - 0.10 * q), (0.074, -0.81 - 0.10 * q), (0.074, -0.84 - 0.10 * q), (0.060, -0.85 - 0.10 * q)], (0, 0, 0), K.mat("rubE", "#22262b", 0.55), lance, seg=28)

# ------------------------------------------------------------------ the puddle
GX = np.linspace(-3.6, 3.6, 260)
GY = np.linspace(-4.4, 1.0, 196)
gx, gy = (a.ravel() for a in np.meshgrid(GX, GY))
pm = bpy.data.meshes.new("puddle")
nx, ny = len(GX), len(GY)
q = np.arange(nx * ny).reshape(ny, nx)
pm.from_pydata(np.stack([gx, gy, np.zeros_like(gx)], 1).tolist(), [], np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4).tolist())
K.smooth(pm)
pm.materials.append(MUD)
puddle = K.link(bpy.data.objects.new("puddle", pm))
nz = sum(np.sin(gx * a + gy * b + c) * w_ for a, b, c, w_ in ((1.9, 1.1, 0.3, 0.10), (-1.3, 2.4, 1.2, 0.09), (3.7, -2.2, 2.0, 0.06), (5.1, 4.3, 0.4, 0.04), (-7.3, 3.9, 1.9, 0.025)))
spl = np.zeros_like(gx)
for _ in range(26):  # drops that were there already
    a, r_ = rng.uniform(0, 6.28), rng.uniform(1.5, 2.7)
    s_ = rng.uniform(0.05, 0.15)
    spl = np.maximum(spl, 1.25 - np.hypot(gx - 0.1 - r_ * math.cos(a), (gy + 1.1 - 0.75 * r_ * math.sin(a))) / s_)


def pool(t):
    r = N.keys(t, [(0, 1.45), (1.0, 1.45), (8.6, 2.02), (11.25, 2.02), (11.95, 1.40), (12.7, 1.40), (13.8, 1.50), (N.LOOP, 1.45)])
    rip = 0.004 * np.sin(np.hypot(gx - 0.33, gy + 1.35) * 26 - t * 34) * np.exp(-np.hypot(gx - 0.33, gy + 1.35) * 1.6) * float(ss(t, 11.2, 11.35) * (1 - ss(t, 11.95, 12.3)))
    e = 1.0 - np.hypot((gx - N.PUD[0]) / 1.10, (gy - N.PUD[1] - 0.45) / 0.86) / r + nz
    return np.maximum(-0.02 + 0.055 * ss(e, -0.02, 0.30), -0.02 + 0.045 * ss(spl, 0.0, 0.9)) + rip * (e > 0.05)


# ------------------------------------------------------------------ what flies
WAT = K.mat("water", "#eaf8ff", 0.02, coat=0.0)
wb = WAT.node_tree.nodes["Principled BSDF"]
wb.inputs["Transmission Weight"].default_value, wb.inputs["IOR"].default_value = 0.85, 1.33
wb.inputs["Emission Color"].default_value, wb.inputs["Emission Strength"].default_value = (0.85, 0.95, 1, 1), 0.10
WAT.cycles.emission_sampling = "NONE"
iv, fc = W.ico(2)
lump = np.array(iv)
lump = lump * (1 + 0.20 * np.sin(lump[:, 0] * 3.1 + 1) + 0.16 * np.sin(lump[:, 1] * 4.3 + 2.2) + 0.14 * np.sin(lump[:, 2] * 3.7 + lump[:, 0] * 2.6))[:, None]
iv1, fc1 = W.ico(1)
streak = W.Swarm("streak", iv1, fc1, 620, WAT)
drops = W.Swarm("drops", iv1, fc1, 1500, WAT)
clods = W.Swarm("clods", lump, fc, 900, MUD)
blobs = W.Swarm("blobs", lump, fc, 1100, MUD)
for s_ in (clods, blobs):
    s_.ob.visible_shadow = True
g = np.random.default_rng(21)
# clods: from what is washed away
pick = np.nonzero(Tc < 8.8)[0]
pick = pick[g.permutation(len(pick))[:4200]]
ct, cp = Tc[pick], Pc[pick].astype(float)
late = ct > N.SHAKE[0]
cv = g.normal(0, 0.55, (len(pick), 3)) + np.array([0, -0.9, 0.5])
out = cp - np.array([0, 0.1, 1.2])
out /= np.linalg.norm(out, axis=1)[:, None]
cv = np.where(late[:, None], out * g.uniform(1.8, 4.0, (len(pick), 1)) + g.normal(0, 0.8, (len(pick), 3)) + [0, 0, 1.4], cv + out * 0.7)
cs = g.uniform(0.010, 0.030, len(pick)) * np.where(late, 1.3, 1.0) * (1 + 0.9 * (g.random(len(pick)) < 0.12))
# drops: where the water lands, 45 a frame
dr = []
for f_, h_ in w["hits"].items():
    t_ = f_ / N.FPS
    tip, at, *_ = N.jet(t_)
    fw = (at - tip) / np.linalg.norm(at - tip)
    for p in h_:
        dr.append((t_ + g.uniform(0, 1 / N.FPS), *p, *(-0.7 * fw + g.normal(0, 1.35, 3) + [0, -0.2, 0.9]), g.uniform(0.006, 0.019)))
# and what it shakes off
XS = skin.pose(N.state(N.SHAKE[0] + 0.3))
for i in g.permutation(n)[:900]:
    o_ = XS[i] - [0, 0.1, 1.2]
    o_ /= np.linalg.norm(o_)
    dr.append((g.uniform(N.SHAKE[0] + 0.03, N.SHAKE[1] - 0.15), *XS[i], *(o_ * g.uniform(2.2, 5.0) + g.normal(0, 0.7, 3) + [0, 0, 1.2]), g.uniform(0.008, 0.024)))
dr = np.array(dr)
# the fountain of mud
fl = []
for tm, x, r in w["blobs"]:
    for q in range(4):
        d_ = g.uniform(0.34, 0.48)
        fl.append((tm - d_, d_, *(x + g.normal(0, 0.30 * r + 0.02, 3) * (q > 0)), r * (0.30 if q == 0 else g.uniform(0.07, 0.16))))
for _ in range(170):  # beside it
    a, q = g.uniform(0, 6.28), g.uniform(1.0, 2.4)
    d_ = g.uniform(0.6, 0.85)
    fl.append((g.uniform(N.SPRAY[0] + 0.02, N.SPRAY[1] - 0.1), d_, q * math.cos(a), 0.8 * q * math.sin(a) - 0.6, 0.0, g.uniform(0.015, 0.045)))
fl = np.array(fl)
NZ = np.array([N.nozzle(N.state(t_))[0] for t_ in np.arange(0, N.LOOP, 1 / 60)])
P0 = NZ[np.minimum((fl[:, 0] * 60).astype(int), len(NZ) - 1)]
FV = (fl[:, 2:5] - P0 - 0.5 * N.G * fl[:, 1:2] ** 2) / fl[:, 1:2]
# the threads of the water
sa, sb, su, sl = g.uniform(-1, 1, 620), g.normal(0, 0.35, 620), g.random(620), g.uniform(0.10, 0.26, 620)


def along(vel):
    """Axes with the last one along each velocity."""
    z = vel / np.maximum(np.linalg.norm(vel, axis=1), 1e-6)[:, None]
    x = np.cross(z, [0.31, 0.95, 0.05])
    x /= np.linalg.norm(x, axis=1)[:, None]
    return np.stack([x, np.cross(z, x), z], -1)


def quat(M):
    return Matrix(M.tolist()).to_quaternion()


# ------------------------------------------------------------------ light
assets.sky(S, "studio_small_09", 0.55)
K.area("key", (-4.2, -4.6, 5.8), (0, -0.4, 1.3), 1.5, 640, "#fff0d8")
K.area("rim", (3.6, 0.9, 3.9), (0, 0.0, 1.5), 1.2, 260, "#ffe0c0")
K.area("front", (1.6, -6.6, 2.4), (0, 0, 1.4), 2.6, 130, "#e8f3ff")

B = K.Bake()
for f in range(1, N.FRAMES + 2):
    c = N.camera((f - 1) / N.FPS)
    ST.aim(B, cam, f, tuple(c[:3]), tuple(c[3:6]), float(c[6]), 4.0, focus=V((0, -0.85, 1.6)), shake=0.0, fps=N.FPS)
B.write()
skinlid, mudlid = lin("#58aeea"), lin("#54311c")


def before(f):
    t = ((f - 1) / N.FPS) % N.LOOP
    P = N.state(t)
    q = N.mud(t, Tc, Tm)
    X = skin.pose(P, skin.th * q)
    me.vertices.foreach_set("co", X.astype("f4").ravel())
    me.attributes["m"].data.foreach_set("value", q.astype("f4"))
    film = np.where(t < 11, 0.70 * np.exp(-np.clip(t - Tc, 0, 9) / 0.35), 0)
    me.attributes["film"].data.foreach_set("value", film.astype("f4"))
    me.update()
    # eyes
    for (e, g_, lid, glint), k, nr in zip(eyes, (-1, 1), near, strict=True):
        c, M = N.place(P, N.EYE[k] + np.array([0, 0.045, 0]))
        e.location = c
        e.rotation_quaternion = quat(M)
        g_.rotation_euler = (math.radians(-26 * P["look"][1]), 0, math.radians(30 * P["look"][0]))
        glint.scale = (max(0.001, 1 - float(ss(P["lid"], 0.35, 0.60))),) * 3
        lid.rotation_euler = (math.radians(K.mix(-42, 84, P["lid"])), 0, 0)
    qe = float(np.clip(np.mean([q[nr].mean() for nr in near]), 0, 1))
    lidb.inputs["Base Color"].default_value = (*(skinlid * (1 - qe) + mudlid * qe), 1)
    c, M = N.place(P, np.array([0, -0.745, 1.575]))
    mouth.location = c if P["mouth"] > 0.04 else FAR
    mouth.rotation_quaternion = quat(M)
    mouth.scale = (0.10 + 0.05 * P["mouth"], 0.06, 0.012 + 0.115 * P["mouth"])
    # the lance and its water
    tip, at, h, ax, on = N.jet(t)
    fw = at - tip
    dist = np.linalg.norm(fw)
    fw /= dist
    lance.location = tip + g_shake(t) * on
    lance.rotation_quaternion = Quaternion((0, 0, 1), 0) @ V(fw).to_track_quat("Z", "Y")
    if on:
        far = w["rays"].get(int(round(t * N.FPS)), np.full(24, np.inf))
        d = fw[None] * dist + ax[None] * (h * sa)[:, None] + np.cross(fw, ax)[None] * (0.035 * sb)[:, None]
        d /= np.linalg.norm(d, axis=1)[:, None]
        wall = np.minimum((BACK - 0.02 - tip[1]) / np.maximum(d[:, 1], 1e-3), np.where(d[:, 2] < -1e-3, -tip[2] / np.minimum(d[:, 2], -1e-3), 1e9))
        end = np.minimum(far[np.clip(((sa + 1) * 12).astype(int), 0, 23)], wall)
        x = ((su + t * 5.3 * (0.8 + 0.4 * su)) % 1.0) * end
        wd = 0.0035 + 0.0085 * x / dist
        streak.set(tip + d * x[:, None], np.stack([wd, wd, sl], 1), along(d))
    else:
        streak.set([], [])
    a = t - dr[:, 0]
    y = dr[:, 1:4] + dr[:, 4:7] * a[:, None] + 0.5 * N.G * a[:, None] ** 2
    i = np.nonzero((a > 0) & (a < 0.75) & (y[:, 2] > 0.0) & (y[:, 1] < BACK))[0]
    vl = dr[i, 4:7] + N.G * a[i, None]
    sz = dr[i, 7] * (1 - 0.4 * a[i] / 0.75)
    drops.set(y[i], np.stack([sz, sz, sz * (1 + 0.28 * np.linalg.norm(vl, axis=1))], 1), along(vl) if len(i) else None)
    a = t - ct
    y = cp + cv * a[:, None] + 0.5 * N.G * a[:, None] ** 2
    i = np.nonzero((a > 0) & (a < 0.95) & (y[:, 2] > 0.0) & (y[:, 1] < BACK))[0]
    vl = cv[i] + N.G * a[i, None]
    sz = cs[i]
    clods.set(y[i], np.stack([sz, sz * 0.85, sz * (1 + 0.16 * np.linalg.norm(vl, axis=1))], 1), along(vl) if len(i) else None)
    a = t - fl[:, 0]
    i = np.nonzero((a > 0) & (a < fl[:, 1]))[0]
    vl = FV[i] + N.G * a[i, None]
    sz = fl[i, 5] * np.clip(a[i] / 0.06, 0.2, 1)
    blobs.set(P0[i] + FV[i] * a[i, None] + 0.5 * N.G * a[i, None] ** 2, np.stack([sz, sz, sz * (1 + 0.14 * np.linalg.norm(vl, axis=1))], 1), along(vl) if len(i) else None)
    pm.vertices.foreach_set("co", np.stack([gx, gy, pool(t)], 1).astype("f4").ravel())
    pm.update()
    duck.location = (1.38, -1.52, 0.16 * abs(math.sin((t - 13.3) * 8)) * float(ss(t, 13.3, 13.32) * (1 - ss(t, 13.66, 13.69))))


def g_shake(t):
    return np.array([math.sin(t * 71), math.sin(t * 57), math.sin(t * 83)]) * 0.006


_ = BL
print("ready", round(time.time() - T0, 1), flush=True)
ST.render(N.FRAMES, (), None, N.FPS, before=before)
