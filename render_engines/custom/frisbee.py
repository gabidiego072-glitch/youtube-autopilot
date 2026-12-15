"""'What if you threw your FRISBEE too hard?' (Dec 15, for Dec 16: an outdoor toy with a planet-scale trip and a twist
in the middle; an idea never used on either channel). Rule 2c(f): toys and outdoor play, 1 in 3 ideas planet-scale.
  a frisbee circling the whole Earth (hook) -> you throw it way too hard on the desert road and it does not stop ->
  over the red mesas -> over the farm and its windmill -> over the snowy mountains -> all the way around the Earth ->
  but then... it comes BACK -> right into your hand -> so you throw it again... (loop).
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

STAGES = ("hook", "throw", "mesas", "farm", "snow", "planet", "back", "catch", "again")


def _frisbee(name: str, s: float = 1.0):
    """A bright orange flying disc `s` across: a domed top, a thick rim and two white rings; origin at its centre."""
    orange = P.mat("fb_disc", "#ff6a13", 0.4, emit=1.6)
    rim = W.cones(f"{name}_rim", orange, [(0, 0, -0.06 * s, 0.5 * s, 0.5 * s, 0.1 * s)], 32)
    top = W.spheres(f"{name}_top", orange, [(0, 0, 0.03 * s, 0.48 * s, 0.48 * s, 0.07 * s)], 3)
    rings = W.cones(
        f"{name}_rings",
        P.mat("fb_ring", "#ffffff", 0.5, emit=0.8),
        [(0, 0, 0.085 * s, 0.33 * s, 0.33 * s, 0.012 * s), (0, 0, 0.09 * s, 0.2 * s, 0.2 * s, 0.012 * s)],
        32,
    )
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    for ob in (rim, top, rings):
        ob.parent = root
    return root


def _spin(disc, f0: int, f1: int, turns: float, tilt: float = 0.12) -> None:
    key(disc, "rotation_euler", f0, (tilt, 0.0, 0.0))
    key(disc, "rotation_euler", f1, (tilt, 0.0, turns * 2 * math.pi))
    if disc.animation_data and disc.animation_data.action:
        for fc in disc.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def _fly(disc, path, linear: bool = True) -> None:
    """Key the disc along [(frame, (x, y, z)), ...]."""
    for f, p in path:
        key(disc, "location", f, tuple(p))
    if linear and disc.animation_data and disc.animation_data.action:
        for fc in disc.animation_data.action.fcurves:
            if fc.data_path == "location":
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def _earth(f0: int, f1: int, spin: float = 0.8):
    """The Earth from space: blue seas, green land, white caps, stars."""
    W.sky(bpy.context.scene, "#05070f", "#010205", sun=4.5, sun_dir=(60, 40))
    rng = random.Random(16)
    root = bpy.data.objects.new("fb_earth", None)
    bpy.context.scene.collection.objects.link(root)
    sea = W.spheres("fb_earth_sea", P.mat("earth_ocean", "#1f6fd1", 0.4, emit=0.25), [(0, 0, 0, 10, 10, 10)], 4)
    land = []
    for _ in range(48):
        th, ph = rng.uniform(0, 2 * math.pi), rng.uniform(-1.1, 1.1)
        r = rng.uniform(2.6, 4.4)
        p = Vector((math.cos(ph) * math.cos(th), math.cos(ph) * math.sin(th), math.sin(ph))) * (10.25 - r)
        land.append((p.x, p.y, p.z, r, r, r))
    ground = W.spheres("fb_earth_land", P.mat("earth_land", "#5cc65f", 0.9, emit=0.5), land, 3)
    caps = W.spheres(
        "fb_earth_caps",
        P.mat("earth_caps", "#ffffff", 0.9, emit=0.5),
        [(0, 0, 10.15 - 3.0, 3.0, 3.0, 3.0), (0, 0, -(10.15 - 3.0), 3.0, 3.0, 3.0)],
        3,
    )
    for ob in (sea, ground, caps):
        ob.parent = root
    key(root, "rotation_euler", f0, (0.35, 0, 0))
    key(root, "rotation_euler", f1, (0.35, 0, spin))
    stars = [(rng.uniform(-200, 200), 120.0, rng.uniform(-200, 200), 0.25, 0.25, 0.25) for _ in range(200)]
    W.spheres("fb_stars", P.mat("fb_star", "#ffffff", 0.5, emit=3.0), stars, 0)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("fb_no_cloud", None))  # no sky clouds in space
    return root


def _orbit(disc, f0: int, f1: int, radius: float, a0: float, a1: float, tilt: float = 0.3) -> None:
    """The disc flying round the Earth on a tilted circle from angle a0 to a1."""
    n = 16
    path = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        p = Vector((radius * math.cos(a), radius * math.sin(a) * math.cos(tilt), radius * math.sin(a) * math.sin(tilt)))
        path.append((f0 + (f1 - f0) * i // n, p))
    _fly(disc, path)


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "planet")
    stage = stage if stage in STAGES else "planet"
    f0, f1 = ctx.frame_start, ctx.frame_end

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    if stage in ("hook", "planet"):  # a frisbee flying round the whole Earth
        _earth(f0, f1)
        disc = _frisbee("fb_orbit", 2.6 if stage == "hook" else 3.4)
        _spin(disc, f0, f1, 12)
        if stage == "hook":
            _orbit(disc, f0, f1, 12.5, -1.9, -1.1, 0.25)
            _camera(scene, (-7.0, -6.0, 2.5), (6.0, 5.0, -1.5), 24, f0, f1, 0.0, follow=disc)
        else:
            _orbit(disc, f0, f1, 13.5, -2.8, -0.3, 0.3)
            _camera(scene, (0.0, -40.0, 8.0), (0.0, 0.0, -2.0), 32, f0, f1, 0.15)
        return

    if stage in ("throw", "mesas", "back", "catch", "again"):
        pts = W.desert(scene)
        spot = Vector((14.0, -6.0, 0.0))
    elif stage == "farm":
        pts = W.farm(scene)
    else:
        pts = W.snow(scene)

    if stage == "throw":  # you throw it way too hard... and it does not stop
        you = _hero(tuple(spot), math.pi / 2, f0)
        you.raise_arm(f0, at(0.12), "R", hold=10)
        disc = _frisbee("fb_disc_obj", 0.32)
        hand = spot + Vector((0.3, -0.45, 1.5))
        _fly(disc, ((f0, hand), (at(0.12), hand + Vector((0.3, 0, 0.1))), (f1, hand + Vector((90.0, 6.0, 16.0)))))
        _spin(disc, f0, f1, 14)
        _camera(scene, tuple(spot + Vector((3.5, -4.5, 1.6))), tuple(spot + Vector((-1.0, 0.0, 1.6))), 22, f0, f1, 0.25)
    elif stage == "mesas":  # it zooms over the red mesas
        disc = _frisbee("fb_disc_obj", 1.0)
        _fly(disc, ((f0, (60.0, -40.0, 14.0)), (f1, (220.0, -170.0, 22.0))))
        _spin(disc, f0, f1, 14)
        _camera(scene, (-6.0, -3.0, 1.2), (0.0, 0.0, 0.25), 22, f0, f1, 0.0, follow=disc)
    elif stage == "farm":  # over the farm, past the windmill
        mill = pts["windmill"]
        disc = _frisbee("fb_disc_obj", 2.4)
        a, b = mill + Vector((-60.0, -14.0, 2.0)), mill + Vector((40.0, -4.0, 4.0))
        _fly(disc, ((f0, a), (f1, b)))
        _spin(disc, f0, f1, 14)
        _camera(scene, (0.0, -6.0, 3.0), (0.0, 0.0, 0.0), 22, f0, f1, 0.0, follow=disc)
    elif stage == "snow":  # over the snowy mountains
        disc = _frisbee("fb_disc_obj", 2.0)
        _fly(disc, ((f0, (40.0, 60.0, 30.0)), (f1, (160.0, 230.0, 60.0))))
        _spin(disc, f0, f1, 14)
        _camera(scene, (-7.0, -5.0, 0.8), (0.0, 0.0, 0.0), 22, f0, f1, 0.0, follow=disc)
    elif stage == "back":  # but then... it comes BACK, straight at you
        disc = _frisbee("fb_disc_obj", 1.4)
        _fly(disc, ((f0, (90.0, 12.0, 14.0)), (at(0.5), (40.0, 4.0, 6.0)), (f1, tuple(spot + Vector((3.0, 0.0, 2.4))))))
        _spin(disc, f0, f1, 14)
        you = _hero(tuple(spot), math.pi / 2, f0)
        you.look_at(f0, (60.0, 10.0, 0.0))
        _camera(scene, tuple(spot + Vector((-4.0, -3.0, 1.6))), (40.0, 4.0, 6.0), 42, f0, f1, 0.3)
    elif stage == "catch":  # right into your hand
        you = _hero(tuple(spot), math.pi / 2, f0)
        you.raise_arm(f0, at(0.4), "R", hold=60)
        disc = _frisbee("fb_disc_obj", 0.32)
        hand = spot + Vector((0.2, -0.45, 2.05))
        _fly(disc, ((f0, hand + Vector((14.0, 2.0, 2.0))), (at(0.45), hand), (f1, hand)), linear=False)
        _spin(disc, f0, at(0.45), 6)
        _camera(scene, tuple(spot + Vector((3.2, -4.0, 1.7))), tuple(spot + Vector((0.4, 0.0, 1.7))), 24, f0, f1, 0.3)
    else:  # "again": so you throw it again...
        you = _hero(tuple(spot), math.pi / 2, f0)
        you.raise_arm(at(0.3), at(0.5), "R", hold=10)
        disc = _frisbee("fb_disc_obj", 0.32)
        hand = spot + Vector((0.3, -0.45, 1.0))
        _fly(disc, ((f0, hand), (at(0.5), hand + Vector((0.2, 0, 0.9))), (f1, hand + Vector((40.0, 3.0, 8.0)))))
        _spin(disc, at(0.5), f1, 6)
        _camera(scene, tuple(spot + Vector((3.5, -4.5, 1.6))), tuple(spot + Vector((-1.0, 0.0, 1.6))), 22, f0, f1, 0.3)
