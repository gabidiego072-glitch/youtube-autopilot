"""The clock of the battle, for the picture and the sound."""

from __future__ import annotations

FPS = 24
PLAN = (("face", 3.0), ("armies", 3.2), ("yell", 2.4), ("charge", 3.2), ("side", 1.5), ("clash", 1.9), ("duel1", 3.0), ("duel2", 2.2), ("duel3", 1.8), ("melee", 2.6), ("end", 4.6))
NAMES = [n for n, _ in PLAN]
SHOTS, _a = [], 0
for _n, _d in PLAN:
    SHOTS.append((_a, round(_d * FPS)))
    _a += round(_d * FPS)
FRAMES = _a
START = {n: a / FPS for n, (a, _) in zip(NAMES, SHOTS)}
HIT = 0.36  # shields meet (in the clock of the shot, before it slows down)
SEP = 1.75
D2, D3 = 3.0, 5.2  # the duel goes on from shot to shot
# the strokes of the duel: when, and who strikes (0 = the red one)
BLOWS = ((0.95, 0), (2.15, 1), (3.55, 0), (4.75, 1), (6.05, 0))


def slow(t):
    """The clash: normal speed, then almost still, then on."""
    if t < HIT - 0.02:
        return t
    return HIT - 0.02 + 0.16 * (t - HIT + 0.02) + 0.10 * max(0.0, t - 1.1) ** 2


def _s(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def duel(t):
    """Moment of the clip for each: on guard, sword over the head, down, and stopped by the other blade."""
    out = []
    for me in (0, 1):
        x = 0.36 + 0.02 * _s(abs((t * 1.3 + me * 0.5) % 2 - 1))
        for tb, who in BLOWS:
            u = t - tb
            if who == me and -0.62 < u < 0.95:
                if u < -0.22:
                    x += (0.76 - x) * _s((u + 0.62) / 0.40)
                elif u < 0:
                    x = 0.76 + 0.44 * ((u + 0.22) / 0.22) ** 1.6
                elif u < 0.30:
                    x = 1.20 + 0.03 * _s(u / 0.3)
                else:
                    x += (1.23 - x) * (1 - _s((u - 0.30) / 0.65))
        out.append(x)
    return out


# where the blades meet each time
POINTS = ((0.05, -0.10, 1.93), (-0.05, 0.08, 1.84), (0.05, 0.06, 1.90), (-0.06, -0.12, 1.95), (0.04, -0.04, 1.86))


def cross(t):
    """(point, how much the blades look for it)"""
    for (tb, _), p in zip(BLOWS, POINTS):
        u = t - tb
        if -0.20 < u < 0.75:
            w = _s((u + 0.20) / 0.18) * (1 - _s((u - 0.32) / 0.43))
            return (p[0] + sway(t), p[1], p[2] - 0.05 * _s(u / 0.3)), w
    return (0, 0, 0), 0.0


def sway(t):
    """Who strikes gains a hand of ground."""
    return sum((0.10 if w == 0 else -0.10) * _s((t - tb + 0.15) / 0.5) for tb, w in BLOWS)


def contacts():
    return [(tb, (p[0] + sway(tb), p[1], p[2])) for (tb, _), p in zip(BLOWS, POINTS)]
