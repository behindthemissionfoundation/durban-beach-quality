# Handover: Safe to Swim engine (17 December 2026)

Read this first. It replaces the chat history.

## The task
Build Behind the Mission Foundation's own beach water-quality prediction engine for Durban: predict E. coli and a swim rating
per beach, and be measurably more accurate than the existing model, CWQM (`../cwqm`, by Justin Pringle, feeds wozolwandle.com).
"Better" must be shown on lab samples the engine was not trained or tuned on. If the data cannot support the claim, say so.
Andrew runs the foundation. Explain in plain language, run the commands, and give him something to open and look at.

**Stop point:** show Andrew the sample count, the baseline scores and a one-page recommendation. Build the engine only after he agrees.

### Design requirements
- The worst error is calling unsafe water safe. Report missed-unsafe and false-alarm rates for each beach.
- Give a probability or range with each rating. Show "not enough information" when inputs are missing or stale; never default to Good.
- Show which inputs were observed, forecast or missing, and the date of the last lab sample. Official closures override the model.
- Rating thresholds live in one settings file. Split by time, never randomly. Judge forecasts only on weather available at the time.
- Repeatable: fixed seeds, saved inputs, automated tests. Prefer the simplest model that wins.

### Limits
- `../cwqm` is reference only: do not edit, reset or commit it (it holds uncommitted work). Run it only on a copy.
- Never run its `main.py` without `WOZA_DRY_RUN=1` and a local `WOZA_JSON_OUT`; it writes to a live database otherwise.
- CWQM has no licence: do not copy its code or calibrated values into this engine without Justin Pringle's written permission.
- Do not email, request keys, publish, push or create a public repository without Andrew's explicit yes.
- Do not present output as swim advice. A water-quality specialist must review it before public use.

## Andrew's answers
- For the general public. Cover every beach the city publishes results for.
- Background: files in `~/Desktop/Behind the Mission Foundation` and behindthemission.co.za.
- **Still to ask:** how far ahead people need a rating; how they receive it; contacts at eThekwini, UKZN or with Justin Pringle;
  which rating scale; how many false alarms equal one missed unsafe day (`miss_cost`, my placeholder is 5).

## What exists
| File | What it does |
|---|---|
| `settings.toml` | thresholds and scoring choices |
| `sts/collect.py` | saves the city's current page and PDF. Not scheduled. The city deletes old PDFs, so run it weekly |
| `sts/samples.py` | builds `data/samples.csv` and `data/beaches.csv` from `data/raw/site` and `data/raw/pdf` |
| `sts/weather.py` | hourly Open-Meteo rain and wind, November 2021 on, in `data/weather` |
| `sts/features.py`, `sts/score.py` | inputs known at the time; scores every method |
| `sts/replay_cwqm.py` | replays CWQM for past dates on a copy |
| `sts/report.py` | results page. Cannot run until `docs/recommendation.html` is written |
| `docs/data-request-ethekwini-DRAFT.md` | request letter, not sent |
| `share/` | the two spreadsheets given to Andrew |

Run with `.venv/bin/python -m sts.<name>` from this folder. The test file had 10 passing tests; one collector test was added
later and has not been run. This folder is not a git repository.

## Data
- **Main table (rebuilt 17 December, morning):** 2,090 E. coli results, 403 at 500 or more, 44 beaches, 24 December 2021 to
  14 December 2026. City 1,358 (214 unsafe); Talbot 732 (189 unsafe). The `lab` column keeps them apart.
- **Talbot readings are checked and merged.** All 820 values read from Talbot images, and the 2022 article images, were compared
  with the pictures by eye: no errors. Snippets, noticeboards, IWWT (DUT) readings and beaches outside eThekwini are left out.
- **The labs agree:** 81 same-day pairs (November 2022 to May 2024), median ratio 1.0, same safe/unsafe verdict on 76. The
  different unsafe shares come from different dates.
- **Talbot stopped covering the central beaches** after 28 August 2025, apart from one sheet on 14 December 2026.
- **Rain finding checked with a second source (ERA5):** on the six central beaches about 1 in 4 samples was unsafe after a dry day.
- UKZN thesis (Johnson 2015, hdl 10413/13188) analysed city results for 2003 to 2013 but prints only averages.
- South African guideline (DEA 2012, as cited in that thesis) rates a beach over many samples: E. coli 250 or less (95th percentile)
  Excellent, 500 or less (95th) Good, 500 or less (90th) Sufficient, otherwise Poor. The original guideline was not opened.

## Early scores (city results only, before Talbot was added; superseded by `outputs/scores.json`)
1,046 city results from 2024 on, 138 unsafe. Only results at least 7 days old were used for each prediction.

| Method | Unsafe missed | False alarms |
|---|---|---|
| Always Good | 100% | 0% |
| Rain rules, 24 / 48 / 72 h | 74 / 71 / 68% | 10 / 12 / 24% |
| Repeat last result | 60% | 8% |
| Beach's own track record | 26% | 31% |
| First statistical model | 31% | 27% |

The first model does not beat the beach's track record. Rain has little skill, and none at the central beaches.
**CWQM has no score yet.**

## Next steps, in order
1. The CWQM replay for all 171 dates runs from the session scratchpad as shards 0/2 and 1/2 into `outputs/cwqm_replay_*.csv`.
   Confirm every date is there. If it was interrupted, rerun: `PYTHONPATH="$PWD" ../cwqm/.venv/bin/python -m sts.replay_cwqm
   --cwqm <copy> --shard 0/2` (then 1/2), on fresh copies of `../cwqm` without .venv and .git. It takes about 90 minutes.
2. Run `sts.score`. Do not adjust the model against the same test samples.
3. Write `docs/recommendation.html`, run `sts.report` and `sts.share`, and check in with Andrew.

## Known limits
- Sample times are not published; 09:00 is assumed. Archives hold only some sampling rounds. A website "10" may mean "<10".
- PDFs mix day-first and month-first dates; the publication date settles them.
- City results had far fewer unsafe readings from December 2025 to September 2026. Cause unknown.
- Point and Doonside positions are approximate. Weather is model output, not measurement.
