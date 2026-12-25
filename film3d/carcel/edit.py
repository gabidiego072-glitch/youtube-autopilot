"""frames + mix.wav -> video.mp4 with captions. python edit.py FRAMES_DIR OUT_DIR"""

import pathlib
import sys

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.lib.cut import cut  # noqa: E402

PAD = [0.34, 0.46, 0.52, 0.62, 0.55, 0.60, 0.72, 0.62, 0.66, 0.72]
KEY = {"cárcel", "cuchara", "póster", "rascar", "dedo", "guardia", "paloma", "tapa", "tierra", "colchón", "parte", "cucharón", "túnel", "alguien", "abuelo", "tenedor", "luz", "despacho", "cien", "uno", "diez", "treinta", "cincuenta", "setenta", "grita"}
cut(H, sys.argv[1], sys.argv[2], PAD, KEY)
