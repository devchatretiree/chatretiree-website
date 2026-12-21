"""Fetch the official scam warnings for /scams-going-around/ (run daily by .github/workflows/scams-going-around.yml).

The ChatRetiree app collects warnings from the FTC, the FBI's IC3, the IRS, Social Security's Inspector
General and HHS-OIG, and writes a plain-words summary of each one ONCE, when it is collected. This reads
that same shared list from the app's public-alerts function. It makes no AI calls and sends nothing
about anyone. Every item is checked again here before it can reach the page:
  - the original must be an https page on that agency's own alert pages,
  - no text with a link, phone number or email address (only the official original is ever linked),
  - alerts that aren't about a scam (refunds, a company's fees) are left out,
  - fields are trimmed to the sizes the app allows.
If the fetch fails or comes back empty, the last good copy in data/scam-alerts.json is kept.
Usage: python3 tools/fetch_alerts.py   (exit 0 when the copy is current or unchanged, 1 when it failed)
"""
import json, pathlib, re, sys, urllib.request
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "scam-alerts.json"
FN = "https://rahhpabymieevpdliehz.supabase.co/functions/v1/public-alerts"

OFFICIAL = {
    "ftc": ("Federal Trade Commission", re.compile(r"^https://consumer\.ftc\.gov/consumer-alerts/\d{4}/\d{2}/[a-z0-9-]{3,200}$", re.I)),
    "ic3": ("FBI Internet Crime Complaint Center", re.compile(r"^https://www\.ic3\.gov/PSA/\d{4}/PSA\d{6}(-\d{1,2})?$", re.I)),
    "hhs_oig": ("U.S. Department of Health and Human Services, Office of Inspector General", re.compile(r"^https://oig\.hhs\.gov/fraud/consumer-alerts/[a-z0-9-]{3,200}/?$", re.I)),
    "ssa_oig": ("Social Security Administration, Office of the Inspector General", re.compile(r"^https://oig\.ssa\.gov/scam-alerts/\d{4}-\d{2}-\d{2}-[^/?#\s<>]{3,300}/?$", re.I)),
    "irs": ("Internal Revenue Service", re.compile(r"^https://www\.irs\.gov/newsroom/[a-z0-9-]{3,200}$", re.I)),
}
URLISH = re.compile(r"(https?://|www\.|\b[a-z0-9-]+\.(com|gov|org|net|us|info|io|co)\b)", re.I)
PHONE = re.compile(r"(\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}|\b1-?8\d\d-?[A-Z0-9-]{7,}\b")
EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[a-z]{2,}", re.I)
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Official alerts that aren't about a scam (refunds, a company's fees, taking images down). Same rule as
# notAScamTitle() in the app's shared/alerts.ts: a title that names a scam, impostor or fake always stays.
NOT_A_SCAM = re.compile(r"\bmay be eligible\b|\beligible (?:for|to)\b|\b(?:receive|get|claim) (?:your )?(?:money|refunds?|payments?)\b|\brefund checks?\b|\bhidden fees?\b|\bjunk fees?\b|\bcharged (?:renters|customers|consumers|people|shoppers)\b|\b(?:intimate|explicit) images?\b|\bsettlement\b|^ftc (?:says|sues|sued|sends|sent|takes action)\b", re.I)
NAMES_A_SCAM = re.compile(r"\bscam|\bimpost[eo]r|\bimpersonat|\bpretend|\bphish|\bfake\b|\bfraud|\bsextortion\b", re.I)

def clean(s, most):
    if not isinstance(s, str):
        return None
    s = re.sub(r"\s+", " ", s).strip()
    if not s or len(s) > most or URLISH.search(s) or PHONE.search(s) or EMAIL.search(s) or "<" in s or ">" in s:
        return None
    return s

def check(a):
    if not isinstance(a, dict) or a.get("source") not in OFFICIAL:
        return None
    publisher, pattern = OFFICIAL[a["source"]]
    url = a.get("url")
    if not isinstance(url, str) or not pattern.match(url):
        return None
    title, summary = clean(a.get("title"), 300), clean(a.get("summary"), 700)
    day = a.get("publishedOn")
    if title and NOT_A_SCAM.search(title) and not NAMES_A_SCAM.search(title):
        return None
    if not title or not summary or not isinstance(day, str) or not DATE.match(day):
        return None
    lst = lambda k, n: [t for t in (clean(x, 200) for x in (a.get(k) or [])[:n] if isinstance(a.get(k), list)) if t]
    return {"source": a["source"], "publisher": publisher, "url": url, "title": title, "publishedOn": day,
            "about": clean(a.get("about"), 100), "summary": summary, "signs": lst("signs", 5), "tips": lst("tips", 5),
            "categories": lst("categories", 3)}

def main():
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"alerts": []}
    try:
        req = urllib.request.Request(FN, headers={"accept": "application/json", "user-agent": "chatretiree-website-build"})
        with urllib.request.urlopen(req, timeout=30) as r:
            got = json.loads(r.read(2_000_000).decode("utf-8"))
    except Exception as e:  # network, HTTP or JSON error: keep the last good copy
        print(f"Could not read the warnings ({type(e).__name__}); keeping the last copy.")
        return 1
    alerts, seen = [], set()
    for a in got.get("alerts", []) if isinstance(got, dict) else []:
        c = check(a)
        if c and c["url"] not in seen:
            seen.add(c["url"]); alerts.append(c)
    alerts.sort(key=lambda a: a["publishedOn"], reverse=True)
    if not alerts:
        print("The list came back empty; keeping the last copy.")
        return 1
    if alerts == old.get("alerts"):
        print(f"No change ({len(alerts)} warnings).")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"updated": date.today().isoformat(), "alerts": alerts}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Updated: {len(alerts)} warnings.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
