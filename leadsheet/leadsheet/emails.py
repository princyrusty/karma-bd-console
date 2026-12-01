"""Optional: find an email address that a business has itself published on its own website.

Off by default. Only looks at the homepage and a contact page, only returns addresses printed there,
and prefers an address on the business's own domain. It never guesses or generates addresses.
"""
import re
from typing import Optional
from urllib.parse import urlparse

import requests

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
JUNK = ("example.", "sentry", "wixpress", "yourdomain", "domain.com", "email.com", "godaddy")
BAD_SUFFIX = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")


def extract_emails(html: str, site_domain: str = "") -> list:
    found = []
    for m in EMAIL_RE.findall(html or ""):
        e = m.strip(".").lower()
        if e.endswith(BAD_SUFFIX) or any(j in e for j in JUNK) or e in found:
            continue
        found.append(e)
    d = site_domain.lower().removeprefix("www.")
    found.sort(key=lambda e: 0 if d and e.endswith("@" + d) else 1)
    return found


def find_public_email(website: str, http=None, timeout: int = 8) -> Optional[str]:
    if not website.lower().startswith(("http://", "https://")):
        return None
    http = http or requests.Session()
    base = f"{urlparse(website).scheme}://{urlparse(website).netloc}"
    domain = urlparse(website).netloc
    for path in ("", "/contact", "/contact-us"):
        try:
            r = http.get(base + path, timeout=timeout, headers={"User-Agent": "leadsheet/0.1"})
        except requests.RequestException:
            continue
        if r.status_code == 200:
            emails = extract_emails(r.text, domain)
            if emails:
                return emails[0]
    return None
