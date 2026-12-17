"""Today's forecast for every beach, written as one JSON file for the website and the open-data API.

For each beach: the chance of unsafe water today and for the next days (Engine v1), the grade from the last year of city
E. coli results (SA coastal guideline, DEA 2012), the last test, and the city's last open/closed status.
"""

from __future__ import annotations

import datetime as dt
import math
import statistics
from collections.abc import Sequence
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from swimrisk import model
from swimrisk.beaches import Register
from swimrisk.evaluation.bench import LAB, BeachDay, Knowledge
from swimrisk.results import Copy, Result
from swimrisk.settings import Settings

SCHEMA = "1"
HISTORY = 12


class Grade(StrEnum):
    """SA coastal guideline (DEA 2012) categories, from E. coli only."""

    EXCELLENT = "Excellent"
    GOOD = "Good"
    SUFFICIENT = "Sufficient"
    POOR = "Poor"
    NOT_ENOUGH = "Not enough tests"


class Risk(StrEnum):
    """How the chance is put into words on the site."""

    LOWER = "Lower risk"
    CAUTION = "Caution"
    HIGH = "High risk"
    UNKNOWN = "Not enough information"


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Day(_Strict):
    """The forecast for one day."""

    date: dt.date
    chance: float | None
    risk: Risk


class Test(_Strict):
    """One city lab result."""

    date: dt.date
    ecoli: str
    unsafe: bool


class BeachForecast(_Strict):
    """Everything the site shows for one beach."""

    id: str
    name: str
    lat: float
    lon: float
    days: tuple[Day, ...]
    grade: Grade
    grade_tests: int
    last_test: Test | None
    recent_tests: tuple[Test, ...]
    city_status: str | None
    city_status_date: dt.date | None
    cwqm_covers: bool


class Forecast(_Strict):
    """The whole file."""

    schema_version: str = SCHEMA
    made_at: dt.datetime
    issue_date: dt.date
    engine: str
    trained_on: int
    warn_at: float
    unsafe_ecoli: int
    beaches: tuple[BeachForecast, ...]


def grade(counts: Sequence[int], s: Settings) -> Grade:
    """DEA 2012: log-normal 95th and 90th percentiles of E. coli over the window (needs ``min_samples``)."""
    if len(counts) < s.grade.min_samples:
        return Grade.NOT_ENOUGH
    logs = [math.log10(max(c, 1)) for c in counts]
    mu, sd = statistics.fmean(logs), statistics.pstdev(logs)
    p95 = 10 ** (mu + 1.65 * sd)
    p90 = 10 ** (mu + 1.282 * sd)
    if p95 <= s.grade.excellent_p95:
        return Grade.EXCELLENT
    if p95 <= s.grade.good_p95:
        return Grade.GOOD
    if p90 <= s.grade.sufficient_p90:
        return Grade.SUFFICIENT
    return Grade.POOR


def risk(chance: float | None, warn_at: float) -> Risk:
    """Below the warning line: lower risk; up to twice it: caution; above: high risk."""
    if chance is None:
        return Risk.UNKNOWN
    if chance < warn_at:
        return Risk.LOWER
    return Risk.CAUTION if chance < 2 * warn_at else Risk.HIGH


def make(
    results: Sequence[Result],
    copies: Sequence[Copy],
    days: list[BeachDay],
    register: Register,
    s: Settings,
    now: dt.datetime,
) -> Forecast:
    """Train on everything published up to today and forecast today plus ``horizon_days``."""
    today = now.astimezone(s.forecast.zone).date()
    issue = today + dt.timedelta(days=1)  # results published today are known when the forecast is made
    statuses: dict[str, tuple[dt.date, str]] = {}
    for c in sorted(copies, key=lambda c: c.public_by):
        if c.lab == LAB and c.status and c.public_by < issue:
            statuses[c.beach_id] = (c.public_by, c.status.upper())
    k = Knowledge(days)
    models = {lead: model.train(days, k, issue, lead) for lead in range(s.forecast.horizon_days + 1)}
    city = sorted(
        (r for r in results if r.lab == LAB and r.indicator.value == "ecoli" and r.public_by < issue),
        key=lambda r: r.sample_date,
    )
    out = []
    for beach in register.beach:
        mine = [r for r in city if r.beach_id == beach.id]
        tests = [
            Test(date=r.sample_date, ecoli=r.printed, unsafe=bool(r.measurement.at_or_above(s.thresholds.unsafe_ecoli)))
            for r in mine
        ]
        fresh = bool(mine) and (today - mine[-1].sample_date).days <= s.forecast.stale_after_days
        forecast_days = []
        for lead, m in models.items():
            target = today + dt.timedelta(days=lead)
            chance = m.chance(model.features(beach.id, issue, target, k), s.decision.warn_above) if fresh else None
            rounded = None if chance is None else round(chance, 3)
            forecast_days.append(Day(date=target, chance=rounded, risk=risk(chance, s.decision.warn_above)))
        since = today - dt.timedelta(days=s.grade.window_days)
        window = [r.measurement.value for r in mine if r.sample_date >= since]
        status = statuses.get(beach.id)
        out.append(
            BeachForecast(
                id=beach.id,
                name=beach.name,
                lat=beach.lat,
                lon=beach.lon,
                days=tuple(forecast_days),
                grade=grade(window, s),
                grade_tests=len(window),
                last_test=tests[-1] if tests else None,
                recent_tests=tuple(reversed(tests[-HISTORY:])),
                city_status=status[1] if status else None,
                city_status_date=status[0] if status else None,
                cwqm_covers=beach.cwqm,
            )
        )
    return Forecast(
        made_at=now,
        issue_date=today,
        engine=model.NAME,
        trained_on=models[0].rows,
        warn_at=s.decision.warn_above,
        unsafe_ecoli=s.thresholds.unsafe_ecoli,
        beaches=tuple(out),
    )
