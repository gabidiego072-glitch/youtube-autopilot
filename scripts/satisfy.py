"""Satisfy3D channel (Nov 30): one oddly satisfying physics Short a day, no voice.

  python scripts/satisfy.py bake   --work work            # build + bake the simulation (Blender)
  python scripts/satisfy.py render --work work --shard 3 --shards 12
  python scripts/satisfy.py finish --work work [--upload] # soundtrack from the collisions, video, private upload

The soundtrack is made from the simulation itself: every peg hit is a glassy note (its pitch from where it hits,
on a pentatonic scale, so the cascade plays a melody), every landing in the bins a soft wooden clack.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import wave
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

RATE = 48000
PENTATONIC = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]  # C major pentatonic over two octaves


def blender() -> str:
    return os.environ.get("BLENDER_BINARY", "blender")


def todays_seed() -> int:
    return date.today().toordinal()


KINDS = (
    "dominoes",
    "galton",
    "liquids",
    "pour",
    "crush",
    "press",
    "cans",
    "towers",
    "stairs",
    "jar",
    "funnel",
    "wheel",
    "dice",
    "billiards",
    "cradle",
    "scale",
    "spiral",
)
# Dec 3, the owner: "cada día algo diferente". Each new kind gets its own day here, the day after it is made; days
# not in the calendar take the kinds in turn.
CALENDAR = {
    "2026-12-02": "dominoes",
    "2026-12-03": "galton",
    "2026-12-04": "pour",
    "2026-12-05": "crush",
    "2026-12-06": "press",
    # Dec 6: "liquids" (balls sinking through hand-animated syrups) would look as fake as the pour the owner
    # disliked; it waits for a real fluid simulation. A new real-physics kind takes its day.
    "2026-12-07": "cans",
    "2026-12-08": "towers",
    "2026-12-09": "stairs",
    "2026-12-10": "jar",
    "2026-12-11": "funnel",
    "2026-12-12": "wheel",
    "2026-12-13": "dice",
    "2026-12-14": "billiards",
    "2026-12-15": "cradle",
    "2026-12-16": "scale",
    "2026-12-17": "spiral",
}


# Days without a calendar entry take these in turn; "liquids" is left out until it is a real fluid simulation.
ROTATION = tuple(k for k in KINDS if k != "liquids")


def plan_kind(seed: int) -> str:
    first = min(date.fromisoformat(d).toordinal() for d in CALENDAR)
    kind = ROTATION[seed % len(ROTATION)]
    for day in range(min(first, seed), seed + 1):  # walk forward from the first calendar day
        prev, kind = kind, CALENDAR.get(date.fromordinal(day).isoformat()) or ROTATION[day % len(ROTATION)]
        if date.fromordinal(day).isoformat() not in CALENDAR and day > first and kind == prev:
            kind = ROTATION[(day + 1) % len(ROTATION)]  # never the same kind two days running
    return kind


def plan_balls(seed: int) -> int:
    return 330 + (seed * 37) % 90


# Dec 10, the owner: "los sonidos hay que mejorarlos". Every hit is now a small physical model: a sharp contact
# click plus the object's own ringing modes (inharmonic, each dying away at its own speed), brighter and louder the
# harder the hit, placed left/right where it happens, in a small room (a short reverb), through a soft limiter.
MODES = {  # kind -> (base frequency range Hz, [(ratio, level, decay per second)], click brightness, length s)
    "clink": ((2600, 4200), [(1, 1.0, 38), (1.62, 0.5, 50), (2.32, 0.4, 65), (3.4, 0.15, 100)], 0.9, 0.18),
    "can": ((650, 1150), [(1, 1.0, 22), (1.47, 0.6, 30), (2.76, 0.45, 40), (3.9, 0.3, 55), (5.4, 0.2, 70)], 0.7, 0.3),
    "clack": ((520, 900), [(1, 1.0, 55), (2.57, 0.45, 80), (4.6, 0.2, 130)], 0.6, 0.12),
    "thud": ((70, 110), [(1, 1.0, 14), (1.9, 0.35, 25), (3.1, 0.15, 40)], 0.25, 0.4),
}


# Dec 11, the owner: "mejora infinitamente el canal de satisfy en gráficos y sonidos". Real recorded impacts
# (Kenney "Impact Sounds", CC0: free for any use, render_engines/satisfy/sfx/) replace the modelled ones: each hit
# picks a take from the right material and weight, tuned a little up or down so no two sound the same.
SFX = Path(__file__).resolve().parents[1] / "render_engines" / "satisfy" / "sfx"
BANKS = {  # kind -> [(file prefix, from strength)], semitones (small things ring higher)
    "clink": ([("impactGlass_light", 0.0), ("impactGlass_medium", 0.45), ("impactGlass_heavy", 0.8)], 3.0),
    "clack": ([("impactWood_light", 0.0), ("impactWood_medium", 0.5), ("impactPlank_medium", 0.8)], 0.0),
    "can": ([("impactTin_medium", 0.0), ("impactMetal_light", 0.5), ("impactMetal_medium", 0.85)], 0.0),
    "thud": ([("impactSoft_medium", 0.0), ("impactSoft_heavy", 0.4), ("impactWood_heavy", 0.75)], -2.0),
    "steel": ([("impactMetal_light", 0.0), ("impactMetal_medium", 0.4), ("impactMetal_heavy", 0.75)], 0.0),
    "plate": ([("impactPlate_light", 0.0), ("impactPlate_medium", 0.45), ("impactPlate_heavy", 0.8)], 0.0),
    "dice": ([("impactWood_light", 0.0), ("impactPlank_medium", 0.6)], 6.0),  # small hard plastic: a high clack
    "click": ([("impactMetal_light", 0.0), ("impactGlass_light", 0.75)], 5.0),  # chrome balls: a bright tick
    "pool": ([("impactPlate_light", 0.0), ("impactGlass_medium", 0.6)], 2.0),  # hard resin balls: a sharp click
}
# what each video's collision words are made of: (video kind, word) -> material bank
ALIAS = {
    ("crush", "pile"): "steel",  # magnetic steel balls
    ("galton", "pile"): "clink",  # glass marbles landing in the bins
    ("dominoes", "pile"): "clack",
    ("press", "pile"): "thud",
    ("stairs", "tock"): "clink",  # marbles bouncing down wooden stairs
    ("towers", "block"): "clack",  # wooden blocks
    ("towers", "thud"): "steel",  # the steel wrecking ball
    ("cans", "thud"): "thud",  # the bowling ball
}
_TAKES: dict[str, list] = {}


def _takes(prefix: str) -> list:
    import numpy as np

    if prefix not in _TAKES:
        out = []
        for f in sorted(SFX.glob(f"{prefix}_*.wav")):
            with wave.open(str(f)) as w:
                x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
            out.append(x / max(1.0, np.abs(x).max()))
        _TAKES[prefix] = out
    return _TAKES[prefix]


def _recorded(kind: str, strength: float, rng):
    """A real recorded impact for this kind and strength, or None when the recordings are not there."""
    import numpy as np

    if kind not in BANKS:
        return None
    bank, shift = BANKS[kind]
    prefix = [p for p, at in bank if strength >= at][-1]
    takes = _takes(prefix)
    if not takes:
        return None
    x = takes[int(rng.integers(len(takes)))]
    rate = 2 ** ((shift + rng.uniform(-1.5, 1.5)) / 12)  # a semitone and a half either way
    idx = np.arange(0, len(x) - 1, rate)
    y = np.interp(idx, np.arange(len(x)), x)
    return (0.3 + 0.7 * strength) * y


def _hit(kind: str, strength: float, rng):
    """One impact of a physical kind (see MODES): mono samples."""
    import numpy as np

    (lo, hi), modes, bright, length = MODES[kind]
    t = np.arange(int(length * RATE)) / RATE
    f0 = rng.uniform(lo, hi)
    s = 0.35 + 0.65 * strength
    out = np.zeros_like(t)
    for ratio, level, decay in modes:
        f = f0 * ratio * rng.uniform(0.985, 1.015)
        if f > 16000:  # above hearing for most, and would fold back (alias) near the top of the range
            continue
        upper = level * (strength ** (0.6 * (ratio > 1.5)))  # soft touches sound duller: high modes fade
        out += upper * np.exp(-t * decay * rng.uniform(0.85, 1.2)) * np.sin(2 * math.pi * f * t + rng.uniform(0, 6.28))
    if kind == "thud":  # the pitch drops as the body settles
        sweep = 2 * math.pi * np.cumsum(f0 * (1 + 0.6 * np.exp(-t * 35))) / RATE
        out = 0.7 * out + 0.6 * np.exp(-t * 16) * np.sin(sweep)
    n_click = int(0.004 * RATE)
    click = rng.standard_normal(n_click) * np.exp(-np.arange(n_click) / (0.0008 * RATE))
    k = max(1, int(8 * (1 - bright * strength)))  # a softer hit: a duller (smoothed) click
    click = np.convolve(click, np.ones(k) / k, mode="same")
    out[:n_click] += 0.3 * bright * strength * click
    out *= np.minimum(1, t * 8000)  # no pop at the very start
    return s * out / len(modes) ** 0.5


def _room(dry, rng, seconds: float = 0.6, wet: float = 0.08):
    """A small room: convolution with a short, decaying, slightly different noise tail on each side."""
    import numpy as np

    t = np.arange(int(seconds * RATE)) / RATE
    outs = []
    for side in range(2):
        ir = rng.standard_normal(len(t)) * np.exp(-t / (0.12 + 0.02 * side))
        ir = np.convolve(ir, np.ones(5) / 5, mode="same")  # walls soak up the very top
        ir[: int(0.012 * RATE)] = 0  # the first reflection arrives after 12 ms
        ir /= np.sqrt((ir**2).sum())
        size = 1 << int(np.ceil(np.log2(len(dry[:, side]) + len(ir))))
        tail = np.fft.irfft(np.fft.rfft(dry[:, side], size) * np.fft.rfft(ir, size), size)[: len(dry)]
        outs.append(dry[:, side] + wet * tail)
    return np.stack(outs, axis=1)


def synth(plan: dict, out: Path) -> Path:
    import numpy as np

    duration = plan["frames"] / plan["fps"] + 0.5
    n = int(duration * RATE)
    mix = np.zeros((n, 2), dtype=np.float64)
    t_note = np.arange(int(0.35 * RATE)) / RATE
    rng = np.random.default_rng(plan["seed"])
    per_slot: dict[int, int] = {}
    for when, strength, x, kind in plan["impacts"]:
        slot = int(when * 100)  # a cascade, never a wall of noise: at most 6 sounds per 10 ms, each a bit softer
        per_slot[slot] = per_slot.get(slot, 0) + 1
        if per_slot[slot] > 6:
            continue
        crowd = 1 / per_slot[slot] ** 0.5
        start = int(when * RATE)
        if kind == "plop":  # a ball into a liquid: a deep plop whose pitch rises, like a real bubble
            t = t_note[: int(0.12 * RATE)]
            sweep = 2 * math.pi * np.cumsum(180 + 900 * t / t[-1]) / RATE
            sound = (0.12 + 0.2 * strength) * np.exp(-t * 30) * np.minimum(1, t * 600) * np.sin(sweep)
        elif kind == "peg" and plan.get("theme") == "xmas":  # a tiny glass bell: bright, inharmonic, ringing
            step = PENTATONIC[min(len(PENTATONIC) - 1, max(0, round((x + 1) / 2 * (len(PENTATONIC) - 1))))]
            f0 = 1046.5 * 2 ** (step / 12)  # from C6 up
            env = np.exp(-t_note * 9) * np.minimum(1, t_note * 900)
            tone = sum(a * np.sin(2 * math.pi * f0 * r * t_note) for r, a in ((1, 1), (2.76, 0.45), (5.4, 0.2)))
            sound = (0.03 + 0.12 * strength) * env * tone
        elif kind == "peg":
            step = PENTATONIC[min(len(PENTATONIC) - 1, max(0, round((x + 1) / 2 * (len(PENTATONIC) - 1))))]
            f0 = 523.25 * 2 ** (step / 12)  # from C5 up
            env = np.exp(-t_note * 18) * np.minimum(1, t_note * 400)
            tone = np.sin(2 * math.pi * f0 * t_note) + 0.35 * np.sin(2 * math.pi * f0 * 2.0 * t_note)
            tone += 0.12 * np.sin(2 * math.pi * f0 * 3.1 * t_note) * np.exp(-t_note * 40)
            sound = (0.05 + 0.16 * strength) * env * tone
        else:
            bank = ALIAS.get((plan.get("kind"), kind), kind)
            rec = _recorded(bank if bank in BANKS else "clack", float(strength), rng)
            if rec is not None:
                sound = 0.3 * rec
            else:
                sound = 0.22 * _hit(kind if kind in MODES else "clack", float(strength), rng)
        pan = float(x) if x else float(rng.uniform(-0.35, 0.35))
        pan = max(-1.0, min(1.0, pan))
        a = (pan + 1) * math.pi / 4  # equal-power: as loud in the middle as at the sides
        end = min(n, start + len(sound))
        mix[start:end, 0] += crowd * math.cos(a) * sound[: end - start]
        mix[start:end, 1] += crowd * math.sin(a) * sound[: end - start]
    # a very soft, warm pad under it (Cmaj9), fading in and out
    t = np.arange(n) / RATE
    pad = sum(np.sin(2 * math.pi * f * t) for f in (130.81, 164.81, 196.0, 246.94, 293.66)) / 5
    if plan.get("theme") == "xmas":  # sleigh bells: a soft jingle on every beat (100 bpm) over the pad
        t_j = np.arange(int(0.08 * RATE)) / RATE
        for beat in np.arange(0.6, duration - 0.5, 0.6):
            st = int(beat * RATE)
            jingle = np.exp(-t_j * 60) * rng.standard_normal(len(t_j)) * np.sin(2 * math.pi * 5200 * t_j)
            e = min(n, st + len(jingle))
            mix[st:e] += 0.02 * jingle[: e - st, None]
    fade = np.minimum(1, t / 1.5) * np.minimum(1, (duration - t) / 1.5)
    loud = np.abs(mix).max() or 1.0
    mix += (0.015 * loud * pad * (0.8 + 0.2 * np.sin(2 * math.pi * 0.2 * t)) * fade)[:, None]
    mix = _room(mix, rng)
    # a soft limiter: the busy moments get squeezed, the single hits stay clear and loud
    top = 0.6 * np.abs(mix).max() or 1e-6  # only the loudest moments are squeezed
    mix = np.tanh(mix / top)
    mix /= max(1e-6, np.abs(mix).max()) / 0.9
    data = (mix * 32767).astype("<i2")
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data.tobytes())
    return out


def metadata(plan: dict) -> dict:
    balls, seed = plan["balls"], plan["seed"]
    if plan.get("kind") == "cans":
        rounds = plan.get("rounds", ["10 CANS", "21 CANS", "55 CANS"])
        counts = [r.split()[0] for r in rounds]
        titles = [
            f"Bowling ball vs {', '.join(counts[:-1])} and {counts[-1]} cans 🎳",
            f"Can a bowling ball knock down {counts[-1]} cans? 🎳",
            f"Bowling ball vs a {counts[-1]}-can pyramid (wait for it) 🎳",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"A bowling ball rolls into pyramids of {', '.join(counts)} cans, each one bigger. "
                "Real physics, every can simulated. 100% 3D, made with code. 🎳\n\n"
                "#satisfying #oddlysatisfying #asmr #bowling #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "bowling",
                "cans",
                "can pyramid",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
                "simulation",
            ],  # fmt: skip
        }
    if plan.get("kind") == "stairs":
        rounds = plan.get("rounds", ["5 BALLS", "25 BALLS", "100 BALLS"])
        counts = [r.split()[0] for r in rounds]
        titles = [
            f"{', '.join(counts[:-1])} and {counts[-1]} tennis balls down the stairs 🎾",
            f"What do {counts[-1]} tennis balls sound like on the stairs? 🎾",
            f"{counts[-1]} tennis balls vs a staircase (wait for it) 🎾",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"Tennis balls bouncing down a long wooden staircase: {', '.join(counts)} of them. "
                "Real physics, every bounce simulated, every tock is a real bounce. 100% 3D, made with code. 🎾\n\n"
                "#satisfying #oddlysatisfying #asmr #tennisball #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "tennis balls",
                "stairs",
                "bouncing balls",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
                "simulation",
            ],  # fmt: skip
        }
    if plan.get("kind") == "wheel":
        rounds = plan.get("rounds", ["1 MARBLE", "10 MARBLES", "100 MARBLES", "1000 MARBLES"])
        counts = [r.split()[0] for r in rounds]
        titles = [
            f"{', '.join(counts[:-1])} and {counts[-1]} marbles spin a giant wheel 🎡",
            f"How fast can {counts[-1]} marbles spin a wheel? 🎡",
            f"{counts[-1]} marbles vs a paddle wheel (wait for the rainbow) 🎡",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"Marbles pouring onto a big wooden paddle wheel and pushing it round: {', '.join(counts)} of them, "
                "faster every time, tumbling into a box that ends as a perfect rainbow. Real physics, every marble "
                "and the wheel simulated. 100% 3D, made with code. 🎡\n\n"
                "#satisfying #oddlysatisfying #asmr #marbles #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "marbles",
                "water wheel",
                "paddle wheel",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
                "simulation",
            ],  # fmt: skip
        }
    if plan.get("kind") == "funnel":
        rounds = plan.get("rounds", ["1 MARBLE", "10 MARBLES", "100 MARBLES", "1000 MARBLES"])
        counts = [r.split()[0] for r in rounds]
        titles = [
            f"{', '.join(counts[:-1])} and {counts[-1]} marbles spinning down a giant funnel 🌀",
            f"What happens when {counts[-1]} marbles spin down a funnel? 🌀",
            f"{counts[-1]} marbles vs a giant funnel (wait for the rainbow) 🌀",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"Marbles spinning round and round a giant funnel before they drop through the hole: "
                f"{', '.join(counts)} of them, landing in a tray that ends as a perfect rainbow wheel. Real physics, "
                "every marble simulated. 100% 3D, made with code. 🌀\n\n"
                "#satisfying #oddlysatisfying #asmr #marbles #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "marbles",
                "funnel",
                "gravity well",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
                "simulation",
            ],  # fmt: skip
        }
    if plan.get("kind") == "dice":
        rounds = plan.get("rounds", ["6 DICE", "60 DICE", "600 DICE"])
        counts = [r.split()[0] for r in rounds]
        titles = [
            f"{', '.join(counts[:-1])} and {counts[-1]} dice into one tray 🎲",
            f"What do {counts[-1]} dice sound like? 🎲",
            f"Pouring {counts[-1]} real dice (wait for the pile) 🎲",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"Dice poured into a wooden tray on green felt: {', '.join(counts)} of them, the last ones piling "
                "up in a heap. Real physics, every die simulated, every clack is a real hit. 100% 3D, made with "
                "code. 🎲\n\n#satisfying #oddlysatisfying #asmr #dice #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "dice",
                "dice tray",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
                "simulation",
            ],  # fmt: skip
        }
    if plan.get("kind") == "spiral":
        titles = [
            "10, 100 and 400 marbles down a giant spiral slide 🌀",
            "400 glass marbles vs a helter-skelter (wait for the rainbow) 🌀",
            "Marbles racing down a spiral slide 🌀",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                "Glass marbles racing down a giant spiral slide round a wooden pole: 10, 100, then 400 of them, "
                "riding up the wall as they speed up and rolling out over a round tray that ends in "
                "rainbow rings. Real physics, every marble simulated. 100% 3D, made with code. 🌀\n\n"
                "#satisfying #oddlysatisfying #asmr #marbles #marblerun #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "marbles",
                "marble run",
                "spiral slide",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
                "simulation",
            ],  # fmt: skip
        }
    if plan.get("kind") == "scale":
        titles = [
            "1000 marbles vs 1 bowling ball (wait for it) ⚖️",
            "How many marbles does it take to lift a bowling ball? ⚖️",
            "Marbles vs a bowling ball on a giant balance ⚖️",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                "A giant brass balance in a workshop: a bowling ball in one pan, and glass marbles pouring into the "
                "other, 100, 500, then 1000, until the beam finally swings over. Real physics, every marble is its "
                "own ball. 100% 3D, made with code. ⚖️\n\n#satisfying #oddlysatisfying #asmr #marbles #physics #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "marbles",
                "bowling ball",
                "balance scale",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
            ],  # fmt: skip
        }
    if plan.get("kind") == "cradle":
        titles = [
            "Newton's cradle: 1, 2, 3 and 4 balls 🔘",
            "Why does the same number of balls fly out? 🔘",
            "The most satisfying desk toy ever made 🔘",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                "A Newton's cradle on a wooden desk: swing 1, 2, 3, then 4 chrome balls in and exactly as many fly out "
                "the other side, because momentum and energy are both kept. Every click is a real steel hit. 100% 3D, "
                "made with code. 🔘\n\n#satisfying #oddlysatisfying #asmr #newtonscradle #physics #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "newton's cradle",
                "desk toy",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
                "momentum",
            ],  # fmt: skip
        }
    if plan.get("kind") == "billiards":
        rounds = plan.get("rounds", ["15 BALLS", "105 BALLS", "1035 BALLS"])
        counts = [r.split()[0] for r in rounds]
        titles = [
            f"Breaking {', '.join(counts[:-1])} and {counts[-1]} pool balls 🎱",
            f"What does a {counts[-1]}-ball break look like? 🎱",
            f"1 cue ball vs {counts[-1]} pool balls (wait for it) 🎱",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"The break shot on a pool table, three times: {', '.join(counts)} balls racked in a triangle and one "
                "white cue ball. Real physics, every ball simulated, every click is a real hit. 100% 3D, made with "
                "code. 🎱\n\n#satisfying #oddlysatisfying #asmr #pool #billiards #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "pool",
                "billiards",
                "break shot",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
                "simulation",
            ],  # fmt: skip
        }
    if plan.get("kind") == "jar":
        rounds = plan.get("rounds", ["1 MARBLE", "10 MARBLES", "100 MARBLES", "1000 MARBLES"])
        counts = [r.split()[0] for r in rounds]
        titles = [
            f"{', '.join(counts[:-1])} and {counts[-1]} marbles into one jar (perfect rainbow) 🌈",
            f"Can {counts[-1]} marbles fit in one jar? 🌈",
            f"{counts[-1]} marbles fill a glass jar (wait for the rainbow) 🌈",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"Marbles poured into a big glass jar: {', '.join(counts)} of them, and the last ones fill it to "
                "the brim in perfect rainbow layers. Real physics, every marble simulated, every clink is a real "
                "hit. 100% 3D, made with code. 🌈\n\n#satisfying #oddlysatisfying #asmr #marbles #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "marbles",
                "glass jar",
                "rainbow",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
                "simulation",
            ],  # fmt: skip
        }
    if plan.get("kind") == "towers":
        rounds = plan.get("rounds", ["24 BLOCKS", "42 BLOCKS", "60 BLOCKS"])
        counts = [r.split()[0] for r in rounds]
        titles = [
            f"Wrecking ball vs {', '.join(counts[:-1])} and {counts[-1]} wooden blocks 🧱",
            f"Can a wrecking ball topple a {counts[-1]}-block tower? 🧱",
            f"Wrecking ball vs a {counts[-1]}-block tower (wait for it) 🧱",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"A steel wrecking ball swings through towers of {', '.join(counts)} wooden blocks, each one taller. "
                "Real physics, every block simulated. 100% 3D, made with code. 🧱\n\n"
                "#satisfying #oddlysatisfying #asmr #wreckingball #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "wrecking ball",
                "wooden blocks",
                "block tower",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
                "simulation",
            ],  # fmt: skip
        }
    if plan.get("kind") == "press":
        things = plan.get("things", ["rubber ball", "soda can", "jelly", "orange"])
        titles = [
            f"Hydraulic press vs {', '.join(things[:-1])} and {things[-1]} 🔩",
            f"Which ones spring back? Hydraulic press vs {len(things)} things 🔩",
            f"Hydraulic press vs a {things[-1]} (wait for it) 🔩",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"A hydraulic press slowly crushes {', '.join(things)}. Some spring back, some stay flat for ever. "
                "100% 3D, made with code. 🔩\n\n#satisfying #oddlysatisfying #asmr #hydraulicpress #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "hydraulic press",
                "crushing",
                "asmr",
                "relaxing",
                "3d animation",
                "squish",
                "press",
                "blender",
            ],  # fmt: skip
        }
    if plan.get("kind") == "crush":
        rounds = plan.get("rounds", ["1 KG", "5 KG", "10 KG"])
        heavy = rounds[-1].lower()
        titles = [
            f"{' vs '.join(r.lower() for r in rounds)} steel ball vs a cube of 729 magnets 🧲",
            f"How heavy does a ball need to be to break this cube? ({heavy}) 🧲",
            f"Dropping a {heavy} steel ball on a cube of magnetic balls 🧲",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"A steel ball dropped three times on a cube of 729 magnetic balls: {', '.join(rounds)}. "
                "Real physics: the heavier the ball, the more of the cube it tears apart. 100% 3D, made with code. "
                "🧲\n\n#satisfying #oddlysatisfying #asmr #physics #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "magnetic balls",
                "physics simulation",
                "steel ball",
                "asmr",
                "relaxing",
                "3d animation",
                "destruction",
                "blender",
            ],  # fmt: skip
        }
    if plan.get("kind") == "pour":
        names = plan.get("liquids", ["peanut butter", "honey", "maple syrup", "water"])
        titles = [
            f"From {names[0]} to {names[-1]}: pouring 4 liquids, thick to runny 🍯",
            f"Thickest to runniest: {', '.join(names)} 🍯",
            f"Watch {names[1]} fold like a rope 🍯 (then {names[-1]})",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"{', '.join(names).capitalize()}: poured one after another, from the thickest to the runniest. "
                "Thick ones stack up in coils, runny ones spread flat. 100% 3D, made with code. 🍯\n\n"
                "#satisfying #oddlysatisfying #asmr #honey #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "pouring",
                "honey",
                "liquid",
                "viscosity",
                "asmr",
                "relaxing",
                "3d animation",
                "honey coiling",
            ],  # fmt: skip
        }
    if plan.get("kind") == "liquids":
        names = plan.get("liquids", ["water", "oil", "honey", "mercury"])
        last = names[-1]
        titles = [
            f"Steel ball vs {', '.join(names[:-1])} and {last} 🫗",
            f"Which liquid stops a steel ball? Wait for the {last} 😳",
            f"Dropping steel balls into {len(names)} liquids 🫗 (the {last} one…)",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"The same steel ball, dropped into {', '.join(names)}. The thicker the liquid, the slower it sinks"
                + (
                    " — and on mercury steel floats, because mercury is heavier than steel."
                    if "mercury" in names
                    else "."
                )
                + " 100% 3D, made with code. 🫗\n\n#satisfying #oddlysatisfying #asmr #physics #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "liquids",
                "viscosity",
                "steel ball",
                "physics",
                "asmr",
                "relaxing",
                "3d animation",
                "experiment",
            ],  # fmt: skip
        }
    if plan.get("kind") == "dominoes":
        titles = [
            f"{balls} dominoes in a perfect spiral 🌀",
            f"Watch {balls} dominoes fall to the centre 🌀",
            f"The most satisfying domino spiral ({balls} dominoes) 🌀",
            f"{balls} dominoes, 1 push 👉🌀",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"One push and {balls} dominoes fall in a spiral, all the way to the centre. "
                "Every click you hear is a domino hitting the next one. 100% 3D, made with code. 🌀\n\n"
                "#satisfying #oddlysatisfying #asmr #dominoes #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "dominoes",
                "domino effect",
                "domino spiral",
                "asmr",
                "relaxing",
                "3d animation",
                "wooden dominoes",
                "chain reaction",
            ],  # fmt: skip
        }
    if plan.get("theme") == "xmas":
        titles = [
            f"{balls} mixed Christmas ornaments end up perfectly sorted 🎄🌈",
            f"Wait for the end: {balls} Christmas baubles sort themselves 🎄",
            f"{balls} Christmas ornaments, 1 funnel, a perfect rainbow 🎄",
        ]
        return {
            "title": titles[seed % len(titles)] + " #satisfying",
            "description": (
                f"Real physics: {balls} shiny Christmas ornaments pour through a Galton board under the fairy lights "
                "and pile up into (almost) a bell curve. Every jingle you hear is a real collision in the "
                "simulation. 100% 3D, made with code. Merry Christmas! 🎄✨\n\n"
                "#satisfying #oddlysatisfying #christmas #asmr #shorts"
            ),
            "tags": [
                "satisfying",
                "oddly satisfying",
                "christmas",
                "christmas ornaments",
                "galton board",
                "christmas asmr",
                "physics simulation",
                "relaxing",
                "3d animation",
                "bell curve",
            ],  # fmt: skip
        }
    titles = [
        f"{balls} mixed marbles end up perfectly sorted 🌈",
        f"Wait for the end: {balls} marbles sort themselves by colour 🌈",
        f"{balls} marbles, 1 funnel, a perfect rainbow 🌈",
        f"Random mix in, perfect rainbow out ({balls} marbles) 🌈",
    ]
    return {
        "title": titles[seed % len(titles)] + " #satisfying",
        "description": (
            f"Real physics: {balls} marbles pour through a Galton board and pile up into (almost) a bell curve. "
            "Every sound you hear is a real collision in the simulation. 100% 3D, made with code. 🎱\n\n"
            "#satisfying #oddlysatisfying #asmr #physics #shorts"
        ),
        "tags": [
            "satisfying",
            "oddly satisfying",
            "galton board",
            "marble run",
            "physics simulation",
            "asmr",
            "relaxing",
            "3d animation",
            "marbles",
            "bell curve",
        ],  # fmt: skip
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["bake", "render", "finish"])
    parser.add_argument("--work", type=Path, default=Path("work"))
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--kind", choices=KINDS, default=None)
    parser.add_argument("--theme", choices=["", "xmas"], default="")  # Dec 8: a Christmas look for the marbles
    parser.add_argument("--shard", type=int, default=0)
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--upload", action="store_true")
    args = parser.parse_args()
    cli = str(ROOT / "render_engines" / "satisfy" / "cli.py")
    if args.command == "bake":
        seed = args.seed or todays_seed()
        kind = args.kind or plan_kind(seed)
        subprocess.run([blender(), "-b", "--factory-startup", "-P", cli, "--", "bake", str(args.work), str(seed),
                        str(plan_balls(seed)), kind, args.theme], check=True)  # fmt: skip
        return 0
    plan = json.loads((args.work / "plan.json").read_text())
    if args.command == "render":
        frames = plan["frames"]
        per = math.ceil(frames / args.shards)
        first, last = 1 + args.shard * per, min(frames, (args.shard + 1) * per)
        if first <= last:
            subprocess.run(
                [blender(), "-b", "-P", cli, "--", "render", str(args.work), str(first), str(last)], check=True
            )
        return 0
    audio = synth(plan, args.work / "sound.wav")
    video = args.work / f"satisfy_{plan['seed']}.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(plan["fps"]),
         "-i", str(args.work / "frames" / "%05d.png"), "-i", str(audio),
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
         str(video)],
        check=True,
    )  # fmt: skip
    meta = metadata(plan)
    (args.work / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    result = {"video": str(video), **meta}
    if args.upload:
        from app.core.config import get_settings
        from app.models.enums import PrivacyStatus
        from app.services.youtube.base import UploadRequest
        from app.services.youtube.data_api import YouTubeDataAPIPublisher

        publisher = YouTubeDataAPIPublisher(get_settings())
        if meta["title"] in publisher.recent_titles():  # a late scheduled run re-made today's video (Dec 4)
            print(json.dumps({**result, "skipped": "already uploaded"}, ensure_ascii=False, indent=1))
            return 0
        up = publisher.upload(
            UploadRequest(video_path=video, title=meta["title"], description=meta["description"], tags=meta["tags"],
                          category_id="24", privacy=PrivacyStatus.PRIVATE, made_for_kids=False, language="en")
        )  # fmt: skip
        result["youtube_video_id"] = up.youtube_video_id
        result["privacy"] = up.privacy
    print(json.dumps(result, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
