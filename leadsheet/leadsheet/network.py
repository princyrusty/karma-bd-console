"""Feature 3: how one of our clients can be connected to another, with a ready intro message."""
from dataclasses import dataclass
from typing import List, Sequence

CATS = {
    "hotel": ("hotel", "resort", "homestay", "lodge", "stay"),
    "wedding": ("wedding", "banquet", "event", "venue", "decor"),
    "photo": ("photograph", "videograph", "studio", "film"),
    "travel": ("travel", "tour", "adventure", "rafting", "trek", "taxi", "cab"),
    "food": ("cafe", "restaurant", "bakery", "catering", "food", "sweet"),
    "hospital": ("hospital", "clinic", "diagnostic", "doctor", "dental", "ayurved"),
    "pharmacy": ("pharmacy", "medical store", "chemist"),
    "wellness": ("gym", "yoga", "spa", "fitness", "wellness", "salon"),
    "education": ("coaching", "college", "university", "school", "institute", "training", "tuition"),
    "property": ("builder", "real estate", "developer", "property", "housing"),
    "interior": ("interior", "architect", "furniture", "decor", "modular"),
    "finance": ("loan", "insurance", "bank", "finance", "ca ", "chartered", "tax"),
    "retail": ("boutique", "jewel", "cloth", "fashion", "garment", "store", "shop", "showroom", "gift"),
    "tech": ("software", "it ", "startup", "app", "tech", "digital"),
    "manufacturing": ("manufactur", "factory", "exporter", "industrial", "packaging"),
    "auto": ("car ", "auto", "two wheeler", "vehicle", "tyre"),
    "media": ("influencer", "creator", "media", "podcast", "printing", "advertis"),
}

# (a, b): (why it works, joint offer)
AFFINITY = {
    ("hotel", "wedding"): ("Couples need rooms for guests and venues need stays.", "Wedding package: venue plus room block, one price."),
    ("hotel", "travel"): ("Operators send guests who need beds; hotels need steady bookings.", "Stay-plus-trek packages sold by both."),
    ("hotel", "food"): ("Guests eat out; cafes need tourists.", "In-room meal vouchers and a dine-out guide."),
    ("hotel", "photo"): ("Guests pay for photo shoots at scenic stays.", "Couple or pre-wedding shoot add-on."),
    ("wedding", "photo"): ("Every wedding needs a photographer; photographers need steady venues.", "Preferred-vendor listing on both sides."),
    ("wedding", "food"): ("Venues need caterers and caterers need events.", "Menu tasting day for brides."),
    ("wedding", "retail"): ("Brides buy jewellery and clothes in the same months.", "Bridal fair or shared Instagram giveaway."),
    ("wedding", "interior"): ("Decor and venue styling overlap.", "Decor lookbook for the venue."),
    ("hospital", "pharmacy"): ("Prescriptions flow to nearby pharmacies.", "Discount card for the hospital's patients."),
    ("hospital", "wellness"): ("Doctors recommend exercise; gyms want health credibility.", "Joint health-camp and preventive package."),
    ("hospital", "finance"): ("Patients need insurance and loan help.", "Insurance desk and awareness talks."),
    ("hospital", "education"): ("Schools and colleges run student health camps.", "Annual free check-up camp."),
    ("education", "tech"): ("Colleges need skill partners; IT firms need trained hires.", "Placement drive and internship tie-up."),
    ("education", "retail"): ("Students and parents buy uniforms, books and gifts.", "Student discount card."),
    ("education", "property"): ("Students need hostels and PGs; builders need tenants.", "Student housing partnership."),
    ("property", "interior"): ("Buyers furnish new homes.", "Free design consultation for every flat sold."),
    ("property", "finance"): ("Buyers need home loans.", "Pre-approved loan desk at the site."),
    ("property", "retail"): ("New homes need furniture and appliances.", "Housewarming gift voucher."),
    ("retail", "media"): ("Local creators bring footfall to stores.", "Creator collaboration with an affiliate code."),
    ("food", "media"): ("Food creators fill cafes.", "Creator tasting event."),
    ("travel", "photo"): ("Trips are photographed; photographers need subjects.", "Photo add-on for every group."),
    ("travel", "wellness"): ("Wellness retreats and treks overlap.", "Yoga-and-trek retreat."),
    ("wellness", "food"): ("Fitness members want healthy food.", "Healthy menu for members."),
    ("wellness", "retail"): ("Athleisure and gear sell to members.", "Member discount."),
    ("tech", "manufacturing"): ("Factories need software and online presence.", "Free ERP or website audit."),
    ("manufacturing", "finance"): ("Factories need working-capital and insurance.", "Finance clinic for SIDCUL units."),
    ("auto", "finance"): ("Every vehicle sale needs a loan.", "On-the-spot finance desk."),
    ("auto", "travel"): ("Operators need vehicles and dealers need fleet buyers.", "Fleet offer for operators."),
    ("media", "tech"): ("Startups need reach; creators need sponsors.", "Sponsored podcast guest series."),
}


@dataclass
class Match:
    a: str
    b: str
    score: int
    why: str
    offer: str
    intro_a: str
    intro_b: str
    karma_gain: str


def categorize(text: str) -> str:
    t = " " + (text or "").lower() + " "
    best, hits = "", 0
    for cat, words in CATS.items():
        n = sum(1 for w in words if w in t)
        if n > hits:
            best, hits = cat, n
    return best


def suggest(clients: Sequence[dict], limit: int = 30) -> List[Match]:
    """clients: dicts with name, category (free text), city, offers, needs, contact."""
    cats = [(c, categorize(c.get("category", "") + " " + c.get("name", ""))) for c in clients]
    out = []
    for i, (a, ca) in enumerate(cats):
        for b, cb in cats[i + 1:]:
            pair = AFFINITY.get((ca, cb)) or AFFINITY.get((cb, ca))
            overlap = _overlap(a.get("needs", ""), b.get("offers", "")) + _overlap(b.get("needs", ""), a.get("offers", ""))
            if not pair and not overlap:
                continue
            same_city = _c(a) and _c(a) == _c(b)
            score = (3 if pair else 0) + 2 * overlap + (2 if same_city else 0) - (2 if _c(a) and _c(b) and not same_city else 0)
            if score <= 0:
                continue
            why, offer = pair or ("One of them needs what the other offers.", "A simple referral swap with a tracked code.")
            if overlap:
                why += " Their stated needs and offers match."
            out.append(Match(a["name"], b["name"], score, why, offer,
                             _intro(a, b, why, offer), _intro(b, a, why, offer),
                             "Referral goodwill with both, a joint campaign to sell, and a case study for the next pitch."))
    out.sort(key=lambda m: -m.score)
    return out[:limit]


def _c(x):
    return (x.get("city") or "").split(",")[0].strip().lower()


def _overlap(needs: str, offers: str) -> int:
    a = {w for w in needs.lower().replace(",", " ").split() if len(w) > 3}
    b = {w for w in offers.lower().replace(",", " ").split() if len(w) > 3}
    return min(len(a & b), 2)


def _intro(me: dict, other: dict, why: str, offer: str) -> str:
    who = me.get("contact") or "there"
    return (f"Hi {who}, this is Princy from KARMA Creation. I think {other['name']} could be a good partner for {me['name']}. "
            f"{why} One idea: {offer} If you are open to it, I will introduce you both. There is no cost to you.")
