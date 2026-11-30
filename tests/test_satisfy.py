import importlib.util
import wave
from pathlib import Path

spec = importlib.util.spec_from_file_location("satisfy", Path("scripts/satisfy.py"))
satisfy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(satisfy)


def test_the_soundtrack_comes_from_the_collisions(tmp_path):
    plan = {"seed": 7, "balls": 380, "fps": 30, "frames": 90,
            "impacts": [[0.5, 0.8, -0.5, "peg"], [1.0, 0.4, 0.9, "peg"], [2.0, 1.0, 0.0, "pile"]]}  # fmt: skip
    out = satisfy.synth(plan, tmp_path / "s.wav")
    with wave.open(str(out)) as w:
        assert w.getnchannels() == 2 and abs(w.getnframes() / w.getframerate() - 3.5) < 0.01


def test_titles_are_english_and_say_what_happens():
    meta = satisfy.metadata({"seed": 2, "balls": 401})
    assert "401" in meta["title"] and meta["title"].endswith("#satisfying") and "#shorts" in meta["description"]
    assert 330 <= satisfy.plan_balls(739950) < 420
