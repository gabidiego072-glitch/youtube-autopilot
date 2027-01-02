"""Score and sound effects of "¿Y si los Reyes Magos se pierden...?": an own tune for bells, guitar and tambourine, the munching
of a camel and a clock that is always right, on the shot list of the picture."""

import pathlib
import re
import sys

import numpy as np

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
import film3d.lib.score as Q  # noqa: E402
from film3d.lib.score import F, M, SR, bang, boom, bp, brass, celesta, env, guitar, hat, heart, horn, knock, noise, pizz, pop, squeak, squeeze, strings, timp, tone, upright, whoosh  # noqa: E402,E501

src = (H / "shots.py").read_text()
PAD = [float(x) for x in re.search(r"^PAD = \[(.+?)\]", src, re.M).group(1).split(",")]
FLIP, PUSH, BITE, LASTG, PEEK = (float(re.search(rf"^{n} = ([\d.]+)", src, re.M).group(1)) for n in ("FLIP", "PUSH", "BITE", "LASTG", "PEEK"))
OUT = sys.argv[1] if len(sys.argv) > 1 else H
T, TOTAL = Q.begin(H, PAD, 61)
t = T + [TOTAL]
E = 0.165
TUNE = (67, 0, 72, 71, 72, 0, 74, 0, 76, 0, 74, 72, 71, 0, 67, 0, 69, 0, 74, 72, 74, 0, 76, 0, 77, 0, 76, 74, 72, 0, 0, 0)
ROOT = (48, 48, 55, 55, 53, 53, 43, 48)


def jingle(at, g=0.12):
    n = int(0.16 * SR)
    k = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * k + i) for i, f in enumerate((5200, 6450, 7900, 9300))) / 4
    F(at, (x + 0.5 * bp(noise(0.16), 5000, 12000)[:n]) * np.exp(-k / 0.035), g)


def groove(a, b, g=1.0, up=0, bells=True, run=False, e=E):
    i, x = 0, a
    while x < b - 0.05:
        d = b - x + 0.05
        if i % 4 == 0:
            M(x, upright(ROOT[(i // 4) % 8] - 12 + up, min(0.32, d)), 0.62 * g)
        if i % 2 == 0:
            jingle(x, 0.13 * g)
        if i % 4 == 2 or run:
            r = ROOT[(i // 4) % 8] + up
            for j, m in enumerate((r + 12, r + 16, r + 19)):
                M(x + 0.008 * j, guitar(m, min(0.28, d)), 0.20 * g)
            M(x, hat(0.03), 0.10 * g)
        n = TUNE[i % 32]
        if n:
            M(x, guitar(n + up, min(0.45, d)), 0.42 * g)
            if bells:
                M(x, celesta(n + 12 + up), 0.26 * g)
        x += e
        i += 1


def munch(at, n=4, g=0.25):
    for i in range(n):
        F(at + 0.21 * i, bp(noise(0.12), 400, 2600) * env(int(0.12 * SR), 0.01, 0.035), g)


def bray(at, g=0.20, d=0.6):  # the camel has an opinion
    n = int(d * SR)
    k = np.arange(n) / SR
    F(at, (np.sign(np.sin(2 * np.pi * np.cumsum(105 + 34 * np.sin(np.pi * k / d)) / SR)) * 0.5 + bp(noise(d), 200, 1500)[:n]) * np.sin(np.pi * k / d), g)


def clop(at, g=0.3):
    F(at, tone(420, 0.07, ((1, 1), (2.3, 0.5)), a=0.0005, d=0.018) + tone(170, 0.07, d=0.02), g)


def paper(at, d=0.3, g=0.3):
    n = int(d * SR)
    F(at, bp(noise(d), 1800, 9000)[:n] * (0.4 + 0.6 * np.abs(np.sin(np.arange(n) / SR * 2 * np.pi * 19))) * np.sin(np.pi * np.arange(n) / n), g)


def gasp(at, g=0.2):
    n = int(0.28 * SR)
    F(at, bp(noise(0.28), 900, 4200)[:n] * (np.arange(n) / n) ** 1.6, g)


# --- 0: at the door
a = t[0]
knock(a + 0.02, 0.9)
knock(a + 0.17, 0.9)
M(a + 0.02, squeeze([60, 64, 67], 0.3), 0.7)
groove(a + 0.30, t[1] - 0.05, 0.95)
for i in range(3):
    M(a + 0.35 + 0.12 * i, celesta((84, 88, 91)[i]), 0.35)
bray(a + 2.45, 0.16, 0.5)
squeak(a + 1.5, 99, 0.10)
# --- 1: the map
a = t[1]
paper(a + 0.05, 0.4, 0.28)
for i in range(7):
    M(a + 0.08 + 0.155 * i, pizz((64, 63, 62, 63, 64, 63, 62)[i]), 0.42)
F(a + FLIP - 0.02, whoosh(0.35, 500, 5200), 0.5)
paper(a + FLIP, 0.35, 0.5)
pop(a + FLIP + 0.22, 72, 0.45)
M(a + FLIP + 0.42, celesta(88), 0.45)
M(a + FLIP + 0.54, celesta(95), 0.45)
M(a + FLIP + 0.62, squeeze([60, 64, 67, 72], 0.4), 0.5)
F(a + 2.58, bp(noise(0.10), 700, 5000) * env(int(0.10 * SR), 0.001, 0.02), 0.8)  # slap
for i, m in enumerate((67, 66, 65)):
    M(a + 2.45 + 0.16 * i, brass(m, 0.15), 0.6)
# --- 2: make room
a = t[2]
groove(a, a + PUSH - 0.05, 0.7, bells=False)
for i in range(6):
    clop(a + 0.30 + 0.16 * i, 0.28 + 0.04 * i)
boom(a + PUSH + 0.36, 0.55)
bang(a + PUSH + 0.36, 0.35)
M(a + PUSH + 0.36, horn((48, 54, 60), 0.45), 1.0)
bray(a + PUSH + 0.55, 0.30, 0.75)
groove(a + PUSH + 0.9, t[3] - 0.05, 0.9)
for i in range(3):
    jingle(a + PUSH + 0.38 + 0.07 * i, 0.25)
squeak(a + PUSH + 0.45, 101, 0.13)
# --- 3: the bean
a = t[3]
groove(a, a + BITE - 0.12, 0.72, 5, bells=False)
munch(a + 0.10, 6, 0.30)
F(a + BITE, tone(2900, 0.10, ((1, 1), (1.7, 0.6)), a=0.0005, d=0.018) + bp(noise(0.10), 2500, 9000) * env(int(0.10 * SR), 0.0005, 0.012), 0.75)  # crac
M(a + BITE + 0.05, pizz(48), 0.6)
for i, m in enumerate((72, 73, 74, 75, 76)):
    M(a + BITE + 0.32 + 0.085 * i, pizz(m), 0.35)
M(a + BITE + 0.80, celesta(96), 0.5)
M(a + BITE + 0.90, squeeze([60, 65, 69], 0.35), 0.8)
for i in range(7):  # two kings laughing
    for m, dt in ((55, 0), (62, 0.05)):
        M(a + BITE + 0.95 + 0.135 * i + dt, brass(m - (i % 3), 0.09), 0.42)
# --- 4: five
a, c = t[4], 1.25
for i in range(5):
    F(a + 0.02 + 0.25 * i, tone((1850, 1450)[i % 2], 0.05, ((1, 1), (2.6, 0.4)), a=0.0005, d=0.012), 0.55)
M(a, strings((50, 53, 56, 62), c, 0.5, 0.05, 2600), 0.6)
for i in range(3):
    M(a + 0.10 + 0.40 * i, celesta(79), 0.5)
    F(a + 0.10 + 0.40 * i, tone(784, 0.9, ((1, 1), (2.76, 0.5), (5.4, 0.3)), a=0.001, d=0.25), 0.22)
b = a + c
boom(b, 0.5)
M(b, horn((44, 50, 56, 62), 0.7), 1.3)
M(b, timp(38), 0.8)
for i in range(3):
    gasp(b + 0.02 + 0.05 * i, 0.22)
for i in range(9):
    M(b + 0.5 + 0.15 * i, pizz((74, 75)[i % 2]), 0.34)
for i in range(3):
    heart(b + 0.45 + 0.5 * i, 0.6)
# --- 5: follow me
a = t[5]
M(a, brass(67, 0.14), 0.9)
M(a + 0.16, brass(72, 0.30), 0.9)
groove(a, t[6] - 0.03, 1.25, 2, run=True, e=0.148)
M(a, strings((50, 57, 62, 66), t[6] - a, 0.3, 0.1, 3600), 0.5)
i = 0
while a + 0.02 + 0.123 * i < t[6] - 0.05:
    clop(a + 0.02 + 0.123 * i + 0.03 * (i % 2), 0.40)
    i += 1
F(a, bp(noise(t[6] - a), 300, 1400)[: int((t[6] - a) * SR)], 0.07)
bray(a + 1.9, 0.18, 0.5)
# --- 6: in the nick of time
a = t[6]
groove(a, a + LASTG, 1.0, 4, run=True, e=0.148)
for i in range(3):
    for w in (0.06 + 0.16 * i, 0.55 + 0.14 * i):
        F(a + w + 0.05, whoosh(0.35, 500, 4200), 0.32)
        pop(a + w + 0.95, 70 + 3 * i, 0.30)
F(a + LASTG, whoosh(0.9, 300, 5200), 0.6)
n = int(0.95 * SR)
F(a + LASTG + 0.05, np.sin(2 * np.pi * np.cumsum(600 + 900 * np.sin(np.pi * np.arange(n) / n)) / SR) * np.sin(np.pi * np.arange(n) / n), 0.10)
M(a + LASTG, strings((54, 59, 62, 66), 0.95, 0.7, 0.05, 4200), 0.6)
b = a + LASTG + 1.0
M(b, squeeze([64, 68, 71, 76], 0.5), 1.0)
M(b, timp(40), 0.7)
for i, m in enumerate((76, 80, 83, 88, 92)):
    M(b + 0.07 * i, celesta(m), 0.45)
groove(b + 0.02, t[7] - 0.05, 1.15, 4, run=True, e=0.148)
# --- 7: and yours?
a = t[7]
M(a + 0.05, strings((48, 55, 60, 63), PEEK, 0.3, 0.2, 1900), 0.5)
for i, m in enumerate((72, 71, 67, 63)):
    M(a + 0.10 + 0.24 * i, guitar(m, 0.5), 0.5)
for i in range(3):
    clop(a + PEEK + 0.02 + 0.17 * i, 0.35)
pop(a + PEEK + 0.48, 76, 0.45)
M(a + PEEK + 0.50, celesta(96), 0.5)
M(a + PEEK + 0.60, squeeze([60, 64, 67, 72], 0.5), 1.0)
groove(a + PEEK + 0.75, TOTAL - 0.45, 1.05)
M(a + PEEK + 0.75, strings((48, 55, 60, 64), TOTAL - a - PEEK - 1.1, 0.2, 0.2, 3600), 0.45)
munch(a + PEEK + 1.75, 5, 0.35)
bray(a + PEEK + 1.30, 0.20, 0.5)
squeak(a + PEEK + 1.95, 102, 0.14)
M(TOTAL - 0.42, squeeze([60, 64, 67, 72], 0.34), 1.0)
M(TOTAL - 0.42, celesta(96), 0.5)
M(TOTAL - 0.42, upright(36, 0.4), 0.8)
Q.mixdown(H, OUT, T)
