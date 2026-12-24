"""The room that is the dollhouse. blender -b --python film3d/casa/render.py -- OUT [--frames ...] [--rough]"""

import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.casa import plan as P  # noqa: E402
from film3d.casa import room as M  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

ST.reset()
lev, line, sides = M.build()
cam = ST.camera(exposure=float(ST.opt("--ev", 0.0)), bloom=0.22, blur=0.0, bounces=6, clip=0.01)
cam.data.lens = 12 / (math.tan(P.HALF) * 9 / 16)
cam.data.dof.aperture_fstop = 1.8
cam.data.clip_end = 3000
Z = K.V((0, 0, 1))


def pose(f):
    """Everything as frame f (1 = the first one) sees it: the camera hardly moves, the worlds shrink around C."""
    x = f - 1
    u, wave = P.when(x), P.WAVE0 + x / P.STEP
    pos, tgt = P.camera(u)
    cam.location = pos
    cam.rotation_quaternion = K.V(tgt - pos).to_track_quat("-Z", "Y")
    cam.data.dof.focus_distance = 0.80 * P.R0
    for n, o in lev.items():
        k, a = P.level(n, u)
        o["root"].scale, o["root"].rotation_quaternion = (k, k, k), K.Quaternion(Z, a)
        lamp, run = P.lit(n, wave)
        for q in ("bulbs", "globe", "cap"):
            o[q]["lamp"], o[q]["run"] = lamp, run
            o[q].update_tag()
        _, press = P.side_lean(wave - n * P.N)
        o["cap"].location = o["cap0"] - Z * 0.24 * P.side()[1][3] * max(0.0, min(1.1, press if wave - n * P.N > P.PRESS else 0.0))
        far = max(0.0, min(1.0, 3 - n + u, 3 + n - u))  # the biggest and the smallest room come and go little by little
        for li, e, kind in o["lights"]:
            li.energy = far * e * k * k * {"moon": 1.0, "lamp": lamp, "string": run}[kind]
        for ob in o["lamps"]:  # a light that is off only costs time
            ob.hide_render = ob.data.energy <= 0
    k, a = P.level(0, u)
    turn = K.Quaternion(Z, a)
    idx = list(line)
    X, Y, H, A = P.where(idx)
    th, h = P.lean(idx, wave), P.height(idx)
    for j, i in enumerate(idx):
        put(line[i], (X[j], Y[j], H[j]), A[j], th[j], h[j], k, turn, a)
    row, _ = P.side()
    for (n, m), ob in sides.items():
        kn, an = P.level(n, u)
        th2, _ = P.side_lean(wave - n * P.N)
        x0, y0, z0, a0, h0 = row[m]
        put(ob, (x0, y0, z0), a0, th2[m], h0, kn, K.Quaternion(Z, an), an)
    bpy.context.view_layer.update()


def put(ob, p, head, lean, h, k, turn, a):
    ob.location = turn @ K.V(p) * k
    ob.rotation_quaternion = K.Quaternion(Z, float(head) + a) @ K.Quaternion((0, 1, 0), float(lean))
    s = float(h) * k
    ob.scale = (s, s, s)


sc = bpy.context.scene
sc.view_settings.view_transform = ST.opt("--view", "AgX")
sc.view_settings.look = ST.opt("--look", "AgX - Medium High Contrast") if ST.opt("--view", "AgX") == "AgX" else "None"
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
sc.cycles.use_light_tree = False  # with it, part of the moonlight is lost and comes back all at once in some frames

if __name__ == "__main__":
    print("ready frames", P.FRAMES, flush=True)
    if ST.opt("--border"):  # x0,x1,y0,y1 (0..1, from the bottom): only that part of the picture
        r = sc.render
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (float(v) for v in ST.opt("--border").split(","))
    if ST.opt("--rough"):
        sc.cycles.samples = int(ST.opt("--rough"))
    ST.render(P.FRAMES, fps=P.FPS, shots=[(0, P.FRAMES)], firsts=(), before=pose)
