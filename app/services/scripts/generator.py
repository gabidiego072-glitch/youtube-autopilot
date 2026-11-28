"""Script generation for 'What would happen if...?' Shorts and long-form videos."""

import re

from pydantic import BaseModel, Field, ValidationError

from app.content.profile import is_off_topic, scale_problems
from app.core.errors import ProviderError
from app.models.enums import ClaimType, VideoFormat
from app.services.ai.base import AIProvider
from app.services.production.formats import FormatSpec
from app.services.scripts.prompts import (
    BEATS,
    HOOK_MAX_WORDS,
    PROMPT_VERSION,
    SCRIPT_SCHEMA,
    SYSTEM_PROMPT,
    WORDS_BUDGET,
    build_script_prompt,
)

WORDS_PER_SECOND = 2.5  # ~150 words per minute narration
# 2 in a Short: with 20-28 s, the hook, the companion's lines and the choice, 3 did not fit (Nov 16)
MIN_ESCALATIONS = {VideoFormat.SHORT: 2, VideoFormat.LONG: 6}


class ClaimDraft(BaseModel):
    text: str = Field(min_length=1)
    type: ClaimType
    source: str = ""


class SceneDraft(BaseModel):
    beat: str
    narration: str = Field(min_length=1)
    visual: str = Field(min_length=1)
    duration_seconds: float = Field(gt=0)
    scale: str = "street"
    human_subject: str = ""
    consequence: str = ""
    claims: list[ClaimDraft] = Field(default_factory=list)
    hud: str = ""  # on-screen counter for POV videos ("DÍA 1 · 07:42")
    speaker: str = ""  # "" or "narrator" = the narrator (you); otherwise the companion's name: their own voice
    phone: str = ""  # a text message from the companion shown on your phone during this line
    shot: dict = Field(default_factory=dict)  # the 3D scene of this line, chosen by the writer (recipe, event...)
    # the video opens on this line's shot (a hand script picks its most striking one; Nov 28: the flag was dropped
    # here, so the trampoline and bouncy-ball videos opened on their climax instead of the plane / the ball pit)
    cold_open: bool = False


class VisualBible(BaseModel):
    look: str
    recurring_subjects: list[dict] = Field(default_factory=list)
    palette: str = ""
    camera_language: str = ""
    companion: dict = Field(default_factory=dict)  # {name, gender, relation}: who lives the story with you
    choice: dict = Field(default_factory=dict)  # {question, a, b}: the viewer's choice at the end


class ScriptDraft(BaseModel):
    title_question: str = Field(min_length=5)
    hook: str = Field(min_length=1)
    scenes: list[SceneDraft] = Field(min_length=1)
    ending_type: str
    ending_line: str = Field(min_length=1)
    visual_bible: VisualBible
    provider: str
    model: str
    prompt_version: str = PROMPT_VERSION

    @property
    def call_to_action(self) -> str:
        return self.ending_line

    @property
    def full_text(self) -> str:
        return "\n\n".join(scene.narration.strip() for scene in self.scenes)

    @property
    def estimated_duration_seconds(self) -> float:
        """The larger of the model's scene estimates and a word-count estimate."""
        by_scenes = sum(scene.duration_seconds for scene in self.scenes)
        by_words = len(self.full_text.split()) / WORDS_PER_SECOND
        return round(max(by_scenes, by_words), 1)

    @property
    def claims(self) -> list[ClaimDraft]:
        return [claim for scene in self.scenes for claim in scene.claims]


def estimate_speech_seconds(text: str) -> float:
    return round(len(text.split()) / WORDS_PER_SECOND, 1)


QUESTION_WORDS = (  # English question endings (Spanish ones carry '¿')
    "and ",
    "so ",
    "what ",
    "would ",
    "could ",
    "how ",
    "why ",
    "which ",
    "who ",
    "where ",
    "do ",
    "did ",
    "will ",
    "can ",
)


def repair_ending(draft: ScriptDraft) -> None:
    """A question ending that only lacks its '?' is fixed instead of rejected."""
    line = draft.ending_line.rstrip()
    if draft.ending_type == "question" and not line.endswith("?"):
        if "¿" in line or line.lower().startswith(QUESTION_WORDS):
            fixed = line.rstrip(".!") + "?"
            last = draft.scenes[-1]
            if last.narration.rstrip().endswith(line):
                last.narration = last.narration.rstrip()[: -len(line)] + fixed
            draft.ending_line = fixed
        else:
            draft.ending_type = "surprising_conclusion"


MIN_COMPANION_LINES = 0  # Nov 18: explainer style; a companion is optional (it was 2, Nov 13)
MAX_LINE_WORDS = 16  # the prompt asks for 10 (Nov 18 reference: short lines, one step each); margin before rejecting


SPANISH = re.compile(
    r"[¿¡ñ]|\b(?:que|qué|pero|para|porque|cómo|está|estás|tú|también|después|ahora|mientras|aquí|calle|de|la|las|"
    r"los|el|del|por|favor|una|con|se|me|haz|mi|muy|todo|nada|vamos)\b",
    re.I,
)


def wrong_language(draft: ScriptDraft, language: str) -> list[int]:
    """Lines of an English script written in Spanish (Nov 16: the companion's lines and the last question of
    an English video came out in Spanish, copied from the Spanish examples of the prompt)."""
    if not (language or "").lower().startswith("en"):
        return []
    texts = [(i, f"{sc.narration} {getattr(sc, 'phone', '') or ''}") for i, sc in enumerate(draft.scenes)]
    texts.append((-1, f"{draft.ending_line} {draft.hook}"))
    return [i for i, text in texts if len(SPANISH.findall(text)) >= 2 or re.search(r"[¿¡ñ]", text)]


def structure_problems(draft: ScriptDraft, video_format: VideoFormat, language: str = "") -> list[str]:
    """Checks the 'What would happen if' structure. Empty list = OK."""
    problems = []
    beats = [scene.beat for scene in draft.scenes]
    if any(beat not in BEATS for beat in beats):
        problems.append("Unknown scene beat.")
    if beats[0] != "hook":
        problems.append("The first scene must be the hook.")
    if beats[-1] != "ending":
        problems.append("The last scene must be the ending.")
    if beats.count("escalation") < MIN_ESCALATIONS[video_format]:
        problems.append(f"Needs at least {MIN_ESCALATIONS[video_format]} escalation scenes.")
    if len(draft.hook.split()) > HOOK_MAX_WORDS:
        problems.append(f"Hook is longer than {HOOK_MAX_WORDS} words.")
    if video_format == VideoFormat.SHORT:  # one idea per line, said in a breath (Nov 11 audit: 18-27 words)
        for index, scene in enumerate(draft.scenes):
            words = len(scene.narration.split())
            if words > MAX_LINE_WORDS:
                problems.append(
                    f"Scene {index} narration has {words} words; at most {MAX_LINE_WORDS} (one thing you see "
                    "happen per line: split it or cut it)."
                )
    name = str((draft.visual_bible.companion or {}).get("name", "")).strip()
    if video_format == VideoFormat.SHORT and name:  # a personal story: the companion talks, not only the narrator
        spoken = sum(1 for scene in draft.scenes if (scene.speaker or "").strip().lower() == name.lower())
        if spoken < MIN_COMPANION_LINES:
            problems.append(
                f"{name} speaks {spoken} line(s); give {name} {MIN_COMPANION_LINES}-4 short lines of their own "
                f'(speaker "{name}"), reacting to what happens, like a real conversation.'
            )
    bad = wrong_language(draft, language)
    if bad:
        problems.append(
            f"Lines {bad} are in Spanish: this is an English channel. Write EVERY line in natural American English: "
            "the narrator, the companion's lines, the phone texts and the final question."
        )
    if draft.ending_type not in ("question", "surprising_conclusion"):
        problems.append("Unknown ending type.")
    if draft.ending_type == "question" and not draft.ending_line.rstrip().endswith("?"):
        problems.append("A question ending must end with '?'.")
    if not draft.claims:
        problems.append("The script makes no labelled claims.")
    if is_off_topic(draft.full_text + " " + draft.title_question):
        problems.append("Script drifts into video game / gaming content.")
    # Human-impact rule: what happens to us, not just to the planet.
    problems += scale_problems([(scene.scale, scene.duration_seconds) for scene in draft.scenes])
    for index, scene in enumerate(draft.scenes):
        if scene.beat in ("escalation", "climax"):
            if not scene.consequence.strip() or not scene.human_subject.strip():
                problems.append(f"Scene {index} needs a human subject and the consequence it shows.")
            if not scene.claims:
                problems.append(f"Scene {index} shows a consequence with no scientific claim behind it.")
    return problems


def generate_script(
    provider: AIProvider,
    *,
    spec: FormatSpec,
    topic: str,
    working_title: str,
    target_duration_seconds: int,
    language: str,
    niche: str | None = None,
    style_guide: str | None = None,
    notes: str | None = None,
    research: dict | None = None,
) -> ScriptDraft:
    prompt = build_script_prompt(
        video_format=spec.format,
        topic=topic,
        working_title=working_title,
        target_duration_seconds=target_duration_seconds,
        language=language,
        niche=niche,
        style_guide=style_guide,
        notes=notes,
        research=research,
    )
    problems: list[str] = []
    for _attempt in range(2):  # one retry, telling the AI exactly what was wrong
        ask = prompt
        if problems:
            ask += (
                "\n\nYour previous script was rejected for these reasons; fix them and keep the same premise:\n- "
                + "\n- ".join(problems)
            )
        result = provider.generate_json(system=SYSTEM_PROMPT, prompt=ask, schema=SCRIPT_SCHEMA)
        try:
            draft = ScriptDraft(**result.data, provider=result.provider, model=result.model)
        except ValidationError as exc:
            problems = [f"The JSON failed validation ({exc.error_count()} error(s)); follow the schema exactly."]
            continue
        repair_ending(draft)
        problems = structure_problems(draft, spec.format, language)
        # 1.5x the target's words: at 1.25x Gemini's 86-word script for a 20 s target was rejected twice and the
        # day's video was lost (Nov 16); 1.5x still keeps Shorts near 30 s instead of 45.
        words, budget = len(draft.full_text.split()), round(target_duration_seconds * WORDS_BUDGET * 1.5)
        if spec.format == VideoFormat.SHORT and words > budget:  # Gemini wrote 37-48 s for 32-45 s targets
            problems.append(f"The narration has {words} words; at most {budget}. Cut lines, keep the story.")
        if not problems:
            break
    if problems:
        raise ProviderError("Generated script rejected: " + " ".join(problems))
    if (
        spec.format == VideoFormat.SHORT
        and spec.max_duration_seconds is not None
        and draft.estimated_duration_seconds > spec.max_duration_seconds
    ):
        raise ProviderError(
            f"Generated Short runs ~{draft.estimated_duration_seconds}s, over the "
            f"{spec.max_duration_seconds}s limit. Regenerate or lower the target length."
        )
    return draft
