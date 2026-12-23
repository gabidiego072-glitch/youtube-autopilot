"""The film3d cast (Dec 22): sculpted, vinyl-smooth cartoon people with real eyes (iris, cornea, lids), brows and a
mouth that changes shape, clothes with folds and seams, bendy limbs driven by IK. Built from code; ours.

Person(cfg).pose(bake, frame, P) sets the whole body for one frame. P (a dict):
  root (x, y, z), yaw (0 looks at -Y, the camera), crouch (m), lean/roll/twist (deg, forward/side/turn of the back)
  head (pitch down, yaw left, roll) deg, hands {"L": (point, pole)} world points or None (hangs), feet {"L": (point,
  pitch deg)}, look (x, y) -1..1, lid 0 open..1 closed, brow (raise, tilt), mouth {shape: weight}
"""

from __future__ import annotations

import math

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

from film3d.lib import kit as K

V = Vector

KID = dict(name="kid", hip=0.45, neck=0.775, headc=1.0, R=0.225, sh=(0.115, 0.725), arm=(0.165, 0.15), legx=0.068, leg=(0.205, 0.205),
           skin="#eeb18d", hair="#4a2a18", top="#f0642d", trousers="#33507e", shoes="#f4f1ea", sole="#e2493b", iris="#5b3416",
           limb=(0.052, 0.045), legr=(0.062, 0.05), belly=(0.125, 0.1), hood=True, hand=1.0, hairstyle="kid")
DAD = dict(name="dad", hip=0.86, neck=1.40, headc=1.625, R=0.205, sh=(0.2, 1.325), arm=(0.285, 0.26), legx=0.1, leg=(0.405, 0.405),
           skin="#e5a37e", hair="#3a2114", top="#2f7a70", trousers="#6d5a48", shoes="#8a4b32", sole="#3a2a22", iris="#4a3a1c",
           limb=(0.07, 0.055), legr=(0.09, 0.066), belly=(0.2, 0.15), hood=False, hand=1.35, hairstyle="dad")  # fmt: skip

SIDES = (("L", 1), ("R", -1))  # her/his left is +x when facing -y


def skin_mat(name, colour, R):
    m = K.mat(name, colour, 0.42, sss=0.22, coat=0.06)
    nt = m.node_tree
    if nt.nodes.get("blush"):
        return m
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    base = (*K.lin(colour), 1)
    cur = None
    for i, (c, r, f) in enumerate([((0.62 * R, -0.78 * R, -0.24 * R), 0.42 * R, 0.55), ((-0.62 * R, -0.78 * R, -0.24 * R), 0.42 * R, 0.55),
                                   ((0, -1.12 * R, -0.12 * R), 0.22 * R, 0.4)]):  # cheeks and nose tip
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DISTANCE"
        d.inputs[1].default_value = c
        nt.links.new(tc.outputs["Object"], d.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = r, 0.0
        mr.inputs["To Max"].default_value = f
        nt.links.new(d.outputs["Value"], mr.inputs["Value"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
        if cur:
            nt.links.new(cur, mx.inputs["A"])
        else:
            mx.inputs["A"].default_value = base
        mx.inputs["B"].default_value = (*K.lin("#e8604f"), 1)
        cur = mx.outputs["Result"]
    nt.links.new(cur, b.inputs["Base Color"])
    b.name = "Principled BSDF"
    tc.name = "blush"
    return m


def eye_mat(name, iris):
    """White, iris with fibres and a dark ring, pupil; a wet clear coat on top. The eye looks along its local -Y."""
    m = K.mat(name, "#ffffff", 0.18, coat=1.0)
    nt = m.node_tree
    if nt.nodes.get("eyetc"):
        return m
    b = nt.nodes["Principled BSDF"]
    b.inputs["Coat Roughness"].default_value = 0.02
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.name = "eyetc"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nrm = nt.nodes.new("ShaderNodeVectorMath")
    nrm.operation = "NORMALIZE"
    nt.links.new(tc.outputs["Object"], nrm.inputs[0])
    nt.links.new(nrm.outputs[0], sep.inputs[0])
    ac = nt.nodes.new("ShaderNodeMath")
    ac.operation = "MULTIPLY"
    ac.inputs[1].default_value = -1
    nt.links.new(sep.outputs["Y"], ac.inputs[0])
    an = nt.nodes.new("ShaderNodeMath")
    an.operation = "ARCCOSINE"
    nt.links.new(ac.outputs[0], an.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    c = K.lin(iris)
    light = tuple(min(1, x * 3.4 + 0.02) for x in c)
    stops = [(0.0, (0.004, 0.003, 0.003)), (0.30, (0.004, 0.003, 0.003)), (0.325, tuple(x * 0.7 for x in c)), (0.47, light), (0.59, c),
             (0.63, (0.012, 0.008, 0.006)), (0.665, (0.86, 0.83, 0.8)), (1.0, (0.86, 0.83, 0.8))]
    while len(e) < len(stops):
        e.new(0.5)
    for el, (p, col) in zip(e, stops):
        el.position, el.color = p, (*col, 1)
    nt.links.new(an.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    return m


def cloth_mat(name, colour, kind="knit"):
    m = K.mat(name, colour, 0.85, sheen=0.35)
    nt = m.node_tree
    if nt.nodes.get("weave"):
        return m
    b = nt.nodes["Principled BSDF"]
    b.inputs["Sheen Roughness"].default_value = 0.4
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.name = "weave"
    big, fine, bp1, bp2 = (nt.nodes.new(x) for x in ("ShaderNodeTexNoise", "ShaderNodeTexWave", "ShaderNodeBump", "ShaderNodeBump"))
    big.inputs["Scale"].default_value = 5.5
    big.inputs["Detail"].default_value = 2
    big.inputs["Distortion"].default_value = 0.6
    fine.inputs["Scale"].default_value = {"knit": 26, "rib": 9}.get(kind, 60)
    fine.bands_direction = "DIAGONAL" if kind == "denim" else "X"
    fine.inputs["Distortion"].default_value = 1.2
    for s in (big, fine):
        nt.links.new(tc.outputs["Generated"], s.inputs["Vector"])
    bp1.inputs["Strength"].default_value, bp1.inputs["Distance"].default_value = (0.0 if kind == "rib" else 0.5), 0.05
    bp2.inputs["Strength"].default_value, bp2.inputs["Distance"].default_value = 0.22, 0.004
    nt.links.new(big.outputs["Fac"], bp1.inputs["Height"])
    nt.links.new(fine.outputs["Fac"], bp2.inputs["Height"])
    nt.links.new(bp1.outputs["Normal"], bp2.inputs["Normal"])
    nt.links.new(bp2.outputs["Normal"], b.inputs["Normal"])
    # folds are a little darker, like real cloth
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (*[x * 0.62 for x in K.lin(colour)], 1)
    mx.inputs["B"].default_value = (*[min(1, x * 1.12) for x in K.lin(colour)], 1)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.35, 0.62
    nt.links.new(big.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


def hair_mat(name, colour):
    m = K.mat(name, colour, 0.52, sheen=0.25)
    nt = m.node_tree
    if nt.nodes.get("strands"):
        return m
    b = nt.nodes["Principled BSDF"]
    tc, mp, n, bp = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeBump"))
    tc.name = "strands"
    mp.inputs["Scale"].default_value = (34, 5, 5)
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = 1.6, 4, 0.8
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.35, 0.01
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    c = K.lin(colour)
    mx.inputs["A"].default_value = (*[x * 0.45 for x in c], 1)
    mx.inputs["B"].default_value = (*[min(1, x * 1.9) for x in c], 1)
    nt.links.new(n.outputs["Fac"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


# mouth shapes: upper(u), lower(u) heights (u -1..1), half width, share of teeth and tongue
def _smile(c, o):
    return lambda u: (c * u * u + o * (1 - u * u)), lambda u: (c * u * u - o * (1 - u * u))


MOUTHS = {  # name: (half width, corner lift, upper bulge, lower bulge, teeth, tongue) in units of the head radius
    "rest": (0.20, 0.035, 0.012, 0.012, 0.0, 0.0),
    "smile": (0.31, 0.12, 0.013, 0.013, 0.0, 0.0),
    "grin": (0.34, 0.135, -0.0, 0.10, 0.62, 0.0),
    "laugh": (0.33, 0.10, 0.03, 0.27, 0.28, 0.34),
    "o": (0.10, 0.0, 0.10, 0.12, 0.0, 0.25),
    "wow": (0.17, 0.0, 0.15, 0.22, 0.14, 0.3),
    "worry": (0.21, -0.06, 0.013, 0.013, 0.0, 0.0),
    "eek": (0.31, -0.02, 0.065, 0.065, 0.97, 0.0),
    "smirk": (0.24, 0.06, 0.013, 0.013, 0.0, 0.0),
}
ROWS, COLS = 12, 28


class Person:
    def __init__(self, cfg):
        self.c = c = cfg
        n, R = c["name"], c["R"]
        self.skin = skin_mat(n + "_skin", c["skin"], R)
        self.rest = self._joints_rest()
        self._armature()
        self._body()
        self._head()

    # -------------------------------------------------- skeleton
    def _joints_rest(self):
        c = self.c
        j = {"hips": V((0, 0, c["hip"])), "neck": V((0, 0, c["neck"])), "head": V((0, 0, c["headc"]))}
        j["waist"] = j["hips"].lerp(j["neck"], 0.45)
        for s, k in SIDES:
            j["sh" + s] = V((k * c["sh"][0], 0, c["sh"][1]))
            d = V((k * math.sin(math.radians(38)), 0, -math.cos(math.radians(38))))
            j["el" + s] = j["sh" + s] + d * c["arm"][0]
            j["wr" + s] = j["el" + s] + d * c["arm"][1]
            j["hp" + s] = V((k * c["legx"], 0, c["hip"]))
            j["kn" + s] = j["hp" + s] - V((0, 0, c["leg"][0]))
            j["an" + s] = j["kn" + s] - V((0, 0, c["leg"][1]))
        return j

    BONES = {"hips": ("hips", "waist"), "chest": ("waist", "neck"), "head": ("neck", "head"),
             **{f"{b}{s}": (f"{p}{s}", f"{q}{s}") for s in "LR" for b, p, q in (("ua", "sh", "el"), ("fa", "el", "wr"), ("th", "hp", "kn"), ("sn", "kn", "an"))}}  # fmt: skip

    def _armature(self):
        n = self.c["name"]
        arm = bpy.data.armatures.new(n + "_arm")
        self.arm = K.link(bpy.data.objects.new(n + "_arm", arm))
        bpy.context.view_layer.objects.active = self.arm
        bpy.ops.object.mode_set(mode="EDIT")
        for b, (p, q) in self.BONES.items():
            e = arm.edit_bones.new(b)
            e.head, e.tail = self.rest[p], self.rest[q]
            e.align_roll((0, -1, 0))
        for s, k in SIDES:
            for b, p in (("hand", "wr"), ("foot", "an")):
                e = arm.edit_bones.new(b + s)
                e.head = self.rest[p + s]
                e.tail = e.head + (V((k * 0.05, 0, -0.07)) if b == "hand" else V((0, -0.08, 0)))
                e.align_roll((0, -1, 0) if b == "hand" else (0, 0, 1))
        bpy.ops.object.mode_set(mode="OBJECT")
        self.arm.hide_render = True
        self.restm = {b.name: b.matrix_local.copy() for b in arm.bones}
        for pb in self.arm.pose.bones:
            pb.rotation_mode = "QUATERNION"

    def _bind(self, ob, bones, power=5.0):
        """Smooth weights from the distance to each bone's segment."""
        co = np.empty(len(ob.data.vertices) * 3)
        ob.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        W = []
        for b in bones:
            q = self.arm.data.bones[b]
            a, d = np.array(q.head_local), np.array(q.tail_local - q.head_local)
            t = np.clip((co - a) @ d / (d @ d), 0, 1)
            w = (np.linalg.norm(co - (a + t[:, None] * d), axis=1) + 0.012) ** -power
            if b[-1] in "LR" and len(b) <= 3:
                w[co[:, 0] * (1 if b[-1] == "L" else -1) < -0.02] = 0
                if b[:2] in ("ua", "fa"):  # the arms only move the sleeves, never the belly
                    d = np.linalg.norm(co - (a + t[:, None] * d), axis=1) / self.c["limb"][0]
                    w *= np.clip((1.55 - d) / 0.45, 0, 1) if b[:2] == "ua" else np.clip((1.9 - d) / 0.5, 0, 1)
                    inner = self.c["sh"][0] * 0.55
                    w *= np.clip((np.abs(co[:, 0]) - inner) / (self.c["sh"][0] * 0.55), 0, 1)
            W.append(w)
        W = np.array(W)
        W = np.round(W / W.sum(0), 2)
        for b, w in zip(bones, W):
            vg = ob.vertex_groups.new(name=b)
            for x in np.unique(w[w > 0.005]):
                vg.add(np.nonzero(w == x)[0].tolist(), float(x), "REPLACE")
        m = ob.modifiers.new("arm", "ARMATURE")
        m.object = self.arm
        m.use_deform_preserve_volume = True

    def _rigid(self, ob, bone):
        """Follows one bone; the object is modelled in the rest pose, in world space."""
        g = ob.vertex_groups.new(name=bone)
        if ob.type == "MESH":
            g.add(range(len(ob.data.vertices)), 1.0, "REPLACE")
        m = ob.modifiers.new("arm", "ARMATURE")
        m.object = self.arm

    # -------------------------------------------------- body
    def _body(self):
        c, j, n = self.c, self.rest, self.c["name"]
        bx, by = c["belly"]
        la, lb = c["limb"]
        top = cloth_mat(n + "_top", c["top"], "knit")
        rib = cloth_mat(n + "_rib", "#" + "".join(f"{int(int(c['top'][i:i + 2], 16) * 0.8):02x}" for i in (1, 3, 5)), "rib")
        tro = cloth_mat(n + "_tro", c["trousers"], "denim")
        z0, z1 = c["hip"], c["neck"]
        kid = c["hood"]
        parts = [("ball", (0, 0, z0 + (z1 - z0) * f), (bx * w, by * w2, (z1 - z0) * 0.3)) for f, w, w2 in ((0.12, 1.0, 1.08), (0.4, 1.02, 1.06), (0.7, 0.98, 0.95))]
        parts += [("caps", (-c["sh"][0] * 0.75, 0, c["sh"][1]), (c["sh"][0] * 0.75, 0, c["sh"][1]), la * 1.2, la * 1.2)]
        parts += [("caps", (0, 0, z1 - 0.03), (0, 0, z1 + 0.012), la * 1.15, la * 1.0)]
        for s, _k in SIDES:
            parts += [("caps", j["sh" + s], j["el" + s], la * 1.08, la), ("caps", j["el" + s], j["wr" + s].lerp(j["el" + s], 0.14), la, lb * 1.12)]
        if kid:  # the hood, resting on the back
            parts += [("ball", (0, by * 0.95, z1 - 0.02), (0.105, 0.055, 0.075)), ("ball", (0, by * 0.45, z1 + 0.012), (0.115, 0.075, 0.035)),
                      ("ball", (0.075, 0.0, z1 + 0.004), (0.045, 0.075, 0.03)), ("ball", (-0.075, 0.0, z1 + 0.004), (0.045, 0.075, 0.03))]
        arms = [f"{b}{s}" for s in "LR" for b in ("ua", "fa")]
        top_ob = K.clay(n + "_top", parts, top, voxel=0.0085 if kid else 0.012, smooth_it=7)
        self._bind(top_ob, ["hips", "chest", *arms])
        # ribbed hem and cuffs, a pocket, drawstrings / a shirt collar and buttons
        hem = K.tube(n + "_hem", [(bx * 0.95 * math.cos(a), by * 1.0 * math.sin(a), z0 - 0.026) for a in [i * math.pi / 6 for i in range(12)]], 0.02 if kid else 0.024, rib, cyclic=True)
        hem = self._tomesh(hem)
        self._bind(hem, ["hips", "chest"])
        for s, _k in SIDES:
            d = (j["wr" + s] - j["el" + s]).normalized()
            a = j["wr" + s] - d * 0.028
            cuff = K.clay(n + "_cuff" + s, [("caps", a, a + d * 0.018, lb * 1.17, lb * 1.12)], rib, voxel=0.006, smooth_it=3)
            self._rigid(cuff, "fa" + s)
        if kid:
            pk = K.sheet(n + "_pocket", lambda u, v: (lambda x, z: (x, -by * 1.105 * math.sqrt(max(0.05, 1 - (x / (bx * 1.12)) ** 2)) - 0.004, z))((u - 0.5) * 0.15 * (1.0 - 0.32 * v), z0 + 0.03 + 0.085 * v), 10, 6, rib, thick=0.012, sub=2)
            self._apply(pk)
            self._bind(pk, ["hips", "chest"])
            for k in (-1, 1):
                st = K.tube(n + "_string", [(k * 0.035, -by * 0.72, z1 - 0.01), (k * 0.04, -by * 1.1, z1 - 0.05), (k * 0.042, -by * 1.18, z1 - 0.115)], 0.0055, K.mat("string", "#fff3df", 0.8))
                st = self._tomesh(st)
                self._rigid(st, "chest")
        else:
            shirt = K.mat(n + "_shirt", "#f3ede0", 0.8, bump=(60, 0.1))
            for k in (-1, 1):
                col = K.clay(n + "_collar", [("ball", (k * 0.048, -0.062, z1 + 0.002), (0.05, 0.014, 0.026), (0.5, 0, k * 0.55))], shirt, voxel=0.004, smooth_it=2)
                self._rigid(col, "chest")
            for i in range(4):
                bt = K.ball(n + "_btn", (0.012, 0.007, 0.012), (0, 0, 0), K.mat("btn", "#d9b27a", 0.35, coat=0.5))
                z = z0 + 0.05 + i * 0.105
                bt.data.transform(Matrix.Translation((0, -by * (1.09 - 0.05 * i), z)) @ Matrix.Diagonal((0.012, 0.007, 0.012, 1)))
                bt.scale = (1, 1, 1)
                self._bind(bt, ["hips", "chest"])
        # trousers
        ra, rb = c["legr"]
        # the seat and each leg are separate pieces, so sitting down makes a crease at the hip and never a stretched web
        vx = 0.0085 if kid else 0.012
        seat = K.clay(n + "_seat", [("ball", (0, 0, z0 - 0.015), (bx * 0.93, by * 0.98, 0.085 if kid else 0.125))], tro, voxel=vx, smooth_it=3)
        self._rigid(seat, "hips")
        for s, _k in SIDES:
            if c.get("barefoot"):  # shorts and bare legs
                k0, a0 = j["kn" + s] - V((0, 0, 0.022)), j["an" + s] + V((0, 0, 0.02))
                km = k0.lerp(a0, 0.45)
                up = K.clay(n + "_shin" + s, [("caps", k0, km, 0.037, 0.037)], self.skin2(), voxel=0.006, smooth_it=3)
                low = K.clay(n + "_calf" + s, [("caps", km + V((0, 0, 0.012)), a0, 0.037, 0.030)], self.skin2(), voxel=0.006, smooth_it=3)
                self._rigid(up, "sn" + s)
                self._rigid(low, "sn" + s)
                self.calf = {**getattr(self, "calf", {}), s: low}
            parts = [("caps", j["hp" + s], j["kn" + s], ra, rb * 1.12), ("ball", j["kn" + s], (rb * 1.24, rb * 1.24, 0.02))] if c.get("barefoot") else [("caps", j["hp" + s], j["kn" + s], ra, rb * 1.05), ("caps", j["kn" + s], j["an" + s] + V((0, 0, 0.055)), rb * 1.05, rb * 1.02),
                     ("ball", j["an" + s] + V((0, 0, 0.05)), (rb * 1.13, rb * 1.13, 0.022))]  # fmt: skip
            leg = K.clay(n + "_leg" + s, parts, tro, voxel=vx, smooth_it=5)
            self._bind(leg, ["th" + s, "sn" + s])
        # shoes: sole, upper, toe cap, laces
        up, sole = K.mat(n + "_shoe", c["shoes"], 0.5, coat=0.15, bump=(90, 0.08)), K.mat(n + "_sole", c["sole"], 0.55)
        q = 1.0 if kid else 1.32
        self.foot = {}
        for s, k in SIDES if c.get("barefoot") else ():  # bare feet: heel, instep and five round toes
            a = j["an" + s]
            x, zb = a.x, a.z - 0.04
            P = [("caps", (x, 0.012, zb + 0.075), (x, 0.014, zb + 0.035), 0.030, 0.034), ("ball", (x, 0.020, zb + 0.024), (0.034, 0.036, 0.024)),
                 ("caps", (x, 0.0, zb + 0.034), (x, -0.058, zb + 0.020), 0.030, 0.021), ("ball", (x, -0.062, zb + 0.017), (0.043, 0.030, 0.017))]  # fmt: skip
            for i, (dx, dy, tr) in enumerate(((-0.030, -0.100, 0.0155), (-0.0085, -0.102, 0.0115), (0.009, -0.097, 0.0108), (0.0245, -0.090, 0.0100), (0.038, -0.079, 0.0094))):
                P.append(("caps", (x + k * dx * 0.8, -0.066, zb + 0.016), (x + k * dx, dy, zb + tr), tr * 0.95, tr))
            ft = K.clay(n + "_bare" + s, P, self.skin2(), voxel=0.0036, smooth_it=4)
            self._rigid(ft, "foot" + s)
            self.foot[s] = ft
        for s, _k in () if c.get("barefoot") else SIDES:
            a = j["an" + s]
            x, zb = a.x, a.z - 0.04
            sh = K.clay(n + "_shoe" + s, [("ball", (x, -0.052 * q, zb + 0.036 * q), (0.05 * q, 0.062 * q, 0.034 * q)), ("ball", (x, 0.01, zb + 0.045 * q), (0.045 * q, 0.056 * q, 0.044 * q)),
                                          ("caps", (x, 0.008, zb + 0.05 * q), (x, 0.012, zb + 0.082 * q), 0.04 * q, 0.04 * q)], up, voxel=0.006 * q, smooth_it=5)
            so = K.clay(n + "_sole" + s, [("ball", (x, -0.05 * q, zb + 0.012 * q), (0.055 * q, 0.068 * q, 0.014 * q)), ("ball", (x, 0.012, zb + 0.012 * q), (0.05 * q, 0.062 * q, 0.014 * q))], sole, voxel=0.005 * q, smooth_it=3)
            for ob in (sh, so):
                self._rigid(ob, "foot" + s)
            if kid:
                for i in range(3):
                    lc = K.tube(n + "_lace", [(x - 0.024, -0.022 - 0.021 * i, zb + 0.071 - 0.007 * i), (x, -0.026 - 0.021 * i, zb + 0.083 - 0.008 * i), (x + 0.024, -0.022 - 0.021 * i, zb + 0.071 - 0.007 * i)], 0.0052, sole)
                    lc = self._tomesh(lc)
                    self._rigid(lc, "foot" + s)
        self._hands()

    def _tomesh(self, ob):
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        name, col = ob.name, ob.data
        new = bpy.data.objects.new(name, me)
        # keep the python reference: swap by linking the mesh object into the same variable is impossible, so rename
        bpy.data.objects.remove(ob)
        _ = col
        K.link(new)
        K.smooth(me)
        self._last = new
        return new

    def _apply(self, ob):
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ob.modifiers.clear()
        ob.data = me

    def _hands(self):
        """Hand variants (only one is visible at a time): relaxed, open, grip, point."""
        c, n, q = self.c, self.c["name"], self.c["hand"] * 0.95
        self.hand = {}
        for s, k in SIDES:
            a = self.rest["wr" + s]
            y = self.arm.data.bones["hand" + s]
            M = Matrix.Translation(a) @ V((0, -1, 0)).rotation_difference((y.tail_local - y.head_local).normalized()).to_matrix().to_4x4()
            # local hand space: fingers along -Y, palm down (-Z)... thumb towards the body front
            for kind, curl in (("relax", 0.55), ("open", 0.08), ("grip", 1.35), ("point", 1.45)):
                P = [("ball", (0, -0.036 * q, 0), (0.034 * q, 0.036 * q, 0.02 * q)), ("caps", (0, 0.012 * q, 0), (0, -0.02 * q, 0), 0.021 * q, 0.025 * q)]
                for i, (fx, fl) in enumerate(((-0.024, 0.036), (-0.0075, 0.041), (0.009, 0.039), (0.0245, 0.031))):
                    cu = 0.05 if (kind == "point" and i == 0) else curl * (1 + 0.06 * i)
                    spread = fx * (0.55 if kind == "open" else 0.12)
                    p0 = V((fx * q, -0.06 * q, 0))
                    p1 = p0 + V((spread * q, -math.cos(cu * 0.75) * fl * 0.62 * q, -math.sin(cu * 0.75) * fl * 0.62 * q))
                    p2 = p1 + V((spread * q, -math.cos(cu * 1.75) * fl * 0.6 * q, -math.sin(cu * 1.75) * fl * 0.6 * q))
                    P += [("caps", p0, p1, 0.0108 * q, 0.0102 * q), ("caps", p1, p2, 0.0102 * q, 0.0094 * q)]
                t = 1 if kind == "open" else 0.55
                t0, t1 = V((-0.026 * q, -0.022 * q, -0.004 * q)), V((-(0.03 + 0.02 * t) * q, -0.045 * q, -0.014 * q))
                P += [("caps", t0, t1, 0.0125 * q, 0.0115 * q), ("caps", t1, t1 + V((-0.004 * t * q, -0.022 * q, -0.004 * q)), 0.0115 * q, 0.0105 * q)]
                ob = K.clay(f"{n}_hand{s}_{kind}", P, self.skin2(), voxel=0.0038 * q, smooth_it=5)
                if k < 0:
                    ob.data.transform(Matrix.Diagonal((-1, 1, 1, 1)))
                    ob.data.flip_normals()
                ob.data.transform(M)
                self._rigid(ob, "hand" + s)
                self.hand[(s, kind)] = ob

    def skin2(self):
        return K.mat(self.c["name"] + "_skin_hand", self.c["skin"], 0.45, sss=0.22)

    # -------------------------------------------------- head
    def _head(self):
        c, n, R = self.c, self.c["name"], self.c["R"]
        kid = c["hairstyle"] == "kid" or c.get("child", False)
        self.hroot = K.empty(n + "_head")
        self.hroot.rotation_mode = "QUATERNION"
        jaw = 0.0 if kid else 0.1
        parts = [("ball", (0, 0.05 * R, 0.16 * R), (0.95 * R, 0.96 * R, 0.86 * R)), ("ball", (0, -0.1 * R, -0.22 * R), (0.83 * R, 0.8 * R, (0.66 + jaw) * R)),
                 ("ball", (0.42 * R, -0.36 * R, -0.3 * R), (0.42 * R, 0.42 * R, 0.38 * R)), ("ball", (-0.42 * R, -0.36 * R, -0.3 * R), (0.42 * R, 0.42 * R, 0.38 * R)),
                 ("ball", (0, -0.5 * R, (-0.62 - jaw) * R), (0.3 * R, 0.3 * R, 0.2 * R)), ("caps", (0, 0.05 * R, -0.75 * R), (0, 0.06 * R, -1.2 * R), 0.36 * R, 0.34 * R)]
        head = K.clay(n + "_headm", parts, self.skin, voxel=0.035 * R, smooth_it=14, parent=self.hroot)
        nz = 0.0 if kid else 0.05
        K.clay(n + "_nose", [("ball", (0, -1.0 * R, -0.13 * R), ((0.125 + nz) * R, 0.16 * R, (0.115 + nz) * R)), *([] if kid else [("caps", (0, -0.86 * R, 0.16 * R), (0, -1.0 * R, -0.06 * R), 0.07 * R, 0.1 * R)])],
               self.skin, voxel=0.018 * R, smooth_it=4, parent=self.hroot)
        for _s, k in SIDES:
            K.clay(n + "_ear", [("ball", (k * 0.97 * R, 0.1 * R, -0.08 * R), (0.09 * R, 0.17 * R, 0.24 * R), (0, 0, k * 0.45)), *[("caps", (k * (1.03 + 0.02 * math.sin(a)) * R, (0.1 + 0.17 * math.sin(a) + 0.03) * R, (-0.08 + 0.22 * math.cos(a)) * R), (k * (1.03 + 0.02 * math.sin(a + 0.4)) * R, (0.1 + 0.17 * math.sin(a + 0.4) + 0.03) * R, (-0.08 + 0.22 * math.cos(a + 0.4)) * R), 0.036 * R, 0.036 * R) for a in [i * 0.4 - 0.5 for i in range(9)]]],
                   self.skin, voxel=0.018 * R, smooth_it=3, parent=self.hroot)
        # eyes: ball, lids, a catchlight that never moves with the gaze
        self.er = er = (0.27 if kid else 0.225) * R
        self.ex, ez, self.ey = 0.355 * R, (0.13 if kid else 0.16) * R, -(0.745 if kid else 0.76) * R
        em = eye_mat(n + "_eye", c["iris"])
        lidm = K.mat(n + "_lid", c["skin"], 0.45, sss=0.2)
        lash = K.mat(n + "_lash", c["hair"], 0.6)
        self.eyes, self.lids, self.lows, self.brows = {}, {}, {}, {}
        for s, k in SIDES:
            p = V((k * self.ex, self.ey, ez))
            e = K.ball(n + "_eye" + s, er, p, em, self.hroot, seg=48)
            e.rotation_mode = "XYZ"
            self.eyes[s] = e
            sock = K.empty(n + "_sock" + s, p, self.hroot)
            sock.rotation_euler = (0, 0, k * math.radians(10))
            for low in (False, True):
                me = bpy.data.meshes.new("lid")
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=er * (1.075 if not low else 1.055))
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1 if low else -1), clear_outer=True)
                bm.to_mesh(me)
                bm.free()
                K.smooth(me)
                me.materials.append(lidm)
                lid = K.link(bpy.data.objects.new(f"{n}_lid{s}{int(low)}", me), sock)
                so = lid.modifiers.new("so", "SOLIDIFY")
                so.thickness, so.offset = er * 0.09, -1
                (self.lows if low else self.lids)[s] = lid
                if not low:
                    pts = [(er * 1.10 * math.sin(a), -er * 1.10 * math.cos(a), 0) for a in [math.radians(d) for d in range(-78, 79, 13)]]
                    K.tube(n + "_lash", pts, er * (0.07 if kid else 0.055), lash, lid, radii=[0.25 + 0.75 * math.cos(math.radians(d)) ** 0.5 for d in range(-78, 79, 13)])
            K.ball(n + "_catch", er * 0.13, p + V((-0.32 * er, -0.98 * er, 0.40 * er)), K.glow("catch", "#fffaf0", 5.0), self.hroot, seg=12)
            K.ball(n + "_catch2", er * 0.06, p + V((0.26 * er, -1.0 * er, -0.22 * er)), K.glow("catch2", "#fffaf0", 2.5), self.hroot, seg=10)
            br = K.empty(n + "_brow" + s, (k * self.ex, self.ey - 0.05 * R, ez + er * 1.42), self.hroot)
            pts = [(k * x * R, (0.055 + 0.28 * max(0, x) ** 1.6 + 0.02) * R, z * R) for x, z in ((-0.2, -0.02), (-0.08, 0.03), (0.08, 0.05), (0.27, -0.03))]
            K.tube(n + "_browt", pts, (0.052 if kid else 0.068) * R, hair_mat(n + "_hair", c["hair"]), br, radii=[0.85, 1.05, 0.95, 0.3])
            self.brows[s] = br
        self._mouth(head)
        (self._hair_kid if c["hairstyle"] == "kid" else self._hair_dad)(R)

    def _mouth(self, head):
        c, n, R = self.c, self.c["name"], self.c["R"]
        bm = bmesh.new()
        bm.from_mesh(head.data)
        tree = BVHTree.FromBMesh(bm)
        bm.free()
        zc = (-0.47 if c["hairstyle"] == "kid" or c.get("child") else -0.5) * R

        def verts(shape, lift):
            w, cor, up, lo, teeth, tong = MOUTHS[shape]
            out = []
            for r in range(ROWS + 1):
                # rows: 0-4 teeth, 4-8 dark, 8-12 tongue
                v = r / 4 * teeth if r <= 4 else teeth + (r - 4) / 4 * (1 - teeth - tong) if r <= 8 else 1 - tong + (r - 8) / 4 * tong
                for q in range(COLS + 1):
                    u = -1 + 2 * q / COLS
                    f = (1 - abs(u) ** 2.4) ** 0.6
                    uu = math.sin(u * math.pi / 2)
                    f = math.cos(u * math.pi / 2) ** 0.75
                    skew = 0.055 * uu if shape == "smirk" else 0
                    base = cor * uu * uu + skew
                    z0, z1 = base + up * f, base - lo * f
                    if tong and r >= 8:  # a rounded tongue
                        z0 -= 0
                    x, z = w * uu * R, zc + (z0 + (z1 - z0) * v) * R
                    hit = tree.ray_cast(V((x, -3 * R, z)), V((0, 1, 0)))
                    y = hit[0].y if hit[0] else -0.8 * R
                    out.append(V((x, y - lift, z)))
            return out

        lift = 0.012 * R
        w = COLS + 1
        base = verts("rest", lift)
        fs = [(r * w + q, r * w + q + 1, (r + 1) * w + q + 1, (r + 1) * w + q) for r in range(ROWS) for q in range(COLS)]
        me = bpy.data.meshes.new(n + "_mouth")
        me.from_pydata([tuple(v) for v in base], [], fs)
        for m in (K.mat("teeth", "#fbf6ea", 0.25, coat=0.6), K.mat("mouthin", "#4a0f14", 0.5), K.mat("tongue", "#e0605f", 0.4, coat=0.4)):
            me.materials.append(m)
        for i, p in enumerate(me.polygons):
            p.material_index = min(2, (i // COLS) // 4)
        K.smooth(me)
        ob = K.link(bpy.data.objects.new(n + "_mouth", me), self.hroot)
        ob.shape_key_add(name="Basis")
        self.mk = {}
        for s in MOUTHS:
            kb = ob.shape_key_add(name=s)
            for i, v in enumerate(verts(s, lift)):
                kb.data[i].co = v
            self.mk[s] = kb
        self.mouth = ob
        # lips: a soft rim around the mouth, following the same shapes
        lip = bpy.data.meshes.new(n + "_lip")
        ring = [q for q in range(w)] + [r * w + COLS for r in range(1, ROWS + 1)] + [ROWS * w + q for q in range(COLS - 1, -1, -1)] + [r * w for r in range(ROWS - 1, 0, -1)]
        lip.from_pydata([tuple(base[i]) for i in ring], [(i, (i + 1) % len(ring)) for i in range(len(ring))], [])
        lo = K.link(bpy.data.objects.new(n + "_lip", lip), self.hroot)
        lo.shape_key_add(name="Basis")
        self.lk = {}
        for s in MOUTHS:
            kb = lo.shape_key_add(name=s)
            vv = verts(s, lift * 0.7)
            for i, idx in enumerate(ring):
                kb.data[i].co = vv[idx]
            self.lk[s] = kb
        sk = lo.modifiers.new("skin", "SKIN")
        sk.use_smooth_shade = True
        for v in lo.data.skin_vertices[0].data:
            v.radius = (0.016 * R, 0.016 * R)
        lo.data.materials.append(K.mat(n + "_lipm", "#b5563f" if c["hairstyle"] == "kid" else "#a5553f", 0.45, sss=0.1))
        if c["hairstyle"] == "dad":
            self.lip_hidden = False

    def _hair_kid(self, R):
        """A messy mop: big sculpted locks swept up and to one side."""
        import random

        rng = random.Random(4)
        P = [("ball", (0, 0.1 * R, 0.24 * R), (1.0 * R, 0.98 * R, 0.9 * R))]
        cut = []
        for i in range(64):  # locks all over the scalp
            a = rng.uniform(0, 2 * math.pi)
            e = rng.uniform(0.18, 1.45)
            d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            if d.y < -0.5 and d.z < 0.62:
                continue
            p = V((0, 0.08 * R, 0.24 * R)) + V((d.x * 0.93 * R, d.y * 0.92 * R, d.z * 0.86 * R))
            sw = V((0.45, -0.1, 0.55)) + V((rng.uniform(-0.3, 0.3), rng.uniform(-0.25, 0.35), rng.uniform(-0.1, 0.25)))
            tip = p + (d * 0.55 + sw.normalized() * 0.75).normalized() * R * rng.uniform(0.24, 0.4)
            P += [("caps", p, tip, 0.155 * R, 0.022 * R)]
        for i in range(9):  # the fringe, falling over the forehead
            x = -0.72 + i * 0.18
            p = V((x * 0.95 * R, -0.55 * R - 0.24 * R * math.cos(x * 1.5), 0.86 * R - 0.25 * abs(x) * R))
            m = p + V((0.07 * R, -0.12 * R, -0.09 * R))
            tip = m + V((0.14 * R, 0.0, (-0.2 - 0.09 * (i % 3)) * R))
            P += [("caps", p, m, 0.13 * R, 0.1 * R), ("caps", m, tip, 0.1 * R, 0.015 * R)]
        for k in (-1, 1):
            P += [("caps", (k * 0.93 * R, 0.0, 0.35 * R), (k * 0.98 * R, -0.1 * R, 0.02 * R), 0.12 * R, 0.03 * R)]
        _ = cut
        self._hairmesh(P, R, lambda v: v.y < -0.42 * R and v.z < 0.42 * R or v.z < -0.12 * R - 0.35 * max(0, v.y))

    def _hair_dad(self, R):
        """Swept-back hair, a moustache and round glasses."""
        P = [("ball", (0, 0.12 * R, 0.24 * R), (1.0 * R, 0.97 * R, 0.88 * R))]
        for i in range(8):  # combed from a parting on his right, up and across
            u = i / 7
            x = -0.5 + 1.22 * u
            p = V((x * 0.9 * R, -0.60 * R + 0.34 * x * x * R, (0.90 - 0.42 * x * x) * R))
            m = p + V((0.16 * R, -0.05 * R, (0.2 - 0.12 * u) * R))
            tip = m + V((0.26 * R, 0.52 * R, -0.12 * R * u))
            P += [("caps", p, m, 0.12 * R, 0.15 * R), ("caps", m, tip, 0.15 * R, 0.05 * R)]
        for k in (-1, 1):
            P += [("caps", (k * 0.95 * R, -0.02 * R, 0.35 * R), (k * 0.96 * R, -0.1 * R, -0.22 * R), 0.11 * R, 0.05 * R)]
        self._hairmesh(P, R, lambda v: v.y < -0.45 * R and v.z < 0.45 * R or v.z < -0.15 * R - 0.35 * max(0, v.y))
        n, hm = self.c["name"], hair_mat(self.c["name"] + "_hair", self.c["hair"])
        if self.c.get("stache", True):
            self._stache(n, hm, R)
        gm = K.mat("glasses", "#1d1a1c", 0.25, coat=0.8)
        ez = (0.13 if self.c.get("child") else 0.16) * R
        self._glasses(n, gm, ez, R)

    def _stache(self, n, hm, R):
        mp = []
        for k in (-1, 1):
            mp += [("caps", (k * 0.03 * R, -0.99 * R, -0.31 * R), (k * 0.22 * R, -0.97 * R, -0.33 * R), 0.075 * R, 0.085 * R), ("caps", (k * 0.22 * R, -0.97 * R, -0.33 * R), (k * 0.43 * R, -0.84 * R, -0.36 * R), 0.085 * R, 0.02 * R)]
        K.clay(n + "_moustache", mp, hm, voxel=0.02 * R, smooth_it=3, parent=self.hroot)

    def _glasses(self, n, gm, ez, R):
        for k in (-1, 1):
            K.tube(n + "_rim", [(k * self.ex + 0.335 * R * math.cos(a), -1.08 * R + 0.10 * R * abs(math.cos(a)) * (1 if math.cos(a) * k > 0 else 0), ez + 0.30 * R * math.sin(a)) for a in [i * math.pi / 8 for i in range(16)]], 0.026 * R, gm, self.hroot, cyclic=True)
            K.tube(n + "_temple", [(k * (self.ex + 0.33 * R), -1.0 * R, ez + 0.05 * R), (k * 0.9 * R, -0.82 * R, ez + 0.05 * R), (k * 1.02 * R, -0.3 * R, ez + 0.04 * R), (k * 1.03 * R, 0.1 * R, ez)], 0.022 * R, gm, self.hroot)
        K.tube(n + "_bridge", [(-0.07 * R, -1.08 * R, ez + 0.08 * R), (0, -1.1 * R, ez + 0.12 * R), (0.07 * R, -1.08 * R, ez + 0.08 * R)], 0.026 * R, gm, self.hroot)

    def _hairmesh(self, P, R, drop):
        n = self.c["name"]
        ob = K.clay(n + "_hairm", P, hair_mat(n + "_hair", self.c["hair"]), voxel=0.03 * R, smooth_it=2, parent=self.hroot)
        # below the hairline the cap is pushed inside the skull
        for v in ob.data.vertices:
            if drop(v.co) and v.co.length < 1.12 * R:
                v.co *= 0.72
        s = ob.modifiers.new("ss", "SUBSURF")
        s.levels = s.render_levels = 1

    # -------------------------------------------------- posing
    def _ik(self, a, b, l1, l2, pole):
        d = b - a
        L = K.clamp(d.length, abs(l1 - l2) + 1e-4, (l1 + l2) * 0.999)
        d = d.normalized() if d.length > 1e-6 else V((0, 0, -1))
        b = a + d * L
        ca = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
        p = pole - d * pole.dot(d)
        p = p.normalized() if p.length > 1e-6 else d.orthogonal().normalized()
        return a + d * (l1 * ca) + p * (l1 * math.sqrt(max(0, 1 - ca * ca))), b

    @staticmethod
    def _frame(a, b, ref):
        y = (b - a).normalized()
        z = ref - y * ref.dot(y)
        z = z.normalized() if z.length > 1e-5 else y.orthogonal().normalized()
        x = y.cross(z)
        M = Matrix((x, y, z)).transposed().to_4x4()
        M.translation = a
        return M

    def pose(self, B, f, P):
        c, r = self.c, self.rest
        yaw = math.radians(P.get("yaw", 0))
        Y = Matrix.Rotation(yaw, 4, "Z")
        root = V(P.get("root", (0, 0, 0)))
        cr = P.get("crouch", 0.0)
        hips = root + V((0, 0, c["hip"] - cr)) + Y @ V((P.get("sway", 0), P.get("push", 0), 0))
        lean, roll, tw = (math.radians(P.get(k, 0)) for k in ("lean", "roll", "twist"))
        H = Matrix.Translation(hips) @ Y @ Euler((lean * 0.35, roll * 0.3, tw * 0.3)).to_matrix().to_4x4()
        waist = H @ (r["waist"] - r["hips"])
        C = Matrix.Translation(waist) @ Y @ Euler((lean, roll, tw)).to_matrix().to_4x4()
        neck = C @ (r["neck"] - r["waist"])
        fwd = (Y.to_3x3() @ V((0, -1, 0))).normalized()
        cf = (C.to_3x3() @ V((0, -1, 0))).normalized()
        M = {"hips": self._frame(hips, waist, (H.to_3x3() @ V((0, -1, 0)))), "chest": self._frame(waist, neck, cf)}
        hp, hy, hr = (math.radians(x) for x in P.get("head", (0, 0, 0)))
        Hr = Y @ Euler((lean * 0.35 + hp, hr + roll * 0.3, tw * 0.6 + hy), "XYZ").to_matrix().to_4x4()
        hc = neck + Hr @ (r["head"] - r["neck"])
        M["head"] = self._frame(neck, hc, Hr.to_3x3() @ V((0, -1, 0)))
        B.put(self.hroot, "location", f, hc)
        B.put(self.hroot, "rotation_quaternion", f, self._cont("hq", Hr.to_quaternion()))
        self.headpos = hc
        for s, k in SIDES:
            sh = C @ (r["sh" + s] - r["waist"]) + V((0, 0, P.get("shrug", 0)))
            h = (P.get("hands") or {}).get(s)
            if h is None:
                sw = P.get("swing", {}).get(s, 0.0)
                h = (sh + Y.to_3x3() @ V((k * 0.07 * (c["arm"][0] / 0.165), -0.05 - sw, -(c["arm"][0] + c["arm"][1]) * (0.93 - 0.3 * abs(sw)))), None)
            tgt, pole = V(h[0]), h[1]
            pole = Y.to_3x3() @ V(pole) if pole is not None else Y.to_3x3() @ V((k * 0.5, 0.9, -0.3))
            el, wr = self._ik(sh, tgt, *c["arm"], pole)
            M["ua" + s], M["fa" + s] = self._frame(sh, el, -pole), self._frame(el, wr, -pole)
            hd = h[2] if len(h) > 2 and h[2] is not None else None
            fd = (wr - el).normalized()
            hv = (Y.to_3x3() @ V(hd)).normalized() if hd is not None else (fd * 0.85 + V((0, 0, -0.15))).normalized()
            palm = (Y.to_3x3() @ V(h[3])) if len(h) > 3 and h[3] is not None else (Y.to_3x3() @ V((-k * 0.9, 0, -0.35)))
            M["hand" + s] = self._handframe(wr, hv, palm)
            kind = (P.get("grip") or {}).get(s, "relax")
            for q in ("relax", "open", "grip", "point"):
                hide = q != kind
                ob = self.hand[(s, q)]
                B.put(ob, "hide_render", f, 1.0 if hide else 0.0)
                B.put(ob, "hide_viewport", f, 1.0 if hide else 0.0)
            if self.foot:
                for ob in (self.foot[s], self.calf[s]):  # inside a sock
                    B.put(ob, "hide_render", f, 1.0 if s in P.get("socked", ()) else 0.0)
            hj = H @ (r["hp" + s] - r["hips"])
            ft = (P.get("feet") or {}).get(s)
            if ft is None:
                ft = (root + Y @ V((k * c["legx"] * 1.15, 0, 0)), 0)
            ap, pitch = V(ft[0]), math.radians(ft[1])
            fy = Y.to_3x3() @ (Matrix.Rotation(math.radians(ft[2] if len(ft) > 2 else k * 9), 3, "Z") @ V((0, -1, 0)))
            side = fy.cross(V((0, 0, 1)))
            fd = Matrix.Rotation(-pitch, 3, side) @ fy  # pitch > 0: toes down
            ank = ap + V((0, 0, 0.04)) + (V((0, 0, 0.0)) - fd * 0.0)
            if pitch > 0:
                ank += V((0, 0, 0.09 * math.sin(pitch)))
            kn, an = self._ik(hj, ank, *c["leg"], fwd * 1.0 + (Y.to_3x3() @ V((k * P.get("knees", 0.12), 0, 0))) + V((0, 0, 0.25)))
            M["th" + s], M["sn" + s] = self._frame(hj, kn, fwd), self._frame(kn, an, fwd)
            M["foot" + s] = self._frame(an, an + fd, (V((0, 0, 1)) if abs(fd.z) < 0.9 else -fy))
        for b, m in M.items():
            basis = self.restm[b].inverted() @ m
            pb = self.arm.pose.bones[b]
            B.put(self.arm, f'pose.bones["{b}"].location', f, basis.to_translation())
            B.put(self.arm, f'pose.bones["{b}"].rotation_quaternion', f, self._cont(b, basis.to_quaternion()))
            _ = pb
        self._face(B, f, P)

    def _handframe(self, wr, d, palm):
        """The hand bone: +Y along the fingers; its rest roll points -Y (world), i.e. the back of the thumb side."""
        return self._frame(wr, wr + d, palm)

    def _cont(self, key, q):
        prev = getattr(self, "_q", None)
        if prev is None:
            prev = self._q = {}
        if key in prev and prev[key].dot(q) < 0:
            q = -q
        prev[key] = q.copy()
        return q

    def _face(self, B, f, P):
        lx, lz = P.get("look", (0, 0))
        lid = P.get("lid", 0.24)
        squint = P.get("squint", 0.0)
        wide = P.get("wide", 0.0)
        for s, k in SIDES:
            B.put(self.eyes[s], "rotation_euler", f, (math.radians(-lz * 22), 0, math.radians(lx * 30 + k * -2)))
            blink = lid[0 if s == "L" else 1] if isinstance(lid, tuple) else lid
            # 0: the lid rests above the eye; 1: shut (its edge meets the lower one)
            up = K.mix(-62 - 14 * wide, 14, K.clamp(blink))
            lo = K.mix(66 + 10 * wide, 14, K.clamp(max(squint, 0.35 * blink)))
            B.put(self.lids[s], "rotation_euler", f, (math.radians(up), 0, 0))
            B.put(self.lows[s], "rotation_euler", f, (math.radians(lo), 0, 0))
            br = P.get("brow", (0, 0))
            raise_, tilt = (br[0], br[1]) if not isinstance(br[0], tuple) else br[0 if s == "L" else 1]
            R = self.c["R"]
            B.put(self.brows[s], "location", f, (k * self.ex, self.ey - 0.05 * R, (0.13 * R + self.er * 1.42) + raise_ * 0.16 * R))
            B.put(self.brows[s], "rotation_euler", f, (0, math.radians(k * tilt * 22), 0))
        want = P.get("mouth", {"smile": 1})
        if isinstance(want, str):
            want = {want: 1}
        for sh in MOUTHS:
            w = want.get(sh, 0.0)
            B.put(self.mouth.data.shape_keys, f'key_blocks["{sh}"].value', f, w)
        for sh in MOUTHS:
            B.put(self.lk[sh].id_data, f'key_blocks["{sh}"].value', f, want.get(sh, 0.0))


# the father as a boy, for the old photograph
BOY = {**KID, "name": "boy", "hair": DAD["hair"], "skin": DAD["skin"], "iris": DAD["iris"], "top": DAD["top"], "trousers": "#7a5a3c", "hairstyle": "dad", "glasses": True, "stache": False, "child": True}
_ = Quaternion
