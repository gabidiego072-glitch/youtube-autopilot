"""The eight beats of "100 días atrapado en una pirámide", frame by frame."""

from __future__ import annotations

import json
import math
from pathlib import Path

from film3d.bunker.shots import pose_mouse, rel, shake
from film3d.escondite.shots import blink, walk
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import studio as ST
from film3d.piramide import tomb as W

V, ss, FAR, C, COF, DOOR, TORCH = K.V, K.ss, W.FAR, W.C, W.COF, W.DOOR, W.TORCH
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.60, 1.00, 1.35, 2.00, 1.10, 1.60, 1.70, 2.10]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {0: (2.35,), 7: (0.62, 1.90)}
SIDES = (("L", 1), ("R", -1))

DAY = dict(hor="#ffe3b0", zen="#3f8fe0", sky=0.95, cloud="#fff0dc", sun=4.2, sunc="#ffe2b0", sund=(0.55, 0.80, 0.62))
NIGHT = dict(hor="#20305e", zen="#0a1230", sky=0.10, cloud="#1c2c5a", sun=0.0, sunc="#ffffff", sund=(0, 0, 1))


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


def reach(root, yaw, up=1.36, out=0.50, w=0.0):
    """Arms straight out in front, as mummies do."""
    return {s: (rel(root, yaw, k * (0.17 + 0.02 * math.sin(w + k)), out, up + 0.05 * math.sin(w + 1.5 * k)), (k * 0.6, 0.3, -0.6), (0, -1, -0.12), (0, 0, -1)) for s, k in SIDES}


def hold(root, yaw, lean=0.0):
    """Both hands keep the blanket closed at the neck."""
    return {s: (rel(root, yaw, k * 0.07, 0.235 + 0.004 * lean, 1.26), (k * 0.9, 0.1, -0.5), (-k * 0.6, -0.25, 0.7), (0, 1, 0)) for s, k in SIDES}


def s0(t, d):  # run!
    c = CUTS_IN[0][0]
    v = 2.9
    p = V((-0.10 + 0.10 * math.sin(t * 2.2), 1.6 - v * t, 0))
    q = V((0.44 - 0.08 * math.sin(t * 2.0), p.y + 1.22 - 0.06 * t, 0))
    bk = ss(t, 0.75, 1.0) * (1 - ss(t, 1.55, 1.8)) if t < c else ss(t, c + 0.1, c + 0.3)
    you = walk(dict(lean=13, crouch=0.06, head=(-6, 62 * bk, 0), look=(0.6 * bk, 0), wide=1, lid=0.03, brow=(1, -0.6), mouth={"wow": 0.55 + 0.45 * math.sin(t * 9) if t < c else 0.9}, twist=16 * bk), p, 0, v * t, step=0.50, lift=0.24, bounce=0.07)
    hp = rel(p, 0, -0.42, 0.22, 1.50 + 0.05 * math.sin(t * 17))
    you["hands"] = {"R": (hp, (-0.8, 0.2, -0.5), (0.1, -0.35, 0.9), (1, 0, 0))}
    you["grip"] = {"R": "grip", "L": "grip"}
    mum = walk(dict(lean=5 + 3 * math.sin(t * 9), roll=7 * math.sin(t * 9), crouch=0.03, head=(0, 0, -5 * math.sin(t * 9)), look=(-0.25, -0.15), wide=0.5, lid=0.08, brow=(0.5, -0.9), mouth={"o": 1}), q, 0, 0.94 * v * t, step=0.34, lift=0.15, bounce=0.05)
    mum["hands"] = reach(q, 0, 1.38, 0.52, t * 9)
    mum["grip"] = {"L": "open", "R": "open"}
    base = dict(you=you, mum=mum, cape=dict(who="you", fly=36 + 9 * math.sin(t * 19), sway=6 * math.sin(t * 9)), hand=(hp + V((0.02, -0.06, 0.42)), (0.25, 0.06 * math.sin(t * 17), 0)), light=NIGHT, tl=(2, 5, 6), tail=12 * math.sin(t * 11))
    if t < c:
        cam = V((0.25, p.y - 2.45 + 0.18 * t, 1.05 + 0.08 * t))
        ms = dict(on="you", yaw=180 - 150 * ss(t, 1.6, 1.9), arms=(-2.4 + 0.3 * math.sin(t * 20), -2.4 - 0.3 * math.sin(t * 20)), bob=0.02 * abs(math.sin(t * 9)))
        return dict(base, cam=(cam + shake(t, 0, 0.0), p + V((0.18, 0.5, 1.30)), 31, 4.0, p + V((0, 0, 1.4))), mouse=ms, lamps=dict(t=120, hand=30, char=20, fill=14))
    u = t - c
    cam = V((0.80, q.y - 2.55 + 0.35 * u, 1.50))
    ms = dict(on="you", yaw=180, arms=(-2.4, -2.4))
    return dict(base, cam=(cam, q + V((-0.17, -0.45, 1.38)), 37, 3.6, q + V((0, 0, 1.5))), mouse=ms, lamps=dict(t=120, hand=26, char=26, fill=14))


SLAM = 0.42


def s1(t, d):  # the door closes, and that is that
    dr = -78 * (1 - ss(t, 0, SLAM) ** 1.6) + 2.0 * math.sin((t - SLAM) * 40) * math.exp(-9 * (t - SLAM)) * (t > SLAM)
    go, tn = ss(t, 0.0, 0.62), ss(t, 0.62, 0.88)
    strain = ss(t, 0.95, 1.1)
    cyc = (t * 2.3) % 1
    push = 0.03 * math.sin(t * 15) * strain
    p = V((-0.34, K.mix(1.5, 3.42, go), 0))
    if t < 0.62:
        you = walk(dict(lean=14, crouch=0.05, head=(0, 0, 0), lid=0.03, wide=1, mouth={"wow": 1}), p, 180, 1.92 * go, step=0.45, lift=0.2, bounce=0.05)
        you["hands"] = reach(p, 180, 1.4, 0.5)
        you["grip"] = {"L": "open", "R": "open"}
    else:
        yw = K.mix(180, 0, tn)
        sl = 0.20 * cyc * strain
        you = dict(root=p + V((0, 0.12 * tn + push, 0)), yaw=yw, lean=-13 * tn, crouch=0.13 + 0.02 * math.sin(t * 13), head=(-9 * strain + 8 * bump(t, 2.9, 0.25), 7 * math.sin(t * 9) * strain, 5 * math.sin(t * 7) * strain), look=(0.1, -0.2), lid=0.03 + 0.97 * strain * (t < 2.45), wide=1 - strain * (t < 2.45), brow=(-0.3 if strain > 0.5 and t < 2.45 else 1, 0.9 if strain > 0.5 and t < 2.45 else -0.7), mouth={"eek": strain if t < 2.45 else 0, "o": 1 - strain, "worry": 1.0 * (t >= 2.45)})
        r0 = you["root"]
        you["feet"] = {"L": (rel(r0, yw, 0.15, 0.42 + sl, 0), -6), "R": (rel(r0, yw, -0.15, 0.52 + 0.20 * ((cyc + 0.5) % 1) * strain, 0), -6)}
        you["hands"] = {s: (rel(r0, yw, k * 0.43, -0.16, 1.02), (k * 0.7, -0.2, -0.3), (k * 0.2, 0.5, 0.8), (0, 1, 0)) for s, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
    ms = dict(at=V((0.40, 3.60 - 0.9 * (1 - ss(t, 0.5, 1.0)), 0)), yaw=180, lean=14 * strain, arms=(-1.9, -1.9), bob=0.012 * abs(math.sin(t * 14)) * strain)
    if t > 2.5:
        ms.update(yaw=180 - 150 * ss(t, 2.5, 2.7), lean=0, arms=(-0.4, -0.4))
    dust = (V((0.1, 3.7, 0.15)), 0.4 + 0.6 * ss(t, SLAM, 1.3), 0.6 * ss(t, SLAM - 0.02, SLAM + 0.08) * (1 - ss(t, 0.9, 2.4)))
    sp = [((x, 3.3, 3.4), (0, -0.1, -0.3), (0.5, 0.5, 0.3), 150, 0.016, SLAM, SLAM + 0.5, 1.0) for x in (-0.9, 0.0, 0.8)]
    sp += [((-0.3, 2.9, 0.02), (0, -0.7, 0.9), (0.6, 0.5, 0.5), 60, 0.014, 1.0, 2.4, 0.5)]
    op = 1 - ss(t, 0.1, SLAM)
    cam = K.mix(V((0.50, -0.55, 1.22)), V((0.36, 0.75, 1.12)), ss(t, 0, d)) + shake(t, SLAM, 0.06)
    return dict(cam=(cam, V((-0.03, 3.9, 1.18)), 30, 4.0, V((-0.3, 3.4, 1.3))), you=you, door=dr, mouse=ms, dust=dust, springs=sp, light=DAY, tl=(0, 1, 3), ray=0.5 * op, lamps=dict(t=95, hand=0, char=24, fill=10, door=260 * op))


WR = 2.00


def s2(t, d):  # somebody else's blanket
    p = C + V((-0.52, 0.30, 0))
    tr = 0.010 * math.sin(t * 52) * (1 - ss(t, WR, WR + 0.3))
    see, gr, cz = ss(t, 1.25, 1.42), ss(t, 1.45, 1.72), ss(t, WR, WR + 0.25)
    yw = 8 - 34 * see * (1 - ss(t, 1.85, 2.0)) + 360 * ss(t, 1.84, WR + 0.22)
    you = dict(root=p + V((tr, 0, 0)), yaw=yw, lean=6 * (1 - cz), crouch=0.05 * (1 - cz) + 0.02, shrug=0.03 * (1 - cz) + 0.02 * cz, head=(6 * (1 - see) - 4 * cz, -26 * see * (1 - cz), 4 * math.sin(t * 26) * (1 - see)), look=(-0.5 * see * (1 - cz), -0.5 * see * (1 - cz)), wide=0.8 * see * (1 - cz), lid=0.10 * (1 - cz) + cz * 0.97 + blink(t, (0.4,)), brow=(0.9, -0.9 * (1 - cz) + 0.3), mouth={"eek": (1 - see), "grin": see * (1 - cz), "smile": cz})
    r0 = you["root"]
    you["hands"] = {s: (rel(r0, yw, -k * 0.13, 0.20, 1.13 + 0.07 * k), (k * 0.8, -0.2, -0.5), (-k, 0.15, 0.15), (0, 1, 0)) for s, k in SIDES}
    you["grip"] = {"L": "relax", "R": "relax"}
    top = W.CHEST + V((0, 0, 0.45))
    fold = (top, (0, 0, 0.1))
    if see > 0:
        h = K.mix(you["hands"]["R"][0], top + V((0.12, -0.04, 0.33)), gr) if t < 1.72 else K.mix(top + V((0.12, -0.04, 0.33)), rel(r0, yw, -0.25, 0.25, 1.42), ss(t, 1.72, 1.95))
        you["hands"]["R"] = (h, (-0.8, 0.2, -0.4), (0, -0.3, -0.9), (0, 1, 0))
        you["grip"]["R"] = "grip" if t > 1.66 else "open"
        if t > 1.72:
            fold = (h + V((-0.04, -0.03, -0.30)), (0.3 * ss(t, 1.72, 1.9), 0, 0.1))
    cape = None
    if t > WR - 0.04:
        fold = None
        cape = dict(who="you", fly=45 * (1 - ss(t, WR, WR + 0.4)), sway=10 * math.sin(t * 8) * (1 - ss(t, WR + 0.2, WR + 0.8)) + 2 * math.sin(t * 3))
        you["hands"], you["grip"] = hold(r0, yw), {"L": "grip", "R": "grip"}
    op = ss(t, 2.55, 3.05)
    mum = None
    if t > 2.3:
        m = COF + V((0.42 + 0.20 * ss(t, 2.75, 3.15), -0.06 - 0.24 * ss(t, 2.75, 3.15), 0))
        mum = dict(root=m, yaw=-14, lean=3, roll=-5 * ss(t, 2.8, 3.2), head=(4, -14, 7 * ss(t, 2.8, 3.2)), look=(-0.5, -0.45), wide=1, lid=0.06 + blink(t, (3.25, 3.42)), brow=(1, -0.9), mouth={"o": 1})
        mum["hands"] = {"L": (COF + V((0.80, -0.24, 1.20)), (0.8, 0.5, -0.5), (-0.3, -0.5, 0.8), (-1, 0, 0))}
        mum["grip"] = {"L": "grip", "R": "relax"}
    ms = dict(at=p + V((0.42, -0.32, 0)), yaw=-10 + 190 * ss(t, 3.0, 3.2), arms=(-0.5 - 1.9 * ss(t, 3.2, 3.35),) * 2, head=(0, -30 * see * (1 - cz)))
    cam = K.mix(C + V((0.02, -3.35, 1.48)), C + V((0.10, -2.85, 1.58)), ss(t, 0, d))
    return dict(cam=(cam, C + V((-0.16 + 0.24 * op, 0.8, 1.26)), 34, K.mix(2.8, 5.0, op), K.mix(p + V((0, 0, 1.4)), COF + V((0.2, -0.5, 1.5)), 0.5 * op)), you=you, mum=mum, lid=-50 * op - 1.0 * math.sin(t * 30) * bump(t, 2.5, 0.25), fold=fold, cape=cape, mouse=ms, light=NIGHT, tl=(10, 11, None), lamps=dict(t=110, char=22, fill=40, cof=9 * op), breath=1 if t < 1.5 else 0)


TURN = 1.72


def s3(t, d):  # somebody follows you
    g = min(t, TURN) * 0.95 + max(0, t - 2.95) * 0.95
    p = V((-0.16, -2.2 - g, 0))
    bk = ss(t, TURN - 0.05, TURN + 0.20) * (1 - ss(t, 2.72, 2.95))
    sh = bump(t, 2.66, 0.20)
    you = walk(dict(lean=3, crouch=0.02, twist=34 * bk, shrug=0.05 * sh, head=(2, 58 * bk, 0), look=(0.7 * bk, 0), wide=0.5 + 0.4 * bk, lid=0.08 + blink(t, (0.6, 2.35)), brow=((0.9, 0.9 * bk), (0.9 - 0.8 * bk, -0.5)), mouth={"worry": 1 - bk, "o": bk * (1 - sh), "rest": bk * sh}), p, 0, g, step=0.30, lift=0.06, bounce=0.02)
    hp = rel(p, 0, -0.40, 0.24, 1.36 + 0.01 * math.sin(t * 7))
    hh = hold(p, 0)
    you["hands"] = {"R": (hp, (-0.8, 0.2, -0.5), (0.1, -0.35, 0.9), (1, 0, 0)), "L": hh["L"]}
    you["grip"] = {"R": "grip", "L": "grip"}
    fz = ss(t, TURN + 0.02, TURN + 0.16) * (1 - ss(t, 3.0, 3.2))
    q = V((0.34, -1.05 - min(t, TURN) * 0.95 - max(0, t - 3.05) * 0.95, 0))
    mg = min(t, TURN) * 0.95 + max(0, t - 3.05) * 0.95
    yw = 78 * fz
    eye = ss(t, 2.35, 2.45) * (1 - ss(t, 2.60, 2.68))
    mum = walk(dict(lean=10 * (1 - fz), crouch=0.05 * (1 - fz), head=(0, -4 * fz, 0), look=(-0.2 * (1 - fz) - 0.9 * eye - 0.9 * ss(t, 2.78, 2.86) * fz, -0.3 * (1 - fz)), wide=0.5, lid=0.07 + blink(t, (2.90,)), brow=(0.8, -0.5 * (1 - fz)), mouth={"o": 0.6 * (1 - fz), "rest": fz * (1 - ss(t, 2.8, 2.9)), "grin": ss(t, 2.8, 2.9)}), q, yw, mg, step=0.26, lift=0.14, bounce=0.04)
    a, b = reach(q, 0, 1.22, 0.50, t * 5), {"L": (rel(q, yw, 0.20, 0.42, 1.62), (0.2, 0.2, -1), (0, -1, 0.12), (0, 0, 1)), "R": (rel(q, yw, -0.20, -0.46, 1.00), (-0.2, 0.4, -0.6), (0, 1, 0.1), (0, 0, -1))}
    mum["hands"] = {s: (K.mix(a[s][0], b[s][0], fz), (b if fz > 0.5 else a)[s][1], (b if fz > 0.5 else a)[s][2], (b if fz > 0.5 else a)[s][3]) for s, _k in SIDES}
    mum["grip"] = {"L": "open", "R": "open"}
    cam = V((0.42, K.mix(-6.15, -6.75, ss(t, 0, d)), 1.38))
    ms = dict(on="you", yaw=8 + 165 * bk, arms=(-0.5 - 1.9 * bk, -0.5 - 1.9 * bk))
    return dict(cam=(cam, K.mix(p, q, 0.5) + V((-0.08, 0, 1.28)), 37, 5.0, K.mix(p + V((0, 0, 1.4)), q + V((0, 0, 1.4)), 0.25 + 0.5 * fz)), you=you, mum=mum, cape=dict(who="you", fly=9 + 4 * bump(t, 1.4, 0.4), sway=3 * math.sin(t * 6)), hand=(hp + V((0.02, -0.06, 0.42)), (0.25, 0, 0)), mouse=ms, light=NIGHT, tl=(2, 3, 5), tail=6 * math.sin(t * 5) * (1 - fz), lamps=dict(t=105, hand=24, char=20, fill=14))


END = V((-0.12, W.Y0 + 0.42, 0))


def s4(t, d):  # the end of the corridor
    q = V((0.42, K.mix(-11.6, -13.05, ss(t, 0, 1.6)), 0))
    up = ss(t, 1.1, 1.7)
    tr = 0.008 * math.sin(t * 58)
    you = dict(root=END + V((tr, 0, 0)), yaw=180, lean=-5, crouch=0.10 + 0.06 * up, shrug=0.04, head=(-4 - 4 * up, 8 * math.sin(t * 5) * (1 - up), 0), look=(0, 0.25), wide=1, lid=0.03 if t < 2.0 else 0.97, brow=(1, -0.9), mouth={"eek": 1}, hands=hold(END, 180), grip={"L": "grip", "R": "grip"}, knees=-0.10)
    mum = walk(dict(lean=4, roll=6 * math.sin(t * 6), crouch=0.02, head=(6, 0, 4 * math.sin(t * 6)), lid=0.1, mouth={"o": 1}), q, 0, 1.45 * ss(t, 0, 1.6), step=0.30, lift=0.12, bounce=0.04)
    mum["hands"] = {s: (rel(q, 0, k * (0.20 + 0.34 * up), 0.50 - 0.16 * up, 1.38 + 0.42 * up), (k * 0.9, 0.2, -0.3), (k * 0.2, -0.5, 0.9 * up + 0.05), (0, -1, -0.3)) for s, k in SIDES}
    mum["grip"] = {"L": "open", "R": "open"}
    cam = K.mix(V((-0.62, -10.1, 1.95)), V((-0.72, -11.15, 2.02)), ss(t, 0, d))
    ms = dict(on="you", yaw=180, arms=(-2.5, -2.5), bob=tr)
    return dict(cam=(cam, K.mix(V((0.05, -14.2, 1.18)), V((-0.02, -14.2, 1.26)), up), 35, 4.0, END + V((0, 0.2, 1.3))), you=you, mum=mum, cape=dict(who="you", fly=0, sway=0), mouse=ms, light=NIGHT, tl=(8, 9, 7), tail=10 * math.sin(t * 6), lamps=dict(t=85, char=10, fill=16))


def s5(t, d):  # oh
    tk = ss(t, 0.10, 0.34)
    tn = ss(t, 0.40, 0.72)
    q = V((0.36, -13.05 + 0.25 * tn, 0))
    yw = 180 * tn
    hg = ss(t, 0.55, 0.85)
    sw = 6 * math.sin(t * 4.2) * hg
    aw = ss(t, 1.55, 1.85)
    you = dict(root=END + V((-0.16, 0.10 * aw, 0)), yaw=180 - 14 * aw, lean=-5 + 8 * aw, crouch=0.10 * (1 - aw) + 0.01, head=(-4 + 6 * aw, -22 * hg, 10 * aw), look=(-0.5 * hg, 0), wide=1 - 0.6 * aw, lid=0.04 + blink(t, (0.75, 0.95, 2.3)), brow=(1, -0.3 - 0.4 * aw), mouth={"eek": 1 - hg, "o": hg * (1 - aw), "smile": aw})
    r0 = you["root"]
    op = {s: rel(r0, 180, k * 0.24, 0.30, 1.16) for s, k in SIDES}
    hd = hold(END, 180)
    you["hands"] = {s: (K.mix(hd[s][0], op[s], tk), (k * 0.8, 0.2, -0.5), (k * 0.3, -0.6, 0.6), (0, 0, 1)) for s, k in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    mum = dict(root=q, yaw=yw, lean=2, roll=sw, crouch=0.02 + 0.02 * abs(math.sin(t * 4.2)), head=(-4 + 14 * hg, 0, -9 * hg + 1.2 * sw), look=(0, 0), lid=0.1 + 0.9 * ss(t, 0.85, 1.0), wide=0.4, brow=(0.9, -0.5), mouth={"o": 1 - hg, "smile": hg * (1 - ss(t, 1.3, 1.6)), "grin": hg * ss(t, 1.3, 1.6)})
    z = 1.14 + 0.01 * math.sin(t * 4.2)
    a = {s: rel(q, yw, k * 0.15, 0.50, 1.30) for s, k in SIDES}
    b = {s: rel(q, yw, -k * 0.10, 0.37, z - 0.04 + 0.10 * k) for s, k in SIDES}
    mum["hands"] = {s: (K.mix(a[s], b[s], hg), (k * 0.9, -0.1, -0.4), (-k, -0.1, 0.1), (0, 1, 0)) for s, k in SIDES}
    mum["grip"] = {"L": "grip", "R": "grip"}
    hug = None
    cape = dict(who="you", fly=0, sway=0) if t < 0.20 else None
    if cape is None:
        hug = (rel(q, yw, 0.0, K.mix(0.52, 0.26, hg), K.mix(1.30, z, hg)), (0, math.radians(sw) * -0.5, math.radians(yw)), 0.84)
    cam = K.mix(V((-0.10, -10.75, 1.62)), V((0.16, -11.0, 1.55)), ss(t, 0, d))
    ms = dict(on="you", yaw=180, head=(0, -20 * hg), arms=(-2.5 + 2.0 * hg, -2.5 + 2.0 * hg))
    return dict(cam=(cam, V((0.20, -13.6, 1.24)), 33, 3.6, K.mix(END + V((0, 0, 1.4)), q + V((0, 0, 1.4)), hg)), you=you, mum=mum, hug=hug, cape=cape, mouse=ms, light=NIGHT, tl=(8, 9, 7), tail=5 * sw, lamps=dict(t=85, char=24, fill=18))


def s6(t, d):  # room for one more
    mv, jp = ss(t, 0.15, 0.45), ss(t, 0.55, 1.05)
    bd = ss(t, 1.15, 1.50)
    sl = ss(t, 1.60, 1.85)
    br = math.sin(t * 3.6)
    m = COF + V((K.mix(0.05, 0.36, mv), 0.05, 0))
    pat = 0.05 * abs(math.sin(t * 16)) * (1 - ss(t, 0.6, 0.75))
    mum = dict(root=m, yaw=0, lean=-2, roll=-2 - 3 * sl, head=(-2 + 2 * br * sl, -20 * (1 - sl), 13 * sl), look=(-0.5 * (1 - sl), -0.1), lid=0.06 + 0.94 * sl + blink(t, (0.5,)), brow=(0.9, 0.0), mouth={"grin": 1 - sl, "o": sl * (0.5 + 0.5 * br), "rest": sl * (0.5 - 0.5 * br)})
    edge = COF + V((0, -0.14, 1.22 - 0.55 * (1 - bd) + 0.010 * br * sl))
    on = lambda x: edge + V((x, -0.16, 0.0))  # noqa: E731
    mum["hands"] = {"R": (K.mix(COF + V((-0.34, -0.10, 1.08 + pat)), on(0.22), bd), (-0.6, 0.2, -0.6), (-0.3, -0.6, 0.6 * bd - 0.2), (0, 0.2, -1)), "L": (K.mix(COF + V((0.60, -0.22, 0.98)), on(0.56), bd), (0.9, 0.2, -0.5), (0, -0.5, 0.7), (0, 0.2, -1))}
    mum["grip"] = {"R": "open" if bd < 0.3 else "grip", "L": "grip"}
    a, b = C + V((-0.42, 0.20, 0)), COF + V((-0.36, 0.04, 0))
    p = K.mix(a, b, jp) + V((0, 0, 0.30 * math.sin(math.pi * jp)))
    yw = K.mix(180, 0, ss(t, 0.55, 0.95))
    you = dict(root=p, yaw=yw, lean=-1, roll=2 + 3 * sl, crouch=0.04 * bump(t, 0.50, 0.15) + 0.03 * bump(t, 1.08, 0.12), head=(-2 - 2 * br * sl, 14 * (1 - sl) * ss(t, 0.9, 1.1), -13 * sl), look=(0.4 * (1 - sl), 0), lid=0.07 + 0.93 * sl, wide=0.3, brow=(0.9, 0), mouth={"grin": 1 - sl, "rest": sl * (0.5 + 0.5 * br), "o": sl * (0.5 - 0.5 * br)})
    if jp > 0.02 and jp < 0.98:
        you["feet"] = {s: (rel(p, yw, k * 0.11, 0.06 * k, 0.0), 24) for s, k in SIDES}
    you["hands"] = {s: (K.mix(rel(p, yw, k * 0.30, 0.10, 0.90), on(-0.38 + k * 0.17), bd), (k * 0.7, 0.3, -0.6), (0, -0.5, 0.7), (0, 0.2, -1)) for s, k in SIDES}
    you["grip"] = {"L": "grip", "R": "grip"} if bd > 0.3 else {"L": "relax", "R": "relax"}
    ms = dict(at=K.mix(C + V((0.05, 0.9, 0.0)), edge + V((0.0, -0.10, 0.06)), ss(t, 1.35, 1.7)) + V((0, 0, 0.55 * math.sin(math.pi * ss(t, 1.35, 1.7)))), yaw=150 * (1 - ss(t, 1.35, 1.6)), lean=8 * sl, head=(16 * ss(t, 1.9, 2.2), 0), arms=(-0.4, -0.4), bob=0.008 * br * sl)
    cam = K.mix(C + V((0.16, -2.75, 1.55)), C + V((0.02, -2.0, 1.66)), ss(t, 0.2, d))
    return dict(cam=(cam, K.mix(C + V((0.0, 1.9, 1.28)), C + V((0.0, 1.9, 1.48)), ss(t, 0.6, 2.2)), 34, 4.0, COF + V((0, -0.1, 1.6))), you=you, mum=mum, bed=(edge, (0.02 * br * sl, 0, 0)) if t > 1.10 else None, hug=(COF + V((0.34, -0.24, 0.98)), (0, 0, 0), 0.9) if t <= 1.10 else None, lid=-128, mouse=ms, light=NIGHT, tl=(10, 11, None), lamps=dict(t=K.mix(100, 62, sl), char=22, fill=34, cof=5))


PULL = 0.98


def s7(t, d):  # oh, come on
    near, c = CUTS_IN[7]
    if t < c:
        op = ss(t, PULL, 2.05)
        dr = -66 * op
        a = math.radians(dr)
        R = W.RING
        ring = V((-W.DW + 0.02 + R.x * math.cos(a) - R.y * math.sin(a), DOOR + 0.20 + R.x * math.sin(a) + R.y * math.cos(a), R.z))
        j = ss(t, 0.52, 0.80)
        st = V((0.62, 3.25, 0))
        ms = dict(at=K.mix(st, ring + V((0, -0.045, -0.185)), j) + V((0, 0, 0.28 * math.sin(math.pi * j))), yaw=180 - 150 * j + dr * 0.5, arms=(-0.5 - 2.3 * ss(t, 0.45, 0.6),) * 2, head=(6, 8 * math.sin(t * 9)), lean=10 * math.sin(t * 11) * j, bob=0.006 * math.sin(t * 22) * j)
        no = ss(t, 1.15, 1.35)
        p, q = V((-0.74, 1.35, 0)), V((0.80, 1.62, 0))
        you = dict(root=p, yaw=158, lean=6 - 12 * no, head=(-4 * no, 6 - 10 * no, 8 * (1 - no)), look=(0.3, 0), lid=0.1 + blink(t, (0.3,)), wide=no, brow=(0.8, 0), mouth={"rest": 1 - no, "eek": no})
        you["hands"] = {"R": (K.mix(rel(p, 158, -0.06, 0.24, 1.38), rel(p, 158, -0.36, 0.25, 1.50), no), (-0.8, 0.1, -0.6), (0.2, -0.2, 0.9), (0, 1, 0)), "L": (K.mix(rel(p, 158, -0.05, 0.25, 1.12), rel(p, 158, 0.36, 0.25, 1.45), no), (0.8, 0.1, -0.6), (-0.9 * (1 - no), -0.2, 0.2 + 0.8 * no), (0, 1, 0))}
        you["grip"] = {"L": "open" if no > 0.5 else "relax", "R": "open" if no > 0.5 else "point"}
        mum = dict(root=q, yaw=196, lean=4 - 8 * no, head=(0, -8, -8 * (1 - no)), look=(0, 0), lid=0.1, wide=no, mouth={"o": 1})
        mum["hands"] = {s: (K.mix(rel(q, 196, k * 0.34, 0.06, 1.02), rel(q, 196, k * 0.42, 0.24, 1.46), no), (k * 0.9, 0.3, 0.1), (-k * 0.5 * (1 - no), -0.2, -0.3 + 1.2 * no), None) for s, k in SIDES}
        mum["grip"] = {"L": "open", "R": "open"}
        cam, tg, ln, fo = K.mix(V((0.05, -2.10, 1.48)), V((0.02, -1.55, 1.50)), ss(t, 0, c)), V((0.0, 3.9, 1.26)), 33, V((0.1, 3.4, 1.2))
        if t >= near:  # only the mouse thinks of it
            you = mum = None
            cam = K.mix(V((0.62, 2.92, 0.92)), V((0.70, 1.35, 1.02)), op)
            tg = ring + V((-0.04 + 0.26 * op, 0, -0.02 + 0.10 * op))
            fo = ring
        dust = (V((0.2, 3.3, 0.1)), 0.9, 0.35 * ss(t, PULL, 1.2) * (1 - ss(t, 1.5, 2.0)))
        return dict(cam=(cam, tg, ln, 5.0, fo), you=you, mum=mum, capem=mum is not None, door=dr, mouse=ms, dust=dust, light=DAY, tl=(0, 1, 3), ray=0.85 * op, lamps=dict(t=80, char=8 if t < near else 5, fill=10 if t < near else 5, door=330 * op))
    u = t - c
    lk = ss(u, 0.62, 0.80) * (1 - ss(u, 1.25, 1.40))
    gl = ss(u, 1.02, 1.24)
    dz = 1 - ss(u, 0.35, 0.60)  # dazzled
    p, q = V((-0.46, DOOR + 1.05, 0)), V((0.44, DOOR + 1.02, 0))
    you = dict(root=p, yaw=180, lean=2, head=(-4 * dz + 2, -34 * lk, 5 * lk), look=(-0.5 * lk, 0.1), lid=0.62 * dz + 0.05, squint=0.5 * dz, wide=1 - dz, brow=(1 - 1.1 * dz, -0.4), mouth={"eek": dz, "wow": (1 - dz) * (1 - lk), "o": lk})
    hd = {s: rel(p, 180, k * 0.24, 0.13, 1.66) for s, k in SIDES}
    you["hands"] = {"L": (K.mix(rel(p, 180, 0.02, 0.33, 1.72), hd["L"], 1 - dz), (0.9, 0.2, -0.3), (-0.8 * dz - 0.3, 0, 1 - dz + 0.1), (0, 0, -1) if dz > 0.5 else (-1, 0, 0)), "R": (K.mix(rel(p, 180, -0.30, 0.10, 0.92), hd["R"], 1 - dz), (-0.9, 0.2, -0.3), (0.3, 0, 1 - 2 * dz), (1, 0, 0))}
    you["grip"] = {"L": "open", "R": "open"}
    mum = dict(root=q, yaw=180, lean=1, roll=3 * math.sin(u * 7) * gl, head=(-3 - 5 * gl, 34 * lk, -5 * lk), look=(0.5 * lk, 0.1), lid=0.66 * dz + 0.06, wide=0.5 * (1 - dz), brow=(0.7, -0.5 * (1 - gl)), mouth={"o": 1 - gl, "grin": gl})
    hh = hold(q, 180)
    mum["hands"] = {"R": hh["R"], "L": (K.mix(hh["L"][0], rel(q, 180, 0.52, 0.10, 1.50 + 0.03 * math.sin(u * 12)), gl), (0.9, 0.2, -0.5), (0.1, -0.1, 1), (-1, 0, 0))}
    mum["grip"] = {"R": "grip", "L": "grip" if gl < 0.3 else "point"}
    ms = dict(on="you", yaw=180, arms=(-2.3 - 0.3 * math.sin(u * 14), -0.5), bob=0.02 * abs(math.sin(u * 8)))
    cw = math.sin(u * 7.5)
    camel = dict(at=V((1.72, DOOR + 3.3, -0.16)), yaw=-62, neck=10 - 8 * ss(u, 0.2, 0.9), head=(6, -8 - 30 * ss(u, 1.45, 1.7)), jaw=0.5 + 0.5 * math.cos(u * 15), grind=cw, blink=0.42 + 0.58 * bump(u, 1.15, 0.12))
    x = ss(u, 0.55, d - c)
    cam = K.mix(V((-0.55, DOOR + 5.0, 1.45)), V((-2.1, DOOR + 10.6, 1.9)), x)
    tg = K.mix(V((0.06, DOOR + 1.0, 1.36)), V((0.45, DOOR - 1.2, 3.45)), x)
    return dict(cam=(cam, tg, K.mix(38, 27, x), 8.0, K.mix(p + V((0, 0, 1.4)), p + V((0.5, 0.5, 1.4)), x)), you=you, mum=mum, capem=1, door=-96, mouse=ms, glasses=(gl, u), camel=camel, light=DAY, tl=(0, 1, 3), lamps=dict(t=60, char=14 * (1 - x), fill=0))


FN = (s0, s1, s2, s3, s4, s5, s6, s7)


def animate(r, who, cam, only=None):
    B = K.Bake()
    cuts = [a + n for a, n in SHOTS] + [SHOTS[i][0] + math.ceil(c * FPS - 1e-6) for i, cc in CUTS_IN.items() for c in cc]
    vis = lambda o, f, on: B.put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
    r["live"] = {}
    wn, sweep = r["world"], r["cloudm"].node_tree
    lp = r["lamps"]
    for i, (a, n) in enumerate(SHOTS):
        if only is not None and i not in only:
            continue
        for k in range(n):
            f, t = a + k + 1, k / FPS
            s = FN[i](t, n / FPS)
            heads = {}
            for nm, p in who.items():
                p.pose(B, f, s.get(nm) or dict(root=FAR))
                heads[nm] = V(p.headpos) + V((0, 0, -0.02))
            for j, o in enumerate(who["you"].beards):  # his beard tells the days
                vis(o, f, j == (0, 9, 9, 0, 1, 1, 1, 2)[i])
            m = who["mum"]
            B.put(m.tail, "rotation_euler", f, (math.radians(-8 + 0.4 * s.get("tail", 0)), 0, math.radians(s.get("tail", 0))))
            g = s.get("glasses")
            for nm, p in who.items():  # no glint on a shut eye
                q = (s.get(nm) or {}).get("lid", 0)
                for o in p.hroot.children:
                    if "_catch" in o.name:
                        vis(o, f, (q if not isinstance(q, tuple) else max(q)) < 0.75)
            vis_g = g and g[0] > 0.01
            for o in m.glasses.children:
                vis(o, f, bool(vis_g))
            B.put(m.glasses, "location", f, (0, 0, 0.9 * (1 - g[0])) if vis_g else (0, 0, 0))
            pose_mouse(B, f, r, s, heads)
            r["camel"].pose(B, f, s.get("camel"))
            # the blanket in its five shapes
            q = s.get("cape")
            for nm, on, w in (("cape", bool(q), "you"), ("capem", bool(s.get("capem")), "mum")):
                P = s.get(w) or {}
                if on:
                    yw, ln = math.radians(P.get("yaw", 0)), math.radians(P.get("lean", 0))
                    nk = V(who[w].headpos) + K.Matrix.Rotation(yw, 3, "Z") @ V((0, 0.01 - 0.10 * math.sin(ln), -0.245 if w == "you" else -0.235))
                    fl, sw = (q["fly"], q["sway"]) if nm == "cape" else (4, 2 * math.sin(3 * t))
                    B.put(r[nm], "location", f, nk)
                    B.put(r[nm], "rotation_euler", f, (math.radians(fl) + 0.6 * ln, math.radians(sw), yw))
                else:
                    B.put(r[nm], "location", f, FAR)
                    B.put(r[nm], "rotation_euler", f, (0, 0, 0))
            for nm in ("fold", "bed"):
                q = s.get(nm)
                B.put(r[nm], "location", f, q[0] if q else FAR)
                B.put(r[nm], "rotation_euler", f, q[1] if q else (0, 0, 0))
            q = s.get("hug")
            B.put(r["hug"], "location", f, q[0] if q else FAR)
            B.put(r["hug"], "rotation_euler", f, q[1] if q else (0, 0, 0))
            B.put(r["hug"], "scale", f, (q[2],) * 3 if q else (1, 1, 1))
            B.put(r["door"], "rotation_euler", f, (0, 0, math.radians(s.get("door", 0))))
            B.put(r["lid"], "rotation_euler", f, (0, 0, math.radians(s.get("lid", 0))))
            q = s.get("hand")
            B.put(r["hand"], "location", f, q[0] if q else FAR)
            B.put(r["hand"], "rotation_euler", f, q[1] if q else (0, 0, 0))
            T = a / FPS + t
            for w, fs in enumerate(r["torches"]):
                for j, o in enumerate(fs):
                    z = 1 + 0.16 * math.sin(T * 17 + w * 2.1 + j) + 0.10 * math.sin(T * 29 + w + 2 * j)
                    x = 1 - 0.07 * math.sin(T * 17 + w * 2 + j)
                    B.put(o, "scale", f, (x, x, z))
                    B.put(o, "rotation_euler", f, (0.10 * math.sin(T * 11 + w + j), 0.10 * math.cos(T * 13 + w * 1.3), T * 2 + w))
            loc, tgt, lens, fst, foc = s["cam"]
            ST.aim(B, cam, f, loc, tgt, lens, fst, foc, 0.005)
            BL.cloud(B, r["dust"], f, t, s.get("dust"), FAR)
            B.put(r["ray"].data.materials[0].node_tree, 'nodes["power"].inputs[1].default_value', f, s.get("ray", 0))
            # light
            L, Z = s["light"], s.get("lamps", {})
            fk = lambda w, T=T: 1 + 0.07 * math.sin(T * 19 + w) + 0.05 * math.sin(T * 31 + 2.3 * w)  # noqa: E731
            for j in range(3):
                w = s["tl"][j]
                p = FAR if w is None else TORCH[w] + (V((-0.16 if TORCH[w].x > 0 else 0.16, 0, 0.16)) if w < 10 else V((0, -0.18, 0.16)))
                B.put(lp[f"t{j}"], "location", f, p)
                B.put(lp[f"t{j}"].data, "energy", f, 0 if w is None else Z.get("t", 0) * fk(w))
            q = s.get("hand")
            B.put(lp["hand"], "location", f, q[0] + V((0.05, -0.14, 0.14)) if q else FAR)
            B.put(lp["hand"].data, "energy", f, Z.get("hand", 0) * fk(7) if q else 0)
            B.put(lp["cof"].data, "energy", f, Z.get("cof", 0))
            B.put(lp["door"].data, "energy", f, Z.get("door", 0))
            for nm in ("hor", "zen"):
                B.put(wn, f'nodes["{nm}"].outputs[0].default_value', f, (*K.lin(L[nm]), 1))
            B.put(wn, 'nodes["bg"].inputs[1].default_value', f, L["sky"])
            cc = [x * L["sky"] for x in K.lin(L["cloud"])]
            B.put(sweep, 'nodes["Principled BSDF"].inputs["Emission Color"].default_value', f, (*cc, 1))
            B.put(sweep, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', f, 0.45)
            vis(r["stars"], f, False)
            vis(r["moon"], f, False)
            foc = V(foc)
            c_ = (V(loc) - foc).normalized()
            sd = V((-c_.y, c_.x, 0))
            B.put(lp["char"], "location", f, foc + c_ * 1.15 - sd * 0.55 + V((0, 0, 0.35)))
            B.put(lp["char"].data, "energy", f, Z.get("char", 0))
            fp = foc + c_ * 2.2 + sd * 1.0 + V((0, 0, 1.0))
            B.put(lp["fill"], "location", f, fp)
            B.put(lp["fill"], "rotation_euler", f, (fp - foc).to_track_quat("Z", "Y").to_euler())
            B.put(lp["fill"].data, "energy", f, Z.get("fill", 0))
            B.put(r["sun"].data, "energy", f, L["sun"])
            B.put(r["sun"].data, "color", f, K.lin(L["sunc"]))
            B.put(r["sun"], "rotation_euler", f, V(L["sund"]).to_track_quat("Z", "Y").to_euler())
            r["live"][f] = (T, t, s)
    B.write(cuts)


def before(r):
    def fn(f):
        _T, t, s = r["live"].get(f, (0, 0, {}))
        r["drops"].set(t, s.get("springs", ()))

    return fn
