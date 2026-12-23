"""Builds the fighters and saves them, textures packed, in actors.blend (only run when they change; needs the MPFB
add-on with MakeHuman's CC0 system assets and the Poly Haven models of HUM/ph).
blender -b --python make_actors.py -- HUM OUT.blend [only,these]"""

import math
import random
import sys

import bmesh
import bpy
import numpy as np
from bl_ext.user_default.mpfb.services import locationservice as LS
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
from mathutils import Matrix, Quaternion
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

A = sys.argv[sys.argv.index("--") + 1 :]
HUM, OUT = A[0], A[1]
U = LS.LocationService.get_user_data()
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


def lin(h):
    c = [int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c), 1)


# ------------------------------------------------------------------ materials


class N:
    """A small helper to wire shader nodes."""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.b = self.t.nodes["Principled BSDF"]
        self.co = None

    def n(self, kind, **k):
        x = self.t.nodes.new("ShaderNode" + kind)
        for a, v in k.items():
            if a.startswith("i_"):
                x.inputs[a[2:].replace("_", " ")].default_value = v
            else:
                setattr(x, a, v)
        return x

    def l(self, a, b):
        self.t.links.new(a, b)

    def rest(self):
        """Where the point was before the body moved: patterns stay glued to the cloth."""
        if not self.co:
            self.co = self.n("Attribute", attribute_name="rest").outputs["Vector"]
        return self.co

    def img(self, path, size, data=False, blend=0.25):
        mp = self.n("Mapping")
        mp.inputs["Scale"].default_value = (1 / size,) * 3
        self.l(self.rest(), mp.inputs[0])
        i = self.n("TexImage", projection="BOX", projection_blend=blend)
        i.image = bpy.data.images.load(path, check_existing=True)
        if data:
            i.image.colorspace_settings.name = "Non-Color"
        self.l(mp.outputs[0], i.inputs[0])
        return i.outputs[0]

    def noise(self, scale, detail=4, lo=0.0, hi=1.0, a=0.3, b=0.7, vec=None):
        z = self.n("TexNoise", i_Scale=scale, i_Detail=detail)
        self.l(vec or self.rest(), z.inputs["Vector"])
        r = self.n("MapRange", i_From_Min=a, i_From_Max=b, i_To_Min=lo, i_To_Max=hi)
        self.l(z.outputs[0], r.inputs["Value"])
        return r.outputs[0]

    def mix(self, f, a, b, mode="MIX"):
        x = self.n("Mix", data_type="RGBA", blend_type=mode)
        for s, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b)):
            if hasattr(v, "node"):
                self.l(v, s)
            else:
                s.default_value = v
        return x.outputs[2]

    def bump(self, h, dist, strength=1.0, prev=None):
        x = self.n("Bump", i_Distance=dist, i_Strength=strength)
        self.l(h, x.inputs["Height"])
        if prev:
            self.l(prev, x.inputs["Normal"])
        return x.outputs[0]

    def low(self, z0, z1):
        """1 near the feet, 0 above z1: mud climbs from the ground."""
        s = self.n("SeparateXYZ")
        self.l(self.rest(), s.inputs[0])
        r = self.n("MapRange", i_From_Min=z0, i_From_Max=z1, i_To_Min=1.0, i_To_Max=0.0)
        self.l(s.outputs[2], r.inputs["Value"])
        m = self.n("Math", operation="MULTIPLY", use_clamp=True)
        self.l(r.outputs[0], m.inputs[0])
        self.l(self.noise(14, 6, 0.0, 1.6, 0.35, 0.65), m.inputs[1])
        return m.outputs[0]


def rings():
    """One tile of riveted mail, 4 rings in 1: height and holes, drawn once with numpy."""
    n, q = 512, 4  # q rings across the tile
    y, x = np.mgrid[0:n, 0:n] / n * q
    h = np.zeros((n, n))
    for row in range(-2, 2 * q + 3):
        for col in range(-2, q + 3):
            cx, cy = col + 0.5 * (row % 2), row * 0.5
            dx, dy = x - cx, (y - cy) / 0.86
            r = np.hypot(dx, dy)
            t = np.clip(1 - ((r - 0.43) / 0.115) ** 2, 0, None) ** 0.5
            lean = 0.55 + 0.42 * dy * (1 if row % 2 else -1)  # every row leans the other way
            h = np.maximum(h, np.where(t > 0, lean * 0.6 + 0.4 * t, 0))
    im = bpy.data.images.new("rings", n, n, float_buffer=False, is_data=True)
    im.pixels.foreach_set(np.repeat(h[..., None], 4, 2).astype("f").reshape(-1) * 1.0)
    im.pack()
    return im


RINGS = rings()
PH = HUM + "/ph/"


def tex(a, k):
    import glob

    f = [x for x in glob.glob(f"{PH}{a}/textures/*") if f"_{k}_" in x or (k == "diff" and ("_albedo_" in x or "_col_" in x or "_diffuse_" in x))]
    return f[0]


def m_mail(name, rust):
    s = N(name)
    mp = s.n("Mapping")
    mp.inputs["Scale"].default_value = (1 / 0.028,) * 3
    s.l(s.rest(), mp.inputs[0])
    i = s.n("TexImage", projection="BOX", projection_blend=0.15)
    i.image = RINGS
    s.l(mp.outputs[0], i.inputs[0])
    h = i.outputs[0]
    c = s.mix(s.noise(9, 6, 0, rust, 0.42, 0.62), lin("#8b8d90"), lin("#5a3a22"))
    c = s.mix(s.low(0.0, 0.7), c, lin("#2a2016"))
    gate = s.n("MapRange", i_From_Min=0.05, i_From_Max=0.55)
    s.l(h, gate.inputs["Value"])
    c = s.mix(gate.outputs[0], lin("#0a0908"), c)
    s.l(c, s.b.inputs["Base Color"])
    s.l(gate.outputs[0], s.b.inputs["Metallic"])
    s.l(s.noise(30, 3, 0.28, 0.55), s.b.inputs["Roughness"])
    s.l(s.bump(h, 0.0028), s.b.inputs["Normal"])
    return s.m


def m_cloth(name, colour, tx="rough_linen", size=0.35, mud=(0.0, 0.75), wear=0.5, second=None):
    s = N(name)
    d = s.img(tex(tx, "diff"), size)
    bw = s.n("RGBToBW")
    s.l(d, bw.inputs[0])
    k = s.n("MapRange", i_From_Min=0.15, i_From_Max=0.6, i_To_Min=0.55, i_To_Max=1.25)
    s.l(bw.outputs[0], k.inputs["Value"])
    base = lin(colour)
    if second:  # halves of two colours, as they were worn
        sx = s.n("SeparateXYZ")
        s.l(s.rest(), sx.inputs[0])
        g = s.n("Math", operation="GREATER_THAN")
        s.l(sx.outputs[0], g.inputs[0])
        g.inputs[1].default_value = 0.0
        base = s.mix(g.outputs[0], lin(colour), lin(second))
    c = s.mix(1.0, base, k.outputs[0], "MULTIPLY")
    c = s.mix(s.noise(7, 8, 0, wear, 0.45, 0.75), c, lin("#5b4c3a"))
    c = s.mix(s.low(*mud), c, lin("#1d140c"))
    s.l(c, s.b.inputs["Base Color"])
    s.l(s.noise(12, 4, 0.7, 0.95), s.b.inputs["Roughness"])
    s.b.inputs["Sheen Weight"].default_value = 0.25
    s.l(s.bump(s.noise(9, 3), 0.012, 0.7, s.bump(d, 0.0012)), s.b.inputs["Normal"])
    return s.m


def m_leather(name, colour, mud=(0.0, 0.5)):
    s = N(name)
    d = s.img(tex("brown_leather", "diff"), 0.3)
    c = s.mix(0.75, d, lin(colour), "MULTIPLY")
    c = s.mix(0.45, c, lin(colour))
    c = s.mix(s.low(*mud), c, lin("#1d140c"))
    s.l(c, s.b.inputs["Base Color"])
    s.l(s.noise(18, 5, 0.35, 0.7), s.b.inputs["Roughness"])
    s.l(s.bump(s.noise(14, 4), 0.008, 0.6, s.bump(d, 0.002)), s.b.inputs["Normal"])
    return s.m


def m_steel(name, rust=0.4, dark=False):
    s = N(name)
    c = s.mix(s.noise(16, 9, 0, rust, 0.5, 0.68), lin("#6d6f73" if dark else "#a3a5a8"), lin("#4a2d18"))
    c = s.mix(s.noise(60, 4, 0, 0.35), c, lin("#3c3d40"))
    s.l(c, s.b.inputs["Base Color"])
    mt = s.noise(16, 9, 1.0, 1 - rust, 0.5, 0.68)
    s.l(mt, s.b.inputs["Metallic"])
    s.l(s.noise(26, 7, 0.24, 0.55), s.b.inputs["Roughness"])
    # dents of a hammer and scratches of a life
    v = s.n("TexVoronoi", feature="SMOOTH_F1", i_Scale=48.0)
    s.l(s.rest(), v.inputs["Vector"])
    s.l(s.bump(s.noise(90, 6), 0.0008, 0.6, s.bump(v.outputs[0], 0.0035, 0.5)), s.b.inputs["Normal"])
    return s.m


def m_skin(name, folder, dirt):
    import glob

    s = N(name)
    i = s.n("TexImage")
    i.image = bpy.data.images.load(sorted(glob.glob(f"{U}/skins/{folder}/*diffuse*"))[0], check_existing=True)
    uv = s.n("UVMap")
    s.l(uv.outputs[0], i.inputs[0])
    c = s.mix(s.noise(3.5, 3, 0, 0.35), i.outputs[0], lin("#b0563f"), "SOFT_LIGHT")
    red = s.noise(28, 5, 0, 0.22, 0.45, 0.7)
    c = s.mix(red, c, lin("#a8503c"))
    c = s.mix(s.noise(11, 9, 0, dirt, 0.46, 0.68), c, lin("#2c2017"))
    s.l(c, s.b.inputs["Base Color"])
    s.b.inputs["Subsurface Weight"].default_value = 0.35
    s.b.inputs["Subsurface Radius"].default_value = (1.0, 0.32, 0.14)
    s.b.inputs["Subsurface Scale"].default_value = 0.006
    s.l(s.noise(22, 6, 0.30, 0.55), s.b.inputs["Roughness"])
    s.b.inputs["Specular IOR Level"].default_value = 0.55
    pores = s.n("TexVoronoi", feature="F1", i_Scale=620.0)
    s.l(s.rest(), pores.inputs["Vector"])
    bw = s.n("RGBToBW")
    s.l(i.outputs[0], bw.inputs[0])
    b = s.bump(bw.outputs[0], 0.0028, 0.8)
    b = s.bump(pores.outputs[0], 0.0006, 0.55, b)
    b = s.bump(s.noise(150, 4), 0.0007, 0.5, b)
    s.l(b, s.b.inputs["Normal"])
    return s.m


def m_hair(name, colour):
    s = N(name)
    a = s.n("Attribute", attribute_name="tone")
    s.l(s.mix(a.outputs["Fac"], lin(colour[0]), lin(colour[1])), s.b.inputs["Base Color"])
    s.b.inputs["Roughness"].default_value = 0.42
    s.b.inputs["Anisotropic"].default_value = 0.5
    return s.m


def m_flat(name, c, rough, coat=0.0, trans=0.0):
    s = N(name)
    s.b.inputs["Base Color"].default_value = lin(c)
    s.b.inputs["Roughness"].default_value = rough
    s.b.inputs["Coat Weight"].default_value = coat
    s.b.inputs["Transmission Weight"].default_value = trans
    return s.m


# ------------------------------------------------------------------ garments


def smooth(co, nb, k, lam=0.5, hold=None):
    for _ in range(k):
        m = np.array([co[x].mean(0) if len(x) else c for x, c in zip(nb, co)])
        d = lam * (m - co)
        if hold is not None:
            d[hold] = 0
        co = co + d
    return co


class Man:
    def __init__(self, k, skin, macro, race="caucasian"):
        self.k, self.rng = k, random.Random(k)
        m = T.get_default_macro_info_dict()
        m.update(gender=1.0, proportions=0.6, **macro)
        m["race"] = {q: float(q == race) for q in ("asian", "caucasian", "african")}
        b = H.create_human(mask_helpers=False, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=0.1, macro_detail_dict=m)
        for q, v in (("nose/nose-scale-horiz-incr", 0.4), ("head/head-age-incr", 0.4), ("cheek/l-cheek-bones-incr", 0.5), ("cheek/r-cheek-bones-incr", 0.5)):
            try:
                T.load_target(b, T.target_full_path(q.split("/")[1]), weight=v * self.rng.uniform(0.2, 1.4))
            except Exception as e:
                print("target", q, str(e)[:80])
        self.b = b
        T.bake_targets(b)
        self.rig = H.add_builtin_rig(b, "cmu_mb")
        self.col = bpy.data.collections.new(f"man{k}")
        bpy.context.scene.collection.children.link(self.col)
        self.extra = []
        for t, f in (("Eyes", "eyes/high-poly/high-poly.mhclo"), ("Eyebrows", f"eyebrows/eyebrow0{(1, 2, 6, 9)[k % 4]:02d}/eyebrow0{(1, 2, 6, 9)[k % 4]:02d}.mhclo"), ("Eyelashes", "eyelashes/eyelashes02/eyelashes02.mhclo"), ("Teeth", "teeth/teeth_base/teeth_base.mhclo"), ("Tongue", "tongue/tongue01/tongue01.mhclo")):
            before = set(bpy.data.objects)
            H.add_mhclo_asset(f"{U}/{f}", b, asset_type=t, subdiv_levels=0)
            self.extra += [o for o in set(bpy.data.objects) - before]
        me = b.data
        self.co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", self.co)
        self.co = self.co.reshape(-1, 3)
        self.g = {}
        names = {g.index: g.name for g in b.vertex_groups}
        self.w = [[] for _ in me.vertices]
        bones = set(self.rig.data.bones.keys())
        for v in me.vertices:
            for x in v.groups:
                n = names[x.group]
                self.g.setdefault(n, set()).add(v.index)
                if n in bones and x.weight > 0.001:
                    self.w[v.index].append((n, x.weight))
        self.skinname = skin
        self.top = self.co[list(self.g["body"]), 2].max()
        self.bone = {x.name: (np.array(self.rig.matrix_world @ x.head_local), np.array(self.rig.matrix_world @ x.tail_local)) for x in self.rig.data.bones}

    # ---- pieces cut from the body, a little bigger
    def piece(self, name, verts, mat, out=0.01, sm=6, cond=None, drop=0.0, thick=0.0):
        me = self.b.data
        ok = np.zeros(len(me.vertices), bool)
        ok[[i for i in verts if cond is None or cond(self.co[i])]] = True
        fs = [p.vertices[:] for p in me.polygons if all(ok[i] for i in p.vertices)]
        use = sorted({i for f in fs for i in f})
        ix = {v: i for i, v in enumerate(use)}
        co = self.co[use]
        nb = [set() for _ in use]
        for f in fs:
            for a, c in zip(f, (*f[1:], f[0])):
                nb[ix[a]].add(ix[c])
                nb[ix[c]].add(ix[a])
        nb = [np.array(sorted(x), int) for x in nb]
        co = smooth(co, nb, sm)
        nm = np.zeros_like(co)
        for f in fs:
            q = [ix[i] for i in f]
            n = np.cross(co[q[1]] - co[q[0]], co[q[-1]] - co[q[0]])
            nm[q] += n
        nm /= np.linalg.norm(nm, axis=1)[:, None] + 1e-9
        co = co + nm * out
        if drop:
            co[:, 2] -= drop
        o = self.mesh(name, co, [[ix[i] for i in f] for f in fs], mat, [self.w[i] for i in use])
        if thick:
            s = o.modifiers.new("thick", "SOLIDIFY")
            s.thickness, s.offset = thick, 1.0
        return o

    def mesh(self, name, co, fs, mat, w, sub=0, attrs=None, bone=None):
        me = bpy.data.meshes.new(f"{name}{self.k}")
        me.from_pydata([tuple(c) for c in co], [], fs)
        me.materials.append(mat)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        if name not in ("hair", "beard"):
            a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
            a.data.foreach_set("vector", np.asarray(co, "f").reshape(-1))
        for n, v in (attrs or {}).items():
            me.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, "f"))
        o = bpy.data.objects.new(f"{name}{self.k}", me)
        self.col.objects.link(o)
        o.parent = self.rig
        vg = {}
        for i in range(len(co)):
            for n, x in [(bone, 1.0)] if bone else w[i]:
                if n not in vg:
                    vg[n] = o.vertex_groups.new(name=n)
                vg[n].add([i], x, "REPLACE")
        m = o.modifiers.new("arm", "ARMATURE")
        m.object = self.rig
        if sub:
            s = o.modifiers.new("sub", "SUBSURF")
            s.levels, s.render_levels = 0, sub
        return o

    def near(self, pts, only=None):
        """Weights of the closest body points."""
        idx = [i for i in (only or self.g["body"]) if self.w[i]]
        kd = KDTree(len(idx))
        for j, i in enumerate(idx):
            kd.insert(self.co[i], j)
        kd.balance()
        out = []
        for p in pts:
            acc = {}
            for _c, j, d in kd.find_n(V(p), 4):
                for n, x in self.w[idx[j]]:
                    acc[n] = acc.get(n, 0) + x / (d + 1e-3)
            s = sum(acc.values())
            out.append([(n, x / s) for n, x in acc.items() if x / s > 0.01])
        return out

    # ---- the head
    def head(self, skin, coif, helm, hair, beard, steel):
        b, co = self.b, self.co
        body = self.g["body"]
        hb = self.bone["Head"][0]
        ears = self.g["ears"]
        chin = co[list(self.g["lips"]), 2].min() - 0.045
        neck_z = self.bone["Neck"][0][2] - 0.02
        face = self.mesh_head(skin, neck_z, bool(coif))
        self.lipz = co[list(self.g["lips"]), 2].mean()
        eye = co[list(self.g["helper-l-eye"])].mean(0)
        self.eye = eye
        cx, cy = 0.0, (co[list(self.g["scalp"]), 1].min() + co[list(self.g["scalp"]), 1].max()) / 2 + 0.005
        bt = BVHTree.FromPolygons([V(c) for c in co], [p.vertices[:] for p in b.data.polygons if all(i in body and i not in ears for i in p.vertices)])
        front = eye[1]
        if coif:  # mail round the head and over the shoulders
            nph, zs = 72, np.linspace(neck_z - 0.075, self.top + 0.004, 40)
            P = np.zeros((len(zs), nph, 3))
            R = np.full((len(zs), nph), np.nan)
            for i, z in enumerate(zs):
                for j in range(nph):
                    a = 2 * math.pi * j / nph
                    d = V((math.cos(a), math.sin(a), 0))
                    hit = bt.ray_cast(V((cx, cy, min(z, self.top - 0.012))) + d * 0.45, -d, 0.44)
                    R[i, j] = 0.45 - hit[3] if hit[0] else np.nan
                g = R[i]
                ok = ~np.isnan(g)
                if ok.any():
                    R[i] = np.interp(np.arange(nph), np.flatnonzero(ok), g[ok], period=nph)
                else:
                    R[i] = R[i - 1]
            k0 = np.searchsorted(zs, neck_z + 0.045)
            for i in range(len(zs)):  # arms are not shoulders; the neck is covered by hanging cloth
                R[i] = np.minimum(R[i], 0.20)
            for i in range(k0, 0, -1):
                R[i - 1] = np.maximum(np.minimum(R[i - 1], R[i] + 0.022), R[i] + 0.0035)
            under = np.searchsorted(zs, chin)
            for i in range(under - 1, k0 - 1, -1):
                R[i] = np.maximum(R[i], R[i + 1] - 0.0075)
            t = (zs - (self.top - 0.055)) / 0.06
            R *= np.where(t > 0, np.sqrt(np.clip(1 - t**2, 0.0004, 1)), 1)[:, None] ** 0.35
            for _ in range(3):
                R = 0.5 * R + 0.125 * (np.roll(R, 1, 1) + np.roll(R, -1, 1)) + 0.125 * (np.vstack([R[:1], R[:-1]]) + np.vstack([R[1:], R[-1:]]))
            R += 0.0085 + 0.046 * np.clip((neck_z + 0.02 - zs) / 0.06, 0, 1)[:, None]
            pts, keep = [], []
            for i, z in enumerate(zs):
                for j in range(nph):
                    a = 2 * math.pi * j / nph
                    fold = 0.0035 * math.sin(9 * a + 3 * i / 8) * max(0, 1 - i / k0) if i < k0 else 0
                    P[i, j] = (cx + (R[i, j] + fold) * math.cos(a), cy + (R[i, j] + fold) * math.sin(a), z)
                    x, zz = P[i, j, 0] / 0.066, (z - (eye[2] - 0.030)) / 0.083
                    keep.append(not (P[i, j, 1] < cy - 0.02 and x * x + zz * zz < 1.0))
            pts = P.reshape(-1, 3)
            fs = []
            for i in range(len(zs) - 1):
                for j in range(nph):
                    q = [i * nph + j, i * nph + (j + 1) % nph, (i + 1) * nph + (j + 1) % nph, (i + 1) * nph + j]
                    if all(keep[x] for x in q):
                        fs.append(q)
            use = sorted({i for f in fs for i in f})
            ix = {v: i for i, v in enumerate(use)}
            o = self.mesh("coif", pts[use], [[ix[i] for i in f] for f in fs], coif, self.near(pts[use], [i for i in body if i not in ears]), sub=1)
            s = o.modifiers.new("thick", "SOLIDIFY")
            s.thickness, s.offset = 0.005, 1.0
        self.R0 = 0.092
        hx = max(abs(co[i][0]) for i in body if co[i][2] > eye[2] + 0.03 and i not in ears) + (0.020 if coif else 0.012)
        yb, yf = max(co[i][1] for i in body if co[i][2] > eye[2]), min(co[i][1] for i in body if co[i][2] > eye[2] + 0.035)
        hy = (yb - yf) / 2 + (0.020 if coif else 0.012)
        c = np.array([0, (yb + yf) / 2, 0])
        if helm:
            self.helm(helm, hx, hy, c, eye, steel)
        if hair:
            self.strands("hair", hair, 5200, lambda p, i: i in self.g["scalp"] and p[2] > eye[2] - 0.03, 0.075, 0.0009)
        if beard:
            lips = self.g["lips"]
            zt = self.lipz + 0.022
            self.strands("beard", beard[0], beard[1], lambda p, i: i not in lips and i not in ears and p[1] < cy - 0.015 and chin - 0.012 < p[2] < zt + max(0, abs(p[0]) - 0.022) * 1.1 and p[1] < cy + 0.01 - 0.0 * p[2] and not (abs(p[0]) < 0.018 and p[2] > self.lipz + 0.019), beard[2], 0.00025)
        _ = face, front, hb
        return self

    def mesh_head(self, skin, neck_z, noears):
        """Face and neck keep the real topology and carry the expressions."""
        me = self.b.data
        body = self.g["body"]
        ok = {i for i in body if self.co[i][2] > neck_z - 0.05 and abs(self.co[i][0]) < 0.13}
        if noears:  # they are under the mail
            ok -= self.g["ears"]
        ps = [p for p in me.polygons if all(i in ok for i in p.vertices)]
        use = sorted({i for p in ps for i in p.vertices})
        ix = {v: i for i, v in enumerate(use)}
        o = self.mesh("face", self.co[use], [[ix[i] for i in p.vertices] for p in ps], skin, [self.w[i] for i in use], sub=2)
        uv = o.data.uv_layers.new(name="UVMap")
        src = me.uv_layers[0].data
        k = 0
        for p in ps:
            for li in p.loop_indices:
                uv.data[k].uv = src[li].uv
                k += 1
        self.expr = {}
        o.shape_key_add(name="Basis")
        for name, ts in EXPR.items():
            d = np.zeros_like(self.co)
            for t, w in ts:
                d += w * self.target(t)
            self.expr[name] = d
            sk = o.shape_key_add(name=name, from_mix=False)
            sk.data.foreach_set("co", (self.co[use] + d[use]).reshape(-1))
        o.modifiers.move(1, 0) if False else None
        self.face = o
        return o

    def target(self, name):
        import gzip

        d = np.zeros_like(self.co)
        p = f"{HUM}/mpfb2/src/mpfb/data/targets/expression/units/caucasian/{name}.target.gz"
        for ln in gzip.open(p, "rt"):
            q = ln.split()
            if len(q) == 4 and not ln.startswith("#"):
                x, y, z = map(float, q[1:])
                d[int(q[0])] = (x * 0.1, -z * 0.1, y * 0.1)
        return d

    def strands(self, name, mat, n, where, length, r):
        """Hair, one by one: thin ribbons that grow from the skin and fall."""
        me, rng = self.b.data, self.rng
        body = self.g["body"]
        tri = []
        for p in me.polygons:
            v = p.vertices
            if all(i in body for i in v) and all(where(self.co[i], i) for i in v):
                tri.append((v[0], v[1], v[2]))
                if len(v) > 3:
                    tri.append((v[0], v[2], v[3]))
        ar = np.array([np.linalg.norm(np.cross(self.co[b] - self.co[a], self.co[c] - self.co[a])) for a, b, c in tri])
        pick = rng.choices(range(len(tri)), weights=ar, k=n)
        co, fs, w, tone, dl = [], [], [], [], {e: [] for e in ("yell",)}
        for q in pick:
            a, b, c = tri[q]
            u, v = sorted((rng.random(), rng.random()))
            p = self.co[a] * u + self.co[b] * (v - u) + self.co[c] * (1 - v)
            nn = np.cross(self.co[b] - self.co[a], self.co[c] - self.co[a])
            nn /= np.linalg.norm(nn) + 1e-12
            ln = length * rng.uniform(0.45, 1.1) * (0.35 + 0.65 * min(1, max(0, (self.lipz + 0.03 - p[2]) / 0.05)) if name == "beard" else 1)
            d = nn * (0.42 if name == "beard" else 0.55) + np.array([rng.gauss(0, 0.26) + 0.4 * np.sign(p[0]) * (name == "hair"), rng.gauss(0, 0.3), -0.75])
            side = np.cross(d, nn)
            side = side / (np.linalg.norm(side) + 1e-9) * r
            k0, seg = len(co), 3
            pos, vel = p.copy(), d / np.linalg.norm(d)
            curl = np.array([rng.gauss(0, 0.5), rng.gauss(0, 0.5), rng.gauss(0, 0.3)])
            for s in range(seg + 1):
                t = s / seg
                co += [pos - side * (1 - t * 0.85), pos + side * (1 - t * 0.85)]
                vel = vel + (np.array([0, 0, -0.35]) + curl * 0.5) / seg
                vel /= np.linalg.norm(vel)
                pos = pos + vel * ln / seg
                w += [[(n, round(x * 16) / 16) for n, x in self.w[a] if x > 0.04]] * 2
                tone += [0.0] * 2
                for e, dd in ((e, self.expr[e]) for e in dl):
                    dl[e] += [dd[a] * u + dd[b] * (v - u) + dd[c] * (1 - v)] * 2
            tn = rng.random()
            tone[-2 * (seg + 1) :] = [tn] * (2 * (seg + 1))
            fs += [(k0 + 2 * s, k0 + 2 * s + 1, k0 + 2 * s + 3, k0 + 2 * s + 2) for s in range(seg)]
        q = 2.0**-14  # few digits: the file packs much better
        co = np.round(np.array(co) / q) * q
        o = self.mesh(name, co, fs, mat, w, attrs={"tone": np.round(np.array(tone) * 16) / 16})
        o.shape_key_add(name="Basis")
        for e, d in dl.items():
            sk = o.shape_key_add(name=e, from_mix=False)
            sk.data.foreach_set("co", (np.round((np.array(co) + np.array(d)) / q) * q).reshape(-1))
        return o

    def helm(self, kind, hx, hy, c, eye, steel):
        nph = 64
        rim = eye[2] + 0.026
        top = self.top + (0.055 if kind == "nasal" else 0.032)
        prof = []
        if kind in ("nasal", "kettle"):
            for i in range(15):
                t = i / 14
                r = math.cos(t * math.pi / 2) ** (0.72 if kind == "nasal" else 0.55)
                prof.append((max(r, 0.004), rim + (top - rim) * (t**0.92 if kind == "nasal" else math.sin(t * math.pi / 2))))
        if kind == "kettle":
            prof = [(1.62, rim - 0.022), (1.42, rim - 0.008), (1.2, rim + 0.001), (1.06, rim + 0.002)] + prof
        if kind == "great":  # a barrel: nobody has a face inside
            z0 = eye[2] - 0.155
            prof = [(1.10, z0), (1.12, z0 + 0.05), (1.14, eye[2] - 0.02), (1.14, eye[2] + 0.02), (1.10, eye[2] + 0.07), (1.02, self.top + 0.012), (0.80, self.top + 0.030), (0.4, self.top + 0.038), (0.004, self.top + 0.040)]
        co, fs = [], []
        for r, z in prof:
            for j in range(nph):
                a = 2 * math.pi * j / nph
                p = 1.0
                if kind == "great":
                    p = 1 + 0.10 * max(0, -math.sin(a)) ** 6  # a ridge down the front
                co.append((c[0] + hx * r * p * math.cos(a), c[1] + hy * r * p * math.sin(a), z))
        for i in range(len(prof) - 1):
            for j in range(nph):
                q = [i * nph + j, i * nph + (j + 1) % nph, (i + 1) * nph + (j + 1) % nph, (i + 1) * nph + j]
                fs.append(q)
        o = self.mesh("helm", co, fs, steel, None, bone="Head")
        s = o.modifiers.new("thick", "SOLIDIFY")
        s.thickness, s.offset = 0.0028, 0.0
        bv = o.modifiers.new("bev", "BEVEL")
        bv.width, bv.segments = 0.0012, 2
        # bands and rivets
        zb, rb = ([rim + 0.012], [1.015]) if kind != "great" else ([eye[2] - 0.028, eye[2] + 0.028], [1.15, 1.15])
        for z, r in zip(zb, rb):
            h = 0.013
            cc, ff = [], []
            for zz in (z - h, z + h):
                for j in range(nph):
                    a = 2 * math.pi * j / nph
                    p = 1 + 0.10 * max(0, -math.sin(a)) ** 6 if kind == "great" else 1
                    cc.append((c[0] + (hx * r * p + 0.003) * math.cos(a), c[1] + (hy * r * p + 0.003) * math.sin(a), zz))
            ff = [(j, (j + 1) % nph, nph + (j + 1) % nph, nph + j) for j in range(nph)]
            b = self.mesh("band", cc, ff, STEEL2, None, bone="Head")
            s = b.modifiers.new("thick", "SOLIDIFY")
            s.thickness, s.offset = 0.003, 1.0
            bm = bmesh.new()
            for j in range(18):
                a = 2 * math.pi * (j + 0.5) / 18
                p = 1 + 0.10 * max(0, -math.sin(a)) ** 6 if kind == "great" else 1
                bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.0042, matrix=Matrix.Translation((c[0] + (hx * r * p + 0.006) * math.cos(a), c[1] + (hy * r * p + 0.006) * math.sin(a), z)))
            self.solid("rivets", bm, STEEL2, "Head")
        if kind == "nasal":
            f = c[1] - hy
            bm = bmesh.new()
            pts = [(rim + 0.03, 0.017, -0.004), (rim, 0.016, -0.007), (rim - 0.025, 0.012, -0.018), (rim - 0.052, 0.0135, -0.026), (rim - 0.066, 0.011, -0.027)]
            vs = [[bm.verts.new((x, f + y - 0.004 * (x == 0), z)) for x in (-w, 0, w)] for z, w, y in pts]
            for i in range(len(vs) - 1):
                for j in range(2):
                    bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
            n = self.solid("nasal", bm, STEEL2, "Head")
            n.data.polygons.foreach_set("use_smooth", [False] * len(n.data.polygons))
            s = n.modifiers.new("thick", "SOLIDIFY")
            s.thickness, s.offset = 0.004, 1.0
            bv = n.modifiers.new("bev", "BEVEL")
            bv.width, bv.segments = 0.001, 2
            for a0 in (0, math.pi / 2):  # two ribs that cross on top
                cc, ff = [], []
                for i in range(33):
                    t = -1 + 2 * i / 32
                    zz = rim + 0.012 + (top - rim - 0.010) * (1 - abs(t) ** 2.2)
                    r = math.cos((1 - abs(t) ** 2.2) ** (1 / 0.92) * math.pi / 2) ** 0.72 if abs(t) < 1 else 1
                    r = r * math.copysign(1, t)
                    for w in (-0.008, 0.008):
                        dx, dy = math.cos(a0), math.sin(a0)
                        cc.append((c[0] + (hx * r + 0.002 * np.sign(r)) * dx - w * dy, c[1] + (hy * r + 0.002 * np.sign(r)) * dy + w * dx, zz + 0.002))
                ff = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(32)]
                b = self.mesh("rib", cc, ff, STEEL2, None, bone="Head")
                s = b.modifiers.new("thick", "SOLIDIFY")
                s.thickness, s.offset = 0.003, 0.0
        if kind == "great":
            f = c[1] - hy * 1.14
            for k in (-1, 1):  # the sights, and breaths
                bm = bmesh.new()
                self.slot(bm, k * 0.040, f, eye[2], 0.052, 0.0085, hx, hy, c)
                self.solid("slot", bm, BLACK, "Head")
                bm = bmesh.new()
                for i in range(4):
                    for j in range(3):
                        self.slot(bm, k * (0.022 + 0.016 * j), f, eye[2] - 0.055 - 0.018 * i, 0.006, 0.006, hx, hy, c)
                self.solid("breath", bm, BLACK, "Head")
            bm = bmesh.new()
            for i in range(14):
                z0, z1 = eye[2] + 0.10 - 0.018 * i, eye[2] + 0.10 - 0.018 * (i + 1)
                vs = [bm.verts.new((x, f - 0.10 * hy - 0.0035, z)) for x, z in ((-0.009, z0), (0.009, z0), (0.009, z1), (-0.009, z1))]
                bm.faces.new(vs)
            n = self.solid("ridge", bm, STEEL2, "Head")
            s = n.modifiers.new("thick", "SOLIDIFY")
            s.thickness, s.offset = 0.004, 0.0

    def slot(self, bm, x, f, z, w, h, hx, hy, c):
        vs = []
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            xx = x + sx * w / 2
            a = math.acos(max(-1, min(1, xx / (hx * 1.14))))
            p = 1 + 0.10 * math.sin(a) ** 6
            vs.append(bm.verts.new((hx * 1.14 * p * math.cos(a), c[1] - hy * 1.14 * p * math.sin(a) - 0.0032, z + sz * h / 2)))
        bm.faces.new(vs)

    def solid(self, name, bm, mat, bone):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        co = np.array([v.co[:] for v in me.vertices])
        return self.mesh(name, co, [p.vertices[:] for p in me.polygons], mat, None, bone=bone)

    # ---- the body
    def dress(self, mail, surcoat, legs, boots, gloves, belt, sleeves=None):
        co, g = self.co, self.g
        ti, body = g["helper-tights"], g["body"]
        hip = self.bone["LeftUpLeg"][0][2]
        knee = self.bone["LeftLeg"][0][2]
        wr = self.bone["LeftHand"][0]
        el = self.bone["LeftForeArm"][0]
        ux = wr - el
        ln = np.linalg.norm(ux)
        ux = ux / ln

        def arm(p):  # how far down the forearm
            q = np.array([abs(p[0]), p[1], p[2]])
            return (q - el) @ ux / ln

        sh = abs(self.bone["LeftArm"][0][0])
        self.piece("sleeves", ti, sleeves or mail, 0.016, 3, lambda p: p[2] > hip - 0.02 and arm(p) < 0.93 and abs(p[0]) > sh - 0.055).modifiers.new("sub", "SUBSURF").render_levels = 1
        self.piece("legs", ti, legs, 0.010, 4, lambda p: p[2] < hip + 0.12 and abs(p[0]) < 0.40)
        self.piece("coat", ti, surcoat, 0.030, 5, lambda p: p[2] > hip + 0.02 and abs(p[0]) < sh - 0.005 + 0.0 * p[1], thick=0.004).modifiers.new("sub", "SUBSURF").render_levels = 1
        self.boots(boots, knee - 0.14)
        gl = self.piece("gloves", body, gloves, 0.0042, 1, lambda p: arm(p) > 0.62 and abs(p[0]) > sh, thick=0.0015)
        self.fists(gl)
        # waist: what every skirt hangs from
        bt = BVHTree.FromPolygons([V(c) for c in co], [p.vertices[:] for p in self.b.data.polygons if all(i in ti and abs(co[i][0]) < 0.25 for i in p.vertices)])
        zw = hip + 0.085
        cy = co[[i for i in ti if abs(co[i][2] - zw) < 0.05 and abs(co[i][0]) < 0.2], 1]
        cy = (cy.min() + cy.max()) / 2

        def ring(z, nph=96):
            R = []
            for j in range(nph):
                a = 2 * math.pi * j / nph
                d = V((math.cos(a), math.sin(a), 0))
                h = bt.ray_cast(V((0, cy, z)) + d * 0.6, -d, 0.6)
                R.append(0.6 - h[3] if h[0] else np.nan)
            R = np.array(R)
            ok = ~np.isnan(R)
            return np.interp(np.arange(nph), np.flatnonzero(ok), R[ok], period=nph)

        nph = 96
        for name, mat, extra, hem, folds in (("skirt", surcoat, 0.040, knee - 0.02, 1.0), ("mailskirt", mail, 0.020, knee + 0.10, 0.35)):
            zs = np.linspace(zw + 0.02, hem, 20)
            R = ring(zs[0]) + extra
            pts = []
            hipR = max(ring(z).max() for z in np.linspace(hip - 0.05, zw, 6))
            for i, z in enumerate(zs):
                t = i / (len(zs) - 1)
                Rz = ring(max(z, hip - 0.06)) + extra
                R = np.maximum(R + 0.0008, Rz) if i else R
                R = R + (0.0042 if name == "skirt" else 0.002)
                for j in range(nph):
                    a = 2 * math.pi * j / nph
                    w = folds * (0.030 * t**1.1) * (math.sin(11 * a + self.k) * 0.6 + math.sin(17 * a + 2 * self.k) * 0.4)
                    q = R[j] + w
                    zz = z + (0.012 * math.sin(5 * a + self.k) + 0.006 * self.rng.random()) * t * folds
                    pts.append((q * math.cos(a), cy + q * math.sin(a), zz))
            _ = hipR
            split = {nph * 3 // 4, nph // 4}  # open in front and behind, to run
            fs = [(i * nph + j, (i + 1) * nph + j, (i + 1) * nph + (j + 1) % nph, i * nph + (j + 1) % nph) for i in range(len(zs) - 1) for j in range(nph) if not (j in split and i > 6)]
            w = []
            for i in range(len(zs)):
                t = K(i / (len(zs) - 1))
                for j in range(nph):
                    a = 2 * math.pi * j / nph
                    s = 0.5 + 0.5 * math.tanh(5.0 * math.cos(a))
                    lg = 0.93 * K(1.9 * i / (len(zs) - 1))
                    w.append([("Hips", 1 - lg), ("LeftUpLeg", lg * s), ("RightUpLeg", lg * (1 - s))])
            o = self.mesh(name, pts, fs, mat, w)
            pin = o.vertex_groups.new(name="pin")
            for i in range(len(pts)):
                pin.add([i], max(0.0, 1 - (i // nph) / 3.0), "REPLACE")
            s = o.modifiers.new("thick", "SOLIDIFY")
            s.thickness, s.offset = 0.004, 1.0
        # the belt
        cc = []
        for z, e in ((zw - 0.022, 0.040), (zw + 0.022, 0.040)):
            R = ring(z) + e
            R = 0.5 * R + 0.25 * (np.roll(R, 2) + np.roll(R, -2))
            cc += [(R[j] * math.cos(2 * math.pi * j / nph), cy + R[j] * math.sin(2 * math.pi * j / nph), z) for j in range(nph)]
        ff = [(j, (j + 1) % nph, nph + (j + 1) % nph, nph + j) for j in range(nph)]
        o = self.mesh("belt", cc, ff, belt, [[("Hips", 0.6), ("LowerBack", 0.4)]] * len(cc))
        s = o.modifiers.new("thick", "SOLIDIFY")
        s.thickness, s.offset = 0.006, 1.0
        yb = min(c[1] for c in cc)
        bm = bmesh.new()
        for x0, x1, z0, z1 in ((-0.03, 0.03, 0.02, 0.028), (-0.03, 0.03, -0.028, -0.02), (-0.03, -0.022, -0.02, 0.02), (0.022, 0.03, -0.02, 0.02), (-0.004, 0.024, -0.003, 0.003)):
            bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(((x0 + x1) / 2, yb - 0.010, zw + (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, 0.006, z1 - z0, 1)))
        self.solid("buckle", bm, BRASS, "Hips")

    def boots(self, mat, top):
        """The foot as a shoemaker sees it: slices of the leg and foot, rounded, with a sole."""
        co = self.co
        feet = [i for i in self.g["body"] if co[i][2] < top + 0.03]
        for q, sx in (("Left", 1), ("Right", -1)):
            idx = [i for i in feet if co[i][0] * sx > 0]
            P = co[idx].copy()
            o = self.piece("boot" + q[0], idx, mat, 0.017, 26, lambda p: p[2] < top, thick=0.003)
            me = o.data
            z0 = P[:, 2].min()
            c2 = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", c2)
            c2 = c2.reshape(-1, 3)
            low = c2[:, 2] < z0 + 0.018
            c2[low, 2] = z0 - 0.004  # flat on the ground
            toe = c2[:, 1] < P[:, 1].min() + 0.05
            c2[toe, 1] -= 0.012
            me.vertices.foreach_set("co", c2.reshape(-1))
            me.attributes["rest"].data.foreach_set("vector", c2.astype("f").reshape(-1))
            o.modifiers.new("sub", "SUBSURF").render_levels = 1

    def pads(self, steel):
        """Plates for shoulders, elbows and knees."""
        for q, sx in (("Left", 1), ("Right", -1)):
            for bone, r, dz in ((q + "Arm", 0.082, 0.012), (q + "ForeArm", 0.058, 0.0), (q + "Leg", 0.074, 0.0)):
                p = self.bone[bone][0]
                a, t = self.bone[bone]
                ax = V(t - a).normalized()
                out = V((sx, 0, 0.35)) if "ForeArm" not in bone and "Leg" not in bone else V((0.15 * sx, 1, 0)) if "ForeArm" in bone else V((0, -1, 0.1))
                out = (out - ax * out.dot(ax)).normalized()
                bm = bmesh.new()
                M = Matrix.Translation(V(p) + V((0, 0, dz)) + out * 0.022 + ax * (0.02 if "Arm" in bone and "Fore" not in bone else 0)) @ Matrix((ax.cross(out), ax, out)).transposed().to_4x4()
                for lame in range(3 if "Arm" in bone and "Fore" not in bone else 1):
                    c, f = [], []
                    nn = 16
                    for i in range(7):
                        th = i / 6 * 1.25
                        for j in range(nn):
                            ph = 2 * math.pi * j / nn
                            c.append(bm.verts.new(M @ V((r * 1.02 * math.sin(th) * math.cos(ph), r * (0.85 - 0.12 * lame) * math.sin(th) * math.sin(ph) + 0.045 * lame, r * math.cos(th) * (0.95 - 0.05 * lame)))))
                    for i in range(6):
                        for j in range(nn):
                            vs = (c[i * nn + j], c[i * nn + (j + 1) % nn], c[(i + 1) * nn + (j + 1) % nn], c[(i + 1) * nn + j])
                            if len(set(vs)) == 4:
                                f.append(bm.faces.new(vs))
                bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0004)
                o = self.solid("plate", bm, steel, bone)
                s = o.modifiers.new("thick", "SOLIDIFY")
                s.thickness, s.offset = 0.003, 1.0

    # ---- what he carries
    def grip(self, side):
        """Middle of the closed fist, the way out through the thumb, and the back of the hand (at rest)."""
        h, t = self.bone[side + "Hand"]
        f = self.bone[side + "FingerBase"][0]
        d = (f - h) / np.linalg.norm(f - h)
        kn = self.bone[side + "HandFinger1"][0]
        th = self.bone["LThumb" if side == "Left" else "RThumb"][1] - h
        up = th - d * (th @ d)
        up /= np.linalg.norm(up)
        back = np.cross(d, up) * (1 if side == "Left" else -1)
        if back[2] < 0:
            back = -back
        return kn, d, up, back

    R = 0.030  # from the middle of the handle to the middle of the fingers

    def fists(self, o):
        """Closes the fingers of the gloves around a handle, one by one along their length, and lays the thumb over them."""
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        nm = {g.index: g.name for g in o.vertex_groups}
        for side in ("Left", "Right"):
            p, d, up, back = self.grip(side)
            sx = 1 if side == "Left" else -1
            w = np.zeros((len(co), 2))
            for v in o.data.vertices:
                for g in v.groups:
                    n = nm[g.group]
                    if n == side[0] + "Thumb":
                        w[v.index, 1] = g.weight
                    elif n in (side + "HandFinger1", side + "FingerBase"):
                        w[v.index, 0] += g.weight
            q = co - p
            a, u, b = q @ d, q @ up, q @ back
            fing = (co[:, 0] * sx > 0) & (w[:, 0] > w[:, 1]) & (a > 0)
            lo, hi = (a > 0.005) & (a < 0.03) & fing, (a > 0.05) & (a < 0.075) & fing
            m0, m1 = np.median(u[lo]), np.median(u[hi])
            k = max(0.0, (u[hi].std() / u[lo].std() - 0.92) / (0.0625 - 0.0175))
            mid = np.polyfit(np.r_[a[fing], np.zeros(4000)], np.r_[b[fing], np.full(4000, np.median(b[fing & (a < 0.012)]))], 2)
            c0 = np.polyval(mid, 0)
            self.fistmid = getattr(self, "fistmid", {})
            self.fistmid[side] = (m0, c0)
            s, uu, bb = a[fing], u[fing], b[fing]
            uc = m0 + (m1 - m0) * np.clip(s / 0.0625, 0, 1.4)
            uu = m0 + (uu - uc) / (1 + k * s)
            bb = bb - np.polyval(mid, s)
            th = np.minimum(s / self.R, 3.55)
            r = self.R + bb
            co[fing] = p + back * (c0 - self.R) + np.outer(r * np.cos(th), back) + np.outer(r * np.sin(th), d) + np.outer(uu, up)
            # the thumb
            h, t = self.bone[side[0] + "Thumb"]
            tm = (co[:, 0] * sx > 0) & (w[:, 1] > 0.02) & ~fing
            z = (co - h) @ up
            e = np.clip((z - 0.0) / 0.022, 0, 1)
            e = (e * e * (3 - 2 * e) * np.clip(w[:, 1] * 1.6, 0, 1))[tm]
            t0 = np.median(co[tm & (z > np.percentile(z[tm], 85))], 0) - h
            t1 = d * 0.62 - back * 0.62 + up * 0.42
            M = np.array(V(t0).rotation_difference(V(t1)).to_matrix())
            x = co[tm] - h
            co[tm] = h + x * (1 - e[:, None]) + (x @ M.T) * e[:, None]
        o.data.vertices.foreach_set("co", co.reshape(-1))
        o.data.update()

    def hold(self, name, side, along=1.0, off=0.0, lean=0.0):
        p, d, up, back = self.grip(side)
        o = bpy.data.objects.new(f"{name}{self.k}", ASSET[name])
        self.col.objects.link(o)
        m, c0 = self.fistmid[side]
        c = p + back * (c0 - self.R) + up * m
        R = Matrix((V(d), -V(back), V(up))).transposed()
        if R.determinant() < 0:
            R = Matrix((-V(d), -V(back), V(up))).transposed()
        M = Matrix.Translation(V(c)) @ R.to_4x4() @ Matrix.Rotation(lean, 4, "Y") @ Matrix.Translation((0, 0, off)) @ (Matrix.Rotation(0 if along > 0 else math.pi, 4, "X"))
        self.attach(o, side + "Hand", M)
        return o

    def attach(self, o, bone, M):
        o.parent, o.parent_type, o.parent_bone = self.rig, "BONE", bone
        b = self.rig.data.bones[bone]
        rest = self.rig.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))
        o.matrix_parent_inverse = Matrix()
        o.matrix_basis = rest.inverted() @ M

    def shield(self, mats):
        p, d, up, back = self.grip("Left")
        a, b = self.bone["LeftForeArm"]
        c = a * 0.35 + b * 0.65 + back * 0.085 + up * 0.02
        R = Matrix((V(np.cross(V(-back), V(up))), V(-back), V(up))).transposed()
        for n in ("kite_shield_body", "kite_shield_metal_trim", "kite_shield_clamps_and_bolts"):
            o = bpy.data.objects.new(f"{n}{self.k}", ASSET[n].copy())
            self.col.objects.link(o)
            if n == "kite_shield_body" and mats:
                o.data.materials.clear()
                o.data.materials.append(mats)
            self.attach(o, "LeftForeArm", Matrix.Translation(V(c)) @ R.to_4x4() @ Matrix.Translation((0, 0, 0.02)))

    def done(self):
        for o in self.extra:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            self.col.objects.link(o)
            if "eyebrow" in o.name or "eyelash" in o.name or "teeth" in o.name or "tongue" in o.name or "high-poly" in o.name:
                kd = KDTree(len(self.face.data.vertices))
                base = self.face.data.shape_keys.key_blocks["Basis"].data
                for i, v in enumerate(base):
                    kd.insert(v.co, i)
                kd.balance()
                o.shape_key_add(name="Basis") if not o.data.shape_keys else None
                if "high-poly" in o.name:
                    continue
                for e in EXPR:
                    kb = self.face.data.shape_keys.key_blocks[e].data
                    sk = o.shape_key_add(name=e, from_mix=False)
                    tt = "teeth" in o.name or "tongue" in o.name
                    low = min(v.co.z for v in o.data.vertices) + 0.5 * (max(v.co.z for v in o.data.vertices) - min(v.co.z for v in o.data.vertices))
                    jaw = self.expr[e][sorted(self.g["helper-lower-teeth"])].mean(0) if tt else None
                    for i, v in enumerate(o.data.vertices):
                        if tt:
                            dd = V(jaw) if ("tongue" in o.name or v.co.z < low) else V((0, 0, 0))
                        else:
                            dd = V((0, 0, 0))
                            s = 0
                            for _c, j, dist in kd.find_n(v.co, 3):
                                dd += (kb[j].co - base[j].co) / (dist + 1e-4)
                                s += 1 / (dist + 1e-4)
                            dd /= s
                        sk.data[i].co = v.co + dd
        for c in list(self.rig.users_collection):
            c.objects.unlink(self.rig)
        self.col.objects.link(self.rig)
        self.rig.name = f"rig{self.k}"
        self.rig["eye"], self.rig["top"] = list(map(float, self.eye)), float(self.top)
        bpy.data.objects.remove(self.b)


def K(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


EXPR = {
    "yell": [("mouth-open", 1.0), ("mouth-retraction", 0.35), ("nose-left-elevation", 0.6), ("nose-right-elevation", 0.6), ("neck-platysma", 0.8)],
    "anger": [("eyebrows-left-down", 1.0), ("eyebrows-right-down", 1.0), ("nose-compression", 0.4), ("eye-left-slit", 0.35), ("eye-right-slit", 0.35), ("mouth-compression", 0.4)],
    "blink": [("eye-left-closure", 1.0), ("eye-right-closure", 1.0)],
    "effort": [("mouth-retraction", 0.7), ("mouth-parling", 0.8), ("nose-left-elevation", 0.5), ("nose-right-elevation", 0.5)],
    "smile": [("mouth-corner-puller", 0.7)],
}
STEEL2 = m_steel("steel2", 0.55, True)
STEEL = m_steel("steel", 0.35)
STEELD = m_steel("steeld", 0.6, True)
BRASS = m_flat("brass", "#8a6a34", 0.38)
BRASS.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
BLACK = m_flat("black", "#020202", 1.0)
ASSET = {}
for a in ("antique_estoc", "kite_shield", "ornate_medieval_mace", "ornate_war_hammer", "wooden_axe"):
    with bpy.data.libraries.load(f"{PH}{a}/{a}.blend") as (s, d):
        d.objects = s.objects
    for o in d.objects:
        if o and o.type == "MESH":
            me = o.data
            if a != "kite_shield":
                me.transform(o.matrix_basis)
            elif "body" not in o.name:
                me.transform(Matrix.Translation(o.location))
            ASSET[o.name] = me
e = ASSET["antique_estoc"]
print("estoc", [round(min(v.co[i] for v in e.vertices), 3) for i in range(3)], [round(max(v.co[i] for v in e.vertices), 3) for i in range(3)])

MAIL, MAILR = m_mail("mail", 0.35), m_mail("mailr", 0.8)
GLOVE, BOOT, BELT = m_leather("glove", "#4a3524", (-9, -8)), m_leather("boot", "#2e2118", (0.0, 0.42)), m_leather("beltl", "#38261a", (-9, -8))
HOSE = m_cloth("hose", "#4b4338", "wool_boucle", 0.5, (0.0, 0.8))
GAMB = m_cloth("gamb", "#8d7f66", "rough_linen", 0.3, (0.0, 0.7), 0.6)
DYE = {"red": m_cloth("red", "#6e1518", wear=0.35), "blue": m_cloth("blue", "#1d3050", wear=0.35), "ochre": m_cloth("ochre", "#8a6224", wear=0.4), "white": m_cloth("white", "#b3a78f", wear=0.6), "half": m_cloth("half", "#6e1518", second="#b3a78f", wear=0.4), "halfb": m_cloth("halfb", "#1d3050", second="#9a8a62", wear=0.4), "grey": m_cloth("grey", "#4d4f50", wear=0.5)}
HAIR = {"brown": m_hair("hbrown", ("#1c110a", "#4a2f1b")), "fair": m_hair("hfair", ("#5a3d20", "#a07a48")), "grey": m_hair("hgrey", ("#3a3632", "#a39c92")), "red": m_hair("hred", ("#4a1e0c", "#8a4320")), "black": m_hair("hblack", ("#080605", "#1f1712"))}


def M(age, muscle, weight, height):
    return {"age": age, "muscle": muscle, "weight": weight, "height": height}


# k: skin, body, helmet, hair, beard, surcoat, weapon, shield, plates
MEN = {
    0: ("middleage_caucasian_male", M(0.62, 0.80, 0.52, 0.62), "nasal", None, ("brown", 18000, 0.024), "red", "antique_estoc", False, True),
    1: ("young_caucasian_male2", M(0.52, 0.78, 0.50, 0.60), "great", None, None, "blue", "antique_estoc", False, True),
    2: ("old_caucasian_male", M(0.74, 0.72, 0.62, 0.55), "kettle", None, ("grey", 18000, 0.036), "half", "ornate_war_hammer", True, False),
    3: ("young_caucasian_male", M(0.45, 0.74, 0.46, 0.58), "nasal", None, ("fair", 10000, 0.0096), "red", "antique_estoc", True, False),
    4: ("middleage_african_male", M(0.60, 0.85, 0.55, 0.64), "nasal", None, ("black", 14000, 0.0128), "halfb", "ornate_medieval_mace", True, False),
    5: ("middleage_caucasian_male", M(0.66, 0.76, 0.66, 0.52), "kettle", None, ("red", 18000, 0.04), "blue", "wooden_axe", True, False),
}
RACE = {4: "african"}
import os  # noqa: E402

os.makedirs(HUM + "/small", exist_ok=True)
KEEP = [*bpy.data.materials, *bpy.data.images, *ASSET.values()]
for x in KEEP:  # MPFB throws away what nobody uses yet
    x.use_fake_user = True
only = [int(x) for x in A[2].split(",")] if len(A) > 2 else list(MEN)
for k in only:
    skin, macro, helm, hair, beard, dye, weapon, shield, plates = MEN[k]
    m = Man(k, skin, macro, RACE.get(k, "caucasian"))
    m.head(m_skin(f"skin{k}", skin, 0.5), MAIL if k % 2 == 0 else MAILR, helm, HAIR[hair] if hair else None, (HAIR[beard[0]], *beard[1:]) if beard else None, STEEL if k % 2 == 0 else STEELD)
    m.dress(MAIL if k % 2 == 0 else MAILR, DYE[dye], HOSE if k > 1 else MAIL, BOOT, GLOVE, BELT, sleeves=GAMB if k in (2, 5) else None)
    if plates:
        m.pads(STEEL)
    if weapon == "antique_estoc":
        m.hold(weapon, "Right", 1, -0.055)
    else:
        m.hold(weapon, "Right", 1, {"ornate_war_hammer": 0.02, "ornate_medieval_mace": 0.0, "wooden_axe": 0.10}[weapon])
    if shield:
        m.shield(None)
    m.done()
    print("man", k, "done", flush=True)
for x in KEEP:
    x.use_fake_user = False
bpy.data.orphans_purge(do_recursive=True)
for im in list(bpy.data.images):  # light enough to live in the repository
    if im.size[0] and im.source == "FILE":
        q = HUM + "/small/" + im.name.split(".")[0] + ".jpg"
        big = 2048 if "diffuse" in im.name else 1024
        if im.size[0] > big:
            im.scale(big, max(1, im.size[1] * big // im.size[0]))
        keep = im.depth in (32, 64) and any(w in im.name for w in ("eye", "brow", "lash"))
        if keep:
            continue
        im.filepath_raw, im.file_format = q, "JPEG"
        im.save()
        im.source = "FILE"
bpy.ops.file.pack_all()
for c in bpy.data.collections:  # one file each
    if c.name.startswith("man"):
        bpy.data.libraries.write(f"{OUT}/{c.name}.blend", {c}, compress=True)
_ = Quaternion
