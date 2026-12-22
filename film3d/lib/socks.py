"""Sock people (Dec 22): knitted, ribbed, with real stitches, big eyes, a mouth and noodle arms. Built from code; ours.

Sock(cfg).pose(bake, frame, P): root, yaw (0 looks at -Y), bend / side (-1..1), squash (+ short and wide, - long and
thin), tilt/roll (deg, the whole body), look (x, y), lid 0..1, brow (raise, tilt), mouth {shape: weight},
hands {"L": world point or None}. A sock is about 1 unit tall in its own space; `size` scales it (0.2 = real)."""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from film3d.lib import kit as K
from film3d.lib import people

V = Vector
RINGS, SEG = 84, 56
TOP = 0.88
LEGN = 48  # rings of the leg; the rest turn the heel and run to the toe
MOUTH = {  # half width, corner lift, upper, lower (units of the sock)
    "smile": (0.085, 0.030, 0.004, 0.010),
    "laugh": (0.095, 0.022, 0.012, 0.085),
    "o": (0.040, 0.0, 0.040, 0.045),
    "sad": (0.065, -0.026, 0.006, 0.006),
    "grin": (0.115, 0.045, 0.000, 0.045),
}


def _mix(nt, a, b, fac):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    for k, v in (("A", a), ("B", b)):
        if isinstance(v, tuple):
            n.inputs[k].default_value = (*v, 1)
        else:
            nt.links.new(v, n.inputs[k])
    nt.links.new(fac, n.inputs["Factor"])
    return n.outputs["Result"]


def _math(nt, op, a, b=0.0, c=None):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def knit(name, base, pattern="plain", second="#ffffff", third=None, rows=52, cols=40, freq=9.0, trims=True):
    """Real stitches (little v's) from the (kv, ku) attributes: kv runs along the wool 0..1, ku around it 0..1."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = K.mat(name, base, 0.9, sheen=0.45)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Sheen Roughness"].default_value = 0.4

    def attr(n):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = n
        return a.outputs["Fac"]

    v, u = attr("kv"), attr("ku")
    # a stitch: two leaning strokes per column
    cu = _math(nt, "MULTIPLY", u, cols)
    saw = _math(nt, "PINGPONG", cu, 0.5)  # 0..0.5..0
    rv = _math(nt, "ADD", _math(nt, "MULTIPLY", v, rows), _math(nt, "MULTIPLY", saw, 1.5))
    yarn = _math(nt, "ABSOLUTE", _math(nt, "SINE", _math(nt, "MULTIPLY", rv, math.pi)))
    groove = _math(nt, "SMOOTH_MIN", _math(nt, "MULTIPLY", saw, 5.0), 1.0, 0.3)
    rim = _math(nt, "SMOOTH_MIN", _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 0.5, saw), 9.0), 1.0, 0.3)
    h = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _math(nt, "POWER", yarn, 0.6), groove), rim)
    A, B = K.lin(base), K.lin(second)
    col = A
    if pattern == "stripes":
        f = _math(nt, "GREATER_THAN", _math(nt, "FRACT", _math(nt, "MULTIPLY", v, freq)), 0.5)
        col = _mix(nt, A, B, f)
    elif pattern == "dots":
        r = _math(nt, "MULTIPLY", v, freq)
        odd = _math(nt, "MULTIPLY", _math(nt, "FLOOR", r), 0.5)
        x = _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "ADD", _math(nt, "MULTIPLY", u, 7), odd)), 0.5)
        y = _math(nt, "SUBTRACT", _math(nt, "FRACT", r), 0.5)
        d = _math(nt, "ADD", _math(nt, "MULTIPLY", x, x), _math(nt, "MULTIPLY", y, y))
        col = _mix(nt, A, B, _math(nt, "LESS_THAN", d, 0.075))
    elif pattern == "zig":
        z = _math(nt, "ADD", _math(nt, "MULTIPLY", v, freq), _math(nt, "PINGPONG", _math(nt, "MULTIPLY", u, 9), 0.5))
        col = _mix(nt, A, B, _math(nt, "GREATER_THAN", _math(nt, "FRACT", z), 0.6))
    elif pattern == "argyle":
        x = _math(nt, "PINGPONG", _math(nt, "MULTIPLY", u, 6), 0.5)
        y = _math(nt, "PINGPONG", _math(nt, "MULTIPLY", v, freq * 0.5), 0.5)
        col = _mix(nt, A, B, _math(nt, "GREATER_THAN", _math(nt, "ADD", x, y), 0.55))
    if trims:  # the ribbed cuff, the heel and the toe in the third colour
        t = attr("trim")
        col = _mix(nt, col, K.lin(third or second), _math(nt, "GREATER_THAN", t, 0.5))
    # the wool is darker between the stitches
    dark = nt.nodes.new("ShaderNodeMix")
    dark.data_type, dark.blend_type = "RGBA", "MULTIPLY"
    dark.inputs["Factor"].default_value = 1.0
    if isinstance(col, tuple):
        dark.inputs["A"].default_value = (*col, 1)
    else:
        nt.links.new(col, dark.inputs["A"])
    g = nt.nodes.new("ShaderNodeMapRange")
    g.inputs["To Min"].default_value = 0.42
    nt.links.new(h, g.inputs["Value"])
    nt.links.new(g.outputs["Result"], dark.inputs["B"])
    nt.links.new(dark.outputs["Result"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.0025
    nt.links.new(h, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def wool(ob, nu, nv, scale=1.0, trim=None):
    """Adds the knit attributes to a K.lathe (nu = profile points, nv = segments; the seam is a feature)."""
    me = ob.data
    kv, ku, tr = (me.attributes.new(n, "FLOAT", "POINT") for n in ("kv", "ku", "trim"))
    for i in range(len(me.vertices)):
        p, q = i % nu, i // nu
        kv.data[i].value = p / (nu - 1) * scale
        ku.data[i].value = abs(2 * q / nv - 1)
        tr.data[i].value = 1.0 if trim and trim(p / (nu - 1)) else 0.0


def _centre(i):
    """Rest centre line, its direction, and the radii (across, along) of ring i."""
    if i < LEGN:
        f = i / (LEGN - 1)
        z = TOP - (TOP - 0.20) * f
        r = 0.160 + 0.030 * (1 - f) ** 2 - 0.010 * math.sin(f * 3.1) + (0.016 if f < 0.2 else 0.0)
        return V((0, 0.0, z)), V((0, 0, -1)), r, r * 0.86
    f = (i - LEGN + 1) / (RINGS - LEGN)
    a = K.ss(f, 0.0, 0.42) * math.pi / 2
    y = -0.36 * max(0, f - 0.10) / 0.9
    z = 0.20 - 0.085 * math.sin(a)
    rx, ry = 0.160 + 0.012 * math.sin(f * math.pi), 0.138 - 0.022 * f
    if f > 0.62:  # the toe closes in a flat sewn seam, like a real sock
        g = (f - 0.62) / 0.38
        rx *= 1 - 0.42 * g**2.6
        ry *= max(0.012, math.sqrt(max(0.0, 1 - g**2.4)))
    return V((0, y, z)), V((0, -math.sin(a), -math.cos(a))), rx, ry


def _deform(p, bend, side, squash):
    """Bends the leg of the sock forward/sideways and squashes it, keeping its volume."""
    k = max(0.0, p.z - 0.2) / 0.68
    a, b = bend * 0.95 * k, side * 0.8 * k
    q = V(p)
    if k > 0:
        h = p.z - 0.2
        # an arc: integrate the direction along the height
        A, B = bend * 0.95 / 0.68, side * 0.8 / 0.68
        fy = -(1 - math.cos(A * h)) / A if abs(A) > 1e-4 else 0.0
        fx = (1 - math.cos(B * h)) / B if abs(B) > 1e-4 else 0.0
        fz = (math.sin(A * h) / A if abs(A) > 1e-4 else h) * (math.sin(B * h) / (B * h) if abs(B * h) > 1e-4 else 1)
        off = Euler((a, b, 0)).to_matrix() @ V((p.x, p.y, 0))
        q = V((fx, fy, 0.2 + fz)) + off
    w = 1 + 0.55 * squash
    return V((q.x * w, q.y * w, q.z * (1 - squash)))


class Sock:
    ex, ez, ey, er = 0.080, 0.625, -0.128, 0.084

    def __init__(self, name, base, pattern="plain", second="#fff4e0", third=None, size=0.2, lashes=False, iris="#3d2614", freq=9.0):
        self.name, self.size = name, size
        self.mat = knit(name + "_wool", base, pattern, second, third, freq=freq)
        self.arm_mat = K.mat(name + "_armw", third or base, 0.9, sheen=0.4, bump=(60, 0.3))
        self.root = K.empty(name)
        self.root.rotation_mode = "QUATERNION"
        self.root.scale = (size,) * 3
        self._body()
        self._face(iris, lashes)
        self._arms()
        self._q = {}

    # ------------------------------------------------ the wool
    def _rings(self, bend=0.0, side=0.0, squash=0.0):
        out = []
        # the inside of the cuff first, so it reads as a real sock
        for z, r in ((0.60, 0.120), (0.74, 0.135), (0.83, 0.160), (0.878, 0.183)):
            out.append([(V((r * math.cos(w), r * 0.86 * math.sin(w), z))) for w in self.ang])
        for i in range(RINGS):
            c, d, rx, ry = _centre(i)
            side_v = V((1, 0, 0))
            up = side_v.cross(d)
            rib = 0.0035 if i < 10 else 0.0
            out.append([c + side_v * ((rx + rib * math.cos(w * 26)) * math.cos(w)) - up * ((ry + rib * math.cos(w * 26)) * math.sin(w)) for w in self.ang])
        # the sole is flat
        for ring in out:
            for p in ring:
                if p.z < 0.012:
                    p.z = 0.012 + (p.z - 0.012) * 0.15
        return [[_deform(p, bend, side, squash) for p in ring] for ring in out]

    def _body(self):
        self.ang = [2 * math.pi * q / SEG for q in range(SEG)]
        R = self._rings()
        n = len(R)
        vs = [tuple(p) for r in R for p in r]
        fs = [(i * SEG + q, (i + 1) * SEG + q, (i + 1) * SEG + (q + 1) % SEG, i * SEG + (q + 1) % SEG) for i in range(n - 1) for q in range(SEG)]
        fs.append(tuple((n - 1) * SEG + q for q in range(SEG)))
        me = bpy.data.meshes.new(self.name + "_body")
        me.from_pydata(vs, [], fs)
        K.smooth(me)
        kv, ku, tr = (me.attributes.new(a, "FLOAT", "POINT") for a in ("kv", "ku", "trim"))
        for i in range(n):
            s = max(0, i - 4) / RINGS
            for q in range(SEG):
                j = i * SEG + q
                kv.data[j].value = s
                ku.data[j].value = abs(2 * q / SEG - 1)
                ring = i - 4
                back = math.sin(self.ang[q])
                heel = LEGN - 4 < ring < LEGN + 15 and back > 0.15 + 0.06 * abs(ring - LEGN - 4)
                tr.data[j].value = 1.0 if ring < 10 or ring > RINGS - 13 or heel else 0.0
        me.materials.append(self.mat)
        me.materials.append(K.mat(self.name + "_in", "#1c1210", 0.95))
        for i, p in enumerate(me.polygons):
            p.material_index = 1 if i < 2 * SEG else 0
        ob = self.body = K.link(bpy.data.objects.new(self.name + "_body", me), self.root)
        ob.shape_key_add(name="Basis")
        for k, (b, s, q) in {"fwd": (1, 0, 0), "back": (-1, 0, 0), "lft": (0, 1, 0), "rgt": (0, -1, 0), "sq": (0, 0, 0.35), "st": (0, 0, -0.35)}.items():
            kb = ob.shape_key_add(name=k)
            kb.slider_max = 1.5
            for j, p in enumerate(p for r in self._rings(b, s, q) for p in r):
                kb.data[j].co = p
        sb = ob.modifiers.new("ss", "SUBSURF")
        sb.levels = sb.render_levels = 1

    # ------------------------------------------------ the face
    def _face(self, iris, lashes):
        h = self.head = K.empty(self.name + "_head", (0, 0, 0), self.root)
        h.rotation_mode = "QUATERNION"
        n, er = self.name, self.er
        em = people.eye_mat("sockeye" + iris[1:], iris)
        self.eyes, self.lids, self.brows = {}, {}, {}
        for s, k in people.SIDES:
            p = V((k * self.ex, self.ey, self.ez))
            e = self.eyes[s] = K.ball(n + "_eye", er, p, em, h, seg=40)
            e.rotation_mode = "XYZ"
            me = bpy.data.meshes.new("lid")
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=20, radius=er * 1.09)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, -1), clear_outer=True)
            bm.to_mesh(me)
            bm.free()
            K.smooth(me)
            me.materials.append(self.arm_mat)
            lid = self.lids[s] = K.link(bpy.data.objects.new(n + "_lid", me), h)
            lid.location = p
            so = lid.modifiers.new("so", "SOLIDIFY")
            so.thickness, so.offset = er * 0.1, -1
            pts = [(er * 1.12 * math.sin(a), -er * 1.12 * math.cos(a), 0) for a in [math.radians(d) for d in range(-75, 76, 15)]]
            dark = K.mat("sockdark", "#2a1a16", 0.7)
            K.tube(n + "_lash", pts, er * 0.075, dark, lid, radii=[0.3 + 0.7 * math.cos(math.radians(d)) ** 0.5 for d in range(-75, 76, 15)], res=3)
            if lashes:
                for d in (18, 38, 58):
                    a = math.radians(d * k)
                    o = V((math.sin(a), -math.cos(a), 0)) * er * 1.12
                    K.tube(n + "_l", [o, o * 1.22 + V((0, 0, 0.012)), o * 1.38 + V((0, 0, 0.034))], er * 0.055, dark, lid, radii=[1, 0.8, 0.2], res=2)
            K.ball(n + "_c", er * 0.15, p + V((-0.30 * er, -0.97 * er, 0.42 * er)), K.glow("catch", "#fffaf0", 5.0), h, seg=10)
            br = self.brows[s] = K.empty(n + "_brow", p, h)
            K.tube(n + "_br", [(k * x, -0.045 + 0.02 * abs(x) * 10, z) for x, z in ((-0.038, -0.004), (0.0, 0.010), (0.042, -0.006))], 0.0115, dark, br, radii=[0.9, 1.0, 0.45], res=3)
        # the mouth lies on the wool
        col, row = 24, 8

        def verts(sh, lift):
            w, cor, up, lo = MOUTH[sh]
            out = []
            for r in range(row + 1):
                for q in range(col + 1):
                    u = -1 + 2 * q / col
                    f = math.cos(u * math.pi / 2) ** 0.7
                    uu = math.sin(u * math.pi / 2)
                    z = 0.425 + cor * uu * uu + up * f - (up + lo) * f * (r / row)
                    x = w * uu
                    rr = 0.158
                    y = -rr * 0.86 * math.sqrt(max(0.02, 1 - (x / rr) ** 2)) - lift - 0.004
                    out.append(V((x, y, z)))
            return out

        w = col + 1
        fs = [(r * w + q, r * w + q + 1, (r + 1) * w + q + 1, (r + 1) * w + q) for r in range(row) for q in range(col)]
        me = bpy.data.meshes.new(n + "_mouth")
        me.from_pydata([tuple(v) for v in verts("smile", 0.004)], [], fs)
        me.materials.append(K.mat("sockmouth", "#4a1218", 0.6))
        me.materials.append(K.mat("socktongue", "#e8686a", 0.5, coat=0.3))
        for i, p in enumerate(me.polygons):
            c = i % col
            p.material_index = 1 if i // col >= 5 and col * 0.24 < c < col * 0.74 else 0
        K.smooth(me)
        self.mouth = K.link(bpy.data.objects.new(n + "_mouth", me), h)
        self.mouth.shape_key_add(name="Basis")
        ring = list(range(w)) + [r * w + col for r in range(1, row + 1)] + [row * w + q for q in range(col - 1, -1, -1)] + [r * w for r in range(row - 1, 0, -1)]
        lip = bpy.data.meshes.new(n + "_lip")
        base = verts("smile", 0.004)
        lip.from_pydata([tuple(base[i]) for i in ring], [(i, (i + 1) % len(ring)) for i in range(len(ring))], [])
        lo = K.link(bpy.data.objects.new(n + "_lip", lip), h)
        lo.shape_key_add(name="Basis")
        for sh in MOUTH:
            vv = verts(sh, 0.004)
            a, b = self.mouth.shape_key_add(name=sh), lo.shape_key_add(name=sh)
            for i, x in enumerate(vv):
                a.data[i].co = x
            for i, idx in enumerate(ring):
                b.data[i].co = vv[idx]
        sk = lo.modifiers.new("skin", "SKIN")
        sk.use_smooth_shade = True
        for x in lo.data.skin_vertices[0].data:
            x.radius = (0.0075, 0.0075)
        lo.data.materials.append(K.mat("sockdark", "#2a1a16", 0.7))
        self.lip = lo
        self.facial = [o for o in h.children_recursive if o.type != "EMPTY"]

    # ------------------------------------------------ the arms
    def _arms(self):
        self.arms = {}
        for s, _k in people.SIDES:
            segs = []
            for i in range(6):  # a chain of short overlapping beads makes a noodle
                o = K.clay(f"{self.name}_a{s}{i}", [("caps", (0, 0, 0), (0, 0, 1.0), 0.16, 0.16)], self.arm_mat, voxel=0.045, smooth_it=1, parent=self.root) if not segs else K.link(bpy.data.objects.new(f"{self.name}_a{s}{i}", segs[0].data), self.root)
                o.rotation_mode = "QUATERNION"
                segs.append(o)
            hand = K.clay(f"{self.name}_h{s}", [("ball", (0, 0, 0), (0.044, 0.034, 0.05)), ("caps", (0.03, -0.004, -0.012), (0.056, -0.008, 0.02), 0.019, 0.016)], self.arm_mat, voxel=0.007, smooth_it=3, parent=self.root)
            hand.rotation_mode = "QUATERNION"
            if s == "R":
                hand.data = hand.data.copy()
                hand.data.transform(Matrix.Diagonal((-1, 1, 1, 1)))
                hand.data.flip_normals()
            self.arms[s] = (segs, hand)

    # ------------------------------------------------ posing
    def pose(self, B, f, P):
        yaw = math.radians(P.get("yaw", 0))
        M = Matrix.Translation(V(P.get("root", (0, 0, 0)))) @ Euler((math.radians(P.get("tilt", 0)), math.radians(P.get("roll", 0)), yaw), "XYZ").to_matrix().to_4x4()
        size = self.size * P.get("grow", 1.0)
        B.put(self.root, "location", f, M.to_translation())
        B.put(self.root, "rotation_quaternion", f, self._cont("r", M.to_quaternion()))
        B.put(self.root, "scale", f, (size,) * 3)
        W = M @ Matrix.Scale(size, 4)
        inv = W.inverted()
        bend, side, sq = P.get("bend", 0.0), P.get("side", 0.0), P.get("squash", 0.0)
        sk = self.body.data.shape_keys
        for n, v in (("fwd", max(0, bend)), ("back", max(0, -bend)), ("lft", max(0, side)), ("rgt", max(0, -side)), ("sq", max(0, sq) / 0.35), ("st", max(0, -sq) / 0.35)):
            B.put(sk, f'key_blocks["{n}"].value', f, v)
        # the face follows the wool: the frame of the leg at eye height, blended like the shape keys
        def at(p):
            q = V(p)
            r = V(q)
            for b, s, z, w in ((1, 0, 0, max(0, bend)), (-1, 0, 0, max(0, -bend)), (0, 1, 0, max(0, side)), (0, -1, 0, max(0, -side)), (0, 0, 0.35, max(0, sq) / 0.35), (0, 0, -0.35, max(0, -sq) / 0.35)):
                if w:
                    r += (_deform(q, b, s, z) - q) * w
            return r

        z0 = 0.55
        c, up, rt = at((0, 0, z0)), at((0, 0, z0 + 0.06)) - at((0, 0, z0 - 0.06)), at((0.05, 0, z0)) - at((-0.05, 0, z0))
        up, rt = up.normalized(), rt.normalized()
        bk = up.cross(rt).normalized()
        rt = bk.cross(up)
        R = Matrix((rt, bk, up)).transposed()
        q = R.to_quaternion()
        ws = 1 + 0.55 * sq
        fs = V((ws, ws, K.mix(1.0, 1 - sq, 0.6)))
        B.put(self.head, "rotation_quaternion", f, self._cont("h", q))
        B.put(self.head, "scale", f, fs)
        B.put(self.head, "location", f, c - q @ V((0, 0, z0 * fs.z)))
        # worn on a foot it is just a sock, until it opens its eyes
        fo, ar = P.get("face", 1.0), P.get("arms", 1.0)
        for ob in self.facial:
            B.put(ob, "hide_render", f, 0.0 if fo > 0.02 else 1.0)
        for segs, hand in self.arms.values():
            for ob in (*segs, hand):
                B.put(ob, "hide_render", f, 0.0 if ar > 0.02 else 1.0)
        lx, lz = P.get("look", (0, 0))
        lid = P.get("lid", 0.12)
        br = P.get("brow", (0, 0))
        for s, k in people.SIDES:
            li = lid[0 if s == "L" else 1] if isinstance(lid, tuple) else lid
            B.put(self.eyes[s], "rotation_euler", f, (math.radians(-lz * 26), 0, math.radians(lx * 32)))
            B.put(self.lids[s], "rotation_euler", f, (math.radians(K.mix(-66, 74, K.clamp(li))), 0, 0))
            B.put(self.brows[s], "location", f, (k * self.ex, self.ey, self.ez + self.er * 1.35 + br[0] * 0.035))
            B.put(self.brows[s], "rotation_euler", f, (0, math.radians(k * br[1] * 24), 0))
        want = P.get("mouth", "smile")
        want = {want: 1} if isinstance(want, str) else want
        for sh in MOUTH:
            for o in (self.mouth, self.lip):
                B.put(o.data.shape_keys, f'key_blocks["{sh}"].value', f, want.get(sh, 0.0))
        hands = P.get("hands") or {}
        for s, k in people.SIDES:
            a = at((k * 0.145, -0.03, 0.42))
            h = hands.get(s)
            sw = P.get("swing", {}).get(s, 0.0)
            e = inv @ V(h) if h is not None else a + V((k * 0.10, -0.03 - 0.16 * sw, -0.19 + 0.05 * abs(sw)))
            L = 0.36
            d = e - a
            if d.length > L * 1.25:
                e = a + d.normalized() * L * 1.25
                d = e - a
            sag = 0.5 * math.sqrt(max(0.0, L * L - min(L, d.length) ** 2))
            pole = V((k * 0.8, 0.35, -0.6)) if P.get("elbow") is None else V((k * P["elbow"][0], P["elbow"][1], P["elbow"][2]))
            pole = (pole - d.normalized() * pole.dot(d.normalized())).normalized() if d.length > 1e-5 else pole
            pts = [a + d * (i / 6) + pole * (sag * math.sin(math.pi * i / 6)) for i in range(7)]
            segs, hand = self.arms[s]
            for i, o in enumerate(segs):
                g = pts[i + 1] - pts[i]
                B.put(o, "location", f, pts[i])
                B.put(o, "rotation_quaternion", f, self._cont(f"a{s}{i}", g.to_track_quat("Z", "Y")))
                B.put(o, "scale", f, (0.15, 0.15, max(1e-3, g.length)))
            g = pts[6] - pts[5]
            B.put(hand, "location", f, pts[6] + g.normalized() * 0.025)
            B.put(hand, "rotation_quaternion", f, self._cont("h" + s, g.to_track_quat("Z", "Y")))

    _cont = people.Person._cont


__all__ = ["Sock", "knit", "wool", "MOUTH"]
