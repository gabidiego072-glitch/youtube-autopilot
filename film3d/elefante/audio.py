"""The sound of the muddy elephant: the water (as loud as it hits), the mud that lets go, a tune that climbs with every
stripe, giggles, a trumpet, one long slurp and a very big raspberry. python film3d/elefante/audio.py OUTDIR"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.elefante import score as N  # noqa: E402
from film3d.lib.ring import SR, Ring, band, clock, hz, unit  # noqa: E402

R = Ring(N.LOOP, ("water", "mud", "notes", "band", "drum", "voice", "gag"), seed=21)
rng = R.rng
PI2 = 2 * math.pi
n = round(N.LOOP * SR)
tt = np.arange(n) / SR
HZ = 60


def curve(f):
    q = np.arange(round(N.LOOP * HZ) + 1) / HZ
    return np.interp(tt, q, [f(t) for t in q])


ss, keys, bump = N.ss, N.keys, N.bump

# ------------------------------------------------------------ the water
cache = Path(sys.argv[1]) / "wash.npy"
if cache.exists():
    Tc = np.load(cache)
else:
    # the clay of the film is made in Blender (render.py leaves its points there)
    q = np.load(Path(sys.argv[1]) / "skin.npz")
    Tc = N.wash(N.Skin(q["R"], q["N"]))["Tc"]
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.save(cache, Tc)
h, _ = np.histogram(Tc[Tc < N.LOOP], bins=round(N.LOOP * HZ), range=(0, N.LOOP))
rate = np.convolve(h, np.ones(5) / 5, "same")
rate = np.clip(rate / np.percentile(rate[rate > 0], 92), 0, 1.4)


def on_body(t):
    _, at, _, _, on = N.jet(t)
    x, z = at[0], at[2]
    return on * float(1 - ss(max(abs(x) / 1.05, abs(z - 1.35) / 1.25), 0.85, 1.25))


on = curve(lambda t: N.jet(t)[4])
k = np.ones(int(0.018 * SR))
on = np.convolve(np.concatenate([on, on, on]), k / k.sum(), "same")[n : 2 * n]
body = curve(on_body)
wob = 1 + 0.10 * np.sin(PI2 * 31 * tt) * np.sin(PI2 * 2 * tt) + 0.08 * np.interp(tt, np.arange(0, N.LOOP + 1, 0.05), rng.standard_normal(len(np.arange(0, N.LOOP + 1, 0.05))))
w = rng.standard_normal((n, 2))
air = np.stack([unit(band(w[:, c], 3200, 11000)) for c in (0, 1)], 1)
hit = np.stack([unit(band(w[:, 1 - c], 420, 2600)) for c in (0, 1)], 1)
tile = np.stack([unit(band(w[:, c], 1800, 6000)) for c in (0, 1)], 1)
R.bus["water"] += (air * (0.32 * on * wob)[:, None] + hit * (0.55 * on * body * wob)[:, None] + tile * (0.30 * on * (1 - body) * wob)[:, None]) * 0.62
t = clock(0.20)  # the trigger of the lance
R.put("water", N.ON - 0.05, unit(band(R.noise(0.20), 700, 5000)) * np.exp(-t / 0.03), 0.35, 0.5)
R.put("water", N.OFF - 0.10, unit(band(R.noise(0.20), 500, 3000)) * np.exp(-t / 0.05), 0.35, 0.5)


def plop(f, d=0.10, wet=0.6):
    """A drop: a little bubble that closes."""
    t = clock(d)
    p = PI2 * np.cumsum(f * (1 + 1.6 * (t / d) ** 1.5)) / SR
    return (np.sin(p) * np.exp(-t / (d * 0.28)) + wet * unit(band(R.noise(d), 300, 1900)) * np.exp(-t / 0.012)) * np.minimum(1, t / 0.002)


def splat(d=0.26, f=190.0):
    t = clock(d)
    s = np.sin(PI2 * np.cumsum(f * (0.45 + 0.8 * np.exp(-t / 0.03))) / SR) * np.exp(-t / 0.055)
    return (s + 0.9 * unit(band(R.noise(d), 180, 2300)) * np.exp(-t / 0.045)) * np.minimum(1, t / 0.0015)


q = 0.0
while q < N.LOOP:  # the mud lets go: more, the more there is
    e = rate[min(len(rate) - 1, int(q * HZ))]
    if rng.random() < 0.9 * min(1, e):
        x = N.jet(q)[1][0]
        if rng.random() < 0.75:
            R.put("mud", q, plop(rng.uniform(240, 900), rng.uniform(0.05, 0.12)), rng.uniform(0.10, 0.30), 0.6 * x)
        else:
            R.put("mud", q + rng.uniform(0.1, 0.4), splat(0.2, rng.uniform(120, 240)), rng.uniform(0.10, 0.24), 0.6 * x + rng.uniform(-0.3, 0.3))
    q += rng.uniform(0.012, 0.045)

# ------------------------------------------------------------ a tune of eight bars (one turn)
B = N.LOOP / 32  # a beat
T = lambda bar, beat=0.0: (bar * 4 + beat) * B  # noqa: E731


def pluck(m, d=0.55, br=1.0):
    """A small guitar with soft strings."""
    t = clock(d)
    f = hz(m)
    s = sum(np.sin(PI2 * f * j * (1 + 0.0004 * j * j) * t) * np.exp(-t * (3.6 + 2.6 * j)) * abs(math.sin(j * 0.62)) / j**0.95 for j in range(1, 11) if f * j < 9000)
    return (s + 0.10 * br * unit(band(R.noise(d), 900, 4000)) * np.exp(-t / 0.006)) * np.minimum(1, t / 0.0015) * np.minimum(1, (d - t) / 0.05)


def tuba(m, d):
    t = clock(d)
    f = hz(m) * (1 - 0.05 * np.exp(-t / 0.03))
    p = PI2 * np.cumsum(f) / SR
    a = np.minimum(1, t / 0.022) * np.minimum(1, (d - t) / 0.06) * (0.65 + 0.35 * np.exp(-t / 0.12))
    return np.tanh(1.7 * (np.sin(p) + 0.5 * np.sin(2 * p) + 0.32 * np.sin(3 * p) + 0.16 * np.sin(4 * p) + 0.08 * np.sin(5 * p)) * a)


C, F, G7, Am, Dm = (60, 64, 67, 72), (60, 65, 69, 72), (59, 62, 65, 67), (57, 60, 64, 69), (57, 62, 65, 69)
BARS = [(C, 36, 43), (F, 41, 36), (C, 36, 43), (G7, 43, 38), ((F, G7), 41, 43), (C, 36, 43), None, None]
for i, b in enumerate(BARS):
    if b is None:
        continue
    ch, b1, b2 = b
    big = 1.35 if i == 5 else 1.0
    R.put("band", T(i, 0), tuba(b1, B * 0.8), 0.34 * big, -0.1)
    R.put("band", T(i, 2), tuba(b2, B * 0.8), 0.30 * big, -0.1)
    for j in range(4):  # tum-cha
        c = ch if isinstance(ch[0], int) else ch[j // 2]
        for z, off in ((0, 0.5), (1, 0.75 if j % 2 else None)):
            if off is None:
                continue
            for q, m in enumerate(c):
                R.put("band", T(i, j + off) + 0.011 * (q if z == 0 else 3 - q), pluck(m, 0.42), (0.17 if z == 0 else 0.09) * big, 0.35)
    for j in range(8):  # an egg
        R.put("drum", T(i, j / 2), unit(band(R.noise(0.07), 5200, 12000)) * np.exp(-clock(0.07) / (0.018 if j % 2 else 0.010)), (0.10 if j % 2 else 0.055) * big, -0.4)
    for j in (0, 2):
        R.put("drum", T(i, j), R.thud(120, 62, 0.11, 0.4), 0.26 * big)
    for j in (1, 3):  # fingers
        for u in (0, 0.012, 0.021):
            R.put("drum", T(i, j) + u, unit(band(R.noise(0.09), 1100, 3600)) * np.exp(-clock(0.09) / 0.014), 0.10 * big, 0.2)

# each stripe of water plays a run of notes that climbs: the cleaner, the higher
SC = [60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88, 91]
STR = [(0.10, 0.86, 0), (1.18, 1.92, 1), (2.20, 2.98, 2), (3.22, 4.08, 3), (4.30, 4.98, 4), (5.12, 5.48, 5), (5.58, 5.96, 6), (6.06, 6.46, 7), (6.62, 7.22, 7), (7.40, 7.86, 8)]
for a, b, q in STR:
    i0, i1 = math.ceil(a / (B / 2) - 0.2), math.floor(b / (B / 2) + 0.35)
    for j, i in enumerate(range(i0, i1 + 1)):
        last = i == i1
        m = SC[min(len(SC) - 1, q + j)]
        R.put("notes", i * B / 2, R.bar(m + 12, 1.4 if last else 0.8, 0.9), 0.30 if last else 0.21, -0.3 + 0.25 * j)
        if last:
            R.put("notes", i * B / 2, R.bell(m + 24, 1.6), 0.07, 0.2)
# clean!
for j, m in enumerate((72, 76, 79, 84, 88, 91, 96)):
    R.put("notes", 9.25 - 0.045 * (6 - j), R.bell(m, 2.2), 0.13, -0.5 + 0.16 * j)
R.put("band", 9.25, R.strings((60, 64, 67, 72, 76), 1.7, a=0.05, bright=3200), 0.5)
for j, m in ((0, 76), (0.5, 79), (1, 84), (1.5, 79), (2, 81), (2.5, 79), (3, 76), (3.5, 72)):
    R.put("notes", T(5, j), R.bar(m + 12, 0.9), 0.27, 0.1 * (j - 2))
# an idea... on tiptoe
for j, m in enumerate((55, 56, 57, 58)):
    R.put("band", T(6, j * 0.5 - 0.5), pluck(m, 0.4), 0.42, -0.2 + 0.1 * j)
    R.put("band", T(6, j * 0.5 - 0.5), pluck(m - 12, 0.4), 0.42, -0.2)
R.put("notes", 10.62, R.bar(86, 1.0), 0.20, 0.3)
R.put("notes", 10.70, R.bar(91, 1.4), 0.22, 0.3)
# after the mess: ta-daa, one octave lower
R.put("band", 13.62, tuba(43, 0.22), 0.42, -0.1)
R.put("band", 13.62 + B / 2, tuba(43, 0.16), 0.30, -0.1)
R.put("band", T(8) - B, tuba(47, 0.30), 0.36, -0.1)
for q, m in enumerate(G7):
    R.put("band", 13.62 + 0.012 * q, pluck(m, 0.6), 0.20, 0.35)

# ------------------------------------------------------------ the elephant
FORM = {"i": (420, 2300, 3100), "a": (850, 1500, 2700), "u": (420, 900, 2400), "e": (600, 1900, 2800)}


def voice(f, d, v="a", breath=0.05, growl=0.0):
    """A small throat: f is a function of 0..1."""
    t = clock(d)
    u = t / d
    fr = f(u) if callable(f) else np.full(len(t), float(f))
    p = PI2 * np.cumsum(fr * (1 + 0.012 * np.sin(PI2 * 6 * t))) / SR
    s = sum(np.sin(j * p) / j**0.9 for j in range(1, 16)) * (1 + growl * np.sin(PI2 * 47 * t))
    s = s + breath * 10 * rng.standard_normal(len(t))
    F0 = np.fft.rfftfreq(len(s), 1 / SR)
    H = sum(g / (1 + ((F0 - c) / bw) ** 2) for c, bw, g in zip(FORM[v], (150, 220, 320), (1, 0.7, 0.35), strict=True))
    y = np.fft.irfft(np.fft.rfft(s) * H, len(s))
    return unit(y) * np.minimum(1, t / 0.012) * np.minimum(1, (d - t) / 0.03)


def toot(a, b, d, top=1.0):
    """A trumpet with a trunk: it slips up, it trembles, it is proud."""
    t = clock(d)
    u = t / d
    f = a + (b - a) * np.minimum(1, u / 0.22) ** 0.6 + 26 * top * np.sin(PI2 * 7.5 * t) * np.clip((u - 0.3) / 0.2, 0, 1) - 0.35 * b * np.clip((u - 0.86) / 0.14, 0, 1)
    p = PI2 * np.cumsum(f) / SR
    s = np.tanh(2.6 * sum(np.sin(j * p + 0.3 * j) / j**0.75 for j in range(1, 14)) * (1 + 0.35 * np.sin(PI2 * 63 * t)))
    s = band(s, 380, 3600) + 0.12 * band(rng.standard_normal(len(t)), 900, 5000)
    return unit(s) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.06)


R.put("voice", 1.20, voice(lambda u: 520 + 260 * np.sin(math.pi * u * 0.6), 0.26, "u"), 0.30)  # oh?
R.put("voice", 2.36, voice(lambda u: 560 + 120 * u, 0.12, "e"), 0.18)
for a, b, st, v in ((5.16, 6.50, 0.150, "i"), (6.72, 7.72, 0.180, "i")):  # it tickles
    q = a
    j = 0
    while q < b:
        f0 = 760 + 170 * math.sin(j * 1.15) + 90 * (j % 2)
        R.put("voice", q, voice(lambda u, f0=f0: f0 * (1.10 - 0.28 * u), 0.095, "i" if j % 3 else "e", 0.10), 0.27 if a < 6 else 0.20, 0.1)
        q += st * rng.uniform(0.92, 1.08) * (1.9 if j % 6 == 5 else 1)
        j += 1
R.put("voice", 9.22, toot(330, 620, 0.62), 0.50, 0.05)
R.put("voice", 9.90, toot(420, 700, 0.30, 0.6), 0.34, 0.05)
R.put("voice", 10.36, voice(lambda u: 480 + 330 * u, 0.22, "u"), 0.26)  # hmm?
R.put("voice", 13.70, voice(lambda u: 820 - 220 * u, 0.10, "i", 0.1), 0.26)
R.put("voice", 13.85, voice(lambda u: 900 - 240 * u, 0.10, "i", 0.1), 0.26)
R.put("voice", 14.00, voice(lambda u: 840 - 260 * u, 0.14, "i", 0.1), 0.24)

# ------------------------------------------------------------ the shake
for j in range(round((N.SHAKE[1] - N.SHAKE[0]) * 12.4)):
    at = N.SHAKE[0] + j / 12.4
    t = clock(0.11)
    g = 0.55 * (1 - 0.6 * j / 9)
    R.put("gag", at, unit(band(R.noise(0.11), 260, 1500)) * np.sin(math.pi * t / 0.11) ** 2, g, 0.7 * (-1) ** j)
    R.put("gag", at + 0.02, splat(0.14, 260), 0.20, -0.6 * (-1) ** j)
for _ in range(38):
    at = N.SHAKE[0] + 0.12 + 0.95 * rng.random()
    R.put("mud", at, plop(rng.uniform(500, 1500), 0.05), 0.12, rng.uniform(-0.8, 0.8))

# ------------------------------------------------------------ the slurp, the cheeks, the raspberry
d = N.SUCK[1] - N.SUCK[0] - 0.22
t = clock(d)
u = t / d
x = rng.standard_normal(len(t))
s = np.zeros(len(t))
for c in range(10):  # a straw in a milkshake: the pitch of the noise climbs
    f = 300 * 2 ** (2.1 * u + 0.30 * np.sin(PI2 * 3.4 * t))
    p = PI2 * np.cumsum(f * (1 + 0.02 * c)) / SR
    s += np.sin(p + 2.2 * np.interp(t, np.arange(0, d + 0.01, 0.0021), rng.standard_normal(len(np.arange(0, d + 0.01, 0.0021)))))
bub = 0.55 + 0.45 * np.sin(PI2 * np.cumsum(17 + 16 * u) / SR)
s = unit(s) * bub + 0.5 * unit(band(x, 500, 3800)) * bub
R.put("gag", N.SUCK[0] + 0.24, s * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.05) * (0.6 + 0.4 * u), 0.55, 0.05)
for j in range(3):
    R.put("gag", N.SUCK[0] + 0.32 + j * 0.29, plop(170 + 60 * j, 0.16, 0.3), 0.6)
t = clock(0.42)  # the cheeks fill: a balloon that complains
f = 300 + 420 * (t / 0.42) ** 1.5
R.put("gag", 11.98, unit(np.tanh(2 * np.sin(PI2 * np.cumsum(f) / SR + 1.5 * np.sin(PI2 * 38 * t)))) * np.sin(math.pi * t / 0.42) ** 0.5, 0.13)
d = N.SPRAY[1] - N.SPRAY[0]
t = clock(d)
u = t / d
f = (92 - 26 * u) * (1 + 0.14 * np.interp(t, np.arange(0, d + 0.05, 0.03), rng.standard_normal(len(np.arange(0, d + 0.05, 0.03)))))
p = (np.cumsum(f) / SR) % 1.0  # lips: a pulse, and what the pipe does with it
pul = np.exp(-p / 0.16) - 0.3
s = band(pul * (1 + 0.5 * rng.standard_normal(len(t))), 140, 2600)
s = unit(s) + 0.45 * unit(band(rng.standard_normal(len(t)), 600, 7000)) * (0.6 + 0.4 * np.exp(-p / 0.2))
R.put("gag", N.SPRAY[0], np.tanh(1.8 * s) * np.minimum(1, t / 0.008) * np.minimum(1, (d - t) / 0.16), 0.62)
R.put("gag", N.SPRAY[0], R.thud(190, 70, 0.16, 0.7), 0.7)
for _ in range(46):
    at = N.SPRAY[0] + 0.24 + 1.15 * rng.random() ** 0.8
    R.put("gag" if rng.random() < 0.4 else "mud", at, splat(rng.uniform(0.12, 0.3), rng.uniform(110, 300)), rng.uniform(0.16, 0.42), rng.uniform(-0.7, 0.7))
for at, f in ((13.72, 420), (13.98, 330), (14.22, 520), (14.47, 380), (14.66, 610)):  # drips
    R.put("mud", at, plop(f, 0.11, 0.3), 0.32, rng.uniform(-0.5, 0.5))
R.put("notes", 13.90, R.tock(1.3), 0.35, -0.1)
R.put("notes", 14.02, R.tock(1.0), 0.35, 0.1)

# ------------------------------------------------------------ mix: a tiled shower
GAIN = dict(water=1.05, mud=1.15, notes=0.62, band=0.50, drum=0.70, voice=0.85, gag=0.90)
WET = dict(water=(0.5, 400, 6000, 0.25), mud=(0.7, 300, 6000, 0.40), notes=(1.3, 300, 7000, 0.40), band=(0.7, 200, 5000, 0.22), drum=(0.6, 200, 6000, 0.22), voice=(0.9, 350, 6000, 0.38), gag=(0.8, 300, 5000, 0.30))
x = R.mix(GAIN, WET, soft=("mud", "gag", "drum"))
R.master(x, Path(sys.argv[1]), goal=-14.0)
