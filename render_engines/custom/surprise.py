# ruff: noqa: E501
"""'¿Qué pasaría si le prepararas una fiesta SORPRESA a tu madre… sin que se entere?' (Dec 18, the cut-open
house look with everything you build shown being built; the story is our own). Mum must not see anything, so
you make a secret way from your bedroom to the garden shed, where the party will be:
  the house cut open, you have the idea (hook) -> a hole in your bedroom wall, behind the poster (the wall breaks
  bit by bit, dust) -> inside the wall, stairs built plank by plank -> the old air vent swapped for a grate with a
  peephole, to check where mum is -> from the bottom, a tunnel under the garden to the shed, propped with wooden
  frames -> her birthday: she opens the shed... SURPRISE (loop to the house).
params: stage (one of STAGES). Reuses the house of cookies.py and the passage ideas of santa.py.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Vector

from render_engines.core.blender.animation import key, set_interpolation
from render_engines.custom import cookies as C
from render_engines.custom import parts as P
from render_engines.custom import santa as S
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera

STAGES = ("hook", "wall", "stairs", "grate", "tunnel", "party")

UP, D, W2, H, SL = C.UP, C.D, C.W2, C.H, C.SLAB
SX, SX0, SX1 = S.SX, S.SX0, S.SX1
HOLE_Y = S.HOLE_Y
VENT = (2.6, 3.4, 0.2, 0.8)  # the vent in the middle wall downstairs, looking into the kitchen (y0, y1, z0, z1)
SHAFT_Y = (0.05, 0.85)  # the shaft down into the tunnel, at the front of the passage
TUN_Z = (-1.75, -0.4)  # the tunnel under the garden (floor, roof)
SHED_X = (-9.6, -7.0)  # the garden shed
TRAP_X = -7.9  # where the tunnel comes up, inside the shed
DIG = (0.08, 0.85)  # you dig from the house to the shed in this part of the tunnel shot


def _m(name, colour, rough=0.7, emit=0.0, metal=0.0):
    return P.mat(f"sp_{name}", colour, rough, emit=emit, metal=metal)


def _round(*objects, width: float = 0.015) -> None:
    for ob in objects:
        if ob is not None and ob.type == "MESH":
            P._bevel(ob, width)


# ---------------------------------------------------------------- the house, the passage and the garden


def _shell(stage: str) -> None:
    """cookies.py's house frame with the secret way built in: a hole through the upstairs floor above the
    stairs, the hole in your bedroom wall, the vent in the middle wall and the shaft down to the tunnel."""
    bpy.data.objects.remove(bpy.data.objects["ck_house"], do_unlink=True)
    m = bpy.data.materials
    white, wood = m["ck_cut"], m["ck_floor"]
    w = W2
    gx0, gx1 = SX0 + 0.06, SX1 - 0.06

    def around(z, h, y0, y1, gy0, gy1):
        x0, x1 = -w - 0.2, w + 0.2
        out = [(((x0 + gx0) / 2, (y0 + y1) / 2, z), (gx0 - x0, y1 - y0, h)),
               (((gx1 + x1) / 2, (y0 + y1) / 2, z), (x1 - gx1, y1 - y0, h)),
               (((gx0 + gx1) / 2, (y0 + gy0) / 2, z), (gx1 - gx0, gy0 - y0, h)),
               (((gx0 + gx1) / 2, (gy1 + y1) / 2, z), (gx1 - gx0, y1 - gy1, h))]  # fmt: skip
        return [b for b in out if min(b[1]) > 0.001]

    slabs = [((0, D / 2, 2 * UP - SL), (2 * w + 0.4, D + 0.2, SL))]
    slabs += around(UP - SL, SL, -0.1, D + 0.1, -0.1, D - 0.15)
    slabs += around(-SL, SL, -0.1, D + 0.1, SHAFT_Y[0], SHAFT_Y[1])
    floors = around(0, 0.03, 0, D, SHAFT_Y[0], SHAFT_Y[1]) + around(UP, 0.03, 0, D, -0.1, D - 0.15)
    walls = {m["ck_wall_k"]: [], m["ck_wall_l"]: [], m["ck_wall_b"]: [], m["ck_wall_h"]: []}
    for z, right, left in ((0.0, "ck_wall_k", "ck_wall_l"), (UP, "ck_wall_b", "ck_wall_h")):
        walls[m[right]].append(((w / 2, D + 0.1, z), (w, 0.2, H)))
        walls[m[left]].append(((-w / 2, D + 0.1, z), (w, 0.2, H)))
    cut = [((sx * (w + 0.1), D / 2, z), (0.2, D + 0.2, H)) for sx in (-1, 1) for z in (0.0, UP)]
    v0, v1, z0, z1 = VENT
    cut += [((0, v0 / 2, 0), (0.2, v0, H)), ((0, (v1 + D) / 2, 0), (0.2, D - v1, H)),
            ((0, (v0 + v1) / 2, 0), (0.2, v1 - v0, z0)), ((0, (v0 + v1) / 2, z1), (0.2, v1 - v0, H - z1))]  # fmt: skip
    h0, h1 = HOLE_Y
    cut += [((0, h0 / 2, UP), (0.2, h0, H)), ((0, (h1 + D) / 2, UP), (0.2, D - h1, H)),
            ((0, (h0 + h1) / 2, UP + 1.9), (0.2, h1 - h0, H - 1.9))]  # fmt: skip
    house = P._mesh_object("ck_house", [(white, slabs + cut), (wood, floors), *[(mt, b) for mt, b in walls.items()]])
    _round(house, width=0.01)


def _dig_t(x: float) -> float:
    """When (as a fraction of the shot) you reach x on your way along the tunnel."""
    return max(DIG[0], min(DIG[1], DIG[0] + (DIG[1] - DIG[0]) * (SX - x) / (SX - TRAP_X - 0.4)))


def _soil(stage: str, at) -> list:
    """The ground cut open in front of the house like an ant farm: soil, the shaft and the tunnel (each piece of
    the tunnel is still soil until you dig it), stones and roots."""
    for name in ("w_ground", "ck_base"):
        ob = bpy.data.objects.get(name)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)
    soil, dark = _m("soil", "#7a5232", 0.95), _m("soil_deep", "#5e3d24", 0.95)
    grass = _m("grass", "#6fbf5a", 0.9)
    t0, t1 = TUN_Z
    xl, xr, bottom = -13.0, 8.0, -7.0
    pieces = [((0, 2.0, bottom), (xr - xl, 4.4, -1.9 - bottom))]  # deep soil
    pieces.append(((0, 3.0, -1.9), (xr - xl, 4.0, 1.9 - 0.12)))  # behind the tunnel (it is 0.2 .. 1.0 deep)
    # the front slice (y -0.1 .. 0.2): soil all round the tunnel and the shaft
    fy, fd = 0.05, 0.3
    sx0, sx1 = SX0 + 0.1, SX1 - 0.1
    pieces += [(((xl + SHED_X[0]) / 2, fy, -1.9), (SHED_X[0] - xl, fd, 1.78))]
    pieces += [(((sx1 + xr) / 2, fy, -1.9), (xr - sx1, fd, 1.78))]
    pieces += [(((SHED_X[0] + sx1) / 2, fy, -1.9), (sx1 - SHED_X[0], fd, t0 + 1.9))]
    pieces += [(((SHED_X[0] + sx0) / 2, fy, t1), (sx0 - SHED_X[0], fd, -0.12 - t1))]
    pieces += [(((TRAP_X + 0.45 + sx0) / 2, fy, t1), (sx0 - TRAP_X - 0.45, fd, -0.12 - t1))]
    pieces += [
        (((SHED_X[0] + TRAP_X + 0.45) / 2, fy, t0), (TRAP_X + 0.45 - SHED_X[0], fd, t1 - t0))
    ]  # the end of the tunnel
    P._mesh_object("sp_soil", [(soil, pieces[2:]), (dark, pieces[:2])])
    P._mesh_object("sp_grass", [(grass, [((xl / 2 - 2, 2.4, -0.3), (abs(xl) + 4, 5.2, 0.3)),
                                         ((-xl / 2 + 3, 2.4, -0.3), (abs(xl) - 2, 5.2, 0.3))])])  # fmt: skip
    W.ground("#6fbf5a")
    bpy.data.objects["w_ground"].location.y = 3005.2  # the lawn only behind the cut
    stones = [(x, 0.21, z, 0.12, 0.05, 0.08) for x, z in ((-11.5, -2.2), (-5.5, -2.5), (2.0, -1.2), (4.6, -2.0))]
    W.spheres("sp_stones", _m("stone", "#9a948c", 0.8), stones)
    # the tunnel, still full of soil: blocks that vanish as you dig (from the house to the shed)
    blocks = []
    if stage in ("tunnel", "party"):
        n = 10
        for k in range(n):
            xa = sx0 - (sx0 - TRAP_X - 0.45) * k / n
            xb = sx0 - (sx0 - TRAP_X - 0.45) * (k + 1) / n
            ob = P._mesh_object(f"sp_dig{k}", [(soil, [(((xa + xb) / 2, fy, t0), (xa - xb + 0.01, fd, t1 - t0))])])
            if stage == "tunnel":
                f = at(_dig_t(xa + 0.25))
                key(ob, "scale", f, (1, 1, 1))
                key(ob, "scale", f + 3, (0.001, 1, 1))
                clods = W.spheres(
                    f"sp_clods{k}",
                    soil,
                    [(0.12 * j - 0.18, 0.05 * j, 0.1 * (j % 2), 0.07, 0.07, 0.06) for j in range(4)],
                )
                clods.location = (xb + 0.1, 0.5, t0 + 0.5)
                key(clods, "location", f - 1, (xb + 0.1, 0.5, t0 + 0.5))
                key(clods, "location", f + 4, (xb + 0.6, 0.5, t0 + 0.75))
                key(clods, "location", f + 9, (xb + 0.9, 0.5, t0 + 0.05))
                key(clods, "scale", f - 2, (0.001, 0.001, 0.001))
                key(clods, "scale", f, (1, 1, 1))
                key(clods, "scale", f + 9, (1, 1, 1))
                key(clods, "scale", f + 12, (0.001, 0.001, 0.001))
            else:
                ob.scale = (0.001, 1, 1)
            blocks.append(ob)
        # wooden frames propping the tunnel, one every few metres (they appear as you go)
        beam = _m("prop", "#b8834e", 0.6)
        for k, x in enumerate((-2.2, -4.0, -5.8)):
            frame = P._mesh_object(
                f"sp_frame{k}",
                [(beam, [((x - 0.45, 0.2, t0), (0.1, 0.1, t1 - t0)), ((x + 0.45, 0.2, t0), (0.1, 0.1, t1 - t0)),
                         ((x, 0.2, t1 - 0.1), (1.0, 0.12, 0.1))])],
            )  # fmt: skip
            _round(frame)
            if stage == "tunnel":
                f = at(_dig_t(x - 0.6))
                key(frame, "scale", f, (0.001, 0.001, 0.001))
                key(frame, "scale", f + 5, (1, 1, 1))
        lamp = bpy.data.objects.new("sp_tlight", bpy.data.lights.new("sp_tlight", "AREA"))
        lamp.data.energy, lamp.data.size, lamp.location = 120, 4.0, (-4.0, -0.8, (t0 + t1) / 2)
        lamp.rotation_euler = (math.radians(90), 0, 0)
        bpy.context.scene.collection.objects.link(lamp)
    return blocks


def _shed(stage: str, at) -> None:
    """A wooden garden shed, cut open at the front like the house; the tunnel's trapdoor in its floor."""
    plank, roof, floor = _m("shed", "#a8744a", 0.7), _m("shedroof", "#6b4a33", 0.7), _m("shedfloor", "#c99a68", 0.6)
    x0, x1, depth, hgt = SHED_X[0], SHED_X[1], 2.6, 2.3
    shed = P._mesh_object(
        "sp_shed",
        [(plank, [((x0, 0.2 + depth / 2, 0), (0.12, depth, hgt)), ((x1, 0.2 + depth / 2, 0), (0.12, depth, hgt)),
                  (((x0 + x1) / 2, 0.2 + depth, 0), (x1 - x0, 0.12, hgt))]),
         (roof, [(((x0 + x1) / 2, 0.2 + depth / 2, hgt), (x1 - x0 + 0.5, depth + 0.4, 0.14))]),
         (floor, [(((x0 + x1) / 2, 0.2 + depth / 2, -0.1), (x1 - x0, depth, 0.12))])],
    )  # fmt: skip
    _round(shed)
    P._mesh_object("sp_trapdoor", [(_m("trap", "#2a1c12", 1.0), [((TRAP_X, 0.6, -0.09), (0.8, 0.7, 0.12))])])
    light = bpy.data.objects.new("sp_shedlight", bpy.data.lights.new("sp_shedlight", "POINT"))
    light.data.energy, light.location = 400, ((x0 + x1) / 2, 1.4, hgt - 0.3)
    light.data.color = (1.0, 0.9, 0.75)
    bpy.context.scene.collection.objects.link(light)
    if stage != "party":
        return
    cols = ("#ff5a5f", "#ffd23f", "#3bceac", "#5e60ce", "#ff9f1c")
    for k in range(9):
        x, y, z = x0 + 0.4 + 0.28 * k, 2.2 - 0.15 * (k % 3), 1.75 + 0.18 * (k % 2)
        W.spheres(f"sp_balloon{k}", _m(f"balloon{k % 5}", cols[k % 5], 0.25), [(x, y, z, 0.17, 0.17, 0.21)])
        W.cones(f"sp_string{k}", _m("string", "#eeeeee", 0.5), [(x, y, z - 0.75, 0.004, 0.004, 0.55)], 4)
    tx = (x0 + x1) / 2 + 0.3
    P._mesh_object("sp_table", [(_m("ptable", "#f5f5f5", 0.4), [((tx, 2.0, 0.7), (1.2, 0.7, 0.05))]
                                 + [((tx + sx * 0.5, 2.0 + sy * 0.28, 0), (0.05, 0.05, 0.7)) for sx in (-1, 1) for sy in (-1, 1)])])  # fmt: skip
    W.cones(
        "sp_cake",
        _m("cake", "#f7c6d9", 0.5),
        [(tx, 2.0, 0.75, 0.26, 0.26, 0.22), (tx, 2.0, 0.97, 0.18, 0.18, 0.14)],
        32,
    )
    W.cones(
        "sp_candles",
        _m("candle", "#4fc3f7", 0.4),
        [(tx + dx, 2.0, 1.11, 0.015, 0.015, 0.1) for dx in (-0.08, 0, 0.08)],
        8,
    )
    W.spheres(
        "sp_flames",
        _m("flame", "#ffb300", 0.3, emit=12.0),
        [(tx + dx, 2.0, 1.25, 0.02, 0.02, 0.035) for dx in (-0.08, 0, 0.08)],
    )
    S._text("sp_banner", ((x0 + x1) / 2, 2.6, 1.95), "¡FELIZ CUMPLE!", 0.2, "#e53935")


def _wall_tiles(f_hits) -> None:
    """Your bedroom wall where the hole will be, as tiles: each hit knocks a row out into the passage, with dust.
    The poster in front of it comes off first."""
    h0, h1 = HOLE_Y
    plaster, inner = bpy.data.materials["ck_wall_b"], _m("plaster", "#e9e4dc", 0.9)
    rows, cols = 5, 3
    dust = _m("dust", "#f2ede6", 1.0)
    for r in range(rows):
        f = f_hits[min(len(f_hits) - 1, r * len(f_hits) // rows)]
        for c in range(cols):
            yy = h0 + (h1 - h0) * (c + 0.5) / cols
            zz = UP + 1.9 * r / rows
            ob = P._mesh_object(f"sp_tile{r}{c}", [(plaster, [((0.06, 0, 0), (0.08, (h1 - h0) / cols - 0.01, 1.9 / rows - 0.01))]),
                                                  (inner, [((-0.04, 0, 0), (0.12, (h1 - h0) / cols - 0.01, 1.9 / rows - 0.01))])])  # fmt: skip
            a = Vector((0.0, yy, zz))
            b = Vector((SX - 0.15 * c, yy + 0.1 * (r % 2), UP + 0.03 + 0.04 * c))
            key(ob, "location", f + c, tuple(a))
            key(ob, "location", f + c + 5, tuple(a.lerp(b, 0.5) + Vector((0, 0, 0.25))))
            key(ob, "location", f + c + 10, tuple(b))
            key(ob, "rotation_euler", f + c, (0, 0, 0))
            key(ob, "rotation_euler", f + c + 10, (0.6 * r, 1.2 + 0.3 * c, 0.4 * c))
        puff = W.spheres(f"sp_dust{r}", dust, [(0, 0, 0, 0.35, 0.35, 0.3)])
        puff.location = (-0.2, (h0 + h1) / 2, UP + 1.9 * (r + 0.5) / rows)
        key(puff, "scale", f - 1, (0.001, 0.001, 0.001))
        key(puff, "scale", f + 4, (1.0, 1.0, 1.0))
        key(puff, "scale", f + 12, (0.001, 0.001, 0.001))
    poster = P._mesh_object("sp_poster", [(_m("poster", "#24407a", 0.7), [((0, 0, 0), (0.02, 0.9, 1.3))]),
                                         (_m("posterdot", "#e8893c", 0.6), [((-0.012, 0, 0.75), (0.01, 0.4, 0.4))])])  # fmt: skip
    p = Vector((0.13, (h0 + h1) / 2, UP + 0.5))
    poster.location = p
    key(poster, "location", f_hits[0] - 14, tuple(p))
    key(poster, "rotation_euler", f_hits[0] - 14, (0, 0, 0))
    key(poster, "location", f_hits[0] - 4, (0.6, p.y + 0.4, UP + 0.02))
    key(poster, "rotation_euler", f_hits[0] - 4, (0, math.radians(-88), 0.3))


def _stairs_built(f_a: int | None, f_b: int | None) -> None:
    """The stairs: each plank drops in from above and bounces into place, a post holds every third one."""
    out = S._stairs()
    post = _m("post", "#b07a45", 0.6)
    for i, ob in enumerate(out):
        _round(ob, width=0.01)
        if f_a is None:
            continue
        f = f_a + (f_b - f_a) * i // S.STEPS
        home = ob.location.copy()
        for fcurve_owner in (ob,):
            if fcurve_owner.animation_data:
                fcurve_owner.animation_data_clear()
        ob.scale = (1, 1, 1)
        key(ob, "location", max(1, f - 1), tuple(home + Vector((0, 0, 1.6))))
        key(ob, "location", f + 4, tuple(home - Vector((0, 0, 0.04))))
        key(ob, "location", f + 7, tuple(home))
        key(ob, "rotation_euler", max(1, f - 1), (0, math.radians(25), 0))
        key(ob, "rotation_euler", f + 4, (0, 0, 0))
    for i in range(2, S.STEPS, 3):
        c, rise, _ = S._step(i)
        p = P._mesh_object(f"sp_post{i}", [(post, [((0, 0, 0), (0.07, 0.07, c.z - rise))])])
        p.location = (SX0 + 0.12, c.y, 0)
        if f_a is not None:
            f = f_a + (f_b - f_a) * i // S.STEPS
            key(p, "scale", f + 2, (1, 1, 0.001))
            key(p, "scale", f + 8, (1, 1, 1))


def _vent(stage: str, at) -> None:
    """The old air vent (white slats) and the new grate with a little peephole door; in 'grate' you swap them."""
    v0, v1, z0, z1 = VENT
    cy, cz, wy, hz = (v0 + v1) / 2, (z0 + z1) / 2, v1 - v0, z1 - z0
    slats = [((0, 0, -hz / 2 + hz * (k + 0.5) / 6), (0.04, wy - 0.06, 0.035)) for k in range(6)]
    frame = [((0, 0, -hz / 2), (0.06, wy, 0.04)), ((0, 0, hz / 2 - 0.04), (0.06, wy, 0.04)),
             ((0, -wy / 2 + 0.02, -hz / 2), (0.06, 0.04, hz)), ((0, wy / 2 - 0.02, -hz / 2), (0.06, 0.04, hz))]  # fmt: skip
    white = _m("vent", "#f3f3f3", 0.4)
    old = P._mesh_object("sp_oldvent", [(white, slats + frame)])
    old.location = (-0.12, cy, cz)
    if stage in ("hook", "wall", "stairs"):
        return
    bars = [((0, -wy / 2 + wy * k / 7, -hz / 2), (0.03, 0.02, hz)) for k in range(1, 7)]
    bars += [((0, 0, -hz / 2 + hz * k / 5), (0.03, wy, 0.02)) for k in range(1, 5)]
    new = P._mesh_object(
        "sp_grate", [(_m("bars", "#1f1f22", 0.35, metal=0.7), bars), (_m("gframe", "#f5f5f5", 0.4), frame)]
    )
    hinge = P._mesh_object("sp_hinges", [(_m("hinge", "#e3b23c", 0.25, metal=1.0), [((-0.035, wy / 2 - 0.02, -0.2), (0.02, 0.08, 0.12)),
                                                                                    ((-0.035, wy / 2 - 0.02, 0.1), (0.02, 0.08, 0.12))])])  # fmt: skip
    hinge.parent = new
    _round(old, new)
    if stage != "grate":
        bpy.data.objects.remove(old, do_unlink=True)
        new.location = (-0.12, cy, cz)
        return
    # unscrew the old vent, it drops; the new grate goes in and its little door swings open
    key(old, "location", at(0.12), (-0.12, cy, cz))
    key(old, "location", at(0.3), (-0.45, cy, 0.06))
    key(old, "rotation_euler", at(0.12), (0, 0, 0))
    key(old, "rotation_euler", at(0.3), (0, math.radians(-80), 0.2))
    key(new, "location", at(0.38), (-0.7, cy, cz + 0.2))
    key(new, "location", at(0.5), (-0.12, cy, cz))
    key(new, "rotation_euler", at(0.38), (0, 0, math.radians(-30)))
    key(new, "rotation_euler", at(0.5), (0, 0, 0))


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "hook")
    stage = stage if stage in STAGES else "hook"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = ctx.fps

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    W.sky(scene, "#fff1d6", "#8fc3ff", sun=2.6, sun_dir=(55, -35))
    C._house()
    for prefix in ("ck_jar",):
        S._drop(prefix)
    _shell(stage)
    S._soft()
    _soil(stage, at)
    _shed(stage, at)
    _passage(stage, at)
    _vent(stage, at)
    for ob in bpy.data.objects:
        if ob.name.startswith(("ck_kitchen", "ck_living", "ck_bedroom", "ck_hall")) and ob.type == "MESH":
            _round(ob, width=0.012)
    hole_mid = sum(HOLE_Y) / 2
    if stage == "hook":  # the house cut open: mum in the kitchen, you upstairs with an idea
        mum = C._mum((2.4, 3.6, 0), math.radians(10), f0)
        mum.reach(at(0.1), at(0.2), "R", hold=f1 - at(0.2))
        you = S._you((2.0, 2.2, UP), math.pi, f0)
        C._bubble("sp_b_idea", (2.0, 2.1, UP + 1.95), "!", at(0.3), "#f59e0b")
        cam = _camera(scene, (0.6, -13.5, 3.9), (0.6, 2.5, 3.3), 24, f0, f1, 0.12)
        S._dof(cam, you.root, 8.0)
        del mum
    elif stage == "wall":  # a hole in your bedroom wall behind the poster: it breaks bit by bit
        you = S._you((0.8, hole_mid, UP), math.radians(90), f0)
        S._hammer(you)
        hits = (at(0.3), at(0.5), at(0.7))
        for f in hits:
            you.raise_arm(f - 5, f, "R", hold=2)
        _wall_tiles(hits)
        cam = _camera(scene, (2.4, -1.6, UP + 1.2), (0.0, hole_mid + 0.3, UP + 0.9), 20, f0, f1, 0.1)
        S._dof(cam, you.root, 4.0)
    elif stage == "stairs":  # inside the wall: stairs built plank by plank (seen from the side)
        you = S._you(Vector((SX, 1.25, UP)), 0.0, f0)
        S._hammer(you)
        f_a, f_b = at(0.06), at(0.82)
        for i in range(S.STEPS):
            f = f_a + (f_b - f_a) * i // S.STEPS
            c = S._step(i - 1)[0] if i else Vector((SX, 1.25, UP))
            key(you.root, "location", f + 6, tuple(c))
            you.raise_arm(f + 7, f + 9, "R", hold=1)
        cam = _camera(scene, (-4.2, 2.9, 2.3), (SX, 2.9, 1.9), 18, f0, f1, 0.05)
        S._dof(cam, you.root, 5.0)
    elif stage == "grate":  # the old vent out, a grate with a peephole in: from inside you watch mum cook
        mum = C._mum((2.0, 4.0, 0), 0.0, f0)
        mum.reach(f0, f0 + 6, "R", hold=f1 - f0)
        you = S._you((SX, VENT[0] - 0.55, 0), math.radians(-90), f0)
        you.reach(at(0.08), at(0.14), "R", hold=at(0.3) - at(0.14))
        cam = _camera(scene, (-0.62, 2.35, 0.55), (2.0, 3.5, 0.95), 18, f0, f1, 0.2)
        C._bubble("sp_b_mum", (2.0, 3.9, 2.25), "♪", at(0.6), "#7b52c9")
        S._dof(cam, mum.root, 3.0)
        del you
    elif stage == "tunnel":  # from the bottom, a tunnel under the garden to the shed, propped with frames
        x_from, x_to = SX, TRAP_X + 0.4
        you = S._you((x_from, 0.45, TUN_Z[0]), math.radians(90), f0)
        key(you.root, "location", at(DIG[0]), (x_from, 0.45, TUN_Z[0]))
        key(you.root, "location", at(DIG[1]), (x_to, 0.45, TUN_Z[0]))
        S._hammer(you)
        for f in range(at(0.08), at(0.85), 7):
            you.raise_arm(f, f + 3, "R", hold=1)
        rig = P._empty("sp_track", (x_from, 0, 0))  # the camera rides along with you
        key(rig, "location", at(DIG[0]), (x_from, 0, 0))
        key(rig, "location", at(DIG[1]), (x_to, 0, 0))
        set_interpolation(rig, "LINEAR")
        set_interpolation(you.root, "LINEAR", "location")
        cam = _camera(scene, (0.1, -3.3, -0.75), (-0.2, 0.6, -1.15), 20, f0, f1, follow=rig)
        S._dof(cam, you.root, 8.0)
    else:  # "party": her birthday; she opens the shed... SURPRISE (and you pop up through the trapdoor)
        mum = C._mum((SHED_X[0] - 1.4, 1.2, 0), math.radians(-90), f0)
        mum.walk(at(0.05), at(0.35), (SHED_X[0] - 1.4, 1.2), (SHED_X[0] + 0.7, 1.2), fps)
        you = S._you((TRAP_X, 0.6, -1.2), math.radians(-120), f0)
        key(you.root, "location", at(0.35), (TRAP_X, 0.6, -1.2))
        key(you.root, "location", at(0.45), (TRAP_X, 0.6, 0.0))
        you.raise_arm(at(0.45), at(0.5), "R", hold=f1 - at(0.5))
        you.raise_arm(at(0.45), at(0.5), "L", hold=f1 - at(0.5))
        S._text("sp_surprise", (SHED_X[0] + 1.3, 0.2, 2.9), "¡SORPRESA!", 0.42, "#e53935", at(0.47))
        C._heart("sp_heart", (SHED_X[0] + 0.7, 1.1, 2.1), at(0.6))
        cam = _camera(scene, (-8.3, -5.6, 1.9), (-8.3, 1.4, 1.1), 22, f0, f1, 0.1)
        key(cam, "location", at(0.7), (-8.3, -5.6, 1.9))
        key(cam, "location", f1, (-3.5, -15.0, 3.6))
        S._dof(cam, you.root, 6.0)


def _passage(stage: str, at) -> None:
    """The secret passage inside the walls (cut open like santa.py's): its wall to the living room with wooden
    studs, a lamp, the stairs once built, and the shaft hole at the front of its floor."""
    white, stud = _m("pwall", "#f6f3ee", 0.8), _m("stud", "#c8955c", 0.6)
    top = 2 * UP - SL
    wall = [((SX0, (S.SY0 + D) / 2, 0), (0.12, D - S.SY0, top))]
    studs = [((SX1 - 0.07, y, 0), (0.06, 0.08, top)) for y in (1.2, 2.0, 3.6, 4.4)]
    if stage != "stairs":
        studs += [((SX0 + 0.09, y, 0), (0.06, 0.08, top)) for y in (1.2, 2.0, 2.7, 3.7, 4.4)]
    else:  # cut away this wall too, to watch the stairs grow from the side
        wall = []
    landing = [((SX, (S.SY0 + S.RUN_Y0) / 2, UP - 0.06), (SX1 - SX0 - 0.1, S.RUN_Y0 - S.SY0, 0.06))]
    ob = P._mesh_object("sp_passage", [(white, wall), (stud, studs + landing)])
    _round(ob, width=0.01)
    for z in (UP + 2.6, 2.6):
        lamp = bpy.data.objects.new("sp_plamp", bpy.data.lights.new("sp_plamp", "POINT"))
        lamp.data.energy, lamp.data.color, lamp.data.shadow_soft_size = 35, (1.0, 0.85, 0.6), 0.15
        lamp.location = (SX, 2.6, z)
        bpy.context.scene.collection.objects.link(lamp)
        W.spheres("sp_pbulb", _m("pbulb", "#fff3c4", 0.3, emit=8.0), [(SX, 2.6, z + 0.05, 0.06, 0.06, 0.08)])
    if stage == "hook":  # the bedroom wall is still whole
        P._mesh_object(
            "sp_plug",
            [(bpy.data.materials["ck_wall_b"], [((0.0, sum(HOLE_Y) / 2, UP), (0.2, HOLE_Y[1] - HOLE_Y[0], 1.9))])],
        )
    if stage in ("stairs",):
        _stairs_built(at(0.06), at(0.82))
    elif stage not in ("hook", "wall"):
        _stairs_built(None, None)
