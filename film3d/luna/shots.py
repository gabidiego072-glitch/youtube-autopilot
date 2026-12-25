"""The eleven beats of "100 días solo en la Luna": who does what, where the camera is and which lamps are on."""

from __future__ import annotations

import json
import math
from pathlib import Path

from film3d.bunker.shots import SIDES, rel, shake, sit
from film3d.escondite.shots import blink, talk, walk
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import studio as ST
from film3d.luna import base as G
from film3d.luna import cast as C

V, ss, FAR = K.V, K.ss, C.FAR
I, F0, T = G.I, G.F0, G.T  # noqa: E741
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.40, 0.34, 0.42, 0.36, 0.44, 0.40, 0.42, 0.44, 0.40, 0.36, 0.95]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {2: (1.42,), 3: (2.35,), 7: (1.30,), 8: (1.30,), 9: (1.75,)}
KICK, BONK = 0.80, 2.50
JUMP = 0.42
CLONK = (2.05, 2.45, 2.85)
KNOCKS = (1.42, 1.66, 1.90)


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


def hands(root, yaw, l=None, r=None):  # noqa: E741
    """(x left, y front, z up[, pole, dir, palm]) for each hand."""
    out = {}
    for s, h in (("L", l), ("R", r)):
        if h is not None:
            out[s] = (rel(root, yaw, *h[0]), *h[1:])
    return out


def ease_path(pts, u):
    """Point, heading at arc length u of a polyline."""
    for a, b in zip(pts[:-1], pts[1:], strict=True):
        d = math.dist(a, b)
        if u <= d or b is pts[-1]:
            k = min(1.0, u / d if d else 0)
            return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))
        u -= d
    return *pts[-1], 0


OUT = dict(sun=5.0, sdir=(0.80, 0.42, 0.46), fill=26, rim=0, char=9)


def s0(t, d):  # a selfie... with something missing behind
    root = V((-0.22, 0.0, 0))
    turn = ss(t, 1.02, 1.32) - ss(t, 2.12, 2.42)
    yaw = 6 + 172 * turn
    see = ss(t, 0.72, 0.9)
    hop = 0.34 * abs(math.sin(math.pi * K.clamp((t - 1.38) / 0.75))) if 1.38 < t < 2.13 else 0.0
    back = ss(t, 2.12, 2.4)
    p = root + V((0, 0.10 * ss(t, 1.3, 2.0), hop))
    you = dict(root=p, yaw=yaw, lean=4 - 8 * back, crouch=0.03, head=(-4 - 14 * turn, 0, 7 * (1 - see) - 4 * back), look=(0.0 - 0.9 * see * (1 - ss(t, 1.0, 1.1)), 0.15), lid=0.08 + 0.12 * (1 - see) + blink(t, (0.45,)), wide=see, brow=(0.5 + 0.5 * see, -0.9 * see), mouth={"grin": 1 - see, "worry": see * (1 - back), "wow": back}, beard=0)
    arm = 1 - ss(t, 0.98, 1.16)
    up = turn
    you["hands"] = {
        "R": (K.mix(K.mix(rel(p, yaw, -0.30, 0.14, 1.86), rel(p, yaw, -0.38, 0.10, 1.98), up), root + V((-0.34, -0.66, 1.62)), arm), (-0.9, 0.2, -0.6), (0, -1, 0.35) if arm > 0.5 else (0.2, 0, 1), None),
        "L": (K.mix(K.mix(rel(p, yaw, 0.32, 0.10, 1.84), rel(p, yaw, 0.40, 0.10, 1.96), up), rel(p, yaw, 0.40, 0.22, 1.42 + 0.03 * math.sin(t * 14)), arm), (0.9, 0.2, -0.6), (0.1, 0, 1), (0, -1, 0) if arm > 0.5 else None),
    }
    you["grip"] = {"R": "grip" if arm > 0.5 else "open", "L": "open"}
    if hop > 0:
        you["feet"] = {s: (p + V((k * 0.14, -0.12 * k, -0.02)), 30) for s, k in SIDES}
    u = max(0, t - 0.55)
    rz = 0.45 * u * u + 1.15 * u**3
    rk = dict(at=V((2.55, 11.0, rz)), fire=ss(t, 0.32, 0.5), light=2600 * ss(t, 0.32, 0.5))
    ph = (root + V((-0.34, -0.72, 1.665)), (0.10, 0, -0.10)) if arm > 0.5 else (root + V((-0.34 - 0.25 * (t - 1.0), -0.72, 1.66 - 0.81 * max(0, t - 1.03) ** 2)), ((t - 1) * 3, (t - 1) * 2, 0))
    cam = V((0.30, -1.62, 1.66)) + shake(t, 0.42, 0.02) + V((0.006 * math.sin(t * 61), 0, 0.006 * math.sin(t * 73))) * ss(t, 0.35, 0.6) * (1 - ss(t, 1.8, 2.8))
    foc = K.mix(p + V((0, -0.1, 1.6)), V((1.2, 6.0, 2)), 0.25 * bump(t, 1.4, 1.0))
    return dict(cam=(cam, V((0.24, 0.6, K.mix(1.56, 1.78, ss(t, 0.9, 1.8)))), 21, 4.0, foc), you=you, rocket=rk, phone=ph, lights=OUT, dust=(V((2.6, 10.4, 0.55)), 1.5 + 1.8 * ss(t, 0.4, 2.0), 1.5 * ss(t, 0.35, 0.7) * (1 - 0.6 * ss(t, 1.8, 3.2))), ground=dict(prints=PR0))  # fmt: skip


PR0 = [(-0.35 + 0.16 * (i % 2), 0.45 + 0.52 * i, 180 + 6 * (i % 2)) for i in range(8)]


def s1(t, d):  # three hundred tins of broccoli
    root = I + V((0.0, 0.25, 0))
    dn = ss(t, 1.72, 2.02)
    sad = ss(t, 2.45, 2.75)
    sw = 1 - ss(t, 1.45, 1.75)
    yaw = 14 * math.sin(t * 2.6) * sw + 4 * dn
    you = dict(root=root, yaw=yaw, lean=-4 * sw + 5 * dn, crouch=0.02, helmet=0, beard=0, head=(-6 * sw + 12 * dn * (1 - sad) - 2 * sad, 12 * math.sin(t * 2.6) * sw, 5 * sw - 9 * sad), look=(0.5 * math.sin(t * 2.6) * sw, -0.75 * dn * (1 - sad)), lid=0.12 + 0.34 * sad + blink(t, (0.85, 2.38)), brow=(0.7 * sw + 0.3 * dn - 0.2 * sad, -0.3 * sw - 0.7 * sad), mouth={"grin": sw, "smile": dn * (1 - sad), "worry": sad}, shrug=0.0)  # fmt: skip
    can = I + V((-0.10, -0.33, 1.06))
    hR = K.mix(rel(root, yaw, -0.62, 0.22, 1.32 + 0.05 * math.sin(t * 5)), can + V((-0.075, 0.03, 0.05)), dn)
    hL = K.mix(rel(root, yaw, 0.62, 0.22, 1.32 - 0.05 * math.sin(t * 5)), can + V((0.17, 0.0, 0.20 + 0.05 * bump(t, 2.15, 0.15))), dn)
    you["hands"] = {"R": (hR, (-0.8, 0.4, -0.7), (-0.5, -0.5, 0.3) if dn < 0.5 else (0.5, -0.9, 0.0), None), "L": (hL, (0.8, 0.4, -0.7), (0.5, -0.5, 0.3) if dn < 0.5 else (-0.7, -0.6, -0.2), None)}
    you["grip"] = {"R": "open" if dn < 0.5 else "grip", "L": "open" if dn < 0.5 else "point"}
    pop = max(0, t - 2.2)
    br = [(can + V((0.03 * math.sin(pop * 2 + i * 2) + (0.10, 0.22, -0.02)[i] * pop, -0.05 * pop, 0.12 + (0.20, 0.13, 0.05)[i] * pop - 0.04 * pop * pop)), (pop * (1.1 + i), pop * 0.8, i)) for i in range(3)] if t > 1.9 else None
    cam = K.mix(I + V((0.50, -2.85, 1.42)), I + V((0.16, -1.95, 1.50)), ss(t, 1.35, 2.3))
    return dict(cam=(cam, K.mix(I + V((0.05, 0.5, 1.22)), I + V((0.02, 0.3, 1.42)), ss(t, 1.35, 2.3)), 24, 3.2, root + V((0, -0.15, 1.5))), you=you, open=(can, (0, 0, -0.2)) if t > 1.6 else None, broc=br, lights=dict(sun=2.4, sdir=(0.55, 0.75, 0.55), lamp=60, ikey=150, char=24, fill=0))  # fmt: skip


def s2(t, d):  # a little jump
    c = CUTS_IN[2][0]
    if t < c:
        u = max(0, t - JUMP)
        cr = 0.24 * ss(t, 0.08, 0.34) * (1 - ss(t, JUMP - 0.05, JUMP + 0.08))
        z = 2.7 * u - 0.28 * u * u
        root = V((0.05, 0, z))
        fl = math.sin(t * 15)
        joy = 1 - ss(t, 1.0, 1.2)
        you = dict(root=root, yaw=8, lean=14 * (cr / 0.24) - 3, crouch=cr, beard=0, head=(-8 + 16 * ss(t, 0.95, 1.2), 0, 5), look=(0, -0.8 * (1 - joy)), lid=0.08, wide=1 - joy, brow=(0.8, -0.2 - 0.6 * (1 - joy)), mouth={"laugh": joy, "o": 1 - joy})
        sp = ss(t, JUMP, JUMP + 0.2)
        you["hands"] = {s: (K.mix(rel(root, 8, k * 0.34, -0.20, 0.92), rel(root, 8, k * (0.56 + 0.03 * fl), 0.05, 1.62 + 0.17 * fl * (1 - joy) + 0.08), sp), (k, 0.0, -0.5), (k * 0.5, -0.2, 0.8), None) for s, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
        if u > 0:
            you["feet"] = {s: (root + V((k * 0.15, 0.10 * math.sin(t * 9 + k), 0.03 + 0.05 * k * math.sin(t * 9))), 34) for s, k in SIDES}
        cam = V((0.55, -3.3, 0.85)) + V((0, 0, 0.35 * ss(t, 0.6, c)))
        return dict(cam=(cam, V((0.0, 0.4, 1.45 + 1.25 * ss(t, JUMP + 0.1, c))), 23, 5.0, root + V((0, 0, 1.4))), you=you, lights=OUT, dust=(V((0.05, -0.05, 0.05)), 0.42 + 0.5 * u, 0.9 * bump(t, JUMP + 0.14, 0.34)), ground=dict(prints=[(-0.10, 0, 0), (0.20, 0, 6)] if t > JUMP else []))  # fmt: skip
    u = t - c
    root = V((0, 0, 9.4 - 0.34 * u))
    b = max((1 - abs(t - q) / 0.11 for q in CLONK), default=0)
    b = K.clamp(b)
    late = ss(t, CLONK[2] + 0.05, CLONK[2] + 0.2)
    ro = 5 * math.sin(u * 1.7)
    you = dict(root=root, yaw=-14 + 6 * u, lean=6, roll=ro, crouch=0.40, knees=0.75, beard=0, head=(4 - 4 * late + 3 * b, 4, -4 * late), look=(-0.25 * (1 - late), -0.35 * (1 - late)), lid=0.16 + 0.32 * late + blink(t, (1.62,)), brow=(0.5, -0.5 * late), mouth={"o": (1 - late) * (1 - 0.6 * b), "worry": late, "smile": 0})  # fmt: skip
    yw = you["yaw"]
    you["feet"] = {s: (rel(root, yw, -k * 0.16, 0.34, 0.30 + 0.03 * k), 22) for s, k in SIDES}  # legs crossed in the air
    hd = rel(root, yw, 0.02, 0.0, 1.22)
    a = rel(root, yw, -0.12, 0.44, 1.22)
    f = rel(root, yw, -0.24, 0.46, 0.98)
    hR = K.mix(f, a, b)
    dl = (0.25, -0.3, 1)
    you["hands"] = {"R": (hR, (-0.9, 0.2, -0.5), dl, None), "L": (rel(root, yw, 0.18, 0.37, 0.78), (0.8, 0.3, -0.6), (-0.4, -0.8, 0.2), None)}
    you["grip"] = {"R": "grip", "L": "grip"}
    can = rel(root, yw, 0.10, 0.44, 0.74)
    cam = root + V((0.35 - 0.25 * u, -2.95, 1.75))
    _ = hd
    return dict(cam=(cam, root + V((0.05, 0.6, 0.72)), 24, 5.6, root + V((0, -0.2, 1.0))), you=you, open=(can, (0.1, 0.1, 0)), broc=[(can + V((0, 0, 0.125)), (0, 0, 0.5)), None, None], spoon=(hR + V((0.03, -0.045, 0.02)), (0.35 - 0.15 * b, 0.12 + 0.25 * b, 0)), lights=dict(OUT, fill=0, char=26))  # fmt: skip


LINE3 = [(2.6, -0.02), (-2.6, -0.02)]


def s3(t, d):  # the neighbour: excuse me, your foot
    c = CUTS_IN[3][0]
    if t < c:
        # rolls in, bumps, backs off, bumps again, and passes under the lifted boot
        x = K.keys(t, [(0.0, 1.95), (0.72, 0.60), (0.92, 0.80), (1.08, 0.60), (1.30, 0.80), (1.62, 0.78), (2.35, -0.72)])
        hit = max(bump(t, 0.74, 0.12), bump(t, 1.10, 0.12))
        lift = ss(t, 1.36, 1.62)
        root = V((0.30, 0.20, 0))
        yaw = 0
        ft = V((0.16, -0.06, 0)) + V((0.02, -0.10, 0.34)) * lift
        you = dict(root=root + V((0.05 * lift, 0, 0)), yaw=yaw, lean=8 + 5 * lift, roll=5 * lift, beard=0, head=(20 - 2 * lift, 12 * ss(t, 0.3, 0.7), -6), look=(0.15 - 0.35 * ss(t, 1.6, 2.3), -0.85), lid=0.12 + blink(t, (0.98,)), wide=0.7 * ss(t, 0.7, 0.8), brow=(0.8, -0.3), mouth={"o": 1 - lift, "smile": lift}, crouch=0.0)  # fmt: skip
        you["feet"] = {"R": (ft, -14 * lift), "L": (V((0.50, 0.24, 0)), 0)}
        you["hands"] = {s: (rel(root, yaw, k * (0.42 + 0.30 * lift), 0.08, 1.02 + 0.34 * lift), (k, 0.2, -0.5), (k * 0.8, -0.2, -0.1), None) for s, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
        ang = ss(t, 0.76, 0.9)
        bot = dict(at=V((x, -0.05, 0)), yaw=-90 + 34 * ss(t, 1.18, 1.34) * (1 - ss(t, 1.55, 1.75)), pitch=-5 * hit, spin=-t * 15, brow=26 * ang * (1 - ss(t, 1.62, 1.8)), lid=0.42 * ang * (1 - ss(t, 1.62, 1.8)), up=0.9 * ss(t, 1.16, 1.3) * (1 - ss(t, 1.6, 1.8)), happy=1 if t > 1.72 else 0, look=0.0)
        far = K.keys(t, [(0.0, 0.65), (0.72, 2.0), (1.62, 2.0), (2.35, 3.32)])
        cam = K.mix(V((0.28, -2.55, 0.50)), V((0.02, -2.30, 0.46)), ss(t, 0, c))
        return dict(cam=(cam, V((0.16, 0.1, K.mix(0.72, 0.80, ss(t, 0.7, 1.2)))), 21, 4.5, V((x * 0.4, -0.2, 0.5))), you=you, bot=bot, lights=OUT, dust2=(V((x - 0.30, -0.28, 0.05)), 0.17, 0.75), ground=dict(sweeps=[(LINE3, far, 0.60)]))  # fmt: skip
    u = t - c
    y = -0.6 + 1.7 * u
    bot = dict(at=V((0.10 + 0.05 * math.sin(3 * u), y, 0)), yaw=180 + 3 * math.sin(3 * u), spin=-t * 15, bag=1.05 + 0.04 * math.sin(t * 9))
    cam = V((0.42, -2.5, 0.86)) + V((0, 0.25, 0.34)) * u
    return dict(cam=(cam, V((-0.4, 9, 2.4 + 0.5 * u)), 23, 6.3, bot["at"] + V((0, 0, 0.2))), bot=bot, lights=OUT, dust2=(bot["at"] + V((0.0, 0.42, 0.06)), 0.22, 0.75), ground=dict(sweeps=[(LINE3B, y + 4.6, 0.60)]))  # fmt: skip


LINE3B = [(0.10, -4.6), (0.10, 4.6)]


def s4(t, d):  # a football that goes round the Moon
    root = V((0.52, 0.0, 0))
    yaw = -62
    back = ss(t, 0.35, 0.62) - ss(t, KICK - 0.10, KICK + 0.02)
    kick = ss(t, KICK - 0.10, KICK + 0.02) - ss(t, KICK + 0.25, KICK + 0.6)
    look = ss(t, 1.10, 1.35) * (1 - ss(t, BONK, BONK + 0.05))
    hit = max(0, t - BONK)
    e = ss(hit, 0, 0.12)
    fx = 0.95 * hit
    p = root + V((-fx, -0.05 * fx, 0.55 * hit - 0.42 * hit * hit if hit else 0))
    you = dict(root=p, yaw=yaw, lean=10 * back - 14 * kick + 46 * e * ss(hit, 0, 0.5), beard=1, head=(-2 - 8 * look + 24 * e * math.exp(-hit * 2), 6 * look, 8 * e), look=(0.1, 0.35 * look), lid=0.10 + 0.25 * look + blink(t, (1.75,)), squint=0.4 * look, wide=e, brow=(0.2 + 0.4 * look + 0.6 * e, 0.6 * (1 - look) * (1 - e) - 0.8 * e), mouth={"grin": (1 - look) * (1 - e) * (1 - back), "smirk": back, "o": look * (1 - e), "eek": e}, twist=16 * kick - 10 * back)  # fmt: skip
    g = V((0.10, -0.12, 0))
    fr = K.mix(K.mix(rel(root, yaw, -0.13, 0.0, 0), rel(root, yaw, -0.13, -0.46, 0.30), back), rel(root, yaw, -0.02, 0.62, 0.46), kick)
    you["feet"] = {"L": (rel(p, yaw, 0.13, 0.02, 0), 0), "R": (fr, 40 * back - 20 * kick)} if not hit else {s: (rel(p, yaw, k * 0.13, -0.50 * ss(hit, 0, 0.5), 0.10 + 0.22 * ss(hit, 0, 0.5) + 0.05 * k), 50) for s, k in SIDES}
    vis = rel(p, yaw, 0.20, 0.36, 1.82)
    you["hands"] = {"L": (K.mix(rel(p, yaw, 0.50, 0.12 + 0.3 * back, 1.05 + 0.15 * back), vis, look) if not hit else rel(p, yaw, 0.40, 0.62, 1.30), (0.9, 0.2, -0.2), (-1, -0.3, 0.1) if look > 0.5 else None, None), "R": (rel(p, yaw, -0.50, 0.10 - 0.25 * back + 0.2 * kick, 1.10 + 0.1 * kick) if not hit else rel(p, yaw, -0.40, 0.62, 1.25), (-0.9, 0.2, -0.3), None, None)}
    you["grip"] = {"L": "open", "R": "relax" if not hit else "open"}
    b0 = rel(root, yaw, -0.02, 0.58, 0.115)
    k = t - KICK
    if k < 0:
        ball = (b0, (0, 0, 0))
    elif t < BONK - 0.35:
        ball = (b0 + V((-13.0 * k, 26 * k, 7.5 * k - 0.8 * k * k)), (k * 9, k * 4, 0))
    else:
        hp = root + V((0.42, 0.10, 1.68))
        q = t - BONK
        ball = (hp + V((-14 * q, 1.0 * -q, -0.6 * q)), (0, -q * 20, 0)) if q < 0 else (hp + V((1.5 * q, -0.6 * q, 1.9 * q - 0.81 * q * q)), (0, q * 9, q * 3))
    by = K.keys(t, [(0, 55), (KICK, 55), (KICK + 0.25, 205), (1.55, 205), (1.95, 60), (2.3, 70), (2.7, 40)])
    bot = dict(at=V((-0.72, -0.75, 0)), yaw=by, spin=0.6 * math.sin(t * 2), wide=0.6 * bump(t, KICK + 0.3, 0.5) + 0.8 * e, up=0.5, pitch=-6 * bump(t, KICK + 0.2, 0.3), happy=1 if t > BONK + 0.45 else 0, lid=0.1 + blink(t, (1.75,)))
    cam = V((-0.05, -4.05, 1.12)) + shake(t, BONK, 0.03)
    _ = g
    return dict(cam=(cam, V((-0.02, 0.6, 1.24)), 25, 5.0, root + V((0, 0, 1.4))), you=you, bot=bot, ball=ball, lights=dict(OUT, sdir=(0.62, -0.55, 0.52), fill=14, rim=60), dust=(b0 + V((0.05, 0, -0.03)), 0.25 + 0.5 * max(0, k), 1.0 * bump(t, KICK + 0.12, 0.3)))  # fmt: skip


def s5(t, d):  # the longest night: a stove with eyes
    root = I + V((0.22, 0.10, 0))
    arr = ss(t, 1.35, 2.05)
    hot = ss(t, 2.15, 2.75)
    sh = (1 - hot) * 0.010 * math.sin(t * 74)
    yaw = -14 - 8 * hot
    you = sit(root + V((sh, 0, 0)), yaw, 0.70, 0.50)
    lookb = ss(t, 1.4, 1.65)
    you.update(helmet=0, beard=2, lean=20 - 6 * hot, head=(6 + 4 * lookb - 5 * hot, -14 * lookb, 3 * math.sin(t * 74) * (1 - hot) * 0.4 + 7 * hot), look=(-0.5 * lookb, -0.5 * lookb), lid=0.32 + 0.34 * hot + blink(t, (0.8, 2.0)), squint=0.35 * hot, brow=(0.4, -0.8 + 0.6 * hot), mouth={"eek": 1 - hot, "smile": hot}, shrug=0.05 * (1 - hot))  # fmt: skip
    you["hands"] = {s: (K.mix(rel(root, yaw, k * 0.05, 0.32, 0.72) + V((sh, 0, 0)), I + V((-0.27 + 0.13 * k, -0.42 + 0.06 * k, 0.60)), hot), (k, 0.1, -0.6), (-0.4 * k * (1 - hot), -0.6, 0.6 - 0.7 * hot), (0, 0, -1) if hot > 0.5 else None) for s, k in SIDES}
    you["grip"] = {"L": "relax" if hot < 0.5 else "open", "R": "relax" if hot < 0.5 else "open"}
    bx = K.mix(-1.75, -0.34, arr)
    bot = dict(at=I + V((bx, -0.52, 0)), yaw=K.mix(90, 18, ss(t, 1.8, 2.15)), spin=-9 * bx, heat=hot * (0.9 + 0.1 * K.wob(t, 3, 4)), happy=1 if t > 2.55 else 0, up=0.8, look=0.3 * hot, roll=2.5 * math.sin(t * 5) * hot)
    cam = K.mix(I + V((-0.30, -2.75, 0.98)), I + V((-0.16, -2.25, 0.92)), ss(t, 0, d))
    return dict(cam=(cam, I + V((-0.02, 0.2, 0.74)), 25, 2.6, root + V((-0.05, -0.2, 0.9))), you=you, bot=bot, blanket=(root, yaw, sh), lights=dict(sun=0, inight=230, lamp=0, char=8, fill=0, ikey=10, bulb=0), snow=t)  # fmt: skip


def _glyph(ch, x, w=1.02, h=1.5):
    if ch == "O":
        return [(x + w / 2 * math.cos(a), h / 2 * math.sin(a)) for a in [math.pi / 2 + 2 * math.pi * i / 36 for i in range(37)]]
    r = h / 4
    up = [(x + w / 2 * math.cos(math.radians(a)), r + r * math.sin(math.radians(a))) for a in range(35, 271, 12)]
    dn = [(x + w / 2 * math.cos(math.radians(a)), -r + r * math.sin(math.radians(a))) for a in range(90, -146, -12)]
    return up + dn[1:]


SOS = [_glyph("S", -1.55), _glyph("O", 0.0), _glyph("S", 1.55)]


def _snake():
    pts, x, up = [], -2.45, True
    while x < 2.5:
        ys = (-1.0, 1.0) if up else (1.0, -1.0)
        pts += [(x, ys[0]), (x, ys[1])]
        for a in range(30, 180, 30):
            c = math.radians(a)
            pts.append((x + 0.265 * (1 - math.cos(c)), ys[1] + (0.26 if up else -0.26) * math.sin(c)))
        x += 0.53
        up = not up
    return [(-2.45, -4.4)] + pts


SNAKE = _snake()
SNL = sum(math.dist(a, b) for a, b in zip(SNAKE[:-1], SNAKE[1:], strict=True))


def plen(p):
    return sum(math.dist(a, b) for a, b in zip(p[:-1], p[1:], strict=True))


def s6(t, d):  # SOS... swept away
    L2 = plen(SOS[2])
    go = L2 * K.clamp(0.72 + 0.28 * t / 0.75)
    px, py, _ = ease_path(SOS[2], go)
    proud, see = ss(t, 0.92, 1.15), ss(t, 2.05, 2.25)
    root = K.mix(V((px + 0.42, py - 0.10, 0)), V((2.55, -0.75, 0)), ss(t, 0.80, 1.15))
    yaw = K.mix(-70, -28, proud) - 45 * see
    you = dict(root=root, yaw=yaw, lean=18 * (1 - proud) - 4 * proud, crouch=0.05 * (1 - proud), beard=2, head=(6 - 14 * proud, 0, 6 * proud), look=(-0.4, 0.2), lid=0.1, wide=see, brow=(0.8, -0.8 * see), mouth={"smirk": 1 - proud, "laugh": proud * (1 - see), "wow": see})
    tip = V((px, py, -0.02))
    hR = K.mix(rel(root, yaw, -0.16, 0.36, 1.12), rel(root, yaw, -0.34, 0.12, 1.98), proud)
    hR = K.mix(hR, rel(root, yaw, -0.36, 0.05, 1.80), see)
    ax = K.mix((hR - tip).normalized(), V((0.12, 0, 1)), proud)
    hL = K.mix(rel(root, yaw, 0.10, 0.42, 0.90), rel(root, yaw, 0.42, 0.10, 1.95), proud)
    hL = K.mix(hL, rel(root, yaw, 0.33, 0.04, 1.80), see)
    you["hands"] = {"R": (hR, (-0.9, 0.2, -0.3), (0.2, -0.6, 0.6), None), "L": (hL, (0.9, 0.2, -0.3), (0, -0.2, 1) if proud > 0.5 else None, None)}
    you["grip"] = {"R": "grip", "L": "open" if proud > 0.5 else "grip"}
    u = K.clamp((t - 0.55) / (d - 0.72))
    s = SNL * u
    x, y, _h = ease_path(SNAKE, s)
    x2, y2, h2 = ease_path(SNAKE, min(SNL, s + 0.22))
    x1, y1, _h = ease_path(SNAKE, max(0, s - 0.10))
    yb = math.degrees(math.atan2(x2 - x1, -(y2 - y1))) if u < 1 else 0
    bot = dict(at=V((x, y, 0)), yaw=yb, spin=-t * 22, happy=1 if u > 0.4 else 0, bag=1.1)
    cam = K.mix(V((0.55, -4.7, 5.6)), V((0.65, -4.4, 5.1)), ss(t, 0, d))
    gr = dict(grooves=[(SOS[0], 0.27, 0.10, 99), (SOS[1], 0.27, 0.10, 99), (SOS[2], 0.27, 0.10, round(go, 3))], sweeps=[(SNAKE, round(s, 3), 0.60)] if s > 0 else [], prints=[])
    return dict(cam=(cam, V((0.50, 0.30, 0.10)), 22.5, 7.0, V((0.3, 0, 0.3))), you=you, bot=bot, pole=(hR, ax), lights=dict(OUT, sdir=(0.85, 0.35, 0.36), fill=60), ground=gr, dust2=(V((x1, y1, 0.08)), 0.26, 0.8 * (0 < u < 1)))  # fmt: skip


LINE7 = [(0.0, 5.0), (0.0, -5.0)]
R7 = 17.0
MOUTH = [(R7 * x, R7 * y) for x, y in G.FACE[3]]
REST7 = [[(R7 * x, R7 * y) for x, y in q] for i, q in enumerate(G.FACE) if i != 3]


def s7(t, d):  # riding the robot with a tin on a line
    c = CUTS_IN[7][0]
    if t < c:
        y = 2.3 - 2.7 * t
        at = V((0.10 * math.sin(t * 4), y, 0))
        bob = 0.012 * math.sin(t * 33)
        root = at + V((0, 0.02, 0.235 + bob))
        lau = 0.5 + 0.5 * math.sin(t * 15)
        you = dict(root=root, yaw=0, crouch=0.30, lean=10, roll=5 * math.sin(t * 4), knees=0.5, beard=3, head=(-8, 0, 5 * math.sin(t * 5)), look=(0, 0.1), lid=0.14, brow=(0.9, 0.2), mouth={"laugh": 1}, feet={s: (root + V((k * 0.155, 0.02, 0)), 0, k * 24) for s, k in SIDES})
        hR, hL = rel(root, 0, -0.13, 0.42, 0.98), rel(root, 0, 0.08, 0.26, 0.90)
        ax = V((0.10, -0.74, 0.55)).normalized()
        you["hands"] = {"R": (hR, (-0.9, 0.3, -0.5), (0.3, -0.7, 0.2), None), "L": (hL, (0.9, 0.3, -0.5), (-0.4, -0.8, 0.2), None)}
        you["grip"] = {"R": "grip", "L": "grip"}
        tip = hR + ax * 1.0
        sw = V((0.10 * math.sin(t * 6), 0.05 * math.sin(t * 7), 0))
        cb = V((tip.x + sw.x, tip.y + sw.y, at.z + 0.42))
        bot = dict(at=at, yaw=6 * math.cos(t * 4), pitch=3 * math.sin(t * 33) * 0.4, spin=-t * 26, wide=0.9, up=1.0, lid=0, bag=1.25)
        _ = lau
        cam = V((1.62, y - 2.75, 0.80))
        return dict(cam=(cam, V((-0.02, y - 0.38, 0.98)), 22, 4.0, at + V((0, -0.2, 0.8))), you=you, bot=bot, pole=(hR, ax), bait=(tip, cb), broc=[(cb + V((0, 0, 0.12)), (0, 0, t)), None, None], lights=OUT, dust=(at + V((0, 0.95, 0.14)), 0.62, 1.1), ground=dict(sweeps=[(LINE7, 5.0 - y, 0.60)]))  # fmt: skip
    u = (t - c) / (d - c)
    L = plen(MOUTH)
    s = L * K.clamp(0.30 + 0.70 * ss(u, -0.35, 0.86))
    x, y, h = ease_path(MOUTH, s)
    at = F0 + V((x, y, 0))
    root = at + V((0, 0, 0.60))
    bot = dict(at=at, yaw=h, spin=-t * 26, bag=1.3, s=3.4)
    cam = F0 + K.mix(V((0, -7.0, 29.0)), V((0, -8.0, 34.0)), ss(u, 0, 1))
    _ = root
    return dict(cam=(cam, F0 + V((0, -1.6, 0)), 25, 16, F0), bot=bot, lights=dict(OUT, sun=5.2, sdir=(0.75, 0.55, 0.42), fill=0, char=0), field=dict(sweeps=[(q, 999, 1.75) for q in REST7] + [(MOUTH, round(s, 3), 1.75)]), dust=(at + V((-math.sin(math.radians(h)) * 1.0, math.cos(math.radians(h)) * 1.6, 0.5)), 1.5, 0.8 * (u < 0.86)))  # fmt: skip


def s8(t, d):  # a garden on the Earth
    c = CUTS_IN[8][0]
    gk = dict(sun=0, gkey=1500, gwarm=70, char=16, fill=0)
    if t < c:
        root = T + V((0.10, -0.68, 0.335))
        up = ss(t, 0.62, 0.86)
        kid = dict(root=root, yaw=158 - 40 * up, lean=15 - 17 * up, crouch=0.10 * (1 - up), head=(-8 - 14 * up, -6 + 10 * up, 6), look=(0.1, 0.5 * up), lid=(0.1 + 0.8 * (1 - up), 0.1), wide=up, brow=(1.0 * up, -0.2), mouth={"smile": 1 - up, "wow": up})
        kid["hands"] = {"R": (T + V((0.36, -0.22, 1.16)), (-0.8, 0.3, -0.5), None, None), "L": (K.mix(T + V((0.18, -0.34, 1.10)), root + V((-0.20, 0.16, 0.86)), up), (0.8, 0.3, -0.5), None, None)}
        kid["grip"] = {"R": "relax", "L": "relax" if up < 0.5 else "open"}
        cam = T + V((-1.35, -2.15, 0.86))
        return dict(cam=(cam, T + V((0.42, 0.9, 1.66)), 21, 3.2, root + V((0, 0, 0.9))), kid=kid, tele=1, lights=gk, moon=0.85)  # fmt: skip
    u = t - c
    cam = T + V((0.4, 0.4, 1.3))
    m = T + V((9, 95, 60))
    tg = m + V((1.0 - 1.4 * u, 0, 0.6 + 0.8 * u))
    return dict(cam=(cam, tg, 50 + 9 * ss(u, 0, 1.2), 16, m), lights=dict(sun=0, char=0, fill=0), moon=1.0, scope=1)


def s9(t, d):  # they are coming! ... and what is this?
    c = CUTS_IN[9][0]
    if t < c:
        z = 5.2 * (1 - ss(t, -0.6, 1.25)) ** 1.6
        rk = dict(at=V((2.3, 11.5, z)), fire=1 - ss(t, 1.25, 1.4), light=2600 * (1 - ss(t, 1.25, 1.4)))
        hp = 0.30 * abs(math.sin(math.pi * K.clamp((t - 0.10) / 1.5) * 2))
        root = V((-0.35, 0.1, hp))
        yaw = 168 - 150 * ss(t, 0.85, 1.12)
        w = math.sin(t * 13)
        you = dict(root=root, yaw=yaw, lean=-3, beard=3, head=(-12, 0, 5 * w), look=(0, 0.2), lid=0.05, wide=0.4, brow=(1, -0.1), mouth={"laugh": 1})
        you["hands"] = {s: (rel(root, yaw, k * (0.42 + 0.10 * w * k), 0.08, 1.98), (k, 0.1, -0.2), (0.3 * w, -0.1, 1), None) for s, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
        you["feet"] = {s: (root + V((k * 0.14, -0.06 * k, 0)), 26 * (hp > 0.03)) for s, k in SIDES}
        cam = V((0.45, -3.3, 1.12)) + V((0.006 * math.sin(t * 61), 0, 0.007 * math.sin(t * 73))) * (1 - ss(t, 1.2, 1.5))
        bot = dict(at=V((0.80 - 0.16 * t, -0.95 - 0.25 * t, 0)), yaw=-34 + 8 * math.sin(t * 5), spin=-t * 15, bag=1.3, happy=1)
        return dict(cam=(cam, V((0.30, 1.5, 1.72)), 21, 5.0, root + V((0, 0, 1.4))), you=you, bot=bot, rocket=rk, lights=OUT, dust=(V((2.3, 10.9, 0.6)), 2.4 + 0.9 * ss(t, 0, 1.2), 1.5 * ss(t, 0.0, 0.4) * (1 - 0.7 * ss(t, 1.3, 1.75))), ground=dict(prints=PR9))  # fmt: skip
    u = t - c
    e = d - c
    k = ss(u, 0.05, 0.75)
    a = 0.4 + 7.4 * K.clamp(u / 0.85)
    of = ss(u, 0.80, 1.15)
    at = K.mix(V((0.45 * math.cos(a), 0.05 + 0.45 * math.sin(a), 0)), V((-1.02, -0.36, 0)), of)
    bot = dict(at=at, yaw=K.mix(math.degrees(a) + 180, 472, of), spin=-t * 24 * (1 - of), wide=of, up=0.2 * of, bag=1.3, lid=blink(u, (1.35,)))
    root = V((0.30, 1.42, 0))
    pk = ss(u, 0.75, 1.1)
    you = dict(root=root, yaw=8, lean=10 + 18 * pk, crouch=0.10 * pk, beard=3, head=(10 + 12 * pk, 0, 6), look=(0, -0.8), lid=0.05, wide=pk, brow=(1.0, -0.4), mouth={"smile": 1 - pk, "o": pk})
    you["hands"] = {s: (rel(root, 8, q * 0.24, 0.24 + 0.05 * pk, 0.72 - 0.06 * pk), (q, 0.0, -0.3), None, None) for s, q in SIDES}
    you["grip"] = {"L": "relax", "R": "relax"}
    li = ss(u, 0.95, 1.4)
    cam = K.mix(V((0.25, -2.35, 1.95)), V((0.18, -1.95, 1.72)), ss(u, 0, e))
    return dict(cam=(cam, V((0.02, 0.45, 0.42)), 22, 4.0, V((0, 0.1, 0.1))), you=you, bot=bot, rocket=dict(at=V((2.3, 11.5, 0)), fire=0, light=0, door=ss(u, 0.2, 1.2)), hatch=dict(at=V((0, 0.05, K.mix(-0.34, -0.085, ss(u, 0.12, 0.85)))), glow=li, shut=1), lights=dict(OUT, sun=4.2), dust2=(at + V((0, 0, 0.1)), 0.40, 1.0 * (1 - of)), ground=dict(flat=(0.0, 0.05, 0.92, round(k, 3), 0.075), prints=PR9))  # fmt: skip


PR9 = [(0.9 - 0.22 * (i % 2), 2.6 + 0.6 * i, 200) for i in range(7)]


def s10(t, d):  # the rocket, or the door?
    kn = max((bump(t, a, 0.10) for a in KNOCKS), default=0)
    lr, lh, lc = ss(t, 0.18, 0.42) - ss(t, 0.95, 1.2), ss(t, 0.95, 1.2) - ss(t, 2.12, 2.32), ss(t, 2.12, 2.32)
    root = V((0.34, 1.30, 0.05 * bump(t, KNOCKS[0] + 0.05, 0.2)))
    you = dict(root=root, yaw=16 + 26 * lr - 12 * lh, lean=4 + 8 * lh, beard=3, crouch=0.05 * lh, head=(-4 * lr + 16 * lh, 62 * lr - 6 * lh, 6 * lc), look=(0.6 * lr, -0.7 * lh), lid=0.08 + blink(t, (0.98, 2.2)), wide=0.3 + 0.7 * kn, brow=(0.9, -0.5 + 0.3 * lc), mouth={"o": (1 - lc) * (1 - kn), "eek": kn * (1 - lc), "smirk": lc}, shrug=0.05 * lc)  # fmt: skip
    yw = you["yaw"]
    you["hands"] = {
        "L": (K.mix(rel(root, yw, 0.36, 0.10, 0.95), rel(root, yw, 0.56, 0.20, 1.34), lc), (0.9, 0.1, -0.5), (0.7, -0.3, 0.4), (0, 0, 1)),
        "R": (K.mix(rel(root, yw, -0.36, 0.10, 0.95), rel(root, yw, -0.56, 0.20, 1.34), lc), (-0.9, 0.1, -0.5), (-0.7, -0.3, 0.4), (0, 0, 1)),
    }
    you["grip"] = {"L": "open" if lc > 0.5 else "relax", "R": "open" if lc > 0.5 else "relax"}
    hide = ss(t, KNOCKS[0], KNOCKS[0] + 0.4)
    bot = dict(at=K.mix(V((-1.00, -0.10, 0)), V((-0.72, 0.95, 0)), hide), yaw=K.mix(80, 42, hide), wide=0.6 + 0.4 * kn, up=0.1, bag=1.3, pitch=4 * math.sin(t * 60) * 0.3 * hide, spin=0, look=0.2)
    ig = ss(t, 2.05, 2.25)
    cam = K.mix(V((-0.12, -2.55, 1.10)), V((-0.06, -2.30, 1.02)), ss(t, 0, d)) + sum((shake(t, a, 0.018) for a in KNOCKS), V((0, 0, 0)))
    return dict(cam=(cam, V((0.14, 1.2, 1.12)), 21, 4.5, K.mix(V((0.1, 0.1, 0.1)), root + V((0, 0, 1.4)), 0.55 + 0.35 * lc)), you=you, bot=bot, rocket=dict(at=V((2.5, 9.0, 0)), fire=ig * 0.45, light=1500 * ig, door=1), hatch=dict(at=V((0, 0.05, -0.085 + 0.0)), glow=0.55 + 0.45 * math.sin(t * 5) ** 2 + 0.8 * kn, jump=0.055 * kn, turn=-1.3 * ss(t, 1.95, 2.7)), lights=dict(OUT, sun=4.2), dust=(V((2.5, 8.6, 0.5)), 1.8, 1.1 * ig), dust2=(V((0, 0.05, 0.1)), 0.55, 0.6 * kn), ground=dict(flat=(0.0, 0.05, 0.92, 1.0, 0.075), prints=PR9 + [(0.20, 1.30, 10), (0.47, 1.30, -8)]))  # fmt: skip


FN = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]
GROUND = {}


def before(r):
    def go(f):
        g, q = GROUND.get(f, (None, None))
        if q is None:
            r["patch"].set(g or {})
        else:
            r["field"].set(q)

    return go


def animate(r, who, cam, only=None):
    B = K.Bake()
    you, kid, bot = who["you"], who["kid"], r["bot"]
    cuts = set()
    vis = lambda o, f, on: B.put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
    P0 = dict(root=FAR, yaw=0)
    rk, ha = r["rocket"], r["hatch"]
    for i, (a, n) in enumerate(SHOTS):
        cuts.add(a + n)
        for q in CUTS_IN.get(i, ()):
            cuts.add(a + math.ceil(q * FPS - 1e-6))
        if only and i not in only:
            continue
        for j in range(n):
            f, t = a + j + 1, j / FPS
            s = FN[i](t, n / FPS)
            GROUND[f] = (s.get("ground"), s.get("field"))
            loc, tgt, lens, fstop, foc = s["cam"]
            ST.aim(B, cam, f, loc, tgt, lens, fstop, foc, 0.004, FPS)
            for p, key in ((you, "you"), (kid, "kid")):
                st = s.get(key) or P0
                p.pose(B, f, {**st})
                if p is you:
                    p.extras(B, f, st)
            bot.pose(B, f, s.get("bot") or dict(at=FAR))
            R_ = s.get("rocket") or dict(at=FAR, fire=0, light=0)
            B.put(rk["root"], "location", f, R_["at"])
            fi = R_["fire"] * (1 + 0.12 * math.sin(t * 80) + 0.08 * math.sin(t * 131))
            B.put(rk["fire"], "scale", f, (max(0.01, fi),) * 2 + (max(0.01, fi * (1.05 + 0.1 * math.sin(t * 97))),))
            for o in rk["fires"]:
                vis(o, f, fi > 0.02)
            B.put(rk["flight"].data, "energy", f, R_["light"])
            dr = R_.get("door", 0)
            B.put(rk["door"], "rotation_euler", f, (0, 0, -math.radians(118) * dr))
            vis(rk["dlight"], f, dr > 0.02)
            for o in rk["ladder"].children:
                vis(o, f, dr > 0.3)
            H = s.get("hatch")
            B.put(ha["root"], "location", f, H["at"] if H else FAR)
            H = H or {}
            B.put(ha["lid"], "location", f, (0, 0, H.get("jump", 0)))
            B.put(ha["lid"], "rotation_euler", f, (H.get("jump", 0) * 0.9, 0, 0))
            B.put(ha["wheel"], "rotation_euler", f, (0, 0, H.get("turn", 0)))
            B.put(ha["glow"].node_tree, 'nodes["Emission"].inputs[1].default_value', f, 16 * H.get("glow", 0))
            B.put(ha["light"].data, "energy", f, 20 * H.get("glow", 0))
            for nm in ("phone", "spoon", "ball", "open"):
                q = s.get(nm)
                if nm == "open" and s.get("bait"):
                    continue
                B.put(r[nm], "location", f, q[0] if q else FAR)
                B.put(r[nm], "rotation_euler", f, q[1] if q else (0, 0, 0))
            q = s.get("pole")
            B.put(r["pole"], "location", f, q[0] if q else FAR)
            B.put(r["pole"], "rotation_euler", f, V(q[1]).to_track_quat("Z", "Y").to_euler() if q else (0, 0, 0))
            q = s.get("bait")
            B.put(r["string"], "location", f, q[0] if q else FAR)
            if q:
                v = V(q[1]) + V((0, 0, 0.13)) - V(q[0])
                B.put(r["string"], "scale", f, (1, 1, v.length))
                B.put(r["string"], "rotation_euler", f, (-v).to_track_quat("Z", "Y").to_euler())
                B.put(r["open"], "location", f, q[1])
                B.put(r["open"], "rotation_euler", f, (0.2 * math.sin(t * 6), 0, 0.4 * math.sin(t * 5)))
            else:
                B.put(r["string"], "scale", f, (1, 1, 1))
                B.put(r["string"], "rotation_euler", f, (0, 0, 0))
            bq = s.get("broc") or (None, None, None)
            for o, q in zip(r["broc"], bq, strict=True):
                B.put(o, "location", f, q[0] if q else FAR)
                B.put(o, "rotation_euler", f, q[1] if q else (0, 0, 0))
            q = s.get("blanket")
            B.put(r["blanket"], "location", f, V(q[0]) + V((q[2], 0, 0)) if q else FAR)
            B.put(r["blanket"], "rotation_euler", f, (0, 0, math.radians(q[1])) if q else (0, 0, 0))
            BL.cloud(B, r["puffs"], f, t, s.get("dust"), FAR)
            BL.cloud(B, r["puffs2"], f, t, s.get("dust2"), FAR)
            # lamps
            L = s["lights"]
            B.put(r["sun"].data, "energy", f, L.get("sun", 0))
            B.put(r["sun"], "rotation_euler", f, V(L.get("sdir", (0.8, 0.4, 0.45))).to_track_quat("Z", "Y").to_euler())
            for nm, dv in (("fill", 0), ("rim", 0), ("lamp", 0), ("ikey", 0), ("inight", 0), ("gkey", 0), ("gwarm", 0)):
                B.put(r[nm].data, "energy", f, L.get(nm, dv))
            B.put(r["in"]["bulb"].node_tree, 'nodes["Emission"].inputs[1].default_value', f, L.get("bulb", 8))
            on = s.get("scope") or s.get("kid")
            vis(r["moon"], f, bool(on))
            for o in (*r["earth"], r["far"]):
                vis(o, f, not on)
            c = (V(loc) - V(foc)).normalized()
            B.put(r["char"], "location", f, V(foc) + c * 1.3 + V((-c.y, c.x, 0)) * -0.7 + V((0, 0, 0.7)))
            B.put(r["char"], "rotation_euler", f, (c * 1.3 + V((-c.y, c.x, 0)) * -0.7 + V((0, 0, 0.7))).to_track_quat("Z", "Y").to_euler())
            B.put(r["char"].data, "energy", f, L.get("char", 5))
    B.write(cuts)


_ = talk, walk
