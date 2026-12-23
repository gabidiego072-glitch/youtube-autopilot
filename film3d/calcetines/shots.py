"""The ten beats of "adónde van los calcetines perdidos", frame by frame. Everything at real size (metres)."""

from __future__ import annotations

import json
import math
from pathlib import Path

from film3d.calcetines import city as C
from film3d.escondite.shots import blink, path, walk
from film3d.lib import kit as K
from film3d.lib import studio as ST

V, ss, keys, wob = K.V, K.ss, K.keys, K.wob
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.45, 0.34, 0.34, 1.05, 0.36, 0.36, 0.40, 0.42, 1.05, 0.62]  # air around each line
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {3: (0.75,), 5: (1.62, 2.62), 7: (1.12,), 8: (1.02,)}  # cuts inside a beat (seconds)
FAR = V((0, 0, -30.0))
SZ = 0.2  # how big a sock is


def scurry(t, a, b, t0, t1, hops, h=0.05, **kw):
    """Hops from a to b between t0 and t1, squashing on every landing."""
    x = K.clamp((t - t0) / (t1 - t0))
    u = x * hops
    k = min(hops - 1, int(u))
    f = u - k if x < 1 else 1.0
    p = K.mix(V(a), V(b), (k + f) / hops)
    air = 4 * f * (1 - f) if 0 < x < 1 else 0.0
    d = V(b) - V(a)
    P = dict(root=p + V((0, 0, h * air)), yaw=math.degrees(math.atan2(d.x, -d.y)), squash=0.24 * (1 - air) * (0 < x < 1) - 0.14 * air, bend=0.30 * math.cos(f * math.pi * 2) * (0 < x < 1) + 0.12,
             swing={"L": math.sin(u * math.pi * 2), "R": -math.sin(u * math.pi * 2)})  # fmt: skip
    P.update(kw)
    return P


def idle(t, seed, root, yaw, **kw):
    """A townsperson who is never quite still."""
    b = math.sin(t * 7 + seed * 2.1)
    P = dict(
        root=root,
        yaw=yaw + 8 * wob(t, seed, 0.5),
        squash=0.05 * b,
        side=0.12 * wob(t, seed + 3, 0.6),
        bend=0.06,
        mouth="smile" if seed % 2 else "grin",
        lid=0.12 + blink(t, (0.5 + (seed * 0.37) % 1.4,)),
        look=(0.4 * wob(t, seed + 5, 0.4), 0.1),
    )
    P.update(kw)
    return P


def cheer(t, seed, root, yaw):
    j = abs(math.sin(t * 6.2 + seed * 1.3))
    P = idle(t, seed, V(root) + V((0, 0, 0.055 * j)), yaw, mouth="laugh", squash=0.16 - 0.26 * j, brow=(0.8, 0))
    P["hands"] = {
        s: V(root)
        + V(
            (
                k * 0.050 * math.cos(math.radians(yaw)),
                k * 0.050 * math.sin(math.radians(yaw)),
                0.19 + 0.055 * j + 0.012 * math.sin(t * 16 + k),
            )
        )
        for s, k in (("L", 1), ("R", -1))
    }
    return P


def foot_sock(foot, yaw, pitch=0.0, **kw):
    """The twin while he is worn: the shape of a foot, no arms."""
    a = math.radians(yaw)
    P = dict(
        root=V(foot) + V((math.sin(a), -math.cos(a), 0)) * 0.042, yaw=yaw, tilt=-pitch, face=0.0, arms=0.0, grow=1.22
    )
    P.update(kw)
    return P


KID0 = V((0.44, -0.66, 0))


def rummage(t, d):
    """He looks for the sock in the drawer, one foot bare."""
    y = 128 + 8 * math.sin(t * 2.2)
    kid = dict(
        root=KID0 + V((0.12, 0.02, 0)),
        yaw=y,
        lean=10 + 3 * math.sin(t * 5),
        head=(16, 8 * math.sin(t * 3.4), 0),
        look=(0.2 * math.sin(t * 3), -0.5),
        brow=(0.2, -0.6),
        mouth="worry",
        lid=0.25 + blink(t, (1.3,)),
        socked=("R",),
    )
    b = kid["root"]
    kid["hands"] = {
        s: (
            b + V((0.30 + 0.05 * math.sin(t * 9 + k), 0.10 + k * 0.09, 0.80 + 0.03 * math.sin(t * 11 + 2 * k))),
            (k * 0.6, 0.5, -0.3),
        )
        for s, k in (("L", 1), ("R", -1))
    }
    a = math.radians(y)
    sd, fw = V((math.cos(a), math.sin(a), 0)), V((math.sin(a), -math.cos(a), 0))
    lf, rf = b + sd * 0.085 + fw * 0.02, b - sd * 0.085 - fw * 0.03
    wig = 10 * max(0, math.sin(t * 5))
    kid["feet"] = {"L": (lf, wig), "R": (rf, 0)}
    return kid, foot_sock(rf, y - 9)


def s0(t, d):  # behind his back, the missing sock climbs out of the laundry basket and tiptoes off
    kid, tw = rummage(t, d)
    b = V(C_BASKET) + V((0.05, -0.12, 0.285))
    up = K.spring(t + 0.22, 0.0, 0.5, 0.9)
    floor = V((-0.20, -1.02, 0.0))
    if t < 1.0:
        h = dict(
            root=b + V((0, 0, -0.11 * (1 - up))),
            yaw=10 + 38 * math.sin(max(0, t - 0.28) * 6.4) * ss(t, 0.28, 0.4),
            bend=0.1,
            squash=-0.10 * (1 - ss(t, 0.1, 0.5)) + 0.18 * ss(t, 0.82, 0.98),
            lid=0.0,
            brow=(1.0, 0),
            look=(0.7 * math.sin(t * 6.4), 0),
            mouth={"o": 0.7 * (1 - ss(t, 0.5, 0.8)), "smile": ss(t, 0.5, 0.8)},
        )
        h["hands"] = {s: b + V((k * 0.055, -0.035, 0.045)) for s, k in (("L", 1), ("R", -1))}
    elif t < 1.42:  # and jumps
        x = (t - 1.0) / 0.42
        p = K.mix(b, floor, x) + V((0, 0, 0.30 * 4 * x * (1 - x) * 0.55))
        h = dict(root=p, yaw=20, squash=-0.22, tilt=-14 * math.sin(math.pi * x), lid=0.0, brow=(1, 0), mouth="laugh")
        h["hands"] = {s: p + V((k * 0.075, 0.0, 0.17)) for s, k in (("L", 1), ("R", -1))}
    elif t < 2.3:  # lands, shushes us with a wink... no: a finger is not a sock's thing. He just winks.
        q = t - 1.42
        w = ss(t, 1.80, 1.90) * (1 - ss(t, 2.10, 2.2))
        h = dict(
            root=floor,
            yaw=8,
            squash=0.36 * math.exp(-q * 7) * math.cos(q * 22),
            bend=0.1,
            side=0.25 * w,
            lid=(0.05 + 0.95 * w, 0.05),
            brow=(0.7, 0),
            mouth="grin",
        )
    else:
        h = scurry(t, floor, (0.42, -1.42, 0), 2.3, d + 0.1, 5, 0.035, mouth="grin", look=(-0.4, 0), lid=0.1, bend=0.25)
    cam = K.mix(V((-0.66, -1.52, 0.50)), V((-0.60, -1.86, 0.36)), ss(t, 0.7, 1.9))
    tgt = K.mix(V((-0.02, -0.64, 0.42)), V((0.04, -0.80, 0.34)), ss(t, 0.7, 1.9))
    return dict(
        cam=(cam, tgt, 27, 2.4, V(h["root"]) + V((0, -0.03, 0.1))),
        kid=kid,
        hero=h,
        twin=tw,
        lights=dict(moon=0.8, roomf=0.62, night=1.0),
    )


def s1(t, d):  # at night: asleep on the rug... the eyes open, and off he goes
    o = V((0.03, -0.80, 0))
    wk = ss(t, 0.42, 0.56)
    if t < 1.22:
        breathe = 0.04 * math.sin(t * 5)
        up = ss(t, 0.42, 0.62)
        look = math.sin((t - 0.6) * 11) * ss(t, 0.62, 0.7)
        h = dict(
            root=o,
            yaw=6 + 22 * look * 0.6,
            bend=0.42 * (1 - up),
            side=0.16 * (1 - up),
            squash=0.16 * (1 - up) + breathe * (1 - up) - 0.16 * math.sin(math.pi * K.clamp((t - 0.42) / 0.35)),
            lid=1 - wk,
            brow=(wk, 0),
            look=(0.9 * look, 0),
            mouth={"smile": 1 - wk, "o": wk * (1 - ss(t, 0.85, 1.0)), "grin": ss(t, 0.85, 1.0)},
        )
    else:
        h = scurry(t, o, (-0.03, -0.17, 0), 1.22, d + 0.05, 4, 0.06, mouth="laugh", lid=0.05)
    cam = K.mix(V((0.10, -1.25, 0.14)), V((0.06, -1.42, 0.22)), ss(t, 1.0, 1.6))
    tgt = K.mix(V((0.03, -0.8, 0.105)), V((0.0, -0.4, 0.14)), ss(t, 1.0, 1.7))
    return dict(
        cam=(cam, tgt, 33, 2.0, V(h["root"]) + V((0, -0.03, 0.12))),
        hero=h,
        lights=dict(moon=1.15, roomf=0.03, night=0.0, char=0.28),
    )


def s2(t, d):  # he follows with the torch; the sock knocks, looks round and slips in
    p, yaw, dist = path([(0.95, -0.98, 0), (0.72, -0.90, 0), (0.50, -0.80, 0)], ss(t, -0.3, 1.8))
    kn = ss(t, 1.6, 2.0)
    kid = walk(
        dict(
            lean=16 + 6 * kn,
            crouch=0.06 + 0.12 * kn,
            head=(-2, 6, 0),
            look=(0.2, -0.3),
            brow=(0.7, 0),
            lid=0.05,
            wide=0.5 * kn,
            mouth={"o": 0.5 + 0.5 * kn, "smile": 0.5 - 0.5 * kn},
            socked=("R",),
        ),
        p,
        K.mix(yaw, 212, 0.35),
        dist,
        0.20,
        0.10,
        0.2,
    )
    kid["yaw"] = K.mix(205, 212, kn) - 360
    kid["feet"].pop("x", None)
    a = math.radians(kid["yaw"])
    fw, sd = V((math.sin(a), -math.cos(a), 0)), V((math.cos(a), math.sin(a), 0))
    hand = p + fw * 0.27 - sd * 0.10 + V((0, 0, 0.55))
    kid["hands"], kid["grip"] = (
        {
            "R": (hand, None, None, None),
            "L": (p + fw * 0.20 + sd * 0.16 + V((0, 0, 0.70 + 0.1 * kn)), (0.8, 0.2, -0.4), (0, -0.6, 0.8), None),
        },
        {"R": "grip", "L": "open"},
    )
    rf, pr = kid["feet"]["R"]
    kn1 = max(0.0, math.sin((t - 0.10) * 17)) * (0.1 < t < 0.95)
    op = ss(t, 1.05, 1.40) * (1 - ss(t, 2.45, 2.8))
    at = V((0.012, -0.115, 0))
    if t < 1.0:
        h = dict(root=at, yaw=180, bend=0.12 + 0.12 * kn1, lid=0.1, mouth="smile")
        h["hands"] = {"R": V((0.03, -0.060 + 0.02 * kn1 - 0.02, 0.13))}
    elif t < 1.75:  # is anybody looking?
        z = ss(t, 1.05, 1.25)
        h = dict(
            root=at,
            yaw=180 - 150 * z + 50 * ss(t, 1.4, 1.6),
            squash=0.12 * ss(t, 1.4, 1.5),
            look=(0.5 * math.sin(t * 9), 0),
            brow=(0.8, 0),
            lid=0.05,
            mouth="o",
        )
    else:
        h = scurry(t, at, (0.0, 0.42, 0), 1.75, 2.45, 4, 0.02, mouth="grin")
    cam = K.mix(V((-0.10, -2.00, 0.40)), V((-0.16, -1.52, 0.28)), ss(t, 0.0, d))
    aim = K.mix(V((0.25, -0.5, 0.02)), V((0.05, -0.25, 0.0)), ss(t, 0.2, 1.2))
    return dict(cam=(cam, K.mix(V((0.30, -0.6, 0.46)), V((0.20, -0.5, 0.36)), ss(t, 0, d)), 28, 2.4, V((0.0, -0.12, 0.12))), kid=kid, hero=h, twin=foot_sock(rf, kid["yaw"] - 9, pr), door=-105 * op,
                torch=(hand, (aim - hand).normalized(), 5.0), lights=dict(moon=0.95, roomf=0.04, night=0.0, gold=4.5 * op, char=0.12))  # fmt: skip


def peek(t, look=(0, 0), wide=0.7):
    """Lying on the floor outside, his face at the little door (seen from the town)."""
    return dict(root=(0.02, -1.05, 0), yaw=180, crouch=0.31, lean=84, head=(-4, 0, 0), look=look, lid=0.0 + blink(t, (0.9,)), wide=wide, brow=(0.9, -0.1), mouth="wow", feet={s: (V((0.02 - k * 0.08, -1.55, 0.02)), 85) for s, k in (("L", 1), ("R", -1))},
                hands={s: (V((0.02 - k * 0.23, -0.40, 0.03)), (k, 0.2, 0.6), (-k * 0.25, -1, 0.05), (0, 0, -1)) for s, k in (("L", 1), ("R", -1))}, grip={"L": "open", "R": "open"}, socked=("R",))  # fmt: skip


def crowd(t, mode=0):
    """The neighbours about their business."""
    if mode == 0:
        return [idle(t, 0, (-0.17, 0.98, 0), 30), idle(t, 1, (0.27, 1.22, 0), -40, mouth="laugh"), scurry((t * 0.62) % 3.0, (-0.55, 1.12, 0), (0.42, 0.90, 0), 0, 3.0, 9, 0.02, mouth="grin"), idle(t, 3, (-0.28, 1.62, 0), 60), scurry((t * 0.5 + 1) % 3.0, (0.5, 1.75, 0), (-0.30, 1.95, 0), 0, 3.0, 9, 0.02), idle(t, 5, (0.34, 1.62, 0), -20)]  # fmt: skip
    return [
        cheer(t, i, p, y)
        for i, (p, y) in enumerate(
            (
                ((-0.26, 0.72, 0), 45),
                ((0.27, 0.62, 0), -45),
                ((-0.24, 0.40, 0), 70),
                ((0.24, 0.36, 0), -75),
                ((-0.36, 0.95, 0), 25),
                ((0.33, 0.90, 0), -30),
            )
        )
    ]


def s3(t, d):  # his eye at the door... and we fly in over the whole town
    if t < 0.75:
        kid = peek(t, (0.0, 0.1))
        cam = K.mix(V((0.52, -0.10, 0.20)), V((0.40, -0.09, 0.18)), ss(t, -0.3, 0.8))
        return dict(
            cam=(cam, V((0.02, -0.47, 0.21)), 22, 2.4, V((0.05, -0.42, 0.22))),
            kid=kid,
            twin=foot_sock((0.10, -1.55, 0.05), 180, 85),
            door=-105,
            lights=dict(moon=1.2, roomf=0.16, night=0, gold=7.0),
        )
    q = t - 0.75
    u = 1 - (1 - K.clamp(q / (d - 0.75))) ** 2.2
    pts = [V((0, -0.10, 0.12)), V((0.0, 0.18, 0.17)), V((0.02, 0.34, 0.36)), V((0.05, 0.50, 0.60))]
    cam = path(pts, u)[0]
    tgt = K.mix(V((0, 1.4, 0.16)), V((0.10, 1.75, 0.52)), ss(u, 0.0, 0.8))
    return dict(
        cam=(cam, tgt, K.mix(17, 15.5, u), 5.0, V((0, 1.4, 0.3))),
        door=-105,
        folk=crowd(t),
        lights=dict(moon=0.6, roomf=0.05, night=0),
        city=1,
    )


def s4(t, d):  # woolly-hat houses, balloons made of wool... and a big wheel
    A = [
        V((-0.13, 0.50, 0.115)),
        V((-0.10, 0.60, 0.13)),
        V((-0.02, 0.72, 0.25)),
        V((0.05, 0.92, 0.40)),
        V((0.16, 1.02, 0.47)),
    ]
    T = [
        V((-0.27, 1.05, 0.125)),
        V((-0.30, 1.2, 0.17)),
        V((-0.12, 1.7, 0.82)),
        V((0.50, 2.05, 0.68)),
        V((0.62, 2.05, 0.60)),
    ]
    u = K.clamp(t / d)
    cam, tgt = (
        path(A, ss(u, -0.12, 1.05))[0],
        path(T, keys(t, [(0, 0.0), (0.85, 0.12), (1.45, 0.5), (1.75, 0.55), (2.35, 0.96), (d, 1.0)]))[0],
    )
    f = crowd(t)
    wv = V((-0.29, 1.02, 0))
    f[0] = idle(
        t,
        1,
        wv,
        28,
        mouth="laugh",
        hands={"R": wv + V((-0.045, -0.03, 0.18 + 0.016 * math.sin(t * 15))), "L": None},
        brow=(0.7, 0),
        look=(0.1, 0.1),
    )
    f[2] = idle(t, 4, (0.24, 1.42, 0), 10)
    return dict(
        cam=(cam, tgt, 23, 3.2, K.mix(wv + V((0, 0, 0.1)), tgt, ss(t, 0.7, 1.4))),
        folk=f,
        lights=dict(moon=0.3, roomf=0, night=0),
        city=1,
        bal=1,
    )


def s5(t, d):  # everything that ever went missing: the keys, the marbles, the remote
    f = [None] * 6
    if t < 1.62:  # two of them carry the keys home like a ladder
        x = K.mix(-0.30, 0.02, t / 1.62)
        a, b = V((x - 0.085, 0.72, 0)), V((x + 0.105, 0.72, 0))
        h1, h2 = abs(math.sin(t * 9)) * 0.012, abs(math.sin(t * 9 + 1.2)) * 0.012
        f[0] = dict(
            root=a + V((0, 0, h1)),
            yaw=62,
            squash=0.08 - h1 * 9,
            bend=0.1,
            mouth="grin",
            lid=0.1 + blink(t, (0.8,)),
            hands={"L": V((x - 0.035, 0.70, 0.108 + h1)), "R": V((x - 0.055, 0.67, 0.108 + h1))},
        )
        f[1] = dict(
            root=b + V((0, 0, h2)),
            yaw=48,
            squash=0.08 - h2 * 9,
            bend=0.1,
            mouth="laugh",
            brow=(0.6, 0),
            look=(-0.4, 0),
            hands={"L": V((x + 0.125, 0.67, 0.112 + h2)), "R": V((x + 0.085, 0.68, 0.112 + h2))},
        )
        f[3] = idle(t, 3, (-0.28, 1.0, 0), 30)
        f[4] = idle(t, 4, (0.28, 1.15, 0), -30)
        cam = K.mix(V((-0.06, 0.30, 0.14)), V((0.06, 0.32, 0.13)), t / 1.62)
        return dict(
            cam=(cam, V((x + 0.02, 0.76, 0.12)), 29, 3.0, V((x, 0.69, 0.11))),
            folk=f,
            key=(V((x - 0.07, 0.665, 0.112 + (h1 + h2) / 2)), (0, -math.pi / 2, 0)),
            lights=dict(moon=0.2, roomf=0, night=0),
            city=1,
        )
    if t < 2.62:  # a marble bigger than he is
        q = t - 1.62
        R = 0.062
        x = K.mix(0.02, -0.26, q)
        c = V((x, 0.82, R))
        r = c + V((R + 0.047, 0.0, 0))
        f[0] = dict(
            root=r,
            yaw=-80,
            tilt=0,
            bend=0.55,
            squash=0.10 + 0.08 * math.sin(q * 20),
            mouth="sad" if q < 0.0 else "grin",
            lid=0.35,
            brow=(0.0, -0.8),
            look=(0, 0.1),
            hands={"L": c + V((R * 0.78, -0.035, 0.038)), "R": c + V((R * 0.78, 0.035, 0.045))},
        )
        f[1] = idle(q, 1, (-0.30, 1.10, 0), 35, mouth="laugh")
        f[2] = idle(q, 2, (0.32, 1.30, 0), -20)
        return dict(
            cam=(V((-0.05 - 0.10 * q, 0.44, 0.10)), V((x + 0.045, 0.85, 0.085)), 30, 2.6, c),
            folk=f,
            marble=(c, -(x - 0.02) / R),
            lights=dict(moon=0.2, roomf=0, night=0),
            city=1,
        )
    q = t - 2.62  # and the remote: tilt up the tower to a sock dancing on the top
    rt = V((-0.98, 0.86, 0.62))
    j = abs(math.sin(q * 8.5))
    f[0] = dict(
        root=rt + V((0, 0, 0.055 * j)),
        yaw=52,
        squash=0.20 - 0.32 * j,
        mouth="laugh",
        brow=(0.9, 0),
        lid=0.05,
        hands={s: rt + V((k * 0.075 * 0.6, -k * 0.0 - 0.02, 0.20 + 0.055 * j)) for s, k in (("L", 1), ("R", -1))},
    )
    f[1] = cheer(q, 1, (-0.66, 0.60, 0), -30)
    f[2] = cheer(q, 2, (-0.78, 0.50, 0), -10)
    u = ss(q, 0.0, 1.05)
    cam = K.mix(V((-0.60, 0.34, 0.14)), V((-0.66, 0.32, 0.62)), u)
    return dict(
        cam=(
            cam,
            K.mix(V((-0.93, 0.86, 0.16)), V((-0.96, 0.86, 0.68)), u),
            26,
            3.4,
            K.mix(V((-0.94, 0.80, 0.2)), V((-0.97, 0.84, 0.70)), u),
        ),
        folk=f,
        lights=dict(moon=0.2, roomf=0, night=0),
        city=1,
    )


def s6(t, d):  # but he sits all alone with a photograph
    b = C.BENCH + V((0.0, 0.004, 0.073))
    sigh = ss(t, 1.3, 1.7) * (1 - ss(t, 1.9, 2.5))
    h = dict(
        root=b,
        yaw=12,
        bend=0.42 + 0.12 * sigh,
        squash=0.10 - 0.10 * sigh,
        lid=0.2 + 0.3 * sigh + blink(t, (0.8,)),
        brow=(0.5, 0.0),
        look=(0.1, -0.75),
        mouth="sad",
        grow=0.98,
    )
    h["brow"] = (0.35, -1.0)
    ph = b + V((0.022, -0.086, 0.016 + 0.004 * math.sin(t * 2)))
    h["hands"] = {"L": ph + V((0.036, -0.004, -0.004)), "R": ph + V((-0.036, 0.0, -0.004))}
    x = K.mix(0.20, -0.86, K.clamp((t + 0.1) / 2.6))  # a happy pair goes by behind him
    f = [None] * 6
    for i, dx in ((0, -0.055), (1, 0.055)):
        hp = abs(math.sin(t * 7 + i)) * 0.018
        f[i] = dict(
            root=(x + dx, 0.93, hp),
            yaw=-62,
            squash=0.08 - hp * 8,
            mouth="laugh",
            side=(0.18 if i == 0 else -0.18),
            look=(0.3 if i else -0.3, 0),
            hands={"L" if i else "R": None, "R" if i else "L": V((x, 0.91, 0.085 + hp))},
        )
    cam = K.mix(V((-0.42, 0.12, 0.20)), V((-0.47, 0.25, 0.185)), ss(t, 0, d))
    return dict(
        cam=(cam, V((-0.515, 0.62, 0.150)), 31, 1.8, b + V((0, -0.05, 0.1))),
        hero=h,
        folk=f,
        photo=(ph, (0.95, 0, math.pi + 0.2)),
        lights=dict(moon=0.2, roomf=0, night=0, lonely=0.35, tkey=0.45, tfront=0.3, char=2.3),
        city=1,
    )


def s7(t, d):  # the photograph: two twins... and the other one is on your foot
    if t < 1.12:
        c = V((-0.50, 0.42, 0.16))
        cam = c + V((0.0, -0.115 + 0.022 * t, 0.012))
        b = C.BENCH + V((0.0, 0.004, 0.073))
        h = dict(
            root=b + V((0, 0.02, 0)),
            yaw=12,
            bend=0.3,
            lid=0.4,
            mouth="sad",
            hands={"L": c + V((0.036, 0.004, -0.012)), "R": c + V((-0.036, 0.004, -0.012))},
        )
        return dict(
            cam=(cam, c, 30, 3.0, c),
            hero=h,
            photo=(c, (0.0, 0, 0.0)),
            lights=dict(moon=0.2, roomf=0, night=0, lonely=0.8, photo=1),
            city=1,
        )
    q = t - 1.12
    root = V((0.02, -0.92, 0))
    e = ss(q, 0.28, 0.42)
    lf, rf = root + V((0.090, 0.03, 0)), root + V((-0.085, -0.03, 0))
    wig = 14 * max(0, math.sin(q * 12)) * (1 - e)
    kid = dict(
        root=root,
        yaw=0,
        lean=20,
        crouch=0.05,
        head=(34, -4, 6),
        look=(-0.15, -0.8),
        lid=0.05,
        wide=e,
        brow=(1.0, -0.1),
        mouth={"smile": 1 - e, "wow": e},
        feet={"L": (lf, wig), "R": (rf, 0)},
        socked=("R",),
        hands={s: (root + V((k * 0.16, -0.17, 0.44)), (k, 0.4, 0)) for s, k in (("L", 1), ("R", -1))},
    )
    look = math.sin((q - 0.42) * 7) * ss(q, 0.42, 0.55)
    tw = foot_sock(
        rf,
        -4,
        face=ss(q, 0.0, 0.02) + 0.1,
        lid=1 - e + blink(q, (1.0,)),
        brow=(e, 0),
        look=(0.5 * look, 0.55 * ss(q, 0.8, 1.0)),
        mouth={"smile": 1 - e, "grin": e},
    )
    cam = K.mix(V((-0.12, -1.34, 0.12)), V((-0.06, -1.62, 0.30)), ss(q, 0.55, 1.4))
    return dict(
        cam=(
            cam,
            K.mix(V((-0.05, -0.92, 0.12)), V((-0.01, -0.95, 0.46)), ss(q, 0.55, 1.4)),
            27,
            3.0,
            rf + V((0, -0.05, 0.13)),
        ),
        kid=kid,
        twin=tw,
        lights=dict(moon=1.6, roomf=0.42, night=0.25, gold=1.5),
        door=-60,
    )


HUG = V((0.0, 0.62, 0))


def s8(t, d):  # he gives it back... and what a hug
    f = crowd(t, 1)
    kid = peek(t + 0.6, (0.0, 0.0), 0.3)
    kid["mouth"], kid["root"] = "grin", (0.0, -1.02, 0)
    if t < 1.02:  # through the little door, light behind him; the other drops the photo
        tw = scurry(t, (0.0, 0.0, 0), (0.0, 0.50, 0), 0.05, 1.05, 5, 0.055, mouth="laugh", lid=0.0, brow=(1, 0))
        tw["hands"] = {s: V(tw["root"]) + V((-k * 0.075, 0.05, 0.13)) for s, k in (("L", 1), ("R", -1))}
        w = ss(t, 0.10, 0.25)
        h = dict(
            root=(0.060, 0.70, 0),
            yaw=8,
            lid=0.35 * (1 - w),
            brow=(w, 0),
            mouth={"sad": 1 - w, "o": w},
            squash=-0.12 * w * math.sin(math.pi * K.clamp((t - 0.15) / 0.5)),
        )
        cam = K.mix(V((-0.12, 0.99, 0.19)), V((-0.09, 0.93, 0.17)), t)
        return dict(
            cam=(cam, V((0.012, 0.35, 0.115)), 27, 3.4, V(tw["root"]) + V((0, 0, 0.1))),
            kid=kid,
            hero=h,
            twin=tw,
            folk=[None, None, f[2], f[3], None, None],
            door=-105,
            lights=dict(moon=1.5, roomf=0.7, night=0.4, gold=0, char=0.5),
            city=1,
        )
    q = t - 1.02
    x = 0.058 * K.clamp(1.0 + 1.6 * (1 - ss(q, 0.0, 0.22)))
    a, b = HUG + V((-x, 0, 0)), HUG + V((x, 0, 0))
    sway = 0.10 * math.sin(q * 5.5) * ss(q, 0.3, 0.6)
    sq = 0.16 * math.exp(-max(0, q - 0.2) * 5) * math.cos(max(0, q - 0.2) * 20) * (q > 0.2)
    lift = 0.03 * abs(math.sin(q * 5.5)) * ss(q, 0.5, 0.9)
    H = ss(q, 0.02, 0.22)
    common = dict(squash=sq, brow=(0.6, 0.3), mouth="grin" if q > 0.25 else "laugh")
    h = dict(common, root=a + V((0, 0, lift)), yaw=42, side=0.22 * H + sway, lid=0.08 + 0.72 * ss(q, 0.45, 0.65))
    tw = dict(common, root=b + V((0, 0, lift)), yaw=-42, side=-0.22 * H + sway, lid=0.08 + 0.72 * ss(q, 0.55, 0.75))
    h["hands"] = {
        "L": b + V((0.030, -0.036, 0.058 + lift)),
        "R": K.mix(a + V((-0.05, -0.05, 0.13)), b + V((-0.026, -0.050, 0.034 + lift)), H),
    }
    tw["hands"] = {
        "R": a + V((-0.030, -0.036, 0.046 + lift)),
        "L": K.mix(b + V((0.05, -0.05, 0.13)), a + V((0.030, -0.052, 0.068 + lift)), H),
    }
    cam = K.mix(V((0.03, 0.22, 0.150)), V((-0.02, 0.25, 0.18)), ss(q, 0, d - 1.02))
    for i in (2, 3):  # those by the door would hide the pair
        f[i] = cheer(t, i, ((-0.20, 0.86, 0), (0.21, 0.80, 0))[i - 2], (30, -30)[i - 2])
    return dict(
        cam=(cam, HUG + V((0, 0.02, 0.135)), 24, 2.6, HUG + V((0, -0.03, 0.1))),
        hero=h,
        twin=tw,
        folk=f,
        conf=q,
        lights=dict(moon=0.3, roomf=0, night=0, tfront=1.2),
        city=1,
        bal=1,
    )


def s9(t, d):  # barefoot for ever; and in the basket, another pair of eyes
    root = V((0.36, -0.86, 0))
    turn = ss(t, 1.35, 1.7)
    kid = dict(
        root=root,
        yaw=K.mix(-14, -40, turn),
        lean=K.mix(12, 4, ss(t, 0.7, 1.1)),
        head=(K.mix(24, 2, ss(t, 0.7, 1.1)), K.mix(0, -20, turn), 5),
        look=(-0.5 * turn, K.mix(-0.7, -0.1, ss(t, 0.7, 1.1))),
        brow=(0.7 + 0.3 * turn, -0.35),
        lid=0.05 + blink(t, (0.75, 1.5)),
        mouth={"grin": 1 - turn, "o": turn * 0.8, "smile": 0.2 * turn},
        wide=0.5 * turn,
    )
    a = math.radians(kid["yaw"])
    sd = V((math.cos(a), math.sin(a), 0))
    toe = 16 * max(0, math.sin(t * 9)) * (1 - ss(t, 1.2, 1.4))
    kid["feet"] = {
        "L": (root + sd * 0.095, toe),
        "R": (root - sd * 0.095, 16 * max(0, math.sin(t * 9 + 3)) * (1 - ss(t, 1.2, 1.4))),
    }
    kid["hands"] = {
        s: (root + sd * (k * 0.20) + V((0, -0.05, 0.47 + 0.10 * (1 - ss(t, 0.7, 1.1)) * 0)), (k, 0.6, 0))
        for s, k in (("L", 1), ("R", -1))
    }
    op = 1 - ss(t, 0.75, 1.15)
    wv = [None] * 6
    # the twins wave from their door until it closes
    h = dict(
        root=(-0.045, -0.030 + 0.10 * (1 - op), 0),
        yaw=10,
        mouth="laugh",
        side=-0.1,
        lid=0.08,
        hands={"R": V((-0.10, -0.06, 0.16 + 0.014 * math.sin(t * 16)))},
        grow=0.9,
    )
    tw = dict(
        root=(0.045, -0.030 + 0.10 * (1 - op), 0),
        yaw=-6,
        mouth="laugh",
        side=0.1,
        lid=0.08,
        hands={"L": V((0.10, -0.06, 0.16 + 0.014 * math.sin(t * 16 + 2)))},
        grow=0.9,
    )
    if t > 1.15:
        h = tw = None
    up = K.spring(t, 1.75, 0.5, 0.9)
    b = V(C_BASKET) + V((0.05, -0.12, 0.285))
    wv[0] = (
        dict(
            root=b + V((0, 0, -0.17 + 0.17 * up)),
            yaw=12 + 30 * math.sin((t - 2.0) * 6) * ss(t, 2.0, 2.1),
            lid=0.02,
            brow=(1, 0),
            look=(0.6 * math.sin((t - 2.0) * 6), 0),
            mouth="o" if t < 2.35 else "grin",
            hands={s: b + V((k * 0.055, -0.035, 0.045 - 0.12 * (1 - up))) for s, k in (("L", 1), ("R", -1))},
        )
        if t > 1.7
        else None
    )
    cam = K.mix(V((0.04, -1.98, 0.40)), V((-0.04, -2.02, 0.50)), ss(t, 0.8, d))
    tgt = K.mix(V((0.16, -0.6, 0.44)), V((-0.02, -0.55, 0.50)), ss(t, 0.8, d))
    return dict(
        cam=(cam, tgt, 27, 2.4, K.mix(root + V((0, -0.05, 0.3)), b + V((0, 0, 0.1)), ss(t, 1.5, 1.9))),
        kid=kid,
        hero=h,
        twin=tw,
        folk=wv,
        door=-105 * op,
        lights=dict(moon=0.9, roomf=0.62, night=1.0, gold=2.0 * op),
    )


C_BASKET = (-0.42, -0.62, 0)
FN = (s0, s1, s2, s3, s4, s5, s6, s7, s8, s9)


def animate(r, kid, hero, twin, folk, cam, only=None):
    B = K.Bake()
    base = {n: r[n].data.energy for n in ("moon", "roomf", "night", "tkey", "tcool", "tback", "tfront")}
    cuts = [a + n for a, n in SHOTS]
    for i, cc in CUTS_IN.items():
        cuts += [SHOTS[i][0] + math.ceil(c * FPS - 1e-6) for c in cc]
    away = dict(root=FAR)
    q0 = V((0, 0, 1))
    for i, (a, n) in enumerate(SHOTS):
        if only is not None and i not in only:
            continue
        for k in range(n):
            f, t = a + k + 1, k / FPS
            s = FN[i](t, n / FPS)
            w = f / FPS
            kid.pose(B, f, s.get("kid") or dict(root=FAR))
            hero.pose(B, f, s.get("hero") or away)
            twin.pose(B, f, s.get("twin") or away)
            fl = s.get("folk") or []
            for j, o in enumerate(folk):
                o.pose(B, f, (fl[j] if j < len(fl) else None) or away)
            loc, tgt, lens, fst, foc = s["cam"]
            ST.aim(B, cam, f, loc, tgt, lens, fst * 0.55, foc, 0.0025 if s.get("city") else 0.004)
            B.put(r["door"], "rotation_euler", f, (0, 0, math.radians(s.get("door", 0))))
            tp, td, te = s.get("torch", (FAR, V((0, 0, 1)), 0))
            B.put(r["torch"], "location", f, tp)
            B.put(r["torch"], "rotation_quaternion", f, q0.rotation_difference(V(td)))
            B.put(r["torchspot"].data, "energy", f, te * 4)
            L = s.get("lights", {})
            for nm, e in base.items():
                B.put(r[nm].data, "energy", f, e * L.get(nm, 1.0))
            B.put(r["gold"].data, "energy", f, L.get("gold", 0.0))
            B.put(r["lonely"].data, "energy", f, 2.6 * L.get("lonely", 0.0))
            B.put(r["photoL"].data, "energy", f, 0.35 * L.get("photo", 0.0))
            c = (V(loc) - V(foc)).normalized()
            B.put(r["charL"], "location", f, V(foc) + c * 0.26 + V((-c.y, c.x, 0)) * -0.20 + V((0, 0, 0.24)))
            B.put(r["charL"].data, "energy", f, L.get("char", 1.5 if s.get("city") else 0.5))
            # the town never stops: wheel, balloons, train
            B.put(r["wheel"], "rotation_euler", f, (0, 0.62 * w, 0))
            for j, c in enumerate(r["cabins"]):
                B.put(c, "rotation_euler", f, (0, -0.62 * w + 0.12 * math.sin(w * 2.3 + j), 0))
            for j, (o, p) in enumerate(
                zip(r["balloons"], ((-0.32, 1.62, 0.66), (0.24, 1.22, 0.86), (-0.95, 2.35, 1.22)))
            ):
                B.put(
                    o,
                    "location",
                    f,
                    (p[0] + 0.07 * math.sin(w * 0.55 + j * 2), p[1], p[2] + 0.05 * math.sin(w * 0.8 + j)),
                )
                B.put(
                    o, "rotation_euler", f, (0.05 * math.sin(w * 1.1 + j), 0.05 * math.cos(w * 0.9 + j), w * 0.25 + j)
                )
            for j, (e, ws) in enumerate(r["train"]):
                u = -0.55 * w + j * 0.30
                Rr = 0.52
                B.put(e, "location", f, (Rr * math.cos(u) * 1.0, 1.42 + Rr * math.sin(u) * 0.86, 0.006))
                B.put(e, "rotation_euler", f, (0, 0, math.atan2(-math.cos(u) * 0.86, math.sin(u))))
                for q in ws:
                    B.put(q, "rotation_euler", f, (math.pi / 2, w * 13 % 6.283, 0))
            kp, kr = s.get("key", (V((-0.80, 0.70, 0.195)), (0.12, 0.0, 0.5)))
            B.put(r["key"], "location", f, kp)
            B.put(r["key"], "rotation_euler", f, kr)
            mp, mr = s.get("marble", (FAR, 0))
            B.put(r["marble"], "location", f, mp)
            B.put(r["marble"], "rotation_euler", f, (0, -mr, 0))
            pp, pr = s.get("photo", (FAR, (0, 0, 0)))
            B.put(r["photo"], "location", f, pp)
            B.put(r["photo"], "rotation_euler", f, pr)
            cf = s.get("conf")
            for j, (o, v) in enumerate(r["confetti"]):
                if cf is None or cf < 0.2:
                    B.put(o, "location", f, FAR)
                else:
                    x = cf - 0.2
                    z = 0.10 + v[2] * x - 0.55 * x * x
                    B.put(
                        o,
                        "location",
                        f,
                        (
                            HUG.x + v[0] * (1 - math.exp(-2.5 * x)) / 1.2,
                            HUG.y + 0.14 + v[1] * (1 - math.exp(-2.5 * x)) / 1.2,
                            max(0.008, z),
                        ),
                    )
                    B.put(o, "rotation_euler", f, (x * 7 + j, x * 5 + j * 2, j) if z > 0.01 else (0, 0, j))
    B.write(cuts)
