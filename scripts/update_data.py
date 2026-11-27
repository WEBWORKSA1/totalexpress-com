#!/usr/bin/env python3
"""Refresh data/news.json (logistics headlines) and data/fx.json (exchange rates).

Runs in GitHub Actions on a schedule (see .github/workflows/auto-refresh.yml).
Standard library only. Every source is optional: failures are logged and skipped,
and existing data is kept when too little fresh data comes back.
"""
import datetime as dt
import email.utils
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
UA = "Mozilla/5.0 (compatible; TotalExpressBot/1.0; +https://totalexpress.com/about.html)"
NEWS_PATH = os.path.join(ROOT, "data", "news.json")
FX_PATH = os.path.join(ROOT, "data", "fx.json")
MAX_AGE_DAYS = 21
MAX_ITEMS = 60
MAX_PER_SOURCE = 14

GN = "https://news.google.com/rss/search?hl=en-US&gl=US&ceid=US:en&q="
FEEDS = [
    ("https://www.freightwaves.com/news/feed", "FreightWaves", "Freight"),
    ("https://www.supplychaindive.com/feeds/news/", "Supply Chain Dive", "Freight"),
    ("https://theloadstar.com/feed/", "The Loadstar", "Freight"),
    ("https://gcaptain.com/feed/", "gCaptain", "Ocean"),
    ("https://splash247.com/feed/", "Splash247", "Ocean"),
    ("https://www.aircargonews.net/feed/", "Air Cargo News", "Air"),
    (GN + "parcel+delivery+(UPS+OR+FedEx+OR+USPS+OR+DHL)+when:7d", None, "Parcel"),
    (GN + "freight+rates+trucking+when:7d", None, "Freight"),
    (GN + "container+shipping+rates+when:7d", None, "Ocean"),
    (GN + "air+cargo+when:7d", None, "Air"),
    (GN + "customs+tariffs+imports+shipping+when:7d", None, "Trade & customs"),
]
RULES = [
    ("Trade & customs", r"\b(tariff|customs|duty|duties|de minimis|import|export control|section 301|trade deal)\b"),
    ("Parcel", r"\b(parcel|package|ups|fedex|usps|postal|last[- ]mile|amazon shipping|courier|peak season)\b"),
    ("Ocean", r"\b(container|ocean|port|vessel|maersk|msc|shipping line|teu|suez|panama canal|red sea)\b"),
    ("Air", r"\b(air cargo|air freight|airline cargo|freighter|airport)\b"),
    ("Tech", r"\b(ai|software|startup|automation|robot|digital|platform|funding)\b"),
]
FX_KEEP = ["USD", "EUR", "GBP", "CAD", "AUD", "INR", "JPY", "CNY", "CHF", "SGD", "AED", "SAR", "MXN", "BRL", "HKD", "KRW", "NZD", "SEK", "NOK", "DKK", "PLN", "ZAR", "TRY", "THB",
           "MYR", "IDR", "PHP", "LKR", "PKR", "BDT", "NGN", "EGP", "KES", "ILS", "CZK", "HUF", "RON", "VND"]


def log(*a):
    print(*a, file=sys.stderr)


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/json, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = email.utils.parsedate_to_datetime(s)
    except (TypeError, ValueError, IndexError):
        d = None
    if d is None:
        try:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc)


def clean(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    s = re.sub(r"\s+", " ", s).strip()
    return s.replace("&amp;", "&").replace("&#8217;", "'").replace("&#8216;", "'").replace("&#8220;", '"').replace("&#8221;", '"').replace("&#8211;", "–").replace("&#8212;", "—")


def parse_feed(raw, default_source, default_cat):
    items = []
    root = ET.fromstring(raw)
    ns_atom = "{http://www.w3.org/2005/Atom}"
    if root.tag.endswith("rss") or root.find("channel") is not None:
        ch = root.find("channel")
        feed_title = clean(ch.findtext("title")) if ch is not None else ""
        for it in (ch.findall("item") if ch is not None else []):
            title = clean(it.findtext("title"))
            link = (it.findtext("link") or "").strip()
            src_el = it.find("source")
            source = default_source or (clean(src_el.text) if src_el is not None and src_el.text else "") or feed_title
            if not default_source and source and title.endswith(" - " + source):
                title = title[: -len(" - " + source)]
            items.append((title, link, source, parse_date(it.findtext("pubDate") or it.findtext("{http://purl.org/dc/elements/1.1/}date"))))
    elif root.tag == ns_atom + "feed":
        feed_title = clean(root.findtext(ns_atom + "title"))
        for en in root.findall(ns_atom + "entry"):
            title = clean(en.findtext(ns_atom + "title"))
            link_el = en.find(ns_atom + "link[@rel='alternate']")
            if link_el is None:
                link_el = en.find(ns_atom + "link")
            link = link_el.get("href") if link_el is not None else ""
            items.append((title, link, default_source or feed_title, parse_date(en.findtext(ns_atom + "published") or en.findtext(ns_atom + "updated"))))
    out = []
    for title, link, source, when in items:
        if not title or not link.startswith("http"):
            continue
        cat = default_cat
        low = title.lower()
        for name, rx in RULES:
            if re.search(rx, low):
                cat = name
                break
        out.append({"title": title[:180], "url": link, "source": (source or "News")[:60], "date": when.date().isoformat() if when else None, "_ts": when.timestamp() if when else 0, "cat": cat})
    return out


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()[:90]


def update_news():
    try:
        old = json.load(open(NEWS_PATH, encoding="utf-8"))
    except (OSError, ValueError):
        old = {"updated": None, "items": []}
    fresh = []
    for url, src, cat in FEEDS:
        try:
            got = parse_feed(fetch(url), src, cat)
            log(f"feed ok {len(got):3d}  {url[:80]}")
            fresh.extend(got)
        except Exception as ex:  # noqa: BLE001 - any source may fail
            log(f"feed fail      {url[:80]}  ({type(ex).__name__}: {ex})")
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=MAX_AGE_DAYS)).timestamp()
    fresh = [i for i in fresh if i["_ts"] == 0 or i["_ts"] >= cutoff]
    fresh.sort(key=lambda i: i["_ts"], reverse=True)
    seen, per, out = set(), {}, []
    for i in fresh:
        k = norm_title(i["title"])
        if not k or k in seen:
            continue
        if per.get(i["source"], 0) >= MAX_PER_SOURCE:
            continue
        seen.add(k)
        per[i["source"]] = per.get(i["source"], 0) + 1
        i.pop("_ts", None)
        out.append(i)
        if len(out) >= MAX_ITEMS:
            break
    if len(out) < 5:
        log(f"only {len(out)} fresh items; keeping existing news.json")
        return False
    if [(i["url"], i["title"]) for i in out] == [(i["url"], i["title"]) for i in old.get("items", [])]:
        log("news unchanged")
        return False
    data = {"updated": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"), "items": out}
    with open(NEWS_PATH, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    log(f"news updated: {len(out)} items")
    return True


def sig(x):
    return float(f"{x:.6g}")


def update_fx():
    try:
        old = json.load(open(FX_PATH, encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    rates, date, sources = {}, None, []
    try:
        er = json.loads(fetch("https://open.er-api.com/v6/latest/USD"))
        if er.get("result") == "success":
            rates.update(er.get("rates", {}))
            sources.append("ExchangeRate-API")
            date = dt.datetime.fromtimestamp(er.get("time_last_update_unix", 0), dt.timezone.utc).date().isoformat()
    except Exception as ex:  # noqa: BLE001
        log("fx er-api fail", ex)
    for url in ("https://api.frankfurter.dev/v1/latest?base=USD", "https://api.frankfurter.app/latest?from=USD"):
        try:
            fr = json.loads(fetch(url))
            rates.update(fr.get("rates", {}))
            date = fr.get("date") or date
            sources.append("ECB via Frankfurter")
            break
        except Exception as ex:  # noqa: BLE001
            log("fx frankfurter fail", url, ex)
    rates["USD"] = 1.0
    keep = {k: sig(rates[k]) for k in FX_KEEP if k in rates}
    if len(keep) < 5:
        log("fx: not enough rates; keeping existing fx.json")
        return False
    data = {"base": "USD", "date": date, "source": " + ".join(sources), "rates": keep}
    if data == old:
        log("fx unchanged")
        return False
    with open(FX_PATH, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1, sort_keys=True)
    log(f"fx updated: {len(keep)} currencies, {date}")
    return True


if __name__ == "__main__":
    a = update_news()
    b = update_fx()
    print(json.dumps({"news_changed": a, "fx_changed": b}))
