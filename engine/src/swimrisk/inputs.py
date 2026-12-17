"""Load and check config/inputs.toml: the weather, ocean and river datasets, and the river cells."""

from __future__ import annotations

import datetime as dt
import tomllib
from functools import cache
from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from swimrisk.settings import CONFIG_DIR

_ID = r"^[a-z][a-z0-9_]*$"


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Dataset(_Strict):
    """One Open-Meteo dataset and the variables asked of it."""

    url: HttpUrl
    model: str | None = Field(default=None, pattern=r"^[a-z0-9_]+$")  # Open-Meteo "models" choice; None = default
    step: Literal["hourly", "daily"]
    variables: tuple[str, ...] = Field(min_length=1)
    first_date: dt.date
    hindsight: bool  # True: corrected after the fact, so never treated as known on the day (STANDARDS 1.3)

    @model_validator(mode="after")
    def _https_and_unique(self) -> Self:
        if self.url.scheme != "https":
            raise ValueError("dataset urls must use https")
        if len(set(self.variables)) != len(self.variables):
            raise ValueError("a variable is listed twice")
        return self


class River(_Strict):
    """The river-model grid cell used for one river (lesson L30)."""

    id: str = Field(pattern=_ID)
    name: str = Field(min_length=1)
    lat: float = Field(ge=-31.5, le=-29.0)
    lon: float = Field(ge=30.0, le=31.6)
    cell: Literal["probed", "unclear"]
    note: str


class Inputs(_Strict):
    """Everything in config/inputs.toml."""

    datasets: dict[str, Dataset]
    rivers: tuple[River, ...]

    @model_validator(mode="after")
    def _ids(self) -> Self:
        ids = [r.id for r in self.rivers]
        if len(set(ids)) != len(ids):
            raise ValueError("river ids must be unique")
        for key in self.datasets:
            if not key.replace("_", "").isalnum() or not key.islower():
                raise ValueError(f"bad dataset id: {key!r}")
        return self


def load_inputs(path: Path = CONFIG_DIR / "inputs.toml") -> Inputs:
    """Read and validate the inputs file."""
    with path.open("rb") as f:
        return Inputs.model_validate(tomllib.load(f))


@cache
def inputs() -> Inputs:
    """The project's inputs config, loaded once."""
    return load_inputs()
