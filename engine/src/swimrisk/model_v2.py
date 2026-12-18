"""Engine version 2: version 1 plus the rain that had fallen before the forecast was made.

Plain words: the same small model as version 1 (docs: swimrisk.model), with three more inputs: rain at the beach's
weather cell in the 24 hours before 06:00 on the issue day, in the 2 days before that, and in the 4 days before that.
Rain washes sewage and storm water into the sea, so dirty water is more likely after it.

For leads 1-3 the same rain (before the issue day) is used: future rain would need weather forecasts as they were
issued, which are not archived yet (docs/EVALUATION.md, section 2).

Training on years before 2022 uses the reanalysis rain (hindsight, allowed for training only). Every scored and live
forecast uses the forecast-time record only (swimrisk.weather).

Version 2 replaces version 1 only if it beats it on the test bench.
"""

from __future__ import annotations

import datetime as dt
import math

from swimrisk import model
from swimrisk.evaluation.bench import Knowledge
from swimrisk.weather import Rain

VERSION = "2"
NAME = f"Engine v{VERSION}"
RAIN_WINDOWS = ((0, 24), (24, 72), (72, 168))  # hours before the forecast time

FEATURES = (
    *model.FEATURES,
    "rain, last 24 hours (log mm)",
    "rain, 1-3 days before (log mm)",
    "rain, 3-7 days before (log mm)",
)


class Featurizer:
    """Builds version 2's inputs; ``hindsight_ok`` only when training."""

    def __init__(self, rain: Rain, *, hindsight_ok: bool) -> None:
        """``rain``: the rain records. ``hindsight_ok``: may fill years before 2022 from the reanalysis."""
        self._rain = rain
        self._hindsight_ok = hindsight_ok

    def __call__(self, beach: str, issue: dt.date, target: dt.date, k: Knowledge) -> list[float]:
        """Version 1's inputs, then the rain before the forecast issued on ``issue``."""
        rain = [
            math.log1p(self._rain.rain(beach, issue, start, end, hindsight_ok=self._hindsight_ok))
            for start, end in RAIN_WINDOWS
        ]
        return [*model.features(beach, issue, target, k), *rain]


def variant(rain: Rain) -> model.Variant:
    """Engine v2 for the test bench: hindsight rain may fill old training years, never scored forecasts."""
    return model.Variant(NAME, VERSION, Featurizer(rain, hindsight_ok=True), Featurizer(rain, hindsight_ok=False))
