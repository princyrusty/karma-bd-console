"""Feature 4: growth ideas for KARMA, ranked for today's date and for the kind of clients you already have.

Ideas marked 'Your plan' come from the growth-plan deck. 'New' ones are suggestions to validate: nothing here is a
revenue promise, and no figure is invented.
"""
from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional, Sequence


@dataclass
class Idea:
    key: str
    title: str
    summary: str
    origin: str                 # "Your plan" or "New"
    impact: int                 # 1 to 5
    effort: int                 # 1 (easy) to 5
    first_steps: Sequence[str]
    window: Optional[tuple] = None   # ((m, d), (m, d)) when it is most timely
    boosts: Sequence[str] = ()       # client categories that make it more relevant
    note: str = ""
    score: float = 0
    timely: bool = False


IDEAS = (
    Idea("cm", "CM podcast episode before the election window", "One long, properly shot conversation on our own channel; becomes the sample for every political pitch.", "Your plan", 5, 3,
         ["Get a yes from management", "Approach through the CM's media advisor", "Offer a 60-90 minute sitting and approval of the final edit"], ((11, 1), (1, 15)), (), "Political ads need official approval first. Election dates are not yet announced."),
    Idea("founders", "KARMA Founders Studio", "The founder-podcast model run from Dehradun: one shooting day a week, paying guests, content cut from each episode.", "Your plan", 4, 3,
         ["Fix one shooting day a week", "Invite 10 local founders", "Price each episode as a target Rs 40,000 and confirm cost per shoot day"], None, ("startup", "retail", "wellness")),
    Idea("monthly", "Monthly content plan service", "Sell the n8n content system as a monthly service, checked by a person before delivery.", "Your plan", 4, 2,
         ["Sell first to podcast guests", "Package: calendar, reel ideas, scripts, captions", "Show two sample months"], None, ("cafe", "retail", "wellness")),
    Idea("leadgen", "Lead-generation packages", "Meta and Google ads, landing pages, call tracking and a live report the client can open any day.", "Your plan", 5, 4,
         ["Run it for KARMA first and keep the numbers", "Build a one-page live report", "Offer a 30-day test to builders and institutes"], None, ("realestate", "coaching", "hotel")),
    Idea("institutions", "Colleges and hospitals on yearly contracts", "Get in through live streaming of one big event, then convert to a yearly media contract.", "Your plan", 5, 4,
         ["List 20 colleges and 10 hospitals", "Offer to stream one event", "Approach on their calendar: admissions Dec-Jan, convocations Jan-Feb, conferences Feb-Mar"], ((12, 1), (3, 31)), ("college", "hospital")),
    Idea("kumbh", "Kumbh 2027 live-streaming and content packages", "Haridwar Kumbh runs 14 Jan to 20 Apr 2027; ashrams, hotels and sponsors want coverage and bookings.", "New", 4, 3,
         ["Shortlist Haridwar and Rishikesh hotels, ashrams and travel firms", "Offer event coverage and a season ad campaign", "Pitch at least four weeks before each bathing day"], ((11, 15), (3, 31)), ("hotel", "travel", "wedding"), "Dates from published reports; confirm with the mela administration."),
    Idea("yoga", "Rishikesh Yoga Festival retreat content", "International Yoga Festival, 9-15 Mar 2027: studios, retreats and cafes in Rishikesh want visibility.", "New", 3, 2,
         ["Pitch retreats and studios in January", "Offer a festival-week reel pack"], ((1, 1), (3, 15)), ("wellness", "hotel", "cafe")),
    Idea("wedding", "Wedding-season streaming and reel packages", "Venues, planners and photographers sell out by February; multi-camera streaming is a differentiator.", "New", 4, 2,
         ["Contact 30 venues and planners this month", "Offer to stream one wedding at a trial rate"], ((10, 15), (2, 28)), ("wedding", "hotel", "retail")),
    Idea("caseStudy", "Results page and case studies", "A public page with numbers from the first clients is the proof every cold pitch needs.", "New", 4, 1,
         ["Collect before-and-after numbers from each client", "Publish one page per client with their consent"], None, ()),
    Idea("referral", "Client referral programme", "Every happy client introduces two businesses; the first month is free or discounted for both.", "New", 4, 1,
         ["Ask each client for two introductions", "Offer a month's discount on both sides", "Track with the Connect tab"], None, ()),
    Idea("crosssell", "Connect clients to each other", "Introduce complementary clients (venue and photographer, hospital and pharmacy) and sell the joint campaign.", "New", 4, 1,
         ["Add all clients in the Connect tab", "Send the suggested intro messages", "Package a joint offer"], None, ("hotel", "wedding", "hospital")),
    Idea("whatsapp", "WhatsApp channel: Uttarakhand business deals", "A local channel that features client offers; sell sponsored slots.", "New", 3, 2,
         ["Create the channel", "Feature three clients free", "Charge for later slots"], None, ("cafe", "retail", "hotel"), "Use the official WhatsApp Business tools; no unsolicited bulk messages."),
    Idea("newbiz", "Newly registered businesses kit", "New firms need a brand, a page and first customers; approach them in their first 90 days.", "New", 3, 3,
         ["Collect new-business announcements from news and local registries", "Offer a launch content pack"], None, ("startup",), "Use only public information about businesses."),
    Idea("ca", "Referral partners: CAs, lawyers and bankers", "Professionals meet new firms first and can introduce us.", "New", 3, 2,
         ["List 15 CAs, advocates and bank managers", "Offer 10% referral on closed deals"], None, ("startup", "manufacturer")),
    Idea("qbr", "Quarterly review for every client", "A 20-minute results review that leads to renewal and upsell.", "New", 4, 1,
         ["Use the weekly report skeleton", "Book the review on day 80 of each contract"], None, ()),
    Idea("reseller", "Sell the content system to other agencies", "White-label the n8n content workflow to small agencies in other cities.", "New", 3, 4,
         ["Document the system", "Offer a 3-month pilot to two agencies"], None, ("tech",)),
    Idea("dipr", "Government and institutional empanelment", "Check whether state agencies empanel media and content vendors, and what they require.", "New", 3, 4,
         ["Ask the state information department for current requirements", "Prepare company documents"], None, (), "Rules change: verify on the official site."),
    Idea("callers", "Two cold callers with a daily call list", "Your lead system finds names; calls close them. Compare calls to meetings weekly.", "Your plan", 4, 3,
         ["Hire two callers on commission", "Give them the daily list from this app", "Set DND checks and call scripts"], None, ()),
    Idea("influencers", "Small influencers on retainer", "Three to five local creators, exclusive to KARMA, used in client campaigns.", "Your plan", 3, 3,
         ["Shortlist creators by niche", "Sign a short exclusivity retainer"], None, ("cafe", "retail", "hotel")),
    Idea("events", "Own a monthly business meetup", "A monthly Dehradun founders' meetup, streamed and recorded, feeds the podcast and the pipeline.", "New", 3, 3,
         ["Fix a venue partner", "Stream and clip each meetup", "Invite five prospects each time"], None, ("startup",)),
)


def _in_window(w, today: date) -> bool:
    (m1, d1), (m2, d2) = w
    a, b = (m1, d1), (m2, d2)
    cur = (today.month, today.day)
    return (a <= cur <= b) if a <= b else (cur >= a or cur <= b)


def rank(today: Optional[date] = None, client_categories: Sequence[str] = (), limit: int = 20) -> List[Idea]:
    today = today or date.today()
    cats = set(client_categories)
    out = []
    for i in IDEAS:
        s = i.impact * 2 - i.effort + (1 if i.origin == "Your plan" else 0)
        i = Idea(**{**i.__dict__})
        if i.window and _in_window(i.window, today):
            s += 4
            i.timely = True
        if cats & set(i.boosts):
            s += 2
        i.score = s
        out.append(i)
    out.sort(key=lambda x: -x.score)
    return out[:limit]
