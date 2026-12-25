"""The sound of the marbles: every knock of the simulation is a tink of glass, higher and higher as the window fills
(like a bottle under a tap); a music box climbs with the pile; the kitten purrs and the tiger growls when they are
finished. python film3d/canicas/audio.py OUTDIR [--start seconds]"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.canicas import score as N  # noqa: E402
from film3d.lib.ring import SR, Ring, band, clock, unit  # noqa: E402

R = Ring(N.LOOP, ("glass", "floor", "box", "soft", "beast", "drum"), seed=12)
rng = R.rng
z = np.load(Path(__file__).parent / "marbles.npz")
hits = z["hits"].astype(float)
hits /= np.percentile(hits, 97)
P = z["p"][:, :, 1].astype(np.float32) / 256
U0 = N.T0  # second 0 of the first half


def tink(f, d=0.10):
    t = clock(d)
    s = np.sin(2 * math.pi * f * t) * np.exp(-t / 0.014) + 0.45 * np.sin(2 * math.pi * f * 2.32 * t + 1) * np.exp(-t / 0.006)
    return (s + 0.35 * rng.standard_normal(len(t)) * np.exp(-t / 0.0009)) * np.minimum(1, t / 0.0002)


bank = [[tink(f0 * 2 ** (q / 12)) for q in (-3, -1, 0, 2, 4, 7, 9)] for f0 in np.geomspace(1500, 4300, 9)]
for k in (0, 1):
    base = N.START[k]
    for i, h in enumerate(hits):
        ts = i / N.FPS
        if ts > N.OPEN - 0.3 or h < 0.01:
            continue
        lev = float(N.level(ts + N.HALF - N.OPEN))  # u of this moment: the rain begins HALF - OPEN after the floor opens
        row = bank[min(8, int(lev * 8.99))]
        for _ in range(int(3 + 7 * min(1.2, h))):
            R.put("glass", (base + ts + rng.random() / N.FPS) % N.LOOP, row[rng.integers(0, 7)], 0.05 * rng.uniform(0.3, 1.0) * (0.55 + 0.45 * lev), rng.uniform(-0.8, 0.8))
    # a soft hiss of thousands, its colour rising with the pile
    t = clock(5.6)
    n = rng.standard_normal(len(t))
    out = np.zeros(len(t))
    for q in range(14):
        c = 1100 * 3.6 ** (q / 13)
        w = np.exp(-(((t / 5.6 * 13) - q) ** 2) / 1.4)
        out += band(n, c * 0.7, c * 1.5) * w
    R.put("glass", (base + 0.9) % N.LOOP, unit(out) * np.minimum(1, t / 0.7) * np.minimum(1, (5.6 - t) / 0.8) ** 1.5, 0.10)

    # ---- the floor opens: two brass bars slide, everything pours down
    a = (U0 + k * N.HALF) % N.LOOP
    t = clock(0.5)
    clack = unit(band(rng.standard_normal(len(t)), 500, 3800)) * np.exp(-t / 0.012) + 0.6 * np.sin(2 * math.pi * 620 * t) * np.exp(-t / 0.05) + 0.4 * np.sin(2 * math.pi * 1490 * t) * np.exp(-t / 0.03)
    R.put("floor", a - 0.02, clack, 0.5)
    t = clock(1.7)
    roar = band(rng.standard_normal(len(t)), 120, 900) + 0.7 * band(rng.standard_normal(len(t)), 900, 5200)
    shape = np.minimum(1, t / 0.25) * np.clip((1.62 - t) / 0.75, 0, 1) ** 1.3
    R.put("floor", a, unit(roar) * shape, 0.62)
    for _ in range(420):
        q = rng.beta(2.0, 2.2) * 1.5
        R.put("glass", (a + q) % N.LOOP, bank[max(0, 5 - int(4 * q / 1.5))][rng.integers(0, 7)], 0.05 * rng.uniform(0.3, 1), rng.uniform(-0.8, 0.8))
    t = clock(1.1)
    fall = np.sin(2 * math.pi * np.cumsum(170 * np.exp(-t / 0.55) + 44) / SR) * np.exp(-t / 0.5) * np.minimum(1, t / 0.02)
    R.put("drum", a, fall, 0.5)
    R.put("floor", a + 1.80, clack, 0.35)

BT = 0.6
CH = [[(48, (60, 64, 67, 71)), (45, (57, 60, 64, 67)), (41, (53, 57, 60, 64)), (43, (55, 59, 62, 67))], [(45, (57, 60, 64, 71)), (41, (53, 57, 60, 67)), (38, (50, 57, 62, 65)), (40, (52, 56, 62, 64))]]
for k in (0, 1):
    a = U0 + k * N.HALF
    # the music box climbs with the pile: 16th notes, two octaves and a half
    for j in range(28):
        b = 3 + j * 0.25
        root, tri = CH[k][min(3, int((b - 3) / 1.75))]
        m = tri[(j * (1 if j % 8 < 4 else 3)) % 4] + 12 * (1 + int(j / 11))
        R.put("box", (a + b * BT) % N.LOOP, R.bar(m, 1.3, 0.8), (0.16 + 0.10 * j / 27) * (1.25 if j % 4 == 0 else 0.8), 0.5 * math.sin(j * 1.3))
    for j, (root, tri) in enumerate(CH[k]):
        b = 3 + j * 1.75
        R.put("soft", (a + b * BT) % N.LOOP, R.strings([root, *tri[:3]], 1.75 * BT, 0.25, 0.7, 1200 + 500 * j), 0.16 + 0.05 * j)
        R.put("box", (a + b * BT) % N.LOOP, R.bar(root, 1.6, 0.6), 0.24)
        R.put("drum", (a + b * BT) % N.LOOP, R.thud(120, 52, 0.14, 0.3), 0.22 + 0.05 * j)
    # the picture is finished
    rv = (a + 10 * BT) % N.LOOP
    if k == 1:  # half 2 ends with the kitten (it is the first frame of the film)
        for q, m in enumerate((72, 76, 79, 83, 86, 91)):
            R.put("box", (rv + 0.055 * q) % N.LOOP, R.bell(m, 3.0), 0.15, -0.5 + 0.2 * q)
        R.put("soft", rv, R.strings((48, 55, 64, 71, 74), 1.3, 0.12, 0.9, 1900), 0.34)
        R.put("drum", rv, R.thud(110, 50, 0.2, 0.2), 0.45)
        t = clock(1.5)  # it purrs
        pr = band(rng.standard_normal(len(t)), 60, 620) * (0.5 + 0.5 * np.sign(np.sin(2 * math.pi * 24 * t)) * np.abs(np.sin(2 * math.pi * 24 * t)) ** 0.5) * np.sin(math.pi * np.minimum(1, t / 1.5)) ** 0.7
        R.put("beast", (rv + 0.10) % N.LOOP, unit(pr), 0.34)
    else:
        for q, m in enumerate((57, 64, 69, 76, 81)):
            R.put("box", (rv + 0.03 * q) % N.LOOP, R.bell(m, 3.2), 0.18, -0.4 + 0.2 * q)
        R.put("soft", rv, R.strings((33, 45, 52, 57, 64, 69), 1.35, 0.08, 0.9, 2600), 0.62)
        R.put("drum", rv, R.thud(150, 42, 0.34, 0.6, 3.0), 0.95)
        t = clock(1.25)  # and it growls: a rough voice, not loud
        f = 74 * (1 + 0.35 * np.sin(math.pi * t / 1.25)) * (1 + 0.03 * np.sin(2 * math.pi * 27 * t))
        ph = 2 * math.pi * np.cumsum(f) / SR
        vo = sum(np.sin(h * ph + rng.uniform(0, 6)) / h**0.7 for h in range(1, 26))
        vo = band(vo * (0.55 + 0.45 * np.sin(2 * math.pi * 31 * t)) + 5 * band(rng.standard_normal(len(t)), 200, 1500), 140, 1500)
        R.put("beast", (rv + 0.12) % N.LOOP, unit(vo) * np.sin(math.pi * t / 1.25) ** 0.8, 0.42)
    # the beam of light crosses it
    t = clock(1.0)
    R.put("soft", (rv + 0.05) % N.LOOP, unit(band(rng.standard_normal(len(t)), 5200, 12000)) * np.sin(math.pi * t) ** 2, 0.06)
    for j in range(16):
        R.put("box", (rv + 0.1 + j * 0.05) % N.LOOP, R.bar(96 + (0, 4, 7, 11, 14)[j % 5], 0.5, 0.3), 0.022, -0.8 + 0.1 * j)

out = Path(sys.argv[1])
x = R.mix(
    dict(glass=0.95, floor=0.60, box=1.0, soft=0.9, beast=0.85, drum=0.9),
    dict(glass=(0.9, 700, 11000, 0.20), floor=(1.0, 150, 5000, 0.18), box=(1.9, 250, 9000, 0.34), soft=(2.4, 200, 6000, 0.40), beast=(0.8, 100, 3000, 0.15), drum=(0.8, 50, 1500, 0.12)),
    soft=("floor", "drum"),
)
R.master(x, out)
