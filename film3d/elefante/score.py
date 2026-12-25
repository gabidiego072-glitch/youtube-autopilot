"""What is under all that mud? One loop of LOOP seconds, in numbers only (no Blender): how the little elephant moves,
where the water goes, when each point of its skin gets clean and when it is muddy again."""

import math

import numpy as np

FPS, LOOP = 30, 14.8
FRAMES = round(FPS * LOOP)
# when things happen
ON, OFF = 0.06, 8.10  # the water
WALL = 1.55
SHAKE = (8.20, 8.95)
SUCK = (11.00, 11.95)
SPRAY = (12.42, 13.45)
G = np.array([0.0, 0.0, -9.0])


def ss(x, a, b):
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def keys(t, ks):
    """[(t, value or tuple)...] eased."""
    if t <= ks[0][0]:
        return np.asarray(ks[0][1], float)
    for (a, x), (b, y) in zip(ks, ks[1:], strict=False):
        if t <= b:
            return np.asarray(x, float) + (np.asarray(y, float) - np.asarray(x, float)) * float(ss(t, a, b))
    return np.asarray(ks[-1][1], float)


def bump(t, a, w):
    return math.exp(-(((t - a) / w) ** 2) * 4)


# ------------------------------------------------------------------ the elephant
# rest pose: it sits looking at -y with its trunk straight out
A0, TL = np.array([0.0, -0.62, 1.84]), 1.72  # root of the trunk, its length
HEAD = np.array([0.0, 0.02, 1.52])
SH = {k: np.array([k * 0.52, -0.26, 1.25]) for k in (-1, 1)}
HA = {k: np.array([k * 0.78, -0.92, 1.06]) for k in (-1, 1)}
FO = {k: np.array([k * 0.60, -0.86, 0.32]) for k in (-1, 1)}
EYE = {k: np.array([k * 0.285, -0.745, 2.03]) for k in (-1, 1)}


def trunk_r(s):
    return 0.225 - 0.125 * s**0.8


def parts():
    p = [("ball", (0, 0.12, 0.80), (0.76, 0.68, 0.84)), ("ball", (0, -0.10, 0.64), (0.70, 0.64, 0.62))]
    p += [("ball", (0, -0.22, 1.98), (0.64, 0.58, 0.58)), ("ball", (0, -0.52, 1.72), (0.36, 0.28, 0.27))]
    n = 14
    for i in range(n):
        s, s2 = i / n, (i + 1) / n
        p.append(("caps", (0, A0[1] + 0.12 - (TL + 0.12) * s, A0[2]), (0, A0[1] + 0.12 - (TL + 0.12) * s2, A0[2]), float(trunk_r(s)), float(trunk_r(s2))))
    p.append(("caps", (0, A0[1] - TL + 0.02, A0[2] + 0.03), (0, A0[1] - TL - 0.06, A0[2] + 0.075), 0.085, 0.045))  # its finger
    for k in (-1, 1):
        p.append(("ball", (k * 0.22, -0.36, 2.26), (0.33, 0.32, 0.31)))
        p.append(("ball", (k * 0.34, -0.50, 1.76), (0.27, 0.27, 0.25)))
        # ears
        p.append(("ball", (k * 1.02, 0.05, 2.04), (0.60, 0.060, 0.61)))
        p.append(("ball", (k * 0.92, 0.05, 1.77), (0.38, 0.056, 0.42)))  # clear of the arm: or skin grows between them
        p.append(("ball", (k * 0.62, -0.02, 2.00), (0.24, 0.11, 0.42)))
        # arms
        p.append(("caps", tuple(SH[k]), tuple(HA[k]), 0.225, 0.195))
        # legs, soles towards us
        p.append(("caps", (k * 0.40, -0.05, 0.40), tuple(FO[k]), 0.38, 0.300))
        p.append(("ball", (k * 0.61, -1.05, 0.33), (0.315, 0.13, 0.315)))
        for q in (-1, 0, 1):
            a = q * 0.62
            p.append(("ball", (k * 0.61 + 0.255 * math.sin(a), -1.09, 0.33 + 0.265 * math.cos(a)), (0.085, 0.075, 0.070)))
            p.append(("ball", (HA[k][0] + 0.115 * q, HA[k][1] - 0.155 + 0.03 * abs(q), HA[k][2] - 0.10), (0.058, 0.050, 0.062)))
    return p


class Skin:
    """The rest mesh, and which part moves each point."""

    def __init__(self, R, N):
        self.R, self.N = R, N
        x, y, z = R.T
        ax = np.abs(x)
        n = len(R)
        self.k = np.where(x < 0, -1.0, 1.0)
        s = (A0[1] - y) / TL
        da = np.hypot(x, z - A0[2])
        self.s = np.clip(s, 0, 1.06)
        self.wt = ss(s, -0.02, 0.16) * (1 - ss(da, 0.27, 0.36)) * (z > 1.3)
        self.wt = np.where(s > 0.20, (da < 0.45) * 1.0 * (z > 1.3), self.wt)
        # ears
        self.u = np.clip((ax - 0.60) / 1.02, 0, 1)
        self.we = (ss(ax, 0.58, 0.74) * (y > -0.32) * (z > 1.10)) * (1 - self.wt)
        self.we = np.where((z < 1.33) | (z < 1.54) & (y < -0.012), 0, self.we)
        # arms
        self.wa = np.zeros(n)
        arm = np.zeros(n, bool)
        for k in (-1, 1):
            d = HA[k] - SH[k]
            u = ((R - SH[k]) @ d) / (d @ d)
            q = np.linalg.norm(R - (SH[k] + np.clip(u, 0, 1.4)[:, None] * d), axis=1)
            arm |= (q < 0.255) & (z < 1.52) & (np.sign(x) == k) & (ax > 0.42)
            self.wa = np.maximum(self.wa, ss(u, 0.18, 0.66) * (1 - ss(q, 0.25, 0.36) * (u < 0.8)) * (q < 0.42) * (np.sign(x) == k) * (z > 0.72))
        self.wa *= self.we < 0.01
        self.wh = ss(z, 1.28, 1.62) * (1 - self.wa) * ~arm
        self.wh = np.where(self.we > 0, np.maximum(self.wh, self.we), self.wh)
        self.wf = ss(-y, 0.62, 0.95) * (z < 0.80) * (1 - self.wa)
        self.sin = np.random.default_rng(3)
        self.lo = self.noise(3.2, 7)
        self.hi = self.noise(11.0, 9)
        self.fine = self.noise(38.0, 14)
        self.th = np.clip(0.052 + 0.030 * self.lo + 0.016 * self.hi + 0.004 * self.fine, 0.016, 0.13)  # how thick the mud is
        # thin at the tip of the trunk and at the rims of the ears
        self.th *= 1 - 0.55 * ss(self.s * (self.wt > 0.5), 0.5, 1.0)

    def noise(self, f, n):
        """Smooth noise, about -1..1."""
        g = self.sin
        o = np.zeros(len(self.R))
        for _ in range(n):
            w = g.normal(0, 1, 3)
            w *= f * g.uniform(0.6, 1.4) / np.linalg.norm(w)
            o += np.sin(self.R @ w + g.uniform(0, 6.28) + 0.8 * np.sin(self.R[:, [1, 2, 0]] @ (w * 0.7)))
        return o / math.sqrt(n / 2) / 1.6

    def pose(self, P, extra=None):
        """extra: how much further out than the skin (in rest space)."""
        X = self.R if extra is None else self.R + self.N * extra[:, None]
        X = X.copy()
        # cheeks, and the bulge that goes along the trunk
        if P["puff"]:
            for k in (-1, 1):
                c = np.array([k * 0.36, -0.50, 1.76])
                d = X - c
                X += d * (0.34 * P["puff"] * np.exp(-((np.linalg.norm(d, axis=1) / 0.36) ** 4)))[:, None]
        # the trunk: rings that follow a curve
        i = np.nonzero(self.wt > 0.001)[0]
        s = self.s[i]
        c, T, S, U = trunk(P)
        n = len(c) - 1
        q = np.clip(s, 0, 1) * n
        j = np.minimum(q.astype(int), n - 1)
        f = (q - j)[:, None]
        lp = lambda a: a[j] * (1 - f) + a[j + 1] * f  # noqa: E731
        o = X[i] - np.stack([np.zeros(len(i)), A0[1] - TL * np.clip(s, 0, 1), np.full(len(i), A0[2])], 1)
        fat = 1 + 0.045 * np.sin(s * 95) * ss(s, 0.03, 0.12) * (1 - 0.6 * s) + P["bulge"][1] * np.exp(-(((s - P["bulge"][0]) / 0.085) ** 2))
        Y = lp(c) + lp(S) * (o[:, 0] * fat)[:, None] - lp(T) * o[:, 1:2] + lp(U) * (o[:, 2] * fat)[:, None]
        w = self.wt[i][:, None]
        X[i] = X[i] * (1 - w) + Y * w
        # ears: they turn about their root, and the outside arrives late
        i = np.nonzero(self.we > 0.001)[0]
        k, u = self.k[i], self.u[i]
        a = np.where(k < 0, P["ear"][0], P["ear"][1])
        lag = np.where(k < 0, P["lag"][0], P["lag"][1])
        an = np.radians(a + lag * u**1.5) * self.we[i]
        px = k * 0.58
        dx, dy = (X[i, 0] - px) * k, X[i, 1]
        X[i, 0] = px + k * (dx * np.cos(an) - dy * np.sin(an))
        X[i, 1] = dx * np.sin(an) + dy * np.cos(an)
        # the head
        M, off = head(P)
        w = self.wh[:, None]
        X = X * (1 - w) + ((X - HEAD) @ M.T + HEAD + off) * w
        # arms
        for q, kk in enumerate((-1, 1)):
            i = np.nonzero((self.wa > 0.001) & (self.k == kk))[0]
            X[i] = turn(X[i], SH[kk], P["arm"][q], self.wa[i], kk, P["out"][q])
            i = np.nonzero((self.wf > 0.001) & (self.k == kk))[0]
            an = np.radians(P["foot"][q]) * self.wf[i]
            d = X[i] - np.array([kk * 0.60, -0.90, 0.33])
            X[i, 0] = kk * 0.60 + d[:, 0] * np.cos(an) - d[:, 2] * np.sin(an)
            X[i, 2] = 0.33 + d[:, 0] * np.sin(an) + d[:, 2] * np.cos(an)
        return whole(P, X)


def turn(X, c, up, w, k, out):
    a, b = np.radians(up) * w, np.radians(out) * w * k
    d = X - c
    y, z = d[:, 1] * np.cos(a) + d[:, 2] * np.sin(a), -d[:, 1] * np.sin(a) + d[:, 2] * np.cos(a)
    x, y = d[:, 0] * np.cos(b) - y * np.sin(b), d[:, 0] * np.sin(b) + y * np.cos(b)
    return c + np.stack([x, y, z], 1)


def whole(P, X):
    """Breath, squash, wobble, and the way it faces."""
    X = np.atleast_2d(X).copy()
    q = P["sq"]
    h = np.clip(X[:, 2] / 2.4, 0, 1.2)
    X[:, 2] *= 1 - q
    X[:, :2] *= 1 + 0.5 * q
    X[:, 0] += P["sway"] * h**1.5
    X[:, 1] += P["nod"] * h**1.5
    a = math.radians(P["yaw"])
    c, s = math.cos(a), math.sin(a)
    return X @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def rot(p, y, r):
    """Pitch (down +), yaw (to its left, our right +), roll."""
    p, y, r = np.radians([p, y, r])
    X = np.array([[1, 0, 0], [0, np.cos(p), -np.sin(p)], [0, np.sin(p), np.cos(p)]])
    Z = np.array([[np.cos(y), -np.sin(y), 0], [np.sin(y), np.cos(y), 0], [0, 0, 1]])
    Y = np.array([[np.cos(r), 0, np.sin(r)], [0, 1, 0], [-np.sin(r), 0, np.cos(r)]])
    return Z @ X @ Y


def head(P):
    return rot(*P["head"]), np.array([0, 0, P["lift"]])


def trunk(P, n=48):
    """Its middle line with three axes at each point: forwards, sideways, upwards. th: degrees down from straight ahead."""
    s = np.linspace(0, 1, n + 1)
    k = np.linspace(0, 1, len(P["th"]))
    sm = lambda v: np.convolve(np.pad(np.interp(s, k, v), 6, mode="edge"), np.ones(13) / 13, "valid")  # noqa: E731
    th, ph = np.radians(sm(P["th"])), np.radians(sm(P["ph"]))
    T = np.stack([np.sin(ph), -np.cos(ph) * np.cos(th), -np.sin(th) * np.cos(ph)], 1)
    T /= np.linalg.norm(T, axis=1)[:, None]
    S = np.stack([np.cos(ph), np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th)], 1)
    S -= T * (S * T).sum(1)[:, None]
    S /= np.linalg.norm(S, axis=1)[:, None]
    U = np.cross(T, S)
    U *= np.where((U * np.stack([np.zeros(n + 1), -np.sin(th), np.cos(th)], 1)).sum(1) < 0, -1, 1)[:, None]
    ds = TL * P.get("long", 1.0) / n
    c = A0 + np.concatenate([[np.zeros(3)], np.cumsum((T[1:] + T[:-1]) / 2 * ds, 0)])
    return c, T, S, U


def place(P, x):
    """A point of its head (rest space) in the world, and the axes of the head there (columns)."""
    M, off = head(P)
    X = whole(P, (np.atleast_2d(x) - HEAD) @ M.T + HEAD + off)
    a = math.radians(P["yaw"])
    Y = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    return X[0], Y @ M


def nozzle(P):
    """The tip of its trunk and where it points."""
    c, T, _s, _u = trunk(P)
    a, M = place(P, c[-1])
    return a, M @ T[-1]


# ------------------------------------------------------------------ how it moves
CURL = (78, 100, 175, 290, 380)
HANG = (62, 92, 88, 70, 30)
PUD = np.array([0.16, -1.80, 0.0])  # the puddle


def state(t):
    t = t % LOOP
    w = 2 * math.pi
    tick = float(ss(t, 5.0, 5.2) * (1 - ss(t, 6.45, 6.7)))  # it tickles
    toes = float(ss(t, 6.65, 6.8) * (1 - ss(t, 7.55, 7.8)))
    sh = float(ss(t, SHAKE[0], SHAKE[0] + 0.08) * (1 - ss(t, SHAKE[1] - 0.25, SHAKE[1])))
    shw = math.sin((t - SHAKE[0]) * w * 6.2)
    spr = float(ss(t, SPRAY[0], SPRAY[0] + 0.06) * (1 - ss(t, SPRAY[1] - 0.15, SPRAY[1])))
    hp = keys(t, [(0, (17, 0, 0)), (0.75, (15, 0, 0)), (1.12, (0, 0, 0)), (1.95, (4, -4, -3)), (2.3, (-9, 4, 3)), (3.1, (-7, 0, 0)), (3.4, (0, -17, -9)), (4.15, (0, -15, -9)), (4.5, (0, 17, 9)), (5.0, (0, 15, 8)), (5.3, (-9, 0, 4)), (6.4, (-9, 0, -4)), (6.8, (6, 0, 0)), (7.6, (6, 0, 4)), (8.2, (3, 0, 0)), (9.0, (3, 0, 0)), (9.35, (-7, 0, 0)), (10.0, (-5, 6, 5)), (10.25, (11, 22, 0)), (10.62, (11, 20, 0)), (10.80, (2, 0, 0)), (11.0, (2, 0, 0)), (11.25, (15, 13, 2)), (11.95, (15, 13, 2)), (12.3, (-13, 0, 0)), (13.4, (-13, 0, 0)), (13.9, (12, 0, 0)), (14.35, (18, 0, 0)), (LOOP, (17, 0, 0))])
    hp = hp + np.array([0, 24 * shw * sh, 9 * shw * sh]) + np.array([1.2 * math.sin(t * 2.6), 0, 5 * math.sin(t * 15) * tick])
    hp[0] += 2.5 * math.sin((t - SPRAY[0]) * w * 9) * spr
    th = keys(t, [(0, CURL), (1.0, CURL), (1.35, HANG), (1.95, HANG), (2.35, (52, 44, 24, 2, -14)), (2.95, (40, 28, 6, -16, -34)), (3.35, HANG), (4.9, HANG), (5.25, (30, 0, -50, -95, -130)), (6.45, (30, 0, -50, -95, -130)), (6.85, HANG), (8.95, HANG), (9.30, (20, -22, -72, -105, -120)), (9.95, (24, -10, -60, -98, -120)), (10.3, HANG), (10.95, HANG), (11.22, (54, 78, 82, 72, 96)), (11.95, (54, 78, 82, 72, 96)), (12.28, (6, -42, -96, -140, -166)), (13.45, (8, -40, -94, -136, -160)), (13.9, (62, 92, 100, 110, 120)), (14.45, CURL), (LOOP, CURL)])
    ph = keys(t, [(0, (0, 0, 0, 0, 0)), (1.35, (0, 0, 0, 0, 0)), (1.6, (0, 4, 10, 16, 20)), (2.0, (0, 0, 0, 0, 0)), (3.4, (0, 0, 0, 0, 0)), (3.7, (0, 8, 16, 22, 26)), (4.3, (0, -8, -16, -22, -26)), (4.9, (0, 0, 0, 0, 0)), (9.0, (0, 0, 0, 0, 0)), (10.95, (0, 0, 0, 0, 0)), (11.25, (6, 14, 16, 10, 0)), (11.95, (6, 14, 16, 10, 0)), (12.3, (0, 0, 0, 0, 0)), (LOOP, (0, 0, 0, 0, 0))])
    wv = float(ss(t, 9.3, 9.4) * (1 - ss(t, 9.85, 10.0)))
    ph = ph + np.array([0, 6, 16, 26, 34]) * (math.sin((t - 9.3) * w * 2.6) * wv + 0.9 * math.sin((t - SHAKE[0]) * w * 6.2 - 1.3) * sh + 0.35 * math.sin(t * 13) * tick)
    th = th + np.array([0, 2, 5, 8, 10]) * (math.sin(t * 2.2) * 0.6 + 0.5 * math.sin(t * 17) * tick)
    # ears: 0 = open, 78 = folded back
    e = [keys(t, [(0, 74), (3.05, 72), (3.30, 8), (4.15, 6), (4.6, 24), (9.05, 22), (9.25, -14), (9.45, 20), (9.65, -14), (9.85, 20), (10.4, 20), (10.8, 4), (11.1, 22), (12.3, 40), (13.4, 40), (14.2, 72), (LOOP, 74)]), keys(t, [(0, 74), (4.05, 72), (4.30, 8), (5.0, 6), (5.4, 24), (9.05, 22), (9.25, -14), (9.45, 20), (9.65, -14), (9.85, 20), (10.4, 20), (10.8, 4), (11.1, 22), (12.3, 40), (13.4, 40), (14.2, 72), (LOOP, 74)])]
    ear = [float(e[0]) + 30 * shw * sh + 7 * math.sin(t * 16) * tick, float(e[1]) - 30 * shw * sh + 7 * math.sin(t * 16 + 1) * tick]
    dt = 0.05
    if not sh:
        lag = [0.0, 0.0]
    else:
        c = math.cos((t - SHAKE[0]) * w * 6.2)
        lag = [-22 * c * sh, 22 * c * sh]
    flap = float(ss(t, 9.05, 9.15) * (1 - ss(t, 9.95, 10.1)))
    lag = [q + 16 * math.cos((t - 9.05) * w * 2.5) * flap for q in lag]
    jet = float(ss(t, 3.3, 3.4) * (1 - ss(t, 4.05, 4.2))), float(ss(t, 4.3, 4.4) * (1 - ss(t, 4.9, 5.05)))  # the water shakes the ear
    lag = [lag[0] + 13 * math.sin(t * 37) * jet[0], lag[1] + 13 * math.sin(t * 37) * jet[1]]
    _ = dt
    lid = float(keys(t, [(0, 1), (1.02, 1), (1.18, 0), (1.42, 0), (1.47, 1), (1.55, 0), (1.95, 0.15), (2.05, 1), (2.2, 0.35), (3.0, 0.45), (3.3, 0.55), (4.9, 0.55), (5.05, 0.0), (5.25, 1), (6.45, 1), (6.65, 0.1), (6.95, 0.62), (7.6, 0.62), (7.75, 0.05), (8.1, 0.05), (8.18, 1), (8.95, 1), (9.1, 0), (9.95, 0.0), (10.0, 1), (10.08, 0.05), (10.75, 0.05), (10.86, 0.52), (11.05, 0.52), (11.3, 0.4), (12.2, 0.3), (12.4, 1), (13.75, 1), (13.86, 0.02), (14.2, 0.05), (14.32, 1), (LOOP, 1)]))
    look = keys(t, [(0, (0, -0.1)), (1.18, (0.15, -0.1)), (1.95, (0.1, 0.2)), (2.4, (0, -0.5)), (3.1, (0, -0.4)), (3.4, (-0.6, 0)), (4.2, (0.7, 0)), (5.0, (0.1, 0)), (6.8, (0, -0.5)), (8.0, (0.1, 0)), (9.1, (0.1, 0.05)), (10.12, (0.1, 0)), (10.3, (0.65, -0.6)), (10.62, (0.65, -0.6)), (10.74, (0.08, 0.05)), (11.05, (0.08, 0.05)), (11.25, (0.5, -0.5)), (12.1, (0, 0.1)), (13.86, (0.08, 0.1)), (LOOP, (0, 0))])
    mouth = float(keys(t, [(0, 0), (1.1, 0), (1.25, 0.55), (1.75, 0.35), (2.6, 0.55), (3.2, 0.3), (5.0, 0.4), (5.25, 1.0), (6.5, 1.0), (6.8, 0.5), (8.1, 0.4), (8.25, 0.0), (9.0, 0.1), (9.25, 1.0), (10.0, 0.9), (10.3, 0.2), (10.85, 0.42), (11.15, 0.3), (11.4, 0), (13.7, 0), (13.9, 0.4), (14.3, 0.1), (14.5, 0), (LOOP, 0)]))
    sk = float(ss(t, SUCK[0] + 0.28, SUCK[0] + 0.36) * (1 - ss(t, SUCK[1] - 0.05, SUCK[1])))
    gulp = ((t - SUCK[0]) * 3.4) % 1.0
    bl = (1.0 - gulp, 0.36 * sk * math.sin(math.pi * gulp) ** 0.7) if t < 12.3 else ((t - 12.3) * 4.0, 0.42 * (12.3 < t < 12.55))
    return dict(
        head=hp,
        lift=0.05 * math.sin(t * 15) * tick + float(keys(t, [(0, -0.05), (0.8, -0.05), (1.12, 0.03), (1.4, 0), (9.1, 0), (9.3, 0.05), (10.0, 0), (12.0, 0), (12.32, 0.08), (12.45, -0.02), (13.4, 0.0), (14.3, -0.05), (LOOP, -0.05)])),
        th=th,
        ph=ph,
        long=float(keys(t, [(0, 0.94), (1.0, 0.94), (1.4, 1.0), (11.0, 1.0), (11.25, 1.13), (11.95, 1.13), (12.3, 1.0), (13.9, 1.0), (14.4, 0.94), (LOOP, 0.94)])),
        bulge=bl,
        puff=float(keys(t, [(0, 0), (11.3, 0), (12.1, 1.0), (12.42, 1.15), (13.45, 0), (LOOP, 0)])),
        ear=ear,
        lag=lag,
        arm=[float(keys(t, [(0, -26), (4.95, -26), (5.2, 26), (6.4, 26), (6.75, -20), (9.05, -20), (9.25, 44), (9.95, 40), (10.3, -20), (13.5, -20), (14.2, -26), (LOOP, -26)])) + 9 * math.sin(t * 19 + q) * tick + 10 * math.sin((t - 9.2) * w * 2.6 + q * 3) * wv for q in (0, 1)],
        out=[float(keys(t, [(0, -12), (4.95, -12), (5.2, 20), (6.4, 20), (6.75, -8), (9.05, -8), (9.25, 18), (9.95, 16), (10.3, -8), (LOOP, -12)]))] * 2,
        foot=[10 * math.sin(t * 21) * toes * (1 if t < 7.2 else 0.4), 10 * math.sin(t * 21 + 1) * toes * (0.4 if t < 7.2 else 1)],
        sq=0.012 * math.sin(t * 2.6) - 0.03 * bump(t, 1.16, 0.12) + 0.030 * math.sin(t * 15) * tick + 0.05 * bump(t, 12.42, 0.10) - 0.05 * bump(t, 12.25, 0.16) + 0.012 * math.sin(t * 60) * spr + 0.05 * bump(t, 13.62, 0.10),
        sway=0.10 * shw * sh + 0.035 * math.sin(t * 15) * tick,
        nod=0.05 * bump(t, 0.35, 0.3) + 0.04 * math.sin(t * 15 + 1) * tick,
        yaw=-9 + 3 * math.sin(2 * math.pi * t / LOOP),
        lid=lid,
        look=look,
        mouth=mouth,
        sk=sk,
        spr=spr,
    )


# ------------------------------------------------------------------ the water
# t, where it aims (x, z on the plane y = -0.7), half the width of the fan, its angle (0 = upright)
AIM = [
    (0.0, 1.35, 2.02, 0.20, 0), (ON, 1.15, 2.02, 0.20, 0), (0.86, -1.05, 1.98, 0.20, 0),  # across the face: two eyes
    (1.18, -0.86, 2.36, 0.24, 0), (1.92, 0.92, 2.36, 0.24, 8),
    (2.20, 0.10, 1.78, 0.26, 90), (2.52, 0.0, 1.66, 0.34, 90), (2.98, 0.0, 1.98, 0.30, 90),  # the trunk, held out
    (3.22, -0.80, 2.42, 0.26, 20), (3.42, -1.24, 2.20, 0.28, 60), (3.62, -1.22, 1.74, 0.28, 100), (3.84, -0.78, 1.52, 0.26, 150), (4.08, -0.92, 2.02, 0.32, 180),  # an ear
    (4.30, 0.80, 2.42, 0.26, 160), (4.50, 1.24, 2.20, 0.28, 120), (4.68, 1.22, 1.74, 0.28, 80), (4.84, 0.78, 1.52, 0.26, 30), (4.98, 0.92, 2.02, 0.32, 0),  # the other
    (5.12, 0.86, 1.34, 0.20, 0), (5.48, -0.86, 1.28, 0.20, 0), (5.58, -0.90, 1.02, 0.19, 0), (5.96, 0.90, 0.98, 0.19, 0), (6.06, 0.86, 0.72, 0.19, 0), (6.46, -0.86, 0.68, 0.19, 0),  # the belly: it tickles
    (6.62, -0.92, 0.52, 0.18, 30), (6.80, -0.62, 0.62, 0.18, 90), (6.96, -0.34, 0.36, 0.18, 170), (7.10, -0.62, 0.12, 0.18, 270), (7.22, -0.60, 0.34, 0.26, 330),  # a foot
    (7.40, 0.32, 0.36, 0.18, 330), (7.54, 0.60, 0.62, 0.18, 270), (7.68, 0.94, 0.36, 0.18, 190), (7.78, 0.60, 0.12, 0.18, 90), (7.86, 0.60, 0.36, 0.28, 30),
    (OFF, 1.5, 0.7, 0.2, 0), (LOOP, 1.35, 2.02, 0.20, 0),
]


def jet(t):
    """tip, where it aims, half fan, fan axis, on."""
    q = np.array(AIM)
    i = min(np.searchsorted(q[:, 0], t, "right"), len(q) - 1)
    a, b = q[i - 1], q[i]
    u = (t - a[0]) / max(1e-6, b[0] - a[0])
    # through the points at an even pace (Catmull-Rom)
    p0, p3 = q[max(0, i - 2)], q[min(len(q) - 1, i + 1)]
    v = 0.5 * (2 * a[1:3] + (b[1:3] - p0[1:3]) * u + (2 * p0[1:3] - 5 * a[1:3] + 4 * b[1:3] - p3[1:3]) * u**2 + (3 * a[1:3] - p0[1:3] - 3 * b[1:3] + p3[1:3]) * u**3)
    lin = a[1:3] + (b[1:3] - a[1:3]) * ss(u, 0, 1)
    v = v if 1 < i < len(q) - 2 else lin
    h, an = a[3] + (b[3] - a[3]) * u, math.radians(a[4] + (b[4] - a[4]) * u)
    on = float(t >= ON) * float(t <= OFF - 0.10)
    tip = np.array([0.62 + 0.10 * v[0], -4.05, 0.72 + 0.10 * (v[1] - 1.2)])
    tip = tip + np.array([0.9, -0.8, -1.5]) * float(ss(t, OFF - 0.05, OFF + 0.45) * (1 - ss(t, LOOP - 0.55, LOOP - 0.05)))
    at = np.array([v[0], -0.70, v[1]])
    f = at - tip
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1])
    r /= np.linalg.norm(r)
    up = np.cross(r, f)
    return tip, at, h, r * math.sin(an) + up * math.cos(an), on


def wash(skin, log=print):
    """When each point gets clean (Tc), where it is at that moment (Pc), and when it is muddy again (Tm)."""
    n = len(skin.R)
    Tc = np.full(n, np.inf)
    Pc = np.zeros((n, 3), "f4")
    rag = 0.10 * skin.hi + 0.07 * skin.fine
    sub = 3
    rays, hits = {}, {}  # for the picture of the water: how far it goes, and where it lands
    g0 = np.random.default_rng(6)
    for f in range(int(ON * FPS), int(OFF * FPS) + 1):
        t = f / FPS
        X = skin.pose(state(t), skin.th * (Tc == np.inf))
        tip, _at, _h, _a, _o = jet(t)
        D = X - tip
        dist = np.linalg.norm(D, axis=1)
        D /= dist[:, None]
        # what the water can see
        bx = np.clip(((np.arctan2(D[:, 0], D[:, 1]) + 0.6) / 0.007).astype(int), 0, 199)
        bz = np.clip(((D[:, 2] + 0.35) / 0.007).astype(int), 0, 199)
        near = np.full(200 * 200, 1e9)
        b = bx * 200 + bz
        np.minimum.at(near, b, dist)
        see = dist < near[b] + 0.075
        for q in range(sub):
            tt = t + q / sub / FPS
            tip2, at, h, ax, on = jet(tt)
            if not on:
                continue
            fw = at - tip2
            L = np.linalg.norm(fw)
            fw = fw / L
            side = np.cross(fw, ax)
            c = D @ fw
            a, s = (D @ ax) / c * L, (D @ side) / c * L
            hit = see & (Tc == np.inf) & (np.abs(a) < h * (1 + rag)) & (np.abs(s) < 0.075 * (1 + 2 * rag))
            Tc[hit] = tt
            Pc[hit] = X[hit]
            if q == 0:
                on_ = np.nonzero(see & (np.abs(a) < h) & (np.abs(s) < 0.05))[0]
                far = np.full(24, np.inf)
                np.minimum.at(far, np.clip(((a[on_] / h + 1) * 12).astype(int), 0, 23), dist[on_])
                rays[f] = far
                if len(on_) > 5:
                    hits[f] = X[g0.choice(on_, 45)]
                else:  # it misses, and splashes on the tiles
                    d = fw + ax * (g0.uniform(-1, 1, 45) * h / L)[:, None]
                    e = np.minimum((WALL - tip2[1]) / d[:, 1], np.where(d[:, 2] < -1e-3, -tip2[2] / np.minimum(d[:, 2], -1e-3), 1e9))
                    hits[f] = tip2 + d * e[:, None] * 0.995
    left = Tc == np.inf
    log("washed", round(1 - left.mean(), 3), flush=True)
    X = skin.pose(state(SHAKE[0]), skin.th)
    Tc[left] = SHAKE[0] + 0.05 + 0.50 * np.clip(0.5 + 0.35 * skin.lo + 0.25 * skin.hi, 0, 1)[left]
    Pc[left] = X[left]
    # muddy again: blobs, from the top down
    g = np.random.default_rng(8)
    X = skin.pose(state(13.0))
    Tm = np.full(n, np.inf)
    blobs = []
    order = g.permutation(n)[:4000]
    order = order[np.argsort(-(X[order, 2] + 0.5 * g.random(4000)))]
    pick = order[np.linspace(0, len(order) - 1, 230).astype(int)]
    for q, i in enumerate(pick):
        u = q / len(pick)
        tm = SPRAY[0] + 0.24 + 1.02 * u**1.15 + g.uniform(-0.05, 0.05)
        r = g.uniform(0.13, 0.30)
        d = np.linalg.norm(X - X[i], axis=1) / r + 0.16 * skin.hi + 0.10 * skin.fine
        T = tm + 0.10 * d
        Tm = np.where((d < 1) & (T < Tm), T, Tm)
        blobs.append((tm, X[i].copy(), r))
    rest = Tm == np.inf
    log("splashed", round(1 - rest.mean(), 3), flush=True)
    Tm[rest] = 13.62 + 0.30 * np.clip(0.5 - 0.4 * skin.lo, 0, 1)[rest]
    return dict(Tc=Tc, Pc=Pc, Tm=Tm, blobs=blobs, rays=rays, hits=hits)


def mud(t, Tc, Tm):
    """How much mud there is on each point: 1 = all of it."""
    gone = 1 - ss(t - Tc, 0.0, 0.10)
    back = np.where(t > Tm, ss(t - Tm, 0.0, 0.10) * (1 + 0.55 * np.exp(-np.clip(t - Tm, 0, 9) / 0.16)), 0)
    return np.where(t < 11, gone, back)


# ------------------------------------------------------------------ the camera
def camera(t):
    """Where it is, what it looks at, the lens, the focus."""
    k = keys(t % LOOP, [(0, (0.10, -7.0, 2.05, 0.0, -0.4, 1.55, 52, 0)), (1.0, (0.10, -6.8, 2.05, 0.0, -0.4, 1.62, 53, 0)), (2.0, (0.05, -6.8, 2.05, 0.0, -0.4, 1.62, 52, 0)), (3.0, (0.05, -6.8, 2.0, 0.0, -0.4, 1.50, 48, 0)), (4.1, (-0.10, -6.8, 2.0, -0.08, -0.4, 1.50, 46, 0)), (5.0, (0.10, -6.8, 1.95, 0.08, -0.4, 1.42, 46, 0)), (6.5, (0.0, -6.8, 1.85, 0.0, -0.4, 1.18, 48, 0)), (7.8, (0.0, -6.8, 1.75, 0.0, -0.4, 1.10, 47, 0)), (9.0, (0.0, -7.0, 1.85, 0.0, -0.4, 1.38, 43, 0)), (10.0, (0.0, -7.0, 1.85, 0.0, -0.4, 1.42, 44, 0)), (11.3, (0.12, -7.0, 2.0, 0.12, -0.6, 1.22, 43, 0)), (12.2, (0.0, -7.2, 1.9, 0.0, -0.5, 1.52, 40, 0)), (13.4, (0.0, -7.2, 1.9, 0.0, -0.5, 1.52, 40, 0)), (14.4, (0.10, -7.0, 2.05, 0.0, -0.4, 1.55, 51, 0)), (LOOP, (0.10, -7.0, 2.05, 0.0, -0.4, 1.55, 52, 0))])
    return k
