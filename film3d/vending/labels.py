"""The wrappers of the invented snacks -> tex/*.jpg. Run once: .venv/bin/python film3d/vending/labels.py"""

import math
import pathlib
import random

from PIL import Image, ImageDraw, ImageFont

H = pathlib.Path(__file__).resolve().parent
FONT = str(H.parents[1] / "cartoon2d/lib/fonts/LuckiestGuy.ttf")
W, T = 512, 704


def star(d, x, y, r, n, k, c, a0=0.0):
    d.polygon([(x + (r if i % 2 else r * k) * math.cos(a0 + math.pi * i / n), y + (r if i % 2 else r * k) * math.sin(a0 + math.pi * i / n)) for i in range(2 * n)], fill=c)


def label(name, text, c0, c1, accent, art, size=104):
    im = Image.new("RGB", (W, T), c0)
    d = ImageDraw.Draw(im)
    for i in range(24):  # rays
        a = 2 * math.pi * i / 24
        d.polygon([(256, 420), (256 + 900 * math.cos(a), 420 + 900 * math.sin(a)), (256 + 900 * math.cos(a + 0.13), 420 + 900 * math.sin(a + 0.13))], fill=c1)
    d.rectangle((0, 0, W, 52), fill=accent)
    d.rectangle((0, T - 52, W, T), fill=accent)
    art(d)
    t = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    q = ImageDraw.Draw(t)
    f = ImageFont.truetype(FONT, size)
    w = q.textlength(text, font=f)
    q.text(((W - w) / 2, 80), text, font=f, fill="white", stroke_width=14, stroke_fill="#1b1230")
    q.text(((W - w) / 2, 80), text, font=f, fill="white", stroke_width=3, stroke_fill=accent)
    t = t.rotate(7, resample=Image.BICUBIC)
    im.paste(t, (0, 30), t)
    im.save(H / "tex" / f"{name}.jpg", quality=92)


def chips(c, e):
    def art(d):
        r = random.Random(4)
        for x, y, a in ((150, 500, 70), (350, 480, 80), (250, 560, 92), (230, 430, 78), (400, 590, 60), (110, 600, 58)):
            d.ellipse((x - a, y - a * 0.72, x + a, y + a * 0.72), fill=e)
            d.ellipse((x - a + 9, y - a * 0.72 + 7, x + a - 9, y + a * 0.72 - 11), fill=c)
            for _ in range(9):
                u, v = r.uniform(-0.6, 0.6) * a, r.uniform(-0.4, 0.4) * a
                d.ellipse((x + u - 5, y + v - 5, x + u + 5, y + v + 5), fill=e)

    return art


def face(c, dark="#1b1230"):
    def art(d):
        star(d, 256, 470, 185, 12, 0.82, c)
        for k in (-1, 1):
            d.ellipse((256 + k * 62 - 34, 395, 256 + k * 62 + 34, 475), fill="white")
            d.ellipse((256 + k * 56 - 17, 418, 256 + k * 56 + 17, 462), fill=dark)
        d.chord((166, 430, 346, 590), 0, 180, fill=dark)
        d.chord((206, 520, 306, 590), 0, 180, fill="#ff6a7a")

    return art


def bubbles(c):
    def art(d):
        for x, y, r in ((170, 470, 88), (330, 420, 70), (330, 575, 82), (180, 620, 48), (430, 500, 44), (70, 560, 38)):
            d.ellipse((x - r, y - r, x + r, y + r), fill=c)
            d.ellipse((x - r * 0.6, y - r * 0.65, x - r * 0.1, y - r * 0.2), fill="white")

    return art


def choc(d):
    for i in range(3):
        for j in range(2):
            x, y = 110 + 100 * i, 410 + 92 * j
            d.rounded_rectangle((x, y, x + 92, y + 84), 14, fill="#5a2d16", outline="#3a1a0b", width=6)
            d.line((x + 16, y + 18, x + 70, y + 18), fill="#8a512c", width=8)


def cookie(d):
    d.ellipse((96, 330, 416, 650), fill="#8a5526")
    d.ellipse((106, 336, 406, 634), fill="#d99a52")
    for x, y in ((180, 410), (270, 380), (340, 450), (220, 500), (300, 550), (170, 560), (350, 540), (250, 440)):
        d.ellipse((x - 19, y - 17, x + 19, y + 17), fill="#4a2410")


(H / "tex").mkdir(exist_ok=True)
label("crunkle", "CRUNKLE", "#ffb81c", "#ffcf4d", "#e5342b", chips("#ffe07a", "#d98a1c"), 108)
label("puffalo", "PUFFALO", "#18a7a0", "#2cc4bb", "#0b4f6c", face("#ffb13d"), 108)
label("spicyo", "SPICY-O", "#e02a2a", "#f34a3c", "#2b0f3a", chips("#ff9a2e", "#a3260c"), 112)
label("bubbloo", "BUBBLOO", "#ff5fa8", "#ff82be", "#7a2bd0", bubbles("#ffd0ea"), 104)
label("chompo", "CHOMPO", "#4b2fc0", "#6244db", "#ffc62b", choc, 118)
label("kookoo", "KOOKOO", "#2f7be8", "#4f97fb", "#ffffff", cookie, 118)
label("limey", "LIMEY!", "#5cbf2a", "#7ad644", "#0d6b3a", face("#fff04d"), 124)
