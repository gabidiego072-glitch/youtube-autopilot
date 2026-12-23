"""The book that builds worlds. blender -b --python film3d/libro/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402
from film3d.libro import book as B  # noqa: E402
from film3d.libro import dragon as G  # noqa: E402
from film3d.libro import folio as T  # noqa: E402
from film3d.libro import worlds as W  # noqa: E402

V, ss = K.V, K.ss
ST.reset()
cam = ST.camera(exposure=0.65, bloom=0.36, blur=0.4, bounces=6)
r = B.room()
bd, spine = B.boards()
W.build()
dr = G.build()
rng = random.Random(2)
dust = []
foil = [B.gold(), B.paper("p_red", "#e24a3a"), B.paper("p_cream", "#fff2dc")]
for i in range(90):  # scraps of gold that fly out when it shuts
    o = B.card("scrap", B.star(rng.uniform(0.008, 0.017), rng.choice((4, 5)), 0.45), foil[0 if i % 3 else rng.randrange(3)], None, 0, 0.0015)
    a = rng.uniform(-0.6, 0.6) + rng.choice((0, 0, -math.pi / 2, math.pi / 2))
    dust.append((o, a, rng.uniform(0.7, 2.3), rng.uniform(0.6, 1.9), rng.uniform(-0.8, 0.8), rng.uniform(5, 14)))
# (time, turn, distance, height of the eye, target, lens, f-stop)
CAM = [
    (0.0, 6, 2.05, 1.72, (0.43, 0.0, 0.02), 33, 1.0),
    (1.3, 2, 3.23, 1.45, (0.02, 0.0, 0.46), 33, 1.0),
    (3.8, -15, 2.58, 0.98, (0.0, 0.05, 0.52), 33, 1.0),
    (4.9, -4, 3.23, 1.42, (0.02, 0.0, 0.48), 33, 1.0),
    (8.0, 14, 2.58, 0.92, (0.0, 0.05, 0.5), 33, 1.0),
    (9.1, 5, 3.23, 1.4, (0.02, 0.0, 0.52), 33, 1.0),
    (10.7, -3, 3.02, 1.12, (0.0, 0.0, 0.62), 33, 1.0),
    (12.6, -13, 3.76, 1.45, (0.0, 0.0, 1.05), 32, 1.0),
    (15.2, 6, 4.03, 1.35, (0.0, 0.0, 1.22), 33, 1.0),
    (15.95, 4, 2.95, 1.42, (0.03, 0.0, 1.38), 34, 1.0),
    (18.4, -5, 3.76, 1.55, (0.0, 0.0, 0.95), 33, 1.0),
    (20.2, 1, 3.23, 1.75, (0.14, 0.0, 0.4), 33, 1.0),
    (T.END, 6, 2.05, 1.72, (0.43, 0.0, 0.02), 33, 1.0),
]
Bk = K.Bake()
for f in range(1, T.FRAMES + 1):
    t = (f - 1) / T.FPS
    g = [K.keys(t, [(k[0], V(k[4]) if i == 4 else float(k[i])) for k in CAM]) for i in range(1, 7)]
    a = math.radians(-90 + g[0])
    loc = V((g[3].x + g[1] * math.cos(a), g[1] * math.sin(a), g[2]))
    u = t - T.SLAM
    sh = V((0, 0, 0.016 * math.exp(-9 * u) * math.cos(60 * u))) if u > 0 else V((0, 0, 0))
    fc = V((g[3].x, -0.05, 0.3))
    lk = ss(t, 14.7, 15.4) * (1 - ss(t, 16.5, 17.2))
    fc = K.mix(fc, V(T.at(T.nose(t))), lk)
    ST.aim(Bk, cam, f, loc + sh, g[3], g[4], g[5], fc, 0.004)
    ang = T.boards(t)
    zs = B.heights(ang)
    for i, e in enumerate(bd):
        Bk.put(e, "location", f, (0, 0, zs[i]))
        Bk.put(e, "rotation_euler", f, (0, -math.radians(ang[i]), 0))
    k = ang[0] / 180
    Bk.put(spine, "location", f, (-0.006, 0, (zs[0] + 0.012) / 2))
    Bk.put(spine, "scale", f, (1, 1, zs[0] + 0.012))
    for ly in B.Layer.all:
        ly.pose(Bk, f, t, ang, (zs[ly.k] + zs[ly.k + 1]) / 2 + B.HB / 2)
    for mv in W.MOVE:
        mv(Bk, f, t)
    G.pose(dr, Bk, f, t)
    for i, (o, a, v, up, y0, w) in enumerate(dust):
        if 0 < u:
            d = v * (1 - math.exp(-3.2 * u)) / 3.2
            z = max(0.006, 0.07 + up * u - 2.6 * u * u) if u < 0.9 else 0.006
            fade = max(1e-3, 1 - ss(u, 0.62, 0.98))
            Bk.put(o, "location", f, (0.43 + 0.45 * math.cos(a) + d * math.cos(a), y0 * 0.9 + d * math.sin(a), z))
            Bk.put(o, "rotation_euler", f, (w * u, w * 0.7 * u + i, i))
            Bk.put(o, "scale", f, (fade,) * 3)
        else:
            Bk.put(o, "location", f, B.FAR)
    for i, (fl, li) in enumerate(r["fl"]):
        q = 1 + 0.10 * math.sin(11 * t + 2 * i) + 0.07 * math.sin(23 * t + i)
        Bk.put(fl, "scale", f, (1, 1, q))
        Bk.put(li.data, "energy", f, 5 * q)
    dim = ss(t, 9.6, 10.6) * (1 - ss(t, 19.6, 20.8))
    Bk.put(r["key"].data, "energy", f, 120 * (1 - 0.55 * dim))
    Bk.put(r["fill"].data, "energy", f, 26 * (1 - 0.25 * dim))
Bk.write()
print("ready frames", T.FRAMES, flush=True)
ST.render(T.FRAMES, fps=T.FPS, shots=[(0, T.FRAMES)])
