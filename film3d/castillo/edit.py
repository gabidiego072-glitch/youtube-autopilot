"""frames + mix.wav -> video.mp4 with captions. python edit.py FRAMES_DIR OUT_DIR"""

import pathlib
import sys

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.lib.cut import cut  # noqa: E402

PAD = [0.40, 0.42, 0.42, 0.42, 0.50, 0.42, 0.42, 0.55, 0.65, 0.45, 1.0]
KEY = {"castillo", "tú", "asedio", "puerta", "queso", "gallina", "cien", "cascos", "escobas", "catapulta", "calabazas", "cena", "ariete", "atrás", "general", "nieva", "sopa", "leña", "nadie", "ataca", "cucharas", "algo", "horizonte", "cierras", "pones", "más", "uno", "diez", "veinte", "cuarenta", "sesenta", "setenta"}
cut(H, sys.argv[1], sys.argv[2], PAD, KEY)
