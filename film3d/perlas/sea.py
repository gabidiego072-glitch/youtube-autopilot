"""What every bead does: thousands of beads on threads that only go up and down draw a sea, dolphins and a whale.
Plain numpy: the picture and the soundtrack read the same moments."""

import math

import numpy as np

FPS = 24
D, R = 0.0405, 1.62  # gap between threads, radius of the sculpture
SEA, TOP = 1.15, 3.25  # height of the calm sea, and where the golden ball waits
BALL = (-0.86, 0.0)
DROP = 0.72  # the golden ball reaches the sea
SWELL = 3.0
JUMPS = [(5.7, -0.62, -0.55, 1), (6.75, 0.80, 0.50, -1)]  # start, x, y, direction
TRIO = 8.0
JUMPS += [(TRIO, -0.55, -0.82, 1), (TRIO + 0.22, -0.70, 0.0, 1), (TRIO + 0.44, -0.55, 0.82, 1)]
HUSH, BREACH, FLY = 10.3, 12.55, 2.05  # silence; the whale comes out; how long its arc lasts
SPLASH = BREACH + FLY + 0.05
SPL = (0.98, 0.0)
END = 19.5
FRAMES = round(END * FPS)

q, r = np.meshgrid(np.arange(-60, 61), np.arange(-60, 61))
q, r = q.ravel(), r.ravel()
X, Y = D * (q + r / 2), D * r * math.sqrt(3) / 2
_in = np.hypot(X, Y) < R
_in &= np.hypot(X - BALL[0], Y - BALL[1]) > 0.055  # room for the golden ball
X, Y = X[_in], Y[_in]
THREADS = N = len(X)
# every thread carries LAY beads: together they look like one, and when an animal goes by they spread out to fill its
# body from back to belly (the last one stays in the sea)
LAY = 6
BEADS = N * LAY
RND = np.random.default_rng(5).random((3, LAY, N))
XX, YY = np.tile(X, LAY), np.tile(Y, LAY)


def ss(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def ring(x, y, t, x0, y0, t0, amp, c=0.95, lam=0.46, wide=0.34, fade=0.55):
    """A ripple that opens from (x0, y0)."""
    s = t - t0
    if s <= 0:
        return 0.0 * x
    d = np.hypot(x - x0, y - y0)
    p = d - c * s
    out = np.exp(-((p / wide) ** 2)) * np.cos(2 * math.pi * p / lam) / (1 + 0.9 * d)
    dip = -np.exp(-((d / 0.16) ** 2)) * math.exp(-s * 3.2) * math.cos(s * 11) * 1.5 * min(1, s * 9)
    return amp * math.exp(-fade * s) * min(1, s * 5) * (out + dip)


def landings():
    """(x, y, time, strength) of everything that falls into the sea."""
    out = [(*BALL, DROP, 0.15)]
    for t, x, y, d in JUMPS:
        out += [(x, y, t + 0.05, 0.05), (x + d * DSPAN, y, t + DFLY + 0.05, 0.10)]
    return out + [(-0.92, 0.0, BREACH, 0.12)]


DSPAN, DFLY = 1.45, 1.05


def surface(x, y, t):
    h = 0.012 * np.sin(2.1 * x + 1.3 * t) * np.cos(1.7 * y - 0.9 * t)
    for x0, y0, t0, a in landings():
        h = h + ring(x, y, t, x0, y0, t0, a)
    for k, (dt, a) in enumerate(((0.55, 0.06), (1.1, 0.045))):  # the ball goes on bobbing
        h = h + ring(x, y, t, *BALL, DROP + dt, a)
    a = 0.20 * ss(t, SWELL - 0.8, SWELL + 2.0) * (1 - 0.45 * ss(t, 5.2, 6.4)) * (1 - ss(t, HUSH - 0.9, HUSH + 0.7))
    if a > 1e-4:
        w = 0.0
        for kx, ky, om, g, ph in ((2.7, 0.9, 2.6, 0.62, 0.0), (1.6, -2.3, 2.2, 0.38, 1.7), (4.6, 2.9, 3.6, 0.17, 0.6)):
            v = np.sin(kx * x + ky * y - om * t + ph)
            w = w + g * (((v + 1) / 2) ** 1.7 * 2 - 0.86)  # pointed crests, wide troughs
        h = h + a * w
    # something very big goes round underneath
    s = (t - HUSH - 0.15) / (BREACH - HUSH - 0.15)
    if 0 < s < 1.1:
        px, py = shadow(s)
        d2 = (x - px) ** 2 + (y - py) ** 2
        h = h + 0.17 * math.sin(math.pi * min(1, s * 1.02)) ** 0.6 * np.exp(-d2 / 0.10)
    # the splash of the whale: a great ring, then smaller ones, that calm down
    for dt, a in ((0.0, 0.62), (0.42, 0.30), (0.95, 0.14)):
        h = h + ring(x, y, t, *SPL, SPLASH + dt, a, c=1.15, lam=0.75, wide=0.42, fade=0.62)
    return h * (1 - 0.94 * ss(t, 17.0, END - 0.15))


def shadow(s):
    a = math.pi * (-0.55 + 1.55 * s)
    return 0.78 * math.cos(a), -0.72 * math.sin(a) * (1 - 0.6 * s)


def crown(t):
    """The beads thrown up by the splash (height over the sea)."""
    s = t - SPLASH
    if not 0 < s < 2.2:
        return np.zeros((LAY, N))
    d = np.hypot(X - SPL[0], Y - SPL[1])
    v = (3.5 * np.exp(-((d - 0.30) ** 2) / 0.05) + 2.0 * np.exp(-((d - 0.62) ** 2) / 0.10)) * (0.35 + 0.75 * RND[0])
    u = np.maximum(0, s - d * 0.22)
    return np.maximum(0, v * u - 0.5 * 5.2 * u * u) * (RND[1] < 0.55)


# ------------------------------------------------------------------ animals

BODY = {
    "whale": (
        2.0,
        [
            (0, 0.07),
            (0.05, 0.16),
            (0.15, 0.245),
            (0.30, 0.295),
            (0.45, 0.265),
            (0.62, 0.185),
            (0.8, 0.115),
            (0.93, 0.082),
            (1, 0.07),
        ],
    ),
    "dolphin": (
        1.22,
        [
            (0, 0.022),
            (0.09, 0.040),
            (0.14, 0.095),
            (0.26, 0.135),
            (0.42, 0.148),
            (0.6, 0.110),
            (0.8, 0.055),
            (1, 0.024),
        ],
    ),
}  # length, and radius along it from the nose


BEND = 0.45


class Path:
    """An arc out of the sea and back, measured along its length; it goes on straight below the water."""

    def __init__(self, x0, y0, d, span, high, t0, fly):
        self.t0, self.fly = t0, fly
        u = np.linspace(-0.55, 1.75, 700)
        self.u = u
        z = np.where((u > 0) & (u < 1), 4 * high * u * (1 - u), np.where(u <= 0, 4 * high * u, -4 * high * (u - 1)))
        self.p = np.stack([x0 + d * span * u, np.full_like(u, y0), SEA - 0.10 + z], 1)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]

    def head(self, t):
        return np.interp((t - self.t0) / self.fly, self.u, self.s)

    def at(self, s):
        f = lambda v: np.array([np.interp(v, self.s, self.p[:, k]) for k in range(3)])
        a, b = f(s + 0.02), f(s - 0.02)
        g = a - b
        return f(s), g / max(1e-9, np.linalg.norm(g))


def animal(kind, path, t, roll=0.0):
    """Ellipsoids of the body: (centre, axes as rows, radii, is it a fin)."""
    L, prof = BODY[kind]
    h = path.head(t)
    out = []
    ds, rs = zip(*prof)

    def frame(d):
        # the back bends only part of what the arc does: a body, not a rope
        a, b = path.at(h)[0], path.at(h - L)[0]
        c, f = path.at(h - d * L)
        ax = (a - b) / np.linalg.norm(a - b)
        mid = (a + b) / 2 + ax * L * (0.5 - d)
        c = mid + (c - mid) * BEND
        f = ax + (f - ax) * BEND
        f /= np.linalg.norm(f)
        side = np.cross(np.array([0, 0, 1.0]), f)
        side /= max(1e-9, np.linalg.norm(side))
        up = np.cross(f, side)
        ca, sa = math.cos(roll), math.sin(roll)
        return c, f, side * ca + up * sa, up * ca - side * sa

    for d in np.linspace(0.01, 1, 26):
        c, f, s, u = frame(d)
        w = float(np.interp(d, ds, rs))
        out.append((c, np.stack([f, s, u]), np.array([max(w, L * 0.034) * 1.0, w * 1.04, w * 0.96]), 0))
    k = L / 1.72 * (1.15 if kind == "whale" else 1)
    c, f, s, u = frame(0.99)
    beat = 0.35 * math.sin(t * 6)
    for q in (-1, 1):  # the tail
        a = q * s * 0.88 - f * 0.45 + u * beat * 0.4
        a /= np.linalg.norm(a)
        b = np.cross(u, a)
        b /= np.linalg.norm(b)
        out.append((c + a * 0.17 * k, np.stack([b, a, np.cross(b, a)]), np.array([0.085, 0.21, 0.036]) * k, 1))
    c, f, s, u = frame(0.30)
    for q in (-1, 1):  # the flippers
        a = q * s * 0.80 - f * 0.45 - u * 0.42
        a /= np.linalg.norm(a)
        b = np.cross(u, a)
        b /= np.linalg.norm(b)
        g = 1.0 if kind == "whale" else 0.62
        out.append(
            (
                c + (q * s * 0.19 - u * 0.07 + a * 0.20 * g) * k,
                np.stack([b, a, np.cross(b, a)]),
                np.array([0.075, 0.24 * g, 0.034]) * k,
                1,
            )
        )
    c, f, s, u = frame(0.62 if kind == "whale" else 0.46)
    out.append(
        (
            c + u * (0.17 if kind == "whale" else 0.20) * k - f * 0.02,
            np.stack([(f - u * 0.6) / 1.166, s, (u + f * 0.6) / 1.166]),
            np.array([0.075, 0.03, 0.10 if kind == "dolphin" else 0.07]) * k,
            1,
        )
    )
    return out, frame(0.17)


def cut(parts):
    """Where the thread of each bead goes through an animal: top, bottom, and how much each of them looks up (1) or down."""
    top, bot = np.full(N, -9.0), np.full(N, 9.0)
    nt, nb = np.zeros(N), np.zeros(N)
    P = np.stack([X, Y, np.zeros(N)], 1)
    for c, A, rad, _fin in parts:
        M = A / rad[:, None]
        o, e = (P - c) @ M.T, M[:, 2]
        a, b, cc = e @ e, o @ e, (o * o).sum(1) - 1
        disc = b * b - a * cc
        ok = disc > 0
        if not ok.any():
            continue
        sq = np.sqrt(np.maximum(disc, 0))
        for sg, best, nn in ((1, top, nt), (-1, bot, nb)):
            z = (-b + sg * sq) / a
            n = (o + z[:, None] * e) / rad  # outward normal in the animal's own axes: the third is its back
            n = n[:, 2] / np.maximum(1e-9, np.linalg.norm(n, axis=1))
            hit = ok & ((z > best) if sg > 0 else (z < best))
            best[hit], nn[hit] = z[hit], n[hit]
    return top, bot, nt, nb


def actors(t):
    out = []
    for t0, x, y, d in JUMPS:
        if t0 - 0.2 < t < t0 + DFLY + 1.0:
            out.append(("dolphin", Path(x, y, d, DSPAN, 0.86, t0, DFLY), 0.0))
    if BREACH - 0.3 < t < SPLASH + 1.6:
        out.append(("whale", WHALE, 0.55 * float(ss(t, BREACH + 0.3, BREACH + 1.9))))
    return out


WHALE = Path(-0.95, 0.0, 1, 2.0, 1.42, BREACH, FLY)

AMBER = np.array([[0.55, 0.13, 0.02], [1.0, 0.36, 0.06], [1.0, 0.72, 0.30]])
BLUE = np.array([[0.010, 0.035, 0.42], [0.015, 0.22, 1.0], [0.25, 0.85, 1.0]])


def paint(pal, h):
    u = np.clip(0.5 + h / 0.30, 0, 1)[:, None] * 2
    return np.where(u < 1, pal[0] + (pal[1] - pal[0]) * u, pal[1] + (pal[2] - pal[1]) * (u - 1))


def moment(t):
    """Heights and colours of all the beads at time t, before the threads soften the movement."""
    h = surface(X, Y, t)
    sea = SEA + h
    z = sea - 0.0006 * np.arange(LAY)[:, None]
    d = np.hypot(X - BALL[0], Y - BALL[1])
    c = 0.95
    blue = ss(c * (t - DROP) - d, -0.02, 0.16)
    d2 = np.hypot(X - SPL[0], Y - SPL[1])
    back = ss(1.0 * (t - SPLASH - 0.75) - d2, -0.05, 0.30)
    blue = blue * (1 - back)
    col = paint(AMBER, h) * (1 - blue)[:, None] + paint(BLUE, h) * blue[:, None]
    lum = 0.30 + 2.2 * np.maximum(0, h)
    edge = np.exp(-(((c * (t - DROP) - d) / 0.09) ** 2)) * (t > DROP) + 0.8 * np.exp(
        -(((1.0 * (t - SPLASH - 0.75) - d2) / 0.12) ** 2)
    ) * (t > SPLASH + 0.75)
    lum = lum + 1.1 * edge  # the line where the colour changes shines
    dark = 1 - 0.62 * ss(t, HUSH - 0.3, HUSH + 0.8) * (1 - ss(t, SPLASH, SPLASH + 0.3))  # the sea holds its breath
    lum = lum * dark
    s = (t - HUSH - 0.15) / (BREACH - HUSH - 0.15)
    if 0 < s < 1.1:
        px, py = shadow(s)
        lum = lum + 1.0 * math.sin(math.pi * min(1, s)) * np.exp(-((X - px) ** 2 + (Y - py) ** 2) / 0.07)
    col = col * lum[:, None]
    col = np.repeat(col[None], LAY, 0)
    for kind, path, roll in actors(t):
        parts, eye = animal(kind, path, t, roll)
        top, bot, nt, nb = cut(parts)
        out = top > sea + 0.012
        low = np.maximum(bot, sea + 0.004)
        for k in range(LAY - 1):
            v = (k + 0.25 * (RND[0, k] - 0.5) * (0 < k < LAY - 2)) / (LAY - 2)
            m = out & (top > z[k])
            z[k] = np.where(m, top + (low - top) * v, z[k])
            u = ss((nt + (nb - nt) * v), -0.30, 0.02)[:, None]
            if kind == "dolphin":
                skin = np.array([0.02, 0.50, 0.95]) * 0.55 * u + np.array([1.0, 0.80, 0.55]) * 0.60 * (1 - u)
            else:
                skin = np.array([0.012, 0.13, 0.95]) * 0.85 * u + np.array([1.0, 0.72, 0.42]) * 0.75 * (1 - u)
            col[k] = np.where(m[:, None], skin, col[k])
        if kind == "whale":  # two big golden eyes
            c, f, sd, up = eye
            for q in (-1, 1):
                e = c + q * sd * 0.262 - up * 0.03
                dd = np.sqrt((X - e[0]) ** 2 + (Y - e[1]) ** 2 + (z - e[2]) ** 2)
                col[(dd < 0.036) & out] = (0.01, 0.01, 0.03)
                col[(dd >= 0.036) & (dd < 0.062) & out] = (2.6, 2.2, 1.4)
    up = crown(t)
    f = np.clip(up / 0.25, 0, 1)[..., None]
    z = z + up
    col = col * (1 - f) + np.array([0.22, 0.62, 1.0]) * (0.25 + 0.9 * RND[2] ** 3)[..., None] * f
    return z.ravel(), col.reshape(-1, 3)


SUB = 2


def bake(frames):
    """{frame: (z now, z a frame later, colour)}; the movement is softened over about 0.1 s, as if the threads had weight."""
    out, memo = {}, {}

    def raw(k):
        if k not in memo:
            memo[k] = moment((k / SUB) / FPS)
        return memo[k]

    w = np.exp(-((np.arange(-4, 5) / 1.5) ** 2))
    w /= w.sum()

    def soft(k):
        z, c = 0.0, 0.0
        for i, g in enumerate(w):
            a, b = raw(max(0, k + i - 4))
            z, c = z + g * a, c + g * b
        return z, c

    for f in sorted(frames):
        k = (f - 1) * SUB
        z, c = soft(k)
        z2 = soft(k + SUB)[0]
        c = c / (1 + (np.abs(z2 - z) / 0.13) ** 2)[:, None]  # a bead that is only falling back does not shine
        out[f] = (z, z2, c)
        for old in [j for j in memo if j < k - 6]:
            del memo[old]
    return out


G = 6.2
_v = math.sqrt(2 * 5.0 * (TOP - SEA - 0.1))
TOSS = BREACH + 0.06


def ball(t):
    """Height of the golden ball: it falls, floats, and the whale throws it back to the top."""
    x, y = np.array([BALL[0]]), np.array([BALL[1]])
    if t < DROP:
        return TOP - (TOP - SEA) * (t / DROP) ** 2
    s = t - DROP
    if t < TOSS:
        return SEA + 0.045 + float(surface(x, y, t)[0]) - 0.40 * math.exp(-2.6 * s) * math.sin(min(9, s * 7.5))
    u = t - TOSS
    T = _v / 5.0
    a = SEA + 0.05 + float(surface(x, y, TOSS)[0])
    if u < T:
        return a + (TOP - a) * (1 - (1 - u / T) ** 2)
    return TOP + 0.012 * math.sin((u - T) * 2.5) * (1 - float(ss(t, END - 1.2, END)))
