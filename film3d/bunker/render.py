"""100 days in a bunker. blender -b --python film3d/bunker/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.bunker import room as R  # noqa: E402
from film3d.bunker import shots as S  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.30, bloom=0.34, bounces=5, clip=0.02)
who = {n: R.Soldier(c) for n, c in (("you", R.YOU), ("sarge", R.SARGE), ("blue", R.BLUE))}
for p in who.values():
    p.dress()
m, r = R.build()  # after the characters: modelling is slow once the scene is full
print("built", round(time.time() - T0, 1), flush=True)
S.animate(r, who, cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS} | {S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc}
print("ready frames", S.FRAMES, S.SHOTS, flush=True)
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS)
