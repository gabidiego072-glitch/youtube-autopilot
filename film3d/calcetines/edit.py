"""frames + mix.wav -> video.mp4 with captions. python edit.py FRAMES_DIR OUT_DIR"""

import json, pathlib, re, subprocess, sys

H = pathlib.Path(__file__).resolve().parent
FR, OUT = map(pathlib.Path, sys.argv[1:3])
LEN = json.loads((H / "vo/len.json").read_text())
L = json.loads((H / "lines.json").read_text())
PAD = [0.45, 0.34, 0.34, 1.05, 0.36, 0.36, 0.40, 0.42, 1.05, 0.62]
KEY = {
    "verdad",
    "calcetín",
    "ojos",
    "escapa",
    "puerta",
    "diminuta",
    "ciudad",
    "gorro",
    "globos",
    "noria",
    "perdido",
    "llaves",
    "canicas",
    "mando",
    "solo",
    "foto",
    "gemelo",
    "puesto",
    "abrazo",
    "descalzo",
    "sabes",
}


def ts(x):
    return f"{int(x // 3600)}:{int(x // 60) % 60:02d}:{x % 60:05.2f}"


ev, t = [], 0.0
for i, (line, n, p) in enumerate(zip(L, LEN, PAD)):
    a = t + (0.2 if i == 0 else 0.1)
    words = line.split()
    w = [len(re.sub(r"\W", "", x)) + 1.6 + (2.2 if x.endswith("…") else 0) for x in words]
    k = n / sum(w)
    groups, cur = [], []
    x = a
    for q, (wd, z) in enumerate(zip(words, w)):
        cur.append((wd, x, x + z * k))
        x += z * k
        rest = len(words) - q - 1
        if wd.endswith(("…", "!", ".")) or sum(len(c[0]) for c in cur) > 13 and rest != 1 or len(cur) == 4:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    for g in groups:
        s = " ".join(
            (r"{\c&H4CC8FF&}" + c[0] + r"{\c&HFFFFFF&}") if re.sub(r"\W", "", c[0]).lower() in KEY else c[0] for c in g
        )
        end = g[-1][2] + (0.10 if g is groups[-1] else 0)
        ev.append(
            f"Dialogue: 0,{ts(g[0][1])},{ts(end)},C,,0,0,0,,{{\\fscx82\\fscy82\\t(0,90,\\fscx104\\fscy104)\\t(90,160,\\fscx100\\fscy100)}}{s}"
        )
    t += round((n + p) * 24) / 24
(OUT / "cap.ass").write_text(
    """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Inter Black,84,&H00FFFFFF,&H00FFFFFF,&H00180E08,&H80000000,-1,0,0,0,100,100,-1,0,1,7,3,2,90,90,375,1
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
        f"[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.35:5:5:0,vignette=PI/9,eq=saturation=1.05,ass={OUT / 'cap.ass'},format=yuv420p[o]",
        "-map",
        "[o]",
        "-map",
        "1:a",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-crf",
        "17",
        "-profile:v",
        "high",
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
