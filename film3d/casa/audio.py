"""The sound of casa, on the clock of plan.py: every domino is a clack and a note; the clacks go down and down and never
arrive (Shepard), like the dominoes grow and grow. In the dark it is a music box; the button brings the lamp, the
bulbs one by one, and the chord home.

python audio.py OUT -> OUT/mix.wav (one turn, from the first frame)"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.casa import plan as P  # noqa: E402
from film3d.lib.ring import SR, Ring, band, clock, unit  # noqa: E402

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
T = P.FRAMES / P.FPS
R = Ring(T, ("clack", "note", "pad", "low", "air", "glow"), 7)
rng = R.rng


def at(i):
    """Second of the circle at which the wave reaches domino i."""
    return i * P.DT


def pan(i):
    """Where domino i is on the screen when it is hit, from -1 to 1."""
    f = (i - P.WAVE0) % P.N * P.STEP
    u, j = P.when(f), P.WAVE0 + f / P.STEP
    x, y, z, _ = (float(v) for v in P.where(j))
    k, a = P.level(0, u)
    q = k * np.array((x, y, z)) @ P.rot(a).T
    pos, tgt = P.camera(u)
    d = (tgt - pos) / np.linalg.norm(tgt - pos)
    r = np.cross(d, (0, 0, 1))
    return float((q - pos) @ (r / np.linalg.norm(r)) / ((q - pos) @ d) / math.tan(P.HALF) * 16 / 9)


# ---------------------------------------------------------------- a domino that hits the next one


def clack(p, hard=1.0):
    """Two thick pieces of resin. p (0..1): how far down the endless stair of pitches it is."""
    d = 0.30
    t = clock(d)
    s = np.zeros(len(t))
    for o in range(-3, 5):
        f0 = 900 * 2 ** (o - p)
        a0 = math.exp(-0.5 * ((o - p) / 0.95) ** 2)
        if a0 < 0.02:
            continue
        dec = 0.024 * (900 / f0) ** 0.55
        for r, a, q in ((1, 1.0, 1.0), (1.61, 0.62, 0.7), (2.44, 0.42, 0.5), (3.71, 0.26, 0.35)):
            f = f0 * r * rng.uniform(0.985, 1.015)
            if f < 15000:
                s += a0 * a * np.sin(2 * math.pi * f * t + rng.uniform(0, 0.5)) * np.exp(-t / (dec * q))
    tick = unit(band(R.noise(d), 2300, 10500) * np.exp(-t / 0.0018))
    body = unit(band(R.noise(d), 320, 2400) * np.exp(-t / 0.0085))
    return (0.42 * s + 0.75 * hard * tick + 0.65 * body) * np.minimum(1, t / 0.00025)


def lay(p):
    """It comes to rest on the others: a duller, softer clack."""
    t = clock(0.12)
    f = 620 * 2 ** (-p * 0.5) * rng.uniform(0.92, 1.08)
    return (np.sin(2 * math.pi * f * t) * np.exp(-t / 0.012) + 0.8 * unit(band(R.noise(0.12), 500, 3600) * np.exp(-t / 0.006))) * np.minimum(1, t / 0.0008)


# Notes: one per domino, four bars of 16. Bar 0 starts with the button (domino 56): C, Am, F, G.
TUNE = [
    (72, 79, 76, 84, 79, 76, 72, 79, 88, 84, 79, 76, 83, 79, 76, 74),
    (72, 76, 81, 76, 84, 81, 76, 72, 88, 84, 81, 76, 79, 76, 72, 71),
    (69, 72, 77, 72, 81, 77, 72, 69, 76, 72, 69, 65, 72, 69, 65, 64),
    (62, 67, 71, 67, 74, 71, 67, 62, 65, 67, 71, 74, 77, 74, 71, 67),
]
CHORDS = [(36, (55, 60, 64, 67, 74)), (33, (57, 60, 64, 67)), (29, (57, 60, 64, 65)), (31, (55, 59, 62, 65))]
LIT0 = P.PRESS  # from here to 28 beats later the picture is full of light


def warm(i):
    """How lit the picture is at domino i (0..1): full after the button, dying away as we leave the house."""
    b = (i - P.PRESS) % P.N
    return float(np.interp(b, (0, 1, 26, 40, 54, 64), (1, 1, 1, 0.45, 0.12, 0.0)))


for i in range(P.N):
    p, x = i / P.N, 0.7 * pan(i)
    b = (i - P.PRESS) % P.N
    acc = (1.16 if b % 4 == 0 else 1.0) * rng.uniform(0.93, 1.05)
    R.put("clack", at(i + 1), clack(p, 1.0), 0.92 * acc, x)
    for k, g in ((3, 0.20), (5, 0.10)):
        R.put("clack", at(i + 1 + k + rng.uniform(-0.12, 0.12)), lay(p), g * rng.uniform(0.7, 1.1), x * 0.8)
    # (domino i gives its push when it touches the next one: at beat i + 1)
    bb = (i + 1 - P.PRESS) % P.N
    m, w = TUNE[bb // 16][bb % 16], warm(i + 1)
    g = 0.125 * (1.25 if bb % 4 == 0 else 0.85 if bb % 2 == 0 else 0.62)
    R.put("note", at(i + 1), R.bar(m, 1.5, 0.55 + 0.5 * w), g * (0.85 + 0.45 * w), x)
    if bb % 4 == 0:
        R.put("note", at(i + 1), R.bar(m - 12, 1.8, 0.5), 0.085, -x)
    if bb % 8 == 0:
        R.put("glow", at(i + 1), R.bell(m + 12, 2.2), 0.018 + 0.030 * w, 0.3)

for c, (root, ch) in enumerate(CHORDS):
    t0 = at(P.PRESS + 16 * c)
    long = 16 * P.DT
    bright, g = ((2600, 1.15), (1900, 0.95), (1000, 0.72), (820, 0.66))[c]
    R.put("pad", t0 - 0.03 if c == 0 else t0 - 0.10, R.strings(ch, long, 0.10 if c == 0 else 0.35, 0.9, bright), 0.44 * g)
    R.put("pad", t0 - 0.02, R.strings((root + 12, root + 24), long, 0.10, 0.6, 620), 0.36 * g)
    if c < 2:
        for k in (0, 8) if c else (8,):
            R.put("low", t0 + k * P.DT, R.thud(120, 55, 0.12, 0.3, 1.6), 0.26)

# ---------------------------------------------------------------- the side line, the button and the light
tp = at(P.PRESS)
bx = 0.35
for k in range(1, P.SIDE):
    R.put("clack", at(P.SPLIT + k + 1) + 0.012, clack(0.35 + 0.04 * k, 0.9), 0.55 + 0.07 * k, bx)
t = clock(1.6 * P.DT)  # the last one falls through the air
fly = band(R.noise(t[-1] + 0.02)[: len(t)], 380, 3000) * (t / t[-1]) ** 2.4
R.put("air", tp - t[-1], unit(fly) * np.minimum(1, (t[-1] - t) / 0.01), 0.16, bx)
t = clock(12 * P.DT)  # and something comes nearer
rise = band(R.noise(t[-1] + 0.02)[: len(t)], 300, 2600) * (t / t[-1]) ** 3
R.put("air", tp - t[-1], unit(rise) * np.minimum(1, (t[-1] - t) / 0.05), 0.10)
R.put("clack", tp, clack(0.72, 1.2), 1.35, bx)  # flat on the button
t = clock(0.4)
chunk = unit(band(R.noise(0.4), 140, 1600) * np.exp(-t / 0.016)) + 0.7 * np.sin(2 * math.pi * (150 + 90 * np.exp(-t / 0.01)) * t) * np.exp(-t / 0.045)
R.put("clack", tp + 0.004, chunk * np.minimum(1, t / 0.0006), 1.0, bx)
R.put("clack", tp + 0.055, clack(0.05, 1.3), 0.50, bx)  # the spring latches
R.put("low", tp, R.thud(170, 52, 0.20, 0.7, 2.4), 0.72)
t = clock(1.9)  # the lamp blooms
bloom = band(R.noise(1.9), 160, 2400) * np.interp(t, (0, 0.07, 0.45, 1.9), (0, 1, 0.35, 0)) ** 1.4
R.put("air", tp + 0.02, unit(bloom), 0.20)
hum = sum(a * np.sin(2 * math.pi * 65.41 * k * t) for k, a in ((2, 1), (3, 0.6), (4, 0.5), (6, 0.25))) * np.interp(t, (0, 0.10, 0.7, 1.9), (0, 1, 0.5, 0))
R.put("air", tp + 0.03, hum, 0.06)
for k, m in enumerate((48, 55, 60, 64, 67, 72)):
    R.put("note", tp + 0.010 * k, R.bar(m, 2.4), 0.20 - 0.012 * k, -0.4 + 0.16 * k)
SCALE = [72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96, 98, 100, 103, 105, 108]
for k in range(0, 63, 2):  # the bulbs: up one side of the roof, down the other
    up = 1 - abs(k - 31) / 31
    m = SCALE[min(len(SCALE) - 1, int(up * len(SCALE)))]
    R.put("glow", tp + 0.05 + 1.1 * k / 62, R.bell(m, 0.9) + 0.25 * np.pad(R.tock(0.5), (0, int(0.9 * SR) - int(0.05 * SR))), 0.050 * (0.75 + 0.5 * up), 0.8 * (1 - 2 * k / 62))

# ---------------------------------------------------------------- the doorstep, the night and an old clock
R.put("low", at(P.N), R.thud(190, 90, 0.05, 0.5, 1.8), 0.22, 0.6 * pan(0))
n = np.zeros(R.n)
f = np.fft.rfftfreq(R.n, 1 / SR)
air = np.fft.irfft(np.fft.rfft(rng.standard_normal(R.n)) / (1 + (f / 420) ** 1.6) * (f > 40), R.n)  # goes round without a seam
for c in (0, 1):
    R.bus["air"][:, c] += 0.0045 * np.roll(air / air.std(), c * 9000)
for q in range(P.N // 4):
    w = 1 - 0.7 * warm(4 * q)
    R.put("air", at(4 * q), R.tock(1.5 if q % 2 else 1.25), 0.055 * w, -0.5)

GAIN = {"clack": 1.0, "note": 1.05, "pad": 0.50, "low": 0.85, "air": 1.0, "glow": 1.0}
WET = {"clack": (0.55, 400, 6500, 0.20), "note": (2.2, 300, 7000, 0.55), "pad": (2.6, 200, 5000, 0.6), "low": (0.7, 90, 900, 0.15), "air": (1.5, 400, 6000, 0.35), "glow": (2.4, 900, 11000, 0.8)}

if __name__ == "__main__":
    R.master(R.mix(GAIN, WET, soft=("clack",)), OUT, start=at(P.WAVE0))
