# LeadSheet

Type a **client's business name** and **city**, get an **Excel sheet of about 100 businesses worth approaching on their behalf**, each with a phone number, website, why they fit, and how to approach them.

Built for agencies and business-development teams who win a client (a hospital, a university, a hotel) and need a prospect list fast.

Open source, MIT licensed.

## What it does

1. Picks a **playbook** for the client type (hospital, university, school/coaching, hospitality, real estate, product brand, or generic).
2. Searches every **segment** that matters for that client. For a hospital: corporate offices for check-up tie-ups, clinics that refer patients, labs, schools, gyms, insurance agents, elder care.
3. Drops closed businesses, listings with no phone or website, duplicates, and the client itself.
4. Scores and **balances the list across segments**, so you don't get 100 identical results.
5. Writes an Excel file with **Leads**, **Segments** (why and how per segment) and **Read me** sheets.

## Quick start

```bash
pip install -r requirements.txt
streamlit run app.py
```

Command line:

```bash
export GOOGLE_PLACES_API_KEY=your-key
python -m leadsheet.cli --client "Doon Valley Hospital" --city "Dehradun, Uttarakhand" --target 100 --out leads.xlsx
```

Add `--extra "nursing college,corporate canteen"` for your own search terms, `--provider osm` for the free source.

## Data sources

| Source | Cost | Quality | Notes |
|---|---|---|---|
| Google Places (New) | Your own API key; Google bills per request, check current pricing | Best phone and website coverage | Read Google's terms on storing and exporting Places data |
| OpenStreetMap (Nominatim) | Free, no key | Thin phone/website coverage in many regions | One request per second, attribution required (ODbL) |

The API key you type into the app is used for that session only and is never written to disk.

## What it will not do

- It does **not** collect personal contact details of individuals, and it does not scrape social media.
- It does **not** guess or generate email addresses. The optional email lookup only returns an address a business printed on its own website.
- It does **not** send anything to anyone. It produces a list; a person decides who to contact.

## Using the list responsibly (India)

This is a prospecting list, not a consent list. Before contacting anyone: check numbers against the DND registry and follow TRAI rules for promotional calls, give an easy opt-out, and keep a suppression list. India's DPDP Act and Rules also bear on how you hold personal data. This is not legal advice; ask a lawyer about your own setup.

## Add or change a playbook

Everything about who to target lives in `leadsheet/segments.py`. A segment is a name, a few search queries, why they matter, and how to approach them:

```python
Segment("Coaching institutes",
        ("coaching institute", "entrance exam coaching"),
        "They advise students on which institutions to target.",
        "Offer scholarship information and a referral arrangement.")
```

Add it to a playbook (or a new one) and it appears in the app and the sheet.

## Develop

```bash
python -m pytest -q tests
```

Providers implement one method, `search(query, city, max_results) -> list[RawPlace]`. Adding another source (Foursquare, a local business directory) is one small class in `leadsheet/providers.py`.

## Ideas for contributors

Hindi and regional-language sheet headings, a CSV export, a suppression-list import so previously contacted businesses are skipped, more playbooks, a Dockerfile.

## Licence

MIT. See `LICENSE`.

## Upcoming events per lead

Each lead gets an "Upcoming events to pitch around" column, and the workbook has an **Event calendar** sheet
listing every relevant event, when to reach out (4 weeks before it starts), and which segments it helps.

* Events with published dates (Haridwar Kumbh 14 Jan - 20 Apr 2027, International Yoga Festival 9-15 Mar 2027) are marked
  "Date confirmed? Yes" with a source link.
* Seasonal ones (wedding season, Char Dham Yatra, tourist season, health and education days) are marked
  "typical timing: confirm". Char Dham opening dates are announced each year, so check them.
* Events are filtered by city (Kumbh only shows for Haridwar, Rishikesh, Dehradun, Roorkee) and by client type.
* Add your own in `leadsheet/events.py` (`EVENTS`). Review the list once a year; finished one-off events drop out automatically.
