# Score + sound effects for "What if a magic hat could pull out ANYTHING?" (times: shot starts and key moments in film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(28.4); from sound import *
SH = [0, 3.0, 5.6, 8.2, 11.2, 14.2, 16.8, 19.2, 22.2, 25.2]
POP1 = [SH[1] + x for x in (0.3, 0.75, 1.15)]
RAIN2 = SH[2] + 0.85
SUCK4, SUCKB, SUCKE = SH[4] + 0.6, SH[4] + 1.2, SH[4] + 1.7
TUG6 = [SH[6] + x for x in (0.45, 1.05, 1.65)]
POP7, LAND7 = SH[7] + 0.15, SH[7] + 0.9
WAND8, BURST8 = SH[8] + 0.35, SH[8] + 0.75

def slide(t, f0, f1, d=0.5, g=0.12):  # slide whistle
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (tt / d) * (1 + 0.01 * np.sin(2 * np.pi * 6 * tt))
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 0.4, g=g)
def boing(t, f0=180, f1=420, d=0.5, g=0.3):
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 + (f1 - f0) * np.minimum(1, tt / 0.08) + 60 * np.sin(2 * np.pi * 14 * tt) * np.exp(-tt / 0.2)
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (d * 0.45)), g=g)
def bark(t, g=0.12):  # a small "arf"
    d = 0.16; n = int(d * SR); tt = np.arange(n) / SR; f = 700 - 1500 * tt
    put(fx, t, (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + bp(noise(d), 600, 3000) * 0.5) * np.sin(np.pi * tt / d), g=g)
def vortex(t0, d, g=0.12):  # rising swirl
    n = int(d * SR); tt = np.arange(n) / SR
    x = bp(noise(d), 300, 3000) * (0.5 + 0.5 * np.sin(2 * np.pi * (4 + 10 * tt / d) * tt)) + np.sin(2 * np.pi * np.cumsum(200 + 900 * (tt / d) ** 2) / SR) * 0.3
    put(fx, t0, x * np.minimum(1, tt / 0.2) * np.minimum(1, (d - tt) / 0.1), g=g)
def gulp(t, g=0.2):  # the hat swallows him: a falling pop
    d = 0.3; n = int(d * SR); tt = np.arange(n) / SR
    put(fx, t, np.sin(2 * np.pi * np.cumsum(500 * np.exp(-tt / 0.08) + 90) / SR) * np.exp(-tt / 0.12), g=g)
def strain(t, g=0.08):  # a creaky stretch
    d = 0.35; n = int(d * SR); tt = np.arange(n) / SR
    put(fx, t, np.sign(np.sin(2 * np.pi * np.cumsum(90 + 60 * tt / d + 15 * np.sin(2 * np.pi * 30 * tt)) / SR)) * 0.4 * np.sin(np.pi * tt / d), g=g)

# --- S0: a bouncy magic-show groove from the first frame; the hankies zip out (fast flutters)
groove(0.0, SH[4] - 0.1, gain=0.7)
for k in range(10): put(fx, 0.1 + k * 0.24, bp(noise(0.08), 1500, 6000) * env(int(0.08 * SR), 0.002, 0.03), g=0.05, pan=-0.3)
ting(2.4, 0.15); shimmer(2.4, 3.0, 0.05)
# --- S1: three pops: puppy (bark), kite (whoosh up), bike (bell + boing landing)
for k, p in enumerate(POP1): popfx(p, 0.35); put(mus, p, marimba(72 + 4 * k), g=0.15)
bark(POP1[0] + 0.25); bark(POP1[0] + 0.7, 0.08); thump(POP1[0] + 0.6, 0.15)
put(fx, POP1[1] + 0.05, whoosh(0.7, 500, 5000), g=0.12)
boing(POP1[2] + 0.7, 160, 380, 0.4, 0.15); ting(POP1[2] + 0.75, 0.12)
# --- S2: Zoe reaches in; the rainbow shoots out: a harp-like rising run
for k, m in enumerate([60, 64, 67, 71, 72, 76, 79, 83, 84]): put(mus, RAIN2 + k * 0.05, celesta(m), g=0.07)
shimmer(RAIN2, RAIN2 + 1.0, 0.06); put(fx, RAIN2, whoosh(0.6, 600, 6000), g=0.1)
# --- S3: the magician strides in (steps); the groove stops on "Ahem!"
for k in range(4): put(fx, SH[3] + k * 0.15, bp(noise(0.08), 80, 700) * env(int(0.08 * SR), 0.002, 0.025), g=0.12)
put(mus, SH[3] + 0.6, pizz(40), g=0.3)
# --- S4: "But then..." a pizz stop and a low pad; the vortex rises; the slurp; the hat gulps
put(mus, SH[4] + 0.02, pizz(36), g=0.45); put(mus, SH[4] + 0.1, pad([48, 51, 55], 1.6), g=0.05)
vortex(SUCK4 - 0.1, SUCKE - SUCK4 + 0.2, 0.12); slide(SUCK4, 400, 1400, SUCKB - SUCK4, 0.1); slide(SUCKB, 1400, 200, SUCKE - SUCKB, 0.12)
slurp(SUCKE - 0.2, 0.16); gulp(SUCKE, 0.25)
# --- S5: muffled kicks in the hat (soft thumps), a worried little loop
for k in range(8): thump(SH[5] + 0.1 + k * 0.32, 0.12)
for k, m in enumerate([62, 61, 62, 61, 62, 61]): put(mus, SH[5] + 0.2 + k * 0.4, pizz(m), g=0.12)
# --- S6: three tugs: strain + a rising note each
for k, s in enumerate(TUG6): strain(s, 0.1); put(mus, s + 0.1, marimba(67 + 3 * k), g=0.14)
# --- S7: POP! a big cork pop, slide whistle up and down as he flips, a boing landing; dizzy tweets
popfx(POP7, 0.5); hit(POP7, 0.3); slide(POP7, 300, 1500, 0.35, 0.12); slide(POP7 + 0.35, 1500, 300, LAND7 - POP7 - 0.35, 0.1)
boing(LAND7, 120, 300, 0.6, 0.3); thump(LAND7, 0.3)
for k in range(6): put(mus, LAND7 + 0.3 + k * 0.22, celesta(88 + (k % 3) * 2), g=0.04)
# --- S8: the bunny's wand: sparkle, then a fountain of carrots (pops), the groove comes back full
ting(WAND8, 0.15); shimmer(WAND8, BURST8, 0.06); popfx(BURST8, 0.4)
for k in range(9): popfx(BURST8 + 0.05 + k * 0.06, 0.08)
MEL = [72, 76, 79, 76, 81, None, 79, 76, 74, 77, 81, 77, 79, None, 76, None]
groove(BURST8, 28.0, gain=0.95, MEL=MEL)
for k in range(5): thump(BURST8 + 0.9 + k * 0.12, 0.06)
# --- S9: ending chord
put(mus, 28.0, pad([60, 64, 67, 72], 0.4), g=0.14); put(mus, 28.0, celesta(84), g=0.1); put(mus, 28.0, pizz(48), g=0.4)
finish()
