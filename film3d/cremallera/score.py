"""A year of cloth: four pictures made of felt, one behind the other, each with a golden zip that a small red bird
opens. This file: the clock, the zips, how the cloth rolls away, and where the bird is. Only numpy (sound and picture
read it)."""

from __future__ import annotations

import math

import numpy as np

FPS, T, NW = 30, 3.7, 4
LOOP = T * NW
FRAMES = round(FPS * LOOP)
TS, RUN = 1.32, 1.18  # the zip starts to run, and how long it takes to leave the picture
ZST, ZEND = 6.9, 11.2
DIR = (-1, 1, -1, 1)  # down, up, down, up
GRAB = 0.88
TAPE = 0.46  # half the width of the strip of the zip
PITCH = 0.42  # from a tooth to the next one on the same side
RIB = 1.05  # the ribbon between the zip and the beak
PERCH = ((2.85, 1.2), (-2.75, 1.0), (2.5, 2.9), (-2.8, 3.3))  # from where it has a look at each picture


def ss(x, a, b):
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def keys(t, ks):
    """Smooth values between (time, value)."""
    if t <= ks[0][0]:
        return np.asarray(ks[0][1], float)
    for (a, x), (b, y) in zip(ks, ks[1:], strict=False):
        if t < b:
            w = float(ss(t, a, b))
            return np.asarray(x, float) * (1 - w) + np.asarray(y, float) * w
    return np.asarray(ks[-1][1], float)


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


def pop(x):
    """0 -> 1 with a spring."""
    x = np.clip(x, 0, 3)
    return np.where(x <= 0, 0.0, 1 - np.exp(-5.2 * x) * np.cos(7.5 * x))


def rel(k, t):
    """The clock of picture k: 0 when it is the one we look at, from -T to 3T."""
    return (t - k * T + T) % LOOP - T


def line(k, z):
    """Where its zip goes."""
    z = np.asarray(z, float)
    if k == 0:
        return 0.0 * z
    if k == 1:
        return 1.05 * np.sin(z * 0.40)
    if k == 2:
        return 0.17 * z
    return 0.78 * np.arcsin(0.93 * np.sin(z * 0.66)) / 1.1944


def slope(k, z):
    return (line(k, np.asarray(z) + 0.01) - line(k, np.asarray(z) - 0.01)) / 0.02


def run(u):
    """How far the zip has gone, along its way (it goes on for a while when it is out of the picture)."""
    tug = 0.16 * bump(u, 1.02, 0.09) + 0.24 * bump(u, 1.19, 0.09)
    w = max(0.0, (u - TS) / RUN)
    return -ZST + tug * (w == 0) + (ZST + ZEND) * w**1.55


def openness(k, z, u):
    """How much cloth has rolled away from the zip at height z."""
    e = np.maximum(0, run(u) - DIR[k] * np.asarray(z, float))
    e = e * e / (e + 0.8)
    return 0.15 * e + 6.6 * float(ss(u, TS + 0.05, TS + RUN + 0.78)) * (1 - np.exp(-e / 7.0))


def depth(u):
    """How far behind it hangs."""
    return float(keys(u, [(-9, 2.7), (-1.25, 2.7), (-0.42, 1.25), (0.25, 0.0)]))


def cloth(k, d, z, h, u, frame=False, side=None):
    """From the flat picture (d: from the zip, z: height, h: above the cloth) to space."""
    c = openness(k, z, u)
    sg = np.where(d < 0, -1.0, 1.0) if side is None else side
    a = d * sg
    r = 0.50 + 0.035 * np.minimum(c, 8)
    s = np.maximum(0, c - a)
    th = np.minimum(s / r, math.pi)
    X = np.where(s <= 0, a, c - r * np.sin(th) + np.maximum(0, s - math.pi * r))
    H = r * (1 - np.cos(th))
    H = H + 0.10 * np.sin(1.25 * z * DIR[k] + 11 * u) * np.minimum(1, s / 1.6) * np.minimum(1, c)  # it flutters
    nx, nh = np.sin(th), np.cos(th)
    x = line(k, z) + sg * (X + h * nx)
    P = np.stack([x, depth(u) - (H + h * nh), z], -1)
    if not frame:
        return P
    tx = np.stack([sg * np.cos(th) * sg, -np.sin(th) * -1.0 * sg * -1.0, 0 * th], -1)  # along +d
    nn = np.stack([sg * nx, -nh, 0 * th], -1)
    return P, tx, nn


def teeth(k):
    """Heights of the teeth of each side."""
    n = int(28 / PITCH)
    z = (np.arange(n) - n / 2) * PITCH
    return {1: z, -1: z + PITCH / 2}


def slider(k, u):
    """Where the zip's slider is, and the angle of its way (0 = vertical)."""
    p = run(u)
    z = DIR[k] * p
    zc = float(np.clip(z, -12, 12))
    return np.array([float(line(k, zc)), depth(u) - 0.16, z]), math.atan(float(slope(k, zc)))


def bird(t):
    """beak (where the point of the beak is), aim (angle of the beak in the picture: 0 = right, 90 = up), turn (towards
    us), flap (radians), hold (0..1)."""
    k = int(t // T) % NW
    u = t - k * T
    if u > 3.05:  # already in the next one
        k, u = (k + 1) % NW, u - T
    dr = DIR[k]
    sp, an = slider(k, u)
    tug = bump(u, 1.02, 0.09) + 1.4 * bump(u, 1.19, 0.09)
    hold = float(ss(u, GRAB - 0.05, GRAB))
    dd = np.array([math.sin(an), 0, math.cos(an)]) * dr
    rib = sp + np.array([0, -0.62, 0]) + dd * (RIB + 0.10 * tug)
    side = -1.0 if k % 2 else 1.0
    if u < GRAB:
        # it comes in, has a look around, and goes for the ribbon
        a = np.array([side * 7.6, -2.2, PERCH[k][1] - dr * 3.0])
        b = np.array([PERCH[k][0], -2.0, PERCH[k][1]])
        q = float(ss(u, -0.60, 0.22))
        p = a * (1 - q) + b * q + np.array([0, 0, 1.1 * math.sin(math.pi * q)])
        w = float(ss(u, 0.42, GRAB))
        p = p * (1 - w) + rib * w + np.array([0, -0.5, 0]) * math.sin(math.pi * w)
        p = p + np.array([0.06 * math.sin(u * 9), 0, 0.13 * math.sin(u * 13)]) * (1 - w)
        base = 180.0 if side > 0 else 0.0  # flying towards the middle
        look = float(ss(u, 0.0, 0.2) * (1 - ss(u, 0.42, 0.62)))
        aim, turn = base, 20 + 62 * look
        goal = (90.0 if dr < 0 else -90.0) + (18 if side > 0 else -18) * (1 if dr < 0 else -1)
        if base == 180 and goal < 0:
            goal += 360
        aim = aim * (1 - w) + goal * w
        turn = turn * (1 - w) + 34 * w
    else:
        p, turn = rib, 34.0
        aim = (90.0 if dr < 0 else -90.0) + (18 if side > 0 else -18) * (1 if dr < 0 else -1) + 5 * math.sin(u * 21) - math.degrees(an)
        if side > 0 and aim < 0:
            aim += 360
    hard = float(ss(u, TS - 0.35, TS))
    fl = 0.35 + (0.95 + 0.25 * hard) * math.sin(2 * math.pi * 6.0 * t)
    return dict(k=k, u=u, beak=p, aim=aim, turn=turn, flap=fl, hold=hold, side=side, tug=tug, effort=hard * (u >= GRAB) * (u < 3))
