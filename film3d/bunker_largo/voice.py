"""story.py -> vo/<i>.wav (Kokoro, Spanish) and vo/len.json (seconds). Only makes the lines that changed."""

import hashlib
import json
import os
import pathlib
import subprocess
import sys

import soundfile as sf
from kokoro_onnx import Kokoro

R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R))
from film3d.bunker_largo.story import LINES  # noqa: E402

MD = os.environ.get("KOKORO_MODEL_DIR", str(R / "models" / "kokoro"))
k = Kokoro(f"{MD}/kokoro-v1.0.onnx", f"{MD}/voices-v1.0.bin")
VO = pathlib.Path(__file__).parent / "vo"
VO.mkdir(exist_ok=True)
# voice, speed, pitch (semitones)
WHO = {"n": ("ef_dora", 1.04, 0), "s": ("em_alex", 1.08, -2.5), "g": ("ef_dora", 1.02, 4.5), "b": ("em_alex", 1.0, 1.5)}
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
log = VO / "made.json"
old = json.loads(log.read_text()) if log.exists() else {}
new, L = {}, []
for q, (_i, _k, who, text) in enumerate(LINES):
    v, sp, pit = WHO[who]
    h = hashlib.md5(f"{text}{v}{sp}{pit}".encode()).hexdigest()[:10]
    out = VO / f"{q}.wav"
    keep = {x: (VO / f"{n}.wav") for n, x in old.items()}
    if old.get(str(q)) != h or not out.exists():
        a, sr = k.create(text, voice=v, speed=sp, lang="es")
        sf.write(VO / "raw.wav", a, sr)
        f = 2 ** (pit / 12)
        shift = f"asetrate={int(sr * f)},aresample=48000,atempo={1 / f:.4f}," if pit else ""
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(VO / "raw.wav"), "-af", f"{shift}{TRIM},loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-ac", "1", str(out)], check=True)  # fmt: skip
    _ = keep
    new[str(q)] = h
    x, r = sf.read(out)
    L.append(round(len(x) / r, 2))
(VO / "raw.wav").unlink(missing_ok=True)
log.write_text(json.dumps(new))
(VO / "len.json").write_text(json.dumps(L))
from film3d.bunker_largo.story import FPS, SHOTS, timing  # noqa: E402

film, act = timing()
print("shots", len(SHOTS), "speech", round(sum(L), 1), "film", round(film / FPS, 1), "s", film, "frames", {a: round(n / FPS, 1) for a, n in act.items()})
