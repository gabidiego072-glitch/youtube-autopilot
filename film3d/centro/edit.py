"""frames + mix.wav -> video.mp4 with captions. python edit.py FRAMES_DIR OUT_DIR"""

import pathlib
import sys

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.lib.cut import cut  # noqa: E402

PAD = [0.50, 0.95, 0.75, 1.00, 1.05, 0.70, 1.15, 1.75]
KEY = {"cien", "nadie", "uno", "todo", "diez", "cama", "cara", "guarda", "maniquí", "ratón", "cuarenta", "palomitas", "migas", "campaña", "vive", "maniquíes", "postre"}
cut(H, sys.argv[1], sys.argv[2], PAD, KEY)
