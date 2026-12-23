"""A round museum hall at night: tall arched windows, warm lamps, a black pool under the sculpture that mirrors it."""

from __future__ import annotations

import math
import random

import bpy

from film3d.lib import kit as K
from film3d.perlas import sea as N

V = K.V
WALL = 6.4
SIDES = 14
CEIL = 3.72


def arch(name, w, h, y, m, parent, rim=0.0, rm=None):
    """An arched opening, flat, facing -y; with a frame round it if rim > 0."""
    pts = [(-w / 2, 0), (w / 2, 0)] + [
        (w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)) for a in [math.pi * i / 24 for i in range(25)]
    ]
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, 0, z) for x, z in pts], [], [tuple(range(len(pts)))])
    me.materials.append(m)
    o = K.link(bpy.data.objects.new(name, me), parent)
    o.location = (0, y, 0.55)
    if rim:
        K.tube(name + "r", [(x, y - 0.03, z + 0.55) for x, z in pts], rim, rm, parent, cyclic=True, res=3, kind="POLY")
    return o


def night():
    """The sky behind the windows: deep blue, paler towards the horizon, with a few stars."""
    m = K.glow("night", "#1c3f9c", 1.0)
    nt = m.node_tree
    e = next(n for n in nt.nodes if n.type == "EMISSION")
    tc, sp, cr = (
        nt.nodes.new("ShaderNodeTexCoord"),
        nt.nodes.new("ShaderNodeSeparateXYZ"),
        nt.nodes.new("ShaderNodeValToRGB"),
    )
    cr.color_ramp.elements[0].color, cr.color_ramp.elements[1].color = (*K.lin("#5f86d8"), 1), (*K.lin("#0c1c5c"), 1)
    nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], cr.inputs[0])
    nt.links.new(cr.outputs[0], e.inputs["Color"])
    return m


def build():
    r = {}
    rng = random.Random(6)
    brass = K.mat("brass", "#d6a04a", 0.24, metal=1.0)
    wall = K.scan("wall", "painted_plaster_wall", 2.2, tint="#4a5a86", fallback="#26304f", rough=0.85)
    stone = K.mat("stone", "#cfc6bc", 0.5, coat=0.15, bump=(14, 0.10))
    dark = K.mat("dark", "#10131f", 0.7)
    floor = K.scan("floor", "marble_01", 2.4, tint="#5a6078", fallback="#23273a", rough=0.18, coat=0.4)
    K.lathe("floor", [(1.99, 0), (4.0, 0), (9.0, 0)], (0, 0, 0), floor, seg=96).modifiers.clear()
    sky = night()
    step = 2 * math.pi / SIDES
    w = 2 * WALL * math.tan(step / 2)
    for i in range(SIDES):
        a = i * step + 0.12
        e = K.empty("side", (WALL * math.cos(a), WALL * math.sin(a), 0))
        e.rotation_euler = (0, 0, a - math.pi / 2)  # the room is towards -y
        K.box("wall", (w + 0.1, 0.1, 6.2), (0, 0.06, 3.1), wall, 0.0, e)
        K.box("skirt", (w + 0.02, 0.10, 0.22), (0, -0.04, 0.11), stone, 0.02, e)
        K.box("cornice", (w + 0.06, 0.22, 0.16), (0, -0.08, 4.55), stone, 0.04, e)
        arch("win", 1.42, 3.3, -0.01, sky, e, 0.055, stone)
        for x in (-0.24, 0.24):
            K.box("bar", (0.030, 0.04, 3.2), (x, -0.04, 2.15), stone, 0.006, e)
        for z in (1.35, 2.15, 2.95):
            K.box("bar", (1.42, 0.04, 0.030), (0, -0.04, z), stone, 0.006, e)
        for _ in range(7):
            K.ball(
                "st",
                rng.uniform(0.006, 0.013),
                (rng.uniform(-0.6, 0.6), -0.02, rng.uniform(1.9, 3.5)),
                K.glow("star", "#dfe9ff", 6),
                e,
                seg=8,
            )
        p = K.empty("pier", (w / 2, -0.12, 0), e)
        K.lathe(
            "col",
            [(0.20, 0), (0.20, 0.16), (0.145, 0.22), (0.135, 2.4), (0.125, 4.15), (0.18, 4.28), (0.22, 4.48)],
            (0, 0, 0),
            stone,
            p,
            seg=32,
        )
        K.lathe(
            "lamp",
            [(0, 0), (0.05, 0.02), (0.075, 0.12), (0.06, 0.24), (0, 0.27)],
            (0, -0.19, 1.95),
            K.glow("lampg", "#ffb25e", 9),
            p,
            seg=20,
        )
        K.lathe("lampb", [(0, -0.05), (0.03, -0.03), (0.055, 0.02), (0.05, 0.03)], (0, -0.19, 1.95), brass, p, seg=20)
        if i % 2 == 0:
            K.point("L_lamp", e.matrix_basis @ V((w / 2, -0.55, 2.25)), 17, "#ffa24d", 0.12)
        if i % 2:  # velvet benches under every other window
            v = K.mat("velvet", "#8a1f34", 0.8, sheen=0.7)
            K.box("seat", (1.25, 0.42, 0.13), (0, -0.62, 0.42), v, 0.05, e, seg=5)
            for x in (-0.5, 0.5):
                K.box("leg", (0.05, 0.34, 0.36), (x, -0.62, 0.18), brass, 0.01, e)
    # the pool: black still water with a brass edge
    w1 = K.mat("water", "#02040a", 0.035, coat=1.0, bump=(7, 0.035))
    K.lathe("pool", [(0, 0.05), (1.0, 0.05), (1.88, 0.05)], (0, 0, 0), w1, seg=96).modifiers.clear()
    K.lathe(
        "kerb",
        [(1.87, 0.0), (1.87, 0.13), (1.89, 0.15), (1.99, 0.15), (2.01, 0.13), (2.01, 0)],
        (0, 0, 0),
        stone,
        seg=128,
    )
    K.lathe("trim", [(1.90, 0.150), (1.905, 0.158), (1.975, 0.158), (1.98, 0.150)], (0, 0, 0), brass, seg=128)
    # the ceiling the threads come from: a dark disc in a brass ring, with little lamps round it
    K.lathe("disc", [(0, CEIL), (1.86, CEIL), (1.86, CEIL + 4)], (0, 0, 0), dark, seg=96).modifiers.clear()
    K.lathe(
        "ringc",
        [(1.84, CEIL - 0.03), (1.95, CEIL - 0.05), (1.98, CEIL), (1.95, CEIL + 0.14), (1.86, CEIL + 0.14)],
        (0, 0, 0),
        brass,
        seg=128,
    )
    K.lathe("roof", [(1.9, CEIL + 0.10), (3.4, CEIL + 0.75), (7.2, CEIL + 1.05)], (0, 0, 0), wall, seg=96)
    for i in range(30):
        a = 2 * math.pi * i / 30
        K.ball(
            "bulb", 0.022, (2.03 * math.cos(a), 2.03 * math.sin(a), CEIL - 0.02), K.glow("bulbg", "#ffc884", 14), seg=12
        )
    # the golden ball and its thread
    g = K.mat("goldball", "#ffb52a", 0.10, metal=1.0, coat=0.6)
    b = g.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*K.lin("#ff9a1f"), 1), 0.55
    r["ball"] = K.ball("gold", 0.062, (0, 0, 3), g, seg=56)
    K.lathe("eye", [(0, 1.16), (0.10, 1.13), (0.22, 1.02), (0.24, 0.94)], (0, 0, 0), brass, r["ball"], seg=20)
    K.tube("gthread", [(0, 0, 1.1), (0, 0, 60)], 0.028, brass, r["ball"], res=2, kind="POLY")
    r["ballL"] = K.point("L_ball", (0, 0, 3), 3.2, "#ffc060", 0.05)
    r["ballL"].visible_glossy = False
    wd = bpy.data.worlds.new("w")
    bpy.context.scene.world = wd
    wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (*K.lin("#30406e"), 1)
    wd.node_tree.nodes["Background"].inputs[1].default_value = 0.12
    r["key"] = K.area("L_key", (-1.6, -3.4, 3.5), (0, 0, 1.4), 1.2, 34, "#cfe0ff")
    r["rim"] = K.area("L_rim", (1.8, 3.6, 3.3), (0, 0, 1.4), 1.4, 60, "#ffb070")
    r["seaL"] = K.area("L_sea", (0, 0, 1.02), (0, 0, 9), 2.8, 26, "#ff9a40")
    down = K.area("L_sea2", (0, 0, 1.0), (0, 0, -9), 2.6, 10, "#5a8cff")
    for o in (r["key"], r["rim"], r["seaL"], down):
        o.visible_glossy = False
    _ = N
    return r
