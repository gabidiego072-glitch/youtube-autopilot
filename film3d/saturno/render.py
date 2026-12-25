"""A rough stone on a lathe turns out to be Saturn. blender -b --python film3d/saturno/render.py -- OUT ..."""

import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.lib import build as BL  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402
from film3d.saturno import score as N  # noqa: E402

V, TAU = K.V, 2 * math.pi
Q, M4 = K.Matrix, K.Matrix
ST.reset()
C = V((0, 0, 1.20))  # the middle of the lathe
HUB = V((0.0, 0.25, 4.55))  # the lamp of the orrery
SEG = 288
CA = math.radians(24)  # the tool touches the stone in front, a little below the axis
D_ = V((0, -math.cos(CA), -math.sin(CA)))

# ------------------------------------------------------------ materials
walnut = K.scan("walnut", "dark_wood", 0.9, tint="#8a5a3c", fallback="#5a3420", rough=0.5)
bench = K.scan("bench", "wood_table_001", 1.5, tint="#a06a44", fallback="#6a4128", rough=0.45)
brass = K.mat("brass", "#c08a3a", 0.28, metal=1.0, bump=(60, 0.05))
brassd = K.mat("brassd", "#8a5f28", 0.42, metal=1.0, bump=(60, 0.08))
steel = K.mat("steel", "#aab2ba", 0.22, metal=1.0)
iron = K.mat("iron", "#1f3a38", 0.38, coat=0.5, bump=(80, 0.06))
night = K.mat("night", "#16244c", 0.75)
gold = K.mat("gold", "#e0a840", 0.35, metal=1.0, emit=0.25)


def lins(cs, gamma=1.0):
    return np.array([K.lin(c) for c in cs]) ** gamma


BAND = lins(N.BANDS, 1.35)
RCOL = lins([c for _, c in N.RINGS], 1.6) * np.array([1.10, 0.86, 0.58])
RPOS = np.array([p for p, _ in N.RINGS])


def ramp(u, pos, col):
    return np.stack([np.interp(u, pos, col[:, i]) for i in range(3)], -1)


def bandcol(x):
    """The layers of the stone: what will be the clouds of the planet."""
    u = (np.asarray(x) / 0.31 + 1) / 2
    u = np.where(u > 1, 1 - (u - 1), np.where(u < 0, -u, u))  # further out the layers go back
    n = len(BAND)
    p = u * (n - 1)
    i = np.clip(p.astype(int), 0, n - 2)
    f = np.clip((p - i - 0.5) / 0.34 + 0.5, 0, 1)[..., None]  # clear edges
    c = BAND[i] * (1 - f) + BAND[i + 1] * f
    return c * (1 + 0.10 * np.sin(np.asarray(x) * 190) + 0.06 * np.sin(np.asarray(x) * 431 + 1))[..., None]


def ringcol(r):
    return ramp((np.asarray(r) - 0.335) / (N.RO - 0.335), RPOS, RCOL)


def stone_mat(name):
    """Colour, wear and shine come from the points of the mesh: `col` and `sh` (x: raw crust, y: polish)."""
    m = K.mat(name, "#ffffff", 0.5, coat=0.0)
    nt = m.node_tree
    b, nn, L = nt.nodes["Principled BSDF"], nt.nodes.new, nt.links.new
    ca, sa, sp = nn("ShaderNodeAttribute"), nn("ShaderNodeAttribute"), nn("ShaderNodeSeparateXYZ")
    ca.attribute_name, sa.attribute_name = "col", "sh"
    L(sa.outputs["Vector"], sp.inputs[0])
    tc = nn("ShaderNodeTexCoord")
    n1, n2 = nn("ShaderNodeTexNoise"), nn("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 9, 8
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 60, 4
    st = nn("ShaderNodeMapping")
    st.inputs["Scale"].default_value = (1, 0.06, 0.06)  # what the tool leaves goes round
    L(tc.outputs["Object"], n1.inputs["Vector"])
    L(tc.outputs["Object"], st.inputs[0])
    L(st.outputs[0], n2.inputs["Vector"])
    # colour: mottled where raw, fine lines where cut
    mo, mx = nn("ShaderNodeMapRange"), nn("ShaderNodeMix")
    mo.inputs["From Min"].default_value, mo.inputs["From Max"].default_value = 0.32, 0.68
    mo.inputs["To Min"].default_value, mo.inputs["To Max"].default_value = 0.45, 1.5
    L(n1.outputs["Fac"], mo.inputs["Value"])
    mf = nn("ShaderNodeMix")
    mf.data_type = "FLOAT"
    mf.inputs[2].default_value = 1.0
    L(sp.outputs["X"], mf.inputs[0])
    fine = nn("ShaderNodeMapRange")
    fine.inputs["From Min"].default_value, fine.inputs["From Max"].default_value = 0.3, 0.7
    fine.inputs["To Min"].default_value, fine.inputs["To Max"].default_value = 0.88, 1.10
    L(n2.outputs["Fac"], fine.inputs["Value"])
    L(fine.outputs[0], mf.inputs[2])
    L(mo.outputs[0], mf.inputs[3])
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 1
    cc = nn("ShaderNodeCombineColor")
    for q in range(3):
        L(mf.outputs[0], cc.inputs[q])
    L(ca.outputs["Color"], mx.inputs["A"])
    L(cc.outputs[0], mx.inputs["B"])
    L(mx.outputs["Result"], b.inputs["Base Color"])
    # roughness 0.92 raw, 0.55 cut, 0.16 polished
    r1, r2 = nn("ShaderNodeMath"), nn("ShaderNodeMath")
    r1.operation = r2.operation = "MULTIPLY_ADD"
    r1.inputs[1].default_value, r1.inputs[2].default_value = 0.40, 0.52
    r2.inputs[1].default_value = -0.36
    L(sp.outputs["X"], r1.inputs[0])
    L(sp.outputs["Y"], r2.inputs[0])
    L(r1.outputs[0], r2.inputs[2])
    L(r2.outputs[0], b.inputs["Roughness"])
    L(sp.outputs["Y"], b.inputs["Coat Weight"])
    b.inputs["Coat Roughness"].default_value = 0.08
    bp, hx = nn("ShaderNodeBump"), nn("ShaderNodeMix")
    hx.data_type = "FLOAT"
    L(sp.outputs["X"], hx.inputs[0])
    sc = nn("ShaderNodeMath")
    sc.operation, sc.inputs[1].default_value = "MULTIPLY", 0.05
    L(n2.outputs["Fac"], sc.inputs[0])
    L(sc.outputs[0], hx.inputs[2])
    L(n1.outputs["Fac"], hx.inputs[3])
    L(hx.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.06
    L(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Subsurface Weight"].default_value = 0.0
    return m


# ------------------------------------------------------------ the stone: a turned mesh, new in every frame
TH = np.arange(SEG) * TAU / SEG
COS, SIN = np.cos(TH), np.sin(TH)


class Turned:
    """Strips of a turned shape: each strip keeps its own points, so the corners between them stay sharp."""

    def __init__(self, name, sizes, mat, parent, closed=False):
        self.sizes, self.n = sizes, sum(sizes)
        fs, o = [], 0
        w = np.arange(SEG)
        w1 = (w + 1) % SEG
        for s in sizes:
            i = np.arange(s - 1)[:, None]
            a = o + i * SEG
            fs.append(np.stack([a + w, a + w1, a + SEG + w1, a + SEG + w], -1).reshape(-1, 4))
            o += s * SEG
        fs = np.concatenate(fs)
        me = bpy.data.meshes.new(name)
        me.vertices.add(self.n * SEG)
        me.loops.add(len(fs) * 4)
        me.polygons.add(len(fs))
        me.loops.foreach_set("vertex_index", fs.ravel().astype(np.int32))
        me.polygons.foreach_set("loop_start", np.arange(0, len(fs) * 4, 4, dtype=np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
        me.attributes.new("col", "FLOAT_COLOR", "POINT")
        me.attributes.new("sh", "FLOAT_VECTOR", "POINT")
        me.materials.append(mat)
        me.update(calc_edges=True)
        self.me, self.ob = me, K.link(bpy.data.objects.new(name, me), parent)

    def set(self, x, r, col, raw, polish):
        """x (n,), r (n, SEG) or (n,), col (n, 3) or (n, SEG, 3), raw and polish the same."""
        n = self.n
        r = np.broadcast_to(r if r.ndim == 2 else r[:, None], (n, SEG))
        co = np.empty((n, SEG, 3), "f4")
        co[..., 0], co[..., 1], co[..., 2] = x[:, None], r * COS, r * SIN
        self.me.vertices.foreach_set("co", co.ravel())
        c = np.ones((n, SEG, 4), "f4")
        c[..., :3] = col if col.ndim == 3 else col[:, None, :]
        self.me.attributes["col"].data.foreach_set("color", c.ravel())
        s = np.zeros((n, SEG, 3), "f4")
        s[..., 0] = raw if raw.ndim == 2 else raw[:, None]
        s[..., 1] = polish if polish.ndim == 2 else polish[:, None]
        self.me.attributes["sh"].data.foreach_set("vector", s.ravel())
        self.me.update()


sm = stone_mat("stone")
spin = K.empty("spin", C)  # what turns with the lathe
A_, B_, W_ = N.NC + 1, N.NX, N.NW_ + 1
SIZES = [A_, B_, W_, 2, W_, B_, A_]
blank = Turned("blank", SIZES, sm, spin)
IDX = np.concatenate([np.arange(0, A_), np.arange(N.NC, N.NC + B_), np.arange(N.NC + B_ - 1, N.NC + B_ + N.NW_)])
xs0 = [N.side_curve(0.0, s)[0][IDX] for s in (-1, 1)]
CRUST = {}
for s, x0 in zip((-1, 1), xs0, strict=True):
    X = np.repeat((s * x0)[:, None], SEG, 1)
    rk = N.rock(X, np.repeat(TH[None], len(x0), 0))
    CRUST[s] = np.where(np.abs(X) < 0.30, np.maximum(rk, 0.700), rk)
rg = np.random.default_rng(3)
crusta, crustb = np.array(K.lin("#4a4038")), np.array(K.lin("#75665a"))


def stone(t, to=None):
    parts = []
    for s in (-1, 1):
        x, r = N.side_curve(t, s)
        x, r = x[IDX], r[IDX]
        rr = np.repeat(r[:, None], SEG, 1)
        if t < N.FREE:
            f = r / max(r.max(), 1e-6)
            end = np.arange(len(x)) < A_  # the flat ends shrink with their edge
            ck = CRUST[s].copy()
            ck[:A_] = CRUST[s][A_][None] * f[:A_, None] / max(f[A_ - 1], 1e-6)
            raw = (ck <= rr + 1e-5) & (r[:, None] > 0.047)
            raw[:A_] = raw[A_]
            if t >= (N.RIGHT if s > 0 else N.LEFT)[0] + 0.10:
                raw[:A_] = False
            rr = np.minimum(rr, ck)
            _ = end
        else:
            raw = np.zeros_like(rr, bool)
        wavy = 0.0035 * np.sin(3 * TH + 1) + 0.002 * np.sin(8 * TH)
        col = bandcol(s * x[:, None] + wavy[None])
        if t < N.FREE:
            face = np.arange(len(x)) >= A_ + B_
            if t >= N.RING[0]:
                w = N.ss(r, N.r_ring(t) - 0.004, N.r_ring(t) + 0.004) * face * (r > N.RI)
                col = col * (1 - w[:, None, None]) + ringcol(r)[:, None, :] * w[:, None, None]
            lum = 0.75 + 0.5 * ((rr - 0.6) / 0.2)[..., None]
            cr = (crusta + (crustb - crusta) * np.clip(np.sin(5 * TH + 14 * x[:, None]) * 0.5 + 0.5, 0, 1)[..., None]) * np.clip(lum, 0.45, 1.3)
            col = np.where(raw[..., None], cr, col)
        u = N.go(t, N.POLISH)
        pol = N.ss(-s * x, -(0.36 - 0.80 * u) - 0.0, -(0.36 - 0.80 * u) + 0.10) if t >= N.POLISH[0] else np.zeros(len(x))
        parts.append((s * x, rr, col, raw.astype("f4"), pol))
    (xa, ra, ca, wa, pa), (xb, rb, cb, wb, pb) = parts
    rim = lambda a, b: np.stack([a[-1], b[-1]])  # noqa: E731
    cat = lambda a, b: np.concatenate([a, rim(a, b), b[::-1]])  # noqa: E731
    colr = cat(ca, cb)
    pol = cat(pa, pb)
    colr = colr * (1 + 0.25 * pol[:, None, None]) if pol.max() > 0 else colr
    (to or blank).set(cat(xa, xb), cat(ra, rb), colr, cat(wa, wb), pol)


hull = K.empty("hull", (0, 0, 0))  # the ring, free
RC = N.ring_curves()
ring = Turned("ring", [241, 241], sm, hull)
rx = np.concatenate([np.append(a, a[0]) for a, _ in RC])
rr_ = np.concatenate([np.append(b, b[0]) for _, b in RC])


def ring_shape(t):
    p = N.ss(rr_, N.RO - 0.35 * N.go(t, (9.5, 10.4)), N.RO + 0.02 - 0.35 * N.go(t, (9.5, 10.4))) if t >= 9.5 else np.zeros(len(rr_))
    ring.set(rx, rr_, ringcol(rr_) * (1 + 0.25 * p[:, None]), np.zeros(len(rr_), "f4"), p)


# ------------------------------------------------------------ the lathe
bpy.ops.object.select_all(action="DESELECT")
K.box("benchtop", (7.0, 3.4, 0.10), (0, -0.55, -0.05), bench, 0.02)
for y in (-0.34, 0.34):  # the bed: two steel ways on an iron frame
    K.box("way", (6.4, 0.13, 0.07), (0, y, 0.36), steel, 0.012)
    K.box("bed", (6.4, 0.20, 0.30), (0, y, 0.17), iron, 0.03)
for x in (-2.4, -0.8, 0.8, 2.4):
    K.box("rib", (0.09, 0.62, 0.22), (x, 0, 0.14), iron, 0.02)


def turned(name, prof, loc, mat, parent=None, s=1):
    """A lathe profile (radius, along x)."""
    return K.lathe(name, prof, loc, mat, parent, seg=56, rot=(0, s * math.pi / 2, 0))


# headstock on the left: housing, bearing, spindle, chuck with three jaws
HX = -0.545
K.clay("head", [("caps", (-1.52, 0, 1.20), (-1.02, 0, 1.20), 0.42, 0.40), ("ball", (-1.30, 0, 0.66), (0.42, 0.34, 0.42)), ("caps", (-1.50, 0, 0.46), (-1.08, 0, 0.46), 0.26, 0.26)], iron, voxel=0.022, smooth_it=10)
turned("bearing", [(0.0, 0.12), (0.26, 0.12), (0.30, 0.10), (0.31, 0.02), (0.30, -0.06), (0.24, -0.08)], (-0.66 - 0.09, 0, 1.20), brass)
for i in range(8):
    a = i * TAU / 8
    K.ball("bolt", 0.022, (-0.632, 0.255 * math.cos(a), 1.20 + 0.255 * math.sin(a)), steel, seg=14)
grip = K.empty("grip", C)  # turns with the stone
chuck = K.empty("chuck", (0, 0, 0), grip)
turned("spindle", [(0.0, 0.25), (0.09, 0.25), (0.10, 0.20), (0.10, -0.1)], (HX - 0.13, 0, 0), steel, chuck)
turned("plate", [(0.0, 0.05), (0.19, 0.05), (0.205, 0.035), (0.205, -0.03), (0.17, -0.05), (0.12, -0.06)], (HX - 0.02, 0, 0), brass, chuck)
new = Turned("new", SIZES, sm, grip)  # the next stone: put there while nobody looks
stone(0.0, new)
jaws = []
for i in range(3):
    j = K.empty("jaw", (HX + 0.02, 0, 0), chuck)
    j.rotation_euler = (i * TAU / 3, 0, 0)
    jaws.append(K.empty("jawin", (0, 0, 0), j))
    K.box("jawm", (0.09, 0.055, 0.10), (0.045, 0, 0.105), steel, 0.012, jaws[-1])
    K.box("jawb", (0.03, 0.045, 0.06), (0.0, 0, 0.165), brassd, 0.008, jaws[-1])
stubs = [K.lathe("stub", [(0.0, 0.082), (0.030, 0.082), (0.045, 0.076), (0.045, -0.08), (0.0, -0.08)], (s * 0.385, 0, 0), sm, grip, seg=40, rot=(0, s * -math.pi / 2, 0)) for s in (-1, 1)]
for o in stubs:
    n = len(o.data.vertices)
    for nm, ty, key, w in (("col", "FLOAT_COLOR", "color", (*K.lin("#c9a878"), 1)), ("sh", "FLOAT_VECTOR", "vector", (0, 0, 0))):
        o.data.attributes.new(nm, ty, "POINT").data.foreach_set(key, np.tile(np.array(w, "f4"), n))
# tailstock on the right
tail = K.empty("tail", (0, 0, 0))
K.clay("tailm", [("caps", (1.10, 0, 1.20), (1.62, 0, 1.20), 0.23, 0.25), ("caps", (1.34, 0, 0.50), (1.36, 0, 1.05), 0.27, 0.17), ("caps", (1.12, 0, 0.44), (1.62, 0, 0.44), 0.19, 0.19)], iron, voxel=0.018, smooth_it=10, parent=tail)
turned("quill", [(0.0, 0.10), (0.018, 0.09), (0.075, -0.06), (0.095, -0.09), (0.095, -0.46)], (0.585, 0, 1.20), steel, tail, -1)
turned("collar", [(0.10, 0.05), (0.155, 0.05), (0.17, 0.03), (0.17, -0.05), (0.10, -0.06)], (0.90, 0, 1.20), brass, tail, -1)
wheel = K.empty("wheel", (1.98, 0, 1.20), tail)
K.tube("wrim", [(0, 0.26 * math.cos(a), 0.26 * math.sin(a)) for a in [i * TAU / 24 for i in range(24)]], 0.026, brass, wheel, cyclic=True)

# the tool: a gouge with a walnut handle, held by a brass ring on a sliding carriage
tool = K.empty("tool", FAR := (0, -60, 0))
tool.rotation_mode = "QUATERNION"
K.box("blade", (0.060, 0.022, 0.52), (0, 0.0, 0.30), steel, 0.007, tool)
bm = bmesh.new()
for p in [(-0.030, -0.011, 0.045), (0.030, -0.011, 0.045), (0.030, 0.011, 0.045), (-0.030, 0.011, 0.045), (-0.030, 0.0, 0.0), (0.030, 0.0, 0.0)]:
    bm.verts.new(p)
bm.verts.ensure_lookup_table()
for f in ((0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)):
    bm.faces.new([bm.verts[i] for i in f])
me = bpy.data.meshes.new("edge")
bm.to_mesh(me)
me.materials.append(steel)
K.link(bpy.data.objects.new("edge", me), tool)
K.lathe("ferrule", [(0.036, 0.52), (0.047, 0.53), (0.050, 0.56), (0.047, 0.60), (0.050, 0.63), (0.047, 0.66)], (0, 0, 0), brass, tool)
K.lathe("handle", [(0.047, 0.655), (0.062, 0.70), (0.056, 0.78), (0.068, 0.92), (0.072, 1.08), (0.058, 1.22), (0.064, 1.28), (0.050, 1.34), (0.0, 1.36)], (0, 0, 0), walnut, tool)
RAILY = -1.02
for z in (0.10, 0.24):
    K.tube("rail", [(-3.2, RAILY - 0.06 * (z > 0.2), z), (3.2, RAILY - 0.06 * (z > 0.2), z)], 0.030, brass, kind="POLY")
for x in (-1.7, 1.7):
    K.box("railfoot", (0.10, 0.26, 0.34), (x, RAILY - 0.03, 0.15), iron, 0.03)
car = K.empty("car", (0, RAILY, 0))
K.box("carb", (0.30, 0.24, 0.13), (0, -0.03, 0.19), brassd, 0.03, car)
for s in (-1, 1):
    K.ball("knob", 0.035, (s * 0.09, -0.16, 0.20), walnut, car, seg=20)
post = K.lathe("post", [(0.0, 0.0), (0.036, 0.0), (0.036, 1.0), (0.0, 1.0)], (0, 0, 0.2), steel, car)
hold = K.empty("hold", (0, 0, 0))
hold.rotation_mode = "QUATERNION"
K.tube("holdr", [(0.062 * math.cos(a), 0.062 * math.sin(a), 0) for a in [i * TAU / 16 for i in range(16)]], 0.020, brass, hold, cyclic=True)

# ------------------------------------------------------------ the room: a round workshop under a painted sky
floorm = K.scan("floor", "herringbone_parquet", 1.6, tint="#7a5034", fallback="#4c3222", rough=0.4)
K.box("floor", (16, 16, 0.1), (0, 0, -1.05), floorm, 0)
RW = 5.2
seg = 72
BL.mesh("drumwall", [(RW * math.cos(i * TAU / seg), RW * math.sin(i * TAU / seg), z) for z in (-1.0, 3.1) for i in range(seg)], [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)], K.scan("panel", "dark_wood", 1.3, tint="#5a3d2c", fallback="#3a261b", rough=0.55))
dome = []
for j in range(20):
    e = j / 19 * math.pi / 2
    dome += [(RW * math.cos(e) * math.cos(i * TAU / seg), RW * math.cos(e) * math.sin(i * TAU / seg), 3.1 + 4.2 * math.sin(e)) for i in range(seg)]
BL.mesh("dome", dome, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(19) for i in range(seg)], night)
rn = random.Random(4)


def sky(a, e, r=0.985):
    return V((r * RW * math.cos(e) * math.cos(a), r * RW * math.cos(e) * math.sin(a), 3.1 + r * 4.2 * math.sin(e)))


starm = K.glow("starg", "#ffd98a", 2.2)
starm.cycles.emission_sampling = "NONE"
for _ in range(420):
    a, e = rn.uniform(0, TAU), math.asin(rn.uniform(0.03, 0.99))
    K.ball("star", rn.choice((0.010, 0.012, 0.016, 0.026)), sky(a, e), starm, seg=8)
for _ in range(20):  # constellations in gold wire
    a, e = rn.uniform(math.pi * 0.05, math.pi * 0.95), rn.uniform(0.12, 1.1)
    p = [sky(a, e, 0.98)]
    for _k in range(rn.randint(3, 5)):
        a, e = a + rn.uniform(-0.16, 0.16), K.clamp(e + rn.uniform(-0.15, 0.15), 0.06, 1.3)
        p.append(sky(a, e, 0.98))
    K.tube("const", p, 0.0045, starm, kind="POLY", res=2)
    for q in p:
        K.ball("cstar", 0.032, q, starm, seg=10)
for i in range(16):  # ribs and the ring where the dome begins
    a = (i + 0.5) * TAU / 16
    K.tube("rib2", [sky(a, e, 0.985) for e in np.linspace(0, 1.5, 10)], 0.045, brassd, res=3)
for z, r in ((3.1, 0.09), (2.95, 0.05)):
    K.tube("cornice", [(0.97 * RW * math.cos(i * TAU / 48), 0.97 * RW * math.sin(i * TAU / 48), z) for i in range(48)], r, walnut, cyclic=True, res=3)
# shelves of books, jars and small globes at the back
bookm = [K.mat(f"bk{i}", c, 0.6, sheen=0.2) for i, c in enumerate(("#6e2b24", "#23495a", "#7a5a24", "#2f4a30", "#4a2c4c", "#8a6a44", "#1f2f4c", "#a3703a", "#5c1f2c"))]
lamp = K.glow("lampg", "#ffb35c", 9.0)
lamp.cycles.emission_sampling = "NONE"
for z in (0.10, 0.78, 1.46, 2.14):
    for i in range(26):
        a = math.radians(18 + 144 * i / 25)
        K.box("shelf", (0.70, 0.42, 0.045), (4.92 * math.cos(a), 4.92 * math.sin(a), z), walnut, 0.008, rot=(0, 0, a + math.pi / 2))
    a = math.radians(20)
    while a < math.radians(160):
        k = rn.random()
        if k < 0.06:
            K.ball("jar", rn.uniform(0.06, 0.12), (4.78 * math.cos(a), 4.78 * math.sin(a), z + 0.14), lamp if rn.random() < 0.6 else brass, seg=16)
            a += 0.075
            continue
        w, h, d = rn.uniform(0.035, 0.075), rn.uniform(0.34, 0.54), rn.uniform(0.22, 0.30)
        if k > 0.95:
            a += 0.04
            continue
        K.box("book", (d, w, h), ((4.95 - 0.12) * math.cos(a), 4.83 * math.sin(a), z + 0.02 + h / 2), rn.choice(bookm), 0.008, rot=(rn.uniform(-0.03, 0.03), 0, a), seg=1)
        a += (w + 0.004) / 4.83
for x, y, h in ((-1.9, 1.25, 0.9), (1.95, 1.3, 0.7)):  # two lamps on the bench
    K.lathe("lstand", [(0.0, 0.0), (0.16, 0.0), (0.16, 0.02), (0.03, 0.06), (0.022, h), (0.0, h)], (x, y, 0), brass)
    K.ball("bulb", 0.075, (x, y, h + 0.05), K.glow("bulbg", "#ffc071", 14.0), seg=20)
    K.point("lp", (x, y - 0.1, h + 0.08), 34, "#ffab5c", 0.08)

# ------------------------------------------------------------ the orrery
orr = K.empty("orr", HUB)
K.lathe("hang", [(0.045, 0.30), (0.05, 0.36), (0.03, 0.44), (0.028, 3.2)], (0, 0, 0), brass, orr)
sun = K.ball("sun", 0.30, (0, 0, 0), K.glow("sung", "#ffb347", 7.0), orr, seg=48)
bpy.data.materials["sung"].cycles.emission_sampling = "NONE"
K.point("sunl", tuple(HUB), 260, "#ffbe6e", 0.30)
for k, tl in ((0, 0.0), (1, 0.5)):
    K.tube("cage", [(0.40 * math.cos(a), 0.40 * math.sin(a) * math.cos(0.4 + k), 0.40 * math.sin(a) * math.sin(0.4 + k)) for a in [i * TAU / 32 for i in range(32)]], 0.012, brass, orr, cyclic=True)
for i in range(4):
    turnz = [(0.0, -0.02), (0.14 + 0.05 * i, -0.02), (0.14 + 0.05 * i, 0.02), (0.0, 0.02)]
    K.lathe("gear", turnz, (0, 0, 0.42 + 0.085 * i), brass if i % 2 else brassd, orr, seg=48)


def planet_mat(name, cols, scale=(1, 1, 7), rough=0.35, det=3.0, dist=0.6, sharp=0.0):
    m = K.mat(name, cols[0], rough, coat=0.5)
    nt = m.node_tree
    nn, L = nt.nodes.new, nt.links.new
    tc, mp, nz, rp = nn("ShaderNodeTexCoord"), nn("ShaderNodeMapping"), nn("ShaderNodeTexNoise"), nn("ShaderNodeValToRGB")
    mp.inputs["Scale"].default_value = scale
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = 1.0, det, dist
    L(tc.outputs["Object"], mp.inputs[0])
    L(mp.outputs[0], nz.inputs["Vector"])
    L(nz.outputs["Fac"], rp.inputs[0])
    e = rp.color_ramp.elements
    while len(e) < len(cols):
        e.new(0.5)
    for i, c in enumerate(cols):
        e[i].position = 0.33 + 0.34 * i / (len(cols) - 1)
        e[i].color = (*K.lin(c), 1)
    if sharp:
        rp.color_ramp.interpolation = "CONSTANT"
    L(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


PLANETS = [  # radius of the arm, size, height, first angle, turns while the orrery plays, material
    ("mercury", 0.72, 0.085, -0.25, 200, 0.42, planet_mat("m1", ["#6f665e", "#a79a8c", "#857a6e"], (5, 5, 5))),
    ("venus", 1.02, 0.13, 0.10, 318, 0.34, planet_mat("m2", ["#c98f4a", "#f0d39a", "#e0b46e"], (1.2, 1.2, 4))),
    ("earth", 1.34, 0.15, -0.30, 236, 0.28, planet_mat("m3", ["#1d56a8", "#2a77c9", "#3f8f4a", "#7fae55", "#f4f7fa"], (2.4, 2.4, 2.8), 0.25, 5, 0.3, 1)),
    ("mars", 1.62, 0.115, 0.22, 150, 0.23, planet_mat("m4", ["#8f3b20", "#c8613a", "#e08a5a"], (3, 3, 3.6))),
    ("jupiter", 2.05, 0.36, -0.10, 25, 0.17, planet_mat("m5", ["#8a5230", "#d9a878", "#f3e2c8", "#c07a4c", "#efd3ae"], (0.5, 0.5, 10), 0.35, 4, 0.9)),
    ("uranus", 2.55, 0.21, 0.35, 118, 0.11, planet_mat("m6", ["#7fd0d4", "#a9e6e4"], (0.4, 0.4, 5))),
    ("neptune", 2.90, 0.20, -0.35, 62, 0.08, planet_mat("m7", ["#1f3fb0", "#3f72e0", "#2a53c8"], (0.6, 0.6, 6))),
]
SAT = ("saturn", 1.72, 0.30, 0.02, 266, 0.06)  # its arm waits, empty, in front
arms = {}


def arm(name, rad, size, dz, top):
    """A brass arm from the hub to the planet, with a small cup under it."""
    e = K.empty("arm_" + name, (0, 0, 0), orr)
    z0 = 0.42 + 0.085 * (top % 4)
    pts = [(0.10, 0, z0), (0.30 * rad, 0, z0 + 0.05), (0.78 * rad, 0, z0 - 0.02), (rad, 0, max(dz + size + 0.16, z0 - 0.30)), (rad, 0, dz + size + 0.02)]
    K.tube("armt", pts, 0.016, brass, e)
    K.lathe("cup", [(0.0, 0.05), (0.03, 0.045), (0.05, 0.0), (0.045, -0.02)], (rad, 0, dz + size + 0.02), brass, e, seg=24)
    return e


for i, (n, rad, size, dz, a0, w, m) in enumerate(PLANETS):
    e = arm(n, rad, size, dz, i)
    arms[n] = (e, a0, w)
    p = K.ball(n, size, (rad, 0, dz), m, e, seg=48)
    p.rotation_euler = (0.3, 0.1 * i, i)
    if n == "earth":
        K.ball("moon", 0.04, (rad + 0.24, 0.05, dz + 0.04), K.mat("moonm", "#c9c5bd", 0.8, bump=(20, 0.5)), e, seg=20)
arms["saturn"] = (arm("saturn", SAT[1], 0.33, SAT[3], 2), SAT[4], SAT[5])
PIN = 0.012

# ------------------------------------------------------------ light
key = K.area("key", (-2.3, -2.6, 3.6), (0, 0, 1.2), 1.1, 330, "#ffdcb0")
K.area("rim", (2.6, 2.4, 3.0), (0, 0, 1.3), 1.0, 300, "#7fb4ff")
K.area("fill", (2.6, -3.4, 1.6), (0, 0, 1.2), 2.2, 46, "#ffcf9e")
K.area("under", (0.6, -2.6, 4.0), tuple(HUB), 1.6, 60, "#9fc0ff")
K.area("domel", (0, 0, 2.7), (0, 0, 7), 4.5, 150, "#6f8ff0")
K.area("shelfl", (0, 2.2, 3.2), (0, 5, 0.9), 2.5, 120, "#ffb36e")
sh = BL.beam("shaft", (1.5, 2.4, 5.6), (0.0, -0.2, 0.2), 0.30, 0.95, "#a9c8ff", 0.055)
cam = ST.camera(exposure=0.30, bloom=0.30, blur=0.45, bounces=5, clip=0.05)
sc = bpy.context.scene
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.030, 1)
sc.cycles.transparent_max_bounces = 14


# ------------------------------------------------------------ chips
def tip(t):
    x, r, le, on = N.tool(t % N.LOOP)
    return C + V((x, 0, 0)) + D_ * r, r, le, on


DT = 1.0 / N.FPS
rng = np.random.default_rng(17)
birth, pos, vel, colr, size = [], [], [], [], []
for f in range(round(9.2 * N.FPS)):
    t = f * DT
    p, r, le, on = tip(t)
    if not on:
        continue
    n = 26 if t < N.ROUGH[1] else 21 if t < N.LEFT[1] else 14 if t < N.RING[1] else 8
    x = p.x
    for _ in range(n):
        birth.append(t + rng.random() * DT)
        pos.append((p.x + rng.uniform(-0.02, 0.02), p.y, p.z))
        s = rng.uniform(0.5, 1.5)
        vel.append((rng.normal(0.25 * (1 if le > 0 else -1), 0.45), -0.95 * s + rng.normal(0, 0.15), 0.70 * s + rng.normal(0, 0.25)))
        if t < N.ROUGH[1] and rng.random() < 0.55:
            c = crusta + (crustb - crusta) * rng.random()
        elif N.RING[0] <= t <= N.RING[1]:
            c = ringcol(np.array(r))
        else:
            c = bandcol(np.array(x + rng.uniform(-0.02, 0.02)))
        colr.append(np.array(c).ravel()[:3])
        size.append(rng.uniform(0.6, 1.5) * (1.0 if t < N.LEFT[1] else 0.55))
birth, pos, vel, colr, size = (np.array(q, "f8") for q in (birth, pos, vel, colr, size))
NB = len(birth)
G, NR, NS = 3.6, 9, 3
curl = rng.uniform(1.5, 5.5, NB) * np.sign(rng.uniform(-1, 1, NB))  # how much each shaving rolls up
length, width = rng.uniform(0.05, 0.13, NB) * size, rng.uniform(0.010, 0.020, NB) * size
ax1 = rng.normal(size=(NB, 3))
ax1 /= np.linalg.norm(ax1, axis=1)[:, None]
spin0, spinv = rng.uniform(0, TAU, NB), rng.uniform(-14, 14, NB)
u = np.linspace(0, 1, NR)
ang = curl[:, None] * u
rad = length / np.abs(curl)
lx = rad[:, None] * np.sin(np.abs(ang)) * np.exp(-0.05 * np.abs(ang))
lz = rad[:, None] * (1 - np.cos(ang)) * np.exp(-0.05 * np.abs(ang))
cross = np.linspace(-0.5, 0.5, NS)
local = np.empty((NB, NR, NS, 3))
local[..., 0] = lx[..., None] - (length * 0.3)[:, None, None]
local[..., 1] = width[:, None, None] * cross[None, None, :] + (0.012 * size)[:, None, None] * u[None, :, None] * curl[:, None, None] * 0.25
local[..., 2] = lz[..., None]
local = local.reshape(NB, -1, 3)
# each one lands on the bench (or on the ways) and stays
BZ = 0.012 + 0.030 * rng.random(NB)
tl = (vel[:, 2] + np.sqrt(vel[:, 2] ** 2 + 2 * G * np.maximum(pos[:, 2] - BZ, 0))) / G
fs = []
for q in range(NR - 1):
    for w in range(NS - 1):
        a = q * NS + w
        fs.append((a, a + 1, a + NS + 1, a + NS))
fs = (np.arange(NB)[:, None, None] * NR * NS + np.array(fs)[None]).reshape(-1, 4)
me = bpy.data.meshes.new("chips")
me.vertices.add(NB * NR * NS)
me.loops.add(len(fs) * 4)
me.polygons.add(len(fs))
me.loops.foreach_set("vertex_index", fs.ravel().astype(np.int32))
me.polygons.foreach_set("loop_start", np.arange(0, len(fs) * 4, 4, dtype=np.int32))
me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
me.attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.repeat(np.c_[colr, np.ones(NB)].astype("f4"), NR * NS, 0).ravel())
me.attributes.new("velocity", "FLOAT_VECTOR", "POINT")  # Cycles blurs with it
cm = K.mat("chipm", "#ffffff", 0.55, sheen=0.2)
at = cm.node_tree.nodes.new("ShaderNodeAttribute")
at.attribute_name = "col"
cm.node_tree.links.new(at.outputs["Color"], cm.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
me.materials.append(cm)
me.update(calc_edges=True)
chips = K.link(bpy.data.objects.new("chips", me))
print("chips", NB, flush=True)


def chip_shape(t):
    if t > 12.8:  # (out of the picture) somebody sweeps the bench
        chips.hide_render = True
        return
    chips.hide_render = False
    a = np.clip(t - birth, 0, None)
    fly = np.minimum(a, tl)
    p = pos + vel * fly[:, None]
    p[:, 2] -= 0.5 * G * fly**2
    after = np.clip(a - tl, 0, 0.35)
    p[:, :2] += vel[:, :2] * 0.35 * (after - after**2 / 0.7)[:, None]  # a little slide
    p[:, 2] += 0.03 * np.sin(np.pi * np.clip(after / 0.22, 0, 1)) * (after < 0.22)
    th = spin0 + spinv * (fly + 0.4 * after)
    c, s = np.cos(th), np.sin(th)
    flat = np.clip((a - tl) / 0.2, 0, 1)  # on the bench they lie down
    k = ax1.copy()
    k[:, 2] += 6 * flat * np.sign(k[:, 2] + 1e-6)
    k /= np.linalg.norm(k, axis=1)[:, None]
    K_ = k[:, None, :]
    v = local * c[:, None, None] + np.cross(np.broadcast_to(K_, local.shape), local) * s[:, None, None] + K_ * (local * K_).sum(-1, keepdims=True) * (1 - c)[:, None, None]
    v = v + p[:, None, :]
    v[birth > t] = (0, 0, -30)
    me.vertices.foreach_set("co", v.astype("f4").ravel())
    w = np.where((a < tl)[:, None], vel - np.array([0, 0, G]) * fly[:, None], 0)
    w[(birth > t) | (birth < t - 20)] = 0
    me.attributes["velocity"].data.foreach_set("vector", np.repeat((w / N.FPS).astype("f4"), NR * NS, 0).ravel())
    me.update()


dust = BL.puffs("dust", "#cdb594", 9)


# ------------------------------------------------------------ where everything is
def smooth(a, b, x):
    return a + (b - a) * x


def sat_arm(t):
    """Angle of Saturn's arm: still until the planet is there."""
    return math.radians(SAT[4]) + TAU * orbit(t) * SAT[5]


def orbit(t):
    """How much the orrery has played (it stops at the end and starts again when the planet arrives)."""
    a = max(0.0, t - N.DOCK)
    return 0.34 * (a * a / 0.6 if a < 0.6 else 2 * a - 0.6)


TILT = math.radians(26.7)


def saturn(t):
    """Matrix of the planet, matrix of the ring."""
    a = TAU * N.turns(t)
    base = M4.Translation(C) @ M4.Rotation(a, 4, "X")
    if t < N.FREE:
        return base, base
    up = float(N.ss(t, N.LIFT[0], N.LIFT[1] - 0.05))
    sway = math.sin(math.pi * up)
    dock = HUB + V((SAT[1] * math.cos(sat_arm(t)), SAT[1] * math.sin(sat_arm(t)), SAT[3]))
    p = C.lerp(dock, up) + V((0.35 * sway, -0.75 * sway, 0.05 * math.sin(3 * math.pi * up)))
    hop = 0.05 * math.exp(-5 * max(0, t - N.DOCK)) * math.sin(30 * (t - N.DOCK)) * (t > N.DOCK)
    p.z += hop
    # the axis goes from lying along x to standing with its famous tilt
    q0 = V((1, 0, 0)).rotation_difference(V((1, 0, 0)))
    goal = V((math.sin(TILT), -0.32, math.cos(TILT))).normalized()
    q1 = V((1, 0, 0)).rotation_difference(goal)
    tu = float(N.ss(t, 10.2, 12.3))
    q = q0.slerp(q1, tu)
    slow = a + 0.9 * max(0, t - 10.3)
    m = M4.Translation(p) @ q.to_matrix().to_4x4()
    e = t - N.FREE
    wb = 0.30 * math.exp(-e / 1.1) * (1 - math.exp(-e * 9))  # freed, the ring wobbles like a coin and settles
    ph = 2 * math.pi * 1.7 * e
    wr = M4.Rotation(wb * math.cos(ph), 4, "Y") @ M4.Rotation(wb * math.sin(ph), 4, "Z")
    return m @ M4.Rotation(slow, 4, "X"), m @ wr @ M4.Rotation(TAU * N.turns(N.FREE) + 1.5 * e * math.exp(-e / 4), 4, "X")


# camera: (time, place, target, lens, f)
CAM = [
    (0.0, (0.62, -2.62, 2.62), (0.02, -0.05, 1.10), 34, 3.2),
    (1.2, (0.30, -2.40, 2.45), (0.05, -0.05, 1.12), 36, 3.2),
    (2.5, (0.80, -2.25, 2.35), (0.10, -0.05, 1.14), 37, 3.2),
    (3.7, (1.45, -2.05, 2.15), (0.12, -0.05, 1.12), 38, 3.2),
    (4.7, (0.40, -2.35, 2.35), (0.00, -0.05, 1.12), 37, 3.2),
    (5.7, (-1.20, -2.10, 2.20), (-0.10, -0.05, 1.14), 37, 3.2),
    (6.7, (0.50, -2.15, 2.20), (0.02, -0.10, 1.16), 38, 3.2),
    (7.7, (1.55, -1.75, 1.95), (0.02, -0.18, 1.14), 40, 3.2),
    (8.7, (1.70, -1.62, 1.75), (0.00, -0.12, 1.16), 41, 3.2),
    (9.4, (1.60, -1.80, 1.65), (0.00, -0.05, 1.18), 38, 3.2),
    (10.3, (1.30, -2.35, 1.75), (0.00, -0.05, 1.28), 35, 3.5),
    (11.6, (0.70, -3.70, 2.95), (0.12, -0.40, 2.85), 33, 4.0),
    (13.1, (0.12, -4.35, 4.30), (0.02, -0.30, 4.78), 30, 5.0),
    (14.4, (-0.25, -4.25, 4.50), (0.0, 0.05, 5.12), 28, 5.0),
    (15.6, (0.20, -3.90, 3.60), (0.0, -0.05, 2.90), 31, 4.5),
    (16.3, (0.60, -3.05, 2.95), (0.02, -0.05, 1.45), 33, 3.5),
]


def camera(t):
    """A soft curve through the keys that closes on itself."""
    n = len(CAM)
    ts = [k[0] for k in CAM]
    i = max(j for j in range(n) if ts[j] <= t)
    get = lambda j: (ts[j % n] + N.LOOP * (j // n), np.array([*CAM[j % n][1], *CAM[j % n][2], CAM[j % n][3], CAM[j % n][4]], float))  # noqa: E731
    (t0, p0), (t1, p1), (t2, p2), (t3, p3) = (get(j) for j in (i - 1, i, i + 1, i + 2))
    h = t2 - t1
    m1 = h * 0.5 * ((p1 - p0) / (t1 - t0) + (p2 - p1) / h)
    m2 = h * 0.5 * ((p2 - p1) / h + (p3 - p2) / (t3 - t2))
    u = (t - t1) / h
    return (2 * u**3 - 3 * u**2 + 1) * p1 + (u**3 - 2 * u**2 + u) * m1 + (-2 * u**3 + 3 * u**2) * p2 + (u**3 - u**2) * m2


B = K.Bake()
for o in (spin, grip, hull):
    o.rotation_mode = "XYZ"
hull.rotation_mode = spin.rotation_mode = "QUATERNION"
lastq = {}


def putm(o, f, m):
    q = m.to_quaternion()
    if o.name in lastq and lastq[o.name].dot(q) < 0:
        q.negate()
    lastq[o.name] = q
    B.put(o, "location", f, m.translation)
    B.put(o, "rotation_quaternion", f, q)


for f in range(0, N.FRAMES + 2):
    t = f / N.FPS - 1 / N.FPS  # frame 1 is second 0
    full = -1 if t < 0 else 0  # (the last key is second LOOP itself, not second 0: nothing may jump inside the blur)
    tt = t - full * N.LOOP
    p, r = saturn(tt)
    lath = TAU * (N.turns(tt) + N.turns(N.LOOP) * full)
    # (the stone turns more than half a circle between two frames nowhere: 2.6 turns a second are 31 degrees a frame)
    putm(spin, f, p)
    putm(hull, f, r)
    B.put(grip, "rotation_euler", f, (lath, 0, 0))
    # the lathe lets go, and holds the next one
    op = float(N.ss(tt, N.FREE + 0.02, N.FREE + 0.55) * (1 - N.ss(tt, 15.5, N.GRIP)))
    B.put(tail, "location", f, (0.34 * op, 0, 0))
    B.put(chuck, "location", f, (-0.05 * op, 0, 0))
    for o in jaws:
        B.put(o, "location", f, (0, 0, 0.07 * (op if tt > 12 else 0) + (0.0 if N.RIGHT[0] - 0.2 < tt < 12 else 0.02)))
    B.put(wheel, "rotation_euler", f, (7 * op, 0, 0))
    B.put(stubs[0], "location", f, (-0.385 - 0.05 * op, 0, 0))
    B.put(stubs[1], "location", f, (0.385 + 0.34 * op, 0, 0))
    # the tool
    x, rr, le, on = N.tool(tt)
    tp = C + V((x, 0, 0)) + D_ * rr
    lr = math.radians(le)
    dr = (D_ * math.cos(lr) + V((math.sin(lr), 0, 0))).normalized()
    side = dr.cross(V((0, 0, 1))).normalized()
    nz_ = side.cross(dr)
    q = K.Matrix((side, -nz_, dr)).transposed().to_quaternion()
    jit = V((0.0015 * math.sin(97 * tt), 0, 0.0015 * math.sin(83 * tt + 1))) if on else V((0, 0, 0))
    putm(tool, f, M4.Translation(tp + jit) @ q.to_matrix().to_4x4())
    s_ = (RAILY - tp.y) / dr.y
    s_ = K.clamp(s_, 0.30, 1.0)
    h = tp + dr * s_
    putm(hold, f, M4.Translation(h) @ q.to_matrix().to_4x4())
    B.put(car, "location", f, (h.x, h.y, 0))
    B.put(post, "scale", f, (1, 1, max(0.05, h.z - 0.26)))
    BL.cloud(B, dust, f, tt, (tp + V((0, -0.12, 0.10)), 0.20, 0.10 if tt < N.ROUGH[1] else 0.06) if on else None, V((0, -70, 0)))
    # the orrery
    ob_ = orbit(tt)
    for e, a0, w in arms.values():
        B.put(e, "rotation_euler", f, (0, 0, math.radians(a0) + TAU * w * ob_))
    gl = 1 + 0.7 * float(N.ss(tt, N.DOCK - 0.05, N.DOCK + 0.25)) * (1 - float(N.ss(tt, 15.0, 16.5)))
    B.put(bpy.data.objects["sunl"].data, "energy", f, 230 * gl)
    B.put(bpy.data.materials["sung"].node_tree, 'nodes["Emission"].inputs[1].default_value', f, 5.5 * gl)
    cv = camera(tt)
    focus = p.translation + V((0, -0.25, 0.05)) if tt < 13.8 else V(cv[3:6])
    if 7.0 < tt < 9.2:
        focus = tp
    ST.aim(B, cam, f, cv[:3], cv[3:6], float(cv[6]), float(cv[7]), focus=focus, shake=0.0, fps=N.FPS)
B.write()


def before(f):
    t = ((f - 1) / N.FPS) % N.LOOP
    stone(t)
    new.ob.hide_render = t < N.SWAP
    ring.ob.hide_render = t < N.FREE
    for o in stubs:
        o.hide_render = not N.FREE <= t < N.SWAP
    if N.FREE <= t:
        ring_shape(t)
    chip_shape(t)


ST.render(N.FRAMES, (), None, N.FPS, before=before)
