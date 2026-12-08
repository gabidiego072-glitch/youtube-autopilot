"""'¿Qué pasaría si tu PARAGUAS te hiciera volar?' (Dec 8, for Dec 9: an everyday thing with a visible physical
change; an idea that has never been on either channel). In the BEACH world (worlds.beach), never used before:
  you open your umbrella on the beach and the sea wind lifts you -> you fly over the whole beach -> all the beach
  umbrellas fly after you -> over the pier -> so high the boats look like toys -> round the lighthouse -> the
  gulls fly beside you -> the wind stops and you drop into the sea, SPLASH -> back to the shore... and now you know.
params: stage (one of STAGES).
"""

from __future__ import annotations

import math
import random

from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "open", "beach", "umbrellas", "pier", "boats", "lighthouse", "gulls", "splash", "again")
EAST = -math.pi / 2  # the hero faces +x (towards the sea)


def _umbrella(name: str, parent=None, offset=(0.25, 0.0, 1.95), colour: str = "#e63946"):
    """A big red umbrella with a white tip: pole, canopy and handle. Returns its root (the handle)."""
    root = P._empty(f"{name}_root")
    canopy = W.cones(f"{name}_canopy", P.mat("um_red", colour, 0.55), [(0, 0, 2.6, 2.4, 0.0, 0.9)], 16)
    tip = W.cones(f"{name}_tip", P.mat("um_white", "#f4f4f4", 0.5), [(0, 0, 3.4, 0.25, 0.0, 0.35)], 10)
    pole = W.cones(f"{name}_pole", P.mat("um_pole", "#2b2b2e", 0.4), [(0, 0, 0, 0.05, 0.05, 3.1)], 8)
    for ob in (canopy, tip, pole):
        ob.parent = root
    if parent is not None:
        root.parent = parent
        root.location = offset
    return root, canopy


def _open(canopy, f0: int, f1: int) -> None:
    """The canopy springs open: from a thin closed cone to a wide dome."""
    key(canopy, "scale", f0, (0.15, 0.15, 1.0))
    key(canopy, "scale", f1, (1.0, 1.0, 1.0))


def _flyer(points, f0: int, f1: int, sway: float = 0.12):
    """You, holding the umbrella over your head with both hands, flying along `points`."""
    you = _hero(tuple(points[0]), EAST, f0)
    for side in ("L", "R"):
        you.raise_arm(f0, f0 + 1, side, hold=f1 - f0 + 30)
    root, canopy = _umbrella("um", you.root)
    n = len(points) - 1
    for k, p in enumerate(points):
        f = f0 + round((f1 - f0) * k / n)
        key(you.root, "location", f, tuple(p))
        key(you.root, "rotation_euler", f, (sway * math.sin(k * 1.7), 0, EAST))
    return you, root, canopy


def _gulls(f0: int, f1: int, start, end, n: int = 6, seed: int = 3) -> None:
    """White gulls flapping along beside you."""
    rng = random.Random(seed)
    white, grey = P.mat("um_gull", "#f7f7f7", 0.8), P.mat("um_gull_wing", "#c9ced6", 0.8)
    for i in range(n):
        off = Vector((rng.uniform(-6, 6), rng.uniform(-5, 5), rng.uniform(-2, 3)))
        body = P._mesh_object(f"um_gull{i}", [(white, [((0, 0, 0), (0.8, 0.25, 0.25))])])
        for s in (-1, 1):
            wing = P._mesh_object(f"um_gwing{i}{s}", [(grey, [((0, s * 0.55, 0.05), (0.35, 1.1, 0.04))])])
            wing.parent = body
            for k, f in enumerate(range(f0, f1 + 1, 5)):
                key(wing, "rotation_euler", f, (s * (0.5 if (k + i) % 2 else -0.3), 0, 0))
        key(body, "location", f0, tuple(Vector(start) + off))
        key(body, "location", f1, tuple(Vector(end) + off * 1.2))


def _splash(at_point, f0: int, f1: int, n: int = 16, seed: int = 7) -> None:
    """A white splash of water bursting up where you hit the sea."""
    rng = random.Random(seed)
    me = P.ball_mesh("um_drop", 1.0, 1.0, 2)
    m = P.mat("um_foam", "#eef8ff", 0.4)
    for i in range(n):
        o = P.instance(f"um_drop{i}", me, m, tuple(at_point))
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.5, 2.2)
        base = Vector(at_point)
        key(o, "location", f0, tuple(base))
        key(o, "scale", f0, (0.01, 0.01, 0.01))
        key(
            o,
            "location",
            f0 + (f1 - f0) // 2,
            tuple(base + Vector((r * math.cos(a), r * math.sin(a), rng.uniform(2, 5)))),
        )
        key(o, "scale", f0 + (f1 - f0) // 2, (0.5, 0.5, 0.5))
        key(o, "location", f1, tuple(base + Vector((1.6 * r * math.cos(a), 1.6 * r * math.sin(a), 0))))
        key(o, "scale", f1, (0.2, 0.2, 0.2))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "beach")
    stage = stage if stage in STAGES else "beach"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.beach(scene)
    spot, lh = world["spot"], world["landmark"]

    if stage == "hook":  # flying past the lighthouse, high over the sea
        you, _r, _c = _flyer([(118, -10, 16), (134, -8, 17), (150, -6, 16.5)], f0, f1)
        _gulls(f0, f1, (116, -8, 17), (150, -4, 17), n=3)
        _camera(scene, (-7.0, -7.5, 1.0), (3.0, 0.0, 1.8), 24, f0, f1, follow=you.root)
    elif stage == "open":  # you open your umbrella... and the wind LIFTS you
        p0 = Vector((spot.x, spot.y, 0.0))
        you, _r, canopy = _flyer([p0, p0 + Vector((0.6, 0, 0.6)), p0 + Vector((1.5, 0, 2.5)), p0 + Vector((3, 0, 6))],
                                 f0, f1, sway=0.05)  # fmt: skip
        _open(canopy, f0, at(0.2))
        _camera(scene, (spot.x - 7, spot.y - 12, 1.6), (spot.x + 1, spot.y, 3.0), 26, f0, f1, 0.3)
    elif stage == "beach":  # flying over the whole beach, past the umbrellas and the towels
        pts = [(20, -70 + 14 * k, 9 + 0.6 * math.sin(k)) for k in range(5)]
        you, _r, _c = _flyer(pts, f0, f1)
        you.set_yaw(f0, 0.0, turn_frames=0)
        _camera(scene, (6.0, -8.0, 0.5), (-1.0, 3.0, 0.5), 22, f0, f1, follow=you.root)
    elif stage == "umbrellas":  # every beach umbrella flies up after you
        for ob in [o for o in scene.objects if o.name.startswith("w_umbrella")]:
            key(ob, "location", f0, (0, 0, 0))
            key(ob, "location", at(0.25), (0.5, 0, 1.5))
            key(ob, "location", f1, (4, 2, 14))
        you, _r, _c = _flyer([(16, -26, 12), (20, -20, 15), (24, -14, 18)], f0, f1)
        _camera(scene, (-2.0, -46.0, 2.5), (18.0, -20.0, 7.0), 24, f0, f1, 0.25)
    elif stage == "pier":  # over the pier, out to sea
        you, _r, _c = _flyer([(52, -6, 9), (72, -5, 10), (92, -6, 10.5)], f0, f1)
        _camera(scene, (-8.0, -8.0, -1.0), (4.0, 2.0, -3.0), 22, f0, f1, follow=you.root)
    elif stage == "boats":  # so high the boats look like toys
        you, _r, _c = _flyer([(110, -30, 40), (130, -28, 42), (150, -26, 41)], f0, f1)
        _camera(scene, (-6.0, -5.0, 5.0), (8.0, 4.0, -14.0), 20, f0, f1, follow=you.root)
    elif stage == "lighthouse":  # round and round the lighthouse
        pts = [(lh.x + 14 * math.cos(a), lh.y + 14 * math.sin(a), 20) for a in [-2.2 + 0.55 * k for k in range(6)]]
        you, _r, _c = _flyer(pts, f0, f1)
        _camera(scene, (lh.x - 34, lh.y - 30, 14), (lh.x, lh.y, 18), 30, f0, f1, 0.2)
    elif stage == "gulls":  # the gulls fly beside you
        you, _r, _c = _flyer([(96, -14, 18), (112, -12, 19), (128, -10, 18)], f0, f1)
        _gulls(f0, f1, (96, -14, 18), (128, -10, 18))
        _camera(scene, (-3.0, -9.0, 0.5), (3.0, 0.0, 1.5), 22, f0, f1, follow=you.root)
    elif stage == "splash":  # the wind stops... and you drop into the sea: SPLASH!
        hit = Vector((88, -30, 0))
        you, root, canopy = _flyer([hit + Vector((-6, 0, 14)), hit + Vector((-2, 0, 9)), hit + Vector((0, 0, 1)),
                                    hit + Vector((0, 0, -1.2))], f0, at(0.55))  # fmt: skip
        key(canopy, "rotation_euler", at(0.35), (0, 0, 0))
        key(canopy, "rotation_euler", at(0.5), (0, 2.6, 0))  # blown inside out
        _splash(hit, at(0.5), f1)
        _camera(scene, (hit.x - 20, hit.y - 22, 4.0), (hit.x, hit.y, 3.0), 28, f0, f1, 0.25)
    else:  # "again": back on the shore, soaked, the umbrella closed
        you = _hero((38.0, -20.0, 0.0), math.pi / 2, f0)
        you.walk(f0, at(0.7), (38.0, -20.0), (30.0, -20.0), scene.render.fps or 24)
        root, canopy = _umbrella("um_closed")
        root.location = (31.0, -18.8, 0.0)
        root.rotation_euler = (0, 0.25, 0)
        key(canopy, "scale", f0, (0.15, 0.15, 1.0))
        _camera(scene, (24.0, -30.0, 1.6), (33.0, -19.0, 1.3), 26, f0, f1, 0.25)
