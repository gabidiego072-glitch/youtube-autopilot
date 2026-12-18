# ruff: noqa: E501
"""'¿Qué pasaría si escondieras un PERRITO en casa… sin que tus padres se enteren?' (Dec 18, the cut-open house
with an attic; the story is our own). A puppy in a box, and every problem it brings answered with a bit of physics:
  you bring it home in a box (hook) -> a folding ladder comes down from the attic hatch, you carry it up and make it
  a den (attic) -> it smells of dog: a bowl of baking soda soaks the smell up (smell, close up) -> dog hairs on the
  sofa: a rubbed balloon pulls them off (hair, close up: static) -> mum comes up: a pulley lifts the basket into the
  roof where she can't see it (pulley) -> in the end they find out… and the puppy stays (family).
params: stage (one of STAGES). Textures and the dog come from finish.py.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key, set_interpolation
from render_engines.custom import cookies as C
from render_engines.custom import finish as F
from render_engines.custom import parts as P
from render_engines.custom import santa as S
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera

STAGES = ("hook", "attic", "smell", "hair", "pulley", "family")

UP, D, W2, H, SL = C.UP, C.D, C.W2, C.H, C.SLAB
TOP = 2 * UP  # the attic floor
RISE = 2.4  # roof height over the attic floor
HATCH = (4.0, 4.8, 1.0, 1.8)  # the hatch in the bedroom ceiling (x0, x1, y0, y1)
DEN = Vector((3.0, 2.6, TOP))  # the puppy's cushion in the attic
SOFA = C.SOFA
DAD = {"body": "#2e7d6b", "accent": "#1f2a44", "hair": "#3b2a1e", "legs": "#3a3a3f"}


def _m(name, colour, rough=0.7, emit=0.0, metal=0.0):
    return P.mat(f"pp_{name}", colour, rough, emit=emit, metal=metal)


def _box(name, mat, x0, x1, y0, y1, z0, z1):
    ob = P._mesh_object(name, [(mat, [((0, 0, 0), (x1 - x0, y1 - y0, z1 - z0))])])
    ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, z0)
    return ob


def _light(name, at, energy, colour=(1.0, 0.82, 0.6), size=0.1):
    lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    lamp.data.energy, lamp.data.color, lamp.data.shadow_soft_size = energy, colour, size
    lamp.location = at
    bpy.context.scene.collection.objects.link(lamp)
    return lamp


# ---------------------------------------------------------------- the house with an attic


def _shell() -> None:
    """cookies.py's house frame again, with a hatch through the bedroom ceiling, and an attic: the roof keeps its
    back slope and its ends, the front slope over the right half is cut away so the attic shows."""
    for name in ("ck_house", "ck_roof", "ck_bedroom"):
        ob = bpy.data.objects.get(name)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)
    m = bpy.data.materials
    white, wood = m["ck_cut"], m["ck_floor"]
    w = W2
    x0, x1, y0, y1 = HATCH
    slabs = [((0, D / 2, z - SL), (2 * w + 0.4, D + 0.2, SL)) for z in (0.0, UP)]
    full = (-w - 0.2, w + 0.2, -0.1, D + 0.1)
    for a, b, c, d in (
        (full[0], x0, full[2], full[3]),
        (x1, full[1], full[2], full[3]),
        (x0, x1, full[2], y0),
        (x0, x1, y1, full[3]),
    ):
        slabs.append((((a + b) / 2, (c + d) / 2, TOP - SL), (b - a, d - c, SL)))
    floors = [((0, D / 2, z), (2 * w, D, 0.03)) for z in (0.0, UP)]
    attic_floor = wood
    boards = [((-w / 2, D / 2, TOP), (w, D, 0.03))] + [(((x1 + w) / 2, D / 2, TOP), (w - x1, D, 0.03)), (((0 + x0) / 2, D / 2, TOP), (x0, D, 0.03)),
                                                      (((x0 + x1) / 2, y0 / 2, TOP), (x1 - x0, y0, 0.03)), (((x0 + x1) / 2, (y1 + D) / 2, TOP), (x1 - x0, D - y1, 0.03))]  # fmt: skip
    walls = {m["ck_wall_k"]: [], m["ck_wall_l"]: [], m["ck_wall_b"]: [], m["ck_wall_h"]: []}
    for z, right, left in ((0.0, "ck_wall_k", "ck_wall_l"), (UP, "ck_wall_b", "ck_wall_h")):
        walls[m[right]].append(((w / 2, D + 0.1, z), (w, 0.2, H)))
        walls[m[left]].append(((-w / 2, D + 0.1, z), (w, 0.2, H)))
    cut = [((sx * (w + 0.1), D / 2, z), (0.2, D + 0.2, H)) for sx in (-1, 1) for z in (0.0, UP)]
    cut += [((0, 3.4, z), (0.2, 3.2, H)) for z in (0.0, UP)] + [((0, 0.4, z), (0.2, 0.8, H)) for z in (0.0, UP)]
    cut += [((0, 1.4, z + 2.2), (0.2, 1.2, H - 2.2)) for z in (0.0, UP)]
    house = P._mesh_object(
        "ck_house", [(white, slabs + cut), (wood, floors), (attic_floor, boards), *[(mt, b) for mt, b in walls.items()]]
    )
    P._bevel(house, 0.01)
    # the roof: back slope, both ends, the front slope only over the left half
    tiles = F.tex_mat("pp_tiles", "#c0553d", "#9e4230", scale=5.0, rough=0.8, bump=0.4)
    inner = F.tex_mat("pp_rafters", "#d8b48a", "#b98f62", scale=8.0, rough=0.7, bump=0.2, kind="wave")
    xa, xb, ya, yb, yr, zb, zr = -w - 0.3, w + 0.3, -0.4, D + 0.4, D / 2, TOP, TOP + RISE
    verts = [
        (xa, ya, zb),
        (xb, ya, zb),
        (xb, yb, zb),
        (xa, yb, zb),
        (xa, yr, zr),
        (xb, yr, zr),
        (0.0, ya, zb),
        (0.0, yr, zr),
    ]
    me = bpy.data.meshes.new("pp_roof")
    me.from_pydata(verts, [], [(3, 4, 5, 2), (0, 6, 7, 4), (0, 4, 3), (1, 2, 5)])
    me.materials.append(tiles)
    roof = bpy.data.objects.new("pp_roof", me)
    bpy.context.scene.collection.objects.link(roof)
    md = roof.modifiers.new("thick", "SOLIDIFY")
    md.thickness = 0.18
    # rafters inside the back slope, so the attic reads as an attic
    rafters = []
    for x in (0.8, 2.0, 3.2, 4.4, 5.6):
        rafters.append(((x, (yr + yb) / 2 - 0.1, zb), (0.1, 0.1, RISE - 0.1)))
    P._mesh_object("pp_rafters", [(inner, rafters + [((xb / 2, yr, zr - 0.25), (xb, 0.14, 0.14))])])
    _light("pp_attic_fill", (3.0, 1.2, TOP + 1.6), 90, (1.0, 0.9, 0.8), 0.6)


def _bedroom() -> None:
    z = UP
    P._mesh_object(
        "pp_bedroom",
        [
            (_m("bed", "#6b4a2e", 0.6), [((1.6, 3.9, z), (2.2, 1.5, 0.4))]),
            (
                F.tex_mat("pp_duvet", "#ff8a3d", "#e8742b", scale=20.0, rough=0.9, bump=0.3),
                [((1.6, 3.9, z + 0.4), (2.2, 1.5, 0.12))],
            ),
            (_m("pillow", "#ffffff", 0.9), [((0.7, 3.9, z + 0.52), (0.4, 1.0, 0.16))]),
            (_m("poster", "#7e57c2", 0.8), [((1.8, D - 0.02, z + 1.6), (1.0, 0.04, 0.8))]),
            (_m("shelf", "#ffd54f", 0.7), [((4.2, D - 0.15, z + 1.9), (1.4, 0.3, 0.06))]),
        ],
    )


def _cardboard(name: str, at, size=(0.6, 0.45, 0.35)):
    card = F.tex_mat("pp_card", "#c9a06a", "#b48a55", scale=18.0, rough=0.9, bump=0.2)
    sx, sy, sz = size
    t = 0.02
    box = P._mesh_object(name, [(card, [((0, 0, 0), (sx, sy, t)), ((0, -sy / 2, 0), (sx, t, sz)), ((0, sy / 2, 0), (sx, t, sz)),
                                        ((-sx / 2, 0, 0), (t, sy, sz)), ((sx / 2, 0, 0), (t, sy, sz)),
                                        ((-sx / 2 - 0.12, 0, sz), (0.24, sy, t)), ((sx / 2 + 0.12, 0, sz), (0.24, sy, t))])])  # fmt: skip
    box.location = at
    return box


def _puppy(at, frame: int, yaw: float = 0.0):
    root, head = F.dog("pp_puppy", at, "#e0b07a")
    root.scale = (0.55, 0.55, 0.55)
    root.rotation_euler = (0, 0, yaw)
    for k in range(4):  # a happy tail
        key(
            bpy.data.objects["pp_puppy_tail"],
            "rotation_euler",
            frame + 4 * k,
            (0, 0, math.radians(25 if k % 2 else -25)),
        )
    return root, head


def _ladder(f_a: int | None, f_b: int | None) -> list:
    """A folding attic ladder from the hatch to the bedroom floor: the rails slide down, then the rungs click in."""
    wood = F.tex_mat("pp_ladder", "#d1a06a", "#b07f4c", scale=12.0, rough=0.6, bump=0.15, kind="wave")
    x0, x1, y0, y1 = HATCH
    top, bottom = Vector(((x0 + x1) / 2, y0 + 0.15, TOP - SL)), Vector(((x0 + x1) / 2, y0 - 1.2, UP))
    run = top - bottom
    angle = math.atan2(run.y, run.z)
    rails = P._mesh_object("pp_rails", [(wood, [((sx * 0.28, 0, 0), (0.06, 0.06, run.length)) for sx in (-1, 1)])])
    rails.location, rails.rotation_euler = bottom, (-angle, 0, 0)
    if f_a is not None:
        key(rails, "location", f_a, tuple(bottom + run))
        key(rails, "location", f_a + 8, tuple(bottom))
    rungs = []
    n = 8
    for i in range(n):
        p = bottom + run * ((i + 0.6) / n)
        rung = P._mesh_object(f"pp_rung{i}", [(wood, [((0, 0, 0), (0.56, 0.08, 0.04))])])
        rung.location = p
        if f_a is not None:
            f = f_a + 10 + (f_b - f_a - 10) * i // n
            key(rung, "scale", f - 1, (0.001,) * 3)
            key(rung, "scale", f + 2, (1.15, 1.15, 1.15))
            key(rung, "scale", f + 4, (1, 1, 1))
        rungs.append(rung)
    for ob in [rails, *rungs]:
        P._bevel(ob, 0.008)
    return [bottom, top]


def _den(f_in: int | None) -> None:
    """A cushion, a blanket and a little lamp in the attic corner."""
    cushion = F.tex_mat("pp_cushion", "#7cb8e8", "#5f9fd3", scale=30.0, rough=0.95, bump=0.3)
    c = W.spheres("pp_cushion", cushion, [(DEN.x, DEN.y, DEN.z + 0.09, 0.5, 0.4, 0.1)])
    blanket = _box(
        "pp_blanket",
        F.tex_mat("pp_blanket", "#f6c453", "#e2ab35", scale=25.0, rough=0.95, bump=0.3),
        DEN.x + 0.5,
        DEN.x + 1.1,
        DEN.y - 0.4,
        DEN.y + 0.3,
        TOP,
        TOP + 0.08,
    )
    P._bevel(blanket, 0.03)
    lamp = W.spheres(
        "pp_lamp", _m("lampglow", "#ffe7a3", 0.3, emit=8.0), [(DEN.x - 0.8, DEN.y + 0.3, TOP + 0.35, 0.1, 0.1, 0.12)]
    )
    W.cones(
        "pp_lampfoot",
        _m("lampfoot", "#555555", 0.4, metal=0.6),
        [(DEN.x - 0.8, DEN.y + 0.3, TOP, 0.08, 0.03, 0.26)],
        12,
    )
    glow = _light("pp_denlight", (DEN.x - 0.8, DEN.y + 0.1, TOP + 0.5), 0 if f_in is not None else 70, size=0.15)
    if f_in is not None:
        for ob, f in ((c, f_in), (blanket, f_in + 4), (lamp, f_in + 8)):
            key(ob, "scale", f - 1, (0.001,) * 3)
            key(ob, "scale", f + 3, (1.1, 1.1, 1.1))
            key(ob, "scale", f + 5, (1, 1, 1))
        glow.data.keyframe_insert("energy", frame=f_in + 8)
        glow.data.energy = 70
        glow.data.keyframe_insert("energy", frame=f_in + 11)


def _wisps(name: str, origin, f0: int, f_stop: int | None, sink=None, count: int = 7) -> None:
    """Smell: little green wisps wiggling up from the puppy; once the baking soda is down they curl into the bowl."""
    green = _m("smell", "#9ccc65", 0.6, emit=1.2)
    for k in range(count):
        ob = W.spheres(f"{name}{k}", green, [(0.06 * math.sin(i), 0, 0.09 * i, 0.03, 0.03, 0.05) for i in range(6)])
        f = f0 + 5 * k
        start = Vector(origin) + Vector((0.12 * (k % 3) - 0.12, 0, 0.1))
        key(ob, "location", f, tuple(start))
        key(ob, "scale", f - 1, (0.001,) * 3)
        key(ob, "scale", f, (1, 1, 1))
        if f_stop is not None and f > f_stop - 6 and sink is not None:
            key(ob, "location", f + 10, tuple(Vector(sink) + Vector((0, 0, 0.15))))
            key(ob, "scale", f + 10, (0.6, 0.6, 0.6))
            key(ob, "scale", f + 14, (0.001,) * 3)
        else:
            key(ob, "location", f + 20, tuple(start + Vector((0.2 * math.sin(k), 0, 1.0))))
            key(ob, "rotation_euler", f + 20, (0, 0.6 * math.sin(k), 0))
            key(ob, "scale", f + 20, (1.2, 1.2, 1.2))
            key(ob, "scale", f + 24, (0.001,) * 3)


def _detail_everyone() -> None:
    for ob in list(bpy.data.objects):
        if ob.name.endswith("_neck") and ob.type == "EMPTY":
            F.detail_person(ob.name[: -len("_neck")])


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
    _bedroom()
    S._soft()
    for ob in bpy.data.objects:
        if ob.name.startswith(("ck_kitchen", "ck_living", "ck_hall")) and ob.type == "MESH":
            P._bevel(ob, 0.012)
    x0, x1, y0, y1 = HATCH
    hx = (x0 + x1) / 2
    if stage == "hook":  # the whole house: you bring the puppy home in a box, mum is in the kitchen
        mum = C._mum((2.2, 3.6, 0), math.radians(10), f0)
        mum.reach(at(0.1), at(0.2), "R", hold=f1 - at(0.2))
        you = S._you((3.0, 2.0, UP), math.pi, f0)
        _cardboard("pp_box", (3.0, 1.35, UP))
        _puppy((3.0, 1.35, UP + 0.12), f0, math.pi)
        C._heart("pp_heart", (3.0, 1.3, UP + 1.3), at(0.4))
        cam = _camera(scene, (0.0, -16.0, 6.0), (0.4, 2.5, 4.6), 24, f0, f1, 0.18)
        S._dof(cam, you.root, 9.0)
    elif stage == "attic":  # the ladder comes down, you carry the box up and build the puppy a den
        bottom, top = _ladder(at(0.04), at(0.34))
        you = S._you((hx + 0.9, y0 - 1.6, UP), math.radians(0), f0)
        you.raise_arm(at(0.02), at(0.06), "R", hold=at(0.1) - at(0.06))
        box = _cardboard("pp_box", (0, 0, 0), (0.5, 0.38, 0.3))
        box.parent = you.root
        box.location = (0, 0.32, 0.95)
        pup, _ = _puppy((0, 0.32, 1.05), f0)
        pup.parent = you.root
        pup.scale = (0.45, 0.45, 0.45)
        you.reach(at(0.36), at(0.4), "R", hold=at(0.75) - at(0.4))
        you.reach(at(0.36), at(0.4), "L", hold=at(0.75) - at(0.4))
        key(you.root, "location", at(0.36), (hx, y0 - 1.6, UP))
        key(you.root, "location", at(0.62), (hx, y0 + 0.4, TOP - 0.05))
        key(you.root, "location", at(0.72), (DEN.x + 0.6, DEN.y - 0.4, TOP))
        _den(at(0.74))
        cam = _camera(scene, (hx - 0.4, -5.4, TOP - 0.2), (hx - 0.6, 1.6, TOP - 0.6), 22, f0, f1, 0.1)
        S._dof(cam, you.root, 7.0)
        del bottom, top
    elif stage == "smell":  # close up: it smells; a bowl of baking soda soaks the smell up
        _ladder(None, None)
        _den(None)
        _puppy((DEN.x, DEN.y, TOP + 0.15), f0, math.radians(-30))
        you = S._you((DEN.x + 1.7, DEN.y + 0.1, TOP), math.radians(120), f0)
        you.cover(at(0.08), at(0.3))
        bowl_at = (DEN.x + 0.6, DEN.y - 0.55, TOP)
        bowl = W.cones("pp_bowl", _m("bowl", "#ffffff", 0.2), [(bowl_at[0], bowl_at[1], TOP, 0.12, 0.2, 0.12)], 24)
        soda = W.spheres(
            "pp_soda",
            F.tex_mat("pp_soda", "#ffffff", "#eeeeee", scale=40.0, rough=0.9, bump=0.5),
            [(bowl_at[0], bowl_at[1], TOP + 0.12, 0.17, 0.17, 0.06)],
        )
        for ob in (bowl, soda):
            key(ob, "location", at(0.32), (0, 0, 0.6))
            key(ob, "location", at(0.4), (0, 0, 0))
        you.reach(at(0.3), at(0.36), "R", hold=at(0.45) - at(0.36))
        _wisps("pp_wisp", (DEN.x, DEN.y - 0.1, TOP + 0.3), at(0.0), at(0.42), bowl_at, count=14)
        C._heart("pp_heart", (DEN.x + 1.7, DEN.y + 0.1, TOP + 1.4), at(0.8))
        cam = _camera(scene, (DEN.x + 0.6, DEN.y - 3.0, TOP + 0.9), (DEN.x + 0.4, DEN.y, TOP + 0.45), 26, f0, f1, 0.15)
        S._dof(cam, bowl, 3.0)
    elif stage == "hair":  # close up on the sofa: a rubbed balloon pulls the dog hairs off (static electricity)
        hairs = []
        hair_mat = _m("doghair", "#d9a86c", 0.7)
        for k in range(46):
            x = SOFA.x - 1.1 + 2.2 * ((k * 0.618) % 1.0)
            y = SOFA.y - 0.35 + 0.5 * ((k * 0.37) % 1.0)
            hair = W.cones(f"pp_hair{k}", hair_mat, [(0, 0, 0, 0.006, 0.003, 0.09)], 4)
            hair.location = (x, y, 0.46)
            hair.rotation_euler = (math.radians(80), 0, k * 0.7)
            hairs.append(hair)
        you = S._you((SOFA.x - 1.5, SOFA.y - 1.3, 0), math.radians(-35), f0)
        balloon = W.spheres("pp_balloon", _m("balloon", "#e53935", 0.25), [(0, 0, 0, 0.2, 0.2, 0.24)])
        W.cones("pp_knot", _m("balloon", "#e53935", 0.25), [(0, 0, -0.3, 0.03, 0.0, 0.08)], 8).parent = balloon
        head = Vector((SOFA.x - 1.5, SOFA.y - 1.3, 1.35))
        for k in range(6):  # rub it on your hair
            f = at(0.08) + 4 * k
            key(balloon, "location", f, tuple(head + Vector((0.18 if k % 2 else -0.18, 0.05, 0.15))))
        you.raise_arm(at(0.06), at(0.1), "R", hold=at(0.32) - at(0.1))
        sparks = W.spheres(
            "pp_sparks",
            _m("spark", "#fff59d", 0.3, emit=6.0),
            [(0.25 * math.cos(a), 0.0, 0.25 * math.sin(a), 0.02, 0.02, 0.02) for a in range(8)],
        )
        sparks.parent = balloon
        key(sparks, "scale", at(0.08), (0.001,) * 3)
        key(sparks, "scale", at(0.1), (1, 1, 1))
        key(sparks, "scale", at(0.34), (1, 1, 1))
        key(sparks, "scale", at(0.36), (0.001,) * 3)
        a, b = Vector((SOFA.x - 1.2, SOFA.y - 0.1, 0.78)), Vector((SOFA.x + 1.2, SOFA.y - 0.1, 0.78))
        fa, fb = at(0.4), at(0.85)
        key(balloon, "location", at(0.34), tuple(a + Vector((0, 0, 0.3))))
        key(balloon, "location", fa, tuple(a))
        key(balloon, "location", fb, tuple(b))
        set_interpolation(balloon, "LINEAR", "location")
        you.reach(at(0.36), at(0.4), "R", hold=fb - at(0.4))
        for k, hair in enumerate(hairs):
            frac = (hair.location.x - a.x) / (b.x - a.x)
            f = int(fa + (fb - fa) * min(1.0, max(0.0, frac)))
            off = Vector((0.2 * math.cos(k), -0.18 + 0.02 * (k % 4), 0.2 * math.sin(k)))
            key(hair, "location", f - 2, tuple(hair.location))
            ball_f = a.lerp(b, min(1.0, max(0.0, (f + 3 - fa) / (fb - fa))))
            key(hair, "location", f + 3, tuple(ball_f + off))
            key(hair, "location", fb, tuple(b + off))
            key(hair, "location", f1, tuple(b + off))
            key(hair, "rotation_euler", f + 3, (math.radians(20), k * 0.4, k * 0.9))
        cam = _camera(scene, (SOFA.x + 0.3, SOFA.y - 3.4, 1.25), (SOFA.x, SOFA.y - 0.2, 0.7), 26, f0, f1, 0.12)
        S._dof(cam, balloon, 3.0)
    elif stage == "pulley":  # mum comes up the ladder: a pulley lifts the basket into the roof
        _ladder(None, None)
        _den(None)
        wheel_at = Vector((DEN.x, D / 2 - 0.15, TOP + RISE - 0.45))
        wheel = W.cones("pp_wheel", _m("wheel", "#8d6e63", 0.5), [(0, 0, -0.03, 0.16, 0.16, 0.06)], 24)
        wheel.location, wheel.rotation_euler = wheel_at, (math.radians(90), 0, 0)
        basket = W.cones(
            "pp_basket",
            F.tex_mat("pp_wicker", "#c8a165", "#a8803f", scale=50.0, rough=0.9, bump=0.5),
            [(0, 0, 0, 0.26, 0.32, 0.28)],
            20,
        )
        low, high = Vector((DEN.x, DEN.y, TOP + 0.02)), Vector((DEN.x, DEN.y, wheel_at.z - 0.75))
        key(basket, "location", at(0.12), tuple(low))
        key(basket, "location", at(0.42), tuple(high))
        pup, _ = _puppy((0, 0, 0.12), f0, math.radians(-20))
        pup.parent = basket
        rope = W.cones("pp_rope", _m("rope", "#e8d9b5", 0.8), [(0, 0, 0, 0.012, 0.012, 1.0)], 6)
        rope.location = (DEN.x, DEN.y, TOP + 0.3)
        key(rope, "location", at(0.12), (DEN.x, DEN.y, TOP + 0.3))
        key(rope, "scale", at(0.12), (1, 1, wheel_at.z - TOP - 0.3))
        key(rope, "location", at(0.42), (DEN.x, DEN.y, high.z + 0.28))
        key(rope, "scale", at(0.42), (1, 1, wheel_at.z - high.z - 0.28))
        pull = W.cones("pp_pull", _m("rope", "#e8d9b5", 0.8), [(0, 0, 0, 0.012, 0.012, 1.0)], 6)
        pull.location, pull.scale = (DEN.x + 0.3, DEN.y, TOP + 0.9), (1, 1, wheel_at.z - TOP - 0.9)
        you = S._you((DEN.x + 0.45, DEN.y - 0.2, TOP), math.radians(-90), f0)
        for f in range(at(0.12), at(0.42), 6):
            you.raise_arm(f, f + 3, "R", hold=1)
        mum = C._mum((hx, y0 - 1.0, UP), 0.0, f0)
        key(mum.root, "location", at(0.4), (hx, y0 - 1.0, UP))
        key(mum.root, "location", at(0.55), (hx, y0 + 0.5, TOP - 1.25))
        key(mum.root, "location", at(0.82), (hx, y0 + 0.5, TOP - 1.25))
        key(mum.root, "location", at(0.95), (hx, y0 - 1.0, UP))
        mum.look_at(at(0.56), (DEN.x, DEN.y, TOP + 0.4))
        C._bubble("pp_b_mum", (hx, y0 + 0.5, TOP + 0.75), "?", at(0.62), "#7b52c9")
        cam = _camera(scene, (hx - 0.6, -5.0, TOP + 0.6), (hx - 0.8, 1.6, TOP + 0.5), 22, f0, f1, 0.1)
        S._dof(cam, mum.root, 8.0)
    else:  # "family": they find out… and the puppy stays: everybody on the sofa
        mum = C._mum((SOFA.x - 0.8, SOFA.y - 0.25, 0), math.pi, f0)
        dad = build_character("dad", DAD, (SOFA.x + 0.8, SOFA.y - 0.25, 0), hat=False)
        dad.set_yaw(f0, math.pi, turn_frames=0)
        you = S._you((SOFA.x, SOFA.y - 1.0, 0), math.pi, f0)
        for person in (mum, dad):
            C._sit(person, f0, 0.45)
        _puppy((SOFA.x, SOFA.y - 1.45, 0), f0, math.pi)
        mum.reach(at(0.3), at(0.38), "L", hold=f1 - at(0.38))
        you.wave(at(0.5), at(0.8))
        C._heart("pp_heart_a", (SOFA.x - 0.8, SOFA.y - 0.3, 1.9), at(0.35))
        C._heart("pp_heart_b", (SOFA.x + 0.8, SOFA.y - 0.3, 1.9), at(0.45))
        C._heart("pp_heart_c", (SOFA.x, SOFA.y - 1.0, 1.5), at(0.55))
        cam = _camera(scene, (SOFA.x + 0.4, -6.5, 1.8), (SOFA.x, SOFA.y - 0.6, 0.9), 26, f0, f1, 0.2)
        S._dof(cam, you.root, 6.0)
    _detail_everyone()
    del fps
