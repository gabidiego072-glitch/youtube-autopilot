"""Real scanned materials and real skies from Poly Haven (CC0: free for any use, YouTube included, no credit needed).

Dec 8: "no me creo que esto es lo máximo". Procedural colours only get so far; photographed textures (colour,
roughness and surface detail measured from real wood, concrete, plaster...) and photographed skies (HDRI) are
what make a render look like a photo. Files are downloaded once and cached; if the network fails, every helper
returns None/False and the caller keeps its procedural look, so a video never fails because of this.
"""

from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

API = "https://api.polyhaven.com/files/"
CACHE = Path(os.environ.get("ASSET_CACHE", Path.home() / ".cache" / "ytap-assets"))
UA = {"User-Agent": "ytap-render/1.0"}


def _get(url: str, dest: Path, timeout: float = 60) -> Path | None:
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
        tmp = dest.with_suffix(dest.suffix + ".part")
        tmp.write_bytes(data)
        tmp.replace(dest)
        return dest
    except Exception as e:  # noqa: BLE001 - no network: the caller falls back
        print("assets: could not get", url, e)
        return None


def _files(asset_id: str) -> dict | None:
    p = _get(API + asset_id, CACHE / "meta" / f"{asset_id}.json", timeout=30)
    if not p:
        return None
    try:
        return json.loads(p.read_text())
    except ValueError:
        p.unlink(missing_ok=True)
        return None


def texture_maps(asset_id: str, res: str = "2k") -> dict | None:
    """{'diff': path, 'rough': path, 'nor': path} for a Poly Haven texture, or None."""
    meta = _files(asset_id)
    if not meta:
        return None
    want = {"diff": "Diffuse", "rough": "Rough", "nor": "nor_gl"}
    out = {}
    for key, kind in want.items():
        try:
            url = meta[kind][res]["jpg"]["url"]
        except KeyError:
            continue
        p = _get(url, CACHE / "tex" / asset_id / Path(url).name)
        if p:
            out[key] = p
    return out if "diff" in out else None


def hdri_file(asset_id: str, res: str = "2k") -> Path | None:
    meta = _files(asset_id)
    if not meta:
        return None
    try:
        url = meta["hdri"][res]["hdr"]["url"]
    except KeyError:
        return None
    return _get(url, CACHE / "hdri" / Path(url).name, timeout=120)


def scanned(mat, asset_id: str, size: float, tint=None, rotate: float = 0.0, bump: float = 1.0) -> bool:
    """Turns a material into a real scanned one. `size` is how many scene units one copy of the texture covers.
    Box projection on object coordinates, so it works on meshes without UVs. Returns False (material untouched)
    when the files are not available."""
    maps = texture_maps(asset_id)
    if not maps:
        return False
    import bpy  # only inside Blender

    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return False
    for sock in ("Base Color", "Roughness", "Normal"):
        for ln in list(bsdf.inputs[sock].links):
            links.remove(ln)
    coord = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / size, 1 / size, 1 / size)
    mp.inputs["Rotation"].default_value = (0, 0, rotate)
    links.new(coord.outputs["Object"], mp.inputs["Vector"])

    def img(path, colour: bool):
        n = nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(path), check_existing=True)
        n.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        n.projection, n.projection_blend = "BOX", 0.25
        links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    diff = img(maps["diff"], True)
    colour = diff.outputs["Color"]
    if tint:
        mix = nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        links.new(colour, mix.inputs["A"])
        mix.inputs["B"].default_value = (*tint, 1)
        colour = mix.outputs["Result"]
    links.new(colour, bsdf.inputs["Base Color"])
    if "rough" in maps:
        links.new(img(maps["rough"], False).outputs["Color"], bsdf.inputs["Roughness"])
    if "nor" in maps and bump > 0:
        nm = nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = bump
        links.new(img(maps["nor"], False).outputs["Color"], nm.inputs["Color"])
        links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return True


def sky(scene, asset_id: str, strength: float = 1.0, rotation: float = 0.0) -> bool:
    """A photographed sky lights the whole scene (and shows behind it). False if not available."""
    path = hdri_file(asset_id)
    if not path:
        return False
    import bpy

    w = bpy.data.worlds.new("hdri")
    scene.world = w
    w.use_nodes = True
    nodes, links = w.node_tree.nodes, w.node_tree.links
    nodes.clear()
    coord = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, rotation)
    env = nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(path), check_existing=True)
    bg = nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    out = nodes.new("ShaderNodeOutputWorld")
    links.new(coord.outputs["Generated"], mp.inputs["Vector"])
    links.new(mp.outputs["Vector"], env.inputs["Vector"])
    links.new(env.outputs["Color"], bg.inputs["Color"])
    links.new(bg.outputs["Background"], out.inputs["Surface"])
    return True
