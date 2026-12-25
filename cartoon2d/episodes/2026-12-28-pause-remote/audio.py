# Score + sound effects for "What if you could PAUSE the whole world?" (times: film.js). A little café waltz: accordion and
# double bass. When Max clicks, the record slows down and stops: only a clock is left. x8 plays the same waltz like a mouse.
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
DUR = [3.0, 2.3, 3.7, 2.1, 2.5, 3.0, 3.0, 2.5, 2.7, 3.4]
import sound; sound.start(sum(DUR)); from sound import *
SH = [sum(DUR[:i]) for i in range(10)]
C0, P3, D5, S7, C9 = 1.62, SH[3] + 1.1, SH[5] + 1.55, SH[7] + 1.62, SH[9] + 0.62
def accordion(m, d):  # two reeds a little apart
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    s = sum(np.sin(2 * np.pi * f * k * q * t + k) / k**0.9 for k in (1, 2, 3, 4, 5, 6) for q in (1, 1.0055))
    return s / 5 * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.05) * (1 + 0.10 * np.sin(2 * np.pi * 5.6 * t))
MELW = [(76, 1), (79, 1), (84, 1), (83, 2), (79, 1), (77, 1), (81, 1), (86, 1), (84, 3), (81, 1), (84, 1), (88, 1), (86, 2), (81, 1), (79, 1), (77, 1), (74, 1), (72, 3)]
CHW = [(48, (60, 64, 67)), (43, (59, 62, 67)), (41, (60, 65, 69)), (48, (60, 64, 67)), (45, (60, 64, 69)), (50, (60, 65, 69)), (43, (59, 62, 65)), (48, (60, 64, 67))]
def waltz(t0, t1, b=0.27, up=0, g=1.0, start=0):  # t0..t1 seconds, b = one beat
    t, k = t0, start * 3
    while t < t1 - 0.02:
        r, ch = CHW[(k // 3) % 8]
        if k % 3 == 0: put(mus, t, pizz(r + up), g=0.42 * g)
        else:
            for m in ch: put(mus, t, accordion(m + up, min(b * 0.45, max(0.04, t1 - t))), pan=-0.3, g=0.050 * g)
        t += b; k += 1
    q = sum(d for _, d in MELW); acc = 0; pos = start * 3; t = t0
    seq = MELW * 6; i = 0
    while acc < pos: acc += seq[i][1]; i += 1
    while t < t1 - 0.02:
        m, d = seq[i]; L = min(d * b * 0.94, t1 - t)
        if L > 0.05: put(mus, t, accordion(m + up, L), pan=0.25, g=0.085 * g)
        t += d * b; i += 1
def stop(t, up=0, g=1.0):  # the record loses its speed
    d = 0.62; n = int(d * SR); x = np.arange(n) / SR; sp = np.clip(1 - x / d, 0, 1) ** 1.3
    s = sum(np.sin(2 * np.pi * np.cumsum(hz(m + up) * k * sp) / SR) / k for m in (48, 60, 64, 67, 76) for k in (1, 2, 3)); put(mus, t, s / 6 * (0.3 + 0.7 * sp) * np.minimum(1, (d - x) / 0.05), g=0.3 * g)
def go(t, up=0):
    d = 0.32; n = int(d * SR); x = np.arange(n) / SR; sp = np.clip(x / d, 0, 1) ** 0.8
    s = sum(np.sin(2 * np.pi * np.cumsum(hz(m + up) * k * sp) / SR) / k for m in (48, 60, 64, 67) for k in (1, 2, 3)); put(mus, t, s / 6 * np.minimum(1, x / 0.03) * np.minimum(1, (d - x) / 0.03), g=0.22)
def click(t, g=0.5):  # the big button
    n = int(0.05 * SR); x = np.arange(n) / SR
    for q, a in ((0, 1), (0.07, 0.6)): put(fx, t + q, (np.sin(2 * np.pi * 1900 * x) + 0.6 * rng.standard_normal(n)) * np.exp(-x / 0.006), g=g * a * 0.8)
    beep(t + 0.02, 1320, 0.10, 0.10); beep(t + 0.12, 880, 0.14, 0.10)
def clock(t0, t1):  # the only thing that still moves
    k = 0; t = t0
    while t < t1: put(fx, t, tone((2100, 1650)[k % 2], 0.05, ((1, 1), (2.7, 0.5)), a=0.0005, d=0.009), pan=(-0.3, 0.3)[k % 2], g=0.16); t += 0.5; k += 1
def cave(t, d, g=0.09): put(mus, t, pad([52, 59, 66], d), g=g)
def flap(t, d, g=0.10):
    k = 0
    while k * 0.09 < d: put(fx, t + k * 0.09, bp(noise(0.07), 300, 1700) * env(int(0.07 * SR), 0.015, 0.02), pan=0.3, g=g); k += 1
def china(t, g=0.2, f=2600):
    for r in (1, 1.32, 2.1): put(fx, t, tone(f * r, 0.22, ((1, 1),), a=0.0006, d=0.05), pan=rng.uniform(-0.4, 0.4), g=g / 3)
# S0: a normal afternoon... the trip... CLICK
waltz(0.0, C0); steps_between(0.05, 0.9, 0.13, 0.09, 190)
for k in range(7): china(0.1 + 0.12 * k, 0.09, 2300 + 200 * (k % 3))
squeak(0.93, 500, 900, 0.10, 0.10); slide(0.95, 420, 1100, 0.6, 0.12); flap(0.95, 0.6, 0.18)
for k in range(5): china(1.0 + 0.1 * k, 0.22, 2000 + 300 * k)
click(C0); hit(C0, 0.4); stop(C0); wind(C0 + 0.02, 0.5, 0.18, 300, 2600)
cave(2.1, SH[3] + 1.1 - 2.1, 0.10); clock(2.4, P3 - 0.05)
# S1: poke
popfx(SH[1] + 0.62, 0.3); boing(SH[1] + 0.64, 420, 760, 0.35, 0.16)
for k in range(9): put(fx, SH[1] + 0.75 + 0.09 * k * (1 + 0.09 * k), tone(1300 - 40 * k, 0.04, ((1, 1), (2.4, 0.4)), a=0.001, d=0.012), pan=0.4, g=0.10 * (1 - k / 12))
# S2: up the plates, and every cake finds a place
for k, h in enumerate((0.12, 0.42, 0.72)): whoosh_t = SH[2] + h; put(fx, whoosh_t, whoosh(0.24, 500, 2400), pan=-0.4, g=0.10); china(whoosh_t + 0.24, 0.36, 1900 + 350 * k); put(mus, whoosh_t + 0.24, celesta(72 + 4 * k), g=0.18)
n = int(0.75 * SR); x = np.arange(n) / SR; put(fx, SH[2] + 0.5, bp(noise(0.75), 180, 900) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (14 + 8 * x) * x))) * np.sin(np.pi * x / 0.75), g=0.16); thump(SH[2] + 1.25, 0.3)
for q in range(6): a = SH[2] + 1.72 + 0.24 * q; put(fx, a, whoosh(0.2, 600, 3200), pan=-0.5 + 0.2 * q, g=0.12); popfx(a + 0.24, 0.26); china(a + 0.24, 0.26, 2100 + 150 * q); put(mus, a + 0.24, marimba((60, 64, 67, 72, 76, 79)[q], 0.4), g=0.24)
# S3: and... PLAY
for k in range(3): put(mus, SH[3] + 0.55 + 0.16 * k, pizz(55 + 2 * k), g=0.24)
click(P3); go(P3); shimmer(P3, P3 + 0.6, 0.12); waltz(P3 + 0.3, SH[5] + 0.7, start=3); flap(P3, 0.8, 0.12)
for k in range(9): china(P3 + 0.1 + 0.105 * k, 0.24 * (1 - k / 11), 1900 + 260 * (k % 4))
squeak(P3 + 0.12, 300, 520, 0.4, 0.07)
# S4: ta-da
ting(SH[4] + 1.75, 0.3); shimmer(SH[4] + 1.7, SH[4] + 2.4, 0.12)
for k in range(11): put(fx, SH[4] + 1.72 + 0.075 * k + rng.uniform(-0.01, 0.01), bp(noise(0.05), 900, 4200) * env(int(0.05 * SR), 0.001, 0.012), pan=rng.uniform(-0.7, 0), g=0.22)
# S5: the high five, and the fall
hit(SH[5] + 0.7, 0.42); put(fx, SH[5] + 0.7, bp(noise(0.08), 900, 5000) * env(int(0.08 * SR), 0.0005, 0.015), g=0.5); slide(SH[5] + 0.72, 380, 1250, 0.4, 0.11); slide(SH[5] + 1.12, 1250, 260, 0.43, 0.13)
for a, g in ((D5, 0.5), (D5 + 0.4, 0.3), (D5 + 0.62, 0.2)): thump(a, g * 0.8); bonk(a, g * 0.6, 520)
for k in range(4): put(mus, SH[5] + 0.75 + 0.2 * k, spooky(43 + k), g=0.12)
click(D5 + 0.62, 0.6)
# S6-S7: x8
F0 = D5 + 0.62
n = int((S7 - F0) * SR); x = np.arange(n) / SR; put(fx, F0, np.sin(2 * np.pi * np.cumsum(900 + 500 * np.abs(np.sin(2 * np.pi * 7 * x))) / SR) * 0.3 * np.minimum(1, x / 0.05), g=0.05)
waltz(F0, S7, b=0.0675, up=19, g=0.85)
for k in range(12): t = SH[6] + 0.23 * k; put(fx, t, whoosh(0.22, 700, 5200), pan=-0.8 + 1.6 * (k % 2), g=0.20)
steps_between(F0, S7, 0.045, 0.10, 260); flap(SH[6], 2.9, 0.06)
for k in range(16): china(SH[6] + 0.1 + 0.17 * k, 0.12, 2400 + 300 * (k % 4))
for k in range(9): squeak(SH[7] + 0.05 + 0.13 * k, 900 + 80 * k, 1500, 0.06, 0.08)
put(fx, SH[7] + 1.12, whoosh(0.5, 300, 2600), g=0.26); squeak(SH[7] + 1.12, 400, 800, 0.4, 0.06)
click(S7, 0.6); thump(S7, 0.6); stop(S7, 7, 1.1); hit(S7 + 0.02, 0.3); thump(S7 + 0.14, 0.4); china(S7 + 0.2, 0.3)
for k in range(5): put(mus, S7 + 0.35 + 0.11 * k, celesta((88, 91, 95, 91, 88)[k]), pan=0.5, g=0.08)
# S8: evening. The waltz comes back, very soft... and something walks on tiptoe
waltz(SH[8] + 0.05, SH[8] + 1.75, b=0.34, g=0.62)
for k in range(7): put(mus, SH[8] + 0.4 + 0.24 * k, pizz((40, 41, 43, 41, 40, 39, 40)[k]), pan=0.6, g=0.24); step(SH[8] + 0.4 + 0.24 * k, 0.09, 420)
n = int(0.5 * SR); x = np.arange(n) / SR; coo = np.sin(2 * np.pi * np.cumsum(300 + 60 * np.sin(2 * np.pi * 2 * x)) / SR) * np.sin(np.pi * x / 0.5) ** 0.7 * (0.75 + 0.25 * np.sin(2 * np.pi * 24 * x))
put(fx, SH[8] + 2.08, coo, pan=0.5, g=0.16); bonk(SH[8] + 1.92, 0.2, 700)
# S9: CLICK. Only the clock, and somebody who has all the cake for himself
steps_between(SH[9], C9, 0.11, 0.14, 180); click(C9, 0.6); hit(C9, 0.42); stop(C9, 0, 0.8); cave(C9 + 0.5, 2.2, 0.10); clock(C9 + 0.45, SH[9] + 3.3)
put(fx, SH[9] + 1.0, coo, pan=0.2, g=0.2); ting(SH[9] + 1.12, 0.16); put(fx, SH[9] + 1.3, whoosh(0.32, 400, 2000), pan=-0.5, g=0.12); china(SH[9] + 1.62, 0.3)
for k in range(3): chomp(SH[9] + 1.9 + 0.455 * k, 0.24); bonk(SH[9] + 1.88 + 0.455 * k, 0.14, 900)
for k, m in enumerate((60, 64, 67, 72)): put(mus, SH[9] + 2.35 + 0.2 * k, pizz(m), g=0.2)
finish()
