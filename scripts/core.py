"""Shared layout, helpers and constants for the TotalExpress.com static build."""
import hashlib
import html
import json
import os

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SITE = "https://totalexpress.com"
SITE_NAME = "TotalExpress.com"
CONTENT_DATE = "2026-11-27"
ADSENSE = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6620975821265271" crossorigin="anonymous"></script>'
BANNER_URL = "https://web.works/contact"
BANNER_TEXT = "Contact, if you are interested in this website/domain name/Sponsorship/Advertisement/Partnership"

e = html.escape


def load(name):
    with open(os.path.join(ROOT_DIR, "data", name), encoding="utf-8") as fh:
        return json.load(fh)


def asset_version(rel):
    p = os.path.join(ROOT_DIR, rel)
    try:
        with open(p, "rb") as fh:
            return hashlib.md5(fh.read()).hexdigest()[:8]
    except OSError:
        return "1"


def depth_root(path):
    d = path.count("/")
    return "../" * d


def canonical(path):
    if path == "index.html":
        return SITE + "/"
    if path.endswith("/index.html"):
        return SITE + "/" + path[: -len("index.html")]
    return SITE + "/" + path


ICONS = {
    "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg>',
    "moon": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5Z"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>',
    "close": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M5 5l14 14M19 5 5 19"/></svg>',
    "parcel": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5z"/><path d="M3 7.5 12 12l9-4.5M12 12v9"/></svg>',
    "ltl": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="4" y="4" width="7" height="8"/><rect x="13" y="6" width="7" height="6"/><path d="M2 14h20M4 14v4M12 14v4M20 14v4M2 18h20"/></svg>',
    "ftl": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M2 5h12v10H2zM14 9h4l3 3v3h-7z"/><circle cx="6" cy="17.5" r="2"/><circle cx="17" cy="17.5" r="2"/></svg>',
    "ocean": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 14h18l-2.5 4.5h-13z"/><path d="M6 14V9h5v5M11 11h5v3"/><path d="M2 21c2 0 2-1 4-1s2 1 4 1 2-1 4-1 2 1 4 1 2-1 4-1"/></svg>',
    "air": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M2.5 13.5 21 7.5c1 0 1.2 1.4.3 1.8L11 14l-2.5 5.5H6.5L8 14.8l-4.5.9z"/></svg>',
    "vehicle": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 15v-3l2-5h14l2 5v3z"/><path d="M3 12h18"/><circle cx="7" cy="16.5" r="2"/><circle cx="17" cy="16.5" r="2"/></svg>',
    "moving": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/><rect x="9.5" y="13" width="5" height="7"/></svg>',
    "fulfillment": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M2 9 12 4l10 5v11H2z"/><path d="M6 20v-7h12v7M6 16h12"/></svg>',
    "customs": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="4" y="3" width="13" height="18" rx="1"/><path d="M8 8h5M8 12h5"/><circle cx="17" cy="17" r="4"/><path d="m15.5 17 1 1 2-2"/></svg>',
}

LOGO = ('<svg viewBox="0 0 40 40" aria-hidden="true"><rect x="2.5" y="2.5" width="35" height="35" rx="5" fill="var(--paper)" stroke="currentColor" stroke-width="3"/>'
        '<path d="M2.5 13h35" stroke="currentColor" stroke-width="3"/>'
        '<g fill="currentColor"><rect x="8" y="18" width="2" height="13"/><rect x="11.5" y="18" width="1" height="13"/><rect x="14" y="18" width="3" height="13"/><rect x="18.5" y="18" width="1" height="13"/><rect x="21" y="18" width="2" height="13"/><rect x="24.5" y="18" width="1" height="13"/><rect x="27" y="18" width="3" height="13"/><rect x="31" y="18" width="1" height="13"/></g>'
        '<rect x="7" y="6" width="9" height="3" fill="currentColor"/></svg>')

NAV = [
    ("track.html", "Track"),
    ("tools/", "Tools"),
    ("carriers/", "Carriers"),
    ("guides/", "Guides"),
    ("news.html", "News"),
    ("videos.html", "Videos"),
]
MORE = [
    ("business.html", "For business"),
    ("glossary.html", "Glossary"),
    ("support.html", "Support us"),
    ("contests.html", "Contests"),
    ("careers.html", "Careers"),
    ("advertise.html", "Advertise"),
    ("about.html", "About"),
    ("contact.html", "Contact"),
]


def header(root, active):
    items = []
    for href, label in NAV:
        cur = ' aria-current="page"' if active == href else ""
        items.append(f'<a href="{root}{href}"{cur}>{label}</a>')
    more = "".join(f'<a href="{root}{h}"' + (' aria-current="page"' if active == h else "") + f'>{l}</a>' for h, l in MORE)
    return f'''<div class="topbar"><a href="{BANNER_URL}" target="_blank" rel="noopener">{e(BANNER_TEXT)}</a></div>
<header class="site-header">
  <div class="wrap hdr">
    <a class="brand" href="{root or './'}" aria-label="TotalExpress.com home">{LOGO}<span>TotalExpress<span class="dotcom">.com</span></span></a>
    <nav class="nav" id="site-nav" aria-label="Main">
      {''.join(items)}
      <a class="nav-only-mobile" href="{root}quote.html">Get quotes</a>
      <div class="more"><button type="button" class="more-btn" aria-expanded="false" aria-haspopup="true">More</button><div class="more-menu">{more}</div></div>
      <button type="button" class="icon-btn nav-close" data-menu-close aria-label="Close menu">{ICONS['close']}</button>
    </nav>
    <div class="hdr-actions">
      <button type="button" class="icon-btn search-btn" data-search-open aria-label="Search the site">{ICONS['search']}<span class="lbl">Search</span><kbd>Ctrl K</kbd></button>
      <button type="button" class="icon-btn" data-theme-toggle aria-label="Switch to dark theme">{ICONS['moon']}</button>
      <a class="btn btn-primary btn-sm" href="{root}quote.html">Get quotes</a>
      <button type="button" class="icon-btn menu-btn" data-menu-open aria-expanded="false" aria-controls="site-nav" aria-label="Open menu">{ICONS['menu']}</button>
    </div>
  </div>
</header>'''


def footer(root):
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="{root or './'}">{LOGO}<span>TotalExpress<span class="dotcom">.com</span></span></a>
        <p class="muted small" style="margin-top:.8rem;max-width:36ch">An independent shipping command center: track any parcel, price any shipment and request freight quotes.</p>
        <form class="newsletter" data-form="newsletter" data-subject="TotalExpress newsletter signup" data-ok="You're on the list. Watch for the first issue.">
          <label class="visually-hidden" for="nl-email">Email address</label>
          <input id="nl-email" type="email" name="email" required placeholder="Email for the weekly shipping brief" autocomplete="email">
          <button class="btn btn-ink btn-sm" type="submit">Subscribe</button>
          <p class="form-status small" aria-live="polite"></p>
        </form>
      </div>
      <div><h4>Track &amp; tools</h4><ul>
        <li><a href="{root}track.html">Universal tracker</a></li>
        <li><a href="{root}tools/dimensional-weight-calculator.html">DIM weight</a></li>
        <li><a href="{root}tools/freight-class-calculator.html">Freight class</a></li>
        <li><a href="{root}tools/landed-cost-calculator.html">Landed cost</a></li>
        <li><a href="{root}tools/cbm-calculator.html">CBM &amp; containers</a></li>
        <li><a href="{root}tools/">All 13 tools</a></li></ul></div>
      <div><h4>Learn</h4><ul>
        <li><a href="{root}guides/">Guides</a></li>
        <li><a href="{root}news.html">Shipping news</a></li>
        <li><a href="{root}videos.html">Videos</a></li>
        <li><a href="{root}glossary.html">Glossary</a></li>
        <li><a href="{root}carriers/">Carrier directory</a></li></ul></div>
      <div><h4>Business &amp; community</h4><ul>
        <li><a href="{root}quote.html">Get freight quotes</a></li>
        <li><a href="{root}business.html">Lead partner program</a></li>
        <li><a href="{root}advertise.html">Advertise</a></li>
        <li><a href="{root}support.html">Support us</a></li>
        <li><a href="{root}contests.html">Contests</a></li>
        <li><a href="{root}careers.html">Careers</a></li></ul></div>
      <div><h4>Company</h4><ul>
        <li><a href="{root}about.html">About</a></li>
        <li><a href="{root}contact.html">Contact</a></li>
        <li><a href="{root}privacy.html">Privacy</a></li>
        <li><a href="{root}terms.html">Terms</a></li>
        <li><a href="{root}disclaimer.html">Trademark &amp; disclaimer</a></li>
        <li><a href="{root}sitemap.html">Sitemap</a></li></ul></div>
    </div>
    <div class="foot-note">
      <p class="mb-0">TotalExpress.com is independent. It is not affiliated with any carrier or with any business operating under the name "Total Express". Carrier names are used only to identify their official tracking pages. Calculator results are estimates for planning.</p>
      <p class="mb-0">© 2026 TotalExpress.com. Original content and tools; news headlines and videos belong to their publishers.</p>
    </div>
  </div>
</footer>
<div class="palette" id="palette" role="dialog" aria-modal="true" aria-label="Search">
  <div class="palette-box"><input type="search" placeholder="Search tools, carriers, guides, or paste a tracking number" aria-label="Search"><ul class="palette-list"></ul></div>
</div>
<div class="cookie" id="cookie" role="region" aria-label="Cookie notice">
  <p>We use cookies for ads (Google AdSense) and to remember your settings on this device. See the <a href="{root}privacy.html">privacy policy</a>.</p>
  <div class="btn-row"><button type="button" class="btn btn-ink btn-sm" data-cookie="ok">OK</button><a class="btn btn-sm" href="{root}privacy.html#choices">Choices</a></div>
</div>'''


def crumbs_html(root, crumbs):
    if not crumbs:
        return ""
    parts = [f'<a href="{root or "./"}">Home</a>']
    for href, label in crumbs[:-1]:
        parts.append(f'<a href="{root}{href}">{e(label)}</a>')
    parts.append(f'<span aria-current="page">{e(crumbs[-1][1])}</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<span aria-hidden="true">/</span>'.join(parts) + "</nav>"


def crumbs_schema(crumbs):
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}]
    for i, (href, label) in enumerate(crumbs, start=2):
        items.append({"@type": "ListItem", "position": i, "name": label, "item": canonical(href if not href.endswith("/") else href + "index.html")})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def faq_schema(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in faq]}


def strip_tags(s):
    import re
    return re.sub(r"<[^>]+>", "", s)


def faq_html(faq):
    return '<div class="faq">' + "".join(f"<details><summary>{e(q)}</summary><div><p>{a}</p></div></details>" for q, a in faq) + "</div>"


def page_head(root, crumbs, title, lede=""):
    return f'''<section class="page-head"><div class="wrap">{crumbs_html(root, crumbs)}<h1>{title}</h1>{f'<p class="lede">{lede}</p>' if lede else ''}</div></section>'''


def layout(path, title, desc, body, active=None, crumbs=None, schema=None, scripts=(), og_type="website", noindex=False, base_js=False):
    root = depth_root(path)
    v_css = asset_version("assets/css/site.css")
    js = ["assets/js/config.js", "assets/js/site.js"] + list(scripts)
    script_tags = "\n".join(f'<script src="{root}{s}?v={asset_version(s)}" defer></script>' for s in js)
    schemas = []
    if crumbs:
        schemas.append(crumbs_schema(crumbs))
    if schema:
        schemas.extend(schema if isinstance(schema, list) else [schema])
    ld = "\n".join('<script type="application/ld+json">' + json.dumps(s, ensure_ascii=False, separators=(",", ":")) + "</script>" for s in schemas)
    full_title = title if title.endswith(SITE_NAME) else f"{title} | {SITE_NAME}"
    can = canonical(path)
    robots = '<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
{BASE_JS if base_js else ""}
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{can}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{can}">
<meta property="og:image" content="{SITE}/assets/img/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#c9a27a">
<link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}assets/img/apple-touch-icon.png">
<link rel="manifest" href="{root}manifest.webmanifest">
<link rel="alternate" type="application/rss+xml" title="TotalExpress.com updates" href="{root}feed.xml">
<link rel="preload" href="{root}assets/fonts/archivo-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}assets/fonts/big-shoulders-display-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/css/site.css?v={v_css}">
<script>(function(){{try{{var t=localStorage.getItem("tx-theme");t=t?JSON.parse(t):(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light");document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}}})();</script>
{ADSENSE}
{ld}
</head>
<body data-root="{root}">
<a class="skip" href="#main">Skip to content</a>
{header(root, active)}
<main id="main">
{body}
</main>
{footer(root)}
<noscript><p class="wrap small">Forms and calculators need JavaScript. Everything else works without it.</p></noscript>
{script_tags}
</body>
</html>
'''


BASE_JS = '<script>document.write(\'<base href="\'+(/github\\.io$/.test(location.hostname)?"/"+location.pathname.split("/")[1]+"/":"/")+\'">\')</script>'


def label_widget(root, prefer=None, to_tracker=True, read_query=False, title_id="lbl-track"):
    attrs = ' data-label'
    if prefer:
        attrs += f' data-prefer="{prefer}"'
    if to_tracker:
        attrs += ' data-to-tracker'
    if read_query:
        attrs += ' data-read-query'
    return f'''<div class="label"{attrs}>
  <div class="label-row"><div><span class="lbl-k">From</span><span class="lbl-v">Any carrier, any country</span></div><div><span class="lbl-k">Service</span><span class="lbl-v">Track</span></div></div>
  <div class="label-row"><div><span class="lbl-k">To</span><span class="lbl-v">Wherever you're waiting</span></div><div><span class="lbl-k">Ref</span><span class="lbl-v">TX</span></div></div>
  <div class="route"><span class="route-code" aria-live="polite">TRACK</span><span class="route-meta">Matches<b>0</b></span></div>
  <div class="barcode"><svg aria-hidden="true" focusable="false"></svg><span class="stamp" hidden></span></div>
  <form class="label-field" autocomplete="off">
    <label class="lbl-k" for="{title_id}">Tracking number</label>
    <div class="track-row"><input id="{title_id}" class="track-input" name="n" inputmode="text" spellcheck="false" autocapitalize="characters" placeholder="Paste any tracking, container or AWB number"><button class="btn btn-primary" type="submit">Track</button></div>
  </form>
  <div class="label-foot"><span>Parcels, postal items, containers, air waybills</span><a href="{root}track.html">Track up to 40 at once</a></div>
</div>
<div class="results" data-results aria-live="polite"></div>'''


def related_list(root, items):
    return '<div class="guide-list">' + "".join(
        f'<a href="{root}{href}"><h3>{e(t)}</h3><p>{e(d)}</p></a>' for href, t, d in items) + "</div>"


COUNTRIES = ["United States", "Canada", "Mexico", "United Kingdom", "Ireland", "Germany", "France", "Netherlands", "Belgium", "Italy", "Spain", "Portugal", "Switzerland", "Austria", "Poland", "Czechia", "Sweden", "Denmark", "Norway", "Finland", "Greece", "Türkiye", "United Arab Emirates", "Saudi Arabia", "Qatar", "Israel", "Egypt", "Nigeria", "Kenya", "South Africa", "India", "Sri Lanka", "Pakistan", "Bangladesh", "Nepal", "China", "Hong Kong", "Taiwan", "Japan", "South Korea", "Singapore", "Malaysia", "Thailand", "Vietnam", "Indonesia", "Philippines", "Australia", "New Zealand", "Brazil", "Argentina", "Chile", "Colombia", "Peru", "Other"]


def country_options(selected=""):
    return "".join(f'<option{" selected" if c == selected else ""}>{e(c)}</option>' for c in COUNTRIES)
