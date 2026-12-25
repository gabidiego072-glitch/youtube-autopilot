"""Sound kit for cartoon2d episodes: synthesised instruments + cartoon SFX (numpy only, no samples).

In an episode's audio.py:
    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
    import sound; sound.start(TOTAL); from sound import *
    put(mus, 1.2, marimba(72), g=0.2); popfx(3.4); ...; finish()
Write music into `mus` and effects into `fx`; finish() writes music.wav + sfx.wav.
"""
import numpy as np, soundfile as sf
SR = 44100; N = 0; rng = np.random.default_rng(7)
mus = np.zeros((1, 2)); fx = np.zeros((1, 2))
def start(total, seed=7):
    global N, mus, fx, rng
    N = int((total + 0.5) * SR); rng = np.random.default_rng(seed)
    mus.resize((N, 2), refcheck=False); fx.resize((N, 2), refcheck=False); mus[:] = 0; fx[:] = 0
def finish():
    m = mus / (max(1e-9, np.abs(mus).max()) / 0.7); f = fx / (max(1e-9, np.abs(fx).max()) / 0.8)
    sf.write("music.wav", m, SR); sf.write("sfx.wav", f, SR); print("music.wav + sfx.wav", N / SR)
def put(buf, t, sig, pan=0.0, g=1.0):
    i = int(t * SR); sig = sig[: max(0, N - i)]
    if i < 0 or len(sig) == 0: return
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    buf[i:i + len(sig), 0] += sig * g * l * 1.4; buf[i:i + len(sig), 1] += sig * g * r * 1.4
def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def tone(f, dur, parts=((1, 1),), a=0.004, d=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(g * np.sin(2 * np.pi * f * k * t) * np.exp(-t / (d / (1 + 0.6 * (k - 1)))) for k, g in parts)
    return s * np.minimum(1, t / a)
marimba = lambda m, d=0.5: tone(hz(m), d, ((1, 1), (4, 0.25), (10, 0.05)), d=0.22)
pizz = lambda m: tone(hz(m), 0.4, ((1, 1), (2, 0.4), (3, 0.2)), d=0.12)
celesta = lambda m: tone(hz(m), 1.2, ((1, 1), (2, 0.3), (3, 0.15)), d=0.5)
steel = lambda m: tone(hz(m), 0.8, ((1, 1), (2, 0.5), (3.9, 0.3), (5.1, 0.1)), d=0.3)
def pad(ms, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * hz(m) * t + 0.3 * np.sin(2 * np.pi * 5 * t)) for m in ms) / len(ms)
    return s * np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.8)
def noise(dur): return rng.standard_normal(int(dur * SR))
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))


def lp(x, hi): return bp(x, 20, hi)
def hp(x, lo): return bp(x, lo, 0.46 * SR)
def whoosh(dur=0.45, lo=300, hi=3000):
    n = int(dur * SR); t = np.arange(n) / SR; x = bp(noise(dur), lo, hi); return x * np.sin(np.pi * t / dur) ** 2
def shimmer(t0, t1, g=0.08, lo=84):
    t = t0
    while t < t1: put(fx, t, celesta(int(lo + rng.integers(0, 12))), pan=rng.uniform(-0.6, 0.6), g=g); t += rng.uniform(0.12, 0.25)
def popfx(t, g=0.4):
    n = int(0.35 * SR); tt = np.arange(n) / SR
    put(fx, t, np.sin(2 * np.pi * (300 + 900 * tt / 0.35) * tt) * np.exp(-tt / 0.07) + bp(noise(0.35), 800, 6000) * np.exp(-tt / 0.05) * 0.6, g=g)
def thump(t, g=0.45):
    put(fx, t, tone(60, 0.4, ((1, 1), (2, 0.3)), d=0.09) + bp(noise(0.4), 60, 500) * env(int(0.4 * SR), 0.002, 0.05), g=g)
def slurp(t, g=0.12):
    n = int(0.22 * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(0.22), 900, 3000) * np.sin(np.pi * tt / 0.22) * (0.5 + 0.5 * np.sin(2 * np.pi * 28 * tt)), g=g)
def spooky(m):  # wobbly low "mystery" tone
    n = int(1.4 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * hz(m) * t + 2 * np.sin(2 * np.pi * 5.5 * t)) * np.minimum(1, t / 0.08) * np.exp(-t / 0.7)


# playful pizzicato + marimba groove, 120 bpm (C major). Pass your own CH/MEL for other keys.
BEAT = 0.5; CH = [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [53, 57, 60]), (43, [55, 59, 62])]
MEL = [76, None, 79, 76, 74, None, 72, 74, 76, 76, 74, None, 72, None, 67, None]
def groove(t0, t1, gain=1.0, mel=True, CH=CH, MEL=MEL, BEAT=BEAT):
    k = 0; t = t0
    while t < t1 - 0.05:
        bar = int((t - t0) / (BEAT * 4)) % 4; root, tri = CH[bar]; beat = int(round((t - t0) / BEAT)) % 4
        put(mus, t, pizz(root if beat % 2 == 0 else root + 7), g=0.35 * gain)
        if beat in (1, 3): put(mus, t, marimba(tri[beat % 3] + 12, 0.3), pan=-0.3, g=0.16 * gain)
        if mel:
            m = MEL[k % 16]
            if m: put(mus, t, marimba(m, 0.4), pan=0.25, g=0.2 * gain)
        put(mus, t + BEAT / 2, bp(noise(0.06), 5000, 12000) * env(int(0.06 * SR), 0.002, 0.02), pan=0.5, g=0.05 * gain)
        t += BEAT; k += 1

def chalk(dur, soft=False):  # chalk on a board
    n = int(dur * SR); x = bp(noise(dur), 1800, 6500); t = np.arange(n) / SR
    am = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * (5 + 3 * np.sin(t * 2.1)) * t)); am = np.convolve(am, np.ones(400) / 400, 'same')
    return x * am * np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.05) * (0.5 if soft else 1)
def bell(dur=1.4):  # school bell
    bt = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * 1180 * bt) + 0.5 * np.sin(2 * np.pi * 2650 * bt)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * bt))) * np.minimum(1, (dur - bt) / 0.3)
def ting(t, g=0.2):  # glint
    put(fx, t, tone(hz(100), 0.6, ((1, 1), (2.76, 0.5), (5.4, 0.3)), d=0.25), g=g * 0.5); put(fx, t, celesta(96), g=g)
def hit(t, g=0.45):  # punch-zoom impact
    put(fx, t, tone(55, 0.6, ((1, 1), (2, 0.3)), d=0.15) + bp(noise(0.6), 60, 400) * env(int(0.6 * SR), 0.002, 0.1), g=g)


# ---------- more cartoon effects (Dec 25), shared by the episodes
def slide(t, f0, f1, d=0.5, g=0.12):  # a slide whistle
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (tt / d) * (1 + 0.01 * np.sin(2 * np.pi * 6 * tt))
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 0.4, g=g)
def boing(t, f0=180, f1=420, d=0.5, g=0.3):  # a spring
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 + (f1 - f0) * np.minimum(1, tt / 0.08) + 60 * np.sin(2 * np.pi * 14 * tt) * np.exp(-tt / 0.2)
    put(fx, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (d * 0.45)), g=g)
def crunch(t, g=0.06):  # a step in the snow or the gravel
    n = int(0.13 * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(0.13), 900, 5200) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 45 * tt))) * np.sin(np.pi * tt / 0.13), g=g)
def step(t, g=0.10, f=170):  # a shoe on the floor
    n = int(0.09 * SR); tt = np.arange(n) / SR
    put(fx, t, np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.018) + 0.5 * bp(noise(0.09), 700, 3500) * np.exp(-tt / 0.010), g=g)
def jingle(t, g=0.05):  # sleigh bells
    n = int(0.2 * SR); tt = np.arange(n) / SR
    put(fx, t, sum(np.sin(2 * np.pi * f * tt) for f in (5120, 6240, 7410, 8650)) * env(n, 0.002, 0.05) / 4 + bp(noise(0.2), 6000, 13000) * env(n, 0.002, 0.03) * 0.5, g=g)
def bonk(t, g=0.4, f=430):  # a hollow knock on glass or a head
    n = int(0.6 * SR); tt = np.arange(n) / SR
    put(fx, t, np.sin(2 * np.pi * f * (1 + 0.25 * np.exp(-tt / 0.02)) * tt) * np.exp(-tt / 0.09) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt / 0.22) + 0.25 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt / 0.12), g=g)
def squeak(t, f0=900, f1=1500, d=0.35, g=0.08):  # rubber on glass
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 + (f1 - f0) * tt / d + 70 * np.sin(2 * np.pi * 23 * tt)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR); put(fx, t, np.tanh(3 * x) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * tt)) * np.sin(np.pi * tt / d) ** 0.6, g=g)
def rumble(t, d=1.5, g=0.3, lo=35, hi=160):
    n = int(d * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(d), lo, hi) * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * tt)) * np.minimum(1, tt / 0.15) * np.minimum(1, (d - tt) / 0.25), g=g)
def wind(t, d=2.0, g=0.12, lo=300, hi=2200):  # gusts
    n = int(d * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(d), lo, hi) * (0.55 + 0.45 * np.sin(2 * np.pi * 1.3 * tt + 1)) * np.minimum(1, tt / 0.3) * np.minimum(1, (d - tt) / 0.3), g=g)
def poof(t, g=0.35):  # a cloud appears
    n = int(0.5 * SR); tt = np.arange(n) / SR
    put(fx, t, bp(noise(0.5), 200, 3800) * np.exp(-tt / 0.10) * np.minimum(1, tt / 0.01) + 0.5 * np.sin(2 * np.pi * (240 - 200 * tt) * tt) * np.exp(-tt / 0.08), g=g)
def run_notes(t, notes, dt=0.07, inst=None, g=0.12, pan=(-0.4, 0.4)):  # a fast run up or down
    for k, m in enumerate(notes): put(mus, t + k * dt, (inst or celesta)(m), pan=pan[0] + (pan[1] - pan[0]) * k / max(1, len(notes) - 1), g=g)
def beep(t, f=1200, d=0.09, g=0.12):
    n = int(d * SR); tt = np.arange(n) / SR
    put(fx, t, np.tanh(2 * np.sin(2 * np.pi * f * tt)) * np.minimum(1, tt / 0.003) * np.minimum(1, (d - tt) / 0.01), g=g)
def chomp(t, g=0.2):
    for k in range(2):
        n = int(0.08 * SR); tt = np.arange(n) / SR; put(fx, t + 0.13 * k, bp(noise(0.08), 500, 4500) * np.exp(-tt / 0.02), g=g)
def scratch(t, g=0.25):  # the record stops
    n = int(0.32 * SR); tt = np.arange(n) / SR
    f = 700 + 900 * np.abs(np.sin(2 * np.pi * 4.6 * tt)); put(fx, t, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(noise(0.32), 900, 5000)) * np.sin(np.pi * tt / 0.32), g=g)
def steps_between(t0, t1, dt=0.28, g=0.09, f=170):
    t = t0
    while t < t1: step(t, g * rng.uniform(0.7, 1.1), f * rng.uniform(0.9, 1.1)); t += dt
