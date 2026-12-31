"""frames + mix.wav -> video.mp4 with captions. python edit.py FRAMES_DIR OUT_DIR"""

import pathlib
import sys

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.lib.cut import cut  # noqa: E402

PAD = [0.75, 1.15, 1.20, 1.25, 1.25, 1.45, 1.20, 1.70]
KEY = {"cien", "polizón", "pirata", "barril", "mira", "uno", "pilla", "agua", "diez", "mano", "cena", "treinta", "sombra", "gigante", "sesenta", "encontrado", "capitán", "loro", "piratas", "polizones", "timón", "nadie", "puerto"}
cut(H, sys.argv[1], sys.argv[2], PAD, KEY)
