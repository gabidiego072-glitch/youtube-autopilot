"""Score and sound effects of "el escondite perfecto", placed from the same shot list as the picture -> mix.wav"""
import json, pathlib, subprocess, sys, types
import numpy as np, soundfile as sf
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else H)
sys.path.insert(0, str(R / "cartoon2d/lib"))
import sound as S
from sound import SR, bp, celesta, env, hz, marimba, noise, pizz, tone
LEN = json.loads((H / "vo/len.json").read_text()); PAD = [0.42, 0.24, 0.32, 0.32, 0.34, 0.34, 0.36, 0.3, 0.3, 0.55]
T, t = [], 0.0  # shot starts, as in shots.py
for l, p in zip(LEN, PAD): T.append(t); t += round((l + p) * 24) / 24
TOTAL = t
S.start(TOTAL, 11); mus, fx, put, rng = S.mus, S.fx, S.put, S.rng
def M(at, sig, g=0.2, pan=0.0): put(mus, at, sig, pan, g)
def F(at, sig, g=0.3, pan=0.0): put(fx, at, sig, pan, g)
def strings(ms, dur, a=0.35, r=0.6, bright=2600):
    n = int(dur * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for d in (-0.07, 0.0, 0.06):
            f = hz(m + d); ph = 2 * np.pi * f * tt + 0.25 * np.sin(2 * np.pi * 5.2 * tt + m)
            s += sum(np.sin(k * ph) / k for k in range(1, 8) if k * f < bright * 2)
    s = bp(s, 60, bright) / (len(ms) * 3)
    return s * np.minimum(1, tt / a) * np.minimum(1, (dur - tt) / r)
def bass(m, d=0.45): return tone(hz(m), d, ((1, 1), (2, 0.45), (3, 0.12)), d=0.2)
def piano(m, d=1.8): return tone(hz(m), d, ((1, 1), (2, 0.5), (3, 0.22), (4, 0.1), (5, 0.06)), a=0.003, d=0.7)
def brush(d=0.12): return bp(noise(d), 4000, 11000) * env(int(d * SR), 0.002, 0.03)
def tick(f=2400): return tone(f, 0.06, ((1, 1), (2.7, 0.4)), a=0.0005, d=0.012)
def creak(dur=0.9):
    n = int(dur * SR); tt = np.arange(n) / SR; f = 95 + 60 * np.sin(np.pi * tt / dur) + 8 * np.sin(2 * np.pi * 3 * tt)
    p = np.cumsum(f) / SR; x = (np.mod(p, 1) < 0.08).astype(float); return bp(x, 300, 2600) * np.sin(np.pi * tt / dur) ** 0.7
def whoosh(d, lo=250, hi=2600):
    n = int(d * SR); tt = np.arange(n) / SR; return bp(noise(d), lo, hi) * np.sin(np.pi * tt / d) ** 2
def meow(d=0.5):
    n = int(d * SR); tt = np.arange(n) / SR; u = tt / d; f = 560 + 330 * np.sin(np.pi * u ** 0.7) - 160 * u
    p = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(k * p) / k ** 0.8 for k in range(1, 12))
    a, b = bp(s, 700, 1500), bp(s, 1500, 3600); return (a * (1 - u) + b * np.sin(np.pi * u) * 1.2) * np.sin(np.pi * u) ** 0.5
def heart(at, g=0.5):
    for dt, a in ((0, 1), (0.17, 0.7)): F(at + dt, tone(52, 0.3, ((1, 1), (2, 0.4)), d=0.07), g * a)
def step(at, g=0.1, soft=True, pan=0.0): F(at, tone(95, 0.12, d=0.03) + 0.5 * bp(noise(0.12), 200, 1400 if soft else 3000) * env(int(0.12 * SR), 0.002, 0.02), g, pan)
def shh(d=0.55):
    n = int(d * SR); tt = np.arange(n) / SR; return bp(noise(d), 2500, 8500) * np.minimum(1, tt / 0.06) * np.minimum(1, (d - tt) / 0.25)
B = 0.3  # an eighth note at 100 bpm

# --- 0: snow, music box, the door cracks open
F(0, bp(noise(3.0), 200, 900) * np.linspace(1, 0.1, int(3.0 * SR)), 0.10)
F(0.0, whoosh(1.9, 200, 2200), 0.30)
for i, m in enumerate((76, 83, 81, 79, 76, 78, 79, 83, 88, 86, 83)): M(i * B, celesta(m), 0.17, 0.25 * (-1) ** i)
M(0, strings((52, 59, 64, 67), 2.0, 0.5), 0.30); M(1.8, strings((50, 57, 66, 69), 2.1, 0.4), 0.30)
F(T[0] + 0.95, creak(0.7), 0.16, -0.2); F(T[0] + 1.0, whoosh(0.8, 500, 5000), 0.10); F(T[0] + 1.95, shh(), 0.11)

# --- 1-3: tiptoe music with a clock ticking
def sneak(a, b, up=0, mel=True):
    line = (40, 47, 43, 47, 40, 47, 42, 45); tune = (None, 76, None, 79, 78, None, 74, None, 76, None, 71, None, 72, 74, None, None); i, x = 0, a
    while x < b - 0.02:
        M(x, bass(line[i % 8] + up), 0.36)
        if i % 2: M(x, brush(), 0.035, 0.3)
        q = tune[i % 16]
        if mel and q: M(x, pizz(q + up), 0.20, 0.25); M(x, marimba(q - 12 + up), 0.09, -0.25)
        i += 1; x += B
sneak(T[1], T[3] + 0.0); sneak(T[3], T[4] - 0.05, 2)
for i in range(6): F(T[1] + 0.1 + i * 0.45, tick(2500 if i % 2 else 1900), 0.13, -0.3)
F(T[1] + 0.55, whoosh(0.35, 500, 3000), 0.16)
for i in range(11): step(T[1] + 0.66 + i * 0.155, 0.15, pan=0.3 - 0.05 * i)
F(T[2] + 0.02, whoosh(0.5, 900, 6000), 0.13); F(T[2] + 0.78, tick(1500), 0.25)
for i in range(4): F(T[2] + 0.85 + i * 0.19, tone(900 + 220 * (i % 2), 0.09, ((1, 1), (2, 0.5)), d=0.025), 0.085)
M(T[2] + 0.80, pizz(64), 0.3); M(T[2] + 0.80, pizz(70), 0.3)
for i in range(3): step(T[3] + 0.05 + 0.2 * i, 0.09, pan=0.4)
F(T[3] + 0.78, meow(0.55), 0.17, 0.25); F(T[3] + 0.95, tick(1500), 0.25)
for m in (59, 65, 71): M(T[3] + 1.0, pizz(m), 0.3)

# --- 4: the book... a click, a held breath, and the bookcase opens
t4 = T[4]
F(t4 + 0.25, whoosh(0.3, 1500, 7000), 0.05); F(t4 + 0.72, creak(0.35), 0.10)
for i in range(6): M(t4 + i * 0.16, pizz(64 + i), 0.10 + 0.02 * i)
F(t4 + 1.02, tone(180, 0.25, ((1, 1), (2.3, 0.6), (5.1, 0.3)), d=0.04) + 0.6 * bp(noise(0.25), 800, 5000) * env(int(0.25 * SR), 0.001, 0.02), 0.5)
F(t4 + 1.36, bp(noise(1.6), 40, 300) * np.sin(np.linspace(0, np.pi, int(1.6 * SR))) ** 0.6, 0.55); F(t4 + 1.4, creak(1.1), 0.2, -0.1)
hitT = t4 + 1.42
M(hitT, tone(55, 1.6, ((1, 1), (2, 0.6), (3, 0.3)), d=0.5), 0.6); F(hitT, whoosh(1.1, 400, 6000), 0.2)
M(hitT, strings((52, 59, 64, 68, 71, 76), 2.0, 0.12, 0.8, 4200), 0.62)
for i, m in enumerate((64, 68, 71, 76, 80, 83, 88, 92)): M(hitT + i * 0.065, celesta(m), 0.20, -0.5 + i * 0.14)
# --- 5: every lamp has its note
t5 = T[5]; sc = (64, 66, 68, 71, 73, 76, 78, 80, 83, 85, 88, 90, 92, 95)
M(t5, strings((57, 64, 68, 73), 1.7, 0.4, 0.5), 0.36); M(t5 + 1.5, strings((52, 59, 64, 68, 71, 76), 1.9, 0.2, 0.6, 3800), 0.52); M(t5 + 1.5, bass(40, 1.4), 0.5)
for i, m in enumerate(sc): F(t5 + 0.36 + i * 0.08, celesta(m), 0.10, -0.6 + i * 0.09); F(t5 + 0.36 + i * 0.08, tick(3200), 0.03, -0.6 + i * 0.09)
for i, m in enumerate((76, 80, 83, 88, 87, 83)): M(t5 + 1.5 + i * B * 0.75, piano(m), 0.22, 0.2)
# --- 6: periscope
t6 = T[6]; n = int(0.8 * SR); tt = np.arange(n) / SR
F(t6 + 0.12, np.sin(2 * np.pi * np.cumsum(500 + 1300 * (tt / 0.8) ** 1.5) / SR) * np.sin(np.pi * tt / 0.8), 0.07)
for a in (0.42, 0.72): F(t6 + a, S.celesta(95), 0.14)
sneak(t6, t6 + 1.7, 5); F(t6 + 1.70, whoosh(0.25, 800, 5000), 0.12)
M(t6 + 1.8, strings((57, 58), 0.7, 0.2, 0.1), 0.25); M(t6 + 2.4, pizz(53), 0.4); M(t6 + 2.4, pizz(59), 0.4); M(t6 + 2.4, bass(41), 0.5)
# --- 7: a hand's breadth away: steps, heartbeat, hardly any music
t7 = T[7]
for i in range(4): step(t7 + 0.1 + i * 0.44, 0.34, False, -0.6 + i * 0.13)
for i in range(6): heart(t7 + 0.5 + i * (0.5 - 0.02 * i), 0.30 + 0.05 * i)
M(t7, strings((40, 47, 52, 55), 2.9, 1.0, 0.3, 1400), 0.42); M(t7 + 1.6, strings((76, 77), 1.4, 0.7, 0.15), 0.13)
for a in (0.4, 1.05): F(t7 + a, whoosh(0.3, 600, 3000), 0.05, -0.4)
# --- 8: the photograph
t8 = T[8]
F(t8 + 0.02, tick(1500), 0.2)
for i, m in enumerate((71, 76, 78, 80, 78, 76, 83, 80)): M(t8 + i * B, piano(m), 0.26, 0.1)
M(t8, strings((57, 61, 64), 1.3, 0.4), 0.28); M(t8 + 1.15, strings((59, 63, 66, 71), 1.4, 0.3), 0.36)
r = t8 + 2.42
M(r, strings((52, 59, 64, 68, 71, 76), 1.2, 0.08, 0.4, 4200), 0.6); M(r, bass(40, 1.2), 0.55)
for i, m in enumerate((76, 80, 83, 88)): M(r + i * 0.06, celesta(m), 0.22)
# --- 9: together; the last bar leans back into the first
t9 = T[9]
for i, (b, ch) in enumerate(((45, (57, 61, 64, 68)), (40, (56, 59, 64, 71)), (47, (57, 59, 63, 66)))):
    M(t9 + i * 1.2, bass(b, 0.9), 0.5); M(t9 + i * 1.2, strings(ch, 1.45, 0.15, 0.35), 0.44)
for i, m in enumerate((80, 83, 85, 83, 80, 76, 78, 80, 78, 75, 78, 83)): M(t9 + i * B, piano(m), 0.22, 0.15); M(t9 + i * B, celesta(m + 12), 0.045, -0.3)
F(t9 + 1.25, tone(120, 0.3, ((1, 1), (2, 0.5)), d=0.05), 0.35, -0.3); F(t9 + 2.15, shh(0.45), 0.09); F(t9 + 2.5, celesta(100), 0.16, -0.2)

def reverb(x, d=1.5, wet=0.22):
    n = int(d * SR); ir = np.random.default_rng(3).standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / (d / 5))[:, None]
    L = len(x) + n; W = np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[: len(x)]
    W = np.stack([bp(W[:, c], 250, 6500) for c in (0, 1)], 1); return x + W * (wet * np.sqrt((x ** 2).mean()) / max(1e-9, np.sqrt((W ** 2).mean())) * 1.6)
vo = np.zeros(len(mus)); AT = [a + (0.2 if i == 0 else 0.1) for i, a in enumerate(T)]
for i, a in enumerate(AT):
    x, sr = sf.read(H / f"vo/{i}.wav"); x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x); k = int(a * SR); x = x[: len(vo) - k]; vo[k:k + len(x)] += x
e = np.abs(vo); w = int(0.12 * SR); c = np.cumsum(np.concatenate([[0], e])); lv = np.zeros_like(e); lv[w:] = (c[w + 1:] - c[1:-w]) / w; lv = np.roll(lv, -w // 2)
duck = 1 - 0.50 * np.clip(lv / 0.05, 0, 1); duck = np.convolve(duck, np.ones(4000) / 4000, "same")
m, f = reverb(mus.copy()), reverb(fx.copy(), 0.9, 0.12)
rms = lambda x: np.sqrt((x[np.abs(x) > 1e-4] ** 2).mean())
m *= 0.62 * rms(vo) / rms(m); f *= 0.55 * rms(vo) / rms(f)
f = np.tanh(f / 0.6) * 0.6
mix = (m + 0.85 * f) * duck[:, None] + vo[:, None]
mix = mix[: int(TOTAL * SR)]; mix /= np.abs(mix).max() / 0.9
sf.write(OUT / "mix_raw.wav", mix, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / "mix_raw.wav"), "-af", "alimiter=limit=0.7:attack=3:release=60:level=0,loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", str(OUT / "mix.wav")], check=True)
print("total", round(TOTAL, 2), "shots", [round(x, 2) for x in T])
_ = types
