# Score + sound effects for "What if everything you threw came back to you?" (times: shot starts in film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(30.6); from sound import *
SH = [0, 3.4, 6.4, 9.0, 12.6, 16.4, 18.0, 21.6, 24.2, 27.2]

def crunch(t, g=0.3, dur=0.09):  # boot / hands in snow
    n = int(dur * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(dur), 900, 6000) * (0.4 + 0.6 * (rng.random(n) > 0.6)) * np.exp(-tt / 0.03), pan=rng.uniform(-0.3, 0.3), g=g)
def sleigh(t, g=0.07):
    n = int(0.18 * SR); tt = np.arange(n) / SR
    put(mus, t, (bp(noise(0.18), 6000, 12000) * 0.6 + np.sin(2 * np.pi * 3100 * tt) * 0.3 + np.sin(2 * np.pi * 4370 * tt) * 0.2) * np.exp(-tt / 0.05), pan=0.4, g=g)
def slide(t, f0, f1, dur, g=0.15, buf=None):  # cartoon slide whistle
    n = int(dur * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / dur)
    put(fx if buf is None else buf, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.8 + 0.2 * np.sin(2 * np.pi * 6 * tt)) * np.minimum(1, tt / 0.02) * np.minimum(1, (dur - tt) / 0.05), g=g)
def boing(t, g=0.25):
    n = int(0.5 * SR); tt = np.arange(n) / SR; f = 180 + 120 * np.sin(2 * np.pi * 14 * tt) * np.exp(-tt / 0.2)
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.18), g=g)
def splat(t, g=0.5):
    n = int(0.4 * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(0.4), 200, 3000) * np.exp(-tt / 0.07) + tone(90, 0.4, ((1, 1),), d=0.06), g=g)
def clang(t, g=0.18):
    put(fx, t, tone(420, 0.6, ((1, 1), (2.32, 0.6), (4.1, 0.4), (5.6, 0.25)), d=0.2), pan=0.3, g=g)

# --- S0: bright winter groove from the first frame + the snowball's loop
groove(0.0, SH[2] + 0.2, gain=0.9)
for k in range(int(SH[2] / 0.25)): sleigh(k * 0.5 + 0.25)
put(fx, 0.5, whoosh(0.4, 500, 4000), g=0.3); slide(0.7, 500, 1400, 0.6, 0.08); slide(1.3, 1400, 500, 0.6, 0.08)
put(fx, 1.95, bp(noise(0.08), 300, 2500) * env(int(0.08 * SR), 0.002, 0.03), g=0.4); boing(1.98, 0.18)
# --- S1: Zoe scoops, packs, throws... splat
for k in range(4): crunch(SH[1] + 0.05 + k * 0.1, 0.3)
for k in range(5): crunch(SH[1] + 0.55 + k * 0.13, 0.22, 0.06)
put(fx, SH[1] + 1.5, whoosh(0.35, 600, 5000), g=0.35); slide(SH[1] + 1.8, 700, 1600, 0.35, 0.08); slide(SH[1] + 2.15, 1600, 600, 0.35, 0.08)
splat(SH[1] + 2.55, 0.6)
put(mus, SH[1] + 2.5, tone(hz(72), 0.4, ((1, 1),), d=0.2) * np.linspace(1, 0.2, int(0.4 * SR)), g=0.16)  # record stop
# --- S2: awkward pizz while she wipes, Max giggles
for k, m in enumerate([60, None, 67, 66, None, 65, 64]):
    if m: put(mus, SH[2] + 0.2 + k * 0.28, pizz(m), g=0.3)
put(fx, SH[2] + 0.15, bp(noise(0.6), 1500, 6000) * np.sin(np.pi * np.arange(int(0.6 * SR)) / (0.6 * SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 10 * np.arange(int(0.6 * SR)) / SR)), g=0.12)
# --- S3: paper plane loop-the-loop -> boink
groove(SH[3], SH[4] - 0.05, gain=0.85)
for k in range(6): sleigh(SH[3] + 0.25 + k * 0.5)
put(fx, SH[3] + 0.1, bp(noise(0.5), 2000, 7000) * env(int(0.5 * SR), 0.01, 0.12), g=0.1)  # paper rustle
put(fx, SH[3] + 1.05, whoosh(0.3, 800, 5000), g=0.3)
slide(SH[3] + 1.4, 600, 1800, 0.5, 0.09); slide(SH[3] + 1.9, 1800, 700, 0.5, 0.09); slide(SH[3] + 2.4, 700, 1200, 0.35, 0.07)
boing(SH[3] + 2.75, 0.35); ting(SH[3] + 2.8, 0.15)
# --- S4: "But then..." Grandpa: crunchy steps, toss, clang, boing, back in his hand
for k in range(4): crunch(SH[4] + 0.1 + k * 0.26, 0.28)
put(mus, SH[4], pad([53, 57, 60, 64], 3.0), g=0.12)
for k, m in enumerate([65, 69, 72, 69, 67, 64]): put(mus, SH[4] + 0.2 + k * 0.33, marimba(m, 0.5), g=0.14)
put(fx, SH[4] + 2.05, whoosh(0.3, 700, 4000), g=0.25); clang(SH[4] + 2.6); boing(SH[4] + 2.85, 0.3)
slide(SH[4] + 2.9, 400, 1300, 0.5, 0.1); put(fx, SH[4] + 3.45, bp(noise(0.06), 400, 3000) * env(int(0.06 * SR), 0.002, 0.02), g=0.4)
# --- S5: punch zoom "Huh?"
hit(SH[5] + 0.5, 0.45); put(mus, SH[5] + 0.5, pizz(36), g=0.5)
# --- S6: Max builds a big one and launches it to the sky
for k in range(4): crunch(SH[6] + 0.05 + k * 0.1, 0.3)
for k in range(4): crunch(SH[6] + 0.55 + k * 0.12, 0.22, 0.06)
groove(SH[6] + 0.2, SH[6] + 2.55, gain=1.0)
slide(SH[6] + 2.6, 300, 2400, 1.0, 0.12); put(fx, SH[6] + 2.6, whoosh(0.9, 400, 6000), g=0.3); ting(SH[6] + 3.5, 0.18)
# --- S7: suspense: wind, a held pad, single plinks
n = int(2.6 * SR); tt = np.arange(n) / SR
put(fx, SH[7], bp(noise(2.6), 300, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.4 * tt)) * np.minimum(1, tt / 0.4), g=0.06)
put(mus, SH[7], pad([57, 60, 64], 2.6), g=0.12)
for k, m in enumerate([84, None, 83, None, 79]):
    if m: put(mus, SH[7] + 0.3 + k * 0.45, celesta(m), g=0.14)
# --- S8: smug pizz, then the falling whistle and a growing rumble
for k, m in enumerate([60, 64, 67]): put(mus, SH[8] + 0.3 + k * 0.2, pizz(m), g=0.32)
slide(SH[8] + 1.35, 2200, 500, 3.05, 0.11)
n = int(3.0 * SR); tt = np.arange(n) / SR
put(fx, SH[8] + 1.4, bp(noise(3.0), 30, 160) * (tt / 3.0) ** 2, g=0.5)
put(mus, SH[8] + 1.4, pad([45, 46, 52], 2.8), g=0.1)
# --- S9: impact, heads pop out, the wrapper flutters back, the plane lands. Button.
L = SH[9] + 1.45
hit(L, 0.6); put(fx, L, bp(noise(1.0), 60, 2500) * env(int(1.0 * SR), 0.002, 0.25), g=0.5); put(mus, L, pizz(31), g=0.7)
for k in range(3): popfx(L + 0.6 + k * 0.22, 0.3)
put(fx, L + 1.25, bp(noise(0.5), 2500, 8000) * env(int(0.5 * SR), 0.01, 0.15), g=0.08); put(fx, L + 1.8, bp(noise(0.06), 400, 3000) * env(int(0.06 * SR), 0.002, 0.02), g=0.3)
for k, m in enumerate([72, 76, 79, 84]): put(mus, L + 0.7 + k * 0.14, celesta(m), g=0.16)
for m in [60, 64, 67, 72]: put(mus, L + 1.55, steel(m), g=0.12)
put(mus, L + 1.55, pizz(36), g=0.45); sleigh(L + 1.55, 0.12); sleigh(L + 1.7, 0.08)
finish()
