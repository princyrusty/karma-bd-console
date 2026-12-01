"""Look and feel: CSS and small HTML builders. Everything user-supplied is escaped."""
from html import escape as e

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap');
:root{--ink:#14213d;--ink2:#1f2f52;--accent:#e85d04;--accent2:#fca311;--bg:#f6f4ef;--card:#ffffff;--line:#e7e2d8;--mute:#6b7280;--ok:#0f766e}
html,body,[class*="css"]{font-family:'Inter',system-ui,sans-serif}
.stApp{background:var(--bg)}
header[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:1.6rem;max-width:1280px}
h1,h2,h3{font-family:'Fraunces',Georgia,serif!important;color:var(--ink);letter-spacing:-.01em}
[data-testid="stSidebar"]{background:linear-gradient(180deg,var(--ink) 0%,#0b1530 100%)}
[data-testid="stSidebar"] *{color:#e8ecf5}
[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.12)}
[data-testid="stSidebar"] [role="radiogroup"]{gap:.15rem}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:.55rem .8rem;border-radius:10px;width:100%;cursor:pointer}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:rgba(255,255,255,.07)}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:linear-gradient(90deg,var(--accent),#f77f00);}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) *{color:#fff!important;font-weight:600}
.st-key-nav label[data-testid="stRadioOption"]>div>div:first-child{display:none}
[data-testid="stSidebar"] .stButton>button,[data-testid="stSidebar"] .stDownloadButton>button{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.28);color:#fff}
[data-testid="stSidebar"] .stButton>button:hover,[data-testid="stSidebar"] .stDownloadButton>button:hover{border-color:var(--accent2);color:var(--accent2)}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]{background:rgba(255,255,255,.06);border:1px dashed rgba(255,255,255,.28)}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button{background:rgba(255,255,255,.12);color:#fff}
[data-testid="stSidebar"] input{color:#14213d!important}
.brand{font-family:'Fraunces',serif;font-size:1.45rem;font-weight:700;color:#fff;margin:.2rem 0 0}
.brand span{color:var(--accent2)}
.tag{font-size:.78rem;color:#a9b4cf;margin-bottom:.8rem}
.hero{background:linear-gradient(120deg,var(--ink) 0%,var(--ink2) 60%,#2b3f73 100%);border-radius:18px;padding:26px 30px;margin:0 0 20px;color:#fff;position:relative;overflow:hidden}
.hero:after{content:"";position:absolute;right:-60px;top:-60px;width:220px;height:220px;border-radius:50%;background:radial-gradient(circle,rgba(252,163,17,.35),transparent 70%)}
.hero h1{color:#fff!important;font-size:1.9rem;margin:0 0 4px}
.hero p{color:#c9d3ea;margin:0;max-width:780px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin:0 0 18px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}
.kpi .n{font-family:'Fraunces',serif;font-size:1.9rem;color:var(--ink);line-height:1}
.kpi .l{font-size:.78rem;color:var(--mute);margin-top:4px;text-transform:uppercase;letter-spacing:.05em}
.kpi.hot .n{color:#c2410c}.kpi.ok .n{color:var(--ok)}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:0 0 14px;box-shadow:0 1px 2px rgba(20,33,61,.04);transition:box-shadow .15s,transform .15s}
.card:hover{box-shadow:0 8px 24px rgba(20,33,61,.10);transform:translateY(-1px)}
.card .top{display:flex;justify-content:space-between;gap:10px;align-items:flex-start}
.card .name{font-weight:650;font-size:1.02rem;color:var(--ink)}
.card .sub{font-size:.8rem;color:var(--mute);margin-top:2px}
.badge{font-size:.72rem;font-weight:700;padding:3px 10px;border-radius:999px;white-space:nowrap}
.badge.hot{background:#fee2e2;color:#b91c1c}.badge.warm{background:#fef3c7;color:#92400e}.badge.cold{background:#e5e7eb;color:#475569}
.badge.now{background:#dcfce7;color:#166534}.badge.soon{background:#e0e7ff;color:#3730a3}.badge.plan{background:#ffedd5;color:#9a3412}.badge.new{background:#f3e8ff;color:#6b21a8}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 8px}
.chip{font-size:.78rem;padding:4px 10px;border-radius:999px;background:#f1efe8;color:var(--ink)!important;text-decoration:none!important;border:1px solid var(--line)}
a.chip:hover{background:var(--ink);color:#fff!important}
.chip.off{color:#9ca3af!important;background:#faf9f6;border-style:dashed}
.kv{font-size:.86rem;margin:5px 0;color:#2b3345}.kv b{color:var(--ink)}
.price{color:var(--ok);font-weight:600}
.muted{font-size:.78rem;color:var(--mute);margin-top:6px}
details{margin-top:8px;border-top:1px dashed var(--line);padding-top:8px}
summary{cursor:pointer;font-size:.84rem;font-weight:600;color:var(--accent)}
details .kv{margin-left:2px}
.say{background:#fff7ed;border-left:3px solid var(--accent);padding:8px 10px;border-radius:6px;font-size:.84rem;margin-top:6px}
.bar{height:6px;border-radius:99px;background:#ece8dd;overflow:hidden;margin:4px 0 8px}.bar i{display:block;height:100%;background:linear-gradient(90deg,var(--accent2),var(--accent))}
.lane{background:#efece4;border-radius:14px;padding:10px;min-height:80px}
.lane h4{margin:0 0 8px;font:600 .8rem 'Inter';text-transform:uppercase;letter-spacing:.06em;color:var(--mute)}
.mini{background:#fff;border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin-bottom:8px;font-size:.84rem}
.stButton>button[kind="primary"],.stDownloadButton>button[kind="primary"]{background:linear-gradient(90deg,var(--accent),#f77f00);border:0;color:#fff;border-radius:10px;font-weight:600}
.stButton>button,.stDownloadButton>button{border-radius:10px}
.stTabs [data-baseweb="tab-list"]{gap:6px}
.stTabs [aria-selected="true"]{color:var(--accent)!important}
footer{visibility:hidden}
"""


def inject(st):
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def hero(title: str, text: str) -> str:
    return f'<div class="hero"><h1>{e(title)}</h1><p>{e(text)}</p></div>'


def kpis(items) -> str:
    """items: (number, label, optional class)."""
    cells = "".join(f'<div class="kpi {e(c[2]) if len(c) > 2 else ""}"><div class="n">{e(str(c[0]))}</div><div class="l">{e(c[1])}</div></div>' for c in items)
    return f'<div class="kpis">{cells}</div>'


def _chip(label, href="", prefix=""):
    if not href:
        return f'<span class="chip off">{e(label)}</span>'
    return f'<a class="chip" href="{e(prefix + href, quote=True)}" target="_blank" rel="noopener noreferrer">{e(label)}</a>'


def prospect_card(p) -> str:
    s = p.socials
    chips = "".join([
        _chip(p.phone or "no phone", p.phone.replace(" ", "") if p.phone else "", "tel:"),
        _chip("Email", p.email, "mailto:") if p.email else _chip("no email found"),
        _chip("Website", p.website) if p.website else _chip("no website"),
        *(_chip(lbl, s[k]) for k, lbl in (("instagram", "Instagram"), ("facebook", "Facebook"), ("linkedin", "LinkedIn"),
                                          ("youtube", "YouTube"), ("x", "X"), ("whatsapp", "WhatsApp")) if k in s),
        "" if s else _chip("Find socials", p.find_socials_url) if p.find_socials_url else "",
        _chip("Map", p.maps_url) if p.maps_url else "",
    ])
    cls = p.fit.lower()
    moments = f'<div class="say"><b>Good moments to pitch</b><br>{e(p.moments).replace(chr(10), "<br>")}</div>' if p.moments else ""
    return f'''<div class="card"><div class="top"><div><div class="name">{e(p.name)}</div>
<div class="sub">{e(p.field_label)} · {e(p.city.split(",")[0])}</div></div><span class="badge {cls}">{e(p.fit)} · {p.score}</span></div>
<div class="chips">{chips}</div>
<div class="kv"><b>Pitch:</b> {e(p.service)} <span class="price">{e(p.price)}</span></div>
<div class="kv"><b>Marketing handled by:</b> {e(p.handler)}</div>
<div class="muted">{e(p.stats)}</div>
<details><summary>How to approach and how we benefit them</summary>
<div class="kv"><b>Ask for:</b> {e(p.who_to_ask)}</div>
<div class="kv"><b>Why they need us:</b> {e(p.why)}</div>
<div class="kv"><b>How we benefit them:</b> {e(p.benefit)}</div>
<div class="kv"><b>Best channel:</b> {e(p.channel)}. {e(p.approach)}</div>
<div class="say"><b>Opening line:</b> {e(p.opening)}</div>{moments}
<div class="muted">Why this score: {e("; ".join(p.reasons))}</div></details></div>'''


def idea_card(i) -> str:
    badge = '<span class="badge now">Timely now</span>' if i.timely else ""
    origin = f'<span class="badge {"plan" if i.origin == "Your plan" else "new"}">{e(i.origin)}</span>'
    steps = "".join(f"<li>{e(s)}</li>" for s in i.first_steps)
    note = f'<div class="muted">{e(i.note)}</div>' if i.note else ""
    return f'''<div class="card"><div class="top"><div class="name">{e(i.title)}</div><div>{badge} {origin}</div></div>
<div class="kv">{e(i.summary)}</div>
<div class="kv"><b>Impact</b> {i.impact}/5<div class="bar"><i style="width:{i.impact * 20}%"></i></div>
<b>Effort</b> {i.effort}/5<div class="bar"><i style="width:{i.effort * 20}%"></i></div></div>
<details><summary>First steps</summary><ul>{steps}</ul>{note}</details></div>'''


def event_card(h) -> str:
    status = "now" if h.status == "happening now" else "soon"
    ok = "Date confirmed" if h.verified else "Typical timing: confirm"
    return f'''<div class="card"><div class="top"><div class="name">{e(h.name)}</div><span class="badge {status}">{e(h.status)}</span></div>
<div class="sub">{e(h.when)} · reach out by {e(h.reach_out_by)}</div><div class="kv">{e(h.hook)}</div>
<div class="muted">{e(ok)}{" · Helps: " + e(", ".join(h.segments)) if getattr(h, "segments", ()) else ""}</div></div>'''


def match_card(m) -> str:
    return f'''<div class="card"><div class="top"><div class="name">{e(m.a)} &harr; {e(m.b)}</div><span class="badge now">score {m.score}</span></div>
<div class="kv"><b>Why it works:</b> {e(m.why)}</div><div class="kv"><b>Joint offer:</b> {e(m.offer)}</div>
<div class="muted">{e(m.karma_gain)}</div></div>'''


def lane(title: str, rows) -> str:
    cards = "".join(f'<div class="mini"><b>{e(r["name"])}</b><br><span class="muted">{e(r.get("next_action") or r.get("service") or "")}'
                    f'{" · due " + e(r["next_date"]) if r.get("next_date") else ""}</span></div>' for r in rows)
    return f'<div class="lane"><h4>{e(title)} · {len(rows)}</h4>{cards}</div>'
