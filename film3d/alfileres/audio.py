"""The sound of the pin wall: thousands of brass pins sliding (as loud as they move), tiptoe music, a purr and one sneeze.
python film3d/alfileres/audio.py OUTDIR"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.alfileres import score as N  # noqa: E402
from film3d.lib.ring import SR, Ring, band, clock, unit  # noqa: E402

R = Ring(N.LOOP, ("pins", "ticks", "notes", "soft", "drum", "cat"), seed=9)
rng = R.rng
PI2 = 2 * math.pi

# ------------------------------------------------------------ how much the pins move, moment by moment
gx, gz = np.meshgrid(np.arange(-5.4, 5.5, 0.30), np.arange(-9.6, 9.7, 0.30))
HZ = 60
hs = np.stack([N.height(i / HZ, gx, gz) for i in range(round(N.LOOP * HZ))])
dh = np.roll(hs, -1, 0) - hs
act = np.abs(dh).mean((1, 2)) * HZ
side = (np.abs(dh) * gx).mean((1, 2)) * HZ / (act + 1e-6) / 5.4  # where in the wall
act = np.clip(act - np.percentile(act, 12), 0, None)
act /= np.percentile(act, 98)
n = round(N.LOOP * SR)
tt = np.arange(n) / SR
a = np.interp(tt, np.arange(len(act)) / HZ, np.convolve(act, np.ones(3) / 3, "same"))
x = rng.standard_normal(n)
g = rng.random(n)
grain = band(np.where(g > 0.9955, x * 7, 0) + 0.10 * x, 2600, 13000)  # many little clicks, not a hiss
R.put("pins", 0, unit(grain) * np.clip(a, 0, 1.6) ** 0.85, 0.42)
R.put("pins", 0, unit(band(x, 500, 2400)) * np.clip(a, 0, 1.6) ** 1.3, 0.13)
q = 0.0
while q < N.LOOP:  # and some of them ring
    k = float(np.interp(q, np.arange(len(act)) / HZ, act))
    if rng.random() < 0.85 * min(1, k):
        t = clock(0.16)
        f = rng.uniform(3300, 8200)
        R.put("ticks", q, (np.sin(PI2 * f * t) + 0.5 * np.sin(PI2 * 1.47 * f * t)) * np.exp(-t / 0.022), 0.045 * min(1.3, k + 0.2), float(np.interp(q, np.arange(len(side)) / HZ, side)))
    q += rng.uniform(0.006, 0.030)


def pizz(m, d=0.42):
    t = clock(d)
    f = 440 * 2 ** ((m - 69) / 12)
    return sum(np.sin(PI2 * f * k * t) * np.exp(-t * (5 + 3.2 * k)) / k**1.15 for k in range(1, 8)) * np.minimum(1, t / 0.002)


def reed(m, d):  # a clarinet that holds its breath
    t = clock(d)
    f = 440 * 2 ** ((m - 69) / 12) * (1 + 0.003 * np.sin(PI2 * 5 * t) * np.minimum(1, t / 0.2))
    p = PI2 * np.cumsum(f) / SR
    return (np.sin(p) + 0.42 * np.sin(3 * p) + 0.20 * np.sin(5 * p) + 0.08 * np.sin(2 * p)) * np.minimum(1, t / 0.025) * np.minimum(1, (d - t) / 0.04)


# ------------------------------------------------------------ tiptoe: the dot arrives, and three pokes
B = 0.25
for i, m in enumerate((50, 57, 53, 57, 49, 57)):
    R.put("notes", i * B, pizz(m), 0.26 if i % 2 == 0 else 0.15, -0.15)
for i, m in enumerate((74, 77, 81, 80, 77, 81)):
    R.put("notes", 0.02 + i * B, R.bar(m, 0.5, 0.6), 0.10, 0.3)
R.put("soft", N.RET, reed(62, 0.36), 0.05)
for i, (m, w) in enumerate(((62, 0.0), (65, 0.25), (69, 0.5), (68, 1.0), (65, 1.25))):
    R.put("soft", N.RET + 0.22 + w, reed(m, 0.22 if i != 2 else 0.45), 0.055, -0.2)
for i, m in enumerate((38, 45, 38, 45, 37, 45)):
    R.put("notes", N.RET + i * B, pizz(m + 12), 0.20, -0.1)
for (at, *_), ch in zip((*N.POKES, (N.SLAM,)), ((62, 65, 69), (63, 67, 70), (50, 57, 61, 64, 67)), strict=True):
    big = at == N.SLAM
    R.put("drum", at - 0.01, R.thud(150 if not big else 120, 58 if not big else 44, 0.16 if not big else 0.30, 0.5, 2.6), 0.62 if not big else 0.95)
    for i, m in enumerate(ch):
        R.put("notes", at + 0.006 * i, pizz(m, 0.6), 0.25, 0.4 * (i - 1))
    R.put("soft", at, R.strings(ch, 0.30, 0.01, 0.12, 2600), 0.16 if not big else 0.26)
for at in (1.50, 2.27, 3.02):  # the dot escapes: "fiu!"
    t = clock(0.16)
    R.put("notes", at, np.sin(PI2 * np.cumsum(1300 + 1500 * t / 0.16) / SR) * np.sin(math.pi * t / 0.16), 0.055, 0.2)
for i, m in enumerate((57, 58)):
    R.put("notes", 1.78 + 0.22 * i, pizz(m), 0.16)
    R.put("notes", 2.52 + 0.22 * i, pizz(m + 1), 0.18)

# ------------------------------------------------------------ round and round
RUN = (62, 65, 69, 74, 72, 69, 65, 64, 62, 65, 69, 74, 77, 76, 74, 72, 70, 74, 77, 82, 81, 77, 74, 73, 74, 77, 81, 86, 85, 81, 77, 76)
st = 2.0 / 32
for i, m in enumerate(RUN):
    at = 3.27 + i * st
    dx, dz, _ = N.dot(at)
    R.put("notes", at, R.bar(m + 5, 0.35, 0.8), 0.17, dx / 5)
    if i % 4 == 0:
        R.put("notes", at, pizz((50, 50, 46, 46, 43, 43, 45, 45)[i // 4]), 0.30, -0.1)
        R.put("drum", at, R.tock(1.4), 0.16)
    elif i % 4 == 2:
        R.put("notes", at, pizz((57, 62, 58, 62, 55, 58, 57, 61)[i // 4]), 0.18, 0.1)
R.put("notes", 5.30, pizz(50, 0.7), 0.34)
R.put("drum", 5.30, R.tock(1.0), 0.25)

# ------------------------------------------------------------ two ears, like fins
R.put("soft", 5.75, R.strings((38, 44, 50), 2.05, 0.9, 0.08, 900), 0.30)
for i, at in enumerate((5.85, 6.30, 6.70, 7.03, 7.30, 7.52, 7.69)):
    R.put("notes", at, pizz(38 + i, 0.5), 0.26 + 0.02 * i, 0.2 * (-1) ** i)
    R.put("notes", at + 0.09, pizz(44 + i, 0.4), 0.20 + 0.02 * i, 0.2 * (-1) ** i)
R.put("drum", N.FACE - 0.02, R.thud(135, 48, 0.26, 0.6, 2.6), 0.85)
R.put("soft", N.FACE, R.strings((50, 57, 62, 66, 69, 74), 2.35, 0.02, 0.9, 2300), 0.40)
for i, m in enumerate((74, 78, 81, 86, 90)):
    R.put("notes", N.FACE + 0.045 * i, R.bell(m, 2.0), 0.14, -0.4 + 0.2 * i)


def voice(d, f, form, breath=0.05):
    """A small cat's voice: pitch over time, and what its mouth does (two resonances)."""
    t = clock(d)
    ff = np.interp(t, np.linspace(0, d, len(f)), f) * (1 + 0.012 * np.sin(PI2 * 24 * t))
    p = PI2 * np.cumsum(ff) / SR
    s = sum(np.sin(k * p) / k**0.6 for k in range(1, 12))
    out = 0.35 * band(s, 200, 900)
    for lo, hi, w in form:
        out += w * band(s, lo, hi)
    return (out + breath * band(rng.standard_normal(len(t)), 1500, 8000)) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05)


def purr(d):
    t = clock(d)
    br = 0.72 + 0.28 * np.sin(PI2 * t / 1.25 - 1)
    p = np.clip(np.sin(PI2 * np.cumsum(25 + 2.5 * np.sin(PI2 * t / 1.25)) / SR), 0, 1) ** 3
    return band(rng.standard_normal(len(t)), 60, 480) * p * br * np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.2)


R.put("cat", N.FACE + 0.12, unit(voice(0.40, (560, 760, 820, 700), ((900, 1500, 1.0), (2200, 3400, 0.6)))), 0.17)  # mrrau?
R.put("cat", 8.35, unit(purr(1.95)), 0.42)
for i, (at, m) in enumerate(((8.10, 69), (8.35, 66), (8.60, 74), (8.85, 73), (9.10, 69))):  # its eyes follow the dot
    R.put("notes", at, R.bar(m + 12, 0.5, 0.6), 0.10, (-0.6, -0.4, 0.6, 0.4, 0.1)[i])
R.put("notes", N.NOSE, R.bell(98, 1.6), 0.18)
R.put("notes", N.NOSE + 0.02, pizz(62), 0.22)
t = clock(0.34)
R.put("notes", N.NOSE + 0.13, np.sin(PI2 * np.cumsum(420 * 2.6 ** (t / 0.34)) / SR) * np.sin(math.pi * t / 0.34) ** 0.8, 0.07)
for i, at in enumerate(N.AH):  # ah... ah...
    R.put("cat", at, unit(voice(0.27, (520 + 90 * i, 700 + 130 * i, 860 + 160 * i), ((900, 1700, 1.0), (2000, 3000, 0.4)), 0.25)), 0.20 + 0.05 * i)
    R.put("soft", at, R.strings((62 + i, 65 + i, 68 + i, 71 + i), 0.36, 0.12, 0.05, 2000 + 700 * i), 0.20 + 0.08 * i)

# ------------------------------------------------------------ ...choo!
a = N.CHOO - 0.045
t = clock(0.34)
s = band(rng.standard_normal(len(t)), 2200, 9000) * np.exp(-(((t - 0.035) / 0.030) ** 2)) + 0.8 * band(rng.standard_normal(len(t)), 900, 3600) * np.exp(-np.clip(t - 0.05, 0, None) / 0.06) * (t > 0.04)
R.put("cat", a, unit(s), 0.34)
R.put("cat", a + 0.045, unit(voice(0.24, (980, 700, 430), ((500, 900, 1.0), (1400, 2200, 0.5)), 0.4)), 0.26)
R.put("drum", N.CHOO, R.thud(165, 40, 0.55, 0.7, 3.0), 1.15)
for k, g0 in ((0.0, 0.42), (0.95, 0.20), (1.75, 0.10)):  # the wave goes out, and comes back from the frame
    t = clock(1.3)
    sw = np.zeros(len(t))
    x = rng.standard_normal(len(t))
    for q in range(8):
        c = 5200 * 0.12 ** (q / 7)
        sw += band(x, c * 0.7, c * 1.5) * np.exp(-((t / 1.3 * 7 - q) ** 2) / 1.6)
    R.put("soft", N.CHOO + k, unit(sw) * np.minimum(1, t / 0.02) * np.exp(-t / 0.5), g0, 0.3 * math.sin(3 * k))
R.put("soft", N.CHOO, R.strings((38, 50, 57, 62, 66, 69), 1.9, 0.01, 1.5, 2600), 0.34)
for i in range(16):
    m = (98, 93, 90, 86, 81, 78, 74, 69)[i % 8] - 12 * (i // 8) * 0
    R.put("notes", N.CHOO + 0.10 + 0.085 * i, R.bell(m, 1.5), 0.11 * 0.90**i, 0.7 * math.sin(1.9 * i))

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
x = R.mix(
    dict(pins=1.15, ticks=1.1, notes=0.85, soft=0.80, drum=0.70, cat=1.05),
    dict(pins=(0.5, 700, 11000, 0.10), ticks=(1.0, 900, 11000, 0.25), notes=(1.6, 300, 8000, 0.24), soft=(2.0, 200, 6000, 0.30), drum=(0.9, 50, 1500, 0.12), cat=(0.8, 300, 7000, 0.14)),
    soft=("drum",),
)
R.master(np.roll(x, -round(N.START * SR), axis=0 if x.shape[0] > 2 else 1), out)
