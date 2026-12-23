"""Two footballers (invented kits) made with the tools of film3d/batalla/make_actors.py.
blender -b --python make_players.py -- HUM OUTDIR [only]"""

import sys
from pathlib import Path

src = (Path(__file__).parent.parent / "batalla" / "make_actors.py").read_text()
exec(compile(src[: src.index("MAIL, MAILR =")].replace('for a in ("antique_estoc", "kite_shield", "ornate_medieval_mace", "ornate_war_hammer", "wooden_axe"):', "for a in ():").replace('e = ASSET["antique_estoc"]\n', "").replace('print("estoc"', '0 and print("estoc"').replace("RINGS = rings()", "RINGS = None").replace("rng.gauss(0, 0.3), -0.75]", "rng.gauss(0, 0.3) + COMB[0], COMB[1]]"), "make_actors", "exec"))
# ruff: noqa: F821
COMB = [0.0, -0.75]  # which way the hair is combed: back, up


def m_kit(name, base, trim, art, side="#ffffff"):
    """Knitted polyester: a fine mesh, a print on the chest, darker where it is wet."""
    s = N(name)
    p = s.n("SeparateXYZ")
    s.l(s.rest(), p.inputs[0])
    base_c = lin(base)
    c = base_c
    if art:  # the print, projected from the front
        mp = s.n("Mapping")
        mp.inputs["Location"].default_value = (0.5, 0, -art[1] + 0.5 * 0) if False else (0.5, 0, 0)
        cb = s.n("CombineXYZ")
        for i, (o, k, d) in enumerate(((p.outputs[0], art[2], 0.5), (p.outputs[2], art[2], 0.5 - art[1] * art[2]))):
            m = s.n("Math", operation="MULTIPLY_ADD")
            s.l(o, m.inputs[0])
            m.inputs[1].default_value, m.inputs[2].default_value = k, d
            s.l(m.outputs[0], cb.inputs[i])
        i = s.n("TexImage", extension="CLIP", interpolation="Cubic")
        i.image = bpy.data.images.load(art[0])
        s.l(cb.outputs[0], i.inputs[0])
        g = s.n("Math", operation="LESS_THAN")
        s.l(p.outputs[1], g.inputs[0])
        g.inputs[1].default_value = art[3]
        m = s.n("Math", operation="MULTIPLY")
        s.l(g.outputs[0], m.inputs[0])
        s.l(i.outputs[1], m.inputs[1])
        c = s.mix(m.outputs[0], c, i.outputs[0])
        s.printed = m.outputs[0]
    e = s.n("Attribute", attribute_name="edge")  # hems, cuffs and collar
    hem = s.n("Math", operation="LESS_THAN")
    s.l(e.outputs["Fac"], hem.inputs[0])
    hem.inputs[1].default_value = 0.013
    c = s.mix(hem.outputs[0], c, lin(trim))
    # the knit: rows of tiny holes
    kn = s.img(tex("cotton_jersey", "disp"), 0.09, data=True, blend=0.2)
    v = s.n("TexVoronoi", feature="F1", i_Scale=420.0, i_Randomness=0.12)
    s.l(s.rest(), v.inputs["Vector"])
    k = s.n("MapRange", i_From_Min=0.1, i_From_Max=0.6, i_To_Min=0.80, i_To_Max=1.03)
    s.l(v.outputs[0], k.inputs["Value"])
    c = s.mix(1.0, c, k.outputs[0], "MULTIPLY")
    wet = s.noise(4.5, 5, 0, 0.55, 0.52, 0.66)
    c = s.mix(wet, c, s.mix(1.0, c, (0.62, 0.62, 0.62, 1), "MULTIPLY"))
    c = s.mix(s.noise(9, 7, 0, 0.35, 0.60, 0.74), c, lin("#5b5a30"))  # grass and earth
    s.l(c, s.b.inputs["Base Color"])
    s.l(s.noise(8, 3, 0.48, 0.66), s.b.inputs["Roughness"])
    s.b.inputs["Sheen Weight"].default_value = 0.18
    s.b.inputs["Sheen Roughness"].default_value = 0.4
    s.b.inputs["Transmission Weight"].default_value = 0.0
    s.l(s.bump(s.noise(30, 4), 0.0012, 0.4, s.bump(kn, 0.0006, 0.6, s.bump(v.outputs[0], 0.0007, 0.6))), s.b.inputs["Normal"])
    return s.m


def m_sock(name, base, trim, top):
    s = N(name)
    p = s.n("SeparateXYZ")
    s.l(s.rest(), p.inputs[0])
    w = s.n("TexWave", wave_type="BANDS", bands_direction="X", i_Scale=95.0, i_Distortion=0.4)
    s.l(s.rest(), w.inputs["Vector"])
    c = lin(base)
    for a, b in ((top - 0.035, top - 0.015), (top - 0.065, top - 0.045)):
        lo, hi = s.n("Math", operation="GREATER_THAN"), s.n("Math", operation="LESS_THAN")
        for q, v in ((lo, a), (hi, b)):
            s.l(p.outputs[2], q.inputs[0])
            q.inputs[1].default_value = v
        m = s.n("Math", operation="MULTIPLY")
        s.l(lo.outputs[0], m.inputs[0])
        s.l(hi.outputs[0], m.inputs[1])
        c = s.mix(m.outputs[0], c, lin(trim))
    k = s.n("MapRange", i_To_Min=0.72, i_To_Max=1.05)
    s.l(w.outputs[1], k.inputs["Value"])
    c = s.mix(1.0, c, k.outputs[0], "MULTIPLY")
    c = s.mix(s.noise(16, 7, 0, 0.6, 0.55, 0.72), c, lin("#4a4526"))
    s.l(c, s.b.inputs["Base Color"])
    s.b.inputs["Roughness"].default_value = 0.9
    s.b.inputs["Sheen Weight"].default_value = 0.4
    s.l(s.bump(s.noise(420, 2), 0.0008, 0.6, s.bump(w.outputs[1], 0.0011, 0.8)), s.b.inputs["Normal"])
    return s.m


def m_boot(name, base, trim):
    s = N(name)
    p = s.n("SeparateXYZ")
    s.l(s.rest(), p.inputs[0])
    w = s.n("TexWave", wave_type="BANDS", bands_direction="DIAGONAL", i_Scale=7.0, i_Distortion=1.2)
    s.l(s.rest(), w.inputs["Vector"])
    g = s.n("Math", operation="GREATER_THAN")
    s.l(w.outputs[1], g.inputs[0])
    g.inputs[1].default_value = 0.86
    c = s.mix(g.outputs[0], lin(base), lin(trim))
    lo = s.n("Math", operation="LESS_THAN")
    s.l(p.outputs[2], lo.inputs[0])
    lo.inputs[1].default_value = 0.010
    c = s.mix(lo.outputs[0], c, lin(trim))
    c = s.mix(s.noise(40, 7, 0, 0.85, 0.56, 0.66), c, lin("#3d3a1c"))
    s.l(c, s.b.inputs["Base Color"])
    s.l(s.noise(30, 4, 0.22, 0.5), s.b.inputs["Roughness"])
    s.b.inputs["Coat Weight"].default_value = 0.35
    v = s.n("TexVoronoi", feature="SMOOTH_F1", i_Scale=260.0)
    s.l(s.rest(), v.inputs["Vector"])
    s.l(s.bump(v.outputs[0], 0.0008, 0.5), s.b.inputs["Normal"])
    return s.m


def cut(o, planes):
    """Straight edges: the mesh is cut by planes (point, normal, where); what is on the side of the normal goes."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for p, n, *only in planes:
        fs = [f for f in bm.faces if not only or only[0](f.calc_center_median())]
        es = {e for f in fs for e in f.edges}
        vs = {v for e in es for v in e.verts}
        bmesh.ops.bisect_plane(bm, geom=[*vs, *es, *fs], plane_co=p, plane_no=n, clear_outer=True, dist=1e-5)
    bm.to_mesh(o.data)
    bm.free()


def refine(o, k, near):
    """More vertices for the simulation, and how close each one is to a hem."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    left, best = set(bm.verts), []
    while left:  # only the garment, no loose bits
        q = [left.pop()]
        for v in q:
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in left:
                    left.remove(w)
                    q.append(w)
        best.append(q)
    best.sort(key=len)
    bmesh.ops.delete(bm, geom=[v for q in best[:-1] for v in q], context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for _ in range(k):
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > near], cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0030)  # needles make the simulation explode
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=0.0015)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=22)  # tears of the cuts
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bad = [e for e in bm.edges if len(e.link_faces) > 2]
    print(o.name, "shared by three", len(bad), "smallest", min(f.calc_area() for f in bm.faces))
    bmesh.ops.beautify_fill(bm, faces=bm.faces[:], edges=bm.edges[:])
    bnd = [v for v in bm.verts if v.is_boundary]
    bm.verts.ensure_lookup_table()
    kd = KDTree(len(bnd))
    for i, v in enumerate(bnd):
        kd.insert(v.co, i)
    kd.balance()
    e = [kd.find(v.co)[2] for v in bm.verts]
    bm.to_mesh(o.data)
    bm.free()
    me = o.data
    good = [v for v in me.vertices if sum(g.weight for g in v.groups) > 0.5]
    kd = KDTree(len(good))
    for i, v in enumerate(good):
        kd.insert(v.co, i)
    kd.balance()
    lost = [v for v in me.vertices if sum(g.weight for g in v.groups) <= 0.5]
    for v in lost:  # nobody told them which bone to follow
        for g in [(g.group, g.weight) for g in good[kd.find(v.co)[1]].groups]:
            o.vertex_groups[g[0]].add([v.index], g[1], "REPLACE")
    print(o.name, "without weights", len(lost), "loose edges", sum(1 for q in o.data.edges if q.is_loose))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    a = me.attributes.new("edge", "FLOAT", "POINT")
    a.data.foreach_set("value", [min(x, 0.05) for x in e])
    co = np.empty(len(me.vertices) * 3, "f")
    me.vertices.foreach_get("co", co)
    me.attributes["rest"].data.foreach_set("vector", co)
    print(o.name, len(me.vertices))


class Player(Man):
    def body(self, skin, cuts):
        """All the skin that is seen, in one piece, with the face that moves."""
        me = self.b.data
        z0, z1, sx = cuts
        ok = set()
        for i in self.g["body"]:
            x, _y, z = self.co[i]
            if z > z1 - 0.10 and abs(x) < sx - 0.03 or abs(x) >= sx - 0.03 and z > z0 or z < z0 + 0.12 and z > 0.16:
                ok.add(i)
        ps = [p for p in me.polygons if all(i in ok for i in p.vertices)]
        use = sorted({i for p in ps for i in p.vertices})
        ix = {v: i for i, v in enumerate(use)}
        o = self.mesh("face", self.co[use], [[ix[i] for i in p.vertices] for p in ps], skin, [self.w[i] for i in use], sub=2)
        uv = o.data.uv_layers.new(name="UVMap")
        su, k = me.uv_layers[0].data, 0
        for p in ps:
            for li in p.loop_indices:
                uv.data[k].uv = su[li].uv
                k += 1
        self.expr = {}
        o.shape_key_add(name="Basis")
        for name, ts in EXPR.items():
            d = np.zeros_like(self.co)
            for t, w in ts:
                d += w * self.target(t)
            self.expr[name] = d
            o.shape_key_add(name=name, from_mix=False).data.foreach_set("co", (self.co[use] + d[use]).reshape(-1))
        self.face = o
        # what the cloth hits: the whole body, not rendered
        fs = [p.vertices[:] for p in me.polygons if all(i in self.g["body"] for i in p.vertices)]
        use = sorted({i for f in fs for i in f})
        ix = {v: i for i, v in enumerate(use)}
        self.mesh("collide", self.co[use], [[ix[i] for i in f] for f in fs], skin, [self.w[i] for i in use])

    def kit(self, shirt, shorts, sock, boot, studs, skin):
        co, g, ti = self.co, self.g, self.g["helper-tights"]
        hip, knee = self.bone["LeftUpLeg"][0], self.bone["LeftLeg"][0]
        sho, el = self.bone["LeftArm"][0], self.bone["LeftForeArm"][0]
        neck = self.bone["Neck"][0]
        ax = (el - sho) / np.linalg.norm(el - sho)
        lu = np.linalg.norm(el - sho)

        def arm(p):
            return (np.array([abs(p[0]), p[1], p[2]]) - sho) @ ax / lu

        def isarm(p):
            q = np.array([abs(p[0]), p[1], p[2]])
            return arm(p) > 0.25 and np.linalg.norm(q - sho - ax * ((q - sho) @ ax)) < 0.105 and abs(p[0]) > sho[0] + 0.02

        S = self.piece("shirt", ti, shirt, 0.014, 5, lambda p: p[2] > hip[2] - 0.02 and (not isarm(p) or arm(p) < 1.05))
        me = S.data
        c = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", c)
        c = c.reshape(-1, 3)
        yc = (sho[1] + hip[1]) / 2
        chest = sho[2] - 0.16
        for i, p in enumerate(c):
            a = arm(p)
            if a > 0.05 and (isarm(p) or a < 0.3 and abs(p[0]) > sho[0]):  # sleeves: wider to the cuff
                q = np.array([abs(p[0]), p[1], p[2]])
                on = sho + ax * ((q - sho) @ ax)
                q = on + (q - on) * (1 + 0.30 * K(a * 1.2)) + np.array([0, 0, -0.012 * K(a)])
                c[i] = (q[0] * np.sign(p[0]), q[1], q[2])
            elif p[2] < chest + 0.05:  # falls straight from the chest
                t = K((chest + 0.05 - p[2]) / 0.25)
                r = np.hypot(p[0] / 0.205, (p[1] - yc) / 0.150)
                f = max(1.05, 1.10 / max(r, 1e-3)) if r < 1.10 else 1.03
                c[i, 0] *= 1 + (f - 1) * t
                c[i, 1] = yc + (p[1] - yc) * (1 + (f - 1) * t)
        me.vertices.foreach_set("co", c.reshape(-1))
        A = V(ax)
        end = V(sho) + A * lu * 0.80
        mir = V((-1, 1, 1))
        cut(S, [(end, A, lambda q: q.x > 0 and isarm(q)), (end * mir, A * mir, lambda q: q.x < 0 and isarm(q)), (V((0, 0, hip[2] + 0.045)), V((0, 0, -1)), lambda q: not isarm(q)), (V((0, neck[1] - 0.02, neck[2] - 0.012)), V((0, -0.42, 1)))])
        bm = bmesh.new()  # the tail of the shirt hangs from there
        bm.from_mesh(S.data)
        edge = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - hip[2] - 0.045) < 1e-3 for v in e.verts)]
        for _ in range(6):
            q = bmesh.ops.extrude_edge_only(bm, edges=edge)["geom"]
            edge = [e for e in q if isinstance(e, bmesh.types.BMEdge)]
            for v in {v for e in edge for v in e.verts}:
                v.co.z -= 0.033
                v.co.x *= 1.012
                v.co.y = yc + (v.co.y - yc) * 1.016
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(S.data)
        bm.free()
        refine(S, 3, 0.011)
        pin = S.vertex_groups.new(name="pin")
        for v in S.data.vertices:  # it hangs from the shoulders and the neck
            q = max(0, 1 - (V((abs(v.co.x), v.co.y, v.co.z)) - V((0.075, neck[1], neck[2] - 0.03))).length / 0.085)
            if q > 0:
                pin.add([v.index], min(1, q * 1.5), "REPLACE")
        P = self.piece("shorts", ti, shorts, 0.012, 5, lambda p: knee[2] - 0.02 < p[2] < hip[2] + 0.16 and abs(p[0]) < 0.34)
        me = P.data
        c = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", c)
        c = c.reshape(-1, 3)
        d = (knee - hip) / np.linalg.norm(knee - hip)
        for i, p in enumerate(c):
            t = K((hip[2] + 0.02 - p[2]) / 0.30)
            if t > 0:
                q = np.array([abs(p[0]), p[1], p[2]])
                on = hip + d * ((q - hip) @ d)
                q2 = on + (q - on) * (1 + 0.34 * t)
                q2[0] = max(q2[0], min(abs(p[0]), 0.004))
                c[i] = (q2[0] * (np.sign(p[0]) or 1), q2[1], q2[2])
        me.vertices.foreach_set("co", c.reshape(-1))
        cut(P, [(V((0, 0, hip[2] + 0.075)), V((0, 0, 1))), (V((0, 0, knee[2] + 0.150)), V((0, 0, -1)))])
        refine(P, 3, 0.011)
        pin = P.vertex_groups.new(name="pin")
        for v in P.data.vertices:
            q = K((v.co.z - hip[2] - 0.0) / 0.04)
            if q > 0:
                pin.add([v.index], q, "REPLACE")
        body = g["body"]
        top = knee[2] - 0.055
        s = self.piece("sock", body, sock, 0.0045, 4, lambda p: 0.02 < p[2] < top + 0.03 and abs(p[0]) < 0.45, thick=0.002)
        cut(s, [(V((0, 0, top)), V((0, 0, 1)))])
        s.modifiers.new("sub", "SUBSURF").render_levels = 2
        b = self.boots(boot, 0.105)
        _ = b, skin
        for sx, q in ((1, "Left"), (-1, "Right")):  # studs, laces
            o = bpy.data.objects[f"boot{q[0]}{self.k}"]
            c = np.array([v.co[:] for v in o.data.vertices])
            y0, y1, z0 = c[:, 1].min(), c[:, 1].max(), c[:, 2].min()
            bm = bmesh.new()
            for u, wd in ((0.13, 0.5), (0.27, 0.8), (0.40, 0.75), (0.78, 0.6), (0.92, 0.5)):
                y = y0 + (y1 - y0) * u
                row = c[(abs(c[:, 1] - y) < 0.02) & (c[:, 2] < z0 + 0.03)]
                m, h = (row[:, 0].min() + row[:, 0].max()) / 2, (row[:, 0].max() - row[:, 0].min()) / 2
                for k in (-1, 1):
                    bmesh.ops.create_cone(bm, segments=14, radius1=0.0045, radius2=0.0070, depth=0.013, cap_ends=True, matrix=Matrix.Translation((m + k * h * wd, y, z0 - 0.006)))
            me = bpy.data.meshes.new("s")
            bm.to_mesh(me)
            bm.free()
            cc = [v.co[:] for v in me.vertices]
            toe = [[(q + "ToeBase", 1.0)] if p[1] < y0 + (y1 - y0) * 0.3 else [(q + "Foot", 1.0)] for p in cc]
            self.mesh("studs" + q[0], cc, [p.vertices[:] for p in me.polygons], studs, toe)
            T = BVHTree.FromPolygons([V(x) for x in c], [p.vertices[:] for p in o.data.polygons])
            cc, ff = [], []
            xm = c[(c[:, 2] > 0.05) & (c[:, 1] < y0 + (y1 - y0) * 0.6), 0].mean()
            for i in range(6):
                y = y0 + (y1 - y0) * (0.34 + 0.052 * i)
                for a, e in (((-1, 0), (1, 0.6)), ((1, 0), (-1, 0.6))):
                    n0 = len(cc)
                    for j in range(9):
                        t = j / 8
                        x = xm + 0.021 * (a[0] * (1 - t) + e[0] * t)
                        h = T.ray_cast(V((x, y + 0.013 * (a[1] * (1 - t) + e[1] * t), 0.3)), V((0, 0, -1)))
                        if not h[0]:
                            continue
                        p, nn = h[0], h[1]
                        dv = V((e[0] - a[0], 0.3, 0)).normalized().cross(nn).normalized() * 0.0021
                        cc += [p + nn * 0.0044 - dv, p + nn * 0.0062, p + nn * 0.0044 + dv]
                    for j in range((len(cc) - n0) // 3 - 1):
                        z = n0 + 3 * j
                        ff += [(z, z + 1, z + 4, z + 3), (z + 1, z + 2, z + 5, z + 4)]
            self.mesh("laces" + q[0], [tuple(x) for x in cc], ff, studs, [[(q + "Foot", 1.0)]] * len(cc), sub=1)
        self.anchor = top


def boots_low(self, mat, top):
    Man.boots(self, mat, top)
    for q in "LR":
        o = bpy.data.objects[f"boot{q}{self.k}"]
        c = np.array([v.co[:] for v in o.data.vertices])
        y0, y1 = c[:, 1].min(), c[:, 1].max()
        ln = y1 - y0
        bm = bmesh.new()  # a toe box, not toes
        for p in c[c[:, 1] < y0 + 0.42 * ln]:
            bm.verts.new(p)
        bmesh.ops.convex_hull(bm, input=bm.verts[:])
        hull = BVHTree.FromBMesh(bm)
        mid = V(c[(c[:, 1] > y0 + 0.24 * ln) & (c[:, 1] < y0 + 0.34 * ln)].mean(0))
        for v in o.data.vertices:
            t = K((y0 + 0.40 * ln - v.co.y) / (0.14 * ln))
            d = v.co - mid
            if t > 0 and d.length > 1e-4:
                h = hull.ray_cast(mid, d.normalized())
                if h[0] is not None and h[3] > d.length:
                    v.co = v.co.lerp(h[0], t)
        bm.free()
        cut(o, [(V((0, y1 - 0.05, 0.083)), V((0, 0.30, 1)))])


Player.boots = boots_low
HERE = HUM + "/../fut/"
MEN = {
    0: ("young_african_male", "african", {"age": 0.50, "muscle": 0.80, "weight": 0.42, "height": 0.60}, ("#a01822", "#f2efe6", "#141418"), ("#080605", "#1f1712"), 0.011, "#e8ff3a"),
    1: ("young_caucasian_male", "caucasian", {"age": 0.52, "muscle": 0.76, "weight": 0.44, "height": 0.58}, ("#e9ecef", "#0f5a6b", "#0f5a6b"), ("#20140c", "#5a3a22"), 0.052, "#ff5a1f"),
}
only = [int(x) for x in A[2].split(",")] if len(A) > 2 else list(MEN)
for k in only:
    skin, race, macro, (c1, c2, c3), hair, hl, bc = MEN[k]
    macro = dict(macro)
    m = Player(k, skin, macro, race)
    co = m.co
    eye = co[list(m.g["helper-l-eye"])].mean(0)
    m.eye, m.lipz = eye, co[list(m.g["lips"]), 2].mean()
    hip, sho, neck = m.bone["LeftUpLeg"][0], m.bone["LeftArm"][0], m.bone["Neck"][0]
    S = m_skin(f"skin{k}", skin, 0.05)
    m.body(S, (hip[2] - 0.05, neck[2], sho[0]))
    scalp, ears = m.g["scalp"], m.g["ears"]
    H0 = m_hair(f"hair{k}", hair)
    hb = H0.node_tree.nodes["Principled BSDF"]
    hb.inputs["Roughness"].default_value, hb.inputs["Anisotropic"].default_value = (0.75, 0.0) if k == 0 else (0.6, 0.0)
    hb.inputs["Specular IOR Level"].default_value = 0.15
    top = m.top
    if k == 0:
        m.strands("hair", H0, 26000, lambda p, i: i in scalp and i not in ears, hl, 0.00032)
    else:
        for q, (z0, z1, ln, n) in enumerate(((-0.05, 0.060, 0.007, 15000), (0.000, 0.080, 0.010, 14000), (0.020, 0.100, 0.016, 13000), (0.045, 0.120, 0.024, 13000), (0.072, 0.300, 0.033, 24000))):
            COMB[:] = (0.25, -0.55) if q < 2 else (0.75, 0.15)
            m.strands("hair" + "abcde"[q], H0, n, lambda p, i, z0=z0, z1=z1: i in scalp and i not in ears and eye[2] + z0 < p[2] <= eye[2] + z1, ln, 0.00024)
        COMB[:] = 0.0, -0.75
    lips = m.g["lips"]
    chin = co[list(lips), 2].min() - 0.045
    cy = (co[list(scalp), 1].min() + co[list(scalp), 1].max()) / 2
    m.strands("beard", H0, 9000 if k else 7000, lambda p, i: i not in lips and i not in ears and p[1] < cy - 0.015 and chin - 0.012 < p[2] < m.lipz + 0.022 + max(0, abs(p[0]) - 0.022) * 1.1 and not (abs(p[0]) < 0.018 and p[2] > m.lipz + 0.019), 0.0035 if k else 0.005, 0.00016)
    knee = m.bone["LeftLeg"][0]
    ztop = knee[2] - 0.055
    art = f"{HERE}art{k}.png"
    m.kit(m_kit(f"shirt{k}", c1, c2, (art, float(sho[2] - 0.17), 1 / 0.46, float(sho[1]))), m_kit(f"shorts{k}", c3, c2, (f"{HERE}num{k}.png", float(knee[2] + 0.19), 1 / 0.42, float(sho[1]))), m_sock(f"sock{k}", c1, c2, ztop), m_boot(f"boot{k}", bc, "#101012"), m_flat(f"studs{k}", "#d8d8d4", 0.4), S)
    m.done()
    m.rig["cloth"] = 1
    print("man", k, "done", flush=True)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
for c in bpy.data.collections:
    if c.name.startswith("man"):
        bpy.data.libraries.write(f"{OUT}/{c.name}.blend", {c}, compress=True)
