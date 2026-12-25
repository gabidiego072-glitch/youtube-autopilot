# Score + sound effects for "What if your ECHO answered back?" (times: film.js). The tune is a question with an answer:
# a banjo says it on the left, and the canyon repeats it on the right... and sometimes changes the ending.
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
DUR = [2.45, 1.95, 2.6, 2.1, 3.0, 3.4, 3.4, 1.95, 3.7, 3.3]
import sound; sound.start(sum(DUR)); from sound import *
SH = [sum(DUR[:i]) for i in range(10)]
def banjo(m, d=0.5): return tone(hz(m), d, ((1, 1), (2, 0.9), (3, 0.75), (4, 0.5), (5, 0.4), (6, 0.22), (8, 0.15)), a=0.0008, d=0.11)
def far(x, k=0.55): return bp(x, 60, 2600) * k
def say(t, notes, g=0.17, gap=0.16, wrong=0):  # the phrase, and its echo 4 notes later
    for k, m in enumerate(notes):
        if m: put(mus, t + k * gap, banjo(m), pan=-0.4, g=g)
    for k, m in enumerate(notes):
        if m: put(mus, t + (len(notes) + k) * gap, far(banjo(m + (wrong if k == len(notes) - 1 else 0))), pan=0.6, g=g)
def echoes(t, f, n=4, g=0.16):  # a shout that bounces between the walls
    for k in range(n): put(fx, t + 0.2 * k, bp(tone(f, 0.24, tuple((q, 1 / q) for q in range(1, 9)), a=0.02, d=0.12), 200, 2600 / (1 + 0.6 * k)), pan=(-0.2, 0.6, -0.6, 0.4)[k % 4], g=g * 0.55**k)
def boom(t0, t1, g=0.3):
    n = int((t1 - t0) * SR); w = lp(noise(t1 - t0), 90); put(fx, t0, w / (np.abs(w).max() + 1e-9) * np.sin(np.pi * np.arange(n) / n) ** 0.6, g=g)
# S0-S1: hello?
wind(0, SH[2], 0.07, 250, 900)
say(0.05, (67, 71, 74, 76)); say(0.05 + 1.28, (74, 72, 71, 67), wrong=-1)
for k in range(8): put(mus, 0.05 + 0.32 * k, pizz((43, 50, 43, 50, 43, 50, 42, 49)[k]), g=0.26)
for q, f in ((0.2, 330), (1.05, 330)): echoes(q, f, 4, 0.13)
squeak(0.78, 380, 620, 0.12, 0.06)
hit(SH[1] + 0.28, 0.3); echoes(SH[1] + 0.35, 420, 6, 0.24)
for k, m in enumerate((62, 60, 57, 55)): put(mus, SH[1] + 1.02 + 0.2 * k, pizz(m), g=0.18)
# S2: he answers
boing(SH[2] + 0.02, 180, 520, 0.4, 0.3); shimmer(SH[2] + 0.05, SH[2] + 0.55, 0.1); popfx(SH[2] + 0.12, 0.3)
slide(SH[2] + 0.32, 700, 180, 0.3, 0.12); thump(SH[2] + 0.62, 0.45); poof(SH[2] + 0.62, 0.2)
for k, m in enumerate((55, 58, 57, 54, 55, 58, 61, 55)): put(mus, SH[2] + 0.72 + 0.23 * k, pizz(m), g=0.3); put(mus, SH[2] + 0.83 + 0.23 * k, marimba(m + 12, 0.2), pan=0.4, g=0.08)
# S3-S4: the dance-off, two bars each (0.2856 s a beat follows her steps)
B = 0.2856
def dance(t0, n, up=0, g=1.0, pan=0.0):
    for k in range(n):
        t = t0 + k * B; m = (43, 50, 48, 50)[k % 4] + up
        put(mus, t, pizz(m), g=0.36 * g); thump(t, 0.22 * g)
        if k % 2: put(mus, t, hp(noise(0.06), 1500) * env(int(0.06 * SR), 0.001, 0.018), g=0.2 * g)
        for q, mm in enumerate(((79, 83), (86, 83), (84, 81), (79, 78))[k % 4]): put(mus, t + q * B / 2, banjo(mm + up), pan=pan, g=0.16 * g)
dance(SH[3], 7, 0, 1.0, -0.2); echoes(SH[3] + 0.5, 520, 3, 0.09)
slide(SH[4], 300, 900, 0.4, 0.12); wind(SH[4], 0.42, 0.2, 600, 3000); thump(SH[4] + 0.42, 0.4); ting(SH[4] + 0.44, 0.25)
dance(SH[4] + 0.5, 4, 2, 1.1, 0.3); wind(SH[4] + 1.5, 0.7, 0.24, 700, 4000); shimmer(SH[4] + 1.5, SH[4] + 2.3, 0.12); hit(SH[4] + 2.2, 0.35); put(mus, SH[4] + 2.2, pad([57, 61, 64, 69], 0.8), g=0.25)
for k in range(5): step(SH[4] + 2.25 + 0.14 * k, 0.12, 160)
for k, m in enumerate((81, 85, 88, 93)): put(mus, SH[4] + 1.64 + 0.12 * k, celesta(m), g=0.14)
# S5: they climb out
for k, m in enumerate((40, 43, 46, 40, 43, 46, 49, 40, 43, 46, 49, 52)): put(mus, SH[5] + 0.27 * k, pizz(m), g=0.42); put(mus, SH[5] + 0.27 * k + 0.135, banjo(m + 24), pan=0.5 * (-1) ** k, g=0.1)
put(mus, SH[5], pad([52, 55, 58, 64], 3.3), g=0.16)
for k, t0 in enumerate((0.1, 0.35, 0.62, 0.9, 1.2, 1.45)):
    a = SH[5] + t0; p = (0.3, -0.6, 0, 0.7, -0.8, 0.2)[k]; crunch(a + 0.1, 0.15); put(fx, a + 0.5, bp(noise(0.45), 500, 2600) * np.sin(np.pi * np.arange(int(0.45 * SR)) / int(0.45 * SR)), pan=p, g=0.12)
    boing(a + 0.5, 260 + 40 * k, 560, 0.25, 0.12); thump(a + 0.95, 0.24); popfx(a + 0.95, 0.16)
    n = int(0.09 * SR); f = 480 + 110 * k  # they giggle
    for q in range(5): put(fx, a + 1.0 + q * 0.12, tone(f * (1.12 if q % 2 else 1), 0.09, ((1, 1), (2, 0.5), (3, 0.3)), a=0.01, d=0.03), pan=p, g=0.05)
# S6: shhh. Something under the mountain is breathing
scratch(SH[6] + 0.02, 0.18); steps_between(SH[6], SH[6] + 0.42, 0.07, 0.13, 170); squeak(SH[6] + 0.38, 900, 500, 0.12, 0.06)
sh = bp(noise(0.7), 2500, 8000); put(fx, SH[6] + 0.5, sh * np.sin(np.pi * np.arange(len(sh)) / len(sh)) ** 0.6, g=0.1)
for a in (0.55, 2.25):  # a snore the size of a canyon
    n = int(1.3 * SR); tt = np.arange(n) / SR; w = lp(noise(1.3), 240) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 21 * tt))); put(fx, SH[6] + a, w / np.abs(w).max() * np.sin(np.pi * tt / 1.3), g=0.26); whl = tone(620, 0.5, ((1, 1),), a=0.12, d=0.4); put(fx, SH[6] + a + 1.2, lp(whl, 1500), g=0.05)
for k in range(7): put(mus, SH[6] + 0.6 + 0.4 * k, pizz((36, 36, 39, 36, 41, 40, 39)[k]), g=0.3); put(mus, SH[6] + 0.8 + 0.4 * k, celesta((75, 74, 72, 71, 72, 74, 75)[k]), g=0.06)
# S7: WHAT BIG ONE?!
hit(SH[7] + 0.33, 0.5); boom(SH[7] + 0.33, SH[7] + 1.3, 0.35); echoes(SH[7] + 0.45, 360, 7, 0.26); wind(SH[7] + 0.35, 0.8, 0.3, 400, 4000)
for a in (1.4, 1.5): thump(SH[7] + a, 0.35); put(fx, SH[7] + a, bp(noise(0.12), 300, 1800) * env(int(0.12 * SR), 0.002, 0.03), g=0.3)  # two stone eyelids
put(mus, SH[7] + 1.42, spooky(38), g=0.4)
# S8: he is a sweetheart
boom(SH[8], SH[8] + 1.1, 0.5)
for k in range(9): put(fx, SH[8] + 0.05 + 0.1 * k, bp(noise(0.1), 200 + 90 * k, 2200) * env(int(0.1 * SR), 0.001, 0.02), pan=rng.uniform(-0.7, 0.7), g=0.22)
wind(SH[8] + 0.95, 1.7, 0.2, 200, 1500); put(mus, SH[8], pad([36, 43, 48, 51], 1.2), g=0.3)
for k, c in enumerate(((55, 59, 62), (60, 64, 67), (62, 66, 69), (55, 59, 62, 67))): put(mus, SH[8] + 2.4 + 0.33 * k, pad(list(c), 0.6), g=0.2); put(mus, SH[8] + 2.4 + 0.33 * k, pizz(c[0] - 12), g=0.3)
for k, m in enumerate((74, 76, 79, 83)): put(mus, SH[8] + 2.4 + 0.165 * k, banjo(m), g=0.17)
ting(SH[8] + 2.6, 0.25); thump(SH[8] + 3.3, 0.35); squeak(SH[8] + 2.3, 300, 500, 0.15, 0.05)
# S9: your turn. The banjo asks... and nobody answers
say(SH[9], (67, 71, 74, 76), 0.18)
for k in range(5): put(mus, SH[9] + 0.27 * k, pizz((43, 50, 48, 50, 43)[k]), g=0.26)
wind(SH[9] + 1.35, 0.35, 0.14, 500, 2600)
for k in range(3): thump(SH[9] + 1.42 + 0.06 * k, 0.15)
wind(SH[9] + 1.6, 1.7, 0.09, 250, 900)
for k in range(3): put(fx, SH[9] + 1.95 + 0.42 * k, tone(4300, 0.05, ((1, 1), (1.02, 0.7)), a=0.004, d=0.03), pan=0.6, g=0.07); put(fx, SH[9] + 2.02 + 0.42 * k, tone(4300, 0.05, ((1, 1), (1.02, 0.7)), a=0.004, d=0.03), pan=0.6, g=0.07)  # crickets
finish()
