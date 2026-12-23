"""The set of "100 días en un búnker": one room under the ground that changes with the days (marks on the wall, tins,
drawings, a plant in a helmet) and the trench outside its door, first at war and then in flower. The room is at the
origin; the trench is 60 m away (E). The soldiers belong to no real army."""

from __future__ import annotations

import math
import random

import bpy

from film3d.lib import kit as K
from film3d.lib import people as P

V = K.V
E = V((60, 0, 0))
FAR = V((0, 0, -40))
W, Z0, BACK = 2.1, 1.0, 3.2  # radius of the iron arch, height where it starts, y of the back wall
HINGE = V((1.06, 3.10, 0))
CRATE = V((-0.52, 2.72, 0))
POT = CRATE + V((0, 0, 0.46))
TABLE = V((1.42, 1.5, 0))
BULB = V((0.12, 1.75, 2.98))

OLIVE = dict(top="#66793f", trousers="#565b3a", shoes="#4a2f20", sole="#241a15", hand=1.35)
YOU = {**P.DAD, **OLIVE, "name": "you", "hair": "#8a4320", "skin": "#eeb18d", "iris": "#2f6a4a", "helmet": "#5f7040", "scarf": "#d23a2a", "beard": True, "stache": False}
SARGE = {**P.DAD, **OLIVE, "name": "sarge", "top": "#7a7440", "hair": "#3a2114", "skin": "#c98662", "helmet": "#5f7040", "scarf": None, "beard": False, "stache": True, "belly": (0.235, 0.18)}  # fmt: skip
BLUE = {**P.DAD, **OLIVE, "name": "blue", "top": "#3f74b8", "trousers": "#35507e", "hair": "#e0b45a", "skin": "#f0bf9d", "iris": "#2a5f9a", "helmet": "#3a68a6", "scarf": "#f2d264", "beard": False, "stache": False}  # fmt: skip


class Soldier(P.Person):
    """A person with a steel helmet, a belt and, for the one who is "you", a scarf and a beard that grows."""

    def _hair_dad(self, R):
        c, n = self.c, self.c["name"]
        parts = [("ball", (0, 0.12 * R, 0.22 * R), (1.0 * R, 0.97 * R, 0.86 * R))]
        for k in (-1, 1):
            parts += [("caps", (k * 0.95 * R, -0.04 * R, 0.4 * R), (k * 0.96 * R, -0.1 * R, -0.16 * R), 0.11 * R, 0.05 * R)]
        for i in range(5):  # a fringe under the rim
            x = -0.45 + 0.2 * i
            parts += [("caps", (x * R, -0.78 * R, 0.78 * R), ((x + 0.12) * R, -0.93 * R, (0.56 - 0.05 * (i % 2)) * R), 0.11 * R, 0.03 * R)]
        self._hairmesh(parts, R, lambda v: v.y < -0.45 * R and v.z < 0.36 * R or v.z < -0.15 * R - 0.35 * max(0, v.y))
        hm = P.hair_mat(n + "_hair", c["hair"])
        if c["stache"]:
            self._stache(n, hm, R)
        self.helmet = helmet(n + "_helmet", c["helmet"], R, self.hroot)
        self.helmet.location = (0, 0.03 * R, 0.50 * R)
        self.helmet.rotation_euler = (math.radians(-7), 0, 0)
        self.beards = []
        if c["beard"]:  # three lengths
            for q, (r, dz) in enumerate(((0.09, 0.0), (0.15, 0.16), (0.21, 0.46))):
                bp = []
                for i in range(15):
                    a = math.radians(-98 + 14 * i)
                    e = abs(math.sin(a)) ** 2.5
                    p = V((0.86 * R * math.sin(a), (-0.13 - 0.66 * math.cos(a)) * R, (-0.90 + 0.72 * e) * R))
                    bp += [("caps", p, p + V((0, -0.05 * R, -(0.02 + dz * (1 - e) * (0.8 + 0.3 * (i % 2))) * R)), r * R, 0.6 * r * R)]
                self.beards.append(K.clay(f"{n}_beard{q}", bp, hm, voxel=0.03 * R, smooth_it=2, parent=self.hroot))

    def dress(self):
        c, n = self.c, self.c["name"]
        bx, by = c["belly"]
        z = c["hip"] + 0.075
        web = K.mat("web", "#a98c55", 0.8, bump=(70, 0.15))
        belt = K.sheet(n + "_belt", lambda u, v: (1.09 * bx * math.cos(2 * math.pi * u), 1.16 * by * math.sin(2 * math.pi * u), z + 0.055 * (v - 0.5)), 48, 2, web, thick=0.012)
        self._apply(belt)
        self._bind(belt, ["hips", "chest"])
        bk = K.box(n + "_buckle", (0.075, 0.016, 0.062), (0, 0, 0), K.mat("brass", "#d6a04a", 0.25, metal=1.0), 0.008)
        self._put(bk, (0, -1.19 * by, z), "hips")
        for k in (-1, 1):
            po = K.box(n + "_pouch", (0.085, 0.05, 0.095), (0, 0, 0), web, 0.014)
            self._put(po, (k * 0.62 * bx, -1.02 * by, z - 0.005), "hips")
        if c["scarf"]:
            zn = c["neck"]
            m = P.cloth_mat(n + "_scarf", c["scarf"], "knit")
            rg = [("ball", (0.098 * math.cos(a), 0.010 + 0.088 * math.sin(a), zn + 0.018 + 0.012 * math.sin(3 * a)), (0.045, 0.045, 0.035)) for a in [i * math.pi / 9 for i in range(18)]]
            rg += [("caps", (0.055, -0.095, zn), (0.085, -0.165, zn - 0.17), 0.030, 0.036), ("caps", (0.03, -0.095, zn), (0.02, -0.17, zn - 0.13), 0.028, 0.032)]
            self._rigid(K.clay(n + "_scarfm", rg, m, voxel=0.008, smooth_it=3), "chest")

    def _put(self, ob, at, bone):
        ob.modifiers.clear()
        ob.data.transform(K.Matrix.Translation(at))
        self._rigid(ob, bone)


def helmet(name, colour, R, parent=None):
    m = K.mat("steel" + colour[1:], colour, 0.55, coat=0.15, bump=(45, 0.25))
    prof = [(0.0, 0.98), (0.35, 0.96), (0.72, 0.82), (1.0, 0.55), (1.13, 0.22), (1.17, 0.02), (1.38, -0.10), (1.40, -0.14), (1.36, -0.145), (1.12, -0.03), (1.06, 0.2), (0.92, 0.5), (0.6, 0.76), (0.0, 0.88)]
    h = K.lathe(name, prof, (0, 0, 0), m, parent, scale=R)
    K.tube(name + "_band", [(1.165 * R * math.cos(a), 1.165 * R * math.sin(a), 0.10 * R) for a in [i * math.pi / 12 for i in range(24)]], 0.022 * R, K.mat("strap", "#6a4a2a", 0.7), h, cyclic=True)
    return h


def mats():
    m = {}
    m["conc"] = K.scan("conc", "concrete_wall_007", 2.4, tint="#d8c8b0", fallback="#8a8478", rough=0.85)
    m["iron"] = K.scan("ironw", "green_metal_rust", 1.6, tint="#a8c8c0", fallback="#5a6a64", rough=0.55)
    m["door"] = K.scan("doorm", "green_metal_rust", 1.2, tint="#8fb0a0", fallback="#4a6a5a", rough=0.5)
    m["rust"] = K.scan("rustm", "rusty_metal_02", 0.8, tint="#c8a890", fallback="#6a4a38", rough=0.55)
    m["floor"] = K.scan("floorb", "wood_planks_dirt", 1.6, tint="#e8c8a0", fallback="#6a4a30", rough=0.7)
    m["wood"] = K.scan("woodb", "rough_wood", 1.0, tint="#d8a878", fallback="#7a5434")
    m["sack"] = P.cloth_mat("sack", "#c4a572", "knit")
    m["blanket"] = P.cloth_mat("blanket", "#8a3a2c")
    m["blanket2"] = P.cloth_mat("blanket2", "#46617a")
    m["linen"] = K.mat("linen", "#d8ccb0", 0.9, sheen=0.3, bump=(20, 0.2))
    m["chalk"] = K.mat("chalk", "#f6efdf", 0.9, emit=0.22)
    m["steel"] = K.mat("steelc", "#c8c4ba", 0.28, metal=1.0)
    m["leaf"] = K.mat("leafb", "#4fae3a", 0.4, coat=0.25, sss=0.12)
    m["leaf2"] = K.mat("leafb2", "#76c94a", 0.4, coat=0.25, sss=0.12)
    m["soil"] = K.mat("soil", "#3a2416", 0.95, bump=(30, 0.9))
    m["tomato"] = K.mat("tomatom", "#c4120a", 0.25, coat=0.7)
    m["black"] = K.mat("blackb", "#17151a", 0.35, coat=0.4)
    m["paper"] = K.mat("paperb", "#f0e6cc", 0.85)
    return m


def bag(m, mesh, loc, yaw, rng, parent=None, s=1.0):
    ob = bpy.data.objects.new("bag", mesh)
    ob.location = loc
    ob.rotation_euler = (rng.uniform(-0.06, 0.06), rng.uniform(-0.05, 0.05), yaw + rng.uniform(-0.09, 0.09))
    ob.scale = (s * rng.uniform(0.93, 1.06), s * rng.uniform(0.95, 1.05), s * rng.uniform(0.92, 1.06))
    return K.link(ob, parent)


def bagmesh(m):
    ob = K.clay("bagsrc", [("ball", (0, 0, 0), (0.29, 0.16, 0.085)), ("ball", (0.15, 0, -0.005), (0.15, 0.145, 0.078)), ("ball", (-0.15, 0, -0.005), (0.15, 0.145, 0.078)),
                           ("caps", (0.27, 0.05, 0.0), (0.34, 0.08, 0.012), 0.035, 0.022), ("caps", (0.27, -0.05, 0.0), (0.34, -0.08, 0.012), 0.035, 0.022)], m["sack"], voxel=0.014, smooth_it=4)  # fmt: skip
    ob.location = FAR
    return ob.data


def can(m, name, colour, parent=None, loc=(0, 0, 0)):
    """A tin with a painted band: base at loc."""
    c = K.lathe(name, [(0, 0), (0.044, 0), (0.047, 0.004), (0.045, 0.012), (0.045, 0.098), (0.047, 0.106), (0.044, 0.110), (0.040, 0.106), (0, 0.105)], loc, m["steel"], parent, seg=28)
    K.lathe(name + "_l", [(0.0462, 0.018), (0.0466, 0.022), (0.0466, 0.088), (0.0462, 0.092)], (0, 0, 0), K.mat("lb" + colour[1:], colour, 0.55, coat=0.2), c, seg=28)
    K.ball(name + "_d", (0.022, 0.004, 0.022), (0, -0.0455, 0.055), m["paper"], c, seg=14)
    return c


def leafmesh(name, L, w, mat):
    def f(u, v):
        x = (u - 0.5) * 2
        h = w * math.sin(math.pi * min(1, v * 0.96 + 0.04)) ** 0.7 * (1 - 0.35 * v)
        return (x * h, -L * v, 0.22 * L * math.sin(math.pi * v * 0.9) + 0.25 * abs(x) * h - 0.10 * L * v * v)

    ob = K.sheet(name, f, 6, 9, mat, thick=0.0025)
    ob.location = FAR
    return ob


def plant(m, r):
    """Three ages of the same plant, in an upturned helmet: a sprout, a young plant, a tomato plant with its fruit."""
    pot = helmet("pothelm", "#5f7040", 0.205)
    pot.location, pot.rotation_euler = POT + V((0, 0, 0.195)), (math.pi, 0, 0)
    K.ball("soilb", (0.215, 0.215, 0.035), POT + V((0, 0, 0.165)), m["soil"])
    top = POT + V((0, 0, 0.19))
    lf = [leafmesh("lf0", 0.085, 0.026, m["leaf2"]), leafmesh("lf1", 0.15, 0.050, m["leaf"]), leafmesh("lf2", 0.13, 0.045, m["leaf2"])]
    rng = random.Random(8)

    def leaf(par, src, at, yaw, pitch, s=1.0):
        ob = bpy.data.objects.new("leaf", lf[src].data)
        for md in lf[src].modifiers:
            n = ob.modifiers.new(md.name, md.type)
            if md.type == "SOLIDIFY":
                n.thickness, n.offset = md.thickness, md.offset
            else:
                n.levels = n.render_levels = 1
        ob.location, ob.rotation_euler, ob.scale = at, (pitch, 0, yaw), (s, s, s)
        return K.link(ob, par)

    ages = []
    for n, H in enumerate((0.075, 0.30, 0.62)):
        g = K.empty(f"plant{n}", top)
        stem = lambda z, n=n: V((0.028 * math.sin(z * 9 + n) * (n > 0), 0.02 * math.sin(z * 7), z))  # noqa: E731
        K.tube("stem", [stem(H * i / 8) for i in range(9)], (0.005, 0.0075, 0.011)[n], m["leaf"], g, radii=[1.2 - 0.6 * i / 8 for i in range(9)])
        if n == 0:
            for y in (0.4, 0.4 + math.pi):
                leaf(g, 0, stem(H), y, -0.35)
        else:
            k = (9, 24)[n - 1]
            for i in range(k):
                z = H * (0.18 + 0.82 * i / (k - 1))
                leaf(g, 1 + i % 2, stem(z), i * 2.4 + rng.uniform(-0.2, 0.2), -0.25 + 0.55 * (1 - i / k) + rng.uniform(-0.15, 0.15), (0.75, 1.45)[n - 1] * (1.15 - 0.55 * i / k))
        if n == 2:
            K.tube("stake", [(0.0, 0.035, -0.05), (0.0, 0.035, 0.70)], 0.007, m["wood"], g)
        ages.append(g)
    t = K.empty("tomato", top + V((-0.02, -0.17, 0.30)))
    K.lathe("tomb", [(0, -0.052), (0.03, -0.049), (0.056, -0.025), (0.062, 0.003), (0.052, 0.032), (0.026, 0.045), (0.008, 0.040), (0, 0.037)], (0, 0, 0), m["tomato"], t, seg=30)
    for i in range(5):
        leaf(t, 0, V((0, 0, 0.040)), i * 1.257, 0.25, 0.55)
    K.tube("tstem", [(0, 0, 0.038), (0.004, 0.02, 0.075), (0.0, 0.10, 0.10)], 0.0045, m["leaf"], t)
    r["plant"], r["tomato"] = ages, t


def mouse(m):
    """The thief: grey, big ears, and later a helmet of its own. Looks along -y, standing on its hind legs."""
    fur = K.mat("fur", "#a08a7a", 0.8, sheen=0.7, sss=0.08, bump=(60, 0.3))
    pale, pink = K.mat("furp", "#eadccb", 0.8, sheen=0.6), K.mat("pinkm", "#e88f8a", 0.5, sss=0.3)
    root = K.empty("mouse", FAR)
    K.clay("mbody", [("ball", (0, 0, 0.062), (0.052, 0.050, 0.060)), ("ball", (0, -0.002, 0.105), (0.040, 0.038, 0.040)), ("ball", (0.032, -0.022, 0.012), (0.020, 0.034, 0.012)), ("ball", (-0.032, -0.022, 0.012), (0.020, 0.034, 0.012))], fur, voxel=0.004, smooth_it=5, parent=root)  # fmt: skip
    K.ball("mbelly", (0.036, 0.018, 0.046), (0, -0.039, 0.064), pale, root)
    K.tube("mtail", [(0, 0.045, 0.02), (0.02, 0.10, 0.012), (0.07, 0.13, 0.02), (0.10, 0.11, 0.06), (0.09, 0.09, 0.10)], 0.006, pink, root, radii=[1.3, 1.1, 0.9, 0.7, 0.4])
    head = K.empty("mhead", (0, -0.006, 0.150), root)
    K.clay("mheadm", [("ball", (0, 0, 0.012), (0.050, 0.048, 0.044)), ("caps", (0, -0.025, 0.004), (0, -0.066, -0.004), 0.034, 0.015), ("ball", (0.026, -0.024, -0.006), (0.022, 0.022, 0.020)), ("ball", (-0.026, -0.024, -0.006), (0.022, 0.022, 0.020))], fur, voxel=0.0035, smooth_it=5, parent=head)  # fmt: skip
    K.ball("mnose", 0.0095, (0, -0.083, 0.0), pink, head, seg=16)
    for k in (-1, 1):
        K.ball("mear", (0.034, 0.008, 0.034), (k * 0.047, 0.012, 0.050), fur, head, rot=(0.1, k * 0.25, -k * 0.25))
        K.ball("mear2", (0.025, 0.004, 0.025), (k * 0.046, 0.0045, 0.050), pink, head, rot=(0.1, k * 0.25, -k * 0.25))
        K.ball("meye", 0.0118, (k * 0.0225, -0.0405, 0.022), m["black"], head, seg=20)
        K.ball("mcatch", 0.0026, (k * 0.0225 - 0.004, -0.0515, 0.0268), K.glow("catch", "#fffaf0", 5.0), head, seg=8)
        for j in range(3):
            K.tube("whisk", [(k * 0.014, -0.070, -0.002), (k * 0.055, -0.072, 0.010 - 0.011 * j)], 0.0006, pale, head)
    hel = helmet("mhelm", "#5f7040", 0.043, None)
    arms = {}
    for s, k in P.SIDES:
        a = K.empty("marm" + s, (k * 0.040, -0.012, 0.108), root)
        K.clay("marmm" + s, [("caps", (0, 0, 0), (0, 0, -0.056), 0.0135, 0.010), ("ball", (0, -0.002, -0.064), (0.012, 0.011, 0.010))], fur, voxel=0.003, smooth_it=3, parent=a)
        arms[s] = a
    return dict(root=root, head=head, helm=hel, arms=arms)


def marks(m):
    """A hundred days scratched on the back wall, in groups of five."""
    rng, out = random.Random(3), []
    for g in range(20):
        c, q = g % 4, g // 4
        x0, z = -1.07 + 0.255 * c, 2.12 - 0.235 * q
        for i in range(5):
            if i < 4:
                a, b = V((x0 + 0.042 * i + rng.uniform(-0.005, 0.005), 0, z + 0.08)), V((x0 + 0.042 * i + rng.uniform(-0.008, 0.008), 0, z - 0.08))
            else:
                a, b = V((x0 - 0.028, 0, z - 0.055)), V((x0 + 0.158, 0, z + 0.05))
            t = K.tube("mark", [a, a.lerp(b, 0.5) + V((rng.uniform(-0.004, 0.004), 0, 0)), b], 0.0075, m["chalk"], res=2, radii=[0.7, 1.1, 0.6])
            t.location.y = BACK - 0.012
            out.append(t)
    return out


def room(m, r):
    rng = random.Random(5)

    def arch(u, v):
        a, y = math.pi * u, BACK - 6.6 * v
        q = W + 0.022 * math.sin(2 * math.pi * y / 0.14)
        return (-q * math.cos(a), y, Z0 + q * math.sin(a))

    K.sheet("arch", arch, 40, 380, m["iron"], sub=0)
    for y in (0.2, 1.62, 3.06):  # steel ribs
        K.tube("rib", [(-2.04, y, 0)] + [(-2.04 * math.cos(a), y, Z0 + 2.04 * math.sin(a)) for a in [math.pi * i / 16 for i in range(17)]] + [(2.04, y, 0)], 0.045, m["rust"])
    for k in (-1, 1):
        K.box("side", (0.1, 6.6, 1.06), (k * 2.12, BACK - 3.3, 0.5), m["wood"], 0.0)
    K.box("floor", (4.3, 6.6, 0.08), (0, BACK - 3.3, -0.04), m["floor"], 0.0)
    for size, c in (((2.26, 0.16, 3.4), (-1.13, BACK + 0.08, 1.6)), ((1.24, 0.16, 3.4), (1.70, BACK + 0.08, 1.6)), ((1.12, 0.158, 1.4), (0.55, BACK + 0.08, 2.72))):
        K.box("back", size, c, m["conc"], 0.0)
    for size, c in (((0.10, 0.2, 2.06), (-0.02, BACK - 0.02, 1.0)), ((0.10, 0.2, 2.06), (1.12, BACK - 0.02, 1.0)), ((1.24, 0.2, 0.10), (0.55, BACK - 0.02, 2.03))):
        K.box("frame", size, c, m["rust"], 0.012)
    # the tunnel behind the door
    for x in (-0.1, 1.2):
        K.box("tun", (0.1, 2.0, 2.3), (x, BACK + 1.15, 1.1), m["conc"], 0.0)
    K.box("tunf", (1.4, 2.0, 0.08), (0.55, BACK + 1.15, -0.04), m["floor"], 0.0)
    K.box("tunc", (1.4, 2.0, 0.08), (0.55, BACK + 1.15, 2.2), m["conc"], 0.0)
    r["glowout"] = K.box("glowout", (1.3, 0.02, 2.2), (0.55, BACK + 2.1, 1.1), K.glow("glowoutm", "#ffc98a", 7.0), 0.0)
    # the steel door, its rivets and its wheel
    door = K.empty("door", HINGE)
    K.box("leaf", (1.02, 0.07, 1.94), (-0.53, 0, 0.99), m["door"], 0.02, door)
    for z in (0.28, 0.99, 1.70):
        K.box("bar", (0.94, 0.03, 0.10), (-0.53, -0.045, z), m["rust"], 0.01, door)
        for x in (-0.95, -0.74, -0.32, -0.11):
            K.ball("rivet", (0.018, 0.012, 0.018), (x, -0.062, z), m["steel"], door, seg=12)
    wh = K.empty("wheel", (-0.53, -0.13, 1.18), door)
    K.tube("rimw", [(0.19 * math.cos(a), 0, 0.19 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]], 0.019, K.mat("redw", "#c23a26", 0.4, coat=0.4, bump=(40, 0.1)), wh, cyclic=True)
    for i in range(3):
        a = i * math.pi / 3
        K.tube("spoke", [(0.19 * math.cos(a), 0, 0.19 * math.sin(a)), (-0.19 * math.cos(a), 0, -0.19 * math.sin(a))], 0.012, m["rust"], wh)
    K.ball("hub", (0.042, 0.05, 0.042), (0, 0.01, 0), m["steel"], wh)
    r["door"], r["wheel"] = door, wh
    bm = bagmesh(m)
    for k, xs in ((1, (1.5, 1.95)), (-1, (-1.95,))):  # bags against the walls
        for x in xs:
            for j in range(3):
                bag(m, bm, (x, 0.35 + 0.02 * k, 0.085 + 0.145 * j), 0.1 * j, rng)
    r["bagmesh"] = bm
    # two bunks
    for x in (-1.98, -1.20):
        for y in (1.25, 3.08):
            K.box("post", (0.07, 0.07, 1.95 if x > -1.5 else 1.6), (x, y, 0.97 if x > -1.5 else 0.8), m["wood"], 0.01)
    for z, bl in ((0.42, m["blanket2"]), (1.28, m["blanket"])):
        K.box("bunk", (0.84, 1.88, 0.07), (-1.59, 2.16, z), m["wood"], 0.01)
        K.box("matt", (0.76, 1.78, 0.11), (-1.59, 2.16, z + 0.09), m["linen"], 0.045)
        K.sheet("blk", lambda u, v, z=z: (-1.985 + 0.80 * u, 1.28 + 1.15 * v, z + 0.165 + 0.012 * math.sin(u * 9 + v * 5) - 0.42 * max(0, u - 0.93) ** 1.0 * 6 * 0.5 + 0.010 * math.sin(v * 17)), 26, 26, bl, thick=0.018)
        K.box("pill", (0.56, 0.34, 0.12), (-1.59, 2.83, z + 0.20), m["linen"], 0.055, rot=(0.12, 0, 0.05))
    # shelves with the tins: their number is the calendar
    for z in (0.92, 1.24, 1.56):
        K.box("shelf", (0.82, 0.26, 0.035), (1.56, BACK - 0.14, z), m["wood"], 0.008)
    for x in (1.17, 1.95):
        K.box("shelfs", (0.035, 0.26, 0.98), (x, BACK - 0.14, 1.26), m["wood"], 0.008)
    cols = ("#c8402c", "#e0a83a", "#3f7f6a", "#d8cba8", "#3d6fa5")
    cans = []
    for z in (1.578, 1.258, 0.938):
        for y in (BACK - 0.20,):
            for i in range(5):
                cans.append(can(m, "can", cols[(i * 2 + len(cans) // 5) % 5], None, (1.25 + 0.155 * i, y, z)))
                cans[-1].scale = (1.45, 1.45, 1.45)
                cans[-1].rotation_euler = (0, 0, rng.uniform(-0.5, 0.5))
    r["cans"] = cans
    r["can"] = can(m, "loose", "#c8402c", None, FAR)
    r["can"].scale = (1.2, 1.2, 1.2)
    # table, radio
    tb = K.empty("table", TABLE)
    K.box("tabt", (0.86, 0.72, 0.05), (0, 0, 0.75), m["wood"], 0.012, tb)
    for x in (-0.36, 0.36):
        for y in (-0.29, 0.29):
            K.box("tabl", (0.06, 0.06, 0.73), (x, y, 0.365), m["wood"], 0.008, tb)
    ra = K.empty("radio", (-0.05, 0.0, 0.775), tb)
    green = K.mat("radiom", "#6a7a46", 0.5, coat=0.2, bump=(45, 0.2))
    K.box("rbox", (0.46, 0.22, 0.30), (0, 0, 0.15), green, 0.03, ra)
    K.ball("rspk", (0.095, 0.014, 0.095), (-0.105, -0.108, 0.15), m["black"], ra)
    for i in range(5):
        K.tube("grill", [(-0.18, -0.124, 0.09 + 0.03 * i), (-0.03, -0.124, 0.09 + 0.03 * i)], 0.005, m["steel"], ra)
    dial = K.glow("dialm", "#ffb84a", 1.0)
    K.box("rdial", (0.16, 0.012, 0.075), (0.115, -0.112, 0.205), dial, 0.004, ra)
    for x in (0.07, 0.16):
        K.lathe("knob", [(0, 0), (0.026, 0), (0.026, 0.03), (0.02, 0.036), (0, 0.036)], (x, -0.108, 0.095), m["black"], ra, seg=20, rot=(math.pi / 2, 0, 0))
    K.tube("ant", [(0.19, 0.05, 0.30), (0.27, 0.06, 0.85)], 0.005, m["steel"], ra, kind="POLY")
    r["table"], r["radio"], r["dial"] = tb, ra, dial
    # the bulb, on a cable that swings
    pv = K.empty("pend", BULB)
    K.tube("cable", [(0, 0, 0.1), (0, 0, -0.42)], 0.007, m["black"], pv, kind="POLY")
    K.lathe("shadeb", [(0.03, 0.0), (0.05, -0.02), (0.17, -0.10), (0.18, -0.108), (0.17, -0.104), (0.045, -0.03)], (0, 0, -0.40), K.mat("shadem", "#3f5a4a", 0.35, coat=0.5), pv)
    bg = K.glow("bulbm", "#ffd08a", 26.0)
    K.ball("bulb", (0.042, 0.042, 0.052), (0, 0, -0.51), bg, pv)
    r["pend"], r["bulbm"] = pv, bg
    r["lamp"] = K.point("lamp", (0, 0, -0.55), 150, "#ffd09a", 0.05, pv)
    # a lantern for the dark
    ln = K.empty("lant", FAR)
    K.lathe("lbase", [(0, 0), (0.07, 0), (0.075, 0.02), (0.06, 0.045), (0, 0.05)], (0, 0, 0), m["rust"], ln)
    K.lathe("ltop", [(0.055, 0.17), (0.07, 0.18), (0.04, 0.215), (0, 0.225)], (0, 0, 0), m["rust"], ln)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        K.tube("lbar", [(0.06 * math.cos(a), 0.06 * math.sin(a), 0.04), (0.06 * math.cos(a), 0.06 * math.sin(a), 0.175)], 0.004, m["rust"], ln, kind="POLY")
    K.tube("lhand", [(0.06, 0, 0.185), (0.05, 0, 0.28), (-0.05, 0, 0.28), (-0.06, 0, 0.185)], 0.004, m["rust"], ln)
    K.ball("lflame", (0.018, 0.018, 0.042), (0, 0, 0.10), K.glow("flame", "#ffa53a", 40.0), ln, seg=16)
    r["lant"] = ln
    r["lantL"] = K.point("lantL", (0, 0, 0.12), 30, "#ff9a48", 0.05, ln)
    # crate for the plant, and drawings that brighten the wall
    K.box("crate", (0.52, 0.42, 0.46), CRATE + V((0, 0, 0.23)), m["wood"], 0.012)
    for z in (0.07, 0.23, 0.39):
        K.box("slat", (0.55, 0.45, 0.11), CRATE + V((0, 0, z)), m["wood"], 0.012)
    dr = []
    for i, (x, z, rot) in enumerate(((-0.98, 2.42, 0.08), (-0.62, 2.46, -0.06), (-0.26, 2.42, 0.05))):
        g = K.empty("draw", (x, BACK - 0.02, z))
        g.rotation_euler = (0, rot, 0)
        K.box("pap", (0.27, 0.004, 0.21), (0, 0, 0), m["paper"], 0.0, g)
        flat = lambda n, rr, c, col, g=g: K.ball(n, (rr[0], 0.003, rr[1]), (c[0], -0.004, c[1]), K.mat("cr" + col[1:], col, 0.8), g, seg=20)  # noqa: E731
        if i == 0:
            flat("sun", (0.045, 0.045), (0, 0), "#f0b020")
            for j in range(8):
                a = j * math.pi / 4
                K.tube("ray", [(0.06 * math.cos(a), -0.005, 0.06 * math.sin(a)), (0.085 * math.cos(a), -0.005, 0.085 * math.sin(a))], 0.004, K.mat("crf0b020", "#f0b020", 0.8), g, kind="POLY")
        elif i == 1:
            K.box("hs", (0.10, 0.004, 0.07), (0, -0.003, -0.035), K.mat("crc8402c", "#c8402c", 0.8), 0.0, g)
            K.tube("rf", [(-0.07, -0.006, 0.0), (0, -0.006, 0.06), (0.07, -0.006, 0.0)], 0.006, K.mat("cr3d6fa5", "#3d6fa5", 0.8), g, kind="POLY")
        else:
            for j in range(5):
                a = j * 1.257
                flat("pt", (0.022, 0.022), (0.03 * math.cos(a), 0.025 + 0.03 * math.sin(a)), "#d8508a")
            flat("pc", (0.016, 0.016), (0, 0.025), "#f0b020")
            K.tube("ps", [(0, -0.005, 0.0), (0.005, -0.005, -0.09)], 0.004, K.mat("cr4fae3a", "#4fae3a", 0.8), g, kind="POLY")
        dr.append(g)
    r["draw"] = dr
    r["marks"] = marks(m)
    plant(m, r)
    r["seed"] = K.ball("seed", (0.012, 0.009, 0.016), FAR, K.mat("seedm", "#e0b060", 0.5))
    r["grit"] = [K.box("grit", (q, q * 0.8, q * 0.7), FAR, m["conc"], q * 0.2, seg=1) for q in [rng.uniform(0.010, 0.034) for _ in range(46)]]


def ground(x, y):
    a = abs(x)
    side = max(K.ss(a, 1.25, 1.6), K.ss(-y, 11.5, 15.0))
    far = K.ss(-y, 8, 40)
    h = 0.92 + 2.3 * K.ss(-y, 9, 34) + 0.10 * math.sin(x * 1.3 + 1) * math.cos(y * 0.9) + 0.05 * math.sin(x * 3.1 + y * 2.3) + far * (0.5 + 0.9 * math.sin(x * 0.21 + 0.8) + 0.5 * math.sin(x * 0.5 + y * 0.1))
    return h * side - 0.06


def sky(name, stops, cloud, dens):
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    nt = mt.node_tree
    nt.nodes.clear()
    tc, sep, ramp, em, out, mp, nz, cr, mx = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB", "ShaderNodeEmission", "ShaderNodeOutputMaterial", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeMix"))  # fmt: skip
    el = ramp.color_ramp.elements
    while len(el) < len(stops):
        el.new(0.5)
    for e, (p, c) in zip(el, stops, strict=False):
        e.position, e.color = p, (*K.lin(c), 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    mp.inputs["Scale"].default_value = (5, 5, 15)
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.5, 6
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = dens, dens + 0.17
    nt.links.new(nz.outputs["Fac"], cr.inputs[0])
    mx.data_type = "RGBA"
    nt.links.new(cr.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mx.inputs["A"])
    mx.inputs["B"].default_value = (*K.lin(cloud), 1)
    nt.links.new(mx.outputs["Result"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    d = K.ball(name, 45, E + V((0, -8, -2)), mt, seg=48)
    d.visible_shadow = False  # the sun shines through it
    return d


def patch(name, m, rng, blades, flowers=None):
    """A square metre of meadow in one mesh."""
    vs, fs, mi = [], [], []
    for _ in range(blades):
        x, y, a, h, w = rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0, 6.28), rng.uniform(0.07, 0.19), rng.uniform(0.006, 0.010)
        bx, by, o = math.cos(a) * w, math.sin(a) * w, len(vs)
        k = rng.uniform(0.02, 0.09)
        lx, ly = -math.sin(a) * k, math.cos(a) * k
        vs += [(x - bx, y - by, 0), (x + bx, y + by, 0), (x + bx * 0.8 + lx * 0.35, y + by * 0.8 + ly * 0.35, h * 0.6), (x - bx * 0.8 + lx * 0.35, y - by * 0.8 + ly * 0.35, h * 0.6), (x + lx, y + ly, h)]
        fs += [(o, o + 1, o + 2, o + 3), (o + 3, o + 2, o + 4)]
        mi += [0, 0]
    for _ in range(flowers or 0):
        x, y, h, r0, c = rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0.20, 0.34), rng.uniform(0.050, 0.078), rng.choice((2, 2, 3, 4))
        tx, ty = rng.uniform(-0.3, 0.3), rng.uniform(-0.1, 0.5)
        o = len(vs)
        vs += [(x - 0.004, y, 0), (x + 0.004, y, 0), (x + 0.004, y, h), (x - 0.004, y, h)]
        fs.append((o, o + 1, o + 2, o + 3))
        mi.append(0)
        n = 6
        for i in range(n):
            a = 2 * math.pi * i / n
            o = len(vs)
            for ra, da, dz in ((0.15, 0, 0), (0.65, -0.48, 0.012), (1.0, -0.26, 0.018), (1.0, 0.26, 0.018), (0.65, 0.48, 0.012)):
                px, py = r0 * ra * math.cos(a + da), r0 * ra * math.sin(a + da)
                vs.append((x + px, y + py, h + dz + px * tx + py * ty + 0.001 * (i % 2)))
            fs.append(tuple(range(o, o + 5)))
            mi.append(c)
        o = len(vs)
        for i in range(8):
            a = i * math.pi / 4
            px, py = r0 * 0.30 * math.cos(a), r0 * 0.30 * math.sin(a)
            vs.append((x + px, y + py, h + 0.012 + px * tx + py * ty))
        vs.append((x, y, h + 0.024))
        for i in range(8):
            fs.append((o + i, o + (i + 1) % 8, o + 8))
            mi.append(1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    for q in m:
        me.materials.append(q)
    me.polygons.foreach_set("material_index", mi)
    return me


def outside(m, r):
    rng = random.Random(12)
    war, peace = [], []
    mud = K.scan("mudm", "brown_mud_02", 2.6, tint="#c8a888", fallback="#5a4030", rough=0.75)
    turf = K.mat("turf", "#86c84e", 0.9, bump=(80, 0.6))

    def gr(u, v):
        x, y = (u - 0.5) * 2, 1.5 - 46 * v * v
        x = 16 * x * abs(x) + 3 * x
        return (E.x + x, y, ground(x, y))

    for mt, ls in ((mud, war), (turf, peace)):
        ls.append(K.sheet("ground", gr, 110, 90, mt, sub=0))
    for i in range(34):  # duckboards
        K.box("duck", (1.5 + rng.uniform(-0.08, 0.08), 0.20, 0.045), E + V((rng.uniform(-0.03, 0.03), 0.2 - 0.26 * i, 0.0)), m["wood"], 0.008, rot=(rng.uniform(-0.03, 0.03), 0, rng.uniform(-0.05, 0.05)))
    bm = r["bagmesh"]
    for k in (-1, 1):
        for j in range(7):
            for i in range(17):
                y = -0.1 - 0.58 * i - 0.29 * (j % 2)
                bag(m, bm, E + V((k * (1.12 + 0.045 * j + 0.04 * math.sin(i * 0.9)), y, 0.08 + 0.145 * j)), math.pi / 2, rng)
    for x in (-1.06, 1.06):  # the doorway we look out of
        K.box("jamb", (0.34, 0.5, 2.8), E + V((x * 1.02, 0.30, 1.2)), m["conc"], 0.02)
    K.box("lintel", (2.6, 0.5, 0.5), E + V((0, 0.30, 2.62)), m["conc"], 0.02)
    # war: burnt posts, wire, a dark sunset
    for x, y, h in ((-3.4, -8, 2.6), (3.0, -10, 3.2), (5.2, -15, 3.6), (-6.5, -17, 3.4), (-2.2, -21, 2.8)):
        z = ground(x, y)
        war.append(K.tube("trunk", [E + V((x, y, z - 0.2)), E + V((x + 0.08, y, z + h * 0.5)), E + V((x - 0.10, y, z + h))], 0.13, m["black"], radii=[1.3, 1.0, 0.45]))
        war.append(K.tube("branch", [E + V((x + 0.05, y, z + h * 0.55)), E + V((x + 0.55, y, z + h * 0.78)), E + V((x + 0.65, y, z + h * 0.98))], 0.06, m["black"], radii=[1.1, 0.8, 0.3]))
    war.append(sky("skywar", [(0.0, "#2a1a18"), (0.49, "#ff9a4a"), (0.56, "#e8703a"), (0.66, "#8a4a50"), (0.85, "#39324a"), (1.0, "#242438")], "#4a3a48", 0.47))
    peace.append(sky("skypeace", [(0.0, "#a8d8c0"), (0.49, "#d8f2ff"), (0.60, "#8ccfff"), (0.80, "#3f9af0"), (1.0, "#1f78e0")], "#ffffff", 0.55))
    # peace: grass and flowers wherever the earth was bare, bags included
    g0 = K.mat("grassb", "#74c43c", 0.6, sss=0.1)
    pal = [g0, K.mat("fcent", "#f2b62a", 0.7), K.mat("poppy", "#f0301f", 0.55, sss=0.2), K.mat("daisy", "#fff6ea", 0.6, sss=0.2), K.mat("violet", "#a86af0", 0.6, sss=0.2)]
    pats = [patch(f"meadow{i}", pal, rng, 420, 34) for i in range(5)]
    low = [patch(f"tuft{i}", pal, rng, 150, 13) for i in range(3)]

    def lay(me, x, y, z, s, rot=None):
        ob = bpy.data.objects.new("mead", me)
        ob.location, ob.scale = E + V((x, y, z)), s
        ob.rotation_euler = rot or (0, 0, rng.uniform(0, 6.28))
        peace.append(K.link(ob))

    y = -0.6
    while y > -40:
        st = 0.85 if y > -12 else 1.5 if y > -26 else 2.6
        x = -4.5 - 0.35 * -y
        while x < 4.5 + 0.35 * -y:
            if abs(x) > 1.75 or y < -13:
                jx, jy = x + rng.uniform(-0.2, 0.2), y + rng.uniform(-0.2, 0.2)
                q = st * 1.2
                lay(rng.choice(pats), jx, jy, ground(jx, jy) - 0.02, (q, q, 1.0 + 0.6 * (st - 0.85)))
            x += st
        y -= st
    for k in (-1, 1):  # on the bags
        for i in range(26):
            lay(rng.choice(low), k * (1.42 + rng.uniform(-0.05, 0.12)), -0.2 - 0.38 * i, 1.04, (0.42, 0.55, 1.0), (0, 0, rng.choice((0, math.pi))))
        for i in range(16):  # and at their feet
            lay(rng.choice(low), k * 0.93, -0.5 - 0.6 * i, 0.0, (0.22, 0.6, 0.85), (0, 0, rng.choice((0, math.pi))))
    r["war"], r["peace"] = war, peace
    # three cartoon explosions: a puff of earth, clods and a flash
    puffm = [K.mat("puff" + c[1:], c, 0.95, sss=0.1, bump=(12, 0.4)) for c in ("#a88a74", "#8a6c58")]
    r["boom"] = []
    for b in range(3):
        rg = random.Random(47 + b)
        blobs = []
        for i in range(9):
            a, e = rg.uniform(0, 6.28), rg.uniform(0.05, 1.5)
            o = K.ball("puff", 1.0, FAR, puffm[i % 2], seg=20)
            blobs.append((o, V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * rg.uniform(1.0, 1.35), rg.uniform(0.10, 0.22)))
        lobes = [("ball", (0, 0, 0.45), (0.62, 0.62, 0.6))]
        for _ in range(75):
            a, e = rg.uniform(0, 6.28), rg.uniform(-0.1, 1.5)
            c = V((math.cos(a) * math.cos(e) * 0.72, math.sin(a) * math.cos(e) * 0.72, 0.4 + 0.75 * math.sin(e)))
            lobes.append(("ball", c, rg.uniform(0.11, 0.28)))
        cl = K.clay(f"cloud{b}", lobes, puffm[0], voxel=0.03, smooth_it=2)
        cl.location = FAR
        blobs.append((cl, V((0, 0, 0)), 1.0))
        clods = [(K.box("clod", (q, q * 0.8, q * 0.8), FAR, mud, q * 0.25, seg=1), V((rg.uniform(-2.4, 2.4), rg.uniform(-0.8, 2.6), rg.uniform(3.2, 6.0)))) for q in [rg.uniform(0.05, 0.17) for _ in range(16)]]
        r["boom"].append(dict(puffs=blobs, clods=clods, core=K.ball("core", 1.0, FAR, K.glow("corem", "#ffb03a", 14.0), seg=20), light=K.point(f"boomL{b}", FAR, 0, "#ff9a48", 0.4)))
    s = bpy.data.lights.new("sun", "SUN")
    s.angle, s.color = math.radians(2.5), K.lin("#ffe0b0")
    r["sun"] = K.link(bpy.data.objects.new("sun", s))
    r["sun"].rotation_euler = V((0.62, -0.34, -0.95)).to_track_quat("-Z", "Y").to_euler()


def build():
    m, r = mats(), {}
    r["mouse"] = mouse(m)
    room(m, r)
    outside(m, r)
    r["key"] = K.area("key", (-0.5, -1.7, 2.7), (0.1, 2.2, 0.9), 1.6, 105, "#ffe8d2")
    r["cold"] = K.area("cold", (-1.7, 0.2, 2.3), (0.5, 2.6, 0.9), 0.9, 40, "#8fb8ff")
    r["gold"] = K.area("gold", (0.55, BACK + 1.3, 1.6), (0.5, 0.5, 0.6), 0.9, 0, "#ffc27a", shape="SQUARE")
    r["party"] = [K.point("partyL", (-1.3, 0.6, 2.0), 0, "#ff4fa0", 0.15), K.point("partyR", (1.6, 0.8, 2.1), 0, "#3fd0ff", 0.15)]
    r["charL"] = K.point("charL", FAR, 0, "#ffe8d6", 0.18)
    r["outF"] = K.area("outF", E + V((0.4, 1.6, 2.4)), E + V((0, -2.5, 1.0)), 1.6, 0, "#ffe2c0")
    return m, r
