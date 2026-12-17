"""Load and check the project's settings and source register.

All choices a person may change live in ``config/settings.toml``; every data source is listed in
``config/sources.toml``.
Both are validated when loaded, so a typo or an impossible value stops the engine instead of quietly changing results.
"""

from __future__ import annotations

import datetime as dt
import os
import tomllib
from functools import cache
from pathlib import Path
from typing import Self
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, model_validator

REPO_ROOT = Path(__file__).resolve().parents[3]
CONFIG_DIR = REPO_ROOT / "config"
DATA_ENV_VAR = "SWIMRISK_DATA_DIR"


def data_dir(environ: dict[str, str] | None = None) -> Path:
    """Where raw files and the input cache live: ``data/`` in the repository, or ``$SWIMRISK_DATA_DIR`` on a server.

    On a server the data sits outside the code folder, so collected files never clash with code updates
    (docs/DEPLOYMENT.md).
    """
    value = (os.environ if environ is None else environ).get(DATA_ENV_VAR, "")
    path = Path(value) if value else REPO_ROOT / "data"
    if not path.is_absolute():
        raise ValueError(f"{DATA_ENV_VAR} must be an absolute path, not {value!r}")
    return path


DATA_DIR = data_dir()
RAW_DIR = DATA_DIR / "raw"
CACHE_DIR = DATA_DIR / "cache"  # re-fetchable inputs: checked like raw files, kept out of git


class _Strict(BaseModel):
    """Base for settings sections: unknown keys are errors and values cannot be changed after loading."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class Thresholds(_Strict):
    """When a single lab result counts as unsafe."""

    unsafe_ecoli: PositiveInt


class Grade(_Strict):
    """The SA coastal guideline grade, computed from many samples."""

    window_days: PositiveInt
    min_samples: PositiveInt
    excellent_p95: PositiveInt
    good_p95: PositiveInt
    sufficient_p90: PositiveInt

    @model_validator(mode="after")
    def _limits_in_order(self) -> Self:
        if not self.excellent_p95 <= self.good_p95:
            raise ValueError("excellent_p95 must not exceed good_p95")
        return self


class Forecast(_Strict):
    """How far ahead the engine forecasts, and when inputs are too old to use."""

    horizon_days: int = Field(ge=0, le=7)
    sample_hour_local: int = Field(ge=0, le=23)
    timezone: str
    stale_after_days: PositiveInt

    @property
    def zone(self) -> ZoneInfo:
        """The local time zone as an object."""
        return ZoneInfo(self.timezone)

    @model_validator(mode="after")
    def _zone_exists(self) -> Self:
        try:
            ZoneInfo(self.timezone)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise ValueError(f"unknown time zone: {self.timezone!r}") from exc
        return self


class Decision(_Strict):
    """How many false alarms are as bad as one missed unsafe day."""

    miss_cost: float = Field(gt=0)

    @property
    def warn_above(self) -> float:
        """The chance of unsafe water above which a warning is shown: 1 / (1 + miss_cost)."""
        return 1 / (1 + self.miss_cost)


class Evaluation(_Strict):
    """Fixed choices for the test bench (docs/STANDARDS.md, section 1)."""

    seed: int
    bootstrap_rounds: PositiveInt
    development_start: dt.date
    locked_test_start: dt.date

    @model_validator(mode="after")
    def _periods_in_order(self) -> Self:
        if not self.development_start < self.locked_test_start:
            raise ValueError("development_start must come before locked_test_start")
        return self


class Settings(_Strict):
    """Everything in config/settings.toml."""

    thresholds: Thresholds
    grade: Grade
    forecast: Forecast
    decision: Decision
    evaluation: Evaluation


class Source(_Strict):
    """One entry of the source register."""

    name: str = Field(min_length=1)
    homepage: str
    licence: str = Field(min_length=1)
    attribution: str = Field(min_length=1)


def _read_toml(path: Path) -> dict[str, object]:
    with path.open("rb") as f:
        return tomllib.load(f)


def load_settings(path: Path = CONFIG_DIR / "settings.toml") -> Settings:
    """Read and validate the settings file."""
    return Settings.model_validate(_read_toml(path))


def load_sources(path: Path = CONFIG_DIR / "sources.toml") -> dict[str, Source]:
    """Read and validate the source register: {source id: Source}."""
    return {key: Source.model_validate(value) for key, value in _read_toml(path).items()}


@cache
def settings() -> Settings:
    """The project's settings, loaded once."""
    return load_settings()


@cache
def sources() -> dict[str, Source]:
    """The project's source register, loaded once."""
    return load_sources()
