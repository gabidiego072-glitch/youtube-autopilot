"""The eight beats of "100 días escondido en un centro comercial", frame by frame."""

from __future__ import annotations

import json
import math
from pathlib import Path

from film3d.bunker.shots import pose_mouse, rel, shake, squat
from film3d.centro import mall as M
from film3d.escondite.shots import blink, walk
from film3d.lib import kit as K
from film3d.lib import studio as ST

V, ss, FAR, W, H, BD, C, CL = K.V, K.ss, M.FAR, M.W, M.H, M.B, M.C, M.CLAW
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.50, 0.95, 0.75, 1.00, 1.05, 0.70, 1.15, 1.75]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {1: (1.20,), 4: (2.05,)}
SIDES = (("L", 1), ("R", -1))
OPEN = 0.22  # the tent
WAKE = 2.62  # the dummies


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


def arm(root, yaw, k, x, y, z, d=(0, -1, 0.2), pole=None):
    return (rel(root, yaw, k * x, y, z), pole or (k * 0.8, 0.4, -0.4), d, None)


def s0(t, d):  # who is that among the teddies?
    pas = K.clamp(t / 1.5)
    gx = K.mix(-1.02, 2.4, K.clamp(t / 2.0))
    out = ss(t, 1.75, 2.1)
    root = CL + V((-0.02, 0.05, 0.30))
    you = dict(root=root, yaw=0, crouch=0.05, lean=2 + 5 * out, head=(-2, 10 * math.sin(pas * 3) * (1 - out), 4 + 5 * out), look=(K.mix(-0.95, 0.95, ss(t, 0.2, 1.5)) * (1 - out), 0), lid=0.02 + 0.98 * bump(t, 2.75, 0.20) * 0 + blink(t, (1.95,)), wide=1 - out, brow=(1.0 - 0.3 * out, -0.7 + 0.7 * out), mouth={"eek": 1 - out, "grin": out})
    if t > 2.45:  # a wink
        you["lid"] = (0.08, 0.98 * bump(t, 2.78, 0.34))
    s = ss(t, 2.0, 2.35)
    hush = K.mix(V((-0.24, -0.34, 1.16)), V((-0.05, -0.335, 1.44)), s)
    you["hands"] = {"L": (root + V((0.27, -0.43, 1.17)), (0.9, 0.4, -0.5), (0, -0.4, 1), (0, -1, 0)), "R": (root + hush, (-0.9, 0.3, -0.5), (0.05, -0.2, 1), (0, -1, 0) if s < 0.4 else (0.9, 0, -0.2))}
    you["grip"] = {"L": "open", "R": "point" if s > 0.4 else "open"}
    guard = walk({}, CL + V((gx, -1.25, 0)), 90, gx + 2, 0.5, 0.10, 0.4, 0.03, legx=0.1)
    guard.update(head=(0, 8, 0), mouth="rest", lid=0.35, brow=(-0.2, 0.7))
    tw = CL + V((gx + 0.34, -1.20, 1.12))
    guard["hands"] = {"L": (tw, (0.7, 0.4, -0.6), (0, -1, 0), None)}
    guard["grip"] = {"L": "grip"}
    ms = dict(on="you", yaw=0, head=(4 * math.sin(t * 7), K.mix(-30, 30, ss(t, 0.2, 1.5)) * (1 - out)), arms=(-0.3, K.mix(-0.3, -2.3, ss(t, 2.2, 2.4))), hat=True)
    cam = K.mix(CL + V((0.22, -3.7, 1.66)), CL + V((0.0, -2.75, 1.62)), ss(t, 0, d))
    return dict(cam=(cam, CL + V((0, 0, 1.52)), 34, 3.0, CL + V((0, -0.3, 1.6))), you=you, guard=guard if t < 2.1 else None, mouse=ms, torch=(tw + V((0.02, 0, 0.03)), V((1, 0.42 * math.sin(t * 2.4), 0.02)), 260), claw=(0.42 * math.sin(t * 1.5) + 0.35, 0), beard=1, lights=dict(claw=40, clawk=60, char=5))


def s1(t, d):  # the shutters fall: it is all yours
    c = CUTS_IN[1][0]
    if t < c:
        up = K.spring(t, 0.50, 0.45, 1.0)
        root = H + V((-0.62, 0.10, -1.45 + 1.10 * up))
        you = dict(root=root, yaw=8, crouch=0.05, lean=4, head=(-4, 14, 5), look=(0.5, 0), lid=0.05, wide=0.6, brow=(1, 0.1), mouth={"grin": 1})
        you["hands"] = {s: arm(root, 8, k, 0.30, 0.30, 1.12, (0, -0.3, 1)) for s, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
        ms = dict(on="you", yaw=8, head=(0, 10), hat=True, arms=(-2.4 * up, -2.4 * up))
        cam = H + V((0.35, -2.9, 1.35))
        return dict(cam=(cam + shake(t, 0.46, 0.05), H + V((-0.12, 3.5, 1.85)), 31, 3.2, K.mix(H + V((0, 8, 1.5)), root + V((0, 0, 1.5)), ss(t, 0.4, 0.7))), you=you, mouse=ms, shut=ss(t, 0.02, 0.46) ** 2, hedge=1, lights=dict(hallk=300, char=9 * up))
    u = t - c
    y = 8.6 - 4.3 * u
    x = 0.55 * math.sin(u * 2.3)
    tr = H + V((x, y, 0.0))
    yaw = -14 * math.cos(u * 2.3)
    lean = 10
    a = math.radians(yaw)
    f = lambda q: tr + V((q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a), q[2]))  # noqa: E731
    root = f((0, 0.93, 0.17))
    kick = ss(u, 0.75, 1.0)
    you = dict(root=root, yaw=yaw, lean=lean - 8 * kick, crouch=0.10, roll=6 * math.sin(u * 2.3), head=(-8 - 6 * kick, 0, 6 * math.sin(u * 5)), look=(0, 0), lid=0.05, wide=0.5, brow=(1, -0.1), mouth={"laugh": 1})
    you["feet"] = {"L": (f((0.10, 0.60, 0.18)), 8), "R": (f((-0.13, 0.95 + 0.45 * kick, 0.18 + 0.35 * kick)), 45 * kick)}
    hr = K.mix(f((-0.19, 0.67, 1.03)), root + V((-0.46, -0.10, 1.80)), kick)
    you["hands"] = {"L": (f((0.19, 0.67, 1.03)), (0.8, 0.5, -0.3), (0, -1, 0.1), (0, 0, -1)), "R": (hr, (-0.8, 0.5, -0.3), (0, -1, 0.1) if kick < 0.5 else (0, 0, 1), None)}
    you["grip"] = {"L": "grip", "R": "grip"}
    ms = dict(at=f((0, -0.50, 0.93)), yaw=yaw, lean=8, head=(-6, 5 * math.sin(u * 9)), arms=(-2.5, -2.5), hat=True, bob=0.012 * abs(math.sin(u * 14)))
    cam = H + V((-0.30 + 0.2 * x, y - 2.75 + 0.30 * u, 0.98 + 0.10 * u))
    return dict(cam=(cam + V((0, 0, 0.006 * math.sin(u * 40))), H + V((x * 0.9, y, 1.20)), 28, 3.2, tr + V((0, 0, 1.2))), you=you, mouse=ms, trolley=(tr, yaw), shut=1, lights=dict(hallk=260, char=9))


def inbed(t, sleep=1.0):
    root = BD + V((-0.42, 1.40, -0.07))
    y = dict(root=root, yaw=0, lean=-24, crouch=0.12, head=(8, 0, 6), knees=0.05, lid=1.0, brow=(0.4, -0.2), mouth={"smile": 1}, beard=1)
    y["feet"] = {s: (root + V((k * 0.12, -0.78, 0.74)), -60) for s, k in SIDES}
    y["hands"] = {s: (root + V((k * 0.27, -0.27, 1.13)), (k, 0.2, -0.2), (-k * 0.5, -0.8, -0.1), (0, 0, -1)) for s, k in SIDES}
    y["grip"] = {"L": "relax", "R": "relax"}
    _ = sleep
    return y


def s2(t, d):  # the king of the bed shop
    you = inbed(t)
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 1.5)
    you["mouth"] = {"o": 0.75 * br, "smile": 1 - 0.75 * br}
    you["shrug"] = 0.018 * br
    you["head"] = (8 - 5 * br, 6, 8)
    ms = dict(at=BD + V((0.20, 1.42, 0.86)), yaw=-14, lean=-0.4, head=(10 - 8 * br, 0), arms=(-0.4, -0.4), hat=True, bob=0.008 * br)
    cam = K.mix(BD + V((0.30, -0.95, 1.95)), BD + V((0.10, -2.35, 2.05)), ss(t, 0.0, d * 0.9))
    tg = K.mix(BD + V((-0.10, 1.5, 1.22)), BD + V((0.05, 1.3, 1.10)), ss(t, 0, d * 0.9))
    return dict(cam=(cam, tg, K.mix(38, 31, ss(t, 0, d)), 3.2, BD + V((-0.35, 1.3, 1.3))), you=you, mouse=ms, tag=14 * math.exp(-t * 0.7) * math.sin(t * 5), beard=1, lights=dict(bedk=95, bedc=70, char=7))


def dummy(x, pose, yaw=0):
    root = W + V((x, 0.35, 0.42))
    p = dict(root=root, yaw=yaw, lid=1.0, mouth="rest", brow=(0, 0), head=(0, 0, 0))
    if pose == 0:  # one hand on the hip, the other says hello
        p["hands"] = {"R": (rel(root, yaw, -0.42, 0.10, 1.55), (-1, 0.2, -0.5), (-0.1, 0, 1), (0, -1, 0)), "L": (rel(root, yaw, 0.27, 0.02, 0.95), (1, 0.5, 0), (-0.9, 0, -0.4), None)}
    else:
        p["hands"] = {"L": (rel(root, yaw, 0.45, 0.12, 1.20), (0.8, 0.5, -0.5), (0.8, -0.4, 0.4), (0, 0, 1)), "R": (rel(root, yaw, -0.27, 0.02, 0.95), (-1, 0.5, 0), (0.9, 0, -0.4), None)}
    p["grip"] = {"L": "open", "R": "open"}
    return p


def s3(t, d):  # do not breathe
    gx = K.keys(t, [(0, -2.6), (1.05, -0.62), (2.35, -0.50), (d, 2.3)])
    stop = ss(t, 0.95, 1.1) * (1 - ss(t, 2.4, 2.55))
    fr = K.clamp((t - 0.42) / 0.12)
    root = W + V((0, 0.12, 0.42))
    tre = 0.004 * math.sin(t * 50) * fr
    you = dict(root=root + V((tre, 0, 0)), yaw=0, lean=-3, roll=-7 * fr, head=(0, 0, 9 * fr), look=(K.mix(-0.9, 0, fr) + 0.85 * bump(t, 2.95, 0.5), 0), lid=0.02, wide=1, brow=(1, -0.6 + 0.6 * fr), mouth={"eek": 1 - 0.6 * fr, "smile": 0.0, "grin": 0.6 * fr})
    you["hands"] = {"R": (root + K.mix(V((-0.3, -0.25, 1.0)), V((-0.40, -0.18, 1.62)), fr), (-1, 0.2, -0.5), (-0.5, -0.2, 1), (0, -1, 0)), "L": (root + K.mix(V((0.3, -0.25, 1.0)), V((0.30, 0.02, 0.96)), fr), (1, 0.5, 0), (-0.9, 0, -0.4), None)}
    you["grip"] = {"L": "open", "R": "open"}
    you["feet"] = {"L": (root + V((0.14, 0, 0)), 0), "R": (root + V((-0.14, -0.14 * fr, 0)), 22 * fr)}
    ms = dict(at=W + V((0.60, -0.28, 0.42)), yaw=-6, head=(0, 0), arms=(K.mix(-0.3, -2.6, fr), K.mix(-0.3, -0.5, fr)), hat=True, s=1)
    guard = walk({}, W + V((gx, -1.35, 0)), K.mix(90, 152, stop), gx, 0.5, 0.09, 0.35, 0.03, legx=0.1)
    guard.update(head=(0, 12 * stop, 0), lean=6 * stop, mouth="rest", lid=0.3, brow=(0.3, 0.8), look=(0.2, 0))
    tw = guard["root"] + K.mix(V((0.34, 0.05, 1.12)), V((0.36, 0.22, 1.16)), stop)
    guard["hands"] = {"L": (tw, (0.7, 0.4, -0.6), (0, -1, 0), None)}
    guard["grip"] = {"L": "grip"}
    aim = K.mix(V((1.0, 0.35, 0.05)), root + V((0.45 * math.sin((t - 1.3) * 3.2) * (t > 1.3), 0, 1.45)) - tw, stop)
    cam = K.mix(W + V((0.35, -3.75, 1.62)), W + V((0.55, -3.0, 1.70)), ss(t, 0.2, d))
    return dict(cam=(cam, W + V((0.06, 0.2, 1.50)), 33, 3.6, root + V((0, -0.1, 1.5))), you=you, guard=guard, dum1=dummy(-1.05, 0, 8), dum2=dummy(1.08, 1, -8), mouse=ms, torch=(tw + V((0, 0, 0.03)), aim, 300), sweat=(root + V((-0.13, -0.19, 1.78 - 0.13 * ss(t, 1.5, 2.5)))) if t > 1.4 else None, beard=2, lights=dict(win=105, winc=60, char=5))


def s4(t, d):  # a hand
    c = CUTS_IN[4][0]
    bk = BD + V((0.50, 1.05, 0.78))
    base = dict(beard=3, bucket=(bk, 1.0))
    if t < c:
        you = inbed(t)
        br = 0.5 + 0.5 * math.sin(t * 4)
        you.update(mouth={"o": 0.6 * br, "smile": 1 - 0.6 * br}, head=(9, -14, 10))
        go = ss(t, 0.35, 0.95)
        back = ss(t, 1.30, 1.8)
        x = go * (1 - back)
        # he kneels on the far side: only the arm shows
        root = BD + V((1.24, 0.92, -0.45))
        hd = K.mix(BD + V((1.00, 1.0, 0.95)), bk + V((0.16, -0.06, 0.38)), x) + V((0, 0, 0.13 * math.sin(math.pi * x)))
        guard = dict(root=root, yaw=-90, head=(0, 0, 0), hands={"R": (hd, (0, 0.4, 0.8), (0, -0.8, -0.6 + 0.9 * back), None), "L": (root + V((0, 0, 0.7)), None)}, grip={"R": "grip" if t > 1.12 else "open", "L": "relax"})
        cam = K.mix(BD + V((0.62, -1.25, 1.72)), BD + V((0.50, -0.98, 1.66)), ss(t, 0, c))
        return dict(base, cam=(cam, BD + V((0.10, 1.2, 1.04)), 36, 3.0, bk + V((0, -0.05, 0.25))), you=you, pyj=guard, mouse=dict(at=BD + V((-0.10, 1.36, 0.92)), yaw=10, lean=0, head=(12, 0), arms=(-0.4, -0.4), hat=True), handcorn=hd + V((-0.02, -0.10, -0.03)) if 1.12 < t else None, lights=dict(bedk=70, bedc=80, char=6))
    u = t - c
    you = inbed(t)
    g = ss(u, 0.05, 0.25)
    ac = ss(u, 0.95, 1.2)
    root = you["root"]
    you.update(lean=-24 + 24 * g, lid=0.02 + blink(u, (0.8,)), wide=1 - ac, brow=(1, -0.3 + 1.0 * ac), head=(12 - 6 * ac, 28 * ac, 5), look=(0.4 * ac, -0.6 * (1 - ac)), mouth={"wow": 1 - ac, "worry": ac})
    b2 = root + V((0.12, -0.52, 1.14))
    you["hands"] = {s: (b2 + V((k * 0.19, 0.03, 0.16)), (k, 0.3, -0.4), (-k * 0.6, -0.6, 0.2), None) for s, k in SIDES}
    you["grip"] = {"L": "relax", "R": "relax"}
    sh = ss(u, 1.15, 1.35)
    ms = dict(at=BD + V((0.42, 1.14, 0.80)), yaw=-34, head=(0, -14 * math.sin(max(0, u - 1.25) * 14) * sh), arms=(-2.1 * sh - 0.3, -2.1 * sh - 0.3), hat=True)
    cam = K.mix(BD + V((0.34, -1.05, 1.62)), BD + V((0.22, -0.72, 1.55)), ss(u, 0, d - c))
    return dict(base, cam=(cam, BD + V((-0.08, 1.2, 1.24)), 30, 3.0, root + V((0.05, -0.2, 1.4))), you=you, mouse=ms, bucket=(b2, 0.0, 62, 0), fly=(b2 + V((0, -0.16, 0.25)), u), lights=dict(bedk=95, bedc=60, char=7))


def s5(t, d):  # crumbs, and a light that should not be there
    st = K.clamp(t / 1.7)
    root = C + V((K.mix(-1.95, -1.22, st), K.mix(-2.15, -1.70, st), 0))
    yaw = 128
    you = walk(dict(crouch=0.22, lean=20), root, yaw, 1.0 * st, 0.32, 0.10, 0.2, 0.03, legx=0.1)
    s = ss(t, 1.6, 1.85)
    you.update(crouch=0.24, head=(-2, 14 * s - 26, 0), lid=0.05, wide=0.4 + 0.6 * s, look=(-0.3, -0.2 * (1 - s)), brow=(0.9, -0.5), mouth={"o": 1 - s, "eek": s})
    you["hands"] = {s_: arm(root, yaw, k, 0.24, 0.34, 1.02, (0, -0.5, 1)) for s_, k in SIDES}
    you["grip"] = {"L": "relax", "R": "relax"}
    mun = 0.5 + 0.5 * math.sin(t * 9)
    pr = C + V((0.10, 0.95, -0.32))
    pyj = dict(root=pr, yaw=70, crouch=0.10, lean=8, head=(10 * mun, 0, 0), mouth={"o": mun}, lid=0.3)
    pyj["hands"] = {"R": (pr + K.mix(V((0.50, -0.05, 1.05)), V((0.28, -0.02, 1.48)), mun), (0, 0.8, -0.5), None, None), "L": (pr + V((0.45, 0.1, 0.95)), None)}
    cam = K.mix(C + V((-1.75, -4.5, 1.80)), C + V((-0.55, -4.3, 1.66)), ss(t, 0, d))
    return dict(cam=(cam, K.mix(C + V((-0.75, -0.8, 0.90)), C + V((-0.42, -0.2, 1.08)), ss(t, 0, d)), 30, 3.6, K.mix(root + V((0, 0, 1.3)), C + V((0, 0, 1.1)), ss(t, 1.0, 1.6))), you=you, pyj=pyj, mouse=dict(on="you", yaw=yaw - 40, head=(0, 0), arms=(-0.4, -0.4 - 1.9 * s), hat=True), flap=0, beard=3, lights=dict(campk=75, tent=330, char=5))


def s6(t, d):  # him?!
    op = K.spring(t, OPEN - 0.12, 0.45, 0.9)
    calm = ss(t, 1.25, 1.6)
    pr = C + V((0.04, 0.62, -0.34))
    ju = 0.10 * bump(t, OPEN + 0.12, 0.25)
    pyj = dict(root=pr + V((0, 0, ju)), yaw=-4, crouch=0.12, lean=2, shrug=0.05 * (1 - calm), head=(-2 + 6 * calm, 6 * calm, 7 * calm), look=(-0.35, -0.05), lid=0.02 + blink(t, (1.35, 1.6)), wide=1 - calm, brow=(1, -0.5 * (1 - calm) - 0.6 * calm), mouth={"wow": 1 - ss(t, 0.7, 0.9), "eek": ss(t, 0.7, 0.9) * (1 - calm), "worry": calm * 0.3, "smile": calm * 0.7})
    pyj["feet"] = {s: (pr + V((k * 0.2, -0.5, 0.42)), -40) for s, k in SIDES}
    td = pr + V((0.06, -0.40, 0.98 + 0 * ju))
    of = ss(t, 1.75, 2.1)
    pyj["hands"] = {"L": (td + V((0.16, -0.02, 0.14)), (1, 0.3, -0.4), (-0.9, -0.4, 0), None), "R": (K.mix(td + V((-0.16, -0.06, 0.10)), pr + V((-0.34, -0.55, 1.14)), of), (-1, 0.3, -0.4), (0.5, -0.6, 0) if of < 0.5 else (-0.1, -1, 0.3), None if of < 0.5 else (0, 0, 1))}
    pyj["grip"] = {"L": "relax", "R": "relax" if of < 0.5 else "open"}
    yr = C + V((-0.68, -0.95, 0))
    you = squat(yr, 148, 0.42, 6 - 16 * bump(t, OPEN + 0.15, 0.4))
    you.update(head=(-3, -6, 0), wide=1, lid=0.02, brow=(1, -0.4), look=(-0.2, 0), mouth={"wow": 1 - calm, "grin": calm})
    you["hands"] = {s: arm(yr, 148, k, 0.33, 0.30, 1.05 + 0.18 * (1 - calm), (0, -0.2, 1)) for s, k in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    cam = K.mix(C + V((0.45, -3.05, 1.42)), C + V((0.28, -2.45, 1.30)), ss(t, 0.1, d)) + shake(t, OPEN, 0.035)
    return dict(cam=(cam, C + V((-0.20, 0.2, 1.10)), 29, 3.6, pr + V((0, -0.1, 1.5))), you=you, pyj=pyj, mouse=dict(on="you", yaw=30, head=(0, 0), arms=(-2.5 * (1 - calm) - 0.3, -2.5 * (1 - calm) - 0.3), hat=True), flap=op, teddy=(td, 0), handcorn=pr + V((-0.34, -0.66, 1.17)) if of > 0.5 else None, beard=3, lights=dict(campk=90, tent=40, tent2=26, char=6))


def s7(t, d):  # dinner for three... or five
    w = ss(t, WAKE, WAKE + 0.16)
    w2 = K.spring(t, WAKE + 0.30, 0.45, 0.9)
    ta = H + V((0, 1.7, 0))
    see = ss(t, WAKE + 0.35, WAKE + 0.6)
    ea = 0.5 + 0.5 * math.sin(t * 6)
    yr, gr = ta + V((-0.80, 0.52, -0.26)), ta + V((0.80, 0.52, -0.26))
    r = {}
    for nm, ro, k in (("you", yr, 1), ("pyj", gr, -1)):
        yaw = k * K.mix(36, 24, see)
        p = dict(root=ro, yaw=yaw, crouch=0.06, lean=4 - 12 * see, head=(-4 + 4 * ea * (1 - see) - 5 * see, k * (-6 + 100 * see) * 1.0, 0), look=(k * 0.5 * see, 0.1 * see), lid=0.10 * (1 - see) + 0.02 + blink(t, (0.7 + 0.3 * k, 2.0)), wide=see, brow=(0.7 + 0.3 * see, 0.2 - 0.8 * see), mouth={"laugh": (1 - see) * (0.35 + 0.65 * ea), "grin": (1 - see) * 0.65 * (1 - ea), "wow": see})
        p["feet"] = {s: (rel(ro, yaw, q * 0.13, 0.36, 0.30), 0) for s, q in SIDES}
        to = ss(t, 0.35, 0.8) * (1 - ss(t, 1.5, 1.9))
        h1 = "L" if k > 0 else "R"
        h2 = "R" if k > 0 else "L"
        hp = ro + V((k * 0.30, -0.46, 1.16))
        p["hands"] = {h2: (K.mix(hp, ta + V((-k * 0.17, 0.10, 1.38)), to) + V((0, 0, 0.16 * see)), None, (0, -0.4, 1), None), h1: (ro + V((-k * 0.12, -0.46, 1.14)) + V((0, 0, 0.20 * see)), None, (0, -0.7, 0.4), None)}
        p["grip"] = {h2: "grip" if see < 0.5 else "open", h1: "relax" if see < 0.5 else "open"}
        r[nm] = p
        r[nm + "cup"] = p["hands"][h2][0] if see < 0.5 else None
    for i, (nm, k) in enumerate((("dum1", -1), ("dum2", 1))):
        ro = ta + V((k * 0.31, 1.30 - 0.22 * w2, 0.12))
        q = ss(t, WAKE + 0.06 * i, WAKE + 0.14 + 0.06 * i)
        p = dict(root=ro, yaw=0, lean=14 * w2, head=(0 + 2 * w2, k * -4 * w2, 6 * k * w2), lid=1 - 0.98 * q, wide=0.6 * q, look=(0, -0.35), brow=(0, 0), mouth={"rest": 1 - w2, "grin": w2} if w2 < 1 else {"grin": 1})
        pl = ro + V((k * 0.02, -0.52, 1.24))
        rest = {s: (ro + V((z * 0.27, 0.0, 0.95)), (z, 0.5, 0), (-z * 0.9, 0, -0.4), None) for s, z in SIDES}
        g = K.clamp(w2)
        p["hands"] = {s: (K.mix(V(rest[s][0]), pl + V((z * 0.17, 0.05, -0.03)), g), (z, 0.4, -0.5), rest[s][2] if g < 0.4 else (-z * 0.3, -1, 0.1), None if g < 0.4 else (0, 0, 1)) for s, z in SIDES}
        p["grip"] = {"L": "open", "R": "open"}
        r[nm] = p
        r["plate" + str(i)] = pl if g > 0.35 else None
    ms = dict(at=ta + V((0.0, 0.16, 0.81)), yaw=0, head=(0, 0 + 150 * 0), arms=(-0.4 - 2.2 * see, -0.4 - 2.2 * see), hat=True, bob=0.05 * bump(t, WAKE + 0.45, 0.2))
    cam = K.mix(ta + V((0.0, -3.9, 2.25)), ta + V((0.0, -2.75, 1.72)), ss(t, 0, WAKE)) + V((0, 0.35, -0.04)) * ss(t, WAKE, WAKE + 0.4)
    return dict(cam=(cam, K.mix(ta + V((0, 0.4, 1.20)), ta + V((0, 0.6, 1.42)), ss(t, 0.5, WAKE + 0.3)), 31, 4.2, K.mix(ta + V((0, 0, 1.2)), ta + V((0, 0.7, 1.6)), ss(t, WAKE, WAKE + 0.2))), mouse=ms, tableon=1, shut=1, beard=3, lights=dict(hallk=170, dine=120, char=9), **r)


FN = (s0, s1, s2, s3, s4, s5, s6, s7)


def animate(r, who, cam, only=None):
    B = K.Bake()
    cuts = [a + n for a, n in SHOTS] + [SHOTS[i][0] + math.ceil(c * FPS - 1e-6) for i, cc in CUTS_IN.items() for c in cc]
    vis = lambda o, f, on: B.put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
    r["torch"].rotation_mode = "QUATERNION"
    drop = K.ball("sweat", (0.013, 0.010, 0.020), FAR, K.mat("sweatm", "#bfe6ff", 0.05, coat=1.0))
    crumbs = []
    for i in range(16):
        o = r["corn"].copy()
        o.name = "flycorn"
        o.scale = (1.5,) * 3
        crumbs.append(K.link(o))
    hc = []
    for i in range(5):
        o = r["corn"].copy()
        o.scale = (1.5,) * 3
        hc.append(K.link(o))
    cup = K.mat("mugc", "#f2b530", 0.3, coat=0.5)
    cups = {n: K.lathe("mug" + n, [(0, 0), (0.042, 0), (0.046, 0.10), (0.041, 0.10), (0.038, 0.012), (0, 0.012)], FAR, cup, seg=24) for n in ("you", "pyj")}
    dums = [n for n in who if n.startswith("dum")]
    for i, (a, n) in enumerate(SHOTS):
        if only is not None and i not in only:
            continue
        for k in range(n):
            f, t = a + k + 1, k / FPS
            s = FN[i](t, n / FPS)
            heads = {}
            for nm, p in who.items():
                q = s.get(nm)
                p.pose(B, f, q or dict(root=FAR))
                heads[nm] = V(p.headpos)
                if nm in dums:  # hats and lids do the acting: the brows stay hidden
                    for b in p.brows.values():
                        B.put(b, "location", f, (0, 0, -30))
            for j, o in enumerate(who["you"].beards):
                vis(o, f, s.get("beard", 0) == j + 1)
            if s.get("mouse") and "on" in s["mouse"]:
                heads[s["mouse"]["on"]] += V((0, 0, -0.012))
            pose_mouse(B, f, r, s, heads)
            loc, tgt, lens, fst, foc = s["cam"]
            ST.aim(B, cam, f, loc, tgt, lens, fst * 0.62, foc, 0.006)
            tq = s.get("torch")
            on = bool(tq) and bool(s.get("guard"))
            B.put(r["torch"], "location", f, tq[0] if on else FAR)
            B.put(r["torch"], "rotation_quaternion", f, V(tq[1]).normalized().to_track_quat("-Y", "Z") if on else K.Quaternion())
            B.put(r["torchL"].data, "energy", f, tq[2] if on else 0)
            c = s.get("claw", (0, 0))
            B.put(r["clawarm"], "location", f, CL + V((c[0], 0.1, 2.3)))
            z = V((0, 14.55, 3.45 * (1 - s.get("shut", 1))))
            B.put(r["shutter"], "location", f, H + z)
            tr = s.get("trolley")
            B.put(r["hedge"], "location", f, H + V((-0.62, -0.42, 0)) if s.get("hedge") else FAR)
            B.put(r["trolley"], "location", f, tr[0] if tr else FAR)
            B.put(r["trolley"], "rotation_euler", f, (0, 0, math.radians(tr[1]) if tr else 0))
            B.put(r["table"], "location", f, H + V((0, 1.7, 0)) if s.get("tableon") else FAR)
            for j, fl in enumerate(r["flames"]):
                B.put(fl, "scale", f, (1, 1, 1 + 0.16 * K.wob(t, j + 2, 4)))
            for j, p in enumerate(r["plates"]):
                B.put(p, "location", f, s.get(f"plate{j}") or FAR)
            for nm, o in cups.items():
                q = s.get(nm + "cup")
                B.put(o, "location", f, V(q) + V((0, -0.07, 0.03)) if q else FAR)
            B.put(r["tag"], "rotation_euler", f, (0, math.radians(s.get("tag", 0)), 0))
            bq = s.get("bucket")
            B.put(r["bucket"], "location", f, bq[0] if bq else FAR)
            B.put(r["bucket"], "rotation_euler", f, (math.radians(bq[2]) if bq and len(bq) > 2 else 0, 0, 0))
            for o in r["pile"].children:
                vis(o, f, bool(bq) and bq[1] > 0.5)
            fy = s.get("fly")
            for j, o in enumerate(crumbs):  # the last three crumbs fall out
                if fy and j < 3 and fy[1] > 0.25 + 0.12 * j:
                    u = fy[1] - 0.25 - 0.12 * j
                    p = fy[0] + V((0.05 * (j - 1), -0.12 * u, -2.2 * u * u))
                    p.z = max(p.z, BD.z + 0.93)
                    B.put(o, "location", f, p)
                    B.put(o, "rotation_euler", f, (4 * min(u, 0.4), 3 * min(u, 0.4), j))
                else:
                    B.put(o, "location", f, FAR)
            h = s.get("handcorn")
            for j, o in enumerate(hc):
                B.put(o, "location", f, V(h) + V((0.022 * math.cos(j * 1.3), 0.022 * math.sin(j * 1.3), 0.012 * (j % 2))) if h else FAR)
            te = s.get("teddy")
            B.put(r["teddy"], "location", f, te[0] if te else FAR)
            B.put(r["teddy"], "scale", f, (1.25,) * 3)
            for o in r["flaps"]:
                B.put(o.data.shape_keys, 'key_blocks["open"].value', f, K.clamp(s.get("flap", 0), 0, 1.15))
            sw = s.get("sweat")
            B.put(drop, "location", f, sw if sw else FAR)
            for j, o in enumerate(r["mbulbs"]):
                q = 1.0 if (int(t * 9) + j) % 3 else 0.55
                B.put(o, "scale", f, (0.032 * q,) * 3)
            L = s.get("lights", {})
            for nm, o in r["lamps"].items():
                if nm != "char":
                    B.put(o.data, "energy", f, L.get(nm, 0))
            c_ = (V(loc) - V(foc)).normalized()
            B.put(r["lamps"]["char"], "location", f, V(foc) + c_ * 0.75 + V((-c_.y, c_.x, 0)) * -0.45 + V((0, 0, 0.45)))
            B.put(r["lamps"]["char"].data, "energy", f, L.get("char", 5))
    B.write(cuts)
