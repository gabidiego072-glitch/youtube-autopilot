"""Something is behind the pins (numpy only): the red dot, what follows it from the other side, and the height of every
pin at every moment of the loop. Read by render.py and audio.py. The wall is the plane x, z; one unit = ten pins."""

from __future__ import annotations

import math

import numpy as np

FPS, LOOP = 30, 12.8
RET = LOOP - 1.42  # the dot comes back
FRAMES = round(FPS * LOOP)
D = 0.1  # between pins
POKES = ((1.48, 1.2, 2.2, 14.0), (2.24, -1.7, 3.0, -22.0))  # when, where, turn of the paw
SLAM, SLAMX = 2.98, (-0.2, -0.6)
SWEEP = (3.35, 5.25)  # the paw runs after the dot
STALK = (5.75, 7.55)  # two ears cross the wall like fins
FACE = 7.85  # hello
NOSE = 9.45  # the dot sits on its nose
AH = (10.25, 10.68)  # ah... ah...
CHOO = 11.05
FC = (0.0, 0.1)  # where the face is
START = 1.24  # the video opens here, a blink before the first poke (and closes here)


def ss(t, a, b):
    x = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def spline(keys, t, loop=None):
    """A smooth curve through (time, values...); with `loop` it closes on itself."""
    k = np.array(keys, float)
    if loop:
        k = np.vstack([k[-2:] - np.eye(1, k.shape[1])[0] * loop, k, k[:2] + np.eye(1, k.shape[1])[0] * loop])
    ts, v = k[:, 0], k[:, 1:]
    i = int(np.clip(np.searchsorted(ts, t, side="right") - 1, 1, len(ts) - 3))
    h = ts[i + 1] - ts[i]
    m0 = (v[i + 1] - v[i - 1]) / (ts[i + 1] - ts[i - 1]) * h
    m1 = (v[i + 2] - v[i]) / (ts[i + 2] - ts[i]) * h
    u = (t - ts[i]) / h
    return (2 * u**3 - 3 * u**2 + 1) * v[i] + (u**3 - 2 * u**2 + u) * m0 + (-2 * u**3 + 3 * u**2) * v[i + 1] + (u**3 - u**2) * m1


def circle(t):
    """Where the dot is while it runs in circles."""
    u = (t - 3.25) / 2.0
    a = -0.35 - 2 * math.pi * 1.38 * (u + 0.06 * math.sin(2 * math.pi * u))
    r = 3.05 - 0.55 * u
    return r * math.cos(a) * 0.98, 0.75 + r * math.sin(a) * 1.25


def dot(t):
    """The red dot: x, z, brightness."""
    t = t % LOOP
    jx, jz = 0.05 * math.sin(41 * t), 0.05 * math.sin(53 * t + 1)
    go = lambda a, b, p, q: tuple(p[i] + (q[i] - p[i]) * float(ss(t, a, b)) for i in (0, 1))  # noqa: E731
    if t >= RET or t < 1.0:
        u = t - RET if t >= RET else t + LOOP - RET
        x, z = spline([(-0.3, -3.6, -12.5), (0.0, -2.8, -10.5), (0.7, -1.9, -5.6), (1.3, 0.9, -3.0), (1.9, 1.9, 0.2), (2.45, 1.25, 2.15), (2.9, 1.2, 2.2), (3.2, 1.2, 2.2)], u)
        return x, z, 1.0
    if t < 1.50:
        return 1.2 + jx, 2.2 + jz, 1.0
    if t < 2.26:
        x, z = go(1.50, 1.64, (1.2, 2.2), (-1.7, 3.0))
        return x + jx, z + jz, 1.0
    if t < 3.0:
        x, z = go(2.26, 2.42, (-1.7, 3.0), SLAMX)
        return x + jx, z + jz, 1.0
    if t < 3.25:
        x, z = go(3.0, 3.25, SLAMX, circle(3.25))
        return x, z, 1.0
    if t < 5.25:
        return (*circle(t), 1.0)
    e = circle(5.25)
    if t < 7.5:
        x, z = go(5.25, 5.6, e, (0.2, 0.9))
        return x + jx, z + jz, 1.0
    if t < 11.0:
        k = [(7.3, 0.2, 0.9), (7.5, 0.2, 0.9), (7.9, 0.0, 3.0), (8.3, -2.3, 2.3), (8.75, 2.2, 2.4), (9.1, 0.9, 1.4), (NOSE - 0.1, 0.0, -0.55), (NOSE + 0.1, 0.0, -0.62), (10.4, 0.0, -0.62), (11.2, 0.0, -0.60)]
        x, z = spline(k, t)
        return x + 0.5 * jx, z + 0.5 * jz, 1.0
    return 0.0 + 9 * (t - 11.0), -0.6 + 26 * (t - 11.0), float(max(0, 1 - (t - 11.0) / 0.3))  # sneezed away


# ------------------------------------------------------------ shapes that push from behind
LOW = -9.0


def ell(x, z, cx, cz, cy, rx, rz, ry, a=0.0):
    """The front of an egg: how far it comes out at each pin."""
    dx, dz = x - cx, z - cz
    if a:
        c, s = math.cos(a), math.sin(a)
        dx, dz = c * dx + s * dz, -s * dx + c * dz
    u2 = (dx / rx) ** 2 + (dz / rz) ** 2
    return np.where(u2 < 1, cy + ry * np.sqrt(np.clip(1 - u2, 0, 1)), cy - 6 * (np.sqrt(u2) - 1) * min(rx, rz))


def cap(x, z, a, b, ra, rb, ya, yb, k=1.0):
    """A finger from a to b, with its radius and its height at both ends."""
    ax, az, bx, bz = *a, *b
    ex, ez = bx - ax, bz - az
    s = np.clip(((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez + 1e-9), 0, 1)
    d = np.hypot(x - ax - s * ex, z - az - s * ez)
    r, y = ra + (rb - ra) * s, ya + (yb - ya) * s
    u = d / r
    return np.where(u < 1, y + k * r * np.sqrt(np.clip(1 - u * u, 0, 1)), y - 6 * (u - 1) * r)


def union(hs, k=0.10):
    h = np.stack(hs)
    m = h.max(0)
    return m + k * np.log(np.exp((h - m) / k).sum(0))


def dent(x, z, cx, cz, rx, rz, a=0.0, p=2):
    dx, dz = x - cx, z - cz
    if a:
        c, s = math.cos(a), math.sin(a)
        dx, dz = c * dx + s * dz, -s * dx + c * dz
    return np.exp(-(((dx / rx) ** 2 + (dz / rz) ** 2) ** p))


def paw(x, z, cx, cz, e, a=0.0, arm=0.0, s=1.0):
    """A cat's paw seen from below: a cushion, a big bean and four little ones. e: how far out."""
    c, q = math.cos(a), math.sin(a)
    X, Z = (c * (x - cx) + q * (z - cz)) / s, (-q * (x - cx) + c * (z - cz)) / s
    b = -2.2 + 2.2 * e
    hs = [ell(X, Z, 0, -0.10, b, 1.25, 1.18, 0.95)]
    for tx, tz, ta in ((-1.02, 0.80, 0.45), (-0.36, 1.26, 0.14), (0.36, 1.26, -0.14), (1.02, 0.80, -0.45)):
        hs.append(ell(X, Z, tx, tz, b + 0.05, 0.47, 0.58, 0.80, ta))
    if arm:
        hs.append(cap(X, Z, (0, -0.6), (0.0, -0.6 - 6.5 * arm), 0.98, 1.05, b - 0.25, b - 1.7, 0.85))
    h = union(hs, 0.07)
    beans = [ell(X, Z, 0, -0.28, 0, 0.60, 0.44, 0.42), ell(X, Z, -0.36, -0.52, 0, 0.32, 0.30, 0.34), ell(X, Z, 0.36, -0.52, 0, 0.32, 0.30, 0.34)]
    beans += [ell(X, Z, tx * 1.02, tz * 1.04, 0, 0.23, 0.30, 0.34, ta) for tx, tz, ta in ((-1.02, 0.80, 0.45), (-0.36, 1.26, 0.14), (0.36, 1.26, -0.14), (1.02, 0.80, -0.45))]
    return h + np.clip(np.max(np.stack(beans), 0), 0, 1) * (h > b - 0.2)


def face(x, z, cx, cz, e, look=(0.0, 0.0), pupil=0.3, lid=0.0, squash=0.0, mouth=0.0, ears=0.0, brow=0.0, roll=0.0, whisk=1.0):
    """A kitten pushing its face through. e 0..1: how far; look: where its pupils are; ears: extra height of the ears."""
    c, q = math.cos(roll), math.sin(roll)
    X, Z = c * (x - cx) + q * (z - cz), -q * (x - cx) + c * (z - cz)
    b = -3.4 + 3.4 * e
    out = np.hypot(X, Z) > 7.5
    hs = [
        ell(X, Z, 0, 0.35, b, 3.35, 2.85, 1.95),
        ell(X, Z, -1.95, -0.95, b, 1.65, 1.45, 1.75),
        ell(X, Z, 1.95, -0.95, b, 1.65, 1.45, 1.75),
        ell(X, Z, 0, -2.15, b + 0.05, 1.25, 0.85, 1.75),
        ell(X, Z, -0.62, -1.32, b + 0.55, 0.92, 0.78, 1.75 - 0.4 * squash),
        ell(X, Z, 0.62, -1.32, b + 0.55, 0.92, 0.78, 1.75 - 0.4 * squash),
        ell(X, Z, 0, 0.15, b + 0.2, 0.75, 1.25, 1.95),
    ]
    for k in (-1, 1):
        hs.append(cap(X, Z, (k * 2.0, 1.85), (k * 2.78, 4.55), 1.18, 0.16, b + 0.35 + 0.62 * ears, b + 0.35 + ears, 0.80))
    h = union(hs, 0.14)
    for k in (-1, 1):  # the inside of the ears
        h = h - 0.75 * dent(X, Z, k * 2.36, 3.05, 0.40, 0.95, -k * 0.28, 2) * (0.4 + 0.6 * e)
    # eyes: a socket, a ball, a pupil that is a hole
    for k in (-1, 1):
        ex, ez = k * 1.42, 0.42
        h = h - 0.42 * dent(X, Z, ex, ez, 1.10, 1.02, 0, 2)
        ball = ell(X, Z, ex, ez, b + 1.05, 1.00, 0.98, 1.05)
        eye = ball > h
        h = np.maximum(h, ball)
        px, pz = ex + 0.40 * look[0], ez + 0.36 * look[1]
        if len(look) > 2:
            px -= k * 0.34 * look[2]  # cross-eyed
        line = ez + 1.0 - 1.42 * lid + (0.34 * ((X - ex) / 0.9) ** 2 if lid > 0.75 else -0.10 * ((X - ex) / 0.9) ** 2)
        open_ = np.clip((line - Z) / 0.10, 0, 1) * (1 - float(ss(lid, 0.80, 0.92)))
        h = h - 1.35 * dent(X, Z, px, pz, 0.12 + 0.44 * pupil, 0.60, 0, 3) * eye * open_
        h = h + 0.42 * dent(X, Z, px + 0.20, pz + 0.24, 0.16, 0.16, 0, 2) * eye * open_ * 1.6  # the glint
        h = h + 0.14 * (1 - open_) * eye - (0.55 + 0.35 * (lid > 0.75)) * np.exp(-(((Z - line) / 0.10) ** 4)) * eye * (lid > 0.02)
        h = h + brow * 0.30 * dent(X, Z, ex, ez + 1.35, 0.85, 0.24, k * 0.18, 2)
    # nose, the line under it, the mouth
    no = np.maximum(ell(X, Z, 0, -0.62, b + 1.55, 0.46, 0.26, 1.20 - 0.5 * squash), ell(X, Z, 0, -0.80, b + 1.55, 0.24, 0.24, 1.15 - 0.5 * squash))
    h = np.maximum(h, no)
    h = h - 0.75 * dent(X, Z, 0, -1.42, 0.075, 0.42, 0, 3) * (mouth < 0.3)
    if mouth > 0:
        h = h - 2.4 * mouth * dent(X, Z, 0, -1.98, 0.18 + 0.55 * mouth, 0.10 + 0.62 * mouth, 0, 3)
    # the stripes of a tabby
    for sx, sz, a, l in ((0, 2.35, 0, 0.62), (-0.75, 2.20, 0.22, 0.55), (0.75, 2.20, -0.22, 0.55)):
        h = h - 0.40 * dent(X, Z, sx, sz, 0.13, l, a, 2) * np.clip(e * 2 - 1, 0, 1)
    for k in (-1, 1):
        for sz in (-0.35, -1.0):
            h = h - 0.32 * dent(X, Z, k * 2.95, sz, 0.50, 0.12, k * 0.18, 2) * np.clip(e * 2 - 1, 0, 1)
    if whisk:
        for k in (-1, 1):
            for wz, up in ((-1.05, 0.55), (-1.35, 0.05), (-1.65, -0.45)):
                w = cap(X, Z, (k * 1.2, wz), (k * 4.7, wz + up), 0.085, 0.06, b + 2.35, 0.55 * whisk + min(0, b), 1.0)
                h = np.maximum(h, w)
    return np.where(out & (h < 0.2), LOW, h)


def ring(x, z, t, at, cx, cz, amp, c=9.0, wl=2.4, tau=0.7, walls=False):
    """The wave a knock leaves in the pins."""
    age = (t - at) % LOOP
    if age <= 0 or age > 4 * tau + 1.2:
        return 0.0
    out = 0.0
    src = [(cx, cz, 1.0)]
    if walls:  # it comes back from the frame
        src += [(cx, -20.5 - cz, 0.7), (cx, 20.5 - cz, 0.7), (-15.0 - cx, cz, 0.5), (15.0 - cx, cz, 0.5)]
    for sx, sz, g in src:
        r = np.hypot(x - sx, z - sz)
        d = r - c * age
        out = out + g * np.exp(-((d / (1.3 * wl)) ** 2)) * np.sin(2 * math.pi * d / wl + 1.2) / np.sqrt(1 + 0.35 * r)
    return amp * out * math.exp(-age / tau) * min(1, age / 0.06)


def press(t, x, z, trail=False):
    """What is touching the pins from behind at second t."""
    hs = [np.full_like(x, LOW)]
    for at, px, pz, tilt in POKES:
        e = float(ss(t, at - 0.13, at) * (1 - ss(t, at + 0.26, at + 0.52)))
        if e > 0:
            hs.append(paw(x, z, px, pz - 0.3, 0.10 + 0.95 * e, math.radians(tilt), 1.0))
    e = float(ss(t, SLAM - 0.12, SLAM) * (1 - ss(t, SLAM + 0.24, SLAM + 0.45)))
    if e > 0:
        for k in (-1, 1):
            hs.append(paw(x, z, SLAMX[0] + k * 1.45, SLAMX[1] - 0.3, 0.10 + 0.98 * e, -k * 0.14, 1.0))
    e = float(ss(t, SWEEP[0], SWEEP[0] + 0.22) * (1 - ss(t, SWEEP[1] - 0.05, SWEEP[1] + 0.25)))
    if e > 0:
        px, pz = circle(min(t - 0.17, 5.25))
        qx, qz = circle(min(t - 0.10, 5.25))
        hs.append(paw(x, z, px, pz, 0.10 + 0.92 * e, math.atan2(-(qx - px), qz - pz), 0.75, 0.92))
    a, b = STALK
    if a < t < CHOO + 0.4:
        u = float(np.clip((t - a) / (b - a), 0, 1))
        wig = 0.45 * math.sin(2 * math.pi * 1.6 * u) * (1 - u)
        cx, cz = FC[0] + 1.9 * math.sin(3.6 * u + 0.4) * (1 - u) ** 0.8, FC[1] - 11.9 * (1 - u) ** 1.15 - 1.6 * (1 - float(ss(t, b, FACE)))
        e = 0.20 + 0.82 * float(ss(t, b + 0.06, FACE + 0.02))
        spr = math.exp(-max(0, t - FACE) / 0.22) * math.sin(max(0, t - FACE) * 17) * 0.10
        fin = 3.9 * float(ss(t, a, a + 0.25)) * (1 - float(ss(t, b + 0.05, FACE)))
        dx, dz, _ = dot(min(t, 10.9))
        lk = [float(np.clip((dx - cx) / 2.4, -1, 1)), float(np.clip((dz - cz - 0.42) / 2.2, -1, 1)), float(ss(t, NOSE - 0.12, NOSE + 0.05))]
        dil = 0.42 + 0.58 * float(ss(t, NOSE + 0.12, NOSE + 0.38))
        bl = math.exp(-(((t - 8.52) / 0.075) ** 2)) + math.exp(-(((t - 9.98) / 0.07) ** 2))
        i1, i2 = float(ss(t, AH[0], AH[0] + 0.2)), float(ss(t, AH[1], AH[1] + 0.22))
        go = float(ss(t, CHOO - 0.07, CHOO))
        lid = max(0.10, bl, 0.62 * i1, 0.95 * i2, go)
        inh = 0.5 * i1 + 0.5 * i2
        e += spr + 0.05 * math.sin(2 * math.pi * 0.9 * (t - FACE)) * (t > FACE) + 0.02 * inh * (1 - go) + 0.30 * go
        e -= 1.55 * float(ss(t, CHOO + 0.03, CHOO + 0.28))
        zz = cz + 0.75 * inh * (1 - go) - 0.55 * go
        hs.append(face(x, z, cx, zz, e, lk, dil * (1 - 0.5 * i1), lid, 0.6 * go, 0.12 * i1 + 0.55 * i2 * (1 - go) + 1.0 * go, fin, 1.0 * i1 * (1 - go) - 1.0 * go, wig * 0.4 + 0.10 * math.sin(2 * math.pi * 0.45 * (t - FACE)) * (t > FACE) * (1 - i1), 0.0 if trail else float(ss(t, FACE - 0.05, FACE + 0.25))))
    return np.max(np.stack(hs), 0)


BACK = 7.5  # units a second: how fast a pin slides back


def height(t, x, z):
    """How far every pin is out."""
    t = t % LOOP
    h = press(t, x, z)
    n = 14 if t < 5.7 else 6
    for j in range(1, n + 1):
        dt = 0.21 * j / n
        h = np.maximum(h, press((t - dt) % LOOP, x, z, True) - BACK * dt)
    w = 2 * math.pi / LOOP
    base = 0.075 * (np.sin(0.75 * x + 0.32 * z + 3 * w * t) + np.sin(-0.42 * x + 0.66 * z + 4 * w * t + 1) + 0.8 * np.sin(0.95 * z - 5 * w * t + 2) + 0.6 * np.sin(1.4 * x - 0.5 * z + 7 * w * t))
    r = 0.0
    for at, px, pz, _ in POKES:
        r = r + ring(x, z, t, at, px, pz, 0.55)
    r = r + ring(x, z, t, SLAM, *SLAMX, 0.95) + ring(x, z, t, FACE, *FC, 0.8, 8.0, 2.8)
    r = r + ring(x, z, t, CHOO, 0, -1.2, 3.1, 10.5, 3.2, 1.0, True) + ring(x, z, t, CHOO + 0.16, 0, -1.2, 1.6, 10.5, 2.0, 0.9)
    dx, dz, g = dot(t)
    r = r + 0.10 * g * np.exp(-((np.hypot(x - dx, z - dz) / 0.7) ** 2))  # the light tickles
    s = np.maximum(0.22 + base + r, 0)
    k = 0.10
    m = np.maximum(s, h)
    return m + k * np.log1p(np.exp(-np.abs(s - h) / k))


CAM = [  # second, camera x y z, looking at x y z, lens
    (0.0, 0.0, -22.4, 0.0, 0.0, 0, 0.0, 50),
    (0.85, -2.6, -17.5, -1.2, 0.5, 0, 1.0, 50),
    (1.55, -4.4, -13.2, -0.6, 0.55, -0.6, 1.9, 48),
    (2.3, 1.6, -13.2, -0.8, -0.9, -0.6, 2.1, 48),
    (3.0, 2.6, -13.8, -3.6, 0.0, -0.6, -0.1, 46),
    (3.9, -3.5, -16.0, -5.2, 0.0, -0.6, 0.6, 46),
    (4.9, -7.2, -15.0, -3.0, 0.0, -0.6, 0.5, 46),
    (5.7, -4.2, -13.5, -7.6, -0.1, -0.5, -2.6, 46),
    (6.6, 1.0, -12.6, -9.4, 0.1, -0.5, -2.0, 46),
    (7.5, 1.6, -15.4, -6.6, 0.05, -0.8, -0.2, 46),
    (8.1, 0.7, -19.0, -2.2, 0.0, -0.6, 0.25, 48),
    (9.3, -0.7, -17.6, -0.9, 0.0, -0.8, 0.25, 48),
    (10.3, -0.3, -15.6, -0.9, 0.0, -0.8, 0.15, 48),
    (11.0, 0.0, -14.8, -1.1, 0.0, -0.8, 0.10, 48),
    (11.5, 0.2, -20.8, -1.4, 0.0, -0.3, -0.2, 48),
    (12.15, 2.2, -21.8, -1.0, 0.0, 0, 0.0, 50),
]


def camera(t):
    c = spline(CAM, t % LOOP, LOOP)
    a = (t % LOOP) - CHOO
    if a > 0:
        q = 0.35 * math.exp(-a / 0.22)
        c[0] += q * math.sin(83 * a)
        c[2] += q * math.sin(97 * a + 1)
        c[5] += 0.4 * q * math.sin(91 * a)
    return c


def grid(w=16.0, h=26.0):
    """The pins, like bees would place them: x, z."""
    nx, nz = int(w / D), int(h / (D * math.sqrt(3) / 2))
    i, j = np.meshgrid(np.arange(nx), np.arange(nz))
    x = (i - nx / 2 + 0.25 + 0.5 * (j % 2)) * D
    z = (j - nz / 2) * D * math.sqrt(3) / 2
    return x.ravel(), z.ravel()
