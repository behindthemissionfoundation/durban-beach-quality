"""The data-quality report: what we hold, what is missing, and what was left out and why, in plain language.

Written as Markdown so it reads well on GitHub. It is built from the archive alone, so it can be checked by anyone.
"""

from __future__ import annotations

import datetime as dt
import re
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence

from swimrisk.archive import Archive
from swimrisk.beaches import Register
from swimrisk.domain import Indicator
from swimrisk.results import Copy, Left, Result

_YEAR_FILE = re.compile(r"^open_meteo/(?P<dataset>[a-z_]+)/[^/]+/(?P<year>\d{4})(?:-to-(?P<end>[\d-]+))?\.json$")
GAP_DAYS = 21


def _pct(part: int, whole: int) -> str:
    return f"{100 * part / whole:.0f}%" if whole else "-"


def _summary(results: Sequence[Result], unsafe: int) -> list[str]:
    lines = [
        "## What we hold",
        "",
        "| Lab | Measure | Results | From | To | Unsafe (at or above limit) |",
        "|---|---|---|---|---|---|",
    ]
    groups: dict[tuple[str, str], list[Result]] = defaultdict(list)
    for r in results:
        groups[(r.lab, r.indicator.value)].append(r)
    for (lab, ind), rs in sorted(groups.items()):
        first = min(r.sample_date for r in rs)
        last = max(r.sample_date for r in rs)
        if ind == Indicator.ECOLI.value:
            bad = sum(1 for r in rs if r.measurement.at_or_above(unsafe))
            share = f"{bad} ({_pct(bad, len(rs))})"
        else:
            share = "-"
        lines.append(f"| {lab} | {ind} | {len(rs)} | {first} | {last} | {share} |")
    lines += ["", f"Unsafe means E. coli at {unsafe} or more per 100 mL in a single sample.", ""]
    return lines


def _per_beach(results: Sequence[Result], register: Register, today: dt.date) -> list[str]:
    city = [r for r in results if r.lab == "city" and r.indicator is Indicator.ECOLI]
    years = list(range(min(r.sample_date.year for r in city), today.year + 1)) if city else []
    count: Counter[tuple[str, int]] = Counter((r.beach_id, r.sample_date.year) for r in city)
    last: dict[str, dt.date] = {}
    for r in city:
        last[r.beach_id] = max(last.get(r.beach_id, r.sample_date), r.sample_date)
    lines = [
        "## City E. coli results per beach and year",
        "",
        "A full year of weekly sampling is about 52. Blank means none found. "
        f"'Last' is the newest sample; ⚠ marks beaches with nothing in the last {GAP_DAYS} days.",
        "",
        "| Beach | " + " | ".join(str(y) for y in years) + " | Last |",
        "|---|" + "---|" * (len(years) + 1),
    ]
    for b in register.beach:
        cells = [str(count[(b.id, y)]) if count[(b.id, y)] else "" for y in years]
        newest = last.get(b.id)
        stale = newest is None or (today - newest).days > GAP_DAYS
        lines.append(f"| {b.name} | " + " | ".join(cells) + f" | {newest or 'never'}{' ⚠' if stale else ''} |")
    lines.append("")
    return lines


def _conflicts(results: Iterable[Result]) -> list[str]:
    bad = [r for r in results if r.conflict]
    lines = [
        "## Copies that disagree",
        "",
        f"{len(bad)} results were shown differently in different places. "
        "The earliest public copy is used; all versions are kept.",
        "",
    ]
    if bad:
        lines += ["| Lab | Beach | Measure | Sampled | Versions seen |", "|---|---|---|---|---|"]
        lines += [
            f"| {r.lab} | {r.beach_id} | {r.indicator.value} | {r.sample_date} | {' / '.join(r.all_printed)} |"
            for r in sorted(bad, key=lambda r: (r.sample_date, r.beach_id))
        ]
    lines.append("")
    return lines


def _dates_to_review(copies: Iterable[Copy]) -> list[str]:
    odd = sorted(
        (c for c in copies if c.date_note and ("old" in c.date_note or "corrected" in c.date_note)),
        key=lambda c: (c.sample_date, c.where),
    )
    lines = [
        "## Dates to review",
        "",
        "Sheet rows whose date was more than 45 days before the sheet was published (often a beach re-listed with its "
        "last result, sometimes a typo), and rows corrected in config/corrections.toml.",
        "",
    ]
    if not odd:
        return [*lines, "None.", ""]
    lines += ["| Beach | Sampled | Result | How the date was read | Sheet |", "|---|---|---|---|---|"]
    lines += [f"| {c.beach_id} | {c.sample_date} | {c.printed} | {c.date_note} | {c.where} |" for c in odd]
    lines.append("")
    return lines


def _left_out(left: Sequence[Left]) -> list[str]:
    reasons = Counter(x.reason.split(":")[0] for x in left)
    lines = [
        "## Rows left out, and why",
        "",
        f"{len(left)} rows in total. Nothing is deleted: each stays in its raw file.",
        "",
        "| Reason | Rows |",
        "|---|---|",
    ]
    lines += [f"| {reason} | {n} |" for reason, n in reasons.most_common()]
    lines.append("")
    return lines


def _inputs(cache: Archive | None) -> list[str]:
    lines = ["## Weather, ocean and river inputs", ""]
    if cache is None:
        return [*lines, "Not included in this report.", ""]
    spans: dict[str, list[tuple[int, str | None]]] = defaultdict(list)
    for e in cache.entries:
        if m := _YEAR_FILE.match(e.path):
            spans[m["dataset"]].append((int(m["year"]), m["end"]))
    if not spans:
        return [*lines, "None downloaded yet.", ""]
    lines += ["| Dataset | Files | Years | Up to |", "|---|---|---|---|"]
    for name, s in sorted(spans.items()):
        years = sorted({y for y, _ in s})
        ends = [end for _, end in s if end]
        upto = max(ends) if ends else f"{years[-1]}-12-31"
        lines.append(f"| {name} | {len(s)} | {years[0]} to {years[-1]} | {upto} |")
    lines.append("")
    return lines


def report(
    results: Sequence[Result],
    copies: Sequence[Copy],
    left: Sequence[Left],
    register: Register,
    *,
    cache: Archive | None,
    unsafe: int,
    today: dt.date,
) -> str:
    """The whole report as Markdown."""
    lines = [
        "# Data-quality report",
        "",
        f"Made {today} by `swimrisk report quality` from the archive. Do not edit by hand: rebuild it.",
        "",
        *_summary(results, unsafe),
        *_per_beach(results, register, today),
        *_conflicts(results),
        *_dates_to_review(copies),
        *_left_out(left),
        *_inputs(cache),
    ]
    return "\n".join(lines)
