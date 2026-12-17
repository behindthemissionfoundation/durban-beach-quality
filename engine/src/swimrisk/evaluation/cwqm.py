"""CWQM (Woz'olwandle) replay outputs as yardstick 5: comparison only, never an input (config/sources.toml [cwqm]).

The replays were made on a copy of CWQM for past sampling dates (docs/HANDOVER.md). The "lagged" version feeds CWQM only
the lab results that had been published by then, as the live site would have had them. CWQM gives an E. coli estimate;
like Woz'olwandle, it warns when the estimate is at or above the unsafe limit, so its chance is 1 or 0.
"""

from __future__ import annotations

import csv
import datetime as dt
from collections.abc import Iterable
from pathlib import Path

from swimrisk.beaches import Register
from swimrisk.evaluation.bench import BeachDay, Fold, Forecast
from swimrisk.settings import REPO_ROOT

NAME = "CWQM (Woz'olwandle)"
REPLAY_FILES = tuple(sorted((REPO_ROOT / "legacy" / "outputs").glob("cwqm_replay_*.csv")))
VERSION = "lagged"


def load(files: Iterable[Path], register: Register) -> dict[tuple[str, dt.date], float]:
    """(beach, sample day) -> CWQM's E. coli estimate at the sampling hour."""
    out: dict[tuple[str, dt.date], float] = {}
    for path in files:
        with path.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["version"] == VERSION:
                    key = (register.resolve(row["beach"]), dt.date.fromisoformat(row["sample_date"]))
                    out[key] = float(row["at_sample_hour"])
    return out


def forecasts(
    estimates: dict[tuple[str, dt.date], float], days: Iterable[BeachDay], fold_list: list[Fold], threshold: int
) -> list[Forecast]:
    """CWQM's verdict on every scored beach-day it covers (same day only: lead 0)."""
    out = []
    for fold in fold_list:
        for d in days:
            estimate = estimates.get((d.beach_id, d.day))
            if fold.start <= d.day <= fold.end and estimate is not None:
                out.append(
                    Forecast(
                        forecaster=NAME,
                        lead=0,
                        fold=fold.name,
                        beach_id=d.beach_id,
                        day=d.day,
                        chance=1.0 if estimate >= threshold else 0.0,
                        unsafe=d.unsafe,
                    )
                )
    return out
