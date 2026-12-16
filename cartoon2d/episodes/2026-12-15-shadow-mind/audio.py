# Score + sound effects for "What if your shadow had a mind of its own?" (times = shot starts in film.js)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import sound; sound.start(30.6); from sound import *
SH = [0, 3.6, 7.4, 10.4, 14.0, 16.8, 20.6, 23.0, 25.2]

# --- S0 hook: mystery (A minor, celesta + low pad), shadow wakes at 0.5
put(mus, 0.0, pad([45, 52, 57, 60], 3.4), g=0.16)
for k, m in enumerate([81, 84, 88, 86, 84, 81, 79, 81]):
    put(mus, 0.45 + k * 0.32, celesta(m), pan=0.4 * np.sin(k), g=0.2)
put(fx, 0.5, spooky(57), g=0.18); shimmer(0.5, 1.0, 0.1); shimmer(0.95, 2.0, 0.06, 91)
put(fx, 2.35, whoosh(0.9, 200, 1500), g=0.3)
groove(SH[1], SH[2] + 1.0)
# cone toss + catch
put(fx, SH[1] + 2.1, whoosh(0.35, 600, 4000), g=0.25); put(fx, SH[1] + 2.45, tone(hz(84), 0.3, ((1, 1), (3, 0.2)), d=0.08), g=0.18)
# S2: shadow snatch -> poof, record-stop drop into sneaky pizz
popfx(SH[2] + 1.05, 0.45)
put(mus, SH[2] + 1.0, tone(hz(72), 0.4, ((1, 1),), d=0.2) * np.linspace(1, 0.2, int(0.4 * SR)), g=0.16)
for k, m in enumerate([57, None, 60, None, 63, 62, None, 57]):
    if m: put(mus, SH[2] + 1.5 + k * 0.25, pizz(m), g=0.35)
put(mus, SH[2] + 1.4, pad([45, 51, 57], 3.6), g=0.1)
# S3: sneaky bass walk + tilt whoosh + slurps
for k, m in enumerate([45, 48, 51, 50, 45, 48, 51, 52, 45, 48, 51, 50, 45]):
    put(mus, SH[3] + 0.2 + k * 0.25, pizz(m), g=0.32 if k % 2 == 0 else 0.22)
put(fx, SH[3] + 1.45, whoosh(0.55, 300, 2500), g=0.3)
for k in range(5): slurp(SH[3] + 2.0 + k * 0.32, 0.14)
# S4: angry stomps — groove back, louder
groove(SH[4], SH[5] + 0.6, gain=1.15)
for h in [0.9, 1.45, 2.0]: thump(SH[4] + h + 0.4, 0.5)
put(fx, SH[4] + 0.6, whoosh(0.4, 400, 3000), g=0.2)
# S5: vendor laughs, then cap stolen
put(mus, SH[5] + 0.6, pad([53, 57, 60, 64], 2.0), g=0.12)
put(fx, SH[5] + 1.9, spooky(60), g=0.12); shimmer(SH[5] + 1.9, SH[5] + 2.4, 0.06)
popfx(SH[5] + 2.45, 0.5)
put(fx, SH[5] + 2.7, tone(hz(100), 0.6, ((1, 1), (2.76, 0.5), (5.4, 0.3)), d=0.25), g=0.1); put(fx, SH[5] + 2.7, celesta(96), g=0.2)
# S6: awkward pause — single plinks
for k, m in enumerate([72, 71, 70]): put(mus, SH[6] + 0.3 + k * 0.6, marimba(m, 0.5), g=0.16)
# S7: punch zoom hit
on = SH[7] + 0.6
put(fx, on, tone(55, 0.6, ((1, 1), (2, 0.3)), d=0.15) + bp(noise(0.6), 60, 400) * env(int(0.6 * SR), 0.002, 0.1), g=0.45)
put(fx, on - 0.25, whoosh(0.25, 800, 5000), g=0.25)
put(mus, on, pizz(36), g=0.6); put(mus, on, bp(noise(0.8), 4000, 14000) * env(int(0.8 * SR), 0.002, 0.25), g=0.12)
# S8: shadows wake (mystery) -> walk into sunset (warm waltz-ish celesta) -> button
put(fx, SH[8] + 0.3, spooky(57), g=0.15); shimmer(SH[8] + 0.3, SH[8] + 1.4, 0.08)
put(mus, SH[8] + 0.2, pad([45, 52, 57, 60], 1.6), g=0.13)
put(mus, SH[8] + 1.5, pad([53, 57, 60, 64, 67], 4.0), g=0.15)
for k, m in enumerate([72, 76, 79, 84, 83, 79, 76, 77, 81, 84]):
    put(mus, SH[8] + 1.6 + k * 0.34, celesta(m), pan=-0.4 + k * 0.08, g=0.16)
for k in range(10): put(fx, SH[8] + 1.6 + k * 0.33, bp(noise(0.07), 300, 1500) * env(int(0.07 * SR), 0.002, 0.03), pan=0.3, g=0.12 * (1 - k / 12))
put(mus, SH[8] + 4.9, steel(72), g=0.16); put(mus, SH[8] + 4.9, steel(79), g=0.12); put(mus, SH[8] + 4.9, pizz(36), g=0.4)
finish()
