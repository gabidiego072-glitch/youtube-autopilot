"""Sound of the battle, all made here with numbers: wind, breath, drums, choir, shouts, steel. python -m film3d.batalla.audio OUT -> OUT/mix.wav"""

from __future__ import annotations

import pathlib
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt

from film3d.batalla import score as T

SR = 48000
END = T.FRAMES / T.FPS
N = int((END + 0.05) * SR)
rng = np.random.default_rng(12)
dry, wet, mus = (np.zeros((N, 2)) for _ in range(3))
G = T.START


def tt(d):
    return np.arange(int(d * SR)) / SR


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, min(hi, SR * 0.49)], "band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def ns(d):
    return rng.standard_normal(int(d * SR))


def put(at, x, g=0.5, pan=0.0, rev=0.25, bus=None):
    i = int(at * SR)
    if i < 0:
        x, i = x[-i:], 0
    x = x[: max(0, N - i)]
    if not len(x):
        return
    lr = np.stack([x * np.sqrt(0.5 * (1 - pan)), x * np.sqrt(0.5 * (1 + pan))], 1) * g
    (dry if bus is None else bus)[i : i + len(x)] += lr
    if rev:
        wet[i : i + len(x)] += lr * rev


def shape(x, a, r):
    t = np.arange(len(x)) / SR
    return x * np.clip(t / a, 0, 1) * np.clip((len(x) / SR - t) / r, 0, 1)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def drum(m=33, d=1.6, hard=1.0):
    """A big war drum: falling skin tone, room, and the slap of the mallet."""
    t = tt(d)
    f = hz(m) * (1 + 0.9 * np.exp(-t / 0.028))
    p = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(p) * np.exp(-t / 0.42) + 0.5 * np.sin(1.59 * p) * np.exp(-t / 0.20) + 0.3 * np.sin(2.3 * p) * np.exp(-t / 0.11)
    x += hard * (0.7 * bp(ns(d), 500, 3500) * np.exp(-t / 0.012) + 0.5 * bp(ns(d), 90, 500) * np.exp(-t / 0.08))
    return np.tanh(1.5 * x)


def hall(at, m=33, g=0.8, hard=1.0):
    """Several drummers, never quite together."""
    for i in range(3):
        put(at + abs(rng.normal(0, 0.008)), drum(m + rng.normal(0, 0.25), hard=hard), g / 2.4, -0.5 + 0.5 * i, 0.5, mus)


def steel(f=1450, d=1.6, hard=1.0):
    """Blade on blade: many partials that ring, and a scrape."""
    t = tt(d)
    x = np.zeros(len(t))
    for r, a, k in ((1, 1, 0.42), (1.47, 0.8, 0.34), (2.09, 0.9, 0.30), (2.56, 0.5, 0.22), (3.34, 0.7, 0.20), (4.12, 0.45, 0.13), (5.4, 0.5, 0.10), (6.8, 0.35, 0.07)):
        q = f * r * (1 + rng.normal(0, 0.012))
        x += a * np.sin(2 * np.pi * q * t + rng.uniform(0, 6)) * np.exp(-t / k) * (1 + 0.3 * np.sin(2 * np.pi * rng.uniform(4, 11) * t))
    x = 0.30 * x + hard * (1.3 * bp(ns(d), 2500, 14000) * np.exp(-t / 0.010) + 0.9 * bp(ns(d), 300, 1800) * np.exp(-t / 0.022))
    return x


def scrape(d=0.5, lo=2500, hi=9000):
    t = tt(d)
    x = bp(ns(d), lo, hi) * (0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(60 + 90 * t) / SR))
    s = np.sin(2 * np.pi * np.cumsum(3200 + 1900 * t / d) / SR) * 0.4
    return (x + s) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.8


def wood(d=0.9):
    """Shield against shield."""
    t = tt(d)
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / k) for f, a, k in ((88, 1.3, 0.13), (171, 1, 0.09), (263, 0.8, 0.06), (412, 0.6, 0.04), (690, 0.35, 0.025)))
    return np.tanh(1.8 * (x + 1.5 * bp(ns(d), 150, 2600) * np.exp(-t / 0.030) + 0.5 * bp(ns(d), 1500, 7000) * np.exp(-t / 0.05)))


def swing(d=0.28, lo=350, hi=3200):
    t = tt(d)
    e = np.sin(np.pi * t / d) ** 3
    a, b = bp(ns(d), lo, hi * 0.5), bp(ns(d), lo * 2, hi)
    return (a * (1 - t / d) + b * t / d) * e


VOW = {"a": ((730, 1.0, 90), (1150, 0.7, 110), (2550, 0.35, 170), (3500, 0.25, 250)), "o": ((500, 1.0, 80), (860, 0.6, 100), (2500, 0.18, 170)), "e": ((560, 1.0, 80), (1720, 0.5, 120), (2500, 0.3, 170))}


def voice(d, f0, vow="a", rough=0.4, bend=(0.8, 1.0, 0.86)):
    """One man shouting: a rasping throat through the shape of a mouth."""
    t = tt(d)
    f = f0 * np.interp(t / d, (0, 0.18, 1), bend) * (1 + 0.012 * np.sin(2 * np.pi * rng.uniform(4.5, 6.5) * t))
    j = lp(ns(d), 45)
    f = f * (1 + 0.05 * rough * j / (np.std(j) + 1e-9))
    p = np.cumsum(f) / SR + rng.random()
    src = (1 - np.mod(p, 1)) ** 2.2 - 0.3
    src += rough * 0.6 * np.sign(np.sin(np.pi * p)) * src
    src = src + rough * 0.55 * ns(d) * (0.4 + 0.6 * (np.mod(p, 1) < 0.4))
    x = np.zeros(len(t))
    k = rng.uniform(0.93, 1.08)
    for fc, a, bw in VOW[vow]:
        x += a * bp(src, (fc - bw) * k, (fc + bw) * k, 1)
    x = np.tanh(2.2 * x / (np.std(x) * 3))
    return shape(x, 0.05, min(0.35, d * 0.4))


def crowd(at, d, n=26, g=0.5, lo=105, hi=230, spread=0.35, swell=None):
    """A host of men."""
    for i in range(n):
        s = rng.exponential(spread) if spread else 0
        L = rng.uniform(0.6, 1.15) * d
        if s > d:
            continue
        x = voice(L, rng.uniform(lo, hi), rng.choice(["a", "a", "o", "e"]), rng.uniform(0.3, 0.9), (rng.uniform(0.75, 0.9), 1, rng.uniform(0.8, 0.95)))
        x = lp(x, rng.uniform(2200, 6500))
        put(at + s, x, g / np.sqrt(n) * rng.uniform(0.5, 1.2), rng.uniform(-0.9, 0.9), 0.6)
    _ = swell


def choir(at, d, ms, g=0.3, a=0.5, r=0.6, vow="o"):
    """Low men singing one vowel."""
    t = tt(d)
    for m in ms:
        for i in range(4):
            f = hz(m + rng.normal(0, 0.09)) * (1 + 0.004 * np.sin(2 * np.pi * rng.uniform(4.6, 5.8) * t + rng.uniform(0, 6)))
            p = np.cumsum(f) / SR + rng.random()
            src = (1 - np.mod(p, 1)) ** 2 - 0.33 + 0.03 * ns(d)
            x = sum(q * bp(src, fc - bw, fc + bw, 1) for fc, q, bw in VOW[vow])
            put(at, shape(x, a, r) * 0.9, g / len(ms), -0.75 + 0.5 * i, 0.8, mus)


def strings(at, d, ms, g=0.3, a=0.3, r=0.4, bright=2200, trem=0.0):
    t = tt(d)
    for m in ms:
        for i in range(4):
            f = hz(m + rng.normal(0, 0.06)) * (1 + 0.003 * np.sin(2 * np.pi * rng.uniform(5, 6) * t + rng.uniform(0, 6)))
            x = 2 * np.mod(np.cumsum(f) / SR + rng.random(), 1) - 1
            x = lp(x, bright) * (1 - trem * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * t + i)))
            put(at, shape(x, a, r), g * 0.35 / len(ms) ** 0.7, -0.7 + 0.47 * i, 0.5, mus)


def brass(at, d, ms, g=0.35, a=0.06, r=0.2):
    t = tt(d)
    e = np.clip(t / a, 0, 1) * np.exp(-t / (d * 1.6))
    for m in ms:
        for i in range(3):
            p = 2 * np.pi * np.cumsum(hz(m + rng.normal(0, 0.05)) * np.ones(len(t))) / SR + rng.uniform(0, 6)
            x = sum(np.sin(k * p) / k**0.85 * np.clip(1.5 * e - 0.05 * k, 0, 1) for k in range(1, 16))
            put(at, shape(np.tanh(x), a, r), g * 0.35 / len(ms) ** 0.6, -0.5 + 0.5 * i, 0.5, mus)


def sub(at, d=2.2, f=(70, 28), g=0.8):
    t = tt(d)
    p = 2 * np.pi * np.cumsum(f[1] + (f[0] - f[1]) * np.exp(-t / 0.18)) / SR
    put(at, np.tanh(1.6 * np.sin(p)) * np.exp(-t / (d * 0.35)), g, 0, 0.15)


def boot(at, g=0.2, pan=0.0):
    t = tt(0.22)
    x = np.sin(2 * np.pi * np.cumsum(55 + 60 * np.exp(-t / 0.02)) / SR) * np.exp(-t / 0.045) + 0.7 * bp(ns(0.22), 180, 1500) * np.exp(-t / 0.035)
    x += 0.35 * np.roll(bp(ns(0.22), 900, 4500), int(0.03 * SR)) * np.exp(-((t - 0.07) ** 2) / 0.0012)  # wet mud
    put(at, x, g, pan, 0.2)


def mail(at, d=0.25, g=0.08, pan=0.0):
    """Rings that jingle."""
    for _ in range(int(d * 60)):
        s = tt(0.05)
        f = rng.uniform(3500, 9500)
        put(at + rng.uniform(0, d), np.sin(2 * np.pi * f * s) * np.exp(-s / 0.008), g * rng.uniform(0.2, 1), pan, 0.2)


def riser(at, d, g=0.3):
    t = tt(d)
    x = bp(ns(d), 200, 6000) * (t / d) ** 2.5
    x += 0.5 * np.sin(2 * np.pi * np.cumsum(60 + 300 * (t / d) ** 2) / SR) * (t / d) ** 2
    put(at, x, g, 0, 0.4)


# the wind over the field, all along
t = np.arange(N) / SR
for ch in range(2):
    w = rng.standard_normal(N)
    gust = 0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t + ch) * np.sin(2 * np.pi * 0.31 * t + 2)
    air = np.interp(t, (0, G["yell"], G["charge"], G["clash"], G["end"], G["end"] + 1.2, END), (1, 0.9, 0.45, 0.35, 0.5, 0.9, 0.9))
    dry[:, ch] += (0.20 * bp(w, 90, 600) + 0.055 * bp(w, 900, 3200) * gust) * gust * air

# 1 a face: his breath, leather, a far drum like a heart
for a, d, lo, hi, g in ((0.25, 1.15, 400, 2600, 0.16), (1.35, 0.5, 900, 4200, 0.10), (1.75, 1.25, 350, 2400, 0.22)):
    z = tt(d)
    put(a, bp(ns(d), lo, hi) * np.sin(np.pi * np.clip(z / d, 0, 1)) ** 1.4, g, 0.1, 0.05)
for a in (0.0, 0.42, 1.5, 1.92):
    put(a, drum(28, 1.2, 0.15), 0.42, 0, 0.5, mus)
for a in (0.7, 1.1, 2.2, 2.45):
    mail(a, 0.2, 0.05, 0.3)
strings(0.0, 3.3, (38, 45), 0.42, 1.2, 0.3, 700)
choir(1.0, 2.4, (38, 45), 0.20, 1.2, 0.4)
z = tt(0.5)
put(G["armies"] - 0.55, scrape(0.6), 0.10, 0.4, 0.6)

# 2 the two lines
a0 = G["armies"]
sub(a0, 2.6, (62, 30), 0.55)
hall(a0, 31, 1.0)
for k, x in enumerate((1.05, 1.58, 2.1, 2.63, 2.89)):
    hall(a0 + x, 31 if k % 2 == 0 else 34, 0.55 + 0.09 * k)
strings(a0, 3.3, (38, 45, 50, 53), 0.6, 0.5, 0.2, 1500)
choir(a0, 3.3, (50, 57, 62), 0.42, 0.7, 0.3, "a")
brass(a0 + 1.58, 1.6, (38, 45, 50), 0.42, 0.25)
for q in range(16):
    mail(a0 + 0.2 * q, 0.2, 0.035, rng.uniform(-0.8, 0.8))
for q in range(9):  # banners
    z = tt(0.12)
    put(a0 + 0.1 + 0.36 * q + rng.uniform(0, 0.1), bp(ns(0.12), 250, 1800) * np.exp(-z / 0.03), 0.14, rng.uniform(-0.6, 0.6), 0.3)

# 3 the shout
a0 = G["yell"]
put(a0 + 0.15, scrape(0.8, 3000, 11000), 0.17, 0.2, 0.5)
strings(a0, 2.45, (45, 52, 57, 58), 0.6, 0.2, 0.05, 2600, 0.7)
hall(a0, 33, 0.7)
hall(a0 + 0.55, 33, 0.9)
put(a0 + 0.58, voice(1.35, 178, "a", 0.75, (0.72, 1.0, 0.84)), 0.50, -0.05, 0.6)
put(a0 + 0.59, voice(1.30, 89.5, "a", 0.9, (0.72, 1.0, 0.84)), 0.22, 0.05, 0.6)
crowd(a0 + 1.05, 1.5, 34, 0.6, spread=0.18)
riser(a0 + 1.2, 1.2, 0.30)


def gallop(a, b, g=1.0, up=0):
    """The drums of the charge, with low strings that saw."""
    st = 0.1625
    for i in range(int((b - a) / st + 0.01)):
        x = a + i * st
        if i % 8 in (0, 3, 6):
            hall(x, 31 + up, 0.85 * g)
        elif i % 2 == 0:
            hall(x, 38 + up, 0.40 * g, 0.7)
        else:
            put(x, drum(45 + up, 0.5), 0.13 * g, 0.4, 0.4, mus)
        strings(x, st * 0.95, ((38, 50), (38, 50), (41, 53), (38, 50), (43, 55), (41, 53), (40, 52), (37, 49))[i % 8] if up == 0 else (38 + up, 50 + up), 0.42 * g, 0.012, 0.03, 2600)


# 4-5 the charge
a0, a1, a2 = G["charge"], G["side"], G["clash"]
sub(a0, 1.8, (80, 30), 0.7)
hit = a2 + T.HIT
gallop(a0, hit - 0.12, 1.0)
for k, (x, m) in enumerate(((0, 50), (0.65, 53), (1.3, 52), (1.95, 57), (2.6, 58), (3.25, 57), (3.9, 62), (4.55, 65))):
    if a0 + x < hit - 0.2:
        brass(a0 + x, 0.66, (m, m - 12, m - 5), 0.62 + 0.03 * k)
        choir(a0 + x, 0.75, (m, m + 7 if k % 2 == 0 else m + 3), 0.42, 0.08, 0.2, "a")
crowd(a0 - 0.1, 2.4, 40, 0.58, spread=0.6)
crowd(a1 - 0.3, 1.9, 40, 0.58, spread=0.4)
crowd(a2 - 0.2, 0.95, 20, 0.7, spread=0.08)
for q in range(170):
    x = a0 + rng.uniform(0, hit - a0)
    boot(x, rng.uniform(0.05, 0.22), rng.uniform(-0.9, 0.9))
for q in range(24):
    mail(a0 + q * 0.23, 0.2, 0.05, rng.uniform(-0.8, 0.8))
riser(hit - 1.1, 1.05, 0.38)

# 6 the clash: everything stops, then rings
sub(hit, 2.4, (95, 27), 1.15)
for p in (-0.3, 0.3):
    put(hit, wood(), 0.80, p, 0.6)
put(hit, steel(980, 2.2), 0.34, 0.1, 0.9)
hall(hit, 28, 1.2)
z = tt(1.3)
put(hit + 0.05, np.sin(2 * np.pi * 3150 * z) * np.exp(-z / 0.5), 0.035, 0, 0.2)
put(hit + 0.1, lp(voice(1.25, 72, "a", 0.9, (1, 0.9, 0.7)), 900), 0.34, 0, 0.8)
crowd(hit + 0.15, 1.2, 14, 0.30, 55, 90, 0.1)

# 7-9 the duel
a0 = G["duel1"]
strings(a0, 7.0, (38, 45), 0.40, 0.1, 0.3, 1100)
for (tb, who), (_, p) in zip(T.BLOWS, T.contacts()):
    x = a0 + tb
    put(x - 0.24, swing(0.28), 0.50, -0.4 if who == 0 else 0.4, 0.2)
    put(x, steel(rng.uniform(1250, 1750), 1.7), 0.50, p[0], 0.6)
    put(x, wood(0.4), 0.18, p[0], 0.4)
    put(x + 0.08, scrape(0.30), 0.13, p[0], 0.5)
    sub(x, 0.8, (90, 38), 0.42)
    put(x - 0.12, voice(0.32, 118 if who == 0 else 98, "a", 0.8, (1.0, 1.05, 0.7)), 0.24, -0.3 if who == 0 else 0.3, 0.3)
    put(x + 0.55, bp(ns(0.4), 500, 2600) * np.sin(np.pi * tt(0.4) / 0.4) ** 2, 0.09, 0, 0.1)
beat = 0.325
for i in range(int(7.0 / beat)):
    x = a0 + i * beat
    hall(x, 31 if i % 4 == 0 else (36 if i % 4 == 2 else 41), 0.62 if i % 2 == 0 else 0.22, 0.8)
for k, m in enumerate((50, 51, 50, 48, 53)):
    brass(a0 + 0.2 + 1.3 * k, 1.15, (m, m - 12), 0.38, 0.2)
for q in range(46):  # the others, around
    x = a0 + rng.uniform(0, 9.4)
    p = rng.choice([-1, 1]) * rng.uniform(0.4, 0.95)
    k = rng.integers(3)
    s = steel(rng.uniform(1000, 2600), 0.9) if k == 0 else wood(0.5) if k == 1 else voice(rng.uniform(0.3, 0.8), rng.uniform(95, 200), "a", 0.8)
    put(x, lp(s, 3800), rng.uniform(0.05, 0.14), p, 0.8)
    boot(x + 0.1, 0.12, p)

# 10 the middle of it
a0 = G["melee"]
gallop(a0, a0 + 2.44, 1.05)
for k, m in enumerate((57, 58, 60, 62)):
    brass(a0 + 0.65 * k, 0.66, (m, m - 12, m - 7), 0.68)
    choir(a0 + 0.65 * k, 0.75, (m, m + 3), 0.45, 0.08, 0.2, "a")
crowd(a0, 2.5, 34, 0.55, spread=0.8)
for x, p in ((0.3, -0.2), (0.72, 0.3), (1.1, -0.5), (1.45, 0.1), (1.9, 0.5), (2.2, -0.1)):
    put(a0 + x, steel(rng.uniform(1100, 2100), 1.2), 0.32, p, 0.6)
    put(a0 + x + 0.13, wood(0.5), 0.30, -p, 0.5)
    put(a0 + x - 0.2, swing(), 0.25, p, 0.2)
riser(G["end"] - 1.0, 0.95, 0.28)

# 11 the light
a0 = G["end"]
sub(a0, 3.0, (70, 29), 0.7)
hall(a0, 26, 1.1)
strings(a0, 4.6, (38, 45, 50, 54, 57, 62), 0.85, 0.7, 0.9, 3400)
choir(a0 + 0.1, 4.5, (50, 57, 62, 66), 0.70, 0.6, 1.0, "a")
for x, m in ((0.9, 62), (1.5, 64), (1.9, 66), (2.5, 69)):
    brass(a0 + x, 0.75 if x < 2.5 else 1.9, (m, m - 12, m - 5), 0.52, 0.1, 0.4 if x < 2.5 else 0.9)
put(a0 + 0.65, scrape(0.7, 3000, 11000), 0.12, 0.1, 0.8)
put(a0 + 1.3, voice(1.0, 165, "a", 0.6, (0.75, 1.0, 0.85)), 0.26, 0, 0.8)
crowd(a0 + 1.75, 2.0, 44, 0.85, spread=0.35)
crowd(a0 + 2.9, 1.5, 30, 0.6, spread=0.25)
for x in (1.5, 2.0, 2.5, 3.0, 3.5):
    hall(a0 + x, 31, 0.7)

# a wide valley
z = tt(2.6)
ir = np.stack([bp(rng.standard_normal(len(z)), 120, 5200) * np.exp(-z / 0.55) for _ in range(2)], 1)
ir[: int(0.018 * SR)] = 0
ir /= np.sqrt((ir**2).sum(0))
rev = np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in range(2)], 1)
fx = dry + 0.55 * rev
m = mus / np.sqrt((mus**2).mean()) * 0.105
e = np.sqrt((dry**2).mean())
fx = fx / e * 0.105
# the music steps aside for the loudest hits
k = lp(np.abs(fx).max(1), 6)
m *= (1 - 0.38 * np.clip(k / (np.percentile(k, 99) + 1e-9), 0, 1))[:, None]
mix = m + fx
mix = sosfiltfilt(butter(2, 26, "high", fs=SR, output="sos"), mix, axis=0)
mix = np.tanh(mix * 2.0) / 1.12
fade = np.interp(np.arange(N) / SR, (0, 0.05, END - 0.9, END), (0, 1, 1, 0))
mix *= fade[:, None]
OUT = pathlib.Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
sf.write(OUT / "mix.wav", mix * 0.86 / np.abs(mix).max(), SR)
print("mix", round(END, 2), "s")
for n, d in T.PLAN:
    i = int(G[n] * SR)
    s = slice(i, i + int(d * SR))
    print(n, *(round(20 * np.log10(np.sqrt((q[s] ** 2).mean()) + 1e-9), 1) for q in (m, fx, mix)))
