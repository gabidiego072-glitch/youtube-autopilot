"""100 days in a mall. blender -b --python film3d/centro/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.carcel import cast as CC  # noqa: E402
from film3d.centro import mall as M  # noqa: E402
from film3d.centro import shots as S  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.35, bloom=0.34, bounces=5, clip=0.02)
who = {"you": M.You(M.YOU), "guard": CC.Inmate(CC.GUARD), "pyj": M.You(M.PYJ), "dum1": M.Dummy(M.DUM1), "dum2": M.Dummy(M.DUM2)}
for n, p in who.items():
    p.dress()
_m, r = M.build()
print("built", round(time.time() - T0, 1), flush=True)
S.animate(r, who, cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS} | {S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc}
print("ready", round(time.time() - T0, 1), "frames", S.FRAMES, S.SHOTS, flush=True)
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS)
