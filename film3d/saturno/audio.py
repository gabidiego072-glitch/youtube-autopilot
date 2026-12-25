"""The sound of Saturn on the lathe: the hiss of the tool on the stone, a note for every groove of the ring, the ting
when it comes free, and a chord when the planet finds its place. python film3d/saturno/audio.py OUTDIR"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.lib.ring import SR, Ring, band, clock, hz, unit  # noqa: E402
from film3d.saturno import score as N  # noqa: E402

R = Ring(N.LOOP, ("cut", "chips", "lathe", "notes", "soft", "drum", "gear"), seed=21)
rng = R.rng


def env(t, a, d, d0, d1):
    return np.clip((t - a) / d0, 0, 1) * np.clip((d - t) / d1, 0, 1)


# ------------------------------------------------------------ the lathe: a low hum that follows its speed
n = round(N.LOOP * SR)
tt = np.arange(n) / SR
ts = np.linspace(0, N.LOOP, 1701)
tu = np.array([N.turns(float(x)) for x in ts])
sp = np.interp(tt, (ts[1:] + ts[:-1]) / 2, np.diff(tu) / np.diff(ts))
rel = np.clip(sp / 2.6, 0, 1.05)
ph = 2 * math.pi * np.cumsum(38 + 34 * rel) / SR
hum = sum(np.sin(k * ph + k) / k**1.1 for k in range(1, 7)) * rel**1.4
hum = band(hum, 55, 700) * (1 + 0.10 * np.sin(2 * math.pi * np.cumsum(sp) / SR))
R.put("lathe", 0, unit(hum), 0.20)
tick = 2 * math.pi * np.cumsum(sp * 3) / SR  # the belt goes round
R.put("lathe", 0, unit(band(rng.standard_normal(n), 300, 1400)) * np.clip(np.sin(tick), 0, 1) ** 8 * rel, 0.10)


def cutting(a, b, lo, hi, g, rough=0.0, wave=0.0, pan=(0.0, 0.0), n_wave=5.5):
    """Tool on stone: noise with the turn of the lathe in it; `wave`: the hand going up and down, `rough`: knocks."""
    d = b - a + 0.12
    t = clock(d)
    x = rng.standard_normal(len(t))
    u = np.clip(t / (b - a), 0, 1)
    s = np.zeros(len(t))
    for q in range(8):  # its colour moves
        c = lo + (hi - lo) * (0.5 - 0.5 * math.cos(2 * math.pi * q / 8 * 0.999))
        w = np.exp(-(((0.5 - 0.5 * np.cos(2 * math.pi * n_wave * u)) * 7 - q) ** 2) / 1.2) if wave else np.exp(-((u * 7 - q) ** 2) / 1.2)
        s += unit(band(x, (lo + (hi - lo) * q / 7) * 0.6, (lo + (hi - lo) * q / 7) * 1.6)) * w
        _ = c
    turn = 2 * math.pi * 2.6 * (a + t)
    am = 0.72 + 0.28 * np.sin(turn) ** 2
    if rough:
        hit = np.zeros(len(t))
        for k in range(int(d * 2.6 * 5)):  # the corners of the raw stone knock on the steel
            q = (k + rng.uniform(-0.15, 0.15)) / (2.6 * 5)
            if 0 < q < d - 0.04:
                i = int(q * SR)
                m = int(0.045 * SR)
                kk = np.arange(min(m, len(t) - i)) / SR
                left = 1 - q / d
                hit[i : i + m] += (np.sin(2 * math.pi * rng.uniform(240, 420) * kk) + 0.6 * rng.standard_normal(len(kk))) * np.exp(-kk / 0.010) * rng.uniform(0.4, 1) * (0.25 + 0.75 * left)
        s = s * (1 - 0.35 * rough) + rough * hit
    s *= am * env(t, 0, d, 0.05, 0.12)
    p = pan[0] + (pan[1] - pan[0]) * 0.5
    R.put("cut", a, unit(s), g, p)


cutting(*N.ROUGH, 700, 2600, 0.40, rough=0.9, pan=(0.4, -0.4))
cutting(*N.RIGHT, 1500, 5200, 0.34, wave=1, pan=(0.5, 0.1))
cutting(*N.LEFT, 1500, 5200, 0.34, wave=1, pan=(-0.5, -0.1))
cutting(*N.RING, 3000, 6500, 0.17)
cutting(*N.PART, 4200, 7500, 0.20)

# shavings falling on the wood: thousands of tiny dry ticks
bank = []
for f0 in np.geomspace(900, 5200, 14):
    t = clock(0.03)
    bank.append((np.sin(2 * math.pi * f0 * t) * np.exp(-t / 0.003) + 0.5 * rng.standard_normal(len(t)) * np.exp(-t / 0.0012)) * np.minimum(1, t / 0.0003))
for (a, b), k in ((N.ROUGH, 380), (N.RIGHT, 300), (N.LEFT, 300), (N.RING, 170), (N.PART, 25)):
    for q in rng.uniform(a + 0.35, b + 0.75, int(k * (b - a) / 1.7)):
        R.put("chips", q, bank[rng.integers(0, 14)], 0.085 * rng.uniform(0.2, 1) ** 1.5, rng.uniform(-0.8, 0.8))

# ------------------------------------------------------------ the notes: one for each groove, from outside to inside
SCALE = [84, 81, 79, 76, 74, 72, 69, 67, 69, 72, 74, 76, 79, 81, 84, 88]
rs = np.array([N.r_ring(t) for t in np.linspace(*N.RING, 800)])
for i, r in enumerate(sorted(N.NOTES, reverse=True)):
    at = N.RING[0] + (N.RING[1] - N.RING[0]) * int(np.argmin(np.abs(rs - r))) / 799
    R.put("notes", at, R.bar(SCALE[i], 1.8, 1.0), 0.24, -0.5 + i / 15)
    R.put("notes", at, R.bell(SCALE[i] + 12, 1.2), 0.05, 0.5 - i / 15)
# the ring comes free: a coin of stone that rings and settles
f0 = 1318.5
t = clock(3.6)
wob = 1 + 0.6 * np.sin(2 * math.pi * 6.8 * t * (1 + 0.05 * t))
s = sum(a * np.sin(2 * math.pi * f0 * k * t) * np.exp(-t / q) for k, a, q in ((1, 1, 1.1), (1.507, 0.5, 0.8), (2.76, 0.4, 0.45), (4.07, 0.2, 0.22)))
R.put("notes", N.FREE, unit(s * wob * np.minimum(1, t / 0.0008) * np.minimum(1, (3.6 - t) / 0.4)), 0.42)
R.put("drum", N.FREE, R.thud(180, 70, 0.10, 0.6), 0.35)

# ------------------------------------------------------------ polish: a cloth of light goes over it
d = N.POLISH[1] - N.POLISH[0] + 0.3
t = clock(d)
R.put("cut", N.POLISH[0], unit(band(rng.standard_normal(len(t)), 1800, 9000)) * np.sin(math.pi * t / d) ** 1.4 * (0.75 + 0.25 * np.sin(2 * math.pi * 5 * t)), 0.12)
for j in range(18):
    R.put("notes", N.POLISH[0] + 0.04 + j * 0.05, R.bar((72, 76, 79, 83, 86, 88)[j % 6] + 12 * (j // 6), 0.7, 0.4), 0.05 + 0.003 * j, 0.7 - 1.4 * j / 17)

# ------------------------------------------------------------ music: it breathes under the work and opens at the end
CH = [(0.0, 3.0, (48, 55, 60, 64)), (3.0, 3.0, (45, 52, 60, 64)), (6.0, 3.15, (41, 53, 57, 64)), (9.15, 2.1, (43, 55, 62, 67)), (11.25, 2.1, (45, 57, 64, 71))]
for i, (a, d, m) in enumerate(CH):
    R.put("soft", a, R.strings(m, d, 0.5, 0.9, 900 + 260 * i), 0.15 + 0.035 * i)
for i in range(24):  # pluck, like a clock that thinks
    a = i * 0.375
    m = next(m for q, d, m in CH if q <= a < q + d)
    R.put("notes", a, R.bar(m[(0, 2, 3, 1)[i % 4]] + 12, 1.0, 0.5), 0.075 * (1.3 if i % 4 == 0 else 0.8), 0.5 * math.sin(i))
# going up: a rising scale and a swell
d = N.DOCK - N.LIFT[0]
t = clock(d)
fr = np.exp(np.linspace(math.log(300), math.log(4200), len(t)))
sw = sum(np.sin(2 * math.pi * np.cumsum(fr * k) / SR) for k in (0.25, 0.5)) * 0
wind = np.zeros(len(t))
x = rng.standard_normal(len(t))
for q in range(10):
    c = 350 * 11 ** (q / 9)
    wind += band(x, c * 0.7, c * 1.5) * np.exp(-((t / d * 9 - q) ** 2) / 1.3)
R.put("soft", N.LIFT[0], unit(wind + sw) * (t / d) ** 1.3 * np.minimum(1, (d - t) / 0.12), 0.20)
UPS = [67, 69, 71, 74, 76, 79, 81, 83, 86, 88, 91, 93]
for j, m in enumerate(UPS):
    R.put("notes", N.LIFT[0] + 0.5 + j * 0.225, R.bar(m, 1.4, 0.8), 0.14 + 0.012 * j, 0.6 * math.sin(j * 0.9))

# ------------------------------------------------------------ it clicks into its place
a = N.DOCK
t = clock(0.35)
clack = unit(band(rng.standard_normal(len(t)), 700, 5000)) * np.exp(-t / 0.008) + 0.7 * np.sin(2 * math.pi * 890 * t) * np.exp(-t / 0.05) + 0.5 * np.sin(2 * math.pi * 2140 * t) * np.exp(-t / 0.03)
R.put("gear", a - 0.01, clack, 0.55)
R.put("drum", a, R.thud(150, 46, 0.32, 0.5, 2.8), 0.85)
R.put("soft", a, R.strings((36, 48, 55, 64, 67, 72, 79), 2.1, 0.06, 1.3, 2700), 0.60)
for q, m in enumerate((72, 79, 84, 88, 91, 96)):
    R.put("notes", a + 0.045 * q, R.bell(m, 3.4), 0.17, -0.5 + 0.2 * q)
for j in range(8):  # one bell for every planet that begins to move
    R.put("notes", a + 0.45 + 0.16 * j, R.bell((84, 88, 91, 95, 96, 91, 88, 84)[j], 2.0), 0.085, -0.7 + 0.2 * j)
t0 = 0.0
while t0 < 2.6:  # the little wheels
    R.put("gear", a + 0.15 + t0, R.tock(0.8 + 0.5 * (int(t0 * 9) % 2)), 0.10 * min(1, 3 * (2.6 - t0) / 2.6), 0.4 * math.sin(9 * t0))
    t0 += 0.105
# back down, and the lathe closes on the next stone
t = clock(1.5)
fall = np.zeros(len(t))
x = rng.standard_normal(len(t))
for q in range(8):
    c = 2600 * 0.16 ** (q / 7)
    fall += band(x, c * 0.7, c * 1.5) * np.exp(-((t / 1.5 * 7 - q) ** 2) / 1.2)
R.put("soft", 14.75, unit(fall) * np.sin(math.pi * t / 1.5) ** 1.5, 0.14)
R.put("soft", 15.3, R.strings((43, 50, 59, 65), 1.6, 0.6, 0.7, 1000), 0.16)
for q, g in ((N.GRIP - 0.30, 0.25), (N.GRIP, 0.60)):
    R.put("gear", q, clack, g)
R.put("drum", N.GRIP, R.thud(140, 60, 0.12, 0.5), 0.45)

out = Path(sys.argv[1])
x = R.mix(
    dict(cut=1.55, chips=2.2, lathe=0.50, notes=0.68, soft=1.0, drum=0.62, gear=0.75),
    dict(cut=(0.8, 300, 9000, 0.16), chips=(0.6, 600, 9000, 0.14), lathe=(0.7, 60, 1200, 0.10), notes=(2.2, 300, 9000, 0.34), soft=(2.4, 200, 6000, 0.38), drum=(1.0, 50, 1500, 0.14), gear=(1.2, 300, 8000, 0.25)),
    soft=("drum",),
)
R.master(x, out)
_ = hz
