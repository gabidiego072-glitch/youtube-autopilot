"""frames + mix.wav -> video.mp4 with captions. python edit.py FRAMES_DIR OUT_DIR"""

import pathlib
import sys

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.lib.cut import cut  # noqa: E402

PAD = [0.40, 0.34, 0.42, 0.36, 0.44, 0.40, 0.42, 0.44, 0.40, 0.36, 0.95]
KEY = {"sin", "luna", "brócoli", "trescientas", "saltito", "cenar", "robot", "barrer", "balón", "vuelta", "noche", "calorcito", "sos", "barre", "dibujas", "alguien", "ti", "puerta", "cohete", "abres", "uno", "diez", "veinte", "treinta", "cincuenta", "setenta", "cien"}
cut(H, sys.argv[1], sys.argv[2], PAD, KEY)
