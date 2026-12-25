"""The eleven beats of "100 días en un tren que no puede parar"."""

from __future__ import annotations

import json
import math
from pathlib import Path

from mathutils import Matrix

from film3d.bunker.shots import SIDES, rel, shake
from film3d.escondite.shots import blink, walk
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import studio as ST
from film3d.tren import cast as CA
from film3d.tren import tren as G

V, ss, FAR = K.V, K.ss, G.FAR
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.40, 0.55, 0.55, 0.62, 0.50, 0.55, 0.55, 0.60, 0.75, 0.65, 1.20]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {0: (1.72,), 2: (1.50,), 4: (1.62,), 5: (2.42,), 6: (1.86,), 8: (1.85,), 9: (1.95,), 10: (1.22, 2.72)}
Z3 = (0, 0, 0)
FL, CZ, RF, R = G.FLOOR, G.CABZ, G.ROOF, G.R
ORDER = ("loco", "tender", 0, 1, 2, 3)
AT = {"loco": 0.0, "tender": -4.5, 0: -9.0, 1: -14.7, 2: -20.4, 3: -26.1}
SNAP, LAND = 1.38, 1.76
JUMP = (1.62, 2.06)
STOP = 0.95  # seconds after the cut
DARK, HAND = 1.02, 1.0
START = 4.25

DAY = dict(sun=3.6, sdir=(-0.35, -0.72, 0.62), scol="#ffedd0", sky=0.62, char=10, fill=0)
INN = {**DAY, "sky": 0.95, "char": 13, "inl": 34}  # in a carriage


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


def trk(deg):
    """How far along the track the point at `deg` of the country is."""
    return R * math.radians(deg + 90)


def seat(p, yaw=0.0, seat_=0.51, reach=0.50):
    return dict(root=V(p), yaw=yaw, crouch=0.86 - seat_ - 0.10, lean=-3, knees=0.18, feet={s: (rel(p, yaw, k * 0.14, reach, 0), 0) for s, k in SIDES})


def s0(t, d):  # run! ... and here it comes
    c = CUTS_IN[0][0]
    if t < c:
        v = 7.2
        j = ss(t, 1.05, 1.40)
        s = K.mix(-5.3, -3.45, ss(t, -0.2, 1.10))
        p, a = G.arc(s, 0.0, 0.14)
        q = V((-2.80, 0.0, 0.86))
        pos = K.mix(p, q, j) + V((0, 0, 0.42 * math.sin(math.pi * j)))
        you = dict(lean=20 - 6 * j, head=(-14, 0, 0), look=(0, 0.2), lid=0.05, wide=0.5, brow=(0.5, 0.5), mouth={"grin": 0.55, "wow": 0.35 + 0.35 * math.sin(t * 13)}, scarf=1, cap=0)
        yaw = 90 + math.degrees(a) * (1 - j)
        if j < 0.02:
            walk(you, pos, yaw, v * 0.55 * t, 0.62, lift=0.30, swing=0.9, bounce=0.06)
        you.update(root=pos, yaw=yaw)
        if j > 0:
            you["feet"] = {s_: (K.mix(rel(pos, yaw, k * 0.1, -0.35 * (1 - j), 0.05), V((-2.76, -k * 0.16, 0.88)), j), 30 * (1 - j)) for s_, k in SIDES}
        r_ = ss(t, 0.55, 1.05)
        rail = {s_: V((-2.57, -k * 0.30, 1.98)) for s_, k in SIDES}
        if r_ > 0:
            you["hands"] = {s_: (K.mix(rel(pos, yaw, k * 0.24, 0.40, 1.30 + 0.05 * math.sin(t * 20 + k)), rail[s_], j), (k * 0.6, 0.6, -0.5), (0, -1, 0.1), (0, 0, -1)) for s_, k in SIDES}
            you["grip"] = {"L": "open" if j < 0.9 else "grip", "R": "open" if j < 0.9 else "grip"}
        cam = K.mix(V((-4.1, -4.1, 1.50)), V((-3.0, -3.9, 1.75)), ss(t, 0, c))
        return dict(cam=(cam, K.mix(V((-3.95, 0, 1.42)), V((-2.80, 0, 1.80)), ss(t, 0, c)), 32, 3.6, pos + V((0, 0, 1.2))), you=you, s=trk(-70) + v * t, v=v, ref=3, lights=DAY, shk=0.02)
    u = t - c
    v = 13.0
    x = 15.2 - v * u
    cam, _ = G.arc(x, -2.35, 0.85)
    tg = V((2.4, 0, 1.75)) if x > 6 else K.mix(V((1.2, 0, 1.9)), V((2.4, 0, 1.75)), K.clamp((x - 1) / 5))
    return dict(cam=(cam + shake(u, 0.9, 0.05), tg, 26, 4.5, V((2.4, 0, 1.8))), s=trk(200) + v * u, v=v, lights={**DAY, "sdir": (0.45, -0.72, 0.55)}, shk=0.03, whistle=1)


def s1(t, d):  # the brake
    b = V((0.62, 0.20, FL))
    piv = b + V((0, 0, 0.24))
    pull = ss(t, 0.55, SNAP - 0.05)
    st = 0.5 + 0.5 * math.sin(t * 30)
    ang = K.mix(10, -22, pull) - 2 * st * pull
    p0 = V((0.34 - 0.42 * pull, -0.16, FL))
    if t < SNAP:
        dr = V((math.sin(math.radians(ang)), 0, math.cos(math.radians(ang))))
        gp = piv + dr * 1.10
        you = dict(root=p0, yaw=90, lean=K.mix(6, -20, pull), crouch=0.05 + 0.16 * pull, knees=0.35, head=(10 * pull, 0, 3 * st * pull), look=(0, -0.3), lid=0.12 + 0.55 * pull, squint=0.4 * pull, brow=(-0.1, 0.9), mouth={"eek": 0.85 * pull, "rest": 1 - pull}, scarf=1)
        you["hands"] = {"L": (gp + V((0, 0.02, 0.05)), (0.8, 0.5, -0.3), (-0.2, -1, 0.1), None), "R": (gp + V((0, -0.02, -0.10)), (-0.8, 0.5, -0.3), (0.2, -1, 0.1), None)}
        you["feet"] = {"L": (V((b.x - 0.26, 0.02, FL + 0.06 * pull)), -18 * pull), "R": (V((b.x - 0.34, -0.38, FL + 0.03 * pull)), -10 * pull)}
        lev = (piv, (0, math.radians(ang), 0))
    else:
        u = t - SNAP
        fl = ss(u, 0, LAND - SNAP)
        q = V((-1.32, -0.14, FL))
        pos = K.mix(p0, q, fl)
        look = ss(t, 2.02, 2.20)
        up = ss(t, 2.62, 2.80)
        bo = 0.05 * bump(t, LAND + 0.08, 0.10)
        you = {**seat(pos, 90, K.mix(0.60, 0.02, fl), K.mix(0.35, 0.56, fl)), "lean": K.mix(-24, -8, fl), "scarf": 1}
        you["root"] = pos + V((0, 0, bo + 0.10 * math.sin(math.pi * fl)))
        you["feet"] = {s: (rel(pos, 90, k * 0.20, K.mix(0.35, 0.60, fl), 0.05 + 0.35 * math.sin(math.pi * fl)), -40 + 14 * fl) for s, k in SIDES}
        you.update(head=(14 * look - 14 * up, 0, 0), look=(0, -0.55 * look * (1 - up)), lid=0.05 + blink(t, (LAND + 0.05, 2.45)), wide=0.8, brow=(0.7, -0.4), mouth={"o": 0.9 * (1 - look), "worry": look * (1 - up), "eek": up})
        g = rel(pos, 90, 0.0, 0.42, 0.62)
        aa = K.mix(ang, 74, fl)  # across his hands
        lev = (g - V((0.0, 0, 0)) - V((0, 1.05 * math.sin(math.radians(aa)), 1.05 * math.cos(math.radians(aa)))) * 0.75, (-math.radians(aa), 0, 0))
        ax_ = V((0, math.sin(math.radians(aa)), math.cos(math.radians(aa))))
        you["hands"] = {"L": (g + ax_ * 0.18, (0.8, 0.3, -0.5), (-0.3, -0.8, 0.3), (0, 0, 1)), "R": (g - ax_ * 0.16, (-0.8, 0.3, -0.5), (0.3, -0.8, 0.3), (0, 0, 1))}
    you["grip"] = {"L": "grip", "R": "grip"}
    k = ss(t, SNAP, LAND + 0.2)
    cam = K.mix(V((2.40, -0.52, 2.10)), V((2.05, -0.50, 1.90)), ss(t, 0, d)) + shake(t, SNAP, 0.03) + shake(t, LAND, 0.03)
    return dict(cam=(cam, K.mix(V((-0.1, 0.02, 1.84)), V((-0.9, -0.08, 1.55)), k), 28, 2.8, you["root"] + V((0.1, 0, 1.2 - 0.5 * k))), you=you, lever=lev, leverb=b, s=trk(-30) + 9 * t, v=9.0, ref=0, lights=INN, shk=0.014)


def drive(t, **kw):
    """The goat at work, on its stool."""
    ch = t * 2 * math.pi * 1.9
    q = dict(at=V((-1.92, 0.12, CZ)), yaw=90, h=0.62, pitch=78, head=(2, 0, 0), neck=0.30, jaw=0.25 + 0.25 * math.sin(ch), slide=math.cos(ch), lid=0.42, tail=t * 5, cap=1)
    q.update(kw)
    a = q["at"]
    q.setdefault("feet", [rel(a, q["yaw"], 0.26, 0.44, 1.02), rel(a, q["yaw"], -0.26, 0.44, 0.98), rel(a, q["yaw"], 0.17, 0.30, 0.18), rel(a, q["yaw"], -0.17, 0.30, 0.18)])
    return q


def s2(t, d):  # the driver
    c = CUTS_IN[2][0]
    tap = max(0, math.sin((t - 0.95) * 14)) * (0.95 < t < 1.45)
    st = (V((-1.95, 0.12, CZ)), 0.62)
    if t < c:
        w = ss(t, 0.0, 0.85)
        p = K.mix(V((-3.25, -0.52, CZ - 0.05)), V((-2.52, -0.48, CZ)), w)
        you = dict(lean=6, head=(2, 22, 0), look=(0.2, 0), lid=0.08, brow=(0.5, 0), mouth={"smile": 1}, scarf=1)
        walk(you, p, 90, 0.75 * w, 0.28, lift=0.08, swing=0.3)
        ta = ss(t, 0.62, 0.92)
        sh = V((-2.06, 0.02, CZ + 1.20))
        you["hands"] = {"L": (K.mix(rel(p, 90, 0.26, 0.10, 0.80), sh + V((-0.12, 0, 0.10 * tap)), ta), (0.7, 0.4, -0.5), K.mix(V((0, -0.3, -1)), V((-0.1, -1, 0.1)), ta), (0, 0, -1)), "R": None}
        you["grip"] = {"L": "open", "R": "relax"}
        cam = K.mix(V((-4.75, -1.00, 2.72)), V((-4.25, -0.88, 2.66)), ss(t, 0, c))
        return dict(cam=(cam, V((-1.6, -0.02, 2.05)), 33, 4.0, V((-2.0, 0, 2.3))), you=you, goat=drive(t, disguise=1, jaw=0.1, slide=0.4 * math.sin(t * 11)), stool=st, s=trk(20) + 9 * t, v=9.0, tender_open=1, lights={**DAY, "sdir": (-0.62, -0.55, 0.55), "char": 26, "inl": 22, "inlat": V((-1.6, 0, 2.95))}, shk=0.014)
    u = t - c
    p = V((-2.62, -0.50, CZ))
    wo = ss(u, 0.18, 0.32)
    you = dict(root=p, yaw=80, lean=8 - 16 * wo, head=(4, -4, 0), look=(0.35, -0.05), lid=0.05, wide=wo, brow=(0.4 + 0.6 * wo, -0.4 * wo), mouth={"wow": wo, "smile": 1 - wo}, scarf=1)
    you["hands"] = {s: (K.mix(rel(p, 80, k * 0.24, 0.28, 1.05), rel(p, 80, k * 0.24, 0.16, 1.58), wo), (k * 0.8, 0.3, -0.4), (-k * 0.2, 0, 1), (0, -1, 0)) for s, k in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    bl = blink(t, (c + 0.75,), 0.14)
    go = drive(t, head=(4, 10 - 10 * ss(u, 0.0, 0.25), 0), look=(-0.1, 0.0), lid=min(1, 0.40 + 0.6 * bl), ears=(0.35 * bump(u, 0.4, 0.2), 0.0), at=V((-1.92, 0.16, CZ)))
    cam = K.mix(V((-0.86, 0.10, 2.52)), V((-0.92, 0.06, 2.52)), ss(t, c, d))
    return dict(cam=(cam, V((-1.95, 0.02, 2.44)), K.mix(23, 25, ss(u, 0, 1.3)), 3.2, V((-1.75, 0.1, 2.5))), you=you, goat=go, stool=(V((-1.95, 0.16, CZ)), 0.62), s=trk(60) + 9 * t, v=9.0, lights={**DAY, "sdir": (0.35, -0.75, 0.55), "char": 7, "inl": 18, "inlat": V((-1.3, -0.4, 2.98))}, shk=0.010)


def s3(t, d):  # tickets, map, scarf
    y0 = 0.42
    p, g = V((-0.46, y0, FL)), V((0.40, y0 + 0.10, FL))
    T1, T2, T3 = 0.72, 1.42, 2.12
    a1, a2, a3 = ss(t, T1 - 0.16, T1), ss(t, T2 - 0.14, T2), ss(t, T3 - 0.14, T3)
    pull = ss(t, T3 + 0.08, T3 + 0.95)
    ch = t * 2 * math.pi * 3.1
    eat = max(ss(t, T1, T1 + 0.1) * (1 - ss(t, T2 - 0.2, T2 - 0.14)), ss(t, T2, T2 + 0.1) * (1 - ss(t, T3 - 0.2, T3 - 0.14)), ss(t, T3 + 0.05, T3 + 0.15))
    open_ = max(bump(t, T1 - 0.03, 0.10), bump(t, T2 - 0.03, 0.10), bump(t, T3 - 0.03, 0.10))
    b1, b2, b3 = a1 * (1 - ss(t, T1 + 0.08, T1 + 0.3)), a2 * (1 - ss(t, T2 + 0.08, T2 + 0.35)), a3
    rc = V((-0.20, -0.16, -0.10)) * b1 + V((-0.22, -0.22, -0.14)) * b2 + V((-0.12, -0.10, -0.02)) * b3
    goat = dict(at=g, yaw=0, h=0.51 + 0.17, pitch=76, neck=0.30, reach=rc, head=(8 * (b1 + b2), -48 * b1 - 50 * b2 - 58 * b3 * (1 - 0.35 * pull), 4 * math.sin(ch) * eat), jaw=max(open_, eat * (0.30 + 0.30 * math.sin(ch))), slide=0.8 * math.cos(ch) * eat, lid=0.40 - 0.2 * open_, look=(-0.5 * (b1 + b2), -0.2) if t < T3 else (-0.2, 0.1), tail=t * 6, cap=1, ears=(0.5 * open_, 0.5 * open_))
    goat["feet"] = [rel(g, 0, 0.16, 0.20, 0.62), rel(g, 0, -0.16, 0.20, 0.62), rel(g, 0, 0.13, 0.36, 0.30), rel(g, 0, -0.13, 0.36, 0.30)]
    lk = ss(t, T1 + 0.05, T1 + 0.2)
    you = {**seat(p, 0), "beard": 0}
    you["root"] = p + V((0.10 * pull, 0, 0))
    you.update(lean=-3 + 2 * pull, roll=-16 * pull, head=(6 * (1 - pull), 30 * lk * (1 - pull) + 36 * pull, -10 * pull), look=(0.5 * lk, -0.5 * (1 - lk) - 0.1 * pull), lid=0.08 + blink(t, (0.3, 1.95)), wide=0.3 + 0.6 * lk, brow=(0.2 + 0.6 * lk, 0.5 * (1 - pull) * lk - 0.6 * pull), mouth={"smile": 1 - lk, "o": lk * (1 - a2), "worry": a2 * (1 - a3), "eek": a3})
    th = V((0.02, y0 - 0.42, FL + 1.10))  # his left hand, with the tickets
    m0 = V((-0.44, y0 - 0.44, FL + 0.98))  # the map
    showm = ss(t, T1 + 0.18, T1 + 0.40)
    lh = K.mix(K.mix(th, m0 + V((0.30, 0.02, -0.02)), showm), rel(p, 0, 0.34, 0.12, 0.98), a3)
    rh = K.mix(K.mix(rel(p, 0, -0.26, 0.26, 0.66), m0 + V((-0.30, 0.02, -0.02)), showm), V((-0.52, y0 - 0.18, FL + 1.20)), a3)
    you["hands"] = {"L": (lh, (0.8, 0.4, -0.5), (0.2, -0.6, 0.8), None), "R": (rh, (-0.8, 0.4, -0.5), (0.2, -0.6, 0.7), None)}
    you["grip"] = {"L": "grip" if t < T2 else "open", "R": "grip" if showm > 0.5 or t > T3 else "relax"}
    you["scarf"] = 1
    tick = []
    for i in range(3):
        u = ss(t, T1 + 0.04 + 0.09 * i, T1 + 0.20 + 0.09 * i)
        tick.append((th + V((0.05 * (i - 1), -0.03 - 0.01 * i, 0.12 - 0.012 * abs(i - 1))), 0.35 * (i - 1), u))
    mp = ss(t, T2 + 0.03, T2 + 0.36)
    sf = (t >= T3 - 0.02, pull)
    cam = K.mix(V((0.02, -3.00, 2.10)), V((0.00, -2.55, 2.16)), ss(t, 0, d))
    return dict(cam=(cam, V((-0.02, 0.2, 2.02)), 41, 3.2, V((-0.1, 0.2, 2.2))), you=you, goat=goat, eat=dict(tick=tick, map=(m0, showm, mp), scarf=sf), s=trk(172) + 8 * t, v=8.0, ref=0, open=(0,), lights={**INN, "sdir": (-0.25, -0.62, 0.70), "char": 12, "inl": 22}, shk=0.010)


def s4(t, d):  # the cow. The same cow
    c = CUTS_IN[4][0]
    v = 4.6
    tp = 0.88 if t < c else c + 0.86
    s = trk(G.COW) + v * (t - tp)
    x = v * (tp - t)  # the cow, from the right to the left
    yw = math.degrees(math.atan2(K.clamp(x, -4, 4), 2.2))
    two = t > c
    f2 = ss(t, c + 1.30, c + 1.46) if two else 0.0  # they look at each other
    p = V((-0.47, -0.58, FL))
    you = dict(root=p, yaw=0, lean=18, crouch=0.20, head=(-10, K.mix(0.8 * yw, 52, f2), 0), look=(0.4 * K.clamp(x / 2, -1, 1) * (1 - f2) + 0.3 * f2, -0.2 * (1 - f2)), lid=0.06 + (0 if two else 0.12) + blink(t, (0.25, c + 1.2)), wide=0.9 * two, brow=((0.8, 0.1), (0.2, -0.3)) if two else (0.2, 0), mouth={"smile": 1} if not two else {"o": 0.85 * (1 - f2), "worry": f2}, cap=1, beard=0)
    you["hands"] = {"L": (V((-0.20, -1.20, 1.92)), (0.9, 0.5, -0.1), (-0.8, -0.5, 0), (0, 0, -1)), "R": (V((-0.78, -1.20, 1.92)), (-0.9, 0.5, -0.1), (0.8, -0.5, 0), (0, 0, -1))}
    you["grip"] = {"L": "relax", "R": "relax"}
    g = V((0.62, -0.72, FL))
    ch = t * 2 * math.pi * 1.8
    goat = dict(at=g, yaw=0, h=0.58, pitch=66, neck=0.26, reach=(0, -0.22, -0.02), head=(6, K.mix(0.9 * yw, -52, f2), 0), jaw=0.25 + 0.25 * math.sin(ch) * (1 - f2), slide=math.cos(ch) * (1 - f2), lid=0.38 - 0.15 * two, look=(0.3 * K.clamp(x / 2, -1, 1), -0.1), tail=t * 5, cap=1, ears=(0.6 * bump(t, tp, 0.25), 0.6 * bump(t, tp, 0.25)), brow=(0.8 * two, 0))
    goat["feet"] = [V((0.80, -1.20, 1.90)), V((0.46, -1.20, 1.90)), None, None]
    cam = K.mix(V((0.10, -6.5, 2.02)), V((0.10, -6.2, 2.04)), (t if not two else t - c) / 2)
    return dict(cam=(cam, V((0.08, -1.2, 2.00)), 43, 5.0, V((0, -1.25, 2.3))), you=you, goat=goat, s=s, v=v, ref=0, lights={**DAY, "char": 14, "inl": 12}, shk=0.012)


def s5(t, d):  # on the roof
    c = CUTS_IN[5][0]
    v = 10.0
    dive = (2.62, 2.98)
    s_y = K.keys(t, [(0, -2.5), (JUMP[0], 2.25), (JUMP[1], 3.75), (dive[0], 4.9), (dive[1], 5.75), (9, 5.9)])
    j = K.clamp((t - JUMP[0]) / (JUMP[1] - JUMP[0]))
    z = RF - 0.06 + (0.85 * math.sin(math.pi * j) if 0 < j < 1 else 0)
    p, a = G.arc(s_y, 0.0, z)
    yaw = 90 + math.degrees(a)
    sT = trk(G.TUNNEL) - R * 4.0 / R  # its mouth
    s = sT - 5.0 - v * (3.12 - t)  # the mouth is over him at 3.12
    dn = ss(t, *dive)
    you = dict(lean=16, head=(-10, 0, 0), look=(0, 0), lid=0.06, wide=0.6, brow=(0.5, 0.5), mouth={"wow": 0.7, "grin": 0.3}, scarf=0, cap=1, beard=1)
    if dn <= 0:
        walk(you, p, yaw, 2.9 * t + (1.2 if t > JUMP[1] else 0), 0.52, lift=0.26, swing=0.9, bounce=0.05)
        you["root"], you["yaw"] = p, yaw
        if 0 < j < 1:
            q = math.sin(math.pi * j)
            you["feet"] = {"L": (rel(p, yaw, 0.12, 0.42 * q, 0.16 * q), -20 * q), "R": (rel(p, yaw, -0.12, -0.55 * q, 0.26 * q), 50 * q)}
            you["hands"] = {sd: (rel(p, yaw, k * 0.62, 0.10 * k, 1.42 + 0.25 * q), (k, 0.3, -0.3), (k, 0, 0.3), None) for sd, k in SIDES}
            you["grip"] = {"L": "open", "R": "open"}
            you["mouth"] = {"wow": 1}
    else:
        e = 1 - dn
        you.update(root=p, yaw=yaw, crouch=0.80 * dn - 0.08 * dn, lean=16 + 74 * dn, head=(-10 - 34 * dn, 0, 0), mouth={"eek": 1}, brow=(1, -0.8), wide=1)
        you["feet"] = {sd: (rel(p, yaw, k * 0.16, -0.80 * dn, 0.02), 70 * dn) for sd, k in SIDES}
        you["hands"] = {sd: (rel(p, yaw, k * (0.30 + 0.10 * dn), 0.50 + 0.36 * dn, 0.10 + 0.9 * e), (k, 0.2, 0.2), (0, -1, 0), (0, 0, -1)) for sd, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
    if t < c:
        q, a2 = G.arc(s_y + 3.0, -0.35, RF + 1.35)
        h, _ = G.arc(s_y - 0.1, 0.0, RF + 1.0 + 0.4 * (z - RF))
        return dict(cam=(q, h, 25, 4.0, p + V((0, 0, 1.4))), you=you, s=s, v=v, ref=2, lights={**DAY, "sdir": (0.5, -0.6, 0.62), "char": 26, "fill": 20}, shk=0.035)
    q, a2 = G.arc(s_y - 2.5, -0.30, RF + 1.18)
    h, _ = G.arc(s_y + 2.6, 0.05, RF + 0.62)
    ins = ss(t, 3.10, 3.34)
    L = {**DAY, "sdir": (-0.45, -0.62, 0.62), "char": 20, "fill": 0}
    L["sky"], L["sun"] = 0.62 * (1 - 0.90 * ins), 3.6 * (1 - 0.97 * ins)
    return dict(cam=(q, h, 26, 5.0, p + V((0, 0, 0.6))), you=you, s=s, v=v, ref=2, lights=L, shk=0.03)


def s6(t, d):  # another train!
    c = CUTS_IN[6][0]
    v = 8.0
    if t < c:
        p = V((-1.86, -0.86, CZ))
        yaw = 24
        up = ss(t, 0.35, 0.60)
        w = ss(t, 1.35, 1.50)
        you = dict(root=p, yaw=yaw, lean=24, crouch=0.10, head=(-20, 58, 0), look=(0, 0.1), lid=((0.08, 0.95) if up > 0.5 and w < 0.5 else 0.06), wide=0.4 + 0.6 * w, brow=(0.6, 0.2 - 0.6 * w), mouth={"o": 0.35 + 0.65 * w}, cap=1, beard=1)
        dr = V((0.985, -0.17, 0.0)).normalized()
        sd = V((-dr.y, dr.x, 0))

        def fix(me):  # the spyglass goes where his eye is
            pt = me.headpos + dr * (0.185 + 0.05 * w) + sd * 0.070 + V((0, 0, 0.02 - 0.16 * w))
            pt = K.mix(rel(p, yaw, 0.30, 0.45, 1.10), pt, up)
            you["hands"] = {"L": (pt + dr * 0.10 + V((0, 0, -0.05)), (0.7, 0.2, -0.7), (0.1, -0.5, 0.8), None), "R": (V((-2.10, -1.24, CZ + 1.02)), (-0.8, 0.4, -0.2), (0.6, -0.6, 0), (0, 0, -1))}
            return pt, dr

        you["fix"] = fix
        you["grip"] = {"L": "grip", "R": "relax"}
        cam = K.mix(V((1.05, -3.95, 2.75)), V((0.65, -3.75, 2.72)), ss(t, 0, c))
        return dict(cam=(cam, V((-1.12, -1.25, 2.42)), 35, 3.6, V((-1.5, -1.3, 2.6))), you=you, s=trk(-60) + v * t, v=v, lights={**DAY, "sdir": (0.42, -0.70, 0.60), "char": 14}, shk=0.014)
    u = t - c
    zoom = ss(u, 0.62, 0.90)
    gap = 9.6 - 0.8 * ss(u, 0, 2)
    cp, ca = G.arc(gap)
    M = Matrix.Translation(cp) @ Matrix.Rotation(ca, 4, "Z")
    ch = t * 2 * math.pi * 1.9
    wv = ss(u, 0.75, 0.95)
    gp = M @ V((-2.02, 0.02, FL))
    yaw = -90 + math.degrees(ca)
    goat = dict(at=gp, yaw=yaw, h=0.60, pitch=70, neck=0.28, head=(4, -4, 0), jaw=0.25 + 0.25 * math.sin(ch), slide=math.cos(ch), lid=0.36, look=(0, 0.05), tail=t * 6, cap=1, ears=(0.2, 0.2))
    goat["feet"] = [M @ V((-2.55, -0.20, 2.0)), K.mix(M @ V((-2.55, 0.22, 2.0)), M @ V((-2.40, 0.42 + 0.10 * math.sin(t * 13), 2.62)), wv), None, None]
    cam = V((-1.30, 2.05, 3.05))
    tg = K.mix(G.arc(gap - 3.4, 0.10, 2.05)[0], gp + V((0, 0, 1.30)), zoom)
    return dict(cam=(cam, tg, K.mix(27, 62, zoom), 5.0, gp + V((0, 0, 1.3))), goat=goat, s=trk(182) + v * t, v=v, at={3: gap, 2: gap + 5.7, 1: gap + 11.4}, lights={**DAY, "sdir": (-0.55, 0.25, 0.70), "char": 0, "fill": 0, "gchar": 26, "key": gp + V((0, 0, 1.4))}, shk=0.014)


def throw(t, a, b, t0, dur, h, spin):
    """Something in the air: place, turn, size."""
    u = K.clamp((t - t0) / dur)
    p = K.mix(V(a), V(b), u) + V((0, 0, h * 4 * u * (1 - u)))
    return p, (0, spin * u, 0), 1 - 0.55 * ss(u, 0.45, 1.0)


def s7(t, d):  # everything burns, except the cap
    mouth = V((-0.72, 0.0, 1.74))
    p = V((-2.36, -0.10, CZ))
    A1, A2, A3, A4 = 1.98, 2.36, 2.94, 3.42  # case, case, seat, cap
    no = ss(t, 0.62, 0.85) * (1 - ss(t, 1.45, 1.62))
    ex = ss(t, A4 - 0.02, A4 + 0.12)
    yaw = 62
    you = dict(root=p, yaw=yaw, lean=5, head=(4 * (1 - no), -30 * no, 5 * no), look=(-0.3 * no, 0), lid=0.08 + blink(t, (0.45, 1.3)), brow=(0.2 + 0.5 * no, -0.4 * no), mouth={"worry": no, "rest": 1 - no}, cap=1 if t < A4 + 0.02 else 0, beard=2, shrug=0.03 * no)
    hd = {s: K.mix(rel(p, yaw, k * 0.26, 0.10, 0.80), rel(p, yaw, k * 0.44, 0.28, 1.06), no) for s, k in SIDES}
    things, puff = [None, None, None], 0.0
    # what is thrown: up over his head, and in
    for i, (t0, side) in enumerate(((A1, 0), (A3, 0))):
        g = ss(t, t0 - 0.36, t0 - 0.16)
        hv = ss(t, t0 - 0.10, t0 + 0.02)
        e = ss(t, t0 + 0.05, t0 + 0.25)
        if t0 - 0.40 < t < t0 + 0.25:
            c0 = rel(p, yaw, 0.0, 0.46, K.mix(0.60, 1.42, g))
            q = K.mix(c0, rel(p, yaw, 0, 0.66, 1.30), hv)
            for s, k in SIDES:
                hd[s] = K.mix(q + V((0, 0, -0.10)) + rel(Z3, yaw, k * 0.32, 0, 0), rel(p, yaw, k * 0.30, 0.45, 0.95), e)
            you.update(lean=K.mix(-10 * g, 22, hv) * (1 - e) + 5 * e, mouth={"grin": 1}, brow=(0, 0.8))
            if t < t0:
                things[i * 2] = (q, (0, 0, math.radians(yaw)), 1.0)
        if t0 <= t < t0 + 0.24:
            pp, rr, sc = throw(t, rel(p, yaw, 0, 0.66, 1.30), mouth, t0, 0.24, 0.10, 3.0)
            things[i * 2] = (pp, (rr[0], rr[1], math.radians(yaw)), sc)
        puff = max(puff, bump(t, t0 + 0.30, 0.30))
    # the goat: a header with the second case
    ch = t * 2 * math.pi * 2.0
    g0 = V((-1.55, -0.62, CZ))
    hb = ss(t, A2 - 0.10, A2) * (1 - ss(t, A2 + 0.06, A2 + 0.3))
    back = ss(t, A2 - 0.34, A2 - 0.14) * (1 - ss(t, A2 - 0.10, A2))
    gc = ss(t, A4 - 0.24, A4)  # it has seen your cap
    goat = dict(at=g0 + V((-0.16 * back + 0.22 * hb, 0, 0)), yaw=K.mix(66, 128, 0) if t < A4 - 0.3 else K.mix(66, 232, ss(t, A4 - 0.3, A4 - 0.05)), h=0.58, pitch=0, neck=0.36 + 0.30 * gc, head=(-14 * back + 26 * hb, 0, 0), jaw=0.25 + 0.25 * math.sin(ch), slide=math.cos(ch), lid=0.36, tail=t * 7, cap=1, look=(0, 0.1))
    if A2 - 0.5 < t < A2:
        things[1] = (V((-1.02, -0.36, CZ + 0.72)) + V((-0.10 * back, 0, 0.0)), (0, 0.1 * back, math.radians(66)), 1.0)
    elif A2 <= t < A2 + 0.22:
        pp, rr, sc = throw(t, V((-1.02, -0.36, CZ + 0.72)), mouth, A2, 0.22, 0.12, 2.0)
        things[1] = (pp, (0, rr[1], math.radians(66)), sc)
    puff = max(puff, bump(t, A2 + 0.28, 0.3))
    cap = None
    if t > A4 - 0.02:  # tug of war
        tug = 0.09 * math.sin((t - A4) * 15) * ss(t, A4 + 0.15, A4 + 0.3)
        cx = K.mix(p + V((0.03, 0.0, 1.93)), V((-1.84 + tug, -0.36, CZ + 1.22)), ex)
        goat.update(at=V((-1.40 + 0.5 * tug, -0.42, CZ)), yaw=-90, h=0.60, neck=0.34, head=(-6 + 60 * tug, 0, 9 * math.sin((t - A4) * 15)), jaw=0.12, slide=0, lid=0.30, reach=(0, 0.0, 0.0), ears=(0.5, 0.5))
        cap = "goat"
        for s, k in SIDES:
            hd[s] = K.mix(hd[s], cx + V((-0.13, k * 0.11, 0.0)), ex)
        you.update(root=p + V((0.4 * tug - 0.14, 0, 0)), yaw=84, lean=-16 + 40 * tug, head=(6, 0, 0), look=(0.1, -0.1), wide=0.8, brow=(0.1, 0.9), mouth={"eek": 0.7, "wow": 0.4})
        you["feet"] = {s: (rel(p, 84, k * 0.18, 0.18 if k > 0 else -0.10, 0), 0) for s, k in SIDES}
        _ = cx
    you["hands"] = {s: (hd[s], (k * 0.8, 0.4, -0.5), K.mix(V((0, -0.6, 0.1)), V((k * 0.6, -0.5, 0.4)), no), K.mix(V((-k, 0, 0)), V((0, 0, 1)), no)) for s, k in SIDES}
    you["grip"] = {"L": "open" if t < A4 + 0.08 else "grip", "R": "open" if t < A4 + 0.08 else "grip"}
    fire = 0.30 + 0.35 * ss(t, A1 + 0.25, A1 + 0.45) + 0.25 * ss(t, A2 + 0.2, A2 + 0.4) + 0.3 * ss(t, A3 + 0.25, A3 + 0.45) + 0.5 * puff
    fire *= 1 - 0.55 * ex
    cam = K.mix(V((-1.62, -4.10, 2.28)), V((-1.62, -3.70, 2.34)), ss(t, 0, d))
    return dict(cam=(cam, V((-1.55, -0.1, 2.12)), 35, 3.8, V((-1.7, -0.2, 2.3))), you=you, goat=goat, cases=things[:2], chair=things[2], capat=cap, fire=fire, s=trk(172) + 6 * t, v=6.0, open=("loco",), lights={**DAY, "sun": 1.5, "sky": 0.34, "scol": "#ffc890", "sdir": (-0.72, -0.40, 0.42), "char": 9, "inl": 5, "inlat": V((-1.6, -0.3, 2.98))}, shk=0.014)


def cabpair(t, yb=-0.60, yaw=0.0, x1=-1.98, x2=-1.24):
    """Both of them at a window of the cab (towards -y, or +y with yaw=180)."""
    sg = -1 if yaw == 0 else 1
    p, g = V((x1, yb, CZ)), V((x2, yb + sg * 0.12, CZ))
    e = sg * 1.22
    you = dict(root=p, yaw=yaw, lean=14, crouch=0.10, lid=0.08, beard=2, cap=1)
    you["hands"] = {s: (V((x1 - sg * k * 0.27, e, 2.14)), (k * 0.9, 0.5, -0.1), (-k * 0.8, -0.5, 0), (0, 0, -1)) for s, k in SIDES}
    you["grip"] = {"L": "relax", "R": "relax"}
    goat = dict(at=g, yaw=yaw, h=0.62, pitch=66, neck=0.26, reach=(0, -0.16, 0.0), head=(4, 0, 0), lid=0.36, tail=t * 5, cap=1)
    goat["feet"] = [V((x2 - sg * 0.16, e, 2.12)), V((x2 + sg * 0.16, e, 2.12)), None, None]
    return you, goat


def s8(t, d):  # slower... slower... stop
    c = CUTS_IN[8][0]
    # metres since the shot began: from 5 m/s to nothing at c + STOP
    T = c + STOP
    v0 = 4.6
    u = min(t, T)
    dist = v0 * (u - u * u / (2 * T))
    v = max(0.0, v0 * (1 - t / T))
    base = trk(-44)
    if t < c:
        cam = K.mix(V((1.55, -4.35, 1.05)), V((0.95, -3.95, 1.25)), ss(t, 0, c))
        return dict(cam=(cam, V((0.55, -0.9, 1.42)), 31, 3.2, V((0.9, -1.2, 1.6))), s=base + dist, v=v, dist=dist, lights={**DAY, "sdir": (0.25, -0.75, 0.55), "scol": "#ffd9a0"}, shk=0.006)
    j = t - T
    lur = 0.0 if j < 0 else math.exp(-j * 7) * math.sin(j * 22) * 1.0
    fw = bump(t, T + 0.03, 0.16)
    see = ss(j, 0.32, 0.46)
    you, goat = cabpair(t)
    ch = t * 2 * math.pi * 1.9
    st = ss(j, 0.0, 0.1)
    you.update(roll=-14 * fw + 5 * lur, head=(-4, 24 * (1 - see) * (1 - st) + 46 * see, -8 * fw), look=(0.35 * see + 0.2 * (1 - st), -0.1), wide=0.3 + 0.6 * st, brow=(0.3 + 0.5 * st, -0.3), mouth={"rest": 1 - st, "o": 0.8 * st}, lid=0.08 + blink(t, (c + 0.3, T + 0.85)))
    goat.update(roll=0, head=(4, -46 * see, 14 * fw), jaw=(0.25 + 0.25 * math.sin(ch)) * (1 - st), slide=math.cos(ch) * (1 - st), look=(-0.3 * see, 0), ears=(0.7 * st, 0.7 * st), brow=(0.7 * st, 0), lid=0.36 - 0.2 * st)
    cam = K.mix(V((-1.35, -4.75, 2.55)), V((-1.50, -4.45, 2.55)), ss(t, c, d)) + shake(t, T, 0.05)
    return dict(cam=(cam, V((-1.58, -1.2, 2.42)), 36, 3.6, V((-1.6, -1.3, 2.6))), you=you, goat=goat, s=base + dist, v=v, dist=dist, lights={**DAY, "sdir": (0.15, -0.75, 0.60), "scol": "#ffd9a0", "char": 13, "inl": 10, "inlat": V((-1.6, 0, 2.98))}, shk=0.004)


S_END = trk(-44) + 4.6 * (CUTS_IN[8][0] + STOP) / 2  # where it has stopped


def s9(t, d):  # night, all of a sudden
    c = CUTS_IN[9][0]
    dk = ss(t, DARK, DARK + 0.16)
    you, goat = cabpair(t)
    up = ss(t, DARK + 0.22, DARK + 0.45)
    L = {**DAY, "sdir": (0.15, -0.75, 0.60), "scol": "#ffd9a0", "sun": 3.6 * (1 - 0.985 * dk), "sky": K.mix(0.62, 0.17, dk), "char": K.mix(13, 17, dk), "inl": K.mix(10, 42, dk), "inlat": V((-1.6, 0, 2.98))}
    if t < c:
        sid = math.sin(t * 5.0) * (1 - ss(t, 0.75, 0.95))
        you.update(head=(-4 - 26 * up, 26 * sid * (1 - up), 0), look=(0.5 * sid, 0.7 * up), wide=0.3 + 0.7 * dk, brow=(0.3 + 0.7 * dk, -0.6 * dk), mouth={"rest": 1 - dk, "o": dk}, lid=0.08 + blink(t, (0.5, DARK + 0.12)))
        goat.update(head=(4 - 26 * up, -22 * sid, 0), look=(0, 0.6 * up), ears=(0.8 * dk, 0.8 * dk), lid=0.36 - 0.26 * dk, brow=(dk, 0), jaw=0.3 * up)
        cam = K.mix(V((-1.50, -4.45, 2.55)), V((-1.55, -3.95, 2.45)), ss(t, 0, c))
        return dict(cam=(cam, V((-1.58, -1.2, 2.44)), 36, 3.6, V((-1.6, -1.3, 2.6))), you=you, goat=goat, s=S_END, v=0.0, lights=L, shk=0.004)
    u = t - c
    you.update(head=(-34, 14, 0), look=(0.1, 0.8), wide=1, brow=(1, -0.8), mouth={"eek": 1}, lid=0.03)
    goat.update(head=(-30, 10, 0), look=(0, 0.8), ears=(-0.6, -0.6), lid=0.05, brow=(1, 0), jaw=0.9)
    dn = ss(u, 0.0, 1.45)
    key = V((1.0, -1.9, 2.3))
    e = key + V((0.10, -1.35, 2.35))  # only a hand is seen: the rest of her is out of the picture, on the left
    h = K.mix(e + V((1.6, -4.0, 9.0)), e, dn)
    girl = kneel(V((-1.2, -9.25, -7.45)) + (h - e), h, 0, crouch=0.0, lean=0, wig=0.12 * math.sin(t * 6), other=V((-6, -14, 0)))
    cam = K.mix(V((7.0, -2.2, 0.80)), V((6.6, -2.3, 0.85)), ss(t, c, d)) + shake(t, c + 1.25, 0.03)
    return dict(cam=(cam, K.mix(V((0.1, -1.9, 5.0)), V((-0.1, -1.7, 3.9)), dn), 22, 5.0, V((0.6, -1, 2.6))), you=you, goat=goat, girl=girl, s=S_END, v=0.0, lights={**L, "sky": 0.20, "sun": 0.9, "sdir": (0.6, -0.35, 0.75), "scol": "#ffc890", "char": 0, "fill": 150, "key": h}, shk=0.006)


def kneel(at, hand, turn=0.0, crouch=0.24, lean=38, head=(-6, 0, 0), wig=0.0, other=None, **kw):
    """The girl by the track. hand: where her right... her nearest hand goes (metres of the train)."""
    S = G.S20
    inv = Matrix.Rotation(-math.radians(turn), 4, "Z") @ Matrix.Translation(-V(at))
    q = (inv @ V(hand)) / S
    P = dict(root=V((0, 0, 0)), yaw=180, crouch=crouch, lean=lean, head=head, knees=0.4, lid=0.08, mouth={"smile": 1}, look=(0, -0.4))
    P["feet"] = {"L": (rel(Z3, 180, 0.10, 0.02, 0.0), 40), "R": (rel(Z3, 180, -0.10, 0.02, 0.0), 40)}
    sh = rel(Z3, 180, 0.12, 0.16, 0.44)
    dr = (q - sh).normalized()
    fw = V((-dr.x, -dr.y, dr.z))  # in her own axes (she looks along +y)
    P["hands"] = {"R": (q - dr * 0.05, (-0.8, 0.1, 0.5), fw + V((0, -0.2, -0.5 + wig)), (0, 0, -1)), "L": ((inv @ V(other)) / S if other is not None else rel(Z3, 180, 0.17, 0.22, 0.03), (0.8, 0.3, 0.2), (0.1, -0.8, -0.5), (0, 0, -1))}
    P["grip"] = {"R": "open", "L": "open"}
    P.update(kw)
    P["at"], P["turn"] = V(at), turn
    return P


def s10(t, d):  # a toy
    c1, c2 = CUTS_IN[10]
    L = {**DAY, "sun": 3.4, "sdir": (0.30, -0.45, 0.80), "sky": 0.70, "char": 0}
    tw = 1.1 * math.sin(t * 5.2)
    keyp = V((1.0, -1.55, 2.06))
    if t < c1:
        u = ss(t, -0.3, c1 + 0.2)
        girl = kneel(V((-1.2, -10.8, -0.4)), keyp + V((0.0, -0.8, 1.0)), 0, head=(6, 0, 4), look=(0, -0.6), mouth={"smile": 0.4, "laugh": 0.6})
        girl["grip"]["R"] = "grip"
        cam = K.mix(V((21, -14, 10)), V((26, -18, 14)), u)
        return dict(cam=(cam, V((-0.5, -2.2, 6.6)), 25, 11.0, V((0, -5, 6))), girl=girl, s=S_END, v=0.0, keyturn=tw, lights=L, shk=0.0)
    if t < c2:
        u = t - c1
        girl = kneel(V((-1.6, -11.6, -0.4)), keyp + V((0.1, -0.9, 1.1)), 0, lean=34, head=(10, -4, 5 * math.sin(t * 5.2)), look=(0.1, -0.5), mouth={"smile": 0.5, "grin": 0.5}, brow=(0.5, 0), lid=0.1 + blink(t, (c1 + 0.9,)))
        girl["grip"]["R"] = "grip"
        cam = K.mix(V((6.4, 9.6, 4.6)), V((5.4, 8.4, 4.9)), ss(u, 0, 1.5))
        you, goat = cabpair(t, 0.56, 180.0)
        you.update(head=(-20, 150 if False else 0, 0), wide=1, mouth={"o": 1}, brow=(1, -0.5))
        return dict(cam=(cam, V((-0.6, -5.0, 6.0)), 27, 9.0, V((-1, -7, 8))), girl=girl, you=you, goat=goat, s=S_END, v=0.0, keyturn=tw, lights={**L, "sdir": (0.45, 0.45, 0.75)}, shk=0.0)
    u = t - c2
    go = max(0.0, t - START)
    you, goat = cabpair(t, 0.56, 180.0, x1=-1.30, x2=-2.00)
    ch = t * 2 * math.pi * 1.9
    a = ss(u, 0.15, 0.35) * (1 - ss(u, 0.80, 0.98))  # get off?
    b = ss(u, 1.02, 1.22)
    j = bump(t, START + 0.06, 0.18)
    p = you["root"]
    you.update(head=(-4, 26 * a, 6 * b), look=(0.4 * a, -0.2 * a), brow=((0.9, 0.1), (0.2, 0.3)) if b < 0.5 else (0.9, -0.3), mouth={"smirk": 1 - b, "grin": b}, lid=0.10 + blink(t, (c2 + 0.95, START + 0.5)), roll=10 * j, shrug=0.035 * b)
    lh, rh = you["hands"]["L"], you["hands"]["R"]
    you["hands"]["L"] = (K.mix(K.mix(V(lh[0]), V((-1.62, 1.72, 2.42)), a), V((-1.60, 1.46, 2.42)), b), (0.8, 0.4, -0.4), K.mix(K.mix(V(lh[2]), V((0.1, -0.8, -0.7)), a), V((0.6, -0.6, 0.3)), b), K.mix(V((0, 0, -1)), V((0, 0, 1)), b))
    you["hands"]["R"] = (K.mix(V(rh[0]), V((-0.96, 1.46, 2.42)), b), (-0.8, 0.4, -0.4), K.mix(V(rh[2]), V((-0.6, -0.6, 0.3)), b), K.mix(V((0, 0, -1)), V((0, 0, 1)), b))
    you["grip"] = {"L": "point" if a > 0.4 else "open" if b > 0.3 else "relax", "R": "open" if b > 0.3 else "relax"}
    _ = p
    goat.update(head=(4, 30 * ss(u, 0.5, 0.7) * (1 - ss(u, 1.3, 1.5)), -6 * j), jaw=0.25 + 0.25 * math.sin(ch), slide=math.cos(ch), look=(0.2, 0), lid=0.36 + 0.5 * blink(t, (c2 + 1.5,), 0.14), ears=(0.5 * j, 0.5 * j))
    girl = kneel(V((-2.8, -14.5, -13.2)), V((1.5, -8, 1.0)), 0, crouch=0.0, lean=16, head=(-2, 0, 7), look=(-0.05, 0.05), mouth={"smile": 0.4, "grin": 0.6}, brow=(0.6, 0), lid=0.08 + blink(t, (c2 + 0.55, c2 + 2.0)))
    s = S_END + 1.5 * go * go
    cam = K.mix(V((-1.52, 5.00, 2.62)), V((-1.60, 4.50, 2.60)), ss(t, c2, d))
    return dict(cam=(cam, V((-1.62, 1.1, 2.50)), 33, 5.5, V((-1.6, 1.3, 2.6))), you=you, goat=goat, girl=girl if go < 0.6 or True else None, s=s, v=3.0 * go, dist=1.5 * go * go, girlback=go, keyturn=tw * (1 - ss(t, START - 0.3, START)), lights={**L, "sdir": (0.45, 0.55, 0.70), "char": 14, "inl": 8, "inlat": V((-1.6, 0, 2.98))}, shk=0.006 + 0.01 * (go > 0))


FN = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]


def animate(r, who, cam, only=None):
    B = K.Bake()
    you, goat, girl = who["you"], who["goat"], who["girl"]
    cuts = set()
    vis = lambda o, f, on_: B.put(o, "hide_render", f, 0.0 if on_ else 1.0)  # noqa: E731
    up = V((0, 0, 1))
    away = dict(root=FAR, yaw=0)
    lo = r["loco"]
    nt = r["world_"]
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
            ST.aim(B, cam, f, loc, tgt, lens, fstop, foc, s.get("shk", 0.004), FPS)
            # the country goes by
            dist = s["s"]
            B.put(r["world"], "rotation_euler", f, (0, 0, -dist / R))
            # the train
            ref = AT[s.get("ref", "loco")]
            for q in ORDER:
                g = r[q] if isinstance(q, str) else r["cars"][q]
                sp = s.get("at", {}).get(q, AT[q] - ref)
                p, an = G.arc(sp)
                B.put(g["root"], "location", f, p)
                B.put(g["root"], "rotation_euler", f, (0, 0, an))
                if "near" in g:
                    vis(g["near"], f, q not in s.get("open", ()))
            for w, rr, k in lo["wheels"] + r["wheels"]:
                B.put(w, "rotation_euler", f, (0, (dist / rr) * (1 if k < 0 else -1), 0 if k < 0 else math.pi))
            for q, o in enumerate(lo["rods"]):
                ph = dist / 0.60 + q * math.pi / 2
                B.put(o, "location", f, (0.34 * math.cos(ph), 0, 0.90 - 0.34 * math.sin(ph)))
            B.put(lo["key"], "rotation_euler", f, (0, s["keyturn"] if "keyturn" in s else -dist * 0.22, 0))
            # steam
            lp, la = G.arc(AT["loco"] - ref)
            ch = lp + V((1.85 * math.cos(la), 1.85 * math.sin(la), 3.85))
            sv = s["v"]
            T = 1.7
            for q, o in enumerate(r["steam"]):
                age = (t + 3.7 * i + q * T / 16) % T
                e = age / T
                on = i not in (1, 3, 4, 9, 10) and sv > 0.4 and not (i == 5 and t > CUTS_IN[5][0])
                back, _ = G.arc(-sv * age * 0.92 + AT["loco"] - ref + 1.85, 0.25 * math.sin(q * 2.4) * e, ch.z + (1.7 if sv > 3 else 3.2) * (1 - math.exp(-2.4 * e)))
                sz = (0.24 + 0.95 * e) * ss(e, 0, 0.08) * (1 - ss(e, 0.80, 1.0)) + 0.001
                B.put(o, "location", f, back if on else FAR)
                B.put(o, "scale", f, (sz,) * 3)
                B.put(o, "rotation_euler", f, (0.4 * q, e * 2 + q, 0.7 * q))
            for o in r["tender"]["root"].children_recursive:
                if o.type == "MESH" and i == 2:
                    vis(o, f, not s.get("tender_open"))
            known = i > 9 or i == 9 and t >= CUTS_IN[9][0]  # until then it is just a country
            for o in r["room"] + r["late"]:
                vis(o, f, known)
            for o in r["round"]:
                vis(o, f, not known)
            for o in r["treesout"]:
                vis(o, f, i != 4)
            for o in girl.hroot.children_recursive:
                if o.type != "EMPTY":
                    vis(o, f, i == 10)  # in shot 9 only her hand is known
            vis(r["hills"][0], f, not (i == 10 and t < CUTS_IN[10][0]))  # it was in front of the camera
            # who
            st = s.get("you") or away
            you.pose(B, f, st)
            if st.get("fix"):  # something that depends on where his head is
                s["spy"] = st["fix"](you)
                you.pose(B, f, st)
            you.extras(B, f, st)
            goat.pose(B, f, s.get("goat"))
            gq = s.get("girl")
            girl.pose(B, f, gq or away)
            if gq:
                p = V(gq["at"])
                if s.get("girlback"):  # she stays with the country
                    M = Matrix.Translation(G.C) @ Matrix.Rotation(-s["dist"] / R, 4, "Z") @ Matrix.Translation(-G.C)
                    girl.place(B, f, M @ p, math.degrees(-s["dist"] / R))
                else:
                    girl.place(B, f, p, gq["turn"])
            else:
                girl.place(B, f, FAR)
            # things
            q = s.get("lever")
            B.put(r["lever"], "location", f, q[0] if q else FAR)
            B.put(r["lever"], "rotation_euler", f, q[1] if q else Z3)
            B.put(r["leverb"], "location", f, s.get("leverb") or FAR)
            q = s.get("stool")
            B.put(r["stool"], "location", f, q[0] if q else FAR)
            B.put(r["stool"], "scale", f, (1, 1, q[1]) if q else (1, 1, 1))
            e = s.get("eat")
            for k, o in enumerate(r["tickets"]):
                if e and k < 3 and e["tick"][k][2] < 0.98:
                    p0, tl, u = e["tick"][k]
                    B.put(o, "location", f, K.mix(p0, goat.mouth, u))
                    B.put(o, "rotation_euler", f, (-0.2, tl + 1.5 * u, 0))
                    B.put(o, "scale", f, (1 - 0.5 * u,) * 3)
                else:
                    B.put(o, "location", f, FAR)
            if e and e["map"][1] > 0.02 and e["map"][2] < 0.98:
                m0, sh, mp = e["map"]
                B.put(r["map"], "location", f, K.mix(m0, goat.mouth + V((-0.02, 0, 0)), mp) + V((0, 0, -0.3 * (1 - sh))))
                B.put(r["map"], "rotation_euler", f, (-0.35, -0.5 * mp, 0.5 * mp))
                B.put(r["map"], "scale", f, (1 - 0.82 * mp, 1, sh * (1 - 0.70 * mp)))
            else:
                B.put(r["map"], "location", f, FAR)
            if e and e["scarf"][0]:
                A_, C_ = you.headpos + V((0.10, -0.12, -0.27)), goat.mouth + V((0, -0.01, 0.0))
                mid = (A_ + C_) / 2 + V((0, -0.03, -0.16 * (1 - e["scarf"][1])))
                pts = [A_ * (1 - w) ** 2 + mid * 2 * w * (1 - w) + C_ * w * w for w in [k / 6 for k in range(7)]]
            for k, o in enumerate(r["scarf"]):
                if e and e["scarf"][0]:
                    pa, q, ln = CA.bone(None, pts[k], pts[k + 1])
                    B.put(o, "location", f, pa)
                    B.put(o, "rotation_quaternion", f, q)
                    B.put(o, "scale", f, (1, 1, ln * 1.04))
                else:
                    B.put(o, "location", f, FAR)
            for o, q in zip([*r["case"], r["chair"]], [*(s.get("cases") or (None, None)), s.get("chair")], strict=True):
                B.put(o, "location", f, q[0] if q else FAR)
                B.put(o, "rotation_euler", f, q[1] if q else Z3)
                B.put(o, "scale", f, (q[2],) * 3 if q else (1, 1, 1))
            if s.get("capat"):  # between its teeth
                B.put(r["cap"], "location", f, goat.mouth + V((-0.11, 0, -0.02)))
                B.put(r["cap"], "rotation_euler", f, (0.25, 0.3, math.radians(-80)))
                B.put(r["cap"], "scale", f, (0.205,) * 3)
            else:
                B.put(r["cap"], "location", f, FAR)
            q = s.get("spy")
            B.put(r["spy"], "location", f, q[0] if q else FAR)
            B.put(r["spy"], "rotation_quaternion", f, up.rotation_difference(q[1]) if q else (1, 0, 0, 0))
            # the fire
            fi = s.get("fire", 0.0)
            B.put(lo["door"], "rotation_euler", f, (0, 0, math.radians(118 if fi else 0)))
            for k, o in enumerate(lo["flames"]):
                w = fi * (0.75 + 0.5 * abs(math.sin(t * (9 + 1.7 * k) + k * 2.1)))
                B.put(o, "scale", f, (0.8 + 0.4 * fi, 0.8 + 0.4 * fi, max(0.02, 1.25 * w)))
            B.put(r["fire"], "location", f, V((-0.98, -0.12, 1.78)) if fi else FAR)
            B.put(r["fire"].data, "energy", f, 70 * fi * (0.85 + 0.15 * math.sin(t * 31) * math.sin(t * 17)) if fi else 0)
            BL.cloud(B, r["dust"], f, t, s.get("dust"), FAR)
            # light
            L = s["lights"]
            B.put(r["sun"].data, "energy", f, L["sun"])
            B.put(r["sun"].data, "color", f, K.lin(L["scol"]))
            B.put(r["sun"], "rotation_euler", f, V(L["sdir"]).to_track_quat("Z", "Y").to_euler())
            B.put(nt, 'nodes["Background"].inputs[1].default_value', f, L["sky"])
            B.put(r["inl"], "location", f, L.get("inlat", V((0, 0, 2.80))) if L.get("inl") else FAR)
            B.put(r["inl"].data, "energy", f, L.get("inl", 0))
            kp = V(L.get("key", foc))
            c = (V(loc) - kp).normalized()
            sd = V((-c.y, c.x, 0))
            for nm, dq, pw in (("char", c * 1.3 + sd * -0.8 + V((0, 0, 0.6)), L.get("gchar", L.get("char", 5))), ("fill", c * 2.6 + sd * 1.8 + V((0, 0, 1.2)), L.get("fill", 0))):
                B.put(r[nm], "location", f, kp + dq)
                B.put(r[nm], "rotation_euler", f, dq.to_track_quat("Z", "Y").to_euler())
                B.put(r[nm].data, "energy", f, pw)
    B.write(cuts)
