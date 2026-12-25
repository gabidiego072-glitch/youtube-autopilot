"""Score and sound effects of "100 días de asedio": a saltarello for lute, recorder and drum, and a hen with opinions."""

import pathlib
import sys

import numpy as np

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
import film3d.lib.score as Q  # noqa: E402
from film3d.lib.score import F, M, SR, bang, boom, bp, celesta, clank, creak, drip, env, flap, grit, guitar, horn, hz, knock, noise, piano, pizz, pop, rattle, rush, shaped, snare, step, strings, tick, timp, tone, whoosh  # noqa: E402

PAD = [0.40, 0.42, 0.42, 0.42, 0.50, 0.42, 0.42, 0.55, 0.65, 0.45, 1.0]
OUT = sys.argv[1] if len(sys.argv) > 1 else H
T, TOTAL = Q.begin(H, PAD, 47)
t = T + [TOTAL]
B = 0.145  # an eighth of the 6/8
CH = ((38, (57, 62, 65)), (38, (57, 62, 65)), (36, (55, 60, 64)), (36, (55, 60, 64)), (41, (57, 60, 65)), (36, (55, 60, 64)), (38, (57, 62, 65)), (33, (57, 61, 64)))
TUNE = ((74, 2), (76, 1), (77, 2), (74, 1), (76, 1), (74, 1), (72, 1), (74, 3), (72, 2), (74, 1), (76, 2), (72, 1), (74, 1), (72, 1), (71, 1), (72, 3), (77, 2), (79, 1), (81, 2), (77, 1), (79, 1), (77, 1), (76, 1), (79, 3), (77, 1), (76, 1), (74, 1), (73, 2), (69, 1), (74, 6))


def recorder(m, d, g=1.0):
    n = int(d * SR)
    x = np.arange(n) / SR
    f = hz(m) * (1 + 0.006 * np.sin(2 * np.pi * 5.4 * x) * np.minimum(1, x / 0.18))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.16 * np.sin(3 * ph) + 0.30 * bp(noise(d), 1500, 5200) * np.exp(-x / 0.02)
    return g * s * np.minimum(1, x / 0.018) * np.minimum(1, (d - x) / 0.03)


def drum(g=1.0, hi=False):  # a hand drum
    n = int(0.22 * SR)
    x = np.arange(n) / SR
    f = 175 if hi else 92
    return g * (np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-x / 0.012))) / SR) * np.exp(-x / (0.035 if hi else 0.075)) + 0.25 * bp(noise(0.22), 900, 5000) * np.exp(-x / 0.010))


def dance(a, b, g=1.0, k0=0, tune=True, up=0, beat=B, soft=False, drums=True):
    k, x = k0 * 6, a
    while x < b - 0.04:
        r, c = CH[(k // 6) % 8]
        q = k % 6
        if q == 0:
            M(x, guitar(r + 12 + up, 0.6), 0.34 * g, -0.15)
        if q in (2, 3, 5) or (soft and q in (1, 4)):
            M(x, guitar(c[(k // 2) % 3] + up, 0.5), 0.20 * g, 0.2)
            if not soft:
                M(x, guitar(c[(k // 2 + 1) % 3] + up, 0.4), 0.14 * g, 0.25)
        if drums and not soft:
            if q in (0, 3):
                M(x, drum(), (0.30 if q == 0 else 0.20) * g)
            if q in (2, 5):
                M(x, drum(1, True), 0.12 * g, 0.2)
        k += 1
        x += beat
    if tune:
        i = n = 0
        while n < k0 * 6:
            n += TUNE[i % len(TUNE)][1]
            i += 1
        x = a
        while x < b - 0.10:
            m, q = TUNE[i % len(TUNE)]
            d = min(q * beat, b - x)
            M(x, recorder(m + up, d * 0.94), (0.075 if soft else 0.105) * g, -0.2)
            x += q * beat
            i += 1


def cluck(at, n=1, g=0.30, pan=0.2, f=1.0, dt=0.15, last=False):  # "co, co, co... coooc!"
    for i in range(n):
        big = last and i == n - 1
        d = 0.34 if big else 0.085
        k = int(d * SR)
        x = np.arange(k) / SR
        ff = f * ((420 + 520 * np.sin(np.pi * np.minimum(1, x / 0.20)) ** 1.4) if big else (460 + 170 * np.sin(np.pi * x / d)))
        ph = 2 * np.pi * np.cumsum(ff * (1 + 0.03 * np.sin(2 * np.pi * 31 * x))) / SR
        s = sum(np.sin(ph * j) / j ** 0.8 for j in (1, 2, 3, 4, 5))
        s = bp(s, 500, 3400) + 0.10 * bp(noise(d), 1200, 5000)
        F(at + dt * i, s * np.sin(np.pi * x / d) ** 0.7, g * (1.25 if big else 1), pan)


def crowd(at, d, g=0.3, f=1.0, pts=((0, 0.2), (0.3, 1), (1, 0.3))):  # a lot of men shouting, softly
    n = int(d * SR)
    x = np.arange(n) / SR
    s = np.zeros(n)
    for i in range(9):
        f0 = f * (118 + 13 * i) * (1 + 0.05 * np.sin(2 * np.pi * (0.7 + 0.13 * i) * x + i))
        ph = 2 * np.pi * np.cumsum(f0) / SR
        s += sum(np.sin(j * ph + i * j) / j for j in range(1, 8)) * (0.7 + 0.3 * np.sin(2 * np.pi * (3 + 0.6 * i) * x + i))
    s = bp(s, 350, 1500) + 0.5 * bp(s, 150, 420) + 0.6 * bp(noise(d), 400, 2200)
    F(at, shaped(s / 6, *[(q * d, v) for q, v in pts]), g)


def march(a, b, every=0.30, g=0.35):
    x = a
    while x < b:
        F(x, bp(noise(0.16), 60, 900) * env(int(0.16 * SR), 0.004, 0.045), g)
        F(x + 0.01, bp(noise(0.10), 2500, 8000) * env(int(0.10 * SR), 0.004, 0.02), 0.12 * g)
        x += every


def fly(at, d=0.9, g=0.25):  # something round and heavy goes over
    n = int(d * SR)
    x = np.arange(n) / SR
    F(at, np.sin(2 * np.pi * np.cumsum(1150 * np.exp(-x / 0.8)) / SR) * np.sin(np.pi * x / d) ** 1.2, 0.35 * g)
    F(at, whoosh(d, 300, 2600), g)


def chord(at, ms, g=0.25, d=0.9, st=0.05):
    for i, m in enumerate(ms):
        M(at + st * i, guitar(m, 1.0), g)
    M(at, strings(ms, d, 0.05, 0.4), 0.6 * g)


def fire(a, d, g=0.10):
    F(a, bp(noise(d), 150, 900), g * 0.35)
    x = a
    while x < a + d - 0.05:
        F(x, bp(noise(0.03), 1200, 7000) * env(int(0.03 * SR), 0.0006, 0.006), g * Q.rng.uniform(0.5, 2.2), Q.rng.uniform(-0.4, 0.4))
        x += Q.rng.uniform(0.04, 0.22)


def wind(a, d, g=0.14):
    n = int(d * SR)
    x = np.arange(n) / SR
    s = bp(noise(d), 180, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.45 * x)) + 0.5 * bp(noise(d), 700, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.31 * x + 1))
    F(a, s * np.minimum(1, x / 0.2) * np.minimum(1, (d - x) / 0.2), g)


# --- 0: the whole army... and you
a = t[0]
for i in range(6):
    M(a + 0.02 + 0.29 * i, timp(26 if i % 2 == 0 else 33), 0.65 if i % 2 == 0 else 0.40)
march(a + 0.02, a + 2.3, 0.29, 0.40)
M(a + 0.10, horn((50, 57, 62), 0.5), 1.0)
M(a + 0.72, horn((50, 57, 62, 65), 1.1), 1.0)
crowd(a + 0.1, 2.3, 0.22)
M(a, strings((38, 45, 50, 53), 2.4, 0.2, 0.3, 1800), 0.5)
clank(a + 0.5, 520, 0.10, 0.3)
b = a + 2.35
for i in range(5):  # nibble, nibble
    F(b + 0.10 + 0.13 * i, tick(3000 + 200 * (i % 2)), 0.10)
for i, m in enumerate((62, 65, 64, 62, 61)):
    M(b + 0.05 + 0.25 * i, pizz(m), 0.30)
clank(a + 3.75, 330, 0.55, 0.9)  # the pot
F(a + 3.75, tone(560, 0.8, ((1, 1), (2.76, 0.5), (5.4, 0.25)), a=0.0005, d=0.18), 0.30)
cluck(a + 3.98, 2, 0.22)
for i in range(12):
    M(a + 4.05 + 0.10 * i, snare(0.08), 0.05 + 0.012 * i)
M(a + 4.32, horn((57, 61, 64, 69), 0.7), 1.0)
cluck(a + 4.92, 1, 0.30, last=True)
# --- 1: shut!
a = t[1]
F(a, creak(0.95), 0.30)
rush(a + 0.1, 0.95, 0.22)
crowd(a, 1.1, 0.20, pts=((0, 0.8), (0.8, 1), (1, 0)))
for i in range(8):
    M(a + 0.03 + 0.13 * i, timp(33 + (i % 2) * 5), 0.30 + 0.03 * i)
bang(a + 1.08, 0.85, 0.8)
F(a + 1.08, tone(74, 0.5, ((1, 1), (1.6, 0.5)), a=0.001, d=0.12), 0.8)
knock(a + 1.30, 1.0)
clank(a + 1.31, 240, 0.35, 0.4)
dance(a + 1.50, a + 3.38, 0.85, 0)
knock(a + 1.62, 0.5)
pop(a + 2.52, 74, 0.28)
pop(a + 3.30, 70, 0.20)
flap(a + 3.42, 0.35, 16, 0.35, 0.3)
cluck(a + 3.46, 3, 0.42, 0.3, 1.05, 0.12, last=True)
for i, m in enumerate((58, 57)):
    M(a + 3.90 + 0.18 * i, horn((m - 12, m), 0.17 if i == 0 else 0.4), 0.8)
# --- 2: helmets on brooms
a = t[2]
dance(a, a + 2.45, 1.0, 0, up=0)
for i, q in enumerate((0.10, 0.62, 1.10, 1.92)):
    clank(a + q, (620, 540, 660, 700)[i], 0.16, 0.35)
march(a, a + 2.4, 0.29, 0.10)
F(a + 2.55, creak(0.28), 0.18)
F(a + 2.62, whoosh(0.30, 300, 2200), 0.22)
clank(a + 2.95, 430, 0.55, 0.7)
bang(a + 2.96, 0.22, 0.2)
rattle(a + 3.02, 6, 0.06, 1900, 0.16)
M(a + 3.0, horn((49, 55, 61), 0.5), 0.8)
cluck(a + 3.22, 2, 0.24, -0.3)
# --- 3: the catapult throws... dinner
a = t[3]
F(a, creak(0.62), 0.34)
for i in range(5):
    M(a + 0.06 + 0.12 * i, snare(0.07), 0.08 + 0.03 * i)
F(a + 0.66, whoosh(0.22, 200, 2400), 0.55)
bang(a + 0.78, 0.55, 0.3)
rattle(a + 0.84, 7, 0.05, 900, 0.20)
fly(a + 0.80, 0.80, 0.35)
crowd(a + 0.85, 0.75, 0.24, 1.15)
b = a + 1.60
dance(b, t[4] - 0.45, 1.1, 0, up=5, beat=0.125)
for i, q in enumerate((2.00, 2.42, 2.84, 3.22)):
    fly(a + q - 0.42, 0.44, 0.16)
    F(a + q, tone((262, 294, 330, 392)[i], 0.6, ((1, 1), (2.7, 0.45), (5.2, 0.2)), a=0.0008, d=0.13), 0.42)
    F(a + q, bp(noise(0.12), 100, 900) * env(int(0.12 * SR), 0.002, 0.03), 0.6)
    pop(a + q + 0.02, 60 + 4 * i, 0.22)
for i in range(6):
    cluck(b + 0.12 + 0.30 * i, 1, 0.12, 0.5, 1.1)
fly(a + 3.05, 0.48, 0.2)
F(a + 3.52, tone(430, 0.9, ((1, 1), (2.76, 0.5), (5.4, 0.25)), a=0.0005, d=0.20), 0.55)
bang(a + 3.52, 0.35, 0.2)
M(a + 3.52, timp(38), 0.6)
chord(a + 3.60, (62, 66, 69, 74), 0.30, 0.6)
# --- 4: this way, please
a = t[4]
march(a, a + 1.6, 0.15, 0.55)
crowd(a, 1.65, 0.42, 1.0, ((0, 0.3), (0.8, 1), (1, 1)))
for i in range(11):
    M(a + 0.02 + 0.145 * i, timp(26 + (i % 2) * 7 + i // 4), 0.35 + 0.035 * i)
M(a, strings((50, 53, 57, 62), 1.6, 0.3, 0.05, 3400), 0.7)
b = a + 1.62
F(b - 0.05, creak(0.30), 0.22)
dance(b, b + 1.55, 1.15, 4, up=5, beat=0.115)
march(b, b + 1.7, 0.145, 0.40)
crowd(b + 0.1, 1.6, 0.30, 1.25, ((0, 1), (0.6, 0.7), (1, 0.1)))
fly(b + 0.2, 0.9, 0.25)
rush(b + 0.9, 0.8, 0.2)
flap(b + 1.65, 0.6, 14, 0.25, 0.4)
cluck(b + 1.75, 4, 0.30, 0.4, 1.05, 0.12, last=True)
M(b + 1.72, horn((53, 58, 62), 0.35), 0.8)
bang(b + 2.05, 0.22, 0.9)  # far away
rattle(b + 2.10, 5, 0.07, 700, 0.10)
# --- 5: at your orders, general
a = t[5]
dance(a, a + 1.35, 0.8, 0, soft=True, beat=0.165)
fire(a, 3.6, 0.05)
F(a + 1.44, tick(1900), 0.35)
F(a + 1.45, bp(noise(0.16), 900, 4000) * np.sin(np.linspace(0, np.pi, int(0.16 * SR))), 0.20)
cluck(a + 1.75, 2, 0.24, 0.3, 0.92)
for i in range(9):  # a small, solemn fanfare
    M(a + 2.02 + 0.07 * i, snare(0.06), 0.05 + 0.012 * i)
for i, (m, q, d) in enumerate(((62, 2.66, 0.14), (62, 2.82, 0.10), (62, 2.94, 0.10), (69, 3.06, t[6] - a - 3.06))):
    M(a + q, horn((m - 12, m - 5, m), d), 1.0)
F(a + 2.66, bp(noise(0.05), 700, 5000) * env(int(0.05 * SR), 0.001, 0.012), 0.5)
cluck(a + 3.16, 1, 0.30, 0.3, 0.85, last=True)
# --- 6: snow; soup from heaven
a = t[6]
wind(a, 4.0, 0.18)
x = a + 0.08
while x < a + 2.4:  # all those teeth
    F(x, tick(2900 if int(x * 100) % 2 else 2300), 0.10, 0.4 if int(x * 50) % 2 else -0.4)
    x += 0.055
for i, m in enumerate((74, 69, 65, 62, 61, 62)):
    M(a + 0.12 + 0.32 * i, celesta(m), 0.20)
M(a, strings((38, 45, 50, 53), 2.0, 0.4, 0.4, 1200), 0.45)
F(a + 2.05, creak(0.5), 0.14)
F(a + 2.7, creak(0.4), 0.12)
for i, m in enumerate((69, 74, 78, 81, 86, 90)):
    M(a + 2.55 + 0.09 * i, celesta(m), 0.24)
M(a + 2.60, strings((50, 57, 62, 66, 69), t[7] - a - 2.6, 0.4, 0.2, 2800), 0.8)
crowd(a + 3.40, 0.62, 0.13, 1.2)
# --- 7: up comes the firewood
a = t[7]
wind(a, 2.9, 0.12)
for i in range(4):
    F(a + 0.05 + 0.35 * i, creak(0.22), 0.13)
    M(a + 0.05 + 0.35 * i, pizz(57 + 2 * i), 0.24)
knock(a + 1.70, 0.6)
rattle(a + 1.74, 5, 0.05, 620, 0.18)
chord(a + 1.72, (62, 66, 69, 74), 0.34, 1.0, 0.06)
dance(a + 1.95, t[8], 0.8, 0, up=0, soft=True, tune=True, beat=0.15)
cluck(a + 2.32, 1, 0.22, 0.4)
# --- 8: nobody attacks tonight
a = t[8]
fire(a, 3.1, 0.13)
M(a, strings((38, 50, 57, 62, 66), 3.1, 0.5, 0.5, 1700), 0.6)
for i, (m, q) in enumerate(((66, 0.05), (69, 0.45), (74, 0.85), (73, 1.35), (69, 1.65), (71, 1.95), (69, 2.35))):
    M(a + q, piano(m, 1.4), 0.26)
    n = int(0.42 * SR)  # they hum along
    x = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * hz(m - 12 + v) * j * x * (1 + 0.004 * np.sin(2 * np.pi * 5 * x))) / j**1.6 for j in (1, 2, 3) for v in (0, 0.08, -12))
    M(a + q, s * np.sin(np.pi * x / 0.42) ** 0.6, 0.050, 0.2)
F(a + 0.9, tone(620, 0.5, d=0.12), 0.0)
# --- 9: in they come... with spoons!
a = t[9]
F(a + 0.20, creak(0.95), 0.32)
knock(a + 0.12, 0.6)
M(a, strings((50, 57, 62, 66), 1.4, 0.5, 0.1, 2600), 0.6)
for i in range(9):
    M(a + 0.45 + 0.11 * i, snare(0.07), 0.05 + 0.014 * i)
dance(a + 1.45, t[10], 1.2, 0, up=0)
M(a + 1.45, horn((50, 57, 62, 66), 0.5), 1.1)
crowd(a + 1.40, 1.9, 0.34, 1.2, ((0, 0.3), (0.25, 1), (1, 0.5)))
march(a + 1.2, t[10], 0.29, 0.22)
for i in range(6):
    F(a + 1.60 + 0.29 * i, tone(980 + 60 * (i % 2), 0.12, d=0.02), 0.16, 0.4 * (-1) ** i)  # wood on wood
cluck(a + 2.55, 2, 0.26, 0.3, last=True)
# --- 10: what is that?
a = t[10]
wind(a, TOTAL - a, 0.12)
M(a, strings((38, 45, 50), 1.2, 0.4, 0.2, 1200), 0.5)
F(a + 0.16, bp(noise(0.10), 1500, 6000) * env(int(0.10 * SR), 0.001, 0.02), 0.22)
cluck(a + 0.66, 1, 0.34, 0.1, 1.15, last=True)
b = a + 1.20
for i in range(int((TOTAL - b) / 0.36)):
    M(b + 0.36 * i, timp(26), 0.62)
    M(b + 0.36 * i + 0.18, timp(33), 0.28)
march(b, TOTAL - 0.2, 0.36, 0.42)
crowd(b, 1.3, 0.30, 0.9)
M(b, horn((38, 45, 50, 53), 1.0), 1.2)
M(b, strings((50, 53, 57, 62), 1.2, 0.1, 0.2, 2600), 0.7)
M(a + 2.40, strings((49, 55, 58, 64), 1.3, 0.2, 0.2, 1700), 0.6)
clank(a + 3.72, 560, 0.10, 0.3)
for i, m in enumerate((62, 65, 69, 73)):
    M(a + 3.70 + 0.12 * i, guitar(m, 1.2), 0.26)
cluck(a + 4.90, 1, 0.34, 0.1, 1.0, last=True)
M(TOTAL - 0.45, horn((50, 57, 62, 66), 0.42), 1.0)
M(TOTAL - 0.45, timp(38), 0.7)
_ = (boom, drip, grit, step)
Q.mixdown(H, OUT, T)
