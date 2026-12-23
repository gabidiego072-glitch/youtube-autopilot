"""Loads the fighters and moves them with the captured motion."""

from __future__ import annotations

import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

from film3d.batalla.mocap import Clip, axis, between

M4 = Matrix


def load(path, only):
    """{k: Man}; every man is a rig with its clothes."""
    out = {}
    for k in only:
        with bpy.data.libraries.load(f"{path}/man{k}.blend") as (s, d):
            d.collections = [f"man{k}"]
        c = d.collections[0]
        bpy.context.scene.collection.children.link(c)
        out[k] = Man(c)
    return out


class Man:
    def __init__(self, col):
        self.col = col
        self.rig = next(o for o in col.objects if o.type == "ARMATURE")
        self.rig.rotation_mode = "QUATERNION"
        b = self.rig.data.bones
        self.order = [x.name for x in self._sorted(b)]
        self.rest = {x.name: np.array(x.matrix_local.to_3x3()) for x in b}
        self.head = {x.name: np.array(x.head_local) for x in b}
        self.dirs = {x.name: np.array(x.tail_local - x.head_local) for x in b}
        self.par = {x.name: x.parent.name if x.parent else None for x in b}
        self.leg = sum(np.linalg.norm(self.dirs[n]) for n in ("LeftUpLeg", "LeftLeg")) * 0.98
        self.fix = {}
        for q in self.rig.pose.bones:
            q.rotation_mode = "QUATERNION"
        self.last, self.low = {}, {}
        s = "LeftHand"
        self.up = {}
        for side, th in (("Left", "LThumb"), ("Right", "RThumb")):
            h = self.head[side + "Hand"]
            d = self.head[side + "FingerBase"] - h
            d = d / np.linalg.norm(d)
            u = self.head[th] + self.dirs[th] - h
            u = u - d * (u @ d)
            self.up[side] = u / np.linalg.norm(u)
        _ = s

    @staticmethod
    def _sorted(b):
        out = []

        def go(x):
            out.append(x)
            for c in x.children:
                go(c)

        for x in b:
            if not x.parent:
                go(x)
        return out

    def align(self, clip):
        if clip not in self.fix:
            f = {}
            for n in self.order:
                d = clip.dir.get(n)
                f[n] = between(self.dirs[n], d) if d is not None and "Hip" not in n and n not in ("LeftHand", "RightHand") else np.eye(3)
            # hands and feet follow what they hang from
            f["LeftHand"], f["RightHand"] = f["LeftForeArm"], f["RightForeArm"]
            for n in ("LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase"):
                f[n] = np.eye(3)
            self.fix[clip] = f
        return self.fix[clip]

    def places(self, W, hips):
        """Where the joints are, from the turns."""
        P = {}
        for n in self.order:
            p = self.par[n]
            P[n] = hips if p is None else P[p] + W[p] @ self.rest[p].T @ (self.head[n] - self.head[p])
        return P

    def ground(self, clip):
        """How much to lower or lift this man so that his feet touch the ground in this clip."""
        if clip not in self.low:
            self.low[clip] = 0.0
            z = []
            for t in np.linspace(0.1, clip.n / clip.fps - 0.1, 60):
                W, root = self.solve(clip, t)
                P = self.places(W, root)
                for s in ("Left", "Right"):
                    f = s + "Foot"
                    for q in (np.array([0, 0.05, -self.head[f][2]]), np.array([0, -0.17, -self.head[f][2]])):
                        z.append((P[f] + W[f] @ self.rest[f].T @ q)[2])
            self.low[clip] = -float(np.percentile(z, 6))
        return self.low[clip]

    def solve(self, clip, t, extra=None, loop=False, point=None, hold=0.0):
        """World rotation of every bone (relative to the rig) and where the hips are."""
        G, root = clip.loop(t) if loop else clip.at(t)
        F = self.align(clip)
        W = {}
        for n in self.order:
            p = self.par[n]
            if n in G and not any(x in n for x in ("Finger", "Thumb")):
                W[n] = G[n] @ F[n] @ self.rest[n]
            else:
                W[n] = W[p] @ self.rest[p].T @ self.rest[n]
            if extra and n in extra:
                W[n] = extra[n] @ W[n]
            if point and n in point:  # (direction, weight, what is up): a limb put where the scene needs it
                d, w, up = point[n]
                hand = n.endswith("Hand")
                T0 = self.rest[n].T
                a = self.up[n[:-4]] if hand else self.dirs[n]  # hands: the weapon is what points
                R1 = between(W[n] @ T0 @ a, np.asarray(d, float)) @ W[n]
                if up is not None:
                    u0 = (self.head[n[:4] + "Hand"] - self.head[n]) if hand else self.up["Left" if n[0] == "L" else "Right"]
                    dd = np.asarray(d, float) / np.linalg.norm(d)
                    c, q = R1 @ T0 @ u0, np.asarray(up, float)
                    c, q = c - dd * (c @ dd), q - dd * (q @ dd)
                    R1 = axis(dd, math.atan2(np.cross(c, q) @ dd, c @ q)) @ R1
                m = W[n] * (1 - w) + R1 * w
                if w < 1:
                    U, _, v = np.linalg.svd(m)
                    m = U @ v if np.linalg.det(U @ v) > 0 else R1
                W[n] = m
        if hold:
            self.grasp(W, hold)
        return W, root * (self.leg / clip.leg) + np.array([0, 0, self.ground(clip)])

    def fingers(self, W, side):
        for n in self.order:
            if n in (side + "FingerBase", side + "HandFinger1", side[0] + "Thumb"):
                p = self.par[n]
                W[n] = W[p] @ self.rest[p].T @ self.rest[n]

    def grasp(self, W, hold, name="antique_estoc", back=0.115):
        """The left hand on the handle of the sword, under the right one."""
        if not hasattr(self, "_tool"):
            o = self.tool(name)
            b = self.rig.data.bones[o.parent_bone]
            L = np.array(b.matrix_local @ Matrix.Translation((0, b.length, 0)) @ o.matrix_basis)
            u = L[:3, 2] / np.linalg.norm(L[:3, 2])
            self._tool = L[:3, 3] - self.head["RightHand"], u
        off, u = self._tool
        P = self.places(W, np.zeros(3))
        R = W["RightHand"] @ self.rest["RightHand"].T
        u = R @ u
        goal = P["RightHand"] + R @ off - u * back
        mine = off * np.array([-1, 1, 1])
        A, E0, H0 = P["LeftArm"], P["LeftForeArm"], P["LeftHand"]
        a, b = np.linalg.norm(E0 - A), np.linalg.norm(H0 - E0)
        fore = H0 - E0
        h = self.head["LeftFingerBase"] - self.head["LeftHand"]
        for _ in range(5):
            Q = between(self.up["Left"], u)
            c, q = Q @ h, fore - u * (fore @ u)
            c = c - u * (c @ u)
            Q = axis(u, math.atan2(np.cross(c, q) @ u, c @ q)) @ Q
            w = H0 + (goal - Q @ mine - H0) * hold
            d = w - A
            n = np.linalg.norm(d)
            m = min(n, (a + b) * 0.995)
            d = d / n
            w = A + d * m
            x = (a * a - b * b + m * m) / (2 * m)
            pole = E0 - A + np.array([0, 0, -0.12])
            pole = pole - d * (pole @ d)
            e = A + d * x + pole / np.linalg.norm(pole) * math.sqrt(max(0.0, a * a - x * x))
            fore = w - e
        W["LeftArm"] = between(E0 - A, e - A) @ W["LeftArm"]
        W["LeftForeArm"] = between(H0 - E0, fore) @ W["LeftForeArm"]
        W["LeftHand"] = Q @ self.rest["LeftHand"]
        self.fingers(W, "Left")

    def basis(self, W):
        out = {}
        for n in self.order:
            p = self.par[n]
            rel = self.rest[n] if p is None else self.rest[p].T @ self.rest[n]
            w = W[n] if p is None else W[p].T @ W[n]
            out[n] = Matrix((rel.T @ w).tolist()).to_quaternion()
        return out

    def pose(self, clip, t, **k):
        W, root = self.solve(clip, t, **k)
        for n, q in self.basis(W).items():
            self.rig.pose.bones[n].rotation_quaternion = q
        self.rig.pose.bones["Hips"].location = V(self.rest["Hips"].T @ (root - self.head["Hips"] - np.array([root[0], root[1], 0])))
        return W, root

    def key(self, B, f, clip, t, loc=(0, 0, 0), turn=0.0, origin=None, face=None, **k):
        """One frame: the man's root follows the clip from `origin`, placed at loc and turned."""
        W, root = self.solve(clip, t, **k)
        for n, q in self.basis(W).items():
            old = self.last.get(n)
            if old is not None and old.dot(q) < 0:
                q.negate()
            self.last[n] = q.copy()
            B.put(self.rig, f'pose.bones["{n}"].rotation_quaternion', f, q)
        o = np.zeros(3) if origin is None else np.array(origin)
        d = root - np.array([o[0], o[1], 0])
        B.put(self.rig, 'pose.bones["Hips"].location', f, self.rest["Hips"].T @ (d - self.head["Hips"]))
        B.put(self.rig, "location", f, loc)
        B.put(self.rig, "rotation_quaternion", f, Quaternion((0, 0, 1), turn))
        return W, d

    def clone(self, name, dye=None, light=True):
        """Another man with the same clothes (meshes are shared); light: without what is not seen from afar."""
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
        rig = self.rig.copy()
        c.objects.link(rig)
        for o in self.col.objects:
            if o.type != "MESH" or (light and any(x in o.name for x in ("beard", "teeth", "tongue", "eyelash", "rivets", "buckle", "bolts", "breath"))):
                continue
            n = o.copy()
            n.parent = rig
            for m in list(n.modifiers):
                if m.type == "ARMATURE":
                    m.object = rig
                elif light and m.type in ("SUBSURF", "BEVEL"):
                    n.modifiers.remove(m)
            c.objects.link(n)
        out = Man(c)
        out.low = self.low
        if dye:
            out.dye(dye)
        return out

    def dye(self, mat):
        for o in self.col.objects:
            if o.name.startswith(("coat", "skirt")):
                o.material_slots[0].link = "OBJECT"
                o.material_slots[0].material = mat

    def shield(self, mat):
        for o in self.col.objects:
            if o.name.startswith("kite_shield_body"):
                o.material_slots[0].link = "OBJECT"
                o.material_slots[0].material = mat

    def show(self, on):
        self.col.hide_render = not on

    def tool(self, name):
        return next((o for o in self.col.objects if o.name.startswith(name)), None)

    def blade(self, W, d, loc, turn, ends=((0, 0, 0), (0, 0, 1.2)), name="antique_estoc"):
        """Two points of the weapon in the world, for a pose of solve()."""
        o = self.tool(name)
        b = self.rig.data.bones[o.parent_bone]
        L = np.array(b.matrix_local @ Matrix.Translation((0, b.length, 0)) @ o.matrix_basis)
        P = self.places(W, d)
        n = o.parent_bone
        c, s = math.cos(turn), math.sin(turn)
        Z = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        return [np.array(loc) + Z @ (P[n] + W[n] @ self.rest[n].T @ ((L @ np.array([*e, 1]))[:3] - self.head[n])) for e in ends]

    def shapes(self):
        return [o.data.shape_keys for o in self.col.objects if o.type == "MESH" and o.data.shape_keys and "yell" in o.data.shape_keys.key_blocks]


_ = (math, Clip)
