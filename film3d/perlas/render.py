"""A sea of beads on threads. blender -b --python film3d/perlas/render.py -- OUT ..."""

import math
import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402
from film3d.perlas import hall as H  # noqa: E402
from film3d.perlas import sea as N  # noqa: E402

V, ss = K.V, K.ss
ST.reset()
r = H.build()
cam = ST.camera(exposure=0.25, bloom=0.40, blur=0.4, bounces=6)
B = K.Bake()
FR = N.FRAMES


def orbit(deg, dist, z):
    a = math.radians(deg)
    return V((dist * math.cos(a), dist * math.sin(a), z))


# (time, angle, distance, height, target, lens, f-stop)
CAM = [
    (0.0, -122, 2.70, 2.35, (-0.52, 0, 2.10), 31, 2.2),
    (0.75, -119, 2.60, 1.95, (-0.55, 0, 1.22), 32, 2.2),
    (2.8, -104, 3.00, 2.30, (-0.15, 0, 1.08), 31, 2.6),
    (4.8, -82, 2.70, 1.75, (0.0, 0, 1.15), 31, 2.6),
    (6.2, -90, 3.05, 1.80, (0.0, 0, 1.36), 32, 2.8),
    (9.6, -99, 3.15, 2.00, (0.0, 0, 1.36), 32, 2.8),
    (11.2, -112, 2.75, 1.95, (0.0, 0, 1.10), 31, 2.4),
    (12.5, -106, 2.70, 1.55, (-0.25, 0, 1.40), 29, 2.6),
    (13.6, -93, 3.05, 1.50, (0.02, 0, 1.72), 30, 3.2),
    (14.8, -86, 3.25, 1.70, (0.15, 0, 1.52), 29, 3.2),
    (17.2, -98, 3.45, 2.55, (0.0, 0, 1.30), 30, 3.2),
    (N.END, -122, 2.74, 2.37, (-0.52, 0, 2.07), 31, 2.4),
]
for f in range(1, FR + 1):
    t = (f - 1) / N.FPS
    g = [K.keys(t, [(k[0], V(k[4]) if i == 4 else float(k[i])) for k in CAM]) for i in range(1, 7)]
    loc, tgt = orbit(g[0], g[1], g[2]), g[3]
    bz = N.ball(t)
    bp = V((N.BALL[0], N.BALL[1], bz))
    follow = 1 - ss(t, 1.0, 2.4) + ss(t, 18.6, N.END)
    ST.aim(B, cam, f, loc, tgt, g[4], g[5], K.mix(V((0, -0.35, 1.3)), bp, K.clamp(follow)), 0.004)
    B.put(r["ball"], "location", f, bp)
    B.put(r["ballL"], "location", f, bp + V((0.0, -0.12, 0.14)))
    wh = ss(t, N.BREACH - 0.1, N.BREACH + 0.4) * (1 - ss(t, N.SPLASH + 0.2, N.SPLASH + 1.6))
    B.put(r["key"].data, "energy", f, 34 + 40 * wh)
    blue = ss(t, N.DROP, N.DROP + 1.8) * (1 - ss(t, N.SPLASH + 0.8, N.SPLASH + 2.8))
    hush = ss(t, N.HUSH - 0.3, N.HUSH + 0.8) * (1 - ss(t, N.BREACH, N.BREACH + 0.5))
    B.put(r["seaL"].data, "color", f, K.mix(K.lin("#ff9a40"), K.lin("#2f7dff"), blue))
    B.put(r["seaL"].data, "energy", f, (26 + 22 * blue + 40 * wh) * (1 - 0.6 * hush))
B.write()

# ---------------------------------------------------------------- the beads: one mesh point each, instanced by nodes


def bead():
    """One pearl with the end of the thread it hangs from."""
    me = bpy.data.meshes.new("bead")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.0155)
    n = len(bm.faces)
    # only a short piece of thread goes with the bead: long ones would overlap thousands of others and slow the render
    bmesh.ops.create_cone(
        bm, segments=3, radius1=0.0010, radius2=0.0002, depth=0.16, matrix=K.Matrix.Translation((0, 0, 0.08))
    )
    bm.faces.ensure_lookup_table()
    for i, fc in enumerate(bm.faces):
        fc.smooth, fc.material_index = True, int(i >= n)
    bm.to_mesh(me)
    bm.free()
    p = K.mat("pearl", "#ffffff", 0.16, coat=1.0)
    nt = p.node_tree
    b = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type, at.attribute_name = "INSTANCER", "col"
    # brighter in the middle, like a lamp inside a ball of glass; the rim keeps the colour of the bead
    lw, ma = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMapRange")
    lw.inputs["Blend"].default_value = 0.35
    ma.inputs["To Min"].default_value, ma.inputs["To Max"].default_value = 2.3, 0.45
    nt.links.new(lw.outputs["Facing"], ma.inputs["Value"])
    nt.links.new(at.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(ma.outputs[0], b.inputs["Emission Strength"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["Factor"].default_value = 0.75
    mx.inputs["A"].default_value = (0.5, 0.5, 0.55, 1)
    nt.links.new(at.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    p.cycles.emission_sampling = "NONE"
    w = K.mat("thread", "#b9c4d8", 0.3, metal=0.6)
    me.materials.append(p)
    me.materials.append(w)
    ob = K.link(bpy.data.objects.new("bead", me))
    ob.hide_render = True
    return ob


me = bpy.data.meshes.new("sea")
me.from_pydata([(x, y, N.SEA) for x, y in zip(N.XX, N.YY, strict=True)], [], [])
me.attributes.new("next", "FLOAT_VECTOR", "POINT")
me.attributes.new("col", "FLOAT_COLOR", "POINT")
me.attributes.new("on", "BOOLEAN", "POINT")
# the upper part of the threads, still, thinning out before the height the whale reaches
vs, fs = [], []
for x, y in zip(N.X[::3], N.Y[::3], strict=True):
    i = len(vs)
    vs += [(x - 0.0004, y, H.CEIL), (x + 0.0004, y, H.CEIL), (x + 0.0001, y, 2.75), (x - 0.0001, y, 2.75)]
    fs.append((i, i + 1, i + 2, i + 3))
tm = bpy.data.meshes.new("threads")
tm.from_pydata(vs, [], fs)
sea = K.link(bpy.data.objects.new("sea", me))
tm.materials.append(bpy.data.materials.get("thread") or K.mat("thread", "#b9c4d8", 0.3, metal=0.6))
K.link(bpy.data.objects.new("threads", tm))
ng = bpy.data.node_groups.new("beads", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
nn = ng.nodes.new
gi, go, sp, ip, oi, st = (
    nn("NodeGroupInput"),
    nn("NodeGroupOutput"),
    nn("GeometryNodeSetPosition"),
    nn("GeometryNodeInstanceOnPoints"),
    nn("GeometryNodeObjectInfo"),
    nn("GeometryNodeInputSceneTime"),
)
na, po, su, sc, fr = (
    nn("GeometryNodeInputNamedAttribute"),
    nn("GeometryNodeInputPosition"),
    nn("ShaderNodeVectorMath"),
    nn("ShaderNodeVectorMath"),
    nn("ShaderNodeMath"),
)
na.data_type, na.inputs["Name"].default_value = "FLOAT_VECTOR", "next"
su.operation, sc.operation, fr.operation = "SUBTRACT", "SCALE", "FRACT"
oi.inputs["Object"].default_value, oi.inputs["As Instance"].default_value = bead(), True
L = ng.links.new
sel = nn("GeometryNodeInputNamedAttribute")
sel.data_type, sel.inputs["Name"].default_value = "BOOLEAN", "on"
L(sel.outputs["Attribute"], ip.inputs["Selection"])
L(na.outputs["Attribute"], su.inputs[0])
L(po.outputs[0], su.inputs[1])
L(su.outputs[0], sc.inputs[0])
L(st.outputs["Frame"], fr.inputs[0])
L(fr.outputs[0], sc.inputs["Scale"])
L(gi.outputs[0], sp.inputs["Geometry"])
L(sc.outputs[0], sp.inputs["Offset"])
L(sp.outputs[0], ip.inputs["Points"])
L(oi.outputs["Geometry"], ip.inputs["Instance"])
L(ip.outputs[0], go.inputs[0])
sea.modifiers.new("beads", "NODES").node_group = ng


def pose(f):
    import numpy as np

    z, z2, c = N.bake([f])[f]
    co = np.stack([N.XX, N.YY, z], 1).astype("f4")
    me.vertices.foreach_set("co", co.ravel())
    co[:, 2] = z2
    me.attributes["next"].data.foreach_set("vector", co.ravel())
    me.attributes["col"].data.foreach_set("color", np.c_[c, np.ones(N.BEADS)].astype("f4").ravel())
    # beads that hide inside the sea bead of their thread are left out
    zz, z3 = z.reshape(N.LAY, -1), z2.reshape(N.LAY, -1)
    on = (abs(zz - zz[-1]) > 0.012) | (abs(z3 - z3[-1]) > 0.012)
    on[-1] = True
    me.attributes["on"].data.foreach_set("value", on.ravel())
    me.update()
    bpy.context.view_layer.update()


print("ready frames", FR, "beads", N.BEADS, flush=True)
ST.render(FR, fps=N.FPS, shots=[(0, FR)], before=pose)
