"""Playbooks: for each kind of client, WHO is worth contacting, WHY, and HOW to approach them.

Add or edit a playbook here; nothing else in the project needs to change.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Segment:
    name: str
    queries: tuple
    why: str
    approach: str


PLAYBOOKS = {
    "hospital": {
        "label": "Hospital / clinic / diagnostics",
        "keywords": ("hospital", "clinic", "medical", "health", "nursing", "diagnostic", "dental", "ayurved", "care"),
        "segments": (
            Segment("Corporate offices & factories",
                    ("IT company office", "manufacturing company", "bank branch"),
                    "HR and admin teams buy employee health check-ups and OPD tie-ups in bulk.",
                    "Ask for the HR or admin head. Offer a free on-site health camp or a corporate tie-up rate card."),
            Segment("Clinics & general physicians",
                    ("clinic", "general physician", "paediatrician"),
                    "Small clinics refer patients who need tests, surgery or admission.",
                    "Pitch a referral partnership: fast appointments for their patients and a clear referral process."),
            Segment("Diagnostic labs & pharmacies",
                    ("diagnostic lab", "pharmacy"),
                    "They see patients first and can route them to your specialists.",
                    "Offer a tie-up with patient-friendly rates and report sharing."),
            Segment("Schools & colleges",
                    ("school", "college"),
                    "Institutions run student health check-ups and awareness camps every year.",
                    "Offer a free annual check-up camp and an emergency-care contact for the campus."),
            Segment("Gyms, yoga & wellness studios",
                    ("gym", "yoga studio"),
                    "Members are health-aware and respond to preventive packages.",
                    "Offer a member discount on preventive check-ups in return for a display or a talk."),
            Segment("Insurance agents & brokers",
                    ("insurance agent", "insurance broker"),
                    "They steer families toward network hospitals.",
                    "Explain cashless empanelment and share a clear claim-support contact."),
            Segment("Senior living & elder care",
                    ("old age home", "senior citizen home"),
                    "Regular need for geriatric care, check-ups and emergencies.",
                    "Offer a scheduled visiting-doctor arrangement and priority admission."),
        ),
    },
    "university": {
        "label": "University / college / institute",
        "keywords": ("university", "college", "institute", "school of", "academy", "vidyapeeth", "polytechnic"),
        "segments": (
            Segment("Senior secondary schools",
                    ("senior secondary school", "high school"),
                    "Final-year students and their counsellors decide where to apply.",
                    "Ask for the principal or career counsellor. Offer a campus-visit day and a short talk for Class 11-12."),
            Segment("Coaching institutes",
                    ("coaching institute", "entrance exam coaching"),
                    "They advise students on which institutions to target after exams.",
                    "Offer scholarship information and a referral arrangement for their students."),
            Segment("Career counsellors & education consultants",
                    ("education consultant", "career counselling"),
                    "Direct influence on admissions decisions.",
                    "Share a one-page programme sheet, fee structure and a named admissions contact."),
            Segment("Degree colleges & polytechnics",
                    ("degree college", "polytechnic college"),
                    "Graduating students look for postgraduate or lateral-entry options.",
                    "Pitch bridge programmes and lateral entry; ask to present to final-year students."),
            Segment("Employers for placements & internships",
                    ("IT company office", "manufacturing company", "hospital"),
                    "Employer partnerships raise placement rates, which attract applicants.",
                    "Ask for the HR head. Offer an internship pipeline and a campus hiring day."),
            Segment("Skill & computer training centres",
                    ("computer training institute", "skill development centre"),
                    "Learners who finish a short course often want a degree next.",
                    "Offer credit transfer or a discounted entry route."),
        ),
    },
    "school_coaching": {
        "label": "School / coaching / tuition",
        "keywords": ("school", "coaching", "tuition", "classes", "play school", "kids"),
        "segments": (
            Segment("Preschools & playschools", ("play school", "preschool"),
                    "Parents move up from here to primary schools.",
                    "Offer a visit day for their parents and a smooth admission path."),
            Segment("Children's activity & kids' stores", ("kids activity centre", "baby store"),
                    "Parent-facing businesses with an audience you want.",
                    "Offer a mutual referral or a display in return for a parent discount."),
            Segment("Housing societies & apartment complexes", ("housing society", "apartment complex"),
                    "Concentrated families in one place.",
                    "Ask the society office to host a demo class or admission desk."),
            Segment("Education consultants", ("education consultant", "career counselling"),
                    "They advise families on schools and coaching.",
                    "Share fees, results and a named contact."),
        ),
    },
    "hospitality": {
        "label": "Restaurant / hotel / venue",
        "keywords": ("hotel", "resort", "restaurant", "cafe", "café", "banquet", "homestay", "lodge", "venue"),
        "segments": (
            Segment("Wedding & event planners", ("wedding planner", "event management company"),
                    "They book venues and food for many events a year.",
                    "Offer a planner commission or a preferred-vendor rate and a site visit."),
            Segment("Corporate offices", ("IT company office", "manufacturing company", "bank branch"),
                    "Offsites, team lunches and festival catering.",
                    "Ask for the admin head. Offer a corporate lunch or offsite package."),
            Segment("Travel agents & tour operators", ("travel agent", "tour operator"),
                    "They place guests and groups.",
                    "Offer net rates for groups and a quick-confirmation contact."),
            Segment("Photographers & videographers", ("wedding photographer", "videographer"),
                    "They recommend venues to couples.",
                    "Offer a shoot-friendly slot and a referral thank-you."),
        ),
    },
    "real_estate": {
        "label": "Real estate / builder",
        "keywords": ("builder", "developer", "realty", "estate", "properties", "construction", "homes"),
        "segments": (
            Segment("Banks & home-loan agents", ("bank branch", "home loan agent"),
                    "They meet buyers at the financing stage.",
                    "Share approved-project and bank-tie-up details."),
            Segment("Architects & interior designers", ("architect", "interior designer"),
                    "They advise buyers on what to buy and fit out.",
                    "Offer a partner commission and site access for their clients."),
            Segment("Corporate offices", ("IT company office", "manufacturing company"),
                    "Employees relocating or investing.",
                    "Ask HR for a corporate-employee offer."),
            Segment("Property consultants & lawyers", ("property consultant", "property lawyer"),
                    "They handle due diligence for buyers.",
                    "Share title documents and offer a referral arrangement."),
        ),
    },
    "brand": {
        "label": "Product brand / D2C",
        "keywords": ("foods", "organic", "handicraft", "apparel", "products", "brand", "store"),
        "segments": (
            Segment("Corporate gifting buyers", ("IT company office", "event management company"),
                    "Bulk festival and client gifting.",
                    "Ask for the admin or marketing head. Offer a sample box and a bulk price."),
            Segment("Hotels & resorts", ("hotel", "resort"),
                    "In-room and gift-shop product placement.",
                    "Offer a retail display and a small first order."),
            Segment("Gift and lifestyle stores", ("gift shop", "lifestyle store"),
                    "Resale distribution.",
                    "Offer a wholesale margin and a starter assortment."),
            Segment("Cafes & restaurants", ("cafe", "restaurant"),
                    "Ingredients and in-store retail shelves.",
                    "Offer samples and a shelf-ready pack."),
        ),
    },
    "generic": {
        "label": "Other (add your own search terms)",
        "keywords": (),
        "segments": (
            Segment("Offices & companies", ("company office", "bank branch"),
                    "Businesses with budget and a named decision-maker.",
                    "Ask for the owner or the department head of the function you serve."),
            Segment("Shops & showrooms", ("showroom", "retail shop"),
                    "Owner-run businesses are quick to decide.",
                    "Visit or call during quiet hours and keep the first ask small."),
            Segment("Schools & colleges", ("school", "college"),
                    "Institutions buy services on an annual cycle.",
                    "Ask for the administrator and offer a pilot."),
        ),
    },
}


def detect_client_type(client_name: str) -> str:
    """Best-effort guess of the playbook from the client's name. Falls back to 'generic'."""
    n = (client_name or "").lower()
    for key, pb in PLAYBOOKS.items():
        if any(k in n for k in pb["keywords"]):
            return key
    return "generic"


def segments_for(client_type: str):
    return PLAYBOOKS.get(client_type, PLAYBOOKS["generic"])["segments"]
