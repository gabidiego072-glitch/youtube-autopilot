"""Stick people in three dimensions (Dec 23): the Max and Zoe of the English channel as little rubber dolls that can
hold, push, climb and fall. About 1.05 units tall (the kitchen film: 1 unit = 10 cm). Everything is posed in world
space, one frame at a time, with pose(); limbs find their own elbows and knees."""

from __future__ import annotations

import math

import bpy
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

from film3d.lib import kit as K

UP = V((0, 0, 1))
UA, LA, UL, LL, TORSO, HR = 0.17, 0.17, 0.20, 0.20, 0.27, 0.185


def dusty(name, colour, rough, coat=0.0, sheen=0.0, bump=None):
    """A material that flour can cover: node tree value "flour" 0..1."""
    m = K.mat(name, colour, rough, coat=coat, sheen=sheen, bump=bump)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    v = nt.nodes.new("ShaderNodeValue")
    v.name = "flour"
    v.outputs[0].default_value = 0.0
    tc, n = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 9, 6
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange")  # noise > 1 - flour becomes white
    nt.links.new(n.outputs["Fac"], r.inputs["Value"])
    a = nt.nodes.new("ShaderNodeMath")
    a.operation = "MULTIPLY_ADD"
    a.inputs[1].default_value, a.inputs[2].default_value = -0.62, 0.80
    nt.links.new(v.outputs[0], a.inputs[0])
    nt.links.new(a.outputs[0], r.inputs["From Min"])
    c = nt.nodes.new("ShaderNodeMath")
    c.inputs[1].default_value = 0.30
    nt.links.new(a.outputs[0], c.inputs[0])
    nt.links.new(c.outputs[0], r.inputs["From Max"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = b.inputs["Base Color"].default_value[:]
    mx.inputs[7].default_value = (0.86, 0.84, 0.80, 1)
    nt.links.new(r.outputs[0], mx.inputs[0])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def capsule(name, a, b, length, mat, seg=20):
    """From the origin along +Z, radius a at the start and b at the end, round ends."""
    pr = [(0.0005, -a)]
    pr += [(a * math.cos(t), a * math.sin(t)) for t in [-math.pi / 2 * (1 - i / 5) for i in range(1, 6)]]
    pr += [(b * math.cos(t), length + b * math.sin(t)) for t in [math.pi / 2 * i / 5 for i in range(5)]]
    pr += [(0.0005, length + b)]
    o = K.lathe(name, pr, (0, 0, 0), mat, seg=seg)
    o.rotation_mode = "QUATERNION"
    return o


def patch(name, outline, mat, r=HR, lift=0.004, parent=None):
    """A flat drawing laid on the ball of the head: outline of (x, z) on its front (-y)."""
    n = len(outline)
    cx, cz = sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n
    vs, fs, rings = [], [], 6
    for k in range(rings + 1):
        t = k / rings
        for x, z in outline:
            x, z = cx + (x - cx) * t - cx, cz + (z - cz) * t - cz  # around its own centre, so it can grow from there
            R = r + lift * (1 - 0.65 * t**6)
            X, Z = x + cx, z + cz
            vs.append((x, -math.sqrt(max(1e-6, R * R - X * X - Z * Z)), z))
    for k in range(rings):
        for i in range(n):
            j = (i + 1) % n
            fs.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.validate()
    K.smooth(me)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    o.location = (cx, 0, cz)
    return K.link(o, parent)


def arc(cx, cz, w, h, n=26, flat=0.0):
    """Closed smile: a D lying on its back."""
    top = [(cx - w + 2 * w * i / n, cz - flat * math.sin(math.pi * i / n)) for i in range(n + 1)]
    bot = [(cx + w * math.cos(math.pi * i / n), cz - h * math.sin(math.pi * i / n)) for i in range(1, n)]
    return top + bot


def stroke(fn, th, n=24):
    """A line with thickness from fn(u) -> (x, z), round tips."""
    p = [fn(i / n) for i in range(n + 1)]
    L, R = [], []
    for i, (x, z) in enumerate(p):
        a, b = p[max(0, i - 1)], p[min(n, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dz)
        t = th * math.sqrt(max(0.05, 1 - (2 * i / n - 1) ** 6))
        L.append((x - dz / d * t, z + dx / d * t))
        R.append((x + dz / d * t, z - dx / d * t))
    return L + R[::-1]


def ell(cx, cz, a, b, n=30):
    return [(cx + a * math.cos(2 * math.pi * i / n), cz + b * math.sin(2 * math.pi * i / n)) for i in range(n)]


class Stick:
    MOUTHS = ("smile", "grin", "oh", "sad", "grit")

    def __init__(self, name, shirt, hair, arm=1.0, parent=None):
        self.n, self.UA, self.LA = name, UA * arm, LA * arm
        q = lambda s: f"{name}_{s}"  # noqa: E731
        ink = dusty(q("ink"), "#141416", 0.42, coat=0.25)
        white = dusty(q("white"), "#f4f1ea", 0.38, coat=0.35)
        wool = dusty(q("wool"), shirt, 0.85, sheen=0.12, bump=(60, 0.35))
        dark, red, tooth = K.mat("st_mouth", "#3a0d10", 0.5), K.mat("st_tongue", "#e0565c", 0.4), K.mat("st_tooth", "#fbf8f0", 0.3)
        wire = K.mat("st_ink", "#141416", 0.42, coat=0.25)
        glint = K.glow("st_glint", "#ffffff", 1.6)
        self.mats = [ink, white, wool]
        self.o = {}
        for s in "LR":
            self.o["ua" + s] = capsule(q("ua" + s), 0.050, 0.040, self.UA, wool)
            self.o["la" + s] = capsule(q("la" + s), 0.027, 0.024, self.LA, ink)
            self.o["ul" + s] = capsule(q("ul" + s), 0.036, 0.031, UL, ink)
            self.o["ll" + s] = capsule(q("ll" + s), 0.031, 0.027, LL, ink)
            h = K.empty(q("hand" + s))
            h.rotation_mode = "QUATERNION"
            k = 1 if s == "L" else -1
            K.ball(q("palm" + s), (0.046, 0.034, 0.046), (0, 0, 0.030), white, h, 24)
            for i, (x, a) in enumerate(((-0.026, -0.16), (0.0, 0.0), (0.026, 0.16))):
                f = capsule(q(f"f{i}{s}"), 0.0155, 0.0135, 0.036, white, 12)
                f.parent, f.location = h, (x, 0, 0.056)
                f.rotation_quaternion = Quaternion((0, 1, 0), a)
            f = capsule(q("th" + s), 0.0165, 0.0145, 0.034, white, 12)
            f.parent, f.location = h, (-0.034 * k, -0.006, 0.022)
            f.rotation_quaternion = Quaternion((0, 1, 0), -0.95 * k)
            self.o["ha" + s] = h
            sh = K.empty(q("shoe" + s))
            sh.rotation_mode = "QUATERNION"
            K.ball(q("toe" + s), (0.056, 0.100, 0.044), (0, -0.040, 0.038), white, sh, 28)
            K.box(q("sole" + s), (0.112, 0.200, 0.024), (0, -0.040, 0.012), ink, 0.012, sh)
            self.o["sh" + s] = sh
        b = K.lathe(q("body"), [(0.0005, -0.030), (0.072, -0.028), (0.094, 0.0), (0.092, 0.06), (0.088, 0.14), (0.086, 0.20), (0.078, 0.245), (0.055, 0.275), (0.030, 0.290), (0.0005, 0.292)], (0, 0, 0), wool, seg=32)
        b.rotation_mode = "QUATERNION"
        self.o["body"] = b
        for z, r in ((-0.018, 0.090), (0.268, 0.056)):  # knitted hems
            K.tube(q(f"hem{r}"), [(r * math.cos(a), r * math.sin(a), z) for a in [i * math.pi / 6 for i in range(12)]], 0.012, wool, b, cyclic=True)
        self.o["neck"] = capsule(q("neck"), 0.025, 0.025, 0.09, ink)
        H = self.o["head"] = K.empty(q("head"))
        H.rotation_mode = "QUATERNION"
        K.ball(q("ball"), HR, (0, 0, 0), white, H, 48)
        self.eyes, self.pup, self.brow = [], [], []
        for s, x in (("L", 0.064), ("R", -0.064)):
            e = K.empty(q("eye" + s), (x, 0, 0.032), H)
            patch(q("rim" + s), [(a - x, c - 0.032) for a, c in ell(x, 0.032, 0.0510, 0.0590)], wire, lift=0.0015)
            r = bpy.data.objects[q("rim" + s)]
            self._on(r, e, x, 0.032, ell(0, 0, 0.0510, 0.0590), 0.0015)
            w = patch(q("wh" + s), ell(0, 0, 0.04, 0.05), tooth, lift=0.003)
            self._on(w, e, x, 0.032, ell(0, 0, 0.0455, 0.0535), 0.0040)
            p = K.empty(q("pup" + s), (0, 0, 0), e)
            d = patch(q("pd" + s), ell(0, 0, 0.026, 0.030), wire, lift=0.003)
            self._on(d, p, x, 0.032, ell(0, 0, 0.0255, 0.0300), 0.0065)
            g = patch(q("pg" + s), ell(0, 0, 0.008, 0.009), glint, lift=0.003)
            self._on(g, p, x, 0.032, ell(-0.008, 0.011, 0.0085, 0.0095), 0.0085)
            self.eyes.append(e)
            self.pup.append(p)
            k = 1 if x > 0 else -1
            br = patch(q("brow" + s), stroke(lambda u, x=x, k=k: (x + (u - 0.5) * 0.074, 0.112 + 0.012 * math.sin(math.pi * u)), 0.0070), wire, lift=0.0055, parent=H)
            br["k"] = k
            self.brow.append(br)
        self.mouth = {}
        z = -0.062
        self.mouth["smile"] = [patch(q("m_smile"), stroke(lambda u: ((u - 0.5) * 0.105, z - 0.030 * math.sin(math.pi * u)), 0.0062), wire, lift=0.004, parent=H)]
        self.mouth["sad"] = [patch(q("m_sad"), stroke(lambda u: ((u - 0.5) * 0.090, z - 0.022 + 0.020 * math.sin(math.pi * u)), 0.0062), wire, lift=0.004, parent=H)]
        self.mouth["grin"] = [
            patch(q("m_grin"), arc(0, z + 0.010, 0.066, 0.066, flat=0.008), wire, lift=0.0030, parent=H),
            patch(q("m_grin2"), arc(0, z + 0.006, 0.058, 0.057, flat=0.008), dark, lift=0.0045, parent=H),
            patch(q("m_grin3"), [(x, max(-0.118, c)) for x, c in ell(0, z - 0.036, 0.034, 0.018)], red, lift=0.0060, parent=H),
        ]
        self.mouth["oh"] = [patch(q("m_oh"), ell(0, z - 0.018, 0.036, 0.044), wire, lift=0.0030, parent=H), patch(q("m_oh2"), ell(0, z - 0.018, 0.029, 0.037), dark, lift=0.0045, parent=H)]
        self.mouth["grit"] = [patch(q("m_grit"), ell(0, z - 0.014, 0.060, 0.027), wire, lift=0.0030, parent=H), patch(q("m_grit2"), ell(0, z - 0.014, 0.053, 0.020), tooth, lift=0.0045, parent=H)]
        self.mouth["grit"] += [patch(q(f"m_gl{i}"), stroke(lambda u, i=i: (0.021 * i, z - 0.032 + 0.036 * u), 0.0018, 8), wire, lift=0.0060, parent=H) for i in (-1, 0, 1)]
        self.mouth["grit"].append(patch(q("m_gh"), stroke(lambda u: ((u - 0.5) * 0.10, z - 0.014), 0.0018), wire, lift=0.0060, parent=H))
        self.hair = []
        if hair == "spikes":
            for i, (x, y, a) in enumerate(((-0.075, 0.0, -0.55), (-0.038, -0.02, -0.26), (0.0, 0.0, 0.02), (0.038, -0.02, 0.28), (0.075, 0.0, 0.55), (0.02, 0.06, 0.1), (-0.03, 0.06, -0.15))):
                s = K.empty(q(f"spk{i}"), (x, y, math.sqrt(HR * HR - x * x - y * y) - 0.012), H)
                s.rotation_euler = (0.18 if y > 0.03 else -0.1, a, 0)
                K.tube(q(f"spike{i}"), [(0, 0, 0), (0.004, 0, 0.045), (0.016, 0, 0.088), (0.034, 0.0, 0.120)], 0.0105, ink, s, radii=[1.1, 1.0, 0.75, 0.25])
                self.hair.append((s, s.rotation_euler[:]))
        elif hair == "tail":
            br = dusty(q("hair"), "#5b3218", 0.55, coat=0.2, bump=(26, 0.5))
            bow = dusty(q("bow"), "#e8304e", 0.5, sheen=0.4)
            self.mats += [br, bow]
            K.clay(q("cap"), [("ball", (0, 0.022, 0.030), (0.196, 0.186, 0.176)), ("ball", (0.0, -0.10, 0.150), (0.105, 0.060, 0.045), (0.5, 0, 0))], br, 0.008, 6, H)
            c = bpy.data.objects[q("cap")]  # the face stays free
            for v in c.data.vertices:
                x, y, zz = v.co
                if y < 0.02:
                    lim = 0.098 + 0.9 * max(0, y + 0.10) * -0.9 + 0.020 * math.cos(x * 24)
                    if zz < lim:
                        d = math.sqrt(x * x + y * y + zz * zz)
                        v.co *= (HR - 0.012) / d
            t = K.empty(q("tail"), (0.150, 0.075, 0.095), H)
            K.clay(q("tail1"), [("caps", (0, 0, 0), (0.095, 0.02, 0.012), 0.034, 0.052), ("caps", (0.095, 0.02, 0.012), (0.150, 0.02, -0.085), 0.052, 0.040), ("caps", (0.150, 0.02, -0.085), (0.150, 0.01, -0.165), 0.040, 0.012)], br, 0.007, 6, t)
            self.hair.append((t, (0, 0, 0)))
            w = K.empty(q("bw"), (0.132, 0.030, 0.150), H)
            w.rotation_euler = (0.2, 0.75, 0.4)
            K.clay(q("bow1"), [("ball", (-0.040, 0, 0.004), (0.040, 0.016, 0.030), (0, 0.35, 0)), ("ball", (0.040, 0, 0.004), (0.040, 0.016, 0.030), (0, -0.35, 0)), ("ball", (0, -0.004, 0), 0.017)], bow, 0.005, 4, w)
        self.swing, self.last = V((0, 0, 0)), None
        if parent is not None:
            for ob in self.o.values():
                ob.parent = parent

    @staticmethod
    def _on(o, parent, x, z, outline, lift, r=HR):
        """Rebuilds a small patch so that it lies on the head at (x, z) while its origin is the centre of the eye."""
        n, rings = len(outline), 6
        for k in range(rings + 1):
            t = k / rings
            for i, (a, c) in enumerate(outline):
                R = r + lift * (1 - 0.5 * t**8)
                X, Z = x + a * t, z + c * t
                o.data.vertices[k * n + i].co = (a * t, -math.sqrt(max(1e-6, R * R - X * X - Z * Z)), c * t)
        o.location = (0, 0, 0)
        o.parent = parent

    def height(self):
        return UL + LL + TORSO + 0.05 + 2 * HR

    # ---- one frame
    def pose(self, B, f, hip, yaw=0.0, up=UP, feet=None, hands=None, head=(0, 0, 0), face=None, footdir=None, poles=None, palm=None, twist=0.0, tip=(0, 0), squash=1.0):
        """hip: where the hips are. yaw 0 looks at the camera (-y). up: where the spine points. feet/hands: (left, right)
        points in the world, None = hang. head = (turn, nod, tilt) added to the body's. face: dict of set_face()."""
        hip, up = V(hip), V(up).normalized()
        F = Matrix.Rotation(yaw, 3, "Z") @ V((0, -1, 0))
        F = (F - up * F.dot(up)).normalized() if abs(F.dot(up)) < 0.98 else (Matrix.Rotation(yaw, 3, "Z") @ V((0, 0, 1)))
        F = (F - up * F.dot(up)).normalized()
        X = (-F).cross(up).normalized() * -1 if False else F.cross(up).normalized() * -1  # to the character's left
        M = Matrix((X, -F, up)).transposed()
        q = M.to_quaternion()
        qt = q @ Quaternion((0, 0, 1), twist)
        o = self.o
        put = lambda ob, p, r: (B.put(ob, "location", f, p), B.put(ob, "rotation_quaternion", f, self._near(ob, r)))  # noqa: E731
        put(o["body"], hip, qt)
        B.put(o["body"], "scale", f, (1 / math.sqrt(squash), 1 / math.sqrt(squash), squash))
        top = hip + up * TORSO * squash
        put(o["neck"], top - up * 0.02, q)
        hq = q @ Quaternion((0, 0, 1), head[0]) @ Quaternion((1, 0, 0), head[1]) @ Quaternion((0, 1, 0), head[2])
        hc = top + up * 0.055 + (hq @ V((0, 0, 1))) * (HR - 0.012)
        put(o["head"], hc, hq)
        Xt, Ft = qt @ V((1, 0, 0)), qt @ V((0, -1, 0))
        for i, s in enumerate("LR"):
            k = 1 if s == "L" else -1
            a = hip + X * k * 0.050 - up * 0.004
            foot = V(feet[i]) if feet and feet[i] is not None else a - up * 0.38 + F * 0.03
            ank = foot + UP * 0.050 if feet and feet[i] is not None else foot
            pole = V(poles["f" + s]) if poles and "f" + s in poles else F * 1.0 + X * k * 0.25
            knee, ank = self._ik(a, ank, UL, LL, pole)
            put(o["ul" + s], a, (knee - a).to_track_quat("Z", "Y"))
            put(o["ll" + s], knee, (ank - knee).to_track_quat("Z", "Y"))
            d = V(footdir[i]) if footdir and footdir[i] is not None else Matrix.Rotation(k * 0.22, 3, "Z") @ V((F.x, F.y, 0)) if V((F.x, F.y, 0)).length > 0.2 else F
            if feet is None or feet[i] is None:
                sh = (knee - ank).normalized()
                d = (F - sh * F.dot(sh)).normalized() if abs(F.dot(sh)) < 0.95 else F
                z = sh
            else:
                z = UP
                pt = tip[i]
                if pt:
                    ax = V(d).normalized().cross(UP)
                    r = Quaternion(ax, pt)
                    d, z = r @ V(d), r @ z
            d = V(d).normalized()
            y = -d
            x = y.cross(z).normalized()
            z = x.cross(y).normalized()
            R = Matrix((x, y, z)).transposed().to_quaternion()
            put(o["sh" + s], ank - z * 0.050, R)
            a = top + Xt * k * 0.078 - up * 0.045
            hand = V(hands[i]) if hands and hands[i] is not None else a - UP * 0.27 + Xt * k * 0.10 + Ft * 0.05
            pole = V(poles["h" + s]) if poles and "h" + s in poles else -Ft * 0.8 - UP * 0.6 + Xt * k * 0.5
            el, w = self._ik(a, hand, self.UA, self.LA, pole)
            put(o["ua" + s], a, (el - a).to_track_quat("Z", "Y"))
            put(o["la" + s], el, (w - el).to_track_quat("Z", "Y"))
            d = (w - el).normalized()
            if palm and palm[i] is not None:  # where the fingers point
                d = V(palm[i]).normalized()
            y = Ft - d * Ft.dot(d)
            y = -y.normalized() if y.length > 0.05 else UP.cross(d).normalized()
            x = y.cross(d).normalized()
            put(o["ha" + s], w - d * 0.010, Matrix((x, y, d)).transposed().to_quaternion())
        self.set_face(B, f, **(face or {}))
        v = hc - self.last if self.last is not None and (hc - self.last).length < 0.6 else V((0, 0, 0))  # hair lags behind
        self.last = hc
        self.swing = self.swing * 0.72 + (hq.inverted() @ v) * -0.28 * 6
        for e, r in self.hair:
            sw = self.swing
            B.put(e, "rotation_euler", f, (r[0] + K.clamp(-sw.y * 1.6, -0.7, 0.7), r[1] + K.clamp(sw.x * 1.6 + (sw.z * 2.2 if r == (0, 0, 0) else 0) * -1, -0.9, 0.9), r[2]))
        return {"head": hc, "top": top, "q": hq}

    def _near(self, ob, r):
        r = r.copy()
        p = getattr(self, "_q", None)
        if p is None:
            p = self._q = {}
        if ob in p and p[ob].dot(r) < 0:
            r.negate()
        p[ob] = r.copy()
        return r

    @staticmethod
    def _ik(a, b, l1, l2, pole):
        d = b - a
        n = max(d.length, 1e-4)
        u = d / n
        m = min(n, (l1 + l2) * 0.9995)
        m = max(m, 0.05)
        x = (l1 * l1 - l2 * l2 + m * m) / (2 * m)
        p = V(pole)
        p = p - u * p.dot(u)
        p = p.normalized() if p.length > 1e-4 else u.orthogonal().normalized()
        return a + u * x + p * math.sqrt(max(0, l1 * l1 - x * x)), a + u * m

    def set_face(self, B, f, mouth="smile", open=1.0, wide=1.0, look=(0, 0), brow=0.0, lift=0.0, blink=0.0, big=1.0):  # noqa: A002
        """brow: + angry, - worried. lift: eyebrows up. look: -1..1 left/right (its left +) and up. blink 0..1."""
        for m, ps in self.mouth.items():
            for p in ps:
                on = m == mouth
                B.put(p, "scale", f, (wide, 1.0, max(0.12, open)) if on else (0.0001, 0.0001, 0.0001))
        for e, p, b in zip(self.eyes, self.pup, self.brow):
            s = max(0.06, 1 - blink)
            B.put(e, "scale", f, (big, 1.0, big * s))
            x0, z0, dx, dz = e.location[0], e.location[2], 0.019 * look[0], 0.021 * look[1]
            dep = lambda x, z: math.sqrt(HR * HR - x * x - z * z)  # noqa: E731  (the pupil slides on the ball)
            B.put(p, "location", f, (dx, dep(x0, z0) - dep(x0 + dx, z0 + dz) - 0.0015, dz))
            k = b["k"]
            B.put(b, "rotation_euler", f, (0, -0.42 * brow * k, 0))
            B.put(b, "location", f, (0.064 * k, 0, b["z0"] + 0.026 * lift - 0.014 * max(0, brow)) if "z0" in b else self._b0(b, lift, brow))

    @staticmethod
    def _b0(b, lift, brow):
        b["z0"] = float(b.location[2])
        return (b.location[0], 0, b["z0"] + 0.026 * lift - 0.014 * max(0, brow))

    def flour(self, B, f, x):
        for m in self.mats:
            B.put(m.node_tree, 'nodes["flour"].outputs[0].default_value', f, x)

    def show(self, B, f, on):
        for ob in self.all():
            B.put(ob, "hide_render", f, 0.0 if on else 1.0)

    def all(self):
        return [x for x in bpy.data.objects if x.name.startswith(self.n + "_")]


def gait(t, hip0, hip1, dur, yaw, speed=2.6, stride=0.34, lift=0.12, bob=0.035, lean=0.18, ground=0.0):
    """A run from hip0 to hip1 (on the floor plan) in dur seconds. Returns hip, up, feet, hands swing (local), tips."""
    x = K.clamp(t / dur)
    p = V(hip0).lerp(V(hip1), x)
    F = Matrix.Rotation(yaw, 3, "Z") @ V((0, -1, 0))
    X = Matrix.Rotation(yaw, 3, "Z") @ V((1, 0, 0))
    ph = t * speed * 2 * math.pi
    feet, tips = [], []
    for k, a in ((1, 0), (-1, math.pi)):
        c, s = math.cos(ph + a), math.sin(ph + a)
        feet.append(V((p.x, p.y, ground)) + X * k * 0.055 + F * stride * 0.5 * c + UP * max(0, -s) * lift)
        tips.append(-0.7 * max(0, -s) * (0.4 - 0.6 * c))
    h = V((p.x, p.y, ground + 0.37 + bob * abs(math.sin(ph)) - 0.02))
    up = (UP + F * lean + X * 0.04 * math.sin(ph)).normalized()
    top = h + up * (TORSO - 0.045)
    hands = [top + X * k * 0.16 + F * (0.05 - k * 0.17 * math.cos(ph)) - UP * (0.13 - 0.07 * abs(math.cos(ph))) for k in (1, -1)]
    return dict(hip=h, up=up, feet=feet, hands=hands, tip=tips, twist=0.18 * math.cos(ph))
