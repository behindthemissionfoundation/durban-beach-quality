# Do public spill reports improve the forecast? (18 December 2026)

Exploratory, on development data only (docs/EVALUATION.md, section 3). Scripts: `research/spills-2026-12-18/`
(reference only; `zones.py` is the place-name map). Reports: `data/research/spills-2026-12-17/reports.jsonl`.

## In plain words

- Each news report of a spill, overflow, pump-station or treatment-works failure, or a polluted river was linked to the
  beaches its water reaches, by river area (9 areas, from Tongati in the north to Umkomaas in the south), using the
  place names in its title. 913 of 1,362 such reports matched an area. Beach-closure reports were left out, because
  closures follow lab results (L35).
- **There is a signal on its own:** from April 2023, 21% of samples were unsafe when the beach's area had a report
  published in the 7 days before, against 15% without. This is clearer than the earlier stretch-of-coast match.
- **It does not improve Engine v1** on the test bench (lead 0, penalty, lower is better):

| Forecast | Penalty | Brier |
|---|---|---|
| Engine v1 | 0.528 | 0.1192 |
| v1 + reports in the last 7 days | 0.529 | 0.1198 |
| v1 + reports in the last 14 days | 0.538 | 0.1193 |
| v1 + last 7 days and 8-30 days | 0.521 | 0.1235 |
| v1 + last 3 days and 4-14 days | 0.546 | 0.1220 |
| The same four, trained from 2016 only | 0.545-0.570 | 0.121-0.125 |
| v1 + reports above the area's usual rate | 0.530 | 0.1216 |

  The one lower penalty (0.521) comes with worse chances (Brier) and is one of nine tries: it is noise, not a gain.
- Why: the beaches that are often in the news for spills are the ones that are often dirty, and v1 already knows that
  from their lab record. Reports rarely say when a spill started, arrive days late, and repeat chronic problems.

## What this means

- News reports are not a forecast input yet. They can still serve the public as a separate **spill notice** ("a spill
  was reported near this beach on ..., source"), which STANDARDS 5.5 already foresees: notices override the forecast
  and are not scored as one.
- The gain must come from records with real spill times and places: the city's overflow and pump-station logs.
  Public sources have now been tried for the model; by Andrew's decision (docs/DECISIONS.md), PAIA comes next, once
  drafted and approved.
