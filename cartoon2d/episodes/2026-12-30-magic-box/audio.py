# Score + sound effects for "What if your cardboard box became REAL?" (times: film.js). A toy orchestra: ukulele, whistle, snare
# drum and a tuba who gets a big part when the dinosaur arrives. Cardboard sounds like cardboard.
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
DUR = [2.9, 2.35, 2.8, 2.55, 2.2, 3.0, 2.7, 2.2, 2.8, 3.2]
import sound; sound.start(sum(DUR)); from sound import *
SH = [sum(DUR[:i]) for i in range(10)]
B = 60 / 126  # a beat
def uke(m, d=0.4):
    n = int(d * SR); p = max(2, int(SR / hz(m))); r = np.random.default_rng(int(m * 7)); x = np.zeros(n); buf = lp(r.uniform(-1, 1, p * 4), 5200)[:p]
    buf = buf - buf.mean(); out = np.zeros(n + p); out[:p] = buf
    for i in range(p, n, p):
        a = out[i - p : i]; seg = 0.985 * 0.5 * (a + np.roll(a, 1)); out[i : i + p] = seg[: len(out[i : i + p])]
    x = out[:n]; t = np.arange(n) / SR; return x / (np.abs(x).max() + 1e-9) * np.minimum(1, (d - t) / 0.03) * np.exp(-t / 0.35)
def tuba(m, d=0.3):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m) * (1 - 0.03 * np.exp(-t / 0.03))
    s = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k ** 1.1 for k in range(1, 8)); return s / 1.9 * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05)
def whis(m, d):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m) * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t) - 0.05 * np.exp(-t / 0.025))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.05 * bp(noise(d), 1500, 6000)) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.05)
def snr(d=0.1): return bp(noise(d), 1200, 8000) * env(int(d * SR), 0.0008, 0.028)
CH = ((43, (62, 67, 71)), (40, (59, 64, 67)), (48, (60, 64, 67)), (50, (57, 62, 66)))
TUNE = ((0, 79, 1), (1, 83, .5), (1.5, 86, 1), (3, 83, 1), (4, 79, 1), (5, 76, .5), (5.5, 79, 1.5), (8, 84, 1), (9, 83, .5), (9.5, 81, 1), (11, 79, 1), (12, 81, 1), (13, 78, .5), (13.5, 81, 1), (15, 74, 1))
def band(t0, t1, g=1.0, b=B, up=0, start=0, tune=True, march=False):
    k = start * 2; t = t0
    while t < t1 - 0.03:
        r, ch = CH[(k // 8) % 4]; left = t1 - t
        if k % 4 == 0: put(mus, t, (tuba if march else pizz)(r + up - (12 if march else 0) + 12 * march, *((min(0.26, left),) if march else ())), g=(0.26 if march else 0.42) * g)
        if k % 4 == 2: put(mus, t, (tuba(r + up + 7, min(0.2, left)) if march else pizz(r + up + 7)), g=(0.20 if march else 0.32) * g)
        if k % 2 == 1 or k % 4 == 2:
            for j, m in enumerate(ch): put(mus, t + 0.012 * j, uke(m + up, min(0.35, left)), pan=-0.35, g=0.13 * g)
        put(mus, t, snr(0.08), pan=0.3, g=(0.17 if k % 4 == 2 else 0.055) * g)
        k += 1; t += b / 2
    if tune:
        L = 16 * b
        for rep in range(-1, 4):
            for q, m, d in TUNE:
                a = t0 + (q - start) * b + rep * L
                if t0 - 0.01 <= a < t1 - 0.08: put(mus, a, whis(m + up, min(d * b * 0.92, t1 - a)), pan=0.2, g=0.085 * g)
def rustle(t, d=0.25, g=0.2): put(fx, t, bp(noise(d), 700, 5200) * (0.35 + 0.65 * (rng.random(int(d * SR)) > 0.93)) * np.sin(np.pi * np.arange(int(d * SR)) / (d * SR)), g=g)
def carton(t, g=0.5, f=1.0):  # a knock on a box
    n = int(0.16 * SR); x = np.arange(n) / SR; put(fx, t, (np.sin(2 * np.pi * 130 * f * x) + 0.7 * np.sin(2 * np.pi * 212 * f * x) + 0.5 * bp(noise(0.16), 300, 2400)) * np.exp(-x / 0.03), g=g)
def motor(t, d, f0, f1, g=0.16):
    n = int(d * SR); x = np.arange(n) / SR; f = f0 + (f1 - f0) * (x / d) ** 0.7
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f * 0.5) / SR); put(fx, t, lp(s, 900) * (0.75 + 0.25 * np.sin(2 * np.pi * 27 * x)) * np.minimum(1, x / 0.06) * np.minimum(1, (d - x) / 0.08), g=g)
def morph(t, d=0.6): shimmer(t, t + d, 0.20); slide(t, 420, 1500, d, 0.07); [put(mus, t + d * k / 7, celesta((67, 71, 74, 79, 83, 86, 91)[k]), g=0.16) for k in range(7)]
def horn_(t, g=0.16): [put(fx, t + q, tone(392, 0.13, ((1, 1), (1.26, 0.9), (2, 0.5), (3, 0.25)), a=0.004, d=0.4), g=g) for q in (0, 0.18)]
def scribble(t0, t1, g=0.16):
    t = t0
    while t < t1: put(fx, t, bp(noise(0.075), 1500, 6500) * np.sin(np.pi * np.arange(int(0.075 * SR)) / int(0.075 * SR)), pan=rng.uniform(-0.2, 0.2), g=g * rng.uniform(0.6, 1)); t += 0.088
def roar(t, d=1.0, g=0.6):
    n = int(d * SR); x = np.arange(n) / SR; f = 120 + 90 * np.sin(np.pi * x / d) ; s = sum(np.sin(2 * np.pi * np.cumsum(f * k * (1 + 0.02 * np.sin(2 * np.pi * 31 * x))) / SR) / k ** 0.7 for k in range(1, 12))
    s = bp(s, 90, 2200) * (0.65 + 0.35 * np.sign(np.sin(2 * np.pi * 27 * x))) + 0.7 * bp(noise(d), 200, 2600); put(fx, t, s / 2.2 * np.sin(np.pi * np.clip(x / d, 0, 1)) ** 0.6, g=g)
def purr(t, d, g=0.12): n = int(d * SR); x = np.arange(n) / SR; put(fx, t, lp(np.sign(np.sin(2 * np.pi * 26 * x)) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.4 * x)), 420) * np.sin(np.pi * x / d) ** 0.4, g=g)
def stomp(t, g=0.6): thump(t, g); carton(t, g * 0.5, 0.8)
# S0: vroom vroom, with the mouth
band(0.0, 1.35, start=0)
for q, d in ((0.10, 0.45), (0.62, 0.55)): n = int(d * SR); x = np.arange(n) / SR; put(fx, q, bp(np.sign(np.sin(2 * np.pi * np.cumsum(120 + 90 * x / d) / SR)), 200, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * x)) * np.sin(np.pi * x / d), g=0.12)
rustle(0.05, 0.3, 0.12); morph(1.35); hit(1.97, 0.4); motor(1.95, 0.95, 60, 72, 0.18); horn_(2.35)
# S1: off we go
a = SH[1]; band(a, a + 1.05, b=B * 0.75, start=4); motor(a, 1.05, 78, 130, 0.20); boing(a + 1.05, 260, 620, 0.5, 0.2); motor(a + 1.05, 0.6, 150, 170, 0.13); slide(a + 1.05, 500, 1100, 0.32, 0.08); thump(a + 1.65, 0.6); squeak(a + 1.66, 300, 520, 0.12, 0.10); motor(a + 1.65, 0.7, 120, 150, 0.20); band(a + 1.65, SH[2], b=B * 0.75, start=8)
put(fx, a + 0.6, whoosh(0.6, 300, 3200), g=0.24)
# S2: a rocket
a = SH[2]; rustle(a, 0.25, 0.2); morph(a + 0.35, 0.5); hit(a + 0.85, 0.3)
for k in range(3): beep(a + 0.90 + 0.18 * k, 880 if k < 2 else 1320, 0.12, 0.12)
n = int(1.75 * SR); x = np.arange(n) / SR; put(fx, a + 1.08, (lp(noise(1.75), 520) * 2.2 + 0.5 * bp(noise(1.75), 500, 4200)) * np.minimum(1, x / 0.35) * np.minimum(1, (1.75 - x) / 0.3), g=0.42); slide(a + 1.45, 200, 900, 1.25, 0.09); band(a + 1.45, SH[3], b=B * 0.75, up=5, start=0)
# S3: hey!
a = SH[3]; slide(a, 800, 180, 0.32, 0.14); thump(a + 0.32, 0.8); poof(a + 0.32, 0.4); carton(a + 0.34, 0.6)
for k in range(12): put(fx, a + 0.36 + 0.085 * k * (1 + 0.04 * k), tone(2300 + 260 * (k % 3), 0.12, ((1, 1), (1.5, 0.4)), a=0.0006, d=0.03), pan=0.4, g=0.14 * (1 - k / 14))
for k, (m, d) in enumerate(((43, 0.18), (42, 0.18), (41, 0.18), (40, 0.4))): put(mus, a + 0.62 + 0.24 * k, tuba(m, d), g=0.24)
band(a + 1.65, SH[4], g=0.6, tune=False, start=0)
# S4: eyes, teeth
a = SH[4]; scribble(a + 0.15, a + 1.45, 0.24); band(a, a + 1.45, g=0.7, tune=False, start=0)
for k in range(5): put(mus, a + 0.15 + 0.26 * k, marimba(67 + (0, 2, 4, 7, 11)[k], 0.3), g=0.26)
ting(a + 1.52, 0.3); hit(a + 1.52, 0.32); rustle(a + 1.6, 0.2, 0.12)
# S5: it moves... it grows... it roars
a = SH[5]
for k in range(8): carton(a + 0.05 + 0.088 * k, 0.24 + 0.05 * k, 0.9 + 0.04 * k)
rustle(a + 0.05, 0.7, 0.25)
for k in range(4): put(mus, a + 0.05 + 0.17 * k, spooky(41 + k), g=0.16)
poof(a + 0.72, 0.5); boing(a + 0.75, 90, 260, 0.6, 0.30); stomp(a + 1.32, 0.9); hit(a + 1.35, 0.4)
for m, d in ((31, 0.42), (32, 0.42)): put(mus, a + (1.36 if m == 31 else 1.74), tuba(m + 12, 0.34), g=0.34)
roar(a + 1.75, 1.05, 0.75); wind(a + 1.8, 1.0, 0.3, 300, 2600)
# S6: nice boxy
a = SH[6]
for k in range(6): put(mus, a + 0.10 + 0.30 * k, pizz((43, 44, 43, 42, 43, 41)[k]), g=0.30)
for k in range(9): put(fx, a + 0.15 + 0.10 * k, bp(noise(0.05), 400, 1600) * env(int(0.05 * SR), 0.004, 0.012), pan=0.4, g=0.05)
for q in (0.75, 1.0, 1.55): put(fx, a + q, bp(noise(0.12), 600, 2400) * np.sin(np.pi * np.arange(int(0.12 * SR)) / int(0.12 * SR)), pan=-0.3, g=0.16)
slurp(a + 1.95); squeak(a + 2.0, 500, 900, 0.35, 0.08); popfx(a + 2.42, 0.3)
for k, m in enumerate((79, 83, 86)): put(mus, a + 2.42 + 0.08 * k, celesta(m), g=0.2)
# S7: help!
a = SH[7]; band(a, SH[8], start=0, march=True); purr(a, 2.2, 0.10); squeak(a + 0.35, 260, 420, 0.5, 0.08); slide(a + 0.35, 220, 520, 0.7, 0.07); carton(a + 1.12, 0.4)
for k in range(9): put(fx, a + 0.1 + 0.21 * k, whoosh(0.12, 400, 1800), pan=-0.6, g=0.10)
# S8: a parade
a = SH[8]; band(a, SH[9], start=4, march=True, b=B * 0.92); poof(a + 0.4, 0.2); popfx(a + 0.4, 0.3)
st = np.pi * 80 / (230 / 0.92) ; t = a + st / 2; k = 0
while t < SH[9]: stomp(t, 0.42); t += st; k += 1
for k in range(6): put(mus, a + 0.45 + 0.07 * k, celesta(79 + (0, 4, 7, 12, 16, 19)[k]), g=0.15)
# S9: and yours?
a = SH[9]; band(a + 0.95, a + 2.35, start=0, g=0.8, b=B * 0.95)
for k in range(5): carton(a + 0.05 + 0.10 * k, 0.24, 1.5)
popfx(a + 0.62, 0.5); boing(a + 0.64, 500, 1000, 0.35, 0.16); rustle(a + 0.6, 0.2, 0.2)
n = int(0.32 * SR); x = np.arange(n) / SR; put(fx, a + 0.98, bp(sum(np.sin(2 * np.pi * np.cumsum((620 + 240 * np.sin(np.pi * x / 0.32)) * k) / SR) / k for k in range(1, 7)), 300, 5000) * np.sin(np.pi * x / 0.32) ** 0.6 * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 38 * x))), g=0.13)
slurp(a + 2.35); hit(a + 2.72, 0.4)
for k, m in enumerate((55, 62, 67, 71, 79)): put(mus, a + 2.74 + 0.045 * k, uke(m, 0.45), g=0.24)
finish()
