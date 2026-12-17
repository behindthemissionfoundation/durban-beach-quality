"""Core records: lab measurements and the rules for reading them.

Labs report counts in three forms: an exact count ("230"), below the detection limit ("<10": somewhere from 0 to 10) or
above the counting limit (">24196": at least that much). The form is kept (docs/STANDARDS.md 1.10) so that no model
mistakes "<10" for exactly 10.
"""

from __future__ import annotations

import re
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Indicator(StrEnum):
    """What the lab counted, in colony-forming units (or most probable number) per 100 mL."""

    ECOLI = "ecoli"
    ENTEROCOCCI = "enterococci"


class Qualifier(StrEnum):
    """Whether a count is exact or a limit."""

    EXACT = "="
    BELOW = "<"  # below the detection limit: the true count is less than the value
    ABOVE = ">"  # above the counting limit: the true count is at least the value


_COUNT = re.compile(r"^\s*([<>])?\s*(\d{1,3}(?:[ ,]\d{3})+|\d+)\s*$")


class Measurement(BaseModel):
    """One count as the lab reported it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    value: int = Field(ge=0)
    qualifier: Qualifier = Qualifier.EXACT

    @model_validator(mode="after")
    def _limits_are_positive(self) -> Self:
        if self.qualifier is Qualifier.BELOW and self.value == 0:
            raise ValueError("'<0' is not a possible count")
        return self

    @classmethod
    def parse(cls, text: str) -> Measurement:
        """Read a count as printed, e.g. "230", "<10", "> 24 196" or "2,419". Anything else is an error."""
        m = _COUNT.match(text)
        if m is None:
            raise ValueError(f"not a count: {text!r}")
        sign, digits = m.groups()
        return cls(value=int(re.sub(r"[ ,]", "", digits)), qualifier=Qualifier(sign or "="))

    def at_or_above(self, threshold: int) -> bool | None:
        """Is the true count at or above ``threshold``? None when the reported limit cannot tell."""
        match self.qualifier:
            case Qualifier.EXACT:
                return self.value >= threshold
            case Qualifier.BELOW:
                return False if self.value <= threshold else None
            case Qualifier.ABOVE:
                return True if self.value >= threshold else None

    def __str__(self) -> str:
        """As a lab would print it."""
        return f"{'' if self.qualifier is Qualifier.EXACT else self.qualifier.value}{self.value}"
