# Score + sound effects for "What if your toy robot did EVERYTHING you said?" (times: shot starts in film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(29.4); from sound import *
SH = [0, 3.0, 5.6, 8.8, 12.2, 15.6, 18.6, 21.0, 23.6, 26.2]
JUMP, LAND, POP = SH[1] + 1.3, SH[2] + 0.3, SH[2] + 2.35
TK = [SH[4] + x + 0.16 for x in (1.0, 1.35, 1.7, 2.05, 2.4)]          # the five grabs
THROW = [SH[5] + x for x in (1.35, 1.45, 1.55, 1.65, 1.75)]           # the five things thrown back (land 0.5 s later)
BONK = THROW[4] + 0.5

def sweep(f0, f1, d, shape=1.0):  # a sine gliding from f0 to f1
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * (tt / d) ** shape) / SR)
def beep(t, notes=(84, 91), step=0.09, g=0.12):  # the robot's bleeps: square-ish tones
    for k, m in enumerate(notes):
        n = int(step * SR); tt = np.arange(n) / SR; x = np.sign(np.sin(2 * np.pi * hz(m) * tt)) * 0.5 + np.sin(2 * np.pi * hz(m) * tt) * 0.5
        put(fx, t + k * step, x * np.minimum(1, tt / 0.004) * np.minimum(1, (step - tt) / 0.01), g=g, pan=0.15)
def boing(t, f0=180, f1=420, d=0.5, g=0.3):  # a spring: a pitch wobble that dies away
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 + (f1 - f0) * np.minimum(1, tt / 0.08) + 60 * np.sin(2 * np.pi * 14 * tt) * np.exp(-tt / 0.2)
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (d * 0.45)), g=g)
def servo(t, d, g=0.08):  # telescopic arm whirr
    n = int(d * SR); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(220 + 140 * tt / d + 20 * np.sin(2 * np.pi * 30 * tt)) / SR) * 0.6 + bp(noise(d), 1500, 4000) * 0.4
    put(fx, t, x * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.05), g=g)
def tweet(t, d=0.32, g=0.14):  # the coach's whistle, a trilled high tone
    n = int(d * SR); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(2600 + 180 * np.sign(np.sin(2 * np.pi * 28 * tt))) / SR) + bp(noise(d), 2000, 6000) * 0.25
    put(fx, t, x * np.minimum(1, tt / 0.01) * np.minimum(1, (d - tt) / 0.03), g=g)
def bonk(t, g=0.4):  # a ball on a head: a hollow knock
    put(fx, t, tone(320, 0.3, ((1, 1), (2.3, 0.4)), d=0.06) + bp(noise(0.3), 200, 1500) * env(int(0.3 * SR), 0.001, 0.03), g=g)
def clang(t, g=0.25):  # metal robot landing
    put(fx, t, steel(76) + steel(83) * 0.6, g=g)
def zip_(t, g=0.22):  # a super-fast dash
    put(fx, t, whoosh(0.26, 900, 7000), g=g, pan=0.2)
def step(t, g=0.12):
    put(fx, t, bp(noise(0.08), 80, 700) * env(int(0.08 * SR), 0.002, 0.025), g=g)

# --- S0: the lid pops, the robot springs out (BOING), flips (whoosh), lands, ta-da; music from the first frame
groove(0.0, JUMP - 0.3, gain=0.8)
popfx(0.0, 0.45); boing(0.02, 200, 520, 0.6, 0.35); shimmer(0.0, 1.0, 0.05)
put(fx, 0.15, whoosh(0.6, 400, 4000), g=0.2)
thump(0.85, 0.35); clang(0.86, 0.15); step(1.2, 0.1)
for k, m in enumerate([72, 76, 79, 84]): put(mus, 1.1 + k * 0.06, celesta(m), g=0.1)
beep(1.3, (79, 84, 91))
# --- S1: "Robot, jump!" beep-boop, the springs squeeze, BOING up into the sky; a twinkle
beep(SH[1] + 0.95, (88, 81))
boing(JUMP - 0.35, 300, 160, 0.35, 0.18)
boing(JUMP, 160, 700, 0.8, 0.45); put(fx, JUMP, whoosh(0.7, 600, 6000), g=0.25)
put(mus, JUMP + 0.05, sweep(400, 1600, 0.7, 2) * np.linspace(1, 0, int(0.7 * SR)), g=0.06)
ting(SH[1] + 1.3 + 0.95, 0.25)
# --- S2: a falling whistle, CLANG-THUMP, dizzy wobble; "give me a hand!" whirr... POP, the hand comes off
put(mus, SH[2] - 0.35, sweep(1800, 500, 0.65) * np.linspace(0.3, 1, int(0.65 * SR)), g=0.06)
thump(LAND, 0.55); hit(LAND, 0.35); clang(LAND + 0.01, 0.25)
n = int(0.7 * SR); tt = np.arange(n) / SR; put(fx, LAND + 0.15, np.sin(2 * np.pi * np.cumsum(500 + 200 * np.sin(2 * np.pi * 6 * tt)) / SR) * np.exp(-tt / 0.4), g=0.07)
groove(LAND + 0.4, SH[3] + 1.2, gain=0.7)
beep(SH[2] + 1.65, (84, 88))
servo(SH[2] + 1.75, POP - SH[2] - 1.75)
popfx(POP, 0.5); boing(POP + 0.02, 400, 260, 0.4, 0.2)
for k, m in enumerate([79, 83, 86]): put(mus, POP + 0.4 + k * 0.08, marimba(m, 0.3), g=0.12)
# --- S3: the coach jogs in (steps), TWEET TWEET, the hand clicks back on; "take five!" the robot scans
for k in range(6): step(SH[3] + 0.05 + k * 0.19)
tweet(SH[3] + 0.38); tweet(SH[3] + 0.75)
popfx(SH[3] + 0.45, 0.2)
beep(SH[3] + 2.65, (84, 86, 88, 91, 96), 0.06, 0.1)
# --- S4: "But then..." the groove stops dead; five zips, each grab a pop and a rising note: 1 2 3 4 5
put(mus, SH[4] + 0.02, pizz(36), g=0.5); put(mus, SH[4] + 0.1, pad([48, 51, 55], 1.0), g=0.06)
for k, tk in enumerate(TK):
    zip_(tk - 0.16); popfx(tk, 0.28)
    put(mus, tk, marimba([72, 76, 79, 84, 88][k], 0.5), g=0.22); put(mus, tk, celesta([84, 88, 91, 96, 100][k]), g=0.06)
for k in range(3): step(TK[3] + 0.15 + k * 0.35, 0.1)
boing(TK[2] + 0.05, 250, 330, 0.35, 0.12)   # the afro poofs up
hit(TK[4] + 0.3, 0.3); beep(TK[4] + 0.35, (91, 96, 91))
# --- S5: "Hey! Give those back!" hop hop hop; everything flies back (whooshes) and lands: snap, ting, thump... BONK
for k in range(5): step(SH[5] + 0.1 + k * 0.35, 0.12)
groove(SH[5] + 1.25, SH[6] - 0.1, gain=0.75)
for k, tw in enumerate(THROW): put(fx, tw, whoosh(0.4, 500, 5000), g=0.12, pan=0.3)
popfx(THROW[0] + 0.5, 0.2); ting(THROW[1] + 0.5, 0.15); step(THROW[2] + 0.5, 0.2); step(THROW[3] + 0.5, 0.2)
bonk(BONK, 0.5); hit(BONK, 0.2); ting(BONK + 0.05, 0.15)
put(fx, BONK + 0.4, tone(240, 0.2, ((1, 1),), d=0.04), g=0.15)
# --- S6: "Robot, cheer her up!" zip, whirr up, a slide-whistle LIFT
zip_(SH[6] + 0.9); servo(SH[6] + 1.3, 0.45); boing(SH[6] + 1.5, 220, 300, 0.3, 0.1)
put(mus, SH[6] + 1.75, sweep(500, 1400, 0.6, 1) * np.sin(np.pi * np.arange(int(0.6 * SR)) / (0.6 * SR)), g=0.1)
# --- S7: "Whoa! Ha ha ha!" bounce bounce (boings), confetti sparkle, a bright groove
groove(SH[7], SH[8] + 0.6, gain=0.9, MEL=[79, 81, 83, 84, None, 84, 83, 81, 79, None, 76, 79, 81, None, 79, None])
for k in range(5): boing(SH[7] + 0.24 + k * 0.483, 220, 380, 0.3, 0.1)
shimmer(SH[7] + 0.5, SH[8] - 0.1, 0.05)
beep(SH[7] + 1.6, (91, 96))
# --- S8: set down (thump), "Robot, take a bow!" zip, the snatch (pop), back, a bow and a ta-da
put(mus, SH[8], sweep(1200, 500, 0.45), g=0.05); thump(SH[8] + 0.45, 0.3)
zip_(SH[8] + 1.15); popfx(SH[8] + 1.45, 0.35); zip_(SH[8] + 1.5)
for k, m in enumerate([72, 76, 79, 84]): put(mus, SH[8] + 2.0 + k * 0.07, celesta(m), g=0.1)
# --- S9: "My bow! What would YOU tell a robot?" the groove plays out, a wink (ting) and a warm button
groove(SH[9], 28.6, gain=0.75)
ting(SH[9] + 2.3, 0.25); beep(SH[9] + 2.4, (91, 88, 96))
put(mus, 28.4, pad([60, 64, 67, 72], 1.0), g=0.14); put(mus, 28.4, celesta(84), g=0.1); put(mus, 28.4, pizz(48), g=0.4)
finish()
