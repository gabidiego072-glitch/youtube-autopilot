"""Sound for films that are loops (numpy, soundfile, ffmpeg): time is a circle, so what rings at the end is heard at
the start. Everything is made here, nothing is sampled."""

from __future__ import annotations

import math
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 48000


def clock(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def band(x, lo, hi):
    """Soft band-pass."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1e-6)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def unit(x):
    return x / np.abs(x).max()


class Ring:
    def __init__(self, seconds, buses, seed=5):
        self.n = round(seconds * SR)
        self.rng = np.random.default_rng(seed)
        self.bus = {k: np.zeros((self.n, 2)) for k in buses}

    def put(self, bus, at, s, g=1.0, pan=0.0):
        """Adds a sound at a second of the circle."""
        i = np.arange(len(s)) + round(at * SR)
        pan = max(-0.85, min(0.85, pan))
        np.add.at(self.bus[bus][:, 0], i % self.n, s * g * math.sqrt(1 - pan))
        np.add.at(self.bus[bus][:, 1], i % self.n, s * g * math.sqrt(1 + pan))

    def noise(self, d):
        return self.rng.standard_normal(int(d * SR))

    # ------------------------------------------------------------ instruments
    def tock(self, size=1.0):
        """A light tap."""
        t = clock(0.05)
        f = 2400 / size * self.rng.uniform(0.85, 1.2)
        return (np.sin(2 * math.pi * f * t) * np.exp(-t / 0.004) + 0.5 * self.noise(0.05) * np.exp(-t / 0.0015)) * np.minimum(1, t / 0.0003)

    def bar(self, m, d=1.6, bright=1.0):
        """Something between a kalimba and a marimba."""
        t, f = clock(d), hz(m)
        dec = 0.55 * (440 / f) ** 0.45
        s = np.sin(2 * math.pi * f * t) * np.exp(-t / dec)
        s += 0.30 * bright * np.sin(2 * math.pi * 2 * f * t) * np.exp(-t / (dec * 0.5))
        s += 0.16 * bright * np.sin(2 * math.pi * 3.93 * f * t) * np.exp(-t / (dec * 0.16))
        s += 0.05 * bright * np.sin(2 * math.pi * 9.2 * f * t) * np.exp(-t / 0.012) * (9.2 * f < 18000)
        return s * np.minimum(1, t / 0.0012)

    def bell(self, m, d=3.0):
        t, f = clock(d), hz(m)
        s = sum(a * np.sin(2 * math.pi * f * r * t) * np.exp(-t / (1.1 * q)) for r, a, q in ((1, 1, 1), (2.0, 0.35, 0.7), (3.01, 0.22, 0.4), (5.43, 0.10, 0.18)) if f * r < 16000)
        return s * np.minimum(1, t / 0.002) * np.minimum(1, (d - t) / 0.3)

    def strings(self, ms, d, a=0.35, r=0.9, bright=1800.0):
        t = clock(d + r)
        s = np.zeros(len(t))
        for m in ms:
            for c in (-0.09, -0.03, 0.04, 0.10):
                f = hz(m + c)
                ph = 2 * math.pi * f * t + 0.22 * np.sin(2 * math.pi * (4.6 + 9 * c) * t + m) + self.rng.uniform(0, 6)
                s += sum(np.sin(k * ph) / k**1.25 for k in range(1, 10) if k * f < bright * 1.8)
        s = band(s, 90, bright)
        return s / (4 * len(ms)) * np.minimum(1, t / a) ** 1.4 * np.clip((d + r - t) / r, 0, 1) ** 1.4

    def thud(self, f0, f1, dec, hit=0.5, drive=2.2):
        """A soft drum. It has harmonics, so that a phone plays it too."""
        t = clock(0.5)
        f = f1 + (f0 - f1) * np.exp(-t / 0.028)
        s = np.tanh(drive * np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / dec))
        return (s + hit * unit(band(self.noise(0.5), 90, 420) * np.exp(-t / 0.020))) * np.minimum(1, t / 0.003)

    # ------------------------------------------------------------ rooms and mix
    def room(self, x, d, lo, hi, seed):
        g = np.random.default_rng(seed)
        n = int(d * SR)
        ir = g.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / (d / 6.0))[:, None]
        ir[: int(0.006 * SR)] = 0
        ir = np.stack([band(ir[:, c], lo, hi) for c in (0, 1)], 1)
        ir /= np.sqrt((ir**2).sum(0))
        return np.fft.irfft(np.fft.rfft(x, self.n, axis=0) * np.fft.rfft(ir, self.n, axis=0), self.n, axis=0)

    def mix(self, gain, wet, soft=(), out=None):
        """The buses with their rooms: wet[k] = (seconds, low, high, amount). `soft`: buses whose tips are rounded."""
        tot = np.zeros((self.n, 2))
        for j, (k, b) in enumerate(self.bus.items()):
            d, lo, hi, w = wet[k]
            b = gain[k] * (b + w * self.room(b, d, lo, hi, 20 + j))
            if k in soft:
                b = np.tanh(b / 1.8) * 1.8
            self.bus[k] = b
            tot += b
            print(f"{k:6s} rms {20 * math.log10(np.sqrt((b**2).mean()) + 1e-9):6.1f} peak {20 * math.log10(np.abs(b).max() + 1e-9):6.1f}")
        return tot

    def master(self, x, out: Path, start=0.0, goal=-14.0, peak=-1.7):
        """Loudness and peaks, worked out on three turns so that the seam is like any other moment. Writes out/mix.wav,
        from second `start` of the circle."""
        out.mkdir(parents=True, exist_ok=True)
        three = np.concatenate([x, x, x])
        g = 0.5 / np.abs(three).max()
        raw, res = out / "_raw.wav", out / "_lim.wav"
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
        y = np.roll(y[self.n : 2 * self.n], -round(start * SR), axis=0)
        sf.write(out / "mix.wav", y, SR)
        print("seconds", len(y) / SR, "seam", np.abs(y[0] - y[-1]).max())
        return y
