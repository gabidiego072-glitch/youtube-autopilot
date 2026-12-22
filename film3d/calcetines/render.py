"""Where lost socks go. blender -b --python film3d/calcetines/render.py -- OUT [see film3d/lib/studio.py] [--photo]"""

import math
import sys
import time
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.calcetines import city as C  # noqa: E402
from film3d.calcetines import shots as S  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import people as P  # noqa: E402
from film3d.lib import socks as X  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

ST.reset()
T0 = time.time()
cam = ST.camera(exposure=0.30, bloom=0.34, clip=0.004)
KID = {**P.KID, "top": "#3f8fc0", "trousers": "#e0b04a", "barefoot": True}
kid = P.Person(KID)
RED = ("#d8332b", "stripes", "#fff1dc", "#2b5f8f")
hero, twin = X.Sock("hero", *RED, iris="#4a2c12"), X.Sock("twin", *RED, iris="#4a2c12")
folk = [X.Sock(f"folk{i}", *c, size=0.2 * z, lashes=l, iris=e) for i, (c, z, l, e) in enumerate((
    (("#2d8a80", "dots", "#ffd35a", "#e8a62e"), 1.0, False, "#2f5f3a"), (("#5b3f95", "zig", "#8fd0e8", "#8fd0e8"), 0.94, True, "#2a4f8a"), (("#e88a2e", "argyle", "#fff1dc", "#7a3a1c"), 1.05, False, "#4a2c12"),
    (("#3d6fb5", "stripes", "#ffd35a", "#c23a2a"), 0.9, True, "#4a2c12"), (("#5d9c4a", "plain", "#f0e0c0", "#f0e0c0"), 1.08, False, "#2a4f8a"), (("#c23a62", "dots", "#fff1dc", "#2b3f73"), 0.92, True, "#2f5f3a")))]  # fmt: skip
m, r = C.build()  # after the characters: modelling is slow once the scene is full
print("built", round(time.time() - T0, 1), flush=True)
if "--photo" in ST.A:
    B = K.Bake()
    a, b = K.V((-0.055, 1.02, 0)), K.V((0.055, 1.02, 0))
    hero.pose(
        B,
        1,
        dict(
            root=a,
            yaw=14,
            side=0.14,
            mouth="laugh",
            lid=0.15,
            brow=(0.6, 0),
            hands={"L": b + K.V((0.052, -0.012, 0.13)), "R": a + K.V((-0.06, -0.03, 0.185))},
        ),
    )
    twin.pose(
        B,
        1,
        dict(
            root=b,
            yaw=-14,
            side=-0.14,
            mouth="grin",
            lid=0.10,
            brow=(0.6, 0),
            hands={"R": a + K.V((-0.052, -0.012, 0.11)), "L": b + K.V((0.06, -0.03, 0.185))},
        ),
    )
    for o in (kid.arm, kid.hroot):
        o.location = S.FAR
    for o in folk:
        o.root.location = S.FAR
    r["photo"].location = r["marble"].location = r["torch"].location = S.FAR
    r["balloons"][0].location, r["balloons"][1].location, r["balloons"][2].location = (
        (-0.30, 1.9, 0.7),
        (0.5, 1.6, 0.9),
        (-0.9, 2.3, 1.2),
    )
    for i, (e, _w) in enumerate(r["train"]):
        e.location = (-0.4 + 0.16 * i, 1.75, 0)
    B.write()
    cam.location = (0, 0.62, 0.13)
    cam.rotation_quaternion = (K.V((0, 1.02, 0.115)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = 34, 0.38, 2.5
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.use_motion_blur = 888, 744, False
    r["tfront"].data.energy *= 2.5
    sc.render.filepath = str(Path(ST.A[0]) / "photo.jpg")
    sc.frame_set(1)
    bpy.ops.render.render(write_still=True)
    sys.exit(0)
S.animate(r, kid, hero, twin, folk, cam, ST.only())
firsts = {a + 1 for a, _n in S.SHOTS} | {
    S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc
}
print("ready frames", S.FRAMES, S.SHOTS, flush=True)
ST.render(S.FRAMES, firsts, S.SHOTS, S.FPS)
