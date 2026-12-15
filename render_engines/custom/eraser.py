"""'¿Qué pasaría si tu GOMA DE BORRAR borrara cosas DE VERDAD?' (Dec 15, for Dec 16: an everyday school object with a
change you SEE in the first frame, growing to the scale of the sky; an idea never used on either channel). In the new
container PORT (worlds.port):
  a giant eraser rubbing out a crane (hook) -> you rub a bench and it vanishes -> the tugboat -> a giant crane -> the
  whole container ship -> but then... you erase the SEA -> and even the MOON -> the port fills with pink crumbs ->
  but if you use it again... (loop).
params: stage (one of STAGES).
"""

from __future__ import annotations

import random

from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "rub", "tug", "crane", "ship", "sea", "moon", "crumbs", "again")
MOON = Vector((40.0, 320.0, 210.0))


def _eraser(name: str, s: float):
    """A pink eraser `s` long with a blue paper sleeve over one half; its origin is under the middle of its bottom."""
    ob = P._mesh_object(
        name,
        [
            (P.mat("er_pink", "#ff9fc0", 0.9, emit=0.9), [((0.25 * s, 0, 0), (0.5 * s, 0.42 * s, 0.24 * s))]),
            (
                P.mat("er_sleeve", "#3b82f0", 0.7, emit=0.6),
                [((-0.25 * s, 0, -0.005 * s), (0.5 * s, 0.44 * s, 0.25 * s))],
            ),
            (
                P.mat("er_stripe", "#ffffff", 0.7, emit=0.3),
                [((-0.25 * s, 0, 0.245 * s), (0.08 * s, 0.445 * s, 0.01 * s))],
            ),
        ],
    )
    return ob


def _rub(eraser, centre, top: float, f0: int, f1: int, amp: float, start: float = 1.0) -> None:
    """The eraser scrubbing back and forth over `centre`, sinking from `top`*start to the ground as it erases."""
    n = max(4, (f1 - f0) // 5)
    for i in range(n + 1):
        f = f0 + (f1 - f0) * i // n
        z = top * start * (1.0 - i / n)
        dx = amp * (1 if i % 2 else -1)
        key(eraser, "location", f, (centre.x + dx, centre.y + dx * 0.3, z))
        key(eraser, "rotation_euler", f, (0.0, 0.18 * (1 if i % 2 else -1), 0.6))


def _erase(ob, f0: int, f1: int, start: float = 1.0) -> None:
    """Rub `ob` out from the top: it flattens to nothing (its origin must sit on the ground)."""
    sx, sy = ob.scale[0], ob.scale[1]
    key(ob, "scale", f0, (sx, sy, start))
    key(ob, "scale", f1, (sx, sy, 0.0))
    key(ob, "scale", f1 + 1, (0.0, 0.0, 0.0))


def _crumbs(
    name: str, centre, spread: float, top: float, f0: int, f1: int, n: int = 140, seed: int = 1, r: float = 0.4
):
    """Pink rubber crumbs: a shower falling from `top` while a pile grows on the ground."""
    rng = random.Random(seed)
    mat = P.mat("er_crumb", "#ffb3cf", 0.9, emit=1.1)
    fall = [
        (rng.uniform(-spread, spread), rng.uniform(-spread, spread), rng.uniform(0, top), r, r * 0.6, r * 0.5)
        for _ in range(n)
    ]
    shower = W.spheres(f"{name}_fall", mat, fall, 1)
    key(shower, "location", f0, (centre.x, centre.y, 0.2 * top))
    key(shower, "location", f1, (centre.x, centre.y, -0.6 * top))
    pile = [(rng.gauss(0, spread * 0.5), rng.gauss(0, spread * 0.5), 0.0, r * 1.4, r, r * 0.7) for _ in range(n // 2)]
    heap = W.spheres(f"{name}_pile", mat, pile, 1)
    heap.location = (centre.x, centre.y, 0.0)
    key(heap, "scale", f0, (1.0, 1.0, 0.3))
    key(heap, "scale", f1, (1.0, 1.0, 1.0))


def _bench(name: str, loc):
    wood, iron = P.mat("er_bench", "#b5793d", 0.8, emit=0.2), P.mat("er_bench_leg", "#2d3436", 0.6)
    ob = P._mesh_object(
        name,
        [
            (wood, [((0, 0, 0.45), (1.8, 0.5, 0.08)), ((0, 0.24, 0.55), (1.8, 0.06, 0.4))]),
            (iron, [((dx, 0, 0), (0.08, 0.5, 0.45)) for dx in (-0.8, 0.8)]),
        ],
    )
    ob.location = loc
    return ob


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "hook")
    stage = stage if stage in STAGES else "hook"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    pts = W.port(scene)
    cranes, ship, tug = pts["cranes"], pts["ship"], pts["tug"]

    if stage == "hook":  # a giant eraser in the sky rubbing out the blue crane, already half gone, crumbs raining
        c = cranes[1]
        _erase(c, f0, f1 + 60, 0.8)
        e = _eraser("er_giant", 26.0)
        _rub(e, Vector((6.0, 0.0, 0.0)), 42.0, f0, f1 + 60, 7.0, 0.8)
        _crumbs("er_hook", Vector((6.0, 0.0)), 9.0, 26.0, f0, f1, 260, 1, 0.7)
        cranes[0].scale = (0.0, 0.0, 0.0)
        _camera(scene, (-10.5, -34.0, 1.6), (3.0, 0.0, 24.0), 18, f0, f1, 0.3)
    elif stage == "rub":  # you rub the eraser on a bench... and it VANISHES
        b = _bench("er_bench_obj", (-8.0, -20.0, 0.0))
        you = _hero((-9.8, -20.7, 0.0), -1.4, f0)
        you.raise_arm(f0, at(0.1), "R", hold=60)
        you.look_at(f0, (-8.0, -20.0, 0.3))
        _erase(b, at(0.1), at(0.8))
        e = _eraser("er_small", 0.5)
        _rub(e, Vector((-8.0, -20.0, 0.0)), 1.1, at(0.05), at(0.8), 0.5)
        _crumbs("er_rub", Vector((-8.0, -20.0)), 0.7, 1.0, at(0.1), f1, 60, 2, 0.05)
        _camera(scene, (-10.6, -25.0, 1.5), (-8.3, -20.0, 0.6), 24, f0, f1, 0.35)
    elif stage == "tug":  # you erase the tugboat
        _erase(tug, f0, at(0.85))
        e = _eraser("er_tug", 7.0)
        _rub(e, Vector((9.0, -40.0, 0.0)), 6.0, f0, at(0.85), 3.0)
        _crumbs("er_tug", Vector((9.0, -40.0)), 3.0, 5.0, f0, f1, 120, 3, 0.18)
        cranes[0].scale = (0.0, 0.0, 0.0)
        _camera(scene, (-4.0, -60.0, 2.2), (9.0, -40.0, 2.5), 24, f0, f1, 0.3)
    elif stage == "crane":  # you erase a giant crane
        c = cranes[0]
        _erase(c, f0, at(0.9))
        e = _eraser("er_crane", 22.0)
        _rub(e, Vector((6.0, -50.0, 0.0)), 42.0, f0, at(0.9), 8.0)
        _crumbs("er_crane", Vector((6.0, -50.0)), 10.0, 36.0, f0, f1, 220, 4, 0.6)
        _camera(scene, (-10.5, -118.0, 2.0), (3.0, -50.0, 20.0), 20, f0, f1, 0.3)
    elif stage == "ship":  # and the WHOLE container ship
        _erase(ship, f0, at(0.9))
        e = _eraser("er_ship", 48.0)
        _rub(e, Vector((24.0, 10.0, 0.0)), 34.0, f0, at(0.9), 30.0)
        _crumbs("er_ship", Vector((24.0, 10.0)), 30.0, 30.0, f0, f1, 320, 5, 0.8)
        _camera(scene, (70.0, -130.0, 22.0), (24.0, 10.0, 10.0), 20, f0, f1, 0.3)
    elif stage == "sea":  # but then... you erase the SEA: it shrinks back to the quay, boats sit in the mud
        P._mesh_object(
            "er_seabed", [(P.mat("er_mud", "#8a6a45", 0.95, emit=0.15), [((1500, 0, -0.03), (3000, 6000, 0.03))])]
        )
        water = pts["water"]
        key(water, "scale", f0, (0.07, 1.0, 1.0))
        key(water, "scale", f1, (0.0, 1.0, 1.0))
        e = _eraser("er_sea", 70.0)
        n = 8
        for i in range(n + 1):
            f = f0 + (f1 - f0) * i // n
            x = 210.0 * (1 - i / n) + 10.0
            key(e, "location", f, (x, 60.0 * (1 if i % 2 else -1), 1.0))
            key(e, "rotation_euler", f, (0, 0, 1.4))
        tug.rotation_euler = (0.0, 0.35, 0.0)
        _camera(scene, (-30.0, -120.0, 40.0), (60.0, 0.0, 0.0), 20, f0, f1, 0.3)
    elif stage == "moon":  # and even the MOON, in the daytime sky over the cranes
        moon = W.spheres("er_moon", P.mat("er_moon", "#eef0f4", 0.9, emit=1.6), [(0, 0, 0, 70, 70, 70)], 4)
        craters = [
            (rng_x, -68.0, rng_z, r, 1.5, r)
            for rng_x, rng_z, r in ((-20, 15, 12), (18, -20, 9), (25, 22, 7), (-8, -30, 8), (0, 4, 5))
        ]
        cr = W.spheres("er_craters", P.mat("er_crater", "#c3c7cf", 0.9, emit=1.0), craters, 2)
        cr.parent = moon
        moon.location = tuple(MOON)
        key(moon, "scale", f0, (1.0, 1.0, 0.75))
        key(moon, "scale", f1, (1.0, 1.0, 0.1))
        e = _eraser("er_moon_rub", 110.0)
        n = 8
        for i in range(n + 1):
            f = f0 + (f1 - f0) * i // n
            key(e, "location", f, (MOON.x + 40.0 * (1 if i % 2 else -1), MOON.y, MOON.z + 70.0 * (1 - i / n) + 10))
            key(e, "rotation_euler", f, (0, 0.2 * (1 if i % 2 else -1), 0.3))
        _crumbs("er_moon", MOON, 60.0, 120.0, f0, f1, 200, 7, 3.0)
        _camera(scene, (42.0, -40.0, 2.0), tuple(MOON), 26, f0, f1, 0.2)
    elif stage == "crumbs":  # the port fills with pink rubber crumbs
        for c in cranes:
            c.scale = (1.0, 1.0, 0.0)
        ship.scale = (1.0, 1.0, 0.0)
        for k, (x, y) in enumerate(((-30, -60), (-40, 0), (-30, 50), (10, -30), (14, 30))):
            _crumbs(f"er_heap{k}", Vector((x, y)), 18.0, 60.0, f0, f1, 260, 10 + k, 1.6)
        _camera(scene, (-80.0, -130.0, 30.0), (-10.0, 0.0, 4.0), 20, f0, f1, 0.3)
    else:  # "again": an empty quay, you hold up your little eraser... (loops into the hook)
        for c in cranes[:3]:
            c.scale = (1.0, 1.0, 0.0)
        _crumbs("er_end", Vector((-2.0, -10.0)), 6.0, 2.0, f0, f0 + 1, 120, 20, 0.5)
        you = _hero((-6.0, -18.0, 0.0), -0.9, f0)
        you.raise_arm(f0, at(0.2), "R", hold=80)
        e = _eraser("er_tiny", 0.35)
        key(e, "location", f0, (-5.6, -18.25, 1.2))
        key(e, "location", f1, (-5.6, -18.25, 1.75))
        _camera(scene, (-9.5, -24.0, 1.6), (-4.0, -12.0, 5.0), 22, f0, f1, 0.3)
