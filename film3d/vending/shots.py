"""What happens on every frame of "What if you were stuck in a vending machine?"."""

import json
import math
import random
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

from film3d.lib import kit as K
from film3d.lib import stick as T
from film3d.lib import studio as ST
from film3d.vending import machine as C

V, ss, clamp, keys = Vector, K.ss, K.clamp, K.keys
H = Path(__file__).parent
FPS = 24
LEN = json.loads((H / "vo/len.json").read_text())
AMP = json.loads((H / "amp.json").read_text())
PAD = [0.75, 0.95, 1.05, 0.75, 1.55, 1.40, 1.50, 0.95, 0.95, 1.30, 1.55]
SAY = [0.05, 0.10, 0.20, 0.15, 0.10, 0.20, 0.55, 0.35, 0.55, 0.40, 0.35]  # when each line starts in its shot
SHOTS, _a = [], 0
for _l, _p in zip(LEN, PAD):
    _n = round((_l + _p) * FPS)
    SHOTS.append((_a, _n))
    _a += _n
FRAMES = _a
UP = V((0, 0, 1))
S = 10.0  # the size of the worker
A, B_, C_, D_, E_ = C.ROWS
BX = C.LANES[3]  # lane B4
LAND = 0.42  # shot 8: when they land on the soft toys
GRAB = 1.42  # shot 9: when the claw stops above them


def talk(i, t, rest="grin", ro=1.0, **kw):
    """The mouth that says line i, and the resting mouth before and after."""
    if SAY[i] - 0.04 < t < SAY[i] + LEN[i] + 0.05:
        k = (t - SAY[i]) * 30
        a = AMP[i][int(k)] if 0 <= k < len(AMP[i]) else 0.0
        return dict(mouth="oh" if int((t - SAY[i]) * 6.5) % 3 == 2 and a > 0.35 else "grin", open=0.18 + 0.95 * a, **kw)
    return dict(mouth=rest, open=ro, **kw)


def blink(t, *at):
    return max([0.0] + [1 - abs(t - a) / 0.085 for a in at if abs(t - a) < 0.085])


def dirv(yaw):
    return V((math.sin(yaw), -math.cos(yaw), 0))


def stand(p, yaw, w=0.075, lean=0.0, dip=0.0):
    x = Matrix.Rotation(yaw, 3, "Z") @ V((1, 0, 0))
    return dict(hip=V(p) + V((0, 0, 0.375 - dip)) - dirv(yaw) * lean * 0.12, yaw=yaw, up=UP + dirv(yaw) * lean, feet=(V(p) + x * w, V(p) - x * w))


def animate(r, who, cam, only=None):
    B = K.Bake()
    M_, Z_, W_ = who["max"], who["zoe"], who["tec"]
    rng = random.Random(3)
    spin = {k: (rng.uniform(-2.5, 2.5), rng.uniform(1.5, 4), rng.uniform(-0.6, 0.6)) for k in r["items"]}
    ride = r["new"]("crunkle", "ride")
    ride.rotation_mode = "QUATERNION"
    extra = [r["new"](("puffalo", "limey", "bubbloo", "spicyo", "kookoo", "crunkle", "chompo")[i % 7], f"rain{i}") for i in range(12)]
    far = V((0, 60, -40))

    def put(o, f, p, rot=None):
        B.put(o, "location", f, p)
        if rot is not None:
            B.put(o, "rotation_euler", f, rot)

    def world(f, adv=None, hide=(), row=None, lights=None, nocoil=(), key=None, ke=100, flap=0.0, hot=1.0, pile=True, claw=None, prong=0.0, rid=None, rain=None):
        """adv(i, j) -> how many places lane j of row i has moved forward and at which speed."""
        for (i, j), c in r["coil"].items():
            a, v = adv(i, j) if adv else (0, 0)
            B.put(c, "rotation_euler", f, (0, 2 * math.pi * a, 0))
            B.put(c, "location", f, (C.LANES[j], 0.35, C.ROWS[i] + 0.66) if (i, j) not in nocoil else far)
        for (i, j, k), (o, p, yaw, _s) in r["items"].items():
            a, v = adv(i, j) if adv else (0, 0)
            if (i, j, k) in hide:
                put(o, f, far)
                continue
            y = p.y - a * C.PITCH
            if y >= -0.02:
                put(o, f, (p.x, y, p.z + 0.015 * math.sin(a * 12.6 + k)), (0.03 * math.sin(a * 6.3), 0, yaw))
                continue
            q = (-0.02 - y) / max(v * C.PITCH, 0.05)  # seconds since it tipped over the edge
            s = spin[i, j, k]
            th = -min(1.1, 4.5 * q) - s[1] * max(0, q - 0.25)
            put(o, f, (p.x + s[2] * 0.4 * q, max(-0.62, -0.02 - 1.5 * q), p.z - 0.15 * q - 11.0 * max(0, q - 0.06) ** 2), (-th * 0.9, s[2] * q * 2, yaw + s[0] * q))
        L = dict(strip=1.0, front=1.0, tray=1.0, day=0.0, claw=1.0)
        L.update(lights or {})
        for n, o in r["L"].items():
            g = L["day"] if n == "day" else L["strip"] if n.startswith("strip") else L["claw"] if n.startswith("cl") else L[n]
            B.put(o.data, "energy", f, (900 if n == "day" else o["e0"]) * g)
        if key:
            B.put(r["key"], "location", f, key[0])
            B.put(r["key"], "rotation_quaternion", f, (V(key[1]) - V(key[0])).to_track_quat("-Z", "Y"))
        B.put(r["key"].data, "energy", f, ke if key else 0)
        B.put(r["flap"], "rotation_euler", f, (flap, 0, 0))
        B.put(r["tag"].node_tree, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', f, hot)
        B.put(r["claw"], "location", f, claw or C.CL + V((0, 0, 8)))
        for q in r["prongs"]:
            B.put(q, "rotation_euler", f, (0, prong, 0))
        put(ride, f, rid[0] if rid else far)
        B.put(ride, "rotation_quaternion", f, rid[1] if rid else (1, 0, 0, 0))
        for i, o in enumerate(extra):
            p = rain(i) if rain else None
            put(o, f, p[0] if p else far, p[1] if p else (0, 0, 0))

    def view(f, loc, tgt, lens, fstop=5.6, focus=None, shake=0.03):
        ST.aim(B, cam, f, loc, tgt, lens, fstop * 0.55, focus, shake, FPS)

    def show(f, *w):
        for x in (M_, Z_, W_):
            x.show(B, f, x in w)

    def worker(f, t, root, hip=(0, 0, 0.37), up=None, hands=(None, None), head=(0, 0, 0), face=None, palm=None, poles=None):
        root = V(root)
        B.put(W_.root, "location", f, root)
        lc = [None if h is None else (V(h) - root) / S for h in hands]
        W_.pose(B, f, hip, math.pi, up or UP, ((0.1, 0, 0), (-0.1, 0, 0)), lc, head, face, palm=palm, poles=poles)

    def still(i, j):
        return (0, 0)

    def after(i, j):  # from shot 4 on everything has moved
        return (2.0 if (i, j) == (1, 3) else 0.0, 0)

    def jit(t, a, w=60.0):
        return V((a * math.sin(t * w), a * math.sin(t * w * 1.13 + 1), 0))

    # ================================================================ 0 the coil turns and Max is the next product
    a0, n0 = SHOTS[0]
    d0 = n0 / FPS

    def b4(t):  # how far lane B4 has moved
        return 0.20 + 0.33 * t

    for i in range(n0):
        f, t = a0 + 1 + i, i / FPS
        y = C.Y0 + C.PITCH - 0.20 - b4(t) * 0.95
        q = t * 17
        slip = [max(0, math.sin(q)) * 0.09, max(0, -math.sin(q)) * 0.09]
        st = stand((BX, y, B_), 0.0, lean=-0.34 + 0.05 * math.sin(q), dip=0.05)
        st["feet"] = (V((BX + 0.13, y - 0.16 - 0.10 * math.cos(q), B_ + slip[0])), V((BX - 0.13, y - 0.16 + 0.10 * math.cos(q), B_ + slip[1])))
        h = st["hip"]
        hn = [h + V((0.40, -0.08 + 0.05 * math.sin(q), 0.34)), h + V((-0.40, -0.08 - 0.05 * math.sin(q), 0.34))]
        look = 0.8 * math.sin(t * 3.1)
        M_.pose(B, f, hands=hn, head=(0.30 * math.sin(t * 3.1), 0.06, 0.08 * math.sin(q)), face=dict(mouth="grit" if 0.75 < t < 1.5 else "oh", open=1.15, look=(look, -0.2), lift=1.0, brow=-0.7, big=1.15), **st)
        show(f, M_)
        world(f, lambda a, b: (b4(t), 0.33) if (a, b) == (1, 3) else (0, 0), hide=((1, 3, 0), (1, 3, 1)), hot=1.5 + 1.5 * math.sin(t * 9), key=(V((BX - 1.4, -3.9, B_ + 2.0)), V((BX, 0.2, B_ + 0.6))), ke=75, lights=dict(front=0.7))
        u = ss(t, 0, d0)
        view(f, V((BX + 0.35 - 0.3 * u, -2.75 + 0.75 * u, B_ + 0.92)), V((BX + 0.02, 0.3, B_ + 0.64)), 30, 5.0, V((BX, y - 0.1, B_ + 0.8)))

    # ================================================================ 1 that's ME!
    a1, n1 = SHOTS[1]
    d1 = n1 / FPS
    OFF = SAY[1] + LEN[1] + 0.10  # he slips
    for i in range(n1):
        f, t = a1 + 1 + i, i / FPS
        adv = 0.20 + 0.33 * d0 + 0.20 * min(t, OFF)
        o = ss(t, OFF - 0.05, OFF + 0.35)
        y = 0.14 - 0.06 * t
        q = t * 15
        wb = math.sin(q)
        g = max(0, t - OFF)
        p = V((BX, y - 0.55 * o - 0.3 * g, B_ - 4.6 * g * g))
        st = stand(p, math.radians(18), lean=0.20 * math.sin(t * 7.0) + 0.75 * o, dip=0.05)
        st["feet"] = (V((BX + 0.10, y - 0.05, B_ + 0.05 * max(0, wb))) - V((0, 0.3 * o, 4.2 * g * g)), V((BX - 0.10, y + 0.02, B_ + 0.05 * max(0, -wb))) - V((0, 0.2 * o, 4.2 * g * g)))
        h = st["hip"] + st["up"].normalized() * 0.23
        hn = [h + V((0.27 * math.cos(q * 1.3) * 0.5 + 0.22, 0.05 * wb, 0.24 * math.sin(q * 1.3))), h + V((-0.22 - 0.13 * math.cos(q * 1.3 + 2), -0.05 * wb, 0.24 * math.sin(q * 1.3 + 2)))]
        pt = ss(t, SAY[1] + LEN[1] - 0.55, SAY[1] + LEN[1] - 0.35) * (1 - ss(t, OFF - 0.1, OFF))  # "ME": a thumb at himself
        hn[1] = hn[1].lerp(h + V((-0.03, -0.14, -0.02)), pt)
        dn = ss(t, 0.5, 0.75) * (1 - ss(t, 1.0, 1.2))
        M_.pose(B, f, hands=hn, head=(0.25 - 0.2 * dn, 0.45 * dn - 0.05, 0.06 * wb), face=talk(1, t, "oh", 1.25, look=(0.2, -0.9 * dn), lift=1, brow=-0.7, big=1.12), **st)
        show(f, M_)
        world(f, lambda a, b: (adv, 0.3) if (a, b) == (1, 3) else (0, 0), hide=((1, 3, 0), (1, 3, 1)), hot=1.5 + 1.5 * math.sin(t * 9), key=(V((BX + 0.9, -3.4, B_ + 2.4)), V((BX, -0.1, B_ + 0.7))), ke=80, lights=dict(front=0.6))
        u = ss(t, 0, d1)
        view(f, V((BX + 1.25 - 0.2 * u, -2.35 + 0.15 * u, B_ + 1.50 - 0.3 * u)), V((BX - 0.06, 0.0, B_ + 0.55 - 0.75 * o)), 27, 5.0, p + V((0, -0.1, 0.8)))

    # ================================================================ 2 grab my hand!
    a2, n2 = SHOTS[2]
    d2 = n2 / FPS
    CA = 0.26  # she catches him
    for i in range(n2):
        f, t = a2 + 1 + i, i / FPS
        ca = ss(t, CA - 0.14, CA)
        swing = 0.42 * math.sin((t - CA) * 5.2) * math.exp(-0.9 * max(0, t - CA)) * ca
        pull = ss(t, 1.25, d2 - 0.05)
        grip = V((BX - 0.50, -0.34, B_ - 0.04 + 0.42 * pull))
        # Zoe lies across the edge of lane B3
        zb = V((BX - 0.72, 0.38 + 0.12 * pull, B_))
        uz = V((0.30, -0.88 + 0.35 * pull, 0.22 + 0.55 * pull)).normalized()
        hz = zb + V((0, 0, 0.20 + 0.10 * pull))
        fz = (V((BX - 0.52, 0.78, B_ + 0.02)), V((BX - 0.98, 0.74 + 0.04 * math.sin(t * 20), B_ + 0.02)))
        hn = [grip + V((0, 0.02, 0.05)), grip + V((-0.05, 0.03, 0.02))]
        if t < CA:
            hn = [x + V((0.1, 0.1, 0.1)) * (1 - ca) for x in hn]
        Z_.pose(B, f, hz, math.radians(22), uz, fz, hn, (0.1, -0.85 + 0.45 * pull, 0.05 * math.sin(t * 9)), talk(2, t, "grit", 1.0, look=(0.35, -0.6), lift=0.5, brow=-0.2 + 0.9 * ss(t, 1.3, 1.5), big=1.05), poles={"hL": V((1, 0, -0.3)), "hR": V((-1, 0, -0.3))})
        um = V((-math.sin(swing), 0.0, math.cos(swing)))
        arm = 0.325
        hip = grip - um * (arm + 0.225) + V((0.05, -0.03, 0)) - UP * (1 - ca) * -0.35
        k1, k2 = math.sin(t * 16), math.sin(t * 16 + 2.2)
        xm = V((um.z, 0, -um.x))
        ft = [hip - um * (0.30 + 0.05 * k1) + xm * (0.10 + 0.05 * k2) + V((0, 0.10 * k1, 0)), hip - um * (0.30 - 0.05 * k1) - xm * (0.10 - 0.05 * k2) + V((0, -0.10 * k1, 0))]
        M_.pose(B, f, hip, math.radians(-6), um, ft, [hip + um * 0.42 + xm * 0.30 + V((0, 0, 0.06 * k2)), grip], (0.05, 0.10 - 0.35 * ss(t, 0.5, 0.8) + 0.6 * bell(t, 1.15, 0.3), 0.10), dict(mouth="oh" if t < 1.5 else "grit", open=1.1, look=(-0.3, 0.7 - 1.5 * bell(t, 1.15, 0.3)), lift=1, brow=-0.8, big=1.14))
        show(f, M_, Z_)
        adv = 0.20 + 0.33 * d0 + 0.20 * OFF + 0.05
        world(f, lambda a, b: (adv, 0) if (a, b) == (1, 3) else (0, 0), hide=((1, 3, 0), (1, 3, 1), (1, 2, 0)), key=(V((BX + 1.0, -3.6, B_ + 2.2)), V((BX - 0.3, -0.3, B_ - 0.3))), ke=90, lights=dict(front=0.6))
        u = ss(t, 0, d2)
        view(f, V((BX + 0.50, -2.75, B_ + 1.35 - 0.2 * u)), V((BX - 0.48, -0.25, B_ - 0.16 + 0.12 * u)), 28, 6.3, V((BX - 0.45, -0.4, B_ + 0.1)), 0.05)

    # ================================================================ 3 a hungry giant
    a3, n3 = SHOTS[3]
    d3 = n3 / FPS
    PRESS = [1.45 + 0.19 * q for q in range(8)]
    hide3 = {(1, j, k) for j in (1, 2, 3, 4) for k in range(C.NK)}
    for i in range(n3):
        f, t = a3 + 1 + i, i / FPS
        for w, x, s in ((M_, BX - 0.18, 0), (Z_, BX - 1.28, 1)):
            j = jit(t + s, 0.006 * ss(t, 0.4, 0.8))
            st = stand(V((x, 0.42, B_)) + j, math.radians(-14 + 30 * s), lean=-0.10 * ss(t, 0.3, 0.6), dip=0.02)
            h = st["hip"]
            hn = [h + V((0.20, -0.14, 0.18)), h + V((-0.20, -0.14, 0.18))]
            if s:
                hn[0] = h + V((0.36, 0.02, 0.28))
            else:
                hn[1] = h + V((-0.34, 0.02, 0.28))
            w.pose(B, f, hands=hn, head=(0.0, -0.18, 0.05 * math.sin(t * 3 + s)), face=dict(mouth="oh"), **st)
        inn = K.spring(t, 0.0, 0.6, 0.8)
        pr = max([0.0] + [math.exp(-(((t - x) / 0.055) ** 2)) for x in PRESS])
        root = V((0.25, -8.6 + 1.1 * inn, 4.15))
        pd = V((-1.45 + 0.25 * math.sin(t * 7), -2.9 + 0.75 * pr, 12.75 + 0.40 * math.sin(t * 11)))
        rest = V((-2.6, -4.4, 8.0))
        hr = rest.lerp(pd, ss(t, 1.05, 1.40))
        rub = V((1.3, -5.4, 7.7 + 0.25 * math.sin(t * 7)))
        worker(f, t, root, up=UP + V((0, 0.16, 0)), hands=(rub, hr), head=(0.10 * math.sin(t * 2.2), 0.12, 0.10 * math.sin(t * 2.6)), face=talk(3, t, "grin", 1.0, look=(0.5 * math.sin(t * 2.7), -0.35), lift=0.8, big=1.10, blink=blink(t, 0.9, 2.3)), palm=(V((1, 0.3, 0.2)), V((0.1, 1, 0.1))))
        show(f, M_, Z_, W_)
        world(f, lambda a, b: (0.0, 0) if t < PRESS[0] else (0.12 * ss(t, PRESS[0], d3) * (1 + (a * 3 + b) % 3), 0.3), hide=hide3, nocoil=((1, 2), (1, 3)), key=(V((0.8, -1.3, B_ + 2.4)), V((0.3, -6.5, B_ + 1.5))), ke=250, lights=dict(front=0.25, strip=1.0))
        u = ss(t, 0, d3)
        view(f, V((BX - 0.60 - 0.15 * u, 2.45 - 0.25 * u, B_ + 0.98)), V((BX - 0.60, -5.0, B_ + 1.45)), 23, 9.0, V((0.2, -5.0, 11.8)), 0.02)

    # ================================================================ 4 it's raining snacks
    a4, n4 = SHOTS[4]
    d4 = n4 / FPS
    for i in range(n4):
        f, t = a4 + 1 + i, i / FPS
        v = 2.45
        x0 = -3.3
        for w, dx, s in ((Z_, 0.95, 1), (M_, 0.0, 0)):
            g = T.gait(t + 0.13 * s, (x0 + dx, -0.10 + 0.04 * s, B_), (x0 + dx + v * 4, -0.10 + 0.04 * s, B_), 4.0, math.radians(82), 2.9, 0.50, 0.18, 0.06, 0.28, B_)
            hop = 0.55 * math.sin(math.pi * clamp((t - 0.95 - 0.0 * s + 0.39 * (s - 0.0) * 1.0 - 0.0) / 0.44)) if 0 < (t - 0.95 + 0.39 * s) / 0.44 < 1 else 0
            g["hip"] = g["hip"] + UP * hop
            g["feet"] = [q + UP * hop for q in g["feet"]]
            if s == 0:  # Max covers his head
                top = g["hip"] + V((0.06, 0, 0.30))
                g["hands"] = [top + V((0.10, 0.16, 0.34)), top + V((0.06, -0.20, 0.33))] if t > 1.2 else [h + UP * hop for h in g["hands"]]
                fc = talk(4, t, "oh", 1.1, look=(0.2, 0.5), lift=1, brow=-0.7, big=1.12)
                hd = (-0.72, -0.12, 0.10 * math.sin(t * 15))
            else:
                g["hands"] = [h + UP * hop for h in g["hands"]]
                fc = dict(mouth="grit", open=1.0, look=(0.1, 0.5), lift=0.7, brow=0.2, big=1.06)
                hd = (-0.55 - 0.3 * bell(t, 1.5, 0.4), -0.15, 0.08 * math.sin(t * 15 + 1))
            w.pose(B, f, yaw=math.radians(82), head=hd, face=fc, **g)

        def adv(a, b, t=t):
            if a == 1:
                return (0.34 + 0.25 * t + (1.0 if b == 3 else 0), 0.25) if b != 3 else (1.0 + 0.25 * t, 0.25)
            if a == 0:  # the shelf above drops its bags right behind them
                return (0.45 + 1.0 * max(0, t - ((C.LANES[b] - x0) / v - 0.05)), 1.0)
            return (0.30 + 0.06 * ((a * 7 + b * 5) % 6) + 0.75 * t, 0.75)

        def rain(q, t=t):
            T0 = -0.55 + 0.245 * q
            u = t - T0
            if u < 0 or u > 1.5:
                return None
            x = x0 + v * (T0 + 0.56) + (-1.1, 2.75, -1.6, 2.5)[q % 4]
            return V((x, -1.02 - 0.18 * (q % 2), B_ + 5.2 - 6.0 * u - 4.0 * u * u)), (1.2 + u * 3.3, 0.5 * math.sin(q), q * 1.3 + u * 2)

        show(f, M_, Z_)
        world(f, adv, hide={(1, j, 0) for j in range(6)}, key=(V((x0 + 0.6 + v * t, -4.6, B_ + 2.0)), V((x0 + 0.6 + v * t, 0, B_ + 0.5))), ke=130, lights=dict(front=0.8), rain=rain)
        cx = x0 + 0.95 + v * 0.93 * t
        view(f, V((cx + 0.55, -3.75, B_ + 0.80)), V((cx - 0.30, 0.0, B_ + 0.66)), 27, 6.3, V((cx, -0.2, B_ + 0.7)), 0.08)

    # ================================================================ 5 surfing
    a5, n5 = SHOTS[5]
    d5 = n5 / FPS
    for i in range(n5):
        f, t = a5 + 1 + i, i / FPS
        JP = 0.62  # they land on the bag
        z = B_ + 0.1 - 0.5 * t if t < JP else B_ + 0.1 - 0.5 * JP - keys(t - JP, [(0, 0.0), (0.01, 0.0)]) - 1.1 * (t - JP) - 1.05 * (t - JP) ** 2
        x = 0.15 + 0.35 * math.sin(t * 2.4)
        roll = 0.16 * math.sin(t * 5.2) * ss(t, JP, JP + 0.2)
        nose = -0.18 + 0.10 * math.sin(t * 3.7)
        c = V((x, -0.78, z))
        R = (Matrix.Rotation(0.5 * math.sin(t * 1.6) - 0.25, 3, "Z") @ Matrix.Rotation(roll, 3, "Y") @ Matrix.Rotation(nose, 3, "X") @ Matrix.Rotation(math.radians(-90), 3, "X") @ Matrix.Rotation(math.pi / 2, 3, "Y")).to_quaternion()
        rid = (c - R @ V((0, 0, 0.88)), R)
        n = (R @ V((0, -1, 0))).normalized()
        if n.z < 0:
            n = -n
        al = (R @ V((0, 0, 1))).normalized()
        if al.x < 0:
            al = -al
        deck = c + n * 0.24
        for w, s in ((Z_, 1), (M_, -1)):
            sp = deck + al * 0.38 * s
            air = 0.0
            if t < JP:
                u = clamp(t / JP)
                sp = V((s * 0.45 + 0.1, -0.05, B_)).lerp(sp, u) + UP * 1.05 * math.sin(math.pi * u) * 0.62
                air = 1.0
            dip = 0.13 * math.exp(-5 * max(0, t - JP)) * (t >= JP) + 0.05
            yaw = math.radians(20 * -s + 10)
            st = stand(sp, yaw, w=0.12, dip=dip, lean=0.10 + 0.08 * math.sin(t * 5 + s))
            st["up"] = (st["up"] + n * 0.5).normalized()
            h = st["hip"]
            fl = math.sin(t * 13 + s)
            hn = [h + V((0.33, -0.02, 0.36 + 0.08 * fl)), h + V((-0.33, -0.02, 0.36 - 0.08 * fl))]
            if air and s < 0:
                hn = [h + V((0.25, -0.1, 0.52)), h + V((-0.25, -0.1, 0.52))]
            hap = ss(t, JP + 0.15, JP + 0.45)
            fc = talk(5, t, "grin", 1.25, look=(0, -0.2), lift=0.8, big=1.08) if s > 0 else dict(mouth="oh" if hap < 0.5 else "grin", open=1.2, look=(0.2, -0.4 * (1 - hap)), lift=1, brow=-0.6 * (1 - hap), big=1.12)
            w.pose(B, f, hands=hn, head=(0.1 * s, -0.05, 0.10 * fl), face=fc, **st)
        show(f, M_, Z_)

        def adv5(a, b):
            return (0.9 + 0.06 * ((a * 7 + b * 5) % 6), 0.0) if a != 1 else (0.3, 0)

        def rain5(q, t=t, z=z):
            u = (t * 0.9 + q * 0.37) % 1.6
            return V((-3.9 + 7.8 * ((q * 0.618 + 0.13) % 1), -0.40 + 0.25 * (q % 2), z + 3.6 - 4.4 * u)), (1.0 + 3 * t + q, 0.4, q * 1.3 + 2 * t) if abs(-3.9 + 7.8 * ((q * 0.618 + 0.13) % 1) - 0.2) > 1.5 else None

        def rr(q):
            p = rain5(q)
            return p if p and p[1] is not None else None

        hid = {(a, b, 0) for a in range(5) for b in range(6)}
        world(f, adv5, hide=hid, rid=rid, rain=rr, key=(V((x - 1.2, -4.6, z + 2.4)), V((x, -0.7, z + 0.7))), ke=130, lights=dict(front=0.75))
        view(f, V((0.50, -4.0 + 0.25 * ss(t, 0, d5), z + 1.15 + 0.25 * math.sin(t * 2))), V((0.15, -0.5, z + 0.66)), 25, 6.3, V((x, -0.8, z + 0.7)), 0.09)

    # ================================================================ 6 the exit
    a6, n6 = SHOTS[6]
    d6 = n6 / FPS
    HAND = SAY[6] + LEN[6] + 0.12
    for i in range(n6):
        f, t = a6 + 1 + i, i / FPS
        op = ss(t, 0.28, 0.42)
        fr = ss(t, HAND, HAND + 0.22)
        for w, x, s in ((M_, -0.36, 0), (Z_, 0.36, 1)):
            go = ss(t, 0.16, 0.44)
            hop = 0.16 * abs(math.sin((t - 0.45) * 8.5 + s)) * (1 - fr) * (t > 0.45)
            p = V((x, -0.35 - 0.95 * go + 0.25 * fr, 0.14 + hop))
            st = stand(p + jit(t + s, 0.006 * fr), math.radians(8 - 16 * s), lean=0.35 * (1 - go) - 0.22 * fr, dip=0.04)
            h = st["hip"]
            k = 1 if s else -1
            hn = [h + V((0.25, -0.08, 0.56 + 0.06 * math.sin(t * 13 + s))), h + V((-0.25, -0.08, 0.56 - 0.06 * math.sin(t * 13 + s)))]
            hn = [q.lerp(h + V((0.15 * m, -0.18, 0.40)), fr) for q, m in zip(hn, (1, -1))]
            up_ = 0.9 * fr
            fc = talk(6, t, "grin" if fr < 0.5 else "oh", 1.15, look=(0.5 * fr, 0.1 + 0.6 * up_), lift=0.8 + 0.2 * fr, brow=-0.7 * fr, big=1.06 + 0.14 * fr) if s == 0 else dict(mouth="grin" if fr < 0.5 else "oh", open=1.15, look=(0.5 * fr, 0.1 + 0.6 * up_), lift=1, brow=-0.7 * fr, big=1.06 + 0.12 * fr)
            w.pose(B, f, hands=hn, head=(0.12 * k * (1 - fr) + 0.25 * fr, -0.05 - 0.22 * fr, 0.10 * math.sin(t * 8.5 + s)), face=fc, **st)
        fo = 1.50 * op + 0.18 * math.exp(-5 * max(0, t - 0.42)) * math.sin(max(0, t - 0.42) * 22)
        hx = ss(t, HAND + 0.02, d6 + 0.02)
        hp = V((2.3 - 1.75 * hx, -2.55 + 0.65 * hx, 2.15 - 0.75 * hx))
        root = V((3.6, -5.2, -4.2))
        worker(f, t, root, hands=(None, hp), face=dict(mouth="grin"), palm=(None, V((-1, 0.5, -0.2))))
        show(f, M_, Z_, W_) if t > HAND - 0.02 else show(f, M_, Z_)
        world(f, adv5, flap=-fo, key=(V((-1.8, -4.6, 3.2)), V((0, -1.2, 0.8))), ke=250 * (1 - 0.35 * fr), lights=dict(tray=2.6, day=0.25, front=0.5))
        u = ss(t, 0.1, d6)
        view(f, V((-0.25 + 0.1 * u, -4.75 + 0.45 * u, 1.35)), V((0.02, -1.0, 1.02)), 31, 6.3, V((0, -1.3, 0.8)), 0.04)

    # ================================================================ 7 toys don't go in here!
    a7, n7 = SHOTS[7]
    d7 = n7 / FPS
    for i in range(n7):
        f, t = a7 + 1 + i, i / FPS
        inn = K.spring(t, 0.0, 0.55, 0.8)
        pc = V((0.45 + 0.06 * math.sin(t * 2.2), -3.55, 9.45 + 0.55 * inn + 0.10 * math.sin(t * 3)))
        root = V((-1.15, -8.6, 2.0))
        wag = 0.35 * math.sin(t * 12) * ss(t, 0.3, 0.5)
        worker(f, t, root, up=UP + V((0, 0.14, 0)), hands=(pc + V((0.0, -0.62, -0.42)), V((-1.9 + wag, -5.0, 10.2))), head=(-0.10 + 0.05 * math.sin(t * 5), 0.10, 0.06 * math.sin(t * 4)), face=talk(7, t, "grin", 0.8, look=(-0.35, -0.25), lift=0.7, brow=0.15, big=1.08, blink=blink(t, 0.25, 1.9)), palm=(V((0.15, 1, 0.18)), V((0.15 * math.sin(t * 12), 0.1, 1))), poles={"hL": V((1, -0.2, -0.8)), "hR": V((-1, -0.3, -0.6))})
        for w, x, s in ((M_, -0.28, 0), (Z_, 0.28, 1)):
            st = stand(pc + V((x, 0.10, 0.02)) + jit(t + s, 0.008), math.radians(168 + 24 * s), w=0.06, dip=0.02)
            h = st["hip"]
            k = 1 if s == 0 else -1
            hug = h + V((0.27 * k, 0.10, 0.20))
            oth = h + V((-0.17 * k, 0.18, 0.38))
            w.pose(B, f, hands=[oth, hug] if s == 0 else [hug, oth], head=(0.5 * math.sin(t * 3 + s), 0, 0.12 * k), face=dict(mouth="grit" if s == 0 else "oh", open=0.9, look=(0.6 * math.sin(t * 6), 0.1), lift=1, brow=-0.8, big=1.16), **st)
        show(f, M_, Z_, W_)
        world(f, adv5, key=(V((2.4, -0.6, 13.2)), V((-0.4, -6.5, 10.6))), ke=300, lights=dict(front=0.2, strip=0.5), rid=None)
        u = ss(t, 0, d7)
        view(f, V((0.25, -1.05 - 0.15 * u, 11.30)), V((-0.40, -6.5, 10.9)), 23, 8.0, V((0, -4.0, 11.0)), 0.03)

    # ================================================================ 8 so soft
    o = C.CL
    a8, n8 = SHOTS[8]
    d8 = n8 / FPS
    F0 = o + V((0, -0.35, 0.60))

    def sit(p, yaw, t, s):
        y = dirv(yaw)
        x = V((-y.y, y.x, 0))
        hip = V(p) + UP * 0.10
        k = 0.03 * math.sin(t * 7 + s)
        return dict(hip=hip, yaw=yaw, up=(UP - y * 0.28).normalized(), feet=(hip + y * 0.34 + x * 0.13 + UP * (0.02 + k), hip + y * 0.34 - x * 0.13 + UP * (0.02 - k)))

    for i in range(n8):
        f, t = a8 + 1 + i, i / FPS
        for w, x, s in ((M_, -0.42, 0), (Z_, 0.42, 1)):
            p = F0 + V((x, 0, 0))
            yaw = math.radians(16 - 32 * s)
            if t < LAND:
                q = t / LAND
                z = 3.0 * (1 - q * q)
                P = p + UP * z
                ph = t * 20 + s
                w.pose(B, f, P + UP * 0.2, yaw, UP + V((0.3 * math.sin(t * 6 + s), 0, 0)), None, [P + V((0.30, -0.1, 0.72 + 0.08 * math.sin(ph))), P + V((-0.30, -0.1, 0.72 - 0.08 * math.sin(ph)))], (0, 0.1, 0), dict(mouth="oh", open=1.2, lift=1, big=1.15, look=(0, -0.6)))
                continue
            q = t - LAND
            bn = 0.30 * math.exp(-4.2 * q) * abs(math.sin(q * 9.5)) - 0.10 * math.exp(-9 * q)
            st = sit(p + UP * bn, yaw, t, s)
            h = st["hip"]
            rl = ss(q, 0.35, 0.7)
            hn = [h + V((0.27, 0.12 - 0.1 * rl, 0.05 + 0.25 * bn)), h + V((-0.27, 0.12 - 0.1 * rl, 0.05 + 0.25 * bn))]
            fc = talk(8, t, "grin", 0.9, look=(0.3, 0.1), lift=0.3, blink=max(blink(t, 0.7), 0.0), big=1.0) if s else dict(mouth="grin" if rl > 0.5 else "oh", open=0.9, look=(-0.3, 0.1), lift=0.5, blink=blink(t, 1.2))
            w.pose(B, f, hands=hn, head=((0.35 if s == 0 else -0.35) * rl, -0.05 * rl, 0.10 * math.sin(t * 2.5 + s)), face=fc, **st)
        show(f, M_, Z_)
        world(f, None, key=(o + V((0.6, -4.2, 3.4)), F0 + V((0, 0, 0.5))), ke=110, claw=o + V((0, 0, 7.5)))
        u = ss(t, 0.2, d8)
        view(f, F0 + V((0.25 - 0.25 * u, -3.0 + 0.35 * u, 1.05 - 0.05 * u)), F0 + V((0, 0.2, 0.55)), 31, 4.5, F0 + V((0, -0.1, 0.5)))

    # ================================================================ 9 look up
    a9, n9 = SHOTS[9]
    d9 = n9 / FPS
    for i in range(n9):
        f, t = a9 + 1 + i, i / FPS
        cz = keys(t, [(0, 6.4), (GRAB, 1.95), (GRAB + 0.01, 1.95)]) - 0.06 * math.exp(-8 * max(0, t - GRAB)) * math.sin(max(0, t - GRAB) * 40)
        cl = F0 + V((0.0, 0.05, cz + 0.55))
        lo = ss(t, 0.15, 0.45)
        lz = ss(t, SAY[9] + LEN[9] - 0.1, SAY[9] + LEN[9] + 0.15)
        for w, x, s in ((M_, -0.42, 0), (Z_, 0.42, 1)):
            p = F0 + V((x, 0, 0)) + jit(t + s, 0.007 * (lo if s == 0 else lz))
            st = sit(p, math.radians(16 - 32 * s), t, s)
            h = st["hip"]
            hn = [h + V((0.27, 0.02, 0.05)), h + V((-0.27, 0.02, 0.05))]
            k = lo if s == 0 else lz
            if s == 0:  # Max points up
                hn[1] = hn[1].lerp(h + V((-0.20, -0.06, 0.66)), ss(t, 0.35, 0.6))
                fc = talk(9, t, "oh", 0.9, look=(0.1, 0.9 * lo), lift=0.4 + 0.6 * lo, brow=-0.8 * lo, big=1 + 0.16 * lo)
            else:
                hn = [a_.lerp(h + V((sg * 0.16, -0.14, 0.40)), lz) for a_, sg in zip(hn, (1, -1))]
                fc = dict(mouth="smile" if lz < 0.5 else "oh", open=1.2, look=(-0.3 * (1 - lz), 0.9 * lz), lift=0.2 + 0.8 * lz, brow=-0.8 * lz, big=1 + 0.18 * lz, blink=1.0 if t < 0.55 else 0.0)
            w.pose(B, f, hands=hn, head=((0.20 if s == 0 else -0.10), -0.50 * k, 0.06 * (1 if s else -1)), face=fc, **st)
        show(f, M_, Z_)
        world(f, None, key=(o + V((0.6, -4.2, 3.4)), F0 + V((0, 0, 0.6))), ke=100, claw=cl, prong=-0.45, lights=dict(claw=1.1))
        u = ss(t, 0.25, 1.3)
        view(f, F0 + V((0.0, -2.75 - 0.55 * u, 1.0 - 0.25 * u)), F0 + V((0, 0.2, 0.60 + 0.62 * u)), 30 - 4 * u, 5.6, F0 + V((0, -0.1, 0.8)), 0.04)

    # ================================================================ 10 which one?
    a10, n10 = SHOTS[10]
    d10 = n10 / FPS
    for i in range(n10):
        f, t = a10 + 1 + i, i / FPS
        gr = ss(t, 0.0, 0.22)
        lift = 2.6 * ss(t, 0.28, d10 + 0.5)
        sw = 0.09 * math.sin((t - 0.25) * 4.4) * ss(t, 0.25, 0.6)
        cl = F0 + V((sw * 2.0, 0.0, 1.95 - 0.22 * gr + 0.55 + lift))
        for w, x, s in ((M_, -0.20, 0), (Z_, 0.24, 1)):
            base = F0 + V((x + sw, -0.16 + 0.10 * s, 0.10 + 0.30 * gr + lift))
            up = V((sw * 1.5 + (0.10 if s == 0 else -0.10), -0.05, 1)).normalized()
            kx = 0.05 * math.sin(t * 9 + s)
            ft = [base + V((0.10, -0.06 + kx, -0.34)), base + V((-0.10, -0.06 - kx, -0.34))]
            hn = [base + V((0.26, -0.18, 0.34)), base + V((-0.26, -0.18, 0.34))]
            if s == 0:
                pt = ss(t, 0.3, 0.5)
                hn[1] = hn[1].lerp(base + V((-0.16, -0.46, 0.26 + 0.03 * math.sin(t * 10))), pt)  # he points at you
                fc = talk(10, t, "grin", 1.1, look=(0, 0.0), lift=0.8, big=1.08, blink=blink(t, 1.75))
            else:
                hn = [base + V((0.24, -0.10, 0.56 + 0.06 * math.sin(t * 12))), base + V((-0.20, -0.16, 0.36))]
                fc = dict(mouth="oh" if t < 1.0 else "grin", open=1.0, look=(0.1, 0.3 * (1 - gr)), lift=0.9, big=1.10, blink=blink(t, 1.2))
            w.pose(B, f, base, math.radians(6 - 14 * s), up, ft, hn, (0, -0.04, 0.08 * math.sin(t * 5 + s)), fc)
        show(f, M_, Z_)
        world(f, None, key=(o + V((0.5, -4.4, 3.4 + lift)), F0 + V((0, 0, 0.6 + lift))), ke=120, claw=cl, prong=K.mix(-0.45, 0.10, gr))
        u = ss(t, 0.1, d10)
        view(f, F0 + V((0.15, -3.3 + 0.75 * u, 0.95 + lift * 0.95)), F0 + V((0.0, 0.1, 0.92 + lift)), 28, 5.6, F0 + V((0, -0.2, 0.8 + lift)), 0.04)
    _ = (only, still, after, bpy, E_, D_, C_, A)
    B.write([a + n for a, n in SHOTS])


def bell(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 2.5)
