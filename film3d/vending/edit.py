"""frames + mix.wav -> video.mp4 with captions. python edit.py FRAMES_DIR OUT_DIR"""

import json, pathlib, re, subprocess, sys

H = pathlib.Path(__file__).resolve().parent
FR, OUT = map(pathlib.Path, sys.argv[1:3])
LEN = json.loads((H / "vo/len.json").read_text())
L = json.loads((H / "lines.json").read_text())
src = (H / "shots.py").read_text()
PAD, SAY = (json.loads("[" + re.search(rf"\b{n} = \[(.+?)\]", src).group(1) + "]") for n in ("PAD", "SAY"))
COL = {"N": "&H4CD8FF&", "M": "&H2A8CFF&", "Z": "&HFF86B4&", "B": "&H7CE88C&"}  # the word being said, in its speaker's colour


def ts(x):
    return f"{int(x // 3600)}:{int(x // 60) % 60:02d}:{x % 60:05.2f}"


ev, t = [], 0.0
for i, ((who, line), n, p) in enumerate(zip(L, LEN, PAD)):
    a = t + SAY[i]
    words = line.upper().split()
    w = [len(re.sub(r"\W", "", x)) + 1.6 + (2.6 if x.endswith("...") else 1.2 if x[-1] in ".!?" else 0) for x in words]
    k, x, cur, groups = n / sum(w), a, [], []
    for q, (wd, z) in enumerate(zip(words, w)):
        cur.append((wd, x, x + z * k))
        x += z * k
        if wd[-1] in ".!?" or len(cur) == 3 or sum(len(c[0]) for c in cur) + len((words + [""])[q + 1]) > 14:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    for g in groups:
        for q, (wd, x0, x1) in enumerate(g):  # one event per word: the current one pops
            if g is groups[-1] and q == len(g) - 1:
                x1 += 0.25
            s = " ".join((rf"{{\c{COL[who]}\fscx118\fscy118\t(0,110,\fscx106\fscy106)}}" + c[0] + r"{\c&HFFFFFF&\fscx100\fscy100}") if j == q else c[0] for j, c in enumerate(g))
            pop = r"{\fscx80\fscy80\t(0,80,\fscx100\fscy100)}" if q == 0 else ""
            ev.append(f"Dialogue: 0,{ts(x0)},{ts(x1)},C,,0,0,0,,{pop}{s}")
    t += round((n + p) * 24) / 24
(OUT / "cap.ass").write_text(
    """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Luckiest Guy,104,&H00FFFFFF,&H00FFFFFF,&H00140C08,&H80000000,0,0,0,0,100,100,1,0,1,9,4,8,70,70,285,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    + "\n".join(ev)
    + "\n"
)
subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-framerate",
        "24",
        "-start_number",
        "1",
        "-i",
        str(FR / "%04d.jpg"),
        "-i",
        str(OUT / "mix.wav"),
        "-filter_complex",
        f"[0:v]scale=1080:1920:flags=lanczos:in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,unsharp=5:5:0.3:5:5:0,vignette=PI/11,ass={OUT / 'cap.ass'}:fontsdir={H.parents[1] / 'cartoon2d/lib/fonts'}[o]",
        "-map",
        "[o]",
        "-map",
        "1:a",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-crf",
        "18",
        "-profile:v",
        "high",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-movflags",
        "+faststart",
        "-shortest",
        str(OUT / "video.mp4"),
    ],
    check=True,
)
