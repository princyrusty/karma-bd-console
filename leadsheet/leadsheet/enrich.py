"""Read a business's OWN public website: published emails, social links, tracking tags and footer credits.

Only the homepage and a few standard pages are read. Nothing is guessed. If a fact is not on the site,
the field stays empty and the app says so.
"""
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from urllib.parse import urlparse

import requests

from .emails import extract_emails

PAGES = ("", "/contact", "/contact-us", "/about")
UA = "Mozilla/5.0 (compatible; KarmaBD/1.0; business-contact-lookup)"
PHONE_RE = re.compile(r"(?<!\d)(?:\+?91[\s\-]?)?[6-9]\d{4}[\s\-]?\d{5}(?!\d)")
SKIP = {"p", "reel", "reels", "explore", "accounts", "share", "sharer", "sharer.php", "tr", "plugins", "dialog",
        "intent", "home", "login", "watch", "policies", "privacy"}
SOCIAL_RES = {
    "instagram": re.compile(r"https?://(?:www\.)?instagram\.com/([A-Za-z0-9_.]{2,30})/?(?=[\"'\s<?])", re.I),
    "facebook": re.compile(r"https?://(?:www\.|m\.)?facebook\.com/([A-Za-z0-9_.\-]{2,80})/?(?=[\"'\s<?])", re.I),
    "linkedin": re.compile(r"https?://(?:[a-z]{2,3}\.)?linkedin\.com/((?:company|in|school)/[A-Za-z0-9_\-%]{2,80})/?", re.I),
    "youtube": re.compile(r"https?://(?:www\.)?youtube\.com/((?:@|channel/|c/|user/)[A-Za-z0-9_.\-]{2,80})", re.I),
    "x": re.compile(r"https?://(?:www\.)?(?:twitter|x)\.com/([A-Za-z0-9_]{1,15})/?(?=[\"'\s<?])", re.I),
    "whatsapp": re.compile(r"https?://(?:wa\.me|api\.whatsapp\.com/send\?phone=)/?(\d{10,13})", re.I),
}
BASE = {"instagram": "https://instagram.com/", "facebook": "https://facebook.com/", "linkedin": "https://linkedin.com/",
        "youtube": "https://youtube.com/", "x": "https://x.com/", "whatsapp": "https://wa.me/"}
DIY = ("wix", "wordpress", "shopify", "squarespace", "godaddy", "weebly", "elementor", "blogger", "google", "zoho",
       "hostinger", "bigcommerce", "webflow")
CREDIT_RE = re.compile(
    r"(?i:designed|developed|built|powered|managed|maintained|created|marketing|promoted)\s+(?i:and\s+\w+\s+)?(?i:by)\s*:?\s*"
    r"([A-Z0-9][\w&.\-']*(?:\s+[A-Z0-9][\w&.\-']*){0,3})")
STOP_WORDS = {"All", "Privacy", "Terms", "Copyright", "Rights", "Home", "About", "Contact", "Designed", "Developed"}


@dataclass
class Enrichment:
    emails: List[str] = field(default_factory=list)
    phones: List[str] = field(default_factory=list)
    socials: Dict[str, str] = field(default_factory=dict)
    signals: List[str] = field(default_factory=list)
    marketing_handler: str = ""
    reachable: bool = False


def _text(html: str) -> str:
    html = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    return re.sub(r"\s+", " ", re.sub(r"(?s)<[^>]+>", " ", html))


def find_socials(html: str) -> Dict[str, str]:
    out = {}
    for plat, rx in SOCIAL_RES.items():
        for m in rx.finditer(html + " "):
            handle = m.group(1).strip("/")
            if handle.split("/")[0].lower() in SKIP or handle.lower() in ("sharer", "share"):
                continue
            out[plat] = BASE[plat] + handle
            break
    return out


def find_signals(html: str, url: str = "") -> List[str]:
    h = html.lower()
    s = []
    if "fbq(" in h or "connect.facebook.net" in h and "fbevents" in h:
        s.append("Meta Pixel installed (likely runs or plans Facebook/Instagram ads)")
    if "googletagmanager.com/gtag" in h or "gtag(" in h or "google-analytics.com" in h:
        s.append("Google Analytics installed (tracks visitors)")
    if re.search(r"aw-\d{6,}", h):
        s.append("Google Ads tag present (likely runs Google ads)")
    if "wa.me/" in h or "whatsapp" in h and "chat" in h:
        s.append("WhatsApp chat on site")
    if 'name="viewport"' not in h and h:
        s.append("Site is not mobile-friendly")
    if url.startswith("http://"):
        s.append("Site has no HTTPS")
    return s


def find_handler(html: str) -> str:
    """The footer credit usually names the web agency. It may also run their marketing, so it is a lead, not a fact."""
    for m in CREDIT_RE.finditer(_text(html)):
        name = " ".join(w for w in m.group(1).split() if w not in STOP_WORDS).strip(" .-")
        if len(name) < 3:
            continue
        if any(d in name.lower() for d in DIY):
            return f"Built on {name}, a do-it-yourself platform: probably no agency"
        return f"Website credit: {name} (may also handle their marketing: confirm)"
    return ""


def enrich(website: str, http=None, timeout: int = 8) -> Enrichment:
    e = Enrichment()
    if not website.lower().startswith(("http://", "https://")):
        return e
    http = http or requests.Session()
    p = urlparse(website)
    base, domain = f"{p.scheme}://{p.netloc}", p.netloc
    pages = []
    for path in PAGES:
        try:
            r = http.get(base + path, timeout=timeout, headers={"User-Agent": UA})
        except requests.RequestException:
            continue
        if r.status_code == 200 and r.text:
            pages.append((path, r.text))
    if not pages:
        return e
    e.reachable = True
    home = pages[0][1] if pages[0][0] == "" else ""
    for _, html in pages:
        for m in extract_emails(html, domain):
            if m not in e.emails:
                e.emails.append(m)
        for ph in PHONE_RE.findall(_text(html)):
            ph = re.sub(r"\D", "", ph)[-10:]
            if ph not in e.phones:
                e.phones.append(ph)
        for k, v in find_socials(html).items():
            e.socials.setdefault(k, v)
        if not e.marketing_handler:
            e.marketing_handler = find_handler(html)
    e.signals = find_signals(home or pages[0][1], website)
    e.emails = e.emails[:3]
    e.phones = e.phones[:3]
    return e


def enrich_many(websites: List[str], http=None, workers: int = 8, progress=None) -> Dict[str, Enrichment]:
    out: Dict[str, Enrichment] = {}
    uniq = [w for w in dict.fromkeys(websites) if w]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for i, (w, e) in enumerate(zip(uniq, ex.map(lambda w: enrich(w, http), uniq))):
            out[w] = e
            if progress:
                progress((i + 1) / max(len(uniq), 1), w)
    return out
