"""Inside the submarine of "100 días bajo el mar": one steel room with a round window that changes with the days (marks
on the wall, beards, drawings, the needle of the air). Same size and axes as the bunker: the camera looks along +y to
the bow wall (BACK). The crew are the two soldiers and the mouse of film3d/bunker, now sailors."""

from __future__ import annotations

import math
import random
from pathlib import Path

import bpy
import numpy as np

from film3d.bunker import room as R
from film3d.lib import kit as K
from film3d.lib import people as P

V, FAR = K.V, R.FAR
W, Z0, BACK = 2.1, 1.0, 3.2
PORT, PR = V((0.36, BACK, 1.62)), 0.60  # the round window and its radius
TUBE = V((1.42, BACK, 0.76))  # the door of the torpedo tube that opens
HATCH = V((-0.30, 1.95, 3.34))  # the lid, at the top of its trunk
AIR = V((1.44, BACK - 0.05, 1.66))  # the gauge of the air
FLOORW = math.sqrt(W * W - Z0 * Z0)

NAVY = dict(trousers="#2b3a55", shoes="#3a2a22", sole="#1c1614", hand=1.35)
YOU = {**R.YOU, **NAVY, "top": "#e9e2d2", "stripes": "#24406e", "hat": "sailor"}
SARGE = {**R.SARGE, **NAVY, "top": "#27406b", "stripes": None, "hat": "captain"}


# ---------------------------------------------------------------- the crew


def cap(name, R_, parent, kind):
    """A white sailor cap, or a captain's cap with its visor and badge."""
    e = K.empty(name, (0, 0.03 * R_, 0.50 * R_), parent)
    white = K.mat("capwhite", "#f4efe4", 0.75, sheen=0.4, bump=(60, 0.1))
    if kind == "sailor":
        K.lathe(name + "_top", [(0, 0.86), (0.55, 0.84), (0.92, 0.70), (1.05, 0.42), (1.06, 0.10)], (0, 0, 0), white, e, scale=R_)
        K.lathe(name + "_brim", [(1.05, 0.08), (1.12, 0.06), (1.24, 0.30), (1.27, 0.50), (1.22, 0.53), (1.14, 0.44), (1.05, 0.20), (1.05, 0.08)], (0, 0, 0), white, e, scale=R_)
        K.tube(name + "_ribbon", [(1.262 * R_ * math.cos(a), 1.262 * R_ * math.sin(a), 0.40 * R_) for a in [i * math.pi / 12 for i in range(24)]], 0.028 * R_, K.mat("ribbon", "#24406e", 0.6), e, cyclic=True)
    else:
        navy = K.mat("capnavy", "#1d2f52", 0.7, sheen=0.3)
        K.lathe(name + "_band", [(1.05, 0.02), (1.10, 0.02), (1.12, 0.36), (1.05, 0.38)], (0, 0, 0), navy, e, scale=R_)
        t = K.lathe(name + "_crown", [(0, 0.72), (0.7, 0.72), (1.22, 0.62), (1.36, 0.50), (1.30, 0.42), (1.08, 0.34)], (0, 0, 0), white, e, scale=R_)
        t.rotation_euler = (math.radians(7), 0, 0)
        black, gold = K.mat("visor", "#14130f", 0.12, coat=1.0), K.mat("goldm", "#e3ad3c", 0.22, metal=1.0)

        def vis(u, v):
            a = math.radians(-66 + 132 * u)
            r = 1.09 + 0.42 * v * math.cos(a * 1.25)
            return (r * R_ * math.sin(a), -r * R_ * math.cos(a), (0.06 - 0.20 * v * math.cos(a * 1.2)) * R_)

        K.sheet(name + "_visor", vis, 24, 5, black, e, thick=0.03 * R_)
        K.tube(name + "_cord", [(1.14 * R_ * math.sin(a), -1.14 * R_ * math.cos(a), 0.11 * R_) for a in [math.radians(d) for d in range(-80, 81, 16)]], 0.03 * R_, gold, e)
        K.ball(name + "_badge", (0.15 * R_, 0.05 * R_, 0.15 * R_), (0, -1.11 * R_, 0.30 * R_), gold, e, seg=20)
        for k in (-1, 1):
            K.ball(name + "_wing", (0.14 * R_, 0.04 * R_, 0.06 * R_), (k * 0.23 * R_, -1.075 * R_, 0.27 * R_), gold, e, rot=(0, -k * 0.35, 0), seg=16)
    return e


class Sailor(R.Soldier):
    """A soldier of the bunker who went to sea: other hat, striped jersey or a jacket with golden buttons."""

    def _hair_dad(self, R_):
        super()._hair_dad(R_)
        for o in [*self.helmet.children, self.helmet]:
            bpy.data.objects.remove(o)
        self.helmet = cap(self.c["name"] + "_cap", R_, self.hroot, self.c["hat"])
        self.helmet.rotation_euler = (math.radians(-7), 0, math.radians(4))

    def _body(self):
        super()._body()
        if self.c.get("stripes"):
            stripes(bpy.data.materials[self.c["name"] + "_top"], self.c["stripes"], 15)

    def dress(self):
        super().dress()
        if self.c["hat"] == "captain":  # two rows of buttons
            c = self.c
            gold = K.mat("goldm", "#e3ad3c", 0.22, metal=1.0)
            for k in (-1, 1):
                for i in range(3):
                    b = K.ball(c["name"] + "_gold", (0.019, 0.010, 0.019), (0, 0, 0), gold, seg=16)
                    b.data.transform(K.Matrix.Diagonal((0.019, 0.010, 0.019, 1)))
                    b.scale = (1, 1, 1)
                    self._put(b, (k * 0.082, -c["belly"][1] * (1.075 - 0.035 * i), c["hip"] + 0.17 + 0.115 * i), "chest")


def stripes(m, colour, n):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    old = b.inputs["Base Color"].links[0].from_socket
    tc, sep, mu, fr, gt, mx = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMix"))
    mu.operation, mu.inputs[1].default_value = "MULTIPLY", n
    fr.operation = "FRACT"
    gt.operation, gt.inputs[1].default_value = "GREATER_THAN", 0.58
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mu.inputs[0])
    nt.links.new(mu.outputs[0], fr.inputs[0])
    nt.links.new(fr.outputs[0], gt.inputs[0])
    mx.data_type = "RGBA"
    nt.links.new(gt.outputs[0], mx.inputs["Factor"])
    nt.links.new(old, mx.inputs["A"])
    mx.inputs["B"].default_value = (*K.lin(colour), 1)
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])


# ---------------------------------------------------------------- materials and small parts


def mats():
    m = R.mats()
    m["paint"] = K.scan("paintw", "blue_metal_plate", 1.7, tint="#c9f0e4", fallback="#4f8a86", rough=0.45, coat=0.12)
    m["cream"] = K.scan("creamw", "painted_plaster_wall", 1.7, tint="#f7e3b4", fallback="#d8cba8", rough=0.45, bump=0.6, coat=0.25)
    m["rib"] = K.mat("ribp", "#2f6a68", 0.42, coat=0.25, bump=(25, 0.12))
    m["plank"] = K.scan("plankw", "brown_planks_03", 1.5, tint="#ffd9b0", fallback="#7a5434", rough=0.6, coat=0.1)
    m["brass"] = K.mat("brassw", "#d8a24a", 0.24, metal=1.0, bump=(30, 0.06))
    m["copper"] = K.mat("copperw", "#c9744a", 0.28, metal=1.0, bump=(26, 0.08))
    m["red"] = K.mat("redpaint", "#c22a1e", 0.35, coat=0.5, bump=(40, 0.08))
    m["grey"] = K.mat("greyp", "#6f7f86", 0.45, coat=0.15, bump=(35, 0.1))
    m["rubber"] = K.mat("rubberb", "#1c1d20", 0.6)
    m["dialw"] = K.mat("dialw", "#fbf3dc", 0.5)
    return m


def props(path=None):
    """The things of a props.blend, by name."""
    p = str(path or Path(__file__).parent / "props.blend")
    with bpy.data.libraries.load(p) as (s, d):
        d.objects = [n for n in s.objects if n.startswith("P_")]
    return {o.name[2:].split(".")[0]: o for o in d.objects}


def put(pr, n, loc, rot=(0, 0, 0), k=1.0, parent=None):
    o = bpy.data.objects.new(n, pr[n].data)
    o.location, o.scale = loc, (k, k, k)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    return K.link(o, parent)


def disc_wall(name, y, th, material, holes):
    """The bow wall: a circle with round holes (x, z, radius)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", th / 2
    a0 = math.asin(-(Z0 + 0.05) / W)
    out = [(W * math.cos(a), Z0 + W * math.sin(a)) for a in np.linspace(a0, math.pi - a0, 72)]
    for pts in [out] + [[(x + r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 56, endpoint=False)] for x, z, r in holes]:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for q, p in zip(sp.points, pts, strict=True):
            q.co = (*p, 0, 1)
        sp.use_cyclic_u = True
    ob = K.link(bpy.data.objects.new(name, cu))
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    me.transform(K.Matrix.Translation((0, y, 0)) @ K.Matrix.Rotation(math.radians(90), 4, "X"))
    me.materials.clear()
    me.materials.append(material)
    return K.link(bpy.data.objects.new(name, me))


def ring(name, r, w, d, loc, material, parent=None, bolts=0, bolt=None, rot=(90, 0, 0), h=0.045):
    """A round frame facing -y: inner radius r, width w, depth d, with its bolts."""
    e = K.empty(name, loc, parent)
    e.rotation_euler = tuple(math.radians(a) for a in rot)
    K.lathe(name + "_f", [(r, -0.02), (r, d * 0.7), (r + 0.012, d), (r + w * 0.45, d * 1.12), (r + w - 0.012, d), (r + w, d * 0.7), (r + w, -0.02)], (0, 0, 0), material, e, seg=56)
    for i in range(bolts):
        a = 2 * math.pi * (i + 0.5) / bolts
        K.lathe(name + "_b", [(0, h * 0.5), (h * 0.32, h * 0.46), (h * 0.5, h * 0.25), (h * 0.5, -0.01)], ((r + w / 2) * math.cos(a), (r + w / 2) * math.sin(a), d), bolt or material, e, seg=8)
    return e


def wheel(name, r, material, hub, parent, loc=(0, 0, 0), n=3, t=0.018):
    """A hand wheel in the plane xz."""
    wh = K.empty(name, loc, parent)
    K.tube(name + "_rim", [(r * math.cos(a), 0, r * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]], t, material, wh, cyclic=True)
    for i in range(n):
        a = i * math.pi / n
        K.tube(name + "_sp", [(r * math.cos(a), 0, r * math.sin(a)), (-r * math.cos(a), 0, -r * math.sin(a))], t * 0.65, material, wh)
    K.ball(name + "_hub", (t * 2.2, t * 2.4, t * 2.2), (0, 0, 0), hub, wh, seg=20)
    return wh


def gauge(m, name, r, loc, zones=None):
    """A dial with its needle (rotates about y)."""
    e = K.empty(name, loc)
    ring(name + "_r", r, 0.17 * r, 0.05, (0, 0, 0), m["brass"], e)
    d = K.lathe(name + "_d", [(0, 0), (r * 1.02, 0)], (0, -0.012, 0), m["dialw"], e, rot=(math.pi / 2, 0, 0), seg=48)
    d.modifiers.clear()
    for i in range(13):
        a = math.radians(-120 + 20 * i)
        c, s = math.sin(a), math.cos(a)
        K.tube(name + "_t", [(c * r * 0.76, -0.016, s * r * 0.76), (c * r * 0.93, -0.016, s * r * 0.93)], r * (0.022 if i % 3 else 0.036), m["black"], e, kind="POLY", res=1)
    for a0, a1, col in zones or ():
        K.tube(name + "_z", [(math.sin(math.radians(a)) * r * 0.62, -0.015, math.cos(math.radians(a)) * r * 0.62) for a in np.linspace(a0, a1, 14)], r * 0.055, K.mat("zone" + col[1:], col, 0.5), e, res=1)
    nd = K.empty(name + "_n", (0, -0.026, 0), e)
    K.tube(name + "_ndl", [(0, 0, -0.18 * r), (0, 0, 0.80 * r)], r * 0.045, m["red"], nd, radii=[1.5, 0.35], kind="POLY", res=2)
    K.ball(name + "_c", (0.11 * r, 0.05 * r, 0.11 * r), (0, 0, 0), m["brass"], nd, seg=16)
    return nd


def glass(name="glassw"):
    """A pane that only adds reflections: rays go through without being bent."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tr, gl, mx, fr, out = (nt.nodes.new(x) for x in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeFresnel", "ShaderNodeOutputMaterial"))
    tr.inputs[0].default_value = (0.90, 0.97, 0.97, 1)
    gl.inputs["Roughness"].default_value = 0.03
    fr.inputs[0].default_value = 1.35
    nt.links.new(fr.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def water_mat(name="waterm", colour="#2a8a96", alpha=0.62, rough=0.04, bump=7.0, emit=0.0):
    """Water for shallow floods and jets: shiny, coloured, half transparent. `offset` moves its ripples."""
    m = K.mat(name, colour, rough, coat=0.4, alpha=alpha)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    if emit:
        b.inputs["Emission Color"].default_value = (*K.lin(colour), 1)
        b.inputs["Emission Strength"].default_value = emit
    tc, mp, n, bp = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeBump"))
    mp.name = "offset"
    n.noise_dimensions, n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = "3D", bump, 2
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 0.05
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


# ---------------------------------------------------------------- the room


def shell(m, r):
    """Hull, frames, floor and the bow wall."""
    hx, hy, hr = HATCH.x, HATCH.y, 0.40
    nu, nv = 150, 150
    a0 = math.asin(-Z0 / W)
    vs, fs = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a = a0 + (math.pi - 2 * a0) * i / nu
            vs.append((W * math.cos(a), BACK - 6.8 * j / nv, Z0 + W * math.sin(a)))
    w = nu + 1
    for j in range(nv):
        for i in range(nu):
            q = (j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i)
            c = sum((V(vs[k]) for k in q), V((0, 0, 0))) / 4
            if c.z > 2 and math.hypot(c.x - hx, c.y - hy) < hr + 0.02:
                continue
            fs.append(q)
    me = bpy.data.meshes.new("hull")
    me.from_pydata(vs, [], fs)
    K.smooth(me)
    me.materials.append(m["paint"])
    K.link(bpy.data.objects.new("hull", me))
    for y in (-2.0, -1.1, -0.2, 0.7, 1.35, 2.55):  # frames
        pts = [(1.0 * (W - 0.05) * math.cos(a), y, Z0 + (W - 0.05) * math.sin(a)) for a in np.linspace(a0, math.pi - a0, 30)]
        K.tube("frame", pts, 0.05, m["rib"])
        for a in np.linspace(a0 + 0.15, math.pi - a0 - 0.15, 26):
            K.ball("riv", 0.014, ((W - 0.105) * math.cos(a), y - 0.012, Z0 + (W - 0.105) * math.sin(a)), m["rib"], seg=10)
    K.box("floor", (2 * FLOORW, 6.8, 0.08), (0, BACK - 3.4, -0.04), m["plank"], 0.0)
    for x in (-1.2, 1.2):
        K.box("runner", (0.07, 6.8, 0.012), (x, BACK - 3.4, 0.006), m["brass"], 0.004)
    disc_wall("bow", BACK + 0.06, 0.12, m["cream"], [(PORT.x, PORT.z, PR), (TUBE.x, TUBE.z, 0.27)])
    K.tube("bowrim", [((W - 0.04) * math.cos(a), BACK - 0.02, Z0 + (W - 0.04) * math.sin(a)) for a in np.linspace(a0, math.pi - a0, 40)], 0.055, m["rib"])
    for i in range(34):
        a = a0 + 0.08 + (math.pi - 2 * a0 - 0.16) * i / 33
        K.ball("riv", 0.017, ((W - 0.17) * math.cos(a), BACK - 0.004, Z0 + (W - 0.17) * math.sin(a)), m["brass"], seg=10)
    # the window
    ring("port", PR - 0.02, 0.15, 0.085, PORT, m["brass"], bolts=16, bolt=m["copper"], h=0.055)
    g = K.lathe("pane", [(0, 0), (PR, 0)], PORT + V((0, 0.03, 0)), glass(), rot=(math.pi / 2, 0, 0), seg=48)
    g.visible_shadow = False
    r["pane"] = g
    # torpedo tubes: the right one opens, the left one never does
    for k, c in ((1, TUBE), (-1, V((-TUBE.x, TUBE.y, TUBE.z)))):
        ring("tubef", 0.27, 0.09, 0.07, c, m["grey"], bolts=12, bolt=m["brass"], h=0.04)
        if k > 0:
            q = K.lathe("tubein", [(0.27, 0.0), (0.27, 1.6), (0, 1.6)], c + V((0, 0.0, 0)), m["black"], rot=(-math.pi / 2, 0, 0), seg=40)
            q.modifiers.clear()
        d = K.empty("tubed", c + V((k * 0.31, -0.085, 0)))
        K.lathe("tubel", [(0, 0.085), (0.12, 0.08), (0.22, 0.055), (0.285, 0.03), (0.30, 0.0), (0, -0.01)], (-k * 0.31, 0, 0), m["red"] if k > 0 else m["grey"], d, rot=(math.pi / 2, 0, 0), seg=44)
        K.box("tubeh", (0.13, 0.05, 0.10), (0.0, 0.0, 0), m["brass"], 0.012, d)
        wh = wheel("tubew", 0.125, m["brass"], m["copper"], d, (-k * 0.31, -0.15, 0), t=0.013)
        if k > 0:
            r["tube"], r["tubew"] = d, wh


def trunk(m, r):
    """The hatch in the ceiling: a short well, its lid with a wheel, and the ladder (it can be taken away)."""
    x, y, z = HATCH
    hr = 0.40
    q = K.lathe("well", [(hr, -0.29), (hr, 0.06)], (x, y, z), m["cream"], seg=48)
    q.modifiers.clear()
    pts = []
    for i in range(32):
        a = 2 * math.pi * i / 32
        px, py = x + (hr + 0.01) * math.cos(a), y + (hr + 0.01) * math.sin(a)
        pts.append((px, py, Z0 + math.sqrt(W * W - px * px) - 0.02))
    K.tube("wellrim", pts, 0.04, m["brass"], cyclic=True)
    lid = K.empty("lid", (x, y + hr, z + 0.05))
    K.lathe("lidd", [(0, 0.10), (0.25, 0.085), (0.40, 0.03), (0.44, 0.0), (0.44, -0.03), (0, -0.03)], (0, -hr, 0), m["red"], lid, seg=44)
    wh = K.empty("lidwp", (0, -hr, -0.12), lid)
    wh.rotation_euler = (math.pi / 2, 0, 0)
    r["lidw"] = wheel("lidw", 0.20, m["brass"], m["copper"], wh, n=2)
    r["lid"] = lid
    lad = []
    for k in (-1, 1):
        lad.append(K.tube("rail", [(x - 0.36, y + k * 0.21, 0.0), (x - 0.36, y + k * 0.21, z - 0.10)], 0.022, m["brass"], kind="POLY"))
    for i in range(12):
        zz = 0.24 + 0.26 * i
        lad.append(K.tube("rung", [(x - 0.36, y - 0.21, zz), (x - 0.36, y + 0.21, zz)], 0.016, m["brass"], kind="POLY"))
    r["ladder"] = lad


def fittings(m, r, pr):
    rng = random.Random(4)
    a = lambda d: math.radians(d)  # noqa: E731
    # pipes along the ceiling, with collars
    for ang, rr, mt in ((52, 0.055, "copper"), (45, 0.035, "brass"), (128, 0.045, "red"), (135, 0.06, "grey"), (141, 0.03, "brass"), (30, 0.05, "grey")):
        q = W - 0.13 - rr
        x, z = q * math.cos(a(ang)), Z0 + q * math.sin(a(ang))
        K.tube("pipe", [(x, BACK - 6.6, z), (x, BACK, z)], rr, m[mt], kind="POLY")
        for y in (-1.5, 0.25, 1.75, 2.9):
            K.lathe("collar", [(rr * 0.9, -0.03), (rr * 1.45, -0.028), (rr * 1.45, 0.028), (rr * 0.9, 0.03)], (x, y + rng.uniform(-0.1, 0.1), z), m["brass"] if mt != "brass" else m["copper"], rot=(math.pi / 2, 0, 0), seg=20)
    # real pipes with their valves on the sides
    put(pr, "pipe8", (1.80, 2.05, 1.62), (0, 0, -90), 0.9)
    put(pr, "pipe1", (1.80, 2.05, 0.95), (0, 0, -90), 0.8)
    put(pr, "pipe3", (1.66, 0.95, 1.02), (0, 0, -90), 0.9)
    put(pr, "pipe2", (-1.70, 0.72, 0.65), (0, 0, 90), 0.9)
    # sconces: brass cages with a bulb
    r["bulbs"] = []
    bm = K.glow("bulbw", "#ffcf8a", 20.0)
    r["bulbm"] = bm
    for i, p in enumerate((V((-0.62, BACK - 0.03, 2.42)), V((1.30, BACK - 0.03, 2.36)))):
        put(pr, "sconce", p + V((0, -0.01, -0.12)), (0, 0, 0), 0.72)
        K.ball("bulbg", (0.030, 0.030, 0.045), p + V((0, -0.115, 0.03)), bm, seg=20)
        r["bulbs"].append(K.point(f"sconceL{i}", p + V((0, -0.22, -0.02)), 42, "#ffb56a", 0.05))
    put(pr, "lampbar", (0.98, 0.55, 2.24), (0, 0, 90), 0.8)
    # the red alarm
    e = K.empty("alarm", (0.36, BACK - 0.08, 2.66))
    K.lathe("alb", [(0, 0), (0.075, 0), (0.075, 0.03), (0, 0.03)], (0, 0, 0), m["grey"], e, seg=28, rot=(math.pi / 2, 0, 0))
    am = K.glow("alarmm", "#ff2a14", 0.4)
    K.ball("alg", (0.055, 0.075, 0.055), (0, -0.045, 0), am, e, seg=24)
    r["alarmm"], r["alarmL"] = am, K.point("alarmL", (0.36, BACK - 0.35, 2.60), 0, "#ff2a14", 0.06)
    # gauges
    r["air"] = gauge(m, "airg", 0.215, AIR, ((-120, -60, "#d03424"), (-54, 0, "#e8b030"), (6, 120, "#3f9a5a")))
    r["deep"] = gauge(m, "deepg", 0.10, V((-0.36, BACK - 0.05, 2.28)))
    r["deep2"] = gauge(m, "deepg2", 0.10, V((-0.36, BACK - 0.05, 2.02)))
    # two bunks on the left
    for x in (-1.93, -1.16):
        for y in (1.30, 3.05):
            K.tube("post", [(x, y, 0.0 if x > -1.5 else 0.12), (x, y, 1.72)], 0.028, m["grey"], kind="POLY")
    for z, bl in ((0.40, m["blanket2"]), (1.20, m["blanket"])):
        K.box("bunk", (0.80, 1.80, 0.06), (-1.55, 2.18, z), m["grey"], 0.012)
        K.box("matt", (0.74, 1.72, 0.11), (-1.55, 2.18, z + 0.085), m["linen"], 0.045)
        K.sheet("blk", lambda u, v, z=z: (-1.93 + 0.79 * u, 1.31 + 1.10 * v, z + 0.160 + 0.012 * math.sin(u * 9 + v * 5) - 1.26 * max(0, u - 0.93) + 0.010 * math.sin(v * 17)), 26, 26, bl, thick=0.018)
        K.box("pill", (0.54, 0.32, 0.12), (-1.55, 2.84, z + 0.19), m["linen"], 0.055, rot=(0.12, 0, 0.05))
    # things on the floor and on the walls
    put(pr, "buoy", (-1.92, 0.25, 1.35), (0, 14, 90), 0.72)
    r["box"] = put(pr, "ammo", (1.42, 2.66, 0), (0, 0, -6), 0.95)
    put(pr, "toolbox", (1.45, 2.62, 0.285), (0, 0, 14), 0.9)
    r["bucket"] = put(pr, "bucket", (-1.05, 1.18, 0), (0, 0, 30), 0.85)
    r["box2"] = put(pr, "box", (1.42, 1.62, 0), (0, 0, -78), 0.95)
    r["pan"] = put(pr, "pan", FAR, (0, 0, 0), 1.35)
    r["boots"] = put(pr, "boots", (-1.02, 2.96, 0), (0, 0, 25), 1.0)


def life(m, r, pr):
    """What tells the time: marks, drawings; and what the crew uses."""
    mk = R.marks(m)
    for o in mk:  # from the wall of the bunker to the left of the window
        o.location = V((-0.44, BACK - 0.010, -0.02))
        o.scale = (0.82, 1, 0.80)
        o.location.z = 0.40
    ink = K.mat("inkm", "#1d3358", 0.8)
    for o in mk:
        o.data.materials.clear()
        o.data.materials.append(ink)
    r["marks"] = mk
    # a lantern for the dark, and a cheese
    ln = K.empty("lant", FAR)
    K.lathe("lbase", [(0, 0), (0.075, 0), (0.08, 0.02), (0.065, 0.045), (0, 0.05)], (0, 0, 0), m["brass"], ln)
    K.lathe("ltop", [(0.06, 0.19), (0.075, 0.20), (0.04, 0.235), (0, 0.245)], (0, 0, 0), m["brass"], ln)
    K.lathe("lglass", [(0.052, 0.045), (0.066, 0.10), (0.060, 0.17), (0.05, 0.19)], (0, 0, 0), glass(), ln)
    K.tube("lhand", [(0.06, 0, 0.205), (0.05, 0, 0.30), (-0.05, 0, 0.30), (-0.06, 0, 0.205)], 0.004, m["brass"], ln)
    fl = K.ball("lflame", (0.016, 0.016, 0.040), (0, 0, 0.10), K.glow("flame", "#ffa53a", 40.0), ln, seg=16)
    r["lant"], r["flame"] = ln, fl
    r["lantL"] = K.point("lantL", (0, 0, 0.13), 30, "#ff9a48", 0.05, ln)
    r["cheese"] = cheese()
    # soap, foam and a brush for the morning at the window
    b = K.empty("brush", FAR)
    K.tube("bh", [(0, 0, 0), (0.17, 0, 0.012)], 0.010, K.mat("brushh", "#e2493b", 0.3, coat=0.6), b, kind="POLY")
    K.box("bb", (0.055, 0.028, 0.035), (0.0, 0, -0.022), K.mat("brushb", "#f6f2ea", 0.8), 0.006, b)
    r["brush"] = b
    fo = K.mat("foam", "#ffffff", 0.75, sss=0.3)
    rg = random.Random(3)
    r["foam"] = [K.ball("foamb", rg.uniform(0.018, 0.034), FAR, fo, seg=14) for _ in range(11)]


def cheese():
    """A wedge of cheese with its holes."""
    m = K.mat("cheesem", "#f6bf32", 0.45, sss=0.35, coat=0.1)
    e = K.empty("cheese", FAR)
    me = bpy.data.meshes.new("cheesew")
    pts = [(0, 0.07, 0), (-0.055, -0.06, 0), (0.055, -0.06, 0)]
    me.from_pydata([(x, y, z) for z in (0, 0.062) for x, y, _ in pts], [], [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
    ob = K.link(bpy.data.objects.new("cheesew", me), e)
    b = ob.modifiers.new("b", "BEVEL")
    b.width, b.segments = 0.007, 3
    K.smooth(me)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    me.materials.append(m)
    d = K.mat("cheesed", "#d18a14", 0.6)
    for x, y, z, q in ((-0.02, -0.0605, 0.036, 0.013), (0.026, -0.0605, 0.022, 0.009), (0.01, -0.0605, 0.050, 0.006), (-0.036, -0.012, 0.030, 0.011), (0.033, -0.005, 0.040, 0.010), (0.0, 0.0, 0.0625, 0.014), (-0.02, -0.035, 0.0625, 0.009)):
        K.ball("hole", (q, q, q * 0.35) if z > 0.06 else (q, q * 0.4, q), (x, y, z), d, e, seg=16)
    return e


def table(m, r, pr):
    tb = K.empty("table", R.TABLE)
    K.box("tabt", (0.80, 0.66, 0.045), (0, 0, 0.75), m["wood"], 0.012, tb)
    for x in (-0.34, 0.34):
        for y in (-0.27, 0.27):
            K.tube("tabl", [(x, y, 0), (x, y, 0.73)], 0.022, m["grey"], tb, kind="POLY")
    put(pr, "radio", (0.17, 0.06, 0.772), (0, 0, 8), 0.95, tb)
    r["table"] = tb


def build(pr):
    """The room and its lamps. Returns (materials, rig)."""
    m, r = mats(), {}
    r["mouse"] = R.mouse(m)
    hel = r["mouse"]["helm"]  # it is a sailor now
    for o in list(hel.children):
        bpy.data.objects.remove(o)
    e = K.empty("mcap", FAR)
    c = cap("mcapm", 0.040, e, "sailor")
    c.location = (0, 0, -0.012)
    bpy.data.objects.remove(hel)
    r["mouse"]["helm"] = e
    shell(m, r)
    trunk(m, r)
    fittings(m, r, pr)
    life(m, r, pr)
    table(m, r, pr)
    r["grit"] = [K.box("grit", (q, q * 0.8, q * 0.7), FAR, m["cream"], q * 0.2, seg=1) for q in [random.Random(i).uniform(0.008, 0.024) for i in range(40)]]
    r["key"] = K.area("key", (-0.4, -1.7, 2.6), (0.1, 2.2, 0.9), 1.5, 80, "#ffe2c4")
    r["cold"] = K.area("cold", (-1.6, 0.0, 2.2), (0.5, 2.6, 0.9), 0.9, 38, "#7fc4ff")
    r["bar"] = K.area("bar", (0.90, 0.6, 2.16), (0.45, 1.3, 0), 0.9, 60, "#ffd6a0", "RECTANGLE")
    r["bar"].data.size_y = 0.2
    w = K.area("window", PORT + V((0, 0.28, 0.10)), PORT + V((-0.10, -2.0, -0.9)), 1.05, 70, "#58c8e8")
    r["window"] = w
    r["charL"] = K.point("charL", FAR, 0, "#ffe8d6", 0.18)
    return m, r
