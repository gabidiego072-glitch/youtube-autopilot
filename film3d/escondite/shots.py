"""The ten beats of "el escondite perfecto": who does what, where the camera is and which lamps are on, frame by frame.
animate() bakes everything; START and SHOTS (seconds) also drive the soundtrack and the captions."""

from __future__ import annotations

import json
import math
from pathlib import Path

import bpy
from mathutils import Quaternion

from film3d.escondite import house as H
from film3d.lib import kit as K

V, ss, keys, wob, UP = K.V, K.ss, K.keys, K.wob, H.UP
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.42, 0.24, 0.32, 0.32, 0.34, 0.34, 0.36, 0.3, 0.3, 0.55]  # air around each line
SHOTS = []
_t = 0.0
for _l, _p in zip(LEN, PAD):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
VOICE_AT = [a / FPS + (0.2 if i == 0 else 0.1) for i, (a, _n) in enumerate(SHOTS)]
FAR = (0.0, 0.0, -30.0)


def walk(P, pos, yaw, dist, step=0.3, lift=0.07, swing=0.5, bounce=0.02, width=1.0, legx=0.068):
    """Feet, arm swing and bounce of a walk that has covered `dist` metres."""
    y = math.radians(yaw)
    fwd, side = V((math.sin(y), -math.cos(y), 0)), V((math.cos(y), math.sin(y), 0))
    ph = dist / (2 * step)
    feet, sw = {}, {}
    for s, k, o in (("L", 1, 0.0), ("R", -1, 0.5)):
        p = (ph + o) % 1
        if p < 0.5:
            a, z, pit = 0.5 - 2 * p, 0.0, 28 * max(0, (p - 0.36) / 0.14)
        else:
            q = (p - 0.5) * 2
            a, z, pit = -0.5 + q * q * (3 - 2 * q), math.sin(math.pi * q), 28 * (1 - q) - 14 * math.sin(math.pi * q)
        feet[s] = (V(pos) + fwd * (a * step) + side * (k * legx * width) + V((0, 0, lift * z)), pit)
        sw[s] = -a * swing
    P.update(
        root=pos,
        yaw=yaw,
        feet=feet,
        swing=sw,
        crouch=P.get("crouch", 0) + bounce * (1 + math.cos(4 * math.pi * ph)) * 0.5,
    )
    P["sway"] = 0.012 * math.sin(2 * math.pi * ph)
    return P


def path(pts, x):
    """Point, heading (deg) and travelled distance at x (0..1) along a smooth polyline."""

    def at(u):
        n = len(pts) - 1
        i = min(n - 1, int(u * n))
        f = u * n - i
        p = [V(pts[max(0, min(n, j))]) for j in (i - 1, i, i + 1, i + 2)]
        return 0.5 * (
            (2 * p[1])
            + (p[2] - p[0]) * f
            + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * f * f
            + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * f**3
        )

    x = K.clamp(x)
    d, prev = 0.0, at(0)
    m = max(1, int(60 * x))
    for i in range(1, m + 1):
        q = at(x * i / m)
        d, prev = d + (q - prev).length, q
    h = at(min(1, x + 0.02)) - at(max(0, x - 0.02))
    return prev, math.degrees(math.atan2(h.x, -h.y)), d


def blink(t, at, w=0.09):
    return max((max(0.0, 1 - abs(t - a) / w) for a in at), default=0.0)


def talk(t, w=1.0):
    """A chattering mouth."""
    a = 0.5 + 0.5 * math.sin(t * 21)
    b = 0.5 + 0.5 * math.sin(t * 12.7 + 1)
    return {"laugh": 0.75 * a * w, "o": 0.7 * b * (1 - a) * w, "smile": 1 - 0.75 * a * w - 0.7 * b * (1 - a) * w}


def off(who):
    return {"root": FAR}


# Each shot returns a dict: cam (loc, target, lens, fstop[, focus point]), kid, dad, cat, door (deg), book (0..1), torch
# (pos, dir, power), lights {name: factor}, bulbs 0..1, curt, peri, ray 0..1, dust, flakes
def s0(t, d):  # from the snow into the house: the secret door opens a crack and he hushes us
    u = keys(t, [(0, 0.0), (1.75, 0.80), (d, 1.0)])
    u = 1 - (1 - K.clamp(t / 2.5)) ** 2.3
    cam = K.mix(V((-0.85, -13.0, 4.0)), V((0.62, -1.95, 1.10)), u) + V((-0.04, 0.16, 0)) * max(0, t - 2.2)
    tgt = K.mix(V((-0.85, 0, 3.3)), V((0.42, 1.0, 0.98)), ss(t, 0.0, 2.1))
    door = -38 * K.spring(t, 0.95, 0.9, 0.8)
    a = ss(t, 1.35, 1.8)
    kid = dict(
        root=(0.52, 0.80, 0),
        yaw=K.mix(-62, 7, a),
        lean=6 - 3 * a,
        head=(2, 0, 6 * a),
        look=(K.mix(-0.7, 0.05, a), 0),
        lid=0.2 + blink(t, (1.45, 2.55)),
        brow=(0.55, -0.1),
        squint=0.25 * a,
    )
    h = K.mix(V((0.27, 0.62, 0.86)), V((0.535, 0.545, 0.80)), a)
    kid["hands"] = {
        "R": (h, (-0.7, -0.1, -0.7), (0.25 * a, 0.1, 1), (0.9, 0.3, 0)),
        "L": ((0.70, 0.62, 0.62), (0.8, 0.4, -0.4), (-0.6, -0.6, 0.3), None),
    }
    kid["grip"] = {"R": "point"}
    w = ss(t, 2.55, 2.8)
    if w > 0:  # and beckons us in
        c = 0.5 + 0.5 * math.sin((t - 2.6) * 15)
        curl = K.mix(0.1, K.mix(-1.0, 0.35, c), w)
        kid["hands"]["R"] = (K.mix(h, V((0.33, 0.50, 0.88 + 0.03 * c)), w), (-0.8, 0.2, -0.6), (0.1, curl, 1), (0.9, 0.3, 0))
        kid["grip"] = {"R": "open" if w > 0.5 else "point"}
        kid["crouch"], kid["head"] = 0.02 * c * w, (2 - 5 * c * w, 0, 6 + 6 * w)
    kid["mouth"] = (
        {"o": 0.45 * a, "smile": 1 - 0.45 * a}
        if t < 2.5
        else {"grin": ss(t, 2.5, 2.8), "o": 0.45 * (1 - ss(t, 2.5, 2.8)), "smile": 0.55 * (1 - ss(t, 2.5, 2.8))}
    )
    pos = V((-2.15 + 0.25 * t * 0.35, 1.0, 0))
    td = V((-0.8 + 0.35 * math.sin(t * 2.2), 0.45, -0.35)).normalized()
    dad = walk(
        dict(
            lean=10,
            head=(8, 10 * math.sin(t * 2.2), 0),
            look=(0.3 * math.sin(t * 2.2), -0.3),
            mouth="rest",
            brow=(0.3, 0.2),
        ),
        pos,
        -55,
        0.2 * t,
        0.3,
        0.05,
        0.2,
        legx=0.1,
    )
    hand = pos + V((-0.42, -0.08, 1.12))
    dad["hands"], dad["grip"] = {"R": (hand, None, None, None)}, {"R": "grip"}
    return dict(cam=(cam, tgt, 38, 5.6, (0.5, 0.75, 1.0)), kid=kid, dad=dad, door=door, torch=(hand + V((-0.04, -0.02, 0.0)), td, 45), cat=((-1.0, 0.62, UP), -10, wob(t, 1), 0),
                lights=dict(gold=0.9 * ss(t, 0.95, 1.5), ext=1), dust=1, flakes=1)  # fmt: skip


def s1(t, d):  # dad counts with his hands over his eyes; the kid dashes off behind him
    c = 0.5 + 0.5 * math.sin(t * 9)
    dad = dict(
        root=(-2.32, 0.72, 0),
        yaw=14,
        lean=4 + 2 * math.sin(t * 9),
        roll=2 * math.sin(t * 4.5),
        head=(4 + 5 * c, 0, 4 * math.sin(t * 4.5)),
        mouth=talk(t * 0.75),
        lid=1.0,
        brow=(0.3, 0),
    )
    y = V((math.sin(math.radians(14)), -math.cos(math.radians(14)), 0))
    x = V((-y.y, y.x, 0))
    hc = V((-2.32, 0.72, 0)) + y * (0.075 + 0.014 * c) + V((0, 0, 1.655 - 0.012 * c))
    dad["hands"] = {
        s: (
            hc + y * 0.20 + x * (k * 0.15) + V((0, 0, -0.095)),
            (k * 0.9, -0.3, -0.5),
            (-k * 0.75, 0.05, 0.62),
            (0, 1, 0),
        )
        for s, k in (("L", 1), ("R", -1))
    }
    dad["grip"] = {"L": "open", "R": "open"}
    pts = [(-1.45, 0.75, 0), (-0.95, 0.85, 0), (-0.85, 1.6, 0), (-1.25, 2.3, 0), (-1.7, 2.55, 0)]
    x0 = K.clamp((t - 0.55) / 1.75) ** 1.25
    p, yaw, dist = path(pts, x0)
    if t < 0.62:
        a = ss(t, 0.35, 0.62)
        kid = dict(root=pts[0], yaw=K.mix(-55, 92, a), mouth="grin", head=(-6, 0, 6), look=(-0.4, 0.5), brow=(0.7, 0), crouch=0.05 + 0.05 * math.sin(t * 20), lid=0.15,
                   hands={s: (V(pts[0]) + V((k * 0.12, -0.2, 0.75)), (k, 0.3, -0.5), None, None) for s, k in (("L", 1), ("R", -1))})  # fmt: skip
    else:
        kid = walk(
            dict(lean=17, head=(-12, 0, 0), mouth="grin", brow=(0.7, 0), crouch=0.04, look=(0, 0.1)),
            p,
            yaw,
            dist,
            0.42,
            0.15,
            1.1,
            0.045,
        )
    cam = V((-1.62 + 0.10 * t, -2.2 + 0.09 * t, 1.2))
    return dict(
        cam=(cam, V((-1.62, 1.1, 1.12)), 31, 4.0, (-2.3, 0.6, 1.5)),
        kid=kid,
        dad=dad,
        cat=((-2.95, 1.62, 0.46), 35, wob(t, 2), 0),
        lights={},
        dust=0.6,
    )


def s2(t, d):  # behind the curtain: two shoes stick out, and the torch finds them
    f = ss(t, 0.75, 1.25)
    wig = lambda s, o: 16 * max(0.0, math.sin((t - 0.6) * 11 + o)) * ss(t, 0.7, 0.9) * (1 - ss(t, 1.5, 1.7))  # noqa: E731
    base = V((-1.78, 2.72, 0))
    kid = dict(
        root=base,
        yaw=0,
        mouth="smile",
        feet={"L": (base + V((0.085, -0.115, 0)), -wig("L", 0)), "R": (base + V((-0.085, -0.115, 0)), -wig("R", 2.2))},
        hands={s: (base + V((k * 0.15, 0.05, 0.5)), None) for s, k in (("L", 1), ("R", -1))},
    )
    pos = V((-2.62 + 0.22 * ss(t, 0, 1.0), 1.12, 0))
    dad = walk(
        dict(lean=8 + 10 * f, head=(14 * f, -8, 0), mouth="smirk", look=(0, -0.4), brow=(0.4, 0)),
        pos,
        160,
        0.22 * ss(t, 0, 1.0),
        0.3,
        0.05,
        0.1,
        legx=0.1,
    )
    hand = pos + V((0.40, 0.30, 0.98))
    aim = K.mix(V((-1.35, 2.85, 1.35)), V((-1.78, 2.5, 0.08)), f)
    dad["hands"], dad["grip"] = {"R": (hand, None, None, None)}, {"R": "grip"}
    cam = K.mix(V((-1.35, -0.35, 0.95)), V((-1.62, 0.95, 0.34)), ss(t, 0.35, 1.45))
    tgt = K.mix(V((-1.72, 2.6, 0.98)), V((-1.78, 2.6, 0.36)), ss(t, 0.35, 1.35))
    return dict(
        cam=(cam, tgt, 34, 2.8, (-1.78, 2.48, 0.2)),
        kid=kid,
        dad=dad,
        curt=1 + 0.04 * math.sin(t * 9),
        torch=(hand, (aim - hand).normalized(), 34),
        lights=dict(lamp=0.7, fillL=0.65),
        dust=0.4,
    )


def s3(t, d):  # under the bed, and the cat who can't keep a secret
    e = ss(t, 0.95, 1.2)
    base = V((-2.38, 1.92, UP))
    kid = dict(
        root=base,
        yaw=0,
        crouch=0.37,
        lean=84,
        head=(-4 + 6 * e, 14 * e, 7 - 12 * e),
        look=(0.1 + 0.65 * ss(t, 0.55, 0.75), 0.1),
        lid=0.2 - 0.2 * e + blink(t, (0.45,)),
        wide=e,
        brow=(0.2 + 0.8 * e, -0.2 - 0.6 * e),
    )
    kid["mouth"] = {"smile": 1 - e, "eek": e}
    kid["hands"] = {
        s: (base + V((k * 0.21, -0.80, 0.03)), (k, 0.2, 0.6), (-k * 0.25, -1, 0.05), (0, 0, -1))
        for s, k in (("L", 1), ("R", -1))
    }
    kid["grip"] = {"L": "open", "R": "open"}
    kid["feet"] = {s: (base + V((k * 0.08, 0.42, 0.02)), 85) for s, k in (("L", 1), ("R", -1))}
    x = K.clamp(t / 0.6)
    cx = K.mix(-0.75, -1.70, 1 - (1 - x) ** 2)
    hop = 0.05 * abs(math.sin(x * math.pi * 3)) * (1 - x * 0.5)
    paw = ss(t, 0.75, 0.95) * (0.8 + 0.2 * math.sin(t * 13))
    dad = off(0)
    src = V((-1.1, -0.35, UP + 1.6))
    aim = K.mix(V((-1.3, 1.2, UP + 0.05)), V((-2.36, 1.2, UP + 0.32)), ss(t, 0.95, 1.2))
    cam = K.mix(V((-1.80, -0.75, UP + 0.50)), V((-1.98, -0.38, UP + 0.42)), ss(t, 0, d))
    return dict(cam=(cam, V((-2.08, 1.2, UP + 0.40)), 31, 2.8, (-2.36, 1.0, UP + 0.35)), kid=kid, dad=dad, cat=((cx, 0.96, UP + hop), -38, wob(t, 3) * 0.4 + 0.3 * e, paw), torch=(src, (aim - src).normalized(), 75 * ss(t, 0.85, 1.0)),
                lights=dict(night=1, fillB=0.55), dust=0.2)  # fmt: skip


BOOKP = V((-0.345, 1.0, 1.05))


def s4(t, d):  # the red book, and the bookcase swings open in a burst of golden light
    pull = ss(t, 0.62, 1.02)
    op = K.clamp((t - 1.38) / 1.15)
    door = -72 * (1 - (1 - op) ** 2.2)
    b = ss(t, 1.35, 1.8)
    pos = K.mix(V((-0.74, 0.93, 0)), V((-1.18, 0.36, 0)), b)
    hopz = 0.10 * math.sin(math.pi * K.clamp((t - 1.38) / 0.4))
    pos.z = hopz
    w = ss(t, 1.5, 1.8)
    go = K.clamp((t - 2.35) / 0.85)
    go = go * go * (3 - 2 * go)
    pos = K.mix(pos, V((-0.42, 0.86, 0)), go)
    kid = dict(
        root=pos,
        yaw=K.mix(K.mix(72, 24, b), 62, ss(t, 2.3, 2.55)),
        lean=6 * (1 - b) - 9 * w,
        head=(-4 - 6 * w, -22 + 26 * w, 0),
        look=(0.15 + 0.5 * w, 0.2),
        lid=0.2 - 0.2 * w,
        wide=w,
        brow=(0.3 + 0.8 * w, -0.1),
        mouth={"smirk": 1 - w, "wow": w},
    )
    hb = BOOKP + V((-0.055, -0.01, 0.085)) + V((-0.10, 0, -0.03)) * pull
    rest = pos + V((0.05, -0.22, 0.52))
    r0 = K.mix(rest, hb, ss(t, 0.15, 0.55))
    up = {
        s: pos + V((0.12 + 0.05 * k, -0.12 + 0.30 * k, 0.86 + 0.04 * math.sin(t * 10 + k)))
        for s, k in (("L", 1), ("R", -1))
    }
    rr = K.mix(r0, up["R"], ss(t, 1.3, 1.6))
    lf = K.mix(pos + V((0.05, 0.22, 0.52)), up["L"], ss(t, 1.3, 1.6))
    kid["hands"] = {
        "R": (rr, (-0.7, 0.3, -0.6), (0.1, -1, 0.1 + 0.9 * w), (0.6, 0, -0.6)),
        "L": (lf, (0.7, 0.3, -0.6), (0, -1, 0.9 * w), None),
    }
    if go > 0:  # he cannot wait and runs in
        walk(kid, pos, kid["yaw"], 0.9 * go, 0.26, 0.08, 0)
    kid["grip"] = {"R": "relax" if t < 1.45 else "open", "L": "open" if t > 1.45 else "relax"}
    cam = K.mix(V((-1.50, -1.10, 1.22)), V((-1.18, -1.70, 1.16)), ss(t, 1.1, 2.2))
    return dict(cam=(cam, K.mix(V((-0.5, 0.95, 1.05)), V((-0.72, 1.0, 1.04)), b), 30, 3.2, K.mix(V((-0.7, 0.9, 1.0)), V((-1.1, 0.4, 1.0)), b)), kid=kid, dad=off(0), door=door, book=pull * (1 - 0.0 * b), lights=dict(gold=3.2 * ss(t, 1.38, 2.0), lamp=0.6, fillL=0.5, fairy=2.2, lantern=1.6),
                dust=1.6 * b, peri=False)  # fmt: skip


def s5(t, d):  # inside: the fairy lights wake up one by one
    on = K.clamp((t - 0.35) / 1.15)
    p, yaw, dist = path([(-0.25, 1.0, 0), (0.3, 0.98, 0), (0.80, 0.92, 0)], ss(t, -0.35, 1.15))
    tn = ss(t, 0.95, 1.4)
    kid = walk(dict(lean=2), p, K.mix(yaw, 25 + 14 * math.sin((t - 1.2) * 1.8), tn), dist, 0.24, 0.05, 0.4 * (1 - tn))
    w = ss(t, 0.7, 1.1)
    kid.update(
        head=(-16 * w, 26 * math.sin(t * 1.7) * w, 0),
        look=(0.45 * math.sin(t * 1.7 + 0.4), 0.55 * w),
        lid=0.15 * (1 - w) + blink(t, (1.75,)),
        wide=0.6 * w,
        brow=(0.9 * w, -0.1),
        mouth={"wow": w * (1 - ss(t, 1.75, 2.05)), "laugh": ss(t, 1.75, 2.05), "smile": 1 - w},
    )
    j = ss(t, 1.75, 2.0)
    kid["crouch"] = kid["crouch"] * (1 - tn) + 0.05 * abs(math.sin((t - 1.8) * 7)) * j
    kid["hands"] = {
        s: (
            K.mix(p + V((k * 0.18, -0.06, 0.50)), p + V((k * 0.36, -0.08, 0.98 + 0.03 * math.sin(t * 14 + k))), j),
            (k * 0.6, 0.6, -0.5),
            (k * 0.35, -0.1, K.mix(-1, 1, j)),
            (0, -1, 0),
        )
        for s, k in (("L", 1), ("R", -1))
    }
    kid["grip"] = {"L": "open", "R": "open"} if j > 0.4 else {}
    cam = K.mix(V((0.45, -3.15, 1.42)), V((0.98, -1.72, 1.12)), 1 - (1 - K.clamp(t / d)) ** 2)
    return dict(cam=(cam, K.mix(V((0.75, 1.2, 1.22)), V((0.93, 1.2, 1.10)), ss(t, 0, d)), 28, 4.0, p + V((0, -0.1, 1.0))), kid=kid, dad=off(0), door=-60 + 45 * ss(t, 1.2, 2.4), bulbs=on, lights=dict(fairy=on, lantern=0.35 + 0.65 * on, fillN=0.25 + 0.85 * on, fillL=0.5), dust=1.2, peri=False)  # fmt: skip


KP = V((0.475, 0.62, 0))


def s6(t, d):  # the periscope: the picture travels down two mirrors to his eye
    kid = dict(
        root=KP,
        yaw=-90,
        crouch=0.085,
        lean=3,
        head=(0, 0, 3 * math.sin(t * 2)),
        look=(0, 0),
        lid=(0.95, 0.1),
        squint=0.35,
        brow=((0.0, 0.2), (0.7, 0)),
        mouth={"grin": 1},
    )
    kid["hands"] = {
        s: (V((0.225, 0.62 + k * 0.10, 0.80)), (k * 0.8, 0.2, -0.7), (0.0, -0.6, 0.75), (-k, 0, 0))
        for s, k in (("L", -1), ("R", 1))
    }
    kid["grip"] = {"L": "grip", "R": "grip"}
    look = 32 * math.sin(t * 2.3)
    pos = V((-1.62, 0.95, 0))
    dad = dict(
        root=pos,
        yaw=10 + 0.7 * look,
        lean=9,
        twist=0.3 * look,
        head=(10, 0.5 * look, 0),
        look=(look / 60, -0.3),
        mouth="worry",
        brow=(0.2, -0.5),
        lid=0.25 + blink(t, (0.6, 1.4)),
    )
    q = ss(t, 2.35, 2.55) if t >= 1.72 else 0.0
    yw = math.radians(K.mix(dad["yaw"], 62, q))
    fw, sd = V((math.sin(yw), -math.cos(yw), 0)), V((math.cos(yw), math.sin(yw), 0))
    hand = pos + fw * 0.44 + sd * 0.20 + V((0, 0, 1.12))
    td = (fw * 0.5 + V((0.35, 0.25, -0.75))).normalized()
    dad["hands"] = {
        "L": (hand, None, None, None),
        "R": (pos + sd * -0.27 + fw * 0.10 + V((0, 0, 1.0)), (-0.9, 0.3, -0.2), (0.7, -0.2, -0.5), None),
    }
    dad["grip"] = {"L": "grip"}
    ray = K.clamp((t - 0.12) / 0.75)
    if t < 1.72:
        c = 1 - (1 - K.clamp(t / 1.72)) ** 1.8
        cam = K.mix(V((0.62, -1.15, 0.98)), V((-0.62, -3.15, 1.36)), c)
        tgt = K.mix(V((0.36, 0.6, 0.97)), V((-0.66, 0.9, 1.26)), c)
        cm = (cam, tgt, 33, 3.5, K.mix(V((0.4, 0.5, 1.0)), V((-0.5, 0.75, 1.0)), c))
    else:  # what he sees: dad from above, who suddenly looks straight up at us
        dad.update(
            yaw=K.mix(dad["yaw"], 62, q),
            head=(K.mix(10, -20, q), K.mix(0.5 * look, 0, q), 6 * q),
            look=(K.mix(look / 60, 0.0, q), K.mix(-0.3, 0.55, q)),
            brow=(0.2 + 0.7 * q, -0.5 * (1 - q)),
            mouth={"worry": 1 - q, "o": q},
            lid=0.25 - 0.2 * q,
        )
        cm = (V((-0.36, 0.62, 2.02)), V((-1.62, 0.9, 1.42)), 27, 5.6, (-1.6, 0.9, 1.5))
        kid = off(0)
    return dict(
        cam=cm,
        kid=kid,
        dad=dad,
        torch=(hand, td, 60),
        ray=ray if t < 1.72 else 0,
        lights=dict(fillL=1.0),
        dust=0.5,
        door=0,
    )


def s7(t, d):  # two hand-spans of wall between them
    x = path([(-1.75, 0.62, 0), (-1.25, 0.6, 0), (-0.72, 0.58, 0)], ss(t, 0.0, 1.75))
    dad = walk(dict(), x[0], K.mix(74, 40, ss(t, 1.5, 1.9)), x[2], 0.3, 0.06, 0.25, legx=0.1)
    look = keys(t, [(0.0, 0.0), (0.4, 1.0), (0.75, 1.0), (1.05, -1.0), (1.5, -0.9), (1.85, 0.1)])
    lk = ss(t, 1.9, 2.15) - ss(t, 2.45, 2.7)
    dad.update(
        lean=6 - 8 * max(0, look) + 8 * max(0, -look),
        head=(-22 * look + 2, 8 * lk + K.mix(0, 30, ss(t, 2.5, 2.8)), 5 * lk),
        look=(0.4 * lk, 0.5 * look),
        brow=(0.4 + 0.3 * lk, -0.4 * lk),
        mouth={"worry": 1 - lk, "smirk": lk},
        lid=0.22 + blink(t, (1.8, 2.75)),
    )
    hand = x[0] + V((0.30, -0.34, 1.10 + 0.22 * look))
    td = V((0.75, 0.25, 0.75 * look - 0.1)).normalized()
    dad["hands"], dad["grip"] = {"L": (hand, None, None, None)}, {"L": "grip"}
    tr = 0.004 * math.sin(t * 60) * ss(t, 1.2, 1.7)
    base = V((0.335 + tr, 0.52, 0))
    kid = dict(
        root=base,
        yaw=30,
        lean=-3,
        crouch=0.02,
        head=(-2, -14 - 8 * ss(t, 1.0, 1.7), -3),
        look=(-0.75 - 0.2 * ss(t, 1.0, 1.7), 0.35),
        lid=0.0 + blink(t, (0.7,)),
        wide=0.4 + 0.6 * ss(t, 1.2, 1.7),
        brow=(0.9, -0.75),
        mouth="eek",
        shrug=0.02,
    )
    fy = math.radians(12)
    f = V((math.sin(fy), -math.cos(fy), 0))
    sd = V((-f.y, f.x, 0))
    kid["hands"] = {
        s: (base + f * 0.265 + sd * (k * 0.10) + V((0, 0, 0.83)), (k, -0.1, -0.5), (-k * 0.85, 0.12, 0.45), (0, 1, 0))
        for s, k in (("L", 1), ("R", -1))
    }
    kid["grip"] = {"L": "open", "R": "open"}
    cam = K.mix(V((-0.62, -2.95, 1.25)), V((-0.17, -2.1, 1.22)), ss(t, 0.0, 2.2))
    return dict(
        cam=(cam, K.mix(V((-0.70, 0.6, 1.18)), V((-0.17, 0.6, 1.20)), ss(t, 0, 2.0)), 33, 4.0, (-0.1, 0.42, 1.2)),
        kid=kid,
        dad=dad,
        door=0,
        torch=(hand, td, 45),
        lights=dict(fairy=0.55, lantern=0.5, fillN=0.75),
        bulbs=0.7,
        dust=0.7,
        peri=False,
    )


PH = H.PHOTO


def s8(t, d):  # the old photograph
    base = V((1.02, 1.62, 0.0))
    if t < 1.15:  # he finds it with the torch
        base = V((0.86, 1.42, 0.0))
        kid = dict(root=base, yaw=152, lean=4, head=(-5, 4, 4), look=(0, 0.2), mouth="o", brow=(0.6, 0))
        hand = V((1.10, 1.72, 0.92))
        kid["hands"], kid["grip"] = {"R": (hand, (-0.8, 0.3, -0.5), None, None)}, {"R": "grip"}
        aim = K.mix(V((0.6, 2.5, 1.4)), PH, ss(t, 0.0, 0.5))
        cam = K.mix(V((1.32, 0.02, 1.42)), V((1.30, 0.50, 1.32)), ss(t, 0, 1.4))
        return dict(
            cam=(cam, V((1.04, 2.2, 1.16)), 33, 2.8, PH),
            kid=kid,
            dad=off(0),
            torch=(hand, (aim - hand).normalized(), 26),
            lights=dict(fairy=0.6, lantern=0.7, fillN=0.6),
            bulbs=0.8,
            dust=0.8,
            peri=False,
        )
    if t < 2.42:  # the boy in it wears dad's glasses
        u = ss(t, 0.95, 2.6)
        cam = K.mix(V((1.24, 1.55, 1.19)), V((1.195, 2.12, 1.235)), u)
        src = V((0.7, 1.5, 1.5))
        return dict(
            cam=(cam, K.mix(PH, PH + V((-0.0, 0, 0.035)), u), 42, 4.0, PH),
            kid=off(0),
            dad=off(0),
            torch=(src, (PH + V((0.02, 0, 0.03)) - src).normalized(), 3.5),
            lights=dict(fairy=0.9, lantern=1.0, fillN=0.9),
            bulbs=0.9,
            dust=0.8,
            peri=False,
        )
    q = t - 2.42  # he turns round... and there is dad
    e = ss(q, 0.05, 0.3)
    kid = dict(
        root=(1.0, 1.35, 0),
        yaw=K.mix(30, -8, e),
        lean=-3 * e,
        head=(-3, -20 * e, 5),
        look=(-0.75 * e, 0.45 * e),
        wide=e,
        lid=0.12 * (1 - e),
        brow=(1.0 * e, -0.2),
        mouth={"wow": e, "o": 1 - e},
    )
    kid["hands"] = {
        s: (V((1.0 + k * 0.17, 1.13, 0.72 + 0.12 * e)), (k, 0.2, -0.5), (0, -0.5, 1), (0, -1, 0))
        for s, k in (("L", 1), ("R", -1))
    }
    kid["grip"] = {"L": "open", "R": "open"}
    dad = dict(
        root=(0.10, 0.98, 0), yaw=42,
        lean=24,
        head=(-14, -6, 8),
        look=(0.3, -0.35),
        mouth="grin",
        brow=(0.6, 0),
        lid=0.22,
        squint=0.15,
        crouch=0.06,
    )
    dad["hands"] = {"L": (V((0.32, 1.42, 1.1)), (0.7, 0.4, -0.4), None, None)}
    return dict(
        cam=(V((0.50, -1.62 + 0.1 * q, 1.18)), V((0.44, 1.0, 1.14)), 30, 4.0, (0.9, 1.1, 1.05)),
        kid=kid,
        dad=dad,
        door=-70,
        lights=dict(gold=0.05, fairy=1.1, fillN=1.2),
        dust=0.8,
        peri=False,
    )


def s9(t, d):  # side by side: it was his, too
    kb, db = V((1.22, 1.22, 0.0)), V((0.60, 1.28, 0.0))
    l1 = ss(t, 0.0, 0.3) * (1 - ss(t, 1.55, 1.85))
    sh = ss(t, 1.75, 2.15)
    bob = 0.010 * math.sin(t * 17) * l1
    kid = dict(
        root=kb,
        yaw=-8,
        crouch=0.45 - 0.265 + bob,
        lean=-6,
        roll=-5,
        head=(-6 * l1 + 2, K.mix(-26, 0, sh), 6 + 4 * math.sin(t * 15) * l1),
        look=(K.mix(-0.7, 0, sh), K.mix(0.35, 0, sh)),
        lid=0.15 + 0.45 * l1 + blink(t, (1.7, 2.6)),
        squint=0.5 * l1 + 0.2,
        brow=(0.6, 0),
        mouth={"laugh": l1, "grin": 1 - l1},
        knees=0.25,
    )
    kid["feet"] = {s: (kb + V((k * 0.10 - 0.05, -0.42, 0.0)), -22) for s, k in (("L", 1), ("R", -1))}
    kid["hands"] = {
        "L": (kb + V((0.14, -0.24, 0.40)), (0.9, 0.3, 0), (-0.3, -1, 0), None),
        "R": (kb + V((-0.15, -0.24, 0.42)), (-0.9, 0.3, 0), (0.3, -1, 0), None),
    }
    dad = dict(
        root=db,
        yaw=8,
        crouch=0.86 - 0.30 + bob,
        lean=-3,
        roll=6,
        head=(K.mix(10, 2, sh), K.mix(24, -2, sh), -6 + 4 * sh),
        look=(K.mix(0.6, 0, sh), K.mix(-0.5, 0, sh)),
        squint=0.45 * l1 + 0.25,
        brow=(0.5, 0),
        mouth={"laugh": l1, "o": 0.35 * sh, "smile": (1 - l1) * (1 - 0.35 * sh)},
        knees=0.3,
    )
    wink = ss(t, 2.45, 2.6) * (1 - ss(t, 3.0, 3.15))
    dad["lid"] = (0.22 + 0.4 * l1 + 0.78 * wink, 0.22 + 0.4 * l1)
    dad["feet"] = {s: (db + V((k * 0.13, -0.66, 0.0)), -15) for s, k in (("L", 1), ("R", -1))}
    lap = db + V((-0.16, -0.36, 0.58))
    lips = db + V((-0.005, -0.255, 0.885))
    dad["hands"] = {
        "L": (
            K.mix(kb + V((-0.05 + 0.045 * math.sin(t * 15), -0.17, 1.17 + 0.012 * math.cos(t * 30))), kb + V((0.02, 0.10, 0.62)), ss(t, 1.35, 1.75)),
            (0.3, 0.5, -1.0),
            (0.8, -0.3, -0.45),
            (0, -1, -0.3),
        ),
        "R": (K.mix(lap, lips, sh), (-0.9, 0.0, -0.6), (0.18 * sh, K.mix(-1, 0.05, sh), sh), (0.9, 0.2, 0)),
    }
    dad["grip"] = {"R": "point" if sh > 0.3 else "relax"}
    cam = K.mix(V((0.86, -1.72, 1.0)), V((0.80, -1.22, 0.96)), ss(t, 0, d))
    return dict(
        cam=(cam, V((0.86, 1.2, 0.84)), 32, 3.5, (0.9, 1.05, 0.9)),
        kid=kid,
        dad=dad,
        cat=((0.15, 0.82, 0), 22, wob(t, 4), 0),
        door=-40 * (1 - ss(t, 0.0, 1.3)),
        lights=dict(fairy=1.2, fillN=1.15),
        dust=1,
        peri=False,
    )


FN = (s0, s1, s2, s3, s4, s5, s6, s7, s8, s9)
CUTS_IN = {6: (1.72,), 8: (1.15, 2.42)}  # cuts inside a beat (seconds)


def animate(rig, kid, dad, cam, only=None):
    B = K.Bake()
    r = rig
    base = {
        n: r[n].data.energy
        for n in ("lamp", "lantern", "night", "moonL", "moonB", "fillL", "fillN", "fillB", "ext", "gold")
    }
    base["gold"], fairy0 = 55.0, r["fairy"][0].data.energy
    cuts = [a + n for a, n in SHOTS]
    for i, cc in CUTS_IN.items():
        cuts += [SHOTS[i][0] + math.ceil(c * FPS - 1e-6) for c in cc]
    kid._q, dad._q = {}, {}
    q0 = V((0, 0, 1))
    for i, (a, n) in enumerate(SHOTS):
        if only is not None and i not in only:
            continue
        for k in range(n):
            f, t = a + k + 1, k / FPS
            s = FN[i](t, n / FPS)
            kid.pose(B, f, s["kid"])
            dad.pose(B, f, s["dad"])
            loc, tgt, lens, fst = s["cam"][:4]
            loc = V(loc) + V((wob(f / FPS, 1), wob(f / FPS, 2) * 0.5, wob(f / FPS, 3))) * 0.007
            q = (V(tgt) - loc).to_track_quat("-Z", "Y")
            fw = q @ V((0, 0, -1))
            B.put(cam, "location", f, loc)
            B.put(cam, "rotation_quaternion", f, q)
            B.put(cam.data, "lens", f, lens)
            B.put(
                cam.data,
                "dof.focus_distance",
                f,
                max(0.2, (V(s["cam"][4]) - loc).dot(fw)) if len(s["cam"]) > 4 else (V(tgt) - loc).length,
            )
            B.put(cam.data, "dof.aperture_fstop", f, fst * 0.35)
            B.put(r["door"], "rotation_euler", f, (0, 0, math.radians(s.get("door", 0))))
            B.put(r["book"], "rotation_euler", f, (0, math.radians(-26 * s.get("book", 0)), 0))
            B.put(r["book"], "location", f, V((-0.32, 1.0, 1.0)) - H.HINGE + V((-0.07, 0, 0.0)) * s.get("book", 0))
            c = s.get("cat", (FAR, 0, 0, 0))
            B.put(r["cat"], "location", f, c[0])
            B.put(r["cat"], "rotation_euler", f, (0, 0, math.radians(c[1])))
            B.put(r["cath"], "rotation_euler", f, (0.08 * c[2], 0.12 * c[2], 0.5 * c[2]))
            B.put(r["catpaw"], "rotation_euler", f, (-1.5 * c[3], 0, 0))
            B.put(r["cattail"], "rotation_euler", f, (0, 0, 0.35 * math.sin(t * 3.1)))
            tp, td, te = s.get("torch", (FAR, (0, 0, 1), 0))
            B.put(r["torch"], "location", f, tp)
            B.put(r["torch"], "rotation_quaternion", f, q0.rotation_difference(V(td)))
            B.put(r["torchspot"].data, "energy", f, te * 4)
            L = s.get("lights", {})
            for nm, e in base.items():
                B.put(
                    r[nm].data,
                    "energy",
                    f,
                    e
                    * L.get(nm, 0.0 if nm in ("gold", "ext") else 1.0)
                    * (1 + (0.06 * wob(f / FPS, 7, 2.2) if nm == "lantern" else 0)),
                )
            for o in r["fairy"]:
                B.put(o.data, "energy", f, fairy0 * L.get("fairy", 1.0))
            bl = s.get("bulbs", 1.0)
            for j, o in enumerate(r["bulbs"]):
                x = K.clamp((bl * 1.25 - j / len(r["bulbs"])) * 9) if i == 5 else bl
                pop = 1 + 1.2 * math.sin(math.pi * x) if i == 5 else 1 + 0.15 * wob(f / FPS, j, 0.8)
                B.put(o, "color", f, (x * pop, x * pop, x * pop, 1))
            B.put(r["curt"].data.shape_keys, 'key_blocks["bulge"].value', f, s.get("curt", 0.0))
            B.put(r["peri"], "location", f, (0, 0, 0) if s.get("peri", True) and i == 6 else FAR)
            tot, ray = sum(o["len"] for o in r["ray"]), s.get("ray", 0.0)
            left = ray * tot
            for o in r["ray"]:
                x = K.clamp(left / o["len"])
                left -= o["len"]
                B.put(o, "scale", f, (1, 1, max(1e-4, x * o["len"])))
                B.put(o, "hide_render", f, 0.0 if x > 0.001 else 1.0)
            B.put(
                r["dust"],
                "location",
                f,
                (0.05 * wob(f / FPS, 5, 0.12), 0.04 * wob(f / FPS, 6, 0.1), 0.05 * wob(f / FPS, 8, 0.09)),
            )
            B.put(r["dust"], "hide_render", f, 0.0 if s.get("dust", 0) > 0.3 else 1.0)
            hz = bpy.data.objects.get("haze")
            if hz:  # the mist costs a third of the render: only where a beam of light crosses the air
                B.put(hz, "hide_render", f, 0.0 if i in (2, 4, 7) else 1.0)
            for j in (0, 1):
                fl = bpy.data.objects.get(f"flakes{j}")
                if fl:
                    B.put(fl, "location", f, (0.25 * math.sin(t * 0.9 + j * 2), 0.0, -(0.75 + 0.35 * j) * t))
                    B.put(fl, "hide_render", f, 0.0 if i == 0 else 1.0)
    B.write(cuts)
    return cuts


_ = Quaternion
