"""Data sources. Each provider returns plain RawPlace records for one search."""
import time
from dataclasses import dataclass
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


class GooglePlaces:
    """Google Places API (New) Text Search. Needs your own API key."""
    name = "Google Places"
    URL = "https://places.googleapis.com/v1/places:searchText"
    FIELDS = ("places.id,places.displayName,places.formattedAddress,places.nationalPhoneNumber,"
              "places.websiteUri,places.rating,places.userRatingCount,places.googleMapsUri,"
              "places.businessStatus,nextPageToken")

    def __init__(self, api_key: str, region: str = "IN", http=None):
        if not api_key:
            raise ProviderError("A Google Places API key is required.")
        self.api_key, self.region = api_key, region
        self.http = http or requests.Session()

    def search(self, query: str, city: str, max_results: int = 40) -> List[RawPlace]:
        out, token = [], None
        while len(out) < max_results:
            body = {"textQuery": f"{query} in {city}", "pageSize": min(20, max_results - len(out)),
                    "regionCode": self.region}
            if token:
                body["pageToken"] = token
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
