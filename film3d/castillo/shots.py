"""The eleven beats of "100 días de asedio": who does what, where the camera is and what the light is like."""

from __future__ import annotations

import json
import math
from pathlib import Path

from film3d.bunker.shots import SIDES, rel, shake
from film3d.castillo import cast as C
from film3d.castillo import castle as G
from film3d.escondite.shots import blink, talk, walk
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import studio as ST

V, ss, FAR = K.V, K.ss, C.FAR
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.40, 0.42, 0.42, 0.42, 0.50, 0.42, 0.42, 0.55, 0.65, 0.45, 1.0]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {0: (2.35,), 1: (1.45,), 3: (1.60,), 4: (1.62,), 6: (2.05,), 10: (1.20, 2.35)}
W, SILL = G.WALK, G.SILL
CLONK, SLAM, SNAP = 3.75, 1.08, 3.42  # the pot; the doors; the hen's stare
FIRE_AT = 0.66
CATCH = (2.00, 2.42, 2.84, 3.22)
BONK = 3.52
Z3 = (0, 0, 0)

DAY = dict(sun=3.6, sdir=(-0.55, -0.75, 0.62), scol=(1.0, 0.90, 0.74), sky=0.75, tint=(1.0, 1.0, 1.0), char=9, fill=0)
COURT = dict(sun=3.4, sdir=(-0.35, 0.55, 0.85), scol=(1.0, 0.90, 0.74), sky=0.85, tint=(1.0, 0.98, 0.95), char=10, fill=40)
EVE = dict(sun=0.0, sdir=(-0.35, 0.55, 0.85), sky=0.22, tint=(0.55, 0.62, 1.0), char=5, fill=6, warm=60)
SNOW = dict(sun=0.35, sdir=(-0.4, -0.7, 0.7), scol=(0.75, 0.85, 1.0), sky=0.42, tint=(0.62, 0.76, 1.0), char=11, fill=20)
NIGHT = dict(sun=0.9, sdir=(-0.45, -0.55, 0.62), scol=(0.55, 0.70, 1.0), sky=0.09, tint=(0.30, 0.45, 1.0), char=0, fill=0, stars=1)
DUSK = dict(sun=2.0, sdir=(-0.8, -0.5, 0.24), scol=(1.0, 0.56, 0.34), sky=0.42, tint=(1.0, 0.66, 0.62), char=9, fill=8)


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


def gate(a):
    """The two leaves of the front gate, opened inwards by a degrees."""
    return a


def leafpoint(k, a, q, z):
    """A point on the inner side of leaf k at the distance q from its hinge."""
    r_ = math.radians(a)
    return V((k * (G.GATE + 0.08) - k * q * math.cos(r_), G.DEEP + 0.02 + q * math.sin(r_) + 0.17, z))


def s0(t, d):  # an army... and only you
    c = CUTS_IN[0][0]
    root = V((-0.05, 0.98, W))
    if t < c:
        u = ss(t, 0, c)
        tn = 22 * math.sin(t * 1.9 - 0.6)
        you = dict(root=root + V((0.30, 0, 0)), yaw=tn * 0.3, lean=9, head=(2, tn * 0.7, 0), look=(0, 0), hands={s: (V((0.25 + k * 0.32, 0.20, SILL + 0.06)), (k, 0.6, -0.2), (k * -0.2, -1, -0.2), None) for s, k in SIDES}, grip={"L": "open", "R": "open"})
        cam = K.mix(V((-1.05, 4.3, 5.55)), V((-0.62, 1.95, 6.35)), u)
        return dict(cam=(cam, K.mix(V((0.4, -12, 4.0)), V((0.2, -16, 2.0)), u), 19, 7.0, K.mix(root + V((0, 0, 1.6)), V((0, -13, 1.5)), ss(t, 0.3, 1.3))), you=you, hen=dict(at=V((-0.12, 0.22, SILL)), yaw=10, neck=0.5 + 0.4 * math.sin(t * 2), turn=30 * math.sin(t * 2.3)), army=1, lights=DAY)
    u = t - c
    sl = ss(t, CLONK, CLONK + 0.09) * (1 - 0.72 * ss(t, 4.45, 4.75))
    cl = bump(t, CLONK + 0.12, 0.16)
    chew = math.sin(u * 26) * 0.006
    up = ss(t, 4.30, 4.55)
    you = dict(root=root, yaw=0, lean=3, shrug=0.03, crouch=0.03 + 0.03 * cl, head=(2 + 6 * cl, -10 * math.sin(u * 2.2) * (1 - ss(t, 3.5, 3.7)), 3 * math.sin(u * 31) * 0.3), helm=(0.05 + 0.95 * sl, 3 * sl), look=(-0.7 * math.sin(u * 2.4) * (1 - up), -0.12 + 0.15 * up), lid=0.05, wide=0.9, brow=(0.9, -0.9), mouth={"worry": 1 - up, "eek": 0.0 + 0.9 * up}, beard=0)
    a, b = rel(root, 0, -0.055, 0.262, 1.485 + chew), rel(root, 0, 0.055, 0.262, 1.485 - chew)
    you["hands"] = {"R": (K.mix(a, rel(root, 0, -0.12, 0.30, 1.70), up), (-0.9, 0.2, -0.7), (0.35, 0.35, 1), (0, 1, 0)), "L": (b, (0.9, 0.2, -0.7), (-0.35, 0.35, 1), (0, 1, 0))}
    you["grip"] = {"R": "relax" if up < 0.5 else "point", "L": "relax"}
    hl = ss(t, 3.9, 4.1)
    hen = dict(at=V((0.27, 0.16, SILL)), yaw=-6, neck=0.25 + 0.5 * ss(t, 2.6, 2.9), turn=-40 * (1 - ss(t, 3.0, 3.15)) - 0 + 48 * hl * (1 - ss(t, 4.7, 4.85)), tilt=10 * hl, lid=0.1 + 0.5 * hl * (1 - ss(t, 4.7, 4.85)) + blink(t, (3.2, 5.1)), beak=0.4 * bump(t, 4.9, 0.12), bob=0.004 * math.sin(t * 9))
    cam = K.mix(V((0.34, -2.05, 5.80)), V((0.16, -1.55, 5.68)), ss(t, c, d)) + shake(t, CLONK + 0.08, 0.012)
    return dict(cam=(cam, V((0.06, 0.9, 5.42)), 28, 3.2, root + V((0, -0.2, 1.55))), you=you, hen=hen, army=1, lights={**DAY, "char": 12})


def s1(t, d):  # shut the gate; count the food: one cheese. The hen doesn't count
    c = CUTS_IN[1][0]
    if t < c:
        a = 74 * (1 - ss(t, 0.05, SLAM) ** 1.5) if t < SLAM else 1.6 * math.exp(-9 * (t - SLAM)) * abs(math.sin((t - SLAM) * 30))
        push = 1 - a / 74
        root = V((0.0, K.mix(4.15, 2.86, push), 0))
        you = dict(root=root, yaw=0, lean=16 - 6 * push, crouch=0.10, head=(-8, 0, 0), look=(0.5 * math.sin(t * 9), 0.1), wide=0.7, brow=(0.7, -0.8), mouth={"eek": 0.8, "worry": 0.2}, helm=(0.1, 0))
        walk(you, root, 0, 0.9 * push * 1.6, 0.3)
        you["hands"] = {s: (leafpoint(k, a, 0.62 + 0.36 * push, 1.26), (k, 0.5, -0.5), (-k * 0.2, -1, 0.6), None) for s, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
        bz = K.mix(1.95, 1.28, ss(t, SLAM + 0.10, SLAM + 0.24))
        return dict(cam=(V((0.12, -1.15, 1.46)) + shake(t, SLAM, 0.03), V((0, 3.0, 1.46)), K.mix(24, 40, ss(t, 0.0, 1.0)), 5.0, V((0, 2.6, 1.5))), you=you, leaf=a, bar=V((0, G.DEEP + 0.25, bz)) if t > SLAM else None, lights={**COURT, "char": 6, "fill": 60}, dust=(V((0, 2.3, 0.5)), 0.7, 0.8 * ss(t, SLAM, SLAM + 0.1) * (1 - ss(t, SLAM + 0.3, 2.2))))
    tb = V((0.0, 6.3, 0))
    root = tb + V((-0.05, 0.86, 0))
    one = ss(t, 2.35, 2.6) * (1 - ss(t, 3.02, 3.2))
    two = ss(t, 3.12, 3.36) * (1 - ss(t, SNAP + 0.14, SNAP + 0.34))
    guilt = ss(t, SNAP + 0.08, SNAP + 0.3)
    ch, hn = tb + V((-0.36, -0.05, 0.838)), tb + V((0.42, -0.10, 0.838))
    you = dict(root=root, yaw=-14 * one + 22 * two - 8 * guilt, lean=9 + 3 * two - 6 * guilt, head=(12 - 10 * guilt, -10 * one + 16 * two - 0 * guilt, -5 * guilt), look=(-0.5 * one + 0.7 * two + 0.5 * guilt, -0.6 + 0.35 * guilt), lid=0.16 + blink(t, (1.9, 3.98)), wide=guilt, brow=(0.4 + 0.5 * guilt, -0.3 - 0.6 * guilt), mouth={"smile": one * 0.8, "worry": (1 - one) * (1 - guilt) * 0.6, "eek": guilt}, shrug=0.03 * guilt, helm=(0.05, 0))
    you["hands"] = {
        "R": (K.mix(tb + V((-0.55, 0.15, 0.90)), ch + V((-0.02, 0.10, 0.36 + 0.05 * math.sin(t * 16) * one)), one), (-0.8, 0.5, -0.5), (0.3, -0.8, -0.8 * one), None),
        "L": (K.mix(K.mix(tb + V((0.32, 0.30, 0.90)), hn + V((-0.16, 0.12, 0.40)), two), rel(root, 0, 0.20, 0.30, 1.34), guilt), (0.8, 0.5, -0.5), K.mix(V((0.5, -0.8, -0.5)), V((0, -0.2, 1)), guilt), (0, -1, 0) if guilt > 0.5 else None),
    }
    you["grip"] = {"R": "point" if one > 0.3 else "open", "L": "open" if guilt > 0.5 else "point" if two > 0.2 else "open"}
    sn = ss(t, SNAP - 0.02, SNAP + 0.06)
    hen = dict(at=hn, yaw=K.mix(24, 100, sn), neck=0.2 + 0.75 * sn, turn=K.mix(20 * math.sin(t * 5), 26, sn), nod=-6 * sn, angry=sn, lid=0.08 + 0.22 * sn + blink(t, (2.2,)), flap=0.55 * bump(t, SNAP + 0.1, 0.16), beak=0.9 * bump(t, SNAP + 0.12, 0.12) + 0.7 * bump(t, SNAP + 0.42, 0.12), bow=8 * sn)
    cam = K.mix(V((0.30, 4.02, 1.60)), V((0.16, 4.30, 1.52)), ss(t, c, d))
    return dict(cam=(cam, tb + V((0.02, 0.45, 1.24)), 27, 3.6, root + V((0, -0.3, 1.45))), you=you, hen=hen, table=(tb, 0), cheese=(ch, 0.3), leaf=0, bar=V((0, G.DEEP + 0.25, 1.28)), lights={**COURT, "warm": 40})


BR = (-4.8, -3.2, -1.6, 1.6, 3.2)


def s2(t, d):  # a hundred soldiers of straw
    pan = ss(t, 0.0, 2.35)
    x = K.mix(-3.35, 0.40, pan)
    root = V((-0.05, 0.86, W))
    fall = ss(t, 2.55, 2.92) ** 2
    hit = bump(t, 2.98, 0.12)
    see = ss(t, 3.02, 3.16)
    brooms = []
    for i, bx in enumerate(BR):
        tl = 4 * math.sin(t * 1.4 + i) * 0.5
        if i == 3:
            tl = -47 * fall + 3 * hit
        brooms.append((V((bx, 0.86, W)), tl, 6 * math.sin(i * 2.1)))
    you = dict(root=root, yaw=0, lean=-2, roll=3 * hit, crouch=0.05 * hit, head=(-3, 14 * see, 8 * see + 4 * hit), look=(0.95 * math.sin(t * 5.2) * (1 - see) + 0.8 * see, 0), lid=0.10 + blink(t, (2.2,)), brow=(0.5, 0.0 - 0.3 * see), wide=0.5 * hit, mouth={"o": 0.55 * (1 - fall), "eek": fall * (1 - see), "grin": see}, helm=(0.0, 0))
    you["hands"] = {"R": (V((-0.30, 0.45, W + 1.05)), (-0.8, 0.3, -0.6), (0.1, -0.1, 1), None), "L": (K.mix(V((0.24, 0.52, W + 0.95)), V((0.62, 0.72, W + 1.00)), fall), (0.8, 0.2, -0.7), (0.3, -0.2, 1), None)}
    you["grip"] = {"R": "grip", "L": "relax" if fall < 0.5 else "open"}
    hen = dict(at=V((-0.27, 0.18, SILL)), yaw=0, hat=1, neck=0.35, turn=18 * math.sin(t * 5.2) + 60 * see, lid=0.08, angry=0.5 * (1 - see), nod=-4)
    cam = V((x, -2.55, 5.72))
    return dict(cam=(cam, V((x + 0.02 + 0.30 * (1 - pan) * 0, 0.8, 5.46)), 28, 5.0, V((x, 0.8, 5.5))), you=you, hen=hen, brooms=brooms, army=1, lights=DAY)


CAT = V((-2.0, -10.6, 0.05))


def lob(t):
    """The pumpkin that leaves the catapult."""
    u = t - (FIRE_AT + 0.11)
    p0 = CAT + V((0, 0.35 + 0.55, 0.62 + 2.55))
    return p0 + V((1.0 * u, 13.5 * u, 6.4 * u - 4.4 * u * u))


def s3(t, d):  # bad aim, good dinner
    c = CUTS_IN[3][0]
    if t < c:
        k = K.clamp((t - FIRE_AT) / 0.12)
        al = K.mix(9, -98, k * k * (3 - 2 * k)) + (7 * math.exp(-5 * (t - FIRE_AT - 0.12)) * math.sin((t - FIRE_AT) * 30) if t > FIRE_AT + 0.12 else 0)
        A = math.radians(al)
        bowl = CAT + V((0, 0.35, 0.62)) + V((0, -2.45 * math.cos(A) - 0.20 * math.sin(A) * -1, -2.45 * math.sin(A) + 0.20 * math.cos(A)))
        pk = [(bowl if t < FIRE_AT + 0.11 else lob(t), (0, 0, 0.4) if t < FIRE_AT + 0.11 else (t * 7, 0.4, 0))] + [(CAT + V((1.45 + 0.40 * i, -1.6 - 0.25 * (i % 2), 0.17)), (0, 0, i)) for i in range(3)] + [(CAT + V((1.62, -1.72, 0.47)), (0.1, 0, 2))]
        ar = ss(t, 0.05, 0.4) - 1.0 * ss(t, FIRE_AT - 0.14, FIRE_AT)
        cr = CAT + V((1.55, 0.55, 0))
        ha = ss(t, 0.9, 1.1)
        cap = dict(root=cr, yaw=66, lean=-2 + 8 * (1 - ar) * ss(t, 0.4, 0.6), head=(-6 - 10 * ha, 44, 0), look=(0.4, 0.2), lid=0.1, brow=(0.3, 0.7 - 1.2 * ha), mouth={"wow": 1 - ha, "grin": ha}, hands={"L": (K.mix(rel(cr, 66, 0.34, 0.45, 1.28), rel(cr, 66, 0.30, 0.10, 2.05), max(0, ar)), (0.8, 0.3, -0.4), (0, 0.2, 1) if ar > 0.4 else (0.2, 1, 0), None), "R": (rel(cr, 66, -0.30, 0.02, 0.98), (-0.9, 0.3, 0), (0.6, -0.6, -0.2), None)}, grip={"L": "open", "R": "relax"})
        k0 = CAT + V((-1.35, -1.2, 0))
        kn = [dict(root=k0, yaw=140, lean=6, head=(-12 * ss(t, 0.7, 1.0), -10, 0), look=(0, 0.6), brow=(0.7, 0), mouth={"wow": ss(t, 0.7, 0.9), "smile": 1 - ss(t, 0.7, 0.9)}, hands={s: (rel(k0, 140, q * 0.17, 0.20, 1.52), (q, 0.2, -0.6), (-q * 0.2, 0.2, 1), None) for s, q in SIDES}, grip={"L": "open", "R": "open"})]
        cam = K.mix(V((0.75, -14.6, 1.30)), V((0.45, -14.0, 1.55)), ss(t, 0, c))
        return dict(cam=(cam + shake(t, FIRE_AT + 0.1, 0.03), K.mix(V((-1.35, -8, 1.75)), V((-0.7, -4, 3.6)), ss(t, FIRE_AT, 1.35)), 21, 5.0, cr + V((0, 0, 1.5))), cap=cap, kn=kn, catapult=(CAT, 0, al), pumps=pk, lights={**DAY, "sdir": (0.6, -0.65, 0.6), "char": 10})
    xs = (-0.62, 0.55, -0.35, 0.28)
    tr = [(c, -0.1)] + [(q - 0.10, x) for q, x in zip(CATCH, xs, strict=True)] + [(3.36, 0.04)]
    x = K.keys(t, tr)
    v = (K.keys(t + 0.03, tr) - K.keys(t - 0.03, tr)) / 0.06
    root = V((x, 6.5, 0))
    q = max(bump(t, a + 0.05, 0.10) for a in CATCH)
    end = ss(t, 3.36, 3.5)
    bk = bump(t, BONK + 0.04, 0.12)
    n = sum(t >= a for a in CATCH)
    you = dict(root=root, yaw=0, roll=-3.0 * K.clamp(v, -3, 3), lean=-6, crouch=0.13 + 0.08 * q - 0.05 * end + 0.03 * bk, knees=0.4, head=(-24 + 22 * end, 0, -4 * end), look=(0.2 * math.sin(t * 9) * (1 - end), 0.7 * (1 - end)), lid=0.05 + 0.9 * bk, wide=0.6 * (1 - end), brow=(0.7, -0.3 + 0.2 * end), mouth={"wow": (1 - end), "grin": end * (1 - bk), "eek": bk}, helm=(0.0 + 0.5 * bk, 0))
    ph = root.x * 7.5
    you["feet"] = {s: (rel(root, 0, k * 0.16 + 0.05 * math.sin(ph), 0.02, 0.09 * max(0, math.sin(ph + (0 if k > 0 else math.pi))) * min(1, abs(v))), 6) for s, k in SIDES}
    pot = root + V((0, -0.44, 0.64 - 0.14 * end - 0.10 * q - (0.13 + 0.08 * q - 0.05 * end) * 0.6))
    you["hands"] = {s: (pot + V((k * 0.40, 0.04, 0.24)), (k, 0.4, -0.5), (-k * 0.4, -0.7, 0.1), None) for s, k in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    inpot = [V((0.12, 0.02, 0.44)), V((-0.14, 0.05, 0.45)), V((0.02, -0.14, 0.50)), V((0.03, 0.14, 0.54))]
    pumps = []
    for i, (a, px) in enumerate(zip(CATCH, xs, strict=True)):
        if t < a:
            pumps.append((V((px, 6.08, 1.32 + 6.2 * (a - t) + 4.0 * (a - t) ** 2)), (3 * t + i, t * 2, i)))
        else:
            pumps.append((pot + inpot[i], (0.3 * i, 0.4 * i, i * 1.3)))
    u = t - BONK
    hd = root + V((0, -0.02, 1.98 - 0.13))
    pumps.append((hd + (V((0, 0, 4.5 * -u + 0.10)) if u < 0 else V((1.0 * u, -0.5 * u, 0.10 + 2.0 * u - 6 * u * u))), (t * 3, t * 4, 0)))
    pumps += [(V((-1.75 + 0.36 * i, 7.9 + 0.2 * (i % 2), 0.18)), (0, 0, i * 1.7)) for i in range(3)] + [(V((-1.55, 7.98, 0.48)), (0, 0, 2)), (V((1.75, 7.7, 0.18)), (0, 0, 1)), (V((1.42, 7.9, 0.18)), (0, 0, 3))]
    hx = 1.05 + 0.18 * math.sin(t * 5)
    hen = dict(at=V((hx, 6.9, 0.0)), yaw=-30 + 40 * math.sin(t * 5), s=1.15, neck=0.7, nod=-22 * (1 - end), flap=0.5 * (0.5 + 0.5 * math.sin(t * 24)) * (1 - end), step=t * 22 * (1 - end), beak=0.5 + 0.5 * math.sin(t * 17), wow=1)
    cam = V((0.10 + 0.25 * x, 3.05, 1.35))
    return dict(cam=(cam + shake(t, BONK, 0.012), V((0.05 + 0.35 * x, 6.4, 1.42)), 22, 4.0, root + V((0, -0.3, 1.4))), you=you, hen=hen, cauldron=(pot, 0, 0), pumps=pumps, leaf=0, bar=V((0, G.DEEP + 0.25, 1.28)), lights=COURT, n=n)


RUN = ((0.46, 0.85), (-0.46, 0.85), (0.46, -0.75), (-0.46, -0.75))


def team(y, v, t, faces, oops=0.0):
    """The captain and three knights running with the trunk; y = the middle of it. They face +y."""
    out = []
    for i, (x, dy) in enumerate(RUN):
        p = V((x, y + dy, 0))
        P_ = dict(lean=11, head=(-4, (-1 if x > 0 else 1) * 55 * oops, 0), look=(0, 0.1), lid=0.06, wide=0.4 + 0.6 * oops, brow=(0.2 + 0.7 * oops, 0.9 - 1.6 * oops), mouth={"wow": (1 - oops) * (0.8 + 0.2 * math.sin(t * 22 + i)), "o": oops})
        walk(P_, p, 180, v * t + 0.37 * i, 0.62, lift=0.20, swing=0.9, bounce=0.05)
        s = "L" if x < 0 else "R"  # (facing +y, his left is -x)
        s = "R" if s == "L" else "L"
        zz = 0.98 + 0.03 * math.sin(v * t * 5 + i)
        P_["hands"] = {s: (V((x * 0.42, y + dy + 0.10, zz - 0.14)), None if False else ((1 if s == "L" else -1) * 0.8, 0.5, -0.3), (0, -1, -0.1), None)}
        P_["grip"] = {s: "open", ("L" if s == "R" else "R"): "grip"}
        out.append(P_)
    return out[0], out[1:], 0.98 + 0.03 * math.sin(v * t * 5)


def s4(t, d):  # do come in. And do go out
    c = CUTS_IN[4][0]
    if t < c:
        y = -14.2 + 6.6 * t
        cap, kn, z = team(y, 6.6, t, 0)
        cam = V((0.30, -1.05, 0.98)) + V((math.sin(t * 47), 0, math.sin(t * 61))) * 0.010 * ss(t, 0.3, c)
        return dict(cam=(cam, V((0.0, -9, 1.25)), 26, 5.0, V((0, y + 1.9, 1.1))), cap=cap, kn=kn, ram=(V((0, y, z)), 0), army=1, lights={**DAY, "char": 0, "fill": 90, "sdir": (-0.6, 0.35, 0.72)}, dust=(V((0, y - 2.2, 0.35)), 1.5, 0.9))
    u = t - c
    y = -1.2 + 6.9 * u
    cap, kn, z = team(y, 6.9, t, 0, ss(u, 0.35, 0.6))
    root = V((-2.05, 3.65, 0))
    bow = ss(u, 0.0, 0.3)
    wv = ss(u, 1.2, 1.4)
    you = dict(root=root, yaw=58, lean=20 * bow - 12 * wv, head=(-10, 16 * math.sin(u * 2), 0), look=(0.4, 0.1), lid=0.15 + 0.2 * bow, brow=(0.5, 0), mouth={"grin": 1}, helm=(0, 0))
    you["hands"] = {"R": (K.mix(rel(root, 58, -0.62, 0.42, 1.20), rel(root, 58, -0.40, 0.2, 1.75 + 0.05 * math.sin(t * 16)), wv), (-0.7, 0.3, -0.6), (-0.7, 0.4, 0.4) if wv < 0.5 else (-0.1, 0.1, 1), (0, 0, 1) if wv < 0.5 else None), "L": (rel(root, 58, 0.05, 0.20, 1.18), (0.9, 0.4, -0.2), (-1, 0.1, 0), None)}
    you["grip"] = {"R": "open", "L": "relax"}
    hy = 11.6
    hf = ss(u, 1.75, 1.95)
    hen = dict(at=V((1.35, hy, 0)), yaw=K.mix(40, 105, hf), s=1.3, neck=0.6, turn=0, flap=(0.55 + 0.45 * math.sin(t * 20)) * ss(u, 1.6, 1.7), beak=0.8 * abs(math.sin(t * 9)) * hf, lid=0.05)
    ty = K.keys(u, [(0, 3.2), (0.80, 4.1), (1.70, 11.2), (3, 12.2)])
    cam = V((3.05, K.mix(6.7, 7.3, ss(u, 0.6, 1.7)), 1.62))
    return dict(cam=(cam, V((K.mix(-1.15, -0.2, ss(u, 0.8, 1.7)), ty, 1.12)), K.mix(23, 24, ss(u, 0, 1.6)), 6.0, V((0.2, ty, 1.2))), you=you, cap=cap, kn=kn, hen=hen, ram=(V((0, y, z)), 0), leaf=82, bleaf=K.mix(84, 84, 0), lights={**COURT, "fill": 70}, dust=(V((0, y - 2.0, 0.3)), 1.1, 0.9))


def s5(t, d):  # general hen
    tb = V((0.0, 6.3, 0))
    root = tb + V((-0.20, 0.88, 0))
    sal = ss(t, 2.45, 2.7)
    pk = bump(t, 1.42, 0.16)
    mv = ss(t, 1.42, 1.62)
    wow = ss(t, 1.7, 1.9) * (1 - sal)
    tk = 1 - ss(t, 1.2, 1.35)
    you = dict(root=root, yaw=12 * (1 - sal), lean=13 * (1 - sal) - 3 * sal, push=0, crouch=0.04 * (1 - sal), head=(6 * (1 - sal) - 4 * sal, 14 * (1 - sal) + 4 * sal, 4 * tk * math.sin(t * 5)), look=(0.7 * (1 - sal) + 0.2 * sal, -0.45 * (1 - sal) - 0.1), lid=0.14 + blink(t, (0.8, 3.3)), wide=0.7 * wow, brow=(0.4 + 0.5 * wow, -0.1 + 0.6 * sal), mouth=talk(t, 0.9) if tk > 0.5 else {"o": wow, "smile": 0.3 * sal}, beard=1, helm=(0, 0))
    you["hands"] = {
        "R": (K.mix(tb + V((-0.48, 0.10, 0.90 + 0.22 * tk * (0.5 + 0.5 * math.sin(t * 6)))), rel(root, 0, -0.235, 0.20, 1.70), sal), (-0.9, 0.0, 0.0 + 0.1 * sal), (0.4, -0.6, 0.5) if sal < 0.5 else (0.75, 0.05, 0.62), (0, 0, 1) if sal < 0.5 else (0, -0.2, -1)),
        "L": (K.mix(tb + V((0.18, 0.34, 0.90)), rel(root, 0, 0.30, -0.02, 0.86), sal), (0.9, 0.4, -0.3), (0.0, -1, -0.1), None),
    }
    you["grip"] = {"R": "open", "L": "open" if sal < 0.5 else "relax"}
    hn = tb + V((0.36, -0.08, 0.845))
    hen = dict(at=hn, yaw=K.mix(-52, -8, sal), hat=2, neck=0.35 + 0.55 * sal, bow=52 * pk, nod=18 * pk - 10 * sal, turn=K.mix(-22 * tk, 6, sal), lid=0.10 + 0.32 * sal + blink(t, (0.5, 2.1)), angry=0.55 * sal, beak=0.0, lean=-6 * sal)
    p0 = [(-0.02, -0.02), (-0.16, -0.14), (0.02, -0.20), (0.12, -0.12), (-0.26, -0.05), (0.24, -0.24), (-0.10, -0.25), (0.05, -0.08)]
    pebs = []
    for i, (x, y) in enumerate(p0):
        x += 0.16 * mv * (i == 0) * -1
        pebs.append(tb + V((-0.05 + x, y, 0.858)))
    cam = K.mix(V((0.22, 4.28, 1.62)), V((0.14, 4.62, 1.42)), ss(t, 0, d))
    return dict(cam=(cam, tb + V((0.04, 0.42, 1.24)), 28, 3.0, root + V((0.15, -0.35, 1.35))), you=you, hen=hen, table=(tb, 0), map=(tb + V((-0.05, -0.05, 0.842)), 0.05), pebs=pebs, lantern=(tb + V((-0.66, -0.12, 0.838)), 1.0), leaf=0, bleaf=0, bar=V((0, G.DEEP + 0.25, 1.28)), lights=EVE, cheese=None)


DEAD = V((-0.15, -2.55, 0.10))
BX = V((0.0, -0.36, 0))


def shiver(t, i, a=1.0):
    return V((0.007 * math.sin(t * 57 + i * 2), 0, 0.004 * math.sin(t * 71 + i))) * a


def hugged(root, yaw, w=1.0):
    return {"R": (rel(root, yaw, 0.15, 0.235, 1.20), (-0.9, 0.2, -0.5), (0.9, 0.05, 0.3), (0, -1, 0)), "L": (rel(root, yaw, -0.13, 0.265, 1.11), (0.9, 0.2, -0.5), (-0.9, 0.05, 0.3), (0, -1, 0))}


def s6(t, d):  # it snows on them; soup comes down from heaven
    c = CUTS_IN[6][0]
    a = t < c
    zb = K.keys(t, [(c - 0.2, 4.9), (3.35, 1.62), (9, 1.62)])
    see = ss(t, 2.75, 2.95)
    warm = ss(t, 3.45, 3.7)
    out = []
    spots = ((V((0.52, -1.95, 0.10)), -18), (V((-0.72, -2.05, 0.10)), 26), (V((-0.10, -1.35, 0.10)), 4))
    if not a:
        spots = ((V((0.72, -1.25, 0.10)), -42), (V((-0.78, -1.30, 0.10)), 44), (V((-1.55, -1.10, 0.10)), 30))
    for i, (p, yaw) in enumerate(spots):
        s = 1 - see
        q = p + shiver(t, i, s)
        yw = yaw if a else K.mix(yaw, 130 if p.x > 0 else -130, 0.30 * see)
        P_ = dict(root=q, yaw=yw, lean=9 * s, shrug=0.05 * s, crouch=0.05 * s, knees=0.2, head=(10 * s - 16 * see, (20 if p.x > 0 else -20) * see, 0.7 * math.sin(t * 60 + i) * s), look=((0.4 if p.x > 0 else -0.4) * see, -0.3 * s + 0.5 * see), lid=0.32 * s + 0.04 + blink(t, (0.7 + 0.4 * i,)), wide=0.7 * see * (1 - warm), brow=(0.2 + 0.7 * see, -0.9 * s), mouth={"eek": s, "wow": see * (1 - warm), "grin": warm}, hands=hugged(q, yw), grip={"L": "open", "R": "open"})
        if see > 0 and i < 2:
            k = 1 if p.x > 0 else -1
            up = {("R" if k > 0 else "L"): BX + V((k * 0.20, -0.14, zb - 0.30)), ("L" if k > 0 else "R"): BX + V((k * 0.30, -0.42, zb - 0.42))}
            hg = P_["hands"]
            P_["hands"] = {sd: (K.mix(hg[sd][0], up[sd], see), hg[sd][1], hg[sd][2] if see < 0.5 else None, None) for sd in "LR"}
        out.append(P_)
    yr = V((0.0, 0.92, W))
    h1 = V((0, 0.02, W + 1.02))
    you = None
    if not a:
        k = math.sin(t * 9)
        you = dict(root=yr, yaw=0, lean=24, head=(20, 0, 5), look=(0, -0.7), lid=0.2, brow=(0.5, -0.2), mouth={"smile": 1}, beard=2, helm=(0, 0), hands={"R": (h1 + V((-0.03, 0.06, 0.05 * k)), (-0.8, 0.4, -0.4), (0, -1, 0), None), "L": (h1 + V((0.03, 0.20, -0.05 * k)), (0.8, 0.4, -0.4), (0, -1, 0), None)}, grip={"L": "grip", "R": "grip"})
    hen = None if a else dict(at=V((0.80, 0.18, G.TOP + 0.20)), yaw=-14, hat=2, neck=0.4, nod=24, bow=10, lid=0.15)
    bk = (V((0, BX.y, zb)), 0.04 * math.sin(t * 5))
    if a:
        cam, tgt, ln = K.mix(V((0.12, -5.1, 1.52)), V((0.06, -4.7, 1.46)), ss(t, 0, c)), V((-0.10, -1.7, 1.36)), 27
    else:
        cam, tgt, ln = V((0.35, -5.6, 1.15)), K.mix(V((0.0, -0.5, 3.35)), V((0.0, -0.9, 1.95)), ss(t, c + 0.15, 3.2)), 21
    return dict(cam=(cam, tgt, ln, 4.0, V((0, -1.5, 1.5)) if a else V((0, -0.7, zb))), you=you, hen=hen, cap=out[0], kn=out[1:], bucket=None if a else bk, rope=(h1 + V((0, -0.36 - 0.02, 0.0)), bk[0]) if not a else None, soup=1, fires=[(DEAD, 0.0)], smoke=(DEAD + V((0, 0, 0.45)), 0.26, 0.10) if a else (bk[0] + V((0, 0, 0.12)), 0.18, 0.12), snow=1, flakes=V((0, -2.2, 0)), lights=SNOW)


def s7(t, d):  # the bucket comes back... full of firewood
    root = V((-0.02, 1.02, W))
    up = ss(t, 0.0, 1.45)
    on = ss(t, 1.45, 1.70)
    joy = ss(t, 1.62, 1.85)
    z = K.mix(3.5, 5.42, up)
    at = V((0.0, K.mix(-0.34, 0.16, on), K.mix(z, SILL + 0.52, on)))
    w = t * 9 * (1 - on)
    s = math.sin(w)
    you = dict(root=root, yaw=0, lean=K.mix(4 - 7 * s * (1 - on), 12, joy), crouch=0.05, head=(12 - 6 * joy, 0, 6 * joy), look=(0, -0.5 + 0.35 * joy * ss(t, 2.3, 2.5)), lid=0.14 + blink(t, (0.7, 2.55)), wide=joy * (1 - ss(t, 2.2, 2.4)), brow=(0.4 + 0.5 * joy, -0.4 * (1 - joy) - 0.3 * joy), mouth={"worry": 0.5 * (1 - joy), "wow": joy * (1 - ss(t, 2.1, 2.3)), "smile": ss(t, 2.1, 2.3)}, beard=2, helm=(0, 0))
    r1, r2 = V((0.02, 0.48, W + 1.24 + 0.16 * s)), V((-0.02, 0.62, W + 1.14 - 0.16 * s))
    j1, j2 = at + V((-0.20, 0.06, -0.12)), rel(root, 0, 0.06, 0.21, 1.27)
    you["hands"] = {"R": (K.mix(r1, j1, joy), (-0.9, 0.2, -0.5), (0.3, -1, 0.2), None), "L": (K.mix(r2, j2, joy), (0.9, 0.2, -0.5), (0, -1, 0) if joy < 0.5 else (-0.9, -0.1, 0.35), None if joy < 0.5 else (0, 1, 0))}
    you["grip"] = {"R": "grip" if joy < 0.5 else "open", "L": "grip" if joy < 0.5 else "open"}
    hen = dict(at=V((0.80, 0.18, G.TOP + 0.20)), yaw=-20, hat=2, neck=0.4 + 0.3 * joy, turn=-46 * joy, nod=22 * joy, tilt=-8 * joy, lid=0.1 + blink(t, (1.2, 2.0)), beak=0.6 * bump(t, 2.35, 0.14))
    cam = K.mix(V((0.42, -1.95, 5.72)), V((0.30, -1.55, 5.62)), ss(t, 0.6, d))
    return dict(cam=(cam, V((0.16, 0.6, 5.36)), 27, 3.4, V((0, 0.35, 5.4))), you=you, hen=hen, bucket=(at, 0.05 * math.sin(t * 7) * (1 - on)), rope=(V((0.0, 0.5, W + 1.24)) if on < 0.5 else at + V((0, 0.02, 0.01)), at), wood=1, snow=1, flakes=V((0, -0.2, 3.4)), lights=SNOW)


CAMPF = V((-0.80, -2.5, 0.10))


def s8(t, d):  # nobody attacks
    g = []
    for i, (a, q) in enumerate(((205, 1.05), (320, 1.05), (262, 1.15), (150, 1.10))):
        p = CAMPF + V((q * math.cos(math.radians(a)), q * math.sin(math.radians(a)), 0))
        yaw = math.degrees(math.atan2(CAMPF.x - p.x, -(CAMPF.y - p.y)))
        sw = 5 * math.sin(t * 2.6)
        P_ = dict(root=p, yaw=yaw, crouch=0.66, knees=0.3, lean=10, roll=sw, head=(-4, 0, sw), look=(0, 0.0), lid=0.35, brow=(0.5, -0.2), mouth={"o": 0.5 + 0.4 * math.sin(t * 5 + i), "smile": 0.5}, feet={s: (rel(p, yaw, k * 0.17, 0.52, 0), -6) for s, k in SIDES})
        P_["hands"] = {s: (rel(p, yaw, k * 0.13, 0.42, 0.74), (k, 0.2, -0.4), (-k * 0.5, 0.7, 0), None) for s, k in SIDES}
        P_["grip"] = {"L": "open", "R": "open"}
        g.append(P_)
    root = V((0.0, 0.16, W + 0.02))
    you = dict(root=root, yaw=8, lean=2, crouch=0.0, knees=0.15, head=(4, -10, 4 * math.sin(t * 2.6)), look=(-0.2, -0.3), lid=0.3, brow=(0.4, -0.2), mouth={"smile": 1}, beard=2, helm=(0, 0), feet={s: (V((k * 0.13, -0.40 - 0.05 * math.sin(t * 2.6 + k), W + 0.24)), 14) for s, k in SIDES}, hands={s: (V((k * 0.30, 0.02, SILL + 0.16)), (k, 0.6, 0), (0, -0.6, -0.8), None) for s, k in SIDES}, grip={"L": "open", "R": "open"})
    hen = dict(at="head", yaw=20, sit=1, lid=1, tuck=0.8, nod=14, hat=0, bob=0.003 * math.sin(t * 2.2))
    cam = K.mix(V((1.5, -7.5, 1.7)), V((1.2, -6.9, 2.6)), ss(t, -0.6, d + 0.6))
    return dict(cam=(cam, V((-0.22, -0.6, 3.25)), 20, 2.8, V((-0.3, -1.2, 2.8))), you=you, hen=hen, cap=g[0], kn=g[1:], fires=[(DEAD + V((0, 0, -50)), 0), (CAMPF, 1.5)], lantern=(V((0.33, 0.02, SILL + 0.06)), 4.0), smoke=(CAMPF + V((0, 0, 1.4)), 0.32, 0.06), snow=1, flakes=V((0, -4.0, 0)), slowsnow=1, lights=NIGHT, army=2)


def s9(t, d):  # they come in... with spoons
    op = ss(t, 0.25, 1.15)
    a = 84 * op
    mch = max(0, t - 1.15)
    yy = 4.3 * (1 - math.exp(-((1.5 * mch + 0.45 * mch * mch) / 4.3)))
    root = V((-1.62, K.mix(2.95, 3.9, op), 0))
    hello = ss(t, 1.35, 1.6)
    you = dict(root=root, yaw=K.mix(150, 330, 0) if False else K.mix(28, 100, hello), lean=-6 * (1 - op) + 2, head=(-3, 26 * hello, 0), look=(0.5 * hello, 0), lid=0.12 + blink(t, (0.9, 2.6)), brow=(0.7, -0.1), mouth={"grin": 1}, beard=2, helm=(0, 0))
    you["hands"] = {"L": (leafpoint(-1, a, 1.02, 1.25) + V((0.0, 0.04, 0)), (0.7, 0.4, -0.5), (0.2, -0.9, 0.3), None), "R": (rel(root, you["yaw"], -0.40, 0.22, 1.50 + 0.10 * hello), (-0.9, 0.2, -0.5), (0, -0.2, 1), None)}
    you["grip"] = {"L": "open", "R": "grip"}
    lad = (you["hands"]["R"][0] + V((0, -0.03, 0.0)), (0, 0.14 * math.sin(t * 6), math.radians(100)))
    men, spoons = [], []
    for i, (x, dy) in enumerate(((0.10, 0.0), (0.62, -0.95), (-0.45, -1.05), (0.15, -1.95))):
        p = V((x, -0.7 + dy + yy, 0.0))
        up = ss(t, 1.45 + 0.08 * i, 1.65 + 0.08 * i)
        P_ = dict(lean=2, head=(-4, 0, 3 * math.sin(t * 6 + i)), look=(0.1 * math.sin(t * 3 + i), 0.05), lid=0.1 + blink(t, (0.5 + 0.7 * i,)), wide=0.4 * up, brow=(0.3 + 0.5 * up, 0.7 * (1 - up) - 0.2), mouth={"grin": up, "smile": 0.0, "rest": 1 - up} if i else {"laugh": up})
        walk(P_, p, 180, yy + 0.31 * i, 0.36, lift=0.12, swing=0.6)
        wv = 0.05 * math.sin(t * 11 + i)
        h = K.mix(rel(p, 180, -0.24, 0.26, 1.02), rel(p, 180, -0.30, 0.16, 1.70 + wv), up)
        P_["hands"] = {"R": (h, (-0.8, 0.2, -0.6), (0.05, 0.1, 1), None)}
        P_["grip"] = {"R": "grip"}
        P_["swing"] = {"L": P_["swing"]["L"]}
        spoons.append((h + V((0, -0.02, -0.12 + 0.06)), V((0.12 * math.sin(t * 11 + i), 0.05, 1))))
        men.append(P_)
    tb = V((0.55, 6.95, 0))
    hs = ss(t, 2.45, 2.6)
    hen = dict(at=tb + V((-0.08, 0.0, 0.838)), yaw=K.mix(172, 34, hs), hat=2, neck=0.7, lid=0.1 + 0.3 * hs + blink(t, (1.9,)), turn=-12 * hs, angry=0.3 * hs, step=0)
    cam = K.mix(V((0.10, 8.9, 1.62)), V((0.04, 8.35, 1.55)), ss(t, 0, d))
    return dict(cam=(cam, V((0.03, 2.4, 1.38)), 25, 5.0, K.mix(V((0, 2.6, 1.4)), V((0.1, 1.6 + 0.9, 1.5)), ss(t, 1.2, 2.2))), you=you, cap=men[0], kn=men[1:], hen=hen, spoons=spoons, ladle=lad, leaf=a, cauldron=(V((-0.80, 6.05, 0.0)), 0, 1), trivet=V((-0.80, 6.05, -0.36)), smoke=(V((-0.80, 6.05, 0.85)), 0.24, 0.07), table=(tb + V((0.35, 0, 0)), 0), army=3, lights={**COURT, "sdir": (-0.45, -0.72, 0.72), "sun": 4.4, "fill": 60, "warm": 60, "char": 6}, dust=(V((0, 1.4, 1.0)), 1.5, 0.30 * op))  # fmt: skip


def s10(t, d):  # something on the horizon
    c1, c2 = CUTS_IN[10]
    hx = 0.02
    if t < c1:
        low = ss(t, 0.62, 0.78)
        hen = dict(at=V((hx, 0.16, SILL)), yaw=-6, hat=2, neck=0.6, bow=6 * (1 - low), turn=-4, lid=0.05, wow=low, beak=0.8 * low, tilt=6 * (1 - low))
        spy = (V((hx + 0.055, K.mix(-0.055, -0.02, low), K.mix(SILL + 0.505, SILL + 0.27, low))), (K.mix(-0.02, 0.55, low), 0, -0.06))
        cam = K.mix(V((0.42, -1.05, 5.22)), V((0.30, -0.86, 5.18)), ss(t, 0, c1))
        return dict(cam=(cam, V((0.03, 0.2, 5.12)), 34, 3.2, V((hx, 0.0, SILL + 0.48))), hen=hen, spy=spy, lights={**DUSK, "char": 7}, army=0)
    if t < c2:
        u = t - c1
        hen = dict(at=V((0.16, 0.16, SILL)), yaw=0, hat=2, neck=0.8, turn=26 * math.sin(u * 4), lid=0.05)
        return dict(cam=(K.mix(V((0.16, 2.05, 5.75)), V((0.10, 1.35, 5.95)), ss(t, c1, c2)), V((0.2, -30, 3.2)), 25, 7.0, V((0, -34, 4))), hen=hen, army=4, lights={**DUSK, "torch": 1})
    root = V((-0.20, 0.86, W))
    cr = V((0.36, 1.22, W + 0.06))
    ask = ss(t, 3.35, 3.6)
    sp = ss(t, 3.75, 4.0)
    dn = ss(t, 2.60, 2.85) * (1 - sp)
    you = dict(root=root, yaw=-2, lean=3, head=(0 + 5 * dn, 4 * math.sin(t * 2) * (1 - sp), 6 * sp), look=(0, -0.05), lid=0.08 + blink(t, (3.1, 4.7)), wide=0.6 * (1 - sp), brow=(0.7, -0.6 + 0.6 * sp), mouth={"worry": 1 - sp, "grin": sp}, beard=2, helm=(0, 0))
    hR = K.mix(rel(root, 0, -0.27, 0.34, 1.32), rel(root, 0, -0.18, 0.38, 1.40 + 0.02 * math.sin(t * 9)), sp)
    you["hands"] = {"R": (hR, (-0.9, 0.2, -0.5), (0.0, -0.1, 1), None), "L": (K.mix(rel(root, 0, 0.24, 0.30, 1.15), rel(root, 0, 0.22, 0.44, 1.10 - 0.05 * math.sin(t * 12) * dn), dn), (0.9, 0.2, -0.3), (0.1, -0.5, -1) if dn > 0.4 else (-0.3, -0.8, 0.2), None)}
    you["grip"] = {"R": "grip", "L": "point" if dn > 0.4 else "relax"}
    lad = (hR + V((0, -0.02, 0.0)), (0.05, -0.34 * sp + 0.10 * math.sin(t * 5), 0.2))
    ch = K.mix(rel(cr, 0, -0.22, 0.32, 1.02), rel(cr, 0, -0.10, 0.36, 1.36), sp)
    cap = dict(root=cr, yaw=-6, lean=2, head=(0, -26 * (1 - sp) + 0 * sp, -5 * sp), look=(-0.5 * (1 - sp), 0), lid=0.1 + blink(t, (2.9, 4.4)), wide=0.5 * (1 - sp), brow=(0.7, -0.7 + 0.7 * sp), mouth={"worry": 1 - sp, "grin": sp}, hands={"R": (ch, (-0.9, 0.2, -0.5), (0, -0.1, 1), None), "L": (rel(cr, 0, 0.25, 0.28, 1.0), (0.9, 0.2, -0.3), (-0.3, -0.8, 0.2), None)}, grip={"R": "grip", "L": "relax"})
    hen = dict(at=V((0.21, 0.13, SILL)), yaw=0, hat=2, neck=0.40 + 0.3 * sp, turn=40 * math.sin(t * 3.4) * (1 - ask), lid=0.08 + 0.3 * ask + blink(t, (4.2,)), angry=0.5 * ask, beak=0.8 * bump(t, 4.95, 0.13), tilt=0)
    cam = K.mix(V((0.18, -2.25, 5.98)), V((0.10, -1.75, 5.86)), ss(t, c2, d))
    return dict(cam=(cam, V((0.05, 0.9, 5.36)), 28, 3.4, root + V((0.2, -0.2, 1.55))), you=you, cap=cap, hen=hen, ladle=lad, spoons=[(ch + V((0, -0.02, -0.06)), V((0.05, 0, 1)))], lights={**DUSK, "torch": 1, "char": 12}, army=4)


FN = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]


def animate(r, who, cam, only=None):
    B = K.Bake()
    you, cap, kns, hen = who["you"], who["cap"], who["kn"], r["hen"]
    cuts = set()
    vis = lambda o, f, on: B.put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
    away = dict(root=FAR, yaw=0)
    zup = V((0, 0, 1))
    r["rope"].rotation_mode = "QUATERNION"
    for o in r["spoons"]:
        o.rotation_mode = "QUATERNION"
    for i, (a, n) in enumerate(SHOTS):
        cuts.add(a + n)
        for q in CUTS_IN.get(i, ()):
            cuts.add(a + math.ceil(q * FPS - 1e-6))
        if only and i not in only:
            continue
        for j in range(n):
            f, t = a + j + 1, j / FPS
            s = FN[i](t, n / FPS)
            loc, tgt, lens, fstop, foc = s["cam"]
            ST.aim(B, cam, f, loc, tgt, lens, fstop, foc, 0.004, FPS)
            st = s.get("you") or away
            you.pose(B, f, {**st})
            you.extras(B, f, st)
            st = s.get("cap") or away
            cap.pose(B, f, {**st})
            cap.extras(B, f, st)
            ks = s.get("kn") or ()
            for q, p in enumerate(kns):
                st = ks[q] if q < len(ks) else away
                p.pose(B, f, {**st})
                p.extras(B, f, st)
            h = s.get("hen")
            if h and h["at"] == "head":
                h = {**h, "at": you.headpos + V((0, 0.02, 0.50 * 0.205 + 1.05 * 0.205))}
            hen.pose(B, f, h)
            # doors
            for nm in ("leaf", "bleaf"):
                an = s.get(nm, 0 if nm == "leaf" else 0)
                for e, k in r[nm]:
                    B.put(e, "rotation_euler", f, (0, 0, -k * math.radians(an)))
            B.put(r["bar"], "location", f, s.get("bar") or FAR)
            # things with (place, turn)
            for nm in ("table", "cheese", "map", "lantern", "bucket", "ram"):
                q = s.get(nm)
                B.put(r[nm], "location", f, q[0] if q else FAR)
                rz = (0, q[1], 0) if nm == "bucket" and q else (0, 0, q[1]) if q and nm != "lantern" else Z3
                B.put(r[nm], "rotation_euler", f, rz)
            q = s.get("lantern")
            B.put(r["lanL"].data, "energy", f, (9 + 0.8 * math.sin(t * 23)) * q[1] if q else 0)
            q = s.get("cauldron")
            B.put(r["cauldron"], "location", f, q[0] if q else FAR)
            vis(r["soup"], f, bool(q and q[2]))
            tv = s.get("trivet")
            B.put(r["trivet"], "location", f, tv if tv else FAR)
            vis(r["busoup"], f, bool(s.get("soup")))
            for o in (*r["wood"].children, *[c for e in r["wood"].children for c in e.children]):
                if o.type != "EMPTY":
                    vis(o, f, bool(s.get("wood")))
            q = s.get("rope")
            if q:
                v = V(q[1]) - V(q[0])
                B.put(r["rope"], "location", f, q[0])
                B.put(r["rope"], "scale", f, (1, 1, max(0.01, v.length)))
                B.put(r["rope"], "rotation_quaternion", f, zup.rotation_difference(v if v.length > 0.001 else zup))
            else:
                B.put(r["rope"], "location", f, FAR)
                B.put(r["rope"], "scale", f, (1, 1, 1))
                B.put(r["rope"], "rotation_quaternion", f, (1, 0, 0, 0))
            for nm in ("ladle", "spy"):
                q = s.get(nm)
                B.put(r[nm], "location", f, q[0] if q else FAR)
                B.put(r[nm], "rotation_euler", f, q[1] if q else Z3)
            sp = s.get("spoons") or ()
            for q, o in enumerate(r["spoons"]):
                B.put(o, "location", f, sp[q][0] if q < len(sp) else FAR)
                B.put(o, "rotation_quaternion", f, zup.rotation_difference(sp[q][1]) if q < len(sp) else (1, 0, 0, 0))
            q = s.get("catapult")
            B.put(r["catapult"], "location", f, q[0] if q else CAT if i in (0, 2, 4) else FAR)
            B.put(r["carm"], "rotation_euler", f, (math.radians(q[2] if q else 9), 0, 0))
            pk = s.get("pumps") or ()
            for q, (o, _s) in enumerate(r["pumps"]):
                B.put(o, "location", f, pk[q][0] if q < len(pk) else FAR)
                B.put(o, "rotation_euler", f, pk[q][1] if q < len(pk) else Z3)
            bq = s.get("brooms")
            for q, (o, _h) in enumerate(r["broom"]):
                B.put(o, "location", f, bq[q][0] if bq else FAR)
                B.put(o, "rotation_euler", f, (0, math.radians(bq[q][1]), math.radians(bq[q][2])) if bq else Z3)
            pb = s.get("pebs")
            for q, o in enumerate(r["peb"]):
                B.put(o, "location", f, pb[q] if pb else FAR)
            # fires
            fq = s.get("fires") or ()
            for q, fi in enumerate(r["fires"]):
                at, pw = fq[q] if q < len(fq) else (FAR, 0)
                B.put(fi["root"], "location", f, at)
                B.put(fi["light"].data, "energy", f, fi["energy"] * pw * (1 + 0.12 * math.sin(t * 19) + 0.08 * math.sin(t * 31 + q)))
                for w, o in enumerate(fi["flames"]):
                    z = pw * (1 + 0.18 * math.sin(t * 17 + w * 2) + 0.10 * math.sin(t * 29 + w))
                    B.put(o, "scale", f, (max(0.001, pw * (1 - 0.08 * math.sin(t * 17 + w * 2))),) * 2 + (max(0.001, z),))
                    B.put(o, "rotation_euler", f, (0.10 * math.sin(t * 11 + w), 0.10 * math.cos(t * 13 + w * 1.3), t * 2 + w))
            # army: 0 nobody, 1 rows, 2 asleep (tents only), 3 waiting at the gate, 4 the other army
            am = s.get("army", 0)
            for q, e in enumerate(r["army"]):
                on = am == 1
                B.put(e, "location", f, V((0.03 * math.sin(t * 1.7 + q), 0, 0.025 * abs(math.sin(t * 5 + q * 1.3)))) if on else FAR)
            for q, e in enumerate(r["army2"]):
                B.put(e, "location", f, V((0, 0.25 * t, 0.03 * abs(math.sin(t * 6 + q * 1.1)))) if am == 4 else FAR)
            B.put(r["torch"], "location", f, V((0, 0.25 * t, 0.02 * math.sin(t * 9))) if am == 4 else FAR)
            for q, (e, _fl) in enumerate(r["flags"]):
                B.put(e, "rotation_euler", f, (0, 0.10 * math.sin(t * 2.1 + q), 0.35 * math.sin(t * 1.6 + q * 1.7) + 0.3))
            # snow
            sn = bool(s.get("snow"))
            for o in (r["snowf"], *r["snowc"]):
                vis(o, f, sn)
            vis(r["road"], f, not sn)
            c0, sl = s.get("flakes"), 0.45 if s.get("slowsnow") else 1.0
            for o, x, y, z, v in r["flakes"]:
                if c0 is None:
                    B.put(o, "location", f, FAR)
                else:
                    zz = (4.6 * z - v * sl * (a / FPS + t) * 0.9) % 4.6
                    B.put(o, "location", f, c0 + V((-2.8 + 5.6 * x + 0.12 * math.sin(2 * t + y * 9), -2.6 + 4.6 * y, zz)))
            BL.cloud(B, r["puffs"], f, t, s.get("dust"), FAR)
            BL.cloud(B, r["puffs2"], f, t, s.get("smoke"), FAR)
            # light
            L = s["lights"]
            B.put(r["sun"].data, "energy", f, L["sun"])
            B.put(r["sun"].data, "color", f, L.get("scol", (1, 1, 1)))
            B.put(r["sun"], "rotation_euler", f, V(L["sdir"]).to_track_quat("Z", "Y").to_euler())
            B.put(r["world"], f'nodes["{r["bg"]}"].inputs[1].default_value', f, L["sky"])
            B.put(r["world"], f'nodes["tint"].inputs[{r["tint"]}].default_value', f, (*L["tint"], 1))
            B.put(r["warm"].data, "energy", f, L.get("warm", 0))
            for o in (r["stars"], r["moon"]):
                vis(o, f, bool(L.get("stars")))
            c = (V(loc) - V(foc)).normalized()
            sd = V((-c.y, c.x, 0))
            for nm, dq, pw in (("char", c * 1.3 + sd * -0.8 + V((0, 0, 0.7)), L.get("char", 5)), ("fill", c * 2.6 + sd * 1.8 + V((0, 0, 1.2)), L.get("fill", 0))):
                B.put(r[nm], "location", f, V(foc) + dq)
                B.put(r[nm], "rotation_euler", f, dq.to_track_quat("Z", "Y").to_euler())
                B.put(r[nm].data, "energy", f, pw)
    B.write(cuts)
