"""frames + mix.wav -> video.mp4 with captions. python edit.py FRAMES_DIR OUT_DIR"""

import pathlib
import sys

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.lib.cut import cut  # noqa: E402

PAD = [0.50, 1.05, 0.95, 1.10, 1.05, 1.40, 1.35, 1.95]
KEY = {"cien", "faro", "luces", "olas", "torre", "uno", "diez", "gaviota", "cena", "veinte", "contesta", "cerca", "ventana", "gigante", "enamorado", "hijitos", "dos"}
cut(H, sys.argv[1], sys.argv[2], PAD, KEY)
