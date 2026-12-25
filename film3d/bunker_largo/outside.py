"""Above the ground: the snowy field between the two hatches (searchlight, stars, falling snow), the same field on the
night of the fireworks, and the bedroom of the last scene."""

from __future__ import annotations

import math
import random

import bpy

from film3d.bunker import room as R
from film3d.bunker_largo import rooms as RM
from film3d.lib import build as BD
from film3d.lib import kit as K
from film3d.lib import people as P

V, FAR, SNOW, HOME = K.V, R.FAR, RM.SNOW, RM.HOME


def height(x, y):
    """The field, in its own coordinates: flat near the hatches, dunes and hills further away."""
    d = math.hypot(x * 0.8, y)
    far = K.ss(-y, 9, 38)
    h = 0.05 * math.sin(x * 1.1 + 0.6) * math.cos(y * 1.3) + 0.03 * math.sin(x * 2.7 + y * 1.9)
    h += K.ss(d, 4.5, 13) * (0.28 * math.sin(x * 0.42 + 1.1) * math.cos(y * 0.35) + 0.22)
    h += far * (1.6 + 1.5 * math.sin(x * 0.10 + 1.8) + 0.8 * math.sin(x * 0.23 + y * 0.05))
    for hx, hy in ((-2.7, 0.0), (2.9, -0.7)):  # trodden down round the hatches
        q = math.hypot(x - hx, y - hy)
        h = K.mix(0.0, h, K.ss(q, 0.45, 1.3))
    return h


def nightsky(name, low, mid, high, stars=1.0):
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    nt = mt.node_tree
    nt.nodes.clear()
    N, ln = nt.nodes.new, nt.links.new
    tc, sep, ramp, em, out = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial")
    el = ramp.color_ramp.elements
    while len(el) < 4:
        el.new(0.5)
    for e, (p, c) in zip(el, ((0.0, low), (0.50, low), (0.60, mid), (0.86, high)), strict=True):
        e.position, e.color = p, (*K.lin(c), 1)
    ln(tc.outputs["Generated"], sep.inputs[0])
    ln(sep.outputs["Z"], ramp.inputs[0])
    vo, lt, mw, nz, ad = N("ShaderNodeTexVoronoi"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeTexNoise"), N("ShaderNodeMix")
    vo.inputs["Scale"].default_value = 62
    ln(tc.outputs["Generated"], vo.inputs["Vector"])
    lt.operation, lt.inputs[1].default_value = "LESS_THAN", 0.055
    ln(vo.outputs["Distance"], lt.inputs[0])
    nz.inputs["Scale"].default_value = 30
    ln(tc.outputs["Generated"], nz.inputs["Vector"])
    mw.operation = "MULTIPLY"
    ln(lt.outputs[0], mw.inputs[0])
    ln(nz.outputs["Fac"], mw.inputs[1])
    ad.data_type, ad.blend_type, ad.clamp_factor = "RGBA", "ADD", False
    mm = N("ShaderNodeMath")
    mm.operation, mm.inputs[1].default_value = "MULTIPLY", 5.0 * stars
    ln(mw.outputs[0], mm.inputs[0])
    ln(mm.outputs[0], ad.inputs["Factor"])
    ln(ramp.outputs[0], ad.inputs["A"])
    ad.inputs["B"].default_value = (1, 0.96, 0.88, 1)
    ln(ad.outputs["Result"], em.inputs["Color"])
    ln(em.outputs[0], out.inputs[0])
    mt.cycles.emission_sampling = "NONE"
    d = K.ball(name, 70, SNOW + V((0, -10, -3)), mt, seg=48)
    d.visible_shadow = False
    return d


def flakes(n, box, r, seed):
    """n snowflakes in one mesh, in a box that is periodic in z."""
    rng = random.Random(seed)
    vs, fs = [], []
    for _ in range(n):
        c = V((rng.uniform(-box[0], box[0]) / 2, rng.uniform(-box[1], box[1]) / 2, rng.uniform(0, box[2])))
        q = r * rng.uniform(0.6, 1.3)
        o = len(vs)
        vs += [c + V(p) * q for p in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        fs += [(o + a, o + b, o + 4) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))] + [(o + b, o + a, o + 5) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))]
    return vs, fs


def hatch(m, at, blue, r, key):
    """A steel ring in the snow with a lid on a hinge, and next to it the mushroom of the air pipe."""
    e = K.empty("hatch" + key, at)
    mt = K.scan("hatm" + key, "green_metal_rust", 1.0, tint="#8fa8d0" if blue else "#a0b890", fallback="#4a5a54", rough=0.5)
    K.lathe("hring", [(0.42, -0.4), (0.42, 0.10), (0.44, 0.13), (0.50, 0.13), (0.53, 0.10), (0.55, -0.3)], (0, 0, 0), mt, e, seg=48)
    K.lathe("hdark", [(0.0, -0.05), (0.43, -0.05)], (0, 0, 0), K.mat("mousehole", "#050403", 1.0), e, seg=32).modifiers.clear()
    ld = K.empty("lid" + key, (0, 0.50, 0.14), e)
    K.lathe("lidd", [(0, 0.05), (0.40, 0.05), (0.47, 0.035), (0.50, 0.0), (0.47, -0.012), (0, -0.012)], (0, -0.50, 0), mt, ld, seg=48)
    K.clay("lidsnow", [("ball", (0, -0.50, 0.075), (0.43, 0.43, 0.075)), ("ball", (-0.12, -0.60, 0.11), (0.22, 0.2, 0.07)), ("ball", (0.15, -0.42, 0.10), (0.24, 0.22, 0.06))], m["snow"], voxel=0.02, smooth_it=4, parent=ld)
    K.tube("lidh", [(0.07, -0.30, 0.04), (0.07, -0.30, 0.09), (-0.07, -0.30, 0.09), (-0.07, -0.30, 0.04)], 0.012, m["rust"], ld)
    K.clay("hbank", [("ball", (0.60 * math.cos(a), 0.60 * math.sin(a), 0.0), (0.18, 0.18, 0.10 + 0.03 * (i % 3))) for i, a in enumerate([j * math.pi / 8 for j in range(16)])], m["snow"], voxel=0.025, smooth_it=5, parent=e)
    r["lid" + key] = ld
    vt = K.empty("vent" + key, at + V(((2.05 if not blue else 1.45), 0.35, 0)))
    K.lathe("ventp", [(0.075, -0.1), (0.075, 0.34), (0.20, 0.33), (0.21, 0.36), (0.13, 0.45), (0, 0.48)], (0, 0, 0), m["rust"], vt, seg=32)
    md = r["mound" + key] = K.empty("mound" + key, (0, 0, 0), vt)
    K.clay("moundm", [("ball", (0, 0, 0.20), (0.30, 0.30, 0.36)), ("ball", (0.12, 0.05, 0.06), (0.34, 0.30, 0.16)), ("ball", (-0.12, -0.04, 0.10), (0.30, 0.30, 0.2)), ("ball", (0.02, -0.02, 0.46), (0.17, 0.17, 0.13))], m["snow"], voxel=0.02, smooth_it=5, parent=md)
    r["vent" + key] = vt


def field(m, r):
    rng = random.Random(31)
    m["snow"] = K.mat("snowm", "#e9f0fb", 0.65, sss=0.25, sheen=0.3, coat=0.15, bump=(26, 0.5))
    ground = K.mat("groundsnow", "#e4ecf9", 0.7, sss=0.12, sheen=0.3, bump=(320, 0.35))

    def gr(u, v):
        x, y = (u - 0.5) * 2, 5.0 - 62 * v * v
        x = 30 * x * abs(x) + 5 * x
        return (SNOW.x + x, y, height(x, y))

    r["snowground"] = K.sheet("snowground", gr, 150, 130, ground, sub=0)
    grass = K.mat("turfn", "#5f9a48", 0.9, bump=(300, 0.8))
    r["grassground"] = K.sheet("grassground", gr, 150, 130, grass, sub=0)
    pal = [K.mat("grassb", "#74c43c", 0.6, sss=0.1), K.mat("fcent", "#f2b62a", 0.7), K.mat("poppy", "#f0301f", 0.55, sss=0.2), K.mat("daisy", "#fff6ea", 0.6, sss=0.2), K.mat("violet", "#a86af0", 0.6, sss=0.2)]
    pats = [R.patch(f"fieldm{i}", pal, rng, 420, 14) for i in range(4)]
    r["springs"] = []
    y = 1.4
    while y > -22:
        st = 0.9 if y > -8 else 1.6
        x = -5.5 - 0.5 * max(0, 1.4 - y)
        while x < 5.5 + 0.5 * max(0, 1.4 - y):
            jx, jy = x + rng.uniform(-0.2, 0.2), y + rng.uniform(-0.2, 0.2)
            if min(math.hypot(jx + 2.7, jy), math.hypot(jx - 2.9, jy + 0.7)) > 0.95:
                ob = bpy.data.objects.new("springm", rng.choice(pats))
                ob.location, ob.scale, ob.rotation_euler = SNOW + V((jx, jy, height(jx, jy) - 0.02)), (st * 1.2, st * 1.2, 0.9), (0, 0, rng.uniform(0, 6.28))
                r["springs"].append(K.link(ob))
            x += st
        y -= st
    hatch(m, RM.HATCH_A, False, r, "A")
    hatch(m, RM.HATCH_B, True, r, "B")
    r["sky"] = nightsky("skynight", "#16264a", "#0e1a3c", "#050a1e")
    mo = K.lathe("moon", [(0, 0.0), (1.9, 0.0)], SNOW + V((-17, -52, 21)), K.glow("moonm", "#fff2cc", 3.2), rot=(math.pi / 2, 0, 0), seg=48)
    mo.modifiers.clear()
    r["nights"] = [r["sky"], mo]
    r["moonlight"] = K.link(bpy.data.objects.new("moonlight", bpy.data.lights.new("moonlight", "SUN")))
    r["moonlight"].data.angle, r["moonlight"].data.color, r["moonlight"].data.energy = math.radians(3), K.lin("#a8c4ff"), 0
    r["moonlight"].rotation_euler = V((0.40, 0.66, -0.62)).to_track_quat("-Z", "Y").to_euler()
    # fences, wire, burnt trees, sandbags with snow on top
    blk = m["black"]
    for i in range(13):
        x, y = -13 + 2.2 * i, -7.4 - 0.9 * math.sin(i * 0.9)
        z = height(x, y)
        K.tube("post", [SNOW + V((x, y, z - 0.2)), SNOW + V((x + 0.05, y, z + 1.05))], 0.05, m["wood"], kind="POLY")
        K.ball("postsnow", (0.07, 0.07, 0.045), SNOW + V((x + 0.05, y, z + 1.06)), m["snow"], seg=14)
        if i:
            for zz in (0.35, 0.65, 0.95):
                p0, p1 = SNOW + V((x - 2.15, -7.4 - 0.9 * math.sin((i - 1) * 0.9), height(x - 2.2, -7.4 - 0.9 * math.sin((i - 1) * 0.9)) + zz)), SNOW + V((x + 0.04, y, z + zz))
                K.tube("wirep", [p0, p0.lerp(p1, 0.5) - V((0, 0, 0.09)), p1], 0.008, m["steel"], res=1)
                for j in range(1, 6):
                    c = p0.lerp(p1, j / 6) - V((0, 0, 0.09 * math.sin(math.pi * j / 6)))
                    K.tube("barb", [c + V((-0.035, 0, 0.035)), c + V((0.035, 0, -0.035))], 0.005, m["steel"], res=0, kind="POLY")
    for x, y, h in ((-9.5, -13, 3.4), (-5.4, -17, 2.9), (6.6, -15, 3.6), (13.5, -19, 3.8), (-15, -21, 4.2), (1.5, -24, 3.4)):
        z = height(x, y)
        K.tube("trunkn", [SNOW + V((x, y, z - 0.3)), SNOW + V((x + 0.1, y, z + h * 0.5)), SNOW + V((x - 0.12, y, z + h))], 0.15, blk, radii=[1.3, 1.0, 0.4])
        for k, q in ((1, 0.55), (-1, 0.70), (1, 0.82)):
            K.tube("branchn", [SNOW + V((x, y, z + h * q)), SNOW + V((x + k * 0.55, y, z + h * (q + 0.12))), SNOW + V((x + k * 0.8, y, z + h * (q + 0.27)))], 0.06, blk, radii=[1.1, 0.7, 0.25])
    # the watchtower and its searchlight
    T = RM.TOWER
    for k in (-1, 1):
        for q in (-1, 1):
            K.tube("leg", [T + V((k * 1.5, q * 1.5, -11)), T + V((k * 0.9, q * 0.9, -0.6))], 0.12, blk, kind="POLY")
    for o in (K.box("cabin", (2.6, 2.6, 0.3), T + V((0, 0, -0.7)), blk, 0.02), K.box("roofc", (3.0, 3.0, 0.25), T + V((0, 0, 1.5)), blk, 0.02), K.ball("lampc", 0.42, T, K.glow("lampcm", "#fff6da", 16.0), seg=24)):
        o.visible_shadow = False
    sp = bpy.data.lights.new("search", "SPOT")
    sp.spot_size, sp.spot_blend, sp.color, sp.shadow_soft_size = math.radians(5.4), 0.25, K.lin("#fff0cc"), 0.12
    r["search"] = K.link(bpy.data.objects.new("search", sp))
    r["search"].location, r["search"].rotation_mode = T, "QUATERNION"
    r["searchb"] = BD.beam("searchb", (0, 0, 0), (0, 0, -1), 0.012, 0.047, "#fff0cc", 1.6)
    r["searchb"].location, r["searchb"].rotation_mode = T, "QUATERNION"
    # snow in the air: three layers that fall and start again
    fm = K.mat("flakem", "#ffffff", 0.6, emit=0.55)
    r["snowfall"] = []
    for i, (n, q) in enumerate(((620, 0.013), (520, 0.017), (380, 0.022))):
        vs, fs = flakes(n, (15, 10, 5), q, 40 + i)
        top = [(v.x, v.y, v.z + 5) for v in map(V, vs)]
        o = BD.mesh("flakes", [*vs, *top], [*fs, *[tuple(a + len(vs) for a in f) for f in fs]], fm, smooth=False)
        o.location = FAR
        o.visible_shadow = False
        r["snowfall"].append(o)
    r["puffs"] = [K.ball("snowbit", rng.uniform(0.02, 0.07), FAR, m["snow"], seg=10) for _ in range(34)]
    r["breath"] = BD.puffs("breath", "#dfe8f8", 6)
    r["faceN"] = K.point("faceN", FAR, 0, "#ffd9b0", 0.2)
    r["rimN"] = K.area("rimN", SNOW + V((0, -5, 3.5)), SNOW + V((0, 0, 0.6)), 3.5, 0, "#8fb4ff")
    r["warmN"] = K.area("warmN", SNOW + V((-2, 6, 3.0)), SNOW + V((0, 0, 0.7)), 3.0, 0, "#ffd0a0")


def fireworks(m, r):
    """Bursts of light: each one is a mesh of streaks that grows and falls."""
    r["fw"] = []
    rng = random.Random(8)
    for i, c in enumerate(("#ff5a4a", "#ffd23f", "#4ac6ff", "#7be05a", "#ff6ad0", "#fff0c0", "#ff9a3a", "#8a7aff")):
        mt = K.glow("fw" + c[1:], c, 1.0)
        mt.cycles.emission_sampling = "NONE"
        vs, fs = [], []
        for j in range(74):
            z = 1 - 2 * (j + 0.5) / 74
            a = j * 2.39996
            d = V((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)) * rng.uniform(0.86, 1.05)
            x = d.orthogonal().normalized()
            y = d.normalized().cross(x)
            o = len(vs)
            for q, w in ((0.42, 0.002), (0.80, 0.009), (0.97, 0.020), (1.0, 0.004)):
                for k in range(4):
                    b = k * math.pi / 2
                    vs.append(d * q + (x * math.cos(b) + y * math.sin(b)) * w)
            for q in range(3):
                for k in range(4):
                    fs.append((o + q * 4 + k, o + q * 4 + (k + 1) % 4, o + q * 4 + 4 + (k + 1) % 4, o + q * 4 + 4 + k))
        ob = BD.mesh(f"fw{i}", vs, fs, mt, smooth=False)
        ob.location, ob.visible_shadow = FAR, False
        tr = K.tube("fwt", [(0, 0, -1), (0, 0, 0)], 0.05, mt, radii=[0.1, 1.0], kind="POLY")
        tr.location = FAR
        r["fw"].append((ob, mt, tr, K.point(f"fwL{i}", FAR, 0, c, 1.5)))
    r["paperrain"] = []
    for i in range(150):
        c = ("#ff4a5a", "#ffc62e", "#3fb6ff", "#5ed65a", "#c06aff")[i % 5]
        r["paperrain"].append((K.box("rain", (0.05, 0.035, 0.002), FAR, K.mat("rain" + c[1:], c, 0.5, emit=0.25), 0.0), rng.uniform(-4.5, 4.5), rng.uniform(-6, 3.0), rng.uniform(0, 6), rng.uniform(0.6, 1.1)))


def bedroom(m, r):
    """Years later: a warm wall, a bed, a window with snow outside, the old pipe and a picture of four friends."""
    H = HOME
    wp = K.mat("wallp", "#3f7a80", 0.85, bump=(60, 0.08))
    BD.stripes(wp, "#376e76", "#478890", 34, axis="X", coord="Generated")
    K.box("hwall", (6.4, 0.1, 3.4), H + V((0, -0.05, 1.7)), wp, 0.0)
    K.box("hskirt", (6.4, 0.05, 0.16), H + V((0, 0.02, 0.08)), K.mat("skirt", "#efe6d2", 0.5, coat=0.3), 0.01)
    K.box("hfloor", (6.4, 5.0, 0.06), H + V((0, 2.4, -0.03)), K.scan("hfloorm", "wood_planks_dirt", 1.8, tint="#e8c090", fallback="#a87848", rough=0.45), 0.0)
    x = 1.05
    pm = K.mat("pipeh", "#c87a48", 0.25, metal=1.0, bump=(16, 0.08))
    K.tube("hpipe", [H + V((x, 0.14, 0)), H + V((x, 0.14, 3.4))], 0.055, pm, kind="POLY")
    for z in (0.35, 1.02, 1.75, 2.6):
        K.lathe("hfl", [(0.055, -0.02), (0.098, -0.02), (0.104, 0), (0.098, 0.02), (0.055, 0.02)], H + V((x, 0.14, z)), pm)
    # the bed
    wd = K.scan("bedw", "rough_wood", 1.2, tint="#e0a870", fallback="#a8743c", rough=0.5)
    K.box("bedhead", (0.10, 1.35, 1.15), H + V((-2.55, 0.85, 0.55)), wd, 0.03)
    K.box("bedb", (2.2, 1.30, 0.22), H + V((-1.45, 0.85, 0.30)), wd, 0.03)
    K.box("bedm", (2.15, 1.24, 0.22), H + V((-1.45, 0.85, 0.48)), m["linen"], 0.08)
    qm = P.cloth_mat("quilt", "#d8553a")
    K.sheet("quilt", lambda u, v: H + V((-1.95 + 1.68 * u, 0.17 + 1.36 * v, 0.62 + 0.03 * math.sin(u * 11 + v * 4) - 0.40 * max(0, v - 0.90) * 6 * 0.6 + 0.02 * math.sin(v * 15))), 34, 34, qm, thick=0.05)
    K.box("hpill", (0.42, 0.72, 0.17), H + V((-2.22, 0.85, 0.66)), m["linen"], 0.075, rot=(0, -0.3, 0))
    # bedside table: lamp, a tin of beetroot with a red ribbon used as a vase
    K.box("bst", (0.50, 0.44, 0.05), H + V((0.42, 0.34, 0.62)), wd, 0.015)
    for a, b in ((-0.2, -0.16), (0.2, -0.16), (-0.2, 0.16), (0.2, 0.16)):
        K.box("bsl", (0.045, 0.045, 0.6), H + V((0.42 + a, 0.34 + b, 0.31)), wd, 0.008)
    K.lathe("hlamp", [(0, 0), (0.08, 0), (0.085, 0.015), (0.03, 0.04), (0.02, 0.10), (0.03, 0.17), (0.012, 0.22), (0, 0.22)], H + V((0.30, 0.30, 0.645)), K.mat("lampbase", "#e8a03a", 0.25, coat=0.6))
    K.lathe("hshade", [(0.075, 0.36), (0.135, 0.20), (0.130, 0.20), (0.071, 0.36)], H + V((0.30, 0.30, 0.645)), K.glow("shadeg", "#ffc27a", 3.4))
    r["homeL"] = K.point("homeL", H + V((0.30, 0.34, 0.95)), 0, "#ffb870", 0.10)
    r["homeK"] = K.area("homeK", H + V((-1.2, 3.6, 2.9)), H + V((0.2, 0.1, 1.2)), 2.2, 0, "#ffd8b0")
    r["homeW"] = K.area("homeW", H + V((-1.35, 0.35, 2.05)), H + V((0.4, 2.4, 0.4)), 0.9, 0, "#9fc0ff", shape="SQUARE")
    # a window onto the snow
    K.box("winv", (1.0, 0.02, 1.05), H + V((-1.35, 0.01, 1.95)), K.glow("winm", "#28406e", 1.0), 0.0)
    wh = K.mat("winf", "#efe6d2", 0.45, coat=0.3)
    for size, c in (((1.16, 0.08, 0.08), (-1.35, 0.03, 2.50)), ((1.24, 0.14, 0.06), (-1.35, 0.05, 1.40)), ((0.08, 0.08, 1.14), (-1.89, 0.03, 1.95)), ((0.08, 0.08, 1.14), (-0.81, 0.03, 1.95)), ((0.035, 0.05, 1.05), (-1.35, 0.03, 1.95)), ((1.0, 0.05, 0.035), (-1.35, 0.03, 1.95))):
        K.box("winb", size, H + V(c), wh, 0.01)
    r["winflakes"] = []
    vs, fs = flakes(90, (0.96, 0.01, 1.0), 0.010, 3)
    r["winflakes"] = BD.mesh("winflakes", [*vs, *[(a, b, c + 1.0) for a, b, c in vs]], [*fs, *[tuple(a + len(vs) for a in f) for f in fs]], K.glow("winfl", "#dfeaff", 1.6), smooth=False)
    r["winflakes"].visible_shadow = False
    nt = r["winflakes"].data.materials[0].node_tree  # nothing below or above the glass
    ge, sp, a, b, mu, tr, mx = (nt.nodes.new(x) for x in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
    a.operation, b.operation, mu.operation = "GREATER_THAN", "LESS_THAN", "MULTIPLY"
    a.inputs[1].default_value, b.inputs[1].default_value = 1.43, 2.46
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    sh = out.inputs[0].links[0].from_socket
    ln = nt.links.new
    ln(ge.outputs["Position"], sp.inputs[0])
    ln(sp.outputs[2], a.inputs[0]), ln(sp.outputs[2], b.inputs[0]), ln(a.outputs[0], mu.inputs[0]), ln(b.outputs[0], mu.inputs[1])
    ln(mu.outputs[0], mx.inputs[0]), ln(tr.outputs[0], mx.inputs[1]), ln(sh, mx.inputs[2]), ln(mx.outputs[0], out.inputs[0])
    # the picture: four friends and a mouse, drawn with crayons
    f = K.empty("frame", H + V((2.02, 0.03, 1.72)))
    for size, c in (((0.98, 0.05, 0.07), (0, 0, 0.355)), ((0.98, 0.05, 0.07), (0, 0, -0.355)), ((0.07, 0.05, 0.72), (-0.455, 0, 0)), ((0.07, 0.05, 0.72), (0.455, 0, 0))):
        K.box("fr", size, c, wd, 0.012, f)
    K.box("frp", (0.90, 0.012, 0.68), (0, -0.01, 0), m["paper"], 0.0, f)
    flat = lambda rr, c, col: K.ball("fd", (rr[0], 0.003, rr[1]), (c[0], 0.0 + c[2] if len(c) > 2 else 0.001, c[1]), K.mat("cr" + col[1:], col, 0.8), f, seg=20)  # noqa: E731
    line = lambda pts, col, w=0.007: K.tube("fl", [(a, 0.004, b) for a, b in pts], w, K.mat("cr" + col[1:], col, 0.8), f, res=2)  # noqa: E731
    line([(-0.42, -0.24), (-0.1, -0.22), (0.2, -0.25), (0.42, -0.23)], "#4fae3a", 0.012)
    flat((0.055, 0.055), (0.34, 0.24), "#f0b020")
    for x, h, top, hat in ((0.26, 1.0, "#66793f", "#3a68a6"), (0.07, 1.04, "#7a7440", "#b8b4aa"), (-0.12, 1.0, "#3f74b8", "#5f7040"), (-0.29, 0.62, "#ffc02e", None)):
        z0 = -0.23
        line([(x - 0.03, z0), (x - 0.012, z0 + 0.15 * h)], "#3a3028")
        line([(x + 0.03, z0), (x + 0.012, z0 + 0.15 * h)], "#3a3028")
        flat((0.050 * h, 0.075 * h), (x, z0 + 0.21 * h, 0.003), top)
        line([(x - 0.10, z0 + 0.20 * h), (x, z0 + 0.25 * h), (x + 0.10, z0 + 0.20 * h)], top, 0.009)
        flat((0.046, 0.046), (x, z0 + 0.32 * h, 0.004), "#f0bf9d")
        if hat:
            flat((0.060, 0.030), (x, z0 + 0.355 * h, 0.006), hat)
        for k in (-1, 1):
            flat((0.006, 0.006), (x + 0.016 * k, z0 + 0.325 * h, 0.008), "#1a1a20")
        line([(x - 0.018, z0 + 0.300 * h), (x, z0 + 0.292 * h), (x + 0.018, z0 + 0.300 * h)], "#c8402c", 0.003)
    flat((0.020, 0.026), (-0.40, -0.20, 0.003), "#9a8a80")
    for k in (-1, 1):
        flat((0.012, 0.012), (-0.40 + 0.015 * k, -0.170, 0.004), "#9a8a80")


def build(m, r, act):
    if act in (5, 10):
        field(m, r)
    if act == 10:
        fireworks(m, r)
        bedroom(m, r)
    if act in (1, 10):
        R.outside(m, r)
        for i, b in enumerate(r["boom"]):  # soft smoke instead of the clay clouds of the short film
            b["soft"] = BD.puffs(f"smoke{i}", "#8d7462", 34)
        E = R.E
        r["outF"] = K.area("outF", E + V((0.4, 1.6, 2.4)), E + V((0, -2.5, 1.0)), 1.6, 0, "#ffe2c0")
        r["outB"] = K.area("outB", E + V((-1.5, -9.0, 3.2)), E + V((0, -3.0, 1.0)), 2.4, 0, "#ffb070")
