"""lines.json -> vo/<i>.wav (Kokoro, Spanish) and vo/len.json (seconds)."""

import json, os, pathlib, subprocess
import soundfile as sf
from kokoro_onnx import Kokoro

R = pathlib.Path(__file__).resolve().parents[2]
MD = os.environ.get("KOKORO_MODEL_DIR", str(R / "models" / "kokoro"))
k = Kokoro(f"{MD}/kokoro-v1.0.onnx", f"{MD}/voices-v1.0.bin")
H = pathlib.Path(__file__).parent
(H / "vo").mkdir(exist_ok=True)
L = []
for i, t in enumerate(json.loads((H / "lines.json").read_text())):
    a, sr = k.create(t.replace("SOS", "ese, o, ese"), voice="ef_dora", speed=1.12, lang="es")
    sf.write(H / "vo/raw.wav", a, sr)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(H / "vo/raw.wav"),
            "-af",
            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5",
            "-ar",
            "48000",
            "-ac",
            "1",
            str(H / f"vo/{i}.wav"),
        ],
        check=True,
    )
    x, r = sf.read(H / f"vo/{i}.wav")
    L.append(round(len(x) / r, 2))
(H / "vo/raw.wav").unlink()
(H / "vo/len.json").write_text(json.dumps(L))
print(L, sum(L))
