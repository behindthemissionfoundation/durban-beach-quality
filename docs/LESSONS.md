# Lessons from the prototype

Things the first prototype (`legacy/`) learned the hard way about the data. Each one must be handled by the new engine and
covered by a test that names the lesson.

## City results page (beachwater.durban.gov.za)
- L1. The data sits in the page as a JavaScript value `currentBeaches = [...]` (JSON). Each beach has `BeachName`,
  `Latitude`, `Longitude` and `BeachQuality` entries with `TestType` ("E.coli", "Enterococcus"), `TestDate` (`YYYY/MM/DD`)
  and `TestQuantity` (text: "230", "<10", sometimes empty).
- L2. Empty `TestQuantity` means no result, not zero.
- L3. "Warner-Baggies" always repeats the Warner result: one sample listed twice. Count it once.
- L4. The city changed a spelling: "Winkelspruit" became "Winklespruit Beach". Names need an alias list.
- L5. The page shows only the latest round(s); history exists only in saved copies (web archives).
- L6. The plain `http://` address no longer works through proxies; use `https://`.

## City results sheets (PDF)
- L7. The city keeps only the newest sheet online and deletes old ones: collect weekly, keep every copy.
- L8. Dates on the sheets mix day-first and month-first (e.g. 03/12/2025 may be 3 December or 12 March). Decide with the
  publication date: a sample cannot be taken after publication; if both readings fit, take the nearer one; flag readings more
  than 45 days before publication.
- L9. Rows read as `date [NAME] value OPEN|CLOSED`; values may contain spaces ("24 196") or a "<". Sheets give E. coli only.
- L10. Long names wrap: the name is printed above and below its row ("UMHLANGA" / row / "MAIN"). Rejoin them.
- L11. Sheet names differ from page names (e.g. "TOTI MAIN" = Amanzimtoti Main, "BRONZE BEACH" = Umhlanga Rocks Bronze,
  "PIPELINE" = Amanzimtoti Pipeline) and use curly apostrophes ("ANSTEY’S").
- L12. The same sheet is mirrored on several city sub-sites (www., environment., ethekuat., tenders., architecture.,
  visitdurban.travel): identical results, count once.
- L13. File names on the city site are not reliable dates; the upload folder date (`/uploads/0000/<n>/YYYY/MM/DD/`) is the
  best publication date available.
- L37. Sheets before mid-2024 print names and status in mixed case ("Bronze Beach 97 Open"), and every sheet prints
  its own publication date ("06 FEBRUARY 2025"): use that date, not the capture date, when importing archive copies.
- L38. A date that is old either way it is read follows the order the rest of its sheet uses (these sheets write
  day-first), not "nearest to publication". Year typos ("03/02/2024" on a 2025 sheet) are fixed only in
  config/corrections.toml, with evidence; every old or corrected date is listed in the data-quality report.

## Other labs and secondary readings
- L14. Talbot (independent lab) results were read by hand from images and articles; all 820 were checked against the
  pictures. Keep the lab separate from the city's (column `lab`).
- L15. Search-engine snippets, noticeboards, beaches outside eThekwini and DUT (IWWT) readings were left out as untrusted or
  out of scope. Revisit DUT with a written rule.
- L16. On 81 same-beach, same-day pairs (Nov 2022 to May 2024) city and Talbot agreed on safe/unsafe 76 times (median ratio
  1.0): the labs are comparable.

- L33. Hand-copied rows can carry slips: 3 Talbot rows (sampled 2026-06-26) give a publication date a day before
  sampling. The reader leaves such rows out with a reason; fix them through a corrections file, never in the raw file.

## Both
- L17. The same result appears in many saved copies: one row per lab, beach, indicator and sampling date, earliest
  publication wins; record how many copies showed it and whether any disagreed.
- L18. Sampling times are never published; 09:00 is assumed (setting `sample_hour_local`).
- L19. Positions for Point and Doonside are not on the city page; they were read from a map (approximate).
- L20. A website "10" may really mean "<10".
- L21. City results had far fewer unsafe readings from December 2025 to September 2026. Cause unknown: do not "fix" it,
  but test for it (a change of lab method would matter).

## CWQM
- L22. CWQM runs on a Mac with a case-insensitive disk: `start_files/init_c.csv` resolves to `init_C.csv`. On Linux, copy it.
- L23. CWQM's `model.py` needs NumPy < 2.3.
- L24. Lab results barely move CWQM (its filter trusts high readings least). Not a replay bug.
- L25. CWQM has no licence: run it only on a copy, never its `main.py` without `WOZA_DRY_RUN=1`, never copy its code or values.

## Archive search (2026-12-17)
- L26. Before 2021 the same results app ran at `http://www.durban.gov.za:153/` with the same `currentBeaches` data, so the page reader reads 2019–2020 copies unchanged.
- L27. 2008–2010 city pages hold weekly E. coli and Enterococcus counts in a different table layout; 2010–2016 pages hold only a colour rating per beach (no counts, no dates). Both need their own reader (source `city_site_old`).
- L28. Common Crawl cuts files off at 1 MiB, so large PDFs from it are unreadable. Get full copies from web.archive.org, which refuses the cloud machine but not a home computer (`tools/wayback`).
- L29. The city's old results sheet lived at one address (`storage/PDF Documents/Beaches_Pools.pdf`) and was overwritten each week; every archived copy may be a different week.

## Weather, ocean and rivers (2026-12-17)
- L30. River flow (GloFAS via Open-Meteo) is on a ~5 km grid: the cell at a mouth is often empty, and neighbouring
  small rivers can share one cell. The uMngeni cell first noted (-29.775, 30.975) is a side stream (~2 m3/s); the main
  channel is at -29.825, 30.975 (~59 m3/s). Every river cell is chosen by probing and recorded in config/inputs.toml.
- L31. Open-Meteo's free daily limit is shared by everyone behind the cloud machine's address and can run out early in
  the day. The fetcher stops cleanly and resumes; the servers will have their own address.
- L32. Off Durban, Open-Meteo's marine sea temperature and sea level are empty; waves and currents have values.
- L34. Open-Meteo's default ocean models start in October 2021 (earlier years come back empty). Wave history before
  that comes from ERA5 ocean (`models=era5_ocean`, about 50 km grid, waves only, no currents).

## Spill reports (2026-12-17)
- L35. News reports of beach closures mostly follow a bad lab result: using them to predict results is circular.
- L36. News spill reports matched by stretch of coast barely predict unsafe results (19-20% vs 17%): match by where
  the water goes, use spill dates not publication dates, and merge repeated reports of one chronic problem.

## Thesis ratings, 2003-2013 (2026-12-17)
- L39. Johnson (2015) rates each beach per month, not per sample: with about two samples a month, "Poor" means roughly
  that at least one sample that month was high. Kept in its own table (monthly_rating), never mixed with lab results.
  It writes "F" (fair) for the guideline's "Sufficient", repeats some chapter-3 tables in Appendix A, and spells
  apostrophes with a reversed double quote. All 9,361 ratings agreed between two different PDF text readers.
- L40. Warner Baggies was a separate sampling site in 2003-2013; today the city prints Warner's result under that name
  (L3). Its thesis tables are left out rather than merged into Warner.
- L41. Only the 2009 captures of the old city page print test dates (248 results, Feb to May 2009). Late-2008 and
  2010 pages print counts without dates; 2011-2016 pages load results with scripts that were not saved. Checked
  against the thesis: in 4 of 240 months the page shows a high result (e.g. Umlaas E. coli 4,100, May 2009) where
  the thesis rates the month not poor, so the thesis data set is not identical to what the city published. Treat
  the thesis ratings as approximate labels.
- L42. City E. coli results were unsafe far less often from December 2025 to August 2026 (2-4% a month, against
  10-30% before, including summer months), then rose again (13% in October 2026). The cause is unknown (cleaner
  water, a lab or method change, or different sampling; "<10" starts appearing in August 2026). The archive also has
  whole months missing (for example January-March 2023, March-May 2026). Models must follow recent conditions, and a
  score over the whole period mixes two regimes.
- L43. On lab results alone, the best a model does is a little better than the beach's track record (Engine v1,
  penalty 0.539 against 0.566). Adding the last three results, or dropping inputs, made it no better. The next gains
  must come from new information (rain, rivers, spills), not from reshaping the same results.
- L44. Where CWQM runs (6 central beaches, 273 beach-days, 35 unsafe), CWQM catches 1 unsafe day in 35; Engine v1
  and CWQM score the same (0.652 against 0.659), and "same as last time" scores best (0.480). With only 35 unsafe days
  no difference there is proven yet.
- L45. Engine v1 alone could call a beach "lower risk" just after an unsafe test (Garvies, 520, on 10 December 2026).
  A safety rule, never below the warning line while the last published result is unsafe, also scores better on the
  bench (penalty 0.528 against 0.539; central beaches 0.597 against 0.652, at lead 0). It is part of Engine v1.
- L46. Rain did not improve the forecast (18 December 2026, `reports/evaluation-v2-trial-2026-12-18.md`). Engine v2
  (v1 plus rain in the 24 hours, 1-3 days and 3-7 days before 06:00 on the issue day, from the forecast-time weather
  record) scored worse than v1 at every lead (lead 0 penalty 0.536 against 0.528; leads 1-3 worse by 0.016-0.027).
  Unsafe results are more common after 5-15 mm of rain (28% against 16% after a dry night), but v1's inputs already
  carry most of it. Four other variants (rain weights fitted on 2022+ only, one or two rain windows, a heavy-rain flag)
  scored 0.535-0.566. Even a hindsight upper bound (the real rain up to 10:00 on the sampling day, GloFAS river flow the
  day before) scored 0.548-0.567. So better rain forecasts or river flow will not help on their own: the next gain
  must come from spill and sewer information. v1 stays live; v2's code (`weather.py`, `model_v2.py`) is kept for
  later models (`swimrisk evaluate run --trial-v2`).
- L47. Public spill reports, linked to beaches by river area, carry a signal alone (21% unsafe after a report in the
  area's last 7 days, against 15%, from April 2023) but do not improve Engine v1 on the bench (nine variants, lead 0
  penalty 0.521-0.570 against 0.528, Brier always worse). v1's beach record already holds most of it. See
  docs/research/spill-signal-2026-12-18.md. Use reports as a public spill notice, not as a forecast input; the model
  needs the city's own overflow and pump-station logs.
