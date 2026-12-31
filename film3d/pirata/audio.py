"""Score and sound effects of "100 días de polizón en un barco pirata": a tarantella for guitar and squeezebox, and the wooden
leg of the captain (knock... knock... knock), on the shot list of the picture."""

import pathlib
import sys

import numpy as np

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
import film3d.lib.score as Q  # noqa: E402
from film3d.lib.score import F, M, SR, bang, bp, brass, celesta, clank, creak, drip, env, flap, guitar, hat, heart, horn, noise, pizz, pop, rush, splash, squeak, squeeze, strings, timp, tone, upright, whoosh  # noqa: E402,E501

PAD = [0.75, 1.15, 1.20, 1.25, 1.25, 1.45, 1.20, 1.70]
OUT = sys.argv[1] if len(sys.argv) > 1 else H
T, TOTAL = Q.begin(H, PAD, 47)
t = T + [TOTAL]
E = 0.165
AM = ((45, (60, 64, 69)), (45, (60, 64, 69)), (40, (59, 62, 68)), (45, (60, 64, 69)))  # Am Am E7 Am
TUNE = (69, 71, 72, 76, 0, 76, 77, 76, 74, 72, 0, 71, 71, 72, 74, 71, 0, 68, 69, 0, 72, 69, 0, 0)
CJ = ((48, (60, 64, 67)), (53, (60, 65, 69)), (55, (59, 62, 67)), (48, (60, 64, 67)))  # C F G C
JOY = (67, 72, 76, 79, 0, 76, 81, 79, 77, 76, 0, 72, 74, 76, 77, 74, 0, 71, 72, 0, 76, 72, 0, 0)


def dance(a, b, g=1.0, ch=AM, tune=TUNE, lead=True, soft=False, i0=0):
    i, x = i0, a
    while x < b - 0.05:
        root, c = ch[(i // 6) % 4]
        k, d = i % 6, b - x + 0.05
        if k in (0, 3):
            M(x, upright(root - 12 + (7 if k else 0), min(0.32, d)), 0.6 * g)
        else:
            for n in c:
                M(x, guitar(n, min(0.16, d)), 0.13 * g)
            if not soft:
                M(x, hat(0.03), 0.10 * g)
        n = tune[i % 24]
        if lead and n:
            M(x, pizz(n) if soft else squeeze([n], min(0.24, d)), (0.55 if soft else 0.80) * g)
        x += E
        i += 1


def waves(a, b, g=0.2, f=(150, 1400)):
    x = bp(noise(b - a), *f)[: int((b - a) * SR)]
    w = 0.6 + 0.4 * np.sin(np.arange(len(x)) / SR * 2 * np.pi * 0.35)
    e = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (0.06 * SR))
    F(a, x * w * e, g)


def leg(at, g=0.6, pan=0.0):  # a wooden leg on a wooden deck
    n = int(0.16 * SR)
    F(at, tone(196, 0.16, ((1, 1), (2.7, 0.6), (5.1, 0.25)), a=0.001, d=0.045) + 0.7 * bp(noise(0.16), 300, 2200)[:n] * env(n, 0.001, 0.02), g, pan)


def hull(a, b, g=0.10):  # the ship complains
    x = a + 0.3
    while x < b - 0.6:
        F(x, creak(0.5), g)
        x += 1.35


def rasp(at, d=0.35, g=0.4, f=1500):  # "rrraaa!"
    n = int(d * SR)
    k = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.35 * np.sin(np.pi * k / d)) * (1 + 0.10 * np.sin(2 * np.pi * 62 * k))) / SR
    x = np.sign(np.sin(ph)) * 0.4 + np.sin(ph * 0.5) * 0.4 + 0.5 * bp(noise(d), 1200, 5200)[:n]
    F(at, x * (0.55 + 0.45 * np.sin(2 * np.pi * 34 * k)) * np.sin(np.pi * np.minimum(1, k / d)) ** 0.4, g)


def slide(at, a, b, d, g=0.2):
    n = int(d * SR)
    f = np.geomspace(a, b, n)
    F(at, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (0.01 * SR)), g)


# --- 0: somebody walks by, and somebody looks at you
a, c = t[0], 2.35
waves(a, t[1], 0.13, (100, 700))
hull(a, t[1])
M(a, horn((33, 40, 45, 52), 0.5), 0.9)
M(a, timp(33), 0.5)
for i in range(5):
    leg(a + 0.10 + 0.42 * i, 0.75 - 0.07 * i, 0.6 - 0.3 * i)
dance(a + 0.05, a + c - 0.1, 0.85, soft=True)
squeak(a + 0.55, 99, 0.10)
b = a + c
F(b + 0.10, creak(0.35), 0.35)
pop(b + 0.20, 62, 0.35)
M(b, strings((57, 63, 69), t[1] - b, 0.2, 0.1, 2400), 0.35)
for i, q in enumerate((0.95, 1.22)):  # blink, blink
    M(b + q, celesta(93 + 2 * i), 0.35)
M(b + 0.64, brass(75, 0.12), 0.8)
M(b + 0.64, brass(74, 0.12), 0.6)
# --- 1: the plank
a, c = t[1], 1.80
waves(a, t[2], 0.24)
dance(a, a + c - 0.05, 1.0)
for q in (0.93, 2.26):
    clank(a + q, 2100, 0.22, 0.3)
    F(a + q - 0.10, whoosh(0.22, 900, 5000), 0.35)
    slide(a + q + 0.06, 500, 1100, 0.16, 0.14)
for i in range(7):
    F(a + 0.15 + 0.45 * i, creak(0.16), 0.10)
b = a + c
for i in range(8):  # two notes everybody knows are not ours: a low, limping ostinato instead
    M(b + 0.18 * i, pizz((45, 48, 51, 48)[i % 4]), 0.55)
M(b, strings((57, 60, 63, 66), t[2] - b, 0.5, 0.1, 3000), 0.40)
splash(b + 0.25, 0.22, 0.6)
splash(b + 0.95, 0.22, 0.6)
# --- 2: dinner for two
a, w = t[2], 1.55
waves(a, t[3], 0.09, (100, 700))
hull(a, t[3], 0.06)
dance(a, a + w - 0.05, 0.9, soft=True)
F(a + 0.30, creak(0.3), 0.25)
for i in range(5):
    M(a + 0.80 + 0.13 * i, pizz(57 + i), 0.4)
F(a + w - 0.06, whoosh(0.4, 500, 4000), 0.45)
pop(a + w, 79, 0.5)
M(a + w, brass(76, 0.12), 0.9)
F(a + w + 0.42, tone(300, 0.08, d=0.02) + 0.5 * bp(noise(0.08), 900, 4000) * env(int(0.08 * SR), 0.001, 0.02), 0.5)  # teeth, on nothing
leg(a + w + 0.78, 0.35)
for i, m in enumerate((67, 66, 65, 64)):
    M(a + w + 0.70 + 0.15 * i, brass(m, 0.14), 0.7)
# --- 3: the captain
a = t[3]
waves(a, t[4], 0.09, (100, 700))
hull(a, t[4], 0.12)
for i in range(4):
    leg(a + 0.15 + 0.46 * i, 0.45 + 0.13 * i)
    M(a + 0.15 + 0.46 * i, timp(33 + i), 0.35 + 0.1 * i)
M(a + 0.1, strings((45, 51, 57), 2.0, 1.2, 0.2, 1800), 0.45)
M(a + 1.75, horn((33, 40, 46, 51, 54), 1.3), 1.5)
bang(a + 1.78, 0.6)
clank(a + 2.06, 1700, 0.25, 0.8)
F(a + 1.80, whoosh(0.4, 300, 3000), 0.4)
squeak(a + 1.80, 101, 0.16)
F(a + 2.62, creak(0.2), 0.25)
leg(a + 2.86, 0.4)
for q in (2.95, 3.25, 3.52):
    heart(a + q, 0.45)
# --- 4: knock, knock, knock
a = t[4]
waves(a, t[5], 0.06, (100, 600))
for q in (0.18, 0.48, 0.78):
    leg(a + q, 1.0)
    M(a + q, timp(33), 0.35)
F(a + 1.08, creak(0.25), 0.4)
F(a + 1.12, whoosh(0.45, 300, 4200), 0.55)
M(a + 1.14, horn((34, 40, 46, 52, 55), 0.8), 1.3)
M(a + 1.30, strings((76, 77, 82), t[5] - a - 1.35, 0.3, 0.05, 4600), 0.32)
for i in range(7):
    F(a + 1.40 + 0.10 * i, tone(2400, 0.03, d=0.008), 0.10)  # his teeth
for q in (1.5, 1.8, 2.1, 2.4):
    heart(a + q, 0.5)
# --- 5: a parrot
a = t[5]
hull(a, t[6], 0.06)
M(a, horn((33, 40, 46, 51), 0.55), 1.1)
M(a, timp(33), 0.7)
flap(a + 0.58, 0.45, 16, 0.45)
leg(a + 0.99, 0.6)
rasp(a + 1.04, 0.42, 0.55)
M(a + 1.0, brass(72, 0.14), 0.9)
M(a + 1.0, brass(79, 0.14), 0.7)
slide(a + 1.70, 900, 380, 0.16, 0.18)
pop(a + 1.80, 58, 0.5)
M(a + 1.92, pizz(60), 0.6)
M(a + 2.06, pizz(59), 0.6)
slide(a + 2.28, 420, 950, 0.14, 0.15)
rasp(a + 2.44, 0.14, 0.30, 1900)
# --- 6: all of them
a, pt = t[6], 1.85
for i, q in enumerate((0.22, 0.52, 0.82)):
    pop(a + q, 67 + 5 * i, 0.6)
    M(a + q, brass(72 + 4 * i, 0.14), 1.0)
    F(a + q, whoosh(0.35, 500, 5000), 0.35)
    leg(a + q + 1.15, 0.35, (0.5, -0.5, 0.2)[i])
rasp(a + 0.30, 0.25, 0.35, 1700)
flap(a + 0.25, 1.4, 15, 0.22)
dance(a + 0.22, a + pt - 0.02, 1.1, CJ, JOY)
M(a + pt, brass(79, 0.2), 1.0)
M(a + pt, squeeze([60, 64, 67, 72], 0.4), 0.9)
M(a + pt, timp(36), 0.6)
dance(a + pt + 0.5, t[7] - 0.1, 0.7, CJ, JOY, lead=False)
# --- 7: nobody
a, c = t[7], 2.10
waves(a, TOTAL, 0.12)
dance(a, a + 1.45, 0.9, CJ, JOY, soft=True)
for i in range(7):
    F(a + 0.12 + 0.28 * i, creak(0.13), 0.14)
flap(a, 2.0, 14, 0.12)
M(a + 1.52, strings((57, 60, 63, 66), 0.6, 0.1, 0.1, 3400), 0.6)
timp_ = [M(a + 1.52 + 0.09 * i, timp(33 + i % 2), 0.35) for i in range(6)]
squeak(a + 1.60, 100, 0.10)
b = a + c
M(b, horn((36, 43, 48, 52, 55), 0.9), 1.2)
M(b, timp(36), 0.8)
F(b + 0.05, creak(0.7), 0.35)  # the rope
bell = lambda at, g: F(at, tone(784, 1.4, ((1, 1), (2.4, 0.5), (3.0, 0.4), (5.2, 0.15)), a=0.002, d=0.6), g)  # noqa: E731
bell(b + 0.25, 0.16)  # the church of the town
bell(b + 0.95, 0.12)
for i, m in enumerate((72, 71, 70, 69)):
    M(b + 1.30 + 0.11 * i, brass(m, 0.11), 0.75)
slide(b + 1.75, 1300, 260, 0.72, 0.13)  # the hat
splash(b + 2.68, 0.45, 0.5)
drip(b + 2.95, 0.2)
rasp(b + 1.82, 0.30, 0.30, 1800)
M(TOTAL - 0.42, squeeze([60, 64, 67, 72], 0.34), 1.0)
M(TOTAL - 0.42, upright(36, 0.4), 0.8)
M(TOTAL - 0.42, timp(36), 0.5)
_ = (rush,)
Q.mixdown(H, OUT, T)
