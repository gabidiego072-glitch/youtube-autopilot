"""The twelve beats of "100 días bajo el mar en un submarino": who does what, the camera, the lamps and the water.
What is too big to be keyed (arms of the octopus, fish, bubbles, waves) is set by before(), from STATE."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from film3d.bunker.shots import pose_mouse, rel, shake, sit
from film3d.escondite.shots import blink, talk
from film3d.lib import kit as K
from film3d.lib import studio as ST
from film3d.submarino import boat as T
from film3d.submarino import octopus as O
from film3d.submarino import sea as W
from film3d.submarino import water as A

V, ss, wob, FAR, SO, TOP = K.V, K.ss, K.wob, T.FAR, W.SO, A.TOP
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.25, 0.40, 0.40, 0.45, 0.60, 0.45, 0.55, 0.75, 0.60, 0.55, 0.65, 0.55]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {2: (1.30,), 4: (1.02,), 10: (0.62,)}  # cuts inside a line
SIDES = (("L", 1), ("R", -1))
STATE = {}
BLASTS = ((0.06, (-4.6, 3.4, 4.6)), (0.42, (4.8, 1.2, 5.4)), (0.72, (-2.2, 5.0, 6.6)))
KNOCK = (2.02, 2.28, 2.54)


def lerp(a, b, x):
    return a + (b - a) * x


# ---------------------------------------------------------------- the arms of the octopus

ORDER = [math.radians(-157.5 + 45 * j) for j in range(8)]


def base(M, j):
    a = ORDER[j]
    return M @ V((1.30 * math.sin(a), 0.1 - 1.20 * math.cos(a), -1.0)), (M.to_3x3() @ V((math.sin(a), -math.cos(a), -0.25))).normalized()


def free(M, t, j, k0=-0.75, k1=2.6, length=9.5, wave=0.32, side=0.35, speed=1.5):
    b, o = base(M, j)
    return (*O.curl(b, o, V((0, 0, 1)), length, k0, k1 + 0.5 * math.sin(j * 2.1), 2.2, wave, t * speed + j * 1.3, side), 1.0)


HULL = ((-7.5, 0.3), (-6.7, 0.62), (-5.5, 1.25), (-4.1, 1.90), (-2.7, 2.25), (-1.0, 2.36), (1.2, 2.36), (2.9, 2.18), (3.4, 1.95))
YS = {3: 2.35, 4: 2.35, 2: 0.0, 5: 0.0, 1: -2.3, 6: -2.3, 0: -4.3, 7: -4.3}


def hug(M, S, j, wrap=1.0, t=0.0):
    """Round the hull of the submarine (its matrix S)."""
    b, _ = base(M, j)
    lb = S.inverted() @ b
    k = 1 if lb.x > 0 else -1
    y1 = YS[j]
    rr = float(np.interp(y1, [q[0] for q in HULL], [q[1] for q in HULL]))
    pts = [lb]
    if j in (3, 4):
        pts.append(V((k * 1.45, -0.6, 3.75)))
    for i, a in enumerate(np.linspace(38, 38 + 205 * wrap, 7)):
        th = 0.50 - 0.05 * i
        a = math.radians(a)
        pts.append(V((k * (rr + th) * math.sin(a), y1 + 0.10 * i * (1 if y1 > 1 else -1) * 0.8 + 0.05 * math.sin(t * 3 + i), T.Z0 + (rr + th) * math.cos(a))))
    P = O.smooth_line([S @ p for p in pts])
    c = np.array(S @ V((0, y1, T.Z0)))
    d = np.array((S.to_3x3() @ V((0, 1, 0))))
    U = c - P
    U -= (U @ d)[:, None] * d
    return P, U, 1.0


def blend(a, b, x):
    return a[0] * (1 - x) + b[0] * x, a[1] / np.linalg.norm(a[1], axis=1, keepdims=True) * (1 - x) + b[1] / np.linalg.norm(b[1], axis=1, keepdims=True) * x, lerp(a[2], b[2], x)


# ---------------------------------------------------------------- the crew


def at_window(o, x, lean=0.0):
    """Standing behind the round window of the submarine seen from outside."""
    return o + V((x, 2.72 + lean, 0))


def s0(t, d):  # water comes in: shut the hatch!
    shut = 2.02
    op = 1 - K.clamp((t - 1.62) / (shut - 1.62)) ** 2.2
    lid = -78 * op
    a = math.radians(lid)
    hinge = T.HATCH + V((0, 0.40, 0.05))
    # the wheel hangs under the lid
    wc = hinge + V((0, -0.40 * math.cos(a) + 0.12 * math.sin(a) * -1, 0.40 * math.sin(-a) - 0.12 * math.cos(a)))
    yr = V((-0.37, 1.93, 1.29 - 0.10 * ss(t, shut, shut + 0.2)))
    str_ = 0.5 + 0.5 * math.sin(t * 17)
    spin = max(0, t - shut)
    aw = spin * 7
    you = dict(root=yr, yaw=-46, lean=-3 + 4 * str_ * (t < shut), head=(-34 + 5 * str_, 20, 4), look=(0.1, 0.7), wide=1 * (t < shut), lid=0.05 + 0.35 * (t < shut) * str_, squint=0.4 * str_ * (t < shut),
               brow=(0.4, -0.9), mouth={"eek": 1.0 * (t < shut), "worry": 1.0 * (t >= shut)}, crouch=0.03 * str_)  # fmt: skip
    r0 = 0.17
    hL = wc + V((r0 * math.cos(aw + 0.6), -r0 * math.sin(aw + 0.6) * math.cos(a), 0)) - V((0.02, 0, 0.05))
    hR = wc + V((-r0 * math.cos(aw + 0.6), r0 * math.sin(aw + 0.6) * math.cos(a), 0)) - V((0.02, 0, 0.05))
    if t < shut:
        hL, hR = wc + V((0.10, -0.12, -0.02)), wc + V((-0.14, -0.10, -0.02))
    you["hands"] = {"L": (hL, (0.8, 0.4, -0.5), (0, 0.1, 1), None), "R": (hR, (-0.8, 0.4, -0.5), (0, 0.1, 1), None)}
    you["grip"] = {"L": "grip", "R": "grip"}
    you["feet"] = {"L": (V((-0.60, 1.83, 1.28)), 10, 0), "R": (V((-0.60, 2.05, 1.54)), 10, 0)}
    sr = V((0.92, 2.02, 0))
    w = 0.5 + 0.5 * math.sin(t * 13)
    sarge = dict(root=sr, yaw=-24, lean=-5, head=(-16, -14, -4), look=(-0.3, 0.6), mouth=talk(t * 1.15, 1.0), brow=(0.7, 0.6), lid=0.06, wide=0.6, crouch=0.05 * w)
    sarge["hands"] = {"R": (sr + V((-0.46, -0.16, 1.62 + 0.10 * w)), (-0.8, 0.3, -0.6), (-0.6, -0.1, 0.9), None), "L": (sr + V((0.38, -0.28, 1.36 + 0.12 * w)), (0.9, 0.3, -0.6), (0.2, 0.2, 1), None)}
    sarge["grip"] = {"R": "point", "L": "open"}
    sk = V((K.wob(t, 1, 4.5), 0, K.wob(t, 2, 5))) * 0.010 * (t < shut) + shake(t, shut, 0.03)
    cam = K.mix(V((0.38, -0.62, 0.84)), V((0.26, -0.12, 0.92)), ss(t, 0, d)) + sk
    fl = 1.0 if t < shut else max(0.0, 1 - (t - shut) / 0.22)
    hit = V((0.05, 1.84, 0.16))
    dr = [(hit, (0, -0.2, 2.6), 1.9, 260, 0.016, -0.8, shut + 0.1, 0.8), (T.HATCH + V((0.25, -0.15, -0.1)), (0.3, -0.6, -1.0), 0.8, 90, 0.013, -0.8, shut, 0.7), (V((-0.3, 1.8, 2.9)), (0, -0.5, 0.2), 1.1, 110, 0.011, -0.8, shut, 0.8),
          (T.HATCH + V((0, 0, -0.25)), (0, 0, 0), 0.25, 22, 0.016, shut, 9, 0.8)]  # fmt: skip
    al = 0.5 + 0.5 * math.cos(t * 9)
    return dict(set="in", cam=(cam, V((0.13, 1.95, 1.90)) + sk * 0.5, 21, 4.0, V((-0.25, 1.8, 2.6))), you=you, sarge=sarge, mouse=dict(on="sarge", yaw=-20, hat=True, arms=(-2.6, -2.6), bob=0.02 * w), lid=lid, lidw=-aw, fall=fl, flood=0.15 + 0.05 * min(1, t / shut), swell=1.0 if t < shut else 0.4,
                drops=dr, mist=(hit + V((0, 0, 0.08)), fl, 0.55), days=0, air=0.98, alarm=al, table=False, ladder=True, port="fall", lights=dict(key=0.9, bar=0.7, char=8, window=0.8, up=0.35), beard=0)  # fmt: skip


def sub_at(p, yaw=0, pitch=0, roll=0):
    q = K.Matrix.Rotation(math.radians(yaw), 3, "Z") @ K.Matrix.Rotation(math.radians(pitch), 3, "X") @ K.Matrix.Rotation(math.radians(roll), 3, "Y")
    return K.Matrix.Translation(p) @ q.to_4x4()


def s1(t, d):  # day one: the bottom of the sea, and the engine dies
    hit = 0.98
    u = K.clamp(t / hit)
    h = 7.2 * (1 - u) ** 1.25
    b = max(0, t - hit)
    h += 0.42 * abs(math.sin(b * 5.2)) * math.exp(-3.2 * b) if b > 0 else 0
    roll = 7 * math.sin(b * 7) * math.exp(-2.4 * b) if b > 0 else 5 * math.sin(t * 3)
    S = sub_at(SO + V((0, -5.5 * (1 - u) ** 1.1, h)), 0, -13 * (1 - u) ** 0.7 * (b <= 0) + 5 * math.sin(b * 8) * math.exp(-3 * b), roll)
    off = 2.05
    lit = 1.0 if t < 1.55 else 0.0 if t > off else 0.25 + 0.75 * (math.sin(t * 60) * math.sin(t * 37) > 0)
    spin = 15 * min(t, 1.5) + (15 / 3.2) * (1 - math.exp(-3.2 * max(0, t - 1.5)))
    o = S.translation
    j = 0.05 * math.sin(t * 40) * math.exp(-4 * b) * (b > 0)
    sad = ss(t, off - 0.1, off + 0.3)
    you = dict(root=at_window(o, 0.12, 0) + V((j, 0, j - 0.05)), yaw=180, head=(-4, 0, 8 * math.sin(t * 5)), mouth={"eek": 1 - sad, "worry": sad}, wide=1 - sad, lid=0.05 + 0.2 * sad, brow=(0.8, -0.8), look=(0, 0.4 * (1 - sad)))
    sarge = dict(root=at_window(o, 0.62, 0) + V((-j, 0, -j - 0.03)), yaw=180, head=(-4, 0, -6 * math.sin(t * 6)), mouth={"wow": 1 - sad, "worry": sad}, wide=1 - sad, lid=0.05 + 0.2 * sad, brow=(0.8, -0.7), look=(0, 0.4 * (1 - sad)))
    for p, k in ((you, 1), (sarge, -1)):
        p["hands"] = {s: (p["root"] + V((-q * 0.22, 0.34, 1.30)), (q, 0.3, -0.7), (0, 0, 1), (0, 1, 0)) for s, q in SIDES}
        p["grip"] = {"L": "open", "R": "open"}
        _ = k
    sk = shake(t, hit, 0.10)
    cam = SO + K.mix(V((6.0, 10.6, 0.05)), V((4.4, 9.4, 0.15)), ss(t, 0, d)) + sk
    tgt = SO + V((0.1, 0.9, 2.3 + 0.42 * h)) + sk * 0.5
    bub = [(lambda q: S @ V((0, -7.7, 1.0)), 90, 0.9, 0.13, 1.7, -2.0, 1.6, 2.6), (S @ V((0.4, 0.5, 4.4)), 40, 0.6, 0.12, 1.9, hit, hit + 0.5, 2.6), (SO + V((2.2, 2, -1.0)), 60, 1.6, 0.10, 1.5, hit, hit + 0.4, 2.6)]
    puff = [(S @ V((0, -7.6, 1.6)), 34, 0.5, 0.16, 1.4, 1.75, 2.2, 2.4)]
    return dict(set="sea", cam=(cam, tgt, 24, 4.5, S @ V((0.3, 3.3, 1.6))), you=you, sarge=sarge, mouse=dict(at=at_window(o, 0.36, 0.42) + V((0, 0, 1.06)), yaw=180, hat=True, arms=(-2.6, -2.6)), sub=S, prop=spin, lit=lit, bub=bub + puff, dust=(SO, hit, 1.0),
                day=0.40, see=25, net=3.0, sun=0.45, rim=0.7, warm=1.3, fish=0, beard=0)  # fmt: skip


def s2(t, d):  # day ten: a ship passes above; nobody makes a noise
    c = CUTS_IN[2][0]
    if t < c:
        S = sub_at(SO, 0, 0, 0)
        sp = SO + V((-7.5 + 6.6 * t, 3.0 - 3.5 * t, 13.8))
        ph = [(t * 0.95 + j / 4 * 1.0 + 0.10) % 1.0 for j in range(4)]
        rings = [(sp + V((0, 0, -2.6 - 11.0 * p)), 0.6 + 5.2 * p, (1 - p) ** 1.2 * min(1, p * 8)) for p in ph]
        cam = SO + K.mix(V((5.4, 11.2, -0.75)), V((4.6, 10.9, -0.70)), t / c)
        return dict(set="sea", surf=14.5, cam=(cam, SO + V((-0.3, 0.6, 5.7)), 19, 8, SO + V((0, 1, 3))), sub=S, prop=30, lit=0.12, ship=(sp, 118), rings=rings, bub=[(sp + V((-11.0, -5.8, -1.6)), 160, 1.3, 0.16, 0.5, -3, 99, 2.4)], day=0.17, see=40, net=1.0, sun=0.18, rim=0.45, warm=0.45, fish=1, beard=0)
    u = t - c
    n = d - c
    ya, sa = V((-0.40, 1.95, 0)), V((0.62, 2.02, 0))
    tr = 0.006 * math.sin(t * 47)
    look = K.keys(u, [(0, -0.7), (n * 0.8, 0.7)])
    you = dict(root=ya, yaw=12, lean=2, crouch=0.10, head=(-15, -16 * look, 3), look=(0.5 * look, 0.95), wide=0.8, lid=0.03 + blink(u, (0.9,)), brow=(1.0, -0.6), mouth={"o": 0.55, "worry": 0.45}, shrug=0.035)
    you["hands"] = {"R": (rel(ya, 12, -0.02, 0.345, 1.36) + V((tr, 0, 0)), (-0.8, 0.3, -0.6), (0.05, -0.05, 1), (1, 0.2, 0)), "L": (rel(ya, 12, 0.44, 0.22, 1.10) + V((tr, 0, tr)), (0.9, 0.2, -0.5), (0.5, 0.6, 0.6), (0, 0, -1))}
    you["grip"] = {"R": "point", "L": "open"}
    sarge = dict(root=sa, yaw=-14, lean=-3, crouch=0.09, head=(-15, -14 * look, -4), look=(0.5 * look, 0.95), wide=0.8, lid=0.03 + blink(u, (1.2,)), brow=(1.0, -0.6), mouth={"eek": 0.8, "worry": 0.2}, shrug=0.05)
    pan = rel(sa, -14, 0.0, 0.40, 1.02) + V((tr, 0, 0.5 * tr))
    sarge["hands"] = {s: (rel(sa, -14, k * 0.16, 0.34, 1.02), (k * 0.9, 0.3, -0.5), (-k * 0.5, 0.7, 0.1), None) for s, k in SIDES}
    sarge["grip"] = {"L": "grip", "R": "grip"}
    ping = [u - q for q in (0.10, 0.95) if u >= q]
    pg = sum(math.exp(-q * 5) for q in ping)
    cam = K.mix(V((0.12, -0.72, 1.12)), V((0.12, -0.28, 1.18)), ss(u, 0, n))
    drip = [(V((0.10, 1.5, 3.0)), (0, 0, 0), 0.0, 1.4, 0.02, 0, 9, 0.9)]
    return dict(set="in", cam=(cam, V((0.11, 2.1, 1.42)), 25, 3.2, V((0.0, 1.85, 1.5))), you=you, sarge=sarge, mouse=dict(on="you", yaw=10, hat=True, arms=(-2.2, -2.2), bob=0), pan=(pan, (0, 0, 60)), days=10, air=0.90, alarm=0.75 + 0.25 * pg, bulb=0.10, drops=drip, day=0.25 + 0.5 * pg, see=16,
                lights=dict(key=0.20, cold=0.8, bar=0.05, char=3.2, window=0.5 + 1.2 * pg), beard=0)  # fmt: skip


def s3(t, d):  # but the mouse is going to sneeze
    at = 1.36
    tb = V((0.10, 1.42, 0))
    mp = tb + V((-0.20, -0.20, 0.775))
    ah = [ss(t, a, a + 0.14) for a in (0.15, 0.55, 0.92)]
    back = 14 * ah[0] + 14 * ah[1] + 16 * ah[2] + 2.5 * math.sin(t * 45)
    go = K.clamp((t - at) / 0.05)
    af = max(0, t - at)
    rec = math.exp(-af * 5) * go
    ms = dict(at=mp + V((0, 0.10 * (1 - math.exp(-af * 9)) * go, 0.05 * math.sin(math.pi * K.clamp(af / 0.25)))), yaw=-6, hat=t < at, lean=-8 * ah[2] * (1 - go) + 26 * rec, head=(-back * (1 - go) + 34 * rec, 0), arms=(-0.4 - 1.0 * ah[2], -0.4 - 1.0 * ah[2]), helm=None)
    if t >= at:
        ms["helm"] = mp + V((0.10 * af, 0.25 * af, 0.19 + 1.7 * af - 4.9 * af * af)) if af < 0.42 else mp + V((0.05, 0.12, 0.0))
    lg = K.keys(t, [(0.80, 0.0), (1.22, 1.0)])
    hold = 1 - 0.35 * go
    ya, sa = V((-0.62, 2.12, 0)), V((0.62, 2.16, 0))
    you = dict(root=ya, yaw=24, lean=8 + 20 * lg, head=(2 + 4 * lg, 8, 0), look=(0.1, -0.7), wide=lg * (1 - go), lid=(0.05 + 0.1 * (1 - lg)) * (1 - go) + 0.95 * go, squint=0.7 * go, brow=(1.0 - 0.8 * go, -0.7), mouth={"o": 1 - lg, "wow": lg * (1 - go), "eek": go}, crouch=0.08 * lg)
    sarge = dict(root=sa, yaw=-24, lean=8 + 20 * lg, head=(2 + 4 * lg, -8, 0), look=(-0.1, -0.7), wide=lg * (1 - go), lid=(0.05 + 0.1 * (1 - lg)) * (1 - go) + 0.95 * go, squint=0.7 * go, brow=(1.0 - 0.8 * go, -0.6), mouth={"worry": 1 - lg, "wow": lg * (1 - go), "eek": go}, crouch=0.08 * lg)
    you["hands"] = {"L": (K.mix(rel(ya, 24, 0.28, 0.24, 1.10), mp + V((-0.16, 0.16, 0.20)), lg * hold), (0.8, 0.4, 0.2), (0.7, 0.8, 0.1), (0, 0, -1)), "R": (K.mix(rel(ya, 24, -0.26, 0.24, 1.16), mp + V((-0.30, 0.10, 0.12)), lg * hold), (-0.8, 0.4, -0.2), (0.6, 0.8, 0.3), (0, 0, -1))}
    sarge["hands"] = {"R": (K.mix(rel(sa, -24, -0.28, 0.24, 1.10), mp + V((0.17, 0.16, 0.22)), lg * hold), (-0.8, 0.4, 0.2), (-0.7, 0.8, 0.1), (0, 0, -1)), "L": (K.mix(rel(sa, -24, 0.26, 0.24, 1.14), mp + V((0.34, 0.12, 0.16)), lg * hold), (0.8, 0.4, -0.2), (-0.6, 0.8, 0.3), (0, 0, -1))}
    for p in (you, sarge):
        p["grip"] = {"L": "open", "R": "open"}
    sk = shake(t, at, 0.035)
    cam = K.mix(V((-0.16, 0.42, 1.12)), V((-0.12, 0.52, 1.10)), ss(t, 0, at)) + sk
    nose = mp + V((0, -0.10, 0.165))
    dr = [(nose, (0, -2.2, 0.5), 0.9, 1500, 0.0055, at, at + 0.09, 0.5)]
    return dict(set="in", cam=(cam, V((-0.02, 1.72, 1.19)) + sk * 0.6, 24, 2.2, K.mix(mp + V((0, 0, 0.14)), V((-0.02, 1.75, 1.4)), ss(t, at + 0.15, at + 0.4))), you=you, sarge=sarge, mouse=ms, table=tb, days=10, air=0.90, alarm=0.8, bulb=0.10, drops=dr, day=0.3, see=16,
                lights=dict(key=0.45, cold=1.0, bar=0.10, char=5, window=0.6), beard=0)  # fmt: skip


def s4(t, d):  # the charges fall, and water comes in everywhere
    c = CUTS_IN[4][0]
    if t < c:
        q = sum((shake(t, a, 0.16) for a, _ in BLASTS), V((0, 0, 0)))
        ro = sum(6 * math.sin((t - a) * 16) * math.exp(-4 * (t - a)) * (1 if i % 2 else -1) for i, (a, _) in enumerate(BLASTS) if t > a)
        S = sub_at(SO + V((q.x * 0.6, 0, abs(q.z) * 0.6)), 0, ro * 0.5, ro)
        ch = [(SO + V((x, y, z - 2.6 * t)), (0.4 + i, t * 2 + i, 0)) for i, (x, y, z) in enumerate(((2.6, 4.6, 9.5), (-6.2, 0.5, 8.4), (6.4, 4.5, 10.6), (0.6, 6.0, 12.2)))]
        cam = SO + K.mix(V((-6.6, 12.6, 0.6)), V((-6.0, 12.0, 0.7)), t / c) + q
        return dict(set="sea", cam=(cam, SO + V((-0.2, 1.0, 3.6)) + q * 0.5, 23, 8, SO + V((0, 2, 2.5))), sub=S, prop=30, lit=0.12, charges=ch, blasts=True, dust=(SO, 0.05, 0.6), bub=[(o + V((0, 0, 0.6)), 14, 0.2, 0.08, 1.2, -2, 99, 1.2) for o, _ in ch] + [(SO + V(p), 90, 2.6, 0.13, 1.5, a, a + 0.12, 2.0) for a, p in BLASTS], day=0.20, see=28, net=1.0, sun=0.22, rim=0.5, warm=0.6, fish=0, beard=0)
    u = t - c
    n = d - c
    w = math.sin(u * 15)
    fz = 0.08 + 0.42 * u / n
    bobz = 0.012 * math.sin(u * 5)
    ya, sa = V((-0.66, 2.90, 0)), V((1.00, 2.72, 0))
    k1 = ss(u, 0.10, 0.32)  # one hand, the other hand, and then the face
    k2 = ss(u, 0.50, 0.72)
    k3 = ss(u, 1.05, 1.12)
    p1, p2 = A.LEAKS[0][0] + V((0.02, -0.07, 0)), A.LEAKS[2][0] + V((-0.02, -0.07, 0))
    you = dict(root=ya, yaw=4, lean=-3, head=(-4 + 5 * k3 * w * 0.4, K.mix(K.mix(-42, 42, ss(u, 0.35, 0.6)), 0, k3), 4 * w), look=(K.mix(K.mix(-0.7, 0.7, ss(u, 0.35, 0.6)), 0, k3), 0.1), wide=1 - k3, lid=0.04 + 0.7 * k3 * (0.6 + 0.4 * w), squint=0.6 * k3, brow=(1.0 - 0.6 * k3, -0.8), mouth={"eek": 1 - k3, "worry": 0.2 * k3, "wow": 0.8 * k3}, crouch=0.02)
    you["hands"] = {"R": (K.mix(rel(ya, 4, -0.36, 0.2, 1.5), p1, k1), (-0.5, 0.9, -0.5), (-0.7, -0.3, 0.7) if k1 > 0.6 else (-0.2, 0.2, 1), (0, -1, 0)), "L": (K.mix(rel(ya, 4, 0.36, 0.2, 1.45), p2, k2), (0.5, 0.9, 0.2), (0.8, -0.3, -0.4) if k2 > 0.6 else (0.2, 0.2, 1), (0, -1, 0))}
    you["grip"] = {"L": "open", "R": "open"}
    sarge = dict(root=sa, yaw=-10, lean=20, crouch=0.24 + 0.012 * w, knees=0.4, head=(-22, -10, 3 * w), look=(-0.5, 0.2), wide=0.7, lid=0.05, brow=(0.7, -0.7), mouth={"eek": 0.8, "worry": 0.2})
    sarge["hands"] = {s: (rel(sa, -10, k * 0.21, 0.30, 0.66), (k * 0.9, 0.3, 0.2), (0, 0.6, -0.8), None) for s, k in SIDES}
    lk = [(1 - k1) * 1.0, 1.0, (1 - k2) * 1.0, 0.0]
    dr = []
    for i, (o, dd, _reach, _q) in enumerate(A.LEAKS):
        if lk[i] > 0.05:
            dr.append((o, dd * 2.6, 0.5, 70, 0.013, 0.0 if i < 1 else -0.6, 9, 0.9))
        else:  # squirting between the fingers
            dr.append((o + V((0, -0.06, 0)), (0, -1.0, 0.2), 1.3, 60, 0.008, 0.0, 9, 0.6))
    face = V((-0.62, T.BACK - 0.05, 2.02))
    if k3 > 0:
        dr.append((ya + V((0.02, -0.05, 1.84)), (0.0, -1.2, 0.8), 1.2, 170, 0.010, 1.05, 9, 0.6))
    ps = V((0.30, 1.42, fz + 0.01 + bobz))
    ms = dict(at=ps + V((0, 0, 0.02)), yaw=20 + 20 * math.sin(u * 2), hat=True, lean=4 * w, arms=(-2.6, -2.6))
    sk = V((K.wob(t, 1, 4), 0, K.wob(t, 2, 4))) * 0.012 + shake(u, 0.0, 0.05)
    cam = K.mix(V((0.24, -0.80, 1.16)), V((0.18, -0.35, 1.22)), ss(u, 0, n)) + sk
    return dict(set="in", cam=(cam, V((0.16, 2.6, 1.22)) + sk * 0.5, 23, 4.5, V((0.0, 2.4, 1.4))), you=you, sarge=sarge, mouse=ms, pan=(ps, (0, 0, 40 + 30 * u)), flood=fz, swell=0.6, leaks=lk, headleak=(face, k3), drops=dr, dropfloor=fz, table=False, box=False, days=12, air=0.86, alarm=0.6 + 0.4 * math.cos(u * 11), bulb=0.55 + 0.45 * (math.sin(u * 50) * math.sin(u * 31) > -0.3),
                day=0.35, see=16, lights=dict(key=0.75, cold=1.0, bar=0.5, char=6, window=0.8), beard=0)  # fmt: skip


def s5(t, d):  # first month: fishing through the torpedo tube
    bite, fly, slap, land = 0.92, 1.42, 1.60, 2.12
    ya, sa = V((0.60, 2.42, 0)), V((-0.44, 2.20, 0))
    tug = math.sin(t * 34) * ss(t, bite, bite + 0.1) * (t < fly)
    al = ss(t, bite, bite + 0.12)
    sl = K.clamp((t - slap) / 0.06)
    daz = ss(t, slap, slap + 0.1)
    you = dict(root=ya, yaw=K.mix(76, 58, daz), lean=6 - 14 * al * (1 - daz) - 6 * daz, head=(4 - 4 * al, 6 - 34 * sl * math.exp(-3.0 * max(0, t - slap)), 6 * al + 8 * math.sin(t * 9) * daz), look=(0.3 * (1 - daz), -0.2 + 0.2 * al), lid=0.40 * (1 - al) + 0.04 + 0.42 * daz, wide=al * (1 - daz), brow=(0.2 + 0.8 * al, -0.2),
               mouth={"smile": 1 - al, "eek": al * (1 - daz), "o": 0.8 * daz}, crouch=0.05 * al, squint=0.2 * daz)  # fmt: skip
    gp = rel(ya, 76, 0.0, 0.34, 1.02) + V((0.01 * tug, 0, 0.02 * tug))
    tilt = K.mix(K.mix(52, 30, al), 8, ss(t, fly - 0.05, fly + 0.15)) + 3 * tug
    you["hands"] = {"L": (gp + V((0.03, -0.05, 0.10)), (0.8, 0.5, -0.4), None, None), "R": (gp + V((-0.03, 0.03, -0.06)), (-0.8, 0.5, -0.4), None, None)}
    you["grip"] = {"L": "grip", "R": "grip"}
    g = ss(t, land - 0.05, land + 0.15)
    sq = math.exp(-max(0, t - land) * 9) * (t > land)
    sarge = dict(root=sa, yaw=20, lean=4 + 6 * sq, head=(-6 + 10 * sq, 14, 2), look=(0.5, 0.2 - 0.6 * g), lid=0.16, wide=0.4 * (1 - g), brow=(0.7, 0), mouth={"wow": ss(t, fly, fly + 0.1) * (1 - g), "smile": 1 - ss(t, fly, fly + 0.1), "grin": g}, crouch=0.05 * sq)
    pc = rel(sa, 20, 0.02, 0.46, 1.06 - 0.10 * sq)
    sarge["hands"] = {s: (pc + V((k * 0.05 + 0.02, 0.20, -0.01)), (k * 0.9, 0.3, -0.5), (0, 1, 0), None) for s, k in SIDES}
    sarge["grip"] = {"L": "grip", "R": "grip"}
    pc = pc + V((0, -0.03, 0.02))
    # the fish: tube -> face -> pan
    m0, m1 = T.TUBE + V((0, -0.15, 0)), V(ya) + V((0.24, 0.02, 1.52))
    if t < fly:
        fp, fr = FAR, (0, 0, 0)
    elif t < slap:
        q = (t - fly) / (slap - fly)
        fp, fr = K.mix(m0, m1, q) + V((0, 0, 0.12 * math.sin(math.pi * q))), (0.5, 0, math.radians(-60))
    elif t < land:
        q = (t - slap) / (land - slap)
        fp = K.mix(m1, pc + V((0, 0, 0.09)), q) + V((0, -0.10 * math.sin(math.pi * q), 0.62 * math.sin(math.pi * q)))
        fr = (6.5 * q, 0.4, math.radians(-60 + 130 * q))
    else:
        fp = pc + V((0, 0, 0.09 + 0.05 * abs(math.sin((t - land) * 13)) * math.exp(-1.5 * (t - land))))
        fr = (0.25 * math.sin((t - land) * 26), 0.3, math.radians(70))
    door = 104
    spl = [(T.TUBE + V((0, -0.05, 0)), (-1.0, -2.0, 1.3), 0.8, 380, 0.014, fly - 0.02, fly + 0.22, 0.8), (m1, (-0.8, -0.8, 1.2), 1.2, 900, 0.010, slap, slap + 0.07, 0.6), (T.TUBE + V((0, -0.06, -0.20)), (0, -0.5, 0), 0.15, 26, 0.012, -1, 9, 0.7)]
    sk = shake(t, slap, 0.02)
    cam = K.mix(V((0.42, -0.42, 1.34)), V((0.38, -0.16, 1.34)), ss(t, 0, d)) + sk
    return dict(set="in", cam=(cam, V((0.40, 2.45, 1.20)) + sk * 0.5, 25, 3.8, V((0.3, 2.3, 1.35))), you=you, sarge=sarge, mouse=dict(on="sarge", yaw=20, hat=True, arms=(-0.4 - 2.2 * ss(t, fly, fly + 0.1),) * 2, bob=0.03 * abs(math.sin(t * 9)) * g), rod=(gp, math.radians(tilt), 76), string=None if t > fly else T.TUBE + V((0, 0.05, 0.02 * tug)), dinner=(fp, fr, t), pan=(pc, (0, 0, 20)), tube=door,
                drops=spl, table=False, box=False, days=30, air=0.70, day=0.75, see=20, fish=1, lights=dict(char=7, window=1.2), beard=1)  # fmt: skip


def s6(t, d):  # second month: someone looks in through the window
    op, turn, dropb = 1.18, 2.12, 2.30
    ya = V((-0.50, 2.36, 0))
    q = ss(t, turn, turn + 0.22)
    br = math.sin(t * 24) * (1 - ss(t, 1.75, 1.9))
    sus = ss(t, 1.70, 1.95)
    you = dict(root=ya, yaw=K.mix(74, 60, q), lean=-2 - 9 * q, head=(2 - 6 * q, K.mix(-26, 26, sus), 5 * br * (1 - sus)), look=(K.mix(0.1, 0.9, sus), 0.1), lid=0.42 * (1 - sus) + 0.02, wide=q, brow=(0.3 + 0.7 * q, -0.7 * q), mouth={"grin": 0.9 * (1 - q), "eek": 0.0, "wow": q}, shrug=0.05 * q, crouch=0.05 * q)
    mo = V((0, 0, 0))
    hb = rel(ya, 74, 0.02, 0.33, 1.375) + V((0.0, 0.02 * br, 0))
    hR = K.mix(hb + V((-0.06, -0.12, -0.05)), rel(ya, 60, -0.30, 0.18, 1.45), q)
    you["hands"] = {"R": (hR, (-0.9, 0.3, -0.5), (0.4, 0.1, 0.7) if q < 0.5 else (-0.2, 0.2, 1), None), "L": (K.mix(rel(ya, 74, 0.26, 0.16, 0.98), rel(ya, 60, 0.32, 0.20, 1.42), q), (0.9, 0.2, -0.4), None if q < 0.5 else (0.2, 0.2, 1), None)}
    you["grip"] = {"R": "grip" if q < 0.5 else "open", "L": "relax" if q < 0.5 else "open"}
    fallb = max(0, t - turn - 0.08)
    bp = hb if fallb <= 0 else hb + V((0.05 * fallb * 4, -0.5 * fallb, 0.6 * fallb - 4.9 * fallb * fallb))
    # the eye: skin slides past the glass, then the lid opens
    yaw = -24
    E1 = O.EYE[1]
    look_in = ss(t, op + 0.35, op + 0.55)
    slide = 2.6 * (1 - ss(t, 0.30, 1.05))
    eye = T.PORT + V((slide, 0.22 + O.ER + 0.10, 0.02 - 0.5 * slide))
    M3 = K.Matrix.Rotation(math.radians(yaw), 3, "Z")
    at = eye - M3 @ E1
    lid = K.keys(t, [(op, 1.05), (op + 0.30, 0.05)]) if t < op + 0.4 else 0.05 + 0.95 * math.sin(math.pi * K.clamp((t - 2.55) / 0.20))
    oct_ = dict(at=at, yaw=yaw, pitch=0, lid=lid, low=K.keys(t, [(op, 0.9), (op + 0.3, 0.02)]), look=(K.mix(0.5, -0.42, look_in), K.mix(0.3, 0.05, look_in)))
    cam = K.mix(V((0.08, 0.26, 1.46)), V((0.03, 0.50, 1.50)), ss(t, 0, d)) + V((K.wob(t, 1, 5), 0, K.wob(t, 2, 5))) * 0.006 * q
    fo = [hb + V((0.02 + 0.016 * math.cos(j * 2.1), -0.02 + 0.03 * math.sin(j * 1.7), -0.015 + 0.030 * math.sin(j * 2.9))) for j in range(11)] if q < 0.2 else [V((-9, 0, -9))] * 11
    _ = mo
    return dict(set="in", win=True, cam=(cam, V((-0.05, 2.9, 1.53)), 25, 3.0, K.mix(V((-0.35, 2.3, 1.55)), T.PORT + V((0, 0.2, 0)), ss(t, op, op + 0.3))), you=you, sarge=None, mouse=dict(on="you", yaw=K.mix(30, 150, sus), hat=True, arms=(-0.4 - 2.2 * q,) * 2, bob=0), brush=(bp, (0, 0, math.radians(200)) if fallb <= 0 else (fallb * 9, 0, 3.5)), foam=fo, oct=oct_, table=False, days=60, air=0.45,
                day=0.40, see=13, eyelight=ss(t, op, op + 0.4), bulb=0.55, lights=dict(char=7, window=0.4, key=0.55, cold=1.4), bub=[(V((0.9, 4.4, -0.2)), 26, 0.5, 0.05, 0.9, 0, 99, 3)], beard=2)  # fmt: skip


def octo_top(S, t, dz=0.0, dy=0.0, yaw=180, **k):
    return dict(at=S @ V((0, -2.75 + dy, 5.55 + dz + 0.06 * math.sin(t * 1.6))), yaw=yaw, **k)


def s7(t, d):  # a giant octopus! and the mouse gives it his cheese
    S = sub_at(SO, 0, 0, 0)
    pop, get, joy = 1.28, 2.18, 2.45
    oc = octo_top(S, t, dz=0.85 - 0.25 * ss(t, 1.2, 1.7), pitch=K.mix(4, 20, ss(t, 1.2, 1.6)), roll=5 * math.sin(t * 1.3), lid=0.06 + 0.04 * ss(t, joy, joy + 0.2) + blink(t, (0.75,), 0.12), low=0.02 + 0.70 * ss(t, joy, joy + 0.2), look=(K.mix(0.0, -0.25, ss(t, 1.3, 1.6)), K.mix(-0.45, -0.75, ss(t, 1.3, 1.6))), breathe=math.sin(t * 2.2))
    M = K.Matrix.Translation(oc["at"]) @ (K.Matrix.Rotation(math.pi, 3, "Z") @ K.Matrix.Rotation(math.radians(oc["pitch"]), 3, "X") @ K.Matrix.Rotation(math.radians(oc["roll"]), 3, "Y")).to_4x4()
    c0 = S @ (V((T.TUBE.x, W.BOWY + 0.35, T.TUBE.z)))
    rise = max(0, t - pop)
    ch = c0 + V((0.55 * ss(rise, 0, 0.6), 0.9 * ss(rise, 0, 0.5), 0.25 * rise + 1.05 * ss(rise, 0.15, 0.9)))
    grab = ss(t, get - 0.42, get)
    lift = ss(t, get, d)
    ch = ch + V((0.10, 0.1, 1.05)) * lift
    lines = []
    for j in range(8):
        if j == 3:  # the arm that takes the gift comes down on the side of the tube
            b, _o = base(M, j)
            rest = S @ V((2.9, 3.6, 4.6))
            tip = K.mix(rest + V((0.25 * math.sin(t * 2.4), 0.2, 0.3 * math.sin(t * 2))), ch + V((-0.02, 0.10, 0.34)), grab)
            pts = [b, S @ V((1.5, -0.4, 4.4)), S @ V((2.75, 1.2, 4.5)), S @ V((3.05, 3.2, 4.3)) + V((0, 0, -0.5 * grab + 0.6 * lift)), K.mix(rest + V((0.2, 0.5, -0.2)), ch + V((0.55, 0.42, 0.62)), grab), tip]
            lines.append((*O.through(pts, ch if grab > 0.1 else tuple(S @ V((2.0, 4.4, 3.0)))), 0.92))
        elif j == 4:
            lines.append(hug(M, S, j, 0.42, t))
        elif j in (2, 5):
            lines.append(blend(hug(M, S, j, 0.55, t), free(M, t, j, -0.5, 3.0, 8.5), 0.0 if j == 2 else 0.0))
        else:
            lines.append(free(M, t, j, -0.35 if j in (1, 6) else 0.2, 3.0, 9.0, 0.35, 0.3))
    oc["lines"] = lines
    o = S.translation
    aw = ss(t, 0.0, 0.25) * (1 - ss(t, 2.3, 2.5))
    you = dict(root=at_window(o, 0.12), yaw=180, head=(-24, 0, 4), look=(0, 0.8), mouth={"wow": aw, "grin": 1 - aw}, wide=1, lid=0.03, brow=(1, -0.3))
    sarge = dict(root=at_window(o, 0.62), yaw=180, head=(-24, 0, -4), look=(0, 0.8), mouth={"eek": aw, "grin": 1 - aw}, wide=1, lid=0.03, brow=(1, -0.5))
    for p in (you, sarge):
        p["hands"] = {s: (p["root"] + V((-q * 0.20, 0.34, 1.30)), (q, 0.3, -0.7), (0, 0, 1), (0, 1, 0)) for s, q in SIDES}
        p["grip"] = {"L": "open", "R": "open"}
    e = 1 - (1 - K.clamp(t / 1.05)) ** 3
    cam = SO + K.mix(V((0.9, 9.0, 1.7)), V((1.5, 14.6, 1.3)), e) + V((0, -0.7, 0.1)) * ss(t, 1.2, d)
    tgt = SO + K.mix(V((0.45, 3.0, 2.2)), V((0.45, 0.0, 4.75)), e)
    return dict(set="sea", cam=(cam, tgt, 26, 5, K.mix(SO + V((0.4, 3.0, 1.7)), SO + V((0.5, 1.5, 4)), e)), you=you, sarge=sarge, mouse=dict(at=at_window(o, 0.36, 0.40) + V((0, 0, 1.08)), yaw=180, hat=True, arms=(-2.6, -2.6)), sub=S, prop=30, lit=0.75, beam=0.25, cap=100 * ss(t, pop - 0.3, pop), cheese=(ch, 4.2, (0.3 * math.sin(t * 2), t * 0.8, 0.4)) if t > pop - 0.02 else None,
                oct=oc, bub=[(c0, 50, 0.35, 0.10, 1.5, pop, pop + 0.35, 2.4), (SO + V((-3.4, 6.4, -1)), 22, 0.3, 0.09, 1.3, 0, 99, 4.5), (SO + V((0, -7.6, 1)), 20, 0.6, 0.1, 1.2, 0, 99, 4)], day=0.42, see=30, net=2.6, sun=0.42, rim=1.0, warm=1.3, fish=2, beard=2)  # fmt: skip


def s8(t, d):  # third month: no light, and hardly any air
    off = 0.80
    fl = 0.0 if t > off else 1.0 if t < 0.30 else 0.2 + 0.8 * (math.sin(t * 60) * math.sin(t * 37) > 0)
    ya, sa = V((0.36, 2.30, 0)), V((1.22, 2.34, 0))
    you, sarge = sit(ya, 6, 0.70), sit(sa, -16, 0.70)
    br = math.sin(t * 5.2)
    g = ss(t, 1.35, 1.7)  # they look at the needle
    you.update(lean=9 + 3 * br, head=(4 + 4 * br - 16 * g, 16 + 14 * g, 7), look=(0.6 * g, -0.2 + 1.0 * g), lid=0.50 - 0.28 * g + blink(t, (0.6, 2.4)), brow=(0.4, -0.9), mouth={"worry": 1 - max(0, br) * 0.5, "o": 0.6 * max(0, br)}, shrug=0.02 * br)
    sarge.update(lean=9 - 3 * br, head=(6 - 4 * br - 20 * g, -8 - 8 * g, -6), look=(0.0, -0.2 + 1.1 * g), lid=0.55 - 0.3 * g + blink(t, (0.9, 2.0)), brow=(0.4, -0.9), mouth={"worry": 1 - max(0, -br) * 0.5, "o": 0.6 * max(0, -br)}, shrug=-0.02 * br)
    you["hands"] = {"L": (rel(ya, 6, 0.20, 0.36, 0.54), (0.9, 0.3, -0.2), None, None), "R": (rel(ya, 6, -0.22, 0.36, 0.56), (-0.9, 0.3, -0.2), None, None)}
    sarge["hands"] = {s: (rel(sa, -16, k * 0.22, 0.36, 0.55), (k * 0.7, 0.6, -0.6), None, None) for s, k in SIDES}
    ms = dict(at=V((0.56, 1.52, 0)), yaw=30, hat=True, lean=0, head=(16 * (1 - g) - 14 * g, 0), arms=(-0.4, -0.4), bob=0.003 * br)
    cam = K.mix(V((0.74, -0.42, 0.98)), V((0.80, 0.00, 1.02)), ss(t, 0.2, d))
    air = K.mix(0.20, 0.045, ss(t, 1.2, 2.6)) + 0.006 * math.sin(t * 23)
    return dict(set="in", cam=(cam, V((0.84, 2.5, 0.94)), 23, 3.0, V((0.8, 2.1, 0.95))), you=you, sarge=sarge, mouse=ms, lant=(V((0.86, 1.66, 0)), (1.7 + 0.2 * wob(t, 4, 2.4)) * ss(t, off, off + 0.15)), table=False, box=False, days=90, air=air, bulb=fl, alarm=0.35 * (0.5 + 0.5 * math.cos(t * 6)) * (t > off),
                day=0.16, see=12, lights=dict(key=0.16 + 0.64 * fl, cold=1.0, bar=0.8 * fl, char=2.6 + 2.6 * fl, window=0.45, gauge=1.0), beard=3)  # fmt: skip


def s9(t, d):  # day one hundred: 300 metres down... and someone knocks
    fear = ss(t, KNOCK[0], KNOCK[0] + 0.12)
    up = ss(t, KNOCK[0] + 0.08, KNOCK[0] + 0.40)
    spin = 3.0 * ss(t, 3.0, d + 0.3)
    kn = sum(math.exp(-(t - q) * 22) for q in KNOCK if t >= q)
    ya, sa = V((-0.44, 1.82, 0)), V((0.60, 1.90, 0))
    br = math.sin(t * 4.2) * (1 - fear)
    tr = 0.006 * math.sin(t * 43) * fear
    you = dict(root=ya, yaw=K.mix(16, 30, up), lean=5 * (1 - fear) - 8 * up, crouch=0.04 + 0.05 * fear, head=(K.mix(10 + 3 * br, -22, up), 8, 4), look=(0.1, K.mix(-0.4, 0.45, up)), lid=K.mix(0.50, 0.02, fear) + blink(t, (0.9,)), wide=fear, brow=(0.3 + 0.7 * fear, -0.8), shrug=0.045 * fear, mouth={"worry": 1 - fear, "eek": fear})
    sarge = dict(root=sa, yaw=K.mix(-16, -34, up), lean=5 * (1 - fear) - 8 * up, crouch=0.04 + 0.05 * fear, head=(K.mix(10 - 3 * br, -22, up), -10, -4), look=(-0.1, K.mix(-0.4, 0.45, up)), lid=K.mix(0.55, 0.02, fear) + blink(t, (1.3,)), wide=fear, brow=(0.3 + 0.7 * fear, -0.7), shrug=0.045 * fear, mouth={"worry": 1 - fear, "wow": 0.8 * fear, "o": 0.2 * fear})
    for p, r0, y0 in ((you, ya, 20), (sarge, sa, -22)):
        p["hands"] = {s: (K.mix(rel(r0, y0, k * 0.27, 0.06, 0.80), rel(r0, y0, k * 0.13, 0.30, 1.14) + V((tr, 0, 0)), fear), (k, 0.3, -0.5), (-k * 0.3, 0.2, 1) if fear > 0.5 else None, None) for s, k in SIDES}
        p["grip"] = {"L": "open", "R": "open"} if fear > 0.5 else {}
    hr = rel(ya, 16, -0.34, 0.26, K.mix(0.86, 1.12, fear))
    you["hands"]["R"], you["grip"] = (hr, (-0.8, 0.3, -0.3), None, None), {**you["grip"], "R": "grip"}
    st = sum((shake(t, q, 0.013) for q in KNOCK), V((0, 0, 0)))
    e = ss(t, 1.6, 2.5)
    cam = K.mix(K.mix(V((0.08, -0.78, 1.14)), V((0.08, -0.60, 1.14)), ss(t, 0, 1.6)), V((0.22, -0.36, 0.72)), e) + st
    tgt = K.mix(V((0.07, 2.2, 1.24)), V((0.02, 1.98, 1.98)), e)
    dr = [(T.HATCH + V((0, 0, -0.2)), (0, 0, 0), 0.5, 50, 0.011, q, q + 0.12, 0.9) for q in KNOCK] + [(T.HATCH + V((0.1, -0.1, -0.2)), (0, 0, 0), 0.06, 7, 0.016, 2.6, 9, 0.9)]
    return dict(set="in", cam=(cam, tgt, 22, 4.0, K.mix(V((0.0, 1.8, 1.4)), V((0.0, 1.8, 1.9)), e)), you=you, sarge=sarge, mouse=dict(on="sarge", yaw=K.mix(0, -30, up), head=(-20 * up, 0), hat=True, arms=(-0.4 - 2.2 * fear,) * 2, bob=0), lant=(hr + V((0, -0.01, -0.33)), 1.7 + 0.15 * wob(t, 4, 2.4)), lid=1.6 * kn, lidw=-spin, table=False, ladder=False, days=100, air=0.03 + 0.004 * math.sin(t * 20),
                bulb=0.0, alarm=0.22 + 0.22 * math.cos(t * 5), drops=dr, dust_in=KNOCK[0], day=0.13, see=12, lights=dict(key=0.22, cold=1.3, bar=0.0, char=7.5, window=0.5, hatch=1.0), beard=3)  # fmt: skip


def s10(t, d):  # it is the octopus: it hugs you and takes you up
    c = CUTS_IN[10][0]
    base_day = dict(set="sea", surf=30.0, prop=30, beard=3, warm=1.0)
    if t < c:  # its face, the tip of an arm on the hatch
        S = sub_at(SO, 0, 0, 0)
        oc = octo_top(S, t, dz=0.55, pitch=16, lid=0.22, low=0.72, look=(0, -0.4), roll=6 * math.sin(t * 5))
        M = mat_of(oc)
        kn = abs(math.sin(t * 9))
        hat = S @ V((T.HATCH.x, 1.6, 4.86))
        lines = []
        for j in range(8):
            if j == 4:
                b, _o = base(M, j)
                lines.append((*O.through([b, S @ V((-1.9, -0.2, 5.0)), S @ V((-2.0, 1.2, 6.6)), hat + V((-0.7, 0.15, 1.9 + 0.2 * kn)), hat + V((0.02, 0.05, 0.12 + 0.35 * kn))], tuple(hat + V((-0.9, 0, 0)))), 0.9))
            elif j in (3,):
                lines.append(hug(M, S, j, 0.5, t))
            else:
                lines.append(free(M, t, j, -0.35, 3.0, 9.0) if j not in (2, 5) else hug(M, S, j, 0.6, t))
        oc["lines"] = lines
        cam = SO + K.mix(V((2.6, 9.6, 4.4)), V((2.3, 9.0, 4.5)), t / c)
        o = S.translation
        you = dict(root=at_window(o, 0.12), yaw=180, head=(-24, 0, 4), look=(0, 0.8), mouth="eek", wide=1, lid=0.03, brow=(1, -0.6))
        sarge = dict(root=at_window(o, 0.62), yaw=180, head=(-24, 0, -4), look=(0, 0.8), mouth="wow", wide=1, lid=0.03, brow=(1, -0.5))
        return dict(base_day, you=you, sarge=sarge, cam=(cam, SO + V((0.0, -1.0, 5.9)), 24, 5, SO + V((0, -1.2, 6.2))), sub=S, lit=0.8, beam=0.15, oct=oc, bub=[(SO + V((1.5, 2.5, 3)), 40, 1.2, 0.09, 1.3, 0, 99, 3)], day=0.36, see=30, net=2.0, sun=0.42, rim=1.0, fish=0)
    u = t - c
    n = d - c
    go = 0.62
    w = ss(u, 0.02, 0.50)
    v = max(0, u - go)
    T_ = n - go
    h = 23.0 * (v / T_) ** 1.55 if v > 0 else 0
    sq = math.sin(math.pi * K.clamp((u - 0.30) / 0.36)) * 0.7 * (u < go + 0.05)
    tl = 24 * ss(v, 0, 0.6)
    S = sub_at(SO + V((0, 0, h)), 0, tl, 4 * math.sin(u * 5))
    st = ss(v, 0.0, 0.35)
    oc = dict(at=S @ V((0, -2.75, 5.45 - sq)), yaw=180, pitch=12 - tl * 0.0 - tl, roll=0, lid=0.12 + 0.35 * (1 - st), low=0.50, look=(0, 0.2 * st), stretch=st, breathe=-2 * sq)
    M = mat_of(oc)
    lines = []
    for j in range(8):
        a, b = free(M, t, j, -0.35, 3.0, 9.0), hug(M, S, j, 1.0, t)
        if j in (0, 7):  # two arms trail behind and push the water
            tr = free(M, t, j, -1.35, 0.35, 10.5, 0.30, 0.2, 9.0)
            b = blend(b, tr, st)
        lines.append(blend(a, b, w))
    oc["lines"] = lines
    o = S.translation
    you = dict(root=at_window(o, 0.12), yaw=180, head=(-14, 0, 6 * math.sin(t * 7)), mouth="laugh", lid=0.05, wide=1, brow=(1, 0), look=(0, 0.6))
    sarge = dict(root=at_window(o, 0.62), yaw=180, head=(-14, 0, -6 * math.sin(t * 7)), mouth="laugh", lid=0.05, wide=1, brow=(1, 0), look=(0, 0.6))
    if tl > 3:  # tilted, they would stick out of it: the light of the window is enough
        you = sarge = None
    e = ss(v, 0.0, T_ * 0.9)
    cam = SO + V((6.4 + 6.2 * e, 12.0 - 4.2 * e, 1.0 + 0.92 * h + 1.8 * e)) + V((K.wob(t, 1, 5), 0, K.wob(t, 2, 5))) * 0.03 * st
    tgt = V((SO.x + 0.2 - 0.3 * e, SO.y - 0.6 - 1.4 * e, 3.6 + h + 1.3 * e))
    bub = [(lambda q: SO + V((0, -1.0, 0.5 + 23.0 * (np.clip((q - c - go) / T_, 0, 1)) ** 1.55)), 260, 2.0, 0.17, 0.5, c + go, d, 1.6), (SO + V((0, 0, -1)), 70, 3.2, 0.14, 2.2, c + go, c + go + 0.3, 2.5)]
    return dict(base_day, cam=(cam, tgt, 22, 5, S @ V((0, 0, 3.5))), you=you, sarge=sarge, mouse=None, sub=S, lit=0.9, beam=0.35, oct=oc, dust=(SO, c + go, 1.15), bub=bub, day=K.mix(0.36, 1.25, ss(h, 0, 20)), see=K.mix(26, 34, ss(h, 0, 20)), net=3.0, sun=K.mix(0.42, 1.3, ss(h, 0, 20)), rim=1.0, fish=0, white=ss(h, 20.8, 23))


def mat_of(oc):
    q = K.Matrix.Rotation(math.radians(oc.get("yaw", 0)), 3, "Z") @ K.Matrix.Rotation(math.radians(oc.get("pitch", 0)), 3, "X") @ K.Matrix.Rotation(math.radians(oc.get("roll", 0)), 3, "Y")
    return K.Matrix.Translation(oc["at"]) @ q.to_4x4()


def s11(t, d):  # saved! ... and a giant wave comes
    seen = 2.02
    bob = 0.16 * math.sin(t * 1.9 + 0.6)
    drop = 0.55 * math.exp(-3.5 * t) * math.cos(t * 7)
    S = sub_at(TOP + V((0, 0, -2.55 + bob + drop)), 0, 2.5 * math.sin(t * 1.7), 3.5 * math.sin(t * 1.4 + 1))
    R3 = S.to_3x3()
    q = ss(t, seen, seen + 0.28)
    pop = K.spring(t, 0.16, 0.55, 0.9)
    lid = 112 * K.spring(t, 0.02, 0.4, 0.8)
    hx = S @ V((T.HATCH.x, 1.95, 4.62))
    yr = hx + V((0, 0, -1.55 + 0.80 * pop))
    wv = math.sin(t * 13)
    joy = 1 - q
    you = dict(root=yr, yaw=K.mix(176, 100, q), lean=-4 - 4 * q, head=(-8 * joy - 14 * q, K.mix(0, 74, q), 4 * wv * joy), look=(0.5 * q, 0.1 + 0.6 * q), lid=0.05 + 0.25 * joy, squint=0.3 * joy, wide=q, brow=(0.9, -0.8 * q), mouth={"laugh": joy, "eek": q}, shrug=0.04 * q)
    you["hands"] = {s: (K.mix(yr + V((-k * (0.44 + 0.05 * wv), 0.05, 1.72 + 0.07 * wv)), yr + V((-k * 0.34, 0.16, 1.50)), q), (k * 0.8, 0.2, -0.5), (k * 0.25, 0, 1), None) for s, k in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    sr = S @ V((T.HATCH.x + 0.66, 0.95, 4.58)) + V((0, 0, 0.05 * abs(math.sin(t * 7)) * joy))
    sarge = dict(root=sr, yaw=K.mix(168, 262, q), lean=-4 - 5 * q, head=(-6 - 14 * q, K.mix(4, -60, q), -4 * wv * joy), look=(0.1, 0.6 * q), lid=0.1 + 0.25 * joy, squint=0.3 * joy, wide=q, brow=(0.9, -0.8 * q), mouth={"grin": joy, "wow": q}, crouch=0.06 * q)
    sarge["hands"] = {s: (K.mix(sr + V((-k * 0.42, 0.06, (1.80 if s == "L" else 1.62) + 0.07 * wv * k)), sr + V((-k * 0.36, 0.14, 1.52)), q), (k * 0.8, 0.2, -0.5), (k * 0.25, 0, 1), None) for s, k in SIDES}
    sarge["grip"] = {"L": "open", "R": "open"}
    # the octopus says good-bye
    oat = TOP + V((2.9, -3.4, 0.95 + 0.22 * math.sin(t * 1.7 + 2) - 1.1 * ss(t, seen + 0.35, d)))
    oc = dict(at=oat, yaw=K.mix(158, 190, q), pitch=K.mix(6, -6, q), roll=6 * math.sin(t * 2.2), lid=K.mix(0.20, 0.0, q), low=K.mix(0.74, 0.0, q), look=(K.mix(0.2, 0.5, q), K.mix(0, 0.5, q)))
    M = mat_of(oc)
    lines = []
    for j in range(8):
        if j == 4:
            b, _o = base(M, j)
            hi = TOP + V((-2.5, -2.4, 6.0))
            s_ = 0.9 * math.sin(t * 5.2) * (1 - 0.6 * q)
            lines.append((*O.through([b, TOP + V((0.4, -2.9, -0.9)), TOP + V((-1.6, -2.7, 1.0)), hi + V((0.1 + 0.35 * s_, 0, -2.2)), hi + V((1.0 * s_, 0, -0.4)), hi + V((1.9 * s_, 0.1, 0.8))], tuple(hi + V((0.5, 9, 0)))), 0.95))
        elif j == 3:
            b, _o = base(M, j)
            lines.append((*O.through([b, oat + V((-0.2, 2.4, -1.0)), S @ V((2.0, 0.9, 3.3)), S @ V((1.0, 1.9, 3.75)), S @ V((0.2, 3.0, 3.35)), S @ V((-0.4, 3.7, 2.6))], tuple(S @ V((0, 1.5, 1.0)))), 0.9))
        else:
            lines.append(free(M, t, j, -0.6, 0.6, 7.0, 0.3))
    oc["lines"] = lines
    # the wave: a line on the horizon first, a wall at the end
    wh = K.keys(t, [(0.0, 0.08), (seen - 0.4, 0.40), (d, 1.50)])
    wy = K.keys(t, [(0.0, -40.0), (d + 0.2, -10.5)])
    e = ss(t, seen - 0.35, seen + 0.75)
    cam = TOP + K.mix(K.mix(V((-0.9, 8.3, 3.0)), V((-1.0, 8.9, 3.0)), ss(t, 0, seen)), V((-1.5, 12.2, 1.5)), e) + V((0, 0, 0.5 * bob)) + V((K.wob(t, 1, 4), 0, K.wob(t, 2, 4))) * 0.05 * q
    tgt = TOP + K.mix(V((0.62, 0.8, 3.75)), V((0.5, -4.0, 5.5)), e)
    white = ss(t, d - 0.24, d - 0.04)
    return dict(set="top", cam=(cam, tgt, K.mix(29, 24, e), 7, K.mix(yr + V((0, 0, 1.4)), TOP + V((0, -3, 4)), e * 0.4)), you=you, sarge=sarge, mouse=dict(on="you", yaw=K.mix(170, 40, q), hat=True, arms=(-2.6, -2.6), bob=0.03 * abs(wv) * joy), sub=S, xlid=lid, prop=30, lit=0.6, beam=0.0, oct=oc, wave=(wh, wy), see=1e6, net=0.0, day=1.0, shade=q, white=white, splash=(S, t), beard=3)


FN = (s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11)


# ---------------------------------------------------------------- the frames


def stretch_to(B, f, o, a, b):
    d = V(b) - V(a)
    B.put(o, "location", f, a)
    B.put(o, "rotation_quaternion", f, d.to_track_quat("Z", "Y"))
    B.put(o, "scale", f, (1, 1, max(1e-3, d.length)))


def animate(r, who, cam, only=None):
    B = K.Bake()
    cuts = [a + n for a, n in SHOTS]
    for i, cc in CUTS_IN.items():
        cuts += [SHOTS[i][0] + math.ceil(c * FPS - 1e-6) for c in cc]
    away = dict(root=FAR)
    vis = lambda o, f, on: B.put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
    oc = r["oct"]
    for i, (a, n) in enumerate(SHOTS):
        if only is not None and i not in only:
            continue
        for k in range(n):
            f, t = a + k + 1, k / FPS
            s = FN[i](t, n / FPS)
            s["t"], s["i"] = t, i
            STATE[f] = s
            heads = {}
            for nm, p in who.items():
                p.pose(B, f, s.get(nm) or away)
                heads[nm] = V(p.headpos) + V((0, 0, 0.035))
            for j, o in enumerate(who["you"].beards):
                vis(o, f, s.get("beard", 0) == j + 1)
            pose_mouse(B, f, r, s, heads)
            loc, tgt, lens, fst, foc = s["cam"]
            inside = s["set"] == "in"
            ST.aim(B, cam, f, loc, tgt, lens, fst * (0.62 if inside else 0.10), foc, 0.007 if inside else 0.03)
            # the room
            B.put(r["lid"], "rotation_euler", f, (math.radians(s.get("lid", 0)), 0, 0))
            B.put(r["lidw"], "rotation_euler", f, (0, s.get("lidw", 0), 0))
            B.put(r["air"], "rotation_euler", f, (0, math.radians(-120 + 240 * s.get("air", 1)), 0))
            for nm, sp in (("deep", 0.5), ("deep2", 0.8)):
                B.put(r[nm], "rotation_euler", f, (0, 0.8 * wob(t, sp * 9, sp), 0))
            tb = s.get("table", True)
            B.put(r["table"], "location", f, V((1.42, 1.5, 0)) if tb is True else tb or FAR)
            for o in r["ladder"]:
                vis(o, f, s.get("ladder", i in (2, 3)))
            vis(r["box"], f, s.get("box", True))
            vis(r["box2"], f, i in (5, 6, 9))
            for j, o in enumerate(r["marks"]):
                vis(o, f, j < s.get("days", 0))
            for nm in ("pan",):
                p, ro = s.get(nm, (FAR, (0, 0, 0)))
                B.put(r[nm], "location", f, p)
                B.put(r[nm], "rotation_euler", f, tuple(math.radians(q) for q in ro))
            lp, _lw = s.get("lant", (FAR, 0))
            B.put(r["lant"], "location", f, lp)
            p, z, ro = s.get("cheese") or (FAR, 1, (0, 0, 0))
            B.put(r["cheese"], "location", f, p)
            B.put(r["cheese"], "scale", f, (z, z, z))
            B.put(r["cheese"], "rotation_euler", f, ro)
            B.put(r["bigbub"], "location", f, p + V((0, 0, 0.13)) if p is not FAR else FAR)
            p, ro = s.get("brush", (FAR, (0, 0, 0)))
            B.put(r["brush"], "location", f, p)
            B.put(r["brush"], "rotation_euler", f, ro)
            for o, p in zip(r["foam"], s.get("foam") or [FAR] * 11, strict=False):
                B.put(o, "location", f, p)
            B.put(r["tube"], "rotation_euler", f, (0, 0, math.radians(s.get("tube", 0))))
            # fishing
            if "rod" in s:
                p, tl, yw = s["rod"]
                M = K.Matrix.Translation(p) @ K.Matrix.Rotation(math.radians(yw), 4, "Z") @ K.Matrix.Rotation(tl, 4, "X") @ K.Matrix.Translation((0, 0, -0.25))
                B.put(r["rod"], "location", f, M.translation)
                B.put(r["rod"], "rotation_euler", f, M.to_euler())
                tip = M @ V((0, 0.015, 1.15))
                e = s.get("string")
                stretch_to(B, f, r["string"], tip, e if e is not None else s["dinner"][0])
            else:
                B.put(r["rod"], "location", f, FAR)
                stretch_to(B, f, r["string"], FAR, FAR + V((0, 0, 1)))
            p, ro, tt = s.get("dinner", (FAR, (0, 0, 0), 0))
            B.put(r["dinner"][0], "location", f, p)
            B.put(r["dinner"][0], "rotation_euler", f, ro)
            B.put(r["dinner"][1], "rotation_euler", f, (0, 0, 0.7 * math.sin(tt * 40)))
            # the submarine from outside
            S = s.get("sub")
            S = S if S is not None else K.Matrix.Translation(FAR)
            B.put(r["sub"], "location", f, S.translation)
            B.put(r["sub"], "rotation_euler", f, S.to_euler())
            B.put(r["prop"], "rotation_euler", f, (0, s.get("prop", 0), 0))
            B.put(r["xlid"], "rotation_euler", f, (0, -math.radians(s.get("xlid", 0)), 0))
            B.put(r["xcap"], "rotation_euler", f, (0, 0, -math.radians(s.get("cap", 0))))
            p, yw = s.get("ship", (FAR, 0))
            B.put(r["ship"], "location", f, p)
            B.put(r["ship"], "rotation_euler", f, (0, 0, math.radians(yw)))
            for j, o in enumerate(r["charges"]):
                cc = s.get("charges", ())
                B.put(o, "location", f, cc[j][0] if j < len(cc) else FAR)
                B.put(o, "rotation_euler", f, cc[j][1] if j < len(cc) else (0, 0, 0))
            q = s.get("oct")
            if q:
                oc.pose(B, f, **{x: y for x, y in q.items() if x != "lines"})
            else:
                B.put(oc.head, "location", f, FAR)
    B.write(cuts)


def _place(o, p, z, a=None):
    o.location = p
    o.scale = (z, z, z) if isinstance(z, float) else z
    if a is not None:
        o["a"] = float(a)
        o.update_tag()


def school(kind, t):
    n = 70
    j = np.arange(n)
    h = lambda k: np.modf(np.abs(np.sin((j + 1) * (12.9898 + k * 7.13))) * 43758.5453)[0]  # noqa: E731
    if kind == 1:  # passing behind the ship / the window
        a = 3.2 + 0.32 * t + 0.9 * h(1)
        c, rad = (SO if kind == 1 else V((0, 0, 0))) + V((-1.0, 1.0, 5.6)), 6.5
    else:
        a = 2.4 + 0.42 * t + 1.7 * h(1)
        c, rad = SO + V((0.5, -4.5, 8.6)), 8.0
    r_ = rad + 2.4 * (h(2) - 0.5)
    p = np.stack((c.x + r_ * np.cos(a), c.y + 0.8 * r_ * np.sin(a), c.z + 2.6 * (h(3) - 0.5) + 0.3 * np.sin(t * 2 + j)), -1)
    d = np.stack((-np.sin(a), 0.8 * np.cos(a), 0.10 * np.cos(t * 2 + j)), -1)
    w = 0.16 * np.sin(t * 17 + j * 1.9)
    d[:, 0] += w * d[:, 1]
    d[:, 1] -= w * d[:, 0]
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    F = np.zeros((n, 3, 3))
    F[:, :, 1] = -d
    F[:, :, 0] = np.cross(F[:, :, 1], np.array([0, 0, 1.0]))
    F[:, :, 0] /= np.linalg.norm(F[:, :, 0], axis=1, keepdims=True)
    F[:, :, 2] = np.cross(F[:, :, 0], F[:, :, 1])
    return p, 0.42 + 0.30 * h(4), F


def set_all(o, on):
    if o.hide_render == on:
        o.hide_render = not on


def before(r, colls):
    """Everything that is set just before a frame is rendered."""
    g = W.water_group().nodes
    val = lambda m, n: m.node_tree.nodes[n].outputs[0]  # noqa: E731
    em = lambda m: m.node_tree.nodes["Emission"].inputs[1]  # noqa: E731
    L0 = {k: r[k].data.energy for k in ("key", "cold", "bar", "window", "sunw", "rimw", "warmw", "insea", "xlamp", "lantL", "sunT", "skyF")}
    L0["heads"] = r["heads"][0].data.energy
    N = r["fallm"].node_tree.nodes

    def go(f):
        s = STATE[f]
        t, kind = s["t"], s["set"]
        for n, c in colls.items():
            set_all(c, n == "all" or n == kind or (n == "sub" and kind != "in") or (n == "swim" and kind != "top"))
        g["time"].outputs[0].default_value = t * 0.55 + s["i"] * 3.1
        g["day"].outputs[0].default_value = s.get("day", 0.6)
        g["see"].outputs[0].default_value = s.get("see", 18)
        g["net"].outputs[0].default_value = s.get("net", 2.0)
        lt = s.get("lights", {})
        q = s.get("oct")
        if q and q.get("lines"):
            r["oct"].set_arms(q["lines"])
        elif q:  # only its eye is seen, through the window
            M = mat_of(q)
            r["oct"].set_arms([free(M, t, j, -1.0, 0.8, 8.0) for j in range(8)])
        else:
            z = np.linspace(0, 1, O.NR)[:, None] * np.array([0, 0, 1.0]) + np.array(tuple(FAR))
            r["oct"].set_arms([(z, np.tile([1.0, 0, 0], (O.NR, 1)), 1.0)] * 8)
        # swarms
        p, z = W.beads(t, s.get("bub") or [])
        r["bub"].set(p, z)
        if kind != "top":
            W.sway(r["kelp"], f / FPS)
            if s.get("fish"):
                p, z, F = school(s["fish"], f / FPS)
                r["school"].set(p, z, F)
            else:
                r["school"].set(np.zeros((0, 3)), np.zeros(0))
        if kind == "in":
            room(s, t, lt)
        elif kind == "sea":
            under(s, t, f)
        else:
            above(s, t, f)
        lit = s.get("lit", 0)
        r["xlamp"].data.energy = L0["xlamp"] * lit
        em(r["xbulbm"]).default_value = 0.05 + 6 * lit
        bm = lit * s.get("beam", 1.0)
        em(r["headm"]).default_value = 0.10 + 16 * lit * (0.35 + 0.65 * s.get("beam", 1.0))
        val(r["beamm"], "k").default_value = 0.42 * bm
        for h in r["heads"]:
            h.data.energy = L0["heads"] * bm

    def room(s, t, lt):
        bl = s.get("bulb", 1.0)
        em(r["bulbm"]).default_value = 0.04 + 20 * bl
        for o in r["bulbs"]:
            o.data.energy = 42 * bl
        al = s.get("alarm", 0)
        em(r["alarmm"]).default_value = 0.25 + 16 * al
        r["alarmL"].data.energy = 75 * al
        for n in ("key", "cold", "bar", "window"):
            r[n].data.energy = L0[n] * lt.get(n, 1.0) * (max(bl, 0.02) if n == "bar" and n not in lt else 1)
        r["gaugeL"].data.energy = 7 * lt.get("gauge", 0.0)
        r["hatchL"].data.energy = 34 * lt.get("hatch", 0.0) + 60 * lt.get("up", 0.0)
        r["insea"].data.energy = L0["insea"] * s.get("day", 0.6)
        r["eyeL"].data.energy = 26 * s.get("eyelight", 0) + (16 if s["i"] == 6 else 0)
        loc, _tg, _l, _f, foc = s["cam"]
        c = (V(loc) - V(foc)).normalized()
        r["charL"].location = V(foc) + c * 0.75 + V((-c.y, c.x, 0)) * -0.45 + V((0, 0, 0.45))
        r["charL"].data.energy = lt.get("char", 5)
        lp, lw = s.get("lant", (FAR, 0))
        r["lantL"].data.energy = L0["lantL"] * lw
        em(r["flame"].data.materials[0]).default_value = 40 * min(1, lw)
        # water in the room
        fz = s.get("flood")
        r["flood"].location = V((0, 0, fz)) if fz else FAR
        r["flood"].scale = (1, 1, 1 + 2.2 * s.get("swell", 0))
        r["floodm"].node_tree.nodes["offset"].inputs["Location"].default_value = (0.4 * t, 0.9 * t, 1.6 * t)
        fl = s.get("fall", 0)
        for o in (r["fall"], r["fall2"]):
            o.location = T.HATCH + V((0.30, 0.0, 0.10)) if fl > 0 else FAR
            o.scale = (max(0.05, fl) * 0.95, max(0.05, fl) * 0.95, 1)
        val(r["fallm"], "run").default_value = -t * 2.6
        val(r["fallm2"], "run").default_value = -t * 3.4
        lk = s.get("leaks", (0, 0, 0, 0))
        for o, w, (o0, *_x) in zip(r["leaks"], lk, A.LEAKS, strict=True):
            o.location = o0 if w > 0.03 else FAR
            o.scale = (1, max(0.05, w), 1)
        p, w = s.get("headleak", (FAR, 0))
        r["leakh"].location = p if w > 0.03 else FAR
        r["leakh"].scale = (1, max(0.05, w), 1)
        p, z = A.spray(t, s.get("drops") or [], s.get("dropfloor", s.get("flood") or 0.0))
        r["drops"].set(p, z)
        mi = s.get("mist")
        for j, o in enumerate(r["mist"]):
            if mi and mi[1] > 0.02:
                u = (t * 1.5 + j * 0.0625 * 1.0 + (j * 0.37) % 1) % 1.0
                a = j * 2.4
                _place(o, mi[0] + V((0.75 * u * math.cos(a), 0.6 * u * math.sin(a), 0.06 + 0.30 * u)), 0.10 + 0.32 * u, mi[2] * mi[1] * math.sin(math.pi * u) * 0.9)
            else:
                _place(o, FAR, 0.1, 0)
        di = s.get("dust_in")
        for j, o in enumerate(r["grit"]):
            u = t - di - (j * 0.37 % 1) * 0.6 if di else -1
            o.location = T.HATCH + V((0.5 * math.cos(j * 2.4), 0.45 * math.sin(j * 2.4), -0.32 - 4.9 * u * u)) if 0 < u < 0.8 else FAR

    def under(s, t, f):
        for n, k in (("sunw", "sun"), ("rimw", "rim"), ("warmw", "warm")):
            r[n].data.energy = L0[n] * s.get(k, 0.5)
        val(r["raym"], "k").default_value = 0.20 * s.get("day", 0.6) * 1.3
        r["under"].location.z = s.get("surf", W.SURF)
        r["underm"].inputs["W"].default_value = f / FPS * 0.8
        em(bpy_mat("undersurf")).default_value = s.get("day", 0.6) * 1.0
        rg = s.get("rings", ())
        val(r["ringm"], "k").default_value = 1.3
        for j, o in enumerate(r["rings"]):
            if j < len(rg):
                p, z, a = rg[j]
                o.location, o.scale = p, (z, z, 1)
                o.hide_render = a < 0.03
            else:
                o.location = FAR
        for j, o in enumerate(r["dust"]):
            du = s.get("dust")
            u = t - du[1] if du else -1
            if u <= 0.01:
                _place(o, FAR, 0.1, 0)
                continue
            a = j * 2.399
            q = 1 - math.exp(-1.9 * u)
            v = 0.6 + 0.8 * ((j * 0.618) % 1)
            rr = 1.2 + 6.2 * q * v
            p = du[0] + V((rr * math.cos(a) * 0.95, rr * math.sin(a) * 1.15 - 0.8, W.BED + 0.25 + (0.4 + 1.6 * ((j * 0.414) % 1)) * q * du[2]))
            _place(o, p, (0.5 + 1.8 * q) * (0.8 + 0.4 * ((j * 0.29) % 1)) * du[2], 0.46 * min(1, u * 8) * math.exp(-1.7 * u))
        for j, b in enumerate(r["blast"]):
            u = t - BLASTS[j][0] if s.get("blasts") and j < len(BLASTS) else -1
            p0 = SO + V(BLASTS[j][1]) if u >= 0 else FAR
            q = 1 - math.exp(-8 * max(0, u))
            for k, o in enumerate(b["puffs"]):
                a, e = k * 2.4, (k * 0.618 % 1) * 2 - 1
                w = V((math.cos(a) * math.sqrt(1 - e * e), math.sin(a) * math.sqrt(1 - e * e), e))
                if u < 0:
                    _place(o, FAR, 0.1, 0)
                else:
                    _place(o, p0 + w * (1.5 * q) + V((0, 0, 0.9 * u)), 0.5 + 1.4 * q, 0.62 * math.exp(-1.6 * u))
            c = 0.95 * math.sin(math.pi * K.clamp(u / 0.22)) if u >= 0 else 0
            _place(b["core"], p0 if c > 0.02 else FAR, max(0.01, c))
            b["light"].location, b["light"].data.energy = p0, 26000 * math.exp(-9 * u) if u >= 0 else 0

    def above(s, t, f):
        r["ocean"].time = 2.0 + f / FPS * 1.25
        wh, wy = s["wave"]
        v = A.wave_verts(t, wh)
        v += np.array(tuple(TOP + V((0, wy, -0.7))))
        r["wave"].data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        r["wave"].data.update()
        r["wavem"].node_tree.nodes["offset"].inputs["Location"].default_value = (0, -1.1 * t, 0)
        sh = s.get("shade", 0)
        r["sunT"].data.energy = L0["sunT"] * (1 - 0.45 * sh)
        r["skyF"].data.energy = L0["skyF"]
        n = A.NU + 1
        j0 = round(0.86 * A.NV)
        lip = v.reshape(A.NV + 1, n, 3)[j0]
        for j, (o, (a, b, c)) in enumerate(zip(r["lip"], r["lipr"], strict=True)):
            q = lip[int((0.22 + 0.56 * a) * A.NU)]
            u = (t * 0.9 + b) % 1.0
            _place(o, V((q[0], q[1] - 0.6 + 1.2 * u, q[2] + 0.4 - 1.6 * u * wh)), (0.7 + 1.6 * u) * (0.35 + 0.8 * wh), 0.75 * math.sin(math.pi * u) * ss(wh, 0.3, 0.7))
            _ = (j, c)
        S, tt = s["splash"]
        o = S @ V((0, 2.0, 2.4))
        P, Z = A.spray(tt, [(o + V((x, y, 0)), (x * 0.6, 0.9, 5.2), 2.0, 700, 0.026, -0.75, 0.10, 1.5) for x, y in ((-1.8, 0), (1.8, 0), (0, 1.4))], -0.4)
        k = 260  # drops blown from the lip
        j = np.arange(k)
        h = lambda q: np.modf(np.abs(np.sin((j + 1) * (12.9898 + q * 7.13))) * 43758.5453)[0]  # noqa: E731
        u = (tt * 0.8 + h(1)) % 1.0
        q = lip[((0.15 + 0.7 * h(2)) * A.NU).astype(int)]
        P2 = q + np.stack((h(3) - 0.5, 3.0 * u, 1.5 * u - 5.5 * u * u + h(4) - 0.5), -1) * (0.4 + wh)
        Z2 = 0.05 * (0.4 + h(5)) * ss(wh, 0.25, 0.6) + 1e-4
        r["sprayT"].set(np.vstack((P, P2)), np.concatenate((Z, Z2)))

    return go


def bpy_mat(n):
    import bpy

    return bpy.data.materials[n]
