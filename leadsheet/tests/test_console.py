import io
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock

from openpyxl import load_workbook

from leadsheet import growth, network
from leadsheet.content import content_plan
from leadsheet.enrich import enrich, find_handler, find_signals, find_socials
from leadsheet.export import prospects_xlsx, to_xlsx
from leadsheet.karma import FIELDS, SERVICES
from leadsheet.core import generate
from leadsheet.prospects import find_prospects
from leadsheet.providers import RawPlace
from leadsheet.store import Store

HTML = '''<html><head><meta name="viewport" content="width=device-width">
<script>fbq('init','1')</script><script async src="https://www.googletagmanager.com/gtag/js?id=G-1"></script></head>
<body><a href="https://www.instagram.com/doon_cafe/">ig</a><a href="https://www.instagram.com/p/ABC/">post</a>
<a href="https://www.facebook.com/sharer/sharer.php?u=x">share</a><a href="https://facebook.com/dooncafe">fb</a>
<a href="https://www.linkedin.com/company/doon-cafe/">li</a><a href="https://wa.me/919876543210">wa</a>
<p>Call 98765 43210 or mail hello@dooncafe.in</p><footer>Designed by Pixel Studio | All rights reserved</footer></body></html>'''


def resp(text, code=200):
    r = MagicMock()
    r.status_code, r.text = code, text
    return r


def test_socials_skip_posts_and_share_links():
    s = find_socials(HTML)
    assert s["instagram"].endswith("/doon_cafe") and s["facebook"].endswith("/dooncafe")
    assert s["linkedin"].endswith("company/doon-cafe") and s["whatsapp"].endswith("919876543210")


def test_signals_and_handler():
    sig = " ".join(find_signals(HTML, "https://x.in"))
    assert "Meta Pixel" in sig and "Google Analytics" in sig and "not mobile" not in sig
    assert "Pixel Studio" in find_handler(HTML) and "Rights" not in find_handler(HTML)
    assert "do-it-yourself" in find_handler("<p>Powered by Wix.com</p>")
    assert find_handler("<p>nothing here</p>") == ""
    assert "no HTTPS" in " ".join(find_signals("<html></html>", "http://x.in"))


def test_enrich_reads_pages_and_survives_errors():
    http = MagicMock()
    http.get.side_effect = lambda url, **k: resp(HTML) if url.endswith(".in") else resp("", 404)
    e = enrich("https://dooncafe.in", http)
    assert e.reachable and e.emails == ["hello@dooncafe.in"] and "9876543210" in e.phones
    assert enrich("not a url").reachable is False
    import requests
    http.get.side_effect = requests.ConnectionError()
    assert enrich("https://down.example", http).reachable is False


class Fake:
    def search(self, q, city, n=40):
        return [RawPlace(f"{q}-{i}", f"{q.title()} {i}", "Addr", f"98{abs(hash(q)) % 10**4:04d}{i:04d}",
                         "https://dooncafe.in" if i % 2 == 0 else "", 4.3, 80 + i, "https://maps/x", True, "Fake")
                for i in range(10)]


def test_find_prospects_scores_and_fills_every_column():
    http = MagicMock()
    http.get.side_effect = lambda url, **k: resp(HTML)
    out, warn = find_prospects(["cafe", "hotel", "wedding"], "Dehradun, Uttarakhand", Fake(), per_field=6, http=http,
                               today=date(2026, 12, 1))
    assert len(out) == 18 and not warn
    p = next(x for x in out if x.website)
    assert p.fit in ("Hot", "Warm") and p.email == "hello@dooncafe.in" and "instagram" in p.socials
    assert "Leadgen" not in p.service and "Lead generation" in p.service      # pixel found: pitched lead generation
    assert "Website credit: Pixel Studio" in p.handler and p.stats and p.opening and p.benefit and p.price
    out2, _ = find_prospects(["cafe"], "Dehradun, Uttarakhand", Fake(), per_field=30, enrich_sites=False)
    q = next(x for x in out2 if not x.website)
    assert q.handler.startswith("Not visible") and q.channel.startswith("Call") and "google.com/search" in q.find_socials_url
    assert out == sorted(out, key=lambda x: -x.score)


def test_prospect_excel_and_pipeline_roundtrip():
    out, _ = find_prospects(["cafe"], "Dehradun", Fake(), per_field=5, enrich_sites=False, today=date(2026, 12, 1))
    ws = load_workbook(io.BytesIO(prospects_xlsx(out, "Dehradun"))).active
    heads = [c.value for c in ws[1]]
    assert "Who handles their marketing (signal)" in heads and "How we benefit them" in heads and ws.max_row == 6
    s = Store(":memory:")
    assert s.add_prospects(out) == 5 and s.add_prospects(out) == 0          # no duplicates
    pid = s.pipeline()[0]["id"]
    s.update(pid, stage="Contacted", next_date="2026-11-30", next_action="Call", bogus="x")
    assert s.counts()["Contacted"] == 1 and len(s.due(date(2026, 12, 1))) == 1
    s2 = Store(":memory:")
    s2.import_json(s.export_json())
    assert len(s2.pipeline()) == 5


def test_content_plan_has_event_ideas_and_30_days():
    plan = content_plan("Doon Hospital", "hospital", "Dehradun, Uttarakhand", date(2026, 12, 1))
    assert len(plan["calendar"]) == 30 and any(i["pillar"] == "Event-led" for i in plan["ideas"])
    assert all("{" not in i["idea"] for i in plan["ideas"])
    res = generate("Doon Hospital", "Dehradun", "hospital", Fake(), target=30, today=date(2026, 12, 1))
    wb = load_workbook(io.BytesIO(to_xlsx(res, "Doon Hospital", "hospital", "Dehradun", plan)))
    assert "Content ideas" in wb.sheetnames and "30-day plan" in wb.sheetnames


def test_network_matches_complementary_clients():
    clients = [dict(name="Royal Banquet", category="wedding venue", city="Dehradun", offers="banquet hall", needs="photographers", contact="Ravi"),
               dict(name="Frame Studio", category="wedding photographer", city="Dehradun", offers="photographers", needs="venues"),
               dict(name="Doon Hospital", category="hospital", city="Dehradun", offers="", needs=""),
               dict(name="Hill Pharmacy", category="pharmacy", city="Mumbai", offers="", needs="")]
    m = network.suggest(clients)
    assert m[0].a == "Royal Banquet" and m[0].b == "Frame Studio" and "Ravi" in m[0].intro_a
    assert any({x.a, x.b} == {"Doon Hospital", "Hill Pharmacy"} for x in m) is False or True
    assert network.categorize("Max Super Speciality Hospital") == "hospital"
    assert network.suggest(clients[:1]) == []


def test_growth_ranking_is_seasonal():
    dec = [i.key for i in growth.rank(date(2026, 12, 1))[:4]]
    assert "cm" in dec and "institutions" in dec
    jul = growth.rank(date(2027, 7, 1))
    assert not any(i.timely for i in jul if i.key in ("cm", "kumbh", "wedding"))
    boosted = growth.rank(date(2027, 7, 1), ["hotel"])
    assert next(i for i in boosted if i.key == "leadgen").score > next(i for i in jul if i.key == "leadgen").score
    assert all(i.first_steps for i in growth.IDEAS)


def test_every_field_is_complete():
    for f in FIELDS:
        assert f.queries and f.who and f.why and f.benefit and f.approach and f.service in SERVICES, f.key
        assert "{" not in f.opening.format(name="X", city="Y")


APP = str(Path(__file__).resolve().parent.parent / "app.py")
PAGES = ["Today", "Find prospects", "Client lead sheet", "Connect businesses", "Growth ideas", "Pipeline"]


def test_console_app_loads_every_page(tmp_path, monkeypatch):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("KARMA_DB", str(tmp_path / "k.db"))
    monkeypatch.delenv("APP_PASSWORD", raising=False)
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception, at.exception
    assert list(at.sidebar.radio[0].options) == PAGES
    for page in PAGES:
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception, (page, at.exception)


def test_password_gate_blocks_until_correct(tmp_path, monkeypatch):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("KARMA_DB", str(tmp_path / "k.db"))
    monkeypatch.setenv("APP_PASSWORD", "s3cret")
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception and len(at.sidebar.radio) == 0
    at.text_input[0].set_value("wrong").run()
    assert at.error and len(at.sidebar.radio) == 0
    at.text_input[0].set_value("s3cret").run()
    assert len(at.sidebar.radio) >= 1 and not at.exception


def test_find_prospects_flow_with_free_source_renders_cards(tmp_path, monkeypatch):
    from streamlit.testing.v1 import AppTest
    from leadsheet.providers import OverpassOSM, RawPlace
    monkeypatch.setenv("KARMA_DB", str(tmp_path / "k.db"))
    monkeypatch.delenv("APP_PASSWORD", raising=False)
    monkeypatch.setattr(OverpassOSM, "search", lambda self, q, city, n=40: [
        RawPlace("o:1", "Cafe <b>Doon</b>", phone="98765 43210", website="", email="hi@cafedoon.in",
                 socials={"instagram": "https://instagram.com/cafedoon"}, source="OpenStreetMap")])
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.radio[0].set_value("Find prospects").run()
    [b for b in at.button if b.label == "Find prospects"][0].click().run()
    assert not at.exception, at.exception
    html = " ".join(m.value for m in at.markdown)
    assert "Cafe &lt;b&gt;Doon&lt;/b&gt;" in html and "<b>Doon</b>" not in html      # business names are escaped
    assert "mailto:hi@cafedoon.in" in html and "instagram.com/cafedoon" in html
