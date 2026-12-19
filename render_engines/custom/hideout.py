# ruff: noqa: E501
"""'¿Qué pasaría si tuvieras que ESCONDERTE de un ejército… debajo de tu casa?' (Dec 18, the cut-open house and an
ant-farm cut of the garden; the story is our own, nobody is hurt and nobody carries weapons). The soldiers search
from above, and every time they try something you answer with a bit of physics:
  soldiers come up the street, you see them from the kitchen (hook) -> you lift the rug and dig down and along under
  the garden with a spade (dig) -> to breathe, you push a pipe up into a flower pot (air, close up) -> they bring a
  dog, but you peppered the rug over the hole: it sneezes and gives up (dog, close up at its height) -> they push a
  pipe in and blow smoke (smoke) -> your wet towel catches it, dripping (towel, close up) -> they pour water down
  the pipe: your deeper pit swallows it (flood) -> they listen at the ground: mattresses on the roof soak the sound
  up (listen) -> they give up and go; you come out far away, behind a bush (escape).
params: stage (one of STAGES). Textures, details and the spade come from finish.py.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key, set_interpolation
from render_engines.custom import cookies as C
from render_engines.custom import decor as DC
from render_engines.custom import finish as F
from render_engines.custom import look as L
from render_engines.custom import parts as P
from render_engines.custom import santa as S
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera

STAGES = ("hook", "dig", "air", "dog", "smoke", "towel", "flood", "listen", "escape")

UP, D, W2, H, SL = C.UP, C.D, C.W2, C.H, C.SLAB
SHAFT = (4.2, 5.0)  # the hole under the kitchen rug (x)
CAV_Y = (0.2, 1.0)  # the tunnel's depth behind the cut
TUN_Z = (-1.75, -0.4)  # tunnel floor and roof
PIT = (9.2, 10.4, -3.1)  # the deeper pit you dig for the water (x0, x1, bottom)
PIPE_X = 8.0  # where the soldiers push their pipe down into the tunnel
POT_X = 7.0  # the flower pot hiding your breathing pipe
TOWEL_X = PIPE_X - 0.8
EXIT = (13.2, 14.0)  # the way out, under the bush
FRONT = (-0.1, 0.2)  # the slice of soil in front of the tunnel (y)
SOLDIER = {"body": "#5b6b3a", "accent": "#3d4a26", "hair": "#2b2b2b", "legs": "#4a5530", "boots": "#2a2a2a"}
LONG = ("flood", "listen", "escape")
DIG = (0.1, 0.88)  # part of the dig shot spent digging


def _reach(stage: str) -> float:
    return {"hook": 0.0, "escape": EXIT[1]}.get(stage, 11.2 if stage in LONG else 8.6)


def _m(name, colour, rough=0.7, emit=0.0, metal=0.0):
    return P.mat(f"hd_{name}", colour, rough, emit=emit, metal=metal)


def _box(name, mat, x0, x1, y0, y1, z0, z1):
    """A box with its origin at the middle of its base (so scaling it shrinks it in place)."""
    ob = P._mesh_object(name, [(mat, [((0, 0, 0), (x1 - x0, y1 - y0, z1 - z0))])])
    ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, z0)
    return ob


def _light(name, at, energy, colour=(1.0, 0.82, 0.6), size=0.1):
    lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    lamp.data.energy, lamp.data.color, lamp.data.shadow_soft_size = energy, colour, size
    lamp.location = at
    bpy.context.scene.collection.objects.link(lamp)
    return lamp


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
    open by now), the soil behind it, the lawn on top with a fringe of blades, stones and roots; the parts being dug
    in this shot are blocks that vanish as you get to them, throwing clods."""
    soil = F.tex_mat("hd_soil", "#86593a", "#5c3b22", scale=2.6, rough=0.95, bump=0.5)
    deep = F.tex_mat("hd_soil_deep", "#6b4529", "#4b301c", scale=2.0, rough=0.95, bump=0.4)
    back = F.tex_mat("hd_soil_back", "#7a5132", "#563720", scale=3.5, rough=1.0, bump=0.6)
    grass = F.tex_mat("hd_grass", "#74c25c", "#58a544", scale=6.0, rough=0.9, bump=0.2)
    t0, t1 = TUN_Z
    xl, xr = -20.0, 24.0
    reach = _reach(stage)
    dug, digging = [], []  # openings (x0, x1, z0, z1): already open / opened during this shot
    if stage != "hook":
        shaft, tunnel = (SHAFT[0], SHAFT[1], t0, 0.0), (SHAFT[1], min(reach, 11.2), t0, t1)
        (digging if stage == "dig" else dug).extend([shaft, tunnel])
    if stage not in ("hook", "dig"):
        dug.append((POT_X - 0.06, POT_X + 0.06, t1 - 0.01, 0.0))  # the breathing pipe's channel
    if stage == "flood":
        digging.append((PIT[0], PIT[1], PIT[2], t0))
    if stage in ("listen", "escape"):
        dug.append((PIT[0], PIT[1], PIT[2], t0))
    if stage == "escape":
        digging += [(11.2, EXIT[0], t0, t1), (EXIT[0], EXIT[1], t0, 0.0)]
    top = -0.25
    front = _minus((xl, xr, -14.0, top), dug + digging)
    P._mesh_object(
        "hd_front",
        [(soil, [(((a + b) / 2, sum(FRONT) / 2, c), (b - a, FRONT[1] - FRONT[0], d - c)) for a, b, c, d in front])],
    )
    P._mesh_object("hd_back", [(deep, [((0.5 * (xl + xr), 3.1, -14.0), (xr - xl, 3.8, 14.0 + top))]),
                               (back, [(((a + b) / 2, sum(CAV_Y) / 2, c), (b - a, CAV_Y[1] - CAV_Y[0] + 0.02, d - c)) for a, b, c, d in _minus((xl, xr, -14.0, top), dug + digging)]
                                      + [((0.5 * (xl + xr), CAV_Y[1] + 0.05, -14.0), (xr - xl, 0.1, 14.0 + top))])])  # fmt: skip
    holes = [(EXIT[0], EXIT[1], top - 0.1, 0.1)] if stage == "escape" else []
    if stage not in ("hook", "dig"):
        holes.append((POT_X - 0.06, POT_X + 0.06, top - 0.1, 0.1))
    lawn = _minus((W2 + 0.2, xr, top, 0.0), holes) + [(xl, -W2 - 0.2, top, 0.0)]
    P._mesh_object("hd_lawn", [(grass, [(((a + b) / 2, 2.4, c), (b - a, 5.2, d - c)) for a, b, c, d in lawn])])
    F.grass_blades("hd_blades", W2 + 0.25, 18.0, -0.19, 0.0, 700)
    F.grass_blades("hd_blades_l", -16.0, -W2 - 0.25, -0.19, 0.0, 350)
    W.ground("#6fbf5a")
    bpy.data.objects["w_ground"].location.y = 3005.2  # the lawn only behind the cut
    stone = F.tex_mat("hd_stone", "#a49d94", "#7d766e", scale=9.0, rough=0.8, bump=0.6)
    W.spheres(
        "hd_stones",
        stone,
        [
            (x, FRONT[1] + 0.01, z, r, 0.05, r * 0.7)
            for x, z, r in (
                (-3.5, -2.6, 0.14),
                (2.2, -1.2, 0.1),
                (6.4, -2.4, 0.16),
                (8.6, -0.9, 0.07),
                (12.0, -3.4, 0.18),
                (16.0, -1.4, 0.11),
                (11.4, -2.3, 0.08),
            )
        ],
    )
    W.cones(
        "hd_roots",
        _m("root", "#c7a27a", 0.8),
        [(x, FRONT[1] + 0.01, -1.0, 0.025, 0.006, 0.75) for x in (15.6, 15.9, 16.3, 6.7)],
        6,
    )
    lamp = bpy.data.objects.new("hd_tlight", bpy.data.lights.new("hd_tlight", "AREA"))
    lamp.data.energy, lamp.data.size, lamp.location = 300, 9.0, (9.0, -1.0, (t0 + t1) / 2)
    lamp.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.scene.collection.objects.link(lamp)
    if stage != "hook":
        _light("hd_shaftlight", (sum(SHAFT) / 2, 0.55, -0.9), 35)
    if stage == "hook":
        return
    for k, (x0, x1, z0, z1) in enumerate(digging):
        vertical = (z1 - z0) > (x1 - x0)
        n = max(1, round((z1 - z0 if vertical else x1 - x0) / 0.6))
        for j in range(n):
            if vertical and stage != "escape":  # digging down
                a, b, c, d = x0, x1, z1 - (z1 - z0) * (j + 1) / n, z1 - (z1 - z0) * j / n
            elif vertical:  # the way out is dug upwards
                a, b, c, d = x0, x1, z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
            else:
                a, b, c, d = x0 + (x1 - x0) * j / n, x0 + (x1 - x0) * (j + 1) / n, z0, z1
            ob = _box(f"hd_dig{k}_{j}", soil, a, b + 0.005, FRONT[0], FRONT[1], c, d + 0.005)
            f = at(_dig_frac(stage, k, j, n))
            key(ob, "scale", f, (1, 1, 1))
            key(ob, "scale", f + 3, (1, 1, 0.001) if vertical else (0.001, 1, 1))
            clods = W.spheres(
                f"hd_clods{k}_{j}",
                soil,
                [(0.11 * i - 0.16, 0.0, 0.08 * (i % 2), 0.06 + 0.015 * (i % 2), 0.06, 0.05) for i in range(5)],
            )
            mid = Vector(((a + b) / 2, 0.55, (c + d) / 2))
            key(clods, "scale", f - 1, (0.001,) * 3)
            key(clods, "scale", f + 1, (1, 1, 1))
            key(clods, "location", f, tuple(mid))
            key(clods, "location", f + 5, tuple(mid + Vector((-0.45, 0, 0.3))))
            key(clods, "location", f + 10, (mid.x - 0.7, 0.55, TUN_Z[0] + 0.04))
            key(clods, "scale", f + 10, (1, 1, 1))
            key(clods, "scale", f + 13, (0.001,) * 3)


def _dig_frac(stage: str, k: int, j: int, n: int) -> float:
    """When block j of n of the k-th opening dug in this shot goes (just before you get there)."""
    if stage == "dig":  # shaft first (k 0), then the tunnel (k 1)
        span = (DIG[0], 0.3) if k == 0 else (0.3, DIG[1])
    elif stage == "flood":
        span = (0.06, 0.32)
    else:  # escape: the rest of the tunnel, then up
        span = (0.42, 0.66) if k == 0 else (0.66, 0.78)
    return span[0] + (span[1] - span[0]) * j / n - 0.04


def _frames(stage: str) -> None:
    """Wooden frames propping the tunnel every couple of metres, each with a little warm bulb."""
    beam = F.tex_mat("hd_prop", "#c08a52", "#9c6a3a", scale=10.0, rough=0.6, bump=0.15, kind="wave")
    t0, t1 = TUN_Z
    for k, x in enumerate(x for x in (5.8, 7.6, 10.8, 12.6) if x < _reach(stage) - 0.5):
        frame = P._mesh_object(f"hd_frame{k}", [(beam, [((x - 0.42, 0.95, t0), (0.09, 0.09, t1 - t0)), ((x + 0.42, 0.95, t0), (0.09, 0.09, t1 - t0)),
                                                       ((x, 0.95, t1 - 0.09), (0.95, 0.1, 0.09))])])  # fmt: skip
        P._bevel(frame, 0.01)
        _light(f"hd_bulb{k}", (x, 0.55, t1 - 0.25), 60)
        W.spheres(f"hd_bulbg{k}", _m("bulb", "#ffd98a", 0.3, emit=6.0), [(x, 0.9, t1 - 0.2, 0.05, 0.05, 0.07)])


def _cs_cam(scene, cx: float, cz: float, span: float, f0: int, f1: int, push: float = 0.1, lens: float = 30.0):
    """A camera square-on to the cut, framing `span` metres of height around (cx, cz): close enough to see what
    you do (Dec 19, the owner: "que se vea más claro todo lo que hace")."""
    d = span / 2 * lens / 18.0
    return _camera(scene, (cx, 0.6 - d, cz + 0.12), (cx, 0.6, cz), lens, f0, f1, push)


# ---------------------------------------------------------------- people and props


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
    pipe = W.cones("hd_pipe", P.mat("fx_steel", "#9aa4ad", 0.3, metal=1.0), [(0, 0, 0, 0.09, 0.09, 1.9)], 16)
    low = Vector((PIPE_X, 0.6, TUN_Z[1] - 0.25))
    pipe.location = low
    if f_in is not None:
        key(pipe, "location", f_in, tuple(low + Vector((0, 0, 1.8))))
        key(pipe, "location", f_in + 10, tuple(low))
    return pipe


def _pot(stage: str, at) -> None:
    """A flower pot at the edge of the lawn; your breathing pipe comes up inside its plant."""
    clay = F.tex_mat("hd_clay", "#c8693a", "#a9532c", scale=12.0, rough=0.7, bump=0.2)
    W.cones("hd_pot", clay, [(POT_X, 0.6, 0.0, 0.17, 0.23, 0.36), (POT_X, 0.6, 0.33, 0.25, 0.25, 0.06)], 24)
    leaf = F.tex_mat("hd_leaf", "#3f9a3a", "#2f7a2c", scale=15.0, rough=0.6, bump=0.1)
    W.spheres(
        "hd_plant",
        leaf,
        [
            (POT_X + dx, 0.6 + dy, 0.5 + dz, 0.12, 0.1, 0.14)
            for dx, dy, dz in (
                (0, 0, 0.12),
                (-0.12, 0.03, 0.04),
                (0.12, -0.02, 0.06),
                (0.04, 0.1, 0.18),
                (-0.05, -0.08, 0.2),
            )
        ],
    )
    W.spheres(
        "hd_flowers",
        _m("flower", "#ff6f91", 0.5),
        [(POT_X + dx, 0.5, 0.72 + dz, 0.035, 0.035, 0.035) for dx, dz in ((-0.07, 0.0), (0.08, 0.04), (0.0, 0.1))],
    )
    if stage in ("hook", "dig"):
        return
    tube = W.cones("hd_tube", _m("tube", "#d9d9d9", 0.3), [(0, 0, 0, 0.035, 0.035, 0.95)], 12)
    final = Vector((POT_X, 0.6, TUN_Z[1] - 0.25))
    tube.location = final
    if stage == "air":
        key(tube, "location", at(0.12), tuple(final - Vector((0, 0, 0.8))))
        key(tube, "location", at(0.38), tuple(final))
        fresh = _m("fresh", "#bfe9ff", 0.3, emit=1.5)
        for k in range(8):  # fresh air coming down the pipe to you
            puff = W.spheres(f"hd_air{k}", fresh, [(0, 0, 0, 0.05, 0.05, 0.05)])
            f = at(0.42) + 4 * k
            key(puff, "location", f, (POT_X, 0.35, 0.4))
            key(puff, "location", f + 12, (POT_X, 0.35, TUN_Z[1] - 0.2))
            key(puff, "location", f + 20, (POT_X - 0.4, 0.35, TUN_Z[1] - 0.45))
            key(puff, "scale", f - 1, (0.001,) * 3)
            key(puff, "scale", f, (1, 1, 1))
            key(puff, "scale", f + 20, (1.6, 1.6, 1.6))
            key(puff, "scale", f + 24, (0.001,) * 3)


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


def _towel(f_hang: int | None, f0: int, f1: int):
    """A soaked towel hung across the tunnel from a stick: folds, a darker wet hem, drips falling all the time and a
    puddle growing under it."""
    t0, t1 = TUN_Z
    x = TOWEL_X
    cloth = F.wet_cloth("hd_towel", "#2f7fc4")
    hem = F.wet_cloth("hd_towel_hem", "#1f5f99")
    strips, n = [], 9
    for k in range(n):  # pleats: strips across the tunnel, swinging in and out
        y = CAV_Y[0] + 0.06 + (CAV_Y[1] - CAV_Y[0] - 0.12) * (k + 0.5) / n
        dx = 0.05 * math.sin(k * 1.9)
        strips.append(((x + dx, y, t0 + 0.2), (0.05, (CAV_Y[1] - CAV_Y[0] - 0.12) / n + 0.02, t1 - t0 - 0.26)))
    towel = P._mesh_object(
        "hd_towel",
        [(cloth, strips), (hem, [((x + s[0][0] - x, s[0][1], t0 + 0.14), (0.06, s[1][1], 0.08)) for s in strips])],
    )
    P._bevel(towel, 0.015)
    stick = W.cones(
        "hd_stick",
        F.tex_mat("hd_prop", "#c08a52", "#9c6a3a", kind="wave"),
        [(0, 0, 0, 0.03, 0.03, CAV_Y[1] - CAV_Y[0])],
        10,
    )
    stick.rotation_euler = (math.radians(-90), 0, 0)
    stick.location = (x, CAV_Y[0], t1 - 0.04)
    if f_hang is not None:  # it unrolls down from the stick
        towel.location.z = 0.0
        for ob in (towel,):
            key(ob, "location", f_hang, (0, 0, 1.2))
            key(ob, "location", f_hang + 6, (0, 0, 0))
    start = f0 if f_hang is None else f_hang + 6
    water = F.water_mat()
    for k in range(6):  # drips, falling again and again
        drip = W.spheres(f"hd_drip{k}", water, [(0, 0, 0, 0.022, 0.022, 0.034)])
        y = CAV_Y[0] + 0.12 + 0.11 * k
        for f in range(start + 3 * k, f1 - 6, 14):
            key(drip, "location", f, (x + 0.02 * math.sin(k), y, t0 + 0.16))
            key(drip, "location", f + 7, (x + 0.02 * math.sin(k), y, t0 + 0.01))
            key(drip, "scale", f, (1, 1, 1))
            key(drip, "scale", f + 7, (1.3, 1.3, 0.4))
            key(drip, "scale", f + 8, (0.001,) * 3)
    puddle = W.spheres("hd_puddle", water, [(x, sum(CAV_Y) / 2, t0, 0.3, 0.32, 0.012)])
    key(puddle, "scale", start, (0.3, 0.3, 1))
    key(puddle, "scale", f1, (1, 1, 1))
    return towel


def _smoke(f_from: int, f_towel: int | None, count: int = 12) -> None:
    """Grey smoke puffing out of the pipe and rolling along the roof towards you; with the towel up, it stops at the
    wet cloth and dies away there."""
    grey = F.tex_mat("hd_smoke", "#b9b9b9", "#8c8c8c", scale=5.0, rough=1.0, bump=0.0)
    for k in range(count):
        puff = W.spheres(
            f"hd_smoke{k}",
            grey,
            [(0.0, 0, 0.0, 0.15, 0.15, 0.13), (0.12, 0.05, 0.06, 0.1, 0.1, 0.09), (-0.1, -0.04, 0.03, 0.11, 0.11, 0.1)],
        )
        f = f_from + 4 * k
        stopped = f_towel is not None and f > f_towel - 10
        stop = TOWEL_X + 0.14 if stopped else TOWEL_X - 1.4
        z = TUN_Z[1] - 0.28 - 0.12 * (k % 3)
        key(puff, "location", f, (PIPE_X, 0.6, TUN_Z[1] - 0.2))
        key(puff, "location", f + 16, (stop, 0.45 + 0.1 * (k % 3), z))
        key(puff, "rotation_euler", f, (0, 0, 0))
        key(puff, "rotation_euler", f + 16, (0.6, 1.1, 0.4))
        key(puff, "scale", f - 1, (0.001,) * 3)
        key(puff, "scale", f + 2, (1, 1, 1))
        key(puff, "scale", f + 16, (1.5, 1.5, 1.5))
        key(puff, "scale", f + (20 if stopped else 26), (0.001,) * 3)


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "hook")
    stage = stage if stage in STAGES else "hook"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = ctx.fps

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    L.world(scene, sun=2.6, sun_dir=(55, -35))  # physical sky and a soft warm sun (look.py)
    C._house()
    S._drop("ck_jar")
    _shell()
    S._soft()
    _ground(stage, at)
    _frames(stage)
    _pot(stage, at)
    # Dec 19, the owner: "añade más elementos a la casa": furniture and life in every room, a garden behind the
    # cut, and things buried in the soil face (never in front of any opening of any stage).
    DC.house()
    DC.garden(6.4, 22.0, skip_x=((6.8, 8.4), (9.0, 12.0), (13.0, 15.0)))
    tz0, tz1 = TUN_Z
    avoid = [(SHAFT[0], SHAFT[1], tz0, 0.0), (SHAFT[0], EXIT[0], tz0, tz1), (EXIT[0], EXIT[1], tz0, 0.0),
             (POT_X - 0.06, POT_X + 0.06, tz1, 0.0), (PIT[0], PIT[1], PIT[2], tz0)]  # fmt: skip
    DC.underground(-16.0, 20.0, -4.5, -0.25, FRONT[0], avoid, roots_x=((6.3, 20.0), (-16.0, -6.3)), frames=(f0, f1),
                   focus=(2.5, 15.5))  # fmt: skip
    for ob in bpy.data.objects:
        if ob.name.startswith(("ck_kitchen", "ck_living", "ck_bedroom", "ck_hall")) and ob.type == "MESH":
            P._bevel(ob, 0.012)
    rug = _box(
        "hd_rug",
        F.tex_mat("hd_rug", "#c0392b", "#9b2a20", scale=40.0, rough=0.95, bump=0.2),
        SHAFT[0] - 0.25,
        SHAFT[1] + 0.25,
        0.05,
        1.05,
        0.03,
        0.05,
    )
    t0 = TUN_Z[0]
    mid = sum(SHAFT) / 2
    if stage == "hook":  # soldiers march up the lawn; you see them from the kitchen
        sold = _soldiers([(15.0, 1.4), (16.2, 2.2), (17.4, 1.2)], f0)
        for i, s in enumerate(sold):
            s.walk(
                f0 + 2 * i, at(0.7), (15.0 + 1.2 * i, 1.4 + 0.4 * (i % 2)), (8.2 + 1.2 * i, 1.4 + 0.4 * (i % 2)), fps
            )
        you = S._you((3.6, 2.4, 0), math.radians(-90), f0)
        you.look_at(at(0.3), (9.0, 1.5, 1.4))
        C._bubble("hd_b_see", (4.1, 2.3, 1.45), "!", at(0.4), "#f59e0b")  # beside the face, clear of the title
        cam = _camera(scene, (6.5, -14.0, 2.6), (6.0, 2.0, 1.2), 26, f0, f1, 0.38)
        S._dof(cam, you.root, 9.0)
    elif stage == "dig":  # the rug comes off, you dig down, then along under the garden, with a spade
        key(rug, "location", at(0.04), tuple(rug.location))
        key(rug, "location", at(0.1), (SHAFT[0] - 1.2, 0.55, 0.04))
        you = S._you((SHAFT[0] - 0.5, 0.6, 0), math.radians(-90), f0)
        F.shovel(you)
        down, along = at(0.3), at(DIG[1])
        key(you.root, "location", at(DIG[0]), (mid, 0.6, 0))
        key(you.root, "location", down, (mid, 0.6, t0))
        key(you.root, "location", along, (_reach(stage) - 0.35, 0.6, t0))
        set_interpolation(you.root, "LINEAR", "location")
        F.dig_motion(you, at(DIG[0]), along)
        rig = P._empty("hd_track", (mid, 0, -0.4))
        key(rig, "location", at(DIG[0]), (mid, 0, -0.4))
        key(rig, "location", down, (mid, 0, t0))
        key(rig, "location", along, (_reach(stage) - 0.35, 0, t0))
        set_interpolation(rig, "LINEAR")
        _soldiers([(9.6, 1.4), (11.0, 2.0)], f0, math.radians(90))
        cam = _camera(scene, (0.3, -3.3, 1.0), (0.0, 0.6, 0.7), 22, f0, f1, follow=rig)
        S._dof(cam, you.root, 6.0)
    elif stage == "air":  # close up: you push a pipe up into the flower pot and breathe; a soldier walks right past
        you = S._you((POT_X - 0.45, 0.6, t0), math.radians(-90), f0)
        you.raise_arm(at(0.1), at(0.16), "R", hold=at(0.38) - at(0.16))
        sold = _soldiers([(POT_X + 2.4, 1.7)], f0, math.radians(-90))
        sold[0].walk(at(0.4), f1, (POT_X + 2.4, 1.7), (POT_X - 2.2, 1.7), fps)
        cam = _camera(scene, (POT_X + 0.5, -2.7, -0.35), (POT_X - 0.1, 0.6, -0.55), 22, f0, f1, 0.1)
        S._dof(cam, you.root, 4.0)
    elif stage == "dog":  # close up at dog height: it sniffs the peppered rug, sneezes and gives up
        pepper = _m("pepper", "#5a1d12", 0.8)
        W.spheres(
            "hd_pepper",
            pepper,
            [
                (SHAFT[0] - 0.15 + 0.11 * (k % 10), 0.12 + 0.09 * (k // 10), 0.055, 0.014, 0.014, 0.008)
                for k in range(90)
                if (k * 7) % 3
            ],
        )
        dog, head = F.dog("hd_dog", (mid + 1.9, 0.55, 0.0))
        dog.rotation_euler = (0, 0, math.radians(90))
        key(dog, "location", f0, (mid + 1.9, 0.55, 0.0))
        key(dog, "location", at(0.22), (mid + 0.75, 0.55, 0.0))
        for f in range(at(0.22), at(0.46), 6):  # sniff, sniff
            key(head, "rotation_euler", f, (math.radians(35), 0, 0))
            key(head, "rotation_euler", f + 3, (math.radians(20), 0, 0))
        sneeze = at(0.48)
        key(head, "rotation_euler", sneeze, (math.radians(-25), 0, 0))
        key(dog, "location", sneeze, (mid + 0.75, 0.55, 0.0))
        key(dog, "location", sneeze + 5, (mid + 1.15, 0.55, 0.18))
        key(dog, "location", sneeze + 10, (mid + 1.3, 0.55, 0.0))
        dust = _m("sneeze", "#d7b7a7", 1.0)
        for k in range(6):
            puff = W.spheres(f"hd_sneeze{k}", dust, [(0, 0, 0, 0.06, 0.06, 0.06)])
            a = Vector((mid + 0.12, 0.55, 0.33))
            key(puff, "scale", sneeze - 1, (0.001,) * 3)
            key(puff, "scale", sneeze, (1, 1, 1))
            key(puff, "location", sneeze, tuple(a))
            key(puff, "location", sneeze + 10, tuple(a + Vector((-0.3 - 0.06 * k, 0.1 * (k % 3) - 0.1, 0.05 * k))))
            key(puff, "scale", sneeze + 10, (1.8, 1.8, 1.8))
            key(puff, "scale", sneeze + 16, (0.001,) * 3)
        key(dog, "rotation_euler", at(0.7), (0, 0, math.radians(90)))
        key(dog, "rotation_euler", at(0.76), (0, 0, math.radians(-90)))
        key(dog, "location", at(0.76), (mid + 1.3, 0.55, 0.0))
        key(dog, "location", f1, (mid + 3.2, 0.55, 0.0))
        sold = _soldiers([(mid + 2.4, 1.5)], f0, math.radians(90))
        C._bubble("hd_b_dog", (mid + 2.4, 1.5, 2.3), "?", at(0.62), "#7b52c9")
        you = S._you((mid, 0.6, -1.45), math.radians(0), f0)
        you.cover(at(0.4), at(0.7))
        del sold
        cam = _camera(scene, (mid + 1.5, -1.9, 0.5), (mid + 0.6, 0.6, -0.15), 22, f0, f1, 0.08)
        S._dof(cam, head, 3.0)
    elif stage == "smoke":  # they push a pipe in and blow smoke; you hang the wet towel
        _pipe(at(0.04))
        sold = _soldiers([(PIPE_X + 0.45, 0.9), (PIPE_X + 1.6, 1.8)], f0)
        sold[0].reach(at(0.04), at(0.12), "L", hold=f1 - at(0.12))
        you = S._you((TOWEL_X - 1.0, 0.6, t0), math.radians(-90), f0)
        you.cover(at(0.2), at(0.42))
        you.reach(at(0.44), at(0.5), "R", hold=at(0.7) - at(0.5))
        _towel(at(0.5), f0, f1)
        _smoke(at(0.16), at(0.5))
        C._bubble("hd_b_huh", (PIPE_X + 0.05, 0.9, 2.0), "?", at(0.8), "#7b52c9")
        cam = _cs_cam(scene, PIPE_X - 0.7, -0.15, 5.2, f0, f1)
        S._dof(cam, you.root, 9.0)
    elif stage == "towel":  # close up on the towel: the smoke stops at the wet cloth, drops falling all the time
        _pipe(None)
        _towel(None, f0, f1)
        _smoke(f0 - 12, f0 - 40, count=14)
        you = S._you((TOWEL_X - 0.9, 0.6, t0), math.radians(-90), f0)
        you.look_at(at(0.2), (TOWEL_X, 0.6, -1.0))
        cam = _camera(scene, (TOWEL_X - 0.75, -1.75, -0.95), (TOWEL_X + 0.05, 0.6, -1.05), 24, f0, f1, 0.18)
        S._dof(cam, bpy.data.objects["hd_towel"], 2.2)
    elif stage == "flood":  # they pour water down the pipe; your new pit swallows it
        _pipe(None)
        sold = _soldiers([(PIPE_X + 0.45, 0.9), (PIPE_X + 1.5, 1.6)], f0)
        sold[0].reach(f0, f0 + 4, "L", hold=f1 - f0)
        you = S._you((PIT[0] + 0.6, 0.6, t0), math.radians(-90), f0)
        F.shovel(you)
        F.dig_motion(you, at(0.06), at(0.32))
        key(you.root, "location", at(0.33), (PIT[0] + 0.6, 0.6, t0))
        key(you.root, "location", at(0.4), (PIT[1] + 0.45, 0.6, t0))
        water = F.water_mat()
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
        splash = W.spheres(
            "hd_splash",
            water,
            [(PIPE_X + 0.15 * math.cos(a), 0.6 + 0.15 * math.sin(a), t0 + 0.08, 0.04, 0.04, 0.05) for a in range(6)],
        )
        key(splash, "scale", at(0.4), (0.001,) * 3)
        key(splash, "scale", at(0.43), (1, 1, 1))
        key(splash, "scale", at(0.86), (1, 1, 1))
        key(splash, "scale", at(0.88), (0.001,) * 3)
        you.raise_arm(at(0.6), at(0.65), "R", hold=at(0.9) - at(0.65))
        cam = _cs_cam(scene, PIT[0] + 0.5, -0.6, 6.0, f0, f1)
        S._dof(cam, you.root, 9.0)
    elif stage == "listen":  # they listen at the ground; mattresses on the roof soak the sound up
        _pipe(None)
        _box("hd_pool", F.water_mat(), PIT[0], PIT[1], CAV_Y[0], CAV_Y[1] - 0.02, PIT[2], TUN_Z[0] - 0.05)
        sold = _soldiers([(10.2, 0.9), (11.6, 1.8)], f0)
        sold[0].sit(f0)
        W.cones("hd_cone", _m("cone", "#c9a227", 0.3, metal=0.9), [(10.2, 0.75, 0.0, 0.18, 0.04, 0.35)], 16)
        you = S._you((10.9, 0.6, t0), math.radians(-90), f0)
        _rings("hd_ringA", (10.9, 0.15, t0 + 1.0), at(0.12))
        C._bubble("hd_b_hear", (10.2, 0.9, 1.8), "!", at(0.28), "#f59e0b")
        soft = F.tex_mat("hd_mattress", "#f3e5ab", "#e6d38f", scale=25.0, rough=0.95, bump=0.3)
        stripe = F.tex_mat("hd_mattress2", "#9fc5e8", "#86b2da", scale=25.0, rough=0.95, bump=0.3)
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
            P._bevel(pad, 0.04)
            f = at(0.38) + 6 * k
            key(pad, "location", f, (x, 0.6, TUN_Z[0] + 0.1))
            key(pad, "location", f + 6, (x, 0.6, TUN_Z[1] - 0.22))
            key(pad, "scale", f - 1, (0.001,) * 3)
            key(pad, "scale", f, (1, 1, 1))
            you.raise_arm(f - 2, f + 3, "R", hold=1)
        _rings("hd_ringB", (10.9, 0.15, t0 + 1.0), at(0.68), stop=0.45)
        C._bubble("hd_b_what", (10.2, 0.9, 1.8), "?", at(0.85), "#7b52c9")
        cam = _cs_cam(scene, 10.6, -0.35, 5.0, f0, f1)
        S._dof(cam, you.root, 9.0)
    else:  # "escape": they give up and go; you dig on and come out far away, behind a bush
        sold = _soldiers([(9.4, 1.2), (10.6, 1.9), (11.8, 1.3)], f0, math.radians(-90))
        for i, s in enumerate(sold):
            s.walk(at(0.06) + 3 * i, at(0.5), (9.4 + 1.2 * i, 1.2 + 0.4 * (i % 2)), (-0.5 + 1.2 * i, -2.5), fps)
        C._bubble("hd_b_bye", (10.6, 1.9, 2.0), "?", at(0.04), "#7b52c9")
        W.spheres(
            "hd_bush",
            F.tex_mat("hd_bush", "#3f8f3a", "#2e6f2b", scale=8.0, rough=0.8, bump=0.3),
            [(EXIT[1] + 0.3, 1.1, 0.35, 0.55, 0.45, 0.45), (EXIT[1] + 0.9, 1.4, 0.3, 0.45, 0.4, 0.38)],
        )
        you = S._you((11.0, 0.6, t0), math.radians(-90), f0)
        F.shovel(you)
        key(you.root, "location", at(0.42), (11.0, 0.6, t0))
        key(you.root, "location", at(0.66), (sum(EXIT) / 2, 0.6, t0))
        key(you.root, "location", at(0.8), (sum(EXIT) / 2, 0.6, -0.55))
        set_interpolation(you.root, "LINEAR", "location")
        F.dig_motion(you, at(0.42), at(0.78))
        you.wave(at(0.82), at(0.98))
        rig = P._empty("hd_pan", (11.6, 0, -0.3))  # the camera keeps up with you as you dig out
        key(rig, "location", at(0.42), (11.6, 0, -0.3))
        key(rig, "location", at(0.8), (13.3, 0, -0.3))
        d = 5.0 / 2 * 30.0 / 18.0
        cam = _camera(scene, (0, 0.6 - d, 0.12), (0, 0.6, 0), 30, f0, f1, follow=rig)
        S._dof(cam, you.root, 9.0)
    L.everyone()  # eyes with iris and sparkle, a smile, brows, hair strands, fabric clothes, hands, shoes
    L.polish(scene)  # light paths, a little bloom on the lamps, a soft vignette
    del fps
