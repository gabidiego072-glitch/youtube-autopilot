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


def test_a_different_kind_every_day_and_dominoes_get_their_own_titles():
    from datetime import date

    assert satisfy.plan_kind(date(2026, 12, 4).toordinal()) == "pour"  # the calendar wins
    days = [satisfy.plan_kind(s) for s in range(739960, 739990)]
    assert all(a != b for a, b in zip(days, days[1:], strict=False))  # never the same kind two days running
    meta = satisfy.metadata({"kind": "dominoes", "seed": 3, "balls": 368})
    assert "368 dominoes" in meta["title"] and "dominoes" in meta["tags"]


def test_the_domino_spiral_runs_from_the_outside_in(monkeypatch):
    import math
    import sys
    import types

    for name in ("bpy", "bmesh", "mathutils"):  # stand-ins, only for this test: spiral() is plain maths
        if name not in sys.modules:
            stub = types.ModuleType(name)
            stub.Vector = tuple
            monkeypatch.setitem(sys.modules, name, stub)
    monkeypatch.delitem(sys.modules, "render_engines.satisfy.dominoes", raising=False)
    monkeypatch.delitem(sys.modules, "render_engines.satisfy.galton", raising=False)
    from render_engines.satisfy.dominoes import R_IN, R_OUT, SPACING, spiral

    path = spiral(5)
    assert 300 < len(path) < 450
    radii = [math.hypot(x, y) for x, y, _ in path]
    assert radii[0] == R_OUT and radii[-1] >= R_IN and radii == sorted(radii, reverse=True)
    steps = [math.dist(a[:2], b[:2]) for a, b in zip(path, path[1:], strict=False)]
    assert all(abs(s - SPACING) < 0.3 for s in steps)


def test_liquid_titles_name_the_liquids():
    meta = satisfy.metadata({"kind": "liquids", "seed": 1, "balls": 4, "liquids": ["water", "oil", "honey", "mercury"]})
    assert "mercury" in meta["title"] and "floats" in meta["description"] and len(meta["title"]) <= 100


def test_pour_titles_go_from_thick_to_runny():
    meta = satisfy.metadata({"kind": "pour", "seed": 0, "balls": 4, "liquids": ["caramel", "honey", "milk", "water"]})
    assert "caramel" in meta["title"] and "water" in meta["title"] and len(meta["title"]) <= 100


def test_crush_titles_show_the_weights():
    meta = satisfy.metadata({"kind": "crush", "seed": 0, "balls": 3, "rounds": ["1 KG", "10 KG", "100 KG"]})
    assert "100 kg" in meta["title"] and len(meta["title"]) <= 100


def test_press_titles_name_the_things():
    meta = satisfy.metadata({"kind": "press", "seed": 0, "balls": 4, "things": ["jelly", "candle", "clay", "orange"]})
    assert "orange" in meta["title"] and len(meta["title"]) <= 100


def test_cans_titles_name_the_counts():
    meta = satisfy.metadata({"kind": "cans", "seed": 0, "balls": 3, "rounds": ["10 CANS", "21 CANS", "55 CANS"]})
    assert "55" in meta["title"] and meta["title"].endswith("#satisfying")


def test_cans_is_tomorrows_kind():
    from datetime import date

    assert satisfy.plan_kind(date(2026, 12, 7).toordinal()) == "cans"


def test_towers_titles_name_the_counts():
    rounds = ["24 BLOCKS", "42 BLOCKS", "60 BLOCKS"]
    meta = satisfy.metadata({"kind": "towers", "seed": 1, "balls": 3, "rounds": rounds})
    assert "60" in meta["title"] and meta["title"].endswith("#satisfying")


def test_towers_is_the_day_after_cans():
    from datetime import date

    assert satisfy.plan_kind(date(2026, 12, 8).toordinal()) == "towers"


def test_stairs_titles_name_the_counts():
    rounds = ["5 BALLS", "25 BALLS", "100 BALLS"]
    meta = satisfy.metadata({"kind": "stairs", "seed": 2, "balls": 3, "rounds": rounds})
    assert "100" in meta["title"] and meta["title"].endswith("#satisfying")


def test_stairs_follows_towers():
    from datetime import date

    assert satisfy.plan_kind(date(2026, 12, 9).toordinal()) == "stairs"


def test_jar_titles_name_the_counts():
    rounds = ["1 MARBLE", "10 MARBLES", "100 MARBLES", "1000 MARBLES"]
    meta = satisfy.metadata({"kind": "jar", "seed": 1, "balls": 4, "rounds": rounds})
    assert "1000" in meta["title"] and meta["title"].endswith("#satisfying")


def test_jar_follows_stairs():
    from datetime import date

    assert satisfy.plan_kind(date(2026, 12, 10).toordinal()) == "jar"


def test_funnel_titles_name_the_counts():
    rounds = ["1 MARBLE", "10 MARBLES", "100 MARBLES", "1000 MARBLES"]
    meta = satisfy.metadata({"kind": "funnel", "seed": 2, "balls": 4, "rounds": rounds})
    assert "1000" in meta["title"] and meta["title"].endswith("#satisfying")


def test_funnel_follows_jar():
    from datetime import date

    assert satisfy.plan_kind(date(2026, 12, 11).toordinal()) == "funnel"


def test_wheel_titles_name_the_counts():
    rounds = ["1 MARBLE", "10 MARBLES", "100 MARBLES", "1000 MARBLES"]
    meta = satisfy.metadata({"kind": "wheel", "seed": 1, "balls": 4, "rounds": rounds})
    assert "1000" in meta["title"] and meta["title"].endswith("#satisfying")


def test_wheel_follows_funnel():
    from datetime import date

    assert satisfy.plan_kind(date(2026, 12, 12).toordinal()) == "wheel"


def test_dice_titles_name_the_counts():
    meta = satisfy.metadata({"kind": "dice", "seed": 1, "balls": 3, "rounds": ["6 DICE", "60 DICE", "600 DICE"]})
    assert "600" in meta["title"] and meta["title"].endswith("#satisfying")


def test_dice_follows_wheel():
    from datetime import date

    assert satisfy.plan_kind(date(2026, 12, 13).toordinal()) == "dice"
    assert satisfy.BANKS["dice"][0]


def test_billiards_titles_name_the_counts():
    meta = satisfy.metadata(
        {"kind": "billiards", "seed": 1, "balls": 3, "rounds": ["15 BALLS", "105 BALLS", "1035 BALLS"]}
    )
    assert "1035" in meta["title"] and meta["title"].endswith("#satisfying")


def test_billiards_follows_dice():
    from datetime import date

    assert satisfy.plan_kind(date(2026, 12, 14).toordinal()) == "billiards"
    assert satisfy.BANKS["pool"][0]


def test_cradle_follows_billiards():
    from datetime import date

    assert satisfy.plan_kind(date(2026, 12, 15).toordinal()) == "cradle"
    assert satisfy.BANKS["click"][0]
    assert satisfy.metadata({"kind": "cradle", "seed": 0, "balls": 4})["title"].endswith("#satisfying")


def test_scale_follows_cradle():
    from datetime import date

    assert satisfy.plan_kind(date(2026, 12, 16).toordinal()) == "scale"
    assert satisfy.metadata({"kind": "scale", "seed": 0, "balls": 3})["title"].endswith("#satisfying")
