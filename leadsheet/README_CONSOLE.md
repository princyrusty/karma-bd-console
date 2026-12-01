# KARMA BD Console

One private web app for a business development manager. Open source (MIT), built on LeadSheet.

| Tab | What it does |
|---|---|
| Today | Pipeline counts, follow-ups due, best growth moves now, the election/Kumbh clock from your plan |
| 1. Find prospects | Pick fields (cafes, hotels, colleges, hospitals, builders...) and a city. Gets phone, published email, Instagram/Facebook/LinkedIn/YouTube/X/WhatsApp from their own site, public stats, who handles their marketing (signal), who to ask for, how to approach, how we benefit them, and the best moments to pitch. Excel + save to pipeline |
| 2. Client lead sheet | Client name + city gives about 100 leads for that client's services, an event calendar, content ideas and a 30-day plan, as one Excel file |
| 3. Connect businesses | Add your clients; get suggested introductions between complementary ones, with ready messages |
| 4. Growth ideas | Ideas from your deck plus new ones, ranked for today's date and the clients you have |
| Pipeline | Stage, next action, due date and notes for every saved prospect |

## Run it on your computer
Windows: double-click `run_windows.bat`, then open http://localhost:8501.

## Get a link without buying a domain
**Option A, free and always on: Streamlit Community Cloud** (gives you `yourname.streamlit.app`)
1. Put this folder in a private GitHub repo.
2. At share.streamlit.io choose New app, pick the repo, main file `app.py`.
3. In Advanced settings > Secrets paste:
   ```
   APP_PASSWORD = "a-long-password"
   GOOGLE_PLACES_KEY = "your key"
   ```
4. The saved pipeline lives in a file that resets when the free app restarts, so use **Back up pipeline** in the sidebar now and then.

**Option B, your own computer is the server: Cloudflare quick tunnel.** Run `run_with_public_link.bat`. It prints a `trycloudflare.com` link. Data stays on your machine. The link changes each time and works only while your computer is on.

Set `APP_PASSWORD` either way: a public link without a password exposes your pipeline.

## What the data is, honestly
* Contacts come from Google Places listings and from details the business published on its own website. Nothing is guessed or bought.
* Social accounts are found only if the business links them on its site. If not, each row has a search link.
* "Who handles their marketing" comes from website footer credits. It is a signal to confirm, not a fact.
* Turnover and ad spend are not public. "Current stats" are public signals: rating, reviews, website, social presence, tracking tags.
* Without a Google Places key the free OpenStreetMap source works but has far fewer phone numbers.
* Before calling, respect DND and TRAI rules. Business listings only.

## Change what it sells
Edit `leadsheet/karma.py` (services, fields, pitches), `leadsheet/growth.py` (ideas), `leadsheet/events.py` (events), `leadsheet/network.py` (who pairs with whom).

## Data sources (no paid key needed)

* **OpenStreetMap (free, default).** No key, no signup. Businesses show up only if someone mapped them, so a Dehradun search returns fewer places than Google, and phone, website, email or Instagram appear only where mapped. The app asks the public Overpass server politely (one query per tag set, pauses between calls). Data (c) OpenStreetMap contributors, ODbL. Put your email in the `CONTACT_EMAIL` secret so the server operators can reach you if needed.
* **Google Places (your own key).** Richer data. Google gives a free monthly allowance per request type instead of the old $200 credit, but a billing account is still required and requests past the allowance are charged. In the sidebar the app counts requests and stops at the cap you set (default 800). That counter lives in the app's own storage, which Streamlit's free tier can reset, so ALSO set a daily quota for "Places API (New)" in Google Cloud Console > APIs and Services > Quotas, and a budget alert in Billing. Restrict the key to the Places API (New) only.
* Not supported on purpose: scraping Google Maps pages, or sharing keys to dodge billing. Both break Google's terms and the account can be shut.

Secrets (Streamlit > app > Settings > Secrets):

    APP_PASSWORD = "your password"
    GOOGLE_PLACES_KEY = "your key"      # optional
    CONTACT_EMAIL = "you@example.com"   # optional, sent to OpenStreetMap servers
