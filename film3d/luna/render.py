"""100 days alone on the Moon. blender -b --python film3d/luna/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy  # noqa: E402

from film3d.lib import kit as K  # noqa: E402
from film3d.lib import people as P  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402
from film3d.luna import base as G  # noqa: E402
from film3d.luna import cast as C  # noqa: E402
from film3d.luna import shots as S  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.25, bloom=0.36, bounces=5, clip=0.02)
cam.data.clip_end = 900
bpy.context.scene.cycles.transparent_max_bounces = 24
you = C.Astronaut(C.YOU)
you.dress()
kid = P.Person(C.NIGHTKID)
r = G.build()
r["bot"] = C.Bot()
# a blanket round the shoulders of somebody who sits on the floor
wool = P.cloth_mat("wool", "#b8452f", "knit")
r["blanket"] = K.clay("blanket", [("ball", (0, 0.10, 0.36), (0.44, 0.34, 0.40)), ("caps", (-0.24, 0.02, 0.60), (0.24, 0.02, 0.60), 0.155, 0.155), ("ball", (-0.33, -0.12, 0.30), (0.17, 0.24, 0.33)), ("ball", (0.33, -0.12, 0.30), (0.17, 0.24, 0.33)), ("ball", (0, 0.18, 0.05), (0.56, 0.42, 0.07))], wool, voxel=0.02, smooth_it=6)  # fmt: skip
print("built", round(time.time() - T0, 1), flush=True)
S.animate(r, dict(you=you, kid=kid), cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS} | {S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc}
print("ready", round(time.time() - T0, 1), "frames", S.FRAMES, S.SHOTS, flush=True)
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS, S.before(r))
