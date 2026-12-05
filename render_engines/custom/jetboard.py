"""'What if your skateboard had a JET ENGINE?' (Dec 5, the owner: "no quiero que se repitan los vídeos": an idea that
has never been on either channel). ONE board, ONE ride down ONE street, each part caused by the last:

  your old skateboard -> you strap a jet engine to its tail -> you light it: flames and smoke -> it blasts off down
  the street -> faster than the cars -> it weaves through the traffic jam -> it jumps the whole crossing -> the fuel
  runs out and it sputters -> it rolls to a stop... and tomorrow, wings?

params: stage (one of STAGES). The street and the city are the ramp video's (ramp.py), with a new story and new
shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key
from render_engines.custom import balloons as B
from render_engines.custom import parts as P
from render_engines.custom import ramp as R
from render_engines.custom.ramp import _arc, _camera, _hero

SEED = 1205
STAGES = ("hook", "board", "engine", "ignite", "launch", "street", "traffic", "jump", "empty", "stop")
LANE = -4.2  # the board rides here, beside the queue
DECK = 0.32  # top of the deck above the road


def _board(name: str = "board"):
    """A skateboard (nose along +x) with a jet engine on its tail and a flame behind it.
    Returns (board, engine, flame)."""
    board = P._empty(name)
    deck, grip = P.mat("jb_deck", "#c0392b", rough=0.5), P.mat("jb_grip", "#1d1d1f", rough=0.9)
    truck, wheel = P.mat("jb_truck", "#c9ced6", rough=0.3, metal=0.7), P.mat("jb_wheel", "#f2e9d8", rough=0.4)
    P._mesh_object(
        f"{name}_deck",
        [
            (deck, [((0, 0, DECK - 0.07), (1.5, 0.45, 0.05))]),
            (grip, [((0, 0, DECK - 0.02), (1.42, 0.41, 0.02))]),
            (truck, [((x, 0, 0.14), (0.12, 0.34, 0.11)) for x in (-0.5, 0.5)]),
            (wheel, [((x, y, 0.0), (0.14, 0.09, 0.16)) for x in (-0.5, 0.5) for y in (-0.2, 0.2)]),
        ],
    ).parent = board
    engine = P._empty(f"{name}_jet")
    engine.parent = board
    engine.location = (-0.75, 0, DECK + 0.12)
    metal, dark = P.mat("jb_metal", "#9aa3ad", rough=0.25, metal=0.9), P.mat("jb_nozzle", "#2b2b2e", rough=0.4)
    P._mesh_object(
        f"{name}_jet_body",
        [
            (metal, [((0.05, 0, -0.14), (0.7, 0.3, 0.28))]),
            (dark, [((-0.38, 0, -0.12), (0.12, 0.26, 0.24))]),
            (P.mat("jb_strap", "#f6c21a", rough=0.7), [((x, 0, -0.16), (0.06, 0.34, 0.32)) for x in (-0.1, 0.25)]),
        ],
    ).parent = engine
    flame = P._mesh_object(
        f"{name}_flame",
        [
            (P.mat("jb_flame", "#ff7a1a", emit=2.5), [((-0.7, 0, -0.08), (0.7, 0.16, 0.16))]),
            (P.mat("jb_core", "#ffd36b", emit=4.0), [((-0.55, 0, -0.05), (0.45, 0.09, 0.1))]),
        ],
    )
    flame.parent = engine
    flame.scale = (0.001, 0.001, 0.001)
    return board, engine, flame


def _rider(board):
    """You, standing on the board sideways, arms out for balance."""
    you = build_character("you", R.HERO_COLOURS, (0, 0, 0), hat=False)
    you.root.parent = board
    you.root.location = (0.05, 0, DECK)
    you.root.rotation_euler = (0, 0, -math.pi / 2)
    for side, s in (("L", 1), ("R", -1)):
        you.arms[side].rotation_euler = (0, math.radians(75 * s), 0)
        you.legs[side].rotation_euler = (math.radians(14 * s), 0, 0)
    return you


def _burn(flame, f0: int, f1: int, size: float = 1.0, sputter: bool = False) -> None:
    """The flame flickers (and, out of fuel, coughs and dies)."""
    rng = random.Random(f0)
    for k, f in enumerate(range(f0, f1 + 1, 2)):
        s = size * rng.uniform(0.8, 1.2)
        if sputter:
            t = (f - f0) / max(1, f1 - f0)
            s *= 0.0 if (k % 5 in (1, 2) and t > 0.2) or t > 0.8 else (1 - t)
        key(flame, "scale", f, (max(0.001, s * rng.uniform(0.9, 1.4)), max(0.001, s), max(0.001, s)))


def _smoke(board, f0: int, f1: int, every: int = 3, seed: int = 0) -> None:
    """Puffs left behind the engine, growing and fading where they were born."""
    soft = P._soft("jb_smoke", "#d9d9d9")
    rng = random.Random(seed)
    path = board.animation_data.action.fcurves if board.animation_data and board.animation_data.action else []
    curves = {(fc.data_path, fc.array_index): fc for fc in path}

    def where(f):
        if ("location", 0) not in curves:
            return Vector(board.location)
        return Vector(tuple(curves[("location", i)].evaluate(f) for i in range(3)))

    for n, f in enumerate(range(f0, f1, every)):
        p = where(f) + Vector((-1.3, rng.uniform(-0.2, 0.2), DECK + 0.1))
        puff = P._sphere(f"jb_puff{seed}_{n}", 0.35, soft, tuple(p))
        puff.visible_shadow = False
        P._appear(puff, f)
        key(puff, "scale", f, (0.5, 0.5, 0.5))
        key(puff, "location", f, tuple(p))
        key(puff, "location", f + 18, tuple(p + Vector((rng.uniform(-1, 0), rng.uniform(-0.6, 0.6), 1.2))))
        key(puff, "scale", f + 18, (1.4, 1.4, 1.2))
        key(puff, "scale", f + 30, (0.001, 0.001, 0.001))


def _ride(board, f0: int, f1: int, a, b, ease: float = 1.0, wobble: float = 0.0) -> None:
    a, b = Vector(a), Vector(b)
    yaw = math.atan2(b.y - a.y, b.x - a.x)
    for i in range(13):
        t = i / 12
        f = f0 + round((f1 - f0) * t)
        p = a.lerp(b, t**ease)
        p.y += wobble * math.sin(t * 2 * math.pi * 2)
        key(board, "location", f, tuple(p))
        key(board, "rotation_euler", f, (0.12 * wobble * math.cos(t * 4 * math.pi), 0, yaw))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "street")
    stage = stage if stage in STAGES else "street"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = scene.render.fps or 24
    rng = random.Random(SEED + STAGES.index(stage))

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    B._sky(scene, "mid")
    R._streets()
    R._city(random.Random(R.SEED))
    R._house()
    H = R.HOUSE  # your house; its door faces the street
    board, engine, flame = _board()
    home = (H.x, -9.2, 0.18)  # on the sidewalk in front of your house

    if stage == "board":  # your old skateboard
        board.location = home
        you = _hero((H.x + 1.6, -10.4, 0.18), math.pi * 0.75, f0)
        you.look_at(f0, home)
        engine.scale = (0.001, 0.001, 0.001)
        _camera(scene, (H.x + 4.5, -6.2, 1.1), (H.x, -9.4, 0.4), 22, f0, f1, 0.06)
    elif stage == "engine":  # you strap a jet engine to its tail
        board.location = home
        you = _hero((H.x - 0.6, -10.6, 0.18), math.pi * 0.6, f0)
        you.look_at(f0, home)
        you.raise_arm(at(0.6), at(0.7), "R", hold=40)
        pop = at(0.3)
        key(engine, "scale", f0, (0.001, 0.001, 0.001))
        key(engine, "scale", pop, (0.001, 0.001, 0.001))
        key(engine, "scale", pop + 5, (1.25, 1.25, 1.25))
        key(engine, "scale", pop + 9, (1, 1, 1))
        _camera(scene, (H.x - 4.0, -6.6, 1.3), (H.x - 0.3, -9.3, 0.4), 22, f0, f1, 0.05)
    elif stage == "ignite":  # you light it: flames and smoke
        board.location = home
        _rider(board)
        key(board, "location", f0, home)
        for k, f in enumerate(range(at(0.3), f1 + 1, 2)):  # it shakes, held back by your weight
            key(board, "location", f, (H.x + 0.03 * (1 if k % 2 else -1), -9.2, 0.18))
        _burn(flame, at(0.3), f1, 1.3)
        _smoke(board, at(0.3), f1, 5, seed=1)
        cam = _camera(scene, (H.x + 2.5, -13.0, 1.1), (H.x - 0.3, -9.2, 0.8), 20, f0, f1, 0.05)
        P.shake(cam, at(0.3), fps, strength=0.03, seconds=float(f1 - at(0.3)) / fps)
    elif stage == "launch":  # it blasts off down the street
        go = at(0.2)
        key(board, "location", f0, home)
        key(board, "location", go, home)
        key(board, "location", go + 4, (H.x + 1.5, -7.0, 0.05))
        _ride(board, go + 4, f1, (H.x + 1.5, LANE, 0.0), (H.x + 70, LANE, 0.0), ease=2.0)
        _rider(board)
        _burn(flame, f0, f1, 1.6)
        _smoke(board, f0, f1, 4, seed=2)
        cam = _camera(scene, (-4.5, -3.0, 1.4), (1.0, 0, 0.8), 18, f0, f1, follow=board)
        P.shake(cam, go, fps, strength=0.08, seconds=0.6)
    elif stage in ("street", "hook"):  # faster than the cars
        x0 = 60.0 if stage == "street" else 140.0
        _ride(board, f0, f1, (x0, LANE, 0), (x0 + 75, LANE, 0), wobble=0.15)
        _rider(board)
        _burn(flame, f0, f1, 1.7)
        _smoke(board, f0, f1, 3, seed=3)
        cols = ["#2f7fd6", "#ecf0f1", "#2ecc71"]
        for i in range(3):
            c = P.car(f"sc{i}", (x0 + 8 + 16 * i, -1.4, 0), 0.0, "sedan", cols[i])
            P.drive(c, f0, f1, 30.0)
        if stage == "street":  # riding alongside, low
            cam = _camera(scene, (1.5, -4.0, 0.9), (0.4, 0, 0.9), 18, f0, f1, follow=board)
        else:  # just ahead of the board, looking back at you
            cam = _camera(scene, (4.5, -1.2, 0.7), (0, 0, 1.0), 16, f0, f1, follow=board)
        P.shake(cam, f0, fps, strength=0.02, seconds=float(f1 - f0) / fps)
    elif stage == "traffic":  # it weaves through the traffic jam
        x0 = 30.0
        for i in range(10):  # a queue in both lanes, stopped
            for j, lane in enumerate((-2.6, 2.6)):
                P.car(f"tj{i}{j}", (x0 + 4 + 7 * i, lane, 0), 0.0, rng.choice(("sedan", "sedan", "taxi")),
                      rng.choice(["#d63a2f", "#2f7fd6", "#ecf0f1", "#f6c21a", "#34495e"]))  # fmt: skip
        _ride(board, f0, f1, (x0, 0.0, 0), (x0 + 72, 0.0, 0), wobble=0.5)
        _rider(board)
        _burn(flame, f0, f1, 1.5)
        _camera(scene, (-7, -2.0, 3.2), (6, 0, 0.6), 18, f0, f1, follow=board)
    elif stage == "jump":  # it jumps the whole crossing
        X = R.CROSS_X
        a, b = (X - 26, LANE, 0.0), (X + 22, LANE, 0.0)
        up, down = at(0.25), at(0.8)
        _ride(board, f0, up, (X - 40, LANE, 0), a)
        _arc(board, up, down, a, b, 7.0)
        key(board, "location", f1, (X + 34, LANE, 0.0))
        _rider(board)
        _burn(flame, f0, f1, 1.8)
        for i, y in enumerate((-30, -14, 10, 26)):  # traffic on the cross street
            c = P.car(f"xc{i}", (X + (3 if y < 0 else -3), y, 0), math.pi / 2 if y < 0 else -math.pi / 2, "sedan",
                      ["#d63a2f", "#2ecc71", "#ecf0f1", "#2f7fd6"][i])  # fmt: skip
            P.drive(c, f0, f1, 20.0)
        P.landing("jb_land", (X + 22, LANE, 0), down, fps, size=1.6, seed=SEED, ground="#6b6e73")
        _camera(scene, (X - 2, -17, 1.4), (X, LANE, 4.5), 16, f0, f1, 0.03)
    elif stage == "empty":  # the fuel runs out: it coughs and slows down
        x0 = 200.0
        _ride(board, f0, f1, (x0, LANE, 0), (x0 + 36, LANE, 0), ease=0.6)
        you = _rider(board)
        you.arms["R"].rotation_euler = (math.radians(150), 0, 0)
        _burn(flame, f0, f1, 1.4, sputter=True)
        _smoke(board, f0, f1, 2, seed=5)
        _camera(scene, (-5.5, -3.5, 1.4), (0.5, 0, 0.9), 20, f0, f1, follow=board)
    elif stage == "stop":  # it rolls to a stop... and tomorrow, wings?
        x0 = 240.0
        _ride(board, f0, at(0.55), (x0, LANE, 0), (x0 + 10, LANE, 0), ease=0.45)
        you = _rider(board)
        you.wave(at(0.6), f1, "R")
        flame.scale = (0.001, 0.001, 0.001)
        P._sphere("jb_last", 0.4, P._soft("jb_smoke", "#d9d9d9"), (x0 + 9, LANE, 0.6))
        _camera(scene, (x0 + 15, LANE - 4.5, 1.2), (x0 + 9, LANE, 1.0), 20, f0, f1, 0.05)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
