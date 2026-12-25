"""100 days of siege. blender -b --python film3d/castillo/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy  # noqa: E402

from film3d.castillo import cast as C  # noqa: E402
from film3d.castillo import castle as G  # noqa: E402
from film3d.castillo import shots as S  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.20, bloom=0.34, bounces=5, clip=0.02)
cam.data.clip_end = 900
bpy.context.scene.cycles.transparent_max_bounces = 24
who = dict(you=C.Folk(C.YOU), cap=C.Folk(C.CAP), kn=[C.Folk(k) for k in C.KN])
for p in (who["you"], who["cap"], *who["kn"]):
    p.dress()
print("people", round(time.time() - T0, 1), flush=True)
r = G.build()
r["hen"] = C.Hen()
print("built", round(time.time() - T0, 1), flush=True)
S.animate(r, who, cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS} | {S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc}
print("ready", round(time.time() - T0, 1), "frames", S.FRAMES, S.SHOTS, flush=True)
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS)
