"""100 days on a desert island. blender -b --python film3d/isla/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy  # noqa: E402

from film3d.isla import cast as C  # noqa: E402
from film3d.isla import island as G  # noqa: E402
from film3d.isla import shots as S  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.12, bloom=0.30, bounces=6, clip=0.02)
cam.data.clip_end = 900
bpy.context.scene.cycles.transparent_max_bounces = 24
you = C.Castaway(C.YOU)
you.dress()
print("people", round(time.time() - T0, 1), flush=True)
r = G.build()
who = dict(you=you, crab=C.Crab(r["m"]))
print("built", round(time.time() - T0, 1), flush=True)
S.animate(r, who, cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS} | {S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc}
print("ready", round(time.time() - T0, 1), "frames", S.FRAMES, S.SHOTS, flush=True)
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS, S.before(r))
