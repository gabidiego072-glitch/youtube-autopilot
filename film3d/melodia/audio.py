"""Jingle Bells played by the bars, with a small orchestra under it. python audio.py OUT -> OUT/mix.wav"""

import pathlib, subprocess, sys
import numpy as np, soundfile as sf

H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else H)
sys.path[:0] = [str(R), str(R / "cartoon2d/lib")]
import sound as S
from sound import SR, bp, env, hz, noise, tone
from film3d.melodia import score as N

S.start(N.END, 5)
mus, fx, put = S.mus, S.fx, S.put


def glock(m, d=1.7):  # a metal bar: its real overtones, and the tap of the ball
    s = tone(hz(m), d, ((1, 1), (2.756, 0.34), (5.404, 0.13), (8.93, 0.05)), a=0.0008, d=0.55)
    c = bp(noise(0.03), 2500, 9000) * env(int(0.03 * SR), 0.0003, 0.004)
    s[: len(c)] += 0.35 * c
    return s


def wood(m, d=0.9):
    s = tone(hz(m), d, ((1, 1), (3.93, 0.28), (9.2, 0.07)), a=0.001, d=0.26)
    c = bp(noise(0.04), 300, 2600) * env(int(0.04 * SR), 0.0005, 0.007)
    s[: len(c)] += 0.6 * c
    return s


def strings(ms, dur, a=0.25, r=0.35, bright=2400):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = np.zeros(n)
    for m in ms:
        for d in (-0.07, 0.0, 0.06):
            f = hz(m + d)
            ph = 2 * np.pi * f * tt + 0.22 * np.sin(2 * np.pi * 5.2 * tt + m)
            s += sum(np.sin(k * ph) / k for k in range(1, 8) if k * f < bright * 2)
    return bp(s, 60, bright) / (len(ms) * 3) * np.minimum(1, tt / a) * np.minimum(1, (dur - tt) / r)


def sleigh():
    n = int(0.16 * SR)
    x = bp(noise(0.16), 5200, 13000) * env(n, 0.003, 0.035)
    t = np.arange(n) / SR
    return x + 0.12 * sum(np.sin(2 * np.pi * f * t) for f in (6120, 7340, 8810)) * env(n, 0.002, 0.03)


def whoosh(d, lo, hi):
    n = int(d * SR)
    t = np.arange(n) / SR
    return bp(noise(d), lo, hi) * np.sin(np.pi * t / d) ** 2


ang = lambda i: 0.45 * np.sin(i * 0.7)
for i, (t, m, l) in enumerate(N.MELODY):
    put(mus, t, glock(m), 0.35 * ang(i), 0.42 * l)
    put(mus, t, wood(m - 12), 0.35 * ang(i), 0.26 * l)
for i, (t, m, l) in enumerate(N.SECOND):
    put(mus, t, glock(m, 0.9), -0.45, 0.13)
for t, m, l in N.BASS:
    put(mus, t, wood(m - 0, 1.2), 0.4, 0.40)
for b, c in enumerate(N.BARS):
    t = N.T0 + b * 4 * N.Q
    ch = N.CH[c]
    full = b >= 8
    g = 0.10 + 0.012 * b
    if b >= 1:
        put(
            mus,
            t - 0.05,
            strings([x - (12 if i == 0 else 0) for i, x in enumerate(ch)], 4 * N.Q + 0.3, bright=1800 + 110 * b),
            0,
            g * 2.3,
        )
    for k in range(4):
        if b >= 2:
            put(
                mus,
                t + k * N.Q,
                tone(hz(ch[0] - 24 if k % 2 == 0 else ch[2] - 24), 0.45, ((1, 1), (2, 0.4), (3, 0.12)), d=0.17),
                0,
                0.34 if full else 0.24,
            )
        if b >= 4:
            put(mus, t + k * N.Q, sleigh(), 0.25, 0.075 if full else 0.05)
            put(mus, t + (k + 0.5) * N.Q, sleigh(), 0.25, 0.035 if full else 0.0)
# the fall from the star, the spring, the flight and the star
put(fx, 0.0, whoosh(0.7, 400, 3000), 0, 0.12)
j, s = N.JUMP, N.STAR
n = int(0.7 * SR)
tt = np.arange(n) / SR
put(
    fx,
    j - 0.03,
    np.sin(2 * np.pi * np.cumsum(150 + 260 * tt + 26 * np.sin(2 * np.pi * 17 * tt)) / SR) * np.exp(-tt / 0.2),
    0,
    0.42,
)
put(fx, j, tone(58, 0.6, ((1, 1), (2, 0.4)), d=0.13), 0, 0.6)
put(fx, j, whoosh(1.4, 500, 6500), 0, 0.26)
for i in range(22):
    put(
        mus,
        j + 0.06 + i * 1.24 / 22,
        glock((60, 62, 64, 67, 69)[i % 5] + 12 * (i // 5), 0.8),
        -0.6 + i * 0.055,
        0.05 + 0.007 * i,
    )
put(mus, j, strings((55, 62, 65, 71), s - j, 0.9, 0.05, 4200), 0, 0.42)
put(mus, s, strings((48, 55, 60, 64, 67, 72, 76), 2.7, 0.02, 1.5, 4600), 0, 0.75)
put(mus, s, tone(hz(36), 2.4, ((1, 1), (2, 0.6), (3, 0.3)), d=0.8), 0, 0.7)
for i, m in enumerate((72, 76, 79, 84, 88, 91, 96)):
    put(mus, s + 0.03 * i, glock(m, 2.4), -0.5 + 0.16 * i, 0.30)
rng = np.random.default_rng(2)
for i in range(34):
    put(
        fx,
        s + 0.15 + rng.uniform(0, 1.9),
        glock(int(rng.choice((84, 88, 91, 96, 98, 100))), 0.7),
        rng.uniform(-0.8, 0.8),
        rng.uniform(0.012, 0.045),
    )
put(fx, s, bp(noise(1.6), 3000, 14000) * env(int(1.6 * SR), 0.003, 0.4), 0, 0.16)


def reverb(x, d=1.9, wet=0.26):
    n = int(d * SR)
    ir = np.random.default_rng(3).standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / (d / 5))[:, None]
    L = len(x) + n
    W = np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[: len(x)]
    W = np.stack([bp(W[:, c], 250, 7000) for c in (0, 1)], 1)
    return x + W * (wet * np.sqrt((x**2).mean()) / max(1e-9, np.sqrt((W**2).mean())) * 1.6)


x = reverb(mus.copy()) + reverb(fx.copy(), 1.2, 0.18) * 0.8
x = x[: int(N.FRAMES / N.FPS * SR)]
k = int(0.12 * SR)
x[-k:] *= np.linspace(1, 0, k)[:, None]
x /= np.abs(x).max() / 0.9
sf.write(OUT / "mix_raw.wav", x, SR)
subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        str(OUT / "mix_raw.wav"),
        "-af",
        "alimiter=limit=0.75:attack=3:release=60:level=0,loudnorm=I=-14:TP=-1.2:LRA=9",
        "-ar",
        "48000",
        str(OUT / "mix.wav"),
    ],
    check=True,
)
print("total", N.FRAMES / N.FPS)
