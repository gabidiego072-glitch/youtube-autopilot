# Score + sound effects for "What if you could RIDE a firework?" (times: film.js). A snare that will not wait, brass for the launch,
# a hush at the top of the world and then every firework in the book; the last chord is midnight.
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
DUR = [2.7, 2.8, 2.0, 2.4, 2.7, 2.6, 2.9, 2.6, 2.4, 3.2]
import sound; sound.start(sum(DUR)); from sound import *
SH = [sum(DUR[:i]) for i in range(10)]
B = 60 / 132
def snr(d=0.1): return bp(noise(d), 1200, 8000) * env(int(d * SR), 0.0008, 0.03)
def horn(ms, d, br=5):
    n = int(d * SR); t = np.arange(n) / SR; a = np.minimum(1, t / 0.035) * np.minimum(1, (d - t) / 0.06); s = np.zeros(n)
    for m in ms:
        f = hz(m) * (1 + 0.003 * np.sin(2 * np.pi * 5.2 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
        for k in range(1, 9): s += np.sin(ph * k + m) / k ** 1.15 * np.exp(-((k - 1) / br) ** 2 * (1.4 - a))
    return s * a / (1.7 * len(ms))
def bass(m, d=0.3): n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * hz(m) * t) + 0.45 * np.sin(4 * np.pi * hz(m) * t)) * np.minimum(1, t / 0.006) * np.exp(-t / 0.2) * np.minimum(1, (d - t) / 0.03)
def bang(t, g=0.7, size=1.0, pan=0.0, crackle=1.0):  # a firework far away: a thump, its echo over the river and the crackle
    d = 1.4 * size; n = int(d * SR); x = np.arange(n) / SR
    put(fx, t, (np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-x / 0.05)) / SR) * np.exp(-x / (0.22 * size)) + 0.8 * lp(noise(d), 900) * 2.4 * np.exp(-x / 0.09)), pan=pan, g=g)
    put(fx, t + 0.21, lp(noise(d), 420) * 3 * np.exp(-x / 0.3), pan=-pan, g=g * 0.25)
    if crackle:
        r = np.random.default_rng(int(t * 1000) + 1)
        for q in np.sort(r.random(int(26 * crackle))) ** 0.8: put(fx, t + 0.18 + 0.95 * size * q, bp(noise(0.02), 1800, 9500) * env(int(0.02 * SR), 0.0004, 0.004), pan=np.clip(pan + r.uniform(-0.6, 0.6), -1, 1), g=g * 0.34 * (1 - 0.75 * q) * r.uniform(0.3, 1))
def whistle(t, d=0.6, g=0.08, f0=700, f1=2300, pan=0): n = int(d * SR); x = np.arange(n) / SR; f = f0 + (f1 - f0) * (x / d) ** 0.6; put(fx, t, np.sin(2 * np.pi * np.cumsum(f * (1 + 0.012 * np.sin(2 * np.pi * 17 * x))) / SR) * np.sin(np.pi * x / d) ** 0.7, pan=pan, g=g)
def jet(t, d, g=0.4, fin=0.1): n = int(d * SR); x = np.arange(n) / SR; put(fx, t, (lp(noise(d), 600) * 2.1 + 0.55 * bp(noise(d), 900, 7000)) * np.minimum(1, x / 0.05) * np.minimum(1, (d - x) / fin) * (0.8 + 0.2 * np.sin(2 * np.pi * 19 * x)), g=g)
CH = ((45, (69, 73, 76)), (42, (69, 73, 78)), (50, (69, 74, 78)), (52, (68, 71, 76)))
def march(t0, t1, g=1.0, start=0, brass=True, b=B):
    k = start * 2; t = t0
    while t < t1 - 0.03:
        r, c = CH[(k // 8) % 4]; left = t1 - t
        if k % 2 == 0: put(mus, t, bass(r if k % 4 == 0 else r + 7, min(0.32, left)), g=0.34 * g)
        for q in ((0, 0.10), (0.25, 0.045), (0.5, 0.06), (0.75, 0.045)) if k % 4 != 2 else ((0, 0.16), (0.5, 0.07)): put(mus, t + q[0] * b / 2, snr(0.07), pan=0.25, g=q[1] * 1.6 * g)
        if k % 2 == 1:
            for j, m in enumerate(c): put(mus, t + 0.008 * j, pizz(m - 12), pan=-0.3 + 0.2 * j, g=0.17 * g)
        if brass and k % 8 in (0, 3, 6): put(mus, t, horn(c, min(b * (1.1 if k % 8 != 6 else 0.8), left)), pan=0.1, g=0.17 * g)
        k += 1; t += b / 2
TUNE = ((0, 81, 1), (1, 85, .5), (1.5, 88, 1.5), (3, 85, 1), (4, 86, 1), (5, 85, .5), (5.5, 81, 1.5), (8, 86, 1), (9, 90, .5), (9.5, 88, 1.5), (11, 86, 1), (12, 85, 1), (13, 83, .5), (13.5, 88, 2))
def tune(t0, t1, start=0, g=0.2, inst=celesta, b=B):
    for rep in range(3):
        for q, m, d in TUNE:
            a = t0 + (q - start + 16 * rep) * b
            if t0 - 0.01 <= a < t1 - 0.1: put(mus, a, inst(m), pan=0.25, g=g)
# S0: by the river
march(0.0, 2.7, brass=False); tune(0.0, 2.7); whistle(0.0, 0.3, 0.05); bang(0.30, 0.42, 0.9, 0.5); whistle(0.95, 0.35, 0.05); bang(1.30, 0.42, 0.9, -0.5); bang(1.95, 0.34, 0.7, 0.2)
# S1: helmets
a = SH[1]; march(a, a + 1.42, start=6, brass=False, g=0.8)
for q in (0.25, 0.60): slide(a + q, 1500, 500, 0.28, 0.07); bonk(a + q + 0.30, 0.5, 300 if q < 0.5 else 250); boing(a + q + 0.31, 300, 420, 0.22, 0.10)
ting(a + 1.42, 0.28)
for k, m in enumerate((57, 57, 57)): put(mus, a + 1.44 + 0.42 * k, pizz(m), g=0.32)
bang(a + 1.7, 0.2, 0.8, 0.5, 0.5)
# S2: three, two, one
a = SH[2]; n = int(1.35 * SR); roll = bp(noise(1.35), 1000, 7500) * (0.55 + 0.45 * np.abs(np.sin(np.pi * 15 * np.arange(n) / SR))) * np.linspace(0.15, 1, n) ** 1.6; put(mus, a, roll, g=0.16)
for q, f in ((0.58, 660), (0.86, 660), (1.14, 1320)): beep(a + q, f, 0.16 if f < 700 else 0.30, 0.16); put(mus, a + q, bass(45, 0.2), g=0.4)
crunch(a + 1.30); thump(a + 1.32, 0.5); hit(a + 1.42, 0.5); jet(a + 1.40, 0.6, 0.6); whistle(a + 1.42, 0.58, 0.10, 500, 1500); rumble(a + 1.4, 0.6, 0.6, 30, 140)
# S3: over the world
a = SH[3]; jet(a, 2.4, 0.34, 0.5); whistle(a, 2.2, 0.05, 1500, 2600); put(mus, a, horn((57, 64, 69, 73), 1.0), g=0.30); put(mus, a + 1.0, horn((62, 66, 69, 74), 0.65), g=0.30); put(mus, a + 1.65, horn((64, 68, 71, 76), 0.75), g=0.32); march(a, SH[4], brass=False, g=0.8)
for k, m in enumerate((69, 73, 76, 81, 85, 88, 93)): put(mus, a + 0.05 + 0.09 * k, celesta(m), pan=0.3, g=0.17)
put(mus, a, bp(noise(1.6), 3500, 14000) * env(int(1.6 * SR), 0.002, 0.5), g=0.22)
# S4: wait...
a = SH[4]; n = int(0.7 * SR); x = np.arange(n) / SR; put(fx, a, (lp(noise(0.7), 600) * 2) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (9 - 8 * x) * x))) * (1 - x / 0.7), g=0.3); slide(a + 0.1, 900, 260, 0.6, 0.08); put(mus, a, pad((57, 64, 71), 1.8), g=0.12); wind(a, 2.4, 0.12, 300, 1500)
for q in (0.35, 0.85, 1.35): put(mus, a + q, pizz(57), g=0.3)
t = 1.0; gap = 0.30
while t < 2.62: beep(a + t, 1100 + 260 * (t - 1), 0.05, 0.09); t += gap; gap = max(0.055, gap * 0.84)
n = int(0.75 * SR); x = np.arange(n) / SR; put(fx, a + 1.95, bp(noise(0.75), 700, 6000) * (x / 0.75) ** 2, g=0.42); slide(a + 1.95, 200, 1400, 0.75, 0.10)
# S5: boom
a = SH[5]; bang(a + 0.12, 1.0, 1.7, 0, 1.8); put(fx, a + 0.12, lp(noise(1.6), 160) * 5 * env(int(1.6 * SR), 0.002, 0.45), g=0.6); slide(a + 0.3, 1200, 380, 0.85, 0.08); bang(a + 0.47, 0.5, 1.0, -0.6); bang(a + 0.72, 0.5, 1.0, 0.6); bang(a + 1.07, 0.42, 0.9, 0); bang(a + 1.47, 0.34, 0.9, -0.6); bang(a + 1.82, 0.34, 0.9, 0.6)
put(fx, a + 1.25, whoosh(0.35, 250, 2600), g=0.5); poof(a + 1.40, 0.4); boing(a + 1.42, 300, 500, 0.3, 0.10)
put(mus, a + 1.3, pad((57, 64, 69, 73), 1.3), g=0.18)
for k, m in enumerate((81, 85, 88)): put(mus, a + 1.5 + 0.16 * k, celesta(m), g=0.22)
# S6: that's us
a = SH[6]; put(mus, a, pad((62, 66, 69, 74), 1.5), g=0.2); put(mus, a + 1.45, pad((64, 68, 71, 76), 1.4), g=0.2); bang(a + 0.15, 0.4, 1.0, -0.5, 0.8); shimmer(a + 0.15, a + 0.9, 0.12); bang(a + 0.50, 0.4, 1.0, 0.5, 0.8); shimmer(a + 0.5, a + 1.3, 0.12); tune(a + 0.1, SH[7], g=0.2, start=8, b=B * 1.1); wind(a, 2.8, 0.10, 300, 1300)
# S7: her turn
a = SH[7]; march(a, a + 1.72, start=8, g=0.9); bang(a + 0.3, 0.24, 0.8, -0.6, 0.6); hit(a + 1.72, 0.45); jet(a + 1.70, 0.9, 0.55, 0.4); whistle(a + 1.72, 0.85, 0.10, 500, 2200); rumble(a + 1.7, 0.8, 0.5, 30, 140)
# S8: midnight
a = SH[8]; bang(a + 0.05, 0.75, 1.3, 0, 1.2); bang(a + 0.70, 0.55, 1.1, 0, 1.2)
for q, m in ((0.0, 57), (0.62, 57), (1.24, 57), (1.86, 57)): put(mus, a + q, bell(m), g=0.20)
put(mus, a + 0.70, horn((57, 64, 69, 73, 76), 0.8), g=0.36); put(mus, a + 1.55, horn((62, 66, 69, 74, 78), 0.8), g=0.34); march(a + 0.70, SH[9], start=0, brass=False, g=0.9)
for q, p in ((0.8, -0.6), (1.05, 0.6), (1.4, 0), (1.55, -0.5), (1.75, 0.5)): bang(a + q, 0.30, 0.9, p, 0.8)
popfx(a + 0.75, 0.4)
# S9: and yours?
a = SH[9]; n = int(3.1 * SR); r = rng.random(n); put(fx, a, bp((r > 0.9982) * rng.uniform(-1, 1, n) * 9, 2500, 12000) + 0.12 * bp(noise(3.1), 4000, 12000), pan=0.2, g=0.32)
put(mus, a, pad((57, 61, 64, 69), 3.0), g=0.16); slide(a + 0.45, 500, 1200, 0.9, 0.05); slide(a + 1.35, 1200, 700, 0.4, 0.05); ting(a + 1.87, 0.35)
bang(a + 0.5, 0.2, 0.9, -0.6, 0.6); bang(a + 1.5, 0.2, 0.9, 0.6, 0.6); bang(a + 2.2, 0.18, 0.9, -0.5, 0.5); tune(a + 0.1, a + 2.4, g=0.16)
for k, m in enumerate((57, 64, 69, 73, 81)): put(mus, a + 2.62 + 0.04 * k, pizz(m), g=0.3)
put(mus, a + 2.62, horn((57, 64, 69, 73), 0.5), g=0.26); hit(a + 2.62, 0.3)
finish()
