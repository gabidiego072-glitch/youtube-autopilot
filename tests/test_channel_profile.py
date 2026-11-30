from app.services.youtube.channel_settings import PROFILES, apply_profile


class FakeAPI:
    def __init__(self, scopes):
        self.calls = []
        self.scopes = scopes
        self.credentials = self
        self.http = self

    def access_token(self, http):
        return "tok"

    def get(self, url, params=None):
        class R:
            status_code = 200

            def json(_self):
                return {"scope": " ".join(self.scopes)}

        return R()

    def json(self, method, url, params=None, json=None):
        self.calls.append((method, params, json))
        if method == "GET":
            return {"items": [{"id": "UC1", "brandingSettings": {"channel": {"title": "Que pasaría "}}}]}
        return {}


def test_a_read_only_token_changes_nothing():
    api = FakeAPI(["https://www.googleapis.com/auth/youtube.readonly"])
    assert apply_profile(api, "es")["changed"] is False and api.calls == []


def test_the_profile_keeps_the_title_and_sets_description_country_language():
    api = FakeAPI(["https://www.googleapis.com/auth/youtube.force-ssl"])
    out = apply_profile(api, "en")
    sent = api.calls[-1][2]["brandingSettings"]["channel"]
    assert out["changed"] and sent["title"] == "Que pasaría " and sent["defaultLanguage"] == "en"
    assert sent["description"] == PROFILES["en"]["description"] and sent["country"] == "ES"
