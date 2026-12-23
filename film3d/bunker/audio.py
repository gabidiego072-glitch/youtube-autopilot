"""Score and sound effects of "100 días en un búnker", placed from the same shot list as the picture -> mix.wav"""

import json, pathlib, subprocess, sys, types
import numpy as np, soundfile as sf

H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else H)
sys.path.insert(0, str(R / "cartoon2d/lib"))
import sound as S
from sound import SR, bp, celesta, env, hz, marimba, noise, pizz, tone

LEN = json.loads((H / "vo/len.json").read_text())
PAD = [0.30, 0.38, 0.38, 0.40, 0.60, 0.95, 0.50, 0.70, 0.85, 0.45]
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


# --- 0: run!
for i in range(int(T[1] / 0.17)):
    x = i * 0.17
    M(x, bass((45, 45, 57, 45, 48, 45, 56, 45)[i % 8], 0.2), 0.5)
    M(x, snare(0.10), 0.16 if i % 4 == 2 else 0.07, 0.15)
    if i % 2 == 0:
        M(x, pizz((69, 72, 76, 75, 77, 76, 80, 81)[(i // 2) % 8]), 0.26, 0.25)
M(0, horn((57, 60, 64), 0.5), 0.8)
M(0.95, horn((58, 62, 65), 0.45), 0.8)
M(1.70, horn((59, 63, 68), 0.9), 0.9)
for at, p in ((0.0, 0.45), (0.95, -0.45), (1.70, 0.35)):
    boom(at, 0.85, p)
    M(at, timp(33), 0.5)
for i in range(7):
    step(0.05 + i * 0.29, 0.20, False)
F(2.05, whoosh(0.68, 300, 5200), 0.42)
# --- 1: the door, the wheel, the shake
t1 = T[1]
F(t1, whoosh(0.6, 200, 2200), 0.25)
F(t1 + 0.05, creak(0.55), 0.14)
clank(t1 + 0.67, 300, 0.75, 1.2)
M(t1 + 0.67, timp(33, 1.4), 0.7)
for i in range(6):
    F(t1 + 0.76 + i * 0.09, tick(1500 + 120 * i), 0.16)
M(t1 + 0.7, strings((45, 52, 57, 60), 2.1, 0.5), 0.34)
boom(t1 + 1.52, 1.0)
M(t1 + 1.52, timp(29, 1.4), 0.6)
grit(t1 + 1.6, 0.9, 0.2)
boom(t1 + 2.15, 0.55, 0.4)
grit(t1 + 2.25, 0.6, 0.14)
for i in range(5):
    F(t1 + 1.75 + i * 0.21, tone(1250, 0.10, ((1, 1), (2.2, 0.3)), d=0.02), 0.05)  # the lamp rattles
# --- 2-3: the thief
t2, t3 = T[2], T[3]
march(t2, t3, drum=False)
for i in range(4):
    F(t2 + 0.02 + i * 0.26, tick(1900 + 150 * i), 0.13, 0.3)
M(t2 + 1.35, horn((56, 59, 62, 65), 0.45), 0.7)
pop(t2 + 1.36, 64, 0.3)
for i in range(12):
    F(t2 + 0.3 + i * 0.185, tone(840 + 60 * (i % 3), 0.05, ((1, 1), (2.6, 0.5)), a=0.0005, d=0.012), 0.07, 0.6 - i * 0.1)
    if i % 3 == 0:
        squeak(t2 + 0.33 + i * 0.185, 98 + i % 5, 0.04)
march(t3, t3 + 0.55, drum=False)
M(t3 + 0.62, horn((56, 59, 62, 65), 0.35), 0.6)
squeak(t3 + 0.64, 103, 0.14)
squeak(t3 + 0.75, 106, 0.12)
for i, m in enumerate((69, 73, 76, 81)):
    M(t3 + 1.15 + i * 0.11, marimba(m), 0.24)
    M(t3 + 1.15 + i * 0.11, celesta(m + 12), 0.12)
clank(t3 + 1.62, 1300, 0.12, 0.2)
M(t3 + 1.75, horn((69,), 0.12), 0.5)
M(t3 + 1.90, horn((69,), 0.10), 0.5)
M(t3 + 2.02, horn((69, 73, 76), 0.7), 0.7)
for i in range(4):
    M(t3 + 1.75 + 0.07 * i, snare(0.08), 0.10)
M(t3 + 2.02, snare(0.2), 0.2)
squeak(t3 + 1.92, 105, 0.10)
# --- 4: a month flies by
t4 = T[4]
M(t4, strings((45, 57, 61, 64), 1.3, 0.3), 0.30)
for i, m in enumerate((81, 76, 73)):
    M(t4 + 0.1 + i * 0.13, celesta(m), 0.18)
pop(t4 + 0.52, 60, 0.2)
n = 0
for a in (1.10, 1.30, 1.50, 1.70, 1.90, 2.10):
    M(t4 + a, pizz((69, 71, 73, 74, 76, 78)[n]), 0.34)
    M(t4 + a, marimba((57, 59, 61, 62, 64, 66)[n]), 0.26)
    F(t4 + a, tick(2600), 0.16)
    n += 1
for i in range(20):
    scratch(t4 + 1.08 + i * 0.056, 0.10)
pop(t4 + 1.20, 74, 0.26)
pop(t4 + 1.94, 79, 0.28)
M(t4 + 2.15, strings((45, 57, 61, 64, 69), T[5] - t4 - 2.1, 0.12, 0.4, 3600), 0.45)
for i, m in enumerate((81, 85, 88, 93)):
    M(t4 + 2.15 + i * 0.09, celesta(m), 0.20)
# --- 5: a dead radio... a thump... and swing!
t5 = T[5]
hiss = bp(noise(0.98), 700, 3800) * (0.5 + 0.5 * np.sign(np.sin(np.linspace(0, 60, int(0.98 * SR)))))
F(t5, hiss, 0.11, 0.2)
for i in range(3):
    F(t5 + 0.15 + 0.22 * i, tone(700 + 300 * i, 0.16, ((1, 1), (1.02, 0.8)), d=0.05), 0.06, 0.2)
clank(t5 + 0.98, 210, 0.5, 0.35)
beat, a0, a1 = 0.4, t5 + 1.12, T[6] + 0.72
F(a0 - 0.1, bp(noise(0.14), 800, 4000), 0.1)
prog = ((45, (69, 73, 76, 78)), (50, (69, 74, 78, 81)), (52, (68, 71, 74, 80)), (45, (69, 73, 76, 81)))
lick = (81, 78, 76, 73, 76, 78, 81, 85, 83, 81, 78, 76, 80, 83, 86, 88)
start = t5 + 1.55 - beat  # the cut to the dance falls on a beat
i, x = 0, start
while x < a1:
    b_, ch = prog[(i // 4) % 4]
    M(x, bass(b_ + (0, 4, 7, 9)[i % 4], 0.36), 0.62)
    M(x, bp(noise(0.18), 6000, 12000) * env(int(0.18 * SR), 0.001, 0.05), 0.10, 0.3)
    if i % 2:
        M(x, snare(), 0.20)
        M(x, horn(ch, 0.16), 0.55, -0.2)
    M(x + beat * 0.667, bp(noise(0.08), 7000, 12000) * env(int(0.08 * SR), 0.001, 0.02), 0.08, 0.3)
    for q, dx in ((0, 0), (1, 0.667)):
        m = lick[(2 * i + q) % 16]
        M(x + beat * dx, piano(m - 12, 0.5), 0.30, 0.15)
        M(x + beat * dx, horn((m,), 0.18), 0.34, 0.1)
    i += 1
    x += beat
for i in range(5):
    step(t5 + 1.55 + beat * (i + 0.95), 0.18, False)
# --- 6: the light dies
t6 = T[6]
n = int(0.75 * SR)
tt = np.arange(n) / SR
f = 440 * np.exp(-tt * 2.6)
F(t6 + 0.62, bp(sum(np.sin(2 * np.pi * k * np.cumsum(f) / SR) / k for k in range(1, 6)), 100, 2500) * (1 - tt / 0.75), 0.16)  # the music runs down
for a in (0.45, 0.58, 0.70):
    F(t6 + a, bp(noise(0.05), 2500, 9000), 0.10)
F(t6 + 0.92, tone(120, 0.3, ((1, 1), (3, 0.5)), a=0.0005, d=0.05), 0.4)
F(t6 + 1.12, bp(noise(0.3), 2000, 8000) * env(int(0.3 * SR), 0.01, 0.09), 0.12)  # the lantern
M(t6 + 1.0, strings((45, 52, 60, 64), T[7] - t6 - 0.6, 0.6, 0.6, 1700), 0.42)
for i, m in enumerate((76, 72, 71, 69)):
    M(t6 + 1.25 + i * 0.44, piano(m), 0.26)
F(t6 + 1.8, bp(noise(0.5), 300, 1500) * np.sin(np.linspace(0, np.pi, int(0.5 * SR))), 0.05)
# --- 7: a tomato
t7 = T[7]
M(t7, strings((43, 50, 59, 62), 1.1, 0.4, 0.2, 1800), 0.36)
M(t7 + 0.35, piano(74), 0.2)
hit = t7 + 1.02
pop(hit, 76, 0.34)
M(hit, bass(38, 1.5), 0.6)
M(hit, strings((50, 57, 62, 66, 69, 74), T[8] - hit + 0.1, 0.06, 0.5, 4200), 0.66)
for i, m in enumerate((62, 66, 69, 74, 78, 81, 86, 90)):
    M(hit + i * 0.06, celesta(m), 0.22, -0.4 + 0.1 * i)
for i in range(4):
    squeak(hit + 0.35 + i * 0.28, 103 + i, 0.07)
for i, m in enumerate((78, 76, 78, 81)):
    M(hit + 0.6 + i * 0.22, piano(m), 0.24)
# --- 8: silence... knock, knock, knock
t8 = T[8]
M(t8, strings((45, 57), 1.35, 0.4, 0.3, 900), 0.12)
for i in range(4):
    F(t8 + 0.1 + i * 0.34, tick(1500), 0.05)
for a in (1.32, 1.58, 1.84):
    knock(t8 + a, 0.95)
    grit(t8 + a + 0.03, 0.4, 0.10)
F(t8 + 0.52, bp(noise(0.12), 900, 5000) * env(int(0.12 * SR), 0.004, 0.03), 0.16)  # a bite
heart(t8 + 2.0, 0.5)
heart(t8 + 2.5, 0.6)
F(t8 + 2.0, creak(0.65), 0.20)
F(t8 + 2.62, creak(0.6), 0.16)
M(t8 + 1.9, strings((52, 56, 59, 62), T[9] - t8 - 1.85, 1.0, 0.06, 2600), 0.40)
# --- 9: the war is over
t9 = T[9]
M(t9, timp(33, 1.8), 0.7)
M(t9, strings((45, 57, 61, 64, 69, 73, 76, 81), 3.3, 0.05, 0.8, 4600), 0.80)
for i, m in enumerate((69, 73, 76, 81, 85, 88, 93)):
    M(t9 + i * 0.055, celesta(m), 0.20, -0.4 + i * 0.13)
for a, m in ((0.0, 69), (0.30, 73), (0.60, 76), (0.90, 81), (1.5, 80), (1.8, 78), (2.1, 76), (2.7, 78), (3.0, 80)):
    M(t9 + a, horn((m - 12, m), 0.5), 0.46)
for i in range(11):
    if i % 2 == 0:
        M(t9 + i * 0.3, bass((45, 52, 50, 57, 52, 40)[(i // 2) % 6]), 0.45)
for q in (0.25, 0.75, 1.9, 2.6):  # birds
    for j in range(3):
        squeak(t9 + q + j * 0.13, 101 + 3 * (j % 2), 0.045)
F(t9 + 0.0, whoosh(0.8, 500, 5000), 0.18)
F(t9 + 1.62, tone(160, 0.2, ((1, 1), (2, 0.5)), d=0.03) + 0.5 * bp(noise(0.2), 800, 3000) * env(int(0.2 * SR), 0.001, 0.03), 0.3)
for i in range(4):
    step(t9 + 0.45 + i * 0.27, 0.12)
x = t9 + 3.3  # off again: the pulse of the first shot comes back
i = 0
while x < TOTAL - 0.02:
    M(x, bass((45, 45, 57, 45, 48, 45, 56, 45)[i % 8], 0.2), 0.5)
    M(x, snare(0.10), 0.07 + 0.012 * i, 0.15)
    if i % 2 == 0:
        step(x, 0.18, False)
        M(x, pizz((69, 72, 76, 80)[(i // 2) % 4]), 0.24)
    i += 1
    x += 0.17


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
