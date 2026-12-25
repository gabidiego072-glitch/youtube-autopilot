"""Cut it together: python film3d/tren/edit.py FRAMES OUT (OUT/mix.wav from audio.py) -> OUT/video.mp4"""

import pathlib
import sys

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.lib.cut import cut  # noqa: E402

PAD = [0.40, 0.55, 0.55, 0.62, 0.50, 0.55, 0.55, 0.60, 0.75, 0.65, 1.20]
KEY = {"cien", "cabra", "freno", "bufanda", "misma", "vaca", "túnel", "gorra", "para", "gigante", "juguete", "cuerda"}
cut(H, sys.argv[1], sys.argv[2], PAD, KEY)
