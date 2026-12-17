# Public sewage-spill reports: what we collected and what it tells us (2026-12-17)

Method notes and every source tried: [spill-reports-sources-2026-12-17.md](spill-reports-sources-2026-12-17.md).
The list: `data/research/spills-2026-12-17/reports.jsonl`. The harvest scripts (reference only; they will be rewritten
as engine code with tests): `research/spills-2026-12-17/`.

## In plain words

- We found **1,836 public reports** (2015 to December 2026) of sewage spills, overflows, pump-station failures,
  polluted rivers and beach closures along the coast from Zinkwazi to Port Edward. Most come from local newspapers.
  Probably 600 to 900 separate incidents; about 1 in 6 reports is noise (letters, election pieces).
- Only 1 in 6 reports says **when** the spill happened; the rest only say when the story was published.
- **First check (exploratory, development data only, not the locked test):** after a news report of a spill, overflow
  or pump failure on the same stretch of coast, 19 to 20% of city samples were unsafe, against 17% otherwise.
  That is a **weak signal**. Reports of beach **closures** line up more strongly (28 to 29% within 3 days), but
  closures usually *follow* a bad lab result, so using them would be circular and is not allowed (STANDARDS 1.3).
- So news reports alone are **not yet the game changer**. Likely reasons, each fixable in part:
  1. Matching is coarse (four stretches of coast), so a spill in Umhlanga counts against Westbrook too.
  2. Publication comes days after the spill; the spill date is usually missing.
  3. Chronic problems (the same broken pump station for months) are reported again and again, so a report does
     not mean a new spill.
  4. Many spills are never reported, especially in townships upstream, which reach the sea through rivers.
  5. We hold only about 1,600 city results, so small effects are hard to see.

## What this means for the plan

1. Keep the spill list as one input, but build it properly: one **event** per incident (merge reports), a place on
   the map, which river or outfall it drains to, and the best available spill date.
2. Link events to beaches by **where the water goes** (river mouths, currents), using the city's sewer map and
   river cells, not by stretch of coast.
3. The strongest source would be the city's own **sewer overflow and pump-station failure logs**. They are not
   public; the PAIA request (the last step, as decided) is how to get them. This finding strengthens that case.
4. Live alerts: the feeds listed in the sources note can be checked daily from the server.

## Privacy and copyright

- Quoted sentences are **not** stored in this repository (they may name residents, despite masking); titles, links,
  dates and place names are.
- The full pages (about 380 MB) are not stored here either: they are newspapers' copyrighted articles and this
  repository will become public. `fetched_pages_index.csv` lists every page with its fingerprint, so each can be
  fetched again and checked.
- Sites that refuse AI crawlers (IOL, EWN, Reddit) were not crawled; only search-engine headlines were used.
- The Reddit harvester was not kept.
