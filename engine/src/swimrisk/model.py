"""Engine version 1: a small logistic model on what the lab results already tell us.

Plain words: for each beach and day it combines the beach's recent and long-run record, its last result (how high, how
long ago), how dirty the whole coast has been lately, and the time of year, into one chance of unsafe water. The weights
are learned only from results that were public before the period being forecast (docs/EVALUATION.md, section 2).

Weather, river and sea inputs are left out of version 1 on purpose: the forecast-time weather history is still being
downloaded, and earlier tests found rain alone added little at the central beaches (docs/HANDOVER.md). They come in
version 2, which must beat this one on the test bench to replace it.

Pure Python (no NumPy): the model has 10 numbers and trains on a few thousand rows.
"""

from __future__ import annotations

import datetime as dt
import math
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict

from swimrisk.evaluation.bench import BeachDay, Fold, Forecast, Knowledge

VERSION = "1"
NAME = f"Engine v{VERSION}"
RECENT_DAYS = 730
COAST_RECENT_DAYS = 90
PRETEND = 4
RIDGE = 1.0
FIRST_TRAINING_DAY = dt.date(2009, 1, 1)

FEATURES = (
    "beach record, last 2 years",
    "beach record, all years",
    "last result (log10 count)",
    "last result unsafe",
    "no earlier result",
    "coast, last 90 days",
    "days since last result",
    "season (sine)",
    "season (cosine)",
)


_LAST_UNSAFE = FEATURES.index("last result unsafe")

Featurize = Callable[[str, dt.date, dt.date, Knowledge], list[float]]
"""(beach, issue day, target day, knowledge) -> inputs. Later versions keep version 1's inputs first."""


def _logit(p: float) -> float:
    p = min(max(p, 1e-4), 1 - 1e-4)
    return math.log(p / (1 - p))


def _sigmoid(z: float) -> float:
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    e = math.exp(z)
    return e / (1 + e)


def features(beach: str, issue: dt.date, target: dt.date, k: Knowledge) -> list[float]:
    """The inputs for ``beach`` on ``target``, using only results published before ``issue``."""
    known = k.known(beach, issue)
    coast_bad, coast_all = k.known_everywhere(issue, issue - dt.timedelta(days=RECENT_DAYS))
    coast = (coast_bad + 1) / (coast_all + 6)
    recent_bad, recent_all = k.known_everywhere(issue, issue - dt.timedelta(days=COAST_RECENT_DAYS))
    coast_recent = (recent_bad + PRETEND * coast) / (recent_all + PRETEND)
    own_recent = [u for d, u in known if d >= issue - dt.timedelta(days=RECENT_DAYS)]
    record_recent = (sum(own_recent) + PRETEND * coast) / (len(own_recent) + PRETEND)
    record_all = (sum(u for _, u in known) + PRETEND * coast) / (len(known) + PRETEND)
    if known:
        last_day, last_unsafe = known[-1]
        level = k.level(beach, last_day)
        last_level = level if level is not None else 2.0
        gap = (target - last_day).days
        none = 0.0
    else:
        last_unsafe, last_level, gap, none = False, 2.0, 365, 1.0
    angle = 2 * math.pi * target.timetuple().tm_yday / 365.25
    return [
        _logit(record_recent),
        _logit(record_all),
        last_level,
        float(last_unsafe),
        none,
        _logit(coast_recent),
        math.log1p(min(gap, 365)),
        math.sin(angle),
        math.cos(angle),
    ]


class Model(BaseModel):
    """Fitted weights, with the scaling of each input."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    version: str = VERSION
    trained_before: dt.date
    lead: int
    rows: int
    unsafe: int
    mean: tuple[float, ...]
    scale: tuple[float, ...]
    weights: tuple[float, ...]  # intercept first

    def chance(self, x: Sequence[float], floor: float = 0.0) -> float:
        """The chance of unsafe water for one row of inputs.

        Safety rule: after an unsafe last result the chance is never below ``floor`` (the warning line), so the site
        never calls a beach lower risk while its latest published test is unsafe. Scored on the test bench (L45).
        """
        if x[_LAST_UNSAFE] and floor:
            return max(floor, self._raw(x))
        return self._raw(x)

    def _raw(self, x: Sequence[float]) -> float:
        z = self.weights[0] + sum(
            w * (xi - m) / s for w, xi, m, s in zip(self.weights[1:], x, self.mean, self.scale, strict=True)
        )
        return _sigmoid(z)


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Solve a x = b by Gaussian elimination with partial pivoting (a is small and well conditioned by the ridge)."""
    n = len(b)
    m = [[*row, b[i]] for i, row in enumerate(a)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(m[r][col]))
        m[col], m[pivot] = m[pivot], m[col]
        for r in range(col + 1, n):
            f = m[r][col] / m[col][col]
            for c in range(col, n + 1):
                m[r][c] -= f * m[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (m[r][n] - sum(m[r][c] * x[c] for c in range(r + 1, n))) / m[r][r]
    return x


def fit_logistic(xs: Sequence[Sequence[float]], ys: Sequence[bool], ridge: float = RIDGE) -> list[float]:
    """Ridge-penalised logistic regression by Newton steps: [intercept, weights...]; the intercept is not penalised."""
    rows = [[1.0, *x] for x in xs]
    n = len(rows[0])
    w = [0.0] * n
    for _ in range(50):
        grad = [0.0] * n
        hess = [[0.0] * n for _ in range(n)]
        for x, y in zip(rows, ys, strict=True):
            p = _sigmoid(sum(wi * xi for wi, xi in zip(w, x, strict=True)))
            err = float(y) - p
            v = p * (1 - p)
            for i in range(n):
                grad[i] += err * x[i]
                xv = x[i] * v
                for j in range(i, n):
                    hess[i][j] += xv * x[j]
        for i in range(n):
            for j in range(i):
                hess[i][j] = hess[j][i]
        for i in range(1, n):
            grad[i] -= ridge * w[i]
            hess[i][i] += ridge
        step = _solve(hess, grad)
        w = [wi + si for wi, si in zip(w, step, strict=True)]
        if max(abs(s) for s in step) < 1e-8:
            break
    return w


def train(
    days: Iterable[BeachDay],
    k: Knowledge,
    before: dt.date,
    lead: int,
    featurize: Featurize = features,
    version: str = VERSION,
) -> Model:
    """Fit on every result published before ``before``, each seen as it would have been ``lead`` days ahead."""
    rows = [d for d in days if d.public_by < before and d.day >= FIRST_TRAINING_DAY]
    if not rows or all(d.unsafe for d in rows) or not any(d.unsafe for d in rows):
        raise ValueError("training needs both safe and unsafe results")
    xs = [featurize(d.beach_id, d.day - dt.timedelta(days=lead), d.day, k) for d in rows]
    cols = list(zip(*xs, strict=True))
    mean = [sum(c) / len(c) for c in cols]
    scale = [max(math.sqrt(sum((v - m) ** 2 for v in c) / len(c)), 1e-9) for c, m in zip(cols, mean, strict=True)]
    scaled = [[(v - m) / s for v, m, s in zip(x, mean, scale, strict=True)] for x in xs]
    return Model(
        version=version,
        trained_before=before,
        lead=lead,
        rows=len(rows),
        unsafe=sum(d.unsafe for d in rows),
        mean=tuple(mean),
        scale=tuple(scale),
        weights=tuple(fit_logistic(scaled, [d.unsafe for d in rows])),
    )


@dataclass(frozen=True)
class Variant:
    """An engine version for the test bench.

    ``train_features`` may use hindsight inputs to fill years the forecast-time record does not cover;
    ``score_features`` must use only what was known at the forecast time (docs/EVALUATION.md, section 2).
    """

    name: str
    version: str
    train_features: Featurize
    score_features: Featurize


V1 = Variant(NAME, VERSION, features, features)


def walk_forward(
    days: list[BeachDay],
    k: Knowledge,
    fold_list: Sequence[Fold],
    leads: Iterable[int],
    floor: float,
    variant: Variant | None = None,
) -> list[Forecast]:
    """Score the engine like the yardsticks: retrained at the start of every half-year on earlier results only."""
    v = variant or V1
    out: list[Forecast] = []
    leads = list(leads)
    for fold in fold_list:
        scored = [d for d in days if fold.start <= d.day <= fold.end]
        for lead in leads:
            model = train(days, k, fold.start, lead, v.train_features, v.version)
            for d in scored:
                x = v.score_features(d.beach_id, d.day - dt.timedelta(days=lead), d.day, k)
                out.append(
                    Forecast(
                        forecaster=v.name,
                        lead=lead,
                        fold=fold.name,
                        beach_id=d.beach_id,
                        day=d.day,
                        chance=model.chance(x, floor),
                        unsafe=d.unsafe,
                    )
                )
    return out
