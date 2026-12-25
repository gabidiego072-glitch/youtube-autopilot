"""100 days on a train that can't stop. blender -b --python film3d/tren/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.lib import studio as ST  # noqa: E402
from film3d.tren import cast as C  # noqa: E402
from film3d.tren import shots as S  # noqa: E402
from film3d.tren import tren as G  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.10, bloom=0.30, bounces=5, clip=0.02)
cam.data.clip_end = 500
you = C.Traveller(C.YOU)
you.dress()
girl = C.Girl(C.GIRL)
girl.dress()
print("people", round(time.time() - T0, 1), flush=True)
r = G.build()
goat = C.Goat()
print("built", round(time.time() - T0, 1), flush=True)
S.animate(r, dict(you=you, goat=goat, girl=girl), cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS} | {S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc}
print("ready", round(time.time() - T0, 1), "frames", S.FRAMES, S.SHOTS, flush=True)
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS)
