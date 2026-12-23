"""Two players fight for the ball: one photograph.
blender -b --python scene.py -- pose  DIR K          simulates the clothes of player K -> DIR/posed_K.blend
blender -b --python scene.py -- shot  DIR OUT.png SCALE SAMPLES [x0,x1,y0,y1]"""

import math
import os
import random
import resource
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.batalla import mocap  # noqa: E402
from film3d.batalla import puppet as P  # noqa: E402

resource.setrlimit(resource.RLIMIT_DATA, (11 << 30, 11 << 30))  # fail here, not everything else
A = sys.argv[sys.argv.index("--") + 1 :]
D = A[1]
PH = f"{D}/../hum/ph/"
mocap.D = Path(D) / "mocap"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


# clip, instant, where the hips are, heading (0 looks at the camera, -y), limbs moved by hand {bone: (direction, weight, up)}
# directions are in the world of the picture: x right, -y to the camera
PLAY = {
    0: {"clip": "10_05", "t": 2.44, "at": (-0.27, 0.06), "turn": 0.34, "lean": (0.0, 0.10), "head": 0.30, "point": {"LeftArm": ((0.50, -0.42, -0.78), 1, None), "LeftForeArm": ((0.78, -0.45, -0.22), 1, None)}, "face": {"effort": 0.95, "anger": 0.75, "yell": 0.16}, "look": (0.16, -0.40, 0.25)},
    1: {"run": 0.0, "clip": "10_03", "t": 1.20, "at": (0.42, 0.22), "turn": -0.30, "lean": (0.0, -0.08), "head": 0.42, "point": {}, "face": {"effort": 0.45, "anger": 0.6, "yell": 0.18}, "look": (0.05, -0.45, 0.2)},
}
BALL = (0.02, -0.62, 0.11)
exec(Path(f"{D}/tune.py").read_text()) if os.path.exists(f"{D}/tune.py") else None


def heading(clip, t):
    R, _ = clip.at(t)
    f = R["Hips"] @ np.array([0, -1.0, 0])
    return math.atan2(f[0], -f[1])


def pose(k):
    q = PLAY[k]
    m = P.load(f"{D}/cast", [k])[k]
    clip = P.Clip(q["clip"])
    h = -heading(clip, q["t"])
    turn = q["turn"] + h
    pre, run, hold = 26, 14, 0
    end = pre + run
    Z = rz(turn)
    pt = {n: (Z.T @ np.array(d, float), w, None if u is None else Z.T @ np.array(u, float)) for n, (d, w, u) in q["point"].items()}
    lx, ly = q["lean"]
    L = Matrix(rz(turn).T.tolist()).to_4x4() @ Matrix.Rotation(ly, 4, "Y") @ Matrix.Rotation(lx, 4, "X") @ Matrix(rz(turn).tolist()).to_4x4()
    Ln = np.array(L.to_3x3())
    bones = m.rig.pose.bones
    prev = {}
    restq = {n: Quaternion() for n in m.order}
    for f in range(1, end + hold + 1):
        t = q["t"] - max(0, end - max(f, pre)) / 60
        u = min(1, (f - 1) / (pre - 1))
        u = u * u * (3 - 2 * u)
        W, root = m.solve(clip, t, point=pt)
        for n in W:
            W[n] = Ln @ W[n]
        side = Ln @ clip.at(t)[0]["Hips"] @ np.array([1.0, 0, 0])
        for n, w in (("Neck", 0.35), ("Neck1", 0.65), ("Head", 1.0)):
            if n in W:  # eyes up
                W[n] = P.axis(side, -q["head"] * w) @ W[n]
        mv = (clip.at(t)[1] - clip.at(q["t"])[1]) * [1, 1, 0] * (m.leg / clip.leg)
        root = np.array([0, 0, root[2]]) + mv * q.get("run", 1.0)
        for n, z in m.basis(W).items():
            z = restq[n].slerp(z, u) if u < 1 else z
            if n in prev and prev[n].dot(z) < 0:
                z.negate()
            prev[n] = z.copy()
            bones[n].rotation_quaternion = z
            bones[n].keyframe_insert("rotation_quaternion", frame=f)
        rest0 = np.array([0, 0, m.head["Hips"][2]])
        r = rest0 * (1 - u) + root * u
        bones["Hips"].location = V(m.rest["Hips"].T @ (r - m.head["Hips"]))
        bones["Hips"].keyframe_insert("location", frame=f)
    m.rig.rotation_quaternion = Quaternion((0, 0, 1), turn)
    m.rig.location = (*q["at"], 0)
    get = lambda n: next(o for o in m.col.objects if o.name.startswith(n))
    # head looks at the ball: turned at the end with the neck
    body = get("collide")
    c = body.modifiers.new("col", "COLLISION")
    _ = c
    body.collision.thickness_outer = 0.004
    body.collision.thickness_inner = 0.02
    body.collision.cloth_friction = 6
    sc.gravity = (0, 0, -9.81)
    sc.render.fps = 60
    sc.frame_start, sc.frame_end = 1, end + hold
    for n in (os.environ.get("ONLY") or "shorts shirt").split() if not os.environ.get("FAST") else ():
        o = get(n)
        cl = o.modifiers.new("cloth", "CLOTH")
        s = cl.settings
        s.quality, s.mass, s.air_damping = 7, 0.16, 1.2
        s.tension_stiffness = s.compression_stiffness = 18
        s.shear_stiffness = 6
        s.bending_stiffness = 0.06 if n == "shirt" else 0.12
        s.tension_damping = s.compression_damping = s.shear_damping = 8
        s.vertex_group_mass = "pin"
        s.pin_stiffness = 1
        cs = cl.collision_settings
        cs.collision_quality, cs.distance_min = 3, 0.004
        cs.use_self_collision, cs.self_distance_min, cs.self_friction = False, 0.003, 4
        cs.damping, cs.impulse_clamp = 0.6, 0.3
        if n == "shorts":  # the shirt lies over them
            o.modifiers.new("col", "COLLISION")
            o.collision.thickness_outer, o.collision.thickness_inner, o.collision.cloth_friction = 0.003, 0.01, 4
        cl.point_cache.frame_start, cl.point_cache.frame_end = 1, end + hold
    for f in range(1, end + 1) if not os.environ.get("FAST") else ():
        sc.frame_set(f)
        if os.environ.get("DEBUG"):
            o = get("shorts")
            z = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            c = np.array([v.co[:] for v in z.vertices])
            e = np.array([x.vertices[:] for x in z.edges])
            n = np.linalg.norm(c[e[:, 0]] - c[e[:, 1]], axis=1)
            print(k, "f", f, round(float(n.max()), 3), round(float(np.median(n)), 4), c[e[n.argmax(), 0]].round(2), flush=True)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in [x for x in m.col.objects if x.type == "MESH"]:
        kb = o.data.shape_keys.key_blocks if o.data.shape_keys else None
        if kb:
            for e, w in q["face"].items():
                if e in kb:
                    kb[e].value = w
    sc.frame_set(end)
    for o in [x for x in m.col.objects if x.type == "MESH"]:
        if o.name.startswith("collide"):
            continue
        for md in o.modifiers:
            if md.type in ("SUBSURF", "SOLIDIFY"):
                md.show_viewport = False
        dg.update()
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
        n = bpy.data.objects.new(f"p{k}_{o.name}", me)
        n.matrix_world = o.matrix_world
        sc.collection.objects.link(n)
        cloth = o.name.startswith(("shirt", "shorts"))
        for md in o.modifiers:
            if md.type == "SOLIDIFY":
                z = n.modifiers.new("thick", "SOLIDIFY")
                z.thickness, z.offset = md.thickness, md.offset
        if cloth:
            z = n.modifiers.new("smooth", "SMOOTH")
            z.factor, z.iterations = 0.5, 2
            z = n.modifiers.new("thick", "SOLIDIFY")
            z.thickness, z.offset = 0.0012, 1
        lv = max([md.render_levels for md in o.modifiers if md.type == "SUBSURF"] + [1 if cloth else 0])
        if lv:
            z = n.modifiers.new("sub", "SUBSURF")
            z.levels, z.render_levels = 0, lv
    for n in ("Head", "LeftFoot", "RightFoot", "RightToeBase", "LeftToeBase"):
        print(k, n, [round(x, 2) for x in m.rig.matrix_world @ bones[n].head])
    for o in sc.collection.objects:
        if o.name.startswith((f"p{k}_shirt", f"p{k}_shorts")):
            e = [(o.data.vertices[a].co - o.data.vertices[b].co).length for a, b in (x.vertices for x in o.data.edges)]
            print(k, o.name, "longest thread", round(max(e), 3), "of", round(float(np.median(e)), 4))
    keep = {o for o in sc.collection.objects if o.name.startswith(f"p{k}_")}
    bpy.data.libraries.write(f"{D}/posed_{k}.blend", keep, compress=True)


def node(nt, kind, **k):
    x = nt.nodes.new("ShaderNode" + kind)
    for a, v in k.items():
        setattr(x, a, v)
    return x


def turf():
    """A mown pitch: every blade is there near the camera."""
    rng = random.Random(4)
    mt = bpy.data.materials.new("blade")
    mt.use_nodes = True
    nt = mt.node_tree
    b = nt.nodes["Principled BSDF"]
    at = node(nt, "Attribute", attribute_name="tone")
    r = node(nt, "ValToRGB")
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (0.030, 0.085, 0.010, 1), (0.13, 0.24, 0.035, 1)
    e = r.color_ramp.elements.new(0.96)
    e.color = (0.30, 0.27, 0.10, 1)
    r.color_ramp.elements[1].position = 0.90
    nt.links.new(at.outputs["Fac"], r.inputs[0])
    ge = node(nt, "NewGeometry")
    sp = node(nt, "SeparateXYZ")
    nt.links.new(ge.outputs["Position"], sp.inputs[0])
    st = node(nt, "Math", operation="SINE")  # stripes of the mower
    ml = node(nt, "Math", operation="MULTIPLY")
    ml.inputs[1].default_value = math.pi / 5.5
    nt.links.new(sp.outputs[1], ml.inputs[0])
    nt.links.new(ml.outputs[0], st.inputs[0])
    mr = node(nt, "MapRange")
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = -0.1, 0.1, 0.78, 1.18
    nt.links.new(st.outputs[0], mr.inputs[0])
    mx = node(nt, "Mix", data_type="RGBA", blend_type="MULTIPLY")
    mx.inputs[0].default_value = 1
    nt.links.new(r.outputs[0], mx.inputs[6])
    nt.links.new(mr.outputs[0], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.42
    tr = node(nt, "BsdfTranslucent")
    nt.links.new(mx.outputs[2], tr.inputs[0])
    ms = node(nt, "MixShader")
    ms.inputs[0].default_value = 0.38
    nt.links.new(b.outputs[0], ms.inputs[1])
    nt.links.new(tr.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], nt.nodes["Material Output"].inputs[0])
    tiles = []
    for v in range(3):
        n = 26000
        g = np.random.default_rng(v)
        x, y = g.uniform(-0.5, 0.5, n), g.uniform(-0.5, 0.5, n)
        h = g.uniform(0.024, 0.044, n) * (1 + 0.25 * np.sin(x * 9 + v) * np.sin(y * 11))
        a, w = g.uniform(0, 2 * np.pi, n), g.uniform(0.0009, 0.0017, n)
        ln, la = g.uniform(0.05, 0.75, n), g.uniform(0, 2 * np.pi, n)
        co = np.zeros((n, 5, 3))
        sx, sy = np.cos(a) * w, np.sin(a) * w
        lx, ly = np.cos(la) * ln * h, np.sin(la) * ln * h
        for j, (s, t, q) in enumerate(((-1, 0, 0), (1, 0, 0), (0.8, 0.55, 0.3), (-0.8, 0.55, 0.3), (0, 1, 1))):
            co[:, j] = np.stack([x + s * sx + lx * q, y + s * sy + ly * q, h * t * (1 - 0.25 * ln * q)], -1)
        base = np.arange(n)[:, None] * 5
        me = bpy.data.meshes.new(f"turf{v}")
        q4 = (base + [0, 1, 2, 3]).reshape(-1)
        q3 = (base + [3, 2, 4]).reshape(-1)
        me.vertices.add(n * 5)
        me.vertices.foreach_set("co", co.reshape(-1))
        me.loops.add(n * 7)
        me.loops.foreach_set("vertex_index", np.concatenate([q4, q3]))
        me.polygons.add(n * 2)
        me.polygons.foreach_set("loop_start", np.concatenate([np.arange(n) * 4, n * 4 + np.arange(n) * 3]))
        me.polygons.foreach_set("use_smooth", [True] * (2 * n))
        me.update()
        me.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", np.repeat(g.random(n), 5).astype("f"))
        me.materials.append(mt)
        tiles.append(me)
    for i in range(-9, 10):
        for j in range(-6, 26):
            y = j * 0.99
            if abs(i * 0.99) > 2.2 + (y + 6) * 0.36:
                continue
            o = bpy.data.objects.new("turf", rng.choice(tiles))
            o.location = (i * 0.99, y, 0)
            o.rotation_euler = (0, 0, rng.randrange(4) * math.pi / 2)
            sc.collection.objects.link(o)
    # the ground under it, and far away
    me = bpy.data.meshes.new("ground")
    me.from_pydata([(-90, -12, 0), (90, -12, 0), (90, 130, 0), (-90, 130, 0)], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    nt = gm.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    ge = node(nt, "NewGeometry")
    sp = node(nt, "SeparateXYZ")
    nt.links.new(ge.outputs["Position"], sp.inputs[0])
    nz = node(nt, "TexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 30, 8
    nt.links.new(ge.outputs["Position"], nz.inputs["Vector"])
    near = node(nt, "ValToRGB")
    near.color_ramp.elements[0].color, near.color_ramp.elements[1].color = (0.030, 0.022, 0.010, 1), (0.045, 0.075, 0.015, 1)
    nt.links.new(nz.outputs[0], near.inputs[0])
    ml = node(nt, "Math", operation="MULTIPLY")
    ml.inputs[1].default_value = math.pi / 5.5
    st = node(nt, "Math", operation="SINE")
    nt.links.new(sp.outputs[1], ml.inputs[0])
    nt.links.new(ml.outputs[0], st.inputs[0])
    mr = node(nt, "ValToRGB")
    mr.color_ramp.elements[0].position, mr.color_ramp.elements[1].position = 0.45, 0.55
    mr.color_ramp.elements[0].color, mr.color_ramp.elements[1].color = (0.040, 0.095, 0.014, 1), (0.062, 0.135, 0.022, 1)
    ad = node(nt, "MapRange")
    ad.inputs[1].default_value, ad.inputs[2].default_value = -1, 1
    nt.links.new(st.outputs[0], ad.inputs[0])
    nt.links.new(ad.outputs[0], mr.inputs[0])
    far = node(nt, "MapRange")
    far.inputs[1].default_value, far.inputs[2].default_value = 22, 25
    nt.links.new(sp.outputs[1], far.inputs[0])
    mx = node(nt, "Mix", data_type="RGBA")
    nt.links.new(far.outputs[0], mx.inputs[0])
    nt.links.new(near.outputs[0], mx.inputs[6])
    nt.links.new(mr.outputs[0], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    me.materials.append(gm)
    sc.collection.objects.link(bpy.data.objects.new("ground", me))


def clods():
    """Grass and earth thrown up by the boots."""
    g = random.Random(11)
    mt = bpy.data.materials.new("earth")
    mt.use_nodes = True
    mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.035, 0.022, 0.011, 1)
    mt.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    bl = bpy.data.materials["blade"]
    bm, bb = bmesh.new(), bmesh.new()
    tone = []
    bx, by, _ = BALL
    for i in range(170):
        t = g.random() ** 1.6
        a = g.gauss(-1.4, 0.75)
        p = V((bx + 0.10 + math.cos(a) * t * 0.55 + g.gauss(0, 0.05), by + 0.06 + math.sin(a) * t * 0.45, 0.02 + g.random() ** 1.8 * 0.36 * (0.3 + t)))
        M = Matrix.Translation(p) @ Matrix.Rotation(g.random() * 6, 4, V((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized())
        if i % 5 < 2:
            r = 0.0016 + 0.0055 * g.random() ** 3
            v = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=M @ Matrix.Diagonal((1, g.uniform(0.5, 1), g.uniform(0.5, 1), 1)))
            for x in v["verts"]:
                x.co += V((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))) * r * 0.14
        else:
            h, w = g.uniform(0.010, 0.026), g.uniform(0.0008, 0.0015)
            vs = [bb.verts.new(M @ V(c)) for c in ((-w, 0, 0), (w, 0, 0), (w * 0.8, h * 0.2, h * 0.6), (0, h * 0.5, h), (-w * 0.8, h * 0.2, h * 0.6))]
            bb.faces.new(vs)
            tone += [g.random()] * 5
    for n, b, m in (("clods", bm, mt), ("bits", bb, bl)):
        me = bpy.data.meshes.new(n)
        b.to_mesh(me)
        me.materials.append(m)
        if n == "bits":
            me.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", tone)
        sc.collection.objects.link(bpy.data.objects.new(n, me))


def shot(out, scale, samples, border):
    for k in PLAY:
        if os.path.exists(f"{D}/posed_{k}.blend"):
            with bpy.data.libraries.load(f"{D}/posed_{k}.blend") as (s, d):
                d.objects = s.objects
            for o in d.objects:
                sc.collection.objects.link(o)
                if o.name.startswith((f"p{k}_shirt", f"p{k}_shorts")):  # welded knots: a true subdivision eats the memory
                    for md in o.modifiers:
                        if md.type == "SUBSURF":
                            md.subdivision_type = "SIMPLE"
                    z = o.modifiers.new("soft", "SMOOTH")
                    z.factor, z.iterations = 0.5, 3
    turf()
    clods()
    with bpy.data.libraries.load(f"{PH}football/football.blend") as (s, d):
        d.objects = s.objects
    for o in d.objects:
        if o and o.type == "MESH":
            sc.collection.objects.link(o)
            bpy.context.view_layer.update()
            c = np.array([v.co[:] for v in o.data.vertices])
            mid, r = (c.min(0) + c.max(0)) / 2, (c.max(0) - c.min(0)).max() / 2
            o.parent = None
            o.matrix_world = Matrix.Translation(BALL) @ Matrix.Rotation(0.9, 4, V((0.4, 1, 0.2)).normalized()) @ Matrix.Scale(0.11 / r, 4) @ Matrix.Translation(-V(mid))
            for mt in o.data.materials:  # a match ball, not a museum piece
                nt = mt.node_tree
                b = nt.nodes["Principled BSDF"]
                src = b.inputs["Base Color"].links[0].from_socket
                hs = node(nt, "HueSaturation")
                hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = 0.25, CAM.get("ball", 1.7)
                nt.links.new(src, hs.inputs["Color"])
                nt.links.new(hs.outputs[0], b.inputs["Base Color"])
            for md in list(o.modifiers):
                if md.type != "SUBSURF":
                    o.modifiers.remove(md)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    e = node(nt, "TexEnvironment")
    e.image = bpy.data.images.load(PH + "stadium_01.hdr")
    mp, tc = node(nt, "Mapping"), node(nt, "TexCoord")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(CAM.get("sky", 0)))
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    nt.links.new(mp.outputs[0], e.inputs[0])
    nt.links.new(e.outputs[0], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = CAM.get("amb", 0.8)
    s = bpy.data.lights.new("sun", "SUN")
    s.energy, s.angle, s.color = CAM.get("sun", 4.2), math.radians(0.8), (1, 0.90, 0.76)
    o = bpy.data.objects.new("sun", s)
    o.rotation_euler = V(CAM.get("sund", (-0.75, -0.45, -0.62))).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(o)
    for at, to, e, z, col in CAM.get("rims", (((3.6, 4.5, 4.2), (0, 0, 1.0), 900, 1.2, (1, 0.93, 0.82)), ((-4.2, 3.6, 3.8), (0, 0, 1.0), 600, 1.2, (0.82, 0.90, 1)))):
        a = bpy.data.lights.new("rim", "AREA")
        a.energy, a.size, a.color = e, z, col
        o = bpy.data.objects.new("rim", a)
        o.location = at
        o.rotation_euler = (V(to) - V(at)).to_track_quat("-Z", "Y").to_euler()
        o.visible_camera = False
        sc.collection.objects.link(o)
    c = bpy.data.cameras.new("c")
    c.lens, c.sensor_width = CAM["lens"], 36
    c.dof.use_dof, c.dof.aperture_fstop = True, CAM["f"]
    o = bpy.data.objects.new("c", c)
    o.location = CAM["at"]
    d = V(CAM["to"]) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    o.rotation_euler.rotate_axis("Z", CAM.get("roll", 0.0))
    c.dof.focus_distance = (V(CAM["focus"]) - o.location).dot(d.normalized())
    sc.collection.objects.link(o)
    sc.camera = o
    sc.render.engine = "CYCLES"
    y = sc.cycles
    y.samples, y.use_denoising, y.denoiser = samples, True, "OPENIMAGEDENOISE"
    y.use_adaptive_sampling, y.adaptive_threshold = True, 0.012
    y.max_bounces, y.transparent_max_bounces, y.sample_clamp_indirect = 6, 12, 8
    y.caustics_reflective = y.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 2400, 3000, scale
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = CAM.get("exp", 0.0)
    if border:
        r = sc.render
        r.use_border, r.use_crop_to_border = True, True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = border
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "16"
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


CAM = globals().get("CAM") or {"at": (0.10, -6.6, 0.30), "to": (-0.10, 0.0, 0.86), "focus": (0.0, -0.1, 1.2), "lens": 90, "f": 2.2, "sky": 180, "amb": 0.55, "sun": 7.5}
if A[0] == "pose":
    pose(int(A[2]))
else:
    shot(A[2], int(A[3]), int(A[4]), [float(x) for x in A[5].split(",")] if len(A) > 5 else None)
