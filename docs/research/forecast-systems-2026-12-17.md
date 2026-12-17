# Beach forecast systems: what the best do (research, 17 December 2026)

Gathered by a research helper on 17 December 2026. VERIFIED = page or endpoint opened; UNVERIFIED = from search summaries,
check before citing.

## Headlines
1. Auckland's Safeswim wins on data, not maths: live sewage-overflow sensors override the forecast (black pin for 48 h), and
   an accuracy audit is published every year (forecast matched samples 85–93% of the time since 2019). VERIFIED (safeswim.org.nz/about, /faqs).
2. Most operational models miss most unsafe days out of sample (Chicago random forest caught 7–12%; Hong Kong about 30–70%,
   UNVERIFIED). CWQM missing 85% is typical. Serious programmes report against "repeat the last sample" (persistence).
3. Cape Town has a public JSON API (beachalerts.capetown.gov.za/api/beaches, /api/beaches/stats, /api/alerts/active): 72 sites,
   short-term flag Green/Amber/Red from the latest samples, plus a rolling 365-day SA 2012 grade. No model. VERIFIED.
4. eThekwini must publish E. coli results weekly under a High Court order of 18 Dec 2025, complying while it appeals.
   Comms plan VERIFIED: https://economic.durban.gov.za/uploads/0000/13/2026/01/16/ethekwini-beach-water-quality-comms-plan-2026.pdf
   Leave-to-appeal judgment (UNVERIFIED): https://www.polity.org.za/article/ethekwini-metropolitan-municipality-v-democratic-alliance-and-others-30362023p-2026-zakzphc-97-2026-10-02
5. No trace found online of the earlier "Can I Swim Here?" tool.
6. Legal risk: in Nov 2025 eThekwini called redflagbeach.com "fraudulent" and took legal steps against it (VERIFIED, Time Out:
   https://www.timeout.com/durban/news/durban-celebrates-blue-flag-beaches-warns-of-fake-red-flag-site-110325). Our tool needs
   visible methods, sources and disclaimers.

## Systems
- Safeswim (Auckland; DHI models): per-beach models from rules to statistical to hydrodynamic; rain, wind, tide, sewer sensors,
  lifeguard reports, manual overrides; updated every 15 min. Green < 2% illness risk ("about 2 in 100 swimmers"), red higher,
  long-term alert > 10%, black = wastewater overflow. Beach added only once a model is tested. Independent expert panel. No API.
- Cape Town: beach page shows latest result and date, tests done / passed / last failed test, last 8 results, sampling frequency,
  3-day weather, lifeguard link, tiered push alerts. Open data portal has an older "Coastal Water Quality" file (to 2022).
- Sydney Beachwatch: API https://api.beachwatch.nsw.gov.au/public/sites/geojson (VERIFIED), 246 sites, pollution forecast
  Unlikely/Possible/Likely from a rainfall rule.
- England: Environment Agency pollution risk forecasts (weather and tide; 171 of 424 sites in 2023); Surfers Against Sewage alerts
  from water companies' overflow monitors (UNVERIFIED). Reading University 2024 criticised missed extreme events.
- Heal the Bay NowCast (California, Stanford): 20 beaches daily; state targets sensitivity >= 0.30 and >= 0.10 above persistence,
  specificity >= 0.80 (UNVERIFIED). Searcy & Boehm 2021 (doi 10.1021/acs.est.0c06742), 2022 (doi 10.1021/acs.est.2c05972).
  Code: github.com/rtsearcy/NowCast (UNVERIFIED).
- USGS / EPA Virtual Beach, Ohio: per-site regression; goals >= 80% correct, sensitivity >= 50%, specificity >= 85%
  (https://pubs.usgs.gov/sir/2013/5166/).
- Chicago: random forest 90–93% accuracy but 7–12% sensitivity; qPCR hybrid raised it to 11.2% (PMC6549907); github.com/Chicago/clear-water.
- Hong Kong EPD: daily forecast since Aug 2023, regression on recent results, rain, onshore wind, tide, salinity, sun, temperature;
  Good/Fair/Poor/Very Poor. VERIFIED press release.
- Ireland: council "prior warnings" when heavy rain is forecast (UNVERIFIED).
- Swim Guide: latest test, else historical pass rate (VERIFIED about page).
- Boston Charles River (github.com/codeforboston/flagging, VERIFIED docs): hourly logistic regression on rain windows, days since
  rain, light, flow; red flag 48 h after any sewer overflow.
- qPCR rapid tests (EPA 1609.1/1611.1): results in 3–4 hours, 2–5x the cost of culture tests (UNVERIFIED).

## Durban and South Africa
- Woz'Olwandle (VERIFIED wozolwandle.com): Point to Country Club, 36 boxes of 200 m; rain-driven loads from 6 drains and the
  Umgeni; wind currents, waves, about 2-day die-off; Kalman update from samples; hourly on observed (uShaka wind, Point rain from
  eThekwini FEWS) or Open-Meteo forecast. Good/Acceptable/Poor per hour. No sewer input, no published accuracy. Dr Justin Pringle,
  UKZN, launched March 2023.
- DUT IWWT publishes independent rounds (April 2025, UNVERIFIED). Talbot results 2022–23 often disagreed with the city's (UNVERIFIED).
- Central Durban: no Blue Flag for a fifth year in 2026/27 (UNVERIFIED, Daily Maverick 14 Dec 2026).
- Sewage leads (UNVERIFIED): Executive Committee reports (sewer faults 2,368 in January 2026); Mahatma Gandhi pump station failure
  May 2026; PAIA for pump-station telemetry and spill logs.
- Ocean data: Open-Meteo Marine API (waves, SST, currents, sea level) VERIFIED for Durban; Copernicus Marine global model
  (UNVERIFIED); tides from the SA Navy Hydrographic Office (not checked).
- behindthemission.co.za (VERIFIED): policy agenda asks for sewage "out of our rivers and off our beaches", cites the December 2025
  order; promises public data tools and published methods; toolkits in English and isiZulu. No beach tool yet.

## Lessons for our engine
- Inputs in order: live sewer overflow / pump alarms as a hard override; recent samples and track record; rain over 0–24, 24–48,
  48–72 h and days since rain; river flow; wind, currents, tide, sunlight.
- Small data (about 50 samples per beach): regularised or hierarchical models pooling beaches, persistence as a feature; tune for
  catching unsafe days at a fixed false-alarm rate, never for overall accuracy.
- UX: daily state plus long-term grade; plain risk wording; a separate sewage-spill state the model cannot overrule; timestamps
  and observed/forecast labels; per-beach history and last failed test; tiered alerts; honest "not enough data".
- Validation: hold out future seasons; report against persistence and CWQM; explicit targets; publish a yearly accuracy audit;
  list a beach only once it passes.
