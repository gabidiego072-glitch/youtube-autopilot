"""What happens on every frame of "What if you were the size of an apple?"."""

import json
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from film3d.cocina import kitchen as C
from film3d.lib import kit as K
from film3d.lib import stick as T
from film3d.lib import studio as ST

V, ss, clamp, keys = Vector, K.ss, K.clamp, K.keys
H = Path(__file__).parent
FPS = 24
LEN = json.loads((H / "vo/len.json").read_text())
AMP = json.loads((H / "amp.json").read_text())
PAD = [0.95, 1.40, 1.25, 1.05, 0.50, 1.25, 2.10, 1.32, 1.45, 0.90, 0.95, 0.80, 2.00]
SAY = [0.05, 0.10, 0.45, 0.10, 0.10, 0.15, 1.45, 0.10, 0.95, 0.10, 0.10, 0.45, 0.55]  # when each line starts in its shot
SHOTS, _a = [], 0
for _l, _p in zip(LEN, PAD):
    _n = round((_l + _p) * FPS)
    SHOTS.append((_a, _n))
    _a += _n
FRAMES = _a
PH = np.load(H / "phys.npz")
HIT, PUSH = int(PH["hit"]), 10
JUMP = SAY[4] + LEN[4] - 0.36  # "JUMP!": the moment she lands on the handle
BONG = SAY[5] + LEN[5] - 0.16  # "PAN!"
POOF = 0.30
TIP = 1.00  # shot 7: when Max leans on the first biscuit
G = 26.0
WHITE = V((0, 0, 1))


def amp(i, t):
    k = (t - SAY[i]) * 30
    a = AMP[i]
    return a[int(k)] if 0 <= k < len(a) else 0.0


def talk(i, t, rest="grin", ro=1.0, **kw):
    """The mouth that says line i, and the resting mouth before and after."""
    if SAY[i] - 0.04 < t < SAY[i] + LEN[i] + 0.05:
        a = amp(i, t)
        return dict(mouth="oh" if int((t - SAY[i]) * 6.5) % 3 == 2 and a > 0.35 else "grin", open=0.18 + 0.95 * a, **kw)
    return dict(mouth=rest, open=ro, **kw)


def blink(t, *at):
    return max([0.0] + [1 - abs(t - a) / 0.085 for a in at if abs(t - a) < 0.085])


def spoon_pt(a, d, h=0.0):
    """Point of the spoon at a distance d of the pivot (+ towards its bowl), h above it."""
    c, s = math.cos(a), math.sin(a)
    return C.PIVOT + V((0, 0, C.PIV_H)) + V((c, 0, -s)) * d + V((s, 0, c)) * h


def fly(p0, p1, dur, t, g=G):
    v = (p1 - p0) / dur + V((0, 0, 0.5 * g * dur))
    return p0 + v * t - V((0, 0, 0.5 * g * t * t))


def dirv(yaw):
    return V((math.sin(yaw), -math.cos(yaw), 0))


def crumbs(n, mat, r, seed):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        s = rnd.uniform(0.4, 1.3) * r
        o = K.ball(f"cr{seed}_{i}", s, (0, 0, -30), mat, seg=8)
        out.append((o, s, V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.uniform(0.6, 1.8)))))
    return out


def cloud():
    """A puff of flour: one ball of volume whose edge is broken by noise."""
    o = K.ball("puff", 1.0, (0, 0, -40), K.mat("tmp", "#ffffff"), seg=24)
    m = bpy.data.materials.new("puff")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc, ln, nz, mr, out, vo = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange"), N("ShaderNodeOutputMaterial"), N("ShaderNodeVolumePrincipled")
    ln.operation = "LENGTH"
    L(tc.outputs["Object"], ln.inputs[0])
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Roughness"].default_value = 2.3, 5, 0.62
    L(tc.outputs["Object"], nz.inputs["Vector"])
    t = N("ShaderNodeValue")
    t.name = "time"
    L(t.outputs[0], nz.inputs["W"])
    d = N("ShaderNodeValue")
    d.name = "dens"
    a = N("ShaderNodeMath")  # noise * 1.5 - radius
    a.operation = "MULTIPLY_ADD"
    a.inputs[1].default_value = 1.7
    s = N("ShaderNodeMath")
    s.operation = "MULTIPLY"
    s.inputs[1].default_value = -1.0
    L(ln.outputs["Value"], s.inputs[0])
    L(nz.outputs["Fac"], a.inputs[0])
    L(s.outputs[0], a.inputs[2])
    L(a.outputs[0], mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value = 0.05, 0.45
    k = N("ShaderNodeMath")
    k.operation = "MULTIPLY"
    L(mr.outputs[0], k.inputs[0])
    L(d.outputs[0], k.inputs[1])
    L(k.outputs[0], vo.inputs["Density"])
    vo.inputs["Color"].default_value = (0.97, 0.96, 0.94, 1)
    vo.inputs["Anisotropy"].default_value = 0.2
    e = N("ShaderNodeMath")
    e.operation = "MULTIPLY"
    e.inputs[1].default_value = 0.42  # the light that would bounce around inside
    L(k.outputs[0], e.inputs[0])
    L(e.outputs[0], vo.inputs["Emission Strength"])
    vo.inputs["Emission Color"].default_value = (1.0, 0.96, 0.90, 1)
    L(vo.outputs[0], out.inputs["Volume"])
    o.data.materials[0] = m
    return o, nt


def animate(r, who, cam, only=None):
    B = K.Bake()
    M_, Z_, K_ = who["max"], who["zoe"], who["baker"]
    flour = crumbs(130, bpy.data.materials["flour"], 0.019, 1)
    cake = crumbs(60, K.mat("crumb", "#4a2616", 0.8, bump=(30, 0.5)), 0.034, 2)
    puff, pnt = cloud()
    rope = None
    _ = rope
    lights = {n: bpy.data.objects[n].data.energy for n in ("room", "sky", "sun")}
    top = lambda x, y: C.CAKE + V((x, y, C.surface(r, x, y)))  # noqa: E731
    berry0 = top(0, 0.05) - V((0, 0, 0.03))

    def world(f, a_spoon=C.A_REST, sp=True, apple=None, aq=None, phys=None, lift=0.0, dim=1.0, key=None, ke=120, puffs=None, pan=0.0, hole=0.0, berry=None, bq=None, wob=0.0):
        s = r["spoon"]
        z = max(C.PIV_H, C.ARM_H * math.sin(-a_spoon))
        B.put(s, "location", f, C.PIVOT + V((0, 0, z)))
        B.put(s, "rotation_euler", f, (0, a_spoon, 0))
        B.put(bpy.data.objects["bigspoon"], "hide_render", f, 0.0 if sp else 1.0)
        ap = apple if apple is not None else (V((3.05, -2.75, 0.585)) if f <= SHOTS[2][0] + SHOTS[2][1] else V((5.1, -1.5, 0.585)) if f <= SHOTS[11][0] else V((1.2, -3.0, 0.585)))
        B.put(r["apple"], "location", f, ap)
        B.put(r["apple"], "rotation_quaternion", f, aq or Quaternion((0, 1, 0), 0.4))
        k = clamp(phys if phys is not None else 0, 0, len(PH["loc"]) - 1)
        i, u = int(k), k - int(k)
        j = min(i + 1, len(PH["loc"]) - 1)
        for q, o in enumerate(r["bis"] + [r["lemon"]]):
            a, b = Quaternion(PH["quat"][i, q]), Quaternion(PH["quat"][j, q])
            if a.dot(b) < 0:
                b.negate()
            qq = a.slerp(b, u)
            if q == len(r["bis"]):
                qq = qq @ Quaternion((1, 0, 0), math.pi / 2)
            o.rotation_mode = "QUATERNION"
            B.put(o, "location", f, V(PH["loc"][i, q]).lerp(V(PH["loc"][j, q]), u))
            B.put(o, "rotation_quaternion", f, qq)
        B.put(r["cake"], "location", f, C.CAKE + V((0, 0, lift)))
        B.put(r["cake"], "rotation_euler", f, (0.02 * wob, 0.03 * wob, 0))
        B.put(r["berry"], "location", f, berry if berry is not None else berry0 + V((0, 0, lift)))
        B.put(r["berry"], "rotation_quaternion", f, bq or Quaternion((0, 1, 0), 0.0))
        for n, e in lights.items():
            B.put(bpy.data.objects[n].data, "energy", f, e * (dim if n != "sky" else 0.5 + 0.5 * dim))
        if key is not None:
            p, tg = key
            B.put(r["key"], "location", f, p)
            B.put(r["key"], "rotation_quaternion", f, (V(tg) - V(p)).to_track_quat("-Z", "Y"))
        B.put(r["key"].data, "energy", f, ke)
        B.put(r["pan"], "rotation_euler", f, (pan, 0, 0.5 * pan))
        B.put(r["heap"].id_data, 'key_blocks["hole"].value', f, hole)
        pp = puffs or (V((0, 0, -40)), 0.01, 0.0, 0.0)
        B.put(puff, "location", f, pp[0])
        B.put(puff, "scale", f, V((1, 1, 0.8)) * pp[1])
        B.put(puff, "hide_render", f, 0.0 if puffs else 1.0)
        B.put(pnt, 'nodes["dens"].outputs[0].default_value', f, pp[2])
        B.put(pnt, 'nodes["time"].outputs[0].default_value', f, pp[3])

    r["key"].rotation_mode = "QUATERNION"

    def burst(f, pool, org, t, sp=1.5, up=3.0, g=9.0, floor=None):
        """Bits thrown at t=0 from org."""
        for o, s, d in pool:
            if t < 0:
                B.put(o, "location", f, (0, 0, -30))
                continue
            p = org + V((d.x * sp, d.y * sp, d.z * up)) * t - V((0, 0, 0.5 * g * t * t))
            fl = floor(p) if floor else 0.0
            if p.z < fl + s * 0.5:
                p.z = fl + s * 0.5
            B.put(o, "location", f, p)

    def idle(f, *pools):
        for p in pools:
            for o, _s, _d in p:
                B.put(o, "location", f, (0, 0, -30))

    def off(f, *w):
        for x in w:
            x.show(B, f, False)

    def on(f, *w):
        for x in w:
            x.show(B, f, True)

    def view(f, loc, tgt, lens, fstop=5.6, focus=None, shake=0.03):
        ST.aim(B, cam, f, loc, tgt, lens, fstop * 0.55, focus, shake, FPS)

    def stand(p, yaw, w=0.075, lean=0.0, dip=0.0):
        """Feet, hip and spine of somebody standing at p."""
        x = Matrix.Rotation(yaw, 3, "Z") @ V((1, 0, 0))
        return dict(hip=V(p) + V((0, 0, 0.375 - dip)) - dirv(yaw) * lean * 0.12, yaw=yaw, up=WHITE + dirv(yaw) * lean, feet=(V(p) + x * w, V(p) - x * w))

    # ================================================================ 0 the apple rolls after Max
    a0, n0 = SHOTS[0]
    v = 3.35

    def apple_at(x):
        return V((x, -2.42 + 0.03 * math.sin(x * 2.2), 0.585 + 0.02 * abs(math.sin(x * 1.9)))), Quaternion((0, 0, 1), 0.10 * math.sin(x * 1.3)) @ Quaternion((0, 1, 0), (x + 9) / 0.585) @ Quaternion((1, 0, 0), 1.35)

    XA = -9.1  # where the apple starts
    for i in range(n0):
        f, t = a0 + 1 + i, i / FPS
        g = T.gait(t, (XA + 1.42, -2.55, 0), (XA + 1.42 + v * 3.2, -2.55, 0), 3.2, math.radians(84), 2.55, 0.62, 0.17, 0.05, 0.30)
        w = 0.35 + 0.25 * math.sin(t * 13)
        look_back = ss(t, 0.95, 1.15) - ss(t, 1.65, 1.85)
        hd = (-0.75 + 1.25 * 0 - 0.55 * look_back, -0.10 - 0.05 * math.sin(t * 16), 0.10 * math.sin(t * 16))
        g["hands"] = [g["hip"] + V((0.10, -k * -0.26, 0.42 + 0.10 * math.sin(t * 24 + k))) for k in (1, -1)] if look_back > 0.5 else g["hands"]
        M_.pose(B, f, yaw=math.radians(84), head=hd, face=dict(mouth="grit" if look_back < 0.5 else "oh", open=0.9 + w * 0.3, wide=1.05, look=(0.7 * look_back - 0.2, 0.1), lift=0.9, brow=-0.5, big=1.10), **g)
        ap, aq = apple_at(XA + v * 1.06 * t)
        off(f, Z_, K_)
        on(f, M_)
        M_.flour(B, f, 0)
        px = XA + 0.85 + v * t
        c = V((px + keys(t, [(0, 2.45), (n0 / FPS, 1.75)]), -4.75 + 0.22 * t, 0.42 + 0.10 * t))
        world(f, apple=ap, aq=aq, sp=False, key=(V((px + 1.8, -5.2, 2.6)), V((px, -2.4, 0.7))), ke=150)
        view(f, c, V((px + 0.02, -2.4, 0.86)), 31, 4.5, V((px + 0.6, -2.5, 0.7)), 0.05)
        idle(f, flour, cake)

    # ================================================================ 1 they stop it together
    a1, n1 = SHOTS[1]
    X1 = 0.6  # centre of the apple when it meets them
    for i in range(n1):
        f, t = a1 + 1 + i, i / FPS
        tm = 0.42  # contact
        if t < tm:
            x = X1 - v * (tm - t)
        else:
            u = t - tm
            x = X1 + 1.25 * (1 - math.exp(-2.6 * u)) - 0.16 * ss(u, 0.85, 1.25)
        ap, aq = apple_at(x)
        eff = ss(t, tm - 0.05, tm + 0.1) * (1 - ss(t, 1.65, 1.95))
        done = ss(t, 1.65, 1.95)
        fx = max(x, X1) if t < tm else x
        for w, y, s in ((M_, -2.50, 0), (Z_, -2.46, 1)):
            yaw = math.radians(-84 + 4 * s)
            fx = (max(x, X1) if t < tm else x) + 0.08 + 0.50 * s
            q = t * 21 + s * 2
            sl = eff * (1 - ss(t, 1.2, 1.6))
            base = V((fx + 1.06 + 0.08 * s, y, 0))
            ft = [base + V((0.10 + 0.13 * math.sin(q) * sl, -0.07, max(0, math.cos(q)) * 0.10 * sl)), base + V((-0.10 - 0.13 * math.sin(q) * sl, 0.07, max(0, -math.cos(q)) * 0.10 * sl))]
            lean = 0.55 * eff + 0.12 * done
            hip = V((fx + 0.99 + 0.04 * s - 0.10 * done, y, 0.34 - 0.03 * eff - 0.05 * done + 0.012 * math.sin(q * 2) * eff))
            hnd = [V((fx + 0.50, y + 0.14 * k, 0.66 + 0.08 * k)) for k in (-1, 1)] if s == 0 else [V((fx + 0.62, y + 0.09 * k, 0.56 + 0.03 * k)) for k in (-1, 1)]
            if done > 0:
                rest = [hip + V((0.02, 0.24 * k, 0.22)) for k in (-1, 1)]
                hnd = [a.lerp(b, done) for a, b in zip(hnd, rest)]
            if t < tm:
                hnd = [V((fx + 0.86, h.y, 0.72)) for h in hnd]
            hd = (0.62 if s == 0 else 0.70, 0.05 + 0.25 * done * (1 if s == 0 else 0.4), 0.10 * math.sin(t * 5 + s))
            if s == 0:
                fc = talk(1, t, "grit" if done < 0.5 else "oh", 0.8, look=(0.1, 0.1), brow=0.5 * eff - 0.4, lift=0.4, big=1.05, blink=blink(t, 1.9))
            else:
                fc = dict(mouth="grit" if done < 0.6 else "grin", open=0.9, look=(0.3 - 0.8 * done, 0.0), brow=0.8 * eff, lift=0.2 + 0.5 * done, blink=blink(t, 0.3, 1.8))
            w.pose(B, f, hip, yaw, WHITE + dirv(yaw) * lean, ft, hnd, hd, fc, palm=(V((-0.3, 0, 1)),) * 2 if eff > 0.5 else None)
        on(f, M_, Z_)
        off(f, K_)
        world(f, apple=ap, aq=aq, sp=False, key=(V((3.2, -5.4, 2.6)), V((1.8, -2.4, 0.7))), ke=150)
        c = V((x + 1.05 + 0.35 * ss(t, 0, 2), -5.55 + 0.65 * ss(t, 0.3, 1.8), 0.70))
        hitk = math.exp(-max(0, t - tm) * 7) * (t >= tm) * 0.05
        view(f, c + V((0, 0, hitk * math.sin(t * 60))), V((max(x, X1 - 0.5) + 1.08, -2.4, 1.00)), 26, 5.0, V((fx + 1.0, -2.6, 0.8)))
        idle(f, flour, cake)

    # ================================================================ 2 the cake
    a2, n2 = SHOTS[2]
    for i in range(n2):
        f, t = a2 + 1 + i, i / FPS
        for w, x, s in ((Z_, 4.45, 1), (M_, 5.45, 0)):
            yaw = math.radians(180 - 20 + 26 * s)
            st = stand((x, -2.05 + 0.1 * s, 0), yaw)
            bounce = 0.035 * abs(math.sin(t * 9 + s)) * ss(t, 1.3, 1.6)
            st["hip"].z += bounce
            pt = ss(t, 0.35, 0.6) if s else 0.0
            top_ = st["hip"] + V((0, 0, 0.23))
            hn = [None, None]
            if s:  # Zoe points
                hn[1] = (top_ + V((0.10, 0.05, -0.27))).lerp(top_ + V((0.24, 0.20, 0.22)), pt)
            else:  # Max's hands go to his head
                u = ss(t, 1.05, 1.35)
                hn = [(top_ + V((-0.14, 0, -0.27))).lerp(top_ + V((-0.185, 0.04, 0.27)), u), (top_ + V((0.14, 0, -0.27))).lerp(top_ + V((0.185, 0.04, 0.27)), u)]
            turn = -0.5 * (1 - ss(t, 0.0, 0.35)) + (0.9 * (ss(t, 0.45, 0.6) - ss(t, 1.2, 1.4)) if s else -0.5 * (1 - ss(t, 0.5, 0.8)))
            w.pose(B, f, head=(turn, -0.30 * ss(t, 0.7, 1.2), 0.08 * math.sin(t * 4 + s)), hands=hn, face=talk(2, t, "grin", 1.0, look=(0, 0.4), lift=0.8) if s else dict(mouth="oh", lift=1, big=1.12, look=(0, 0.5)), **st)
        on(f, M_, Z_)
        off(f, K_)
        u = ss(t, 0.35, n2 / FPS)
        world(f, sp=False, key=(V((6.6, -4.0, 4.6)), V((6.4, 1.0, 2.8))), ke=190)
        view(f, V((4.85 - 0.25 * u, -4.9 - 0.1 * u, 0.95 - 0.45 * u)), V((5.05 + 0.75 * u, 0.0, 1.35 + 1.05 * u)), 24, 7.0, V((5.3, -0.9 + 1.0 * u, 1.6)))
        idle(f, flour, cake)

    # ================================================================ 3 a spoon!
    a3, n3 = SHOTS[3]
    TH = SAY[3] + LEN[3] - 0.22  # THUNK on "spoon"
    for i in range(n3):
        f, t = a3 + 1 + i, i / FPS
        A0 = -1.72
        if t < TH:
            u = clamp((t - (TH - 0.62)) / 0.62)
            a = A0 + 0.08 * math.sin(t * 7) * (1 - u) + (C.A_REST - A0) * u**2.6
        else:
            q = t - TH
            a = C.A_REST - 0.30 * abs(math.sin(q * 11)) * math.exp(-5.5 * q)
        z = max(C.PIV_H, C.ARM_H * math.sin(-a))
        sp0 = lambda d, h, a=a, z=z: C.PIVOT + V((0, 0, z)) + V((math.cos(a), 0, -math.sin(a))) * d + V((math.sin(a), 0, math.cos(a))) * h  # noqa: E731
        push = ss(t, TH - 0.75, TH - 0.4)
        after = ss(t, TH + 0.05, TH + 0.35)
        yaw = math.radians(62 - 30 * after)
        st = stand((-0.02 + 0.10 * push, 0.72, 0), yaw, lean=0.35 * push * (1 - after), dip=0.03 * push)
        grab = [sp0(0.10, 0.10) + V((-0.02, -0.12, 0)), sp0(0.28, 0.10) + V((-0.02, -0.12, 0))]
        rest = [st["hip"] + V((0.30, 0.0, 0.18)), st["hip"] + V((-0.22, -0.05, 0.50))]
        if a > -1.2:
            grab = [st["hip"] + V((0.30, 0.06, 0.30)), st["hip"] + V((0.26, -0.18, 0.34))]
        hn = [g_.lerp(q_, after) for g_, q_ in zip(grab, rest)]
        Z_.pose(B, f, hands=hn, head=(-0.62 + 0.15 * after, 0.0, 0.08 * math.sin(t * 6)), face=talk(3, t, "grin", 1.0, look=(0.35, 0.05), lift=0.5, blink=blink(t, 0.7, TH + 0.05)), **st)
        hop = clamp((t - (TH - 0.10)) / 0.42)
        jz = 0.42 * 4 * hop * (1 - hop)
        px = 1.98 + 0.27 * ss(t, TH - 0.10, TH + 0.30)
        up = ss(t, TH - 0.55, TH - 0.35)
        st = stand((px, 0.35, 0), math.radians(-42 - 25 * up), lean=-0.25 * up)
        st["hip"].z += jz
        st["feet"] = [p + V((0, 0, jz * 1.15)) for p in st["feet"]]
        tq = st["hip"]
        hn = [tq + V((0.26, -0.10, 0.30 + 0.35 * up)), tq + V((-0.20, -0.16, 0.26 + 0.40 * up))] if up > 0.02 else [tq + V((0.20, -0.02, 0.05)), tq + V((-0.05, -0.18, 0.42))]
        M_.pose(B, f, hands=hn, head=(0.30, -0.15 * up + 0.05, 0.12 * (1 - up)), face=dict(mouth="oh" if up > 0.5 else "sad", open=1.1, lift=0.3 + 0.7 * up, brow=-0.5, look=(-0.6, 0.6 * up), big=1 + 0.15 * up, blink=blink(t, 0.5)), **st)
        on(f, M_, Z_)
        off(f, K_)
        sh = math.exp(-max(0, t - TH) * 9) * (t >= TH) * 0.07
        world(f, a, key=(V((1.4, -3.4, 2.9)), V((1.2, 0.6, 0.8))), ke=120)
        u = ss(t, 0, n3 / FPS)
        view(f, V((1.65 + 0.25 * u, -3.15 + 0.35 * u, 0.80 + sh * math.sin(t * 70))), V((1.20, 0.7, 1.20 - 0.08 * u)), 24.5, 5.0, V((0.9, 0.6, 0.8)))
        idle(f, flour, cake)

    # ================================================================ 4 three, two, one...
    a4, n4 = SHOTS[4]
    J0 = JUMP - 0.52
    for i in range(n4):
        f, t = a4 + 1 + i, i / FPS
        a = C.A_REST + (C.A_FIRE - C.A_REST) * clamp((t - JUMP) / 0.10)
        # Zoe
        p0, p1 = V((-0.62, 0.52, C.BOARD_TOP)), spoon_pt(C.A_REST, -0.70, 0.07)
        crouch = ss(t, J0 - 0.35, J0 - 0.1) * (1 - ss(t, J0 - 0.05, J0 + 0.05))
        if t < J0:
            p = p0
        elif t < JUMP:
            p = fly(p0, p1, JUMP - J0, t - J0, 30)
        else:
            p = spoon_pt(a, -0.70, 0.07)
        yaw = math.radians(48)
        st = stand(p, yaw, dip=0.13 * crouch + 0.10 * ss(t, JUMP - 0.02, JUMP + 0.08), lean=0.25 * crouch)
        air = float(J0 < t < JUMP)
        if air:
            st["feet"] = [q + V((0, 0, 0.12)) for q in st["feet"]]
        cnt = int(clamp((t - SAY[4]) / 0.42, 0, 2.99))
        h_ = st["hip"]
        hn = [h_ + V((0.26, 0.02, 0.62)), h_ + V((-0.24, 0.0, 0.60))] if t > J0 - 0.02 else [h_ + V((0.24, -0.10, 0.42 + 0.06 * math.sin(cnt * 2 + t * 9))), h_ + V((-0.18, -0.04, 0.02 - 0.1 * crouch))]
        Z_.pose(B, f, hands=hn, head=(-0.42, 0.1 * crouch, 0.10 * math.sin(t * 7.5)), face=talk(4, t, "grin", 1.1, look=(0.35, -0.3), brow=0.45, lift=0.2), **st)
        # Max on the bowl of the spoon
        p = spoon_pt(a, 1.52, 0.10)
        if t > JUMP + 0.09:
            p = p + V((4.5, 0.4, 15.0)) * (t - JUMP - 0.09)
        shiver = 0.012 * math.sin(t * 55)
        st = stand(p + V((shiver, 0, 0)), math.radians(-24), w=0.09, dip=0.05 + 0.10 * ss(t, J0, JUMP) + 0.05 * clamp((t - JUMP) / 0.1))
        h_ = st["hip"]
        fl = t > JUMP
        hn = [h_ + V((0.16, -0.12, 0.42 + 0.02 * math.sin(t * 50))), h_ + V((-0.16, -0.12, 0.42 - 0.02 * math.sin(t * 50)))] if not fl else [h_ + V((0.18, 0, 0.0)), h_ + V((-0.18, 0, 0.0))]
        M_.pose(B, f, hands=hn, head=(0.25 * math.sin(t * 3) if t < J0 else -0.2, 0.05, 0), face=dict(mouth="grit" if t < JUMP - 0.1 else "oh", open=0.9, wide=1.0 + 0.08 * math.sin(t * 40), look=(keys(t, [(0, -0.2), (0.4, -0.2), (0.55, -1.0), (0.95, -1.0), (1.1, 0.1)]), 0.2), lift=0.8, brow=-0.8, big=1.08 + 0.12 * ss(t, J0, JUMP), blink=blink(t, 0.35, 1.2)), **st)
        on(f, M_, Z_)
        off(f, K_)
        world(f, a, key=(V((2.8, -2.9, 2.6)), V((1.4, 1.0, 0.9))), ke=110)
        u = ss(t, 0, JUMP)
        kick = ss(t, JUMP + 0.02, JUMP + 0.2)
        view(f, V((2.75 - 0.20 * u, -2.85 + 0.45 * u, 0.75)), V((0.86 + 0.08 * u, 1.1, 1.18 + 0.9 * kick)), 22.5 + 1.5 * u, 6.3, spoon_pt(C.A_REST, 1.4, 0.8).lerp(V((0.9, 0.8, 1.1)), 0.35))
        idle(f, flour, cake)

    # ================================================================ 5 over the cake and into the pan
    a5, n5 = SHOTS[5]
    P0, P1 = V((3.4, 1.0, 3.95)), V((11.2, 4.02, 3.10))
    for i in range(n5):
        f, t = a5 + 1 + i, i / FPS
        yaw = math.radians(62)
        if t < BONG:
            p = fly(P0, P1, BONG, t, 4.6)
            d = ((P1 - P0) / BONG + V((0, 0, 2.3 * BONG - 4.6 * t))).normalized()
            roll = 0.0
            up = (d * 0.9 + V((0, -0.05, 0.42))).normalized()
            fr = ss(t, BONG - 0.42, BONG - 0.25)
            up = up.lerp(V((-0.35, -0.55, 0.75)).normalized(), fr)
            side = V((0, 0, 1)).cross(d).normalized()
            hd = p + up * 0.27
            flap = math.sin(t * 34) * 0.12
            hn = [hd + d * 0.30 * (1 - fr) + side * 0.30 * -1 + V((0, 0, flap - 0.05)), hd + d * 0.30 * (1 - fr) + side * 0.30 + V((0, 0, -flap - 0.05))]
            hn = [h.lerp(hd + V((0.05, 0.28, 0.02)) + side * k * 0.22, fr) for h, k in zip(hn, (-1, 1))]
            ft = [p - up * 0.36 + side * k * (0.08 + 0.12 * fr) + V((0, 0.1 * fr, 0.06 * math.sin(t * 22 + k))) + d * 0.2 * fr for k in (-1, 1)]
            fc = talk(5, t, "oh", 1.0, look=(0.2 + 0.4 * fr, -0.2), lift=1.0, brow=-0.8 * fr, big=1.05 + 0.18 * fr)
            M_.pose(B, f, p, yaw, up, ft, hn, (-1.05 + 0.9 * fr, -0.35 * (1 - fr), 0.05 * math.sin(t * 9)), fc)
            pan = 0.0
            c = p + V((0.65, -2.9 - 0.7 * fr, 0.10))
            tg = p + V((0.22 + 0.4 * fr, 0.3, 0.02 - 0.75 * math.sin(math.pi * t / BONG)))
        else:
            q = t - BONG
            pan = 0.15 * math.sin(q * 11) * math.exp(-1.7 * q)
            slip = ss(q, 0.45, 1.0)
            p = V((P1.x, P1.y - 0.10 + 4.25 * math.sin(pan) - 0.75 * ss(q, 0.42, 0.55), P1.z - 0.15 - 1.3 * slip**2))
            vib = 0.03 * math.sin(q * 90) * math.exp(-6 * q)
            k = 1 - 0.0 * q
            up = V((0.05 * math.sin(q * 3), 0.02, 1))
            hc = p + V((0, 0, 0.27))
            hn = [hc + V((s * 0.36, 0.13, 0.17 + 0.1 * slip)) for s in (-1, 1)]
            ft = [p + V((s * 0.26 + vib, 0.10, -0.26)) for s in (-1, 1)]
            M_.pose(B, f, p + V((vib, 0, 0)), math.radians(0 if q > 0.42 else 180), up, ft, [hn[1], hn[0]] if q > 0.42 else hn, (0, 0.0, 0.25 * math.sin(q * 6)), dict(mouth="sad", look=(0.6 * math.cos(q * 16), 0.6 * math.sin(q * 16)), big=1.1, lift=0.3), squash=1.0)
            c = V((P1.x + 0.35, P1.y - 3.75, P1.z - 0.1)) + V((0.06, 0, 0.05)) * math.sin(q * 60) * math.exp(-8 * q)
            tg = V((P1.x, P1.y, P1.z - 0.05 - 0.2 * slip))
        if t >= BONG - 0.3:  # the camera settles
            u = ss(t, BONG - 0.3, BONG + 0.1)
            c0 = V((P1.x + 0.35, P1.y - 3.75, P1.z - 0.1))
            if t < BONG:
                c, tg = c.lerp(c0, u), tg.lerp(V((P1.x, P1.y, P1.z - 0.05)), u)
        on(f, M_)
        off(f, Z_, K_)
        world(f, C.A_FIRE, pan=pan, key=(p + V((1.0, -3.6, 1.6)), p), ke=120)
        view(f, c, tg, 25, 6.0, p, 0.05)
        idle(f, flour, cake)

    # ================================================================ 6 poof
    a6, n6 = SHOTS[6]
    for i in range(n6):
        f, t = a6 + 1 + i, i / FPS
        s0, s1 = V((-4.6, 0.7, 6.0)), V((-6.5, 1.0, 0.50))
        if t < POOF:
            u = t / POOF
            p = s0.lerp(s1, u**1.25)
            up = V((-0.45, 0, -0.9)) if u < 1 else WHITE
            M_.pose(B, f, p + V((0, 0, 0.35)), math.radians(20), up, [p + V((0.1, 0.1, 0.85 + 0.08 * math.sin(t * 60))), p + V((-0.05, -0.1, 0.75))], [p + V((-0.4, -0.1, 0.2)), p + V((0.3, -0.1, 0.0))], (0, -0.3, 0), dict(mouth="oh", open=1.2, big=1.2, lift=1, brow=-1))
            fl = 0.0
        else:
            q = t - POOF
            pop = K.spring(q, 0.62, 0.40, 1.0)
            z = -0.75 + 1.52 * pop
            shake = math.sin(q * 34) * (ss(q, 0.70, 0.78) - ss(q, 0.95, 1.12))
            h_ = V((-6.5, 0.98, z))
            sag = ss(q, 1.75, 2.0)
            hn = [h_ + V((0.32, -0.22, 0.24 - 0.02 * sag)), h_ + V((-0.32, -0.20, 0.24 - 0.02 * sag))]
            fc = talk(6, t, "sad", 1.0, look=(0.15 * math.sin(q * 1.5), 0.0), lift=0.2, brow=-0.5, blink=max(1 - ss(q, 1.00, 1.06), blink(q, 1.35, 1.95)))
            M_.pose(B, f, h_, math.radians(4), WHITE + V((0.03 * shake, 0, 0)), [h_ + V((0.1, 0, -0.38)), h_ + V((-0.1, 0, -0.38))], hn, (0.40 * shake, 0.02 + 0.10 * sag, 0.10 * sag), fc)
            fl = 1.0
        M_.flour(B, f, fl)
        on(f, M_)
        off(f, Z_, K_)
        q = t - POOF
        pf = None
        if q >= 0:
            pf = (V((-6.5, 0.85, 1.05 + 0.75 * (1 - math.exp(-1.6 * q)))), 0.7 + 1.35 * (1 - math.exp(-3.6 * q)) + 0.25 * q, 10.0 * math.exp(-2.6 * q), 0.55 * q)
        world(f, C.A_FIRE, hole=ss(t, POOF - 0.02, POOF + 0.08), puffs=pf, key=(V((-5.2, -3.0, 3.4)), V((-6.5, 1.0, 1.0))), ke=95)
        burst(f, flour, V((-6.5, 0.9, 0.9)), q, 1.25, 3.4, 9.0, lambda p: 0.72 if (p - C.BOWL).xy.length < 1.3 else 0.0)
        idle(f, cake)
        u = ss(t, 0.7, n6 / FPS)
        sh = math.exp(-max(0, q) * 8) * (q >= 0) * 0.08
        view(f, V((-6.25 - 0.10 * u, -3.4 + 1.65 * u, 2.0 - 0.10 * u + sh * math.sin(t * 65))), V((-6.5, 1.0, 1.42 + 0.10 * u)), 27, 5.6, V((-6.5, 0.85, 1.1)))

    # ================================================================ 7 don't touch the cookies
    a7, n7 = SHOTS[7]
    for i in range(n7):
        f, t = a7 + 1 + i, i / FPS
        k = PUSH + (t - TIP) * FPS - 1  # frame of the simulation
        # Max on the board
        p = V((-4.62, 0.92, C.BOARD_TOP))
        le = ss(t, 0.45, TIP)
        yaw = math.radians(40 + 15 * le)
        st = stand(p, yaw, lean=0.30 * le - 0.42 * ss(t, TIP + 0.12, TIP + 0.3), w=0.07)
        h_ = st["hip"]
        b0 = V(PH["loc"][int(clamp(k, 0, 95)), 0])
        tip_ = V((C.BIS_X[0] - 0.06, 1.05, C.BOARD_TOP + 0.62))
        sc_ = ss(t, TIP + 0.15, TIP + 0.32)
        hn = [(h_ + V((0.16, -0.1, 0.05))).lerp(tip_, le).lerp(h_ + V((0.21, -0.02, 0.56)), sc_), (h_ + V((-0.04, -0.17, 0.52 + 0.02 * math.sin(t * 20)))).lerp(h_ + V((-0.21, -0.02, 0.56)), sc_)]
        _ = b0
        M_.pose(B, f, hands=hn, head=(-0.42 + 0.9 * sc_, 0.05 * (1 - sc_), 0.18 * (1 - sc_)), face=dict(mouth="smile" if sc_ < 0.5 else "oh", open=1.1, look=(0.8 * sc_, 0), lift=0.2 + 0.8 * sc_, brow=-0.6 * sc_, big=1 + 0.15 * sc_, blink=blink(t, 0.3) if sc_ < 0.5 else 0), **st)
        M_.flour(B, f, 0.80)
        # Zoe, on the spoon
        th = max(0.0, (k + 1 - HIT) / FPS)
        a = C.A_REST + (C.A_FIRE - C.A_REST) * clamp(th / 0.125)
        p = spoon_pt(a, 1.50, 0.10)
        if th > 0.10:
            p = p + V((4.5, 0.3, 15.0)) * (th - 0.10)
        st = stand(p, math.radians(-46), w=0.08, dip=0.03)
        h_ = st["hip"]
        up = ss(t, 0.02, 0.2)
        see = ss(t, TIP + 1.0, TIP + 1.25)
        wv = 0.10 * math.sin(t * 17) * (1 - see)
        hn = [h_ + V((0.24, -0.04, 0.30 + 0.32 * up + wv - 0.1 * see)), h_ + V((-0.24, -0.08, 0.30 + 0.32 * up - wv - 0.1 * see))]
        Z_.pose(B, f, hands=hn, head=(-0.10 + 0.25 * see, 0.02 + 0.16 * see, 0.08 * math.sin(t * 8)), face=talk(7, t, "oh", 0.9, look=(-0.7, 0.1 - 0.4 * see), lift=0.9, brow=-0.6, big=1.05 + 0.13 * see), **st)
        on(f, M_, Z_)
        off(f, K_)
        world(f, a, phys=max(0, k), key=(V((keys(t, [(0.9, -4.4), (2.2, 0.8)]), -3.0, 3.4)), V((keys(t, [(0.9, -4.0), (2.2, 1.0)]), 1.2, 1.1))), ke=100)
        x = keys(t, [(0.0, -4.35), (TIP + 0.05, -4.20), (TIP + 1.02, -1.55), (TIP + 1.50, 0.55), (n7 / FPS, 0.95)])
        cx = keys(t, [(0.0, -5.05), (TIP + 0.05, -4.95), (TIP + 1.05, -2.0), (TIP + 1.55, 1.35), (n7 / FPS, 1.75)])
        d = keys(t, [(0.0, 2.85), (TIP + 0.05, 2.75), (TIP + 1.05, 2.85), (TIP + 1.5, 4.0), (n7 / FPS, 4.0)])
        view(f, V((cx, 1.2 - d, 1.62 - 0.30 * ss(t, 1.5, 2.2))), V((x + 0.15, 1.1, 1.36 - 0.25 * ss(t, 1.4, 2.0))), 25, 5.6, V((x + 0.1, 1.05, 1.2)))
        idle(f, flour, cake)

    # ================================================================ 8 the strawberry
    a8, n8 = SHOTS[8]
    LA = 0.62
    zl = V((-0.62, -0.28, 0))
    land = top(zl.x, zl.y)
    for i in range(n8):
        f, t = a8 + 1 + i, i / FPS
        b8 = berry0
        if t < LA:
            p = fly(V((4.75, 0.1, 4.75)), land + V((0, 0, 0.12)), LA, t, 16)
            an = -2 * math.pi * (1 - t / LA) * 1.0
            up = V((math.sin(-an), 0, math.cos(an)))
            side = V((0, 1, 0))
            fw = V((math.cos(an), 0, -math.sin(-an)))
            _ = fw
            ft = [p - up * 0.32 + side * k * 0.18 + V((0.1, 0, 0)) for k in (-1, 1)]
            hn = [p + up * 0.40 + side * k * 0.34 for k in (-1, 1)]
            Z_.pose(B, f, p, math.radians(90), up, ft, hn, (-0.5, -0.1, 0), dict(mouth="grin", open=1.3, lift=1, big=1.15, look=(0.3, 0)))
        else:
            q = t - LA
            dip = 0.19 * math.exp(-4 * q) * abs(math.cos(q * 9))
            go = ss(q, 0.22, 0.52)
            yaw = math.radians(60 - 42 * ss(q, 0.45, 0.75))
            spot = land.lerp(top(-0.50, -0.22), go) - V((0, 0, 0.03))
            st = stand(spot, yaw, w=0.09, dip=dip + 0.01, lean=0.22 * go * (1 - ss(q, 0.6, 0.9)))
            bob = 0.03 * abs(math.sin(q * 8)) * ss(q, 0.8, 1.0)
            st["hip"].z += bob
            h_ = st["hip"]
            pull = K.spring(q, 0.62, 0.35)
            b8 = berry0.lerp(h_ + V((0.42, -0.02, -0.20)), clamp(pull, 0, 1.1))
            b8.z += 0.10 * math.sin(math.pi * clamp((q - 0.62) / 0.3))
            free = [h_ + V((0.3, -0.05, 0.55)), h_ + V((-0.28, 0, 0.55))]
            hug = [b8 + V((0.02, -0.30, 0.46)), b8 + V((-0.22, -0.26, 0.28))]
            hn = [x_.lerp(y_, go) for x_, y_ in zip(free, hug)]
            Z_.pose(B, f, hands=hn, head=(-0.10 + 0.1 * math.sin(q * 5), -0.04, -0.14 * go + 0.06 * math.sin(q * 8)), face=talk(8, t, "grin", 1.0, look=(0.25 * go, -0.1), lift=0.7, blink=1.0 if 0.98 < q < 1.75 and q % 0.9 > 0.12 and q > 1.35 else blink(q, 0.3)), **st)
        on(f, Z_)
        off(f, M_, K_)
        bq = Quaternion((0, 1, 0), 0.0 if t < LA + 0.6 else 0.16 * math.sin((t - LA - 0.6) * 5) * math.exp(-(t - LA - 0.6)))
        world(f, C.A_FIRE, phys=95, berry=b8, bq=bq, wob=math.sin((t - LA) * 26) * math.exp(-(t - LA) * 5) if t > LA else 0, key=(V((6.9, -2.4, 5.2)), V((6.1, 1.1, 3.2))), ke=85)
        burst(f, cake, land + V((0, 0, 0.05)), t - LA, 0.95, 2.6, 13.0, lambda p: C.CAKE.z + C.surface(r, p.x - C.CAKE.x, p.y - C.CAKE.y))
        idle(f, flour)
        u = ss(t, 0.1, n8 / FPS)
        sh = math.exp(-max(0, t - LA) * 9) * (t >= LA) * 0.06
        view(f, V((6.55 - 0.20 * u, -2.75 + 1.05 * u, 3.40 + sh * math.sin(t * 66))), V((5.98 + 0.10 * u, 1.05, 3.24)), 28, 6.3, V((5.95, 0.95, 3.1)))

    # ================================================================ 9 thud... thud... the light goes
    zs, ms = V((-0.58, -0.30, 0)), V((0.50, -0.34, 0))
    a9, n9 = SHOTS[9]
    ez = top(ms.x, ms.y)
    TH9 = (0.95, 1.50, 2.05)
    b9 = top(0.0, 0.10) + V((0, 0, -0.03))

    def thud(t):
        return sum(math.sin((t - a) * 55) * math.exp(-(t - a) * 8) for a in TH9 if t >= a)

    for i in range(n9):
        f, t = a9 + 1 + i, i / FPS
        climb = ss(t, 0.0, 0.75)
        fear = ss(t, 0.95, 1.15)
        th = thud(t) * 0.035
        # Max comes up over the edge, pulled by one hand
        pm = V((ez.x + 0.35, ez.y - 0.55, ez.z - 0.80)).lerp(ez, climb) + V((0, 0, 0.16 * math.sin(math.pi * climb)))
        yaw = math.radians(-55 * (1 - climb) - 10)
        st = stand(pm, yaw, w=0.08, lean=0.45 * (1 - climb))
        st["hip"].z += th
        zp = top(zs.x + 0.62 * (1 - ss(t, 0.7, 0.95)), zs.y)
        hz = zp + V((0, 0, 0.375))
        grip = (hz + V((0.30, -0.16, 0.22))).lerp(st["hip"] + V((-0.22, -0.08, 0.30)), 0.5)
        h_ = st["hip"]
        face_h = [h_ + V((0.15, -0.20, 0.42)), h_ + V((-0.13, -0.20, 0.42))]
        rel = ss(t, 0.70, 0.90)
        hn = [(h_ + V((0.24, -0.1, 0.16))).lerp(face_h[0], fear), grip.lerp(h_ + V((-0.24, -0.02, 0.05)), rel).lerp(face_h[1], fear)]
        M_.pose(B, f, hands=hn, head=(-0.45 * (1 - rel) + 0.10 * fear, -0.32 * fear, 0.05), face=dict(mouth="grin" if fear < 0.5 else "grit", open=0.9, wide=1 + 0.06 * math.sin(t * 45) * fear, look=(0, 0.6 * fear), lift=0.4 + 0.6 * fear, brow=-0.7 * fear, big=1 + 0.16 * fear, blink=blink(t, 0.85)), **st)
        M_.flour(B, f, 0.62)
        st = stand(zp, math.radians(50 * (1 - ss(t, 0.75, 1.0)) - 2), w=0.09, lean=-0.35 * (1 - climb))
        st["hip"].z += th
        h_ = st["hip"]
        hn = [grip.lerp(h_ + V((0.24, -0.02, 0.05)), rel).lerp(h_ + V((0.20, -0.17, 0.36)), fear), (h_ + V((-0.24, 0.05, 0.25))).lerp(h_ + V((-0.13, -0.20, 0.40)), fear)]
        Z_.pose(B, f, hands=hn, head=(-0.5 * (1 - rel), -0.32 * fear, -0.06), face=dict(mouth="grin" if fear < 0.5 else "oh", open=0.8, look=(0.1, 0.6 * fear), lift=0.4 + 0.6 * fear, brow=-0.7 * fear, big=1 + 0.14 * fear), **st)
        on(f, M_, Z_)
        off(f, K_)
        dim = 1 - 0.72 * ss(t, 1.0, 1.9)
        world(f, C.A_FIRE, phys=95, berry=b9 + V((0, 0, th)), dim=dim, wob=thud(t) * 0.25, key=(V((6.9, -2.6, 5.2)), V((6.4, 1.0, 3.0))), ke=95 * dim)
        u = ss(t, 0.7, n9 / FPS)
        view(f, V((6.60, -2.55 + 0.45 * u, 3.15 - 0.15 * u + th * 0.8)), V((6.40, 1.0, 3.20 + 0.07 * u)), 25, 6.3, V((6.4, 0.95, 3.1)))
        idle(f, flour, cake)

    # ================================================================ 10 cake toppers
    a10, n10 = SHOTS[10]
    zt, mt = top(zs.x, zs.y), top(ms.x, ms.y)

    def pose_toppers(f, t, lift=0.0, tremble=1.0, k=1.0, zf=None, mf=None, sway=0.0, zh=None, mh=None):
        """The two stiff as sugar dolls: Max with his arms up like a dancer, Zoe curtsying with the strawberry."""
        q = 0.006 * tremble
        up = V((sway, 0, 1)).normalized()
        L = V((0, 0, lift))
        st = stand(mt + L + V((q * math.sin(t * 61), 0, 0)), math.radians(-6), w=0.045)
        st["up"] = up
        h_ = st["hip"]
        hn = [h_ + V((0.27, -0.05, 0.62)), h_ + V((-0.22, -0.12, 0.10))]
        lo = [h_ + V((0.15, -0.20, 0.42)), h_ + V((-0.13, -0.20, 0.42))]
        hn = [a_.lerp(b_, k) for a_, b_ in zip(lo, hn)]
        if k > 0.9:  # one leg up, like a ballet dancer
            st["feet"][0].z += 0.0
            st["feet"] = (st["feet"][0] + V((0.10, 0.10, 0.17)), st["feet"][1] + V((0.05, 0, 0)))
        M_.pose(B, f, hands=hn, head=(0.0, -0.06, 0.10 * k), face=mf or dict(mouth="grin", open=0.85, look=(0, 0.1)), **(st | (mh or {})))
        M_.flour(B, f, 0.62)
        st = stand(zt + L + V((q * math.sin(t * 57 + 1), 0, 0)), math.radians(8), w=0.06)
        st["up"] = up
        h_ = st["hip"]
        hn = [h_ + V((0.25, -0.12, 0.10)), h_ + V((-0.27, -0.05, 0.62))]
        lo = [h_ + V((0.20, -0.17, 0.36)), h_ + V((-0.13, -0.20, 0.40))]
        hn = [a_.lerp(b_, k) for a_, b_ in zip(lo, hn)]
        if k > 0.9:
            st["feet"] = (st["feet"][0] + V((-0.05, 0, 0)), st["feet"][1] + V((-0.10, 0.10, 0.17)))
        Z_.pose(B, f, hands=hn, head=(0.0, -0.06, -0.10 * k), face=zf or dict(mouth="smile", look=(0, 0.1)), **(st | (zh or {})))

    for i in range(n10):
        f, t = a10 + 1 + i, i / FPS
        T1 = SAY[10] + LEN[10] - 0.12
        k = K.spring(t, T1 - 0.05, 0.30)
        said = t > T1
        mf = talk(10, t, "grin", 0.8, look=(-0.7 * (t < 0.7) + (0.9 * math.sin((t - T1) * 5) if said else 0), 0.1), lift=0.9, brow=-0.3, big=1.10, blink=0)
        zf = dict(mouth="oh" if not said else "grin", open=0.8, look=(0.8 * (t < 0.7) - (0.9 * math.sin((t - T1) * 5) if said else 0), 0.1), lift=0.9, brow=-0.4, big=1.10)
        if not said:
            tn = 0.55 * math.sin(clamp(t / T1) * math.pi)
        else:
            tn = 0
        pose_toppers(f, t, 0, 1.0 if said else 0.3, clamp(k, 0, 1.08), zf, mf)
        _ = tn
        on(f, M_, Z_)
        off(f, K_)
        u = ss(t, 0, n10 / FPS)
        world(f, C.A_FIRE, phys=95, berry=b9, dim=0.28 + 0.5 * ss(t, T1, T1 + 0.4), key=(V((6.6, -2.2, 4.9)), V((6.4, 1.0, 3.2))), ke=60 + 45 * ss(t, T1, T1 + 0.4))
        view(f, V((6.45, -2.10 + 0.40 * u, 3.12)), V((6.38, 1.0, 3.30)), 27, 5.6, V((6.4, 0.9, 3.2)))
        idle(f, flour, cake)

    # ================================================================ 11 the baker
    root = K_.root
    S = 8.0
    a11, n11 = SHOTS[11]
    for i in range(n11):
        f, t = a11 + 1 + i, i / FPS
        inn = K.spring(t, 0.05, 0.55, 0.9)
        zf = dict(mouth="smile", look=(0, 0.1), big=1.05)
        pose_toppers(f, t, 0, 1.6, 1.0, zf, zf)
        R = V((6.45, -9.6 + 2.35 * inn, -1.75 + 0.25 * inn))
        B.put(root, "location", f, R)
        lc = lambda p: (V(p) - R) / S  # noqa: E731
        hip = V((0, 0, 0.37))
        tilt = 0.16 * math.sin((t - 0.4) * 2.6)
        ch = [lc(V((6.45 + 1.62, -5.7 + 0.1 * math.sin(t * 5), 2.45))), lc(V((6.45 - 1.62, -5.7, 2.45 + 0.1 * math.sin(t * 5))))]
        K_.pose(B, f, hip, math.pi, WHITE + V((0, 0.30, 0)), ((0.1, 0, 0), (-0.1, 0, 0)), ch, (0, 0.18, tilt), talk(11, t, "grin", 1.1, look=(0.45 * math.sin(t * 3.2), -0.35), lift=0.9, big=1.06, blink=blink(t, 0.55, 1.9)), palm=(V((0, 0.3, 1)),) * 2)
        on(f, M_, Z_, K_)
        world(f, C.A_FIRE, phys=95, berry=b9, dim=0.75, key=(V((8.3, -1.2, 6.6)), V((6.4, -6.5, 3.2))), ke=520)
        u = ss(t, 0, n11 / FPS)
        view(f, V((6.70 - 0.25 * u, 4.35, 3.95 - 0.05 * u)), V((6.42, -3.0, 3.95)), 25, 9.0, V((6.4, -4.6, 3.9)), 0.02)
        idle(f, flour, cake)

    # ================================================================ 12 up, up and away
    a12, n12 = SHOTS[12]
    for i in range(n12):
        f, t = a12 + 1 + i, i / FPS
        lift = 1.5 * ss(t, 0.35, n12 / FPS + 0.6) * 1.35
        sway = 0.10 * math.sin((t - 0.35) * 4.6) * ss(t, 0.35, 0.7)
        hold = ss(t, 0.40, 0.62)
        ask = t > SAY[12] - 0.1
        L = V((0, 0, lift))
        bb = b9 + L
        # Max lets go of the pose, holds on to the strawberry and asks
        p = mt + L
        st = stand(p, math.radians(-6 - 16 * hold), w=0.09, dip=0.05 * hold)
        st["up"] = V((sway * 1.6, 0, 1))
        h_ = st["hip"]
        hn = [(h_ + V((0.27, -0.05, 0.62))).lerp(h_ + V((0.25, -0.24, 0.34 + 0.05 * math.sin(t * 9))), hold), (h_ + V((-0.22, -0.12, 0.10))).lerp(bb + V((0.27, -0.16, 0.50)), hold)]
        M_.pose(B, f, hands=hn, head=(0.05, -0.05, 0.10 - 0.18 * hold + sway), face=talk(12, t, "grit" if not ask else "grin", 1.0, look=(0, 0.05), lift=0.7, big=1.08, blink=blink(t, 2.05)), **st)
        M_.flour(B, f, 0.62)
        p = zt + L
        st = stand(p, math.radians(8 + 14 * hold), w=0.10, dip=0.05 * hold)
        st["up"] = V((sway * 1.6, 0, 1))
        h_ = st["hip"]
        bite = ss(t, 1.0, 1.2)
        hn = [(h_ + V((0.25, -0.12, 0.10))).lerp(bb + V((-0.20, -0.22, 0.22)), hold), (h_ + V((-0.27, -0.05, 0.62))).lerp(bb + V((-0.24, -0.02, 0.52)), hold)]
        Z_.pose(B, f, hands=hn, head=(-0.12 + 0.22 * bite, 0.02 + 0.06 * bite * math.sin(t * 20), 0.10 * hold + sway + 0.12 * bite), face=dict(mouth="grit" if t < 1.0 else ("grin" if int(t * 7) % 2 else "smile"), open=0.9, look=(0.5 * bite, 0), lift=0.6, big=1.06, blink=1.0 if t > 1.3 else 0), **st)
        # the baker's hands under the stand
        R = V((6.4, -4.75, -2.95 + lift))
        B.put(root, "location", f, R)
        lc = lambda p: (V(p) - R) / S  # noqa: E731
        c = C.CAKE + L
        reach = ss(t, 0.0, 0.28)
        hh = [lc(c + V((s * (1.72 + 1.0 * (1 - reach)), -1.55 - 0.5 * (1 - reach), -0.30 - 0.6 * (1 - reach)))) for s in (1, -1)]
        K_.pose(B, f, (0, 0, 0.0), math.pi, WHITE, ((0.1, 0, -0.38), (-0.1, 0, -0.38)), hh, (0, 0, 0), dict(mouth="grin"), poles={"hL": V((1, -0.3, -0.7)), "hR": V((-1, -0.3, -0.7))}, palm=(V((-0.35, 1, 0.25)), V((0.35, 1, 0.25))))
        on(f, M_, Z_, K_)
        u = ss(t, 0.2, n12 / FPS)
        world(f, C.A_FIRE, phys=95, lift=lift, berry=bb, bq=Quaternion((0, 1, 0), sway * 0.8), wob=sway * 6, key=(V((6.8, -2.0, 5.1 + lift)), V((6.4, 1.0, 3.0 + lift))), ke=95)
        view(f, V((6.55 - 0.12 * u, -3.15 + 1.25 * u, 3.0 + 0.1 * u + lift * 0.95)), V((6.38, 1.0, 2.50 + 0.68 * u + lift)), 21 + 4 * u, 6.3, V((6.4, 0.9, 3.0 + lift)))
        idle(f, flour, cake)
    if only:  # nothing to skip: the whole film takes seconds to pose
        pass
    B.write([a + n for a, n in SHOTS])


_ = np
