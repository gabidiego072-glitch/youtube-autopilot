"""Real people moving (CMU motion capture, free to use) put on the MakeHuman skeleton, whose bones have the same names."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

D = Path(__file__).parent / "mocap"
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)  # y up -> z up


def rot(a, ax):
    c, s = np.cos(a), np.sin(a)
    o, z = np.ones_like(c), np.zeros_like(c)
    m = {"X": [o, z, z, z, c, -s, z, s, c], "Y": [c, z, s, z, o, z, -s, z, c], "Z": [c, -s, z, s, c, z, z, z, o]}[ax]
    return np.stack(m, -1).reshape(*np.shape(a), 3, 3)


class Clip:
    cache: dict = {}

    def __new__(cls, name):
        if name not in cls.cache:
            cls.cache[name] = o = super().__new__(cls)
            o.load(name)
        return cls.cache[name]

    def load(self, name):
        self.name = name
        L = (D / f"{name}.bvh").read_text().split("\n")
        self.names, self.par, self.off, ch, st = [], [], [], [], []
        i, end = 0, False
        while "MOTION" not in L[i]:
            w = L[i].split()
            if w and w[0] in ("ROOT", "JOINT"):
                self.names.append(w[1])
                self.par.append(st[-1] if st else -1)
                cur = len(self.names) - 1
            elif w and w[0] == "End":
                end = True
                cur = -1
            elif w and w[0] == "{":
                st.append(cur if not end else st[-1])
                end = False
            elif w and w[0] == "}":
                st.pop()
            elif w and w[0] == "OFFSET" and cur >= 0 and len(self.off) < len(self.names):
                self.off.append([float(x) for x in w[1:4]])
            elif w and w[0] == "CHANNELS":
                ch.append(w[2:])
            i += 1
        n = int(L[i + 1].split()[1])
        self.fps = 1 / float(L[i + 2].split()[2])
        M = np.array([[float(x) for x in s.split()] for s in L[i + 3 : i + 3 + n]])
        self.root = M[:, :3] @ C.T
        k, G = 0, []
        for j, c in enumerate(ch):
            v = M[:, k : k + len(c)]
            k += len(c)
            r = np.broadcast_to(np.eye(3), (n, 3, 3))
            for q, nm in enumerate(c):
                if nm.endswith("rotation"):
                    r = r @ rot(np.radians(v[:, q]), nm[0])
            G.append(r if self.par[j] < 0 else G[self.par[j]] @ r)
        self.G = {nm: C @ g @ C.T for nm, g in zip(self.names, G)}  # world rotation, z up
        self.off = np.array(self.off) @ C.T
        self.n = n
        self.dir = {}
        for j, nm in enumerate(self.names):  # which way every bone points when it is at rest
            k = [q for q, p in enumerate(self.par) if p == j and np.linalg.norm(self.off[q]) > 1e-6]
            if k:
                self.dir[nm] = self.off[k[0]] / np.linalg.norm(self.off[k[0]])
        z = np.linalg.norm(self.off[self.names.index("LeftLeg")]) + np.linalg.norm(self.off[self.names.index("LeftFoot")])
        self.leg = z

    LOOPS = {"02_03": (60, 154), "09_01": (3, 91), "09_02": (3, 93), "09_05": (3, 94), "16_35": (21, 117), "35_17": (56, 147), "20_06": (50, 246)}

    def loop(self, t):
        """A run that never ends: the best stride of the clip again and again, blended where it meets itself."""
        a, b = self.LOOPS[self.name]
        n, w = b - a, 14
        x = t * self.fps
        k, x = divmod(x, n)
        adv = self.root[b] - self.root[a]
        adv = np.array([adv[0], adv[1], 0])
        R, p = self.at((a + x) / self.fps)
        if x > n - w and a + x - n >= 0:
            R2, p2 = self.at((a + x - n) / self.fps)
            u = 0.5 * (x - n + w) / w
            q = {}
            for m in R:
                z = R[m] * (1 - u) + R2[m] * u
                U, _, v = np.linalg.svd(z)
                q[m] = U @ v
            R, p = q, p * (1 - u) + (p2 + adv) * u
        elif x < w:
            c = min((b + x) / self.fps, (self.n - 1) / self.fps)
            R2, p2 = self.at(c)
            u = 0.5 * (1 - x / w)
            q = {}
            for m in R:
                z = R[m] * (1 - u) + R2[m] * u
                U, _, v = np.linalg.svd(z)
                q[m] = U @ v
            R, p = q, p * (1 - u) + (p2 - adv) * u
        return R, p + k * adv - np.array([self.root[a][0], self.root[a][1], 0])

    def at(self, t):
        """(rotations by bone, root) at t seconds, between two samples."""
        x = min(max(t * self.fps, 0), self.n - 1.001)
        i, f = int(x), x - int(x)
        R = {}
        for nm, g in self.G.items():
            m = g[i] * (1 - f) + g[i + 1] * f
            u, _, v = np.linalg.svd(m)
            R[nm] = u @ v
        return R, self.root[i] * (1 - f) + self.root[i + 1] * f


def between(a, b):
    """The shortest turn that takes direction a to b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    if c < -0.9999:
        return -np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def axis(v, a):
    v = np.asarray(v, float) / np.linalg.norm(v)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k
