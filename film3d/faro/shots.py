"""The eight beats of "100 días solo en un faro", frame by frame."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from film3d.bunker.shots import pose_mouse, rel, shake
from film3d.escondite.shots import blink
from film3d.faro import tower as W
from film3d.isla.island import sea_height
from film3d.lib import kit as K
from film3d.lib import studio as ST

V, ss, FAR, G, LAMP, BD, WIN = K.V, K.ss, W.FAR, W.G, W.LAMP, W.B, W.WIN
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.50, 1.05, 0.95, 1.10, 1.05, 1.40, 1.35, 1.95]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {0: (1.70,), 1: (2.10,), 3: (1.85,), 4: (0.95, 1.95), 6: (1.45,)}
SIDES = (("L", 1), ("R", -1))
DECK = V((0, 0, G))
YP = V((0, -1.72, G))  # where you lean on the rail

CB, YB = V((1.62, -1.42, G + 1.95)), V((-0.80, -1.74, G))  # over your shoulder, along the rail


def out(dist, z, az=-147):
    a = math.radians(az)
    return V((CB.x + dist * math.cos(a), CB.y + dist * math.sin(a), z))


NIGHT = dict(hor="#24508f", zen="#071030", sky=0.55, cloud="#3a4f86", key=1500, keyc="#9fc0ff", keyd=(-0.6, -0.8, 0.7), stars=1, sun=0.0, sunc="#bcd0ff", sund=(-0.5, -0.6, 0.7))
STORM = dict(NIGHT, hor="#3a5a78", zen="#0d1626", sky=0.60, cloud="#2a3550", stars=0)
DUSK = dict(hor="#ff9a5a", zen="#5a4aa8", sky=0.85, cloud="#ff9f8a", key=700, keyc="#ffd0b0", keyd=(0.7, -0.8, 0.5), stars=0, sun=2.6, sunc="#ffb070", sund=(-0.75, -0.55, 0.30))
DAWN = dict(hor="#ffb98f", zen="#4f8fd8", sky=0.95, cloud="#ffd0c0", key=700, keyc="#ffe8d0", keyd=(-0.6, -0.8, 0.6), stars=0, sun=3.0, sunc="#ffd09a", sund=(-0.6, -0.75, 0.42))


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


def onoff(t, ts, w=0.26):
    """1 while any of the flashes that start at ts lasts."""
    return max((ss(t, a, a + 0.05) * (1 - ss(t, a + w, a + w + 0.08)) for a in ts), default=0.0)


def rail(root, yaw, k, z=1.0, x=0.34, y=0.50):
    return (rel(root, yaw, k * x, y, z), (k * 0.8, 0.5, -0.3), (0, -1, -0.1), (0, 0, -1))


def level(x, y, t, amp):
    return float(sea_height(np.array(float(x)), np.array(float(y)), t, amp))


def spray(p, n, v, sp, size, a, b, life=1.1):
    return (tuple(p), v, sp, n, size, a, b, life)


ANSW = (0.42, 0.82, 1.22)


def s0(t, d):  # the signal... and somebody answers it
    c = CUTS_IN[0][0]
    if t < c:
        root = YP + V((0.0, 0.0, 0))
        sw = math.sin(t * 5.2)
        fl = 0.35 + 0.65 * (0.5 + 0.5 * math.cos(t * 9.5))
        you = dict(root=root, yaw=0, lean=8 + 2 * sw, crouch=0.05, roll=-4 * sw, head=(-4, 5 * sw, 4), look=(0, 0.1), lid=0.05, wide=0.7, brow=(1, -0.1), mouth={"yell": 1, "laugh": 0.0})
        hl = root + V((0.42 + 0.10 * sw, -0.42, 1.86 + 0.05 * math.cos(t * 5)))
        you["hands"] = {"L": (hl, (0.8, 0.5, -0.3), (0, -0.3, 1), (0, -1, 0)), "R": rail(root, 0, -1)}
        you["grip"] = {"L": "grip", "R": "grip"}
        cam = K.mix(V((-0.5, -5.2, G + 0.85)), V((-0.15, -3.9, G + 1.35)), ss(t, 0, c))
        ms = dict(on="you", yaw=0, head=(0, 12 * sw), arms=(-2.4, -2.4), hat=True)
        sp = [spray((-3.2 + 1.3 * i, -2.9, G - 1.6), 150, (1.2, 0.4, 5.6), (2.0, 1.0, 1.8), 0.015, 0.15 + 0.06 * i, 0.75 + 0.06 * i) for i in range(5)]
        return dict(cam=(cam + shake(t, 0.25, 0.06), DECK + V((0.06, -1.5, 1.62)), 31, 3.6, root + V((0, 0, 1.6))), you=you, mouse=ms, lantern=(hl, 14 * math.cos(t * 5.2), 30 * fl, 26 * fl), beam=(-50 + 52 * t, 1.0), amp=2.3, springs=sp, rain=(0, -2), light=STORM, lamps=dict(big=120, char=7))
    u = t - c
    root = YB
    a = onoff(u, ANSW, 0.24)
    ah = ss(u, 0.45, 0.62)
    you = dict(root=root, yaw=-56, lean=9 - 14 * bump(u, 0.62, 0.3), crouch=0.05, head=(-3, 4 + 16 * ah, 0), look=(0, 0), wide=1, lid=0.03, brow=(1, -0.4), mouth={"wow": 1})
    hl = rel(root, -56, 0.36, 0.44, 1.32)
    you["hands"] = {"L": (hl, (0.8, 0.5, -0.4), (0, -0.4, 1), None), "R": (rel(root, -56, -0.30, 0.30, 1.05 + 0.75 * ah), None)}
    you["grip"] = {"L": "grip", "R": "open"}
    cam = CB + V((-0.12, 0.0, 0)) * ss(u, 0, d - c)
    return dict(cam=(cam, out(10, G + 0.45, -159), 26, 5.6, root + V((0, 0, 1.55))), you=you, mouse=dict(on="you", yaw=-56, head=(0, 0), arms=(-0.4 - 2 * ah, -0.4 - 2 * ah), hat=True), lantern=(hl, 4 * math.cos(t * 5.2), 7, 6), answer=(out(46, 1.7), 0.8, 34 * a, 5200 * a), amp=1.3, rain=(-3, -4), light=STORM, lamps=dict(big=70, char=6))


def s1(t, d):  # a wave as high as the tower
    c = CUTS_IN[1][0]
    if t < c:
        xw = -17.0 + 11.8 * t
        h = 15.5
        root = V((-0.45, -1.68, G))
        ah = ss(t, 0.15, 0.4)
        you = dict(root=root, yaw=-50, lean=-6 * ah, crouch=0.06, head=(8, 0, 0), wide=1, lid=0.02, brow=(1, -0.6), mouth={"eek": 1})
        you["hands"] = {s: (rel(root, -50, k * 0.30, 0.25, 1.75), (k, 0.3, -0.4), (0, -0.3, 1), None) for s, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
        cam = K.mix(V((5.5, -27.0, 6.6)), V((3.6, -23.0, 7.4)), ss(t, 0, c))
        hit = 1.20
        sp = [spray((-2.0, -2.2 + 0.9 * i, 4 + 2.0 * i), 260, (5.0, -2.0, 7.5), (3.6, 3.0, 4.0), 0.16, hit, hit + 0.55, 1.2) for i in range(5)]
        return dict(cam=(cam + shake(t, hit, 0.35), K.mix(V((-1.6, 0, 7.4)), V((-0.4, 0, 8.4)), ss(t, 0, c)), 25, 16, V((0, 0, 9))), you=you, mouse=dict(on="you", yaw=-50, head=(0, 0), arms=(-2.4, -2.4), hat=True), beam=(200 + 40 * t, 1.0), wave=(xw, h), amp=1.8, springs=sp, light=dict(STORM, key=16000, keya=(9, -22, 20), keyt=(-3, 0, 7), hor="#5f8fa8", zen="#1c3048"), lamps=dict(big=900))
    u = t - c
    root = YP
    sp_ = ss(u, 0.40, 0.55) * (1 - ss(u, 0.85, 1.0))
    you = dict(root=root, yaw=0, lean=10, crouch=0.14, roll=3 * math.sin(u * 22) * (1 - ss(u, 0, 0.4)), head=(2 - 8 * sp_, 0, 7), look=(0.2, 0.4 * ss(u, 0.95, 1.1)), lid=(0.35 + 0.65 * bump(u, 0.12, 0.2), 0.12), wide=0.2, brow=(-0.2, 0.5), mouth={"puff": 1 - ss(u, 0.35, 0.42), "o": sp_, "worry": ss(u, 0.9, 1.05)})
    you["hands"] = {s: rail(root, 0, k, 1.02) for s, k in SIDES}
    you["grip"] = {"L": "grip", "R": "grip"}
    mo = root + V((0, -0.62, 1.52))
    sp = [spray(mo, 150, (0.5, -1.5, 0.9), (0.30, 0.4, 0.35), 0.010, 0.42, 0.85, 0.8)] + [spray(root + V((k * 0.34, -0.25, 1.86)), 16, (0, 0, 0), (0.12, 0.12, 0.05), 0.008, -0.6, 2, 0.7) for k in (-1, 1)] + [spray(DECK + V((0.7 * i, -2.35, -0.05)), 34, (0, -0.2, 0), (0.25, 0.1, 0.05), 0.011, -0.6, 2, 1.0) for i in range(-3, 4)]
    cam = K.mix(V((0.42, -4.15, G + 1.62)), V((0.30, -3.65, G + 1.62)), ss(u, 0, d - c))
    ms = dict(on="you", yaw=0, head=(8, 24 * math.sin(u * 26) * ss(u, 0.75, 0.85)), arms=(-0.4, -0.4), hat=True)
    return dict(cam=(cam, root + V((0, 0, 1.62)), 34, 3.0, root + V((0, -0.2, 1.55))), you=you, mouse=ms, star=1, beam=(40 + 40 * u, 0.8), amp=1.8, springs=sp, light=STORM, lamps=dict(big=110, char=9))


BITE = 1.42


def s2(t, d):  # dinner with a view
    root = V((0.10, -1.55, G))
    yaw = 8
    g = ss(t, 0.45, 1.05)
    sn = ss(t, BITE, BITE + 0.10)
    n = ss(t, BITE + 0.42, BITE + 0.62)
    you = dict(root=root, yaw=yaw, lean=2 + 9 * bump(t, BITE + 0.12, 0.35), crouch=0.05, head=(-3 + 9 * bump(t, BITE + 0.12, 0.35), 34 * n, 0), look=(0.8 * n, 0.3 * n), lid=0.05 + 0.80 * g * (1 - n) * (1 - ss(t, BITE + 0.3, BITE + 0.4)) + blink(t, (0.3,)), wide=n, brow=(0.5 + 0.5 * n, 0.2 - 0.9 * n), mouth={"smile": 1 - g, "wow": g * (1 - sn), "puff": 0.6 * sn * (1 - n), "worry": n})
    hp = rel(root, yaw, 0, 0.40, 1.20 + 0.32 * g * (1 - n))
    you["hands"] = {s: (hp + V((k * 0.21, 0.02, -0.03)), (k, 0.4, -0.5), (-k * 0.6, -0.6, 0.2), None) for s, k in SIDES}
    you["grip"] = {"L": "relax", "R": "relax"}
    # the thief: in from the left of the picture, out to the right
    P = [(-9.0, -5.0, 5.2), (-0.28, -2.10, 1.66), (7.0, -4.5, 5.4)]
    x = t - BITE
    k = K.clamp(abs(x) / 0.95)
    q = V(P[1]).lerp(V(P[0] if x < 0 else P[2]), k**1.5) + V((0, 0, 0))
    q = q + DECK
    fl = math.sin(t * 21)
    gul = (q, 78 + 14 * (x > 0) * k, -14 + 30 * ss(x, -0.4, 0.4), -18 * math.copysign(1, x) * min(1, k * 2), 0.55 * fl, 0.7 if x < 0.02 else 0.12)
    sand = (hp, (0, 0, math.radians(yaw))) if x < 0.03 else (q + V((0.45, -0.03, 0.03)), (0.3, 0.2 * fl, 1.2))
    cam = K.mix(V((-1.35, -4.75, G + 1.72)), V((-1.05, -4.25, G + 1.72)), ss(t, 0, d))
    ms = dict(at=V((0.86, -2.24, G + 1.02)), yaw=-20 + 60 * n, head=(-10 * n, 0), arms=(-0.4 - 1.9 * n, -0.4 - 1.9 * n), hat=True)
    return dict(cam=(cam, K.mix(V((0.10, -1.5, G + 1.60)), V((0.30, -1.5, G + 1.70)), n), 38, 3.6, root + V((0, -0.2, 1.5))), you=you, mouse=ms, gull=gul, sandwich=sand, beard=1, amp=0.7, light=DUSK, lamps=dict(big=20, char=4))


SIG = (0.35, 0.80, 1.25)
ANS3 = (0.45, 0.88, 1.31)


def s3(t, d):  # three flashes; three flashes back
    c = CUTS_IN[3][0]
    if t < c:
        root = YP + V((-0.1, 0, 0))
        a = onoff(t, SIG, 0.24)
        up = 0.16 * a
        you = dict(root=root, yaw=0, lean=6, crouch=0.06 - 0.05 * a, head=(-6, 0, 5 * math.sin(t * 7)), look=(0, 0.1), lid=0.05 + blink(t, (1.72,)), wide=0.4 + 0.4 * a, brow=(0.8, 0), mouth={"grin": 1 - 0.7 * a, "laugh": 0.7 * a})
        hl = root + V((0.36, -0.44, 1.66 + up))
        you["hands"] = {"L": (hl, (0.8, 0.5, -0.3), (0, -0.3, 1), (0, -1, 0)), "R": (K.mix(root + V((-0.30, -0.42, 1.30)), hl + V((-0.24, -0.06, -0.22)), 1 - a), (-0.8, 0.4, -0.4), (0.6, -0.5, 0.5), None)}
        you["grip"] = {"L": "grip", "R": "open"}
        cam = K.mix(V((0.4, -4.5, G + 1.5)), V((0.15, -3.8, G + 1.62)), ss(t, 0, c))
        ms = dict(at=V((-0.82, -2.26, G + 1.02)), yaw=12, head=(-8, 20), arms=(-0.4 - 2 * a, -0.4 - 2 * a), hat=True, bob=0.05 * a)
        return dict(cam=(cam, root + V((-0.10, 0, 1.55)), 32, 3.0, root + V((0, -0.2, 1.55))), you=you, mouse=ms, lantern=(hl, 5 * math.sin(t * 6), 1.0 + 40 * a, 34 * a), beard=1, amp=0.45, light=NIGHT, lamps=dict(big=16, char=6))
    u = t - c
    a = onoff(u, ANS3, 0.24)
    root = YB
    lk = ss(u, 1.60, 1.80)
    yw = -56 + 76 * lk
    you = dict(root=root, yaw=yw, lean=6, crouch=0.05, head=(-3, 44 * lk, 0), look=(0.4 * lk, 0), wide=1, lid=0.03, brow=(1, -0.5), mouth={"eek": lk, "o": 1 - lk})
    hl = rel(root, yw, 0.36, 0.36, 1.20)
    you["hands"] = {"L": (hl, None), "R": (rel(root, yw, -0.30, 0.38, 1.05), None)}
    you["grip"] = {"L": "grip", "R": "relax"}
    ap = out(27, 0)
    ap.z = 0.95 + level(ap.x, ap.y, 4.0, 0.45)
    cam = CB + V((-0.12, 0, 0)) * ss(u, 0, d - c)
    ms = dict(on="you", yaw=yw, head=(0, 30 * lk), arms=(-0.4 - 2 * lk, -0.4 - 2 * lk), hat=True)
    return dict(cam=(cam, out(10, G - 0.6, -159), 26, 5.0, root + V((0, 0, 1.55))), you=you, mouse=ms, lantern=(hl, 0, 6, 5), answer=(ap, 0.75, 40 * a, 5000 * a), rings=((ap.x, ap.y, 1.4 + 3.5 * u, 0.6, 0.5 * a + 0.15),), beard=1, amp=0.45, light=NIGHT, lamps=dict(big=60, char=6))


def s4(t, d):  # every night a bit nearer
    c1, c2 = CUTS_IN[4]
    i, u = (0, t) if t < c1 else (1, t - c1) if t < c2 else (2, t - c2)
    e = (c1, c2 - c1, d - c2)[i]
    p0 = (out(22, 1.0), out(12.5, 2.6), out(6.2, G + 1.2, -150))[i]
    p1 = (out(17, 1.0), out(10.0, 4.4), out(5.0, G + 1.75, -150))[i]
    p = K.mix(p0, p1, ss(u, 0, e)) + V((0.10 * math.sin(u * 3), 0, 0.06 * math.sin(u * 4 + 1)))
    s = (0.75, 0.75, 0.75)[i]
    root = (YB, YB + V((0.12, 0.10, 0)), YB + V((0.42, 0.10, 0)))[i]
    cr = (0.05, 0.16, 0.44)[i]
    tr = 0.006 * math.sin(u * 55) * i
    you = dict(root=root + V((tr, 0, 0)), yaw=(-56, -50, -46)[i], lean=(8, 4, -8)[i], crouch=cr, head=(-2, 0, 0), wide=1, lid=0.03, brow=(1, -0.5), mouth={"o": 1})
    if i == 0:
        you["hands"] = {s_: rail(root, -56, k) for s_, k in SIDES}
        you["grip"] = {"L": "grip", "R": "grip"}
    else:
        you["hands"] = {s_: (rel(root, you["yaw"], k * (0.34 - 0.04 * i), 0.30, (1.45, 1.10)[i - 1]), (k, 0.3, -0.4), (0, -0.2, 1), None) for s_, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
    cam = CB + V((0, 0, -0.25 * (i == 2)))
    tg = (out(10, G - 1.6, -159), out(10, G - 2.0, -159), out(6, G + 1.35, -160))[i]
    rg = ((p.x, p.y, 1.2 + 2.6 * u, 0.5, 0.35),) if i < 2 else ()
    ms = dict(on="you", yaw=-50, head=(0, 0), arms=(-0.4 - 1.0 * i, -0.4 - 1.0 * i), hat=True)
    return dict(cam=(cam + V((-0.08, 0, 0)) * u, tg, (26, 26, 25)[i], 4.0, root + V((0, 0, 1.4))), you=you, mouse=ms, answer=(p, s, (26, 20, 9)[i], (3000, 1800, 420)[i]), rings=rg, beard=1 + (i > 0), amp=0.45, light=dict(NIGHT, stars=1), lamps=dict(big=(60, 60, 26)[i], char=4), rodline=i == 2)


EYE = V((0.385, -0.78, 0.55))
WS = 3.6


def s5(t, d):  # at the window
    root = BD + V((-0.42, 1.36, -0.07))
    c = ss(t, 1.62, 1.86)  # the slow turn to you
    see = ss(t, 0.30, 0.55)
    tr = 0.004 * math.sin(t * 60) * see
    you = dict(root=root + V((tr, 0, 0)), yaw=0, lean=-10 + 6 * see, crouch=0.10, knees=0.05, head=(4 - 10 * see, (62 * see) * (1 - c) + 4 * c, 0), look=(0.6 * see * (1 - c), 0.15 * see * (1 - c)), lid=0.45 * (1 - see) + 0.02, wide=see, brow=(0.3 + 0.7 * see, -0.6 * see), mouth={"smile": 0.4 * (1 - see), "o": see * (1 - c), "eek": c}, beard=1)
    you["feet"] = {s: (root + V((k * 0.12, -0.78, 0.74)), -60) for s, k in SIDES}
    g = K.mix(V((0, -0.34, 1.12)), V((0, -0.33, 1.30)), see)
    you["hands"] = {s: (root + g + V((k * 0.15, 0, 0)), (k, 0.3, -0.5), (-k * 0.4, -0.5, 0.6), None) for s, k in SIDES}
    you["grip"] = {"L": "grip", "R": "grip"}
    # the lantern passes, then the eye comes up
    q = K.keys(t, [(0, -1.5), (0.95, 0.10), (1.35, 1.9)])
    lp = WIN + V((q, 1.35, 0.10 * math.sin(t * 5) - 0.05))
    up = ss(t, 0.98, 1.38)
    lk = ss(t, 1.62, 1.78)
    at = WIN + V((0, 0.62 + 0.27 * WS, -2.6 * (1 - up))) - EYE * WS - V((0, 0.0, 0))
    fish = dict(at=at, s=WS, yaw=0, lid=0.10 + 0.9 * bump(t, 2.15, 0.22) * (t > 1.9), look=(K.mix(0.60, -0.28, lk), K.mix(0.3, -0.10, lk)), light=0, rod=(-105, 0))
    ms = dict(at=BD + V((0.12, 1.42, 0.86)), yaw=10 - 0 * c, lean=0, head=(-10 * see, 70 * see * (1 - c)), arms=(-0.4 - 2.0 * c, -0.4 - 2.0 * c), hat=True)
    cam = K.mix(BD + V((0.02, -2.1, 1.78)), BD + V((-0.02, -1.25, 1.74)), ss(t, 0.2, d))
    return dict(cam=(cam, BD + V((-0.05, 1.6, 1.56)), 33, 4.0, K.mix(WIN, root + V((0, -0.1, 1.5)), 0.6)), you=you, mouse=ms, fish=fish, answer=(lp, 0.26, 16, 260 * (1 - ss(t, 1.3, 1.5))) if t < 1.40 else None, eyelight=(WIN + V((-0.15, -0.40, 0.62)), 26 * ss(t, 1.40, 1.60)), beard=2, light=dict(NIGHT, key=0), lamps=dict(room=70, candle=9, char=5))


HUG = V((6.0, 0.6, 4.6))


def s6(t, d):  # love at first sight
    c = CUTS_IN[6][0]
    if t < c:
        fc = out(10.6, 0, -152)
        up = K.spring(t, 0.02, 0.75, 0.8)
        z = -6.0 + 13.6 * up
        ja = ss(t, 0.35, 0.7) * (1 - ss(t, 1.15, 1.40))
        root = YB + V((0.15, 0.05, 0))
        ah = ss(t, 0.15, 0.35)
        you = dict(root=root, yaw=-56, lean=-14 * ah, crouch=0.14 * ah, head=(-8, 0, 0), wide=1, lid=0.02, brow=(1, -0.6), mouth={"yell": 1})
        you["hands"] = {s: (rel(root, -56, k * (0.36 + 0.14 * ah), 0.12, 1.25 + 0.62 * ah), (k, 0.3, -0.4), (0, -0.2, 1), None) for s, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
        fish = dict(at=fc + V((0, 0, z)), s=4.4, yaw=123, pitch=-6, jaw=ja, lid=0.02, look=(0, 0.1), light=16, fin=t * 9, rod=(5 * math.sin(t * 5), 0))
        cam = CB + V((0, 0, -0.15))
        sp = [spray(fc * 0.72 + V((0.55 * (i - 2.5), -0.9 * (i - 2.5), z + 2.4)), 170, (1.3, 0.8, 1.0), (1.6, 1.0, 1.4), 0.07, 0.08, 0.8, 1.2) for i in range(6)]
        return dict(cam=(cam + shake(t, 0.22, 0.05), out(8, G + 0.75, -158), 22, 5.0, root + V((0, -1.4, 1.4))), you=you, mouse=dict(on="you", yaw=-56, head=(0, 0), arms=(-2.4, -2.4), hat=True), fish=fish, springs=sp, beard=2, amp=0.9, light=dict(NIGHT, key=4200, keyr=16, keya=(1.5, -4.0, G + 7), keyt=(-7, -6, G - 1)), lamps=dict(big=120, char=6))
    u = t - c
    wi = 5 * math.sin(u * 4.2)
    hu = ss(u, 0.0, 0.35)
    fish = dict(at=HUG + V((0.45 * (1 - hu), 0, 0.35 * abs(math.sin(u * 4.2)))), s=4.9, yaw=-14, roll=-11 * hu + 0.4 * wi, pitch=-2, jaw=0.28, lid=0.12 + 0.0 * hu, look=(-0.55, 0.35), hearts=K.spring(u, 0.12, 0.4, 1.0), light=9 + 7 * math.sin(u * 8.4), fin=u * 9, finup=0.25, rod=(0, -14 + 0.8 * wi))
    root = V((-0.55, -1.66, G))
    you = dict(root=root, yaw=20, lean=4, crouch=0.03, head=(-4, 26, 9), wide=0.8, lid=0.05, brow=(1, -0.3), mouth={"wow": 1})
    you["hands"] = {"L": (rel(root, 20, 0.27, -0.10, 1.95), (0.8, 0.3, -0.3), (-0.6, 0, 0.6), None), "R": rail(root, 20, -1)}
    you["grip"] = {"L": "relax", "R": "grip"}
    hs = []
    for i in range(8):
        a = u - 0.18 - 0.20 * i
        if a > 0:
            q = K.spring(a, 0, 0.35, 1.0) * (1 - ss(a, 1.5, 2.1))
            hs.append((V((1.5 + 1.5 * math.sin(i * 2.4) + 0.35 * math.sin(a * 3 + i), -3.4 + 0.5 * math.cos(i * 1.9), 9.2 + 0.35 * (i % 3) + 2.5 * a)), (0.62 + 0.20 * (i % 3)) * q, 14 * math.sin(a * 4 + i)))
    cam = K.mix(V((3.2, -29.0, 9.0)), V((3.0, -24.5, 9.4)), ss(u, 0, d - c))
    return dict(cam=(cam, V((3.1, 0, 8.9)), 33, 14, V((2.5, -2, 9))), you=you, mouse=dict(on="you", yaw=20, head=(0, 0), arms=(-0.4, -2.2), hat=True), fish=fish, hearts=hs, lampc=1, beam=(150 + 30 * u, 0.6), rings=((HUG.x, HUG.y, 4.9, 0.8, 0.8),), beard=2, amp=0.6, light=dict(NIGHT, key=26000, keya=(-6, -20, 17), keyt=(4, 0, 6), hor="#3a5fae"), lamps=dict(big=1500))


POP = 2.95


def s7(t, d):  # the family
    ye = -34
    root = V((0.35, -1.66, G))
    D, X = V((0.555, 0.832, 0)), V((0.832, -0.555, 0))  # away from the camera, and to its right
    ro = math.sin(t * 3.4)
    lt = ss(t, POP, POP + 0.06)
    you = dict(root=root, yaw=ye, lean=-3, crouch=0.04, roll=3 * ro, head=(4 - 10 * lt, 4 * ro, 6 - 4 * ro), look=(0.0, -0.55 * (1 - lt)), lid=0.10 + blink(t, (1.0,)) + 0.62 * lt, wide=0.2, brow=(0.7, 0.2), mouth={"smile": 0.4 * (1 - lt), "grin": 0.6 * (1 - lt), "laugh": lt})
    by = rel(root, ye, 0.03 * ro, 0.50, 1.15)
    you["hands"] = {s: (rel(root, ye, k * 0.27, 0.45, 1.05), (k, 0.4, -0.5), (-k * 0.5, -0.7, 0.1), None) for s, k in SIDES}
    you["grip"] = {"L": "relax", "R": "relax"}
    sq = 0.10 * bump(t, POP - 0.12, 0.22)
    kids = [dict(at=by, s=0.235, yaw=ye + 6 * ro, roll=8 * ro, jaw=0.25 * (0.5 + 0.5 * math.sin(t * 7)) + 0.6 * lt, lid=0.12 + blink(t, (0.7, 2.3)) + 0.9 * bump(t, POP - 0.14, 0.2), look=(0, 0.25 * (1 - lt)), light=1.5 + 26 * lt, fin=t * 14, sq=-sq, rod=(-6 + 8 * bump(t, POP + 0.05, 0.3), 5 * ro))]
    for i, (x, y, w, h, ph, z0) in enumerate(((1.75, 1.6, 1.55, 3.3, 0.15, -2.4), (-1.55, -1.75, 1.65, 2.6, 0.95, -2.4), (1.5, -1.0, 1.75, 2.0, 0.55, -2.3))):  # they jump like dolphins
        q = ((t + ph) % w) / w
        di = 1 if (int((t + ph) / w) + i) % 2 else -1
        at = root + X * (x + di * (q - 0.5) * 1.3) + D * y + V((0, 0, z0 + h * 4 * q * (1 - q) * 1.15))
        kids.append(dict(at=at, s=(0.60, 0.30, 0.34)[i], yaw=ye + di * 30, roll=di * (q - 0.5) * 46, jaw=0.7, lid=0.05, look=(0, 0), light=6 + 12 * (0.5 + 0.5 * math.sin(t * 6 + 2 * i)), fin=t * 16))
    fish = dict(at=V((7.5, 5.7, 7.0 + 0.15 * math.sin(t * 2.2))), s=6.0, yaw=-40, roll=-6 + 1.5 * ro, jaw=0.30, lid=0.40 - 0.2 * lt, look=(-0.25, 0.05), light=3 + 1.5 * math.sin(t * 6), fin=t * 5, rod=(-4, 13 + 3 * ro))
    x = ss(t, 0.1, POP - 0.1)
    cam = root - D * K.mix(9.6, 3.05, x) + X * K.mix(1.2, 0.05, x) + V((0, 0, K.mix(1.0, 1.48, x)))
    tg = root + X * K.mix(1.7, 0.42, x) + V((0, 0, K.mix(0.9, 1.58, x)))
    return dict(cam=(cam, tg, 27, 5.0, root + V((0, 0, 1.4))), you=you, mouse=dict(on="you", yaw=ye, head=(6, 8 * ro), arms=(-0.4 - 2.0 * lt, -0.4 - 2.0 * lt), hat=True), kids=kids, fish=fish, babylight=(by, 20 * lt), beam=(-25 + 24 * t, 0.35), beard=3, amp=0.5, light=DAWN, lamps=dict(big=60, char=5))


FN = (s0, s1, s2, s3, s4, s5, s6, s7)


def animate(r, who, cam, only=None):
    B = K.Bake()
    cuts = [a + n for a, n in SHOTS] + [SHOTS[i][0] + math.ceil(c * FPS - 1e-6) for i, cc in CUTS_IN.items() for c in cc]
    vis = lambda o, f, on: B.put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
    r["live"], r["lampa"] = {}, None
    wn = r["world"]
    sweep = r["cloudm"].node_tree
    for i, (a, n) in enumerate(SHOTS):
        if only is not None and i not in only:
            continue
        for k in range(n):
            f, t = a + k + 1, k / FPS
            s = FN[i](t, n / FPS)
            heads = {}
            for nm, p in who.items():
                p.pose(B, f, s.get(nm) or dict(root=FAR))
                heads[nm] = V(p.headpos)
            for j, o in enumerate(who["you"].beards):
                vis(o, f, s.get("beard", 0) == j + 1)
            if s.get("mouse") and "on" in s["mouse"]:
                heads["you"] += V((0, 0, -0.095))
            pose_mouse(B, f, r, s, heads)
            loc, tgt, lens, fst, foc = s["cam"]
            ST.aim(B, cam, f, loc, tgt, lens, fst, foc, 0.006)
            r["fish"].pose(B, f, s.get("fish"))
            kd = s.get("kids") or []
            for j, o in enumerate(r["kids"]):
                o.pose(B, f, kd[j] if j < len(kd) else None)
            q = s.get("lantern")
            B.put(r["lantern"], "location", f, q[0] if q else FAR)
            B.put(r["lantern"], "rotation_euler", f, (0, math.radians(q[1]) if q else 0, 0))
            W.shine(B, r["lantm"], f, q[2] if q else 0)
            by = s.get("babylight")
            el = s.get("eyelight") or (0, 0)
            q = None if el[1] else q
            if not el[1]:
                B.put(r["lamps"]["lant"], "location", f, V(q[0]) + V((0, -0.16, -0.30)) if q else V(by[0]) + V((0, -0.45, 0.42)) if by else FAR)
                B.put(r["lamps"]["lant"].data, "energy", f, q[3] if q else by[1] if by else 0)
            q = s.get("answer")
            B.put(r["answer"], "location", f, q[0] if q else FAR)
            B.put(r["answer"], "scale", f, (max(0.01, q[1] if q else 1),) * 3)
            W.shine(B, r["answm"], f, q[2] if q else 0)
            B.put(r["lamps"]["answ"], "location", f, V(q[0]) + (V(loc) - V(q[0])).normalized() * (q[1] * 1.3) if q else FAR)
            B.put(r["lamps"]["answ"].data, "energy", f, q[3] if q else 0)
            q = s.get("eyelight")
            if q and q[1] > 0:
                B.put(r["lamps"]["lant"], "location", f, q[0])
                B.put(r["lamps"]["lant"].data, "energy", f, q[1])
            q = s.get("beam")
            B.put(r["beam"], "rotation_euler", f, (0, 0, math.radians(q[0]) if q else 0))
            for o in r["beam"].children:
                vis(o, f, bool(q))
            B.put(r["beamm"].node_tree, 'nodes["power"].inputs[1].default_value', f, 0.85 * q[1] if q else 0)
            q = s.get("gull")
            B.put(r["gull"]["root"], "location", f, q[0] if q else FAR)
            B.put(r["gull"]["root"], "scale", f, (1.45,) * 3)
            B.put(r["gull"]["root"], "rotation_euler", f, tuple(math.radians(x) for x in (q[2], q[3], q[1])) if q else (0, 0, 0))
            for w1, w2, kk in r["gull"]["wings"]:
                x = q[4] if q else 0
                B.put(w1, "rotation_euler", f, (0, -kk * (x + 0.15), 0))
                B.put(w2, "rotation_euler", f, (0, -kk * (0.7 * x - 0.25), 0))
            for j, o in enumerate(r["gull"]["beak"]):
                B.put(o, "rotation_euler", f, ((0.42 if j else -0.25) * (q[5] if q else 0), 0, 0))
            q = s.get("sandwich")
            B.put(r["sandwich"], "location", f, q[0] if q else FAR)
            B.put(r["sandwich"], "rotation_euler", f, q[1] if q else (0, 0, 0))
            hs = s.get("hearts") or []
            for j, o in enumerate(r["hearts"]):
                h = hs[j] if j < len(hs) else (FAR, 0.01, 0)
                B.put(o, "location", f, h[0])
                B.put(o, "scale", f, (max(0.01, h[1]),) * 3)
                B.put(o, "rotation_euler", f, (0, math.radians(h[2]), 0))
            if s.get("star"):
                B.put(r["star"], "location", f, heads["you"] + V((0.13, -0.16, 0.17)))
            else:
                B.put(r["star"], "location", f, FAR)
            B.put(r["star"], "scale", f, (0.10, 0.10, 0.10))
            B.put(r["star"], "rotation_euler", f, (1.15, 0.35, 0.3))
            # light
            L, Z = s["light"], s.get("lamps", {})
            for nm, o in r["lamps"].items():
                if nm in ("big", "room"):
                    B.put(o.data, "energy", f, Z.get(nm, 0))
            B.put(r["candle"].data, "energy", f, Z.get("candle", 0) * (1 + 0.12 * K.wob(t, 3, 5)))
            pk = s.get("lampc", 0) * (0.5 + 0.5 * math.sin(t * 5))
            c = K.mix(K.lin("#ffd98a"), K.lin("#ff6f9a"), pk)
            B.put(r["lampm"].node_tree, 'nodes["Principled BSDF"].inputs["Emission Color"].default_value', f, (*c, 1))
            W.shine(B, r["lampm"], f, 1.7)
            for nm in ("hor", "zen"):
                B.put(wn, f'nodes["{nm}"].outputs[0].default_value', f, (*K.lin(L[nm]), 1))
            B.put(wn, 'nodes["bg"].inputs[1].default_value', f, L["sky"])
            cc = [x * L["sky"] for x in K.lin(L["cloud"])]
            B.put(sweep, 'nodes["Principled BSDF"].inputs["Emission Color"].default_value', f, (*cc, 1))
            B.put(sweep, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', f, 0.45)
            vis(r["stars"], f, bool(L["stars"]))
            vis(r["moon"], f, bool(L["stars"]))
            B.put(r["moon"], "location", f, V((-545, -110, 215)) if i in (0, 3, 4) or i == 6 and t < CUTS_IN[6][0] else V((-190, 560, 330)))
            foc = V(foc)
            kd_ = V(L["keyd"]).normalized()
            kp, kt = V(L["keya"]) if "keya" in L else foc + kd_ * L.get("keyr", 7), V(L["keyt"]) if "keyt" in L else foc
            ko = r["lamps"]["key"]
            B.put(ko, "location", f, kp)
            B.put(ko, "rotation_euler", f, (kp - kt).to_track_quat("Z", "Y").to_euler())
            B.put(ko.data, "energy", f, L["key"])
            B.put(ko.data, "color", f, K.lin(L["keyc"]))
            B.put(r["sun"].data, "energy", f, L["sun"])
            B.put(r["sun"].data, "color", f, K.lin(L["sunc"]))
            B.put(r["sun"], "rotation_euler", f, V(L["sund"]).to_track_quat("Z", "Y").to_euler())
            c_ = (V(loc) - foc).normalized()
            B.put(r["lamps"]["char"], "location", f, foc + c_ * 0.85 + V((-c_.y, c_.x, 0)) * -0.45 + V((0, 0, 0.45)))
            B.put(r["lamps"]["char"].data, "energy", f, Z.get("char", 0))
            r["live"][f] = (a / FPS + t, t, s)
    B.write(cuts)


def before(r):
    """The sea, the drops and the rain are worked out for each frame."""

    def fn(f):
        T, t, s = r["live"].get(f, (0, 0, {}))
        r["sea"].set(T, (0, 0), s.get("amp", 1.0), s.get("wave"), s.get("rings", ()), 0.0)
        cc = CUTS_IN.get(next((i for i, (a, n) in enumerate(SHOTS) if a < f <= a + n), -1), ())
        r["drops"].set(t - max([c for c in cc if c <= t + 1e-6], default=0.0), s.get("springs", ()))
        rn = s.get("rain")
        r["rain"].s.ob.location = (0, 0, G + 0.5)
        r["rain"].set(t, rn)

    return fn
