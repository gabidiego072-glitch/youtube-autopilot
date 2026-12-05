"""'¿Qué pasaría si tu casa tuviera PATAS GIGANTES?' (Dec 5, the owner: "no quiero que se repitan los vídeos": an idea
that has never been on either channel, in the spirit of the house on wheels, the channel's best video). ONE house, ONE
walk, each part caused by the last:

  one morning your house starts to shake -> two pairs of giant legs push it up -> its first step, onto the street ->
  down the street, a footprint at every step -> the cars drive between its legs -> it wades across the lake -> from
  the porch you see over every roof -> it sits down in the park, tired... and tomorrow, will it run?

params: stage (one of STAGES). The neighbourhood, the street and the lake are the balloon video's (balloons.py), with
a new story and new shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math
import random

from mathutils import Matrix, Vector

from render_engines.core.blender.animation import key
from render_engines.custom import balloons as B
from render_engines.custom import parts as P
from render_engines.custom.ramp import _camera, _hero

SEED = 512
STAGES = ("hook", "wake", "stand", "step", "street", "cars", "lake", "view", "sit", "run")
THIGH, SHIN, SHOE = 4.3, 4.0, 0.8
STAND = 0.9 + THIGH + SHIN + SHOE  # floor of the house above the ground when it stands
SWING = 0.34  # how far a leg swings each way (radians)
HIPS = ((-3.6, -2.8), (3.6, -2.8), (-3.6, 2.8), (3.6, 2.8))  # in the house's own space; 0 and 3 step together
EAST = -math.pi / 2  # heading that points the front door (+y) along the street (+x)


def _legs(rig) -> list:
    """Four giant legs in jeans and trainers under the house. Returns [(hip, knee)]."""
    jeans, shoe = P.mat("lg_jeans", "#3b5b8c", rough=0.8), P.mat("lg_shoe", "#f4f4f4", rough=0.5)
    sole, stripe = P.mat("lg_sole", "#d63a2f", rough=0.6), P.mat("lg_sock", "#f6c21a", rough=0.8)
    out = []
    for i, (x, y) in enumerate(HIPS):
        hip = P._empty(f"hip{i}")
        hip.parent = rig
        hip.location = (x, y, -0.9)
        P._mesh_object(f"thigh{i}", [(jeans, [((0, 0, -THIGH), (2.0, 2.0, THIGH))])]).parent = hip
        knee = P._empty(f"knee{i}")
        knee.parent = hip
        knee.location = (0, 0, -THIGH)
        shin = P._mesh_object(
            f"shin{i}",
            [
                (jeans, [((0, 0, -SHIN + 0.8), (1.8, 1.8, SHIN - 0.8))]),
                (stripe, [((0, 0, -SHIN), (1.6, 1.6, 0.8))]),
                (shoe, [((0, 0.5, -SHIN - SHOE + 0.2), (2.2, 3.6, SHOE - 0.2))]),
                (sole, [((0, 0.5, -SHIN - SHOE), (2.3, 3.7, 0.2))]),
            ],
        )
        shin.parent = knee
        out.append((hip, knee))
    return out


def _house():
    rig = B._house()
    return rig, _legs(rig)


def _pose(legs, frame: int, hip: float, knee: float) -> None:
    for h, k in legs:
        key(h, "rotation_euler", frame, (hip, 0, 0))
        key(k, "rotation_euler", frame, (knee, 0, 0))


def _walk(rig, legs, f0: int, f1: int, start, heading: float, fps: int, stride: float = 6.0, period: float = 0.8):
    """Walk from `start` along `heading`, one step every `period` seconds, two legs at a time. The body dips when both
    feet are down and rises as the legs pass under it. Returns the footfalls [(frame, (x, y))]."""
    T = max(6, round(fps * period))
    d = Vector((-math.sin(heading), math.cos(heading), 0))
    rot = Matrix.Rotation(heading, 3, "Z")
    reach = (THIGH + SHIN + SHOE) * math.sin(SWING)
    steps = []
    for k in range((f1 - f0) // T + 2):
        f = f0 + k * T
        p = Vector((start[0], start[1], 0.0)) + d * stride * k
        key(rig, "location", f, (p.x, p.y, STAND - 0.55))
        key(rig, "rotation_euler", f, (0, 0.035 * (1 if k % 2 else -1), heading))
        pm = p + d * stride * 0.5
        key(rig, "location", f + T // 2, (pm.x, pm.y, STAND))
        for i, (h, kn) in enumerate(legs):
            swing = (k % 2 == 0) == (i in (0, 3))
            key(h, "rotation_euler", f, (-SWING if swing else SWING, 0, 0))
            key(kn, "rotation_euler", f, (0, 0, 0))
            key(kn, "rotation_euler", f + T // 2, (-0.9 if swing else 0, 0, 0))
            if k and not swing:  # this foot has just come down, ahead of the hip
                at = p + rot @ Vector((HIPS[i][0], HIPS[i][1] + reach, 0))
                steps.append((f, (at.x, at.y)))
    return steps


def _prints(steps, fps: int, cam=None, upto: int | None = None, water: bool = False) -> None:
    """A footprint and a puff of dust (or a splash) at each footfall; the camera jolts with every step."""
    for n, (f, (x, y)) in enumerate(steps):
        if upto is not None and f > upto:
            break
        if water:
            _splash(f"spl{n}", (x, y), f, fps, n)
        else:
            P.landing(f"fp{n}", (x, y, 0.0), f, fps, size=2.6, seed=SEED + n, ground="#a89f92")
        if cam is not None:
            P.shake(cam, f, fps, strength=0.07, seconds=0.25, seed=n)


def _splash(name: str, at, frame: int, fps: int, seed: int) -> None:
    water = P._soft(f"{name}_w", "#e3f2fc")
    rng = random.Random(seed)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        p = P._sphere(f"{name}{i}", 0.7, water, (at[0], at[1], 0.2))
        p.visible_shadow = False
        P._appear(p, frame)
        key(p, "location", frame, (at[0] + math.cos(a) * 1.5, at[1] + math.sin(a) * 1.5, 0.2))
        out = (at[0] + math.cos(a) * 5, at[1] + math.sin(a) * 5, rng.uniform(3, 6))
        key(p, "location", frame + int(fps * 0.5), out)
        key(p, "scale", frame + int(fps * 0.5), (1.6, 1.6, 1.6))
        key(p, "scale", frame + int(fps * 1.0), (0.001, 0.001, 0.001))


def _porch(rig, frame: int):
    """You, on the porch, riding with the house."""
    you = _hero((2.0, B.D / 2 + 1.6, 0.4), 0.0, frame)
    you.root.parent = rig
    return you


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "street")
    stage = stage if stage in STAGES else "street"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = scene.render.fps or 24

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    B._sky(scene, "low")
    B._ground(random.Random(B.SEED))
    S = B.STREET_Y
    rig, legs = _house()

    if stage == "wake":  # one morning, your house starts to shake
        key(rig, "location", f0, (0, 0, 0))
        for k, f in enumerate(range(at(0.25), f1 + 1, 3)):
            key(rig, "rotation_euler", f, (0.012 * (1 if k % 2 else -1), 0.015 * (-1 if k % 3 else 1), 0))
        for h, _ in legs:
            h.scale = (1, 1, 0.001)  # the legs are still folded away inside
        for i in range(3):
            p = _hero((-6 + 6 * i, S + 4.0, 0.18), math.pi, f0)
            p.look_at(at(0.3), (0, 0, 4))
            p.raise_arm(at(0.45 + 0.1 * i), at(0.55 + 0.1 * i), "R", hold=40)
        cam = _camera(scene, (16, S + 9, 2.6), (0, 0, 4.5), 20, f0, f1, 0.05)
        P.shake(cam, at(0.25), fps, strength=0.05, seconds=float(f1 - at(0.25)) / fps)
    elif stage == "stand":  # two pairs of giant legs push it up
        up0, up1 = at(0.15), at(0.75)
        for f, t in ((f0, 0.0), (up0, 0.0), ((up0 + up1) // 2, 0.6), (up1, 1.0), (up1 + 6, 1.03), (up1 + 10, 1.0)):
            key(rig, "location", f, (0, 0, STAND * t))
            for h, _ in legs:  # the legs grow out as the house rises: the feet stay on the ground
                key(h, "scale", f, (1, 1, max(0.001, t)))
        _pose(legs, f0, 0, 0)
        _camera(scene, (18, S + 12, 1.6), (0, 0, 9), 18, f0, f1, 0.03)
    elif stage == "step":  # its first step, onto the street
        steps = _walk(rig, legs, at(0.15), f1, (0, 0), 0.0, fps, stride=5.0, period=0.9)
        key(rig, "location", f0, (0, 0, STAND))
        for i in range(3):
            p = _hero((14 + 5 * i, S + 4.0, 0.18), math.pi / 2, f0)
            p.look_at(f0, (0, 6, 10))
            p.cover(at(0.4 + 0.1 * i), f1)
        cam = _camera(scene, (34, S + 2, 3.0), (2, 6, 8), 20, f0, f1, 0.04)
        _prints(steps, fps, cam, f1)
    elif stage in ("street", "hook"):  # down the street, a footprint at every step
        x0 = 20.0 if stage == "street" else 70.0
        steps = _walk(rig, legs, f0, f1, (x0, S), EAST, fps)
        if stage == "street":
            cam = _camera(scene, (-30, -22, 3), (6, 0, 6), 22, f0, f1, follow=rig)
        else:  # right in its way, low on the road: it comes straight at you
            cam = _camera(scene, (x0 + 40, S - 1.5, 2.2), (x0 + 6, S, 9), 18, f0, f1, 0.04)
        _prints(steps, fps, cam, f1)
    elif stage == "cars":  # the cars drive between its legs
        x0 = 120.0
        steps = _walk(rig, legs, f0, f1, (x0, S), EAST, fps, stride=5.0, period=0.9)
        cols = ["#d63a2f", "#ecf0f1", "#2f7fd6", "#f6c21a", "#2ecc71"]
        for i in range(5):
            c = P.car(f"lc{i}", (x0 + 40 + 12 * i, S, 0), math.pi, "taxi" if i == 2 else "sedan", cols[i])
            P.drive(c, f0, f1, 60.0)
        cam = _camera(scene, (x0 + 30, S - 2.5, 1.3), (x0 + 4, S, 4.5), 16, f0, f1, 0.03)
        _prints(steps, fps, cam, f1)
    elif stage == "lake":  # it wades across the lake
        L = B.LAKE
        start = (L.x - 18, L.y - 20)
        steps = _walk(rig, legs, f0, f1, start, -0.6, fps, stride=5.5, period=0.9)
        cam = _camera(scene, (L.x + 20, L.y - 30, 5.0), (L.x - 6, L.y - 8, 8), 20, f0, f1, 0.04)
        _prints(steps, fps, cam, f1, water=True)
    elif stage == "view":  # from the porch you see over every roof
        x0 = 40.0
        _walk(rig, legs, f0, f1, (x0, S), EAST, fps)
        you = _porch(rig, f0)
        you.raise_arm(at(0.4), at(0.5), "R", hold=50)
        _camera(scene, (-14, -9, 9), (30, 0, -7), 20, f0, f1, follow=rig)
    elif stage == "sit":  # it sits down in the park, tired
        x, y = 260.0, S
        key(rig, "location", f0, (x, y, STAND))
        key(rig, "rotation_euler", f0, (0, 0, EAST))
        down = at(0.6)
        key(rig, "location", at(0.2), (x, y, STAND))
        key(rig, "location", down, (x, y, 1.6))
        key(rig, "location", down + 5, (x, y, 1.9))
        key(rig, "location", down + 9, (x, y, 1.6))
        _pose(legs, f0, 0, 0)
        _pose(legs, at(0.2), 0, 0)
        for h, k in legs:  # thighs forward, shins folded back, like sitting on its heels
            key(h, "rotation_euler", down, (math.radians(-80), 0, 0))
            key(k, "rotation_euler", down, (math.radians(160), 0, 0))
        _camera(scene, (x + 30, y - 20, 3.0), (x, y, 4), 22, f0, f1, 0.04)
    elif stage == "run":  # and tomorrow... will it run?
        x0 = 300.0
        steps = _walk(rig, legs, f0, f1, (x0, S), EAST, fps, stride=11.0, period=0.42)
        cam = _camera(scene, (-26, -12, -6), (8, 0, -2), 18, f0, f1, follow=rig)
        _prints(steps, fps, cam, f1)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
