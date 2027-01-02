"""The set of "What if you were stuck in a vending machine?". 1 unit = 10 cm. Inside of the machine: glass at y = GLASS, shelves
from y 0 (front edge) to 4.5; five rows (A on top), six lanes (1..6). The claw machine of the end is at CL."""

from __future__ import annotations

import math
import random
from pathlib import Path

import bpy

from film3d.lib import kit as K

H = Path(__file__).resolve().parent
V = K.V
GLASS = -1.55
ROWS = [13.8, 11.1, 8.4, 5.7, 3.0]  # top of each shelf, A..E
LANES = [-3.75 + 1.5 * i for i in range(6)]
NK, Y0, PITCH = 4, 0.77, 1.0  # products in a lane, where the first one stands, and the gap
CL = V((60, 0, 0))
HALF = 4.65
KIND = (  # what each lane sells
    ("crunkle", "puffalo", "spicyo", "limey", "crunkle", "puffalo"),
    ("limey", "spicyo", "crunkle", "puffalo", "spicyo", "crunkle"),
    ("bubbloo", "chompo", "kookoo", "bubbloo", "chompo", "kookoo"),
    ("puffalo", "crunkle", "limey", "spicyo", "puffalo", "limey"),
    ("fizz0", "fizz1", "fizz2", "fizz0", "fizz1", "fizz2"),
)
SIZE = {"bubbloo": (0.98, 1.30, 0.42), "chompo": (0.92, 1.52, 0.24), "kookoo": (1.02, 1.36, 0.38)}


def paper(name, rough=0.32, coat=0.5):
    m = K.mat("p_" + name, "#ffffff", rough, coat=coat)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    i, uv = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeUVMap")
    i.image = bpy.data.images.load(str(H / "tex" / f"{name}.jpg"))
    nt.links.new(uv.outputs[0], i.inputs[0])
    nt.links.new(i.outputs[0], b.inputs["Base Color"])
    return m


def bagmesh(name, mat, w=1.26, h=1.76, d=0.34, seed=0):
    """A puffed bag standing on z = 0, its face to -y."""
    r = random.Random(seed)
    wr = [(r.uniform(0, 6.28), r.uniform(5, 11), r.choice((-1, 1))) for _ in range(5)]
    nu, nv = 26, 34
    vs, uv, fs = [], [], []
    for s in (-1, 1):
        o = len(vs)
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = 2 * i / nu - 1, 2 * j / nv - 1
                e = max(0, 1 - abs(u) ** 3.0) ** 0.55 * max(0, 1 - abs(v / 0.90) ** 3.2) ** 0.60 if abs(v) < 0.90 else 0.0
                cr = sum(math.sin(p + q * u * g + 3 * v * v) for p, q, g in wr) * 0.011 * (abs(v) ** 2) * (e > 0) * 2.2
                sq = 1 - 0.07 * e - 0.02 * abs(v) ** 6
                z = (v + 1) / 2 * h
                if j in (0, nv):
                    z += 0.016 * (1 if i % 2 else -1)
                vs.append((s * -1 * u * w / 2 * sq if s > 0 else u * w / 2 * sq, s * (d * e + 0.006 + cr * e), z))
                uv.append(((i / nu), j / nv))
        for j in range(nv):
            for i in range(nu):
                a = o + j * (nu + 1) + i
                fs.append((a, a + 1, a + nu + 2, a + nu + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    K.smooth(me)
    la = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        la.data[lp.index].uv = uv[lp.vertex_index]
    me.materials.append(mat)
    return me


def boxmesh(name, mat, w, h, d):
    ob = K.box(name + "_t", (w, d, h), (0, 0, 0), mat, 0.05)
    me = ob.data
    bpy.data.objects.remove(ob)
    la = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            s = -1 if p.normal.y > 0.3 else 1
            la.data[li].uv = ((s * c.x / w + 0.5) if abs(p.normal.y) > 0.3 else 0.03, c.z / h + 0.5)
    for v in me.vertices:
        v.co.z += h / 2
    return me


def bottle(i, parent=None):
    """A little drink."""
    col = ("#ff7a1a", "#37c8ff", "#9be12d")[i]
    liq = K.mat(f"liq{i}", col, 0.08, coat=1.0)
    cap, lab = K.mat("capw", "#ffffff", 0.4), K.mat(f"lab{i}", ("#7a1fd0", "#ffffff", "#ff3f7f")[i], 0.4)
    e = K.empty(f"fizz{i}", (0, 0, 0), parent)
    K.lathe("fz", [(0, 0.0), (0.34, 0.0), (0.38, 0.05), (0.37, 0.35), (0.33, 0.55), (0.37, 0.78), (0.37, 1.10), (0.24, 1.36), (0.13, 1.50), (0.13, 1.60), (0, 1.60)], (0, 0, 0), liq, e, seg=32)
    K.lathe("fzl", [(0.372, 0.74), (0.386, 0.75), (0.386, 1.10), (0.372, 1.11)], (0, 0, 0), lab, e, seg=32)
    K.lathe("fzc", [(0, 1.74), (0.15, 1.74), (0.17, 1.71), (0.17, 1.56), (0, 1.56)], (0, 0, 0), cap, e, seg=24)
    return e


def text(name, s, loc, size, mat, rot=(math.pi / 2, 0, 0), ext=0.012, parent=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, ext, "CENTER", "CENTER"
    cu.font = bpy.data.fonts.load(str(H.parents[1] / "cartoon2d/lib/fonts/LuckiestGuy.ttf"), check_existing=True)
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    o.location, o.rotation_euler = loc, rot
    return K.link(o, parent)


def plush(kind, m):
    """One mesh of a soft toy about 1.1 tall, sitting."""
    B, C = "ball", "caps"
    if kind == "bear":
        p = [(B, (0, 0, 0.34), (0.34, 0.30, 0.36)), (B, (0, -0.05, 0.84), (0.31, 0.29, 0.28)), (B, (0, -0.30, 0.78), (0.13, 0.10, 0.10))]
        p += [(B, (k * 0.24, 0, 1.08), (0.11, 0.07, 0.11)) for k in (-1, 1)] + [(C, (k * 0.26, -0.08, 0.50), (k * 0.44, -0.24, 0.30), 0.11, 0.11) for k in (-1, 1)] + [(C, (k * 0.16, -0.12, 0.13), (k * 0.26, -0.46, 0.13), 0.14, 0.15) for k in (-1, 1)]
    elif kind == "duck":
        p = [(B, (0, 0.05, 0.34), (0.40, 0.44, 0.33)), (B, (0, -0.12, 0.84), (0.30, 0.29, 0.28)), (C, (0, 0.40, 0.42), (0, 0.58, 0.62), 0.12, 0.05)] + [(B, (k * 0.38, 0.05, 0.40), (0.10, 0.26, 0.17)) for k in (-1, 1)]
    elif kind == "bunny":
        p = [(B, (0, 0, 0.32), (0.32, 0.29, 0.34)), (B, (0, -0.05, 0.80), (0.29, 0.27, 0.27))] + [(C, (k * 0.13, 0, 1.0), (k * 0.20, 0.03, 1.48), 0.09, 0.08) for k in (-1, 1)] + [(C, (k * 0.16, -0.12, 0.12), (k * 0.22, -0.44, 0.12), 0.13, 0.13) for k in (-1, 1)]
    else:  # octopus
        p = [(B, (0, 0, 0.62), (0.44, 0.42, 0.42))] + [(C, (0.28 * math.cos(a), 0.28 * math.sin(a), 0.32), (0.52 * math.cos(a), 0.52 * math.sin(a), 0.10), 0.13, 0.10) for a in [i * math.pi / 4 for i in range(8)]]
    return K.clay("pl_" + kind, p, m, voxel=0.028, smooth_it=3)


def claw(r):
    e = r["claw"] = K.empty("claw", (0, 0, 0))
    st, rd = K.mat("chrome", "#e8ecf4", 0.14, metal=1.0), K.mat("clred", "#ff2f5e", 0.25, coat=1.0)
    K.tube("clc", [(0, 0, 0.75), (0, 0, 12)], 0.05, st, e, kind="POLY")
    K.lathe("clb", [(0, 0.80), (0.16, 0.80), (0.20, 0.72), (0.44, 0.58), (0.50, 0.40), (0.48, 0.12), (0.30, 0.02), (0, 0.0)], (0, 0, 0), rd, e, seg=40)
    K.lathe("clb2", [(0.50, 0.30), (0.525, 0.31), (0.525, 0.38), (0.50, 0.39)], (0, 0, 0), st, e, seg=40)
    r["prongs"] = []
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        h = K.empty("prh", (0, 0, 0), e)
        h.rotation_euler = (0, 0, a)
        q = K.empty("pr", (0.36, 0, 0.14), h)
        K.tube("prt", [(0, 0, 0), (0.42, 0, -0.18), (0.66, 0, -0.70), (0.52, 0, -1.20), (0.20, 0, -1.46)], 0.065, st, q, radii=[1.2, 1.1, 1.0, 0.95, 0.8])
        K.ball("prj", 0.11, (0, 0, 0), st, q, seg=20)
        r["prongs"].append(q)


def build():
    r = {"items": {}, "coil": {}}
    M = K.mat
    white, edge, inner = M("vm_white", "#e9edf4", 0.35, coat=0.3), M("vm_edge", "#c8d0dc", 0.3, metal=0.9), M("vm_in", "#2b6fd6", 0.5, coat=0.2)
    dark, steel = M("vm_dark", "#20232c", 0.45, coat=0.3), M("vm_coil", "#dfe4ea", 0.18, metal=1.0)
    led = K.glow("vm_led", "#f2f7ff", 5.0)
    led.cycles.emission_sampling = "NONE"
    # --- the cabinet
    K.box("back", (9.6, 0.2, 18), (0, 4.75, 8), inner, 0.0)
    for k in (-1, 1):
        K.box("side", (0.2, 6.6, 18), (k * (HALF + 0.1), 1.6, 8), M("vm_side", "#3f86ee", 0.45, coat=0.2), 0.0)
        K.box("ledv", (0.09, 0.09, 15.4), (k * (HALF - 0.10), GLASS + 0.30, 9.6), led, 0.02)
        K.box("frame", (0.9, 0.5, 19), (k * (HALF + 0.45), GLASS - 0.15, 8), M("vm_red", "#e5243f", 0.25, coat=0.9), 0.10)
    K.box("roof", (9.6, 6.6, 0.2), (0, 1.6, 17.0), white, 0.0)
    tag, num = M("vm_tag", "#fff3c4", 0.5), M("vm_num", "#1b1b22", 0.5)
    r["tag"] = K.mat("vm_hot", "#ffd21f", 0.4, emit=1.5)
    for i, z in enumerate(ROWS):
        K.box(f"shelf{i}", (9.28, 4.6, 0.10), (0, 2.35, z - 0.05), white, 0.02)
        K.box(f"lip{i}", (9.28, 0.07, 0.42), (0, 0.02, z - 0.16), edge, 0.02)
        K.box(f"ledh{i}", (9.0, 0.08, 0.05), (0, 0.16, z - 0.13), led, 0.01)
        for j, x in enumerate(LANES):
            K.box(f"tag{i}{j}", (0.54, 0.03, 0.32), (x, -0.032, z - 0.16), r["tag"] if (i, j) == (1, 3) else tag, 0.01)
            text(f"num{i}{j}", "ABCDE"[i] + str(j + 1), (x, -0.052, z - 0.165), 0.27, num)
            if j:
                K.box("div", (0.035, 4.3, 0.34), (x - 0.75, 2.3, z + 0.17), edge, 0.01)
            pts = [(0.60 * math.sin(2 * math.pi * q / 10), -0.02 + PITCH * q / 10, 0.60 * math.cos(2 * math.pi * q / 10)) for q in range(0, 45)]
            c = K.tube(f"coil{i}{j}", pts, 0.032, steel, res=3)
            c.location = (x, 0.35, z + 0.66)
            r["coil"][i, j] = c
    # --- the products
    me = {}
    for n in ("crunkle", "puffalo", "spicyo", "limey"):
        me[n] = [bagmesh(f"{n}{q}", paper(n) if not q else bpy.data.materials["p_" + n], seed=q * 7 + len(n)) for q in range(2)]
    for n, (w, h, d) in SIZE.items():
        me[n] = [boxmesh(n, paper(n, 0.35, 0.3), w, h, d)]
    fz = [bottle(i) for i in range(3)]
    for f in fz:
        f.location = (0, 30, 0)
    rng = random.Random(8)

    def item(kind, name):
        if kind.startswith("fizz"):
            e = K.empty(name)
            for c in fz[int(kind[-1])].children:
                o = c.copy()
                K.link(o, e)
            return e
        return K.link(bpy.data.objects.new(name, me[kind][rng.randrange(len(me[kind]))]))

    r["new"] = item
    for i in range(5):
        for j in range(6):
            for k in range(NK):
                o = item(KIND[i][j], f"it{i}{j}{k}")
                r["items"][i, j, k] = (o, V((LANES[j] + rng.uniform(-0.03, 0.03), Y0 + PITCH * k, ROWS[i] + 0.06)), rng.uniform(-0.10, 0.10), rng.uniform(-3, 3))
    # --- the tray at the bottom
    K.box("trf", (9.3, 3.0, 0.2), (0, 0.0, -0.1), dark, 0.02)
    K.box("trb", (9.3, 0.15, 3.0), (0, 1.45, 1.45), M("vm_trb", "#3a4152", 0.5, coat=0.2), 0.02)
    K.box("trt", (9.3, 0.35, 0.8), (0, GLASS - 0.1, 2.65), M("vm_red", "#e5243f", 0.25), 0.06)
    for k in (-1, 1):
        K.box("trs", (2.0, 0.35, 2.5), (k * 3.9, GLASS - 0.1, 1.1), M("vm_red", "#e5243f", 0.25), 0.06)
    K.box("trl", (6.0, 0.35, 0.22), (0, GLASS - 0.1, 0.02), dark, 0.05)
    K.box("under", (11, 0.4, 8), (0, GLASS - 0.15, -4.1), M("vm_red", "#e5243f", 0.25), 0.08)
    fl = r["flap"] = K.empty("flap", (0, GLASS - 0.08, 2.24))
    K.box("flm", (5.7, 0.09, 2.08), (0, 0, -1.05), M("vm_flap", "#59637a", 0.3, metal=0.6), 0.04, fl)
    text("push", "PUSH", (0, 0.055, -1.05), 0.78, M("vm_push", "#ffe14a", 0.5, emit=0.8), (math.pi / 2, 0, math.pi), 0.01, fl)
    text("push2", "PUSH", (0, -0.055, -1.05), 0.78, M("vm_push", "#ffe14a"), (math.pi / 2, 0, 0), 0.01, fl)
    r["pile"] = []
    for q in range(15):
        o = item(("crunkle", "puffalo", "spicyo", "limey", "bubbloo", "kookoo", "chompo")[q % 7], f"pile{q}")
        o.rotation_euler = (math.radians(rng.uniform(66, 100)), rng.uniform(-0.25, 0.25), math.pi / 2 * (1 if q % 2 else -1) + rng.uniform(-0.5, 0.5))
        o.location = (-3.2 + 0.46 * q + (-0.8 if q % 2 else 0.8), rng.uniform(0.35, 1.0), 0.30 + 0.34 * (q % 3))
        r["pile"].append(o)
    # --- the room outside: a break room, always out of focus
    K.box("rw", (90, 0.5, 60), (0, -46, 20), M("rm_w", "#f0b27a", 0.9), 0.0)
    K.box("rfl", (90, 60, 0.5), (0, -24, -6), M("rm_f", "#7b5a48", 0.5), 0.0)
    for x, z, w, h, c, e in ((-15, 20, 13, 17, "#cfe9ff", 5.0), (4, 31, 9, 2.0, "#fff2d0", 9.0), (20, 31, 9, 2.0, "#fff2d0", 9.0), (17, 12, 9, 26, "#2f8f83", 0.0), (28, 14, 7, 12, "#f26d5b", 0.0), (-31, 10, 10, 20, "#f2c14e", 0.0)):
        K.box("rp", (w, 0.6, h), (x, -45.4, z), K.glow(f"rp{x}", c, e) if e else M(f"rp{x}", c, 0.7), 0.0)
    # --- the claw machine
    o = CL
    K.box("cb", (11, 0.3, 26), o + V((0, 5.6, 11)), M("cl_back", "#5b1fb8", 0.5), 0.0)
    for k in (-1, 1):
        K.box("cs", (0.3, 11, 26), o + V((k * 5.6, 0, 11)), M("cl_side", "#8a2be0", 0.45), 0.0)
        K.tube("cn", [o + V((k * 5.1, 5.2, -1)), o + V((k * 5.1, 5.2, 11))], 0.10, r_glow("neonP", "#ff3fb4", 9), kind="POLY")
        K.tube("cn2", [o + V((k * 3.4, 5.35, 2)), o + V((k * 3.4, 5.35, 8.5)), o + V((0, 5.35, 10.2 + k * 0.001))], 0.07, r_glow("neonC", "#35e0ff", 8), kind="POLY")
    for q in range(9):
        star_(o + V((-3.8 + 0.95 * q, 5.38, 3.1 + 2.6 * ((q * 0.618) % 1) + 1.2)), 0.30, r_glow("neonY", "#ffe14a", 4))
    K.box("cf", (11, 11, 0.3), o + V((0, 0, -0.9)), M("cl_f", "#3a1470", 0.6), 0.0)
    cols = {"bear": ("#c98548", "#ff9ec4", "#8ad0ff"), "duck": ("#ffd632", "#9be36b"), "bunny": ("#f6f0ea", "#c9a4ff"), "octo": ("#ff6a5e", "#4fd6c4")}
    bases = []
    bk, og = M("pl_eye", "#121216", 0.12, coat=1.0), M("pl_beak", "#ff8a1f", 0.7, sheen=0.4)
    for kd, cs in cols.items():
        for c in cs:
            m = M("pl_" + kd + c, c, 0.95, sheen=0.9, bump=(70, 0.9))
            bases.append((kd, plush(kd, m)))
    for kd, b in bases:
        ey = {"bear": (0.115, -0.315, 0.90), "duck": (0.12, -0.375, 0.92), "bunny": (0.11, -0.295, 0.86), "octo": (0.16, -0.385, 0.70)}[kd]
        for k in (-1, 1):
            K.ball("ple", 0.042, (k * ey[0], ey[1], ey[2]), bk, b, seg=16)
        if kd == "duck":
            K.ball("plb", (0.13, 0.13, 0.045), (0, -0.44, 0.80), og, b, seg=20)
        elif kd != "octo":
            K.ball("pln", (0.045, 0.03, 0.032), (0, -0.405 if kd == "bear" else -0.33, 0.82 if kd == "bear" else 0.79), bk, b, seg=14)
        b.location = (0, 40, 0)
    for q in range(95):
        kd, b = bases[q % len(bases)]
        a, R = q * 2.399963, 5.2 * math.sqrt((q + 0.5) / 95)
        x, y = R * math.cos(a), R * math.sin(a)
        if y < -2.6 and abs(x) < 2.2:  # where the camera is
            continue
        c = b.copy()
        K.link(c)
        for ch in b.children:
            K.link(ch.copy(), c)
        c.location = o + V((x, y, -0.55 + 0.50 * ((q * 0.37) % 1) + (0.9 * min(1, (max(0, R - 1.3) / 3.0)) ** 1.3 if y > -0.5 else -0.80 * min(1, (-0.5 - y) / 0.5))))
        c.rotation_euler = (rng.uniform(-0.45, 0.35), rng.uniform(-0.4, 0.4), rng.uniform(-0.9, 0.9))
    claw(r)
    lights(r)
    return r


def r_glow(n, c, s):
    m = K.glow(n, c, s)
    m.cycles.emission_sampling = "NONE"
    return m


def star_(at, s, m):
    pts = [(s * (1 if i % 2 else 0.45) * math.cos(math.pi * i / 5 + 0.314), 0, s * (1 if i % 2 else 0.45) * math.sin(math.pi * i / 5 + 0.314)) for i in range(10)]
    K.tube("star", pts, 0.035, m, cyclic=True, kind="POLY").location = at


def lights(r):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.62, 0.80, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    L = r["L"] = {}
    for k in (-1, 1):  # the two strips of light beside the glass
        L[f"strip{k}"] = K.area(f"strip{k}", (k * 4.3, -1.25, 9.5), (k * 1.2, 2.2, 9.0), 1.0, 260, "#eef4ff", "RECTANGLE")
        L[f"strip{k}"].data.size_y = 14
        L[f"strip{k}"].visible_glossy = False
    L["front"] = K.area("frontL", (0, -11, 14), (0, 1, 9), 8, 900, "#fff0dc", "SQUARE")
    L["front"].visible_glossy = False
    L["tray"] = K.area("trayL", (0.6, -0.1, 2.85), (0, -0.2, 0), 2.4, 60, "#dfeaff")
    L["day"] = K.area("dayL", (0, -4.5, 3.4), (0, 0, 0.8), 3.0, 0, "#ffe2b0")
    L["claw"] = K.area("clL", CL + V((0, -1, 9.5)), CL, 6, 620, "#ffd9f2", "SQUARE")
    L["clk"] = K.area("clK", CL + V((-4.5, -5, 4)), CL + V((0, 0, 0.8)), 3, 200, "#ffb0e0")
    L["clc"] = K.area("clC", CL + V((4.5, -1, 3)), CL + V((0, 0, 0.8)), 2, 160, "#7fe6ff")
    r["key"] = K.area("keyL", (0, -5, 4), (0, 0, 1), 2.2, 120, "#fff2e0")
    r["key"].visible_glossy = False
    r["key"].rotation_mode = "QUATERNION"
    for o in L.values():
        o["e0"] = o.data.energy


def worker(p, root):
    """The man who looks after the machines: cap, glasses, big nose, moustache, braces."""
    from film3d.lib import stick as T

    p.root = root
    head, body = p.o["head"], p.o["body"]
    hat, gold, red, wire = K.mat("tec_hat", "#ffb01f", 0.75, sheen=0.5), K.mat("tec_gold", "#f4f4f4", 0.5), K.mat("tec_br", "#1e6fd0", 0.7), K.mat("tec_wire", "#2a2a30", 0.3, coat=0.5)
    h = K.empty("tec_cap", (0, 0.012, 0.085), head)
    h.rotation_euler = (-0.12, 0, 0)
    K.lathe("tec_dome", [(0.0005, 0.135), (0.06, 0.130), (0.115, 0.108), (0.155, 0.065), (0.172, 0.01), (0.168, 0.0), (0.0005, 0.0)], (0, 0, 0), hat, h, seg=48)
    K.sheet("tec_peak", lambda u, v: ((0.165 + 0.0 * v) * math.cos(math.pi * (1.13 + 0.74 * u)), (0.165 + 0.135 * v * math.sin(math.pi * u) ** 0.6) * math.sin(math.pi * (1.13 + 0.74 * u)), 0.010 - 0.030 * v), 24, 6, hat, h, thick=0.010)
    K.ball("tec_btn", 0.014, (0, 0, 0.137), K.mat("tec_br", "#1e6fd0"), h, 16)
    K.ball("tec_badge", (0.045, 0.012, 0.034), (0, -0.155, 0.062), gold, h, 24)
    for k in (1, -1):
        K.tube("tec_gl" + "LR"[k < 0], [(k * 0.064 + 0.062 * math.cos(a), -0.192 + 0.012 * abs(math.cos(a)), 0.030 + 0.064 * math.sin(a)) for a in [i * math.pi / 8 for i in range(16)]], 0.0065, wire, head, cyclic=True)
        T.patch("tec_mo" + "LR"[k < 0], [(k * x, z) for x, z in ((0.0, -0.026), (0.035, -0.014), (0.075, -0.024), (0.105, -0.050), (0.085, -0.058), (0.045, -0.055), (0.0, -0.048))][::k], K.mat("tec_mo", "#8a4a1e", 0.6), lift=0.024, parent=head)
    K.tube("tec_bridge", [(0.008, -0.20, 0.036), (0, -0.203, 0.041), (-0.008, -0.20, 0.036)], 0.006, wire, head)
    K.ball("tec_nose", (0.036, 0.034, 0.030), (0, -0.200, -0.008), K.mat("tec_nosem", "#f3a58a", 0.45, sss=0.2), head, 28)
    for k in (1, -1):
        K.tube("tec_brace", [(k * 0.050, -0.094, 0.0), (k * 0.052, -0.092, 0.12), (k * 0.046, -0.078, 0.235), (k * 0.040, 0.0, 0.292)], 0.0125, red, body)
