"""Modelling, material and animation helpers of the film3d studio (Dec 22): everything rounded, textured and lit
like a miniature film set. Runs inside Blender."""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from render_engines.core import assets  # noqa: E402

V = Vector


def lin(hexa: str) -> tuple:
    h = hexa.lstrip("#")
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# ---------------------------------------------------------------- materials


def mat(name, colour="#ffffff", rough=0.5, metal=0.0, emit=0.0, coat=0.0, sheen=0.0, sss=0.0, bump=None, alpha=None):
    """Principled material. bump = (noise scale, strength)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    c = (*lin(colour), 1)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = sheen
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.03
    if emit:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = emit
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
    if bump:
        tc, n, bp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
        n.inputs["Scale"].default_value = bump[0]
        n.inputs["Detail"].default_value = 3
        bp.inputs["Strength"].default_value = bump[1]
        bp.inputs["Distance"].default_value = 0.01
        nt.links.new(tc.outputs["Generated"], n.inputs["Vector"])
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def scan(name, asset, size, tint=None, fallback="#a08060", rough=0.6, rotate=0.0, bump=1.0, coat=0.0):
    """A photographed (Poly Haven, CC0) material, box projected; `fallback` if it can't be downloaded."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, fallback, rough, coat=coat)
    assets.scanned(m, asset, size, tint=lin(tint) if tint else None, rotate=rotate, bump=bump)
    return m


def glow(name, colour, strength):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e, o = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    e.inputs["Color"].default_value = (*lin(colour), 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


# ---------------------------------------------------------------- objects


def link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    ob = bpy.data.objects.new(name, None)
    ob.location = loc
    return link(ob, parent)


def smooth(me):
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))


def box(name, size, loc, material, bevel=0.012, parent=None, rot=(0, 0, 0), seg=3):
    """A rounded box: `loc` is its centre."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    b = min(bevel, min(size) * 0.45)
    if b > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=0.6, affect="EDGES")
    bm.to_mesh(me)
    bm.free()
    if b > 0:  # a sharp box stays flat: smooth normals would bend its reflections
        smooth(me)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    ob.location, ob.rotation_euler = loc, rot
    if b > 0:
        ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return link(ob, parent)


def lathe(name, profile, loc, material, parent=None, seg=40, rot=(0, 0, 0), scale=1.0):
    """A turned shape from (radius, z) points."""
    me = bpy.data.meshes.new(name)
    vs, fs = [], []
    n = len(profile)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        vs += [(r * math.cos(a) * scale, r * math.sin(a) * scale, z * scale) for r, z in profile]
    for i in range(seg):
        j = (i + 1) % seg
        fs += [(i * n + k, j * n + k, j * n + k + 1, i * n + k + 1) for k in range(n - 1)]
    me.from_pydata(vs, [], fs)
    me.validate()
    smooth(me)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    ob.location, ob.rotation_euler = loc, rot
    s = ob.modifiers.new("ss", "SUBSURF")
    s.levels = s.render_levels = 1
    return link(ob, parent)


def ball(name, r, loc, material, parent=None, seg=32, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    bm.to_mesh(me)
    bm.free()
    smooth(me)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    ob.location, ob.rotation_euler = loc, rot
    ob.scale = (r, r, r) if isinstance(r, (int, float)) else r
    return link(ob, parent)


def tube(name, pts, r, material, parent=None, radii=None, cyclic=False, res=6, kind="NURBS"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = r, res, 8, True
    sp = cu.splines.new(kind)
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = radii[i] if radii else 1.0
    if kind == "NURBS":
        sp.order_u = min(4, len(pts))
        sp.use_endpoint_u = not cyclic
    sp.use_cyclic_u = cyclic
    cu.materials.append(material)
    return link(bpy.data.objects.new(name, cu), parent)


def clay(name, parts, material, voxel=0.01, smooth_it=8, parent=None, factor=0.5):
    """Union of primitives melted into one smooth sculpted mesh (voxel remesh + smoothing).
    parts: ("ball", centre, (rx, ry, rz)[, euler]) or ("caps", a, b, ra, rb)."""
    vs, fs = [], []

    def shell(rings):
        """Closed surface from rings of points (first and last ring are poles)."""
        o, m = len(vs), len(rings[1])
        vs.append(rings[0])
        for r in rings[1:-1]:
            vs.extend(r)
        vs.append(rings[-1])
        n = len(rings) - 2
        for q in range(m):
            w = (q + 1) % m
            fs.append((o, o + 1 + w, o + 1 + q))
            for i in range(n - 1):
                a0, a1 = o + 1 + i * m, o + 1 + (i + 1) * m
                fs.append((a0 + q, a0 + w, a1 + w, a1 + q))
            e = o + 1 + (n - 1) * m
            fs.append((e + q, e + w, o + 1 + n * m))

    N, H = 28, 7
    for p in parts:
        if p[0] == "ball":
            r = p[2] if not isinstance(p[2], (int, float)) else (p[2],) * 3
            M = Matrix.Translation(p[1]) @ (Euler(p[3]).to_matrix().to_4x4() if len(p) > 3 else Matrix.Identity(4)) @ Matrix.Diagonal((*r, 1))
            a, d, ra, rb, x, y = V((0, 0, 0)), V((0, 0, 1)), 1.0, 1.0, V((1, 0, 0)), V((0, 1, 0))
            b, h = a, 2 * H
        else:
            M, a, b, ra, rb, h = Matrix.Identity(4), V(p[1]), V(p[2]), p[3], p[4], H
            d = (b - a).normalized()
            x = d.orthogonal().normalized()
            y = d.cross(x)
        rings = [M @ (a - d * ra)]
        for c, r, lo in ((a, ra, -1), (b, rb, 0)):
            for i in range(h + 1):
                if (lo == -1 and i == 0) or (lo == 0 and i == h):
                    continue
                t = (lo + i / h) * math.pi / 2
                rings.append([M @ (c + d * (r * math.sin(t)) + (x * math.cos(w) + y * math.sin(w)) * (r * math.cos(t))) for w in [2 * math.pi * q / N for q in range(N)]])
        rings.append(M @ (b + d * rb))
        if p[0] == "ball":  # both halves share the equator ring
            del rings[h + 1]
        shell(rings)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    ob = link(bpy.data.objects.new(name, me))
    r = ob.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size, r.adaptivity = "VOXEL", voxel, 0.0
    s = ob.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = factor, smooth_it
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = new
    bpy.data.meshes.remove(me)
    new.name = name
    smooth(new)
    new.materials.clear()
    new.materials.append(material)
    if parent is not None:
        ob.parent = parent
    return ob


def sheet(name, fn, nu, nv, material, parent=None, thick=0.0, sub=1):
    """A surface from fn(u, v) -> point."""
    vs = [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    w = nu + 1
    fs = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    smooth(me)
    me.materials.append(material)
    ob = link(bpy.data.objects.new(name, me), parent)
    if thick:
        s = ob.modifiers.new("so", "SOLIDIFY")
        s.thickness, s.offset = thick, 0
    if sub:
        s = ob.modifiers.new("ss", "SUBSURF")
        s.levels = s.render_levels = sub
    return ob


def area(name, loc, target, size, energy, colour="#ffffff", shape="DISK", parent=None, spread=180):
    li = bpy.data.lights.new(name, "AREA")
    li.shape, li.size, li.energy, li.color = shape, size, energy, lin(colour)
    li.spread = math.radians(spread)
    ob = link(bpy.data.objects.new(name, li), parent)
    ob.location = loc
    ob.rotation_euler = (V(target) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    return ob


def point(name, loc, energy, colour="#ffb46b", r=0.04, parent=None):
    li = bpy.data.lights.new(name, "POINT")
    li.energy, li.color, li.shadow_soft_size = energy, lin(colour), r
    ob = link(bpy.data.objects.new(name, li), parent)
    ob.location = loc
    ob.visible_camera = False
    return ob


# ---------------------------------------------------------------- easing


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ss(t, a, b):
    """Smooth step from 0 (t<=a) to 1 (t>=b)."""
    x = clamp((t - a) / (b - a)) if b != a else float(t >= a)
    return x * x * x * (x * (6 * x - 15) + 10)


def spring(t, a, dur=0.5, over=1.0):
    """0 -> 1 with a lively overshoot, starting at a."""
    x = max(0.0, (t - a) / dur)
    return 0.0 if x <= 0 else 1 - math.exp(-5.2 * x) * math.cos(6.5 * x * over)


def mix(a, b, x):
    return a.lerp(b, x) if isinstance(a, Vector) else tuple(mix(i, j, x) for i, j in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * x


def keys(t, ks):
    """Value at t from [(time, value), ...] eased between keys."""
    if t <= ks[0][0]:
        return ks[0][1]
    for (ta, a), (tb, b) in zip(ks, ks[1:]):
        if t < tb:
            return mix(a, b, ss(t, ta, tb))
    return ks[-1][1]


def wob(t, seed=0.0, f=0.35):
    """Slow organic wobble in about -1..1."""
    return 0.6 * math.sin(6.283 * f * t + seed * 5.1) + 0.4 * math.sin(6.283 * f * 2.3 * t + seed * 9.7)


# ---------------------------------------------------------------- animation baking


class Bake:
    """Collects one value per frame for any animated property and writes the curves in one go (fast). Frames that
    end a shot hold (constant), so motion blur never smears across a cut."""

    def __init__(self):
        self.d = {}

    def put(self, owner, path, frame, value):
        vals = value if hasattr(value, "__len__") else (value,)
        single = not hasattr(value, "__len__")
        for i, x in enumerate(vals):
            self.d.setdefault((owner, path, -1 if single else i), []).append((frame, float(x)))

    def write(self, cuts=()):
        acts = {}
        cuts = set(cuts)
        for (owner, path, idx), pts in self.d.items():
            if owner not in acts:
                ad = owner.animation_data_create()
                a = bpy.data.actions.new(owner.name + "_act")
                ad.action = a
                acts[owner] = a
            a = acts[owner]
            fc = a.fcurves.new(path, index=max(idx, 0))
            pts.sort()
            fc.keyframe_points.add(len(pts))
            fc.keyframe_points.foreach_set("co", [c for p in pts for c in p])
            for k, p in zip(fc.keyframe_points, pts):
                k.interpolation = "CONSTANT" if p[0] in cuts else "LINEAR"
        for owner, a in acts.items():
            if hasattr(a, "slots") and a.slots:
                owner.animation_data.action_slot = a.slots[0]


__all__ = [n for n in dir() if not n.startswith("__")]
_ = (random, Quaternion)
