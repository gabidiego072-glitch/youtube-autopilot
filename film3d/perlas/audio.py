"""An original score for the sea of beads: harp, strings and a choir that follow the ball, the jumps and the whale.
python audio.py OUT -> OUT/mix.wav"""

import pathlib
import subprocess
import sys

import numpy as np
import soundfile as sf

H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else H)
sys.path[:0] = [str(R), str(R / "cartoon2d/lib")]
import sound as S  # noqa: E402
from sound import SR, bp, env, hz, noise, tone  # noqa: E402

from film3d.perlas import sea as N  # noqa: E402

S.start(N.END, 11)
mus, fx, put = S.mus, S.fx, S.put
rng = np.random.default_rng(4)


def clock(d):
    return np.arange(int(d * SR)) / SR


def harp(m, d=2.2):
    s = tone(hz(m), d, ((1, 1), (2, 0.42), (3, 0.2), (4, 0.1), (5, 0.05)), a=0.002, d=0.75)
    c = bp(noise(0.02), 800, 5000) * env(int(0.02 * SR), 0.0005, 0.004)
    s[: len(c)] += 0.12 * c
    return s


def glass(m, d=1.6):
    return tone(hz(m), d, ((1, 1), (2.76, 0.28), (5.4, 0.1)), a=0.001, d=0.5)


def voices(ms, d, a, r, bright=2200, vowel=0.0):
    """Strings, or a choir when vowel > 0 (the 'ah' bands stand out)."""
    t = clock(d)
    s = np.zeros(len(t))
    for m in ms:
        for c in (-0.08, 0.0, 0.07):
            ph = 2 * np.pi * hz(m + c) * t + 0.25 * np.sin(2 * np.pi * (4.7 + c * 4) * t + m)
            s += sum(np.sin(k * ph) / k for k in range(1, 9) if k * hz(m) < bright * 1.6)
    s = bp(s, 60, bright)
    if vowel:
        s = (1 - 0.6 * vowel) * s + vowel * (1.6 * bp(s, 620, 1150) + bp(s, 2300, 2900))
    return s / (3 * len(ms)) * np.minimum(1, t / a) * np.minimum(1, (d - t) / r)


def glide(f, d, wob=0.006, parts=((1, 1), (2, 0.3), (3, 0.12))):
    """A voice that follows a curve of (moment 0-1, Hz)."""
    t = clock(d)
    x, y = zip(*f, strict=True)
    p = np.exp(np.interp(t / d, x, np.log(y))) * (1 + wob * np.sin(2 * np.pi * 5 * t))
    ph = 2 * np.pi * np.cumsum(p) / SR
    return sum(g * np.sin(k * ph) for k, g in parts) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.6


def water(d, lo, hi, a, r):
    t = clock(d)
    return bp(noise(d), lo, hi) * np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / r)


def rain(t0, t1, n, g, low=86):
    for t in np.sort(rng.uniform(0, 1, n)) ** 1.4 * (t1 - t0) + t0:
        put(
            fx,
            t,
            glass(int(rng.choice((0, 2, 4, 7, 9, 12, 14, 16))) + low, 0.6),
            rng.uniform(-0.8, 0.8),
            g * rng.uniform(0.4, 1),
        )


# the ball falls; the sea answers in D major, one harp note for every ring
put(fx, 0.0, glide(((0, 1500), (1, 520)), N.DROP, 0, ((1, 1),)), -0.3, 0.07)
put(mus, 0.0, voices((50, 57, 62), 3.2, 0.15, 1.2, 1100), 0, 0.22)
put(fx, N.DROP, tone(73, 1.2, ((1, 1), (2, 0.5)), d=0.35), -0.2, 0.55)
put(fx, N.DROP, water(0.8, 700, 5200, 0.01, 0.14), -0.2, 0.22)
for i, m in enumerate((38, 50, 57, 62)):
    put(mus, N.DROP + 0.012 * i, harp(m, 3), -0.2, 0.36)
Q = 0.19
for i, m in enumerate((66, 69, 74, 78, 81, 78, 74, 69, 73, 76, 81, 85)):
    put(mus, N.DROP + 0.2 + i * Q, harp(m), -0.4 + 0.07 * i, 0.26 - 0.006 * i)
# the swell: rolling harp and strings that open up, a chord for every wave
CH = (
    (3.0, (47, 62, 66, 69, 74)),
    (4.35, (43, 59, 62, 66, 71)),
    (5.7, (50, 62, 66, 69, 78)),
    (6.75, (45, 61, 64, 69, 76)),
)
CH += ((8.0, (43, 59, 62, 67, 74, 79)), (9.1, (45, 61, 64, 69, 73, 81)))
for k, (t, ch) in enumerate(CH):
    d = (CH[k + 1][0] if k + 1 < len(CH) else N.HUSH + 0.2) - t
    put(mus, t - 0.08, voices(ch, d + 0.45, 0.3, 0.45, 1500 + 330 * k), 0, 0.30 + 0.06 * k)
    put(mus, t, harp(ch[0] - 0, 2.4), 0, 0.42)
    put(mus, t, tone(hz(ch[0] - 12), 1.3, ((1, 1), (2, 0.4)), d=0.5), 0, 0.3)
    n = int(d / (Q / 2 * 1.5))
    up = [*ch[1:], *(m + 12 for m in ch[1:])]
    for i in range(n):
        j = i % (2 * len(up) - 2)
        m = up[j if j < len(up) else 2 * len(up) - 2 - j]
        put(mus, t + i * d / n, harp(m, 1.5), 0.6 * np.sin(i * 0.5), 0.15 + 0.012 * k)
put(fx, 2.4, water(3.6, 160, 1500, 2.0, 0.9), 0.2, 0.18)
# every dolphin: a whistle that draws its arc, and a splash when it goes in
for i, (t, x, _y, d) in enumerate(N.JUMPS):
    f = (1180, 1320, 1180, 1480, 1760)[i]
    put(fx, t, glide(((0, f * 0.6), (0.45, f), (1, f * 0.7)), N.DFLY, 0.012), 0.5 * x, 0.085)
    put(fx, t - 0.02, water(0.7, 900, 7500, 0.02, 0.16), 0.5 * x, 0.18)
    put(fx, t + N.DFLY, water(0.9, 600, 6500, 0.02, 0.22), 0.5 * (x + d), 0.26)
    for j, m in enumerate((74, 78, 81, 86, 90)):
        put(mus, t + j * 0.07, glass(m), 0.5 * x, 0.09)
    rain(t + N.DFLY, t + N.DFLY + 0.6, 7, 0.05)
# the hush: something very big goes by; it calls from below
put(mus, N.HUSH + 0.1, tone(hz(26), 2.6, ((1, 1), (2, 0.5), (3, 0.2)), a=0.6, d=2.4), 0, 0.16)
put(
    fx,
    N.HUSH + 0.35,
    glide(((0, 150), (0.35, 235), (0.6, 205), (1, 330)), 1.75, 0.02, ((1, 1), (2, 0.6), (3, 0.35), (4, 0.15))),
    0.3,
    0.17,
)
for t in (N.HUSH + 0.3, N.HUSH + 0.95, N.HUSH + 1.5, N.HUSH + 1.9):  # a heart under the water
    put(fx, t, tone(46, 0.4, ((1, 1), (2, 0.25)), d=0.12), 0, 0.26)
put(fx, N.BREACH - 0.9, bp(noise(0.9), 200, 5000) * (clock(0.9) / 0.9) ** 3, 0, 0.26)
# the whale: everything at once, the ball flies up a harp run, and the arc hangs over a long chord
b = N.BREACH
put(fx, b, tone(41, 2.2, ((1, 1), (2, 0.55), (3, 0.2)), a=0.003, d=0.6), 0, 0.95)
put(fx, b, water(1.9, 250, 8500, 0.03, 0.5), -0.3, 0.46)
put(mus, b, voices((38, 50, 57, 62, 66, 69, 74), N.FLY + 0.35, 0.05, 0.35, 4200), 0, 0.95)
put(mus, b, voices((62, 66, 69, 74, 78), N.FLY + 0.3, 0.12, 0.3, 3600, 0.8), 0, 0.85)
for i in range(18):
    put(mus, N.TOSS + i * 0.05, harp((62, 66, 69, 74, 76)[i % 5] + 12 * (i // 5) - 12, 1.2), -0.5 + 0.03 * i, 0.17)
for i, m in enumerate((78, 81, 86, 85, 81, 78, 76)):
    put(mus, b + 0.95 + i * 0.16, glass(m + 12), 0.1 * i - 0.3, 0.10)
put(fx, b + 0.35, glide(((0, 260), (0.5, 520), (1, 300)), 1.5, 0.02, ((1, 1), (2, 0.5), (3, 0.3))), 0, 0.09)
# the splash: the lowest note, a wall of water, and beads that come down like glass
s = N.SPLASH
put(fx, s, tone(36.7, 2.6, ((1, 1), (2, 0.6), (3, 0.25)), a=0.002, d=0.7), 0, 1.15)
put(fx, s, water(2.8, 180, 11000, 0.02, 0.62), 0.3, 0.62)
put(mus, s, voices((43, 55, 59, 62, 66, 71, 74), 1.5, 0.03, 0.7, 4400), 0, 0.85)
rain(s + 0.15, s + 2.4, 70, 0.085)
# gold comes back: home, slower and slower, and a breath before it starts again
t = s + 0.8
put(mus, t + 0.35, voices((38, 50, 57, 62, 66), N.END - t - 0.4, 0.9, 1.4, 1700), 0, 0.5)
put(mus, t + 0.5, voices((62, 66, 69), N.END - t - 0.6, 1.0, 1.4, 2600, 0.7), 0, 0.22)
g = 0.2
for i, m in enumerate((62, 66, 69, 74, 78, 81, 78, 74, 69, 66, 69, 74, 78)):
    put(mus, t, harp(m, 2.6), 0.5 - 0.08 * i, 0.27 - 0.009 * i)
    t += g
    g *= 1.075
put(mus, N.END - 0.75, glass(86, 0.7), -0.3, 0.07)


def hall(x, d=2.8, wet=0.4):
    n = int(d * SR)
    ir = np.random.default_rng(3).standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / (d / 5))[:, None]
    m = len(x) + n
    w = np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(ir, m, axis=0), m, axis=0)[: len(x)]
    w = np.stack([bp(w[:, c], 220, 6500) for c in (0, 1)], 1)
    return x + w * (wet * np.sqrt((x**2).mean()) / max(1e-9, np.sqrt((w**2).mean())) * 1.5)


x = hall(mus.copy()) + 0.9 * hall(fx.copy(), 2.0, 0.26)
x = x[: int(N.FRAMES / N.FPS * SR)]
k = int(0.35 * SR)
x[-k:] *= np.linspace(1, 0, k)[:, None]
x /= np.abs(x).max() / 0.9
sf.write(OUT / "mix_raw.wav", x, SR)
AF = "alimiter=limit=0.7:attack=3:release=80:level=0,loudnorm=I=-14:TP=-1.2:LRA=11"
cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(OUT / "mix_raw.wav"), "-af", AF, "-ar", "48000", str(OUT / "mix.wav")]
subprocess.run(cmd, check=True)
print("total", N.FRAMES / N.FPS)
