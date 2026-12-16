# Score + sound effects for "What if every puddle was a portal?" (times: shot starts in film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(28.6); from sound import *
SH = [0, 3.2, 5.6, 8.6, 11.4, 14.4, 16.6, 19.6, 22.8, 25.8]

def rainbed(t0, t1, g=0.05):  # soft rain hiss + random drips
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR
    put(fx, t0, bp(noise(t1 - t0), 1500, 9000) * np.minimum(1, tt / 0.3) * np.minimum(1, (t1 - t0 - tt) / 0.6), g=g)
    t = t0
    while t < t1 - 0.1:
        put(fx, t, tone(rng.uniform(1400, 2600), 0.06, ((1, 1),), d=0.02), pan=rng.uniform(-0.7, 0.7), g=0.03); t += rng.uniform(0.08, 0.3)
def plunge(t, g=0.5):  # into the puddle: a deep "bloop" + splash
    n = int(0.5 * SR); tt = np.arange(n) / SR; f = 520 * np.exp(-tt / 0.08) + 120
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.12) * 0.8 + bp(noise(0.5), 400, 6000) * np.exp(-tt / 0.06), g=g)
def popout(t, g=0.45):  # out of the other puddle: rising "bloop" + spray
    n = int(0.4 * SR); tt = np.arange(n) / SR; f = 180 + 700 * (tt / 0.4) ** 0.6
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.15) * 0.7 + bp(noise(0.4), 1200, 8000) * np.exp(-tt / 0.08), g=g)
def portal(t, dur=0.4, g=0.08):  # the shimmer of a puddle turning into a portal
    n = int(dur * SR); tt = np.arange(n) / SR
    put(mus, t, (np.sin(2 * np.pi * 1320 * tt) + 0.5 * np.sin(2 * np.pi * 1980 * tt)) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * tt)) * np.sin(np.pi * tt / dur), g=g)
def step(t, g=0.12):  # wet footstep
    n = int(0.08 * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(0.08), 600, 5000) * np.exp(-tt / 0.025), pan=rng.uniform(-0.2, 0.2), g=g)
def box(t, g=0.3):  # a parcel landing
    put(fx, t, bp(noise(0.12), 120, 1500) * env(int(0.12 * SR), 0.002, 0.04) + tone(110, 0.12, ((1, 1),), d=0.05), g=g)

rainbed(0, SH[7] + 1.4)
# --- S0: groove from the first frame; Max jumps into A... out of B
groove(0.0, SH[4] - 0.05, gain=0.9)
portal(0.8, 0.35); put(fx, 0.6, whoosh(0.35, 400, 3000), g=0.25)
plunge(1.05); popout(1.55)
put(mus, 1.55, marimba(84, 0.4), g=0.2); ting(1.9, 0.15)
# --- S1: Zoe, amazed: a record-stop and a pizz
put(mus, SH[1] + 0.1, tone(hz(72), 0.35, ((1, 1),), d=0.2) * np.linspace(1, 0.2, int(0.35 * SR)), g=0.14)
# --- S2: Max puffs his cheeks (a cheeky "boop"), dives into B, out of C behind Zoe
put(fx, SH[2] + 0.8, tone(300, 0.25, ((1, 1), (2, 0.3)), d=0.1), g=0.15)
portal(SH[2] + 1.1, 0.3); plunge(SH[2] + 1.35); popout(SH[2] + 2.05); hit(SH[2] + 2.15, 0.25)
# --- S3: chain of hops
for k, tt_ in enumerate([0.95, 1.45]): plunge(SH[3] + tt_, 0.4)
for k, tt_ in enumerate([1.4, 1.9]): popout(SH[3] + tt_, 0.38)
for k, m in enumerate([72, 76, 79, 84]): put(mus, SH[3] + 0.95 + k * 0.24, marimba(m, 0.3), g=0.15)
# --- S4: the mail carrier trudges in: tired tuba-ish steps, a sigh of a melody
put(mus, SH[4], pad([53, 57, 60], 3.0), g=0.1)
for k in range(6): step(SH[4] + 0.1 + k * 0.28)
for k, m in enumerate([60, None, 58, None, 57, 55]):
    if m: put(mus, SH[4] + 0.2 + k * 0.4, pizz(m - 12), g=0.32)
# --- S5: "Use the puddles!" — idea!
ting(SH[5] + 0.3, 0.2); portal(SH[5] + 0.6, 0.5, 0.07)
# --- S6: Express delivery: plop plop plop... pop pop pop on the doorstep
groove(SH[6], SH[7] + 0.4, gain=1.0)
for d in [0.55, 0.95, 1.3, 1.62, 1.92]:
    plunge(SH[6] + d + 0.3, 0.3); popfx(SH[6] + d + 0.55, 0.25); box(SH[6] + d + 0.8, 0.18)
# --- S7: "But then..." the music stops, the rain fades, warm sunny pad; puddles shrink with a falling whistle
put(mus, SH[7] + 0.4, pad([60, 64, 67, 72], 2.8), g=0.12)
shimmer(SH[7] + 0.5, SH[7] + 1.6, g=0.06)
n = int(1.6 * SR); tt = np.arange(n) / SR; f = 1400 * (300 / 1400) ** (tt / 1.6)
put(fx, SH[7] + 1.0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / 0.05) * np.minimum(1, (1.6 - tt) / 0.1), g=0.07)
put(mus, SH[7] + 2.4, pizz(36), g=0.4)
# --- S8: watering can, the new puddle, the parcel pops up into his arms
groove(SH[8] + 0.3, 28.4, gain=0.85)
put(fx, SH[8] + 0.9, bp(noise(1.1), 1500, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * np.arange(int(1.1 * SR)) / SR)), g=0.07)
popout(SH[8] + 2.15, 0.45); box(SH[8] + 2.55, 0.3); ting(SH[8] + 2.6, 0.15)
# --- S9: the wink (a glint), the cheer, Max dives in again (the loop)
ting(SH[9] + 0.8, 0.25); put(mus, SH[9] + 0.8, celesta(88), g=0.12)
put(fx, SH[9] + 1.5, tone(300, 0.25, ((1, 1), (2, 0.3)), d=0.1), g=0.15)
plunge(SH[9] + 2.2, 0.5)
finish()
