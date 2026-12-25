"""The whole soundtrack of the film: one theme that begins with three knocks, played by everything there is in a bunker,
and every noise on the frame where it happens (the seconds are those of act0.py ... act10.py).
python film3d/bunker_largo/audio.py OUT [acts, or mix] -> OUT/mix.wav, OUT/stems.npz"""

import functools
import math
import multiprocessing
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
import film3d.lib.score as Q  # noqa: E402
from film3d.bunker_largo import story as Y  # noqa: E402
from film3d.lib.score import F, M, SR, bang, boom, bp, bubbles, celesta, clank, creak, drip, env, groan, guitar, hat, heart, horn, hz, knock, marimba, noise, piano, pizz, pop, rattle, rubble, rush, scratch, snare, splash, squeak, step, strings, tick, timp, tone, upright, whoosh, zap  # noqa: E402

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else H)
N, _ = Y.timing()
TOTAL = N / Y.FPS
SPAN = (Q.smooth(int((TOTAL + 0.5) * SR)) + 0.5) / SR - 0.5
Q.S.start(SPAN, 29)
Q.mus, Q.fx, Q.put, Q.rng, Q.TOTAL = Q.S.mus, Q.S.fx, Q.S.put, Q.S.rng, TOTAL
rng = Q.S.rng
AT = {s["name"]: s["at"] / Y.FPS for s in Y.SHOTS}
LEN = {s["name"]: s["n"] / Y.FPS for s in Y.SHOTS}
guitar = functools.lru_cache(None)(guitar)
celesta = functools.lru_cache(None)(celesta)
pizz = functools.lru_cache(None)(pizz)
strings = functools.lru_cache(400)(strings)
piano = functools.lru_cache(None)(piano)

# ---------------------------------------------------------------- the theme: knock, knock, knock... and an answer
TUNE = [
    [(67, 0.5), (67, 0.5), (67, 1), (76, 2)], [(74, 0.5), (72, 0.5), (69, 1), (72, 2)], [(69, 0.5), (69, 0.5), (69, 1), (77, 2)], [(76, 0.5), (74, 0.5), (72, 1), (74, 2)],
    [(67, 0.5), (67, 0.5), (67, 1), (79, 2)], [(77, 0.5), (76, 0.5), (74, 1), (76, 1), (72, 1)], [(69, 0.5), (72, 0.5), (77, 1), (76, 1), (74, 1)], [(72, 4)],
]  # fmt: skip
C, Am, Fa, G = (48, (60, 64, 67)), (45, (57, 60, 64)), (41, (57, 60, 65)), (43, (59, 62, 67))
CHORD = [(C, C), (Am, Am), (Fa, Fa), (G, G), (C, C), (Am, Am), (Fa, G), (C, C)]


def dark(m):  # the same note in C minor
    return m - 1 if m % 12 in (4, 9) else m


def harmonica(m, d, g=1.0):
    n = int((d + 0.05) * SR)
    x = np.arange(n) / SR
    s = 0
    for det, w in ((1.0, 1.0), (1.004, 0.7), (0.5, 0.28)):
        p = 2 * np.pi * hz(m) * det * x + 0.05 * np.minimum(1, x / 0.3) * np.sin(2 * np.pi * 5.6 * x) * 3
        s = s + w * sum(np.sin(k * p) / k**0.75 * (1.0 if k % 2 else 0.7) for k in range(1, 12) if k * hz(m) < 9000)
    s = bp(s, 330, 5200)
    return 0.20 * g * s * (1 + 0.14 * np.sin(2 * np.pi * 5.6 * x)) * np.minimum(1, x / 0.035) * np.minimum(1, (n / SR - x) / 0.05)


def clap(at, g=0.2):
    for q in (0, 0.012, 0.021):
        F(at + q, bp(noise(0.09), 900, 5200) * env(int(0.09 * SR), 0.0008, 0.018), g)


def through_wall(s):  # heard from the other bunker
    return bp(s, 200, 1300)


LEAD = dict(
    cel=lambda m, d: 0.30 * celesta(m + 12), gtr=lambda m, d: 0.55 * guitar(m, max(0.6, d)), pno=lambda m, d: 0.42 * piano(m, max(1.0, d + 0.4)), mar=lambda m, d: 0.42 * marimba(m + 12), harm=lambda m, d: 0.95 * harmonica(m, d * 0.95),
    wall=lambda m, d: 0.85 * through_wall(harmonica(m, d * 0.95)), hrn=lambda m, d: 1.0 * horn((m - 12, m), d * 0.95), str=lambda m, d: 0.85 * strings((m, m + 12), d * 1.05, 0.06, 0.12, 3600), piz=lambda m, d: 0.42 * pizz(m),
)  # fmt: skip


def theme(a, b=1e9, beat=0.5, lead="cel", comp="gtr", g=1.0, up=0, bar=0, minor=False, gc=1.0, end=8):
    """Bars bar... of the theme from second a, never starting a note after b. comp: gtr arpeggios, pad, oom (bass and off-beat), pno."""
    dk = dark if minor else (lambda m: m)
    x = a
    while x < b - 0.03 and bar < end:
        y = x
        for m, q in TUNE[bar % 8]:
            if y < b - 0.05 and lead:
                M(y, LEAD[lead](dk(m) + up, min(q * beat, b - y)), g, 0.08)
            y += q * beat
        for h, (r, c) in enumerate(CHORD[bar % 8]):
            x0 = x + 2 * h * beat
            r, c = r + up, [dk(m) + up for m in c]
            if x0 > b - 0.1:
                continue
            if comp == "gtr":
                for i, m in enumerate((r, c[0], c[1], c[2])):
                    if x0 + 0.5 * i * beat < b - 0.05:
                        M(x0 + 0.5 * i * beat, guitar(m, 1.1), 0.30 * g * gc, -0.2)
            elif comp == "pno":
                for i, m in enumerate((r, c[1], c[2], c[1] + 12)):
                    if x0 + 0.5 * i * beat < b - 0.05:
                        M(x0 + 0.5 * i * beat, piano(m, 1.4), 0.17 * g * gc, -0.15)
            elif comp == "pad":
                M(x0, strings((r, *c), min(2 * beat, b - x0) * 1.04, 0.15, 0.2, 2200), 0.55 * g * gc)
            elif comp == "oom":
                M(x0, upright(r if h == 0 else r - 5, 0.4), 0.60 * g * gc)
                if x0 + beat < b - 0.05:
                    for i, m in enumerate(c):
                        M(x0 + beat + 0.006 * i, guitar(m, 0.3), 0.20 * g * gc, 0.25)
                    M(x0 + beat, hat(), 0.10 * g * gc, -0.3)
        x += 4 * beat
        bar += 1
    return x


# ---------------------------------------------------------------- people, mice and things
def voz(at, d, f, g=0.2, vow=(700, 1200), pan=0.0, vib=0.0):  # a wordless voice
    n = int(d * SR)
    x = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(np.interp(x, np.linspace(0, d, len(f)), f) * (1 + vib * np.sin(2 * np.pi * 9 * x))) / SR
    s = sum(np.sin(j * ph) / j**0.7 for j in range(1, 14))
    s = bp(s, vow[0] * 0.75, vow[0] * 1.3) + 0.7 * bp(s, vow[1] * 0.85, vow[1] * 1.2) + 0.25 * bp(s, 2300, 3300) + 0.25 * bp(s, 90, 500)
    F(at, s * np.minimum(1, x / 0.03) * np.minimum(1, (d - x) / 0.06), g, pan)


def laugh(at, n=5, f=210, g=0.13, pan=0.0):
    for i in range(n):
        voz(at + 0.17 * i, 0.12, (f * (1.25 - 0.06 * i), f * (1.0 - 0.05 * i)), g * (1 - 0.08 * i), (720, 1250), pan)


def gasp(at, g=0.25, d=0.28, pan=0.0):
    F(at, bp(noise(d), 700, 3800) * np.linspace(0.1, 1, int(d * SR)) ** 1.5 * np.minimum(1, np.linspace(d, 0, int(d * SR)) / 0.03), g, pan)


def snore(at, g=0.22, d=1.1, pan=0.2):
    n = int(d * SR)
    x = np.arange(n) / SR
    rr = np.clip(np.sin(2 * np.pi * (24 + 6 * x / d) * x), 0, 1) ** 1.5
    F(at, (bp(noise(d), 120, 700) * rr + 0.4 * np.sin(2 * np.pi * 82 * x) * rr) * np.sin(np.pi * x / d) ** 0.8, g, pan)
    k = int(0.6 * SR)
    F(at + d + 0.15, bp(noise(0.6), 500, 1900) * np.sin(np.linspace(0, np.pi, k)) ** 2, 0.35 * g, pan)


def munch(at, n=3, g=0.16, pan=0.0, dt=0.19):
    for i in range(n):
        F(at + dt * i, bp(noise(0.07), 500, 3200) * env(int(0.07 * SR), 0.004, 0.018), g * (1 - 0.15 * (i % 2)), pan)


def patter(a, b, rate=16, g=0.07, pan=0.0):  # four very small feet
    x, i = a, 0
    while x < b:
        F(x, tick(1900 + 260 * (i % 3)), g * (0.8 + 0.4 * (i % 2)), pan)
        x += 1 / rate
        i += 1


def both(a, b, g=1.0):  # two noises of different lengths together
    o = np.zeros(max(len(a), len(b)))
    o[: len(a)] += a
    o[: len(b)] += g * b
    return o


def pipe(at, g=0.6, far=False):  # a spoon on a copper pipe; far: from the other side of the wall
    g *= 0.6
    s = tone(742, 0.9, ((1, 1), (2.76, 0.55), (5.4, 0.28), (8.9, 0.10)), a=0.0004, d=0.24)
    s = both(s, tone(212, 0.4, ((1, 1), (2.1, 0.3)), a=0.0008, d=0.07), 0.6)
    if far:
        s = bp(s, 130, 1500) * 1.1
        F(at + 0.07, s * 0.4, g, -0.4)
        F(at + 0.15, s * 0.2, g, 0.4)
    else:
        F(at, tick(3100), 0.5 * g)
    F(at, s, g, -0.15)


def door(at, g=1.0):  # knuckles on steel
    F(at, both(tone(131, 0.9, ((1, 1), (2.32, 0.55), (4.1, 0.32), (6.7, 0.15)), a=0.0006, d=0.20), tone(58, 0.5, d=0.10), 0.7), g)
    F(at + 0.05, bp(noise(0.5), 90, 600) * env(int(0.5 * SR), 0.01, 0.12), 0.18 * g)


def snowstep(at, g=0.16, pan=0.0):
    n = int(0.16 * SR)
    F(at, bp(noise(0.16) * (rng.random(n) < 0.25) * 2, 700, 5200) * np.sin(np.linspace(0, np.pi, n)), g * 1.8, pan)


def wind(a, d, g=0.10, lo=180, hi=900):
    n = int(d * SR)
    x = np.arange(n) / SR
    F(a, bp(noise(d), lo, hi) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * x + 1) * np.sin(2 * np.pi * 0.11 * x)) * np.minimum(1, x / 0.12) * np.minimum(1, (d - x) / 0.12), g)


def hum(a, d, g=0.035, drips=0.5):  # the air of the bunker, and somewhere a drop
    n = int(d * SR)
    x = np.arange(n) / SR
    F(a, (bp(noise(d), 45, 170) + 0.25 * np.sin(2 * np.pi * 50 * x)) * np.minimum(1, x / 0.15) * np.minimum(1, (d - x) / 0.15), g)
    t = a + 0.6 + rng.random()
    while t < a + d - 0.2 and drips:
        drip(t, 0.05, rng.random() - 0.5)
        t += (1.2 + 2.4 * rng.random()) / drips


def birds(a, d, g=0.05):
    t = a + 0.1
    while t < a + d - 0.3:
        f0, k, pan = 2900 + 1700 * rng.random(), 1 + int(4 * rng.random()), rng.random() * 1.4 - 0.7
        for i in range(k):
            n = int(0.09 * SR)
            x = np.arange(n) / SR
            F(t + 0.12 * i, np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.25 * np.sin(np.pi * x / 0.09))) / SR) * np.sin(np.pi * x / 0.09), g, pan)
        t += 0.35 + 0.8 * rng.random()


def rocket(at, g=0.5, up=0.55, pan=0.0):  # whistles, opens, crackles
    n = int(up * SR)
    x = np.arange(n) / SR
    F(at - up, np.sin(2 * np.pi * np.cumsum(700 + 1500 * (x / up) ** 0.7) / SR) * np.sin(np.pi * x / up) ** 1.5 + 0.3 * bp(noise(up), 2000, 7000) * (x / up), 0.10 * g, pan)
    boom(at, 0.75 * g, pan)
    k = int(1.2 * SR)
    F(at + 0.22, bp(noise(1.2) * (rng.random(k) < 0.004) * 9, 1200, 9000) * np.exp(-np.arange(k) / SR / 0.45), 0.55 * g, pan)


def rumble(a, d, g=0.5, pts=((0, 0), (0.3, 1), (1, 1))):
    n = int(d * SR)
    x = np.arange(n) / SR
    F(a, bp(noise(d), 24, 130) * (0.75 + 0.25 * np.sin(2 * np.pi * 7 * x)) * np.interp(x / d, *zip(*pts, strict=True)), g)


def swell(a, d, ms, g=0.9, bright=3200):  # strings that open up to the end of the note
    n = int(d * SR)
    M(a, strings(ms, d, d * 0.85, 0.05, bright) * np.linspace(0.25, 1.0, n), g)


def pad(a, d, ms, g=0.7, bright=2000, at=0.35, rl=0.5):
    M(a, strings(ms, d, at, rl, bright), g)


def wah(at, ms, dt=0.26, last=0.8, g=0.9):  # and the trumpet laughs at them
    for i, m in enumerate(ms):
        d = last if i == len(ms) - 1 else dt * 0.95
        M(at + dt * i, Q.brass(m, d, 1.0), g)
        M(at + dt * i, Q.brass(m - 12, d, 0.7), g)


def tiptoe(a, b, dt=0.21, g=0.30, root=45):
    for i in range(int((b - a) / dt)):
        M(a + dt * i, pizz(root + (0, 7, 3, 7, 6, 7, 3, 7)[i % 8]), g, -0.2 if i % 2 else 0.2)


def act0():  # three knocks
    a = AT["knock"]
    hum(a, AT["title"] - a, 0.05)
    for q in (0.55, 0.95, 1.35):
        door(a + q, 1.15)
    gasp(a + 0.66, 0.22)
    rattle(a + 0.60, 4, 0.05, 2600, 0.05)
    M(a + 1.36, strings((36, 43, 48), 4.4, 0.8, 1.0, 900), 0.9)
    M(a + 2.0, strings((67, 68), 3.7, 1.6, 0.5, 2600), 0.16)
    a = AT["nobody"]
    for i in range(6):
        heart(a + 0.05 + 0.78 * i, 0.55)
    pad(a, 5.3, (36, 43, 51), 0.75, 900)
    M(a + 0.1, strings((74, 75), 5.0, 1.5, 0.4, 2800), 0.14)
    Q.lump(a + 2.02, 0.22, 0.14)  # gulp
    a = AT["wheel"]
    F(a + 1.05, creak(0.4), 0.14)
    a = AT["wall"]
    F(a + 0.15, whoosh(0.8, 200, 1400), 0.14)
    theme(a + 0.35, a + 3.4, 0.52, "cel", None, 0.55, 0, 0, minor=True)
    pad(a + 0.2, 3.3, (36, 48, 55, 63), 0.7, 1200)
    swell(a + 2.9, 1.88, (36, 43, 48, 55, 60, 63), 1.2)
    F(a + 3.5, whoosh(1.28, 150, 3600), 0.40)


def act1():  # the title, the run, fifteen tins
    a = AT["title"]
    for q, g in ((0.12, 0.6), (0.62, 0.45), (3.55, 0.7)):
        boom(a + q, g)
    wind(a, 1.6, 0.12)
    F(a + 0.75, whoosh(0.9, 150, 2400), 0.35)
    for i, (m, q) in enumerate(((55, 1.45), (55, 1.72), (55, 1.99), (63, 2.26))):  # knock, knock, knock... on the whole orchestra
        M(a + q, timp(31 if i < 3 else 36, 1.2), 1.0)
        M(a + q, horn((m - 12, m, m + 7 if i == 3 else m), 0.22 if i < 3 else 1.15), 1.25)
        M(a + q, strings((36, 48, m, m + 12), 0.24 if i < 3 else 1.5, 0.02, 0.1 if i < 3 else 0.5, 3000), 1.1)
    F(a + 2.75, whoosh(1.0, 150, 2000), 0.35)
    F(a + 3.2, Q.shaped(bp(noise(0.5), 90, 240), (0, 0), (0.1, 1), (0.5, 0.4)), 0.15)
    a = AT["run"]
    d = LEN["run"]
    for i in range(int((d + 0.55) / 0.175)):
        M(a + 0.175 * i, timp((33, 33, 40, 33, 36, 33, 40, 33)[i % 8], 0.5), 0.55 if i % 4 == 0 else 0.32)
        M(a + 0.175 * i, strings((57 + (0, 1, 0, 3, 0, 1, 0, 6)[i % 8], 45), 0.16, 0.01, 0.03, 3200), 0.55)
        if i % 2:
            M(a + 0.175 * i, snare(0.08), 0.12)
    for q in (0.35, 2.45, 4.0):
        M(a + q, horn((45, 52, 57), 0.6), 0.8)
    for q in (0.55, 1.95, 3.60):
        boom(a + q, 0.95, 0.3)
        rubble(a + q + 0.25, 0.8, 0.22, 14)
    for i in range(int(d / 0.165)):
        step(a + 0.165 * i, 0.20, pan=0.15 * (-1) ** i)
    wind(a, d, 0.10, 120, 700)
    a = AT["slam"]
    bang(a + 0.55, 1.1)
    clank(a + 0.56, 190, 0.7, 0.9)
    M(a + 0.55, timp(28), 0.9)
    for i in range(5):  # the wheel
        F(a + 0.80 + 0.17 * i, creak(0.16), 0.22)
    clank(a + 1.68, 420, 0.35, 0.3)
    for i in range(4):
        gasp(a + 0.95 + 0.42 * i, 0.12, 0.2, -0.3)
    boom(a + 2.7, 0.75)
    rattle(a + 2.75, 8, 0.05, 2300, 0.10)
    rubble(a + 2.85, 0.7, 0.18, 10)
    hum(a + 0.6, 7.4, 0.05)
    a = AT["dust"]
    pad(a + 0.1, 3.9, (45, 52, 60), 0.45, 1100, 0.9, 0.8)
    for i in range(46):  # the bulb does not make up its mind
        q = 3.05 * i / 46
        if math.sin(q * 43) * math.sin(q * 27) < -0.35:
            zap(a + q, 0.10)
    Q.grit(a + 0.1, 1.6, 0.10)
    F(a + 3.1, tick(3400), 0.25)
    M(a + 3.12, celesta(84), 0.20)
    a = AT["stock"]
    theme(a + 0.05, AT["sum"] + 4.3, 0.46, "gtr", "gtr", 1.05)
    clank(a + 1.52, 520, 0.50, 0.35)
    F(a + 1.55, bp(noise(0.55), 900, 5200) * np.repeat(rng.uniform(0, 1, 60), int(0.55 * SR) // 60 + 1)[: int(0.55 * SR)], 0.13)
    rattle(a + 1.58, 4, 0.06, 1500, 0.10)
    F(a + 0.75, whoosh(0.7, 300, 1500), 0.10)
    hum(a, AT["count"] - a, 0.035)
    a = AT["sum"]
    for i in range(15):
        scratch(a + 0.22 + 2.0 * i / 14.5, 0.17)
    M(a + 4.55, piano(40, 1.6), 0.45)
    M(a + 4.55, piano(47, 1.6), 0.30)


def act2():  # the thief
    a = AT["count"]
    hum(a, AT["trap"] - a, 0.035)
    for i in range(6):
        F(a + 0.22 + 0.366 * i, tick(1500 + 90 * i), 0.20)
        M(a + 0.22 + 0.366 * i, pizz(60 + (0, 2, 3, 5, 7, 8)[i]), 0.40)
    gasp(a + 2.42, 0.20)
    wah(a + 2.75, (58, 57), 0.24, 0.45, 0.7)
    a = AT["stare"]
    for q, m in ((0.0, 40), (1.32, 40), (2.68, 40)):
        M(a + q, guitar(m, 1.6), 0.95, 0.1)
        M(a + q + 0.02, guitar(m + 7, 1.4), 0.55, 0.1)
    for i, (m, q) in enumerate(((76, 0.55), (75, 0.75), (76, 0.95), (71, 1.75), (76, 2.05), (77, 2.90), (76, 3.15), (71, 3.40))):
        Q.whistle(a + q, (m + 12,), 0.20 if i % 3 != 2 else 0.42, 0.10)
    tiptoe(a + 3.0, a + 4.05, 0.13, 0.20, 40)
    F(a + 1.25, whoosh(0.12, 500, 3000), 0.18)
    F(a + 2.61, whoosh(0.12, 500, 3000), 0.18)
    a = AT["sleep"]
    theme(a + 0.05, a + 3.0, 0.42, "cel", None, 0.42)
    pad(a, 3.8, (48, 55, 64), 0.35, 1200)
    snore(a + 0.1, 0.12, 0.6, -0.3)
    snore(a + 1.05, 0.12, 0.6, 0.3)
    for q, m in ((0.76, 76), (1.96, 79), (3.05, 72), (3.10, 84)):
        pop(a + q, m, 0.25)
    a = AT["cangoes"]
    tiptoe(a + 0.40, a + 3.9, 0.165, 0.34, 48)
    for i in range(11):
        F(a + 0.45 + 0.33 * i, bp(noise(0.16), 700, 3600) * np.sin(np.linspace(0, np.pi, int(0.16 * SR))), 0.12, 0.6 - 0.1 * i)
        F(a + 0.50 + 0.33 * i, tone(690, 0.1, ((1, 1), (2.7, 0.4)), a=0.001, d=0.02), 0.07, 0.6 - 0.1 * i)
    pop(a + 2.05, 72, 0.22)
    pop(a + 2.40, 76, 0.22)
    a = AT["thief"]
    F(a + 0.33, tick(2900), 0.35)
    M(a + 0.36, horn((55, 58, 61, 64), 0.32), 1.1)
    squeak(a + 0.40, 100, 0.20)
    squeak(a + 0.52, 103, 0.16)
    theme(a + 1.35, a + 3.75, 0.30, "piz", None, 0.95, 0, 0)
    squeak(a + 2.4, 98, 0.10)
    a = AT["trap"]
    hum(a, AT["drip"] - a, 0.03)
    tiptoe(a + 0.05, a + 2.7, 0.19, 0.26, 43)
    F(a + 0.25, creak(0.45), 0.20)
    knock(a + 1.12, 0.35)
    Q.whistle(a + 1.55, (79, 83, 86), 0.14, 0.07)
    patter(a + 2.80, a + 3.5, 17, 0.08)
    M(a + 3.6, timp(40, 0.4), 0.3)
    for i in range(6):
        M(a + 3.62 + 0.07 * i, snare(0.06), 0.05 + 0.02 * i)
    knock(a + 4.03, 1.2)
    bang(a + 4.03, 0.55)
    M(a + 4.05, horn((50, 53, 56), 0.25), 0.9)
    rattle(a + 4.10, 5, 0.05, 900, 0.10)
    squeak(a + 4.45, 104, 0.18)
    laugh(a + 4.40, 8, 230, 0.10, -0.4)
    voz(a + 4.62, 0.5, (150, 120, 130), 0.07, (420, 900), 0.4)
    theme(a + 5.60, a + 6.45, 0.26, "piz", None, 0.8, 0, 0)
    a = AT["corporal"]
    for i in range(22):  # a parade for somebody ten centimetres tall
        if i % 8 in (0, 2, 3, 4, 6, 7):
            M(a + 0.10 + 0.20 * i, snare(0.07), 0.075 if i % 4 else 0.12, 0.2)
    theme(a + 0.10, a + 4.45, 0.40, "piz", "oom", 0.75, 12)
    for i, (m, q) in enumerate(((79, 0.5), (79, 0.5), (79, 1), (88, 2), (86, 0.5), (84, 0.5), (81, 1), (84, 2), (81, 0.5), (81, 0.5), (81, 1))):
        Q.whistle(a + 0.10 + 0.40 * sum((0.5, 0.5, 1, 2, 0.5, 0.5, 1, 2, 0.5, 0.5, 1)[:i]), (m,), q * 0.38, 0.075)
    clank(a + 1.08, 1500, 0.16, 0.15)
    squeak(a + 1.55, 100, 0.12)
    squeak(a + 1.78, 103, 0.12)
    for i in range(7):
        M(a + 2.32 + 0.035 * i, snare(0.05), 0.06 + 0.012 * i)
    clank(a + 2.58, 640, 0.20, 0.2)
    a = AT["hole"]
    patter(a, a + 2.75, 17, 0.08)
    for i, m in enumerate((72, 75, 79, 74, 77, 81, 75, 79, 84, 87)):
        M(a + 0.15 + 0.29 * i, celesta(m + 7), 0.15, 0.3 * (-1) ** i)
    pad(a, 4.2, (41, 48, 56, 63), 0.55, 1500, 0.8, 0.6)
    squeak(a + 3.0, 101, 0.13)
    patter(a + 3.45, a + 4.0, 20, 0.09)
    M(a + 3.95, celesta(96), 0.22)


def act3():  # the water
    a = AT["drip"]
    hum(a, AT["burst"] - a, 0.05, 0)
    pad(a + 0.2, 4.0, (41, 48, 53), 0.5, 900, 1.2, 0.4)
    drip(a + 0.55, 0.12)
    for q, g in ((2.25, 0.45), (3.32, 0.60)):
        drip(a + q, g, 0, 1150)
    for q in (3.45, 3.62, 3.78, 3.9, 4.0, 4.08):
        clank(a + q, 300 + 40 * rng.random(), 0.35, 0.25)
    groan(a + 3.35, 0.85, 90, 0.35)
    swell(a + 3.0, 1.2, (47, 53, 56, 62), 0.9)
    a = AT["burst"]
    for q in (0.0, 0.1, 0.2, 0.3, 0.38):
        clank(a + q, 330, 0.45, 0.2)
    bang(a + 0.42, 1.0)
    boom(a + 0.43, 0.5)
    rush(a + 0.42, LEN["burst"] - 0.42, 0.55, 250, 6500)
    splash(a + 0.66, 0.7, 0.8)
    voz(a + 0.70, 0.55, (330, 480, 420, 460), 0.17, (600, 1500), 0.3, 0.08)
    b, e = a + 0.42, AT["plug"] + 1.42
    for i in range(int((e - b) / 0.165)):
        if AT["wires"] < b + 0.165 * i < AT["wires"] + 1.75:
            continue
        M(b + 0.165 * i, timp((31, 31, 38, 31, 34, 31, 38, 37)[i % 8], 0.5), 0.50 if i % 4 == 0 else 0.28)
        M(b + 0.165 * i, strings((55 + (0, 1, 0, 3, 0, 6, 3, 1)[i % 8], 43), 0.15, 0.01, 0.03, 3000), 0.50)
    M(b, horn((43, 50, 55, 58), 0.9), 1.0)
    a = AT["rise"]
    rush(a, LEN["rise"], 0.42, 250, 5000)
    bubbles(a, LEN["rise"], 0.14)
    for i in range(3):
        splash(a + 0.35 + 0.74 * i, 0.30, 0.45, -0.3)
    for q, m in ((0.05, 43), (1.95, 46), (3.0, 47)):
        M(a + q, horn((m, m + 7, m + 12, m + 15), 0.7), 0.95)
    a = AT["wires"]
    rush(a, 1.75, 0.16, 150, 1200)
    rush(a + 1.75, LEN["wires"] - 1.75, 0.40, 250, 5000)
    M(a, strings((38, 44, 50, 56), 1.75, 0.2, 0.05, 1800), 0.9)
    M(a, strings((79, 80), 3.4, 0.6, 0.1, 3600), 0.20)
    for q in (1.05, 1.32, 2.3, 2.42, 2.9):
        zap(a + q, 0.55)
        F(a + q, bp(noise(0.22), 2500, 9000) * env(int(0.22 * SR), 0.001, 0.05), 0.35)
    for i in range(4):
        heart(a + 0.05 + 0.42 * i, 0.6)
    a = AT["plug"]
    rush(a, 2.30, 0.40, 250, 5000)
    for i in range(7):
        M(a + 0.10 + 0.19 * i, pizz(67 + (i % 2)), 0.32)
    pop(a + 1.44, 74, 0.5)
    F(a + 1.60, whoosh(0.35, 250, 2600), 0.35)
    swell(a + 1.45, 0.86, (43, 50, 55, 59, 62, 65), 1.1)
    clank(a + 2.30, 360, 1.0, 0.9)
    M(a + 2.30, timp(31), 0.9)
    rush(a + 2.30, 0.62, 0.35, 400, 5000, pts=((0, 1), (0.55, 0)))
    rush(a + 2.85, LEN["plug"] - 2.85, 0.10, 150, 1200)
    b = a + 2.92
    for m in (48, 55, 60, 64, 67, 72):
        M(b, horn((m,), 0.75), 0.42)
    theme(b, AT["drain"] + 0.02, 0.36, "str", "pad", 0.9)
    voz(b, 0.55, (260, 380, 350), 0.15, (700, 1200), 0.3)
    a = AT["drain"]
    rush(a, 2.9, 0.24, 150, 2200, pts=((0, 1), (2.9, 0.1)))
    bubbles(a + 0.4, 2.4, 0.26, 26)
    theme(a + 0.05, a + 2.35, 0.50, "cel", "pad", 0.55, 0, 1)
    F(a + 2.45, creak(0.45), 0.45)
    for q, g in ((2.72, 0.7), (2.95, 1.0), (3.12, 0.6)):
        knock(a + q, g)
    splash(a + 2.98, 0.6, 0.7)
    M(a + 3.3, strings((60, 67, 72, 76), 1.35, 0.9, 0.1, 3000), 0.7)
    a = AT["pantry"]
    for i, m in enumerate((72, 76, 79, 84, 88, 91, 96)):
        M(a + 0.02 + 0.07 * i, celesta(m), 0.24)
    pad(a, 1.45, (48, 55, 64, 67, 72, 79), 1.0, 3800, 0.15, 0.1)
    theme(a + 1.38, a + 4.15, 0.33, "hrn", "oom", 1.0)
    M(a + 1.38, timp(36), 0.8)
    voz(a + 1.42, 0.8, (300, 420, 400, 430), 0.15, (700, 1200), -0.2, 0.02)
    voz(a + 1.52, 0.8, (190, 260, 250, 255), 0.15, (650, 1100), 0.3, 0.02)
    a = AT["open"]
    hum(a, AT["night"] - a, 0.03)
    F(a + 0.06, tone(980, 0.2, ((1, 1), (2.7, 0.5)), a=0.0005, d=0.03), 0.4)
    pop(a + 0.10, 70, 0.5)
    theme(a + 0.1, a + 1.2, 0.28, "piz", None, 0.9)
    munch(a + 0.95, 2)
    wah(a + 1.24, (60, 59, 58), 0.20, 0.36, 0.75)
    F(a + 2.08, tone(980, 0.2, ((1, 1), (2.7, 0.5)), a=0.0005, d=0.03), 0.4)
    pop(a + 2.12, 70, 0.5)
    theme(a + 2.12, a + 3.1, 0.28, "piz", None, 0.9)
    munch(a + 2.95, 2)
    wah(a + 3.20, (58, 57, 56), 0.20, 0.45, 0.75)
    a = AT["beets"]
    wah(a + 1.75, (55, 54, 53, 52), 0.27, 0.70, 1.0)
    munch(a + 0.3, 4, 0.12, -0.3, 0.33)
    munch(a + 0.45, 4, 0.12, 0.3, 0.36)


def act4():  # somebody knocks
    a = AT["night"]
    hum(a, AT["reveal"] + 2.9 - a, 0.05, 0.6)
    pad(a, 5.6, (36, 43, 51, 58), 0.55, 900, 1.5, 0.8)
    snore(a + 0.15, 0.20, 1.0)
    snore(a + 2.35, 0.20, 1.0)
    for q in (3.75, 4.15, 4.55):
        pipe(a + q, 0.75, True)
    gasp(a + 4.0, 0.16)
    M(a + 4.75, strings((67, 68, 74), 1.1, 0.4, 0.3, 2600), 0.25)
    a = AT["ear"]
    pad(a, 3.0, (36, 43, 53), 0.5, 900)
    for q in (1.95, 2.25, 2.55):
        pipe(a + q, 1.0, True)
    M(a + 0.1, celesta(82), 0.10)
    M(a + 0.9, celesta(81), 0.10)
    a = AT["answer"]
    pad(a, 4.6, (41, 48, 56, 60), 0.5, 1200, 0.8, 0.4)
    for q in (1.72, 2.12, 2.52):
        pipe(a + q, 0.80)
    for i in range(4):
        heart(a + 2.95 + 0.5 * i, 0.4)
    for q in (4.75, 5.12, 5.50):
        pipe(a + q, 1.0, True)
    gasp(a + 4.82, 0.18)
    swell(a + 5.0, 1.5, (48, 55, 60, 64, 67, 72), 0.9)
    theme(a + 5.55, a + 6.5, 0.32, "cel", None, 0.75)
    a = AT["reveal"]
    F(a + 0.9, whoosh(2.1, 120, 900), 0.22)
    pad(a, 2.95, (48, 55, 62, 67), 0.7, 1800, 0.3, 0.2)
    F(a + 2.95, tick(2600), 0.4)
    F(a + 3.0, Q.shaped(bp(noise(0.8), 90, 260), (0, 0), (0.08, 1), (0.8, 0)), 0.22)
    pad(a + 2.95, 3.2, (45, 52, 60, 64, 71, 76), 0.95, 3000, 0.12, 0.8)
    for i, m in enumerate((76, 83, 88, 84, 91)):
        M(a + 3.0 + 0.16 * i, celesta(m), 0.20)
    for q in (3.55, 3.85, 5.3):
        pipe(a + q, 0.55, True)
    for q in (4.6, 4.95):
        pipe(a + q, 0.55)
    hum(a + 2.95, AT["candle"] - a - 2.95, 0.03, 0.3)
    a = AT["code"]
    theme(a + 0.02, a + 5.5, 0.44, None, "gtr", 1.25, 5)
    pipe(a + 1.72, 0.55)
    for q in (2.55, 2.82):
        pipe(a + q, 0.55, True)
    for q in (3.75, 4.0, 4.25):
        pipe(a + q, 0.55)
    for i, m in enumerate((84, 81, 77, 72)):
        M(a + 4.45 + 0.17 * i, celesta(m), 0.16)
    a = AT["friends"]
    theme(a + 0.02, a + 5.0, 0.44, "gtr", "gtr", 1.35, 5)
    laugh(a + 0.95, 6, 235, 0.085, 0.35)
    laugh(a + 1.60, 7, 260, 0.070, -0.45)


def act5():  # the snow
    a = AT["candle"]
    hum(a, AT["hatch"] - a, 0.05, 0.3)
    pad(a, 2.6, (45, 52, 57), 0.45, 900, 0.8, 0.2)
    F(a, bp(noise(2.5), 200, 1100) * np.interp(np.arange(int(2.5 * SR)) / SR, [0, 1.6, 2.5], [0.5, 1, 0.2]), 0.035)
    F(a + 2.50, bp(noise(0.35), 300, 2400) * env(int(0.35 * SR), 0.02, 0.10), 0.22)
    M(a + 2.62, timp(28), 0.7)
    pad(a + 2.62, 3.4, (40, 47, 53, 58), 0.85, 1100, 0.3, 0.8)
    gasp(a + 2.80, 0.12)
    a = AT["youdraw"]
    for i in range(9):
        M(a + 0.10 + 0.27 * i, pizz(52 + (i % 2)), 0.32)
    F(a + 2.5, bp(noise(0.3), 1500, 6000) * np.sin(np.linspace(0, np.pi, int(0.3 * SR))), 0.12)
    wah(a + 3.20, (56, 55, 52), 0.22, 0.7, 0.75)
    a = AT["hatch"]
    w = AT["order"] - a
    wind(a + 0.3, w - 0.35, 0.16)
    wind(a + 0.3, w - 0.35, 0.05, 700, 1700)
    F(a + 0.28, creak(0.35), 0.40)
    F(a + 1.10, creak(0.75), 0.45)
    for q in (0.95, 1.2, 1.75):
        F(a + q, bp(noise(0.3), 500, 4500) * env(int(0.3 * SR), 0.01, 0.08), 0.25)
    clank(a + 1.90, 260, 0.45, 0.5)
    M(a + 1.75, strings((45, 57, 64, 69, 73, 76), 2.6, 0.9, 0.3, 3600), 1.0)
    for i, m in enumerate((81, 88, 85, 93, 90, 97)):
        M(a + 2.0 + 0.27 * i, celesta(m), 0.15, 0.4 * (-1) ** i)
    a = AT["beam"]
    pad(a, 4.6, (38, 45, 50, 53), 0.9, 1200, 0.3, 0.2)
    F(a, bp(np.sign(np.sin(2 * np.pi * 66 * np.arange(int(4.6 * SR)) / SR)) + 0.3 * noise(4.6), 60, 420) * np.sin(np.linspace(0, np.pi, int(4.6 * SR))) ** 1.3, 0.12)
    for q in (0.9, 1.9, 2.9, 3.6, 4.1):
        M(a + q, timp(33, 0.8), 0.45)
    gasp(a + 2.6, 0.15)
    a = AT["statue"]
    for p, z in ((0.12, 0.80), (2.02, 2.72)):
        for i in range(3):
            snowstep(a + p + 0.22 * i, 0.26)
        tiptoe(a + p, a + z, 0.17, 0.42, 50)
        M(a + z, strings((62, 63, 69), 0.12, 0.005, 0.05, 4200), 1.0)
        F(a + z - 0.10, whoosh(0.75, 120, 900), 0.42)
        M(a + z + 0.05, strings((74, 75), 1.0, 0.1, 0.3, 3000), 0.18)
        F(a + z + 0.5, tick(1900), 0.10)
    a = AT["air"]
    for i in range(6):
        snowstep(a + 0.38 + 0.13 * i, 0.32)
    F(a + 1.0, whoosh(1.4, 400, 3600), 0.38)
    theme(a + 1.15, a + 3.1, 0.36, "cel", "pad", 0.75)
    pad(a + 3.2, 3.8, (40, 46, 52, 55), 0.75, 1200, 0.6, 0.1)
    F(a + 4.35, creak(0.35), 0.35)
    F(a + 4.85, creak(0.75), 0.42)
    clank(a + 5.70, 260, 0.35, 0.5)
    gasp(a + 4.62, 0.15)
    for i in range(5):
        heart(a + 4.4 + 0.52 * i, 0.5)
    a = AT["blue"]
    M(a + 0.45, horn((43, 50, 55, 58), 1.2), 1.0)
    M(a + 1.85, horn((41, 48, 53, 56), 1.5), 1.05)
    pad(a, 3.8, (31, 43, 50, 55), 0.9, 1400, 0.2, 0.2)
    M(a + 1.85, timp(29), 0.8)
    a = AT["choice"]
    for i in range(9):
        snowstep(a + 0.1 + 0.32 * i, 0.16, 0.3)
    for i in range(9):
        heart(a + 0.10 + 0.52 * i, 0.45 + 0.03 * i)
    pad(a, 2.85, (38, 45, 53, 56), 0.75, 1200, 0.4, 0.05)
    swell(a + 2.85, 1.94, (38, 45, 50, 56, 62, 65), 1.1)
    a = AT["duck"]
    M(a + 0.02, strings((38, 45, 50, 56, 62, 65), 0.42, 0.02, 0.05, 3000), 1.0)
    F(a + 0.42, whoosh(0.25, 400, 3600), 0.35)
    M(a + 0.45, horn((55, 62, 67, 71), 0.8), 1.1)
    for i in range(6):
        F(a + 0.60 + 0.18 * i, whoosh(0.14, 500, 2200), 0.13)
    F(a + 1.72, bp(noise(0.22), 90, 1500) * env(int(0.22 * SR), 0.003, 0.06), 0.45)
    snowstep(a + 1.74, 0.4)
    F(a + 1.50, whoosh(1.4, 100, 1000), 0.60)
    M(a + 1.75, strings((74, 75, 81), 1.4, 0.05, 0.3, 3400), 0.35)
    M(a + 3.0, strings((48, 55, 60, 64), 1.3, 0.7, 0.3, 2000), 0.7)
    a = AT["helmet"]
    pad(a, 3.3, (45, 52, 60, 67), 0.65, 1800, 0.6, 0.5)
    theme(a + 0.6, a + 3.1, 0.55, "cel", None, 0.35, 0, 1)
    for q in (3.35, 3.78):
        clank(a + q, 690, 0.65, 0.35)
    for i in range(3):
        snowstep(a + 4.35 + 0.2 * i, 0.16)
    clank(a + 5.55, 240, 0.40, 0.5)
    F(a + 5.40, creak(0.18), 0.22)
    a = AT["itshim"]
    M(a + 0.05, strings((33, 45, 52, 57), 3.1, 0.3, 0.8, 1400), 0.95)
    for i, m in enumerate((67, 67, 67, 75)):  # the three knocks, in minor
        M(a + 1.55 + 0.30 * i, piano(m, 1.6), 0.50)
    M(a + 1.55 + 0.90, strings((60, 63, 67, 75), 0.8, 0.1, 0.3, 2600), 0.6)


def act6():  # the silence, and the tin
    a = AT["order"]
    hum(a, AT["harmonica"] - a, 0.035, 0.5)
    for i in range(8):
        M(a + 0.15 + 0.22 * i, snare(0.09), 0.10 if i % 4 else 0.16)
    M(a + 0.12, horn((38, 45), 0.35), 0.8)
    M(a + 1.0, horn((37, 44), 0.35), 0.8)
    for q in (1.9, 2.5, 3.1):
        knock(a + q, 0.25)
    M(a + 3.55, timp(28), 0.7)
    a = AT["noanswer"]
    for q in (0.45, 0.85, 1.25):
        pipe(a + q, 0.70, True)
    theme(a + 1.7, a + 5.9, 0.62, "pno", "pno", 0.80, 0, 0, minor=True)
    a = AT["nights"]
    n = LEN["nights"] / 3
    for j in range(3):
        F(a + j * n + 0.05, tick(2400), 0.16)
        for q in (0.22, 0.48, 0.74):
            pipe(a + j * n + q, 0.62 - 0.17 * j, True)
        M(a + j * n + 0.95, piano((60, 58, 56)[j], 1.4), 0.36)
        M(a + j * n, piano((36, 34, 32)[j], 1.6), 0.36)
    a = AT["parcel"]
    for i in range(9):
        F(a + 0.35 + 0.393 * i, bp(noise(0.20), 500, 3000) * np.sin(np.linspace(0, np.pi, int(0.20 * SR))), 0.14)
        F(a + 0.40 + 0.393 * i, tone(620, 0.1, ((1, 1), (2.7, 0.4)), a=0.001, d=0.02), 0.06)
    patter(a + 0.35, a + 3.9, 8, 0.06)
    theme(a + 0.45, a + 4.3, 0.38, "piz", "pad", 0.75, 5)
    squeak(a + 3.95, 101, 0.12)
    a = AT["peach"]
    for i, m in enumerate((77, 81, 84, 89, 93, 96)):
        M(a + 0.75 + 0.075 * i, celesta(m), 0.23)
    pad(a, 3.1, (41, 53, 60, 65, 69), 0.85, 3200, 0.5, 0.3)
    voz(a + 1.9, 0.6, (230, 270, 220), 0.07, (350, 800))
    a = AT["sarge"]
    M(a + 0.3, celesta(84), 0.24)
    M(a + 0.42, celesta(88), 0.24)
    wah(a + 1.78, (52, 51), 0.2, 0.35, 0.6)
    M(a + 2.92, celesta(84), 0.26)
    M(a + 3.04, celesta(88), 0.26)
    M(a + 3.16, celesta(91), 0.26)
    for i in range(6):
        M(a + 0.9 + 0.8 * i, pizz(41 + 5 * (i % 2)), 0.36)
    voz(a + 4.25, 0.7, (120, 150, 125), 0.10, (350, 800))
    a = AT["bow"]
    theme(a + 0.02, a + 2.0, 0.30, "piz", "oom", 0.85, 0)
    for q in (0.35, 0.75, 1.2, 1.55):
        F(a + q, bp(noise(0.14), 1800, 6500) * np.sin(np.linspace(0, np.pi, int(0.14 * SR))), 0.12)
    patter(a + 2.05, a + 4.9, 17, 0.08)
    theme(a + 2.02, a + 5.4, 0.30, "mar", "oom", 0.75, 0, 2)
    F(a + 2.05, bp(noise(2.8), 400, 2200) * (0.5 + 0.5 * np.sin(2 * np.pi * 5.4 * np.arange(int(2.8 * SR)) / SR)), 0.05)
    a = AT["trade"]
    theme(a, a + 4.75, 0.30, "mar", "oom", 0.95, 0)
    theme(a, a + 4.75, 0.30, "piz", None, 0.55, 12)
    for j, p in ((0, -0.4), (0.21, 0.2), (0.37, 0.5)):
        munch(a + 0.4 + j, 9, 0.08, p, 0.47)
    patter(a, a + 4.7, 19, 0.05)
    squeak(a + 1.55, 101, 0.07)
    squeak(a + 3.15, 103, 0.07)


def act7():  # the harmonica
    BEAT = 0.46
    a = AT["harmonica"]
    hum(a, AT["tremble"] - a, 0.03, 0.2)
    s0 = AT["tap"] - 10.5 * BEAT  # the tune lands on the beat of the foot
    theme(a + 0.10, a + 0.95, BEAT, "harm", None, 0.55, 0, 7)
    theme(AT["tap"] - 2 * 4 * BEAT, AT["tap"], BEAT, "harm", None, 0.62, 0, 0)
    a = AT["tap"]
    theme(a, a + 4.05, BEAT, "wall", None, 0.75, 0, 2)
    for i in range(9):
        F(a + BEAT * i, tone(105, 0.12, d=0.03) + 0.5 * bp(noise(0.12), 200, 1600) * env(int(0.12 * SR), 0.002, 0.02), 0.10 + 0.045 * i)
        if i > 3:
            M(a + BEAT * i, upright((45, 45, 41, 41, 43)[i - 4], 0.35), 0.10 * (i - 3))
    squeak(a + 2.1, 100, 0.10)
    F(a + 3.6, whoosh(0.5, 300, 3600), 0.30)
    a = AT["dance"]
    for i in range(20):
        q = a + BEAT * i
        r, c = CHORD[(i // 4) % 8][(i % 4) // 2]
        M(q, tone(62, 0.22, ((1, 1), (1.6, 0.4)), a=0.001, d=0.06), 0.85)
        M(q, upright((r, r + 7, r, r + 4)[i % 4] if r != 45 else (r, r + 7, r, r + 3)[i % 4], 0.4), 0.72)
        if i % 2:
            clap(q, 0.22)
            M(q, snare(0.12), 0.16)
        for k in (0, 0.5):
            if q + k * BEAT < AT["tremble"] - 0.06:
                M(q + k * BEAT, hat(), 0.17 if k else 0.10, 0.3)
        if q + 0.5 * BEAT < AT["tremble"] - 0.12:
            M(q + 0.5 * BEAT, Q.squeeze(c, 0.5 * BEAT * 0.8), 1.0, -0.3)
        step(q, 0.12, pan=0.3 * (-1) ** i)
    theme(a, AT["tremble"] - 0.30, BEAT, "harm", None, 1.05, 0, 0)
    theme(a + 12 * BEAT, AT["tremble"] - 0.30, BEAT, "mar", None, 0.6, 12, 3)
    theme(a + 16 * BEAT, AT["tremble"] - 0.30, BEAT, "str", None, 0.6, 0, 4)
    for q, f in ((0.5, 230), (3.7, 300), (5.6, 240), (7.4, 320)):
        voz(a + q, 0.35, (f, f * 1.6, f * 1.5), 0.13, (700, 1300), 0.4 * math.sin(q * 5))
    squeak(a + 2.2, 102, 0.10)


def act8():  # the ceiling
    a = AT["tremble"]
    hum(a, AT["crack"] - a, 0.045, 0.4)
    theme(a + 0.10, a + 2.65, 0.50, "gtr", "gtr", 0.70)
    munch(a + 2.05, 2, 0.14)
    d = AT["dark"] - a
    rumble(a + 2.75, d - 2.75, 0.95, ((0, 0), (0.35, 0.55), (0.78, 1.0), (0.92, 0.35), (1, 0.12)))
    for i in range(34):
        rattle(a + 3.0 + 0.105 * i, 1, 0.05, 1700 + 900 * rng.random(), 0.10 + 0.05 * min(1, i / 12))
    M(a + 2.75, strings((35, 41, 47), 2.75, 1.2, 0.1, 1200), 1.0)
    swell(a + 3.6, 3.9, (35, 47, 53, 56, 62), 1.2)
    a = AT["fall"]
    for i in range(11):
        M(a + 0.17 * i, timp((29, 29, 30, 29)[i % 4], 0.5), 0.45 + 0.05 * i)
    F(a + 0.9, creak(0.9), 0.55)
    groan(a + 0.5, 1.5, 60, 0.6)
    voz(a + 1.0, 0.5, (170, 230, 210), 0.20, (650, 1100), 0.3)
    bang(a + 2.05, 1.3)
    boom(a + 2.05, 1.3)
    boom(a + 2.22, 0.9)
    M(a + 2.05, timp(24, 2.0), 1.3)
    rubble(a + 2.10, 2.0, 0.65, 46)
    rubble(a + 2.7, 1.7, 0.25, 18)
    a = AT["dark"]
    M(a, strings((86, 87), 3.0, 0.1, 2.0, 5000), 0.09)  # the ears ring
    for q in (0.62, 0.86):
        F(a + q, tick(2500), 0.25)
    Q.grit(a + 0.1, 2.0, 0.14)
    rubble(a + 1.1, 1.3, 0.10, 6)
    pad(a + 1.0, 4.8, (33, 40, 45, 48), 0.65, 900, 1.5, 0.5)
    gasp(a + 0.35, 0.18, 0.35)
    a = AT["push"]
    for q in (0.35, 1.75):
        groan(a + q, 0.75, 80, 0.40)
        F(a + q, creak(0.7), 0.35)
        voz(a + q + 0.05, 0.6, (165, 195, 180), 0.10, (420, 1100), -0.3)
        M(a + q, strings((33, 45, 51), 0.8, 0.5, 0.1, 1600), 0.9)
    knock(a + 1.20, 0.35)
    knock(a + 2.60, 0.35)
    a = AT["sos"]
    for i in range(4):
        step(a + 0.15 + 0.27 * i, 0.12)
    pad(a, 4.8, (33, 40, 48), 0.5, 900, 0.8, 0.8)
    for q in (2.35, 2.52, 2.69, 3.00, 3.30, 3.60, 3.95, 4.12, 4.29):
        pipe(a + q, 0.80)
    a = AT["silence"]  # nothing at all
    M(a + 2.7, piano(57, 2.4), 0.42)
    M(a + 3.7, piano(60, 2.4), 0.36)
    M(a + 4.7, piano(59, 2.4), 0.34)
    M(a + 5.6, piano(52, 2.6), 0.38)
    a = AT["crack"]
    for q, g in ((0.62, 0.65), (1.95, 0.85), (3.05, 1.05)):
        bang(a + q, g)
        M(a + q, timp(29, 1.4), g)
        rubble(a + q + 0.05, 0.7, 0.35 * g, 16)
    gasp(a + 0.75, 0.18)
    swell(a + 1.6, 2.69 + 0.25, (41, 48, 53, 60, 65), 0.95)
    a = AT["break"]
    for q, g in ((0.25, 0.9), (1.05, 1.1), (1.85, 1.5)):
        bang(a + q, g)
        M(a + q, timp(31, 1.6), g)
        M(a + q, horn({0.25: (43, 50, 55), 1.05: (45, 52, 57), 1.85: (48, 55, 60, 64, 67)}[q], 0.45 if q < 1.5 else 1.6), 1.1)
    boom(a + 1.86, 1.0)
    rubble(a + 1.90, 1.6, 0.6, 40)
    M(a + 1.85, strings((48, 55, 64, 67, 72, 76, 79), 2.7, 0.05, 0.8, 3800), 1.2)
    theme(a + 2.95, a + 4.6, 0.40, "cel", None, 0.7)
    a = AT["lift"]
    hum(a, AT["one"] - a, 0.03, 0.2)
    F(a + 0.4, bp(noise(0.4), 900, 4000) * np.sin(np.linspace(0, np.pi, int(0.4 * SR))), 0.12)
    for i in range(7):
        M(a + 0.55 + 0.30 * i, timp(31 + i % 2 * 5, 0.5), 0.30 + 0.04 * i)
    for q in (2.35, 2.95):
        F(a + q, creak(0.45), 0.45)
        groan(a + q, 0.5, 85, 0.40)
        M(a + q, horn((43, 50, 55, 59), 0.4), 0.9)
    F(a + 3.50, creak(0.7), 0.45)
    M(a + 3.55, timp(36), 1.1)
    theme(a + 3.55, a + 5.0, 0.36, "hrn", "pad", 1.1, 0, 4)
    knock(a + 4.55, 0.5)
    voz(a + 4.35, 0.5, (240, 330, 310), 0.10, (700, 1200), -0.3)
    a = AT["eyes"]
    for i in range(3):
        step(a + 0.35 + 0.35 * i, 0.12)
    pad(a + 0.1, 4.0, (38, 45, 52, 57), 0.55, 1000, 1.0, 0.6)
    heart(a + 1.80, 0.5)
    heart(a + 2.42, 0.5)
    heart(a + 3.10, 0.5)
    heart(a + 3.70, 0.5)
    F(a + 5.05, tone(650, 0.15, ((1, 1), (2.7, 0.4)), a=0.001, d=0.03), 0.16)
    theme(a + 5.10, a + 7.75, 0.42, "cel", "pad", 0.95)
    laugh(a + 6.2, 5, 250, 0.06, -0.4)


def act9():  # only one bunker
    a = AT["one"]
    hum(a, AT["again"] - a, 0.025, 0.2)
    theme(a + 0.02, AT["drawing"] - 0.05, 0.40, "gtr", "oom", 0.95, 0)
    theme(a + 0.02, a + 3.7, 0.40, "str", None, 0.45, 0)
    for i in range(6):
        step(a + 0.1 + 0.42 * i, 0.10, pan=-0.4 + 0.12 * i)
    a = AT["cards"]
    for q in (0.35, 0.70, 1.05, 1.40, 1.75):
        clank(a + q, 900, 0.22, 0.2)
    snore(a + 0.05, 0.12, 0.7, -0.3)
    snore(a + 1.1, 0.10, 0.5, -0.3)
    for q in (2.10, 2.32, 2.80, 3.35):
        F(a + q, bp(noise(0.07), 1500, 7000) * env(int(0.07 * SR), 0.001, 0.014), 0.24)
    Q.whistle(a + 3.75, (84, 79), 0.13, 0.06)
    a = AT["drawing"]
    F(a + 0.15, bp(noise(0.4), 1800, 7000) * np.sin(np.linspace(0, np.pi, int(0.4 * SR))), 0.08)
    F(a + 2.45, bp(noise(0.4), 1800, 7000) * np.sin(np.linspace(0, np.pi, int(0.4 * SR))), 0.08)
    theme(a + 0.05, a + 4.5, 0.56, "pno", "pad", 0.90, 0, 0)
    a = AT["football"]
    F(a + 0.02, Q.shaped(np.sin(2 * np.pi * np.cumsum(2350 + 130 * np.sign(np.sin(2 * np.pi * 34 * np.arange(int(0.35 * SR)) / SR))) / SR), (0, 0), (0.02, 1), (0.3, 1), (0.35, 0)), 0.10)
    for i in range(4):
        step(a + 0.15 + 0.15 * i, 0.20)
    for i in range(9):
        M(a + 0.05 + 0.075 * i, snare(0.06), 0.05 + 0.012 * i)
    F(a + 0.75, tone(120, 0.2, d=0.045) + 0.6 * bp(noise(0.2), 200, 1500) * env(int(0.2 * SR), 0.001, 0.03), 0.65)
    F(a + 0.82, whoosh(0.6, 300, 3200), 0.40)
    rattle(a + 1.45, 5, 0.05, 900, 0.18)
    b = a + 1.50
    voz(b, 1.3, (260, 330, 320, 330, 290), 0.14, (500, 900), 0.3, 0.02)  # goooool
    voz(b + 0.05, 1.3, (170, 220, 215, 220, 200), 0.14, (480, 900), -0.2, 0.02)
    F(b, bp(noise(3.0), 400, 2600) * np.interp(np.arange(int(3.0 * SR)) / SR, [0, 0.3, 2.2, 3.0], [0, 1, 0.7, 0]), 0.12)  # a stadium that is not there
    M(b, timp(36), 0.8)
    theme(b, a + 4.75, 0.28, "hrn", "oom", 1.0, 0)
    for i in range(6):
        clap(a + 2.75 + 0.28 * i, 0.12)
    a = AT["confetti"]
    patter(a, a + 1.6, 14, 0.07)
    theme(a + 0.1, a + 2.7, 0.34, "piz", None, 0.75, 12, 1)
    for i in range(6):
        F(a + 2.18 + 0.075 * i, bp(noise(0.05), 2500, 9000) * env(int(0.05 * SR), 0.001, 0.012), 0.12)
    for i, m in enumerate((79, 84, 80, 87, 83, 92)):
        M(a + 2.95 + 0.26 * i, celesta(m), 0.17, 0.3 * (-1) ** i)
    pad(a + 2.75, 2.6, (44, 51, 60, 63), 0.55, 1600, 0.6, 0.4)
    a = AT["flower"]
    patter(a, a + 1.1, 14, 0.06)
    theme(a + 0.1, a + 2.3, 0.40, "cel", "pad", 0.70, 0, 2)
    M(a + 1.75, celesta(96), 0.22)
    F(a + 2.60, bp(noise(0.5), 900, 3500) * np.linspace(0.1, 1, int(0.5 * SR)), 0.10)  # it smells
    pad(a + 2.4, 2.8, (41, 48, 57, 64, 71), 0.85, 2600, 0.6, 0.3)
    M(a + 4.55, celesta(83), 0.2)


def act10():  # day one hundred
    a = AT["again"]
    hum(a, AT["light"] + 1.6 - a, 0.04, 0.4)
    theme(a + 0.05, a + 2.35, 0.46, "gtr", "gtr", 0.75, 0)
    for q in (2.45, 2.85, 3.25):
        door(a + q, 1.25)
    gasp(a + 2.56, 0.22)
    M(a + 3.25, strings((36, 43, 48), 0.9, 0.1, 0.1, 900), 0.8)
    a = AT["both"]
    pad(a, 5.0, (36, 43, 51), 0.8, 1000, 0.1, 0.1)
    M(a, strings((74, 75), 5.0, 1.5, 0.1, 2800), 0.16)
    for i in range(8):
        heart(a + 0.05 + 0.64 * i, 0.55)
    F(a + 2.1, whoosh(0.55, 200, 1600), 0.20)
    a = AT["swap"]
    for i in range(27):
        M(a + 0.05 + 0.2 * i, timp((33, 33, 40, 33)[i % 4], 0.4), 0.22 + 0.016 * i)
        M(a + 0.05 + 0.2 * i, strings((57 + (0, 3, 0, 5)[i % 4], 45), 0.18, 0.01, 0.03, 2600), 0.28 + 0.012 * i)
    for q, f in ((1.27, 520), (2.17, 610), (3.07, 1150)):
        clank(a + q, f, 0.50, 0.4)
        M(a + q, timp(33), 0.7)
    rattle(a + 3.12, 3, 0.06, 1500, 0.12)
    M(a + 3.75, horn((45, 52, 57, 61), 1.5), 1.0)
    a = AT["light"]
    for i in range(7):
        F(a + 0.18 + 0.19 * i, creak(0.17), 0.26)
    swell(a, 1.52, (45, 52, 57, 61), 0.9)
    clank(a + 1.42, 230, 0.55, 0.6)
    F(a + 1.55, creak(1.7), 0.50)
    F(a + 1.7, whoosh(1.8, 150, 2600), 0.35)
    b = a + 1.75
    M(b, strings((41, 48, 53, 57, 60, 65, 69, 72, 77), LEN["light"] - 1.75 + 0.55, 1.1, 0.35, 4200), 1.5)
    M(b + 0.5, horn((53, 60, 65, 69), 1.7), 1.1)
    for i, m in enumerate((77, 81, 84, 89, 93, 96)):
        M(b + 0.75 + 0.10 * i, celesta(m), 0.20)
    a = AT["girl"]
    wind(a, AT["fireworks"] - a, 0.04, 300, 1500)
    birds(a + 0.1, AT["warwhat"] - a, 0.05)
    F(a + 0.56, whoosh(0.10, 500, 4000), 0.25)
    M(a + 0.62, guitar(40, 0.9), 0.8)
    M(a + 0.62, pizz(52), 0.5)
    theme(a + 1.55, a + 3.9, 0.32, "piz", "oom", 0.70, 0)
    for q in (1.6, 1.95, 2.3):
        F(a + q, tone(130, 0.1, d=0.02) + 0.4 * bp(noise(0.1), 300, 1800) * env(int(0.1 * SR), 0.001, 0.015), 0.16)
    a = AT["mouse"]
    theme(a + 0.02, a + 2.6, 0.32, "piz", "oom", 0.60, 0, 2)
    squeak(a + 2.15, 101, 0.13)
    squeak(a + 2.32, 104, 0.13)
    a = AT["warwhat"]
    for i in range(3):
        pop(a + 0.45 + 0.22 * i, 60 + 3 * i, 0.10)
    a = AT["over"]
    birds(a, LEN["over"], 0.05)
    wah(a + 0.35, (64, 60), 0.16, 0.25, 0.45)
    M(a + 1.36, horn((60, 64, 67, 72), 0.8), 1.0)
    swell(a + 1.4, 2.1, (43, 50, 55, 59, 65), 0.9)
    a = AT["fireworks"]
    for q, g in ((0.35, 0.8), (1.05, 0.7), (1.75, 0.9), (2.35, 0.8), (2.95, 0.9), (3.45, 1.0)):
        boom(a + q, g)
        M(a + q, timp(29, 1.0), 0.5)
    pad(a, 4.1, (36, 43, 51, 55), 0.8, 1200, 0.4, 0.1)
    swell(a + 2.6, 1.62, (43, 50, 55, 59, 62, 67), 1.2)
    F(a + 3.0, whoosh(1.2, 200, 4200), 0.40)
    b = a + 4.22
    for i, q in enumerate((-0.05, 0.10, 0.30, 0.62, 0.95, 1.30, 1.75, 2.15, 2.75, 3.15)):
        rocket(b + q, 0.80 if i < 8 else 0.45, 0.45, 0.6 * (-1) ** i)
    M(b, timp(36), 1.2)
    for m in (48, 55, 60, 64, 67, 72, 76):
        M(b, horn((m,), 0.9), 0.5)
    x = theme(b, AT["clues"] - 0.02, 0.44, "str", "pad", 1.45, 0)
    theme(b, AT["clues"] - 0.02, 0.44, "hrn", None, 0.75, 0)
    for i in range(9):
        M(b + 0.44 * i, timp((36, 43)[i % 2], 0.8), 0.6)
    a = AT["clues"]
    birds(a, LEN["clues"], 0.045)
    theme(a + 0.05, a + 5.0, 0.36, "mar", "oom", 0.75, 0, 2)
    squeak(a + 1.3, 101, 0.12)
    squeak(a + 1.48, 104, 0.12)
    F(a + 3.32, bp(noise(0.08), 300, 2400) * env(int(0.08 * SR), 0.001, 0.02), 0.30)  # a hand on a forehead
    a = AT["out"]
    birds(a, LEN["out"], 0.055)
    wind(a, LEN["out"], 0.05, 300, 1500)
    theme(a + 0.02, a + LEN["out"] - 0.15, 0.56, "harm", "gtr", 0.95, 0)
    theme(a + 0.02, a + LEN["out"] - 0.15, 0.56, "str", "pad", 0.65, 0)
    theme(a + 4.55, a + LEN["out"] - 0.15, 0.56, "cel", None, 0.0, 0)
    for i in range(20):
        F(a + 0.1 + 0.46 * i, bp(noise(0.14), 700, 4200) * np.sin(np.linspace(0, np.pi, int(0.14 * SR))), 0.07, 0.3 * (-1) ** i)
    laugh(a + 7.9, 5, 330, 0.05, -0.3)
    laugh(a + 8.3, 5, 240, 0.05, 0.3)
    a = AT["home"]
    F(a, bp(noise(0.9), 200, 900) * np.linspace(1, 0, int(0.9 * SR)) * 0.6, 0.05)
    wind(a, LEN["home"] + LEN["end"], 0.035, 150, 600)
    theme(a + 0.45, a + 6.9, 0.66, "cel", "pno", 0.80, 0, 5)
    for i in range(18):  # a clock on the wall
        F(a + 0.4 + 0.5 * i, tick(1800 if i % 2 else 2100), 0.045, 0.3)
    for q in (7.55, 7.98, 8.41):
        pipe(a + q, 0.80, True)
    for q in (9.45, 9.80, 10.15):
        pipe(a + q, 0.70)
    squeak(a + 10.5, 100, 0.08)
    a = AT["end"]
    b = theme(a + 1.95, 1e9, 0.52, "harm", "gtr", 0.0, 0, 8)
    theme(a + 1.95, a + 10.6, 0.50, "gtr", "gtr", 0.90, 0, 4)
    theme(a + 1.95, a + 10.6, 0.50, "str", "pad", 0.55, 0, 4)
    M(a + 9.95, celesta(84), 0.16)


def level(x, sec, target, power, lo, hi):
    """Slow hand on the fader: brings what is far from the target part of the way back, and leaves the shape of every bar alone."""
    w = int(sec * SR)
    c = np.cumsum(np.concatenate([[0], np.pad((x**2).mean(1), (w // 2, w - w // 2 - 1), mode="edge")]))
    e = np.sqrt(np.maximum(1e-12, (c[w:] - c[:-w]) / w))
    g = np.clip((e / target) ** -power, lo, hi)
    c = np.cumsum(np.concatenate([[0], np.pad(g, (w // 4, w // 2 - w // 4 - 1), mode="edge")]))
    return x * ((c[w // 2 :] - c[: -(w // 2)]) / (w // 2))[:, None]


def mix():
    """The voice in front; the music and the noises under it keep their dynamics (this is a film, not a Short)."""
    vo = np.zeros(len(Q.mus))
    for i, a in enumerate(s["at"] / Y.FPS + q[0] for s in Y.SHOTS for q in s["say"]):
        x, sr = Q.sf.read(H / f"vo/{i}.wav")
        x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
        k = int(a * SR)
        vo[k : k + len(x)] += x[: len(vo) - k]
    vo *= 0.1 / np.sqrt((vo[np.abs(vo) > 1e-3] ** 2).mean())  # -20 dB while it speaks
    c = np.cumsum(np.concatenate([[0], np.pad(np.abs(vo), (2600, 2600), mode="edge")]))
    said = np.clip((c[5200:] - c[:-5200])[: len(vo)] / 5200 / 0.03, 0, 1)
    c = np.cumsum(np.concatenate([[0], np.pad(said, (3500, 3500), mode="edge")]))
    said = ((c[7000:] - c[:-7000])[: len(vo)] / 7000)[:, None]
    m = level(Q.reverb(Q.mus), 2.5, 0.16, 0.50, 0.35, 2.4) * 0.52
    f = level(Q.reverb(Q.fx, 0.9, 0.12), 1.2, 0.10, 0.42, 0.45, 2.6) * 0.62
    f = np.tanh(f / 0.55) * 0.55
    bed = m * (1 - 0.55 * said) + f * (1 - 0.40 * said)
    g, low = np.ones(len(vo)), []
    for a, n in ((s["at"] / Y.FPS + q[0], q[1]) for s in Y.SHOTS for q in s["say"]):  # every line at least 9 dB over what it covers
        k, e = int(a * SR), int((a + n) * SR)
        r = np.sqrt((vo[k:e] ** 2).mean() / max(1e-12, (bed[k:e] ** 2).mean()))
        low.append(20 * np.log10(r))
        g[k:e] = min(1.0, r / 2.82)
    c = np.cumsum(np.concatenate([[0], np.pad(g, (3500, 3500), mode="edge")]))
    x = (bed * ((c[7000:] - c[:-7000])[: len(vo)] / 7000)[:, None] + vo[:, None])[: int(TOTAL * SR)]
    print("voice over the rest, before the guard:", " ".join(f"{q:.0f}" for q in low))
    Q.sf.write(OUT / "mix_raw.wav", np.tanh(x / 0.95) * 0.95, SR, subtype="PCM_24")
    say = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(OUT / "mix_raw.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    i = float(say.rsplit("I:", 1)[1].split()[0])
    # the same gain from the first second to the last, and a limiter only for the blows
    af = f"volume={-13.6 - i:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=80:level=0,aresample=48000"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / "mix_raw.wav"), "-af", af, "-c:a", "pcm_s16le", str(OUT / "mix.wav")], check=True)
    print("raw", i, "LUFS, total", round(TOTAL, 2))


def one(act):  # each act in a process of its own: only the stretch where something sounds comes back
    Q.S.start(SPAN, 29 + act)
    globals()["rng"] = Q.rng = Q.S.rng
    Q.mus, Q.fx = Q.S.mus, Q.S.fx
    ACTS[act]()
    for name, a, n0, n1, _ in Y.CARDS:  # the counter of the day stamps, and the stamp
        if next(q["act"] for q in Y.SHOTS if q["name"] == name) == act:
            q = Y.ticks(n0, n1)
            for t, _n in q:
                F(AT[name] + a + t, tick(1500), 0.16, -0.5)
            F(AT[name] + a + q[-1][0], both(tone(170, 0.18, d=0.03), bp(noise(0.12), 300, 2600) * env(int(0.12 * SR), 0.001, 0.02), 0.8), 0.30, -0.4)
    got = []
    for x in (Q.mus, Q.fx):
        k = np.flatnonzero(np.abs(x).max(1) > 1e-9)
        got.append((k[0], x[k[0] : k[-1] + 1].astype(np.float32)))
    return got


ACTS = [act0, act1, act2, act3, act4, act5, act6, act7, act8, act9, act10]
if __name__ == "__main__":
    # with a list of acts only those are made again, and the rest comes from the last stems
    old = np.load(OUT / "stems.npz") if len(sys.argv) > 2 else {}
    pick = [int(x) for x in sys.argv[2].split(",") if x != "mix"] if len(sys.argv) > 2 else list(range(11))
    keep = {f"{k}{i}": old[f"{k}{i}"] for i in range(11) if i not in pick for k in ("at", "mus", "fx")} if len(sys.argv) > 2 else {}
    with multiprocessing.Pool(4) as pool:
        for i, got in zip(pick, pool.imap(one, pick, 1), strict=True):
            keep |= {f"at{i}": np.array([got[0][0], got[1][0]]), f"mus{i}": got[0][1], f"fx{i}": got[1][1]}
    np.savez(OUT / "stems.npz", **keep)
    for i in range(11):
        for x, k, y in ((Q.mus, keep[f"at{i}"][0], keep[f"mus{i}"]), (Q.fx, keep[f"at{i}"][1], keep[f"fx{i}"])):
            x[k : k + len(y)] += y
    mix()
