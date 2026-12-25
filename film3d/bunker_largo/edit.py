"""Cut the film together: python film3d/bunker_largo/edit.py FRAMES OUT [acts] [crf]
FRAMES/a0 ... FRAMES/a10 (NNNN.jpg, from render.py --act) + OUT/mix.wav (audio.py) -> OUT/video.mp4, 1920 x 1080."""

import pathlib
import subprocess
import sys

H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1]))
from film3d.bunker_largo import story as Y  # noqa: E402

FR, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
N, ACT = Y.timing()
PICK = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] != "all" else list(range(11))
CRF = sys.argv[4] if len(sys.argv) > 4 else "18"
AT = {s["name"]: s["at"] / Y.FPS for s in Y.SHOTS}
START = {a: min(s["at"] for s in Y.SHOTS if s["act"] == a) / Y.FPS for a in ACT}
T0 = START[PICK[0]]
LONG = sum(ACT[a] for a in PICK) / Y.FPS
RED, WHITE = "&H3A3FD9&", "&HF2F8FF&"

ASS = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,Inter Black,132,&H00F2F8FF,&H00F2F8FF,&H50080A0E,&H78000000,-1,0,0,0,100,100,-3,0,1,3,4,7,0,0,0,1
Style: T,Inter Black,42,&H00F2F8FF,&H00F2F8FF,&H50080A0E,&H78000000,-1,0,0,0,100,100,5,0,1,2.5,3,7,0,0,0,1
Style: Q,Inter Black,84,&H00F2F8FF,&H00F2F8FF,&H50080A0E,&H78000000,-1,0,0,0,100,100,-1,0,1,3,4,8,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ts(x):
    x = max(0.0, x - T0)
    return f"{int(x // 3600)}:{int(x // 60) % 60:02d}:{x % 60:05.2f}"


def cards():
    ev = []
    for name, a, n0, n1, title in Y.CARDS:
        a += AT[name]
        if not T0 <= a < T0 + LONG:
            continue
        cut = next(s["at"] + s["n"] for s in Y.SHOTS if s["name"] == name) / Y.FPS
        q = Y.ticks(n0, n1)
        done, z = a + q[-1][0], min(a + 3.6, cut)  # it never stays on after the cut
        ev.append(f"Dialogue: 1,{ts(a)},{ts(z)},D,,0,0,0,,{{\\an1\\pos(92,1002)\\p1\\bord0\\shad0\\1c{RED}\\fscy0\\t(0,170,\\fscy100)\\fad(0,220)}}m 0 0 l 13 0 13 186 0 186{{\\p0}}")
        for (t, k), nxt in zip(q, [*[p[0] + a for p in q[1:]], z], strict=True):
            last = a + t == done
            pop = "\\fscx112\\fscy112\\t(0,130,\\fscx100\\fscy100)\\fad(0,220)" if last else ""
            ev.append(f"Dialogue: 2,{ts(a + t)},{ts(nxt)},D,,0,0,0,,{{\\an1\\pos(128,944){pop}}}DÍA {k}")
        ev.append(f"Dialogue: 2,{ts(done)},{ts(z)},T,,0,0,0,,{{\\an1\\pos(134,1000)\\clip(120,930,122,1040)\\t(40,460,\\clip(120,930,1700,1040))\\fad(0,220)}}{title}")
    e = AT["end"]
    if T0 <= e < T0 + LONG:  # the question stays while the end cards are on screen
        ev.append(f"Dialogue: 2,{ts(e + 0.35)},{ts(e + 10.4)},Q,,0,0,0,,{{\\pos(1500,96)\\fscx86\\fscy86\\t(0,220,\\fscx100\\fscy100)\\fad(160,400)}}¿HABRÍAS\\NCONTESTADO?")
        ev.append(f"Dialogue: 2,{ts(e + 1.5)},{ts(e + 10.4)},T,,0,0,0,,{{\\an8\\pos(1500,290)\\fad(300,400)\\1c&H7FCBFF&}}Dímelo en los comentarios")
    return ev


(OUT / "cards.ass").write_text(ASS + "\n".join(cards()) + "\n")
# a breath of black where a chapter closes and the next one opens
CLOSE, OPEN = {0: 0.30, 2: 0.45, 3: 0.40, 4: 0.40, 5: 0.55, 8: 0.50}, {0: 0.35, 3: 0.35, 4: 0.40, 5: 0.35, 6: 0.40, 9: 0.45}
cmd, fc = ["ffmpeg", "-v", "error", "-y"], []
for i, a in enumerate(PICK):
    have = len(list((FR / f"a{a}").glob("*.jpg")))
    assert have == ACT[a], f"act {a}: {have} frames of {ACT[a]}"
    cmd += ["-framerate", str(Y.FPS), "-start_number", "1", "-i", str(FR / f"a{a}" / "%04d.jpg")]
    f = f"[{i}:v]scale=1920:1080:flags=lanczos:in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
    if a in OPEN:
        f += f",fade=t=in:st=0:d={OPEN[a]}"
    if a in CLOSE:
        f += f",fade=t=out:st={ACT[a] / Y.FPS - CLOSE[a]:.3f}:d={CLOSE[a]}"
    if a == 10:
        h, e = AT["home"] - START[10], ACT[10] / Y.FPS
        f += f",fade=t=out:st={h - 0.40:.3f}:d=0.40:enable='lt(t,{h:.3f})',fade=t=in:st={h:.3f}:d=0.6:enable='gte(t,{h:.3f})',fade=t=out:st={e - 0.9:.3f}:d=0.9:enable='gte(t,{e - 1:.3f})'"
    fc.append(f + f"[v{i}]")
fc.append("".join(f"[v{i}]" for i in range(len(PICK))) + f"concat=n={len(PICK)}:v=1:a=0,unsharp=5:5:0.30:5:5:0,vignette=PI/11,noise=alls=3:allf=t,ass={OUT / 'cards.ass'}[o]")
cmd += ["-ss", f"{T0:.3f}", "-t", f"{LONG:.3f}", "-i", str(OUT / "mix.wav"), "-filter_complex", ";".join(fc), "-map", "[o]", "-map", f"{len(PICK)}:a"]
cmd += ["-c:v", "libx264", "-preset", "medium" if CRF == "18" else "veryfast", "-crf", CRF, "-g", "48", "-pix_fmt", "yuv420p", "-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
cmd += ["-profile:v", "high", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-t", f"{LONG:.3f}", str(OUT / "video.mp4")]
subprocess.run(cmd, check=True)
if len(PICK) == 11:
    assert abs(N / Y.FPS - LONG) < 1e-6
print("video", round(LONG, 2), "s")
