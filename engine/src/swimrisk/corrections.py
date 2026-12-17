"""Load config/corrections.toml: written, reasoned corrections applied when raw files are read (STANDARDS 2.5)."""

from __future__ import annotations

import datetime as dt
import tomllib
from collections import defaultdict
from functools import cache
from pathlib import Path
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from swimrisk.settings import CONFIG_DIR


class SheetDate(BaseModel):
    """A sampling date printed wrongly on a results sheet."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    sheet: str = Field(pattern=r"^pdf/[^/]+\.pdf$")
    row: str = Field(min_length=10)
    sample_date: dt.date
    reason: str = Field(min_length=20)


class Corrections(BaseModel):
    """Everything in config/corrections.toml."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    sheet_date: tuple[SheetDate, ...] = ()

    @model_validator(mode="after")
    def _one_per_row(self) -> Self:
        keys = [(c.sheet, c.row) for c in self.sheet_date]
        if len(set(keys)) != len(keys):
            raise ValueError("the same row is corrected twice")
        return self

    def for_sheet(self, path: str) -> dict[str, dt.date]:
        """{printed row: corrected date} for one sheet."""
        found: dict[str, dict[str, dt.date]] = defaultdict(dict)
        for c in self.sheet_date:
            found[c.sheet][c.row] = c.sample_date
        return found.get(path, {})


def load_corrections(path: Path = CONFIG_DIR / "corrections.toml") -> Corrections:
    """Read and validate the corrections file."""
    with path.open("rb") as f:
        return Corrections.model_validate(tomllib.load(f))


@cache
def corrections() -> Corrections:
    """The project's corrections, loaded once."""
    return load_corrections()
