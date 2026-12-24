"""Seven thousand marbles between two panes: they rain at random, settle, and the floor opens. One simulation is used
for both pictures. Each marble gets its colour from the place where it comes to rest, so the picture is true physics.
$S/venv/bin/python film3d/canicas/sim.py   ->  marbles.npz   (needs numba; about a minute)

Units: one marble is 1 wide. x in [0, W], y up from the floor. FPS frames a second."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).parent
W, H = 62.0, 110.2  # the window: 9:16
FPS, SUB = 30, 12
RAIN, REST, OPEN, END = 5.2, 5.9, 6.5, 8.9  # seconds: the rain stops / all quiet / the floor opens / nobody left
G, VMAX = 420.0, 105.0


@njit(cache=True)
def run(N, order_x, spawn, frames, seed):
    np.random.seed(seed)
    dt = 1.0 / (FPS * SUB)
    x = np.empty((N, 2))
    v = np.zeros((N, 2))
    out = np.full((frames, N, 2), np.nan, dtype=np.float32)
    hits = np.zeros(frames, dtype=np.float32)
    alive = 0
    R = 0.5
    gw, gh = int(W) + 4, int(H) + 60
    head = np.empty((gw, gh), dtype=np.int32)
    nxt = np.empty(N, dtype=np.int32)
    pi = np.empty(N * 6, dtype=np.int32)
    pj = np.empty(N * 6, dtype=np.int32)
    prev = np.empty((N, 2))
    for fr in range(frames):
        for s in range(SUB):
            t = (fr + s / SUB) / FPS
            while alive < N and spawn[alive] <= t:
                x[alive, 0], x[alive, 1] = order_x[alive], H + 8.0
                v[alive, 0], v[alive, 1] = np.random.uniform(-6, 6), -70.0
                alive += 1
            gap = 0.0  # the floor is two sliding halves: half the width that is open
            if t > OPEN:
                u = min(1.0, (t - OPEN) / 0.85)
                gap = (W / 2 + 1) * u * u * (3 - 2 * u)
            for i in range(alive):
                v[i, 1] -= G * dt
                if v[i, 1] < -VMAX and t < OPEN:
                    v[i, 1] = -VMAX
                prev[i, 0], prev[i, 1] = x[i, 0], x[i, 1]
                x[i, 0] += v[i, 0] * dt
                x[i, 1] += v[i, 1] * dt
            # neighbours
            head[:] = -1
            np_ = 0
            for i in range(alive):
                if x[i, 1] < -45 or x[i, 1] > H + 12:
                    continue
                a = min(gw - 2, max(1, int(x[i, 0]) + 1))
                b = min(gh - 2, max(1, int(x[i, 1] + 46)))
                for p in range(a - 1, a + 2):
                    for q in range(b - 1, b + 2):
                        j = head[p, q]
                        while j >= 0:
                            dx, dy = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1]
                            if dx * dx + dy * dy < 1.25 and np_ < N * 6:
                                if x[i, 1] > x[j, 1]:
                                    pi[np_], pj[np_] = i, j
                                else:
                                    pi[np_], pj[np_] = j, i
                                np_ += 1
                            j = nxt[j]
                nxt[i] = head[a, b]
                head[a, b] = i
            # from the bottom up, and the lower marble hardly gives way: the pile holds its own weight
            order = np.argsort(x[pj[:np_], 1])
            for it in range(7):
                for k in order:
                    i, j = pi[k], pj[k]
                    dx, dy = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1]
                    d2 = dx * dx + dy * dy
                    if d2 < 1.0 and d2 > 1e-9:
                        d = np.sqrt(d2)
                        c = (1.0 - d) / d
                        wu = 0.5 if it < 2 else 0.85
                        x[i, 0] += dx * c * wu
                        x[i, 1] += dy * c * wu
                        x[j, 0] -= dx * c * (1 - wu)
                        x[j, 1] -= dy * c * (1 - wu)
                for i in range(alive):
                    if x[i, 1] > -1.0:
                        if x[i, 0] < R:
                            x[i, 0] = R
                        elif x[i, 0] > W - R:
                            x[i, 0] = W - R
                    if x[i, 1] < R and x[i, 1] > -0.9 and abs(x[i, 0] - W / 2) > gap:
                        x[i, 1] = R
            e = 0.0
            for i in range(alive):
                nx, ny = (x[i, 0] - prev[i, 0]) / dt, (x[i, 1] - prev[i, 1]) / dt
                dv = abs(ny - v[i, 1]) + abs(nx - v[i, 0])
                if dv > 25:
                    e += dv
                    # glass on glass: a little of the fall comes back, sideways too
                    ny += 0.16 * min(60.0, max(0.0, -v[i, 1] + ny)) * (0.5 + np.random.random())
                    nx += np.random.uniform(-9, 9)
                sp = np.sqrt(nx * nx + ny * ny)
                lim = 40.0 if t < OPEN else 9.0
                if sp < 2.2 and t < OPEN + 0.0 or (sp < 0.6):
                    nx *= 0.35
                    ny *= 0.35
                    if sp < 1.0:
                        x[i, 0], x[i, 1] = prev[i, 0] + (x[i, 0] - prev[i, 0]) * 0.25, prev[i, 1] + (x[i, 1] - prev[i, 1]) * 0.25
                if ny > lim:
                    ny = lim
                if t > OPEN:
                    nx = max(-28.0, min(28.0, nx))
                    if ny < -190.0:
                        ny = -190.0
                v[i, 0], v[i, 1] = nx * 0.999, ny
            hits[fr] += e
        for i in range(alive):
            out[fr, i, 0], out[fr, i, 1] = x[i, 0], x[i, 1]
    return out, hits, alive


def rain(N, seed=3):
    """When and where each marble comes in: never on top of another one."""
    rng = np.random.default_rng(seed)
    cols = 60
    t = np.sort(rng.random(N) ** 0.92 * RAIN)
    free = np.zeros(cols)
    xs = np.empty(N)
    for i in range(N):
        ok = np.nonzero(free <= t[i])[0]
        if not len(ok):
            k = int(np.argmin(free))
            t[i] = free[k]
        else:
            k = int(rng.choice(ok))
        xs[i] = 0.55 + (W - 1.1) * (k + 0.5 + 0.10 * rng.uniform(-1, 1)) / cols
        free[k] = t[i] + 1.12 / 70.0
    o = np.argsort(t)
    return xs[o], t[o]


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 7330
    xs, sp = rain(N)
    fr = round(END * FPS)
    out, hits, alive = run(N, xs, sp, fr, 5)
    k = round(OPEN * FPS) - 1
    q = out[k]
    print("marbles", alive, "last in", sp[-1].round(2), "top of the pile", np.nanpercentile(q[:, 1], 99.5).round(1), "of", H)
    d = np.linalg.norm(out[k] - out[k - 8], axis=1)
    print("still moving at the end of the rest", (d > 0.05).sum(), "left at the end", int((out[-1, :, 1] > -2).sum()))
    a = np.nan_to_num(out, nan=-999.0)
    np.savez_compressed(HERE / "marbles.npz", p=np.round(a * 256).clip(-32000, 32000).astype(np.int16), hits=hits)
    print("size", (HERE / "marbles.npz").stat().st_size / 1e6, "MB")
