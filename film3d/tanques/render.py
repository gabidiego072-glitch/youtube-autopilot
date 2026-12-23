"""Tanks in your town. blender -b --python film3d/tanques/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.bunker import room as R  # noqa: E402
from film3d.lib import people as P  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402
from film3d.tanques import city as C  # noqa: E402
from film3d.tanques import shots as S  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.40, bloom=0.36, bounces=5, clip=0.02)
who = dict(kid=C.Kid(C.KID), guard=R.Soldier(C.GUARD), guard2=R.Soldier(C.GUARD2), white=R.Soldier(C.WHITE), baker=C.Baker(C.BAKER), neigh=P.Person(C.NEIGH))
for n in ("guard", "guard2", "white", "baker"):
    who[n].dress()
m, r = C.build()  # after the characters: modelling is slow once the scene is full
print("built", round(time.time() - T0, 1), flush=True)
S.animate(r, who, cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS} | {S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc}
print("ready frames", S.FRAMES, S.SHOTS, flush=True)
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS, before=S.before(r))
