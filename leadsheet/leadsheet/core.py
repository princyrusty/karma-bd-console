"""Orchestration: search every segment, filter, score, de-duplicate and balance across segments."""
import re
from dataclasses import dataclass, field
from datetime import date
from difflib import SequenceMatcher
from typing import Callable, List, Optional, Sequence

from .events import calendar as event_calendar, describe, for_segment
from .providers import ProviderError, RawPlace
from .segments import PLAYBOOKS, Segment, segments_for


@dataclass
class Lead:
    segment: str
    name: str
    phone: str
    email: str
    website: str
    address: str
    rating: Optional[float]
    reviews: int
    maps_url: str
    score: int
    why: str
    approach: str
    source: str
    provider_id: str
    events: str = ""


@dataclass
class Result:
    leads: List[Lead] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    per_segment: dict = field(default_factory=dict)
    calendar: list = field(default_factory=list)


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def _digits(p: str) -> str:
    return re.sub(r"\D", "", p or "")[-10:]


def score_place(p: RawPlace) -> int:
    s = 0
    if p.phone:
        s += 3
    if p.website:
        s += 2
    if (p.rating or 0) >= 4.0:
        s += 1
    if 5 <= p.reviews <= 1500:
        s += 1
    return s


def is_client(name: str, client_name: str) -> bool:
    a, b = _norm(name), _norm(client_name)
    if not a or not b:
        return False
    return a == b or b in a or SequenceMatcher(None, a, b).ratio() >= 0.85


def generate(client_name: str, city: str, client_type: str, provider, target: int = 100,
             extra_queries: Sequence[str] = (), per_query: int = 40,
             email_finder: Optional[Callable[[str], Optional[str]]] = None,
             progress: Optional[Callable[[float, str], None]] = None,
             today: Optional[date] = None) -> Result:
    segments: List[Segment] = list(segments_for(client_type))
    extras = [q.strip() for q in extra_queries if q and q.strip()]
    if extras:
        segments.append(Segment("Your custom search terms", tuple(extras),
                                "Added by you for this client.",
                                "Use the opening that fits this specific client."))
    res = Result()
    pools = {s.name: [] for s in segments}
    seen_ids, seen_keys = set(), set()
    steps = sum(len(s.queries) for s in segments)
    done = 0
    for seg in segments:
        for q in seg.queries:
            done += 1
            if progress:
                progress(done / (steps + 1), f"{seg.name}: {q}")
            try:
                places = provider.search(q, city, per_query)
            except ProviderError as e:
                res.warnings.append(f"{seg.name} / {q}: {e}")
                continue
            for p in places:
                if not p.operational or not (p.phone or p.website):
                    continue
                if is_client(p.name, client_name):
                    continue
                key = (_norm(p.name), _digits(p.phone))
                if p.provider_id in seen_ids or key in seen_keys:
                    continue
                seen_ids.add(p.provider_id)
                seen_keys.add(key)
                pools[seg.name].append(Lead(seg.name, p.name, p.phone, "", p.website, p.address, p.rating,
                                            p.reviews, p.maps_url, score_place(p), seg.why, seg.approach,
                                            p.source, p.provider_id))
    for lst in pools.values():
        lst.sort(key=lambda l: (-l.score, -l.reviews))
    chosen: List[Lead] = []
    idx = {name: 0 for name in pools}
    while len(chosen) < target:
        progressed = False
        for name, lst in pools.items():
            if idx[name] < len(lst) and len(chosen) < target:
                chosen.append(lst[idx[name]])
                idx[name] += 1
                progressed = True
        if not progressed:
            break
    if email_finder:
        for i, l in enumerate(chosen):
            if l.website:
                if progress:
                    progress(0.9 + 0.1 * i / max(len(chosen), 1), f"Looking for a published email: {l.name}")
                l.email = email_finder(l.website) or ""
    cache = {}
    for l in chosen:
        if l.segment not in cache:
            cache[l.segment] = describe(for_segment(l.segment, city, today, client_type))
        l.events = cache[l.segment]
    res.calendar = event_calendar([sg.name for sg in segments], city, today, client_type)
    res.leads = chosen
    res.per_segment = {name: sum(1 for l in chosen if l.segment == name) for name in pools}
    if len(chosen) < target:
        res.warnings.append(f"Only {len(chosen)} usable leads found for a target of {target}. "
                            f"Try a nearby city, extra search terms, or another data source.")
    return res
