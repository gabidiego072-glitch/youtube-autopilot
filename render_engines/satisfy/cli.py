"""Run inside Blender: `blender -b -P render_engines/satisfy/cli.py -- bake WORK SEED BALLS [KIND]` or
`... -- render WORK FIRST LAST`. Bake writes WORK/scene.blend and WORK/plan.json; render writes WORK/frames/."""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import bpy  # noqa: E402

from render_engines.satisfy import billiards as BI  # noqa: E402
from render_engines.satisfy import cans as CA  # noqa: E402
from render_engines.satisfy import cradle as CR  # noqa: E402
from render_engines.satisfy import crush as C  # noqa: E402
from render_engines.satisfy import dice as DI  # noqa: E402
from render_engines.satisfy import dominoes as D  # noqa: E402
from render_engines.satisfy import funnel as FU  # noqa: E402
from render_engines.satisfy import galton as G  # noqa: E402
from render_engines.satisfy import jar as JA  # noqa: E402
from render_engines.satisfy import liquids as L  # noqa: E402
from render_engines.satisfy import pour as PO  # noqa: E402
from render_engines.satisfy import press as PR  # noqa: E402
from render_engines.satisfy import scale as SC  # noqa: E402
from render_engines.satisfy import spiral as SP  # noqa: E402
from render_engines.satisfy import stairs as ST  # noqa: E402
from render_engines.satisfy import towers as TW  # noqa: E402
from render_engines.satisfy import wheel as WH  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1 :]
cmd, work = args[0], Path(args[1])
work.mkdir(parents=True, exist_ok=True)
if cmd == "bake":
    seed, balls = int(args[2]), int(args[3])
    kind = args[4] if len(args) > 4 else "galton"
    theme = args[5] if len(args) > 5 else ""
    frames = 720
    extra = {}
    if kind == "crush":
        facts = C.build(seed=seed)
        events, end = C.impacts(frames)
        C.stage(seed, end)
        fps, count, extra = C.FPS, facts["count"], {"rounds": facts["rounds"], "colour": facts["colour"]}
    elif kind == "cans":
        facts = CA.build(seed=seed)
        events, end = CA.impacts(frames)
        CA.stage(seed, end)
        fps, count, extra = CA.FPS, facts["count"], {"rounds": facts["rounds"]}
    elif kind == "stairs":
        facts = ST.build(seed=seed)
        events, end = ST.impacts(frames)
        ST.stage(seed, end)
        fps, count, extra = ST.FPS, facts["count"], {"rounds": facts["rounds"]}
    elif kind == "funnel":
        facts = FU.build(seed=seed)
        events, end = FU.impacts(frames)
        FU.stage(seed, end)
        fps, count, extra = FU.FPS, facts["count"], {"rounds": facts["rounds"]}
    elif kind == "wheel":
        facts = WH.build(seed=seed)
        events, end = WH.impacts(frames)
        WH.stage(seed, end)
        fps, count, extra = WH.FPS, facts["count"], {"rounds": facts["rounds"]}
    elif kind == "dice":
        facts = DI.build(seed=seed)
        events, end = DI.impacts(frames)
        DI.stage(seed, end)
        fps, count, extra = DI.FPS, facts["count"], {"rounds": facts["rounds"]}
    elif kind == "billiards":
        facts = BI.build(seed=seed)
        events, end = BI.impacts(frames)
        BI.stage(seed, end)
        fps, count, extra = BI.FPS, facts["count"], {"rounds": facts["rounds"]}
    elif kind == "cradle":
        facts = CR.build(seed=seed)
        events, end = CR.impacts(frames)
        CR.stage(seed, end)
        fps, count, extra = CR.FPS, facts["count"], {"rounds": facts["rounds"]}
    elif kind == "scale":
        facts = SC.build(seed=seed)
        events, end = SC.impacts(frames)
        SC.stage(seed, end)
        fps, count, extra = SC.FPS, facts["count"], {"rounds": facts["rounds"]}
    elif kind == "spiral":
        facts = SP.build(seed=seed)
        events, end = SP.impacts(frames)
        SP.stage(seed, end)
        fps, count, extra = SP.FPS, facts["count"], {"rounds": facts["rounds"]}
    elif kind == "jar":
        facts = JA.build(seed=seed)
        events, end = JA.impacts(frames)
        JA.stage(seed, end)
        fps, count, extra = JA.FPS, facts["count"], {"rounds": facts["rounds"]}
    elif kind == "towers":
        facts = TW.build(seed=seed)
        events, end = TW.impacts(frames)
        TW.stage(seed, end)
        fps, count, extra = TW.FPS, facts["count"], {"rounds": facts["rounds"]}
    elif kind == "press":
        facts = PR.build(seed=seed)
        events, end = PR.impacts(900)
        PR.stage(seed, end)
        fps, count, extra = PR.FPS, facts["count"], {"things": facts["things"]}
    elif kind in ("liquids", "pour"):
        mod = L if kind == "liquids" else PO
        facts = mod.build(seed=seed, frames=900)
        events, end = mod.impacts(900)
        mod.stage(seed, end)
        fps, count, extra = mod.FPS, facts["count"], {"liquids": facts["liquids"]}
    elif kind == "dominoes":
        facts = D.build(seed=seed, frames=frames, hue=(seed * 0.137) % 1.0)
        events, last = D.impacts(frames)
        end = min(frames, last + int(3.5 * D.FPS))  # the camera rises for the whole spiral at the end
        D.stage(seed, end)
        fps, count = D.FPS, facts["count"]
    else:
        G.build(seed=seed, balls=balls, frames=frames, hue=(seed * 0.137) % 1.0)
        events, _ = G.impacts(frames)
        last_hit = max((e[0] for e in events), default=frames / G.FPS)
        end = min(frames, int(last_hit * G.FPS) + int(1.5 * G.FPS))  # a calm moment after the last marble lands
        G.stage(seed)
        fps, count = G.FPS, balls
        G.sort_colours(end, theme)  # Dec 8: they end perfectly sorted by colour, a rainbow across the bins
        extra = {"sorted": True}
        if theme == "xmas":
            from render_engines.satisfy import xmas

            xmas.apply(bpy.context.scene, G.W, G.H, G.GAP, end, seed, recolour=False)
    sc = bpy.context.scene
    sc.frame_end = end
    if os.environ.get("SATISFY_LOOK", "1") != "0":
        from render_engines.satisfy import look

        look.apply(sc)  # Dec 7: real materials, sky, rounded edges, depth of field and colour grade
    # Dec 10: the textures and the sky were only on the bake machine, so the 12 render machines drew every scanned
    # surface in Blender's "missing image" magenta (the jar video). Now they travel inside scene.blend.
    for im in bpy.data.images:
        if im.source == "FILE" and not im.packed_file and im.filepath:
            try:
                im.pack()
            except RuntimeError as e:
                print("pack skipped:", im.name, e)
    bpy.ops.wm.save_as_mainfile(filepath=str(work / "scene.blend"))
    plan = {
        "kind": kind,
        "seed": seed,
        "balls": count,
        "fps": fps,
        "frames": end,
        "impacts": [e for e in events if e[0] * fps <= end],
        "theme": theme,
        **extra,
    }
    (work / "plan.json").write_text(json.dumps(plan))
    print("BAKED", kind, seed, count, end, len(plan["impacts"]))
elif cmd == "render":
    first, last = int(args[2]), int(args[3])
    bpy.ops.wm.open_mainfile(filepath=str(work / "scene.blend"))
    sc = bpy.context.scene
    lost = [
        im
        for im in bpy.data.images
        if im.source == "FILE" and not im.packed_file and not os.path.exists(bpy.path.abspath(im.filepath))
    ]
    trees = [m.node_tree for m in bpy.data.materials if m.use_nodes]
    trees += [w.node_tree for w in bpy.data.worlds if w.use_nodes]
    for im in lost:  # never render magenta: a texture that is not here falls back to its plain colour
        for nt in trees:
            for n in [n for n in nt.nodes if n.type in ("TEX_IMAGE", "TEX_ENVIRONMENT") and n.image == im]:
                nt.nodes.remove(n)
        print("missing texture, plain colour instead:", im.name)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    # Dec 11 ("mejora infinitamente los gráficos"): more samples where the picture needs them (adaptive), deeper
    # light paths for the glass, a camera-like motion blur on everything that moves, no fireflies.
    sc.cycles.samples = int(os.environ.get("SATISFY_SAMPLES", "32"))
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.max_bounces, sc.cycles.transmission_bounces, sc.cycles.glossy_bounces = 12, 12, 6
    sc.cycles.blur_glossy = 0.5
    sc.cycles.sample_clamp_indirect = 8
    sc.render.use_motion_blur = os.environ.get("SATISFY_BLUR", "1") != "0"
    sc.render.motion_blur_shutter = 0.35
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.image_settings.file_format = "PNG"
    out = work / "frames"
    out.mkdir(exist_ok=True)
    for f in range(first, last + 1):
        sc.frame_set(f)
        sc.render.filepath = str(out / f"{f:05d}.png")
        bpy.ops.render.render(write_still=True)
    print("RENDERED", first, last)
