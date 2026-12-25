"""Channel report from REAL YouTube data: every upload with its reach, retention, hook and traffic.

Used to understand why views go up or down. Nothing here is estimated or invented: each number comes
from the YouTube Data API (title, publish time, duration, public view count) or the YouTube Analytics
API (watch time, retention curve, engaged views, traffic sources). A metric YouTube does not return is
left out (null), never guessed.

- engaged_ratio = engagedViews / views: share of views that kept watching past the first seconds
  (the closest the API gets to Studio's "viewed vs swiped away").
- retention: audienceWatchRatio at points of the video (0.0 = start, 1.0 = end). For Shorts it can be
  above 1 because of loops. "hook" is the ratio at 10 % of the video: how many are still there.
"""

from __future__ import annotations

import re
from collections import defaultdict
from datetime import date, datetime
from statistics import median
from zoneinfo import ZoneInfo

from app.core.errors import ProviderError
from app.services.youtube.channel_settings import granted_scopes
from app.services.youtube.oauth import GoogleAPI

DATA = "https://www.googleapis.com/youtube/v3"
REPORTS_URL = "https://youtubeanalytics.googleapis.com/v2/reports"
BASE_METRICS = (
    "views",
    "estimatedMinutesWatched",
    "averageViewDuration",
    "averageViewPercentage",
    "likes",
    "comments",
    "shares",
    "subscribersGained",
)
RETENTION_POINTS = (0.02, 0.1, 0.25, 0.5, 0.75, 1.0)
LOCAL = ZoneInfo("Europe/Madrid")
WEEKDAYS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")


def iso_seconds(duration: str) -> int:
    """'PT1M5S' -> 65."""
    match = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", duration or "")
    if not match:
        return 0
    d, h, m, s = (int(x or 0) for x in match.groups())
    return ((d * 24 + h) * 60 + m) * 60 + s


def _rows(data: dict) -> list[dict]:
    headers = [h["name"] for h in data.get("columnHeaders", [])]
    return [dict(zip(headers, row, strict=False)) for row in data.get("rows") or []]


class ChannelReport:
    def __init__(self, api: GoogleAPI) -> None:
        self.api = api
        self.notes: list[str] = []

    def report(self, start: date, end: date, retention_limit: int = 40) -> dict:
        videos = self.uploads()
        ids = [v["id"] for v in videos]
        totals = self.totals(ids, start, end)
        for video in videos:
            video.update(totals.get(video["id"], {}))
            views = video.get("views")
            engaged = video.get("engagedViews")
            video["engaged_ratio"] = round(engaged / views, 3) if views and engaged is not None else None
        for video in videos[:retention_limit]:
            video["retention"] = self.retention(video["id"], start, end)
            video["traffic"] = self.traffic(video["id"], start, end)
        return {
            "period": [start.isoformat(), end.isoformat()],
            "channel": self.channel(),
            "audience": self.audience(start, end),
            "videos": videos,
            "by_publish_slot": by_publish_slot(videos),
            "stuck": stuck(videos, datetime.now(LOCAL)),
            "daily_channel": self.daily(start, end),
            "can": sorted(scope.rsplit("/", 1)[-1] for scope in granted_scopes(self.api)),  # what the token may do
            "notes": self.notes,
        }

    def channel(self) -> dict | None:
        """Who the channel is: name, totals and the settings that decide who YouTube shows it to (Nov 27)."""
        try:
            data = self.api.json(
                "GET", f"{DATA}/channels", params={"part": "snippet,statistics,brandingSettings,status", "mine": "true"}
            )
        except ProviderError as exc:
            self.notes.append(f"channel: {exc}")
            return None
        items = data.get("items") or []
        if not items:
            return None
        item = items[0]
        snippet, stats = item.get("snippet", {}), item.get("statistics", {})
        branding = (item.get("brandingSettings") or {}).get("channel", {})
        return {
            "title": snippet.get("title"),
            "handle": snippet.get("customUrl"),
            "created": (snippet.get("publishedAt") or "")[:10],
            "country": snippet.get("country") or branding.get("country"),
            "default_language": snippet.get("defaultLanguage") or branding.get("defaultLanguage"),
            "description_chars": len(snippet.get("description") or ""),
            "keywords": branding.get("keywords"),
            "made_for_kids": (item.get("status") or {}).get("madeForKids"),
            "subscribers": None if stats.get("hiddenSubscriberCount") else int(stats.get("subscriberCount", 0) or 0),
            "videos": int(stats.get("videoCount", 0) or 0),
            "views": int(stats.get("viewCount", 0) or 0),
        }

    def audience(self, start: date, end: date) -> dict:
        """Where the viewers are and how old: which Spanish (Spain or Latin America) and which English to write."""
        out: dict = {}
        common = {"startDate": start.isoformat(), "endDate": end.isoformat()}
        try:
            rows = self._report(dimensions="country", metrics="views,averageViewPercentage", sort="-views",
                                maxResults=15, **common)  # fmt: skip
            out["countries"] = [
                {
                    "country": r["country"],
                    "views": int(r["views"]),
                    "avg_pct": round(float(r["averageViewPercentage"]), 1),
                }
                for r in rows
            ]
        except (ProviderError, KeyError, ValueError) as exc:
            self.notes.append(f"countries: {exc!r}")
        try:
            rows = self._report(dimensions="ageGroup,gender", metrics="viewerPercentage", **common)
            out["age_gender"] = [
                {"age": r["ageGroup"], "gender": r["gender"], "pct": round(float(r["viewerPercentage"]), 1)}
                for r in rows
            ]
        except (ProviderError, KeyError, ValueError) as exc:
            self.notes.append(f"age/gender: {exc!r}")
        return out

    # --- Data API ---------------------------------------------------------------------------------
    def uploads(self) -> list[dict]:
        channel = self.api.json("GET", f"{DATA}/channels", params={"part": "contentDetails", "mine": "true"})
        items = channel.get("items") or []
        if not items:
            raise ProviderError("No YouTube channel for these credentials.")
        playlist = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
        ids, token = [], None
        while True:
            params = {"part": "contentDetails", "playlistId": playlist, "maxResults": 50}
            if token:
                params["pageToken"] = token
            page = self.api.json("GET", f"{DATA}/playlistItems", params=params)
            ids += [i["contentDetails"]["videoId"] for i in page.get("items", [])]
            token = page.get("nextPageToken")
            if not token:
                break
        videos = []
        for chunk in range(0, len(ids), 50):
            data = self.api.json(
                "GET",
                f"{DATA}/videos",
                params={"part": "snippet,contentDetails,status,statistics", "id": ",".join(ids[chunk : chunk + 50])},
            )
            for item in data.get("items", []):
                published = datetime.fromisoformat(item["snippet"]["publishedAt"].replace("Z", "+00:00"))
                local = published.astimezone(LOCAL)
                stats = item.get("statistics", {})
                videos.append(
                    {
                        "id": item["id"],
                        "title": item["snippet"]["title"],
                        "published_local": local.strftime("%Y-%m-%d %H:%M"),
                        "weekday": WEEKDAYS[local.weekday()],
                        "hour": local.hour,
                        "duration_s": iso_seconds(item["contentDetails"].get("duration", "")),
                        "privacy": item["status"].get("privacyStatus"),
                        "public_view_count": int(stats.get("viewCount", 0) or 0),
                        "public_likes": int(stats.get("likeCount", 0) or 0),
                        "public_comments": int(stats.get("commentCount", 0) or 0),
                        "comments_off": "commentCount" not in stats,  # YouTube leaves the count out when they are off
                        "health": self._health(item),
                    }
                )
        videos.sort(key=lambda v: v["published_local"], reverse=True)
        return videos

    @staticmethod
    def _health(item: dict) -> dict:
        """What can keep a public video from being shown: kids flag, a claim in some countries, no language..."""
        status, content, snippet = item.get("status", {}), item.get("contentDetails", {}), item["snippet"]
        return {
            "made_for_kids": status.get("madeForKids"),
            "upload_status": status.get("uploadStatus"),
            "synthetic_media": status.get("containsSyntheticMedia"),
            "region_restriction": content.get("regionRestriction"),
            "rating": content.get("contentRating") or None,
            "definition": content.get("definition"),
            "category": snippet.get("categoryId"),
            "language": snippet.get("defaultLanguage"),
            "audio_language": snippet.get("defaultAudioLanguage"),
            "tags": len(snippet.get("tags") or []),
            "description_chars": len(snippet.get("description") or ""),
        }

    # --- Analytics API ----------------------------------------------------------------------------
    def _report(self, **params) -> list[dict]:
        return _rows(self.api.json("GET", REPORTS_URL, params={"ids": "channel==MINE", **params}))

    def totals(self, ids: list[str], start: date, end: date) -> dict[str, dict]:
        out: dict[str, dict] = {}
        for chunk in range(0, len(ids), 200):
            part = ids[chunk : chunk + 200]
            common = {
                "startDate": start.isoformat(),
                "endDate": end.isoformat(),
                "dimensions": "video",
                "filters": "video==" + ",".join(part),
                "sort": "-views",
                "maxResults": 200,
            }
            try:
                rows = self._report(metrics=",".join((*BASE_METRICS, "engagedViews")), **common)
            except ProviderError as exc:
                self.notes.append(f"engagedViews not available, report without it: {exc}")
                rows = self._report(metrics=",".join(BASE_METRICS), **common)
            for row in rows:
                out[row.pop("video")] = row
        return out

    def retention(self, video_id: str, start: date, end: date) -> dict | None:
        try:
            rows = self._report(
                startDate=start.isoformat(),
                endDate=end.isoformat(),
                dimensions="elapsedVideoTimeRatio",
                metrics="audienceWatchRatio,relativeRetentionPerformance",
                filters=f"video=={video_id}",
            )
        except ProviderError as exc:
            self.notes.append(f"retention {video_id}: {exc}")
            return None
        if not rows:
            return None
        curve = sorted((float(r["elapsedVideoTimeRatio"]), r) for r in rows)

        def at(point: float) -> dict:
            return min(curve, key=lambda item: abs(item[0] - point))[1]

        return {
            "watch_ratio": {str(p): round(float(at(p)["audienceWatchRatio"]), 3) for p in RETENTION_POINTS},
            "relative": {
                str(p): round(float(at(p)["relativeRetentionPerformance"]), 3)
                for p in RETENTION_POINTS
                if at(p).get("relativeRetentionPerformance") is not None
            },
            "hook": round(float(at(0.1)["audienceWatchRatio"]), 3),
            # the whole curve, to find the second where people leave
            "curve": [[round(p, 2), round(float(r["audienceWatchRatio"]), 3)] for p, r in curve],
        }

    def traffic(self, video_id: str, start: date, end: date) -> dict | None:
        try:
            rows = self._report(
                startDate=start.isoformat(),
                endDate=end.isoformat(),
                dimensions="insightTrafficSourceType",
                metrics="views",
                filters=f"video=={video_id}",
            )
        except ProviderError as exc:
            self.notes.append(f"traffic {video_id}: {exc}")
            return None
        return {r["insightTrafficSourceType"]: int(r["views"]) for r in rows}

    def daily(self, start: date, end: date) -> list[dict]:
        try:
            return self._report(
                startDate=start.isoformat(),
                endDate=end.isoformat(),
                dimensions="day",
                metrics="views,engagedViews,subscribersGained,subscribersLost",
                sort="day",
            )
        except ProviderError:
            return self._report(
                startDate=start.isoformat(),
                endDate=end.isoformat(),
                dimensions="day",
                metrics="views,subscribersGained,subscribersLost",
                sort="day",
            )


def stuck(videos: list[dict], now: datetime, hours: int = 24, few: int = 50) -> list[dict]:
    """Public for a day and nearly unseen: YouTube did not show it (in December 2026 it had a fault with new Shorts).

    That is not a bad video, which still gets its first few hundred views. Never delete it or upload it again: wait."""
    out = []
    for video in videos:
        published = datetime.strptime(video["published_local"], "%Y-%m-%d %H:%M").replace(tzinfo=LOCAL)
        age = (now - published).total_seconds() / 3600
        if video.get("privacy") == "public" and age >= hours and video["public_view_count"] < few:
            out.append(
                {"id": video["id"], "title": video["title"], "views": video["public_view_count"], "hours": round(age)}
            )
    return out


def by_publish_slot(videos: list[dict]) -> dict:
    """Median views by publish hour and weekday (only public videos with analytics)."""
    hours, days = defaultdict(list), defaultdict(list)
    for video in videos:
        if video.get("privacy") != "public" or video.get("views") is None:
            continue
        hours[video["hour"]].append(video["views"])
        days[video["weekday"]].append(video["views"])
    return {
        "hour": {h: {"videos": len(v), "median_views": median(v)} for h, v in sorted(hours.items())},
        "weekday": {d: {"videos": len(v), "median_views": median(v)} for d, v in days.items()},
    }
