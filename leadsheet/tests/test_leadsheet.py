import io
from unittest.mock import MagicMock

import pytest
from openpyxl import load_workbook

from leadsheet.core import generate, is_client, score_place
from leadsheet.emails import extract_emails, find_public_email
from leadsheet.export import COLUMNS, to_xlsx
from leadsheet.providers import GooglePlaces, OpenStreetMap, ProviderError, RawPlace
from leadsheet.segments import PLAYBOOKS, detect_client_type, segments_for


class Fake:
    """Returns places that depend on the query so segments get different pools."""
    def __init__(self, per_query=12):
        self.per_query = per_query

    def search(self, query, city, max_results=40):
        return [RawPlace(provider_id=f"{query}-{i}", name=f"{query} {i}", phone=f"98{abs(hash(query)) % 10**4:04d}{i:04d}",
                         website="https://x.example" if i % 2 else "", rating=4.2, reviews=50 + i, source="Fake")
                for i in range(self.per_query)]


def test_detect_type():
    assert detect_client_type("Doon Valley Hospital") == "hospital"
    assert detect_client_type("Graphic Era University") == "university"
    assert detect_client_type("Zzz Traders") == "generic"


def test_every_playbook_has_complete_segments():
    for key, pb in PLAYBOOKS.items():
        assert pb["segments"], key
        for s in pb["segments"]:
            assert s.queries and s.why and s.approach, (key, s.name)


def test_target_is_respected_and_balanced():
    res = generate("Doon Hospital", "Dehradun", "hospital", Fake(), target=100)
    assert len(res.leads) == 100
    counts = list(res.per_segment.values())
    assert max(counts) - min(counts) <= 1      # round-robin balance
    assert all(l.why and l.approach for l in res.leads)


def test_fewer_than_target_warns_instead_of_padding():
    res = generate("X", "Dehradun", "university", Fake(per_query=1), target=100)
    assert len(res.leads) < 100
    assert any("Only" in w for w in res.warnings)


def test_dedupe_and_filters_and_client_exclusion():
    class P:
        def search(self, q, c, n=40):
            return [RawPlace("1", "Alpha Clinic", phone="98765 43210"),
                    RawPlace("2", "alpha  clinic", phone="+91 98765-43210"),       # same business, different id
                    RawPlace("3", "No Contact Ltd"),                                # no phone or website
                    RawPlace("4", "Closed Co", phone="111", operational=False),
                    RawPlace("5", "Doon Hospital Main", phone="222")]               # the client itself
    res = generate("Doon Hospital", "Dehradun", "generic", P(), target=50)
    names = [l.name for l in res.leads]
    assert names == ["Alpha Clinic"]


def test_provider_error_becomes_warning_not_crash():
    class Bad:
        def search(self, *a, **k):
            raise ProviderError("quota")
    res = generate("X", "Y", "generic", Bad(), target=10)
    assert res.leads == [] and any("quota" in w for w in res.warnings)


def test_score_and_is_client():
    assert score_place(RawPlace("a", "n", phone="1", website="w", rating=4.5, reviews=100)) == 7
    assert score_place(RawPlace("a", "n")) == 0
    assert is_client("Max Hospital Dehradun", "Max Hospital")
    assert not is_client("Sharma Clinic", "Max Hospital")


def test_xlsx_roundtrip():
    res = generate("Doon Hospital", "Dehradun", "hospital", Fake(), target=30)
    wb = load_workbook(io.BytesIO(to_xlsx(res, "Doon Hospital", "hospital", "Dehradun")))
    assert wb.sheetnames == ["Leads", "Segments", "Event calendar", "Read me"]
    ws = wb["Leads"]
    assert [c.value for c in ws[1]] == [h for h, _ in COLUMNS]
    assert ws.max_row == 31 and ws["B2"].value and ws["K2"].value
    assert ws["L1"].value == "Upcoming events to pitch around"
    text = " ".join(str(c.value) for r in wb["Read me"].iter_rows() for c in r)
    assert "DND" in text


def test_extract_emails():
    html = '<a href="mailto:Info@Clinic.in">x</a> support@wixpress.com logo@2x.png other@gmail.com'
    assert extract_emails(html, "www.clinic.in") == ["info@clinic.in", "other@gmail.com"]


def test_find_public_email_tries_contact_page_and_survives_errors():
    import requests as rq
    http = MagicMock()
    ok = MagicMock(status_code=200, text="reach us: hello@shop.in")
    empty = MagicMock(status_code=200, text="nothing")
    http.get.side_effect = [rq.ConnectionError(), empty, ok]
    assert find_public_email("https://shop.in", http) == "hello@shop.in"
    assert find_public_email("javascript:alert(1)", http) is None


def test_google_provider_pages_and_parses():
    http = MagicMock()
    p1 = {"places": [{"id": "A", "displayName": {"text": "A Co"}, "nationalPhoneNumber": "0135 1", "rating": 4.5,
                      "userRatingCount": 10, "businessStatus": "OPERATIONAL"}], "nextPageToken": "T"}
    p2 = {"places": [{"id": "B", "displayName": {"text": "B Co"}, "websiteUri": "https://b.in",
                      "businessStatus": "CLOSED_PERMANENTLY"}]}
    http.post.side_effect = [MagicMock(status_code=200, json=lambda: p1), MagicMock(status_code=200, json=lambda: p2)]
    out = GooglePlaces("KEY", http=http).search("clinic", "Dehradun", 40)
    assert [o.name for o in out] == ["A Co", "B Co"] and out[1].operational is False
    assert http.post.call_args_list[1].kwargs["json"]["pageToken"] == "T"
    assert http.post.call_args.kwargs["headers"]["X-Goog-Api-Key"] == "KEY"
    with pytest.raises(ProviderError):
        GooglePlaces("")
    bad = MagicMock(); bad.post.return_value = MagicMock(status_code=403, text="denied")
    with pytest.raises(ProviderError):
        GooglePlaces("K", http=bad).search("x", "y")


def test_osm_provider_parses_and_identifies_itself():
    http = MagicMock()
    http.get.return_value = MagicMock(status_code=200, json=lambda: [
        {"name": "Shree Lab", "osm_type": "node", "osm_id": 7, "display_name": "Shree Lab, Dehradun",
         "extratags": {"contact:phone": "+91 135 000", "website": "https://lab.in"}}])
    out = OpenStreetMap(http=http, delay=0).search("diagnostic lab", "Dehradun")
    assert out[0].phone == "+91 135 000" and out[0].website == "https://lab.in" and out[0].provider_id == "osm:node:7"
    assert "User-Agent" in http.get.call_args.kwargs["headers"]


def test_streamlit_app_loads_clean():
    from pathlib import Path
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py"), default_timeout=30).run()
    assert not at.exception
    at.sidebar.radio[0].set_value('Client lead sheet').run()
    assert [b for b in at.button if b.label == 'Generate lead sheet'][0].disabled        # needs a client name first


from datetime import date
from leadsheet.events import describe, for_segment, tags_for_segment, upcoming


def test_kumbh_shown_for_haridwar_not_almora():
    d = date(2026, 12, 1)
    assert "Haridwar Kumbh 2027" in [h.name for h in upcoming({"travel"}, "Haridwar, Uttarakhand", d)]
    assert "Haridwar Kumbh 2027" not in [h.name for h in upcoming({"travel"}, "Almora, Uttarakhand", d)]


def test_finished_and_far_events_are_excluded():
    names = lambda d, **k: [h.name for h in upcoming({"travel", "wedding", "wellness"}, "Rishikesh", d, **k)]
    assert "International Yoga Festival, Rishikesh" not in names(date(2027, 4, 1))      # already over
    assert "Diwali and corporate gifting season" not in [h.name for h in upcoming({"corporate"}, "", date(2026, 12, 1))]


def test_wraparound_season_is_active_in_december():
    h = [x for x in upcoming({"wedding"}, "Dehradun", date(2026, 12, 1)) if x.name == "Winter wedding season"][0]
    assert h.status == "happening now" and h.reach_out_by == "now" and "typical" in h.when


def test_reach_out_date_is_four_weeks_before_start():
    h = [x for x in upcoming({"wellness"}, "Rishikesh", date(2026, 12, 1)) if x.name.startswith("International Yoga")][0]
    assert h.reach_out_by == "9 Feb 2027" and h.verified and h.source


def test_client_type_filter_and_tags():
    assert "World Health Day" not in [h.name for h in upcoming({"health"}, "", date(2027, 3, 1), client_type="university")]
    assert "World Health Day" in [h.name for h in upcoming({"health"}, "", date(2027, 3, 1), client_type="hospital")]
    assert {"wedding", "all"} <= tags_for_segment("Wedding & event planners")
    assert "education" in tags_for_segment("Coaching institutes")


def test_leads_carry_events_and_calendar_is_populated():
    res = generate("Doon Hospital", "Haridwar", "hospital", Fake(), target=30, today=date(2026, 12, 1))
    assert all(isinstance(l.events, str) for l in res.leads)
    assert any("Kumbh" in l.events for l in res.leads)
    assert res.calendar and all(h.segments for h in res.calendar)
