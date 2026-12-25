"""100 days in jail with a spoon. blender -b --python film3d/carcel/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy  # noqa: E402

from film3d.carcel import cast as C  # noqa: E402
from film3d.carcel import cell as R  # noqa: E402
from film3d.carcel import shots as S  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.35, bloom=0.34, bounces=5, clip=0.02)
bpy.context.scene.cycles.transparent_max_bounces = 16
who = {n: C.Inmate(c) for n, c in (("you", C.YOU), ("guard", C.GUARD), ("abu", C.GRANDPA))}
for p in who.values():
    p.dress()
bird = C.Pigeon()
m, r = R.build()
r["bird"] = bird
print("built", round(time.time() - T0, 1), flush=True)
S.animate(r, who, cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS} | {S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc}
print("ready", round(time.time() - T0, 1), "frames", S.FRAMES, S.SHOTS, flush=True)
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS)
