"""Seven thousand marbles paint a kitten, and then a tiger. blender -b --python film3d/canicas/render.py -- OUT ..."""

import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.canicas import score as N  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

V, ss, mix = K.V, K.ss, K.mix
HERE = Path(__file__).parent
W, H, D = N.W * N.D, N.H * N.D, N.D
ST.reset()

# ------------------------------------------------------------ the cabinet
wood = K.scan("walnut", "dark_wood", 0.9, tint="#8a5a3c", fallback="#5a3420", rough=0.5)
brass = K.mat("brass", "#a87430", 0.46, metal=1.0)
velvet = K.mat("velvet", "#070a14", 0.9)
wall = K.scan("wall", "painted_plaster_wall", 1.6, tint="#2c5560", fallback="#2c4f58", rough=0.8)
K.box("back", (W + 0.02, 0.02, H + 0.06), (0, 0.024, H / 2), velvet, 0)
K.box("wall", (9, 0.05, 9), (0, 0.42, 1.2), wall, 0)
B1, Y0, DY = 0.085, 0.018, 0.10  # width of the planks, middle and depth
for s in (-1, 1):
    K.box("side", (B1, DY, H + 2 * B1), (s * (W / 2 + B1 / 2), Y0 - 0.012, H / 2), wood, 0.012)
    K.box("trim", (0.007, 0.012, H), (s * (W / 2 + 0.0035), -0.040, H / 2), brass, 0.002)
    for z in (0.0, H):
        K.box("corner", (0.17, 0.006, 0.17), (s * (W / 2 + 0.035), -0.046, z + (0.035 if z else -0.035)), brass, 0.012)
        for a, b in ((0, 0), (0.05, 0), (0, 0.05), (-0.05, 0), (0, -0.05)):
            K.ball("rivet", 0.008, (s * (W / 2 + 0.035) + a, -0.049, z + (0.035 if z else -0.035) + b), brass, seg=14)
K.box("top", (W, 0.05, B1), (0, -0.018, H + B1 / 2), wood, 0.012)
K.box("trimt", (W, 0.012, 0.007), (0, -0.040, H + 0.0035), brass, 0.002)
floor = [K.box("floor", (W / 2 + 0.03, 0.050, 0.035), (0, 0, 0), brass, 0.006) for _ in (0, 1)]
rail = K.box("rail", (W + 0.02, 0.016, 0.05), (0, -0.046, -0.040), wood, 0.006)
for k in range(46):  # out of focus lights on the wall behind, like a room at night
    r = np.random.default_rng(k)
    c = ["#ffb35a", "#ffd9a0", "#ff7f6a", "#7fd0ff"][k % 4]
    x = r.uniform(-2.4, 2.4)
    K.ball("bokeh", r.uniform(0.008, 0.02), (x, 0.36, r.uniform(-0.6, 3.0)), K.glow("g" + c, c, 14), seg=10)

# ------------------------------------------------------------ light
K.area("key", (-1.7, -3.0, 3.3), (0, 0, 1.0), 1.2, 80, "#fff1dd")
K.area("glint", (-0.9, -3.4, 3.6), (0, 0, 1.0), 0.36, 420, "#fffaf0")  # small and strong: the dot of light on every marble
K.area("glint2", (1.5, -3.0, -0.4), (0, 0, 1.0), 0.26, 110, "#a9d4ff")
K.area("fill", (2.4, -2.2, 0.7), (0, 0, 1.0), 1.6, 34, "#bcd8ff")
K.area("wallL", (-1.6, -0.1, 2.9), (-0.9, 0.42, 1.2), 0.5, 20, "#ffb877")
K.area("wallR", (1.6, -0.1, -0.5), (0.9, 0.42, 1.0), 0.5, 16, "#6fc4ff")
# the wood and the brass do not see the two small lamps: they would burn
only = bpy.data.collections.new("glints")
for o in bpy.context.scene.objects:
    if o.type == "MESH" and o.name.split(".")[0] in ("side", "trim", "trimt", "corner", "rivet", "top", "floor", "rail"):
        only.objects.link(o)
for c in only.collection_objects:
    c.light_linking.link_state = "EXCLUDE"
for n in ("glint", "glint2"):
    bpy.data.objects[n].light_linking.receiver_collection = only
    bpy.data.objects[n].visible_diffuse = False  # only the shine
sd = bpy.data.lights.new("sweep", "SPOT")
sd.spot_size, sd.spot_blend, sd.shadow_soft_size, sd.color = 0.34, 1.0, 0.10, (1.0, 0.96, 0.88)
sweep = K.link(bpy.data.objects.new("sweep", sd))
sweep.rotation_mode = "QUATERNION"

cam = ST.camera(exposure=0.0, bloom=0.22, blur=0.45, bounces=4)
sc = bpy.context.scene
sc.view_settings.view_transform, sc.view_settings.look = "Khronos PBR Neutral", "None"
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.010, 0.014, 0.020, 1)


# ------------------------------------------------------------ the marbles: one mesh point each, instanced by nodes
def marble():
    me = bpy.data.meshes.new("marble")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=D / 2)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    m = K.mat("glass", "#ffffff", 0.07, coat=1.0)
    nt = m.node_tree
    b, at = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type, at.attribute_name = "INSTANCER", "col"
    # a lamp inside a ball of coloured glass: brighter in the middle, deeper at the rim
    lw, ma, cu = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMath")
    lw.inputs["Blend"].default_value = 0.42
    ma.inputs["To Min"].default_value, ma.inputs["To Max"].default_value = 0.50, 0.02
    cu.operation, cu.inputs[1].default_value = "POWER", 0.8
    nt.links.new(lw.outputs["Facing"], cu.inputs[0])
    nt.links.new(cu.outputs[0], ma.inputs["Value"])
    nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(at.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(ma.outputs[0], b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "NONE"
    me.materials.append(m)
    ob = K.link(bpy.data.objects.new("marble", me))
    ob.hide_render = True
    return ob


z = np.load(HERE / "marbles.npz")
P = z["p"].astype(np.float32) / 256
NF, M = P.shape[0], P.shape[1]
rest = P[round(N.OPEN * N.FPS) - 1]
rng = np.random.default_rng(8)


def colours(name):
    im = bpy.data.images.load(str(HERE / f"{name}.png"))
    w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[:, :, :3]  # already bottom-up
    # the mean of the little square under each marble
    cs = np.cumsum(np.cumsum(np.pad(px, ((1, 0), (1, 0), (0, 0))), 0), 1)
    cx, cy, q = rest[:, 0] / N.W * w, rest[:, 1] / N.H * h, 3.2
    x0, x1 = np.clip(cx - q, 0, w - 1).astype(int), np.clip(cx + q, 1, w).astype(int)
    y0, y1 = np.clip(cy - q, 0, h - 1).astype(int), np.clip(cy + q, 1, h).astype(int)
    s = cs[y1, x1] - cs[y0, x1] - cs[y1, x0] + cs[y0, x0]
    c = s / np.maximum(1, (y1 - y0) * (x1 - x0))[:, None]
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return np.clip(c * rng.uniform(0.86, 1.10, (len(c), 1)), 0.004, 1)


col = np.concatenate([colours(n) for n in N.PICS])
me = bpy.data.meshes.new("rain")
me.from_pydata([(0, 0, i * 0.001) for i in range(2 * M)], [], [])
for n, t in (("next", "FLOAT_VECTOR"), ("col", "FLOAT_COLOR"), ("on", "BOOLEAN")):
    me.attributes.new(n, t, "POINT")
me.attributes["col"].data.foreach_set("color", np.c_[col, np.ones(2 * M)].astype("f4").ravel())
ob = K.link(bpy.data.objects.new("rain", me))
ng = bpy.data.node_groups.new("marbles", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
nn, L = ng.nodes.new, ng.links.new
gi, go, sp, ip, oi, st = (nn(k) for k in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeSetPosition", "GeometryNodeInstanceOnPoints", "GeometryNodeObjectInfo", "GeometryNodeInputSceneTime"))
na, po, su, sca, fr, sel = (nn(k) for k in ("GeometryNodeInputNamedAttribute", "GeometryNodeInputPosition", "ShaderNodeVectorMath", "ShaderNodeVectorMath", "ShaderNodeMath", "GeometryNodeInputNamedAttribute"))
na.data_type, na.inputs["Name"].default_value = "FLOAT_VECTOR", "next"
sel.data_type, sel.inputs["Name"].default_value = "BOOLEAN", "on"
su.operation, sca.operation, fr.operation = "SUBTRACT", "SCALE", "FRACT"
oi.inputs["Object"].default_value, oi.inputs["As Instance"].default_value = marble(), True
for a, b in (
    (sel.outputs["Attribute"], ip.inputs["Selection"]),
    (na.outputs["Attribute"], su.inputs[0]),
    (po.outputs[0], su.inputs[1]),
    (su.outputs[0], sca.inputs[0]),
    (st.outputs["Frame"], fr.inputs[0]),
    (fr.outputs[0], sca.inputs["Scale"]),
    (gi.outputs[0], sp.inputs["Geometry"]),
    (sca.outputs[0], sp.inputs["Offset"]),
    (sp.outputs[0], ip.inputs["Points"]),
    (oi.outputs["Geometry"], ip.inputs["Instance"]),
    (ip.outputs[0], go.inputs[0]),
):
    L(a, b)
ob.modifiers.new("marbles", "NODES").node_group = ng
depth = np.tile(rng.uniform(-0.0016, 0.0016, M), 2)


def place(t):
    """All the marbles at second t of the loop, in metres, and which ones are there."""
    out, on = [], []
    for k in (0, 1):
        i = N.sim_frame(t, k)
        q = P[i] if i < NF else np.full((M, 2), -999.0, np.float32)
        out.append(q)
        on.append((q[:, 1] > -30) & (q[:, 1] < N.H + 7))
    q = np.concatenate(out)
    return np.stack([(q[:, 0] - N.W / 2) * D, depth, q[:, 1] * D], 1).astype("f4"), np.concatenate(on)


# ------------------------------------------------------------ the camera: (seconds since the floor opened, width of the
# view, centre x, centre z, turn in degrees, tilt in degrees)
CAM = [
    (0.0, 1.50, 0.0, 0.505, 0.0, 0.0),
    (0.55, 1.34, 0.0, 0.43, 1.0, 1.0),
    (1.5, 0.62, -0.06, 0.135, 17.0, 9.0),
    (2.4, 0.56, -0.02, 0.215, 21.0, 11.0),
    (4.2, 0.74, 0.06, 0.46, 12.0, 8.0),
    (5.0, 1.02, 0.02, 0.56, 6.0, 4.0),
    (5.95, 1.44, 0.0, 0.505, 0.5, 0.0),
    (N.HALF, 1.50, 0.0, 0.505, 0.0, 0.0),
]
LENS = 52.0


def pose(f):
    t = (f - 1) / N.FPS
    a, on = place(t)
    b, on2 = place((t + 1 / N.FPS) % N.LOOP)
    b = np.where((on & on2)[:, None], b, a)
    me.vertices.foreach_set("co", a.ravel())
    me.attributes["next"].data.foreach_set("vector", b.ravel())
    me.attributes["on"].data.foreach_set("value", on)
    me.update()
    u, k = N.since_open(t)
    side = 1 if k == 0 else -1  # the second half looks from the other side
    w, cx, cz, tu, ti = (K.keys(u, [(c[0], c[j]) for c in CAM]) for j in range(1, 6))
    dist = w * LENS / 24
    tgt = V((side * cx, 0, cz * H))
    tu, ti = np.radians(side * tu), np.radians(ti)
    loc = tgt + V((np.sin(tu) * np.cos(ti), -np.cos(tu) * np.cos(ti), np.sin(ti))) * dist
    cam.location = loc
    cam.rotation_quaternion = (tgt - loc).to_track_quat("-Z", "Y")
    cam.data.lens, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = LENS, dist, mix(1.6, 2.6, K.clamp((w - 0.55) / 0.9))
    # the floor: two halves that slide apart, and come back before the new marbles arrive
    g = ss(u, 0.0, 0.85) - ss(u, 1.52, 1.84)
    for s, o in zip((-1, 1), floor, strict=True):
        o.location = (s * (W / 4 + 0.015 + g * (W / 2 + 0.03)), 0, -0.0175)
    # a beam of light crosses the finished picture
    x = mix(-1.5, 1.5, K.clamp((u - 5.9) / 1.15))
    p, q = V((x * 0.8, -2.2, 2.6)), V((x * 0.9 + 0.1, 0, H * 0.5 - x * 0.3))
    sweep.location, sweep.rotation_quaternion = p, (q - p).to_track_quat("-Z", "Y")
    sd.energy = 420 * ss(u, 5.85, 6.1) * (1 - ss(u, 6.85, 7.1))
    bpy.context.view_layer.update()


print("ready frames", N.FRAMES, "marbles", 2 * M, flush=True)
ST.render(N.FRAMES, fps=N.FPS, shots=[(0, N.FRAMES)], firsts=(), before=pose)
