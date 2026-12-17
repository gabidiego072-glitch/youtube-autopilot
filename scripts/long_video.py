"""Long videos (16:9), made scene by scene so nothing is ever lost (Dec 16, the owner: "automatízalo por si falla").

A project lives in long/<name>/:
  script.json     chapters and lines (narration + the 3D scene of each line), written by hand
  durations.json  seconds of each narration line (from the local voice-over)
  project.json    {"render": true} lets the scheduled workflow render the missing scenes
  specs/NNN.json  one scene spec per line (built here, committed)

Commands:
  python scripts/long_video.py specs <name>            build specs/ from script.json + durations.json
  python scripts/long_video.py missing <name> [--max N] JSON list of scenes without a rendered clip yet
  python scripts/long_video.py render <name> <NNN> --out DIR [--quality hd]   render one scene to DIR/NNN.mp4
  python scripts/long_video.py fetch <name> --out DIR   download every rendered scene to DIR/NNN.mp4 (for the edit)

Each rendered scene is kept as an Actions artifact named long-<name>-<NNN>-<hash>: the hash is the spec's own, so a
changed scene renders again and an unchanged one is never rendered twice. A failed or cancelled run loses nothing:
the next run (every few hours, by schedule) only renders what is still missing.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FPS = 24
PAD = 0.9  # seconds of picture after each line (breath; the edit trims or holds)


def project_dir(name: str) -> Path:
    return ROOT / "long" / name


def lines(name: str) -> list[dict]:
    script = json.loads((project_dir(name) / "script.json").read_text(encoding="utf-8"))
    return [line for chapter in script["chapters"] for line in chapter["lines"]]


def spec_for(line: dict, seconds: float, index: int) -> dict:
    params = {"stage": line["stage"], "outlines": True, **line.get("params", {})}
    return {
        "engine": "cinematic",
        "duration_seconds": round(seconds, 2),
        "fps": FPS,
        "seed": 1000 + index,
        "environment": {"type": "meadow", "trees": 0, "rocks": 0, "flowers": 0},
        "characters": [],
        "props": [],
        "actions": [],
        "captions": [],
        "camera": {"pov": False, "shots": [{"time": 0.0, "location": [0, -6, 2], "target": [0, 0, 1], "lens": 24}]},
        "sfx": [],
        "recipe": "custom",
        "custom": {"module": line.get("module", "alone"), "params": params},
        "look": "toon",
    }


def spec_hash(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()[:10]


def cmd_specs(name: str) -> int:
    folder = project_dir(name)
    durations = json.loads((folder / "durations.json").read_text())
    items = lines(name)
    if len(durations) != len(items):
        print(f"durations.json has {len(durations)} values for {len(items)} lines", file=sys.stderr)
        return 1
    out = folder / "specs"
    out.mkdir(exist_ok=True)
    keep = set()
    for i, (line, sec) in enumerate(zip(items, durations, strict=True)):
        path = out / f"{i:03d}.json"
        path.write_text(json.dumps(spec_for(line, sec + PAD, i), ensure_ascii=False, indent=1) + "\n")
        keep.add(path.name)
    for old in out.glob("*.json"):
        if old.name not in keep:
            old.unlink()
    print(f"{len(items)} specs in {out}")
    return 0


def artifact_name(name: str, spec: Path) -> str:
    return f"long-{name}-{spec.stem}-{spec_hash(spec)}"


def _has_artifact(artifact: str) -> bool:
    repo, token = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not repo or not token:
        return False
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/actions/artifacts?name={artifact}&per_page=1",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                found = json.load(resp).get("artifacts", [])
            return bool(found) and not found[0].get("expired")
        except OSError:
            if attempt == 3:
                raise
    return False


def _artifact_zip(artifact: str) -> bytes | None:
    repo, token = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    head = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/actions/artifacts?name={artifact}&per_page=1", headers=head
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        found = [a for a in json.load(resp).get("artifacts", []) if not a.get("expired")]
    if not found:
        return None

    class _Stop(urllib.request.HTTPRedirectHandler):  # the zip lives on blob storage: follow it without our token
        def redirect_request(self, *args, **kwargs):
            return None

    try:
        urllib.request.build_opener(_Stop).open(urllib.request.Request(found[0]["archive_download_url"], headers=head))
        raise OSError("no redirect for the artifact zip")
    except urllib.error.HTTPError as e:
        if e.code not in (301, 302, 303, 307, 308):
            raise
        location = e.headers["Location"]
    with urllib.request.urlopen(location, timeout=300) as r:
        return r.read()


def cmd_fetch(name: str, out: Path) -> int:
    import io
    import zipfile

    out.mkdir(parents=True, exist_ok=True)
    missing = []
    for spec in sorted((project_dir(name) / "specs").glob("*.json")):
        data = None
        for attempt in range(4):
            try:
                data = _artifact_zip(artifact_name(name, spec))
                break
            except OSError:
                if attempt == 3:
                    raise
        if data is None:
            missing.append(spec.stem)
            continue
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            (out / f"{spec.stem}.mp4").write_bytes(z.read(f"{spec.stem}.mp4"))
    if missing:
        print("scenes not rendered yet:", " ".join(missing), file=sys.stderr)
        return 1
    print("all scenes in", out)
    return 0


def cmd_missing(name: str, limit: int) -> int:
    folder = project_dir(name)
    if not json.loads((folder / "project.json").read_text()).get("render"):
        print("[]")
        return 0
    todo = [s.stem for s in sorted((folder / "specs").glob("*.json")) if not _has_artifact(artifact_name(name, s))]
    print(json.dumps(todo[:limit]))
    return 0


def cmd_render(name: str, scene: str, out: Path, quality: str) -> int:
    spec = project_dir(name) / "specs" / f"{scene}.json"
    frames = out / f"frames_{scene}"
    blender = os.environ.get("BLENDER_BINARY", "blender")
    base = [blender, "--background", "--factory-startup", "--python", str(ROOT / "render_engines" / "run.py"), "--"]
    base += ["--spec", str(spec), "--aspect", "16:9", "--quality", quality, "--frames-dir", str(frames)]
    for attempt in range(3):  # a crashed Blender resumes from the frames it already wrote
        done = subprocess.run(base + (["--resume"] if attempt else []), check=False).returncode == 0
        want = round(json.loads(spec.read_text())["duration_seconds"] * FPS)
        for empty in [f for f in frames.glob("frame_*.png") if f.stat().st_size == 0]:
            empty.unlink()  # placeholders of frames a crash left unfinished
        have = len(list(frames.glob("frame_*.png")))
        if done and have >= want:
            break
        print(f"attempt {attempt + 1}: {have}/{want} frames, retrying", flush=True)
    else:
        return 1
    out.mkdir(parents=True, exist_ok=True)
    pattern = sorted(frames.glob("frame_*.png"))[0].name
    digits = len(pattern.split("_")[1].split(".")[0])
    first = int(pattern.split("_")[1].split(".")[0])
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(first),
         "-i", str(frames / f"frame_%0{digits}d.png"), "-c:v", "libx264", "-crf", "14", "-preset", "slow",
         "-pix_fmt", "yuv420p", str(out / f"{scene}.mp4")],
        check=True,
    )  # fmt: skip
    (out / "artifact_name.txt").write_text(artifact_name(name, spec))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("specs").add_argument("name")
    missing = sub.add_parser("missing")
    missing.add_argument("name")
    missing.add_argument("--max", type=int, default=12)
    render = sub.add_parser("render")
    render.add_argument("name")
    render.add_argument("scene")
    render.add_argument("--out", type=Path, required=True)
    render.add_argument("--quality", default="hd")
    fetch = sub.add_parser("fetch")
    fetch.add_argument("name")
    fetch.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "fetch":
        return cmd_fetch(args.name, args.out)
    if args.command == "specs":
        return cmd_specs(args.name)
    if args.command == "missing":
        return cmd_missing(args.name, args.max)
    return cmd_render(args.name, args.scene, args.out, args.quality)


if __name__ == "__main__":
    sys.exit(main())
