"""Shared render set-up of the film3d films: Cycles, colour, bloom, and the frame loop that render.py scripts use.
Arguments after `--`: OUT [--frames a-b,c,3.t1.5] [--shots 1,2] [--scale 100] [--samples 40] [--shard i/n]."""

from __future__ import annotations

import sys
import time
from pathlib import Path

import bpy

from film3d.lib import kit as K

A = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else ["."]


def opt(n, d=None):
    return A[A.index(n) + 1] if n in A else d


def only():
    return [int(x) for x in opt("--shots", "").split(",") if x] or None


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def camera(exposure=0.24, bloom=0.32, bounces=7, blur=0.45, clip=0.005):
    sc = bpy.context.scene
    cam = K.link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")))
    cam.rotation_mode = "QUATERNION"
    d = cam.data
    d.dof.use_dof, d.sensor_fit, d.sensor_width, d.clip_start = True, "HORIZONTAL", 24, clip
    sc.camera = cam
    r, c = sc.render, sc.cycles
    r.engine = "CYCLES"
    c.samples = int(opt("--samples", 40))
    c.use_adaptive_sampling, c.adaptive_threshold = True, 0.025
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    (
        c.max_bounces,
        c.diffuse_bounces,
        c.glossy_bounces,
        c.transmission_bounces,
        c.volume_bounces,
        c.transparent_max_bounces,
    ) = bounces, 3, 4, 4, 0, 6
    c.sample_clamp_indirect, c.caustics_reflective, c.caustics_refractive = 4.0, False, False
    c.use_light_tree = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, int(opt("--scale", 100))
    r.use_persistent_data = True
    r.use_motion_blur, r.motion_blur_shutter = blur > 0, blur
    r.motion_blur_position = "START"  # (it used to live in Cycles; there it does nothing now)
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 96
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
    sc.view_settings.exposure = exposure
    sc.use_nodes = True
    nt = sc.node_tree
    rl, gl, co = nt.nodes["Render Layers"], nt.nodes.new("CompositorNodeGlare"), nt.nodes["Composite"]
    gl.glare_type = "BLOOM"
    for k, v in (("Threshold", 1.4), ("Strength", bloom), ("Size", 0.45)):
        if k in gl.inputs:
            gl.inputs[k].default_value = v
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], co.inputs["Image"])
    return cam


def aim(B, cam, f, loc, tgt, lens, fstop, focus=None, shake=0.0, fps=24):
    """One frame of the camera, with the breath of a hand holding it."""
    loc = K.V(loc) + K.V((K.wob(f / fps, 1), K.wob(f / fps, 2) * 0.5, K.wob(f / fps, 3))) * shake
    q = (K.V(tgt) - loc).to_track_quat("-Z", "Y")
    p = getattr(cam, "_lastq", None) if False else None
    _ = p
    B.put(cam, "location", f, loc)
    B.put(cam, "rotation_quaternion", f, q)
    B.put(cam.data, "lens", f, lens)
    d = (K.V(focus) - loc).dot(q @ K.V((0, 0, -1))) if focus is not None else (K.V(tgt) - loc).length
    B.put(cam.data, "dof.focus_distance", f, max(0.03, d))
    B.put(cam.data, "dof.aperture_fstop", f, fstop)


def wanted(frames, shots=None, fps=24):
    """The frames this run has to make."""
    assert isinstance(frames, int), "frames is how many there are, not a range"
    fr = []
    for part in opt("--frames", f"1-{frames}").split(","):
        if ".t" in part:  # shot.seconds, e.g. 4.t1.5
            i, tt = part.split(".t")
            fr.append(min(shots[int(i)][0] + shots[int(i)][1], shots[int(i)][0] + 1 + round(float(tt) * fps)))
        elif "-" in part:
            a, z = part.split("-")
            fr += range(int(a), int(z) + 1)
        else:
            fr.append(int(part))
    if "--shard" in A:  # i/n: every n-th frame, so all the shards take about as long
        i, n = map(int, opt("--shard").split("/"))
        fr = fr[i::n]
    return fr


def render(frames, firsts=(1,), shots=None, fps=24, before=None):
    """Renders 1..frames, or --frames / --shard of them, skipping what is already there. before(f): called on every
    frame just before it is rendered, for things too big to be baked as keys."""
    sc = bpy.context.scene
    out = Path(A[0])
    out.mkdir(parents=True, exist_ok=True)
    fr = wanted(frames, shots, fps)
    blur = sc.render.use_motion_blur
    for f in fr:
        p = out / f"{f:04d}.jpg"
        if p.exists():
            continue
        sc.render.use_motion_blur = blur and f not in firsts  # the blur of a first frame would mix in the shot before
        sc.frame_set(f)
        if before:
            before(f)
        sc.render.filepath = str(out / f"tmp_{f}.jpg")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        Path(sc.render.filepath).rename(p)
        print("frame", f, round(time.time() - t, 1), flush=True)
