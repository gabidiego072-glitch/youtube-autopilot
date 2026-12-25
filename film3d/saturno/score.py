"""Saturn on a lathe: when everything happens and the shape of the stone at every moment (numpy only; read by render.py
and audio.py). The axis of the lathe is x; the shape is a curve of points (x, r) that the tool changes. Metres, seconds."""

from __future__ import annotations

import math

import numpy as np

FPS, LOOP = 30, 17.0
FRAMES = round(LOOP * FPS)
RS, RI, RO, GAP = 0.30, 0.372, 0.665, (0.548, 0.566)  # planet, ring (inside, outside), the dark gap of the ring
XE, W0, TEN = 0.46, 0.022, 0.045  # half the length of the stone, half the thickness of the raw ring, what the lathe holds
ROUGH, RIGHT, LEFT = (0.30, 2.45), (2.70, 4.45), (4.75, 6.40)  # the three passes
RING, PART = (6.75, 8.55), (8.75, 9.15)  # the ring gets thin and grooved; then it comes free
FREE, POLISH = PART[1], (9.25, 10.15)
LIFT, DOCK = (10.05, 13.35), 13.35  # Saturn goes up to its place
SWAP, GRIP = 14.10, 16.05  # (out of the picture) a new stone is on the lathe; the lathe closes
BANDS = ["#7d5a3c", "#a87f55", "#d8b27c", "#f0dcae", "#c99c66", "#e6c891", "#f7ead0", "#b98352", "#ecd09a", "#d3a46c", "#f9eed6", "#c48d58", "#e9ca90", "#a06f45", "#f1dcae", "#d6ad75", "#efd6a4", "#b17e4f", "#8a6446"]
RINGS = [(0.0, "#4a4038"), (0.10, "#75675a"), (0.20, "#a99579"), (0.30, "#d8c6a4"), (0.38, "#b9a481"), (0.46, "#f3e8cf"), (0.54, "#cfbc98"), (0.60, "#efe1c3"), (0.655, "#2f2924"), (0.715, "#2f2924"), (0.74, "#d9c9a8"), (0.82, "#f1e5ca"), (0.88, "#ab9878"), (0.94, "#dccdae"), (1.0, "#8d7d66")]  # from r = 0.335 to RO
NOTES = [RI + 0.012 + (RO - RI - 0.03) * i / 15 for i in range(16)]  # the grooves: each one sounds


def ss(x, a, b):
    u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def go(t, span, p=1.0):
    return float(np.clip((t - span[0]) / (span[1] - span[0]), 0, 1)) ** p


def ball(x):
    """The planet, and the two stubs the lathe holds it by."""
    return np.maximum(np.sqrt(np.maximum(RS * RS - x * x, 0)), TEN * (np.abs(x) < XE + 0.01))


def drum(x):
    return 0.688 - 0.10 * ss(np.abs(x), 0.36, 0.47) - 0.004 * np.cos(x * 160)


def thin(r):
    """Half the thickness of the finished ring."""
    r = np.asarray(r, float)
    q = 0.0085 * (1 - 0.35 * ss(r, 0.60, RO)) * (1 - 0.5 * ss(RI + 0.05 - r, 0, 0.05))
    for n in NOTES:
        q = q - 0.0030 * np.exp(-(((r - n) / 0.0032) ** 2))
    q = np.where((r > GAP[0]) & (r < GAP[1]), 0.0012, q)
    return np.where(r < RI, 0.012, q)


# ------------------------------------------------------------ the tool: what it is doing at second t
def x_rough(t):
    return 0.49 - 0.98 * go(t, ROUGH)


def x_side(t, s):
    """The front that carves the right (s = 1) or left (s = -1) half of the ball: from the end to the ring."""
    u = go(t, RIGHT if s > 0 else LEFT)
    return 0.475 - (0.475 - W0) * (u + 0.10 * math.sin(math.pi * u))


def r_ring(t):
    return RO + 0.03 - (RO + 0.03 - RI) * go(t, RING)


def cone(xt):
    return 0.34 * float(np.clip((xt - W0) / 0.16, 0, 1))


def tool(t):
    """(x, r, lean in degrees towards +x, working?) of the tip."""
    if t < ROUGH[1] + 0.02:
        x = x_rough(max(t, ROUGH[0]))
        return x, float(drum(x)) + 0.10 * (1 - go(t, (0.0, ROUGH[0])) ** 0.5), 16.0, ROUGH[0] <= t <= ROUGH[1]
    for s, sp in ((1, RIGHT), (-1, LEFT)):
        if sp[0] <= t <= sp[1]:
            xt = x_side(t, s)
            z = 0.5 - 0.5 * math.cos(2 * math.pi * 5.5 * go(t, sp))
            lo, hi = float(ball(np.array(xt))), float(drum(np.array(max(W0, xt - 0.1))))
            hi = min(hi, 0.688)
            r = lo + (hi - lo) * z * float(ss(go(t, sp), 1.0, 0.86))
            return s * (xt - (r - lo) * cone(xt)), r, 34.0 * s, True
    if RING[0] <= t <= RING[1]:
        r = r_ring(t)
        return float(thin(r)) + 0.001, r, 62.0, True
    if PART[0] <= t <= PART[1]:
        u = go(t, PART)
        return 0.012 - 0.030 * u, (RI + RS) / 2 + 0.018 * math.sin(26 * u), 58.0, True
    keys = [(ROUGH[1], *tool(ROUGH[1])[:3]), (RIGHT[0], *tool(RIGHT[0])[:3]), (RIGHT[1], *tool(RIGHT[1])[:3]), (LEFT[0], *tool(LEFT[0])[:3]), (LEFT[1], *tool(LEFT[1])[:3]), (RING[0], *tool(RING[0])[:3]), (RING[1], *tool(RING[1])[:3]), (PART[0], *tool(PART[0])[:3]), (PART[1], *tool(PART[1])[:3])]
    for a, b in zip(keys, keys[1:], strict=False):
        if a[0] < t < b[0]:
            u = float(ss(t, a[0], b[0]))
            x, r, le = (a[k] + (b[k] - a[k]) * u for k in (1, 2, 3))
            return x, r + 0.16 * math.sin(math.pi * u) + (0.45 if a[0] == LEFT[0] or (a[1] * b[1] < 0) else 0) * math.sin(math.pi * u) * 0.5, le, False
    a, b = tool(PART[1]), (0.49, float(drum(np.array(0.49))) + 0.10, 16.0)
    u, v = float(ss(t, PART[1], PART[1] + 0.8)), float(ss(t, 15.4, 16.6))
    away = 0.62 * u * (1 - v)
    k = float(ss(t, 11, 12))
    return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + away, a[2] + (b[2] - a[2]) * k, False


# ------------------------------------------------------------ the shape
NC, NX, NW_ = 26, 200, 200  # points on: each end, each half, each face of the ring


def side_curve(t, s):
    """Half of the outline, from the end of the axis to the rim: x (>= 0) and r."""
    x = np.concatenate([np.linspace(XE, 0.31, 60, endpoint=False), 0.31 - (0.31 - W0) * np.linspace(0, 1, NX - 60) ** 0.8])
    x[-1] = W0
    xr = s * x
    # the first pass
    x1 = x_rough(t)
    r = np.where(xr >= x1, drum(xr), drum(xr) + (x1 - xr) / 0.5) if t < ROUGH[1] else drum(xr)
    # the half ball
    if t >= (RIGHT if s > 0 else LEFT)[0]:
        xt = x_side(t, s)
        lo = float(ball(np.array(xt)))
        q = max(cone(xt), 1e-4)
        r = np.where(x >= xt - 1e-9, ball(x), np.minimum(r, lo + (xt - x) / q))
    free = t >= FREE
    d0 = float(drum(np.array(W0)))
    rim = RS if free else float(RO + (d0 - RO) * (1 - ss(t, LEFT[0], LEFT[0] + 0.3)))
    if t >= FREE:
        r = np.sqrt(np.maximum(RS * RS - x * x, 0))
    # the face of the ring
    e = r[-1]
    if e >= rim - 0.002 or free:
        rw, xw = np.full(NW_, min(e, rim) if not free else e), np.full(NW_, W0)
        if free:
            xw = np.linspace(W0, 0.0, NW_)
            rw = np.sqrt(RS * RS - xw * xw)
    else:
        rw = np.linspace(e, rim, NW_)
        xw = np.full(NW_, W0)
        if t >= RING[0]:
            f = ss(rw, r_ring(t) - 0.003, r_ring(t) + 0.003)
            xw = xw + (thin(rw) - xw) * f
        if t >= PART[0]:
            u = go(t, PART)
            web = ss(rw, RI, RI - 0.004)
            xw = xw * (1 - web * u) if s > 0 else xw
            if s < 0:
                xw = xw * (1 - web * max(0.0, 2 * u - 1))
        xw[-1] *= 0.6
    if t < RIGHT[0] and x1 > xr[-1]:
        rw = np.full(NW_, r[-1])
    # the flat end, from the axis
    r0 = r[0] if not free else 0.0
    re = np.linspace(0, 1, NC, endpoint=False) * r0
    xe = np.full(NC, x[0]) + 0.02 * (1 - (re / max(r0, 1e-6)) ** 2) * (r0 > 0.1)
    if free:
        xe, x = np.full(NC, RS), np.minimum(x, RS)
    return np.concatenate([xe, x, xw]), np.concatenate([re, r, rw])


def curve(t):
    """The whole outline from the left end to the right end, (x, r)."""
    a, b = side_curve(t, -1), side_curve(t, 1)
    return np.concatenate([-a[0], b[0][::-1]]), np.concatenate([a[1], b[1][::-1]])


def ring_curves():
    """The finished ring as two closed outlines (inside, outside of the gap)."""
    out = []
    for a, b in ((RI, GAP[0]), (GAP[1], RO)):
        r = np.linspace(a, b, 120)
        h = thin(np.clip(r, a + 1e-4, b - 1e-4)) * np.sqrt(np.clip(1 - np.abs(2 * (r - a) / (b - a) - 1) ** 40, 0.02, 1))
        out.append((np.concatenate([h, -h[::-1]]), np.concatenate([r, r[::-1]])))
    return out


def rock(x, th):
    """The raw stone: radius at x and angle th (arrays of the same shape), with bumps and craters."""
    g = np.random.default_rng(5)
    u = np.clip(np.abs(x) / 0.53, 0, 1)
    r = 0.80 * (1 - u**2.6) ** 0.42
    for i in range(34):
        n, k = int(g.integers(0, 9)), g.uniform(-22, 22)
        r = r + 0.030 * (1.0 / (1 + 0.16 * (n + abs(k) / 3))) * np.cos(n * th + k * x + g.uniform(0, 6.3))
    for i in range(26):
        cx, ct, w = g.uniform(-0.40, 0.40), g.uniform(0, 2 * math.pi), g.uniform(0.05, 0.13)
        d = np.sqrt((x - cx) ** 2 + (0.72 * ((th - ct + math.pi) % (2 * math.pi) - math.pi)) ** 2) / w
        r = r - 0.40 * w * np.exp(-((d / 0.72) ** 4)) + 0.13 * w * np.exp(-(((d - 1.0) / 0.22) ** 2))
    return np.maximum(r, 0.05)


# ------------------------------------------------------------ turning
def turns(t):
    """Angle of the lathe in turns: a whole number of them in one loop."""
    ts = np.linspace(0, LOOP, 3401)
    v = 2.6 * (1 - ss(ts, 9.3, 10.3)) + 2.6 * ss(ts, GRIP + 0.10, LOOP + 0.0)
    c = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(ts))])
    c *= round(c[-1]) / c[-1]
    return float(np.interp(t, ts, c))


if __name__ == "__main__":
    for t in (0.0, 1.0, 2.5, 3.6, 4.5, 5.6, 6.5, 7.8, 8.6, 9.0, 9.2):
        x, r = curve(t)
        print(t, len(x), round(float(r.max()), 3), round(float(x.min()), 3), round(float(x.max()), 3), np.isnan(r).any(), tool(t))
