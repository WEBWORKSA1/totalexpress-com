"""Main pages for TotalExpress.com."""
import datetime
from core import (e, layout, page_head, faq_html, faq_schema, label_widget, related_list, ICONS, SITE, SITE_NAME,
                  country_options, COUNTRIES, CONTENT_DATE)

MODES = [
    ("parcel", "Parcel / courier", "Boxes and envelopes up to 150 lb"),
    ("ltl", "LTL freight", "1–6 pallets on a shared truck"),
    ("ftl", "Full truckload", "Dry van, reefer or flatbed"),
    ("ocean", "Ocean freight", "FCL containers or LCL"),
    ("air", "Air freight", "Urgent or high-value cargo"),
    ("vehicle", "Vehicle shipping", "Cars, bikes, equipment"),
    ("moving", "Household move", "Local, long distance, international"),
    ("fulfillment", "Fulfillment / 3PL", "Storage, pick, pack and ship"),
    ("customs", "Customs brokerage", "Import and export clearance"),
]


def fmt_date(iso):
    if not iso:
        return "Recent"
    try:
        d = datetime.date.fromisoformat(iso[:10])
        return d.strftime("%d %b %Y")
    except ValueError:
        return "Recent"


def news_items_html(items, limit=None):
    out = []
    for it in items[:limit] if limit else items:
        out.append(f'<li data-cat="{e(it.get("cat", "Freight"))}"><span class="news-date">{fmt_date(it.get("date"))}</span>'
                   f'<a href="{e(it["url"])}" target="_blank" rel="noopener nofollow">{e(it["title"])}</a>'
                   f'<span class="news-src"><span class="tag">{e(it.get("cat", "Freight"))}</span>{e(it.get("source", ""))}</span></li>')
    return '<ul class="news-list">' + "".join(out) + "</ul>"


def video_card(v):
    return (f'<div class="video"><figure><button type="button" class="yt" data-id="{e(v["id"])}" aria-label="Play video: {e(v["title"])}"><span class="play">▶ Play</span></button>'
            f'<figcaption><b>{e(v["title"])}</b><span>{e(v["note"])}</span></figcaption></figure></div>')


def tools_manifest(root, tools, limit=None):
    rows = f'<tr><td><a href="{root}track.html">Universal tracker</a></td><td>Which carrier has my parcel, container or air waybill?</td><td><a class="btn btn-sm" href="{root}track.html">Open</a></td></tr>'
    for t in tools[:limit] if limit else tools:
        rows += f'<tr><td><a href="{root}tools/{t["slug"]}.html">{e(t["short"])}</a></td><td>{e(t["desc"])}</td><td><a class="btn btn-sm" href="{root}tools/{t["slug"]}.html">Open</a></td></tr>'
    return f'<div class="manifest"><table><thead><tr><th>Tool</th><th>What it answers</th><th></th></tr></thead><tbody>{rows}</tbody></table></div>'


def stats(data):
    posts = len(data["postal"])
    return dict(carriers=len(data["carriers"]), posts=posts, lines=len(data["oceanLines"]), airlines=len(data["airlines"]))


# ------------------------------------------------------------------ home
def build_home(write, data, tools, guides, news, videos):
    s = stats(data)
    root = ""
    chips = "".join(f'<a class="chip" href="quote.html?mode={m}">{ICONS[m]}{e(l)}</a>' for m, l, _ in MODES)
    faq = [
        ("Which carriers can TotalExpress track?", f"The tracker recognizes {s['carriers']} parcel and express carriers by number format, {s['posts']} national posts through the international S10 format, containers from {s['lines']} ocean lines, and air waybills from {s['airlines']} airlines. It then opens the carrier's official tracking page with your number."),
        ("Does TotalExpress show tracking events itself?", "No. We identify the carrier, check the number's check digit where the format has one, and send you to the carrier's own tracking page. That page always has the latest scans, and we never see your shipment details."),
        ("Are the calculators free?", "Yes, all 13 of them. They run in your browser, and nothing you type is sent anywhere unless you choose to request a quote."),
        ("How do freight quote requests work?", "Describe the shipment once. We pass your request to carriers, brokers or forwarders that serve your lane and mode, and they contact you with prices. You're under no obligation to book."),
        ("Is TotalExpress.com connected to a company called Total Express?", 'No. TotalExpress.com is an independent website, not affiliated with any carrier or business of that name. See the <a href="disclaimer.html">trademark and disclaimer page</a>.'),
    ]
    g6 = [(f"guides/{g['slug']}.html", g["title"], g["desc"]) for g in guides[:6]]
    body = f'''
<section class="hero kraft"><div class="wrap hero-grid">
  <div>
    <h1>Track any parcel. Price any shipment.</h1>
    <p class="lede">One box for every tracking number: parcels, postal items, ocean containers and air waybills. Then free tools to measure, price and quote whatever you ship next.</p>
    <ul class="hero-points"><li>{s['carriers']} carriers, {s['posts']} national posts, {s['lines']} ocean lines, {s['airlines']} airlines</li><li>Check digits validated before you leave</li><li>Official tracking page opens with your number copied</li></ul>
    <div class="btn-row"><a class="btn btn-ink" href="quote.html">Get freight quotes</a><a class="btn" href="tools/">Browse the tools</a></div>
  </div>
  <div>{label_widget(root, title_id="home-track")}</div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head"><div><h2>The shipping toolkit</h2><p class="muted">Every tool answers one question, runs in your browser, and can hand its numbers to a quote request.</p></div><a class="btn btn-sm" href="tools/">All tools</a></div>
  {tools_manifest(root, tools, 8)}
</div></section>

<section class="band kraft"><div class="wrap band-grid">
  <div>
    <h2>Moving freight or shipping in volume?</h2>
    <p style="font-size:1.12rem;max-width:48ch">Describe your shipment once. We match the request with carriers, brokers and forwarders that run your lane, and they come back to you with prices.</p>
    <div class="chips" style="margin-top:1rem">{chips}</div>
  </div>
  <div class="ticket">
    <h3>What you get</h3>
    <ul><li>Quotes for LTL, truckload, ocean, air, parcel accounts, vehicles, moves and fulfillment</li><li>One form instead of calling five brokers</li><li>No account, no fee, no obligation to book</li><li>Your details shared only with partners who can quote your lane</li></ul>
    <a class="btn btn-primary" href="quote.html" style="margin-top:.6rem">Start a quote request</a>
  </div>
</div></section>

<section class="section"><div class="wrap grid-2">
  <div><div class="sec-head"><h2>Shipping news</h2><a class="btn btn-sm" href="news.html">All news</a></div>{news_items_html(news["items"], 6)}<p class="small muted" style="margin-top:.6rem">Refreshed automatically from logistics publishers. Headlines link to the original articles.</p></div>
  <div><div class="sec-head"><h2>Guides</h2><a class="btn btn-sm" href="guides/">All guides</a></div><div class="guide-list" style="grid-template-columns:1fr">{"".join(f'<a href="{h}"><h3>{e(t)}</h3><p>{e(d)}</p></a>' for h, t, d in g6)}</div></div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head"><div><h2>Watch and learn</h2><p class="muted">Short videos on measuring, packing, customs forms and freight class.</p></div><a class="btn btn-sm" href="videos.html">Video library</a></div>
  <div class="video-grid">{"".join(video_card(v) for v in videos[:3])}</div>
</div></section>

<section class="section"><div class="wrap">
  <h2>Keep TotalExpress moving</h2>
  <div class="docks" style="margin-top:1.2rem">
    <a class="dock" href="support.html"><h3>Support us</h3><p>Fund the free tools, promotions, new hires and contest prizes.</p><span class="go">Give support</span></a>
    <a class="dock" href="contests.html"><h3>Contests</h3><p>Best Shipping Hack of the month, plus the Freight Class Challenge.</p><span class="go">Enter now</span></a>
    <a class="dock" href="careers.html"><h3>Careers</h3><p>Writers, analysts, developers and partnership sellers, remote.</p><span class="go">See roles</span></a>
    <a class="dock" href="advertise.html"><h3>Advertise</h3><p>Reach shippers, importers and online sellers while they plan shipments.</p><span class="go">Media options</span></a>
  </div>
</div></section>

<section class="section"><div class="wrap grid-2"><div><h2>Questions</h2><p class="muted">How the tracker and tools work, and how we keep them free.</p></div>{faq_html(faq)}</div></section>
'''
    schema = [faq_schema(faq),
              {"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": SITE + "/",
               "potentialAction": {"@type": "SearchAction", "target": SITE + "/track.html?n={search_term_string}", "query-input": "required name=search_term_string"}},
              {"@context": "https://schema.org", "@type": "Organization", "name": SITE_NAME, "url": SITE + "/", "logo": SITE + "/assets/img/apple-touch-icon.png"}]
    write("index.html", layout("index.html", "TotalExpress.com: track any parcel, price any shipment", "Universal package tracker for parcels, postal items, containers and air waybills, plus free shipping calculators and freight quotes in one place.", body, schema=schema, scripts=["assets/js/carriers.js", "assets/js/tracker.js"]))


# ------------------------------------------------------------------ tracker page
def build_track(write, data):
    s = stats(data)
    opts = '<option value="">Choose your country</option>' + "".join(
        f'<option value="{cc}">{e((data["carriers_by"][v["slug"]]["country"] if v.get("slug") else v["country"]))} ({cc})</option>'
        for cc, v in sorted(data["postal"].items(), key=lambda kv: (data["carriers_by"][kv[1]["slug"]]["country"] if kv[1].get("slug") else kv[1]["country"])))
    faq = [
        ("Why does the tracker show more than one carrier?", "Some formats are shared. A 12-digit number could be FedEx, DHL Paket or Purolator, for example. We rank matches by how distinctive the format is and whether a check digit passes. Your shipping email or receipt names the carrier if you're unsure."),
        ("What does \"check digit valid\" mean?", "International postal numbers, ocean container numbers and air waybills end in a check digit calculated from the other characters. If it matches, the number was almost certainly copied correctly."),
        ("Do you store my tracking numbers?", "Only in your own browser, so the history list works. Nothing is sent to our servers, and you can clear the history at any time."),
        ("My tracking hasn't updated in days. Is it lost?", 'Not necessarily. International parcels often go quiet for 5–10 days between export and arrival. Read <a href="guides/lost-package.html">what to do when a package is late or lost</a> for the exact steps and timings.'),
    ]
    formats = [("1Z + 16 characters", "UPS"), ("TBA + 12 digits", "Amazon Logistics"), ("22 digits starting 92–95", "USPS"), ("2 letters + 9 digits + 2 letters (e.g. RB123456785CN)", "National post of the last two letters (UPU S10)"),
               ("4 letters ending in U + 7 digits (e.g. MSKU1234565)", "Ocean container (ISO 6346)"), ("3-digit airline prefix + 8 digits", "Air waybill"), ("12 or 15 digits", "FedEx (also some DHL Paket, Purolator)"),
               ("10 digits", "DHL Express"), ("SF + 12–13 digits", "SF Express"), ("YT + 16 digits", "YunExpress"), ("LP + 14 digits", "Cainiao"), ("C or D + 14 digits / 1LS…", "OnTrac (incl. LaserShip)"), ("3S + 11–13 characters", "PostNL"), ("16 digits", "Canada Post")]
    body = page_head("", [("track.html", "Tracker")], "Universal package tracker", f"Paste up to 40 numbers. We'll identify the carrier, validate the number and send you to the official tracking page: {s['carriers']} carriers, {s['posts']} national posts, {s['lines']} ocean lines and {s['airlines']} airlines.") + f'''
<section class="section-tight"><div class="wrap article" style="padding-top:0">
  <div data-batch>
    <div class="panel">
      <label class="lab" for="batch" style="display:block;font-weight:700;margin-bottom:.4rem">Tracking numbers, one per line</label>
      <textarea id="batch" class="track-input" rows="5" style="text-transform:uppercase;font-size:1rem" spellcheck="false" placeholder="1Z999AA10123456784&#10;RB123456785CN&#10;MSKU1234565"></textarea>
      <div class="btn-row" style="margin-top:.8rem"><button type="button" class="btn btn-primary" data-batch-run>Identify carriers</button><button type="button" class="btn" data-batch-clear>Clear</button></div>
      <div class="field" style="margin-top:1rem;max-width:360px"><label for="home-cc">I'm receiving in</label><select id="home-cc" data-home>{opts}</select><span class="hint">Used to suggest your local post for international mail. Saved on this device only.</span></div>
    </div>
    <div data-batch-out aria-live="polite" style="margin-top:1rem"></div>
  </div>
  <aside class="aside">
    <div class="panel"><h3>Recent numbers</h3><div data-history></div></div>
    <div class="panel"><h3>Shipping something next?</h3><p class="small">Check billable weight before you buy the label.</p><a class="btn btn-sm" href="tools/dimensional-weight-calculator.html">DIM weight calculator</a></div>
  </aside>
</div></section>
<section class="section-tight"><div class="wrap grid-2">
  <div class="prose">
    <h2>Where to find your tracking number</h2>
    <ul><li><b>Shipping confirmation email</b> from the store. Search your inbox for "shipped" or "tracking".</li><li><b>Order page</b> on the marketplace: Amazon's Your Orders, eBay's Purchase history, AliExpress order details.</li><li><b>Receipt</b> from the post office or courier counter.</li><li><b>The label itself.</b> The number is printed under the main barcode.</li></ul>
    <h2>Number formats we recognize</h2>
    <table><tr><th>Format</th><th>Usually means</th></tr>{"".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in formats)}</table>
    <h2>Why tracking stops updating</h2>
    <ol><li><b>Label created, not yet scanned.</b> The seller printed a label but hasn't handed the parcel over yet.</li><li><b>Between countries.</b> International mail is scanned on export and again on arrival, often 5–10 days apart.</li><li><b>Carrier hand-off.</b> Economy services pass parcels to a local carrier or post, sometimes with a new number in the history.</li><li><b>Customs.</b> Holds happen when duties are due or paperwork is unclear. The carrier usually contacts the recipient.</li></ol>
  </div>
  <div><h2>Questions</h2>{faq_html(faq)}</div>
</div></section>'''
    write("track.html", layout("track.html", "Universal package tracker: any carrier, container or AWB", "Paste any tracking number to identify the carrier and open its official tracking page. Supports parcels, UPU postal items, ocean containers and air waybills, with check-digit validation.", body, active="track.html", crumbs=[("track.html", "Tracker")], schema=[faq_schema(faq)], scripts=["assets/js/carriers.js", "assets/js/tracker.js"]))


# ------------------------------------------------------------------ carriers
def build_carriers(write, data):
    cs = data["carriers"]
    regions = sorted({c["region"] for c in cs})
    rows = "".join(
        f'<tr data-region="{e(c["region"])}"><td><a href="{c["slug"]}.html">{e(c["name"])}</a><br><span class="small muted">{e(c["country"])}</span></td><td>{e(c["type"])}</td><td>{e(c["region"])}</td><td class="small">{e(c["formats"][0])}</td></tr>' for c in cs)
    by = data["carriers_by"]
    prow = ""
    for cc, v in sorted(data["postal"].items(), key=lambda kv: kv[0]):
        if v.get("slug"):
            c = by[v["slug"]]
            prow += f'<tr><td class="mono">{cc}</td><td><a href="{c["slug"]}.html">{e(c["name"])}</a></td><td>{e(c["country"])}</td><td><a href="{e(c["site"])}" target="_blank" rel="noopener">Official site</a></td></tr>'
        else:
            prow += f'<tr><td class="mono">{cc}</td><td>{e(v["name"])}</td><td>{e(v["country"])}</td><td><a href="{e(v["site"])}" target="_blank" rel="noopener">Official site</a></td></tr>'
    orow = "".join(f'<tr><td><b>{e(l["name"])}</b></td><td class="mono small">{", ".join(l["prefixes"])}</td><td><a href="{e(l["site"])}" target="_blank" rel="noopener">Tracking on the line\'s site</a></td></tr>' for l in data["oceanLines"])
    arow = "".join(f'<tr><td class="mono">{k}</td><td>{e(v["name"])}</td><td><a href="{e(v["site"])}" target="_blank" rel="noopener">Cargo site</a></td></tr>' for k, v in sorted(data["airlines"].items()))
    lrow = "".join(f'<tr><td><b>{e(l["name"])}</b></td><td>PRO number or bill of lading</td><td><a href="{e(l["site"])}" target="_blank" rel="noopener">Official site</a></td></tr>' for l in data["ltl"])
    body = page_head("../", [("carriers/", "Carriers")], "Carrier directory", "Parcel carriers, national posts, ocean lines, cargo airlines and LTL freight carriers: how their numbers look and where to track them officially.") + f'''
<section class="section-tight"><div class="wrap">
  <h2>Parcel and express carriers</h2>
  <div class="dir-tools"><label class="visually-hidden" for="cf">Filter carriers</label><input id="cf" type="search" placeholder="Filter by name or country" data-filter="#dir-parcel"><label class="visually-hidden" for="cr">Region</label><select id="cr" data-filter-region="#dir-parcel"><option value="">All regions</option>{"".join(f"<option>{e(r)}</option>" for r in regions)}</select></div>
  <div class="dir"><table id="dir-parcel"><thead><tr><th>Carrier</th><th>Type</th><th>Region</th><th>Typical number</th></tr></thead><tbody>{rows}</tbody></table></div>
</div></section>
<section class="section-tight"><div class="wrap">
  <h2>National posts by UPU country code</h2>
  <p class="muted prose">International postal items carry a 13-character S10 number. The last two letters are the country of the post that accepted it, such as RB123456789<b>CN</b>.</p>
  <div class="dir"><table><thead><tr><th>Code</th><th>Postal operator</th><th>Country</th><th>Tracking</th></tr></thead><tbody>{prow}</tbody></table></div>
</div></section>
<section class="section-tight"><div class="wrap grid-2">
  <div><h2>Ocean lines by container prefix</h2><p class="muted">The first four letters of a container number are the owner code. Leased containers (such as TGHU or TCNU) don't identify the line.</p><div class="dir"><table><thead><tr><th>Line</th><th>Prefixes</th><th>Tracking</th></tr></thead><tbody>{orow}</tbody></table></div></div>
  <div><h2>Cargo airlines by AWB prefix</h2><p class="muted">An air waybill's first three digits identify the airline.</p><div class="dir"><table><thead><tr><th>Prefix</th><th>Airline</th><th>Tracking</th></tr></thead><tbody>{arow}</tbody></table></div></div>
</div></section>
<section class="section-tight"><div class="wrap">
  <h2>US LTL freight carriers</h2><p class="muted prose">LTL shipments are tracked by PRO number on the carrier's own site. PRO formats are carrier-specific numbers, so check your bill of lading for the carrier name.</p>
  <div class="dir"><table><thead><tr><th>Carrier</th><th>Track with</th><th>Tracking</th></tr></thead><tbody>{lrow}</tbody></table></div>
</div></section>'''
    write("carriers/index.html", layout("carriers/index.html", "Carrier directory: parcel, postal, ocean, air and LTL", "How tracking numbers look for 40+ parcel carriers, 55 national posts, major ocean lines and cargo airlines, with links to each official tracking page.", body, active="carriers/", crumbs=[("carriers/", "Carriers")]))

    for c in cs:
        path = f"carriers/{c['slug']}.html"
        crumbs = [("carriers/", "Carriers"), (path, c["name"])]
        peers = [p for p in cs if p["region"] == c["region"] and p["slug"] != c["slug"]][:6]
        track_url = c.get("track") and c["track"].replace("{n}", "") or c.get("trackPage") or c["site"]
        faq = [
            (f"How do I track a {c['name']} package?", f"Paste the number into the tracker on this page. If it matches {c['name']}'s format, the button opens {c['name']}'s official tracking page with your number filled in or copied to the clipboard."),
            (f"What does a {c['name']} tracking number look like?", " ".join(c["formats"]) + "."),
            (f"Is TotalExpress.com part of {c['name']}?", f"No. TotalExpress.com is an independent site. We link to {c['name']}'s official tracking page and aren't affiliated with or endorsed by {c['name']}. For claims or delivery changes, contact {c['name']} directly."),
        ]
        body = page_head("../", crumbs, f"{e(c['name'])} tracking", f"Identify a {e(c['name'])} number and open the official tracking page. {e(c['type'])}, {e(c['country'])}.") + f'''
<section class="section-tight"><div class="wrap article" style="padding-top:0">
  <div>{label_widget("../", prefer=c["slug"], to_tracker=False, title_id="c-track")}
    <div class="prose" style="margin-top:2rem">
      <h2>About {e(c['name'])}</h2><p>{e(c['about'])}</p>
      <h2>Tracking number formats</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in c["formats"])}</ul>
      <h2>Tips</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in c["tips"])}</ul>
      <h2>If tracking stops updating</h2><p>Allow one business day after "label created" for the first scan. For international items, a gap of several days between export and arrival is normal. If there's no movement for 7 business days domestically, or 15 internationally, contact the sender first. They hold the contract with {e(c['name'])} and can open a trace.</p>
    </div>
    <h2 style="margin-top:2rem">Questions</h2>{faq_html(faq)}
  </div>
  <aside class="aside">
    <div class="panel"><h3>Official links</h3><ul class="list-plain small"><li><a href="{e(c['site'])}" target="_blank" rel="noopener">{e(c['name'])} website</a></li><li><a href="{e(track_url)}" target="_blank" rel="noopener">Official tracking page</a></li></ul><p class="small muted mb-0">We aren't affiliated with {e(c['name'])}.</p></div>
    <div class="panel"><h3>Other carriers in {e(c['region'])}</h3><ul class="list-plain small">{"".join(f'<li><a href="{p["slug"]}.html">{e(p["name"])}</a></li>' for p in peers)}</ul></div>
    <div class="panel"><h3>Shipping in volume?</h3><p class="small">Get quotes for business parcel accounts and freight.</p><a class="btn btn-sm btn-primary" href="../quote.html?mode=parcel">Get quotes</a></div>
  </aside>
</div></section>'''
        write(path, layout(path, f"{c['name']} tracking: number formats and official link", f"Track a {c['name']} package: recognize {c['name']} tracking number formats and open the official tracking page. Tips for {c['name']} deliveries.", body, active="carriers/", crumbs=crumbs, schema=[faq_schema(faq)], scripts=["assets/js/carriers.js", "assets/js/tracker.js"]))


# ------------------------------------------------------------------ quote funnel
def build_quote(write):
    modes = "".join(f'<label class="mode"><input type="radio" name="Mode" value="{m}" required>{ICONS[m]}<b>{e(l)}</b><span>{e(d)}</span></label>' for m, l, d in MODES)
    loc = "".join(f"<option>{x}</option>" for x in ["Business with loading dock", "Business without dock", "Residence", "Port or terminal", "Warehouse / 3PL", "Construction site", "Trade show", "Other"])
    classes = "".join(f"<option>{c}</option>" for c in ["Not sure", "50", "55", "60", "65", "70", "77.5", "85", "92.5", "100", "110", "125", "150", "175", "200", "250", "300", "400", "500"])
    body = page_head("", [("quote.html", "Get quotes")], "Get freight and shipping quotes", "Five short steps. Carriers, brokers and forwarders that serve your lane reply with prices. Free, with no obligation to book.") + f'''
<section class="section-tight"><div class="wrap article" style="padding-top:0">
<div>
<ol class="steps" aria-label="Progress"><li>Shipment type</li><li>Route</li><li>Details</li><li>Timing</li><li>Contact</li></ol>
<form id="quote-form" data-form="quote" data-custom data-subject="TotalExpress lead" novalidate>
  <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
  <fieldset class="step panel" data-step="1"><legend><h2 class="mt-0">What are you shipping?</h2></legend>
    <div class="modes" role="radiogroup">{modes}</div>
    <div class="step-nav"><span></span><button type="button" class="btn btn-primary" data-next>Continue</button></div>
  </fieldset>
  <fieldset class="step panel" data-step="2" hidden><legend><h2 class="mt-0">Where is it going?</h2></legend>
    <div class="form-grid">
      <div class="field"><label for="q-oc">Origin country</label><select id="q-oc" name="Origin country" required>{country_options("United States")}</select></div>
      <div class="field"><label for="q-o">Origin city or postal code</label><input id="q-o" type="text" name="Origin city or postal code" required autocomplete="off" placeholder="Chicago, IL 60607"></div>
      <div class="field full"><label for="q-ol">Pickup location</label><select id="q-ol" name="Pickup location">{loc}</select></div>
      <div class="field"><label for="q-dc">Destination country</label><select id="q-dc" name="Destination country" required>{country_options("United States")}</select></div>
      <div class="field"><label for="q-d">Destination city or postal code</label><input id="q-d" type="text" name="Destination city or postal code" required autocomplete="off" placeholder="Dallas, TX 75201"></div>
      <div class="field full"><label for="q-dl">Delivery location</label><select id="q-dl" name="Delivery location">{loc}</select></div>
    </div>
    <div class="step-nav"><button type="button" class="btn" data-back>Back</button><button type="button" class="btn btn-primary" data-next>Continue</button></div>
  </fieldset>
  <fieldset class="step panel" data-step="3" hidden><legend><h2 class="mt-0">Tell us about <span data-mode-label>your shipment</span></h2></legend>
    <div class="form-grid">
      <div class="field full"><label for="q-c">What is it?</label><input id="q-c" type="text" name="Commodity" required placeholder="e.g. boxed office chairs, auto parts, household goods"></div>
      <div class="field full" data-modes="parcel ltl air"><label for="q-us">Units</label><select id="q-us" name="Unit system"><option>Imperial (in, lb)</option><option>Metric (cm, kg)</option></select></div>
      <div class="field" data-modes="parcel ltl air"><label for="q-p">Pieces or pallets</label><input id="q-p" type="number" name="Pieces" min="1" value="1"></div>
      <div class="field" data-modes="parcel ltl ftl ocean air"><label for="q-w">Total weight</label><input id="q-w" type="number" name="Total weight" min="0" step="any" required></div>
      <div class="field" data-modes="parcel ltl air"><label for="q-l">Length (each)</label><input id="q-l" type="number" name="Length" min="0" step="any"></div>
      <div class="field" data-modes="parcel ltl air"><label for="q-wi">Width (each)</label><input id="q-wi" type="number" name="Width" min="0" step="any"></div>
      <div class="field" data-modes="parcel ltl air"><label for="q-h">Height (each)</label><input id="q-h" type="number" name="Height" min="0" step="any"></div>
      <div class="field" data-modes="parcel"><label for="q-pv">Parcels per month</label><select id="q-pv" name="Parcels per month"><option>Just this one</option><option>Under 100</option><option>100–500</option><option>500–2,000</option><option>2,000–10,000</option><option>10,000+</option></select></div>
      <div class="field" data-modes="ltl"><label for="q-pt">Pallet type</label><select id="q-pt" name="Pallet type"><option>Standard 48 × 40 in</option><option>EUR 120 × 80 cm</option><option>Crate</option><option>Loose boxes</option><option>Other</option></select></div>
      <div class="field" data-modes="ltl"><label for="q-fc">Freight class</label><select id="q-fc" name="Freight class">{classes}</select><span class="hint"><a href="tools/freight-class-calculator.html" target="_blank">Work it out</a></span></div>
      <div class="field" data-modes="ltl"><label for="q-st">Stackable?</label><select id="q-st" name="Stackable"><option>Yes</option><option>No</option></select></div>
      <div class="field full" data-modes="ltl"><span class="lab">Extra services</span><div class="checks">{"".join(f'<label class="check"><input type="checkbox" name="Accessorials" value="{x}"> {x}</label>' for x in ["Liftgate at pickup", "Liftgate at delivery", "Residential pickup", "Residential delivery", "Inside delivery", "Appointment", "Limited access"])}</div></div>
      <div class="field" data-modes="ftl"><label for="q-eq">Equipment</label><select id="q-eq" name="Equipment"><option>Dry van</option><option>Reefer</option><option>Flatbed</option><option>Step deck</option><option>Power only</option><option>Not sure</option></select></div>
      <div class="field" data-modes="ftl"><label for="q-tp">Temperature (reefer)</label><input id="q-tp" type="text" name="Temperature" placeholder="e.g. 34–38 °F"></div>
      <div class="field" data-modes="ocean"><label for="q-ol2">Load</label><select id="q-ol2" name="Ocean load"><option>FCL (full container)</option><option>LCL (shared container)</option><option>Not sure</option></select></div>
      <div class="field" data-modes="ocean"><label for="q-ct">Container</label><select id="q-ct" name="Container type"><option>20′ standard</option><option>40′ standard</option><option>40′ high cube</option><option>Reefer</option><option>Not sure</option></select></div>
      <div class="field" data-modes="ocean"><label for="q-cn">Containers</label><input id="q-cn" type="number" name="Containers" min="0" value="1"></div>
      <div class="field" data-modes="ocean"><label for="q-cbm">Volume (CBM)</label><input id="q-cbm" type="number" name="Volume (CBM)" min="0" step="any"></div>
      <div class="field" data-modes="ocean"><label for="q-inc">Incoterm</label><select id="q-inc" name="Incoterm"><option>Not sure</option><option>EXW</option><option>FCA</option><option>FOB</option><option>CFR</option><option>CIF</option><option>DAP</option><option>DDP</option></select></div>
      <div class="field" data-modes="air"><label for="q-dg">Dangerous goods</label><select id="q-dg" name="Dangerous goods"><option>None</option><option>Lithium batteries</option><option>Other DG / hazmat</option><option>Not sure</option></select></div>
      <div class="field" data-modes="air"><label for="q-sl">Service</label><select id="q-sl" name="Air service"><option>Standard / consolidated</option><option>Express / next flight out</option><option>Charter</option></select></div>
      <div class="field" data-modes="vehicle"><label for="q-v">Year, make and model</label><input id="q-v" type="text" name="Vehicle" required placeholder="2021 Tesla Model X"></div>
      <div class="field" data-modes="vehicle"><label for="q-vr">Runs and drives?</label><select id="q-vr" name="Runs"><option>Yes</option><option>No</option></select></div>
      <div class="field" data-modes="vehicle"><label for="q-vt">Transport</label><select id="q-vt" name="Transport type"><option>Open carrier</option><option>Enclosed carrier</option><option>Not sure</option></select></div>
      <div class="field" data-modes="moving"><label for="q-hs">Home size</label><select id="q-hs" name="Home size"><option>Studio</option><option>1 bedroom</option><option>2 bedrooms</option><option>3 bedrooms</option><option>4+ bedrooms</option><option>Office</option></select></div>
      <div class="field" data-modes="moving"><span class="lab">Services</span><div class="checks">{"".join(f'<label class="check"><input type="checkbox" name="Move services" value="{x}"> {x}</label>' for x in ["Packing", "Storage", "Car shipping", "Piano / specialty items"])}</div></div>
      <div class="field" data-modes="fulfillment"><label for="q-om">Orders per month</label><select id="q-om" name="Orders per month"><option>Under 500</option><option>500–2,000</option><option>2,000–10,000</option><option>10,000+</option></select></div>
      <div class="field" data-modes="fulfillment"><label for="q-sku">SKUs</label><input id="q-sku" type="number" name="SKUs" min="0"></div>
      <div class="field" data-modes="fulfillment"><label for="q-sp">Storage (pallets)</label><input id="q-sp" type="number" name="Storage pallets" min="0"></div>
      <div class="field" data-modes="fulfillment"><label for="q-ch">Sales channels</label><input id="q-ch" type="text" name="Sales channels" placeholder="Shopify, Amazon, wholesale"></div>
      <div class="field" data-modes="customs"><label for="q-ie">Import or export</label><select id="q-ie" name="Direction"><option>Import</option><option>Export</option><option>Both</option></select></div>
      <div class="field" data-modes="customs"><label for="q-hc">HS code (if known)</label><input id="q-hc" type="text" name="HS code"></div>
      <div class="field" data-modes="customs ocean air parcel"><label for="q-val">Declared value</label><input id="q-val" type="number" name="Declared value" min="0" step="any"></div>
      <div class="field" data-modes="customs ocean air parcel"><label for="q-cur">Currency</label><input id="q-cur" type="text" name="Currency" value="USD" maxlength="3"></div>
    </div>
    <div class="step-nav"><button type="button" class="btn" data-back>Back</button><button type="button" class="btn btn-primary" data-next>Continue</button></div>
  </fieldset>
  <fieldset class="step panel" data-step="4" hidden><legend><h2 class="mt-0">When does it move?</h2></legend>
    <div class="form-grid">
      <div class="field"><label for="q-rd">Ready date</label><input id="q-rd" type="date" name="Ready date"></div>
      <div class="field"><label for="q-fr">How often</label><select id="q-fr" name="Frequency" required><option>One time</option><option>Weekly</option><option>Several times a week</option><option>Monthly</option><option>Ongoing contract</option></select></div>
      <div class="field"><label for="q-sm">Shipments per month (if regular)</label><input id="q-sm" type="number" name="Shipments per month" min="0"></div>
      <div class="field"><label for="q-bg">Target budget (optional)</label><input id="q-bg" type="text" name="Target budget" placeholder="e.g. under $900"></div>
      <div class="field full"><label for="q-nt">Anything else carriers should know?</label><textarea id="q-nt" name="Notes" rows="3" placeholder="Hours, access, special handling"></textarea></div>
    </div>
    <div class="step-nav"><button type="button" class="btn" data-back>Back</button><button type="button" class="btn btn-primary" data-next>Continue</button></div>
  </fieldset>
  <fieldset class="step panel" data-step="5" hidden><legend><h2 class="mt-0">Where should quotes go?</h2></legend>
    <div class="form-grid">
      <div class="field"><label for="q-n">Full name</label><input id="q-n" type="text" name="Name" required autocomplete="name"></div>
      <div class="field"><label for="q-co">Company (optional)</label><input id="q-co" type="text" name="Company" autocomplete="organization"></div>
      <div class="field"><label for="q-e">Email</label><input id="q-e" type="email" name="email" required autocomplete="email"></div>
      <div class="field"><label for="q-ph">Phone</label><input id="q-ph" type="tel" name="Phone" autocomplete="tel"></div>
      <div class="field"><label for="q-pc">Preferred contact</label><select id="q-pc" name="Preferred contact"><option>Email</option><option>Phone</option><option>WhatsApp</option></select></div>
    </div>
    <details style="margin:1rem 0"><summary><b>Review your answers</b></summary><div data-review style="margin-top:.6rem"></div></details>
    <label class="consent"><input type="checkbox" name="Consent" value="Agreed to share with matched partners" required> <span>I agree that TotalExpress.com may share this request with carriers, brokers or forwarders so they can contact me with quotes. See the <a href="privacy.html">privacy policy</a>.</span></label>
    <label class="consent" style="margin-top:.6rem"><input type="checkbox" name="Updates" value="Yes"> <span>Send me the weekly shipping brief (optional).</span></label>
    <div class="step-nav"><button type="button" class="btn" data-back>Back</button><button type="submit" class="btn btn-primary">Send my quote request</button></div>
    <p class="form-status" aria-live="polite"></p>
  </fieldset>
</form>
<div id="quote-done" class="success" hidden>
  <h3>Request sent</h3>
  <p>Your reference is <b class="mono" data-ref></b>. Keep it handy if a partner calls.</p>
  <h4>What happens next</h4>
  <ol><li>We check the request and match it to partners that serve your lane and mode.</li><li>Matched partners contact you by your preferred method with prices and transit times.</li><li>Compare and book directly with the partner you choose. TotalExpress.com never charges shippers.</li></ol>
  <div class="btn-row"><a class="btn" href="track.html">Back to the tracker</a><a class="btn" href="tools/">More tools</a></div>
</div>
</div>
<aside class="aside">
  <div class="panel"><h3>Why use one form</h3><ul class="small"><li>Brokers and carriers see a complete request, so quotes come back accurate.</li><li>Answers save as you go on this device.</li><li>No account and no fee.</li></ul></div>
  <div class="panel"><h3>Get your numbers right</h3><ul class="list-plain small"><li><a href="tools/freight-class-calculator.html">Freight class calculator</a></li><li><a href="tools/cbm-calculator.html">CBM calculator</a></li><li><a href="tools/chargeable-weight-calculator.html">Air chargeable weight</a></li><li><a href="tools/pallet-calculator.html">Pallet calculator</a></li></ul></div>
  <div class="panel"><h3>Are you a carrier or broker?</h3><p class="small">Receive requests like this one.</p><a class="btn btn-sm" href="business.html#partners">Become a lead partner</a></div>
</aside>
</div></section>'''
    write("quote.html", layout("quote.html", "Get freight and shipping quotes: LTL, FTL, ocean, air", "Request quotes for LTL, full truckload, ocean, air freight, parcel accounts, vehicle shipping, moves, fulfillment and customs brokerage with one free form.", body, active="quote.html", crumbs=[("quote.html", "Get quotes")], scripts=["assets/js/quote.js"]))


# ------------------------------------------------------------------ business
def build_business(write):
    types = ["Asset-based carrier", "Freight broker", "Freight forwarder / NVOCC", "3PL / fulfillment", "Customs broker", "Auto transport", "Moving company", "Parcel reseller / platform"]
    modes = [l for _, l, _ in MODES]
    body = page_head("", [("business.html", "For business")], "For business", "Two ways to work with TotalExpress.com: shippers can request a pricing program, and carriers, brokers and forwarders can buy qualified shipment requests.") + f'''
<section class="section-tight"><div class="wrap grid-2">
  <div class="prose"><h2>Ship regularly? Get a pricing program</h2>
  <p>If you ship more than a few parcels or pallets a week, list prices are the wrong benchmark. Tell us your volume, lanes and current carriers. We'll connect you with providers that can offer contract rates, better DIM divisors and accessorial caps, and you decide whether to switch.</p>
  <ul><li>Parcel accounts for e-commerce and B2B</li><li>LTL and truckload contracts</li><li>Ocean and air programs for importers</li><li>Fulfillment and 3PL proposals</li></ul></div>
  <div class="panel">
    <form class="form" data-form="pricing-program" data-subject="TotalExpress pricing program request" data-success="#pp-ok">
      <div class="form-grid">
        <div class="field"><label for="b-n">Your name</label><input id="b-n" name="Name" required autocomplete="name"></div>
        <div class="field"><label for="b-c">Company</label><input id="b-c" name="Company" required autocomplete="organization"></div>
        <div class="field"><label for="b-e">Work email</label><input id="b-e" type="email" name="email" required autocomplete="email"></div>
        <div class="field"><label for="b-p">Phone</label><input id="b-p" type="tel" name="Phone" autocomplete="tel"></div>
        <div class="field"><label for="b-s">Monthly shipping spend</label><select id="b-s" name="Monthly spend"><option>Under $2,000</option><option>$2,000–$10,000</option><option>$10,000–$50,000</option><option>$50,000+</option></select></div>
        <div class="field"><label for="b-w">Website</label><input id="b-w" type="url" name="Website" placeholder="https://"></div>
        <div class="field full"><span class="lab">Modes</span><div class="checks">{"".join(f'<label class="check"><input type="checkbox" name="Modes" value="{e(m)}"> {e(m)}</label>' for m in modes)}</div></div>
        <div class="field full"><label for="b-cc">Current carriers and main lanes</label><textarea id="b-cc" name="Current setup" rows="3"></textarea></div>
      </div>
      <button class="btn btn-primary" type="submit">Request a pricing program</button><p class="form-status" aria-live="polite"></p>
    </form>
    <div id="pp-ok" class="success" hidden><h3>Request received</h3><p>We'll review your volume and lanes and follow up by email.</p></div>
  </div>
</div></section>

<section class="section kraft band" id="partners"><div class="wrap">
  <h2>Lead partner program</h2>
  <p style="max-width:62ch;font-size:1.1rem">Carriers, brokers, forwarders, 3PLs, customs brokers, auto transporters and movers can receive shipment requests from TotalExpress.com visitors, filtered by mode, lane and size.</p>
  <ol class="steps" style="margin-top:1.4rem;grid-template-columns:repeat(4,1fr)"><li class="on">Shipper requests a quote</li><li>We screen and de-duplicate</li><li>Matched to up to 3 partners</li><li>Partners contact the shipper</li></ol>
</div></section>

<section class="section-tight"><div class="wrap grid-2">
  <div class="prose"><h2>What a lead includes</h2>
  <ul><li>Mode, origin and destination (city or postal code), and location types</li><li>Weight, dimensions, pieces, class, container type or vehicle, depending on mode</li><li>Ready date, frequency and monthly volume</li><li>Name, email, phone, preferred contact, and recorded consent to be contacted</li></ul>
  <h2>How pricing works</h2><p>Leads are priced per request by mode and lane. Choose shared (up to three partners) or exclusive. Ask for the current rate card with the form. Volume caps and filters, such as minimum weight, lanes and equipment, keep you from paying for freight you can't move.</p>
  <h2>Quality rules</h2><ul><li>Duplicate and test submissions are filtered out before delivery.</li><li>Shippers give consent on the form, and partners must honour opt-outs.</li><li>Leads that turn out invalid (wrong number, fake details) are credited.</li></ul></div>
  <div class="panel">
    <form class="form" data-form="lead-partner" data-subject="TotalExpress lead partner application" data-success="#lp-ok">
      <div class="form-grid">
        <div class="field"><label for="p-co">Company</label><input id="p-co" name="Company" required></div>
        <div class="field"><label for="p-n">Contact name</label><input id="p-n" name="Name" required></div>
        <div class="field"><label for="p-e">Email</label><input id="p-e" type="email" name="email" required></div>
        <div class="field"><label for="p-p">Phone</label><input id="p-p" type="tel" name="Phone"></div>
        <div class="field"><label for="p-t">Partner type</label><select id="p-t" name="Partner type">{"".join(f"<option>{t}</option>" for t in types)}</select></div>
        <div class="field"><label for="p-l">Leads per month you can handle</label><select id="p-l" name="Lead capacity"><option>Up to 25</option><option>25–100</option><option>100–500</option><option>500+</option></select></div>
        <div class="field full"><span class="lab">Modes you serve</span><div class="checks">{"".join(f'<label class="check"><input type="checkbox" name="Modes served" value="{e(m)}"> {e(m)}</label>' for m in modes)}</div></div>
        <div class="field full"><label for="p-r">Lanes or regions</label><input id="p-r" name="Lanes" placeholder="e.g. US Midwest ↔ Southeast; China → US West Coast"></div>
        <div class="field"><label for="p-mc">MC / DOT / licence number (optional)</label><input id="p-mc" name="Authority number"></div>
        <div class="field"><label for="p-w">Website</label><input id="p-w" type="url" name="Website" placeholder="https://"></div>
        <div class="field full"><label for="p-m">Anything else</label><textarea id="p-m" name="Notes" rows="3"></textarea></div>
      </div>
      <button class="btn btn-primary" type="submit">Apply to become a partner</button><p class="form-status" aria-live="polite"></p>
    </form>
    <div id="lp-ok" class="success" hidden><h3>Application received</h3><p>We'll send the rate card and onboarding steps by email.</p></div>
  </div>
</div></section>'''
    write("business.html", layout("business.html", "For business: pricing programs and the lead partner program", "Shippers can request contract pricing programs. Carriers, brokers, forwarders and 3PLs can receive qualified freight and shipping leads by mode and lane.", body, active="business.html", crumbs=[("business.html", "For business")]))


# ------------------------------------------------------------------ news
def build_news(write, news):
    cats = sorted({i.get("cat", "Freight") for i in news["items"]})
    chips = '<button type="button" class="chip" data-cat-btn="" aria-pressed="true">All</button>' + "".join(f'<button type="button" class="chip" data-cat-btn="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in cats)
    updated = fmt_date(news.get("updated"))
    body = page_head("", [("news.html", "News")], "Shipping and logistics news", f"Headlines from logistics publishers, refreshed automatically several times a day. Last updated {updated}.") + f'''
<section class="section-tight"><div class="wrap">
  <div class="chips" data-cat-filter="#news-list" style="margin-bottom:1rem">{chips}</div>
  <div id="news-list">{news_items_html(news["items"])}</div>
  <p class="small muted" style="margin-top:1rem">Headlines and links belong to their publishers; select one to read the full story on the publisher's site. TotalExpress.com isn't responsible for third-party content.</p>
</div></section>'''
    write("news.html", layout("news.html", "Shipping and logistics news, updated daily", "Latest parcel, freight, ocean, air cargo and trade news headlines from logistics publishers, refreshed automatically.", body, active="news.html", crumbs=[("news.html", "News")]))


# ------------------------------------------------------------------ videos
def build_videos(write, videos):
    topics = []
    for v in videos:
        if v["topic"] not in topics:
            topics.append(v["topic"])
    sec = "".join(f'<section class="section-tight"><div class="wrap"><h2>{e(t)}</h2><div class="video-grid">{"".join(video_card(v) for v in videos if v["topic"] == t)}</div></div></section>' for t in topics)
    body = page_head("", [("videos.html", "Videos")], "Shipping video library", "Hand-picked explainers on measuring, packing, customs paperwork and freight. Videos load from YouTube only when you press play.") + sec + '<section class="section-tight"><div class="wrap"><p class="small muted">Videos are embedded from YouTube and belong to their creators. Have a video we should feature? <a href="contact.html">Suggest it</a>.</p></div></section>'
    write("videos.html", layout("videos.html", "Shipping video library: packing, DIM weight, customs, freight", "Video explainers on measuring boxes, dimensional weight, customs forms, LTL freight class and packing.", body, active="videos.html", crumbs=[("videos.html", "Videos")]))


# ------------------------------------------------------------------ glossary
def build_glossary(write, gloss):
    gloss = sorted(gloss, key=lambda x: x[0].lower())
    letters = sorted({g[0][0].upper() for g in gloss})
    items = ""
    cur = None
    for term, d in gloss:
        L = term[0].upper()
        anchor = f' id="g-{L}"' if L != cur else ""
        cur = L
        items += f'<div data-term{anchor}><dt>{e(term)}</dt><dd>{e(d)}</dd></div>'
    body = page_head("", [("glossary.html", "Glossary")], "Shipping glossary", f"{len(gloss)} shipping, freight and customs terms in plain language.") + f'''
<section class="section-tight"><div class="wrap prose" style="max-width:860px">
  <label class="visually-hidden" for="gf">Filter terms</label><input id="gf" type="search" placeholder="Filter terms, e.g. demurrage" data-filter-terms="#gloss">
  <nav class="az" aria-label="Jump to letter">{"".join(f'<a href="#g-{l}">{l}</a>' for l in letters)}</nav>
  <dl class="gloss" id="gloss">{items}</dl>
</div></section>'''
    schema = {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "Shipping glossary", "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t, "description": d} for t, d in gloss]}
    write("glossary.html", layout("glossary.html", "Shipping glossary: freight, parcel and customs terms", "Plain-language definitions of shipping terms: DIM weight, freight class, CBM, Incoterms, demurrage, bill of lading, de minimis and more.", body, active="glossary.html", crumbs=[("glossary.html", "Glossary")], schema=schema))


# ------------------------------------------------------------------ community + company pages
def build_community(write):
    # support
    tiers = "".join(f'<label class="tier"><input type="radio" name="Amount" value="{v}"{" checked" if i == 1 else ""}><b>{v}</b><span class="small">{d}</span></label>' for i, (v, d) in enumerate([("$5", "Covers a day of hosting and data"), ("$25", "Funds one new carrier page"), ("$100", "Sponsors a monthly contest prize"), ("Custom", "Any amount you choose")]))
    alloc = [("Operations & data", 35), ("Promotions & marketing", 25), ("Hiring talent", 20), ("Contests & prizes", 20)]
    body = page_head("", [("support.html", "Support us")], "Support TotalExpress.com", "The tracker and all 13 tools are free. Your support keeps them that way and pays for new features, promotion, new hires and contest prizes.") + f'''
<section class="section-tight"><div class="wrap grid-2">
  <div class="panel">
    <form class="form" data-form="support" data-subject="TotalExpress support pledge" data-success="#sp-ok">
      <span class="lab" style="font-weight:700">Choose an amount</span><div class="tiers">{tiers}</div>
      <div class="form-grid">
        <div class="field"><label for="s-c">Custom amount</label><input id="s-c" name="Custom amount" placeholder="$"></div>
        <div class="field"><label for="s-f">Frequency</label><select id="s-f" name="Frequency"><option>One time</option><option>Monthly</option><option>Yearly</option></select></div>
        <div class="field full"><span class="lab">Put it toward (optional)</span><div class="checks">{"".join(f'<label class="check"><input type="checkbox" name="Purpose" value="{p}"> {p}</label>' for p, _ in alloc)}</div></div>
        <div class="field"><label for="s-n">Name</label><input id="s-n" name="Name" required autocomplete="name"></div>
        <div class="field"><label for="s-e">Email</label><input id="s-e" type="email" name="email" required autocomplete="email"></div>
        <div class="field full"><label for="s-m">Message (optional)</label><textarea id="s-m" name="Message" rows="3"></textarea></div>
        <label class="consent full"><input type="checkbox" name="Public thanks" value="Yes"> <span>You may thank me by name on the supporters list.</span></label>
      </div>
      <button class="btn btn-primary" type="submit">Pledge support</button><p class="form-status" aria-live="polite"></p>
      <p class="small muted mb-0">We reply with a secure payment link for your pledge. No card details are collected on this site.</p>
    </form>
    <div id="sp-ok" class="success" hidden><h3>Thank you</h3><p>Your pledge is in. Watch your inbox for the secure payment link.</p></div>
    <div data-donate-links-wrap hidden style="margin-top:1rem"><p class="lab" style="font-weight:700">Or give instantly</p><div class="btn-row"><a class="btn" data-donate-link="paypal" hidden>PayPal</a><a class="btn" data-donate-link="stripe" hidden>Card (Stripe)</a><a class="btn" data-donate-link="bmac" hidden>Buy Me a Coffee</a><a class="btn" data-donate-link="kofi" hidden>Ko-fi</a></div></div>
  </div>
  <div class="prose">
    <h2>Where support goes</h2>
    <div class="alloc">{"".join(f'<div><span>{e(p)}</span><span class="bar" style="--p:{v}%"></span><b>{v}%</b></div>' for p, v in alloc)}</div>
    <p class="small muted" style="margin-top:.6rem">Target allocation. Earmarked gifts go where you choose.</p>
    <h2>Sponsor instead</h2><p>Companies can sponsor a tool, a guide or the contest prize pool and be credited on the page. See <a href="advertise.html">advertising and sponsorship</a>.</p>
    <h2>Other ways to help</h2><ul><li>Share the tracker with someone waiting on a parcel.</li><li>Report a carrier format we miss through the <a href="contact.html">contact form</a>.</li><li>Enter the <a href="contests.html">monthly contest</a>.</li></ul>
  </div>
</div></section>'''
    write("support.html", layout("support.html", "Support TotalExpress.com", "Support the free tracker and shipping tools. Donations fund operations, promotion, hiring and contest prizes.", body, active="support.html", crumbs=[("support.html", "Support us")]))

    # contests
    body = page_head("", [("contests.html", "Contests")], "Contests", "Show off what you know about shipping. A new Best Shipping Hack winner is picked every month, and anyone can take the Freight Class Challenge.") + '''
<section class="section-tight"><div class="wrap grid-2">
  <div>
    <h2>Best Shipping Hack of the month</h2>
    <p>Share a packing trick, a cost-cutting move or a customs lesson learned the hard way. Entries are judged on usefulness, originality and clarity. The winner is featured on TotalExpress.com with a prize from the sponsor and supporter prize pool; the month's prize is announced on this page.</p>
    <div class="panel" style="margin-top:1rem">
      <form class="form" data-form="contest-entry" data-subject="TotalExpress contest entry" data-success="#ce-ok">
        <div class="form-grid">
          <div class="field"><label for="ce-n">Name</label><input id="ce-n" name="Name" required></div>
          <div class="field"><label for="ce-e">Email</label><input id="ce-e" type="email" name="email" required></div>
          <div class="field"><label for="ce-c">Country</label><select id="ce-c" name="Country">''' + country_options() + '''</select></div>
          <div class="field"><label for="ce-q">Challenge score (optional)</label><input id="ce-q" name="Quiz score" placeholder="e.g. 5 of 6"></div>
          <div class="field full"><label for="ce-t">Hack title</label><input id="ce-t" name="Title" required maxlength="90"></div>
          <div class="field full"><label for="ce-d">Describe the hack</label><textarea id="ce-d" name="Hack" required rows="5" minlength="40"></textarea></div>
          <div class="field full"><label for="ce-l">Photo or video link (optional)</label><input id="ce-l" type="url" name="Media link" placeholder="https://"></div>
          <label class="consent full"><input type="checkbox" name="Rules" value="Agreed" required> <span>I'm 18 or older, this is my own work, and I agree to the official rules below, including permission to publish my entry with my first name.</span></label>
        </div>
        <button class="btn btn-primary" type="submit">Submit my entry</button><p class="form-status" aria-live="polite"></p>
      </form>
      <div id="ce-ok" class="success" hidden><h3>Entry received</h3><p>Good luck. Winners are contacted by email in the first week of next month.</p></div>
    </div>
  </div>
  <div>
    <h2>Freight Class Challenge</h2>
    <p>Six real-world pallets. Pick the NMFC class from the dimensions and weight. The answers use the 2025 density scale.</p>
    <div class="quiz-q" data-tool="quiz"><div data-q></div><div class="quiz-opts" data-opts></div><p data-fb style="margin:.8rem 0 0;font-weight:700" aria-live="polite"></p><button type="button" class="btn btn-sm" data-next hidden style="margin-top:.6rem">Next pallet</button></div>
    <p class="small muted">Stuck? The <a href="tools/freight-class-calculator.html">freight class calculator</a> shows the working.</p>
  </div>
</div></section>
<section class="section-tight"><div class="wrap prose">
  <h2>Official rules</h2>
  <ol><li><b>No purchase necessary.</b> Entering is free, and a purchase or donation does not improve your chances.</li><li><b>Eligibility.</b> Open to individuals 18 or older where such contests are legal. Void where prohibited. Employees of contest sponsors are not eligible.</li><li><b>Entry period.</b> Each contest month runs from the first to the last calendar day, ending 23:59 UTC. Limit one entry per person per month.</li><li><b>Judging.</b> TotalExpress.com editors judge entries on usefulness (50%), originality (30%) and clarity (20%). Decisions are final.</li><li><b>Prizes.</b> Each month's prize is funded by sponsors and supporters and announced on this page before the month begins. Prizes are not transferable, and winners are responsible for any taxes.</li><li><b>Winners.</b> Winners are notified by email and must reply within 14 days, or an alternate winner may be chosen.</li><li><b>Publicity.</b> Entrants grant TotalExpress.com a non-exclusive licence to publish their entry with their first name and country.</li><li><b>Privacy.</b> Entry details are used only to run the contest, as described in the <a href="privacy.html">privacy policy</a>.</li></ol>
  <h2>Past winners</h2><p class="muted">The first winners will be announced here at the close of the first contest month.</p>
</div></section>'''
    write("contests.html", layout("contests.html", "Contests: Best Shipping Hack and Freight Class Challenge", "Enter the monthly Best Shipping Hack contest and test yourself with the Freight Class Challenge quiz.", body, active="contests.html", crumbs=[("contests.html", "Contests")], scripts=["assets/js/tools.js"]))

    # careers
    roles = [("Logistics content writer", "Freelance, remote", "Write guides and carrier pages that explain shipping in plain language. Experience in freight, customs or e-commerce operations preferred."),
             ("SEO and growth specialist", "Part-time, remote", "Own search visibility for the tracker, tools and carrier pages: technical SEO, internal linking and content briefs."),
             ("Partnerships and lead sales", "Commission-based, remote", "Sign carriers, brokers, forwarders and 3PLs to the lead partner program and manage their accounts."),
             ("Freight data analyst", "Contract, remote", "Maintain carrier number formats, container and airline prefixes, and benchmark data that power the tools."),
             ("Front-end developer", "Contract, remote", "Build new calculators and improve the tracker in plain HTML, CSS and JavaScript, with accessibility and performance first."),
             ("Community and contest moderator", "Part-time, remote", "Review contest entries, curate videos and keep the community welcoming.")]
    body = page_head("", [("careers.html", "Careers")], "Careers", "Help build the most useful free shipping site on the web. All roles are remote and flexible.") + f'''
<section class="section-tight"><div class="wrap grid-2">
  <div><h2>Open roles</h2><div class="roles">{"".join(f'<div class="role"><b>{e(t)}</b><span class="small">{e(k)}</span><p>{e(d)}</p></div>' for t, k, d in roles)}</div>
  <p class="small muted" style="margin-top:1rem">Don't see your role? Apply anyway and tell us what you'd build.</p></div>
  <div class="panel">
    <form class="form" data-form="careers" data-subject="TotalExpress job application" data-success="#ca-ok">
      <div class="form-grid">
        <div class="field"><label for="ca-n">Name</label><input id="ca-n" name="Name" required autocomplete="name"></div>
        <div class="field"><label for="ca-e">Email</label><input id="ca-e" type="email" name="email" required autocomplete="email"></div>
        <div class="field"><label for="ca-r">Role</label><select id="ca-r" name="Role">{"".join(f"<option>{e(t)}</option>" for t, _, _ in roles)}<option>Something else</option></select></div>
        <div class="field"><label for="ca-l">Location and time zone</label><input id="ca-l" name="Location"></div>
        <div class="field full"><label for="ca-p">Portfolio, LinkedIn or CV link</label><input id="ca-p" type="url" name="Portfolio" required placeholder="https://"></div>
        <div class="field"><label for="ca-a">Availability</label><select id="ca-a" name="Availability"><option>A few hours a week</option><option>Part-time</option><option>Full-time</option></select></div>
        <div class="field"><label for="ca-rt">Rate expectation (optional)</label><input id="ca-rt" name="Rate"></div>
        <div class="field full"><label for="ca-w">Why you, in a few lines</label><textarea id="ca-w" name="Why" required rows="4"></textarea></div>
      </div>
      <button class="btn btn-primary" type="submit">Send application</button><p class="form-status" aria-live="polite"></p>
    </form>
    <div id="ca-ok" class="success" hidden><h3>Application sent</h3><p>Thanks. If there's a fit, we'll reply by email within two weeks.</p></div>
  </div>
</div></section>'''
    write("careers.html", layout("careers.html", "Careers at TotalExpress.com", "Remote roles in logistics writing, SEO, partnerships, freight data, front-end development and community moderation.", body, active="careers.html", crumbs=[("careers.html", "Careers")]))

    # advertise
    places = [("Tool sponsorship", "Your brand on a calculator people use while pricing shipments, such as freight class, landed cost or DIM weight."),
              ("Sponsored carrier or service listing", "A clearly labelled listing in the carrier directory and on relevant guides."),
              ("Newsletter sponsorship", "The lead slot in the weekly shipping brief."),
              ("Sponsored guide", "An in-depth guide on a topic you know, clearly labelled as sponsored and edited to our standards."),
              ("Contest prize pool", "Fund the monthly prize and get credited on the contest page and in winner announcements."),
              ("Performance leads", 'Pay per qualified shipment request through the <a href="business.html#partners">lead partner program</a>.')]
    body = page_head("", [("advertise.html", "Advertise")], "Advertise and sponsor", "Reach shippers, importers and online sellers at the moment they're measuring, pricing and booking shipments.") + f'''
<section class="section-tight"><div class="wrap grid-2">
  <div><h2>Placements</h2><div class="roles">{"".join(f'<div class="role"><b>{e(t)}</b><span></span><p>{d}</p></div>' for t, d in places)}</div>
  <p class="small muted" style="margin-top:1rem">Sponsored content is always labelled. We don't sell editorial verdicts, and carrier tracking links always go to official pages.</p></div>
  <div class="panel">
    <form class="form" data-form="advertise" data-subject="TotalExpress advertising inquiry" data-success="#ad-ok">
      <div class="form-grid">
        <div class="field"><label for="ad-c">Company</label><input id="ad-c" name="Company" required></div>
        <div class="field"><label for="ad-n">Name</label><input id="ad-n" name="Name" required></div>
        <div class="field"><label for="ad-e">Email</label><input id="ad-e" type="email" name="email" required></div>
        <div class="field"><label for="ad-w">Website</label><input id="ad-w" type="url" name="Website" placeholder="https://"></div>
        <div class="field full"><span class="lab">Interested in</span><div class="checks">{"".join(f'<label class="check"><input type="checkbox" name="Placements" value="{e(t)}"> {e(t)}</label>' for t, _ in places)}</div></div>
        <div class="field"><label for="ad-b">Monthly budget</label><select id="ad-b" name="Budget"><option>Under $500</option><option>$500–$2,000</option><option>$2,000–$10,000</option><option>$10,000+</option></select></div>
        <div class="field"><label for="ad-t">Start</label><select id="ad-t" name="Timing"><option>This month</option><option>Next month</option><option>This quarter</option><option>Just exploring</option></select></div>
        <div class="field full"><label for="ad-m">Goals</label><textarea id="ad-m" name="Goals" rows="3"></textarea></div>
      </div>
      <button class="btn btn-primary" type="submit">Request the media kit</button><p class="form-status" aria-live="polite"></p>
    </form>
    <div id="ad-ok" class="success" hidden><h3>Request received</h3><p>We'll send audience details and pricing by email.</p></div>
  </div>
</div></section>'''
    write("advertise.html", layout("advertise.html", "Advertise and sponsor on TotalExpress.com", "Sponsor shipping tools, guides, the newsletter or contests, or buy qualified freight leads.", body, active="advertise.html", crumbs=[("advertise.html", "Advertise")]))


def build_company(write, data):
    s = stats(data)
    body = page_head("", [("about.html", "About")], "About TotalExpress.com", "An independent shipping command center for people waiting on parcels and the businesses that send them.") + f'''
<section class="section-tight"><div class="wrap prose">
  <h2>What we do</h2><p>TotalExpress.com answers the questions people ask every time something ships: <em>who has my parcel, how much will this cost, and how do I get a fair price?</em> The tracker identifies {s['carriers']} carriers, {s['posts']} national posts, {s['lines']} ocean lines and {s['airlines']} airlines from the number alone. Thirteen free calculators handle the shipping math, and one quote form reaches carriers and brokers.</p>
  <h2>Independence</h2><p>We aren't a carrier and aren't affiliated with any carrier, or with any company named "Total Express". Tracking links always go to carriers' official pages. We never show made-up tracking events or estimated scans.</p>
  <h2>How the site is funded</h2><ul><li><b>Advertising</b> through Google AdSense, kept away from tools and forms.</li><li><b>Lead partners</b>: carriers, brokers and forwarders pay for quote requests that shippers choose to send.</li><li><b>Sponsorships</b>, always labelled.</li><li><b>Supporters</b>, who donate to keep the tools free.</li></ul>
  <h2>Editorial standards</h2><p>Guides are written from primary sources: carrier service guides, customs authorities, the NMFTA and the ICC. They're reviewed when rules change, such as the July 2025 NMFC density scale. Calculators show their formulas, and estimates are labelled as estimates. Spot an error? <a href="contact.html">Tell us</a> and we'll fix it.</p>
  <h2>Data and automation</h2><p>News headlines and exchange rates refresh automatically several times a day. Carrier formats, container prefixes and airline codes are maintained by hand and checked against carrier documentation.</p>
</div></section>'''
    write("about.html", layout("about.html", "About TotalExpress.com", "Who we are, how the tracker and tools work, how the site is funded, and our editorial standards.", body, active="about.html", crumbs=[("about.html", "About")]))

    topics = ["General question", "Report a tracking format", "Tool or calculator issue", "Partnership", "Advertising", "Press", "Privacy request"]
    body = page_head("", [("contact.html", "Contact")], "Contact", "Questions, corrections, partnership ideas or a carrier we don't recognize yet. Send a note and we'll reply by email.") + f'''
<section class="section-tight"><div class="wrap grid-2">
  <div class="panel">
    <form class="form" data-form="contact" data-subject="TotalExpress contact" data-success="#ct-ok">
      <div class="form-grid">
        <div class="field"><label for="ct-n">Name</label><input id="ct-n" name="Name" required autocomplete="name"></div>
        <div class="field"><label for="ct-e">Email</label><input id="ct-e" type="email" name="email" required autocomplete="email"></div>
        <div class="field full"><label for="ct-t">Topic</label><select id="ct-t" name="Topic">{"".join(f"<option>{t}</option>" for t in topics)}</select></div>
        <div class="field full"><label for="ct-m">Message</label><textarea id="ct-m" name="Message" required rows="6"></textarea></div>
      </div>
      <button class="btn btn-primary" type="submit">Send message</button><p class="form-status" aria-live="polite"></p>
    </form>
    <div id="ct-ok" class="success" hidden><h3>Message sent</h3><p>Thanks for writing. We reply to most messages within two business days.</p></div>
  </div>
  <div class="prose"><h2>Before you write</h2><ul><li><b>Where's my parcel?</b> We can't see shipment details. Use the <a href="track.html">tracker</a> to open the carrier's page, and contact the sender or carrier about delivery problems.</li><li><b>Claims and refunds</b> are handled by the carrier or the store you bought from.</li><li><b>Interested in this website, the domain name, sponsorship, advertising or a partnership?</b> Use the link at the very top of any page.</li></ul></div>
</div></section>'''
    write("contact.html", layout("contact.html", "Contact TotalExpress.com", "Contact TotalExpress.com with questions, corrections, partnership or advertising inquiries.", body, active="contact.html", crumbs=[("contact.html", "Contact")]))

    body = page_head("", [("privacy.html", "Privacy")], "Privacy policy", f"Last updated {CONTENT_DATE}. This policy explains what TotalExpress.com collects, why, and your choices.") + '''
<section class="section-tight"><div class="wrap prose">
  <h2>What we collect</h2>
  <ul><li><b>Form submissions.</b> When you send a quote request, contact message, application, contest entry, pledge or newsletter signup, we receive what you typed. Forms are delivered by email through FormSubmit, a form-processing service.</li>
  <li><b>Data kept on your device.</b> Your tracking history, theme, saved quote answers, invoice drafts and cookie choice are stored in your browser's local storage. They never leave your device, and you can clear them at any time.</li>
  <li><b>Tracking numbers</b> you paste are processed in your browser to identify the carrier. We don't receive them. When you open a carrier link, the carrier receives the number under its own privacy policy.</li>
  <li><b>Server logs.</b> The site is hosted on GitHub Pages, which may log IP addresses for security and operations.</li></ul>
  <h2>How quote requests are shared</h2><p>If you tick the consent box on the quote form, we share your request and contact details with up to three carriers, brokers or forwarders that serve your shipment's mode and lane, so they can contact you with prices. Partners must use your details only to quote and service your shipment, and must honour opt-out requests.</p>
  <h2 id="choices">Advertising and cookies</h2>
  <p>We use Google AdSense to show ads. Google and its partners use cookies to serve ads based on your visits to this and other websites. Google's use of advertising cookies enables it and its partners to serve ads based on your visits here and elsewhere on the internet.</p>
  <ul><li>You can opt out of personalized advertising in <a href="https://adssettings.google.com" target="_blank" rel="noopener">Google Ads Settings</a>, or visit <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener">aboutads.info</a> to opt out of some third-party vendors' cookies.</li>
  <li>Visitors in the EEA, the UK and Switzerland are shown a consent message from a Google-certified consent platform before personalized ads load.</li>
  <li>Learn <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">how Google uses information from sites that use its services</a>.</li></ul>
  <h2>Third-party services</h2><ul><li><b>YouTube</b> videos load from youtube-nocookie.com only after you press play.</li><li><b>Exchange rates</b> are fetched from public APIs (Frankfurter and ExchangeRate-API) when you use the currency or landed-cost tools. They receive your IP address, as any website would.</li><li><b>Fonts</b> are self-hosted. No font requests go to third parties.</li></ul>
  <h2>Retention</h2><p>Form emails are kept as long as needed to respond, run contests, process partnerships or meet legal obligations, normally no longer than 24 months.</p>
  <h2>Your rights</h2><p>Depending on where you live (including under the GDPR, UK GDPR, Canada's PIPEDA and Quebec's Law 25, and California's CCPA/CPRA), you may have the right to access, correct, delete or port your data, and to object to or restrict processing. We don't sell personal information for money. To make a request, use the <a href="contact.html">contact form</a> and choose "Privacy request".</p>
  <h2>Children</h2><p>The site is not directed at children under 13, and contests are limited to adults.</p>
  <h2>Changes</h2><p>We'll update this page when practices change and revise the date at the top.</p>
</div></section>'''
    write("privacy.html", layout("privacy.html", "Privacy policy", "How TotalExpress.com handles form data, local storage, advertising cookies (Google AdSense) and third-party services.", body, crumbs=[("privacy.html", "Privacy")]))

    body = page_head("", [("terms.html", "Terms")], "Terms of use", f"Last updated {CONTENT_DATE}. By using TotalExpress.com you agree to these terms.") + '''
<section class="section-tight"><div class="wrap prose">
  <h2>The service</h2><p>TotalExpress.com provides information and tools about shipping: carrier identification and links to official tracking pages, calculators, guides, news headlines and a quote-request service. We are not a carrier, freight broker, customs broker or forwarder, and we don't transport goods.</p>
  <h2>Estimates only</h2><p>Calculator results, class estimates, duty and tax estimates, size checks and delivery dates are for planning. Carriers, customs authorities and your contracts determine actual charges, classifications and transit times. Verify important figures with the provider before relying on them.</p>
  <h2>Tracking links</h2><p>Carrier identification is based on number formats and may be wrong when formats overlap. Tracking information comes from the carrier's own site, and we're not responsible for its accuracy or availability.</p>
  <h2>Quote requests</h2><p>When you request a quote, you authorize us to share your request with matched partners. Partners are independent businesses. Any booking is a contract between you and that partner, and we're not a party to it or responsible for their services.</p>
  <h2>Acceptable use</h2><p>Don't misuse the site: no automated scraping that degrades service, no false or spam submissions, no attempts to break security, and no use that violates law.</p>
  <h2>Contests and donations</h2><p>Contests follow the official rules on the contests page. Donations are voluntary, non-refundable once processed, and don't buy editorial influence.</p>
  <h2>Intellectual property</h2><p>Original text, tools, code and design are © TotalExpress.com. Carrier names and trademarks belong to their owners. See the <a href="disclaimer.html">trademark and disclaimer page</a>.</p>
  <h2>Liability</h2><p>The site is provided "as is" without warranties. To the extent the law allows, TotalExpress.com isn't liable for indirect or consequential losses, or for losses from relying on estimates, third-party content or partner services.</p>
  <h2>Changes</h2><p>We may update these terms, and continued use means you accept the current version.</p>
</div></section>'''
    write("terms.html", layout("terms.html", "Terms of use", "Terms for using TotalExpress.com tools, tracking links, quote requests, contests and content.", body, crumbs=[("terms.html", "Terms")]))

    body = page_head("", [("disclaimer.html", "Trademark & disclaimer")], "Trademark, copyright and disclaimer", "What TotalExpress.com is, and what it isn't.") + '''
<section class="section-tight"><div class="wrap prose">
  <h2>Name and trademark disclosure</h2>
  <p><b>TotalExpress.com is an independent website.</b> It is not affiliated with, endorsed by, sponsored by or connected to any company, carrier, courier, logistics provider or brand operating under the name "Total Express", "TotalExpress", "Total Xpress" or any similar name, in Brazil or anywhere else. The domain name is used descriptively for a total, all-in-one shipping information service. No association with any third party's "Total Express" trademark is claimed or implied.</p>
  <p>If you're looking for a carrier with a similar name, please contact that company directly through its official channels. We cannot track, change or answer questions about its shipments.</p>
  <h2>Carrier names and marks</h2>
  <p>UPS, FedEx, USPS, DHL, Amazon, Royal Mail, Canada Post and every other carrier, airline, shipping line and postal operator named on this site are trademarks of their respective owners. They're used only nominatively, to identify whose official tracking page or service is being described. We don't use carrier logos, and no endorsement is implied.</p>
  <h2>Copyright</h2>
  <p>All original text, calculators, code, data compilations and design are © 2026 TotalExpress.com. News headlines are the property of their publishers and link to the original articles. Embedded videos belong to their creators and are played through YouTube. Self-hosted fonts (Big Shoulders, Archivo, IBM Plex Mono) are used under the SIL Open Font License.</p>
  <h2>Not professional advice</h2>
  <p>Content and tools are general information, not legal, customs, tax or financial advice. Tariffs, de minimis thresholds, surcharges and carrier rules change often. Confirm with the carrier, a licensed customs broker or the relevant authority before acting.</p>
  <h2>Advertising and lead disclosure</h2>
  <p>We earn money from Google AdSense ads, from carriers, brokers and forwarders who receive quote requests you choose to send, from labelled sponsorships, and from voluntary donations. These relationships don't change tracking links, which always point to official carrier pages.</p>
  <h2>Report a concern</h2><p>If you believe content on this site infringes your rights, please write through the <a href="contact.html">contact form</a> and we'll respond promptly.</p>
</div></section>'''
    write("disclaimer.html", layout("disclaimer.html", "Trademark, copyright and disclaimer", "TotalExpress.com is independent and not affiliated with any Total Express company or any carrier. Trademark, copyright and advice disclaimers.", body, crumbs=[("disclaimer.html", "Trademark & disclaimer")]))


def build_404(write):
    body = '''<section class="hero kraft"><div class="wrap hero-grid"><div><h1>Return to sender</h1><p class="lede">This page isn't at this address. It may have moved, or the link has a typo. Paste a tracking number instead, or use search.</p><div class="btn-row"><a class="btn btn-ink" href="./">Home</a><a class="btn" href="tools/">Tools</a><button type="button" class="btn" data-search-open>Search the site</button></div></div><div><div class="label" style="padding:1.4rem"><span class="lbl-k">Status</span><p class="route-code" style="font-size:4rem;margin:.2rem 0">404</p><p class="mb-0">Address not found. Check the link, or start again from the <a href="./">home page</a>.</p></div></div></div></section>'''
    write("404.html", layout("404.html", "Page not found", "This page isn't at this address.", body, noindex=True, base_js=True))
