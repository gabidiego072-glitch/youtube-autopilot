# Score + sound effects for the duel test (times: shot starts in film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(25.2); from sound import *
DUR = [2.8, 2.0, 1.8, 2.4, 2.2, 1.8, 1.6, 1.4, 2.6, 2.2, 2.0, 2.4]
SH = [sum(DUR[:i]) for i in range(len(DUR))]

def taiko(t, g=0.5, f0=95):
    n = int(0.7 * SR); tt = np.arange(n) / SR; f = f0 * (1 + 0.6 * np.exp(-tt / 0.03))
    put(mus, t, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.22) + bp(noise(0.7), 80, 900) * np.exp(-tt / 0.03) * 0.5), g=g)
def clangm(t, g=0.4, f=1150, d=0.35, pan=0.0):  # sword on sword
    n = int(0.08 * SR); tt = np.arange(n) / SR
    put(fx, t, tone(f, 1.2, ((1, 1), (1.47, 0.7), (2.09, 0.5), (2.76, 0.35), (3.9, 0.2)), a=0.001, d=d), pan=pan, g=g)
    put(fx, t, bp(noise(0.08), 2500, 9000) * np.exp(-tt / 0.012), pan=pan, g=g * 1.2)
def step(t, g=0.18):
    n = int(0.07 * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(0.07), 150, 1800) * np.exp(-tt / 0.02), pan=rng.uniform(-0.3, 0.3), g=g)
def wobble(t, g=0.2):  # sword stuck in the ground: "thwonnng"
    n = int(0.9 * SR); tt = np.arange(n) / SR; f = 210 + 40 * np.sin(2 * np.pi * 16 * tt) * np.exp(-tt / 0.3)
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.3), g=g); thump(t, 0.35)
def strings(ms, t, dur, g=0.12): put(mus, t, pad(ms, dur), g=g)

# --- S0-S1: sunset standoff: low pad, wind, slow taiko heartbeat, glints
n = int(4.8 * SR); tt = np.arange(n) / SR
put(fx, 0, bp(noise(4.8), 300, 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.4 * tt)) * np.minimum(1, tt / 0.5), g=0.06)
strings([45, 52, 57, 60], 0, 2.8, 0.13); strings([43, 50, 55, 62], 2.8, 2.0, 0.13)
for k in range(4): taiko(0.4 + k * 1.1, 0.35, 80)
ting(1.0, 0.18); ting(SH[1] + 1.2, 0.2)
put(fx, SH[1] + 0.6, whoosh(0.3, 800, 5000), g=0.25)  # sword raised
# --- S2-S5: the fight: fast taiko pattern at 150 bpm, minor strings
b = 60 / 150
strings([45, 52, 57, 60, 64], SH[2], SH[6] - SH[2], 0.13)
k = 0; t = SH[2]
while t < SH[6] - 0.05:
    taiko(t, 0.42 if k % 4 == 0 else 0.25, 95 if k % 4 == 0 else 130); t += b / 2 if k % 8 in (6, 7) else b; k += 1
for j in range(8): step(SH[2] + 0.1 + j * 0.14, 0.2)
put(fx, SH[2] + 0.9, whoosh(0.35, 500, 5000), g=0.3)
clangm(SH[2] + 1.25, 0.55, 1000); hit(SH[2] + 1.25, 0.35)
for j, h in enumerate([0.35, 0.9, 1.45, 2.0]):
    put(fx, SH[3] + h - 0.2, whoosh(0.2, 900, 6000), g=0.22); clangm(SH[3] + h, 0.4, [1150, 1320, 1080, 1250][j], pan=0.2 * (-1) ** j)
put(fx, SH[4] + 0.35, whoosh(0.5, 300, 4000), g=0.35)  # spin sweep
slide_n = int(0.5 * SR); ts = np.arange(slide_n) / SR
put(fx, SH[4] + 0.4, np.sin(2 * np.pi * np.cumsum(500 * 3 ** (ts / 0.5)) / SR) * np.minimum(1, ts / 0.02) * np.exp(-ts / 0.4), g=0.08)  # jump up
thump(SH[4] + 1.15, 0.4)
thump(SH[5] + 0.35, 0.55); clangm(SH[5] + 0.35, 0.3, 600, d=0.2); hit(SH[5] + 0.36, 0.3)
put(fx, SH[5] + 0.4, bp(noise(0.7), 300, 3000) * np.linspace(1, 0, int(0.7 * SR)), g=0.15)  # sliding on the path
# --- S6-S7: taunts: drums stop, held chord, a big drum on "Never!"
strings([45, 52, 57, 60], SH[6], 1.6, 0.1); taiko(SH[6] + 0.1, 0.3, 70)
taiko(SH[7] + 0.25, 0.55, 75); strings([46, 53, 58, 62], SH[7] + 0.25, 1.15, 0.14)
# --- S8: the leap, slow-motion clash, swords fly away
for j in range(3): step(SH[8] + 0.05 + j * 0.12, 0.22)
put(fx, SH[8] + 0.35, whoosh(0.5, 300, 3500), g=0.35)
riser_n = int(0.95 * SR); tr = np.arange(riser_n) / SR
put(mus, SH[8] + 0.35, bp(noise(0.95), 400, 6000) * (tr / 0.95) ** 2, g=0.12)
clangm(SH[8] + 1.3, 0.6, 700, d=0.9); hit(SH[8] + 1.3, 0.5); taiko(SH[8] + 1.3, 0.6, 60)
for j in range(8): put(fx, SH[8] + 1.45 + j * 0.15, whoosh(0.13, 1200, 6000), pan=0.3 * (-1) ** j, g=0.1)  # spinning swords
# --- S9: land, look up... swords come down: thwong, thwong
thump(SH[9] + 0.12, 0.45)
put(fx, SH[9] + 0.4, whoosh(0.45, 2000, 6000), g=0.15); wobble(SH[9] + 0.85); wobble(SH[9] + 1.1, 0.18)
for j, m in enumerate([72, 71, 70, 69]): put(mus, SH[9] + 0.3 + j * 0.13, pizz(m), g=0.2)
# --- S10-S11: they laugh: bright groove, fist bump sparkle, final chord
groove(SH[10], 25.2 - 0.6, gain=0.9)
popfx(SH[11] + 0.75, 0.5); shimmer(SH[11] + 0.75, SH[11] + 1.6, 0.1); ting(SH[11] + 0.8, 0.2)
put(mus, 25.2 - 0.9, pad([60, 64, 67, 72], 0.9), g=0.12)
finish()
