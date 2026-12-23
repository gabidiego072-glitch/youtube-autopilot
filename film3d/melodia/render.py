"""The golden ball that plays Jingle Bells down the tree. blender -b --python film3d/melodia/render.py -- OUT ..."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402
from film3d.melodia import score as N  # noqa: E402
from film3d.melodia import world as W  # noqa: E402

V, ss = K.V, K.ss
G = 7.2  # m/s2: a little lighter than here, so every arc can be enjoyed
ST.reset()
r = W.build()
cam = ST.camera(exposure=0.30, bloom=0.42, blur=0.4)
B = K.Bake()
REST = W.TOP + V((0, 0, 0.150 + 0.004 + W.BALL))


def hop(a, b, t0, t1, t, g=G):
    """The parabola from a (at t0) to b (at t1)."""
    T, x = t1 - t0, t - t0
    p = K.mix(a, b, x / T)
    return p + V((0, 0, 0.5 * g * x * (T - x)))


def track(notes, dr, dz, rad, start, t_in, end):
    """Contact points of one ball: it enters from `start` at t_in, strikes every note, and leaves to `end`."""
    pts = [(t_in, start)]
    for t, *_ in notes:
        pts.append((t, V(N.helix(t, dr, dz)[0]) + V((0, 0, rad))))
    return pts + end


pad = V(N.helix(N.JUMP)[0]) + V((0, 0, W.BALL))
gold = track(
    N.MELODY,
    0,
    0,
    W.BALL,
    REST + V((0.05, -0.05, 0.0)),
    0.0,
    [(N.JUMP, pad), (N.STAR, REST), (N.END + 1, REST + V((0, 0, 1e-4)))],
)
rs, rb = W.BALL * 0.85, W.BALL * 1.25
s0, b0 = V(N.helix(N.SECOND[0][0] - 0.9, 0.24, 1.0)[0]), V(N.helix(N.BASS[0][0] - 0.9, 0.5, 1.2)[0])
se, be = N.SECOND[-1][0], N.BASS[-1][0]
silver = track(
    N.SECOND,
    0.24,
    -0.05,
    rs,
    s0,
    N.SECOND[0][0] - 0.8,
    [
        (se + 0.75, V(N.helix(se + 0.75, 0.45)[0]) * 1 - V((0, 0, 0.33))),
        (se + 1.2, V(N.helix(se + 1.1, 0.7)[0]) - V((0, 0, 0.34))),
    ],
)
red = track(
    N.BASS,
    0.50,
    -0.12,
    rb,
    b0,
    N.BASS[0][0] - 0.8,
    [
        (be + 0.8, V(N.helix(be + 0.8, 0.70)[0]) - V((0, 0, 0.32))),
        (be + 1.3, V(N.helix(be + 1.2, 0.95)[0]) - V((0, 0, 0.33))),
    ],
)


def at(pts, t):
    if t <= pts[0][0]:
        return V(pts[0][1])
    for (ta, a), (tb, b) in zip(pts, pts[1:]):
        if t < tb:
            return hop(
                a, b, ta, tb, t, 0.0 if ta >= N.STAR and pts is gold else 3.3 if ta == N.JUMP and pts is gold else G
            )
    return V(pts[-1][1])


FR, T = N.FRAMES, lambda f: (f - 1) / N.FPS
for f in range(1, FR + 1):
    t = T(f)
    for ob, pts in zip(r["ball"], (gold, silver, red)):
        p = at(pts, t)
        if t < pts[0][0] - 0.01:
            p = V((0, 0, -9))
        B.put(ob, "location", f, p)
        # it rolls forward as it flies, and flattens a hair when it strikes
        near = min((abs(t - q[0]) for q in pts[1:]), default=9)
        s = ob.scale[2]
        B.put(
            ob,
            "scale",
            f,
            (
                s * (1 + 0.10 * max(0, 1 - near * 24)),
                s * (1 + 0.10 * max(0, 1 - near * 24)),
                s * (1 - 0.16 * max(0, 1 - near * 24)),
            ),
        )
    gp = at(gold, t)
    na = math.atan2(gp.y, gp.x)
    B.put(r["ballL"], "location", f, gp + V((math.cos(na) * 0.12, math.sin(na) * 0.12, 0.13)))
    # the camera goes round with the ball, a little ahead of it, and climbs with it to the star
    tc = K.clamp(t, N.T0, N.JUMP)
    g = V((0, 0, 0))
    for k in range(-6, 7):  # a smoothed path: it glides while the ball bounces
        g += V(N.helix(K.clamp(tc + k * 0.09, N.T0 - 0.4, N.JUMP + 0.2))[0]) / 13
    _, a = N.helix(tc)
    a += 0.16
    R = math.hypot(g.x, g.y)
    two = ss(t, N.HALF - 1.6, N.HALF + 0.6)
    dist = 0.74 + 0.46 * two - 0.10 * ss(t, 0, 1.2) * (1 - two)
    loc = V((math.cos(a), math.sin(a), 0)) * (R + dist) + V((0, 0, g.z + 0.30 + 0.10 * two))
    tgt = g + V((math.cos(a), math.sin(a), 0)) * (0.10 * two) + V((0, 0, 0.10 + 0.02 * two))
    foc = at(gold, t)
    # opening: right at the star, then down with the first fall
    o = 1 - ss(t, 0.05, 0.95)
    if o > 0:
        loc = K.mix(loc, V((math.cos(a), math.sin(a), 0)) * 1.02 + V((0, 0, 3.02)), o)
        tgt = K.mix(tgt, W.TOP + V((0, 0, -0.20)), o)
    # the jump: it follows the ball up, then backs away to show the whole tree
    u = ss(t, N.JUMP - 0.12, N.JUMP + 0.40)
    if u > 0:
        a2 = a + 0.25 * ss(t, N.JUMP, N.END)
        w = ss(t, N.STAR - 0.15, N.STAR + 1.5)
        d2 = V((math.cos(a2), math.sin(a2), 0))
        up = d2 * (1.75 + 0.62 * w) + V((0, 0, K.mix(K.mix(loc.z, 2.30, u), 1.62, w)))
        loc = K.mix(loc, up, ss(t, N.JUMP - 0.05, N.JUMP + 0.8))
        tgt = K.mix(K.mix(tgt, V((foc.x * 0.75, foc.y * 0.75, min(2.45, foc.z))), u), V((0, 0, 1.40)), w)
        foc = K.mix(foc, V((0, 0, 1.6)) + d2 * 0.4, w)
    ln = K.mix(30, 25, ss(t, N.STAR - 0.15, N.STAR + 1.5))
    ST.aim(B, cam, f, loc, tgt, ln, 1.6 + 2.0 * ss(t, N.STAR, N.STAR + 1.2), foc, 0.004)
    ca = math.atan2(loc.y, loc.x)
    for nm, da, rad, h, tz in (("key", 0.75, 2.3, 1.5, 0.0), ("rim", 2.5, 2.4, 1.3, 0.0)):
        p = V((math.cos(ca + da) * rad, math.sin(ca + da) * rad, min(3.2, tgt.z + h)))
        B.put(r[nm], "location", f, p)
        B.put(r[nm], "rotation_quaternion", f, (V((g.x * 0.6, g.y * 0.6, tgt.z)) - p).to_track_quat("-Z", "Y"))
    fin = ss(t, N.STAR, N.STAR + 0.25)
    B.put(r["key"].data, "energy", f, 55 + 25 * fin + 60 * (1 - ss(t, 0.2, 1.6)))
    B.put(r["rim"].data, "energy", f, 60)
    B.put(r["fire"].data, "energy", f, 55 * (1 + 0.18 * K.wob(t, 3, 2.4)))
    for li, tl in r["glow"]:
        B.put(li.data, "energy", f, 1.7 * ss(t, tl, tl + 0.5) + 2.2 * fin)
    B.put(r["starL"].data, "energy", f, (34 * math.exp(-max(0, t - N.STAR) * 1.6) + 20) * fin)
    sv = 0.10 + fin * (0.45 + 1.8 * math.exp(-max(0, t - N.STAR) * 3))
    B.put(r["starm"], "color", f, (sv, sv, sv, 1))
    B.put(r["star"], "rotation_euler", f, (0, 0, ca + math.pi / 2 + 0.25 * math.sin(t * 0.8)))
    B.put(
        r["star"],
        "scale",
        f,
        (1 + 0.22 * math.exp(-max(0, t - N.STAR) * 4) * math.sin(max(0, t - N.STAR) * 22) * fin,) * 3,
    )
    # the drum sinks and shoots back
    q = t - N.JUMP
    dip = -0.085 * math.exp(-((q / 0.055) ** 2)) if q < 0 else -0.085 * math.exp(-q * 6) * math.cos(q * 26)
    B.put(r["drum"], "location", f, (0, 0, r["padH"] + dip))
    B.put(r["coil"], "scale", f, (1, 1, r["coilk"] * (r["padH"] - 0.05 + dip) / (r["padH"] - 0.05)))
    dv = 1.6 * math.exp(-max(0, q) * 3) * (q >= 0)
    B.put(r["drum"], "color", f, (dv, dv, dv, 1))
    for i, (o, v) in enumerate(r["sparks"]):
        x = t - N.STAR
        if x < 0:
            B.put(o, "location", f, (0, 0, -9))
        else:
            k = (1 - math.exp(-2.2 * x)) / 2.2
            B.put(
                o,
                "location",
                f,
                W.TOP + v * k * 1.2 + V((0.02 * math.sin(x * 5 + i), 0.02 * math.cos(x * 4 + i), -0.22 * x * x)),
            )
            B.put(
                o,
                "scale",
                f,
                (
                    max(0.0001, 1 - x / 2.6) * o.dimensions.x / 2
                    if False
                    else max(0.02, 1 - x / 2.6) * (0.0035 + 0.0055 * ((i * 7) % 10) / 10),
                )
                * 3,
            )
# a bar flashes and sinks when it is struck, and stays softly lit: the song leaves a trail of light
for e, b, t, _m in r["bars"]:
    f = t * N.FPS + 1
    z = e.location.z
    for df, v in ((-900, 0.07), (-0.6, 0.07), (0.4, 1.9), (5, 0.7), (14, 0.22), (2000, 0.22)):
        B.put(b, "color", f + df, (v, v, v, 1))
    for df, dz in ((-900, 0), (-0.8, 0), (0.6, -0.011), (3.0, 0.004), (5.5, -0.002), (8, 0)):
        B.put(e, "location", f + df, (e.location.x, e.location.y, z + dz))
for i, (o, z, a) in enumerate(r["bulbs"]):
    # it comes on when the ball goes by at this height, near this side
    u = K.clamp((N.Z0 + 0.12 - z) / (N.Z0 - N.Z1))
    best = N.T0 + u * (N.JUMP - N.T0)
    c = min((best + d / 10 for d in range(-28, 29)), key=lambda q: 1 - math.cos(N.helix(q)[1] - a))
    f = K.clamp(c, N.T0, N.JUMP) * N.FPS + 1
    fe = N.STAR * N.FPS + 1 + (2.4 - z) * 9
    for ff, v in (
        (-900, 0.10),
        (f, 0.10),
        (f + 3, 1.5),
        (f + 9, 0.55),
        (fe, 0.55),
        (fe + 3, 2.4),
        (fe + 16, 1.15),
        (3000, 1.15),
    ):
        B.put(o, "color", ff, (v, v, v, 1))
B.write()
print("ready frames", FR, flush=True)
ST.render(FR, fps=N.FPS)
