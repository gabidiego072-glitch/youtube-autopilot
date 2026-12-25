"""frames + mix.wav -> video.mp4 with captions. python edit.py FRAMES_DIR OUT_DIR"""

import pathlib
import sys

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.lib.cut import cut  # noqa: E402

PAD = [0.40, 0.45, 0.62, 0.55, 0.62, 0.45, 0.70, 0.55, 0.65, 0.50, 1.15]
KEY = {"naufragaras", "isla", "desierta", "palmera", "cangrejo", "cien", "zapatos", "muda", "coco", "piedra", "nada", "cabeza", "clic", "pican", "pesca", "tú", "botella", "mensaje", "pizza", "tormenta", "balsa", "misma", "enciende", "ronca", "barco", "mueve", "tortuga", "subes", "ella", "uno", "diez", "veinte", "cuarenta", "cincuenta", "setenta", "noventa"}
cut(H, sys.argv[1], sys.argv[2], PAD, KEY)
