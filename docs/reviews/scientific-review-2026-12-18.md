# Independent scientific review: Safe to Swim (Engine v1, v2 rain trial, spill-report trial)

Reviewer: Claude (independent review agent), acting as an environmental epidemiologist / statistician familiar with
beach nowcast systems (Heal the Bay NowCast, EPA Virtual Beach, UK/EU bathing-water prediction).
Date: 18 December 2026. Code reviewed at commit `e2d0be2`.

What I did myself, not taken from the documents:

- read the code that defines the target, the no-peeking rules, the model, the yardsticks, the measures and the live
  forecast;
- reran the test suite (205 passed, 4 skipped: they need a test database);
- reran the bench (`swimrisk evaluate run --until 2026-12-17`), which reproduced `reports/evaluation-v1-2026-12-17.md`
  exactly;
- dumped every forecast and computed extra figures with scratch scripts (kept outside the repository): proper-score
  differences with week-block bootstrap ranges, the pass-mark checks, statistical power, scores before and after the
  2025-26 change, a "true" same-as-last-time yardstick, rain residuals, CWQM's ranking skill, and per-beach checks.

Where a statement is my judgement rather than something I computed, I say so.

---

## Part 1. In plain words (for Andrew)

1. **The engineering and the honesty are better than most projects of this size.** The rule that the forecast may only
   use what was public at the time is built into the code and tested, and I found no leak. You write the test before
   the experiment, and you publish failures (the rain and spill trials). I reran everything and got the same numbers.
   That is rare and worth a lot.
2. **But on your own pass marks, Engine v1 has not passed.** Your rules (docs/EVALUATION.md, section 6) say a model
   may be shown *even privately* only if it clearly beats every simple guess. It does not. It beats "the beach's
   record over the last 2 years" by a margin that could be luck (penalty 0.528 against 0.566; the 95% range of the
   difference runs from −0.11 to +0.03). It also fails the "catch at least 10 points more unsafe days than same as last
   time" test (I measured +3 to +5 points).
3. **On the most honest measures, Engine v1 and "the beach's 2-year record" are the same forecast.** Their Brier
   scores are 0.1192 and 0.1204 (no real difference). The record is even slightly better at ranking dirty days above
   clean ones. Engine v1's lower penalty comes mostly from where the 1-in-6 line happens to fall: move the line to 1 in
   4 and the record wins.
4. **In the last 12 months, the period the live site is actually forecasting, Engine v1 does no better than "always
   safe".** From December 2025 to December 2026 (493 tests, 32 unsafe), its penalty is 0.355. "Always safe" scores
   0.325 and "same as the last test" 0.318. It warns too often (it gives an average 11% chance; 6.5% were unsafe) and
   it caught only about half the unsafe days (17 of 32).
5. **The "next three days" are really one number repeated.** On average the chance for day 3 differs from today's by
   less than 1 percentage point. The site's wording ("today and for the next three days") suggests a day-by-day
   forecast that does not exist yet.
6. **The city's results changed character in December 2025** (far fewer high counts, "<10" appearing, the highest
   counts much lower). This looks like it could be a change in the lab's method or in how the samples are taken. Until
   that is explained, scores mixing the years before and after the change cannot be trusted to describe today.
7. **"Rain does not help" and "spill reports do not help" are not proven.** The bench is too small to show it either
   way. In 3½ years the city sampled on only **2 days** after more than 30 mm of rain overnight (6 of those 8 beach
   tests were unsafe, against the model's 17%). Your conclusion should read "not shown yet", not "does not help".
8. **The comparison with Woz'olwandle (CWQM) is fair as far as it goes, but small.** On the 6 central beaches it covers
   (273 tests, 35 unsafe), CWQM ranks days no better than a coin toss, and so does the city's open/closed flag. Engine
   v1 is "no worse than CWQM". "Same as the last test" beats both. You cannot yet say "more accurate than Woz'olwandle".
9. **The public accuracy table is partly misleading.** The row "Guess: same as the last test" is not what its name
   says. In half the periods it warned on *every* day, so it shows 83% caught with 57% false alarms. A true "same as the
   last test" catches 38% with 11% false alarms.
10. **Your own rules for the site are not yet followed.** Section 6 says a beach should show the model's chance only
    where the model beats that beach's own record. It loses at 11 of the 31 beaches that had enough unsafe days to
    check (for example Battery, Dakota, Beachwood, Westbrook, Country Club), but every beach shows the model. The
    locked test has also not started: live forecasts are overwritten every run and not kept, and no version has been
    frozen and tagged.
11. **To prove a small gain, you need far more data than exists.** To show a gain as small as v1's (0.04 penalty)
    reliably, you would need about 12,000 tested beach-days. The city produces about 470 a year. Your planned first
    locked test (300 beach-days) can only detect a very large improvement. This is not a reason to give up. It means
    the next version must bring **new information with a big effect**, and be judged with sharper measures.
12. **What would really improve accuracy:** the city's sewer-overflow and pump-station records (as you already
    concluded); rain over the river catchments, not just at the beach, tested beach by beach (river-mouth and lagoon
    beaches separately); and some sampling of your own after heavy rain, when the city rarely samples.
13. **The "trial" label is right and must stay.** The safety rule (never "lower risk" straight after an unsafe test),
    the advice to stay out after heavy rain, and showing the chance itself are all good. But "Lower risk" in green
    still means about **1 in 12** of those beach-days were unsafe on the bench. Say that plainly.

**Verdict:** a well-built, honestly run *trial* whose forecast is, for now, a well-calibrated version of "how dirty
has this beach been lately". It has not shown that it is better than the beach's own record, or than CWQM. In the
current low-count period it does not beat "always safe". It is responsible to publish it as a clearly labelled trial
that shows each beach's track record. It is not yet supportable to say, in public or to funders, that it forecasts
better than existing information or than Woz'olwandle. Fix the items in Part 3 (most take days, not months) before
claiming any accuracy advantage.

---

## Part 2. Detailed findings

Severity: **critical**: changes what can honestly be claimed, or is a public-safety issue. **Major**: materially
weakens the evidence. **Minor**: worth fixing.

### A. Does the model meet the pre-registered pass marks?

**A1. Engine v1 fails pass marks 1, 2 and 5. The site is nonetheless public. (critical)**

Evidence (lead 0, 1,740 beach-days, 287 unsafe, 1 April 2023 to 17 December 2026; reproduced exactly):

| Pass mark (EVALUATION.md §6) | Result | Met? |
|---|---|---|
| 1. Lowest penalty, and the 95% range of the difference with the best yardstick wholly below 0 | v1 0.528, track record 0.566; difference −0.038 (−0.113 to +0.030) | **No** |
| 2a. Sensitivity ≥ 10 points above persistence, at persistence's specificity | At the bench yardstick's specificity (0.427): v1 85.7% vs 82.9% (+2.8). At a true binary persistence's specificity (0.891): v1 42.9% vs 38.0% (+4.9) | **No** |
| 2b. Sensitivity ≥ 30% at specificity ≥ 0.85 | v1 48.1% (track record 48.8%) | Yes |
| 3. ECE ≤ 0.05; no bin with 30 or more beach-days off by more than 10 points | ECE 0.018; the largest bin gap is about 4 points | Yes, pooled (but see C2) |
| 4. Penalty below CWQM's where CWQM runs | 0.597 vs 0.659, difference −0.062 (−0.276 to +0.130): "no worse than CWQM" | Only "no worse" |
| 5. Leads 1–3 pass marks 1 and 3 | Differences with the track record: −0.025, −0.034, −0.034, all ranges cross 0 | **No** |

The protocol says a model that fails may not be shown even privately (MVP). STANDARDS.md 1.4 says "a model that does
not beat the beach's track record by more than chance is not used". DECISIONS.md records Andrew's choice to go public
with a trial notice, which is his call. But no document records that the pass marks were **not met**. The reports and
LESSONS.md describe v1 as "a little better than the beach's track record" (L43), which overstates it.

*Fix:* add a dated entry to DECISIONS.md: "Engine v1 does not meet pass marks 1, 2a and 5; it is published as a trial
by decision of …". Either show the beach track record as the headline public number, or keep v1 and say on the site
that it is not yet shown to be better than the track record.

**A2. On proper scoring rules, v1 equals the track record. (critical for claims, major for science)**

My week-block bootstrap (1,000 rounds) of differences, v1 minus track record, at lead 0:

- Brier: −0.0013 (95% range −0.0058 to +0.0032). The Brier skill score against the track record is about 1%.
- Log loss: −0.0013 (−0.0146 to +0.0127).
- ROC AUC: v1 0.743, track record 0.749; difference −0.005 (−0.034 to +0.024).

The penalty advantage depends on the threshold:

| Warning line | 0.12 | 0.15 | 1/6 | 0.18 | 0.20 | 0.25 |
|---|---|---|---|---|---|---|
| v1 penalty | 0.584 | 0.534 | 0.528 | 0.542 | 0.537 | 0.558 |
| Track-record penalty | 0.589 | 0.561 | 0.566 | 0.549 | 0.563 | 0.550 |

v1's advantage is largest at exactly 1/6, the line that was used throughout development. In my judgement, most of
v1's apparent gain is calibration near the base rate, not better discrimination. This is expected: v1's two
strongest inputs *are* the track record (2-year and all-years logit), and the rest add little.

Also, protocol §5 requires "Brier skill against the track record". The report does not print it.

*Fix:* report Brier skill and log-loss differences with ranges as co-primary measures. Show penalty curves across
warning lines from 0.10 to 0.30.

**A3. The "Same as last time" yardstick is degenerate under the 1-in-6 line. (major)**

Persistence is turned into a chance, `after_safe`, fitted per fold. It was 0.178 in the folds from 2023 winter to
2024/25 summer. That is above the warning line of 0.1667, so the yardstick **warned on every beach-day** in those
folds (bench.py:145-183). This is why it shows 83% caught and 57% false alarms. A genuine "same as the last
test" (warn if and only if the last published result was unsafe) scores penalty 0.602, catches 38%, specificity
0.891. Pass mark 2a, which is defined against persistence's specificity, is therefore measured against a meaningless
operating point. On the site, `app.js:25` labels the degenerate yardstick "Guess: same as the last test", which
misdescribes it to the public.

*Fix:* add binary persistence as a yardstick (keep the probabilistic one for Brier), re-state pass mark 2a against it
(dated amendment), and correct the site label.

**A4. The base rate sits almost exactly on the warning line, so the penalty is near-degenerate. (major)**

The base rate is 16.5% and the warning line 16.7%. "Always safe" scores 0.825 and "always warn" 0.835. Any forecaster
that hovers around the base rate flips between these two extremes on tiny changes. This makes the penalty noisy and
very sensitive to calibration drift. miss_cost = 5 is a defensible public-health choice (my judgement), but it should
not be the only primary measure for *comparing models*.

*Fix:* keep the penalty for the decision; compare models on log loss or Brier (paired, block bootstrap) and on a
decision curve (net benefit across lines 0.1–0.3).

### B. Target and labels

**B1. Single-sample threshold at 500 /100 mL is reasonable, but the label is noisy near the threshold. (minor; judgement)**

The values are clearly Colilert/Quanti-Tray MPNs at 1:10 dilution: the top value is 24,196 = 2,419.6 × 10, and
neighbouring values such as 457, 462, 464, 487, 520 are MPN table steps × 10. The threshold sits between adjacent MPN
steps (487 and 520). The MPN's own 95% interval near 500 is wide (from published Quanti-Tray tables, roughly
±30–40%; not verified here). Many "unsafe/safe" labels near the line are coin flips, which caps the accuracy any model
can reach.

*Fix:* model the log count (censored regression, or ordinal), derive P(≥500) from it, and score both. This uses far
more of the information in each sample than the yes/no label.

**B2. Upper-limit values are stored as exact. (minor)**

"24196" appears 7 or more times a year (2023–2025), printed without ">". Only 1 city result is stored as ">"
(domain.py treats the rest as exact). This does not change the 500 label, but it feeds the "last result (log10
count)" input as an exact value and breaks STANDARDS 1.10. L20 ("10" may mean "<10") is the same issue at the low
end.

*Fix:* in the reader, treat 24196 (and 2419.6, if seen) as ">"; treat a printed "10" as "<10" where L20 applies.

**B3. Same-day merging and censoring rules are sound.** Earliest publication wins (results.py:147-169). There are 21
city E. coli conflicts, and **none crosses 500** (I checked). "<10" counts as safe. No result was left out for an
ambiguous limit. Talbot is kept out of the target.

**B4. Protocol deviations: Enterococci and Talbot are not scored separately. (minor)**

EVALUATION.md §1 says both are scored separately. `bench.targets` keeps only city E. coli. There are 1,385 city
Enterococci results. The SA 2012 coastal guideline and WHO treat Enterococci as the main marine indicator, and the
site's grade uses E. coli only.

*Fix:* score Enterococci (≥ the city's line) as a secondary target, or amend the protocol. Say on the site that the
grade is E. coli-only.

**B5. The 2025-26 regime change dominates the interpretation. (critical)**

My figures for city E. coli:

| Period | n | Median | 75th percentile | 90th percentile | "<" printed |
|---|---|---|---|---|---|
| 2023–24 | 829 | 148 | 405 | 2,481 | 11 |
| Jan–Nov 2025 | 418 | 147 | 364 | 2,603 | 0 |
| Dec 2025–Aug 2026 | 209 | 52 | 121 | 305 | 7 |
| Sep–Dec 2026 | 284 | 97 | 253 | 487 | 25 |

Unsafe share by year: 23% (2023), 20% (2024), 18% (2025), 6.7% (2026). The whole upper tail collapsed: the 90th
percentile fell by a factor of 5 to 8. In my judgement this looks more like a method, dilution or sampling change
than a cleaner sea, but only the city can say. Consequences:

- The pooled scores are dominated by the old regime (1,247 of 1,740 beach-days and 255 of 287 unsafe days are before
  December 2025).
- In the new regime (Dec 2025–Dec 2026, 493 beach-days, 32 unsafe) **v1 is worse than "always safe" on penalty**
  (0.355 vs 0.325) and worse than binary-style persistence (0.318). Its Brier is barely better than "always safe"
  (0.0636 vs 0.0649). It catches 53%, and its average chance is 11.4% against 6.5% observed.
- Training uses all results since 2009, with no weighting for recency. So the model still "believes" the old regime.

*Fix:* (1) ask the city/lab, in writing, whether the method, dilution, lab or sampling points changed in late 2025
(see Part 3). (2) Report every score for the two regimes separately. (3) Try recency weighting, or a regime
indicator, or train on the last 12–24 months only for the intercept (pre-declare the choice). (4) Until then, say on
the site that the city's results changed in late 2025 and the forecast may over-warn.

### C. No-peeking (leakage) and lead time

**C1. I found no leakage of future lab results. (strength)**

- `Knowledge.known` uses `public_by < issue` (bench.py:105-109, a strict "<").
- Training rows need `public_by < fold.start` (model.py:183).
- Standardisation is fitted on training rows only (model.py:186-188).
- The track record and the coast rate are computed through the same door.
- Persistence is fitted on pairs that were both public before the fold (bench.py:149).
- The floor uses only the last *published* result.
- There are tests for "published on the issue day is not used" (test_evaluation.py:132) and "future rain changes
  nothing" (test_weather.py:43).

`public_by` is the earliest *provable* publication date (the capture date or the upload folder date). That errs on
the late side, which is conservative.

**C2. Pooled calibration hides drift over time. (major)**

Mean chance against the observed rate, by half-year: 2023 winter 19.5% vs 25.0%; 2024 winter 18.7% vs 23.7%; 2024/25
summer 22.5% vs 17.5%; 2025/26 summer 16.1% vs 9.6%; **2026 winter 11.2% vs 3.6%**; 2026/27 summer 8.6% vs 10.8%.
The pooled ECE of 0.018 passes because errors in opposite directions cancel.

*Fix:* add an ECE (or a mean-calibration difference) per half-year, and a pass rule on the *most recent* 12 months.

**C3. The bench's information lag may not match live operation. (minor to major)**

The median gap from sampling to `public_by` was 7–8 days in 2023–2024 and 3 days in 2026. For archive-derived years,
this reflects how often the page was captured, not necessarily when the city published. The live collector captures
twice a day, so it has fresher results than the bench assumed for 2023–2025. That helps persistence-type information
live, so the bench may *under*-state persistence and v1 alike. It is not a leak, but the bench is not exactly the live
system.

*Fix:* report scores stratified by the age of the last known result. The locked prospective test (D3) removes the
issue.

**C4. Lead time: the bench and the live forecast differ by about a day. (minor)**

Live, `issue = today + 1` (forecast.py:132): results published *today* count, so the "lead 0" forecast made at 18:55
uses more than the bench's lead 0 allows. This is conservative for the bench, but it should be documented. Also, the
06:55 run is the one that matters for swimmers. The 18:55 and 00:05 runs re-issue "today", which is mostly past.

**C5. Selection bias: what is scored is not what is forecast. (major; judgement)**

The model is trained and scored only on days the city chose to sample. On average 6 beaches are sampled per round.
There are 238 distinct sampling dates in the development period. Removing follow-up samples within 4 days shrinks
v1's edge to −0.025. The site, however, forecasts *every* day, including storm days when the city rarely samples.
Only 2 sampling dates in 3½ years followed more than 30 mm of rain in 24 hours. The bench therefore says almost
nothing about the days that matter most.

*Fix:* state this limitation on the site. Plan the foundation's own targeted post-rain sampling (DECISIONS.md already
foresees own sampling).

### D. Validation design

**D1. Walk-forward by half-year, with week-block bootstrap, is a good design. (strength, with caveats)**

It follows NowCast/Virtual Beach practice better than most. Caveats:

- There are 94 week blocks. Weeks are not independent across a wet season, so ranges are probably somewhat too narrow
  (judgement). A month-block sensitivity check would help.
- The half-year folds mix seasons and regimes (B5).

**D2. Garden of forking paths. (major)**

On the same development data, I count at least about 20 model variants tried:

- v1 itself after reshaping: the last-three-results variant and dropped-input variants (L43), at least 2;
- the safety floor, adopted *after* it was seen to lower the penalty (L45);
- v2 and 4 rain variants, plus 2 or more hindsight upper bounds (L46);
- 9 spill-report variants (L47).

Hyperparameters (RIDGE = 1, PRETEND = 4, the 730- and 90-day windows, training from 2009) were set with this data
visible, and the prototype had already seen 2024–2026. Against ~20 tries, the best variant beating the reference by
0.007 (spill, 0.521 vs 0.528) is exactly what chance produces. The authors correctly say so for that variant.

The same logic applies to v1 itself: its −0.038 against the track record is the survivor of several tries. This is
allowed by the protocol (development data may be used to tune). It is the reason the locked prospective test matters.

**D3. The locked prospective test has not started, and as specified it cannot. (critical)**

- No git tag or freeze entry exists (`git tag` is empty; no freeze is recorded in DECISIONS.md).
- `swimrisk forecast` overwrites `/srv/swimrisk/www/data/forecast.json` on every run (swimrisk-forecast.service),
  and nothing archives it, against STANDARDS 1.7 and EVALUATION §3/§7.
- The model retrains on every run (forecast.py:138). That is fine if the *procedure* is what is frozen, but the
  protocol must say so.
- The forecast service also reruns `evaluate run` with `--until` defaulting to today. So the public accuracy figures
  silently mix post-freeze samples into the "development" score.

*Fix:* (1) Freeze v1 now: tag it and record the tag in DECISIONS.md. (2) Archive every issued forecast with a hash,
the model version and the input snapshot (append-only, pushed with the raw data). (3) Make the public accuracy
figure a *development* score with a fixed end date. Report the prospective score separately from the freeze date.

**D4. Statistical power is far too low for the protocol's ambitions. (critical for planning)**

From the bootstrap, the standard error of the penalty difference (v1 minus track record) is 0.036 at 1,740
beach-days. For 80% power at two-sided α = 0.05:

| True penalty gain | Beach-days needed (approx.) | Years of city data at ~470 a year |
|---|---|---|
| 0.10 | 1,700 | ~3.7 |
| 0.05 | 7,000 | ~15 |
| 0.038 (v1's apparent gain) | 12,000 | ~25 |

At the first locked report (300 beach-days), the SE is about 0.086. Only a gain of about 0.24 (about 45% of the
track record's penalty) would pass pass mark 1. That is not necessarily wrong, because only large gains are worth a
public claim. But it means:

- the protocol should say what the locked test *can* conclude;
- the analysis should move to more powerful paired measures. With the Brier difference (SE about 0.0023), a 10%
  Brier skill gain over the track record needs roughly 500 beach-days, and a 5% gain roughly 2,000 (approximate, from
  my bootstrap);
- the CWQM comparison (273 beach-days, 35 unsafe) can only ever say "no worse" unless the gap is huge.

### E. The model

**E1. A ridge logistic on lab-history features is a sensible, honest baseline. (strength)**

It is small, transparent, calibrated, and pure Python that can be checked by hand. For one pooled coast-wide model
with about 2,000 training rows, this is the right level of complexity.

**E2. Its information content is essentially the track record. (major)**

Lead 0 and lead 3 differ by 0.008 in average chance, and only 2.8% of beach-days cross the warning line between
them. The "days since last result" and season inputs do little. As the documents say (L43), only new information can
help.

**E3. The rain trial was fair in procedure but under-powered and mis-specified for the question. The conclusion is
premature. (major)**

- **Exposure measured with large error.** Rain is model precipitation at the beach's 0.1° cell, from Open-Meteo
  forecast runs stitched together (weather.py). Convective summer rain on the KZN coast varies over a few km. River
  and lagoon beaches respond to catchment rain upstream, not beach-cell rain. Measurement error biases the effect
  towards zero (judgement).
- **Training/scoring mismatch.** Years before 2022 are trained on ERA5 rain, a different product with different
  drizzle and peak statistics, and scored on forecast-record rain. The "2022+ only" variant partly addresses this.
- **Pooled, linear, no interactions.** One log1p slope for 44 beaches, with no interaction with beach type
  (river mouth, lagoon, estuary open or closed, stormwater outfall). In practice (Virtual Beach, NowCast), rain
  effects are beach-specific and thresholded.
- **Leads 1–3 use no rain forecast at all** (model_v2.py:7-8). The v2 trial says nothing about forecast rain.
- **Too few rainy sampling days.** My check of v1's residuals by rain in the 24 hours before 06:00 (forecast-record):

  | Rain, 24 h | Beach-days | Observed unsafe | v1 mean chance |
  |---|---|---|---|
  | 0–0.5 mm | 1,144 | 16.0% | 17.2% |
  | 0.5–5 mm | 415 | 12.8% | 16.8% |
  | 5–15 mm | 144 | **27.8%** | 15.8% |
  | 15–30 mm | 29 | 17.2% | 22.4% |
  | > 30 mm | 8 | **75%** | 17.2% |

  v1 does **not** "already carry" the rain signal (contrary to L46). Its chance hardly moves with rain. But the
  evidence is thin. Clustered by sampling date, the 5–15 mm bin is 31 dates with a mean residual of +0.064 (SE 0.056).
  The >30 mm bin is just 2 dates. A penalty-based bench cannot detect such an effect.

*Fix:* rephrase L46 as "not detectable on this bench". Re-test with catchment-area rain (or SAWS/radar if
obtainable), beach-type interactions, and a pre-declared heavy-rain rule. Evaluate on paired log loss and on the
rain-day subset. Above all, get more post-rain samples (own sampling).

**E4. The spill-report trial was reasonably fair; the conclusion is justified for this kind of feature. (minor)**

The authors avoided closure reports (L35, good) and dated reports by publication. They tested area-relative
anomalies and reported Brier alongside penalty. Brier was worse in all 9 variants, which is a consistent signal of
no added value. Remaining caveats: spill reports are published with delay and without start times; the effect is
mostly between areas, so the beach record absorbs it; and a within-beach test (matched case-crossover: the same
beach with and without a recent report) would be the more direct check. "The model needs the city's own overflow
logs" is plausible, but it is a hypothesis.

**E5. The safety floor is a sound precautionary rule, but not evidence of skill. (minor)**

It lifted 30 beach-days, 8 of them unsafe (27%). It was adopted after being seen on the bench, so its benefit
(0.539 → 0.528) is in-sample. Keep it as a stated policy rule, not as a model improvement.

**E6. Missing or mis-specified inputs worth testing. (judgement, ranked by expected value)**

1. Sewer overflow and pump-station failure logs, by catchment, with start and end times.
2. Catchment rain (24–72 h) and river flow for river-mouth beaches, with an interaction for estuary mouth state
   (open or closed).
3. A recency-weighted intercept for the regime (B5).
4. Day-of-week and round effects: which beaches are sampled together, and the sampling crew or lab batch.
5. Waves and onshore wind for the beaches near outfalls (the Central and Southern works outfalls).
6. UV and sunshine (die-off).

### F. Comparison with CWQM

**F1. The replay is done carefully and is kind to CWQM, but it covers too little to rank systems. (major)**

The replay feeds CWQM forecast-record weather (Open-Meteo "historical forecast") for 60 days, and lab results with a
fixed 7-day lag (legacy/sts/replay_cwqm.py). Points to note:

- It replays the *model*, not the Woz'olwandle outputs actually published.
- Its estimate is reduced to a yes/no at 500.
- With the continuous estimate, CWQM's ROC AUC on the 273 beach-days is **0.49**: no ranking skill for single
  samples at 500.
- Engine v1 is 0.60 and true persistence-type information 0.72 on the same days.

What can honestly be said: "On 273 past city tests at the 6 central beaches, a replay of CWQM's published model
caught 1 of 35 unsafe results. Our forecast is no worse; neither beats simply repeating the last test there." Not:
"more accurate than Woz'olwandle". CWQM may be designed for a different purpose (spatial plume risk after rain), so
frame it as "for predicting the city's single-sample result".

### G. Public communication

**G1. Framing is mostly honest; key omissions. (critical, because the public may be falsely reassured)**

Good:

- the trial notice;
- "not official advice";
- deferring to lifeguards and the city;
- "if the water looks or smells dirty, stay out";
- heavy-rain advice;
- showing the chance as "about 1 in N";
- the floor rule, stated plainly;
- "a water-quality specialist has not yet reviewed it";
- the full score table one click away.

Problems:

- The headline "warned about 7 in 10 unsafe days … false alarm on about 1 in 3 safe days" is true for the pooled
  development period. But it omits the essential context: (a) the beach's own record does about as well; (b) in the
  past 12 months the forecast caught about 5 in 10 and did not beat "always safe".
- "The chance of dirty sea water … today and for the next three days" implies day-specific forecasting that the model
  does not have (E2).
- "Lower risk" in green: on the bench, about 8% (89 of 1,068) of "lower risk" beach-days were unsafe, about 1 in 12.
  The colour may be read as "safe".
- The "same as the last test" label (A3).
- "Only a version that scores better replaces it": true in practice, but v1 itself did not pass the bar it describes.

*Fix (suggested wording, plain):* "On past tests, this forecast was about as good as looking at each beach's record
over the last two years. It has not yet been shown to be better. Since late 2025 the city's results have changed and
the forecast may warn too often." Show the beach's record ("unsafe in 3 of its last 20 tests") beside the chance.
Use neutral or amber colouring for "lower risk" rather than green (judgement). Drop or merge the day-2/3 tabs until a
version actually varies by day.

**G2. False reassurance against false alarms. (judgement)**

The bigger harm risk is false reassurance after heavy rain and spills, which the model cannot see and the bench
cannot test (C5, E3). The current text partly handles this. An automatic rule would be better: for example, force at
least "Caution" at river-mouth and lagoon beaches for 48 hours after more than 20 mm of rain at the catchment. Present
it as a precaution, not a scored forecast, as STANDARDS 5.5 already allows for spill notices.

---

## Part 3. Prioritised actions

**Within 2 weeks (cheap; mostly honesty and protocol hygiene)**

1. **Freeze and archive.** Tag Engine v1 and record the tag in DECISIONS.md. Archive every issued forecast
   (append-only, with version, input hash and time) and push it with the raw data. Without this there is no locked
   test (D3).
2. **Record the pass-mark status.** Add a dated DECISIONS.md entry that v1 fails pass marks 1, 2a and 5 and is public
   as a trial by Andrew's decision (A1).
3. **Correct public text.** Add "about as good as the beach's own record; not yet shown better". Fix the
   persistence label. Mention the late-2025 change and the "1 in 12" for lower risk. Soften "next three days" (G1).
4. **Implement the per-beach rule of §6.** At the 11 beaches where v1 loses to the track record, show the track
   record and "not enough evidence for a daily forecast yet".
5. **Write to the city about the late-2025 change.** Ask, in writing, for the lab's method, dilution, accreditation
   and sampling-point changes since 2024 (B5). This is a factual question, not a PAIA request.

**Within 1 month (protocol version 1.2, dated, before any new model is scored)**

6. **Add binary persistence** as a yardstick and re-state pass mark 2a against it (A3).
7. **Make proper scores co-primary.** Compare models on paired log-loss and Brier differences with ranges, plus a
   decision curve over warning lines 0.10–0.30. Keep the penalty for the operating decision (A2, A4).
8. **Report by regime.** Show every score for before and after December 2025, and a per-half-year calibration check.
   Add a pass rule on the most recent 12 months (B5, C2).
9. **State power.** Say what the 300-beach-day locked test can and cannot detect (D4).
10. **Add the missing scores.** Score Enterococci; print Brier skill against the track record; fix the 24196
    censoring (B2, B4).

**Within 1–3 months (real accuracy gains)**

11. **Regime-aware training.** Use recency weighting or a recent-window intercept, chosen and declared before
    scoring (B5).
12. **Rain, done properly.** Use catchment rain for river-mouth and lagoon beaches, beach-type interactions, and
    forecast rain for leads 1–3 from archived forecast runs. Test on the rain-day subset with paired log loss.
    Treat L46 as open (E3).
13. **Model the count.** Use a censored or log-count regression rather than the yes/no label, to use all the
    information in each sample (B1).
14. **Own targeted sampling.** Sample at a few river-mouth beaches after heavy rain, even 20–40 samples a season.
    This adds the most information per rand where the bench is blind (C5).
15. **City overflow and pump-station logs** (PAIA, as planned). Design the test now (pre-registered features and
    analysis) so the data can be judged as soon as it arrives (E4).

**What a specialist reviewer would insist on before the "trial" label comes off (judgement)**

- A frozen version with at least one full summer and one full winter of archived prospective forecasts (not
  replays). On paired proper scores, it must beat the beach track record with a range that excludes zero, and pass
  calibration in the *current* regime.
- A written explanation from the city of the late-2025 change, or a demonstration that the model is robust to it.
- Explicit handling of heavy-rain and spill days (a precautionary rule), with the limitation stated.
- Enterococci considered, consistent with the SA 2012 guideline.
- Public text that claims no more than the locked score shows. Any CWQM comparison limited to "predicting the city's
  single-sample result".
- An external person independently reproducing the locked score from the archived forecasts and raw data. The
  project's reproducibility makes this easy, which is to its great credit.
