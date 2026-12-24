"""Real things (Poly Haven, CC0) -> props.blend, in metres, each thing standing on 0,0,0.
blender -b --python film3d/submarino/pack.py -- FOLDER_WITH_THE_MODELS"""

import re
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

D = Path(sys.argv[sys.argv.index("--") + 1])
# name: (model, which of its objects, biggest texture, scale)
WANT = {
    "lampbar": ("caged_hanging_light", "", 512, 1),
    "sconce": ("industrial_caged_sconce", "sconce_a$", 512, 1),
    "buoy": ("lifebuoy", "", 256, 1),
    **{f"pipe{i}": ("modular_industrial_pipes_01", f"pipe0{i}$", 512, 1) for i in range(1, 9)},
    "toolbox": ("metal_toolbox", "", 512, 1),
    "ammo": ("old_military_crate", "crate_(a|lid_a|latch_a|loop_a)$", 512, 1),
    "box": ("wooden_crate_01", "", 512, 1),
    "chestlow": ("treasure_chest", "bottom|handle|lock", 512, 1),
    "chestlid": ("treasure_chest", "lid", 512, 1),
    "cannon": ("cannon_01", "barrel|frame|wheel_|pusher", 512, 1),
    "rock1": ("rock_moss_set_01", "rock01", 512, 1),
    "rock2": ("rock_moss_set_01", "rock04", 512, 1),
    "rock3": ("rock_moss_set_01", "rock06", 512, 1),
    "boulder2": ("namaqualand_boulder_02", "LOD2", 512, 1),
    "boulder3": ("namaqualand_boulder_03", "LOD2", 512, 1),
    "boulder5": ("namaqualand_boulder_05", "LOD1", 512, 1),
    "shell": ("lambis_shell", "", 512, 1),
    "radio": ("vintage_radio_transceiver", "transceiver$|antenna$|dial$|speaker$|microphone$", 512, 1),
    "pan": ("brass_pan_01", "", 512, 1),
    "bucket": ("wooden_bucket_01", "", 512, 1),
    "boots": ("rubber_boots", "boots_(l|r)_LOD0", 256, 1),
}
bpy.ops.wm.read_factory_settings(use_empty=True)
out, loaded, limit = set(), {}, {}
for n, (a, pat, tex, k) in WANT.items():
    if a not in loaded:
        had = set(bpy.data.images)
        with bpy.data.libraries.load(str(D / a / f"{a}.blend")) as (s, d):
            d.objects = list(s.objects)
        loaded[a] = [o for o in d.objects if o and o.type in ("MESH", "CURVE")]
        for o in d.objects:
            if o:
                bpy.context.scene.collection.objects.link(o)
        for im in set(bpy.data.images) - had:
            limit[im.name] = tex
        for o in loaded[a]:
            for m in list(o.modifiers):
                if m.type in ("SUBSURF", "DISPLACE") and a.startswith("decorative"):
                    o.modifiers.remove(m)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    new = []
    for o in loaded[a]:
        x = o.matrix_world.translation.x
        if isinstance(pat, int):
            if not (0.314 * pat <= x < 0.314 * (pat + 1)) or "book" not in o.name:
                continue
        elif not re.search(pat, o.name):
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(Matrix.Scale(k, 4) @ o.matrix_world)
        if len(me.polygons):
            new.append(bpy.data.objects.new("tmp", me))
    for q in new:
        bpy.context.scene.collection.objects.link(q)
        if q.data.uv_layers:  # the layers must have one name, or joining keeps only the first one's
            q.data.uv_layers.active.name = "UVMap"
    with bpy.context.temp_override(active_object=new[0], selected_editable_objects=new, object=new[0]):
        if len(new) > 1:
            bpy.ops.object.join()
    q = new[0]
    q.name = q.data.name = "P_" + n
    c = [v.co for v in q.data.vertices]
    lo, hi = [min(v[i] for v in c) for i in range(3)], [max(v[i] for v in c) for i in range(3)]
    q.data.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    out.add(q)
    print("PROP", n, len(q.data.polygons), [round(hi[i] - lo[i], 3) for i in range(3)], flush=True)
T = Path(bpy.app.tempdir)
used = set()
for q in out:
    for m in q.data.materials:
        for g in [m.node_tree] if m and m.use_nodes else []:
            todo = [g]
            while todo:
                t = todo.pop()
                for node in t.nodes:
                    if node.type == "TEX_IMAGE" and node.image:
                        used.add(node.image)
                    elif node.type == "GROUP" and node.node_tree:
                        todo.append(node.node_tree)
for im in list(bpy.data.images):
    if im not in used or not im.size[0]:
        continue
    big = limit.get(im.name, 512)
    if not re.search("diff|col", im.name, re.I):
        big = min(big, 512)
    if im.size[0] > big:
        im.scale(big, max(1, im.size[1] * big // im.size[0]))
    im.filepath_raw, im.file_format = str(T / (re.sub(r"\W", "_", im.name) + ".jpg")), "JPEG"
    im.save()
    im.source = "FILE"
    im.pack()
bpy.data.libraries.write(str(Path(__file__).parent / "props.blend"), out, compress=True)
