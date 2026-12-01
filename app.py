"""KARMA BD Console: one private web app for a business development manager."""
import sys; sys.path.insert(0, "leadsheet")
import hmac
import os
from datetime import date

import streamlit as st

from leadsheet import growth, network
from leadsheet.content import content_plan
from leadsheet.core import generate
from leadsheet.emails import find_public_email
from leadsheet.events import calendar as event_calendar
from leadsheet.export import prospects_xlsx, to_xlsx
from leadsheet.karma import FIELDS
from leadsheet.profile import PLAN_CLOCK
from leadsheet.prospects import find_prospects
from leadsheet.providers import GooglePlaces, OpenStreetMap, ProviderError
from leadsheet.segments import PLAYBOOKS, detect_client_type
from leadsheet.store import STAGES, Store

st.set_page_config(page_title="KARMA BD Console", page_icon="\U0001F4C8", layout="wide")


def secret(name: str, default: str = "") -> str:
    try:
        return st.secrets.get(name, os.environ.get(name, default))
    except Exception:
        return os.environ.get(name, default)


def gate():
    pw = secret("APP_PASSWORD")
    if not pw or st.session_state.get("ok"):
        return
    st.title("KARMA BD Console")
    entered = st.text_input("Password", type="password")
    if entered:
        if hmac.compare_digest(entered, pw):
            st.session_state["ok"] = True
            st.rerun()
        else:
            st.error("Wrong password")
    st.stop()


@st.cache_resource
def get_store():
    return Store()


def provider(kind: str, key: str):
    return GooglePlaces(key) if kind.startswith("Google") else OpenStreetMap()


gate()
store = get_store()

with st.sidebar:
    st.header("KARMA BD Console")
    st.caption("Business development, in one place")
    kind = st.radio("Data source", ["Google Places (best data)", "OpenStreetMap (free, thinner)"])
    gkey = secret("GOOGLE_PLACES_KEY")
    if kind.startswith("Google") and not gkey:
        gkey = st.text_input("Google Places API key", type="password", help="Kept in this session only.")
    st.divider()
    st.download_button("Back up pipeline and clients", store.export_json(), "karma_backup.json", "application/json")
    up = st.file_uploader("Restore a backup", type="json")
    if up and st.button("Restore"):
        store.import_json(up.getvalue().decode())
        st.success("Restored")
    st.caption("Business listings only. Respect DND and TRAI rules before calling.")

t_today, t_find, t_client, t_connect, t_growth, t_pipe = st.tabs(
    ["Today", "1. Find prospects", "2. Client lead sheet", "3. Connect businesses", "4. Growth ideas", "Pipeline"])

# ---------------------------------------------------------------- Today
with t_today:
    st.subheader(f"Today, {date.today():%A %d %B %Y}")
    counts = store.counts()
    cols = st.columns(len(STAGES))
    for c, s in zip(cols, STAGES):
        c.metric(s, counts[s])
    due = store.due()
    st.markdown("**Follow-ups due**")
    if due:
        st.dataframe([{"Business": d["name"], "Stage": d["stage"], "Next action": d["next_action"], "Due": d["next_date"]} for d in due],
                     use_container_width=True, hide_index=True)
    else:
        st.caption("Nothing due. Set a next date on the Pipeline tab.")
    a, b = st.columns(2)
    with a:
        st.markdown("**Best growth moves right now**")
        for i in growth.rank(client_categories=[c["category"] for c in store.clients()])[:3]:
            st.write(f"- **{i.title}**{' (timely)' if i.timely else ''}: {i.summary}")
    with b:
        st.markdown("**Clock from the growth plan**")
        for when, what in PLAN_CLOCK:
            st.write(f"- **{when}**: {what}")
        st.caption("Election dates are reports, not announced. Confirm before relying on them.")

# ---------------------------------------------------------------- 1 Find prospects
with t_find:
    st.subheader("Leads for KARMA, across fields")
    c1, c2 = st.columns([2, 1])
    labels = {f.label: f.key for f in FIELDS}
    chosen = c1.multiselect("Fields", list(labels), default=list(labels)[:3])
    city = c2.text_input("City / place", "Dehradun, Uttarakhand", key="pcity")
    c3, c4 = st.columns(2)
    per = c3.slider("Leads per field", 5, 40, 12)
    deep = c4.checkbox("Read their websites for email, social accounts and tracking", value=True)
    if st.button("Find prospects", type="primary", disabled=not (chosen and city)):
        try:
            prov = provider(kind, gkey)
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
        fit = st.multiselect("Show", ["Hot", "Warm", "Cold"], default=["Hot", "Warm", "Cold"])
        shown = [p for p in out if p.fit in fit]
        st.success(f"{len(shown)} prospects")
        st.dataframe([{"Fit": p.fit, "Score": p.score, "Business": p.name, "Field": p.field_label, "Phone": p.phone,
                       "Email": p.email, "Instagram": p.socials.get("instagram", ""), "Website": p.website,
                       "Marketing handled by": p.handler, "Pitch": p.service} for p in shown],
                     use_container_width=True, hide_index=True)
        st.download_button("Download Excel", prospects_xlsx(shown, pc), f"karma_prospects_{date.today()}.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        pick = st.selectbox("Open a prospect", [p.name for p in shown])
        p = next((x for x in shown if x.name == pick), None)
        if p:
            l, r = st.columns(2)
            l.markdown(f"**{p.name}**  \n{p.field_label} · {p.fit} ({p.score})  \n{p.address}")
            l.write(f"Phone: {p.phone or '-'} · Email: {p.email or '-'} · [Website]({p.website})" if p.website else f"Phone: {p.phone or '-'} · Email: {p.email or '-'}")
            l.write(" · ".join(f"[{k}]({v})" for k, v in p.socials.items()) or f"No social links on their site. [Search for them]({p.find_socials_url})")
            l.write(f"**Current stats:** {p.stats}")
            l.write(f"**Who handles marketing:** {p.handler}")
            r.write(f"**Ask for:** {p.who_to_ask}")
            r.write(f"**Why they need us:** {p.why}")
            r.write(f"**How we benefit them:** {p.benefit}")
            r.write(f"**Pitch:** {p.service} ({p.price})")
            r.write(f"**Approach:** {p.channel}. {p.approach}")
            r.write(f"**Opening line:** {p.opening}")
            if p.moments:
                st.info("**Good moments to pitch**\n\n" + p.moments)
            st.caption("Why this score: " + "; ".join(p.reasons))
        saveable = st.multiselect("Save to pipeline", [p.name for p in shown if p.fit != "Cold"], default=[p.name for p in shown if p.fit == "Hot"])
        if st.button("Save selected"):
            n = store.add_prospects([p for p in shown if p.name in saveable])
            st.success(f"{n} added to the pipeline")

# ---------------------------------------------------------------- 2 Client lead sheet
with t_client:
    st.subheader("100 leads for a client who buys from us")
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
    if st.button("Generate lead sheet", type="primary", disabled=not (client and ccity)):
        try:
            prov = provider(kind, gkey)
        except ProviderError as e:
            st.error(str(e))
            st.stop()
        bar = st.progress(0.0, text="Starting")
        res = generate(client, ccity, ctype, prov, target, extra.split(","),
                       email_finder=find_public_email if emails else None,
                       progress=lambda f, m: bar.progress(min(f, 1.0), text=m))
        bar.empty()
        plan = content_plan(client, ctype, ccity)
        st.session_state["client_out"] = (res, plan, to_xlsx(res, client, ctype, ccity, plan), client)
    if "client_out" in st.session_state:
        res, plan, data, cl = st.session_state["client_out"]
        st.success(f"{len(res.leads)} leads for {cl}")
        for w in res.warnings:
            st.warning(w)
        st.download_button("Download Excel (leads, events, content plan)", data, f"leads_{cl}.xlsx".replace(" ", "_"),
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        x, y, z = st.tabs(["Leads", "Events that help this client", "Content ideas"])
        x.dataframe([{"Business": l.name, "Segment": l.segment, "Phone": l.phone, "Email": l.email, "Website": l.website,
                      "Rating": l.rating, "Reviews": l.reviews} for l in res.leads], use_container_width=True, hide_index=True)
        y.dataframe([{"Event": h.name, "When": h.when, "Status": h.status, "Reach out by": h.reach_out_by,
                      "Why": h.hook, "Confirmed": "Yes" if h.verified else "Typical timing: confirm"} for h in res.calendar],
                    use_container_width=True, hide_index=True)
        z.dataframe(plan["ideas"], use_container_width=True, hide_index=True)
        z.markdown("**30-day plan**")
        z.dataframe(plan["calendar"], use_container_width=True, hide_index=True)

# ---------------------------------------------------------------- 3 Connect
with t_connect:
    st.subheader("Connect one client to another")
    with st.form("addclient", clear_on_submit=True):
        a, b, c = st.columns(3)
        n = a.text_input("Business name")
        cat = b.text_input("What they are", placeholder="e.g. wedding venue")
        cty = c.text_input("City", "Dehradun")
        d, e, f = st.columns(3)
        offers = d.text_input("What they offer", placeholder="banquet hall, decor")
        needs = e.text_input("What they need", placeholder="photographers, more guests")
        contact = f.text_input("Contact person")
        if st.form_submit_button("Add business") and n:
            store.add_client(name=n, category=cat, city=cty, offers=offers, needs=needs, contact=contact)
    clients = store.clients()
    if clients:
        st.dataframe([{k: v for k, v in c.items() if k != "id"} for c in clients], use_container_width=True, hide_index=True)
        gone = st.selectbox("Remove a business", [""] + [c["name"] for c in clients])
        if gone and st.button("Remove"):
            store.delete_client(gone)
            st.rerun()
        matches = network.suggest(clients)
        st.markdown(f"**{len(matches)} suggested connections**")
        for m in matches:
            with st.expander(f"{m.a}  <->  {m.b}   (score {m.score})"):
                st.write(f"**Why it works:** {m.why}")
                st.write(f"**Joint offer:** {m.offer}")
                st.write(f"**What KARMA gains:** {m.karma_gain}")
                st.text_area(f"Message to {m.a}", m.intro_a, key=f"a{m.a}{m.b}")
                st.text_area(f"Message to {m.b}", m.intro_b, key=f"b{m.a}{m.b}")
        if not matches:
            st.caption("Add at least two businesses to see connections.")
    else:
        st.caption("Add your current clients to see who should meet whom.")

# ---------------------------------------------------------------- 4 Growth
with t_growth:
    st.subheader("Growth ideas for KARMA")
    st.caption("Ranked for today's date and for the kinds of clients you have added. These are ideas to validate, not revenue promises.")
    only = st.radio("Show", ["All", "Your plan", "New"], horizontal=True)
    for i in growth.rank(client_categories=[c["category"] for c in store.clients()]):
        if only != "All" and i.origin != only:
            continue
        with st.expander(f"{i.title}  ·  impact {i.impact}/5  ·  effort {i.effort}/5  ·  {i.origin}{'  ·  timely now' if i.timely else ''}"):
            st.write(i.summary)
            for s in i.first_steps:
                st.write(f"- {s}")
            if i.note:
                st.caption(i.note)

# ---------------------------------------------------------------- Pipeline
with t_pipe:
    st.subheader("Pipeline")
    rows = store.pipeline()
    if not rows:
        st.caption("Save prospects from tab 1 to track them here.")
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
