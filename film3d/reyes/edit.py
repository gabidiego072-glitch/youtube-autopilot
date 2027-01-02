"""frames + mix.wav -> video.mp4 with captions. python edit.py FRAMES_DIR OUT_DIR"""

import pathlib
import sys

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.lib.cut import cut  # noqa: E402

PAD = [0.55, 1.45, 1.35, 1.45, 0.95, 1.35, 1.75, 2.35]
KEY = {"reyes", "magos", "pierden", "puerta", "mapa", "revés", "camello", "roscón", "melchor", "haba", "cinco", "nada", "enseñas", "camino", "último", "regalo", "tiempo", "tuyo"}
cut(H, sys.argv[1], sys.argv[2], PAD, KEY)
