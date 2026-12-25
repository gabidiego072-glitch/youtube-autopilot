"""The sets of the long film. Under the ground, two bunkers back to back: yours (the one of the short film) and, behind
its front wall, Nilo's, turned round. B(p) takes a point of a room to the same place of his. Cut open from +x they
make a doll's house. Far away: the snowy field at night, the trench of the short film, and a bedroom years later."""

from __future__ import annotations

import math
import random

import bpy

from film3d.bunker import room as R
from film3d.bunker_largo import cast as C
from film3d.lib import build as BD
from film3d.lib import kit as K
from film3d.lib import people as P
from film3d.submarino import boat as SB

V, FAR = K.V, R.FAR
WA, WB = -3.40, -3.90  # the two faces of the wall between the bunkers
MID = WA + WB
PIPE = V((-0.95, 0, 1.25))
JOINT = V((-0.95, WA + 0.34, 1.25))  # where the pipe bursts
HOLE = V((0.15, WA, 1.0))
MHOLE = V((1.15, WA, 0.0))
NICHE = (-2.55, -1.35)  # y of the pantry's mouth, in the right-hand side wall
LADDER = V((-1.62, -1.25, 0))
SNOW = V((120, 0, 0))
HOME = V((180, 0, 0))
HATCH_A, HATCH_B = SNOW + V((-2.7, 0, 0)), SNOW + V((2.9, -0.7, 0))
TOWER = SNOW + V((11, -34, 8.5))


def B(p):
    """The same spot, in Nilo's bunker."""
    p = V(p)
    return V((-p.x, MID - p.y, p.z))


def canmesh(m, name, colour, kind):
    """One tin in one mesh: painted band and a picture of what is inside."""
    c = R.can(m, name, colour)
    if kind == "beet":
        K.ball(name + "_b", (0.017, 0.005, 0.017), (0, -0.0475, 0.050), K.mat("beetm", "#e0408a", 0.5), c, seg=12)
        K.ball(name + "_l", (0.006, 0.004, 0.014), (0, -0.0475, 0.074), K.mat("beetl", "#4fae3a", 0.5), c, seg=8)
    elif kind == "peach":
        K.ball(name + "_b", (0.017, 0.005, 0.017), (0, -0.0475, 0.053), K.mat("peachm", "#ff9a3c", 0.5), c, seg=12)
        K.ball(name + "_l", (0.012, 0.004, 0.005), (0.007, -0.0475, 0.073), K.mat("beetl", "#4fae3a", 0.5), c, seg=8)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    vs, fs, mi, mats = [], [], [], []
    for o in (c, *c.children):
        me = o.evaluated_get(dg).to_mesh()
        mt = o.data.materials[0]
        if mt not in mats:
            mats.append(mt)
        n = len(vs)
        vs += [tuple(o.matrix_world @ v.co) for v in me.vertices]
        fs += [tuple(n + i for i in p.vertices) for p in me.polygons]
        mi += [mats.index(mt)] * len(me.polygons)
    for o in (*c.children, c):
        bpy.data.objects.remove(o)
    ob = BD.mesh(name, vs, fs, mats, mi=mi)
    ob.location = FAR
    return ob


def tin(src, loc, yaw=0.0, s=1.45, parent=None):
    ob = bpy.data.objects.new(src.name, src.data)
    ob.location, ob.rotation_euler, ob.scale = loc, (0, 0, yaw), (s, s, s)
    return K.link(ob, parent)


def ribbon(name, colour, r=0.066):
    """A ribbon round a tin (scale 1.45), with its bow."""
    e = K.empty(name, FAR)
    m = K.mat(name + "_m", colour, 0.45, sheen=0.5, coat=0.2)
    K.lathe(name + "_b", [(r + 0.001, 0.066), (r + 0.004, 0.068), (r + 0.004, 0.092), (r + 0.001, 0.094)], (0, 0, 0), m, e, seg=28)
    K.lathe(name + "_b2", [(0, 0.162), (r + 0.004, 0.162), (r + 0.004, 0.158)], (0, 0, 0), m, e, seg=28).scale = (0.18, 1.0, 1.0)
    K.clay(name + "_w", [("ball", (0, 0, 0.180), 0.014), *[("ball", (k * 0.034, 0, 0.192), (0.034, 0.014, 0.020), (0, -k * 0.45, 0)) for k in (-1, 1)], *[("caps", (0, 0, 0.180), (k * 0.045, -0.02, 0.170), 0.008, 0.010) for k in (-1, 1)]], m, voxel=0.004, smooth_it=2, parent=e)
    return e


def wall_ring(name, mat, inner, y0, y1, rect=(-2.25, 2.25, -0.02, 3.35), seed=0):
    """The wall with a jagged hole: inner = (centre x, z, half width, half height, jag)."""
    cx, cz, rx, rz, jag = inner
    rng = random.Random(seed)
    N = 156
    vs, fs = [], []
    x0, x1, z0, z1 = rect
    ins, outs = [], []
    M = 13  # corners of broken concrete, joined by straight edges (one per vertex looked like a spiky star)
    corners = [rng.uniform(-1, 1) for _ in range(M)]
    for i in range(N):
        a = 2 * math.pi * i / N
        c, s = math.cos(a), math.sin(a)
        u = i * M / N
        q = 1 + jag * (corners[int(u)] * (1 - u % 1) + corners[(int(u) + 1) % M] * (u % 1) + rng.uniform(-0.18, 0.18))
        ins.append((cx + rx * c * q, max(z0 + 0.05, cz + rz * s * q)))
        t = min(((x1 if c > 0 else x0) - cx) / c if abs(c) > 1e-6 else 1e9, ((z1 if s > 0 else z0) - cz) / s if abs(s) > 1e-6 else 1e9)
        outs.append((cx + c * t, cz + s * t))
    for y, w in ((y1, 0.0), (y0, 0.0)):
        for (ix, iz), (ox, oz) in zip(ins, outs, strict=True):
            vs += [(ix, y, iz), ((ix + ox) / 2, y, (iz + oz) / 2), (ox, y, oz)]
        _ = w
    n = N * 3
    for i in range(N):
        j = (i + 1) % N
        for k in range(2):
            fs.append((i * 3 + k, i * 3 + k + 1, j * 3 + k + 1, j * 3 + k))
            fs.append((n + i * 3 + k, n + j * 3 + k, n + j * 3 + k + 1, n + i * 3 + k + 1))
    # the broken edge: rough concrete, bulging inside the wall in lumps (two faces alone looked like folded paper)
    K2 = 9
    lump = [[rng.uniform(-1, 1) for _ in range(26)] for _ in range(4)]
    rows = [[i * 3 for i in range(N)]]
    for k in range(1, K2):
        v = k / K2
        row = []
        for i in range(N):
            ix, iz = ins[i]
            u = i * 26 / N
            r0, r1 = lump[int(v * 3)], lump[int(v * 3) + 1]
            g = lambda r: r[int(u)] * (1 - u % 1) + r[(int(u) + 1) % 26] * (u % 1)  # noqa: E731, B023
            big = g(r0) * (1 - v * 3 % 1) + g(r1) * (v * 3 % 1)
            d = 1 - math.sin(math.pi * v) ** 0.7 * (0.055 + 0.045 * big + 0.018 * rng.uniform(-1, 1))
            row.append(len(vs))
            vs.append((cx + (ix - cx) * d, y1 + (y0 - y1) * v + rng.uniform(-0.012, 0.012), max(z0 + 0.03, cz + (iz - cz) * d)))
        rows.append(row)
    rows.append([n + i * 3 for i in range(N)])
    for a_, b_ in zip(rows, rows[1:], strict=False):
        for i in range(N):
            j = (i + 1) % N
            fs.append((a_[i], a_[j], b_[j], b_[i]))
    # corners of the rectangle
    ob = BD.mesh(name, vs, fs, mat, smooth=False)
    return ob


def earth_mat():
    m = K.scan("earthcut", "brown_mud_02", 2.2, tint="#a87850", fallback="#5a3a24", rough=0.95)
    return m


def fossils(m, r):
    """What the earth between the two sides hides: stones, roots, an ammonite and a very old bone."""
    rng = random.Random(9)
    st = [K.mat("stoneA", "#8c8276", 0.8, bump=(9, 0.5)), K.mat("stoneB", "#6c5f55", 0.85, bump=(9, 0.5)), K.mat("stoneC", "#b09878", 0.8, bump=(9, 0.5))]
    spots = [[], [], []]
    for _ in range(150):
        y, z = rng.uniform(-22, 15), rng.uniform(-2.8, 8.6)
        if (-10.9 < y < 3.7 and -0.5 < z < 3.5) or (3.9 < z < 7.7 and -5.2 < y < 5.2):
            continue
        q = rng.uniform(0.07, 0.34)
        spots[rng.randrange(3)].append(((0.06 if z > 0 else 2.22, y, z), q, rng.uniform(0.55, 0.9)))
    for i in range(3):
        BD.rocks("stones", spots[i], st[i], seed=i)
    rt = K.mat("rootm", "#7a5236", 0.9, bump=(18, 0.6))
    for i in range(13):
        y = -20 + 2.75 * i + rng.uniform(-0.8, 0.8)
        z, x, pts = 8.95, 0.05, []
        for _j in range(7):
            pts.append((x, y, z))
            y += rng.uniform(-0.28, 0.28)
            z -= rng.uniform(0.10, 0.30)
        K.tube("root", pts, 0.05, rt, radii=[1.4, 1.1, 0.9, 0.7, 0.5, 0.35, 0.15])
    bone = K.mat("bonem", "#efe2c4", 0.55, sss=0.1)
    K.clay("bone", [("caps", (0.08, -7.6, -1.35), (0.08, -6.7, -1.15), 0.055, 0.05), ("ball", (0.08, -7.66, -1.28), 0.085), ("ball", (0.08, -7.62, -1.43), 0.085), ("ball", (0.08, -6.66, -1.07), 0.08), ("ball", (0.08, -6.62, -1.21), 0.08)], bone, voxel=0.012, smooth_it=3).location.x = 2.16
    K.tube("ammonite", [(2.24, 1.6 + 0.055 * a * math.cos(a), -1.3 + 0.055 * a * math.sin(a)) for a in [0.55 * i for i in range(1, 22)]], 0.07, K.mat("ammo", "#c8a878", 0.6, bump=(14, 0.8)), radii=[0.25 + 0.05 * i for i in range(1, 22)])


def section(m, r):
    """The earth in front, cut along x = 0 above the rooms and x = 2.2 below them, with grass on top far above."""
    e = earth_mat()
    k = K.scan("cutwall", "concrete_wall_007", 1.5, tint="#a89078", fallback="#6e6052", rough=0.9)
    g = r["cut"] = []
    y0, y1, top = -26.0, 18.0, 9.0
    for size, c in (
        ((0.3, y1 - y0, top - 3.12), (-0.10, (y0 + y1) / 2, (top + 3.12) / 2)),
        ((0.3, y1 - 3.36, 3.3), (-0.10, (y1 + 3.36) / 2, 1.5)),
        ((0.3, (MID - 3.36) - y0, 3.3), (-0.10, (y0 + MID - 3.36) / 2, 1.5)),
        ((0.3, y1 - y0, 3.4), (2.06, (y0 + y1) / 2, -1.78)),
        ((2.4, 0.3, 3.3), (1.1, 3.5, 1.5)),
    ):
        g.append(K.box("earth", size, c, e, 0.0))
    g.append(K.box("cutw", (2.24, WA - WB - 0.02, 3.3), (1.10, MID / 2, 1.58), k, 0.0))
    g.append(K.box("rim", (0.10, WA - WB - 0.02, 0.06), (2.2, MID / 2, 3.2), k, 0.0))
    g.append(K.box("sill", (2.2, WA - WB + 0.02, 0.08), (1.05, MID / 2, -0.041), m["floor"], 0.0))
    # the edge of the iron roof where it was cut
    for a, b in ((WA, 3.2), (MID - 3.2, WB)):
        g.append(K.box("roofedge", (0.10, b - a, 0.07), (0.05, (a + b) / 2, 3.12), m["rust"], 0.01))
    r["cutB"] = [K.box("earthB", (0.4, 7.0, 3.6), (2.05, -7.42, 1.75), e, 0.0)]  # hides his room until it is time
    grass = K.sheet("cutgrass", lambda u, v: (-6 + 6.2 * u, y0 + (y1 - y0) * v, top + 0.06 * math.sin(v * 90) + 0.05 * math.sin(v * 41 + u * 5)), 12, 160, K.scan("mudtop", "brown_mud_02", 2.6, tint="#b88868", fallback="#5a4030", rough=0.8))
    g.append(grass)
    sk = K.sheet("cutsky", lambda u, v: (-15, -46 + 85 * u, 7 + 17 * v), 4, 24, sky_mat(), sub=0)
    g.append(sk)
    for yy, h in ((-9.2, 2.6), (-4.4, 1.7), (3.2, 2.9), (8.6, 2.0)):
        g.append(K.tube("cuttree", [(-3, yy, 8.9), (-3, yy + 0.08, 9 + h * 0.5), (-3, yy - 0.1, 9 + h)], 0.12, m["black"], radii=[1.3, 1.0, 0.4]))
        g.append(K.tube("cutbr", [(-3, yy + 0.05, 9 + h * 0.55), (-3, yy + 0.5, 9 + h * 0.75), (-3, yy + 0.6, 9 + h * 0.95)], 0.06, m["black"], radii=[1.1, 0.8, 0.3]))
    r["cutOpen"] = [K.box("openT", (2.26, WA - WB, 1.45), (-1.13, MID / 2, 2.625), m["conc"], 0.0), K.box("openS", (1.65, WA - WB, 1.92), (-1.435, MID / 2, 0.94), m["conc"], 0.0)]
    r["cutOpen"].append(BD.rocks("openrocks", [((0.02 + 0.6 * ((i * 0.37) % 1) - 0.62 * ((i * 0.618) % 1), MID / 2 + 0.5 * (((i * 0.414) % 1) - 0.5), (0.04 if i % 3 else 1.92)), 0.05 + 0.07 * ((i * 0.77) % 1), 0.8) for i in range(26)], m["conc"], seed=8))
    fossils(m, r)
    letters(m, r)


def sky_mat():
    """A war sunset, from the horizon up."""
    mt = bpy.data.materials.new("cutskym")
    mt.use_nodes = True
    nt = mt.node_tree
    nt.nodes.clear()
    tc, sp, rp, em, out = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
    el = rp.color_ramp.elements
    while len(el) < 5:
        el.new(0.5)
    for e, (p, c) in zip(el, ((0.0, "#ffb060"), (0.14, "#f0783c"), (0.32, "#a84a50"), (0.6, "#4a3450"), (1.0, "#1e1c34")), strict=True):
        e.position, e.color = p, (*K.lin(c), 1)
    nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], rp.inputs[0])
    nt.links.new(rp.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    return mt


def letters(m, r):
    """The title, in rusty iron letters buried between the grass and the bunker."""
    import subprocess

    r["title"] = K.empty("title", FAR)
    r["free"] = K.point("freeL", FAR, 0, "#ffe0c0", 0.12)
    fp = subprocess.run(["fc-match", "-f", "%{file}", "Inter:weight=210"], capture_output=True, text=True).stdout.strip()
    ft = bpy.data.fonts.load(fp) if fp else None
    red = K.mat("titlem", "#d8360e", 0.75, bump=(34, 0.5))
    for text, size, z in (("100 DÍAS", 2.05, 5.55), ("EN UN BÚNKER", 1.12, 4.25)):
        cu = bpy.data.curves.new("titlet", "FONT")
        cu.body, cu.size, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.align_x = text, size, 0.14, 0.022, 2, "CENTER"
        if ft:
            cu.font = ft
        cu.materials.append(red)
        o = K.link(bpy.data.objects.new("titlet", cu), r["title"])
        o.rotation_euler = (math.pi / 2, 0, math.pi / 2)
        o.location = (0.25, 0, z)
    r["titleL"] = K.area("titleL", (7, 3.5, 9.2), (0, 0, 5.3), 2.5, 0, "#ffc890")


def bricks(m, rest):
    """Loose stones that burst out of the wall."""
    rng = random.Random(21)
    out = []
    for i in range(34):
        a, q = rng.uniform(0, 6.28), rng.uniform(0.06, 0.17)
        p = HOLE + V((0.62 * math.cos(a) * rng.uniform(0.2, 1), 0.02, 0.8 * math.sin(a) * rng.uniform(0.2, 1)))
        o = K.box("chunk", (q, q * rng.uniform(0.6, 0.9), q * rng.uniform(0.5, 0.8)), FAR, m["conc"], q * 0.18, seg=1)
        out.append((o, p, V((rng.uniform(-0.8, 0.8) + (p.x - HOLE.x) * 0.9, rng.uniform(0.6, 2.4), rng.uniform(0.2, 1.8))), rng.uniform(0, 6)))
    _ = rest, i
    return out


def half_room(m, r, rng, blue=True):
    """Nilo's bunker, in the coordinates of yours, under an empty that turns it round."""
    g = K.empty("roomB", (0, MID, 0))
    g.rotation_euler = (0, 0, math.pi)
    iron = K.scan("ironB", "green_metal_rust", 1.6, tint="#9ab8e0", fallback="#4a5a74", rough=0.55)
    back = R.BACK

    def arch(u, v):
        a, y = math.pi * u, back - 6.6 * v
        q = R.W + 0.022 * math.sin(2 * math.pi * y / 0.14)
        return (-q * math.cos(a), y, R.Z0 + q * math.sin(a))

    # u: 0 is x = -W. In the turned room the half to keep when cut open is the one at local +x
    r["archB"] = K.sheet("archB", arch, 40, 380, iron, g, sub=0)
    r["archBL"] = K.sheet("archBL", lambda u, v: arch(0.5 + 0.5 * u, v), 20, 380, iron, g, sub=0)
    for y in (0.2, 1.62, 3.06, -1.25, -2.9):
        ribs(m, g, y, r, "B", 1)
    for k in (-1, 1):
        o = K.box("sideB", (0.1, 6.6, 1.06), (k * 2.12, back - 3.3, 0.5), m["wood"], 0.0, g)
        if k < 0:
            r["hideB"].append(o)
    K.box("floorB", (4.3, 6.6, 0.08), (0, back - 3.3, -0.04), m["floor"], 0.0, g)
    K.box("backB", (4.4, 0.16, 3.4), (0, back + 0.08, 1.6), m["conc"], 0.0, g)
    # his door, his bunk, his stove, his shelf
    K.box("doorB", (0.96, 0.08, 1.95), (0.5, back - 0.03, 0.98), K.scan("doorB", "green_metal_rust", 1.2, tint="#86a4d4", fallback="#3a5070", rough=0.5), 0.02, g)
    for z in (0.3, 1.0, 1.68):
        K.box("barB", (0.9, 0.03, 0.10), (0.5, back - 0.085, z), m["rust"], 0.01, g)
    for x in (1.20, 1.98):
        for y in (1.25, 3.08):
            K.box("postB", (0.07, 0.07, 1.1), (x, y, 0.55), m["wood"], 0.01, g)
    K.box("bunkB", (0.84, 1.88, 0.07), (1.59, 2.16, 0.42), m["wood"], 0.01, g)
    K.box("mattB", (0.76, 1.78, 0.11), (1.59, 2.16, 0.51), m["linen"], 0.045, g)
    bl = P.cloth_mat("blanketB", "#3a62b0")
    K.sheet("blkB", lambda u, v: (1.985 - 0.80 * u, 1.28 + 1.15 * v, 0.585 + 0.012 * math.sin(u * 9 + v * 5) - 1.26 * max(0, u - 0.93) + 0.010 * math.sin(v * 17)), 26, 26, bl, g, thick=0.018)
    K.box("pillB", (0.56, 0.34, 0.12), (1.59, 2.83, 0.62), m["linen"], 0.055, g, rot=(0.12, 0, 0.05))
    for z in (0.92, 1.24):
        K.box("shelfB", (0.82, 0.26, 0.035), (-1.1, back - 0.14, z), m["wood"], 0.008, g)
    for x in (-1.49, -0.71):
        K.box("shelfBs", (0.035, 0.26, 0.66), (x, back - 0.14, 1.08), m["wood"], 0.008, g)
    r["peachesB"] = [tin(r["peach"], (-1.40 + 0.155 * i, back - 0.2, z), rng.uniform(-0.4, 0.4), parent=g) for z in (0.938, 1.258) for i in range(5)]
    # an iron stove that glows
    blk = K.mat("stovem", "#2a2a30", 0.5, metal=0.6, bump=(30, 0.3))
    K.lathe("stove", [(0, 0.12), (0.22, 0.12), (0.25, 0.18), (0.25, 0.62), (0.27, 0.65), (0.27, 0.68), (0, 0.70)], (1.55, 0.2, 0), blk, g)
    K.tube("stovep", [(1.55, 0.2, 0.68), (1.55, 0.2, 1.9)], 0.06, blk, g, kind="POLY")
    K.box("stoved", (0.20, 0.03, 0.15), (1.55, -0.04, 0.38), K.glow("stoveg", "#ff7a2a", 5.0), 0.02, g)
    r["stoveL"] = K.point("stoveL", (1.4, -0.25, 0.45), 14, "#ff8a3a", 0.12, g)
    # lamp
    pv = K.empty("pendB", (0.1, 0.9, 2.98), g)
    K.tube("cableB", [(0, 0, 0.1), (0, 0, -0.42)], 0.007, m["black"], pv, kind="POLY")
    K.lathe("shadeB", [(0.03, 0.0), (0.05, -0.02), (0.17, -0.10), (0.18, -0.108), (0.17, -0.104), (0.045, -0.03)], (0, 0, -0.40), K.mat("shadeBm", "#3a4a6a", 0.35, coat=0.5), pv)
    gb = K.glow("bulbB", "#ffdca0", 26.0)
    K.ball("bulbB", (0.042, 0.042, 0.052), (0, 0, -0.51), gb, pv)
    r["bulbBm"], r["lampB"], r["pendB"] = gb, K.point("lampB", (0, 0, -0.55), 150, "#ffdcae", 0.05, pv), pv
    # a crate to sit on by the pipe, and his drawings
    K.box("crateB", (0.52, 0.42, 0.42), (1.55, -1.7, 0.21), m["wood"], 0.012, g)
    for i, (x, z) in enumerate(((-0.35, 1.9), (0.1 - 1.55, 1.95))):
        K.box("papB", (0.27, 0.004, 0.21), (x, back - 0.01, z), m["paper"], 0.0, g, rot=(0, 0.08 * (-1) ** i, 0))
        K.box("papBh", (0.09, 0.004, 0.07), (x, back - 0.014, z - 0.03), K.mat("crhouse" + str(i), ("#3d6fa5", "#c8402c")[i], 0.8), 0.0, g)
    r["roomB"] = g
    return g


def ribs(m, g, y, r, tag, keep):
    """A steel rib, and the half of it that stays when the room is cut open (keep = the side of x)."""
    q = 2.04
    full = K.tube("ribF" + tag, [(-q, y, 0)] + [(-q * math.cos(a), y, R.Z0 + q * math.sin(a)) for a in [math.pi * i / 16 for i in range(17)]] + [(q, y, 0)], 0.045, m["rust"], g)
    half = K.tube("ribH" + tag, [(keep * q, y, 0)] + [(keep * q * math.cos(a), y, R.Z0 + q * math.sin(a)) for a in [math.pi / 2 * i / 8 for i in range(9)]], 0.045, m["rust"], g)
    r["hide" + tag].append(full)
    r["show" + tag].append(half)


def dress(m, r, pr, rng):
    """Your bunker, front half and the things that make it a home."""
    # the front half gets its ribs and a second lamp
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] == "rib":
            bpy.data.objects.remove(o)
    for y in (0.2, 1.62, 3.06, -1.25, -2.9):
        ribs(m, None, y, r, "A", -1)
    pv = K.empty("pend2", (0.0, -1.75, 2.98))
    K.tube("cable2", [(0, 0, 0.1), (0, 0, -0.42)], 0.007, m["black"], pv, kind="POLY")
    K.lathe("shade2", [(0.03, 0.0), (0.05, -0.02), (0.17, -0.10), (0.18, -0.108), (0.17, -0.104), (0.045, -0.03)], (0, 0, -0.40), bpy.data.materials["shadem"], pv)
    K.ball("bulb2", (0.042, 0.042, 0.052), (0, 0, -0.51), r["bulbm"], pv)
    r["pend2"], r["lamp2"] = pv, K.point("lamp2", (0, 0, -0.55), 120, "#ffd09a", 0.05, pv)
    # the side wall with the pantry behind it
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] == "side" and o.location.x > 0:
            bpy.data.objects.remove(o)
    a, b = NICHE
    for y0, y1, z0, z1 in ((b, 3.2, -0.03, 1.03), (WA, a, -0.03, 1.03), (a, b, 0.93, 1.03)):
        r["hideA"].append(K.box("side", (0.1, y1 - y0, z1 - z0), (2.12, (y0 + y1) / 2, (z0 + z1) / 2), m["wood"], 0.0))
    r["planks"] = []
    for i in range(4):
        w = (b - a) / 4
        o = K.box("plank", (0.045, w * 1.03, 0.98), (0, 0, 0.49), m["wood"], 0.010)
        o.data.transform(K.Matrix.Translation((0, 0, 0.49)))
        o.location = (2.06, a + w * (i + 0.5), 0)
        r["planks"].append(o)
    ym, yl = (a + b) / 2, b - a
    r["niche"] = []
    dk = K.scan("nichem", "concrete_wall_007", 1.6, tint="#c0a890", fallback="#7a7068", rough=0.9)
    for size, c in (((1.5, 0.06, 1.1), (2.92, a - 0.02, 0.5)), ((1.5, 0.06, 1.1), (2.92, b + 0.02, 0.5)), ((0.06, yl, 1.1), (3.66, ym, 0.5)), ((1.5, yl, 0.06), (2.92, ym, -0.03)), ((1.5, yl, 0.06), (2.92, ym, 1.0))):
        r["niche"].append(K.box("niche", size, c, dk, 0.0))
    r["nicheL"] = K.area("nicheL", (3.0, ym, 0.93), (2.9, ym, 0.0), 0.5, 0, "#ffc890")
    for k, y in enumerate((a + 0.13, a + 0.30, b - 0.30, b - 0.13)):
        for x in range(9):
            for z in range(4 if k in (0, 3) else 3):
                r["niche"].append(tin(r["beet"], (2.30 + 0.148 * x, y + rng.uniform(-0.008, 0.008), 0.162 * z), rng.uniform(-3, 3) if k in (0, 3) else rng.uniform(-0.4, 0.4) + (math.pi / 2), 1.42))
    for y in range(4):
        for z in range(5):
            r["niche"].append(tin(r["beet"], (3.55, a + 0.42 + 0.13 * y, 0.162 * z), -math.pi / 2 + rng.uniform(-0.3, 0.3), 1.42))
    # shelves full of beetroot, and the pile that does not fit
    r["beets"] = [tin(r["beet"], c.location, rng.uniform(-0.5, 0.5)) for c in r["cans"]]
    pile = []
    for z, n in enumerate((6, 5, 4, 3, 2, 1)):
        for i in range(n):
            for d in range(2 if z < 4 else 1):
                pile.append(((0.15 * (i - (n - 1) / 2)), 0.15 * d - 0.07 * (z % 2), 0.160 * z))
    r["pile"] = [tin(r["beet"], V((1.05, 0.55, 0)) + V(p), rng.uniform(-0.35, 0.35)) for p in pile]
    # the pipe that crosses the wall, its joint, its valve and the pipe that goes up
    pm = K.mat("pipem", "#a8603a", 0.32, metal=1.0, bump=(20, 0.15))
    pj = K.mat("pipej", "#7a4528", 0.4, metal=1.0, bump=(20, 0.2))
    x, z = PIPE.x, PIPE.z
    r["pipe"] = K.tube("pipeA", [(x, WB - 0.62, z), (x, WA + 0.62, z)], 0.055, pm, kind="POLY")
    for y0, s in ((WA + 0.62, 1), (WB - 0.62, -1)):
        K.tube("elbow", [(x, y0 - 0.02 * s, z), (x, y0 + 0.10 * s, z), (x, y0 + 0.14 * s, z + 0.04), (x, y0 + 0.14 * s, z + 0.14)], 0.055, pm)
        K.tube("riser", [(x, y0 + 0.14 * s, z + 0.12), (x, y0 + 0.14 * s, 2.86)], 0.055, pm, kind="POLY")
        for q in (0.02, 0.44):
            K.lathe("flange", [(0.055, -0.02), (0.10, -0.02), (0.105, 0), (0.10, 0.02), (0.055, 0.02)], (x, y0 - (0.62 - q) * s, z), pj, rot=(math.pi / 2, 0, 0))
        K.lathe("flange", [(0.055, -0.02), (0.10, -0.02), (0.105, 0), (0.10, 0.02), (0.055, 0.02)], (x, y0 + 0.14 * s, z + 0.16), pj)
    r["valve"] = SB.wheel("valve", 0.13, bpy.data.materials["redw"], m["steel"], None, (x, WA + 0.76, z + 0.95), 3, 0.014)
    r["valve"].location = (x, WA + 0.86, z + 0.95)
    K.tube("valves", [(x, WA + 0.76, z + 0.95), (x, WA + 0.86, z + 0.95)], 0.016, m["steel"], kind="POLY")
    wr = K.empty("wrap", (x, JOINT.y + 0.02, z))  # the rag that mends it
    rg = K.mat("ragm", "#c8321f", 0.85, sheen=0.3, bump=(60, 0.25))
    K.lathe("wrapb", [(0.055, -0.135), (0.100, -0.12), (0.118, -0.06), (0.110, -0.01), (0.122, 0.05), (0.100, 0.12), (0.055, 0.135)], (0, 0, 0), rg, wr, rot=(math.pi / 2, 0, 0))
    K.clay("wrapk", [("ball", (0.03, 0, 0.125), 0.036), ("caps", (0.03, 0, 0.13), (0.115, 0.03, 0.155), 0.014, 0.026), ("caps", (0.03, 0, 0.13), (0.10, -0.07, 0.06), 0.014, 0.028)], rg, voxel=0.006, smooth_it=3, parent=wr)
    r["wrap"] = list(wr.children)
    r["plugh"] = R.helmet("plughelm", "#5f7040", 0.20)
    r["plugh"].location = FAR
    # the mouse's front door, on both sides
    dkm = K.mat("mousehole", "#050403", 1.0)
    r["mholes"] = []  # they float in the air when the wall is cut open: hidden then
    for y, s in ((WA + 0.004, 1), (WB - 0.004, -1)):
        n = 20
        vs = [(MHOLE.x + 0.115 * math.cos(q), y, 0.0 + 0.17 * math.sin(q) ** 0.75 if 0 < i < n else 0.0) for i, q in enumerate([math.pi * i / n for i in range(n + 1)])]
        r["mholes"].append(BD.mesh("mhole", vs, [tuple(range(n + 1))], dkm, smooth=False))
        r["mholes"].append(BD.rocks("mrim", [((MHOLE.x + 0.13 * math.cos(q), y + 0.01 * s, 0.01 + 0.19 * math.sin(q)), rng.uniform(0.025, 0.04), 0.9) for q in [math.pi * i / 9 for i in range(10)]], K.mat("stoneA", "#8c8276", 0.8, bump=(9, 0.5)), seed=3))
    # ladder and shaft to the surface
    lm = K.mat("ladderm", "#8a8f96", 0.4, metal=0.9, bump=(20, 0.2))
    for k in (-1, 1):
        K.tube("ladr", [LADDER + V((0, k * 0.21, 0)), LADDER + V((0, k * 0.21, 2.6))], 0.021, lm, kind="POLY")
    for i in range(9):
        K.tube("rung", [LADDER + V((0, -0.21, 0.24 + 0.28 * i)), LADDER + V((0, 0.21, 0.24 + 0.28 * i))], 0.015, lm, kind="POLY")
    K.box("shaftd", (0.62, 0.70, 0.03), LADDER + V((0.16, 0, 2.36)), dkm, 0.0, rot=(0, -0.70, 0))
    for y in (-0.36, 0.36):
        K.box("shaftf", (0.72, 0.07, 0.06), LADDER + V((0.17, y, 2.35)), m["rust"], 0.01, rot=(0, -0.70, 0))
    # a home: barrel, boots, map, first aid, buckets, the electric box and its wires
    SB.put(pr, "bucket", (-1.72, 0.55, 0), (0, 0, 20))
    SB.put(pr, "box", (1.62, -0.55, 0), (0, 0, 96))
    r["ammo"] = SB.put(pr, "ammo", (-1.55, -2.65, 0), (0, 0, 78))
    SB.put(pr, "pan", (-1.93, 0.72, 1.28), (0, 82, 0))
    br = K.scan("barrelw", "rough_wood", 0.7, tint="#c08858", fallback="#6a4428")
    bl = K.empty("barrel", (1.62, -3.0, 0))
    K.lathe("bar", [(0, 0.02), (0.24, 0.02), (0.255, 0.0), (0.29, 0.22), (0.30, 0.42), (0.29, 0.62), (0.255, 0.84), (0.235, 0.84), (0.235, 0.80), (0, 0.80)], (0, 0, 0), br, bl)
    for z, q in ((0.10, 0.274), (0.27, 0.298), (0.57, 0.298), (0.74, 0.276)):
        K.lathe("hoop", [(q, -0.022), (q + 0.006, -0.02), (q + 0.006, 0.02), (q, 0.022)], (0, 0, z), m["rust"], bl)
    eb = K.empty("ebox", (-1.86, -0.45, 1.42))
    eb.rotation_euler = (0, 0.18, 0)
    K.box("ebx", (0.12, 0.36, 0.46), (0, 0, 0), K.mat("eboxm", "#8a8f86", 0.5, coat=0.2, bump=(30, 0.2)), 0.02, eb)
    K.box("ebd", (0.012, 0.30, 0.40), (0.062, 0, 0), K.mat("eboxd", "#c8b84a", 0.5, coat=0.2), 0.01, eb)
    bolt = K.sheet("bolt", lambda u, v: (0.071, 0.0, 0.0), 1, 1, m["black"], eb, sub=0)
    bolt.data.clear_geometry()
    bolt.data.from_pydata([(0.071, y, z) for y, z in ((0.03, 0.12), (-0.07, -0.02), (-0.005, -0.02), (-0.03, -0.12), (0.07, 0.03), (0.005, 0.03))], [], [(0, 1, 2, 5), (5, 2, 3, 4)])
    r["ebox"] = K.ball("eled", 0.018, (0.072, 0.11, 0.17), K.glow("eledm", "#5aff6a", 6.0), eb, seg=12)
    for k, c in ((0, "#c8402c"), (1, "#e0a83a"), (2, "#2a2a30")):
        dy = -0.10 + 0.10 * k
        K.tube("wire", [(-1.84, -0.45 + dy, 1.20), (-1.95, -0.45 + dy, 0.95), (-2.0, -0.42 + dy, 0.62 - 0.04 * k), (-1.98, -0.9 + dy, 0.52 - 0.05 * k), (-2.0, -1.9, 0.56 - 0.05 * k), (-2.02, -2.9, 0.52 - 0.05 * k)], 0.013, K.mat("wire" + c[1:], c, 0.45, coat=0.3))
    # his map and a string of socks
    K.box("map", (0.86, 0.008, 0.56), (-0.60, WA + 0.012, 2.12), m["paper"], 0.0)
    ink = K.mat("mapink", "#8a5a34", 0.8)
    for j in range(5):
        K.tube("mapl", [(-0.98 + 0.19 * i, WA + 0.02, 1.95 + 0.085 * j + 0.05 * math.sin(i * 1.7 + j * 2.2)) for i in range(5)], 0.0035, ink, res=1)
    K.tube("mapx", [(-0.42, WA + 0.02, 2.02), (-0.34, WA + 0.02, 2.10)], 0.007, bpy.data.materials["redw"], kind="POLY")
    K.tube("mapx", [(-0.34, WA + 0.02, 2.02), (-0.42, WA + 0.02, 2.10)], 0.007, bpy.data.materials["redw"], kind="POLY")
    r["line"] = [K.tube("cord", [(-1.82, -2.0, 2.06), (-0.7, -2.1, 1.98), (0.6, -2.1, 1.98), (1.82, -2.0, 2.06)], 0.006, m["linen"])]
    # a stool, a mug, cards
    st = K.empty("stool", FAR)
    K.lathe("stoolt", [(0, 0.42), (0.19, 0.42), (0.20, 0.44), (0.19, 0.465), (0, 0.465)], (0, 0, 0), m["wood"], st)
    for a_ in (0.5, 2.6, 4.7):
        K.tube("stooll", [(0.13 * math.cos(a_), 0.13 * math.sin(a_), 0.43), (0.19 * math.cos(a_), 0.19 * math.sin(a_), 0)], 0.02, m["wood"], st, kind="POLY")
    r["stool"] = st
    bm = P.cloth_mat("curtain", "#3a62b0")
    r["curtain"] = K.sheet("curtain", lambda u, v: (HOLE.x - 0.95 + 1.9 * u, WA + 0.05 + 0.030 * math.sin(u * 34) * (0.35 + 0.65 * v) + 0.02 * math.sin(u * 9 + v * 3), 2.16 - 0.05 * math.sin(math.pi * u * 4) ** 2 * (1 - v) - 2.08 * v), 90, 20, bm, thick=0.016)


def loose(m, r, rng):
    """Everything that moves from hand to hand or falls."""
    r["spoon"], r["spoonB"] = C.spoon(m), C.spoon(m)
    r["harm"], r["pick"] = C.harmonica(m), C.pick(m)
    r["sock"], r["basket"], r["flower"] = C.sockball(), C.basket(), C.flower()
    r["t1"], r["t2"], r["t3"], r["t4"] = tin(r["beet"], FAR), tin(r["peach"], FAR), tin(r["beet"], FAR), tin(r["peach"], FAR)
    r["ribB"], r["ribR"] = ribbon("ribbonB", "#2f7ae8"), ribbon("ribbonR", "#e8302e")
    r["ribR2"] = r["ribR"]
    r["bit"] = K.empty("bit", FAR)  # beetroot or peach on the spoon
    r["bits"] = [K.clay("bitb", [("ball", (0, 0, 0), (0.030, 0.026, 0.018)), ("ball", (0.012, 0.006, 0.010), (0.020, 0.020, 0.014))], K.mat("beetflesh", "#8a1450", 0.18, coat=0.8, sss=0.2), voxel=0.003, smooth_it=3, parent=r["bit"]),
                 K.clay("bitp", [("ball", (0, 0, 0), (0.034, 0.026, 0.016)), ("ball", (0.014, 0.0, 0.010), (0.024, 0.020, 0.014))], K.mat("peachflesh", "#ff9a2a", 0.14, coat=0.9, sss=0.35), voxel=0.003, smooth_it=3, parent=r["bit"])]
    # a chalk, a candle, the trap
    r["chalk"] = K.tube("chalkp", [(0, 0, -0.03), (0, 0, 0.04)], 0.010, m["chalk"], kind="POLY")
    sw = K.mat("strawm", "#e8c86a", 0.6)
    r["straw1"], r["straw2"] = (K.tube("straw", [(0, 0, -0.02), (0, 0, z)], 0.007, sw, kind="POLY") for z in (0.20, 0.075))
    cd = r["candle"] = K.empty("candle", FAR)
    K.lathe("cplate", [(0, 0), (0.07, 0), (0.085, 0.015), (0.08, 0.017), (0.066, 0.006), (0, 0.006)], (0, 0, 0), m["steel"], cd)
    K.lathe("cwax", [(0, 0), (0.030, 0), (0.030, 0.10), (0.024, 0.115), (0.012, 0.108), (0, 0.106)], (0, 0, 0.005), K.mat("waxm", "#f6ead0", 0.5, sss=0.4), cd)
    K.tube("wick", [(0, 0, 0.10), (0.002, 0, 0.135)], 0.003, m["black"], cd, kind="POLY")
    fl = r["cflame"] = K.empty("cflame", (0, 0, 0.128), cd)
    K.clay("cfl", [("ball", (0, 0, 0.022), 0.016), ("caps", (0, 0, 0.022), (0, 0, 0.066), 0.015, 0.003)], K.glow("cflm", "#ffb04a", 30.0), voxel=0.002, smooth_it=3, parent=fl)
    r["candleL"] = K.point("candleL", (0, 0, 0.17), 0, "#ffa04a", 0.03, cd)
    r["smoke"] = [K.ball("smoke", 0.02, FAR, BD.puff_mat("smokem", "#c8c4c0", 0.6) if i == 0 else bpy.data.materials["smokem"], seg=14) for i in range(7)]
    tr = r["trap"] = K.empty("trap", FAR)
    tb = r["tbox"] = K.empty("tbox", (0, 0, 0), tr)
    for x in (-0.33, 0.33):
        K.box("tb", (0.04, 0.70, 0.50), (x, 0, 0.25), m["wood"], 0.008, tb)
    for y in (-0.33, 0.33):
        K.box("tb", (0.70, 0.04, 0.50), (0, y, 0.25), m["wood"], 0.008, tb)
    K.box("tb", (0.72, 0.72, 0.04), (0, 0, 0.51), m["wood"], 0.008, tb)
    r["stick"] = K.tube("tstick", [(0, 0, 0), (0, 0, 0.44)], 0.013, m["wood"], tr, kind="POLY")
    r["bait"] = SB.cheese() if hasattr(SB, "cheese") else K.empty("bait", FAR)
    # what falls on day seventy-five
    dg = K.scan("beamw", "rough_wood", 1.0, tint="#a87850", fallback="#5a3a22")
    r["beam"] = K.empty("beam", FAR)
    K.box("beamb", (3.5, 0.27, 0.25), (0, 0, 0), dg, 0.022, r["beam"])
    for x in (-1.2, 0.9):
        K.box("beamp", (0.10, 0.285, 0.265), (x, 0, 0), m["rust"], 0.01, r["beam"])
    rb = r["rubble"] = K.empty("rubble", FAR)
    s1, s2 = K.scan("rubm", "concrete_wall_007", 0.9, tint="#c8b8a0", fallback="#8a8478", rough=0.9), earth_mat()
    spots = []
    for _ in range(90):
        a, q = rng.uniform(0, 6.28), rng.uniform(0, 1) ** 0.6
        z = max(0.0, 1.45 * (1 - q)) * rng.uniform(0.5, 1.0)
        spots.append(((0.95 * q * math.cos(a), 0.55 * q * math.sin(a), z), rng.uniform(0.09, 0.27), rng.uniform(0.6, 0.95)))
    BD.rocks("rubA", spots[::2], s1, seed=5).parent = rb
    BD.rocks("rubB", spots[1::2], s2, seed=6).parent = rb
    for x, y, z, rr in ((-0.5, -0.45, 0.65, (0.5, 0.4, 0.3)), (0.4, -0.35, 0.9, (-0.6, 0.3, 1.2)), (0.1, -0.5, 0.35, (0.2, 1.2, 0.2))):
        K.box("rubp", (1.1, 0.16, 0.05), (x, y, z), m["wood"], 0.01, rb, rot=rr)
    r["debris"] = []
    for i in range(46):
        q = rng.uniform(0.03, 0.14) * (1 if i % 6 else 1.7)
        r["debris"].append((K.box("deb", (q, q * 0.8, q * 0.7), FAR, s1 if i % 3 else m["wood"], q * 0.2, seg=1), rng.uniform(-1.7, 1.7), rng.uniform(-2.8, 2.6), rng.uniform(0, 1.0), rng.uniform(0, 6)))
    r["chunks"] = bricks(m, None)
    r["dust"] = BD.puffs("dust", "#b8a488", 16)
    # drawings that live in a pocket
    r["paper"] = []
    for i, col in enumerate(("#c8402c", "#3d6fa5")):
        g = K.empty("pocket", FAR)
        g.rotation_mode = "QUATERNION"
        K.box("pp", (0.24, 0.003, 0.18), (0, 0, 0), m["paper"], 0.0, g)
        K.box("pph", (0.085, 0.003, 0.065), (0.01, -0.0025, -0.025), K.mat("pcr" + col[1:], col, 0.8), 0.0, g)
        BD.mesh("ppr", [(-0.048, -0.004, 0.006), (0.068, -0.004, 0.006), (0.01, -0.004, 0.055)], [(0, 1, 2)], K.mat("pcrf", "#8a4a2a", 0.8), smooth=False, parent=g)
        K.box("ppd", (0.022, 0.003, 0.035), (0.01, -0.0045, -0.040), K.mat("pcry", "#f0b020", 0.8), 0.0, g)
        K.ball("pps", (0.018, 0.003, 0.018), (-0.075, -0.003, 0.055), K.mat("pcry", "#f0b020", 0.8), g, seg=14)
        K.tube("ppt", [(0.08, -0.003, -0.055), (0.08, -0.003, -0.005)], 0.005, K.mat("pcrf", "#8a4a2a", 0.8), g, kind="POLY")
        K.ball("ppl", (0.026, 0.003, 0.026), (0.08, -0.003, 0.012), K.mat("beetl", "#4fae3a", 0.5), g, seg=14)
        r["paper"].append(g)
    r["cards"] = []
    for i in range(14):
        q = K.box("card", (0.062, 0.002, 0.090), FAR, m["paper"], 0.0)
        q.rotation_mode = "QUATERNION"
        K.ball("pip", (0.012, 0.001, 0.014), (0, -0.0015, 0), K.mat("pip" + "rb"[i % 2], ("#d8302a", "#1a1a20")[i % 2], 0.6), q, seg=10)
        r["cards"].append(q)
    # confetti on the mouse
    r["conf"] = []
    for i in range(44):
        c = ("#ff4a5a", "#ffc62e", "#3fb6ff", "#5ed65a", "#c06aff")[i % 5]
        r["conf"].append(K.box("conf", (0.0135, 0.0105, 0.0012), FAR, K.mat("conf" + c[1:], c, 0.5), 0.0, r["mouse"]["root"]))


def water(m, r):
    wm = SB.water_mat("floodm", "#2f9aa8", alpha=0.72, rough=0.05, bump=5.0)
    r["flood"] = K.sheet("flood", lambda u, v: (-2.12 + 4.24 * u, WA + 6.55 * v, 0), 8, 12, wm, sub=0)
    r["flood"].location = FAR
    r["floodm"] = wm
    jm = SB.water_mat("jetm", "#bfeaf0", alpha=0.55, rough=0.08, bump=9.0, emit=0.25)
    r["jet"] = K.tube("jet", [(0, 0, 0), (0, 0.5, 0.06), (0, 1.0, -0.06), (0, 1.6, -0.42), (0, 2.05, -0.95)], 0.055, jm, radii=[0.6, 1.0, 1.3, 1.7, 2.1])
    r["jet"].location = FAR
    dm = K.mat("dropm", "#d8f4f8", 0.05, coat=0.6, alpha=0.75)
    r["drops"] = [K.ball("drop", 0.012 + 0.016 * ((i * 0.618) % 1), FAR, dm, seg=10) for i in range(70)]


def under(m, r, pr, act):
    """Both bunkers."""
    rng = random.Random(77)
    for k in ("hideA", "showA", "hideB", "showB"):
        r[k] = []
    r["beet"], r["peach"] = canmesh(m, "beetcan", "#7a1f52", "beet"), canmesh(m, "peachcan", "#f2c04a", "peach")
    R.room(m, r)
    r["arch"] = bpy.data.objects["arch"]
    back = R.BACK

    def half(u, v):
        a, y = math.pi * 0.5 * u, back - 6.6 * v
        q = R.W + 0.022 * math.sin(2 * math.pi * y / 0.14)
        return (-q * math.cos(a), y, R.Z0 + q * math.sin(a))

    r["archL"] = K.sheet("archL", half, 20, 380, m["iron"], sub=0)
    r["hideA"].append(r["arch"])
    r["showA"].append(r["archL"])
    dress(m, r, pr, rng)
    loose(m, r, rng)
    water(m, r)
    half_room(m, r, rng)
    r["hideB"].append(r["archB"])
    r["showB"].append(r["archBL"])
    # the wall between them: whole, cracked, open
    r["walls"] = [K.box("wall0", (4.5, WA - WB, 3.37), (0, MID / 2, 1.665), m["conc"], 0.0),
                  wall_ring("wall1", m["conc"], (HOLE.x + 0.05, HOLE.z + 0.35, 0.10, 0.11, 0.30), WB, WA, seed=1),
                  wall_ring("wall2", m["conc"], (HOLE.x + 0.02, HOLE.z + 0.25, 0.30, 0.34, 0.24), WB, WA, seed=2),
                  wall_ring("wall3", m["conc"], (HOLE.x, HOLE.z, 0.74, 0.94, 0.09), WB, WA, seed=3)]  # fmt: skip
    r["cutWalls"] = [K.box("wallL", (2.26, WA - WB, 3.37), (-1.13, MID / 2, 1.665), m["conc"], 0.0)]
    r["walldust"] = BD.puffs("wdust", "#c8b8a0", 10)
    section(m, r)
    # bags and tunnel pieces that would stand in front when the room is cut open
    for o in bpy.data.objects:
        n = o.name.split(".")[0]
        if n == "back" and 0 < o.location.x < 1:
            r["hideA"].append(o)
        if n in ("tun", "tunf", "tunc", "glowout") or (n == "bag" and 1.2 < o.location.x < 3 and o.location.y > -5) or n == "wall0":
            r["hideA"].append(o)
    r["hideA"].remove(r["walls"][0])
    r["tunend"] = K.box("tunend", (1.6, 0.05, 2.5), (0.55, R.BACK + 0.40, 1.1), K.mat("mousehole", "#050403", 1.0), 0.0)
    r["backR"] = [o for o in bpy.data.objects if o.name.split(".")[0] == "back" and o.location.x > 1]
    r["hideA"] += r["niche"] + r["planks"]
    for o in bpy.data.objects:  # and what stands too near to the cut
        n = o.name.split(".")[0]
        if n in ("bar", "hoop") and o.parent and o.parent.name.startswith("barrel") or n == "box" and o.location.x > 1:
            r["hideA"].append(o)
    r["key"] = K.area("key", (-0.5, -1.7, 2.7), (0.1, 2.2, 0.9), 1.6, 105, "#ffe8d2")
    r["cold"] = K.area("cold", (-1.7, 0.2, 2.3), (0.5, 2.6, 0.9), 0.9, 40, "#8fb8ff")
    r["keyW"] = K.area("keyW", (0.6, 1.1, 2.75), (-0.2, -3.0, 0.9), 1.5, 0, "#ffe8d2")
    r["coldW"] = K.area("coldW", (1.75, -0.6, 2.2), (-0.8, -3.0, 0.9), 0.9, 0, "#8fb8ff")
    r["keyB"] = K.area("keyB", B((0.6, 1.1, 2.75)), B((-0.2, -3.0, 0.9)), 1.5, 0, "#ffe8d2")
    r["coldB"] = K.area("coldB", B((-1.75, -0.4, 2.2)), B((0.8, -3.0, 0.9)), 0.9, 0, "#7fb0ff")
    r["gold"] = K.area("gold", (0.55, back + 1.3, 1.6), (0.5, 0.5, 0.6), 0.9, 0, "#ffc27a", shape="SQUARE")
    r["front"] = K.area("front", (13, -4, 9), (0, -3.6, 2.2), 7.0, 0, "#cfe0ff", spread=120)
    r["frontlow"] = K.area("frontlow", (9.5, -3.6, 1.4), (0, -3.6, 1.2), 4.0, 0, "#ffd8b0", spread=110)
    r["party"] = [K.point("partyL", (-1.3, -0.4, 2.2), 0, "#ff4fa0", 0.15), K.point("partyR", (1.6, 0.4, 2.2), 0, "#3fd0ff", 0.15), K.point("partyBL", B((-1.3, -0.4, 2.2)), 0, "#3fd0ff", 0.15), K.point("partyBR", B((1.6, 0.4, 2.2)), 0, "#ffb03f", 0.15)]
    r["breach"] = K.area("breach", (HOLE.x, WB - 1.0, 1.7), (HOLE.x, 0.8, 0.7), 0.8, 0, "#ffe0a8")
    _ = act
