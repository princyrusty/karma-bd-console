"""Excel export."""
from datetime import date
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .segments import PLAYBOOKS, segments_for

COLUMNS = [("#", 5), ("Business", 34), ("Segment", 26), ("Phone", 16), ("Email (published by them)", 30),
           ("Website", 30), ("Address", 42), ("Rating", 8), ("Reviews", 9), ("Why they are a fit", 44),
           ("How to approach", 52), ("Upcoming events to pitch around", 60), ("Map", 14), ("Score", 7), ("Source", 16), ("Status", 14), ("Notes", 30)]


def to_xlsx(result, client_name: str, client_type: str, city: str, content: dict = None) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Leads"
    head_fill = PatternFill("solid", fgColor="1F3A5F")
    for c, (h, w) in enumerate(COLUMNS, 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), head_fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(c)].width = w
    for i, l in enumerate(result.leads, 1):
        row = [i, l.name, l.segment, l.phone, l.email, l.website, l.address, l.rating, l.reviews,
               l.why, l.approach, l.events, "Open map" if l.maps_url else "", l.score, l.source, "New", ""]
        ws.append(row)
        r = i + 1
        if l.website:
            ws.cell(r, 6).hyperlink = l.website
            ws.cell(r, 6).font = Font(color="0563C1", underline="single")
        if l.maps_url:
            ws.cell(r, 13).hyperlink = l.maps_url
            ws.cell(r, 13).font = Font(color="0563C1", underline="single")
        for c in (7, 10, 11, 12):
            ws.cell(r, c).alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COLUMNS))}{max(len(result.leads) + 1, 2)}"

    seg = wb.create_sheet("Segments")
    seg.append(["Segment", "Leads in this sheet", "Why they matter", "How to approach"])
    for c in seg[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), head_fill
    for s in segments_for(client_type):
        seg.append([s.name, result.per_segment.get(s.name, 0), s.why, s.approach])
    if "Your custom search terms" in result.per_segment:
        seg.append(["Your custom search terms", result.per_segment["Your custom search terms"], "Added by you.", ""])
    for col, w in zip("ABCD", (34, 20, 60, 70)):
        seg.column_dimensions[col].width = w
    for row in seg.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")

    cal = wb.create_sheet("Event calendar")
    cal.append(["Event", "When", "Status", "Reach out by", "Why it is a good moment", "Segments it helps", "Date confirmed?", "Source"])
    for c in cal[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), head_fill
    for h in result.calendar:
        cal.append([h.name, h.when, h.status, h.reach_out_by, h.hook, ", ".join(h.segments),
                    "Yes" if h.verified else "No, typical timing: confirm", h.source])
        if h.source:
            cal.cell(cal.max_row, 8).hyperlink = h.source
    for col, w in zip("ABCDEFGH", (34, 28, 18, 16, 70, 44, 24, 50)):
        cal.column_dimensions[col].width = w
    for row in cal.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")

    if content:
        ci = wb.create_sheet("Content ideas")
        ci.append(["Pillar", "Format", "Idea", "When"])
        for c in ci[1]:
            c.font, c.fill = Font(bold=True, color="FFFFFF"), head_fill
        for x in content["ideas"]:
            ci.append([x["pillar"], x["format"], x["idea"], x["when"]])
        cp = wb.create_sheet("30-day plan")
        cp.append(["Day", "Format", "Pillar", "Idea"])
        for c in cp[1]:
            c.font, c.fill = Font(bold=True, color="FFFFFF"), head_fill
        for x in content["calendar"]:
            cp.append([x["day"], x["format"], x["pillar"], x["idea"]])
        for sh, ws_ in ((ci, (16, 12, 90, 50)), (cp, (6, 12, 18, 100))):
            for col, w in zip("ABCD", ws_):
                sh.column_dimensions[col].width = w
            for row in sh.iter_rows(min_row=2):
                for c in row:
                    c.alignment = Alignment(wrap_text=True, vertical="top")

    info = wb.create_sheet("Read me")
    lines = [
        ("Lead sheet", True), (f"Client: {client_name}", False), (f"Playbook: {PLAYBOOKS.get(client_type, PLAYBOOKS['generic'])['label']}", False),
        (f"City: {city}", False), (f"Generated: {date.today().isoformat()}", False), (f"Leads: {len(result.leads)}", False), ("", False),
        ("What this is", True),
        ("Businesses and institutions from public listings. It is a prospecting list, not a list of people who have asked to be contacted.", False),
        ("Phone numbers are the numbers the business itself lists publicly. Emails appear only if the business printed one on its own website.", False),
        ("", False), ("Before you contact anyone", True),
        ("Check the number is not on the DND registry and use a registered number for promotional calls (TRAI rules).", False),
        ("Lead with something useful and relevant, offer an easy way to opt out, and keep a suppression list of anyone who says no.", False),
        ("Verify details before relying on them. Listings go stale.", False),
        ("Check your data provider's terms before storing or sharing exported listings.", False),
    ]
    for text, bold in lines:
        info.append([text])
        info.cell(info.max_row, 1).font = Font(bold=bold)
    if result.warnings:
        info.append([""])
        info.append(["Warnings from this run"])
        info.cell(info.max_row, 1).font = Font(bold=True)
        for w in result.warnings:
            info.append([w])
    info.column_dimensions["A"].width = 120
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


PROSPECT_COLS = [("#", 5), ("Business", 32), ("Field", 24), ("Fit", 8), ("Score", 7), ("Phone", 16), ("Email (published)", 30),
    ("Website", 28), ("Instagram", 28), ("Facebook", 28), ("LinkedIn", 28), ("YouTube", 24), ("X", 20), ("WhatsApp", 20),
    ("Find their socials", 18), ("Address", 40), ("Current business stats (public)", 52), ("Who handles their marketing (signal)", 40),
    ("Who to ask for", 24), ("Why they need us", 44), ("How we benefit them", 52), ("KARMA service to pitch", 36),
    ("Target price", 24), ("Best channel", 22), ("How to approach", 52), ("Opening line", 56), ("Good moments to pitch", 60),
    ("Why this score", 50), ("Map", 12), ("Status", 12), ("Notes", 30)]


def prospects_xlsx(prospects, city: str) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Prospects"
    fill = PatternFill("solid", fgColor="1F3A5F")
    for c, (h, w) in enumerate(PROSPECT_COLS, 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(c)].width = w
    colors = {"Hot": "F8CBAD", "Warm": "FFE699", "Cold": "DDEBF7"}
    for i, p in enumerate(prospects, 1):
        s = p.socials
        ws.append([i, p.name, p.field_label, p.fit, p.score, p.phone, p.email, p.website, s.get("instagram", ""),
                   s.get("facebook", ""), s.get("linkedin", ""), s.get("youtube", ""), s.get("x", ""), s.get("whatsapp", ""),
                   p.find_socials_url, p.address, p.stats, p.handler, p.who_to_ask, p.why, p.benefit, p.service, p.price,
                   p.channel, p.approach, p.opening, p.moments, "; ".join(p.reasons), p.maps_url, "New", ""])
        ws.cell(i + 1, 4).fill = PatternFill("solid", fgColor=colors.get(p.fit, "FFFFFF"))
        for col in range(1, len(PROSPECT_COLS) + 1):
            ws.cell(i + 1, col).alignment = Alignment(wrap_text=True, vertical="top")
        for col in (8, 9, 10, 11, 12, 15, 29):
            v = ws.cell(i + 1, col).value
            if v and str(v).startswith("http"):
                ws.cell(i + 1, col).hyperlink = v
                ws.cell(i + 1, col).font = Font(color="0563C1", underline="single")
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    info = wb.create_sheet("Read me")
    for line in (f"Prospects for KARMA Creation in {city}, built {date.today():%d %b %Y}.",
                 "Contacts are business listings and details the business published itself. No personal data is guessed.",
                 "Social links and tracking tags are read only from the business's own website. If missing, use the 'Find their socials' link.",
                 "'Who handles their marketing' comes from website footer credits. It is a signal, not a fact: confirm on the first call.",
                 "Turnover and ad spend are not public. The stats shown are public signals only.",
                 "Fit score: +2 phone, +1 email, +3 tracks or runs ads, +1 reachable on social or +2 website with no social, +1 rating 4+, +1 real customer base, -1 very large, +1 no agency, -1 agency on record.",
                 "Before calling, respect DND and TRAI rules. Use a registered number for promotional calls."):
        info.append([line])
    info.column_dimensions["A"].width = 140
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()
