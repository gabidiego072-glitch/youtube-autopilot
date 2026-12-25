"""Who is who in the long film: you, the sergeant, Nilo (the blue side), the girl and the mouse, and what they carry."""

from __future__ import annotations

import math

from film3d.bunker import room as R
from film3d.lib import kit as K
from film3d.lib import people as P

V, FAR = K.V, R.FAR
YOU = R.YOU
SARGE = R.SARGE
NILO = {**R.BLUE, "name": "nilo", "hair": "#e8b64c", "scarf": "#f2d264", "iris": "#2f78b8"}
GIRL = {**P.KID, "name": "girl", "skin": "#f2bd98", "hair": "#b8481e", "top": "#ffc02e", "trousers": "#3a78b8", "shoes": "#d8402e", "iris": "#3a7a3a"}


class Soldier(R.Soldier):
    """The soldier of the short film, with more hats to swap: their colour, the other side's, and a cooking pot."""

    def hats(self, kinds):
        n, Rr = self.c["name"], self.c["R"]
        self.hat = {"own": [self.helmet, *self.helmet.children], "none": []}
        for k in kinds:
            if k == "pot":
                m = K.mat("potm", "#c8c4ba", 0.32, metal=1.0, bump=(20, 0.15))
                h = K.lathe(n + "_pot", [(0, 0.92), (0.98, 0.92), (1.08, 0.84), (1.10, 0.0), (1.16, -0.05), (1.10, -0.06), (1.05, 0.0), (1.0, 0.8), (0, 0.84)], (0, 0, 0), m, self.hroot, scale=Rr)
                for s in (-1, 1):
                    K.tube("pothandle", [(s * 1.08 * Rr, -0.22 * Rr, 0.5 * Rr), (s * 1.42 * Rr, -0.2 * Rr, 0.5 * Rr), (s * 1.42 * Rr, 0.2 * Rr, 0.5 * Rr), (s * 1.08 * Rr, 0.22 * Rr, 0.5 * Rr)], 0.05 * Rr, m, h)
            else:
                h = R.helmet(n + "_hat_" + k, {"green": "#5f7040", "blue": "#3a68a6"}[k], Rr, self.hroot)
            h.location, h.rotation_euler = self.helmet.location, self.helmet.rotation_euler
            self.hat[k] = [h, *h.children]


class Girl(P.Person):
    """Red pigtails with bows, freckles and very little patience."""

    def _hair_kid(self, R_):
        parts = [("ball", (0, 0.1 * R_, 0.24 * R_), (1.0 * R_, 0.98 * R_, 0.9 * R_))]
        for i in range(11):  # a combed fringe
            x = -0.78 + i * 0.156
            p = V((x * 0.9 * R_, (-0.50 - 0.26 * math.cos(x * 1.5)) * R_, (0.88 - 0.24 * abs(x)) * R_))
            q = V((x * 1.02 * R_, (-0.80 - 0.16 * math.cos(x * 1.4)) * R_, (0.44 - 0.03 * (i % 2)) * R_))
            parts.append(("caps", p, q, 0.13 * R_, 0.065 * R_))
        for k in (-1, 1):
            parts += [("caps", (k * 0.94 * R_, 0.0, 0.35 * R_), (k * 0.97 * R_, -0.08 * R_, -0.05 * R_), 0.12 * R_, 0.05 * R_)]
            tail = [V((k * a, 0.12, b)) * R_ for a, b in ((0.98, 0.34), (1.30, 0.42), (1.55, 0.16), (1.58, -0.24), (1.46, -0.62))]
            for a, b, ra, rb in zip(tail[:-1], tail[1:], (0.13, 0.20, 0.23, 0.19), (0.20, 0.23, 0.19, 0.05), strict=True):
                parts.append(("caps", a, b, ra * R_, rb * R_))
        self._hairmesh(parts, R_, lambda v: v.y < -0.42 * R_ and v.z < 0.42 * R_ and abs(v.x) < 0.9 * R_)
        bow = K.mat("bowm", "#e8302e", 0.6, sheen=0.4)
        for k in (-1, 1):
            c = V((k * 1.12, 0.10, 0.42)) * R_
            K.clay("bow", [("ball", c, 0.07 * R_), *[("ball", c + V((0.02 * k, s * 0.16, 0.05)) * R_, (0.05 * R_, 0.15 * R_, 0.12 * R_), (s * 0.4, 0, 0)) for s in (-1, 1)]], bow, voxel=0.02 * R_, smooth_it=2, parent=self.hroot)
        fr = K.mat("freckle", "#c0683e", 0.6)
        for k in (-1, 1):
            for x, z in ((0.46, -0.16), (0.58, -0.10), (0.56, -0.24), (0.40, -0.27)):
                K.ball("freckle", (0.026 * R_, 0.010 * R_, 0.026 * R_), (k * x * R_, -(0.82 - 0.30 * (x - 0.4) ** 1.0) * R_, z * R_), fr, self.hroot, seg=8)


def spoon(m):
    e = K.empty("spoon", FAR)
    e.rotation_mode = "QUATERNION"
    K.tube("spoonh", [(0, 0, -0.04), (0, 0.004, 0.06), (0, 0.0, 0.15)], 0.007, m["steel"], e, radii=[1.3, 0.8, 0.7])
    K.ball("spoonb", (0.024, 0.009, 0.036), (0, 0, 0.18), m["steel"], e, seg=20)
    return e


def harmonica(m):
    e = K.empty("harmonica", FAR)
    e.rotation_mode = "QUATERNION"
    K.box("harmA", (0.19, 0.045, 0.018), (0, 0, 0.018), m["steel"], 0.007, e)
    K.box("harmB", (0.18, 0.045, 0.018), (0, 0, 0.0), K.mat("harmr", "#c8402c", 0.4, coat=0.4), 0.004, e)
    K.box("harmC", (0.19, 0.045, 0.018), (0, 0, -0.018), m["steel"], 0.007, e)
    return e


def pick(m):
    """A pickaxe; its tip looks along +y, its handle hangs down."""
    e = K.empty("pick", FAR)
    e.rotation_mode = "QUATERNION"
    K.tube("pickh", [(0, 0, -0.75), (0, 0, 0.06)], 0.024, m["wood"], e, radii=[1.2, 1.0], kind="POLY")
    K.clay("pickt", [("caps", (0, -0.02, 0.02), (0, 0.20, 0.0), 0.035, 0.026), ("caps", (0, 0.20, 0.0), (0, 0.40, -0.07), 0.026, 0.006), ("caps", (0, -0.02, 0.02), (0, -0.22, 0.0), 0.035, 0.028), ("ball", (0, -0.24, -0.005), (0.05, 0.03, 0.014))], m["steel"], voxel=0.006, smooth_it=3, parent=e)
    return e


def sockball():
    e = K.empty("sockball", FAR)
    a, b = P.cloth_mat("sockA", "#e8dcc4", "knit"), P.cloth_mat("sockB", "#d8452e", "knit")
    K.clay("sockb", [("ball", (0, 0, 0), 0.105), ("ball", (0.05, 0.02, 0.05), 0.075), ("ball", (-0.05, -0.03, -0.03), 0.08)], a, voxel=0.007, smooth_it=4, parent=e)
    for q in ((0.2, 0.0), (1.4, 0.5)):
        K.tube("sockt", [K.Euler((q[0], q[1], 0)).to_matrix() @ V((0.112 * math.cos(x), 0.112 * math.sin(x), 0)) for x in [i * math.pi / 8 for i in range(16)]], 0.017, b, e, cyclic=True)
    return e


def basket():
    """A wicker basket with bread, cheese and flowers."""
    e = K.empty("basket", FAR)
    w = K.mat("wicker", "#b8783a", 0.7, bump=(30, 1.0))
    K.lathe("bask", [(0, 0), (0.12, 0), (0.155, 0.05), (0.17, 0.12), (0.165, 0.13), (0.145, 0.05), (0, 0.02)], (0, 0, 0), w, e)
    for z, r in ((0.03, 0.142), (0.065, 0.158), (0.10, 0.167), (0.128, 0.172)):
        K.tube("baskr", [(r * math.cos(a), r * math.sin(a), z) for a in [i * math.pi / 10 for i in range(20)]], 0.009, w, e, cyclic=True)
    K.tube("baskh", [(-0.165, 0, 0.12), (-0.16, 0, 0.25), (0, 0, 0.36), (0.16, 0, 0.25), (0.165, 0, 0.12)], 0.011, w, e)
    K.clay("bread", [("caps", (-0.08, 0.03, 0.13), (0.06, 0.06, 0.17), 0.045, 0.04)], K.mat("breadm", "#c8843c", 0.7, bump=(14, 0.6)), voxel=0.007, smooth_it=3, parent=e)
    ch = K.lathe("cheeseb", [(0, 0), (0.07, 0), (0.075, 0.01), (0.075, 0.045), (0.07, 0.055), (0, 0.055)], (0.04, -0.05, 0.10), K.mat("cheesem", "#ffc531", 0.45, sss=0.2), e)
    ch.rotation_euler = (0.5, 0.2, 0)
    for i in range(5):
        c = V((-0.10 + 0.035 * i, -0.02 + 0.05 * (i % 2), 0.20 + 0.03 * (i % 3)))
        K.tube("fstem", [(c.x * 0.7, c.y * 0.6, 0.08), c], 0.004, K.mat("fstemm", "#4fae3a", 0.5), e)
        daisy(e, c, 0.032, ("#fff6ea", "#f0402e", "#a86af0")[i % 3])
    return e


def daisy(parent, c, r, colour="#fff6ea"):
    g = K.empty("daisy", c, parent)
    pt = K.mat("petal" + colour[1:], colour, 0.55, sss=0.2)
    for j in range(9):
        a = j * 2 * math.pi / 9
        K.ball("petal", (r * 0.62, r * 0.24, r * 0.09), (0.62 * r * math.cos(a), 0.62 * r * math.sin(a), 0.0), pt, g, seg=12, rot=(0, -0.25, a))
    K.ball("fheart", (r * 0.34, r * 0.34, r * 0.22), (0, 0, 0.1 * r), K.mat("fheart", "#f2b62a", 0.7), g, seg=14)
    return g


def flower():
    """The clue of day ninety-five: one daisy, long stem; origin at the bottom of the stem."""
    e = K.empty("flower", FAR)
    st = K.mat("fstemm", "#4fae3a", 0.5)
    K.tube("flstem", [(0, 0, 0), (0.01, 0, 0.09), (0.0, -0.01, 0.19)], 0.0045, st, e)
    K.ball("flleaf", (0.030, 0.010, 0.004), (0.03, 0, 0.075), st, e, seg=12, rot=(0, -0.5, 0))
    g = daisy(e, (0, -0.012, 0.195), 0.052)
    g.rotation_euler = (0.7, 0, 0)
    return e
