# Sources tried for the public sewage-spill report list (eThekwini + KwaDukuza..Ugu coast), 2015 – 17 Dec 2026

Harvest run 17 Dec 2026. All access was read-only, anonymous, with User-Agent `BeachWaterResearch/0.1 (non-commercial public-health research)`, at least 1.2 s between requests to one host (GDELT 7–30 s; Google News 5 s; Arctic Shift 3 s). No logins, sign-ups, form posts or contact with anyone.
Every response is saved under `raw/<sha256>` and listed in `raw/index.csv` (sha256, url, retrieved_at, content_type, status). There are about 3,000 index rows (about 380 MB).
The scripts are in `scripts/`. The `h_*.py` scripts harvest. `extract.py` builds `reports.jsonl`. `stats.py` produces the counts. `gazetteer.py` holds the place list.
Intermediate document stores are in `work/*.jsonl`, which keep the full text so it can be re-extracted.

## Result: `reports.jsonl`: 1,836 reports
- **By year (published):** 2015: 54, 2016: 70, 2017: 82, 2018: 67, 2019: 120, 2020: 101, 2021: 191, 2022: 388, 2023: 273, 2024: 136, 2025: 194, 2026: 160.
- **By source_type:** news 1,760, city 29, party 21, parliament 20, community 3, other 3.
- **By event_type (rule-based, approximate):** spill 938, beach_closure 324, overflow 189, river_pollution 171, other 150, pump_station_failure 55, wwtw_failure 9.
- **event_date:** filled in for 315 reports, from an explicit date or a relative day ("on Monday", "yesterday") within 60 days before publication. In every other report it is null.
- **status:** unknown 1,255, ongoing 455, resolved 126. Status comes from keyword rules and should be treated as a hint only.
- **Rough number of distinct events:** clustering by first named place plus a 14-day window gives about 1,000 clusters. A further 370 reports name no specific place. Many clusters are commentary, follow-ups or chronic problems rather than single incidents, so the true number of datable, located incidents is probably 600–900.

### Reports per area per year (by place named in title/place/waterbody)
| Area | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| North (KwaDukuza/Ballito/Tongaat/Umdloti/Umhlanga) | 3 | 7 | 5 | 11 | 14 | 11 | 61 | 90 | 40 | 24 | 43 | 12 |
| Central Durban (uMngeni..harbour) | 12 | 16 | 16 | 8 | 42 | 37 | 89 | 140 | 65 | 40 | 34 | 53 |
| South Durban (Bluff..Isipingo) | 3 | 5 | 2 | 6 | 8 | 18 | 19 | 61 | 37 | 19 | 20 | 23 |
| Toti..Umkomaas | 12 | 11 | 10 | 14 | 14 | 9 | 9 | 35 | 36 | 19 | 15 | 7 |
| Ugu (Scottburgh..Port Edward) | 17 | 19 | 36 | 19 | 12 | 11 | 23 | 30 | 16 | 21 | 13 | 5 |
| Inland eThekwini (Pinetown/Westville/KwaMashu/Phoenix..) | 4 | 9 | 6 | 9 | 13 | 10 | 10 | 33 | 22 | 15 | 14 | 17 |

## Method and limitations of `extract.py`
- **Relevance test.** A document is kept if it contains sewage or water-quality vocabulary and a place in the study area. The place list (`gazetteer.py`) has about 400 beaches, rivers, suburbs and treatment works from Zinkwazi to Port Edward.
- **Event test.** The title or the opening sentences must describe an event: a spill, overflow, pump-station failure, treatment-works failure, beach closure or river pollution.
- **Stricter rules for wider outlets.** National and provincial outlets (Citizen main site, Witness, GroundUp, Daily Maverick, SAnews, PMG, ActionSA, the water board, the legislature) need an unambiguous coastal-area place. Stories that only name Pietermaritzburg, Msunduzi or other provinces are dropped.
- **Water-supply stories.** Pump stations that serve drinking water are not counted. A pump-station sentence counts only if it also mentions sewage, wastewater, an overflow or a discharge.
- **Quote.** This is the best event sentence from the cleaned article text, verbatim except for two things:
  - It is cut at 300 characters.
  - Likely private-person names (two capitalised words that are not a known place or organisation and are not preceded by an official role such as councillor, mayor or spokesperson) are replaced with `[name removed]`. This is conservative, so a few place or organisation names are also masked.
  - City and parliament quotes are left unchanged.
- **Google News items** contain only metadata, so the title is used as the quote. Their `url` is the Google News redirect link. `source_url` is the outlet's home page.
- **Duplicates.** Exact URL repeats are removed. Separate reports of the same event are deliberately kept, and the same story syndicated across Caxton titles appears once per URL.
- **Known noise.** Some reports are opinion or letters, local-election or ward reports that mention sewage, and generic infrastructure stories. A spot check of about 70 random records suggests that roughly 80–85% are genuine reports of a sewage, pollution or closure problem in the area.
- **`party_mentioned_in_title`** is set when a news headline starts with a party name. Party-authored releases (ActionSA, DA) have `source_type: party`. The organisation is nonpartisan, so treat these as claims.

## Sources tried

| Source | Method | Worked? | Docs fetched → reports kept | Coverage | Notes |
|---|---|---|---|---|---|
| Caxton community papers on citizen.co.za: Berea Mail, Highway Mail, North Coast Courier, Northglen News, South Coast Herald, South Coast Sun, Southlands Sun | WordPress REST `/<title>/wp-json/wp/v2/posts?search=<term>&after=2015-01-01` (13 terms, full content) | Yes, the best source | ~9,600 docs → 1,070 | Jan 2015 – Dec 2026 | robots.txt allows. `rising-sun-chatsworth`, `tabletalk`, `amanzimtoti-tribune` are not on the network (404). Zululand Observer exists but is outside the area. |
| southcoastherald.co.za (own WP) | WP REST | Yes (duplicates the Caxton feed) | merged with SCH | 2015–2026 | |
| Rising Sun Newspapers (risingsunnewspapers.co.za; Chatsworth/Overport/Lenasia etc.) | WP REST | Yes | 797 → 100 | 2015–2026 | risingsunchatsworth.co.za redirects here |
| The Citizen (main) | WP REST, Durban/KZN-specific terms | Yes | 3,609 → 71 | 2017–2026 | |
| The Witness (thewitness.co.za) | WP REST, term × place queries | Yes | 2,093 docs (629 unique) → 119 | 2015–2026 | Pietermaritzburg stories excluded |
| Daily Maverick | Article sitemaps (`sitemap_index.xml`, 144,621 URLs) filtered by slug, then each article's documented `.md` endpoint | Yes | 362 → 49 | 2019–2026 | WP API returns 403. Search pages are client-side. Robots allow `.md`. Strong coverage by Tony Carnie. |
| GroundUp | `sitemap.xml` (20,353 URLs), slug filter, article HTML | Yes | 148 → 29 | 2017–2026 | Mostly national; text trimmed of sidebars |
| SAnews (GCIS) | sitemap (73,854 URLs), slug filter | Yes | 107 → 1 | 2026 | Little on local spills |
| East Coast Radio | sitemap index (122,227 URLs), slug filter; dates from Google-News sitemap `publication_date` | Yes | 335 → 115 | 2016–2026 | Article pages have no date; the sitemap date is used |
| Google News RSS search | `news.google.com/rss/search?q=<q> after:<d> before:<d>`, 6-month windows 2015–2026, 14 general and 12 site/area queries | Yes (titles only) | 7,197 items → 206 kept (after dropping titles already fetched elsewhere) | late 2017–Dec 2026 (sparse before 2019) | Gives IOL (Mercury, Daily News, Post, Sunday Tribune, Isolezwe), TimesLIVE, News24, EWN, SABC, M&G, Business Day headlines. One 503 rate-limit was retried with backoff. |
| IOL (iol.co.za) | direct | **Refused**: Cloudflare 403 on sitemap and articles | – | – | robots.txt also disallows ClaudeBot and anthropic-ai, so only Google News titles were used |
| News24 / TimesLIVE | Arc sitemaps are per-day (`/sitemap/YYYY-MM-DD/`, about 4,000 requests per outlet) | Not crawled | via Google News | | TimesLIVE RSS `arc/outboundfeeds/rss/` works for recent items only |
| SABC News | sabcnews.com | **Unreachable** (connection failure) | via Google News | | |
| EWN | robots allows `*` but disallows ClaudeBot/GPTBot | Not crawled | via Google News | | |
| Mail & Guardian | WP API 404 (Next.js site) | No | via Google News | | |
| GDELT DOC 2.0 API | 3-month and then 6-month windows from 2017 | **Failed**: HTTP 429 "limit requests to one every 5 seconds" and then connection resets, even at 30 s spacing (the shared egress IP appears rate-limited) | 0 | | Retry from the foundation's own server |
| eThekwini Municipality (durban.gov.za) | Re-fetched the 108 press statements and news pages matching sewage terms from the earlier crawl (1,298 pages) | Yes | 108 → 26 | **Aug 2025 – Dec 2026 only** (the site holds no older statements) | Date format is MM/DD/YYYY. Beach status page and weekly PDFs were covered by the earlier helper. GIS Water_Problems layer not touched. |
| eThekwini X/Twitter @eThekwiniM | x.com (login wall); nitter.net (placeholder notice page, RSS 410); xcancel.com (451); nitter.poast/privacydev (down); syndication.twitter.com (429) | **No usable public mirror** | – | | Not logged in |
| eThekwini Facebook / Instagram / Telegram | facebook.com and mbasic return a 302 redirect to login; Instagram shows a login wall; t.me/s/ethekwini does not exist | No | – | | |
| Ugu District Municipality (ugu.gov.za) | WP REST | Yes | 21 → 3 | 2021–2024 | |
| KwaDukuza Municipality | Joomla, no sitemap, search page only | Not harvested | | | Possible manual check |
| uMngeni-uThukela Water | WP REST | Yes | 28 → 2 | 2022–2023 | Tagged `other` |
| PMG (Parliamentary Monitoring Group) | `api.pmg.org.za/search/?q=&type=minister_question|committee_meeting`, 15 queries, then full records | Yes | 456 → 19 (+1 legislature) | 2021–2026 | robots: `Content-Signal: search=yes, ai-train=no, use=reference`. Only short reference excerpts and links are used. Many national replies list eThekwini among others. |
| KZN Legislature (kznlegislature.gov.za) | WP REST | Yes | 5 → 1 | 2026 | |
| DA national (da.org.za) | sitemap.xml slug filter | Yes | 42 → 2 | 2020–2026 | party |
| DA KZN (kzn.da.org.za) | Newsroom is Algolia/client-side, no sitemap | Not harvested directly | via Google News `site:` query | | DA KZN has several 2026 spill releases (Umhlanga River, Isipingo fish kill). Worth a manual pass. |
| ActionSA | WP REST, term × place | Yes | 40 → 19 | 2022–2026 | party (litigant in the 2025 High Court case) |
| IFP | Cloudflare challenge (403) | No | | | |
| groundWork | WP REST | Yes | 4 → 0 | | |
| WESSA (Blue Flag) | WP REST | Yes | 8 → 0 | | Blue Flag withdrawals appear in news instead |
| SDCEA (South Durban Community Environmental Alliance) | WP REST | Yes | 8 → 3 | 2019–2023 | |
| DUCT | WP REST | Site has only a placeholder post | 0 | | |
| Durban Green Corridor, WaterCAN site, Adopt-a-River | Joomla / Zoho / unreachable | No feeds | | | Adopt-a-River (Talbot lab tests) is cited heavily in news. WaterCAN sample API is covered in the earlier REPORT.md. |
| OUTA | Cloudflare 403 | No | | | |
| "Save our Rivers and Sea from Sewage" | web search | Found nothing public outside Facebook | | | Probably a Facebook group (login required) |
| Wavescape | sitemap.xml | Reachable, but no matching slugs | 0 | | Surf-report comments are not in the sitemap |
| surf-forecast.com etc. | not attempted beyond a robots probe | | | | |
| Reddit (r/durban, r/southafrica) | reddit.com JSON search | **Refused**: 403, and robots.txt is `Disallow: /` for all agents | 0 | | The Arctic Shift archive API was reachable (text search times out; date listing works). Bulk harvesting through it was **blocked by this session's permission system**, so it was not used. |
| Pushshift mirror (pullpush.io) | | 429: "does not provide free scraping for agents" | 0 | | |
| GitHub | `gh api search/repositories` (11 queries) and `search/code` (8 queries) | Yes | 1 blog page kept | | No repository scrapes Durban sewage events. Found: Itx108/AquaSafe-Durban (water-supply events, already known), fairdatapub-washcentre/ethekwini* (stormwater data), a TNJ Media blog page on the Dec 2025 High Court ruling, and a GeorgeGallop SA dashboard with generic text. Results are saved in raw/. |
| Web search (discovery only) | | Yes | | | Found kzn.da.org.za, EWN, M&G, Business Day and IOL items, which were added as Google News site queries |

## Gaps
- **City statements:** only Aug 2025 onwards. Older official notices are missing (a PAIA request or Wayback access would fill this; web.archive.org is blocked here).
- **Before 2019:** coverage is mainly local papers. Google News returns little before 2018, and GDELT failed.
- **2024 is thin** compared with 2022–23 (less flood damage, but also less reporting).
- **Specific areas:** Ugu and Toti–Umkomaas are thin after 2023. The north coast outside Ballito and Umhlanga (Tongaat, Zinkwazi) is thin throughout.
- **Townships and informal areas:** inland townships (Umlazi, KwaMashu, Inanda) are under-reported relative to the likely number of spills.
- **IOL titles:** IOL group titles (Mercury, Daily News, Post, Independent on Saturday) are represented only by headlines.
- **Social media:** X, Facebook and Reddit are inaccessible without login or permission. This is where most real-time resident spill reports live.

## Feeds that can be polled daily for a live "public spill alert"
1. Caxton WordPress REST for the 7 KZN titles: `https://www.citizen.co.za/<title>/wp-json/wp/v2/posts?search=sewage&after=<yesterday>` (also `sewer`, `e coli`, `pump station`, `beach closed`). This is the best signal, usually within a day.
2. The same WordPress REST pattern for The Witness, Rising Sun, ActionSA, Ugu, uMngeni-uThukela Water, the KZN Legislature and SDCEA.
3. Google News RSS search, e.g. `q=sewage (Durban OR eThekwini OR Umhlanga OR Amanzimtoti OR Ballito) when:1d`. This covers IOL, TimesLIVE, News24, ECR, SABC and EWN.
4. East Coast Radio Google-News sitemap (`/news-1.xml`), which includes publication dates.
5. Daily Maverick `news-sitemap.xml` and the `/rss` feed, with `.md` article fetches.
6. durban.gov.za press-statement listing (HTML) and the weekly beach-results PDF.
7. The PMG API for new written replies (weekly is enough).
8. GDELT DOC API (run from the foundation's own server), as a backstop.
