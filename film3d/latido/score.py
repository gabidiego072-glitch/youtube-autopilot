"""The clock of the film: where every piece is at any moment. Plain numpy, so the picture and the sound share it.

Time runs in beats (phi) and one turn of the loop is 16: the last piece clicks in (0), the heart is whole for one beat,
the piece bursts into a puzzle of 57 (1), and they land in three laps round the hole, 32 + 16 + 8, slower each time.
The 57th hovers and is the last piece of the next turn, with everything N times smaller and the camera N times nearer.

Lengths are in pieces of the level that is moving. x is right and y up on the screen (the grid is turned 45 degrees)."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

BPM, FPS, CYCLE = 120, 60, 16
BEAT = 60 / BPM
FRAMES = round(CYCLE * BEAT * FPS)
START = 14.7  # the beat of the first frame: a quiet moment, and the last snap comes 0.65 s later
FRONT = 0.60  # what floats goes this much towards the camera for each unit it goes up, so it stays over the hole
POP = 1.0
THICK = 0.32
D = json.loads(Path(__file__).with_name("pieces.json").read_text())
N, SPAN = D["n"], D["span"]
C45 = math.sqrt(0.5)


def turn(p):
    p = np.asarray(p, float)
    return np.stack([(p[..., 0] - p[..., 1]) * C45, (p[..., 0] + p[..., 1]) * C45], -1)


IDS = [tuple(o["id"]) for o in D["pieces"]]
C = turn([o["c"] for o in D["pieces"]])  # their places
R = np.hypot(*C.T)
M = len(IDS)

# ---------------------------------------------------------------- when each one lands: three laps, clockwise from the top
LAPS = (
    (3, [(3, 3), (3, 2), (3, 1), (5, 0), (4, 0), (3, 0), (3, -1), (3, -2)], [k / 8 for k in range(8)]),
    (7, [(2, 2), (2, 1), (2, 0), (2, -1)], [k / 4 for k in range(4)]),
    (11, [(1, 1), (1, 0)], [0, 1 / 3]),  # in pairs, like a heart: lub-dub
)
LAND, LAP = np.zeros(M), np.zeros(M, int)
for n, (at, ids, when) in enumerate(LAPS):
    for q in range(4):
        for (x, y), w in zip(ids, when, strict=True):
            for _ in range(q):
                x, y = y, -x
            LAND[IDS.index((x, y))], LAP[IDS.index((x, y))] = at + q + w, n
FLY = np.array([1.0, 1.15, 1.3])[LAP]  # beats of the last flight

# ---------------------------------------------------------------- the camera: how much nearer, in powers of N
_K = [(0, 0.018), (0.85, 0.030), (1.75, 0.46), (2.7, 0.30), (3.8, 0.12), (5.2, 0.056), (7, 0.040), (9, 0.034), (11, 0.028), (13, 0.022), (15, 0.018), (16, 0.018)]


def _zoom():
    x = np.linspace(0, CYCLE, 4097)
    k = np.array(_K)
    ext = np.concatenate([k[:-1] - (CYCLE, 0), k, k[1:] + (CYCLE, 0)])
    # smooth: average of a linear interpolation over about a beat
    g = np.linspace(-0.6, 0.6, 25)
    w = np.cos(g / 0.6 * math.pi / 2) ** 2
    v = sum(wi * np.interp(x + gi, ext[:, 0], ext[:, 1]) for gi, wi in zip(g, w, strict=True)) / w.sum()
    z = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)])
    return x, z / z[-1]


_ZX, _ZZ = _zoom()


def scale(phi):
    """Size of the level that is whole at phi 0 (its pieces are 1 then and N at 16)."""
    k = math.floor(phi / CYCLE)
    return N ** (k + float(np.interp(phi - k * CYCLE, _ZX, _ZZ)))


# ---------------------------------------------------------------- shapes of time


def ss(t, a, b):
    x = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def out(t, a, b, p=3.0):
    """Starts fast, arrives slowly."""
    return 1 - (1 - np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)) ** p


def qmul(a, b):
    aw, ax, ay, az = np.moveaxis(np.asarray(a, float), -1, 0)
    bw, bx, by, bz = np.moveaxis(np.asarray(b, float), -1, 0)
    return np.stack(
        [aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw],
        -1,
    )


def rot(axis, ang):
    """Quaternions from axes (n, 3) and angles (n)."""
    ang = np.asarray(ang, float)
    s = np.sin(ang / 2)[..., None]
    return np.concatenate([np.cos(ang / 2)[..., None], np.asarray(axis, float) * s], -1)


Z = np.array((0.0, 0.0, 1.0))
rng = np.random.default_rng(14)
SEED = rng.uniform(0, 1, (M, 4))
# each one lies a hair out of level, so each one catches the light in its own way
_a = rng.uniform(0, 2 * math.pi, M + 1)
LEAN = rot(np.stack([np.cos(_a), np.sin(_a), 0 * _a], 1), np.radians(rng.uniform(0.15, 0.6, M + 1)))
SIT = rng.uniform(-0.006, 0.004, M + 1)
TONE = np.append(rng.uniform(0.93, 1.05, M), 1.0)


def _flip_axis():
    ax = turn(np.sign([[i if abs(i) >= 1 else 0, j if abs(j) >= 1 else 0] for i, j in IDS]))
    ax /= np.linalg.norm(ax, axis=1)[:, None]
    return np.concatenate([ax, np.zeros((M, 1))], 1)


FLIP = _flip_axis()  # turned over round this line, a piece keeps its shape
TANG = np.concatenate([np.stack([-C[:, 1], C[:, 0]], 1) / R[:, None], np.zeros((M, 1))], 1)

# ---------------------------------------------------------------- the beat of the heart: a wave through the pieces
BEATS = [(0.0, 1.0), (0.42, 0.55)] + [(k + d, a) for k in range(2, 16, 2) for d, a in ((0.0, 0.20), (0.42, 0.12))]


def wave(rho, phi):
    """Height and slope at a distance rho (in the size the screen has) from the middle."""
    z, s = np.zeros_like(rho), np.zeros_like(rho)
    phi = phi % CYCLE
    for b, a in BEATS:
        t = phi - b
        if 0 <= t < 2.2:
            sig = 0.95
            e = (rho - 7.2 * t) / sig
            g = 0.17 * a * np.exp(-e * e) * np.exp(-((rho / 6.0) ** 2)) * ss(t, 0, 0.16) * (1 - ss(t, 0.7, 1.6))
            z += g
            s += g * -2 * e / sig
    return z, s


def glow(phi, rho):
    """Light inside the red of a piece at a distance rho from the middle of the heart: the last piece brings it, it
    spreads to all the others when it clicks in, and it is gone after one beat."""
    p = phi - rho / 9.0
    return EMBER * (rho < 0.3) * (1 - ss(phi, 0, 0.3)) + 0.16 * out(p, 0, 0.10) * (1 - ss(p, 0.30, 1.05))


EMBER = 0.10  # what the last piece shines on its own (and as much again with each beat)


def ember(phi):
    """(how far the light under the heart has spread, how hot it is: white hot 1, red 0.3, out 0)."""
    if not 0 <= phi < 3:
        return 0.0, 0.0
    beat = float(out(phi, 0, 0.12) * (1 - ss(phi, 0.45, 1.0)))
    burst = float(out(phi, POP - 0.06, POP + 0.08) * (1 - ss(phi, POP + 0.02, POP + 0.62)))
    return 9.0 * phi + 0.8, max(beat, burst)


# ---------------------------------------------------------------- where things are


def rest(level_scale, phi):
    """Pieces that are in place: position (of the middle of their thickness), rotation, stretch; in units of the level."""
    rho = R * level_scale
    z, s = wave(rho, phi)
    q = qmul(rot(TANG, np.arctan(s)), LEAN[:M])
    p = np.concatenate([C, (z / level_scale - THICK / 2 + SIT[:M])[:, None]], 1)
    return p, q


# The first lap dives straight from the burst. The other 24 wait on a ring round the hole, evenly spaced, that turns
# slowly with the clock; the ring has the same size on the screen while everything under it grows.
RING, TURN, WAIT = (2.62, 3.75), math.radians(5), 1.05  # half axes, radians per beat, height
ANG = np.arctan2(C[:, 1], C[:, 0])
SLOT = np.zeros(M)
for n, (at, _, _) in enumerate(LAPS[1:], 1):
    for j, i in enumerate(sorted(np.flatnonzero(LAP == n), key=lambda i: LAND[i])):
        SLOT[i] = math.radians(90 - 15 * ((math.floor(j * 1.5) if n == 1 else 3 * j - 1) + 0.5))


def near(a, b):
    """The turn from a to b, the short way."""
    return (b - a + math.pi) % (2 * math.pi) - math.pi


def new(phi, sc):
    """The pieces of the puzzle that the last piece breaks into. They open like a flower over the hole and turn over at
    once, from red to white; the first lap dives in from there and the others go out to the ring until it is their turn.
    sc: size of its pieces on the screen."""
    st = 1 + (N - 1) * (1 - out(phi, POP, POP + 0.6, 2.2))
    go = float(out(phi, POP, POP + 1.1, 3.0))
    x = np.clip((phi - (LAND - FLY)) / FLY, 0, 1)  # the dive
    tidy = float(ss(phi, 1.9, 3.7))  # what is left of the flower closes a little: the first lap waits outside its places
    open_ = R * (1 + (0.95 - 0.50 * tidy) * go)
    flower = np.stack([open_ * np.cos(ANG), open_ * np.sin(ANG)], 1)
    a = SLOT - TURN * (phi - 9)
    ring = np.stack([RING[0] * np.cos(a), RING[1] * np.sin(a)], 1) / sc
    late = 0.35 * SEED[:, 0]
    w = np.where(LAP == 0, 0.0, ss(phi, 1.75 + late, 3.6 + late))
    xy = flower + (ring - flower) * w[:, None]
    xy = C + (xy - C) * (1 - ss(x, 0.0, 0.84))[:, None]
    lift = ((2.1 - 0.70 * tidy) * (1 - 0.22 * (R / 5.2) ** 2) * (1 - w) + WAIT * w + 1.3 * np.sin(math.pi * w)) / sc * go
    lift += 0.10 * np.sin(1.7 * phi + 6.28 * SEED[:, 1]) * go / sc
    lift = lift * (1 - x**2.8) + 0.50 / sc * np.sin(math.pi * np.clip(x / 0.9, 0, 1)) ** 1.5 * (x < 0.9)
    pos = np.stack([xy[:, 0], xy[:, 1] - FRONT * lift, lift - THICK * st / 2], 1)
    f0 = POP + 0.05 + 0.075 * R
    fl = math.pi * (1 - ss(phi, f0, f0 + 0.70))
    lean = (1 - ss(x, 0.30, 0.92)) * ss(phi, POP, POP + 0.8)
    wob = np.radians(9) * np.sin(1.9 * phi + 6.28 * SEED[:, 2]) * lean
    tip = np.radians(7) * np.sin(1.6 * phi + 6.28 * SEED[:, 3]) * lean - np.radians(34) * np.sin(math.pi * x) * (x < 1)
    yaw = near(ANG, a) * w * (1 - ss(x, 0.0, 0.9)) + np.radians(9) * (SEED[:, 3] - 0.5) * 2 * lean
    X = np.array([[1.0, 0, 0]] * M)
    q = qmul(rot(np.tile(Z, (M, 1)), yaw), qmul(rot(TANG, tip), rot(X, wob)))
    q = qmul(q, rot(FLIP, fl))
    # landed: a hair too deep, back up, and the neighbours feel it
    t = np.clip(phi - LAND, 0, None) * BEAT
    on = phi >= LAND
    press = -0.055 * np.exp(-t / 0.045) * np.cos(t / 0.030) * on
    dist = np.hypot(C[:, None, 0] - C[None, :, 0], C[:, None, 1] - C[None, :, 1])
    feel = -(0.030 * np.exp(-((dist / 1.1) ** 2)) * (dist > 0) * np.exp(-t[None] / 0.05) * np.cos(t[None] / 0.028) * on[None]).sum(1)
    p2, q2 = rest(sc, phi)
    p2 = p2 + np.stack([0 * R, 0 * R, press + feel], 1)
    return np.where(on[:, None], p2, pos), np.where(on[:, None], q2, q), np.where(on, 1.0, st)


def pulse(phi):
    """The last piece is alive: it beats once for each chord while it waits (0 to 1)."""
    p = (phi - 2) % 2
    return float((ss(p, 0, 0.09) * np.exp(-max(p - 0.09, 0) / 0.16) + 0.6 * ss(p, 0.42, 0.50) * np.exp(-max(p - 0.50, 0) / 0.20)) * ss(phi, 2, 2.1) * (1 - ss(phi, 15.0, 15.6)))


def last(phi, sc):
    """The last piece: it rises from the burst and beats over the middle of the hole; when the last lap closes in it
    moves aside, so the hole is seen, and then it comes down to click (16)."""
    st = 1 + (N - 1) * (1 - out(phi, POP, POP + 0.6, 2.2))
    go = float(out(phi, POP, POP + 1.6, 2.6))
    y = 1.72 / sc * float(ss(phi, 10.2, 12.4) * (1 - ss(phi, 14.25, 15.5)))
    h = float(np.interp(phi, [1, 10, 12.6, 16], [3.1, 3.1, 1.35, 1.35])) + 0.10 * math.sin(1.7 * phi)
    d = float(ss(phi, 14.3, 15.6))
    h = (h * (1 - d) / sc + 0.42 * d) * go
    x = min(max((phi - 15.5) / 0.5, 0), 1)
    h *= 1 - x**2.2
    yaw = math.radians(360) * (1 - float(np.interp(phi, [1, 13.5], [0, 0.93]) + 0.07 * ss(phi, 12.5, 15.4)))
    tl = math.radians(14) * (1 - float(ss(phi, 13.5, 15.4))) * float(ss(phi, POP, POP + 1.5))
    a = 0.9 * phi
    r = qmul(rot(np.array([math.cos(a), math.sin(a), 0.0]), tl), rot(Z, yaw))
    if phi >= CYCLE:
        r = qmul(r, LEAN[M])
    big = 1 + 0.10 * pulse(phi)
    return np.array([0, y - FRONT * h, h - THICK * st / 2 + (SIT[M] if phi >= CYCLE else 0)]), r, float(st), big


def middle(sc, phi):
    """The last piece once it is in (phi 0 to POP)."""
    z, _ = wave(np.zeros(1), phi)
    t = phi * BEAT
    press = -0.05 * math.exp(-t / 0.05) * math.cos(t / 0.032)
    # it trembles before it bursts
    sh = float(ss(phi, 0.62, POP)) * 0.012
    return np.array([sh * math.sin(97 * phi), sh * math.sin(83 * phi + 1), z[0] / sc + press - THICK / 2 + SIT[M]]), LEAN[M]


if __name__ == "__main__":
    print("pieces", M, "frames", FRAMES)
    for ph in (0, 1, 2, 3, 5, 7, 9, 11, 13, 14.4, 16):
        print(ph, round(scale(ph), 3), end=" | ")
    a, b = rest(1.0, 0.0), new(16.0, 1.0)
    print("\nloop closes to", abs(a[0] - b[0]).max(), abs(a[1] - b[1]).max(), last(16.0, 1.0)[0], middle(1.0, 0.0)[0])
