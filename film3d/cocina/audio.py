"""Score and sound effects of "the size of an apple", placed from the same numbers as the picture -> mix.wav"""

import json, pathlib, re, subprocess, sys
import numpy as np, soundfile as sf

H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else H)
sys.path.insert(0, str(R / "cartoon2d/lib"))
import sound as S
from sound import SR, bp, celesta, env, hz, marimba, noise, pizz, tone

LEN = json.loads((H / "vo/len.json").read_text())
src = (H / "shots.py").read_text()
PAD, SAY, TH9 = (json.loads(re.search(rf"\b{n} = [\[(](.+?)[\])]", src).group(1).join("[]")) for n in ("PAD", "SAY", "TH9"))
TIP = float(re.search(r"TIP = ([\d.]+)", src).group(1))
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


def pop(at, m=72, g=0.3):
    n = int(0.12 * SR)
    tt = np.arange(n) / SR
    F(at, np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + 1.6 * tt / 0.12)) / SR) * np.exp(-tt / 0.03), g)


def groove(a, b, up=0, g=1.0, st=0.1765, tune=None):
    """A bouncy kitchen tune: plucked bass, marimba, brushes (170 beats a minute)."""
    roots = (48, 55, 45, 52, 41, 48, 43, 50)
    tune = tune or (76, None, 79, 76, 74, None, 72, 74, 77, None, 81, 77, 79, None, 74, None)
    i, x = 0, a
    while x < b - 0.02:
        if i % 2 == 0:
            M(x, bass(roots[(i // 2) % 8] + up, 0.3), 0.46 * g)
        M(x, bp(noise(0.07), 5000, 12000) * env(int(0.07 * SR), 0.002, 0.02), (0.10 if i % 4 == 2 else 0.045) * g, 0.4)
        q = tune[i % 16]
        if q:
            M(x, marimba(q + up), 0.24 * g, 0.2)
            M(x, pizz(q - 12 + up), 0.18 * g, -0.25)
        i += 1
        x += st


def riser(a, d, g=0.2, lo=300, hi=1500):
    n = int(d * SR)
    f = lo * (hi / lo) ** (np.arange(n) / n)
    F(a, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.linspace(0.1, 1, n) ** 2 * np.minimum(1, (n - np.arange(n)) / 800), g)


def crunch(at, g=0.3, pan=0.0):
    F(at, bp(noise(0.10), 1200, 7000) * env(int(0.10 * SR), 0.001, 0.02) + tone(820 + 200 * rng.random(), 0.10, ((1, 1), (2.6, 0.5)), a=0.0005, d=0.02), g, pan)


def roll(a, d, v0, v1, g=0.35):
    """Something heavy and round on a wooden table."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    v = np.linspace(v0, v1, n)
    ph = np.cumsum(v) / SR
    x = bp(noise(d), 45, 420) * (0.55 + 0.45 * np.sin(2 * np.pi * ph) ** 2) + 0.3 * bp(noise(d), 500, 1600) * (np.sin(2 * np.pi * ph * 3) > 0.8)
    F(a, x * np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / 0.12) * np.sqrt(np.maximum(v, 0) / max(v0, v1)), g)


# --- 0: run!
groove(0, T[1] + 0.40, 0, 1.0, 0.150, (69, 69, 72, 69, 75, 74, 72, 69, 68, 68, 71, 68, 74, 72, 71, 68))
M(0, horn((57, 63, 69), 0.35), 0.8)
roll(0, T[1] + 0.45, 1.9, 1.9, 1.0)
for i in range(16):
    step(0.04 + i * 0.196, 0.34, False, 0.15)
F(0, S.whoosh(0.4, 200, 2400), 0.3)
# --- 1: stopped
a = T[1]
F(a + 0.42, tone(74, 0.4, ((1, 1), (2, 0.5)), d=0.09) + 0.6 * bp(noise(0.4), 200, 1500) * env(int(0.4 * SR), 0.002, 0.05), 0.9)
M(a + 0.42, timp(36), 0.6)
roll(a + 0.45, 0.95, 1.4, 0.2, 0.7)
for i in range(7):
    squeak(a + 0.50 + i * 0.13, 88 + (i * 3) % 7, 0.10)
M(a + 0.45, strings((45, 52, 57, 60), 1.15, 0.1, 0.2, 2600), 0.45)
for i, m in enumerate((76, 72, 67)):
    M(a + 1.68 + i * 0.13, pizz(m), 0.34)
F(a + 1.75, bp(noise(0.45), 500, 2600) * np.sin(np.linspace(0, np.pi, int(0.45 * SR))) ** 2, 0.16)  # phew
# --- 2: the cake
a = T[2]
M(a + 0.15, strings((48, 55, 60, 64, 67, 72), T[3] - a, 0.5, 0.3, 4200), 0.75)
for i, m in enumerate((72, 76, 79, 84, 88, 91, 96, 91, 96, 100)):
    M(a + 0.45 + i * 0.13, celesta(m), 0.26, -0.5 + 0.1 * i)
M(a + 0.5, horn((60, 67), 0.5), 0.5)
M(a + 1.05, horn((64, 72), 1.2), 0.6)
# --- 3: the spoon
a = T[3]
th = a + SAY[3] + LEN[3] - 0.22
groove(a, th - 0.3, 5, 0.85)
F(th - 0.55, whoosh(0.6, 150, 1800), 0.45)
F(th, tone(165, 0.5, ((1, 1), (2.4, 0.7), (4.3, 0.4)), a=0.0005, d=0.07) + 0.6 * tone(70, 0.5, d=0.09), 1.0)
for i in range(3):
    F(th + 0.28 + 0.15 * i, tone(210 + 20 * i, 0.2, ((1, 1), (2.4, 0.6)), a=0.0005, d=0.03), 0.42 / (i + 1))
pop(th - 0.05, 74, 0.35)
F(th + 0.38, tone(105, 0.2, d=0.04), 0.35)
for i, m in enumerate((72, 79)):
    M(th + 0.42 + i * 0.12, marimba(m), 0.34)
# --- 4: three, two, one
a = T[4]
j = a + SAY[4] + LEN[4] - 0.36
for i in range(3):
    M(a + 0.1 + i * 0.42, timp(43 + 2 * i), 0.55)
    M(a + 0.1 + i * 0.42, pizz(67 + 4 * i), 0.36)
n = int((j - a) / 0.07)
for i in range(n):
    M(a + i * 0.07, snare(0.08), 0.03 + 0.10 * i / n)
riser(j - 0.5, 0.5, 0.16)
F(j, tone(150, 0.5, ((1, 1), (2.4, 0.6)), a=0.0005, d=0.08), 0.9)
k = int(0.9 * SR)
tt = np.arange(k) / SR
F(j + 0.03, np.sin(2 * np.pi * np.cumsum(190 + 26 * np.sin(2 * np.pi * 24 * tt) * np.exp(-tt * 4) + 120 * np.exp(-tt * 9)) / SR) * np.exp(-tt / 0.22), 0.45)  # boing
F(j + 0.05, whoosh(0.7, 300, 5200), 0.7)
# --- 5: flying, bong
a, bong = T[5], T[5] + SAY[5] + LEN[5] - 0.16
M(a, strings((53, 60, 65, 69, 72), bong - a, 0.1, 0.05, 4600), 0.8)
for i, m in enumerate((72, 77, 81, 84, 89)):
    M(a + 0.05 + i * 0.12, horn((m - 12, m), 0.2), 0.5)
F(a, bp(noise(bong - a), 350, 1800) * np.linspace(0.4, 1, int((bong - a) * SR)), 0.26)
for f, g in ((311, 1.1), (147, 0.8)):
    F(bong, tone(f, 1.9, ((1, 1), (1.51, 0.6), (2.32, 0.5), (3.6, 0.3), (5.3, 0.2)), a=0.0005, d=0.65), g)
M(bong, timp(31), 0.6)
k = int(0.62 * SR)
F(bong + 0.45, bp(np.sin(2 * np.pi * np.cumsum(np.linspace(1300, 420, k)) / SR) + 0.1 * noise(0.62), 300, 3000) * np.linspace(0.6, 1, k), 0.10)  # the slide
for i in range(5):
    F(bong + 0.12 + i * 0.09, celesta(93 + (i * 5) % 7), 0.09, -0.4 + 0.2 * i)
# --- 6: poof
a = T[6]
k = int(0.3 * SR)
F(a, np.sin(2 * np.pi * np.cumsum(np.linspace(1500, 380, k)) / SR) * np.linspace(0.3, 1, k), 0.22)
boom(a + 0.30, 0.9)
F(a + 0.30, bp(noise(1.7), 700, 7000) * np.exp(-np.arange(int(1.7 * SR)) / SR / 0.32), 0.55)
pop(a + 0.94, 60, 0.45)
for i in range(4):
    F(a + 1.02 + i * 0.09, bp(noise(0.07), 1800, 7000) * env(int(0.07 * SR), 0.004, 0.02), 0.24, (-1) ** i * 0.4)
for i, m in enumerate((55, 54, 53, 48)):
    M(a + 1.98 + i * 0.13, bass(m, 0.4), 0.55)
    M(a + 1.98 + i * 0.13, horn((m,), 0.13), 0.35)
# --- 7: dominoes
a = T[7]
groove(a, a + TIP - 0.05, 0, 0.7)
tip = a + TIP
try:
    PH = np.load(H / "phys.npz")
    q0 = np.abs(PH["quat"][:, :10, 0])
    falls = [int(np.argmax(2 * np.degrees(np.arccos(np.minimum(1, q0[:, i]))) > 12)) for i in range(10)]
    hit = int(PH["hit"])
except OSError:
    falls, hit = [9 + 2 * i for i in range(10)], 43
for i, f in enumerate(falls):
    x = tip + (f - 9) / 24
    crunch(x + 0.03, 0.55, -0.6 + 0.12 * i)
    M(x + 0.03, marimba(60 + 2 * i + (i > 5)), 0.45, -0.5 + 0.1 * i)
    M(x + 0.03, pizz(72 + 2 * i + (i > 5)), 0.25)
x = tip + (hit - 9) / 24
roll(x - 0.45, 0.45, 1.2, 2.0, 0.7)
riser(tip + 0.2, x - tip - 0.2, 0.10, 250, 1100)
F(x, tone(130, 0.5, ((1, 1), (2.4, 0.6)), a=0.0005, d=0.08), 1.0)
F(x + 0.05, whoosh(0.6, 300, 5200), 0.7)
# --- 8: on the cake
a, la = T[8], T[8] + 0.62
F(a, whoosh(0.7, 500, 4200), 0.42)
k = int(0.45 * SR)
F(la, bp(noise(0.45), 150, 1500) * np.exp(-np.arange(k) / SR / 0.06) + 0.8 * tone(88, 0.45, d=0.08), 1.0)  # splat
F(la + 0.04, bp(noise(0.3), 700, 3000) * (0.5 + 0.5 * np.sin(2 * np.pi * 26 * np.arange(int(0.3 * SR)) / SR)) * env(int(0.3 * SR), 0.01, 0.08), 0.3)
pop(la + 0.62, 70, 0.4)
M(la + 0.60, strings((48, 55, 60, 64, 67, 72), T[9] - la - 0.5, 0.08, 0.3, 4600), 0.7)
for i, m in enumerate((67, 72, 76, 79, 84, 79, 84)):
    M(la + 0.62 + i * 0.155, horn((m - 12, m), 0.17), 0.5)
    M(la + 0.62 + i * 0.155, celesta(m + 12), 0.2)
# --- 9: footsteps of a giant
a = T[9]
F(a + 0.05, bp(noise(0.5), 300, 1800) * np.sin(np.linspace(0, np.pi, int(0.5 * SR))), 0.22)
for i, m in enumerate((72, 76, 79)):
    M(a + 0.1 + i * 0.16, pizz(m), 0.3)
for i, x in enumerate(TH9):
    boom(a + x, 0.8 + 0.25 * i)
    M(a + x, timp(29 - i, 1.5), 0.8)
    for q in range(4):
        F(a + x + 0.04 + q * 0.05, tone(1900 + 300 * q, 0.12, ((1, 1), (2.7, 0.5)), a=0.0005, d=0.03), 0.05)  # the plates tremble
M(a + 0.9, strings((44, 50, 56, 59), T[10] - a - 0.8, 0.5, 0.1, 1800), 0.6)
# --- 10: freeze!
a = T[10]
fz = a + SAY[10] + LEN[10] - 0.12
M(a, strings((56, 59, 62, 65, 68), fz - a, 0.1, 0.05, 3600), 0.42)
for i in range(5):
    M(a + 0.1 + i * 0.2, pizz(80 + i), 0.28)
F(fz, tone(1568, 1.2, ((1, 1), (2.76, 0.5), (5.4, 0.3)), a=0.0005, d=0.35), 0.24)
for i, m in enumerate((84, 88, 91, 96)):  # a music box
    M(fz + 0.03 + i * 0.13, celesta(m), 0.3)
heart(fz + 0.35, 0.55)
# --- 11: the baker
a = T[11]
boom(a + 0.08, 0.45)
F(a + 0.02, whoosh(0.6, 90, 900), 0.6)
for i, m in enumerate((84, 79, 76, 79, 84, 79, 76, 79, 83, 79, 74, 79, 83, 79)):
    M(a + 0.45 + i * 0.17, celesta(m), 0.20)
    if i % 3 == 0:
        M(a + 0.45 + i * 0.17, bass((48, 55, 43, 50, 48)[i // 3]), 0.42)
for i in range(4):
    heart(a + 0.5 + i * 0.6, 0.4)
F(a + 0.25, tone(150, 0.2, d=0.04), 0.3)
# --- 12: up we go
a = T[12]
F(a + 0.26, tone(1250, 0.7, ((1, 1), (2.76, 0.6), (5.4, 0.3)), a=0.0005, d=0.2) + tone(300, 0.7, d=0.05), 0.35)
F(a + 0.35, whoosh(1.3, 120, 1400), 0.6)
groove(a + 0.42, TOTAL - 0.45, 0, 1.05)
M(a + 0.40, strings((48, 55, 60, 64, 67), 2.0, 0.2, 0.4, 3800), 0.5)
for i, m in enumerate((60, 64, 67, 72)):
    M(a + 0.42 + i * 0.09, horn((m,), 0.2), 0.6)
for i in range(4):
    crunch(a + 1.35 + i * 0.28, 0.16)
M(TOTAL - 0.42, horn((57, 63, 69), 0.3), 0.6)
roll(TOTAL - 0.5, 0.5, 1.6, 1.9, 0.9)  # and the apple comes back


def reverb(x, d=1.5, wet=0.22):
    n = int(d * SR)
    ir = np.random.default_rng(3).standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / (d / 5))[:, None]
    L = len(x) + n
    W = np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[: len(x)]
    W = np.stack([bp(W[:, c], 250, 6500) for c in (0, 1)], 1)
    return x + W * (wet * np.sqrt((x**2).mean()) / max(1e-9, np.sqrt((W**2).mean())) * 1.6)


vo = np.zeros(len(mus))
AT = [a + b for a, b in zip(T, SAY)]
for i, a in enumerate(AT):
    x, sr = sf.read(H / f"vo/{i}.wav")
    x = x.mean(1) if x.ndim > 1 else x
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
