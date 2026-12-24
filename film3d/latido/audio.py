"""The sound of latido, on the same clock as the picture: every piece that lands snaps and plays a note, there is one
heartbeat for each chord, and the chords are the eight of Pachelbel's Canon (1680), so the last snap comes home to D.
The film is a loop, so the sound is a circle: what rings at the end is heard at the start.

python audio.py OUT -> OUT/mix.wav (one turn, from the beat of the first frame)"""

import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.latido import score as T  # noqa: E402

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
SR = 48000
LEN = round(T.CYCLE * T.BEAT * SR)
rng = np.random.default_rng(5)
BUS = {k: np.zeros((LEN, 2)) for k in ("snap", "note", "pad", "heart", "air")}


def put(bus, beat, s, g=1.0, pan=0.0):
    """Adds a sound at a beat of the circle."""
    i = np.arange(len(s)) + round(beat * T.BEAT * SR)
    pan = max(-0.85, min(0.85, pan))
    np.add.at(BUS[bus][:, 0], i % LEN, s * g * math.sqrt(0.5 * (1 - pan)) * 1.414)
    np.add.at(BUS[bus][:, 1], i % LEN, s * g * math.sqrt(0.5 * (1 + pan)) * 1.414)


def clock(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def band(x, lo, hi):
    """Soft band-pass."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    with np.errstate(divide="ignore"):
        g = 1 / (1 + (lo / np.maximum(f, 1e-6)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def noise(d):
    return rng.standard_normal(int(d * SR))


# ---------------------------------------------------------------- the snap of a piece


def snap(size=1.0, hard=1.0):
    """Two thick enamelled pieces that lock: a tick when they touch, a tock when it seats, and the board under them."""
    d = 0.22
    t = clock(d)
    k = 1 / size
    s = np.zeros(len(t))
    tick = band(noise(d), 2600 * k**0.5, 9000) * np.exp(-t / 0.0022)
    s += 0.80 * hard * tick / np.abs(tick).max()
    lag = 0.011 * size**0.5  # the seat comes a little after the touch
    u = np.clip(t - lag, 0, None)
    on = t >= lag
    for f, a, dec in ((760, 0.9, 0.018), (1240, 0.75, 0.014), (2050, 0.62, 0.010), (3350, 0.48, 0.007), (5200, 0.32, 0.005)):
        f = f * k * rng.uniform(0.975, 1.025)
        s += on * a * 0.62 * np.sin(2 * math.pi * f * u + rng.uniform(0, 0.6)) * np.exp(-u / (dec * size**0.5))
    seat = band(noise(d), 900 * k, 6500) * np.exp(-u / 0.0035) * on
    s += 0.95 * hard * seat / np.abs(seat).max()
    body = np.sin(2 * math.pi * 205 * k**0.6 * u * (1 + 0.25 * np.exp(-u / 0.012))) * np.exp(-u / (0.030 * size))
    return s + on * 0.50 * size**0.4 * body


def settle(size=1.0):
    """After the snap: it rocks twice, fainter, before it is still."""
    s = np.zeros(int(0.16 * SR))
    for lag, a in ((0.030, 0.30), (0.054, 0.13)):
        i, t = int(lag * size * rng.uniform(0.92, 1.08) * SR), clock(0.03)
        f = 1650 / size * rng.uniform(0.92, 1.1)
        k = np.sin(2 * math.pi * f * t) * np.exp(-t / 0.0055) + 0.6 * np.sin(2 * math.pi * 2.35 * f * t) * np.exp(-t / 0.003)
        s[i : i + len(t)] += a * k * np.minimum(1, t / 0.0004)
    return s


def slide(size=1.0):
    """The knobs going into the sockets, just before the snap."""
    d = 0.026 * size
    t = clock(d)
    s = band(noise(d + 0.02)[: len(t)], 1500, 6500) * (t / d) ** 1.7 * (0.65 + 0.35 * np.sin(2 * math.pi * 210 * t))
    return s / np.abs(s).max()


def tock(size=1.0):
    """A light tap: the pieces that only brush each other."""
    t = clock(0.05)
    f = 2400 / size * rng.uniform(0.85, 1.2)
    return (np.sin(2 * math.pi * f * t) * np.exp(-t / 0.004) + 0.5 * rng.standard_normal(len(t)) * np.exp(-t / 0.0015)) * np.minimum(1, t / 0.0003)


# ---------------------------------------------------------------- instruments


def bar(m, d=1.6, bright=1.0):
    """Something between a kalimba and a marimba."""
    t = clock(d)
    f = hz(m)
    dec = 0.55 * (440 / f) ** 0.45
    s = np.sin(2 * math.pi * f * t) * np.exp(-t / dec)
    s += 0.30 * bright * np.sin(2 * math.pi * 2 * f * t) * np.exp(-t / (dec * 0.5))
    s += 0.16 * bright * np.sin(2 * math.pi * 3.93 * f * t) * np.exp(-t / (dec * 0.16))
    s += 0.05 * bright * np.sin(2 * math.pi * 9.2 * f * t) * np.exp(-t / 0.012) * (9.2 * f < 18000)
    return s * np.minimum(1, t / 0.0012)


def bell(m, d=3.0):
    t = clock(d)
    f = hz(m)
    s = sum(a * np.sin(2 * math.pi * f * r * t) * np.exp(-t / (1.1 * q)) for r, a, q in ((1, 1, 1), (2.0, 0.35, 0.7), (3.01, 0.22, 0.4), (5.43, 0.10, 0.18)) if f * r < 16000)
    return s * np.minimum(1, t / 0.002) * np.minimum(1, (d - t) / 0.3)


def strings(ms, d, a=0.35, r=0.9, bright=1800.0):
    t = clock(d + r)
    s = np.zeros(len(t))
    for m in ms:
        for c in (-0.09, -0.03, 0.04, 0.10):
            f = hz(m + c)
            ph = 2 * math.pi * f * t + 0.22 * np.sin(2 * math.pi * (4.6 + 9 * c) * t + m) + rng.uniform(0, 6)
            s += sum(np.sin(k * ph) / k**1.25 for k in range(1, 10) if k * f < bright * 1.8)
    s = band(s, 90, bright)
    return s / (4 * len(ms)) * np.minimum(1, t / a) ** 1.4 * np.clip((d + r - t) / r, 0, 1) ** 1.4


def thud(f0, f1, dec, hit=0.5, drive=2.2):
    """A beat of the heart. It has harmonics, so that a phone plays it too."""
    t = clock(0.5)
    f = f1 + (f0 - f1) * np.exp(-t / 0.028)
    s = np.tanh(drive * np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / dec))
    k = band(noise(0.5), 90, 420) * np.exp(-t / 0.020)
    return (s + hit * k / np.abs(k).max()) * np.minimum(1, t / 0.003)


# ---------------------------------------------------------------- the chords: one every two beats
CHORDS = [
    (38, (57, 62, 66, 69)),  # D
    (45, (57, 61, 64, 69)),  # A
    (47, (54, 59, 62, 66)),  # Bm
    (42, (54, 57, 61, 66)),  # F#m
    (43, (55, 59, 62, 67)),  # G
    (38, (54, 57, 62, 66)),  # D
    (43, (55, 59, 62, 67)),  # G
    (45, (55, 57, 61, 64)),  # A7
]
TUNE = (90, 88, 86, 85, 83, 81, 83, 85)  # the tune everybody knows
for i, ((root, ch), m) in enumerate(zip(CHORDS, TUNE, strict=True)):
    b = 2 * i
    swell = (1.25, 1.0, 0.9, 0.9, 0.9, 0.95, 1.0, 0.8)[i]
    put("pad", b - 0.12, strings(ch, 2 * T.BEAT, 0.22 if i else 0.05, 0.8, 2300 if i == 0 else 1700), 0.42 * swell)
    put("pad", b - 0.06, strings((root, root + 12), 2 * T.BEAT, 0.12, 0.5, 700), 0.40 * swell)
    put("note", b, bell(m), 0.13 if i else 0.20, 0.12)
    strong = 1.0 if i == 0 else 0.42
    put("heart", b, thud(150, 58, 0.085), strong)
    put("heart", b + 0.42, thud(175, 72, 0.055, 0.35), 0.62 * strong)

# ---------------------------------------------------------------- the pieces that land
UP = {  # the notes of each quarter turn
    0: [(69, 73, 76, 81, 85, 88, 93, 97), (71, 74, 78, 83, 86, 90, 95, 98), (74, 78, 83, 86, 90, 95, 98, 102), (73, 78, 81, 85, 90, 93, 97, 102)],
    1: [(69, 73, 78, 81), (71, 74, 79, 83), (74, 79, 83, 86), (69, 74, 78, 81)],
    2: [(62, 69), (67, 71), (71, 74), (69, 76)],
}
SIZE, LOUD, SING = (0.80, 1.05, 1.42), (0.60, 0.82, 1.12), (0.085, 0.125, 0.20)
for i in np.argsort(T.LAND):
    lap, at = int(T.LAP[i]), float(T.LAND[i])
    q = int((at - T.LAPS[lap][0]) // 1)
    k = [round(w, 3) for w in T.LAPS[lap][2]].index(round(at - T.LAPS[lap][0] - q, 3))
    pan = float(T.C[i, 0] * T.scale(at) / T.N / 3.3) * 0.75
    acc = (1.18 if k == 0 else 1.0) * rng.uniform(0.92, 1.06)
    put("snap", at, snap(SIZE[lap] * rng.uniform(0.95, 1.05), 0.9), LOUD[lap] * acc, pan)
    if lap:
        z = SIZE[lap]
        put("snap", at - 0.026 * z / T.BEAT, slide(z), 0.13 * LOUD[lap] * acc, pan)
        put("snap", at, settle(z), 0.9 * LOUD[lap] * acc, pan)
    m = UP[lap][q][k]
    put("note", at, bar(m, 1.7), SING[lap] * acc, pan)
    if lap == 2:
        put("note", at, bar(m - 12, 1.6, 0.6), 0.15 * acc, pan)
    if lap:  # it comes through the air
        d = 0.20 if lap == 1 else 0.30
        t = clock(d)
        w = band(noise(d), 500, 3800) * (t / d) ** 2.2 * np.minimum(1, (d - t) / 0.012)
        put("air", at - d / T.BEAT, w / np.abs(w).max(), 0.05 if lap == 1 else 0.10, pan * 1.3)

# ---------------------------------------------------------------- the last one: a breath, a held moment, and home
t = clock(1.75 * T.BEAT)
d = t[-1]
rise = band(noise(d + 0.01)[: len(t)], 350, 5200) * (t / d) ** 2.6
rise = rise / np.abs(rise).max() + 0.35 * np.sin(2 * math.pi * np.cumsum(hz(69) * 2 ** (t / d * 7 / 12)) / SR) * (t / d) ** 2
put("air", 14.15, rise * np.minimum(1, (d - t) / 0.03), 0.17)
put("snap", -0.026 * 2 / T.BEAT, slide(2.0), 0.24)
put("snap", 0, settle(1.75), 1.8)
put("snap", 0, snap(1.75, 1.25), 2.3)
put("snap", 0.004, snap(0.9, 1.0), 1.0)
put("heart", 0, thud(210, 62, 0.13, 0.9, 2.8), 0.55)
for k, m in enumerate((62, 69, 74, 78, 81, 86)):
    put("note", 0.012 * k, bar(m, 2.4), 0.17 - 0.01 * k, -0.4 + 0.16 * k)
for k, m in enumerate((98, 102, 105, 110)):  # the light that runs through it
    put("note", 0.05 + 0.09 * k, bell(m, 1.2), 0.030, -0.5 + 0.33 * k)

# ---------------------------------------------------------------- it trembles, and bursts
t = clock(0.40 * T.BEAT)
sh = band(noise(t[-1] + 0.01)[: len(t)], 700, 7000) * (t / t[-1]) ** 2 * (0.55 + 0.45 * np.sign(np.sin(2 * math.pi * 31 * t)))
put("air", T.POP - 0.40, sh / np.abs(sh).max(), 0.20)
for _ in range(34):  # small cracks that come faster and faster
    x = rng.uniform(0, 1) ** 0.45
    put("snap", T.POP - 0.40 * (1 - x), tock(rng.uniform(0.6, 1.1)), 0.05 + 0.16 * x**2, rng.uniform(-0.5, 0.5))
t = clock(0.6)
crack = band(noise(0.6), 500, 9000) * (np.exp(-t / 0.018) + 0.30 * np.exp(-t / 0.11))
put("snap", T.POP, crack / np.abs(crack).max(), 0.75)
put("heart", T.POP, thud(240, 66, 0.11, 0.8, 2.6), 0.62)
for _ in range(70):
    x = rng.exponential(0.16)
    put("snap", T.POP + min(x, 0.8), tock(rng.uniform(0.45, 1.2)), 0.30 * math.exp(-x / 0.22), rng.uniform(-0.8, 0.8))
t = clock(1.0)
fan = band(noise(1.0), 260, 3600) * np.interp(t, (0, 0.05, 0.32, 1.0), (0, 1, 0.4, 0)) ** 1.5
put("air", T.POP, fan / np.abs(fan).max(), 0.26)
for k, m in enumerate((74, 78, 81, 86, 90, 93, 98, 102)):  # it opens
    put("note", T.POP + 0.115 * k, bar(m, 1.6), 0.085, 0.7 * math.sin(2.4 * k))
for i in np.argsort(T.R):  # they turn over, like a deck of cards
    f = T.POP + 0.05 + 0.075 * float(T.R[i]) + 0.35 + rng.uniform(-0.02, 0.02)
    put("snap", f, tock(1.25 - 0.09 * float(T.R[i])), 0.17, float(T.C[i, 0]) / 5)
t = clock(0.55)
rif = band(noise(0.55), 900, 5200) * np.sin(math.pi * t / 0.55) ** 1.6 * (0.6 + 0.4 * np.sin(2 * math.pi * 58 * t))
put("air", T.POP + 0.45, rif / np.abs(rif).max(), 0.11)

# ---------------------------------------------------------------- rooms, and the mix


def room(x, d, lo, hi, seed):
    """A hall on a circle: what rings after the end is heard at the start."""
    g = np.random.default_rng(seed)
    n = int(d * SR)
    ir = g.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / (d / 6.0))[:, None]
    ir[: int(0.006 * SR)] = 0
    ir = np.stack([band(ir[:, c], lo, hi) for c in (0, 1)], 1)
    ir /= np.sqrt((ir**2).sum(0))
    return np.fft.irfft(np.fft.rfft(x, LEN, axis=0) * np.fft.rfft(ir, LEN, axis=0), LEN, axis=0)


GAIN = {"snap": 1.0, "note": 0.9, "pad": 0.52, "heart": 0.85, "air": 1.0}
WET = {"snap": (0.7, 500, 7000, 0.22), "note": (2.4, 300, 7000, 0.55), "pad": (2.8, 200, 5000, 0.6), "heart": (0.8, 90, 900, 0.18), "air": (1.6, 400, 6000, 0.4)}
mix = np.zeros((LEN, 2))
for j, (k, b) in enumerate(BUS.items()):
    d, lo, hi, w = WET[k]
    b = GAIN[k] * (b + w * room(b, d, lo, hi, 20 + j))
    if k == "snap":  # round the tips, so that the limiter has little to do
        b = np.tanh(b / 1.8) * 1.8
    BUS[k] = b
    mix += b


def master(x, goal=-14.0, peak=-1.7):
    """Loudness and peaks, worked out on three turns so that the seam is like any other moment."""
    three = np.concatenate([x, x, x])
    g = 0.5 / np.abs(three).max()
    raw, res = OUT / "_raw.wav", OUT / "_lim.wav"
    for _ in range(5):
        sf.write(raw, three * g, SR, subtype="FLOAT")
        lim = f"aresample=192000,alimiter=limit={10 ** (peak / 20):.4f}:attack=2:release=60:level=0,aresample={SR}"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", lim, "-c:a", "pcm_f32le", str(res)], check=True)
        log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(res), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
        if abs(lufs - goal) < 0.1:
            break
        g *= 10 ** ((goal - lufs) / 20)
    y, _ = sf.read(res)
    raw.unlink()
    res.unlink()
    print("limited by", round(20 * math.log10(np.abs(three * g).max() / 10 ** (peak / 20)), 1), "dB, loudness", lufs, "true peak", re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1])
    return y[LEN : 2 * LEN]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    y = master(mix)
    y = np.roll(y, -round(T.START * T.BEAT * SR), axis=0)
    sf.write(OUT / "mix.wav", y, SR)
    for k, b in BUS.items():
        print(f"{k:6s} rms {20 * math.log10(np.sqrt((b**2).mean()) + 1e-9):6.1f} peak {20 * math.log10(np.abs(b).max() + 1e-9):6.1f}")
    print("seconds", len(y) / SR, "seam", np.abs(y[0] - y[-1]).max())
