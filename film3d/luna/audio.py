"""Score and sound effects of "100 días solo en la Luna": a lazy waltz with a theremin, on the shot list of the picture."""

import pathlib
import sys

import numpy as np

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
import film3d.lib.score as Q  # noqa: E402
from film3d.lib.score import *  # noqa: E402,F403
from film3d.lib.score import F, M, SR, bang, boom, bp, buzz, celesta, clank, creak, env, grit, heart, horn, hz, knock, noise, piano, pizz, pop, props, rattle, shaped, snare, splash, squeak, strings, tick, timp, tone, upright, whoosh, zap  # noqa: E402

PAD = [0.40, 0.34, 0.42, 0.36, 0.44, 0.40, 0.42, 0.44, 0.40, 0.36, 0.95]
OUT = sys.argv[1] if len(sys.argv) > 1 else H
T, TOTAL = Q.begin(H, PAD, 31)
t = T + [TOTAL]
B = 0.30  # a beat of the waltz
CH = ((41, (60, 65, 69)), (45, (60, 64, 69)), (46, (58, 62, 65)), (43, (58, 62, 67)), (41, (60, 65, 69)), (50, (57, 62, 65)), (43, (59, 62, 65)), (48, (58, 60, 64)))
TUNE = ((72, 2), (77, 1), (81, 3), (79, 1), (77, 1), (74, 1), (72, 3), (69, 2), (72, 1), (77, 2), (74, 1), (71, 2), (74, 1), (72, 3))


def theremin(ms, g=1.0, glide=0.07):
    """(midi, seconds)...: one voice that slides from note to note."""
    d = sum(x for _, x in ms)
    n = int(d * SR)
    tt = np.arange(n) / SR
    f, a = np.zeros(n), 0.0
    for m, x in ms:
        f[int(a * SR) :] = m
        a += x
    w = int(glide * SR)
    f = np.convolve(np.pad(f, w, mode="edge"), np.ones(w) / w, "same")[w:-w]
    ph = 2 * np.pi * np.cumsum(440 * 2 ** ((f - 69) / 12) * (1 + 0.009 * np.sin(2 * np.pi * 5.8 * tt) * np.minimum(1, tt / 0.3))) / SR
    s = np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.10 * np.sin(3 * ph)
    return g * s * np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / 0.10)


def waltz(a, b, g=1.0, k0=0, tune=True, up=0, bt=B, soft=False):
    k, x = k0 * 3, a
    while x < b - 0.05:
        r, c = CH[(k // 3) % 8]
        if k % 3 == 0:
            M(x, upright(r + up, min(0.5, b - x + 0.1)), 0.60 * g)
        else:
            for m in c:
                M(x, (piano if soft else pizz)(m + up) if not soft else piano(m + up, min(0.7, b - x + 0.3)), (0.055 if soft else 0.11) * g, 0.25)
            if not soft:
                M(x, bp(noise(0.05), 5000, 13000) * env(int(0.05 * SR), 0.0005, 0.010), 0.07 * g, -0.3)
        k += 1
        x += bt
    if tune:
        seq, x, i, n = [], a, 0, 0
        while n < k0 * 3:
            n += TUNE[i % len(TUNE)][1]
            i += 1
        while x < b - 0.12:
            m, q = TUNE[i % len(TUNE)]
            d = min(q * bt, b - x)
            seq.append((m + up, d))
            x += d
            i += 1
        M(a, theremin(seq), 0.15 * g, -0.1)


def engine(a, d, pts, g=0.6):
    n = int(d * SR)
    tt = np.arange(n) / SR
    s = bp(noise(d), 40, 520) * 2.2 + bp(noise(d), 500, 3800) * 0.35 * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * tt)) + 0.5 * np.sin(2 * np.pi * np.cumsum(38 + 6 * np.sin(9 * tt)) / SR)
    F(a, shaped(s, *pts), g)


def vac(a, d, f=92, g=0.12, pan=0.0):  # the robot: a small motor and two brushes
    n = int(d * SR)
    tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * tt * (1 + 0.004 * np.sin(2 * np.pi * 3 * tt))) / k for k in (1, 2, 3, 5)) * 0.5 + bp(noise(d), 1200, 6000) * (0.45 + 0.35 * np.sin(2 * np.pi * 7.5 * tt))
    F(a, s * np.minimum(1, tt / 0.08) * np.minimum(1, (d - tt) / 0.08), g, pan)


def chirp(at, ms, dt=0.085, g=0.13, pan=0.2):  # what the robot says
    for i, m in enumerate(ms):
        n = int(dt * 1.1 * SR)
        tt = np.arange(n) / SR
        f = hz(m) * (1 + 0.10 * tt / dt)
        s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.35 + np.sin(2 * np.pi * np.cumsum(f) / SR)
        F(at + dt * i, bp(s, 300, 5000) * np.sin(np.pi * tt / (dt * 1.1)) ** 0.6, g, pan)


def breath(at, d=0.9, g=0.06):  # inside a helmet you hear yourself
    n = int(d * SR)
    F(at, bp(noise(d), 500, 2300) * np.sin(np.pi * np.arange(n) / n) ** 2, g)


def slide(at, a, b, d, g=0.2):
    n = int(d * SR)
    tt = np.arange(n) / SR
    F(at, np.sin(2 * np.pi * np.cumsum(hz(a + (b - a) * tt / d)) / SR) * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.06), g)


def boing(at, m=50, g=0.4, d=0.5):
    n = int(d * SR)
    tt = np.arange(n) / SR
    F(at, np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + 0.5 * np.exp(-tt / 0.1) * np.sin(2 * np.pi * 11 * tt))) / SR) * np.exp(-tt / 0.16), g)


def chord(at, ms, g=0.25, d=0.9, step=0.05):
    for i, m in enumerate(ms):
        M(at + step * i, celesta(m), g)
    M(at, strings(ms, d, 0.05, 0.4), 0.5 * g)


# --- 0: the rocket goes without him
a = t[0]
waltz(a, a + 0.72, 0.8, 0)
F(a + 0.28, tick(3200), 0.35, -0.2)
F(a + 0.33, tick(2300), 0.30, -0.2)
engine(a + 0.30, 2.6, ((0, 0), (0.25, 0.8), (0.9, 1), (1.7, 0.8), (2.6, 0)), 0.75)
M(a + 0.88, strings((68, 69, 74), 0.30, 0.02, 0.1, 5000), 0.55)
M(a + 0.88, timp(29), 0.6)
F(a + 1.02, whoosh(0.30, 400, 3000), 0.30)
for i in range(6):
    M(a + 1.36 + 0.125 * i, pizz(65 + i * 2 - (i % 2)), 0.30)
boing(a + 1.40, 45, 0.35)
slide(a + 1.40, 62, 86, 1.2, 0.10)
F(a + 2.12, whoosh(0.28, 400, 3000), 0.28)
for i, m in enumerate((65, 64, 63, 60)):
    M(a + 2.42 + 0.19 * i, horn((m - 12, m), 0.20 if i < 3 else 0.42), 0.9)
# --- 1: home, sweet home
a = t[1]
F(a, bp(noise(0.5), 1500, 9000) * np.exp(-np.arange(int(0.5 * SR)) / SR / 0.13), 0.35)
clank(a + 0.05, 300, 0.25, 0.4)
waltz(a + 0.10, a + 2.40, 0.95, 0)
squeak(a + 1.78, 84, 0.10)
F(a + 1.92, bp(noise(0.14), 1800, 9000) * env(int(0.14 * SR), 0.0008, 0.03), 0.45)
pop(a + 2.02, 60, 0.5)
F(a + 2.0, tone(1900, 0.2, ((1, 1), (2.4, 0.5)), a=0.0005, d=0.04), 0.25)
for i, m in enumerate((77, 81, 84, 89)):
    M(a + 2.12 + 0.07 * i, celesta(m), 0.26)
for i, m in enumerate((58, 57, 56, 53)):  # wah, wah, wah, waaah
    M(a + 2.52 + 0.17 * i, horn((m - 12, m), 0.17 if i < 3 else 0.5), 0.95)
# --- 2: a little jump
a, c = t[2], 1.42
M(a + 0.06, snare(0.3), 0.12)
creak_ = creak(0.30)
F(a + 0.10, creak_, 0.20)
boing(a + 0.42, 43, 0.6, 0.6)
F(a + 0.42, whoosh(0.8, 200, 2400), 0.35)
slide(a + 0.44, 53, 89, 1.0, 0.16)
for i in range(9):
    M(a + 0.46 + 0.105 * i, celesta((65, 69, 72, 77, 81, 84, 89, 93, 96)[i]), 0.22)
waltz(a + c, t[3], 0.8, 4, up=0, soft=True)
breath(a + c + 0.05)
for i, q in enumerate((2.05, 2.45, 2.85)):  # the spoon knocks on the glass
    F(a + q, tone(1420, 0.4, ((1, 1), (2.32, 0.6), (4.25, 0.35)), a=0.0004, d=0.09) + 0.6 * tone(210, 0.4, d=0.04), 0.42)
M(a + 3.02, piano(53, 0.9), 0.4)
# --- 3: excuse me, your foot
a, c = t[3], 2.35
vac(a, 0.72, 96, 0.17, 0.4)
vac(a + 0.82, 0.24, 104, 0.15, 0.2)
vac(a + 1.62, 0.74, 100, 0.18)
waltz(a, a + 0.70, 0.8, 0, tune=False)
for q, g in ((0.74, 0.7), (1.10, 0.8)):
    knock(a + q, g)
    M(a + q, timp(36), 0.4)
chirp(a + 0.84, (72, 70), 0.09, 0.16)
chirp(a + 1.18, (74, 77, 72, 79), 0.075, 0.17)
F(a + 1.40, creak(0.2), 0.12)
waltz(a + 1.62, a + c, 0.9, 2, tune=False)
vac(a + c, t[4] - a - c, 92, 0.18)
waltz(a + c, t[4], 1.05, 0, up=5)
for i, m in enumerate((77, 81, 84, 89)):
    M(a + c + 0.08 * i, celesta(m), 0.24)
# --- 4: a very long shot
a = t[4]
for i in range(5):
    M(a + 0.10 + 0.13 * i, snare(0.07), 0.08 + 0.04 * i)
F(a + 0.66, whoosh(0.18, 400, 3000), 0.3)
bang(a + 0.80, 0.55, 0.4)
F(a + 0.80, tone(105, 0.3, ((1, 1), (1.8, 0.4)), a=0.0006, d=0.06), 0.8)
slide(a + 0.84, 60, 98, 0.85, 0.15)
F(a + 0.84, whoosh(0.7, 500, 5000), 0.3)
M(a + 0.80, horn((53, 60, 65, 69), 0.35), 1.0)
for i in range(6):  # tick, tock... where is it?
    M(a + 1.22 + 0.17 * i, pizz((60, 57)[i % 2]), 0.22)
    F(a + 1.22 + 0.17 * i, tick((2100, 1700)[i % 2]), 0.14)
slide(a + 1.95, 96, 67, 0.54, 0.14)
F(a + 2.50, tone(150, 0.3, ((1, 1), (1.7, 0.5)), a=0.0005, d=0.05), 0.9)
F(a + 2.50, tone(1180, 0.7, ((1, 1), (2.32, 0.6), (4.25, 0.35)), a=0.0004, d=0.16), 0.5)
M(a + 2.50, timp(41), 0.7)
for i in range(6):
    M(a + 2.62 + 0.07 * i, celesta((89, 93, 96, 93, 89, 84)[i]), 0.18)
chirp(a + 2.95, (81, 84, 88, 84, 88), 0.075, 0.17)
waltz(a + 3.02, t[5], 0.9, 0, tune=False)
# --- 5: the long night
a = t[5]
M(a, strings((41, 48, 53, 56), 2.3, 0.4, 0.6, 1300), 0.6)
F(a, bp(noise(2.4), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.6 * np.arange(int(2.4 * SR)) / SR)), 0.10)
x = a + 0.10
while x < a + 2.05:  # his teeth
    F(x, tick(2900 if int(x * 100) % 2 else 2500), 0.12)
    x += 0.062
for i, m in enumerate((77, 72, 68, 65)):
    M(a + 0.15 + 0.30 * i, celesta(m), 0.20)
vac(a + 1.30, 0.75, 84, 0.12, -0.3)
chirp(a + 2.06, (72, 76, 79), 0.09, 0.14, -0.2)
F(a + 2.15, bp(noise(0.9), 300, 2200) * np.linspace(0, 1, int(0.9 * SR)) * np.linspace(1, 0.2, int(0.9 * SR)), 0.14)
waltz(a + 2.25, t[6], 1.0, 0, soft=True)
M(a + 2.25, strings((53, 57, 60, 65), t[6] - a - 2.25, 0.4, 0.3, 2200), 0.55)
# --- 6: S, O, S... and nothing
a = t[6]
for i in range(6):
    F(a + 0.02 + 0.12 * i, bp(noise(0.12), 500, 4200) * np.sin(np.linspace(0, np.pi, int(0.12 * SR))), 0.30)
    grit(a + 0.05 + 0.12 * i, 0.2, 0.07)
M(a + 0.95, horn((53, 60, 65, 69), 0.40), 1.1)
for i, m in enumerate((77, 81, 84)):
    M(a + 0.95 + 0.06 * i, celesta(m), 0.3)
vac(a + 0.55, t[7] - a - 0.70, 98, 0.20)
waltz(a + 1.20, t[7] - 0.55, 1.05, 0)
for i, m in enumerate((62, 61, 60)):
    M(t[7] - 0.55 + 0.16 * i, horn((m - 12, m), 0.17), 0.8)
# --- 7: let us draw
a, c = t[7], 1.30
vac(a, c, 118, 0.22)
F(a, whoosh(1.2, 300, 3200), 0.30)
waltz(a, a + c, 1.15, 0, up=5, bt=0.15)
for i in range(8):
    M(a + 0.15 * i, snare(0.06), 0.07 + 0.02 * (i % 2))
M(a + c, strings((53, 60, 65, 69, 72), t[8] - a - c + 0.2, 0.08, 0.3, 4200), 0.9)
M(a + c, timp(41), 0.7)
M(a + c, theremin([(77, 0.45), (81, 0.45), (84, t[8] - a - c - 0.8)]), 0.18)
vac(a + c, t[8] - a - c, 70, 0.07)
# --- 8: somebody looks up
a, c = t[8], 1.30
for i in range(12):  # crickets
    for k in range(3):
        F(a + 0.02 + 0.21 * i + 0.022 * k, tone(4300, 0.018, a=0.002, d=0.006), 0.07, 0.6 * (-1) ** i)
for i, m in enumerate((72, 77, 81, 79)):
    M(a + 0.10 + 0.27 * i, celesta(m), 0.30)
M(a, strings((53, 57, 60), 1.3, 0.3, 0.3, 1500), 0.35)
F(a + 0.62, tone(880, 0.25, d=0.05), 0.12)
F(a + c - 0.05, whoosh(0.16, 900, 6000), 0.3)
F(a + c, tick(1500), 0.4)
M(a + c, strings((56, 60, 65, 68), t[9] - a - c, 0.05, 0.3, 3000), 0.8)
for i, m in enumerate((80, 77, 72, 68)):
    M(a + c + 0.05 + 0.24 * i, celesta(m), 0.32)
# --- 9: they are here!... and a door
a, c = t[9], 1.75
engine(a, 1.6, ((0, 0.7), (0.6, 1), (1.2, 0.8), (1.6, 0)), 0.70)
bang(a + 1.26, 0.5, 0.6)
waltz(a + 0.05, a + c, 1.1, 0, up=5)
M(a, horn((53, 57, 60, 65), 0.5), 1.1)
chirp(a + 0.75, (84, 88, 91, 88, 91), 0.07, 0.13)
b = a + c
vac(b, 0.86, 100, 0.20)
M(b, strings((41, 47, 53), t[10] - b, 0.3, 0.3, 1200), 0.55)
for i in range(3):
    M(b + 0.10 + 0.25 * i, pizz(53 - i), 0.26)
clank(b + 0.86, 210, 0.75, 1.2)
bang(b + 0.86, 0.6)
chirp(b + 1.00, (72, 79, 86), 0.10, 0.15, -0.3)
F(b + 0.98, tone(415, t[10] - b - 0.98, ((1, 1), (1.505, 0.6), (2.01, 0.3)), a=0.4, d=0.9), 0.16)
M(b + 1.0, theremin([(68, 0.35), (74, t[10] - b - 1.35)]), 0.20)
# --- 10: which one?
a = t[10]
M(a, strings((41, 47, 53, 56), 2.2, 0.2, 0.2, 1300), 0.5)
heart(a + 0.30, 0.5)
heart(a + 0.85, 0.6)
for i, q in enumerate((1.42, 1.66, 1.90)):
    knock(a + q, 1.1)
    clank(a + q, 190, 0.5, 0.5)
    M(a + q, timp(29 + i), 0.6)
chirp(a + 1.50, (88, 84, 90), 0.06, 0.13, -0.4)
F(a + 2.05, bp(noise(0.05), 900, 6000) * env(int(0.05 * SR), 0.001, 0.02), 0.2)
engine(a + 2.05, TOTAL - a - 2.05, ((0, 0), (0.35, 0.8), (TOTAL - a - 2.05, 0.9)), 0.55)
M(a + 2.12, horn((53, 59, 65, 68), TOTAL - a - 2.12), 1.1)
for i, m in enumerate((65, 68, 71, 77)):
    M(a + 2.14 + 0.09 * i, celesta(m), 0.3)
_ = (boom, buzz, props, rattle, splash, zap)
Q.mixdown(H, OUT, T)
