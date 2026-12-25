"""Instruments, noises and the final mix shared by the films with a story. In a film's audio.py:

    from film3d.lib.score import *          # M(at, sound, gain, pan) = music, F(...) = effects
    T, TOTAL = begin(H, PAD, seed=11)       # shot starts, from vo/len.json and the same PAD as shots.py
    ...
    mixdown(H, OUT, T)                      # ducked under the voice, -14 LUFS -> OUT/mix.wav
"""

import json
import pathlib
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "cartoon2d/lib"))
import sound as S
from sound import SR, bp, celesta, env, hz, marimba, noise, pizz, tone

mus = fx = put = rng = TOTAL = None


def begin(H, PAD, seed=11, fps=24):
    global mus, fx, put, rng, TOTAL
    LEN = json.loads((pathlib.Path(H) / "vo/len.json").read_text())
    T, t = [], 0.0
    for n, p in zip(LEN, PAD, strict=True):
        T.append(t)
        t += round((n + p) * fps) / fps
    S.start(t, seed)
    mus, fx, put, rng, TOTAL = S.mus, S.fx, S.put, S.rng, t
    return T, t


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


def guitar(m, d=0.5, g=1.0):
    """A plucked nylon string."""
    n = int(d * SR)
    p = max(2, int(SR / hz(m)))
    y = np.zeros(n + p + 2)
    y[1 : p + 1] = bp(np.concatenate([S.rng.standard_normal(p), np.zeros(p)]), 60, 5200)[:p]
    for k in range(p + 1, n + p):  # Karplus-Strong, one period at a time
        if (k - 1) % p == 0:
            e = min(k + p - 1, n + p)
            y[k:e] = 0.4975 * (y[k - p : e - p] + y[k - p - 1 : e - p - 1])
    y = y[1 : n + 1]
    return y / (np.abs(y).max() + 1e-9) * 0.8 * np.minimum(1, (d - np.arange(n) / SR) / 0.03) * g


def upright(m, d=0.35):
    """A double bass, plucked."""
    return tone(hz(m), d, ((1, 1), (2, 0.6), (3, 0.28), (4, 0.12)), a=0.004, d=0.13)


def hat(d=0.05):
    return bp(noise(d), 6000, 14000) * env(int(d * SR), 0.0005, 0.012)


def brass(m, d=0.2, g=1.0):
    """A muted trumpet: wah."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    p = 2 * np.pi * hz(m) * tt + 0.12 * np.sin(2 * np.pi * 5.5 * tt)
    s = sum(np.sin(k * p) / k**0.7 for k in range(1, 12) if k * hz(m) < 7000)
    return bp(s, 500, 3400) * np.minimum(1, tt / 0.02) * np.minimum(1, (d - tt) / 0.04) * 0.30 * g


def whistle(at, ms, dt=0.16, g=0.16, pan=0.0):
    """Somebody whistles a tune, hands in the pockets."""
    x = at
    for m in ms:
        if m:
            n = int(dt * 1.05 * SR)
            tt = np.arange(n) / SR
            f = hz(m) * (1 - 0.06 * np.exp(-tt / 0.02)) * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt))
            F(x, (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.10 * bp(noise(dt * 1.05)[:n], 1500, 6000)) * np.abs(np.sin(np.pi * tt / tt[-1])) ** 0.5, g, pan)
        x += dt


def flap(at, d=0.5, rate=13, g=0.25, pan=0.0):
    """Wings."""
    for i in range(int(d * rate)):
        n = int(0.06 * SR)
        F(at + i / rate, bp(noise(0.06), 180, 1800) * np.sin(np.linspace(0, np.pi, n)) ** 2, g * (1 if i % 2 else 0.75), pan)


def rooc(at, g=0.3, d=0.42, m=57):
    """What a pigeon says."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    f = hz(m) * (1 + 0.28 * np.sin(np.pi * tt / d) ** 2)
    p = 2 * np.pi * np.cumsum(f) / SR
    F(at, (np.sin(p) + 0.3 * np.sin(2 * p)) * (0.55 + 0.45 * np.sin(2 * np.pi * 26 * tt)) * np.sin(np.pi * tt / d) ** 0.7, g)


def rattle(at, n=5, dt=0.05, f=2300, g=0.12):
    """Keys, coins, bars."""
    for _i in range(n):
        F(at + _i * dt, tone(f * (0.8 + 0.5 * rng.random()), 0.16, ((1, 1), (2.7, 0.6), (5.1, 0.3)), a=0.0005, d=0.03), g * (0.6 + 0.4 * rng.random()), rng.random() - 0.5)


def rubble(at, d=0.7, g=0.4, n=18):
    """Stones that fall."""
    for _i in range(n):
        q = d * rng.random() ** 1.5
        F(at + q, bp(noise(0.09), 150, 1800 + 2500 * rng.random()) * env(int(0.09 * SR), 0.001, 0.018) + 0.5 * tone(120 + 160 * rng.random(), 0.09, d=0.02), g * (0.4 + 0.6 * rng.random()), 1.2 * (rng.random() - 0.5))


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


def smooth(n):
    """The next length made only of 2, 3 and 5: transforms of any other length can be many times slower."""
    while True:
        k = n
        for p in (2, 3, 5):
            while k % p == 0:
                k //= p
        if k == 1:
            return n
        n += 1


def reverb(x, d=1.5, wet=0.22):
    n = int(d * SR)
    ir = np.random.default_rng(3).standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / (d / 5))[:, None]
    L = smooth(len(x) + n)
    W = np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[: len(x)]
    W = np.stack([bp(W[:, c], 250, 6500) for c in (0, 1)], 1)
    return x + W * (wet * np.sqrt((x**2).mean()) / max(1e-9, np.sqrt((W**2).mean())) * 1.6)


def mixdown(H, OUT, T, at=lambda i: 0.2 if i == 0 else 0.1, music=0.62, noises=0.55):
    """The voice in front, the rest under it."""
    H, OUT = pathlib.Path(H), pathlib.Path(OUT)
    vo = np.zeros(len(mus))
    AT = [a + at(i) for i, a in enumerate(T)]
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
    c = np.cumsum(np.concatenate([[0], np.pad(duck, (2000, 1999))]))  # a running mean of 4000 samples
    duck = (c[4000:] - c[:-4000]) / 4000
    m, f = reverb(mus.copy()), reverb(fx.copy(), 0.9, 0.12)
    rms = lambda x: np.sqrt((x[np.abs(x) > 1e-4] ** 2).mean())
    m *= music * rms(vo) / rms(m)
    f *= noises * rms(vo) / rms(f)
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
