# Test bench: the engine against the simple guesses and CWQM

Made 2026-12-18 by `swimrisk evaluate run` under evaluation protocol version 1.1 (docs/EVALUATION.md). Do not edit by hand.

## In plain words

The engine and each simple guess forecast every past city E. coli sample, using only what was public before the forecast day. The engine must beat the simple guesses and CWQM. Lower penalty is better. A miss counts 5 times as much as a false alarm; a warning is raised at a chance of 17% or more.

## What was scored

- Unsafe: one city E. coli result of 500 or more per 100 mL.
- Development periods (walk-forward, each scored by guesses fitted only on earlier data): 2023 winter, 2023/24 summer, 2024 winter, 2024/25 summer, 2025 winter, 2025/26 summer, 2026 winter, 2026/27 summer (2023-04-01 to 2026-12-17).
- Beach-days scored: 1740, of which unsafe: 287.
- Left out (limit cannot tell): 0.
- CWQM: replayed on a copy for past sampling dates; it covers 273 of these beach-days (6 central beaches, same day only). It is compared with everything else on exactly those beach-days in its own section.
- Hindsight inputs: none. Every forecast here uses only published lab results and statuses; Engine v2 also uses the rain recorded before 06:00 on the issue day (forecast-time weather record). Its training on years before 2022 uses reanalysis rain, which section 2 allows for training only.
- The city open/closed status is scored only on beach-days where a status had already been published, so its penalty is on fewer beach-days and has no range.

## Against CWQM (Woz'olwandle), where it runs (lead 0)

| Forecaster | Beach-days | Unsafe | Penalty (95% range) | Missed | False alarms | Caught | Specificity | Brier | ROC AUC | PR AUC | Calibration error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Engine v1 | 273 | 35 | 0.597 (0.326 to 0.946) | 20 | 63 | 43% | 74% | 0.114 | 0.602 | 0.165 | 0.046 |
| Always safe | 273 | 35 | 0.641 (0.311 to 1.049) | 35 | 0 | 0% | 100% | 0.128 | 0.500 | 0.128 | 0.128 |
| Same as last time | 273 | 35 | 0.480 (0.333 to 0.644) | 4 | 111 | 89% | 53% | 0.109 | 0.724 | 0.294 | 0.095 |
| Beach track record | 273 | 35 | 0.538 (0.380 to 0.726) | 11 | 92 | 69% | 61% | 0.111 | 0.689 | 0.226 | 0.064 |
| City open/closed status | 268 | 35 | 0.668 (subset) | 34 | 9 | 3% | 96% | 0.160 | 0.495 | 0.130 | 0.153 |
| CWQM (Woz'olwandle) | 273 | 35 | 0.659 (0.331 to 1.060) | 34 | 10 | 3% | 96% | 0.161 | 0.493 | 0.127 | 0.147 |
| Engine v2 | 273 | 35 | 0.626 (0.369 to 0.955) | 19 | 76 | 46% | 68% | 0.117 | 0.593 | 0.173 | 0.062 |

Differences in penalty with the best simple guess (CWQM (Woz'olwandle)), 95% ranges from resampled weeks:

- Engine v1: -0.062 (-0.276 to +0.130)
- Always safe: -0.018 (-0.056 to +0.025)
- Same as last time: -0.179 (-0.603 to +0.167)
- Beach track record: -0.121 (-0.388 to +0.115)
- Engine v2: -0.033 (-0.249 to +0.156)

## Lead 0 (today)

| Forecaster | Beach-days | Unsafe | Penalty (95% range) | Missed | False alarms | Caught | Specificity | Brier | ROC AUC | PR AUC | Calibration error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Engine v1 | 1740 | 287 | 0.528 (0.445 to 0.622) | 89 | 474 | 69% | 67% | 0.119 | 0.743 | 0.409 | 0.018 |
| Always safe | 1740 | 287 | 0.825 (0.671 to 1.000) | 287 | 0 | 0% | 100% | 0.165 | 0.500 | 0.165 | 0.165 |
| Same as last time | 1740 | 287 | 0.620 (0.536 to 0.703) | 49 | 833 | 83% | 43% | 0.128 | 0.693 | 0.306 | 0.044 |
| Beach track record | 1740 | 287 | 0.566 (0.485 to 0.656) | 68 | 645 | 76% | 56% | 0.120 | 0.749 | 0.412 | 0.043 |
| City open/closed status | 1286 | 179 | 0.587 (subset) | 129 | 110 | 28% | 90% | 0.186 | 0.590 | 0.188 | 0.172 |
| Engine v2 | 1740 | 287 | 0.536 (0.448 to 0.630) | 92 | 473 | 68% | 67% | 0.122 | 0.733 | 0.395 | 0.021 |

Differences in penalty with the best simple guess (Beach track record), 95% ranges from resampled weeks:

- Engine v1: -0.038 (-0.113 to +0.030)
- Always safe: +0.259 (+0.149 to +0.387)
- Same as last time: +0.053 (-0.043 to +0.146)
- Engine v2: -0.030 (-0.099 to +0.045)

## Lead 1 (1 day ahead)

| Forecaster | Beach-days | Unsafe | Penalty (95% range) | Missed | False alarms | Caught | Specificity | Brier | ROC AUC | PR AUC | Calibration error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Engine v1 | 1740 | 287 | 0.543 (0.459 to 0.637) | 96 | 465 | 67% | 68% | 0.119 | 0.743 | 0.408 | 0.020 |
| Always safe | 1740 | 287 | 0.825 (0.671 to 1.000) | 287 | 0 | 0% | 100% | 0.165 | 0.500 | 0.165 | 0.165 |
| Same as last time | 1740 | 287 | 0.620 (0.536 to 0.703) | 49 | 833 | 83% | 43% | 0.128 | 0.694 | 0.317 | 0.046 |
| Beach track record | 1740 | 287 | 0.568 (0.487 to 0.657) | 69 | 644 | 76% | 56% | 0.121 | 0.747 | 0.410 | 0.044 |
| City open/closed status | 1286 | 179 | 0.588 (subset) | 129 | 111 | 28% | 90% | 0.187 | 0.590 | 0.187 | 0.174 |
| Engine v2 | 1740 | 287 | 0.559 (0.474 to 0.653) | 99 | 478 | 66% | 67% | 0.120 | 0.733 | 0.407 | 0.029 |

Differences in penalty with the best simple guess (Beach track record), 95% ranges from resampled weeks:

- Engine v1: -0.025 (-0.102 to +0.045)
- Always safe: +0.256 (+0.147 to +0.383)
- Same as last time: +0.051 (-0.044 to +0.143)
- Engine v2: -0.009 (-0.068 to +0.051)

## Lead 2 (2 days ahead)

| Forecaster | Beach-days | Unsafe | Penalty (95% range) | Missed | False alarms | Caught | Specificity | Brier | ROC AUC | PR AUC | Calibration error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Engine v1 | 1740 | 287 | 0.533 (0.454 to 0.625) | 89 | 482 | 69% | 67% | 0.119 | 0.743 | 0.407 | 0.019 |
| Always safe | 1740 | 287 | 0.825 (0.671 to 1.000) | 287 | 0 | 0% | 100% | 0.165 | 0.500 | 0.165 | 0.165 |
| Same as last time | 1740 | 287 | 0.620 (0.537 to 0.703) | 49 | 833 | 83% | 43% | 0.128 | 0.694 | 0.316 | 0.046 |
| Beach track record | 1740 | 287 | 0.567 (0.486 to 0.657) | 69 | 642 | 76% | 56% | 0.121 | 0.747 | 0.410 | 0.043 |
| City open/closed status | 1286 | 179 | 0.592 (subset) | 130 | 111 | 27% | 90% | 0.187 | 0.587 | 0.185 | 0.173 |
| Engine v2 | 1740 | 287 | 0.556 (0.468 to 0.656) | 100 | 467 | 65% | 68% | 0.123 | 0.719 | 0.390 | 0.031 |

Differences in penalty with the best simple guess (Beach track record), 95% ranges from resampled weeks:

- Engine v1: -0.034 (-0.109 to +0.035)
- Always safe: +0.257 (+0.148 to +0.384)
- Same as last time: +0.052 (-0.043 to +0.144)
- Engine v2: -0.011 (-0.075 to +0.058)

## Lead 3 (3 days ahead)

| Forecaster | Beach-days | Unsafe | Penalty (95% range) | Missed | False alarms | Caught | Specificity | Brier | ROC AUC | PR AUC | Calibration error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Engine v1 | 1740 | 287 | 0.536 (0.459 to 0.628) | 90 | 483 | 69% | 67% | 0.119 | 0.744 | 0.409 | 0.018 |
| Always safe | 1740 | 287 | 0.825 (0.671 to 1.000) | 287 | 0 | 0% | 100% | 0.165 | 0.500 | 0.165 | 0.165 |
| Same as last time | 1740 | 287 | 0.619 (0.536 to 0.702) | 49 | 832 | 83% | 43% | 0.129 | 0.689 | 0.301 | 0.046 |
| Beach track record | 1740 | 287 | 0.571 (0.490 to 0.661) | 70 | 643 | 76% | 56% | 0.121 | 0.746 | 0.410 | 0.043 |
| City open/closed status | 1286 | 179 | 0.593 (subset) | 130 | 112 | 27% | 90% | 0.188 | 0.586 | 0.184 | 0.176 |
| Engine v2 | 1740 | 287 | 0.563 (0.477 to 0.660) | 105 | 455 | 63% | 69% | 0.120 | 0.716 | 0.411 | 0.035 |

Differences in penalty with the best simple guess (Beach track record), 95% ranges from resampled weeks:

- Engine v1: -0.034 (-0.107 to +0.029)
- Always safe: +0.254 (+0.144 to +0.380)
- Same as last time: +0.048 (-0.048 to +0.140)
- Engine v2: -0.007 (-0.067 to +0.056)

## Sampling-bias check (lead 0)

The same scores, leaving out 78 beach-days sampled within 4 days after another sample at the same beach (possible follow-up samples after a bad result).

| Forecaster | Beach-days | Unsafe | Penalty (95% range) | Missed | False alarms | Caught | Specificity | Brier | ROC AUC | PR AUC | Calibration error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Engine v1 | 1662 | 268 | 0.535 (0.444 to 0.633) | 87 | 455 | 68% | 67% | 0.118 | 0.739 | 0.401 | 0.021 |
| Always safe | 1662 | 268 | 0.806 (0.658 to 0.971) | 268 | 0 | 0% | 100% | 0.161 | 0.500 | 0.161 | 0.161 |
| Same as last time | 1662 | 268 | 0.618 (0.531 to 0.702) | 49 | 782 | 82% | 44% | 0.127 | 0.689 | 0.288 | 0.052 |
| Beach track record | 1662 | 268 | 0.560 (0.480 to 0.651) | 64 | 611 | 76% | 56% | 0.119 | 0.747 | 0.403 | 0.046 |
| City open/closed status | 1218 | 166 | 0.573 (subset) | 119 | 103 | 28% | 90% | 0.182 | 0.593 | 0.186 | 0.172 |
| Engine v2 | 1662 | 268 | 0.532 (0.440 to 0.630) | 86 | 455 | 68% | 67% | 0.120 | 0.730 | 0.392 | 0.029 |

Differences in penalty with the best simple guess (Beach track record), 95% ranges from resampled weeks:

- Engine v1: -0.025 (-0.087 to +0.041)
- Always safe: +0.246 (+0.136 to +0.363)
- Same as last time: +0.058 (-0.032 to +0.146)
- Engine v2: -0.028 (-0.095 to +0.047)

## Per beach (lead 0)

| Beach | Beach-days | Unsafe | Engine v1 | Same as last time | Beach track record | Always safe |
|---|---|---|---|---|---|---|
| Addington | 52 | 0 | 0.02 | 0.52 | 0.04 | 0.00 |
| Amanzimtoti Main | 56 | 4 | 0.16 | 0.48 | 0.57 | 0.36 |
| Amanzimtoti Pipeline | 56 | 4 | 0.30 | 0.48 | 0.57 | 0.36 |
| Ansteys | 57 | 25 | 0.53 | 0.56 | 0.56 | 2.19 |
| Ansteys (Right side of pools) | 21 | 0 | 0.19 | 0.62 | 0.19 | 0.00 |
| Battery | 65 | 15 | 1.00 | 0.58 | 0.71 | 1.15 |
| Bay Of Plenty | 53 | 4 | 0.45 | 0.58 | 0.42 | 0.38 |
| Beachwood | 21 | 11 | 0.67 | 0.57 | 0.43 | 2.62 |
| Blue Lagoon - Umgeni | 21 | 5 | 0.67 | 0.76 | 0.95 | 1.19 |
| Brighton | 56 | 5 | 0.43 | 0.45 | 0.54 | 0.45 |
| Casuerina(Tongaat) | 21 | 1 | 0.38 | 0.90 | 0.29 | 0.24 |
| Country Club | 66 | 14 | 0.79 | 0.52 | 0.74 | 1.06 |
| Dakota (Umbogintwini) | 21 | 6 | 1.29 | 1.29 | 0.90 | 1.43 |
| Doonside | 26 | 3 | 0.54 | 0.58 | 0.92 | 0.58 |
| Dunes - Suncoast | 21 | 2 | 0.76 | 0.52 | 0.52 | 0.48 |
| Garvies | 21 | 3 | 0.67 | 0.76 | 1.00 | 0.71 |
| Glenashley | 21 | 10 | 0.71 | 0.86 | 0.76 | 2.38 |
| Isipingo | 21 | 8 | 0.57 | 0.57 | 0.62 | 1.90 |
| Karridene | 22 | 2 | 0.41 | 0.50 | 0.50 | 0.45 |
| La Mercy | 21 | 2 | 0.71 | 0.90 | 0.76 | 0.48 |
| Laguna | 53 | 12 | 1.09 | 0.77 | 1.09 | 1.13 |
| North | 66 | 7 | 0.68 | 0.62 | 0.61 | 0.53 |
| Point | 49 | 4 | 0.45 | 0.53 | 0.55 | 0.41 |
| Reunion | 58 | 37 | 0.36 | 0.71 | 0.36 | 3.19 |
| South | 66 | 3 | 0.21 | 0.56 | 0.36 | 0.23 |
| Thekwini | 53 | 9 | 0.83 | 0.66 | 1.17 | 0.85 |
| Treasure | 21 | 4 | 0.57 | 0.48 | 0.43 | 0.95 |
| UShaka | 64 | 3 | 0.28 | 0.56 | 0.27 | 0.23 |
| Umdloti Main | 54 | 2 | 0.22 | 0.59 | 0.20 | 0.19 |
| Umdloti South | 21 | 1 | 0.33 | 0.90 | 0.29 | 0.24 |
| Umdloti Tidal Area | 21 | 1 | 0.33 | 0.90 | 0.29 | 0.24 |
| Umgababa | 55 | 1 | 0.15 | 0.53 | 0.20 | 0.09 |
| Umhlanga Rocks Bronze | 54 | 7 | 0.85 | 0.63 | 0.80 | 0.65 |
| Umhlanga Rocks Grannys Pool | 21 | 3 | 0.86 | 0.86 | 1.29 | 0.71 |
| Umhlanga Rocks Lighthouse | 22 | 3 | 0.77 | 0.86 | 0.73 | 0.68 |
| Umhlanga Rocks Main | 54 | 5 | 0.57 | 0.54 | 0.57 | 0.46 |
| Umkomaas | 21 | 1 | 0.43 | 0.90 | 0.38 | 0.24 |
| Umlaas | 21 | 18 | 0.14 | 0.33 | 0.14 | 4.29 |
| Vetches | 21 | 1 | 0.57 | 0.57 | 0.33 | 0.24 |
| Virginia | 21 | 13 | 0.38 | 0.76 | 0.62 | 3.10 |
| Warner | 37 | 8 | 0.78 | 0.78 | 0.86 | 1.08 |
| Wedge | 53 | 0 | 0.02 | 0.53 | 0.04 | 0.00 |
| Westbrook | 58 | 11 | 0.88 | 0.60 | 0.78 | 0.95 |
| Winklespruit Beach | 57 | 9 | 0.74 | 0.63 | 0.89 | 0.79 |

## Reliability (lead 0): is the chance honest?

**Engine v1**

| Beach-days | Average chance given | Share unsafe |
|---|---|---|
| 174 | 3% | 2% |
| 174 | 6% | 9% |
| 174 | 8% | 7% |
| 174 | 10% | 6% |
| 174 | 13% | 12% |
| 174 | 15% | 13% |
| 174 | 17% | 17% |
| 174 | 21% | 21% |
| 174 | 29% | 26% |
| 174 | 50% | 52% |

**Same as last time**

| Beach-days | Average chance given | Share unsafe |
|---|---|---|
| 174 | 14% | 10% |
| 174 | 15% | 3% |
| 174 | 16% | 7% |
| 174 | 17% | 13% |
| 174 | 18% | 16% |
| 174 | 18% | 11% |
| 174 | 18% | 17% |
| 174 | 18% | 20% |
| 174 | 30% | 27% |
| 174 | 43% | 41% |

**Beach track record**

| Beach-days | Average chance given | Share unsafe |
|---|---|---|
| 174 | 2% | 2% |
| 174 | 6% | 6% |
| 174 | 9% | 5% |
| 174 | 12% | 8% |
| 174 | 15% | 16% |
| 174 | 18% | 17% |
| 174 | 22% | 16% |
| 174 | 27% | 16% |
| 174 | 36% | 26% |
| 174 | 58% | 53% |

## Per period (lead 0, penalty)

| Period | Beach-days | Unsafe | Engine v1 | Always safe | Same as last time | Beach track record | City open/closed status | Engine v2 |
|---|---|---|---|---|---|---|---|---|
| 2023 winter | 204 | 51 | 0.63 | 1.25 | 0.75 | 0.93 | 0.62 | 0.75 |
| 2023/24 summer | 180 | 37 | 0.79 | 1.03 | 0.79 | 0.78 | 0.95 | 0.82 |
| 2024 winter | 278 | 66 | 0.65 | 1.19 | 0.76 | 0.61 | 0.86 | 0.62 |
| 2024/25 summer | 332 | 58 | 0.51 | 0.87 | 0.83 | 0.56 | 0.73 | 0.51 |
| 2025 winter | 116 | 22 | 0.45 | 0.95 | 0.67 | 0.30 | 0.70 | 0.46 |
| 2025/26 summer | 249 | 24 | 0.47 | 0.48 | 0.33 | 0.54 | 0.19 | 0.42 |
| 2026 winter | 169 | 6 | 0.20 | 0.18 | 0.18 | 0.27 | 0.13 | 0.22 |
| 2026/27 summer | 212 | 23 | 0.44 | 0.54 | 0.50 | 0.39 | 0.51 | 0.47 |
