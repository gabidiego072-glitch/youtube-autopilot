"""The channel's own profile: description, country and language (Nov 30, the owner asked for it).

Both channels had an empty description and no country or language, so YouTube had little to tell who they are for.
channels.update needs the youtube or youtube.force-ssl scope; with a read-only token it says so and changes nothing.
"""

from __future__ import annotations

from app.core.errors import ProviderError

DATA = "https://www.googleapis.com/youtube/v3"
WRITE_SCOPES = ("https://www.googleapis.com/auth/youtube", "https://www.googleapis.com/auth/youtube.force-ssl")
TOKENINFO = "https://oauth2.googleapis.com/tokeninfo"

PROFILES = {
    "es": {
        "description": (
            "Cada día, una pregunta loca de «¿Qué pasaría si…?» contada en 3D: qué pasaría de verdad, paso a paso. "
            "Ciencia, física y mucha imaginación en menos de un minuto. ¡Suscríbete y no te pierdas la siguiente!"
        ),
        "country": "ES",
        "defaultLanguage": "es",
        "keywords": '"qué pasaría si" curiosidades ciencia física animación 3D shorts',
    },
    "en": {
        "description": (
            'Every day, one crazy "What if…?" question brought to life in 3D: what would really happen, step by '
            "step. Science, physics and a lot of imagination in under a minute. Subscribe for the next one!"
        ),
        "country": "ES",
        "defaultLanguage": "en",
        "keywords": '"what if" science physics curiosity "3D animation" shorts',
    },
}


def granted_scopes(api) -> set[str]:
    """The scopes of the current access token (Google's tokeninfo; the token itself is never printed)."""
    try:
        token = api.credentials.access_token(api.http)
        response = api.http.get(TOKENINFO, params={"access_token": token})
    except (AttributeError, ProviderError):
        return set()
    return set((response.json().get("scope") or "").split()) if response.status_code == 200 else set()


def apply_profile(api, language: str) -> dict:
    """Set the profile for this language; returns what changed (never prints a token)."""
    profile = PROFILES["en" if language.startswith("en") else "es"]
    scopes = granted_scopes(api)
    if scopes and not scopes & set(WRITE_SCOPES):
        return {"changed": False, "reason": "the YouTube token cannot edit the channel (read/upload scopes only)"}
    data = api.json("GET", f"{DATA}/channels", params={"part": "brandingSettings", "mine": "true"})
    items = data.get("items") or []
    if not items:
        raise ProviderError("No YouTube channel for these credentials.")
    channel = items[0]
    branding = channel.get("brandingSettings") or {}
    before = dict(branding.get("channel") or {})
    branding["channel"] = {**before, **profile}  # keep the title and everything else as it is
    api.json(
        "PUT",
        f"{DATA}/channels",
        params={"part": "brandingSettings"},
        json={"id": channel["id"], "brandingSettings": {"channel": branding["channel"]}},
    )
    return {"changed": True, "fields": sorted(k for k in profile if before.get(k) != profile[k])}
