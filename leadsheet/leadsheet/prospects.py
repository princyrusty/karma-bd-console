"""Feature 1: prospects for KARMA itself, across many fields, with contacts, socials, stats and how to approach."""
import re
from dataclasses import dataclass, field
from datetime import date
from typing import Callable, Dict, List, Optional, Sequence
from urllib.parse import quote_plus

from .core import _digits, _norm
from .enrich import Enrichment, enrich_many
from .events import describe, upcoming
from .karma import FIELD_BY_KEY, FIELDS, SERVICES, Field
from .providers import ProviderError


@dataclass
class Prospect:
    field_key: str
    field_label: str
    name: str
    phone: str = ""
    email: str = ""
    website: str = ""
    address: str = ""
    city: str = ""
    rating: Optional[float] = None
    reviews: int = 0
    maps_url: str = ""
    socials: Dict[str, str] = field(default_factory=dict)
    signals: List[str] = field(default_factory=list)
    handler: str = ""
    stats: str = ""
    score: int = 0
    fit: str = "Cold"
    reasons: List[str] = field(default_factory=list)
    who_to_ask: str = ""
    why: str = ""
    benefit: str = ""
    service: str = ""
    price: str = ""
    channel: str = ""
    approach: str = ""
    opening: str = ""
    moments: str = ""
    find_socials_url: str = ""
    source: str = ""
    provider_id: str = ""


def _score(p: Prospect, f: Field):
    pts, why = 0, []

    def add(n, t):
        nonlocal pts
        pts += n
        why.append(f"{'+' if n > 0 else ''}{n} {t}")
    if p.phone:
        add(2, "has a listed phone")
    if p.email:
        add(1, "published email")
    if any("Pixel" in s or "Ads tag" in s for s in p.signals):
        add(3, "already tracks or runs ads: ready for lead generation")
    if len(p.socials) >= 2:
        add(1, "active on social: reachable by DM")
    elif p.website and not p.socials:
        add(2, "has a website but no social links: content gap")
    if not p.website:
        add(1, "no website: weak online presence")
    if (p.rating or 0) >= 4.0:
        add(1, "rating 4.0 or higher: established")
    if 20 <= p.reviews <= 1500:
        add(1, "20 to 1,500 reviews: real customer base")
    if p.reviews > 1500:
        add(-1, "very large business: harder to reach")
    if "probably no agency" in p.handler:
        add(1, "no agency on record")
    elif p.handler.startswith("Website credit"):
        add(-1, "an agency may already serve them")
    return pts, why


def _stats(p: Prospect) -> str:
    bits = []
    bits.append(f"{p.rating}★ from {p.reviews} Google reviews" if p.rating else "no rating in this data source")
    bits.append("website yes" if p.website else "no website")
    bits.append(f"{len(p.socials)} social account{'s' if len(p.socials) != 1 else ''} linked" if p.socials else "no social links found")
    if p.signals:
        bits.append("; ".join(s.split(" (")[0] for s in p.signals))
    return " · ".join(bits) + ". Turnover is not public: ask in the first meeting."


def _channel(p: Prospect) -> str:
    if p.email:
        return "Email, then a call"
    if p.phone:
        return "Call (check DND rules), then WhatsApp"
    if "instagram" in p.socials:
        return "Instagram DM"
    return "Visit in person"


def build_prospect(f: Field, raw, city: str, today=None) -> Prospect:
    p = Prospect(f.key, f.label, raw.name, raw.phone, getattr(raw, "email", ""), raw.website, raw.address, city, raw.rating, raw.reviews,
                 raw.maps_url, socials=dict(getattr(raw, "socials", {}) or {}), who_to_ask=f.who, why=f.why, benefit=f.benefit, source=raw.source,
                 provider_id=raw.provider_id)
    p.service, p.price = SERVICES[f.service]
    p.approach = f.approach
    p.opening = f.opening.format(name=raw.name, city=city.split(",")[0])
    p.find_socials_url = "https://www.google.com/search?q=" + quote_plus(f"{raw.name} {city} instagram facebook")
    p.moments = describe(upcoming(set(f.tags), city, today, client_type="")[:3])
    return p


def apply_enrichment(p: Prospect, e: Optional[Enrichment]):
    f = FIELD_BY_KEY[p.field_key]
    if e and e.reachable:
        p.email = p.email or (e.emails[0] if e.emails else "")
        p.socials = {**e.socials, **p.socials}
        p.signals, p.handler = e.signals, e.marketing_handler
        if not p.phone and e.phones:
            p.phone = e.phones[0]
    if not p.handler:
        p.handler = "Not visible online: ask in the first call"
    if any("Pixel" in s or "Ads tag" in s for s in p.signals):
        p.service, p.price = SERVICES["leadgen"]
        p.opening = f"Hi, I noticed {p.name} already runs online tracking. I can help turn that spend into more enquiries. Who looks after it?"
    elif p.website and not p.socials and f.service == "leadgen":
        p.service, p.price = SERVICES["content"]
    p.score, p.reasons = _score(p, f)
    p.fit = "Hot" if p.score >= 8 else "Warm" if p.score >= 5 else "Cold"
    p.stats = _stats(p)
    p.channel = _channel(p)


def find_prospects(field_keys: Sequence[str], city: str, provider, per_field: int = 12, enrich_sites: bool = True,
                   http=None, progress: Optional[Callable[[float, str], None]] = None, today: Optional[date] = None):
    warnings, found, seen = [], [], set()
    fields = [FIELD_BY_KEY[k] for k in field_keys]
    steps = sum(len(f.queries) for f in fields) or 1
    n = 0
    for f in fields:
        bucket = []
        for q in f.queries:
            n += 1
            if progress:
                progress(0.6 * n / steps, f"{f.label}: {q}")
            try:
                places = provider.search(q, city, 20)
            except ProviderError as e:
                warnings.append(f"{f.label} / {q}: {e}")
                continue
            for r in places:
                key = (_norm(r.name), _digits(r.phone))
                if not r.operational or not (r.phone or r.website) or r.provider_id in seen or key in seen:
                    continue
                seen.update({r.provider_id, key})
                bucket.append(build_prospect(f, r, city, today))
        found.append(bucket[: per_field * 2])
    flat = [p for b in found for p in b]
    enriched = {}
    if enrich_sites:
        enriched = enrich_many([p.website for p in flat], http,
                               progress=lambda x, m: progress and progress(0.6 + 0.4 * x, f"Reading {m}"))
    for p in flat:
        apply_enrichment(p, enriched.get(p.website))
    out = []
    for b in found:
        b.sort(key=lambda p: -p.score)
        out.extend(b[:per_field])
    out.sort(key=lambda p: -p.score)
    return out, warnings
