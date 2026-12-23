"""The clock of the pop-up book: how every board turns, when each world stands up, and the flight of the dragon.
Plain maths (no Blender), read by the picture and by the sound."""

from __future__ import annotations

import math

import numpy as np

FPS = 24
END = 22.0
FRAMES = round(END * FPS)
OPEN, TURN1, TURN2, SHUT = (0.15, 1.35), (4.35, 5.55), (8.55, 9.75), (19.55, 21.0)
SLAM = 20.98
LIGHTS = 10.35  # the castle lights up
BIRTH, DIVE = 11.0, 19.35  # the dragon's nose leaves the page, its tail is back inside
DELTA = math.radians(13)  # how far the feet of a layer open into a V: it is what makes it stand up


def ss(t, a, b):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def swing(t, a, b):
    """0 to 1 like a heavy page: slow to leave, quick over the top, a soft landing."""
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return 0.5 - 0.5 * math.cos(math.pi * x**1.15)


def slam(t):
    x = min(1.0, max(0.0, (t - SHUT[0]) / (SLAM - SHUT[0])))
    return x**2.3


def boards(t):
    """Angles (degrees, 0 = lying to the right, 180 = to the left) of cover, leaf 1, leaf 2 and back."""
    s = 1 - slam(t)
    return [180 * swing(t, *OPEN) * s, 180 * swing(t, *TURN1) * s, 180 * swing(t, *TURN2) * s, 0.0]


def jiggle(t):
    """Extra fold (degrees) of what has just stood up: card is springy."""
    out = 0.0
    for a in (OPEN[1], TURN1[1], TURN2[1]):
        u = t - a + 0.10
        if u > 0:
            out += 2.6 * math.exp(-4.2 * u) * abs(math.sin(11 * u))
    return out


# the flight: points it passes through, from the gate of the castle and back
WAY = np.array(
    [
        (0.00, -0.12, -0.60),
        (0.00, -0.14, 0.00),
        (0.02, -0.34, 0.62),
        (0.34, -0.52, 1.10),
        (0.74, -0.05, 1.38),
        (0.36, 0.52, 1.62),
        (-0.42, 0.48, 1.82),
        (-0.76, -0.10, 1.92),
        (-0.34, -0.74, 1.80),
        (0.36, -0.88, 1.58),
        (0.72, -0.35, 1.66),
        (0.46, 0.34, 2.02),
        (-0.26, 0.42, 2.34),
        (-0.66, -0.08, 2.36),
        (-0.46, -0.72, 2.02),
        (0.04, -1.08, 1.56),
        (0.44, -0.92, 1.46),
        (0.66, -0.36, 1.90),
        (0.30, 0.08, 2.42),
        (-0.06, -0.10, 2.30),
        (-0.06, -0.20, 1.60),
        (0.00, -0.16, 0.80),
        (0.00, -0.12, 0.00),
        (0.00, -0.12, -1.20),
        (0.00, -0.12, -4.40),
    ]
)
LONG = 3.0  # the dragon, nose to tail


def _spline(p, n=60):
    out = []
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1 : i + 3]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.vstack([*out, p[-1:]])


CURVE = _spline(WAY)
ARC = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(CURVE, axis=0), axis=1))])


def at(s):
    return np.array([np.interp(s, ARC, CURVE[:, k]) for k in range(3)])


def arc_of(k):
    return float(ARC[k * 60])


S_OUT, S_FACE, S_IN = arc_of(1), arc_of(15), arc_of(22)


def nose(t):
    """How far along its way the nose is."""
    k = [(BIRTH - 0.5, 0.0), (BIRTH, S_OUT), (12.3, S_OUT + 1.75), (15.75, S_FACE - 0.15), (16.9, S_FACE + 0.35), (18.15, S_IN), (DIVE, S_IN + LONG + 0.25), (END, S_IN + LONG + 0.3)]
    x, y = zip(*k, strict=True)
    # monotone cubic: no stops, no jumps
    x, y = np.array(x), np.array(y)
    h, m = np.diff(x), np.diff(y) / np.diff(x)
    d = np.concatenate([[m[0]], [0 if m[i] * m[i + 1] <= 0 else 2 * m[i] * m[i + 1] / (m[i] + m[i + 1]) for i in range(len(m) - 1)], [0]])
    if t <= x[0]:
        return 0.0
    if t >= x[-1]:
        return float(y[-1])
    i = int(np.searchsorted(x, t) - 1)
    u = (t - x[i]) / h[i]
    return float((2 * u**3 - 3 * u**2 + 1) * y[i] + (u**3 - 2 * u**2 + u) * h[i] * d[i] + (-2 * u**3 + 3 * u**2) * y[i + 1] + (u**3 - u**2) * h[i] * d[i + 1])


def body(t, back):
    """A point of the dragon `back` behind its nose, with the wave that swims down its body."""
    s = nose(t) - back
    p = at(s)
    g = at(s + 0.02) - at(s - 0.02)
    g /= np.linalg.norm(g) + 1e-9
    side = np.cross(g, (0, 0, 1))
    n = np.linalg.norm(side)
    side = side / n if n > 0.15 else np.array([1.0, 0, 0])
    w = 0.055 * min(1, back / 0.5) * math.sin(5.2 * back - 6.5 * t)
    w *= ss(p[2], 0.15, 0.9)
    return p + side * w + np.array([0, 0, 0.6 * w]), s
