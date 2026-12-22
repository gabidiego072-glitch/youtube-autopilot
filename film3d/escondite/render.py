"""Renders frames of the film. blender -b --python film3d/escondite/render.py -- OUT [--frames a-b|a,b,..] [--shots 1,2]
[--scale 100] [--samples 48] [--photo]. Frames already in OUT are skipped, so a run can always be continued."""

import sys
import time
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from film3d.escondite import house as H  # noqa: E402
from film3d.escondite import shots as S  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import people as P  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1 :]


def opt(n, d=None):
    return A[A.index(n) + 1] if n in A else d


OUT = Path(A[0])
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
t0 = time.time()
sc = bpy.context.scene
m, rig = H.build()
H.haze()
cam = K.link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")))
cam.rotation_mode = "QUATERNION"
cam.data.dof.use_dof = True
cam.data.sensor_fit = "HORIZONTAL"
cam.data.sensor_width = 24
sc.camera = cam
r, c = sc.render, sc.cycles
r.engine = "CYCLES"
c.samples = int(opt("--samples", 48))
c.use_adaptive_sampling, c.adaptive_threshold = True, 0.02
c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
(
    c.max_bounces,
    c.diffuse_bounces,
    c.glossy_bounces,
    c.transmission_bounces,
    c.volume_bounces,
    c.transparent_max_bounces,
) = 7, 3, 4, 2, 0, 6
c.sample_clamp_indirect, c.caustics_reflective, c.caustics_refractive = 4.0, False, False
c.use_light_tree = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, int(opt("--scale", 100))
r.use_persistent_data = True
r.use_motion_blur, r.motion_blur_shutter = True, 0.45
c.motion_blur_position = "START"
r.image_settings.file_format, r.image_settings.quality = "JPEG", 96
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = 0.24
# a soft bloom around the lamps
sc.use_nodes = True
nt = sc.node_tree
rl, gl, co = nt.nodes["Render Layers"], nt.nodes.new("CompositorNodeGlare"), nt.nodes["Composite"]
gl.glare_type = "BLOOM"
for k, v in (("Threshold", 1.4), ("Strength", 0.32), ("Size", 0.45)):
    if k in gl.inputs:
        gl.inputs[k].default_value = v
nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
nt.links.new(gl.outputs["Image"], co.inputs["Image"])

if "--photo" in A:  # the old photograph: dad as a boy in the same hideout
    boy = P.Person(P.BOY)
    B = K.Bake()
    b = V = K.V((1.02, 1.0, 0))
    P0 = dict(root=b, yaw=-6, mouth="laugh", brow=(0.6, 0), head=(-4, 0, 7), look=(0, 0), lid=0.3, squint=0.35)
    P0["hands"] = {
        "R": (b + K.V((-0.33, -0.12, 0.98)), (-0.6, 0.3, -0.8), (-0.2, 0, 1), (0, -1, 0)),
        "L": (b + K.V((0.16, -0.12, 0.47)), (1, 0.4, 0), (-0.8, -0.3, 0), None),
    }
    P0["grip"] = {"R": "open"}
    boy.pose(B, 1, P0)
    B.write()
    rig["peri"].location = rig["cat"].location = rig["torch"].location = S.FAR
    for o in rig["ray"]:
        o.hide_render = True
    cam.location, cam.data.lens = (0.95, -1.35, 1.12), 34
    cam.rotation_quaternion = (K.V((1.0, 1.0, 0.95)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.dof.use_dof = False
    rig["fillN"].data.energy *= 3
    r.resolution_x, r.resolution_y, r.use_motion_blur = 700, 925, False
    r.filepath = str(OUT / "photo_raw.jpg")
    sc.frame_set(1)
    bpy.ops.render.render(write_still=True)
    sys.exit(0)

only = [int(x) for x in opt("--shots", "").split(",") if x] or None
kid, dad = P.Person(P.KID), P.Person(P.DAD)
S.animate(rig, kid, dad, cam, only)
print("ready", round(time.time() - t0, 1), "frames", S.FRAMES, flush=True)
import math  # noqa: E402

firsts = {a + 1 for a, _n in S.SHOTS} | {S.SHOTS[i][0] + 1 + math.ceil(c * S.FPS - 1e-6) for i, cc in S.CUTS_IN.items() for c in cc}
spec = opt("--frames", f"1-{S.FRAMES}")
fr = []
for part in spec.split(","):
    if "-" in part:
        a, z = part.split("-")
        fr += range(int(a), int(z) + 1)
    elif "." in part:  # shot.seconds, e.g. 4.t1.5
        i, tt = part.split(".t")
        fr.append(S.SHOTS[int(i)][0] + 1 + round(float(tt) * S.FPS))
    else:
        fr.append(int(part))
if "--shard" in A:  # i/n: every n-th frame, so all the shards take about as long
    i, n = map(int, opt("--shard").split("/"))
    fr = fr[i::n]
for f in fr:
    p = OUT / f"{f:04d}.jpg"
    if p.exists():
        continue
    r.use_motion_blur = f not in firsts  # the blur of a first frame would mix in the shot before
    sc.frame_set(f)
    r.filepath = str(OUT / f"tmp_{f}.jpg")
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    Path(r.filepath).rename(p)
    print("frame", f, round(time.time() - t1, 1), flush=True)
