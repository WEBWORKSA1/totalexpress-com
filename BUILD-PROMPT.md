# TotalExpress.com — Phase-wise build prompt

## The idea

**TotalExpress.com: the independent shipping command center.** Track any parcel, price any shipment, and get freight quotes in one place.

- **Traffic engine:** a universal tracker plus 13 free shipping calculators and carrier pages. People search for tracking and shipping math every day, all year.
- **Revenue engine:** a quote funnel for freight, business parcel, ocean, air, vehicle, moving and fulfillment requests. These leads are sold to carriers, brokers and forwarders through a lead-partner program. AdSense runs on the high-volume pages.
- **Why this beats the alternatives for this domain:** "Total" + "Express" reads as complete, fast shipping. A news site or a courier clone would put the name to weaker use. A courier clone would also carry trademark risk and would need operations.

### Revenue model (assumptions to test, not results)

| Driver | Assumption at month 12 | Monthly range |
|---|---|---|
| Sessions | 150,000 (tracking long tail, tools, guides) | — |
| AdSense | 1.8 pages/session, $8–$20 RPM on logistics traffic | $2,200–$5,400 |
| Quote leads | 0.8% of sessions convert, so about 1,200 leads | — |
| Lead sales | 50% sell-through at $15–$45 per lead | $9,000–$27,000 |
| Sponsorships | 1–3 carrier, tool or newsletter sponsors | $500–$3,000 |

**Lead revenue is the lever, at 4–5× AdSense.** The site is built around routing every tool into the quote funnel.

## Global rules (apply to every phase)

1. **AdSense on every page.** Put this in `<head>`: `<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6620975821265271" crossorigin="anonymous"></script>`. Add `ads.txt` with `google.com, pub-6620975821265271, DIRECT, f08c47fec0942fa0`.
2. **Top banner on every page.** The text "Contact, if you are interested in this website/domain name/Sponsorship/Advertisement/Partnership" links to `https://web.works/contact`. The link target must never be shown as visible text.
3. **One inbox for every form.** All forms post through FormSubmit (AJAX) to the owner's single inbox. The address is assembled at runtime from encoded parts, so it never appears in HTML, JS source or visible text.
4. **Static and free.** Plain HTML/CSS/JS on GitHub Pages (free plan, `main` branch, root). No server and no paid APIs. All internal links are relative, so the site works on `*.github.io/totalexpress-com/` and on `totalexpress.com`.
5. **AdSense-safe.** Original long-form content, clear navigation, About/Contact/Privacy/Terms/Disclaimer pages, a cookie notice, and no deceptive buttons near ads. Ads never sit inside forms or tools.
6. **Trademark-safe.** Not affiliated with any business named "Total Express" or with any carrier. Carrier names are used only to identify their official tracking pages. No carrier logos.
7. **Accessible and fast.** WCAG AA contrast, keyboard focus, `prefers-reduced-motion`, self-hosted fonts, lazy YouTube embeds, and no layout shift.

## Phase 0: Research (done, see RESEARCH.md)
Read 40 sites across tracking, rate comparison, freight marketplaces, duty calculators, forwarding and logistics media. Record what each does and what we take from it.

## Phase 1: Brand, design system and shell
- Visual idea: **the shipping label is the interface.** Thick black label rules, a kraft-cardboard surface, stencil display type, a barcode that redraws as you type, and a rubber stamp that lands when a carrier is detected.
- Tokens: paper `#FFFFFF`, ink `#000000`, kraft `#C9A27A`, route blue `#1749D6` (actions), stamp red `#C8102E` (stamp and errors only). There is a dark theme too.
- Type: Big Shoulders Display and Stencil for display, Archivo for body text, IBM Plex Mono for tracking numbers. All are self-hosted under the OFL.
- Shell: the top banner, a header with search (Ctrl/⌘K), a theme toggle, a mobile menu, a footer with disclosure, and a cookie notice.

## Phase 2: Universal tracker (traffic engine)
- One input on the home page (shaped like a shipping label) and a batch tracker for up to 40 numbers on `/track.html`.
- Detection covers carrier patterns (UPS, FedEx, USPS, DHL, Amazon, OnTrac, SF, YunExpress, Cainiao, 4PX, DPD, GLS, Evri, Canada Post, Purolator, PostNL, Colissimo, Swiss Post and more).
- It also detects UPU S10 postal numbers with mod-11 check digit, mapped to 55 national posts; ISO 6346 container numbers with check digit, mapped to ocean lines; and air waybills with mod-7 check, mapped to airlines.
- Each candidate gets a confidence score. The tracker opens the official tracking page deep-linked where possible, and copies the number to the clipboard. History is saved locally on the device only.
- Carrier directory and carrier pages carry number formats, tips and an FAQ.

## Phase 3: Free tools (13)
Dimensional weight, freight class (2025 NMFC 13-tier density scale), CBM and container fit, air chargeable weight, landed cost/import duty (live FX), package size checker (UPS/FedEx/USPS limits), currency converter (live FX), delivery date calculator, unit converter, pallet calculator, commercial invoice generator (printable), and an Incoterms 2020 explorer.
Every tool ends with "Get real quotes for this shipment", which prefills the quote funnel.

## Phase 4: Lead generation (revenue engine)
- `/quote.html` is a 5-step funnel: mode → route → shipment details (fields change by mode) → timing and frequency → contact and consent. It has a progress bar, local autosave, prefill from query string, and a success screen explaining what happens next.
- The home page has a kraft lead band with mode chips that deep-link into the funnel.
- `/business.html` has two paths. Shippers can request a pricing program. Carriers, brokers, forwarders and 3PLs can apply to become **lead partners** and buy leads by lane and mode.

## Phase 5: Content (AdSense approval and SEO)
- 12 original long-form guides: tracking numbers, DIM weight, freight class 2025, LTL vs FTL, international shipping, landed cost, Incoterms, lost packages, packing, FCL vs LCL, package forwarding, and e-commerce shipping costs.
- An 80+ term glossary, a video library (lite YouTube embeds), and carrier pages.
- Structured data: WebSite + SearchAction, BreadcrumbList, Article, FAQPage. Plus sitemap.xml, robots.txt, an RSS feed and a search index.

## Phase 6: Community and funding
- `/support.html`: donation tiers (one-time or monthly) earmarked for operations, promotions, marketing, hiring talent, and contests and prizes. A pledge form, plus optional PayPal, Stripe or Buy Me a Coffee buttons that show once links are added in `assets/js/config.js`.
- `/contests.html`: a monthly Best Shipping Hack contest with an entry form and official rules, and an interactive Freight Class Challenge quiz.
- `/careers.html`: open roles and a talent application form.
- `/advertise.html`: sponsorship packages and a partnership form.

## Phase 7: Automation (self-updating)
- `.github/workflows/auto-refresh.yml` runs every 6 hours and on manual dispatch.
- `scripts/update_data.py` pulls logistics RSS feeds (FreightWaves, Supply Chain Dive, gCaptain, The Loadstar, Air Cargo News, Google News queries) into `data/news.json`, and ECB-based FX rates (Frankfurter) into `data/fx.json`.
- `scripts/build.py` rebuilds every page, the news page, home news, sitemap lastmod, RSS and the search index. The workflow commits only when something changed.
- FX tools also fetch live rates in the browser, so currency figures stay current even between workflow runs.

## Phase 8: QA and launch
- Headless browser test on every page: no console errors, the banner and AdSense tag present, the email not visible anywhere, forms reach their success state, tools compute correctly, and layout checked at 375px and 1280px.
- Push to `webworksa1/totalexpress-com` on `main`. Enable Pages: Settings → Pages → Deploy from a branch → `main` / root.
- Custom domain: A records `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` and `www` CNAME → `webworksa1.github.io`. Then add the domain in Settings → Pages and enforce HTTPS.
- After the domain resolves, submit `sitemap.xml` to Search Console and apply to AdSense with `totalexpress.com`. In AdSense, turn on Google's consent message (Privacy & messaging) for EEA/UK visitors.
