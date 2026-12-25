"""Score and sound effects of "100 días en un tren que no puede parar": a wooden toy band (upright piano, toy glockenspiel, tuba, snare with brushes) that runs at the speed of the wheels."""

import pathlib
import sys

import numpy as np

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
import film3d.lib.score as Q  # noqa: E402
from film3d.lib.score import F, M, SR, bang, boom, bp, celesta, clank, creak, env, horn, hz, knock, noise, piano, pizz, pop, rattle, rush, squeak, strings, tick, timp, tone, whoosh  # noqa: E402

PAD = [0.40, 0.55, 0.55, 0.62, 0.50, 0.55, 0.55, 0.60, 0.75, 0.65, 1.20]
OUT = sys.argv[1] if len(sys.argv) > 1 else H
T, TOTAL = Q.begin(H, PAD, 31)
t = T + [TOTAL]
B = 0.142  # an eighth: the wheels, too
# bass, chord
CH = ((48, (64, 67, 72)), (55, (62, 65, 71)), (48, (64, 67, 72)), (57, (60, 64, 69)), (53, (60, 65, 69)), (48, (64, 67, 72)), (55, (62, 65, 71)), (48, (64, 67, 72)))
TUNE = ((79, 1), (76, 1), (72, 1), (76, 1), (79, 2), (84, 2), (83, 1), (79, 1), (74, 1), (79, 1), (77, 2), (74, 2), (76, 1), (77, 1), (79, 1), (81, 1), (79, 2), (76, 2), (84, 1), (81, 1), (76, 1), (72, 1), (81, 2), (69, 2), (77, 1), (81, 1), (84, 1), (86, 1), (88, 2), (84, 2), (79, 1), (81, 1), (79, 1), (76, 1), (72, 2), (76, 2), (74, 1), (79, 1), (83, 1), (86, 1), (83, 2), (79, 2), (84, 1), (79, 1), (76, 1), (79, 1), (72, 4))


def toy(m, g=1.0, d=0.6):  # a toy piano: little steel rods
    n = int(d * SR)
    x = np.arange(n) / SR
    f = hz(m)
    return g * (np.sin(2 * np.pi * f * x) * np.exp(-x / 0.16) + 0.5 * np.sin(2 * np.pi * 2.76 * f * x) * np.exp(-x / 0.05) + 0.22 * np.sin(2 * np.pi * 5.4 * f * x) * np.exp(-x / 0.018)) * np.minimum(1, x / 0.0012)


def tuba(m, d=0.2):
    return horn((m, m + 12), d) * 0.8


def chug(a, b, g=0.16, every=B * 2, end=None):  # tsh-tsh-tsh-tsh and the joints of the rails
    """end: the gap between puffs at the end, when it slows down."""
    x, k = a, 0
    while x < b:
        u = (x - a) / max(0.01, b - a)
        st = every if end is None else every + (end - every) * u**1.6
        ac = 1.0 if k % 4 == 0 else 0.62
        d = min(0.20, st * 0.9)
        F(x, bp(noise(d), 500 if k % 2 else 380, 3400) * env(int(d * SR), 0.004, 0.045), g * ac * 1.3)
        if k % 4 in (0, 1):
            F(x + 0.02, bp(noise(0.05), 120, 700) * env(int(0.05 * SR), 0.0008, 0.012), g * 1.9, 0.15)
            F(x + 0.02, tone(310, 0.10, ((1, 1), (2.7, 0.4)), a=0.0006, d=0.02), g * 0.35, 0.15)
        x += st
        k += 1


def rag(a, b, g=1.0, k0=0, up=0, beat=B, tune=True, low=True, chords=True):
    k, x = k0 * 8, a
    while x < b - 0.04:
        r, c = CH[(k // 8) % 8]
        q = k % 8
        if low and q in (0, 4):
            M(x, tuba((r if q == 0 else r - 5 if r > 52 else r + 7) - 12 + up, beat * 1.5), 0.60 * g)
        if chords and q in (2, 6):
            for m in c:
                M(x, piano(m + up, 0.30), 0.13 * g, -0.2)
            M(x, Q.brush(0.09), 0.13 * g, -0.1)
        if q % 2:
            M(x, Q.hat(0.04), 0.06 * g, 0.25)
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
            M(x, toy(m + up), 0.26 * g, 0.15)
            M(x, piano(m - 12 + up, 0.35), 0.13 * g, 0.05)
            x += q * beat
            i += 1


def toot(at, d=0.5, g=0.30, up=0, pan=0.0):  # its whistle: three pipes and a lot of air
    n = int(d * SR)
    x = np.arange(n) / SR
    e = np.minimum(1, x / 0.05) * np.minimum(1, (d - x) / 0.09)
    f = 1 - 0.035 * np.exp(-x / 0.06) - 0.03 * np.clip((x - d + 0.12) / 0.12, 0, 1)
    s = 0
    for m in (69, 73, 76):
        ph = 2 * np.pi * np.cumsum(hz(m + up) * f * (1 + 0.003 * np.sin(2 * np.pi * 6 * x))) / SR
        s = s + np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    F(at, (0.30 * s + 0.5 * bp(noise(d), 900, 5000)) * e, g, pan)


def baa(at, d=0.6, g=0.24, f=300, pan=0.15):  # what the driver thinks about it
    n = int(d * SR)
    x = np.arange(n) / SR
    ff = f * (1 + 0.10 * np.exp(-x / 0.06) - 0.12 * x / d) * (1 + 0.045 * np.sin(2 * np.pi * 9.5 * x))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    s = sum(np.sin(j * ph) / j**0.55 for j in range(1, 18))
    s = bp(s, 600, 1000) + 0.9 * bp(s, 1500, 2100) + 0.35 * bp(s, 2500, 3500) + 0.2 * bp(s, 150, 500)
    F(at, s * (0.72 + 0.28 * np.sin(2 * np.pi * 9.5 * x + 0.6)) * np.minimum(1, x / 0.025) * np.minimum(1, (d - x) / 0.10), g, pan)


def moo(at, d=0.9, g=0.25, pan=0.0):
    n = int(d * SR)
    x = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(128 + 34 * np.sin(np.pi * np.minimum(1, x / d * 1.2)) - 20 * x / d) / SR
    s = sum(np.sin(j * ph) / j**0.8 for j in range(1, 16))
    F(at, (bp(s, 100, 480) + 0.5 * bp(s, 600, 950)) * np.sin(np.pi * x / d) ** 0.6, g, pan)


def crunch(at, n=4, g=0.24, dt=0.105, dry=True):  # paper, or wool
    for i in range(n):
        d = 0.07
        F(at + dt * i, bp(noise(d), 1500 if dry else 300, 8000 if dry else 1800) * env(int(d * SR), 0.003, 0.018) * np.repeat(Q.rng.uniform(0.1, 1, 24), int(d * SR) // 24 + 1)[: int(d * SR)], g * (1 - 0.1 * i), 0.15)
        F(at + dt * i, tone(230 - 12 * (i % 2), 0.05, ((1, 1), (2, 0.4)), a=0.002, d=0.012), g * 0.5, 0.15)


def ratchet(at, n=9, dt=0.055, g=0.26, up=0.0):  # a big clockwork key
    for i in range(n):
        F(at + dt * i, tick(1500 + 40 * i * up), g * (0.7 + 0.3 * (i % 2)))
        F(at + dt * i, tone(620 + 18 * i * up, 0.05, ((1, 1), (2.76, 0.6), (5.4, 0.3)), a=0.0005, d=0.012), g)
        F(at + dt * i, bp(noise(0.03), 300, 1500) * env(int(0.03 * SR), 0.0006, 0.007), g)


def fire(a, d, g=0.2):
    F(a, bp(noise(d), 60, 420) * np.minimum(1, np.arange(int(d * SR)) / SR / 0.05), g)
    for _ in range(int(d * 16)):
        F(a + Q.rng.uniform(0, d - 0.03), bp(noise(0.02), 1500, 7000) * env(int(0.02 * SR), 0.0004, 0.004), g * Q.rng.uniform(0.3, 1.3), Q.rng.uniform(-0.3, 0.3))


def steps(a, b, dt, g=0.3, wood=True):
    x, i = a, 0
    while x < b:
        F(x, bp(noise(0.07), 150 if wood else 300, 900 if wood else 2500) * env(int(0.07 * SR), 0.001, 0.016), g, 0.1 * (-1) ** i)
        x += dt
        i += 1


def bed(a, b, g=0.10):  # the carriage, from inside
    d = b - a
    x = np.arange(int(d * SR)) / SR
    F(a, bp(noise(d), 50, 260) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.5 * x)), g * 1.6)


# --- 0: run for it
a, c = t[0], t[0] + 1.72
rag(a, a + 1.10, 0.95, 0)
chug(a, a + 1.72, 0.17)
steps(a, a + 1.05, 0.118, 0.34, False)
F(a + 1.05, whoosh(0.30, 300, 3000), 0.40)
knock(a + 1.40, 0.9)
clank(a + 1.41, 520, 0.22, 0.25)
M(a + 1.42, horn((60, 64, 67, 72), 0.22), 0.9)
toot(c + 0.02, 0.62, 0.42)
rush(c, 1.35, 0.50, 60, 5000, pts=((0, 0.1), (0.85, 1), (1.35, 0.25)))
F(c + 0.2, bp(noise(1.1), 30, 160) * np.sin(np.linspace(0, np.pi, int(1.1 * SR))) ** 0.7, 0.75)
chug(c, t[1], 0.24, B * 1.4)
for i in range(8):
    M(c + 0.16 * i, timp(36 + (i % 2) * 7), 0.35)
M(c + 0.02, strings((48, 55, 64, 67, 72), 1.25, 0.05, 0.15, 3200), 0.9)
# --- 1: the brake
a = t[1]
bed(a, t[2])
chug(a, t[2], 0.09)
rag(a, a + 0.56, 0.75, 1)
F(a + 0.55, creak(0.80), 0.42)
for i in range(7):
    M(a + 0.60 + 0.105 * i, pizz(60 + i), 0.30 + 0.03 * i)
bang(a + 1.38, 0.55, 0.3)
clank(a + 1.38, 760, 0.45, 0.5)
F(a + 1.40, whoosh(0.34, 300, 2400), 0.30)
knock(a + 1.76, 1.0)
rattle(a + 1.80, 6, 0.05, 1500, 0.16)
F(a + 1.76, bp(noise(0.16), 70, 700) * env(int(0.16 * SR), 0.002, 0.04), 0.6)
for i, (m, q) in enumerate(((58, 2.14), (57, 2.40))):
    M(a + q, horn((m, m - 6), 0.20), 0.85)
M(a + 2.68, horn((52, 55, 58), 0.50), 1.0)
squeak(a + 2.70, 88, 0.12)
# --- 2: the driver
a, c = t[2], t[2] + 1.50
chug(a, t[3], 0.13)
fire(a, t[3] - a, 0.07)
for i, (m, q) in enumerate(((60, 0.0), (63, 0.28), (62, 0.56), (65, 0.84))):  # careful...
    M(a + q, pizz(m), 0.42)
    M(a + q, pizz(m - 12), 0.3)
steps(a + 0.05, a + 0.8, 0.30, 0.20)
for i in range(3):
    knock(a + 0.98 + 0.15 * i, 0.26)
F(c - 0.12, whoosh(0.16, 500, 3500), 0.30)
M(c + 0.02, horn((59, 62, 65, 68), 0.45), 1.15)
M(c + 0.02, timp(35), 0.7)
baa(c + 0.42, 0.72, 0.40)
crunch(c + 0.08, 3, 0.16)
crunch(c + 1.16, 2, 0.12)
# --- 3: tickets, map, scarf
a = t[3]
bed(a, t[4])
chug(a, t[4], 0.08)
rag(a, a + 2.06, 0.80, 2)
for q, n, up in ((0.72, 5, 0), (1.42, 5, 3)):
    F(a + q - 0.12, whoosh(0.12, 600, 3500), 0.18)
    pop(a + q, 70 + up, 0.42)
    crunch(a + q + 0.06, n, 0.30)
F(a + 1.05, bp(noise(0.16), 2500, 9000) * env(int(0.16 * SR), 0.03, 0.05), 0.16)
pop(a + 2.12, 60, 0.5)
F(a + 2.18, creak(0.9), 0.24)
n = int(0.95 * SR)
x = np.arange(n) / SR
M(a + 2.18, np.sin(2 * np.pi * np.cumsum(180 + 420 * (x / 0.95) ** 1.6) / SR) * np.minimum(1, x / 0.05) * np.minimum(1, (0.95 - x) / 0.03), 0.10)
crunch(a + 2.30, 6, 0.22, 0.13, False)
M(a + 3.18, horn((55, 58, 61), 0.26), 0.8)
# --- 4: a cow, and the same cow
a, c = t[4], t[4] + 1.62
chug(a, t[5], 0.12)
rag(a, c - 0.02, 0.85, 4)
moo(a + 0.42, 0.95, 0.34, 0.1)
M(c, pizz(57), 0.45)
M(c + 0.28, pizz(56), 0.45)
moo(c + 0.40, 0.95, 0.34, 0.1)
M(c + 0.56, pizz(55), 0.45)
M(c + 0.86, pizz(54), 0.45)
M(c + 1.32, horn((49, 55, 58), 0.45), 0.8)
squeak(c + 1.34, 84, 0.10)
# --- 5: on the roof
a, c = t[5], t[5] + 2.42
rush(a, 3.1, 0.26, 300, 6500)
chug(a, t[6], 0.15, B * 1.7)
rag(a, a + 1.60, 1.15, 0, up=5, beat=0.120)
steps(a, a + 1.60, 0.165, 0.40, False)
F(a + 1.62, whoosh(0.40, 300, 3200), 0.45)
for i in range(6):
    M(a + 1.64 + 0.06 * i, celesta(77 + 3 * i), 0.20)
knock(a + 2.06, 0.9)
clank(a + 2.06, 300, 0.25, 0.2)
M(a + 2.08, horn((65, 69, 72, 77), 0.18), 1.0)
steps(a + 2.2, a + 2.6, 0.165, 0.40, False)
M(c + 0.02, horn((56, 59, 62, 65), 0.60), 1.25)
M(c + 0.02, timp(32), 0.8)
F(c + 0.18, whoosh(0.34, 200, 2600), 0.40)
knock(a + 2.98, 0.8)
rush(a + 3.04, t[6] - a - 3.0, 0.75, 60, 2200, pts=((0, 0.2), (0.12, 1), (t[6] - a - 3.0, 0.6)))
boom(a + 3.12, 0.6)
# --- 6: another train!
a, c = t[6], t[6] + 1.86
chug(a, t[7], 0.13, B * 1.7)
toot(a + 0.10, 0.26, 0.20, 7, 0.5)
toot(a + 0.42, 0.40, 0.20, 7, 0.5)
F(a + 0.36, bp(noise(0.18), 1200, 5000) * env(int(0.18 * SR), 0.02, 0.05), 0.20)
M(a, strings((50, 57, 62, 66), 1.4, 0.3, 0.1, 2600), 0.8)
for i in range(8):
    M(a + 0.10 + 0.16 * i, pizz((62, 66, 69, 74)[i % 4]), 0.30)
M(a + 1.38, horn((61, 64, 67, 70), 0.36), 1.0)
M(c, strings((55, 61, 64, 70), 0.72, 0.10, 0.05, 2600), 0.9)
F(c + 0.60, whoosh(0.30, 500, 5200), 0.40)
baa(c + 0.98, 0.70, 0.36)
rag(c + 0.94, t[7], 0.75, 0, tune=False)
for i, m in enumerate((79, 76, 72)):
    M(c + 0.94 + 0.142 * i, toy(m), 0.30)
# --- 7: burn it all. Not the cap
a = t[7]
fire(a, t[8] - a, 0.20)
chug(a, t[8], 0.10)
for i, (m, q) in enumerate(((57, 0.30), (56, 0.62), (55, 0.94), (50, 1.26))):
    M(a + q, pizz(m), 0.42)
rag(a + 1.62, a + 3.30, 1.05, 4, beat=0.118)
for q in (1.98, 2.36, 2.94):
    F(a + q - 0.06, whoosh(0.24, 300, 2600), 0.34)
    F(a + q + 0.24, bp(noise(0.55), 70, 1800) * env(int(0.55 * SR), 0.03, 0.14), 0.75)
    knock(a + q + 0.24, 0.6)
knock(a + 2.36, 0.8)
F(a + 2.36, tone(170, 0.3, ((1, 1), (2.7, 0.6)), a=0.0006, d=0.06), 0.5)
pop(a + 3.42, 62, 0.5)
M(a + 3.44, horn((56, 59, 62, 65), 0.30), 1.05)
for i in range(4):  # mine! mine!
    F(a + 3.62 + 0.21 * i, creak(0.16), 0.26)
    M(a + 3.62 + 0.21 * i, pizz(66 + 2 * (i % 2)), 0.36)
baa(a + 3.72, 0.55, 0.22, 270)
# --- 8: slower... slower...
a = t[8]
stop = 1.85 + 0.95
chug(a, a + stop - 0.02, 0.20, 0.24, 0.62)
x, k, bt = a, 0, B
i = 0
while x < a + stop - 0.12:  # the band runs down with it
    u = (x - a) / stop
    m, q = TUNE[i % len(TUNE)]
    dn = -7 * u * u
    M(x, toy(m) if u < 0.05 else np.interp(np.arange(0, int(0.6 * SR), 2 ** (dn / 12)), np.arange(int(0.6 * SR)), toy(m)), 0.30, 0.1)
    if i % 2 == 0:
        M(x, tuba(36, 0.18), 0.5 * (1 - 0.5 * u))
    x += q * bt * (1 + 1.9 * u * u)
    i += 1
for q in range(7):  # the key
    F(a + stop * (1 - (1 - q / 7) ** 1.0) * 0.98, tick(1300 - 70 * q), 0.16)
F(a + stop - 0.42, creak(0.42), 0.30)
clank(a + stop, 210, 0.55, 0.6)
knock(a + stop, 0.9)
F(a + stop + 0.05, bp(noise(0.55), 1200, 7000) * env(int(0.55 * SR), 0.02, 0.16), 0.30)
M(a + stop + 0.42, pizz(60), 0.36)
# --- 9: silence. Night. A hand
a, c = t[9], t[9] + 1.95
for i, q in enumerate((0.18, 0.62)):
    F(a + q, tick(1900), 0.06)
F(a + 1.00, bp(noise(0.10), 90, 1200) * env(int(0.10 * SR), 0.001, 0.02), 0.8)  # clac: the light
M(a + 1.02, piano(28, 2.4), 0.55)
M(a + 1.02, piano(34, 2.4), 0.35)
M(a + 1.05, strings((38, 44), 1.2, 0.4, 0.2, 700), 0.8)
n = int((t[10] - c) * SR)
x = np.arange(n) / SR
F(c, (bp(noise(n / SR), 25, 120) * 1.5 + 0.6 * np.sin(2 * np.pi * np.cumsum(60 - 22 * x / x[-1]) / SR)) * np.minimum(1, x / 0.3), 0.62)
F(c, bp(noise(n / SR), 200, 1400) * np.minimum(1, x / 0.8), 0.10)
for i in range(9):
    M(c + 0.18 * i, timp(29 + i // 2), 0.30 + 0.06 * i)
M(c, strings((41, 47, 53, 59, 62, 65), t[10] - c - 0.02, 0.9, 0.03, 3200), 1.05)
baa(c + 0.35, 0.8, 0.24, 360)
boom(c + 1.28, 0.55)
# --- 10: a toy
a = t[10]
c1, c2 = a + 1.22, a + 2.72
for i, m in enumerate((60, 64, 67, 72, 76, 79, 84)):
    M(a + 0.03 + 0.045 * i, celesta(m), 0.26)
M(a + 0.02, strings((48, 55, 64, 67, 72, 76), 1.9, 0.12, 0.5, 3400), 1.0)
M(a + 0.02, horn((60, 64, 67), 0.7), 0.7)
for i, (m, q) in enumerate(((79, 0.42), (84, 0.70), (83, 0.98), (79, 1.26), (76, 1.54), (77, 1.82), (79, 2.10), (74, 2.38))):  # a music box
    M(a + q, celesta(m), 0.24, 0.15)
    M(a + q, celesta(m - 12), 0.10, -0.2)
F(a + 0.10, bp(noise(4.2), 200, 900), 0.012)
for i in range(2):  # she winds it up
    ratchet(a + 0.62 + 0.62 * i, 8, 0.050, 0.17)
for i in range(5):
    ratchet(c1 + 0.02 + 0.60 * i, 8, 0.050, 0.26, 1.0 + 0.6 * i)
for i, f in enumerate((520, 610, 700)):  # a giggle
    n = int(0.09 * SR)
    x = np.arange(n) / SR
    for q in (0.0, 0.42):
        F(a + 0.22 + 0.13 * i + q * 0, sum(np.sin(2 * np.pi * f * j * x) / j**1.4 for j in range(1, 6)) * np.sin(np.pi * x / 0.09), 0.035)
M(c2, strings((43, 50, 55, 59, 62), 1.45, 0.6, 0.05, 2600), 0.7)
g0 = a + 4.25
toot(g0 - 0.10, 0.42, 0.34)
clank(g0, 300, 0.30, 0.3)
chug(g0 + 0.05, TOTAL, 0.22, 0.34, 0.20)
rag(g0 + 0.10, TOTAL - 0.02, 1.0, 0, beat=0.150)
Q.mixdown(H, OUT, T)
