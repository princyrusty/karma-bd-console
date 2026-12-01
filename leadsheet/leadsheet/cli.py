import argparse
import os
import sys

from .core import generate
from .emails import find_public_email
from .export import to_xlsx
from .providers import GooglePlaces, OpenStreetMap, ProviderError
from .segments import PLAYBOOKS, detect_client_type


def main(argv=None):
    ap = argparse.ArgumentParser(prog="leadsheet", description="Make an Excel lead sheet for a client.")
    ap.add_argument("--client", required=True, help="Client business name")
    ap.add_argument("--city", required=True, help="City or area, e.g. 'Dehradun, Uttarakhand'")
    ap.add_argument("--type", choices=sorted(PLAYBOOKS), help="Client type (guessed from the name if omitted)")
    ap.add_argument("--target", type=int, default=100)
    ap.add_argument("--provider", choices=("google", "osm"), default="google")
    ap.add_argument("--google-key", default=os.environ.get("GOOGLE_PLACES_API_KEY", ""))
    ap.add_argument("--extra", default="", help="Comma-separated extra search terms")
    ap.add_argument("--find-emails", action="store_true", help="Look for emails businesses published on their own sites")
    ap.add_argument("--out", default="leads.xlsx")
    a = ap.parse_args(argv)
    ctype = a.type or detect_client_type(a.client)
    try:
        provider = GooglePlaces(a.google_key) if a.provider == "google" else OpenStreetMap()
    except ProviderError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    res = generate(a.client, a.city, ctype, provider, a.target, a.extra.split(","),
                   email_finder=find_public_email if a.find_emails else None,
                   progress=lambda f, m: print(f"{f:4.0%} {m}", file=sys.stderr))
    with open(a.out, "wb") as fh:
        fh.write(to_xlsx(res, a.client, ctype, a.city))
    print(f"Wrote {len(res.leads)} leads to {a.out}")
    for w in res.warnings:
        print("warning:", w, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
