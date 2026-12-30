"""Score and sound effects of "100 días solo en un faro": a sea shanty for squeezebox that turns into a love song,
on the shot list of the picture."""

import pathlib
import sys

import numpy as np

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
import film3d.lib.score as Q  # noqa: E402
from film3d.lib.score import F, M, SR, bang, bp, brass, celesta, clank, creak, drip, env, flap, groan, heart, horn, noise, piano, pizz, pop, rush, splash, squeak, squeeze, strings, timp, tone, upright, whoosh  # noqa: E402,E501

PAD = [0.50, 1.05, 0.95, 1.10, 1.05, 1.40, 1.35, 1.95]
OUT = sys.argv[1] if len(sys.argv) > 1 else H
T, TOTAL = Q.begin(H, PAD, 31)
t = T + [TOTAL]
E = 0.19
CH = ((50, (62, 65, 69)), (48, (60, 64, 67)), (46, (58, 62, 65)), (45, (57, 61, 64)))  # Dm C Bb A
TUNE = (74, 0, 74, 77, 0, 76, 74, 0, 72, 72, 0, 76, 74, 0, 70, 74, 0, 77, 76, 0, 73, 69, 0, 0)  # 6/8


def shanty(a, b, g=1.0, i0=0, tune=True, up=0):
    i, x = i0, a
    while x < b - 0.05:
        root, ch = CH[(i // 6) % 4]
        k = i % 6
        if k in (0, 3):
            M(x, upright(root - 12 + up + (7 if k else 0), min(0.35, b - x + 0.05)), 0.6 * g)
        elif k in (2, 5):
            M(x, squeeze([n + up for n in ch], min(0.15, b - x + 0.05)), 0.40 * g)
        n = TUNE[i % 24]
        if tune and n:
            M(x, squeeze([n + up], min(0.30, b - x + 0.05)), 0.75 * g)
        x += E
        i += 1


def waves(a, b, g=0.2, f=(150, 1400)):
    n = int((b - a) * SR)
    x = bp(noise(b - a), *f)[:n]
    w = 0.6 + 0.4 * np.sin(np.arange(len(x)) / SR * 2 * np.pi * 0.35)
    e = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (0.06 * SR))
    F(a, x * w * e, g)


def blip(at, g=0.4, m=81, w=0.24):  # a flash
    F(at, tone(440 * 2 ** ((m - 69) / 12), w, ((1, 1), (2, 0.35), (3, 0.12)), a=0.004, d=0.4), 0.45 * g)
    M(at, celesta(m), 0.8 * g)


def gull(at, g=0.3, n=3, pan=0.0):
    for i in range(n):
        w = 0.20 if i else 0.30
        u = np.arange(int(w * SR)) / SR
        f = 1500 * np.exp(-1.8 * u / w * 0.5) * (1 + 0.25 * np.sin(np.pi * u / w))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR)
        x = np.sign(x) * np.abs(x) ** 0.6 * np.sin(np.pi * u / w) ** 0.6
        F(at + 0.27 * i + (0.08 if i else 0), bp(x, 900, 5200), g, pan)


# --- 0: the storm, and three lights
a, c = t[0], 1.70
waves(a, t[1], 0.38)
F(a, bp(noise(t[1] - a), 3000, 9000), 0.055)
M(a, horn((38, 45, 50, 53), 0.22), 0.7)
M(a, timp(26), 0.4)
splash(a + 0.75, 0.4, 0.8)
shanty(a + 0.05, a + c - 0.1, 0.9)
for i in range(3):

    F(a + 0.25 + 0.60 * i, creak(0.18), 0.12)
b = a + c
M(b, strings((50, 57, 62, 65), t[1] - b, 0.25, 0.1, 2200), 0.45)
for i, q in enumerate((0.42, 0.82, 1.22)):
    blip(b + q, 0.75, (81, 81, 86)[i])
heart(b + 0.62, 0.5)
heart(b + 1.05, 0.5)
# --- 1: the wave
a, c = t[1], 2.10
waves(a, a + c, 0.35, (60, 900))
rush(a, 1.35, 0.75, 60, 2600, pts=((0, 0.15), (0.8, 0.8), (1, 1)))
for i in range(7):
    M(a + 0.17 * i, brass((50, 53, 56, 59, 62, 65, 68)[i], 0.16), 0.8)
    M(a + 0.17 * i, timp(26 + i), 0.45)
M(a, strings((50, 56, 62, 68), 1.25, 0.8, 0.05, 4200), 0.45)
bang(a + 1.22, 1.0)
splash(a + 1.20, 0.95, 1.1)
rush(a + 1.25, 0.85, 0.7, 120, 5000, pts=((0, 1), (0.4, 0.7), (1, 0.1)))
M(a + 1.22, horn((38, 44, 50, 53, 56), 0.6), 1.3)
b = a + c
for i in range(9):
    drip(b + 0.02 + 0.13 * i, 0.16, 0.3 * (-1) ** i)
F(b + 0.42, bp(noise(0.42), 900, 6000) * np.linspace(1, 0.4, int(0.42 * SR)), 0.32)
for i, m in enumerate((62, 61, 60)):
    M(b + 0.10 + 0.13 * i, pizz(m), 0.4)
squeak(b + 0.80, 98, 0.14)
squeak(b + 0.93, 100, 0.12)
# --- 2: the gull
a, w = t[2], 1.42
waves(a, t[3], 0.13)
shanty(a, a + w - 0.05, 0.9, 0)
gull(a + 0.55, 0.13, 2, -0.6)
F(a + w - 0.32, whoosh(0.5, 400, 4200), 0.5)
flap(a + w - 0.45, 1.1, 9, 0.35)
pop(a + w, 76, 0.5)
M(a + w, brass(74, 0.12), 1.0)
gull(a + w + 0.18, 0.36, 3, 0.4)
F(a + w + 0.10, tone(260, 0.10, d=0.03) + 0.6 * bp(noise(0.10), 600, 3000) * env(int(0.1 * SR), 0.001, 0.02), 0.5)
for i, m in enumerate((65, 64, 63, 62)):
    M(a + w + 0.52 + 0.14 * i, brass(m, 0.13), 0.75)
# --- 3: three and three
a, c = t[3], 1.85
waves(a, t[4], 0.12)
shanty(a, a + c - 0.1, 0.55, 0, tune=False)
for i, q in enumerate((0.35, 0.80, 1.25)):
    blip(a + q, 0.55, (74, 74, 79)[i])
    clank(a + q, 900, 0.10, 0.15)
b = a + c
M(b, strings((50, 57, 62), t[4] - b, 0.4, 0.1, 1600), 0.40)
for i, q in enumerate((0.45, 0.88, 1.31)):
    blip(b + q, 0.8, (86, 86, 91)[i])
M(b + 1.60, pizz(62), 0.6)
M(b + 1.72, pizz(61), 0.6)
squeak(b + 1.78, 99, 0.14)
# --- 4: nearer, nearer, here
a = t[4]
waves(a, t[5], 0.14)
for i, (q, e) in enumerate(((0, 0.95), (0.95, 1.95), (1.95, t[5] - a))):
    M(a + q, horn((38 + i, 45 + i, 50 + i, 53 + i), 0.4), 0.7 + 0.25 * i)
    M(a + q, timp(26 + i), 0.55 + 0.2 * i)
    M(a + q, strings((62 + i, 65 + i, 68 + i), e - q, 0.05, 0.05, 3000 + 800 * i), 0.24 + 0.10 * i)
    blip(a + q + 0.05, 0.45 + 0.15 * i, 86 + i, 0.5)
    for j in range(2 + i):
        heart(a + q + 0.12 + (e - q) * j / (2 + i), 0.5)
F(a + 1.95, tone(110, 1.0, ((1, 1), (1.01, 0.8), (2, 0.4)), a=0.2, d=1.5), 0.16)
# --- 5: at the window
a = t[5]
waves(a, t[6], 0.10, (120, 700))
F(a, tone(110, 1.3, ((1, 1), (1.01, 0.8), (2, 0.4)), a=0.3, d=1.5), 0.15)
for i in range(6):
    M(a + 0.05 + 0.18 * i, pizz((62, 65, 68, 71, 68, 65)[i]), 0.35)
M(a + 1.02, horn((38, 44, 50, 56, 59), 0.6), 1.3)
M(a + 1.02, timp(27), 0.9)
splash(a + 1.0, 0.35, 0.5, 0.3)
M(a + 1.30, strings((74, 75, 80), t[6] - a - 1.35, 0.3, 0.05, 4600), 0.34)
for i, q in enumerate((1.62, 1.74)):  # the eye turns
    F(a + q, bp(noise(0.12), 300, 1500) * env(int(0.12 * SR), 0.02, 0.04), 0.30)
for q in (1.55, 1.85, 2.15, 2.45):
    heart(a + q, 0.55)
pop(a + 2.06, 60, 0.35)
pop(a + 2.20, 67, 0.35)
# --- 6: a monster... in love
a, c = t[6], 1.45
waves(a, t[7], 0.18)
rush(a, 0.8, 0.8, 80, 4200, pts=((0, 0.4), (0.3, 1), (1, 0.2)))
splash(a + 0.10, 0.9, 1.0)
bang(a + 0.12, 0.8)
groan(a + 0.32, 1.0, 62, 0.75)
M(a + 0.02, horn((38, 44, 50, 53, 56), 1.1), 1.5)
M(a + 0.02, timp(26), 1.0)
squeak(a + 0.35, 101, 0.14)
b = a + c
for i, m in enumerate((74, 77, 81, 86, 89, 93)):
    M(b + 0.06 + 0.07 * i, celesta(m), 0.40)
M(b + 0.05, strings((50, 57, 62, 66, 69), t[7] - b, 0.15, 0.15, 3800), 0.85)
M(b + 0.05, piano(50, 1.8), 0.4)
for i, (q, m) in enumerate(((0.12, 78), (0.50, 81), (0.88, 86), (1.26, 85), (1.64, 81))):
    M(b + q, squeeze([m], 0.36), 0.65)
for i in range(8):
    pop(b + 0.18 + 0.20 * i, 74 + 2 * (i % 4), 0.20)
F(b + 0.25, tone(98, 0.9, ((1, 1), (2, 0.5), (3, 0.3)), a=0.15, d=0.6) * (1 + 0.6 * np.sin(np.arange(int(0.9 * SR)) / SR * 2 * np.pi * 24)), 0.18)
# --- 7: the family
a, w = t[7], 2.95
waves(a, TOTAL, 0.14)
CH = ((50, (62, 66, 69)), (55, (62, 67, 71)), (57, (61, 64, 69)), (50, (62, 66, 69)))  # now in D major
TUNE = (74, 0, 74, 78, 0, 76, 74, 0, 79, 83, 0, 81, 79, 0, 76, 73, 0, 76, 74, 0, 78, 81, 0, 0)
shanty(a, a + w - 0.15, 1.15, 0)
for i, q in enumerate((0.35, 0.75, 1.40, 1.90, 2.30)):
    splash(a + q, 0.20, 0.35, (-0.5, 0.5, 0.2)[i % 3])
    squeak(a + q + 0.12, 90 + 2 * (i % 3), 0.10)
gull(a + 1.2, 0.05, 2, 0.7)
M(a + w, celesta(98), 0.5)
blip(a + w, 1.0, 93, 0.5)
F(a + w - 0.02, tone(3000, 0.05, d=0.01), 0.3)
M(a + w + 0.02, horn((50, 57, 62, 66), 0.35), 1.0)
for i, m in enumerate((81, 79, 78)):
    M(a + w + 0.45 + 0.13 * i, squeeze([m], 0.12), 0.8)
M(a + w + 0.98, squeeze([62, 66, 69, 74], 0.42), 1.0)
M(a + w + 0.98, upright(38, 0.5), 0.8)
M(a + w + 0.98, timp(26), 0.5)
squeak(a + w + 0.30, 96, 0.12)
Q.mixdown(H, OUT, T)
