"""Score and sound effects of "100 días en un submarino", placed from the same shot list as the picture -> mix.wav"""

import json, pathlib, subprocess, sys, types
import numpy as np, soundfile as sf

H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else H)
sys.path.insert(0, str(R / "cartoon2d/lib"))
import sound as S
from sound import SR, bp, celesta, env, hz, marimba, noise, pizz, tone

LEN = json.loads((H / "vo/len.json").read_text())
PAD = [0.25, 0.40, 0.40, 0.45, 0.60, 0.45, 0.55, 0.75, 0.60, 0.55, 0.65, 0.55]
T, t = [], 0.0  # shot starts, as in shots.py
for l, p in zip(LEN, PAD):
    T.append(t)
    t += round((l + p) * 24) / 24
TOTAL = t
S.start(TOTAL, 11)
mus, fx, put, rng = S.mus, S.fx, S.put, S.rng


def M(at, sig, g=0.2, pan=0.0):
    assert np.isfinite(sig).all(), at
    put(mus, at, sig, pan, g)


def F(at, sig, g=0.3, pan=0.0):
    assert np.isfinite(sig).all(), at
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


def props(a, d, f0=95, f1=95, g=0.2, pan=0.0, shape=None):
    """Propellers: a saw with a slow beat."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    f = np.interp(tt, np.linspace(0, d, len(f0)), f0) if isinstance(f0, tuple) else np.linspace(f0, f1, n)
    ph = np.cumsum(f) / SR
    x = (2 * np.mod(ph, 1) - 1) + (2 * np.mod(ph * 1.012, 1) - 1) + 0.5 * bp(noise(d), 300, 2500)
    e = np.minimum(1, tt / 0.25) * np.minimum(1, (d - tt) / 0.25) if shape is None else np.interp(tt, *shape)
    F(a, bp(x, 70, 2200) * e, g, pan)


def squeeze(ms, dur, g=0.3):
    """A little concertina."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = np.zeros(n)
    for m in ms:
        for d in (-0.06, 0.07):
            p = 2 * np.pi * hz(m + d) * tt
            s += np.sin(p) + 0.5 * np.sin(2 * p) + 0.42 * np.sin(3 * p) + 0.22 * np.sin(4 * p) + 0.2 * np.sin(5 * p)
    return bp(s, 150, 4200) / (len(ms) * 2.4) * np.minimum(1, tt / 0.018) * np.minimum(1, (dur - tt) / 0.05) * g


JIG = (62, None, 65, 69, None, 67, 65, None, 62, 60, None, 57, 62, None, 65, 69, 70, 69, 67, None, 64, 62, None, None)
ROOT = (38, 45, 36, 43, 38, 46, 45, 38)


def shanty(a, b, st=0.148, g=1.0, up=0, tune=True, drum=True, i0=0):
    """The theme: a sea shanty in six-eight."""
    x, i = a, i0
    while x < b - 0.03:
        k = i % 24
        if i % 3 == 0:
            r = ROOT[(k // 3)] + up
            M(x, bass(r, 0.30), 0.55 * g)
            if drum:
                M(x, timp(r - 5, 0.5), 0.16 * g)
        elif drum:
            M(x, snare(0.08), (0.09 if i % 3 == 2 else 0.05) * g, 0.2)
        if i % 3 == 2:
            M(x, squeeze((ROOT[k // 3] + 24 + up, ROOT[k // 3] + 31 + up), min(0.12, b - x)), 0.55 * g, -0.3)
        q = JIG[k]
        if tune and q:
            ln = st * (2 if k + 1 < 24 and JIG[k + 1] is None else 1) * 0.96
            M(x, squeeze((q + 12 + up,), max(0.05, min(ln, b - x))), 1.0 * g, 0.15)
            M(x, pizz(q + 12 + up), 0.16 * g, 0.3)
        i += 1
        x += st


def shaped(x, *pts):
    tt = np.arange(len(x)) / SR
    return x * np.interp(tt, *zip(*pts, strict=True))


def rush(at, d, g=0.4, lo=250, hi=5200, pan=0.0, pts=None):
    """Water that pours."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    x = bp(noise(d), lo, hi) * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * tt + 2 * np.sin(2 * np.pi * 2.3 * tt))) + 0.7 * bp(noise(d), 80, 500)
    e = np.minimum(1, tt / 0.06) * np.minimum(1, (d - tt) / 0.12) if pts is None else np.interp(tt, *zip(*pts, strict=True))
    F(at, x * e, g, pan)


def splash(at, g=0.5, d=0.6, pan=0.0):
    n = int(d * SR)
    tt = np.arange(n) / SR
    F(at, bp(noise(d), 500, 7500) * np.exp(-tt / (d / 4)) * np.minimum(1, tt / 0.004), g, pan)
    for _ in range(int(9 * d)):
        drip(at + 0.05 + rng.random() * d, 0.10 * g, pan)


def drip(at, g=0.12, pan=0.0, f=None):
    f = f or 900 + 1300 * rng.random()
    n = int(0.09 * SR)
    tt = np.arange(n) / SR
    F(at, np.sin(2 * np.pi * np.cumsum(f * (1 + 0.9 * tt / 0.09)) / SR) * np.exp(-tt / 0.022), g, pan)


def bubbles(at, d, g=0.2, rate=22, lo=260, hi=900, pan=0.0):
    for _ in range(int(d * rate)):
        f = lo + (hi - lo) * rng.random() ** 1.6
        n = int((0.05 + 22 / f) * SR)
        tt = np.arange(n) / SR
        F(at + rng.random() * d, np.sin(2 * np.pi * np.cumsum(f * (1 + 0.55 * tt / tt[-1])) / SR) * np.abs(np.sin(np.pi * tt / tt[-1])) ** 0.6, g * (0.4 + 0.6 * rng.random()), pan + 0.8 * (rng.random() - 0.5))


def deep(at, d, g=0.2):
    """What the sea sounds like from inside it."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    x = bp(noise(d), 30, 220) + 0.25 * bp(noise(d), 200, 600) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * tt))
    F(at, x * np.minimum(1, tt / 0.12) * np.minimum(1, (d - tt) / 0.15), g)


def ping(at, g=0.4, f=1180):
    F(at, tone(f, 1.6, ((1, 1), (2.0, 0.10), (0.5, 0.15)), a=0.004, d=0.42), g)
    for k in (1, 2, 3):
        F(at + 0.19 * k, tone(f, 1.0, ((1, 1),), a=0.01, d=0.25), g * 0.32 / k, 0.4 * (-1) ** k)


def groan(at, d=1.0, f=70, g=0.4):
    """The steel complains."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    fr = f * (1 + 0.5 * np.sin(np.pi * tt / d) + 0.03 * np.sin(2 * np.pi * 9 * tt))
    p = 2 * np.pi * np.cumsum(fr) / SR
    F(at, bp(sum(np.sin(k * p) / k**0.8 for k in range(1, 9)), 90, 1400) * np.sin(np.pi * tt / d) ** 0.8, g)


def buzz(at, d, f0=54, f1=54, g=0.2, pts=((0, 1), (1, 1))):
    """The electric engine and its propeller."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    f = np.linspace(f0, f1, n)
    p = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(p) + 0.6 * np.sin(2 * p) + 0.35 * np.sin(4 * p) + 0.5 * bp(noise(d), 100, 700) * (0.5 + 0.5 * np.sin(p / 6))
    F(at, x * np.interp(tt / d, *zip(*pts, strict=True)), g)


def zap(at, g=0.2):
    n = int(0.07 * SR)
    F(at, bp(np.sign(np.sin(2 * np.pi * 100 * np.arange(n) / SR)) * noise(0.07), 900, 6000) * env(n, 0.001, 0.03), g)


def klaxon(at, d, g=0.12):
    n = int(d * SR)
    tt = np.arange(n) / SR
    f = np.where(np.mod(tt, 0.70) < 0.35, 392, 311)
    p = 2 * np.pi * np.cumsum(f) / SR
    F(at, bp(sum(np.sin(k * p) / k for k in (1, 2, 3, 5)), 300, 3000) * np.minimum(1, tt / 0.02) * np.minimum(1, (d - tt) / 0.05), g)


def bang(at, g=0.8, wet=1.0):
    """A blow on the hull."""
    F(at, tone(74, 0.9, ((1, 1), (2.32, 0.6), (3.9, 0.4), (6.1, 0.22), (8.7, 0.12)), a=0.0006, d=0.22 * wet) + 0.5 * bp(noise(0.9), 200, 2500) * env(int(0.9 * SR), 0.001, 0.03), g)


def lump(at, d=0.5, g=0.5):
    """Something big and soft: the octopus."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    f = 62 + 40 * np.sin(np.pi * tt / d)
    F(at, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) + 0.35 * bp(noise(d), 200, 1100) * np.sin(np.pi * tt / d) ** 2, g)


def coo(at, d=0.7, f=(180, 260, 210), g=0.3):
    """The voice of the octopus: a kind, bubbly hum."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    fr = np.interp(tt / d, np.linspace(0, 1, len(f)), f) * (1 + 0.025 * np.sin(2 * np.pi * 11 * tt))
    p = 2 * np.pi * np.cumsum(fr) / SR
    F(at, bp(np.sin(p) + 0.5 * np.sin(2 * p) + 0.25 * np.sin(3 * p), 90, 1500) * np.sin(np.pi * tt / d) ** 0.6 * (0.8 + 0.2 * np.sin(2 * np.pi * 23 * tt)), g)


t = T + [TOTAL]
# --- 0: water pours in, the hatch shuts at 2.02
a = t[0]
shanty(a, a + 2.02, 0.140, 1.05)
klaxon(a, 2.3, 0.10)
rush(a, 2.25, 0.62, pts=((0, 0.9), (1.6, 1.0), (2.0, 0.55), (2.06, 0.05), (2.25, 0)))
groan(a + 1.55, 0.5, 140, 0.22)
bang(a + 2.02, 1.0)
M(a + 2.02, horn((50, 57, 62), 0.5), 0.9)
M(a + 2.02, timp(33), 0.6)
for i in range(6):
    F(a + 2.12 + i * 0.13, creak(0.12), 0.22)
splash(a + 2.05, 0.3, 0.8)
# --- 1: down it goes, and the engine dies
a = t[1]
deep(a, t[2] - a, 0.45)
M(a, strings((50, 57, 62, 65), 1.05, 0.05, 0.2, 2600), 0.5)
for i, m in enumerate((74, 72, 69, 67, 65, 62, 60, 57)):
    M(a + 0.05 + i * 0.115, squeeze((m,), 0.11), 0.7)
bubbles(a, 1.0, 0.16, 40)
boom(a + 0.98, 0.95)
bang(a + 0.98, 0.7)
groan(a + 1.1, 0.8, 80, 0.32)
bubbles(a + 1.0, 1.3, 0.16, 34)
buzz(a, 2.7, 62, 14, 0.40, ((0, 0.8), (0.55, 0.9), (0.8, 0.5), (1, 0)))
for q in (1.58, 1.70, 1.80, 1.92, 2.03):
    zap(a + q, 0.18)
F(a + 2.05, tone(330, 0.5, ((1, 1), (2, 0.3)), d=0.1), 0.10)
for i, m in enumerate((62, 61, 60, 57)):
    M(a + 2.12 + i * 0.22, squeeze((m,), 0.24), 0.55)
for q in (2.35, 2.75):
    drip(a + q, 0.12)
# --- 2: the ship passes above
a, c = t[2], 1.30
deep(a, t[3] - a, 0.5)
props(a, c + 0.3, 46, 50, 0.40)
M(a, strings((38, 45, 50, 53), t[3] - a, 0.3, 0.3, 1500), 0.55)
for i in range(4):
    M(a + i * 0.33, timp(26 + (i % 2)), 0.55)
for q in (0.12, 1.07):
    ping(a + q, 0.42)
for q in (c + 0.10, c + 0.95):
    ping(a + q, 0.30)
F(a + c + 0.0, tone(1500, 0.1, d=0.02), 0.05)
for q in (0.25, 0.75, 1.25):
    heart(a + c + q, 0.45)
drip(a + c + 0.62, 0.2, f=1300)
# --- 3: ah... ah...
a = t[3]
deep(a, t[4] - a, 0.35)
for i, (q, m) in enumerate(((0.15, 74), (0.55, 77), (0.92, 81))):
    M(a + q, strings((m - 12, m - 9, m), 0.42, 0.05, 0.1, 3600), 0.32 + 0.1 * i)
    n = int(0.22 * SR)
    F(a + q, bp(noise(0.22), 1500 + 600 * i, 7000) * np.linspace(0, 1, n) ** 1.5, 0.20 + 0.06 * i)
    F(a + q, np.sin(2 * np.pi * np.cumsum(np.linspace(1100 + 250 * i, 1700 + 330 * i, n)) / SR) * np.sin(np.linspace(0, np.pi, n)), 0.09)
for i in range(10):
    M(a + 0.9 + i * 0.045, pizz(69 + i), 0.12 + 0.01 * i)
n = int(0.32 * SR)  # CHU!
F(a + 1.36, bp(noise(0.32), 900, 9000) * np.exp(-np.arange(n) / SR / 0.05), 0.75)
F(a + 1.36, np.sin(2 * np.pi * np.cumsum(np.linspace(2300, 900, n)) / SR) * np.exp(-np.arange(n) / SR / 0.06), 0.30)
F(a + 1.40, tone(95, 0.4, d=0.07), 0.6)
for k in (1, 2, 3):
    F(a + 1.36 + 0.16 * k, bp(noise(0.2), 900, 5000) * np.exp(-np.arange(int(0.2 * SR)) / SR / 0.04), 0.22 / k)
ping(a + 1.66, 0.40)
M(a + 1.70, horn((50, 56, 62), 0.36), 0.8)
# --- 4: the charges
a, c = t[4], 1.02
deep(a, c, 0.4)
for i, (q, p) in enumerate(((0.06, -0.6), (0.42, 0.6), (0.72, -0.3))):
    boom(a + q, 1.25, p)
    bubbles(a + q + 0.1, 0.8, 0.16, 40, pan=p)
    M(a + q, timp(28 - i), 0.7)
groan(a + 0.5, 0.7, 95, 0.4)
klaxon(a + c, t[5] - a - c, 0.09)
rush(a + c, t[5] - a - c + 0.05, 0.50, 500, 7000)
bang(a + c, 0.8)
shanty(a + c, t[5], 0.128, 1.0, 1, i0=12)
F(a + c + 0.30, bp(noise(0.1), 300, 2500) * env(int(0.1 * SR), 0.001, 0.02), 0.4, -0.3)
F(a + c + 0.70, bp(noise(0.1), 300, 2500) * env(int(0.1 * SR), 0.001, 0.02), 0.4, 0.1)
splash(a + c + 1.06, 0.55, 0.9)
bubbles(a + c, 2.0, 0.12, 14)
# --- 5: fishing
a = t[5]
for i, m in enumerate((74, 78, 81, 78, 74)):
    M(a + 0.04 + i * 0.17, squeeze((m, m - 12), 0.15), 0.75)
    M(a + 0.04 + i * 0.17, bass((38, 45, 38, 45, 38)[i], 0.2), 0.45)
for i in range(6):
    F(a + 0.92 + i * 0.075, tone(300 + 30 * (i % 2), 0.1, ((1, 1), (2, 0.5)), a=0.001, d=0.03), 0.2)
F(a + 0.95, creak(0.45), 0.25)
M(a + 0.95, strings((57, 60, 63, 66), 0.45, 0.05, 0.05, 3000), 0.4)
F(a + 1.38, whoosh(0.28, 400, 4200), 0.45)
pop(a + 1.40, 60, 0.45)
splash(a + 1.40, 0.35, 0.4, 0.5)
F(a + 1.60, bp(noise(0.16), 700, 6000) * env(int(0.16 * SR), 0.0005, 0.02) + 0.8 * tone(210, 0.16, d=0.03), 0.95)  # slap!
M(a + 1.60, timp(38), 0.4)
F(a + 1.66, np.sin(2 * np.pi * np.cumsum(np.linspace(500, 1150, int(0.42 * SR))) / SR) * np.sin(np.linspace(0, np.pi, int(0.42 * SR))), 0.10)
clank(a + 2.12, 620, 0.42, 0.5)
for i in range(7):
    F(a + 2.24 + i * 0.12, bp(noise(0.05), 600, 3500) * env(int(0.05 * SR), 0.001, 0.012), 0.20 - 0.02 * i)
for i, m in enumerate((74, 78, 81, 86)):
    M(a + 2.22 + i * 0.09, celesta(m), 0.25)
M(a + 2.5, squeeze((62, 66, 69, 74), 0.5), 1.1)
M(a + 2.5, bass(38, 0.5), 0.6)
# --- 6: an eye
a = t[6]
deep(a, t[7] - a, 0.45)
for i in range(16):
    F(a + 0.02 + i * 0.105, bp(noise(0.08), 2500, 8000) * np.sin(np.linspace(0, np.pi, int(0.08 * SR))), 0.12)
for i, m in enumerate((69, 74, 73, 69, 65, 64)):  # it hums the theme
    M(a + 0.05 + i * 0.18, marimba(m), 0.24)
M(a + 0.35, strings((38, 44, 50, 53), 1.9, 0.9, 0.1, 1500), 0.6)
lump(a + 0.3, 0.8, 0.55)
groan(a + 0.45, 0.6, 60, 0.25)
F(a + 1.18, bp(noise(0.3), 200, 1500) * np.sin(np.linspace(0, np.pi, int(0.3 * SR))), 0.35)
M(a + 1.24, timp(26), 0.7)
heart(a + 1.75, 0.5)
M(a + 2.12, horn((50, 56, 59, 65), 0.95), 1.15)
M(a + 2.12, strings((74, 80, 83, 86), 0.95, 0.02, 0.2, 5200), 0.42)
M(a + 2.12, timp(32), 0.7)
clank(a + 2.55, 1500, 0.15, 0.2)
F(a + 2.55, tone(700, 0.1, d=0.02), 0.2)
# --- 7: a giant octopus, and the cheese
a = t[7]
deep(a, t[8] - a, 0.4)
F(a, whoosh(1.1, 80, 900), 0.7)
M(a, horn((38, 45, 50, 57, 62), 1.25), 1.35)
M(a, strings((50, 57, 62, 65, 69), 1.35, 0.1, 0.3, 3200), 0.6)
for q in (0, 0.32, 0.64, 0.96):
    M(a + q, timp(26 + int(q * 6)), 0.7)
lump(a + 0.1, 0.9, 0.6)
pop(a + 1.28, 62, 0.5)
bubbles(a + 1.28, 0.8, 0.16, 26)
for i, m in enumerate((69, 74, 78, 81, 78, 81, 86)):
    M(a + 1.42 + i * 0.13, celesta(m), 0.25, 0.2)
    M(a + 1.42 + i * 0.13, pizz(m - 12), 0.22, -0.2)
lump(a + 1.80, 0.45, 0.35)
pop(a + 2.18, 70, 0.25)
coo(a + 2.42, 0.62, (170, 250, 330, 290), 0.55)
M(a + 2.30, squeeze((62, 66, 69, 74, 78), 0.9), 1.3)
M(a + 2.30, bass(38, 0.8), 0.6)
# --- 8: no light, no air
a = t[8]
for q in (0.06, 0.31, 0.38, 0.47, 0.60, 0.72):
    zap(a + q, 0.22)
buzz(a, 1.0, 50, 12, 0.28, ((0, 0.8), (0.5, 0.7), (1, 0)))
F(a + 0.80, tone(60, 0.7, ((1, 1), (2, 0.4)), d=0.16), 0.6)
deep(a, t[9] - a, 0.35)
M(a + 0.85, strings((38, 45, 50, 53), t[9] - a - 0.75, 0.5, 0.4, 1300), 0.55)
for i, m in enumerate((69, 65, 62, 60, 57)):
    M(a + 0.95 + i * 0.40, piano(m), 0.42)
for i in range(5):
    n = int(0.5 * SR)
    F(a + 0.7 + i * 0.6, bp(noise(0.5), 500, 2600) * np.sin(np.linspace(0, np.pi, n)) ** 2, 0.11, -0.2 + 0.4 * (i % 2))
    F(a + 1.2 + i * 0.32, tick(1900), 0.12)
heart(a + 1.6, 0.45)
heart(a + 2.4, 0.5)
# --- 9: three knocks from above
a = t[9]
deep(a, t[10] - a, 0.35)
M(a, strings((38, 45, 50), 2.0, 0.4, 0.15, 1100), 0.40)
for i, m in enumerate((62, 61, 57)):
    M(a + 0.15 + i * 0.55, piano(m - 12), 0.4)
groan(a + 0.9, 0.9, 55, 0.22)
for q in (2.02, 2.28, 2.54):
    bang(a + q, 1.35)
    grit(a + q + 0.02, 0.4, 0.14)
M(a + 2.02, strings((74, 75, 80), 1.85, 0.05, 0.3, 4200), 0.20)
for q in (2.85, 3.25, 3.6):
    heart(a + q, 0.6)
for i in range(7):
    F(a + 3.0 + i * 0.125, creak(0.13), 0.30)
# --- 10: a hug, and up!
a, c = t[10], 0.62
deep(a, t[11] - a, 0.35)
coo(a + 0.05, 0.5, (200, 310, 260), 0.55)
M(a, squeeze((62, 66, 69, 74), 0.55), 1.3)
M(a, bass(38, 0.5), 0.6)
lump(a + c, 0.5, 0.6)
groan(a + c + 0.1, 0.4, 110, 0.2)
go = a + c + 0.62
boom(go, 0.8)
F(go, whoosh(t[11] - go + 0.3, 200, 4500), 0.75)
bubbles(go, t[11] - go, 0.18, 45)
i, x = 0, a + c
while x < go - 0.02:
    M(x, snare(0.08), 0.10 + 0.02 * i)
    x += 0.1
    i += 1
shanty(go, t[11], 0.120, 1.3, 2)
M(go, strings((52, 59, 64, 68, 71), t[11] - go, 0.6, 0.05, 4200), 0.6)
# --- 11: saved! ... and a wave
a = t[11]
splash(a, 1.0, 1.1)
rush(a, 1.2, 0.35, 400, 6000, pts=((0, 1), (0.5, 0.5), (1.2, 0)))
bang(a + 0.08, 0.5)
shanty(a, a + 2.0, 0.135, 1.25, 2, i0=0)
M(a, horn((52, 59, 64, 68), 0.7), 1.1)
for q in (0.35, 0.95, 1.6):  # gulls
    n = int(0.28 * SR)
    F(a + q, np.sin(2 * np.pi * np.cumsum(np.interp(np.linspace(0, 1, n), (0, 0.3, 1), (1500, 2100, 1300))) / SR) * np.sin(np.linspace(0, np.pi, n)) * (0.7 + 0.3 * np.sin(np.arange(n) / SR * 2 * np.pi * 38)), 0.07, 0.6)
coo(a + 1.05, 0.6, (240, 330, 300), 0.4)
F(a + 1.3, np.pad(bp(noise(2.75), 60, 1300), 0)[: int((TOTAL - a - 1.3) * SR)] * np.linspace(0, 1, int((TOTAL - a - 1.3) * SR)) ** 1.6, 1.1)
M(a + 2.02, horn((40, 46, 52, 58), TOTAL - a - 2.0), 1.3)
M(a + 2.02, strings((76, 77, 82), TOTAL - a - 2.0, 0.05, 0.05, 5200), 0.34)
for i in range(7):
    M(a + 2.02 + i * 0.27, timp(28 + i % 2), 0.5 + 0.05 * i)
rush(TOTAL - 0.75, 0.75, 1.0, 200, 7000, pts=((0, 0), (0.55, 1), (0.75, 1)))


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
