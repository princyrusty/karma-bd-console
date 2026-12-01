"""Upcoming events worth approaching a lead around.

Two kinds:
  * one-off events with confirmed dates (verified=True, with a source link)
  * yearly seasons and fixed observance days (verified=False for seasons: "typical timing, confirm yearly")

Edit EVENTS to add your own. Dates for one-offs are ISO 'YYYY-MM-DD'; yearly entries are 'MM-DD'.
A window that wraps the new year (e.g. 11-15 to 02-28) is handled.
"""
import json
import re
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterable, List, Optional


@dataclass(frozen=True)
class Event:
    name: str
    start: str
    end: str
    tags: tuple
    hook: str
    cities: tuple = ()          # empty = anywhere; otherwise matches if any word appears in the city text
    client_types: tuple = ()    # empty = useful for any client
    verified: bool = False
    source: str = ""


KUMBH_SRC = "https://deccanchronicle.com/nation/haridwar-kumbh-2027-to-be-held-from-january-14-to-april-20-1920343"
IYF_SRC = "https://internationalyogafestival.org/event/international-yoga-festival-2027/"

EVENTS = (
    Event("Haridwar Kumbh 2027", "2027-01-14", "2027-04-20", ("travel", "food", "health", "wellness", "retail"),
          "Millions of pilgrims: stays, food, transport, emergency care and local content demand all spike. "
          "Main bathing days: 6 Mar, 8 Mar, 14 Apr.",
          cities=("haridwar", "rishikesh", "dehradun", "roorkee"), verified=True, source=KUMBH_SRC),
    Event("International Yoga Festival, Rishikesh", "2027-03-09", "2027-03-15", ("wellness", "travel", "food"),
          "Yoga students and tourists fill Rishikesh; retreats, studios, cafes and stays are at their busiest.",
          cities=("rishikesh", "haridwar", "dehradun"), verified=True, source=IYF_SRC),
    Event("Char Dham Yatra season", "04-20", "11-10", ("travel", "food", "health", "retail"),
          "Pilgrim season across Uttarakhand. Opening dates are announced each year, usually around Basant Panchami; "
          "2026 opened on 19 April. Confirm 2027 dates when published.",
          cities=("uttarakhand", "dehradun", "rishikesh", "haridwar", "uttarkashi", "chamoli", "rudraprayag")),
    Event("Peak summer tourist season", "04-15", "06-30", ("travel", "food", "retail"),
          "Hill-station rush: bookings and walk-ins peak, so promotion has to start before it.",
          cities=("uttarakhand", "dehradun", "mussoorie", "nainital", "rishikesh", "almora")),
    Event("Winter wedding season", "11-15", "02-28", ("wedding", "travel", "food", "retail"),
          "Venues, photographers, planners and caterers book out; they decide on marketing before the rush.",
          client_types=()),
    Event("Spring wedding season", "04-15", "06-15", ("wedding", "travel", "food"),
          "Second wedding window of the year for venues, photographers and planners."),
    Event("Board exams and results", "02-15", "05-31", ("education",),
          "Parents and students are choosing next steps; results-story content lands well.",
          client_types=("university", "school_coaching", "generic")),
    Event("University admissions season", "04-01", "07-31", ("education",),
          "Applications are open and decisions are being made; referral partners are most receptive now.",
          client_types=("university", "school_coaching")),
    Event("World Health Day", "04-07", "04-07", ("health", "wellness", "education", "corporate"),
          "Natural hook for a health camp, awareness talk or check-up offer.", client_types=("hospital",)),
    Event("International Day of Yoga", "06-21", "06-21", ("wellness", "health", "education", "corporate"),
          "Institutions, offices and studios run events; a good moment for a tie-up or content collaboration."),
    Event("National Doctors' Day", "07-01", "07-01", ("health",),
          "Clinics and labs are in a recognition mindset; a good day to open a referral conversation.",
          client_types=("hospital",)),
    Event("Teachers' Day", "09-05", "09-05", ("education",),
          "Schools and coaching centres run events; a free session or camp for staff is welcome."),
    Event("World Heart Day", "09-29", "09-29", ("health", "wellness", "corporate"),
          "Hook for cardiac check-up camps at offices, gyms and clinics.", client_types=("hospital",)),
    Event("Diwali and corporate gifting season", "10-01", "11-15", ("corporate", "retail", "food", "wedding"),
          "Offices and shops plan gifting, offers and festive campaigns weeks ahead."),
    Event("Uttarakhand Foundation Day", "11-09", "11-09", ("all",),
          "State pride day: local-brand and community content gets extra attention."),
    Event("Year-end holidays and New Year", "12-20", "01-05", ("travel", "food", "wedding", "retail"),
          "Peak leisure travel and dining; cafes, stays and venues run packages.",
          cities=("uttarakhand", "dehradun", "mussoorie", "nainital", "rishikesh", "haridwar")),
)

TAG_RULES = (
    ("wedding", r"wedding|event|banquet|photograph|videograph|planner"),
    ("travel", r"travel|tour|hotel|stay|resort|homestay|adventure|venue|rafting"),
    ("wellness", r"yoga|wellness|gym|fitness|retreat|salon"),
    ("health", r"clinic|physician|paediatric|lab\b|pharmac|diagnostic|hospital|senior|elder|insurance|ayurved|dental"),
    ("education", r"school|college|coaching|counsel|education|training|polytechnic|preschool|kids|skill"),
    ("food", r"cafe|restaurant|food|café"),
    ("corporate", r"office|compan|bank|employer|corporate|factor"),
    ("property", r"real estate|builder|architect|interior|housing|property|loan"),
    ("retail", r"shop|boutique|store|showroom|gift|handicraft|brand|lifestyle|apparel"),
)


def tags_for_segment(name: str) -> set:
    n = (name or "").lower()
    tags = {t for t, rx in TAG_RULES if re.search(rx, n)}
    tags.add("all")
    return tags


@dataclass
class EventHit:
    name: str
    when: str
    status: str
    reach_out_by: str
    hook: str
    verified: bool
    source: str
    start: date
    segments: tuple = ()


def _d(md: str, year: int) -> date:
    m, d = md.split("-")
    return date(year, int(m), int(d))


def _window(ev: Event, today: date):
    """The occurrence that is happening now or is next; None if a one-off has already finished."""
    if len(ev.start) == 10:
        s, e = date.fromisoformat(ev.start), date.fromisoformat(ev.end)
        return (s, e) if e >= today else None
    wins = []
    for y in (today.year - 1, today.year, today.year + 1):
        s = _d(ev.start, y)
        e = _d(ev.end, y + (1 if ev.end < ev.start else 0))
        wins.append((s, e))
    for s, e in sorted(wins):
        if e >= today:
            return s, e
    return None


def _fmt(s: date, e: date) -> str:
    if s == e:
        return f"{s.day} {s:%b %Y}"
    if s.year == e.year:
        return f"{s.day} {s:%b} - {e.day} {e:%b %Y}"
    return f"{s.day} {s:%b %Y} - {e.day} {e:%b %Y}"


def _applies(ev: Event, tags: set, city: str, client_type: str) -> bool:
    if not (set(ev.tags) & tags):
        return False
    if ev.client_types and client_type not in ev.client_types:
        return False
    if ev.cities:
        c = (city or "").lower()
        if not any(w in c for w in ev.cities):
            return False
    return True


def upcoming(tags: Iterable[str], city: str = "", today: Optional[date] = None, horizon_days: int = 270,
             client_type: str = "", lead_days: int = 28) -> List[EventHit]:
    today = today or date.today()
    tags = set(tags) | {"all"}
    hits = []
    for ev in EVENTS:
        if not _applies(ev, tags, city, client_type):
            continue
        w = _window(ev, today)
        if not w:
            continue
        s, e = w
        active = s <= today
        if not active and (s - today).days > horizon_days:
            continue
        if active:
            status, reach = "happening now", "now"
        else:
            weeks = max((s - today).days // 7, 1)
            status = f"starts in {weeks} week{'s' if weeks != 1 else ''}"
            by = s - timedelta(days=lead_days)
            reach = "now" if by <= today else f"{by.day} {by:%b %Y}"
        when = _fmt(s, e) + ("" if ev.verified else " (typical timing)")
        hits.append(EventHit(ev.name, when, status, reach, ev.hook, ev.verified, ev.source, s))
    hits.sort(key=lambda h: (not h.verified, h.start))
    return hits


def for_segment(segment_name: str, city: str = "", today: Optional[date] = None, client_type: str = "",
                limit: int = 4) -> List[EventHit]:
    return upcoming(tags_for_segment(segment_name), city, today, client_type=client_type)[:limit]


def describe(hits: List[EventHit]) -> str:
    if not hits:
        return ""
    lines = []
    for h in hits:
        lines.append(f"{h.name} - {h.when} ({h.status}). {h.hook} Reach out by: {h.reach_out_by}."
                     + ("" if h.verified else " Confirm dates."))
    return "\n".join(lines)


def calendar(segment_names: Iterable[str], city: str = "", today: Optional[date] = None, client_type: str = "",
             horizon_days: int = 270) -> List[EventHit]:
    """Every relevant upcoming event for these segments, each listing which segments it helps."""
    merged = {}
    for seg in segment_names:
        for h in upcoming(tags_for_segment(seg), city, today, horizon_days, client_type):
            cur = merged.get(h.name)
            if cur:
                cur.segments = tuple(sorted(set(cur.segments) | {seg}))
            else:
                h.segments = (seg,)
                merged[h.name] = h
    return sorted(merged.values(), key=lambda h: h.start)


def export_json() -> str:
    """Used to embed the same event data in the n8n workflow."""
    return json.dumps([{
        "name": e.name, "start": e.start, "end": e.end, "tags": list(e.tags), "hook": e.hook,
        "cities": list(e.cities), "clientTypes": list(e.client_types), "verified": e.verified, "source": e.source,
    } for e in EVENTS])
