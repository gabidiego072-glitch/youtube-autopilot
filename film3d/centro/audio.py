"""Score and sound effects of "100 días escondido en un centro comercial": lift music (a small bossa nova) that stops
dead every time somebody might hear you, on the shot list of the picture."""

import pathlib
import sys

import numpy as np

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
import film3d.lib.score as Q  # noqa: E402
from film3d.lib.score import F, M, SR, bang, bp, brass, brush, celesta, clank, creak, env, flap, grit, guitar, hat, heart, horn, knock, noise, piano, pizz, pop, rattle, rush, squeak, strings, timp, tone, upright, whistle, whoosh  # noqa: E402,E501

PAD = [0.50, 0.95, 0.75, 1.00, 1.05, 0.70, 1.15, 1.75]
OUT = sys.argv[1] if len(sys.argv) > 1 else H
T, TOTAL = Q.begin(H, PAD, 23)
t = T + [TOTAL]
E = 0.215  # an eighth
CH = ((53, (57, 60, 64)), (50, (57, 60, 65)), (55, (58, 62, 65)), (48, (58, 62, 64)))  # F, Dm, Gm, C with their sevenths
HIT = (0, 3, 6, 10, 13)  # the guitar, over two bars of eighths
TUNE = {0: 81, 3: 79, 4: 76, 6: 77, 10: 72, 11: 74, 14: 77, 16: 82, 19: 81, 20: 77, 22: 79, 26: 74, 27: 76, 30: 79}


def snap(at, g=0.3):
    F(at, bp(noise(0.06), 1500, 5200) * env(int(0.06 * SR), 0.0005, 0.007), g, 0.25)


def bossa(a, b, g=1.0, i0=0, tune=True, up=0, e=E):
    i, x = i0, a
    while x < b - 0.05:
        root, ch = CH[(i % 32) // 8]
        k = i % 16
        if k in HIT:
            for j, n in enumerate(ch):
                M(x + 0.008 * j, guitar(n + up, min(0.42, b - x + 0.05)), 0.30 * g, -0.25)
        if i % 4 in (0, 3):
            M(x, upright(root - 12 + up + (7 if i % 8 == 4 else 0), min(0.36, b - x + 0.05)), (0.62 if i % 4 == 0 else 0.42) * g)
        M(x, hat(), (0.055 if i % 2 else 0.032) * g, 0.3)
        if i % 4 == 2:
            M(x, brush(0.10), 0.09 * g, 0.2)
        if k in (0, 3, 6, 10, 12):
            snap(x, 0.13 * g)
        n = TUNE.get(i % 32)
        if tune and n:
            M(x, celesta(n + up), 0.34 * g, 0.15)
        x += e
        i += 1


def steps(a, n, dt, g=0.45, pan=0.0):
    for i in range(n):
        F(a + dt * i, tone(92, 0.16, d=0.04) + 0.5 * bp(noise(0.16), 200, 2200) * env(int(0.16 * SR), 0.001, 0.02), g, pan)


def shine(at, m=86, g=0.3):
    F(at, tone(2637, 0.8, ((1, 1), (2.01, 0.4), (3.0, 0.2)), a=0.001, d=0.24), 0.5 * g)
    M(at, celesta(m), g)


# --- 0: the claw machine
a = t[0]
M(a, horn((41, 48, 53, 56), 0.5), 0.9)
M(a, timp(29), 0.6)
M(a + 0.02, strings((68, 72, 77), 1.9, 0.05, 0.1, 4200), 0.30)
steps(a + 0.12, 5, 0.36, 0.42)
rattle(a + 0.2, 2, 0.04, 2600, 0.06)
for q in (0.45, 0.95, 1.45):
    heart(a + q, 0.5)
for i in range(9):  # tiptoes
    M(a + 0.30 + 0.18 * i, pizz((53, 56, 60, 59, 56, 53, 55, 56, 58)[i]), 0.26)
F(a + 0.5, tone(180, 1.1, ((1, 1), (2, 0.3)), a=0.2, d=1.5), 0.04)
M(a + 2.12, brass(65, 0.16), 0.9)
M(a + 2.32, brass(72, 0.22), 0.9)
shine(a + 2.72, 89, 0.42)
bossa(a + 2.90, t[1], 0.8, 0, tune=False)
# --- 1: the shutter, and a trolley
a, c = t[1], 1.20
F(a, bp(noise(0.46), 300, 4200) * np.linspace(0.3, 1, int(0.46 * SR)), 0.5)
rattle(a + 0.02, 11, 0.04, 1500, 0.12)
bang(a + 0.46, 1.0)
clank(a + 0.46, 330, 0.45, 0.9)
F(a + 0.52, whoosh(0.2, 600, 3000), 0.25)
pop(a + 0.60, 65, 0.4)
squeak(a + 0.72, 92, 0.10)
b = a + c
bossa(b, t[2], 1.25, 0)
M(b, horn((53, 57, 60, 64), 0.5), 1.1)
M(b, timp(29), 0.6)
rush(b, t[2] - b, 0.30, 300, 3800)
rattle(b, int((t[2] - b) / 0.06), 0.06, 1900, 0.06)
for i in range(3):
    squeak(b + 0.35 + 0.5 * i, 90 + 2 * i, 0.08)
M(b + 0.85, brass(72, 0.14), 0.9)
M(b + 1.02, brass(77, 0.36), 1.0)
# --- 2: the bed
a = t[2]
F(a, tone(120, 0.3, d=0.08) + bp(noise(0.3), 200, 1400) * env(int(0.3 * SR), 0.004, 0.07), 0.45)
F(a + 0.05, creak(0.35), 0.14)
bossa(a, t[3], 0.75, 16)
for i in range(2):  # he snores, the mouse too
    n = int(0.6 * SR)
    F(a + 0.55 + 1.5 * i, bp(noise(0.6), 120, 700) * np.sin(np.linspace(0, np.pi, n)) * (0.6 + 0.4 * np.sign(np.sin(np.arange(n) / SR * 2 * np.pi * 26))), 0.30)
    whistle(a + 1.25 + 1.5 * i, (86, 84), 0.16, 0.07, 0.4)
for i in range(5):
    F(a + 0.9 + 0.22 * i, tone(2400 + 160 * i, 0.12, ((1, 1), (2.7, 0.5)), a=0.0005, d=0.03), 0.07)
# --- 3: the guard: the music stops
a = t[3]
M(a, horn((44, 50, 53, 59), 0.6), 1.1)
M(a, timp(26), 0.7)
steps(a + 0.05, 3, 0.36, 0.55, -0.3)
steps(a + 2.42, 4, 0.33, 0.45, 0.2)
F(a + 0.40, whoosh(0.16, 700, 4000), 0.35)
knock(a + 0.54, 0.35)
squeak(a + 0.60, 96, 0.10)
M(a + 0.70, strings((74, 75, 80), 1.8, 0.4, 0.05, 4400), 0.33)
for q in (0.75, 1.15, 1.55, 1.95, 2.30):
    heart(a + q, 0.5)
F(a + 1.05, tone(1500, 0.05, d=0.01), 0.12)
F(a + 1.45, tone(900, 0.9, d=0.6, a=0.02) * np.linspace(1, 0.4, int(0.9 * SR)), 0.05)
M(a + 2.42, brass(60, 0.16), 0.9)
M(a + 2.60, brass(59, 0.16), 0.9)
M(a + 2.78, brass(58, 0.40), 0.9)
squeak(a + 3.15, 98, 0.12)
# --- 4: somebody eats your popcorn
a, c = t[4], 2.05
bossa(a, a + 0.95, 0.6, 0)
for i in range(6):
    M(a + 0.40 + 0.12 * i, pizz((53, 54, 56, 57, 59, 60)[i]), 0.26)
grit(a + 1.05, 0.30, 0.22)
F(a + 1.08, bp(noise(0.22), 900, 6000) * env(int(0.22 * SR), 0.005, 0.05), 0.35)
F(a + 1.35, whoosh(0.35, 500, 3000), 0.22)
for q in (1.62, 1.80, 1.96):  # crunch
    F(a + q, bp(noise(0.09), 700, 6500) * env(int(0.09 * SR), 0.001, 0.02), 0.45)
b = a + c
M(b, horn((41, 47, 53, 56), 0.35), 1.1)
M(b, timp(29), 0.6)
F(b + 0.05, whoosh(0.2, 600, 3000), 0.25)
for i in range(3):
    F(b + 0.62 + 0.12 * i, tone(620 - 60 * i, 0.09, d=0.02), 0.20)
M(b + 0.25, strings((69, 72, 75), t[5] - b - 0.3, 0.3, 0.1, 3600), 0.30)
for i in range(3):  # not me, says the mouse
    squeak(b + 1.22 + 0.14 * i, 95 - 2 * i, 0.12)
M(b + 1.30, brass(63, 0.14), 0.8)
M(b + 1.48, brass(62, 0.14), 0.8)
# --- 5: the trail
a = t[5]
M(a, strings((41, 48, 53), t[6] - a, 0.3, 0.05, 1100), 0.6)
for i in range(12):
    M(a + 0.05 + 0.225 * i, pizz((53, 56, 60, 63, 60, 56, 54, 58, 61, 64, 61, 58)[i]), 0.30)
    if i % 2 == 0:
        M(a + 0.05 + 0.225 * i, upright((29, 29, 29, 30, 30, 30)[i // 2] + 12, 0.3), 0.5)
for i in range(5):
    F(a + 0.15 + 0.34 * i, bp(noise(0.12), 1200, 6000) * env(int(0.12 * SR), 0.002, 0.03), 0.22)
for i in range(5):
    F(a + 0.95 + 0.38 * i, bp(noise(0.09), 700, 6000) * env(int(0.09 * SR), 0.001, 0.02), 0.20 + 0.04 * i, 0.4)
M(a + 1.6, strings((72, 75, 78), t[6] - a - 1.6, 0.8, 0.02, 4400), 0.34)
for q in (1.7, 2.1, 2.5):
    heart(a + q, 0.5)
F(t[6] - 0.45, bp(noise(0.45), 300, 5000) * np.linspace(0, 1, int(0.45 * SR)) ** 2, 0.35)
# --- 6: him
a = t[6]
F(a + 0.08, bp(noise(0.25), 400, 7000) * env(int(0.25 * SR), 0.002, 0.05), 0.65)
bang(a + 0.20, 0.7)
M(a + 0.20, horn((46, 52, 58, 61, 64), 0.55), 1.4)
M(a + 0.20, timp(34), 0.8)
flap(a + 0.25, 0.4, 14, 0.22, 0.3)
squeak(a + 0.35, 100, 0.14)
for i, m in enumerate((70, 69, 67, 65)):
    M(a + 0.85 + 0.14 * i, brass(m, 0.13), 0.9)
M(a + 1.30, strings((53, 57, 60, 64, 69), t[7] - a - 1.3, 0.35, 0.15, 3600), 0.7)
for i, m in enumerate((69, 72, 76, 81, 84)):
    M(a + 1.40 + 0.11 * i, celesta(m), 0.32)
M(a + 1.40, piano(53, 1.4), 0.4)
F(a + 1.95, bp(noise(0.12), 1200, 6000) * env(int(0.12 * SR), 0.002, 0.03), 0.22)
shine(a + 2.15, 88, 0.35)
# --- 7: dinner... and two more
a, w = t[7], 2.62
bossa(a, a + w - 0.22, 1.05, 0)
for i in range(6):
    F(a + 0.25 + 0.36 * i, tone(1900 + 240 * (i % 3), 0.18, ((1, 1), (2.76, 0.6), (5.2, 0.3)), a=0.0004, d=0.05), 0.07, -0.3 + 0.12 * i)
for q in (0.80, 0.83):  # cheers
    F(a + q, tone(2093, 0.7, ((1, 1), (2.01, 0.5), (3.02, 0.25)), a=0.0008, d=0.18), 0.22)
for k in (0, 1):  # eyelids
    F(a + w + 0.02 + 0.06 * k, tone(1500 + 300 * k, 0.06, d=0.012) + 0.4 * bp(noise(0.06), 2000, 7000) * env(int(0.06 * SR), 0.0005, 0.008), 0.45, -0.3 + 0.6 * k)
M(a + w, strings((71, 74, 77, 80), 0.45, 0.02, 0.05, 5200), 0.5)
F(a + w + 0.28, whoosh(0.25, 500, 4000), 0.35)
for k in (0, 1):
    F(a + w + 0.50 + 0.07 * k, tone(1250 + 200 * k, 0.4, ((1, 1), (2.76, 0.6), (5.2, 0.3)), a=0.0005, d=0.09), 0.32, -0.3 + 0.6 * k)
M(a + w + 0.50, horn((41, 47, 53, 56, 59), 0.5), 1.3)
M(a + w + 0.50, timp(29), 0.8)
squeak(a + w + 0.62, 101, 0.14)
for i, m in enumerate((65, 64, 63)):
    M(a + w + 1.02 + 0.17 * i, brass(m, 0.15), 0.9)
M(a + w + 1.55, brass(53, max(0.2, TOTAL - a - w - 1.6)), 1.2)
M(a + w + 1.55, upright(29, 0.4), 0.7)
Q.mixdown(H, OUT, T)
