# ruff: noqa  (a one-off editing script, kept dense on purpose)
# fmt: off
"""Edit a long video from its rendered scenes: slow zooms, chapter cards, a HUD clock, burned captions,
synthesised music by act, sound effects, narration, loudness to -14 LUFS.

    .venv/bin/python long/edit.py desaparecen CLIPS_DIR [PUBLISH_DIR]   -> long/desaparecen/out/final.mp4

CLIPS_DIR holds NNN.mp4 (the long-video.yml artifacts). Everything is deterministic: run it again after
fixing one scene and only the changed segments are re-encoded.
"""
import json, math, pathlib, re, subprocess, sys

import numpy as np
import soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cartoon2d" / "lib"))
FONTS = ROOT / "cartoon2d" / "lib" / "fonts"
SR, FPS, W, H = 44100, 24, 1920, 1080
LEAD = 0.35            # narration starts this long into its scene
CARD, TITLE, END = 2.4, 3.6, 5.0


def run(*a):
    subprocess.run([str(x) for x in a], check=True)


def probe(path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def load_audio(path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


# ------------------------------------------------------------------ the timeline

def timeline(proj: pathlib.Path, clips: pathlib.Path) -> list:
    script = json.loads((proj / "script.json").read_text(encoding="utf-8"))
    chapters, segs, idx = script["chapters"], [], 0
    for ci, ch in enumerate(chapters):
        if ci == 1:
            segs.append({"kind": "title", "dur": TITLE, "bg": idx, "text": script["title"]})
        if ch.get("chapter"):
            segs.append({"kind": "card", "dur": CARD, "bg": idx, "text": ch["chapter"], "hud": ch.get("hud", "")})
        for line in ch["lines"]:
            segs.append({"kind": "clip", "idx": idx, "dur": probe(clips / f"{idx:03d}.mp4"), "line": line,
                         "hud": ch.get("hud", ""), "chapter": ci})
            idx += 1
    segs.append({"kind": "end", "dur": END, "bg": idx - 1})
    t = 0.0
    for s in segs:
        s["t"], t = t, t + s["dur"]
    return segs


# ------------------------------------------------------------------ picture

def render_segments(segs, clips: pathlib.Path, work: pathlib.Path) -> list:
    work.mkdir(parents=True, exist_ok=True)
    out = []
    for k, s in enumerate(segs):
        dst = work / f"seg{k:03d}.mp4"
        n = round(s["dur"] * FPS)
        if s["kind"] == "clip":
            src = clips / f"{s['idx']:03d}.mp4"
            zin = s["idx"] % 2 == 0          # push in on even scenes, pull out on odd ones
            z = f"1+0.07*on/{n}" if zin else f"1.07-0.07*on/{n}"
            vf = (f"scale=3840:2160:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                  f":d=1:s={W}x{H}:fps={FPS},trim=end_frame={n},setsar=1")
            sig = f"{src.stat().st_mtime_ns}-{vf}"
            args = ["-i", src]
        else:
            src = clips / f"{s['bg']:03d}.mp4"
            vf = (f"scale=3840:2160:flags=lanczos,zoompan=z='1.12+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                  f":d={n}:s={W}x{H}:fps={FPS},gblur=sigma=14,eq=brightness=-0.22:saturation=0.7,trim=end_frame={n},setsar=1")
            sig = f"{src.stat().st_mtime_ns}-{vf}"
            args = ["-i", src, "-frames:v", "1"] if False else ["-i", src]
            vf = "select=eq(n\\,0)," + vf
        stamp = dst.with_suffix(".sig")
        if not (dst.exists() and stamp.exists() and stamp.read_text() == sig):
            run("ffmpeg", "-v", "error", "-y", *args, "-vf", vf, "-an", "-c:v", "libx264", "-preset", "medium",
                "-crf", "16", "-pix_fmt", "yuv420p", "-r", FPS, dst)
            stamp.write_text(sig)
        real = probe(dst)
        if abs(real - s["dur"]) > 0.05:  # keep audio and captions on the real picture length
            s["dur"] = real
        out.append(dst)
    t = 0.0
    for s in segs:
        s["t"], t = t, t + s["dur"]
    return out


# ------------------------------------------------------------------ captions, HUD and card texts (ASS)

def ts(t: float) -> str:
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def chunks(text: str, limit: int = 38) -> list:
    words, out, cur = text.split(), [], ""
    for w in words:
        if cur and (len(cur) + 1 + len(w) > limit or re.search(r"[.?!…:]$", cur)):
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        out.append(cur)
    return out


def ass(segs, durations: list, path: pathlib.Path) -> None:
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Luckiest Guy,72,&H00FFFFFF,&H00FFFFFF,&H00141414,&H96000000,0,0,0,0,100,100,1,0,1,5,2,2,80,80,70,1
Style: Hud,Luckiest Guy,54,&H0035D7FF,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,2,0,1,4,0,7,56,56,44,1
Style: Card,Luckiest Guy,150,&H00FFFFFF,&H00FFFFFF,&H00141414,&H96000000,0,0,0,0,100,100,2,0,1,8,4,5,80,80,0,1
Style: Sub,Luckiest Guy,70,&H0035D7FF,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,4,0,1,5,0,5,80,80,0,1
Style: Title,Luckiest Guy,104,&H00FFFFFF,&H00FFFFFF,&H00141414,&H96000000,0,0,0,0,100,100,1,0,1,7,4,5,120,120,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    pop = r"{\fad(120,120)\fscx80\fscy80\t(0,140,\fscx100\fscy100)}"
    for s in segs:
        t0, t1 = s["t"], s["t"] + s["dur"]
        if s["kind"] == "clip":
            if s["hud"]:
                ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},Hud,,0,0,0,,{{\\fad(200,0)}}⏱ {s['hud']}" if False else
                          f"Dialogue: 1,{ts(t0)},{ts(t1)},Hud,,0,0,0,,{s['hud']}")
            text, vd = s["line"]["narration"], durations[s["idx"]]
            parts = chunks(text)
            total = sum(len(p) for p in parts)
            t = t0 + LEAD
            for p in parts:
                d = vd * len(p) / total
                ev.append(f"Dialogue: 2,{ts(t)},{ts(min(t + d + 0.08, t1))},Cap,,0,0,0,,{{\\fad(60,60)}}{p.upper()}")
                t += d
        elif s["kind"] == "card":
            ev.append(f"Dialogue: 3,{ts(t0 + 0.1)},{ts(t1 - 0.05)},Sub,,0,0,0,,{{\\pos({W // 2},{H // 2 - 130})}}{pop}{s['hud']}")
            ev.append(f"Dialogue: 3,{ts(t0 + 0.25)},{ts(t1 - 0.05)},Card,,0,0,0,,{{\\pos({W // 2},{H // 2 + 30})}}{pop}{s['text']}")
        elif s["kind"] == "title":
            a, b = s["text"].split(" menos ") if " menos " in s["text"] else (s["text"], "")
            ev.append(f"Dialogue: 3,{ts(t0 + 0.15)},{ts(t1 - 0.05)},Title,,0,0,0,,{{\\pos({W // 2},{H // 2 - 70})}}{pop}{a.upper()}{'…' if b else ''}")
            if b:
                ev.append(f"Dialogue: 3,{ts(t0 + 1.2)},{ts(t1 - 0.05)},Card,,0,0,0,,{{\\pos({W // 2},{H // 2 + 110})\\c&H0035D7FF&}}{pop}MENOS {b.upper()}")
        else:  # end card
            ev.append(f"Dialogue: 3,{ts(t0 + 0.2)},{ts(t1)},Title,,0,0,0,,{{\\pos({W // 2},{H // 2 - 60})}}{pop}¿QUÉ HARÍAS TÚ EL PRIMER DÍA?")
            ev.append(f"Dialogue: 3,{ts(t0 + 0.9)},{ts(t1)},Sub,,0,0,0,,{{\\pos({W // 2},{H // 2 + 80})}}{pop}CUÉNTAMELO EN LOS COMENTARIOS")
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ music by act + sound effects

import sound  # noqa: E402  (cartoon2d/lib/sound.py: synthesised instruments and SFX)
from sound import bp, celesta, hz, marimba, noise, pad, steel, tone, whoosh  # noqa: E402

# chords per act (MIDI roots of triads), the arpeggio instrument and how busy it is
MOODS = {
    0: ([(57, "m"), (53, ""), (48, ""), (55, "")], celesta, 0.0),   # waking up: mystery, almost still
    1: ([(57, "m"), (53, ""), (48, ""), (55, "")], marimba, 0.5),   # the first hour: curious pulse
    2: ([(50, "m"), (46, ""), (53, ""), (45, "m")], celesta, 0.25), # the first night: dark and wide
    3: ([(52, "m"), (48, ""), (55, ""), (50, "")], marimba, 0.5),   # the first week: things switch off
    4: ([(53, ""), (48, ""), (57, "m"), (55, "")], steel, 0.5),     # a month: nature moves in
    5: ([(53, ""), (48, ""), (57, "m"), (55, "")], steel, 0.5),
    6: ([(50, "m"), (46, ""), (48, ""), (45, "m")], marimba, 0.5),  # ten years: forest street
    7: ([(50, "m"), (46, ""), (41, ""), (45, "")], celesta, 0.5),   # a hundred years: ruins, epic
    8: ([(48, ""), (55, ""), (57, "m"), (53, "")], celesta, 0.5),   # a thousand years: majestic
    9: ([(53, ""), (55, ""), (48, ""), (57, "m")], celesta, 0.25),  # back to you: hopeful
}
BAR = 4.0  # one chord every 4 s (60 bpm)


def triad(root, q):
    return [root, root + (3 if q == "m" else 4), root + 7]


def music(segs, total: float) -> np.ndarray:
    n = int((total + 1) * SR)
    out = np.zeros(n)
    acts = []  # (t0, t1, act)
    for s in segs:
        act = s.get("chapter", 9 if s["kind"] == "end" else None)
        if act is None:  # a card belongs to the act it opens
            nxt = next((x for x in segs if x["t"] >= s["t"] and x["kind"] == "clip"), None)
            act = nxt["chapter"] if nxt else 9
        if acts and acts[-1][2] == act:
            acts[-1] = (acts[-1][0], s["t"] + s["dur"], act)
        else:
            acts.append((s["t"], s["t"] + s["dur"], act))
    rng = np.random.default_rng(3)
    for a0, a1, act in acts:
        chords, inst, busy = MOODS[act]
        t, k = a0, 0
        while t < a1 - 0.2:
            dur = min(BAR, a1 - t) + 1.2  # overlap the next chord a little: no gaps
            root, q = chords[k % len(chords)]
            notes = triad(root, q)
            seg = pad(notes, dur) * 0.55 + pad([root - 12], dur) * 0.45
            if act >= 7:  # wider and bigger at the end of the story: an octave above
                seg += pad([m + 12 for m in notes], dur) * 0.25
            i = int(t * SR)
            out[i:i + len(seg)] += seg[: max(0, n - i)]
            if busy:
                step = 0.5 if busy >= 0.5 else 1.0
                j = 0.0
                while j < BAR - 0.01 and t + j < a1:
                    m = notes[int(j / step) % 3] + 12 + (12 if inst is celesta else 0)
                    note = inst(m) * (0.22 if inst is not marimba else 0.3)
                    ii = int((t + j) * SR)
                    out[ii:ii + len(note)] += note[: max(0, n - ii)]
                    j += step
            elif inst is celesta and rng.random() < 0.7:
                note = celesta(notes[rng.integers(0, 3)] + 24) * 0.2
                ii = int((t + rng.uniform(0.3, 2.5)) * SR)
                out[ii:ii + len(note)] += note[: max(0, n - ii)]
            t += BAR
            k += 1
    return out


def sfx(segs, total: float) -> np.ndarray:
    n = int((total + 1) * SR)
    out = np.zeros(n)
    rng = np.random.default_rng(5)

    def put(t, sig, g=1.0):
        i = int(t * SR)
        if i < 0 or i >= n:
            return
        sig = sig[: n - i]
        out[i:i + len(sig)] += sig * g

    def boom(t, g=0.9):
        d = 2.2
        tt = np.arange(int(d * SR)) / SR
        put(t, (np.sin(2 * np.pi * (48 - 10 * tt) * tt) * np.exp(-tt / 0.6) + bp(noise(d), 30, 300) * np.exp(-tt / 0.25) * 0.5), g)

    def riser(t_end, d=1.6, g=0.35):
        tt = np.arange(int(d * SR)) / SR
        x = noise(d)
        sweep = np.concatenate([bp(x[i:i + 4410], 300 + 3000 * i / len(x), 800 + 6000 * i / len(x)) for i in range(0, len(x), 4410)])[: len(tt)]
        put(t_end - d, sweep * (tt / d) ** 2, g)

    def chirps(t0, t1, g=0.05):  # birds far away
        t = t0 + rng.uniform(0.2, 1.0)
        while t < t1:
            for c in range(rng.integers(2, 5)):
                d = 0.07
                tt = np.arange(int(d * SR)) / SR
                f0 = rng.uniform(2800, 4200)
                put(t + c * 0.1, np.sin(2 * np.pi * (f0 + 1800 * tt / d) * tt) * np.sin(np.pi * tt / d), g)
            t += rng.uniform(0.9, 2.2)

    def bed(t0, t1, lo, hi, g, wobble=0.0):  # wind, waves, rumble
        d = t1 - t0
        if d <= 0:
            return
        tt = np.arange(int(d * SR)) / SR
        x = bp(noise(d), lo, hi) * np.minimum(1, np.minimum(tt, d - tt) / 0.4)
        if wobble:
            x *= 0.6 + 0.4 * np.sin(2 * np.pi * wobble * tt) ** 2
        put(t0, x, g)

    def power_down(t, g=0.25):
        d = 1.6
        tt = np.arange(int(d * SR)) / SR
        f = 220 * np.exp(-tt * 1.6)
        put(t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.9), g)

    def click(t, g=0.5):
        tt = np.arange(int(0.05 * SR)) / SR
        put(t, bp(noise(0.05), 1500, 7000) * np.exp(-tt / 0.006), g)

    for s in segs:
        t0, t1 = s["t"], s["t"] + s["dur"]
        if s["kind"] in ("card", "title"):
            put(t0 - 0.3, whoosh(0.6, 200, 4000), 0.35)
            boom(t0, 0.9 if s["kind"] == "title" else 0.6)
            if s["kind"] == "title":
                riser(t0, 2.0, 0.3)
            continue
        if s["kind"] == "end":
            continue
        st, p = s["line"]["stage"], s["line"]["params"]
        era = p.get("era", 0)
        if st in ("farm", "mountains", "houses", "bridge", "eiffel", "port", "pets") or (st == "street" and era >= 2 and not p.get("night")):
            chirps(t0, t1, 0.045 if era < 4 else 0.06)
            bed(t0, t1, 200, 1200, 0.025)
        elif st == "beach":
            bed(t0, t1, 120, 900, 0.12, wobble=0.12)
        elif st == "subway":
            bed(t0, t1, 40, 300, 0.10 if p.get("water") else 0.05)
            if p.get("water"):
                bed(t0, t1, 600, 2500, 0.03, wobble=0.5)
        elif st in ("street", "fair", "stars"):
            bed(t0, t1, 250, 1400, 0.02)  # empty city: only a breeze
        elif st == "pyramids":
            bed(t0, t1, 300, 2500, 0.04, wobble=0.08)
        if st == "blackout" or (st == "plant" and p.get("on") == 0):
            power_down(t0 + 1.2)
        if st == "room_dark":
            click(t0 + LEAD + 2.6)
            click(t0 + LEAD + 2.9)
        if st == "stars" and p.get("reveal"):
            sound.N = n; sound.fx = np.zeros((n, 2)); sound.shimmer(t0 + 0.4, t0 + 3.0, g=0.06)
            put(0, sound.fx[:, 0] + sound.fx[:, 1], 0.5)
    return out


def mix(segs, proj: pathlib.Path, total: float, dst: pathlib.Path) -> None:
    n = int((total + 1) * SR)
    vo = np.zeros(n)
    for s in segs:
        if s["kind"] != "clip":
            continue
        k = s["idx"]
        wav = proj / "vo" / f"{k}.wav"
        src = wav if wav.exists() else proj / "voice" / f"{k:03d}.opus"
        v = load_audio(src)
        i = int((s["t"] + LEAD) * SR)
        vo[i:i + len(v)] += v[: n - i]
    vo /= max(1e-9, np.abs(vo).max()) / 0.9
    m = music(segs, total)
    m /= max(1e-9, np.abs(m).max()) / 0.9
    # duck: the music sits low under the voice and comes up on the cards and the end
    duck = np.full(n, 0.16)
    for s in segs:
        if s["kind"] != "clip":
            i0, i1 = int(s["t"] * SR), int((s["t"] + s["dur"]) * SR)
            duck[i0:i1] = 0.55
    kern = np.hanning(int(0.6 * SR))
    duck = np.convolve(duck, kern / kern.sum(), mode="same")
    fx = sfx(segs, total)
    fx /= max(1e-9, np.abs(fx).max()) / 0.8
    out = vo + m * duck + fx * 0.35
    tt = np.arange(n) / SR
    out *= np.minimum(1, tt / 0.3) * np.minimum(1, np.maximum(0, total - tt) / 2.0)
    raw = dst.with_suffix(".raw.wav")
    sf.write(raw, np.stack([out, out], 1) / max(1e-9, np.abs(out).max()) * 0.9, SR)
    run("ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", SR, dst)
    raw.unlink()


def main():
    name, clips = sys.argv[1], pathlib.Path(sys.argv[2]).resolve()
    proj = ROOT / "long" / name
    out = proj / "out"
    out.mkdir(exist_ok=True)
    durations = json.loads((proj / "durations.json").read_text())
    durations = durations if isinstance(durations, list) else durations["lines"]
    segs = timeline(proj, clips)
    parts = render_segments(segs, clips, out / "segs")
    total = segs[-1]["t"] + segs[-1]["dur"]
    (out / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", out / "list.txt", "-c", "copy", out / "picture.mp4")
    ass(segs, durations, out / "captions.ass")
    mix(segs, proj, total, out / "audio.wav")
    run("ffmpeg", "-v", "error", "-y", "-i", out / "picture.mp4", "-i", out / "audio.wav",
        "-vf", f"subtitles={out / 'captions.ass'}:fontsdir={FONTS}", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out / "final.mp4")
    chapters = [(s["t"], s["text"]) for s in segs if s["kind"] == "card"]
    (out / "chapters.txt").write_text("0:00 Intro\n" + "".join(
        f"{int(t // 60)}:{int(t % 60):02d} {c.capitalize()}\n" for t, c in chapters))
    print("final.mp4", round(total, 1), "s")
    if len(sys.argv) > 3:  # a folder ready for `autopilot.py publish-file`
        import shutil

        pub = pathlib.Path(sys.argv[3])
        pub.mkdir(parents=True, exist_ok=True)
        meta = json.loads((proj / "publish.json").read_text(encoding="utf-8"))
        meta["description"] = meta["description"].replace("{chapters}", (out / "chapters.txt").read_text())
        (pub / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        shutil.copy(out / "final.mp4", pub / "video.mp4")
        shutil.copy(proj / "thumbnail.png", pub / "thumbnail.png")
        print("publish folder:", pub)


if __name__ == "__main__":
    main()
