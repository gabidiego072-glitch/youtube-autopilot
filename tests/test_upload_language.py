"""The language YouTube is told a video is in (Dec 25: 18 English videos had gone up marked as Spanish)."""

import json
from pathlib import Path

import pytest

from app.core.errors import AutopilotError
from scripts.autopilot import upload_language

PRODUCTIONS = sorted((Path(__file__).resolve().parents[1] / "productions").glob("*/publish/metadata.json"))


def test_the_metadata_decides_and_the_channel_fills_the_gap(monkeypatch):
    monkeypatch.setenv("CHANNEL_LANGUAGE", "en")
    assert upload_language({"language": "es"}) == "es"
    assert upload_language({}) == "en"


def test_without_a_language_nothing_is_uploaded(monkeypatch):
    monkeypatch.delenv("CHANNEL_LANGUAGE", raising=False)
    with pytest.raises(AutopilotError):
        upload_language({})


@pytest.mark.parametrize("path", PRODUCTIONS, ids=lambda p: p.parts[-3])
def test_every_finished_video_says_its_language(path):
    meta = json.loads(path.read_text(encoding="utf-8"))
    assert meta.get("language") in ("es", "en")
    if meta["title"].startswith("What if"):
        assert meta["language"] == "en"
    if meta["title"].startswith(("¿", "¡", "100 días")):
        assert meta["language"] == "es"
