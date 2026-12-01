import pytest
from datetime import date

from leadsheet.providers import GooglePlaces, OverpassOSM, ProviderError, selectors_for
from leadsheet.prospects import find_prospects
from leadsheet.store import Store


class Resp:
    def __init__(self, data, code=200):
        self._d, self.status_code, self.text = data, code, str(data)[:50]

    def json(self):
        return self._d


class FakeHttp:
    def __init__(self, overpass, geo=None, fail_first=False):
        self.calls, self.overpass, self.fail_first = [], overpass, fail_first
        self.geo = geo if geo is not None else [{"boundingbox": ["30.2", "30.4", "78.0", "78.1"]}]

    def get(self, url, **kw):
        self.calls.append(("get", url, kw))
        return Resp(self.geo)

    def post(self, url, **kw):
        self.calls.append(("post", url, kw))
        if self.fail_first and sum(1 for c in self.calls if c[0] == "post") == 1:
            return Resp({}, 429)
        return Resp(self.overpass)


ELEMENTS = {"elements": [
    {"type": "node", "id": 1, "tags": {"name": "Cafe Doon", "amenity": "cafe", "phone": "+91 98765 43210;+91 135 222222",
                                       "website": "cafedoon.in", "email": "hi@cafedoon.in", "contact:instagram": "@cafedoon",
                                       "addr:street": "Rajpur Road", "addr:city": "Dehradun"}},
    {"type": "way", "id": 2, "tags": {"amenity": "cafe"}},                       # no name: skipped
    {"type": "node", "id": 3, "tags": {"name": "Bare Cafe", "amenity": "cafe", "contact:facebook": "https://facebook.com/bare"}},
]}


def test_selectors_pick_longest_keyword_and_fall_back_to_name():
    assert 'amenity"="cafe' in selectors_for("best cafe")[0]
    assert selectors_for("it company")[0] == '["office"="it"]'
    assert selectors_for("zebra farm")[0].startswith('["name"~"zebra farm"')
    assert selectors_for("") == []


def test_overpass_parses_contacts_and_socials():
    http = FakeHttp(ELEMENTS)
    prov = OverpassOSM(http=http, contact="me@example.com", sleep=lambda s: None)
    out = prov.search("cafe", "Dehradun", 20)
    assert [p.name for p in out] == ["Cafe Doon", "Bare Cafe"]
    a = out[0]
    assert a.phone == "+91 98765 43210" and a.website == "http://cafedoon.in" and a.email == "hi@cafedoon.in"
    assert a.socials["instagram"] == "https://instagram.com/cafedoon" and a.address == "Rajpur Road, Dehradun"
    assert out[1].socials["facebook"] == "https://facebook.com/bare"
    assert "me@example.com" in [c for c in http.calls if c[0] == "get"][0][2]["headers"]["User-Agent"]


def test_overpass_asks_server_once_per_selector_set_and_retries_second_server():
    http = FakeHttp(ELEMENTS, fail_first=True)
    prov = OverpassOSM(http=http, sleep=lambda s: None)
    prov.search("cafe", "Dehradun")
    prov.search("coffee cafe", "Dehradun")      # same tag set: served from cache
    posts = [c for c in http.calls if c[0] == "post"]
    assert len(posts) == 2 and posts[0][1] != posts[1][1]          # first server 429, second answered
    assert len([c for c in http.calls if c[0] == "get"]) == 1      # city looked up once


def test_overpass_unknown_city_and_busy_servers_raise_cleanly():
    with pytest.raises(ProviderError):
        OverpassOSM(http=FakeHttp(ELEMENTS, geo=[]), sleep=lambda s: None).search("cafe", "Nowhereville")

    class Down(FakeHttp):
        def post(self, url, **kw):
            return Resp({}, 504)
    with pytest.raises(ProviderError):
        OverpassOSM(http=Down({}), sleep=lambda s: None).search("cafe", "Dehradun")


def test_prospects_from_free_source_keep_email_and_socials():
    prov = OverpassOSM(http=FakeHttp(ELEMENTS), sleep=lambda s: None)
    out, warn = find_prospects(["cafe"], "Dehradun", prov, per_field=5, enrich_sites=False, today=date(2026, 12, 1))
    cafe = next(p for p in out if p.name == "Cafe Doon")
    assert cafe.email == "hi@cafedoon.in" and cafe.socials["instagram"].endswith("/cafedoon")
    assert "no rating in this data source" in cafe.stats and cafe.fit in ("Hot", "Warm", "Cold")


def test_google_guard_stops_before_the_request_and_counter_resets_monthly():
    store = Store(":memory:")
    calls = []

    class G:
        def post(self, *a, **k):
            calls.append(1)
            return Resp({"places": []})
    prov = GooglePlaces("k", http=G(), guard=lambda: store.bump("google", 2, date(2026, 12, 1)))
    prov.search("cafe", "Dehradun")
    prov.search("hotel", "Dehradun")
    with pytest.raises(ValueError):
        prov.search("gym", "Dehradun")
    assert len(calls) == 2 and store.usage("google", date(2026, 12, 20)) == 2
    assert store.usage("google", date(2027, 1, 1)) == 0
