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
