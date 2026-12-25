"""The eleven beats of "100 días en una isla desierta"."""

from __future__ import annotations

import json
import math
from pathlib import Path

from film3d.bunker.shots import SIDES, rel, shake
from film3d.escondite.shots import blink, walk
from film3d.isla import cast as C
from film3d.isla import island as G
from film3d.lib import build as BL
from film3d.lib import kit as K
from film3d.lib import studio as ST

V, ss, FAR, on = K.V, K.ss, G.FAR, G.on
FPS = 24
LEN = json.loads((Path(__file__).parent / "vo/len.json").read_text())
PAD = [0.40, 0.45, 0.62, 0.55, 0.62, 0.45, 0.70, 0.55, 0.65, 0.50, 1.15]
SHOTS, _t = [], 0.0
for _l, _p in zip(LEN, PAD, strict=True):
    _n = round((_l + _p) * FPS)
    SHOTS.append((round(_t * FPS), _n))
    _t += _n / FPS
FRAMES = sum(n for _, n in SHOTS)
CUTS_IN = {0: (2.05,), 2: (2.20, 3.36), 3: (1.18,), 4: (2.32,), 6: (2.05,), 7: (1.95,), 9: (1.55,), 10: (2.55,)}
Z3 = (0, 0, 0)
STEAL = (0.95, 1.50)  # the crab leaves its shell, the crab is in the boot
SMASH, BUTT, CLIC = 1.62, 2.86, 3.86
RUMBLE = 1.75

DAY = dict(sun=4.0, sdir=(-0.55, -0.62, 0.72), scol=(1.0, 0.93, 0.80), sky=0.85, tint=(1.0, 1.0, 1.0), char=8, fill=10)
HAT = {**DAY, "char": 16, "fill": 45}  # some light under the brim
STORM = dict(sun=0.0, sdir=(-0.2, -0.6, 0.8), scol=(0.75, 0.85, 1.0), sky=0.42, tint=(0.50, 0.62, 0.78), char=16, fill=70, storm=1)
NIGHT = dict(sun=1.5, sdir=(0.55, -0.55, 0.62), scol=(0.60, 0.74, 1.0), sky=0.085, tint=(0.35, 0.50, 1.0), char=6, fill=16, stars=1, blue=150)


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


def seat(p, yaw, low=0.66, reach=0.50):
    """Sitting on the sand."""
    return dict(root=p, yaw=yaw, crouch=low, knees=0.3, feet={s: (rel(p, yaw, k * 0.16, reach, 0.02), -28) for s, k in SIDES})


def s0(t, d):  # a very small island in a very big sea
    c = CUTS_IN[0][0]
    if t < c:
        u = ss(t, -0.5, c + 0.4)
        p = on(0.35, -1.3)
        you = dict(root=p, yaw=-4 + 34 * math.sin(t * 2.0), lean=-3, head=(-8, 22 * math.sin(t * 2.0), 0), hands={s: (rel(p, 0, k * (0.62), 0.10, 1.30 + 0.05 * math.sin(t * 5 + k)), (k, 0.2, -0.6), (k * 0.8, -0.2, 0.3), (0, 0, 1)) for s, k in SIDES}, grip={"L": "open", "R": "open"}, mouth={"o": 1}, wide=1, brow=(1, -0.5))
        return dict(cam=(K.mix(V((3.5, -27, 17.5)), V((1.0, -11.5, 5.2)), u), K.mix(V((0, 1.0, 0.6)), V((0, 0, 1.75)), u), 22, 9.0, V((0, -0.5, 1))), you=you, crab=dict(at=on(1.25, -1.9), yaw=30), sea=dict(amp=1.0), lights=DAY)
    p = on(0.05, -1.05)
    tr, cr = ss(t, 2.45, 2.75) * (1 - ss(t, 3.0, 3.2)), ss(t, 3.05, 3.3)
    en = ss(t, 3.95, 4.1)
    you = dict(root=p, yaw=26 * tr - 30 * cr + 22 * en, lean=2 + 12 * cr * (1 - en), head=(-14 * tr + 24 * cr * (1 - en), 32 * tr - 24 * cr * (1 - en), 4 * tr), look=(0.6 * tr - 0.6 * cr * (1 - en), 0.4 * tr - 0.7 * cr * (1 - en)), lid=0.08 + blink(t, (2.2, 3.85)), wide=0.4 + 0.6 * en, brow=(0.6 + 0.4 * en, -0.7), mouth={"worry": 1 - en, "eek": en})
    you["hands"] = {"L": (K.mix(rel(p, 0, 0.30, 0.10, 0.80), rel(p, 0, 0.13, 0.12, 1.52), en), (0.9, 0.2, -0.4), K.mix(V((0.2, -0.3, -1)), V((-0.2, 0, 1)), en), (0, 1, 0) if en > 0.5 else None), "R": (K.mix(rel(p, 0, -0.30, 0.10, 0.80), rel(p, 0, -0.13, 0.12, 1.52), en), (-0.9, 0.2, -0.4), K.mix(V((-0.2, -0.3, -1)), V((0.2, 0, 1)), en), (0, 1, 0) if en > 0.5 else None)}
    you["grip"] = {"L": "relax" if en < 0.5 else "open", "R": "relax" if en < 0.5 else "open"}
    sn = [0.9 * bump(t, a, 0.11) for a in (3.50, 3.72)]
    op = 1 - min(1, sum(sn)) if t > 3.2 else 0.25
    crab = dict(at=on(0.78, -1.75, 0.0), yaw=-14, claws=((0.80 * cr, 0.95, op), (0.95 * cr, 0.95, op)), look=(-0.3 * (1 - en), 0.55 * (1 - en)), stalk=-8 * cr, lid=blink(t, (2.4, 4.3)), house="shell")
    return dict(cam=(K.mix(V((0.22, -5.0, 1.30)), V((0.26, -4.60, 1.30)), ss(t, c, d)), V((0.24, -1.0, 1.24)), 36, 4.0, p + V((0, -0.3, 1.3))), you=you, crab=crab, sea=dict(amp=1.0), lights=DAY)


def s1(t, d):  # your shoe has a new tenant
    p = on(-0.46, -1.05)
    a, b = STEAL
    go = max(0.0, t - 1.95)
    eye = ss(t, 1.98, 2.10)
    you = {**seat(p, 8), "lean": -10 + 16 * ss(t, 2.35, 2.6), "head": (-10 * (1 - eye) + 8 * eye, -34 * eye - 10 * go, 0), "look": (-0.7 * eye, -0.3 * eye), "lid": 1 - 0.93 * eye, "wide": 0.9 * eye, "brow": (0.4 + 0.6 * eye, -0.2 - 0.4 * eye), "mouth": {"smile": 1 - eye, "o": eye}}
    h = ss(t, 2.35, 2.55)
    you["hands"] = {"L": (K.mix(rel(p, 8, 0.42, -0.24, 0.10), rel(p, 8, 0.30, 0.40, 0.98), h), (0.6, 0.6, 0.2), K.mix(V((0.3, 0.3, -1)), V((0.1, -1, 0.2)), h), None), "R": (K.mix(rel(p, 8, -0.42, -0.24, 0.10), rel(p, 8, -0.42, 0.60, 0.86), h), (-0.6, 0.6, 0.2), K.mix(V((-0.3, 0.3, -1)), V((-0.2, -1, 0.0)), h), None)}
    you["grip"] = {"L": "open", "R": "open"}
    you["feet"] = {s: (rel(p, 8, k * 0.16, 0.52, 0.03), -34 + 8 * math.sin(t * 9 + k) * (1 - eye)) for s, k in SIDES}
    b1, b2 = on(0.26, -1.62), on(0.60, -1.50)
    s_at = on(0.95, -2.10)
    run = ss(t, a, b)
    ca = K.mix(s_at, b2 + V((0, -0.16, 0)), run)
    if t < b:
        crab = dict(at=on(ca.x, ca.y, 0.05 * abs(math.sin(run * 9))), yaw=K.mix(-60, -150, ss(t, a - 0.15, a + 0.1)) if run < 0.8 else K.mix(-150, 0, ss(run, 0.8, 1)), step=t * 38 if run > 0 else None, house="shell" if t < a else None, look=(0.6 * math.sin(t * 7) if t < a else 0, 0), claws=((0.6, 0.6, 0.8), (0.6, 0.6, 0.8)) if t >= a else None, wow=1 if t >= a else 0, hide=0.0)
    else:
        w = ss(t, b, b + 0.22)
        x = b2.x + 0.30 * go
        q = on(x, b2.y - 0.16 - 0.42 * go)
        crab = dict(at=q, yaw=K.mix(0, 34, ss(t, 1.9, 2.1)), house="boot", hide=0.8 * (1 - w), step=t * 26 if go > 0 else None, bob=0.012 * abs(math.sin(t * 26)) * (go > 0), lid=0.35 if go > 0 else 0.0, claws=((0.9, 0.7, 0.8), (0.9, 0.7, 0.8)) if go == 0 else ((0.3, 0.4, 0.2), (0.3, 0.4, 0.2)), wow=1 - ss(t, 1.8, 2.0), mouth=0.6 * (go == 0))
    boots = [(b1, (0, 0, 0.25)), (b2, (0, 0, -0.15)) if t < b else (FAR, Z3)]
    cam = K.mix(V((0.56, -4.70, 1.10)), V((0.52, -4.35, 1.06)), ss(t, 0, d))
    return dict(cam=(cam, V((0.24, -1.2, 0.86)), 33, 3.6, V((0.2, -1.4, 0.8))), you=you, crab=crab, boots=boots, empty=s_at if t >= a else None, sea=dict(amp=0.9), lights=DAY)


SL = on(0.0, -1.75, 0.10)
NT = SL + V((0.0, -0.02, 0.26))


def s2(t, d):  # the coconut: stone, no; head, no; crab, yes
    c1, c2 = CUTS_IN[2]
    p = on(0.0, -1.0)
    if t < c1:
        up = ss(t, 0.55, 1.20) * (1 - ss(t, SMASH - 0.10, SMASH))
        br = t >= SMASH
        ha = NT + V((0, 0.02, 0.24)) + V((0, 0.28, 0.98)) * up + V((0, 0.10, 0.10)) * ss(t, SMASH + 0.02, SMASH + 0.2)
        you = dict(root=p, yaw=0, lean=26 - 26 * up, crouch=0.30 - 0.16 * up, knees=0.5, head=(4 - 4 * up, 0, 0), look=(0, -0.7), lid=0.1 + 0.7 * bump(t, SMASH, 0.08), wide=0.6 * br, brow=(0.3 + 0.5 * br, 0.8 * (1 - br) - 0.4 * br), mouth={"grin": (1 - br) * 0.0, "eek": 0.7 * up, "o": 1.0 * br, "smile": 1 - up if not br else 0})
        you["hands"] = {s: (ha + V((k * (0.12 + 0.05 * br), 0.02, 0)), (k, 0.3, -0.2), (-k * 0.25, -0.5, -0.9), None) for s, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
        u = max(0, t - SMASH)
        stone = [(ha + V((0, -0.04, -0.06)) + V((k * 0.9 * u, -0.5 * u, -2.6 * u * u + 0.5 * u)) * br, (0, k * 5 * u * br, 0)) for k in (-1, 1)]
        for i, (q, a) in enumerate(stone):
            g = on(q.x, q.y, 0.07)
            stone[i] = (V((q.x, q.y, max(q.z, g.z))), a if q.z > g.z else (0, 1.2, 0))
        cam = K.mix(V((0.30, -4.15, 1.30)), V((0.22, -3.75, 1.24)), ss(t, 0, c1)) + shake(t, SMASH, 0.02)
        return dict(cam=(cam, V((0.12, -1.2, 1.10)), 33, 3.6, NT + V((0, 0.2, 0.4))), you=you, nut=(NT + V((0, 0, -0.012 * bump(t, SMASH, 0.05))), Z3), slab=SL, stone=stone, crab=dict(at=on(0.74, -1.38), yaw=-30, s=1.5, claws=((0.5, 0.5, 0.2), (0.5, 0.5, 0.2)), house="boot", look=(-0.5, 0.4), lid=(0.35, 0.35) if t > SMASH + 0.15 else 0.1, step=None), sea=dict(amp=0.9), lights=DAY, dust=(NT + V((0, 0, 0.1)), 0.22, 0.6 * bump(t, SMASH + 0.08, 0.2)))
    if t < c2:
        w = ss(t, 2.45, 2.70) * (1 - ss(t, BUTT - 0.09, BUTT)) - 0.0
        hit = ss(t, BUTT - 0.09, BUTT)
        dz = ss(t, BUTT + 0.02, BUTT + 0.15)
        q = V((0, -1.36 + 0.10 * w, 0))
        nt = V((0.0, p.y - 0.30 - 0.10 * w, p.z + 1.70)) + V((0, -0.05, 0.0)) * hit
        you = dict(root=p + V((0.02 * math.sin(t * 9) * dz, 0, 0)), yaw=0, lean=-14 * w + 8 * hit, roll=4 * math.sin(t * 8) * dz, head=(-16 * w + 12 * hit - 6 * dz, 0, 8 * math.sin(t * 8) * dz), look=(0.8 * math.cos(t * 11) * dz, 0.7 * math.sin(t * 11) * dz + 0.3 * (1 - dz)), lid=0.12 + 0.8 * bump(t, BUTT, 0.1) + 0.2 * dz, brow=(0.2 + 0.6 * dz, 0.9 * (1 - dz)), mouth={"eek": (1 - dz) * 0.8, "worry": dz * 0.3, "o": 0.5 * dz})
        you["hands"] = {s: (nt + V((k * 0.135, 0.03, 0)) + V((0, -0.02, -0.46)) * dz, (k, 0.3, -0.5), (-k * 0.4, -0.3, 1), (-k, 0, 0)) for s, k in SIDES}
        you["grip"] = {"L": "open", "R": "open"}
        st = [(V((0.36 * math.cos(t * 5 + i * 1.571), p.y + 0.02 + 0.32 * math.sin(t * 5 + i * 1.571), p.z + 2.20 + 0.03 * math.sin(t * 8 + i))), (0, t * 3, 0)) for i in range(4)] if dz > 0.3 else None
        cam = K.mix(V((0.12, -3.15, 2.18)), V((0.06, -2.95, 2.16)), ss(t, c1, c2)) + shake(t, BUTT, 0.025)
        _ = q
        return dict(cam=(cam, V((0, -0.95, 2.30)), 29, 3.2, p + V((0, -0.2, 1.7))), you=you, nut=(nt + V((0, -0.02, -0.46)) * dz, (0.2, 0, 0)), stars3=st, sea=dict(amp=0.9), lights={**DAY, "char": 6})
    ck = t >= CLIC
    ap = K.spring(t, CLIC, 0.35) if ck else 0.0
    ta = ss(t, CLIC - 0.16, CLIC - 0.02) * (1 - ss(t, CLIC + 0.12, CLIC + 0.3))
    cr = SL + V((-0.27, -0.03, 0.13))
    you = dict(root=p, yaw=0, lean=20, crouch=0.42, knees=0.5, head=(6, -4, 0), look=(-0.1, -0.7), lid=0.08, wide=1.0 * ck, brow=(0.3 + 0.7 * ck, -0.2), mouth={"wow": 0.9 * ck, "worry": 0.6 * (1 - ck)}, hands={s: (rel(p, 0, k * 0.20, 0.30, 0.62), (k, 0.4, -0.3), (0, -0.8, -0.6), None) for s, k in SIDES}, grip={"L": "open", "R": "open"})
    crab = dict(at=cr, yaw=62, s=1.22, house="boot", claws=((0.40 + 0.35 * (1 - ta), 0.1, 0.8 * (1 - ta)), (0.55 + 0.3 * (1 - ta), 0.0, 0.8 - 0.8 * ta)), look=(0.4, 0), lid=0.45 * ck * ss(t, CLIC + 0.3, CLIC + 0.42), stalk=0)
    hv = [(NT + V((0.02, 0, 0)) + V((k * 0.115 * ap, -0.02 * ap, -0.045 * ap)), (0.55 * ap, math.radians(K.mix(90, 38, ap)) * k, 0)) for k in (-1, 1)] if ck else None
    cam = K.mix(V((0.42, -3.10, 1.45)), V((0.34, -2.85, 1.40)), ss(t, c2, d))
    return dict(cam=(cam, V((0.0, -1.5, 1.22)), 29, 3.6, NT), you=you, crab=crab, slab=SL, nut=None if ck else (NT, Z3), halves=hv, springs=[(NT, (0, -0.2, 1.3), (0.9, 0.5, 0.5), 160, 0.011, CLIC, CLIC + 0.12, 0.5)], sea=dict(amp=0.9), lights=DAY)


def rodpose(base, d0, load, n=9):
    """The cane: from base, starting towards d0 (unit, x-z plane) and bending towards the pull. Returns (angle0, bend, tip)."""
    a0 = math.atan2(d0.x, d0.z)
    p, a = V(base), a0
    for _i in range(n):
        p = p + V((math.sin(a), 0, math.cos(a))) * 0.26
        a += load
    return a0, load, p


def s3(t, d):  # a bite! ... but who is fishing whom?
    c = CUTS_IN[3][0]
    if t < c:
        p = on(1.35, -2.35)
        pl = 0.5 + 0.5 * math.sin(t * 16)
        hb = p + V((0.22, -0.30, 1.08 + 0.03 * pl))
        a0, ld, tip = rodpose(hb, V((0.35, 0, 1)).normalized(), 0.17 + 0.03 * pl)
        sl = 0.35 * ss(t, 0.95, c)
        you = dict(root=p + V((sl, 0, 0)), yaw=52, lean=-14 - 5 * pl, crouch=0.12, head=(0, 8, 0), look=(0.1, -0.1), lid=0.08, wide=0.5, brow=(0.7, 0.2), mouth={"wow": 0.9}, hat=1, beard=1)
        you["hands"] = {"R": (hb + V((sl, 0, 0)), (-0.8, 0.4, -0.4), (0.3, -0.3, 1), None), "L": (hb + V((sl + 0.09, 0.0, 0.26)), (0.9, 0.3, -0.4), (0.0, -0.4, 1), None)}
        you["grip"] = {"L": "grip", "R": "grip"}
        you["feet"] = {s: (rel(p + V((sl, 0, 0)), 52, k * 0.20, -0.02 + 0.12 * k, 0.01), 0) for s, k in SIDES}
        we = V((6.4 + 0.3 * math.sin(t * 7), -4.4, 0.02))
        cam = V((-0.55, -6.3, 1.45)) + shake(t, 0.95, 0.02)
        return dict(cam=(cam, V((1.45, -2.5, 1.45)), 33, 4.0, p + V((0, 0, 1.4))), you=you, rod=(hb + V((sl, 0, 0)), a0, ld), line=(tip + V((sl, 0, 0)), we), crab=dict(at=on(0.35, -2.75), yaw=70, house="coco", look=(0.7, 0.4), claws=((0.9, 0.5, 0.5 + 0.5 * math.sin(t * 20)), (0.9, 0.5, 0.5 + 0.5 * math.sin(t * 20))), bob=0.02 * abs(math.sin(t * 12))), sea=dict(amp=1.0, foam=(("ring", we.x, we.y, 0.35 + 0.1 * math.sin(t * 9), 0.22, 0.9),)), springs=[(we, (0, 0, 2.6), (0.9, 0.9, 1.0), 120, 0.028, 0.0, c, 0.6)], lights=DAY)
    u = t - c
    X = -9.0 + 10.5 * u
    y0 = -11.5
    wh = lambda x: G.sea_at(x, y0, t, 0.75)  # noqa: E731
    z = 0.10 + 0.6 * wh(X) + 0.10 * abs(math.sin(u * 6.5))
    p = V((X, y0, z + 0.03))
    ro = 5 * math.sin(u * 7)
    hb = p + V((0.42, -0.05, 1.02))
    a0, ld, tip = rodpose(hb, V((0.55, 0, 1)).normalized(), 0.13)
    J = 1.15  # the fish jumps
    fx = X + 3.7
    fz = -0.35 + 1.75 * max(0, math.sin(math.pi * K.clamp((u - 0.25) / J))) ** 0.8
    fpitch = 58 * math.cos(math.pi * K.clamp((u - 0.25) / J))
    you = dict(root=p, yaw=82, lean=-24 + 3 * math.sin(u * 9), roll=ro, crouch=0.20 + 0.05 * math.sin(u * 13), knees=0.35, head=(8, -26 + 10 * math.sin(u * 3), ro), look=(-0.4, 0), lid=0.02, wide=1, brow=(1, -0.8), mouth={"wow": 0.6 + 0.4 * math.sin(u * 14), "eek": 0.0}, hat=1, hatr=-26 - 5 * math.sin(u * 21), beard=1)
    you["hands"] = {"R": (hb + V((0, -0.03, 0)), (-0.6, 0.5, -0.5), (0.1, -0.5, 1), None), "L": (hb + V((0.13, 0.03, 0.22)), (0.8, 0.4, -0.5), (0.1, -0.5, 1), None)}
    you["grip"] = {"L": "grip", "R": "grip"}
    you["feet"] = {"L": (p + V((0.30, 0.10, 0)), 0, -20), "R": (p + V((-0.28, -0.08, 0)), 0, 10)}
    fish = (V((fx, y0 + 0.1, fz)), (0, 0, 0), fpitch, 40 * math.sin(u * 26))
    cp = V((X - 0.62, y0 - 0.02, z + 0.06))
    crab = dict(at=cp, yaw=70 + 8 * math.sin(u * 8), house="coco", claws=((0.95, 0.2, 0.0), (0.95, 0.2, 0.0)), wow=1, mouth=1, lid=0, pitch=-14)
    foam = (("wake", X - 0.4, y0, X - 9, y0 + 0.4, 0.45, 1.8, 0.95, 0.15), ("wake", fx - 0.8, y0, X + 0.8, y0, 0.25, 0.5, 0.35, 0.1), ("ring", fx - 0.8 if fz > 0 else fx, y0 + 0.1, 0.25, 0.45, 0.45))
    sp = [(V((X - 0.5, y0 - 0.25, z)), (-4.2, -1.8, 2.6), (1.2, 0.9, 1.0), 260, 0.036, t - 1, t, 0.75), (V((X - 0.5, y0 + 0.25, z)), (-4.2, 1.8, 2.6), (1.2, 0.9, 1.0), 260, 0.036, t - 1, t, 0.75)]
    # springs move with him: throw them from where he was
    cam = V((X + 2.1, y0 - 5.4, 1.45 + 0.25 * math.sin(u * 5)))
    return dict(cam=(cam, V((X + 1.72, y0, 1.22)), 26, 4.5, p + V((0, 0, 1.3))), you=you, crab=crab, rod=(hb, a0, ld), line=(tip, V((fx - 0.62, y0 + 0.1, fz + 0.2 * math.sin(math.radians(fpitch))))), plank=(V((X, y0, z)), (math.radians(ro * 0.6), math.radians(-7), math.pi / 2)), fish=fish, sea=dict(amp=0.75, c=(X, y0), foam=foam), moving=(X, 10.5), springs=sp, lights=HAT)


def s4(t, d):  # a message in a bottle!
    c = CUTS_IN[4][0]
    p = on(-0.10, -2.0)
    if t < c:
        pop = 0.98
        u = ss(t, 1.12, 1.95)
        o = t >= pop
        you = dict(root=p, yaw=6, lean=6, head=(16 - 6 * u, 0, 3 * math.sin(t * 7) * (1 - u)), look=(0, -0.6), lid=0.08 + blink(t, (0.5,)), wide=0.6, brow=(0.8, -0.1), mouth={"wow": 0.5 + 0.4 * math.sin(t * 5), "smile": 0.4}, hat=1, beard=1)
        bt = rel(p, 6, 0.02, 0.34, 1.12)
        g = rel(p, 6, 0.0, 0.40, 1.08)
        pl = ss(t, 0.75, pop) * 0.05
        you["hands"] = {"L": (K.mix(bt + V((0.13, 0.03, -0.02)), g + V((0.20, 0.0, 0.0)), u), (0.9, 0.3, -0.5), (-0.6, -0.4, 0.3), None), "R": (K.mix(bt + V((-0.16 - pl, -0.02, 0.02)), g + V((-0.20, 0, 0)), u), (-0.9, 0.3, -0.5), (0.6, -0.4, 0.3), None)}
        you["grip"] = {"L": "grip" if o else "open", "R": "grip"}
        fl = max(0, t - 1.05)
        bot = (bt, (0, 0, math.radians(-90))) if not (t > 1.05) else (V((bt.x + 0.5 * fl, bt.y - 0.5 * fl, max(on(bt.x, bt.y - 0.3).z + 0.10, bt.z - 4.9 * fl * fl))), (4 * fl, 0, -1.57 - 3 * fl))
        pg = (g + V((0, -0.01, 0.0)), (math.radians(-12), 0, math.pi + 0.1), (0.35 + 0.65 * u, 1, 0.12 + 0.88 * u)) if t > 1.12 else None
        cam = K.mix(V((0.42, -4.75, 1.42)), V((0.30, -4.35, 1.46)), ss(t, 0, c))
        return dict(cam=(cam, V((0.02, -2, 1.42)), 30, 3.2, p + V((0, -0.3, 1.4))), you=you, bottle=bot, page=pg, crab=dict(at=on(0.56, -2.45), yaw=10, s=1.5, house="coco", look=(0.5, 0.6), claws=((0.3, 0.4, 0.2), (0.3, 0.4, 0.2)), stalk=-10), sea=dict(amp=0.9), lights=HAT, hut=1)
    u = t - c
    tn = ss(u, 0.0, 0.30)
    look = ss(u, 0.75, 0.95)
    you = dict(root=p, yaw=0, lean=2, head=(3 * look, 0, -5 * look), look=(0, -0.55 * (1 - look)), lid=0.10 + 0.32 * look + blink(t, (c + 1.25,)), brow=(0.2 - 0.1 * look, -0.1), mouth={"worry": 0.55 * look, "o": 0.5 * (1 - look)}, hat=1, beard=1)
    g = rel(p, 0, 0.0, 0.42, 1.00)
    you["hands"] = {s: (g + V((k * 0.235, 0.02, -0.04)), (k, 0.3, -0.5), (-k * 0.5, -0.3, 0.6), None) for s, k in SIDES}
    you["grip"] = {"L": "grip", "R": "grip"}
    hp = ss(u, 0.55, 0.62)
    cx = on(0.44, -2.85)
    j = max(0.0, math.sin(math.pi * 2.4 * (u - 0.75))) if u > 0.75 else 0
    crab = dict(at=cx + V((0, 0, 0.10 * j)), yaw=8, s=1.45, house="bottle" if hp > 0.5 else "coco", hide=0.8 * bump(u, 0.58, 0.16), claws=((0.6 + 0.4 * j, 0.6, 0.9 * j), (0.6 + 0.4 * j, 0.6, 0.9 * j)), look=(0.2, 0.6), wow=j, lid=0.05)
    cam = K.mix(V((0.18, -4.75, 1.42)), V((0.12, -4.35, 1.44)), ss(t, c, d))
    return dict(cam=(cam, V((0.03, -2, 1.36)), 30, 4.0, g), you=you, page=(g, (math.radians(-6), 0, math.radians(180 * (1 - tn)) + 0.03 * math.sin(t * 3)), (1, 1, 1)), crab=crab, half0=(on(0.80, -2.55, 0.10), (0.3, 0.5, 0)) if hp > 0.5 else None, sea=dict(amp=0.9), lights=HAT, hut=1)


def s5(t, d):  # holding on to the palm tree; the crab holding on to you
    w = 0.86 + 0.10 * math.sin(t * 5.0)
    gp = G.trunk(w, 0.30) + V((0.05, -0.17, 0.0))
    up = G.trunk(w, 0.36) + V((0.06, -0.17, 0.0))
    fl = 5 * math.sin(t * 11)
    root = V((gp.x, gp.y - 0.06, gp.z - 2.02))
    you = dict(root=root, yaw=0, lean=2 * math.sin(t * 13), head=(-20 + 6 * math.sin(t * 9), -26, 0), look=(-0.3, 0.2), lid=0.35 + 0.2 * math.sin(t * 17), wide=0.3, brow=(0.6, -0.9), mouth={"eek": 0.8, "wow": 0.3 * (1 + math.sin(t * 15))}, beard=1, rig=(gp, -(68 + fl)))
    # in his own frame he hangs from his hands; the rig lays him on the wind
    you["hands"] = {"L": (gp + V((0.03, 0.05, -0.02)), (0.7, 0.4, -0.3), (0, 0.3, 1), None), "R": (gp + V((-0.05, 0.05, 0.10)), (-0.7, 0.4, -0.3), (0, 0.3, 1), None)}
    you["grip"] = {"L": "grip", "R": "grip"}
    you["feet"] = {s: (root + V((k * 0.12 + 0.10 * math.sin(t * 12 + k), 0.0, 0.02 + 0.10 * math.sin(t * 9 + 2 * k))), 50) for s, k in SIDES}
    _ = up
    fs = 1.0 if (0 < t - 1.30 < 0.09 or 0 < t - 1.48 < 0.14 or 0 < t - 3.05 < 0.10 or 0 < t - 3.22 < 0.12) else 0.0
    cam = K.mix(V((1.55, -5.9, 1.05)), V((1.75, -5.2, 1.25)), ss(t, 0, d)) + V((0.03 * math.sin(t * 13), 0, 0.03 * math.sin(t * 17)))
    pz = ss(t, 1.7, 2.6)
    return dict(cam=(cam, V((0.55 + 0.35 * pz, 0.6, 1.90)), K.mix(29, 32, pz), 4.5, V((0.2, 0.8, 2))), you=you, hang=dict(house="bottle", claws=((0.95, -0.2, 0.0), (0.95, -0.2, 0.0)), wow=1, mouth=0.8, lid=0.05, legs=-30), wind=w, sea=dict(amp=2.3, level=0.10, fast=1.7), rain=(1.0, -1.0), lights={**STORM, "sun": 5.0 * fs, "sky": 0.42 + 1.1 * fs}, hut=0)


RAFT = V((0, -34, 0))


def s6(t, d):  # row all day... to the same island
    c = CUTS_IN[6][0]
    if t < c:
        u = t / c
        y = RAFT.y
        x = -3 + 2.2 * t
        lz = G.sea_at(x, y, t, 0.85) * 0.75
        R0 = V((x, y, 0.12 + lz))
        p = R0 + V((-0.35, 0.0, 0.16))
        st = t * 9.5
        sw = math.sin(st)
        you = dict(root=p, yaw=62, lean=14 + 10 * sw, twist=12 * sw, crouch=0.14, knees=0.3, head=(-6 - 6 * sw, -30, 0), look=(0, 0), lid=0.12 + blink(t, (1.4,)), brow=(0.1, 0.8), mouth={"grin": 0.8}, hat=1, beard=1)
        top, bot = p + V((0.20, -0.44, 1.35)), p + V((0.42 - 0.62 * sw, -0.95, 0.30 + 0.16 * max(0, -math.cos(st))))
        dr = (top - bot).normalized()
        you["hands"] = {"R": (top + dr * 0.05, (-0.5, 0.6, -0.2), (0.4, -0.6, 0.2), None), "L": (K.mix(top, bot, 0.42), (0.6, 0.6, -0.5), (-0.3, -0.7, 0.2), None)}
        you["grip"] = {"L": "grip", "R": "grip"}
        you["feet"] = {"L": (p + V((0.30, 0.05, 0)), 0), "R": (p + V((-0.28, -0.10, 0)), 0)}
        crab = dict(at=R0 + V((1.05, -0.12, 0.17)), yaw=66, house="bottle", claws=((0.55, -0.35, 0.0), (0.2, 0.5, 0.2)), look=(0.3, 0.2), stalk=-6)
        # one day in two seconds
        a = K.mix(12, 172, u)
        el = math.sin(math.radians(a))
        warm = K.clamp(1.25 - 1.6 * el) * (u > 0.4) + K.clamp(1 - 2.2 * el) * (u <= 0.4) * 0.5
        L = dict(sun=1.2 + 3.0 * el, sdir=(-math.cos(math.radians(a)), -0.55, 0.12 + 0.8 * el), scol=tuple(K.mix(x1, x2, warm) for x1, x2 in ((1.0, 1.0), (0.93, 0.55), (0.82, 0.28))), sky=0.40 + 0.5 * el, tint=tuple(K.mix(1.0, x2, warm) for x2 in (1.0, 0.66, 0.55)), char=14, fill=60)
        foam = (("wake", x - 0.9, y, x - 7, y, 0.7, 1.7, 0.5, 0.08), ("ring", bot.x, bot.y, 0.0, 0.26, 0.42 * (bot.z < p.z + 0.36)))
        cam = V((x + 1.35, y - 5.4, 1.75))
        return dict(cam=(cam, V((x + 0.22, y, 1.12)), 34, 4.5, p + V((0, 0, 1.2))), you=you, crab=crab, raft=(R0, (math.radians(3 * math.sin(t * 2.3)), math.radians(3 * math.sin(t * 1.9 + 1)), math.pi / 2)), oar=(top, dr), sea=dict(amp=0.85, c=(x, y), foam=foam), springs=[(bot, (-1.4, -0.3, 1.8), (0.6, 0.5, 0.6), 90, 0.022, 0, 9, 0.45)], lights=L)
    u = t - c
    y0 = -4.72 + 0.35 * ss(u, 0, 0.3)
    R0 = V((0.55, y0, 0.10 + 0.02 * math.sin(t * 2)))
    st = [(0, V((0.45, y0 + 0.2, R0.z + 0.16))), (0.45, V((0.40, -3.75, on(0.40, -3.75).z))), (0.95, V((0.30, -2.62, on(0.30, -2.62).z))), (9, V((0.30, -2.62, on(0.30, -2.62).z)))]
    p = V((K.keys(u, [(a, q.x) for a, q in st]), K.keys(u, [(a, q.y) for a, q in st]), K.keys(u, [(a, q.z) for a, q in st]) + 0.30 * max(0, math.sin(math.pi * K.clamp(u / 0.45))) * (u < 0.45)))
    see = ss(u, 1.22, 1.42)
    joy = 1 - see
    you = dict(yaw=K.mix(178, 158, see), lean=-4 * joy + 6 * see, head=(-10 * joy + 12 * see, 0 + 14 * see, 0), look=(0.1, 0), lid=0.05, wide=0.4, brow=(0.7, 0), mouth={"wow": joy, "worry": see}, hat=1, beard=2)
    if u < 0.95:
        walk(you, p, 178, u * 2.4, 0.5, lift=0.16, swing=0.0)
    you["root"] = p
    you["hands"] = {s: (K.mix(rel(p, 178, k * 0.42, -0.05, 2.12 + 0.05 * math.sin(t * 14)), rel(p, 160, k * 0.27, 0.06, 0.78), see), (k, 0.2, -0.3), K.mix(V((k * 0.3, 0, 1)), V((k * 0.1, -0.2, -1)), see), None) for s, k in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    # seen from the hut: his face comes towards us
    crab = dict(at=R0 + V((-0.30, 0.35, 0.18)), yaw=170, house="bottle", claws=tuple((0.85, -0.10 + 0.35 * abs(math.sin(u * 7)) * (u > 1.6), 0.2) for _ in (0, 1)), lid=0.05 + 0.42 * see, look=(0, 0.4))
    cam = K.mix(V((-0.05, 1.45, 1.72)), V((0.05, 1.15, 1.66)), ss(u, 0, d - c))
    L = dict(sun=1.9, sdir=(0.72, -0.55, 0.30), scol=(1.0, 0.60, 0.34), sky=0.55, tint=(1.0, 0.74, 0.66), char=20, fill=60)
    return dict(cam=(cam, V((0.06, -2.6, 1.36)), K.mix(28, 36, ss(u, 1.1, 1.6)), 4.0, p + V((0, 0.2, 1.5))), you=you, crab=crab, raft=(R0, (0, math.radians(2), 0)), sea=dict(amp=0.8), sign=(on(-0.60, -1.15), 0.9), hutat=(on(1.75, -1.75), 2.6), lights=L)


NAP = on(-1.02, 0.18)


def breathe(t):
    return 0.5 - 0.5 * math.cos(2 * math.pi * (t - 0.15) / 1.9)


def nap(t, k=1.0):
    b = breathe(t)
    p = NAP + V((0, 0, 0.045 * b * k))
    you = {**seat(p, 14, 0.68, 0.62), "lean": -26, "head": (24, 10, 9), "lid": 1.0, "brow": (0.1, -0.2), "mouth": {"smile": 0.5}, "hat": 0, "beard": 2, "hands": {"L": (rel(p, 14, 0.10, 0.20, 0.52), (0.8, 0.5, -0.3), (-0.8, -0.4, 0), None), "R": (rel(p, 14, -0.08, 0.22, 0.48), (-0.8, 0.5, -0.3), (0.8, -0.4, 0), None)}, "grip": {"L": "relax", "R": "relax"}}
    return p, you


BUB = V((-2.6, -5.6, 0))


def bubbles(t, n=12):
    out = []
    for i in range(n):
        u = (t * 0.55 + i * 0.618) % 1.0
        r_ = 0.10 + 0.17 * ((i * 0.414) % 1)
        out.append((BUB + V((0.55 * math.sin(i * 2.4), 0.45 * math.cos(i * 2.4), -0.30 + 0.62 * u)), r_ * min(1, 3 * u) if u < 0.90 else 0.001))
    return out


def s7(t, d):  # the sea lights up... and the island snores
    c = CUTS_IN[7][0]
    p, you = nap(t, 1.0 if t > c - 0.2 else 0.3)
    crab = dict(at=on(-0.35, -0.55), yaw=10, house="bottle", lid=1.0, hide=0.25, claws=((0, 0.2, 0), (0, 0.2, 0)), bob=0.006 * math.sin(t * 3))
    if t < c:
        u = ss(t, -0.3, c + 0.3)
        cam = K.mix(V((4.6, -9.8, 1.15)), V((2.6, -8.2, 2.1)), u)
        return dict(cam=(cam, V((-0.45, 0, 1.85)), 28, 5.0, V((0, -3, 0.8))), you=you, crab=crab, lantern=1, sea=dict(amp=0.85, glow=3.4 + 0.8 * math.sin(t * 2)), lights=NIGHT, hut=1)
    b = breathe(t)
    cam = K.mix(V((0.9, -9.3, 1.05)), V((0.6, -8.8, 1.15)), ss(t, c, d))
    return dict(cam=(cam, V((-1.15, -2.6, 1.45)), 30, 5.0, BUB), you=you, crab=crab, lantern=1, quake=0.35 * b, sea=dict(amp=0.8, level=-0.05 * b, glow=3.6, foam=(("ring", BUB.x, BUB.y, 0.55 + 1.3 * ((t * 0.55) % 1), 0.22, 0.9 * (1 - (t * 0.55) % 1)), ("ring", BUB.x, BUB.y, 0.25, 0.45, 0.8))), bubs=bubbles(t), lights=NIGHT, hut=1)


def s8(t, d):  # wait... snores?
    e1, e2 = ss(t, 0.22, 0.34), ss(t, 0.62, 0.74)
    lk = ss(t, 0.85, 1.0) * (1 - ss(t, 1.52, 1.64))
    dn = ss(t, 1.58, 1.74)
    p, you = nap(t, 1.0)
    you.update(lid=1 - 0.93 * e1 - 0.0 * e2, wide=0.9 * e2, brow=(0.1 + 0.9 * e2, -0.4), head=(24 - 16 * e2 + 16 * dn, 10 - 16 * lk - 6 * dn, 9 - 9 * e2), look=(-0.6 * lk, -0.5 * lk - 0.9 * dn), mouth={"smile": 0.5 * (1 - e2), "o": 0.7 * e2})
    no = ss(t, 1.02, 1.14) * (1 - dn)
    crab = dict(at=on(-0.34, -0.42), s=1.35, yaw=26 - 30 * lk + 10 * math.sin(t * 20) * no, house="bottle", lid=1 - 0.95 * ss(t, 0.45, 0.6), claws=((0.75 * no, 0.35 + 0.4 * math.sin(t * 22) * no, 0.7 * no), (0.75 * no, 0.35 - 0.4 * math.sin(t * 22) * no, 0.7 * no)), look=(0.6 * lk, 0.6 * lk - 0.9 * dn), stalk=26 * dn, wow=0.8 * e2)
    cam = K.mix(V((0.05, -3.10, 1.42)), V((-0.10, -2.75, 1.40)), ss(t, 0, d))
    return dict(cam=(cam, V((-0.70, -0.1, 1.16)), 36, 3.2, p + V((0, -0.3, 1.0))), you=you, crab=crab, lantern=1, quake=0.35 * breathe(t), sea=dict(amp=0.8, glow=3.4), lights={**NIGHT, "char": 13, "fill": 30}, hut=0)


def s9(t, d):  # a ship! ... and the ground moves
    c = CUTS_IN[9][0]
    low = -1.35 * ss(t, RUMBLE, d + 0.15)
    if t < c:
        j = abs(math.sin(math.pi * t / 0.52))
        p = on(0.30, 1.35)
        q = p + V((0, 0, 0.34 * j))
        you = dict(root=q, yaw=176, lean=-3, crouch=0.10 * (1 - j), head=(-8, 0, 0), mouth={"wow": 1}, beard=2, hat=1)
        wv = 26 * math.sin(t * 9)
        a, b = q + V((0.32, 0.05, 2.02 + 0.05 * j)), q + V((-0.34, 0.05, 2.0 + 0.05 * j))
        you["hands"] = {"L": (b, (1, 0.2, -0.2), (0.2, 0, 1), None), "R": (a, (-1, 0.2, -0.2), (-0.2, 0, 1), None)}
        you["grip"] = {"L": "open", "R": "grip"}
        you["feet"] = {s: (rel(q, 176, k * 0.15, 0, 0.0), 26 * j) for s, k in SIDES}
        cj = abs(math.sin(math.pi * (t + 0.2) / 0.40))
        crab = dict(at=on(-0.42, 1.10, 0.20 * cj), yaw=172, house="bottle", claws=((1, 0.6, cj), (1, 0.6, cj)), wow=1, s=1.5)
        cam = K.mix(V((0.55, -3.1, 1.62)), V((0.45, -2.55, 1.66)), ss(t, 0, c))
        return dict(cam=(cam, V((0.72, 6, 1.85)), 30, 5.0, p + V((0, 0, 1.4))), you=you, crab=crab, flag=(a - V((0.12 * math.sin(math.radians(wv)), 0.02, 0.12)), V((math.sin(math.radians(wv)), 0.15, math.cos(math.radians(wv))))), ship=SHIPAT(t), sea=dict(amp=0.85), lights=DAY)
    q = ss(t, RUMBLE, RUMBLE + 0.25)
    fall = ss(t, RUMBLE + 0.30, RUMBLE + 0.55)
    p = on(0.05, -0.55)
    y1, y2 = dict(root=p, crouch=0.10 * q, yaw=0, feet=None), seat(p, 0, 0.66, 0.52)
    you = dict(yaw=0, root=p, crouch=K.mix(y1["crouch"], y2["crouch"], fall), knees=0.3, lean=-8 * fall + 6 * math.sin(t * 29) * q * (1 - fall), roll=5 * math.sin(t * 23) * q * (1 - 0.6 * fall), head=(-4, 30 * math.sin(t * 5) * q, 0), look=(0.6 * math.sin(t * 5), -0.2), lid=0.02, wide=q, brow=(0.5 + 0.5 * q, -0.9 * q), mouth={"wow": 1 - q, "eek": q}, beard=2, hat=1, hatr=-14 * bump(t, RUMBLE + 0.6, 0.2))
    you["feet"] = {s: (K.mix(rel(p, 0, k * 0.15, 0, 0.0), rel(p, 0, k * 0.18, 0.52, 0.03), fall), -28 * fall) for s, k in SIDES}
    you["hands"] = {s: (K.mix(rel(p, 0, k * 0.62, 0.12, 1.30 + 0.10 * math.sin(t * 19 + k * 2)), rel(p, 0, k * 0.44, -0.20, 0.10), fall), (k, 0.4, 0.1), K.mix(V((k * 0.7, -0.4, 0.2)), V((k * 0.3, 0.2, -1)), fall), None) for s, k in SIDES}
    you["grip"] = {"L": "open", "R": "open"}
    nf = [(a, V(b)) for a, b in ((RUMBLE + 0.18, (0.82, -0.75, 0)), (RUMBLE + 0.52, (-0.72, -1.05, 0)))]
    nuts = []
    for a, b in nf:
        g = on(b.x, b.y, 0.10)
        h = 5.4 - 4.9 * (t - a) ** 2 * 2.2
        if t < a:
            nuts.append(None)
        else:
            z = max(g.z, h)
            if h < g.z:
                w = t - a - math.sqrt((5.4 - g.z) / 10.8)
                z = g.z + 0.30 * max(0, math.sin(math.pi * K.clamp(w / 0.30)))
            nuts.append((V((b.x, b.y, z)), (t * 5 if h > g.z else 1.0, 0.4, 0)))
    crab = dict(at=on(0.60, -1.55), yaw=8 + 12 * math.sin(t * 19) * q, house="bottle", hide=0.0, claws=((0.9, 0.9, 0.9), (0.9, 0.9, 0.9)) if q > 0.3 else None, wow=q, mouth=q, look=(0.8 * math.sin(t * 9) * q, 0), step=t * 20 if q > 0.5 else None)
    cam = K.mix(V((0.18, -4.75, 0.98)), V((0.10, -4.35, 0.92)), ss(t, c, d)) + V((math.sin(t * 61), 0, math.sin(t * 73))) * 0.030 * q
    return dict(cam=(cam, V((0.05, -0.8, 1.42 - 0.28 * fall)), 24, 4.5, p + V((0, -0.2, 1.2))), you=you, crab=crab, quake=q, nutfall=nuts, ship=None, sea=dict(amp=0.8 + 0.5 * q, level=low), dust=(V((0, -2.6, 0.3)), 1.1, 0.07 * q), lights=HAT)


def SHIPAT(t, level=0.0):
    return (G.SHIP + V((-0.9 * t, 0, 0.25 + level + 0.25 * math.sin(t * 1.1))), (math.radians(2 * math.sin(t * 0.9)), math.radians(1.5 * math.sin(t * 1.2)), math.radians(6)))


def plate(x, y):
    """On the shell."""
    return V((x, y, float(G.shell_z(math.hypot(x, y))) + 0.255))


HEAD = V((-3.3, -7.9, 0.6))


def s10(t, d):  # it was a turtle all along
    c = CUTS_IN[10][0]
    lv = -1.5
    if t < c:
        r = K.spring(t, 0.12, 1.35, 0.6) if t > 0.12 else 0.0
        turn = ss(t, 1.35, 1.95)
        at = V((HEAD.x, HEAD.y, K.mix(-3.6, 0.75, K.clamp(r, 0, 1.1))))
        op = ss(t, 0.95, 1.15)
        tur = dict(at=at, yaw=K.mix(-34, 24, turn), pitch=K.mix(-22, 4, ss(t, 0.7, 1.3)), lid=1 - 0.88 * op + 0.9 * bump(t, 1.62, 0.09), look=(0.3 * (1 - turn), 0.1), smile=0.4 + 0.6 * turn, mouth=0.25 * bump(t, 2.1, 0.3), flip=math.sin(t * 2.2) * 0.6)
        p = on(0.55, -1.45)
        you = dict(root=p, yaw=-30, lean=-10, head=(-14, -10, 0), look=(-0.4, 0.5), lid=0.02, wide=1, brow=(1, -0.8), mouth={"wow": 1}, beard=2, hat=1, hatr=-10, hands={s: (rel(p, -30, k * 0.44, 0.10, 1.50), (k, 0.2, -0.5), (k * 0.3, 0.1, 1), (0, -1, 0)) for s, k in SIDES}, grip={"L": "open", "R": "open"})
        crab = dict(at=on(1.30, -1.85), yaw=-34, s=1.5, house="bottle", claws=((1, 0.7, 0.9), (1, 0.7, 0.9)), wow=1, mouth=1)
        fo = [("ring", at.x, at.y, 1.5 + 0.25 * math.sin(t * 4), 0.5, 0.95), ("ring", at.x, at.y, 1.6 + 2.6 * ((t * 0.7) % 1), 0.4, 0.7 * (1 - (t * 0.7) % 1)), ("ring", 8.8, -5.3, 1.2 + 1.5 * ((t * 0.9) % 1), 0.4, 0.6 * (1 - (t * 0.9) % 1)), ("ring", -8.8, -5.3, 1.2 + 1.5 * ((t * 0.9 + 0.4) % 1), 0.4, 0.6 * (1 - (t * 0.9 + 0.4) % 1))]
        sp = [(at + V((x, y, 0.55)), (x * 0.5, y * 0.4 - 0.6, 0.6), (0.7, 0.7, 0.8), 90, 0.055, 0.15, 1.7, 0.95) for x, y in ((-1.0, 0.0), (1.0, 0.1), (0.0, -1.2), (-0.5, 0.9), (0.6, -0.8))]
        cam = K.mix(V((2.9, -22.0, 3.6)), V((2.0, -18.6, 3.2)), ss(t, -0.4, c + 0.3))
        return dict(cam=(cam, V((-0.55, -2.0, 2.05)), 29, 7.0, V((-2, -7, 1))), you=you, crab=crab, turtle=tur, ship=SHIPAT(t, lv), sea=dict(amp=0.8, level=lv, foam=fo), springs=sp, lights={**DAY, "char": 0, "fill": 0}, quake=0.12)
    u = t - c
    p = plate(0.72, -3.35)
    lo = ss(u, 0.35, 0.60) * (1 - ss(u, 1.15, 1.35))  # to the ship
    hi = ss(u, 1.20, 1.45) * (1 - ss(u, 2.05, 2.25))  # to the turtle
    en = ss(u, 2.15, 2.4)
    at = V((-1.66, -4.9, 0.86 + 0.05 * math.sin(t * 1.6)))
    tur = dict(at=at, yaw=K.mix(66, 30, en) - 6 * hi, pitch=4 + 3 * math.sin(t * 1.6), tilt=-6 * hi, lid=(0.12, 0.12) if u < 2.45 else (0.12, 0.12 + 0.88 * math.sin(math.pi * K.clamp((u - 2.45) / 0.45)) ** 0.5), look=(0.5 * (1 - en), 0.15), smile=1, mouth=0.15 * hi)
    you = dict(root=p, yaw=-4 - 26 * hi + 52 * lo, lean=2, head=(-3, 34 * lo - 30 * hi, 4 * en), look=(0.6 * lo - 0.6 * hi, 0.1), lid=0.08 + blink(t, (c + 0.25, c + 1.15)), wide=0.4, brow=(0.7, -0.5 * (1 - en)), mouth={"worry": 0.4 * (1 - en), "smile": hi, "grin": en}, beard=2, hat=1)
    you["hands"] = {"R": (K.mix(rel(p, 0, -0.30, 0.12, 0.84), rel(p, 0, -0.42, 0.42, 1.12), hi), (-0.9, 0.3, -0.4), K.mix(V((-0.1, -0.3, -1)), V((-0.7, -0.7, 0.1)), hi), None), "L": (K.mix(rel(p, 0, 0.30, 0.12, 0.84), rel(p, 0, 0.52, 0.10, 1.30), lo), (0.9, 0.3, -0.4), K.mix(V((0.1, -0.3, -1)), V((1, 0.4, 0.2)), lo), None)}
    if en > 0.02:
        for s, k in SIDES:
            h = you["hands"][s]
            you["hands"][s] = (K.mix(h[0], rel(p, 0, k * 0.46, 0.22, 1.16), en), h[1], K.mix(V(h[2]), V((k * 0.8, -0.4, 0.3)), en), (0, 0, 1))
    you["grip"] = {"L": "point" if lo > 0.4 else "open" if en > 0.3 else "relax", "R": "open"}
    hug = ss(u, 0.9, 1.1)
    crab = dict(at=plate(0.02, -3.75), yaw=K.mix(10, -58, hug) + 48 * en, s=1.9, house="bottle", claws=((0.8 * hug, 0.8, 0.5), (0.8 * hug, 0.8, 0.5)), look=(-0.4 * hug * (1 - en), 0.5 * hug), lid=0.08 + 0.25 * hug, wow=0.4 * hug, bob=0.02 * abs(math.sin(t * 9)) * hug)
    fo = (("ring", at.x, at.y, 1.55, 0.35, 0.8), ("ring", at.x, at.y, 1.6 + 2.0 * ((t * 0.5) % 1), 0.3, 0.45 * (1 - (t * 0.5) % 1)))
    cam = K.mix(V((0.60, -11.4, 1.95)), V((0.45, -10.7, 1.90)), ss(t, c, d))
    sh = SHIPAT(t, lv)
    return dict(cam=(cam, V((-0.50, -2.6, 1.50)), 31, 5.6, p + V((0, -0.5, 1.3))), you=you, crab=crab, turtle=tur, ship=(V((9.0, 40, sh[0].z)), sh[1]), sea=dict(amp=0.7, level=lv, foam=fo), lights={**DAY, "char": 24, "fill": 60})


FN = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]


def animate(r, who, cam, only=None):
    B = K.Bake()
    you, crab, palm, turtle = who["you"], who["crab"], r["palm"], r["turtle"]
    cuts, live = set(), {}
    vis = lambda o, f, on_: B.put(o, "hide_render", f, 0.0 if on_ else 1.0)  # noqa: E731
    up = V((0, 0, 1))
    away = dict(root=FAR, yaw=0)
    for o in r["stone"]:
        o.rotation_mode = "XYZ"
    lamp = r["lamp"]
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
            ST.aim(B, cam, f, loc, tgt, lens, fstop, foc, 0.004, FPS)
            st = s.get("you") or away
            you.pose(B, f, st)
            you.extras(B, f, st)
            cq = s.get("crab")
            if s.get("hang"):  # holding on to his foot, in the wind
                pv, M = you.turn
                ft = V(st["feet"]["R"][0]) + V((0.0, -0.02, -0.12))
                w = pv + M @ (ft - pv)
                cq = {**s["hang"], "at": w + V((0.10, -0.03, -0.20)), "yaw": -62 + 8 * math.sin(t * 9), "roll": -20 + 10 * math.sin(t * 13), "pitch": 10}
            crab.pose(B, f, cq)
            palm.pose(B, f, t, s.get("wind", 0.0), s.get("quake", 0.0), {k for k, q in enumerate(s.get("nutfall") or ()) if q})
            turtle.pose(B, f, s.get("turtle"))
            # things with (place, turn)
            for nm in ("nut", "bottle", "raft", "plank", "ship", "slab"):
                q = s.get(nm)
                if isinstance(q, tuple):
                    B.put(r[nm], "location", f, q[0])
                    B.put(r[nm], "rotation_euler", f, q[1])
                else:
                    B.put(r[nm], "location", f, q if q is not None else FAR)
                    B.put(r[nm], "rotation_euler", f, Z3)
            nf = [q for q in (s.get("nutfall") or ()) if q]
            hv = s.get("halves") or ([s["half0"], None] if s.get("half0") else None)
            for q, o in enumerate(r["half"]):
                h = hv[q] if hv else None
                B.put(o, "location", f, h[0] if h else FAR)
                B.put(o, "rotation_euler", f, h[1] if h else Z3)
            for q, o in enumerate(r["fallen"]):
                B.put(o, "location", f, nf[q][0] if q < len(nf) else FAR)
                B.put(o, "rotation_euler", f, nf[q][1] if q < len(nf) else Z3)
            bq = s.get("boots") or [(FAR, Z3)] * 2
            for o, q in zip(r["boot"], bq, strict=True):
                B.put(o, "location", f, q[0])
                B.put(o, "rotation_euler", f, q[1])
            e = s.get("empty")
            B.put(r["empty"], "location", f, e if e else FAR)
            sq = s.get("stone")
            for q, o in enumerate(r["stone"]):
                B.put(o, "location", f, sq[q][0] if sq else FAR)
                B.put(o, "rotation_euler", f, sq[q][1] if sq else Z3)
            sq = s.get("stars3")
            for q, o in enumerate(r["stars"]):
                B.put(o, "location", f, sq[q][0] if sq else FAR)
                B.put(o, "rotation_euler", f, sq[q][1] if sq else Z3)
            q = s.get("page")
            B.put(r["page"], "location", f, q[0] if q else FAR)
            B.put(r["page"], "rotation_euler", f, q[1] if q else Z3)
            B.put(r["page"], "scale", f, q[2] if q else (1, 1, 1))
            q = s.get("rod")
            B.put(r["rodroot"], "location", f, q[0] if q else FAR)
            for k, o in enumerate(r["rod"]):
                B.put(o, "rotation_euler", f, (0, (q[1] if k == 0 else q[2]) if q else 0, 0))
            q = s.get("line")
            v = V(q[1]) - V(q[0]) if q else up
            B.put(r["line"], "location", f, q[0] if q else FAR)
            B.put(r["line"], "scale", f, (1, 1, v.length))
            B.put(r["line"], "rotation_quaternion", f, up.rotation_difference(v))
            q = s.get("fish")
            B.put(r["fish"], "location", f, q[0] if q else FAR)
            B.put(r["fish"], "rotation_euler", f, (math.radians(-q[2]), 0, math.pi / 2) if q else Z3)
            B.put(r["ftail"], "rotation_euler", f, (0, 0, math.radians(q[3])) if q else Z3)
            for nm in ("oar", "flag"):
                q, o = s.get(nm), r["wave" if nm == "flag" else nm]
                B.put(o, "location", f, q[0] if q else FAR)
                B.put(o, "rotation_quaternion", f, up.rotation_difference(q[1]) if q else (1, 0, 0, 0))
            q = s.get("sign")
            B.put(r["sign"], "location", f, q[0] if q else FAR)
            B.put(r["sign"], "rotation_euler", f, (0, math.radians(4), q[1]) if q else Z3)
            q = s.get("hutat") or ((on(1.85, 1.15), 0.35) if s.get("hut") else None)
            B.put(r["hut"], "location", f, q[0] if q else FAR)
            B.put(r["hut"], "rotation_euler", f, (0, 0, q[1]) if q else Z3)
            bb = s.get("bubs")
            for q, o in enumerate(r["bubs"]):
                B.put(o, "location", f, bb[q][0] if bb else FAR)
                B.put(o, "scale", f, (bb[q][1],) * 3 if bb else (0.1,) * 3)
            BL.cloud(B, r["foamp"], f, t, s.get("dust"), FAR)
            lq = bool(s.get("lantern") and cq)
            B.put(lamp, "location", f, V(cq["at"]) + V((0, 0.10, 0.17)) if lq else FAR)
            B.put(lamp.data, "energy", f, 7 + 0.8 * math.sin(t * 3) if lq else 0)
            vis(r["glowb"], f, lq)
            B.put(r["glowb"], "location", f, V(cq["at"]) + V((0, 0.10, 0.17)) if lq else FAR)
            vis(r["shell"], f, i == 9 and t >= RUMBLE or i == 10)  # nobody has seen it yet
            vis(r["sand"], f, i != 10)
            vis(r["sand2"], f, i == 10)  # only what is left on its back
            B.put(r["shell"], "location", f, (0, 0, -0.95 * (1 - ss(t, RUMBLE, RUMBLE + 0.85)) if i == 9 else 0))
            # light
            L = s["lights"]
            B.put(r["sun"].data, "energy", f, L["sun"])
            B.put(r["sun"].data, "color", f, L.get("scol", (1, 1, 1)))
            B.put(r["sun"], "rotation_euler", f, V(L["sdir"]).to_track_quat("Z", "Y").to_euler())
            B.put(r["world"], f'nodes["{r["bg"]}"].inputs[1].default_value', f, L["sky"])
            B.put(r["world"], f'nodes["tint"].inputs[{r["tint"]}].default_value', f, (*L["tint"], 1))
            B.put(r["world"], 'nodes["storm"].inputs[0].default_value', f, L.get("storm", 0))
            B.put(r["blue"].data, "energy", f, L.get("blue", 0))
            for o in (r["nstars"], r["moon"]):
                vis(o, f, bool(L.get("stars")))
            c = (V(loc) - V(foc)).normalized()
            sd = V((-c.y, c.x, 0))
            for nm, dq, pw in (("char", c * 1.3 + sd * -0.8 + V((0, 0, 0.7)), L.get("char", 5)), ("fill", c * 2.6 + sd * 1.8 + V((0, 0, 1.2)), L.get("fill", 0))):
                B.put(r[nm], "location", f, V(foc) + dq)
                B.put(r[nm], "rotation_euler", f, dq.to_track_quat("Z", "Y").to_euler())
                B.put(r[nm].data, "energy", f, pw)
            live[f] = (a / FPS + t, t, s.get("sea") or {}, s.get("springs") or (), s.get("rain"), s.get("moving"))
    B.write(cuts)
    r["live"] = live


def before(r):
    """The sea, the drops and the rain are worked out for each frame."""

    def fn(f):
        T, t, q, sp, rain, mv = r["live"].get(f, (0, 0, {}, (), None, None))
        k = q.get("fast", 1.0)
        r["sea"].set(T * k if k != 1 else (t if mv or "c" in q else T), q.get("c", (0, 0)), q.get("amp", 1.0), q.get("level", 0.0), q.get("foam", ()), q.get("glow", 0.0))
        r["drops"].set(t, sp)
        r["rain"].set(t, rain)

    return fn
