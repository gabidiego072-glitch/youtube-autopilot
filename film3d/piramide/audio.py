"""Score and sound effects of "100 días atrapado en una pirámide": plucked strings and a frame drum in a desert scale, the
shuffle of two bandaged feet, and a snore for two, on the shot list of the picture."""

import pathlib
import sys

import numpy as np

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
import film3d.lib.score as Q  # noqa: E402
from film3d.lib.score import F, M, SR, bang, boom, bp, brass, celesta, clank, env, flap, guitar, hat, heart, horn, noise, pizz, pop, rubble, rush, squeak, squeeze, strings, timp, tone, upright, whoosh  # noqa: E402,E501

PAD = [0.60, 1.00, 1.35, 2.00, 1.10, 1.60, 1.70, 2.10]
OUT = sys.argv[1] if len(sys.argv) > 1 else H
T, TOTAL = Q.begin(H, PAD, 53)
t = T + [TOTAL]
E = 0.158
TUNE = (62, 0, 63, 66, 67, 0, 66, 63, 69, 0, 70, 69, 67, 66, 63, 0, 62, 63, 66, 0, 63, 62, 60, 0, 62, 0, 0, 69, 0, 67, 66, 63)
JOY = (74, 0, 78, 79, 81, 0, 79, 78, 76, 0, 78, 74, 71, 0, 74, 0, 74, 76, 78, 0, 81, 83, 81, 0, 79, 78, 76, 78, 74, 0, 0, 0)


def drum(at, lo=True, g=0.5):  # a frame drum: the middle, or the rim
    if lo:
        n = int(0.28 * SR)
        k = np.arange(n) / SR
        F(at, np.sin(2 * np.pi * (78 * k + 2.2 * (1 - np.exp(-k * 34)))) * env(n, 0.002, 0.09), g)
    else:
        n = int(0.07 * SR)
        F(at, (tone(540, 0.07, ((1, 1), (1.9, 0.5)), a=0.001, d=0.02) + 0.9 * bp(noise(0.07), 1800, 6000)[:n] * env(n, 0.001, 0.014)), g * 0.5)


def groove(a, b, g=1.0, tune=TUNE, lead="oud", root=50, run=False):
    i, x = 0, a
    while x < b - 0.05:
        k, d = i % 8, b - x + 0.05
        if k in (0, 3, 6):
            drum(x, True, 0.55 * g)
            M(x, upright(root - 12 + (7 if k == 6 else 0), min(0.3, d)), 0.55 * g)
        elif k in (2, 4, 7) or run:
            drum(x, False, 0.42 * g)
        if run:
            M(x, hat(0.03), 0.09 * g)
        n = tune[i % len(tune)]
        if n and lead:
            M(x, guitar(n, min(0.4, d)) if lead == "oud" else pizz(n), (0.46 if lead == "oud" else 0.5) * g)
            if lead == "oud" and i % 4 == 0:
                M(x + E / 2, guitar(n, min(0.2, d)), 0.24 * g)
        x += E
        i += 1


def fire(a, b, g=0.05):
    n = int((b - a) * SR)
    x = bp(noise(b - a), 250, 1800)[:n]
    k = np.arange(n) / SR
    c = (Q.rng.random(n) < 14 / SR) * 1.0
    c = np.convolve(c, np.exp(-np.arange(300) / 40), "same") * bp(noise(b - a), 1500, 7000)[:n] * 5
    F(a, (x * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * k) * np.sin(2 * np.pi * 1.3 * k)) + c) * np.minimum(1, np.minimum(k, k[::-1]) / 0.06), g)


def shuffle(at, g=0.25, d=0.2):  # bandaged feet
    n = int(d * SR)
    F(at, bp(noise(d), 350, 2600)[:n] * np.sin(np.pi * np.arange(n) / n) ** 1.5, g)


def stone(at, d, g=0.5, f=60):  # a heavy slab drags
    n = int(d * SR)
    k = np.arange(n) / SR
    x = bp(noise(d), f, 420)[:n] * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 23 * k))) + 0.25 * bp(noise(d), 900, 3000)[:n]
    F(at, x * np.minimum(1, np.minimum(k, k[::-1]) / 0.05), g)


def moan(at, ms, d=0.8, g=0.16):  # "uuuh?": a sad, small ghost
    n = int(d * SR)
    k = np.arange(n) / SR
    f = 440 * 2 ** ((np.interp(k, np.linspace(0, d, len(ms)), ms) - 69) / 12) * (1 + 0.018 * np.sin(2 * np.pi * 5.5 * k))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph) + 0.05 * bp(noise(d), 500, 1800)[:n]
    F(at, x * np.sin(np.pi * k / d) ** 0.6, g)


def snore(at, g=0.2, f=70):
    n = int(0.55 * SR)
    k = np.arange(n) / SR
    F(at, (bp(noise(0.55), 120, 900)[:n] * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 27 * k)))) * np.sin(np.pi * k / 0.55) ** 1.2, g * 1.6)
    M(at + 0.62, squeeze([f + 12], 0.3), g * 0.35)


def cloth(at, d=0.35, g=0.4):
    F(at, whoosh(d, 500, 3800), g)


# --- 0: run!
a, c = t[0], 2.35
M(a, horn((38, 45, 50, 51), 0.5), 1.0)
M(a, timp(38), 0.7)
groove(a + 0.02, t[1] - 0.05, 1.0, run=True)
fire(a, t[1], 0.09)
for i in range(13):  # your boots, and the bandages behind
    F(a + 0.06 + 0.172 * i, bp(noise(0.07), 200, 1500) * env(int(0.07 * SR), 0.001, 0.02), 0.45)
for i in range(7):
    shuffle(a + 0.10 + 0.31 * i, 0.28)
moan(a + 0.55, (62, 67, 66, 63), 0.9, 0.17)
squeak(a + 0.30, 99, 0.08)
squeak(a + 1.75, 102, 0.12)
b = a + c
M(b, strings((62, 63, 69), t[1] - b, 0.1, 0.1, 3600), 0.45)
cloth(b - 0.05, 0.3, 0.4)
moan(b + 0.15, (67, 72, 70), 0.9, 0.24)
for i in range(5):
    shuffle(b + 0.05 + 0.3 * i, 0.3)
# --- 1: the door
a = t[1]
stone(a, 0.42, 0.9, 50)
F(a, whoosh(0.42, 200, 2500), 0.5)
boom(a + 0.42, 1.0)
bang(a + 0.42, 0.9)
M(a + 0.42, horn((38, 44, 50, 54), 0.7), 1.2)
rubble(a + 0.45, 0.8, 0.35)
for i in range(4):
    F(a + 0.06 + 0.15 * i, bp(noise(0.07), 200, 1500) * env(int(0.07 * SR), 0.001, 0.02), 0.4)
for i in range(9):  # push... push
    shuffle(a + 1.0 + 0.217 * i, 0.38, 0.17)
    M(a + 1.0 + 0.16 * i, pizz(50 + (0, 1, 4, 5, 7, 8, 11, 12, 13)[i]), 0.45)
squeak(a + 1.35, 97, 0.10)
squeak(a + 1.95, 98, 0.10)
for i, m in enumerate((66, 63, 62)):
    M(a + 2.48 + 0.2 * i, brass(m, 0.18), 0.75)
drum(a + 2.95, True, 0.6)
# --- 2: a blanket
a, w = t[2], 2.0
fire(a, t[3], 0.07)
for i in range(13):  # teeth
    F(a + 0.08 + 0.085 * i, tone(2300, 0.03, d=0.008), 0.11)
groove(a, a + w - 0.1, 0.62, lead="pizz")
pop(a + 1.32, 76, 0.4)
M(a + 1.32, celesta(86), 0.4)
M(a + 1.44, celesta(90), 0.4)
cloth(a + 1.55, 0.25, 0.25)
cloth(a + w - 0.12, 0.5, 0.6)
M(a + w, squeeze([62, 66, 69], 0.4), 0.8)
M(a + w + 0.02, celesta(93), 0.35)
stone(a + 2.55, 0.55, 0.55, 90)
M(a + 2.5, strings((50, 51, 57, 62), t[3] - a - 2.5, 0.5, 0.1, 2400), 0.55)
M(a + 3.05, horn((38, 45, 51), 0.6), 0.8)
for q in (3.22, 3.40):
    M(a + q, celesta(87), 0.28)
squeak(a + 3.25, 101, 0.14)
# --- 3: one two, one two
a, n = t[3], 1.72
fire(a, t[4], 0.09)
groove(a, a + n, 0.75, lead="pizz")
for i in range(6):
    F(a + 0.10 + 0.30 * i, bp(noise(0.06), 200, 1400) * env(int(0.06 * SR), 0.001, 0.018), 0.38)
    shuffle(a + 0.22 + 0.30 * i, 0.30)
F(a + n, whoosh(0.2, 600, 4000), 0.35)
pop(a + n + 0.14, 55, 0.5)
M(a + n + 0.14, brass(74, 0.1), 0.8)
M(a + n + 0.14, brass(75, 0.1), 0.6)
for q in (2.10, 2.40):
    F(a + q, tone(1900, 0.03, d=0.008), 0.12)
M(a + 2.38, celesta(91), 0.30)
M(a + 2.60, celesta(86), 0.25)
M(a + 2.66, pizz(57), 0.5)
M(a + 2.84, pizz(69), 0.5)
groove(a + 3.0, t[4] - 0.05, 0.7, lead="pizz")
for i in range(2):
    shuffle(a + 3.15 + 0.28 * i, 0.30)
# --- 4: got you
a = t[4]
fire(a, t[5], 0.06)
for i in range(6):
    shuffle(a + 0.05 + 0.27 * i, 0.3)
    M(a + 0.05 + 0.27 * i, timp(38 + i), 0.35 + 0.08 * i)
M(a, strings((50, 56, 62, 63), t[5] - a, 1.2, 0.08, 3600), 0.65)
M(a + 1.15, horn((38, 44, 51, 56), 0.8), 1.3)
moan(a + 1.10, (57, 64, 63), 0.9, 0.22)
for i in range(7):
    F(a + 1.3 + 0.12 * i, tone(2400, 0.03, d=0.008), 0.10)
for q in (1.5, 1.8, 2.1, 2.35):
    heart(a + q, 0.5)
# --- 5: oh
a = t[5]
cloth(a + 0.10, 0.3, 0.7)
pop(a + 0.24, 70, 0.5)
cloth(a + 0.55, 0.35, 0.35)
M(a + 0.72, squeeze([62, 66, 69], 0.5), 0.8)
fire(a, t[6], 0.05)
for i, m in enumerate((74, 78, 81, 78, 79, 78, 76, 78, 74)):  # a lullaby of its own
    M(a + 0.85 + 0.22 * i, celesta(m), 0.42)
M(a + 0.8, strings((50, 57, 62, 66), t[6] - a - 0.8, 0.5, 0.2, 2200), 0.5)
moan(a + 0.95, (69, 74, 73), 0.9, 0.15)
pop(a + 1.58, 79, 0.3)
# --- 6: room for two
a = t[6]
fire(a, t[7], 0.05)
for q in (0.18, 0.37, 0.56):
    F(a + q, bp(noise(0.06), 250, 1500) * env(int(0.06 * SR), 0.001, 0.02), 0.45)
F(a + 0.55, whoosh(0.4, 400, 2600), 0.4)
drum(a + 1.06, True, 0.7)
cloth(a + 1.14, 0.4, 0.55)
squeak(a + 1.40, 99, 0.10)
pop(a + 1.70, 81, 0.35)
for i, m in enumerate((74, 78, 81, 83, 81, 78, 79, 76, 78, 74, 69, 74)):
    M(a + 0.10 + 0.25 * i, celesta(m), 0.36)
M(a, strings((50, 57, 62, 66), t[7] - a, 0.4, 0.3, 2200), 0.5)
snore(a + 1.85, 0.24, 62)
snore(a + 2.62, 0.20, 55)
# --- 7: pull
a, c, p = t[7], 2.0, 0.98
fire(a, a + c, 0.05)
groove(a, a + p - 0.1, 0.6, lead="pizz")
squeak(a + 0.52, 98, 0.12)
F(a + 0.55, whoosh(0.3, 600, 4000), 0.3)
clank(a + 0.80, 1500, 0.35, 0.4)
stone(a + p, 0.75, 0.6, 70)
M(a + p + 0.05, strings((62, 66, 69, 74), 1.0, 0.7, 0.1, 5200), 0.7)
M(a + p + 0.78, horn((38, 45, 50, 54, 57), 0.5), 1.2)
b = a + c
groove(b + 0.05, TOTAL - 0.45, 0.95, JOY, run=True)
M(b, brass(74, 0.16), 0.9)
for i, m in enumerate((69, 68, 67, 66)):  # oh, come on
    M(b + 0.62 + 0.10 * i, brass(m, 0.10), 0.7)
pop(b + 1.06, 84, 0.45)
F(b + 1.02, whoosh(0.2, 900, 6000), 0.3)
M(b + 1.22, celesta(98), 0.4)
n_ = int(0.55 * SR)
k_ = np.arange(n_) / SR
F(b + 1.42, (np.sign(np.sin(2 * np.pi * np.cumsum(105 + 30 * np.sin(np.pi * k_ / 0.55)) / SR)) * 0.5 + bp(noise(0.55), 200, 1500)[:n_]) * np.sin(np.pi * k_ / 0.55), 0.20)  # the camel has an opinion
F(b, bp(noise(TOTAL - b), 200, 900)[: int((TOTAL - b) * SR)], 0.05)  # the wind of the desert
M(TOTAL - 0.42, squeeze([62, 66, 69, 74], 0.34), 1.0)
M(TOTAL - 0.42, upright(38, 0.4), 0.8)
M(TOTAL - 0.42, timp(38), 0.6)
_ = (rush, flap)
Q.mixdown(H, OUT, T)
