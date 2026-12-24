# Score + sound effects for "What if you fell INSIDE a snow globe?" (times: film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(27.1); from sound import *
DUR = [2.6, 2.1, 2.5, 2.3, 2.3, 2.7, 3.0, 2.5, 3.3, 3.8]
SH = [sum(DUR[:i]) for i in range(10)]
SUCK, LAND, BONK, POP, OUT, EYE = 1.75, SH[1] + 0.42, SH[4] + 0.22, SH[8] + 0.18, SH[8] + 0.62, SH[9] + 1.95
box = lambda m, d=0.9: tone(hz(m), d, ((1, 1), (3, 0.35), (6.2, 0.12)), a=0.002, d=0.35)  # the globe is a music box
# a waltz of our own for the toy (G major, 3 beats of 0.36 s)
B = 0.36; CHW = [(43, (59, 62, 67)), (48, (60, 64, 67)), (45, (57, 60, 64)), (50, (57, 62, 66))]
TUNE = [79, None, 83, 86, 83, 79, 84, None, 88, 91, 88, 84, 81, None, 84, 88, 84, 81, 78, None, 81, 86, 84, 81]
def waltz(t0, t1, g=1.0, oct=0, dt=B, inst=box):
    k = 0
    while t0 + k * dt < t1 - 0.03:
        t = t0 + k * dt; root, tri = CHW[(k // 6) % 4]
        if k % 3 == 0: put(mus, t, pizz(root), g=0.34 * g)
        else:
            for m in tri: put(mus, t, marimba(m, 0.25), pan=-0.25, g=0.05 * g)
        m = TUNE[k % 24]
        if m: put(mus, t, inst(m + oct), pan=0.2, g=0.16 * g)
        k += 1
# S0: the music box winds up, the wind sucks them in
waltz(0.0, SUCK, 0.9); wind(0.0, 2.3, 0.22); rumble(0.4, 1.7, 0.15)
for k in range(6): squeak(0.25 + k * 0.27, 500 + 40 * k, 700 + 60 * k, 0.16, 0.035)
slide(SUCK, 300, 1900, 0.34, 0.2); popfx(SUCK + 0.30, 0.45); slide(SUCK + 0.14, 260, 2100, 0.34, 0.16); popfx(SUCK + 0.45, 0.5); ting(SUCK + 0.5, 0.2)
# S1: down they come
slide(SH[1], 1700, 300, 0.42, 0.15); thump(LAND, 0.5); poof(LAND, 0.45); thump(LAND + 0.16, 0.4); poof(LAND + 0.16, 0.35)
popfx(LAND + 0.28, 0.25); popfx(LAND + 0.42, 0.25); run_notes(LAND + 0.55, (79, 83, 86, 91, 95), 0.08, box, 0.13)
put(mus, LAND + 0.5, pad([55, 62, 67, 71], 1.4), g=0.14)
# S2: the sugar snow: the waltz again, soft
waltz(SH[2], SH[4] - 0.02 if False else SH[3], 1.0); shimmer(SH[2] + 0.2, SH[3], 0.035)
crunch(SH[2] + 1.28, 0.2); chomp(SH[2] + 1.3, 0.22); popfx(SH[2] + 1.7, 0.14)
# S3: the sleigh: the same tune, faster, with bells
waltz(SH[3], SH[4] + 0.1, 1.25, 0, 0.18); k = 0
while SH[3] + k * 0.18 < SH[4]: jingle(SH[3] + k * 0.18, 0.07 if k % 2 == 0 else 0.04); k += 1
wind(SH[3], 2.3, 0.14, 500, 4200); slide(SH[3] + 0.95, 500, 1300, 0.33, 0.09); slide(SH[3] + 1.28, 1300, 480, 0.3, 0.09); thump(SH[3] + 1.6, 0.5); crunch(SH[3] + 1.6, 0.25); crunch(SH[3] + 1.68, 0.2)
# S4: BONK, and the long squeak down
bonk(BONK, 0.6, 390); hit(BONK, 0.5); bonk(BONK + 0.12, 0.25, 520)
for k in range(5): put(fx, BONK + 0.12 + k * 0.08, celesta(96 + (k * 5) % 9), g=0.05)
squeak(SH[4] + 1.35, 1500, 620, 0.9, 0.11); put(mus, BONK + 0.5, pizz(43), g=0.25); put(mus, BONK + 0.86, pizz(42), g=0.25)
# S5: something is out there
put(mus, SH[5], spooky(43), g=0.3); put(mus, SH[5] + 0.9, spooky(41), g=0.3); put(mus, SH[5], pad([43, 50, 53, 59], 2.9), g=0.2)
bonk(SH[5] + 0.62, 0.3, 230); bonk(SH[5] + 0.72, 0.3, 210); rumble(SH[5] + 0.7, 2.0, 0.35); squeak(SH[5] + 0.85, 420, 380, 0.5, 0.06)
slide(SH[5] + 0.9, 420, 760, 0.8, 0.05); slide(SH[5] + 1.7, 760, 380, 0.8, 0.05)
# S6: his face: big slow steps of the tuba
for k, m in enumerate((43, 38, 43, 47, 50)): put(mus, SH[6] + 0.1 + k * 0.44, pizz(m - 12), g=0.42); put(mus, SH[6] + 0.1 + k * 0.44, marimba(m), g=0.12)
rumble(SH[6] + 2.3, 0.75, 0.4); jingle(SH[6] + 2.4, 0.1); jingle(SH[6] + 2.55, 0.12); jingle(SH[6] + 2.7, 0.14); jingle(SH[6] + 2.85, 0.16)
# S7: the shake: the music box goes mad
t = SH[7]
while t < SH[8] - 0.05: put(mus, t, box(int(rng.choice([79, 81, 83, 86, 88, 91, 95, 98]))), pan=rng.uniform(-0.6, 0.6), g=0.15); jingle(t, 0.09); t += 0.095
wind(SH[7], 2.5, 0.35, 250, 3800); rumble(SH[7], 2.5, 0.4)
for k in range(5): slide(SH[7] + k * 0.5, 500, 1100, 0.25, 0.08); slide(SH[7] + k * 0.5 + 0.25, 1100, 500, 0.25, 0.08); bonk(SH[7] + 0.25 + k * 0.5, 0.14, 620)
# S8: pop! everybody out
popfx(POP, 0.7); slide(POP, 1500, 260, OUT - POP, 0.16); thump(OUT, 0.6); poof(OUT, 0.5); thump(OUT + 0.12, 0.45); poof(OUT + 0.12, 0.35)
n = int(0.9 * SR); put(fx, POP, bp(noise(0.9), 600, 5000) * np.sin(np.pi * np.arange(n) / n) ** 0.6, g=0.13)
for k in range(5): put(fx, OUT + 0.2 + k * 0.1, celesta(95 + (k * 4) % 7), g=0.05)
for k, m in enumerate((55, 59, 62, 59)): put(mus, SH[8] + 1.35 + k * 0.36, pizz(m), g=0.24); put(mus, SH[8] + 1.53 + k * 0.36, marimba(m + 12), g=0.1)
# S9: laughing... and a shadow at the window
waltz(SH[9], EYE, 1.1)
scratch(EYE, 0.18); put(mus, EYE + 0.1, pad([38, 45, 48, 54], 1.8), g=0.3); hit(EYE + 0.12, 0.5); bonk(EYE + 0.3, 0.3, 200); put(mus, EYE + 0.35, spooky(38), g=0.3)
rumble(EYE + 0.2, 1.6, 0.35); wind(EYE + 0.9, 0.95, 0.22)
for k in range(6): jingle(EYE + 1.25 + k * 0.1, 0.06 + 0.02 * k)
finish()
