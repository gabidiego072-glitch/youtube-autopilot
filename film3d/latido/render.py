"""The heart that is whole for one beat. blender -b --python film3d/latido/render.py -- OUT [--frames ...] [--beat phi]"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.latido import puzzle as P  # noqa: E402
from film3d.latido import score as T  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

ST.reset()
obs, ember = P.build()
cam = ST.camera(exposure=0.0, bloom=0.10, blur=0.5, bounces=5, clip=0.1)
TILT, DIST, WIDE = math.radians(34), 17.0, 6.6
SHUTTER = 0.5


def place(phi):
    """[(object, position, rotation, scale, seen)] of everything at a beat. The names of the levels hold for the whole
    turn that began at the last multiple of 16, also a little after it: the blur of a frame never crosses two turns."""
    turn = math.floor(place.base / T.CYCLE)
    ph = phi - turn * T.CYCLE
    s = T.scale(ph)
    res = []
    for lev, k in (("old", s * T.N), ("now", s)):
        p, q = T.rest(k, ph)
        g = T.glow(ph, T.R) if lev == "now" else 0.0 * T.R
        res += [(obs[lev][i], p[i] * k, q[i], (k, k, k), True, g[i]) for i in range(T.M)]
        if lev == "now":
            pm, qm = T.middle(k, ph)
            res.append((obs[lev][T.M], pm * k, qm, (k, k, k), ph < T.POP, T.glow(ph, 0.0)))
        else:
            res.append((obs[lev][T.M], pm0, qm0, (k, k, k), False, 0.0))
    k = s / T.N
    seen = ph >= T.POP
    p, q, st = T.new(max(ph, T.POP), k)
    pl, ql, sl, big = T.last(max(ph, T.POP), k)
    res += [(obs["new"][i], p[i] * k, q[i], (k, k, k * st[i]), seen, 0.0) for i in range(T.M)]
    res.append((obs["new"][T.M], pl * k, ql, (k * big, k * big, k * sl), seen, T.EMBER * (1 + 1.6 * T.pulse(ph))))
    return res


pm0, qm0 = np.zeros(3), np.array((1.0, 0, 0, 0))
CURVES = {}


def curves(ob):
    if ob.name not in CURVES:
        a = bpy.data.actions.new(ob.name)
        ob.animation_data_create().action = a
        cs = [a.fcurves.new(path, index=i) for path, n in (("location", 3), ("rotation_quaternion", 4), ("scale", 3)) for i in range(n)]
        for c in cs:
            c.keyframe_points.add(2)
            for kp in c.keyframe_points:
                kp.interpolation = "LINEAR"
        if hasattr(a, "slots") and a.slots:
            ob.animation_data.action_slot = a.slots[0]
        CURVES[ob.name] = cs
    return CURVES[ob.name]


def pose(f):
    phi = BEATAT if BEATAT is not None else T.START + (f - 1) / (T.BEAT * T.FPS)
    place.base = phi
    step = 1 / (T.BEAT * T.FPS)
    a, b = place(phi), place(phi + step)
    for (ob, p0, q0, s0, seen, g), (_, p1, q1, s1, _, _) in zip(a, b, strict=True):
        ob.hide_render = not seen
        if not seen:
            continue
        q1 = -q1 if float(np.dot(q0, q1)) < 0 else q1
        for c, v0, v1 in zip(curves(ob), (*p0, *q0, *s0), (*p1, *q1, *s1), strict=True):
            c.keyframe_points.foreach_set("co", (f, float(v0), f + 1, float(v1)))
            c.update()
        ob["glow"] = float(g)
        ob.update_tag()
    ph = phi % T.CYCLE
    s = T.scale(ph)
    ember["front"], ember["power"] = T.ember(ph)
    ember.location, ember.scale = (0, 0, -(T.THICK + 0.10) * s), (s, s, s)
    ember.hide_render = ember["power"] <= 0
    ember.update_tag()
    bpy.context.scene.frame_set(f)


BEATAT = float(ST.opt("--beat")) if ST.opt("--beat") else None
cam.location = (0, -DIST * math.sin(TILT), DIST * math.cos(TILT))
q = (-cam.location).to_track_quat("-Z", "Y")
cam.rotation_quaternion = q
cam.data.lens = 24 * DIST / WIDE
cam.data.clip_end = 200
cam.data.dof.focus_distance = DIST
cam.data.dof.aperture_fstop = 0.8
cam.data.shift_y = -0.04
VIEW = ST.opt("--view", "Khronos PBR Neutral")
sc = bpy.context.scene
sc.view_settings.view_transform = VIEW
sc.view_settings.look = "AgX - Medium High Contrast" if VIEW == "AgX" else "None"

if __name__ == "__main__":
    print("ready frames", T.FRAMES, flush=True)
    if BEATAT is not None or ST.opt("--beats"):
        out = Path(ST.A[0])
        out.mkdir(parents=True, exist_ok=True)
        for x in [float(v) for v in ST.opt("--beats").split(",")] if ST.opt("--beats") else [BEATAT]:
            BEATAT = x
            pose(1)
            bpy.context.scene.render.filepath = str(out / f"b{x:06.2f}.jpg")
            bpy.ops.render.render(write_still=True)
            print("beat", x, flush=True)
    else:
        if ST.opt("--rough"):  # a draft to judge the movement
            bpy.context.scene.cycles.use_denoising = False
        ST.render(T.FRAMES, fps=T.FPS, shots=[(0, T.FRAMES)], firsts=(), before=pose)
