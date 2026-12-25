"""The sound of a year of cloth: every tooth of every zip, the cloth that rolls away, a robin, and one small tune that
each season plays with its own instruments, one tone higher each time. python film3d/cremallera/audio.py OUTDIR"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.cremallera import score as N  # noqa: E402
from film3d.lib.ring import SR, Ring, band, clock, hz, unit  # noqa: E402

R = Ring(N.LOOP, ("zip", "cloth", "world", "notes", "band", "drum", "bird"), seed=33)
rng = R.rng
PI2, T, B = 2 * math.pi, N.T, N.T / 8
KEY = (60, 62, 64, 65)  # C, D, E, F... and home again


def at(k, u):
    return (k * T + u) % N.LOOP


def pan(x):
    return 0.75 * x / 5.5


# ------------------------------------------------------------ the zips
us = np.linspace(N.TS, N.TS + N.RUN * 1.15, 4000)
where = np.array([N.run(u) for u in us])


def click(f, g=1.0):
    t = clock(0.035)
    s = sum(a * np.sin(PI2 * f * r * t + p) * np.exp(-t / d) for r, a, p, d in ((1, 1, 0, 0.0055), (1.63, 0.7, 1, 0.0040), (2.71, 0.45, 2, 0.0028), (4.2, 0.25, 0, 0.0016)))
    return (s + 0.9 * band(R.noise(0.035), 2500, 12000) * np.exp(-t / 0.0022)) * np.minimum(1, t / 0.0002) * g


for k in range(N.NW):
    dr = N.DIR[k]
    z = -N.ZST + N.PITCH / 4
    j = 0
    while z < N.ZEND - 0.4:
        u = float(np.interp(z, where, us))
        w = (z + N.ZST) / (N.ZST + N.ZEND)
        f = 1150 * 2 ** (1.75 * w) * (1.0 if j % 2 else 1.12)  # it sings, higher and higher
        R.put("zip", at(k, u), click(f), (0.42 - 0.10 * w) * (1 - 0.65 * float(N.ss(z, 9.0, 11.2))), pan(float(N.line(k, dr * z))))
        z += N.PITCH / 2
        j += 1
    # the body of the zzzip
    d = N.RUN * 1.02
    t = clock(d)
    p = np.interp(N.TS + t, us, where)
    ph = (p + N.ZST) / (N.PITCH / 2)
    w = (p + N.ZST) / (N.ZST + N.ZEND)
    saw = 2 * (ph % 1) - 1
    nz = R.noise(d)
    lo, hi = band(nz, 700, 2600), band(nz, 2400, 7800)
    s = unit(lo * (1 - w) + 1.5 * hi * w) * (0.35 + 0.65 * (1 - np.abs(saw)) ** 2)
    R.put("zip", at(k, N.TS), s * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.20), 0.40)
    # it takes the ribbon; two pulls; it goes
    t = clock(0.16)
    R.put("zip", at(k, N.GRAB), np.sin(PI2 * np.cumsum(520 + 900 * (t / 0.16)) / SR) * np.exp(-t / 0.028), 0.22)
    for u, g in ((1.00, 0.55), (1.17, 0.9)):
        R.put("zip", at(k, u), click(2300, 1.0), 0.8 * g)
        t = clock(0.10)
        R.put("zip", at(k, u + 0.004), (np.sin(PI2 * 620 * t) + 0.6 * np.sin(PI2 * 1740 * t)) * np.exp(-t / 0.016), 0.42 * g)
    # the cloth rolls to both sides, and the wind that it leaves
    d = 2.0
    t = clock(d)
    a = np.array([float(N.openness(k, 0.0, N.TS + q)) for q in np.linspace(0, d, 200)])
    v = np.interp(t, np.linspace(0, d, 200), np.gradient(a))
    v = v / v.max()
    for sd in (-1, 1):
        s = unit(band(R.noise(d), 160, 900)) + 0.55 * unit(band(R.noise(d), 900, 3400)) * (0.7 + 0.3 * np.sin(PI2 * 11 * t + sd))
        R.put("cloth", at(k, N.TS), s * v**0.9 * np.minimum(1, (d - t) / 0.3), 0.30, 0.7 * sd)
    for q in range(5):  # it flaps
        t = clock(0.09)
        R.put("cloth", at(k, 2.05 + 0.17 * q), unit(band(R.noise(0.09), 140, 700)) * np.exp(-t / 0.022) * np.minimum(1, t / 0.004), 0.34 - 0.05 * q, 0.7 * (-1) ** q)

# ------------------------------------------------------------ the robin
for f in range(int(N.LOOP * 6)):  # wings, six times a second
    t0 = f / 6 + 0.04
    b = N.bird(t0)
    x = float(b["beak"][0])
    near = math.exp(-((max(0, abs(x) - 4.5) / 1.5) ** 2))
    t = clock(0.085)
    R.put("bird", t0, unit(band(R.noise(0.085), 260, 1500)) * np.sin(math.pi * t / 0.085) ** 2, (0.085 + 0.07 * b["effort"]) * near, pan(x))


def tweet(fs, d, trill=0.0):
    t = clock(d)
    f = np.interp(t / d, np.linspace(0, 1, len(fs)), fs) * (1 + trill * np.sin(PI2 * 28 * t))
    p = PI2 * np.cumsum(f) / SR
    return (np.sin(p) + 0.18 * np.sin(2 * p)) * np.sin(math.pi * np.minimum(1, t / d)) ** 0.7


for k in range(N.NW):
    c = pan(N.PERCH[k][0])
    r = 2 ** ((KEY[k] - 60) / 12)
    for u, fs, d, g in ((0.10, (2900, 3900, 3500), 0.09, 0.8), (0.23, (3400, 4500, 3900), 0.10, 1.0), (0.36, (4100, 3500, 4300), 0.13, 0.7)):
        R.put("bird", at(k, u), tweet([q * r for q in fs], d, 0.03), 0.13 * g, c)
    R.put("bird", at(k, 0.99), tweet((2500, 2150), 0.08), 0.10)
    R.put("bird", at(k, 1.16), tweet((2700, 2200), 0.11, 0.06), 0.13)


# ------------------------------------------------------------ the pictures
def boom(at_, x, size):
    """A firework made of wool: a soft thump, a sigh and a few sparks."""
    R.put("world", at_, R.thud(150, 70, 0.10 * size, 0.5), 0.26 * size, x)
    t = clock(0.7)
    R.put("world", at_ + 0.01, unit(band(R.noise(0.7), 1600, 8000)) * np.exp(-t / (0.16 * size)) * np.minimum(1, t / 0.01), 0.13 * size, x)
    for _ in range(int(22 * size)):
        R.put("world", at_ + 0.05 + rng.gamma(2.0, 0.11), R.tock(rng.uniform(0.35, 0.6)), rng.uniform(0.02, 0.08) * size, x + rng.uniform(-0.3, 0.3))


for u, x, s in ((-0.80, -3.1, 1.2), (-0.35, 2.5, 1.0), (0.10, -1.9, 0.8), (0.42, 3.9, 0.7), (0.62, -4.6, 0.65)):
    boom(at(0, u + 0.05), pan(x), s)


def bubble(m, d=0.16):
    t = clock(d)
    return np.sin(PI2 * np.cumsum(hz(m) * (0.72 + 0.28 * np.minimum(1, t / 0.02))) / SR) * np.exp(-t / 0.034) * np.minimum(1, t / 0.0015)


PENTA = (0, 2, 4, 7, 9)
for j in range(40):  # the rainbow is sewn: a stitch, a note
    R.put("world", at(1, -1.02 + 0.020 * j), R.bar(62 + 12 + PENTA[(j // 2) % 5] + 12 * (j // 10), 0.25), 0.055 if j % 2 else 0.085, -0.6 + 1.2 * j / 39)
for j, (u, x) in enumerate(sorted(((-0.62, -5.4), (-0.40, -1.5), (-0.28, 1.4), (-0.10, 2.7), (0.02, 4.3), (0.05, -4.4), (0.16, 5.5), (0.24, -2.3), (0.32, 3.4), (0.40, 4.6)))):
    R.put("world", at(1, u + 0.04), bubble(62 + 12 + PENTA[j % 5] + 12 * (j // 5)), 0.26, pan(x))
t = clock(0.22)
R.put("world", at(1, -0.30), np.sin(PI2 * np.cumsum(240 + 520 * (t / 0.22) ** 0.7) / SR) * np.sin(math.pi * t / 0.22), 0.30, pan(-3.1))  # the rabbit
n = int(4.6 * SR)  # the sea
t = np.arange(n) / SR
for sd in (-1, 1):
    s = unit(band(rng.standard_normal(n), 240, 2400)) * (0.42 + 0.58 * np.sin(PI2 * t / 2.1 + 0.4 * sd - 0.6) ** 2) * np.minimum(1, t / 1.1) * np.clip((4.6 - t) / 1.6, 0, 1)
    R.put("world", at(2, -1.3), s, 0.17, 0.6 * sd)


def splash(g, x, u):
    t = clock(0.9)
    s = unit(band(R.noise(0.9), 350, 5200)) * np.exp(-t / 0.17) * np.minimum(1, t / 0.012)
    R.put("world", at(2, u), s, 0.42 * g, x)
    R.put("world", at(2, u), R.thud(130, 60, 0.12, 0.6), 0.32 * g, x)
    for _ in range(12):
        R.put("world", at(2, u + 0.08 + rng.gamma(2, 0.09)), bubble(rng.uniform(76, 96), 0.07), 0.10 * g * rng.random(), x + rng.uniform(-0.3, 0.3))


splash(0.7, 0.4, -0.40)
splash(1.0, 0.6, 1.04)
t = clock(0.55)
R.put("world", at(2, 0.02), unit(band(R.noise(0.55), 1400, 7000)) * np.exp(-t / 0.13) * np.minimum(1, t / 0.03), 0.20, 0.5)  # it blows
for u, x in ((0.55, 0.3), (0.74, 0.35)):  # a gull, far away
    t = clock(0.17)
    p = PI2 * np.cumsum(1500 - 420 * (t / 0.17)) / SR
    R.put("world", at(2, u), np.tanh(1.8 * (np.sin(p) + 0.5 * np.sin(2 * p))) * np.sin(math.pi * t / 0.17), 0.045, x)
for _ in range(120):  # dry leaves
    u = rng.uniform(-1.2, 2.6)
    e = math.exp(-(((u - 0.6) / 1.3) ** 2))
    d = rng.uniform(0.03, 0.10)
    t = clock(d)
    R.put("world", at(3, u), unit(band(R.noise(d), 1500, 6500)) * np.sin(math.pi * t / d) ** 2, 0.11 * e * rng.random(), rng.uniform(-0.8, 0.8))
for j in range(8):  # the hedgehog walks
    R.put("world", at(3, -0.4 + 0.196 * j), R.tock(1.5 if j % 2 else 1.8), 0.13, pan(-3.2 + 0.1 * j))


# ------------------------------------------------------------ the tune: eight beats for each season
def pluck(m, d=0.55, soft=1.0):
    t, f = clock(d), hz(m)
    s = sum(np.sin(PI2 * f * j * (1 + 0.0004 * j * j) * t) * np.exp(-t * (3.6 + 2.6 * j)) * abs(math.sin(j * 0.62)) / j**0.95 for j in range(1, 11) if f * j < 9000)
    return (s + 0.10 * soft * unit(band(R.noise(d), 900, 4000)) * np.exp(-t / 0.006)) * np.minimum(1, t / 0.0015) * np.minimum(1, (d - t) / 0.05)


def pizz(m, d=0.35):
    t, f = clock(d), hz(m)
    s = sum(np.sin(PI2 * f * j * t) * np.exp(-t * (11 + 6 * j)) / j for j in range(1, 9) if f * j < 9000)
    return (s + 0.25 * unit(band(R.noise(d), 200, 900)) * np.exp(-t / 0.010)) * np.minimum(1, t / 0.002) * np.minimum(1, (d - t) / 0.05)


def pipe(m, d, odd=False, breath=0.05):
    """A flute, or a clarinet (odd)."""
    t, f = clock(d + 0.06), hz(m)
    p = PI2 * f * t + 0.10 * np.sin(PI2 * 5.2 * t) * np.minimum(1, t / 0.25)
    hs = ((1, 1), (3, 0.42), (5, 0.20), (7, 0.09), (2, 0.05)) if odd else ((1, 1), (2, 0.30), (3, 0.10), (4, 0.04))
    s = sum(a * np.sin(j * p) for j, a in hs)
    s = s + breath * 4 * band(R.noise(d + 0.06), f * 0.8, f * 4)
    return s * np.minimum(1, t / 0.028) * np.clip((d + 0.06 - t) / 0.06, 0, 1) * (0.8 + 0.2 * np.exp(-t / 0.1))


def pan_(m, d=0.8):
    """A steel pan."""
    t, f = clock(d), hz(m)
    s = np.sin(PI2 * f * t + 0.9 * np.exp(-t / 0.05) * np.sin(PI2 * 2 * f * t)) * np.exp(-t / 0.22) + 0.55 * np.sin(PI2 * 2.004 * f * t) * np.exp(-t / 0.15) * np.minimum(1, t / 0.012) + 0.22 * np.sin(PI2 * 3.01 * f * t) * np.exp(-t / 0.06)
    return s * np.minimum(1, t / 0.002) * np.minimum(1, (d - t) / 0.05)


def lead(k, m, d):
    if k == 0:
        return 0.75 * R.bell(m + 12, 1.6) + 0.6 * R.bar(m + 12, 1.6)
    if k == 1:
        return 0.62 * pipe(m + 12, d)
    if k == 2:
        return 0.95 * pan_(m)
    return 0.62 * pipe(m, d, True)


#        beat, how long, degree of the scale (semitones from the key)
TUNE = ((0, 0.75, 7), (0.75, 0.25, 9), (1, 0.5, 12), (1.5, 0.5, 9), (2, 0.5, 7), (2.5, 0.5, 4), (5.5, 0.5, 5), (6, 0.5, 7), (6.5, 0.5, 9), (7, 0.5, 11), (7.5, 0.5, 14))
for k in range(N.NW):
    o = KEY[k]
    for b, d, m in TUNE:
        R.put("notes", at(k, b * B), lead(k, o + 12 + m, d * B * 0.92), 0.30 if b in (0, 1) else 0.24, -0.15)
    CH = ((0, (0, 4, 7), 0), (2, (0, 4, 9), -3), (4, (0, 5, 9), -7), (6, (-1, 2, 5, 7), -5))
    for b, ch, bs in CH:
        t0 = at(k, b * B)
        if k == 0:  # strings and sleigh bells
            R.put("band", t0, R.strings([o + q for q in ch], 2 * B, a=0.09, r=0.3, bright=2200), 0.34, 0.1)
            for q in range(4):
                s = sum(np.sin(PI2 * f * clock(0.12)) for f in (5200, 6700, 7900, 9100)) * np.exp(-clock(0.12) / 0.026)
                R.put("drum", t0 + q * B / 2, s, 0.030 if q % 2 else 0.018, 0.4)
        elif k == 1:  # pizzicato
            for q in range(4):
                R.put("band", t0 + q * B / 2, pizz(o + ch[(q * 2) % len(ch)] + (12 if q % 2 else 0)), 0.34, 0.35 if q % 2 else -0.3)
        elif k == 2:  # a little guitar on the beach
            for q in (0, 0.75, 1.5):
                for i, m in enumerate(ch):
                    R.put("band", t0 + q * B + 0.010 * i, pluck(o + 12 + m, 0.40), 0.17, 0.35)
            for q in range(4):
                R.put("drum", t0 + q * B / 2, unit(band(R.noise(0.06), 5000, 12000)) * np.exp(-clock(0.06) / (0.018 if q % 2 else 0.009)), 0.10, -0.4)
        else:  # an accordion by the fire
            for q in (0.5, 1.5):
                for m in ch:
                    R.put("band", t0 + q * B, pipe(o + m, 0.28 * B, True, 0.02), 0.13, 0.3)
        m = o - 24 + bs + (12 if o + bs < 55 else 0)
        R.put("band", t0, pluck(m, 0.9, 0.5) + 0.5 * np.sin(PI2 * hz(m) * clock(0.9)) * np.exp(-clock(0.9) / 0.28), 0.46, 0.0)
        R.put("drum", t0, R.thud(125, 60, 0.10, 0.35), 0.24)
        R.put("drum", t0 + B, unit(band(R.noise(0.10), 1300, 5200)) * np.exp(-clock(0.10) / 0.020), 0.12, 0.15)
    # a new picture: everything shines
    for j, m in enumerate((0, 4, 7, 12, 16)):
        R.put("notes", at(k, 0.028 * j - 0.10), R.bell(o + 24 + m, 1.8), 0.060, -0.5 + 0.25 * j)
    # while the cloth opens, a harp goes with it
    for j in range(12):
        m = o + 12 + (0, 2, 4, 7, 9)[j % 5] + 12 * (j // 5)
        R.put("notes", at(k, N.TS + 0.10 + 0.098 * j), pluck(m, 0.5, 0.3), 0.13 + 0.004 * j, -0.6 + 0.1 * j)

GAIN = {"zip": 1.0, "cloth": 0.9, "world": 0.95, "notes": 0.80, "band": 0.60, "drum": 0.75, "bird": 0.95}
WET = {"zip": (0.5, 400, 9000, 0.12), "cloth": (0.9, 150, 5000, 0.18), "world": (1.4, 250, 8000, 0.26), "notes": (2.0, 300, 8000, 0.30), "band": (1.2, 200, 6000, 0.18), "drum": (0.7, 200, 7000, 0.12), "bird": (1.3, 600, 9000, 0.28)}
if __name__ == "__main__":
    x = R.mix(GAIN, WET, soft=("zip", "world"))
    for k in range(N.NW):
        a = [slice(int(at(k, u) * SR), int(at(k, u) * SR) + int(0.3 * SR)) for u in (0.0, 0.6, 1.4, 1.9, 2.6, 3.2)]
        print(k, [round(20 * math.log10(np.sqrt((x[s] ** 2).mean()) + 1e-9), 1) for s in a])
    assert np.isfinite(x).all()
    R.master(x, Path(sys.argv[1]))
