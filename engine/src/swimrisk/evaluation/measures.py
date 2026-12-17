"""The measures in docs/EVALUATION.md, section 5, in plain Python so each line can be checked by hand.

Every function takes chances (0 to 1) and outcomes (True = unsafe) for the same beach-days, in the same order.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Hashable, Sequence

from pydantic import BaseModel, ConfigDict


class Scores(BaseModel):
    """One forecaster's scores on one set of beach-days."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    n: int
    unsafe: int
    warnings: int
    misses: int
    false_alarms: int
    penalty: float
    sensitivity: float | None
    specificity: float | None
    brier: float
    roc_auc: float | None
    pr_auc: float | None
    calibration_error: float


def _check(p: Sequence[float], y: Sequence[bool]) -> None:
    if len(p) != len(y) or not p:
        raise ValueError("chances and outcomes must be non-empty and the same length")
    if any(not 0 <= x <= 1 or math.isnan(x) for x in p):
        raise ValueError("chances must be between 0 and 1")


def penalty(p: Sequence[float], y: Sequence[bool], warn_at: float, miss_cost: float) -> float:
    """(miss_cost x missed unsafe days + false alarms) / beach-days, warning when the chance is ``warn_at`` or more."""
    _check(p, y)
    misses = sum(1 for pi, yi in zip(p, y, strict=True) if yi and pi < warn_at)
    false = sum(1 for pi, yi in zip(p, y, strict=True) if not yi and pi >= warn_at)
    return (miss_cost * misses + false) / len(p)


def roc_auc(p: Sequence[float], y: Sequence[bool]) -> float | None:
    """Chance that a random unsafe day got a higher chance than a random safe day (ties count half)."""
    _check(p, y)
    pos = sum(y)
    neg = len(y) - pos
    if pos == 0 or neg == 0:
        return None
    order = sorted(range(len(p)), key=lambda i: p[i])
    ranks = [0.0] * len(p)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and p[order[j + 1]] == p[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    rank_sum = sum(r for r, yi in zip(ranks, y, strict=True) if yi)
    return (rank_sum - pos * (pos + 1) / 2) / (pos * neg)


def pr_auc(p: Sequence[float], y: Sequence[bool]) -> float | None:
    """Average precision: how cleanly the unsafe days sit at the top when days are ranked by chance."""
    _check(p, y)
    pos = sum(y)
    if pos == 0:
        return None
    # Group equal chances so that ties do not depend on input order.
    groups: dict[float, list[int]] = {}
    for pi, yi in zip(p, y, strict=True):
        groups.setdefault(pi, [0, 0])
        groups[pi][0 if yi else 1] += 1
    tp = fp = 0
    total = 0.0
    for chance in sorted(groups, reverse=True):
        hit, miss = groups[chance]
        tp += hit
        fp += miss
        total += hit * tp / (tp + fp)
    return total / pos


def calibration_error(p: Sequence[float], y: Sequence[bool], bins: int = 10) -> float:
    """Expected calibration error over equal-count bins: the average gap between the chance given and what happened."""
    _check(p, y)
    order = sorted(range(len(p)), key=lambda i: p[i])
    total = 0.0
    for b in range(bins):
        members = order[b * len(order) // bins : (b + 1) * len(order) // bins]
        if members:
            given = sum(p[i] for i in members) / len(members)
            seen = sum(1 for i in members if y[i]) / len(members)
            total += len(members) * abs(given - seen)
    return total / len(p)


def reliability(p: Sequence[float], y: Sequence[bool], bins: int = 10) -> list[tuple[int, float, float]]:
    """(beach-days, average chance given, share that was unsafe) per equal-count bin."""
    _check(p, y)
    order = sorted(range(len(p)), key=lambda i: p[i])
    rows = []
    for b in range(bins):
        members = order[b * len(order) // bins : (b + 1) * len(order) // bins]
        if members:
            rows.append(
                (
                    len(members),
                    sum(p[i] for i in members) / len(members),
                    sum(1 for i in members if y[i]) / len(members),
                )
            )
    return rows


def score(p: Sequence[float], y: Sequence[bool], warn_at: float, miss_cost: float) -> Scores:
    """Every measure at once."""
    _check(p, y)
    unsafe = sum(y)
    warn = [pi >= warn_at for pi in p]
    misses = sum(1 for w, yi in zip(warn, y, strict=True) if yi and not w)
    false = sum(1 for w, yi in zip(warn, y, strict=True) if w and not yi)
    safe = len(y) - unsafe
    return Scores(
        n=len(y),
        unsafe=unsafe,
        warnings=sum(warn),
        misses=misses,
        false_alarms=false,
        penalty=(miss_cost * misses + false) / len(y),
        sensitivity=(unsafe - misses) / unsafe if unsafe else None,
        specificity=(safe - false) / safe if safe else None,
        brier=sum((pi - yi) ** 2 for pi, yi in zip(p, y, strict=True)) / len(y),
        roc_auc=roc_auc(p, y),
        pr_auc=pr_auc(p, y),
        calibration_error=calibration_error(p, y),
    )


def block_bootstrap(
    blocks: Sequence[Hashable],
    statistic: Callable[[list[int]], dict[str, float]],
    rounds: int,
    seed: int,
) -> dict[str, tuple[float, float]]:
    """95% ranges for each value ``statistic`` returns, resampling whole blocks (weeks) with replacement.

    ``blocks`` names the block of each row; ``statistic`` receives row indices (with repeats) and returns named values.
    """
    members: dict[Hashable, list[int]] = {}
    for i, block in enumerate(blocks):
        members.setdefault(block, []).append(i)
    keys = list(members)
    rng = random.Random(seed)  # noqa: S311 (resampling, not security)
    draws: dict[str, list[float]] = {}
    for _ in range(rounds):
        rows = [i for _ in keys for i in members[rng.choice(keys)]]
        for name, value in statistic(rows).items():
            draws.setdefault(name, []).append(value)
    return {name: _range(values) for name, values in draws.items()}


def _range(values: list[float]) -> tuple[float, float]:
    ordered = sorted(values)
    lo = ordered[max(0, math.floor(0.025 * len(ordered)))]
    hi = ordered[min(len(ordered) - 1, math.ceil(0.975 * len(ordered)) - 1)]
    return lo, hi
