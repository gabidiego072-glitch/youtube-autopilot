"""Storyboard from recipes: the AI only picks a recipe and a few choices per scene; code builds the scenes.

Continuity is decided here, not by the AI: when the story leaves a place, the scene ends at a door that opens
and the next one starts through a white flash; a change of look (x-ray) flashes too; scenes that stay in the
same recipe reuse the same seed, so it is the same street or room.
"""

from __future__ import annotations

import json
import re

from app.content.profile import CHANNEL_CONCEPT
from app.core.errors import ProviderError
from app.services.ai.base import AIProvider
from app.services.audio.synth import SFX
from app.services.scenes.objects import design_object
from app.services.scenes.recipes import (
    BUILDERS,
    EVENTS,
    GESTURES,
    HANDS,
    ITEMS,
    PEOPLE,
    RECIPE_GUIDE,
    RECIPES,
    ROOMS,
    SUBJECTS,
    THREATS,
    TRENDS,
    build,
)
from app.services.scripts.beats import beats_for
from render_engines.core.spec import SpecError, validate_spec

DOOR_EXITS = {"wake_up", "cafe_news", "street_run"}  # recipes that can end by opening a door
DOOR_MIN_SECONDS = 3.5
STREET_RECIPES = {"street_watch", "street_run", "waterfront", "park"}
TIMES = ("dawn", "day", "golden", "dusk", "night")
RECIPE_SCHEMA = {
    "type": "object",
    "properties": {
        "scenes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "recipe": {"type": "string", "enum": list(RECIPES)},
                    "threat": {"type": "string", "enum": list(THREATS)},
                    "time_of_day": {"type": "string", "enum": list(TIMES)},
                    "look": {"type": "string", "enum": ["normal", "xray"]},
                    "people": {"type": "string", "enum": list(PEOPLE)},
                    "item": {"type": "string", "enum": list(ITEMS)},
                    "room": {"type": "string", "enum": list(ROOMS)},
                    "subject": {"type": "string", "enum": list(SUBJECTS)},
                    "stat": {"type": "string"},
                    "trend": {"type": "string", "enum": list(TRENDS)},
                    "hands": {"type": "string", "enum": list(HANDS)},
                    "gesture": {"type": "string", "enum": list(GESTURES)},
                    "event": {"type": "string", "enum": list(EVENTS)},
                    "headline": {"type": "string"},
                    "object": {"type": "string"},
                    "screens": {"type": "string"},
                },
                "required": [
                    "recipe",
                    "threat",
                    "time_of_day",
                    "look",
                    "people",
                    "item",
                    "stat",
                    "trend",
                    "hands",
                    "gesture",
                    "event",
                ],
                "additionalProperties": False,
            },
        }
    },
    "required": ["scenes"],
    "additionalProperties": False,
}

SYSTEM_PROMPT = f"""You are the director of a first-person YouTube Shorts channel. {CHANNEL_CONCEPT}
The viewer IS the protagonist: every scene is seen through their eyes. You do not place cameras or objects:
for each narration line you pick one of the hand-made scene recipes below and a few choices.

{RECIPE_GUIDE}

Choices per scene: recipe; threat (none|zombies|panic|fire|flood|collapse) = what the scene shows happening;
time_of_day (dawn|day|golden|dusk|night) following the story's clock (the on-screen counter); look (always
normal); headline only for cafe_news (2-5 words in
the narration's language, e.g. the news the TV shows).
IT MUST HAPPEN ON SCREEN, LIVE: if a line says someone can't swallow, the viewer sees them put a hand to the
throat with the croissant on the table; if a line says they hide, they cover their head. Never a scene where
people only talk about it. Use reaction (a person across the table DOING it, the object on the table) and
gesture (what the person in front of you does) for the moments of the story.
event = what HAPPENS in front of you, in any recipe, whenever the line says it: fire (flames, burning pots),
smoke, explosion (a blast), flood (water rising), crack (the floor or ground splits), collapse (a building or
bridge comes down; a PERSON collapsing is gesture fall, not this), float (people and the object lift off:
no gravity), fly (people and things are thrown through the air), freeze (frost covers the ground), meteor (a
burning rock falls and hits the street in front of you), meteor_far (it hits far away behind the buildings),
meteor_sky (it crosses the sky, still coming), dazed (you are dizzy after a blast: the view sways). If the line
says fire, there IS fire on screen; if it says things float, they float. none only when nothing physical
happens.
THE VIEWER MUST SEE WHAT THE NARRATION SAYS. A street where nothing related happens is a failure: every scene
shows the line's own subject (the person, the place, the object, the number).
Scene 0 is the hook: the most striking picture of the story (a threat if there is one: street_run,
street_watch with fire/collapse/flood/zombies, waterfront; otherwise the story's own subject: meet_person,
rough_sleepers...), never a calm room.
Pick what each line SHOWS: if it says you run, street_run; the news, cafe_news; the lights go out, dark_room;
water or food running out, kitchen; the river or the sea, waterfront; the whole planet, space; you meet, help or
give something to someone, meet_person; a hospital, an office, a school, room_view with that room; people
living on the street, people rough_sleepers; nobody left, people empty. A line with a number or a measurable
result gets a stat (the number itself, e.g. "-40%") and a trend.
If the line talks about a THING none of the above shows (a rocket, a dinosaur, a vending machine, a tent, a
giant coin...), name it in object (English, 1-3 words) and it will be built for that scene; leave object empty
otherwise. Never ask for people, cars, buildings, streets or rooms as an object: the recipes already have them.
An object is a concrete THING with a fixed shape that anyone recognises (a rocket, a tent, a fire hydrant, a
vending machine, a lifeboat): never something changing or abstract ("soft glass", "melting tower", "rippling
skyscraper", "warped windshield"): those cannot be built and come out as shapeless blobs.
Never use the same recipe with the same choices in more than 2 scenes in a row: the picture must move on with
the story. Every video must look NEW: when the notes list what recent videos already showed, prefer other
recipes, rooms, times of day, items and objects, and give this video at least one thing never seen before on
the channel (an object, a room, a moment)."""


def _scene_list(scenes: list[dict], durations: list[float]) -> str:
    return "\n".join(
        f"{i}. ({durations[i]:.1f}s) counter {s.get('hud', '') or '-'} | "
        + (
            f"{s['speaker']} says: "
            if s.get("speaker") and s["speaker"].lower() not in ("narrator", "narrador")
            else ""
        )
        + f"{s.get('narration', '')} | shows: {s.get('visual', '')}"
        for i, s in enumerate(scenes)
    )


def plan_with_recipes(
    provider: AIProvider,
    *,
    scenes: list[dict],
    durations: list[float],
    seed: int,
    city: str = "new_york",
    notes: str | None = None,
    split: bool = True,
    companion: dict | None = None,
) -> list[dict]:
    """One spec per narration line. With `split`, every line is cut into beats (one per sentence or clause) and
    each beat gets its own scene: the line's spec then holds them in `parts`, played one after the other."""
    if len(scenes) != len(durations):
        raise ValueError("One duration per scene is required.")
    beats = _beats(scenes, split)
    beat_durations = [durations[b["line"]] * b["share"] for b in beats]
    picks = _ask(provider, beats, beat_durations, city, notes)
    return _by_line(
        picks, beats, beat_durations, seed=seed, city=city, provider=provider, lines=len(scenes), companion=companion
    )


SHOT_DEFAULTS = {
    "threat": "none",
    "time_of_day": "day",
    "look": "normal",
    "people": "busy",
    "item": "none",
    "room": "living_room",
    "subject": "standing",
    "stat": "",
    "trend": "none",
    "hands": "normal",
    "gesture": "none",
    "event": "none",
    "headline": "",
    "object": "",
    "screens": "",
}


def plan_from_shots(
    provider: AIProvider,
    *,
    scenes: list[dict],
    durations: list[float],
    seed: int,
    city: str = "new_york",
    companion: dict | None = None,
) -> list[dict] | None:
    """SHOT FIRST (Nov 18): the writer chose each line's shot from the 3D world and wrote the line to describe
    it, so the scenes are built from those shots, one per line, with no second guess. None when the script has
    no shots (older prompt): then the director plans them as before."""
    if not scenes or not all(isinstance(s.get("shot"), dict) and s["shot"].get("recipe") in BUILDERS for s in scenes):
        return None
    picks = [{**SHOT_DEFAULTS, **{k: v for k, v in s["shot"].items() if v not in (None, "")}} for s in scenes]
    beats = _beats(scenes, split=False)
    return _by_line(
        picks, beats, list(durations), seed=seed, city=city, provider=provider, lines=len(scenes), companion=companion
    )


def _beats(scenes: list[dict], split: bool) -> list[dict]:
    if not split:
        return [
            {
                "line": i,
                "narration": s.get("narration", ""),
                "share": 1.0,
                "hud": s.get("hud", ""),
                "visual": s.get("visual", ""),
                "speaker": s.get("speaker", ""),
            }
            for i, s in enumerate(scenes)
        ]
    return beats_for(scenes)


def _ask(provider, beats, beat_durations, city, notes, extra: str = "") -> list[dict]:
    prompt = f"City of this video: {city}.\n\nScenes (index, length, counter, narration, what it shows):\n"
    prompt += _scene_list(beats, beat_durations)
    if any(b["share"] < 1.0 for b in beats):
        prompt += (
            "\n\nScenes that are pieces of the same sentence follow each other in one shot of the voice: give "
            "each piece its OWN picture of what that piece says (another recipe, place or choice), never the "
            "same scene twice in a row."
        )
    if extra:
        prompt += extra
    if notes:
        prompt += f"\n\n{notes}"
    result = provider.generate_json(system=SYSTEM_PROMPT, prompt=prompt, schema=RECIPE_SCHEMA)
    picks = result.data.get("scenes", [])
    if len(picks) != len(beats) and picks:
        # Nov 16: a busy-day fallback model gave 8 scenes for 9 and the video lost every effect (the free-form
        # storyboard was used). Ask once more, then fit the count instead of giving up.
        again = provider.generate_json(
            system=SYSTEM_PROMPT,
            prompt=prompt + f"\n\nYou returned {len(picks)} scenes. Return EXACTLY {len(beats)}: one per scene above.",
            schema=RECIPE_SCHEMA,
        ).data.get("scenes", [])
        if len(again) == len(beats):
            picks = again
        else:
            picks = (
                (picks * (len(beats) // len(picks) + 1))[: len(beats)]
                if len(picks) < len(beats)
                else picks[: len(beats)]
            )
    if len(picks) != len(beats):
        raise ProviderError(f"Recipe storyboard has {len(picks)} scenes; the script has {len(beats)}.")
    return picks


def _by_line(picks, beats, beat_durations, *, seed, city, provider, lines, companion=None) -> list[dict]:
    speaking = [_speaks(b, companion) for b in beats]
    specs = assemble(
        picks,
        beat_durations,
        seed=seed,
        city=city,
        objects=design_objects(provider, picks),
        companion=companion,
        speaking=speaking,
    )
    out = []
    for i in range(lines):
        idx = [k for k, b in enumerate(beats) if b["line"] == i]
        parts = [specs[k] for k in idx]
        line = dict(parts[0])
        line["beats"] = [
            {"narration": beats[k]["narration"], "share": beats[k]["share"], "pick": specs[k].get("pick", {})}
            for k in idx
        ]
        if len(parts) > 1:
            line["parts"] = [{k: v for k, v in p.items() if k != "transition"} for p in parts]
            line["shares"] = [beats[k]["share"] for k in idx]
            sfx, start = [], 0.0
            for part in parts:  # the line's sounds, each at its moment in the line
                sfx += [{**e, "at": round(e["at"] + start, 3)} for e in part.get("sfx", [])]
                start += part["duration_seconds"]
            line["sfx"] = sfx
            line["duration_seconds"] = round(start, 3)
        out.append(line)
    return out


def replan(
    provider: AIProvider,
    *,
    specs: list[dict],
    scenes: list[dict],
    durations: list[float],
    feedback: dict[int, str],
    seed: int,
    city: str = "new_york",
    notes: str | None = None,
    companion: dict | None = None,
) -> list[dict]:
    """Plan again the lines whose scenes do not show what they say (feedback: what the check saw and what is
    missing), keeping every other line's scenes as they are."""
    beats, picks = [], []
    for i, spec in enumerate(specs):
        for b in spec.get("beats") or [
            {"narration": scenes[i].get("narration", ""), "share": 1.0, "pick": spec.get("pick") or {}}
        ]:
            beats.append(
                {
                    "line": i,
                    "narration": b["narration"],
                    "share": b["share"],
                    "hud": scenes[i].get("hud", ""),
                    "visual": scenes[i].get("visual", ""),
                    "speaker": scenes[i].get("speaker", ""),
                }
            )
            picks.append(dict(b.get("pick") or {}))
    beat_durations = [durations[b["line"]] * b["share"] for b in beats]
    current = "\n\nCurrent choices per scene:\n" + "\n".join(f"{k}. {json.dumps(p)}" for k, p in enumerate(picks))
    redo = sorted(k for k, b in enumerate(beats) if b["line"] in feedback)
    extra = current + (
        "\n\nA reviewer looked at these scenes and they do NOT show what their line says. Choose again for every "
        "scene (return all of them, keep the others as they are), so the viewer SEES the line: another recipe, "
        "people, item, room, stat or an object to build.\n"
        + "\n".join(
            f"Scenes {[k for k in redo if beats[k]['line'] == i]}: {text}" for i, text in sorted(feedback.items())
        )
    )
    fresh = _ask(provider, beats, beat_durations, city, notes, extra)
    for k in redo:
        picks[k] = fresh[k]
    return _by_line(
        picks, beats, beat_durations, seed=seed, city=city, provider=provider, lines=len(specs), companion=companion
    )


MAX_OBJECTS = 3  # designs per video (one AI call each)


CHANGING = re.compile(
    r"\b(?:melt\w*|soft|rippl\w*|bend\w*|bent|warp\w*|sag\w*|flexible|rubbery|liquid\w*|droop\w*|"
    r"twist\w*|deform\w*|stretch\w*|wobbl\w*|abstract|loop|invisible|glowing aura)\b"
)


def concrete(name: str) -> bool:
    """A thing with a fixed shape; things changing ('melting office tower', 'soft glass window' on Nov 11) come
    out as shapeless blobs that show nothing."""
    return bool(name) and not CHANGING.search(name)


def design_objects(provider: AIProvider, picks: list[dict]) -> dict[str, dict]:
    """Design every thing the storyboard asked for that the engine has no model of (a few per video)."""
    names: list[str] = []
    for pick in picks:
        name = _object_name(pick.get("object"))
        if name and concrete(name) and name not in names:
            names.append(name)
    designs = {}
    for name in names[:MAX_OBJECTS]:
        design = design_object(provider, name)
        if design is not None:
            designs[name] = design
    return designs


def _object_name(value) -> str:
    return " ".join(str(value or "").lower().split())[:40]


def _speaks(beat: dict, companion: dict | None) -> bool:
    speaker = (beat.get("speaker") or "").strip().lower()
    return bool(companion and companion.get("name")) and speaker == companion["name"].strip().lower()


def assemble(
    picks: list[dict],
    durations: list[float],
    *,
    seed: int,
    city: str,
    objects: dict[str, dict] | None = None,
    companion: dict | None = None,
    speaking: list[bool] | None = None,
) -> list[dict]:
    """Build every scene from its recipe, with doors, flashes and shared places between scenes."""
    picks = [_clean(p) for p in picks]
    _ration_stats(picks)
    _limit_space(picks, durations)
    _striking_start(picks)
    seeds: dict[str, int] = {}
    takes: dict[str, int] = {}  # how many times each place was already shown: every take is framed anew
    specs = []
    for i, (pick, duration) in enumerate(zip(picks, durations, strict=True)):
        recipe = pick["recipe"]
        seeds.setdefault(recipe, seed + 97 * (len(seeds) + 1))  # same recipe = same place
        nxt = picks[i + 1] if i + 1 < len(picks) else None
        # Nov 20: in a 2.7 s line "people start to run" the door ate the scene (a door frame, no one running):
        # only a long line ends by walking through a door, and only into a different kind of place
        door_out = (
            bool(nxt)
            and recipe in DOOR_EXITS
            and nxt["recipe"] != recipe
            and duration >= DOOR_MIN_SECONDS
            and not (recipe == "street_run" and nxt["recipe"] in STREET_RECIPES)
        )
        spec = build(
            recipe,
            duration,
            seed=seeds[recipe],
            city=city,
            threat=pick["threat"],
            time_of_day=pick["time_of_day"],
            look=pick["look"],
            door_out=door_out,
            headline=pick.get("headline", ""),
            people=pick["people"],
            item=pick["item"],
            room=pick["room"],
            subject=pick["subject"],
            stat=pick["stat"],
            trend=pick["trend"],
            obj=(objects or {}).get(_object_name(pick.get("object"))),
            hands=pick["hands"],
            take=takes.get(recipe, 0),
            companion=companion if speaking and speaking[i] else None,
            screens=pick.get("screens", ""),
            gesture=pick["gesture"],
            event=pick["event"],
        )
        takes[recipe] = takes.get(recipe, 0) + 1
        if recipe == "custom":  # the hand-written scene module and its parameters, from the script's shot
            params = dict(pick.get("params") or {})
            spec["custom"] = {"module": pick.get("module", ""), "params": params}
            d = spec[
                "duration_seconds"
            ]  # sounds the script asks for (Dec 20: sounds, not text bubbles), at shares of d
            spec["sfx"] = [
                {"type": e["type"], "at": round(float(e["at"]) * d, 3)}
                for e in params.pop("sfx", [])
                if isinstance(e, dict) and e.get("type") in SFX and 0 <= float(e.get("at", -1)) < 1
            ]
        spec["pick"] = dict(pick)
        if not spec.get("look"):  # the illustrated look of the reference videos, unless the story asks for x-ray
            spec["look"] = "toon"  # what the director chose, to plan this scene again if it fails the check
        if spec["look"] == "toon":
            _cap_crowd(spec["environment"])
        if i:
            prev = picks[i - 1]
            through_door = prev["recipe"] in DOOR_EXITS and prev["recipe"] != recipe
            spec["transition"] = "flash" if through_door or prev["look"] != pick["look"] else "fade"
            if recipe == "custom" and prev["recipe"] == "custom":  # Dec 14: hard cuts, like real Shorts (no ghosting)
                spec["transition"] = "cut"
        try:
            specs.append(validate_spec(spec))
        except SpecError as exc:
            raise ProviderError(f"recipe {recipe} built an invalid scene: {exc}") from exc
    return specs


SLOW_STARTS = {"wake_up", "kitchen", "dark_room", "cafe_news", "theater", "park"}


def _striking_start(picks: list[dict]) -> None:
    """The first scene must grab the viewer. A calm room becomes the street with the story's main threat; a story
    without a threat opens instead on its own strongest picture (the person you meet, people sleeping rough)."""
    if not picks or picks[0]["recipe"] not in SLOW_STARTS:
        return
    if picks[0].get("event", "none") != "none":  # something already happens in it (Nov 18: keep the writer's shot)
        return
    threat = next((p["threat"] for p in picks if p["threat"] != "none"), None)
    if threat:
        picks[0] = {**picks[0], "recipe": "waterfront" if threat == "flood" else "street_watch", "threat": threat}
        return
    subject = next(
        (p for p in picks if p["recipe"] == "meet_person" or p["people"] == "rough_sleepers"),
        None,
    )
    if subject is not None:
        picks[0] = {**subject, "stat": "", "trend": "none"}
    else:
        picks[0] = {**picks[0], "recipe": "street_watch", "people": "busy"}


SIGNS = False  # 3D numbers and story screens are off; the code stays for videos that want them
MAX_GLOBAL_SHARE = 0.14  # just under the human-impact rule (15%): the planet is a short moment, never more


def _limit_space(picks: list[dict], durations: list[float]) -> None:
    """At most one look at the whole planet, and only if it is short: the script check refuses more (a video
    failed on Nov 11 with 16% of planet shots after the storyboard had been made)."""
    total = sum(durations) or 1.0
    kept = False
    for pick, d in zip(picks, durations, strict=True):
        if pick["recipe"] != "space":
            continue
        if not kept and d / total <= MAX_GLOBAL_SHARE:
            kept = True
            continue
        pick["recipe"] = "street_watch"
        pick["people"] = "busy" if pick["people"] == "rough_sleepers" else pick["people"]


MAX_STATS = 3


def _ration_stats(picks: list[dict]) -> None:
    """Big 3D numbers are for real numbers, a few per video: the aging video put '+10' (the counter again)
    in every scene and 'LOOP' at the end."""
    kept, last = 0, None
    for pick in picks:
        stat = pick["stat"]
        clock = re.fullmatch(r"\d{1,2}\s*[:.h]\s*\d{2}", stat)  # "08:00" is the counter's time, not a fact
        if not any(ch.isdigit() for ch in stat) or clock or stat == last or kept >= MAX_STATS:
            pick["stat"], pick["trend"] = "", "none"
            continue
        kept, last = kept + 1, stat


# The outlines of the illustrated look cost time per visible person: a street with ~200 people (crowd 120,
# onlookers 25, panic 55) took 2-3 min a frame and hit the 4 h render limit (Nov 14, English).
TOON_CROWD_CAPS = {"crowd": 60, "onlookers": 15, "panic": 25}


def _cap_crowd(env: dict) -> None:
    for key, cap in TOON_CROWD_CAPS.items():
        if isinstance(env.get(key), int | float) and env[key] > cap:
            env[key] = cap


def _clean(pick: dict) -> dict:
    out = dict(pick)
    if out.get("recipe") not in BUILDERS:
        out["recipe"] = "street_watch"
    if out.get("threat") not in THREATS:
        out["threat"] = "none"
    if out.get("time_of_day") not in TIMES:
        out["time_of_day"] = "day"
    # The dark wireframe x-ray look is gone: it does not fit the illustrated style of the reference videos, and in
    # the power-cut room (Nov 13, English) it left 6 s of black screen that the video QA rightly refused.
    out["look"] = "normal"
    for key, allowed, default in (
        ("people", PEOPLE, "busy"),
        ("item", ITEMS, "none"),
        ("room", ROOMS, "office"),
        ("subject", SUBJECTS, "sitting"),
        ("trend", TRENDS, "none"),
        ("hands", HANDS, "normal"),
        ("gesture", GESTURES, "none"),
        ("event", EVENTS, "none"),
    ):
        if out.get(key) not in allowed:
            out[key] = default
    # No signs floating in the picture (big 3D numbers, the story's text on every facade): the owner found them
    # out of place on Nov 12, and the reference videos tell everything with the scene itself.
    out["stat"] = str(out.get("stat") or "").strip()[:12] if SIGNS else ""
    out["screens"] = str(out.get("screens") or "").strip()[:28] if SIGNS else ""
    return out
