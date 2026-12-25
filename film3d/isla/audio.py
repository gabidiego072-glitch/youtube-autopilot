"""Score and sound effects of "100 días en una isla desierta": a calypso for marimba, ukulele and shaker, the sea, and something that snores."""

import pathlib
import sys

import numpy as np

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
import film3d.lib.score as Q  # noqa: E402
from film3d.lib.score import F, M, SR, bang, boom, bp, bubbles, celesta, creak, drip, env, flap, guitar, horn, hz, knock, noise, piano, pizz, pop, rattle, rush, shaped, splash, strings, tick, timp, tone, whoosh  # noqa: E402

PAD = [0.40, 0.45, 0.62, 0.55, 0.62, 0.45, 0.70, 0.55, 0.65, 0.50, 1.15]
OUT = sys.argv[1] if len(sys.argv) > 1 else H
T, TOTAL = Q.begin(H, PAD, 23)
t = T + [TOTAL]
B = 0.155  # an eighth
CH = ((48, (60, 64, 67)), (53, (60, 65, 69)), (55, (59, 62, 67)), (48, (60, 64, 67)), (45, (60, 64, 69)), (53, (60, 65, 69)), (55, (59, 62, 65)), (48, (60, 64, 67)))
TUNE = ((76, 1), (79, 1), (84, 1), (79, 2), (76, 1), (79, 2), (77, 1), (81, 1), (84, 1), (81, 2), (77, 1), (74, 2), (74, 1), (79, 1), (83, 1), (79, 2), (77, 1), (74, 2), (76, 1), (74, 1), (72, 2), (67, 1), (72, 3), (81, 1), (84, 1), (88, 1), (84, 2), (81, 1), (76, 2), (77, 2), (76, 1), (74, 2), (72, 1), (74, 1), (79, 1), (72, 4), (67, 2))


def marimba(m, g=1.0, d=0.5):
    n = int(d * SR)
    x = np.arange(n) / SR
    f = hz(m)
    return g * (np.sin(2 * np.pi * f * x) * np.exp(-x / 0.14) + 0.35 * np.sin(2 * np.pi * 3.93 * f * x) * np.exp(-x / 0.035) + 0.10 * np.sin(2 * np.pi * 9.2 * f * x) * np.exp(-x / 0.012)) * np.minimum(1, x / 0.0015)


def shaker(g=1.0, d=0.07):
    return g * bp(noise(d), 4200, 11000) * env(int(d * SR), 0.012, 0.018)


def conga(hi, g=1.0):
    n = int(0.25 * SR)
    x = np.arange(n) / SR
    f = 290 if hi else 185
    return g * (np.sin(2 * np.pi * np.cumsum(f * (1 + 0.25 * np.exp(-x / 0.010))) / SR) * np.exp(-x / (0.05 if hi else 0.09)) + 0.2 * bp(noise(0.25), 800, 4000) * np.exp(-x / 0.006))


def calypso(a, b, g=1.0, k0=0, up=0, beat=B, tune=True, light=False):
    k, x = k0 * 8, a
    while x < b - 0.04:
        r, c = CH[(k // 8) % 8]
        q = k % 8
        if q in (0, 3, 6) and not light:
            M(x, Q.upright(r - 12 + up if r > 50 else r + up, 0.35), 0.55 * g)
        if q in (1, 2, 4, 5, 7):
            for i, m in enumerate(c):
                M(x + 0.007 * i, guitar(m + 12 + up, 0.22), 0.085 * g, 0.25)
        M(x, shaker(1.0 if q % 2 == 0 else 0.6), 0.10 * g, -0.3)
        if not light and q in (2, 5, 6):
            M(x, conga(q != 5), 0.16 * g, -0.15)
        k += 1
        x += beat
    if tune:
        i = n = 0
        while n < k0 * 8:
            n += TUNE[i % len(TUNE)][1]
            i += 1
        x = a
        while x < b - 0.08:
            m, q = TUNE[i % len(TUNE)]
            M(x, marimba(m + up), 0.27 * g, 0.12)
            if q > 1:
                M(x + beat, marimba(m + up - 12), 0.09 * g, 0.2)
            x += q * beat
            i += 1


def sea(a, d, g=0.12, rate=0.42, ph=0.0, lo=250, hi=2600):  # the waves, breathing
    n = int(d * SR)
    x = np.arange(n) / SR
    w = np.clip(np.sin(2 * np.pi * rate * x + ph), 0, 1) ** 1.5
    F(a, (bp(noise(d), lo, hi) * (0.25 + 0.75 * w) + 0.5 * bp(noise(d), 80, 350)) * np.minimum(1, x / 0.08) * np.minimum(1, (d - x) / 0.08), g)


def gull(at, g=0.10, pan=0.4, n=3):
    for i in range(n):
        d = 0.24
        k = int(d * SR)
        x = np.arange(k) / SR
        f = 1500 - 480 * (x / d) + 260 * np.sin(np.pi * x / d)
        s = sum(np.sin(2 * np.pi * np.cumsum(f * j) / SR) / j for j in (1, 2, 3))
        F(at + 0.27 * i, s * np.sin(np.pi * x / d) ** 0.8, g * (1 - 0.2 * i), pan)


def clac(at, g=0.35, pan=0.2):  # a claw
    F(at, tone(1750, 0.10, ((1, 1), (2.4, 0.5)), a=0.0004, d=0.014), g, pan)
    F(at, bp(noise(0.03), 2000, 8000) * env(int(0.03 * SR), 0.0004, 0.005), 0.7 * g, pan)


def scuttle(a, b, g=0.10, rate=19, pan=0.2):
    x = a
    i = 0
    while x < b:
        F(x, tick(1500 + 350 * (i % 3)), g, pan)
        F(x, bp(noise(0.03), 1500, 6000) * env(int(0.03 * SR), 0.001, 0.007), 0.6 * g, pan)
        x += 1 / rate
        i += 1


def voz(at, d, f, g=0.2, vow=(700, 1200), pan=0.0, vib=0.0):  # a wordless voice: "eeeh!", "aaah!"
    n = int(d * SR)
    x = np.arange(n) / SR
    ff = np.interp(x, np.linspace(0, d, len(f)), f) * (1 + vib * np.sin(2 * np.pi * 9 * x))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    s = sum(np.sin(j * ph) / j**0.7 for j in range(1, 14))
    s = bp(s, vow[0] * 0.75, vow[0] * 1.3) + 0.7 * bp(s, vow[1] * 0.85, vow[1] * 1.2) + 0.25 * bp(s, 2300, 3300) + 0.25 * bp(s, 90, 500)
    F(at, s * np.minimum(1, x / 0.03) * np.minimum(1, (d - x) / 0.06), g, pan)


def snore(at, g=0.5, d=0.95):  # enormous, soft, and coming from everywhere
    n = int(d * SR)
    x = np.arange(n) / SR
    f = 38 + 7 * np.sin(np.pi * x / d)
    rr = np.clip(np.sin(2 * np.pi * (15 + 5 * x / d) * x), 0, 1) ** 1.5
    s = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.8 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * (0.55 + 0.45 * rr) + 1.1 * bp(noise(d), 90, 420) * rr
    F(at, s * np.sin(np.pi * x / d) ** 0.8, g)
    k = int(0.55 * SR)
    y = np.arange(k) / SR
    F(at + d + 0.05, (bp(noise(0.55), 300, 1300) + 0.5 * np.sin(2 * np.pi * np.cumsum(330 - 190 * y / 0.55) / SR)) * np.sin(np.pi * y / 0.55), 0.30 * g)


# --- 0: a very small island in a very big sea
a = t[0]
sea(a, 5.0, 0.20)
gull(a + 0.25, 0.10)
M(a, strings((48, 55, 64, 67, 74), 2.05, 0.35, 0.3, 2800), 0.75)
for i, m in enumerate((72, 76, 79, 83, 86, 91)):
    M(a + 0.10 + 0.13 * i, celesta(m), 0.16)
calypso(a + 0.95, a + 3.38, 0.75, 0, light=True)
F(a + 1.95, whoosh(0.30, 300, 2600), 0.28)
clac(a + 3.52, 0.55)
clac(a + 3.74, 0.65)
scuttle(a + 2.95, a + 3.25, 0.06)
M(a + 3.98, horn((60, 64, 68), 0.30), 0.9)
calypso(a + 4.22, a + 5.0, 1.0, 0, tune=False)
# --- 1: the shoe
a = t[1]
sea(a, t[2] - a, 0.13, ph=2)
calypso(a, a + 0.93, 0.85, 0)
for i in range(9):  # tiptoe
    M(a + 0.96 + 0.062 * i, pizz(72 + (i % 3) * 2 + i), 0.26)
scuttle(a + 0.95, a + 1.48, 0.12)
F(a + 1.46, whoosh(0.12, 500, 3000), 0.22)
pop(a + 1.52, 62, 0.55)
M(a + 2.02, horn((55, 58, 63), 0.20), 0.7)
scuttle(a + 1.95, t[2], 0.12, 14)
for i in range(6):  # a boot that walks
    F(a + 2.0 + 0.26 * i, bp(noise(0.08), 120, 900) * env(int(0.08 * SR), 0.002, 0.02), 0.22, 0.3)
calypso(a + 2.25, t[2], 0.9, 2)
# --- 2: stone, head, claw
a = t[2]
sea(a, t[3] - a, 0.10, ph=1)
calypso(a, a + 0.55, 0.8, 4, tune=False)
for i in range(10):
    M(a + 0.60 + 0.095 * i, Q.snare(0.07), 0.05 + 0.014 * i)
F(a + 1.42, whoosh(0.20, 300, 2400), 0.35)
knock(a + 1.62, 1.0)
rattle(a + 1.66, 7, 0.045, 780, 0.30)
F(a + 1.78, bp(noise(0.12), 100, 700) * env(int(0.12 * SR), 0.002, 0.03), 0.5)
for i, m in enumerate((55, 54)):
    M(a + 1.86 + 0.16 * i, horn((m, m + 4), 0.14), 0.7)
F(a + 2.62, whoosh(0.22, 300, 2400), 0.30)
F(a + 2.86, tone(196, 0.7, ((1, 1), (2.7, 0.7), (5.1, 0.3)), a=0.0006, d=0.13), 0.75)  # tonc
knock(a + 2.86, 0.8)
for i in range(7):  # little birds
    M(a + 2.95 + 0.075 * i, celesta(91 + (i % 3) * 2 - (i % 2) * 3), 0.15)
clac(a + 3.86, 0.9)
F(a + 3.88, creak(0.16), 0.30)
pop(a + 3.90, 76, 0.45)
for i, m in enumerate((72, 76, 79, 84)):
    M(a + 3.94 + 0.055 * i, marimba(m), 0.36)
splash(a + 3.92, 0.10, 0.3)
calypso(a + 4.20, t[3], 0.9, 0, tune=False)
# --- 3: who is fishing whom
a = t[3]
sea(a, 1.2, 0.14)
F(a, creak(1.0), 0.32)
for i in range(8):
    M(a + 0.03 + 0.14 * i, timp(36 + i // 2), 0.30 + 0.05 * i)
splash(a + 0.05, 0.22, 0.8, 0.5)
voz(a + 0.60, 0.42, (220, 310, 330), 0.16)
F(a + 1.05, whoosh(0.18, 300, 4200), 0.45)
b = a + 1.18
calypso(b, t[4], 1.35, 0, up=5, beat=0.122)
rush(b, t[4] - b, 0.40, 400, 6000)
F(b, (lambda n: bp(noise(n), 300, 3800))(t[4] - b), 0.16)
voz(b + 0.10, 0.95, (330, 440, 500, 470, 520), 0.20, vib=0.03)
splash(b + 0.28, 0.35, 0.6, 0.4)
splash(b + 1.40, 0.60, 0.7, 0.5)
# --- 4: a message!
a = t[4]
sea(a, t[5] - a, 0.12, ph=2)
calypso(a, a + 0.72, 0.8, 0)
F(a + 0.72, creak(0.22), 0.20)
pop(a + 0.99, 79, 0.75)
for i, m in enumerate((79, 83, 86, 91, 95, 98)):
    M(a + 1.12 + 0.10 * i, celesta(m), 0.22)
F(a + 1.12, bp(noise(0.8), 2500, 9000) * np.repeat(Q.rng.uniform(0.2, 1, 80), int(0.8 * SR) // 80 + 1)[: int(0.8 * SR)], 0.10)
M(a + 1.20, strings((55, 62, 67, 71), 1.1, 0.5, 0.05, 3400), 0.75)
F(a + 2.32, whoosh(0.20, 900, 5000), 0.18)
for i, (m, d) in enumerate(((58, 0.20), (57, 0.20), (56, 0.20), (55, 0.60))):  # oh
    M(a + 3.02 + 0.24 * i, horn((m, m - 5), d), 0.8)
pop(a + 2.88, 70, 0.4)
scuttle(a + 2.7, a + 2.95, 0.10)
clac(a + 3.95, 0.20)
# --- 5: storm
a = t[5]
d = t[6] - a
F(a, bp(noise(d), 1800, 9000), 0.13)
n = int(d * SR)
x = np.arange(n) / SR
F(a, bp(noise(d), 160, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * x)) + 0.5 * bp(noise(d), 500, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.9 * x + 1)), 0.34)
for i in range(3):
    splash(a + 0.35 + 1.35 * i, 0.45, 1.1, 0.4 * (-1) ** i)
for q in (1.30, 3.05):
    bang(a + q, 0.95, 1.0)
    boom(a + q + 0.05, 0.6)
F(a + 0.05, creak(1.0), 0.30)
F(a + 2.2, creak(1.0), 0.30)
for i in range(int(d / 0.17)):
    M(a + 0.17 * i, timp((33, 33, 36, 33, 38, 33)[i % 6]), 0.40 if i % 3 == 0 else 0.24)
    M(a + 0.17 * i, strings((57 + (i % 4) * (1 if i % 8 < 4 else -1), 45), 0.16, 0.01, 0.04, 3000), 0.55)
M(a + 1.30, horn((45, 52, 57, 60), 0.9), 1.0)
M(a + 3.05, horn((44, 51, 56, 59), 0.9), 1.0)
flap(a + 0.1, d - 0.3, 11, 0.16)
voz(a + 1.75, 0.7, (420, 380, 430, 390), 0.12, vib=0.05)
# --- 6: row, row, row
a = t[6]
sea(a, 2.05, 0.16, 0.8)
for i in range(4):
    b = a + 0.10 + 0.66 * i
    if b < a + 1.95:
        splash(b + 0.10, 0.26, 0.45, -0.3)
        F(b + 0.30, creak(0.22), 0.16)
        F(b, bp(noise(0.25), 200, 900) * np.sin(np.linspace(0, np.pi, int(0.25 * SR))), 0.12)
calypso(a, a + 2.02, 1.0, 0, beat=0.165)
F(a + 2.05, bp(noise(0.35), 100, 1500) * env(int(0.35 * SR), 0.002, 0.09), 0.5)
knock(a + 2.06, 0.7)
M(a + 2.12, horn((60, 64, 67, 72), 0.5), 1.0)
voz(a + 2.15, 0.7, (300, 420, 400), 0.16)
for i in range(3):
    F(a + 2.55 + 0.22 * i, bp(noise(0.12), 700, 4000) * env(int(0.12 * SR), 0.01, 0.03), 0.18)
gull(a + 3.35, 0.09, -0.4, 4)
for i, (m, q) in enumerate(((60, 3.30), (59, 3.62), (58, 3.94), (55, 4.26))):
    M(a + q, pizz(m), 0.42)
sea(a + 2.05, t[7] - a - 2.05, 0.10)
# --- 7: the sea lights up... and it snores
a = t[7]
sea(a, t[8] - a, 0.13, 0.30, 1)
M(a, strings((43, 50, 59, 62, 69), 1.95, 0.6, 0.4, 1900), 0.8)
for i, m in enumerate((74, 78, 81, 86, 85, 81, 90, 93, 86)):
    M(a + 0.10 + 0.21 * i, celesta(m), 0.19, 0.3 * (-1) ** i)
M(a + 0.10, piano(43, 2.4), 0.30)
snore(a + 1.98, 0.75, 0.75)
bubbles(a + 2.0, 1.2, 0.30, 26, 140, 520)
M(a + 1.95, strings((42, 49), 1.6, 0.3, 0.2, 700), 0.6)
# --- 8: wait... snores?
a = t[8]
sea(a, t[9] - a, 0.07, 0.30)
pop(a + 0.26, 67, 0.25)
pop(a + 0.66, 72, 0.32)
for i, (m, q) in enumerate(((57, 0.70), (58, 0.98), (57, 1.26))):
    M(a + q, pizz(m), 0.38)
clac(a + 1.06, 0.16)
clac(a + 1.20, 0.16)
snore(a + 1.52, 0.95, 0.62)
# --- 9: a ship!
a = t[9]
sea(a, t[10] - a, 0.14)
b = a + 1.75
calypso(a, a + 1.50, 1.3, 0, up=2, beat=0.125)
for i in range(3):
    F(a + 0.02 + 0.52 * i, bp(noise(0.14), 90, 900) * env(int(0.14 * SR), 0.002, 0.03), 0.5)
    voz(a + 0.10 + 0.52 * i, 0.30, (380, 470, 430), 0.18)
M(a + 0.55, strings((41, 48), 0.9, 0.1, 0.2, 500), 1.2)  # its horn, far away
n = int((t[10] - b + 0.1) * SR)
x = np.arange(n) / SR
F(b, (bp(noise(n / SR), 25, 130) * 1.6 + 0.6 * np.sin(2 * np.pi * 41 * x) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * x))) * np.minimum(1, x / 0.25), 0.62)
F(b, bp(noise(n / SR), 300, 1600) * np.minimum(1, x / 0.5), 0.12)
for i in range(11):
    M(b + 0.145 * i, timp(29 + i // 2), 0.35 + 0.04 * i)
M(b, strings((41, 47, 53, 59, 62), t[10] - b, 0.6, 0.05, 3000), 1.0)
F(a + 2.28, bp(noise(0.16), 80, 700) * env(int(0.16 * SR), 0.002, 0.04), 0.6)  # sat down
for q in (2.59, 2.93):
    F(a + q, tone(210, 0.4, ((1, 1), (2.7, 0.6)), a=0.0006, d=0.07), 0.6)
    knock(a + q, 0.7)
voz(a + 2.0, 0.45, (330, 520), 0.15)
# --- 10: it was never an island
a = t[10]
d = t[11] - a
rush(a, 1.7, 0.65, 150, 6500, pts=((0, 0.5), (0.35, 1), (1.7, 0)))
splash(a + 0.15, 0.9, 1.6)
splash(a + 0.75, 0.5, 1.0, -0.4)
boom(a + 0.12, 0.8)
M(a + 0.05, timp(31), 1.0)
M(a + 0.10, horn((43, 50, 55, 59, 62), 1.1), 1.3)
M(a + 0.10, strings((43, 55, 62, 67, 71, 74), 2.3, 0.15, 0.4, 3600), 1.25)
for i, m in enumerate((67, 71, 74, 79, 83, 86, 91)):
    M(a + 0.95 + 0.07 * i, celesta(m), 0.24)
for i in range(9):
    drip(a + 1.2 + 0.17 * i, 0.10, 0.3 * (-1) ** i)
n = int(1.0 * SR)
x = np.arange(n) / SR
s = sum(np.sin(2 * np.pi * np.cumsum((88 + 46 * np.sin(np.pi * x) ** 2) * j) / SR) / j for j in (1, 2, 3, 4))
F(a + 1.45, s * np.sin(np.pi * x) ** 0.7, 0.30)  # "mmmh": good morning
b = a + 2.55
calypso(b, TOTAL - 0.55, 0.9, 0, light=True, beat=0.16)
sea(b, TOTAL - b, 0.12)
gull(b + 0.4, 0.07, 0.5, 2)
M(b + 0.45, strings((41, 48), 0.6, 0.1, 0.2, 500), 0.9)
for i, m in enumerate((84, 88, 91)):
    M(a + 5.02 + 0.05 * i, celesta(m), 0.30)  # a wink
M(TOTAL - 0.50, marimba(60), 0.6)
M(TOTAL - 0.50, marimba(67), 0.5)
M(TOTAL - 0.32, marimba(72), 0.7)
M(TOTAL - 0.32, conga(False), 0.5)
Q.mixdown(H, OUT, T)
