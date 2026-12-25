#!/usr/bin/env python3
"""YouTube-Autopilot: run the autonomous production pipeline (made to run unattended, e.g. daily in CI).

    python scripts/autopilot.py preflight
    python scripts/autopilot.py run --channel "Qué Pasaría Si" --format short --mode draft
    python scripts/autopilot.py resume <run_id>
    python scripts/autopilot.py approve <run_id>     # after reviewing the video: approve and continue
    python scripts/autopilot.py status [<run_id>]
    python scripts/autopilot.py render-shard <run_id> --shard 0 --shards 4   # parallel cloud rendering
    python scripts/autopilot.py ai-check             # verify the AI key (Gemini: free) with one tiny call
    python scripts/autopilot.py youtube-check        # verify the OAuth credentials (no upload)
    python scripts/autopilot.py upload-test video.mp4  # PRIVATE test upload (needs YOUTUBE_PUBLISHING_ENABLED)
    python scripts/autopilot.py sync-analytics       # YouTube Analytics -> learning loop
    python scripts/autopilot.py trends               # what the idea generator will see

A run stops at 'approval' unless it was started with --auto-publish AND YOUTUBE_PUBLISHING_ENABLED=true.
"""

import argparse
import json
import os
import sys
import uuid
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.core.errors import AutopilotError  # noqa: E402
from app.db.session import get_session_factory  # noqa: E402
from app.models import Channel, PipelineRun  # noqa: E402
from app.models.enums import (
    PrivacyStatus,  # noqa: E402
    RunStatus,  # noqa: E402
    VideoFormat,  # noqa: E402
)
from app.services.ai.factory import get_ai_provider  # noqa: E402
from app.services.analytics.sync import sync_youtube_metrics  # noqa: E402
from app.services.autopilot.factory import piper_binary, preflight, real_services, voice_tts  # noqa: E402
from app.services.autopilot.runner import approve_run, create_run, run_pipeline  # noqa: E402
from app.services.experiments import channel_standings  # noqa: E402
from app.services.production.short import render_scene_shard  # noqa: E402
from app.services.rendering.blender import Blender  # noqa: E402
from app.services.rendering.ffmpeg import FFmpeg  # noqa: E402
from app.services.trends.signals import collect_signals  # noqa: E402
from app.services.voice.piper import PiperTTS  # noqa: E402
from app.services.youtube.analytics_api import YouTubeAnalyticsCollector  # noqa: E402
from app.services.youtube.base import UploadRequest  # noqa: E402
from app.services.youtube.channel_report import ChannelReport  # noqa: E402
from app.services.youtube.data_api import YouTubeDataAPIPublisher  # noqa: E402


def summary(run: PipelineRun) -> dict:
    return {
        "run_id": str(run.id),
        "status": run.status.value,
        "current_step": run.current_step,
        "error": run.error,
        "project_id": str(run.project_id) if run.project_id else None,
        "usage": run.usage,
        # Expose the YouTube ID returned by the already-completed publish step.
        # This is read-only status output; it never retries or uploads anything.
        "youtube_video_id": next(
            (
                step.get("detail", {}).get("youtube_video_id")
                for step in run.steps
                if step.get("name") == "publish" and isinstance(step.get("detail"), dict)
            ),
            None,
        ),
        "youtube_privacy": next(
            (
                step.get("detail", {}).get("privacy")
                for step in run.steps
                if step.get("name") == "publish" and isinstance(step.get("detail"), dict)
            ),
            None,
        ),
        "steps": [{k: s.get(k) for k in ("name", "status", "attempts", "error")} for s in run.steps],
    }


def upload_language(meta: dict) -> str:
    """Language YouTube is told a video is in: the one its metadata says, else the channel's (CHANNEL_LANGUAGE).

    Until Dec 25 it was "es" when the metadata said nothing, and 18 English videos went up marked as Spanish."""
    language = meta.get("language") or os.environ.get("CHANNEL_LANGUAGE")
    if not language:
        raise AutopilotError('metadata.json has no "language" and CHANNEL_LANGUAGE is not set: nothing was uploaded')
    return language


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("preflight")
    run_p = sub.add_parser("run")
    run_p.add_argument("--channel", required=True, help="channel name (created if missing) or id")
    run_p.add_argument("--language", default="es", help="language of a NEW channel (es, en)")
    run_p.add_argument("--niche", default="curiosidades, ciencia y situaciones hipotéticas")
    run_p.add_argument("--format", choices=[f.value for f in VideoFormat], default="short")
    run_p.add_argument("--mode", choices=["preview", "draft", "lite", "hd", "final"], default="draft")
    run_p.add_argument("--auto-publish", action="store_true")
    run_p.add_argument("--until", help="stop after this step (e.g. storyboard)")
    resume_p = sub.add_parser("resume")
    resume_p.add_argument("run_id")
    resume_p.add_argument(
        "--reuse-renders", action="store_true", help="keep rendered clips and voice already on disk (no re-render)"
    )
    approve_p = sub.add_parser("approve")
    approve_p.add_argument("run_id")
    status_p = sub.add_parser("status")
    status_p.add_argument("run_id", nargs="?")
    shard_p = sub.add_parser("render-shard", help="render a subset of a run's scenes (after --until storyboard)")
    shard_p.add_argument("run_id")
    shard_p.add_argument("--shard", type=int, required=True)
    shard_p.add_argument("--shards", type=int, required=True)
    sub.add_parser("youtube-check")
    sub.add_parser("ai-check")
    publish_p = sub.add_parser("publish-file", help="upload a finished video folder (metadata.json + video)")
    publish_p.add_argument("folder", type=Path)
    upload_p = sub.add_parser("upload-test")
    upload_p.add_argument("video", type=Path)
    upload_p.add_argument("--title", default="Prueba privada YouTube-Autopilot")
    upload_p.add_argument("--thumbnail", type=Path)
    for name, help_text in (
        ("sync-analytics", "store YouTube Analytics snapshots of the channel's videos"),
        ("learning", "what the system has learnt so far (voices, music, length, hooks)"),
        ("daily-done", "exit 0 if today's video is already made or being made (for retries)"),
    ):
        channel_p = sub.add_parser(name, help=help_text)
        channel_p.add_argument("--channel", help="channel name or id (default: the first channel)")
    sub.add_parser("trends")
    report_p = sub.add_parser("channel-report", help="real YouTube data for every upload (views, retention, traffic)")
    report_p.add_argument("--days", type=int, default=120)
    report_p.add_argument("--out", type=Path, default=Path("channel_report.json"))
    profile_p = sub.add_parser("channel-profile", help="set the channel's description, country and language")
    profile_p.add_argument("--language", default="es")
    market_p = sub.add_parser("market-report", help="the most viewed recent 'what if' Shorts of the market")
    market_p.add_argument("--days", type=int, default=180)  # half a year: the biggest hits, not only this month
    market_p.add_argument("--out", type=Path, default=Path("market_report.json"))
    market_p.add_argument("--niche", choices=("whatif", "satisfy"), default="whatif")
    args = parser.parse_args()
    settings = get_settings()

    if args.command in (
        "youtube-check", "upload-test", "trends", "publish-file", "channel-report", "market-report", "channel-profile"
    ):  # fmt: skip
        return youtube_command(args, settings)
    if args.command == "ai-check":
        provider = get_ai_provider(settings)
        if hasattr(provider, "list_models"):
            models = provider.list_models()
            print(json.dumps({"provider": provider.name, "available_models": models}, indent=2))
            if settings.gemini_model not in models:
                print(f"GEMINI_MODEL={settings.gemini_model} is not in the list: pick one above.", file=sys.stderr)
                return 1
        result = provider.generate_json(
            system="Answer briefly.",
            prompt="Reply with ok=true.",
            schema={
                "type": "object",
                "properties": {"ok": {"type": "boolean"}},
                "required": ["ok"],
                "additionalProperties": False,
            },
        )
        print(json.dumps({"ok": result.data.get("ok"), "model": result.model, "usage": result.usage}, indent=2))
        return 0

    if args.command == "preflight":
        problems = preflight(settings)
        print(json.dumps({"ready": not problems, "problems": problems}, ensure_ascii=False, indent=2))
        return 0 if not problems else 1

    with get_session_factory()() as db:
        if args.command == "status":
            runs = (
                [db.get(PipelineRun, uuid.UUID(args.run_id))]
                if args.run_id
                else list(db.scalars(select(PipelineRun).order_by(PipelineRun.created_at.desc()).limit(10)))
            )
            print(json.dumps([summary(r) for r in runs if r], ensure_ascii=False, indent=2, default=str))
            return 0
        if args.command == "daily-done":
            channel = find_channel(db, args.channel)
            if args.channel and channel is None:
                print(f"Channel {args.channel!r} has no videos yet: make one.")
                return 1
            if settings.hand_scripts_only and channel is not None and not hand_script_waiting(db, channel):
                print("No hand-written script queued for this channel: no video today (hand_scripts_only).")
                return 0
            return daily_done(db, channel.id if channel else None)
        if args.command == "learning":
            channel = find_channel(db, args.channel)
            if channel is None:
                print("No channel yet.")
                return 0
            print(json.dumps(channel_standings(db, channel.id, channel.language), ensure_ascii=False, indent=2))
            return 0
        if args.command == "sync-analytics":
            channel = find_channel(db, args.channel)
            if args.channel and channel is None:
                print(json.dumps({"videos": 0, "note": f"channel {args.channel!r} has no videos yet"}))
                return 0
            collector = YouTubeAnalyticsCollector(settings)
            print(json.dumps(sync_youtube_metrics(db, collector, channel_id=channel.id if channel else None), indent=2))
            return 0
        if args.command == "render-shard":
            return render_shard(db, args, settings)
        problems = preflight(settings)
        if problems:
            print(json.dumps({"ready": False, "problems": problems}, ensure_ascii=False, indent=2))
            return 2
        # Progress goes to stderr so stdout stays one clean JSON document (the workflow parses it).
        services = real_services(settings, log=lambda *a: print(*a, file=sys.stderr, flush=True))
        if args.command == "run":
            channel = find_channel(db, args.channel)
            if channel is None:
                channel = Channel(name=args.channel, niche=args.niche, language=args.language)
                db.add(channel)
                db.commit()
            run = create_run(db, channel, VideoFormat(args.format), args.mode, args.auto_publish)
            run = run_pipeline(db, run, services, until=args.until)
        else:
            run = db.get(PipelineRun, uuid.UUID(args.run_id))
            services.reuse_existing = getattr(args, "reuse_renders", False)
            if args.command == "approve":
                approve_run(db, run)
            run = run_pipeline(db, run, services)
        print(json.dumps(summary(run), ensure_ascii=False, indent=2, default=str))
        return 0 if run.status.value in ("published", "waiting_approval") or args.command == "run" and args.until else 1


def find_channel(db, name_or_id: str | None):
    """A channel by id or name; without one, the oldest channel (the original Spanish one)."""
    if not name_or_id:
        return db.scalar(select(Channel).order_by(Channel.created_at))
    try:
        return db.get(Channel, uuid.UUID(name_or_id))
    except ValueError:
        return db.scalar(select(Channel).where(Channel.name == name_or_id))


def hand_script_waiting(db, channel) -> bool:
    """A queued hand-written script of this channel's language not made yet."""
    from app.services.autopilot.runner import _planned_used
    from app.services.styles import next_planned_topic

    topic = next_planned_topic(_planned_used(db, channel.id), channel.language)
    return bool(topic and topic.get("script"))


def daily_done(db, channel_id=None) -> int:
    """0 = today (UTC) already has a published / waiting video, or one started in the last 3 hours; 1 = make one.
    With channel_id, only that channel's runs count (each channel makes its own daily video)."""
    now = datetime.now(UTC)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    query = select(PipelineRun).where(PipelineRun.created_at >= start)
    if channel_id is not None:
        query = query.where(PipelineRun.channel_id == channel_id)
    # A test of one topic (input 'topic', never uploaded: auto_publish off) is not the daily video (Dec 19: the
    # hide-out test waiting for approval stopped every retry, and no Spanish video went up that day).
    runs = [run for run in db.scalars(query) if run.auto_publish or run.status == RunStatus.PUBLISHED]
    for run in runs:
        created = run.created_at if run.created_at.tzinfo else run.created_at.replace(tzinfo=UTC)
        if run.status in (RunStatus.PUBLISHED, RunStatus.WAITING_APPROVAL):
            print(f"Today's video exists: run {run.id} ({run.status.value}).")
            return 0
        if run.status in (RunStatus.RUNNING, RunStatus.QUEUED) and now - created < timedelta(hours=3):
            print(f"Today's video is being made: run {run.id}.")
            return 0
    print(f"No video yet today ({len(runs)} earlier attempt(s) failed or stalled): make one.")
    return 1


def render_shard(db, args, settings) -> int:
    """Render this shard's scenes into the run's work dir; the 'render' step later reuses the clips."""
    run = db.get(PipelineRun, uuid.UUID(args.run_id))
    work = Path(settings.media_root) / "autopilot" / str(run.id)
    production = work / "production.json"
    if not production.is_file():
        print(f"{production} not found: run the pipeline with --until storyboard first.", file=sys.stderr)
        return 2
    report = render_scene_shard(
        production,
        run.render_mode,
        work,
        blender=Blender(settings.blender_binary, settings.blender_timeout_seconds),
        ffmpeg=FFmpeg(settings.ffmpeg_binary, settings.ffprobe_binary),
        tts=voice_tts(settings, json.loads(production.read_text(encoding="utf-8")).get("voice", ""))
        or PiperTTS(piper_binary(settings), settings.piper_voice_model, settings.piper_length_scale),
        shard=args.shard,
        shards=args.shards,
        threads=settings.scene_render_threads,
    )
    print(json.dumps(report, indent=2))
    return 0


def youtube_command(args, settings) -> int:
    if args.command == "trends":
        signals = collect_signals(settings)
        print(json.dumps(signals.__dict__, ensure_ascii=False, indent=2))
        return 0
    publisher = YouTubeDataAPIPublisher(settings)
    if args.command == "market-report":
        from app.services.trends.market import QUERIES, SATISFY_QUERIES, channel_months, market_report

        queries = SATISFY_QUERIES if args.niche == "satisfy" else QUERIES
        report = market_report(
            publisher.api, days=args.days, per_query=50 if args.niche == "satisfy" else 25, queries=queries
        )
        # the 20 channels with the most viewed Shorts of the report: what they really did in the last 30 days
        top_ids: list[str] = []
        for video in report["videos"]:
            if video.get("channel_id") and video["channel_id"] not in top_ids:
                top_ids.append(video["channel_id"])
        report["channels_30d"] = channel_months(publisher.api, top_ids[:40])
        # mid-size channels (10k-2M subscribers): reachable examples, not giants
        mid: list[str] = []
        for video in report["videos"]:
            cid = video.get("channel_id")
            if (
                cid
                and cid not in mid
                and cid not in top_ids[:40]
                and 10_000 <= video.get("subscribers", 0) <= 2_000_000
            ):
                mid.append(cid)
        report["mid_channels_30d"] = channel_months(publisher.api, mid[:40])
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(report["summary"], ensure_ascii=False, indent=1))
        return 0
    if args.command == "channel-profile":
        from app.services.youtube.channel_settings import apply_profile

        print(json.dumps(apply_profile(publisher.api, args.language), ensure_ascii=False))
        return 0
    if args.command == "channel-report":
        end = date.today()
        report = ChannelReport(publisher.api).report(end - timedelta(days=args.days), end)
        text = json.dumps(report, ensure_ascii=False, indent=1)
        args.out.write_text(text, encoding="utf-8")
        print(text)
        return 0
    if args.command == "youtube-check":
        channel = publisher.channel()  # refreshes the access token, then reads the channel
        print(
            json.dumps(
                {
                    "ok": True,
                    "channel": channel,
                    "publishing_enabled": settings.youtube_publishing_enabled,
                    "public_allowed": settings.youtube_allow_public,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    if args.command == "publish-file":
        meta = json.loads((args.folder / "metadata.json").read_text(encoding="utf-8"))
        thumb = args.folder / meta["thumbnail"] if meta.get("thumbnail") else None
        result = publisher.upload(
            UploadRequest(
                video_path=args.folder / meta.get("video", "video.mp4"),
                title=meta["title"],
                description=meta["description"],
                tags=meta.get("tags", []),
                category_id=meta.get("category_id"),
                privacy=PrivacyStatus(meta.get("privacy", "private")),
                thumbnail_path=thumb,
                comment=meta.get("comment"),
                language=upload_language(meta),
            )
        )
        print(json.dumps(result.__dict__, ensure_ascii=False, indent=2))
        print(f"Studio: https://studio.youtube.com/video/{result.youtube_video_id}/edit")
        return 0
    # upload-test: always private, whatever the settings say.
    result = publisher.upload(
        UploadRequest(
            video_path=args.video,
            title=args.title,
            description="Subida de prueba automática (privada). YouTube-Autopilot.",
            privacy=PrivacyStatus.PRIVATE,
            thumbnail_path=args.thumbnail,
        )
    )
    print(json.dumps(result.__dict__, ensure_ascii=False, indent=2))
    print(f"Revisa el vídeo (privado) en https://studio.youtube.com/video/{result.youtube_video_id}/edit")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AutopilotError as exc:  # clear message, no traceback (and never a secret)
        print(f"error ({exc.code}): {exc.message}", file=sys.stderr)
        sys.exit(3)
