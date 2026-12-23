"""Jingle Bells (J. Pierpont, 1857, public domain) as bounces: every note is a bar on the helix round the tree.
Pure Python: the picture and the soundtrack read the same times."""

import math

Q = 0.32  # seconds per beat
T0 = 0.62  # the ball leaves the star and lands on the first bar
E, F, G, C, D, A, B, C2, G3 = 76, 77, 79, 72, 74, 81, 83, 84, 67
_a = [
    (E, 1),
    (E, 1),
    (E, 2),
    (E, 1),
    (E, 1),
    (E, 2),
    (E, 1),
    (G, 1),
    (C, 1.5),
    (D, 0.5),
    (E, 1),
    (G, 1, 0.5),
    (C2, 1, 0.5),
    (G, 1, 0.5),
]
_b = [(F, 1), (F, 1), (F, 1.5), (F, 0.5), (F, 1), (E, 1), (E, 1), (E, 0.5), (E, 0.5)]
_c = [(E, 1), (D, 1), (D, 1), (E, 1), (D, 2), (G, 2)]
_d = [(G, 1), (G, 1), (F, 1), (D, 1), (C, 2)]
MELODY = []  # (time, midi, level)
_t = 0.0
for n in _a + _b + _c + _a + _b + _d:
    MELODY.append((T0 + _t * Q, n[0], n[2] if len(n) > 2 else 1.0))
    _t += n[1]
JUMP = T0 + _t * Q  # the big spring at the foot of the tree
STAR = JUMP + 1.35  # and the ball lands in the star
END = STAR + 2.6
HALF = T0 + 32 * Q
CH = {"C": (60, 64, 67), "F": (65, 69, 72), "G": (62, 67, 71), "D": (62, 66, 69)}
BARS = "C C C C F C D G C C C C F C G C".split()  # one chord per 4 beats
SECOND, BASS = [], []  # the silver ball (a chord note on every beat) and the red one (every two beats)
for _i in range(8, 16):
    ch = CH[BARS[_i]]
    for _k in range(4):
        if _i == 15 and _k >= 2:
            continue
        SECOND.append((T0 + (_i * 4 + _k) * Q, ch[(0, 1, 2, 1)[_k]] + 12, 0.6))
        if _k % 2 == 0:
            BASS.append((T0 + (_i * 4 + _k) * Q, ch[0 if _k == 0 else 2] - 12, 0.8))
FPS = 24
FRAMES = round(END * FPS)
TURN = (1.18, 0.86)  # how fast it goes round (rad/s): at the top and at the bottom
Z0, Z1, R0, R1 = 1.92, 0.42, 0.40, 1.08


def helix(t, dr=0.0, dz=0.0):
    """Where a bar struck at time t is."""
    u = (t - T0) / (JUMP - T0)
    x = t - T0
    span = JUMP - T0
    a = -1.75 + TURN[0] * x + (TURN[1] - TURN[0]) * x * x / (2 * span)
    r = R0 + (R1 - R0) * u + dr
    return (r * math.cos(a), r * math.sin(a), Z0 + (Z1 - Z0) * u + dz), a
