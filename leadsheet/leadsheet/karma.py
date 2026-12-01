"""KARMA Creation's services and the fields we prospect in. Edit this file to match what you actually sell.

Prices are the TARGETS from the growth-plan deck, not quotes. Confirm them before using in a proposal.
"""
from dataclasses import dataclass

SERVICES = {
    "podcast": ("Founders Studio podcast episode", "Rs 40,000 per episode (target)"),
    "content": ("Monthly content plan (AI-assisted, human-checked)", "Rs 25,000 a month (target)"),
    "leadgen": ("Lead generation: Meta + Google ads, landing page, live report", "Rs 40,000 a month (target)"),
    "streaming": ("Multi-camera live streaming and event coverage", "Quoted per event"),
    "institution": ("Yearly media contract for colleges and hospitals", "Rs 1,00,000 a month (target)"),
    "political": ("Political-season shoots and content (within election rules)", "Quoted per project"),
}


@dataclass(frozen=True)
class Field:
    key: str
    label: str
    queries: tuple
    tags: tuple            # event tags, see events.py
    who: str               # decision-maker to ask for
    why: str               # why they need PR / content / ads
    benefit: str           # how KARMA helps them
    service: str           # key in SERVICES
    approach: str
    opening: str           # {name} {city} are filled in


FIELDS = (
    Field("cafe", "Cafes, restaurants & food brands", ("cafe", "restaurant", "bakery"), ("food", "travel"),
          "Owner or manager",
          "Footfall depends on being seen; most post irregularly and run no ads.",
          "Reels that fill tables, a monthly plan so they never run out of ideas, and a Founders Studio episode for the owner.",
          "content", "Walk in or call after 4 pm. Offer one free reel idea for their best dish, then the monthly plan.",
          "Hi, this is Princy from KARMA Creation. I had a reel idea for {name}'s signature dish. Can I share it?"),
    Field("hotel", "Hotels, resorts & homestays", ("hotel", "resort", "homestay"), ("travel", "wedding"),
          "Owner or general manager",
          "Bookings swing by season and depend on OTA commissions; direct enquiries are cheaper.",
          "Ads and landing pages for direct bookings, season-ready video, live streaming for weddings and conferences they host.",
          "leadgen", "Call the GM before the season. Lead with direct-booking enquiries, not video.",
          "Hello, I help hotels in {city} get direct enquiries so they depend less on booking portals. Who looks after your marketing?"),
    Field("wedding", "Wedding planners, venues & photographers", ("wedding planner", "banquet hall", "wedding photographer"), ("wedding", "travel"),
          "Owner",
          "Their season is short and the winter wedding window decides the year; they need proof and reach.",
          "Multi-camera live streaming for their weddings, reel packages and ad-led enquiries, plus cross-referrals with our other clients.",
          "streaming", "Contact before the wedding season, in October to November. Offer to stream one event at a trial rate.",
          "Hi, KARMA Creation does multi-camera live streaming. Would a streamed wedding help your clients abroad?"),
    Field("coaching", "Coaching & training institutes", ("coaching institute", "tuition centre", "skill training institute"), ("education",),
          "Director or admissions head",
          "Admissions drive the year and parents decide on trust and results.",
          "Results videos, admission-season ad campaigns, and a founder episode that builds trust.",
          "leadgen", "Call before admission season (Dec to Jan). Offer an admissions-enquiry campaign.",
          "Hello, I work with institutes on admission enquiries. Could I show you what a campaign looks like for {name}?"),
    Field("college", "Colleges, universities & schools", ("college", "university", "school"), ("education",),
          "Registrar, marketing head or director",
          "They hold fixed yearly events and an admissions budget, and need recordings for records.",
          "Live-streamed convocations and seminars, admission campaigns, placement videos, with a yearly contract.",
          "institution", "Approach through the camera: offer to stream one event. Convocations run Jan to Feb.",
          "Hello, KARMA Creation streams events for institutions in Uttarakhand. Do you have a convocation or seminar coming up?"),
    Field("hospital", "Hospitals, clinics & diagnostics", ("hospital", "clinic", "diagnostic centre"), ("health", "wellness"),
          "Administrator, marketing head or the doctor-owner",
          "Patients choose on trust; doctors' names and awareness content drive OPD.",
          "Doctor-branding videos, awareness content, conference streaming and OPD campaigns.",
          "institution", "Approach the administrator. Medical conference season is Feb to Mar.",
          "Hello, we help hospitals with doctor branding and patient-awareness videos. Who handles your communication?"),
    Field("realestate", "Real estate & builders", ("real estate developer", "property dealer", "builder"), ("property", "corporate"),
          "Sales head or director",
          "Every project needs a steady flow of site-visit enquiries.",
          "Ad-led enquiries with call tracking, walkthrough videos and weekly lead reports.",
          "leadgen", "Pitch results: enquiries per month. Offer a 30-day test on one project.",
          "Hi, I can show how builders in {city} get tracked site-visit enquiries. Which project is launching next?"),
    Field("retail", "Retail, fashion & jewellery", ("boutique", "jewellery store", "clothing store", "furniture store"), ("retail", "wedding"),
          "Owner",
          "Festive and wedding seasons decide sales; footfall comes from visibility.",
          "Festive campaigns, reels, and ads for the weeks that matter.",
          "content", "Visit before Diwali or wedding season. Offer a festive reel at a trial rate.",
          "Hello, I help stores like {name} plan festive campaigns. Do you have a reel plan for the next season?"),
    Field("wellness", "Gyms, yoga & wellness", ("gym", "yoga studio", "spa"), ("wellness", "health", "travel"),
          "Owner",
          "Memberships depend on social proof and local visibility.",
          "Transformation reels, a monthly plan, and lead ads for new batches.",
          "content", "Offer a free transformation-story reel. Yoga Day and the Rishikesh festival season are good hooks.",
          "Hi, I help studios in {city} fill new batches. Can I share a reel idea for {name}?"),
    Field("startup", "Startups, IT firms & agencies", ("IT company", "software company", "startup"), ("corporate",),
          "Founder",
          "Founders need credibility and inbound leads but have no time for content.",
          "A Founders Studio episode that becomes months of content, plus LinkedIn clips.",
          "podcast", "Message the founder on LinkedIn; offer to feature them as a guest.",
          "Hi, we run KARMA Founders Studio from Dehradun. Would you like to be a guest on the next episode?"),
    Field("manufacturer", "Manufacturers, exporters & SIDCUL units", ("manufacturing company", "exporter", "industrial unit"), ("corporate",),
          "Director or marketing head",
          "B2B buyers check a company online before replying; most factories have little video proof.",
          "Factory-tour films, case-study content and a B2B lead-gen page.",
          "leadgen", "Call the director. Pitch a factory film plus a B2B enquiry page.",
          "Hello, I help manufacturers show their plant and get export enquiries online. May I send examples?"),
    Field("travel", "Travel agents, tour & adventure operators", ("travel agency", "tour operator", "rafting"), ("travel",),
          "Owner",
          "Bookings are seasonal and highly visual; Kumbh 2027 and the yatra season will bring surges.",
          "Season campaigns, destination reels, and ads for the peak window.",
          "leadgen", "Approach 4 to 6 weeks before peak. Lead with season readiness.",
          "Hello, the 2027 Kumbh and yatra season will bring a rush. Have you planned your campaign yet?"),
    Field("auto", "Auto dealers & showrooms", ("car showroom", "two wheeler showroom"), ("retail", "corporate"),
          "Sales manager",
          "Launches and festive offers need enquiries and test-drive bookings.",
          "Launch videos, ads for test drives and live streaming of launches.",
          "leadgen", "Speak to the sales manager about the next launch or festive offer.",
          "Hi, I can help {name} get test-drive bookings for your next launch. Is one coming up?"),
    Field("political", "Political offices & local leaders", ("political party office", "MLA office"), ("all",),
          "Media cell head or office secretary",
          "Parties spend heavily in election season and want long-form, credible content.",
          "Shoots, long interviews and ad-ready content, within the Election Commission's rules.",
          "political", "Contact the media cell only. Use the CM episode as the sample. Keep work within the rules and get approvals.",
          "Hello, KARMA Creation produces long-form interviews. May I share our recent work with your media cell?"),
)

FIELD_BY_KEY = {f.key: f for f in FIELDS}
