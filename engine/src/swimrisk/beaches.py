"""The beach register (config/beaches.toml): every beach the engine knows, and every spelling sources use for it.

Name lookups ignore case, extra spaces and curly apostrophes, but are otherwise exact: an unknown name is an error,
never a guess (docs/STANDARDS.md 2.3).
"""

from __future__ import annotations

import re
import tomllib
from functools import cache
from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, model_validator

from swimrisk.settings import CONFIG_DIR

_ID = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"
# Curly and mis-encoded apostrophes (some PDFs print a double low quote where an apostrophe was meant).
_APOSTROPHES = re.compile("[\u2018\u2019\u201b\u201f]")


class Beach(BaseModel):
    """One beach."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(pattern=_ID)
    name: str = Field(min_length=1)
    lat: float = Field(ge=-31.5, le=-29.0)  # the KwaZulu-Natal coast around Durban
    lon: float = Field(ge=30.0, le=31.6)
    position: Literal["city", "approximate"]
    aliases: tuple[str, ...] = ()
    cwqm: bool = False


class UnknownBeachError(KeyError):
    """A source used a beach name that is not in the register."""


def normalise(name: str) -> str:
    """Lower case, straight apostrophes, single spaces."""
    return re.sub(r"\s+", " ", _APOSTROPHES.sub("'", name)).strip().casefold()


class Register(BaseModel):
    """All beaches, plus names that are only copies of another beach's result."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    beach: tuple[Beach, ...]
    duplicates: dict[str, str] = {}
    _index: dict[str, str] = PrivateAttr(default_factory=dict)
    _dupes: frozenset[str] = PrivateAttr(default=frozenset())

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        ids = [b.id for b in self.beach]
        if len(ids) != len(set(ids)):
            raise ValueError("beach ids must be unique")
        seen: dict[str, str] = {}
        for b in self.beach:
            for n in (b.name, *b.aliases):
                key = normalise(n)
                if seen.get(key, b.id) != b.id:
                    raise ValueError(f"name {n!r} is used for both {seen[key]} and {b.id}")
                seen[key] = b.id
        for name, target in self.duplicates.items():
            if target not in ids:
                raise ValueError(f"duplicate {name!r} points to unknown beach {target!r}")
            if normalise(name) in seen:
                raise ValueError(f"{name!r} cannot be both a beach name and a duplicate")
        self._index = seen
        self._dupes = frozenset(normalise(n) for n in self.duplicates)
        return self

    def resolve(self, name: str) -> str:
        """The beach id for a name as printed by any source. Raises UnknownBeachError if not listed."""
        try:
            return self._index[normalise(name)]
        except KeyError:
            raise UnknownBeachError(name) from None

    def is_duplicate(self, name: str) -> bool:
        """True for names that only repeat another beach's result (lesson L3)."""
        return normalise(name) in self._dupes

    def by_id(self, beach_id: str) -> Beach:
        """The beach with this id."""
        for b in self.beach:
            if b.id == beach_id:
                return b
        raise UnknownBeachError(beach_id)


def load_register(path: Path = CONFIG_DIR / "beaches.toml") -> Register:
    """Read and validate the beach register."""
    with path.open("rb") as f:
        return Register.model_validate(tomllib.load(f))


@cache
def register() -> Register:
    """The project's beach register, loaded once."""
    return load_register()
