# Evaluation protocol (the test bench)

Version 1, written 17 December 2026, **before any model was scored**. These rules decide whether a forecast is good
enough to show to anyone. Changes are added at the bottom, dated, with the reason; a score made under an older version
says which version it used (docs/STANDARDS.md 1.1).

## In plain words

We pretend to be the engine on every past day. Each morning we make a forecast using only what was public by then.
We check it against the lab result that came later, and compare it with simple guesses: "always safe", "same as last
time", and "how often this beach is usually unsafe". We also compare it with CWQM where CWQM covers the beach. A model
goes live only if it clearly beats all of them, its "1 in 6" really means about 1 in 6, and it then keeps winning on
samples taken after it was frozen.

## 1. What is being predicted

- **Unsafe** means one city-lab E. coli result of 500 or more per 100 mL. This is the city's "poor" line and the one the
  project already uses (reports/data-quality.md).
- **The unit scored** is one beach on one sampling day. If a beach has several city results that day, the merged
  result (lesson L17) counts once.
- **Results printed as limits:** "<10" counts as safe. ">N" counts as unsafe when N is 500 or more. A result whose limit
  cannot say which side of 500 it is on is left out and counted in the report.
- **Not scored as the main target:**
  - Talbot results are scored separately: it is a different lab, with different sites and timing.
  - Enterococci are scored separately, with the same rules and the city's printed line.
  - The thesis monthly ratings (2003–2013) are not samples (L39, L41). They may be used as background facts about a
    beach, never as scored outcomes.
- **The national grade** (Excellent/Good/Sufficient/Poor) shown on the site is a summary of past samples under the
  DEA 2012 rules, not a forecast. It is checked against the rules by unit tests, not scored here.

## 2. What a forecast may use (no peeking)

- **Forecast time:** 06:00 South African time on the issue day. Forecasts are made for the issue day (lead 0) and the
  three days after it (leads 1–3).
- **Lab results:** only results whose `public_by` date is **before** the issue day. A result published on the issue
  day may have appeared after 06:00, so it is not used.
- **Weather and ocean:** only the archived forecasts as they were issued (datasets with `hindsight = false` in
  config/inputs.toml), from runs that started before the forecast time.
- **Hindsight data:** reanalysis (ERA5, ERA5 ocean) and GloFAS river flow are "hindsight": they were made later with
  what really happened. They may be used to explore and to train. A score from a model that uses them as inputs at
  forecast time is labelled **hindsight** and does not count for the pass marks. It counts only once the same input
  comes from a source available at forecast time. Until then, river flow can be scored only as a hindsight upper
  bound.
- **Spill and news reports** are dated by when they were published, not when the spill happened. Closure reports are
  not inputs, because they follow lab results (L35).
- **Background facts** fixed before 2017 (thesis ratings, beach position, drainage maps, sewer layout) may be used
  freely. Sewer and drainage maps must be the version saved in the archive, with its date. Layers that change over time
  are used only from their saved date forward.
- **One door for inputs:** every input passes through a single function that is given the forecast time and reads
  only rows public before it. A test feeds it data with false future values added and checks that no feature changes.

## 3. Periods

- **Development (seen):** everything up to 31 December 2026. It may be used to build, choose and tune models.
  - **Walk-forward validation:** for each half-year from April 2023 to December 2026 (winter April–September, summer
    October–March), a model trained only on data before that half-year forecasts every sample in it. Scores are
    pooled over those half-years. 2023–2026 is used because it is the period with regular samples (about 15 or more a
    year at the main beaches).
  - Earlier years (2009, 2017–2022) are training data only: they are too thin to score on.
- **Locked test (unseen): prospective.** A model version is frozen when its code, settings and training data are
  committed and tagged, with the tag recorded in docs/DECISIONS.md. Its locked score covers only city samples taken
  **after** its freeze date, forecast by the daily collector on the server, using exactly what that collector had
  saved. Nobody may tune on these samples. The first locked score is reported after at least 6 months **and** 300 scored
  beach-days. After that the score is updated monthly and the full report is published yearly.
- Retraining a frozen version on newer data makes a new version, with a new freeze date.

## 4. Yardsticks (the guesses to beat)

Each yardstick is scored on exactly the same beach-days as the model, under the same no-peeking rules:

1. **Always safe:** a 0 chance of unsafe water every day.
2. **Same as last time (persistence):** the chance is the training-period rate of unsafe results that follow a
   last-published result in the same class (unsafe, or safe), for that beach group. This turns "same as last time"
   into a chance, so it can be scored fairly.
3. **The beach's track record:** the beach's unsafe rate over the previous 24 months of training data, smoothed toward
   the coast-wide rate (equal to adding 4 pretend samples at the coast-wide rate).
4. **The city's own status:** the "open" or "closed" status last published before the forecast time, where it exists.
   It is a yes/no flag, so it is scored on misses and false alarms only.
5. **CWQM (Woz'olwandle):** its private replay outputs, only on the beaches and days it covers. These are used for
   comparison only, never as an input (config/sources.toml).

## 5. Measures

At every lead time, overall, per beach and per beach group:

- **Penalty**, the main measure: (5 × missed unsafe days + false alarms) ÷ beach-days. A warning is raised when the
  chance is 1 in 6 or more (`miss_cost` = 5, docs/DECISIONS.md).
- Missed unsafe days and false alarms as counts and rates (sensitivity and specificity).
- **Brier score**, and Brier skill against the track record.
- **Ranking:** ROC AUC and precision-recall AUC. With few unsafe days, the second tells more.
- **Calibration:**
  - the expected calibration error, from 10 equal-count bins;
  - a reliability table showing, in each bin, the chance given against what happened.
- **95% ranges** for every measure, and for every difference between a model and a yardstick:
  - from 2,000 resamples of whole weeks, Monday to Sunday, so that days which belong together stay together;
  - with a fixed random seed of 20261217.
- **Sampling bias check:** the city samples more often after floods and incidents (Mbatha 2024, in docs/research/fresh-avenues-2026-12-17.md, B3b).
  Every score is repeated leaving out any sample taken within 4 days after another sample at the same beach.

## 6. Pass marks

A model may be shown privately (MVP) when, in walk-forward validation (section 3) at lead 0, it meets every point:

1. **Lowest penalty:** its penalty is lower than every yardstick's. The 95% range of the difference with the best
   yardstick lies wholly below zero.
2. **Catches more unsafe days than "same as last time":**
   - at the specificity persistence reaches, its sensitivity is at least 10 points higher;
   - its sensitivity is at least 30% at a specificity of 0.85 or more.

   This is the Heal the Bay NowCast gate, adapted (docs/research/fresh-avenues-2026-12-17.md, A1).
3. **Honest chances:** the expected calibration error is 0.05 or less. No reliability bin with 30 or more beach-days is
   off by more than 10 points.
4. **Beats CWQM where CWQM runs:** its penalty is lower than CWQM's on the beach-days CWQM covers. If the 95% range of
   the difference crosses zero, we say "no worse than CWQM", not "better".
5. **Leads 1–3:** they must pass points 1 and 3. If a lead fails, that lead is not shown.

Per beach:

- A beach shows the model's chance only if the model's penalty there is lower than that beach's track record.
- Otherwise the beach shows its track record and grade, with the words "not enough evidence for a daily forecast yet".
- Beaches with fewer than 3 unsafe days in development cannot be checked one by one. They use the pooled model only if
  it passes for their beach group.

Going public also needs:

- the locked score (section 3) to pass points 1 to 3;
- a water-quality specialist's review (docs/DECISIONS.md).

## 7. Reports

- Each scoring run writes reports/evaluation-<model version>-<date>.md. It holds every measure in section 5, every
  yardstick, the counts of left-out results with reasons, the hindsight label where it applies, and this protocol's
  version.
- Every live forecast is stored with its model version and exact inputs (docs/STANDARDS.md 1.7), so anyone can redo
  the locked score.

## Changes

- Version 1, 17 December 2026: first version.
- Version 1.1, 17 December 2026, before any model was scored: three clarifications found while building the bench.
  (a) Yardstick 3 uses every result published before the issue day and sampled in the 24 months before it, not only
  results inside earlier half-years; this is what the city itself could have known on that day. (b) Yardstick 4 is
  scored only on beach-days where a status had been published, so it is compared on fewer beach-days and gets no range;
  its Brier, AUC and calibration figures are printed but, as section 4 says, only misses and false alarms count.
  (c) Yardstick 2 is pooled over all beaches for now, because beach groups are not defined yet.
  (d) config/settings.toml `development_start` now matches section 3 (1 April 2023; it said 1 January 2024).
