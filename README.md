# TotalExpress.com

An independent shipping command center: a universal tracker (parcels, UPU postal items, ocean containers, air waybills), 13 free shipping calculators, a 5-step freight quote funnel, a lead partner program, guides, auto-refreshing news, and community pages (support, contests, careers, advertising).

Static HTML/CSS/JS built for **GitHub Pages (free plan, `main` branch, root)**. No server, no paid APIs.

## Structure

| Path | What it is |
|---|---|
| `index.html`, `track.html`, `tools/`, `carriers/`, `guides/`, … | Generated pages (commit them; Pages serves them as-is) |
| `assets/css/site.css` | Design system |
| `assets/js/site.js` | Shared behaviour: nav, theme, search palette, forms, embeds, filters |
| `assets/js/tracker.js` | Carrier detection (patterns, S10 mod-11, ISO 6346, AWB mod-7) |
| `assets/js/tools.js` | All calculators |
| `assets/js/quote.js` | Quote funnel |
| `assets/js/config.js` | Optional donation links (PayPal, Stripe, Buy Me a Coffee, Ko-fi) |
| `data/*.json` | Carriers, glossary, videos, news, FX rates |
| `src/guides/*.part` | Guide sources |
| `scripts/build.py` | Builds every page, sitemap, RSS, search index |
| `scripts/update_data.py` | Refreshes news headlines and exchange rates |
| `.github/workflows/auto-refresh.yml` | Runs the refresh + build every 6 hours and commits changes |

## Build locally

```bash
python3 scripts/update_data.py   # optional: refresh news + FX
python3 scripts/build.py         # regenerate all pages
python3 -m http.server 8000      # preview at http://localhost:8000
```

## Forms

Every form posts through FormSubmit (AJAX). The destination inbox is assembled at runtime from encoded values in `assets/js/site.js`, so it never appears in markup or visible text. The very first submission triggers a one-time FormSubmit activation email to the inbox. Click **Activate** once.

## Publish on GitHub Pages

1. Repo → **Settings → Pages** → Source: **Deploy from a branch** → `main` / `/ (root)` → Save.
2. Site: `https://webworksa1.github.io/totalexpress-com/`.
3. Custom domain: at the registrar add A records `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` and a `www` CNAME to `webworksa1.github.io`, then enter `totalexpress.com` under Settings → Pages → Custom domain and tick **Enforce HTTPS**.
4. Then submit `https://totalexpress.com/sitemap.xml` in Google Search Console and add the site in AdSense (`ads.txt` is already at the root). Turn on Google's consent message (AdSense → Privacy & messaging) for EEA/UK visitors.

## Trademark

TotalExpress.com is independent and not affiliated with any carrier or with any business operating under the name "Total Express". See `disclaimer.html`.

See `BUILD-PROMPT.md` for the phase-wise build prompt and `RESEARCH.md` for the 40-site competitive research.
