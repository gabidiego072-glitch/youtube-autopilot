"""Photographed kitchen things (Poly Haven, CC0) -> props.blend, ten times bigger (1 unit = 10 cm), standing on 0,0,0.
blender -b --python film3d/cocina/pack.py -- FOLDER_WITH_THE_MODELS"""

import sys
from pathlib import Path

import bpy
from mathutils import Matrix

D = Path(sys.argv[sys.argv.index("--") + 1])
bpy.ops.wm.read_factory_settings(use_empty=True)
WANT = {
    "strawberry_chocolate_cake": {"strawberry_chocolate_cake": "cake"},
    "food_apple_01": {"food_apple_01": "apple"},
    "lemon": {"lemon": "lemon"},
    "food_lime_01": {"food_lime_01": "lime"},
    "bananas": {"bananas_bunch": "bananas"},
    "croissant": {"croissant": "croissant"},
    "wooden_spoon": {"wooden_spoon": "spoon"},
    "wooden_cutting_board": {"wooden_cutting_board": "board"},
    "tea_set_01": {"tea_set_01_teapot_01": "teapot", "tea_set_01_teapot_01_lid": "lid", "tea_set_01_cup_small_01": "cup", "tea_set_01_saucer_circular_03": "saucer"},
    "brass_pan_01": {"brass_pan_01": "pan"},
    "brass_pot_01": {"brass_pot_01": "pot", "brass_pot_01_lid": "potlid"},
    "wooden_bowl_01": {"wooden_bowl_01": "bowl"},
    "metal_jug": {"metal_jug": "jug"},
    "potted_plant_04": {"potted_plant_04_pot": "plant_pot", "potted_plant_04_plant": "plant", "potted_plant_04_ground": "plant_ground"},
    "ceramic_vase_03": {"ceramic_vase_03": "vase"},
}
KEEP_Z = {"lid": "teapot", "potlid": "pot", "plant": "plant_pot", "plant_ground": "plant_pot"}  # they sit on another one
out, base = set(), {}
for a, names in WANT.items():
    with bpy.data.libraries.load(str(D / a / f"{a}.blend")) as (s, d):
        d.objects = [n for n in s.objects if n in names]
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o)
        o.parent = None
        n = names[o.name]
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.transform(Matrix.Scale(10, 4) @ o.matrix_basis)
        q = bpy.data.objects.new("P_" + n, me)
        out.add(q)
        c = [v.co for v in me.vertices]
        base[n] = [(min(v[i] for v in c), max(v[i] for v in c)) for i in range(3)]
        q["n"] = n
for q in out:
    n = q["n"]
    b = base[KEEP_Z.get(n, n)]
    cx, cy = (b[0][0] + b[0][1]) / 2, (b[1][0] + b[1][1]) / 2
    if n in ("lid", "teapot"):  # the axis of the pot is the axis of its lid
        b2 = base["lid"]
        cx, cy = (b2[0][0] + b2[0][1]) / 2, (b2[1][0] + b2[1][1]) / 2
    if n == "cup":
        cy = b[1][0] + (b[0][1] - b[0][0]) / 2
    q.data.transform(Matrix.Translation((-cx, -cy, -b[2][0])))
    c = [v.co for v in q.data.vertices]
    print("PROP", n, [round(min(v[i] for v in c), 2) for i in range(3)], [round(max(v[i] for v in c), 2) for i in range(3)])
T = Path(bpy.app.tempdir)
for im in list(bpy.data.images):
    if not im.size[0]:
        continue
    big = 2048 if "diff" in im.name and any(w in im.name for w in ("cake", "tea_set")) else 1024
    if im.size[0] > big:
        im.scale(big, max(1, im.size[1] * big // im.size[0]))
    im.filepath_raw, im.file_format = str(T / (im.name.split(".")[0] + ".jpg")), "JPEG"
    im.save()
    im.source = "FILE"
bpy.ops.file.pack_all()
bpy.data.libraries.write(str(Path(__file__).parent / "props.blend"), out, compress=True)
