"""The thumbnail: two soldiers with their ears to the same wall, one of them in the dark.
blender -b --factory-startup --python film3d/bunker_largo/thumb.py -- OUT --act 4 --shots code --frames code.t1.0 --scale 67 --samples 64"""

import runpy
import sys
from pathlib import Path

import bpy

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.bunker_largo import act4 as A  # noqa: E402
from film3d.lib import kit as K  # noqa: E402

V = K.V


def code(t, d, say):
    p0, n0 = V((-0.20, A.RM.WA + 0.56, 0)), V((-0.20, A.WBY - 0.56, 0))
    you = A.man(p0, 58, 1.0, "wow", 1, head=(-3, -14, -9), look=(-0.55, 0.05))
    A.hand(you, "R", V((0.02, A.RM.WA + 0.05, 1.30)), (-0.3, 0.6, -0.8), (0, -1, 0.1), grip="open")
    h = A.rel(p0, 58, 0.20, 0.42, 1.34)
    A.hand(you, "L", h, grip="grip")
    nl = A.man(n0, 122, 1.0, "wow", 5, head=(-3, 14, 9), look=(0.55, 0.05))
    A.hand(nl, "L", V((0.02, A.WBY - 0.05, 1.30)), (0.3, -0.6, -0.8), (0, 1, 0.1), grip="open")
    hb = A.rel(n0, 122, -0.20, 0.42, 1.34)
    A.hand(nl, "R", hb, grip="grip")
    for o, col, loc, e in (("thumbR", "#5fa8ff", (-1.3, A.WBY - 1.9, 2.1), 150), ("thumbF", "#9cc8ff", (2.2, A.WBY - 1.5, 1.9), 11), ("thumbW", "#ffd9a8", (2.4, A.RM.WA + 1.6, 2.2), 150)):
        if o not in bpy.data.objects:
            K.area(o, V(loc), V((-0.2, A.WBY - 0.6 if o != "thumbW" else A.RM.WA + 0.6, 1.5)), 0.7, e, col)
    c, g = V((3.05, A.MIDY, 1.62)), V((-0.2, A.MIDY, 1.56))
    return dict(A.D23, days=26, cam=(c, g, 37, 9.0, V((0.05, A.MIDY + 0.7, 1.5))), hold=0.0, cut=True, you=you, nilo=nl, spoon=(h, A.aim(V((0.15, 0.1, 1)))), spoonB=(hb, A.aim(V((0.15, -0.1, 1)))), blows=(), flickB=0.0,
                L=dict(lamp=0.7, lamp2=0.4, keyW=26, coldW=8, lampB=0.0, keyB=0, coldB=9, key=0.1, front=0, frontlow=0, stove=0.0))  # fmt: skip


A.code = code
runpy.run_path(str(H / "render.py"), run_name="__main__")
