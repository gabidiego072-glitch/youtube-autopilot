"""Cutting and sewing: flat outlines become felt with thickness, rounded edges and stitches, all in one mesh per picture
(numpy arrays; Blender only triangulates)."""

from __future__ import annotations

import math

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from film3d.cremallera import score as N
from film3d.lib import kit as K

GAP = N.TAPE + 0.03
FELT, SATIN, METAL, GLOW, BASE = 0, 1, 2, 3, 4


def lin(c):
    return np.array(K.lin(c) if isinstance(c, str) else c, float)


def turn_(p, a):
    c, s = math.cos(a), math.sin(a)
    return np.asarray(p, float) @ np.array([[c, s], [-s, c]])


# ------------------------------------------------------------------ outlines (counter clockwise, (x, z))
def disc(r, rz=None, n=None):
    rz = rz or r
    n = n or max(14, int(18 + 22 * max(r, rz)))
    a = np.arange(n) * 2 * math.pi / n
    return np.stack([r * np.cos(a), rz * np.sin(a)], 1)


def box(w, h, c=0.06):
    """A rectangle standing on z = 0, with soft corners."""
    w /= 2
    q = []
    for (x, z), a0 in (((w - c, c), -90), ((w - c, h - c), 0), ((-w + c, h - c), 90), ((-w + c, c), 180)):
        for i in range(4):
            a = math.radians(a0 + 30 * i)
            q.append((x + c * math.cos(a), z + c * math.sin(a)))
    return np.array(q)


def poly(pts, c=0.07):
    """Straight sides, soft corners."""
    p = np.asarray(pts, float)
    q = []
    for i in range(len(p)):
        a, b, d = p[i - 1], p[i], p[(i + 1) % len(p)]
        u, v = a - b, d - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        e = min(c, 0.45 * lu, 0.45 * lv)
        s, t = b + u / lu * e, b + v / lv * e
        for w in (0, 0.33, 0.67, 1):
            q.append((1 - w) ** 2 * s + 2 * w * (1 - w) * b + w * w * t)
    return np.array(q)


def soft(pts, k=8):
    """A smooth closed curve through the points."""
    p = np.asarray(pts, float)
    n = len(p)
    q = []
    for i in range(n):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]
        for j in range(k):
            t = j / k
            q.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return np.array(q)


def union(circles, flat=None, n=160):
    """The outline of a heap of circles round the first one's centre."""
    c = np.asarray(circles, float)
    o = c[0, :2]
    a = np.arange(n) * 2 * math.pi / n
    dr = np.stack([np.cos(a), np.sin(a)], 1)
    best = np.zeros(n)
    for x, z, r in c:
        m = np.array([x, z]) - o
        b = dr @ m
        q = b * b - (m @ m - r * r)
        best = np.maximum(best, np.where(q > 0, b + np.sqrt(np.maximum(q, 0)), 0))
    p = o + dr * best[:, None]
    if flat is not None:
        p[:, 1] = np.maximum(p[:, 1], flat)
    return p


def star(r, k=5, q=0.45, a0=90):
    a = np.radians(a0 + np.arange(2 * k) * 180 / k)
    rr = np.where(np.arange(2 * k) % 2 == 0, r, r * q)
    return poly(np.stack([rr * np.cos(a), rr * np.sin(a)], 1), 0.10 * r + 0.02)


def leaf(l, w):
    s = np.linspace(0, 1, 14)
    b = w * np.sin(np.pi * s**0.85) ** 0.9
    return np.concatenate([np.stack([b, l * s], 1), np.stack([-b[::-1], l * s[::-1]], 1)[1:-1]])


def ground(f, low=-12.4, half=7.2, n=90):
    """Everything below the line f(x)."""
    x = np.linspace(half, -half, n)
    return np.concatenate([[[-half, low], [half, low]], np.stack([x, [f(q) for q in x]], 1)])


def even(p, step):
    """Points at most `step` apart."""
    q = []
    for a, b in zip(p, np.roll(p, -1, 0), strict=True):
        n = max(1, int(math.ceil(np.linalg.norm(b - a) / step)))
        q += [a + (b - a) * i / n for i in range(n)]
    q = np.array(q)
    keep = np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 1e-3
    return q[keep]


def halfplane(p, side, gap):
    """What is on one side of the zip (p in distances to it)."""
    q = []
    for a, b in zip(p, np.roll(p, -1, 0), strict=True):
        ia, ib = side * a[0] >= gap, side * b[0] >= gap
        if ia:
            q.append(a)
        if ia != ib:
            t = (side * gap - a[0]) / (b[0] - a[0])
            q.append(a + (b - a) * t)
    return np.array(q)


def inside(p, q):
    """Which of the points q are inside the outline p."""
    x, y = q[:, 0:1], q[:, 1:2]
    a, b = p, np.roll(p, -1, 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1]) + a[:, 0])
    return c.sum(1) % 2 == 1


def far(p, q):
    """Distance from the points q to the outline p."""
    a, b = p, np.roll(p, -1, 0)
    ab = b - a
    t = np.clip(((q[:, None] - a) * ab).sum(2) / np.maximum((ab * ab).sum(1), 1e-9), 0, 1)
    return np.sqrt((((a + ab * t[:, :, None]) - q[:, None]) ** 2).sum(2)).min(1)


def ico(sub):
    p = (1 + 5**0.5) / 2
    v = [(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    v = [np.array(q) / math.sqrt(1 + p * p) for q in v]
    for _ in range(sub):
        mid, g = {}, []

        def m(a, b, v=v, mid=mid):
            k = (min(a, b), max(a, b))
            if k not in mid:
                q = v[a] + v[b]
                v.append(q / np.linalg.norm(q))
                mid[k] = len(v) - 1
            return mid[k]

        for a, b, c in f:
            x, y, z = m(a, b), m(b, c), m(c, a)
            g += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        f = g
    return np.array(v), f


ICO = {i: ico(i) for i in range(4)}


class Picture:
    """One picture of cloth. Points are (x, z, h). Each point belongs to a group (which moves), and may pop up at a time."""

    def __init__(self, k):
        self.k = k
        self.P, self.F, self.M, self.C, self.G, self.O, self.A, self.W = [], [], [], [], [], [], [], []
        self.n = 0
        self.lift = 0.0  # added to the height of what comes next
        self.groups = [None]  # functions of the time: (dx, dz, angle, sx, sz, dh)
        self.pivot = [(0.0, 0.0)]
        self.wave = []  # (first, last, function(x, z, u) -> dz)
        self.rng = np.random.default_rng(40 + k)

    def group(self, pivot, fn):
        self.groups.append(fn)
        self.pivot.append(tuple(pivot))
        return len(self.groups) - 1

    def add(self, v, f, mat, col, g=0, centre=None, at=-99.0, spin=1.0):
        v = np.asarray(v, float) + [0, 0, self.lift]
        self.P.append(v)
        self.F += [tuple(i + self.n for i in q) for q in f]
        self.M += [mat] * len(f)
        col = np.asarray(col, float)
        self.C.append(np.broadcast_to(col, (len(v), 3)).copy())
        self.G.append(np.full(len(v), g))
        self.O.append(np.broadcast_to(np.asarray(centre if centre is not None else v.mean(0), float), (len(v), 3)).copy())
        self.A.append(np.full(len(v), at))
        self.n += len(v)
        return self.n - len(v), self.n

    # -------------------------------------------------------------- pieces
    def piece(self, p, at=(0, 0), h=0.0, th=0.09, col="#ffffff", puff=0.03, g=0, stitch=None, step=0.16, mat=FELT, cut=None, pop=-99.0, centre=None, rot=0.0, vary=0.05, sl=0.17, sg=0.12, sr=0.026, si=0.10):
        """A piece of felt. at: where its origin goes; stitch: colour of the thread; pop: when it appears."""
        q = turn_(p, rot) + np.array(at, float)
        cut = (g == 0) if cut is None else cut
        col = lin(col) * (1 + self.rng.uniform(-vary, vary))
        q = even(q, step)
        c = np.array([*(centre if centre is not None else q.mean(0)), h])
        if not cut:
            self._slab(q, h, th, col, puff, g, stitch, step, mat, pop, c, sl, sg, sr, si)
            return
        d = q.copy()
        d[:, 0] -= N.line(self.k, q[:, 1])
        for side in (-1, 1):
            e = halfplane(d, side, GAP)
            if len(e) < 3:
                continue
            e = even(e, step)
            if len(e) < 5 or np.ptp(e[:, 0]) < 0.05:
                continue
            e[:, 0] += N.line(self.k, e[:, 1])
            self._slab(e, h, th, col, puff, g, stitch, step, mat, pop, c, sl, sg, sr, si)

    def _slab(self, q, h, th, col, puff, g, stitch, step, mat, pop, c, sl, sg, sr, si):
        if (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum() < 0:
            q = q[::-1]
        m = len(q)
        e = np.roll(q, -1, 0) - np.roll(q, 1, 0)
        nr = np.stack([e[:, 1], -e[:, 0]], 1)
        nr /= np.maximum(np.linalg.norm(nr, axis=1), 1e-6)[:, None]
        r = min(0.05, 0.6 * th)
        q1, q2 = q - nr * r * 0.35, q - nr * r * 1.1
        lo, hi = q.min(0), q.max(0)
        gx = np.arange(lo[0] + step / 2, hi[0], step)
        gz = np.arange(lo[1] + step / 2, hi[1], step)
        grid = np.stack(np.meshgrid(gx, gz), -1).reshape(-1, 2)
        grid[:, 0] += 0.25 * step * (np.round(grid[:, 1] / step) % 2)
        if len(grid):
            grid = grid[inside(q2, grid)]
        if len(grid):
            grid = grid[far(q2, grid) > 0.45 * step]
        pts = np.concatenate([q2, grid]) if len(grid) else q2
        vs, _, fs, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in pts], [(i, (i + 1) % m) for i in range(m)], [tuple(range(m))], 1, 1e-5)
        vs = np.array([(v.x, v.y) for v in vs])
        back = np.full(len(pts), -1)
        for i, o in enumerate(ov):
            for j in o:
                back[j] = i
        ds = far(q2, vs)
        top = np.column_stack([vs, h + th + puff * (1 - np.exp(-ds / 0.28))])
        ring = [np.column_stack([q, np.full(m, h - 0.03)]), np.column_stack([q, np.full(m, h + th * 0.50)]), np.column_stack([q1, np.full(m, h + th * 0.86)])]
        nv = len(top)
        V = np.concatenate([top, *ring])
        F = [tuple(f) for f in fs]
        ix = [back[:m], *(np.arange(m) + nv + i * m for i in range(3))]
        for a, b in ((ix[0], ix[3]), (ix[3], ix[2]), (ix[2], ix[1])):
            for i in range(m):
                j = (i + 1) % m
                if min(a[i], a[j]) >= 0:
                    F.append((int(a[i]), int(b[i]), int(b[j]), int(a[j])))
        self.add(V, F, mat, col, g, c, pop)
        if stitch:
            self.sew(q - nr * (r + si), h + th + puff * (1 - math.exp(-si / 0.28)), stitch, g, pop, c, sl, sg, sr)

    def sew(self, q, h, col, g=0, pop=-99.0, centre=None, sl=0.17, sg=0.12, sr=0.026, closed=True, mat=SATIN, delay=None):
        """Stitches along a line. delay: seconds from the first one to the last one (they are sewn one by one)."""
        q = np.asarray(q, float)
        a = np.concatenate([q, q[:1]]) if closed else q
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))])
        n = max(1, round(s[-1] / (sl + sg)))
        for i in range(n):
            u = (i + 0.5) * s[-1] / n
            l = min(sl, sl * s[-1] / n / (sl + sg)) / 2
            p0, p1 = (np.array([np.interp(u + e, s, a[:, 0]), np.interp(u + e, s, a[:, 1])]) for e in (-l, l))
            hh = h(u / s[-1]) if callable(h) else h
            self.thread(p0, p1, hh, col, g, pop + (delay * i / n if delay else 0), None if delay else centre, sr, mat)

    def thread(self, a, b, h, col, g=0, pop=-99.0, centre=None, r=0.026, mat=SATIN):
        v, f = ICO[1] if r > 0.035 else ICO[0]
        d = np.asarray(b, float) - np.asarray(a, float)
        l = np.linalg.norm(d)
        e = d / max(l, 1e-6)
        w = v * np.array([l / 2 + r, r * 1.15, r])
        x = (np.asarray(a) + np.asarray(b)) / 2
        V = np.column_stack([x[0] + w[:, 0] * e[0] - w[:, 1] * e[1], x[1] + w[:, 0] * e[1] + w[:, 1] * e[0], h + w[:, 2]])
        self.add(V, f, mat, lin(col), g, np.array([*x, h]) if centre is None else centre, pop)

    def pompom(self, at, r, col, h=0.0, g=0, pop=-99.0, sub=3, squash=0.8):
        """A ball of wool."""
        v, f = ICO[sub]
        n = np.sin(v @ self.rng.normal(0, 9, 3) + 1) * np.sin(v @ self.rng.normal(0, 11, 3)) + 0.7 * np.sin(v @ self.rng.normal(0, 19, 3)) + 0.8 * self.rng.normal(0, 1, len(v)) * (sub > 2)
        w = v * (r * (1 + 0.045 * n))[:, None]
        c = np.array([at[0], at[1], h + r * squash * 0.92])
        shade = (1 + 0.10 * n)[:, None]
        self.add(np.column_stack([w[:, 0], w[:, 1], w[:, 2] * squash]) + c, f, FELT, np.clip(lin(col) * shade, 0, 1), g, c, pop)

    def button(self, at, r, col, h=0.0, g=0, pop=-99.0, holes=4, thread="#ffffff", mat=SATIN):
        """A button with its rim and its cross of thread."""
        prof = [(0.0, 0.06), (0.62, 0.06), (0.72, 0.10), (0.86, 0.12), (0.97, 0.09), (1.0, 0.04), (0.97, 0.0)]
        n = 26
        a = np.arange(n) * 2 * math.pi / n
        V = np.concatenate([np.stack([at[0] + r * q * np.cos(a), at[1] + r * q * np.sin(a), np.full(n, h + 1.6 * z * (0.5 + r))], 1) for q, z in prof])
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
        c = np.array([*at, h])
        self.add(V, F, mat, lin(col), g, c, pop)
        z = h + 1.6 * 0.06 * (0.5 + r)
        s = 0.22 * r
        for sx, sz in ((1, 1), (1, -1)):
            self.thread((at[0] - s * sx, at[1] - s * sz), (at[0] + s * sx, at[1] + s * sz), z + 0.01, thread, g, pop, c, 0.09 * r + 0.012)
        if holes:
            for sx in (-1, 1):
                for sz in (-1, 1):
                    v, f = ICO[1]
                    self.add(v * [0.10 * r, 0.10 * r, 0.02] + [at[0] + sx * s * 1.1, at[1] + sz * s * 1.1, z], f, SATIN, lin(col) * 0.25, g, c, pop)

    def sequin(self, at, r, col, h=0.0, g=0, pop=-99.0, mat=METAL, tilt=0.25):
        """A small shiny cup, slightly crooked."""
        n = 12
        a = np.arange(n) * 2 * math.pi / n + self.rng.uniform(0, 1)
        tx, tz = self.rng.uniform(-tilt, tilt, 2)
        P = [np.array([[0, 0, 0.0]])] + [np.stack([q * r * np.cos(a), q * r * np.sin(a), np.full(n, z * r)], 1) for q, z in ((0.55, 0.10), (1.0, 0.24), (1.0, 0.16))]
        V = np.concatenate(P)
        V[:, 2] += V[:, 0] * tx + V[:, 1] * tz + 0.06
        F = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [(1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + (i + 1) * n + (j + 1) % n, 1 + (i + 1) * n + j) for i in range(2) for j in range(n)]
        self.add(V + [at[0], at[1], h], F, mat, lin(col), g, np.array([*at, h]), pop)

    # -------------------------------------------------------------- all together
    def cloth(self, top, bottom, quilt=0.05, cell=1.15, tape="#333333"):
        """The big cloth, quilted in diamonds, with the strip of the zip."""
        d1 = np.concatenate([[0.004, 0.05, 0.12, 0.20, 0.30, 0.40, N.TAPE, N.TAPE + 0.02], np.arange(N.TAPE + 0.09, 9.2, 0.085)])
        z = np.arange(-13.6, 13.61, 0.085)
        self.grids = []
        t, b, tp = lin(top), lin(bottom), lin(tape)
        for side in (-1, 1):
            D, Z = np.meshgrid(d1 * side, z)
            X = D + N.line(self.k, Z)
            q = np.abs(np.sin(math.pi * (X + Z) / cell / 1.414) * np.sin(math.pi * (X - Z) / cell / 1.414)) ** 0.42
            on = np.abs(D) > N.TAPE + 0.01
            H = np.where(on, quilt * 2.2 * q - 0.13, 0.035 - 0.05 * (np.abs(D) > N.TAPE - 0.01))
            w = np.clip((Z + 9) / 18, 0, 1)[..., None]
            C = np.where(on[..., None], (b * (1 - w) + t * w) * (0.80 + 0.20 * q[..., None]), tp * (0.86 + 0.14 * np.sign(np.sin(Z * 2 * math.pi / 0.17 + np.abs(D) * 26)))[..., None])
            ny, nx = D.shape
            i = np.arange(nx * ny).reshape(ny, nx)
            f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
            if side < 0:
                f = f[:, ::-1]
            a, _ = self.add(np.stack([X, Z, H], -1).reshape(-1, 3), f.tolist(), BASE, (1, 1, 1))
            self.C[-1] = C.reshape(-1, 3)
            self.grids.append(a)

    def close(self):
        self.P, self.C, self.G, self.O, self.A = (np.concatenate(q) for q in (self.P, self.C, self.G, self.O, self.A))
        self.moving = np.nonzero(self.G > 0)[0]
        self.popping = np.nonzero(self.A > -50)[0]
        self.side = np.where(self.P[:, 0] - N.line(self.k, self.P[:, 1]) < 0, -1.0, 1.0)
        n = np.maximum(1, np.bincount(self.G, minlength=len(self.groups)))
        self.mid = np.stack([np.bincount(self.G, self.P[:, i], len(self.groups)) / n for i in (0, 1)], 1)

    def at(self, u):
        """Where every point is at the time u, in space."""
        P = self.P.copy()
        i = self.popping
        if len(i):
            s = N.pop((u - self.A[i]) / 0.42)[:, None]
            P[i] = self.O[i] + (P[i] - self.O[i]) * s
            P[i, 2] = np.where(s[:, 0] < 0.02, -0.2, P[i, 2])
        for a, b, fn in self.wave:
            P[a:b, 1] += fn(P[a:b, 0], P[a:b, 1], u)
        i = self.moving
        if len(i):
            q = np.array([(0, 0, 0, 1, 1, 0) if f is None else (tuple(f(u)) + (0, 0, 0, 1, 1, 0)[len(f(u)):]) for f in self.groups], float)
            g = self.G[i]
            pv = np.array(self.pivot)[g]
            m = q[g]
            x, z = (P[i, 0] - pv[:, 0]) * m[:, 3], (P[i, 1] - pv[:, 1]) * m[:, 4]
            c, s = np.cos(m[:, 2]), np.sin(m[:, 2])
            P[i, 0] = pv[:, 0] + m[:, 0] + x * c - z * s
            P[i, 1] = pv[:, 1] + m[:, 1] + x * s + z * c
            P[i, 2] += m[:, 5]
            # what moves is wholly on one side of the zip
            pv, w = np.array(self.pivot), self.mid - np.array(self.pivot)
            x = pv[:, 0] + q[:, 0] + w[:, 0] * q[:, 3] * np.cos(q[:, 2]) - w[:, 1] * q[:, 4] * np.sin(q[:, 2])
            z = pv[:, 1] + q[:, 1] + w[:, 0] * q[:, 3] * np.sin(q[:, 2]) + w[:, 1] * q[:, 4] * np.cos(q[:, 2])
            self.side[i] = np.where(x < N.line(self.k, z), -1.0, 1.0)[g]
        d = P[:, 0] - N.line(self.k, P[:, 1])
        return N.cloth(self.k, d, P[:, 1], P[:, 2], u, side=self.side)
