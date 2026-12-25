"""When everything happens (numpy only): read by render.py and audio.py. The loop has two halves, one per picture;
the second picture starts to rain just after the floor opens under the first one."""

from __future__ import annotations

from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
W, H, D = 62.0, 110.2, 0.02  # the window in marbles, and the size of a marble
FPS = 30
OPEN = 6.5  # in the simulation: when the floor opens
HALF = 7.2  # seconds of one picture
LOOP = 2 * HALF
FRAMES = round(LOOP * FPS)
T0 = 0.45  # the floor opens under the first picture
PICS = ("kitten", "tiger")
START = (T0 - OPEN, T0 + HALF - OPEN)  # when the rain of each picture begins, in the loop


def since_open(t):
    """Seconds since the floor last opened, and which picture is falling (0 = kitten)."""
    u = (t - T0) % LOOP
    return (u % HALF, int(u // HALF))


def sim_frame(t, k):
    """The simulation frame of picture k at second t of the loop."""
    return int(((t - START[k]) % LOOP) * FPS + 1e-4)  # never round(): T0 is half a frame, and x.5 goes up and down in turns


def level(u):
    """Height of the pile that is growing, 0..1, `u` seconds after the floor opened."""
    return np.clip((u - 1.45) / 4.45, 0, 1)
