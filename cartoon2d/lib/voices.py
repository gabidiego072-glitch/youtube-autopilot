"""Voices for an episode: lines.json -> vo/<i>.wav (trimmed, loudness-matched) + amp.json (lip-sync).

lines.json is a list of [speaker, text]. Speakers and their Kokoro voices are in CAST below;
an episode can add or override them in cast.json ({"X": ["am_adam", 1.0, "en-us", 1.05, 0.97]}).
Run inside the episode folder:  python ../../lib/voices.py
"""
import json, os, subprocess, pathlib
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

# speaker: (voice, speed, lang, pitch factor, tempo after pitch)
CAST = {
    "N": ("am_michael", 1.0, "en-us", 1.0, 1.0),     # narrator
    "T": ("bm_george", 1.0, "en-gb", 1.0, 1.0),      # grown-up man (teacher)
    "V": ("am_fenrir", 1.0, "en-us", 0.94, 1.04),    # older man (vendor, grandpa)
    "M": ("am_puck", 1.02, "en-us", 1.19, 0.9),      # Max (kid)
    "Z": ("af_bella", 1.0, "en-us", 1.1, 0.95),      # Zoe (kid)
    "W": ("af_heart", 1.0, "en-us", 1.0, 1.0),       # grown-up woman
}
if os.path.exists("cast.json"):
    CAST.update({k: tuple(v) for k, v in json.load(open("cast.json")).items()})
MD = os.environ.get("KOKORO_MODEL_DIR", str(pathlib.Path(__file__).resolve().parents[2] / "models" / "kokoro"))
k = Kokoro(f"{MD}/kokoro-v1.0.onnx", f"{MD}/voices-v1.0.bin")
os.makedirs("vo", exist_ok=True)
amps = []
for i, (who, text) in enumerate(json.load(open("lines.json"))):
    if not text.strip():  # silent shot: a tiny silence keeps the shot/line numbering
        sf.write(f"vo/{i}.wav", np.zeros((4410, 2)), 44100); amps.append([0.0] * 3); print(i, "(silent)"); continue
    v, sp, lg, pitch, tempo = CAST[who]
    a, sr = k.create(text, voice=v, speed=sp, lang=lg)
    sf.write(f"vo/raw{i}.wav", a, sr)
    af = []
    if pitch != 1.0:
        af.append(f"asetrate={int(sr * pitch)},aresample={sr}")
    if tempo != 1.0:
        af.append(f"atempo={tempo}")
    af += ["silenceremove=start_periods=1:start_threshold=-45dB",
           "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
           "loudnorm=I=-16:TP=-1.5"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"vo/raw{i}.wav", "-af", ",".join(af), "-ar", "44100", f"vo/{i}.wav"], check=True)
    os.remove(f"vo/raw{i}.wav")
    x, r = sf.read(f"vo/{i}.wav")
    if x.ndim > 1:
        x = x.mean(1)
    hop = r // 30
    rms = np.array([np.sqrt(np.mean(x[j:j + hop] ** 2)) for j in range(0, len(x) - hop + 1, hop)] or [0.0])
    p95 = np.percentile(rms, 95) or 1.0
    amps.append([round(float(min(1, v / p95)), 3) for v in rms])
    print(i, who, f"{len(x) / r:.2f}s", text)
json.dump(amps, open("amp.json", "w"))
