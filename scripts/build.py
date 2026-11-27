#!/usr/bin/env python3
"""Build TotalExpress.com into static HTML at the repository root.

Usage: python scripts/build.py
Deterministic: output only changes when data or content changes, so the
auto-refresh workflow commits only when something is actually new.
"""
import datetime
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from core import (ROOT_DIR, SITE, SITE_NAME, CONTENT_DATE, e, layout, load, page_head, faq_html, faq_schema, canonical)  # noqa: E402
import pages_tools  # noqa: E402
import pages_main  # noqa: E402

WRITTEN = []


def write(path, content):
    full = os.path.join(ROOT_DIR, path)
    os.makedirs(os.path.dirname(full) or ROOT_DIR, exist_ok=True)
    old = None
    if os.path.exists(full):
        with open(full, encoding="utf-8") as fh:
            old = fh.read()
    if old != content:
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(content)
    WRITTEN.append(path)


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def load_guides():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT_DIR, "src", "guides", "*.part"))):
        raw = open(f, encoding="utf-8").read()
        m = re.match(r"<!--META (.*?) -->\s*", raw, re.S)
        meta = json.loads(m.group(1))
        meta["html"] = raw[m.end():]
        out.append(meta)
    order = ["tracking-numbers-explained", "lost-package", "dimensional-weight", "ship-internationally", "landed-cost", "freight-class-2025",
             "ltl-vs-ftl", "fcl-vs-lcl", "incoterms-2020", "packing-guide", "ecommerce-shipping-costs", "package-forwarding"]
    out.sort(key=lambda g: order.index(g["slug"]) if g["slug"] in order else 99)
    return out


RELATED_NAMES = {
    "track": ("track.html", "Universal tracker"), "quote": ("quote.html", "Get freight quotes"), "business": ("business.html", "Pricing programs for business"),
    "videos": ("videos.html", "Shipping video library"),
}


def build_guides(guides, tools):
    tool_names = {f"tools/{t['slug']}.html": t["title"] for t in tools}
    guide_names = {f"guides/{g['slug']}.html": g["title"] for g in guides}
    for g in guides:
        path = f"guides/{g['slug']}.html"
        html = g["html"]
        toc = []

        def addid(m):
            title = re.sub(r"<[^>]+>", "", m.group(1))
            sid = slugify(title)
            toc.append((sid, title))
            return f'<h2 id="{sid}">{m.group(1)}</h2>'
        html = re.sub(r"<h2>(.*?)</h2>", addid, html)
        rel = []
        for r in g.get("related", []):
            if r in RELATED_NAMES:
                rel.append(RELATED_NAMES[r])
            elif r in tool_names:
                rel.append((r, tool_names[r]))
            elif r in guide_names:
                rel.append((r, guide_names[r]))
        crumbs = [("guides/", "Guides"), (path, g["title"])]
        faq = g.get("faq", [])
        lis = "".join('<li><a href="../' + h + '">' + e(t) + '</a></li>' for h, t in rel)
        use_it = ('<div class="panel"><h3>Use it</h3><ul class="list-plain small">' + lis + '</ul></div>') if rel else ""
        others = [x for x in guides if x["slug"] != g["slug"]][:4]
        body = page_head("../", crumbs, e(g["title"]), e(g["desc"])) + f'''
<div class="wrap article">
  <article class="prose">
    <p class="byline">TotalExpress editorial team. Updated {datetime.date.fromisoformat(CONTENT_DATE).strftime("%d %B %Y")}. {g.get("read", 6)} minute read.</p>
    {html}
    {f'<h2 id="questions">Questions</h2>{faq_html(faq)}' if faq else ''}
  </article>
  <aside class="aside">
    <div class="panel toc"><h3>On this page</h3><ol>{"".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in toc)}</ol></div>
    {use_it}
    <div class="panel"><h3>Need a price?</h3><p class="small">One form reaches carriers, brokers and forwarders for your lane.</p><a class="btn btn-sm btn-primary" href="../quote.html">Get quotes</a></div>
  </aside>
</div>
<section class="section-tight"><div class="wrap"><h2>More guides</h2><div class="guide-list">{"".join(f'<a href="{o["slug"]}.html"><h3>{e(o["title"])}</h3><p>{e(o["desc"])}</p></a>' for o in others)}</div></div></section>'''
        schema = [{"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["desc"], "datePublished": CONTENT_DATE, "dateModified": CONTENT_DATE,
                   "author": {"@type": "Organization", "name": "TotalExpress editorial team"}, "publisher": {"@type": "Organization", "name": SITE_NAME, "logo": {"@type": "ImageObject", "url": SITE + "/assets/img/apple-touch-icon.png"}},
                   "mainEntityOfPage": canonical(path), "image": SITE + "/assets/img/og.png"}]
        if faq:
            schema.append(faq_schema(faq))
        write(path, layout(path, g["title"], g["desc"], body, active="guides/", crumbs=crumbs, schema=schema, og_type="article"))
    path = "guides/index.html"
    crumbs = [("guides/", "Guides")]
    body = page_head("../", crumbs, "Shipping guides", "Plain-language guides to tracking, packing, pricing and moving freight, written from carrier, customs and industry sources.") + f'''
<section class="section-tight"><div class="wrap"><div class="guide-list">{"".join(f'<a href="{g["slug"]}.html"><h3>{e(g["title"])}</h3><p>{e(g["desc"])}</p></a>' for g in guides)}</div></div></section>'''
    write(path, layout(path, "Shipping guides: tracking, packing, freight and customs", "Original guides on tracking numbers, dimensional weight, freight class, LTL vs FTL, international shipping, landed cost, Incoterms and more.", body, active="guides/", crumbs=crumbs))


def build_sitemap_html(pages):
    groups = {}
    for p, t, grp in pages:
        groups.setdefault(grp, []).append((p, t))
    body = page_head("", [("sitemap.html", "Sitemap")], "Sitemap", "Every page on TotalExpress.com.") + '<section class="section-tight"><div class="wrap grid-3">' + "".join(
        '<div><h2 style="font-size:1.5rem">' + e(gname) + '</h2><ul class="list-plain">' + "".join('<li><a href="' + (p.replace("index.html", "") or "./") + '">' + e(t) + '</a></li>' for p, t in items) + '</ul></div>' for gname, items in groups.items()) + "</div></section>"
    write("sitemap.html", layout("sitemap.html", "Sitemap", "All pages on TotalExpress.com.", body, crumbs=[("sitemap.html", "Sitemap")]))


def main():
    data = load("carriers.json")
    data["carriers_by"] = {c["slug"]: c for c in data["carriers"]}
    news = load("news.json")
    fx = load("fx.json")
    news["items"].sort(key=lambda i: (i.get("date") or "0000"), reverse=True)
    videos = load("videos.json")
    gloss = load("glossary.json")
    guides = load_guides()

    # data for the browser
    js_data = {k: data[k] for k in ("carriers", "postal", "s10Services", "oceanLines", "lessorPrefixes", "airlines")}
    write("assets/js/carriers.js", "/* generated by scripts/build.py from data/carriers.json */\nwindow.TX_DATA=" + json.dumps(js_data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    cfg = os.path.join(ROOT_DIR, "assets/js/config.js")
    if not os.path.exists(cfg):
        write("assets/js/config.js", "/* Optional donation links. Paste a URL to show the button on /support.html. */\nwindow.TX_CONFIG = {\n  donate: {\n    paypal: \"\",\n    stripe: \"\",\n    bmac: \"\",\n    kofi: \"\"\n  }\n};\n")

    tools = pages_tools.build_tools(write)
    pages_main.build_home(write, data, tools, guides, news, videos)
    pages_main.build_track(write, data)
    pages_main.build_carriers(write, data)
    pages_main.build_quote(write)
    pages_main.build_business(write)
    pages_main.build_news(write, news)
    pages_main.build_videos(write, videos)
    pages_main.build_glossary(write, gloss)
    pages_main.build_community(write)
    pages_main.build_company(write, data)
    pages_main.build_404(write)
    build_guides(guides, tools)

    # page registry for sitemap / search
    P = [("index.html", "Home", "Main", 5, "home tracker"), ("track.html", "Universal tracker", "Main", 9, "track package parcel tracking number container awb"),
         ("quote.html", "Get freight quotes", "Main", 8, "quote ltl ftl ocean air freight broker"), ("business.html", "For business: pricing programs and lead partners", "Business", 4, "lead partner broker carrier"),
         ("tools/index.html", "All shipping tools", "Tools", 6, "calculator"), ("carriers/index.html", "Carrier directory", "Carriers", 6, "carriers posts ocean airlines ltl"),
         ("guides/index.html", "All guides", "Guides", 4, "learn"), ("news.html", "Shipping news", "Main", 4, "news headlines"), ("videos.html", "Video library", "Main", 3, "youtube videos"),
         ("glossary.html", "Shipping glossary", "Main", 4, "terms definitions"), ("support.html", "Support us", "Community", 2, "donate"), ("contests.html", "Contests", "Community", 2, "contest prize quiz"),
         ("careers.html", "Careers", "Community", 2, "jobs hiring"), ("advertise.html", "Advertise and sponsor", "Business", 2, "advertising sponsorship media kit"),
         ("about.html", "About", "Company", 1, ""), ("contact.html", "Contact", "Company", 2, "email message"), ("privacy.html", "Privacy policy", "Company", 0, "cookies"),
         ("terms.html", "Terms of use", "Company", 0, ""), ("disclaimer.html", "Trademark and disclaimer", "Company", 0, "trademark copyright"), ("sitemap.html", "Sitemap", "Company", 0, "")]
    P += [(f"tools/{t['slug']}.html", t["title"], "Tools", 7, t["short"]) for t in tools]
    P += [(f"guides/{g['slug']}.html", g["title"], "Guides", 5, g["desc"][:80]) for g in guides]
    P += [(f"carriers/{c['slug']}.html", f"{c['name']} tracking", "Carriers", 3, c["country"] + " " + c["short"]) for c in data["carriers"]]
    build_sitemap_html([(p, t, g) for p, t, g, _, _ in P])

    idx = [{"t": t, "u": (p.replace("index.html", "") or "./"), "y": g, "k": k, "w": w} for p, t, g, w, k in P if p != "sitemap.html"]
    idx += [{"t": term, "u": "glossary.html", "y": "Glossary", "k": d[:60], "w": 0} for term, d in gloss]
    write("search-index.json", json.dumps(idx, ensure_ascii=False, separators=(",", ":")))

    news_day = (news.get("updated") or CONTENT_DATE)[:10]
    urls = []
    for p, _, _, w, _ in P:
        lm = news_day if p in ("index.html", "news.html") else CONTENT_DATE
        urls.append(f"<url><loc>{canonical(p)}</loc><lastmod>{lm}</lastmod></url>")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /src/\nDisallow: /scripts/\n\nSitemap: {SITE}/sitemap.xml\n")
    write("ads.txt", "google.com, pub-6620975821265271, DIRECT, f08c47fec0942fa0\n")
    write(".nojekyll", "")
    write("manifest.webmanifest", json.dumps({"name": "TotalExpress.com", "short_name": "TotalExpress", "start_url": "./", "display": "standalone", "background_color": "#ffffff", "theme_color": "#c9a27a",
                                               "icons": [{"src": "assets/img/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}, {"src": "assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=1))

    # RSS: guides + news
    def rfc(d):
        try:
            dt = datetime.datetime.fromisoformat(d[:10])
        except (TypeError, ValueError):
            dt = datetime.datetime.fromisoformat(CONTENT_DATE)
        return dt.strftime("%a, %d %b %Y 00:00:00 +0000")
    items = [f"<item><title>{e(g['title'])}</title><link>{SITE}/guides/{g['slug']}.html</link><guid>{SITE}/guides/{g['slug']}.html</guid><pubDate>{rfc(CONTENT_DATE)}</pubDate><description>{e(g['desc'])}</description></item>" for g in guides]
    items += [f"<item><title>{e(i['title'])}</title><link>{e(i['url'])}</link><guid isPermaLink=\"true\">{e(i['url'])}</guid><pubDate>{rfc(i.get('date') or news_day)}</pubDate><description>{e(i.get('source', ''))}</description></item>" for i in news["items"][:30]]
    write("feed.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>TotalExpress.com</title><link>{SITE}/</link><description>Shipping guides and logistics news</description><lastBuildDate>{rfc(news_day)}</lastBuildDate>\n' + "\n".join(items) + "\n</channel></rss>\n")

    print(f"built {len(WRITTEN)} files; fx date {fx.get('date')}; news items {len(news['items'])}")


if __name__ == "__main__":
    main()
