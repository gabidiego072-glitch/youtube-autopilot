"""Something is behind forty thousand pins. blender -b --python film3d/alfileres/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.alfileres import score as N  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402
from render_engines.core import assets  # noqa: E402

V = K.V
ST.reset()
cam = ST.camera(exposure=0.30, bloom=0.38, bounces=5, blur=0.0, clip=0.1)
cam.data.clip_end = 400
RAMP = ((0.0, "#150e4a"), (0.30, "#35209a"), (0.75, "#8a1fae"), (1.25, "#e02a7a"), (1.95, "#ff6a34"), (2.75, "#ffb01e"), (3.70, "#fff0a8"))
TOP = 4.4


def pin():
    """The head of a pin, enamelled, on a brass shaft (it comes out towards -y)."""
    me = bpy.data.meshes.new("pin")
    bm = bmesh.new()
    prof = [(0.0, -0.030), (0.020, -0.0285), (0.034, -0.022), (0.0425, -0.011), (0.0455, 0.002), (0.0425, 0.014), (0.030, 0.021), (0.0135, 0.024)]
    n = 14
    rows = []
    for r, y in prof:
        rows.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n))) for i in range(n)] if r else [bm.verts.new((0, y, 0))])
    for a, b in zip(rows, rows[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((a[0], b[j], b[i]) if len(a) == 1 else (a[i], a[j], b[j], b[i]))
            f.smooth = True
    m = 7
    s0 = [bm.verts.new((0.0135 * math.cos(2 * math.pi * i / m), 0.02, 0.0135 * math.sin(2 * math.pi * i / m))) for i in range(m)]
    s1 = [bm.verts.new((0.0135 * math.cos(2 * math.pi * i / m), TOP, 0.0135 * math.sin(2 * math.pi * i / m))) for i in range(m)]
    for i in range(m):
        f = bm.faces.new((s0[i], s0[(i + 1) % m], s1[(i + 1) % m], s1[i]))
        f.smooth, f.material_index = True, 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    e = K.mat("enamel", "#ffffff", 0.22, coat=0.8)
    nt = e.node_tree
    b, at, rd, mr, rp, hs, rn = (nt.nodes["Principled BSDF"], *(nt.nodes.new(q) for q in ("ShaderNodeAttribute", "ShaderNodeAttribute", "ShaderNodeMapRange", "ShaderNodeValToRGB", "ShaderNodeHueSaturation", "ShaderNodeObjectInfo")))
    at.attribute_type = rd.attribute_type = "INSTANCER"
    at.attribute_name, rd.attribute_name = "h", "red"
    mr.inputs["From Max"].default_value = RAMP[-1][0]
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0, (*K.lin(RAMP[0][1]), 1)
    el[1].position, el[1].color = 1, (*K.lin(RAMP[-1][1]), 1)
    for p, c in RAMP[1:-1]:
        el.new(p / RAMP[-1][0]).color = (*K.lin(c), 1)
    vr = nt.nodes.new("ShaderNodeMapRange")
    vr.inputs["To Min"].default_value, vr.inputs["To Max"].default_value = 0.80, 1.12
    L = nt.links.new
    L(at.outputs["Fac"], mr.inputs["Value"])
    L(mr.outputs[0], rp.inputs[0])
    L(rn.outputs["Random"], vr.inputs["Value"])
    L(vr.outputs[0], hs.inputs["Value"])
    L(rp.outputs[0], hs.inputs["Color"])
    L(hs.outputs[0], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (1.0, 0.004, 0.004, 1)
    L(rd.outputs["Fac"], b.inputs["Emission Strength"])
    e.cycles.emission_sampling = "NONE"
    me.materials.append(e)
    me.materials.append(K.mat("shaft", "#d9b070", 0.25, metal=1.0))
    ob = K.link(bpy.data.objects.new("pin", me))
    ob.hide_render = True
    return ob


# ------------------------------------------------------------ the wall: a point for each pin
X, Z = N.grid()
M = len(X)
me = bpy.data.meshes.new("wall")
me.from_pydata([(0, 0, i * 0.001) for i in range(M)], [], [])
for q in ("h", "red"):
    me.attributes.new(q, "FLOAT", "POINT")
wall = K.link(bpy.data.objects.new("wall", me))
ng = bpy.data.node_groups.new("pins", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
gi, go, ip, oi = (ng.nodes.new(q) for q in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeInstanceOnPoints", "GeometryNodeObjectInfo"))
oi.inputs["Object"].default_value, oi.inputs["As Instance"].default_value = pin(), True
ng.links.new(gi.outputs[0], ip.inputs["Points"])
ng.links.new(oi.outputs["Geometry"], ip.inputs["Instance"])
ng.links.new(ip.outputs[0], go.inputs[0])
wall.modifiers.new("pins", "NODES").node_group = ng
rng = np.random.default_rng(4)
JIT = rng.uniform(-0.006, 0.006, (2, M))
P = np.zeros((M, 3), "f4")
P[:, 0], P[:, 2] = X + JIT[0], Z + JIT[1]

K.box("board", (17.2, 0.3, 27.2), (0, 0.15, 0), K.mat("felt", "#0b0920", 0.95, sheen=0.3), 0.02)
wood = K.scan("wood", "dark_wood", 0.35, tint="#6a3a22", fallback="#3a2014", rough=0.35)
for k in (-1, 1):
    K.box("frame", (1.1, 1.5, 28.6), (k * 8.75, -0.1, 0), wood, 0.18)
    K.box("frame2", (18.6, 1.5, 1.1), (0, -0.1, k * 13.8), wood, 0.18)
K.box("room", (90, 0.4, 90), (0, 9, 0), K.mat("roomM", "#1c1636", 0.9), 0.0)
assets.sky(bpy.context.scene, "studio_small_09", 0.16)
K.area("key", (-11.5, -13, 13), (0, 0, 0.5), 5.0, 9500, "#ffe9d2")
K.area("rim", (12.5, -5.5, -7.5), (0, -0.5, 0), 5.0, 3300, "#5fb8ff")
K.area("top", (4, -5.5, 17), (0, -0.5, 2), 6.0, 2600, "#ff9adf")
spot = K.point("dotl", (0, -2, 0), 0, "#ff0a06", 0.12)

B = K.Bake()
for f in range(1, N.FRAMES + 2):
    t = ((f - 1) / N.FPS + N.START) % N.LOOP
    c = N.camera(t)
    dx, dz, g = N.dot(t)
    h = float(N.height(t, np.array([dx]), np.array([dz]))[0])
    B.put(spot, "location", f, (dx, -(h + 1.05), dz))
    B.put(spot.data, "energy", f, 150 * g)
    h0 = float(N.height(t, np.array([c[3]]), np.array([c[5]]))[0])
    fo = V((float(c[3]), -0.5 - 0.6 * h0, float(c[5])))
    ST.aim(B, cam, f, c[:3], c[3:6], float(c[6]), 1.1, focus=fo, shake=0.0, fps=N.FPS)
B.write()


def before(f):
    t = ((f - 1) / N.FPS + N.START) % N.LOOP
    h = N.height(t, X, Z)
    P[:, 1] = -(0.10 + h)
    me.vertices.foreach_set("co", P.ravel())
    dx, dz, g = N.dot(t)
    r = np.hypot(X - dx, Z - dz)
    me.attributes["h"].data.foreach_set("value", h.astype("f4"))
    me.attributes["red"].data.foreach_set("value", (g * 5.5 * np.exp(-((r / 0.20) ** 4))).astype("f4"))
    me.update()


print("pins", M, flush=True)
ST.render(N.FRAMES, (), None, N.FPS, before=before)
