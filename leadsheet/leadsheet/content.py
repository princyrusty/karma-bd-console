"""Feature 2b: content ideas for a client, tied to the events that matter for their business."""
from datetime import date
from typing import List, Optional

from .events import describe, upcoming

TYPE_TAGS = {"hospital": {"health", "wellness"}, "university": {"education"}, "school_coaching": {"education"},
             "hospitality": {"travel", "food", "wedding"}, "real_estate": {"property", "corporate"},
             "brand": {"retail", "corporate"}, "generic": {"all"}}

# (pillar, format, idea). {name} and {city} are filled in.
IDEAS = {
    "hospital": [
        ("Trust", "Reel", "Meet the doctor: 30 seconds on why {name}'s specialist chose medicine"),
        ("Education", "Carousel", "5 warning signs people ignore, explained by a {name} doctor"),
        ("Education", "Reel", "Myth vs fact: one common health myth in {city}, busted in 20 seconds"),
        ("Proof", "Reel", "A patient recovery story, with written consent"),
        ("Behind the scenes", "Reel", "A day in the life of the {name} emergency team"),
        ("Offer", "Story", "Free health camp announcement with a booking link"),
        ("Education", "Live", "Ask the doctor: a 20-minute live Q&A for {city}"),
        ("Trust", "Video", "Hospital walkthrough so patients know what to expect"),
    ],
    "university": [
        ("Admissions", "Reel", "Why students choose {name}: three students, one question"),
        ("Proof", "Carousel", "Placement numbers and top recruiters this year"),
        ("Campus life", "Reel", "A day on the {name} campus in 30 seconds"),
        ("Faculty", "Video", "Professor explains one idea in 60 seconds"),
        ("Admissions", "Story", "Last date countdown and the documents to carry"),
        ("Alumni", "Reel", "Where our alumni work now"),
        ("Events", "Live", "Live stream the convocation or seminar for families who cannot attend"),
        ("Parents", "Carousel", "Questions parents ask about fees, hostel and safety, answered"),
    ],
    "school_coaching": [
        ("Results", "Reel", "Topper in 30 seconds: how they studied"),
        ("Education", "Reel", "One tough question solved by a {name} teacher"),
        ("Admissions", "Story", "Batch starting soon, seats left"),
        ("Proof", "Carousel", "Results this year, with names and consent"),
        ("Parents", "Video", "Parent testimonial about the change they saw"),
        ("Teachers", "Reel", "Meet the teacher behind the toughest subject"),
        ("Offer", "Story", "Free demo class this weekend"),
        ("Events", "Live", "Live doubt-solving session before exams"),
    ],
    "hospitality": [
        ("Experience", "Reel", "Sunrise at {name}: the view guests wake up to"),
        ("Food", "Reel", "The dish guests ask for every time"),
        ("Proof", "Carousel", "What guests say, in their words (with permission)"),
        ("Local", "Reel", "Three places near {name} that tourists miss in {city}"),
        ("Weddings", "Video", "Venue tour for wedding planners"),
        ("Offer", "Story", "Direct booking offer: book with us, skip the portal fee"),
        ("Behind the scenes", "Reel", "How the kitchen prepares a banquet for 300"),
        ("Events", "Live", "Live stream a wedding or conference hosted here"),
    ],
    "real_estate": [
        ("Projects", "Video", "Walkthrough of the sample flat"),
        ("Education", "Carousel", "Home-buying checklist for first-time buyers in {city}"),
        ("Proof", "Reel", "Delivered project: families moving in"),
        ("Location", "Reel", "Why this neighbourhood: schools, roads and markets within 10 minutes"),
        ("Offer", "Story", "Site visit this Sunday, free pick-up"),
        ("Education", "Reel", "RERA and loans explained in 30 seconds"),
        ("Trust", "Video", "Founder explains how the project is built and funded"),
        ("Events", "Live", "Live site tour with Q&A"),
    ],
    "brand": [
        ("Product", "Reel", "How {name} is made, in 30 seconds"),
        ("Founder", "Video", "Founder story: why we started {name} in {city}"),
        ("Proof", "Carousel", "Customer reviews and results"),
        ("Education", "Reel", "Three ways to use our best product"),
        ("Offer", "Story", "Festive offer countdown"),
        ("Behind the scenes", "Reel", "Packing day at {name}"),
        ("Collab", "Reel", "Collaboration with a local creator"),
        ("Events", "Live", "Launch day live stream"),
    ],
    "generic": [
        ("Founder", "Video", "Founder story: why we started {name}"),
        ("Proof", "Carousel", "Customer stories and results"),
        ("Behind the scenes", "Reel", "A day at {name}"),
        ("Education", "Reel", "Three things customers in {city} ask us most"),
        ("Offer", "Story", "This month's offer with a clear deadline"),
        ("Team", "Reel", "Meet the person behind the counter"),
        ("Local", "Reel", "Why {city} is the right place for what we do"),
        ("Events", "Live", "Live stream of our next event"),
    ],
}
ROTATION = ("Reel", "Carousel", "Story", "Reel", "Video", "Reel", "Live")


def event_ideas(client_type: str, city: str, today: Optional[date] = None, limit: int = 5) -> List[dict]:
    tags = TYPE_TAGS.get(client_type, {"all"})
    hits = upcoming(tags, city, today, client_type=client_type)[:limit]
    return [{"pillar": "Event-led", "format": "Campaign", "idea": f"{h.name}: {h.hook}",
             "when": f"{h.when}. Start planning by {h.reach_out_by}.", "verified": h.verified} for h in hits]


def content_plan(client_name: str, client_type: str, city: str, today: Optional[date] = None) -> dict:
    base = IDEAS.get(client_type, IDEAS["generic"])
    city1 = city.split(",")[0]
    ideas = [{"pillar": p, "format": f, "idea": t.format(name=client_name, city=city1), "when": "Anytime", "verified": True}
             for p, f, t in base]
    events = event_ideas(client_type, city, today)
    calendar = []
    pool = events + ideas
    for day in range(1, 31):
        item = pool[(day - 1) % len(pool)]
        calendar.append({"day": day, "format": ROTATION[(day - 1) % len(ROTATION)] if item["format"] == "Campaign" else item["format"],
                         "pillar": item["pillar"], "idea": item["idea"]})
    return {"ideas": events + ideas, "calendar": calendar}
