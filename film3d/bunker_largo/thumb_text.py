"""python film3d/bunker_largo/thumb_text.py RENDER.jpg OUT.png : the question on the wall, big enough for a phone (1280 x 720)."""

import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1280, 720
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
im = Image.open(sys.argv[1]).convert("RGB").resize((W, H), Image.LANCZOS)
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.18)).enhance(1.06)


def text(im, xy, s, size, fill, edge=14, turn=0, anchor="mm"):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text(xy, s, font=ImageFont.truetype(FONT, size), fill=fill, anchor=anchor, stroke_width=edge, stroke_fill="#120b08")
    lay = lay.rotate(turn, center=xy, resample=Image.BICUBIC)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 170), (8, 12), lay.getchannel("A"))
    im = Image.alpha_composite(im.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(9)))
    return Image.alpha_composite(im, lay).convert("RGB")


im = text(im, (640, 330), "?", 430, "#ffd23c", 20, 6)
im = text(im, (640, 628), "¿QUIÉN LLAMA?", 118, "#ffffff", 14, 1.5)
im.save(sys.argv[2])
