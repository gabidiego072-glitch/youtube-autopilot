"""100 days in a submarine. blender -b --python film3d/submarino/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy  # noqa: E402

from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402
from film3d.submarino import boat as T  # noqa: E402
from film3d.submarino import octopus as O  # noqa: E402
from film3d.submarino import sea as W  # noqa: E402
from film3d.submarino import shots as S  # noqa: E402
from film3d.submarino import water as A  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.35, bloom=0.34, bounces=5, clip=0.02)
bpy.context.scene.cycles.transparent_max_bounces = 20
colls = {}


def group(name, fn):
    """Runs a builder and puts what it makes in a collection of its own, so each scene can be shown alone."""
    old = set(bpy.data.objects)
    out = fn()
    c = colls.get(name)
    if c is None:
        c = colls[name] = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    for o in set(bpy.data.objects) - old:
        for q in list(o.users_collection):
            q.objects.unlink(o)
        c.objects.link(o)
    return out


who = group("all", lambda: {n: T.Sailor(c) for n, c in (("you", T.YOU), ("sarge", T.SARGE))})
group("all", lambda: [p.dress() for p in who.values()])
pr = T.props()
r = {}
ROOM = group("in", lambda: T.build(pr))
r.update(ROOM[1])
for o in (r["mouse"]["root"], *r["mouse"]["root"].children_recursive, r["mouse"]["helm"], *r["mouse"]["helm"].children_recursive, r["cheese"], *r["cheese"].children_recursive):
    colls["in"].objects.unlink(o)
    colls["all"].objects.link(o)


def extras():
    A.inside(r)
    r["dinner"] = A.dinner()
    r["rod"], r["string"] = A.rod()
    q = r["leaks"][1]  # one more leak, just over your head
    r["leakh"] = K.link(bpy.data.objects.new("leakh", q.data))
    for v in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission"):
        setattr(r["leakh"], v, False)
    r["gaugeL"] = K.point("gaugeL", (1.30, T.BACK - 0.55, 1.95), 0, "#ffd9a0", 0.05)
    r["hatchL"] = K.point("hatchL", (0.05, 1.45, 2.75), 0, "#9fd4ff", 0.08)
    r["eyeL"] = K.area("eyeL", T.PORT + K.V((-0.45, 0.30, 0.52)), T.PORT + K.V((0.1, 1.1, 0)), 0.35, 0, "#ffe9c8")


group("in", extras)
cs = group("sea", lambda: W.outside(r, pr))
group("sub", lambda: W.submarine(r))
group("in", lambda: W.by_window(r, pr, cs))
group("swim", lambda: W.shared(r))
group("top", lambda: A.surface(r))
r["oct"] = group("all", O.Octopus)
r["bigbub"] = group("sea", lambda: K.ball("bigbub", 0.58, T.FAR, W.bubble_mat("bigbubm"), seg=40))
print("built", round(time.time() - T0, 1), flush=True)
S.animate(r, who, cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS} | {S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc}
print("ready", round(time.time() - T0, 1), "frames", S.FRAMES, S.SHOTS, flush=True)
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS, S.before(r, colls))
