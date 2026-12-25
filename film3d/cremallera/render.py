"""Unzipping a whole year. blender -b --python film3d/cremallera/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.cremallera import mundos as MU  # noqa: E402
from film3d.cremallera import score as N  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402
from film3d.submarino import sea as W  # noqa: E402
from render_engines.core import assets  # noqa: E402

V, ss, FAR = K.V, N.ss, K.V((0, 0, -80))
T0 = time.time()
ST.reset()
cam = ST.camera(exposure=0.48, bloom=0.16, bounces=6, blur=0.45, clip=0.5)
cam.data.clip_end = 200
S = bpy.context.scene
S.view_settings.view_transform, S.view_settings.look = "Khronos PBR Neutral", "None"
S.view_settings.exposure = -0.10


# ------------------------------------------------------------------ materials that take the colour of each point
def coloured(name, rough, metal=0.0, coat=0.0, sheen=0.0, glow=0.0, fuzz=0.0, lining=None):
    m = K.mat(name, "#ffffff", rough, metal=metal, coat=coat, sheen=sheen)
    nt = m.node_tree
    L, new = nt.links.new, nt.nodes.new
    b = nt.nodes["Principled BSDF"]
    at, rs = new("ShaderNodeAttribute"), new("ShaderNodeAttribute")
    at.attribute_name, rs.attribute_name = "col", "rest"
    col = at.outputs["Vector"]
    if fuzz:  # fibres of felt
        n1, n2, mr, mx, bp, ad = new("ShaderNodeTexNoise"), new("ShaderNodeTexNoise"), new("ShaderNodeMapRange"), new("ShaderNodeVectorMath"), new("ShaderNodeBump"), new("ShaderNodeMath")
        n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Distortion"].default_value = 9.0, 7, 2.2
        n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value, n2.inputs["Distortion"].default_value = 34.0, 4, 3.0
        for q in (n1, n2):
            L(rs.outputs["Vector"], q.inputs["Vector"])
        ad.operation = "ADD"
        L(n1.outputs["Fac"], ad.inputs[0])
        L(n2.outputs["Fac"], ad.inputs[1])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.6, 1.4
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1 - 0.30 * fuzz, 1 + 0.20 * fuzz
        L(ad.outputs[0], mr.inputs["Value"])
        mx.operation = "SCALE"
        L(col, mx.inputs[0])
        L(mr.outputs[0], mx.inputs["Scale"])
        col = mx.outputs[0]
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.55, 0.030
        L(ad.outputs[0], bp.inputs["Height"])
        L(bp.outputs[0], b.inputs["Normal"])
        b.inputs["Sheen Roughness"].default_value = 0.45
    if lining:  # the other side of the cloth: satin with dots
        ge, mi, vo, st, mc, br = new("ShaderNodeNewGeometry"), new("ShaderNodeMix"), new("ShaderNodeTexVoronoi"), new("ShaderNodeMapRange"), new("ShaderNodeMix"), new("ShaderNodeMix")
        vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = 1.35, 0.0
        L(rs.outputs["Vector"], vo.inputs["Vector"])
        st.inputs["From Min"].default_value, st.inputs["From Max"].default_value = 0.235, 0.215
        L(vo.outputs["Distance"], st.inputs["Value"])
        for q in (mi, mc):
            q.data_type = "RGBA"
        L(st.outputs[0], mc.inputs["Factor"])
        mc.inputs["A"].default_value, mc.inputs["B"].default_value = (*K.lin(lining[0]), 1), (*K.lin(lining[1]), 1)
        L(ge.outputs["Backfacing"], mi.inputs["Factor"])
        L(col, mi.inputs["A"])
        L(mc.outputs["Result"], mi.inputs["B"])
        col = mi.outputs["Result"]
        br.data_type = "FLOAT"
        L(ge.outputs["Backfacing"], br.inputs["Factor"])
        br.inputs["A"].default_value, br.inputs["B"].default_value = rough, 0.32
        L(br.outputs["Result"], b.inputs["Roughness"])
    hs = new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = 1.06, 1.0
    L(col, hs.inputs["Color"])
    col = hs.outputs[0]
    L(col, b.inputs["Base Color"])
    if glow:
        L(col, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
        m.cycles.emission_sampling = "NONE"
    return m


LINING = (("#e39a10", "#fff1c2"), ("#ff5f94", "#ffe3ec"), ("#ffb800", "#ffffff"), ("#b8432c", "#ffd9a0"))
felt = coloured("feltC", 0.92, sheen=0.55, fuzz=1.0)
satin = coloured("satinC", 0.38, coat=0.25, sheen=0.2)
metal = coloured("metalC", 0.20, metal=0.85, coat=0.4)
glow = coloured("glowC", 0.45, glow=2.4)


class Sheet:
    def __init__(self, k):
        self.q = q = MU.MAKE[k]()
        me = self.me = bpy.data.meshes.new(f"sheet{k}")
        me.from_pydata(q.P.tolist(), [], q.F)
        for m in (felt, satin, metal, glow, coloured(f"baseC{k}", 0.90, sheen=0.4, fuzz=0.8, lining=LINING[k])):
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.array(q.M, "i4"))
        for nm, val in (("col", q.C), ("rest", q.P + [31.0 * k, 0, 0])):
            me.attributes.new(nm, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", val.astype("f4").ravel())
        K.smooth(me)
        self.ob = K.link(bpy.data.objects.new(f"sheet{k}", me))
        # its teeth
        bm = tooth()
        self.z = {s: N.teeth(k)[s] for s in (-1, 1)}
        self.teeth = W.Swarm(f"teeth{k}", bm[0], bm[1], len(self.z[1]) * 2, GOLD)
        self.teeth.ob.visible_shadow = True
        self.k = k
        print("sheet", k, q.n, len(q.F), round(time.time() - T0, 1), flush=True)

    def show(self, u):
        on = -N.T - 0.02 <= u <= N.T + 0.06
        self.ob.hide_render = self.teeth.ob.hide_render = not on
        if not on:
            return
        self.me.vertices.foreach_set("co", self.q.at(u).astype("f4").ravel())
        self.me.update()
        P, M = [], []
        for s in (-1, 1):
            z = self.z[s]
            p, _, nn = N.cloth(self.k, np.full(len(z), s * 0.02), z, np.full(len(z), 0.10), u, True)
            a, _, _ = N.cloth(self.k, np.full(len(z), s * 0.05), z, np.full(len(z), 0.10), u, True)
            b, _, _ = N.cloth(self.k, np.full(len(z), s * 0.30), z, np.full(len(z), 0.10), u, True)
            x = b - a
            x /= np.maximum(np.linalg.norm(x, axis=1), 1e-6)[:, None]
            y = np.cross(nn, x)
            P.append(p)
            M.append(np.stack([x, y, nn], -1))
        self.teeth.set(np.concatenate(P), np.ones(sum(map(len, P))), np.concatenate(M))


GOLD = K.mat("goldZ", "#f0b544", 0.17, metal=1.0, coat=0.3)
GOLD2 = K.mat("goldZ2", "#ffd57a", 0.12, metal=1.0, coat=0.5)


def tooth():
    """x: away from the zip, z: up from the cloth. A bar with a round head that reaches over the line."""
    o = K.clay("tooth", [("caps", (0.40, 0, 0), (0.05, 0, 0.02), 0.092, 0.074), ("ball", (-0.05, 0, 0.03), (0.125, 0.082, 0.095)), ("ball", (0.42, 0, 0.0), (0.09, 0.125, 0.105))], GOLD, voxel=0.026, smooth_it=2)
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).to_mesh()
    v, f = np.array([x.co for x in me.vertices]), [tuple(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(o)
    return v, f


sheets = [Sheet(k) for k in range(N.NW)]
print("teeth", len(sheets[0].teeth.v), flush=True)

# ------------------------------------------------------------------ the slider: +z = the way back (towards what is closed is -z)
sl = K.empty("slider")
K.clay("slbody", [("caps", (0, 0, 0.42), (0, 0, -0.30), 0.40, 0.26), ("caps", (-0.24, 0, 0.46), (0.24, 0, 0.46), 0.17, 0.17)], GOLD2, voxel=0.028, smooth_it=4, parent=sl).scale = (1, 0.62, 1)
K.clay("slbridge", [("caps", (0, -0.24, 0.32), (0, -0.44, 0.12), 0.085, 0.085), ("caps", (0, -0.44, 0.12), (0, -0.44, -0.10), 0.085, 0.085), ("caps", (0, -0.44, -0.10), (0, -0.22, -0.28), 0.085, 0.085)], GOLD, voxel=0.02, smooth_it=3, parent=sl)
K.lathe("slgem", [(0, 0.10), (0.10, 0.085), (0.15, 0.04), (0.15, 0)], (0, -0.245, 0.50), K.mat("gemZ", "#e8384f", 0.05, coat=1.0), sl, seg=6, rot=(math.pi / 2, 0, 0))
tab = K.empty("tab", (0, -0.40, 0.0), sl)
ring = [(0.17 * math.cos(a), 0, -0.10 + 0.17 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]
K.tube("tring", ring, 0.045, GOLD, tab, cyclic=True)
pl = [(-0.15, -0.26), (0.15, -0.26), (0.20, -0.60), (0.20, -0.86), (0.10, -0.98), (-0.10, -0.98), (-0.20, -0.86), (-0.20, -0.60)]
K.clay("tplate", [("caps", (x0 * 0.72, 0, z0), (x1 * 0.72, 0, z1), 0.055, 0.055) for (x0, z0), (x1, z1) in zip(pl, pl[1:] + pl[:1], strict=True)] + [("caps", (-0.09, 0, z), (0.09, 0, z), 0.05, 0.05) for z in np.linspace(-0.30, -0.62, 6)], GOLD2, voxel=0.018, smooth_it=3, parent=tab)
rib = K.mat("ribbonZ", "#ff4f7d", 0.45, coat=0.2, sheen=0.5)

# ------------------------------------------------------------------ the bird, looking along +x, its back up (+z), its left to us (-y)
bd = K.empty("bird")
bd.rotation_mode = "QUATERNION"
wool = K.mat("robin", "#e0342f", 0.95, sheen=0.7, bump=(34, 0.6))
cream = K.mat("robinB", "#fff1dc", 0.95, sheen=0.7, bump=(34, 0.6))
dark = K.mat("robinD", "#a81f27", 0.95, sheen=0.6, bump=(34, 0.6))
K.clay("rbody", [("ball", (0, 0, 0), (0.86, 0.62, 0.64)), ("ball", (-0.55, 0, 0.06), (0.62, 0.40, 0.40)), ("ball", (0.66, 0, 0.40), (0.56, 0.52, 0.53)), ("caps", (0.62, 0, 0.88), (0.42, 0, 1.12), 0.10, 0.03), ("caps", (0.55, 0, 0.88), (0.28, 0, 1.02), 0.09, 0.03)], wool, voxel=0.030, smooth_it=6, parent=bd)
K.clay("rbelly", [("ball", (0.26, 0, -0.16), (0.72, 0.52, 0.54)), ("ball", (0.92, 0, 0.26), (0.30, 0.34, 0.28))], cream, voxel=0.030, smooth_it=5, parent=bd)
yel = K.mat("robinY", "#ffb21e", 0.55, coat=0.4)
beak = K.empty("beak", (1.16, 0, 0.36), bd)
K.lathe("bk1", [(0, 0.40), (0.05, 0.36), (0.17, 0.0), (0, 0)], (0, 0, 0.02), yel, beak, seg=24, rot=(0, math.pi / 2, 0)).scale = (0.62, 1, 1)
K.lathe("bk2", [(0, 0.30), (0.04, 0.27), (0.12, 0.0), (0, 0)], (0, 0, -0.07), K.mat("robinY2", "#f08a12", 0.55, coat=0.4), beak, seg=24, rot=(0, math.pi / 2 + 0.12, 0)).scale = (0.55, 1, 1)
BEAK = V((1.50, 0, 0.36))
eyes = []
for k in (-1, 1):
    e = K.empty("eye", (0.88, k * 0.43, 0.52), bd)
    K.ball("reye", 0.135, (0, 0, 0), K.mat("eyeR", "#120c0c", 0.05, coat=1.0), e, seg=28)
    K.ball("rcatch", 0.040, (0.05, k * 0.11, 0.06), K.glow("catchR", "#ffffff", 4.0), e, seg=12)
    eyes.append(e)
    K.ball("rcheek", (0.13, 0.05, 0.09), (0.86, k * 0.485, 0.27), K.mat("cheekR", "#ff9aa2", 0.9), bd, seg=16)
wings = {}
for k in (-1, 1):
    w = K.empty("wing", (0.12, k * 0.50, 0.24), bd)
    w.rotation_mode = "QUATERNION"
    K.clay("rwing", [("ball", (-0.12, k * 0.42, 0), (0.44, 0.56, 0.075)), ("caps", (-0.30, k * 0.70, 0), (-0.52, k * 1.22, 0), 0.16, 0.08), ("caps", (-0.12, k * 0.78, 0), (-0.20, k * 1.36, 0), 0.17, 0.08), ("caps", (0.05, k * 0.72, 0), (0.12, k * 1.30, 0), 0.16, 0.07)], dark, voxel=0.024, smooth_it=4, parent=w)
    wings[k] = w
tl = K.empty("tail", (-1.05, 0, 0.12), bd)
K.clay("rtail", [("caps", (0.1, 0, 0), (-0.68, 0.20 * q, 0.10), 0.16, 0.09) for q in (-1, 0, 1)], dark, voxel=0.024, smooth_it=3, parent=tl)
scarf = K.mat("scarfR", "#27b3a6", 0.95, sheen=0.6, bump=(30, 0.7))
sc = [(0.42 + 0.20 * math.cos(a) * 0.4, 0.545 * math.sin(a), 0.20 + 0.50 * math.cos(a) * 0.98) for a in np.linspace(0, 2 * math.pi, 29)[:-1]]
K.tube("scarf", sc, 0.115, scarf, bd, cyclic=True)
sct = K.empty("scarft", (0.30, -0.52, 0.28), bd)
K.clay("scarfe", [("caps", (0, 0, 0), (-0.42, -0.10, -0.04), 0.11, 0.13), ("caps", (-0.42, -0.10, -0.04), (-0.86, -0.08, 0.02), 0.13, 0.14)], scarf, voxel=0.026, smooth_it=3, parent=sct)
feet = K.mat("robinF", "#e0861a", 0.6)
for k in (-1, 1):
    K.tube("leg", [(-0.18, k * 0.20, -0.52), (-0.34, k * 0.20, -0.74), (-0.26, k * 0.20, -0.84)], 0.035, feet, bd)

# the ribbon: a chain of points, made again on every frame
RN = 15
rm = bpy.data.meshes.new("ribbon")
rm.from_pydata(np.zeros((RN * 2, 3)).tolist(), [], [(i, i + 1, RN + i + 1, RN + i) for i in range(RN - 1)])
K.smooth(rm)
rm.materials.append(rib)
rb = K.link(bpy.data.objects.new("ribbon", rm))
so = rb.modifiers.new("s", "SOLIDIFY")
so.thickness, so.offset = 0.045, 0

# ------------------------------------------------------------------ light
assets.sky(S, "studio_small_09", 0.42)
K.area("key", (-9.0, -15.0, 13.0), (0, 0, 0.5), 4.5, 6200, "#fff0d6")
K.area("fill", (11.0, -17.0, -3.0), (0, 0, 0), 9.0, 1500, "#dbe8ff")
K.area("low", (-3.0, -13.0, -15.0), (0, 0, -4), 6.0, 700, "#ffe6e0")
back = K.box("back", (40, 0.2, 40), (0, 7.0, 0), K.mat("backZ", "#2b2333", 0.9), 0.0)

B = K.Bake()
for f in range(1, N.FRAMES + 2):
    t = (f - 1) / N.FPS
    w = 2 * math.pi * t / N.LOOP
    ST.aim(B, cam, f, (0.55 * math.sin(w), -23.0, 0.35 * math.sin(2 * w)), (0, 0, 0), 48, 5.0, focus=V((0, -0.1, 0)), shake=0.0, fps=N.FPS)
B.write()


def pose_bird(t):
    b = N.bird(t)
    a, tr = math.radians(b["aim"]), math.radians(b["turn"])
    flip = 1 if math.cos(a) >= -1e-6 else -1  # its back is always up
    ax = Vector((math.cos(a), 0, math.sin(a)))
    up = Vector((-math.sin(a), 0, math.cos(a))) * flip
    # it turns towards us round its own back
    M = Matrix((ax, up.cross(ax), up)).transposed()
    M = M @ Matrix.Rotation(-tr if up.cross(ax).y > 0 else tr, 3, "Z")
    s = 0.92
    bd.scale = (s, s, s)
    bd.rotation_quaternion = M.to_quaternion()
    bd.location = V(b["beak"]) - M @ (BEAK * s) + V((0, 0, 0.0))
    for k, w in wings.items():
        fl = b["flap"]
        w.rotation_quaternion = Matrix.Rotation(k * fl, 3, "X").to_quaternion() @ Matrix.Rotation(-0.25 * math.cos(2 * math.pi * 6 * t), 3, "Y").to_quaternion()
    tl.rotation_euler = (0, 0.25 * math.sin(2 * math.pi * 6 * t + 1) + 0.3 * b["effort"], 0)
    sct.rotation_euler = (0.25 * math.sin(t * 17), 0.20 * math.sin(t * 13), 0.15 * math.sin(t * 11))
    bl = max(N.bump(b["u"], 0.30, 0.10), 0.72 * b["effort"])
    for e in eyes:
        e.scale = (1, 1, max(0.12, 1 - bl))
    beak.rotation_euler = (0, 0, 0)
    return b


def ribbon(p0, p1, slack, t):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    s = np.linspace(0, 1, RN)[:, None]
    p = p0 * (1 - s) + p1 * s
    p[:, 1] -= 0.22 * np.sin(math.pi * s[:, 0]) * slack
    p[:, 0] += slack * 0.35 * np.sin(math.pi * 1.6 * s[:, 0] + 3 * t) * s[:, 0]
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]
    w = np.cross(d, [0, 1, 0])
    w /= np.maximum(np.linalg.norm(w, axis=1), 1e-6)[:, None]
    w = w * (0.17 + 0.02 * np.sin(5 * s))
    rm.vertices.foreach_set("co", np.concatenate([p - w, p + w]).astype("f4").ravel())
    rm.update()


def before(f):
    t = ((f - 1) / N.FPS) % N.LOOP
    for k, sh in enumerate(sheets):
        sh.show(N.rel(k, t))
    b = pose_bird(t)
    # the slider of the picture we look at (the next one waits behind, seen through the gap)
    k = int(t // N.T) % N.NW
    u = t - k * N.T
    if u > 2.86:
        k, u = (k + 1) % N.NW, u - N.T
    p, an = N.slider(k, u)
    dr = N.DIR[k]
    # its nose (+z) looks at what is closed
    M = Matrix.Rotation(an, 3, "Y") @ (Matrix.Identity(3) if dr > 0 else Matrix.Rotation(math.pi, 3, "Y"))
    jig = 0.02 * math.sin(t * 90) * (N.TS < u < N.TS + N.RUN)
    sl.matrix_world = Matrix.Translation(V(p) + V((jig, 0, 0))) @ M.to_4x4() @ Matrix.Scale(1.32, 4)
    hold = b["hold"] if b["k"] == k else 0.0
    down = M.inverted() @ Vector((0.10 * math.sin(2.7 * u), 0, -1))  # it hangs, or it is pulled
    pull = M.inverted() @ (Vector(b["beak"]) - Vector(p)).normalized() if hold else down
    d = (down * (1 - hold) + pull * hold).normalized()
    # the tab lies along d: its own way is -z, and it turns in the plane of the cloth
    a = math.atan2(-d.x, -d.z)
    tab.rotation_euler = (0.32 * (1 if hold < 0.5 else 0.6), a, 0)
    bpy.context.view_layer.update()
    end = tab.matrix_world @ Vector((0, -0.02, -0.93))
    if hold > 0.5:
        ribbon(end, b["beak"] + np.array([0, 0.02, 0]), 0.15 if u < N.TS else 0.0, t)
    else:
        e2 = np.array(end) + np.array([0.12 * math.sin(3 * u), -0.10, -0.62])
        goal = np.array(b["beak"])
        w = hold * 2
        ribbon(end, e2 * (1 - w) + goal * w, 1.0 - w, t)


print("ready", round(time.time() - T0, 1), "frames", N.FRAMES, flush=True)
ST.render(range(1, N.FRAMES + 1), firsts=(1,), fps=N.FPS, before=before)
