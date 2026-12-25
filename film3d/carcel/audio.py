"""Score and sound effects of "100 días en la cárcel": a sneaky little jazz band, on the shot list of the picture."""

import pathlib
import sys

import numpy as np

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
import film3d.lib.score as Q  # noqa: E402
from film3d.lib.score import *  # noqa: E402,F403
from film3d.lib.score import F, M, SR, bang, bass, boom, bp, brass, brush, celesta, clank, creak, env, flap, grit, groan, hat, heart, horn, knock, noise, piano, pizz, pop, rattle, rooc, rubble, scratch, snare, squeak, step, strings, timp, tone, upright, whistle, whoosh  # noqa: E402,E501

PAD = [0.34, 0.46, 0.52, 0.62, 0.55, 0.60, 0.72, 0.62, 0.66, 0.72]
OUT = sys.argv[1] if len(sys.argv) > 1 else H
T, TOTAL = Q.begin(H, PAD, 21)
t = T + [TOTAL]
B = 0.45  # a beat
WALK = (38, 41, 45, 44, 43, 41, 40, 37, 38, 41, 45, 48, 46, 45, 43, 40)
TUNE = (None, 69, None, 69, 68, 69, None, 65, None, 62, None, None, None, 67, 65, 62, None, 69, None, 69, 72, 69, None, 74, None, 70, None, 69, 67, 65, 64, 61)


def snap(at, g=0.3):  # two fingers
    F(at, bp(noise(0.06), 1500, 5200) * env(int(0.06 * SR), 0.0005, 0.007), g, 0.25)


def band(a, b, g=1.0, i0=0, tune=True, up=0, bt=B):
    """Walking bass, snaps on two and four, brushes, a muted trumpet that tiptoes. Eighths with swing."""
    i = i0
    x = a
    while x < b - 0.04:
        k = i % 32
        if k % 2 == 0:
            q = k // 2
            M(x, upright(WALK[q % 16] + up, min(0.4, b - x + 0.05)), 0.62 * g)
            M(x, brush(0.10), 0.10 * g, 0.3)
            if q % 2:
                snap(x, 0.22 * g)
        else:
            M(x, hat(), 0.05 * g, -0.3)
        n = TUNE[k]
        if tune and n:
            M(x, brass(n + up, min(0.20 if k % 2 else 0.26, b - x + 0.05)), 0.95 * g, -0.1)
        x += bt * (0.62 if i % 2 == 0 else 0.38)
        i += 1


def scrape(at, g=0.3, d=0.11, hi=5200):
    n = int(d * SR)
    F(at, bp(noise(d), 700, hi) * np.sin(np.linspace(0, np.pi, n)) * (0.7 + 0.3 * np.sin(np.arange(n) / SR * 2 * np.pi * 70)), g)


# --- 0: clang
a = t[0]
F(a, whoosh(0.36, 200, 2600), 0.4)
bang(a + 0.36, 1.15)
clank(a + 0.36, 390, 0.7, 1.2)
clank(a + 0.37, 262, 0.5, 1.0)
rattle(a + 0.40, 9, 0.045, 1500, 0.10)
M(a + 0.36, horn((38, 45, 50, 56), 0.75), 1.0)
M(a + 0.36, timp(26), 0.7)
for i, q in enumerate((0.52, 0.66, 0.80, 0.95)):  # the guard finds it very funny
    F(a + q, bp(tone(150 - 12 * i, 0.12, tuple((k, 1 / k) for k in range(1, 9)), a=0.01, d=0.05), 200, 1800), 0.20, 0.5)
for i, m in enumerate((62, 61, 60)):
    M(a + 0.95 + 0.2 * i, piano(m, 0.8), 0.3)
F(a + 1.12, whoosh(0.30, 700, 3500), 0.22)
F(a + 1.60, tone(2637, 0.9, ((1, 1), (2.01, 0.4), (3.0, 0.2)), a=0.001, d=0.28), 0.18)
M(a + 1.60, celesta(86), 0.30)
band(a + 1.62, t[1], 0.8, 0)
# --- 1: the wall behind the beach
a = t[1]
band(a, t[2], 0.95, 6)
F(a + 0.38, whoosh(0.45, 900, 6000), 0.35)
for i in range(6):
    F(a + 0.40 + 0.07 * i, bp(noise(0.06), 2500, 9000) * env(int(0.06 * SR), 0.004, 0.012), 0.12)
x = a + 1.32
while x < t[2] - 0.05:
    scrape(x, 0.34)
    grit(x + 0.05, 0.25, 0.05)
    x += 0.192
# --- 2: a finger
a = t[2]
flap(a, 0.55, 14, 0.30, -0.3)
F(a + 0.60, tone(260, 0.12, d=0.03), 0.25)
rooc(a + 0.70, 0.28)
band(a, t[3], 0.7, 14, tune=False)
for i in range(7):
    squeak(a + 1.10 + 0.185 * i, 88 + 2 * (i % 2), 0.10)
pop(a + 1.06, 69, 0.5)
for i, m in enumerate((74, 77, 81)):
    M(a + 1.55 + 0.09 * i, celesta(m), 0.30)
M(a + 1.82, brass(74, 0.42), 1.0)
rooc(a + 1.95, 0.30, 0.5, 55)
# --- 3: the guard
a, c = t[3], 1.22
for i in range(5):
    scrape(a + 0.02 + 0.10 * i, 0.22)
for i in range(6):
    F(a + 0.12 + 0.21 * i, tone(88, 0.16, d=0.04) + 0.5 * bp(noise(0.16), 200, 2200) * env(int(0.16 * SR), 0.001, 0.02), 0.50 + 0.05 * i, 0.5 - 0.1 * i)
    rattle(a + 0.17 + 0.21 * i, 2, 0.04, 2600, 0.07)
M(a + 0.28, horn((44, 50, 53, 59), 0.9), 0.9)
M(a + 0.28, strings((74, 75, 80), 1.0, 0.03, 0.1, 4800), 0.35)
heart(a + 0.45, 0.5)
heart(a + 0.95, 0.6)
flap(a + c - 0.02, 0.25, 14, 0.45, -0.2)
F(a + c + 0.18, bp(noise(0.12), 150, 1200) * env(int(0.12 * SR), 0.001, 0.025), 0.6)
whistle(a + c + 0.30, (74, 77, 81, None, 80, 81, 77, None, 74), 0.155, 0.20, 0.4)
for i in range(4):
    M(a + c + 0.05 + 0.45 * i, upright((38, 44, 38, 44)[i]), 0.5)
for q in (0.25, 0.85, 1.35):
    heart(a + c + q, 0.38)
F(a + c + 1.10, tone(1300, 0.06, d=0.012), 0.10)
rooc(a + c + 1.42, 0.35, 0.36, 60)
# --- 4: the mattress gets fat
a = t[4]
rubble(a + 0.12, 0.8, 0.30, 26)
F(a + 0.15, bp(noise(0.8), 300, 2600) * np.sin(np.linspace(0, np.pi, int(0.8 * SR))), 0.22)
band(a, a + 0.93, 0.8, 0)
for i, q in enumerate((0.95, 1.27, 1.59, 1.91)):
    pop(a + q, 50 + 4 * i, 0.55)
    F(a + q, creak(0.16), 0.30)
    F(a + q, tone(90 + 16 * i, 0.25, d=0.06), 0.5)
    M(a + q, horn((50 + 2 * i, 57 + 2 * i, 62 + 2 * i, 65 + 2 * i), 0.26), 0.95)
    M(a + q, timp(33 + 2 * i), 0.45)
    for k in range(3):
        M(a + q + 0.08 * k, pizz(62 + 2 * i + 4 * k), 0.24)
knock(a + 1.95, 0.8)
F(a + 1.98, tone(420, 0.5, ((1, 1), (1.5, 0.5), (2.4, 0.3)), a=0.001, d=0.12), 0.25)
for i in range(5):
    M(a + 2.12 + 0.11 * i, celesta((81, 80, 77, 74, 69)[i]), 0.24)
rubble(a + 1.95, 0.7, 0.22, 12)
M(a + 2.70, brass(62, 0.30), 0.9)
M(a + 2.70, upright(38), 0.6)
rooc(a + 2.35, 0.25)
# --- 5: snap... and a delivery
a, c = t[5], 1.78
x = a
while x < a + 0.93:
    scrape(x, 0.34 + 0.12 * (x - a), 0.10)
    x += 0.154
band(a, a + 0.93, 0.8, 8)
F(a + 0.95, tone(1650, 0.5, ((1, 1), (2.76, 0.7), (5.2, 0.4)), a=0.0004, d=0.10) + 0.7 * bp(noise(0.5), 1500, 8000) * env(int(0.5 * SR), 0.0005, 0.012), 0.75)
for i in range(4):
    F(a + 1.30 + 0.09 * i, tone(2100 - 150 * i, 0.12, ((1, 1), (2.7, 0.5)), a=0.0005, d=0.03), 0.16)
for i, m in enumerate((62, 61, 60, 57)):
    M(a + 1.12 + 0.17 * i, brass(m, 0.17), 1.0)
b = a + c
flap(b, 1.35, 13, 0.34, -0.4)
for q in (0.13, 0.39):
    clank(b + q, 700, 0.45, 0.35)
M(b, strings((62, 69, 74, 78), 1.35, 0.5, 0.1, 4200), 0.45)
for i in range(11):
    M(b + 0.35 + 0.09 * i, pizz(62 + i + i // 3), 0.16 + 0.012 * i)
F(b + 0.72, whoosh(0.5, 500, 5000), 0.35)
F(b + 1.44, tone(180, 0.3, d=0.06), 0.6)
clank(b + 1.44, 520, 0.35, 0.6)
M(b + 1.50, horn((50, 57, 62, 66, 69), 0.95), 1.35)
M(b + 1.50, timp(38), 0.7)
for i, m in enumerate((74, 78, 81, 86, 90)):
    M(b + 1.55 + 0.07 * i, celesta(m), 0.32)
F(b + 2.0, tone(2093, 1.0, ((1, 1), (2.01, 0.4), (3.02, 0.2)), a=0.001, d=0.3), 0.16)
rooc(b + 2.05, 0.3)
# --- 6: under the ground
a = t[6]
band(a, a + 1.40, 1.0, 0)
x = a + 0.05
while x < a + 1.38:
    F(x, bp(noise(0.16), 200, 2400) * env(int(0.16 * SR), 0.003, 0.04), 0.42)
    clank(x + 0.02, 900, 0.10, 0.12)
    rubble(x + 0.06, 0.25, 0.16, 5)
    x += 0.33
M(a + 1.42, strings((38, 44, 50), 2.2, 0.2, 0.3, 1200), 0.65)
M(a + 1.42, timp(26), 0.6)
for q in (1.42, 1.78, 2.20, 2.62, 2.80, 2.96, 3.12, 3.30):  # somebody digs over there
    scrape(a + q, 0.30 + 0.07 * (q - 1.4), 0.15, 3200)
    F(a + q, tone(70, 0.2, d=0.05), 0.35)
    grit(a + q + 0.03, 0.3, 0.08)
M(a + 2.15, strings((74, 75, 80), 1.6, 0.6, 0.05, 4200), 0.30)
for q in (1.9, 2.5, 3.0):
    heart(a + q, 0.55)
# --- 7: a grandfather
a = t[7]
boom(a + 0.18, 1.0)
rubble(a + 0.2, 0.9, 0.55, 34)
M(a + 0.2, horn((41, 48, 53, 57, 60), 0.7), 1.3)
M(a + 0.2, timp(29), 0.7)
flap(a + 0.2, 0.5, 14, 0.25, 0.5)
band(a + 0.85, t[8], 0.9, 0, up=3)
F(a + 1.80, tone(2349, 0.9, ((1, 1), (2.01, 0.4), (3.0, 0.2)), a=0.001, d=0.28), 0.20)
M(a + 1.80, celesta(89), 0.35)
for i in range(4):
    M(a + 2.9 + 0.11 * i, pizz((65, 69, 72, 77)[i]), 0.3)
# --- 8: up!
a = t[8]
x, i = a, 0
while x < a + 1.92:
    F(x + 0.05, bp(noise(0.15), 200, 2600) * env(int(0.15 * SR), 0.003, 0.04), 0.36)
    rubble(x + 0.1, 0.25, 0.16, 5)
    M(x, snare(0.09), 0.13 + 0.02 * i)
    M(x + 0.165, snare(0.07), 0.08 + 0.02 * i)
    M(x, upright(38 + i * 2), 0.65)
    M(x, strings((50 + 2 * i, 57 + 2 * i, 62 + 2 * i), 0.36, 0.03, 0.05, 3000), 0.40 + 0.04 * i)
    x += 0.33
    i += 1
F(a + 1.93, creak(0.35), 0.45)
F(a + 1.95, bp(noise(0.3), 200, 1800) * env(int(0.3 * SR), 0.001, 0.06), 0.6)
flap(a + 2.0, 0.9, 13, 0.25, 0.3)
M(a + 1.95, strings((50, 57, 62, 66, 69, 74, 78), t[9] - a - 1.95, 0.25, 0.1, 5200), 1.1)
M(a + 1.95, horn((50, 57, 62, 66), t[9] - a - 2.0), 1.2)
M(a + 1.95, timp(38), 0.8)
for i, m in enumerate((74, 78, 81, 86, 90, 93)):
    M(a + 2.0 + 0.10 * i, celesta(m), 0.30)
# --- 9: the office
a = t[9]
F(a + 0.05, bp(noise(0.35), 300, 6000) * env(int(0.35 * SR), 0.001, 0.06), 0.8)
for i in range(6):
    F(a + 0.50 + 0.07 * i + 0.02 * (i % 2), tone(900 + 170 * i, 0.10, ((1, 1), (2.6, 0.5)), a=0.0005, d=0.02) + bp(noise(0.10), 1500, 8000) * env(int(0.10 * SR), 0.0005, 0.012), 0.26, 0.5 - 0.2 * i)
M(a + 0.06, horn((62, 66, 69, 74), 0.5), 1.2)
M(a + 0.70, brass(65, 0.24), 0.9)
M(a + 0.94, brass(62, 0.30), 0.9)
M(a + 0.72, strings((44, 50, 53, 59), 1.0, 0.05, 0.3, 2200), 0.55)
F(a + 0.95, bp(noise(0.25), 500, 2500) * np.sin(np.linspace(0, np.pi, int(0.25 * SR))), 0.12)
F(a + 1.32, tone(170, 0.3, d=0.06), 0.55)
clank(a + 1.36, 560, 0.35, 0.5)
F(a + 1.40, whoosh(0.35, 400, 3500), 0.35)
for i in range(3):
    M(a + 1.60 + 0.16 * i, upright((41, 40, 38)[i]), 0.6)
rattle(a + 1.82, 6, 0.05, 2500, 0.10)
F(a + 2.30, tone(2637, 0.7, ((1, 1), (2.01, 0.4), (3.0, 0.2)), a=0.001, d=0.2), 0.17)
M(a + 2.30, celesta(86), 0.32)
M(a + 2.50, brass(57, 0.26), 1.1)
heart(a + 2.55, 0.5)
F(a + 2.72, bp(noise(0.9), 300, 4000) * np.linspace(0, 1, int(0.9 * SR)) ** 2, 0.5)
M(a + 2.85, horn((38, 44, 50, 56, 59), TOTAL - a - 2.85), 1.3)
for i in range(7):
    M(a + 2.85 + 0.12 * i, timp(26 + i), 0.40 + 0.06 * i)
_ = (bass, groan, step, scratch)
Q.mixdown(H, OUT, T)
