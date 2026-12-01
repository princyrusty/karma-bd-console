"""Data sources. Each provider returns plain RawPlace records for one search."""
import time
from dataclasses import dataclass, field
from typing import List, Optional

import requests


class ProviderError(RuntimeError):
    pass


@dataclass
class RawPlace:
    provider_id: str
    name: str
    address: str = ""
    phone: str = ""
    website: str = ""
    rating: Optional[float] = None
    reviews: int = 0
    maps_url: str = ""
    operational: bool = True
    source: str = ""
    email: str = ""
    socials: dict = field(default_factory=dict)


class GooglePlaces:
    """Google Places API (New) Text Search. Needs your own API key."""
    name = "Google Places"
    URL = "https://places.googleapis.com/v1/places:searchText"
    FIELDS = ("places.id,places.displayName,places.formattedAddress,places.nationalPhoneNumber,"
              "places.websiteUri,places.rating,places.userRatingCount,places.googleMapsUri,"
              "places.businessStatus,nextPageToken")

    def __init__(self, api_key: str, region: str = "IN", http=None, guard=None):
        """guard: optional callable run before every billable request; it raises ProviderError at your free-tier cap."""
        if not api_key:
            raise ProviderError("A Google Places API key is required.")
        self.api_key, self.region, self.guard = api_key, region, guard
        self.http = http or requests.Session()

    def search(self, query: str, city: str, max_results: int = 40) -> List[RawPlace]:
        out, token = [], None
        while len(out) < max_results:
            body = {"textQuery": f"{query} in {city}", "pageSize": min(20, max_results - len(out)),
                    "regionCode": self.region}
            if token:
                body["pageToken"] = token
            if self.guard:
                self.guard()
            r = self.http.post(self.URL, json=body, timeout=20, headers={
                "X-Goog-Api-Key": self.api_key, "X-Goog-FieldMask": self.FIELDS,
                "Content-Type": "application/json"})
            if r.status_code != 200:
                raise ProviderError(f"Google Places returned {r.status_code}: {r.text[:200]}")
            data = r.json()
            for p in data.get("places", []):
                out.append(RawPlace(
                    provider_id="g:" + p.get("id", ""),
                    name=(p.get("displayName") or {}).get("text", ""),
                    address=p.get("formattedAddress", ""),
                    phone=p.get("nationalPhoneNumber", ""),
                    website=p.get("websiteUri", ""),
                    rating=p.get("rating"),
                    reviews=p.get("userRatingCount", 0) or 0,
                    maps_url=p.get("googleMapsUri", ""),
                    operational=p.get("businessStatus", "OPERATIONAL") == "OPERATIONAL",
                    source="Google Places"))
            token = data.get("nextPageToken")
            if not token:
                break
        return out


class OpenStreetMap:
    """OpenStreetMap via Nominatim. Free, no key, but phone/website coverage is thin in many regions.

    Follows the Nominatim usage policy: identify yourself, max 1 request per second, no bulk scraping.
    Data (c) OpenStreetMap contributors, ODbL.
    """
    name = "OpenStreetMap"
    URL = "https://nominatim.openstreetmap.org/search"

    def __init__(self, user_agent: str = "leadsheet/0.1 (open-source lead sheet tool)", http=None, delay: float = 1.1):
        self.user_agent, self.delay = user_agent, delay
        self.http = http or requests.Session()
        self._last = 0.0

    def search(self, query: str, city: str, max_results: int = 40) -> List[RawPlace]:
        wait = self.delay - (time.time() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.time()
        r = self.http.get(self.URL, timeout=20, headers={"User-Agent": self.user_agent},
                          params={"q": f"{query} in {city}", "format": "jsonv2", "extratags": 1,
                                  "limit": min(40, max_results)})
        if r.status_code != 200:
            raise ProviderError(f"Nominatim returned {r.status_code}")
        out = []
        for it in r.json():
            tags = it.get("extratags") or {}
            name = it.get("name") or (it.get("display_name", "").split(",")[0])
            if not name:
                continue
            out.append(RawPlace(
                provider_id=f"osm:{it.get('osm_type')}:{it.get('osm_id')}", name=name,
                address=it.get("display_name", ""),
                phone=tags.get("phone") or tags.get("contact:phone") or "",
                website=tags.get("website") or tags.get("contact:website") or "",
                maps_url=f"https://www.openstreetmap.org/{it.get('osm_type')}/{it.get('osm_id')}",
                source="OpenStreetMap"))
        return out


# ---------------------------------------------------------------- free source with contacts and socials
import re

TAGMAP = {
    "cafe": ['["amenity"="cafe"]'], "restaurant": ['["amenity"~"restaurant|fast_food"]'], "bakery": ['["shop"="bakery"]'],
    "hotel": ['["tourism"~"hotel|guest_house|hostel|motel"]'], "resort": ['["tourism"="resort"]', '["tourism"="hotel"]["name"~"resort",i]'],
    "homestay": ['["tourism"="guest_house"]'], "hospital": ['["amenity"="hospital"]'],
    "clinic": ['["amenity"~"clinic|doctors"]'], "diagnostic": ['["healthcare"="laboratory"]', '["amenity"="clinic"]["name"~"diagnostic|lab|pathology",i]'],
    "pharmacy": ['["amenity"="pharmacy"]'], "school": ['["amenity"="school"]'], "college": ['["amenity"~"college|university"]'],
    "university": ['["amenity"="university"]'], "coaching": ['["amenity"="prep_school"]', '["name"~"coaching|tutorial|classes|academy",i]'],
    "tuition": ['["amenity"="prep_school"]', '["name"~"tuition|tutorial|classes",i]'], "training": ['["amenity"~"training|language_school"]', '["name"~"training institute|skill",i]'],
    "gym": ['["leisure"="fitness_centre"]'], "yoga": ['["sport"="yoga"]', '["name"~"yoga",i]'], "spa": ['["leisure"="spa"]', '["shop"="massage"]'],
    "salon": ['["shop"~"hairdresser|beauty"]'], "bank": ['["amenity"="bank"]'], "jewellery": ['["shop"="jewelry"]'], "boutique": ['["shop"="boutique"]'],
    "clothing": ['["shop"="clothes"]'], "furniture": ['["shop"="furniture"]'], "showroom": ['["shop"~"car|motorcycle"]'],
    "car": ['["shop"="car"]'], "wheeler": ['["shop"="motorcycle"]'], "travel": ['["shop"="travel_agency"]', '["office"="travel_agent"]'],
    "tour": ['["office"="travel_agent"]', '["shop"="travel_agency"]'], "rafting": ['["name"~"rafting|adventure",i]'],
    "banquet": ['["amenity"~"events_venue|banquet_hall"]'], "wedding": ['["shop"="wedding"]', '["name"~"wedding",i]'],
    "photograph": ['["craft"="photographer"]', '["shop"="photo"]'], "estate": ['["office"="estate_agent"]'], "property": ['["office"="estate_agent"]'],
    "developer": ['["office"="company"]["name"~"builder|developer|infra|constructions",i]'], "builder": ['["office"="company"]["name"~"builder|developer|infra|constructions",i]'],
    "it company": ['["office"="it"]'], "software": ['["office"="it"]'], "startup": ['["office"~"it|coworking"]'],
    "manufactur": ['["industrial"]', '["man_made"="works"]'], "exporter": ['["office"="company"]["name"~"export",i]'], "industrial": ['["industrial"]', '["man_made"="works"]'],
    "political": ['["office"="political_party"]'], "mla": ['["office"="government"]["name"~"mla|vidhayak",i]'],
}
SOCIAL_KEYS = {"instagram": ("contact:instagram", "instagram"), "facebook": ("contact:facebook", "facebook"),
               "youtube": ("contact:youtube", "youtube"), "x": ("contact:twitter", "twitter"),
               "linkedin": ("contact:linkedin", "linkedin")}
SOCIAL_BASE = {"instagram": "https://instagram.com/", "facebook": "https://facebook.com/", "youtube": "https://youtube.com/",
               "x": "https://x.com/", "linkedin": "https://linkedin.com/"}


def selectors_for(query: str) -> List[str]:
    q = (query or "").lower()
    for key in sorted(TAGMAP, key=len, reverse=True):
        if key in q:
            return TAGMAP[key]
    word = re.sub(r"[^a-z0-9 ]", "", q).strip()
    return [f'["name"~"{word}",i]'] if word else []


def _first(tags: dict, *keys) -> str:
    for k in keys:
        v = tags.get(k)
        if v:
            return str(v).split(";")[0].strip()
    return ""


class OverpassOSM:
    """OpenStreetMap through the Overpass API. Free, no key. Many businesses tag phone, website, email and
    even Instagram/Facebook. Coverage in Indian towns is patchy: it finds fewer businesses than Google.

    Please be kind to the public servers: this makes one query per search and pauses between them.
    Data (c) OpenStreetMap contributors, ODbL.
    """
    name = "OpenStreetMap (free)"
    ENDPOINTS = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")
    NOMINATIM = "https://nominatim.openstreetmap.org/search"

    def __init__(self, http=None, contact: str = "", sleep=time.sleep):
        self.http, self.sleep = http or requests.Session(), sleep
        self.ua = f"KarmaBD/1.0 (business prospecting tool; {contact or 'no contact set'})"
        self._bbox_cache, self._cache = {}, {}

    def _bbox(self, city: str):
        if city in self._bbox_cache:
            return self._bbox_cache[city]
        self.sleep(1.1)
        r = self.http.get(self.NOMINATIM, timeout=20, headers={"User-Agent": self.ua},
                          params={"q": city, "format": "jsonv2", "limit": 1, "countrycodes": "in"})
        if r.status_code != 200 or not r.json():
            raise ProviderError(f"Could not find '{city}' on OpenStreetMap.")
        s, n, w, e = (float(x) for x in r.json()[0]["boundingbox"])
        self._bbox_cache[city] = (s, w, n, e)
        return self._bbox_cache[city]

    def _run(self, ql: str) -> dict:
        last = "no answer"
        for ep in self.ENDPOINTS:
            try:
                r = self.http.post(ep, data={"data": ql}, timeout=60, headers={"User-Agent": self.ua})
            except requests.RequestException as e:
                last = str(e)
                continue
            if r.status_code == 200:
                return r.json()
            last = f"{ep} returned {r.status_code}"
        raise ProviderError(f"OpenStreetMap servers are busy ({last}). Try again in a minute.")

    def search(self, query: str, city: str, max_results: int = 40) -> List[RawPlace]:
        sels = selectors_for(query)
        if not sels:
            return []
        ck = (tuple(sels), city)
        if ck not in self._cache:          # several queries often map to the same tags: ask the server once
            s, w, n, e = self._bbox(city)
            self.sleep(1.0)
            body = "".join(f"nwr{sel}({s},{w},{n},{e});" for sel in sels)
            self._cache[ck] = self._run(f"[out:json][timeout:50];({body});out center tags {max(40, max_results * 4)};")
        data = self._cache[ck]
        out = []
        for el in data.get("elements", []):
            t = el.get("tags") or {}
            name = t.get("name")
            if not name:
                continue
            phone = _first(t, "phone", "contact:phone", "mobile", "contact:mobile")
            site = _first(t, "website", "contact:website", "url")
            if site and not site.lower().startswith("http"):
                site = "http://" + site
            email = _first(t, "email", "contact:email")
            socials = {}
            for plat, keys in SOCIAL_KEYS.items():
                v = _first(t, *keys)
                if v:
                    socials[plat] = v if v.lower().startswith("http") else SOCIAL_BASE[plat] + v.lstrip("@/")
            addr = t.get("addr:full") or ", ".join(x for x in (t.get("addr:housenumber"), t.get("addr:street"),
                                                               t.get("addr:suburb"), t.get("addr:city")) if x)
            out.append(RawPlace(provider_id=f"o:{el.get('type')}{el.get('id')}", name=name, address=addr,
                                phone=phone, website=site, maps_url=f"https://www.openstreetmap.org/{el.get('type')}/{el.get('id')}",
                                source="OpenStreetMap", email=email, socials=socials))
        return out[:max_results]
