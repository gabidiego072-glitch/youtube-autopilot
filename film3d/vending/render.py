"""Stuck in a vending machine. blender -b --python film3d.vending/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.vending import machine as C  # noqa: E402
from film3d.vending import shots as S  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import stick as T  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.0, bloom=0.14, bounces=6, clip=0.02)
root = K.empty("tecroot")
root.scale = (S.S,) * 3
who = dict(max=T.Stick("max", "#f0700e", "spikes"), zoe=T.Stick("zoe", "#7038e6", "tail"), tec=T.Stick("tec", "#37a06a", "none", 1.75, root))
C.worker(who["tec"], root)
r = C.build()
print("built", round(time.time() - T0, 1), flush=True)
S.animate(r, who, cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS}
print("ready frames", S.FRAMES, S.SHOTS, round(time.time() - T0, 1), flush=True)
_ = math
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS)
