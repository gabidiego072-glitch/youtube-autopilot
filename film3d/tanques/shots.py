"""The ten beats of "tanques en tu ciudad": who does what, the camera and the lamps, frame by frame."""

from __future__ import annotations

import json
import math
from pathlib import Path

from film3d.bunker.shots import SIDES, ax, rel, shake, squat
from film3d.escondite.shots import blink, talk, walk
from film3d.lib import kit as K
from film3d.lib import studio as ST
from film3d.tanques import city as C

V, ss, wob, FAR = K.V, K.ss, K.wob, C.FAR
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.40, 0.55, 0.45, 0.30, 0.35, 0.60, 0.65, 0.45, 0.60, 0.55, 0.50, 0.50, 0.60, 0.65, 0.55]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {4: (1.75,), 14: (1.55,)}
HIT = 0.95  # s0: the crates fly
PUM = 0.42
CHEW = SHOTS[14][1] / FPS - 0.55  # s9: the ground shakes again


def kwalk(P, pos, yaw, dist, step=0.40, lift=0.13, swing=0.9, bounce=0.035):
    return walk(P, pos, yaw, dist, step, lift, swing, bounce)


def lerp_path(pts, x):
    return K.keys(x, [(i / (len(pts) - 1), V(p)) for i, p in enumerate(pts)])


def salute(root, yaw):
    return (rel(root, yaw, -0.20, 0.20, 1.72), (-1, 0.1, 0.0), (0.7, 0, 0.5), None)


def s0(t, d):  # the first bite of bread... and the whole street shakes
    see = ss(t, 0.22, 0.42)
    run = K.clamp((t - 1.25) / (d - 1.25))
    p0 = P0
    pos = p0 + V((-0.55 * run, -2.35 * run * run, 0))
    q = 0.012 * math.sin(t * 70) * (1 - run)
    back = ss(t, 0.35, 0.6) * (1 - ss(t, 1.08, 1.25))
    kid = dict(root=p0 + V((0, 0, abs(q))), yaw=10 - 50 * back, head=(-2 - 6 * see, -62 * back, 4), look=(-0.6 * back, 0.2), lid=0.3 * (1 - see) + 0.02, wide=see, brow=(0.2 + 0.8 * see, -0.6 * see), lean=2 - 6 * see * (1 - run),
               mouth={"smile": 1 - see, "wow": see}, shrug=0.02 * see)  # fmt: skip
    if t > 1.25:
        kid = kwalk(dict(lean=16, head=(-12, 0, 0), mouth={"wow": 0.6, "eek": 0.4}, brow=(1, -0.6), wide=1, lid=0.02), pos, K.mix(10, -13, run), (pos - p0).length, 0.46, 0.17, 1.0, 0.05)
    lf = rel(pos, 10, 0.02, 0.27, 0.86 - 0.06 * see)
    kid["hands"] = {s: (lf + V((k * 0.15, 0.02, -0.02)), (k, 0.3, -0.5), (-k * 0.6, -0.6, 0.2), None) for s, k in SIDES}
    kid["grip"] = {"L": "grip", "R": "grip"}
    y = 12.6 + 5.4 * (HIT - min(t, 2.30)) + 0.25 * ss(t, 2.3, 2.5)
    kick = shake(t, HIT, 0.05)
    rum = V((math.sin(t * 61), 0, math.cos(t * 77))) * 0.010
    tk = [dict(at=(0.55, y, 0), scale=1.4, pitch=-4, tur=6 * math.sin(t * 2.2), rock=2.2 * math.sin(t * 23) + 3 * math.sin((t - HIT) * 18) * math.exp(-max(0, t - HIT) * 5) * (t > HIT)), dict(at=(-1.6, y + 7.2, 0), tur=-12, pitch=-6, rock=math.sin(t * 21)), dict(at=(1.9, y + 9.2, 0), tur=15, pitch=-2, rock=math.sin(t * 25))]
    cam = K.mix(V((0.42, -1.75, 0.62)), V((0.30, -2.15, 0.80)), ss(t, 0.9, d)) + rum + kick
    return dict(cam=(cam, V((0.02, 6.0, 1.75)) + kick * 0.5, 32, 3.0, K.mix(V(pos) + V((0, 0, 1)), V((0, 4.5, 1)), ss(t, 1.7, 2.3))), kid=kid, loaf=(lf, (0, 0, 0.1)), tanks=tk, crash=t - HIT, quake=1.0, head=1.0, lights=dict(fill=55, char=9))  # fmt: skip


def s1(t, d):  # a statue with a dove on its cap
    top = C.PED + V((0, 0, 0.85))
    near = ss(t, 0.55, 1.05)
    peek = ss(t, 1.75, 1.95) * (1 - ss(t, 2.25, 2.35))
    away = ss(t, 2.3, d + 0.2)
    tr = 0.006 * math.sin(t * 55) * near * (1 - away)
    kid = dict(root=top + V((tr, 0, 0)), yaw=-24, lean=-7, twist=8, head=(-10, 14, 0), look=(0.75 * near * (1 - away) + 0.3 * away, 0.1 - 0.3 * near), lid=0.10 + blink(t, (2.5,)), wide=0.6 * near, brow=(0.7 * near, -0.4), mouth={"smirk": 1 - near, "rest": near * (1 - away), "grin": away},
               feet={"L": (top + V((0.13, -0.13, 0)), 0), "R": (top + V((-0.12, 0.10, 0)), 0)}, crouch=0.03)  # fmt: skip
    kid["hands"] = {"R": (rel(top, -24, -0.26, 0.22, 1.03), (-0.8, 0.3, -0.6), (-0.3, 0.9, 0.5), None), "L": (rel(top, -24, 0.215, 0.02, 0.47), (1, 0.4, 0.1), (-0.8, -0.4, 0), None)}
    kid["grip"] = {"R": "point", "L": "grip"}
    g0, g1 = V((-2.1, 4.35, 0)), V((0.50, 4.45, 0))
    pos = K.mix(g0, g1, ss(t, 0, 1.0))
    guard = walk(dict(lean=4 + 9 * near, head=(-8 * near, 4, 6 * math.sin(t * 3)), mouth={"o": near * (1 - away), "rest": 1 - near + near * away}, brow=((0.9 * near, 0.6), (-0.2 * near, 0.6)), look=(0.2, 0.7 * near), lid=(0.05, 0.05 + 0.5 * near), squint=0.2), pos, 62, 2.6 * ss(t, 0, 1.0), 0.34, 0.08, 0.2, 0.02, legx=0.1)  # fmt: skip
    if t > 2.25:
        guard.update(yaw=K.mix(62, 8, away), mouth={"worry": 1}, shrug=0.05 * math.sin(math.pi * K.clamp((t - 2.25) / 0.7)))
    tp = K.mix(rel(pos, 62, -0.25, 0.50, 1.18), rel(g1, 62, -0.12, 0.52, 1.42), near)
    td = (K.mix(V((0.6, 5.0, 0.2)), top + V((0, 0, 0.98)), near) - tp).normalized()
    guard["hands"] = {"R": (tp - td * 0.05, (-0.8, 0.2, -0.5), None, None), "L": (rel(pos, 62, 0.27, 0.05, 0.86), (0.8, 0.6, 0), None, None)}
    guard["grip"] = {"R": "grip"}
    cam = K.mix(V((0.70, 1.75, 1.22)), V((0.86, 2.15, 1.42)), ss(t, 0, d))
    hp = -1 if peek > 0.5 else 0
    return dict(cam=(cam, V((1.12, 5.0, 1.52)), 31, 3.4, top + V((-0.2, -0.3, 0.9))), kid=kid, guard=guard, torch=(tp, td, 14), dove=("kid", 30 + 60 * hp + 10 * math.sin(t * 5), 0.012 * abs(math.sin(t * 9)) * peek), tanks=[dict(at=(-0.4, 21, 0)), dict(at=(-2.0, 25, 0)), dict(at=(1.6, 27, 0))],
                head=0.8, lights=dict(fill=34, char=7))  # fmt: skip


def s2(t, d):  # the smell of bread; the baker holds up one loaf... and points at a sack
    kr = V((-3.12, 7.38, 0.0))
    b0 = V((-4.72, 7.62, 0))
    smell = 1 - ss(t, 0.9, 1.15)
    deal = ss(t, 1.35, 1.6)
    kid = dict(root=kr + V((0, 0, 0)), yaw=-62, lean=8 * smell, head=(-14 * smell - 6, 10, 4 * math.sin(t * 3)), look=(-0.1, 0.35), lid=0.05 + 0.6 * smell * ss(t, 0.1, 0.4), brow=(0.7, -0.4 * deal), wide=0.6 * deal,
               mouth={"smile": smell, "wow": (1 - smell) * (1 - deal), "worry": 0.0, "o": deal})  # fmt: skip
    kid["feet"] = {s: (rel(kr, -62, k * 0.09, 0, 0.0), 30 * (1 - deal)) for s, k in SIDES}
    kid["hands"] = {"R": (rel(kr, -62, -0.05, 0.165, 0.60 + 0.02 * math.sin(t * 12)), (-0.8, 0.4, -0.3), (0.8, 0.3, 0), None), "L": (K.mix(rel(kr, -62, 0.20, 0.12, 0.52), V((-3.72, 7.52, 0.86)), 1 - deal), (0.8, 0.3, -0.5), None, None)}
    up = ss(t, 0.35, 0.8)
    lp = K.mix(V((-4.35, 7.35, 1.02)), V((-4.16, 7.30, 1.52 + 0.02 * math.sin(t * 7))), up)
    lp = K.mix(lp, V((-4.50, 7.24, 1.50)), deal)
    baker = dict(root=b0, yaw=66, lean=12 - 4 * deal, head=(4, 14, 5), mouth=talk(t * 0.9, 0.9), brow=(0.6, 0.3 * deal), lid=(0.12, 0.12 + 0.85 * ss(t, 1.95, 2.05) * (1 - ss(t, 2.25, 2.35))), look=(0.2, -0.45), squint=0.25)
    sk = V((-3.92, 8.22, 0.80))
    baker["hands"] = {"R": (lp + V((-0.10, 0.0, -0.03)), (-0.8, 0.2, -0.5), (0.6, 0.6, 0.2), None), "L": (K.mix(V((-4.2, 8.0, 0.92)), sk + V((-0.16, -0.16, 0.36)), deal), (0.8, 0.2, -0.4), (0, 0.6, -0.4) if deal > 0.5 else None, None)}
    baker["grip"] = {"R": "grip", "L": "point" if deal > 0.5 else "relax"}
    cam = K.mix(V((-0.72, 5.55, 1.22)), V((-1.05, 5.85, 1.26)), ss(t, 0, d))
    return dict(cam=(cam, V((-3.95, 7.66, 1.30)), 36, 3.4, V((-3.8, 7.4, 1.2))), kid=kid, baker=baker, loaf=(lp, (0, 0, 0.9)), sack=(sk, (0, 0, 1.0)), lights=dict(fill=22, char=6))


def s3(t, d):  # sack after sack, to the people in the cellars
    if t < CUTS_IN[4][0]:
        p = K.mix(V((0.9, 13.6, 0)), V((0.1, 8.6, 0)), t / 1.75)
        hd = -9
        kid = kwalk(dict(lean=24, head=(-20, 10 * math.sin(t * 4), 5), look=(0.8 * math.sin(t * 4), 0), mouth={"eek": 0.7, "smile": 0.3}, brow=(0.5, -0.5), lid=0.1, squint=0.2), p, hd, 2.9 * t, 0.30, 0.09, 0, 0.03)
        b = 0.03 * math.sin(2 * math.pi * 2.9 * t / 0.30)
        sk = rel(p, hd, 0.0, -0.30, 0.66 + b)
        kid["hands"] = {s: (rel(p, hd, k * 0.11, 0.05, 0.80), (k, 0.5, -0.5), (0, -0.6, 0.6), None) for s, k in SIDES}
        kid["grip"] = {"L": "grip", "R": "grip"}
        cam = V((0.25, 5.6 - 0.25 * t, 0.80))
        gx = V((-2.35, 16.4, 0))
        guard = walk(dict(head=(0, 0, 0), mouth="rest", brow=(-0.2, 0.7)), gx + V((1.1 * t, 0, 0)), 90, 1.1 * t, 0.32, 0.07, 0.4, 0.02, legx=0.1)
        return dict(cam=(cam, V((0.25, 11.0, 1.05)), 38, 3.0, p + V((0, 0, 0.9))), kid=kid, guard=guard, sack=(sk, (0.5, 0.12 * math.sin(t * 9), 0.15)), sacks=1.45, tanks=[dict(at=(-0.6, 21.5, 0)), None, None], head=0.7, lights=dict(fill=40, char=7))
    u = t - CUTS_IN[4][0]
    L = d - CUTS_IN[4][0]
    kr = V((1.62, 10.05, 0))
    yaw = 58
    give = ss(u, 0.05, 0.45)
    get = ss(u, 0.75, 1.05)
    bite = ss(u, 1.35, 1.5)
    ch = abs(math.sin(u * 16)) * bite
    n0 = C.CELL + V((0.0, 0.05, -0.66 - 0.45 * ss(u, 1.45, L)))
    kid = dict(root=kr, yaw=yaw - 40 * bite, crouch=0.10 * (1 - bite), lean=14 * (1 - bite), head=(6 - 10 * bite, 4, 5), look=(0.1, -0.2 * (1 - bite)), lid=0.12 + 0.5 * bite * ch, squint=0.4 * bite, brow=(0.7, 0), mouth={"grin": 1 - bite, "laugh": 0.0, "wow": bite * (1 - ch), "smile": bite * ch})
    neigh = dict(root=n0, yaw=-38, lean=8, head=(4, 0, -5), look=(-0.2, -0.1), lid=0.1 + blink(u, (0.6, 1.3)), brow=(0.8, -0.3), mouth={"grin": 1}, squint=0.2)
    s0_, s1_ = V((1.98, 10.05, 0.62)), C.CELL + V((-0.12, -0.32, 0.36))
    sk = K.mix(s0_, s1_, give) + V((0, 0, 0.15 * math.sin(math.pi * give)))
    sk.z -= 0.75 * ss(u, 0.5, 0.95)
    l0, l1 = C.CELL + V((-0.32, -0.22, 0.55)), K.mix(rel(kr, yaw, 0.0, 0.30, 0.74), rel(kr, 18, 0.0, 0.265, 0.925), bite)
    lp = K.mix(l0 + V((0, 0, -0.5 * (1 - ss(u, 0.5, 0.8)))), l1, get)
    kid["hands"] = {s: (K.mix(K.mix(s0_ + V((0, k * 0.17, 0.12)), rel(kr, yaw, k * 0.18, 0.30, 0.66), give), lp + V((k * 0.14, 0, -0.02)), get), (k, 0.3, -0.5), None, None) for s, k in SIDES}
    kid["grip"] = {"L": "grip", "R": "grip"}
    neigh["hands"] = {"R": (K.mix(sk + V((-0.10, 0.18, 0.25)), l0 + V((0.10, 0.06, -0.02)), ss(u, 0.45, 0.7)), (-0.7, 0.3, -0.5), None, None), "L": (C.CELL + V((0.40, 0.02, 0.42)), (0.8, 0.3, -0.2), None, None)}
    cam = K.mix(V((1.15, 6.75, 1.05)), V((1.35, 7.15, 1.05)), ss(u, 0, L))
    return dict(cam=(cam, V((2.02, 10.4, 0.95)), 37, 3.2, V((1.85, 10.1, 1.0))), kid=kid, neigh=neigh, sack=(sk, (0, 0, 0.5)), loaf=(lp, (0, 0, 0.3)), lights=dict(fill=30, char=8, cell=1))


def s4(t, d):  # over the roofs; the light sweeps, and he folds himself behind the chimney
    R = C.RIDGE
    hide = 1.38
    x = -2.75 + 2.45 * K.clamp(t / 1.15) if t < 1.15 else -0.30 + 1.22 * K.clamp((t - 1.15) / 0.28)
    p = R + V((x, 0 if t < 1.15 else -0.02, 0.10))
    h = ss(t, hide, hide + 0.16)
    out = ss(t, 2.3, 2.5)
    kid = kwalk(dict(lean=14, head=(-6, -18 - 20 * math.sin(t * 5), 0), look=(-0.6, 0), mouth={"eek": 0.6, "o": 0.4}, brow=(0.8, -0.6), lid=0.06), p, 78, x + 3, 0.42, 0.15, 0.8, 0.04)
    if h > 0:
        q = R + V((0.92, -0.10, 0.06))
        kid = dict(root=q, yaw=0, crouch=0.10 + 0.16 * h * (1 - out), lean=-3, roll=-22 * out, head=(0, 30 * out, -10 * out), look=(0.9 * math.sin((t - hide) * 3.4) * (1 - out) + 0.8 * out, 0.2), wide=1 - out, lid=0.02, brow=(1.0, -0.7 * (1 - out)), mouth={"eek": 1 - out, "smirk": out}, knees=0.4,
                   feet={s: (q + V((k * 0.12, -0.14, -0.07)), 0) for s, k in SIDES}, shrug=0.03 * h)  # fmt: skip
        kid["hands"] = {s: (q + V((k * 0.20, 0.02, 0.62)), (k, 0.2, -0.4), (k * 0.2, 0, 1), (0, -1, 0)) for s, k in SIDES}
        kid["grip"] = {"L": "open", "R": "open"}
        sk = q + V((-0.40, 0.02, 0.0))
        rot = (0, 0, 0.3)
    else:
        sk = rel(p, 78, 0, -0.27, 0.60 + 0.03 * math.sin(t * 24))
        rot = (0.4, 0, math.radians(78))
        kid["hands"] = {"R": (rel(p, 78, -0.10, 0.05, 0.79), (-1, 0.5, -0.5), None, None), "L": (rel(p, 78, 0.34, 0.05 + 0.12 * math.sin(t * 11), 0.80), (0.8, 0.3, -0.3), None, None)}
        kid["grip"] = {"R": "grip", "L": "open"}
    # the light: chases him, sweeps the chimney, moves on
    sp = R + V((K.keys(t, [(0, -5.6), (0.9, -2.6), (1.55, 0.55), (1.95, 1.0), (2.6, 5.5), (3.2, 8)]), -0.3, 0.15 + 0.35 * math.sin(t * 2.1)))
    src = R + V((-7.5, -7.5, 9.5))
    cam = K.mix(R + V((-1.10, -4.05, 0.95)), R + V((0.28, -3.55, 0.92)), ss(t, 0.1, 1.7))
    return dict(cam=(cam, K.mix(R + V((-1.0, 0.6, 1.05)), R + V((0.55, 0.6, 1.00)), ss(t, 0.1, 1.6)), 34, 3.4, V(kid["root"]) + V((0, 0, 0.8))), kid=kid, sack=(sk, rot), search=(src, sp, 9000), beams=t, lights=dict(fill=70, char=7))


def s5(t, d):  # a barrel on tiptoe
    st = K.clamp(t / 0.95) * 0.55 + K.clamp((t - 1.72) / (d - 1.72)) * 0.45  # goes, freezes, goes on
    x = K.mix(1.45, -0.85, st)
    mv = t < 0.95 or t > 1.72
    f = 15 if t < 1 else 26
    up = 0.21 * (1 if mv else 0) + (0.21 * (1 - ss(t, 0.95, 1.02)) if 0.95 <= t < 1.72 else 0)
    if t > 1.60:
        up = 0.21 * ss(t, 1.60, 1.72)
    p = V((x, 10.4, 0))
    a = math.sin(t * f)
    kid = dict(root=p + V((0, 0, -0.17)), yaw=-90, crouch=0.24 + 0.02 * a, head=(20, 0, 0), feet={"L": (p + V((0.07 * a if mv else 0.03, -0.07, 0.05 * max(0, a) if mv else 0)), 35 if mv else 0), "R": (p + V((-0.07 * a if mv else -0.03, 0.07, 0.05 * max(0, -a) if mv else 0)), 35 if mv else 0)})
    kid["hands"] = {s: (p + V((0.05, k * 0.13, 0.62)), (k, 0.3, -0.3), None, None) for s, k in SIDES}
    turn = ss(t, 0.80, 0.98) * (1 - ss(t, 1.50, 1.66))
    gp = V((0.62, 12.7, 0))
    guard = dict(root=gp, yaw=K.mix(168, 14, turn), head=(8 * turn, -14 * turn, 7 * turn), look=(-0.3, -0.5), brow=((0.9 * turn, 0.5), (-0.2, 0.7)), lid=0.1 + blink(t, (1.2, 1.32)), mouth={"o": turn, "rest": 1 - turn}, lean=6 * turn)
    guard["hands"] = {"R": (rel(gp, guard["yaw"], -0.18, 0.24, 1.72 if turn > 0.5 else 1.0), (-0.9, 0.1, -0.2), (0.4, 0.2, 1) if turn > 0.5 else None, None), "L": (rel(gp, guard["yaw"], 0.27, 0.06, 0.86), (0.9, 0.6, 0), None, None)}
    cam = K.mix(V((0.30, 6.7, 0.78)), V((-0.05, 7.1, 0.74)), ss(t, 0, d))
    return dict(cam=(cam, K.mix(V((0.42, 11.0, 0.98)), V((-0.15, 11.0, 0.92)), ss(t, 0.2, d)), 33, 3.4, V((x * 0.6, 10.4, 0.8))), kid=kid, guard=guard, barrel=(p + V((0, 0, up)), 7 * a * (1 if mv else 0), (0.35 * math.sin((t - 1) * 9) if 1.0 < t < 1.6 else -0.5 * (t < 1.0) - 0.5 * (t > 1.7))),
                tanks=[dict(at=(-1.6, 20.5, 0), yaw=-10), dict(at=(1.9, 24, 0), yaw=8), None], head=0.7, lights=dict(fill=40, char=8))  # fmt: skip


def siren(t, d):  # planes over the roofs, parachutes in the searchlights
    p = V((-0.42, 3.7, 0))
    see = ss(t, 0.15, 0.4)
    back = ss(t, 1.75, 2.0)
    yaw = 150 - 118 * back
    kid = dict(root=p + V((0, 0, 0.05 * math.sin(math.pi * back))), yaw=yaw, lean=K.mix(-10 * see, 2, back), head=(-30 * see * (1 - back) - 4, 14 * math.sin(t * 2.2) * (1 - back), 0), look=(0.2, 0.6 * (1 - back)), wide=1, lid=0.02, brow=(1, -0.7), mouth={"wow": 1 - back, "eek": back}, shrug=0.03 * back)
    kid["hands"] = {"L": (K.mix(rel(p, yaw, 0.24, 0.20, 1.32), rel(p, yaw, 0.25, 0.04, 1.02), back), (1, 0.2, -0.3), (0, 0.5, 1), None), "R": (K.mix(rel(p, yaw, -0.26, 0.03, 0.42), rel(p, yaw, -0.25, 0.04, 1.02), back), (-1, 0.3, -0.3), None, None)}
    kid["grip"] = {"L": "point" if back < 0.5 else "open", "R": "open"}
    pl = []
    for j, (x, dy, z) in enumerate(((-0.4, 0, 9.0), (-4.6, 5.5, 10.4), (4.4, 7.5, 11.0))):
        y = 27 + dy - 8.6 * t
        pl.append(((x + 0.25 * math.sin(t * 2 + j), y, z + 0.15 * math.sin(t * 3 + 2 * j)), (0.04, 0.10 * math.sin(t * 1.7 + j), 0), 1.45))
    pa = [((x + 0.35 * math.sin(t * 1.6 + j), y, z - 0.95 * t), (0.10 * math.cos(t * 1.6 + j), 0.16 * math.cos(t * 1.6 + j), 0.5 * j - 0.6), 0.95) for j, (x, y, z) in enumerate(((1.35, 9.2, 5.9), (-1.7, 13.5, 7.4), (2.6, 17.5, 9.6), (0.2, 21.5, 10.4)))]
    cam = K.mix(V((0.42, 0.35, 0.50)), V((0.30, 0.60, 0.46)), ss(t, 0, d))
    return dict(cam=(cam, V((0.10, 7.0, 3.35)), 27, 3.6, p + V((0, 0.3, 1))), kid=kid, planes=pl, paras=pa, tanks=[dict(at=(0.6, 25 - 1.2 * t, 0)), dict(at=(-1.8, 30, 0)), None], head=0.8, lights=dict(fill=70, char=9, para=420))  # fmt: skip


BANGS = ((0.05, (1.75, 9.6, 0.0)), (0.80, (-1.75, 8.0, 0.0)), (1.60, (1.35, 6.4, 0.0)))


def bombs(t, d):  # the street blows up behind him, puff after puff
    y = 9.0 - 2.35 * t
    p = V((0.05 + 0.32 * math.sin(t * 2.6), y, 0))
    hd = 14 * math.cos(t * 2.6)
    duck = sum(math.exp(-6 * (t - a)) for a, _ in BANGS if t > a)
    kid = kwalk(dict(lean=17 + 6 * duck, head=(-14 + 6 * duck, 10 * math.sin(t * 5), 0), mouth={"wow": 0.5, "eek": 0.5}, brow=(1, -0.7), wide=1 - 0.8 * K.clamp(duck), lid=0.02 + 0.6 * K.clamp(duck)), p, hd, 2.45 * t, 0.46, 0.19, 0, 0.055)
    b = 0.055 * abs(math.sin(math.pi * 2.45 * t / 0.46))
    sk = rel(p, hd, 0, 0.02, 1.24 + b - 0.03 * duck)
    kid["hands"] = {s: (sk + rel(V((0, 0, 0)), hd, k * 0.17, 0.03, 0.07), (k, 0.2, -0.3), (-k * 0.3, 0, 1), None) for s, k in SIDES}
    kid["grip"] = {"L": "open", "R": "open"}
    pl = [((-2.4 + 1.4 * t, 30 - 9 * t, 11.5), (0.0, 0.12, 0.10), 1.3), ((3.4 + 1.2 * t, 37 - 9 * t, 13.0), (0, 0.1, 0.10), 1.3)]
    cam = V((0.22, y - 3.15, 0.62)) + sum((shake(t, a, 0.045) for a, _ in BANGS), V((0, 0, 0)))
    return dict(cam=(cam, V((0.05, y + 0.6, 1.22)), 27, 3.4, p + V((0, 0, 1))), kid=kid, sack=(sk, (0.10 * math.sin(t * 16), 0.12 * math.sin(t * 13), 0.3)), sacks=1.0, booms=BANGS, planes=pl, quake=0.0, tanks=[dict(at=(-1.2, 23 - 1.5 * t, 0), tur=8), None, None], head=0.7, lights=dict(fill=60, char=9))  # fmt: skip


def wire(t, d):  # on his belly, sack and all, with boots walking by
    o = V((-0.1, 11.75, 0))
    stop = ss(t, 1.35, 1.5) * (1 - ss(t, 2.3, 2.45))
    y = 13.05 - 0.75 * min(t, 1.40) - 0.75 * max(0, t - 2.35)
    p = V((0.0, y, 0))
    a = math.sin(t * 7) * (1 - stop)
    kid = dict(root=p + V((0, 0, -0.30)), yaw=5 * a, lean=74, head=(-66 + 22 * stop, 6 * a + 16 * stop, 4 * a), look=(0.8 * stop, 0.1 + 0.5 * stop), lid=0.04, wide=stop, squint=0.3 * (1 - stop), brow=(0.4 + 0.6 * stop, 0.3 - 1.0 * stop), mouth={"eek": 0.5 * (1 - stop), "rest": 0.5 + 0.5 * stop}, twist=8 * a,
               feet={"L": (p + V((0.13, 0.62 + 0.10 * a, 0.03)), 70), "R": (p + V((-0.13, 0.62 - 0.10 * a, 0.03)), 70)}, knees=0.7)  # fmt: skip
    kid["hands"] = {"L": (p + V((0.22, -0.40 - 0.11 * a, 0.07)), (1, 0.2, 0.2), (0.15, -1, 0.05), (0, 0, -1)), "R": (p + V((-0.22, -0.40 + 0.11 * a, 0.07)), (-1, 0.2, 0.2), (-0.15, -1, 0.05), (0, 0, -1))}
    kid["grip"] = {"L": "open", "R": "open"}
    sk = p + V((0.02 * a, 0.50, 0.24))
    gx = -2.6 + 1.75 * t
    guard = walk(dict(lean=3, head=(6, -8, 0), brow=(-0.2, 0.8), mouth="rest", look=(-0.3, 0)), V((gx, 15.6, 0)), 90, 1.75 * t, 0.42, 0.10, 0.5, 0.02, legx=0.1)
    guard2 = walk(dict(lean=3, head=(6, 8, 0), brow=(-0.2, 0.6), mouth="rest"), V((gx - 1.35, 15.8, 0)), 90, 1.75 * t + 0.4, 0.42, 0.10, 0.5, 0.02, legx=0.1)
    cam = K.mix(V((1.15, 9.55, 0.62)), V((0.95, 9.75, 0.58)), ss(t, 0, d))
    sp = V((K.keys(t, [(0, -2.6), (1.3, -1.2), (2.0, 0.5), (3.6, 3.0)]), 13.7, 0))
    return dict(cam=(cam, V((0.0, 13.0, 0.62)), 33, 3.0, p + V((0, -0.35, 0.35))), kid=kid, guard=guard, guard2=guard2, sack=(sk, (1.35, 0, 0.1)), sacks=0.85, wire=o, search=(V((-5.5, 24, 9.5)), sp, 2600), tanks=[dict(at=(0.4, 23.5, 0), tur=10), None, None], head=0.5, lights=dict(fill=46, char=8))  # fmt: skip


def dive(t, d):  # the plane comes down the street, straight at him
    hit = 1.62
    y = 7.2 - 2.3 * min(t, 1.32) - 0.6 * ss(t, 1.32, 1.6)
    p = V((-0.10, y, 0))
    dk = ss(t, 1.28, 1.52) * (1 - ss(t, 2.35, 2.6))
    up = ss(t, 2.35, 2.6)
    kid = kwalk(dict(lean=17, head=(-10, -34 * ss(t, 0.35, 0.55) * (1 - ss(t, 0.85, 1.05)), 0), look=(-0.3, 0.1), mouth={"wow": 0.6, "eek": 0.4}, brow=(1, -0.7), wide=1, lid=0.02), p, 0, 2.3 * t, 0.46, 0.17, 1.0, 0.05)
    if t > 1.30:
        q = squat(p, 0, 0.02 + 0.22 * dk, 4 + 48 * dk)
        q.update(head=(6 * dk - 26 * up, 0, 0), lid=0.95 * dk + 0.03, mouth={"eek": 1 - up, "wow": up}, brow=(0.8, -0.6), look=(0, 0.7 * up), wide=up, knees=0.4)
        cp = rel(p, 0, 0, 0.02 + 0.30 * dk, 1.22 - 0.40 * dk)
        q["hands"] = {s: (cp + V((k * 0.20, 0.0, 0.0)), (k, 0.2, 0.1), (-k * 0.6, 0, 0.8), None) for s, k in SIDES}
        q["grip"] = {"L": "open", "R": "open"}
        kid = q
    k = t - hit
    py = p.y + 0.2 - 15.0 * k
    pz = 2.05 + (0.060 * (py - p.y) ** 1.55 if py > p.y else 0.10 * (p.y - py) ** 1.2)
    slope = K.clamp((py - p.y) * 0.030, -0.3, 0.55)
    pl = [((0.05 + 0.02 * py, py, pz), (slope, 0.10 * math.sin(t * 5) * K.clamp((py - 3) / 20), 0), 1.12)] if py > -7 else []
    cam = K.mix(V((0.40, 1.30, 0.55)), V((0.30, 1.05, 0.50)), ss(t, 0, d)) + shake(t, hit - 0.02, 0.06)
    return dict(cam=(cam, V((0.0, 8.0, 1.95)), 26, 3.8, p + V((0, 0, 0.9))), kid=kid, planes=pl, paraP=(-0.9, py - 4.2, pz + 0.3), quake=1.0 * (k > -0.1) * math.exp(-1.2 * max(0, k)), blow=max(0.0, k), tanks=[dict(at=(-1.5, 24, 0)), None, None], head=0.7, lights=dict(fill=60, char=9, para=420 * (py > 7.5)))  # fmt: skip


def parade(t, d):  # left, right, left, right
    st, sp = 0.46, 1.55
    y = 9.6 - sp * t
    slip = ss(t, 1.15, 1.3) * (1 - ss(t, 1.75, 1.95))
    q = math.sin(math.pi * sp * t / st)

    def sol(x, yy, extra):
        e = walk(dict(lean=-3, head=(-3, 0, 0), brow=(-0.3, 0.7), mouth="rest", lid=0.15, **extra), V((x, yy, 0)), 0, sp * t, st, 0.17, 0.85, 0.03, legx=0.1)
        return e

    guard, guard2 = sol(-0.62, y + 0.35, {}), sol(0.72, y + 1.75, {})
    if t > 1.95:
        guard["look"] = (0.9, -0.5)
        guard["brow"] = ((0.9, 0.4), (-0.2, 0.7))
    p = V((0.10, y - 0.15, 0))
    kid = kwalk(dict(lean=-9, head=(-8 - 6 * slip, -6 * slip, 4 * q), look=(-0.7 * (t > 0.5) * (t < 1.1), 0.1), mouth={"rest": 1 - slip, "eek": slip} if t < 1.9 else {"smirk": 1}, brow=(0.7, 0.2), lid=0.05, shrug=0.02), p, 0, sp * t, st, 0.20, 0, 0.05)
    kid["hands"] = {"R": (rel(p, 0, -0.21, 0.15, 1.13), (-1, 0.1, 0.2), (0.7, 0, 0.6), None), "L": (rel(p, 0, 0.22, 0.10 * q, 0.55), (0.7, 0.6, 0), None, None)}
    kid["grip"] = {"R": "open", "L": "grip"}
    if slip > 0.05:
        kid["hands"]["R"] = (rel(p, 0, -0.24, 0.12, 1.24 - 0.05 * slip), (-1, 0.1, 0.2), (0.5, 0, 0.8), None)
    cam = V((0.95, y - 3.25, 0.92))
    tk = [dict(at=(-0.1, y + 7.6, 0), rock=1.3 * math.sin(t * 25), pitch=-5), dict(at=(-2.1, y + 13, 0)), dict(at=(2.0, y + 14, 0))]
    pl = [((-3 + 2 * t, 34 - 8 * t, 13), (0, 0.1, 0.2), 1.3)]
    return dict(cam=(cam, V((0.08, y + 0.4, 1.12)), 30, 3.2, p + V((0, 0, 1.0))), kid=kid, guard=guard, guard2=guard2, khelm=(0.10 - 0.085 * slip + 0.012 * abs(q), 0.12 * q - 0.05), sack=(rel(p, 0, 0.02, -0.21, 0.52 + 0.02 * q), (0.12, 0, math.pi)), sacks=0.85, tanks=tk, planes=pl, head=0.9, lights=dict(fill=60, char=9))  # fmt: skip


BT = V((0, 17.4, 0))  # where the biggest tank waits


def s6(t, d):  # clonk
    hit = 0.42
    y = K.mix(11.5, 13.15, K.clamp(t / hit) ** 0.9)
    bn = 0.10 * math.sin(math.pi * K.clamp((t - hit) / 0.25))
    p = V((0.16, y - 0.12 * ss(t, hit, hit + 0.2), 0))
    pop = ss(t, 0.85, 1.05)
    turn = ss(t, 1.25, 1.55)
    look = ss(t, 1.25, 1.75)
    kid = dict(root=p + V((0, 0, 0.12 * pop)), yaw=K.mix(-20, 25, 0), crouch=0.30 * (1 - pop), head=(-10 * look, K.mix(0, 115, 0) * 0 + 38 * turn - 38 * ss(t, 1.9, 2.1), 5), look=(0.8 * turn * (1 - ss(t, 1.9, 2.1)), 0.7 * look), lid=0.2 * (1 - look) + 0.02, wide=look, brow=(0.3 + 0.7 * look, -0.7 * look), mouth={"smirk": 1 - look, "eek": look})
    kid["hands"] = {s: (p + V((k * 0.22, -0.24, 0.93 * pop + 0.05)), (k, 0.3, -0.3), (0, -0.6, -0.3), None) for s, k in SIDES}
    kid["grip"] = {"L": "relax", "R": "relax"}
    wake = ss(t, 1.05, 1.3)
    tk = dict(at=BT, scale=C.BIG, tur=0, pitch=K.mix(-14, -3, ss(t, 1.5, d)), rock=2.5 * math.sin((t - 1.1) * 30) * math.exp(-max(0, t - 1.1) * 3) * (t > 1.1), lid=70 * ss(t, 1.5, 1.7))
    cam = K.mix(V((0.62, 10.05, 0.72)), V((0.52, 9.75, 0.62)), ss(t, 0.9, 1.9)) + shake(t, hit, 0.02) + shake(t, 1.1, 0.02)
    gp = V((0.12 * C.BIG, 17.4 + 0.35 * C.BIG, 1.60 + 0.55 * ss(t, 1.5, 1.8)))
    guard = dict(root=gp, yaw=0, lean=16, head=(14, 0, 0), look=(0, -0.6), brow=(-0.3, 0.9), mouth={"eek": 0.8, "rest": 0.2}, lid=0.15) if t > 1.45 else None
    if guard:
        guard["hands"] = {s: (gp + V((k * 0.42, -0.35, 0.95)), (k, 0.3, 0), None, None) for s, k in SIDES}
    lid = V((0.40, 0.12, 0.28)) * pop + V((0, 0, 0.0))
    return dict(cam=(cam, K.mix(V((0.16, 13.5, 0.95)), V((0.10, 14.5, 1.85)), ss(t, 1.0, 1.7)), 25, 3.6, K.mix(p + V((0, 0, 0.8)), V((0.1, 14.0, 1.5)), 0.25)), kid=kid, guard=guard, barrel=(p + V((0, 0, 0.0 + bn)), 6 * math.sin((t - hit) * 20) * math.exp(-max(0, t - hit) * 7) * (t > hit), 0.0),
                blid=(lid, 0.9 * pop), tanks=[tk, None, None], head=0.02 + 1.3 * wake, lights=dict(fill=30 + 25 * wake, char=8))  # fmt: skip


def muzzle(pitch, scale=C.BIG, at=BT, ln=2.42):
    a = math.radians(pitch)
    return V(at) + V((0, 0.10 - 0.98 - ln * math.cos(a), 1.44 + 0.36 - ln * math.sin(a))) * scale


def s7(t, d):  # the cannon comes down... and swallows a sack of flour
    pt = K.keys(t, [(0, 2), (0.95, 24), (5, 24)])
    mz = muzzle(24)
    now = muzzle(pt)
    k0 = mz + V((-0.10, -0.92, 0))
    k0.z = 0
    jump = ss(t, 1.05, 1.25)
    push = ss(t, 1.30, 1.75)
    more = ss(t, 1.85, 2.1)
    kid = dict(root=k0 + V((0, 0.28 * push, 0)), yaw=192, lean=K.mix(-6, 20, jump), head=(-14, K.mix(46, 30, jump), 0), look=(0.5, 0.2), lid=0.05, wide=1 - jump, brow=(0.8 - 1.0 * jump, -0.7 + 1.4 * jump), mouth={"eek": 1 - jump, "grin": jump * 0.0, "smirk": jump * (1 - more), "laugh": more}, crouch=0.03 * push)
    kid["feet"] = {"L": (rel(k0, 192, 0.12, 0.10 * jump, 0), 20 * jump), "R": (rel(k0, 192, -0.10, -0.16 * jump, 0), 25 * jump)}
    dv = V((0, math.cos(math.radians(24)), math.sin(math.radians(24))))
    s_in = mz - dv * 0.30
    sk = K.mix(rel(k0, 192, 0, 0.30, 0.50), s_in, jump) + dv * (0.62 * push)
    q = K.mix(1.0, 0.74, push)
    kid["hands"] = {s: (K.mix(sk + V((-k * 0.18, -0.05, 0.20)), mz + V((-k * 0.15, -0.10 + 0.04 * push, 0.0)), push) + V((0, 0, 0)), (k, 0.4, -0.4), (0, 1, 0.3), None) for s, k in SIDES}
    kid["grip"] = {"L": "open", "R": "open"}
    gp = V((0.12 * C.BIG, 17.4 + 0.35 * C.BIG, 2.15))
    guard = dict(root=gp, yaw=0, lean=18, head=(14, 0, 8 * push), look=(0, -0.6), brow=(-0.3 + 1.3 * push, 0.9 - 1.6 * push), mouth={"eek": 1 - push, "wow": push}, wide=push, lid=0.12)
    guard["hands"] = {"R": (gp + V((-0.35, -0.42, 1.0)), (-1, 0.3, 0), None, None), "L": (gp + V((0.30, -0.50, 1.25 - 0.1 * push)), (1, 0.3, 0), (0, 1, -0.3), None)}
    guard["grip"] = {"L": "point"}
    cam = K.mix(V((-2.95, 9.55, 1.35)), V((-2.45, 9.95, 1.15)), ss(t, 0.7, 1.7))
    swell = 0.31 * push * (1 + 0.10 * math.sin(t * 26) * more)
    return dict(cam=(cam, K.mix(V((0.10, 13.9, 1.75)), V((0.05, 13.3, 1.50)), ss(t, 0.5, 1.4)), 30, 3.6, mz + V((0.1, -0.4, 0.1))), kid=kid, guard=guard, sack=(sk + V((0, 0, -0.14)) * 1.0, (K.mix(0, -1.15, jump), 0, 0), q) if push < 0.995 else None,
                tanks=[dict(at=BT, scale=C.BIG, pitch=pt, bulge=(swell, 1.95 - 0.55 * more), lid=70, rock=1.5 * more * math.sin(t * 40)), None, None], head=1.0, lights=dict(fill=60, char=9), _m=now)  # fmt: skip


def s8(t, d):  # pum
    r0 = V((-1.02, 11.5, 0))
    u = t - PUM
    duck = ss(t, 0.05, 0.28) * (1 - ss(t, 1.0, 1.3))
    joy = ss(t, 1.15, 1.4)
    kid = squat(r0, 22, 0.02 + 0.20 * duck, 4 + 22 * duck)
    hop = 0.10 * abs(math.sin((t - 1.2) * 8)) * joy
    kid["root"] = r0 + V((0, 0, hop))
    kid["feet"] = {s: (V(f[0]) + V((0, 0, hop)), f[1]) for s, f in kid["feet"].items()}
    kid.update(knees=0.2, head=(8 * duck, -14 * joy, 0), lid=1.0 * duck if duck > 0.3 else 0.12, mouth={"eek": 1 - joy, "laugh": joy}, brow=(0.9, -0.5 + 0.5 * joy), squint=0.3 * joy)
    ear = {s: rel(r0, 22, k * 0.245, 0.02 + 0.12 * duck, 1.00 - 0.22 * duck) for s, k in SIDES}
    cheer = {s: rel(kid["root"], 22, k * 0.26, 0.10, 1.12) for s, k in SIDES}
    kid["hands"] = {s: (K.mix(ear[s], cheer[s], joy), (k, 0.1, -0.3), (-k * 0.4, 0, 0.8), None) for s, k in SIDES}
    kid["grip"] = {"L": "open", "R": "open"}
    gp = V((0.12 * C.BIG, 17.4 + 0.35 * C.BIG, 2.15))
    who = "white" if u > 0.10 else "guard"
    g = dict(root=gp, yaw=-6, lean=6, head=(0, 12 * math.sin(max(0, u - 1.1) * 9) * (u > 1.1), 0), look=(0, 0), lid=0.0 if u < 0.1 else 1.0 if u < 0.95 else 0.03 + blink(u, (1.2, 1.35, 1.9)), wide=1, brow=(1, 0), mouth={"eek": 1} if u < 0.1 else {"o": 0.9})
    g["hands"] = {s: (gp + V((k * 0.42, -0.35, 0.98)), (k, 0.3, 0), None, None) for s, k in SIDES}
    rec = math.exp(-max(0, u) * 5) * (u > 0)
    tk = dict(at=BT + V((0, 0.35 * rec, 0)), scale=C.BIG, pitch=24 - 26 * ss(u, 0, 0.25) + 14 * ss(u, 1.0, 1.7), bulge=((0.31, 1.40 + 0.75 * ss(t, 0.0, PUM)) if u < 0 else (0.0, 0)), rock=-7 * rec + 2 * math.sin(t * 38) * (u < 0), lid=70)
    cam = K.mix(V((-1.30, 8.35, 1.02)), V((-1.15, 7.95, 1.08)), ss(t, 0.3, 1.0)) + shake(t, PUM, 0.07)
    return {who: g, **dict(cam=(cam, V((-0.42 + 0.35 * ss(t, 1.5, 2.2), 14.2, 1.95)), 25 + 9 * ss(t, 1.5, 2.2), 3.8, r0 + V((0, 0.8 + 3 * ss(t, 1.5, 2.2), 0.9))), kid=kid, tanks=[tk, None, None], pum=(u, muzzle(12)), head=0.6, lights=dict(fill=60, char=8, pum=2600 * math.exp(-9 * max(0, u)) * (u > 0)))}


def s9(t, d):  # the bell; the town wakes; the tanks leave... and the bread shakes in your hands
    late = ss(t, 0.35, 1.3)
    if t < CUTS_IN[14][0]:
        sw = math.sin(t * 6.2)
        rp = C.TOWER + V((0.30 * sw, -1.35, 12.75 + 0.16 * math.cos(t * 6.2)))
        rk = rp + V((0.0, 0, -2.35))
        kid = dict(root=rk, yaw=-8 + 10 * sw, roll=-14 * sw, lean=-4, head=(-6, 0, 8 * sw), mouth="laugh", brow=(0.9, 0), lid=0.25, squint=0.4, feet={s: (rk + V((k * 0.12 - 0.20 * sw, 0.10, 0.14 + 0.06 * k)), 40) for s, k in SIDES})
        kid["hands"] = {"L": (rp + V((0, 0, -1.10)), (0.6, 0.2, -0.4), (0, 0.1, 1), None), "R": (rp + V((0, 0, -1.24)), (-0.6, 0.2, -0.4), (0, 0.1, 1), None)}
        kid["grip"] = {"L": "grip", "R": "grip"}
        cam = C.TOWER + K.mix(V((0.75, -6.1, 11.45)), V((0.55, -5.6, 11.40)), ss(t, 0, 1.5))
        return dict(cam=(cam, C.TOWER + V((0.12, -0.8, 12.35)), 34, 3.6, rk + V((0, 0, 0.9))), kid=kid, bell=34 * math.sin(t * 6.2 + 0.5), rope=(rp + V((0, 0, 0.45)), 0.10 * sw), late=late, beams=None, lights=dict(fill=40, char=8, bell=70))
    u = t - CUTS_IN[14][0]
    p0 = P0
    q = ss(t, CHEW, CHEW + 0.12)
    eat = ss(u, 1.55, 1.85)
    kt = 0.03 * abs(math.sin(u * 9)) * (1 - eat)
    sh = 0.010 * math.sin(t * 70) * q
    kid = dict(root=p0 + V((0, 0, kt + abs(sh))), yaw=10, head=(-6 * (1 - eat) - 2 * eat, 0, 5), look=(0, 0.3 * (1 - eat)), lid=K.mix(K.mix(0.15, 0.45, eat), 0.05, q), squint=0.3 * (1 - q), brow=(0.7, -0.3 * q), mouth={"laugh": 1 - eat, "wow": 0.0, "smile": eat}, wide=0.6 * q)
    kid["feet"] = {s: (p0 + V((k * 0.085, 0, kt)), 0) for s, k in SIDES}
    lf = K.mix(p0 + V((0.02, -0.08, 1.33 + kt)), rel(p0, 10, 0.02, 0.27, 0.86 + abs(sh)), eat)
    if 0.0 < eat and t < CHEW:
        lf.z += 0.05 * eat
        kid["mouth"] = {"wow": 0.8 * math.sin(math.pi * eat) if eat < 1 else 0.5 * abs(math.sin(u * 11)), "smile": 0.5}
    kid["hands"] = {s: (lf + V((k * 0.15, 0.02, -0.03)), (k, 0.3, -0.5), (-k * 0.6, -0.4, 0.4), None) for s, k in SIDES}
    kid["grip"] = {"L": "grip", "R": "grip"}
    wv = math.sin(u * 14)
    b0, n0 = V((-1.42, 3.5, 0)), V((1.40, 3.9, 0))
    pn = [b0 + V((0.30, -0.28, 1.45 + 0.13 * wv)), n0 + V((-0.30, -0.28, 1.45 - 0.13 * wv))]
    lv = 1 - ss(u, 2.35, 2.9)
    folk = {}
    for nm, r0, k, pp in (("baker", b0, 1, pn[0]), ("neigh", n0, -1, pn[1])):
        h = 0.06 * abs(wv) * lv
        folk[nm] = dict(root=r0 + V((0, 0, h)), yaw=k * 14, head=(-6, -k * 10, 5 * wv), mouth={"laugh": 1}, lid=0.35, squint=0.4, brow=(0.9, 0), lean=-3)
        a, c = ("L", "R") if k > 0 else ("R", "L")
        folk[nm]["hands"] = {a: (pp + V((k * 0.0, 0, 0)), (k, 0.2, -0.5), (0, 0.3, 1), None), c: (pp + V((-k * 0.42, 0.02, 0.10 - 0.16 * wv)), (-k, 0.2, -0.5), (k * 0.4, 0.2, 0.8), None)}
        folk[nm]["grip"] = {a: "grip", c: "grip"}
    y = 12.0 + 3.0 * u + 1.2 * u * u
    tk = [dict(at=(0.15, y, 0), rock=1.6 * math.sin(t * 27), pitch=14, tur=10 * math.sin(t * 5)), dict(at=(-1.9, y + 5.5, 0), rock=math.sin(t * 24), pitch=12), dict(at=(1.9, y + 7.0, 0), rock=math.sin(t * 22), pitch=12)]
    white = dict(root=V((0.15 + 0.12, y + 0.35, 1.25)), yaw=0, head=(4, 14 * math.sin(t * 8), 0), mouth={"worry": 1}, brow=(0.8, -0.8), lid=0.1)
    white["hands"] = {s: (white["root"] + V((k * 0.30, -0.10, 1.75)), (k, 0.2, -0.3), (0, 0, 1), None) for s, k in SIDES}
    white["grip"] = {"L": "open", "R": "open"}
    if u > 2.1:
        tk, white = None, None
    cam = K.mix(V((0.42, -2.15, 0.80)), V((0.42, -1.75, 0.62)), ss(u, 0, 2.2)) + V((math.sin(t * 61), 0, math.cos(t * 77))) * 0.010 * q
    return dict(folk, cam=(cam, V((0.02, 6.0, 1.75)), 32, 3.4, p0 + V((0, 0.2, 1))), kid=kid, white=white, loaf=(lf, (0, 0, 0.1)), pans=[(pn[0], (1.2, 0, 0.4)), (pn[1], (1.2, 0, 2.7))], tanks=tk, late=1.0, flour=u, crowd=u, quake=q, crates=False, head=0.7, lights=dict(fill=55, char=9))  # fmt: skip


FN = (s0, siren, s1, s2, s3, bombs, wire, s4, dive, parade, s5, s6, s7, s8, s9)
STATE = {}
P0 = V((-0.40, 1.75, 0))  # where he eats his bread, at the start and at the end


def animate(r, who, cam, only=None):
    """Bakes people, camera, lamps and big props; keeps for each frame what before() moves by hand."""
    B = K.Bake()
    cuts = [a + n for a, n in SHOTS]
    for i, cc in CUTS_IN.items():
        cuts += [SHOTS[i][0] + math.ceil(c * FPS - 1e-6) for c in cc]
    away = dict(root=FAR)
    dn = V((0, 0, -1))
    zz = (0, 0, 0)
    cr0 = [V(c[1]) for c in r["crates"]]
    for i, (a, n) in enumerate(SHOTS):
        if only is not None and i not in only:
            continue
        for k in range(n):
            f, t = a + k + 1, k / FPS
            s = FN[i](t, n / FPS)
            for nm, p in who.items():
                p.pose(B, f, s.get(nm) or away)
                if nm == "kid":
                    kh = V(p.headpos)
            loc, tgt, lens, fst, foc = s["cam"]
            loc, foc = V(loc), V(foc)
            ST.aim(B, cam, f, loc, tgt, lens, fst * 0.60, foc, 0.007)
            # tanks: body here, wheels and tracks in before()
            tks = s.get("tanks") or [None] * 3
            for tk, q in zip(r["tanks"], tks, strict=True):
                q = q or dict(at=FAR)
                sc = q.get("scale", 1.0)
                B.put(tk["root"], "location", f, q["at"])
                B.put(tk["root"], "rotation_euler", f, (0, 0, math.radians(q.get("yaw", 0))))
                B.put(tk["root"], "scale", f, (sc, sc, sc))
                B.put(tk["body"], "rotation_euler", f, (math.radians(0.35 * q.get("rock", 0)), 0, 0))
                B.put(tk["tur"], "rotation_euler", f, (0, 0, math.radians(q.get("tur", 0))))
                B.put(tk["gun"], "rotation_euler", f, (math.radians(q.get("pitch", 0)), 0, 0))
                B.put(tk["lid"], "rotation_euler", f, (math.radians(-q.get("lid", 0)), 0, 0))
                bs, by = q.get("bulge", (0, 0))
                bs = max(1e-3, bs)
                B.put(tk["bulge"], "scale", f, (bs, bs * 1.15, bs))
                B.put(tk["bulge"], "location", f, (0, -by, 0))
            # what is carried
            lf, lr = s.get("loaf", (FAR, zz))
            B.put(r["loaf"], "location", f, lf)
            B.put(r["loaf"], "rotation_euler", f, lr)
            sk = s.get("sack") or (FAR, zz)
            z = s.get("sacks", 1.0) if len(sk) < 3 else sk[2]
            B.put(r["sack"], "location", f, sk[0])
            B.put(r["sack"], "rotation_euler", f, sk[1])
            B.put(r["sack"], "scale", f, (z, z, z))
            for o, (pl, pr) in zip(r["pans"], s.get("pans", [(FAR, zz)] * 2), strict=True):
                B.put(o, "location", f, pl)
                B.put(o, "rotation_euler", f, pr)
            dv = s.get("dove")
            B.put(r["dove"], "location", f, kh + V((0, 0.02, 0.272 + dv[2])) if dv else FAR)
            B.put(r["dove"], "rotation_euler", f, (0, 0, math.radians(dv[1] if dv else 0)))
            bl, bt, bp = s.get("barrel", (FAR, 0, 0))
            B.put(r["barrel"], "location", f, bl)
            B.put(r["barrel"], "rotation_euler", f, (0, math.radians(bt), 0))
            for o, kk in zip(r["peep"], (-1, 1), strict=True):
                B.put(o, "location", f, (kk * 0.055 + 0.022 * bp, -0.362, 0.60))
                e = 0.004 if i == 10 and blink(t, (0.4, 1.25, 2.0)) > 0.4 else 0.032
                B.put(o, "scale", f, (0.028, 0.012, e if i == 10 else 1e-4))
            ll, la = s.get("blid", (V(zz), 0))
            B.put(r["blid"], "location", f, V((0, 0, 0.90)) + ll)
            B.put(r["blid"], "rotation_euler", f, (0.2 * la, la, 0))
            tp, td, te = s.get("torch", (FAR, V((0, 0, 1)), 0))
            B.put(r["torch"], "location", f, tp)
            B.put(r["torch"], "rotation_quaternion", f, V((0, 0, 1)).rotation_difference(V(td)))
            B.put(r["torchs"].data, "energy", f, te * 4)
            # bell
            B.put(r["bell"], "rotation_euler", f, (0, math.radians(s.get("bell", 0)), 0))
            rl, ra = s.get("rope", (FAR, 0))
            B.put(r["rope"], "location", f, rl)
            B.put(r["rope"], "rotation_euler", f, (0, ra, 0))
            # lights
            L = s.get("lights", {})
            v = (V(tgt) - loc).normalized()
            fl = loc - v * 0.4 + V((v.y, -v.x, 0)) * -1.5 + V((0, 0, 1.5))
            B.put(r["fill"], "location", f, fl)
            B.put(r["fill"], "rotation_euler", f, (foc - fl).to_track_quat("-Z", "Y").to_euler())
            B.put(r["fill"].data, "energy", f, L.get("fill", 40) * 1.6)
            c = (loc - foc).normalized()
            B.put(r["charL"], "location", f, foc + c * 0.80 + V((-c.y, c.x, 0)) * -0.45 + V((0, 0, 0.45)))
            B.put(r["charL"].data, "energy", f, L.get("char", 6))
            B.put(r["bellL"].data, "energy", f, L.get("bell", 0))
            pu = s.get("pum")
            B.put(r["pumL"], "location", f, pu[1] + V((0, -0.6, 0.3)) if pu else FAR)
            B.put(r["pumL"].data, "energy", f, L.get("pum", 0))
            B.put(r["latem"].node_tree, 'nodes["Emission"].inputs[1].default_value', f, 5.5 * s.get("late", 0))
            # headlights of the first tank
            q, hd = tks[0], s.get("head", 0)
            for j, (sp, bm) in enumerate(zip(r["hspots"], r["hbeams"], strict=True)):
                if q and hd > 0.1:
                    sc = q.get("scale", 1.0)
                    pp = V(q["at"]) + V(((j * 2 - 1) * 0.78, -2.20, 1.32)) * sc
                    di = V(((j * 2 - 1) * 0.05, -1, -0.10)).normalized()
                    B.put(sp, "location", f, pp)
                    B.put(bm, "location", f, pp)
                    B.put(sp, "rotation_quaternion", f, dn.rotation_difference(di))
                    B.put(bm, "rotation_quaternion", f, dn.rotation_difference(di))
                    B.put(sp.data, "energy", f, 1500 * hd)
                else:
                    B.put(sp, "location", f, FAR)
                    B.put(bm, "location", f, FAR)
                    B.put(sp.data, "energy", f, 0)
            q = q or dict(at=FAR)
            B.put(r["tankL"], "location", f, V(q["at"]) + V((-1.9, -4.6, 3.6)) * q.get("scale", 1.0))
            B.put(r["tankL"].data, "energy", f, 260 if tks[0] else 0)
            # searchlights over the town
            w = f / FPS
            sr = s.get("search")
            for j, bm in enumerate(r["beams"]):
                if j == 0 and sr:
                    o0, di = sr[0], (V(sr[1]) - V(sr[0])).normalized()
                else:
                    o0 = V(((-9, 12, -3)[j], (30, 24, 44)[j], 4))
                    di = V((0.42 * math.sin(w * 0.8 + j * 2.1), -0.10, 1)).normalized()
                B.put(bm, "location", f, o0)
                B.put(bm, "rotation_quaternion", f, dn.rotation_difference(di))
            B.put(r["search"], "location", f, sr[0] if sr else FAR)
            B.put(r["search"], "rotation_quaternion", f, dn.rotation_difference((V(sr[1]) - V(sr[0])).normalized() if sr else dn))
            B.put(r["search"].data, "energy", f, sr[2] * 2.2 if sr else 0)
            # planes, parachutes, bombs, wire, helmet
            pls = s.get("planes")
            if pls is None and i not in (3, 13):  # somewhere over the town, always
                x = -26 + (w * 7.5) % 52
                pls = [((x, 52, 21), (0, 0.05, 1.45), 1.5), ((x - 5, 57, 23), (0, 0.05, 1.45), 1.5), ((x - 7, 50, 24), (0, 0.05, 1.45), 1.5)]
            pls = list(pls or [])
            for j, (o, prs) in enumerate(r["planes"]):
                at, ro, sc = pls[j] if j < len(pls) else (FAR, zz, 1.0)
                B.put(o, "location", f, at)
                B.put(o, "rotation_euler", f, ro)
                B.put(o, "scale", f, (sc, sc, sc))
                for q in prs:
                    B.put(q, "rotation_euler", f, (0, 1.35 * f, 0))
            pa = s.get("paras") or []
            for j, o in enumerate(r["paras"]):
                at, ro, sc = pa[j] if j < len(pa) else (FAR, zz, 1.0)
                B.put(o, "location", f, at)
                B.put(o, "rotation_euler", f, ro)
                B.put(o, "scale", f, (sc, sc, sc))
            B.put(r["paraL"], "location", f, s.get("paraP", (0.4, 6.0, 1.8)) if L.get("para") else FAR)
            B.put(r["paraL"].data, "energy", f, L.get("para", 0))
            B.put(r["wire"], "location", f, s.get("wire", FAR))
            cw = s.get("crowd")
            for j, o in enumerate(r["crowd"]):
                x0, y0 = ((-1.05, 8.5), (1.30, 8.4), (-2.70, 7.6), (-0.95, 6.3), (2.75, 7.0), (1.15, 6.6), (2.15, 8.6))[j]
                up = 0.16 * abs(math.sin((cw or 0) * (7.5 + 0.4 * j) + j))
                B.put(o, "location", f, V((x0, y0, up)) if cw is not None else FAR)
                B.put(o, "rotation_euler", f, (0, 0.09 * math.sin((cw or 0) * 7 + j), 0.12 * x0 / 2))
            hm = s.get("khelm")
            B.put(r["khelm"], "location", f, kh + V((0, 0.0, hm[0])) if hm else FAR)
            B.put(r["khelm"], "rotation_quaternion", f, K.Euler((-0.10, hm[1] if hm else 0, 0)).to_quaternion())
            bb = s.get("booms", ())
            for q, bm in enumerate(r["boom"]):
                u = t - bb[q][0] if q < len(bb) else -1
                bp = V(bb[q][1]) if q < len(bb) else FAR
                on = u >= 0
                g = 1 - math.exp(-7 * max(0, u))
                fade = 1 - ss(u, 0.85, 1.9)
                for o, dr, sz in bm["puffs"]:
                    B.put(o, "location", f, bp + dr * (0.25 + 1.3 * g) + V((0, 0, 0.55 * u)) if on and fade > 0.02 else FAR)
                    z = max(1e-3, 1.15 * sz * (0.35 + 0.95 * g) * fade)
                    B.put(o, "scale", f, (z, z, z))
                for j, (o, vv) in enumerate(bm["clods"]):
                    pz = bp + V((vv.x * u, vv.y * u, vv.z * u - 4.9 * u * u)) if on else FAR
                    B.put(o, "location", f, pz if pz.z > -0.5 else FAR)
                    B.put(o, "rotation_euler", f, (u * 9 + j, u * 7, j))
                cz = max(1e-3, 0.8 * math.sin(math.pi * K.clamp(u / 0.26))) if on else 1e-3
                B.put(bm["core"], "location", f, bp + V((0, 0, 0.35)) if on and u < 0.26 else FAR)
                B.put(bm["core"], "scale", f, (cz, cz, cz))
                B.put(bm["light"], "location", f, bp + V((0, -0.8, 1.3)) if on else FAR)
                B.put(bm["light"].data, "energy", f, 3200 * math.exp(-7 * u) if on else 0)
            # crates
            u = s.get("crash", -1)
            for (o, _p, vv), p0 in zip(r["crates"], cr0, strict=True):
                if i != 0:
                    B.put(o, "location", f, FAR)
                elif u <= 0:
                    B.put(o, "location", f, p0)
                    B.put(o, "rotation_euler", f, zz)
                else:
                    h = max(0.25, p0.z + vv.z * u - 4.9 * u * u)
                    B.put(o, "location", f, (p0.x + vv.x * u, p0.y + vv.y * u, h))
                    B.put(o, "rotation_euler", f, (vv.y * u, vv.x * u * 1.3, vv.x * u))
            STATE[f] = dict(i=i, t=t, tanks=tks, quake=s.get("quake", 0), pum=pu, flour=s.get("flour"))
    B.write(cuts)


def before(r):
    """Tracks, wheels, pebbles and flour: too many to bake."""
    E = K.Euler

    def go(f):
        s = STATE[f]
        i, t = s["i"], s["t"]
        for tk, q in zip(r["tanks"], s["tanks"], strict=True):
            if not q or V(q["at"]).z < -10:
                continue
            ph = -V(q["at"]).y / q.get("scale", 1.0)
            for o, k, j in tk["links"]:
                y, z, a = C.track_at(ph + j * C.TRACK_P / C.TRACK_S)
                o.location, o.rotation_euler = (k * 1.10, y, z), (a, 0, 0)
            for o, k, rr in tk["wheels"]:
                o.rotation_euler = E((0, k * math.pi / 2, -k * ph / rr), "ZYX")
        for o, x, y, a in r["pebbles"]:
            if s["quake"] > 0:
                h = 0.10 * s["quake"] * abs(math.sin(t * (13 + a) + a * 3))
                o.location, o.rotation_euler = (x + 0.02 * math.sin(t * 40 + a), y, 0.02 + h), (a + h * 20, h * 15, a)
            else:
                o.location = (x, y, 0.02) if i in (0, 14) else FAR
        u = s["pum"][0] if s["pum"] else -1
        for j, c in enumerate(r["clouds"]):
            if u <= 0:
                c.location = FAR
                continue
            g = 1 - math.exp(-6 * u)
            fade = 1 - ss(u, 0.75 + 0.1 * j, 1.75 + 0.1 * j)
            m0, gp = s["pum"][1], BT + V((0.15, 0.4, 4.0))
            if j < 3:
                p, z = m0 + V(((-0.9, 0.9, 0.0)[j] * g, (-1.4, -1.0, -0.3)[j] * g, (0.5, 0.9, 1.4)[j] * g + 0.35 * u)), (1.0, 0.9, 1.15)[j]
            else:
                p, z = gp + V(((-0.8, 0.9)[j - 3] * g, 0.4, 0.7 * g + 0.4 * u)), (0.95, 0.85)[j - 3]
            z *= (0.25 + 0.95 * g) * max(0.001, fade)
            c.location, c.scale, c.rotation_euler = p if fade > 0.01 else FAR, (z, z, z), (0.3 * u + j, 0.2 * j, 0.5 * u + j * 2)
        for o, a, b, c, v in r["flakes"]:
            if u > 0:
                lag = u - 0.10 - 0.5 * a
                if lag < 0:
                    o.location = FAR
                    continue
                z = 4.6 + 1.6 * b - v * 2.2 * lag
                o.location = (-3.2 + 6.0 * c + 0.12 * math.sin(3 * lag + a * 9), 9.2 + 7.0 * ((a * 7.3) % 1), z)
            elif s["flour"] is not None:
                z = (3.6 * b - v * 1.5 * s["flour"]) % 3.6
                o.location = (-3.2 + 6.4 * c + 0.10 * math.sin(3 * t + a * 9), 1.0 + 9.0 * a, z) if a * 2.6 > s["flour"] * 0.7 else FAR
            else:
                o.location = FAR

    return go

