"""Finds single frames that look wrong: python film3d/lib/glitch.py OUT.jpg FRAMES [FRAMES2 ...]
FRAMES is a folder of NNNN.jpg; with several, the last ones win (a repeated batch over the first). A frame is listed
when it differs from BOTH its neighbours in the same place, much more than the frames around it do: a wall that turns
black, a streak across the sky. OUT.jpg shows each one between its neighbours: most are cuts between shots, look at them.
The cause is always the same: something that jumps from one place to another, painted by the motion blur. The cure is to
render that frame without blur (the `firsts` of studio.render, SHARP in bunker_largo/render.py). Needs numpy and Pillow."""

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def small(p):
    im = Image.open(p)
    im.draft("RGB", (320, 320))
    return np.asarray(im.convert("RGB").resize((128, 72) if im.width > im.height else (72, 128), Image.BOX), np.float32)


def odd(files):
    n = sorted(files)
    with Pool(4) as p:
        v = p.map(small, [files[f] for f in n], 24)
    part = {}
    for (f0, a), (f, b), (f1, c) in zip(zip(n, v, strict=True), zip(n[1:], v[1:], strict=True), zip(n[2:], v[2:], strict=True), strict=False):
        if f1 - f0 == 2:
            over = np.maximum(0, b - np.maximum(a, c)).max(2)
            under = np.maximum(0, np.minimum(a, c) - b).max(2)
            part[f] = ((over > 28) | (under > 28)).mean() * 100
    alone = {f: x - max(part.get(f - 1, 0), part.get(f + 1, 0)) for f, x in part.items()}
    return sorted((f for f, x in alone.items() if x > 2.2), key=lambda f: -alone[f]), alone


if __name__ == "__main__":
    files = {int(p.stem): p for d in sys.argv[2:] for p in sorted(Path(d).glob("[0-9]*.jpg"))}
    found, alone = odd(files)
    print(len(files), "frames;", len(found), "to look at:", " ".join(f"{f}(+{alone[f]:.0f})" for f in found))
    pics = found[:40]
    if pics:
        w, h = Image.open(files[pics[0]]).size
        h = round(266 * h / w)
        sheet = Image.new("RGB", (6 * 266, -(-len(pics) // 2) * h))
        for i, f in enumerate(pics):
            for k in (-1, 0, 1):
                im = Image.open(files[f + k]).resize((266, h), Image.LANCZOS)
                if k == 0:
                    ImageDraw.Draw(im).text((4, 2), str(f), fill="#ff0", stroke_width=2, stroke_fill="#000")
                sheet.paste(im, ((i % 2 * 3 + k + 1) * 266, i // 2 * h))
        sheet.save(sys.argv[1], quality=88)
