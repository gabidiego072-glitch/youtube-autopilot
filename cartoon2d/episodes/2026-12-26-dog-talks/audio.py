# Score + sound effects for "What if your dog could TALK?" (times: film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
DUR = [2.35, 2.55, 2.0, 2.6, 1.85, 2.95, 3.25, 2.95, 2.55, 3.5]
import sound; sound.start(sum(DUR)); from sound import *
SH = [sum(DUR[:i]) for i in range(10)]
CLICK, BALL = 1.5, SH[9] + 1.95
def harp(m, d=0.6): return tone(hz(m), d, ((1, 1), (2, 0.8), (3, 0.6), (4, 0.42), (5, 0.3), (7, 0.18)), a=0.001, d=0.16)  # a harpsichord: he insists
def bark(t, f=330, g=0.4):
    n = int(0.17 * SR); tt = np.arange(n) / SR; fr = f * (1 + 0.9 * np.exp(-((tt - 0.045) / 0.03) ** 2)); p = 2 * np.pi * np.cumsum(fr) / SR
    put(fx, t, bp(sum(np.sin(k * p) / k**0.6 for k in range(1, 9)) + 0.6 * noise(0.17)[:n], 350, 3200) * np.sin(np.pi * tt / 0.17) ** 0.7, g=g)
def pant(t0, t1, g=0.12):
    t = t0; k = 0
    while t < t1: n = int(0.12 * SR); put(fx, t, bp(noise(0.12), 900 if k % 2 else 1500, 5200) * np.sin(np.pi * np.arange(n) / n) ** 2, g=g); t += 0.14; k += 1
# a minuet of our own, C major, in three (0.2 s an eighth)
E8 = 0.2; BASS = [48, 47, 45, 43, 41, 40, 43, 48]
MIN = [76, None, 79, 77, 76, 74, 74, None, 79, 77, 76, 74, 72, None, 76, 74, 72, 71, 71, None, 74, 79, None, None, 81, None, 84, 83, 81, 79, 79, None, 84, 83, 81, 79, 77, 76, 74, 71, 72, 74, 72, None, None, 84, None, None]
def minuet(t0, t1, g=1.0, k0=0, up=0):
    k = k0; t = t0
    while t < t1 - 0.04:
        m = MIN[k % 48]
        if k % 6 == 0: put(mus, t, harp(BASS[(k // 6) % 8] + up, 0.9), pan=-0.3, g=0.17 * g); put(mus, t, pizz(BASS[(k // 6) % 8] - 12 + up), g=0.2 * g)
        elif k % 2 == 0: put(mus, t, harp(BASS[(k // 6) % 8] + (12 if k % 6 == 2 else 16) + up, 0.4), pan=-0.3, g=0.07 * g)
        if m: put(mus, t, harp(m + up), pan=0.2, g=0.15 * g); put(mus, t, pizz(m + up), pan=0.2, g=0.05 * g)
        t += E8; k += 1
# S0: an ordinary dog... click
pant(0.1, CLICK - 0.1, 0.13)
for k in range(7): put(mus, 0.05 + k * 0.2, pizz((48, 55, 52, 55, 48, 55, 53)[k]), g=0.24)
beep(CLICK, 900, 0.07, 0.2); beep(CLICK + 0.09, 1350, 0.12, 0.2); ting(CLICK + 0.1, 0.22)
for f, dt in ((150, 0.32), (170, 0.5)): put(fx, CLICK + dt, bp(tone(f, 0.14, tuple((k, 1 / k) for k in range(1, 9)), a=0.01, d=0.05) + 0.2 * noise(0.14), 150, 1500), g=0.3)  # ahem
run_notes(CLICK + 0.3, (60, 64, 67, 72, 76), 0.09, harp, 0.12)
# S1-S2: he is a gentleman
minuet(SH[1], SH[3], 1.0); slide(SH[1] + 0.12, 320, 760, 0.36, 0.1); popfx(SH[1] + 0.5, 0.25)
for k in range(3): put(fx, SH[1] + 1.75 + k * 0.13, tone(1250, 0.2, ((1, 1), (2.7, 0.4)), d=0.05), g=0.1)
n = int(0.45 * SR); put(fx, SH[2] + 1.25, bp(noise(0.45), 700, 3000) * np.abs(np.sin(np.arange(n) / SR * 2 * np.pi * 9)) * 0.7, g=0.12); put(fx, SH[2] + 1.78, tone(1900, 0.35, ((1, 1), (2.7, 0.4)), d=0.08), g=0.09)
# S3: the spy
for k, m in enumerate((40, 43, 46, 45, 40, 43, 46, 49)): put(mus, SH[3] + k * 0.32, pizz(m), g=0.38); put(mus, SH[3] + k * 0.32 + 0.16, marimba(m + 24, 0.2), g=0.06)
crunch(SH[3] + 0.1, 0.12); steps_between(SH[3] + 0.3, SH[3] + 2.4, 0.285, 0.07, 210); put(mus, SH[3], pad([52, 58, 61], 2.6), g=0.12)
put(fx, SH[3] + 2.2, bp(tone(95, 0.35, tuple((k, 1 / k) for k in range(1, 9)), a=0.05, d=0.3), 80, 900), g=0.3)  # grrr
# S4: a good boy
for k, m in enumerate((72, 76, 79, 84, 79, 76, 72)): put(mus, SH[4] + k * 0.26, celesta(m), g=0.14)
put(mus, SH[4], pad([60, 64, 67], 1.9), g=0.14)
t = SH[4] + 0.95
while t < SH[5] - 0.03: bonk(t, 0.13, 260); t += 0.092
pant(SH[4] + 1.1, SH[5], 0.12); slide(SH[4] + 0.95, 380, 900, 0.5, 0.08)
# S5: the tail
minuet(SH[5], SH[5] + 1.25, 1.0, 24)
t = SH[5]
while t < SH[6] - 0.05: put(fx, t, bp(noise(0.08), 200, 1600) * env(int(0.08 * SR), 0.002, 0.02), g=0.16 if t < SH[5] + 1 else 0.28); t += 0.116
slide(SH[5] + 1.0, 900, 300, 0.45, 0.08)
for k in range(5):
    a = SH[5] + 1.35 + k * 0.24; bonk(a, 0.25, 520 + 60 * k); slide(a, 1300 - 90 * k, 500, 0.3, 0.05)
    b = a + 0.72
    if b < SH[6] + 0.4:
        for q in range(4): put(fx, b + 0.03 * q, tone(1900 + 700 * rng.random(), 0.25, ((1, 1), (2.76, 0.5), (5.4, 0.3)), a=0.0005, d=0.05), pan=rng.uniform(-0.5, 0.5), g=0.11)
        thump(b, 0.2)
for k, m in enumerate((67, 66, 65, 64, 63, 62)): put(mus, SH[5] + 1.35 + k * 0.24, pizz(m), g=0.28)
# S6: the list
n = int(1.8 * SR); put(fx, SH[6] + 0.35, bp(noise(1.8), 2200, 9000) * (0.5 + 0.5 * np.abs(np.sin(np.arange(n) / SR * 2 * np.pi * 15))) * np.linspace(1, 0.2, n), g=0.14)
run_notes(SH[6] + 0.35, [84 - k for k in range(24)], 0.075, harp, 0.11); hit(SH[6] + 0.3, 0.3); put(mus, SH[6] + 0.3, pad([45, 51, 54, 60], 2.6), g=0.24)
for k in range(8): squeak(SH[6] + 1.3 + k * 0.23, 420, 520, 0.12, 0.035)
for k, m in enumerate((45, 44, 43, 42)): put(mus, SH[6] + 2.2 + k * 0.25, pizz(m), g=0.35)
# S7: exhibit A
bonk(SH[7] + 0.45, 0.35, 300); thump(SH[7] + 0.45, 0.4); put(mus, SH[7] + 0.45, pad([43, 50, 55, 59], 1.0), g=0.26)
for k in range(2): put(fx, SH[7] + 0.9 + 0.25 * k, tone(1500, 0.1, d=0.02), g=0.12)
scratch(SH[7] + 1.42, 0.2); put(mus, SH[7] + 1.55, spooky(40), g=0.32); popfx(SH[7] + 1.55, 0.3); put(mus, SH[7] + 2.15, pizz(41), g=0.35); put(mus, SH[7] + 2.4, pizz(40), g=0.4)
# S8: everybody wants one
poof(SH[8], 0.25)
for k, m in enumerate((72, 75, 78, 81)): put(mus, SH[8] + 0.05 + 0.1 * k, harp(m), g=0.17); put(mus, SH[8] + 0.05 + 0.1 * k, harp(m - 12), g=0.12)
t = SH[8] + 0.25; k = 0
while t < SH[9] - 0.05:  # they all complain at once
    f = (520, 1500, 1150, 760)[k % 4] * (0.85 + 0.35 * rng.random()); n = int(0.1 * SR); tt = np.arange(n) / SR
    put(fx, t, bp(np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.3 * np.sin(np.pi * tt / 0.1))) / SR)), f * 0.8, 4200) * np.sin(np.pi * tt / 0.1), pan=(0.5, 0.2, 0.7, 0.4)[k % 4], g=0.085); t += 0.072; k += 1
for k in range(9): put(mus, SH[8] + 0.45 + 0.23 * k, pizz((48, 54, 51, 57)[k % 4]), g=0.3)
flap = [put(fx, SH[8] + 0.2 + k * 0.08, bp(noise(0.05), 300, 2200) * env(int(0.05 * SR), 0.004, 0.015), pan=0.4, g=0.14) for k in range(28)]
# S9: the question... and a ball
minuet(SH[9], BALL + 0.05, 1.1)
scratch(BALL + 0.04, 0.24)
q = 0.0
for k in range(3): boing(BALL + 0.02 + 0.604 * k, 210, 460, 0.3, 0.32 - 0.05 * k); thump(BALL + 0.02 + 0.604 * k, 0.25)
bark(BALL + 0.24, 360, 0.5); bark(BALL + 0.44, 390, 0.55); put(fx, BALL + 0.55, tone(2100, 0.4, ((1, 1), (2.76, 0.5)), a=0.0005, d=0.08), g=0.16)
for k in range(9): step(BALL + 0.74 + k * 0.07, 0.16, 210)
wind(BALL + 0.72, 0.6, 0.22, 500, 5000); poof(BALL + 0.74, 0.3); bark(BALL + 0.86, 380, 0.4); bark(BALL + 1.06, 390, 0.28); bark(BALL + 1.24, 390, 0.18)
for k, m in enumerate((72, 76, 79, 84, 88, 91)): put(mus, BALL + 0.72 + 0.09 * k, harp(m), g=0.17); put(mus, BALL + 0.72 + 0.09 * k, pizz(m - 24), g=0.2)
finish()
