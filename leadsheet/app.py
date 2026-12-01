"""KARMA BD Console: one private web app for a business development manager."""
import hmac
import os
from datetime import date

import streamlit as st

from leadsheet import growth, network, ui
from leadsheet.content import content_plan
from leadsheet.core import generate
from leadsheet.emails import find_public_email
from leadsheet.events import calendar as event_calendar
from leadsheet.export import prospects_xlsx, to_xlsx
from leadsheet.karma import FIELDS
from leadsheet.profile import PLAN_CLOCK
from leadsheet.prospects import find_prospects
from leadsheet.providers import GooglePlaces, OverpassOSM, ProviderError
from leadsheet.segments import PLAYBOOKS, detect_client_type
from leadsheet.store import STAGES, Store

st.set_page_config(page_title="KARMA BD Console", page_icon="\U0001F4C8", layout="wide")
ui.inject(st)


def secret(name: str, default: str = "") -> str:
    try:
        return st.secrets.get(name, os.environ.get(name, default))
    except Exception:
        return os.environ.get(name, default)


def gate():
    pw = secret("APP_PASSWORD")
    if not pw or st.session_state.get("ok"):
        return
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        st.markdown(ui.hero("KARMA BD Console", "Private workspace. Enter your password to continue."), unsafe_allow_html=True)
        entered = st.text_input("Password", type="password")
    if entered:
        if hmac.compare_digest(entered, pw):
            st.session_state["ok"] = True
            st.rerun()
        else:
            with mid:
                st.error("Wrong password")
    st.stop()


@st.cache_resource
def get_store():
    return Store()


FREE, GOOGLE = "OpenStreetMap (free, no key)", "Google Places (your key, capped)"


def provider(kind: str, key: str, store: Store, cap: int):
    if kind == GOOGLE:
        def guard():
            try:
                store.bump("google_text_search", cap)
            except ValueError as e:
                raise ProviderError(f"{e}. Raise the cap in the sidebar only if your Google billing page shows free allowance left.")
        return GooglePlaces(key, guard=guard)
    return OverpassOSM(contact=secret("CONTACT_EMAIL"))


gate()
store = get_store()

PAGES = ["Today", "Find prospects", "Client lead sheet", "Connect businesses", "Growth ideas", "Pipeline"]
with st.sidebar:
    st.markdown('<div class="brand">KARMA <span>BD</span></div><div class="tag">Business development console</div>', unsafe_allow_html=True)
    page = st.radio("Go to", PAGES, label_visibility="collapsed", key="nav")
    st.divider()
    kind = st.radio("Data source", [FREE, GOOGLE], help="Free: OpenStreetMap, no key, fewer businesses. Google: more complete, uses your own key.")
    gkey, cap = secret("GOOGLE_PLACES_KEY"), 800
    if kind == GOOGLE:
        if not gkey:
            gkey = st.text_input("Google Places API key", type="password", help="Kept in this session only.")
        cap = st.number_input("Monthly request cap (safety net)", 50, 5000, 800, step=50,
                              help="Stops this app before it goes past Google's free allowance. Also set a quota in Google Cloud Console: that is the real hard stop.")
        used = store.usage("google_text_search")
        st.progress(min(used / cap, 1.0), text=f"{used} of {cap} Google requests used this month")
    else:
        st.caption("Data from OpenStreetMap contributors (ODbL). Phone, website and email appear only where mapped.")
    st.divider()
    st.download_button("Back up pipeline and clients", store.export_json(), "karma_backup.json", "application/json")
    up = st.file_uploader("Restore a backup", type="json")
    if up and st.button("Restore"):
        store.import_json(up.getvalue().decode())
        st.success("Restored")
    st.caption("Business listings only. Respect DND and TRAI rules before calling.")

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def head(title, text):
    st.markdown(ui.hero(title, text), unsafe_allow_html=True)


# ---------------------------------------------------------------- Today
if page == "Today":
    head("Good day, Princy", f"{date.today():%A %d %B %Y}. Here is what needs you today.")
    counts, due = store.counts(), store.due()
    st.markdown(ui.kpis([(counts["New"], "New"), (counts["Contacted"], "Contacted"), (counts["Meeting"], "Meetings"),
                         (counts["Proposal"], "Proposals"), (counts["Won"], "Won", "ok"), (len(due), "Due now", "hot")]), unsafe_allow_html=True)
    left, right = st.columns([3, 2])
    with left:
        st.markdown("### Follow-ups due")
        if due:
            for d in due:
                st.markdown(f'<div class="card"><div class="top"><div class="name">{ui.e(d["name"])}</div><span class="badge hot">{ui.e(d["next_date"])}</span></div>'
                            f'<div class="kv">{ui.e(d["next_action"] or "Set a next action")} · {ui.e(d["stage"])}</div></div>', unsafe_allow_html=True)
        else:
            st.info("Nothing due. Open a prospect on the Pipeline page and set a next date.")
        st.markdown("### Best growth moves right now")
        for i in growth.rank(client_categories=[c["category"] for c in store.clients()])[:3]:
            st.markdown(ui.idea_card(i), unsafe_allow_html=True)
    with right:
        st.markdown("### Clock from the growth plan")
        for when, what in PLAN_CLOCK:
            st.markdown(f'<div class="card"><div class="name">{ui.e(when)}</div><div class="kv">{ui.e(what)}</div></div>', unsafe_allow_html=True)
        st.caption("Election dates are reports, not announced. Confirm before relying on them.")

# ---------------------------------------------------------------- 1 Find prospects
elif page == "Find prospects":
    head("Find prospects for KARMA", "Businesses across fields, with contacts, social accounts, who runs their marketing, and how to approach them.")
    with st.container(border=True):
        c1, c2 = st.columns([2, 1])
        labels = {f.label: f.key for f in FIELDS}
        chosen = c1.multiselect("Fields", list(labels), default=list(labels)[:3])
        city = c2.text_input("City / place", "Dehradun, Uttarakhand", key="pcity")
        c3, c4 = st.columns(2)
        per = c3.slider("Leads per field", 5, 40, 12)
        deep = c4.checkbox("Read their websites for email, social accounts and ad tracking", value=True)
        go = st.button("Find prospects", type="primary", disabled=not (chosen and city))
    if go:
        try:
            prov = provider(kind, gkey, store, int(cap))
        except ProviderError as e:
            st.error(str(e))
            st.stop()
        bar = st.progress(0.0, text="Starting")
        out, warn = find_prospects([labels[x] for x in chosen], city, prov, per, deep,
                                   progress=lambda f, m: bar.progress(min(f, 1.0), text=m))
        bar.empty()
        st.session_state["prospects"] = (out, warn, city)
    if "prospects" in st.session_state:
        out, warn, pc = st.session_state["prospects"]
        for w in warn:
            st.warning(w)
        n = lambda f: sum(1 for p in out if p.fit == f)
        st.markdown(ui.kpis([(len(out), "Prospects"), (n("Hot"), "Hot", "hot"), (n("Warm"), "Warm"),
                             (sum(1 for p in out if p.email), "With email"), (sum(1 for p in out if p.socials), "With socials")]), unsafe_allow_html=True)
        if not out:
            st.info("Nothing came back. With the free source, try a bigger city or fewer, broader fields. OpenStreetMap lists fewer businesses than Google.")
        f1, f2 = st.columns([2, 1])
        fit = f1.multiselect("Show", ["Hot", "Warm", "Cold"], default=["Hot", "Warm", "Cold"])
        only_contact = f2.checkbox("Only with email or socials")
        shown = [p for p in out if p.fit in fit and (not only_contact or p.email or p.socials)]
        st.download_button("Download Excel", prospects_xlsx(shown, pc), f"karma_prospects_{date.today()}.xlsx", XLSX, type="primary")
        cols = st.columns(2)
        for k, p in enumerate(shown):
            cols[k % 2].markdown(ui.prospect_card(p), unsafe_allow_html=True)
        saveable = st.multiselect("Save to pipeline", [p.name for p in shown if p.fit != "Cold"],
                                  default=[p.name for p in shown if p.fit == "Hot"])
        if st.button("Save selected"):
            st.success(f"{store.add_prospects([p for p in shown if p.name in saveable])} added to the pipeline")

# ---------------------------------------------------------------- 2 Client lead sheet
elif page == "Client lead sheet":
    head("Lead sheet for a client", "Up to 200 leads for a client who buys from us, plus events that help them and a 30-day content plan.")
    with st.container(border=True):
        c1, c2 = st.columns(2)
        client = c1.text_input("Client business", placeholder="e.g. Doon Valley Hospital")
        ccity = c2.text_input("City / place", "Dehradun, Uttarakhand", key="ccity")
        keys = list(PLAYBOOKS)
        guess = detect_client_type(client) if client else "generic"
        ctype = st.selectbox("Client type", keys, index=keys.index(guess), format_func=lambda k: PLAYBOOKS[k]["label"])
        c3, c4 = st.columns(2)
        target = c3.slider("How many leads", 20, 200, 100, step=10)
        extra = c4.text_input("Extra search terms (comma separated)")
        emails = st.checkbox("Look for emails the business published on its own site", value=False)
        go = st.button("Generate lead sheet", type="primary", disabled=not (client and ccity))
    if go:
        try:
            prov = provider(kind, gkey, store, int(cap))
        except ProviderError as e:
            st.error(str(e))
            st.stop()
        bar = st.progress(0.0, text="Starting")
        res = generate(client, ccity, ctype, prov, target, extra.split(","),
                       email_finder=find_public_email if emails else None,
                       progress=lambda f, m: bar.progress(min(f, 1.0), text=m))
        bar.empty()
        plan = content_plan(client, ctype, ccity)
        st.session_state["client_out"] = (res, plan, to_xlsx(res, client, ctype, ccity, plan), client, target)
    if "client_out" in st.session_state:
        res, plan, data, cl, want = st.session_state["client_out"]
        st.markdown(ui.kpis([(len(res.leads), f"Leads for {cl}"), (len(res.calendar), "Helpful events"), (len(plan["ideas"]), "Content ideas")]), unsafe_allow_html=True)
        if len(res.leads) < want:
            st.info(f"Found {len(res.leads)} of the {want} you asked for. The free source lists fewer businesses; Google gives more. Extra search terms also help.")
        for w in res.warnings:
            st.warning(w)
        st.download_button("Download Excel (leads, events, content plan)", data, f"leads_{cl}.xlsx".replace(" ", "_"), XLSX, type="primary")
        x, y, z = st.tabs(["Leads", "Events that help this client", "Content ideas"])
        x.dataframe([{"Business": l.name, "Segment": l.segment, "Phone": l.phone, "Email": l.email, "Website": l.website,
                      "Rating": l.rating, "Reviews": l.reviews} for l in res.leads], use_container_width=True, hide_index=True)
        with y:
            ec = st.columns(2)
            for k, h in enumerate(res.calendar):
                ec[k % 2].markdown(ui.event_card(h), unsafe_allow_html=True)
        z.dataframe(plan["ideas"], use_container_width=True, hide_index=True)
        z.markdown("**30-day plan**")
        z.dataframe(plan["calendar"], use_container_width=True, hide_index=True)

# ---------------------------------------------------------------- 3 Connect
elif page == "Connect businesses":
    head("Connect one client to another", "Add your clients, then see who should meet whom, with a joint offer and ready-to-send intro messages.")
    with st.form("addclient", clear_on_submit=True):
        a, b, c = st.columns(3)
        n = a.text_input("Business name")
        cat = b.text_input("What they are", placeholder="e.g. wedding venue")
        cty = c.text_input("City", "Dehradun")
        d, e, f = st.columns(3)
        offers = d.text_input("What they offer", placeholder="banquet hall, decor")
        needs = e.text_input("What they need", placeholder="photographers, more guests")
        contact = f.text_input("Contact person")
        if st.form_submit_button("Add business", type="primary") and n:
            store.add_client(name=n, category=cat, city=cty, offers=offers, needs=needs, contact=contact)
    clients = store.clients()
    if clients:
        with st.expander(f"Your {len(clients)} businesses"):
            st.dataframe([{k: v for k, v in c.items() if k != "id"} for c in clients], use_container_width=True, hide_index=True)
            gone = st.selectbox("Remove a business", [""] + [c["name"] for c in clients])
            if gone and st.button("Remove"):
                store.delete_client(gone)
                st.rerun()
        matches = network.suggest(clients)
        st.markdown(f"### {len(matches)} suggested connections")
        for m in matches:
            st.markdown(ui.match_card(m), unsafe_allow_html=True)
            with st.expander(f"Intro messages for {m.a} and {m.b}"):
                st.text_area(f"Message to {m.a}", m.intro_a, key=f"a{m.a}{m.b}")
                st.text_area(f"Message to {m.b}", m.intro_b, key=f"b{m.a}{m.b}")
        if not matches:
            st.caption("Add at least two businesses to see connections.")
    else:
        st.info("Add your current clients to see who should meet whom.")

# ---------------------------------------------------------------- 4 Growth
elif page == "Growth ideas":
    head("Growth ideas for KARMA", "Ranked for today's date and for the kinds of clients you have added. Ideas to validate, not revenue promises.")
    only = st.radio("Show", ["All", "Your plan", "New"], horizontal=True)
    ideas = [i for i in growth.rank(client_categories=[c["category"] for c in store.clients()]) if only in ("All", i.origin)]
    cols = st.columns(2)
    for k, i in enumerate(ideas):
        cols[k % 2].markdown(ui.idea_card(i), unsafe_allow_html=True)

# ---------------------------------------------------------------- Pipeline
else:
    head("Pipeline", "Every prospect you saved, by stage. Open one to set the next step.")
    rows = store.pipeline()
    if not rows:
        st.info("Save prospects from Find prospects to track them here.")
    else:
        lanes = st.columns(4)
        for lane_cols, group in zip(lanes, (("New",), ("Contacted", "Replied"), ("Meeting", "Proposal"), ("Won", "Lost"))):
            lane_cols.markdown(ui.lane(" / ".join(group), [r for r in rows if r["stage"] in group]), unsafe_allow_html=True)
        st.markdown("### Edit")
    for r in rows:
        with st.expander(f"{r['name']} · {r['stage']} · {r['field']}"):
            c1, c2, c3 = st.columns(3)
            stage = c1.selectbox("Stage", STAGES, STAGES.index(r["stage"]), key=f"s{r['id']}")
            na = c2.text_input("Next action", r["next_action"], key=f"n{r['id']}")
            nd = c3.text_input("Due (YYYY-MM-DD)", r["next_date"], key=f"d{r['id']}")
            notes = st.text_area("Notes", r["notes"], key=f"t{r['id']}")
            st.write(f"{r['phone']} · {r['email']} · {r['website']}")
            b1, b2 = st.columns(2)
            if b1.button("Save", key=f"sv{r['id']}"):
                store.update(r["id"], stage=stage, next_action=na, next_date=nd, notes=notes)
                st.rerun()
            if b2.button("Delete", key=f"dl{r['id']}"):
                store.delete(r["id"])
                st.rerun()
