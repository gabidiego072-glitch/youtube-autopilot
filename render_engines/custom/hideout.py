# ruff: noqa: E501
"""'¿Qué pasaría si tuvieras que ESCONDERTE de un ejército… debajo de tu casa?' (Dec 18, the cut-open house and an
ant-farm cut of the garden; the story is our own, nobody is hurt and nobody carries weapons). The soldiers search
from the lawn above, and every time they try something you answer with a bit of physics:
  soldiers come up the street, you see them from the kitchen (hook) -> you lift the rug and dig down and along under
  the garden (dig) -> they push a pipe in and blow smoke: you hang a wet towel, the water catches it (smoke) -> they
  pour water down the pipe: you dig a deeper pit and the water runs down into it (flood) -> they listen at the
  ground: you pad the roof with mattresses, soft things soak up sound (listen) -> they give up and go; you come out
  far away, behind a bush (escape).
params: stage (one of STAGES).
"""

from __future__ import annotations

import math

import bpy
from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key, set_interpolation
from render_engines.custom import cookies as C
from render_engines.custom import parts as P
from render_engines.custom import santa as S
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera

STAGES = ("hook", "dig", "smoke", "flood", "listen", "escape")

UP, D, W2, H, SL = C.UP, C.D, C.W2, C.H, C.SLAB
SHAFT = (4.2, 5.0)  # the hole under the kitchen rug (x)
CAV_Y = (0.2, 1.0)  # the tunnel's depth behind the cut
TUN_Z = (-1.75, -0.4)  # tunnel floor and roof
PIT = (9.2, 10.4, -3.1)  # the deeper pit you dig for the water (x0, x1, bottom)
PIPE_X = 8.0  # where the soldiers push their pipe down into the tunnel
EXIT = (13.2, 14.0)  # the way out, under the bush
FRONT = (-0.1, 0.2)  # the slice of soil in front of the tunnel (y)
SOLDIER = {"body": "#5b6b3a", "accent": "#3d4a26", "hair": "#2b2b2b"}
REACH = {"hook": 0.0, "dig": 8.6, "smoke": 8.6, "flood": 11.2, "listen": 11.2, "escape": EXIT[1]}
DIG = (0.1, 0.88)  # part of the dig shot spent digging


def _m(name, colour, rough=0.7, emit=0.0, metal=0.0):
    return P.mat(f"hd_{name}", colour, rough, emit=emit, metal=metal)


def _box(name, mat, x0, x1, y0, y1, z0, z1):
    """A box with its origin at the middle of its base (so scaling it shrinks it in place)."""
    ob = P._mesh_object(name, [(mat, [((0, 0, 0), (x1 - x0, y1 - y0, z1 - z0))])])
    ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, z0)
    return ob


def _minus(rect, holes):
    """rect (x0, x1, z0, z1) with the holes cut out, as a few rectangles."""
    rects = [rect]
    for hx0, hx1, hz0, hz1 in holes:
        out = []
        for x0, x1, z0, z1 in rects:
            if hx1 <= x0 or hx0 >= x1 or hz1 <= z0 or hz0 >= z1:
                out.append((x0, x1, z0, z1))
                continue
            if hx0 > x0:
                out.append((x0, hx0, z0, z1))
            if hx1 < x1:
                out.append((hx1, x1, z0, z1))
            cx0, cx1 = max(x0, hx0), min(x1, hx1)
            if hz0 > z0:
                out.append((cx0, cx1, z0, hz0))
            if hz1 < z1:
                out.append((cx0, cx1, hz1, z1))
        rects = out
    return [r for r in rects if r[1] - r[0] > 0.001 and r[3] - r[2] > 0.001]


# ---------------------------------------------------------------- the house and the ground


def _shell() -> None:
    """cookies.py's house frame with a hole in the kitchen floor where the shaft goes down."""
    bpy.data.objects.remove(bpy.data.objects["ck_house"], do_unlink=True)
    for name in ("w_ground", "ck_base"):
        ob = bpy.data.objects.get(name)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)
    m = bpy.data.materials
    white, wood = m["ck_cut"], m["ck_floor"]
    w, x0, x1 = W2, *SHAFT
    y0, y1 = 0.15, 0.95

    def holed(z, h, ya, yb):
        out = [(((-w - 0.2 + x0) / 2, (ya + yb) / 2, z), (x0 + w + 0.2, yb - ya, h)),
               (((x1 + w + 0.2) / 2, (ya + yb) / 2, z), (w + 0.2 - x1, yb - ya, h)),
               (((x0 + x1) / 2, (ya + y0) / 2, z), (x1 - x0, y0 - ya, h)),
               (((x0 + x1) / 2, (y1 + yb) / 2, z), (x1 - x0, yb - y1, h))]  # fmt: skip
        return [b for b in out if min(b[1]) > 0.001]

    slabs = [((0, D / 2, 2 * UP - SL), (2 * w + 0.4, D + 0.2, SL)), ((0, D / 2, UP - SL), (2 * w + 0.4, D + 0.2, SL))]
    slabs += holed(-SL, SL, -0.1, D + 0.1)
    floors = holed(0, 0.03, 0, D) + [((0, D / 2, UP), (2 * w, D, 0.03))]
    walls = {m["ck_wall_k"]: [], m["ck_wall_l"]: [], m["ck_wall_b"]: [], m["ck_wall_h"]: []}
    for z, right, left in ((0.0, "ck_wall_k", "ck_wall_l"), (UP, "ck_wall_b", "ck_wall_h")):
        walls[m[right]].append(((w / 2, D + 0.1, z), (w, 0.2, H)))
        walls[m[left]].append(((-w / 2, D + 0.1, z), (w, 0.2, H)))
    cut = [((sx * (w + 0.1), D / 2, z), (0.2, D + 0.2, H)) for sx in (-1, 1) for z in (0.0, UP)]
    cut += [((0, D / 2, z), (0.2, D, H)) for z in (0.0, UP)]
    house = P._mesh_object("ck_house", [(white, slabs + cut), (wood, floors), *[(mt, b) for mt, b in walls.items()]])
    P._bevel(house, 0.01)


def _ground(stage: str, at) -> None:
    """The ground cut open in front like an ant farm: the soil slice in front of the tunnel (with whatever is dug
    open by now), the dark soil behind it, the lawn on top, stones and roots; the parts being dug in this shot are
    blocks that vanish as you get to them."""
    soil, deep, back = _m("soil", "#7a5232", 0.95), _m("soil_deep", "#5e3d24", 0.95), _m("soil_back", "#6b4528", 1.0)
    grass = _m("grass", "#6fbf5a", 0.9)
    t0, t1 = TUN_Z
    xl, xr = -20.0, 24.0
    reach = REACH[stage]
    dug, digging = [], []  # openings (x0, x1, z0, z1): already open / opened during this shot
    if stage != "hook":
        shaft, tunnel = (SHAFT[0], SHAFT[1], t0, 0.0), (SHAFT[0], reach, t0, t1)
        (digging if stage == "dig" else dug).extend([shaft, tunnel])
    if stage == "flood":
        digging.append((PIT[0], PIT[1], PIT[2], t0))
    if stage in ("listen", "escape"):
        dug.append((PIT[0], PIT[1], PIT[2], t0))
    if stage == "escape":
        dug[1] = (SHAFT[0], 11.2, t0, t1)
        digging += [(11.2, EXIT[0], t0, t1), (EXIT[0], EXIT[1], t0, 0.0)]
        dug.append((EXIT[0], EXIT[1], t0, t1))
    top = -0.25
    front = _minus((xl, xr, -14.0, top), dug + digging)
    P._mesh_object(
        "hd_front",
        [(soil, [(((a + b) / 2, sum(FRONT) / 2, c), (b - a, FRONT[1] - FRONT[0], d - c)) for a, b, c, d in front])],
    )
    P._mesh_object("hd_back", [(deep, [((0.5 * (xl + xr), 3.1, -14.0), (xr - xl, 3.8, 14.0 + top))]),
                               (back, [(((a + b) / 2, sum(CAV_Y) / 2, c), (b - a, CAV_Y[1] - CAV_Y[0] + 0.02, d - c)) for a, b, c, d in _minus((xl, xr, -14.0, top), dug + digging)]
                                      + [((0.5 * (xl + xr), CAV_Y[1] + 0.05, -14.0), (xr - xl, 0.1, 14.0 + top))])])  # fmt: skip
    exit_hole = [(EXIT[0], EXIT[1], top - 0.1, 0.1)] if stage == "escape" else []
    lawn = _minus((W2 + 0.2, xr, top, 0.0), exit_hole) + [(xl, -W2 - 0.2, top, 0.0)]
    P._mesh_object("hd_lawn", [(grass, [(((a + b) / 2, 2.4, c), (b - a, 5.2, d - c)) for a, b, c, d in lawn])])
    W.ground("#6fbf5a")
    bpy.data.objects["w_ground"].location.y = 3005.2  # the lawn only behind the cut
    W.spheres(
        "hd_stones",
        _m("stone", "#9a948c", 0.8),
        [
            (x, FRONT[1] + 0.01, z, 0.12, 0.04, 0.08)
            for x, z in ((-3.5, -2.6), (2.2, -1.2), (7.0, -2.6), (12.0, -3.4), (16.0, -1.4))
        ],
    )
    W.cones(
        "hd_roots",
        _m("root", "#c7a27a", 0.8),
        [(x, FRONT[1] + 0.01, -0.9, 0.02, 0.02, 0.7) for x in (15.6, 15.9, 16.3)],
        6,
    )
    lamp = bpy.data.objects.new("hd_tlight", bpy.data.lights.new("hd_tlight", "AREA"))
    lamp.data.energy, lamp.data.size, lamp.location = 300, 9.0, (9.0, -1.0, (t0 + t1) / 2)
    lamp.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.scene.collection.objects.link(lamp)
    # what is dug in this shot: soil blocks in the slice that vanish when you get there, with clods flying
    if stage == "hook":
        return
    for k, (x0, x1, z0, z1) in enumerate(digging):
        vertical = (z1 - z0) > (x1 - x0)
        n = max(1, round((z1 - z0 if vertical else x1 - x0) / 0.6))
        for j in range(n):
            if vertical:
                a, b, c, d = x0, x1, z1 - (z1 - z0) * (j + 1) / n, z1 - (z1 - z0) * j / n
            else:
                a, b, c, d = x0 + (x1 - x0) * j / n, x0 + (x1 - x0) * (j + 1) / n, z0, z1
            if stage == "escape" and vertical:  # the way out is dug upwards
                c, d = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
            ob = _box(f"hd_dig{k}_{j}", soil, a, b + 0.005, FRONT[0], FRONT[1], c, d + 0.005)
            f = at(_dig_frac(stage, k, j, n, len(digging)))
            key(ob, "scale", f, (1, 1, 1))
            key(ob, "scale", f + 3, (1, 1, 0.001) if vertical else (0.001, 1, 1))
            clods = W.spheres(
                f"hd_clods{k}_{j}", soil, [(0.11 * i - 0.16, 0.0, 0.08 * (i % 2), 0.07, 0.07, 0.06) for i in range(4)]
            )
            mid = Vector(((a + b) / 2, 0.55, (c + d) / 2))
            key(clods, "scale", f - 1, (0.001,) * 3)
            key(clods, "scale", f + 1, (1, 1, 1))
            key(clods, "location", f, tuple(mid))
            key(clods, "location", f + 5, tuple(mid + Vector((-0.45, 0, 0.3))))
            key(clods, "location", f + 10, (mid.x - 0.7, 0.55, max(TUN_Z[0], min(c, d) - 0.0) + 0.04))
            key(clods, "scale", f + 10, (1, 1, 1))
            key(clods, "scale", f + 13, (0.001,) * 3)


def _dig_frac(stage: str, k: int, j: int, n: int, parts: int) -> float:
    """When block j of n of the k-th opening dug in this shot goes (as a fraction of the shot)."""
    if stage == "dig":  # shaft first (k 0), then the tunnel (k 1)
        span = (DIG[0], 0.3) if k == 0 else (0.3, DIG[1])
    elif stage == "flood":
        span = (0.06, 0.32)
    else:  # escape: the rest of the tunnel, then up
        span = (0.42, 0.66) if k == 0 else (0.66, 0.78)
    return span[0] + (span[1] - span[0]) * j / n - 0.015  # just before you get there


def _frames(stage: str) -> None:
    """Wooden frames propping the tunnel every couple of metres."""
    beam = _m("prop", "#b8834e", 0.6)
    t0, t1 = TUN_Z
    for k, x in enumerate(x for x in (5.8, 7.6, 10.8, 12.6) if x < REACH[stage] - 0.5):
        frame = P._mesh_object(f"hd_frame{k}", [(beam, [((x - 0.42, 0.95, t0), (0.09, 0.09, t1 - t0)), ((x + 0.42, 0.95, t0), (0.09, 0.09, t1 - t0)),
                                                       ((x, 0.95, t1 - 0.09), (0.95, 0.1, 0.09))])])  # fmt: skip
        P._bevel(frame, 0.01)
        bulb = bpy.data.objects.new(f"hd_bulb{k}", bpy.data.lights.new(f"hd_bulb{k}", "POINT"))
        bulb.data.energy, bulb.data.color, bulb.data.shadow_soft_size = 60, (1.0, 0.8, 0.55), 0.1
        bulb.location = (x, 0.55, t1 - 0.25)
        bpy.context.scene.collection.objects.link(bulb)
        W.spheres(f"hd_bulbg{k}", _m("bulb", "#ffd98a", 0.3, emit=6.0), [(x, 0.9, t1 - 0.2, 0.05, 0.05, 0.07)])


def _soldiers(spots, f0: int, yaw: float = math.radians(90)):
    out = []
    for i, (x, y) in enumerate(spots):
        s = build_character(f"soldier{i}", SOLDIER, (x, y, 0), hat=False, scale=0.95)
        s.set_yaw(f0, yaw, turn_frames=0)
        helmet = W.spheres(f"soldier{i}_helmet", _m("helmet", "#4b5a2e", 0.45), [(0, 0, 0.3, 0.21, 0.22, 0.17)])
        rim = W.cones(f"soldier{i}_rim", _m("helmet", "#4b5a2e", 0.45), [(0, 0, 0.3, 0.26, 0.26, 0.03)], 24)
        for ob in (helmet, rim):
            ob.parent = s.neck
        out.append(s)
    return out


def _pipe(f_in: int | None):
    """The soldiers' pipe, pushed down through the lawn into the end of the tunnel."""
    pipe = W.cones("hd_pipe", _m("pipe", "#8d9399", 0.35, metal=0.8), [(0, 0, 0, 0.09, 0.09, 1.9)], 16)
    low = Vector((PIPE_X, 0.6, TUN_Z[1] - 0.25))
    pipe.location = low
    if f_in is not None:
        key(pipe, "location", f_in, tuple(low + Vector((0, 0, 1.8))))
        key(pipe, "location", f_in + 10, tuple(low))
    return pipe


def _rings(name: str, at_xyz, frame: int, stop: float | None = None) -> None:
    """Sound waves: rings growing out of a point (cut short where something soft is in the way)."""
    mat = _m("ring", "#ffe082", 0.4, emit=2.5)
    for k in range(3):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.3, minor_radius=0.025, location=at_xyz, rotation=(math.radians(90), 0, 0)
        )
        ring = bpy.context.active_object
        ring.name = f"{name}{k}"
        ring.data.materials.append(mat)
        f = frame + 5 * k
        top = 1.0 if stop is None else stop
        key(ring, "scale", f - 1, (0.001,) * 3)
        key(ring, "scale", f, (0.3, 0.3, 0.3))
        key(ring, "scale", f + 14, (top * 3.2,) * 3)
        key(ring, "scale", f + 17, (0.001,) * 3)


def _towel(f_hang: int | None):
    """A wet towel hung across the tunnel (blue, dripping)."""
    x = PIPE_X - 0.8
    towel = _box(
        "hd_towel",
        _m("towel", "#3d8fd6", 0.5),
        x - 0.11,
        x + 0.11,
        CAV_Y[0] + 0.05,
        CAV_Y[1] - 0.05,
        TUN_Z[0] + 0.12,
        TUN_Z[1],
    )
    rod = _box("hd_rod", _m("rod", "#6d4c41", 0.6), x - 0.04, x + 0.04, CAV_Y[0], CAV_Y[1], TUN_Z[1] - 0.06, TUN_Z[1])
    del rod
    towel.location.z = TUN_Z[1]
    towel.scale.z = -1  # hangs down from the roof
    if f_hang is not None:
        key(towel, "scale", f_hang, (1, 1, -0.001))
        key(towel, "scale", f_hang + 6, (1, 1, -1))
    W.spheres("hd_drips", _m("drip", "#7cc4ff", 0.1), [(x, 0.6, TUN_Z[0] + 0.05, 0.08, 0.12, 0.012)])
    return towel


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "hook")
    stage = stage if stage in STAGES else "hook"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = ctx.fps

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    W.sky(scene, "#fff1d6", "#8fc3ff", sun=2.6, sun_dir=(55, -35))
    C._house()
    S._drop("ck_jar")
    _shell()
    S._soft()
    _ground(stage, at)
    _frames(stage)
    for ob in bpy.data.objects:
        if ob.name.startswith(("ck_kitchen", "ck_living", "ck_bedroom", "ck_hall")) and ob.type == "MESH":
            P._bevel(ob, 0.012)
    rug = _box("hd_rug", _m("rug", "#c0392b", 0.9), SHAFT[0] - 0.25, SHAFT[1] + 0.25, 0.05, 1.05, 0.03, 0.05)
    t0 = TUN_Z[0]
    if stage == "hook":  # soldiers march up the lawn; you see them from the kitchen
        sold = _soldiers([(15.0, 1.4), (16.2, 2.2), (17.4, 1.2)], f0)
        for i, s in enumerate(sold):
            s.walk(
                f0 + 2 * i, at(0.7), (15.0 + 1.2 * i, 1.4 + 0.4 * (i % 2)), (8.2 + 1.2 * i, 1.4 + 0.4 * (i % 2)), fps
            )
        you = S._you((3.6, 2.4, 0), math.radians(-90), f0)
        you.look_at(at(0.3), (9.0, 1.5, 1.4))
        C._bubble("hd_b_see", (3.6, 2.3, 1.95), "!", at(0.4), "#f59e0b")
        cam = _camera(scene, (6.5, -15.5, 3.2), (6.5, 2.0, 1.6), 24, f0, f1, 0.14)
        S._dof(cam, you.root, 9.0)
    elif stage == "dig":  # the rug comes off, you dig down, then along under the garden
        key(rug, "location", at(0.04), tuple(rug.location))
        key(rug, "location", at(0.1), (SHAFT[0] - 1.2, 0.55, 0.04))
        you = S._you((SHAFT[0] - 0.5, 0.6, 0), math.radians(-90), f0)
        S._hammer(you)
        down, along = at(0.3), at(DIG[1])
        key(you.root, "location", at(DIG[0]), (sum(SHAFT) / 2, 0.6, 0))
        key(you.root, "location", down, (sum(SHAFT) / 2, 0.6, t0))
        key(you.root, "location", along, (REACH["dig"] - 0.35, 0.6, t0))
        set_interpolation(you.root, "LINEAR", "location")
        you.set_yaw(down, math.radians(-90), turn_frames=4)
        for f in range(at(DIG[0]), along, 6):
            you.raise_arm(f, f + 3, "R", hold=1)
        rig = P._empty("hd_track", (sum(SHAFT) / 2, 0, -0.4))
        key(rig, "location", at(DIG[0]), (sum(SHAFT) / 2, 0, -0.4))
        key(rig, "location", down, (sum(SHAFT) / 2, 0, t0))
        key(rig, "location", along, (REACH["dig"] - 0.35, 0, t0))
        set_interpolation(rig, "LINEAR")
        _soldiers([(9.6, 1.4), (11.0, 2.0)], f0, math.radians(90))
        cam = _camera(scene, (0.3, -4.2, 1.2), (0.0, 0.6, 0.8), 20, f0, f1, follow=rig)
        S._dof(cam, you.root, 9.0)
    elif stage == "smoke":  # they push a pipe in and blow smoke; a wet towel catches it
        _pipe(at(0.04))
        sold = _soldiers([(PIPE_X + 0.45, 0.9), (PIPE_X + 1.6, 1.8)], f0)
        sold[0].reach(at(0.04), at(0.12), "L", hold=f1 - at(0.12))
        you = S._you((PIPE_X - 2.0, 0.6, t0), math.radians(-90), f0)
        you.reach(at(0.3), at(0.36), "R", hold=at(0.5) - at(0.36))
        towel = _towel(at(0.34))
        del towel
        grey = _m("smoke", "#9e9e9e", 1.0)
        for k in range(10):
            puff = W.spheres(f"hd_smoke{k}", grey, [(0, 0, 0, 0.16, 0.16, 0.14)])
            f = at(0.16) + 4 * k
            stop = PIPE_X - 0.75 if f > at(0.34) - 8 else PIPE_X - 2.2  # once the towel is up, the smoke stops at it
            z = TUN_Z[1] - 0.25 - 0.12 * (k % 3)
            key(puff, "location", f, (PIPE_X, 0.6, TUN_Z[1] - 0.2))
            key(puff, "location", f + 16, (stop, 0.6, z))
            key(puff, "scale", f - 1, (0.001,) * 3)
            key(puff, "scale", f + 2, (1, 1, 1))
            key(puff, "scale", f + 16, (1.5, 1.5, 1.5))
            key(puff, "scale", f + 22, (0.001,) * 3)
        you.cover(at(0.2), at(0.32))
        C._bubble("hd_b_huh", (PIPE_X + 0.45, 0.9, 2.3), "?", at(0.75), "#7b52c9")
        cam = _camera(scene, (PIPE_X - 0.9, -4.6, -0.2), (PIPE_X - 0.9, 0.6, -0.5), 20, f0, f1, 0.1)
        S._dof(cam, you.root, 9.0)
    elif stage == "flood":  # they pour water down the pipe; your new pit swallows it
        _pipe(None)
        sold = _soldiers([(PIPE_X + 0.45, 0.9), (PIPE_X + 1.5, 1.6)], f0)
        sold[0].reach(f0, f0 + 4, "L", hold=f1 - f0)
        you = S._you((PIT[0] + 0.6, 0.6, t0), math.radians(-90), f0)
        S._hammer(you)
        for f in range(at(0.06), at(0.32), 6):
            you.raise_arm(f, f + 3, "R", hold=1)
        key(you.root, "location", at(0.33), (PIT[0] + 0.6, 0.6, t0))
        key(you.root, "location", at(0.4), (PIT[1] + 0.45, 0.6, t0))
        water = _m("water", "#3fa9f5", 0.05)
        jet = _box("hd_jet", water, PIPE_X - 0.06, PIPE_X + 0.06, 0.54, 0.66, t0, TUN_Z[1] - 0.25)
        key(jet, "scale", at(0.38), (1, 1, 0.001))
        key(jet, "scale", at(0.42), (1, 1, 1))
        key(jet, "scale", at(0.85), (1, 1, 1))
        key(jet, "scale", at(0.88), (1, 1, 0.001))
        sheet = _box("hd_sheet", water, SHAFT[0] + 0.3, PIT[0], CAV_Y[0], CAV_Y[1] - 0.02, t0, t0 + 0.12)
        key(sheet, "scale", at(0.4), (1, 1, 0.001))
        key(sheet, "scale", at(0.5), (1, 1, 1))
        key(sheet, "scale", at(0.88), (1, 1, 1))
        key(sheet, "scale", at(0.98), (1, 1, 0.3))
        pool = _box("hd_pool", water, PIT[0], PIT[1], CAV_Y[0], CAV_Y[1] - 0.02, PIT[2], t0 - 0.05)
        key(pool, "scale", at(0.42), (1, 1, 0.001))
        key(pool, "scale", at(0.92), (1, 1, 1))
        you.raise_arm(at(0.6), at(0.65), "R", hold=at(0.9) - at(0.65))
        cam = _camera(scene, (PIPE_X + 0.9, -5.6, -0.6), (PIPE_X + 0.9, 0.6, -1.3), 20, f0, f1, 0.1)
        S._dof(cam, you.root, 9.0)
    elif stage == "listen":  # they listen at the ground; mattresses on the roof soak the sound up
        _pipe(None)
        pool = _box(
            "hd_pool", _m("water", "#3fa9f5", 0.05), PIT[0], PIT[1], CAV_Y[0], CAV_Y[1] - 0.02, PIT[2], TUN_Z[0] - 0.05
        )
        del pool
        sold = _soldiers([(10.2, 0.9), (11.6, 1.8)], f0)
        sold[0].sit(f0)
        cone = W.cones("hd_cone", _m("cone", "#c9a227", 0.3, metal=0.9), [(10.2, 0.75, 0.0, 0.18, 0.04, 0.35)], 16)
        del cone
        you = S._you((10.9, 0.6, t0), math.radians(-90), f0)
        _rings("hd_ringA", (10.9, 0.15, t0 + 1.0), at(0.12))
        C._bubble("hd_b_hear", (10.2, 0.9, 1.8), "!", at(0.28), "#f59e0b")
        soft = _m("mattress", "#f3e5ab", 0.95)
        stripe = _m("mattress2", "#9fc5e8", 0.95)
        for k, x in enumerate((9.6, 10.3, 11.0)):
            pad = _box(
                f"hd_pad{k}",
                soft if k % 2 == 0 else stripe,
                x - 0.34,
                x + 0.34,
                CAV_Y[0] + 0.03,
                CAV_Y[1] - 0.03,
                TUN_Z[1] - 0.22,
                TUN_Z[1],
            )
            f = at(0.38) + 6 * k
            key(pad, "location", f, (x, 0.6, TUN_Z[0] + 0.1))
            key(pad, "location", f + 6, (x, 0.6, TUN_Z[1] - 0.22))
            key(pad, "scale", f - 1, (0.001,) * 3)
            key(pad, "scale", f, (1, 1, 1))
            you.raise_arm(f - 2, f + 3, "R", hold=1)
        _rings("hd_ringB", (10.9, 0.15, t0 + 1.0), at(0.68), stop=0.45)
        C._bubble("hd_b_what", (10.2, 0.9, 1.8), "?", at(0.85), "#7b52c9")
        cam = _camera(scene, (10.6, -4.9, -0.3), (10.6, 0.6, -0.6), 20, f0, f1, 0.1)
        S._dof(cam, you.root, 9.0)
    else:  # "escape": they give up and go; you dig on and come out far away, behind a bush
        sold = _soldiers([(9.4, 1.2), (10.6, 1.9), (11.8, 1.3)], f0, math.radians(-90))
        for i, s in enumerate(sold):
            s.walk(at(0.06) + 3 * i, at(0.5), (9.4 + 1.2 * i, 1.2 + 0.4 * (i % 2)), (-0.5 + 1.2 * i, -2.5), fps)
        C._bubble("hd_b_bye", (10.6, 1.9, 2.3), "?", at(0.04), "#7b52c9")
        W.spheres(
            "hd_bush",
            _m("bush", "#3f8f3a", 0.8),
            [(EXIT[1] + 0.3, 1.1, 0.35, 0.55, 0.45, 0.45), (EXIT[1] + 0.9, 1.4, 0.3, 0.45, 0.4, 0.38)],
        )
        you = S._you((11.0, 0.6, t0), math.radians(-90), f0)
        S._hammer(you)
        key(you.root, "location", at(0.42), (11.0, 0.6, t0))
        key(you.root, "location", at(0.66), (sum(EXIT) / 2, 0.6, t0))
        key(you.root, "location", at(0.8), (sum(EXIT) / 2, 0.6, -0.55))
        set_interpolation(you.root, "LINEAR", "location")
        for f in range(at(0.42), at(0.78), 6):
            you.raise_arm(f, f + 3, "R", hold=1)
        you.wave(at(0.82), at(0.98))
        cam = _camera(scene, (12.0, -6.5, 0.2), (12.0, 0.6, -0.6), 20, f0, f1, 0.12)
        S._dof(cam, you.root, 9.0)
    del fps
