"""The eight beats of "¿Y si los Reyes Magos se pierden y llaman a tu puerta?", frame by frame."""

from __future__ import annotations

import json
import math
from pathlib import Path

from film3d.bunker.shots import pose_mouse, rel
from film3d.escondite.shots import blink, walk
from film3d.lib import kit as K
from film3d.lib import studio as ST
from film3d.reyes import town as W

V, ss, FAR, STR, TABLE, CLOCK, DX, WY = K.V, K.ss, W.FAR, W.STR, W.TABLE, W.CLOCK, W.DX, W.WY
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.55, 1.45, 1.35, 1.45, 0.95, 1.35, 1.75, 2.35]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {4: (1.25,)}
SIDES = (("L", 1), ("R", -1))
KINGS = ("mel", "gas", "bal")

NIGHT = dict(hor="#31508f", zen="#0b1538", sky=0.42, cloud="#25366b", sun=0.35, sunc="#9fb8ff", sund=(-0.5, -0.4, 0.8))
DAWN = dict(hor="#ffb27a", zen="#4a6fc0", sky=0.85, cloud="#ffc9a8", sun=1.6, sunc="#ffc890", sund=(0.25, 0.9, 0.42))
HOME = dict(room=105, side=34, door=90, char=13, fill=12)


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


def face(t, i=0, **k):
    return dict(dict(lid=0.06 + blink(t, (0.9 + 0.37 * i, 2.5 + 0.2 * i)), wide=0.3, brow=(0.6, -0.1)), **k)


def s0(t, d):  # a knock at the door
    tn, wv = ss(t, 1.35, 1.65), math.sin(t * 9)
    p = V((-0.28, 0.78, 0))
    yw = K.mix(196, 62, tn)
    you = face(t, 2, root=p, yaw=yw, lean=-3, crouch=0.01, head=(-3, 14 - 34 * tn, 0), look=(-0.2 * tn, 0), wide=1, lid=0.02, brow=(1, -0.5), mouth={"wow": 0.7 + 0.3 * tn})
    k = tn
    you["hands"] = {"L": (K.mix(rel(p, yw, 0.34, 0.12, 0.98), rel(p, yw, 0.25, 0.14, 1.60), k), (0.9, 0.2, -0.3), (-0.2, -0.1, 1), (-1, 0, 0)), "R": (K.mix(rel(p, yw, -0.34, 0.12, 0.98), rel(p, yw, -0.48, 0.28, 1.30), k), (-0.9, 0.2, -0.3), (-0.5, -0.6, 0.5), (0, 0, 1))}
    you["grip"] = {"L": "open", "R": "open"}
    s = dict(you=you, door=-104, camel=dict(at=V((-1.12, 4.35, 0.34)), yaw=2, neck=-4 + 3 * math.sin(t * 2.3), head=(4, 10 * math.sin(t * 1.7)), jaw=0.5 + 0.5 * math.cos(t * 14), grind=math.sin(t * 7), blink=0.35 + 0.65 * bump(t, 1.0, 0.1)))
    for i, (n, x, y) in enumerate((("mel", -1.15, 2.95), ("gas", -1.60, 3.62), ("bal", -0.72, 3.56))):
        q = V((x, y, -0.04))
        b = abs(math.sin(t * 5 + i))
        s[n] = face(t, i, root=q, yaw=(8, 14, -2)[i], lean=2, roll=2.5 * math.sin(t * 5 + i), crouch=0.02 * b, head=(2, (4, 8, -8)[i], 5 * math.sin(t * 3 + i)), look=(0.25, -0.1), mouth={"grin": 0.6, "laugh": 0.4 + 0.3 * b})
        s[n]["hands"] = {"R": (rel(q, 0, -0.44 - 0.05 * wv, 0.20, 1.58), (-0.9, 0.2, -0.4), (-0.25 * wv, -0.1, 1), (1, -0.3, 0))} if i != 2 else {"L": (rel(q, 0, 0.42 + 0.05 * wv, 0.20, 1.56), (0.9, 0.2, -0.4), (0.25 * wv, -0.1, 1), (-1, -0.3, 0))}
        s[n]["grip"] = {"R": "open", "L": "open" if i == 2 else "relax"}
    u = ss(t, 0, d)
    return dict(s, cam=(K.mix(V((-0.66, -1.75, 1.42)), V((-0.72, -1.20, 1.46)), u), V((-0.98, 3.0, 1.22)), 36, 4.5, K.mix(V((-1.15, 2.9, 1.5)), V((-0.6, 1.6, 1.5)), 0.35)), mouse=dict(on="you", yaw=yw, arms=(-2.4, -2.4) if t > 0.3 else (-0.5, -0.5), head=(-6, 0)), light=NIGHT, lamps=dict(HOME, door=230), star=(V((-7, 34, 22)), 2.4), clock=3.1)


FLIP = 1.18


def s1(t, d):  # upside down
    c = V((-0.62, 0.72, 1.20))
    f = K.spring(t, FLIP, 0.45, 0.8) if t > FLIP else 0
    hz = ss(t, FLIP - 0.35, FLIP - 0.05) * (1 - ss(t, FLIP + 0.4, FLIP + 0.7))
    got = ss(t, FLIP + 0.5, FLIP + 0.75)
    look = math.sin(t * 7) * (1 - ss(t, FLIP - 0.2, FLIP))
    sl = ss(t, 2.45, 2.6)
    s = {}
    for i, (n, x, y, yw) in enumerate((("mel", -1.22, 1.06, 16), ("gas", -0.02, 1.10, -16), ("bal", -0.62, 1.50, 0))):
        q = V((x, y, 0))
        s[n] = face(t, i, root=q, yaw=yw, lean=5 - 3 * got, roll=-2 * look, head=(14 - 12 * got, (-26, 26, 0)[i] * (1 - 0.5 * got), (18 if i < 2 else -14) * look), look=((-0.4, 0.4, 0)[i], -0.6 * (1 - got)), wide=got, brow=(0.4 + 0.6 * got, -0.7 * (1 - got) + 0.1), mouth={"worry": 1 - got, "o": got * (1 - sl), "eek": got * sl})
        if i < 2:
            k = -1 if i == 0 else 1
            e = c + V((k * 0.475, -0.02, 0.0))
            up = ss(t, FLIP - 0.1, FLIP + 0.05) * (1 - ss(t, FLIP + 0.35, FLIP + 0.55))
            e = e + V((k * 0.16, 0.05, 0.20)) * up
            s[n]["hands"] = {("L" if i == 0 else "R"): (e, (-k * 0.3, 0.3, -0.9), (-k * 0.5, -0.9, 0.1), (0, 0, 1))}
            s[n]["grip"] = {("L" if i == 0 else "R"): "grip" if up < 0.4 else "open"}
            if i == 0:  # a slap on the forehead
                s[n]["hands"]["R"] = (K.mix(rel(q, yw, -0.32, 0.05, 0.85), rel(q, yw, -0.10, 0.30, 1.66), sl), (-0.9, 0.1, -0.3), (0.6, 0.3, 0.7 * sl + 0.01), (0, 1, 0))
                s[n]["grip"]["R"] = "open"
        else:
            s[n]["hands"] = {"R": (rel(q, 0, -0.10, 0.26, 1.34), (-0.9, 0.1, -0.5), (0.3, -0.1, 0.9), (0, 1, 0))}
            s[n]["grip"] = {"R": "point"}
    p = V((0.52, 0.24, 0))
    yw = -58 + 20 * got
    a = math.pi * f
    you = face(t, 2, root=p, yaw=yw, lean=4 + 6 * hz, head=(4 * (1 - got), -8 + 20 * got, 6 * got), look=(-0.3 * (1 - got), -0.2), lid=0.25 * (1 - got) + 0.08 + blink(t, (0.5,)), brow=(0.2 + 0.6 * got, 0.3), mouth={"smirk": 1 - got, "grin": got})
    grab = c + V((0.40, -0.10, -0.20)) if t < FLIP else c + V((0.50 * math.cos(-0.4 - min(a, 1.2)), -0.12, 0.42 * math.sin(-0.4 + min(a, 1.2))))
    you["hands"] = {"R": (K.mix(rel(p, yw, -0.34, 0.1, 0.95), grab, hz), (-0.5, 0.3, -0.8), None, None), "L": (K.mix(rel(p, yw, 0.30, -0.02, 0.92), rel(p, yw, 0.36, 0.24, 1.18), got), (0.9, 0.4, -0.2), (0.5, -0.5, 0.3), (0, 0, 1))}
    you["grip"] = {"R": "open" if hz < 0.9 else "grip", "L": "open"}
    u = ss(t, 0, d)
    return dict(s, you=you, map=(c, (-0.10, math.pi * (1 - f) + 0.05 * look, 0)), door=-104 * (1 - 0), camel=dict(at=V((-1.25, 3.25, -0.05)), yaw=6, neck=6, head=(8, 8 * math.sin(t * 2)), jaw=0.5 + 0.5 * math.cos(t * 14), grind=math.sin(t * 7), blink=0.35 + 0.65 * bump(t, 0.7, 0.1)), cam=(K.mix(V((-0.42, -2.35, 1.42)), V((-0.40, -1.90, 1.42)), u), V((-0.36, 0.9, 1.20)), 30, 4.5, c + V((0, 0, 0.2))), mouse=dict(on="you", yaw=yw, arms=(-0.5 - 1.9 * got,) * 2), light=NIGHT, lamps=dict(HOME, door=120), star=(V((-7, 34, 22)), 2.4), clock=3.3)


PUSH = 1.05


def s2(t, d):  # the camel too
    s = {}
    jolt = bump(t, PUSH + 0.42, 0.16)
    see = ss(t, PUSH + 0.35, PUSH + 0.6)
    for i, n in enumerate(KINGS):
        q = V((0.60 + 0.52 * i, 1.72, 0))
        h = 0.02 * abs(math.sin(t * 6 + i)) * (1 - see) + 0.10 * jolt
        s[n] = face(t, i, root=q, yaw=0, crouch=0.33 - h, lean=-4, roll=-5 * jolt, head=(6 * (1 - see), -38 * see, 4 * math.sin(t * 4 + i) * (1 - see)), look=(-0.5 * see, 0), lid=(0.55 * (1 - see) + 0.05), wide=see, brow=(0.5 + 0.5 * see, 0), mouth={"smile": 1 - see, "laugh": see}, knees=0.10)
        s[n]["feet"] = {a: (rel(q, 0, k * 0.15, 0.52, 0), 0) for a, k in SIDES}
        s[n]["hands"] = {a: (rel(q, 0, k * 0.11, 0.40, 0.98 + h + 0.03 * math.sin(t * 9 + i)), (k * 0.9, 0.1, -0.5), (-k * 0.7, -0.6, 0.1), (0, 0, -1)) for a, k in SIDES}
        s[n]["grip"] = {"L": "grip", "R": "grip"}
    g = ss(t, PUSH - 0.65, PUSH + 0.45)
    at = K.mix(V((DX + 0.1, 3.7, -0.05)), V((-0.45, 1.62, 0)), g) + V((0, 0, 0.03 * abs(math.sin(t * 9)) * (1 - see)))
    lick = ss(t, PUSH + 0.75, PUSH + 1.0)
    camel = dict(at=at, yaw=6 + 20 * g, neck=12 * (1 - g) + 6 * jolt - 2, nyaw=14 * lick, head=(6 - 8 * see, 20 * lick + 6 * math.sin(t * 4)), tilt=6 * math.sin(t * 5) * see, jaw=0.25 + 0.5 * abs(math.sin(t * 8)), grind=math.sin(t * 8), blink=0.3 + 0.7 * bump(t, 2.3, 0.1))
    p = V((-1.02 - 0.20 * ss(t, PUSH - 0.2, PUSH + 0.1), 0.45, 0))
    yw = 105 + 50 * ss(t, 0.5, 0.8) - 90 * see
    you = face(t, 2, root=p, yaw=yw, lean=-8 * jolt - 3, head=(0, 0, 0), wide=1, lid=0.04, brow=(1, -0.6), mouth={"smile": 1 - ss(t, 0.5, 0.7), "wow": ss(t, 0.5, 0.7)})
    o = ss(t, 0.55, 0.85)
    you["hands"] = {a: (K.mix(rel(p, yw, k * 0.32, 0.1, 0.95), rel(p, yw, k * 0.26, 0.10, 1.64), o), (k * 0.9, 0.2, -0.3), (-k * 0.2, -0.1, 1), (-k, 0, 0)) for a, k in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    u = ss(t, 0, d)
    return dict(s, you=you, camel=camel, door=-104 - 8 * jolt, table=1, cam=(K.mix(V((0.42, -2.30, 1.42)), V((0.40, -1.95, 1.42)), u), V((0.44, 1.5, 1.14)), 27, 5.0, V((0.4, 1.4, 1.2))), mouse=dict(at=V((0.17, 1.62, 0.64)), yaw=-20 - 60 * see, arms=(-2.3 * see - 0.5,) * 2, bob=0.02 * jolt), mugs=True, light=NIGHT, lamps=dict(HOME, door=150), star=(V((-7, 34, 22)), 2.4), clock=3.8)


BITE = 1.52


def s3(t, d):  # the bean
    s, sl = {}, []
    cr = ss(t, BITE, BITE + 0.10)
    pull = ss(t, BITE + 0.35, BITE + 0.75)
    ha = ss(t, BITE + 0.85, BITE + 1.05)
    for i, (n, x) in enumerate((("gas", 0.34), ("mel", 1.0), ("bal", 1.66))):
        q = V((x, 0.56, 0))
        ch = math.sin(t * 11 + i)
        mel = n == "mel"
        e = (1 - cr) if mel else (1 - ha)
        look = (0 if mel else (0.5, 0, -0.5)[i] * ss(t, BITE + 0.1, BITE + 0.3))
        s[n] = face(t, i, root=q, yaw=(10, 0, -10)[i], lean=4 - 6 * ha, head=(3 * ch * e - 6 * ha * (not mel), 60 * look, 2 * ch * e), look=(look, -0.2 * e), lid=0.5 * e + 0.06 + (0.55 * ha if not mel else 0), wide=1 - e, brow=(0.5 + 0.5 * (1 - e), -0.6 * cr if mel else 0.1))
        if mel:
            s[n]["mouth"] = {"o": e * (0.5 + 0.5 * ch), "smile": e * (0.5 - 0.5 * ch), "eek": cr * (1 - pull), "worry": pull}
        else:
            s[n]["mouth"] = {"o": e * (0.5 + 0.5 * ch), "smile": e * (0.5 - 0.5 * ch), "laugh": ha}
        m = rel(q, s[n]["yaw"], 0.02, 0.34, 1.36 + 0.035 * ch * e)
        rest = rel(q, s[n]["yaw"], 0.20, 0.42, 1.02)
        h = K.mix(m, rest, cr if mel else ha)
        s[n]["hands"] = {"L": (h, (0.9, 0.1, -0.5), (-0.6, -0.5, 0.2), (0, 0, 1))}
        s[n]["grip"] = {"L": "grip", "R": "relax"}
        sl.append((h + V((-0.03, -0.05, 0.03)), (0, 0, 0.3 * (i - 1))))
        if mel:
            bn = K.mix(rel(q, 0, -0.03, 0.27, 1.44), rel(q, 0, -0.18, 0.42, 1.52), pull)
            s[n]["hands"]["R"] = (K.mix(rel(q, 0, -0.30, 0.25, 1.0), bn + V((-0.01, 0.01, -0.07)), ss(t, BITE + 0.15, BITE + 0.35)), (-0.9, 0.1, -0.5), (0.25, -0.35, 0.8), (0, 1, 0))
            s[n]["grip"]["R"] = "point" if t > BITE + 0.2 else "relax"
        else:
            k = 1 if i == 0 else -1
            a = "R" if i == 0 else "L"
            b = "L" if i == 0 else "R"
            if i == 2:
                s[n]["hands"] = {"R": (rel(q, -10, -0.02, 0.34, 1.36 + 0.035 * ch * e).lerp(rel(q, -10, -0.20, 0.42, 1.02), ha), (-0.9, 0.1, -0.5), (0.6, -0.5, 0.2), (0, 0, 1))}
                s[n]["grip"] = {"R": "grip"}
                sl[-1] = (s[n]["hands"]["R"][0] + V((0.03, -0.05, 0.03)), (0, 0, -0.3))
            _ = (k, a, b)
            far = "R" if i == 0 else "L"
            kk = -1 if i == 0 else 1
            s[n]["hands"][far] = (K.mix(rel(q, 0, kk * 0.34, 0.1, 0.95), rel(q, 0, kk * 0.10, 0.25, 1.05), ha), (kk * 0.9, 0.2, -0.3), (-kk, 0, 0.1), (0, 1, 0))
            s[n]["grip"][far] = "open"
            s[n]["roll"] = 5 * math.sin(t * 15) * ha * 0.5
    bean = (K.mix(V((0.97, 0.56 - 0.27, 1.44)), V((0.82, 0.56 - 0.42, 1.52)), pull) + V((0, 0, 0.05)), 1.35) if t > BITE + 0.33 else None
    p = V((1.98, 0.05, 0))
    u = ss(t, 0, d)
    z = ss(t, BITE - 0.1, BITE + 0.7)
    ms = dict(at=TABLE + V((-0.34, -0.38, 0.81)), yaw=10 + 150 * ss(t, 0.3, 0.5), arms=(-1.3 + 0.2 * math.sin(t * 20), -1.3) if t < BITE else (-2.4, -2.4 + 0.3 * math.sin(t * 20) * ha), bob=0.02 * ha * abs(math.sin(t * 14)), head=(4 * math.sin(t * 22) * (t < BITE), 0))
    _ = p
    return dict(s, cam=(K.mix(K.mix(V((1.0, -2.75, 1.62)), V((1.0, -2.35, 1.60)), u), V((0.96, -1.75, 1.58)), z), K.mix(V((1.0, 0.5, 1.22)), V((0.97, 0.5, 1.38)), z), 31, 4.5, V((1.0, 0.45, 1.4))), slices=sl, bean=bean, mouse=ms, camel=dict(at=V((-0.95, 1.55, 0)), yaw=40, neck=2, head=(6, 10 * math.sin(t * 2)), jaw=0.5 + 0.5 * math.cos(t * 12), grind=math.sin(t * 6), blink=0.35), door=0, light=NIGHT, lamps=HOME, clock=4.6)


def s4(t, d):  # five o'clock
    c = CUTS_IN[4][0]
    s = {}
    if t < c:
        u = ss(t, 0, c)
        tick = math.floor(t * 4) / 4
        return dict(cam=(CLOCK + V((0.10 - 0.05 * u, -1.75 + 0.55 * u, -0.03)), CLOCK + V((0, 0, -0.03)), 36, 4.0, CLOCK), clock=5 - 0.03 * (1 - min(1, tick + 0.25)), mouse=dict(at=CLOCK + V((0.0, -0.01, 0.30)), yaw=0, arms=(-0.6 - 1.8 * ss(t, 0.5, 0.7),) * 2, head=(26 - 26 * ss(t, 0.5, 0.7), 0)), ck=1 + 0.05 * abs(math.sin(t * 12.6)), light=NIGHT, lamps=dict(room=120, side=40, door=0, char=6, fill=10), door=0)
    u = t - c
    for i, (n, x, y) in enumerate((("gas", -0.62, 0.55), ("mel", 0.06, 0.25), ("bal", 0.74, 0.55))):
        q = V((x, y, 0))
        tr = 0.008 * math.sin(t * 55 + i)
        hp = ss(u, 0.04 + 0.05 * i, 0.22 + 0.05 * i)
        sh = math.sin(u * 10 + i) * ss(u, 0.9, 1.1)
        s[n] = face(t, i, root=q + V((tr, 0, 0)), yaw=(8, 0, -8)[i], lean=-4, crouch=0.02, shrug=0.03, head=(-3, 16 * sh, 3 * sh), look=(0, 0.1), wide=1, lid=0.0, brow=(1, -0.9), mouth={"eek": 1 if i == 1 else 0.3, "wow": 0.7 if i != 1 else 0})
        s[n]["hands"] = {a: (K.mix(rel(q, 0, k * 0.34, 0.15, 1.0), rel(q, 0, k * (0.235 if i == 1 else 0.28), 0.13, 1.56 if i == 1 else 1.80), hp), (k * 0.9, 0.2, -0.2), (-k * 0.25, 0, 1), (-k, 0, 0)) for a, k in SIDES}
        s[n]["grip"] = {"L": "open", "R": "open"}
    g = []
    for i in range(16):  # everything is still there
        a, b = i % 6, i // 6
        g.append((V((-2.55 + 0.42 * a + 0.2 * (b % 2), 1.72 - 0.10 * (a % 2), 0.28 * b)) + V((0, 0.25, 0)), (0, 0, 0.3 * math.sin(i * 2.1)), 1.1))
    z = ss(u, 0, d - c)
    return dict(s, cam=(K.mix(V((0.04, -2.55, 1.36)), V((0.06, -1.95, 1.42)), z), V((0.05, 0.5, 1.40)), 31, 4.5, V((0.05, 0.25, 1.5))), gifts=g, mouse=dict(on="mel", yaw=0, arms=(-2.4, -2.4), crown=0), door=0, camel=dict(at=V((1.75, 1.35, 0)), yaw=-28, neck=6, head=(4, -10), jaw=0.5 + 0.5 * math.cos(t * 14), grind=math.sin(t * 7), blink=0.5), light=NIGHT, lamps=HOME, clock=5)


def s5(t, d):  # follow that pyjama
    v = 3.3
    bt = abs(math.sin(t * 8.5))
    ph = math.sin(t * 8.5 * 2)
    c = STR + V((0.15 + 0.15 * math.sin(t * 1.6), 21.0 - v * t, 0.10 * bt))
    wig = 4 * math.sin(t * 1.6)
    camel = dict(at=c, yaw=wig, neck=34 + 5 * ph, head=(-26 - 4 * ph, 4 * math.sin(t * 5)), jaw=0.6 + 0.4 * ph, grind=math.sin(t * 9), blink=0.2)
    p = c + V((0.0, 0.14, 0.98))
    pt = ss(t, 0.15, 0.4)
    you = face(t, 2, root=p, yaw=wig, lean=-2 + 4 * ph, crouch=0.0, head=(-3 - 3 * ph, 10 * math.sin(t * 2.4), 0), look=(0, 0.1), wide=0.6, brow=(1, 0.5), mouth={"laugh": 1}, knees=0.9)
    you["feet"] = {a: (rel(p, wig, k * 0.50, 0.20, 0.14), 10) for a, k in SIDES}
    you["hands"] = {"R": (K.mix(rel(p, wig, -0.35, 0.3, 1.2), rel(p, wig, -0.44, 0.42, 1.66 + 0.04 * ph), pt), (-0.8, 0.3, -0.4), (-0.2, -0.75, 0.55), (0, 0, 1)), "L": (rel(p, wig, 0.10, 0.40, 1.08 + 0.02 * ph), (0.9, 0.2, -0.4), (-0.1, -0.9, 0.1), (-1, 0, 0))}
    you["grip"] = {"R": "point", "L": "grip"}
    s, g = {}, []
    for i, (n, x, y) in enumerate((("mel", -1.15, 1.15), ("bal", 1.18, 1.45), ("gas", -0.62, 2.75))):
        q = STR + V((x + 0.05 * math.sin(t * 3 + i), 21.0 + y - v * t, 0))
        s[n] = walk(face(t, i, lean=9, roll=4 * math.sin(t * 8 + i), head=(-6, 0, 5 * math.sin(t * 8 + i)), wide=0.8, mouth={"grin": 0.3, "wow": 0.6} if i != 2 else {"eek": 1}), q, 0, v * t + 0.2 * i, step=0.46, lift=0.16, bounce=0.05)
        h = 1.02 + 0.04 * math.sin(t * 16 + i)
        s[n]["hands"] = {a: (rel(q, 0, k * 0.24, 0.36, h - 0.06), (k * 0.8, 0.2, -0.6), (-k * 0.3, -0.8, 0.2), (0, 0, 1)) for a, k in SIDES}
        s[n]["grip"] = {"L": "open", "R": "open"}
        for j in range(2):
            z = h + 0.28 * j + 0.05 * j * abs(math.sin(t * 8 + i))
            g.append((rel(q, 0, 0.03 * math.sin(t * 8 + j) + 0.02, 0.42, z), (0.06 * ph, 0, 0.3 * j + 0.1 * i), 1.0))
    u = ss(t, 0, d)
    cam = V((STR.x + 0.55 - 0.3 * u, c.y - 4.0 + 0.55 * u, 1.05 + 0.15 * u))
    return dict(s, you=you, camel=camel, gifts=g, star=(V((STR.x + 5.2, c.y + 60, 31)), 3.2), cam=(cam, c + V((0.02, 0.5, 1.62 - 0.10 * bt)), 33, 6.0, p + V((0, -0.3, 1.0))), mouse=dict(on="you", yaw=0, arms=(-2.5, -2.5), lean=-10 + 6 * ph), light=dict(NIGHT, sky=0.55), lamps=dict(st=620, char=30, fill=60, back=260), sty=c.y)


LASTG = 0.95


def s6(t, d):  # presents fly
    s, g = {}, []
    ch = ss(t, LASTG + 0.95, LASTG + 1.15)
    for i, (n, x, y, yw) in enumerate((("mel", -1.35, 6.3, 40), ("gas", -0.55, 7.0, 10), ("bal", 0.25, 6.6, -20))):
        q = STR + V((x, y, 0))
        tc = [0.06 + 0.16 * i, 0.55 + 0.14 * i]
        th = sum(bump(t, a + 0.10, 0.28) for a in tc)
        j = abs(math.sin((t - LASTG) * 8 + i)) * ch
        s[n] = face(t, i, root=q + V((0, 0, 0.16 * j)), yaw=yw * (1 - ch), lean=-8 * th, head=(-20 * (1 - ch), 0, 6 * math.sin(t * 9 + i) * ch), look=(0, 0.5 * (1 - ch)), wide=0.5, mouth={"grin": 1 - ch, "laugh": ch}, crouch=0.05 * (1 - th) * (1 - ch))
        hi = max(th, ch)
        s[n]["hands"] = {a: (K.mix(rel(q, yw, k * 0.24, 0.36, 1.0), rel(q, yw * (1 - ch), k * 0.36, 0.12, 1.86 + 0.16 * j), hi), (k * 0.9, 0.2, -0.3), (k * 0.1, -0.2, 1), (-k, 0, 0)) for a, k in SIDES}
        s[n]["grip"] = {"L": "open", "R": "open"}
        if j > 0.02:
            s[n]["feet"] = {a: (rel(q, 0, k * 0.13, 0, 0.16 * j), 20 * j) for a, k in SIDES}
        for w, a in enumerate(tc):
            k = t - a - 0.10
            sd = -1 if (i + w) % 2 == 0 else 1
            go = STR + V((sd * (3.1 + 0.3 * w), 9.5 + 2.4 * i + 1.0 * w, 3.9 + 0.55 * ((i * 2 + w) % 3)))
            fr = rel(q, yw, 0, 0.25, 1.95)
            if k < 0:
                if -0.5 < k:
                    g.append((K.mix(rel(q, yw, 0, 0.42, 1.0), fr, ss(k, -0.16, 0)), (0, 0, 0.2), 1.0))
            elif k < 0.85:
                x_ = k / 0.85
                g.append((K.mix(fr, go, x_) + V((0, 0, 2.4 * x_ * (1 - x_))), (4 * k, 3 * k, 5 * k), 1.0 - 0.35 * x_))
    c = STR + V((1.35, 6.9, 0.03 * ch * abs(math.sin(t * 8))))
    camel = dict(at=c, yaw=-14, neck=-2 - 6 * ss(t, LASTG, LASTG + 0.3) * (1 - ch), head=(-10 * (1 - ch), 6 * math.sin(t * 3)), jaw=0.5 + 0.5 * math.cos(t * 12), grind=math.sin(t * 6), blink=0.3)
    p = c + V((0.0, 0.14, 0.98))
    th = bump(t, LASTG + 0.05, 0.34)
    you = face(t, 2, root=p, yaw=-14, lean=-6 * th, head=(-16 * (1 - ch), 0, 0), look=(0, 0.3), wide=0.7, brow=(1, 0), mouth={"grin": 1 - ch, "laugh": ch}, knees=0.9)
    you["feet"] = {a: (rel(p, -14, k * 0.50, 0.20, 0.14), 10) for a, k in SIDES}
    hi = max(th, ch)
    you["hands"] = {a: (K.mix(rel(p, -14, k * 0.18, 0.38, 1.18), rel(p, -14, k * 0.34, 0.10, 1.84), hi), (k * 0.9, 0.2, -0.3), (k * 0.1, -0.2, 1), (-k, 0, 0)) for a, k in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    k = t - LASTG - 0.05
    fr, go = rel(p, -14, 0, 0.25, 1.95), STR + V((-3.0, 15.0, 7.1))
    if k < 0:
        g.append((K.mix(rel(p, -14, 0, 0.40, 1.12), fr, ss(k, -0.18, 0)), (0, 0, 0), 1.25))
    elif k < 1.0:
        g.append((K.mix(fr, go, k) + V((0, 0, 7.0 * k * (1 - k))), (4 * k, 3 * k, 6 * k), 1.25 - 0.5 * k))
    u = ss(t, 0, d)
    cam = K.mix(STR + V((0.10, 2.05, 0.95)), STR + V((0.10, 2.75, 1.15)), u)
    tg = K.mix(STR + V((0.05, 7.0, 2.35)), STR + V((0.05, 7.0, 1.75)), ss(t, LASTG + 0.7, LASTG + 1.2))
    return dict(s, you=you, camel=camel, gifts=g, cam=(cam, tg, 27, 7.0, STR + V((0, 6.8, 1.6))), mouse=dict(on="you", yaw=-14, arms=(-2.5, -2.5)), light=DAWN, lamps=dict(st=260, char=34, fill=70, back=220), sty=7.5)


PEEK = 1.02


def s7(t, d):  # yours
    pk = ss(t, PEEK, PEEK + 0.55)
    tn = ss(t, PEEK + 0.45, PEEK + 0.75)
    hg = ss(t, PEEK + 1.15, PEEK + 1.50)
    eat = ss(t, PEEK + 1.75, PEEK + 2.0)
    p = V((-0.20, 0.55, 0))
    yw = -6 + 62 * tn
    sh = bump(t, 0.35, 0.35)
    camel = dict(at=V((1.55 - 0.58 * pk, 1.42 - 0.10 * pk, 0)), yaw=-34, neck=4 - 2 * hg, nyaw=-12 * hg, head=(4 + 4 * hg, -6 - 8 * hg + 3 * math.sin(t * 3)), tilt=8 * math.sin(t * 4) * hg, jaw=0.3 + 0.7 * abs(math.sin(t * 8)) * (0.4 + 0.6 * eat), grind=math.sin(t * 8), blink=0.3 + 0.7 * max(bump(t, PEEK + 0.8, 0.1), 0.8 * hg))
    you = face(t, 2, root=p + V((0.26 * hg, 0.12 * hg, 0)), yaw=yw, lean=6 * (1 - tn), shrug=0.05 * sh, head=(14 * (1 - tn), 0, -8 * (1 - tn) + 10 * hg), look=(0.35 * (1 - tn), -0.8 * (1 - tn)), lid=0.15 * (1 - tn) + 0.05 + 0.9 * hg * (1 - eat), wide=tn * (1 - hg), brow=(0.9, -0.9 * (1 - tn)), mouth={"worry": 1 - tn, "wow": tn * (1 - hg), "grin": hg * (1 - eat), "laugh": eat})
    r0 = you["root"]
    nk = V((0.60, 0.92, 1.42))
    you["hands"] = {"L": (K.mix(K.mix(rel(r0, yw, 0.42, 0.18, 1.06), rel(r0, yw, 0.28, 0.16, 1.60), tn), nk + V((0.06, -0.18, -0.10)), hg), (0.9, 0.2, -0.4), (0.3, -0.6, 0.4), (0, 0, 1) if tn < 0.5 else (-1, 0, 0)), "R": (K.mix(K.mix(rel(r0, yw, -0.42, 0.18, 1.06), rel(r0, yw, -0.28, 0.16, 1.60), tn), nk + V((-0.14, 0.02, 0.06)), hg), (-0.9, 0.2, -0.4), (-0.3, -0.6, 0.4), (0, 0, 1) if tn < 0.5 else (1, 0, 0))}
    you["grip"] = {"L": "open", "R": "open"}
    u = ss(t, 0, d)
    ms = dict(on="you", yaw=yw * (1 - 0.3 * tn), arms=(-0.5 - 1.9 * tn,) * 2, head=(22 * (1 - tn), 0))
    return dict(you=you, camel=camel, bow=True, table=1, slip=(V((-0.02, -0.30, 0.012)), 0.15), mouse=ms, door=0, cam=(K.mix(V((0.05, -2.55, 1.34)), V((0.22, -2.05, 1.50)), u), K.mix(V((-0.06, 0.5, 0.92)), V((0.36, 0.8, 1.44)), ss(t, 0.5, PEEK + 0.7)), 35, 4.5, K.mix(p + V((0, 0, 1.45)), nk, 0.4 * tn)), light=DAWN, lamps=dict(HOME, room=120, side=46), clock=8)


FN = (s0, s1, s2, s3, s4, s5, s6, s7)


def animate(r, who, cam, only=None):
    B = K.Bake()
    cuts = [a + n for a, n in SHOTS] + [SHOTS[i][0] + math.ceil(c * FPS - 1e-6) for i, cc in CUTS_IN.items() for c in cc]
    vis = lambda o, f, on: B.put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
    wn, cl, lp = r["world"], r["cloudm"].node_tree, r["lamps"]

    def at(o, f, p, rot=(0, 0, 0)):
        B.put(o, "location", f, p)
        B.put(o, "rotation_euler", f, rot)

    for i, (a, n) in enumerate(SHOTS):
        if only is not None and i not in only:
            continue
        for k in range(n):
            f, t = a + k + 1, k / FPS
            s = FN[i](t, n / FPS)
            heads = {}
            for nm, p in who.items():
                P = s.get(nm) or dict(root=FAR)
                p.pose(B, f, P)
                heads[nm] = V(p.headpos) + V((0, 0, 0.075 if nm in KINGS else 0.015))
                q = P.get("lid", 0)
                for o in p.hroot.children:
                    if "_catch" in o.name:
                        vis(o, f, (q if not isinstance(q, tuple) else max(q)) < 0.75)
                if nm in KINGS:
                    yw, ln, rl = (math.radians(P.get(x, 0)) for x in ("yaw", "lean", "roll"))
                    hip = V(P["root"]) + V((0, 0, p.c["hip"] - P.get("crouch", 0)))
                    T = a / FPS + t
                    run = 1.0 if i == 5 else 0.25
                    st = P.get("crouch", 0) > 0.25  # sitting: the robe stays over the knees
                    at(p.robe, f, hip, (0.35 * ln + 0.06 * run * math.sin(T * 9) - (0.62 if st else 0), 0.3 * rl + 0.05 * run * math.sin(T * 7 + 1), yw))
                    B.put(p.robe, "scale", f, (1, 1, 0.72 if st else 1))
                    nk = V(p.headpos) + K.Matrix.Rotation(yw, 3, "Z") @ V((0, 0.02 - 0.10 * math.sin(ln), -0.245))
                    fl = 30 + 9 * math.sin(T * 17) if i == 5 else 5 + 2 * math.sin(T * 3)
                    at(p.cape, f, nk, (math.radians(fl if not st else -3) + 0.6 * ln, math.radians(3 * math.sin(T * 5)) * run + 0.5 * rl, yw))
            pose_mouse(B, f, r, s, heads)
            r["camel"].pose(B, f, s.get("camel"))
            vis_b = bool(s.get("bow"))
            for o in r["bow"].children:
                vis(o, f, vis_b)
            at(r["door"], f, r["door"].location, (0, 0, math.radians(s.get("door", 0))))
            q = s.get("map")
            at(r["map"], f, *(q or (FAR,)))
            for j, o in enumerate(r["slices"]):
                q = s.get("slices")
                at(o, f, *(q[j] if q else (FAR,)))
            q = s.get("bean")
            at(r["bean"], f, q[0] if q else FAR, (0.3, 0.6, t * 2))
            B.put(r["bean"], "scale", f, (q[1],) * 3 if q else (1, 1, 1))
            q = s.get("gifts") or ()
            for j, o in enumerate(r["gifts"]):
                p, e, z = q[j] if j < len(q) else (FAR, (0, 0, 0), 1)
                at(o, f, p, e)
                B.put(o, "scale", f, (z,) * 3)
            at(r["table"], f, V((0, -30, 0)) if s.get("table") else V((0, 0, 0)))
            q = s.get("slip")
            at(r["slip"], f, q[0] if q else FAR, (0, 0, q[1] if q else 0))
            q = s.get("star")
            at(r["star"], f, q[0] if q else FAR)
            w = (q[1] if q else 1) * (1 + 0.08 * math.sin(t * 9))
            B.put(r["star"], "scale", f, (w, w, w))
            h = s.get("clock", 3)
            for o, v in zip(r["hands"], (h / 12, h % 1), strict=True):
                B.put(o, "rotation_euler", f, (0, 2 * math.pi * v, 0))
                B.put(o, "scale", f, (s.get("ck", 1),) * 3)
            loc, tgt, lens, fst, foc = s["cam"]
            ST.aim(B, cam, f, loc, tgt, lens, fst, foc, 0.005)
            L, Z = s["light"], s.get("lamps", {})
            for nm in ("room", "side", "door", "st", "char", "fill", "back"):
                B.put(lp[nm].data, "energy", f, Z.get(nm, 0))
            B.put(lp["st"], "location", f, STR + V((0, s.get("sty", 8) - 1, 6.0)))
            for nm in ("hor", "zen"):
                B.put(wn, f'nodes["{nm}"].outputs[0].default_value', f, (*K.lin(L[nm]), 1))
            B.put(wn, 'nodes["bg"].inputs[1].default_value', f, L["sky"])
            cc = [x * L["sky"] for x in K.lin(L["cloud"])]
            B.put(cl, 'nodes["Principled BSDF"].inputs["Emission Color"].default_value', f, (*cc, 1))
            B.put(cl, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', f, 0.45)
            vis(r["stars"], f, L["sun"] < 1)
            vis(r["moon"], f, False)
            foc = V(foc)
            c_ = (V(loc) - foc).normalized()
            sd = V((-c_.y, c_.x, 0))
            B.put(lp["char"], "location", f, foc + c_ * 1.15 - sd * 0.55 + V((0, 0, 0.35)))
            for nm, fp in (("fill", foc + c_ * 2.2 + sd * 1.0 + V((0, 0, 1.0))), ("back", foc - c_ * 2.6 - sd * 1.6 + V((0, 0, 1.8)))):
                B.put(lp[nm], "location", f, fp)
                B.put(lp[nm], "rotation_euler", f, (fp - foc).to_track_quat("Z", "Y").to_euler())
            B.put(r["sun"].data, "energy", f, L["sun"])
            B.put(r["sun"].data, "color", f, K.lin(L["sunc"]))
            B.put(r["sun"], "rotation_euler", f, V(L["sund"]).to_track_quat("Z", "Y").to_euler())
    B.write(cuts)
