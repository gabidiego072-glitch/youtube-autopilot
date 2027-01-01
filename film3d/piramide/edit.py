"""frames + mix.wav -> video.mp4 with captions. python edit.py FRAMES_DIR OUT_DIR"""

import pathlib
import sys

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.lib.cut import cut  # noqa: E402

PAD = [0.60, 1.00, 1.35, 2.00, 1.10, 1.60, 1.70, 2.10]
KEY = {"cien", "atrapado", "pirámide", "momia", "persigue", "uno", "puerta", "cierra", "mueve", "diez", "frío", "mantita", "treinta", "sigue", "sesenta", "pillado", "solo", "sitio", "dormir", "tirar"}
cut(H, sys.argv[1], sys.argv[2], PAD, KEY)
