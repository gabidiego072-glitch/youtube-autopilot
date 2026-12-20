# Score + sound effects for "What if your yo-yo could reach ANYWHERE?" (times: shot starts and key moments in film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(29.8); from sound import *
SH = [0, 3.0, 5.6, 8.4, 11.8, 14.8, 17.2, 20.4, 22.8, 26.2]
APPLE = [SH[1] + x for x in (0.3, 0.75, 1.25)]
BAL = [SH[2] + x for x in (0.35, 0.8, 1.45)]
LAD = SH[3] + 1.1
UP5 = [SH[5] + x for x in (0.95, 1.4)]
CATCH = SH[6] + 2.15
PASS = SH[7] + 1.2
YANK = [SH[8] + x for x in (0.3, 0.75, 1.05, 1.85)]

def sweep(f0, f1, d, shape=1.0):  # a sine gliding from f0 to f1
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * (tt / d) ** shape) / SR)
def zing(t, up=True, d=0.35, g=0.12):  # the yo-yo string: a rising (out) or falling (back) whizz plus a spin buzz
    n = int(d * SR); tt = np.arange(n) / SR
    f = (700 + 1600 * tt / d) if up else (2300 - 1600 * tt / d)
    x = np.sin(2 * np.pi * np.cumsum(f + 60 * np.sin(2 * np.pi * 45 * tt)) / SR) * 0.6 + bp(noise(d), 2500, 7000) * 0.4
    put(fx, t, x * np.minimum(1, tt / 0.02) * np.minimum(1, (d - tt) / 0.05), g=g, pan=0.15)
def snap(t, g=0.3):  # the yo-yo smacks back into a palm
    put(fx, t, bp(noise(0.06), 800, 5000) * env(int(0.06 * SR), 0.001, 0.015), g=g); thump(t, g * 0.6)
def meow(t, g=0.12, hi=1.0):  # a tiny kitten mew: a sliding nasal tone
    d = 0.42; n = int(d * SR); tt = np.arange(n) / SR
    f = hi * (700 + 500 * np.sin(np.pi * tt / d) - 250 * tt / d)
    x = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 2, 3))
    put(fx, t, x * np.sin(np.pi * tt / d) ** 0.7, g=g, pan=0.2)
def rustle(t, d=0.5, g=0.12):  # leaves
    put(fx, t, bp(noise(d), 1500, 7000) * np.sin(np.pi * np.arange(int(d * SR)) / (d * SR)), g=g)
def clank(t, g=0.2):  # an aluminium ladder
    put(fx, t, steel(79) * 0.7 + steel(86) * 0.4, g=g)
def boing(t, f0=180, f1=420, d=0.5, g=0.3):  # a spring: a pitch wobble that dies away
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 + (f1 - f0) * np.minimum(1, tt / 0.08) + 60 * np.sin(2 * np.pi * 14 * tt) * np.exp(-tt / 0.2)
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (d * 0.45)), g=g)
def step(t, g=0.12):
    put(fx, t, bp(noise(0.08), 80, 700) * env(int(0.08 * SR), 0.002, 0.025), g=g)

# --- S0: the yo-yo zings off across the park... and back into Max's hand; music from the first frame
groove(0.0, SH[4] - 0.1, gain=0.8)
zing(0.0, True, 1.0, 0.13); ting(0.95, 0.15); zing(1.1, False, 0.8, 0.13); snap(1.9, 0.3)
for k, m in enumerate([72, 76, 79, 84]): put(mus, 2.0 + k * 0.06, celesta(m), g=0.1)
# --- S1: up into the tree (zing, rustle, a pluck), back with an apple, caught in the other hand
zing(APPLE[0], True, APPLE[1] - APPLE[0]); rustle(APPLE[1] - 0.05, 0.6); popfx(APPLE[1], 0.25)
zing(APPLE[1] + 0.05, False, APPLE[2] - APPLE[1] - 0.05); snap(APPLE[2], 0.25)
put(mus, APPLE[2] + 0.05, marimba(84, 0.4), g=0.18); put(mus, APPLE[2] + 0.15, marimba(88, 0.4), g=0.14)
# --- S2: Zoe throws straight up into the sky (a long rising whizz, a twinkle up there)... down comes a balloon
zing(BAL[0], True, BAL[1] - BAL[0], 0.14); ting(BAL[1] + 0.05, 0.12)
put(mus, BAL[1] + 0.1, sweep(1800, 600, 0.55) * np.linspace(1, 0.2, int(0.55 * SR)), g=0.05)
popfx(BAL[2] - 0.05, 0.2); boing(BAL[2], 300, 420, 0.4, 0.12)
for k, m in enumerate([79, 83, 86]): put(mus, BAL[2] + 0.15 + k * 0.08, celesta(m), g=0.1)
# --- S3: the firefighter runs in with the ladder (steps, a rattle), it clanks against the tree; the kitten mews
for k in range(6): step(SH[3] + 0.05 + k * 0.18, 0.13)
clank(LAD, 0.22); thump(LAD, 0.25)
meow(LAD + 0.55, 0.13); meow(SH[3] + 2.9, 0.1, 1.1)
# --- S4: "But then..." the groove stops; ladder rungs climbed (clinks), tiptoe wobble, the gap: a sad trombone slide
put(mus, SH[4] + 0.02, pizz(36), g=0.5); put(mus, SH[4] + 0.1, pad([48, 51, 55], 1.4), g=0.06)
for k in range(4): put(fx, SH[4] + 0.15 + k * 0.22, steel(84 + k) * 0.5, g=0.06)
for k in range(5): put(fx, SH[4] + 1.35 + k * 0.14, tone(180 + 20 * (k % 2), 0.08, ((1, 1),), d=0.03), g=0.06)
put(mus, SH[4] + 1.6, sweep(392, 300, 0.9, 1.5) * np.minimum(1, np.arange(int(0.9 * SR)) / 2000), g=0.07)
meow(SH[4] + 2.3, 0.11, 1.15)
# --- S5: "Leave it to me!" a wind-up, the zing up to the kitten, a soft catch (pop + rising notes)
groove(SH[5] + 0.4, CATCH + 0.2, gain=0.6)
put(fx, UP5[0] - 0.3, whoosh(0.3, 300, 2000), g=0.1)
zing(UP5[0], True, UP5[1] - UP5[0], 0.15); popfx(UP5[1], 0.2); rustle(UP5[1], 0.4, 0.08)
for k, m in enumerate([76, 79, 84]): put(mus, UP5[1] + 0.2 + k * 0.08, marimba(m, 0.3), g=0.14)
meow(UP5[1] + 0.3, 0.12, 1.2)
# --- S6: "Slowly... slowly..." a gentle descending tick-tock of the string, then GOT HER: a happy chord, hearts
for k in range(8): put(mus, SH[6] + 0.3 + k * 0.23, celesta([91, 89, 88, 86, 84, 83, 81, 79][k]), g=0.06)
snap(CATCH, 0.2); meow(CATCH + 0.1, 0.13, 1.3)
put(mus, CATCH + 0.05, pad([60, 64, 67, 72], 1.2), g=0.12); shimmer(CATCH, CATCH + 1.0, 0.05)
zing(CATCH + 0.15, False, 0.35, 0.08); snap(CATCH + 0.5, 0.15)
put(fx, SH[6] + 0.2, whoosh(1.2, 200, 1200), g=0.04)   # the balloon floats off
# --- S7: sparkle eyes (twinkles), "Can I try?", the yo-yo changes hands
groove(SH[7], SH[8] + 0.6, gain=0.75, MEL=[79, 81, 83, 84, None, 84, 83, 81, 79, None, 76, 79, 81, None, 79, None])
for k in range(3): ting(SH[7] + 0.1 + k * 0.25, 0.1)
popfx(PASS, 0.2)
# --- S8: his throw (zing), it WRAPS round the branch (a whip crack), then the yank: a slide-whistle up, leaves,
#     his helmet drops onto Max (bonk-ting)
zing(YANK[0], True, YANK[1] - YANK[0], 0.14)
put(fx, YANK[1], bp(noise(0.12), 1500, 8000) * env(int(0.12 * SR), 0.001, 0.04), g=0.3); hit(YANK[1], 0.2)
put(mus, YANK[2], sweep(400, 1700, YANK[3] - YANK[2], 0.7), g=0.12)
put(fx, YANK[2], whoosh(0.7, 500, 5000), g=0.22); rustle(YANK[3] - 0.1, 0.8, 0.16); thump(YANK[3], 0.3)
put(fx, YANK[2] + 1.0, tone(300, 0.25, ((1, 1), (2.3, 0.4)), d=0.06), g=0.25); ting(YANK[2] + 1.02, 0.15)
meow(YANK[2] + 0.25, 0.12)
# --- S9: "Now who rescues HIM?" the groove plays out, a sniffle wobble from up the tree, a warm button
groove(SH[9], 29.0, gain=0.75)
n = int(0.6 * SR); tt = np.arange(n) / SR
put(fx, SH[9] + 0.6, np.sin(2 * np.pi * np.cumsum(500 + 120 * np.sin(2 * np.pi * 7 * tt)) / SR) * np.exp(-tt / 0.3), g=0.05)
meow(SH[9] + 2.0, 0.1, 1.2)
put(mus, 29.0, pad([60, 64, 67, 72], 0.8), g=0.14); put(mus, 29.0, celesta(84), g=0.1); put(mus, 29.0, pizz(48), g=0.4)
finish()
