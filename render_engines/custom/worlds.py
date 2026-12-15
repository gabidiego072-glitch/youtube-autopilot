"""New 3D worlds for both channels (Dec 7: the owner asked for more variety than the same hill, river, school and
houses). Each world is a function that builds the whole place and returns its key points, so a story kit can put its
action there:

    W.beach(scene)   -> sand, the sea, a long wooden pier, a lighthouse, umbrellas, boats, palm trees, beach houses
    W.farm(scene)    -> crop fields, a red barn, a silo, a windmill, cows, hay bales, a tractor, fences
    W.snow(scene)    -> snowy mountains, pine forest, wooden cabins, a frozen lake, a ski lift, a snowman
    W.desert(scene)  -> orange sand, red rock mesas, cactus, a long straight road, a petrol station, rocks
    W.fair(scene)    -> a funfair: a big Ferris wheel, a carousel, a roller coaster, striped stalls, lights (Dec 10)
    W.jungle(scene)  -> a rock plateau with a river pouring over a tall waterfall, giant trees, vines, a rope bridge,
                        a little camp with an old bathtub up top (Dec 13; the plateau is TOP m high)
    W.port(scene)    -> a container port: a concrete quay, giant red and blue container cranes, a container ship,
                        stacks of coloured containers, warehouses, a tugboat, a breakwater light (Dec 15)

All of them (but the jungle's plateau) are flat where the action is (z = 0), so characters, cars and props
stand on the ground without a height function. params for previews: stage = the world's name; a person stands at
its "spot" and the camera looks at the landmark.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from render_engines.core.blender.animation import key
from render_engines.core.colors import hex_to_linear
from render_engines.custom import parts as P
from render_engines.custom.ramp import _camera, _hero

STAGES = ("beach", "farm", "snow", "desert", "fair", "jungle", "port")


# ------------------------------------------------------------------ shared helpers


def sky(scene, low: str, high: str, sun: float = 3.6, sun_dir=(50, -30)) -> None:
    """A gradient sky (low colour at the horizon, high colour overhead) and a sun."""
    world = scene.world or bpy.data.worlds.new("w_world")
    scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    coord, split, ramp = (
        nodes.new("ShaderNodeTexCoord"),
        nodes.new("ShaderNodeSeparateXYZ"),
        nodes.new("ShaderNodeValToRGB"),
    )
    links.new(coord.outputs["Generated"], split.inputs[0])
    links.new(split.outputs["Z"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.0, 0.3
    ramp.color_ramp.elements[0].color = hex_to_linear(low)
    ramp.color_ramp.elements[1].color = hex_to_linear(high)
    links.new(ramp.outputs["Color"], nodes["Background"].inputs[0])
    s = bpy.data.objects.new("w_sun", bpy.data.lights.new("w_sun", "SUN"))
    s.data.energy = sun
    s.rotation_euler = (math.radians(sun_dir[0]), 0, math.radians(sun_dir[1]))
    scene.collection.objects.link(s)


def ground(colour: str, rough: float = 1.0, size: float = 6000) -> None:
    P._mesh_object("w_ground", [(P.mat("w_ground", colour, rough), [((0, 0, -0.12), (size, size, 0.1))])])


def cones(name: str, material, items, segments: int = 12):
    """Many cones/cylinders in ONE object (fast): items = [(x, y, z_base, r_bottom, r_top, height), ...]."""
    bm = bmesh.new()
    for x, y, z, r1, r2, h in items:
        geom = bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r1, radius2=r2, depth=h)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((x, y, z + h / 2)), verts=geom["verts"])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def spheres(name: str, material, items, subdivisions: int = 2):
    """Many smooth balls in ONE object: items = [(x, y, z, rx, ry, rz), ...]."""
    bm = bmesh.new()
    for x, y, z, rx, ry, rz in items:
        geom = bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=1.0)
        bmesh.ops.transform(
            bm, matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((rx, ry, rz, 1)), verts=geom["verts"]
        )
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(material)
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _gable(name: str, x: float, y: float, w: float, d: float, h: float, rise: float, colour: str) -> None:
    """A pitched roof over a w x d box whose walls are h high (ridge along x)."""
    verts = [
        (x - w / 2 - 0.5, y - d / 2 - 0.5, h),
        (x + w / 2 + 0.5, y - d / 2 - 0.5, h),
        (x + w / 2 + 0.5, y + d / 2 + 0.5, h),
        (x - w / 2 - 0.5, y + d / 2 + 0.5, h),
        (x - w / 2 - 0.5, y, h + rise),
        (x + w / 2 + 0.5, y, h + rise),
    ]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)])
    me.materials.append(P.mat(name, colour, rough=0.8))
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)


def _boats(rng, xs, ys) -> None:
    hulls, cabins, sails, masts = [], [], [], []
    for x, y in zip(xs, ys, strict=True):
        hulls.append(((x, y, -0.4), (6.5, 2.4, 1.2)))
        if rng.random() < 0.5:
            cabins.append(((x - 0.6, y, 0.8), (2.4, 1.8, 1.2)))
        else:
            masts.append((x, y, 0.8, 0.08, 0.08, 7.0))
            sails.append((x + 0.3, y, 1.6))
    P._mesh_object("w_hulls", [(P.mat("w_hull", "#f2f2f2", 0.5), hulls), (P.mat("w_cabin", "#2f6db5", 0.6), cabins)])
    if masts:
        cones("w_masts", P.mat("w_mast", "#8a6b3d"), masts, 6)
        verts, faces = [], []
        for x, y, z in sails:
            b = len(verts)
            verts += [(x, y, z), (x, y, z + 5.5), (x + 3.2, y, z)]
            faces.append((b, b + 1, b + 2))
        me = bpy.data.meshes.new("w_sails")
        me.from_pydata(verts, [], faces)
        me.materials.append(P.mat("w_sail", "#fbf7ee", 0.9))
        obj = bpy.data.objects.new("w_sails", me)
        bpy.context.scene.collection.objects.link(obj)


def _palms(name: str, points, rng) -> None:
    trunks, leaves = [], []
    for x, y in points:
        h = rng.uniform(6, 9)
        trunks.append((x, y, 0, 0.35, 0.25, h))
        for k in range(6):
            a = k / 6 * 2 * math.pi + rng.uniform(-0.2, 0.2)
            leaves.append((x + 1.8 * math.cos(a), y + 1.8 * math.sin(a), h - 0.2, 2.2, 0.6, 0.25))
    cones(f"{name}_trunks", P.mat("w_palm_trunk", "#9a7b4f"), trunks, 8)
    spheres(f"{name}_leaves", P.mat("w_palm_leaf", "#3c9a3c"), leaves, 1)


def _pines(name: str, points, rng, snowy: bool = False) -> None:
    trunks, needles, caps = [], [], []
    for x, y in points:
        s = rng.uniform(0.8, 1.5)
        trunks.append((x, y, 0, 0.3 * s, 0.3 * s, 1.5 * s))
        for k in range(3):
            needles.append((x, y, (1.2 + 1.6 * k) * s, (2.4 - 0.6 * k) * s, 0.0, 3.0 * s))
            if snowy:
                caps.append((x, y, (2.6 + 1.6 * k) * s, (1.0 - 0.25 * k) * s, 0.0, 1.6 * s))
    cones(f"{name}_trunks", P.mat("trunk", "#7a4f2a"), trunks, 6)
    cones(f"{name}_needles", P.mat("w_pine", "#2f6b3a"), needles, 8)
    if caps:
        cones(f"{name}_snow", P.mat("w_snowcap", "#f7fbff", 0.9), caps, 8)


# ------------------------------------------------------------------ the worlds


def beach(scene) -> dict:
    """Sand along y; the sea from x = 40 on; a pier out to sea at y = 0; the lighthouse on a rock at the pier's end."""
    rng = random.Random(1201)
    sky(scene, "#f6e6c8", "#6fb7ea", sun=4.2)
    ground("#d6b06e")
    P._mesh_object("w_sea", [(P.mat("w_sea", "#1f86b8", rough=0.06), [((1540, 0, -0.06), (3000, 6000, 0.08))])])
    foam = [((40.5 + 1.2 * k, 0, -0.04), (0.6, 6000, 0.06)) for k in range(2)]
    P._mesh_object("w_foam", [(P.mat("w_foam", "#f4fbff", 0.6), foam)])
    deck = [((40 + 60, 0, 1.6), (120, 5, 0.35))]
    posts = [(x, s * 2.2, -0.5, 0.25, 0.25, 2.2) for x in range(42, 160, 6) for s in (1, -1)]
    P._mesh_object("w_pier", [(P.mat("w_plank", "#a0764b", 0.8), deck)])
    cones("w_pier_posts", P.mat("w_post", "#6b4a2e"), posts, 6)
    lx = 168.0
    spheres("w_rock", P.mat("w_rock", "#7d7a74", 0.95), [(lx, 0, 0, 12, 10, 4)], 2)
    tower = [(lx, 0, 3.0 + 4 * k, 2.6 - 0.25 * k, 2.6 - 0.25 * (k + 1), 4) for k in range(5)]
    cones("w_lighthouse_red", P.mat("w_lh_red", "#c0392b", 0.6), tower[0::2], 20)
    cones("w_lighthouse_white", P.mat("w_lh_white", "#f4f4f4", 0.6), tower[1::2], 20)
    cones("w_lamp", P.mat("w_lamp", "#ffe08a", 0.3, emit=2.0), [(lx, 0, 23, 1.3, 1.3, 2.0)], 16)
    cones("w_lamp_roof", P.mat("w_lh_red", "#c0392b"), [(lx, 0, 25, 1.7, 0.0, 1.6)], 16)
    # umbrellas, towels, palms, a kiosk and the beach houses behind
    poles, tops, towels = [], [], []
    colours = ["#e74c3c", "#f1c40f", "#3498db", "#ecf0f1", "#2ecc71"]
    tops_by = {c: [] for c in colours}
    for _ in range(40):
        x, y = rng.uniform(5, 34), rng.uniform(-160, 160)
        if abs(y) < 8:
            continue
        poles.append((x, y, 0, 0.06, 0.06, 2.4))
        tops_by[rng.choice(colours)].append((x, y, 2.0, 1.8, 0.0, 0.7))
        towels.append(((x + 1.6, y, 0.0), (1.0, 1.9, 0.03)))
    cones("w_umbrella_poles", P.mat("w_pole", "#ecf0f1"), poles, 6)
    for c, items in tops_by.items():
        if items:
            tops.append(cones(f"w_umbrella_{c[1:]}", P.mat(f"w_umb_{c[1:]}", c, 0.7), items, 12))
    P._mesh_object("w_towels", [(P.mat("w_towel", "#e67e22", 0.9), towels)])
    _palms("w_palms", [(rng.uniform(-30, -8), rng.uniform(-200, 200)) for _ in range(30)], rng)
    P._mesh_object(
        "w_kiosk",
        [
            (P.mat("w_kiosk", "#f6e7cf", 0.8), [((-6, 14, 0), (5, 4, 3))]),
            (P.mat("w_kiosk_top", "#e74c3c", 0.7), [((-6, 14, 3), (6, 5, 0.4))]),
        ],
    )
    P._mesh_object("w_prom", [(P.mat("walk", "#c9c3b8", 0.9), [((-40, 0, -0.02), (10, 6000, 0.05))])])
    lots = [
        (x + rng.uniform(-2, 2), y, rng.uniform(9, 12), rng.uniform(8, 10), rng.uniform(5, 8), 1)
        for x in (-60, -82)
        for y in range(-300, 300, 20)
    ]
    P.houses("w_beach_houses", lots, seed=1201)
    _boats(rng, [rng.uniform(70, 260) for _ in range(8)], [rng.uniform(-150, 150) for _ in range(8)])
    return {
        "spot": Vector((20, -12, 0)),
        "landmark": Vector((lx, 0, 12)),
        "pier_end": Vector((160, 0, 1.95)),
        "sea_x": 40.0,
        "beach_x": (0, 40),
    }


def farm(scene) -> dict:
    """Fields all around; a dirt road along x at y = 0; the barn and silo at x = 30, y = 25; a windmill on the left."""
    rng = random.Random(1202)
    sky(scene, "#fbe9c9", "#7cb9e8", sun=4.0)
    ground("#7cc46a")
    P._mesh_object("w_dirt_road", [(P.mat("w_dirt", "#b08a5a", 1.0), [((0, 0, -0.03), (6000, 7, 0.04))])])
    crops = {"#e2c044": [], "#6fae3c": [], "#8a5a34": []}
    keys = list(crops)
    for i, (fx, fy) in enumerate([(x, y) for x in range(-300, 320, 90) for y in (-60, 60, -150, 150)]):
        if abs(fx - 30) < 50 and fy == 60:
            continue  # the farmyard
        c = keys[(i + rng.randrange(3)) % 3]
        for r in range(14):
            crops[c].append(((fx, fy - 38 + r * 5.6, 0), (80, 3.2, 0.7 if c != "#8a5a34" else 0.2)))
    for c, boxes in crops.items():
        P._mesh_object(f"w_crop{c[1:]}", [(P.mat(f"w_crop{c[1:]}", c, 1.0), boxes)])
    bx, by = 30.0, 28.0
    P._mesh_object(
        "w_barn",
        [
            (P.mat("w_barn", "#b23a2e", 0.85), [((bx, by, 0), (16, 12, 8))]),
            (
                P.mat("w_trim", "#f4f1ea", 0.8),
                [((bx, by - 6.06, 0), (4.5, 0.14, 5)), ((bx, by - 6.06, 5.6), (3, 0.14, 1.6))],
            ),
        ],
    )
    _gable("w_barn_roof", bx, by, 16, 12, 8, 5, "#5b5f66")
    cones("w_silo", P.mat("w_silo", "#c9ced6", 0.4, metal=0.5), [(bx + 13, by + 2, 0, 3.2, 3.2, 15)], 24)
    spheres("w_silo_top", P.mat("w_silo", "#c9ced6"), [(bx + 13, by + 2, 15, 3.2, 3.2, 2.4)])
    wx, wy = -40.0, 30.0
    cones("w_mill", P.mat("w_mill", "#efe6d4", 0.8), [(wx, wy, 0, 3.2, 2.0, 14)], 16)
    cones("w_mill_cap", P.mat("w_mill_cap", "#7a4f2a", 0.8), [(wx, wy, 14, 2.4, 0.0, 3)], 16)
    blades = P._mesh_object(
        "w_blades",
        [(P.mat("w_blade", "#f7f3ea", 0.8), [((0, 0, -0.1), (0.4, 0.3, 14)), ((0, 0, -0.1), (14, 0.3, 0.4))])],
    )
    blades.location = (wx, wy - 2.6, 13.5)
    for f, a in ((1, 0.0), (241, math.pi)):  # always turning
        key(blades, "rotation_euler", f, (0, a, 0))
    fence = [((x, s * 6.5, 0), (0.2, 0.2, 1.3)) for x in range(-200, 260, 4) for s in (1, -1)]
    fence += [((30, s * 6.5, z), (460, 0.12, 0.12)) for s in (1, -1) for z in (0.6, 1.1)]
    P._mesh_object("w_fence", [(P.mat("w_fence", "#d9cbb0", 0.9), fence)])
    bales = [(x, by - 14 + rng.uniform(-3, 3), 0, 1.2, 1.2, 1.4) for x in range(int(bx) - 20, int(bx) + 22, 5)]
    cones("w_bales", P.mat("w_hay", "#d9b44a", 1.0), bales, 14)
    # cows: white bodies with dark patches, grazing in the field on the left
    bodies, patches, heads = [], [], []
    for _ in range(12):
        x, y = rng.uniform(-120, -60), rng.uniform(15, 50)
        bodies.append(((x, y, 0.8), (2.4, 1.0, 1.1)))
        patches.append(((x + rng.uniform(-0.6, 0.6), y - 0.51, 1.1), (0.8, 0.04, 0.6)))
        heads.append(((x + 1.4, y, 1.4), (0.7, 0.6, 0.6)))
        bodies += [((x + dx, y + dy, 0), (0.22, 0.22, 0.8)) for dx in (-0.9, 0.9) for dy in (-0.35, 0.35)]
    P._mesh_object(
        "w_cows", [(P.mat("w_cow", "#f4f1ea", 0.9), bodies), (P.mat("w_cow_patch", "#2b2b2b", 0.9), patches + heads)]
    )
    tractor = P._mesh_object(
        "w_tractor",
        [(P.mat("w_tractor", "#2e8b3d", 0.5), [((0, 0, 0.9), (3.4, 1.8, 1.4)), ((-0.6, 0, 2.3), (1.6, 1.6, 1.6))])],
    )
    tractor.location = (8, -2.4, 0)
    cones(
        "w_tractor_wheels",
        P.mat("w_tyre", "#1d1f22", 0.8),
        [(8 + dx, -2.4 + dy, 0, r, r, 0.5) for dx, r in ((-1.1, 1.2), (1.3, 0.7)) for dy in (-1.1, 1.1)],
        16,
    )
    return {
        "spot": Vector((14, -4, 0)),
        "landmark": Vector((bx, by, 6)),
        "windmill": Vector((wx, wy, 14)),
        "road_y": 0.0,
    }


def snow(scene) -> dict:
    """A snowy valley: cabins along a path at y = 0, a frozen lake at x = 80, the ski lift up the slope behind."""
    rng = random.Random(1203)
    sky(scene, "#eef3f8", "#7aa9d6", sun=3.6, sun_dir=(55, 20))
    ground("#f2f6fa", rough=0.85)
    P._mesh_object("w_lake", [(P.mat("w_lake_ice", "#bfe3f5", rough=0.05), [((80, 30, -0.06), (70, 45, 0.08))])])
    P._mesh_object("w_path", [(P.mat("w_path", "#d9d4cc", 0.9), [((0, 0, -0.04), (6000, 4, 0.05))])])
    rock = P.mat("w_mtn_rock", "#7b8591", 0.95)
    cap = P.mat("w_mtn_snow", "#fbfdff", 0.8)
    peaks, tops = [], []
    for k in range(14):
        x, y = -400 + k * 65 + rng.uniform(-20, 20), rng.uniform(260, 420)
        h, r = rng.uniform(120, 260), rng.uniform(120, 190)
        peaks.append((x, y, -1, r, 0.0, h))
        tops.append((x, y, h * 0.55 - 1, r * 0.45 + 2, 0.0, h * 0.45 + 2))
    cones("w_mountains", rock, peaks, 10)
    cones("w_mountain_snow", cap, tops, 10)
    _pines(
        "w_forest",
        [(rng.uniform(-300, 300), rng.choice((-1, 1)) * rng.uniform(14, 200)) for _ in range(260)],
        rng,
        snowy=True,
    )
    logs = P.mat("w_log", "#8a5a34", 0.9)
    cabins = []
    for i, x in enumerate(range(-60, 61, 24)):
        y = 12 if i % 2 else -12
        cabins.append(((x, y, 0), (9, 7, 4.5)))
        _gable(f"w_cabin_roof{i}", x, y, 9, 7, 4.5, 3.2, "#f7fbff")
    P._mesh_object(
        "w_cabins",
        [
            (logs, cabins),
            (
                P.mat("bld_glass", "#33475c", rough=0.2),
                [((x, y - 3.56 * (1 if y > 0 else -1), 1.6), (2.0, 0.12, 1.6)) for (x, y, _), _s in cabins],
            ),
        ],
    )
    poles = [(140 + 40 * k, 0, 0, 0.5, 0.5, 10 + 22 * k) for k in range(6)]
    cones("w_lift_poles", P.mat("w_lift", "#5d6670", 0.5, metal=0.6), poles, 8)
    P.rope("w_lift_cable", [(140 + 40 * k, 0, 10 + 22 * k) for k in range(6)], 0.08, P.mat("w_cable", "#2b2b2b"))
    chairs = [((140 + 40 * k + 20, 0, 10 + 22 * k + 11 - 2.2), (1.6, 1.2, 0.3)) for k in range(5)]
    P._mesh_object("w_lift_chairs", [(P.mat("w_chair", "#c0392b", 0.6), chairs)])
    spheres(
        "w_snowman",
        P.mat("w_snowball", "#fbfdff", 0.9),
        [(20, -8, 1.2, 1.2, 1.2, 1.2), (20, -8, 3.0, 0.85, 0.85, 0.85), (20, -8, 4.3, 0.6, 0.6, 0.6)],
    )
    return {
        "spot": Vector((10, -4, 0)),
        "landmark": Vector((80, 30, 0)),
        "lift_base": Vector((140, 0, 0)),
        "mountains_y": 260.0,
    }


def desert(scene) -> dict:
    """A long straight road along x at y = 0, a petrol station at x = 20, red mesas far off on both sides."""
    rng = random.Random(1204)
    sky(scene, "#fbe2b8", "#5fa6e0", sun=4.6, sun_dir=(45, -60))
    ground("#cf9156")
    road, line = P.mat("road", "#4f5257", 0.9), P.mat("w_yellow", "#f2c230", 0.8)
    P._mesh_object("w_road", [(road, [((0, 0, -0.03), (6000, 10, 0.03))])])
    P._mesh_object("w_road_lines", [(line, [((x, 0, 0.0), (3.0, 0.2, 0.02)) for x in range(-600, 600, 8)])])
    layers = ["#b5532f", "#c9693a", "#a8472a", "#d07b45"]
    mesas = {c: [] for c in layers}
    for k in range(24):
        x, y = rng.uniform(-500, 600), rng.choice((-1, 1)) * rng.uniform(120, 420)
        w, d, h = rng.uniform(40, 110), rng.uniform(30, 80), rng.uniform(30, 80)
        n = 4
        for j in range(n):
            mesas[layers[(j + k) % 4]].append(((x, y, h * j / n), (w * (1 - 0.04 * j), d * (1 - 0.04 * j), h / n)))
    for c, boxes in mesas.items():
        P._mesh_object(f"w_mesa{c[1:]}", [(P.mat(f"w_mesa{c[1:]}", c, 0.95), boxes)])
    trunks, arms = [], []
    for _ in range(70):
        x, y = rng.uniform(-300, 300), rng.choice((-1, 1)) * rng.uniform(9, 90)
        h = rng.uniform(3, 7)
        trunks.append((x, y, 0, 0.45, 0.45, h))
        trunks.append((x, y, h, 0.45, 0.0, 0.5))
        for s in (-1, 1):
            if rng.random() < 0.7:
                z = h * rng.uniform(0.35, 0.6)
                arms.append(((x + s * 0.8, y, z), (1.2, 0.6, 0.6)))
                trunks.append((x + s * 1.3, y, z, 0.32, 0.32, h * 0.35))
    cones("w_cactus", P.mat("w_cactus", "#3f8a4a", 0.8), trunks, 10)
    P._mesh_object("w_cactus_arms", [(P.mat("w_cactus", "#3f8a4a"), arms)])
    rocks = [
        (rng.uniform(-300, 300), rng.choice((-1, 1)) * rng.uniform(8, 120), 0, r, r * 0.8, r * 0.6)
        for r in [rng.uniform(0.6, 2.5) for _ in range(90)]
    ]
    spheres("w_rocks", P.mat("w_rock_red", "#9c5a3c", 0.95), rocks, 1)
    gx = 20.0
    P._mesh_object(
        "w_station",
        [
            (P.mat("w_station", "#f4f1ea", 0.7), [((gx + 10, 18, 0), (12, 8, 4))]),
            (P.mat("w_canopy", "#c0392b", 0.6), [((gx, 12, 5.0), (14, 8, 0.6))]),
            (P.mat("w_pump", "#ecf0f1", 0.5), [((gx + dx, 12, 0), (0.8, 0.6, 1.8)) for dx in (-3, 3)]),
            (
                P.mat("w_post", "#9aa3ad", 0.5),
                [((gx + dx, 12 + dy, 0), (0.3, 0.3, 5.0)) for dx in (-6, 6) for dy in (-3, 3)],
            ),
        ],
    )
    return {"spot": Vector((14, -6, 0)), "landmark": Vector((gx, 12, 3)), "road_y": 0.0}


def fair(scene) -> dict:
    """A funfair on a big paved square: the Ferris wheel at (0, 40) (hub 17 m up, turning slowly), the carousel at
    (-26, 12), the roller coaster loop around (42, 30), a row of striped stalls along y = -12, lights everywhere."""
    rng = random.Random(1205)
    sky(scene, "#fde3c4", "#6fa8e6", sun=4.0, sun_dir=(50, -40))
    ground("#6fae4f")
    P._mesh_object("w_plaza", [(P.mat("walk", "#bfae92", 0.9), [((0, 18, -0.02), (150, 110, 0.05))])])
    bright = ["#e63946", "#ffb703", "#219ebc", "#8ac926", "#ff70a6", "#9b5de5"]
    # the Ferris wheel: an A-frame each side, a turning wheel (rims, spokes) and gondolas that stay level
    hub = Vector((0, 40, 17))
    steel = P.mat("w_steel", "#eef1f4", 0.4, metal=0.3)
    legs = []
    for s in (-1, 1):
        for dx in (-7, 7):
            a, b = Vector((dx, 40 + s * 2.6, 0)), Vector((0, 40 + s * 2.6, 17))
            d = b - a
            ob = cones(f"w_fw_leg{s}{dx}", steel, [(0, 0, 0, 0.45, 0.35, d.length)], 8)
            ob.location = a
            ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            legs.append(ob)
    wheel = P._empty("w_fw_wheel", tuple(hub))
    R, N = 14.0, 16
    for s in (-1, 1):
        pts = [(R * math.cos(k / 48 * 2 * math.pi), s * 2.0, R * math.sin(k / 48 * 2 * math.pi)) for k in range(49)]
        rim = P.rope(f"w_fw_rim{s}", pts, 0.28, P.mat("w_fw_rim", "#e63946", 0.5))
        rim.parent = wheel
        for k in range(N):
            a = k / N * 2 * math.pi
            sp = P.rope(
                f"w_fw_spoke{s}_{k}", [(0, s * 2.0, 0), (R * math.cos(a), s * 2.0, R * math.sin(a))], 0.1, steel
            )
            sp.parent = wheel
    axle = cones("w_fw_axle", steel, [(0, 0, -3.2, 0.8, 0.8, 6.4)], 16)
    axle.parent, axle.rotation_euler = wheel, (math.pi / 2, 0, 0)
    lamps = spheres(
        "w_fw_lamps",
        P.mat("w_bulb", "#fff3b0", 0.3, emit=3.0),
        [
            (R * math.cos(k / 32 * 2 * math.pi), s * 2.2, R * math.sin(k / 32 * 2 * math.pi), 0.3, 0.3, 0.3)
            for k in range(32)
            for s in (-1, 1)
        ],
        1,
    )
    lamps.parent = wheel
    gondolas = []
    for k in range(N):
        a = k / N * 2 * math.pi
        g = P._mesh_object(
            f"w_fw_gondola{k}",
            [
                (P.mat(f"w_gond{k % 6}", bright[k % 6], 0.5), [((0, 0, -2.6), (2.2, 2.6, 1.6))]),
                (steel, [((0, 0, -1.0), (2.4, 2.8, 0.2)), ((0, 0, -1.0), (0.15, 0.15, 1.0))]),
            ],
        )
        g.parent = wheel
        g.location = (R * math.cos(a), 0, R * math.sin(a))
        gondolas.append(g)
    f0, f1 = scene.frame_start, scene.frame_end
    for f, ang in ((f0, 0.0), (f1, 0.25)):
        key(wheel, "rotation_euler", f, (0, ang, 0))
        for g in gondolas:
            key(g, "rotation_euler", f, (0, -ang, 0))
    for ob in [wheel, *gondolas]:
        if ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    # the carousel: a turning platform with horses on golden poles under a striped roof
    cx, cy = -26.0, 12.0
    car = P._empty("w_carousel", (cx, cy, 0))
    base = cones("w_car_base", P.mat("w_car_base", "#f4e1c1", 0.6), [(0, 0, 0, 8.0, 8.0, 0.8)], 32)
    pole = cones("w_car_pole", P.mat("w_gold", "#f2c94c", 0.3, metal=0.6), [(0, 0, 0, 1.0, 1.0, 7.5)], 16)
    for k in range(12):
        c = ("#e63946", "#ffffff")[k % 2]
        a0, a1 = k / 12 * 2 * math.pi, (k + 1) / 12 * 2 * math.pi
        verts = [
            (0, 0, 9.6),
            (8.8 * math.cos(a0), 8.8 * math.sin(a0), 6.4),
            (8.8 * math.cos(a1), 8.8 * math.sin(a1), 6.4),
        ]
        me = bpy.data.meshes.new(f"w_car_roof{k}")
        me.from_pydata(verts, [], [(0, 1, 2)])
        me.materials.append(P.mat(f"w_car_roof{k % 2}", c, 0.6))
        ob = bpy.data.objects.new(f"w_car_roof{k}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = car
    horses, rods = [], []
    for k in range(8):
        a = k / 8 * 2 * math.pi
        x, y = 6.0 * math.cos(a), 6.0 * math.sin(a)
        z = 2.2 + 0.5 * (k % 2)
        horses += [((x, y, z), (0.7, 0.7, 0.9)), ((x, y, z + 0.6), (0.5, 0.5, 0.9))]
        rods.append((x, y, 0.8, 0.08, 0.08, 5.8))
    hs = P._mesh_object("w_car_horses", [(P.mat("w_horse", "#ffffff", 0.5), horses)])
    for ob in (base, pole, hs, cones("w_car_rods", P.mat("w_gold", "#f2c94c"), rods, 6)):
        ob.parent = car
    key(car, "rotation_euler", f0, (0, 0, 0))
    key(car, "rotation_euler", f1, (0, 0, 1.2))
    for fc in car.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

    # the roller coaster: a red track looping round and up and down on white posts, a train parked on it
    def track(t):
        return Vector((42 + 22 * math.cos(t), 30 + 13 * math.sin(t), 7 + 5 * math.sin(2 * t) + 2 * math.cos(t)))

    pts = [tuple(track(k / 120 * 2 * math.pi)) for k in range(121)]
    for s in (-0.7, 0.7):
        P.rope(f"w_rc_rail{s}", [(x, y + s, z) for x, y, z in pts], 0.18, P.mat("w_rc_rail", "#d62828", 0.4))
    posts = [(p[0], p[1], 0, 0.25, 0.25, p[2] - 0.2) for p in pts[::5]]
    cones("w_rc_posts", P.mat("w_rc_post", "#f4f4f4", 0.5), posts, 8)
    train = []
    for k in range(4):
        p = track(1.2 + 0.1 * k)
        train.append(((p.x, p.y, p.z + 0.2), (2.2, 1.8, 1.0)))
    P._mesh_object("w_rc_train", [(P.mat("w_rc_train", "#ffb703", 0.4), train)])
    # the stalls: striped awnings, counters, a sign of lights
    stalls = {"#e63946": [], "#219ebc": [], "#8ac926": []}
    for i, x in enumerate(range(-36, 37, 9)):
        c = list(stalls)[i % 3]
        stalls[c].append(((x, -12, 3.2), (7.6, 4.6, 0.4)))
        stalls[c].append(((x, -14, 0), (7.6, 0.4, 3.2)))
    for c, boxes in stalls.items():
        P._mesh_object(f"w_stall{c[1:]}", [(P.mat(f"w_stall{c[1:]}", c, 0.6), boxes)])
    P._mesh_object(
        "w_stall_counters",
        [(P.mat("w_counter", "#f6efe2", 0.7), [((x, -10.4, 0), (7.0, 1.2, 1.1)) for x in range(-36, 37, 9)])],
    )
    cones(
        "w_stall_posts",
        P.mat("w_post_white", "#ffffff"),
        [(x + s * 3.6, -10, 0, 0.12, 0.12, 3.2) for x in range(-36, 37, 9) for s in (-1, 1)],
        6,
    )
    bulbs = [(x * 0.8, -9.8, 3.6, 0.1, 0.1, 0.1) for x in range(-50, 51)]
    spheres("w_stall_bulbs", P.mat("w_bulb", "#fff3b0"), bulbs, 1)
    # trees and flags all round the square
    trees = [(rng.uniform(-150, 150), rng.choice((-1, 1)) * rng.uniform(80, 160)) for _ in range(90)]
    trees += [(rng.choice((-1, 1)) * rng.uniform(80, 160), rng.uniform(-40, 80)) for _ in range(40)]
    cones("w_fair_trunks", P.mat("trunk", "#7a4f2a"), [(x, y, 0, 0.4, 0.3, 3) for x, y in trees], 6)
    spheres("w_fair_crowns", P.mat("w_crown", "#3f8f45", 0.9), [(x, y, 5, 3, 3, 3.2) for x, y in trees], 1)
    flags = [(-70 + 10 * k, -40 + (k % 2) * 120, 0, 0.12, 0.12, 9) for k in range(15)]
    cones("w_flag_poles", P.mat("w_post_white", "#ffffff"), flags, 6)
    for k, (x, y, *_r) in enumerate(flags):
        P._mesh_object(
            f"w_flag{k}", [(P.mat(f"w_gond{k % 6}", bright[k % 6]), [((x + 1.2, y, 7.6), (2.4, 0.08, 1.4))])]
        )
    return {
        "spot": Vector((2, -4, 0)),
        "landmark": hub,
        "carousel": Vector((cx, cy, 0)),
        "coaster": Vector((42, 30, 0)),
        "stalls_y": -12.0,
    }


TOP = 25.0  # jungle: height of the plateau above the waterfall


def jungle(scene) -> dict:
    """A jungle valley (Dec 13, the new world of the week). A green rock plateau TOP m high covers x < -60; a river
    runs along y = 0 across it, pours over the edge at x = -60 as a tall waterfall into a misty pool, and carries on
    along y = 0 on the valley floor (z = 0) under a rope bridge at x = 40. Giant trees, palms, ferns and vines
    everywhere; a little explorers' camp with a hut and an old bathtub on the plateau at (-120, 14, TOP)."""
    rng = random.Random(1213)
    sky(scene, "#e9f6e4", "#5da9d6", sun=3.8, sun_dir=(55, -35))
    ground("#3f7d34")
    rock = [P.mat(f"w_jrock{k}", c, 0.95) for k, c in enumerate(("#6b6f5e", "#5b6150", "#7a7d68"))]
    # the plateau: stacked slabs, a little ragged at the cliff face
    for k in range(6):
        z0 = TOP * k / 6
        boxes = [((-130 - rng.uniform(0, 3), 0, z0), (140 + rng.uniform(-2, 2), 320, TOP / 6 + 0.02))]
        P._mesh_object(f"w_plateau{k}", [(rock[k % 3], boxes)])
    moss = P.mat("grass", "#4c8f3a", 1.0)
    P._mesh_object("w_plateau_top", [(moss, [((-130, 0, TOP), (140, 320, 0.05))])])
    water = P.mat("river", "#3aa0c8", 0.05, emit=0.25)
    P._mesh_object(
        "w_river",
        [
            (water, [((-130, 0, TOP + 0.08), (140, 14, 0.05)), ((120, 0, 0.03), (360, 16, 0.05))]),
            (water, [((-45, 0, 0.03), (30, 34, 0.05))]),  # the pool under the falls
        ],
    )
    fall = P.mat("river_fall", "#d9f1fb", 0.2, emit=0.9)
    streaks = [((-59.9, y, 0), (0.2, 0.5, TOP)) for y in [-6.4 + 1.07 * k for k in range(13)]]
    P._mesh_object(
        "w_waterfall",
        [(fall, [((-60.6, 0, 0), (1.2, 14, TOP + 0.2))]), (P.mat("river_fall2", "#9fd6ee", 0.2, emit=0.6), streaks)],
    )
    foam = [
        (-55 + rng.uniform(-5, 5), rng.uniform(-9, 9), rng.uniform(0, 3), r, r, r * 0.7)
        for r in [rng.uniform(1.2, 3.0) for _ in range(40)]
    ]
    spheres("w_fall_cloud", P.mat("cloud_mist", "#f4fbff", 1.0, emit=0.6), foam, 2)
    lip = [(-61 + rng.uniform(-1, 1), y, TOP + 0.2, 0.9, 0.9, 0.5) for y in [-6 + 1.0 * k for k in range(13)]]
    spheres("w_fall_lip", P.mat("cloud_mist", "#f4fbff"), lip, 1)
    stones = [
        (x, rng.choice((-1, 1)) * rng.uniform(7, 10), 0.2, r, r * 0.8, r * 0.6)
        for x, r in [(rng.uniform(-50, 200), rng.uniform(0.8, 2.2)) for _ in range(40)]
    ]
    spheres("w_jstones", rock[1], stones, 1)

    # giant trees: tall trunks, wide dark crowns in two layers; palms and ferns between them
    def free(x, y, top):
        if abs(y) < 13:  # keep the river (and its banks) clear
            return False
        if -60 < x < 90 and -60 < y < 0:  # and the south bank of the valley: the view of the falls and the bridge
            return False
        if -66 < x < -54 and top:  # and the cliff edge
            return False
        return (x < -60) == top

    trunks, crowns, crowns2, ferns = [], [], [], []
    for _ in range(420):
        x, y = rng.uniform(-260, 260), rng.uniform(-170, 170)
        top = x < -60
        if not free(x, y, top):
            continue
        z0 = TOP if top else 0.0
        if rng.random() < 0.45:
            h = rng.uniform(14, 26)
            trunks.append((x, y, z0, 0.9, 0.6, h))
            crowns.append((x, y, z0 + h, rng.uniform(5, 8), rng.uniform(5, 8), rng.uniform(2.5, 3.5)))
            crowns2.append((x + 2, y - 1, z0 + h - 3, rng.uniform(3, 5), rng.uniform(3, 5), 2.0))
        else:
            ferns.append((x, y, z0, rng.uniform(1.5, 3.0), 0.0, rng.uniform(1.2, 2.2)))
    cones("w_jtrunks", P.mat("trunk", "#6b4a2b"), trunks, 8)
    spheres("w_jcrowns", P.mat("w_jcrown", "#2e6e2f", 0.9), crowns, 1)
    spheres("w_jcrowns2", P.mat("w_jcrown2", "#3f8f3a", 0.9), crowns2, 1)
    cones("w_ferns", P.mat("w_fern", "#4aa043", 0.9), ferns, 7)
    palms = [(x, y) for x, y in [(rng.uniform(-50, 200), rng.uniform(14, 40)) for _ in range(40)]]
    _palms("w_jpalm", palms, rng)
    vines = []
    for _k in range(18):  # vines hanging down the cliff face
        y = rng.uniform(-60, 60)
        if abs(y) < 9:
            continue
        vines.append([(-60.2, y + 0.3 * math.sin(j), TOP - j * TOP / 10) for j in range(8)])
    for k, pts in enumerate(vines):
        P.rope(f"w_vine{k}", pts, 0.15, P.mat("w_vine", "#2f7a2a", 0.9))
    # the rope bridge across the river at x = 40
    bx = 40.0
    planks = [((bx, y, 3.0 - 0.6 * math.cos(y / 12 * math.pi / 2)), (2.4, 0.5, 0.15)) for y in range(-12, 13)]
    P._mesh_object("w_bridge", [(P.mat("w_plank", "#8b6a3e", 0.8), planks)])
    for s in (-1, 1):
        pts = [(bx + s * 1.2, y, 4.2 - 0.6 * math.cos(y / 12 * math.pi / 2)) for y in range(-14, 15, 2)]
        P.rope(f"w_bridge_rope{s}", pts, 0.08, P.mat("w_rope", "#c9a96b", 0.9))
    cones(
        "w_bridge_posts",
        P.mat("w_plank", "#8b6a3e"),
        [(bx + s * 1.3, y, 0, 0.25, 0.25, 5.0) for s in (-1, 1) for y in (-14, 14)],
    )
    # the camp on the plateau: a hut on stilts with a palm roof, and an old white bathtub
    cx, cy = -120.0, 14.0
    P._mesh_object(
        "w_hut",
        [
            (P.mat("w_plank", "#8b6a3e"), [((cx - 6, cy + 6, TOP + 1.2), (7, 6, 4.0))]),
            (
                P.mat("w_hut_post", "#6b4a2b"),
                [((cx - 6 + dx, cy + 6 + dy, TOP), (0.4, 0.4, 1.3)) for dx in (-3, 3) for dy in (-2.6, 2.6)],
            ),
        ],
    )
    _gable("w_hut_roof", cx - 6, cy + 6, 7, 6, TOP + 5.2, 2.6, "#c2a35a")
    P._mesh_object(
        "w_tub",
        [
            (P.mat("w_tub", "#f4f2ee", 0.3), [((cx + 2, cy - 4, TOP + 0.4), (3.2, 1.6, 1.0))]),
            (P.mat("river", "#3aa0c8"), [((cx + 2, cy - 4, TOP + 1.3), (2.8, 1.2, 0.05))]),
        ],
    )
    cones(
        "w_tub_feet",
        P.mat("w_gold_feet", "#c9a227", 0.4, metal=0.6),
        [(cx + 2 + dx, cy - 4 + dy, TOP, 0.2, 0.15, 0.45) for dx in (-1.3, 1.3) for dy in (-0.6, 0.6)],
        8,
    )
    return {
        "spot": Vector((cx + 6, cy - 6, TOP)),
        "landmark": Vector((-60.0, 0.0, TOP * 0.6)),
        "tub": Vector((cx + 2, cy - 4, TOP + 1.3)),
        "edge": Vector((-60.0, 0.0, TOP)),
        "pool": Vector((-48.0, 0.0, 0.0)),
        "bridge": Vector((bx, 0.0, 3.0)),
        "top": TOP,
    }


def _group(name: str, loc, kids) -> object:
    """An empty at `loc` (on the ground) holding `kids`: scaling it shrinks the whole thing from the ground up."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    for k in kids:
        k.parent = root
        k.location = (k.location[0] - loc[0], k.location[1] - loc[1], k.location[2] - loc[2])
    return root


def crane(name: str, x: float, y: float, colour: str):
    """A container crane on the quay edge (x = 0): four legs, a boom reaching out over the water, a machine house
    and a spreader hanging on cables. Its origin is between its legs on the ground."""
    steel = P.mat(f"w_crane{colour[1:]}", colour, 0.5, emit=0.45)
    legs = [((x + dx, y + dy, 0), (1.4, 1.4, 30)) for dx in (-6, 8) for dy in (-7, 7)]
    beams = [((x + 1, y + dy, 28), (16, 1.2, 1.6)) for dy in (-7, 7)] + [
        ((x + dx, y, 14), (1.2, 15, 1.4)) for dx in (-6, 8)
    ]
    boom = [((x + 18, y + dy, 30), (60, 1.2, 2.2)) for dy in (-2.5, 2.5)]
    body = P._mesh_object(
        f"{name}_frame",
        [
            (steel, legs + beams + boom),
            (P.mat("w_crane_house", "#f2f2f2", 0.6), [((x - 2, y, 32.2), (8, 7, 4.5))]),
            (P.mat("w_crane_dark", "#2d3436", 0.7), [((x + 34, y, 18), (5, 2.6, 1.0))]),
        ],
    )
    cables = cones(
        f"{name}_cables", P.mat("w_cable", "#2d3436"), [(x + 34 + dy * 0.6, y, 19, 0.08, 0.08, 11) for dy in (-2, 2)], 4
    )
    tip = cones(f"{name}_tower", steel, [(x - 2, y, 36.7, 0.5, 0.2, 9)], 6)
    return _group(name, (x, y, 0.0), [body, cables, tip])


def _containers(name: str, boxes_by_colour: dict) -> list:
    out = []
    for c, boxes in boxes_by_colour.items():
        if boxes:
            out.append(P._mesh_object(f"{name}_{c[1:]}", [(P.mat(f"w_box{c[1:]}", c, 0.7, emit=0.3), boxes)]))
    return out


BOX_COLOURS = ["#c0392b", "#2e86de", "#27ae60", "#f39c12", "#8e44ad", "#ecf0f1", "#16a085"]


def container_ship(name: str, x: float, y: float, rng):
    """A long container ship moored along the quay: dark hull, red bottom, white bridge at the back, stacked boxes."""
    hull = P._mesh_object(
        f"{name}_hull",
        [
            (P.mat("w_ship_hull", "#2b4a6b", 0.6, emit=0.25), [((x, y, -1.0), (16, 110, 7))]),
            (P.mat("w_ship_red", "#a93226", 0.6), [((x, y, -2.0), (15.8, 109.8, 1.0))]),
            (P.mat("w_ship_bridge", "#f4f4f4", 0.6), [((x, y - 46, 6), (14, 8, 12))]),
            (P.mat("w_ship_glass", "#2c3e50", 0.2), [((x, y - 41.95, 15), (12, 0.2, 1.6))]),
            (P.mat("w_ship_funnel", "#e67e22", 0.6), [((x, y - 50, 18), (3, 3, 5))]),
        ],
    )
    bow = cones(f"{name}_bow", P.mat("w_ship_hull", "#2b4a6b"), [(x, y + 55, -1.0, 8.0, 8.0, 7.0)], 3)
    stacks = {c: [] for c in BOX_COLOURS}
    for by in range(-36, 52, 7):
        for bx in (-5.4, -2.7, 0.0, 2.7, 5.4):
            for k in range(rng.randint(2, 5)):
                stacks[rng.choice(BOX_COLOURS)].append(((x + bx, y + by, 6 + 2.7 * k), (2.5, 6.4, 2.6)))
    kids = [hull, bow, *_containers(f"{name}_boxes", stacks)]
    return _group(name, (x, y, 0.0), kids)


def tugboat(name: str, x: float, y: float):
    hull = P._mesh_object(
        name + "_hull",
        [
            (P.mat("w_tug_hull", "#c0392b", 0.6, emit=0.1), [((x, y, -0.5), (4.2, 10, 2.0))]),
            (P.mat("w_tug_cabin", "#f4f4f4", 0.6), [((x, y - 1.0, 1.5), (3.2, 4, 2.6))]),
            (
                P.mat("w_tug_tyre", "#2d3436", 0.8),
                [((x + s * 2.2, y + dy, 0.4), (0.4, 1.2, 1.0)) for s in (-1, 1) for dy in (-2, 2)],
            ),
        ],
    )
    funnel = cones(name + "_funnel", P.mat("w_tug_funnel", "#f1c40f", 0.5), [(x, y - 1.6, 4.1, 0.6, 0.6, 1.8)], 10)
    return _group(name, (x, y, 0.0), [hull, funnel])


def port(scene) -> dict:
    """A container port. The quay is land (x < 0); the harbour water starts at x = 0 and the cranes stand on the
    edge with their booms over the water; the ship is moored at x = 24; container stacks fill the yard behind."""
    rng = random.Random(1215)
    sky(scene, "#f3e3cf", "#5b9fdc", sun=4.4, sun_dir=(48, -40))
    ground("#8f969c", 0.9)
    water = P._mesh_object(
        "w_harbour", [(P.mat("w_sea", "#1f86b8", rough=0.06), [((1500, 0, -0.08), (3000, 6000, 0.1))])]
    )
    P._mesh_object(
        "w_quay",
        [
            (P.mat("w_quay_edge", "#d9d4c7", 0.8), [((-0.6, 0, -0.02), (1.2, 6000, 0.12))]),
            (P.mat("w_yellow", "#f2c230", 0.8), [((-3.5, y, 0.0), (0.25, 3.0, 0.02)) for y in range(-300, 300, 6)]),
        ],
    )
    cones(
        "w_bollards",
        P.mat("w_bollard", "#2d3436", 0.6),
        [(-1.6, y, 0, 0.35, 0.25, 0.8) for y in range(-200, 200, 12)],
        8,
    )
    rails = [((dx, 0, -0.01), (0.3, 6000, 0.06)) for dx in (-6.5, 8.5)]
    P._mesh_object("w_rails", [(P.mat("w_rail", "#5d6d7e", 0.4, metal=0.6), rails)])
    cranes = [
        crane(f"w_crane{k}", 0.0, y, c)
        for k, (y, c) in enumerate(((-50, "#c0392b"), (0, "#2e86de"), (50, "#c0392b"), (100, "#2e86de")))
    ]
    ship = container_ship("w_ship", 24.0, 10.0, rng)
    stacks = {c: [] for c in BOX_COLOURS}
    for bx in range(-70, -14, 7):
        for by in range(-140, 140, 9):
            if abs(by + 16) < 10:
                continue
            for k in range(rng.randint(1, 4)):
                stacks[rng.choice(BOX_COLOURS)].append(((bx, by, 2.7 * k), (2.5, 6.4, 2.6)))
    yard = _containers("w_yard", stacks)
    P._mesh_object(
        "w_sheds",
        [
            (P.mat("w_shed", "#d5dbe0", 0.8), [((-110, y, 0), (30, 50, 12)) for y in (-90, -30, 30, 90)]),
            (P.mat("w_shed_roof", "#5d6d7e", 0.7), [((-110, y, 12), (31, 51, 0.8)) for y in (-90, -30, 30, 90)]),
        ],
    )
    for k, y in enumerate((-90, -30, 30, 90)):
        _gable(f"w_shed_gable{k}", -110, y, 30, 50, 12.8, 4.0, "#5d6d7e")
    tug = tugboat("w_tug", 9.0, -40.0)
    P._mesh_object("w_breakwater", [(P.mat("w_rock", "#7d7a74", 0.95), [((120, 120, -0.5), (12, 260, 3.5))])])
    cones("w_harbour_light", P.mat("w_lh_green", "#27ae60", 0.6, emit=0.4), [(120, -10, 3, 1.4, 1.1, 8)], 16)
    _boats(rng, [rng.uniform(150, 300) for _ in range(5)], [rng.uniform(-200, 200) for _ in range(5)])
    return {
        "spot": Vector((-8, -16, 0)),
        "landmark": Vector((18, 0, 22)),
        "cranes": cranes,
        "ship": ship,
        "tug": tug,
        "water": water,
        "yard": yard,
    }


WORLDS = {"beach": beach, "farm": farm, "snow": snow, "desert": desert, "fair": fair, "jungle": jungle, "port": port}


def build(spec: dict, ctx, scene, params: dict) -> None:
    """A preview of one world: you stand at its spot, the camera looks past you at the landmark."""
    stage = params.get("stage", "beach")
    stage = stage if stage in STAGES else "beach"
    f0, f1 = ctx.frame_start, ctx.frame_end
    pts = WORLDS[stage](scene)
    spot, mark = pts["spot"], pts["landmark"]
    d = (mark - spot).normalized()
    d.z = 0
    you = _hero(tuple(spot), math.atan2(d.y, d.x) - math.pi / 2, f0)
    you.raise_arm(f0 + 10, f0 + 20, "R", hold=40)
    cam = spot - d * 9 + Vector((-d.y, d.x, 0)) * -3 + Vector((0, 0, 2.0))
    _camera(scene, tuple(cam), tuple(spot.lerp(mark, 0.12) + Vector((0, 0, 3))), 22, f0, f1, 0.2)
