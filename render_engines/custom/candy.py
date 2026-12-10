"""'¿Qué pasaría si tu ALGODÓN DE AZÚCAR fuera GIGANTE?' (Dec 10, for Dec 11: a treat everybody knows with a big
visible change; an idea that has never been on either channel). In the new FAIR world (worlds.fair):
  you switch on a cotton candy cart -> the candy starts to GROW -> it is bigger than you -> pink fluff covers the
  carousel -> the roller coaster gets stuck in it -> even the Ferris wheel fills with pink clouds -> the whole sky
  turns pink -> it rains sugar -> you take a bite and it melts away... but the machine is still spinning.
params: stage (one of STAGES).
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera, _hero

STAGES = ("hook", "machine", "grow", "carousel", "coaster", "wheel", "sky", "rain", "bite", "again")
CART = Vector((6.0, 2.0, 0.0))  # the cotton candy cart, in the open square in front of the Ferris wheel
PINK = ("#ff9ccf", "#ffb8dc", "#f7a1e0")


def _fluff(name: str, radius: float, n: int = 40, seed: int = 0, flat: float = 0.8, colour: int = 0):
    """A cotton candy cloud: soft pink balls packed in a ball of `radius`, one object with its origin at the centre
    (so scaling it makes it grow). 'puff' in the name: no outline, no texture."""
    rng = random.Random(seed)
    items = []
    for _ in range(n):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        d = d.normalized() * rng.uniform(0.2, 0.8) if d.length > 1e-3 else d
        r = radius * rng.uniform(0.35, 0.55)
        items.append((d.x * radius, d.y * radius, d.z * radius * flat, r, r, r * 0.9))
    return W.spheres(name, P.mat(f"cc_puff{colour}", PINK[colour % 3], 1.0, emit=0.35), items, 2)


def _grow(ob, f_a: int, f_b: int, s0: float = 0.02, s1: float = 1.0) -> None:
    key(ob, "scale", f_a, (s0, s0, s0))
    key(ob, "scale", f_b, (s1, s1, s1))


def _cart(loc):
    """A cotton candy cart: a white box on wheels, a striped awning, the silver spinning bowl on top."""
    x, y, _ = loc
    stripes = [((x - 1.2 + 0.4 * k + 0.2, y, 3.2), (0.4, 2.0, 0.15)) for k in range(6)]
    P._mesh_object(
        "cc_cart",
        [
            (P.mat("cc_cart", "#fbf6ee", 0.6), [((x, y, 0.35), (2.6, 1.6, 1.05))]),
            (P.mat("cc_red", "#e63946", 0.5), stripes[0::2]),
            (P.mat("cc_white", "#ffffff", 0.5), stripes[1::2]),
            (P.mat("w_post_white", "#ffffff"), [((x + sx * 1.2, y + 0.7, 1.4), (0.1, 0.1, 1.8)) for sx in (-1, 1)]),
        ],
    )
    W.cones(
        "cc_wheels",
        P.mat("tyre", "#222222", 0.8),
        [(x + s * 0.9, y - 0.85, 0.35, 0.35, 0.35, 0.1) for s in (-1, 1)],
        16,
    ).rotation_euler = (0, 0, 0)
    bowl = W.cones("cc_bowl", P.mat("cc_steel", "#d9dee4", 0.25, metal=0.8), [(0, 0, 0, 0.5, 1.0, 0.5)], 24)
    bowl.location = (x, y, 1.4)
    return Vector((x, y, 1.9))


def _stick_candy(name: str, base, f_a: int, f_b: int, r1: float, seed: int = 1):
    """A paper stick standing up at `base` with a candy cloud on top that grows to radius r1 between f_a and f_b."""
    stick = W.cones(f"{name}_stick", P.mat("cc_stick", "#f6efe2", 0.7), [(0, 0, 0, 0.06, 0.04, 1.4)], 8)
    stick.location = base
    fl = _fluff(f"{name}_puff", r1, 46, seed)
    top = Vector(base) + Vector((0, 0, 1.4))
    for f, s in ((f_a, 0.25), (f_b, 1.0)):
        key(fl, "scale", f, (s, s, s))
        key(fl, "location", f, tuple(top + Vector((0, 0, r1 * 0.7 * s))))
    return fl


def _sprinkles(centre, f0: int, f1: int, n: int = 170, seed: int = 4) -> None:
    """Sugar rain: little pink and white sugar crystals falling."""
    rng = random.Random(seed)
    mats = [P.mat("cc_puff_sugar0", "#ffffff", 0.4, emit=0.6), P.mat("cc_puff_sugar1", "#ff8cc6", 0.4, emit=0.5)]
    for i in range(n):
        ob = W.spheres(f"cc_sugar{i}", mats[i % 2], [(0, 0, 0, 0.07, 0.07, 0.16)], 1)
        x, y = centre.x + rng.uniform(-9, 9), centre.y + rng.uniform(-6, 8)
        z0 = rng.uniform(0, 10)
        key(ob, "location", f0, (x, y, z0 + 4))
        key(ob, "location", f1, (x, y, max(0.05, z0 - 6)))


def _sky_clouds(f0: int, f1: int, n: int = 22, seed: int = 7, z=(22, 40)) -> None:
    rng = random.Random(seed)
    for i in range(n):
        c = _fluff(f"cc_skypuff{i}", rng.uniform(6, 11), 20, seed + i, 0.5, i % 3)
        c.location = (rng.uniform(-70, 70), rng.uniform(0, 90), rng.uniform(*z))
        t = f0 + rng.randrange(max(1, (f1 - f0) // 2))
        _grow(c, t, t + 14)


def _train(track, t0: float, t1: float, f_a: int, f_b: int, cars: int = 4) -> None:
    """Our own roller coaster train running along the track from parameter t0 to t1 and stopping dead."""
    mat = P.mat("w_rc_train", "#ffb703", 0.4)
    for k in range(cars):
        car = P._mesh_object(f"cc_car{k}", [(mat, [((0, 0, 0.2), (2.2, 1.8, 1.0))])])
        for j in range(9):
            u = j / 8
            e = 1 - (1 - u) ** 2  # it slows down as it hits the candy
            p = track(t0 + (t1 - t0) * e - 0.1 * k)
            key(car, "location", int(f_a + (f_b - f_a) * u), tuple(p))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "wheel")
    stage = stage if stage in STAGES else "wheel"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    world = W.fair(scene)
    hub = world["landmark"]
    gondolas = [o for o in bpy.data.objects if o.name.startswith("w_fw_gondola")]

    def track(t):
        return Vector((42 + 22 * math.cos(t), 30 + 13 * math.sin(t), 7 + 5 * math.sin(2 * t) + 2 * math.cos(t)))

    if stage == "hook":  # a giant pink cloud swallowing the Ferris wheel
        big = _fluff("cc_wheelpuff", 15, 70, 11, 0.7)
        big.location = hub + Vector((6, -2, -4))
        _grow(big, f0, at(0.85), 0.35, 1.0)
        for k, g in enumerate(gondolas):
            p = _fluff(f"cc_gpuff{k}", 2.2, 12, 20 + k, 0.8, k % 3)
            p.parent = g
            p.location = (0, 0, -2.0)
            _grow(p, at(0.05 * (k % 8)), at(0.05 * (k % 8) + 0.35))
        _sky_clouds(f0, at(0.6), 8, 3)
        _camera(scene, (-16.0, -12.0, 3.0), (2.0, 40.0, 15.0), 22, f0, f1, 0.25)
    elif stage == "machine":  # you switch it on... and the candy starts to GROW
        top = _cart(CART)
        you = _hero((CART.x - 2.6, CART.y - 1.2, 0.0), -math.pi / 2, f0)
        you.raise_arm(f0, at(0.12), "R", hold=10)
        fl = _fluff("cc_bowlpuff", 2.4, 50, 5)
        for f, s in ((at(0.12), 0.08), (at(0.5), 0.5), (f1, 1.15)):
            key(fl, "scale", f, (s, s, s))
            key(fl, "location", f, tuple(top + Vector((0, 0, 2.4 * 0.6 * s))))
        you.look_at(at(0.4), tuple(top + Vector((0, 0, 3))))
        _camera(scene, (CART.x - 7.0, CART.y - 9.0, 2.4), (CART.x - 0.5, CART.y, 2.2), 24, f0, f1, 0.35)
    elif stage == "grow":  # it is bigger than you
        you = _hero((0.0, 0.0, 0.0), math.pi, f0)
        you.raise_arm(f0, at(0.1), "R", hold=80)
        _stick_candy("cc_mine", (0.45, -0.25, 1.9), f0, at(0.9), 3.6)
        you.look_at(at(0.2), (0.5, -0.3, 6.0))
        _camera(scene, (2.5, -11.0, 1.6), (0.2, 0.0, 3.4), 24, f0, f1, 0.25)
    elif stage == "carousel":  # pink fluff covers the carousel
        c = world["carousel"]
        for k in range(10):
            a = k / 10 * 2 * math.pi
            p = _fluff(f"cc_ring{k}", 3.4, 16, 30 + k, 0.8, k % 3)
            p.location = (c.x + 8.5 * math.cos(a), c.y + 8.5 * math.sin(a), 2.5)
            _grow(p, at(0.05 * k), at(0.05 * k + 0.4))
        roof = _fluff("cc_roofpuff", 6, 40, 41, 0.5)
        roof.location = (c.x, c.y, 9.5)
        _grow(roof, at(0.2), at(0.8))
        _camera(scene, (c.x + 6.0, c.y - 24.0, 3.5), (c.x, c.y, 4.0), 24, f0, f1, 0.25)
    elif stage == "coaster":  # the roller coaster gets stuck in the candy
        tr = bpy.data.objects.get("w_rc_train")
        if tr:
            bpy.data.objects.remove(tr, do_unlink=True)
        _train(track, -0.6, 0.95, f0, at(0.55))
        blob = _fluff("cc_trackpuff", 3.4, 40, 51)
        blob.location = track(1.15)
        _grow(blob, f0, at(0.5), 0.6, 1.1)
        _camera(scene, (40.0, 27.0, 3.0), (54.0, 41.0, 11.0), 24, f0, f1, 0.25)
    elif stage == "wheel":  # even the Ferris wheel fills with pink clouds
        for k, g in enumerate(gondolas):
            p = _fluff(f"cc_gpuff{k}", 3.4, 14, 60 + k, 0.8, k % 3)
            p.parent = g
            p.location = (0, 0, -1.8)
            _grow(p, at(0.04 * k), at(0.04 * k + 0.3))
        _camera(scene, (6.0, -6.0, 2.0), (0.0, 40.0, 17.0), 24, f0, f1, 0.25)
    elif stage == "sky":  # the whole sky turns pink
        _sky_clouds(f0, at(0.7), 26, 70, (18, 38))
        _camera(scene, (2.0, -1.0, 1.8), (0.0, 30.0, 13.0), 22, f0, f1, 0.2)
    elif stage == "rain":  # it rains sugar
        you = _hero((0.0, 0.0, 0.0), math.pi, f0)
        you.raise_arm(f0, at(0.2), "L", hold=60)
        you.raise_arm(f0, at(0.2), "R", hold=60)
        _sprinkles(Vector((0, 0, 0)), f0, f1)
        _sky_clouds(f0, f0 + 1, 10, 90, (14, 24))
        _camera(scene, (1.0, -9.0, 2.0), (0.0, 0.0, 2.6), 24, f0, f1, 0.25)
    elif stage == "bite":  # you take a bite... and it melts away
        you = _hero((0.0, 0.0, 0.0), -math.pi / 2, f0)
        fl = _fluff("cc_bitepuff", 1.8, 50, 81)
        fl.location = (1.9, 0.0, 2.3)
        for f, s in (
            (f0, 1.0),
            (at(0.2), 1.0),
            (at(0.3), 0.7),
            (at(0.5), 0.7),
            (at(0.6), 0.4),
            (at(0.8), 0.4),
            (at(0.9), 0.05),
        ):
            key(fl, "scale", f, (s, s, s))
        _camera(scene, (1.0, -8.0, 2.4), (1.4, 0.0, 2.3), 26, f0, f1, 0.25)
    else:  # "again": ...but the machine is still spinning
        top = _cart(CART)
        you = _hero((CART.x - 2.6, CART.y - 1.6, 0.0), -math.pi / 4, f0)
        you.look_at(at(0.3), tuple(top + Vector((0, 0, 1))))
        fl = _fluff("cc_bowlpuff", 2.4, 50, 5)
        for f, s in ((f0, 0.05), (f1, 0.6)):
            key(fl, "scale", f, (s, s, s))
            key(fl, "location", f, tuple(top + Vector((0, 0, 2.4 * 0.6 * s))))
        _camera(scene, (CART.x - 9.0, CART.y - 12.0, 3.5), (CART.x - 1.0, CART.y + 4.0, 5.0), 22, f0, f1, 0.25)
