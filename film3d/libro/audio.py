"""Music for the book that builds worlds: a music box, strings and a choir that turn the pages with it.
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

from film3d.libro import folio as N  # noqa: E402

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


def rustle(d, lo, hi, peak=0.6, grain=60):
    """Card moving: noise with many small creases in it."""
    t = clock(d)
    e = np.interp(t / d, (0, peak, 1), (0, 1, 0)) ** 1.6
    g = np.interp(t, np.linspace(0, d, int(d * grain) + 2), rng.uniform(0.25, 1.0, int(d * grain) + 2))
    return bp(noise(d)[: len(t)], lo, hi) * e * g


def snap(hi=5200, d=0.09):
    return bp(noise(d), 900, hi) * env(int(d * SR), 0.0008, 0.016)


def thump(f, d=0.5):
    t = clock(d)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * np.exp(-t * 38))) / SR) * np.exp(-t * 9)


def box(m, d=1.8):
    return tone(hz(m), d, ((1, 1), (2, 0.18), (3.01, 0.22), (6.2, 0.07)), a=0.001, d=0.55)


BEAT = 0.35
# every world has its own chord and its own run of the same tune
WORLDS = (
    (N.OPEN, (50, 57, 62, 66, 69), (74, 78, 81, 86, 85, 81, 78, 81, 83), (0.55, 0.18)),
    (N.TURN1, (43, 55, 59, 62, 69), (71, 74, 79, 83, 81, 79, 74, 79, 78), (0.8, 0.0)),
    (N.TURN2, (47, 54, 59, 62, 66), (66, 71, 74, 78, 76, 74, 71), (0.7, 0.3)),
)
for i, ((a, b), ch, tune, (v, w)) in enumerate(WORLDS):
    put(fx, a - 0.05, rustle(b - a + 0.25, 350, 6500, 0.72), 0.3, 0.75)
    put(fx, a, glide(((0, 170), (0.8, 420), (1, 380)), b - a + 0.1, 0.0, ((1, 1), (2, 0.2))), 0, 0.05)
    for q in range(16):  # the layers stand up one after another
        k = a + (b - a) * (0.42 + 0.60 * (q / 15) ** 0.8)
        put(fx, k, snap(4000 + 220 * q), 0.7 - q * 0.09, 0.22 + 0.012 * q)
        put(mus, k, harp(ch[q % 5] + 12 * (1 + q // 5), 1.2), 0.6 - 0.08 * q, 0.13)
    put(fx, b - 0.03, thump(82 - 8 * i), 0, 0.65)
    put(fx, b - 0.02, snap(3000, 0.14), 0, 0.5)
    put(mus, b - 0.05, voices(ch, 3.2, 0.08, 0.9, 2100 + 500 * i), 0, 0.50 + 0.08 * i)
    put(mus, b - 0.05, tone(hz(ch[0] - 12), 2.4, ((1, 1), (2, 0.4)), a=0.004, d=0.9), 0, 0.42)
    for q, m in enumerate(tune):
        if b + BEAT * q < 10.7:
            put(mus, b + BEAT * q, box(m), -0.35 + 0.09 * q, 0.34)
            put(mus, b + BEAT * (q + 0.5), harp(ch[1 + q % 4], 1.3), 0.35, 0.15)
for q, m in enumerate((74, 81, 86)):
    put(mus, 0.01 + 0.09 * q, box(m), 0.2 * q - 0.2, 0.30)
# birds, waves, windows
for q in range(7):
    k = 1.75 + 0.36 * q
    put(fx, k, glide(((0, 2300 + 180 * (q % 3)), (0.4, 3300), (1, 2500)), 0.13), -0.5 + 0.17 * q, 0.028)
for q in range(3):
    put(fx, 5.2 + 1.1 * q, rustle(1.5, 180, 2600, 0.45, 20), -0.4 + 0.4 * q, 0.16)
for q, k in enumerate((5.9, 6.7, 7.4)):
    put(mus, k, glide(((0, 520), (0.5, 980), (1, 640)), 0.5, 0.0), -0.4 + 0.4 * q, 0.07)
for q in range(5):
    put(mus, N.LIGHTS + 0.13 * q, glass((78, 81, 85, 88, 90)[q]), -0.4 + 0.2 * q, 0.17)
# the breath of the page, and the dragon
b = N.BIRTH
put(fx, b - 0.75, rustle(0.85, 120, 2400, 0.95, 40), 0, 0.55)
put(mus, b - 0.75, voices((47, 54, 59, 66), 0.85, 0.75, 0.05, 1600), 0, 0.5)
put(fx, b, thump(52, 0.9), 0, 1.0)
put(fx, b, rustle(1.7, 250, 7000, 0.12, 70), 0, 0.55)
HITS = [(b, (38, 50, 57, 62, 66, 69), 1.5), (b + 1.4, (43, 55, 59, 62, 67, 71), 1.5), (b + 2.8, (45, 57, 61, 64, 69, 73), 1.5)]
for t, ch, d in HITS:
    put(mus, t, voices(ch, d + 0.4, 0.05, 0.4, 3800), 0, 0.85)
    put(mus, t, voices([m + 12 for m in ch[2:]], d + 0.3, 0.12, 0.4, 3400, 0.8), 0, 0.62)
    put(mus, t, tone(hz(ch[0]), d, ((1, 1), (2, 0.6), (3, 0.25)), a=0.003, d=0.8), 0, 0.6)
drum = b
while drum < 15.1:
    q = round((drum - b) / BEAT)
    put(fx, drum, thump(66 if q % 4 == 0 else 98, 0.35), 0.15 * (-1) ** q, 0.55 if q % 4 == 0 else 0.24)
    ch = HITS[min(2, q // 4)][1]
    for h in range(2):
        put(mus, drum + h * BEAT / 2, harp(ch[1 + (q * 2 + h) % 5] + 12, 0.9), -0.4 + 0.1 * (q % 8), 0.17)
    drum += BEAT
for q, m in enumerate((74, 78, 81, 86, 83, 86, 91, 90, 88, 85, 88, 93)):
    put(mus, b + 0.02 + q * BEAT, box(m, 1.5), 0.3 * np.sin(q), 0.34)
    put(mus, b + 0.02 + q * BEAT, glass(m, 0.9), 0, 0.10)
for q in range(9):  # the folds of its body as it goes by
    put(fx, b + 0.4 + q * 0.5, rustle(0.55, 700, 7500, 0.5, 45), 0.7 * np.sin(2.1 * q), 0.26)
# it stops and looks at us: silence, then a friendly roar of cards
put(mus, 15.15, voices((50, 57, 62, 64, 69), 1.4, 0.25, 0.5, 1500), 0, 0.30)
put(mus, 15.2, box(86), 0.1, 0.22)
r = 15.6
t = clock(0.95)
f0 = np.interp(t, (0, 0.18, 0.6, 0.95), (150, 235, 200, 120)) * (1 + 0.03 * np.sin(2 * np.pi * 27 * t))
ph = 2 * np.pi * np.cumsum(f0) / SR
roar = sum(np.sin(k * ph) / k**0.7 for k in range(1, 16))
roar = bp(roar, 220, 900) + 0.7 * bp(roar, 1100, 2300) + 1.2 * bp(noise(0.95)[: len(t)], 500, 3000) * (0.6 + 0.4 * np.sin(2 * np.pi * 34 * t))
put(fx, r, 0.62 * roar * np.minimum(1, t / 0.06) * np.minimum(1, (0.95 - t) / 0.45), 0, 0.85)
put(fx, r, thump(48, 0.8), 0, 0.6)
# and home it goes, spiralling down
put(mus, 16.65, voices((43, 55, 59, 62, 67), 1.3, 0.1, 0.4, 3000), 0, 0.62)
put(mus, 17.85, voices((45, 57, 61, 64, 69), 1.7, 0.15, 0.4, 3000), 0, 0.62)
put(mus, 16.65, voices((67, 71, 74), 2.9, 0.4, 0.6, 3000, 0.7), 0, 0.4)
for q, m in enumerate((93, 90, 86, 83, 81, 78, 74, 71, 69, 66, 62, 59, 57, 54, 50)):
    put(mus, 16.7 + 0.175 * q, harp(m, 1.4), 0.6 * np.cos(q), 0.24)
put(fx, 17.6, rustle(1.8, 250, 6500, 0.65, 70), 0, 0.5)
put(fx, N.DIVE - 0.05, snap(3500, 0.12), 0, 0.4)
# shut
a, s = N.SHUT[0], N.SLAM
put(fx, a, rustle(s - a + 0.05, 200, 5500, 0.93), 0.2, 0.85)
for q in range(14):
    put(fx, a + (s - a) * (0.45 + 0.54 * (q / 13) ** 0.6), snap(6000 - 250 * q), -0.7 + q * 0.1, 0.2)
put(mus, a + 0.2, voices((45, 57, 61, 67), s - a - 0.22, 0.9, 0.04, 2400), 0, 0.45)
put(fx, s, thump(46, 0.9), 0, 1.25)
put(fx, s, bp(noise(0.3), 120, 1800) * env(int(0.3 * SR), 0.001, 0.05), 0, 0.9)
for q, m in enumerate((62, 69, 74, 78, 81, 86)):
    put(mus, s + 0.04 + 0.07 * q, box(m, 1.6), -0.4 + 0.16 * q, 0.22)
for q in range(22):
    put(fx, s + 0.08 + rng.uniform(0, 0.75), glass(rng.integers(96, 108), 0.25), rng.uniform(-0.8, 0.8), 0.022)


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
