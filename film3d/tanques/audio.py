"""Score and sound effects of "tanques en tu ciudad", placed from the same shot list as the picture -> mix.wav"""

import json, pathlib, subprocess, sys, types
import numpy as np, soundfile as sf

H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else H)
sys.path.insert(0, str(R / "cartoon2d/lib"))
import sound as S
from sound import SR, bp, celesta, env, hz, marimba, noise, pizz, tone

LEN = json.loads((H / "vo/len.json").read_text())
PAD = [0.40, 0.55, 0.45, 0.30, 0.35, 0.60, 0.65, 0.45, 0.60, 0.55, 0.50, 0.50, 0.60, 0.65, 0.55]
T, t = [], 0.0  # shot starts, as in shots.py
for l, p in zip(LEN, PAD):
    T.append(t)
    t += round((l + p) * 24) / 24
TOTAL = t
S.start(TOTAL, 11)
mus, fx, put, rng = S.mus, S.fx, S.put, S.rng


def M(at, sig, g=0.2, pan=0.0):
    put(mus, at, sig, pan, g)


def F(at, sig, g=0.3, pan=0.0):
    put(fx, at, sig, pan, g)


def strings(ms, dur, a=0.35, r=0.6, bright=2600):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = np.zeros(n)
    for m in ms:
        for d in (-0.07, 0.0, 0.06):
            f = hz(m + d)
            ph = 2 * np.pi * f * tt + 0.25 * np.sin(2 * np.pi * 5.2 * tt + m)
            s += sum(np.sin(k * ph) / k for k in range(1, 8) if k * f < bright * 2)
    s = bp(s, 60, bright) / (len(ms) * 3)
    return s * np.minimum(1, tt / a) * np.minimum(1, (dur - tt) / r)


def bass(m, d=0.45):
    return tone(hz(m), d, ((1, 1), (2, 0.45), (3, 0.12)), d=0.2)


def piano(m, d=1.8):
    return tone(hz(m), d, ((1, 1), (2, 0.5), (3, 0.22), (4, 0.1), (5, 0.06)), a=0.003, d=0.7)


def brush(d=0.12):
    return bp(noise(d), 4000, 11000) * env(int(d * SR), 0.002, 0.03)


def tick(f=2400):
    return tone(f, 0.06, ((1, 1), (2.7, 0.4)), a=0.0005, d=0.012)


def creak(dur=0.9):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 95 + 60 * np.sin(np.pi * tt / dur) + 8 * np.sin(2 * np.pi * 3 * tt)
    p = np.cumsum(f) / SR
    x = (np.mod(p, 1) < 0.08).astype(float)
    return bp(x, 300, 2600) * np.sin(np.pi * tt / dur) ** 0.7


def whoosh(d, lo=250, hi=2600):
    n = int(d * SR)
    tt = np.arange(n) / SR
    return bp(noise(d), lo, hi) * np.sin(np.pi * tt / d) ** 2


def heart(at, g=0.5):
    for dt, a in ((0, 1), (0.17, 0.7)):
        F(at + dt, tone(52, 0.3, ((1, 1), (2, 0.4)), d=0.07), g * a)


def step(at, g=0.1, soft=True, pan=0.0):
    F(
        at,
        tone(95, 0.12, d=0.03) + 0.5 * bp(noise(0.12), 200, 1400 if soft else 3000) * env(int(0.12 * SR), 0.002, 0.02),
        g,
        pan,
    )


def snare(d=0.14):
    n = int(d * SR)
    return bp(noise(d), 1200, 7500) * env(n, 0.001, 0.04) + 0.5 * tone(190, d, ((1, 1), (1.6, 0.4)), a=0.001, d=0.03)


def timp(m, d=1.2):
    n = int(d * SR)
    tt = np.arange(n) / SR
    f = hz(m) * (1 + 0.10 * np.exp(-tt / 0.03))
    p = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(p) + 0.45 * np.sin(1.5 * p) + 0.25 * np.sin(2 * p)) * np.exp(-tt / 0.35)


def boom(at, g=0.9, pan=0.0):  # a soft, round cartoon blast
    n = int(1.6 * SR)
    tt = np.arange(n) / SR
    f = 34 + 75 * np.exp(-tt / 0.07)
    low = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.38)
    dirt = bp(noise(1.6), 90, 1500) * np.exp(-tt / 0.22) + 0.35 * bp(noise(1.6), 900, 4500) * np.exp(-((tt - 0.5) ** 2) / 0.09)
    F(at, low + 0.9 * dirt, g, pan)


def horn(ms, dur, g=0.3):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = np.zeros(n)
    for m in ms:
        p = 2 * np.pi * hz(m) * tt + 0.10 * np.sin(2 * np.pi * 5 * tt)
        s += sum(np.sin(k * p) / k**1.3 for k in range(1, 7))
    return bp(s, 80, 1900) / len(ms) * np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.15) * g


def clank(at, f=430, g=0.4, d=0.5):
    F(at, tone(f, d, ((1, 1), (2.76, 0.6), (5.4, 0.35), (8.9, 0.2)), a=0.0005, d=d / 4) + 0.8 * tone(82, d, ((1, 1), (2, 0.4)), d=0.07), g)


def knock(at, g=0.7):
    F(at, tone(118, 0.35, ((1, 1), (2.3, 0.6), (4.1, 0.3)), a=0.0005, d=0.06) + 0.6 * tone(610, 0.35, ((1, 1), (2.7, 0.5)), a=0.0005, d=0.05), g)


def squeak(at, m=100, g=0.09):
    n = int(0.10 * SR)
    tt = np.arange(n) / SR
    F(at, np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + 0.35 * np.sin(np.pi * tt / 0.10))) / SR) * np.sin(np.pi * tt / 0.10), g)


def scratch(at, g=0.12):
    F(at, bp(noise(0.09), 2200, 7000) * np.sin(np.linspace(0, np.pi, int(0.09 * SR))), g, -0.2)


def pop(at, m=72, g=0.3):
    n = int(0.12 * SR)
    tt = np.arange(n) / SR
    F(at, np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + 1.6 * tt / 0.12)) / SR) * np.exp(-tt / 0.03), g)


def grit(at, d=0.8, g=0.12):
    n = int(d * SR)
    x = bp(noise(d), 1800, 8000) * (rng.random(n) < 0.02) * 6
    F(at, bp(x, 1500, 9000) * np.exp(-np.arange(n) / SR / 0.3), g)


def march(a, b, up=0, g=1.0, drum=True, step=0.2):
    """A tiptoe march: low plucks, side drum, a woodwind-like marimba tune."""
    line = (45, 52, 45, 52, 43, 50, 44, 51)
    tune = (69, None, 72, None, 76, 74, 72, None, 71, None, 74, None, 77, 76, 74, 71)
    i, x = 0, a
    while x < b - 0.02:
        if i % 2 == 0:
            M(x, bass(line[(i // 2) % 8] + up), 0.42 * g)
        if drum:
            M(x, snare(0.09), (0.11 if i % 4 == 2 else 0.035) * g, 0.2)
        q = tune[i % 16]
        if q:
            M(x, pizz(q + up), 0.20 * g, 0.25)
            M(x, marimba(q + up), 0.13 * g, -0.25)
        i += 1
        x += step


def engine(a, d, f0=42, f1=42, g=0.3, pan=0.0):
    """A diesel that rumbles and rattles its tracks."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    f = np.linspace(f0, f1, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.5 * np.sign(np.sin(ph)) + 0.8 * bp(noise(d), 60, 500) * (0.6 + 0.4 * np.sin(ph / 2))
    x = bp(x, 35, 700) + 0.35 * bp(noise(d), 1500, 5000) * (np.sin(ph / 3) > 0.75)
    F(a, x * np.minimum(1, tt / 0.15) * np.minimum(1, (d - tt) / 0.2), g, pan)


def props(a, d, f0=95, f1=95, g=0.2, pan=0.0, shape=None):
    """Propellers: a saw with a slow beat."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    f = np.interp(tt, np.linspace(0, d, len(f0)), f0) if isinstance(f0, tuple) else np.linspace(f0, f1, n)
    ph = np.cumsum(f) / SR
    x = (2 * np.mod(ph, 1) - 1) + (2 * np.mod(ph * 1.012, 1) - 1) + 0.5 * bp(noise(d), 300, 2500)
    e = np.minimum(1, tt / 0.25) * np.minimum(1, (d - tt) / 0.25) if shape is None else np.interp(tt, *shape)
    F(a, bp(x, 70, 2200) * e, g, pan)


def siren(a, d, g=0.12):
    n = int(d * SR)
    tt = np.arange(n) / SR
    f = 300 + 330 * np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 0.7
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 6))
    F(a, bp(x, 250, 2600) * np.minimum(1, tt / 0.2) * np.minimum(1, (d - tt) / 0.4), g)


def bell(a, g=0.5, f=196.0):
    F(a, tone(f, 2.6, ((0.5, 0.5), (1, 1), (1.19, 0.6), (1.5, 0.4), (2, 0.6), (2.66, 0.35), (4.1, 0.2)), a=0.001, d=0.9), g)


def chase(a, b, g=1.0, st=0.165, up=0):
    """The war theme: low ostinato, side drum, a rising minor tune."""
    x, i = a, 0
    tune = (69, None, None, 72, 71, None, 69, None, 76, None, None, 74, 72, None, 71, None)
    while x < b - 0.02:
        M(x, bass((45, 45, 57, 45, 48, 45, 56, 45)[i % 8] + up, 0.2), 0.5 * g)
        M(x, snare(0.10), (0.17 if i % 4 == 2 else 0.07) * g, 0.15)
        if i % 8 == 0:
            M(x, timp(33 + up), 0.42 * g)
        q = tune[i % 16]
        if q:
            M(x, horn((q - 12 + up, q + up), min(st * 2.4, b - x + 0.1)), 0.75 * g)
        if i % 2 == 0:
            M(x, pizz((69, 72, 76, 75, 77, 76, 80, 81)[(i // 2) % 8] + up), 0.2 * g, 0.25)
        i += 1
        x += st


# --- 0: the street shakes
chase(0, T[1])
M(0, horn((57, 60, 64), 0.5), 0.8)
engine(0, T[1] + 0.1, 36, 58, 0.55)
F(0.95, bp(noise(0.7), 300, 5200) * np.exp(-np.arange(int(0.7 * SR)) / SR / 0.13), 0.75)  # the crates
for i in range(9):
    F(0.98 + 0.07 * i, tone(180 + 45 * ((i * 5) % 7), 0.16, ((1, 1), (2.4, 0.5)), a=0.0005, d=0.03), 0.26, -0.5 + 0.12 * i)
boom(0.95, 0.7)
grit(0.1, 2.0, 0.16)
for i in range(5):
    step(1.4 + i * 0.26, 0.2, False)
# --- 1: siren, planes, parachutes
t1 = T[1]
siren(t1 - 0.05, T[2] - t1 + 0.25, 0.16)
props(t1, T[2] - t1 + 0.1, 88, 104, 0.24)
M(t1, strings((45, 52, 57, 60, 64), T[2] - t1, 0.4, 0.3, 3000), 0.55)
for i, a in enumerate((0.0, 0.66, 1.32, 1.98, 2.64)):
    M(t1 + a, timp(33 - (i % 2) * 5), 0.55)
    M(t1 + a, horn(((57, 64), (58, 65), (59, 66), (60, 67), (62, 69))[i], 0.6), 0.7)
for i in range(4):
    F(t1 + 0.25 + 0.42 * i, whoosh(0.4, 300, 2500), 0.16, -0.4 + 0.3 * i)
# --- 2: a statue
t2 = T[2]
march(t2, t2 + 1.0, drum=False)
for i in range(4):
    step(t2 + 0.1 + i * 0.25, 0.22)
F(t2 + 0.55, tick(1700), 0.2)
M(t2 + 1.0, strings((56, 59, 62, 65), 1.35, 0.3, 0.1, 2400), 0.36)
heart(t2 + 1.15, 0.5)
heart(t2 + 1.65, 0.55)
for a in (0.7, 1.75, 1.95):  # the dove
    F(t2 + a, tone(520, 0.22, ((1, 1), (2, 0.2)), a=0.03, d=0.08) * (1 + 0.6 * np.sin(np.arange(int(0.22 * SR)) / SR * 2 * np.pi * 26)), 0.11, 0.3)
for i, m in enumerate((69, 73, 76, 81)):
    M(t2 + 2.4 + i * 0.10, pizz(m), 0.26)
# --- 3: the baker
t3 = T[3]
M(t3, strings((50, 57, 62, 66), T[4] - t3 + 0.1, 0.25, 0.4, 2400), 0.42)
for i, m in enumerate((74, 78, 81, 78, 83, 81, 78, 74)):
    M(t3 + 0.05 + i * 0.30, marimba(m), 0.26, 0.2)
    if i % 2 == 0:
        M(t3 + 0.05 + i * 0.30, bass((38, 45, 43, 45)[i // 2]), 0.42)
F(t3 + 0.1, bp(noise(0.5), 1500, 6000) * np.sin(np.linspace(0, np.pi, int(0.5 * SR))), 0.09)  # sniff
pop(t3 + 0.62, 74, 0.25)
F(t3 + 1.5, tone(105, 0.25, ((1, 1), (2, 0.3)), d=0.05), 0.4)
F(t3 + 2.0, celesta(98), 0.22)
# --- 4: sack after sack
t4 = T[4]
march(t4, t4 + 1.7)
for i in range(11):
    step(t4 + 0.06 + i * 0.155, 0.13)
F(t4 + 2.05, tone(98, 0.3, d=0.05) + 0.4 * bp(noise(0.3), 300, 1600) * env(int(0.3 * SR), 0.002, 0.05), 0.4)
F(t4 + 2.3, whoosh(0.4), 0.14)
for i, m in enumerate((69, 73, 76, 81, 85)):
    M(t4 + 2.52 + i * 0.09, celesta(m), 0.24)
    M(t4 + 2.52 + i * 0.09, marimba(m - 12), 0.22)
M(t4 + 1.75, strings((45, 57, 61, 64), T[5] - t4 - 1.8, 0.2, 0.15, 3000), 0.42)
for i in range(3):
    F(t4 + 3.12 + i * 0.2, bp(noise(0.07), 900, 5000) * env(int(0.07 * SR), 0.002, 0.018), 0.20)
# --- 5: bombs
t5 = T[5]
chase(t5, T[6], 1.1, up=1)
for a, p in ((0.05, 0.6), (0.80, -0.6), (1.60, 0.5)):
    boom(t5 + a, 1.15, p)
    grit(t5 + a + 0.15, 0.8, 0.22)
    M(t5 + a, timp(29), 0.6)
for a in (0.55, 1.35):
    n = int(0.28 * SR)
    F(t5 + a - 0.03, np.sin(2 * np.pi * np.cumsum(np.linspace(1900, 800, n)) / SR) * np.linspace(0.2, 1, n), 0.09)
props(t5, T[6] - t5, 100, 92, 0.16, 0.3)
for i in range(13):
    step(t5 + 0.1 + i * 0.19, 0.18, False)
# --- 6: under the wire
t6 = T[6]
M(t6, strings((40, 47, 52, 55), T[7] - t6 + 0.1, 0.3, 0.3, 1700), 0.44)
for i in range(7):
    M(t6 + i * 0.42, bass((40, 40, 41, 40, 40, 43, 41)[i], 0.3), 0.5)
    F(t6 + 0.05 + i * 0.42, tick(1500), 0.08)
for a in (0.1, 0.55, 1.0, 2.45, 2.8):
    F(t6 + a, bp(noise(0.3), 400, 2600) * np.sin(np.linspace(0, np.pi, int(0.3 * SR))), 0.17)
for i in range(11):
    step(t6 + 0.1 + i * 0.25, 0.16, False, -0.5 + 0.1 * i)
F(t6 + 1.38, tone(1800, 0.5, ((1, 1), (2.7, 0.5), (4.2, 0.3)), a=0.001, d=0.12), 0.10)
heart(t6 + 1.5, 0.6)
heart(t6 + 1.95, 0.6)
# --- 7: over the roofs
t7 = T[7]
march(t7, t7 + 1.35, up=2)
for i in range(6):
    F(t7 + 0.08 + i * 0.2, tone(420 + 40 * (i % 2), 0.09, ((1, 1), (2.3, 0.6)), a=0.0005, d=0.02), 0.18)
F(t7 + 0.6, whoosh(1.3, 150, 1500), 0.22)
M(t7 + 1.38, horn((56, 59, 62, 65), 0.6), 0.75)
heart(t7 + 1.65, 0.6)
heart(t7 + 2.1, 0.5)
M(t7 + 1.4, strings((56, 59, 62, 65), 1.3, 0.1, 0.4, 2600), 0.36)
# --- 8: the plane dives
t8, t9 = T[8], T[9]
chase(t8, t8 + 1.5, 1.0, up=2)
D = t9 - t8 + 0.1
props(t8, D, (110, 150, 215, 235, 120, 95, 88), None, 0.75, 0.0, ((0, 0.6, 1.3, 1.62, 1.85, 2.4, D), (0.12, 0.25, 0.7, 1.3, 0.8, 0.25, 0.0)))
F(t8 + 1.25, whoosh(0.8, 200, 5200), 0.8)
F(t8 + 1.6, tone(48, 0.7, ((1, 1), (2, 0.4)), d=0.18), 0.6)
grit(t8 + 1.7, 0.9, 0.18)
for i in range(6):
    step(t8 + 0.1 + i * 0.2, 0.18, False)
M(t8 + 2.0, strings((45, 52, 57), 0.95, 0.2, 0.3, 1500), 0.3)
# --- 9: left, right
st = 0.46 / 1.55
i, x = 0, t9
tune = (69, 69, 74, 73, 71, 69, 74, 76, 78, 76, 74)
while x < T[10] - 0.05:
    for q in (0, 0.5, 0.75):
        M(x + st * q, snare(0.09), 0.18 if q == 0 else 0.09, 0.15)
    M(x, bass((38, 45)[i % 2], 0.22), 0.6)
    M(x, horn((tune[i % 11] - 12, tune[i % 11]), st * 0.8), 0.72)
    if 1.1 < x - t9 < 1.8:
        pop(x, 60 + i, 0.16)
    for p in (-0.4, 0.4):
        step(x, 0.30, False, p)
    i += 1
    x += st
engine(t9, T[10] - t9, 40, 42, 0.24)
clank(t9 + 1.16, 900, 0.22, 0.25)
# --- 10: the barrel
ta = T[10]
march(ta, ta + 0.95, drum=False)
for i in range(7):
    F(ta + 0.05 + i * 0.13, tone(300 + 60 * (i % 2), 0.08, ((1, 1), (2.2, 0.5)), a=0.0005, d=0.02), 0.26)
F(ta + 0.96, tone(130, 0.3, ((1, 1), (2.4, 0.6)), a=0.0005, d=0.05), 0.5)
M(ta + 0.9, horn((56, 62), 0.3), 0.55)
for a in (1.05, 1.35):
    F(ta + a, celesta(88), 0.12)
march(ta + 1.72, T[11], drum=False, step=0.13)
for i in range(6):
    F(ta + 1.74 + i * 0.085, tone(320 + 60 * (i % 2), 0.08, ((1, 1), (2.2, 0.5)), a=0.0005, d=0.02), 0.26)
# --- 11: clonk
tb = T[11]
clank(tb + 0.42, 240, 1.0, 1.0)
M(tb + 0.42, timp(33), 0.6)
pop(tb + 0.88, 66, 0.3)
engine(tb + 1.0, T[12] - tb - 0.9, 26, 46, 0.6)
F(tb + 1.05, tone(70, 0.5, d=0.12) + bp(noise(0.5), 500, 3000) * env(int(0.5 * SR), 0.002, 0.06), 0.4)
M(tb + 1.05, horn((45, 52, 57, 58), T[12] - tb - 1.0), 1.0)
M(tb + 1.25, strings((57, 60, 63, 66), T[12] - tb - 1.2, 0.5, 0.1, 3200), 0.5)
# --- 12: flour down the barrel
tc = T[12]
engine(tc, T[13] - tc, 40, 46, 0.36)
n = int(0.95 * SR)
F(tc, bp(np.sin(2 * np.pi * np.cumsum(np.linspace(170, 90, n)) / SR) + 0.4 * noise(0.95), 80, 900) * np.linspace(1, 0.6, n), 0.22)  # the cannon turns
clank(tc + 0.95, 190, 0.45, 0.4)
chase(tc, tc + 1.05, 0.8, up=3)
M(tc + 1.05, horn((60, 64, 67), 0.25), 0.8)
F(tc + 1.3, bp(noise(0.5), 200, 1500) * np.sin(np.linspace(0, np.pi, int(0.5 * SR))), 0.35)
pop(tc + 1.75, 55, 0.45)
for i in range(6):
    M(tc + 1.8 + i * 0.18, pizz(69 + 2 * i), 0.24 + 0.03 * i)
    F(tc + 1.8 + i * 0.18, tone(140 + 25 * i, 0.16, ((1, 1), (1.5, 0.5)), d=0.05), 0.18 + 0.03 * i)
# --- 13: poof
td = T[13]
boom(td + 0.42, 1.3)
F(td + 0.42, bp(noise(1.6), 900, 8000) * np.exp(-np.arange(int(1.6 * SR)) / SR / 0.35), 0.45)
M(td + 0.42, timp(33, 1.8), 0.7)
for i, m in enumerate((93, 90, 88, 85, 81, 85, 88, 90, 93, 97)):
    M(td + 0.85 + i * 0.12, celesta(m), 0.20, -0.5 + 0.1 * i)
M(td + 0.8, strings((50, 57, 62, 66, 69), T[14] - td - 0.7, 0.3, 0.3, 3400), 0.45)
for a in (1.35, 1.6):
    pop(td + a, 80, 0.2)
for i, m in enumerate((69, 74, 78)):
    M(td + 1.6 + 0.16 * i, horn((m,), 0.16), 0.6)
# --- 14: the bell and the whole town
te = T[14]
for i in range(5):
    bell(te + 0.02 + i * 0.507, 0.62 - 0.07 * i, 196 if i % 2 == 0 else 174.6)
M(te, timp(38, 1.6), 0.6)
M(te, strings((38, 50, 57, 62, 66, 69, 74), 3.9, 0.05, 0.6, 4600), 0.8)
for a, m in ((0.0, 62), (0.32, 66), (0.64, 69), (0.96, 74), (1.55, 78), (1.95, 76), (2.35, 74), (2.75, 76), (3.15, 73), (3.5, 74)):
    M(te + a, horn((m - 12, m), 0.45), 0.6)
for i in range(16):
    x = te + 1.6 + i * 0.224
    if x < te + 3.9:
        F(x, tone(900 + 140 * (i % 2), 0.16, ((1, 1), (2.76, 0.6), (5.4, 0.3)), a=0.0005, d=0.03), 0.17, -0.4 + 0.8 * (i % 2))  # pans
        M(x, bass((38, 45, 43, 45)[i % 4], 0.2), 0.4)
crowd = sum(bp(noise(2.6), f, f * 1.25) * (0.7 + 0.3 * np.sin(2 * np.pi * r_ * np.arange(int(2.6 * SR)) / SR)) for f, r_ in ((500, 3.1), (800, 4.3), (1200, 5.2), (1800, 3.7)))
F(te + 1.5, crowd * np.sin(np.linspace(0, np.pi, int(2.6 * SR))) ** 0.6, 0.16)
engine(te + 1.55, 2.0, 52, 34, 0.22)
F(te + 3.45, bp(noise(0.14), 900, 5000) * env(int(0.14 * SR), 0.003, 0.03), 0.3)  # the bite
x, i = TOTAL - 0.55, 0  # and the street shakes again
engine(x, 0.55, 30, 38, 0.6)
grit(x, 0.5, 0.2)
while x < TOTAL - 0.02:
    M(x, bass(45, 0.2), 0.5)
    M(x, snare(0.10), 0.10, 0.15)
    x += 0.165


def reverb(x, d=1.5, wet=0.22):
    n = int(d * SR)
    ir = np.random.default_rng(3).standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / (d / 5))[:, None]
    L = len(x) + n
    W = np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[: len(x)]
    W = np.stack([bp(W[:, c], 250, 6500) for c in (0, 1)], 1)
    return x + W * (wet * np.sqrt((x**2).mean()) / max(1e-9, np.sqrt((W**2).mean())) * 1.6)


vo = np.zeros(len(mus))
AT = [a + (0.2 if i == 0 else 0.1) for i, a in enumerate(T)]
for i, a in enumerate(AT):
    x, sr = sf.read(H / f"vo/{i}.wav")
    x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    k = int(a * SR)
    x = x[: len(vo) - k]
    vo[k : k + len(x)] += x
e = np.abs(vo)
w = int(0.12 * SR)
c = np.cumsum(np.concatenate([[0], e]))
lv = np.zeros_like(e)
lv[w:] = (c[w + 1 :] - c[1:-w]) / w
lv = np.roll(lv, -w // 2)
duck = 1 - 0.50 * np.clip(lv / 0.05, 0, 1)
duck = np.convolve(duck, np.ones(4000) / 4000, "same")
m, f = reverb(mus.copy()), reverb(fx.copy(), 0.9, 0.12)
rms = lambda x: np.sqrt((x[np.abs(x) > 1e-4] ** 2).mean())
m *= 0.62 * rms(vo) / rms(m)
f *= 0.55 * rms(vo) / rms(f)
f = np.tanh(f / 0.6) * 0.6
mix = (m + 0.85 * f) * duck[:, None] + vo[:, None]
mix = mix[: int(TOTAL * SR)]
mix /= np.abs(mix).max() / 0.9
sf.write(OUT / "mix_raw.wav", mix, SR)
subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        str(OUT / "mix_raw.wav"),
        "-af",
        "alimiter=limit=0.7:attack=3:release=60:level=0,loudnorm=I=-14:TP=-1.2:LRA=9",
        "-ar",
        "48000",
        str(OUT / "mix.wav"),
    ],
    check=True,
)
print("total", round(TOTAL, 2), "shots", [round(x, 2) for x in T])
_ = types
