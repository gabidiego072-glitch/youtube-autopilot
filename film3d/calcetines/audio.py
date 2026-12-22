"""Score and sound effects of "la ciudad de los calcetines", placed from the same shot list as the picture -> mix.wav"""

import json, pathlib, subprocess, sys, types
import numpy as np, soundfile as sf

H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else H)
sys.path.insert(0, str(R / "cartoon2d/lib"))
import sound as S
from sound import SR, bp, celesta, env, hz, marimba, noise, pizz, tone

LEN = json.loads((H / "vo/len.json").read_text())
PAD = [0.45, 0.34, 0.34, 1.05, 0.36, 0.36, 0.40, 0.42, 1.05, 0.62]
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


def meow(d=0.5):
    n = int(d * SR)
    tt = np.arange(n) / SR
    u = tt / d
    f = 560 + 330 * np.sin(np.pi * u**0.7) - 160 * u
    p = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * p) / k**0.8 for k in range(1, 12))
    a, b = bp(s, 700, 1500), bp(s, 1500, 3600)
    return (a * (1 - u) + b * np.sin(np.pi * u) * 1.2) * np.sin(np.pi * u) ** 0.5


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


def shh(d=0.55):
    n = int(d * SR)
    tt = np.arange(n) / SR
    return bp(noise(d), 2500, 8500) * np.minimum(1, tt / 0.06) * np.minimum(1, (d - tt) / 0.25)


B = 0.3  # an eighth note at 100 bpm


# --- 0: pop! out of the basket and off on tiptoe
def pop(at, m=72, g=0.3):
    n = int(0.12 * SR)
    tt = np.arange(n) / SR
    F(at, np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + 1.6 * tt / 0.12)) / SR) * np.exp(-tt / 0.03), g)


def boing(at, g=0.2, f=190):
    n = int(0.5 * SR)
    tt = np.arange(n) / SR
    F(at, np.sin(2 * np.pi * np.cumsum(f + 200 * tt + 28 * np.sin(2 * np.pi * 15 * tt)) / SR) * np.exp(-tt / 0.14), g)


def hop(at, g=0.12, pan=0.0):
    F(
        at,
        tone(210, 0.10, ((1, 1), (2, 0.3)), d=0.022)
        + 0.5 * bp(noise(0.10), 500, 3500) * env(int(0.10 * SR), 0.001, 0.015),
        g,
        pan,
    )


def giggle(at, base=79, g=0.07, n=5):
    for i in range(n):
        k = int(0.075 * SR)
        tt = np.arange(k) / SR
        f = hz(base + (3, 5, 2, 4, 0)[i % 5]) * (1 + 0.10 * np.sin(np.pi * tt / 0.075))
        F(
            at + i * 0.095,
            bp(sum(np.sin(j * 2 * np.pi * np.cumsum(f) / SR) / j for j in range(1, 6)), 600, 4200)
            * np.sin(np.pi * tt / 0.075),
            g,
        )


def sneak(a, b, up=0, mel=True, drum=False):
    line = (43, 50, 46, 50, 43, 50, 45, 48)
    tune = (67, None, 70, 74, None, 72, 70, None, 69, None, 67, 69, None, 66, None, None)
    i, x = 0, a
    while x < b - 0.02:
        M(x, bass(line[i % 8] + up), 0.36)
        if i % 2:
            M(x, brush(), 0.04 if not drum else 0.07, 0.3)
        q = tune[i % 16]
        if mel and q:
            M(x, pizz(q + up), 0.22, 0.25)
            M(x, marimba(q + 12 + up), 0.10, -0.25)
        i += 1
        x += B


def jolly(a, b, g=1.0, start=0):  # the town: an oompah with a music box on top
    ch = ((43, (59, 62, 67)), (48, (60, 64, 67)), (43, (59, 62, 67)), (50, (60, 62, 66)))
    tune = (79, 83, 86, 83, 84, 88, 86, 84, 83, 86, 91, 86, 84, 83, 81, 78)
    i, x = 0, a
    while x < b - 0.02:
        c = ch[((i + start) // 4) % 4]
        if i % 2 == 0:
            M(x, bass(c[0] if i % 4 == 0 else c[0] + 7), 0.5 * g)
        else:
            for m in c[1]:
                M(x, pizz(m), 0.13 * g, 0.3)
            M(x, brush(), 0.06 * g, 0.35)
        m = tune[(i + start) % 16]
        M(x, celesta(m), 0.19 * g, -0.2)
        M(x, marimba(m - 12), 0.12 * g, 0.2)
        i += 1
        x += B


pop(0.0, 67, 0.34)
boing(0.02, 0.22)
sneak(0.0, T[1])
F(1.0, whoosh(0.42, 600, 4000), 0.14)
boing(1.42, 0.20, 230)
hop(1.42, 0.22)
F(1.85, celesta(98), 0.14)
for i in range(5):
    hop(2.3 + 0.23 * (i + 1), 0.13, 0.1 + 0.1 * i)
for i in range(9):
    F(
        0.15 + 0.32 * i, bp(noise(0.16), 900, 5000) * np.sin(np.linspace(0, np.pi, int(0.16 * SR))), 0.05, 0.5
    )  # rummaging
# --- 1: night
M(T[1], strings((43, 50, 58, 62), 2.6, 0.4), 0.30)
for i, m in enumerate((74, 70, 67)):
    M(T[1] + i * 0.14, celesta(m), 0.14)
pop(T[1] + 0.44, 76, 0.22)
pop(T[1] + 0.52, 79, 0.18)
for i in range(4):
    M(T[1] + 0.62 + 0.15 * i, pizz(67 + i), 0.24)
F(T[1] + 1.2, whoosh(0.4, 500, 4000), 0.16)
for i in range(4):
    hop(T[1] + 1.22 + 0.30 * (i + 1), 0.16)
giggle(T[1] + 1.30)
# --- 2: following in the dark: three knocks and a tiny creak
sneak(T[2], T[3], -2)
for i in range(3):
    F(T[2] + 0.19 + i * 0.37, tone(620, 0.09, ((1, 1), (2.4, 0.5)), a=0.0005, d=0.018), 0.30)
F(T[2] + 1.05, creak(0.42), 0.16)
F(T[2] + 1.1, whoosh(0.8, 800, 6000), 0.09)
for i, m in enumerate((74, 79, 83)):
    M(T[2] + 1.12 + i * 0.07, celesta(m), 0.15)
for i in range(4):
    step(T[2] + 0.12 + i * 0.42, 0.10, pan=0.4)
F(T[2] + 2.5, creak(0.3), 0.12)
# --- 3: the breath before... and the whole town
t3 = T[3]
hit = t3 + 0.75
M(t3, strings((57, 60, 66, 69), 0.85, 0.5, 0.06), 0.42)
F(t3 + 0.05, whoosh(0.75, 300, 5000), 0.16)
M(hit, tone(49, 1.6, ((1, 1), (2, 0.6), (3, 0.3)), d=0.5), 0.6)
M(hit, strings((43, 55, 59, 62, 67, 71, 79), 2.4, 0.06, 0.7, 4400), 0.72)
F(hit, whoosh(1.7, 400, 6500), 0.20)
for i, m in enumerate((67, 71, 74, 79, 83, 86, 91, 95, 98)):
    M(hit + i * 0.06, celesta(m), 0.20, -0.5 + i * 0.12)
for i in range(3):
    F(hit + 0.9 + 0.2 * i, S.celesta(103 - 3 * i), 0.07, 0.4)
# --- 4-5: the jolly tour
jolly(hit + 4 * B, T[6])
M(T[4], strings((55, 59, 62), 3.0, 0.4), 0.22)
F(T[4] + 1.3, whoosh(0.5, 400, 3500), 0.10)
for a in (0.35, 0.8):
    giggle(T[4] + a, 81, 0.05, 4)
for i in range(6):
    F(T[5] + 0.1 + i * 0.25, tone(2900 + 500 * (i % 2), 0.12, ((1, 1), (1.7, 0.5)), a=0.0005, d=0.03), 0.09, -0.1)
n = int(1.0 * SR)
tt = np.arange(n) / SR
F(T[5] + 1.62, bp(noise(1.0), 120, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt)) * np.sin(np.pi * tt), 0.30)
for i, m in enumerate((79, 83, 86, 91, 95)):
    F(T[5] + 2.7 + i * 0.13, tone(hz(m), 0.10, ((1, 1), (3, 0.25)), d=0.03), 0.10)
for i in range(4):
    boing(T[5] + 2.9 + i * 0.37, 0.09, 260)
# --- 6: all alone: the music box runs down
t6 = T[6]
for i, m in enumerate((79, 74, 70, 67, 75, 72, 69)):
    M(t6 + 0.05 + i * (0.36 + 0.02 * i), celesta(m), 0.24)
    M(t6 + 0.05 + i * (0.36 + 0.02 * i), piano(m - 12), 0.18)
M(t6, strings((43, 50, 58, 62), 1.6, 0.4), 0.34)
M(t6 + 1.5, strings((48, 51, 55, 60), 1.7, 0.4), 0.34)
F(t6 + 1.75, whoosh(0.6, 500, 1800), 0.05)
# --- 7: the twin
t7 = T[7]
for i, m in enumerate((70, 74, 77)):
    M(t7 + i * 0.28, piano(m), 0.24)
M(t7, strings((51, 58, 62, 67), 1.25, 0.3, 0.1), 0.34)
pop(t7 + 1.42, 76, 0.28)
pop(t7 + 1.50, 81, 0.24)
M(t7 + 1.42, pizz(62), 0.4)
M(t7 + 1.42, pizz(68), 0.4)
M(t7 + 1.42, bass(38), 0.5)
for i in range(4):
    M(t7 + 1.85 + i * 0.19, pizz(69 + i * 2), 0.24)
# --- 8: running... and the hug
t8 = T[8]
hug = t8 + 1.22
for i in range(5):
    hop(t8 + 0.05 + 0.2 * (i + 1), 0.17)
for i in range(8):
    M(t8 + i * 0.145, marimba(67 + (0, 4, 7, 12, 16, 19, 24, 28)[i] - 12), 0.22)
M(t8, strings((50, 57, 60, 66), 1.25, 0.9, 0.05), 0.42)
boing(hug, 0.18, 170)
F(hug, tone(120, 0.3, ((1, 1), (2, 0.5)), d=0.05), 0.4)
M(hug, bass(43, 1.4), 0.6)
M(hug, strings((43, 55, 59, 62, 67, 71, 74), 2.3, 0.06, 0.6, 4400), 0.72)
for i, m in enumerate((67, 71, 74, 79, 83, 86, 91)):
    M(hug + i * 0.05, celesta(m), 0.22, -0.4 + i * 0.13)
for i, m in enumerate((86, 83, 84, 86, 91)):
    M(hug + 0.45 + i * B, piano(m - 12), 0.24)
    M(hug + 0.45 + i * B, celesta(m), 0.10)
n = int(1.9 * SR)
tt = np.arange(n) / SR
F(
    hug + 0.05, bp(noise(1.9), 900, 5200) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * tt))) * np.exp(-tt / 0.7), 0.15
)  # tiny claps
for a in (0.1, 0.5, 0.9):
    giggle(hug + a, 78 + int(a * 6), 0.05)
# --- 9: barefoot; and another pair of eyes: back to the first bar
t9 = T[9]
jolly(t9, t9 + 1.15, 0.8)
F(t9 + 0.95, creak(0.2), 0.12)
F(t9 + 1.15, tone(300, 0.12, ((1, 1), (2.4, 0.5)), d=0.02), 0.22)
for i in range(4):
    M(t9 + 1.25 + i * 0.13, pizz(66 + i), 0.18 + 0.03 * i)
pop(t9 + 1.80, 72, 0.30)
boing(t9 + 1.82, 0.16)
sneak(t9 + 1.85, TOTAL - 0.02)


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
