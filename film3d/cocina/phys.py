"""The biscuits fall one after another, the last one pushes the lemon off the board, the lemon lands on the spoon.
Real rigid bodies -> phys.npz (loc, quat per frame and body; hit = frame the lemon meets the spoon).
blender -b --python film3d/cocina/phys.py"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.cocina import kitchen as C  # noqa: E402
from film3d.lib import kit as K  # noqa: E402

FPS, N, G = 24, 96, 15.0


def spoon(f, hit):
    if hit is None or f < hit:
        return C.A_REST
    return C.A_REST + (C.A_FIRE - C.A_REST) * min(1, (f - hit) / 3)


def sim(hit):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.gravity, sc.frame_end = (0, 0, -G), N
    bpy.ops.rigidbody.world_add()
    sc.rigidbody_world.substeps_per_frame, sc.rigidbody_world.solver_iterations = 40, 40
    sc.rigidbody_world.point_cache.frame_end = N
    m = K.mat("m", "#ffffff")

    def body(o, kind, shape, mass=1.0, fr=0.5, kin=False, bounce=0.05):
        bpy.context.view_layer.objects.active = o
        bpy.ops.rigidbody.object_add(type=kind)
        r = o.rigid_body
        r.collision_shape, r.mass, r.friction, r.kinematic, r.restitution = shape, mass, fr, kin, bounce
        r.use_margin, r.collision_margin = True, 0.002
        r.use_deactivation = False
        r.linear_damping, r.angular_damping = 0.02, 0.05
        return o

    body(K.box("table", (40, 20, 1), (0, 0, -0.5), m, 0), "PASSIVE", "BOX", fr=0.8)
    body(K.box("board", (4.5, 2.46, C.BOARD_TOP), (*C.BOARD.xy, C.BOARD_TOP / 2), m, 0), "PASSIVE", "BOX", fr=0.45)
    out = []
    for i, x in enumerate(C.BIS_X):
        out.append(body(K.box(f"b{i}", C.BIS, (x, 1.2, C.BOARD_TOP + C.BIS[2] / 2 + 0.002), m, 0), "ACTIVE", "BOX", 1.0, 0.30))
    le = K.ball("lemon", (0.33, 0.45, 0.33), C.LEMON, m, seg=32)
    out.append(body(le, "ACTIVE", "CONVEX_HULL", 0.9, 0.6, bounce=0.2))
    p = K.empty("piv", C.PIVOT + K.V((0, 0, C.PIV_H)))
    sp = K.box("spoon", (C.ARM_B + C.ARM_H, 0.24, 0.08), ((C.ARM_B - C.ARM_H) / 2, 0, 0.05), m, 0, p)
    for f in range(1, N + 1):
        p.rotation_euler = (0, spoon(f, hit), 0)
        p.keyframe_insert("rotation_euler", frame=f)
    body(sp, "PASSIVE", "BOX", fr=0.6, kin=True)
    push = K.box("push", (0.1, 0.1, 0.1), (C.BIS_X[0] - 0.30, 1.2, C.BOARD_TOP + 0.66), m, 0)
    for f, d in ((1, 0), (10, 0.27), (14, 0.10), (N, 0.0)):
        push.location.x = C.BIS_X[0] - 0.30 + d
        push.keyframe_insert("location", frame=f)
    body(push, "PASSIVE", "BOX", kin=True)
    L, Q, met = [], [], None
    dg = bpy.context.evaluated_depsgraph_get()
    for f in range(1, N + 1):
        sc.frame_set(f)
        M = [o.evaluated_get(dg).matrix_world for o in out]
        L.append([m_.translation[:] for m_ in M])
        Q.append([m_.to_quaternion()[:] for m_ in M])
        x, _, z = L[-1][-1]
        if met is None and x > -0.21:
            met = f
    return np.array(L), np.array(Q), met


L, Q, hit = sim(None)
print("PHYS free: hit", hit, "lemon", [tuple(round(v, 2) for v in L[f, -1]) for f in range(0, N, 6)])
if hit:
    L, Q, _ = sim(hit)
    np.savez_compressed(Path(__file__).parent / "phys.npz", loc=L.astype("f4"), quat=Q.astype("f4"), hit=hit)
for i in range(len(C.BIS_X)):
    tilt = [math.degrees(2 * math.acos(min(1, abs(Q[f, i, 0])))) for f in range(N)]
    print("PHYS bis", i, "falls at", next((f for f in range(N) if tilt[f] > 12), None), "end", round(tilt[-1]))
print("PHYS lemon", [tuple(round(v, 2) for v in L[f, -1]) for f in range(max(0, hit - 4), N, 6)])
