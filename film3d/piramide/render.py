"""100 days trapped in a pyramid. blender -b --python film3d.piramide/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy  # noqa: E402

from film3d.piramide import shots as S  # noqa: E402
from film3d.piramide import tomb as W  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.30, bloom=0.34, bounces=5, clip=0.02)
cam.data.clip_end = 1500
bpy.context.scene.cycles.transparent_max_bounces = 12
who = {"you": W.Explorer(W.YOU), "mum": W.Mummy(W.MUM)}
for p in who.values():
    p.dress()
m, r = W.build()
r["camel"] = W.Camel(m)
print("built", round(time.time() - T0, 1), flush=True)
S.animate(r, who, cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS} | {S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc}
print("ready", round(time.time() - T0, 1), "frames", S.FRAMES, S.SHOTS, flush=True)
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS, S.before(r))
