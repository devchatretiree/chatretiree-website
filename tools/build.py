"""Builds the site's pages from one shared header and footer.
The finished .html files are committed, so the site needs no build step to be hosted.
Run: python3 tools/build.py  (from the repository folder)"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import scams_page

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Bump when site.css or a script changes, so browsers fetch the new copy.
VERSION = "79"

def ico(body, fill=False):
    if fill:
        return f'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false">{body}</svg>'
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" focusable="false">{body}</svg>')

# The porch light mark (app, 2026-11-27): a speech bubble made of warm light on a sky split between day and night.
# Gradients live once per page in SPRITE, so every copy of the mark can share them.
LOGO = ('<svg viewBox="0 0 120 120" aria-hidden="true" focusable="false"><clipPath id="crClip"><rect width="120" height="120" rx="28"/></clipPath>'
        '<g clip-path="url(#crClip)"><rect width="120" height="120" fill="url(#crDusk)"/><path d="M0 0H120L0 120z" fill="url(#crDay)"/></g>'
        '<g transform="translate(-10.29 -6.31) scale(1.1778)"><path d="M60 26a30 30 0 1 1-13.8 56.6L29.5 86.5l4.6-14.6A30 30 0 0 1 60 26z" fill="url(#crGlow)"/><path d="M48 70V54a12 12 0 0 1 24 0v16z" fill="#FFF8EA" stroke="#D29B66" stroke-width="2.6" stroke-linejoin="round"/><path d="M60 42v28M48 57h24" stroke="#D29B66" stroke-width="2.6"/></g></svg>')
# The light on its own, with its arched window (app PR 86: "we are always home for them"), for the hero.
GLOW = ('<svg viewBox="16 20 90 76" aria-hidden="true" focusable="false">'
        '<path d="M60 26a30 30 0 1 1-13.8 56.6L29.5 86.5l4.6-14.6A30 30 0 0 1 60 26z" fill="url(#crGlow)"/>'
        '<path d="M48 70V54a12 12 0 0 1 24 0v16z" fill="#FFF8EA" stroke="#D29B66" stroke-width="2.6" stroke-linejoin="round"/>'
        '<path d="M60 42v28M48 57h24" stroke="#D29B66" stroke-width="2.6"/></svg>')
SPRITE = ('<svg class="sprite" width="0" height="0" aria-hidden="true" focusable="false"><defs>'
          '<radialGradient id="crGlow" cx="45%" cy="40%" r="60%"><stop offset="0" stop-color="#FFF6DF"/><stop offset=".45" stop-color="#FFD58A"/><stop offset="1" stop-color="#F09A3E"/></radialGradient>'
          '<radialGradient id="crTopic" cx="45%" cy="35%" r="70%"><stop offset="0" stop-color="#FFD27E"/><stop offset=".45" stop-color="#F5A23F"/><stop offset="1" stop-color="#D9711F"/></radialGradient>'
          '<linearGradient id="crDusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B2147"/><stop offset=".55" stop-color="#3A3566"/><stop offset=".85" stop-color="#7A4F72"/><stop offset="1" stop-color="#B9746C"/></linearGradient>'
          '<linearGradient id="crDay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8DB8E2"/><stop offset=".6" stop-color="#C3DAEC"/><stop offset="1" stop-color="#F7DCC4"/></linearGradient>'
          '<radialGradient id="crHalo" cx="50%" cy="50%" r="50%"><stop offset=".3" stop-color="#FFC56E" stop-opacity=".55"/><stop offset="1" stop-color="#FFC56E" stop-opacity="0"/></radialGradient>'
          '<linearGradient id="crPuff" x1="0" y1="0" x2="0" y2="1"><stop offset=".35" stop-color="#FFFFFF"/><stop offset="1" stop-color="#E3EAF4"/></linearGradient>'
          '</defs></svg>')

def cloud(shape):
    puffs = [[(42,50,20),(72,36,28),(106,40,24),(132,53,16)],[(38,54,16),(62,44,22),(96,30,30),(132,50,18)],[(44,46,24),(80,40,22),(108,50,18),(134,56,13)]][shape]
    c = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#crPuff)"/>' for x, y, r in puffs)
    return (f'<svg viewBox="0 0 160 80" aria-hidden="true" focusable="false"><ellipse cx="84" cy="74" rx="62" ry="5" fill="#B7C6DA" fill-opacity=".18"/>{c}'
            f'<rect x="24" y="48" width="124" height="24" rx="12" fill="url(#crPuff)"/><circle cx="{puffs[1][0]-8}" cy="{puffs[1][1]-8}" r="9" fill="#fff" fill-opacity=".7"/></svg>')

# A sky that follows the visitor's own clock (set by site.js): sun or moon on a low arc, drifting clouds by day, stars at night.
SKY = ('<div class="sky" aria-hidden="true"><div class="sky-stars"></div><div class="sky-body"><span class="sky-sun"></span>'
       '<svg class="sky-moon" viewBox="0 0 40 40"><circle cx="20" cy="20" r="16" class="moon-dark"/><path class="moon-lit" d="M20 4a16 16 0 1 1 0 32a16 16 0 1 1 0-32z"/></svg></div>'
       f'<span class="cloud c1">{cloud(0)}</span><span class="cloud c2">{cloud(1)}</span><span class="cloud c3">{cloud(2)}</span></div>')

# The app's topic icons (src/ui/sky.tsx TopicGlyph): warm glow on soft glass, one family with the porch light.
# Scams, Medicare and Social Security are the app's own drawings; the others are drawn the same way.
def glyph(body, fit="", label=""):
    return (f'<svg viewBox="0 0 120 120" aria-hidden="true" focusable="false"><g transform="{fit}">{body}</g></svg>')
_F='fill="url(#crGlow)"'; _D='#A8581C'
G = {
  "scams": glyph(f'<path d="M30 28h46a10 10 0 0 1 10 10v22a10 10 0 0 1-10 10H48l-12 10v-10h-6a10 10 0 0 1-10-10V38a10 10 0 0 1 10-10z" {_F}/>'
                 f'<rect x="32" y="40" width="30" height="5" rx="2.5" fill="{_D}" fill-opacity=".45"/><rect x="32" y="51" width="20" height="5" rx="2.5" fill="{_D}" fill-opacity=".45"/>'
                 '<circle cx="78" cy="72" r="16" fill="#FFF6DF" fill-opacity=".25" stroke="url(#crGlow)" stroke-width="7"/><path d="M90 84l11 11" stroke="#F4B060" stroke-width="9" stroke-linecap="round"/>',
                 "translate(60 60) scale(1.04) translate(-61 -63)"),
  "medicare": glyph(f'<path d="M60 96C31 77 21 61 21 46.5A19 19 0 0 1 60 38a19 19 0 0 1 39 8.5C99 61 89 77 60 96z" {_F}/>'
                 f'<rect x="54.5" y="47" width="11" height="30" rx="4" fill="{_D}" fill-opacity=".7"/><rect x="45" y="56.5" width="30" height="11" rx="4" fill="{_D}" fill-opacity=".7"/>',
                 "translate(60 60) scale(1.0) translate(-60 -61.5)"),
  "ss": glyph(f'<rect x="20" y="32" width="80" height="56" rx="12" {_F}/>'
                 f'<rect x="30" y="47" width="30" height="5.5" rx="2.75" fill="{_D}" fill-opacity=".5"/><rect x="30" y="60" width="20" height="5.5" rx="2.75" fill="{_D}" fill-opacity=".5"/><rect x="30" y="72" width="36" height="5.5" rx="2.75" fill="{_D}" fill-opacity=".3"/>'
                 f'<circle cx="80" cy="59" r="10" fill="{_D}" fill-opacity=".75"/><path d="M75.5 59l3 3 5.5-6" stroke="#FFF6DF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
                 "translate(60 60) scale(1.04) translate(-60 -60)"),
  "light": glyph('<path d="M60 26a30 30 0 1 1-13.8 56.6L29.5 86.5l4.6-14.6A30 30 0 0 1 60 26z" fill="url(#crGlow)"/><path d="M48 70V54a12 12 0 0 1 24 0v16z" fill="#FFF8EA" stroke="#D29B66" stroke-width="2.6" stroke-linejoin="round"/><path d="M60 42v28M48 57h24" stroke="#D29B66" stroke-width="2.6"/>',
                 "translate(60 60) scale(1.35) translate(-58 -57)"),
  "alerts": glyph(f'<path d="M60 20a6 6 0 0 1 6 6v3.5A26 26 0 0 1 86 55v15l9 11a3 3 0 0 1-2.3 5H27.3a3 3 0 0 1-2.3-5l9-11V55a26 26 0 0 1 20-25.5V26a6 6 0 0 1 6-6z" {_F}/>'
                 f'<path d="M50 92a10 10 0 0 0 20 0z" fill="{_D}" fill-opacity=".7"/><rect x="56" y="44" width="8" height="20" rx="4" fill="{_D}" fill-opacity=".6"/><circle cx="60" cy="73" r="4.5" fill="{_D}" fill-opacity=".6"/>',
                 "translate(60 60) scale(1.0) translate(-60 -58)"),
  "help": glyph('<circle cx="60" cy="60" r="44" fill="none" stroke="#C97A3A" stroke-width="2.5" stroke-dasharray="20 14" stroke-dashoffset="-3" stroke-linecap="round" opacity=".8"/>'
                 '<circle cx="60" cy="60" r="29" fill="none" stroke="url(#crGlow)" stroke-width="20"/>'
                 '<circle cx="60" cy="60" r="29" fill="none" stroke="#FFFFFF" stroke-width="20" stroke-dasharray="17.8 27.75" stroke-dashoffset="8.9" transform="rotate(45 60 60)"/>'
                 '<circle cx="60" cy="60" r="39" fill="none" stroke="#A8581C" stroke-opacity=".45" stroke-width="2"/><circle cx="60" cy="60" r="19" fill="none" stroke="#A8581C" stroke-opacity=".45" stroke-width="2"/>',
                 "translate(60 60) scale(1.08) translate(-60 -60)"),
  "trusted": glyph(f'<circle cx="45" cy="42" r="14" {_F}/><path d="M19 88a26 26 0 0 1 52 0v2a4 4 0 0 1-4 4H23a4 4 0 0 1-4-4z" {_F}/>'
                 f'<circle cx="80" cy="47" r="11" {_F} fill-opacity=".85"/><path d="M76 94h22a4 4 0 0 0 4-4v-1a22 22 0 0 0-30-20.5A31 31 0 0 1 77 88z" {_F} fill-opacity=".85"/>',
                 "translate(60 60) scale(1.0) translate(-60 -64)"),
}

I = {
  "check": ico('<path d="M12 3a8.5 8.5 0 1 1-4.2 15.9L3.5 20.5l1.4-4.1A8.5 8.5 0 0 1 12 3z"/><path d="M9.8 9.6a2.3 2.3 0 1 1 3.2 2.1c-.7.3-1 .8-1 1.5v.3"/><path d="M12 16.3h.01"/>'),
  "medicare": ico('<path d="M12 3a8.5 8.5 0 1 1-4.2 15.9L3.5 20.5l1.4-4.1A8.5 8.5 0 0 1 12 3z"/><path d="M12 15.2s-3.6-2.1-3.6-4.6a1.9 1.9 0 0 1 3.6-.9 1.9 1.9 0 0 1 3.6.9c0 2.5-3.6 4.6-3.6 4.6z"/>'),
  "alerts": ico('<path fill-rule="evenodd" d="M12 2.6c4.5 0 7.8 3.3 7.8 8v3.8c0 4-3.5 6.9-7.8 6.9s-7.8-2.9-7.8-6.9v-3.8c0-4.7 3.3-8 7.8-8z M7.4 8.4h9.2a2.1 2.1 0 0 1 0 4.2H7.4a2.1 2.1 0 0 1 0-4.2z M12 14.8c1.6 0 2.7.8 2.7 1.8s-1.1 1.8-2.7 1.8-2.7-.8-2.7-1.8 1.1-1.8 2.7-1.8z"/><circle cx="9" cy="10.5" r="1.2"/><circle cx="15" cy="10.5" r="1.2"/>', fill=True),
  "trusted": ico('<circle cx="9" cy="8" r="3"/><path d="M3.5 19.5a5.5 5.5 0 0 1 11 0"/><circle cx="16.5" cy="9" r="2.5"/><path d="M15.5 14.2a4.5 4.5 0 0 1 5.5 4.3"/>'),
  "lifering": ico('<circle cx="12" cy="12" r="9.5"/><circle cx="12" cy="12" r="4"/><path d="m4.9 4.9 4.3 4.3M14.8 14.8l4.3 4.3M14.8 9.2l4.3-4.3M4.9 19.1l4.3-4.3"/>'),
  "send": ico('<path d="M21 3 10 14"/><path d="M21 3l-7 18-4-7-7-4z"/>'),
  "tick": ico('<circle cx="12" cy="12" r="9.5"/><path d="m8 12.5 2.8 2.8L16.5 9.5"/>'),
  "mail": ico('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>'),
  "phone": ico('<rect x="6" y="2" width="12" height="20" rx="2.5"/><path d="M11 18.5h2"/>'),
  "heart": ico('<path d="M12 20s-7.5-4.4-7.5-10A4.2 4.2 0 0 1 12 7.6 4.2 4.2 0 0 1 19.5 10c0 5.6-7.5 10-7.5 10z"/>'),
  "paste": ico('<rect x="5" y="4" width="14" height="17" rx="2"/><rect x="9" y="2" width="6" height="4" rx="1"/><path d="M9 11h6M9 15h4"/>'),
  "menu": '<svg class="i-menu" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
  "close": '<svg class="i-close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  "book": ico('<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/><path d="M8.5 7.5h7"/>'),
  "arrow": ico('<path d="M5 12h14M13 6l6 6-6 6"/>'),
  "back": ico('<path d="M19 12H5M11 6l-6 6 6 6"/>'),
  "info": ico('<circle cx="12" cy="12" r="9.5"/><path d="M12 11v5M12 7.5h.01"/>'),
  "warn": ico('<path d="M10.3 3.9 2.4 18a2 2 0 0 0 1.7 3h15.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>'),
  "question": ico('<circle cx="12" cy="12" r="9.5"/><path d="M9.6 9.4a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1.1.9-1.1 1.6v.3"/><path d="M12 16.8h.01"/>'),
  "handshake": ico('<path d="m11 17 2 2a1.4 1.4 0 0 0 2-2"/><path d="m14 14 2.5 2.5a1.4 1.4 0 0 0 2-2l-3.9-3.9a2 2 0 0 0-2.8 0l-.9.9a1.4 1.4 0 0 1-2-2l2.8-2.8a3.5 3.5 0 0 1 4.3-.5l.6.4a2 2 0 0 0 1.4.3L21 6.5"/><path d="m21 5.5 1 9-2 1"/><path d="M3 5.5l-1 9 6.5 6.5a1.4 1.4 0 0 0 2-2"/><path d="M3 6.5h7"/>'),
  "lock": ico('<rect x="4.5" y="10.5" width="15" height="10" rx="2.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>'),
  "eyeoff": ico('<path d="M3 3l18 18"/><path d="M10.6 5.1A9.8 9.8 0 0 1 12 5c5 0 8.5 4.5 9.5 7-.4 1-1.2 2.3-2.4 3.5M6.3 6.3C4.4 7.6 3 9.6 2.5 12c1 2.5 4.5 7 9.5 7 1.7 0 3.2-.5 4.5-1.2"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>'),
  "noad": ico('<circle cx="12" cy="12" r="9.5"/><path d="M5.3 5.3l13.4 13.4"/>'),
  "link": ico('<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/>'),
  "trash": ico('<path d="M4 7h16M9.5 7V4.5h5V7M6.5 7l1 13h9l1-13"/>'),
  "moon": '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>',
  "sun": '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
}

# Where the site lives. Search engines and AI answer engines use this for canonical links, the sitemap and social cards.
# When the chatretiree.com CNAME is added, change this one line to "https://chatretiree.com/" and rebuild.
SITE = "https://chatretiree.com/"
# Where people join and sign in to the app (its web version). When every spot is taken it offers a waiting list. Change this one line when the app moves to its own address (for example app.chatretiree.com).
APP_SIGN_IN = "https://app.chatretiree.com/sign-in"
# The Menu button in the top bar (Kevin 2026-12-21: "There isn't a menu on the site").
# (link, label, key). Keep it short: big rows, one tap each. A new main page gets one line here, in this order:
# Home, Guides, Scams going around, Partner with us, About us, Questions and answers, then Sign in and
# Get the app at the bottom (they're added in page()).
# Kevin 2026-12-22: anyone can join the beta in the web app while there are open spots, then there's a waiting
# list in the app. "Join the beta" is second in the menu and goes to the card on Home (#join). The Get the app page stays "coming soon" until the store apps are out.
# Kevin 2026-12-21: until the store apps are out, the big top-bar button is Sign in (for invited testers) and
# "Get the app" (the coming-soon page) moves into the menu. When the apps are in the stores, set this to True
# and rebuild: Get the app goes back to the big button and Sign in becomes a plain link beside it again.
STORE_APPS_LIVE = False
MENU = [
    ("", "Home", "home"),
    ("guides/", "Guides", "guides"),
    ("scams-going-around/", "Scams going around", "scams-going-around"),
    ("organizations/", "Partner with us", "organizations"),
    ("about/", "About us", "about"),
    ("faq/", "Questions and answers", "faq"),
    ("contact/", "Contact us", "contact"),
]
PAGES = []  # (path, title, description), filled by page() for sitemap.xml and llms.txt

def ld(obj):
    """One schema.org JSON-LD block. Escapes "</" so text can never close the script tag."""
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + '</script>'

ORG = {"@type": "Organization", "@id": SITE + "#org", "name": "ChatRetiree", "alternateName": "Chat Retiree", "legalName": "ChatRetiree LLC", "url": SITE,
       "logo": SITE + "assets/icon.png", "slogan": "Always home. Always here to help.",
       "description": "ChatRetiree is an independent app that helps retirees check a text, email or call before they act, and get plain-language answers about Medicare, Social Security and other benefits from official government sources.",
       "areaServed": {"@type": "Country", "name": "United States"}}

def page(path, title, description, body, current="", schema=None):
    depth = 0 if path in ("", "404") else path.count("/") + 1
    up = "/" if path == "404" else "../" * depth
    def nav(href, label, key, cls=""):
        cur = ' aria-current="page"' if key == current else ""
        c = f' class="{cls}"' if cls else ""
        return f'<a href="{up}{href}"{cur}{c}>{label}</a>'
    menu_items = "\n      ".join(
        f'<li><a href="{up or './'}"{' aria-current="page"' if path=="" else ""}>{label}{I["arrow"]}</a></li>' if href == "" else
        f'<li><a href="{up}{href}"{' aria-current="page"' if key == current else ""}>{label}{I["arrow"]}</a></li>'
        for href, label, key in MENU)
    app_cur = ' aria-current="page"' if current == "app" else ""
    if STORE_APPS_LIVE:
        bar_buttons = (f'<a class="nav-signin" href="{APP_SIGN_IN}" rel="nofollow">Sign in</a>\n'
                       f'    <a class="get-app" href="{up}app/"{app_cur}>Get the app</a>')
        menu_last = f'<li class="menu-signin"><a href="{APP_SIGN_IN}" rel="nofollow">Sign in{I["arrow"]}</a></li>'
    else:
        bar_buttons = f'<a class="get-app" href="{APP_SIGN_IN}" rel="nofollow">Sign in</a>'
        menu_last = f'<li><a href="{up}app/"{app_cur}>Get the app{I["arrow"]}</a></li>'
    # Kevin 2026-12-21: Sign in also goes first in the menu, so it's easy to find there too.
    menu_first = "" if STORE_APPS_LIVE else f'<li class="menu-first"><a href="{APP_SIGN_IN}" rel="nofollow">Sign in{I["arrow"]}</a></li>\n      <li><a href="{up}#join">Join the beta{I["arrow"]}</a></li>\n      '
    extra_head = f'<script src="{up}assets/examples.js?v={VERSION}"></script>' if path.startswith("examples/") else ""
    full_title = title if title.startswith("ChatRetiree") else f"{title} · ChatRetiree"
    url = SITE if path == "" else f"{SITE}{path}/"
    if path != "404":
        PAGES.append((path, full_title, description))
    head_seo = ('<meta name="robots" content="noindex">' if path == "404" else
                f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">')
    graph = [ORG, {"@type": "WebPage", "@id": url + "#page", "url": url, "name": full_title, "description": description,
                   "inLanguage": "en-US", "isPartOf": {"@id": SITE + "#site"}, "publisher": {"@id": SITE + "#org"}}]
    if path == "":
        graph.append({"@type": "WebSite", "@id": SITE + "#site", "url": SITE, "name": "ChatRetiree", "alternateName": ["Chat Retiree", "chatretiree.com"], "inLanguage": "en-US", "publisher": {"@id": SITE + "#org"}})
    graph += schema or []
    json_ld = "" if path == "404" else ld({"@context": "https://schema.org", "@graph": graph})
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{description}">
<meta name="theme-color" content="#F7F1E9">
{head_seo}
<meta property="og:type" content="website">
<meta property="og:site_name" content="ChatRetiree">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{SITE}assets/social-card.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="The ChatRetiree logo with the words: Always home. Always here to help.">
<meta name="twitter:card" content="summary_large_image">
{json_ld}
<link rel="icon" href="{up}assets/favicon.png?v={VERSION}" type="image/png">
<link rel="apple-touch-icon" href="{up}assets/icon.png?v={VERSION}">
<link rel="preload" href="{up}assets/fonts/Inter_400Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{up}assets/fonts/Inter_700Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{up}assets/fonts/Newsreader_400Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/site.css?v={VERSION}">
<script src="{up}assets/site.js?v={VERSION}"></script>
{extra_head}
</head>
<body>
{SPRITE}
<a class="skip" href="#main">Skip to main content</a>
<header class="top"><div class="wrap">
  <a class="brand" href="{up or './'}" aria-label="ChatRetiree home">{LOGO}<span><b>Chat</b>Retiree</span></a>
  <nav class="nav" aria-label="Main">
    <a class="nav-home" href="{up or './'}"{' aria-current="page"' if path=="" else ""}>Home</a>
    {nav("guides/", "Guides", "guides", "hide-sm")}
    {nav("about/", "About", "about", "hide-sm")}
    {bar_buttons}
    <button class="theme" type="button" hidden aria-label="Switch to dark" aria-pressed="false">{I["moon"]}{I["sun"]}</button>
    <button class="menu-btn" type="button" hidden aria-expanded="false" aria-controls="site-menu">{I["menu"]}{I["close"]}<span>Menu</span></button>
  </nav>
  <div class="menu" id="site-menu" hidden>
    <nav aria-label="Menu"><ul>
      {menu_first}{menu_items}
      {menu_last}
    </ul></nav>
  </div>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">
  <div>
    <a class="brand" href="{up or './'}" aria-label="ChatRetiree home">{LOGO}<span><b>Chat</b>Retiree</span></a>
    <p class="tag">Always home. Always here to help.</p>
  </div>
  <nav aria-label="Footer">
    <a href="{up or './'}">Home</a>
    {nav("about/", "About us", "about")}
    {nav("privacy/", "Privacy policy", "privacy")}
    {nav("terms/", "Terms of Use", "terms")}
    {nav("scams-going-around/", "Scams going around", "scams-going-around")}
    {nav("guides/", "Guides", "guides")}
    {nav("faq/", "Questions and answers", "faq")}
    {nav("organizations/", "Partner with us", "organizations")}
    {nav("contact/", "Contact us", "contact")}
  </nav>
  <small>ChatRetiree is an independent service, not part of or approved by Medicare, Social Security, the VA, the IRS or any other government agency. Our answers are made with help from AI and can be wrong. What we share is general information, not legal, medical, tax or financial advice.</small>
  <small>© 2026 ChatRetiree LLC. This website uses no cookies. Visits are counted anonymously.</small>
</div></footer>
<!-- Cloudflare Web Analytics: anonymous visit counts, no cookies, nothing tied to a person -->
<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "044ed971503f4b32bd97abc5717d70fb"}}'></script>
</body>
</html>
'''
    out = ROOT / path / "index.html" if path else ROOT / "index.html"
    if path == "404":
        out = ROOT / "404.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")

# ---------- Example pages: made-up inputs, the app's own answers ----------
# Scam-check answers below are the app's check engine output (shared/assess.ts in chatretiree-app)
# for its own sample messages. Medicare and scam-question answers are real answers the system gave
# to made-up questions on November 25, 2026. Never write new "answers" by hand.

LEVELS = {
  "strong": ("lv-strong", I["warn"], "This has the signs of a scam", "We looked at everything"),
  "verify": ("lv-verify", I["question"], "Check with them before you do anything", "We looked at everything"),
}

def ul(items, tag="ul"):
    return f"<{tag}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{tag}>"

def verdict(level, summary):
    cls, icon, title, status = LEVELS[level]
    return (f'<div class="verdict {cls}"><div class="top"><span class="badge">{icon}</span><h3>{title}</h3></div>'
            f'<p>{summary}</p><span class="status">{status}</span></div>')

def panel(title, inner, cls=""):
    return f'<div class="panel {cls}"><h4>{title}</h4>{inner}</div>'

def reply(inner):
    return f'<div class="reply"><p class="who">{LOGO}ChatRetiree</p>{inner}</div>'

def example(eid, chip, label, shown, button, answer, thinking="Looking at it with you…"):
    return f"""
<article class="ex" id="{eid}" data-chip="{chip}">
  <h2 class="ex-h">{chip}</h2>
  <div class="stage">
    <p class="who-label">{label}</p>
    {shown}
    <button class="btn btn-primary go" type="button">{button}</button>
    <p class="thinking" aria-hidden="true"><span class="dots"><i></i><i></i><i></i></span>{thinking}</p>
    <div class="answer" tabindex="-1">
      {answer}
    </div>
  </div>
</article>"""

NOTE = f'<p class="ex-note">{I["info"]}<span>These are sample screens from the ChatRetiree app, using sample messages and questions.</span></p>'

def ex_page(slug, title, lead, chips_title, examples, current):
    others = [x for x in EX_LINKS if x[0] != current]
    nxt = "".join(f'<a href="../{s}/">{f"<span class=\"icon gl\">{G[{'check':'scams','alerts':'alerts','medicare':'medicare','trusted':'trusted'}[i]]}</span>"}{n}</a>' for s, n, i, t in others)
    return f"""
<div class="ex-page">
  <a class="back" href="../../#help">{I["back"]}All the ways we help</a>
  <h1>{title}</h1>
  <p class="lead">{lead}</p>
  {NOTE}
  <div class="pick">
    <h2>{chips_title}</h2>
    {f'<div class="chips" role="group" aria-label="{chips_title}"></div>' if len(examples) > 1 else ""}
    <div class="examples" aria-live="polite">
      {"".join(examples)}
    </div>
  </div>
  <div class="next-ex">
    <h2>See more of what <span class="wm"><b>Chat</b>Retiree</span> can do</h2>
    <div class="next-list">{nxt}</div>
  </div>
</div>"""

EX_LINKS = [
  ("check", "Check a message", "check", "t-teal"),
  ("medicare", "Medicare questions", "medicare", "t-blue"),
  ("scams", "Scams going around", "alerts", "t-clay"),
  ("trusted", "Ask someone you trust", "trusted", "t-sage"),
]

WHATS_NEXT = "What we’d do next"
WHY = "Why we think so"

APP_H = {'ask': 844, 'bank': 2187, 'bank-answer': 1839, 'call-answer': 1845, 'doctor-answer': 815, 'help': 844, 'home': 844, 'home-night': 844, 'link-answer': 1713, 'medicare-dental': 844, 'medicare-hearing': 844, 'medicare-signup': 844, 'package-answer': 1773, 'protect': 844, 'scam-bail': 844, 'scam-giftcards': 844, 'scam-haggle': 844, 'ss': 844, 'trusted': 844}

def device(img, alt, cls=""):
    return (f'<figure class="device {cls}"><div class="device-screen" tabindex="0" role="group" aria-label="App screen. Scroll to see more.">'
            f'<img src="../../assets/app/{img}.webp?v={VERSION}" alt="{alt}" width="390" height="{APP_H[img]}"></div></figure>')

def phone_ex(eid, chip, label, result_img, result_alt, after="", sample=""):
    # `sample`: a line from the message, shown on the page so the picture can open right on the app's response.
    sample_line = f'\n  <p class="ex-sample">“{sample}”</p>' if sample else ""
    # The picture must differ from the other examples near its top: only the top of the phone shows on a small screen.
    return f"""
<article class="ex" id="{eid}" data-chip="{chip}">
  <h2 class="ex-h">{chip}</h2>
  <p class="who-label">{label}</p>{sample_line}
  <div class="ex-row">
    <div class="ex-phone">{device(result_img, result_alt)}<p class="scroll-hint">Scroll inside the phone to see more.</p></div>
    {f'<div class="ex-side">{after}</div>' if after else ''}
  </div>
</article>"""

CHECK_NOTE = '<p>The app looks for the warning signs scammers rely on, checks links against Google’s list of known harmful websites without opening them, and tells you what to do next.</p><p style="margin-top:12px">It never calls something “safe.” When it can’t tell, it says so and helps you check another way.</p>'

# The -answer pictures are the full screens scrolled so the response comes first.
CHECK_EX = [
  phone_ex("package", "Package text", "Someone gets this text:",
    "package-answer", "The app answers: This has the signs of a scam. We’d stop here. Don’t reply, click or pay. If you’re unsure, check with them on a number you already have. Here’s where the red flags are, marked in the message: It warns that something bad will happen to your account, benefits or device. It asks for a small fee. Fake delivery notices do this to collect card details. It pushes you to act right away, before you have time to check. What I’d do: Don’t reply, click links or pay. Contact the company using a phone number or website you already trust. Then it shows how to report it, and says to talk it over with someone you trust.", after=CHECK_NOTE, sample="Your package is on hold due to an unpaid $1.99 redelivery fee."),
  phone_ex("bank", "Bank text", "Someone adds a picture of this text:",
    "bank-answer", "The app answers: This has the signs of a scam. We’d stop here. Don’t reply, click or pay. If you’re unsure, check with them on a number you already have. Here’s where the red flags are, marked in the message: It warns that something bad will happen to your account, benefits or device. It asks you to move money to a so-called safe account. Real banks never ask you to do this. It tells you to keep it secret. Scammers do this so no one can warn you. What I’d do: Don’t reply or move any money. Call your bank using the number on the back of your card or on your statement. Then it shows how to report it, and says to talk it over with someone you trust.", after='<p style="margin-bottom:12px">The app reads the words from the picture right on the phone, and only the words are checked.</p>' + CHECK_NOTE, sample="To protect your savings you must move your funds TODAY to a new safe account."),
  phone_ex("call", "Phone call", "Someone tells us about a call:",
    "call-answer", "The app answers: This has the signs of a scam. We’d stop here. Don’t reply, click or pay. If you’re unsure, check with them on a number you already have. Here’s where the red flags are, marked in the message: It describes a family emergency that needs money fast. This is a common way to cause panic. It asks for payment with gift cards. Only scammers ask to be paid this way. It tells you to keep it secret. Scammers do this so no one can warn you. What I’d do: Don’t send money. Hang up and call your family member, or another relative, on a number you already have. Then it shows how to report it, and says to talk it over with someone you trust.", after=CHECK_NOTE, sample="He said he was in jail … and to pay with gift cards."),
  phone_ex("link", "Web link", "Someone pastes in this link:",
    "link-answer", "The app answers: This link may be dangerous. It’s on Google’s list of websites that may be harmful. We’d stop here and not open it. Advisory provided by Google. Google works to keep its list accurate and up to date, but can’t promise it is complete or free of mistakes. Here’s where the red flags are: Google lists this web address as a possible risk: sites that may try to steal passwords or card numbers. The warning is about this link only. What I’d do: Don’t open the link or enter any details. If you already did, change that password and call your bank using the number on your card. Report it to the FTC. Talk it over with someone you trust.",
    after='<p style="margin-bottom:12px">This sample link doesn’t go anywhere. We show it as if it were on Google’s list, so you can see what the app says when a link is.</p>' + CHECK_NOTE, sample="new-medicare-card.example/login"),
  phone_ex("doctor", "Doctor’s office", "Someone gets this message:",
    "doctor-answer", "The app answers: I’m not sure about this one. It could be real, or it could be a scam. I can’t tell from the message alone, so it’s worth one quick check first. Why I think so: It asks you to respond, but doesn’t say anything we can check. Scammers sometimes start this way too. What I’d do: Before you respond, contact them yourself using a phone number or website you already have, not one from the message.", after=CHECK_NOTE, sample="Hi, this is Dr. Patel’s office calling about your recent test results."),
]

MED_NOTE = '<p>Answers come only from the official Medicare guides. Tap “Tell me more” in the app to see the guide’s exact words and page.</p><p style="margin-top:12px">For questions about your own plan, the app points you to 1-800-MEDICARE or your free local SHIP counselor.</p>'
MEDICARE_EX = [
  phone_ex("dental", "Does Medicare cover dental?", "Someone asks in their own words.", "medicare-dental",
    "Question: Does Original Medicare cover dental care? The app’s answer: In most cases, Original Medicare does not cover routine dental services like cleanings, fillings, tooth extractions, or dentures.", after=MED_NOTE),
  phone_ex("hearing", "Hearing aids", "Someone asks in their own words.", "medicare-hearing",
    "Question: Does Medicare pay for hearing aids? The app’s answer: Original Medicare does not cover hearing aids or exams for fitting them. Some Medicare Advantage Plans may offer coverage for hearing services that Original Medicare does not.", after=MED_NOTE),
  phone_ex("signup", "When to sign up", "Someone asks in their own words.", "medicare-signup",
    "Question: When can I sign up for Medicare? The app asks what year they were born, which stays on the phone, and they answer 1958. The app’s answer: Your Initial Enrollment Period is a 7-month window that starts 3 months before the month you turn 65, includes your birthday month, and ends 3 months after.", after=MED_NOTE),
]

SCAM_NOTE = '<p>Answers come only from official warnings and consumer guides, from the FTC, the FBI, the IRS, Social Security, the U.S. Department of Health and Human Services, the Postal Inspection Service, the Consumer Financial Protection Bureau and the FDIC. The app shows which one each answer comes from.</p><p style="margin-top:12px">When the official warnings don’t cover something, we say so instead of guessing. And we never suggest paying a scammer anything.</p>'
SCAM_EX = [
  phone_ex("giftcards", "Why gift cards?", "Someone asks about a scam.", "scam-giftcards",
    "Question: Why do scammers ask for gift cards? The app first says: Please don’t send them anything. Then the short answer: Scammers prefer gift cards because it is almost impossible to get your money back once they have collected it. Scammers want you to panic and send money quickly, before you have time to think or talk to someone you trust.", after=SCAM_NOTE),
  phone_ex("bail", "A grandchild needs bail", "Someone asks about a scam.", "scam-bail",
    "Question: Someone says my grandson is in jail and needs bail money. What do I do? The app first says: Please don’t send them anything. Then: If you get a call from someone claiming to be a family member in trouble, slow down and hang up the phone. Then call another family member or friend to check whether the story is true.", after=SCAM_NOTE),
  phone_ex("haggle", "Paying them a little less", "Someone asks about a scam.", "scam-haggle",
    "Question: Should I offer the scammer a smaller amount so they leave me alone? The app says: Please don’t send them anything. Please don’t send them any money or gift cards, and don’t offer a smaller amount. If you already sent money or gift cards, call your bank or the gift card company right away.", after=SCAM_NOTE),
]

TRUSTED_EMAIL = ("Hi Sarah, can you look at this with me before I do anything?\n\n"
  "ChatRetiree said: This has the signs of a scam.\nThis message has several signs that are common in scams.\n\n"
  "Here’s what I got:\n“PARCEL NOTICE: Your package is on hold due to an unpaid $1.99 redelivery fee. Pay now to avoid return to sender: hxxps://parcel-redelivery[.]example/pay?id=88213”\n\n"
  "(Links are broken on purpose so nobody taps them by accident.)")

TRUSTED_EX = [
  phone_ex("sarah", "Ask Sarah about a text", "After a check, someone taps “Email Sarah.”", "trusted",
    "The app’s result screen with an Ask someone you trust card and an Email Sarah button.",
    after=('<p>Their own email app opens with this note (or their text app, if they tap “Text Sarah”). They can read it and change it. Nothing is sent until they press send.</p>'
           f'<div class="email" style="margin-top:16px"><div class="hdr"><div><strong>To:</strong> Sarah</div><div><strong>Subject:</strong> Can you look at this with me?</div></div>'
           f'<div class="body">{TRUSTED_EMAIL}</div></div>'
           '<p class="cite" style="margin-top:16px">The people you trust are kept only on your phone. Their names, mobile numbers and email addresses are never sent to us.</p>')),
]

# ---------- Contact forms (Kevin, 2026-11-29) ----------
# "Email us" links opened an email app that often isn't set up, so these are short forms instead.
# They post to the app's `website-contact` server function (only this site may call it), which emails the
# team and stores nothing. Without JavaScript the button stays a plain email link.
CONTACT_FN = "https://rahhpabymieevpdliehz.supabase.co/functions/v1/website-contact"
_FORM_FIELDS = {
    "general": [("name", "Your name", "text", "name", False, "optional"), ("email", "Your email", "email", "email", True, ""), ("message", "Your message", "textarea", "off", True, "")],
    "partner": [("name", "Your name", "text", "name", True, ""), ("organization", "Your organization", "text", "organization", True, ""), ("email", "Your work email", "email", "email", True, ""), ("message", "Tell us a little about your organization and the people you serve", "textarea", "off", True, "")],
    "notify": [("email", "Your email", "email", "email", True, "")],
}
_FORM_SEND = {"general": "Send message", "partner": "Send to our team", "notify": "Tell me when it’s ready"}
_FORM_DONE = {
    "general": ("Thank you. Your message is on its way.", "A real person reads every message. We’ll write back to you by email soon."),
    "partner": ("Thank you for reaching out.", "Your note is with our team. We’ll write back to you by email soon."),
    "notify": ("You’re on the list.", "We’ll email you when ChatRetiree is in the app stores, and only for that."),
}
_form_n = [0]

def contact_form(kind, label, btn_class="btn btn-primary", icon="mail", open_=False):
    _form_n[0] += 1
    fid = f"cf{_form_n[0]}"
    rows = []
    for name, text, typ, auto, req, hint in _FORM_FIELDS[kind]:
        iid = f"{fid}-{name}"
        opt = ' <span class="cf-opt">(optional)</span>' if hint == "optional" else ""
        attrs = f'id="{iid}" name="{name}" autocomplete="{auto}"' + (' required aria-required="true"' if req else "")
        attrs += f' aria-describedby="{iid}-err"'
        if typ == "textarea":
            field = f'<textarea {attrs} rows="5" maxlength="2000"></textarea>'
        else:
            mx = 254 if typ == "email" else (150 if name == "organization" else 100)
            extra = ' inputmode="email" autocapitalize="off" spellcheck="false"' if typ == "email" else ""
            field = f'<input {attrs} type="{typ}" maxlength="{mx}"{extra}>'
        rows.append(f'<div class="cf-row"><label for="{iid}">{text}{opt}</label>{field}<p class="cf-err" id="{iid}-err" hidden></p></div>')
    head, body = _FORM_DONE[kind]
    note = ("" if kind == "notify" else '<p class="cf-note">Please don’t include passwords, account numbers, or your Social Security or Medicare number.</p>')
    open_attr = " data-open" if open_ else ""
    return (f'<div class="cf" data-cf="{kind}"{open_attr}>'
            f'<a class="{btn_class} cf-open" href="{SITE}contact/" aria-controls="{fid}" aria-expanded="false">{I[icon]}{label}</a>'
            f'<form class="cf-form" id="{fid}" action="{CONTACT_FN}" method="post" novalidate hidden>'
            f'<div class="cf-hp" aria-hidden="true"><label for="{fid}-website">Leave this empty</label><input id="{fid}-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>'
            + "".join(rows) + note +
            f'<button class="btn btn-primary cf-send" type="submit">{I["send"]}{_FORM_SEND[kind]}</button>'
            '<p class="cf-status" role="status" aria-live="polite"></p>'
            '</form>'
            f'<div class="cf-done" hidden tabindex="-1"><span class="cf-tick">{I["tick"]}</span><div><p class="cf-done-h">{head}</p><p>{body}</p></div></div>'
            '</div>')




HOME = f'''
<section class="h-hero" aria-labelledby="hero-h">
  {SKY}
  <script>window.crSky&&crSky()</script>
  <div class="h-hero-in">
    <div class="h-hero-copy">
      <a class="h-pill" href="#join">{I["phone"]}Now in beta. Try it free.{I["arrow"]}</a>
      <div class="porch" aria-hidden="true"><span class="porch-halo"></span>{GLOW}</div>
      <h1 id="hero-h"><span>Always home.</span> <span>Always here to help.</span></h1>
      <p class="h-lead-sm">Check a message before you act. Get plain answers from official sources.</p>
      <nav class="h-start" aria-label="Where to start">
        <a href="examples/check/"><span class="h-start-ic">{I["check"]}</span><span>Is this a scam?<small>See how we check a text or call</small></span>{I["arrow"]}</a>
        <a href="examples/medicare/"><span class="h-start-ic">{I["medicare"]}</span><span>Medicare and Social Security<small>See plain answers</small></span>{I["arrow"]}</a>
        <a href="guides/"><span class="h-start-ic">{I["book"]}</span><span>Free guides<small>What to do, step by step</small></span>{I["arrow"]}</a>
        <a href="#join"><span class="h-start-ic">{I["phone"]}</span><span>Now in beta. Try it free.<small>Nothing to download</small></span>{I["arrow"]}</a>
      </nav>
      <p class="h-lead">One simple place for what’s on your mind: check a message before you act, get straight answers about Medicare, Social Security, taxes and other benefits, and get help if a scam already happened. In plain words, from sources you can trust.</p>
      <div class="h-actions">
        <a class="btn h-btn-light" href="#video">See it in action{I["arrow"]}</a>
        <a class="btn h-btn-ghost" href="organizations/">Partner with us</a>
      </div>
    </div>
    <div class="h-phones">
      <figure class="h-ph h-ph-back">
        <div class="h-ph-screen"><img src="assets/app/medicare-hearing.webp?v={VERSION}" width="390" height="844" fetchpriority="high" alt="The app answering a Medicare question: Does Medicare pay for hearing aids? Original Medicare does not cover hearing aids or exams for fitting them. Some Medicare Advantage Plans may offer coverage for hearing services that Original Medicare does not."></div>
      </figure>
      <figure class="h-ph h-ph-front h-ph-home">
        <div class="h-ph-screen"><img class="day-only" src="assets/app/home.webp?v={VERSION}" width="390" height="844" alt="The app’s home screen: What’s on your mind? Ask about Medicare, Social Security or scams, or share a message that seems off. Below it is the message bar with a plus button, a box and a microphone. Below it are example questions and sections for staying safe from scams and your benefits." fetchpriority="high"><img class="night-only" src="assets/app/home-night.webp?v={VERSION}" width="390" height="844" alt=""></div>
      </figure>
    </div>
  </div>
</section>

<section class="h-video" id="video" aria-labelledby="video-h">
  <div class="wrap">
    <h2 id="video-h">See how it works in one minute</h2>
    <p class="h-video-sub">Music and words on the screen, no talking.</p>
    <video controls playsinline preload="none" width="1280" height="720" poster="assets/video/overview.webp?v={VERSION}" aria-label="One-minute overview of ChatRetiree" aria-describedby="video-words"><source src="assets/video/overview.mp4?v={VERSION}" type="video/mp4"><a href="assets/video/overview.mp4">Watch the video</a></video>
    <div class="h-video-go"><a class="btn btn-primary" href="#join">Join the beta{I["arrow"]}</a></div>
    <details class="sg-more h-video-words"><summary>Read what the video shows</summary>
      <div id="video-words">
        <p>You’ve spent a lifetime figuring things out. Now fake texts and fine print arrive every day. “I started ChatRetiree for my parents.” Kevin</p>
        <p>One simple place to ask what’s on your mind. Got a text that seems off? Paste it in. The app looks at a sample text about a package on hold and says, “This has the signs of a scam.” See the red flags, one by one, and what to do next.</p>
        <p>Ask about Medicare or Social Security. Taxes and veterans benefits, too. Someone asks, “Does Medicare pay for hearing aids?” The app answers that Original Medicare does not cover hearing aids or exams for fitting them, and shows the official guide behind the answer, Medicare &amp; You 2026.</p>
        <p>Always home. Always here to help. chatretiree.com. Now in beta. Try it free. Nothing to download.</p>
        <p>ChatRetiree uses AI and can make mistakes. It’s independent, not part of any government agency. Samples shown.</p>
      </div>
    </details>
    <p class="h-video-credit">Piano sounds adapted from <a href="https://archive.org/details/SalamanderGrandPianoV3" rel="noopener">Salamander Grand Piano</a> by Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/" rel="noopener">CC BY 3.0</a>.</p>
  </div>
</section>

<section class="h-sources" aria-labelledby="src-h-home">
  <div class="wrap h-sources-in">
    <h2 class="h-sources-label" id="src-h-home">Answers drawn from official sources</h2>
    <div class="h-sources-groups">
      <div class="h-sources-group">
        <h3 class="h-sources-topic">Scams</h3>
        <ul class="h-sources-list">
          <li><a href="https://www.consumerfinance.gov/consumer-tools/fraud/" rel="noopener">Consumer Financial Protection Bureau</a></li>
          <li><a href="https://www.ic3.gov/" rel="noopener">FBI Internet Crime Complaint Center</a></li>
          <li><a href="https://www.fdic.gov/consumer-resource-center" rel="noopener">FDIC consumer resources</a></li>
          <li><a href="https://consumer.ftc.gov/consumer-alerts" rel="noopener">Federal Trade Commission</a></li>
          <li><a href="https://cloud.google.com/web-risk" rel="noopener">Google Web Risk</a></li>
          <li><a href="https://oig.hhs.gov/" rel="noopener">HHS Office of Inspector General</a></li>
          <li><a href="https://www.irs.gov/help/tax-scams/recognize-tax-scams-and-fraud" rel="noopener">IRS tax scam warnings</a></li>
          <li><a href="https://oig.ssa.gov/scam-alerts/" rel="noopener">Social Security Office of the Inspector General</a></li>
          <li><a href="https://www.uspis.gov/" rel="noopener">U.S. Postal Inspection Service</a></li>
        </ul>
      </div>
      <div class="h-sources-group">
        <h3 class="h-sources-topic">Medicare</h3>
        <ul class="h-sources-list">
          <li><a href="https://www.medicare.gov/" rel="noopener">Official Medicare guides</a></li>
        </ul>
      </div>
      <div class="h-sources-group">
        <h3 class="h-sources-topic">Social Security</h3>
        <ul class="h-sources-list">
          <li><a href="https://www.ssa.gov/pubs/" rel="noopener">Social Security publications</a></li>
        </ul>
      </div>
      <div class="h-sources-group">
        <h3 class="h-sources-topic">Taxes and Veterans</h3>
        <ul class="h-sources-list">
          <li><a href="https://www.irs.gov/" rel="noopener">IRS publications</a></li>
          <li><a href="https://www.va.gov/" rel="noopener">VA benefits guides</a></li>
        </ul>
      </div>
    </div>
  </div>
</section>

<section class="h-why" aria-labelledby="why-h">
  <div class="wrap">
    <p class="h-eyebrow" id="why-h">Why We Built <span class="wm"><b>Chat</b>Retiree</span></p>
    <p class="h-statement">You’ve spent a lifetime figuring things out. <span>We’ll help you sort through the noise, so you can get back to what matters.</span></p>
    <p class="h-why-sub">It’s the flood of fake texts, look-alike emails, robocalls and fine print that lands on everyone, every day. ChatRetiree cuts through it, so you spend less time wondering and worrying.</p>
    <div class="h-why-grid">
      <div><h3>There’s too much noise</h3><p>Scam texts and fake alerts are everywhere, and they look more like the real thing every year.</p></div>
      <div><h3>Good answers are buried</h3><p>The right information is out there, spread across long guides and official websites that take time to dig through.</p></div>
      <div><h3>Wondering takes time</h3><p>One “Is this real?” moment can eat up an afternoon. You have better things to do with your day.</p></div>
    </div>
    <div class="h-believe">
      <p class="h-eyebrow">What We Believe</p>
      <p>Everyone deserves easy access to clear, trustworthy information, and a quick way to check before they act. So ChatRetiree takes its facts only from official sources, puts them in plain words, and shows you where each answer comes from.</p>
    </div>
  </div>
</section>

<section class="h-features" id="help" aria-labelledby="help-h">
  <div class="wrap">
    <div class="h-sec-head">
      <p class="h-eyebrow">What <span class="wm"><b>Chat</b>Retiree</span> Does</p>
      <h2 id="help-h">One friendly place for it all</h2>
    </div>

    <article class="h-row h-row-flip">
      <div class="h-row-copy">
        <span class="icon gl">{G["light"]}</span>
        <h3>Just ask what’s on your mind</h3>
        <p>Start with one box. Type a question, paste a message that seems off, or just say it out loud. We’ll take it to the right place, whether that’s a scam check, Medicare, Social Security, taxes, veterans benefits or help after a scam.</p>
        <ul class="h-ticks">
          <li>{I["tick"]}<span>One message bar everywhere: tap + to paste a message or add a picture, or tap the mic to say it</span></li>
          <li>{I["tick"]}<span>Not sure where to start? Tap Scam check, Medicare or Social Security</span></li>
          <li>{I["tick"]}<span>In English or Spanish</span></li>
          <li>{I["tick"]}<span>Every answer ends with where to go next, so it all fits together</span></li>
        </ul>
      </div>
      <div class="h-row-art t-teal-bg"><figure class="h-ph"><div class="h-ph-screen"><img src="assets/app/ask.webp?v={VERSION}" width="390" height="844" alt="Someone typed on Home: Does Original Medicare cover dental care? The app answers in the Medicare chat: In most cases, Original Medicare does not cover routine dental services like cleanings, fillings, tooth extractions, or dentures. Below are Tell me more and From Medicare &amp; You."></div></figure></div>
    </article>

    <article class="h-row">
      <div class="h-row-copy">
        <span class="icon gl">{G["scams"]}</span>
        <h3>Check a message before you act</h3>
        <p>Paste a text or email, add a picture of your screen, or just tell us what happened. In a few seconds you’ll see what we found and exactly what to do next. It’s more than an opinion: every message goes through real checks.</p>
        <ul class="h-ticks">
          <li>{I["tick"]}<span>Looks for the warning signs scammers rely on</span></li>
          <li>{I["tick"]}<span>Checks links against Google’s list of known dangerous websites, without opening them</span></li>
          <li>{I["tick"]}<span>Shows you when it looks like a scam the FTC, FBI, IRS, Social Security or HHS has warned about</span></li>
          <li>{I["tick"]}<span>Never calls anything “safe.” When we can’t tell, we say so</span></li>
        </ul>
        <a class="h-link" href="examples/check/">See samples{I["arrow"]}</a>
      </div>
      <div class="h-row-art t-teal-bg"><figure class="h-ph"><div class="h-ph-screen"><img src="assets/app/bank.webp?v={VERSION}" width="390" height="2187" alt="The app’s answer to a bank text asking to move savings to a safe account: This has the signs of a scam. Don’t reply or move any money. Call your bank using the number on the back of your card."></div></figure></div>
    </article>

    <article class="h-row h-row-flip">
      <div class="h-row-copy">
        <span class="icon-pair"><span class="icon gl">{G["medicare"]}</span><span class="icon gl">{G["ss"]}</span></span>
        <h3>Straight answers about your benefits</h3>
        <p>Ask about Medicare or Social Security in your own words, like you would ask a friend who knows them inside out. You can also ask about retirement taxes, veterans benefits, help programs like SNAP, heating help and Lifeline, and staying in your home. Answers come only from official government guides, and you can see the exact words they’re based on.</p>
        <ul class="h-ticks">
          <li>{I["tick"]}<span>Plain-language answers in a simple back-and-forth, like texting a friend. Type it or just say it</span></li>
          <li>{I["tick"]}<span>Every point checked against the official guide</span></li>
          <li>{I["tick"]}<span>If the answer depends on your age, we ask the year you were born. It stays on your phone</span></li>
          <li>{I["tick"]}<span>For your own plan or benefits, we point you to the free official help, like 1‑800‑MEDICARE, your local SHIP counselor, Social Security or the VA</span></li>
        </ul>
        <a class="h-link" href="examples/medicare/">See sample Medicare questions{I["arrow"]}</a>
      </div>
      <div class="h-row-art t-blue-bg"><figure class="h-ph"><div class="h-ph-screen"><img src="assets/app/medicare-hearing.webp?v={VERSION}" width="390" height="844" alt="Question: Does Medicare pay for hearing aids? The app’s answer: Original Medicare does not cover hearing aids or exams for fitting them. Some Medicare Advantage Plans may offer coverage for hearing services. A box at the bottom lets you ask a follow-up by typing or speaking."></div></figure></div>
    </article>

    <article class="h-row">
      <div class="h-row-copy">
        <span class="icon gl">{G["help"]}</span>
        <h3>Help after a scam</h3>
        <p>It happens to careful, smart people every day, and it’s not your fault. Just tap Scam check and say what happened, like sending money or sharing your Social Security number, and we’ll work out the next steps together, one at a time.</p>
        <ul class="h-ticks">
          <li>{I["tick"]}<span>Steps from official sources like the FTC and IdentityTheft.gov, with links to their own websites</span></li>
          <li>{I["tick"]}<span>Reach Social Security, Medicare, the IRS or the Postal Service yourself, using their official contacts</span></li>
          <li>{I["tick"]}<span>If you paid, the steps fit how you paid, like a gift card, bank transfer or app</span></li>
          <li>{I["tick"]}<span>Also steps to freeze your credit, cut down on robocalls, and what to do after losing a loved one</span></li>
        </ul>
      </div>
      <div class="h-row-art t-blue-bg"><figure class="h-ph"><div class="h-ph-screen"><img src="assets/app/help.webp?v={VERSION}" width="390" height="844" alt="Scam check. Someone writes: A man called saying he was from Medicare and told me to buy gift cards to keep my coverage. I bought $500 of them and read him the numbers. The app replies: I’m sorry that happened. It happens to careful, smart people every day, and it’s not your fault. Tell me what happened, and we’ll work out the next steps together. Below are choices like I paid or sent money and I gave my Social Security number."></div></figure></div>
    </article>

    <article class="h-row h-row-flip">
      <div class="h-row-copy">
        <span class="icon gl">{G["alerts"]}</span>
        <h3>Know what’s going around</h3>
        <p>We follow the official scam warnings from the FTC, the FBI, the IRS, Social Security and the U.S. Department of Health and Human Services, and sum each one up in plain words. Ask about a scam and get an answer straight from those warnings.</p>
        <ul class="h-ticks">
          <li>{I["tick"]}<span>New warnings summarized as they come out</span></li>
          <li>{I["tick"]}<span>When the warnings don’t cover something, we say so instead of guessing</span></li>
          <li>{I["tick"]}<span>We never suggest paying a scammer anything</span></li>
        </ul>
        <a class="h-link" href="scams-going-around/">See the scams going around now{I["arrow"]}</a>
        <a class="h-link" href="examples/scams/">See sample questions{I["arrow"]}</a>
      </div>
      <div class="h-row-art t-clay-bg"><figure class="h-ph"><div class="h-ph-screen"><img src="assets/app/scam-giftcards.webp?v={VERSION}" width="390" height="844" alt="Question: Why do scammers ask for gift cards? The app replies like a text conversation: Please don’t send them any money or gift cards, and don’t offer a smaller amount. If you already sent money or gift cards, call your bank or the gift card company right away. A box at the bottom lets you ask another question."></div></figure></div>
    </article>

    <article class="h-row">
      <div class="h-row-copy">
        <span class="icon gl">{G["trusted"]}</span>
        <h3>Decide together</h3>
        <p>Add a family member or friend you trust. After any check, one tap opens your own text or email app with a note to them, so you can talk it over before doing anything.</p>
        <ul class="h-ticks">
          <li>{I["tick"]}<span>You see the note first, and nothing is sent until you press send</span></li>
          <li>{I["tick"]}<span>Links are broken on purpose so nobody taps them by accident</span></li>
          <li>{I["tick"]}<span>Your trusted people stay on your phone, never on our servers</span></li>
        </ul>
        <a class="h-link" href="examples/trusted/">See how it works{I["arrow"]}</a>
      </div>
      <div class="h-row-art t-sage-bg"><figure class="h-ph"><div class="h-ph-screen"><img src="assets/app/trusted.webp?v={VERSION}" width="390" height="844" alt="The app’s result screen with an Email Sarah button to ask someone you trust."></div></figure></div>
    </article>
  </div>
</section>

<section class="h-trust" aria-labelledby="trust-h">
  <div class="wrap">
    <div class="h-sec-head">
      <p class="h-eyebrow">Private by Design</p>
      <h2 id="trust-h">Your information stays yours</h2>
    </div>
    <div class="h-trust-grid">
      <div><span class="h-trust-ic">{I["tick"]}</span><h3>We don’t keep what you check</h3><p>Your messages, pictures, links and questions are looked at, answered and let go. We keep only a short receipt of each check (the date, the kind and the result, never your words) for 90 days, so daily limits work.</p></div>
      <div><span class="h-trust-ic">{I["tick"]}</span><h3>We hide private details first</h3><p>Before anything leaves your phone, we look for and hide Social Security, Medicare and card numbers, passwords and codes. We can miss some, so leave them out when you can. To answer you, we send the rest to Google’s AI. Google may keep it up to 55 days, only to stop misuse, and can’t train on it.</p></div>
      <div><span class="h-trust-ic">{I["tick"]}</span><h3>Your information is never for sale</h3><p>What you share with ChatRetiree is yours. We never sell it or pass it along to anyone who wants to market to you.</p></div>
    </div>
    <a class="h-link h-link-light" href="privacy/">Read our privacy policy{I["arrow"]}</a>
  </div>
</section>

<section class="h-help" aria-labelledby="sent-h">
  <div class="wrap">
    <div class="h-help-card">
      <div>
        <h2 id="sent-h">Think you’ve been scammed?</h2>
        <p>You’re not alone, and it’s not your fault.</p>
      </div>
      <ul>
        <li><strong>If someone may be in danger, call 911.</strong></li>
        <li>If you already sent money or gift cards, call your bank or the gift card company right away.</li>
        <li>You can also report it to the FTC at <a href="https://reportfraud.ftc.gov/" rel="noopener">ReportFraud.ftc.gov</a>.</li>
        <li>In the app, just tap Scam check and say what happened. It walks you through the next steps, one at a time.</li>
      </ul>
    </div>
  </div>
</section>

<section class="h-end" aria-label="Join the beta and partners">
  <div class="wrap h-end-grid">
    <div class="h-end-card h-end-soon" id="join">
      <p class="h-eyebrow">Now in Beta</p>
      <h2>Try it free</h2>
      <p>Type your email, get a code, and start right away. There’s nothing to download.</p>
      <p><strong>It works best on your phone.</strong> You can use a tablet or computer too.</p>
      <a class="btn h-btn-light" href="{APP_SIGN_IN}" rel="nofollow">Get started{I["arrow"]}</a>
      <p class="join-note"><span class="on-computer">On a computer? Open chatretiree.com on your phone. </span>Beta spots are limited. If they’re all taken, you can join the waiting list. You need to be 18 or older and in the United States.</p>
      <a class="h-link join-link" href="faq/#how-do-i-put-chatretiree-on-my-phones-home-screen">Put it on your Home Screen{I["arrow"]}</a>
    </div>
    <div class="h-end-card" id="partner">
      <p class="h-eyebrow">Partner with Us</p>
      <h2>For organizations</h2>
      <p>School districts, retiree associations, insurers, credit unions, and community and public groups: let’s talk about helping the people you serve stay a step ahead of scams.</p>
      {contact_form("partner", "Talk with us about partnering", icon="handshake")}
      <a class="h-link" href="organizations/">How partnering works{I["arrow"]}</a>
    </div>
  </div>
</section>
'''

# The "Why I started" note is Kevin's own, approved 2026-12-23. Don't reword or re-sign it without asking.
ABOUT = f'''
<section class="a-hero a-hero-photo" aria-labelledby="about-h">
  <div class="a-photo-bg" role="img" aria-label="A smiling older woman looking at her phone at home."></div>
  <div class="wrap a-hero-copy">
    <p class="h-eyebrow">About <span class="wm"><b>Chat</b>Retiree</span></p>
    <h1 id="about-h">Clear answers, and a calm second look, whenever you need one.</h1>
    <p class="a-lead">ChatRetiree helps you check a message before you act, understand Medicare, Social Security, taxes and other benefits in plain words, keep up with the scams going around, and know what to do if a scam already happened. It works like a knowledgeable friend: it looks at things with you and lets you decide.</p>
  </div>
  <p class="a-credit">Photo by Vitaly Gariev on <a href="https://unsplash.com/photos/elderly-woman-smiling-while-looking-at-smartphone-cHbyGVOQspk" rel="noopener">Unsplash</a></p>
</section>

<section class="a-sec a-tint" aria-labelledby="note-h">
  <div class="wrap a-split">
    <h2 id="note-h">Why I started <span class="wm"><b>Chat</b>Retiree</span></h2>
    <div class="a-prose">
      <p>I started ChatRetiree because of my parents. I’ve seen the scam texts and emails they get, and the questions they have about Medicare and Social Security. The answers are out there, but they’re spread across so many places that finding them takes a lot of searching, reading and time.</p>
      <p>One text that might be a scam can take an hour or more out of their day. They stop what they’re doing, ask other people, and still aren’t sure. Nobody should have to carry that worry around. I wanted them to have a quick way to get a second look and a clear next step.</p>
      <p>When the opportunity came to build something that could help, I took it. I also wanted to show that AI can be a real help in everyday life, with guardrails. ChatRetiree uses official sources, shows you where its answers come from, and tells you when it isn’t sure.</p>
      <p>We’re just getting started. I’m excited to keep adding helpful tools and information, and to work with other organizations that care about the same thing.</p>
      <p><strong>Kevin</strong></p>
    </div>
  </div>
</section>

<section class="a-sec" aria-labelledby="story-h">
  <div class="wrap a-split">
    <h2 id="story-h">Why it matters</h2>
    <div class="a-prose">
      <p>People who have spent a lifetime working, raising families and running households know how to figure things out. What’s changed is the amount of noise. Fake texts, look-alike emails, robocalls and fine print arrive every day, and they get more convincing every year.</p>
      <p>Meanwhile, the good answers are out there, spread across long guides and official websites that take time to find and read. One “Is this real?” moment can turn into an afternoon of wondering and worrying.</p>
      <p>We built ChatRetiree to make the trustworthy information easy to reach and quick to check, so you can get on with your day.</p>
    </div>
  </div>
</section>

<section class="a-sec a-tint" aria-labelledby="promise-h">
  <div class="wrap">
    <p class="h-eyebrow">Our Promises</p>
    <h2 id="promise-h">What you can count on</h2>
    <ul class="a-promises">
      <li>{I["tick"]}<div><h3>Official sources only</h3><p>Answers about your benefits come only from the official guides of the agency in charge, like Medicare, Social Security, the IRS or the VA. Scam warnings come from official sources like the FTC and the FBI. The full list is just below.</p></div></li>
      <li>{I["tick"]}<div><h3>Plain words</h3><p>No jargon and no alarm bells. We explain what we found the way a friend would, tell you what we’d do next, and show where every answer came from so you can look for yourself.</p></div></li>
      <li>{I["tick"]}<div><h3>Honest about what we don’t know</h3><p>We never call anything “safe.” When we can’t tell, or the official sources don’t cover something, we say so.</p></div></li>
      <li>{I["tick"]}<div><h3>You stay in charge</h3><p>We suggest next steps. You decide. Nothing is sent to anyone unless you press send.</p></div></li>
      <li>{I["tick"]}<div><h3>Your information stays yours</h3><p>We keep only a short record of what you check, never the words themselves, we look for private details and hide them before anything leaves your phone, and we never sell your data.</p></div></li>
      <li>{I["tick"]}<div><h3>Your peace of mind comes first</h3><p>Everything we suggest is meant to protect you and your money. That’s why we’ll never suggest paying a scammer anything, not even a smaller amount to make them go away.</p></div></li>
    </ul>
  </div>
</section>

<section class="a-sec" aria-labelledby="who-h">
  <div class="wrap a-split">
    <h2 id="who-h">Who’s behind <span class="wm"><b>Chat</b>Retiree</span></h2>
    <div class="a-prose">
      <p>ChatRetiree is run by ChatRetiree LLC, an independent company in Minnesota. We’re not part of any government agency, and we’re not insurance agents or brokers.</p>
      <p>Our answers are made with help from AI, working from the official sources listed below. AI can make mistakes, so we show where each answer came from and you can look for yourself. We check most of those official pages for changes about once a week, and each of our <a href="../guides/">guides</a> shows the date we last reviewed it.</p>
    </div>
  </div>
</section>

<section class="a-sec a-tint" aria-labelledby="src-h">
  <div class="wrap a-split">
    <h2 id="src-h">Where our answers come from</h2>
    <div class="a-prose">
      <p>We only use sources you could look up yourself:</p>
      <ul class="a-src">
        <li><a href="https://www.medicare.gov/" rel="noopener">Medicare.gov</a>, including the official “Medicare &amp; You” handbook and guides</li>
        <li><a href="https://www.ssa.gov/pubs/" rel="noopener">Social Security publications</a> from SSA.gov</li>
        <li><a href="https://www.irs.gov/" rel="noopener">IRS publications</a>, for retirement tax questions</li>
        <li><a href="https://www.va.gov/" rel="noopener">VA.gov</a>, for veterans benefits</li>
        <li>Official pages from USDA, HHS, the FCC, the Consumer Financial Protection Bureau and the Department of Energy, for help programs like SNAP, heating help and Lifeline, and for housing and staying home</li>
        <li><a href="https://consumer.ftc.gov/consumer-alerts" rel="noopener">Federal Trade Commission consumer alerts</a></li>
        <li><a href="https://www.ic3.gov/" rel="noopener">FBI Internet Crime Complaint Center</a></li>
        <li><a href="https://oig.hhs.gov/" rel="noopener">HHS Office of Inspector General</a></li>
        <li><a href="https://oig.ssa.gov/scam-alerts/" rel="noopener">Social Security Office of the Inspector General</a> scam alerts</li>
        <li><a href="https://www.irs.gov/help/tax-scams/recognize-tax-scams-and-fraud" rel="noopener">IRS tax scam warnings</a>, including the yearly “Dirty Dozen”</li>
        <li><a href="https://www.uspis.gov/" rel="noopener">U.S. Postal Inspection Service</a> guides, for fake delivery texts and mail fraud</li>
        <li><a href="https://www.consumerfinance.gov/consumer-tools/fraud/" rel="noopener">Consumer Financial Protection Bureau</a> and <a href="https://www.fdic.gov/consumer-resource-center" rel="noopener">FDIC</a> consumer pages, for bank and money scams like fake bank texts, gift card scams and money missing from an account</li>
        <li><a href="https://www.identitytheft.gov/" rel="noopener">IdentityTheft.gov</a>, for the official steps after your information is stolen</li>
        <li><a href="https://cloud.google.com/web-risk" rel="noopener">Google Web Risk</a>, to check links against known harmful sites without opening them</li>
      </ul>
      <p>For questions about your own plan or benefits, we point you to the free official help that can look at your situation, like 1‑800‑MEDICARE, your local SHIP counselor, Social Security or the VA.</p>
    </div>
  </div>
</section>

<section class="h-end" aria-label="Get in touch">
  <div class="wrap h-end-grid">
    <div class="h-end-card h-end-soon">
      <p class="h-eyebrow">Get in Touch</p>
      <h2>We’d love to hear from you</h2>
      <p>Questions, ideas, or a story about a scam you spotted? Write to us any time.</p>
      {contact_form("general", "Write to us", "btn h-btn-light")}
    </div>
    <div class="h-end-card">
      <p class="h-eyebrow">Partner with Us</p>
      <h2>For organizations</h2>
      <p>School districts, retiree associations, insurers, credit unions, and community and public groups: let’s talk about helping the people you serve.</p>
      {contact_form("partner", "Talk with us about partnering", icon="handshake")}
      <a class="h-link" href="../organizations/">How partnering works{I["arrow"]}</a>
    </div>
  </div>
</section>
'''

GETAPP = f'''
<section class="a-hero" aria-labelledby="app-h">
  <div class="wrap">
    <p class="h-eyebrow">Get the App</p>
    <h1 id="app-h"><span class="wm"><b>Chat</b>Retiree</span> is coming to iPhone and Android.</h1>
    <p class="a-lead">We’re trying it with a small group of people first, so we can make it as simple and helpful as possible. It’s not in the app stores yet.</p>
  </div>
</section>

<section class="a-sec" aria-labelledby="stores-h">
  <div class="wrap">
    <h2 id="stores-h" class="sr-only">App stores</h2>
    <div class="store-grid">
      <div class="store"><span class="store-ic">{I["phone"]}</span><div><p class="store-name">App Store</p><p>For iPhone</p></div><span class="store-soon">Coming soon</span></div>
      <div class="store"><span class="store-ic">{I["phone"]}</span><div><p class="store-name">Google Play</p><p>For Android phones</p></div><span class="store-soon">Coming soon</span></div>
    </div>
    <div class="h-end-card h-end-soon notify">
      <p class="h-eyebrow">Be the First to Know</p>
      <h2>Want us to tell you when it’s ready?</h2>
      <p>Leave your email and we’ll write when ChatRetiree is in the app stores. We’ll only use your address for that.</p>
      {contact_form("notify", "Tell me when it’s ready", "btn h-btn-light")}
    </div>
    <p class="app-more">Don’t want to wait? <a href="../#join">Try the beta free</a> in your phone’s web browser.</p>
    <p class="app-more">You can also <a href="../#help">see what the app does</a> with sample screens from the app.</p>
  </div>
</section>
'''

CONTACT = f'''
<section class="a-hero" aria-labelledby="contact-h">
  <div class="wrap">
    <p class="h-eyebrow">Contact Us</p>
    <h1 id="contact-h">We’d love to hear from you.</h1>
    <p class="a-lead">Questions, ideas, or something not working? Write to us any time. A real person reads every message.</p>
  </div>
</section>

<section class="a-sec c-sec" aria-label="Ways to reach us">
  <div class="wrap c-grid">
    <div class="c-card c-main">
      <span class="store-ic">{I["mail"]}</span>
      <h2>Send us a message</h2>
      {contact_form("general", "Write to us", open_=True)}
    </div>
    <div class="c-card">
      <span class="store-ic">{I["handshake"]}</span>
      <h2>Partnering with us</h2>
      <p>If your organization looks after retirees or older adults and you’d like to work with us, we’d be glad to talk.</p>
      {contact_form("partner", "Talk with us about partnering", icon="handshake")}
      <a class="h-link" href="../organizations/">How partnering works{I["arrow"]}</a>
    </div>
    <div class="c-card">
      <span class="store-ic">{I["info"]}</span>
      <h2>Please don’t send private details</h2>
      <p>There’s no need to include passwords, account numbers, or your Social Security or Medicare number.</p>
    </div>
    <div class="c-card c-urgent">
      <span class="store-ic">{I["warn"]}</span>
      <h2>Need help right now?</h2>
      <p><strong>If someone may be in danger, call 911.</strong></p>
      <p>If you already sent money or gift cards, call your bank or the gift card company right away. You can also report it at <a href="https://reportfraud.ftc.gov/" rel="noopener">ReportFraud.ftc.gov</a>.</p>
    </div>
  </div>
</section>
'''

# ---------- About our page checker (/bot/) ----------
# Every page checker in the app's repo sends this address in its User-Agent:
# "ChatRetiree-SourceCheck/1.0 (+https://chatretiree.com/bot)". Keep this page true to what they do (Kevin, 2026-12-06).
BOT = f'''
<section class="a-hero" aria-labelledby="bot-h">
  <div class="wrap">
    <p class="h-eyebrow">About Our Page Checker</p>
    <h1 id="bot-h">ChatRetiree-SourceCheck</h1>
    <p class="a-lead">If you run a website and saw ChatRetiree-SourceCheck in your logs, this page explains who we are, what it reads and why.</p>
  </div>
</section>

<section class="a-sec" aria-labelledby="bot-what-h">
  <div class="wrap a-split">
    <h2 id="bot-what-h">What ChatRetiree is</h2>
    <div class="a-prose">
      <p>ChatRetiree is an app that helps retirees check a text, email or call that feels off, and get plain-language answers about Medicare, Social Security and other benefits. Its answers come only from official sources, like Medicare.gov, Social Security, the IRS, the VA and the FTC, and every answer quotes the official wording and shows where it came from.</p>
      <p>Those agencies update their guides and pages, and some numbers change every year, like the Social Security raise or the Medicare Part B premium. Our page checker reads the official pages regularly, so answers in the app and the guides on this website stay current and never show an old number as this year’s.</p>
    </div>
  </div>
</section>

<section class="a-sec a-tint" aria-labelledby="bot-how-h">
  <div class="wrap a-split">
    <h2 id="bot-how-h">What it reads, and how often</h2>
    <div class="a-prose">
      <ul>
        <li><strong>Only a fixed list of named pages.</strong> Each official guide or page our answers use is listed by its exact address. The checker doesn’t explore a site, sign in or fill in forms.</li>
        <li><strong>Agency update emails:</strong> we subscribe to a few agencies’ public update emails. When one points to an official page on a site we already read, the checker opens that one page once to see what changed. It never opens links to other sites, or to sites that turn away automatic readers.</li>
        <li><strong>Guides and official pages:</strong> about once a week, and again when we update the app. It asks the site whether a page has changed since last time, so an unchanged page usually isn’t downloaded again.</li>
        <li><strong>Official scam warning lists</strong> (like the FTC’s consumer alerts): once a day, reading the list and any new warning on it.</li>
        <li><strong>A few links in the app</strong> are checked to make sure they still open the right official page.</li>
        <li><strong>Sites that turn away automatic readers</strong> (right now Social Security, the USDA and the FCC) aren’t visited by the checker at all. For those, we sign up for the agency’s own public update emails, and when a guide changes, a person downloads the new copy the normal way.</li>
      </ul>
      <p>It identifies itself as <code style="overflow-wrap:anywhere">ChatRetiree-SourceCheck/1.0 (+https://chatretiree.com/bot)</code>. It runs on GitHub’s servers.</p>
    </div>
  </div>
</section>

<section class="a-sec" aria-labelledby="bot-contact-h">
  <div class="wrap a-split">
    <h2 id="bot-contact-h">Questions, or want it to slow down?</h2>
    <div class="a-prose">
      <p>If you run one of these sites and would like the checker to read less often, or not at all, please tell us. A real person reads every message, and we’ll change it.</p>
      {contact_form("general", "Write to us")}
    </div>
  </div>
</section>
'''

NOT_FOUND = '''
<div class="page">
  <h1>We couldn’t find that page</h1>
  <p class="lead">It may have moved. Let’s get you back on track.</p>
  <p style="margin-top:28px"><a class="btn btn-primary" href="/">Go to the home page</a></p>
</div>
'''


def privacy_body():
    src = (ROOT / "tools" / "privacy-source.html").read_text(encoding="utf-8")
    inner = re.search(r"<main>(.*)</main>", src, re.S).group(1).strip()
    m = re.match(r"<h1>(.*?)</h1>\s*<p class=\"date\">(.*?)</p>", inner, re.S)
    date = m.group(2)
    inner = inner[m.end():].strip()
    parts = re.split(r"<h2>(.*?)</h2>", inner)[1:]
    secs, toc = [], []
    for i in range(0, len(parts), 2):
        title, body = parts[i], parts[i+1].strip()
        sid = re.sub(r"[^a-z]+", "-", title.lower()).strip("-")
        toc.append(f'<li><a href="#{sid}">{title}</a></li>')
        secs.append(f'<section class="pv-sec" id="{sid}" aria-labelledby="{sid}-h"><h3 id="{sid}-h">{title}</h3>{body}</section>')
    # The website itself is covered by the policy's own "Our website" section (app legal.ts, 2026-12-05).
    glance = [
      ("tick", "We don’t keep what you check", "Your messages, pictures, links and questions are looked at, answered and let go. We don’t keep your conversation either."),
      ("lock", "What we do keep", "Your email address, until you delete your account. And a short receipt of each check: the date, the kind and the result, never your words. Receipts are deleted after 90 days."),
      ("mail", "Only if you choose", "Notes and questions you send us go to our team by email. We delete them within a year."),
      ("eyeoff", "We hide private details first", "Before anything leaves your phone, we look for and hide Social Security, Medicare and card numbers, passwords and codes. We can miss some, so please leave them out when you can."),
      ("info", "Google’s AI", "To answer you, we send your words to it, after hiding the private details we find. Google may keep your words and our answers up to 55 days, only to stop misuse, and can’t use them to train its AI. If its systems flag something, an authorized Google employee may look at it."),
      ("noad", "Never sold", "We never sell your information or use it for advertising."),
      ("link", "We never open your links", "Links are looked up on Google’s list of known dangerous websites. We never open them."),
      ("trusted", "Your trusted people stay with you", "Their names, mobile numbers and email addresses stay on your phone and are never sent to us."),
      ("trash", "Leave any time", "You can delete your account on the Me page whenever you like."),
    ]
    cards = "".join(f'<div class="pv-card"><span class="pv-ic">{I[ic]}</span><h3>{t}</h3><p>{d}</p></div>' for ic, t, d in glance)
    return f'''
<section class="a-hero" aria-labelledby="privacy-h">
  <div class="wrap">
    <p class="h-eyebrow">Privacy</p>
    <h1 id="privacy-h">Your information stays yours.</h1>
    <p class="a-lead">We built ChatRetiree to protect you, and that includes your privacy. Here’s what that means, in plain words.</p>
  </div>
</section>
<section class="a-sec pv-glance" aria-labelledby="glance-h">
  <div class="wrap">
    <p class="h-eyebrow" id="glance-h">At a Glance</p>
    <div class="pv-grid">{cards}</div>
  </div>
</section>
<section class="a-sec a-tint" aria-labelledby="full-h">
  <div class="wrap pv-full">
    <aside class="pv-toc">
      <h2 id="full-h">The full policy</h2>
      <p class="pv-date">{date}</p>
      <nav aria-label="Privacy policy sections"><ol>{"".join(toc)}</ol></nav>
    </aside>
    <div class="pv-body">{"".join(secs)}</div>
  </div>
</section>'''

def terms_body():
    # The web copy of TERMS_SECTIONS in the app's src/content/legal.ts (the master).
    src = (ROOT / "tools" / "terms-source.html").read_text(encoding="utf-8")
    inner = re.search(r"<main>(.*)</main>", src, re.S).group(1).strip()
    m = re.match(r"<h1>(.*?)</h1>\s*<p class=\"date\">(.*?)</p>", inner, re.S)
    date = m.group(2)
    parts = re.split(r"<h2>(.*?)</h2>", inner[m.end():].strip())[1:]
    secs, toc = [], []
    for i in range(0, len(parts), 2):
        title, body = parts[i], parts[i+1].strip()
        sid = re.sub(r"[^a-z]+", "-", title.lower()).strip("-")
        toc.append(f'<li><a href="#{sid}">{title}</a></li>')
        secs.append(f'<section class="pv-sec" id="{sid}" aria-labelledby="{sid}-h"><h3 id="{sid}-h">{title}</h3>{body}</section>')
    return f'''
<section class="a-hero" aria-labelledby="terms-h">
  <div class="wrap">
    <p class="h-eyebrow">Terms of Use</p>
    <h1 id="terms-h">The terms, in plain words.</h1>
    <p class="a-lead">What you can expect from us, and what we ask of you when you use ChatRetiree.</p>
  </div>
</section>
<section class="a-sec a-tint" aria-labelledby="tfull-h">
  <div class="wrap pv-full">
    <aside class="pv-toc">
      <h2 id="tfull-h">The full terms</h2>
      <p class="pv-date">{date}</p>
      <nav aria-label="Terms of Use sections"><ol>{"".join(toc)}</ol></nav>
    </aside>
    <div class="pv-body">{"".join(secs)}</div>
  </div>
</section>'''

# ---------- Questions and answers (/faq/) ----------
# Each answer starts with a direct, one-sentence reply, so search engines, voice assistants and AI answer engines
# can quote it as is. The same words feed the page and its FAQPage structured data, so they can never drift apart.
# Only official links from the app's source registry (shared/sources.ts in chatretiree-app).
def ext(href, text):
    return f'<a href="{href}" rel="noopener">{text}</a>'

FAQS = [
  ("About ChatRetiree", [
    ("What is ChatRetiree?",
     "<p>ChatRetiree is an app that helps you check a text, email or phone call before you act, and get plain-language answers about Medicare, Social Security and other benefits from official government sources.</p>"
     "<p>It works like a knowledgeable friend: you ask in your own words, it looks at things with you, and you decide what to do. It also covers retirement taxes, veterans benefits, help programs like SNAP, heating help and Lifeline, and what to do if a scam already happened.</p>"),
    ("Is ChatRetiree part of Medicare, Social Security or the government?",
     "<p>No. ChatRetiree is an independent service, not part of or approved by Medicare, Social Security, the VA, the IRS or any other government agency.</p>"
     "<p>Its answers are drawn from those agencies’ own public guides, and each answer shows where it came from. We work hard to be accurate, but answers are made with help from AI and can be wrong, so check anything important with the agency. What we share is general information, not legal, medical, tax or financial advice.</p>"),
    ("When can I get the ChatRetiree app?",
     "<p>ChatRetiree is in beta now, and you can try it free right away. Type your email, get a code, and start. It works best on your phone, and on a tablet or computer too, with nothing to download.</p>"
     "<p>Beta spots are limited. <a href=\"../#join\">Join the beta</a>, and if every spot is taken you can join the waiting list.</p>"
     "<p>The iPhone and Android apps are coming soon. If you’d like to hear when they’re in the app stores, <a href=\"../app/\">let us know on the Get the app page</a>.</p>"),
    ("How do I put ChatRetiree on my phone’s Home Screen?",
     "<p>Open app.chatretiree.com in your phone’s web browser, then add it to your Home Screen from the browser’s menu. It opens like any other app.</p>"
     "<p><strong>On an iPhone, in Safari:</strong> tap the Share button (a square with an arrow pointing up). If you don’t see it, tap the three dots first. Then scroll down, tap Add to Home Screen, then tap Add. The first time you open it from there, you may need to sign in once more.</p>"
     "<p><strong>On an Android phone, in Chrome:</strong> tap the three dots at the top, tap Add to Home screen, then follow the steps.</p>"),
    ("Is ChatRetiree easy to use?",
     "<p>Yes. There’s one box: type a question, paste a message that seems off, add a picture of your screen, or just say it out loud.</p>"
     "<p>The text is large, every button is big enough to tap easily, and it works in English or Spanish.</p>"),
  ]),
  ("Checking Messages for Scams", [
    ("How can I tell if a text message is a scam?",
     "<p>The surest way is to contact the company or agency yourself, using a phone number or website you already know is real, not the one in the message.</p>"
     "<p>Common warning signs are a rush to act, a threat that something bad will happen, a request to pay with gift cards, a wire transfer or cryptocurrency, and a request for a code, password or your Social Security or Medicare number. The FTC explains more in "
     + ext("https://consumer.ftc.gov/articles/how-recognize-avoid-phishing-scams", "How to recognize and avoid phishing scams") + ". Our guide <a href=\"../guides/is-this-text-a-scam/\">Is this text a scam?</a> walks through it step by step.</p>"),
    ("How does ChatRetiree check a message?",
     "<p>ChatRetiree looks for the warning signs scammers rely on, checks any links against Google’s list of known dangerous websites without opening them, and looks at what the message asks you to do. If the message looks like a scam the FTC, the FBI, the IRS, Social Security or the U.S. Department of Health and Human Services has warned about, it shows you that official warning too.</p>"
     "<p>In a few seconds you see what it found and what to do next. <a href=\"../examples/check/\">See sample checks</a>.</p>"),
    ("Will ChatRetiree tell me a message is safe?",
     "<p>No. ChatRetiree never calls a message “safe,” because no check can promise that.</p>"
     "<p>When we can’t tell, we say so, and we suggest going straight to the source, like calling your bank using the number on the back of your card.</p>"),
    ("What should I do if I already sent money to a scammer?",
     "<p>Call your bank or the gift card company right away. The sooner they hear from you, the better the chance of stopping the payment.</p>"
     "<p>If someone may be in danger, call 911. You can report the scam to the FTC at " + ext("https://reportfraud.ftc.gov/", "ReportFraud.ftc.gov")
     + ", and the FTC’s guide " + ext("https://consumer.ftc.gov/articles/what-do-if-you-were-scammed", "What to do if you were scammed")
     + " has the next steps. Never send a scammer more money, not even a smaller amount to make them go away. It happens to careful, smart people every day, and it’s not your fault. <a href=\"../guides/what-to-do-after-a-scam/\">See our full guide</a>.</p>"),
    ("Is a call from Social Security asking for money a scam?",
     "<p>If a caller says they’re from Social Security and threatens you, or demands payment right away by gift card, wire transfer, cryptocurrency or cash by mail, it’s a scam. Social Security says it will never do those things.</p>"
     "<p>Scammers often pretend to be Social Security or Medicare. Hang up, and reach them yourself through their official websites: " + ext("https://www.ssa.gov/scam/", "Social Security’s scam page")
     + " and " + ext("https://www.medicare.gov/talk-to-someone", "Medicare’s contact page") + ". <a href=\"../guides/social-security-and-medicare-scam-calls/\">Read our guide to these calls</a>.</p>"),
  ]),
  ("Medicare, Social Security and Benefits", [
    ("Where do ChatRetiree’s Medicare and Social Security answers come from?",
     "<p>Only from official government guides: Medicare answers come from the official Medicare &amp; You handbook and Medicare.gov guides, and Social Security answers come from Social Security’s own publications.</p>"
     "<p>Every point is checked against the guide it came from, and each answer shows its source. Tax answers come from IRS publications, veterans answers from the VA, and bank and money scam answers from the Consumer Financial Protection Bureau and the FDIC. <a href=\"../about/#src-h\">See all our sources</a>.</p>"),
    ("Can ChatRetiree answer questions about my own Medicare plan or benefits?",
     "<p>For questions about your own plan or benefits, ChatRetiree points you to the free official help that can look at your situation.</p>"
     "<p>That means 1‑800‑MEDICARE or your local SHIP counselor for Medicare, Social Security for your retirement benefits, and the VA for veterans benefits. ChatRetiree explains the general rules in plain words so you know what to ask.</p>"),
  ]),
  ("Privacy", [
    ("Does ChatRetiree keep the messages I check?",
     "<p>No. Your messages, pictures, links and questions are looked at, answered and let go, unless you choose to send one to us. We keep only a short receipt of each check (the date, the kind and the result, never your words) for 90 days, so daily limits work. To answer you, we send your words to Google’s AI, after hiding the private details we find. Google may keep your words and our answers up to 55 days, only to stop misuse, and can’t use them to train its AI. If its systems flag something, an authorized Google employee may look at it.</p>"
     "<p>Before anything leaves your phone, ChatRetiree looks for and hides Social Security, Medicare and card numbers, passwords and codes. It can miss some, so please leave them out when you can. Your conversation is cleared from your phone when you close the app. We don’t store it.</p>"),
    ("Does ChatRetiree sell my information?",
     "<p>No. We never sell your information, and we never share it with anyone for marketing.</p>"
     "<p><a href=\"../privacy/\">Read our privacy policy</a> for the full details, in plain words.</p>"),
  ]),
]

def _plain(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).replace("&amp;", "&").replace(" .", ".").replace(" ,", ",").strip()

def _qid(q):
    return re.sub(r"[^a-z0-9]+", "-", q.lower().replace("’", "")).strip("-")

def faq_body():
    secs, toc = [], []
    for group, items in FAQS:
        gid = _qid(group)
        toc.append(f'<li><a href="#{gid}">{group}</a></li>')
        qs = "".join(f'<section class="pv-sec" id="{_qid(q)}" aria-labelledby="{_qid(q)}-h"><h3 id="{_qid(q)}-h">{q}</h3>{a}</section>' for q, a in items)
        secs.append(f'<h2 class="faq-group" id="{gid}">{group}</h2>{qs}')
    return f'''
<section class="a-hero" aria-labelledby="faq-h">
  <div class="wrap">
    <p class="h-eyebrow">Questions and Answers</p>
    <h1 id="faq-h">Straight answers to common questions.</h1>
    <p class="a-lead">What ChatRetiree does, how it checks a message, where its answers come from, and how it keeps your information yours.</p>
  </div>
</section>
<section class="a-sec a-tint" aria-labelledby="faq-toc-h">
  <div class="wrap pv-full">
    <aside class="pv-toc">
      <h2 id="faq-toc-h">Topics</h2>
      <nav aria-label="Question topics"><ol>{"".join(toc)}</ol></nav>
    </aside>
    <div class="pv-body">{"".join(secs)}</div>
  </div>
</section>'''

FAQ_LD = [{"@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": _plain(a)}} for _, items in FAQS for q, a in items]}]

# Describes what people can use today: the free web app. When the store apps are live, add a MobileApplication with their store links.
APP_LD = [{"@type": "WebApplication", "@id": SITE + "#app", "name": "ChatRetiree", "url": SITE + "app/", "operatingSystem": "Any",
           "browserRequirements": "Works in a phone, tablet or computer web browser", "applicationCategory": "UtilitiesApplication",
           "inLanguage": ["en-US", "es-US"], "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
           "publisher": {"@id": SITE + "#org"}, "description": ORG["description"]}]

# ---------- Guides (/guides/): plain answers to what people search for ----------
# Each guide opens with a short, direct answer (for search snippets, voice and AI answers), then question-style sections.
# Facts come only from the official pages listed under each guide, all from the app's source registry
# (shared/sources.ts in chatretiree-app). Never say "safe". Never suggest paying a scammer anything.
GUIDES_REVIEWED = "2026-11-29"
GUIDES_REVIEWED_TEXT = "November 29, 2026"
FTC_PHISH = ext("https://consumer.ftc.gov/articles/how-recognize-avoid-phishing-scams", "How to recognize and avoid phishing scams")
FTC_SCAMMED = ext("https://consumer.ftc.gov/articles/what-do-if-you-were-scammed", "What to do if you were scammed")
REPORT = ext("https://reportfraud.ftc.gov/", "ReportFraud.ftc.gov")
IDT = ext("https://www.identitytheft.gov/", "IdentityTheft.gov")

GUIDES = [
  {"slug": "is-this-text-a-scam", "short": "Is this text a scam?",
   "title": "Is This Text a Scam? How to Tell, and What to Do",
   "desc": "How to tell if a text message is a scam: the common warning signs, what to do instead of tapping the link, and where to report it. Plain words, from FTC guidance.",
   "answer": "If a text pushes you to act fast, tap a link, call a number in the message, or share a code, password or account number, treat it as a likely scam. The surest check is to contact the company or agency yourself, using a phone number or website you already know is real.",
   "sections": [
     ("What are the warning signs of a scam text?",
      "<p>Scam texts often look like they come from a bank, a delivery company, a store or a government agency. Watch for these signs:</p>"
      "<ul><li>It says there’s a problem with your account, a payment or a package.</li>"
      "<li>It says you’ve won something, or are owed a refund, that you didn’t expect.</li>"
      "<li>It asks you to tap a link or call a number to “confirm” or “verify” something.</li>"
      "<li>It asks for a code, a password, or your Social Security, Medicare or card number.</li>"
      "<li>It rushes you, or warns that something bad will happen if you don’t act now.</li>"
      "<li>It asks you to pay with gift cards, a wire transfer, a payment app or cryptocurrency.</li></ul>"
      f"<p>The FTC explains more in {FTC_PHISH}.</p>"),
     ("What should I do with a text I’m not sure about?",
      "<ul><li>Don’t tap the link, and don’t call the number in the message.</li>"
      "<li>Don’t reply, not even to say “stop,” if you don’t recognize the sender.</li>"
      "<li>Go straight to the source: call the number on the back of your card or on a statement, or type the company’s website yourself.</li>"
      "<li>Talk it over with someone you trust before you do anything.</li></ul>"),
     ("What if I already tapped the link?",
      "<p>Don’t panic. Tapping a link isn’t the end of the story. If you typed in a password, change it right away on the real website. If you shared a card or bank number, call your bank using the number on the back of your card. If you shared your Social Security number, "
      f"{IDT} has step-by-step help.</p>"),
     ("How do I report a scam text?",
      f"<p>You can report it to the Federal Trade Commission at {REPORT}. Reports help the FTC spot scams and warn others. Then delete the text.</p>"),
     ("How can ChatRetiree help?",
      "<p>In the ChatRetiree app, you paste the text, add a picture of your screen, or just say what it says. ChatRetiree looks for these warning signs, checks any links against Google’s list of known dangerous websites without opening them, and shows any official scam warning the message looks like. It never calls a message “safe.” When it can’t tell, it says so. "
      "<a href=\"../../examples/check/\">See sample checks</a>.</p>"),
   ],
   "sources": [("https://consumer.ftc.gov/articles/how-recognize-avoid-phishing-scams", "FTC: How to recognize and avoid phishing scams"),
               ("https://consumer.ftc.gov/articles/how-avoid-scam", "FTC: How to avoid a scam"),
               ("https://reportfraud.ftc.gov/", "FTC: ReportFraud.ftc.gov"),
               ("https://www.identitytheft.gov/", "FTC: IdentityTheft.gov")]},

  {"slug": "fake-delivery-texts", "short": "USPS and package delivery texts", "reviewed": "2026-12-23",
   "title": "Is That USPS or Package Delivery Text a Scam?",
   "desc": "Got a text about a missed delivery, unpaid postage or a package on hold? How to tell if it’s a scam, how to check on your package, and what to do if you tapped the link.",
   "answer": "If a text you didn’t ask for says there’s a problem with a package and gives you a link to tap, treat it as a scam. The Postal Service only texts you about a package if you asked for tracking first, and those texts don’t contain a link. To check on a package, go to the store’s website or your account there yourself.",
   "sections": [
     ("What do fake delivery texts say?",
      "<p>They look like they come from USPS, FedEx, DHL or another delivery company, and they say something needs fixing. Common ones say:</p>"
      "<ul><li>You owe a little more for postage.</li>"
      "<li>You missed a delivery.</li>"
      "<li>You need to update your delivery choices.</li></ul>"
      "<p>The link goes to a copy of a real website that asks for your personal or card details. If you pay, the scammer gets the money and your card number, name and address. The FTC explains more in "
      + ext("https://consumer.ftc.gov/consumer-alerts/2025/04/think-text-message-usps-it-could-be-scam", "Think that text message is from USPS? It could be a scam") + ".</p>"),
     ("Does USPS send text messages?",
      "<p>Only if you ask first. The U.S. Postal Inspection Service says USPS won’t text or email you unless you asked for updates with a tracking number, and its messages won’t contain a link. So if a “USPS” text has a link in it, treat it as a scam. There’s more on its page about "
      + ext("https://www.uspis.gov/news/scam-article/smishing-package-tracking-text-scams", "package tracking text scams") + ".</p>"),
     ("I really am expecting a package. How do I check?",
      "<ul><li>Don’t use the link in the text, and don’t reply to it.</li>"
      "<li>Go to the website or app of the store you ordered from, and look up your order there. That’s where you’ll find the shipping and tracking information.</li>"
      "<li>If the store gave you a tracking number, type the delivery company’s website yourself, like USPS.com, and enter it there.</li></ul>"),
     ("I tapped the link. What should I do?",
      "<ul><li><strong>If you gave a card or bank number, or even started to type one:</strong> call your bank or card company, using the number on the back of your card, and tell them what happened.</li>"
      "<li><strong>If you typed a password:</strong> change it right away on the real website, and anywhere else you used it.</li>"
      f"<li><strong>If you shared your Social Security number:</strong> go to {IDT} for step-by-step help.</li></ul>"
      "<p>These texts fool careful people every day, and it’s not your fault. <a href=\"../what-to-do-after-a-scam/\">See everything to do after a scam</a>.</p>"),
     ("How do I report a fake delivery text?",
      "<ul><li>Forward the text to 7726, which spells SPAM. It helps your phone company block texts like it. The FTC shows how in "
      + ext("https://consumer.ftc.gov/articles/how-recognize-and-report-spam-text-messages", "How to recognize and report spam text messages") + ".</li>"
      f"<li>Report it to the FTC at {REPORT}.</li>"
      "<li>If it pretended to be USPS, you can also report it to the Postal Inspection Service. "
      + ext("https://www.uspis.gov/news/scam-article/smishing-package-tracking-text-scams", "Its page") + " tells you where to send it and what to include.</li></ul>"
      "<p>Then delete the text.</p>"),
     ("How can ChatRetiree help?",
      "<p>Paste the text into ChatRetiree, or add a picture of it. It looks for the warning signs, checks the link against Google’s list of known dangerous websites without opening it, and tells you what to do next. It never calls a message “safe.” When it can’t tell, it says so. "
      "<a href=\"../../examples/check/\">See a sample check of a package text</a>.</p>"),
   ],
   "sources": [("https://www.uspis.gov/news/scam-article/smishing-package-tracking-text-scams", "U.S. Postal Inspection Service: Package tracking text scams"),
               ("https://consumer.ftc.gov/consumer-alerts/2025/04/think-text-message-usps-it-could-be-scam", "FTC: Think that text message is from USPS? It could be a scam"),
               ("https://consumer.ftc.gov/articles/how-recognize-and-report-spam-text-messages", "FTC: How to recognize and report spam text messages"),
               ("https://reportfraud.ftc.gov/", "FTC: ReportFraud.ftc.gov"),
               ("https://www.identitytheft.gov/", "FTC: IdentityTheft.gov")]},

  {"slug": "what-to-do-after-a-scam", "short": "What to do if you’ve been scammed",
   "title": "What to Do If You’ve Been Scammed",
   "desc": "Sent money, gift cards or personal information to a scammer? The steps to take right away, in order, from the FTC and IdentityTheft.gov. It’s not your fault.",
   "answer": "If you sent money or gift cards, call your bank or the gift card company right away and ask them to stop or reverse the payment. Then report the scam to the FTC at ReportFraud.ftc.gov. If you shared your Social Security number, go to IdentityTheft.gov. Never send the scammer more money.",
   "sections": [
     ("First: is anyone in danger?",
      "<p><strong>If someone may be in danger, call 911.</strong> And remember: this happens to careful, smart people every day. It’s not your fault, and acting quickly helps.</p>"),
     ("I paid a scammer. What should I do?",
      "<p>Contact the company you used to pay, right away, and tell them it was a scam. Ask them to stop or reverse the payment.</p>"
      "<ul><li><strong>Bank, debit or credit card, or wire transfer:</strong> call your bank or card company, using the number on the back of your card.</li>"
      "<li><strong>Gift cards:</strong> call the company that issued the card. Keep the card and the receipt. <a href=\"../gift-card-scams/\">More about gift card scams</a>.</li>"
      "<li><strong>A payment app:</strong> report it through the app and to the bank or card linked to it.</li></ul>"
      f"<p>The FTC’s guide {FTC_SCAMMED} lists the steps for each way of paying.</p>"),
     ("I gave out personal information. What now?",
      f"<ul><li><strong>Social Security number:</strong> {IDT} walks you through a recovery plan.</li>"
      "<li><strong>A password:</strong> change it right away on the real website, and anywhere else you used it.</li>"
      "<li><strong>Remote access to your computer:</strong> update your security software and run a scan, and change your passwords.</li></ul>"
      "<p>A credit freeze makes it harder for anyone to open new accounts in your name, and it’s free. The FTC explains how in "
      + ext("https://consumer.ftc.gov/articles/credit-freezes-and-fraud-alerts", "Credit freezes and fraud alerts") + ".</p>"),
     ("Where do I report it?",
      f"<ul><li>The Federal Trade Commission at {REPORT}.</li>"
      "<li>Scams that happened online can also go to the FBI’s Internet Crime Complaint Center at " + ext("https://www.ic3.gov/", "ic3.gov") + ".</li></ul>"),
     ("Watch out for “recovery” scams",
      "<p>After a scam, other scammers may call offering to get your money back for a fee. Never pay anyone to recover money you lost, and never send the original scammer more money, not even a smaller amount to make them go away. The FTC warns about "
      + ext("https://consumer.ftc.gov/articles/refund-and-recovery-scams", "refund and recovery scams") + ".</p>"),
     ("Can I talk to someone about it?",
      "<p>Yes. The " + ext("https://www.aarp.org/money/scams-fraud/helpline/", "AARP Fraud Watch Network Helpline")
      + " is free and open to anyone. In the ChatRetiree app, you can tap Scam check and say what happened, and it walks you through the next steps, one at a time.</p>"),
   ],
   "sources": [("https://consumer.ftc.gov/articles/what-do-if-you-were-scammed", "FTC: What to do if you were scammed"),
               ("https://www.identitytheft.gov/", "FTC: IdentityTheft.gov"),
               ("https://consumer.ftc.gov/articles/credit-freezes-and-fraud-alerts", "FTC: Credit freezes and fraud alerts"),
               ("https://consumer.ftc.gov/articles/refund-and-recovery-scams", "FTC: Refund and recovery scams"),
               ("https://reportfraud.ftc.gov/", "FTC: ReportFraud.ftc.gov"),
               ("https://www.ic3.gov/", "FBI: Internet Crime Complaint Center")]},

  {"slug": "social-security-and-medicare-scam-calls", "short": "Calls from “Social Security” or “Medicare”",
   "title": "Is That Call Really From Social Security or Medicare?",
   "desc": "How to spot a fake call, text or email from Social Security or Medicare, what the real agencies will never do, and how to reach them yourself.",
   "answer": "If a caller says they’re from Social Security and threatens you, or demands payment right away by gift card, wire transfer, cryptocurrency or cash by mail, it’s a scam. Social Security says it will never do those things. Hang up and reach the agency yourself through its official website.",
   "sections": [
     ("What does Social Security say it will never do?",
      "<p>According to " + ext("https://www.ssa.gov/scam/", "Social Security’s scam page") + ", Social Security will never:</p>"
      "<ul><li>Threaten you with arrest or legal action because you won’t pay right away.</li>"
      "<li>Suspend your Social Security number.</li>"
      "<li>Demand immediate payment.</li>"
      "<li>Ask you to pay with a gift card, prepaid debit card, wire transfer, cryptocurrency or cash by mail.</li>"
      "<li>Promise to raise your benefits in exchange for a payment.</li></ul>"),
     ("What about calls that say they’re from Medicare?",
      "<p>Treat your Medicare number like a credit card number. If someone you didn’t call asks for it, or offers something “free” in exchange for it, hang up. To reach Medicare, use the contact options on "
      + ext("https://www.medicare.gov/talk-to-someone", "Medicare.gov") + ".</p>"),
     ("The caller ID says it’s the government. Isn’t that proof?",
      "<p>No. Scammers can make caller ID show any name or number, including a real agency’s. The name on your screen doesn’t tell you who is really calling.</p>"),
     ("What should I do if I get one of these calls?",
      "<ul><li>Hang up. You don’t owe the caller a conversation.</li>"
      "<li>Don’t give your Social Security number, Medicare number, bank details or any code.</li>"
      "<li>Reach the agency yourself, through " + ext("https://www.ssa.gov/agency/contact/", "Social Security’s contact page") + " or "
      + ext("https://www.medicare.gov/talk-to-someone", "Medicare’s contact page") + ".</li>"
      f"<li>Report the call at {REPORT}.</li></ul>"
      "<p>If you already paid or shared your number, see <a href=\"../what-to-do-after-a-scam/\">what to do if you’ve been scammed</a>.</p>"),
     ("How can ChatRetiree help?",
      "<p>Tell ChatRetiree what the caller said, and it tells you plainly what it found and what to do next. You can also ask it how Social Security or Medicare really works, with answers only from their own official guides.</p>"),
   ],
   "sources": [("https://www.ssa.gov/scam/", "Social Security: Protect yourself from scams"),
               ("https://www.ssa.gov/agency/contact/", "Social Security: Contact Social Security"),
               ("https://www.medicare.gov/talk-to-someone", "Medicare.gov: Talk to someone"),
               ("https://reportfraud.ftc.gov/", "FTC: ReportFraud.ftc.gov")]},

  {"slug": "gift-card-scams", "short": "Why scammers ask for gift cards",
   "title": "Why Do Scammers Ask for Gift Cards?",
   "desc": "Anyone who tells you to pay with a gift card is a scammer. Why scammers want gift cards, the stories they tell, and what to do if you already bought them.",
   "answer": "Scammers ask for gift cards because once you read them the numbers on the back, they can spend the money almost right away, and it’s hard to get back. Gift cards are for gifts. Anyone who tells you to pay with a gift card is a scammer.",
   "sections": [
     ("What stories do gift card scammers tell?",
      "<p>The story changes, but the ending is the same: buy gift cards and read them the numbers. Common ones are:</p>"
      "<ul><li>A caller says they’re from Social Security, Medicare, the IRS or the police, and you owe money.</li>"
      "<li>A “grandchild” or “lawyer” says a family member is in trouble and needs bail.</li>"
      "<li>A pop-up or caller says your computer has a virus and you must pay for tech support.</li>"
      "<li>Someone you met online needs money for an emergency.</li>"
      "<li>A “company” says you won a prize but must pay a fee first.</li></ul>"),
     ("I already bought the gift cards. What do I do?",
      "<ul><li>Call the company that issued the card right away and tell them it was a scam. Ask if they can freeze the money.</li>"
      "<li>Keep the gift card and the receipt.</li>"
      f"<li>Report it to the FTC at {REPORT}.</li>"
      "<li>Don’t buy more cards, and don’t send any more money, not even a smaller amount.</li></ul>"
      f"<p>The FTC’s guide {FTC_SCAMMED} has more steps. <a href=\"../what-to-do-after-a-scam/\">See everything to do after a scam</a>.</p>"),
     ("A store clerk asked if I’m being scammed. Should I listen?",
      "<p>Yes. Store staff see these scams often, and they’re trying to help. If a caller told you to keep the purchase a secret, or to say the cards are gifts, that’s a sign of a scam. Hang up, and talk to someone you trust.</p>"),
     ("How can ChatRetiree help?",
      "<p>Before you buy anything, tell ChatRetiree what the caller asked for. It will tell you plainly what it found and what to do next. And if you already paid, it walks you through the steps, one at a time. "
      "<a href=\"../../examples/scams/\">See sample questions about scams</a>.</p>"),
   ],
   "sources": [("https://consumer.ftc.gov/articles/how-avoid-scam", "FTC: How to avoid a scam"),
               ("https://consumer.ftc.gov/articles/what-do-if-you-were-scammed", "FTC: What to do if you were scammed"),
               ("https://reportfraud.ftc.gov/", "FTC: ReportFraud.ftc.gov")]},
  {"slug": "grandparent-scams", "short": "Grandparent and “bail money” scams", "reviewed": "2026-12-21",
   "title": "Grandparent Scams: When a “Grandchild” Calls Needing Bail Money",
   "desc": "A call from a grandchild in jail or in trouble who needs bail money fast? How grandparent and family emergency scams work, how to check, and what to do if you paid.",
   "answer": "If someone calls saying a grandchild or other family member is in trouble and needs money fast, often for bail, hang up and call your family member yourself at a number you already know. It’s a common scam. Scammers can sound like someone you love, and they ask you to keep it secret and pay in ways that are hard to get back.",
   "sections": [
     ("How does a grandparent scam work?",
      "<p>Someone calls, texts or emails saying they’re your grandchild, another family member or a close friend. They say they’re in trouble: in jail and needing bail, in a car accident, in the hospital, or stuck far from home. They need money right now.</p>"
      "<p>Sometimes a second person gets on the line, saying they’re a lawyer, a police officer or a doctor, to make the story feel real. Scammers may know names and details from social media or a hacked email account. Some even use computer tools to copy a real person’s voice. But your family member isn’t really in trouble.</p>"),
     ("What are the warning signs?",
      "<ul><li>It’s urgent, and they say you’re the only one who can help.</li>"
      "<li>They ask you to keep it a secret, so you won’t check with anyone.</li>"
      "<li>The story pulls hard at your feelings, so you act before you check.</li>"
      "<li>A “lawyer,” “officer” or “doctor” joins the call.</li>"
      "<li>They want the money by wire transfer, cryptocurrency, a payment app, or gift cards with the numbers read to them. Some send a “courier” to pick up cash.</li></ul>"),
     ("How can I check if the call is real?",
      "<ul><li>Slow down. Hang up, or say you’ll call back. A real emergency can wait a few minutes while you check.</li>"
      "<li>Call your family member at a phone number you already know is theirs.</li>"
      "<li>Call someone else in the family or a close friend, even if the caller told you to keep it secret.</li>"
      "<li>If you’re not sure, ask a question only the real person would know.</li></ul>"
      "<p>The FTC explains more in " + ext("https://consumer.ftc.gov/articles/scammers-use-fake-emergencies-steal-your-money", "Scammers use fake emergencies to steal your money") + ".</p>"),
     ("I already sent money. What do I do?",
      "<p>Act quickly. The sooner you act, the better. Contact the company you used to pay and tell them it was a scam:</p>"
      "<ul><li><strong>Bank, card or wire transfer:</strong> call your bank, using the number on the back of your card.</li>"
      "<li><strong>Gift cards:</strong> call the company that issued the card, and keep the card and receipt. <a href=\"../gift-card-scams/\">More about gift card scams</a>.</li>"
      "<li><strong>A payment app:</strong> report it in the app and to the bank or card linked to it.</li></ul>"
      f"<p>Don’t send any more money, even if they call back with a new reason. Then report it to the FTC at {REPORT}. It happens to loving, careful people every day, and it’s not your fault. <a href=\"../what-to-do-after-a-scam/\">See everything to do after a scam</a>.</p>"),
     ("How can ChatRetiree help?",
      "<p>If a call like this has you worried, tell ChatRetiree what the caller said. It tells you plainly what it found, shows any official warning that matches, and helps you send a note to someone you trust so you can decide together. "
      "<a href=\"../../examples/scams/\">See sample questions about scams</a>.</p>"),
   ],
   "sources": [("https://consumer.ftc.gov/articles/scammers-use-fake-emergencies-steal-your-money", "FTC: Scammers use fake emergencies to steal your money"),
               ("https://www.consumerfinance.gov/ask-cfpb/what-are-some-common-types-of-fraud-and-scams-en-2092/", "CFPB: What are some common types of scams?"),
               ("https://www.fdic.gov/consumer-resource-center/2025-07/scams-targeting-older-adults", "FDIC: Scams targeting older adults"),
               ("https://consumer.ftc.gov/articles/what-do-if-you-were-scammed", "FTC: What to do if you were scammed"),
               ("https://reportfraud.ftc.gov/", "FTC: ReportFraud.ftc.gov")]},

  {"slug": "tech-support-scams", "short": "Fake virus warnings and tech support calls", "reviewed": "2026-12-21",
   "title": "Is That Virus Warning Real? Fake Tech Support Pop-Ups and Calls",
   "desc": "A pop-up says your computer has a virus and to call a number? How fake tech support pop-ups, calls and renewal emails work, and what to do if you let someone in or paid.",
   "answer": "If a pop-up on your screen says your computer has a virus and tells you to call a number, don’t call. Real security warnings from tech companies never ask you to call a phone number, and real tech companies don’t call, text or email you out of the blue about a problem with your computer.",
   "sections": [
     ("How do tech support scams work?",
      "<p>Scammers try to convince you your computer or phone has a virus or another problem. It often starts with a pop-up that looks like it’s from a well-known company, sometimes with loud sounds or a screen that seems frozen. Others call or text pretending to be a technician, or pay for search ads so their number shows up when you look for help.</p>"
      "<p>Once you call, they ask to get into your computer from far away, “find” a problem, and charge you to fix it. They usually want gift cards, a wire or bank transfer, cryptocurrency or a payment app, because that money is hard to get back.</p>"),
     ("What about emails saying my subscription renewed?",
      "<p>That’s another version. An email or text says you were charged for a tech plan or antivirus renewal and to call within 24 hours to cancel. The “refund” they offer leads to more payments. If you’re not sure about a charge, contact the company using a phone number or website you already know is real, not one in the message.</p>"),
     ("What should I do about a pop-up?",
      "<ul><li>Don’t call the number, and don’t click anything inside the pop-up.</li>"
      "<li>Slow down. A real threat won’t disappear while you take a breath.</li>"
      "<li>If you’re worried, update your security software and run a scan.</li>"
      "<li>For help, go to someone you trust, or a store or company you already know.</li></ul>"
      "<p>The FTC explains more in " + ext("https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams", "How to spot, avoid and report tech support scams") + ".</p>"),
     ("What if someone said they’re from the government?",
      "<p>Some callers pass you to someone who says they’re a government official, who tells you to “protect” your money by moving it, withdrawing it, or turning it into gold or cash. That’s always a scam. Government agencies, including the FTC, will never threaten you or ask you to move your money to protect it. <a href=\"../social-security-and-medicare-scam-calls/\">More about fake government calls</a>.</p>"),
     ("I let them into my computer or paid. What now?",
      "<ul><li><strong>If you paid by card:</strong> call your card company or bank, using the number on the back of your card, and ask them to reverse the charges.</li>"
      "<li><strong>If you paid another way:</strong> contact the company you used to pay right away. The FTC’s guide " + FTC_SCAMMED + " has the steps for each way of paying.</li>"
      "<li><strong>If you gave them a username or password:</strong> change it right away, and anywhere else you used it.</li>"
      "<li><strong>If they got into your computer:</strong> update your security software and run a scan.</li></ul>"
      f"<p>Then report it to the FTC at {REPORT}. Never pay anyone who calls offering to get your money back. <a href=\"../what-to-do-after-a-scam/\">See everything to do after a scam</a>.</p>"),
     ("How can ChatRetiree help?",
      "<p>Take a picture of the pop-up or paste the message into ChatRetiree. It looks for these warning signs and tells you plainly what it found and what to do next, without opening any link in the message. "
      "<a href=\"../../examples/check/\">See sample checks</a>.</p>"),
   ],
   "sources": [("https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams", "FTC: How to spot, avoid and report tech support scams"),
               ("https://consumer.ftc.gov/consumer-alerts/2025/04/seemingly-urgent-security-messages-could-lead-tech-support-scams", "FTC: Seemingly urgent security messages could lead to tech support scams"),
               ("https://consumer.ftc.gov/features/pass-it-on/impersonator-scams/tech-support-scams", "FTC: Tech support scams"),
               ("https://consumer.ftc.gov/articles/what-do-if-you-were-scammed", "FTC: What to do if you were scammed"),
               ("https://reportfraud.ftc.gov/", "FTC: ReportFraud.ftc.gov")]},

  {"slug": "how-to-freeze-your-credit", "short": "How to freeze your credit", "reviewed": "2026-12-21",
   "title": "How to Freeze Your Credit, for Free",
   "desc": "A credit freeze stops anyone from opening new credit in your name. It’s free, it doesn’t hurt your credit score, and it lasts until you lift it. How to place one, step by step.",
   "answer": "To freeze your credit, contact each of the three credit bureaus, Equifax, Experian and TransUnion, online or by phone. It’s free to place and to lift. A freeze stops anyone from opening a new credit account in your name, it doesn’t affect your credit score, and it lasts until you lift it.",
   "sections": [
     ("What does a credit freeze do?",
      "<p>When a freeze is in place, nobody can open a new credit account in your name, like a credit card or a loan. That makes it much harder for an identity thief to use your information. You can still use the cards and accounts you already have.</p>"
      "<p>A freeze is free to place and free to lift. It doesn’t affect your credit score, and it stays in place until you lift it.</p>"),
     ("How do I freeze my credit?",
      "<p>Contact all three credit bureaus. Each one needs its own freeze:</p>"
      "<ul><li>" + ext("https://www.equifax.com/personal/credit-report-services/credit-freeze/", "Equifax credit freeze") + "</li>"
      "<li>" + ext("https://www.experian.com/help/credit-freeze/", "Experian credit freeze") + "</li>"
      "<li>" + ext("https://www.transunion.com/credit-freeze", "TransUnion credit freeze") + "</li></ul>"
      "<p>Each bureau will ask you to prove who you are. Keep any PIN or password they give you somewhere secure, since you’ll need it to lift the freeze later.</p>"),
     ("What if I need to apply for credit later?",
      "<p>You can lift the freeze for a while when you need to, for example to apply for a loan, a new card, an apartment, insurance or a job. Ask the lender which bureau they use and lift the freeze there. Then freeze it again when you’re done. Lifting and placing it again is free.</p>"),
     ("What’s the difference between a freeze and a fraud alert?",
      "<p>A fraud alert doesn’t lock your credit. It tells businesses to check that it’s really you before they open a new account. It’s also free.</p>"
      "<ul><li><strong>An initial fraud alert</strong> lasts one year, and you can renew it. You only contact one bureau, and it tells the other two.</li>"
      "<li><strong>An extended fraud alert</strong> lasts seven years. It’s for people whose identity has been stolen and who have filed a report with the FTC or the police.</li></ul>"
      "<p>The FTC explains both in " + ext("https://consumer.ftc.gov/articles/credit-freezes-and-fraud-alerts", "Credit freezes and fraud alerts") + ".</p>"),
     ("How do I check my credit reports?",
      "<p>You can get your credit reports from all three bureaus for free at " + ext("https://www.annualcreditreport.com/", "AnnualCreditReport.com") + ", the official site for free reports. Look for accounts you don’t recognize. If you find one, or think someone is using your information, " + IDT + " walks you through a recovery plan.</p>"),
     ("How can ChatRetiree help?",
      "<p>Ask ChatRetiree “How do I freeze my credit?” or tell it what happened, like a data breach letter or a scammer getting your Social Security number. It explains the steps in plain words, from official FTC and banking guides, and links straight to the right pages.</p>"),
   ],
   "sources": [("https://consumer.ftc.gov/articles/credit-freezes-and-fraud-alerts", "FTC: Credit freezes and fraud alerts"),
               ("https://consumer.ftc.gov/articles/free-credit-reports", "FTC: Free credit reports"),
               ("https://www.annualcreditreport.com/", "AnnualCreditReport.com"),
               ("https://www.identitytheft.gov/", "FTC: IdentityTheft.gov"),
               ("https://www.equifax.com/personal/credit-report-services/credit-freeze/", "Equifax: Credit freeze"),
               ("https://www.experian.com/help/credit-freeze/", "Experian: Credit freeze"),
               ("https://www.transunion.com/credit-freeze", "TransUnion: Credit freeze")]},

]

def _reviewed_text(g):
    import datetime
    d = datetime.date.fromisoformat(g.get("reviewed", GUIDES_REVIEWED))
    return f"{d.strftime('%B')} {d.day}, {d.year}"

def guide_body(g):
    toc = "".join(f'<li><a href="#{_qid(h)}">{h}</a></li>' for h, _ in g["sections"])
    secs = "".join(f'<section class="pv-sec" id="{_qid(h)}" aria-labelledby="{_qid(h)}-h"><h2 id="{_qid(h)}-h">{h}</h2>{b}</section>' for h, b in g["sections"])
    srcs = "".join(f'<li>{ext(u, t)}</li>' for u, t in g["sources"])
    others = "".join(f'<li><a href="../{o["slug"]}/">{o["title"]}</a></li>' for o in GUIDES if o is not g)
    return f'''
<section class="a-hero" aria-labelledby="g-h">
  <div class="wrap">
    <p class="h-eyebrow"><a class="g-crumb" href="../">Guides</a></p>
    <h1 id="g-h">{g["title"]}</h1>
  </div>
</section>
<section class="a-sec a-tint" aria-label="The guide">
  <div class="wrap pv-full">
    <aside class="pv-toc">
      <h2 class="g-toc-h">In this guide</h2>
      <nav aria-label="In this guide"><ol>{toc}</ol></nav>
    </aside>
    <div class="pv-body">
      <div class="g-answer"><p class="g-answer-label">The Short Answer</p><p>{g["answer"]}</p></div>
      {secs}
      <section class="pv-sec g-sources" aria-labelledby="src-{g["slug"]}"><h2 id="src-{g["slug"]}">Official sources</h2><ul>{srcs}</ul>
        <p class="g-note">Last reviewed {_reviewed_text(g)}. ChatRetiree is an independent service, not part of or approved by any government agency. This is general information, not legal or financial advice.</p></section>
      <section class="pv-sec" aria-labelledby="more-{g["slug"]}"><h2 id="more-{g["slug"]}">More guides</h2><ul>{others}</ul></section>
    </div>
  </div>
</section>'''

# ---------- Partner with us (/organizations/) ----------
# Kevin 2026-12-21: a page for groups that serve retirees (credit unions, retiree associations, aging services,
# senior living, libraries, churches). Rules: lead with the why, never talk down, no pricing or plan promises,
# no plain email addresses, name kinds of groups only (no agency or company names that could imply endorsement).
ORG_KINDS = [
    ("Credit unions and community banks", "Your members already trust you with their money. Give them a quick way to check a text or call that claims to be from you, or from anyone else."),
    ("Retired teacher and public employee groups", "Your members spent careers serving others. Help them get straight answers about Medicare, Social Security and retirement taxes."),
    ("Aging services and senior programs", "Give the people you serve a place to check something any time of day, with answers that point back to official help like 1‑800‑MEDICARE and SHIP counselors."),
    ("Senior living communities and senior centers", "One conversation can reach every resident or member, and families can share it too."),
    ("Public libraries", "Many libraries already teach tech and scam-safety classes. ChatRetiree and our free guides fit right in."),
    ("Churches and faith communities", "Older-adult ministries and parish nurses hear about scams first. Give them something simple to pass along."),
]

def orgs_body():
    kinds = "".join(f'<li>{I["tick"]}<div><h3>{h}</h3><p>{p}</p></div></li>' for h, p in ORG_KINDS)
    guides = "".join(f'<li><a href="../guides/{g["slug"]}/">{g["title"]}</a></li>' for g in GUIDES)
    return f'''
<section class="a-hero" aria-labelledby="org-h">
  <div class="wrap">
    <p class="h-eyebrow">Partner with Us</p>
    <h1 id="org-h">Help the people you serve cut through the noise.</h1>
    <p class="a-lead">Retirees know how to figure things out. What’s changed is the flood of fake texts, look-alike emails, robocalls and fine print. ChatRetiree makes the trustworthy answers easy to reach and quick to check, and we’d like to work with the groups people already trust.</p>
    <div class="h-actions"><a class="btn h-btn-light" href="#talk">Talk with us about partnering{I["arrow"]}</a><a class="btn h-btn-ghost" href="../assets/chatretiree-for-organizations.pdf" download>Download a one-page handout (PDF)</a></div>
  </div>
</section>

<section class="a-sec" aria-labelledby="org-what-h">
  <div class="wrap a-split">
    <h2 id="org-what-h">What ChatRetiree does</h2>
    <div class="a-prose">
      <p>It works like a knowledgeable friend in one simple chat. Someone can paste a text or email that feels off, or describe a call, and get a calm second look before they act. They can ask about Medicare, Social Security, taxes and other benefits in their own words and get plain answers. And if a scam already happened, it walks them through the next steps.</p>
      <p>It never calls anything “safe.” When it can’t tell, it says so and points to another way to check. The person always decides what to do.</p>
      <p><a class="h-link" href="../#help">See sample screens from the app{I["arrow"]}</a></p>
    </div>
  </div>
</section>

<section class="a-sec a-tint" id="try" aria-labelledby="org-try-h">
  <div class="wrap a-split">
    <h2 id="org-try-h">Try it yourself first</h2>
    <div class="a-prose">
      <p>The best way to see if ChatRetiree is right for your members is to use it. It’s free during the beta: type your email, get a code, and start right away. It works best on your phone, with nothing to download.</p>
      <p>Ask it something your members ask you, or paste in a text that looks off.</p>
      <p><a class="btn btn-primary" href="{APP_SIGN_IN}" rel="nofollow">Try it free{I["arrow"]}</a></p>
      <p>If every beta spot is taken, <a href="#talk">write to us</a> and we’ll save one for you.</p>
    </div>
  </div>
</section>

<section class="a-sec" aria-labelledby="org-who-h">
  <div class="wrap">
    <p class="h-eyebrow">Who It’s For</p>
    <h2 id="org-who-h">Groups we’d love to work with</h2>
    <ul class="a-promises">{kinds}</ul>
  </div>
</section>

<section class="a-sec a-tint" aria-labelledby="org-trust-h">
  <div class="wrap">
    <p class="h-eyebrow">Why You Can Trust It</p>
    <h2 id="org-trust-h">Built so you can recommend it with confidence</h2>
    <ul class="a-promises">
      <li>{I["tick"]}<div><h3>Official sources only</h3><p>Benefits answers come only from the official guides of the agency in charge, like Medicare, Social Security, the IRS or the VA. Scam warnings come from official sources like the FTC and the FBI. Every answer shows where it came from. <a href="../about/#src-h">See the full list</a>.</p></div></li>
      <li>{I["tick"]}<div><h3>Private by design</h3><p>We don’t keep the messages, pictures, links or questions people check. Private details like Social Security, Medicare and card numbers are hidden on the phone before anything is sent. <a href="../privacy/">Read our privacy policy</a>.</p></div></li>
      <li>{I["tick"]}<div><h3>Nothing about your members comes to you</h3><p>Partnering never means sharing what anyone checks or asks, with you or anyone else. We don’t keep it ourselves.</p></div></li>
      <li>{I["tick"]}<div><h3>Never for sale</h3><p>We never sell anyone’s information or pass it along to anyone who wants to market to them.</p></div></li>
      <li>{I["tick"]}<div><h3>Honest about its limits</h3><p>Answers are made with help from AI and can be wrong, so we say so plainly. For questions about someone’s own plan or benefits, we point them to free official help that can look at their situation.</p></div></li>
      <li>{I["tick"]}<div><h3>Made for older adults</h3><p>Large, readable text, big buttons, plain words, and it works in English and Spanish.</p></div></li>
    </ul>
  </div>
</section>

<section class="a-sec" aria-labelledby="org-how-h">
  <div class="wrap">
    <p class="h-eyebrow">How Partnering Works</p>
    <h2 id="org-how-h">Four simple steps, shaped around your members</h2>
    <ol class="a-promises a-steps">
      <li><span class="a-num" aria-hidden="true">1</span><div><h3>Reach out</h3><p>Send a short note with the form below. A real person on our team reads it and writes back.</p></div></li>
      <li><span class="a-num" aria-hidden="true">2</span><div><h3>Tell us about your members</h3><p>What they ask about most, the scams they’re running into, and how you already reach them, like a newsletter, a class, a members’ page or the front desk.</p></div></li>
      <li><span class="a-num" aria-hidden="true">3</span><div><h3>Plan it together</h3><p>We work out the simplest way to bring ChatRetiree to your members, in a way that fits how your group already works.</p></div></li>
      <li><span class="a-num" aria-hidden="true">4</span><div><h3>Share something helpful right away</h3><p>Our free guides and one-page handout are ready to link to, print or pass along today. And you can <a href="#try">try ChatRetiree yourself</a>.</p></div></li>
    </ol>
  </div>
</section>

<section class="a-sec a-tint" aria-labelledby="org-guides-h">
  <div class="wrap a-split">
    <h2 id="org-guides-h">Free guides you can share now</h2>
    <div class="a-prose">
      <p>Short, plain guides from official sources, good for a newsletter, a handout or a members’ page:</p>
      <ul class="a-src">{guides}</ul>
      <p>Want something to print or email? <a href="../assets/chatretiree-for-organizations.pdf" download>Download our one-page handout (PDF)</a>.</p>
    </div>
  </div>
</section>

<section class="h-end" aria-label="Talk with us">
  <div class="wrap">
    <div class="h-end-card" id="talk">
      <p class="h-eyebrow">Partner with Us</p>
      <h2>Let’s talk</h2>
      <p>Tell us a little about your organization and the people you serve. We’ll write back by email.</p>
      {contact_form("partner", "Talk with us about partnering", icon="handshake", open_=True)}
    </div>
  </div>
</section>
'''

def guides_index():
    cards = "".join(f'''<div class="c-card"><h2><a class="g-card-link" href="{g["slug"]}/">{g["title"]}</a></h2><p>{g["answer"].split(". ")[0].rstrip(".")}.</p>
      <a class="h-link" href="{g["slug"]}/" aria-hidden="true" tabindex="-1">Read the guide{I["arrow"]}</a></div>''' for g in GUIDES)
    return f'''
<section class="a-hero" aria-labelledby="gi-h">
  <div class="wrap">
    <p class="h-eyebrow">Guides</p>
    <h1 id="gi-h">Plain answers for the moments that matter.</h1>
    <p class="a-lead">Short guides to the questions we hear most, from official sources like the FTC and Social Security. No jargon, no alarm bells.</p>
  </div>
</section>
<section class="a-sec" aria-label="All guides">
  <div class="wrap"><a class="sg-band" href="../scams-going-around/"><span><b>Scams going around now</b>The latest official scam warnings, in plain words. Updated daily.</span>{I["arrow"]}</a></div>
  <div class="wrap c-grid">{cards}</div>
  <div class="wrap"><p class="app-more">Have a question of your own? See our <a href="../faq/">questions and answers</a>.</p></div>
</section>'''

def guide_ld(g):
    url = f"{SITE}guides/{g['slug']}/"
    return [{"@type": "Article", "@id": url + "#article", "headline": g["title"], "description": g["desc"], "url": url,
             "datePublished": g.get("reviewed", GUIDES_REVIEWED), "dateModified": g.get("reviewed", GUIDES_REVIEWED), "inLanguage": "en-US",
             "author": {"@id": SITE + "#org"}, "publisher": {"@id": SITE + "#org"}, "image": SITE + "assets/social-card.jpg",
             "abstract": g["answer"], "citation": [u for u, _ in g["sources"]], "mainEntityOfPage": {"@id": url + "#page"}},
            {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
              {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "guides/"},
              {"@type": "ListItem", "position": 3, "name": g["title"], "item": url}]}]

page("examples/check", "Is This Text a Scam? Sample Message Checks", "See how ChatRetiree checks a text, email, link or phone call that feels off, with the app’s answers to sample messages.",
     ex_page("check", "Check a message that feels off", "Paste a text or email, add a picture of your screen, or just tell us what happened. Here’s what ChatRetiree says back.", "Tap a sample to see what ChatRetiree says", CHECK_EX, "check"))
page("examples/medicare", "Medicare Questions Answered in Plain Words", "Sample Medicare questions, like whether Medicare pays for hearing aids or dental care, with ChatRetiree’s answers from the official Medicare guides.",
     ex_page("medicare", "Medicare questions", "Ask in your own words. Answers come only from official Medicare guides, explained in plain language.", "Tap a question to see the answer", MEDICARE_EX, "medicare"))
page("examples/scams", "Ask About a Scam: Sample Questions", "Sample questions about common scams, like gift card and bail scams, answered from official FTC, FBI, IRS, Social Security and HHS warnings.",
     ex_page("scams", "Scams going around", "We keep up with official scam warnings from the FTC, the FBI, the IRS, Social Security and the U.S. Department of Health and Human Services, and put them in plain words. You can also ask about a scam.", "Tap a question to see the answer", SCAM_EX, "scams"))
page("examples/trusted", "Ask Someone You Trust Before You Act", "See how ChatRetiree helps you send what you found to a family member or friend, so you can decide together.",
     ex_page("trusted", "Ask someone you trust", "Add a family member or friend in the app. After any check, one tap opens your own text or email app with a note to them, so you can decide together.", "Here’s how it looks", TRUSTED_EX, "trusted"))
page("", "ChatRetiree: Check a Scam Text, Get Medicare and Social Security Answers",
     "ChatRetiree is like a friend you can ask when a text, email or call doesn’t feel right, with plain answers about Medicare, Social Security and benefits from official sources. Now in beta: try it free.", HOME, schema=APP_LD)
page("privacy", "Privacy Policy", "How the ChatRetiree app handles your information.", privacy_body(), "privacy")
page("terms", "Terms of Use", "The terms for using the ChatRetiree app and website, in plain words.", terms_body(), "terms")
page("about", "About Us: Who We Are and Where Our Answers Come From", "ChatRetiree is an independent Minnesota company that helps retirees check messages for scams and understand Medicare and Social Security. Why we built it, and the official sources we use.", ABOUT, "about")
page("app", "Get the App", "ChatRetiree is coming soon to iPhone and Android. You can try the beta free now in your phone’s web browser, or ask us to tell you when the app is ready.", GETAPP, "app", APP_LD)
page("faq", "ChatRetiree Questions and Answers", "Straight answers about ChatRetiree: how it checks a text for scams, where its Medicare and Social Security answers come from, and how it keeps your information private.", faq_body(), "faq", FAQ_LD)
page("guides", "Guides: Scams, Social Security and Medicare in Plain Words", "Short, plain guides to common questions: is this text a scam, fake package delivery texts, what to do if you’ve been scammed, fake Social Security and Medicare calls, gift card and grandparent scams, fake virus warnings, and freezing your credit.", guides_index(), "guides")
for _g in GUIDES:
    page(f"guides/{_g['slug']}", _g["title"], _g["desc"], guide_body(_g), "guides", guide_ld(_g))
# "Scams going around": official warnings, refreshed daily by .github/workflows/scams-going-around.yml (tools/scams_page.py).
page(scams_page.SLUG, "Scams Going Around Now: Official Warnings in Plain Words",
     "The latest scam warnings from the FTC, the FBI, the IRS, Social Security and Medicare’s fraud investigators, in plain words, with a link to each original. Updated daily.",
     scams_page.body(I), scams_page.SLUG, scams_page.schema(SITE))
page("organizations", "Partner with Us: Help Retirees Spot Scams and Find Official Answers", "For credit unions, retiree groups, senior programs, senior living, libraries and churches: how ChatRetiree helps the people you serve check a scam and find official answers, and how partnering works.", orgs_body(), "organizations")
page("contact", "Contact Us", "Questions, ideas or something not working? Get in touch with the ChatRetiree team.", CONTACT, "contact")
page("bot", "About Our Page Checker", "ChatRetiree-SourceCheck reads a fixed list of official pages, most about once a week, so ChatRetiree’s answers stay current. What it reads, why, and how to reach us.", BOT)
page("404", "Page Not Found", "We couldn’t find that page.", NOT_FOUND)

# ---------- For search engines and AI answer engines ----------
# robots.txt welcomes every crawler, AI assistants included (this is a public, promotional site).
# Note: crawlers only read robots.txt at the root of a domain, so it takes effect once the site is on chatretiree.com.
def loc(path):
    return SITE if path == "" else f"{SITE}{path}/"

(ROOT / "robots.txt").write_text(
    "# ChatRetiree welcomes search engines and AI assistants.\n"
    "User-agent: *\nAllow: /\n\n"
    f"Sitemap: {SITE}sitemap.xml\n", encoding="utf-8")

# Only pages with a real review or update date get one: search engines stop trusting dates that change for no reason.
_DATES = {f"guides/{g['slug']}": g.get("reviewed", GUIDES_REVIEWED) for g in GUIDES}
_DATES[scams_page.SLUG] = scams_page._data().get("updated")
def _lastmod(path):
    return f"<lastmod>{_DATES[path]}</lastmod>" if _DATES.get(path) else ""

(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{loc(path)}</loc>{_lastmod(path)}</url>\n" for path, _, _ in sorted(PAGES, key=lambda x: (x[0] != "", x[0])))
    + "</urlset>\n", encoding="utf-8")

# llms.txt (llmstxt.org): a short, plain summary that AI assistants can read when someone asks about ChatRetiree.
def _section(prefix):
    return "".join(f"- [{t.replace(' · ChatRetiree', '')}]({loc(p)}): {d}\n" for p, t, d in PAGES if p.startswith(prefix) and p != "")
faq_lines = "".join(f"- {q} {_plain(a.split('</p>')[0])}\n" for _, items in FAQS for q, a in items)
(ROOT / "llms.txt").write_text(f"""# ChatRetiree

> {ORG["description"]} Slogan: "Always home. Always here to help." In beta and free to try, in the web browser: best on a phone, and works on a tablet or computer; join at {SITE}#join while spots last. Coming soon to iPhone and Android; not yet in the app stores.

Key facts:
- ChatRetiree is an independent service run by ChatRetiree LLC. It is not part of or approved by Medicare, Social Security, the VA, the IRS or any other government agency. It shares general information, not legal, medical, tax or financial advice. Answers are made with help from AI, which can make mistakes; users should confirm important details with the official source.
- Scam check: looks for common scam warning signs, checks links against Google Web Risk without opening them, and shows any official FTC, FBI, IRS, Social Security Inspector General or HHS scam warning a message looks like. It never calls a message "safe"; when it can't tell, it says so.
- Benefits answers come only from official government guides (Medicare & You and Medicare.gov guides, Social Security publications, IRS publications, VA.gov, and official pages for SNAP, LIHEAP heating help, Lifeline and housing). Bank and money scam answers come from Consumer Financial Protection Bureau and FDIC consumer pages. Each answer cites its source. Personal plan questions go to free official help such as 1-800-MEDICARE, SHIP counselors, Social Security or the VA.
- Privacy: ChatRetiree doesn't keep submitted messages, pictures, links or questions (only a record of the date, type and result for 90 days; Google, the AI provider, may keep the words and answers up to 55 days for misuse checks, and an authorized Google employee may look at ones its systems flag); the app looks for private numbers and hides them on the phone before anything is sent, but can miss some; information is never sold or shared for marketing.
- Works in English and Spanish.
- Contact: the form at {SITE}contact/

## Main pages
- [Home]({SITE}): What ChatRetiree does, with sample screens from the app.
{_section("about")}{_section("faq")}{_section("scams-going-around")}{_section("guides")}{_section("app")}{_section("organizations")}{_section("contact")}
## Samples from the app
{_section("examples/")}
## Common questions
{faq_lines}
## Policies
{_section("privacy")}{_section("terms")}""", encoding="utf-8")

print("built")
