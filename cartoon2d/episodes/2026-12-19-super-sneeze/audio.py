# Score + sound effects for "What if your sneezes were super strong?" (times: shot starts in film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(27.8); from sound import *
SH = [0, 3.0, 5.4, 8.8, 12.0, 15.2, 17.4, 19.8, 21.8, 25.0]
CHOO = [0.85, SH[2] + 1.5, SH[6] + 0.35, SH[8] + 1.25]

def inhale(t, d, g=0.12):  # the "aaah..." build-up: a breathy rising hiss
    n = int(d * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(d), 700, 5000) * (tt / d) ** 1.5, g=g)
    put(mus, t, np.sin(2 * np.pi * np.cumsum(300 + 500 * (tt / d) ** 2) / SR) * (tt / d) * 0.4, g=0.05)
def choo(t, g=0.5, big=1.0):  # the blast: a wind burst, a low thump and a cymbal-ish splash
    put(fx, t, whoosh(0.9 * big, 200, 5000), g=g); thump(t, 0.35 * big)
    n = int(1.0 * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(1.0), 3000, 12000) * np.exp(-tt / 0.25), g=0.12 * big)
def snip(t, g=0.18):  # scissors
    n = int(0.05 * SR); put(fx, t, bp(noise(0.05), 3000, 9000) * env(n, 0.001, 0.015), g=g, pan=0.3)

# --- S0: groove from the first frame; a little sneeze and a gust of petals
groove(0.0, SH[2] + 0.4, gain=0.8)
inhale(0.25, 0.6); choo(CHOO[0], 0.35, 0.7)
# --- S1: Zoe's flower: a sparkly celesta, then the nose starts twitching
for k, m in enumerate([79, 83, 86]): put(mus, SH[1] + 0.3 + k * 0.15, celesta(m), g=0.08)
# --- S2: "Aaah... aaaah..." the music drops out, the build-up, CHOOO: the big blast, every petal flies
inhale(SH[2] + 0.3, 1.2, 0.14)
choo(CHOO[1], 0.6, 1.3); hit(CHOO[1], 0.35)
groove(CHOO[1] + 0.3, SH[4] - 0.05, gain=0.85)
# --- S3: the barber: a jaunty pizz walk in, snip snip
for k in range(4): put(mus, SH[3] + k * 0.25, pizz(48 + (0, 4, 7, 12)[k]), g=0.3)
for k in range(10): snip(SH[3] + 0.5 + k * 0.21)
# --- S4: "But then..." the groove stops: snips, tiny tickles (a high wobble), the nose twitches
put(mus, SH[4] + 0.1, tone(hz(60), 0.5, ((1, 1),), d=0.3) * np.linspace(1, 0.1, int(0.5 * SR)), g=0.12)
for k in range(12): snip(SH[4] + 0.2 + k * 0.22, 0.14)
for k in range(4): put(mus, SH[4] + 1.5 + k * 0.4, marimba(84 + (k % 2) * 3, 0.15), g=0.08)
inhale(SH[4] + 1.6, 1.5, 0.08)
# --- S5: "Don't you dare!" a stern pizz, a tense tremolo while Max wobbles on the edge
put(mus, SH[5] + 0.3, pizz(43), g=0.4); put(mus, SH[5] + 0.6, pizz(43), g=0.35)
put(mus, SH[5] + 0.8, pad([55, 58, 61], 1.4), g=0.08); inhale(SH[5] + 0.6, 1.6, 0.12)
# --- S6: CHOO! the wig flies (a slide whistle up and down) and lands on the pole (ting)
choo(CHOO[2], 0.55, 1.1); hit(CHOO[2], 0.3)
n = int(1.0 * SR); tt = np.arange(n) / SR
put(mus, CHOO[2] + 0.1, np.sin(2 * np.pi * np.cumsum(600 + 900 * np.sin(np.pi * tt)) / SR) * np.sin(np.pi * tt) * 0.5, g=0.1)
ting(CHOO[2] + 1.15, 0.25)
groove(SH[7], SH[8] + 0.3, gain=0.8)
# --- S7: "Bless you!" a soft chime
ting(SH[7] + 0.35, 0.12)
# --- S8: the barber sneezes too: music cuts, build-up, CHOOO, the kids slide back
inhale(SH[8] + 0.3, 0.9, 0.12)
choo(CHOO[3], 0.6, 1.2); hit(CHOO[3], 0.3)
for k in range(3): put(fx, CHOO[3] + 0.1 + k * 0.12, bp(noise(0.1), 800, 4000) * env(int(0.1 * SR), 0.005, 0.05), g=0.08)
groove(CHOO[3] + 0.5, 27.6, gain=0.9)
# --- S9: the wink, the wig goes back on (pop), a last gust of petals and a warm button
ting(SH[9] + 1.2, 0.2); popfx(SH[9] + 1.3, 0.3)
put(fx, SH[9] + 1.9, whoosh(0.8, 300, 3000), g=0.2)
put(mus, SH[9] + 2.3, pad([60, 64, 67, 72], 0.8), g=0.12)
finish()
