# Score + sound effects for "What if your chalk drawings came to life?" (times: shot starts in film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(28.6); from sound import *
SH = [0, 3.2, 5.4, 8.6, 11.6, 15.0, 18.2, 20.2, 23.0, 26.0]

def boing(t, g=0.3, f0=220):  # a rubbery chalk-ball bounce
    n = int(0.3 * SR); tt = np.arange(n) / SR; f = f0 * (1 + 1.2 * np.exp(-tt / 0.05)) * (1 + 0.06 * np.sin(2 * np.pi * 18 * tt))
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.1), g=g)
def peel(t, g=0.22):  # a drawing peeling off the pavement: a papery rip rising in pitch
    n = int(0.45 * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(0.45), 900, 7000) * np.sin(np.pi * tt / 0.45) ** 2, g=g); put(mus, t + 0.2, tone(hz(84), 0.3, ((1, 1), (2, 0.3)), d=0.1), g=0.12)
def woof(t, g=0.4, f0=330):  # a cartoon bark
    for k in range(2):
        n = int(0.16 * SR); tt = np.arange(n) / SR; f = f0 * (1.4 - 0.6 * tt / 0.16)
        s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * 0.3
        put(fx, t + k * 0.2, bp(s, 200, 3000) * np.sin(np.pi * tt / 0.16), g=g)
def patter(t0, t1, g=0.1, rate=0.09):  # little running feet
    t = t0
    while t < t1: put(fx, t, bp(noise(0.03), 1500, 6000) * env(int(0.03 * SR), 0.001, 0.01), pan=rng.uniform(-0.3, 0.3), g=g); t += rate
def squish(t, g=0.2):  # a paw in wet paint
    n = int(0.12 * SR); tt = np.arange(n) / SR; f = 600 - 3000 * tt
    put(fx, t, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + bp(noise(0.12), 300, 2500)) * np.exp(-tt / 0.04), g=g)
def roll(t0, t1, g=0.05):  # a paint roller going up and down
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR
    put(fx, t0, bp(noise(t1 - t0), 200, 1800) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 0.875 * tt))) * np.minimum(1, tt / 0.1), g=g)

# --- S0: groove from the first frame; chalk scratch, the ball peels up and bounces
groove(0.0, SH[5] - 0.05, gain=0.85)
put(fx, 0.0, chalk(0.45), g=0.12); peel(0.25)
for k in range(6): boing(0.6 + k * 0.748, 0.28 * 0.85 ** k, 200 + 15 * k)
# --- S1: Zoe amazed: the ball bounces past
for k in range(3): boing(SH[1] + 0.6 + k * 0.63, 0.3)
# --- S2: Max draws a dog (fast chalk), it peels up and barks, runs round him
put(fx, SH[2] + 0.55, chalk(0.95), g=0.13); peel(SH[2] + 1.6); woof(SH[2] + 1.95); patter(SH[2] + 2.0, SH[2] + 3.2)
for k, m in enumerate([72, 76, 79, 84]): put(mus, SH[2] + 1.65 + k * 0.1, marimba(m, 0.3), g=0.15)
# --- S3: Zoe draws a kite; it peels up and flies (a rising whistle); the dog jumps for it
put(fx, SH[3] + 0.45, chalk(0.85, soft=True), g=0.13); peel(SH[3] + 1.35)
put(fx, SH[3] + 1.7, whoosh(1.0, 300, 2500), g=0.2)
n = int(1.2 * SR); tt = np.arange(n) / SR; put(mus, SH[3] + 1.7, np.sin(2 * np.pi * np.cumsum(500 + 700 * tt / 1.2) / SR) * np.sin(np.pi * tt / 1.2) * 0.5, g=0.07)
woof(SH[3] + 2.1, 0.3, 380)
# --- S4: the painter: roller sounds, a proud little tune, then "Nobody touch my wall" (a stern pizz)
roll(SH[4], SH[4] + 3.3); put(mus, SH[4], pad([55, 59, 62], 3.3), g=0.07)
put(mus, SH[4] + 2.3, pizz(43), g=0.4); put(mus, SH[4] + 2.6, pizz(43), g=0.35)
# --- S5: "But then..." the music stops: sniff sniff, a splash in the tray, paws across the wall
put(mus, SH[5] + 0.1, tone(hz(60), 0.5, ((1, 1),), d=0.3) * np.linspace(1, 0.1, int(0.5 * SR)), g=0.12)
for k in range(3): put(fx, SH[5] + 0.15 + k * 0.17, bp(noise(0.08), 2000, 7000) * env(int(0.08 * SR), 0.01, 0.03), g=0.08)
patter(SH[5] + 0.7, SH[5] + 3.0, 0.08, 0.11)
put(fx, SH[5] + 1.32, bp(noise(0.4), 200, 4000) * env(int(0.4 * SR), 0.003, 0.12), g=0.4); thump(SH[5] + 1.32, 0.3)
for k in range(14): squish(SH[5] + 1.45 + k * 0.11, 0.16)
groove(SH[5] + 1.4, SH[6] - 0.05, gain=0.7)
# --- S6: "My wall!" — hit + a sad trombone-ish fall
hit(SH[6] + 0.05, 0.35)
for k, m in enumerate([55, 54, 53, 50]): put(mus, SH[6] + 0.7 + k * 0.28, tone(hz(m), 0.32 if k < 3 else 0.7, ((1, 1), (2, 0.5), (3, 0.3)), d=0.2), g=0.16)
# --- S7: chalk bone, pop, the throw, the dog jumps down and catches it
groove(SH[7], 28.4, gain=0.9)
put(fx, SH[7] + 0.2, chalk(0.55), g=0.12); popfx(SH[7] + 0.8, 0.3)
put(fx, SH[7] + 1.35, whoosh(0.6, 400, 3500), g=0.3); put(fx, SH[7] + 1.4, whoosh(0.5, 300, 2500), g=0.2)
put(fx, SH[7] + 2.05, bp(noise(0.08), 600, 3000) * env(int(0.08 * SR), 0.001, 0.03), g=0.3); thump(SH[7] + 2.2, 0.25)
ting(SH[7] + 2.1, 0.15)
# --- S8: the painter thinks... then loves it: a dreamy celesta, a punch zoom, a glint on the thumbs-up
for k, m in enumerate([76, 79, 83, 88]): put(mus, SH[8] + 0.4 + k * 0.18, celesta(m), g=0.09)
put(fx, SH[8] + 1.1, whoosh(0.4, 500, 4000), g=0.2); hit(SH[8] + 1.45, 0.25); ting(SH[8] + 1.5, 0.3)
# --- S9: Zoe's wink, the dog barks, the ball bounces right at the camera
ting(SH[9] + 1.15, 0.2); woof(SH[9] + 1.4, 0.35)
put(fx, SH[9] + 1.7, whoosh(0.8, 300, 3000), g=0.25); boing(SH[9] + 2.0, 0.4, 180); boing(SH[9] + 2.45, 0.45, 160)
put(mus, SH[9] + 2.45, pad([60, 64, 67, 72], 0.8), g=0.12)
finish()
