"""'What if you had a GIANT slingshot?' (Dec 5, for Dec 6; the owner: "no quiero que se repitan los vídeos": an idea
that has never been on either channel). ONE slingshot, ONE flight to school, each part caused by the last:

  a giant slingshot on your hill -> you climb into the pouch and pull it back -> you aim at the school, far away ->
  launch -> over the park, people look up -> over the road and the cars -> you skip across the river like a stone ->
  you crash-land in the school sandpit, right on time... and tomorrow, a bigger one?

params: stage (one of STAGES). The hill, the park, the road, the river, the town and the school are the zipline
video's (zipline.py), with a new story and new shots; built from render_engines/custom/parts.py.
"""

from __future__ import annotations

import math

from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key
from render_engines.custom import parts as P
from render_engines.custom import zipline as Z
from render_engines.custom.ramp import _camera, _hero
from render_engines.custom.wheels import ground_z

SEED = 612
STAGES = ("hook", "build", "pull", "aim", "launch", "park", "road", "river", "school", "again")
SX = 16.0  # the slingshot stands here, beside your house
ARM = 12.0  # height of its two prongs
REST = Vector((SX, 0.0, ground_z(SX) + ARM - 1.0))  # the pouch at rest, between the prongs
PULLED = Vector((SX - 9.0, 0.0, ground_z(SX - 9.0) + 2.4))
LAND = Vector((Z.SCHOOL_X - 30.0, 0.0, 0.0))  # the sandpit in front of the school
SKIPS = (Z.RIVER[0] + 6, Z.RIVER[0] + 26, Z.RIVER[0] + 44, Z.RIVER[1] + 4)
APEX = 45.0  # the first, long arc: from the slingshot to the river


def _flight(u: float, part: str = "a") -> tuple[Vector, float]:
    """A point on the flight and the climb angle there. Part "a" runs from the slingshot to the river, "b" from the
    far bank to the sandpit."""
    if part == "a":
        a, b, apex = REST, Vector((SKIPS[0], 0.0, 0.4)), APEX
    else:
        a, b, apex = Vector((SKIPS[-1], 0.0, 0.4)), LAND + Vector((0, 0, 0.6)), 22.0
    p = a.lerp(b, u)
    p.z += 4 * apex * u * (1 - u)
    dz = (b.z - a.z) + 4 * apex * (1 - 2 * u)
    return p, math.atan2(dz, (b - a).x)


def _splash(name: str, at, frame: int) -> None:
    """A small splash where you touch the water: a ring of drops thrown up and out."""
    water = P._soft(f"{name}_w", "#e3f2fc")
    for i in range(10):
        a = i / 10 * 2 * math.pi
        p = P._sphere(f"{name}{i}", 0.3, water, (at[0], at[1], 0.2))
        p.visible_shadow = False
        P._appear(p, frame)
        key(p, "location", frame, (at[0] + math.cos(a) * 0.6, at[1] + math.sin(a) * 0.6, 0.2))
        key(p, "location", frame + 10, (at[0] + math.cos(a) * 2.5, at[1] + math.sin(a) * 2.5, 2.0))
        key(p, "scale", frame + 10, (1.6, 1.6, 1.6))
        key(p, "scale", frame + 22, (0.001, 0.001, 0.001))


def _flyer():
    """You, flying like a superhero: head first along +x, arms out in front."""
    root = P._empty("flyer")
    you = build_character("you", {"body": "#f07c22", "accent": "#1f2a44", "hair": "#2b1a10"}, (0, 0, 0), hat=False)
    you.root.parent = root
    you.root.location = (-0.9, 0, 0)
    you.root.rotation_euler = (0, math.pi / 2, 0)
    for side in ("L", "R"):
        you.arms[side].rotation_euler = (math.radians(170), 0, 0)
    return root, you


def _fly(root, f0: int, f1: int, u0: float, u1: float, part: str = "a") -> None:
    for i in range(13):
        t = i / 12
        p, climb = _flight(u0 + (u1 - u0) * t, part)
        f = f0 + round((f1 - f0) * t)
        key(root, "location", f, tuple(p))
        key(root, "rotation_euler", f, (0.15 * math.sin(i * 0.8), -climb, 0))


def _slingshot(pouch_keys: list | None = None):
    """The giant wooden slingshot: a trunk, two prongs, two thick rubber bands to a leather pouch. `pouch_keys` is a
    list of (frame, position) for the pouch; the bands follow it. Returns the pouch."""
    wood, rubber = P.mat("ss_wood", "#8a5a32", rough=0.8), P.mat("ss_band", "#d63a2f", rough=0.6)
    z0 = ground_z(SX)
    tips = [Vector((SX, s * 4.5, z0 + ARM)) for s in (1, -1)]
    P._mesh_object(
        "ss_frame",
        [(wood, [((SX, 0, z0 - 0.5), (1.6, 1.6, 6.5)), ((SX, 0, z0 + 5.4), (1.4, 10.4, 1.4))]
          + [((SX, t.y, z0 + 5.4), (1.3, 1.3, ARM - 5.4)) for t in tips])],
    )  # fmt: skip
    pouch = P._mesh_object("ss_pouch", [(P.mat("ss_leather", "#5a3a22", rough=0.7), [((0, 0, -0.4), (1.2, 2.6, 0.8))])])
    keys = pouch_keys or [(1, REST)]
    bands = [P._mesh_object(f"ss_band{i}", [(rubber, [((0, 0.5, -0.2), (0.4, 1.0, 0.4))])]) for i in range(2)]
    for f, at in keys:
        key(pouch, "location", f, tuple(at))
        for t, band in zip(tips, bands, strict=True):  # each band: from its prong to the pouch
            d = Vector(at) - t
            key(band, "location", f, tuple(t))
            key(band, "rotation_euler", f, tuple(d.to_track_quat("Y", "Z").to_euler()))
            key(band, "scale", f, (1, max(0.1, d.length), 1))
    return pouch


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "launch")
    stage = stage if stage in STAGES else "launch"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = scene.render.fps or 24

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    Z._sky(scene)
    if stage == "river":  # deeper water, so the river does not melt into the sky
        P.mat("river", "#1a4f78", rough=0.12)
    Z._town(__import__("random").Random(Z.SEED))
    Z._hill()
    Z._house()
    Z._school()
    zg = ground_z(SX)

    if stage == "build":  # a giant slingshot on your hill
        # The pouch still bounces from a test shot (a dying twang), and the camera pushes in: never a still shot.
        twang = [(f0, REST + Vector((-2.5, 0, -3.0)))]
        twang += [(at(0.08 * k), REST + Vector((0, 0, 2.2 * (-0.6) ** k))) for k in range(1, 8)] + [(f1, REST)]
        _slingshot(twang)
        you = _hero((SX - 6, -8, ground_z(SX - 6) + 0.05), math.pi * 0.25, f0)
        you.look_at(f0, (SX, 0, zg + 10))
        you.raise_arm(at(0.45), at(0.55), "R", hold=50)
        _camera(scene, (SX - 22, -26, zg + 3), (SX, 0, zg + 7), 22, f0, f1, 0.3)
    elif stage == "pull":  # you climb into the pouch and pull it back
        keys = [(f0, REST), (at(0.2), REST)] + [(at(0.2 + 0.7 * k / 6), REST.lerp(PULLED, k / 6)) for k in range(1, 7)]
        pouch = _slingshot(keys)
        you = _hero((0, 0, 0), -math.pi / 2, f0)
        you.root.parent = pouch
        you.root.location = (-0.6, 0, -0.3)
        for side in ("L", "R"):
            you.arms[side].rotation_euler = (math.radians(120), 0, 0)
        cam = _camera(scene, (SX + 4, -15, zg + 2.5), (SX - 6, 0, zg + 4), 20, f0, f1, 0.04)
        P.shake(cam, at(0.85), fps, strength=0.03, seconds=0.4)
    elif stage == "aim":  # you aim at the school, far, far away
        _slingshot([(f0, PULLED)])
        you = _hero((PULLED.x - 0.6, 0, PULLED.z - 0.3), -math.pi / 2, f0)
        you.look_at(f0, (Z.SCHOOL_X, 0, 10))
        you.raise_arm(at(0.35), at(0.45), "R", hold=60)
        cam = _camera(scene, (PULLED.x - 5, -1.6, PULLED.z + 2.0), (Z.SCHOOL_X, 0, 10), 24, f0, f1, 0.0)
        # Dec 6: a still aim shot froze 1.5 s and failed the video QA. The camera now rises behind you.
        key(cam, "location", f1, (PULLED.x - 5.0, -0.9, PULLED.z + 2.5))
    elif stage == "launch":  # launch!
        go = at(0.2)
        _slingshot([(f0, PULLED), (go, PULLED), (go + 3, REST + Vector((1.5, 0, 0.6))), (go + 8, REST)])
        root, you = _flyer()
        key(root, "location", f0, tuple(PULLED + Vector((0, 0, 0.5))))
        key(root, "location", go, tuple(PULLED + Vector((0, 0, 0.5))))
        key(root, "rotation_euler", go, (0, -0.4, 0))
        _fly(root, go + 3, f1, 0.0, 0.07)
        cam = _camera(scene, (-6, -3.5, 1.2), (4, 0, 0.5), 22, f0, f1, follow=root)
        P.shake(cam, go, fps, strength=0.1, seconds=0.5)
    elif stage in ("park", "hook"):  # over the park; people look up
        u0, u1 = (0.18, 0.3) if stage == "park" else (0.45, 0.55)
        root, you = _flyer()
        _fly(root, f0, f1, u0, u1)
        if stage == "park":
            for i, x in enumerate((110, 140, 170, 200)):
                p = _hero((x, -14 + 9 * (i % 3), 0.18), math.pi / 2, f0)
                p.look_at(f0, (x + 20, 0, 120))
                p.raise_arm(at(0.3 + 0.1 * i), at(0.4 + 0.1 * i), "R", hold=40)
            _camera(scene, (-4, -4.5, 2.5), (2, 0, -3), 26, f0, f1, follow=root)
        else:  # right beside you, the whole town far below
            _camera(scene, (-3.5, -3.5, 1.0), (1, 0, -1.5), 26, f0, f1, follow=root)
    elif stage == "road":  # over the road and the cars
        root, you = _flyer()
        _fly(root, f0, f1, 0.72, 0.86)
        cols = ["#d63a2f", "#ecf0f1", "#2ecc71", "#f6c21a"]
        for i, y in enumerate((-60, -30, 30, 60)):
            c = P.car(f"sr{i}", (Z.ROAD_X + (3 if y < 0 else -3), y, 0), math.pi / 2 if y < 0 else -math.pi / 2,
                      "sedan", cols[i])  # fmt: skip
            P.drive(c, f0, f1, 25.0)
        _camera(scene, (-1, -7, 0.5), (1, 0, -1.8), 24, f0, f1, follow=root)
    elif stage == "river":  # you skip across the river like a stone
        root, you = _flyer()
        hits = [at(0.08), at(0.36), at(0.6), at(0.8)]
        _fly(root, f0, hits[0], 0.96, 1.0)
        for k in range(len(SKIPS) - 1):  # three hops, each lower
            a, b = Vector((SKIPS[k], 0, 0.4)), Vector((SKIPS[k + 1], 0, 0.4))
            for i in range(7):
                t = i / 6
                p = a.lerp(b, t)
                p.z += 4 * (6.0 - 1.8 * k) * t * (1 - t)
                key(root, "location", hits[k] + round((hits[k + 1] - hits[k]) * t), tuple(p))
            _splash(f"skip{k}", (SKIPS[k], 0.0), hits[k])
        _fly(root, hits[-1], f1 + 10, 0.0, 0.08, part="b")
        _camera(scene, (Z.RIVER[0] + 36, 16, 1.6), (Z.RIVER[0] + 34, -140, 4), 24, f0, f1, 0.02)
    elif stage == "school":  # a crash-landing in the sandpit, right on time
        root, you = _flyer()
        land = at(0.45)
        _fly(root, f0, land, 0.6, 1.0, part="b")
        key(root, "rotation_euler", land + 6, (0, 0, 0))  # you stand up, a bit dizzy
        key(root, "location", land + 6, tuple(LAND + Vector((0.9, 0, 0.0))))
        sand = P.mat("ss_sand", "#e5d3a1", rough=1.0)
        P._mesh_object("sandpit", [(sand, [((LAND.x, LAND.y, 0), (14, 10, 0.25))])])
        P.landing("ss_land", tuple(LAND), land, fps, size=5.0, seed=SEED, ground="#e5d3a1")
        for k in range(5):  # classmates by the door
            _hero((Z.SCHOOL_X - 4, -9 + 4.5 * k, 0.18), math.pi, f0).look_at(f0, tuple(LAND))
        cam = _camera(scene, (LAND.x - 3, -13, 2.2), (LAND.x + 2, 0, 1.5), 26, f0, f1, 0.04)
        P.shake(cam, land, fps, strength=0.15, seconds=0.5)
    elif stage == "again":  # and tomorrow... a bigger one?
        you = _hero((LAND.x + 2, -1.0, 0.2), -math.pi / 2, f0)
        you.wave(at(0.2), f1, "R")
        P._mesh_object("sandpit", [(P.mat("ss_sand", "#e5d3a1", rough=1.0), [((LAND.x, 0, 0), (14, 10, 0.25))])])
        for k in range(5):
            p = _hero((LAND.x + 10, -10 + 5 * k, 0.18), math.pi / 2, f0)
            p.look_at(f0, (LAND.x + 2, -1, 1.5))
            p.raise_arm(at(0.3 + 0.08 * k), at(0.38 + 0.08 * k), "R", hold=40)
        _camera(scene, (LAND.x - 4, -7, 1.8), (LAND.x + 4, 0, 1.5), 24, f0, f1, 0.06)

    if params.get("outlines") is False:
        scene.render.use_freestyle = False
