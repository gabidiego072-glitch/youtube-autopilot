# Score + sound effects for "What if you could pull the MOON down with a rope?" (times: film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(28.2); from sound import *
DUR = [2.9, 2.4, 2.7, 2.8, 3.1, 2.4, 2.6, 2.9, 3.0, 3.4]
SH = [sum(DUR[:i]) for i in range(10)]
TUG, FALL, LAND = 0.62, SH[1] + 1.15, SH[1] + 1.5
RISE, TUG9, BOX = SH[7] + 1.15, SH[9] + 2.05, SH[9] + 2.4

def slide(t, f0, f1, d=0.5, g=0.12):
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (tt / d) * (1 + 0.01 * np.sin(2 * np.pi * 6 * tt))
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 0.4, g=g)
def boing(t, f0=180, f1=420, d=0.5, g=0.3):
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 + (f1 - f0) * np.minimum(1, tt / 0.08) + 60 * np.sin(2 * np.pi * 14 * tt) * np.exp(-tt / 0.2)
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (d * 0.45)), g=g)
def creak(t, g=0.1):  # the rope strains
    d = 0.3; n = int(d * SR); tt = np.arange(n) / SR
    put(fx, t, bp(np.sign(np.sin(2 * np.pi * np.cumsum(70 + 90 * tt / d + 14 * np.sin(2 * np.pi * 27 * tt)) / SR)), 200, 2600) * np.sin(np.pi * tt / d), g=g)
def crunch(t, g=0.06):  # a step in the snow
    n = int(0.13 * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(0.13), 900, 5200) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 45 * tt))) * np.sin(np.pi * tt / 0.13), g=g)
def jingle(t, g=0.05):  # sleigh bells
    n = int(0.2 * SR); tt = np.arange(n) / SR
    put(fx, t, sum(np.sin(2 * np.pi * f * tt) for f in (5120, 6240, 7410, 8650)) * env(n, 0.002, 0.05) / 4 + bp(noise(0.2), 6000, 13000) * env(n, 0.002, 0.03) * 0.5, g=g)
def yawn(t, f=900, g=0.05):
    slide(t, f, f * 1.35, 0.25, g); slide(t + 0.25, f * 1.35, f * 0.7, 0.45, g)

# a cosy Christmas-night tune of our own (F major, 116 bpm)
B = 60 / 116
CH = [(41, [65, 69, 72]), (38, [62, 65, 69]), (46, [58, 62, 65]), (48, [60, 64, 67])]
ME = [72, None, 77, 76, 77, None, 74, None, 70, 74, 77, 74, 72, None, 67, None]
# S0-S1: the tune from the first frame; every tug strains the rope and climbs one note
groove(0.0, FALL - 0.1, gain=0.7, CH=CH, MEL=ME, BEAT=B)
for k in range(int((FALL - 0.1) / TUG) + 1):
    creak(k * TUG if k * TUG < SH[1] else SH[1] + (k * TUG - SH[1]) // TUG * TUG, 0.12)
    crunch(k * TUG + 0.12); put(mus, k * TUG, celesta(77 + [0, 2, 4, 7, 9, 12, 14][k % 7]), g=0.08)
slide(FALL, 1500, 180, LAND - FALL, 0.16)
hit(LAND, 0.6); thump(LAND, 0.6); put(fx, LAND, whoosh(0.9, 700, 7000), g=0.25); boing(LAND + 0.03, 90, 190, 0.7, 0.3)
for m in (65, 69, 72, 77): put(mus, LAND + 0.55, celesta(m + 12), g=0.05)
# S2: bouncing: a soft boing each time, and the moon giggles
for k in range(5):
    t = SH[2] + k * 0.62
    if t < SH[3] - 0.1: boing(t, 130 + 12 * k, 330 + 25 * k, 0.4, 0.2); put(mus, t, marimba([65, 69, 72, 77, 81][k]), g=0.18); put(mus, t + 0.31, marimba([72, 77, 81, 84, 89][k]), g=0.12)
for k in range(9): put(fx, SH[2] + 0.25 + k * 0.27, celesta(96 + (k * 5) % 7), g=0.03)
# S3: pop! a helmet; a record stop; tiptoe pizzicato while she tells them off
popfx(SH[3] + 0.12, 0.4); boing(SH[3] + 0.75, 160, 300, 0.35, 0.2); slide(SH[3] + 0.12, 400, 1100, 0.35, 0.08)
for k, m in enumerate((53, 52, 53, 48, 53, 52)): put(mus, SH[3] + 1.0 + k * 0.29, pizz(m), g=0.2)
# S4: the stars come down: a falling shimmer, a wondering chord
put(mus, SH[4], pad([53, 60, 65, 68], 3.0), g=0.14)
for k in range(12):
    t = SH[4] + 0.15 + k * 0.1; slide(t, 2600 - 60 * k, 900 + 30 * k, 1.1, 0.022); put(fx, t + 1.2, celesta(93 - k), pan=0.6 * (-1) ** k, g=0.06)
# S5: a lullaby (music box), little yawns
for k, m in enumerate((81, 77, 72, 77, 79, 76, 72, 76)): put(mus, SH[5] + k * 0.29, celesta(m), pan=0.2, g=0.13)
put(mus, SH[5], pad([53, 57, 60], 2.5), g=0.1); yawn(SH[5] + 0.2, 1000); yawn(SH[5] + 1.6, 1250, 0.05)
# S6: rolling it: the tune walks back in, low rumble and steps in the snow
groove(SH[6], SH[7], gain=0.8, CH=CH, MEL=ME, BEAT=B)
n = int(2.5 * SR); put(fx, SH[6], bp(noise(2.5), 50, 260) * (0.7 + 0.3 * np.sin(2 * np.pi * 3 * np.arange(n) / SR)) * np.minimum(1, (2.5 - np.arange(n) / SR) / 0.3), g=0.22)
for k in range(9): crunch(SH[6] + 0.1 + k * 0.28, 0.07)
for k in range(12): put(fx, SH[6] + 0.05 + k * 0.21, pizz(84 + k % 3), g=0.05)  # her quick little feet
# S7: heave... and up it goes: a run that climbs with the moon
creak(SH[7] + 0.75, 0.16); creak(SH[7] + 0.95, 0.16); put(mus, SH[7], pizz(41), g=0.3); put(mus, SH[7] + 0.6, pizz(48), g=0.3)
for k, m in enumerate((53, 57, 60, 65, 69, 72, 77, 81, 84, 89, 93, 96)): put(mus, RISE + k * 0.13, celesta(m), pan=-0.4 + 0.07 * k, g=0.11); put(mus, RISE + k * 0.13, marimba(m), g=0.12)
put(mus, RISE, pad([53, 60, 65, 69], 2.0), g=0.16); put(fx, RISE, whoosh(1.6, 300, 4500), g=0.18)
# S8-S9: the swing: the tune at its fullest, with bells; the ropes creak softly
groove(SH[8], TUG9 - 0.05, gain=1.0, CH=CH, MEL=[77, 81, 84, 81, 82, None, 81, 77, 74, 77, 82, 77, 79, None, 76, None], BEAT=B)
put(mus, SH[8], pad([53, 60, 65, 69], 5.0), g=0.1)
k = 0
while SH[8] + k * B < TUG9: jingle(SH[8] + k * B, 0.05 if k % 2 else 0.03); k += 1
for t in np.arange(SH[9] + 1.2, SH[9] + 3.2, B / 2): jingle(t, 0.05)
for k in range(4): put(fx, SH[8] + 0.3 + k * 1.3, whoosh(0.8, 250, 1400), pan=0.5 * (-1) ** k, g=0.07)
# the second rope: a tug, a whistle, a present
creak(TUG9 - 0.3, 0.14); popfx(TUG9, 0.3); slide(TUG9 + 0.05, 1600, 260, BOX - TUG9 - 0.05, 0.15)
hit(BOX, 0.5); thump(BOX, 0.5); ting(BOX + 0.1, 0.25); shimmer(BOX + 0.1, 28.0, 0.06)
for m in (53, 65, 69, 72, 77, 84): put(mus, BOX + 0.12, celesta(m), g=0.12)
finish()
