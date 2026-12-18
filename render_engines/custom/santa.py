"""'¿Qué pasaría si intentaras PILLAR a Papá Noel en Nochebuena?' (Dec 18, the second story in the cut-open
house look the owner asked for: one plan after another, each a little smarter; the story and the plans are our
own). Christmas Eve, the same doll's house as cookies.py with a fireplace, a tree and snow:
  the snowy house at night, you in your bedroom: tonight you'll see him (hook) -> plan A: wait behind the sofa...
  and fall asleep -> plan B: dig a secret tunnel from your bedroom down to the living room -> slide down it ->
  plan C: a bell on the chimney as an alarm... it rings: it's the cat -> plan D: a trail of cookie crumbs to
  follow his steps -> at last Santa comes down the chimney and you see him from the tunnel -> but mum and dad catch
  YOU -> in the morning a present waits at the end of your tunnel: "¡Buen intento!" (loop to the wide house).
params: stage (one of STAGES). Kid-safe: no fire in the fireplace, nobody gets hurt.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key
from render_engines.core.colors import hex_to_linear
from render_engines.custom import cookies as C
from render_engines.custom import parts as P
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera

STAGES = ("hook", "sleep", "dig", "slide", "bell", "crumbs", "santa", "caught", "morning")

UP, D, W2 = C.UP, C.D, C.W2
FP = Vector((-4.4, 4.5, 0.0))  # the fireplace (centre of its base)
TREE = Vector((-1.4, 3.9, 0.0))
SOFA = Vector((-3.3, 2.5, 0.0))  # the sofa faces the fireplace, its back to us
TOP = Vector((1.3, 1.4, UP))  # the tunnel: from your bedroom floor...
BOT = Vector((-0.9, 1.4, 0.0))  # ...down to the living room
BELL = Vector((-3.75, 4.45, 1.36))
SANTA_COLOURS = {"body": "#d32f2f", "accent": "#c62828", "hair": "#f5f5f5", "legs": "#c62828", "boots": "#1b1b1b"}
DAD_COLOURS = {"body": "#2e7d6b", "accent": "#1f3b4d", "hair": "#3b2a1a"}


def _m(name: str, colour: str, rough: float = 0.7, emit: float = 0.0, metal: float = 0.0):
    return P.mat(f"sn_{name}", colour, rough, emit=emit, metal=metal)


def _drop(prefix: str) -> None:
    for ob in list(bpy.data.objects):
        if ob.name.startswith(prefix):
            bpy.data.objects.remove(ob, do_unlink=True)


# ---------------------------------------------------------------- the house at Christmas


def _house(night: bool) -> None:
    C._house()
    for prefix in ("ck_jar", "ck_living", "ck_hall", "w_ground"):
        _drop(prefix)
    P._mesh_object("sn_snow", [(_m("snow", "#eef4fb", 0.9), [((0, 0, -0.12), (6000, 6000, 0.1))])])
    W._gable("sn_roofsnow", 0.0, D / 2, 2 * W2 - 0.2, D - 0.6, 2 * UP - C.SLAB + 0.1, 2.2, "#f4f8ff")
    brick, soot = _m("brick", "#b5533c", 0.9), _m("soot", "#1c1714", 1.0)
    P._mesh_object(
        "sn_stack",
        [(brick, [((FP.x, 3.2, 2 * UP), (0.9, 0.9, 2.6))]), (soot, [((FP.x, 3.2, 2 * UP + 2.6), (0.6, 0.6, 0.02))])],
    )
    _living(brick, soot)
    _parents_room()
    _tunnel_shell()
    if not night:
        return
    for k in range(40):  # falling snow outside the house, in front of it
        x, z = -9 + (k * 7.3) % 18, (k * 3.7) % 12
        W.spheres(f"sn_flake{k}", _m("flake", "#ffffff", 0.5, emit=1.5), [(x, -2.5 - (k % 5), z, 0.05, 0.05, 0.05)])


def _living(brick, soot) -> None:
    sofa, cushion = _m("sofa", "#3d6fb6", 0.8), _m("cushion", "#f2b541", 0.8)
    x, y = SOFA.x, SOFA.y
    P._mesh_object(
        "sn_living",
        [
            # the fireplace: open at the front (you can see inside), a mantel, and the flue up the back wall
            (brick, [((FP.x - 0.8, FP.y, 0), (0.3, 0.7, 1.3)), ((FP.x + 0.8, FP.y, 0), (0.3, 0.7, 1.3)),
                     ((FP.x, FP.y, 1.0), (1.9, 0.7, 0.3)),
                     ((FP.x - 0.55, FP.y + 0.1, 1.3), (0.15, 0.5, 2 * UP - 1.3)),
                     ((FP.x + 0.55, FP.y + 0.1, 1.3), (0.15, 0.5, 2 * UP - 1.3))]),
            (soot, [((FP.x, FP.y + 0.33, 0), (1.3, 0.05, 2 * UP)), ((FP.x, FP.y, 0.0), (1.3, 0.7, 0.03))]),
            (_m("mantel", "#6d4c35", 0.6), [((FP.x, FP.y - 0.05, 1.3), (2.2, 0.8, 0.08))]),
            (_m("stocking", "#e53935", 0.8), [((FP.x - 0.6, FP.y - 0.42, 0.85), (0.22, 0.06, 0.42)),
                                              ((FP.x + 0.6, FP.y - 0.42, 0.85), (0.22, 0.06, 0.42))]),
            (_m("cuff", "#ffffff", 0.9), [((FP.x - 0.6, FP.y - 0.43, 1.18), (0.26, 0.07, 0.1)),
                                          ((FP.x + 0.6, FP.y - 0.43, 1.18), (0.26, 0.07, 0.1))]),
            # the sofa, facing the fireplace with its back to us
            (sofa, [((x, y - 0.45, 0), (2.4, 0.35, 1.0)), ((x, y, 0), (2.4, 1.0, 0.45)),
                    ((x - 1.3, y, 0), (0.3, 1.0, 0.7)), ((x + 1.3, y, 0), (0.3, 1.0, 0.7))]),
            (cushion, [((x - 0.7, y - 0.2, 0.45), (0.5, 0.15, 0.45)), ((x + 0.7, y - 0.2, 0.45), (0.5, 0.15, 0.45))]),
            (_m("rug", "#2e7d32", 1.0), [((-2.6, 3.3, 0.03), (3.4, 1.8, 0.02))]),
        ],
    )  # fmt: skip
    green, trunk = _m("tree", "#2e7d32", 0.8), _m("trunk", "#6d4c35", 0.8)
    W.cones("sn_tree", green, [(TREE.x, TREE.y, 0.35 + 0.55 * k, 0.75 - 0.18 * k, 0.05, 0.9) for k in range(4)], 16)
    W.cones("sn_trunk", trunk, [(TREE.x, TREE.y, 0.0, 0.12, 0.12, 0.4)], 12)
    W.spheres("sn_star", _m("star", "#ffd54f", 0.3, emit=6.0), [(TREE.x, TREE.y, 2.62, 0.14, 0.14, 0.14)])
    bulbs = ("#ff5252", "#40c4ff", "#ffd740", "#69f0ae")
    for k in range(16):
        level, a = k // 4, math.radians(k * 97)
        r = 0.6 - 0.15 * level
        W.spheres(
            f"sn_bulb{k}",
            _m(f"bulb{k % 4}", bulbs[k % 4], 0.3, emit=5.0),
            [(TREE.x + r * math.cos(a), TREE.y + r * math.sin(a) - 0.05, 0.6 + 0.55 * level, 0.05, 0.05, 0.05)],
        )
    _presents("sn_under", [(TREE.x - 0.5, TREE.y - 0.6), (TREE.x + 0.45, TREE.y - 0.55)])
    bell = W.cones("sn_bell", _m("bell", "#f9a825", 0.25, emit=0.6, metal=1.0), [(0, 0, 0, 0.11, 0.03, 0.16)], 20)
    bell.location = BELL
    bell.name = "sn_bell"


def _presents(name: str, spots, colours=("#e53935", "#1e88e5", "#8e24aa")) -> list:
    out = []
    for k, (x, y) in enumerate(spots):
        s = 0.42 - 0.06 * (k % 2)
        ob = P._mesh_object(
            f"{name}{k}",
            [(_m(f"gift{k % 3}", colours[k % 3], 0.6), [((0, 0, 0), (s, s, s))]),
             (_m("ribbon", "#ffd54f", 0.4), [((0, 0, 0), (0.07, s + 0.01, s + 0.01)),
                                             ((0, 0, 0), (s + 0.01, 0.07, s + 0.01))])],
        )  # fmt: skip
        ob.location = (x, y, 0)
        out.append(ob)
    return out


def _parents_room() -> None:
    z = UP
    P._mesh_object(
        "sn_parents",
        [
            (_m("pbed", "#5d4037", 0.6), [((-2.4, 3.9, z), (2.4, 1.6, 0.4))]),
            (_m("pduvet", "#7986cb", 0.8), [((-2.4, 3.9, z + 0.4), (2.4, 1.6, 0.12))]),
            (_m("ppillow", "#ffffff", 0.9), [((-3.4, 3.9, z + 0.52), (0.4, 1.2, 0.16))]),
            (_m("garland", "#43a047", 0.8, emit=0.3), [((-3.0, D - 0.05, z + 2.4), (5.4, 0.08, 0.14))]),
        ],
    )


def _soft() -> None:
    """The soft 3D look of the owner's reference (no outlines, see cinematic/__init__): a wooden plank floor,
    skirting boards and warm, brighter rooms."""
    floor = bpy.data.materials.get("ck_floor")
    if floor:
        nt = floor.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        coord, brick = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexBrick")
        brick.offset = 0.5
        for name, value in (("Scale", 1.0), ("Mortar Size", 0.006), ("Brick Width", 1.4), ("Row Height", 0.2)):
            brick.inputs[name].default_value = value
        brick.inputs["Color1"].default_value = hex_to_linear("#c99462")
        brick.inputs["Color2"].default_value = hex_to_linear("#b07c4a")
        brick.inputs["Mortar"].default_value = hex_to_linear("#6e4a2c")
        nt.links.new(coord.outputs["Object"], brick.inputs["Vector"])
        nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.4
    skirting = _m("skirting", "#ffffff", 0.5)
    P._mesh_object(
        "sn_skirting",
        [
            (
                skirting,
                [((sx * W2 / 2, D - 0.03, z), (W2 - 0.2, 0.06, 0.12)) for sx in (-1, 1) for z in (0.03, UP + 0.03)],
            )
        ],
    )
    for ob in bpy.data.objects:  # without the toon look's flat glow the rooms need real light
        if ob.name.startswith("ck_room_light"):
            ob.data.energy *= 1.2
        elif ob.name.startswith("ck_fill"):
            ob.data.energy *= 0.8


def _dof(cam, focus, fstop: float = 3.5) -> None:
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = focus
    cam.data.dof.aperture_fstop = fstop


def _clods(tip_at, base: Vector, f_a: int, f_b: int, count: int = 24) -> None:
    """Dirt flying out of the hole while you dig fast, landing in a pile beside you."""
    dirt = _m("clod", "#7a5534", 0.95)
    for k in range(count):
        f = f_a + (f_b - f_a) * k // count
        start = tip_at(f)
        land = base + Vector(((k % 5) * 0.08 - 0.16, (k % 3) * 0.08 - 0.08, 0.05 + 0.02 * (k % 4)))
        ob = W.spheres(f"sn_clod{k}", dirt, [(0, 0, 0, 0.07, 0.06, 0.05)])
        mid = start.lerp(land, 0.5) + Vector((0, 0, 0.9))
        key(ob, "scale", max(1, f - 1), (0.001, 0.001, 0.001))
        key(ob, "scale", f, (1, 1, 1))
        key(ob, "location", f, tuple(start))
        key(ob, "location", f + 4, tuple(mid))
        key(ob, "location", f + 8, tuple(land))
    pile = W.cones("sn_pile", dirt, [(0, 0, 0, 0.45, 0.1, 0.35)], 16)
    pile.location = base
    key(pile, "scale", f_a, (0.2, 0.2, 0.05))
    key(pile, "scale", f_b + 8, (1, 1, 1))


# ---------------------------------------------------------------- the secret tunnel


def _tunnel_angle() -> float:
    d = BOT - TOP
    return math.atan2(-d.x, -d.z)  # rotation about Y that points local -Z down the tunnel


def _tunnel_shell() -> None:
    """Holes on both floors; the tunnel itself is built per scene (it grows while you dig)."""
    hole = _m("hole", "#120d0a", 1.0)
    P._mesh_object("sn_holes", [(hole, [((TOP.x + 0.15, TOP.y, TOP.z + 0.02), (0.9, 0.9, 0.02))])])


def _tunnel(grow=None):
    """An open channel (a back wall, a floor and a roof, open towards us) from TOP to BOT. grow=(f_a, f_b)."""
    length = (BOT - TOP).length + 0.6
    dirt, back = _m("dirt", "#a0764f", 0.95), _m("dirtback", "#0d0906", 1.0)
    ob = P._mesh_object(
        "sn_tunnel",
        [
            (back, [((0, 0.6, -length), (1.4, 0.1, length))]),
            (dirt, [((0.8, 0.35, -length), (0.4, 0.5, length)), ((-0.8, 0.35, -length), (0.4, 0.5, length))]),
        ],
    )
    root = P._empty("sn_tunnel_root", tuple(TOP + Vector((0, 0, -0.3))))
    root.rotation_euler = (0, _tunnel_angle(), 0)
    ob.parent = root
    if grow:
        key(root, "scale", grow[0], (1, 1, 0.02))
        key(root, "scale", grow[1], (1, 1, 1))
    return root


def _on_tunnel(t: float) -> Vector:
    return TOP.lerp(BOT, t) + Vector((0, 0.1, 0.0))


# ---------------------------------------------------------------- people, the cat and little extras


def _you(location, yaw: float, frame: int, scale: float = 0.78):
    you = build_character("hero", C.HERO_COLOURS, tuple(location), hat=False, scale=scale)
    you.set_yaw(frame, yaw, turn_frames=0)
    return you


def _santa(location, yaw: float, frame: int):
    santa = build_character("santa", SANTA_COLOURS, tuple(location), hat=True)
    santa.set_yaw(frame, yaw, turn_frames=0)
    white, belt = _m("beard", "#fafafa", 0.9), _m("belt", "#1b1b1b", 0.5)
    beard = W.spheres("santa_beard", white, [(0, 0.1, 0.07, 0.15, 0.09, 0.15)])
    pom = W.spheres("santa_pom", white, [(0, -0.12, 0.78, 0.06, 0.06, 0.06)])
    for ob in (beard, pom):
        ob.parent = santa.neck
    band = W.cones("santa_belt", belt, [(0, 0, 0.3, 0.225, 0.225, 0.08)], 24)
    band.parent = santa.neck.parent
    sack = W.spheres("santa_sack", _m("sack", "#8d6e63", 0.9), [(0, -0.35, 0.45, 0.32, 0.25, 0.38)])
    sack.parent = santa.neck.parent
    return santa


def _cat(at, frame: int, jump: int | None = None):
    fur, ear = _m("cat", "#f39c3d", 0.8), _m("cat_ear", "#e07b1f", 0.8)
    root = P._empty("sn_cat", tuple(at))
    parts = [
        W.spheres("sn_cat_body", fur, [(0, 0, 0.16, 0.12, 0.22, 0.12)]),
        W.spheres("sn_cat_head", fur, [(0, -0.24, 0.3, 0.11, 0.1, 0.1)]),
        W.cones("sn_cat_ears", ear, [(-0.06, -0.24, 0.37, 0.04, 0.0, 0.08), (0.06, -0.24, 0.37, 0.04, 0.0, 0.08)], 8),
        W.cones("sn_cat_tail", fur, [(0, 0.22, 0.16, 0.03, 0.02, 0.3)], 8),
        W.spheres("sn_cat_eyes", _m("cat_eye", "#1b1b1b", 0.2), [(-0.04, -0.33, 0.32, 0.018, 0.01, 0.025),
                                                                  (0.04, -0.33, 0.32, 0.018, 0.01, 0.025)]),
    ]  # fmt: skip
    for ob in parts:
        ob.parent = root
    if jump:
        key(root, "location", jump, tuple(at))
        key(root, "location", jump + 6, (at[0] + 0.3, at[1], at[2] + 0.35))
        key(root, "location", jump + 12, (BELL.x, BELL.y + 0.05, BELL.z))
    return root


def _text(name: str, at, body: str, size: float, colour: str, frame: int | None = None):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body, curve.size, curve.align_x, curve.align_y, curve.extrude = body, size, "CENTER", "CENTER", 0.01
    ob = bpy.data.objects.new(name, curve)
    ob.data.materials.append(_m(f"txt_{colour[1:]}", colour, 0.5))
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location = tuple(at)
    bpy.context.scene.collection.objects.link(ob)
    if frame:
        key(ob, "scale", max(1, frame - 1), (0.001, 0.001, 0.001))
        key(ob, "scale", frame + 5, (1.15, 1.15, 1.15))
        key(ob, "scale", frame + 8, (1, 1, 1))
    return ob


def _crumbs(start: Vector, end: Vector, f_a: int, f_b: int, count: int = 12) -> None:
    dough = C._cookie_mat()[0]
    for k in range(count):
        p = start.lerp(end, k / (count - 1))
        ob = W.cones(f"sn_crumb{k}", dough, [(0, 0, 0, 0.08, 0.07, 0.035)], 8)
        ob.location = (p.x + (0.08 if k % 2 else -0.08), p.y, 0.04)
        f = f_a + (f_b - f_a) * k // (count - 1)
        key(ob, "scale", max(1, f - 1), (0.001, 0.001, 0.001))
        key(ob, "scale", f + 3, (1, 1, 1))


def _spade(person, side: str = "R"):
    hand = person.arms[side]
    handle = W.cones("sn_spade", _m("handle", "#8d6e63", 0.6), [(0, 0, -0.9, 0.025, 0.025, 0.8)], 8)
    blade = P._mesh_object("sn_blade", [(_m("blade", "#9e9e9e", 0.3, metal=1.0), [((0, 0, -1.1), (0.2, 0.04, 0.22))])])
    for ob in (handle, blade):
        ob.parent = hand


# ---------------------------------------------------------------- the scenes


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage", "hook")
    stage = stage if stage in STAGES else "hook"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = ctx.fps

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    night = stage != "morning"
    if night:
        W.sky(scene, "#2a3a78", "#070b22", sun=0.25, sun_dir=(30, -35))
    else:
        W.sky(scene, "#fff1d6", "#8fc3ff", sun=2.4, sun_dir=(55, -35))
    _house(night)
    _soft()
    if stage not in ("hook", "sleep"):
        _tunnel((at(0.1), at(0.85)) if stage == "dig" else None)

    lcam = ((-2.6, -6.2, 3.4), (-2.6, 2.6, 3.2))  # the living room with the parents' room above, floor to roof
    rcam = ((1.6, -6.4, 3.6), (1.6, 2.5, 3.4))  # your bedroom above the kitchen, and the tunnel
    if stage == "hook":  # the snowy house at night; in your bedroom you look at the chimney: tonight you'll see him
        you = _you((2.4, 2.4, UP), math.radians(-150), f0)
        you.look_at(at(0.2), (FP.x, 3.2, 2 * UP + 2.0), 10)
        C._bubble("sn_b_hook", (2.4, 2.3, UP + 1.95), "!", at(0.4), "#e53935")
        cam = _camera(scene, (0.0, -14.5, 7.8), (0.0, 2.5, 4.4), 24, f0, f1, 0.12)
        del cam
    elif stage == "sleep":  # plan A: wait behind the sofa... and you fall asleep
        you = _you((SOFA.x, SOFA.y - 1.25, 0), math.pi, f0)
        C._sit(you, f0, 0.0)
        C._bubble("sn_b_zzz", (SOFA.x + 0.2, SOFA.y - 1.35, 1.05), "Zzz", at(0.45), "#3d6fb6")
        _camera(scene, (-2.9, -4.4, 2.1), (-3.1, 3.0, 1.2), 26, f0, f1, 0.12)
    elif stage == "dig":  # plan B: a secret tunnel from your bedroom down to the living room
        you = _you((TOP.x + 0.85, TOP.y - 0.1, UP), math.radians(115), f0)
        _spade(you)
        for f in range(at(0.05), at(0.85), 6):  # fast, like a little machine
            you.raise_arm(f, f + 3, "R", hold=1)
        length = (BOT - TOP).length

        def tip(f: int) -> Vector:
            s = max(0.0, min(1.0, (f - at(0.1)) / max(1, at(0.85) - at(0.1))))
            return TOP.lerp(BOT, min(s, 0.25)) + Vector((0, 0, 0.15))  # from the hole you see the dirt fly up

        del length
        _clods(tip, TOP + Vector((1.5, -0.2, 0.0)), at(0.08), at(0.85))
        cam = _camera(scene, (2.0, -4.4, UP + 1.4), (1.0, 1.8, UP - 0.7), 24, f0, f1, 0.05)
        _dof(cam, you.root)
    elif stage == "slide":  # down the tunnel, whee!
        you = _you(_on_tunnel(0.0), math.pi, f0)
        tilt = -_tunnel_angle()
        key(you.root, "rotation_euler", f0, (0, tilt, math.pi))
        key(you.root, "location", at(0.1), tuple(_on_tunnel(0.0)))
        key(you.root, "location", at(0.65), tuple(_on_tunnel(1.0)))
        key(you.root, "rotation_euler", at(0.65), (0, tilt, math.pi))
        key(you.root, "rotation_euler", at(0.72), (0, 0, math.pi))
        key(you.root, "location", at(0.72), tuple(BOT + Vector((-0.5, -0.2, 0))))
        you.raise_arm(at(0.75), at(0.8), "R", hold=f1 - at(0.8))
        _camera(scene, (0.2, -6.6, 3.0), (0.2, 2.0, 2.2), 24, f0, f1, 0.05)
    elif stage == "bell":  # plan C: a bell on the chimney as an alarm... it rings: it's the cat!
        you = _you(BOT + Vector((-0.4, -0.3, 0)), math.radians(150), f0)
        cat = _cat((-5.2, 3.6, 0.0), f0, jump=at(0.35))
        bell = bpy.data.objects["sn_bell"]
        for k, f in enumerate(range(at(0.5), at(0.8), 3)):
            key(bell, "rotation_euler", f, (0, math.radians(18 * (1 if k % 2 else -1)), 0))
        you.look_at(at(0.5), tuple(BELL), 6)
        C._bubble("sn_b_bell", tuple(BOT + Vector((-0.4, -0.4, 1.95))), "!", at(0.52), "#e53935")
        _text("sn_miau", (BELL.x + 0.1, BELL.y - 0.4, BELL.z + 0.75), "¡MIAU!", 0.32, "#f39c3d", at(0.7))
        del cat
        _camera(scene, (-2.9, -4.6, 2.2), (-2.9, 3.0, 1.4), 24, f0, f1, 0.1)
    elif stage == "crumbs":  # plan D: a trail of cookie crumbs to follow his steps
        a, b = Vector((-5.2, 1.4, 0)), Vector((-1.4, 1.3, 0))
        you = _you(a, math.radians(-90), f0)
        you.walk(at(0.05), at(0.8), (a.x, a.y), (b.x, b.y), fps)
        you.reach(at(0.05), at(0.12), "R", hold=at(0.8) - at(0.12))
        _crumbs(a, b, at(0.1), at(0.8))
        _camera(scene, (-2.9, -4.6, 2.2), (-2.9, 3.0, 1.2), 24, f0, f1, 0.1)
    elif stage == "santa":  # at last he comes down the chimney... and you see him from the tunnel!
        _crumbs(Vector((-5.2, 1.4, 0)), Vector((-1.4, 1.3, 0)), f0, f0 + 1)
        santa = _santa((FP.x, FP.y - 0.05, UP + 1.0), math.pi, f0)
        key(santa.root, "location", at(0.05), (FP.x, FP.y - 0.05, UP + 1.0))
        key(santa.root, "location", at(0.35), (FP.x, FP.y - 0.05, 0.0))
        santa.walk(at(0.4), at(0.72), (FP.x, FP.y - 0.05), (TREE.x - 0.6, TREE.y - 0.95), fps)
        santa.reach(at(0.74), at(0.8), "L", hold=f1 - at(0.8))
        gift = _presents("sn_new", [(TREE.x - 0.1, TREE.y - 0.95)], ("#43a047",))[0]
        key(gift, "scale", at(0.8), (0.001, 0.001, 0.001))
        key(gift, "scale", at(0.86), (1, 1, 1))
        you = _you(BOT + Vector((-0.2, -0.1, -0.55)), math.radians(170), f0)
        you.look_at(at(0.4), (FP.x, FP.y, 1.0), 8)
        C._bubble("sn_b_santa", tuple(BOT + Vector((-0.7, -0.9, 1.3))), "!", at(0.45), "#e53935")
        _camera(scene, (-2.5, -6.6, 3.0), (-2.5, 2.6, 2.4), 24, f0, f1, 0.06)
    elif stage == "caught":  # but mum and dad catch YOU in the tunnel
        _presents("sn_new", [(TREE.x - 0.1, TREE.y - 0.95)], ("#43a047",))
        you = _you(BOT + Vector((0.1, -1.0, 0)), math.radians(200), f0)
        mum = C._mum((-5.6, 1.6, 0), math.radians(-90), f0)
        dad = build_character("papa", DAD_COLOURS, (-5.9, 2.3, 0), hat=False)
        dad.set_yaw(f0, math.radians(-90), turn_frames=0)
        mum.walk(at(0.05), at(0.45), (-5.6, 1.6), (-2.0, 1.3), fps)
        dad.walk(at(0.1), at(0.5), (-5.9, 2.3), (-3.0, 2.0), fps)
        C._bubble("sn_b_mum", (-1.9, 1.2, 2.25), "!", at(0.5), "#e53935")
        C._bubble("sn_b_dad", (-3.1, 1.9, 2.35), "?", at(0.55))
        you.wave(at(0.6), f1)
        _camera(scene, (-2.2, -5.6, 2.4), (-2.2, 2.6, 1.5), 24, f0, f1, 0.1)
    else:  # "morning": a present at the end of your tunnel: "¡Buen intento!", then the whole house again
        gift = _presents("sn_new", [(BOT.x - 0.3, BOT.y - 0.3)], ("#43a047",))[0]
        _presents("sn_more", [(TREE.x - 0.1, TREE.y - 0.95)], ("#ff7043",))
        note = _text(
            "sn_note", (gift.location.x, gift.location.y - 0.25, 0.75), "¡Buen intento!", 0.16, "#c62828", at(0.15)
        )
        del note
        you = _you(BOT + Vector((0.6, -0.4, 0)), math.radians(-150), f0)
        you.reach(at(0.25), at(0.35), "R", hold=at(0.6) - at(0.35))
        C._heart("sn_heart", (BOT.x + 0.5, BOT.y - 0.5, 1.6), at(0.45))
        cam = _camera(scene, (-0.6, -4.6, 1.8), (-0.6, 2.0, 0.9), 24, f0, f1, 0.0)
        key(cam, "location", at(0.6), (-0.6, -4.6, 1.8))
        key(cam, "location", f1, (0.0, -14.5, 7.8))
    del lcam, rcam
    cam = scene.camera
    if cam is not None and not cam.data.dof.use_dof:
        hero = bpy.data.objects.get("hero_root") or bpy.data.objects.get("santa_root")
        if hero is not None:
            _dof(cam, hero, 4.0)
