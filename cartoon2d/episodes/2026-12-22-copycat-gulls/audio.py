# Score + sound effects for "What if seagulls copied EVERYTHING you did?" (times: shot starts and key moments in film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(29.4); from sound import *
SH = [0, 3.0, 5.8, 8.4, 11.4, 14.4, 17.0, 19.6, 22.8, 26.0]
WAVE0, LAND0 = 0.5, 1.5
JUMP1 = SH[1] + 1.5
SPIN2 = SH[2] + 0.75
TWEET3 = [SH[3] + 0.25, SH[3] + 0.55]
TWEET4 = SH[4] + 0.35
STOMP5 = [SH[5] + 0.3, SH[5] + 0.75]
TONGUE6 = SH[6] + 0.5

def squawk(t, g=0.1, hi=1.0, pan=0.3):  # a gull's "kyow": a nasal tone that jumps up then falls, with a rasp
    d = 0.28; n = int(d * SR); tt = np.arange(n) / SR
    f = hi * (900 + 700 * np.minimum(1, tt / 0.05) - 900 * np.maximum(0, tt - 0.05) / d)
    x = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 2, 3, 4)) + bp(noise(d), 1500, 5000) * 0.3
    put(fx, t, x * np.sin(np.pi * tt / d) ** 0.6, g=g, pan=pan)
def flap(t, g=0.08, n=4):  # wing beats
    for k in range(n): put(fx, t + k * 0.07, bp(noise(0.06), 300, 2500) * env(int(0.06 * SR), 0.004, 0.02), g=g, pan=0.4)
def tweet(t, g=0.13, d=0.3, f0=2600, pan=0.0):  # a whistle: a trilled high tone
    n = int(d * SR); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(f0 + 180 * np.sign(np.sin(2 * np.pi * 28 * tt))) / SR) + bp(noise(d), 2000, 6000) * 0.25
    put(fx, t, x * np.minimum(1, tt / 0.01) * np.minimum(1, (d - tt) / 0.03), g=g, pan=pan)
def boing(t, f0=180, f1=420, d=0.5, g=0.3):
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 + (f1 - f0) * np.minimum(1, tt / 0.08) + 60 * np.sin(2 * np.pi * 14 * tt) * np.exp(-tt / 0.2)
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (d * 0.45)), g=g)
def stomp(t, g=0.3):
    thump(t, g); put(fx, t, bp(noise(0.12), 200, 2500) * env(int(0.12 * SR), 0.002, 0.05), g=g * 0.4)
def raspberry(t, g=0.18, d=0.5):  # "pbbbt": a buzzy low flutter
    n = int(d * SR); tt = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * np.cumsum(140 + 30 * np.sin(2 * np.pi * 22 * tt)) / SR)) * 0.5 + bp(noise(d), 200, 1500) * 0.5
    put(fx, t, x * np.sin(np.pi * tt / d) ** 0.5, g=g)
def waves(t0, t1, g=0.03):  # the sea in the background
    d = t1 - t0; n = int(d * SR); tt = np.arange(n) / SR
    put(fx, t0, bp(noise(d), 200, 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 3.1)) * np.minimum(1, tt / 0.5) * np.minimum(1, (d - tt) / 0.5), g=g)

waves(0, 29.4)
# --- S0: a bouncy groove from the first frame; the gull waves back (flap + squawk), three more swoop in
groove(0.0, SH[4] - 0.1, gain=0.7)
flap(WAVE0 + 0.4); squawk(WAVE0 + 0.5, 0.1)
for k in range(3): put(fx, LAND0 + k * 0.15 - 0.6, whoosh(0.5, 400, 3000), g=0.07, pan=0.5); flap(LAND0 + k * 0.15, 0.06, 3); squawk(LAND0 + k * 0.15 + 0.2, 0.07, 1.05 + 0.08 * k)
for k, m in enumerate([72, 76, 79]): put(mus, 2.3 + k * 0.07, celesta(m), g=0.08)
# --- S1: Max hops (boing), the gull hops a beat later (a smaller boing), a surprised squawk
boing(JUMP1, 200, 460, 0.45, 0.2); boing(JUMP1 + 0.35, 300, 640, 0.4, 0.14); squawk(JUMP1 + 0.5, 0.09, 1.2)
# --- S2: Zoe spins (whoosh) and the row of gulls spins one after another: a rising run of notes
put(fx, SPIN2, whoosh(0.5, 500, 4000), g=0.16)
for k in range(5):
    t = SPIN2 + 0.35 + k * 0.14
    put(fx, t, whoosh(0.35, 700, 5000), g=0.06, pan=0.1 * k); put(mus, t + 0.1, marimba([72, 74, 76, 79, 84][k], 0.3), g=0.14)
# --- S3: the lifeguard strides in; two whistle blasts; the groove halts
for k in range(3): put(fx, SH[3] + k * 0.17, bp(noise(0.08), 80, 700) * env(int(0.08 * SR), 0.002, 0.025), g=0.12)
for tw in TWEET3: tweet(tw, 0.16)
# --- S4: "But then..." a pizz stop, then a dozen tiny whistles, higher and scrappier, a cacophony
put(mus, SH[4] + 0.02, pizz(36), g=0.45); put(mus, SH[4] + 0.1, pad([48, 51, 55], 1.0), g=0.05)
for k in range(6):
    for r in range(5):
        tweet(TWEET4 + k * 0.06 + r * 0.5, 0.05, 0.18, 3200 + 300 * k, pan=-0.6 + 0.24 * k)
for k in range(3): squawk(TWEET4 + 1.6 + k * 0.2, 0.06, 1.1 + 0.1 * k)
# --- S5: two angry stomps, then the gulls stomp back (lighter), a squawk of "back at you"
groove(SH[5] + 1.6, SH[6] - 0.1, gain=0.5)
for s in STOMP5: stomp(s, 0.3)
for s in STOMP5: stomp(s + 0.35, 0.12); stomp(s + 0.4, 0.1)
squawk(SH[5] + 1.6, 0.09, 1.0)
# --- S6: "Copy THIS!" a raspberry (pbbt), then three little gull raspberries, higher
raspberry(TONGUE6, 0.2)
for k in range(3): raspberry(TONGUE6 + 0.35 + k * 0.1, 0.08, 0.3)
put(mus, TONGUE6 + 0.9, celesta(84), g=0.08)
# --- S7-S9: the dance party: a fuller groove at 120 bpm (the dance beat in film.js), handclaps, squawks on the beat
MEL = [72, 76, 79, 76, 81, None, 79, 76, 74, 77, 81, 77, 79, None, 76, None]
groove(SH[7], 29.0, gain=0.95, MEL=MEL)
for b in range(int((29.0 - SH[7] - 0.5) / 0.5)):
    t = SH[7] + 0.5 + b * 0.5
    if b % 2 == 1: put(fx, t, bp(noise(0.05), 1000, 5000) * env(int(0.05 * SR), 0.001, 0.02), g=0.12)
    if b % 4 == 2: squawk(t, 0.04, 1.0 + 0.1 * (b % 3))
shimmer(SH[8] + 1.4, SH[8] + 2.4, 0.05)
put(mus, SH[8] + 1.4, sweep_ := np.sin(2 * np.pi * np.cumsum(np.linspace(400, 1200, int(0.4 * SR))) / SR) * np.linspace(1, 0, int(0.4 * SR)), g=0.06)
squawk(SH[9] + 1.95, 0.08, 1.15)
put(mus, 29.0, pad([60, 64, 67, 72], 0.4), g=0.14); put(mus, 29.0, celesta(84), g=0.1); put(mus, 29.0, pizz(48), g=0.4)
finish()
