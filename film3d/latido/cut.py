"""Cuts the puzzle (needs shapely; run once, by hand): python film3d/latido/cut.py -> pieces.json and heart.png.

One piece is 1 x 1. Every knob points away from the middle, so the middle piece has four knobs, and the whole puzzle is
cut to that same shape, N times bigger: it fits exactly where its own middle piece goes, for ever."""

import json
import math
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import MultiPolygon, Polygon
from shapely.ops import unary_union

N = 7  # pieces on a side
T = 0.108  # size of the knobs
ROUND = 0.052  # the corners of a piece are this round
SPAN = 11.2  # units covered by heart.png
HERE = Path(__file__).parent


def bez(a, b, c, d, n):
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    a, b, c, d = map(np.array, (a, b, c, d))
    return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t**3 * d


EDGE = np.concatenate(  # from (0, 0) to (1, 0), the knob towards +y
    [
        bez((0, 0), (0.22, 0.0), (0.5, -T), (0.5 - T, T), 60),
        bez((0.5 - T, T), (0.5 - 2 * T, 3 * T), (0.5 + 2 * T, 3 * T), (0.5 + T, T), 90),
        bez((0.5 + T, T), (0.5, -T), (0.78, 0.0), (1, 0), 60),
        [[1.0, 0.0]],
    ]
)


def edge(a, b, side):
    """The cut from a to b with its knob on the left (side 1) or on the right (-1)."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    n = np.array((-d[1], d[0])) * side
    return a + EDGE[:, :1] * d + EDGE[:, 1:] * n


def piece(i, j):
    """Going round the cell against the clock: outside is on the right."""
    x0, x1, y0, y1 = i - 0.5, i + 0.5, j - 0.5, j + 0.5

    def out(v, s):  # the knob goes out where out means away from the middle
        return -1 if v * s > 0 else 1

    return Polygon(
        np.concatenate(
            [
                edge((x0, y0), (x1, y0), out(y0, -1))[:-1],
                edge((x1, y0), (x1, y1), out(x1, 1))[:-1],
                edge((x1, y1), (x0, y1), out(y1, 1))[:-1],
                edge((x0, y1), (x0, y0), out(x0, -1))[:-1],
            ]
        )
    )


def parts(g):
    return [p for p in (g.geoms if isinstance(g, MultiPolygon) else [g]) if isinstance(p, Polygon) and p.area > 1e-4]


def cut():
    whole = Polygon(np.array(piece(0, 0).exterior.coords) * N)
    got = {}
    for i in range(-6, 7):
        for j in range(-6, 7):
            if (i, j) != (0, 0):
                for k, p in enumerate(parts(piece(i, j).intersection(whole))):
                    got[(i, j, k)] = p
    while True:  # crumbs join the neighbour they touch most
        small = sorted((p.area, k) for k, p in got.items() if p.area < 0.42)
        if not small:
            break
        k = small[0][1]
        p = got.pop(k).buffer(1e-4)
        best = max(got, key=lambda q: (round(p.intersection(got[q]).area * 1e4, 4), q))
        got[best] = unary_union([got[best].buffer(1e-5), p]).buffer(-1e-5)
    return whole, piece(0, 0), got


def soften(p):
    """Round corners, inside and out, and evenly spaced points."""
    r = ROUND
    q = p.buffer(-r, quad_segs=12).buffer(2 * r, quad_segs=12).buffer(-r, quad_segs=12)
    q = max(parts(q), key=lambda g: g.area).exterior
    n = round(q.length / 0.021)
    return [[round(c.x, 5), round(c.y, 5)] for c in (q.interpolate(i / n, normalized=True) for i in range(n))]


def heart():
    """The outline of the heart as it is seen from above, tall because the camera looks at it from the side."""
    half = [
        bez((0, 1.42), (0.30, 2.30), (0.85, 2.88), (1.50, 2.88), 200),
        bez((1.50, 2.88), (2.28, 2.88), (2.82, 2.20), (2.82, 1.30), 200),
        bez((2.82, 1.30), (2.82, -0.35), (1.15, -2.10), (0, -3.42), 300),
    ]
    r = np.concatenate(half)
    p = Polygon(np.concatenate([r, (r * (-1, 1))[::-1]])).buffer(0)
    return p.buffer(-0.14).buffer(0.28).buffer(-0.14)


def field(px=1024):
    """How far every point is from the edge of the heart: 0.5 on it, more inside; +-1 unit is 0..1. 16 bits."""
    from PIL import Image

    h = heart()
    a = (np.arange(px) + 0.5) / px * SPAN - SPAN / 2
    x, y = np.meshgrid(a, -a)
    p = shapely.points(x.ravel(), y.ravel())
    shapely.prepare(h)
    d = shapely.distance(h.exterior, p) * np.where(shapely.contains(h, p), 1, -1)
    v = np.clip(d / 2 + 0.5, 0, 1).reshape(px, px)
    Image.fromarray((v * 65535).round().astype("u2")).save(HERE / "heart.png", optimize=True)


if __name__ == "__main__":
    whole, mid, got = cut()
    out = []
    for k, p in got.items():
        q = soften(p)
        c = Polygon(q).centroid
        out.append({"id": list(k)[:2], "c": [round(c.x, 5), round(c.y, 5)], "p": q})
    (HERE / "pieces.json").write_text(json.dumps({"n": N, "span": SPAN, "mid": soften(mid), "pieces": out}, separators=(",", ":")))
    field()
    print("pieces", len(out), "points", sum(len(o["p"]) for o in out), "same shape", math.isclose(whole.area, N * N * mid.area, rel_tol=1e-6))
