"""Write the evaluation report (docs/EVALUATION.md, section 7) as Markdown."""

from __future__ import annotations

import datetime as dt
from collections import Counter
from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict

from swimrisk.evaluation import measures
from swimrisk.evaluation.bench import BeachDay, Fold, Forecast
from swimrisk.evaluation.measures import Scores

PROTOCOL = "1.1"


class Setup(BaseModel):
    """The fixed choices a report is made with (config/settings.toml)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    warn_at: float
    miss_cost: float
    threshold: int
    rounds: int
    seed: int
    leads: tuple[int, ...]
    beach_names: dict[str, str]
    today: dt.date


_BEST_CANDIDATES = ("Same as last time", "Beach track record")
_PER_BEACH = ("Engine v1", "Same as last time", "Beach track record", "Always safe")
CWQM = "CWQM (Woz'olwandle)"


def _pct(x: float | None) -> str:
    return "-" if x is None else f"{x:.0%}"


def _num(x: float | None, digits: int = 3) -> str:
    return "-" if x is None else f"{x:.{digits}f}"


def _week(day: dt.date) -> tuple[int, int]:
    year, week, _ = day.isocalendar()
    return year, week


def _rows(forecasts: Sequence[Forecast], lead: int, keep: set[tuple[str, dt.date]] | None) -> dict[str, list[Forecast]]:
    out: dict[str, list[Forecast]] = {}
    for f in forecasts:
        if f.lead == lead and (keep is None or (f.beach_id, f.day) in keep):
            out.setdefault(f.forecaster, []).append(f)
    return out


def _table(
    per: dict[str, list[Forecast]],
    warn_at: float,
    miss_cost: float,
    rounds: int,
    seed: int,
    against: str | None = None,
) -> tuple[list[str], dict[str, Scores]]:
    """The scores table, with 95% ranges for the penalty and for each difference with the best simple guess."""
    scores = {
        name: measures.score([f.chance for f in rows], [f.unsafe for f in rows], warn_at, miss_cost)
        for name, rows in per.items()
    }
    # Ranges: resample whole weeks of the beach-days every full-coverage forecaster scored.
    full = [name for name, rows in per.items() if len(rows) == max(len(r) for r in per.values())]
    base = per[full[0]]
    index = {(f.beach_id, f.day): i for i, f in enumerate(base)}
    chances = {name: [0.0] * len(base) for name in full}
    for name in full:
        for f in per[name]:
            chances[name][index[f.beach_id, f.day]] = f.chance
    outcome = [f.unsafe for f in base]
    best = against or min((n for n in _BEST_CANDIDATES if n in full), key=lambda n: scores[n].penalty, default=None)

    def stat(rows: list[int]) -> dict[str, float]:
        y = [outcome[i] for i in rows]
        values = {name: measures.penalty([chances[name][i] for i in rows], y, warn_at, miss_cost) for name in full}
        if best is not None:
            values |= {f"{name} - best": values[name] - values[best] for name in full if name != best}
        return values

    ranges = measures.block_bootstrap([_week(f.day) for f in base], stat, rounds, seed)
    lines = [
        "| Forecaster | Beach-days | Unsafe | Penalty (95% range) | Missed | False alarms | Caught | Specificity |"
        " Brier | ROC AUC | PR AUC | Calibration error |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for name, s in scores.items():
        lo_hi = ranges.get(name)
        pen = f"{s.penalty:.3f}" + (f" ({lo_hi[0]:.3f} to {lo_hi[1]:.3f})" if lo_hi else " (subset)")
        lines.append(
            f"| {name} | {s.n} | {s.unsafe} | {pen} | {s.misses} | {s.false_alarms} | {_pct(s.sensitivity)} |"
            f" {_pct(s.specificity)} | {_num(s.brier)} | {_num(s.roc_auc)} | {_num(s.pr_auc)} |"
            f" {_num(s.calibration_error)} |"
        )
    if best is not None:
        lines += [
            "",
            f"Differences in penalty with the best simple guess ({best}), 95% ranges from resampled weeks:",
            "",
        ]
        for name in full:
            if name != best:
                lo, hi = ranges[f"{name} - best"]
                diff = scores[name].penalty - scores[best].penalty
                lines.append(f"- {name}: {diff:+.3f} ({lo:+.3f} to {hi:+.3f})")
    return lines, scores


def write(
    forecasts: Sequence[Forecast],
    days: Sequence[BeachDay],
    left: Counter[str],
    fold_list: Sequence[Fold],
    flagged: set[tuple[str, dt.date]],
    setup: Setup,
) -> str:
    """The full report."""
    warn_at, miss_cost, threshold, rounds, seed = (
        setup.warn_at,
        setup.miss_cost,
        setup.threshold,
        setup.rounds,
        setup.seed,
    )
    leads, beach_names, today = setup.leads, setup.beach_names, setup.today
    scored = {(d.beach_id, d.day) for d in days if fold_list[0].start <= d.day <= fold_list[-1].end}
    unflagged = scored - flagged
    lines = [
        "# Test bench: the engine against the simple guesses and CWQM",
        "",
        f"Made {today.isoformat()} by `swimrisk evaluate run` under evaluation protocol version {PROTOCOL}"
        " (docs/EVALUATION.md). Do not edit by hand.",
        "",
        "## In plain words",
        "",
        "The engine and each simple guess forecast every past city E. coli sample, using only what was public before"
        " the forecast day. The engine must beat the simple guesses and CWQM. Lower penalty is better. A miss counts"
        f" {miss_cost:g} times as much as a false alarm; a warning is raised at a chance of {warn_at:.0%} or more.",
        "",
        "## What was scored",
        "",
        f"- Unsafe: one city E. coli result of {threshold} or more per 100 mL.",
        f"- Development periods (walk-forward, each scored by guesses fitted only on earlier data):"
        f" {', '.join(f.name for f in fold_list)} ({fold_list[0].start} to {fold_list[-1].end}).",
        f"- Beach-days scored: {len(scored)}, of which unsafe:"
        f" {sum(d.unsafe for d in days if (d.beach_id, d.day) in scored)}.",
        f"- Left out (limit cannot tell): {sum(left.values())}"
        + (f" ({'; '.join(f'{n} x {r}' for r, n in left.most_common())})" if left else "")
        + ".",
        "- CWQM: replayed on a copy for past sampling dates; it covers {cwqm_n} of these beach-days (6 central beaches,"
        " same day only). It is compared with everything else on exactly those beach-days in its own section.",
        "- Hindsight inputs: none. Every forecast here uses only published lab results and statuses"
        + (
            "; Engine v2 also uses the rain recorded before 06:00 on the issue day (forecast-time weather record)."
            " Its training on years before 2022 uses reanalysis rain, which section 2 allows for training only."
            if any(f.forecaster == "Engine v2" for f in forecasts)
            else "."
        ),
        "- The city open/closed status is scored only on beach-days where a status had already been published, so its"
        " penalty is on fewer beach-days and has no range.",
        "",
    ]
    cwqm_rows = [f for f in forecasts if f.forecaster == CWQM]
    cwqm_n = len(cwqm_rows)
    lines = [line.replace("{cwqm_n}", str(cwqm_n)) for line in lines]
    others = [f for f in forecasts if f.forecaster != CWQM]
    if cwqm_rows:
        covered = {(f.beach_id, f.day) for f in cwqm_rows}
        lines += [
            "## Against CWQM (Woz'olwandle), where it runs (lead 0)",
            "",
            *_table(_rows(forecasts, 0, covered), warn_at, miss_cost, rounds, seed, against=CWQM)[0],
            "",
        ]
    forecasts = others
    all_scores: dict[int, dict[str, Scores]] = {}
    for lead in leads:
        table, scores = _table(_rows(forecasts, lead, None), warn_at, miss_cost, rounds, seed)
        all_scores[lead] = scores
        label = "today" if lead == 0 else f"{lead} day{'s' if lead > 1 else ''} ahead"
        lines += [f"## Lead {lead} ({label})", "", *table, ""]
    lines += [
        "## Sampling-bias check (lead 0)",
        "",
        f"The same scores, leaving out {len(scored & flagged)} beach-days sampled within 4 days after another sample at"
        " the same beach (possible follow-up samples after a bad result).",
        "",
        *_table(_rows(forecasts, 0, unflagged), warn_at, miss_cost, rounds, seed)[0],
        "",
        "## Per beach (lead 0)",
        "",
        "| Beach | Beach-days | Unsafe | " + " | ".join(_PER_BEACH) + " |",
        "|---|---|---|" + "---|" * len(_PER_BEACH),
    ]
    per_beach: dict[str, dict[str, list[Forecast]]] = {}
    for f in forecasts:
        if f.lead == 0:
            per_beach.setdefault(f.beach_id, {}).setdefault(f.forecaster, []).append(f)
    for beach in sorted(per_beach, key=lambda b: beach_names.get(b, b)):
        mine = per_beach[beach]
        base = mine["Always safe"]
        pens = {
            name: measures.penalty([f.chance for f in mine[name]], [f.unsafe for f in mine[name]], warn_at, miss_cost)
            for name in _PER_BEACH
            if name in mine
        }
        lines.append(
            f"| {beach_names.get(beach, beach)} | {len(base)} | {sum(f.unsafe for f in base)} | "
            + " | ".join(f"{pens[n]:.2f}" if n in pens else "-" for n in _PER_BEACH)
            + " |"
        )
    lines += ["", "## Reliability (lead 0): is the chance honest?", ""]
    for name in (n for n in _PER_BEACH if n in all_scores[0] and n != "Always safe"):
        picked = _rows(forecasts, 0, None)[name]
        lines += [f"**{name}**", "", "| Beach-days | Average chance given | Share unsafe |", "|---|---|---|"]
        for n, given, seen in measures.reliability([f.chance for f in picked], [f.unsafe for f in picked]):
            lines.append(f"| {n} | {given:.0%} | {seen:.0%} |")
        lines.append("")
    lines += [
        "## Per period (lead 0, penalty)",
        "",
        "| Period | Beach-days | Unsafe | " + " | ".join(all_scores[0]) + " |",
        "|---|---|---|" + "---|" * len(all_scores[0]),
    ]
    for fold in fold_list:
        per = _rows([f for f in forecasts if f.fold == fold.name], 0, None)
        if not per:
            continue
        n = len(per["Always safe"])
        bad = sum(f.unsafe for f in per["Always safe"])
        cells = []
        for name in all_scores[0]:
            got = per.get(name, [])
            cells.append(
                f"{measures.penalty([f.chance for f in got], [f.unsafe for f in got], warn_at, miss_cost):.2f}"
                if got
                else "-"
            )
        lines.append(f"| {fold.name} | {n} | {bad} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def _brief(s: Scores) -> dict[str, float | int | None]:
    return {
        "beach_days": s.n,
        "unsafe": s.unsafe,
        "penalty": round(s.penalty, 3),
        "caught": None if s.sensitivity is None else round(s.sensitivity, 3),
        "false_alarm_rate": None if s.specificity is None else round(1 - s.specificity, 3),
    }


def summary(
    forecasts: Sequence[Forecast], fold_list: Sequence[Fold], setup: Setup, *, with_cwqm: bool = False
) -> dict[str, object]:
    """The headline scores at lead 0, for the website's "how accurate" section.

    CWQM's scores are left out unless ``with_cwqm``: naming another forecast in public is Andrew's decision.
    """

    def scores(rows: dict[str, list[Forecast]]) -> dict[str, dict[str, float | int | None]]:
        return {
            name: _brief(measures.score([f.chance for f in r], [f.unsafe for f in r], setup.warn_at, setup.miss_cost))
            for name, r in rows.items()
        }

    covered = {(f.beach_id, f.day) for f in forecasts if f.forecaster == CWQM}
    return {
        "protocol": PROTOCOL,
        "made": setup.today.isoformat(),
        "period": [fold_list[0].start.isoformat(), fold_list[-1].end.isoformat()],
        "miss_cost": setup.miss_cost,
        "all_beaches": scores(_rows([f for f in forecasts if f.forecaster != CWQM], 0, None)),
        **({"where_cwqm_runs": scores(_rows(forecasts, 0, covered))} if covered and with_cwqm else {}),
    }
