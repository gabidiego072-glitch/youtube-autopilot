"""The eight beats of "100 días de polizón en un barco pirata", frame by frame."""

from __future__ import annotations

import json
import math
from pathlib import Path

from film3d.bunker.shots import pose_mouse, rel, shake
from film3d.escondite.shots import blink
from film3d.faro import tower as F
from film3d.lib import kit as K
from film3d.lib import studio as ST
from film3d.pirata import ship as W

V, ss, FAR, H, D, BAR, WHEEL = K.V, K.ss, W.FAR, W.H, W.D, W.BAR, W.WHEEL
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.75, 1.15, 1.20, 1.25, 1.25, 1.45, 1.20, 1.70]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {0: (2.35,), 1: (1.80,), 7: (2.10,)}
SIDES = (("L", 1), ("R", -1))
NAMES = ("you", "big", "slim", "old")

DUSK = dict(hor="#ff8a5a", zen="#4a3a98", sky=0.85, cloud="#ff9a90", key=1500, keyc="#ffd0b0", stars=0, sun=2.8, sunc="#ffb070", sund=(0.55, -0.75, 0.35))
DAWN = dict(hor="#ffc79a", zen="#4f98e0", sky=1.0, cloud="#ffe0d0", key=900, keyc="#ffe8d0", stars=0, sun=3.4, sunc="#ffdca8", sund=(-0.55, -0.80, 0.55))
HOLD = dict(hor="#1c2c5a", zen="#070d24", sky=0.10, cloud="#1c2c5a", key=0, keyc="#ffffff", stars=0, sun=0.0, sunc="#ffffff", sund=(0, 0, 1))


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


def deck(x):
    return D + W.sheer(x) * 0.7


def rim(i, k, yaw=0, a=0.62):
    """A hand holding the edge of barrel i."""
    g = math.radians(yaw)
    x, y = k * 0.44 * math.sin(a), -0.44 * math.cos(a)
    p = BAR[i] + V((x * math.cos(g) - y * math.sin(g), x * math.sin(g) + y * math.cos(g), W.RIM + 0.055))
    return (p, (k * 0.9, 0.3, -0.3), (k * 0.2, -0.9, -0.25), (0, 0, -1))


def inside(i, dz, **kw):
    """Somebody in barrel i, dz above or below the floor (the barrel hides the rest)."""
    q = dict(root=BAR[i] + V((0, 0.03, dz)), yaw=0, lean=0)
    q.update(kw)
    return q


def rims(q, i):
    q["hands"] = {s: rim(i, k, q["yaw"]) for s, k in SIDES}
    q["grip"] = {"L": "grip", "R": "grip"}
    return q


def hang(t, a=5.0):
    return a * math.sin(t * 2.0)


def s0(t, d):  # somebody walks by... and somebody looks at you
    c = CUTS_IN[0][0]
    if t < c:
        dn = ss(t, 0.45, 0.70) * (1 - ss(t, 1.65, 1.90))
        lk = K.keys(t, [(0, 0.9), (0.35, 0.9), (0.55, 0), (1.55, 0), (1.75, -0.9), (2.05, -0.9), (2.2, 0.6)])
        you = rims(inside(0, -0.46 - 0.10 * dn, head=(-2, 16 * lk, 0), look=(0.8 * lk, 0.1), wide=1, lid=0.03 + blink(t, (1.15,)), brow=(1, -0.5), mouth={"eek": 1 - dn, "o": dn}), 0)
        cam = K.mix(H + V((-0.55, -3.55, 1.75)), H + V((-0.15, -2.75, 1.60)), ss(t, 0, c))
        sh = (K.mix(1.05, -2.1, t / 1.9), 0.55 + 0.10 * abs(math.sin(t * 6.6)), 1.02, 0.25 + 0.15 * math.sin(t * 6.6), 0.86)
        ms = dict(at=BAR[1] + V((-0.05, -0.12, 1.03)), yaw=-35, head=(0, -30 + 60 * ss(t, 0.3, 1.5)), arms=(-0.4 - 1.8 * bump(t, 0.6, 0.5), -0.4 - 1.8 * bump(t, 0.6, 0.5)), hat=True)
        return dict(cam=(cam, H + V((0.0, 0.3, 1.50)), 36, 4.0, BAR[0] + V((0, 0, 1.2))), you=you, lidon=("you",), mouse=ms, shadow=sh, light=HOLD, lamps=dict(lant=34, moon=60, back=60, char=30, wall=26), gain=2.6, hang=hang(t))
    u = t - c
    up = K.spring(u, 0.18, 0.45, 0.9)
    seen = ss(u, 0.62, 0.78)
    you = rims(inside(0, -0.40, yaw=22 * seen, head=(0, -14 + 52 * seen, 0), look=(-0.4 + 1.1 * seen, 0), wide=0.4 + 0.6 * seen, lid=0.04, brow=(0.6 + 0.4 * seen, -0.5 * seen), mouth={"worry": 1 - seen, "eek": seen}), 0)
    big = inside(1, -1.10 + 0.52 * up, yaw=-24, head=(0, -44, 0), look=(-0.6, 0), wide=1, lid=0.02 + blink(u, (0.95, 1.22)), brow=(1, 0.2), mouth={"smile": 1})
    cam = K.mix(H + V((0.50, -2.95, 1.62)), H + V((0.52, -2.40, 1.52)), ss(u, 0, d - c))
    ms = dict(at=BAR[0] + V((-0.62, -0.75, 0.0)), yaw=0, arms=(-0.4, -0.4), hat=True)
    return dict(cam=(cam, H + V((0.60, 0.1, 1.22)), 34, 3.6, BAR[0] + V((0.5, 0, 1.2))), you=you, big=big, lidon=("big",), mouse=ms, light=HOLD, lamps=dict(lant=34, moon=60, back=60, char=24, wall=10), gain=2.6, hang=hang(t))


TIP = V((0.90, -5.25, D + 1.03))


def s1(t, d):  # what would happen
    c = CUTS_IN[1][0]
    a = t * 1.25
    w = math.sin(t * 9)
    po = bump(t, 1.02, 0.22) + bump(t, 2.35, 0.22)
    root = TIP + V((0, 0, 0.13 * po))
    you = dict(root=root, yaw=-6 * w, lean=-7 + 5 * w + 10 * po, roll=9 * math.sin(t * 7), crouch=0.05, head=(14, 10 * w, 0), look=(0, -0.7), wide=1, lid=0.03, brow=(1, -0.6), mouth={"eek": 1 - po, "yell": po})
    you["hands"] = {s: (rel(root, 0, k * 0.62, 0.10 * w * k, 1.45 + 0.22 * w * k), (k * 0.3, 0.6, -0.5), (k, 0, 0.35), (0, 0, -1)) for s, k in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    you["feet"] = {s: (root + V((k * 0.09, 0.02, 0.0)), 0) for s, k in SIDES}
    fins = []
    for i in range(3):
        q = -a + i * 2.094
        fins.append((V((0.9 + 1.75 * math.cos(q), -6.0 + 1.55 * math.sin(q), 0.18 + 0.05 * math.sin(3 * t + i))), q + math.pi))
    sw = (root + V((-0.03, 0.24 - 0.10 * po, 1.10)), (0.12 + 0.04 * w, 0, 0.10))
    rg = tuple((f[0].x, f[0].y, 0.35, 0.28, 0.5) for f in fins)
    base = dict(you=you, fins=fins, sword=sw, plank=1, rings=rg, amp=0.55, light=DUSK, lamps=dict(char=9))
    if t < c:
        cam = K.mix(V((4.6, -8.6, D + 1.35)), V((3.9, -8.2, D + 1.75)), ss(t, 0, c))
        return dict(base, cam=(cam, TIP + V((-0.25, 0.35, -0.35)), 31, 5.0, TIP + V((0, 0, 1.4))), mouse=dict(on="you", yaw=0, arms=(-2.4, -2.4), hat=True))
    u = t - c
    cam = K.mix(TIP + V((-0.15, 0.95, 3.7)), TIP + V((0.0, 0.75, 3.3)), ss(u, 0, d - c))
    return dict(base, cam=(cam + shake(t, 2.30, 0.03), TIP + V((0.05, -0.95, -0.6)), 25, 5.0, TIP + V((0, 0, 1.4))), mouse=dict(on="you", yaw=0, arms=(-2.4, -2.4), hat=True))


GRAB = 1.55


def s2(t, d):  # dinner for one, or two
    g, aw = ss(t, GRAB - 0.75, GRAB), ss(t, GRAB + 0.04, GRAB + 0.42)
    n = ss(t, GRAB + 0.55, GRAB + 0.72)
    bt = bump(t, GRAB + 0.42, 0.24)
    ch = BAR[0] + V((0.34, -0.34, 1.34)) + V((-0.05, 0, 0.02)) * math.sin(t * 5)
    you = inside(0, -0.24, yaw=14, lean=3 + 8 * bt, head=(-6 + 12 * bt + 10 * n, 10 + 14 * n, -4), look=(0.3 * n, -0.7 * n), lid=0.92 * (1 - n) + 0.04, wide=n, brow=(0.7 + 0.3 * n, -0.7 * n), mouth={"smile": 1 - bt - n if bt + n < 1 else 0, "wow": bt, "worry": n})
    you["hands"] = {s: (ch + V((k * 0.13 + 0.02, 0.07, -0.09)), (k, 0.4, -0.5), (-k * 0.2, -0.7, 0.35), (-k * 0.5, 0, 0.8)) for s, k in SIDES}
    you["grip"] = {"L": "relax", "R": "relax"}
    up = ss(t, 0.30, 0.65) * (1 - ss(t, GRAB + 0.35, GRAB + 0.75))
    big = inside(1, -0.98 + 0.68 * up, yaw=-26, roll=-9 * g * (1 - aw), head=(0, -26, 0), look=(-0.8, -0.3), wide=0.3, lid=0.18, brow=(0.7, 0.35), mouth={"grin": 1})
    p1 = BAR[1] + V((-0.26, -0.22, 1.30))
    ho = K.mix(p1, ch + V((0.17, 0.01, 0.03)), g) if t < GRAB else K.mix(ch + V((0.17, 0.01, 0.03)), BAR[1] + V((-0.02, -0.12, 0.72)), aw)
    big["hands"] = {"R": (ho, (-0.4, 0.3, 0.6), (-1, -0.3, -0.1), (0, 0, -1)), "L": rim(1, 1, -26)}
    big["grip"] = {"R": "open" if t < GRAB - 0.02 else "grip", "L": "grip"}
    if up < 0.05:
        big = None
    cq = (ch, (0, 0, 0.35)) if t < GRAB else (ho + V((-0.16, 0, -0.03)), (0.3 * aw, 0.5 * aw, 0.35))
    if aw > 0.96:
        cq = None
    cam = K.mix(H + V((0.42, -2.95, 1.70)), H + V((0.40, -2.45, 1.62)), ss(t, 0, d))
    ms = dict(at=BAR[1] + V((-0.62, -0.42, 0)), yaw=0, arms=(-0.4, -0.4), hat=True)
    return dict(cam=(cam, H + V((0.55, 0.1, 1.28)), 34, 3.4, BAR[0] + V((0.3, -0.1, 1.3))), you=you, big=big, lidon=("big",) if big else (), mouse=ms, cheese=cq, beard=0, light=HOLD, lamps=dict(lant=46, moon=60, back=50, char=26, wall=14), gain=2.6, hang=hang(t))


def s3(t, d):  # the captain
    up = ss(t, 0.15, 1.35)
    hk = ss(t, 1.75, 2.10)
    dn = ss(t, 2.55, 2.85)
    k = 1.0 + 0.55 * ss(t, 0.1, 2.6)
    sh = (0.95 - 0.80 * up, -0.95 + 0.65 * up - 0.10 * hk, k, 0.35 - 0.95 * hk + 0.16 * math.sin(t * 9) * hk, 0.88)
    no = ss(t, 1.25, 1.50)
    you = rims(inside(0, -0.44 - 0.62 * dn, head=(-4 - 6 * no, 0, 0), look=(0, 0.2 + 0.7 * no), wide=0.3 + 0.7 * no, lid=0.12 * (1 - no) + 0.02 + blink(t, (0.7,)), brow=(0.5 + 0.5 * no, -0.6 * no), mouth={"smile": 1 - no, "eek": no}, beard=1), 0)
    if dn > 0.5:
        you.pop("hands")
        you.pop("grip")
    tr = 0.004 * math.sin(t * 60) * no
    cam = K.mix(H + V((0.35, -3.15, 1.35)), H + V((0.12, -3.55, 1.25)), ss(t, 0, d))
    ms = dict(on="lid", yaw=0 + 175 * ss(t, 0.95, 1.2) * (1 - ss(t, 1.7, 1.85)), head=(-14 * no, 0), arms=(-0.4 - 2.0 * ss(t, 1.75, 1.9), -0.4 - 2.0 * ss(t, 1.75, 1.9)), hat=True, dx=tr)
    return dict(cam=(cam, H + V((0.05, 0.4, 1.66)), 33, 5.0, BAR[0] + V((0, 0, 1.2))), you=you, lidon=("you",), mouse=ms, shadow=sh, beard=1, light=HOLD, lamps=dict(lant=22, moon=70, back=40, char=26, wall=60), gain=2.6, hang=hang(t, 9))


KN = (0.18, 0.48, 0.78)
OP = 1.12


def s4(t, d):  # knock, knock, knock
    jo = sum(bump(t, a + 0.05, 0.10) for a in KN)
    op = ss(t, OP, OP + 0.28)
    pk = ss(t, 2.05, 2.25)
    tr = 0.006 * math.sin(t * 62) * op
    you = inside(0, -1.15 + 0.53 * ss(t, OP - 0.05, OP + 0.25), yaw=0, lean=-4, head=(-30, 0, 0), look=(0, 0.35), lid=(1 - 0.9 * pk, 1.0) if t > OP + 0.42 else 0.03, wide=1, brow=(1 if t < OP + 0.42 else -0.1 + 0.8 * pk, -0.6), mouth={"eek": 1}, beard=1)
    you["root"] += V((tr, 0.02, 0))
    you["hands"] = {s: (BAR[0] + V((k * 0.20 + tr, -0.26, 0.97)), (k * 0.5, 0.2, -0.8), (-k * 0.25, 0.1, 1), (0, 1, 0)) for s, k in SIDES}
    you["grip"] = {"L": "grip", "R": "grip"}
    ld = (BAR[0] + V((0.10 * op, 0, 1.02 + 0.085 * jo + 2.4 * op)), 0.05 * jo, 0.5 * op)
    cam = K.mix(H + V((0.25, -2.05, 2.25)), H + V((0.06, -1.35, 2.05)), ss(t, OP - 0.2, d))
    x = ss(t, OP + 0.2, OP + 0.55)
    ms = dict(at=BAR[0] + V((-0.70, -0.42, 0)), yaw=30, arms=(-0.4, -0.4), hat=True)
    return dict(cam=(cam, K.mix(BAR[0] + V((0, 0, 0.88)), BAR[0] + V((0, -0.02, 1.10)), op), 37, 3.2, BAR[0] + V((0, -0.1, 1.05))), you=you, lid0=ld, mouse=ms, beard=1, light=HOLD, lamps=dict(lant=30 - 14 * x, moon=70, back=40, char=8 + 12 * op, wall=10), gain=2.6, hang=hang(t, 9))


PER = BAR[2] + V((0.12, -0.02, 1.02))


def s5(t, d):  # behold
    dn = ss(t, 0.35, 0.95)
    ra = K.spring(t, 0.98, 0.35, 0.8) * (1 - ss(t, 1.62, 1.80))
    dr = ss(t, 1.70, 1.80) * (1 - ss(t, 2.28, 2.42))
    wn = 0.75 * ra + 0.10 * math.sin(t * 26) * ra
    hp = ss(t, 0.62, 0.98)  # up from behind the barrel
    at = K.mix(PER + V((-0.10, 0.74, -1.35)), PER, hp) + V((0, 0, 0.42 * math.sin(math.pi * hp)))
    wn += 0.6 * (0.5 + 0.5 * math.sin(t * 40)) * (t > 0.55) * (1 - ss(t, 0.95, 1.05))
    pr = dict(at=at, yaw=62 - 34 * ss(t, 1.85, 2.0), s=1.18, lean=-14 * ra, head=(-14 * ra + 14 * dr, 0, 12 * dr), beak=ra * (0.7 + 0.3 * math.sin(t * 30)) + 0.6 * bump(t, 2.5, 0.2), wing=(wn, wn + 0.8 * ss(t, 2.24, 2.34) * (1 - ss(t, 2.44, 2.55))), hat=(0.95 * dr, 5 * math.sin(t * 6)), blink=0.10 + 0.8 * bump(t, 2.55, 0.12))
    no = ss(t, 1.02, 1.18)
    q2 = ss(t, 1.80, 1.95)
    you = rims(inside(0, -0.36, yaw=-34, head=(-4 * no, -26, 6 * q2), look=(-0.5, 0.1), wide=1 - 0.6 * q2, lid=0.04 + 0.22 * q2 + blink(t, (2.05,)), brow=((1 - 1.1 * q2, 0.2 * q2), (1, 0)), mouth={"eek": 1 - no, "o": no * (1 - q2), "worry": q2}, beard=1), 0)
    sh = (-1.30, -0.35 + 0.05 * math.sin(t * 5), 1.42 - 0.16 * dn, -0.2 + 0.5 * ra, 0.80)
    cam = K.mix(H + V((0.25, -2.75, 1.75)), H + V((-0.28, -2.25, 1.62)), dn)
    tg = K.mix(H + V((-1.00, 1.6, 2.15)), H + V((-0.52, 0.1, 1.42)), dn)
    ms = dict(on="lid", yaw=-50, head=(0, 0), arms=(-0.4 - 2 * no, -0.4 - 2 * no), hat=True)
    ms = dict(ms, at=BAR[1] + V((-0.1, -0.1, 1.03)))
    ms.pop("on")
    return dict(cam=(cam + shake(t, 1.0, 0.02), tg, 28, 3.6, K.mix(H + V((-1, 2, 2)), PER + V((0.3, -0.1, 0.4)), dn)), you=you, lid0=(BAR[0] + V((0.62, -0.50, 0.48)), 1.32, 0.15), parrot=pr, mouse=ms, shadow=sh, beard=1, light=HOLD, lamps=dict(lant=34, moon=60, back=60, char=16, wall=40), gain=2.6, hang=hang(t, 7))


POPS = ((1, "big", 0.22), (2, "slim", 0.52), (3, "old", 0.82))
PT = 1.85


def s6(t, d):  # surprise
    pt = ss(t, PT, PT + 0.18)
    la = 1 - pt
    tu = K.keys(t, [(0.2, 0), (0.32, 40), (0.52, 40), (0.64, -38), (0.82, -38), (0.94, 20), (1.7, 0)])
    you = inside(0, -0.30, yaw=0.4 * tu, head=(-2, 0.7 * tu, 0), look=(tu / 60, 0), wide=1 - 0.5 * pt, lid=0.04 + blink(t, (1.45, 2.5)), brow=(1, -0.2), mouth={"wow": 1 - pt, "grin": pt}, beard=2)
    gi = ss(t, 2.35, 2.55)
    you["hands"] = {"R": (K.mix(rim(0, -1)[0], BAR[0] + V((-0.07, -0.30, 1.16)), gi), (-0.9, 0.3, -0.4), (0.7, 0.4, 0.3), None), "L": rim(0, 1)}
    you["grip"] = {"R": "point" if gi > 0.4 else "grip", "L": "grip"}
    out = dict(you=you)
    lids = {}
    for j, (i, nm, a) in enumerate(POPS):
        up = K.spring(t, a, 0.42, 0.85)
        b = 0.05 * abs(math.sin((t - a) * 6.5)) * (t > a + 0.4) * la
        q = inside(i, -1.15 + 0.93 * up + b, yaw=(-14, 14, -4)[j], head=(-4, (-22, 24, 0)[j] * pt, 5 * math.sin(t * 7 + j)), look=((-0.5, 0.5, -0.2)[j] * pt, (0, 0, -0.5)[j] * pt), wide=0.4, lid=0.06 + blink(t, (1.2 + 0.3 * j,)), brow=(0.9, 0.1), mouth={"laugh": la * 0.9 + 0.1, "grin": pt * 0.9})
        o = BAR[i] + V((0, 0, 0))
        wv = math.sin(t * 11 + 2 * j)
        q["hands"] = {s: (K.mix(o + V((k * (0.42 + 0.06 * wv), -0.10, 1.86 + 0.05 * wv + 0.4 * (up - 1))), rim(i, k)[0], pt), (k * 0.8, 0.3, -0.3), (k * 0.2, -0.1 - 0.7 * pt, 1 - 1.2 * pt), None) for s, k in SIDES}
        q["grip"] = {"L": "open", "R": "open"}
        if pt > 0.05:  # all of them point at you
            s, k = (("R", -1), ("L", 1), ("R", -1))[j]
            goal = BAR[0] + V((0, -0.05, 1.32 + (0.5 if j == 2 else 0)))
            sh = o + V((k * 0.2, 0, 1.12))
            dr_ = (goal - sh).normalized()
            q["hands"][s] = (K.mix(q["hands"][s][0], sh + dr_ * 0.44, pt), (k * 0.3, 0.6, -0.6), tuple(dr_), (0, 0, -1))
            q["grip"] = {"L": "grip", "R": "grip"}
            q["grip"][s] = "point"
        if i == 1 and pt < 0.05:
            out["cheese"] = (q["hands"]["L"][0] + V((0.03, -0.06, 0.13)), (0.2 * wv, -0.7, 0.5))
            q["grip"]["L"] = "grip"
        elif i == 1:
            out["cheese"] = (K.mix(q["hands"]["L"][0] + V((0.03, -0.06, 0.13)), BAR[1] + V((0.26, -0.30, 1.10)), pt), (0, 0, 0.5))
        out[nm] = q
        x = max(0, t - a - 0.02)
        lids[i] = (BAR[i] + V(((0.75, -0.9, 0.15)[j] * x, -0.25 * x, 1.02 + 4.6 * x - 3.2 * x * x)), 3.2 * x, (1.5, -1.7, 0.6)[j] * x)
    pr = dict(on=1, yaw=8 * math.sin(t * 3), s=1.05, head=(0, -0.8 * tu, 0), beak=0.5 + 0.5 * math.sin(t * 24) if t < 1.6 else 0.7 * bump(t, 2.7, 0.3), wing=(0.6 * (1 - pt) + 0.12 * math.sin(t * 28), 0.6 * (1 - pt) + 0.12 * math.sin(t * 28)), hat=(0.10, 6 * math.sin(t * 7)), blink=0.1)
    if t > PT + 0.9:
        pr["wing"] = (0.05, 0.05)
    cam = K.mix(H + V((0.05, -3.45, 1.62)), H + V((0.02, -4.05, 1.80)), ss(t, 0, 1.2)) + V((0, 0.30, -0.03)) * ss(t, PT, d)
    ms = dict(at=BAR[0] + V((-0.62, -0.75, 0)), yaw=0, arms=(-2.4 * la - 0.4, -2.4 * la - 0.4), hat=True, bob=0.05 * abs(math.sin(t * 8)) * la)
    out.update(cam=(cam, H + V((0.02, 0.2, 1.50)), 32, 5.0, BAR[0] + V((0, 0, 1.3))), lidpos=lids, lid0=(BAR[0] + V((0.62, -0.50, 0.48)), 1.32, 0.15), parrot=pr, mouse=ms, beard=2, light=HOLD, lamps=dict(lant=75, moon=60, back=90, char=16, wall=60), gain=2.6, hang=hang(t, 10))
    return out


CREW = (("you", -5.75, -0.86), ("big", -6.25, 0.92), ("slim", -6.75, -0.38), ("old", -6.85, 0.38))
HATF = 1.75


def s7(t, d):  # nobody
    c = CUTS_IN[7][0]
    out = {}
    if t < c:
        no = ss(t, 1.50, 1.68)
        pn = ss(t, 0.62, 0.82) * (1 - no)
        for j, (nm, x, y) in enumerate(CREW):
            root = V((x, y, deck(x)))
            lk = (28, -30, 12, -14)[j]
            q = dict(root=root, yaw=90, lean=4, crouch=0.02, head=(4, lk * (1 - pn) + (24, -28, -20, 20)[j] * pn * (1 if j % 2 else 1), 3 * math.sin(t * 5 + j)), look=((0.5, -0.5, 0.2, -0.2)[j], -0.3 * (1 - pn)), wide=0.5 + 0.5 * no, lid=0.06 + blink(t, (0.35 + 0.2 * j,)), brow=(0.7 + 0.3 * no, -0.5 * no), mouth={"smile": 1 - pn - no if pn + no < 1 else 0, "o": pn, "eek": no}, beard=2)
            s, k = (("L", 1), ("R", -1), ("L", 1), ("R", -1))[j]  # each points at the next one
            tgt = {0: 1, 1: 0, 2: 3, 3: 2}[j]
            q["hands"] = {}
            ln = -k * 0.0
            hp = rel(root, 90, k * 0.12 + ln, 0.40, 1.28)
            q["hands"][s] = (K.mix(rel(root, 90, k * 0.26, 0.10, 0.92), hp, pn), (k * 0.6, 0.5, -0.5), (-k * 0.9 * pn, -0.5, -0.8 * (1 - pn)), (0, 0, -1))
            q["grip"] = {s: "point" if pn > 0.3 else "relax"}
            if no > 0.05:  # hands to their heads
                q["hands"] = {s_: (K.mix(rel(root, 90, k_ * 0.26, 0.10, 0.92), rel(root, 90, k_ * 0.25, 0.10, 1.66), no), (k_, 0.3, -0.3), (-k_ * 0.4, 0, 1), (-k_, 0, 0)) for s_, k_ in SIDES}
                q["grip"] = {"L": "open", "R": "open"}
            _ = tgt
            out[nm] = q
        ang = 2.6 * t + 0.5 * math.sin(t * 2)
        cam = K.mix(V((-2.05, -1.00, D + 1.90)), V((-2.75, -0.75, D + 1.72)), ss(t, 0, c))
        mp = WHEEL + V((0.10, 0.70 * math.cos(ang + 1.57), 0.70 * math.sin(ang + 1.57)))
        ms = dict(at=mp, yaw=90, head=(0, 20 * math.sin(t * 6)), arms=(-2.4, -2.4), hat=True)
        pr = dict(at=V((-6.35, -0.02, deck(-6.35) + 1.50)), yaw=90, s=1.0, head=(8, 20 * math.sin(t * 5), 0), beak=0.6 * pn, wing=(0.55 + 0.35 * math.sin(t * 30), 0.55 + 0.35 * math.sin(t * 30)), hat=(0, 0))
        out.update(cam=(cam, WHEEL + V((-0.5, 0.02, 0.30)), 30, 5.0, WHEEL + V((-0.6, 0, 0.5))), wheel=ang, mouse=ms, parrot=pr, beard=3, amp=0.35, light=DAWN, dock=1, lamps=dict(char=7))
        return out
    u = t - c
    xs = {"slim": -0.62, "you": 0.10, "big": 0.84, "old": 1.56}
    jo = K.spring(u, 0.35, 0.4, 0.8)
    for j, (nm, x) in enumerate(xs.items()):
        root = V((x, -W.hullw(x) + 0.42, D + 0.01))
        lk = ss(u, 1.35, 1.55)  # they look at each other
        q = dict(root=root, yaw=0, lean=13, crouch=0.02, head=(20 - 14 * lk, (28, -28, 28, -28)[j] * lk, 0), look=((0.4, -0.4, 0.4, -0.4)[j] * lk, -0.6 * (1 - lk)), wide=1, lid=0.03 + blink(u, (1.1 + 0.1 * j, 2.3)), brow=(1, -0.4 * (1 - lk)), mouth={"wow": jo * (1 - lk), "rest": 1 - jo, "eek": lk}, beard=2)
        q["hands"] = {s: (V((x + k * 0.30, -W.hullw(x) - 0.03, D + 1.08)), (k * 0.8, 0.5, -0.3), (0, -1, -0.2), (0, 0, -1)) for s, k in SIDES}
        q["grip"] = {"L": "grip", "R": "grip"}
        out[nm] = q
    pa = V((2.18, -W.hullw(2.18) - 0.05, D + 1.06))
    x = u - HATF
    bd = ss(u, 1.30, 1.65)
    pr = dict(at=pa, yaw=0, s=1.0, lean=26 * bd * (1 - ss(u, 2.2, 2.4)), head=(20 * bd, 0, 0), beak=0.8 * ss(u, 1.8, 1.95), wing=(0.7 * bump(u, 2.0, 0.5),) * 2, blink=0.1)
    if x > 0:
        pr["hat"] = (None, (V((0.10 * x, -0.62 * min(x, 0.8), 0.10 * x - 4.2 * x * x)), (-5.0 * x, 1.2 * x, 0)))
    cam = K.mix(V((0.95, -11.4, DOCK_Z + 1.35)), V((-0.7, -12.9, DOCK_Z + 2.1)), ss(u, 0.9, d - c - 0.2))
    tg = K.mix(V((0.78, -3.0, D + 0.62)), V((0.75, -3.0, D + 1.05)), ss(u, 0.9, d - c - 0.2))
    wv = math.sin(u * 13)
    ms = dict(at=W.BOLL + V((0, 0, 0.63)), yaw=-12, head=(0, 8 * wv), arms=(-2.2 - 0.3 * wv, -0.4), hat=True)
    sp = [((2.4, -3.4, 0.2), (0, -0.2, 4.4), (0.8, 0.8, 1.2), 160, 0.035, HATF + 0.95, HATF + 1.1, 1.2)]
    out.update(cam=(cam, tg, K.mix(45, 32, ss(u, 0.9, d - c - 0.2)), 6.0, K.mix(W.BOLL + V((0, 0, 0.5)), V((0.8, -2, D + 1.4)), ss(u, 0.2, 0.8))), wheel=9, mouse=ms, parrot=pr, dock=1, springs=[(o, v, s, n, z, a, b, lf) for o, v, s, n, z, a, b, lf in sp], beard=3, amp=0.35, light=DAWN, lamps=dict(char=0))
    return out


DOCK_Z = W.DOCK
FN = (s0, s1, s2, s3, s4, s5, s6, s7)


def animate(r, who, cam, only=None):
    B = K.Bake()
    cuts = [a + n for a, n in SHOTS] + [SHOTS[i][0] + math.ceil(c * FPS - 1e-6) for i, cc in CUTS_IN.items() for c in cc]
    vis = lambda o, f, on: B.put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
    r["live"] = {}
    wn, sweep = r["world"], r["cloudm"].node_tree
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
            for j, o in enumerate(who["old"].beards):
                vis(o, f, j == 2)
            # barrels and lids
            lp = s.get("lidpos") or {}
            for j, o in enumerate(r["lids"]):
                nm = NAMES[j]
                loc, rx, ry = BAR[j] + V((0, 0, W.RIM + 0.02)), 0, 0
                if nm in s.get("lidon", ()):
                    h = heads[nm] + V((0, 0.02, 0.225))
                    hd = (s.get(nm) or {}).get("head", (0, 0, 0))
                    if h.z > loc.z:
                        loc, rx, ry = V((h.x, h.y, h.z)), math.radians(0.6 * hd[0]) - 0.05, math.radians(0.6 * hd[2])
                    heads["lid"] = V(loc) + V((0, -0.02, 0.05 - 0.302))
                if j == 0 and "lid0" in s:
                    loc, rx, ry = s["lid0"]
                if j in lp:
                    loc, rx, ry = lp[j]
                B.put(o, "location", f, loc)
                B.put(o, "rotation_euler", f, (rx, ry, 0.5 * j + 0.2))
            q = s.get("mouse")
            if q and q.get("on") == "you":
                heads["you"] += V((0, 0, -0.075))
            if q and "dx" in q:
                heads["lid"] += V((q["dx"], 0, 0))
            pose_mouse(B, f, r, s, heads)
            q = s.get("parrot")
            if q and "on" in q:
                q = dict(q, at=heads["you"] + V((0, 0.02, 0.235)))
            r["parrot"].pose(B, f, q)
            loc, tgt, lens, fst, foc = s["cam"]
            ST.aim(B, cam, f, loc, tgt, lens, fst, foc, 0.006)
            q = s.get("shadow")
            B.put(r["shad"], "location", f, H + V((q[0], 2.33, q[1])) if q else FAR)
            B.put(r["shad"], "scale", f, (q[2],) * 3 if q else (1, 1, 1))
            B.put(r["sharm"], "rotation_euler", f, (0, q[3] if q else 0, 0))
            B.put(r["shadm"].node_tree, 'nodes["dens"].outputs[0].default_value', f, q[4] if q else 0)
            q = s.get("cheese")
            B.put(r["cheese"], "location", f, q[0] if q else FAR)
            B.put(r["cheese"], "rotation_euler", f, q[1] if q else (0, 0, 0))
            q = s.get("sword")
            B.put(r["sword"], "location", f, q[0] if q else FAR)
            B.put(r["sword"], "rotation_euler", f, q[1] if q else (0, 0, 0))
            for j, o in enumerate(r["fins"]):
                q = (s.get("fins") or [None] * 3)[j]
                B.put(o, "location", f, q[0] if q else FAR)
                B.put(o, "rotation_euler", f, (0, 0, q[1] if q else 0))
            B.put(r["plank"], "location", f, (0, 0, 0) if s.get("plank") else FAR * 3)
            B.put(r["dock"], "location", f, (0, 0, 0) if s.get("dock") else FAR * 3)
            B.put(r["town"], "location", f, (0, 0, 0) if s.get("dock") else FAR * 3)
            B.put(r["wheel"], "rotation_euler", f, (s.get("wheel", 0), 0, 0))
            # light
            L, Z = s["light"], s.get("lamps", {})
            hold = L is HOLD
            sw = math.radians(s.get("hang", 0))
            top = H + V((-0.62, -0.55, 3.08))
            B.put(r["lant"], "location", f, top if hold else FAR)
            B.put(r["lant"], "rotation_euler", f, (0.5 * sw, sw, 0))
            B.put(r["lamps"]["lant"], "location", f, top + V((-0.30 * math.sin(sw), -0.14, -0.32)) if hold else FAR)
            fl = 1 + 0.05 * K.wob(t, 3, 4)
            F.shine(B, r["lantm"], f, 9 * fl if hold else 0)
            for nm in ("lant", "moon", "back", "wall", "char"):
                B.put(r["lamps"][nm].data, "energy", f, Z.get(nm, 0) * (s.get("gain", 1) if nm != "char" else 0.5 + 0.5 * s.get("gain", 1)) * (fl if nm in ("lant", "wall") else 1))
            for nm in ("hor", "zen"):
                B.put(wn, f'nodes["{nm}"].outputs[0].default_value', f, (*K.lin(L[nm]), 1))
            B.put(wn, 'nodes["bg"].inputs[1].default_value', f, L["sky"])
            cc = [x * L["sky"] for x in K.lin(L["cloud"])]
            B.put(sweep, 'nodes["Principled BSDF"].inputs["Emission Color"].default_value', f, (*cc, 1))
            B.put(sweep, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', f, 0.45)
            vis(r["stars"], f, False)
            vis(r["moon"], f, False)
            foc = V(foc)
            ko = r["lamps"]["key"]
            kp = foc + V((-0.6, -0.8, 0.7)).normalized() * 8 if i == 7 else foc + V((0.7, -0.8, 0.5)).normalized() * 7
            B.put(ko, "location", f, kp)
            B.put(ko, "rotation_euler", f, (kp - foc).to_track_quat("Z", "Y").to_euler())
            B.put(ko.data, "energy", f, L["key"])
            B.put(ko.data, "color", f, K.lin(L["keyc"]))
            B.put(r["sun"].data, "energy", f, L["sun"])
            B.put(r["sun"].data, "color", f, K.lin(L["sunc"]))
            B.put(r["sun"], "rotation_euler", f, V(L["sund"]).to_track_quat("Z", "Y").to_euler())
            c_ = (V(loc) - foc).normalized()
            B.put(r["lamps"]["char"], "location", f, foc + c_ * 0.95 + V((-c_.y, c_.x, 0)) * -0.45 + V((0, 0, 0.45)))
            r["live"][f] = (a / FPS + t, t, s)
    B.write(cuts)


def before(r):
    def fn(f):
        T, t, s = r["live"].get(f, (0, 0, {}))
        r["sea"].ob.hide_render = s.get("light") is HOLD
        if s.get("light") is not HOLD:
            r["sea"].set(T, (0, 0), s.get("amp", 0.5), s.get("rings", ()))
        cc = CUTS_IN.get(next((i for i, (a, n) in enumerate(SHOTS) if a < f <= a + n), -1), ())
        r["drops"].set(t - max([c for c in cc if c <= t + 1e-6], default=0.0), s.get("springs", ()))

    return fn
