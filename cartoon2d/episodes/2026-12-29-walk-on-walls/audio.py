# Score + sound effects for "What if you could walk on WALLS?" (times: film.js). A cheeky funk: slap bass, clavinet and rim
# shots; every step on the wall is a little SCHLUP. When the camera rolls, the whole band slides round with it.
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
DUR = [2.6, 2.35, 3.0, 2.45, 2.5, 2.75, 2.6, 2.9, 2.75, 3.3]
import sound; sound.start(sum(DUR)); from sound import *
SH = [sum(DUR[:i]) for i in range(10)]
B = 0.4286 / 4  # a sixteenth at 140
def clav(m, d=0.11):
    n = int((d + 0.05) * SR); t = np.arange(n) / SR; f = hz(m)
    s = sum(np.sin(2 * np.pi * f * k * t) * np.sin(np.pi * k * 0.13) / k**0.55 for k in range(1, 15) if f * k < 9000)
    return s / 3.2 * np.minimum(1, t / 0.002) * np.exp(-t / 0.09) * np.where(t < d, 1, np.exp(-(t - d) / 0.012))
def slap(m, d=0.2):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    s = sum(np.sin(2 * np.pi * f * k * t) / k**0.8 for k in range(1, 10)) * np.exp(-t / 0.13) + 0.5 * bp(noise(d), 900, 4500) * np.exp(-t / 0.006)
    return s / 2.4 * np.minimum(1, t / 0.0015) * np.minimum(1, (d - t) / 0.015)
def rim(): return tone(1720, 0.05, ((1, 1), (1.6, 0.6)), a=0.0004, d=0.01) + 0.5 * bp(noise(0.05), 1500, 7000) * env(int(0.05 * SR), 0.0004, 0.008)
def kick(): n = int(0.16 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(48 + 90 * np.exp(-t / 0.018)) / SR) * np.exp(-t / 0.055)
BASS = {0: 0, 3: 12, 6: 0, 7: 10, 10: 7, 12: 0, 14: 12, 15: 10}
CLAV = {2: (12, 15, 19), 5: (12, 15, 19), 8: (14, 17, 22), 11: (12, 15, 19), 13: (10, 14, 17)}
ROOT = (40, 40, 45, 43)
LEAD = ((0, 76, 2), (3, 79, 1), (4, 81, 2), (7, 83, 1), (8, 81, 2), (11, 79, 1), (12, 76, 3), (16, 74, 2), (19, 76, 1), (20, 79, 3), (24, 76, 2), (28, 71, 1), (30, 74, 1))
def funk(t0, t1, g=1.0, lead=True, up=0, start=0, drums=True):
    k = start; t = t0
    while t < t1 - 0.03:
        p, r = k % 16, ROOT[(k // 16) % 4] + up; left = t1 - t
        if p in BASS: put(mus, t, slap(r + BASS[p], min(0.2, left)), g=0.34 * g)
        if p in CLAV:
            for m in CLAV[p]: put(mus, t, clav(r + 12 + m, min(0.10, left)), pan=-0.35, g=0.085 * g)
        if drums:
            if p in (0, 6, 10): put(mus, t, kick(), g=0.5 * g)
            if p in (4, 12): put(mus, t, rim(), pan=0.15, g=0.26 * g)
            put(mus, t, hp(noise(0.03), 7000) * env(int(0.03 * SR), 0.0005, 0.007), pan=0.35, g=(0.10 if p % 2 == 0 else 0.05) * g)
        if lead:
            for q, m, d in LEAD:
                if k % 32 == q: put(mus, t, marimba(m + up, min(0.5, d * B + 0.2)), pan=0.3, g=0.24 * g)
        k += 1; t += B
def schlup(t, g=0.3, f=1.0):  # a sucker that sticks
    n = int(0.11 * SR); x = np.arange(n) / SR
    put(fx, t, np.sin(2 * np.pi * np.cumsum((420 - 300 * (x / 0.11) ** 0.5) * f) / SR) * np.sin(np.pi * x / 0.11) ** 0.6, g=g)
    put(fx, t + 0.02, bp(noise(0.05), 500, 2600) * env(int(0.05 * SR), 0.002, 0.012), g=g * 0.5)
def pluck_off(t, g=0.3):  # ... and one that comes off
    n = int(0.09 * SR); x = np.arange(n) / SR; put(fx, t, np.sin(2 * np.pi * np.cumsum(180 + 1100 * (x / 0.09) ** 2) / SR) * np.sin(np.pi * x / 0.09) ** 0.5, g=g)
def walk_wall(t0, t1, dt, g=0.22):
    t, k = t0, 0
    while t < t1: schlup(t, g, 1 + 0.18 * (k % 2)); t += dt; k += 1
def dive(t, d, f0=1500, f1=160, g=0.2):
    n = int(d * SR); x = np.arange(n) / SR; put(fx, t, np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (x / d) * (1 + 0.012 * np.sin(2 * np.pi * 9 * x))) / SR) * np.minimum(1, x / 0.02) * np.minimum(1, (d - x) / 0.05), g=g)
def hum(t0, t1, g=0.05): put(fx, t0, lp(noise(t1 - t0), 500) * 0.9, g=g)  # the street far below
STEP = 2 * 62 * 0.95 / 0.58 / 2  # px between two steps
hum(0, sum(DUR), 0.05)
# S0: up he goes, with an ice cream
funk(0.0, SH[2] + 0.15, start=0); walk_wall(0.05, 2.6, STEP / 165 * 1.0, 0.26); slurp(1.15)
# S1: come on!
steps_between(SH[1], SH[1] + 0.95, 0.31, 0.12, 200); schlup(SH[1] + 1.3, 0.6, 0.8); ting(SH[1] + 1.36, 0.16); squeak(SH[1] + 1.02, 500, 800, 0.2, 0.05); put(fx, SH[1] + 2.0, whoosh(0.42, 300, 2600), g=0.22)
# S2: the world rolls round
a = SH[2]; schlup(a + 0.2, 0.5, 0.8); put(fx, a + 0.2, whoosh(1.0, 160, 2200), g=0.34)
n = int(0.95 * SR); x = np.arange(n) / SR
for m in (52, 59, 64, 71): put(mus, a + 0.18, np.sin(2 * np.pi * np.cumsum(hz(m) * 2 ** (5 / 12 * (x / 0.95) ** 1.5)) / SR) * np.sin(np.pi * np.clip(x / 0.95, 0, 1)) ** 0.7, g=0.10)
for k in range(8): put(mus, a + 0.25 + 0.105 * k, marimba(64 + (0, 2, 4, 5, 7, 9, 11, 12)[k], 0.4), pan=-0.6 + 0.17 * k, g=0.2)
hit(a + 1.12, 0.36); funk(a + 1.14, SH[3], up=5, start=0); walk_wall(a + 0.4, a + 1.4, STEP / 150, 0.22)
n = int(1.7 * SR); x = np.arange(n) / SR; put(fx, a + 0.85, lp(noise(1.7), 900) * np.sin(np.pi * x / 1.7) ** 2 + 0.25 * np.sign(np.sin(2 * np.pi * np.cumsum(70 - 12 * x) / SR)) * np.sin(np.pi * x / 1.7) ** 2, pan=-0.6, g=0.24)
for q in (1.55, 1.75): put(fx, a + q, tone(523, 0.13, ((1, 1), (1.26, 0.9), (2, 0.4)), a=0.004, d=0.4), pan=-0.6, g=0.10)
# S3: hey!... plop
a = SH[3]; squeak(a + 0.0, 900, 1500, 0.10, 0.10); squeak(a + 0.12, 1500, 900, 0.10, 0.08); hit(a + 0.18, 0.3); funk(a + 0.2, a + 1.62, g=0.5, lead=False, start=0, drums=False); boing(a + 0.2, 300, 520, 0.3, 0.12)
slide(a + 1.62, 1300, 420, 0.34, 0.12); n = int(0.22 * SR); x = np.arange(n) / SR; put(fx, a + 1.98, (bp(noise(0.22), 200, 1800) + np.sin(2 * np.pi * np.cumsum(260 - 700 * x) / SR)) * np.exp(-x / 0.05), g=0.5); bonk(a + 1.98, 0.3, 640); put(mus, a + 2.18, celesta(88), g=0.14)
# S4: sticky shoes!
a = SH[4]; funk(a + 0.1, SH[5] + 0.45, up=5, start=0); pluck_off(a + 0.24, 0.36); shimmer(a + 0.5, a + 1.1, 0.10); schlup(a + 1.35, 0.62, 0.75); pluck_off(a + 1.5, 0.3); schlup(a + 1.75, 0.62, 0.85); hit(a + 1.75, 0.25)
for k, m in enumerate((76, 79, 83)): put(mus, a + 1.95 + 0.09 * k, celesta(m), g=0.16)
# S5: four, three, two, one
a = SH[5]; popfx(a + 0.22, 0.25)
for k, q in enumerate((0.55, 0.95, 1.35)): beep(a + q, 1568, 0.09, 0.16); put(mus, a + q, spooky(44 - k), g=0.14); put(mus, a + q, kick(), g=0.5)
n = int(0.5 * SR); x = np.arange(n) / SR; put(fx, a + 1.75, np.sign(np.sin(2 * np.pi * np.cumsum(900 * np.exp(-x / 0.18)) / SR)) * np.exp(-x / 0.25), g=0.12)
put(mus, a + 1.75, pad([40, 41, 47], 1.0), g=0.12)
n = int(0.62 * SR); x = np.arange(n) / SR; put(fx, a + 2.0, np.sin(2 * np.pi * np.cumsum(150 + 260 * (x / 0.62) ** 2 + 25 * np.sin(2 * np.pi * 31 * x)) / SR) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * (16 + 20 * x) * x))) * np.sin(np.pi * x / 0.62), g=0.24)
# S6: why is it beeping?
a = SH[6]; t = a + 0.05
for k in range(9): beep(t, 1568, 0.06, 0.10); t += 0.22
put(mus, a, pad([40, 46, 52], 1.95), g=0.08); squeak(a + 1.35, 260, 320, 0.45, 0.10); put(mus, a + 1.60, pizz(52), g=0.35); put(mus, a + 1.76, pizz(51), g=0.35)
pluck_off(a + 1.95, 0.5); pluck_off(a + 2.0, 0.5); dive(a + 2.0, 0.65 + 0.34, 1700, 260, 0.20); wind(a + 1.95, 1.0, 0.24, 300, 2600)
# S7: gotcha!
a = SH[7]; hit(a + 0.36, 0.5); boing(a + 0.38, 180, 420, 0.6, 0.30); thump(a + 0.36, 0.6); put(fx, a + 0.36, bp(noise(0.09), 800, 5000) * env(int(0.09 * SR), 0.0005, 0.016), g=0.4)
n = int(1.2 * SR); x = np.arange(n) / SR; put(fx, a + 0.5, np.sin(2 * np.pi * np.cumsum(150 + 30 * np.sin(2 * np.pi * 1.4 * x)) / SR) * (np.sin(2 * np.pi * 22 * x) > 0.6) * np.exp(-x / 0.8), g=0.10)
funk(a + 0.75, SH[8], start=0); wind(a + 0.4, 2.4, 0.12, 300, 1600)
for k, m in enumerate((64, 67, 71, 76)): put(mus, a + 0.42 + 0.075 * k, marimba(m, 0.6), g=0.26)
# S8: can I...?
a = SH[8]
for k, (m, d) in enumerate(((71, 0), (74, 0.32), (79, 0.64), (78, 0.96), (74, 1.28))): put(mus, a + 0.1 + d, celesta(m), g=0.18); put(mus, a + 0.1 + d, pizz(m - 24), g=0.2)
put(mus, a + 0.05, pad([55, 59, 62, 66], 2.0), g=0.09); squeak(a + 1.72, 300, 460, 0.30, 0.05)
put(fx, a + 2.15, tone(1500, 0.07, ((1, 1), (2.6, 0.6)), a=0.0004, d=0.012), g=0.4); shimmer(a + 2.15, a + 2.7, 0.16); hit(a + 2.17, 0.42)
for k, m in enumerate((76, 81, 88)): beep(a + 2.2 + 0.09 * k, hz(m), 0.08, 0.09)
# S9: everybody up the wall
a = SH[9]; funk(a, a + 2.8, up=0, start=0); walk_wall(a + 0.05, a + 3.2, STEP / 150, 0.26); walk_wall(a + 0.6, a + 3.2, 0.125, 0.09)
for k in range(5): squeak(a + 0.1 + 0.45 * k, 800 + 300 * (k % 2), 1100 - 300 * (k % 2), 0.2, 0.05)
n = int(0.5 * SR); x = np.arange(n) / SR; f = 620 + 260 * np.sin(np.pi * x / 0.5); put(fx, a + 1.85, sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 2, 3)) * np.sin(np.pi * x / 0.5) ** 0.7, pan=0.4, g=0.12)
hit(a + 2.8, 0.42)
for k, m in enumerate((52, 59, 64, 71)): put(mus, a + 2.82 + 0.05 * k, marimba(m, 0.7), g=0.22)
finish()
