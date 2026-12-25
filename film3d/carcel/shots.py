"""The ten beats of "100 días en la cárcel": who does what, the camera and the lamps, frame by frame."""

from __future__ import annotations

import json
import math
from pathlib import Path

from film3d.bunker.shots import rel, shake, sit, squat
from film3d.carcel import cell as R
from film3d.escondite.shots import blink, talk, walk
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import studio as ST

V, ss, wob, FAR, T, U, G = K.V, K.ss, K.wob, R.FAR, R.T, R.U, R.G
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.34, 0.46, 0.52, 0.62, 0.55, 0.60, 0.72, 0.62, 0.66, 0.72]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {3: (1.22,), 5: (1.78,)}
SIDES = (("L", 1), ("R", -1))
UP = V((0, 0, 1))
H0 = V((0.56, R.BACK, 1.12))  # the finger hole
CLANG, SNAPT, BURST = 0.36, 0.95, 0.20


def loc3(yaw, d):
    """A direction in the person's own axes (x left, -y front) -> world."""
    a = math.radians(yaw)
    x, y, z = d
    return V((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z))


def fist(wr, yaw, d, q=0.075):
    return V(wr) + loc3(yaw, V(d).normalized()) * q


def held(wr, yaw, d, axis, face, back=0.03):
    """A tool in a closed hand: its handle's end `back` metres behind the fist, along `axis`."""
    ax = V(axis).normalized()
    return fist(wr, yaw, d) - ax * back, ax, V(face)


def both(a, b, x):
    return tuple(K.mix(V(p), V(q), x) for p, q in zip(a, b, strict=True))


def s0(t, d):  # CLANG: the door shuts on you... and all you have is a spoon
    dx = 1.12 * (1 - K.clamp((t + 0.10) / (CLANG + 0.10)) ** 1.8)
    bang = shake(t, CLANG, 0.05)
    sp = ss(t, 1.12, 1.62)
    root = V((0.0, -0.56 - 0.10 * ss(t, 0.2, 0.42), 0))
    j = 0.012 * math.sin(t * 60) * math.exp(-max(0, t - CLANG) * 6) * (t > CLANG)
    you = dict(root=root + V((j, 0, 0)), yaw=0, lean=11 - 3 * sp, crouch=0.03, head=(K.mix(-4, 6, ss(t, 0.9, 1.2)) - 8 * sp, 6 * sp, 7 * ss(t, 0.55, 0.95) - 12 * sp), wide=1 - ss(t, 0.6, 0.9), lid=0.05 + 0.30 * ss(t, 0.6, 0.95) * (1 - sp) + blink(t, (0.98,)),
               look=(K.mix(0, -0.55, sp), -0.1 - 0.3 * ss(t, 0.7, 1.0) * (1 - sp)), brow=(0.9 - 0.6 * ss(t, 0.6, 0.9) + 0.5 * sp, -0.8 + 0.7 * sp), mouth={"wow": 1 - ss(t, 0.5, 0.8), "worry": ss(t, 0.5, 0.8) * (1 - sp), "smirk": sp})  # fmt: skip
    wl = V((0.30, -1.045, 1.20))
    w0, w1, w2 = V((-0.26, -1.045, 1.20)), V((-0.33, -0.86, 0.92)), V((-0.205, -1.27, 1.27))
    wr = K.mix(w0, w1, ss(t, 0.80, 1.12)) if t < 1.12 else K.mix(w1, w2, sp)
    dr = (0, -0.35, 1)
    you["hands"] = {"L": (wl, (0.9, 0.3, -0.5), (0, -0.5, 1), None), "R": (wr, (-0.8, 0.4, -0.6), dr if t > 1.0 else (0, -0.5, 1), None)}
    you["grip"] = {"L": "grip", "R": "grip"}
    tw = 0.5 * math.sin((t - 1.6) * 5) * math.exp(-max(0, t - 1.6) * 1.2)
    spoon = held(wr, 0, dr, (0.12 + 0.12 * tw, -0.10, 1), (0.1 + tw, -1, 0.2), 0.05) if t > 1.0 else None
    go = ss(t, 0.55, 1.25)
    gr = V((0.60 + dx * 0.55 + 1.3 * go, -1.62 - 0.10 * go, 0))
    guard = walk(dict(), gr, K.mix(205, 92, ss(t, 0.45, 0.8)), 1.3 * go, 0.5, 0.1, 0.4, 0.03, legx=0.1) if t > 0.5 else dict(root=gr, yaw=205)
    guard.update(lean=8 * (t < 0.5), head=(0, -20 * (1 - go), 0), mouth="laugh", lid=0.3, squint=0.4, brow=(0.5, 0.7))
    if t < 0.6:
        guard["hands"] = {"L": (V((0.62 + dx - 0.05, -1.24, 1.16)), (0.7, 0.6, -0.5), (0, -1, 0.4), None)}
        guard["grip"] = {"L": "grip"}
    cam = K.mix(V((0.10, -3.15, 1.40)), V((-0.02, -2.72, 1.40)), ss(t, 0, d)) + bang
    foc = K.mix(V((0, -0.85, 1.45)), V((-0.2, -1.35, 1.4)), sp)
    return dict(cam=(cam, V((-0.01, -0.8, 1.29)) + bang * 0.5, 31, 3.0, foc), you=you, guard=guard, door=dx, spoon=spoon, glint=(1.62, 0.32), days=0, matt=0.16, lights=dict(hall=95, sun=280, beam=0.8, fill=20, cool=12, char=9, sky=1.6))  # fmt: skip


def dig(t, f=5.2, a=0.045):
    """A scraping hand: the offset along the wall and how hard it presses."""
    p = 2 * math.pi * f * t / 2
    return V((a * math.sin(p), -0.012 * abs(math.cos(p)), 0.7 * a * math.sin(p + 0.6)))


def s1(t, d):  # day one: behind the beach there is a wall, and the wall is soft
    yaw = -118
    root = V((1.02, 2.62, 0))
    li = ss(t, 0.38, 0.86)
    gt = ss(t, 1.05, 1.32)
    you = squat(root, yaw, 0.40, 15)
    peek = K.clamp(1 - ss(t, 0.75, 1.0))
    q = dig(t) if t > 1.32 else V((0, 0, 0))
    you.update(head=(4 + 3 * gt, K.mix(66 * peek, 12, gt), 5), look=(0.5 * peek, 0.0 - 0.2 * gt), lid=0.10 + 0.25 * gt + blink(t, (0.55,)), wide=0.4 * peek, brow=(0.7 * peek + 0.2 * gt, -0.5 * peek + 0.7 * gt), mouth={"worry": peek, "smirk": 1 - peek})
    edge = V((0.90, 3.07, 0.44 + 0.90 * li))
    tip = H0 + V((0.02, -0.02, -0.02)) + q
    ax = V((-0.50, 0.80, 0.25)).normalized()
    f0 = tip - ax * 0.19
    dl = (0.15, -1, 0.1)
    wl = f0 - loc3(yaw, V(dl).normalized()) * 0.075
    wl = K.mix(rel(root, yaw, 0.26, 0.30, 0.86), wl, gt)
    you["hands"] = {"R": (edge + V((0.05, -0.13, -0.06)), (-0.6, 0.5, -0.4), (-0.1, -1, 0.5), None), "L": (wl, (0.8, 0.5, -0.5), dl, None)}
    you["grip"] = {"R": "open", "L": "grip"}
    spoon = held(wl, yaw, dl, K.mix(V((-0.2, 0.2, 1)), ax, gt), (0.4, -0.2, 1), 0.02)
    cam = K.mix(V((-0.72, 0.72, 1.36)), V((-0.42, 1.12, 1.24)), ss(t, 0, d))
    return dict(cam=(cam, K.mix(V((0.62, 2.9, 1.08)), V((0.72, 2.9, 1.10)), ss(t, 0, d)), 27, 2.8, K.mix(V((0.9, 2.5, 1.25)), H0, ss(t, 1.2, 1.7))), you=you, spoon=spoon, lift=li, stage=0, days=1, matt=0.16, roll=0, rub=0,
                crumbs=dict(at=H0 + V((0, -0.03, -0.02)), on=(1.34, 9), v=V((0, -0.45, 0.4)), floor=0.0), dust=(H0 + V((0, -0.08, -0.05)), 0.17, 0.32 * gt), candle=(V((-0.02, 2.72, 0)), 1.0), lights=dict(sun=70, suncol="moon", beam=0.25, cool=60, fill=36, char=20, sky=0.25))  # fmt: skip


def s2(t, d):  # ten days later: a hole! ... for one finger
    yaw = -132
    root = V((0.98, 2.70, 0))
    go = ss(t, 0.85, 1.12)
    wig = 0.5 + 0.5 * math.sin(t * 17)
    pr = ss(t, 1.55, 1.85)
    you = squat(root, yaw, 0.36 - 0.02 * pr, 14)
    you.update(head=(2 - 4 * pr, 8 + 44 * pr, 4 + 6 * pr), look=(-0.2 + 0.4 * pr, -0.1), lid=0.30 - 0.12 * pr + blink(t, (0.45, 2.2)), squint=0.45 * pr, brow=(0.2 + 0.7 * pr, 0.4 * (1 - pr)), mouth={"smirk": 1 - pr, "grin": pr})
    dr = loc_dir = V((-0.02, 1.0, 0.02))
    wt = H0 + V((-0.005, -0.172 + 0.030 * wig, -0.005))
    w = K.mix(H0 + V((0.16, -0.36, 0.02)), wt, go)
    a = math.radians(-yaw)
    ld = V((loc_dir.x * math.cos(a) - loc_dir.y * math.sin(a), loc_dir.x * math.sin(a) + loc_dir.y * math.cos(a), loc_dir.z))
    _ = dr
    you["hands"] = {"R": (w, (-0.5, 0.6, -0.8), tuple(ld), None), "L": (rel(root, yaw, 0.24, 0.26, 0.64), (0.8, 0.4, -0.5), None, None)}
    you["grip"] = {"R": "point", "L": "grip"}
    sp = held(rel(root, yaw, 0.24, 0.26, 0.64), yaw, (0.15, -0.8, -0.5), (0.1, 0.2, 1), (0, -1, 0), 0.04)
    ld2 = K.clamp((t - 0.05) / 0.55)
    fl = ld2 < 1
    b = dict(on="you", off=K.mix(V((-0.9, 0.5, 0.75)), V((0, 0, 0)), ss(ld2, 0, 1)), yaw=K.mix(60, -30, ss(t, 0.3, 0.7)), wings=1.0 if fl else 0, flap=40 * math.sin(t * 38), pitch=-18 * fl, squash=0.14 * math.exp(-max(0, t - 0.6) * 10) * math.cos((t - 0.6) * 30) * (t > 0.6),
             lid=K.mix(0.2, 0.58, ss(t, 1.5, 1.7)), head=(26 * (1 - pr) * (t > 0.6), K.mix(-34, 8, pr) if t > 0.6 else 0, K.mix(16, 0, pr) if t > 0.6 else 0), look=(0, -0.2 * (1 - pr)))  # fmt: skip
    cam = K.mix(V((-0.66, 1.88, 1.38)), V((-0.52, 2.04, 1.34)), ss(t, 0, d))
    return dict(cam=(cam, V((0.78, 2.92, 1.32)), 32, 2.6, K.mix(H0 + V((0, -0.1, 0)), V((0.95, 2.55, 1.4)), pr)), you=you, spoon=sp, bird=b, stage=1, days=10, lift=None, roll=1, rub=0, matt=0.20, dust=(H0 + V((0, -0.05, 0)), 0.05, 0.6 * bump(t, 1.1, 0.4)),
                lights=dict(sun=520, beam=0.5, cool=30, fill=150, char=13, sky=1.4))  # fmt: skip


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


def s3(t, d):  # the guard! ... and the best plug in the world
    c = CUTS_IN[3][0]
    base = dict(stage=2, days=20, lift=None, roll=1, rub=1, matt=0.24)
    if t < c:  # seen from inside the hole
        root = V((0.84, 2.36, 0))
        h = ss(t, 0.28, 0.45)
        tn = ss(t, 0.40, 0.62) * (1 - ss(t, 0.92, 1.1))
        you = squat(root, 180, 0.40, 12)
        w1 = V((0.94, 2.80, 1.02)) + dig(t) * (1 - h)
        you.update(head=(2 - 4 * h, 78 * tn, 4), look=(0.7 * tn, 0), lid=0.28 * (1 - h) + 0.02, wide=h, brow=(1.0 * h, -0.7 * h), mouth={"smirk": 1 - h, "eek": h}, shrug=0.05 * h)
        dl = (0.0, -1, 0.35)
        you["hands"] = {"R": (w1, (-0.8, 0.4, -0.6), dl, None), "L": (V((0.56, 2.74, 0.84)), (0.8, 0.4, -0.6), (0, -1, 0.3), None)}
        you["grip"] = {"R": "grip", "L": "open"}
        gx = K.mix(-2.6, -0.42, K.clamp(t / 1.15))
        guard = walk(dict(), V((gx, -1.75, 0)), 118, 2.18 * K.clamp(t / 1.15), 0.42, 0.09, 0.3, 0.03, legx=0.1)
        guard.update(head=(2, 24, 0), mouth="rest", brow=(-0.2, 0.9), lid=0.3)
        tw = V((gx + 0.30, -1.50, 1.18))
        guard["hands"] = {"R": (tw, (-0.7, 0.4, -0.6), (0.3, -1, 0), None)}
        guard["grip"] = {"R": "grip"}
        cam = V((0.58, 3.43, 1.03)) + V((0, 0.02, 0)) * t
        return dict(base, cam=(cam, V((0.34, 0.6, 1.24)), 17, 4.5, V((0.7, 2.3, 1.2))), you=you, guard=guard, spoon=held(w1, 180, dl, (0.0, 0.7, 0.5), (0, 0, 1), 0.03), torch=(tw + V((0.02, 0.10, 0.02)), V((0.18, 0.95, 0.10)), 900, 0.8),
                    lights=dict(sun=60, suncol="moon", beam=0.0, cool=60, fill=40, char=14, hall=420, sky=0.25))  # fmt: skip
    u = t - c
    root = V((1.28, 2.72, 0))
    wh = u > 0.25
    you = dict(root=root, yaw=-24, lean=-5, roll=-7, head=(-6, 10 + 6 * math.sin(u * 3), 8), look=(-0.9 + 0.5 * math.sin(u * 5), 0.7), lid=0.18 + blink(u, (0.5, 1.3)), brow=(1.0, -0.3), mouth={"o": 1.0 if wh else 0, "eek": 0 if wh else 1}, crouch=0.04)
    you["feet"] = {"L": (root + V((0.10, -0.02, 0)), 0), "R": (root + V((0.20, -0.22, 0)), 0, -60)}
    you["hands"] = {"R": (root + V((-0.17, 0.02, 0.98)), (-0.8, 0.8, 0.0), (0, 1, -0.6), None), "L": (root + V((0.32, -0.20, 1.02)), (0.9, 0.6, -0.2), (-0.8, -0.4, -0.2), None)}
    you["grip"] = {"R": "relax", "L": "grip"}
    land = ss(u, 0.0, 0.20)
    lt = K.mix(V((-0.7, 0, 1.15)), V((1.0, 0, 1.35)), ss(u, 0.15, 0.7))
    lt = K.mix(lt, V((0.56, 0, 1.02)), ss(u, 1.0, 1.35))
    lit = ss(u, 1.05, 1.35)
    b = dict(at=V((0.56, R.BACK - 0.135, 0.76)), yaw=0, s=1.62, wings=1.0, flap=K.mix(26 * math.sin(t * 40), 4 + 1.5 * math.sin(t * 30) * (1 - lit), land), wpitch=88, pitch=-14, lid=K.mix(0.10, 0.40, lit) + blink(u, (1.62,), 0.06), head=(0, K.mix(-20, 0, lit), 0), look=(K.mix(-0.9, 0.0, lit) + 0.5 * lit * math.sin(u * 14), 0), beak=0.25 * lit)
    src = V((-0.35, -2.0, 1.52))
    aim = V((lt.x, R.BACK, lt.z)) - src
    cam = K.mix(V((0.52, -0.02, 1.30)), V((0.60, 0.55, 1.22)), ss(u, 0, d - c))
    return dict(base, cam=(cam, V((0.80, 3.0, 1.10)), 28, 3.4, K.mix(V((1.2, 2.6, 1.4)), V((0.56, 3.0, 1.0)), lit)), you=you, bird=b, torch=(src, aim, 2600, 0.6), lights=dict(sun=40, suncol="moon", beam=0.0, cool=60, fill=26, char=9, sky=0.25))  # fmt: skip


FAT = ((0.0, 0.26), (0.95, 0.55), (1.27, 0.90), (1.59, 1.18), (1.91, 1.42))


def s4(t, d):  # where do you hide a tunnel's worth of earth?
    k = max(i for i, (a, _h) in enumerate(FAT) if t >= a)
    h0, h1 = FAT[max(0, k - 1)][1], FAT[k][1]
    h = K.mix(h0, h1, K.spring(t, FAT[k][0], 0.42, 1.0)) if k else FAT[0][1] + 0.06 * ss(t, 0.1, 0.9)
    top = 0.36 + h
    L = dict(sun=430, beam=0.45, cool=16, fill=60, char=6, sky=1.4)
    cam = K.mix(V((0.92, -0.10, 1.35)), V((0.70, 0.16, 1.52)), ss(t, 0, d)) + shake(t, FAT[4][0], 0.03)
    base = dict(cam=(cam, V((-1.12, 2.15, 1.36)), 25, 3.4, V((-1.3, 1.9, 1.3))), stage=2, days=[20, 23, 26, 28, 30][k], lift=None, roll=1, rub=1, matt=h)
    if k == 0:  # pouring the bucket
        root = V((-0.62, 1.62, 0))
        yaw = -110
        tl = ss(t, 0.05, 0.4)
        bk = V((-1.02, 1.72, 1.02))
        you = dict(root=root, yaw=yaw, lean=16, crouch=0.06, head=(10, 46 * ss(t, 0.45, 0.65), 0), look=(0.6 * ss(t, 0.45, 0.65), -0.3), lid=0.2, brow=(0.6, -0.4), mouth={"smirk": 1})
        you["hands"] = {"L": (bk + V((0.20, -0.15, 0.02)), (0.8, 0.4, -0.5), (0.2, -1, -0.2), None), "R": (bk + V((0.12, 0.20, 0.05)), (-0.8, 0.4, -0.5), (-0.2, -1, -0.2), None)}
        you["grip"] = {"L": "relax", "R": "relax"}
        return dict(base, you=you, pail=(bk, -95 * tl), bird=dict(at=V((-1.52, 1.12, top - 0.02)), yaw=60, lid=0.35, head=(18, 0, 14 * math.sin(t * 3)), look=(0, -0.3)), crumbs=dict(at=bk + V((-0.17, 0.0, 0.02)), on=(0.18, 0.86), v=V((-0.35, 0, 0.1)), floor=top - 0.03, spread=0.10), lights=L)  # fmt: skip
    top += 0.02
    bk = K.spring(t, FAT[k][0], 0.5, 1.2)
    hit = k == 4
    root = V((-1.50, 2.02, top - 0.06 + 0.05 * (1 - bk)))
    yaw = 22
    you = sit(root, yaw, 0.70, 0.55)
    sway = 6 * math.sin(t * 9)
    you.update(lean=8 + (12 if hit else 0), roll=sway * 0.4, head=(14 if hit else -4, 8, 20 if hit else sway), look=(0.3, 0.3 if not hit else 0.0), lid=[0, 0.1, 0.15, 0.1, 0.45][k], wide=0.6 * (k < 4), brow=(0.9, -0.5 if k > 2 else 0.1), mouth=[None, {"grin": 1}, {"laugh": 1}, {"wow": 1}, {"worry": 0.6, "eek": 0.4}][k], shrug=0.05 * hit)
    you["hands"] = {s: (rel(root, yaw, q * 0.42, 0.10, 0.10 + (0.30 if k in (2, 3) else 0.02)), (q, 0.3, -0.2), (q * 0.6, -0.4, -0.2 if k not in (2, 3) else 0.8), None) for s, q in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    b = dict(on="you", off=V((0, 0, 0)), yaw=10, lid=0.45, squash=0.42 * ss(t, FAT[4][0], FAT[4][0] + 0.08) * (1 - 0.2 * bk) if hit else 0.1 * (1 - bk), head=(0, 0, 0)) if hit is False else dict(at=root + V((0.42, -0.70, 0.04)), yaw=30, lid=0.5, head=(-20, 0, 8), look=(0, 0.5))
    return dict(base, you=you, bird=b, crumbs=dict(at=V((-1.14, 1.4, top - 0.15)), on=(FAT[k][0], FAT[k][0] + 0.22), v=V((0.9, -0.5, 0.8)), floor=0.0, spread=0.5), dust=(V((-1.3, 1.9, 2.7)), 0.30, 0.8 * bump(t, FAT[4][0] + 0.15, 0.5)) if hit else None, lights=L)  # fmt: skip


def s5(t, d):  # the spoon gives up... and a delivery comes through the window
    c = CUTS_IN[5][0]
    base = dict(stage=2, days=50, lift=None, roll=1, rub=2, matt=1.36, beard=1)
    if t < c:
        yaw = -118
        root = V((1.02, 2.62, 0))
        you = squat(root, yaw, 0.40, 15)
        sn = t > SNAPT
        e = ss(t, SNAPT, SNAPT + 0.12)
        sad = ss(t, SNAPT + 0.28, SNAPT + 0.5)
        hard = ss(t, 0.35, SNAPT)
        ax = V((-0.50, 0.80, 0.10)).normalized()
        tip = V((0.66, 3.10, 1.05)) + dig(t, 6.5) * (1 - sn) * (1 - 0.6 * hard)
        dl = (0.15, -1, 0.1)
        wl = tip - ax * 0.19 - loc3(yaw, V(dl).normalized()) * 0.075
        look = rel(root, yaw, 0.10, 0.36, 1.06)
        wl = K.mix(wl, look, ss(t, SNAPT + 0.10, SNAPT + 0.4)) if sn else wl
        axn = K.mix(ax, V((-0.2, 0.1, 1)), ss(t, SNAPT + 0.1, SNAPT + 0.4)) if sn else ax
        you.update(head=(4 + 10 * sad, 14 + 22 * sad, 6 * sad), look=(0.1, -0.2 - 0.5 * sad), lid=0.30 * (1 - e) + 0.32 * sad + 0.02, wide=e * (1 - sad), brow=(-0.1 + 1.0 * e, 0.8 * (1 - e) - 0.9 * sad), mouth={"grit": 0, "smirk": 1 - e, "wow": e * (1 - sad), "worry": sad})
        you["mouth"].pop("grit")
        you["hands"] = {"L": (wl, (0.8, 0.5, -0.5), dl, None), "R": (V((1.06, 3.06, 0.98)), (-0.6, 0.5, -0.4), (0, -1, 0.4), None)}
        you["grip"] = {"L": "grip", "R": "open"}
        u = t - SNAPT
        top = (tip + V((-0.55 * u, -0.9 * u, 1.9 * u - 4.9 * u * u)) - ax * 0.12, (loc_spin(ax, u * 17)), V((0, 0, 1))) if sn else None
        if top and top[0].z < 0.03:
            top = (V((0.30, 2.42, 0.012)), V((0.8, 0.6, 0.02)), V((0, 0, 1)))
        sp = held(wl, yaw, dl, axn, (0.4, -0.2, 1), 0.02)
        cam = K.mix(V((-0.30, 1.22, 1.30)), V((-0.10, 1.46, 1.32)), ss(t, 0, c)) + shake(t, SNAPT, 0.015)
        return dict(base, cam=(cam, V((0.82, 2.85, 1.20)), 27, 2.6, V((0.8, 2.75, 1.15))), you=you, spoon=None if sn else sp, spoonlow=sp if sn else None, spoontop=top, crumbs=dict(at=tip, on=(0, SNAPT), v=V((0, -0.5, 0.3)), floor=0.0), dust=(tip + V((0, -0.06, -0.04)), 0.17, 0.32 * (not sn)),
                    bird=None, lights=dict(sun=90, suncol="dawn", beam=0.0, cool=34, fill=42, char=11, sky=0.8))  # fmt: skip
    u = t - c
    root = V((-0.02, 2.02, 0))
    got = ss(u, 1.42, 1.55)
    win = V((-0.85, R.BACK + 0.10, 2.16))
    # clonk, clonk: too long for the window; then upright, through, and down
    kn = -0.07 * abs(math.sin(math.pi * min(2, u / 0.26)))
    thr = ss(u, 0.62, 0.95)
    dn = ss(u, 0.92, 1.38)
    p = K.mix(win + V((0, 0.22 - kn * -1, 0)), win + V((0.05, -0.30, 0.0)), thr)
    p = K.mix(p, V((-0.30, 1.92, 2.22)), dn)
    up_ = ss(u, 1.5, 1.95)
    p2 = K.mix(p, V((0.55, 2.25, 2.12)), ss(u, 1.55, 2.2))
    turn = ss(u, 0.50, 0.72)
    ax = K.mix(V((1, 0, 0.04)), V((0.25, 0.05, -1)), turn).normalized()
    fly = dict(at=p2 + V((0, 0.03 * math.sin(u * 20), 0.03 * math.sin(u * 23))), yaw=K.mix(0, 30, dn), wings=0.85 if u < 1.0 else 1.0, flap=48 * math.sin(u * 42), wpitch=12, pitch=-22, lid=0.12 + 0.35 * up_, head=(18 - 20 * up_, 0, 8 * math.sin(u * 12) * (u < 0.6)), beak=0.15, legs={"L": 40, "R": 40}, s=1.35)
    bk = fly["at"] + V((0, -0.16, 0.36))
    drop = K.clamp((u - 1.36) / 0.12)
    hold = V((-0.26, 1.66, 1.28))
    lift = K.mix(hold, V((-0.34, 1.62, 1.50)), up_)
    hd = (0, -0.2, 1)
    lad = (bk - ax * 0.30, ax, V((0, -1, 0))) if u < 1.36 else both((bk - ax * 0.30, ax, V((0, -1, 0))), (lift + V((0, -0.03, 0.02)) - V((0, 0, 1)) * 0.10, V((-0.10 + 0.08 * math.sin(u * 9) * up_, -0.06, 1)), V((0.2, -1, 0.1))), drop)
    look = 1 - 0.8 * up_
    you = dict(root=root, yaw=-6, lean=-6 + 5 * up_, head=(-24 * look, K.mix(26, 4, got), 4), look=(0.2, 0.7 * look), lid=0.06 + 0.2 * up_, wide=1 - up_, squint=0.35 * up_, brow=(1.0, -0.2), mouth={"wow": 1 - up_, "grin": up_}, crouch=0.05 * (1 - got) + 0.06 * bump(u, 1.5, 0.15))
    hr = K.mix(V((-0.34, 1.66, 1.60)), lift, got)
    hl = K.mix(V((0.22, 1.66, 1.60)), V((0.34, 1.80, 1.02)), ss(u, 1.55, 1.9))
    you["hands"] = {"R": (hr, (-0.9, 0.3, -0.6), hd, None), "L": (hl, (0.9, 0.3, -0.6), (0.1, -0.3, 1), None)}
    you["grip"] = {"R": "grip" if u > 1.44 else "open", "L": "open" if u < 1.7 else "grip"}
    cam = K.mix(V((-0.02, 0.10, 1.62)), V((-0.10, -0.02, 1.46)), ss(u, 0.6, 1.5))
    tgt = K.mix(V((-0.62, 3.0, 2.02)), V((-0.12, 2.1, 1.46)), ss(u, 0.75, 1.35))
    return dict(base, cam=(cam, tgt, K.mix(30, 26, ss(u, 0.7, 1.4)), 3.2, K.mix(win, V((-0.1, 1.8, 1.5)), ss(u, 0.8, 1.3))), you=you, bird=fly, ladle=lad, glint=(c + 1.95, 0.4), feath=u, lights=dict(sun=560, beam=0.45, cool=16, fill=62, char=8, sky=1.25))  # fmt: skip


def loc_spin(ax, a):
    x = ax.orthogonal().normalized()
    return ax * math.cos(a) + x * math.sin(a)


def crawl(root, yaw, crouch=0.46, lean=24, reach=0.42, step=0.0):
    """Squatting under a low roof, one hand on the wall."""
    p = squat(root, yaw, crouch, lean)
    p["hands"] = {s: (rel(root, yaw, k * 0.26, reach, 0.62), (k * 0.6, 0.6, -0.3), (0, -1, 0.3), None) for s, k in SIDES}
    p["grip"] = {"L": "open", "R": "open"}
    return p


FLOOR = 1.62 - 0.62


def s6(t, d):  # seventy days: the earth cut open; somebody is digging from the other side
    st = ss(t, 1.42, 1.60)
    near = ss(t, 1.72, 2.15)
    root = T + V((0.78 - 0.16 * near, 0.40, FLOOR))
    yaw = -72 - 10 * near
    you = crawl(root, yaw, 0.40, 14 + 6 * near)
    sw = math.sin(t * 9.5) * (1 - st)
    sc = 0.5 + 0.5 * sw
    hr = K.mix(T + V((0.36, 0.14, 1.86)), T + V((0.24, 0.16, 1.62)), sc)
    ax = K.mix(V((-0.75, 0, 0.65)), V((-1, 0, -0.15)), sc).normalized()
    hr = K.mix(hr, T + V((0.46, 0.06, 1.42)), st)
    ax = K.mix(ax, V((-0.35, -0.2, -0.9)), st).normalized()
    dl = (0.0, -1, 0.1)
    lad = held(hr, yaw, dl, ax, (0, 0, -1), 0.14)
    you["hands"]["L"] = (hr, (0.6, 0.6, -0.2), dl, None)
    you["grip"] = {"L": "grip", "R": "open"}
    if near > 0.05:  # an ear against the wall
        you["hands"]["R"] = (K.mix(you["hands"]["R"][0], T + V((0.12, 0.50, 1.84)), near), (-0.6, 0.5, 0.3), (0.1, -1, 0.5), None)
    you.update(head=(K.mix(-2, 0, st), K.mix(12, 62, near), K.mix(0, 16, near)), look=(K.mix(-0.1, -0.7, near), 0.1), lid=0.25 * (1 - st) + 0.03 + blink(t, (2.5,)), wide=st, brow=(0.9 * st, 0.5 * (1 - st) - 0.6 * st), mouth={"smirk": 1 - st, "o": st * (1 - near), "eek": near})
    b = dict(at=T + V((1.42, 0.30, FLOOR + 0.06)), yaw=-52 - 6 * st, lid=0.42 * (1 - st) + 0.02, head=(0, 24 * (1 - st), 0), look=(0, 0), neck=0.4 * math.sin(t * 9.5) * (1 - st) + 0.8 * st, wings=0.9 * bump(t, 1.62, 0.35), flap=50 * math.sin(t * 40), s=1.35)
    cp = b["at"] + V((-0.02, -0.02, 0.41 * 1.08))
    cam = K.mix(T + V((0.10, -3.20, 1.86)), T + V((0.40, -2.00, 1.72)), ss(t, 0.15, d))
    sha = shake(t, 1.42, 0.02) + shake(t, 1.78, 0.02) + shake(t, 2.2, 0.02) + shake(t, 2.62, 0.025)
    return dict(cam=(cam + sha, K.mix(T + V((0.10, 0.3, 1.80)), T + V((0.46, 0.3, 1.70)), ss(t, 0.15, d)), 26, 4.5, T + V((0.6, 0.15, 1.8))), you=you, bird=b, ladle=lad, cut="A", candle=(cp, 1.4), beard=2, worm=(t, 0.4 + st),
                crumbs=dict(at=T + V((0.02, 0.15, 1.70)), on=(0, 1.42), v=V((1.4, -0.4, 1.5)), floor=FLOOR + 0.02, spread=0.14) if t < 1.6 else dict(at=T + V((-0.02, 0.10, 1.95)), on=(1.42, 9), v=V((0.35, -0.3, 0.0)), floor=FLOOR + 0.02, spread=0.35), lights=dict(tkey=260, char=9))  # fmt: skip


def s7(t, d):  # BURST: thirty years, one fork
    u = t - BURST
    on = u > 0
    pop = K.spring(t, BURST, 0.5, 1.0)
    back = ss(t, BURST, BURST + 0.22)
    root = T + V((0.64 + 0.14 * back, 0.40, FLOOR))
    yaw = -70
    calm = ss(t, 0.85, 1.25)
    look = ss(t, 1.95, 2.2)
    you = crawl(root, yaw, 0.40, 14 - 20 * back)
    you.update(head=(0 - 6 * back, 10 + 20 * calm * (1 - look) - 4, -4), look=(-0.3 * calm, -0.2 * look), lid=0.03 + 0.1 * calm + blink(t, (1.1,)), wide=1 - 0.5 * calm, brow=(1.0, -0.3), mouth={"wow": 1 - calm, "o": calm * (1 - look), "grin": look})
    hl = rel(root, yaw, 0.30, 0.36, 0.86 + 0.10 * back)
    you["hands"]["L"] = (hl, (0.7, 0.5, -0.2), (0.0, -1, 0.5), None)
    you["grip"] = {"L": "grip", "R": "open"}
    you["hands"]["R"] = (rel(root, yaw, -0.30, 0.30, 0.95), (-0.7, 0.5, -0.4), (0, -0.3, 1), None)
    lad = held(hl, yaw, (0, -1, 0.5), (0.25, -0.30, 1), (-1, -0.3, 0), 0.24)
    ar = T + V((K.mix(-1.35, -0.72, pop), 0.42, FLOOR - 0.02))
    abu = crawl(ar, 62, 0.52, 16 - 8 * calm)
    lau = 0.5 + 0.5 * math.sin(t * 13)
    abu.update(head=(-4 - 6 * lau * calm, -14 + 10 * calm, 5 * math.sin(t * 6.5) * calm), look=(0.3, 0.1), lid=0.12 + 0.35 * calm * lau, squint=0.35 * calm, brow=(0.9, -0.1), mouth={"grin": 1 - calm, "laugh": calm})
    fr = ss(t, 1.35, 1.72)
    hf = K.mix(ar + V((0.46, -0.24, 0.80)), ar + V((0.40, -0.44, 0.92)), fr)
    fd = (0.0, -1, 0.7)
    abu["hands"]["R"] = (hf, (-0.7, 0.4, -0.5), fd, None)
    abu["hands"]["L"] = (rel(ar, 62, 0.34, 0.20, 0.50), (0.8, 0.4, -0.3), (0, -0.6, -0.6), None)
    abu["grip"] = {"R": "grip", "L": "relax"}
    fk = held(hf, 62, fd, K.mix(V((1, -0.05, 0.3)), V((0.18 + 0.15 * math.sin(t * 7) * fr, -0.10, 1)), fr), (0.2, -1, 0), 0.03)
    b = dict(at=T + V((1.36, 0.30, FLOOR + 0.06)), yaw=-50, lid=0.02 + 0.4 * calm, head=(0, 10 * calm, 10 * calm), wings=1 - ss(t, 0.7, 0.8), flap=50 * math.sin(t * 40), pitch=-20 * (1 - calm), s=1.35, squash=0)
    cp = T + V((1.12, 0.02, FLOOR + 0.05))
    cam = K.mix(T + V((0.02, -2.20, 1.74)), T + V((-0.06, -1.85, 1.74)), ss(t, 0.9, d)) + shake(t, BURST, 0.05)
    return dict(cam=(cam, K.mix(T + V((0.04, 0.3, 1.70)), T + V((-0.06, 0.3, 1.72)), ss(t, 0.5, 1.6)), 25, 4.0, K.mix(T + V((-0.1, 0.25, 1.7)), hf + V((0, 0, 0.1)), ss(t, 1.4, 1.8))), you=you, abu=abu, bird=b, ladle=lad, fork=fk, cut="B" if on else "A", plug=u, candle=(cp, 1.3), beard=2, glint=(1.80, 0.4), worm=(t, 0.4),
                dust=(T + V((-0.1, 0.1, 1.62)), 0.55, 0.9 * math.exp(-max(0, u) * 2.6) * on), lights=dict(tkey=280, char=10))  # fmt: skip


def s8(t, d):  # day one hundred: up!
    op = ss(t, 1.95, 2.35)
    n = 0.10
    dg = math.sin(t * 9.5)
    ab = U + V((0.02, 0.34, n))
    abu = dict(root=ab, yaw=10, lean=-3, crouch=0.05 + 0.015 * dg, head=(-16 - 10 * op, 6, 5 * math.sin(t * 4)), look=(0, 0.6), lid=0.35 - 0.2 * op + 0.5 * bump(t, 0.9, 0.2), squint=0.5 * (1 - op), brow=(0.5 + 0.5 * op, -0.5 * (1 - op)), mouth={"worry": 1 - op, "laugh": op}, knees=0.35)
    yr = U + V((0.0, 0.36, n + 1.43 - 0.05 - 0.015 * dg))
    abu["hands"] = {s: (yr + V((k * 0.17, -0.03, 0.10)), (k, 0.2, -0.3), (-k * 0.5, 0.2, 0.7), None) for s, k in SIDES}
    abu["grip"] = {"L": "relax", "R": "relax"}
    you = dict(root=yr, yaw=-6, lean=-4, crouch=0.10 + 0.02 * dg, head=(-22 - 4 * op, 0, 4), look=(0, 0.75), lid=0.30 - 0.22 * op, wide=op, brow=(0.3 + 0.7 * op, 0.5 * (1 - op)), mouth={"smirk": 1 - op, "wow": op * (1 - ss(t, 2.7, 2.95)), "laugh": ss(t, 2.7, 2.95)}, knees=0.4)
    you["feet"] = {s: (yr + V((k * 0.13, 0.02, 0)), 0) for s, k in SIDES}
    s_ = 0.5 + 0.5 * dg
    hr = yr + K.mix(V((-0.20, -0.10, 1.62)), V((-0.10, -0.12, 1.78)), s_ * (1 - op) + op)
    hd = (0.1, -0.2, 1)
    ld = held(hr, -6, hd, (0.10, 0.02, 1), (0, -1, 0.2), 0.16)
    hl = yr + V((0.24, -0.06, 1.70 + 0.10 * op))
    you["hands"] = {"R": (hr, (-0.9, 0.2, -0.3), hd, None), "L": (hl, (0.9, 0.2, -0.3), (0, 0, 1), None)}
    you["grip"] = {"R": "grip", "L": "open"}
    b = dict(at=U + V((-0.98, 0.36, 0.12)), yaw=40, lid=0.4, head=(-24, 0, 0), look=(0, 0.6), s=1.1) if t < 2.0 else dict(at=K.mix(U + V((-0.40, 0.2, 1.5)), U + V((0.36, 0.10, 3.1)), ss(t, 2.0, 3.0)), yaw=-20, wings=1.0, flap=48 * math.sin(t * 42), pitch=-24, lid=0.1, s=1.1)
    go = ss(t, 0.1, 2.3)
    cam = K.mix(U + V((-0.25, -2.75, 1.25)), U + V((0.05, -2.35, 2.72)), go)
    tg = K.mix(U + V((0, 0.3, 1.45)), U + V((0.0, 0.3, 2.95)), go)
    return dict(cam=(cam + shake(t, 1.95, 0.02), tg, 25, 4.2, U + V((0, 0.15, K.mix(1.6, 2.9, go)))), you=you, abu=abu, bird=b, ladle=ld, lidU=104 * K.spring(t, 1.95, 0.6, 0.8), beard=3, worm=(t, 0.3), candle=(U + V((-0.62, 0.10, 0.10)), 0.9),
                crumbs=dict(at=U + V((-0.05, 0.12, 3.75)), on=(0, 2.4), v=V((0, -0.2, 0.0)), floor=U.z + 0.12, spread=0.35, g=0.8), lights=dict(ukey=250, uspot=130 * op, beamU=0.42 * op, up=9 * op, char=8))  # fmt: skip


def s9(t, d):  # ... the guard's office. The spoon is back where it belongs
    pop = K.spring(t, 0.06, 0.45, 1.1)
    see = ss(t, 0.70, 0.95)
    take, give, yell = ss(t, 1.28, 1.52), ss(t, 2.02, 2.32), ss(t, 2.78, 2.98)
    yr, ar = G + V((-0.21, -0.08, K.mix(-1.9, -0.86, pop))), G + V((0.27, 0.02, K.mix(-2.0, -0.90, K.spring(t, 0.16, 0.5, 1.0))))
    gt = G + V((0.02, 0.80, 0))
    you = dict(root=yr, yaw=0, lean=2, head=(-6 - 12 * see, 20 * see, 5), look=(0.35 * see, 0.5 * see - 0.9 * give * (1 - yell)), lid=0.10 + blink(t, (0.62,)), wide=see, brow=(0.9, -0.2 - 0.6 * see), mouth={"laugh": 1 - see, "eek": see * (1 - take), "worry": take * see})
    tk = V(yr) + V((-0.30, -0.14, 1.32))
    hr = K.mix(tk + V((0, 0, 0.18 * (1 - see))), yr + V((-0.26, -0.34, 1.12)), ss(t, 1.62, 1.95))
    hd = (0, -0.4, 1) if t < 1.6 else (0, -1, 0.15)
    you["hands"] = {"R": (hr, (-0.9, 0.3, -0.6), hd, None if t < 1.6 else (0, 0, 1)), "L": (yr + V((0.16, -0.38, 0.93)), (0.9, 0.4, 0), (0, -1, -0.1), (0, 0, -1))}
    you["grip"] = {"R": "grip" if t < 1.36 or t > 2.28 else "open", "L": "open"}
    abu = dict(root=ar, yaw=-8, lean=0, head=(-4 - 10 * see, -14 * see, -6), look=(-0.2 * see, 0.6 * see), lid=0.12 + blink(t, (0.8, 1.9)), wide=see, brow=(0.9, -0.3), mouth={"laugh": 1 - see, "o": see})
    abu["hands"] = {"L": (ar + V((0.22, -0.46, 0.97)), (0.9, 0.4, 0), (0, -1, -0.1), (0, 0, -1)), "R": (ar + V((-0.10, -0.46, 1.03)), (-0.8, 0.4, -0.2), (0, -0.6, 0.8), None)}
    abu["grip"] = {"L": "open", "R": "grip"}
    fk = held(abu["hands"]["R"][0], -8, (0, -0.6, 0.8), (0.1, -0.1, 1), (0, -1, 0), 0.03)
    # the guard: coffee, a stare, one big hand for the ladle, one tiny spoon
    ln = 26 * bump(t, 1.40, 0.42) + 24 * bump(t, 2.22, 0.42) + 16 * yell
    j = 0.010 * math.sin(t * 55) * yell
    guard = dict(root=gt + V((j, -0.10 * yell, 0)), yaw=-6, lean=6 + ln, head=(8 - ln * 0.25 - 6 * yell, -4 + 4 * yell, 0), look=(-0.15, -0.55 + 0.3 * yell), lid=0.42 * (1 - see) + 0.05 + 0.2 * take * (1 - yell), wide=see * (1 - take), brow=(1.0 * see * (1 - take), 0.9 * take), mouth={"rest": 1 - see, "o": see * (1 - take), "smirk": take * (1 - yell), "wow": yell, "laugh": 0.5 * yell}, crouch=0.10 * bump(t, 1.4, 0.4) + 0.16 * bump(t, 2.22, 0.45) + 0.05 * yell)
    grab = tk + V((0.02, 0.10, 0.34))
    away = gt + V((-0.36, -0.10, 1.32))
    hg = K.mix(gt + V((-0.30, -0.12, 0.98)), grab, ss(t, 1.05, 1.32)) if t < 1.36 else K.mix(grab, away, ss(t, 1.38, 1.75))
    hg = hg if yell < 0.01 else K.mix(away, gt + V((-0.34, -0.42, 1.30)), yell)
    mug = K.mix(gt + V((0.13, -0.33, 1.34)), gt + V((0.26, -0.34, 1.12)), see)
    pock = gt + V((0.26, -0.16, 0.86))
    giv = V(yr) + V((-0.16, -0.10, 1.26))
    hl = mug if t < 1.62 else K.mix(mug, pock, ss(t, 1.62, 1.85)) if t < 1.88 else K.mix(pock, giv, ss(t, 1.90, 2.22)) if t < 2.34 else K.mix(giv, gt + V((0.36, -0.04, 1.02)), ss(t, 2.40, 2.8))
    pt = False
    guard["hands"] = {"R": (hg, (-0.9, 0.3, -0.4), (0, -0.5, 0.9) if t > 1.36 else (-0.2, -1, -0.2), None), "L": (hl, (0.9, 0.3, -0.5), (-0.3, -1, 0.0) if not pt else (-0.35, -1, -0.35), None)}
    guard["grip"] = {"R": "grip" if t > 1.34 else "open", "L": "point" if pt else "grip"}
    lad = held(hr, 0, (0, -0.4, 1), (-0.10, 0.05, 1), (0, -1, 0), 0.14) if t < 1.36 else held(hg, -10, (0, -0.5, 0.9), (-0.2, 0.1 - 0.3 * yell, 1), (0, -1, 0), 0.36)
    if t < 1.86:
        sp = None
    elif t < 2.30:
        sp = held(hl, -10, (-0.3, -1, 0), (-0.35, -0.6, 0.75), (0, -1, 0.3), 0.06)
    else:
        sp = held(hr, 0, (0, -1, 0.15), (0.05, -0.12, 1), (0, -1, 0), 0.04)
    b = dict(on="abu", off=V((0, 0, -0.015)), yaw=K.mix(0, 18, see), lid=K.mix(0.1, 0.55, see), head=(-10 * see, 0, 0), look=(0, 0.3), wings=1 - ss(t, 0.45, 0.5), flap=40 * math.sin(t * 40), s=1.2) if t < 9 else None
    cam = K.mix(G + V((-0.26, -2.05, 0.98)), G + V((-0.02, -1.66, 0.94)), ss(t, 0.1, d)) + shake(t, 0.08, 0.04) + V((0, 0, 0)) + shake(t, 2.9, 0.03)
    tg = K.mix(G + V((0.03, 0.6, 0.82)), G + V((0.04, 0.6, 0.93)), ss(t, 0.5, 2.8))
    return dict(cam=(cam, tg, 25, 4.0, K.mix(G + V((0, -0.1, 0.9)), gt + V((0, -0.25, 1.5)), ss(t, 2.4, 2.9))), you=you, abu=abu, guard=guard, bird=b, ladle=lad, fork=fk, spoon=sp, mug=(mug if t < 1.7 else None, -10), tiles=t - 0.06, beard=3, glint=(2.42, 0.3),
                dust=(G + V((0, 0, 0.15)), 0.5, 0.8 * math.exp(-max(0, t - 0.1) * 2.8) * (t > 0.08)), lights=dict(okey=135, orim=60, char=7))  # fmt: skip


FN = (s0, s1, s2, s3, s4, s5, s6, s7, s8, s9)
SUNS = {"day": "#ffdca8", "moon": "#8fb4ff", "dawn": "#ffb48a"}
SKIES = {"day": "#a8d8ff", "moon": "#3a5a9a", "dawn": "#ffc29a"}


def put_tool(B, f, ob, q):
    if not q:
        B.put(ob, "location", f, FAR)
        return
    at, ax, face = V(q[0]), V(q[1]).normalized(), V(q[2])
    y = -(face - ax * face.dot(ax))
    y = y.normalized() if y.length > 1e-4 else ax.orthogonal().normalized()
    M = K.Matrix((y.cross(ax), y, ax)).transposed()
    B.put(ob, "location", f, at)
    B.put(ob, "rotation_quaternion", f, M.to_quaternion())


def animate(r, who, cam, only=None):
    B = K.Bake()
    cuts = [a + n for a, n in SHOTS]
    for i, cc in CUTS_IN.items():
        cuts += [SHOTS[i][0] + math.ceil(c * FPS - 1e-6) for c in cc]
    away = dict(root=FAR)
    vis = lambda o, f, on: B.put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
    tools = ("spoon", "spoonlow", "spoontop", "ladle", "fork", "torch")
    for n in tools:
        r[n].rotation_mode = "QUATERNION"
    glint = r.get("glint") or K.point("glint", FAR, 0, "#fff6dc", 0.01)
    star = K.empty("star", FAR)
    gm = K.glow("starm", "#fff8e0", 30.0)
    for a, L in ((0, 1.0), (math.pi / 2, 1.0), (math.pi / 4, 0.5), (-math.pi / 4, 0.5)):
        s = K.ball("ray", (0.05 * L, 0.0012, 0.0028), (0, 0, 0), gm, star, seg=12)
        s.rotation_euler = (0, a, 0)
    pail = r.get("pail") or [o for o in __import__("bpy").data.objects if o.name == "bucket"][0]
    pail0 = V(pail.location)
    mug = [o for o in __import__("bpy").data.objects if o.name.startswith("mug") or o.name.startswith("coffee")]
    dk0 = V((0.95, 1.55, 0)) + G
    mugk = K.empty("mugk", FAR)
    for o in mug:
        o.parent = mugk
        o.location = V(o.location) - V((0.10, -0.08, 0.79))
    _ = dk0
    power = r["beamW"].data.materials[0].node_tree.nodes["power"].inputs[1]
    _ = power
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
            b = s.get("bird")
            if b and "on" in b:
                q = 1.0 if b["on"] == "you" else 0.92
                b = dict(b, at=heads[b["on"]] + V((0, 0.02, 0.222 * q)) + V(b.get("off", (0, 0, 0))))
            r["bird"].pose(B, f, b)
            loc, tgt, lens, fst, foc = s["cam"]
            ST.aim(B, cam, f, loc, tgt, lens, fst * 0.62, foc, 0.006)
            for nm in tools[:-1]:
                put_tool(B, f, r[nm], s.get(nm))
            tq = s.get("torch")
            if tq:
                d = V(tq[1]).normalized()
                B.put(r["torch"], "location", f, tq[0])
                B.put(r["torch"], "rotation_quaternion", f, d.to_track_quat("-Y", "Z"))
            else:
                B.put(r["torch"], "location", f, FAR)
            B.put(r["torchL"].data, "energy", f, tq[2] if tq else 0)
            vis(r["beamT"], f, bool(tq))
            B.put(r["beamT"].data.materials[0].node_tree, 'nodes["power"].inputs[1].default_value', f, tq[3] if tq else 0)
            # a sparkle on the metal
            g = s.get("glint")
            src = s.get("ladle") if i in (5,) else s.get("fork") if i == 7 else s.get("spoon")
            e = math.sin(math.pi * K.clamp((t - g[0]) / g[1])) if g and src else 0
            if e > 0.01:
                p0 = V(src[0]) + V(src[1]).normalized() * (0.62 if i == 5 else 0.21) + V((0.012, -0.03, 0.012))
                B.put(star, "location", f, p0)
                z = max(1e-3, e * (2.2 if i == 5 else 1.5))
                B.put(star, "scale", f, (z, z, z))
                B.put(star, "rotation_euler", f, (0, 1.2 * (t - g[0]), 0))
            else:
                B.put(star, "location", f, FAR)
            B.put(glint, "location", f, FAR)
            B.put(r["door"], "location", f, (s.get("door", 0), R.FRONT, 0))
            # the cell and its calendar
            stg = s.get("stage", 0)
            for j, e_ in enumerate(r["stages"]):
                for o in e_.children:
                    vis(o, f, j == stg)
            for j, o in enumerate(r["marks"]):
                vis(o, f, j < s.get("days", 0))
            li = s.get("lift", 0.0)
            B.put(r["poster"], "location", f, V((R.HOLE.x, R.BACK - 0.045, 1.62)) if li is not None else FAR)
            for j in range(1, R.ROLLS + 1):
                B.put(r["posterm"].data.shape_keys, f'key_blocks["roll{j}"].value', f, max(0.0, 1 - abs(K.clamp(li or 0) * R.ROLLS - j)))
            B.put(r["roll"], "location", f, V((1.55, 2.98, 0)) if s.get("roll") else FAR)
            for j, o in enumerate(r["rubble"]):
                vis(o, f, s.get("rub", 0) > j)
            h = s.get("matt", 0.16)
            fat = 1 + 0.16 * K.clamp((h - 0.2) / 1.2)
            B.put(r["matt"], "scale", f, (fat, 1 + 0.03 * fat, h))
            B.put(r["pillow"], "location", f, V((R.BED.x, R.BED.y + 0.70, 0.36 + h + 0.03)))
            pq = s.get("pail")
            B.put(pail, "location", f, pq[0] if pq else pail0)
            B.put(pail, "rotation_euler", f, (0, math.radians(pq[1]) if pq else 0, 0))
            # earth
            c_ = s.get("crumbs")
            for grp, zone in (("crumbs", 0), ("crumbsT", 30), ("crumbsU", 45)):
                act = c_ and abs(c_["at"].x - zone) < 5
                N = len(r[grp])
                for j, o in enumerate(r[grp]):
                    pos = FAR
                    if act:
                        P_ = 0.62 if zone != 45 else 0.95
                        u = (t - j * P_ / N) % P_
                        if c_["on"][0] <= t - u <= c_["on"][1]:
                            h1, h2, h3 = (j * 0.618) % 1 - 0.5, (j * 0.414 + 0.3) % 1 - 0.5, (j * 0.732 + 0.1) % 1
                            sp = c_.get("spread", 0.05)
                            v = c_["v"]
                            p0 = c_["at"] + V((h1 * sp, h2 * sp * 0.6, 0.0))
                            pos = p0 + V((v.x * u * (0.5 + h3) + h1 * 0.5 * u, v.y * u * (0.4 + h3), v.z * u * (0.5 + h3) - 4.9 * c_.get("g", 1) * u * u))
                            if pos.z < c_["floor"] + 0.008:
                                pos.z = c_["floor"] + 0.008
                            B.put(o, "rotation_euler", f, (u * 9 + j, u * 7, j))
                    B.put(o, "location", f, pos)
            BL.cloud(B, r["dust"], f, t, s.get("dust"), FAR)
            # the cut-open earth
            ct = s.get("cut")
            vis(r["cutA"], f, ct == "A")
            vis(r["cutB"], f, ct == "B")
            pu = s.get("plug", -1)
            for o, p0, v in r["plug"]:
                if pu > 0:
                    dt = min(pu, 0.9)
                    q = p0 + V((v.x * dt * 0.8, v.y * dt, v.z * dt - 4.9 * dt * dt))
                    q.z = max(q.z, FLOOR + 0.03)
                    B.put(o, "location", f, T + q)
                    B.put(o, "rotation_euler", f, (dt * v.x * 4, dt * v.z * 5, dt * 6 * v.y))
                else:
                    B.put(o, "location", f, FAR)
            wt = s.get("worm")
            for j, w in enumerate(r["worms"]):
                B.put(w, "rotation_euler", f, (0.10 * math.sin(4 * t + j), 0.10 * math.sin(5 * t + 2 * j) * (wt[1] if wt else 1), (0.4 if j == 1 else -0.2) + 0.2 * math.sin(2.2 * t + j)))
            cq = s.get("candle")
            B.put(r["candle"], "location", f, cq[0] if cq else FAR)
            fl = 1 + 0.10 * wob(t, 3, 5) + 0.06 * wob(t, 8, 9)
            B.put(r["flame"], "scale", f, (1 + 0.1 * wob(t, 5, 6), 1, fl))
            B.put(r["candleL"].data, "energy", f, 15 * cq[1] * fl if cq else 0)
            B.put(r["lidU"], "rotation_euler", f, (0, -math.radians(s.get("lidU", 0)), 0))
            tu = s.get("tiles")
            for j, o in enumerate(r["tiles"]):
                x, y = ((-0.21, -0.21), (0.21, -0.21), (-0.21, 0.21), (0.21, 0.21))[j]
                if tu is None:
                    B.put(o, "location", f, FAR)
                    continue
                u = max(0.0, tu)
                v = V((x * 9 + (-0.5, 0.9, -0.8, 0.3)[j], y * 5 + 0.4, 3.0 + 0.5 * (j % 3)))
                p = G + V((x + v.x * u * 0.55, y + v.y * u * 0.5, -0.025 + v.z * u - 4.9 * u * u))
                rot = (u * (5 + j), u * (7 - 3 * j), u * 2)
                if p.z < 0.03 and u > 0.2:
                    ud = (v.z + math.sqrt(v.z * v.z)) / 9.8
                    p = G + V((x + v.x * ud * 0.55, y + v.y * ud * 0.5, 0.027))
                    rot = (0, 0, j)
                B.put(o, "location", f, p)
                B.put(o, "rotation_euler", f, rot)
            mq = s.get("mug")
            if mq and mq[0] is not None:
                B.put(mugk, "location", f, V(mq[0]) + V((-0.06, -0.09, -0.02)))
            else:
                B.put(mugk, "location", f, G + V((1.05, 1.47, 0.79)))
            # lamps
            L = s.get("lights", {})
            for nm in ("sun", "fill", "cool", "hall", "tkey", "ukey", "uspot", "okey", "orim"):
                B.put(r[nm].data, "energy", f, L.get(nm, 0))
            col = L.get("suncol", "day")
            for q in range(3):
                pass
            B.put(r["sun"].data, "color", f, K.lin(SUNS[col]))
            wm = r["beamW"].data.materials[0]
            vis(r["beamW"], f, L.get("beam", 0) > 0)
            B.put(wm.node_tree, 'nodes["power"].inputs[1].default_value', f, 0.55 * L.get("beam", 0))
            B.put(wm.node_tree, 'nodes["Emission"].inputs[0].default_value', f, (*K.lin(SUNS[col]), 1))
            sk = r["skyw"].node_tree
            B.put(sk, 'nodes["Emission"].inputs[0].default_value', f, (*K.lin(SKIES[col]), 1))
            B.put(sk, 'nodes["Emission"].inputs[1].default_value', f, L.get("sky", 0.5))
            bu = L.get("beamU", 0)
            vis(r["beamU"], f, bu > 0.01)
            B.put(r["beamU"].data.materials[0].node_tree, 'nodes["power"].inputs[1].default_value', f, bu * 0.45)
            B.put(r["upglow"].node_tree, 'nodes["Emission"].inputs[1].default_value', f, L.get("up", 0))
            c = (V(loc) - V(foc)).normalized()
            B.put(r["char"], "location", f, V(foc) + c * 0.75 + V((-c.y, c.x, 0)) * -0.45 + V((0, 0, 0.45)))
            B.put(r["char"].data, "energy", f, L.get("char", 5))
    B.write(cuts)


_ = (talk, UP)
