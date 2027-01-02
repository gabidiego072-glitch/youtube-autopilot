"""Draws map.jpg, the map of the Kings. Run once."""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw


def mapjpg():
    p = Path(__file__).parent / "map.jpg"
    im = Image.new("RGB", (900, 660), "#ecd39a")
    d = ImageDraw.Draw(im)
    rng = random.Random(3)
    for _ in range(260):
        x, y, r = rng.randrange(900), rng.randrange(660), rng.randrange(3, 30)
        d.ellipse((x - r, y - r, x + r, y + r), outline="#e2c588")
    d.rectangle((16, 16, 884, 644), outline="#9a6a34", width=9)
    for x, y, c in ((150, 250, "#c9482f"), (330, 190, "#2f7fb0"), (520, 260, "#3f9a4f"), (250, 470, "#b0762a"), (620, 500, "#8a3fa0")):
        d.rectangle((x - 46, y - 30, x + 46, y + 50), fill="#fff3d0", outline="#5a3a1c", width=6)
        d.polygon([(x - 64, y - 26), (x, y - 92), (x + 64, y - 26)], fill=c, outline="#5a3a1c")
        d.rectangle((x - 13, y + 8, x + 13, y + 50), fill="#5a3a1c")
    pts = [(80, 560), (170, 380), (300, 330), (420, 390), (520, 420), (640, 350), (740, 250)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for i in range(0, 5):
            a, b = i / 5, (i + 0.55) / 5
            d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill="#d3202a", width=13)
    d.polygon([(790 + (70 if i % 2 == 0 else 28) * math.sin(math.pi * i / 5), 170 - (70 if i % 2 == 0 else 28) * math.cos(math.pi * i / 5)) for i in range(10)], fill="#f2b51d", outline="#8a5a14")
    im.save(p)


mapjpg()
