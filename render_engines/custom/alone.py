"""The first LONG video (16:9, Spanish): '¿Qué pasaría si todo el mundo desapareciera menos tú?' (Dec 16; the owner
chose it and asked for it "desde cero", epic, and better than the Shorts). One city street that we visit again and
again while it ages — the first morning, the first night without power, a month, a year, ten, a hundred and a thousand
years — plus the places around the world the script visits (the funfair, the beach, a power plant, the subway, a
farm, the space station, the port, a bridge, the Eiffel Tower, the pyramids, the Moon and the Voyager probe).

params: stage (one of STAGES) and, by stage:
  street: era 0..6 (0 first day, 1 first night, 2 a month, 3 a year, 4 ten years, 5 a hundred, 6 a thousand),
          view (window, low, crane, lights, signs, you, antenna, crack, car, far, busy), pets, deer, sprout
  earth: lights 0..1, green; plant: on 0/1, view; stars: reveal; subway: water; kitchen: cans; iss: sats;
  fair: era; pyramids: view; voyager: disc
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

STAGES = (
    "wake", "street", "earth", "fair", "beach", "plant", "blackout", "room_dark", "stars", "subway", "pets", "farm",
    "kitchen", "iss", "mountains", "port", "houses", "bridge", "eiffel", "pyramids", "moon", "voyager",
)  # fmt: skip
SEED = 1977
CROSS_X = 40.0
GREEN = ("#4f9a3c", "#5fae46", "#3f8a35", "#6bbf4f")
RUST = ("#7a4a2e", "#8a5634", "#6b3f27")


def _rng(salt: int = 0) -> random.Random:
    return random.Random(SEED + salt)


def _light(scene, energy: float, rot=(50, 0, 30), colour=(1.0, 0.96, 0.9)):
    sun = bpy.data.objects.new("al_sun", bpy.data.lights.new("al_sun", "SUN"))
    sun.data.energy, sun.data.color = energy, colour
    sun.rotation_euler = tuple(math.radians(a) for a in rot)
    scene.collection.objects.link(sun)
    return sun


def _point(name: str, at, energy: float, colour=(1.0, 0.85, 0.6), radius: float = 0.3):
    lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    lamp.data.energy, lamp.data.color, lamp.data.shadow_soft_size = energy, colour, radius
    lamp.location = tuple(at)
    bpy.context.scene.collection.objects.link(lamp)
    return lamp


def _stars(n: int = 400, radius: float = 900.0, salt: int = 0, size: float = 1.4, milky: bool = False) -> None:
    rng = _rng(salt)
    pts = []
    for _ in range(n):
        th, z = rng.uniform(0, 2 * math.pi), rng.uniform(0.05, 1.0)
        r = math.sqrt(1 - z * z)
        s = size * rng.uniform(0.5, 1.4)
        pts.append((radius * r * math.cos(th), radius * r * math.sin(th), radius * z, s, s, s))
    if milky:  # a band of thousands of faint stars across the sky
        for _ in range(int(n * 2.5)):
            a = rng.uniform(0, math.pi)
            off = rng.gauss(0, 0.09)
            d = Vector((math.cos(a), off, math.sin(a) * 0.9 + 0.12)).normalized() * radius
            d = Vector((d.x, d.y + d.z * 0.35, d.z))
            s = size * rng.uniform(0.3, 0.8)
            pts.append((d.x, d.y, abs(d.z) + 20, s, s, s))
    W.spheres("al_stars", P.mat("al_star", "#ffffff", 0.5, emit=6.0), pts, 0)
    if milky:
        glow = []
        for _ in range(60):
            a = rng.uniform(0.05, math.pi - 0.05)
            d = Vector((math.cos(a), rng.gauss(0, 0.05), math.sin(a) * 0.9 + 0.12)).normalized() * (radius + 40)
            s = rng.uniform(30, 60)
            glow.append((d.x, d.y + d.z * 0.35, abs(d.z) + 20, s, s * 0.6, s * 0.6))
        W.spheres("al_milky", P.mat("al_milky", "#9fb3ff", 1.0, emit=0.35), glow, 1)


def _night_sky(scene, moon: float = 0.4) -> None:
    W.sky(scene, "#1b2448", "#05081a", sun=moon, sun_dir=(55, 140))
    for ob in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
        ob.data.color = (0.6, 0.7, 1.0)


# ------------------------------------------------------------------ the street, through the ages


def _street(scene, era: int, f0: int, f1: int, fps: int, opts: dict) -> dict:
    rng = _rng(era * 0)  # same layout in every era: only time changes it
    if era == 1:
        _night_sky(scene)
    elif era == 2:
        W.sky(scene, "#aeb8c2", "#7d8a99", sun=1.8, sun_dir=(60, 20))
    elif era >= 4:
        W.sky(scene, "#cfe9f7", "#5aa3dc", sun=3.8, sun_dir=(48, -35))
    else:
        dawn = opts.get("dawn")
        W.sky(
            scene,
            "#ffd2a1" if dawn else "#d4ecfa",
            "#6fa9e0" if dawn else "#4f97d6",
            sun=3.4,
            sun_dir=(62 if dawn else 48, -60),
        )
    overgrown = max(0, era - 2)  # 0 .. 4
    # ground, road, sidewalks, markings
    grass_mat = P.mat("al_grass", "#6aa84f", 1.0)
    road = P.mat("al_road", "#4c4f54" if era < 4 else "#5c5f55", 0.9)
    walk = P.mat("al_walk", "#c9c3b8" if era < 4 else "#a9aa98", 0.9)
    line = P.mat("al_line", "#f2f2f2" if era < 3 else "#c8c6b8", 0.9)
    P._mesh_object("al_ground", [(grass_mat, [((0, 0, -0.12), (3000, 3000, 0.1))])])
    if era < 6:
        P._mesh_object(
            "al_road", [(road, [((0, 0, -0.03), (1400, 12, 0.03))]), (road, [((CROSS_X, 0, -0.035), (12, 1400, 0.03))])]
        )
        side = [
            ((x, s * 8.5, 0), (w, 5, 0.18))
            for s in (1, -1)
            for x, w in (
                ((-700 + CROSS_X - 11) / 2, CROSS_X - 11 + 700),
                ((CROSS_X + 11 + 700) / 2, 700 - CROSS_X - 11),
            )
        ]
        P._mesh_object("al_side", [(walk, side)])
        if era < 5:
            dashes = [((x, 0, 0.0), (2.6, 0.18, 0.02)) for x in range(-300, 300, 7) if abs(x - CROSS_X) > 10]
            zebra = [((CROSS_X - 9, y, 0.0), (2.2, 0.8, 0.02)) for y in range(-5, 6, 2)]
            P._mesh_object("al_lines", [(line, dashes + zebra)])
    # buildings: a detailed street front and a grid city behind it
    blocks, far = [], []
    for x in range(-300, 320, 20):
        for s in (1, -1):
            if abs(x - CROSS_X) < 18:
                continue
            blocks.append((x, s * 18.5, 16, 13, rng.uniform(12, 38)))
    for gx in range(-720, 760, 46):
        for gy in list(range(52, 520, 46)) + list(range(-52, -520, -46)):
            if abs(gx - CROSS_X) < 30:
                continue
            centre = math.exp(-((gx / 420) ** 2 + (gy / 300) ** 2))
            far.append(
                (gx, gy, rng.uniform(24, 34), rng.uniform(24, 34), rng.uniform(10, 24) + 70 * centre * rng.random())
            )
    lit = 0.0 if era >= 1 else (0.25 if opts.get("dawn") else 0.1)
    if era <= 4:
        P.city("al_front", blocks, seed=SEED, lit=lit)
        P.city("al_grid", far, seed=SEED + 1, windows=False)
    elif era == 5:  # a hundred years: many fall, the rest lose their tops
        keep = [
            (x, y, w, d, h * (0.55 if rng.random() < 0.4 else 1.0)) for x, y, w, d, h in blocks if rng.random() < 0.75
        ]
        P.city("al_front", keep, seed=SEED, lit=0.0)
        P.city("al_grid", [b for b in far if rng.random() < 0.55], seed=SEED + 1, windows=False)
        rubble = [
            (
                (x + rng.uniform(-6, 6), y + rng.uniform(-5, 5), 0),
                (rng.uniform(3, 7), rng.uniform(3, 7), rng.uniform(1, 4)),
            )
            for x, y, *_ in blocks
            if rng.random() < 0.3
        ]
        P._mesh_object("al_rubble", [(P.mat("al_rubble", "#9a958c", 1.0), rubble)])
    else:  # a thousand years: green hills where the buildings were
        hills = [(x, y, 0, 11, 9, h * 0.35) for x, y, w, d, h in blocks[::2]] + [
            (x, y, 0, 26, 26, h * 0.25 + 6) for x, y, w, d, h in far[::3]
        ]
        W.spheres("al_hills", P.mat("al_hill", "#5d9a45", 1.0), hills, 2)
    # vines on the facades, grass, trees: nature takes the street back
    if overgrown >= 2 and era <= 5:
        vines = []
        for x, y, _w, d, h in blocks:
            if rng.random() < 0.35 * overgrown:
                vh = h * rng.uniform(0.3, 0.9)
                vines.append(
                    ((x + rng.uniform(-4, 4), y - math.copysign(d / 2 + 0.1, y), 0), (rng.uniform(4, 10), 0.3, vh))
                )
        P._mesh_object("al_vines", [(P.mat("al_vine", "#3f7d33", 1.0), vines)])
    if overgrown >= 1 and era < 6:
        patches = []
        n = [0, 40, 160, 400, 900][overgrown]
        for _ in range(n):
            px, py = rng.uniform(-200, 250), rng.uniform(-11, 11)
            sx = rng.uniform(1, 3) * (1 + overgrown)
            patches.append(
                ((px, py, 0.02 + rng.random() * 0.02), (sx, sx * rng.uniform(0.3, 0.8), 0.05 + 0.08 * overgrown))
            )
        P._mesh_object("al_weeds", [(P.mat("al_weed", GREEN[overgrown % 4], 1.0), patches)])
    trees, crowns = [], []
    n_trees = [0, 0, 0, 6, 60, 160, 260][era]
    for k in range(-280, 300, 24):  # the street trees that were already there
        for s in (1, -1):
            trees.append(((k + 3, s * 11.5, 0), (0.5, 0.5, 3.2)))
            g = 1 + 0.5 * overgrown
            crowns.append((k + 3, s * 11.5, 3.0 * g + 1, 3.0 * g, 3.0 * g, 2.6 * g))
    for _ in range(n_trees):
        tx, ty = rng.uniform(-150, 220), rng.uniform(-14, 14) if era < 6 else rng.uniform(-200, 200)
        h = rng.uniform(4, 9) * (1 + 0.25 * (era - 3))
        trees.append(((tx, ty, 0), (0.4 + h * 0.04, 0.4 + h * 0.04, h)))
        crowns.append((tx, ty, h + 1, h * 0.45, h * 0.45, h * 0.4))
    P._mesh_object("al_trunks", [(P.mat("al_trunk", "#7a4f2a", 1.0), trees)])
    W.spheres("al_crowns", P.mat("al_leaf", "#3f9b3f" if era != 2 else "#c98b2b", 1.0), crowns, 1)
    # street furniture: lamps, traffic lights, benches
    lamps = []
    for x in range(-260, 300, 30):
        lamps.append(((x, -10.2, 0), (0.25, 0.25, 7)))
        lamps.append(((x, -9.4, 6.8), (1.8, 0.3, 0.25)))
    if era < 6:
        P._mesh_object("al_lamps", [(P.mat("al_pole", "#2f3438", 0.6), lamps)])
    heads = []
    if era < 5:
        poles = [((CROSS_X + sx * 9.5, sy * 9.5, 0), (0.3, 0.3, 5.6)) for sx in (1, -1) for sy in (1, -1)]
        boxes = [((CROSS_X + sx * 9.5, sy * 9.5, 4.6), (0.9, 0.9, 2.4)) for sx in (1, -1) for sy in (1, -1)]
        P._mesh_object("al_tl", [(P.mat("al_tlpole", "#2b2e31" if era < 4 else "#6b4a33", 0.5), poles + boxes)])
        if era == 0:  # the lights keep changing colour, for nobody
            heads = _traffic_lights(f0, f1, fps, opts.get("cycle", 2.2))
    # parked cars (the same ones every era: they rust, sink, disappear)
    cars = []
    cols = ["#d63a2f", "#2f7fd6", "#2ecc71", "#ecf0f1", "#f6c21a", "#34495e", "#8e44ad"]
    if era < 5:
        x = -200
        while x < 260:
            for s in (1, -1):
                if rng.random() < 0.6 and abs(x - CROSS_X) > 16:
                    kind = rng.choices(("sedan", "taxi", "van"), (6, 2, 1))[0]
                    col = RUST[rng.randrange(3)] if era >= 4 else (rng.choice(cols) if kind == "sedan" else None)
                    c = P.car(
                        f"al_car{len(cars)}",
                        (x, s * 4.6, -0.12 if era >= 4 else 0),
                        0.0 if s < 0 else math.pi,
                        kind,
                        col,
                    )
                    if era >= 4:
                        c.rotation_euler = (rng.uniform(-0.04, 0.04), rng.uniform(-0.05, 0.05), c.rotation_euler.z)
                    cars.append(c)
            x += 9
    elif era == 5:
        mounds = [((x, s * 4.6, 0), (4, 1.8, 0.7)) for x in range(-200, 260, 18) for s in (1, -1) if rng.random() < 0.5]
        P._mesh_object("al_rustmounds", [(P.mat("al_rustm", "#6b4a33", 1.0), mounds)])
    if era == 2:  # puddles and fallen leaves
        pud = [
            (rng.uniform(-80, 120), rng.uniform(-5, 5), 0.01, rng.uniform(1.5, 4), rng.uniform(1, 2.5), 0.02)
            for _ in range(40)
        ]
        W.spheres("al_puddles", P.mat("al_puddle", "#3a4a5c", 0.05, metal=0.3), pud, 2)
        leaves = [((rng.uniform(-80, 150), rng.uniform(-11, 11), 0.03), (0.35, 0.25, 0.02)) for _ in range(700)]
        P._mesh_object("al_leaves", [(P.mat("al_leafy", "#d07a2a", 1.0), leaves)])
    if era == 1:  # a dark city: only the moon; a faint glow on the horizon is gone too
        _stars(500, salt=3)
    # the signs and screens of the first day
    signs = []
    if era == 0:
        for k, (x, s) in enumerate(((-40, 1), (-20, -1), (60, 1), (80, -1), (100, 1))):
            colour = ("#ff4f6d", "#2fd3ff", "#ffd23b", "#7cff6b", "#ff8a1f")[k]
            sign = P._mesh_object(
                f"al_sign{k}", [(P.mat(f"al_sign{k}", colour, 0.4, emit=3.5), [((x, s * 12.0, 8), (9, 0.3, 5))])]
            )
            signs.append(sign)
    return {"cars": cars, "signs": signs, "heads": heads}


def _traffic_lights(f0: int, f1: int, fps: int, cycle: float) -> list:
    heads = []
    on = {
        c: P.mat(f"al_tl_{c}", col, 0.3, emit=6.0) for c, col in (("r", "#ff2a2a"), ("y", "#ffc21a"), ("g", "#2aff6a"))
    }
    off = P.mat("al_tl_off", "#222222", 0.3)
    for sx in (1, -1):
        for sy in (1, -1):
            for k, c in enumerate("ryg"):
                for state, m in (("on", on[c]), ("off", off)):
                    o = P._mesh_object(
                        f"al_tlh{sx}{sy}{c}{state}",
                        [(m, [((CROSS_X + sx * 9.5 - sx * 0.47, sy * 9.5, 5.5 - k * 0.7), (0.05, 0.5, 0.5))])],
                    )
                    heads.append((o, c, state))
    seq = "gyr"
    step = max(1, round(cycle * fps))
    for o, c, state in heads:
        f = f0
        k = 0
        while f <= f1 + step:
            lit = seq[k % 3] == c
            show = lit if state == "on" else not lit
            o.hide_render = not show
            o.keyframe_insert("hide_render", frame=f)
            f += step if seq[k % 3] != "y" else max(1, step // 3)
            k += 1
    return heads


def _deer(name: str, at, yaw: float, s: float = 1.0):
    """A deer of soft shapes (nose along +x)."""
    root = P._empty(name, at)
    root.rotation_euler = (0, 0, yaw)
    blob = P.ball_mesh("al_blob", 1.0, 1.0, subdivisions=2)
    fur, light, dark = (
        P.mat("al_deer", "#a8693a", 0.9),
        P.mat("al_deer_l", "#e9d2b0", 0.9),
        P.mat("al_deer_d", "#2b1d12", 0.6),
    )
    for n, m, loc, size in (
        ("body", fur, (0, 0, 1.25), (0.95, 0.42, 0.45)), ("neck", fur, (0.8, 0, 1.75), (0.22, 0.2, 0.5)),
        ("head", fur, (1.0, 0, 2.2), (0.32, 0.2, 0.22)), ("snout", light, (1.3, 0, 2.15), (0.16, 0.12, 0.12)),
        ("tail", light, (-0.95, 0, 1.45), (0.12, 0.1, 0.14)), ("nose", dark, (1.45, 0, 2.17), (0.05, 0.06, 0.05)),
    ):  # fmt: skip
        P.instance(f"{name}_{n}", blob, m, tuple(v * s for v in loc), tuple(v * s for v in size), parent=root)
    for sx in (0.6, -0.6):
        for sy in (0.22, -0.22):
            P.instance(
                f"{name}_leg{sx}{sy}", blob, fur, (sx * s, sy * s, 0.5 * s), (0.08 * s, 0.08 * s, 0.55 * s), parent=root
            )
    for sy in (0.12, -0.12):
        P.instance(
            f"{name}_ear{sy}", blob, fur, (0.9 * s, sy * 2 * s, 2.45 * s), (0.06 * s, 0.14 * s, 0.1 * s), parent=root
        )
        P.instance(
            f"{name}_ant{sy}",
            blob,
            light,
            (0.95 * s, sy * 1.6 * s, 2.75 * s),
            (0.04 * s, 0.04 * s, 0.32 * s),
            parent=root,
        )
    return root


def _dog(name: str, at, yaw: float, colour: str = "#d9a05b", s: float = 0.035):
    from render_engines.custom import bigdog

    root, head, tail, legs = bigdog._dog(name)
    root.location, root.rotation_euler, root.scale = tuple(at), (0, 0, yaw), (s, s, s)
    return root, tail, legs


def _cat(name: str, at, yaw: float):
    root = P._empty(name, at)
    root.rotation_euler = (0, 0, yaw)
    blob = P.ball_mesh("al_blob", 1.0, 1.0, subdivisions=2)
    fur, dark = P.mat("al_cat", "#5b5f66", 0.9), P.mat("al_cat_d", "#1b1b1b", 0.5)
    for n, m, loc, size in (
        ("body", fur, (0, 0, 0.32), (0.38, 0.16, 0.16)), ("head", fur, (0.38, 0, 0.5), (0.15, 0.14, 0.13)),
        ("tail", fur, (-0.45, 0, 0.55), (0.05, 0.05, 0.28)),
    ):  # fmt: skip
        P.instance(f"{name}_{n}", blob, m, loc, size, parent=root)
    for sy in (0.07, -0.07):
        P.instance(f"{name}_ear{sy}", blob, fur, (0.4, sy, 0.64), (0.04, 0.04, 0.06), parent=root)
        P.instance(
            f"{name}_eye{sy}",
            blob,
            P.mat("al_cat_eye", "#d7ff4a", 0.3, emit=0.6),
            (0.5, sy, 0.53),
            (0.02, 0.03, 0.03),
            parent=root,
        )
    for sx in (0.22, -0.22):
        for sy in (0.08, -0.08):
            P.instance(f"{name}_leg{sx}{sy}", blob, fur, (sx, sy, 0.12), (0.04, 0.04, 0.14), parent=root)
    P.instance(f"{name}_nose", blob, dark, (0.52, 0, 0.48), (0.015, 0.02, 0.015), parent=root)
    return root


def _walk_on(root, f0: int, f1: int, a, b, bob: float = 0.08, period: int = 8) -> None:
    a, b = Vector(a), Vector(b)
    n = max(2, (f1 - f0) // period)
    for k in range(n + 1):
        f = f0 + round((f1 - f0) * k / n)
        p = a.lerp(b, k / n)
        p.z += bob * (k % 2)
        key(root, "location", f, tuple(p))


VIEWS = {  # camera from -> to, at the start and the end of the shot, and the lens
    "window": (((-20, -11.6, 15), (60, 2, 2)), ((-18, -11.4, 14.5), (62, 1, 2)), 22),
    "low": (((-30, -2.5, 1.0), (60, 1, 4.5)), ((-24, -2.2, 1.1), (66, 1, 4.5)), 20),
    "crane": (((-70, -38, 26), (30, 0, 2)), ((-58, -34, 42), (34, 0, 0)), 24),
    "lights": (
        ((CROSS_X - 21, -7.5, 2.6), (CROSS_X - 9.5, -9.5, 5)),
        ((CROSS_X - 19, -7.6, 2.8), (CROSS_X - 9.5, -9.5, 5)),
        30,
    ),
    "signs": (((-70, -4, 3), (60, 8, 8)), ((-50, -4, 3.4), (80, 8, 8)), 24),
    "you": (((-9, -3.5, 2.2), (40, 1, 3)), ((-7, -3.0, 2.0), (40, 1, 3)), 24),
    "antenna": (((-32, -2, 47), (-15, -18, 44)), ((-30, -3, 46), (-15, -18, 44)), 26),
    "crack": (((2, -12, 1.6), (8, -7.5, 0)), ((3, -11.2, 1.2), (8, -7.5, 0)), 32),
    "car": (((-10, -11, 2.4), (-2, -4.6, 0.8)), ((-8.5, -10.5, 2.2), (-2, -4.6, 0.8)), 26),
    "far": (((-260, -230, 90), (40, 0, 10)), ((-235, -215, 80), (40, 0, 10)), 26),
    "busy": (((-30, -6, 1.7), (40, 2, 3)), ((-26, -5.6, 1.7), (44, 2, 3)), 22),
}


def _street_stage(scene, ctx, params: dict) -> None:
    f0, f1, fps = ctx.frame_start, ctx.frame_end, ctx.fps
    era = int(params.get("era", 0))
    view = params.get("view", "low")
    view = view if view in VIEWS else "low"
    pts = _street(scene, era, f0, f1, fps, {"dawn": view == "window" and era == 0})
    (a0, t0), (a1, t1), lens = VIEWS[view]
    rng = _rng(5)
    if view in ("you", "busy") or (view == "window" and era == 0):
        you = _hero((0.0, 0.0, 0.0) if view != "window" else (12.0, -2.0, 0.0), math.radians(90 - 90), f0)
        you.set_yaw(f0, -math.pi / 2 + 0.2, turn_frames=0)
        if view == "you":
            you.look_at(f0 + 8, (40, 8, 12), 24)
    if view == "busy":  # the end: the street full of people and traffic again
        for k in range(14):
            side = 1 if k % 2 else -1
            x0 = rng.uniform(-14, 30)
            p = _hero((x0, side * 8.5, 0.0), 0.0, f0)
            p.walk(f0, f1, (x0, side * 8.5, 0), (x0 + 9 * (1 if k % 3 else -1), side * 8.5, 0), fps)
        cols = ["#d63a2f", "#2f7fd6", "#f6c21a", "#ecf0f1"]
        for k in range(6):
            lane = -2.6 if k % 2 else 2.6
            c = P.car(
                f"al_drive{k}",
                (-60 + 22 * k, lane, 0),
                0.0 if lane < 0 else math.pi,
                "taxi" if k == 2 else "sedan",
                cols[k % 4],
            )
            P.drive(c, f0, f1, 40)
    if params.get("pets"):
        d, tail, legs = _dog("al_dog", (-6, -6, 0), 0.0)
        _walk_on(d, f0, f1, (-14, -7, 0), (6, -6, 0), bob=0.05)
        c = _cat("al_cat", (8, 7.5, 0.18), math.pi)
        _walk_on(c, f0, f1, (14, 7.5, 0.18), (4, 7.5, 0.18), bob=0.03)
    if params.get("deer"):
        for k in range(3):
            dr = _deer(f"al_deer{k}", (8 + k * 4, -2 + k * 1.8, 0), math.pi * 0.95, s=1.0 - 0.15 * (k == 2))
            _walk_on(dr, f0, f1, (14 + k * 4, -2 + k * 1.8, 0), (4 + k * 4, -1.5 + k * 1.8, 0), bob=0.04, period=10)
    if view == "crack":  # a close look at a crack in the asphalt; in spring, little plants push through
        crack = [((8 + i * 0.25, -7.5 + math.sin(i * 1.3) * 0.25, 0.005), (0.35, 0.05, 0.02)) for i in range(-12, 12)]
        P._mesh_object("al_crack", [(P.mat("al_crackm", "#1a1a1a", 1.0), crack)])
        if params.get("sprout"):
            blob = P.ball_mesh("al_leafblob", 1.0, 1.0, subdivisions=1)
            for i in range(-8, 9, 3):
                sp = P._empty(f"al_sprout{i}", (8 + i * 0.25, -7.5 + math.sin(i * 1.3) * 0.25, 0))
                P.instance(
                    f"al_stem{i}", blob, P.mat("al_stem", "#4caf50", 0.8), (0, 0, 0.12), (0.015, 0.015, 0.12), parent=sp
                )
                for s in (1, -1):
                    P.instance(
                        f"al_sl{i}{s}",
                        blob,
                        P.mat("al_sleaf", "#6ccf55", 0.8),
                        (s * 0.06, 0, 0.24),
                        (0.07, 0.03, 0.02),
                        parent=sp,
                    )
                key(sp, "scale", f0, (0.01, 0.01, 0.01))
                key(sp, "scale", f0 + round((f1 - f0) * (0.3 + 0.05 * i / 3)), (0.01, 0.01, 0.01))
                key(sp, "scale", f1 - 6, (1.4, 1.4, 1.4))
    _camera(scene, a0, t0, lens, f0, f1, 0.0)
    cam = scene.camera
    key(cam, "location", f0, a0)
    key(cam, "location", f1, a1)
    aim = bpy.data.objects.get("rp_aim")
    key(aim, "location", f0, t0)
    key(aim, "location", f1, t1)
    if view == "antenna":
        _antenna(era)
    del pts


def _antenna(era: int) -> None:
    mast = P.mat("al_mast", "#c8ccd1", 0.5)
    x, y, z = -15.0, -18.0, 38.0
    parts = [((x, y, z), (0.5, 0.5, 9))] + [
        ((x + math.cos(a) * 0.7, y + math.sin(a) * 0.7, z + 7.5), (0.25, 0.8, 1.6)) for a in (0, 2.1, 4.2)
    ]
    P._mesh_object("al_antenna", [(mast, parts)])
    P._mesh_object("al_roof", [(P.mat("al_roofm", "#8f9399", 0.9), [((x, y, 0), (20, 16, z))])])
    led = P._mesh_object(
        "al_led",
        [(P.mat("al_led", "#ff2a2a", 0.3, emit=8.0 if era == 0 else 0.0), [((x, y, z + 9.1), (0.3, 0.3, 0.3))])],
    )
    del led


# ------------------------------------------------------------------ rooms


def _room(scene, f0: int, f1: int, night: bool) -> dict:
    bed = P.bedroom("al_room", (0.0, 0.0, 0.0), seed=3)
    if night:
        W.sky(scene, "#141a33", "#060915", sun=0.25, sun_dir=(60, 150))
        for ob in bpy.data.objects:
            if ob.type == "LIGHT" and ob.name.startswith("al_room_light"):
                ob.data.energy = 6.0
        m = bpy.data.materials.get("al_room_sky")
        if m:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Base Color"].default_value = (0.02, 0.03, 0.08, 1)
                    n.inputs["Emission Strength"].default_value = 0.4
        bulb = bpy.data.materials.get("al_room_bulb")
        if bulb:
            for n in bulb.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Emission Strength"].default_value = 0.0
    else:
        W.sky(scene, "#ffd2a1", "#8fbfe8", sun=2.6, sun_dir=(70, 60))
    return bed


def _wake(scene, ctx) -> None:
    f0, f1 = ctx.frame_start, ctx.frame_end
    room = _room(scene, f0, f1, night=False)
    b = room["bed"]
    you = _hero((b.x + 0.2, b.y - 0.55, b.z - 0.45), 0.0, f0)
    you.set_yaw(f0, -math.pi / 2 + 0.3, turn_frames=0)
    you.sit(f0)
    you.look_at(f0 + 10, (1.3, 3.0, 1.6), 20)
    _point("al_morning", (1.3, 1.8, 1.8), 120, (1.0, 0.85, 0.65), 1.0)
    _camera(scene, (2.6, -3.2, 1.7), (b.x, b.y + 0.3, b.z + 0.6), 22, f0, f1, 0.08)


def _room_dark(scene, ctx) -> None:
    f0, f1 = ctx.frame_start, ctx.frame_end
    _room(scene, f0, f1, night=True)
    you = _hero((1.6, -0.6, 0.0), 0.0, f0)
    you.set_yaw(f0, math.pi * 0.15, turn_frames=0)
    you.reach(f0 + 8, f0 + 24, "R")
    _point("al_moonlight", (1.3, 2.4, 1.6), 40, (0.55, 0.65, 1.0), 1.0)
    _camera(scene, (-1.8, -2.4, 1.6), (1.4, 1.2, 1.2), 20, f0, f1, 0.05)


# ------------------------------------------------------------------ the planet, the sky


def _earth_stage(scene, ctx, params: dict) -> None:
    from render_engines.custom import frisbee

    f0, f1 = ctx.frame_start, ctx.frame_end
    root = frisbee._earth(f0, f1, spin=0.35)
    lights = float(params.get("lights", 0.0))
    green = bool(params.get("green"))
    for ob in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
        ob.rotation_euler = (math.radians(80), 0, math.radians(100))  # half the planet in the night
    if green:
        m = bpy.data.materials.get("earth_land")
        if m:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Base Color"].default_value = (0.05, 0.4, 0.06, 1)
    land_rng, rng = random.Random(16), _rng(9)
    city = []
    for _ in range(48):
        th, ph = land_rng.uniform(0, 2 * math.pi), land_rng.uniform(-1.1, 1.1)
        r = land_rng.uniform(2.6, 4.4)
        centre = Vector((math.cos(ph) * math.cos(th), math.cos(ph) * math.sin(th), math.sin(ph))) * (10.25 - r)
        if abs(math.sin(ph)) > 0.8:
            continue  # no cities near the poles
        for _ in range(9):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            p = centre + d * r
            if p.length < 10.05:
                continue
            p = p.normalized() * (p.length + 0.05)
            s = rng.uniform(0.05, 0.12)
            city.append((p.x, p.y, p.z, s, s, s))
    glow = P.mat("al_citylight", "#ffc35a", 0.4, emit=12.0)
    dots = W.spheres("al_citylights", glow, city, 0)
    dots.parent = root
    out = glow.node_tree.nodes.get("Principled BSDF")
    if out is not None:
        strength = out.inputs["Emission Strength"]
        if lights >= 0.99:  # the last moment with every light on... then they go out
            strength.default_value = 12.0
            strength.keyframe_insert("default_value", frame=f0)
            strength.keyframe_insert("default_value", frame=f0 + round((f1 - f0) * 0.75))
        else:
            strength.default_value = 12.0 * lights
            strength.keyframe_insert("default_value", frame=f0)
            strength.default_value = 0.0
            strength.keyframe_insert("default_value", frame=f0 + round((f1 - f0) * 0.5))
    _camera(scene, (-6, -30, 6), (0, 0, 0), 40, f0, f1, 0.08)


def _stars_stage(scene, ctx, params: dict) -> None:
    f0, f1, fps = ctx.frame_start, ctx.frame_end, ctx.fps
    _street(scene, 1, f0, f1, fps, {})
    _stars(900, salt=11, size=1.8, milky=bool(params.get("reveal")))
    you = _hero((0.0, 0.0, 0.0), 0.0, f0)
    you.set_yaw(f0, math.pi / 2, turn_frames=0)
    you.look_at(f0 + 6, (0, 60, 120), 30)
    if params.get("reveal"):  # look straight up: the Milky Way over the dark roofs
        _camera(scene, (-2, -9, 1.4), (6, 40, 60), 16, f0, f1, 0.0)
        key(scene.camera, "location", f1, (-2, -8, 1.2))
    else:
        _camera(scene, (-6, -9, 1.8), (2, 2, 3.2), 22, f0, f1, 0.06)


def _blackout(scene, ctx) -> None:
    """Dusk over the city: the windows go out block by block until it is dark."""
    f0, f1, fps = ctx.frame_start, ctx.frame_end, ctx.fps
    rng = _rng(21)
    W.sky(scene, "#f0a36b", "#28356b", sun=0.8, sun_dir=(84, -40))
    P._mesh_object("al_ground", [(P.mat("al_grass", "#3f5a35", 1.0), [((0, 0, -0.12), (3000, 3000, 0.1))])])
    far = []
    for gx in range(-400, 420, 30):
        for gy in range(40, 520, 30):
            far.append(
                (
                    gx,
                    gy,
                    rng.uniform(16, 24),
                    rng.uniform(16, 24),
                    rng.uniform(10, 30) + 80 * math.exp(-((gx / 200) ** 2 + ((gy - 200) / 160) ** 2)) * rng.random(),
                )
            )
    P.city("al_skyline", far, seed=SEED + 7, windows=False)
    # windows as emissive dots on the faces toward the camera, in 6 groups that switch off one after another
    groups = [[] for _ in range(6)]
    for x, y, w, d, h in far:
        g = min(5, int(rng.random() * 6))
        for z in range(5, int(h), 4):
            for c in range(-int(w / 2) + 2, int(w / 2) - 1, 3):
                if rng.random() < 0.6:
                    groups[g].append(((x + c, y - d / 2 - 0.15, z), (1.2, 0.1, 1.5)))
    for k, boxes in enumerate(groups):
        m = P.mat(f"al_win{k}", "#ffd98a", 0.4, emit=3.0)
        P._mesh_object(f"al_wins{k}", [(m, boxes)])
        node = m.node_tree.nodes.get("Principled BSDF")
        if node is not None:
            s = node.inputs["Emission Strength"]
            off = f0 + round((f1 - f0) * (0.15 + 0.12 * k))
            s.default_value = 3.0
            s.keyframe_insert("default_value", frame=off - 2)
            s.default_value = 0.0
            s.keyframe_insert("default_value", frame=off)
    _camera(scene, (0, -120, 30), (0, 200, 30), 28, f0, f1, 0.03)
    del fps


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "street")
    stage = stage if stage in STAGES else "street"
    if stage == "street":
        return _street_stage(scene, ctx, params)
    if stage == "wake":
        return _wake(scene, ctx)
    if stage == "room_dark":
        return _room_dark(scene, ctx)
    if stage == "earth":
        return _earth_stage(scene, ctx, params)
    if stage == "stars":
        return _stars_stage(scene, ctx, params)
    if stage == "blackout":
        return _blackout(scene, ctx)
    return _street_stage(scene, ctx, {"era": 0, "view": "far"})  # the stages not built yet
