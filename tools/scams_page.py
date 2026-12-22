"""The "Scams going around" page (/scams-going-around/), built from data/scam-alerts.json.

Kevin, 2026-12-21: a public page with the official scam warnings the app already collects, updated
automatically every day. The rules are the app's: each warning is a plain-words summary written once
when the app collected it (no new AI calls here), a link to the official original, no agency logos,
no phone numbers or other links, and nothing that suggests an agency approves of us.
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "scam-alerts.json"
SLUG = "scams-going-around"

# Short names for the line above each warning, as the app shows them.
SHORT = {"ftc": "FTC", "ic3": "FBI", "irs": "IRS", "ssa_oig": "Social Security OIG", "hhs_oig": "HHS-OIG (Medicare fraud)"}
# "Read the full warning from ..."
FROM = {"ftc": "the Federal Trade Commission", "ic3": "the FBI’s Internet Crime Complaint Center", "irs": "the IRS",
        "ssa_oig": "Social Security’s Office of the Inspector General", "hhs_oig": "the HHS Office of Inspector General"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

e = lambda s: html.escape(s or "", quote=True)

def nice_date(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{MONTHS[m - 1]} {d}, {y}"

def _data():
    return json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}

def load():
    return _data().get("alerts", [])

def _anchor(a, used):
    base = re.sub(r"[^a-z0-9]+", "-", (a.get("about") or a["title"]).lower()).strip("-")[:60] or "warning"
    out, n = base, 2
    while out in used:
        out, n = f"{base}-{n}", n + 1
    used.add(out)
    return out

def card(a, anchor, I):
    heading = a.get("about") or a["title"]
    official = f'<p class="sg-official">Official title: “{e(a["title"])}”</p>' if a.get("about") and a["about"] != a["title"] else ""
    signs = "".join(f"<li>{e(t)}</li>" for t in a.get("signs", []))
    tips = "".join(f"<li>{e(t)}</li>" for t in a.get("tips", []))
    more = ""
    if signs or tips:
        parts = (f'<h3>What to watch for</h3><ul>{signs}</ul>' if signs else "") + (f'<h3>What to do</h3><ul>{tips}</ul>' if tips else "")
        more = f'<details class="sg-more"><summary>What to watch for and what to do</summary><div class="sg-more-in">{parts}</div></details>'
    return f'''<article class="sg-card" id="{anchor}" aria-labelledby="{anchor}-h">
  <p class="sg-meta">{e(SHORT.get(a["source"], a["publisher"]))} · <time datetime="{e(a["publishedOn"])}">{nice_date(a["publishedOn"])}</time></p>
  <h2 id="{anchor}-h">{e(heading)}</h2>
  {official}
  <p class="sg-sum">{e(a["summary"])}</p>
  {more}
  <a class="h-link sg-orig" href="{e(a["url"])}" rel="noopener">Read the full warning from {FROM.get(a["source"], e(a["publisher"]))}{I["arrow"]}</a>
</article>'''

def body(I):
    alerts = load()
    updated = _data().get("updated")
    used = set()
    cards = "".join(card(a, _anchor(a, used), I) for a in alerts)
    if not cards:
        cards = '<div class="sg-card"><h2>The latest warnings are on their way.</h2><p class="sg-sum">This page fills in from official warnings each day. Please check back soon.</p></div>'
    count = f"{len(alerts)} warning{'s' if len(alerts) != 1 else ''} from the last 90 days" if alerts else "Updated every day"
    return f'''
<section class="a-hero" aria-labelledby="sg-h">
  <div class="wrap">
    <p class="h-eyebrow">Scams Going Around</p>
    <h1 id="sg-h">What scammers are trying right now.</h1>
    <p class="a-lead">The latest official scam warnings from the FTC, the FBI, the IRS, Social Security and Medicare’s fraud investigators, put in plain words. Each one links to the original.</p>
    <p class="sg-updated">{f"Updated {nice_date(updated)} · " if updated else ""}{count}</p>
  </div>
</section>
<section class="a-sec a-tint" aria-label="Official scam warnings">
  <div class="wrap sg-layout">
    <div class="sg-list">{cards}</div>
    <aside class="sg-side" aria-label="If you got a message like this">
      <div class="c-card sg-help">
        <h2>Got a message like one of these?</h2>
        <p>ChatRetiree can look at a text, email or call with you before you act, and tell you what to do next.</p>
        <a class="btn btn-primary" href="../#join">Ask to join the beta{I["arrow"]}</a>
      </div>
      <div class="c-card sg-help">
        <h2>Already paid or shared something?</h2>
        <p>It happens to careful people every day. Acting quickly helps.</p>
        <a class="h-link" href="../guides/what-to-do-after-a-scam/">What to do after a scam{I["arrow"]}</a>
      </div>
      <p class="g-note">These are short summaries of public warnings from U.S. government agencies, written with help from AI and checked against each original. Read the original for full details. ChatRetiree is an independent service, not part of or approved by any government agency.</p>
    </aside>
  </div>
</section>'''

def schema(SITE):
    url = f"{SITE}{SLUG}/"
    items = [{"@type": "ListItem", "position": i + 1, "name": a.get("about") or a["title"], "url": a["url"]} for i, a in enumerate(load()[:30])]
    out = [{"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
        {"@type": "ListItem", "position": 2, "name": "Scams Going Around", "item": url}]}]
    if items:
        out.append({"@type": "ItemList", "@id": url + "#warnings", "name": "Official scam warnings from the last 90 days", "itemListOrder": "https://schema.org/ItemListOrderDescending", "itemListElement": items})
    return out
