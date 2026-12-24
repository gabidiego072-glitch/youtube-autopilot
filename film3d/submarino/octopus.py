"""The giant octopus: a sculpted head with big eyes, and eight arms rebuilt on every frame from a centre line."""

from __future__ import annotations

import math

import bpy
import numpy as np

from film3d.lib import kit as K

V = K.V
NR, NS, L0 = 72, 18, 12.0  # rings and sides of an arm; its length
SK, SR = 34, 12  # suckers in a row, and sides of a sucker
SUCK = np.array([(1.0, -0.35), (1.03, 0.25), (0.84, 0.46), (0.58, 0.30), (0.45, 0.02), (0.05, -0.08)])  # profile (radius, height)


def skin(name="octo", tint=1.0):
    """Wet skin: coral red, dark freckles, paler where it folds; u runs along the arm."""
    m = K.mat(name, "#d8452c", 0.30, coat=0.55, sss=0.12)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Coat Roughness"].default_value = 0.16
    b.inputs["Subsurface Scale"].default_value = 0.12
    at, n1, vo, r1, r2, mx, mx2, bp = (nt.nodes.new(x) for x in ("ShaderNodeAttribute", "ShaderNodeTexNoise", "ShaderNodeTexVoronoi", "ShaderNodeValToRGB", "ShaderNodeValToRGB", "ShaderNodeMix", "ShaderNodeMix", "ShaderNodeBump"))
    at.attribute_name = "rest"
    nt.links.new(at.outputs["Vector"], n1.inputs["Vector"])
    nt.links.new(at.outputs["Vector"], vo.inputs["Vector"])
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 0.9, 5
    vo.inputs["Scale"].default_value = 3.4
    e = r1.color_ramp.elements
    e[0].position, e[0].color = 0.30, (*K.lin("#9c1f22"), 1)
    e[1].position, e[1].color = 0.72, (*K.lin("#f0733c"), 1)
    e.new(0.52).color = (*K.lin("#d63f2c"), 1)
    nt.links.new(n1.outputs["Fac"], r1.inputs[0])
    r2.color_ramp.elements[0].position, r2.color_ramp.elements[1].position = 0.16, 0.30
    r2.color_ramp.elements[0].color, r2.color_ramp.elements[1].color = (1, 1, 1, 1), (0, 0, 0, 1)
    nt.links.new(vo.outputs["Distance"], r2.inputs[0])
    for q in (mx, mx2):
        q.data_type = "RGBA"
    nt.links.new(r2.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(r1.outputs["Color"], mx.inputs["A"])
    mx.inputs["B"].default_value = (*K.lin("#ffb27a"), 1)
    pale = nt.nodes.new("ShaderNodeAttribute")  # the underside
    pale.attribute_name = "pale"
    nt.links.new(pale.outputs["Fac"], mx2.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], mx2.inputs["A"])
    mx2.inputs["B"].default_value = (*K.lin("#ffc9a4"), 1)
    nt.links.new(mx2.outputs["Result"], b.inputs["Base Color"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 5.5, 4
    nt.links.new(at.outputs["Vector"], nz.inputs["Vector"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.45, 0.10
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    _ = tint
    return m


def rest_attr(me, co, pale=None):
    a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", np.asarray(co, np.float32).ravel())
    p = me.attributes.new("pale", "FLOAT", "POINT")
    p.data.foreach_set("value", np.zeros(len(me.vertices), np.float32) if pale is None else np.asarray(pale, np.float32))


def eye_image(name="octoeye", n=768):
    """Seen from the front: ivory, a golden iris with rays, a wide black pupil."""
    im = bpy.data.images.get(name)
    if im:
        return im
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    rng = np.random.default_rng(3)
    ray = sum(np.sin(a * k + p) * w for k, p, w in zip(rng.integers(9, 90, 26), rng.uniform(0, 6.28, 26), rng.uniform(0.3, 1, 26), strict=True)) / 5.0
    c = lambda h: np.array(K.lin(h))  # noqa: E731
    img = np.ones((n, n, 3)) * c("#f6ead2")
    q = np.clip((r - 0.74) / 0.26, 0, 1)[..., None]
    img = img * (1 - q) + c("#e79a72") * q  # it reddens towards the lids
    iris = np.clip((0.66 - r) / 0.012, 0, 1)[..., None]
    g = np.clip(r / 0.66, 0, 1)[..., None]
    col = c("#ffd95a") * (1 - g) + c("#e8860e") * g
    col = col * (1 + 0.30 * ray[..., None])
    col = np.where(r[..., None] > 0.585, c("#7a3208") * 1.0 + 0.0 * col, col)
    img = img * (1 - iris) + col * iris
    pup = np.clip((1 - ((np.abs(x) / 0.47) ** 3.2 + (np.abs(y + 0.03 * np.cos(x * 5)) / 0.185) ** 3.2)) / 0.06, 0, 1)[..., None]
    img = img * (1 - pup) + c("#050308") * pup
    px = np.ones((n, n, 4), np.float32)
    px[..., :3] = np.clip(img, 0, 1)
    im = bpy.data.images.new(name, n, n, float_buffer=True)
    im.colorspace_settings.name = "Linear Rec.709"
    im.pixels.foreach_set(px.ravel())
    im.update()
    return im


def eye_mat():
    m = K.mat("octoeyem", "#ffffff", 0.05, coat=1.0)
    nt = m.node_tree
    if "eyeimg" in nt.nodes:
        return m
    b = nt.nodes["Principled BSDF"]
    tc, mp, im = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexImage")
    im.name, im.image, im.extension = "eyeimg", eye_image(), "EXTEND"
    mp.inputs["Rotation"].default_value = (math.radians(-90), 0, 0)  # x,z of the ball -> x,y of the picture
    mp.inputs["Scale"].default_value = (0.5, 0.5, 0.5)
    mp.inputs["Location"].default_value = (0.5, 0.5, 0.5)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], im.inputs[0])
    nt.links.new(im.outputs[0], b.inputs["Base Color"])
    b.inputs["Emission Strength"].default_value = 0.10
    m.cycles.emission_sampling = "NONE"
    nt.links.new(im.outputs[0], b.inputs["Emission Color"])
    return m


ER = 0.78  # radius of an eye
EYE = {1: V((1.42, -1.10, 0.75)), -1: V((-1.42, -1.10, 0.75))}


class Octopus:
    """Local axes: it looks towards -y. `head` is posed with keys, the arms with arms()."""

    def __init__(self, name="oct"):
        sk = self.skin = skin()
        self.head = h = K.empty(name, (0, 0, -500))
        h.rotation_mode = "QUATERNION"
        body = [
            ("ball", (0, 1.7, 3.5), (2.35, 2.45, 2.9), (-0.45, 0, 0)),
            ("ball", (0, 0.6, 1.4), (1.85, 1.75, 1.6)),
            ("ball", (0, 0.1, 0.0), (1.75, 1.55, 1.25)),
            ("ball", (0, 0.1, -0.95), (1.95, 1.85, 0.75)),
            ("caps", (1.5, 0.2, 0.0), (2.0, 0.9, -0.3), 0.42, 0.34),  # the funnel
        ]
        for k in (-1, 1):
            e = EYE[k]
            body.append(("ball", (e.x * 0.94, e.y + 0.42, e.z + 0.10), (0.98, 0.92, 1.00)))
        mt = K.clay(name + "_m", body, sk, voxel=0.10, smooth_it=7, parent=h)
        co = np.empty(len(mt.data.vertices) * 3)
        mt.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        rest_attr(mt.data, co, np.clip((-0.9 - co[:, 2]) / 0.5, 0, 0.6))
        s = mt.modifiers.new("ss", "SUBSURF")
        s.levels = s.render_levels = 1
        self.mantle = mt
        self.eyes, self.lids, self.lows = {}, {}, {}
        for k in (-1, 1):
            e = K.empty(name + "_e", EYE[k], h)
            e.rotation_euler = (0, 0, math.radians(k * 24))
            self.eyes[k] = K.ball(name + "_eye", ER, (0, 0, 0), eye_mat(), e, seg=48)
            K.ball(name + "_cat", (0.13, 0.03, 0.13), (-0.24, -0.72, 0.30), K.glow("octcatch", "#ffffff", 5.0), e, seg=20)
            K.ball(name + "_cat2", (0.06, 0.02, 0.06), (0.20, -0.755, -0.16), K.glow("octcatch", "#ffffff", 5.0), e, seg=16)
            for d, r0, top in ((self.lids, 0.875, 1), (self.lows, 0.865, -1)):
                pv = K.empty(name + "_lp", (0, 0, 0), e)
                pr = [(r0 * math.cos(a), top * r0 * math.sin(a)) for a in np.linspace(-0.02, math.pi / 2, 14)]
                pr = [(pr[0][0] - 0.07, 0.0), (pr[0][0] + 0.035, -top * 0.05), *pr[1:]]
                o = K.lathe(name + "_lid", pr, (0, 0, 0), sk, pv, seg=48)
                c = np.empty(len(o.data.vertices) * 3)
                o.data.vertices.foreach_get("co", c)
                rest_attr(o.data, c.reshape(-1, 3) * 1.3 + k * 7)
                d[k] = pv
        self._arms(name)

    def _arms(self, name):
        n = 8 * NR * NS
        fs = []
        for a in range(8):
            o = a * NR * NS
            for i in range(NR - 1):
                for j in range(NS):
                    q = (j + 1) % NS
                    fs.append((o + i * NS + j, o + i * NS + q, o + (i + 1) * NS + q, o + (i + 1) * NS + j))
            fs.append(tuple(o + (NR - 1) * NS + j for j in range(NS)))
        me = bpy.data.meshes.new(name + "_arms")
        me.from_pydata(np.zeros((n, 3)).tolist(), [], fs)
        K.smooth(me)
        me.materials.append(self.skin)
        i, j = np.mgrid[0:NR, 0:NS]
        ph = 2 * np.pi * j / NS
        r = self.radius(i / (NR - 1))
        rest = [np.stack((r * np.cos(ph) + 9 * a, r * np.sin(ph), i / (NR - 1) * L0), -1).reshape(-1, 3) for a in range(8)]
        pale = np.tile(np.clip((np.cos(ph) - 0.35) / 0.35, 0, 1).ravel(), 8)
        rest_attr(me, np.concatenate(rest), pale)
        self.arm = K.link(bpy.data.objects.new(name + "_arms", me))
        # suckers: two rows under each arm
        m = len(SUCK)
        vs, fs = 8 * SK * 2 * m * SR, []
        for q in range(8 * SK * 2):
            o = q * m * SR
            for i in range(m - 1):
                for j in range(SR):
                    w = (j + 1) % SR
                    fs.append((o + i * SR + j, o + i * SR + w, o + (i + 1) * SR + w, o + (i + 1) * SR + j))
        sm = bpy.data.meshes.new(name + "_suck")
        sm.from_pydata(np.zeros((vs, 3)).tolist(), [], fs)
        K.smooth(sm)
        sm.materials.append(K.mat("suckm", "#ffd9bd", 0.32, coat=0.5, sss=0.25))
        self.suck = K.link(bpy.data.objects.new(name + "_suck", sm))
        a = 2 * np.pi * np.arange(SR) / SR
        self.sc = (SUCK[:, 0, None] * np.cos(a), SUCK[:, 0, None] * np.sin(a), np.repeat(SUCK[:, 1, None], SR, 1))

    @staticmethod
    def radius(s):
        return 0.60 * (1 - s) ** 0.80 + 0.045

    def pose(self, B, f, at, yaw=0, pitch=0, roll=0, lid=0.18, low=0.1, look=(0, 0), breathe=0.0, stretch=0.0):
        """at: the point between the eyes. lid 0 open .. 1 shut."""
        q = (K.Matrix.Rotation(math.radians(yaw), 3, "Z") @ K.Matrix.Rotation(math.radians(pitch), 3, "X") @ K.Matrix.Rotation(math.radians(roll), 3, "Y")).to_quaternion()
        B.put(self.head, "location", f, at)
        B.put(self.head, "rotation_quaternion", f, q)
        b = 1 + 0.02 * breathe
        B.put(self.mantle, "scale", f, (b * (1 - 0.12 * stretch), b * (1 - 0.12 * stretch), (2 - b) * (1 + 0.16 * stretch)))
        for k in (-1, 1):
            li = lid[0 if k > 0 else 1] if isinstance(lid, tuple) else lid
            B.put(self.lids[k], "rotation_euler", f, (math.radians(K.mix(-58, 10, K.clamp(li))), math.radians(k * 15 * (1 - K.clamp(li))), 0))  # lower on the outside: a kind face
            B.put(self.lows[k], "rotation_euler", f, (math.radians(K.mix(52, 10, K.clamp(low))), 0, 0))
            B.put(self.eyes[k], "rotation_euler", f, (math.radians(-look[1] * 24), 0, math.radians(look[0] * 24)))
        return K.Matrix.Translation(at) @ q.to_matrix().to_4x4()

    def set_arms(self, lines):
        """lines: eight (centre points (NR,3), under vectors (NR,3), thickness)."""
        s = np.linspace(0, 1, NR)
        j = 2 * np.pi * np.arange(NS) / NS
        out, sout = [], []
        for P, U, th in lines:
            P, U = np.asarray(P, float), np.asarray(U, float)
            T = np.gradient(P, axis=0)
            T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
            U = U - (U * T).sum(1, keepdims=True) * T
            U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9
            S = np.cross(T, U)
            r = self.radius(s) * th
            cx, cy = np.cos(j), np.sin(j)
            cx = np.where(cx > 0, cx * 0.78, cx)  # flatter below
            ring = P[:, None] + r[:, None, None] * (cx[None, :, None] * U[:, None] + cy[None, :, None] * S[:, None])
            out.append(ring.reshape(-1, 3))
            # suckers, spaced by the thickness of the arm
            w = np.cumsum(1 / np.interp(np.linspace(0.06, 0.985, 200), s, r))
            ss_ = np.interp((np.arange(SK) + 0.5) / SK * w[-1], w, np.linspace(0.06, 0.985, 200))
            for row in (-1, 1):
                q = ss_ + row * 0.0045 * (1 - ss_)
                g = lambda A, q=q: np.stack([np.interp(q, s, A[:, c]) for c in range(3)], -1)  # noqa: E731
                p, t_, u, sd = g(P), g(T), g(U), g(S)
                rr = np.interp(q, s, r)
                a = 0.44 * row
                n = u * math.cos(a) + sd * math.sin(a)
                e2 = np.cross(n, t_)
                c0 = p + rr[:, None] * (0.78 * math.cos(a) * u + 0.98 * math.sin(a) * sd) * 1.0
                z = rr * 0.36
                x_, y_, h = self.sc
                pts = c0[:, None, None] + z[:, None, None, None] * (x_[None, ..., None] * t_[:, None, None] + y_[None, ..., None] * e2[:, None, None] + h[None, ..., None] * n[:, None, None])
                sout.append(pts.reshape(-1, 3))
        for ob, c in ((self.arm, np.concatenate(out)), (self.suck, np.concatenate(sout))):
            ob.data.vertices.foreach_set("co", np.asarray(c, np.float32).ravel())
            ob.data.update()


def smooth_line(pts, n=NR):
    """A curve through the control points, evenly spaced."""
    p = np.asarray([tuple(q) for q in pts], float)
    p = np.vstack((2 * p[0] - p[1], p, 2 * p[-1] - p[-2]))
    out = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    q = np.vstack((*out, p[-2][None]))
    s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))))
    u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, q[:, k]) for k in range(3)], -1)


def curl(base, out, up, length, k0, k1, power=2.0, wave=0.0, phase=0.0, side=0.0, n=NR):
    """An arm that leaves `base` along `out` (tilted k0 rad towards `up`) and curls k1 rad more on its way to the tip.
    Its suckers are on the inside of the curl."""
    o, z = np.array(V(out).normalized()), np.array(V(up).normalized())
    b = np.cross(z, o)
    s = np.linspace(0, 1, n)
    a = k0 + k1 * s**power + wave * np.sin(s * 7 - phase) * s
    d = o * np.cos(a)[:, None] + z * np.sin(a)[:, None] + b * (side * np.sin(s * 5 - phase * 0.8) * s)[:, None]
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    P = np.array(V(base)) + np.vstack((np.zeros(3), np.cumsum((d[1:] + d[:-1]) / 2, axis=0))) * length / (n - 1)
    sg = 1 if k1 >= 0 else -1
    U = sg * (-o * np.sin(a)[:, None] + z * np.cos(a)[:, None])
    return P, U


def through(pts, inside, n=NR):
    """An arm through control points, its suckers towards `inside`: a point, or a function of the points."""
    P = smooth_line(pts, n)
    c = inside(P) if callable(inside) else np.asarray(tuple(inside), float)
    return P, c - P
