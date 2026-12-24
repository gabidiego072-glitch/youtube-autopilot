"""The room that is the dollhouse that stands in the room. One plan for picture and sound (numpy only).

The world repeats K times bigger each time: what is at x in one room is at K R(-TURN) (x - C) in the next one. The
camera and the dominoes climb one level per turn, so the last frame is the first one. Units: metres of a room."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

FPS, STEP, N = 60, 8, 64  # a domino falls every STEP frames; N dominoes per level
FRAMES = STEP * N  # one turn: 8.533 s, 4 bars at 112.5 bpm
DT = STEP / FPS
K, TURN = 7.0, math.radians(26)  # how much bigger the next room is, and how the dollhouse is turned in it
W, D, EAVE, RIDGE, WALL, SLAB = 4.4, 4.4, 3.0, 5.7, 0.12, 0.12  # inside width and depth, heights, wall and base
START, WAVE0 = -0.10, 28  # where in the turn of the camera the film begins, and the domino of room 0 that falls then
PRESS, SPLIT, SIDE = 54, 49, 3  # beat when the button goes down; the wide domino that also starts a side line of 3


def rot(a):
    c, s = math.cos(a), math.sin(a)
    return np.array(((c, -s, 0), (s, c, 0), (0, 0, 1.0)))


P0 = np.array((0.10, 2.72, SLAB / K))  # the front edge of the little floor, in the room
C = np.linalg.solve(np.eye(3) - rot(TURN) / K, P0)  # the only point that stays: the end of the infinite


def level(n, u=0.0):
    """(scale, angle about z) of room n seen by a camera at u; a point x of it is at scale * rot(angle) (x - C)."""
    return K ** (n - u), -TURN * (n - u)


def put(x, n, u=0.0):
    k, a = level(n, u)
    return k * (np.asarray(x, float) - C) @ rot(a).T


# ------------------------------------------------------------------ camera

ELEV, AZ = math.radians(19), math.radians(6)
HALF = math.radians(31.5)  # half of the vertical field of view
R0 = C[1] / (math.cos(ELEV) * math.cos(AZ))  # at u = 0 the camera crosses the open front of room 0


def when(f):
    """Turn of the camera at frame f (0 = the first one)."""
    p = START + f / FRAMES
    return p + 0.028 * math.sin(2 * math.pi * (p - 0.33))


def camera(u):
    """Position and target of the camera, in its own scale."""
    w = 2 * math.pi * u
    e, a = ELEV + math.radians(2.2) * math.sin(w + 0.4), AZ + math.radians(3.0) * math.sin(w + 2.0)
    pos = R0 * np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    return pos, np.array((0.0, 0.0, 0.0)) + R0 * np.array((0.0, 0.0, -0.012))


# ------------------------------------------------------------------ the line of dominoes

SHIFT = 0.57  # the wave leaves the dollhouse this long before the camera leaves the room
WD, TH, GAP = 0.50, 0.165, 0.45  # width, thickness and pitch of a domino, over its height


REACH = 1.115  # the line reaches this much further, so that it leaves the house head-on, between two dominoes


def _b(w):
    return -0.074 * np.sin(2 * (2 * w + 5.285) - 0.093) + 0.011 * np.sin(w + 4.72)


def path(s):
    """Points of the line on the floor at s (0: the edge of the dollhouse, 1: the edge of the room), from C."""
    s = np.asarray(s, float)
    w = 2 * math.pi * s
    psi = AZ - TURN * (s - SHIFT) + math.radians(1.6) * np.sin(w + 3.715) + math.radians(19.9) * np.sin(2 * w + 5.285)
    r = REACH * np.linalg.norm(P0[:2] - C[:2]) * K**s * np.exp(_b(w) - _b(0.0))  # wide lanes and round bends
    return np.stack((np.sin(psi) * r, -np.cos(psi) * r), -1)


_s = np.linspace(-1, 2, 60001)
_p = path(_s)
_l = np.concatenate(((0,), np.cumsum(np.linalg.norm(np.diff(_p, axis=0), axis=1))))
_one = np.interp(1, _s, _l) - np.interp(0, _s, _l)
Q = K ** (1 / N)  # each domino is this much bigger than the one before
H0 = _one * (Q - 1) / (GAP * (K - 1))  # height of domino 0


def height(i):
    return H0 * Q ** np.asarray(i, float)


OFF = 0.62  # the first domino of a level stands this much of a pitch beyond the edge of the house


def where(i):
    """(x, y, z, heading) of domino i (middle of the front edge of its base), from C, in the units of room 0; heading:
    angle of the direction it falls to."""
    i = np.asarray(i, float)
    n = np.floor(i / N)
    j = i - n * N
    l = np.interp(0, _s, _l) + _one * (Q ** (j + OFF) - 1) / (K - 1)  # noqa: E741
    s = np.interp(l, _l, _s)
    p, q = path(s), path(s + 1e-4) - path(s - 1e-4)
    k, t = K**n, -n * TURN
    c, z = np.cos(t), np.sin(t)
    return k * (c * p[..., 0] - z * p[..., 1]), k * (z * p[..., 0] + c * p[..., 1]), -k * C[2], np.arctan2(q[..., 1], q[..., 0]) + t


def side():
    """The side line of room 0, from C: (x, y, z, heading, height) of its dominoes, and the button (x, y, z, radius)."""
    x, y, z, a = (float(v) for v in where(SPLIT))
    h = float(height(SPLIT))
    p = np.array((x, y)) + 0.60 * h * np.array((-math.sin(a), math.cos(a)))
    res = []
    for i in range(1, SIDE + 1):
        hi = h * Q**i
        a += math.radians((10, 18, 23)[i - 1])
        p = p + GAP * hi / Q * np.array((math.cos(a), math.sin(a)))
        res.append((p[0], p[1], z, a, hi))
    b = p + 0.60 * hi * np.array((math.cos(a), math.sin(a)))
    return res, (b[0], b[1], z, 0.27 * hi)


# ------------------------------------------------------------------ how they fall


def _touch(a, b, dz, th_b, hb, wa=WD, wb=WD):
    """Angle at which a domino (height 1) that falls touches the next one. a, b: (x, y, heading) of the front edges of
    their bases; dz: how much higher the second one stands; th_b: angle of the second one; hb: its height."""
    ths = np.radians(np.arange(0, 88, 0.5))
    ca, sa, cb, sb = math.cos(a[2]), math.sin(a[2]), math.cos(b[2]), math.sin(b[2])
    bad = np.zeros(len(ths), bool)

    def depth(th):
        worst = np.full(np.shape(th), -9.0)
        for y in (-0.5, 0.0, 0.5):
            # the top front edge of the first one against the back of the second
            fx, fz = np.sin(th), np.cos(th)
            wx, wy = a[0] + fx * ca - y * wa * sa, a[1] + fx * sa + y * wa * ca
            dx, dy = wx - b[0], wy - b[1]
            u, v, w = dx * cb + dy * sb, -dx * sb + dy * cb, fz - dz
            x, z = u * math.cos(th_b) - w * math.sin(th_b), u * math.sin(th_b) + w * math.cos(th_b)
            ok = (z >= 0) & (z <= hb) & (np.abs(v) <= wb * hb * 0.52)
            worst = np.where(ok, np.maximum(worst, x + TH * hb), worst)
            # the top back edge of the second one against the front of the first
            px, pz = -TH * hb * math.cos(th_b) + hb * math.sin(th_b), TH * hb * math.sin(th_b) + hb * math.cos(th_b)
            wx, wy = b[0] + px * cb - y * wb * hb * sb, b[1] + px * sb + y * wb * hb * cb
            dx, dy = wx - a[0], wy - a[1]
            u, v, w = dx * ca + dy * sa, -dx * sa + dy * ca, pz + dz
            x, z = u * np.cos(th) - w * np.sin(th), u * np.sin(th) + w * np.cos(th)
            ok = (z >= 0) & (z <= 1) & (np.abs(v) <= wa * 0.52)
            worst = np.where(ok, np.maximum(worst, -x), worst)
        return worst

    bad = depth(ths) > 0
    if not bad.any():
        return float(ths[-1])
    k = int(np.argmax(bad))
    if k == 0:
        return 0.0
    lo, hi = ths[k - 1], ths[k]
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if depth(np.array(m)) > 0 else (m, hi)
    return float(lo)


def _law(u):
    """How far a domino has gone (0..1) between the push it gets and the one it gives."""
    return 0.45 * u + 0.55 * u * u


BACK = 26  # dominoes behind the wave that still move a little; further back they rest


def _table():
    """TH_[j, m]: angle of domino j (0..N-1) m frames after it was pushed, for m up to BACK * STEP."""
    i = np.arange(N + 1)
    x, y, z, a = where(i)
    h = height(i)
    pa = [((0.0, 0.0, a[j]), ((x[j + 1] - x[j]) / h[j], (y[j + 1] - y[j]) / h[j], a[j + 1]), (z[j + 1] - z[j]) / h[j], h[j + 1] / h[j]) for j in range(N)]
    t = np.zeros((N, BACK * STEP + 1))
    wide = lambda j: 2.35 * WD if j % N == SPLIT else WD  # noqa: E731
    first = [_touch(*pa[j][:3], 0.0, pa[j][3], wide(j), wide(j + 1)) for j in range(N)]
    for m in range(BACK * STEP + 1):
        for j in range(N):
            if m <= STEP:
                t[j, m] = first[j] * _law(m / STEP)
            else:
                t[j, m] = max(t[j, m - 1], _touch(*pa[j][:3], t[(j + 1) % N, m - STEP], pa[j][3], wide(j), wide(j + 1)))
    return t


def table():
    p = Path(__file__).parent / "fall.npz"
    key = np.array([K, TURN, GAP, TH, WD, SLAB, N, STEP, OFF, _one, SPLIT, BACK, REACH])
    if p.exists():
        d = np.load(p)
        if d["key"].shape == key.shape and np.allclose(d["key"], key):
            return d["t"]
    t = _table()
    np.savez_compressed(p, key=key, t=t.astype(np.float32))
    return t


def lean(i, wave):
    """Angle (radians from upright) of dominoes i when the wave is at domino `wave` (a number with decimals)."""
    t = table()
    i = np.asarray(i, int)
    m = np.clip((wave - i) * STEP, 0, BACK * STEP)
    a = np.floor(m).astype(int)
    b = np.minimum(a + 1, BACK * STEP)
    j = i % N
    return t[j, a] + (m - a) * (t[j, b] - t[j, a])


LAST = math.radians(76)  # the side line's last domino lies on the button like this when it touches it


def side_lean(wave):
    """Angles of the side line of room 0, and how far the button is pressed (0..1)."""
    t = table()
    res = []
    free = BACK * STEP
    # the last one falls alone: slowly at first, flat on the button at PRESS
    w = wave - (SPLIT + SIDE)
    u = min(max(w / (PRESS - SPLIT - SIDE), 0.0), 1.0)
    press = 1 - math.exp(-9 * max(0.0, wave - PRESS)) * math.cos(5 * max(0.0, wave - PRESS))
    last = LAST * (0.22 * u + 0.78 * u**2.6) + math.radians(4.5) * press * (wave > PRESS)
    j = SPLIT + 4  # these two of the main line, far from bends, tell how one leans when the next one leans
    after, before = t[j + 1, : free + 1 - STEP], t[j, STEP:]
    a = last
    for i in range(SIDE - 1, 0, -1):  # each one leans on the one in front of it
        m = (wave - SPLIT - i) * STEP
        a = float(np.interp(m, np.arange(STEP + 1), t[j, : STEP + 1])) if m <= STEP else float(np.interp(a, after, before))
        res.insert(0, a)
    return [*res, last], press


# ------------------------------------------------------------------ light


def lit(n, wave):
    """How lit room n is: (lamp 0..1, how far along the string of bulbs the light has run 0..1)."""
    t = (wave - PRESS - n * N) * DT
    return min(max((t - 0.05) / 0.5, 0), 1) ** 0.8 if t > 0 else 0.0, min(max(t / 1.1, 0), 1)


if __name__ == "__main__":
    print("C", C.round(3), "R0", round(R0, 3), "line", round(_one, 2), "growth", round(Q, 4), "h", [round(float(height(i)), 3) for i in (0, 32, 64)])
    a, b = where(np.arange(N)), where(np.arange(N) + N)
    k, t = level(1)
    c = np.stack((a[0], a[1], a[2] * np.ones(N)), -1) * k @ rot(t).T
    print("closes", max(np.abs(c[:, i] - b[i]).max() for i in range(3)))
    t = table()
    print("touch", np.degrees(t[:, STEP]).round(1)[::6], "rest", np.degrees(t[:, -1]).round(1)[::6])
    print("rest: least", np.degrees(t[:, -1]).min().round(1), np.degrees(t[:, -1]).argmin(), "most", np.degrees(t[:, -1]).max().round(1), np.degrees(t[:, -1]).argmax())
    print("button", side()[1], "in the room", np.array(side()[1][:3]) + C)
