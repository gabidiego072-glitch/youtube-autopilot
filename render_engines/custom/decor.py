# ruff: noqa: E501
"""Set dressing for the cut-open house of cookies.py (Dec 19, the owner: "añade más elementos a la casa"): many more
things in every room, a dressed garden behind the cut and an interesting soil face (strata, stones, roots, worms, a
fossil, a bottle, a buried chest, crystals, a mole). Opt-in: modules that call these change, nothing else does.

  house(skip=())                   kitchen, living room, bedroom and upstairs hall/bathroom extras; `skip` takes room
                                   names ("kitchen", "living", "bedroom", "hall") or item keys (see HOUSE_ITEMS)
  garden(x0, x1, skip_x=())        fence, tree, flower beds, bushes, stepping stones, mailbox, shed, swing, washing
                                   line; nothing taller than 0.3 m in front (y < 2) inside the skip_x ranges
  underground(x0, x1, z0, z1, y_face, avoid=())  things in the cut soil face, never inside the avoid rects

Every function is idempotent (a second call does nothing) and merges its geometry into a few objects (named dc_*).
The front 1.2 m of every room is left clear for cameras and people, and the kitchen floor where hideout.py digs
(x 3.7-5.5, y 0-1.3) stays empty.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from render_engines.core.blender.animation import key
from render_engines.custom import finish as F
from render_engines.custom import parts as P

W2, D, H, SLAB = 6.0, 5.0, 3.4, 0.25  # as cookies.py: half width, depth, storey height, floor thickness
UP = H + SLAB
HOUSE_ITEMS = (
    "window_k", "clock", "spice_shelf", "counter", "oven", "rail", "fridge_art", "fridge_plant", "fruit", "chairs",
    "pendant", "mat_k", "plant_k", "cupboard_top",
    "tv", "bookshelf", "pictures_l", "cushions", "toys_l", "coffee_table", "side_table", "teddy",
    "window_b", "posters", "desk", "toy_box", "rug_b", "shelf_toys", "plush",
    "tiles", "duck", "basin", "hall_table", "coat_rack", "plant_h", "bath_mat",
)  # fmt: skip


def _m(name: str, colour: str, rough: float = 0.6, emit: float = 0.0, metal: float = 0.0):
    return P.mat(f"dc_{name}", colour, rough, emit=emit, metal=metal)


def _t(name: str, c1: str, c2: str, scale: float = 6.0, rough: float = 0.8, bump: float = 0.2, kind: str = "noise"):
    return F.tex_mat(f"dc_{name}", c1, c2, scale=scale, rough=rough, bump=bump, kind=kind)


def _wood():
    return _t("wood", "#c99a66", "#a8774a", scale=9.0, rough=0.55, bump=0.12, kind="wave")


def _glass(name: str, tint: str):
    m = bpy.data.materials.get(f"dc_{name}")
    if m:
        return m
    m = P.clear_glass(f"dc_{name}", tint)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.08
    return m


def _lamp(name: str, kind: str, at, energy: float, colour=(1.0, 0.85, 0.65), size: float = 0.2, rot=None):
    if bpy.data.objects.get(name):
        return bpy.data.objects[name]
    lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, kind))
    lamp.data.energy, lamp.data.color = energy, colour
    if kind == "AREA":
        lamp.data.size = size
    else:
        lamp.data.shadow_soft_size = size
    lamp.location = at
    if rot:
        lamp.rotation_euler = tuple(math.radians(a) for a in rot)
    bpy.context.scene.collection.objects.link(lamp)
    return lamp


class Kit:
    """Boxes, balls, cylinders and rods with many materials, merged into ONE object (fast to build and render)."""

    def __init__(self, name: str):
        self.name, self.bm, self.mats = name, bmesh.new(), []

    def _put(self, verts, mat, matrix, smooth) -> None:
        if mat not in self.mats:
            self.mats.append(mat)
        slot = self.mats.index(mat)
        bmesh.ops.transform(self.bm, matrix=matrix, verts=verts)
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = slot
            f.smooth = smooth(f)

    def box(self, mat, centre, size, rot=(0.0, 0.0, 0.0)):
        """A box whose base is at centre z (degrees for rot)."""
        x, y, z = centre
        sx, sy, sz = size
        verts = bmesh.ops.create_cube(self.bm, size=1.0)["verts"]
        r = Euler(tuple(math.radians(a) for a in rot)).to_matrix().to_4x4()
        m = Matrix.Translation((x, y, z + sz / 2)) @ r @ Matrix.Diagonal((sx, sy, sz, 1.0))
        self._put(verts, mat, m, lambda f: False)
        return self

    def ball(self, mat, at, radii, rot=(0.0, 0.0, 0.0), sub: int = 2):
        verts = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1.0)["verts"]
        r = Euler(tuple(math.radians(a) for a in rot)).to_matrix().to_4x4()
        m = Matrix.Translation(tuple(at)) @ r @ Matrix.Diagonal((*radii, 1.0))
        self._put(verts, mat, m, lambda f: True)
        return self

    def cyl(self, mat, at, r1: float, r2: float, h: float, axis: str = "z", seg: int = 16, rot=(0.0, 0.0, 0.0)):
        """A cylinder/cone: base at `at` for axis z; centred on `at` for axis x/y (r1 at the -end)."""
        verts = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)["verts"]
        turn = {
            "z": Matrix(),
            "x": Matrix.Rotation(math.radians(90), 4, "Y"),
            "y": Matrix.Rotation(math.radians(-90), 4, "X"),
        }[axis]
        r = Euler(tuple(math.radians(a) for a in rot)).to_matrix().to_4x4()
        lift = Matrix.Translation((0, 0, h / 2)) if axis == "z" else Matrix()
        m = Matrix.Translation(tuple(at)) @ r @ turn @ lift
        self._put(verts, mat, m, lambda f: seg >= 8 and len(f.verts) == 4)
        return self

    def rod(self, mat, p0, p1, r0: float, r1: float | None = None, seg: int = 10):
        """A tapered tube from p0 to p1."""
        a, b = Vector(p0), Vector(p1)
        d = b - a
        if d.length < 1e-5:
            return self
        verts = bmesh.ops.create_cone(
            self.bm, cap_ends=True, segments=seg, radius1=r0, radius2=r0 if r1 is None else r1, depth=d.length
        )["verts"]
        q = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
        m = Matrix.Translation(a) @ q @ Matrix.Translation((0, 0, d.length / 2))
        self._put(verts, mat, m, lambda f: len(f.verts) == 4)
        return self

    def path(self, mat, points, r0: float, r1: float | None = None, seg: int = 10, joints: bool = True):
        """Rods along a polyline (radius r0 -> r1 along it), with balls at the joints."""
        n = len(points) - 1
        r1 = r0 if r1 is None else r1
        for k in range(n):
            ra, rb = r0 + (r1 - r0) * k / n, r0 + (r1 - r0) * (k + 1) / n
            self.rod(mat, points[k], points[k + 1], ra, rb, seg)
            if joints and 0 < k + 1 < n:
                self.ball(mat, points[k + 1], (rb, rb, rb), sub=1)
        return self

    def strip(self, mat, quads) -> Kit:
        """Flat quads [(v0, v1, v2, v3), ...] (e.g. a wavy band drawn on a wall)."""
        if mat not in self.mats:
            self.mats.append(mat)
        slot = self.mats.index(mat)
        for quad in quads:
            f = self.bm.faces.new([self.bm.verts.new(v) for v in quad])
            f.material_index = slot
        return self

    def build(self, bevel: float = 0.0, location=(0, 0, 0)):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for mat in self.mats:
            me.materials.append(mat)
        obj = bpy.data.objects.new(self.name, me)
        obj.location = location
        bpy.context.scene.collection.objects.link(obj)
        if bevel:
            P._bevel(obj, bevel)
        return obj


# ---------------------------------------------------------------- the house


def _window(k: Kit, x0: float, x1: float, z0: float, z1: float, curtain, y: float = D) -> None:
    """A window on the back wall: white frame and bars, a bright view outside, curtains gathered at the sides."""
    frame, view = _m("win_frame", "#fbfbf7", 0.4), _m("win_view", "#cfeaff", 0.3, emit=1.6)
    hills = _m("win_hills", "#8fd07a", 0.6, emit=0.9)
    cx, w, h = (x0 + x1) / 2, x1 - x0, z1 - z0
    k.box(view, (cx, y - 0.012, z0), (w, 0.01, h))
    k.box(hills, (cx, y - 0.016, z0), (w, 0.006, h * 0.32))
    k.ball(hills, (cx + w * 0.18, y - 0.018, z0 + h * 0.25), (w * 0.3, 0.004, h * 0.2))
    t = 0.06
    for zz in (z0 - t, z1):
        k.box(frame, (cx, y - 0.04, zz), (w + 2 * t, 0.08, t))
    for xx in (x0 - t / 2, x1 + t / 2, cx):
        k.box(frame, (xx, y - 0.04, z0), (t if xx != cx else 0.035, 0.08 if xx != cx else 0.05, h))
    k.box(frame, (cx, y - 0.035, z0 + h / 2 - 0.0175), (w, 0.05, 0.035))
    k.box(frame, (cx, y - 0.1, z0 - t - 0.03), (w + 0.25, 0.18, 0.04))  # sill
    k.cyl(_m("rod", "#8d6e63", 0.4), (cx, y - 0.13, z1 + 0.14), 0.018, 0.018, w + 0.7, axis="x", seg=8)
    for side in (-1, 1):  # gathered curtains: a few folds each
        for j in range(4):
            xx = cx + side * (w / 2 + 0.06 + 0.055 * j)
            k.box(curtain, (xx, y - 0.13 - 0.025 * (j % 2), z0 - 0.25), (0.07, 0.045, h + 0.39))


def _kitchen(skip) -> None:
    k = Kit("dc_kitchen")
    wood, white, steel = _wood(), _m("white", "#ffffff", 0.35), _m("steel", "#c5ccd3", 0.25, metal=1.0)
    dark, red = _m("dark", "#2c2f36", 0.4), _m("red", "#e0463a", 0.4)
    if "window_k" not in skip:  # high window over the counter, with a soft light coming in
        _window(k, 1.35, 3.05, 2.45, 3.2, _t("curtain_k", "#ffd166", "#f4b942", scale=40.0, rough=0.9, bump=0.1))
        _lamp("dc_win_k_light", "AREA", (2.2, 4.55, 2.75), 90, (1.0, 0.95, 0.85), 1.4, rot=(-70, 0, 0))
    if "clock" not in skip:
        k.cyl(red, (4.08, D - 0.03, 2.62), 0.2, 0.2, 0.05, axis="y", seg=32)
        k.cyl(white, (4.08, D - 0.06, 2.62), 0.17, 0.17, 0.02, axis="y", seg=32)
        for a in range(12):
            r = 0.14
            k.box(
                dark,
                (4.08 + r * math.sin(a * math.pi / 6), D - 0.072, 2.62 + r * math.cos(a * math.pi / 6) - 0.012),
                (0.012, 0.006, 0.024),
            )
        for ang, length, wd, dy in ((30, 0.1, 0.014, 0.076), (-100, 0.13, 0.01, 0.078)):  # the hands, from the middle
            a = math.radians(ang)
            k.box(
                dark,
                (4.08 + length / 2 * math.sin(a), D - dy, 2.62 + length / 2 * math.cos(a) - length / 2),
                (wd, 0.006, length),
                rot=(0, ang, 0),
            )
    if "spice_shelf" not in skip:  # a little shelf of jars between the counter and the tall cupboard
        k.box(wood, (4.08, D - 0.11, 1.42), (0.62, 0.22, 0.035))
        for j, (c, hh) in enumerate((("#e76f51", 0.16), ("#f4a261", 0.13), ("#2a9d8f", 0.17), ("#e9c46a", 0.12))):
            x = 3.86 + 0.15 * j
            k.cyl(_glass("jar", "#f2fbff"), (x, D - 0.11, 1.455), 0.05, 0.05, hh, seg=16)
            k.cyl(_m(f"spice{j}", c, 0.8), (x, D - 0.11, 1.46), 0.043, 0.043, hh * 0.6, seg=12)
            k.cyl(_m("lid", "#6d4c41", 0.5), (x, D - 0.11, 1.455 + hh), 0.052, 0.052, 0.025, seg=16)
    if "counter" not in skip:  # things on the counter, door gaps and knobs on its front
        top = 0.94
        k.cyl(_m("jar_ut", "#5c7cfa", 0.4), (2.22, 4.72, top), 0.07, 0.07, 0.17, seg=16)
        for dx, h, tip in ((-0.03, 0.32, "spatula"), (0.025, 0.36, "ladle"), (0.0, 0.3, "spoon")):
            k.rod(wood, (2.22 + dx, 4.72, top + 0.1), (2.22 + dx * 2.5, 4.7, top + h), 0.011)
            if tip == "spatula":
                k.box(dark, (2.22 + dx * 2.5, 4.7, top + h), (0.06, 0.012, 0.08))
            else:
                k.ball(steel if tip == "ladle" else wood, (2.22 + dx * 2.5, 4.7, top + h + 0.03), (0.035, 0.035, 0.03))
        for j in range(4):  # plates standing in a rack
            k.cyl(white, (3.32 + 0.065 * j, 4.72, top + 0.14), 0.13, 0.13, 0.018, axis="x", seg=24)
        k.box(wood, (3.42, 4.72, top), (0.34, 0.22, 0.04))
        for x in (1.55, 2.38, 3.25):
            k.box(dark, (x, 4.338, 0.06), (0.012, 0.01, 0.74))
        for x in (1.42, 1.68, 2.25, 2.5, 3.38, 3.6):
            k.ball(steel, (x, 4.33, 0.66), (0.022, 0.02, 0.022), sub=1)
        for dx, dy in ((-0.12, -0.08), (0.12, -0.08), (-0.12, 0.09), (0.12, 0.09)):  # the hob's rings
            k.cyl(_m("ring", "#555b66", 0.3), (2.9 + dx, 4.62 + dy, 0.955), 0.075, 0.075, 0.008, seg=24)
        k.ball(_m("kettle", "#ff7b54", 0.3), (2.78, 4.54, 1.05), (0.11, 0.1, 0.1))
        k.rod(_m("kettle", "#ff7b54", 0.3), (2.86, 4.54, 1.02), (2.95, 4.5, 1.1), 0.02, 0.012, 8)
        k.rod(dark, (2.72, 4.54, 1.17), (2.84, 4.54, 1.17), 0.012, None, 8)
    if "oven" not in skip:
        k.box(dark, (2.9, 4.332, 0.12), (0.56, 0.02, 0.56))
        k.box(_m("oven_glass", "#1d2230", 0.08), (2.9, 4.326, 0.2), (0.42, 0.01, 0.32))
        k.cyl(steel, (2.9, 4.3, 0.72), 0.014, 0.014, 0.44, axis="x", seg=10)
    if "rail" not in skip:  # a rail under the wall cupboards with things hanging from it
        k.cyl(steel, (1.85, 4.93, 1.52), 0.012, 0.012, 1.1, axis="x", seg=10)
        k.cyl(_m("pan", "#3a3f47", 0.35), (2.22, 4.9, 1.3), 0.12, 0.12, 0.03, axis="y", seg=24)
        k.rod(dark, (2.22, 4.9, 1.42), (2.22, 4.9, 1.52), 0.012)
        for x, kind in ((1.42, "ladle"), (1.6, "whisk"), (1.78, "spatula"), (1.94, "spoon")):
            k.rod(steel if kind != "spoon" else wood, (x, 4.9, 1.52), (x, 4.9, 1.3), 0.01)
            if kind == "whisk":
                k.ball(steel, (x, 4.9, 1.26), (0.03, 0.03, 0.06), sub=1)
            elif kind == "spatula":
                k.box(dark, (x, 4.9, 1.24), (0.06, 0.012, 0.07))
            else:
                k.ball(steel if kind == "ladle" else wood, (x, 4.9, 1.29), (0.035, 0.03, 0.025))
    if "fridge_art" not in skip:  # drawings and magnets on the fridge door (front at y 4.175)
        for x, z, c, sun in (
            (0.47, 1.5, "#fff3c4", "#ffb703"),
            (0.98, 1.56, "#dff4ff", "#ef476f"),
            (0.5, 1.2, "#e7ffe0", "#06d6a0"),
        ):
            k.box(_m(f"paper_{c[1:]}", c, 0.8), (x, 4.163, z), (0.2, 0.006, 0.26), rot=(0, 4 if x > 0.7 else -3, 0))
            k.ball(_m(f"draw_{sun[1:]}", sun, 0.6), (x - 0.03, 4.158, z + 0.17), (0.035, 0.004, 0.035), sub=1)
            k.box(_m("draw_line", "#3a86ff", 0.6), (x, 4.158, z + 0.05), (0.14, 0.004, 0.012))
            k.ball(_m(f"magnet_{sun[1:]}", sun, 0.3), (x, 4.15, z + 0.25), (0.022, 0.014, 0.022), sub=1)
    if "fridge_plant" not in skip:
        k.cyl(_m("pot_k", "#e07a5f", 0.7), (0.75, 4.55, 1.95), 0.11, 0.13, 0.16, seg=16)
        for dx, dz in ((-0.08, 0.2), (0.08, 0.22), (0.0, 0.3), (-0.04, 0.36), (0.07, 0.33)):
            k.ball(
                _t("leaf", "#4caf50", "#2e7d32", scale=18.0, rough=0.6, bump=0.1),
                (0.75 + dx, 4.55, 1.95 + dz),
                (0.09, 0.08, 0.06),
                rot=(0, 30 * dx * 10, 0),
                sub=1,
            )
    if "fruit" not in skip:  # a fruit bowl on the table
        k.cyl(_m("bowl", "#4ea8de", 0.3), (2.6, 2.0, 0.78), 0.1, 0.2, 0.09, seg=24)
        for (dx, dy, dz), (c, r) in zip(
            ((-0.07, -0.03, 0.12), (0.07, 0.02, 0.12), (0.0, 0.07, 0.13), (0.02, -0.06, 0.17), (-0.03, 0.02, 0.19)),
            (("#ff9f1c", 0.065), ("#e63946", 0.06), ("#8ac926", 0.058), ("#ff9f1c", 0.06), ("#e63946", 0.055)),
            strict=True,
        ):
            k.ball(_m(f"fruit_{c[1:]}", c, 0.4), (2.6 + dx, 2.0 + dy, 0.78 + dz), (r, r, r * 0.95), sub=2)
        k.ball(_m("banana", "#ffd60a", 0.5), (2.62, 1.98, 0.93), (0.13, 0.035, 0.03), rot=(0, -15, 20))
    if "chairs" not in skip:  # two chairs tucked in behind the table
        for x in (2.2, 3.0):
            k.box(wood, (x, 2.75, 0.44), (0.42, 0.4, 0.05))
            for dx in (-0.17, 0.17):
                for dy in (-0.16, 0.16):
                    k.box(wood, (x + dx, 2.75 + dy, 0), (0.04, 0.04, 0.44))
                k.box(wood, (x + dx, 2.93, 0.44), (0.04, 0.04, 0.52))
            for z in (0.7, 0.86):
                k.box(wood, (x, 2.93, z), (0.38, 0.03, 0.06))
            k.box(_m("seat_pad", "#e9c46a", 0.9), (x, 2.73, 0.49), (0.34, 0.32, 0.04))
    if "pendant" not in skip:  # a lamp over the table
        k.rod(dark, (2.6, 2.0, H), (2.6, 2.0, 2.45), 0.008, None, 6)
        k.cyl(_m("shade", "#2a9d8f", 0.4), (2.6, 2.0, 2.24), 0.26, 0.06, 0.22, seg=32)
        k.ball(_m("bulb_k", "#fff2cc", 0.3, emit=8.0), (2.6, 2.0, 2.22), (0.055, 0.055, 0.06))
        _lamp("dc_pendant", "POINT", (2.6, 2.0, 2.12), 45, (1.0, 0.82, 0.6), 0.08)
    if "mat_k" not in skip:
        k.box(
            _t("mat_k", "#577590", "#43aa8b", scale=14.0, rough=0.95, bump=0.15, kind="wave"),
            (2.4, 3.95, 0.03),
            (1.5, 0.55, 0.018),
        )
    if "plant_k" not in skip:  # a big plant in the back corner
        k.cyl(_m("pot_k2", "#f4f1de", 0.6), (5.72, 3.25, 0.0), 0.18, 0.22, 0.4, seg=20)
        leaf = _t("leaf", "#4caf50", "#2e7d32", scale=18.0, rough=0.6, bump=0.1)
        for j in range(9):
            a = j * 2.4
            k.rod(
                _m("stem", "#2d6a4f", 0.6),
                (5.72, 3.25, 0.38),
                (5.72 + 0.28 * math.cos(a), 3.25 + 0.2 * math.sin(a), 0.75 + 0.06 * j),
                0.012,
            )
            k.ball(
                leaf,
                (5.72 + 0.32 * math.cos(a), 3.25 + 0.23 * math.sin(a), 0.8 + 0.06 * j),
                (0.13, 0.06, 0.05),
                rot=(0, -30 * math.cos(a), math.degrees(a)),
                sub=1,
            )
    if "cupboard_top" not in skip:  # a basket and a trailing plant on top of the tall cupboard
        k.box(
            _t("wicker", "#d4a373", "#b5835a", scale=40.0, rough=0.9, bump=0.4, kind="wave"),
            (4.66, 4.35, 2.6),
            (0.3, 0.3, 0.18),
        )
        k.cyl(_m("pot_k", "#e07a5f", 0.7), (5.35, 4.35, 2.6), 0.1, 0.12, 0.15, seg=16)
        for j in range(6):
            k.ball(
                _t("leaf", "#4caf50", "#2e7d32", scale=18.0, rough=0.6, bump=0.1),
                (5.35 + 0.1 * math.sin(j), 4.2 - 0.03 * j, 2.72 - 0.11 * j),
                (0.07, 0.05, 0.05),
                sub=1,
            )
    k.build(bevel=0.008)


def _living(skip) -> None:
    k = Kit("dc_living")
    wood, dark = _wood(), _m("dark", "#2c2f36", 0.4)
    if "tv" not in skip:  # TV on a low unit against the left wall, facing into the room
        k.box(_t("unit", "#f1e3d3", "#e5d2bd", scale=8.0, rough=0.5, bump=0.05), (-5.74, 2.4, 0.0), (0.46, 1.5, 0.5))
        for y in (1.95, 2.85):
            k.box(dark, (-5.508, y, 0.1), (0.01, 0.6, 0.012))
            k.ball(_m("knob_l", "#b08968", 0.4), (-5.5, y, 0.3), (0.015, 0.02, 0.02), sub=1)
        k.box(dark, (-5.85, 2.4, 0.5), (0.18, 0.3, 0.04))
        k.box(dark, (-5.88, 2.4, 0.54), (0.04, 0.06, 0.12))
        k.box(dark, (-5.85, 2.4, 0.64), (0.06, 1.2, 0.7))
        k.box(_m("screen", "#4cc9f0", 0.3, emit=1.4), (-5.815, 2.4, 0.68), (0.01, 1.1, 0.62))
        k.ball(_m("screen_sun", "#ffd166", 0.3, emit=1.8), (-5.808, 2.15, 1.12), (0.005, 0.1, 0.1))
        k.box(_m("screen_hill", "#80ed99", 0.3, emit=1.3), (-5.81, 2.4, 0.68), (0.006, 1.1, 0.16))
        k.box(_m("console", "#f8f9fa", 0.3), (-5.72, 2.95, 0.5), (0.28, 0.22, 0.06))
        k.ball(_m("pad", "#ef476f", 0.4), (-5.6, 1.95, 0.53), (0.06, 0.09, 0.025))
        _lamp("dc_tv_glow", "AREA", (-5.6, 2.4, 1.0), 25, (0.6, 0.85, 1.0), 1.0, rot=(0, 90, 0))
    if "bookshelf" not in skip:  # against the middle wall (x -0.1), the books' spines facing the room
        x0 = -0.48
        k.box(wood, (x0 + 0.19, 2.25, 0), (0.38, 0.05, 2.0)).box(wood, (x0 + 0.19, 3.45, 0), (0.38, 0.05, 2.0))
        k.box(wood, (-0.12, 2.85, 0), (0.04, 1.25, 2.0))
        rng = random.Random(7)
        colours = ("#e63946", "#457b9d", "#f4a261", "#2a9d8f", "#9b5de5", "#ffd166", "#06d6a0", "#ef476f")
        for z in (0.0, 0.5, 1.0, 1.5, 1.98):
            k.box(wood, (x0 + 0.19, 2.85, z), (0.38, 1.2, 0.035))
        for z in (0.035, 0.535, 1.035, 1.535):
            y = 2.32
            while y < 3.36:
                t = rng.uniform(0.04, 0.08)
                h = rng.uniform(0.28, 0.42)
                if rng.random() < 0.12:  # a gap now and then, or a leaning book
                    y += 0.08
                    continue
                k.box(_m(f"book{rng.randrange(8)}", rng.choice(colours), 0.7), (x0 + 0.2, y + t / 2, z), (0.26, t, h))
                y += t + 0.006
        k.ball(_m("globe", "#4cc9f0", 0.4), (x0 + 0.2, 2.6, 2.13), (0.13, 0.13, 0.13))
        k.cyl(_m("trophy", "#ffc300", 0.25, metal=1.0), (x0 + 0.2, 3.15, 2.015), 0.04, 0.09, 0.2, seg=16)
    if "pictures_l" not in skip:
        for x, z, w, h, c in ((-1.25, 1.75, 0.38, 0.48, "#ffadad"), (-0.62, 1.9, 0.42, 0.34, "#a0c4ff")):
            k.box(dark, (x, D - 0.02, z), (w + 0.06, 0.03, h + 0.06))
            k.box(_m(f"art_{c[1:]}", c, 0.6, emit=0.25), (x, D - 0.04, z + 0.03), (w, 0.01, h))
            k.ball(
                _m("art_sun", "#ffd166", 0.5, emit=0.3),
                (x + w * 0.2, D - 0.048, z + h * 0.72),
                (0.05, 0.004, 0.05),
                sub=1,
            )
    if "cushions" not in skip:  # two more cushions at the ends of the sofa
        for x, c, r in ((-4.25, "#ef476f", 12), (-2.15, "#06d6a0", -12)):
            k.ball(
                _t(f"cush_{c[1:]}", c, c, scale=50.0, rough=0.9, bump=0.2),
                (x, 4.08, 0.66),
                (0.2, 0.08, 0.18),
                rot=(0, r, 0),
            )
    if "coffee_table" not in skip:
        k.box(wood, (-3.2, 2.55, 0.34), (1.1, 0.55, 0.05))
        for dx in (-0.48, 0.48):
            for dy in (-0.22, 0.22):
                k.box(wood, (-3.2 + dx, 2.55 + dy, 0), (0.05, 0.05, 0.34))
        k.box(_m("book6", "#457b9d", 0.7), (-3.45, 2.5, 0.39), (0.3, 0.22, 0.04), rot=(0, 0, 12))
        k.cyl(_m("mug", "#ffffff", 0.3), (-2.95, 2.6, 0.39), 0.045, 0.045, 0.1, seg=16)
    if "toys_l" not in skip:  # toys on the rug
        k.ball(_m("ball_r", "#e63946", 0.35), (-2.15, 1.6, 0.14), (0.13, 0.13, 0.13))
        k.cyl(_m("ball_w", "#ffffff", 0.35), (-2.15, 1.6, 0.14), 0.133, 0.133, 0.04, axis="x", seg=24)
        for j, (dx, dz, c) in enumerate(
            ((0, 0, "#ffd166"), (0.17, 0, "#06d6a0"), (0.08, 0.15, "#118ab2"), (-0.2, 0, "#ef476f"))
        ):
            k.box(_m(f"block_{c[1:]}", c, 0.5), (-3.9 + dx, 1.7, 0.04 + dz), (0.15, 0.15, 0.15), rot=(0, 0, 8 * j))
        k.box(_m("car_toy", "#3a86ff", 0.35), (-3.0, 1.45, 0.08), (0.32, 0.16, 0.09))
        k.box(_m("car_top", "#3a86ff", 0.35), (-3.02, 1.45, 0.17), (0.17, 0.14, 0.07))
        for dx in (-0.1, 0.1):
            k.cyl(dark, (-3.0 + dx, 1.45, 0.08), 0.045, 0.045, 0.2, axis="y", seg=12)
    if "side_table" not in skip:
        k.cyl(wood, (-1.25, 3.75, 0.0), 0.04, 0.04, 0.52, seg=10)
        k.cyl(wood, (-1.25, 3.75, 0.0), 0.16, 0.16, 0.03, seg=20)
        k.cyl(wood, (-1.25, 3.75, 0.52), 0.24, 0.24, 0.035, seg=24)
        k.cyl(_m("lamp_s", "#f1faee", 0.5, emit=0.6), (-1.25, 3.8, 0.555), 0.12, 0.08, 0.2, seg=20)
    if "teddy" not in skip:
        fur = _t("teddy", "#b5835a", "#9c6b3f", scale=60.0, rough=1.0, bump=0.3)
        tx, ty = -5.25, 3.35
        k.ball(fur, (tx, ty, 0.17), (0.15, 0.13, 0.17)).ball(fur, (tx, ty - 0.02, 0.4), (0.12, 0.11, 0.11))
        for sx in (-1, 1):
            k.ball(fur, (tx + sx * 0.09, ty, 0.49), (0.045, 0.03, 0.045), sub=1)
            k.ball(fur, (tx + sx * 0.15, ty - 0.03, 0.2), (0.05, 0.05, 0.08), sub=1)
            k.ball(fur, (tx + sx * 0.08, ty - 0.1, 0.05), (0.06, 0.08, 0.05), sub=1)
            k.ball(dark, (tx + sx * 0.045, ty - 0.115, 0.42), (0.014, 0.01, 0.014), sub=1)
        k.ball(_m("snout", "#e9c9a6", 0.8), (tx, ty - 0.12, 0.38), (0.05, 0.03, 0.04), sub=1)
        k.ball(_m("bow", "#e63946", 0.4), (tx, ty - 0.1, 0.3), (0.07, 0.03, 0.03), sub=1)
    k.build(bevel=0.008)


def _bedroom(skip) -> None:
    k = Kit("dc_bedroom")
    z = UP
    wood, dark = _wood(), _m("dark", "#2c2f36", 0.4)
    if "window_b" not in skip:  # over the head of the bed
        _window(k, 0.3, 1.2, z + 1.3, z + 2.35, _t("curtain_b", "#90caf9", "#64b5f6", scale=40.0, rough=0.9, bump=0.1))
        _lamp("dc_win_b_light", "AREA", (0.75, 4.5, z + 1.9), 60, (1.0, 0.95, 0.85), 1.0, rot=(-70, 0, 0))
    if "posters" not in skip:
        k.box(_m("poster_r", "#14213d", 0.7), (5.45, D - 0.02, z + 1.25), (0.62, 0.03, 0.85))
        k.ball(_m("planet", "#fca311", 0.5, emit=0.4), (5.35, D - 0.04, z + 1.85), (0.13, 0.005, 0.13), sub=2)
        k.cyl(_m("rocket", "#e5e5e5", 0.4), (5.55, D - 0.04, z + 1.35), 0.05, 0.0, 0.42, seg=12)
        for j in range(6):
            k.ball(
                _m("star_p", "#ffffff", 0.4, emit=1.0),
                (5.2 + 0.09 * j, D - 0.04, z + 1.45 + 0.11 * ((j * 5) % 4)),
                (0.012, 0.004, 0.012),
                sub=1,
            )
        k.box(_m("poster_g", "#ffbe0b", 0.7), (3.0, D - 0.02, z + 1.55), (0.45, 0.03, 0.6), rot=(0, -3, 0))
        k.ball(_m("poster_face", "#fb5607", 0.6), (3.0, D - 0.04, z + 1.85), (0.13, 0.004, 0.13), sub=1)
    if "desk" not in skip:  # a desk with a lamp under the shelf
        k.box(wood, (3.85, 4.68, z + 0.72), (1.1, 0.55, 0.04))
        for dx in (-0.5, 0.5):
            k.box(wood, (3.85 + dx, 4.68, z), (0.04, 0.5, 0.72))
        k.box(wood, (3.53, 4.68, z + 0.45), (0.42, 0.5, 0.27))
        k.cyl(dark, (4.2, 4.8, z + 0.76), 0.08, 0.08, 0.02, seg=16)
        k.rod(dark, (4.2, 4.8, z + 0.78), (4.12, 4.72, z + 1.08), 0.012)
        k.cyl(_m("desk_lamp", "#ff006e", 0.35), (4.06, 4.68, z + 1.0), 0.11, 0.05, 0.12, seg=20, rot=(20, 0, 0))
        k.ball(_m("bulb_d", "#fff2cc", 0.3, emit=6.0), (4.06, 4.67, z + 1.0), (0.035, 0.035, 0.035), sub=1)
        _lamp("dc_desk_lamp", "POINT", (4.02, 4.6, z + 0.92), 12, (1.0, 0.85, 0.6), 0.05)
        for j, c in enumerate(("#3a86ff", "#8338ec", "#ffbe0b")):
            k.box(
                _m(f"dbook_{c[1:]}", c, 0.6), (3.6, 4.7, z + 0.76 + 0.04 * j), (0.3, 0.22, 0.04), rot=(0, 0, 6 * j - 6)
            )
        k.cyl(_m("pencils", "#06d6a0", 0.5), (3.85, 4.82, z + 0.76), 0.04, 0.04, 0.1, seg=12)
        for j, c in enumerate(("#e63946", "#ffd166", "#118ab2")):
            k.rod(
                _m(f"pen_{c[1:]}", c, 0.5),
                (3.84 + 0.015 * j, 4.82, z + 0.8),
                (3.82 + 0.03 * j, 4.8, z + 0.95),
                0.007,
                None,
                6,
            )
        k.box(_m("chair_b", "#ff006e", 0.5), (3.85, 4.0, z + 0.42), (0.42, 0.4, 0.05))
        k.cyl(dark, (3.85, 4.0, z + 0.05), 0.03, 0.03, 0.37, seg=10)
        k.cyl(dark, (3.85, 4.0, z), 0.2, 0.2, 0.05, seg=5)
        k.box(_m("chair_b", "#ff006e", 0.5), (3.85, 4.19, z + 0.47), (0.4, 0.05, 0.4))
    if "toy_box" not in skip:  # a bright toy box, lid up, toys peeking out
        k.box(_m("toybox", "#2ec4b6", 0.5), (5.62, 2.7, z), (0.62, 0.55, 0.42))
        k.box(_m("toybox_band", "#ff9f1c", 0.5), (5.62, 2.42, z + 0.15), (0.64, 0.02, 0.1))
        k.box(_m("toybox", "#2ec4b6", 0.5), (5.62, 2.97, z + 0.42), (0.62, 0.04, 0.5), rot=(-18, 0, 0))
        k.ball(_m("ball_y", "#ffd166", 0.4), (5.5, 2.65, z + 0.45), (0.12, 0.12, 0.12))
        k.box(_m("robot", "#adb5bd", 0.3, metal=0.6), (5.75, 2.72, z + 0.38), (0.16, 0.14, 0.18), rot=(0, 0, 15))
        k.ball(_m("robot_eye", "#4cc9f0", 0.3, emit=2.0), (5.73, 2.64, z + 0.5), (0.02, 0.01, 0.02), sub=1)
    if "rug_b" not in skip:
        k.cyl(
            _t("rug_b", "#ffafcc", "#cdb4db", scale=10.0, rough=0.95, bump=0.15, kind="wave"),
            (2.0, 2.2, z + 0.03),
            0.85,
            0.85,
            0.018,
            seg=48,
        )
    if "shelf_toys" not in skip:  # toys on the wall shelf (top at z + 1.96)
        s = z + 1.96
        k.box(_m("robot", "#adb5bd", 0.3, metal=0.6), (3.65, 4.85, s), (0.14, 0.12, 0.16)).box(
            _m("robot", "#adb5bd", 0.3, metal=0.6), (3.65, 4.85, s + 0.16), (0.11, 0.1, 0.1)
        )
        k.ball(_m("robot_eye", "#4cc9f0", 0.3, emit=2.0), (3.63, 4.795, s + 0.22), (0.015, 0.008, 0.015), sub=1)
        dino = _m("dino", "#57cc99", 0.5)
        k.ball(dino, (3.98, 4.85, s + 0.1), (0.12, 0.07, 0.08)).ball(dino, (4.1, 4.83, s + 0.22), (0.06, 0.05, 0.06))
        k.rod(dino, (3.88, 4.85, s + 0.08), (3.78, 4.85, s + 0.04), 0.035, 0.01, 8)
        for dx in (-0.05, 0.05):
            k.cyl(dino, (3.98 + dx, 4.85, s), 0.025, 0.025, 0.06, seg=8)
        for j, c in enumerate(("#ef476f", "#ffd166", "#118ab2", "#06d6a0")):
            k.box(_m(f"sbook_{c[1:]}", c, 0.6), (4.3 + 0.05 * j, 4.86, s), (0.045, 0.18, 0.24 - 0.02 * j))
        k.ball(_m("ball_r", "#e63946", 0.35), (4.6, 4.85, s + 0.08), (0.08, 0.08, 0.08))
    if "plush" not in skip:
        fur = _t("plush", "#f7b267", "#f4845f", scale=60.0, rough=1.0, bump=0.3)
        px, py, pz = 2.55, 3.55, z + 0.52
        k.ball(fur, (px, py, pz + 0.12), (0.13, 0.1, 0.13)).ball(fur, (px, py - 0.02, pz + 0.3), (0.1, 0.09, 0.09))
        for sx in (-1, 1):
            k.ball(fur, (px + sx * 0.07, py, pz + 0.4), (0.03, 0.02, 0.06), sub=1)
            k.ball(dark, (px + sx * 0.035, py - 0.1, pz + 0.32), (0.012, 0.008, 0.012), sub=1)
    k.build(bevel=0.008)


def _hall(skip) -> None:
    k = Kit("dc_hall")
    z = UP
    wood, steel = _wood(), _m("steel", "#c5ccd3", 0.25, metal=1.0)
    if "tiles" not in skip:  # tiles behind the bath
        tile = _m("tile", "#bde0fe", 0.2)
        for j in range(8):
            for r in range(3):
                k.box(
                    tile,
                    (-5.05 + 0.3 * j + (0.15 if r % 2 else 0), D - 0.012, z + 0.65 + 0.29 * r),
                    (0.28, 0.012, 0.27),
                )
        k.box(steel, (-5.0, D - 0.06, z + 0.62), (0.05, 0.08, 0.2))
        k.rod(steel, (-5.0, D - 0.1, z + 0.8), (-5.0, D - 0.3, z + 0.76), 0.02)
    if "duck" not in skip:
        yellow = _m("duck", "#ffd60a", 0.3)
        k.ball(yellow, (-3.5, 4.1, z + 0.64), (0.09, 0.07, 0.06)).ball(
            yellow, (-3.43, 4.1, z + 0.74), (0.05, 0.05, 0.05)
        )
        k.ball(_m("beak", "#fb8500", 0.4), (-3.38, 4.1, z + 0.73), (0.03, 0.025, 0.012), sub=1)
        for b in range(3):
            k.ball(_m("foam", "#ffffff", 0.6), (-4.4 + 0.18 * b, 4.3 - 0.05 * b, z + 0.6), (0.1, 0.08, 0.05), sub=1)
    if "basin" not in skip:  # a washbasin under the mirror
        k.cyl(_m("porcelain", "#f8f9fa", 0.2), (-1.5, 4.7, z), 0.09, 0.07, 0.72, seg=20)
        k.cyl(_m("porcelain", "#f8f9fa", 0.2), (-1.5, 4.7, z + 0.72), 0.16, 0.26, 0.14, seg=28)
        k.rod(steel, (-1.5, 4.92, z + 0.86), (-1.5, 4.92, z + 1.0), 0.018).rod(
            steel, (-1.5, 4.92, z + 1.0), (-1.5, 4.78, z + 0.98), 0.016
        )
        k.cyl(_m("cup_h", "#ffafcc", 0.4), (-1.25, 4.9, z + 0.86), 0.03, 0.035, 0.09, seg=12)
        for j, c in enumerate(("#06d6a0", "#ef476f")):
            k.rod(
                _m(f"brush_{c[1:]}", c, 0.4),
                (-1.25 + 0.01 * j, 4.9, z + 0.9),
                (-1.23 + 0.03 * j, 4.9, z + 1.02),
                0.006,
                None,
                6,
            )
    if "hall_table" not in skip:  # a small table with flowers, and two pictures over it
        k.box(wood, (-2.42, 4.75, z + 0.68), (0.5, 0.35, 0.04))
        for dx in (-0.21, 0.21):
            for dy in (-0.13, 0.13):
                k.box(wood, (-2.42 + dx, 4.75 + dy, z), (0.04, 0.04, 0.68))
        k.cyl(_glass("vase", "#d8f3dc"), (-2.42, 4.75, z + 0.72), 0.06, 0.05, 0.2, seg=16)
        for j, c in enumerate(("#ff006e", "#ffbe0b", "#8338ec")):
            tip = (-2.42 + 0.07 * (j - 1), 4.75, z + 1.05 + 0.04 * j)
            k.rod(_m("stem", "#2d6a4f", 0.6), (-2.42, 4.75, z + 0.85), tip, 0.007, None, 6)
            k.ball(_m(f"flower_{c[1:]}", c, 0.5), tip, (0.045, 0.045, 0.035), sub=1)
        for x, zz, c in ((-2.6, z + 1.5, "#caffbf"), (-2.25, z + 1.65, "#ffd6a5")):
            k.box(_m("frame_h", "#6d4c41", 0.5), (x, D - 0.02, zz), (0.28, 0.03, 0.34))
            k.box(_m(f"art_{c[1:]}", c, 0.6, emit=0.2), (x, D - 0.04, zz + 0.03), (0.22, 0.01, 0.28))
    if "coat_rack" not in skip:  # by the doorway, a coat and a cap on it
        k.cyl(wood, (-0.45, 3.1, z), 0.2, 0.2, 0.03, seg=20)
        k.cyl(wood, (-0.45, 3.1, z), 0.03, 0.03, 1.75, seg=10)
        for a in range(4):
            k.rod(
                wood,
                (-0.45, 3.1, z + 1.62),
                (-0.45 + 0.16 * math.cos(a * 1.57), 3.1 + 0.16 * math.sin(a * 1.57), z + 1.72),
                0.014,
            )
        k.ball(
            _t("coat", "#d62828", "#b81f1f", scale=30.0, rough=0.9, bump=0.2), (-0.45, 3.0, z + 1.3), (0.16, 0.08, 0.3)
        )
        k.ball(_m("cap", "#277da1", 0.6), (-0.32, 3.1, z + 1.72), (0.1, 0.1, 0.06))
    if "plant_h" not in skip:
        k.cyl(_m("pot_h", "#e9c46a", 0.6), (-0.5, 4.55, z), 0.15, 0.18, 0.32, seg=20)
        for j in range(7):
            a = j * 2.2
            k.ball(
                _t("leaf", "#4caf50", "#2e7d32", scale=18.0, rough=0.6, bump=0.1),
                (-0.5 + 0.17 * math.cos(a), 4.55 + 0.12 * math.sin(a), z + 0.55 + 0.07 * j),
                (0.11, 0.05, 0.05),
                rot=(0, -25 * math.cos(a), math.degrees(a)),
                sub=1,
            )
    if "bath_mat" not in skip:
        k.box(
            _t("bath_mat", "#ffc8dd", "#ffafcc", scale=30.0, rough=1.0, bump=0.3),
            (-4.0, 3.25, z + 0.03),
            (1.0, 0.55, 0.02),
        )
    k.build(bevel=0.006)


def house(skip=()) -> None:
    """More things in every room of the cut-open house (see HOUSE_ITEMS for item keys you can skip)."""
    skip = set(skip)
    for room, fn in (("kitchen", _kitchen), ("living", _living), ("bedroom", _bedroom), ("hall", _hall)):
        if room not in skip and bpy.data.objects.get(f"dc_{room}") is None:
            fn(skip)


# ---------------------------------------------------------------- the garden


def garden(x0: float = 6.4, x1: float = 22.0, skip_x=()) -> None:
    """The lawn behind the cut (y 0.4..5): picket fence, tree, flower beds, bushes, stepping stones, mailbox, shed,
    swing and a washing line. Nothing taller than 0.3 m stands in front (y < 2) inside the skip_x ranges."""
    if bpy.data.objects.get("dc_garden"):
        return
    k = Kit("dc_garden")

    def free(x: float, y: float, tall: bool, r: float = 0.3) -> bool:
        if not x0 <= x <= x1:
            return False
        return not (tall and y < 2.0 and any(a - r < x < b + r for a, b in skip_x))

    paint, wood = _m("picket", "#fdfcf7", 0.5), _wood()
    leaf = _t("bush", "#4f9d3a", "#3b7f2b", scale=7.0, rough=0.8, bump=0.35)
    fy = 4.85
    x = x0 + 0.15
    while x < x1:  # the picket fence along the back
        k.box(paint, (x, fy, -0.02), (0.09, 0.035, 0.78)).cyl(
            paint, (x, fy, 0.76), 0.064, 0.0, 0.1, seg=4, rot=(0, 0, 45)
        )
        x += 0.2
    for zz in (0.22, 0.58):
        k.box(paint, ((x0 + x1) / 2, fy + 0.04, zz), (x1 - x0, 0.04, 0.07))
    rng = random.Random(3)
    petals = ("#ff006e", "#ffbe0b", "#fb5607", "#8338ec", "#ffffff", "#ff8fab")
    for bx0, bx1, by in (
        (x0 + 0.3, x0 + 1.5, 4.35),
        (9.5, 10.4, 4.35),
        (11.9, 12.8, 4.35),
        (x1 - 2.4, x1 - 0.3, 2.2),
    ):  # flower beds
        if bx1 <= bx0:
            continue
        k.box(
            _t("bed_soil", "#6b4529", "#4b301c", scale=10.0, rough=1.0, bump=0.4),
            ((bx0 + bx1) / 2, by, -0.02),
            (bx1 - bx0, 0.5, 0.07),
        )
        k.box(_m("edging", "#c9ada7", 0.8), ((bx0 + bx1) / 2, by - 0.26, -0.02), (bx1 - bx0 + 0.04, 0.04, 0.1))
        n = int((bx1 - bx0) / 0.12)
        for j in range(n):
            fx, fyy = bx0 + 0.06 + 0.12 * j, by + rng.uniform(-0.17, 0.17)
            h = rng.uniform(0.12, 0.26)
            k.rod(_m("stem", "#2d6a4f", 0.6), (fx, fyy, 0.04), (fx, fyy, h), 0.008, None, 5)
            k.ball(_m(f"petal_{j % 6}", petals[j % 6], 0.5), (fx, fyy, h + 0.02), (0.045, 0.045, 0.03), sub=1)
            k.ball(leaf, (fx + 0.03, fyy, 0.07), (0.05, 0.03, 0.025), sub=1)
    for bx in (8.6, 11.0, 13.4, 21.3):  # low bushes along the fence
        if free(bx, 4.4, True):
            k.ball(leaf, (bx, 4.45, 0.3), (0.55, 0.38, 0.4)).ball(leaf, (bx + 0.4, 4.5, 0.22), (0.35, 0.3, 0.3))
    stone = _t("step", "#bdb6ad", "#9a938a", scale=8.0, rough=0.85, bump=0.4)
    for j in range(int((min(x1, 19.0) - x0) / 0.75)):  # stepping stones along the lawn
        sx = x0 + 0.4 + 0.75 * j
        k.cyl(stone, (sx, 3.05 + 0.12 * math.sin(j * 1.3), -0.01), 0.24, 0.22, 0.03, seg=12, rot=(0, 0, 17 * j))
    if free(16.8, 3.9, True):  # a tree, with a bird house
        bark = _t("bark", "#8d6346", "#6f4a31", scale=12.0, rough=0.9, bump=0.6, kind="wave")
        k.cyl(bark, (16.8, 3.9, -0.02), 0.26, 0.15, 2.3, seg=14)
        k.rod(bark, (16.8, 3.9, 1.6), (17.4, 3.8, 2.3), 0.09, 0.05)
        k.rod(bark, (16.8, 3.9, 1.8), (16.2, 4.0, 2.4), 0.08, 0.05)
        crown = _t("crown", "#5cae4a", "#3f8a35", scale=5.0, rough=0.8, bump=0.4)
        for dx, dy, dz, r in (
            (0, 0, 2.8, 0.95),
            (-0.7, 0.1, 2.5, 0.65),
            (0.75, -0.05, 2.55, 0.7),
            (0.2, 0.3, 3.4, 0.7),
            (-0.35, -0.3, 3.2, 0.6),
        ):
            k.ball(crown, (16.8 + dx, 3.9 + dy, dz), (r, r * 0.85, r * 0.8))
        for dx, dz in ((-0.5, 2.3), (0.4, 2.9), (0.9, 2.3), (-0.1, 3.6)):
            k.ball(_m("apple", "#e63946", 0.4), (16.8 + dx, 3.1, dz), (0.07, 0.07, 0.07), sub=1)
        k.box(_m("birdhouse", "#ffbe0b", 0.6), (16.8, 3.62, 1.35), (0.22, 0.18, 0.25))
        k.cyl(_m("dark", "#2c2f36", 0.4), (16.8, 3.52, 1.5), 0.04, 0.04, 0.02, axis="y", seg=12)
    if free(15.0, 3.6, True):  # a swing
        frame = _m("swing", "#e76f51", 0.5)
        for sx in (-0.85, 0.85):
            k.rod(frame, (15.0 + sx, 3.25, 0), (15.0 + sx, 3.6, 1.9), 0.04).rod(
                frame, (15.0 + sx, 3.95, 0), (15.0 + sx, 3.6, 1.9), 0.04
            )
        k.rod(frame, (14.15, 3.6, 1.9), (15.85, 3.6, 1.9), 0.045)
        for sx in (-0.2, 0.2):
            k.rod(_m("rope", "#d6ccc2", 0.9), (15.0 + sx, 3.6, 1.88), (15.0 + sx, 3.6, 0.5), 0.012, None, 6)
        k.box(wood, (15.0, 3.6, 0.46), (0.5, 0.22, 0.05))
    sx0 = x1 - 2.3
    if x1 >= 23.5 and free(sx0 + 1.0, 4.0, True):  # a little garden shed (only when the garden is long enough)
        walls, roof = (
            _t("shed", "#90be6d", "#7aa95a", scale=12.0, rough=0.8, bump=0.2, kind="wave"),
            _m("shed_roof", "#9c4f3a", 0.7),
        )
        k.box(walls, (sx0 + 1.0, 4.05, -0.02), (2.0, 1.3, 1.6))
        for sx in (-1, 1):
            k.box(roof, (sx0 + 1.0, 4.05 + sx * 0.36, 1.48), (2.2, 0.8, 0.07), rot=(sx * 28, 0, 0))
        k.box(_m("shed_door", "#f2e8cf", 0.6), (sx0 + 0.6, 3.39, 0.0), (0.6, 0.03, 1.15))
        k.ball(_m("knob_g", "#ffc300", 0.3, metal=1.0), (sx0 + 0.8, 3.36, 0.58), (0.025, 0.02, 0.025), sub=1)
        k.box(_m("win_view", "#cfeaff", 0.3, emit=1.0), (sx0 + 1.45, 3.39, 0.75), (0.45, 0.02, 0.4))
        k.box(paint, (sx0 + 1.45, 3.38, 0.94), (0.5, 0.03, 0.04)).box(
            paint, (sx0 + 1.45, 3.38, 0.73), (0.5, 0.03, 0.04)
        )
    lx = 18.0  # a washing line with clothes, away from where the action is
    if lx + 3.0 <= x1 and free(lx + 1.5, 4.1, True):
        for px in (lx, lx + 3.0):
            k.cyl(_m("pole_g", "#8d99ae", 0.4, metal=0.6), (px, 4.1, 0), 0.03, 0.03, 1.7, seg=10)
        k.rod(_m("rope", "#d6ccc2", 0.9), (lx, 4.1, 1.62), (lx + 3.0, 4.1, 1.62), 0.008, None, 6)
        for dx, c, w, h in (
            (0.5, "#ef476f", 0.38, 0.5),
            (1.1, "#118ab2", 0.3, 0.38),
            (1.65, "#ffd166", 0.42, 0.55),
            (2.3, "#06d6a0", 0.3, 0.32),
        ):
            k.box(
                _t(f"cloth_{c[1:]}", c, c, scale=40.0, rough=0.9, bump=0.1),
                (lx + dx, 4.1, 1.6 - h),
                (w, 0.03, h),
                rot=(0, 0, 4),
            )
            k.ball(_m("peg", "#ffffff", 0.5), (lx + dx, 4.08, 1.62), (0.015, 0.015, 0.03), sub=1)
    if free(12.5, 0.75, True):  # a bird bath near the front
        k.cyl(stone, (12.5, 0.75, -0.01), 0.16, 0.08, 0.55, seg=14).cyl(
            stone, (12.5, 0.75, 0.52), 0.12, 0.3, 0.1, seg=20
        )
        k.cyl(F.water_mat(), (12.5, 0.75, 0.585), 0.26, 0.26, 0.02, seg=24)
    if free(6.6, 1.6, True, r=0.25):  # a small round bush by the house
        k.ball(leaf, (6.62, 1.6, 0.26), (0.28, 0.28, 0.3))
    if free(21.0, 1.0, True):  # the mailbox
        k.box(wood, (21.0, 1.0, -0.02), (0.08, 0.08, 1.0))
        k.box(_m("mailbox", "#d62828", 0.35), (21.0, 1.0, 0.98), (0.26, 0.42, 0.24))
        k.cyl(_m("mailbox", "#d62828", 0.35), (21.0, 1.0, 1.22), 0.13, 0.13, 0.42, axis="y", seg=16)
        k.box(_m("flag", "#ffbe0b", 0.4), (21.15, 1.1, 1.05), (0.02, 0.04, 0.28))
    if free(11.2, 2.9, False):  # a watering can and a ball left on the grass
        can = _m("can", "#4cc9f0", 0.3, metal=0.3)
        k.cyl(can, (11.2, 2.9, 0), 0.12, 0.12, 0.22, seg=18).rod(
            can, (11.3, 2.9, 0.08), (11.5, 2.9, 0.28), 0.025, 0.035, 8
        )
        k.ball(_m("ball_y", "#ffd166", 0.4), (12.1, 3.2, 0.12), (0.12, 0.12, 0.12))
    k.build(bevel=0.006)


# ---------------------------------------------------------------- the soil face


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
    return [r for r in rects if r[1] - r[0] > 0.02 and r[3] - r[2] > 0.005]


def underground(
    x0: float,
    x1: float,
    z0: float,
    z1: float,
    y_face: float,
    avoid=(),
    roots_x=None,
    frames=None,
    focus=None,
    name: str = "dc_ug",
    seed: int = 5,
) -> None:
    """Things in the cut soil face (the face is the plane y = y_face, seen from -y; z1 is the top of the soil):
    strata bands, stones, roots hanging from the lawn, two earthworms, a fossil bone and an ammonite, an old bottle,
    a buried chest with coins, a crystal pocket and a mole in its burrow. Nothing goes inside the `avoid` rects
    (x0, x1, z0, z1): the tunnel, shaft and pit openings. `roots_x` limits the roots to these x ranges (under the
    lawn); `frames` (f0, f1) makes the worms crawl; `focus` (x0, x1) is where the cameras look: the special finds
    go there (and no deeper than 3 m), stones are thicker there."""
    if bpy.data.objects.get(name):
        return
    rng = random.Random(seed)
    k = Kit(name)
    y = y_face
    placed: list[tuple[float, float, float, float]] = []

    def clear(a, b, c, d, margin: float = 0.08, others: bool = True) -> bool:
        if a < x0 or b > x1 or c < z0 or d > z1 - 0.03:
            return False
        for hx0, hx1, hz0, hz1 in avoid:
            if a < hx1 + margin and b > hx0 - margin and c < hz1 + margin and d > hz0 - margin:
                return False
        return not (
            others
            and any(a < p1 + 0.05 and b > p0 - 0.05 and c < q1 + 0.05 and d > q0 - 0.05 for p0, p1, q0, q1 in placed)
        )

    fx0, fx1 = focus or (x0, x1)
    fx0, fx1 = max(x0, fx0), min(x1, fx1)

    def spot(w: float, h: float, zlo: float, zhi: float, tries: int = 600):
        zlo = max(zlo, z0, z1 - 3.0)
        if min(z1, zhi) - h <= zlo + h:
            return None
        for _ in range(tries):
            cx, cz = rng.uniform(fx0 + w, fx1 - w), rng.uniform(zlo + h, min(z1, zhi) - h)
            if clear(cx - w, cx + w, cz - h, cz + h):
                placed.append((cx - w, cx + w, cz - h, cz + h))
                return cx, cz
        return None

    # strata: wavy bands of other soils, thicker and thinner, broken where the openings are
    bands = (("#a57a52", "#8f6845"), ("#5a3a22", "#4a2f1b"), ("#93573a", "#7f4a30"), ("#7e6e60", "#6a5b4e"))
    zb, j = z1 - 0.45, 0
    while zb > z0 + 0.15:
        c1, c2 = bands[j % len(bands)]
        mat = _t(f"band{j % len(bands)}", c1, c2, scale=4.0, rough=0.95, bump=0.35)
        t0, p1, p2, p3 = rng.uniform(0.08, 0.24), rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6)

        def edge(x, zb=zb, t0=t0, p1=p1, p2=p2, p3=p3):
            zc = zb + 0.08 * math.sin(0.7 * x + p1) + 0.03 * math.sin(2.3 * x + p2)
            th = t0 * (1.0 + 0.45 * math.sin(1.3 * x + p3))
            return zc - th / 2, zc + th / 2

        quads, xa = [], x0
        while xa < x1 - 1e-6:
            xb = min(x1, xa + 0.12)
            (ab, at_), (bb, bt) = edge(xa), edge(xb)
            if clear(xa, xb, min(ab, bb), max(at_, bt), margin=0.02, others=False):
                quads.append(((xa, y - 0.004, ab), (xb, y - 0.004, bb), (xb, y - 0.004, bt), (xa, y - 0.004, at_)))
            xa = xb
        k.strip(mat, quads)
        if j % len(bands) == 3:  # a gravel band: pebbles along it
            for _ in range(int((x1 - x0) * 6)):
                gx = rng.uniform(x0, x1)
                lo, hi = edge(gx)
                gz = rng.uniform(lo, hi)
                r = rng.uniform(0.015, 0.035)
                if clear(gx - r, gx + r, gz - r, gz + r, margin=0.02, others=False):
                    k.ball(
                        _t("stone_g", "#a49d94", "#7d766e", scale=9.0, rough=0.8, bump=0.6),
                        (gx, y, gz),
                        (r * 1.3, 0.02, r),
                        sub=1,
                    )
        zb -= rng.uniform(0.5, 0.85)
        j += 1
    # stones of many sizes and three kinds, half sunk in the face
    kinds = (_t("stone_g", "#a49d94", "#7d766e", scale=9.0, rough=0.8, bump=0.6), _t("stone_s", "#ad9472", "#8f7859", scale=9.0, rough=0.85, bump=0.6),
             _t("stone_d", "#5d5753", "#46403c", scale=9.0, rough=0.7, bump=0.6))  # fmt: skip
    area = (x1 - x0) * (z1 - z0)
    for n in range(int(area * 1.6)):
        r = rng.choice((0.03, 0.04, 0.05, 0.06, 0.08, 0.1, 0.12, 0.15))
        cx = rng.uniform(fx0, fx1) if n % 2 else rng.uniform(x0, x1)
        cz = rng.uniform(z0, z1 - 0.1)
        if clear(cx - r, cx + r, cz - r, cz + r, margin=0.04, others=False):
            k.ball(
                rng.choice(kinds),
                (cx, y, cz),
                (r * rng.uniform(1.0, 1.5), rng.uniform(0.025, 0.06), r * rng.uniform(0.6, 1.0)),
                rot=(0, rng.uniform(-30, 30), 0),
                sub=2 if r > 0.05 else 1,
            )
    # roots hanging down from the lawn: a wiggly main root with side roots
    root = _t("root", "#c7a27a", "#a8835c", scale=30.0, rough=0.8, bump=0.2)
    for xa, xb in roots_x or ((x0, x1),):
        rx = xa + rng.uniform(0.1, 0.4)
        while rx < xb - 0.1:
            length = rng.uniform(0.3, 0.9)
            for hx0, hx1, _hz0, hz1 in avoid:  # stop short of an opening below
                if rx - 0.17 < hx1 and rx + 0.17 > hx0 and hz1 < z1:
                    length = min(length, z1 - hz1 - 0.06)
            if length >= 0.14 and clear(rx - 0.12, rx + 0.12, z1 - length, z1, margin=0.05, others=False):
                pts, px = [], rx
                for s in range(6):
                    pts.append((px, y - 0.02, z1 + 0.02 - length * s / 5))
                    px += rng.uniform(-0.05, 0.05)
                k.path(root, pts, 0.022, 0.004, seg=8)
                for s in (2, 3):
                    a = Vector(pts[s])
                    k.path(
                        root,
                        [tuple(a), tuple(a + Vector((rng.choice((-1, 1)) * 0.14, 0, -0.1)))],
                        0.009,
                        0.003,
                        seg=6,
                        joints=False,
                    )
            rx += rng.uniform(0.45, 0.9)
    # two earthworms
    pink = _m("worm", "#f4978e", 0.35)
    for w in range(2):
        at = spot(0.26, 0.08, z1 - 1.5, z1 - 0.25)
        if at is None:
            continue
        wk = Kit(f"{name}_worm{w}")
        cx, cz = at
        pts = [(cx - 0.22 + 0.055 * s, y - 0.03, cz + 0.04 * math.sin(s * 1.1 + w)) for s in range(9)]
        wk.path(pink, pts, 0.022, 0.016, seg=10)
        wk.ball(pink, pts[0], (0.024, 0.024, 0.024)).ball(pink, pts[-1], (0.017, 0.017, 0.017))
        wk.cyl(_m("worm_band", "#e5989b", 0.4), (pts[3][0], pts[3][1], pts[3][2]), 0.026, 0.026, 0.06, axis="x", seg=12)
        for s in range(4):  # a darker trail behind it
            k.ball(
                _m("trail", "#4a2e1b", 1.0),
                (cx + 0.26 + 0.07 * s, y - 0.004, cz + 0.02 * math.sin(s)),
                (0.04, 0.004, 0.02),
                sub=1,
            )
        worm = wk.build()
        if frames:
            f0, f1 = frames
            key(worm, "location", f0, (0, 0, 0))
            key(worm, "location", f1, (-0.12 if w == 0 else 0.1, 0, 0))
    # a fossil bone and an ammonite, deeper down
    bone = _m("bone", "#efe6d2", 0.6)
    at = spot(0.3, 0.1, z0, z1 - 1.0)
    if at:
        cx, cz = at
        k.rod(bone, (cx - 0.22, y - 0.01, cz - 0.03), (cx + 0.22, y - 0.01, cz + 0.03), 0.035)
        for sx in (-1, 1):
            for dz in (-0.04, 0.04):
                k.ball(bone, (cx + sx * 0.25, y - 0.01, cz + sx * 0.03 + dz), (0.05, 0.03, 0.045), sub=2)
    at = spot(0.17, 0.17, z0, z1 - 0.8)
    if at:
        cx, cz = at
        shell = _t("ammonite", "#d8c3a5", "#b9a07f", scale=25.0, rough=0.7, bump=0.5)
        for s, r in enumerate((0.15, 0.11, 0.075, 0.045)):
            k.cyl(shell, (cx + 0.02 * s, y - 0.01 - 0.008 * s, cz - 0.01 * s), r, r * 0.95, 0.03, axis="y", seg=28)
    # an old green bottle, lying at a slant
    at = spot(0.25, 0.1, z0, z1 - 0.5)
    if at:
        cx, cz = at
        glass, tilt = _m("bottle", "#3fa34d", 0.12, emit=0.15), (0, 18, 0)
        k.cyl(glass, (cx - 0.05, y - 0.01, cz - 0.01), 0.065, 0.065, 0.24, axis="x", seg=20, rot=tilt)
        k.cyl(glass, (cx + 0.11, y - 0.01, cz + 0.05), 0.065, 0.025, 0.08, axis="x", seg=20, rot=tilt)
        k.cyl(glass, (cx + 0.18, y - 0.01, cz + 0.075), 0.025, 0.025, 0.08, axis="x", seg=16, rot=tilt)
        k.cyl(
            _m("cork", "#b08968", 0.8), (cx + 0.23, y - 0.01, cz + 0.09), 0.027, 0.027, 0.04, axis="x", seg=12, rot=tilt
        )
        k.box(_m("note", "#fff1c1", 0.9), (cx - 0.05, y - 0.01, cz - 0.03), (0.14, 0.04, 0.06), rot=(0, 18, 0))
    # a buried chest with a few coins
    at = spot(0.3, 0.2, z0, z1 - 1.1)
    if at:
        cx, cz = at
        oak, gold = (
            _t("chest", "#8b5a2b", "#6f4520", scale=12.0, rough=0.6, bump=0.2, kind="wave"),
            _m("gold", "#ffc300", 0.25, metal=1.0),
        )
        k.box(oak, (cx, y + 0.04, cz - 0.15), (0.44, 0.2, 0.24), rot=(0, -10, 0))
        k.cyl(oak, (cx - 0.02, y + 0.04, cz + 0.12), 0.11, 0.11, 0.44, axis="x", seg=16, rot=(0, -10, 0))
        for dx in (-0.15, 0.15):
            k.box(gold, (cx + dx, y + 0.04, cz - 0.16 - dx * 0.17), (0.04, 0.21, 0.36), rot=(0, -10, 0))
        k.box(gold, (cx + 0.01, y - 0.065, cz + 0.0), (0.07, 0.02, 0.08), rot=(0, -10, 0))
        for s in range(4):
            k.cyl(
                gold,
                (cx + 0.3 + 0.05 * s, y - 0.01, cz - 0.17 + 0.03 * (s % 2)),
                0.032,
                0.032,
                0.012,
                axis="y",
                seg=16,
                rot=(0, 0, 0),
            )
    # a pocket of crystals
    at = spot(0.17, 0.15, z0, z1 - 0.9)
    if at:
        cx, cz = at
        k.ball(_m("geode", "#3b2a3f", 0.9), (cx, y - 0.002, cz), (0.17, 0.008, 0.14), sub=2)
        for s, (dx, dz, c) in enumerate(
            (
                (0, 0.12, "#c77dff"),
                (-0.09, 0.08, "#9d4edd"),
                (0.09, 0.09, "#4cc9f0"),
                (-0.05, 0.03, "#e0aaff"),
                (0.06, 0.02, "#c77dff"),
                (0.0, 0.05, "#72efdd"),
            )
        ):
            k.rod(
                _m(f"crystal{s % 4}", c, 0.08, emit=0.6),
                (cx, y - 0.01, cz - 0.06),
                (cx + dx, y - 0.04, cz + dz - 0.02),
                0.035,
                0.0,
                6,
            )
    # a mole at the end of its winding burrow
    at = spot(0.5, 0.14, z1 - 1.6, z1 - 0.3)
    if at:
        cx, cz = at
        burrow = _m("burrow", "#3b2415", 1.0)
        for s in range(10):
            k.ball(
                burrow, (cx - 0.45 + 0.09 * s, y - 0.002, cz + 0.06 * math.sin(s * 0.8)), (0.075, 0.004, 0.06), sub=1
            )
        mx, mz = cx + 0.42, cz + 0.06 * math.sin(9 * 0.8)
        fur = _t("mole", "#4a4e69", "#3a3d55", scale=60.0, rough=1.0, bump=0.3)
        k.ball(fur, (mx, y - 0.03, mz), (0.11, 0.06, 0.08)).ball(
            fur, (mx + 0.08, y - 0.04, mz + 0.03), (0.06, 0.05, 0.055)
        )
        k.ball(_m("mole_nose", "#ff8fab", 0.4), (mx + 0.14, y - 0.05, mz + 0.03), (0.025, 0.02, 0.018), sub=1)
        for dx in (0.02, 0.09):
            k.ball(_m("mole_nose", "#ff8fab", 0.4), (mx + dx, y - 0.07, mz - 0.06), (0.03, 0.015, 0.02), sub=1)
        k.ball(_m("dark", "#2c2f36", 0.4), (mx + 0.1, y - 0.085, mz + 0.06), (0.01, 0.006, 0.01), sub=1)
    k.build()
