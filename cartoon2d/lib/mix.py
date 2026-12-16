"""Mix vo/*.wav (placed at timeline.json 'vo' times) + music.wav + sfx.wav -> audio.wav at -14 LUFS.
Music is ducked under the voices (sidechain). Run inside the episode folder after render.js wrote timeline.json."""
import json, subprocess, glob
T = json.load(open("timeline.json")); n = len(T["vo"]); tot = T["total"]
ins, f, labels = [], "", ""
for i, t in enumerate(T["vo"]):
    ins += ["-i", f"vo/{i}.wav"]
    f += f"[{i}]adelay={int(t * 1000)}:all=1,aformat=channel_layouts=stereo:sample_rates=44100[v{i}];"; labels += f"[v{i}]"
ins += ["-i", "music.wav", "-i", "sfx.wav"]
f += (f"{labels}amix=inputs={n}:normalize=0,asplit=2[vo][key];[{n}]aformat=channel_layouts=stereo:sample_rates=44100[mu];"
      f"[mu][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350:makeup=1[md];[md]volume=0.5[m2];[{n + 1}]volume=0.9[fx];"
      f"[vo][m2][fx]amix=inputs=3:normalize=0,atrim=0:{tot:.2f},afade=t=out:st={tot - 0.6:.2f}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", f, "-map", "[out]", "-ar", "44100", "audio.wav"], check=True)
print("audio.wav", tot)
