"""The four pictures: New Year's night, spring, summer and autumn, all cut in felt."""

from __future__ import annotations

import math

import numpy as np

from film3d.cremallera import score as N
from film3d.cremallera import tela as C
from film3d.cremallera.tela import FELT, GLOW, METAL, SATIN

ss = N.ss


def hill(base, *w):
    return lambda x: base + sum(a * math.sin(x * k + p) for a, k, p in w)


def grow(at, start=-0.9, d=0.7):
    """Pops up from its foot and then sways."""

    def f(u, start=start, d=d, ph=at[0] * 2.1):
        s = float(N.pop((u - start) / d))
        return (0, 0, 0.05 * math.sin(2.3 * u + ph) * min(1, s), 0.4 + 0.6 * s if s > 0.01 else 0.001, max(0.001, s))

    return f


# ---------------------------------------------------------------------------------------------------- New Year's night
def night():
    q = C.Picture(0)
    rng = q.rng
    q.cloth("#1b2158", "#4a3a96", tape="#7d1836")
    f1, f2 = hill(-2.9, (0.55, 0.62, 0.8), (0.18, 1.7, 0.2)), hill(-5.7, (0.60, 0.50, 2.5), (0.15, 1.9, 1.0))
    # stars, sewn and shiny
    for _ in range(46):
        x, z = rng.uniform(-6.2, 6.2), rng.uniform(-1.4, 10.6)
        if abs(x) < 0.75:
            continue
        if rng.random() < 0.55:
            q.sequin((x, z), rng.uniform(0.06, 0.12), "#ffe9a8")
        else:
            s = rng.uniform(0.10, 0.17)
            for a in (0, 60, 120):
                e = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * s
                q.thread((x - e[0], z - e[1]), (x + e[0], z + e[1]), 0.045, "#fff6d8", r=0.022)
    # the moon
    q.piece(C.disc(1.15), (3.25, 6.9), 0.02, 0.10, "#fff1c4", 0.10, stitch="#e0b95c")
    a = np.linspace(-2.5, -0.64, 9)
    q.sew(np.stack([3.25 + 0.34 * np.cos(a), 6.78 + 0.32 * np.sin(a)], 1), 0.26, "#8a6a2c", closed=False, sr=0.034, sl=0.14, sg=0.015)
    for k in (-1, 1):  # it sleeps
        q.sew(np.stack([3.25 + k * 0.46 + 0.19 * np.cos(a), 7.12 + 0.17 * np.sin(a)], 1), 0.26, "#8a6a2c", closed=False, sr=0.034, sl=0.12, sg=0.01)
        q.piece(C.disc(0.17, 0.11), (3.25 + k * 0.70, 6.72), 0.20, 0.02, "#ffb9a0")
    # behind: a hill with firs and houses
    q.piece(C.ground(f1), h=0.02, th=0.10, col="#b9c9f2", puff=0.06, stitch="#ffffff", sl=0.22, sg=0.16)
    for x, s in ((-6.1, 1.25), (-2.95, 1.15), (-1.35, 0.85), (1.45, 1.05), (4.85, 1.2), (5.9, 0.95)):
        z = f1(x) - 0.25
        g = q.group((x, z), lambda u, p=x: (0, 0, 0.012 * math.sin(1.7 * u + p)))
        q.piece(C.box(0.24, 0.7), (x, z), 0.13, 0.06, "#6b4630", g=g)
        for i in range(3):
            w = (1.05 - 0.24 * i) * s
            q.piece(C.poly([(-w, 0), (w, 0), (0, 1.25 * s)], 0.10), (x, z + (0.45 + 0.66 * i) * s), 0.16 + 0.05 * i, 0.08, ("#1f6e54", "#27805f", "#319069")[i], 0.03, g=g, stitch="#d8f0e4", sl=0.13, sg=0.12, sr=0.02)
        q.pompom((x, z + 3.02 * s), 0.13, "#ffd45a", 0.28, g, sub=2)
    houses = ((-4.45, 1.55, 1.45, "#e8574e", "#f7f3ff"), (3.05, 1.75, 1.60, "#f2a33c", "#f7f3ff"), (-5.6, 0, 0, "", ""))
    for x, w, hh, c, roof in houses[:2]:
        z = f1(x) - 0.55
        q.piece(C.box(0.34, 1.0), (x + 0.48 * (1 if x < 0 else -1), z + hh + 0.15), 0.14, 0.08, "#8d5a4a")
        q.piece(C.box(w, hh), (x, z), 0.18, 0.12, c, 0.03, stitch="#ffffff")
        q.piece(C.poly([(-w / 2 - 0.35, 0), (w / 2 + 0.35, 0), (0, 1.15)], 0.12), (x, z + hh - 0.08), 0.32, 0.12, roof, 0.05, stitch="#9fb2ea")
        for k in (-1, 1):
            q.piece(C.box(0.42, 0.50), (x + k * 0.40, z + 0.72), 0.32, 0.04, "#ffcf5c", 0.0, mat=GLOW)
            for a, b in (((x + k * 0.40, z + 0.74), (x + k * 0.40, z + 1.20)), ((x + k * 0.40 - 0.19, z + 0.97), (x + k * 0.40 + 0.19, z + 0.97))):
                q.thread(a, b, 0.375, "#7a3b2c", r=0.028)
        q.piece(C.box(0.40, 0.62, 0.15), (x, z), 0.32, 0.05, "#6b3a2c")
        q.sequin((x + 0.11, z + 0.30), 0.045, "#ffd45a", 0.36)
    # in front: a snowman and snow
    q.piece(C.ground(f2), h=0.16, th=0.16, col="#eef3ff", puff=0.12, stitch="#9fb2ea", sl=0.24, sg=0.18)
    for x, z, s in ((-4.7, -7.6, 0.42), (-1.5, -8.2, 0.34), (1.6, -7.4, 0.40), (4.5, -8.0, 0.36), (-3.2, -9.0, 0.30), (2.9, -9.1, 0.30), (-5.6, -9.4, 0.3), (5.6, -6.6, 0.3)):  # sewn snowflakes
        for a in range(6):
            e = np.array([math.cos(math.radians(60 * a + 30)), math.sin(math.radians(60 * a + 30))])
            o = np.array([-e[1], e[0]])
            q.thread(np.array([x, z]) + e * 0.12 * s, np.array([x, z]) + e * s, 0.46, "#8fa8ea", r=0.030)
            for k in (-1, 1):
                q.thread(np.array([x, z]) + e * 0.55 * s, np.array([x, z]) + e * 0.82 * s + o * k * 0.26 * s, 0.46, "#8fa8ea", r=0.026)
    x, z = -2.75, f2(-2.75) - 0.25
    g = q.group((x, z), lambda u: (0, 0, 0.035 * math.sin(5.1 * u), 1, 1 + 0.02 * math.sin(10.2 * u)))
    q.piece(C.disc(1.10, 1.0), (x, z + 0.9), 0.36, 0.16, "#ffffff", 0.14, g=g, stitch="#a9bbee")
    q.piece(C.disc(0.80, 0.76), (x, z + 2.35), 0.46, 0.16, "#ffffff", 0.12, g=g, stitch="#a9bbee")
    for k in (-1, 1):
        q.button((x + k * 0.27, z + 2.52), 0.11, "#20222e", 0.72, g, holes=0, thread="#20222e")
        q.thread((x + k * 0.9, z + 1.35), (x + k * 1.75, z + 2.05), 0.45, "#6b4630", g, r=0.05)
        q.thread((x + k * 1.52, z + 1.88), (x + k * 1.55, z + 2.22), 0.45, "#6b4630", g, r=0.04)
        q.piece(C.disc(0.13, 0.09), (x + k * 0.46, z + 2.24), 0.70, 0.02, "#ffa3a3", g=g)
    q.piece(C.poly([(0, -0.10), (0.62, 0.02), (0, 0.12)], 0.05), (x + 0.02, z + 2.32), 0.73, 0.07, "#ff8a2b", 0.03, g=g)
    q.piece(C.box(1.35, 0.30, 0.12), (x, z + 1.62), 0.66, 0.10, "#e33d3d", 0.04, g=g, stitch="#ffd9d9")
    q.piece(C.box(0.36, 0.95, 0.08), (x + 0.38, z + 0.82), 0.62, 0.08, "#e33d3d", 0.03, g=g, stitch="#ffd9d9")
    q.piece(C.box(1.35, 0.22, 0.10), (x, z + 2.92), 0.68, 0.09, "#2b2f55", 0.02, g=g)
    q.piece(C.box(0.86, 0.80, 0.10), (x, z + 3.08), 0.62, 0.10, "#2b2f55", 0.04, g=g, stitch="#ffd45a")
    q.button((x, z + 1.15), 0.12, "#e33d3d", 0.62, g)
    q.button((x, z + 0.72), 0.12, "#e33d3d", 0.62, g)
    # a present under the right side
    x, z = 3.2, f2(3.2) - 0.55
    q.piece(C.box(1.5, 1.15), (x, z), 0.36, 0.22, "#19a39a", 0.05, stitch="#ffffff")
    q.piece(C.box(0.30, 1.15, 0.02), (x, z), 0.60, 0.05, "#ffd45a")
    for k in (-1, 1):
        q.piece(C.soft([(0, 0), (k * 0.55, 0.42), (k * 0.62, 0.05), (k * 0.25, -0.05)]), (x, z + 1.18), 0.60, 0.10, "#ffd45a", 0.05, stitch="#c98d1b", sl=0.1, sg=0.1, sr=0.018)
    # fireworks: every stitch appears in its turn, from the middle outwards
    for (cx, cz), r, t0, cols in (((-3.1, 4.6), 2.15, -0.80, ("#ff5d8f", "#ffd1e0")), ((2.55, 3.0), 1.75, -0.35, ("#46d9ff", "#d8f8ff")), ((-1.95, 8.3), 1.25, 0.10, ("#ffc93d", "#fff0c0")), ((3.9, 0.75), 1.05, 0.42, ("#8dff7a", "#e6ffdf")), ((-4.6, 0.9), 0.95, 0.62, ("#c79bff", "#f0e4ff"))):
        n = 16 if r > 1.5 else 12
        q.sequin((cx, cz), 0.16, cols[1], 0.05, pop=t0, mat=GLOW)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            e = np.array([math.cos(a), math.sin(a)])
            rr = r * (1.0 if i % 2 else 0.78)
            m = max(2, round((rr - 0.3) / 0.42))
            for j in range(m):
                a0 = 0.30 + (rr - 0.30) * j / m
                at = t0 + 0.34 * ((j + 0.5) / m) ** 1.3
                q.thread(np.array([cx, cz]) + e * a0, np.array([cx, cz]) + e * (a0 + 0.27), 0.055, cols[0], pop=at, r=0.045, mat=GLOW)
            q.sequin(np.array([cx, cz]) + e * (rr + 0.14), 0.105, cols[i % 2], 0.03, pop=t0 + 0.40, mat=GLOW)
    # it snows wool
    for i in range(34):
        sd = 1 if i % 2 else -1
        x0, z0, v, r = sd * rng.uniform(0.95, 6.3), rng.uniform(-9.5, 22), rng.uniform(1.5, 2.6), rng.uniform(0.09, 0.19)
        g = q.group((x0, 0), lambda u, z0=z0, v=v, p=x0: (0.16 * math.sin(1.9 * u + 5 * p), z0 - v * (u + 3.7), 0))
        q.pompom((x0, 0), r, "#ffffff", 0.75 + rng.uniform(0, 0.3), g, sub=2, squash=1.0)
    q.close()
    return q


# ---------------------------------------------------------------------------------------------------- spring
def flower(q, x, z, l, col, start, eye="#ffd23f", petals=7, h=0.42, r=0.52):
    g = q.group((x, z), grow((x, z), start))
    q.piece(C.box(0.13, l, 0.05), (x, z), h, 0.06, "#3f9a4c", g=g)
    for k in (-1, 1):
        q.piece(C.leaf(0.72, 0.17), (x, z + 0.25 * l), h + 0.03, 0.05, "#55b45c", 0.02, g=g, rot=k * 0.9)
    for i in range(petals):
        a = 2 * math.pi * i / petals
        q.piece(C.leaf(r, 0.42 * r), (x, z + l), h + 0.08 + 0.015 * (i % 2), 0.07, col, 0.03, g=g, rot=a, stitch="#ffffff" if i % 2 == 0 else None, sl=0.09, sg=0.10, sr=0.017, si=0.07)
    q.button((x, z + l), 0.40 * r, eye, h + 0.20, g)


def tulip(q, x, z, l, col, start, h=0.42):
    g = q.group((x, z), grow((x, z), start))
    q.piece(C.box(0.13, l, 0.05), (x, z), h, 0.06, "#3f9a4c", g=g)
    for k in (-1, 1):
        q.piece(C.leaf(1.0, 0.17), (x, z + 0.05), h + 0.03, 0.05, "#55b45c", 0.02, g=g, rot=k * 0.45)
    q.piece(C.soft([(-0.40, 0.10), (0, -0.12), (0.40, 0.10), (0.46, 0.78), (0.20, 0.52), (0, 0.86), (-0.20, 0.52), (-0.46, 0.78)], 6), (x, z + l), h + 0.08, 0.10, col, 0.07, g=g, stitch="#ffffff", sl=0.10, sg=0.10, sr=0.018, si=0.08)


def butterfly(q, path, c1, c2, h=1.0, s=1.0, ph=0.0):
    for k in (-1, 1):

        def f(u, k=k):
            x, z, a = path(u)
            w = 0.28 + 0.72 * abs(math.cos(2 * math.pi * 2.6 * u + ph))
            return (x, z, a, w, 1, 0.25 * (1 - w))

        g = q.group((0, 0), f)
        q.piece(C.soft([(k * 0.05, 0.05), (k * 0.45, 0.62), (k * 0.86, 0.60), (k * 0.80, 0.18), (k * 0.25, -0.02)], 6) * s, (0, 0), h, 0.05, c1, 0.03, g=g, stitch="#ffffff", sl=0.08, sg=0.08, sr=0.016, si=0.07)
        q.piece(C.soft([(k * 0.05, 0.0), (k * 0.60, 0.02), (k * 0.62, -0.42), (k * 0.25, -0.50)], 6) * s, (0, 0), h - 0.03, 0.05, c2, 0.03, g=g)
        q.button((k * 0.55 * s, 0.36 * s), 0.12 * s, c2, h + 0.08, g, holes=0)
    g = q.group((0, 0), lambda u: path(u))
    q.piece(C.disc(0.075 * s, 0.44 * s), (0, 0.05), h + 0.04, 0.09, "#4b3148", 0.03, g=g)
    for k in (-1, 1):
        q.thread((0, 0.46 * s), (k * 0.20 * s, 0.76 * s), h + 0.10, "#4b3148", g, r=0.022)


def spring():
    q = C.Picture(1)
    rng = q.rng
    q.cloth("#a9e2ee", "#ffe3ea", tape="#ff7fa8")
    # a rainbow, sewn from left to right
    c0, w = np.array([0.2, -2.6]), 0.52
    for i, col in enumerate(("#ff5d6c", "#ff9a3d", "#ffd640", "#5cc96b", "#4aa8f0", "#9a7be8")):
        r = 6.0 - w * i
        for j in range(40):
            a0, a1 = math.pi * (1 - j / 40), math.pi * (1 - (j + 1.06) / 40)
            p = np.array([[r * math.cos(a), r * math.sin(a)] for a in (a0, a1)] + [[(r - w * 0.94) * math.cos(a), (r - w * 0.94) * math.sin(a)] for a in (a1, a0)])
            m = p.mean(0) + c0
            q.piece(p, c0, 0.02, 0.07, col, 0.02, pop=-1.05 + 0.020 * j + 0.035 * i, step=0.25, vary=0.0)
            if abs(m[0] - N.line(1, m[1])) > 0.75:
                am, rm = (a0 + a1) / 2, r - w / 2
                e = np.array([-math.sin(am), math.cos(am)]) * 0.10
                mm = c0 + rm * np.array([math.cos(am), math.sin(am)])
                q.thread(mm - e, mm + e, 0.11, "#ffffff", pop=-1.0 + 0.020 * j + 0.035 * i, r=0.022)
    # clouds
    for x, z, s, sp in ((-3.6, 7.6, 1.0, 0.22), (3.5, 6.4, 1.15, -0.18), (-4.9, 0.9, 0.8, 0.15)):
        g = q.group((x, z), lambda u, sp=sp: (sp * u, 0.05 * math.sin(2 * u), 0))
        o = C.union(np.array([(0, 0.15, 0.85), (-0.95, -0.05, 0.62), (0.95, 0.0, 0.66), (0.42, 0.45, 0.62), (-0.45, 0.40, 0.58)]) * s, -0.42 * s)
        q.piece(o, (x, z), 0.16, 0.16, "#ffffff", 0.12, g=g, stitch="#a9d4ee")
    f1, f2 = hill(-2.7, (0.6, 0.55, 2.0), (0.15, 1.6, 0.4)), hill(-5.6, (0.55, 0.52, 0.3), (0.15, 1.8, 2.0))
    q.piece(C.ground(f1), h=0.10, th=0.12, col="#9ed66c", puff=0.08, stitch="#f2ffd9", sl=0.22, sg=0.16)
    # a tree in blossom
    x, z = 3.55, f1(3.55) - 0.35
    g = q.group((x, z), lambda u: (0, 0, 0.018 * math.sin(2.1 * u)))
    q.piece(C.soft([(-0.45, 0), (0.45, 0), (0.26, 1.2), (0.95, 2.3), (0.72, 2.45), (0.10, 1.75), (-0.12, 2.7), (-0.36, 2.7), (-0.28, 1.7), (-0.95, 2.2), (-1.10, 2.0), (-0.28, 1.1)], 6), (x, z), 0.26, 0.14, "#8a5a44", 0.05, g=g, stitch="#c79a80")
    for i in range(44):
        a, r = rng.uniform(0, 6.28), 1.72 * math.sqrt(rng.random())
        p = (x + r * math.cos(a), z + 3.05 + 0.82 * r * math.sin(a))
        q.pompom(p, rng.uniform(0.24, 0.40), ("#ff9ec4", "#ffc4dc", "#ff7fae", "#fff0f6")[i % 4], 0.36, g, pop=-0.75 + 0.9 * rng.random(), sub=2)
    q.piece(C.ground(f2), h=0.26, th=0.16, col="#5fbf63", puff=0.12, stitch="#d6f7c8", sl=0.24, sg=0.18)
    # a rabbit behind the front hill
    x, z = -3.15, f2(-3.15) - 0.6
    up = lambda u: -1.9 + 1.95 * float(N.pop((u + 0.35) / 0.8)) + 0.10 * abs(math.sin(7.0 * u)) * float(ss(u, 0.2, 0.5))  # noqa: E731
    low = lambda u: -0.42 * float(1 - ss(u, -0.35, 0.0))  # noqa: E731
    g = q.group((x, z), lambda u: (0, up(u), 0.04 * math.sin(3.5 * u), 1, 1, low(u)))
    for k in (-1, 1):
        g2 = q.group((x + k * 0.42, z + 2.05), lambda u, k=k: (0, up(u), 0.04 * math.sin(3.5 * u) + k * 0.10 * math.sin(7 * u), 1, 1, low(u)))
        q.piece(C.leaf(1.75, 0.34), (x + k * 0.36, z + 1.75), 0.18, 0.05, "#fff4ea", 0.05, g=g2, stitch="#d9b59c", rot=-k * 0.12)
        q.piece(C.leaf(1.25, 0.18), (x + k * 0.38, z + 1.95), 0.27, 0.03, "#ffb3c4", 0.02, g=g2, rot=-k * 0.12)
    q.piece(C.disc(1.10, 0.95), (x, z + 1.15), 0.20, 0.16, "#fff4ea", 0.12, g=g, stitch="#d9b59c")
    for k in (-1, 1):
        q.button((x + k * 0.42, z + 1.38), 0.15, "#2a1d22", 0.44, g, holes=0, thread="#2a1d22")
        q.sequin((x + k * 0.42 - 0.05, z + 1.44), 0.045, "#ffffff", 0.53, g, mat=GLOW)
        q.piece(C.disc(0.20, 0.13), (x + k * 0.72, z + 1.05), 0.42, 0.02, "#ffb3c4", g=g)
    q.piece(C.poly([(-0.13, 0.08), (0, -0.10), (0.13, 0.08)], 0.05), (x, z + 1.10), 0.47, 0.05, "#ff7f9c", 0.02, g=g)
    # flowers, one after another
    for x, l, col, t0, kind in ((-5.4, 1.1, "#ff5d8f", -0.62, 1), (-1.55, 1.25, "#ffffff", -0.40, 0), (1.45, 1.05, "#ff5d6c", -0.28, 1), (2.75, 1.55, "#b58bff", -0.10, 0), (4.3, 1.15, "#ffb12e", 0.02, 1), (5.5, 1.5, "#ff8fc0", 0.16, 0), (-4.4, 0.8, "#ffd23f", 0.05, 1), (-2.3, 0.75, "#ff8a5c", 0.24, 1)):
        z = f2(x) - 0.35 - (0.9 if x in (-4.4, -2.3) else 0)
        (tulip if kind else flower)(q, x, z, l, col, t0)
    for x, dz, col, t0 in ((-5.0, 1.9, "#ffffff", 0.0), (-1.2, 2.0, "#ffd23f", 0.12), (1.6, 1.8, "#ffffff", 0.2), (3.4, 2.1, "#ff8fc0", 0.3), (5.2, 1.9, "#ffffff", 0.1), (-3.5, 2.6, "#b58bff", 0.32), (2.4, 3.1, "#ffd23f", 0.35), (4.6, 3.3, "#ff5d6c", 0.4)):
        flower(q, x, f2(x) - dz, 0.35, col, t0, eye="#ff9a3d" if col != "#ff5d6c" else "#ffd23f", petals=6, r=0.36)
    butterfly(q, lambda u: (-2.7 + 0.85 * math.sin(1.7 * u + 0.4), 2.6 + 0.55 * math.sin(3.1 * u), 0.35 * math.cos(1.7 * u)), "#7a6bff", "#ffd640", s=1.05)
    butterfly(q, lambda u: (2.55 + 0.75 * math.sin(1.5 * u + 2.2), 3.4 + 0.6 * math.cos(2.4 * u), -0.3 * math.cos(1.5 * u)), "#ff8a3d", "#ff4f7d", ph=1.0, s=0.9)
    q.close()
    return q


# ---------------------------------------------------------------------------------------------------- summer
def summer():
    q = C.Picture(2)
    rng = q.rng
    q.cloth("#55c8ee", "#c9f3f6", tape="#ffffff")
    # the sun turns
    sun = (-2.65, 6.1)
    g = q.group(sun, lambda u: (0, 0, 0.55 * u, *(1 + 0.02 * math.sin(6 * u),) * 2))
    for i in range(12):
        a = 2 * math.pi * i / 12
        long_ = 0.98 if i % 2 else 0.72
        q.piece(C.poly([(-0.30, 0), (0.30, 0), (0, long_)], 0.08), (sun[0] - 1.52 * math.sin(a), sun[1] + 1.52 * math.cos(a)), 0.05, 0.08, "#ff9f1c" if i % 2 else "#ffc93d", 0.04, g=g, rot=a, stitch="#fff3c4", sl=0.11, sg=0.10, sr=0.018, si=0.07)
    q.piece(C.disc(1.45), sun, 0.08, 0.16, "#ffd23f", 0.12, g=0, cut=False, stitch="#ff9f1c")
    for k in (-1, 1):
        q.button((sun[0] + k * 0.42, sun[1] + 0.18), 0.13, "#5a3413", 0.32, holes=0, thread="#5a3413")
        q.piece(C.disc(0.22, 0.14), (sun[0] + k * 0.78, sun[1] - 0.18), 0.32, 0.02, "#ff9f6b")
    a = np.linspace(-2.6, -0.54, 9)
    q.sew(np.stack([sun[0] + 0.42 * np.cos(a), sun[1] + 0.05 + 0.42 * np.sin(a)], 1), 0.36, "#5a3413", closed=False, sr=0.036, sl=0.16, sg=0.02)
    for x, z, s, sp in ((4.15, 7.9, 0.95, -0.12), (4.4, 4.6, 0.7, -0.16)):
        g = q.group((x, z), lambda u, sp=sp: (sp * u, 0, 0))
        q.piece(C.union(np.array([(0, 0.15, 0.85), (-0.95, -0.05, 0.62), (0.95, 0.0, 0.66), (0.42, 0.45, 0.62)]) * s, -0.42 * s), (x, z), 0.10, 0.15, "#ffffff", 0.12, g=g, stitch="#a9dcee")
    # the sea: four strips that move like waves
    wv = lambda A, k, w, p: lambda x, z, u: A * np.sin(k * x - w * u + p) * ss(z, -12, -2)  # noqa: E731

    def sea(base, h, col, A, k, w, p, st):
        a = q.n
        q.piece(C.ground(lambda x: base + 0.17 * abs(math.sin(1.55 * x + p)) ** 0.7), h=h, th=0.12, col=col, puff=0.07, stitch=st, sl=0.22, sg=0.15)
        q.wave.append((a, q.n, wv(A, k, w, p)))

    sea(0.9, 0.04, "#2f8fd8", 0.16, 0.9, 3.0, 0.0, "#bfe6ff")
    # a boat, on the left
    bx, bz = -2.9, 0.15
    rock = lambda u: (0.25 * math.sin(0.9 * u), 0.22 * math.sin(3.0 * u + 0.4), 0.11 * math.sin(3.0 * u - 0.6))  # noqa: E731
    g = q.group((bx, bz), rock)
    q.piece(C.box(0.12, 3.3, 0.04), (bx, bz + 0.4), 0.20, 0.08, "#8a5a44", g=g)
    q.piece(C.poly([(0.12, 0), (1.55, 0), (0.12, 2.75)], 0.10), (bx + 0.03, bz + 0.95), 0.22, 0.09, "#ffffff", 0.06, g=g, stitch="#ff5d6c")
    q.piece(C.poly([(-0.10, 0), (-0.10, 2.25), (-1.15, 0)], 0.10), (bx - 0.03, bz + 0.95), 0.22, 0.09, "#ff5d6c", 0.06, g=g, stitch="#ffffff")
    q.piece(C.poly([(0, 0), (0.75, 0.22), (0, 0.44)], 0.05), (bx + 0.05, bz + 3.32), 0.24, 0.05, "#ffc93d", 0.02, g=g)
    q.piece(C.poly([(-1.05, -0.45), (1.05, -0.45), (1.55, 0.62), (-1.55, 0.62)], 0.16), (bx, bz + 0.2), 0.26, 0.15, "#e8443a", 0.07, g=g, stitch="#ffe3c0")
    q.piece(C.box(2.85, 0.20, 0.05), (bx, bz + 0.60), 0.44, 0.05, "#ffe3c0", g=g)
    for i in range(3):
        q.button((bx - 0.62 + 0.62 * i, bz + 0.20), 0.15, "#ffc93d", 0.45, g)
    sea(-1.0, 0.36, "#3aa6e6", 0.18, 0.8, 3.4, 1.6, "#d6f1ff")

    # a whale jumps on the right
    def leap(u):
        w = float(np.clip((u + 0.55) / 1.75, 0, 1))
        return (1.5 * w - 0.75, -3.6 + 7.4 * w * (1 - w) * 2 * 1.02, 0.75 - 1.45 * w, 1, 1, -0.5 * (1 - float(ss(w, 0.02, 0.14) * (1 - ss(w, 0.88, 0.98)))))

    wx, wz = 2.75, -1.6
    g = q.group((wx, wz), leap)
    q.piece(C.soft([(-1.75, 0.15), (-1.45, -0.62), (-0.40, -0.98), (0.75, -0.75), (1.55, -0.10), (2.05, 0.30), (1.95, 0.52), (1.30, 0.45), (0.30, 0.78), (-0.95, 0.95)], 8), (wx, wz), 0.42, 0.18, "#34589e", 0.16, g=g, stitch="#a9c4f5")
    q.piece(C.soft([(-1.62, -0.10), (-1.30, -0.62), (-0.40, -0.90), (0.62, -0.68), (0.30, -0.42), (-0.70, -0.38)], 8), (wx, wz), 0.68, 0.05, "#eaf3ff", 0.04, g=g, stitch="#a9c4f5", sl=0.11, sg=0.10, sr=0.018)
    for k, r in ((1, 0.75), (-1, 0.05)):
        q.piece(C.leaf(1.05, 0.30), (wx + 1.95, wz + 0.42), 0.40, 0.12, "#34589e", 0.06, g=g, rot=-0.65 + k * 0.62, stitch="#a9c4f5", sl=0.11, sg=0.10, sr=0.018)
    q.button((wx - 1.05, wz + 0.18), 0.15, "#1b2238", 0.74, g, holes=0, thread="#1b2238")
    q.sequin((wx - 1.10, wz + 0.24), 0.05, "#ffffff", 0.84, g, mat=GLOW)
    q.piece(C.leaf(0.95, 0.26), (wx - 0.15, wz - 0.35), 0.74, 0.08, "#2b4a88", 0.05, g=g, rot=2.45, stitch="#a9c4f5", sl=0.11, sg=0.10, sr=0.018)
    for i in range(7):  # it blows
        a = -0.85 + 1.7 * i / 6
        for j in range(4):
            r0 = 0.15 + 0.34 * j
            p0 = np.array([wx - 0.72 + math.sin(a) * r0 * 1.1, wz + 1.02 + r0 * 1.35 * math.cos(a * 0.8)])
            p1 = p0 + 0.20 * np.array([math.sin(a), 1.1 * math.cos(a)])
            q.thread(p0, p1, 0.50, "#ffffff", g, 0.02 + 0.05 * j, r=0.036)
        q.sequin((wx - 0.72 + math.sin(a) * 1.75, wz + 1.02 + 1.95 * math.cos(a * 0.8)), 0.09, "#dff6ff", 0.48, g, 0.26)
    sea(-3.1, 0.62, "#56c3ee", 0.17, 0.85, 3.2, 3.0, "#ffffff")
    for i in range(18):  # drops when it falls
        a = rng.uniform(-1.0, 1.0)
        v = rng.uniform(4.2, 6.6)
        g = q.group((wx + 0.9, -2.9), lambda u, a=a, v=v: (v * math.sin(a) * max(0, u - 1.02), (v * math.cos(a) - 6 * max(0, u - 1.02)) * max(0, u - 1.02) - (3.0 if u < 1.02 else 0), 0))
        q.pompom((wx + 0.9, -2.9), rng.uniform(0.08, 0.17), "#eafaff", 0.55, g, sub=1, squash=1.0)
    # the beach
    fb = hill(-5.9, (0.35, 0.5, 1.0), (0.10, 1.9, 0.0))
    q.piece(C.ground(lambda x: fb(x) + 0.42), h=0.78, th=0.08, col="#ffffff", puff=0.05)
    q.piece(C.ground(fb), h=0.84, th=0.14, col="#ffdf9e", puff=0.10, stitch="#e8ab52", sl=0.22, sg=0.18)
    # a crab
    cx, cz = -2.75, -7.0
    walk = lambda u: (0.75 * math.sin(1.5 * u - 0.8), 0.05 * abs(math.sin(9 * u)), 0.05 * math.sin(9 * u))  # noqa: E731
    g = q.group((cx, cz), walk)
    for k in (-1, 1):
        for i in range(3):
            q.thread((cx + k * 0.65, cz - 0.10 - 0.12 * i), (cx + k * (1.15 + 0.05 * i), cz - 0.35 - 0.22 * i), 1.06, "#d93a2e", g, r=0.055)
        q.thread((cx + k * 0.75, cz + 0.22), (cx + k * 1.15, cz + 0.62), 1.08, "#d93a2e", g, r=0.075)
        g3 = q.group((cx + k * 1.18, cz + 0.68), lambda u, k=k: (walk(u)[0], walk(u)[1] + 0.05 * math.sin(9 * u), k * (0.25 + 0.35 * math.sin(9 * u + k))))
        q.piece(C.soft([(-0.05, -0.12), (0.32, 0.0), (0.42, 0.42), (0.12, 0.62), (0.16, 0.32), (-0.02, 0.30), (-0.20, 0.55), (-0.36, 0.28), (-0.28, 0.0)], 6), (cx + k * 1.18, cz + 0.68), 1.08, 0.11, "#ff5a45", 0.05, g=g3, stitch="#ffd2c4", sl=0.09, sg=0.09, sr=0.018, si=0.07)
        q.thread((cx + k * 0.28, cz + 0.45), (cx + k * 0.32, cz + 0.85), 1.12, "#d93a2e", g, r=0.05)
        q.button((cx + k * 0.33, cz + 0.98), 0.19, "#ffffff", 1.12, g, holes=0, thread="#ffffff")
        q.button((cx + k * 0.33, cz + 0.98), 0.10, "#1b1b28", 1.24, g, holes=0, thread="#1b1b28")
    q.piece(C.disc(0.95, 0.66), (cx, cz), 1.10, 0.16, "#ff5a45", 0.12, g=g, stitch="#ffd2c4")
    a = np.linspace(-2.6, -0.54, 9)
    q.sew(np.stack([cx + 0.30 * np.cos(a), cz + 0.02 + 0.22 * np.sin(a)], 1), 1.38, "#7a1d14", g, closed=False, sr=0.032, sl=0.13, sg=0.02)
    # a starfish, a bucket and a shell
    q.piece(C.star(0.72, 5, 0.46), (2.05, -7.6), 1.0, 0.11, "#ff9a3d", 0.08, rot=0.2, stitch="#fff0d0", sl=0.10, sg=0.10, sr=0.02, si=0.08)
    for i in range(5):
        aa = 0.2 + math.pi / 2 + 2 * math.pi * i / 5
        q.sequin((2.05 + 0.36 * math.cos(aa), -7.6 + 0.36 * math.sin(aa)), 0.06, "#fff0d0", 1.17)
    x, z = 4.0, -7.35
    q.piece(C.poly([(-0.55, 0), (0.55, 0), (0.78, 1.15), (-0.78, 1.15)], 0.10), (x, z), 1.0, 0.18, "#8a5cf0", 0.07, stitch="#e6dcff")
    q.piece(C.box(1.72, 0.20, 0.08), (x, z + 1.08), 1.16, 0.09, "#b093ff", 0.02)
    aa = np.linspace(0.15, math.pi - 0.15, 16)
    q.sew(np.stack([x + 0.76 * np.cos(aa), z + 1.22 + 0.72 * np.sin(aa)], 1), 1.04, "#ffffff", closed=False, sl=0.20, sg=0.005, sr=0.045)
    # seagulls
    for x, z, s in ((1.75, 6.4, 0.8), (2.9, 5.6, 0.55)):
        for k in (-1, 1):
            g = q.group((x, z), lambda u, k=k, x=x: (-0.35 * u, 0.1 * math.sin(2 * u + x), k * 0.28 * math.sin(8 * u + x)))
            q.piece(C.soft([(0, -0.06), (k * 0.45, 0.22), (k * 0.95, 0.06), (k * 0.50, 0.42), (0, 0.12)], 6) * s, (x, z), 0.35, 0.05, "#ffffff", 0.03, g=g, stitch="#8fb6cc", sl=0.08, sg=0.08, sr=0.015, si=0.06)
    q.close()
    return q


# ---------------------------------------------------------------------------------------------------- autumn
def autumn():
    q = C.Picture(3)
    rng = q.rng
    q.cloth("#ffd9a6", "#fff3d6", tape="#8a4b2a")
    LV = ("#e8502e", "#f28a1f", "#f7b928", "#c23a2b", "#a9432a")
    f0, f1, f2 = hill(-1.3, (0.5, 0.5, 0.0), (0.15, 1.5, 1.0)), hill(-3.4, (0.55, 0.6, 1.9), (0.15, 1.7, 0.4)), hill(-6.0, (0.5, 0.52, 3.6), (0.12, 1.9, 2.0))
    # a cloud of knitting
    for x, z, s, sp in ((-3.6, 7.9, 0.95, 0.2), (4.6, 8.6, 0.8, -0.15)):
        g = q.group((x, z), lambda u, sp=sp: (sp * u, 0, 0))
        q.piece(C.union(np.array([(0, 0.15, 0.85), (-0.95, -0.05, 0.62), (0.95, 0.0, 0.66), (0.42, 0.45, 0.62)]) * s, -0.42 * s), (x, z), 0.05, 0.15, "#fffaf0", 0.12, g=g, stitch="#e6c793")
    # a balloon of patches goes up
    bx, bz = 2.95, 3.9
    g = q.group((bx, bz - 2), lambda u: (0.12 * math.sin(1.3 * u), 0.55 * u + 0.12 * math.sin(2.1 * u) - 0.4, 0.05 * math.sin(1.3 * u + 1)))
    n = 6
    cols = ("#e8443a", "#ffd23f", "#2aa79b", "#ff8a3d", "#7a5cd6", "#f4f0e2")
    prof = lambda s: 1.72 * math.sin(math.pi * min(1, s) ** 0.80 * 0.965 + 0.03) ** 0.72 if 0 < s < 1 else 0.0  # noqa: E731
    zz = np.linspace(0.0, 1, 26)
    for i in range(n):
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        ca, cb = math.sin(a * math.pi / 2), math.sin(b * math.pi / 2)
        w = np.array([max(0.30, prof(s) if 0.02 < s < 0.98 else 0.30) for s in zz])
        z = -1.75 + 3.8 * zz
        w = np.where(zz > 0.93, w * np.sqrt(np.maximum(0.02, 1 - ((zz - 0.93) / 0.07) ** 2)), w)
        o = np.concatenate([np.stack([w * cb * 0.995, z], 1), np.stack([w * ca * 1.0, z], 1)[::-1]])
        q.piece(o, (bx, bz), 0.32 + 0.16 * math.cos((a + b) / 2 * math.pi / 2), 0.10, cols[i], 0.10, g=g, stitch="#ffffff", sl=0.13, sg=0.11, sr=0.02, si=0.08, step=0.18)
    q.piece(C.box(0.95, 0.72, 0.10), (bx, bz - 3.25), 0.40, 0.14, "#a5683a", 0.04, g=g, stitch="#ffe0b0")
    q.piece(C.box(1.12, 0.16, 0.06), (bx, bz - 2.60), 0.52, 0.07, "#7d4a26", g=g)
    for k in (-1, 1):
        q.thread((bx + k * 0.42, bz - 2.55), (bx + k * 0.30, bz - 1.72), 0.44, "#7d4a26", g, r=0.03)
    # someone in the basket: a mouse
    q.piece(C.disc(0.30, 0.27), (bx, bz - 2.32), 0.36, 0.10, "#b9b4c8", 0.06, g=g)
    for k in (-1, 1):
        q.piece(C.disc(0.15), (bx + k * 0.27, bz - 2.08), 0.34, 0.06, "#b9b4c8", 0.02, g=g)
        q.sequin((bx + k * 0.10, bz - 2.28), 0.045, "#22202c", 0.52, g, mat=SATIN)
    q.sequin((bx, bz - 2.40), 0.045, "#ff8fa6", 0.54, g, mat=SATIN)
    # hills and trees
    q.piece(C.ground(f0), h=0.10, th=0.10, col="#d9a441", puff=0.06, stitch="#fff0c8", sl=0.22, sg=0.16)

    def tree(x, z, s, col, h, lob=True):
        g = q.group((x, z), lambda u, p=x: (0, 0, 0.022 * math.sin(1.9 * u + p)))
        q.piece(C.poly([(-0.20, 0), (0.20, 0), (0.13, 1.9), (-0.13, 1.9)], 0.05), (x, z), h, 0.08, "#7a4a2e", 0.02, g=g, stitch="#c79468", sl=0.11, sg=0.10, sr=0.017, si=0.06)
        for k in (-1, 1):
            q.thread((x, z + 1.0 * s), (x + k * 0.48 * s, z + 1.65 * s), h + 0.24, "#7a4a2e", g, r=0.05)
        o = C.union(np.array([(0, 0, 0.95), (-0.55, -0.25, 0.72), (0.55, -0.25, 0.72), (-0.45, 0.45, 0.70), (0.45, 0.45, 0.70), (0, 0.80, 0.62)]) * s) if lob else C.disc(1.05 * s, 1.35 * s)
        q.piece(o, (x, z + 2.35 * s), h + 0.05, 0.13, col, 0.12, g=g, stitch="#ffe9c4")
        for _ in range(5):
            a, r = rng.uniform(0, 6.28), 0.85 * s * math.sqrt(rng.random())
            q.sequin((x + r * math.cos(a), z + 2.35 * s + r * math.sin(a)), 0.07, "#ffe08a", h + 0.27, g)

    for x, s, c, l in ((-6.0, 1.0, LV[1], 1), (-4.6, 1.25, LV[0], 0), (-3.0, 1.05, LV[2], 1), (1.55, 0.95, LV[3], 0), (5.6, 1.15, LV[1], 1)):
        tree(x, f0(x) - 0.3, s, c, 0.22, l)
    q.piece(C.ground(f1), h=0.36, th=0.12, col="#c9702c", puff=0.08, stitch="#ffdfb0", sl=0.22, sg=0.16)
    for x, s, c, l in ((-5.5, 1.1, LV[2], 1), (4.35, 1.2, LV[0], 1), (1.75, 0.8, LV[2], 0)):
        tree(x, f1(x) - 0.3, s, c, 0.48, l)
    q.piece(C.ground(f2), h=0.60, th=0.16, col="#8f4a26", puff=0.12, stitch="#f0b880", sl=0.24, sg=0.18)
    # a hedgehog walks with an apple on its back
    hx, hz = -3.2, f2(-3.2) + 0.55
    walk = lambda u: (0.55 * u - 0.5, 0.05 * abs(math.sin(8 * u)), 0.03 * math.sin(8 * u))  # noqa: E731
    g = q.group((hx, hz), walk)
    for i in range(3, -1, -1):
        for j in range(17):
            a = -0.25 + 2.95 * (j + 0.5 * (i % 2)) / 16
            r0 = 0.62 + 0.27 * i
            p0 = np.array([hx - 0.25 + 1.02 * r0 * math.cos(a), hz + 0.88 * r0 * math.sin(a)])
            e = np.array([math.cos(a), math.sin(a)])
            q.piece(C.poly([(-0.10, -0.12), (0.10, -0.12), (0, 0.38)], 0.03), p0, 0.86 + 0.045 * (3 - i), 0.06, ("#5b3524", "#6e4430", "#835641", "#9a6a52")[i], 0.01, g=g, rot=math.atan2(e[1], e[0]) - math.pi / 2, step=0.3)
    q.piece(C.soft([(-1.25, -0.52), (1.0, -0.52), (1.70, -0.20), (1.92, 0.02), (1.55, 0.22), (1.05, 0.62), (0.45, 0.30), (-0.60, 0.15), (-1.20, -0.10)], 7), (hx, hz), 1.06, 0.12, "#f2d3ac", 0.09, g=g, stitch="#b98a5c", sl=0.11, sg=0.10, sr=0.02)
    q.pompom((hx + 1.93, hz + 0.05), 0.13, "#2a1a14", 1.10, g, sub=2)
    q.button((hx + 1.12, hz + 0.20), 0.12, "#1d1412", 1.26, g, holes=0, thread="#1d1412")
    q.sequin((hx + 1.08, hz + 0.25), 0.04, "#ffffff", 1.35, g, mat=GLOW)
    q.piece(C.disc(0.17, 0.11), (hx + 1.18, hz - 0.12), 1.24, 0.02, "#ff9f8a", g=g)
    for k in (-0.75, 0.45):
        q.piece(C.disc(0.24, 0.14), (hx + k, hz - 0.58), 1.02, 0.09, "#d9a67a", 0.03, g=g)
    q.piece(C.union(np.array([(0, 0, 0.36), (-0.18, 0.05, 0.36), (0.18, 0.05, 0.36)])), (hx - 0.35, hz + 1.42), 1.08, 0.15, "#d92b2b", 0.09, g=g, stitch="#ffc4c4", sl=0.09, sg=0.09, sr=0.018, si=0.07)
    q.piece(C.leaf(0.36, 0.12), (hx - 0.33, hz + 1.78), 1.12, 0.05, "#58a84a", 0.02, g=g, rot=-0.9)
    # a pumpkin and mushrooms
    x, z = 3.3, f2(3.3) - 0.75
    for k in (-1, 1, 0):
        q.piece(C.disc(0.72 if k else 0.60, 0.78), (x + 0.58 * k, z + 0.8), 0.90 + 0.08 * (k == 0), 0.15, "#f2801f" if k else "#ff9a3d", 0.12, stitch="#ffe0b8")
    q.piece(C.poly([(-0.14, 0), (0.14, 0), (0.24, 0.50), (0.02, 0.50)], 0.05), (x, z + 1.48), 0.96, 0.12, "#5b8a3a", 0.03)
    for x, z, s in ((-5.55, f2(-5.55) - 2.2, 1.0), (-4.65, f2(-4.65) - 2.55, 0.72), (1.35, f2(1.35) - 2.3, 0.85), (5.2, f2(5.2) - 2.2, 0.9)):
        q.piece(C.box(0.42 * s, 0.85 * s, 0.10), (x, z), 0.86, 0.10, "#fff0dc", 0.03)
        a = np.linspace(0, math.pi, 18)
        q.piece(np.stack([0.80 * s * np.cos(a), 0.72 * s * np.sin(a)], 1), (x, z + 0.70 * s), 0.94, 0.14, "#e23b33", 0.09, stitch="#ffd9d2", sl=0.10, sg=0.10, sr=0.02)
        for dx, dz, r in ((-0.35, 0.22, 0.11), (0.05, 0.42, 0.13), (0.42, 0.18, 0.10)):
            q.sequin((x + dx * s, z + 0.70 * s + dz * s), r * s, "#fff6ec", 1.13, mat=SATIN)
    # leaves that fall, on both sides of the zip
    for i in range(38):
        sd = 1 if i % 2 else -1
        x0, z0, v, s = sd * rng.uniform(1.9, 6.2), rng.uniform(-9, 24), rng.uniform(1.6, 2.7), rng.uniform(0.55, 0.95)
        a0, w = rng.uniform(0, 6.28), rng.uniform(1.6, 3.0) * rng.choice((-1, 1))
        g = q.group((x0, 0), lambda u, z0=z0, v=v, a0=a0, w=w: (0.45 * math.sin(2.1 * u + a0), z0 - v * (u + 3.7), a0 + w * u + 0.6 * math.sin(2.1 * u), 0.45 + 0.55 * abs(math.cos(1.9 * u + a0)), 1))
        h, col = rng.uniform(1.25, 1.55), LV[i % 5]
        q.piece(C.leaf(0.85 * s, 0.26 * s), (x0, -0.42 * s), h, 0.045, col, 0.02, g=g, stitch="#ffe9c4" if s > 0.7 else None, sl=0.08, sg=0.09, sr=0.015, si=0.06, step=0.14)
        q.thread((x0, -0.42 * s), (x0, 0.18 * s), h + 0.06, "#7a3a1c", g, r=0.02)
    q.close()
    return q


MAKE = (night, spring, summer, autumn)
_ = (FELT, METAL)
