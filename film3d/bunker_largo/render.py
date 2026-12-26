"""100 days in a bunker, the long film. One act per run:
blender -b --python film3d/bunker_largo/render.py -- OUT --act 4 [see film3d/lib/studio.py]. Frames count from 1 inside
each act; `--shots` and `--frames name.t1.5` use the names of story.py."""

import sys
import time
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.bunker import room as R  # noqa: E402
from film3d.bunker_largo import cast as C  # noqa: E402
from film3d.bunker_largo import outside as O  # noqa: E402
from film3d.bunker_largo import rooms as RM  # noqa: E402
from film3d.bunker_largo import stage as SG  # noqa: E402
from film3d.bunker_largo import story as Y  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402
from film3d.submarino import boat as SB  # noqa: E402

ACT = int(ST.opt("--act", 1))
_, lens = Y.timing()
SHOTS = [s for s in Y.SHOTS if s["act"] == ACT]
names = {s["name"]: i for i, s in enumerate(SHOTS)}
if "--frames" in ST.A:  # knock.t1.5 -> 0.t1.5
    i = ST.A.index("--frames") + 1
    ST.A[i] = ",".join(f"{names[p.split('.t')[0]]}.t{p.split('.t')[1]}" if ".t" in p and p.split(".t")[0] in names else p for p in ST.A[i].split(","))
only = [names[x] for x in ST.opt("--shots", "").split(",") if x] or None
ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.45, bloom=0.30, bounces=5, clip=0.02)
sc = bpy.context.scene
sc.cycles.transparent_max_bounces = 40  # clouds of many soft balls: with fewer the middle turns black
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.view_transform = ST.opt("--view", "AgX")
who = {"you": C.Soldier(C.YOU), "sarge": C.Soldier(C.SARGE)}
if ACT in (4, 5, 6, 7, 8, 9, 10):
    who["nilo"] = C.Soldier(C.NILO)
if ACT == 10:
    who["girl"] = C.Girl(C.GIRL)
for n, p in who.items():
    if n != "girl":
        p.dress()
        p.hats({"you": ("blue", "green"), "sarge": ("pot",), "nilo": ("green",)}[n])
m, r = R.mats(), {}
r["mouse"] = R.mouse(m)
RM.under(m, r, SB.props(), ACT)
O.build(m, r, ACT)
r["charL"], r["charR"] = K.point("charL", R.FAR, 0, "#ffe8d6", 0.18), K.point("charR", R.FAR, 0, "#9fc0ff", 0.18)
print("built", round(time.time() - T0, 1), flush=True)
shots = [(s["a"], s["n"]) for s in SHOTS]
cuts = SG.animate(r, who, cam, SHOTS, only)
print("ready frames", lens[ACT], [(s["name"], s["a"], s["n"]) for s in SHOTS], round(time.time() - T0, 1), flush=True)
# Frames where something jumps from one place to another (a hole opens in the wall, the mouse appears, the snow starts
# again from the top, a rocket or the searchlight goes back to its start): no motion blur, or it paints the jump.
SHARP = {2: {573}, 5: {572, 666, 667}, 8: {795, 877, 896}, 10: {833}}.get(ACT, set())
NEAR = {5: {666, 667}}.get(ACT, set())  # a flake falls right in front of the lens


def before(f):
    cam.data.clip_start = 1.2 if f in NEAR else clip


clip = cam.data.clip_start
ST.render(lens[ACT], {1, *[c + 1 for c in cuts], *SHARP}, shots, Y.FPS, before)
