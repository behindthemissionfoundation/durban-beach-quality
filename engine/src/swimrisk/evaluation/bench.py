"""The test bench (docs/EVALUATION.md): which beach-days are scored, what a forecast may know, and the yardsticks.

No peeking: a forecast for beach-day D made L days ahead is issued on D - L and may use only lab results and statuses
whose ``public_by`` date is before that issue day (section 2). Every yardstick reads the past through ``Knowledge``,
which enforces this in one place.
"""

from __future__ import annotations

import bisect
import datetime as dt
import itertools
import math
from collections import Counter
from collections.abc import Callable, Iterable

from pydantic import BaseModel, ConfigDict

from swimrisk.domain import Indicator
from swimrisk.results import Copy, Result

LAB = "city"
FIRST_FOLD = dt.date(2023, 4, 1)
TRACK_RECORD_DAYS = 730
PRETEND_SAMPLES = 4
BIAS_GAP_DAYS = 4


class BeachDay(BaseModel):
    """One scored beach-day: a city E. coli result and whether it was unsafe."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    beach_id: str
    day: dt.date
    unsafe: bool
    public_by: dt.date
    level: float | None = None  # log10 of the count (a limit counts as its number); None if not known


class Fold(BaseModel):
    """A half-year scored by forecasters trained only on what came before it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    start: dt.date
    end: dt.date  # inclusive

    @property
    def name(self) -> str:
        """Like "2023 winter" (April-September) or "2023/24 summer" (October-March)."""
        if self.start.month == 4:
            return f"{self.start.year} winter"
        return f"{self.start.year}/{(self.start.year + 1) % 100:02d} summer"


def targets(results: Iterable[Result], threshold: int) -> tuple[list[BeachDay], Counter[str]]:
    """The city E. coli beach-days that can be scored, and how many were left out and why (section 1)."""
    days: list[BeachDay] = []
    left: Counter[str] = Counter()
    for r in results:
        if r.lab != LAB or r.indicator is not Indicator.ECOLI:
            continue
        unsafe = r.measurement.at_or_above(threshold)
        if unsafe is None:
            left[f"limit {r.printed!r} cannot say which side of {threshold} it is"] += 1
            continue
        level = math.log10(max(r.measurement.value, 1))
        days.append(BeachDay(beach_id=r.beach_id, day=r.sample_date, unsafe=unsafe, public_by=r.public_by, level=level))
    days.sort(key=lambda d: (d.day, d.beach_id))
    return days, left


def folds(until: dt.date, first: dt.date = FIRST_FOLD) -> list[Fold]:
    """Half-years (April-September, October-March) from ``first`` up to and including ``until``."""
    out: list[Fold] = []
    start = first
    while start <= until:
        nxt = dt.date(start.year, 10, 1) if start.month == 4 else dt.date(start.year + 1, 4, 1)
        out.append(Fold(start=start, end=min(nxt - dt.timedelta(days=1), until)))
        start = nxt
    return out


class Knowledge:
    """What had been published, by beach, so that "known before day X" is one lookup."""

    def __init__(self, days: Iterable[BeachDay], statuses: Iterable[tuple[str, dt.date, str]] = ()) -> None:
        """``days``: every scorable result. ``statuses``: (beach, public_by, OPEN/CLOSED) from the city sheets."""
        self._by_public: dict[str, list[tuple[dt.date, dt.date, bool]]] = {}
        self._levels: dict[tuple[str, dt.date], float | None] = {}
        for d in days:
            self._by_public.setdefault(d.beach_id, []).append((d.public_by, d.day, d.unsafe))
            self._levels[d.beach_id, d.day] = d.level
        for rows in self._by_public.values():
            rows.sort()
        self._all = sorted(row for rows in self._by_public.values() for row in rows)
        self._everywhere: dict[tuple[dt.date, dt.date], tuple[int, int]] = {}
        self._status: dict[str, list[tuple[dt.date, str]]] = {}
        for beach, public_by, status in statuses:
            self._status.setdefault(beach, []).append((public_by, status.upper()))
        for published in self._status.values():
            published.sort()

    def known(self, beach: str, before: dt.date) -> list[tuple[dt.date, bool]]:
        """(sample day, unsafe) for every result at ``beach`` published before ``before``, oldest sample first."""
        rows = self._by_public.get(beach, [])
        cut = bisect.bisect_left(rows, (before,))
        return sorted((day, unsafe) for _, day, unsafe in rows[:cut])

    def level(self, beach: str, day: dt.date) -> float | None:
        """log10 of the count sampled at ``beach`` on ``day`` (only ask for a day that ``known`` returned)."""
        return self._levels.get((beach, day))

    def beaches(self) -> list[str]:
        """Every beach with at least one result."""
        return sorted(self._by_public)

    def known_everywhere(self, before: dt.date, since: dt.date) -> tuple[int, int]:
        """(unsafe, all) for results at every beach published before ``before`` and sampled on or after ``since``."""
        key = (before, since)
        if key not in self._everywhere:
            cut = bisect.bisect_left(self._all, (before,))
            picked = [unsafe for _, day, unsafe in self._all[:cut] if day >= since]
            self._everywhere[key] = (sum(picked), len(picked))
        return self._everywhere[key]

    def last_status(self, beach: str, before: dt.date) -> str | None:
        """The last OPEN/CLOSED status published for ``beach`` before ``before``, if any."""
        rows = self._status.get(beach, [])
        cut = bisect.bisect_left(rows, (before,))
        return rows[cut - 1][1] if cut else None


class Persistence(BaseModel):
    """Same-as-last-time as a chance: how often a result was unsafe after an unsafe or a safe one (training only)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    after_unsafe: float
    after_safe: float
    base: float


def fit_persistence(days: Iterable[BeachDay], before: dt.date) -> Persistence:
    """Fit on pairs of consecutive results at a beach, both published before ``before`` (add-one smoothed)."""
    by_beach: dict[str, list[BeachDay]] = {}
    for d in days:
        if d.public_by < before:
            by_beach.setdefault(d.beach_id, []).append(d)
    counts = {True: [0, 0], False: [0, 0]}  # previous class -> [unsafe next, total next]
    bad = total = 0
    for rows in by_beach.values():
        rows.sort(key=lambda d: d.day)
        for prev, nxt in itertools.pairwise(rows):
            counts[prev.unsafe][0] += nxt.unsafe
            counts[prev.unsafe][1] += 1
        bad += sum(d.unsafe for d in rows)
        total += len(rows)
    return Persistence(
        after_unsafe=(counts[True][0] + 1) / (counts[True][1] + 2),
        after_safe=(counts[False][0] + 1) / (counts[False][1] + 2),
        base=(bad + 1) / (total + 2),
    )


# A yardstick turns (beach, issue day, what is known, fitted persistence) into a chance, or None if it cannot say.
Yardstick = Callable[[str, dt.date, Knowledge, Persistence], float | None]


def always_safe(_beach: str, _issue: dt.date, _k: Knowledge, _fit: Persistence) -> float:
    """Yardstick 1: a 0 chance every day."""
    return 0.0


def same_as_last_time(beach: str, issue: dt.date, k: Knowledge, fit: Persistence) -> float:
    """Yardstick 2: the trained rate after the last published result's class; the base rate if none is known."""
    known = k.known(beach, issue)
    if not known:
        return fit.base
    return fit.after_unsafe if known[-1][1] else fit.after_safe


def track_record(beach: str, issue: dt.date, k: Knowledge, fit: Persistence) -> float:
    """Yardstick 3: the beach's unsafe share over the last 24 months, pulled toward the coast-wide share."""
    since = issue - dt.timedelta(days=TRACK_RECORD_DAYS)
    own = [unsafe for day, unsafe in k.known(beach, issue) if day >= since]
    bad, total = k.known_everywhere(issue, since)
    coast = bad / total if total else fit.base
    return (sum(own) + PRETEND_SAMPLES * coast) / (len(own) + PRETEND_SAMPLES)


def city_status(beach: str, issue: dt.date, k: Knowledge, _fit: Persistence) -> float | None:
    """Yardstick 4: 1 if the last published status was CLOSED, 0 if OPEN; nothing if no status was published."""
    status = k.last_status(beach, issue)
    if status is None:
        return None
    return 1.0 if status == "CLOSED" else 0.0


YARDSTICKS: dict[str, Yardstick] = {
    "Always safe": always_safe,
    "Same as last time": same_as_last_time,
    "Beach track record": track_record,
    "City open/closed status": city_status,
}


class Forecast(BaseModel):
    """One forecaster's chance for one beach-day at one lead time."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    forecaster: str
    lead: int
    fold: str
    beach_id: str
    day: dt.date
    chance: float
    unsafe: bool


def statuses_from(copies: Iterable[Copy]) -> list[tuple[str, dt.date, str]]:
    """(beach, public_by, status) for every city-sheet copy that printed an OPEN/CLOSED status."""
    return [(c.beach_id, c.public_by, c.status) for c in copies if c.lab == LAB and c.status]


def run(
    days: list[BeachDay],
    knowledge: Knowledge,
    fold_list: list[Fold],
    leads: Iterable[int],
    forecasters: dict[str, Yardstick] = YARDSTICKS,
) -> list[Forecast]:
    """Walk forward: every forecaster forecasts every scored beach-day in every fold, at every lead time."""
    out: list[Forecast] = []
    for fold in fold_list:
        fit = fit_persistence(days, fold.start)
        scored = [d for d in days if fold.start <= d.day <= fold.end]
        for lead in leads:
            for d in scored:
                issue = d.day - dt.timedelta(days=lead)
                for name, forecaster in forecasters.items():
                    chance = forecaster(d.beach_id, issue, knowledge, fit)
                    if chance is not None:
                        out.append(
                            Forecast(
                                forecaster=name,
                                lead=lead,
                                fold=fold.name,
                                beach_id=d.beach_id,
                                day=d.day,
                                chance=chance,
                                unsafe=d.unsafe,
                            )
                        )
    return out


def soon_after_another(days: Iterable[BeachDay], gap: int = BIAS_GAP_DAYS) -> set[tuple[str, dt.date]]:
    """Beach-days sampled within ``gap`` days after another sample at the same beach (possible follow-up samples)."""
    by_beach: dict[str, list[dt.date]] = {}
    for d in days:
        by_beach.setdefault(d.beach_id, []).append(d.day)
    flagged: set[tuple[str, dt.date]] = set()
    for beach, dates in by_beach.items():
        dates.sort()
        for prev, nxt in itertools.pairwise(dates):
            if (nxt - prev).days <= gap:
                flagged.add((beach, nxt))
    return flagged
