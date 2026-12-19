# ruff: noqa: E501
"""The CONSTRUIR world (Dec 18, the owner: "nuevos mundos… con dos con varios elementos sirve"): ONE big plot that
many videos can reuse, where things are visibly built piece by piece. Left to right along the garden:
  the GARAGE (x -16..-7.4): a cut-open workshop with a workbench, a pegboard of tools, shelves of paint, tyres and a
      chain hoist; a go-kart is built in the middle, part after part (chassis, axles, wheels, engine, seat, body,
      steering wheel, spoiler, headlights);
  the HOUSE (x -6..6, cookies.py's doll's house): a ROLLER COASTER built through it, from a station in your bedroom,
      along the upstairs, out of the open front, down a drop and round a loop in the garden; your BEDROOM transforms
      (the bed folds up into the wall, a desk folds down, shelves slide out, a chair rolls in) and a hatch in the floor
      opens onto a SECRET SPIRAL SLIDE down into the kitchen;
  the LAKE (x 12..24, cut open like an aquarium): an UNDERWATER DOME on the lake bed, its ribs and glass panels set one
      by one, the water pumped out, the lights on and a den inside; fish, weed, rocks and bubbles round it, an access
      tube from a hut on the shore.
STAGES tell one sample story (hook … finale); params: stage (one of STAGES) or zone (garage | track | room | dome)
for a still of that zone finished. Textures, detailed people and water come from finish.py.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Matrix, Vector

from render_engines.cinematic.character import build_character
from render_engines.core.blender.animation import key, set_interpolation
from render_engines.custom import cookies as C
from render_engines.custom import finish as F
from render_engines.custom import parts as P
from render_engines.custom import santa as S
from render_engines.custom import worlds as W
from render_engines.custom.ramp import _camera

STAGES = ("hook", "garage", "car", "track", "ride", "room", "transform", "dome", "finale")
ZONES = {"garage": "car", "track": "ride", "room": "transform", "dome": "dome"}

UP, D, W2, H, SL = C.UP, C.D, C.W2, C.H, C.SLAB
GAR = (-15.8, -7.6, 0.0, 5.6, 3.2)  # garage inside: x0, x1, y0, y1, height
CAR = Vector((-11.6, 2.5, 0.0))  # where the go-kart is built (facing +x)
LAKE = (12.0, 24.0, -1.0, 8.0, -6.0)  # x0, x1, y0 (the cut), y1, bed z
DOME = Vector((18.0, 3.6, LAKE[4]))
DOME_R = 2.5
HATCH = (4.15, 5.75, 1.85, 3.25)  # the floor hatch over the secret slide (x0, x1, y0, y1)
HELIX = Vector((4.8, 1.9, 0.0))  # the spiral slide's axis
FRIEND = {"body": "#43a047", "accent": "#1e3a5f", "hair": "#1b1b1b", "legs": "#37474f"}


def _m(name, colour, rough=0.6, emit=0.0, metal=0.0):
    return P.mat(f"bd_{name}", colour, rough, emit=emit, metal=metal)


def _box(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    ob = P._mesh_object(name, [(mat, [((0, 0, 0), (x1 - x0, y1 - y0, z1 - z0))])])
    ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, z0)
    if bevel:
        P._bevel(ob, bevel)
    return ob


def _light(name, at, energy, colour=(1.0, 0.9, 0.78), size=0.2, kind="POINT", rot=(0, 0, 0)):
    lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, kind))
    lamp.data.energy, lamp.data.color = energy, colour
    if kind == "AREA":
        lamp.data.size = size
    else:
        lamp.data.shadow_soft_size = size
    lamp.location, lamp.rotation_euler = at, rot
    bpy.context.scene.collection.objects.link(lamp)
    return lamp


def _pop(ob, frame: int, over: float = 1.12, base=(1.0, 1.0, 1.0)) -> None:
    """Appear with a little bounce."""
    key(ob, "scale", max(1, frame - 1), (0.001, 0.001, 0.001))
    key(ob, "scale", frame + 4, tuple(b * over for b in base))
    key(ob, "scale", frame + 7, tuple(base))


def _drop_in(ob, frame: int, height: float = 1.6) -> None:
    """Come down from above and land with a bump."""
    end, size = Vector(ob.location), tuple(ob.scale)
    key(ob, "scale", max(1, frame - 2), (0.001,) * 3)
    key(ob, "scale", max(1, frame - 1), size)
    key(ob, "location", max(1, frame - 1), tuple(end + Vector((0, 0, height))))
    key(ob, "location", frame + 6, tuple(end - Vector((0, 0, 0.04))))
    key(ob, "location", frame + 9, tuple(end))


def _puff(name, at, frame: int, colour="#ffffff", n=8, r=0.4, emit=0.0, size=0.07):
    """A little burst of balls (dust, sparks, bubbles) that spreads out and vanishes."""
    ob = W.spheres(
        name,
        _m(f"puff_{colour[1:]}", colour, 0.8, emit=emit),
        [
            (math.cos(k * 2.4) * 0.5, math.sin(k * 2.4) * 0.5, 0.3 * math.sin(k * 1.3), size, size, size)
            for k in range(n)
        ],
        1,
    )
    ob.location = tuple(at)
    key(ob, "scale", max(1, frame - 1), (0.001,) * 3)
    key(ob, "scale", frame + 5, (r, r, r))
    key(ob, "scale", frame + 11, (r * 1.6, r * 1.6, r * 1.6))
    key(ob, "scale", frame + 14, (0.001,) * 3)
    key(ob, "location", frame, tuple(at))
    key(ob, "location", frame + 14, (at[0], at[1], at[2] + 0.3))
    return ob


def _ghost():
    """A see-through glowing blueprint material (the plan before it is built)."""
    m = bpy.data.materials.get("bd_ghost")
    if m:
        return m
    m = bpy.data.materials.new("bd_ghost")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out, mix = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeMixShader")
    clear, glow = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeEmission")
    glow.inputs["Color"].default_value = (0.25, 0.85, 1.0, 1.0)
    glow.inputs["Strength"].default_value = 4.0
    mix.inputs["Fac"].default_value = 0.55
    nt.links.new(clear.outputs[0], mix.inputs[1])
    nt.links.new(glow.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def _see_through(name: str, tint: str, gloss: float = 0.25, density: float = 0.0, absorb=(0.5, 0.82, 0.92)):
    """Glass you can light through (a transparent and a glossy layer, no refraction); with `density` it is also a
    block of water that tints what is inside it (volume absorption)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out, mix = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeMixShader")
    clear, shine = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeBsdfGlossy")
    clear.inputs["Color"].default_value = P.hex_to_linear(tint)
    shine.inputs["Roughness"].default_value = 0.04
    mix.inputs["Fac"].default_value = gloss
    if density:  # ripples on the surface, and the sky mirrored at a low angle (Fresnel)
        fres, top = nt.nodes.new("ShaderNodeFresnel"), nt.nodes.new("ShaderNodeMath")
        fres.inputs["IOR"].default_value = 1.33
        top.operation = "MAXIMUM"
        top.inputs[1].default_value = gloss
        nt.links.new(fres.outputs["Fac"], top.inputs[0])
        geo, inside = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeMath")
        inside.operation = "SUBTRACT"  # seen from inside the water: no mirror, just clear
        nt.links.new(top.outputs[0], inside.inputs[0])
        nt.links.new(geo.outputs["Backfacing"], inside.inputs[1])
        clamp = nt.nodes.new("ShaderNodeClamp")
        nt.links.new(inside.outputs[0], clamp.inputs["Value"])
        nt.links.new(clamp.outputs[0], mix.inputs["Fac"])
        wave, bump, coord = (
            nt.nodes.new("ShaderNodeTexNoise"),
            nt.nodes.new("ShaderNodeBump"),
            nt.nodes.new("ShaderNodeTexCoord"),
        )
        wave.inputs["Scale"].default_value = 1.6
        bump.inputs["Strength"].default_value = 0.25
        nt.links.new(coord.outputs["Object"], wave.inputs["Vector"])
        nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], shine.inputs["Normal"])
        vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
        vol.inputs["Color"].default_value = (*absorb, 1.0)
        vol.inputs["Density"].default_value = density
        nt.links.new(vol.outputs[0], out.inputs["Volume"])
    nt.links.new(clear.outputs[0], mix.inputs[1])
    nt.links.new(shine.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- a small mesh builder for swept shapes


class _Mesh:
    """Tubes along a path (rails, slides, ribs), oriented boxes (sleepers) and posts, in one object."""

    def __init__(self) -> None:
        self.v: list = []
        self.f: list = []
        self.mi: list = []

    def tube(self, pts, frames, off_l: float, off_n: float, r: float, mi: int, seg: int = 8, arc=(0.0, 2 * math.pi)):
        start = len(self.v)
        closed = arc[1] - arc[0] >= 2 * math.pi - 1e-6
        ring = seg if closed else seg + 1
        for p, (_t, rt, n) in zip(pts, frames, strict=True):
            c = p + rt * off_l + n * off_n
            for k in range(ring):
                a = arc[0] + (arc[1] - arc[0]) * k / seg
                self.v.append(tuple(c + r * (math.cos(a) * rt + math.sin(a) * n)))
        for i in range(len(pts) - 1):
            for k in range(seg):
                a0, a1 = start + i * ring + k, start + i * ring + (k + 1) % ring
                b0, b1 = a0 + ring, a1 + ring
                self.f.append((a0, a1, b1, b0))
                self.mi.append(mi)

    def obox(self, c, ax, ay, az, mi: int):
        """A box centred at c with half axes ax, ay, az (Vectors)."""
        s = len(self.v)
        for dz in (-1, 1):
            for dy in (-1, 1):
                for dx in (-1, 1):
                    self.v.append(tuple(c + ax * dx + ay * dy + az * dz))
        for q in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            self.f.append(tuple(s + i for i in q))
            self.mi.append(mi)

    def post(self, a, b, r: float, mi: int, seg: int = 8):
        a, b = Vector(a), Vector(b)
        t = (b - a).normalized()
        rt = t.orthogonal().normalized()
        n = t.cross(rt)
        self.tube([a, b], [(t, rt, n), (t, rt, n)], 0.0, 0.0, r, mi, seg)

    def obj(self, name: str, mats: list, origin=(0, 0, 0), smooth: bool = True):
        o = Vector(origin)
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(Vector(v) - o) for v in self.v], [], self.f)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.mi)
        if smooth:
            me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        ob = bpy.data.objects.new(name, me)
        ob.location = o
        bpy.context.scene.collection.objects.link(ob)
        return ob


def _catmull(points, n_per: int = 12) -> list:
    pts = [Vector(p) for p in points]
    ext = [pts[0], *pts, pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n_per):
            t = k / n_per
            out.append(
                0.5
                * (
                    (2 * p1)
                    + (-p0 + p2) * t
                    + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t**3
                )
            )
    out.append(pts[-1])
    return out


def _resample(points, ds: float) -> list:
    """Even spacing along a polyline."""
    out, carry = [Vector(points[0])], 0.0
    for a, b in zip(points, points[1:], strict=False):
        a, b = Vector(a), Vector(b)
        seg = (b - a).length
        d = ds - carry
        while d <= seg:
            out.append(a.lerp(b, d / seg))
            d += ds
        carry = seg - (d - ds)
    if (out[-1] - Vector(points[-1])).length > ds * 0.3:
        out.append(Vector(points[-1]))
    return out


def _frames(pts, up=Vector((0, 0, 1))) -> list:
    """(tangent, right, up) along a path by parallel transport, so loops and spirals don't twist."""
    out, right = [], None
    for i in range(len(pts)):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        t = (b - a).normalized()
        if right is None:
            right = t.cross(up).normalized()
        right = (right - t * right.dot(t)).normalized()
        out.append((t, right, right.cross(t)))
    return out


# ---------------------------------------------------------------- the plot: lawn with a lake hole, garden bits


def _ground(stage: str) -> None:
    ob = bpy.data.objects.get("w_ground")
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
    lawn = F.tex_mat("bd_lawn", "#69b04f", "#86c868", scale=1.2, rough=0.95, bump=0.15)
    x0, x1, y0, y1, bed = LAKE
    big = 300.0
    fx0, fx1 = x0 - 3.0, x1 + 3.0  # the earth block round the lake
    pieces = [
        ((-big + fx0) / 2, 0, fx0 + big, 2 * big),
        ((fx1 + big) / 2, 0, big - fx1, 2 * big),
        ((fx0 + x0) / 2, (y0 + big) / 2, x0 - fx0, big - y0),
        ((x1 + fx1) / 2, (y0 + big) / 2, fx1 - x1, big - y0),
        ((x0 + x1) / 2, (y1 + big) / 2, x1 - x0, big - y1),
    ]
    if stage != "dome":  # the lawn in front of the lake (the dome's camera stands in the cut there)
        pieces.append(((fx0 + fx1) / 2, (y0 - big) / 2, fx1 - fx0, big + y0))
    P._mesh_object("bd_lawn", [(lawn, [((cx, cy, -0.12), (sx, sy, 0.1)) for cx, cy, sx, sy in pieces])])
    # the earth round the lake, cut open at the front: soil, a sandy bed, rocky back
    soil = F.tex_mat("bd_soil", "#8a5a36", "#6e4428", scale=2.5, rough=0.95, bump=0.5)
    sand = F.tex_mat("bd_sand", "#e8d29b", "#d2b878", scale=6.0, rough=0.95, bump=0.4)
    rock = F.tex_mat("bd_rock", "#5e7f86", "#46636b", scale=2.0, rough=0.9, bump=0.6)
    lo = bed - 3.0
    P._mesh_object(
        "bd_earth",
        [
            (soil, [((x0 - 1.5, (y0 + y1 + 2) / 2, lo), (3.0, y1 - y0 + 2, -lo - 0.02)),
                    ((x1 + 1.5, (y0 + y1 + 2) / 2, lo), (3.0, y1 - y0 + 2, -lo - 0.02)),
                    (((x0 + x1) / 2, (y0 + y1 + 2) / 2, lo), (x1 - x0, y1 - y0 + 2, bed - 0.45 - lo))]),
            (sand, [(((x0 + x1) / 2, (y0 + y1) / 2, bed - 0.45), (x1 - x0, y1 - y0, 0.45))]),
            (rock, [(((x0 + x1) / 2, y1 + 1.0, bed), (x1 - x0, 2.0, -bed - 0.02))]),
        ],
    )  # fmt: skip
    # driveway, garden path, bushes, trees, a fence at the back
    paving = F.tex_mat("bd_paving", "#c9c4bb", "#b3ada3", scale=3.0, rough=0.9, bump=0.2)
    P._mesh_object(
        "bd_drive", [(paving, [((-11.7, -6.0, -0.03), (6.0, 12.0, 0.04)), ((0.0, -2.0, -0.03), (1.4, 4.0, 0.04))])]
    )
    leaf = F.tex_mat("bd_leaf", "#3f9a45", "#5fbf5a", scale=6.0, rough=0.9, bump=0.4)
    W.spheres(
        "bd_bushes",
        leaf,
        [
            (x, y, 0.35, 0.55, 0.45, 0.45)
            for x, y in ((-6.9, -0.6), (6.9, -0.6), (-17.0, -0.8), (10.6, 6.5), (-5.0, 6.3), (25.6, -2.0))
        ],
    )
    trunk = F.tex_mat("bd_bark", "#7a5233", "#5e3d24", scale=10.0, rough=0.9, bump=0.4, kind="wave")
    trees = ((-19.0, 2.0), (10.2, 9.5), (27.0, 4.0), (-3.0, 10.0))
    W.cones("bd_trunks", trunk, [(x, y, 0, 0.22, 0.16, 2.4) for x, y in trees], 10)
    W.spheres(
        "bd_crowns",
        leaf,
        [
            (x + dx, y + dy, 2.9 + dz, 1.1, 1.1, 1.0)
            for x, y in trees
            for dx, dy, dz in ((0, 0, 0.3), (0.6, 0.3, -0.2), (-0.5, -0.2, -0.1))
        ],
    )
    white = _m("fence", "#ffffff", 0.6)
    P._mesh_object(
        "bd_fence",
        [
            (
                white,
                [((x, 9.0, 0), (0.12, 0.08, 1.0)) for x in range(-20, 30)]
                + [((5.0, 9.0, 0.55), (50.0, 0.06, 0.1)), ((5.0, 9.0, 0.85), (50.0, 0.06, 0.1))],
            )
        ],
    )
    flowers = [(x, -0.6 + 0.25 * math.sin(x * 3), 0.25, 0.08, 0.08, 0.08) for x in [-6.0 + 0.4 * i for i in range(3)]]
    W.spheres(
        "bd_flowers",
        _m("flower", "#ff6f91", 0.6),
        flowers + [(f[0] + 13.2, f[1], f[2], 0.08, 0.08, 0.08) for f in flowers],
    )


# ---------------------------------------------------------------- the garage and the go-kart


def _garage() -> None:
    x0, x1, y0, y1, h = GAR
    concrete = F.tex_mat("bd_concrete", "#bdb9b2", "#a7a39b", scale=3.0, rough=0.8, bump=0.15)
    wall = F.tex_mat("bd_gwall", "#cfdfe6", "#bfd2da", scale=4.0, rough=0.9, bump=0.1)
    white = C._m("cut", "#f7f4ee", 0.8)
    P._mesh_object(
        "bd_garage",
        [
            (concrete, [(((x0 + x1) / 2, (y0 + y1) / 2, -0.3), (x1 - x0 + 0.4, y1 - y0 + 0.4, 0.32))]),
            (wall, [(((x0 + x1) / 2, y1 + 0.05, 0.02), (x1 - x0, 0.1, h))]),
            (white, [((x0 - 0.1, (y0 + y1) / 2, 0.02), (0.2, y1 - y0 + 0.4, h)), ((x1 + 0.1, (y0 + y1) / 2, 0.02), (0.2, y1 - y0 + 0.4, h)),
                     (((x0 + x1) / 2, (y0 + y1) / 2 + 0.1, h), (x1 - x0 + 0.6, y1 - y0 + 0.6, 0.25)),
                     (((x0 + x1) / 2, y1 + 0.2, 0.02), (x1 - x0 + 0.4, 0.2, h))]),
        ],
    )  # fmt: skip
    W._gable("bd_groof", (x0 + x1) / 2, (y0 + y1) / 2 + 0.1, x1 - x0 + 0.6, y1 - y0 + 0.4, h + 0.25, 1.2, "#8fa0ae")
    door = W.cones("bd_door", _m("door", "#8fa3b0", 0.4, metal=0.5), [(0, 0, -(x1 - x0) / 2, 0.22, 0.22, x1 - x0)], 20)
    door.location, door.rotation_euler = ((x0 + x1) / 2, 0.15, h - 0.25), (0, math.radians(90), 0)
    wood = F.tex_mat("bd_bench", "#c99a62", "#a97c49", scale=10.0, rough=0.6, bump=0.15, kind="wave")
    dark, red = _m("tool", "#37474f", 0.35, metal=0.8), _m("red", "#e53935", 0.4)
    peg = F.tex_mat("bd_peg", "#d9b98c", "#c9a777", scale=30.0, rough=0.8, bump=0.3)
    bx0, bx1 = x0 + 0.4, x0 + 3.4
    P._mesh_object(
        "bd_bench",
        [
            (wood, [(((bx0 + bx1) / 2, y1 - 0.35, 0.86), (bx1 - bx0, 0.7, 0.08)), (((bx0 + bx1) / 2, y1 - 0.35, 0.25), (bx1 - bx0 - 0.1, 0.6, 0.05))]
             + [((bx0 + 0.08 + sx * (bx1 - bx0 - 0.16), y1 - 0.35 + sy * 0.28, 0), (0.08, 0.08, 0.86)) for sx in (0, 1) for sy in (-1, 1)]),
            (peg, [(((bx0 + bx1) / 2, y1 - 0.04, 1.15), (bx1 - bx0, 0.05, 1.25))]),
            (dark, [((bx0 + 0.5, y1 - 0.1, 1.9), (0.06, 0.05, 0.5)), ((bx0 + 0.5, y1 - 0.1, 2.3), (0.26, 0.05, 0.1)),  # hammer
                    ((bx0 + 1.1, y1 - 0.1, 1.6), (0.05, 0.05, 0.7)), ((bx0 + 1.1, y1 - 0.1, 2.25), (0.16, 0.05, 0.12)),  # wrench
                    ((bx0 + 1.7, y1 - 0.1, 1.5), (0.4, 0.05, 0.25)), ((bx0 + 2.4, y1 - 0.1, 1.6), (0.05, 0.05, 0.6)),
                    ((bx0 + 2.7, y1 - 0.1, 1.6), (0.05, 0.05, 0.5)), ((bx0 + 1.0, y1 - 0.35, 0.94), (0.3, 0.2, 0.18))]),  # vice
            (red, [((bx1 + 0.9, y1 - 0.4, 0), (0.8, 0.6, 1.0)), ((bx1 + 0.9, y1 - 0.4, 1.0), (0.75, 0.55, 0.12))]),
            (_m("drawer", "#b71c1c", 0.4), [((bx1 + 0.9, y1 - 0.71, 0.15 + 0.22 * k), (0.7, 0.02, 0.16)) for k in range(4)]),
        ],
    )  # fmt: skip
    # shelves of paint on the right wall, a stack of tyres, a ceiling lamp and a chain hoist
    shelf = _m("shelf", "#90a4ae", 0.4, metal=0.6)
    P._mesh_object(
        "bd_shelf",
        [
            (
                shelf,
                [((x1 - 0.3, 3.6, z), (0.5, 2.6, 0.04)) for z in (0.5, 1.2, 1.9)]
                + [((x1 - 0.3, 3.6 + sy * 1.28, 0), (0.05, 0.05, 2.0)) for sy in (-1, 1)],
            )
        ],
    )
    cans = []
    for i, z in enumerate((0.52, 1.22, 1.92)):
        cans += [(x1 - 0.3, 2.6 + 0.42 * k + 0.1 * i, z, 0.11, 0.11, 0.24) for k in range(5)]
    for i, colour in enumerate(("#1e88e5", "#fdd835", "#43a047", "#e53935", "#8e24aa")):
        W.cones(f"bd_cans{i}", _m(f"can{i}", colour, 0.35), cans[i::5], 14)
    tyre = _m("tyre", "#202124", 0.85)
    W.cones("bd_tyres", tyre, [(x1 - 0.7, 0.8, 0.22 * k, 0.33, 0.33, 0.2) for k in range(4)], 24)
    W.cones("bd_tyrehole", _m("hole", "#0d0d0d", 1.0), [(x1 - 0.7, 0.8, 0.0, 0.17, 0.17, 0.89)], 16)
    _box(
        "bd_lamp",
        _m("tube", "#ffffff", 0.3, emit=6.0),
        CAR.x - 0.9,
        CAR.x + 0.9,
        CAR.y - 0.08,
        CAR.y + 0.08,
        h - 0.12,
        h - 0.06,
    )
    _light("bd_glight", (CAR.x, CAR.y - 0.6, h - 0.2), 320, (1.0, 0.95, 0.88), 2.0, "AREA")
    _light("bd_gfill", (CAR.x, -9.0, 3.5), 900, (1.0, 0.95, 0.9), 6.0, "AREA", (math.radians(70), 0, 0))
    _box("bd_beam", _m("beam", "#ffb300", 0.5), x0 + 0.4, x1 - 0.4, CAR.y - 0.08, CAR.y + 0.08, h - 0.4, h - 0.25)


def _wheel(name, mat_tyre, mat_rim, at, ghost=None):
    tyre = W.cones(name, ghost or mat_tyre, [(0, 0, -0.11, 0.3, 0.3, 0.22)], 24)
    rim = W.cones(f"{name}_rim", ghost or mat_rim, [(0, 0, -0.12, 0.17, 0.17, 0.24)], 16)
    cap = W.spheres(f"{name}_cap", ghost or mat_rim, [(0, 0, 0.13 if at[1] < 0 else -0.13, 0.07, 0.07, 0.04)])
    for ob in (rim, cap):
        ob.parent = tyre
    tyre.location, tyre.rotation_euler = at, (math.radians(90), 0, 0)
    return tyre


def _kart(prefix: str, at, ghost=None) -> dict:
    """The go-kart, in parts under one root (facing +x): each part can be popped in on its own."""
    root = P._empty(f"{prefix}_root", tuple(at))
    paint = ghost or P.mat("bd_paint", "#19b5c9", 0.25)
    paint2 = ghost or _m("stripe", "#ffffff", 0.3)
    metal = ghost or _m("chassis", "#455a64", 0.35, metal=0.8)
    chrome = ghost or _m("chrome", "#cfd8dc", 0.15, metal=1.0)
    seat = ghost or _m("seat", "#e53935", 0.5)
    tyre, rim = ghost or _m("ktyre", "#1d1d1f", 0.8), ghost or _m("rim", "#ffca28", 0.3, metal=0.4)
    parts = {
        "chassis": P._mesh_object(
            f"{prefix}_chassis",
            [
                (
                    metal,
                    [
                        ((0, 0, 0.25), (2.3, 0.9, 0.08)),
                        ((0, 0.42, 0.25), (2.3, 0.08, 0.14)),
                        ((0, -0.42, 0.25), (2.3, 0.08, 0.14)),
                    ],
                )
            ],
        ),
        "axles": W.cones(f"{prefix}_axles", metal, [(sx * 0.8, 0, -0.62, 0.035, 0.035, 1.24) for sx in (-1, 1)], 10),
        "engine": P._mesh_object(
            f"{prefix}_engine",
            [(chrome, [((-0.85, 0, 0.33), (0.5, 0.6, 0.34))]), (metal, [((-0.85, 0, 0.67), (0.36, 0.5, 0.06))])],
        ),
        "pipes": W.cones(f"{prefix}_pipes", chrome, [(sy * 0.18, 0, 0, 0.05, 0.06, 0.45) for sy in (-1, 1)], 12),
        "seat": P._mesh_object(
            f"{prefix}_seat", [(seat, [((-0.2, 0, 0.33), (0.5, 0.56, 0.12)), ((-0.47, 0, 0.33), (0.1, 0.56, 0.62))])]
        ),
        "nose": W.spheres(f"{prefix}_nose", paint, [(0.72, 0, 0.42, 0.68, 0.46, 0.22)]),
        "pods": P._mesh_object(
            f"{prefix}_pods",
            [
                (paint, [((-0.15, sy * 0.53, 0.28), (1.2, 0.2, 0.3)) for sy in (-1, 1)]),
                (paint2, [((-0.15, sy * 0.635, 0.38), (1.1, 0.02, 0.07)) for sy in (-1, 1)]),
            ],
        ),
        "stripe": P._mesh_object(f"{prefix}_stripe", [(paint2, [((0.75, 0, 0.62), (1.0, 0.16, 0.04))])]),
        "column": W.cones(f"{prefix}_column", metal, [(0, 0, 0, 0.025, 0.025, 0.55)], 8),
        "spoiler": P._mesh_object(
            f"{prefix}_spoiler",
            [
                (paint, [((-1.12, 0, 0.98), (0.38, 1.2, 0.05))]),
                (metal, [((-1.05, sy * 0.35, 0.4), (0.05, 0.05, 0.6)) for sy in (-1, 1)]),
            ],
        ),
        "lights": W.spheres(
            f"{prefix}_lights",
            ghost or _m("headlight", "#fff6d5", 0.2, emit=0.0),
            [(1.33, sy * 0.24, 0.48, 0.07, 0.09, 0.07) for sy in (-1, 1)],
        ),
    }
    parts["pipes"].location, parts["pipes"].rotation_euler = (-1.1, 0, 0.42), (0, math.radians(-90), 0)
    parts["axles"].location, parts["axles"].rotation_euler = (0, 0, 0.3), (math.radians(90), 0, 0)
    parts["column"].location, parts["column"].rotation_euler = (0.05, 0, 0.42), (0, math.radians(-35), 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.03, major_segments=24, minor_segments=8)
    sw = bpy.context.object
    sw.name = f"{prefix}_steer"
    sw.data.materials.append(ghost or _m("steer", "#212121", 0.5))
    sw.location, sw.rotation_euler = (0.38, 0, 0.88), (0, math.radians(-55), 0)
    parts["steer"] = sw
    wheels = []
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        wheels.append(_wheel(f"{prefix}_wheel{i}", tyre, rim, (sx * 0.8, sy * 0.66, 0.3), ghost))
    parts["wheels"] = wheels
    for k, ob in parts.items():
        for o in ob if k == "wheels" else [ob]:
            o.parent = root
            if o.type == "MESH" and k in ("chassis", "engine", "seat", "pods", "spoiler", "stripe") and not ghost:
                P._bevel(o, 0.02)
    if ghost:
        for o in root.children_recursive:
            if o.type == "MESH":
                md = o.modifiers.new("wire", "WIREFRAME")
                md.thickness = 0.018
    parts["root"] = root
    return parts


def _headlights_on(frame: int) -> None:
    m = bpy.data.materials["bd_headlight"]
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    s = bsdf.inputs["Emission Strength"]
    s.default_value = 0.0
    s.keyframe_insert("default_value", frame=frame - 1)
    s.default_value = 6.0
    s.keyframe_insert("default_value", frame=frame + 2)
    col = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
    col.default_value = (1.0, 0.95, 0.8, 1.0)


def _spin_wheels(kart: dict, f_a: int, f_b: int, turns: float) -> None:
    for w in kart["wheels"]:
        key(w, "rotation_euler", f_a, (math.radians(90), 0, 0))
        key(w, "rotation_euler", f_b, (math.radians(90), turns * 2 * math.pi, 0))
        set_interpolation(w, "LINEAR", "rotation_euler")


# ---------------------------------------------------------------- the roller coaster through the house


def _track_path() -> list:
    pre = [(5.3, 1.3, UP + 0.5), (3.0, 1.3, UP + 0.5), (0.0, 1.3, UP + 0.5), (-2.6, 1.25, UP + 0.48), (-4.3, 0.4, UP + 0.32),
           (-4.9, -1.5, UP - 0.45), (-4.2, -3.9, 1.7), (-2.3, -5.7, 0.8), (0.4, -6.2, 0.7), (2.4, -6.2, 0.7)]  # fmt: skip
    cx, cz, r = 3.6, 0.7 + 1.55, 1.55
    loop = []
    for k in range(1, 72):
        th = -math.pi / 2 + 2 * math.pi * k / 72
        loop.append(Vector((cx + r * math.cos(th), -6.2 + 0.85 * k / 72, cz + r * math.sin(th))))
    post = [(cx, -5.35, 0.7), (5.6, -5.3, 0.72), (7.8, -4.6, 0.9), (9.2, -3.2, 1.0), (9.6, -1.8, 1.0)]
    pts = _catmull(pre, 10)[:-1] + [Vector((cx, -6.2, 0.7))] + loop + _catmull(post, 10)
    return _resample(pts, 0.12)


def _floor_under(p) -> float:
    if abs(p.x) < W2 + 0.1 and 0 < p.y < D:
        return UP if p.z > UP else 0.0
    return 0.0


def _track(name: str, n_seg: int, frames_in=None, ghost=None) -> tuple:
    """The coaster in n_seg pieces (each grows out from where the last one ended, if frames_in is given)."""
    pts = _track_path()
    fr = _frames(pts)
    red = ghost or _m("rail", "#e53935", 0.3, metal=0.3)
    white = ghost or _m("sleeper", "#f5f5f5", 0.5)
    post = ghost or _m("post", "#ffb300", 0.45, metal=0.3)
    per = len(pts) // n_seg + 1
    obs = []
    for s in range(n_seg):
        i0, i1 = s * per, min(len(pts) - 1, (s + 1) * per)
        if i0 >= i1:
            break
        sl, fl = pts[i0 : i1 + 1], fr[i0 : i1 + 1]
        mb = _Mesh()
        for off in (-0.28, 0.28):
            mb.tube(sl, fl, off, 0.0, 0.045, 0, 8)
        mb.tube(sl, fl, 0.0, -0.16, 0.07, 0, 8)
        for j in range(0, len(sl), 3):
            t, rt, n = fl[j]
            mb.obox(sl[j] - n * 0.07, rt * 0.34, t * 0.04, n * 0.03, 1)
        for j in range(0, len(sl), 12):
            p, (_t, _rt, n) = sl[j], fl[j]
            if n.z > 0.85 and p.z - _floor_under(p) > 0.35:
                mb.post((p.x, p.y, _floor_under(p)), p - n * 0.16, 0.06, 2, 10)
        ob = mb.obj(f"{name}{s}", [red, white, post], sl[0])
        if ghost:
            md = ob.modifiers.new("wire", "WIREFRAME")
            md.thickness = 0.015
        if frames_in is not None:
            _pop(ob, frames_in[s], 1.04)
        obs.append(ob)
    return pts, fr, obs


def _cart(name: str, body: str = "#ffca28"):
    """The coaster car: local +y forward, rails under it."""
    root = P._empty(f"{name}_root")
    paint, trim = _m("cart", body, 0.3), _m("carttrim", "#e53935", 0.35)
    shell = P._mesh_object(
        f"{name}_shell",
        [(paint, [((0, 0, 0.1), (0.78, 1.1, 0.42)), ((0, 0.5, 0.1), (0.78, 0.2, 0.58))]),
         (trim, [((0, 0, 0.52), (0.82, 1.14, 0.05)), ((0, -0.55, 0.1), (0.8, 0.06, 0.62))]),
         (_m("cartseat", "#3949ab", 0.6), [((0, -0.1, 0.32), (0.62, 0.7, 0.06)), ((0, -0.45, 0.32), (0.62, 0.08, 0.5))])],
    )  # fmt: skip
    P._bevel(shell, 0.04)
    W.spheres(
        f"{name}_lamp",
        _m("cartlamp", "#fff59d", 0.2, emit=3.0),
        [(sx * 0.25, 0.62, 0.45, 0.06, 0.04, 0.06) for sx in (-1, 1)],
    ).parent = root
    wh = W.cones(f"{name}_wheels", _m("cartwheel", "#424242", 0.5), [(0, 0, -0.45, 0.08, 0.08, 0.9)], 12)
    wh.rotation_euler, wh.location = (0, math.radians(90), 0), (0, 0.3, 0.05)
    shell.parent = wh.parent = root
    return root


def _ride(root, pts, frs, f_a: int, f_b: int, s_a: float, s_b: float) -> None:
    """Move the cart along the track (s = fraction of its length), keyed every other frame, gaining speed."""
    prev = None
    n = len(pts) - 1
    for f in range(f_a, f_b + 1, 2):
        u = (f - f_a) / max(1, f_b - f_a)
        s = s_a + (s_b - s_a) * (0.55 * u + 0.45 * u * u)
        i = min(n - 1, int(s * n))
        w = s * n - i
        p = pts[i].lerp(pts[i + 1], w)
        t, rt, nn = frs[i]
        rot = Matrix(((rt.x, t.x, nn.x), (rt.y, t.y, nn.y), (rt.z, t.z, nn.z)))
        e = rot.to_euler("XYZ", prev) if prev else rot.to_euler("XYZ")
        prev = e
        key(root, "location", f, tuple(p + nn * 0.1))
        key(root, "rotation_euler", f, tuple(e))
    set_interpolation(root, "LINEAR", "location")


def _rider(cart, frame: int, name: str = "hero", palette=None):
    you = (
        S._you((0, 0, 0), 0.0, frame)
        if name == "hero"
        else build_character(name, palette, (0, 0, 0), hat=False, scale=0.78)
    )
    you.sit(frame)
    you.root.parent = cart
    you.root.location = (0, -0.18, 0.2)
    key(you.root, "location", frame, (0, -0.18, 0.2))
    key(you.root, "rotation_euler", frame, (0, 0, 0))
    return you


# ---------------------------------------------------------------- the bedroom that transforms, the secret slide


def _house_hole() -> None:
    """cookies.py's house frame again, with a hatch hole through the bedroom floor for the slide."""
    bpy.data.objects.remove(bpy.data.objects["ck_house"], do_unlink=True)
    m = bpy.data.materials
    white, wood = m["ck_cut"], m["ck_floor"]
    w = W2
    x0, x1, y0, y1 = HATCH
    fx0, fx1, fy0, fy1 = -w - 0.2, w + 0.2, -0.1, D + 0.1
    slabs = [((0, D / 2, z - SL), (2 * w + 0.4, D + 0.2, SL)) for z in (0.0, 2 * UP)]
    for a, b, c, d in ((fx0, x0, fy0, fy1), (x1, fx1, fy0, fy1), (x0, x1, fy0, y0), (x0, x1, y1, fy1)):
        slabs.append((((a + b) / 2, (c + d) / 2, UP - SL), (b - a, d - c, SL)))
    floors = [((0, D / 2, 0), (2 * w, D, 0.03))]
    for a, b, c, d in ((-w, x0, 0, D), (x1, w, 0, D), (x0, x1, 0, y0), (x0, x1, y1, D)):
        floors.append((((a + b) / 2, (c + d) / 2, UP), (b - a, d - c, 0.03)))
    walls = {m["ck_wall_k"]: [], m["ck_wall_l"]: [], m["ck_wall_b"]: [], m["ck_wall_h"]: []}
    for z, right, left in ((0.0, "ck_wall_k", "ck_wall_l"), (UP, "ck_wall_b", "ck_wall_h")):
        walls[m[right]].append(((w / 2, D + 0.1, z), (w, 0.2, H)))
        walls[m[left]].append(((-w / 2, D + 0.1, z), (w, 0.2, H)))
    cut = [((sx * (w + 0.1), D / 2, z), (0.2, D + 0.2, H)) for sx in (-1, 1) for z in (0.0, UP)]
    cut += [((0, 3.4, z), (0.2, 3.2, H)) for z in (0.0, UP)] + [((0, 0.4, z), (0.2, 0.8, H)) for z in (0.0, UP)]
    cut += [((0, 1.4, z + 2.2), (0.2, 1.2, H - 2.2)) for z in (0.0, UP)]
    house = P._mesh_object("ck_house", [(white, slabs + cut), (wood, floors), *[(mt, b) for mt, b in walls.items()]])
    P._bevel(house, 0.01)


def _bedroom(stage: str, at) -> dict:
    """Your bedroom with a fold-up bed, a fold-down desk, sliding shelves, a chair and a big red button. In "room"
    it all transforms; after that it stays transformed."""
    z = UP
    done = stage in ("transform",)
    play = stage == "room"
    wood = F.tex_mat("bd_cab", "#e7c79b", "#d2ad7c", scale=9.0, rough=0.6, bump=0.12, kind="wave")
    duvet = F.tex_mat("bd_duvet", "#ff8a3d", "#f2701f", scale=22.0, rough=0.9, bump=0.3)
    # the cabinet round the bed, on the back wall
    bx0, bx1, depth = 0.7, 2.3, 0.5
    P._mesh_object(
        "bd_cabinet",
        [(wood, [((bx0 - 0.05, D - depth / 2, z), (0.1, depth, 2.3)), ((bx1 + 0.05, D - depth / 2, z), (0.1, depth, 2.3)),
                 (((bx0 + bx1) / 2, D - depth / 2, z + 2.3), (bx1 - bx0 + 0.2, depth, 0.1))]),
         (_m("poster", "#7e57c2", 0.8), [(((bx0 + bx1) / 2, D - 0.02, z + 1.1), (1.0, 0.03, 1.3))]),
         (_m("star", "#ffd54f", 0.5, emit=0.8), [(((bx0 + bx1) / 2, D - 0.05, z + 1.55), (0.4, 0.03, 0.4))])],
    )  # fmt: skip
    pivot = P._empty("bd_bedpivot", ((bx0 + bx1) / 2, D - depth, z + 0.32))
    bed = P._mesh_object(
        "bd_bed",
        [(wood, [((0, -1.0, -0.32), (bx1 - bx0 - 0.04, 2.0, 0.3))]),
         (_m("mattress", "#ffffff", 0.9), [((0, -1.0, -0.02), (bx1 - bx0 - 0.1, 1.94, 0.14))]),
         (duvet, [((0, -1.15, 0.12), (bx1 - bx0 - 0.06, 1.6, 0.08))]),
         (_m("pillow", "#bbdefb", 0.9), [((0, -0.25, 0.12), (0.9, 0.35, 0.14))]),
         (_m("underside", "#4fc3f7", 0.6), [((0, -1.0, -0.34), (bx1 - bx0 - 0.2, 1.8, 0.02))])],
    )  # fmt: skip
    P._bevel(bed, 0.03)
    bed.parent = pivot
    # the desk: a panel hinged low on the wall that folds down, with a screen and a lamp that pop on
    dx0, dx1 = 3.3, 5.1
    hinge = P._empty("bd_deskhinge", ((dx0 + dx1) / 2, D - 0.04, z + 0.76))
    desk = P._mesh_object(
        "bd_desk",
        [
            (wood, [((0, -0.4, -0.04), (dx1 - dx0, 0.8, 0.05))]),
            (_m("deskedge", "#ff7043", 0.5), [((0, -0.8, -0.04), (dx1 - dx0, 0.03, 0.05))]),
        ],
    )
    desk.parent = hinge
    legs = W.cones(
        "bd_desklegs",
        _m("leg", "#90a4ae", 0.3, metal=0.7),
        [(sx * (dx1 - dx0 - 0.15) / 2, -0.72, -0.76, 0.03, 0.03, 0.74) for sx in (-1, 1)],
        8,
    )
    legs.parent = hinge
    screen = P._mesh_object("bd_screen", [(_m("screen", "#263238", 0.3), [((0, 0, 0), (0.8, 0.05, 0.5)), ((0, 0.05, -0.12), (0.08, 0.05, 0.14))]),
                                          (_m("glow", "#4fc3f7", 0.3, emit=3.0), [((0, -0.03, 0.04), (0.72, 0.01, 0.42))])])  # fmt: skip
    screen.location = ((dx0 + dx1) / 2 - 0.2, D - 0.3, z + 0.92)
    dlamp = W.spheres("bd_desklamp", _m("dlamp", "#ffe082", 0.3, emit=5.0), [(0, 0, 0, 0.11, 0.11, 0.11)])
    dlamp.location = (dx1 - 0.3, D - 0.35, z + 1.15)
    W.cones("bd_lampfoot", _m("leg", "#90a4ae", 0.3, metal=0.7), [(0, 0, -0.38, 0.06, 0.02, 0.36)], 10).parent = dlamp
    shelves = []
    for k, sz in enumerate((1.55, 1.95, 2.35)):
        sh = P._mesh_object(f"bd_wshelf{k}", [(wood, [((0, 0, 0), (1.5, 0.3, 0.05))]),
                                              (_m(f"book{k}", ("#e53935", "#43a047", "#1e88e5")[k], 0.6), [((-0.5 + 0.18 * j, 0.0, 0.05), (0.1, 0.22, 0.24 + 0.04 * (j % 3))) for j in range(6)])])  # fmt: skip
        sh.location = ((dx0 + dx1) / 2, D - 0.15, z + sz)
        shelves.append(sh)
    chair = P._mesh_object("bd_chair", [(_m("chair", "#7e57c2", 0.5), [((0, 0, 0.42), (0.5, 0.5, 0.08)), ((0, 0.25, 0.42), (0.5, 0.06, 0.6))]),
                                        (_m("leg", "#90a4ae", 0.3, metal=0.7), [((0, 0, 0.05), (0.06, 0.06, 0.37)), ((0, 0, 0.0), (0.5, 0.08, 0.05)), ((0, 0, 0.0), (0.08, 0.5, 0.05))])])  # fmt: skip
    P._bevel(chair, 0.02)
    button = W.cones("bd_button", _m("button", "#ff1744", 0.3, emit=0.6), [(0, 0, 0, 0.12, 0.1, 0.06)], 20)
    button.location, button.rotation_euler = (2.85, D - 0.02, z + 1.05), (math.radians(90), 0, 0)
    W.cones("bd_buttonbase", _m("btnbase", "#eeeeee", 0.4), [(0, 0, -0.02, 0.16, 0.16, 0.03)], 20).parent = button
    _box(
        "bd_rug",
        F.tex_mat("bd_rug", "#4db6ac", "#26a69a", scale=35.0, rough=0.95, bump=0.2),
        1.3,
        4.3,
        1.4,
        2.8,
        z + 0.03,
        z + 0.05,
    )
    # a ceiling lamp, a rocket poster on the side wall, a toy box and a little plant
    W.cones("bd_ceil", _m("ceil", "#fff8e1", 0.3, emit=4.0), [(2.9, 2.6, z + H - 0.1, 0.35, 0.35, 0.06)], 32)
    _light("bd_roomlamp", (2.9, 2.4, z + H - 0.4), 160, (1.0, 0.9, 0.75), 0.5)
    P._mesh_object("bd_rocket", [(_m("rposter", "#283593", 0.7), [((0.12, 2.6, z + 1.2), (0.03, 1.0, 1.3))]),
                                 (_m("rocket", "#ff7043", 0.5, emit=0.5), [((0.14, 2.6, z + 1.5), (0.03, 0.22, 0.7))]),
                                 (_m("rstar", "#fff59d", 0.5, emit=1.5), [((0.14, 2.2 + 0.25 * k, z + 2.15 - 0.3 * (k % 2)), (0.03, 0.08, 0.08)) for k in range(4)])])  # fmt: skip
    _box("bd_toybox", _m("toybox", "#ffca28", 0.5), 0.4, 1.1, 0.9, 1.5, z, z + 0.5, 0.03)
    W.spheres("bd_ball", _m("ball", "#e53935", 0.4), [(0.75, 1.2, z + 0.62, 0.15, 0.15, 0.15)])
    out = {"pivot": pivot, "hinge": hinge, "chair": chair, "screen": screen, "lamp": dlamp, "button": button}
    folded, shelf_out = (math.radians(-90), 0, 0), lambda s: (s.location.x, D - 0.15, s.location.z)
    if play:
        key(button, "location", at(0.1), tuple(button.location))
        key(button, "location", at(0.12), (button.location.x, D + 0.02, button.location.z))
        key(button, "location", at(0.16), tuple(button.location))
        key(pivot, "rotation_euler", at(0.14), (0, 0, 0))
        key(pivot, "rotation_euler", at(0.36), folded)
        key(hinge, "rotation_euler", at(0.38), (math.radians(-90), 0, 0))
        key(hinge, "rotation_euler", at(0.54), (0, 0, 0))
        for k, sh in enumerate(shelves):
            key(sh, "location", at(0.5) + 3 * k, (sh.location.x, D + 0.2, sh.location.z))
            key(sh, "location", at(0.56) + 3 * k, shelf_out(sh))
        _pop(screen, at(0.6))
        _pop(dlamp, at(0.64))
        key(chair, "location", at(0.62), (6.6, 3.7, z))
        key(chair, "location", at(0.78), (4.2, 3.75, z))
        key(chair, "rotation_euler", at(0.62), (0, 0, 0))
        key(chair, "rotation_euler", at(0.78), (0, 0, math.radians(390)))
    elif done:
        pivot.rotation_euler = folded
        chair.location = (4.2, 3.75, z)
    else:
        hinge.rotation_euler = (math.radians(-90), 0, 0)
        for sh in shelves:
            sh.location.y = D + 0.2
        for ob in (screen, dlamp):
            ob.scale = (0.001,) * 3
        chair.location = (6.6, 3.7, z)
    return out


def _helix_path() -> list:
    pts = []
    turns, top, bottom, r = 1.25, UP + 0.12, 0.45, 0.78
    n = 90
    for k in range(n + 1):
        u = k / n
        a = math.radians(90) - 2 * math.pi * turns * u
        pts.append(Vector((HELIX.x + r * math.cos(a), HELIX.y + r * math.sin(a), top - (top - bottom) * u)))
    end = pts[-1]
    pts += [end + Vector((0, -0.3 * k, -0.06 * k)) for k in range(1, 5)]
    return _resample(pts, 0.1)


def _slide(name: str, frames_in=None):
    """The secret spiral slide (a half pipe) in pieces, and its central pole."""
    pts = _helix_path()
    fr = _frames(pts)
    blue = _m("slide", "#29b6f6", 0.25)
    edge = _m("slideedge", "#ffffff", 0.3)
    n_seg = 8
    per = len(pts) // n_seg + 1
    for s in range(n_seg):
        i0, i1 = s * per, min(len(pts) - 1, (s + 1) * per)
        if i0 >= i1:
            break
        mb = _Mesh()
        sl, fl = pts[i0 : i1 + 1], fr[i0 : i1 + 1]
        mb.tube(sl, fl, 0.0, 0.0, 0.34, 0, 12, (math.pi, 2 * math.pi))
        for off in (-0.34, 0.34):
            mb.tube(sl, fl, off, 0.0, 0.035, 1, 6)
        ob = mb.obj(f"{name}{s}", [blue, edge], sl[0])
        if frames_in is not None:
            _pop(ob, frames_in[s], 1.05)
    pole = W.cones(
        f"{name}_pole", _m("pole", "#ffb300", 0.4, metal=0.4), [(HELIX.x, HELIX.y, 0, 0.07, 0.07, UP - SL)], 12
    )
    if frames_in is not None:
        _pop(pole, frames_in[0])
    return pts, fr


# ---------------------------------------------------------------- the lake and the underwater dome


def _lake(stage: str, at) -> dict:
    x0, x1, y0, y1, bed = LAKE
    water = _see_through("bd_lakewater", "#d6f3ff", 0.18, density=0.13)
    _box("bd_water", water, x0 + 0.02, x1 - 0.02, y0, y1 - 0.02, bed + 0.01, -0.06)
    # the access hut and tube on the left shore
    hut = F.tex_mat("bd_hut", "#f2c14e", "#e0ab37", scale=8.0, rough=0.7, bump=0.1, kind="wave")
    P._mesh_object(
        "bd_hut",
        [
            (hut, [((x0 - 1.3, 3.6, 0), (1.6, 1.6, 1.9))]),
            (_m("hutdoor", "#6d4c41", 0.6), [((x0 - 1.3, 2.78, 0), (0.6, 0.04, 1.3))]),
        ],
    )
    W._gable("bd_hutroof", x0 - 1.3, 3.6, 1.9, 1.9, 1.9, 0.7, "#c0553d")
    tube_m = _see_through("bd_tubeglass", "#e6f7ff", 0.3)
    ring = _m("ring", "#b0bec5", 0.3, metal=0.9)
    tx = DOME.x - DOME_R - 0.9
    mb = _Mesh()
    path = [
        Vector((x0 - 0.6, 3.6, -0.4)),
        Vector((x0 + 0.6, 3.6, -0.9)),
        Vector((x0 + 0.9, 3.6, bed + 1.6)),
        Vector((x0 + 1.4, 3.6, bed + 0.85)),
        Vector((tx, 3.6, bed + 0.8)),
        Vector((DOME.x - DOME_R + 0.2, 3.6, bed + 0.8)),
    ]
    tp = _resample(_catmull(path, 8), 0.1)
    tf = _frames(tp, Vector((0, 1, 0)))
    mb.tube(tp, tf, 0.0, 0.0, 0.62, 0, 16)
    for j in range(0, len(tp), 6):
        mb.tube(tp[j : j + 2], tf[j : j + 2], 0.0, 0.0, 0.66, 1, 16)
    mb.obj("bd_tube", [tube_m, ring])
    # the dome: a floor, ribs and glass panels
    floor = F.tex_mat("bd_domefloor", "#d9b48a", "#c49a6c", scale=12.0, rough=0.6, bump=0.1, kind="wave")
    W.cones(
        "bd_domebase",
        _m("domebase", "#90a4ae", 0.35, metal=0.8),
        [(DOME.x, DOME.y, bed, DOME_R + 0.15, DOME_R + 0.1, 0.35)],
        48,
    )
    W.cones("bd_domefloor", floor, [(DOME.x, DOME.y, bed + 0.35, DOME_R - 0.05, DOME_R - 0.05, 0.02)], 48)
    ribs, panels = [], []
    steel = _m("rib", "#eceff1", 0.25, metal=0.9)
    n_ribs = 6
    for k in range(n_ribs):
        a = math.pi * k / n_ribs
        d = Vector((math.cos(a), math.sin(a), 0))
        arc = [
            DOME + Vector((0, 0, 0.35)) + d * (DOME_R * math.cos(u)) + Vector((0, 0, DOME_R * math.sin(u)))
            for u in [math.pi * i / 40 for i in range(41)]
        ]
        mb = _Mesh()
        mb.tube(arc, _frames(arc, Vector((-d.y, d.x, 0))), 0.0, 0.0, 0.06, 0, 8)
        ribs.append(mb.obj(f"bd_rib{k}", [steel], DOME + Vector((0, 0, 0.35))))
    glass = _see_through("bd_domeglass", "#eefaff", 0.22)
    n_pan = 6
    for k in range(n_pan):
        mb = _Mesh()
        a0, a1 = 2 * math.pi * k / n_pan, 2 * math.pi * (k + 1) / n_pan
        rows, cols = 10, 8
        start = len(mb.v)
        for i in range(rows + 1):
            lat = (math.pi / 2) * i / rows
            for j in range(cols + 1):
                az = a0 + (a1 - a0) * j / cols
                mb.v.append(
                    tuple(
                        DOME
                        + Vector((0, 0, 0.35))
                        + Vector(
                            (
                                DOME_R * math.cos(lat) * math.cos(az),
                                DOME_R * math.cos(lat) * math.sin(az),
                                DOME_R * math.sin(lat),
                            )
                        )
                    )
                )
        for i in range(rows):
            for j in range(cols):
                q = start + i * (cols + 1) + j
                mb.f.append((q, q + 1, q + cols + 2, q + cols + 1))
                mb.mi.append(0)
        panels.append(mb.obj(f"bd_panel{k}", [glass], DOME + Vector((0, 0, 0.35))))
    # the den inside (pops in once the water is out)
    den = []
    den.append(
        W.spheres(
            "bd_beanbag",
            F.tex_mat("bd_bean", "#ef5350", "#d84340", scale=20.0, rough=0.9, bump=0.3),
            [(DOME.x + 0.9, DOME.y + 0.6, bed + 0.65, 0.55, 0.5, 0.32)],
        )
    )
    den.append(
        _box(
            "bd_domerug",
            F.tex_mat("bd_drug", "#ffd54f", "#ffca28", scale=30.0, rough=0.95, bump=0.2),
            DOME.x - 1.3,
            DOME.x + 1.3,
            DOME.y - 1.0,
            DOME.y + 1.2,
            bed + 0.37,
            bed + 0.39,
        )
    )
    den.append(
        W.cones(
            "bd_dtable", _m("dtable", "#8d6e63", 0.5), [(DOME.x - 0.9, DOME.y + 0.5, bed + 0.37, 0.35, 0.35, 0.5)], 24
        )
    )
    den.append(
        W.spheres(
            "bd_dlamp",
            _m("dlampglow", "#fff3c4", 0.3, emit=6.0),
            [(DOME.x - 0.9, DOME.y + 0.5, bed + 1.05, 0.16, 0.16, 0.16)],
        )
    )
    inside = _light("bd_domelight", (DOME.x, DOME.y - 0.3, bed + 1.9), 0.0, (1.0, 0.85, 0.6), 0.4)
    # life round the dome: weed, rocks, starfish, a chest, fish, bubbles
    weed = F.tex_mat("bd_weed", "#43a047", "#8bc34a", scale=6.0, rough=0.7, bump=0.2)
    for k, (x, y) in enumerate(
        (
            (13.4, 5.5),
            (14.6, 0.2),
            (22.5, 5.8),
            (21.4, -0.2),
            (23.2, 2.6),
            (12.9, 1.8),
            (20.8, 6.9),
            (15.3, 0.9),
            (20.6, 1.0),
        )
    ):
        hgt = 2.2 + 0.6 * (k % 3)
        w = W.spheres(
            f"bd_weed{k}",
            weed,
            [(0.14 * math.sin(i * 1.3), 0, 0.22 * i, 0.15, 0.08, 0.17) for i in range(int(hgt / 0.22))],
        )
        w.location = (x, y, bed)
        for f in range(at(0.0), at(1.0) + 1, 16):
            key(w, "rotation_euler", f, (0, 0.12 * math.sin(f * 0.2 + k), 0))
    W.spheres(
        "bd_rocks",
        F.tex_mat("bd_rock", "#5e7f86", "#46636b", scale=2.0, rough=0.9, bump=0.6),
        [
            (x, y, bed, rx, rx * 0.8, rx * 0.6)
            for x, y, rx in ((13.0, 0.2, 0.5), (14.0, 6.6, 0.7), (22.9, 1.2, 0.6), (23.0, 6.3, 0.9), (15.6, -0.3, 0.3))
        ],
    )
    W.cones(
        "bd_starfish",
        _m("starfish", "#ff7043", 0.6),
        [
            (21.2 + 0.18 * math.cos(a * 1.2566), 0.4 + 0.18 * math.sin(a * 1.2566), bed, 0.06, 0.02, 0.04)
            for a in range(5)
        ],
        6,
    )
    _box(
        "bd_chest",
        F.tex_mat("bd_chestwood", "#8d5a2b", "#6d4320", scale=10.0, rough=0.7, bump=0.2, kind="wave"),
        14.6,
        15.4,
        6.2,
        6.8,
        bed,
        bed + 0.5,
        0.03,
    )
    school = (("#ff9800", -0.2, bed + 3.4, 1.0), ("#ffeb3b", 6.5, bed + 4.3, 0.8), ("#29b6f6", 0.6, bed + 1.4, 1.2), ("#ff9800", 6.0, bed + 2.2, 0.9),
              ("#e91e63", -0.4, bed + 4.6, 0.7), ("#ffeb3b", 1.0, bed + 5.0, 1.1), ("#7c4dff", 0.2, bed + 2.4, 0.9), ("#ff7043", -0.5, bed + 1.0, 1.3))  # fmt: skip
    for k, (colour, y, z, speed) in enumerate(school):
        _fish(f"bd_fish{k}", colour, y, z, speed, k, at)
    for k in range(10):
        r = 0.05 + 0.02 * (k % 3)
        b = W.spheres(f"bd_bub{k}", _see_through("bd_bubble", "#ffffff", 0.6), [(0, 0, 0, r, r, r)])
        x, y = 13.0 + 1.1 * k, 0.8 + 0.6 * (k % 5)
        key(b, "location", at(0.0), (x, y, bed + 0.3 + 0.6 * (k % 4)))
        key(b, "location", at(1.0), (x + 0.2 * math.sin(k), y, bed + 0.3 + 0.6 * (k % 4) + 3.0))
        set_interpolation(b, "LINEAR", "location")
    _light("bd_lakesun", ((x0 + x1) / 2, (y0 + y1) / 2, -0.5), 1800, (0.75, 0.95, 1.0), 10.0, "AREA")
    return {"ribs": ribs, "panels": panels, "den": den, "inside": inside}


def _fish(name, colour, y, z, speed, k, at):
    body_m = _m(f"fish_{colour[1:]}", colour, 0.35)
    root = P._empty(name)
    body = W.spheres(f"{name}_b", body_m, [(0, 0, 0, 0.28, 0.1, 0.16)])
    tail = W.cones(f"{name}_t", body_m, [(0, 0, -0.16, 0.0, 0.14, 0.16)], 4)
    tail.location, tail.rotation_euler = (-0.24, 0, 0), (0, math.radians(90), 0)
    tail.scale = (1.0, 0.25, 1.0)
    eye = W.spheres(
        f"{name}_e", _m("fisheye", "#111111", 0.2), [(0.18, sy * 0.08, 0.04, 0.03, 0.02, 0.03) for sy in (-1, 1)]
    )
    for ob in (body, tail, eye):
        ob.parent = root
    root.scale = (1.6, 1.6, 1.6)
    x0, x1 = LAKE[0] + 0.3, LAKE[1] - 0.3
    span = x1 - x0
    go_right = k % 2 == 0
    f_a, f_b = at(0.0), at(1.0)
    start = x0 + (0.17 * k * span) % span
    for f in range(f_a, f_b + 1, 4):
        u = (f - f_a) * 0.06 * speed
        x = start + (u if go_right else -u)
        x = x0 + (x - x0) % span
        key(root, "location", f, (x, y + 0.15 * math.sin(f * 0.15 + k), z + 0.1 * math.sin(f * 0.11 + k)))
        key(tail, "rotation_euler", f, (0, math.radians(90), 0.35 * math.sin(f * 0.8)))
    root.rotation_euler = (0, 0, 0 if go_right else math.pi)
    fc = root.animation_data.action.fcurves if root.animation_data else []
    for c in fc:
        for kp in c.keyframe_points:
            kp.interpolation = "LINEAR"


def _detail_everyone() -> None:
    for ob in list(bpy.data.objects):
        if ob.name.endswith("_neck") and ob.type == "EMPTY":
            F.detail_person(ob.name[: -len("_neck")])


# ---------------------------------------------------------------- the scenes


def build(spec: dict, ctx, scene, params: dict) -> None:
    stage = params.get("stage") or ZONES.get(params.get("zone"), "hook")
    stage = stage if stage in STAGES else "hook"
    f0, f1 = ctx.frame_start, ctx.frame_end
    fps = ctx.fps

    def at(fr: float) -> int:
        return f0 + int((f1 - f0) * fr)

    W.sky(scene, "#fff1d6", "#8fc3ff", sun=2.8, sun_dir=(55, -35))
    C._house()
    S._drop("ck_jar")
    S._drop("ck_bedroom")
    if stage == "transform":
        _house_hole()
    S._soft()
    for ob in bpy.data.objects:
        if ob.name.startswith(("ck_kitchen", "ck_living", "ck_hall")) and ob.type == "MESH":
            P._bevel(ob, 0.012)
    _ground(stage)
    _garage()
    room = _bedroom(stage, at)
    lake = _lake(stage, at)

    if stage == "hook":  # you, the plans, and the ghosts of what you are going to build
        you = S._you((0.6, -7.2, 0), math.pi, f0)
        plan = P._mesh_object(
            "bd_plan",
            [
                (
                    F.tex_mat("bd_blueprint", "#1565c0", "#1e88e5", scale=6.0, rough=0.7, bump=0.0),
                    [((0, 0, 0), (0.9, 0.02, 0.6))],
                )
            ],
        )
        grid = P._mesh_object(
            "bd_plangrid",
            [
                (
                    _m("planline", "#e3f2fd", 0.5, emit=1.5),
                    [((-0.45 + 0.15 * i, -0.015, 0), (0.012, 0.01, 0.6)) for i in range(7)]
                    + [((0, -0.015, 0.1 * i), (0.9, 0.01, 0.012)) for i in range(7)],
                )
            ],
        )
        grid.parent = plan
        plan.parent = you.root
        plan.location = (0, 0.42, 0.85)
        _pop(plan, at(0.06))
        you.reach(at(0.04), at(0.1), "R", hold=f1 - at(0.1))
        you.reach(at(0.04), at(0.1), "L", hold=f1 - at(0.1))
        ghost = _ghost()
        _track("bd_gtrack", 14, [at(0.22) + 2 * s for s in range(14)], ghost)
        kart = _kart("bd_gkart", (0.5, -4.6, 0.0), ghost)
        _pop(kart["root"], at(0.55))
        C._bubble("bd_b_idea", (1.55, -7.0, 2.0), "!", at(0.12), "#1e88e5")
        cam = _camera(scene, (0.5, -11.6, 1.3), (0.6, 0.5, 3.8), 24, f0, f1, 0.12)
        S._dof(cam, you.root, 11.0)
    elif stage == "garage":  # the chassis, the axles and the wheels go on, one after the other
        kart = _kart("bd_kart", CAR)
        hide = [
            kart["nose"],
            kart["pods"],
            kart["stripe"],
            kart["column"],
            kart["steer"],
            kart["spoiler"],
            kart["lights"],
        ]
        for ob in hide:
            ob.scale = (0.001,) * 3
        _drop_in(kart["chassis"], at(0.04), 1.8)
        _pop(kart["axles"], at(0.16))
        for k, wh in enumerate(kart["wheels"]):
            f = at(0.24) + int(0.1 * (f1 - f0)) * k
            side = 1 if wh.location.y > 0 else -1
            end = Vector(wh.location)
            key(wh, "location", max(1, f - 1), tuple(end + Vector((0, side * 0.9, 0))))
            key(wh, "location", f + 5, tuple(end))
            key(wh, "rotation_euler", max(1, f - 1), (math.radians(90), -3.0, 0))
            key(wh, "rotation_euler", f + 5, (math.radians(90), 0, 0))
            _puff(f"bd_wpuff{k}", CAR + end + Vector((0, side * 0.3, 0)), f + 4, "#fff59d", 7, 0.35, 3.0, 0.04)
        _drop_in(kart["engine"], at(0.66), 1.4)
        _pop(kart["pipes"], at(0.72))
        _pop(kart["seat"], at(0.8))
        you = S._you((CAR.x - 1.7, CAR.y - 1.1, 0), math.radians(-55), f0)
        S._hammer(you)
        for f in range(at(0.1), at(0.9), 8):
            key(you.arms["R"], "rotation_euler", f, (math.radians(70), 0, 0))
            key(you.arms["R"], "rotation_euler", f + 4, (math.radians(130), 0, 0))
        _puff("bd_cpuff", CAR + Vector((0, 0, 0.3)), at(0.04) + 7, "#e0e0e0", 9, 0.7)
        cam = _camera(scene, (CAR.x + 0.6, -2.6, 1.75), (CAR.x - 0.4, CAR.y + 0.6, 0.8), 20, f0, f1, 0.14)
        S._dof(cam, kart["root"], 8.0)
    elif stage == "car":  # close up: the body drops on from the hoist, then the wheel, the wing and the lights
        kart = _kart("bd_kart", CAR)
        chain = W.cones("bd_chain", _m("chainm", "#9e9e9e", 0.3, metal=1.0), [(0, 0, 0, 0.02, 0.02, 1.0)], 6)
        chain.location = (CAR.x + 0.72, CAR.y, 0.66)
        key(chain, "location", at(0.04), (CAR.x + 0.72, CAR.y, 2.2))
        key(chain, "scale", at(0.04), (1, 1, GAR[4] - 0.4 - 2.2))
        key(chain, "location", at(0.22), (CAR.x + 0.72, CAR.y, 0.66))
        key(chain, "scale", at(0.22), (1, 1, GAR[4] - 0.4 - 0.66))
        key(chain, "scale", at(0.3), (1, 1, 0.001))
        key(chain, "location", at(0.3), (CAR.x + 0.72, CAR.y, GAR[4] - 0.45))
        nose = kart["nose"]
        key(nose, "location", at(0.04), (0, 0, 1.55))
        key(nose, "location", at(0.22), (0, 0, -0.02))
        key(nose, "location", at(0.25), (0, 0, 0))
        _puff("bd_npuff", CAR + Vector((0.8, 0, 0.3)), at(0.22), "#fff59d", 8, 0.45, 3.0, 0.04)
        _pop(kart["pods"], at(0.3))
        _pop(kart["stripe"], at(0.36))
        _pop(kart["column"], at(0.42))
        _pop(kart["steer"], at(0.46))
        _drop_in(kart["spoiler"], at(0.52), 1.0)
        _headlights_on(at(0.64))
        _light("bd_beam_l", (CAR.x + 1.45, CAR.y, 0.48), 0.0, (1.0, 0.95, 0.8), 0.1, "SPOT", (0, math.radians(90), 0))
        lamp = bpy.data.objects["bd_beam_l"]
        lamp.data.energy = 0.0
        lamp.data.keyframe_insert("energy", frame=at(0.64) - 1)
        lamp.data.energy = 250.0
        lamp.data.keyframe_insert("energy", frame=at(0.64) + 2)
        root = kart["root"]
        for f, z in ((at(0.72), 0.0), (at(0.75), 0.1), (at(0.79), 0.0), (at(0.82), 0.05), (at(0.85), 0.0)):
            key(root, "location", f, (CAR.x, CAR.y, z))
        _puff("bd_exhaust", CAR + Vector((-1.6, 0, 0.42)), at(0.74), "#cfd8dc", 9, 0.5)
        _puff("bd_exhaust2", CAR + Vector((-1.9, 0, 0.5)), at(0.8), "#cfd8dc", 9, 0.6)
        you = S._you((CAR.x - 0.3, CAR.y + 1.4, 0), math.radians(170), f0)
        you.raise_arm(at(0.66), at(0.72), "R", hold=f1 - at(0.72))
        C._heart("bd_heart", (CAR.x - 0.3, CAR.y + 1.4, 1.6), at(0.7))
        cam = _camera(scene, (CAR.x + 2.3, CAR.y - 2.5, 0.95), (CAR.x + 0.15, CAR.y + 0.1, 0.5), 28, f0, f1, 0.14)
        S._dof(cam, nose, 3.2)
    elif stage == "track":  # the coaster grows piece by piece from your bedroom, out of the house and round the loop
        n_seg = 14
        frames_in = [at(0.06) + int((at(0.8) - at(0.06)) * s / n_seg) for s in range(n_seg)]
        pts, frs, segs = _track("bd_track", n_seg, frames_in)
        for s, ob in enumerate(segs):
            _puff(f"bd_tpuff{s}", ob.location, frames_in[s] + 3, "#fff59d", 6, 0.3, 3.0, 0.04)
        cart = _cart("bd_cart")
        _ride(cart, pts, frs, f0, f0 + 2, 0.0, 0.0)
        you = S._you((5.2, 2.4, UP), math.radians(200), f0)
        S._hammer(you)
        for f in range(at(0.06), at(0.8), 8):
            key(you.arms["R"], "rotation_euler", f, (math.radians(70), 0, 0))
            key(you.arms["R"], "rotation_euler", f + 4, (math.radians(130), 0, 0))
        you.raise_arm(at(0.84), at(0.9), "L", hold=f1 - at(0.9))
        cam = _camera(scene, (2.0, -18.5, 4.2), (2.0, 0.0, 2.6), 24, f0, f1, 0.1)
        S._dof(cam, segs[len(segs) // 2], 14.0)
    elif stage == "ride":  # close: riding it, out of the house, down the drop and round the loop
        pts, frs, segs = _track("bd_track", 14)
        cart = _cart("bd_cart")
        _ride(cart, pts, frs, f0, f1, 0.04, 0.86)
        you = _rider(cart, f0)
        you.raise_arm(at(0.3), at(0.36), "R", hold=f1 - at(0.36))
        you.raise_arm(at(0.3), at(0.36), "L", hold=f1 - at(0.36))
        cam = bpy.data.objects.new("bd_pov", bpy.data.cameras.new("bd_pov"))
        scene.collection.objects.link(cam)
        cam.data.lens, cam.data.clip_end = 18, 500
        cam.parent = cart
        cam.location, cam.rotation_euler = (0.35, -2.3, 1.65), (math.radians(80), 0, math.radians(8))
        scene.camera = cam
        S._dof(cam, you.root, 7.0)
    elif stage == "room":  # close: press the button and your bedroom transforms
        you = S._you((2.85, 3.3, UP), 0.0, f0)
        you.reach(at(0.06), at(0.1), "R", hold=at(0.2) - at(0.1))
        you.set_yaw(at(0.4), math.pi + 0.3, turn_frames=8)
        key(you.root, "location", at(0.4), (2.85, 3.3, UP))
        key(you.root, "location", at(0.55), (1.9, 2.1, UP))
        you.wave(at(0.82), f1)
        for k, ob in enumerate((room["screen"], room["lamp"])):
            _puff(f"bd_rpuff{k}", ob.location, at(0.6) + 4 * k + 3, "#fff59d", 6, 0.3, 3.0, 0.04)
        cam = _camera(scene, (2.6, -1.0, UP + 1.25), (2.6, 3.6, UP + 1.15), 26, f0, f1, 0.1)
        S._dof(cam, room["button"], 6.0)
    elif stage == "transform":  # a hatch opens in the floor: the secret slide down to the kitchen
        x0, x1, y0, y1 = HATCH
        mid = (x0 + x1) / 2
        panel_m = F.tex_mat("bd_hatch", "#c99462", "#b07c4a", scale=8.0, rough=0.5, bump=0.1, kind="wave")
        for side, (a, b) in ((-1, (x0, mid)), (1, (mid, x1))):
            p = _box(f"bd_hatch{side}", panel_m, a, b, y0, y1, UP + 0.005, UP + 0.05, 0.01)
            key(p, "location", at(0.04), tuple(p.location))
            key(p, "location", at(0.16), (p.location.x + side * 0.82, p.location.y, p.location.z))
        n = 8
        pts, frs = _slide("bd_slide", [at(0.16) + int((at(0.46) - at(0.16)) * s / n) for s in range(n)])
        you = S._you((mid - 1.2, y0 + 0.6, UP), math.radians(-90), f0)
        key(you.root, "location", at(0.48), (mid - 1.2, y0 + 0.6, UP))
        you.sit(at(0.52))
        prev = None
        fa, fb = at(0.52), at(0.9)
        for f in range(fa, fb + 1, 2):
            u = (f - fa) / (fb - fa)
            i = min(len(pts) - 2, int(u * (len(pts) - 1)))
            p = pts[i]
            t, _l, _n = frs[i]
            yaw = math.atan2(t.y, t.x) - math.pi / 2
            if prev is not None:
                yaw = prev + ((yaw - prev + math.pi) % (2 * math.pi) - math.pi)
            prev = yaw
            key(you.root, "location", f, (p.x, p.y, p.z - 0.2))
            key(you.root, "rotation_euler", f, (0, 0, yaw))
        set_interpolation(you.root, "LINEAR", "location")
        you.raise_arm(at(0.55), at(0.6), "R", hold=at(0.9) - at(0.6))
        end = pts[-1]
        _puff("bd_land", (end.x, end.y - 0.2, 0.2), at(0.9), "#ffffff", 9, 0.5)
        C._heart("bd_heart", (end.x, end.y - 0.3, 1.5), at(0.92))
        cam = _camera(scene, (4.0, -6.0, 2.6), (4.4, 2.2, 2.3), 26, f0, f1, 0.1)
        S._dof(cam, you.root, 12.0)
    elif stage == "dome":  # under the lake: ribs, glass, the water pumped out, the lights on, and you inside
        bed = LAKE[4]
        for k, ob in enumerate(lake["ribs"]):
            _pop(ob, at(0.04) + int(0.035 * (f1 - f0)) * k)
        for k, ob in enumerate(lake["panels"]):
            _pop(ob, at(0.28) + int(0.035 * (f1 - f0)) * k, 1.03)
        inner = W.spheres("bd_inwater", F.water_mat(), [(0, 0, 0, DOME_R - 0.08, DOME_R - 0.08, DOME_R - 0.08)], 3)
        inner.location = (DOME.x, DOME.y, bed + 0.36)
        key(inner, "scale", at(0.5), (1, 1, 1))
        key(inner, "scale", at(0.68), (1, 1, 0.001))
        key(inner, "scale", at(0.5) - 1, (0.001,) * 3)
        for k in range(6):
            _puff(
                f"bd_pump{k}",
                (DOME.x + 0.3 * math.sin(k), DOME.y, bed + DOME_R + 0.6 + 0.5 * k),
                at(0.5) + 3 * k,
                "#e1f5fe",
                7,
                0.4,
                0.0,
                0.06,
            )
        light = lake["inside"]
        light.data.keyframe_insert("energy", frame=at(0.7))
        light.data.energy = 140.0
        light.data.keyframe_insert("energy", frame=at(0.73))
        for k, ob in enumerate(lake["den"]):
            _pop(ob, at(0.72) + 3 * k)
        you = S._you((DOME.x - DOME_R + 0.4, DOME.y, bed + 0.37), math.radians(-90), f0)
        you.walk(at(0.77), at(0.9), (DOME.x - DOME_R + 0.4, DOME.y), (DOME.x - 0.2, DOME.y - 0.4), fps)
        you.set_yaw(at(0.92), math.pi, turn_frames=4)
        you.wave(at(0.92), f1)
        z_fix = bed + 0.37
        for fc in you.root.animation_data.action.fcurves:
            if fc.data_path == "location" and fc.array_index == 2:
                for kp in fc.keyframe_points:
                    kp.co[1] = z_fix
        hidden = (DOME.x - DOME_R - 1.6, DOME.y, bed - 2.5)  # out of sight in the tube until you walk in
        key(you.root, "location", f0, hidden)
        key(you.root, "location", at(0.77) - 1, hidden)
        cam = _camera(scene, (DOME.x, -9.0, -2.6), (DOME.x, DOME.y, bed + 1.6), 34, f0, f1, 0.1)
        S._dof(cam, lake["panels"][0], 12.0)
    else:  # "finale": the kart drives out of the garage, the coaster loops, everyone cheers
        pts, frs, segs = _track("bd_track", 14)
        cart = _cart("bd_cart")
        _ride(cart, pts, frs, f0, f1, 0.42, 0.97)
        _rider(cart, f0, "friend", FRIEND).raise_arm(f0, f0 + 4, "R", hold=f1 - f0)
        kart = _kart("bd_kart", (-9.5, -8.4, 0))
        _headlights_on(f0 + 1)
        key(kart["root"], "location", f0, (-9.5, -8.4, 0))
        key(kart["root"], "location", at(0.7), (-0.6, -8.4, 0))
        _spin_wheels(kart, f0, at(0.7), 5.0)
        you = S._you((0, 0, 0), 0.0, f0)
        you.sit(f0)
        you.root.parent = kart["root"]
        you.root.location = (-0.25, 0, 0.3)
        key(you.root, "location", f0, (-0.25, 0, 0.3))
        key(you.root, "rotation_euler", f0, (0, 0, math.radians(-90)))
        you.wave(at(0.72), f1)
        mum = C._mum((-2.0, 0.6, 0), math.pi, f0)
        mum.wave(at(0.5), f1)
        for k, x in enumerate((-1.2, 1.5, 4.0)):
            _puff(
                f"bd_conf{k}",
                (x, -5.5, 2.8 + 0.4 * k),
                at(0.72) + 4 * k,
                ("#ff4081", "#ffd740", "#40c4ff")[k],
                10,
                0.9,
                2.0,
                0.06,
            )
        C._heart("bd_heart", (-2.0, 0.6, 2.4), at(0.6))
        cam = _camera(scene, (1.2, -18.5, 3.8), (1.2, 0.0, 2.8), 24, f0, f1, 0.1)
        S._dof(cam, kart["root"], 14.0)
    _detail_everyone()
