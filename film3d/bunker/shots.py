"""The ten beats of "100 días en un búnker": who does what, the camera and the lamps, frame by frame."""

from __future__ import annotations

import json
import math
from pathlib import Path

from film3d.bunker import room as R
from film3d.escondite.shots import blink, talk, walk
from film3d.lib import kit as K
from film3d.lib import studio as ST

V, ss, wob, E, FAR = K.V, K.ss, K.wob, R.E, R.FAR
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.30, 0.38, 0.38, 0.40, 0.60, 0.95, 0.50, 0.70, 0.85, 0.45]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {5: (1.55,)}
BOOMS = {0: ((-0.03, (-2.5, -5.6, 0.9)), (0.95, (2.7, -6.4, 0.9)), (1.70, (-2.0, -3.4, 0.9)))}
SIDES = (("L", 1), ("R", -1))


def ax(yaw):
    a = math.radians(yaw)
    return V((math.sin(a), -math.cos(a), 0)), V((math.cos(a), math.sin(a), 0))


def rel(root, yaw, x, y, z):
    """A point x to his left, y in front, z up."""
    f, s = ax(yaw)
    return V(root) + s * x + f * y + V((0, 0, z))


def sit(root, yaw, crouch=0.72, reach=0.62):
    """Sitting on the floor, knees up."""
    return dict(root=root, yaw=yaw, crouch=crouch, lean=6, knees=0.28, feet={s: (rel(root, yaw, k * 0.15, reach, 0), -8) for s, k in SIDES})


def squat(root, yaw, crouch, lean=30):
    return dict(root=root, yaw=yaw, crouch=crouch, lean=lean, knees=0.5, feet={s: (rel(root, yaw, k * 0.19, 0.03, 0), 12) for s, k in SIDES})


def shake(t, at, a=0.03):
    d = t - at
    if d < 0 or d > 0.8:
        return V((0, 0, 0))
    e = a * math.exp(-d * 6)
    return V((math.sin(d * 71) * e, 0, math.cos(d * 83) * e * 1.3))


def s0(t, d):  # run!
    y = -7.6 + 3.0 * min(t, 2.08)
    dive = K.clamp((t - 2.08) / 0.68)
    you = walk(dict(lean=17, head=(-13, 0, 3 * math.sin(t * 11)), mouth={"eek": 0.4, "wow": 0.6}, brow=(0.9, -0.5), wide=0.7, lid=0.02, look=(0, 0), crouch=0.05), E + V((-0.10, y, 0)), 180, 3.0 * t, 0.62, 0.24, 1.0, 0.05, legx=0.1)  # fmt: skip
    if dive > 0:
        p = E + V((-0.10 + 0.05 * dive, y + 1.15 * dive * (0.6 + 0.4 * dive), 0.16 * math.sin(math.pi * min(1, dive * 0.85))))
        you.update(root=p, lean=17 + 48 * ss(dive, 0, 0.6), head=(-13 - 34 * ss(dive, 0, 0.6), 0, 0), mouth={"wow": 1}, swing=None, wide=1)
        you.pop("swing")
        you["hands"] = {s: (p + V((-k * 0.26, 0.72, 1.12 - 0.18 * dive)), (k, 0.2, 0.3), (0, 1, 0.1), None) for s, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
        you["feet"] = {s: (p + V((-k * 0.12, -0.75, 0.30 + 0.12 * k)), 55) for s, k in SIDES}
    else:
        f, sd = ax(180)
        c = math.sin(math.pi * 3.0 * t / 0.62)
        you["hands"] = {s: (you["root"] + sd * (k * 0.27) + f * (0.20 + 0.20 * k * c) + V((0, 0, 1.08 + 0.13 * k * c)), (k * 0.5, 1, -0.4), None, None) for s, k in SIDES}
        you["grip"] = {"L": "grip", "R": "grip"}
    sr = E + V((0.74, -1.55, 0))
    w = 0.5 + 0.5 * math.sin(t * 13)
    sarge = dict(root=sr, yaw=-150, lean=6, roll=-6, head=(0, 40 + 5 * w, 0), mouth=talk(t * 1.1), brow=(0.4, 0.6), lid=0.12, look=(0.4, 0), crouch=0.04 + 0.03 * w)
    sarge["hands"] = {"L": (sr + V((-0.46 + 0.10 * w, 0.0 + 0.30 * w, 1.62 + 0.10 * w)), (-0.6, 0.3, -1), (-0.2, 0.3, 1), None), "R": (sr + V((0.10, 0.30, 1.1)), (-0.6, 0.6, -0.4), None, None)}
    sarge["grip"] = {"L": "open", "R": "grip"}
    sk = sum((shake(t, at, 0.05) for at, _ in BOOMS[0]), V((0, 0, 0)))
    cam = E + K.mix(V((0.10, 0.55, 1.42)), V((0.14, 1.05, 1.18)), ss(t, 1.5, 2.7)) + sk
    foc = V(you["root"]) + V((0, 0.25 + 0.3 * ss(dive, 0, 0.6), 1.4))
    return dict(cam=(cam, E + V((0.02, -4.0, 1.18)) + sk * 0.6, 28, 3.2, foc), you=you, sarge=sarge, out="war", lights=dict(sun=0.6, outF=170, char=40), beard=0)


def s1(t, d):  # the door shuts... and everything shakes
    th = 64 * (1 - K.clamp((t - 0.05) / 0.62) ** 2.0) if t < 0.67 else 0.0
    bang, boom = 0.67, 1.52
    turn = ss(t, 1.0, 1.36)
    a = math.radians(th)
    leaf = R.HINGE + V((-math.cos(a), -math.sin(a), 0)) * 0.62
    n = V((math.sin(a), -math.cos(a), 0))
    rt = K.mix(leaf + n * 0.52, V((0.62, 2.66, 0)), turn)
    yaw = K.mix(180 + th, 372, turn)
    q = math.exp(-max(0, t - boom) * 2.2) if t > boom else 0
    j = 0.03 * math.sin(t * 60) * q
    sarge = dict(root=rt, yaw=yaw, lean=K.mix(22, -4, turn), head=(K.mix(0, -14 * (t > boom), ss(t, boom, boom + 0.12)), 0, 0), crouch=0.10 * (1 - turn) + 0.12 * q, look=(-0.2, 0.7 * (t > boom)),
                 mouth={"eek": 1 if t > boom else 0.7}, brow=(0.9 * (t > boom), -0.6), lid=0.08, shrug=0.03 * q)  # fmt: skip
    hp = {s: K.mix(leaf + n * 0.05 + V((0, 0, 1.22)) + V((-math.cos(a), -math.sin(a), 0)) * (0.17 * -k), rel(V((0.62, 2.66, 0)), 12, k * 0.44, -0.24, 1.10), turn) for s, k in SIDES}
    sarge["hands"] = {s: (hp[s], (k * 0.8, 0.5, -0.5), None, None) for s, k in SIDES}
    sarge["grip"] = {"L": "open", "R": "open"}
    yr = V((-0.42, 1.55, 0))
    you = sit(yr, 16)
    pant = 0.5 + 0.5 * math.sin(t * 14)
    up = ss(t, boom, boom + 0.12)
    you.update(lean=14 + 5 * pant * (1 - up) - 14 * up, head=(K.mix(4, -20, up), K.mix(-34, 0, ss(t, 0.7, 1.0)), 5 * j * 30), look=(0, 0.8 * up), mouth={"o": (1 - up) * pant, "eek": up, "smile": (1 - up) * (1 - pant)},
               brow=(0.4 + 0.6 * up, -0.7), wide=up, lid=0.1 + blink(t, (1.1,)), shrug=0.04 * up)  # fmt: skip
    rest = {s: rel(yr, 16, k * 0.24, 0.36, 0.52) for s, k in SIDES}
    held = {s: rel(yr, 16, k * 0.29, 0.02, 0.98) + V((j, 0, j)) for s, k in SIDES}
    you["hands"] = {s: (K.mix(rest[s], held[s], up), (k, 0.0, -0.3), (0, -0.1, 1) if up > 0.5 else None, None) for s, k in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    sk = shake(t, bang, 0.02) + shake(t, boom, 0.06) + shake(t, 2.15, 0.035)
    cam = K.mix(V((0.02, -0.95, 1.20)), V((0.05, -0.62, 1.10)), ss(t, 0, d)) + sk
    sw = 24 * math.sin((t - boom) * 7.5) * math.exp(-(t - boom) * 0.5) if t > boom else 3 * math.sin(t * 4)
    fl = 1.0 if t < boom else 0.35 + 0.65 * (math.sin(t * 47) * math.sin(t * 31) > -0.25)
    return dict(cam=(cam, V((0.10, 2.4, 1.18)) + sk * 0.5, 26, 3.4, K.mix(V((0.2, 2.4, 1.3)), V((-0.35, 1.4, 1.0)), ss(t, 1.2, 1.5))), you=you, sarge=sarge, door=th, wheel=-6 * ss(t, 0.72, 1.35) * 1.2, swing=sw, bulb=fl,
                grit=(boom, 0), grit2=2.15, days=1, tins=15, lights=dict(gold=130 * (th > 0.5) * th / 64, char=9), beard=0)  # fmt: skip


def s2(t, d):  # ten days: one tin is missing... and it is walking away
    rt = V((0.70, 2.42, 0))
    o = ss(t, 1.35, 1.6)
    n = K.clamp(t / 1.3) * 5
    bob = abs(math.sin(math.pi * n)) * (1 - o)
    yaw = K.mix(80, 38, o)
    you = dict(root=rt, yaw=yaw, lean=5, head=(-4 + 5 * bob, K.mix(10, -22, o), 4), look=(0.5 * (1 - o), 0.2 - 0.2 * o), lid=0.2 - 0.2 * o, wide=o, brow=(0.3 + 0.7 * o, -0.4 * o), crouch=0.05 * K.spring(t, 1.35, 0.4) * (1 - ss(t, 1.7, 2.0)),
               mouth={"o": 0.8 * bob, "smile": (1 - o) * (1 - 0.8 * bob), "wow": o})  # fmt: skip
    i = min(3, int(n * 0.75))
    tip = V((1.22 + 0.155 * i, 2.86, 1.62 + 0.025 * bob))
    hold = rel(rt, yaw, 0.2, 0.30, 1.0)
    you["hands"] = {"L": (K.mix(tip - V((0.17, 0.12, 0.01)), rel(rt, yaw, 0.36, 0.34, 1.34), o), (0.7, 0.2, -0.8), None if o < 0.5 else (0.4, 0.3, 1), None), "R": (K.mix(hold, rel(rt, yaw, -0.36, 0.34, 1.34), o), (-0.7, 0.2, -0.8), None if o < 0.5 else (-0.4, 0.3, 1), None)}
    you["grip"] = {"L": "point" if o < 0.5 else "open", "R": "relax" if o < 0.5 else "open"}
    x = K.clamp((t - 0.25) / 2.2)
    cp = K.mix(V((1.46, 1.98, 0)), V((-0.10, 1.74, 0)), x)
    st = abs(math.sin(t * 17))
    ms = dict(at=cp + V((0.10, 0.035, 0)), yaw=-76, lean=24, bob=0.012 * st, arms=(-1.6, -1.6))
    cam = K.mix(V((0.24, -0.25, 1.26)), V((0.32, 0.05, 1.24)), ss(t, 0, d))
    return dict(cam=(cam, V((0.80, 2.4, 1.10)), 27, 3.6, K.mix(V((0.95, 2.5, 1.5)), V((0.72, 2.3, 1.5)), o)), you=you, sarge=None, can=(cp + V((0, 0, 0.022 * st)), (0.10 * math.sin(t * 17), 0.06, 0)), mouse=ms, days=10, tins=14, gap=3, table=False,
                lights=dict(char=7), beard=0)  # fmt: skip


def s3(t, d):  # the thief is a mouse: now there are three of you
    look = ss(t, 0.35, 0.75)
    give = ss(t, 1.15, 1.6)
    sal = ss(t, 1.75, 1.95)
    ya, sa = V((-0.66, 2.02, 0)), V((0.12, 2.12, 0))
    dn = 0.50 * look + 0.10
    you = squat(ya, 14, dn, 16 + 20 * look)
    sarge = squat(sa, -14, dn - 0.02, 16 + 20 * look)
    ha = math.sin(t * 16) * sal
    you.update(head=(-6 + 3 * ha, 6, 4), look=(0.25, -0.75), lid=0.12 + blink(t, (1.0,)) + 0.2 * sal, squint=0.3 * sal, brow=(0.9 - 0.3 * give, -0.2), mouth={"wow": look * (1 - give), "grin": give, "smile": 1 - max(look, give)})
    sarge.update(head=(-6 - 3 * ha, -6, -4), look=(-0.25, -0.75), lid=0.12 + blink(t, (1.25,)) + 0.25 * sal, squint=0.35 * sal, brow=(0.9 - 0.3 * give, -0.1), mouth={"o": look * (1 - give), "laugh": sal * 0.8, "smile": 1 - max(look * (1 - give), 0.8 * sal)})
    mp = V((-0.26, 1.22, 0))
    hx = K.mix(rel(ya, 14, 0.24, 0.36, 0.66), mp + V((-0.115, 0.13, 0.275)), give)
    hx = K.mix(hx, rel(ya, 14, 0.28, 0.40, 0.55), ss(t, 1.7, 2.0))
    you["hands"] = {"L": (hx, (0.9, 0.2, 0.2), (0.35, 1, -0.45), None), "R": (rel(ya, 14, -0.27, 0.30, 0.52), (-0.7, 0.6, -0.6), None, None)}
    you["grip"] = {"L": "grip" if t < 1.7 else "relax"}
    sarge["hands"] = {s: (rel(sa, -14, k * 0.29, 0.30, 0.56), (k * 0.8, 0.5, -0.4), (0, -1, -0.5), (0, 0, -1)) for s, k in SIDES}
    jump = 0.05 * math.sin(math.pi * K.clamp((t - 0.62) / 0.22))
    push = K.clamp(t / 0.55)
    can0 = mp + V((-0.12 + 0.20 * (1 - push), -0.02, 0))
    head = mp + V((0, 0, 0.150 + jump + 0.012))
    held = hx + V((0.09, -0.115, -0.045))
    hm = K.mix(held, head + V((0, 0.004, 0.030)), ss(t, 1.52, 1.64)) if t > 1.15 else held
    fear = ss(t, 0.6, 0.72) * (1 - give)
    ms = dict(at=mp + V((0.20 * (1 - push), 0, jump)), yaw=K.mix(-70, 0, ss(t, 0.58, 0.72)), lean=20 * (1 - ss(t, 0.5, 0.6)), bob=0.006 * abs(math.sin(t * 17)) * (push < 1), head=(-14 * (1 - sal), 14 * fear * math.sin(t * 50)),
              arms=(K.mix(-1.5 * (push < 1) - 2.7 * fear, -0.3, give), K.mix(-1.5 * (push < 1) - 2.7 * fear, -2.55, sal)), salute=sal, helm=hm if t < 1.64 else None, hat=t >= 1.64)  # fmt: skip
    cam = K.mix(V((-0.28, -0.42, 0.62)), V((-0.27, 0.06, 0.52)), ss(t, 0.1, 1.9))
    return dict(cam=(cam, K.mix(V((-0.28, 1.7, 0.66)), V((-0.27, 1.6, 0.62)), ss(t, 0, d)), 25, 4.2, mp + V((0, 0.42, 0.2))), you=you, sarge=sarge, mouse=ms, can=(can0, (0, 0, 0.2)), days=10, tins=14, gap=3, lights=dict(char=6, key=1.2), beard=0)


SNAP = ((0.0, 0), (1.10, 1), (1.30, 2), (1.50, 3), (1.70, 4), (1.90, 5), (2.10, 6))


def s4(t, d):  # a seed in an old helmet: the first month flies
    rt = V((0.16, 2.30, 0))
    k = max(i for a, i in SNAP if t >= a)
    you = squat(rt, -64, 0.30, 20)
    face = [
        dict(head=(10, 4, 0), look=(0, -0.5), lid=0.3, mouth="smile", brow=(0.2, 0)),
        dict(head=(16, 0, 10), look=(0, -0.6), lid=0.25, mouth="o", brow=(0.7, 0)),
        dict(head=(24, 10, 18), look=(0, -0.6), lid=1.0, mouth="rest", brow=(0.1, -0.3)),
        dict(head=(6, 24, -8), look=(0.5, 0.2), lid=0.4, mouth="worry", brow=(0.3, -0.6)),
        dict(head=(20, -6, 4), look=(0, -0.7), lid=0.5, squint=0.4, mouth="smirk", brow=(-0.1, 0.4)),
        dict(head=(14, 0, -12), look=(0, -0.5), lid=0.1, mouth="o", brow=(0.8, 0)),
        dict(head=(8 + 3 * math.sin(t * 15), 14, 4), look=(-0.2, -0.4), lid=0.12, mouth="grin", brow=(0.9, 0), squint=0.2),
    ][k]
    you.update(face)
    you["crouch"] += (0, 0.02, 0.08, -0.04, 0.06, -0.02, 0)[k]
    top = R.POT + V((0, 0, 0.19))
    sd = ss(t, 0.0, 0.25)
    hr = K.mix(top + V((0.13, -0.03, 0.30)), rel(rt, -64, 0.10, 0.36, 0.80), ss(t, 0.85, 1.1))
    if k == 6:
        hr = rel(rt, -64, -0.30, 0.22, 1.16 + 0.03 * math.sin(t * 15))
    you["hands"] = {"R": (hr, (-0.8, 0.2, -0.4), (0, 1, -0.7) if k == 0 else (0, 0.3, 1) if k == 6 else None, None), "L": (rel(rt, -64, 0.22, 0.34, 0.66), (0.9, 0.3, 0), None, None)}
    you["grip"] = {"R": "grip" if t < 0.32 or k == 6 else "relax"}
    seed = None
    if t < 0.62:
        fall = K.clamp((t - 0.32) / 0.22)
        seed = K.mix(top + V((0.035, -0.10, 0.215)), top + V((0.0, -0.09, -0.012)), fall * fall)
    g0 = K.spring(t, 1.18, 0.5, 0.8) * (1 - ss(t, 1.92, 1.98))
    g1 = K.spring(t, 1.92, 0.55, 0.8) * K.mix(0.75, 1.0, ss(t, 2.1, d))
    q = ss(t, 1.05, 2.2)
    pulse = 1 + 0.35 * math.exp(-min([(t - a) for a, i in SNAP if t >= a and i] or [9]) * 12)
    cam = K.mix(V((-0.42, -0.10, 1.34)), V((-0.36, 0.24, 1.26)), ss(t, 0, d))
    tb = 1 if t > 1.5 else 0
    ms = dict(at=R.CRATE + V((-0.19, -0.13, 0.475)), yaw=(20, 30, -20, 45, 10, 35, 25)[k], hat=True, arms=(-0.4, -0.4) if k < 6 else (-2.6, -2.6), bob=0.01 * abs(math.sin(t * 15)) * (k == 6))
    return dict(cam=(cam, V((-0.32, 2.6, 1.20)), 29, 3.0, K.mix(top + V((0.05, 0, 0.2)), V((-0.1, 2.3, 1.25)), 0.5)), you=you, sarge=None, seed=seed, days=int(10 + 20 * q), tins=round(14 - 4 * q), plant=(g0, g1, 0), bulb=pulse,
                swing=3 * math.sin(t * 3), mouse=ms, draw=1, lights=dict(char=5, key=pulse), beard=tb, sd=sd)  # fmt: skip


def s5(t, d):  # the radio comes back to life, and everyone dances
    base = dict(days=60, tins=5, draw=2, plant=(0, 1, 0), plants=1.25, beard=2)
    if t < CUTS_IN[5][0]:
        hit = 0.98
        on = t > hit
        ya, sa = V((0.98, 2.42, 0)), V((1.62, 2.40, 0))
        top = R.TABLE + V((-0.05, 0.0, 1.08))
        b = abs(math.sin((t - hit) * 11)) * on
        w = ss(t, hit - 0.42, hit - 0.12)
        h = K.mix(top + V((-0.10, 0.12, 0.12)), top + V((-0.12, 0.12, 0.42)), w) if t < hit - 0.1 else K.mix(top + V((-0.12, 0.12, 0.42)), top + V((-0.10, 0.06, 0.02)), K.clamp((t - hit + 0.1) / 0.1))
        if t > hit + 0.12:
            h = K.mix(top + V((-0.10, 0.06, 0.02)), rel(ya, 0, -0.34, 0.24, 1.42), ss(t, hit + 0.12, hit + 0.4))
        you = dict(root=ya, yaw=4, lean=20 - 6 * on - 3 * b, head=(6 - 8 * b, 0, -4), look=(0.2, -0.5 + 0.5 * on), lid=0.3 - 0.2 * on, brow=(-0.1 + 1.0 * on, 0.5 * (not on)), mouth={"laugh": 1.0 * on, "smirk": 1.0 * (not on)}, crouch=0.03 * b)
        you["hands"] = {"R": (h, (-0.9, 0.3, -0.2), (0, 1, -0.4) if not on else (0, 0, 1), None), "L": (top + V((0.0, 0.16, -0.22)), (0.8, 0.5, -0.3), None, None)}
        you["grip"] = {"R": "grip"}
        sarge = dict(root=sa, yaw=-14, lean=18 - 6 * on, head=(8 - 8 * b, 0, 5), look=(-0.4 * (not on), -0.5 * (not on)), lid=0.35 - 0.2 * on, brow=(0.2 + 0.7 * on, 0.3 * (not on)), mouth={"laugh": 0.9 * on, "rest": 1.0 * (not on), "smile": 0.1 * on}, crouch=0.03 * b)
        sarge["hands"] = {"R": (rel(sa, -14, -0.14, 0.40, 0.86 + 0.5 * ss(t, hit, hit + 0.3)), (-0.8, 0.4, -0.4), (0, 0.2, 1) if on else None, None), "L": (rel(sa, -14, 0.20, 0.40, 0.84), (0.8, 0.4, -0.4), None, None)}
        cam = K.mix(V((1.02, 0.02, 1.26)), V((1.08, 0.22, 1.24)), ss(t, 0, 1.5)) + shake(t, hit, 0.02)
        ms = dict(at=R.TABLE + V((0.27, -0.12, 0.775 + 0.04 * b)), yaw=-25, hat=True, arms=(-2.5 * on, -2.5 * on), head=(0, 0))
        fl = 1.0 if on else 0.15 + 0.5 * (math.sin(t * 40) > 0.3)
        return dict(base, cam=(cam, V((1.24, 2.1, 1.20)), 27, 3.6, V((1.2, 2.1, 1.35))), you=you, sarge=sarge, mouse=ms, dial=14 * fl if on else 1.5 * fl, radio=0.04 * math.sin(t * 60) * math.exp(-max(0, t - hit) * 9) * on, lights=dict(char=8), party=0.35 * on, t0=t)
    u = t - CUTS_IN[5][0]
    bt = u / 0.4  # beats
    hop = abs(math.sin(math.pi * bt))
    sw = math.sin(math.pi * bt)
    al = (int(bt) // 2) % 2
    ya, sa = V((-0.40 + 0.10 * sw, 1.92, 0.10 * hop)), V((0.56 + 0.10 * sw, 1.98, 0.10 * hop))
    ps = {}
    for who, root, ph, yw in (("you", ya, 1, 14), ("sarge", sa, -1, -14)):
        q = ph * sw
        p = dict(root=root, yaw=yw + 16 * q, lean=-4, roll=9 * q, twist=14 * q, head=(-6 + 8 * hop, 0, -10 * q), mouth={"laugh": 0.75, "grin": 0.25}, lid=0.3 + 0.35 * (hop < 0.4), squint=0.4, brow=(0.8, 0), sway=0.05 * q, crouch=0.08 * (1 - hop), knees=0.35, look=(0.3 * ph, 0))
        hi = {"L": 1.66 + 0.10 * q, "R": 1.66 - 0.10 * q} if al else {"L": 1.72 if ph > 0 else 1.05, "R": 1.05 if ph > 0 else 1.72}
        p["hands"] = {s: (rel(root, yw, k * (0.42 + 0.05 * hop), 0.20, hi[s] + 0.05 * hop), (k, 0.2, -0.6), (k * 0.25, 0, 1) if hi[s] > 1.3 else (k * 0.6, 0.6, -0.2), None) for s, k in SIDES}
        p["grip"] = {"L": "open", "R": "open"}
        lf = max(0, q)
        p["feet"] = {"L": (rel(root, yw, 0.16 + 0.10 * lf, 0.10 * lf, 0.16 * lf), 20 * lf), "R": (rel(root, yw, -0.16 - 0.10 * max(0, -q), 0.10 * max(0, -q), 0.16 * max(0, -q)), 20 * max(0, -q))}
        ps[who] = p
    cam = V((0.10 + 0.16 * math.sin(u * 1.4), -0.92 + 0.16 * u, 1.18))
    return dict(base, cam=(cam, V((0.09, 2.0, 1.16)), 25, 4.0, V((0.05, 1.85, 1.4))), you=ps["you"], sarge=ps["sarge"], mouse=dict(on="sarge", yaw=20 * sw, hat=True, bob=0.05 * abs(math.sin(math.pi * bt + 0.5)), arms=(-2.6 + 0.5 * sw, -2.6 - 0.5 * sw)),
                dial=14, table=True, swing=16 * sw, party=1.0, partyb=0.5 + 0.5 * math.cos(math.pi * bt), lights=dict(char=5, key=0.7))  # fmt: skip


def s6(t, d):  # third month: the light dies; one last tin for three
    off = 0.92
    dark = t > off
    fl = 0.0 if dark else 1.0 if t < 0.45 else 0.25 + 0.75 * (math.sin(t * 60) * math.sin(t * 37) > 0)
    ya, sa = V((-0.62, 1.95, 0)), V((0.42, 1.98, 0))
    you, sarge = sit(ya, 18), sit(sa, -20)
    dn = ss(t, off, off + 0.5)
    give = ss(t, 1.75, 2.3)
    you.update(lean=12 + 8 * give, head=(K.mix(-14, 10, dn), K.mix(0, 12, dn), 6 * dn), look=(0.2, K.mix(0.9, -0.55, dn)), lid=0.15 + 0.22 * dn + blink(t, (1.5,)), brow=(0.4, -0.9), mouth={"worry": 1 - 0.7 * give, "smile": 0.7 * give})
    sarge.update(lean=12, head=(K.mix(-14, 12, dn), K.mix(0, -12, dn), -6 * dn), look=(-0.2, K.mix(0.9, -0.6, dn)), lid=0.15 + 0.28 * dn + blink(t, (1.95,)), brow=(0.4, -0.9), mouth={"worry": 1})
    cp = K.mix(V((-0.03, 1.50, 0)), V((0.02, 1.27, 0)), give)
    you["hands"] = {"L": (cp + V((-0.06, 0.17, 0.11)), (0.8, 0.4, 0.2), (0.2, -1, -0.3), None), "R": (rel(ya, 18, -0.24, 0.34, 0.54), (-0.9, 0.2, 0), None, None)}
    sarge["hands"] = {s: (rel(sa, -20, k * 0.22, 0.36, 0.55), (k * 0.7, 0.6, -0.6), None, None) for s, k in SIDES}
    ms = dict(at=V((0.20, 1.17, 0)), yaw=K.mix(150, 40, ss(t, 1.6, 1.9)), hat=True, head=(18 * dn, 0), arms=(-0.5, -0.5))
    cam = K.mix(V((-0.08, -0.62, 0.86)), V((-0.08, -0.22, 0.74)), ss(t, 0.3, d))
    return dict(cam=(cam, V((-0.10, 1.9, 0.74)), 26, 3.2, V((-0.1, 1.65, 0.8))), you=you, sarge=sarge, mouse=ms, can=(cp, (0, 0, 0.3)), lant=(V((-0.24, 1.60, 0)), 2.6 + 0.25 * wob(t, 4, 2.4)) if t > off + 0.22 else (FAR, 0), days=90, tins=0, draw=3, plant=(0, 1, 0), plants=1.7, bulb=fl,
                swing=4 * math.sin(t * 2), beard=3, lights=dict(key=0.03 + 0.97 * fl, cold=1.9 if dark else 1.0, char=5 * fl + 7.5 * ss(t, off + 0.22, off + 0.4)))  # fmt: skip


def s7(t, d):  # but your plant has given you a tomato
    w = ss(t, 1.05, 1.3)
    ya, sa = V((0.12, 2.36, 0)), V((-1.02, 2.12, 0))
    top = R.POT + V((0, 0, 0.19))
    you = squat(ya, -58, 0.24, 14)
    ha = math.sin(t * 17) * ss(t, 1.7, 1.9)
    you.update(head=(8 - 6 * w + 3 * ha, 10, 5), look=(-0.1, -0.35 * (1 - w)), lid=0.42 - 0.38 * w, wide=w, brow=(-0.1 + 1.1 * w, -0.5 * (1 - w)), mouth={"worry": 1 - w, "wow": w * (1 - ss(t, 1.7, 1.9)), "laugh": ss(t, 1.7, 1.9)})
    ln = K.mix(top + V((0.30, -0.42, -0.10)), top + V((0.27, -0.36, 0.10)), ss(t, 0.1, 0.8))
    you["hands"] = {"L": (ln + V((0.0, 0.0, 0.30)), (0.8, 0.0, -0.6), (0, 0.7, -0.2), None), "R": (K.mix(rel(ya, -58, -0.2, 0.3, 0.8), rel(ya, -58, -0.36, 0.20, 1.18 + 0.03 * ha), w), (-0.8, 0.2, -0.4), None if w < 0.5 else (-0.2, 0.2, 1), None)}
    you["grip"] = {"L": "grip", "R": "open" if w > 0.5 else "relax"}
    sarge = squat(sa, 62, 0.26, 14)
    sarge.update(head=(6 - 4 * w - 3 * ha, -8, -5), look=(0.1, -0.35 * (1 - w)), lid=0.45 - 0.38 * w, wide=w, brow=(1.0 * w, -0.5 * (1 - w)), mouth={"worry": 1 - w, "o": w * (1 - ss(t, 1.8, 2.0)), "laugh": ss(t, 1.8, 2.0)})
    sarge["hands"] = {s: (K.mix(rel(sa, 62, k * 0.2, 0.3, 0.72), rel(sa, 62, k * 0.24, 0.22, 1.12), w), (k, 0.2, -0.5), None if w < 0.5 else (-k * 0.3, 0.1, 1), None) for s, k in SIDES}
    sarge["grip"] = {"L": "open", "R": "open"} if w > 0.5 else {}
    hp = abs(math.sin((t - 1.3) * 11)) * (t > 1.3)
    ms = dict(at=R.CRATE + V((-0.20, -0.14, 0.475 + 0.05 * hp)), yaw=0 if t > 1.2 else 160, hat=True, arms=(-0.4 - 2.2 * w, -0.4 - 2.2 * w))
    cam = K.mix(V((-0.42, 0.10, 1.12)), V((-0.44, 0.66, 1.14)), ss(t, 0, 1.7))
    return dict(cam=(cam, V((-0.44, 2.5, 1.10)), 26, 2.8, top + V((0, -0.12, 0.25))), you=you, sarge=sarge, mouse=ms, lant=(ln, 1.5), days=93, tins=0, draw=3, plant=(0, 0, 1), tomato=0.35 + 1.15 * K.spring(t, 1.0, 0.5, 1.0), bulb=0.0, beard=3,
                lights=dict(key=0.14 + 0.45 * w, cold=1.5, char=4 + 4 * w))  # fmt: skip


KNOCK = (1.32, 1.58, 1.84)


def s8(t, d):  # day one hundred: silence... knock, knock, knock
    ya, sa = V((-0.12, 1.78, 0)), V((1.18, 1.80, 0))
    op = 13 * ss(t, 2.62, d + 0.1)
    fear = ss(t, KNOCK[0], KNOCK[0] + 0.1)
    back = ss(t, 2.0, 2.5)
    chew = 0.5 + 0.5 * math.sin(t * 13)
    st = shake(t, KNOCK[0], 0.012) + shake(t, KNOCK[1], 0.012) + shake(t, KNOCK[2], 0.012)
    you = dict(root=ya, yaw=8 + 20 * back, lean=2 - 4 * fear, head=(0, 44 * back, 3), look=(0.0 + 0.8 * fear * (1 - 0.3 * back), 0.1), lid=0.42 * (1 - fear) + 0.02 + blink(t, (0.6,)), wide=fear, brow=(1.0 * fear, -0.7 * fear), shrug=0.045 * fear, crouch=0.05 * fear,
               mouth={"smirk": (1 - fear) * chew, "o": (1 - fear) * 0.25 * (1 - chew), "eek": fear * (1 - back), "worry": back, "smile": (1 - fear) * (1 - chew)})  # fmt: skip
    sarge = dict(root=sa, yaw=-10 - 20 * back, lean=2 - 4 * fear, head=(0, -44 * back, -3), look=(-0.8 * fear * (1 - 0.3 * back), 0.1), lid=0.5 * (1 - fear) + 0.02 + blink(t, (0.85,)), wide=fear, brow=(1.0 * fear, -0.6 * fear), shrug=0.045 * fear, crouch=0.05 * fear,
                 mouth={"rest": 1 - fear, "wow": fear * 0.8 * (1 - back), "worry": back})  # fmt: skip
    for p, r0, y0 in ((you, ya, 8), (sarge, sa, -10)):
        p["hands"] = {s: (K.mix(rel(r0, y0, k * 0.25, 0.12, 0.80), rel(r0, y0, k * 0.13, 0.30, 1.16), fear), (k, 0.3, -0.5), (-k * 0.3, 0.2, 1) if fear > 0.5 else None, None) for s, k in SIDES}
        p["grip"] = {"L": "open", "R": "open"} if fear > 0.5 else {}
    bite = math.sin(math.pi * K.clamp((t - 0.25) / 0.75)) ** 0.6
    th = K.mix(rel(ya, 8, -0.20, 0.32, 1.10), rel(ya, 8, -0.06, 0.335, 1.36), bite)
    you["hands"]["R"], you["grip"] = (th + rel(FAR * 0, 8, -0.05, -0.05, -0.03), (-0.8, 0.2, -0.5), (0.3, 0.3, 1), None), {**you["grip"], "R": "open"}
    you["mouth"] = {"wow": 1} if 0.35 < t < 0.6 else you["mouth"]
    cam = K.mix(V((0.50, -0.62, 1.26)), V((0.53, -0.18, 1.24)), ss(t, 0.2, d)) + st
    return dict(cam=(cam, V((0.53, 2.6, 1.16)), 26, 3.4, K.mix(V((0.0, 1.7, 1.5)), V((0.53, 2.9, 1.3)), ss(t, 2.0, 2.6))), you=you, sarge=sarge, mouse=dict(on="you", yaw=60 * back, hat=True, arms=(-0.4 - 2.2 * fear, -0.4 - 2.2 * fear), bob=0), days=100, tins=0, draw=3,
                plant=(0, 0, 1), tomato=0.95, toma=th + V((0, 0, 0.03)), table=False, door=op, wheel=5.5 * ss(t, 2.0, 2.65), knock=[t - q for q in KNOCK if t >= q], bulb=0.55 + 0.06 * wob(t, 3, 2), beard=3, grit=(KNOCK[0], 1), lights=dict(gold=260 * op / 13, char=4 * (1 - 0.4 * back), key=0.85))  # fmt: skip


def s9(t, d):  # flowers: and the soldier of the other side takes your hand
    go = 3.35
    hold = E + V((0.02, -1.98, 1.12))
    y0, b0 = E + V((-0.62, -1.80, 0)), E + V((0.66, -2.02, 0))
    run = max(0, t - go)
    dist = 2.6 * run + 1.3 * run * run
    f = V((0, -1, 0))
    en = ss(t, 0.35, 1.45)
    if run <= 0:
        yr = K.mix(E + V((-0.72, -0.05, 0)), y0, en)
        you = walk(dict(), yr, 40, 1.75 * en, 0.42, 0.10, 0.2, 0.02, legx=0.1) if en < 0.98 else dict(root=y0)
        you.update(yaw=K.mix(24, 112, ss(t, 0.8, 1.5)))
        blue = dict(root=b0, yaw=K.mix(-160, -112, ss(t, 0.9, 1.4)))
    else:
        you = walk(dict(), y0 + f * dist + V((0.12 * min(1, run * 2), 0, 0)), K.mix(112, 8, ss(run, 0, 0.3)), dist, 0.60, 0.22, 0.8, 0.05, legx=0.1)
        blue = walk(dict(), b0 + f * dist - V((0.12 * min(1, run * 2), 0, 0)), K.mix(-112, -12, ss(run, 0, 0.3)), dist + 0.6, 0.60, 0.22, 0.8, 0.05, legx=0.1)
    wv = math.sin(t * 13)
    sh = ss(t, 1.35, 1.7)
    pump = 0.05 * math.sin((t - 1.6) * 12) * ss(t, 1.6, 1.8) * (1 - ss(t, 2.6, 2.9))
    cry = ss(t, 2.95, 3.15)
    joy = ss(t, 0.9, 1.4)
    you.update(lean=3 + 9 * (run > 0), head=(-3, 6 * (run <= 0), 4), mouth={"wow": 1 - joy, "grin": joy}, lid=0.05 + blink(t, (1.2, 2.3)), wide=1 - joy, brow=(0.9, -0.1), look=(-0.2 * joy, 0))
    blue.update(lean=3 + 9 * (run > 0), head=(-3 - 6 * cry, K.mix(0, 34, cry * (run <= 0)), -4), mouth={"grin": 1 - cry, "wow": cry} if t < go else {"laugh": 1}, lid=0.12 + blink(t, (0.8, 2.0)), brow=(0.7, 0), look=(0.0, 0), squint=0.2 * (1 - cry))
    yb, bb = V(you["root"]), V(blue["root"])
    h = K.mix(K.mix(yb + V((0.18, -0.10, 0.80)), hold + V((-0.05, 0, pump)), sh), (yb + bb) / 2 + V((-0.02, 0.02, 1.00 + 0.05 * math.sin(run * 12))), ss(run, 0, 0.2))
    g = K.mix(K.mix(b0 + V((-0.38, 0.30, 1.02)), hold + V((0.05, 0, pump)), sh), (yb + bb) / 2 + V((0.04, 0.02, 1.00 + 0.05 * math.sin(run * 12))), ss(run, 0, 0.2))
    you["hands"] = {"L": (h, (0.4, 0.8, -0.7), None, None)}
    blue["hands"] = {"R": (g, (-0.4, 0.8, -0.7), None, None)}
    if run <= 0:
        up = K.mix(1 - ss(t, 0.95, 1.3), 1, cry)
        blue["hands"]["L"] = (K.mix(rel(b0, blue["yaw"], 0.27, 0.08, 0.84), rel(b0, blue["yaw"], 0.44 + 0.08 * wv, 0.12, 1.76), up), (0.8, 0.3, -0.6), (0.2 * wv, 0, 1) if up > 0.5 else None, None)
    blue["grip"] = {"L": "open", "R": "open" if t < 1.6 else "grip"}
    you["grip"] = {"L": "open" if t < 1.6 else "grip"}
    # the sergeant jumps for joy further on
    hop = abs(math.sin(t * 6.5))
    sr = E + V((0.02, -5.4 - 1.35 * dist, 0.22 * hop))
    sarge = dict(root=sr, yaw=180 + 14 * math.sin(t * 3.2), lean=-6, head=(-8, 0, 6 * math.sin(t * 6.5)), mouth="laugh", lid=0.5, squint=0.4, brow=(0.9, 0), crouch=0.10 * (1 - hop))
    sarge["hands"] = {s: (sr + V((-k * 0.40, 0.05, 1.78 + 0.05 * math.sin(t * 13 + k))), (k, 0.2, -0.4), (k * 0.2, 0, 1), None) for s, k in SIDES}
    sarge["grip"] = {"L": "open", "R": "open"}
    cam = E + K.mix(V((0.08, 1.45, 1.40)), V((0.10, 0.55, 1.42)), 1 - (1 - K.clamp(t / 1.3)) ** 2.5)
    return dict(cam=(cam, E + V((0.02, -4.0, 1.18)), 28, 3.6, E + V((0, K.mix(-3.2, -1.95, ss(t, 0.5, 1.1)) - 0.7 * dist, 1.4))), you=you, sarge=sarge, blue=blue, mouse=dict(on="sarge", yaw=180, hat=True, arms=(-2.6, -2.6), bob=0.03 * hop), out="peace",
                lights=dict(sun=4.2, outF=110, char=11), beard=3)  # fmt: skip


FN = (s0, s1, s2, s3, s4, s5, s6, s7, s8, s9)


def pose_mouse(B, f, r, s, heads):
    q, m = s.get("mouse"), r["mouse"]
    if not q:
        B.put(m["root"], "location", f, FAR)
        B.put(m["helm"], "location", f, FAR)
        return
    if "on" in q:
        at = heads[q["on"]] + V((0, 0.01, 0.302 + q.get("bob", 0)))
    else:
        at = V(q["at"]) + V((0, 0, q.get("bob", 0)))
    yaw, lean = math.radians(q.get("yaw", 0)), math.radians(q.get("lean", 0))
    B.put(m["root"], "location", f, at)
    B.put(m["root"], "rotation_euler", f, (lean, 0, yaw))
    hd = q.get("head", (0, 0))
    B.put(m["head"], "rotation_euler", f, (math.radians(hd[0]), 0, math.radians(hd[1])))
    for (s_, k), a in zip(SIDES, q.get("arms", (-0.3, -0.3)), strict=True):
        w = K.clamp((-a - 1.6) / 0.7)  # low angles swing the arm forward, high ones raise it at his side
        B.put(m["arms"][s_], "rotation_euler", f, (K.mix(a, -0.45, w), -k * K.mix(0.15, 0.92 * -a, w), 0))
    M = K.Matrix.Translation(at) @ K.Euler((lean, 0, yaw)).to_matrix().to_4x4()
    H = M @ K.Matrix.Translation((0, -0.006, 0.150)) @ K.Euler((math.radians(hd[0]), 0, math.radians(hd[1]))).to_matrix().to_4x4()
    if q.get("hat"):
        B.put(m["helm"], "location", f, H @ V((0, 0.004, 0.036)))
        B.put(m["helm"], "rotation_euler", f, (H @ K.Euler((-0.12, 0, 0)).to_matrix().to_4x4()).to_euler())
    else:
        B.put(m["helm"], "location", f, q.get("helm") or FAR)
        B.put(m["helm"], "rotation_euler", f, (-0.12, 0, 0))


def animate(r, who, cam, only=None):
    B = K.Bake()
    cuts = [a + n for a, n in SHOTS]
    for i, cc in CUTS_IN.items():
        cuts += [SHOTS[i][0] + math.ceil(c * FPS - 1e-6) for c in cc]
    base = {n: r[n].data.energy for n in ("key", "cold", "lamp", "lantL")}
    away = dict(root=FAR)
    vis = lambda o, f, on: B.put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
    for i, (a, n) in enumerate(SHOTS):
        if only is not None and i not in only:
            continue
        for k in range(n):
            f, t = a + k + 1, k / FPS
            s = FN[i](t, n / FPS)
            heads = {}
            for nm, p in who.items():
                p.pose(B, f, s.get(nm) or away)
                heads[nm] = V(p.headpos)
            for j, o in enumerate(who["you"].beards):
                vis(o, f, s.get("beard", 0) == j + 1)
            pose_mouse(B, f, r, s, heads)
            loc, tgt, lens, fst, foc = s["cam"]
            ST.aim(B, cam, f, loc, tgt, lens, fst * 0.62, foc, 0.007)
            B.put(r["door"], "rotation_euler", f, (0, 0, math.radians(s.get("door", 0))))
            kn = sum(math.exp(-q * 22) for q in s.get("knock", ()))
            B.put(r["door"], "location", f, R.HINGE + V((0, -0.035 * kn, 0)))
            B.put(r["wheel"], "rotation_euler", f, (0, s.get("wheel", 0), 0))
            B.put(r["pend"], "rotation_euler", f, (math.radians(s.get("swing", 0)) * 0.35, math.radians(s.get("swing", 0)), 0))
            bl, inside = s.get("bulb", 1.0), "out" not in s
            B.put(r["bulbm"].node_tree, 'nodes["Emission"].inputs[1].default_value', f, 26 * bl + 0.02)
            B.put(r["dial"].node_tree, 'nodes["Emission"].inputs[1].default_value', f, s.get("dial", 0.05))
            L = s.get("lights", {})
            B.put(r["lamp"].data, "energy", f, base["lamp"] * bl * inside)
            for nm in ("key", "cold"):
                B.put(r[nm].data, "energy", f, base[nm] * L.get(nm, 1.0) * inside)
            B.put(r["gold"].data, "energy", f, L.get("gold", 0))
            vis(r["glowout"], f, s.get("door", 0) > 0.05)
            B.put(r["sun"].data, "energy", f, L.get("sun", 0))
            B.put(r["outF"].data, "energy", f, L.get("outF", 0))
            pb = s.get("partyb", 0.5)
            for o, w in zip(r["party"], (pb, 1 - pb), strict=True):
                B.put(o.data, "energy", f, 120 * s.get("party", 0) * (0.25 + w))
            c = (V(loc) - V(foc)).normalized()
            B.put(r["charL"], "location", f, V(foc) + c * 0.75 + V((-c.y, c.x, 0)) * -0.45 + V((0, 0, 0.45)))
            B.put(r["charL"].data, "energy", f, L.get("char", 5))
            lp, lw = s.get("lant", (FAR, 0))
            B.put(r["lant"], "location", f, lp)
            B.put(r["lantL"].data, "energy", f, base["lantL"] * lw)
            cp, cr = s.get("can", (FAR, (0, 0, 0)))
            B.put(r["can"], "location", f, cp)
            B.put(r["can"], "rotation_euler", f, cr)
            B.put(r["table"], "location", f, R.TABLE if s.get("table", True) else FAR)
            B.put(r["radio"], "rotation_euler", f, (0, s.get("radio", 0), 0))
            for j, o in enumerate(r["marks"]):
                vis(o, f, inside and j < s.get("days", 0))
            for j, o in enumerate(r["cans"]):
                on = j < s.get("tins", 0) and j != s.get("gap", -1)
                for x in (o, *o.children):
                    vis(x, f, on)
            for j, o in enumerate(r["draw"]):
                for x in o.children:
                    vis(x, f, j < s.get("draw", 0))
            pl = s.get("plant", (0, 0, 0))
            for g, x in zip(r["plant"], pl, strict=True):
                x *= s.get("plants", 1.0) if g is r["plant"][1] else 1
                q = max(1e-3, x) * (1 + 0.0)
                B.put(g, "scale", f, (q, q, q))
                B.put(g, "rotation_euler", f, (0.03 * wob(f / FPS, 4), 0.03 * wob(f / FPS, 5), 0))
            q = max(1e-3, s.get("tomato", 0) * pl[2])
            B.put(r["tomato"], "scale", f, (q, q, q))
            B.put(r["tomato"], "location", f, s.get("toma") or R.POT + V((-0.02, -0.17, 0.49)))
            B.put(r["tomato"], "rotation_euler", f, (0.05 * wob(f / FPS, 7, 1), 0.05 * wob(f / FPS, 8, 1), 0))
            B.put(r["seed"], "location", f, s.get("seed") or FAR)
            # dust and grit from the ceiling
            gr = s.get("grit")
            for j, o in enumerate(r["grit"]):
                pos = FAR
                if gr:
                    t1 = gr[0] + (j * 0.37 % 1) * 0.35
                    if s.get("grit2") and j % 3 == 0:
                        t1 = s["grit2"] + (j * 0.37 % 1) * 0.2
                    u = t - t1
                    if u > 0:
                        x0 = -0.9 + 2.1 * (j * 0.618 % 1) if not gr[1] else 0.0 + 1.1 * (j * 0.618 % 1)
                        y0 = 0.7 + 2.1 * (j * 0.414 % 1) if not gr[1] else R.BACK - 0.14
                        z = (2.95 if not gr[1] else 2.0) - 4.9 * u * u
                        pos = (x0, y0, max(0.012, z))
                        B.put(o, "rotation_euler", f, (u * 6 + j, u * 4, j) if z > 0.02 else (0, 0, j))
                B.put(o, "location", f, pos)
            out = s.get("out")
            for nm in ("war", "peace"):
                for o in r[nm]:
                    vis(o, f, out == nm)
            for q, bm in enumerate(r["boom"]):
                bb = BOOMS.get(i, ())
                u = t - bb[q][0] if q < len(bb) else -1
                p0 = E + V(bb[q][1]) if q < len(bb) else FAR
                on = u >= 0
                g = 1 - math.exp(-7 * max(0, u))
                fade = 1 - ss(u, 0.75, 1.7)
                for o, dr, sz in bm["puffs"]:
                    B.put(o, "location", f, p0 + dr * (0.25 + 1.15 * g) + V((0, 0, 0.55 * u)) if on and fade > 0.02 else FAR)
                    z = max(1e-3, sz * (0.35 + 0.95 * g) * fade)
                    B.put(o, "scale", f, (z, z, z))
                for j, (o, v) in enumerate(bm["clods"]):
                    pz = p0 + V((v.x * u, v.y * u, v.z * u - 4.9 * u * u)) if on else FAR
                    B.put(o, "location", f, pz if pz.z > -0.5 else FAR)
                    B.put(o, "rotation_euler", f, (u * 9 + j, u * 7, j))
                cz = max(1e-3, 0.75 * math.sin(math.pi * K.clamp(u / 0.26))) if on else 1e-3
                B.put(bm["core"], "location", f, p0 + V((0, 0, 0.35)) if on and u < 0.26 else FAR)
                B.put(bm["core"], "scale", f, (cz, cz, cz))
                B.put(bm["light"], "location", f, p0 + V((0, 0.6, 1.2)) if on else FAR)
                B.put(bm["light"].data, "energy", f, 3200 * math.exp(-9 * u) if on else 0)
    B.write(cuts)
