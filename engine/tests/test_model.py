"""Engine v1: the logistic fit, the inputs, and that training never sees the future."""

import datetime as dt

import pytest

from swimrisk import model
from swimrisk.evaluation import bench

D = dt.date


def _day(beach, day, unsafe, level=2.0):
    return bench.BeachDay(beach_id=beach, day=day, unsafe=unsafe, public_by=day + dt.timedelta(days=3), level=level)


def _history():
    days = []
    for week in range(150):
        day = D(2022, 1, 3) + dt.timedelta(weeks=week)
        days.append(_day("dirty", day, week % 3 != 0, 3.0))
        days.append(_day("clean", day, week % 10 == 0, 1.0))
    return days


def test_solve():
    assert model._solve([[2.0, 1.0], [1.0, 3.0]], [3.0, 5.0]) == pytest.approx([0.8, 1.4])


def test_fit_logistic_finds_the_direction():
    xs = [[-1.0], [-0.5], [0.5], [1.0], [-1.0], [1.0]]
    ys = [False, False, True, True, True, False]
    w = model.fit_logistic(xs, ys, ridge=0.1)
    assert w[1] > 0


def test_features_use_only_what_was_public():
    days = [_day("a", D(2024, 1, 1), True, 3.5)]
    k = bench.Knowledge(days)
    before = model.features("a", D(2024, 1, 4), D(2024, 1, 4), k)  # published that day: not yet known
    after = model.features("a", D(2024, 1, 5), D(2024, 1, 5), k)
    assert before[4] == 1.0 and before[3] == 0.0
    assert after[4] == 0.0 and after[3] == 1.0 and after[2] == 3.5
    assert len(after) == len(model.FEATURES)


def test_trained_engine_separates_dirty_and_clean_beaches():
    days = _history()
    k = bench.Knowledge(days)
    m = model.train(days, k, D(2024, 6, 1), lead=0)
    assert m.rows < len(days)  # later results were not used
    dirty = m.chance(model.features("dirty", D(2024, 6, 1), D(2024, 6, 1), k))
    clean = m.chance(model.features("clean", D(2024, 6, 1), D(2024, 6, 1), k))
    assert dirty > 0.4 > clean


def test_training_needs_both_outcomes():
    days = [_day("a", D(2024, 1, d), False) for d in (1, 8)]
    with pytest.raises(ValueError, match="both"):
        model.train(days, bench.Knowledge(days), D(2025, 1, 1), 0)


def test_walk_forward_scores_each_fold():
    days = _history()
    out = model.walk_forward(days, bench.Knowledge(days), bench.folds(D(2024, 12, 31), D(2024, 4, 1)), [0, 2], 0.2)
    assert {f.forecaster for f in out} == {model.NAME}
    assert {f.lead for f in out} == {0, 2}
    assert all(0 < f.chance < 1 for f in out)


def test_floor_after_an_unsafe_last_result():
    days = _history()
    k = bench.Knowledge(days)
    m = model.train(days, k, D(2024, 6, 1), lead=0)
    x = model.features("clean", D(2024, 6, 1), D(2024, 6, 1), k)
    assert m.chance(x, 0.9) == m.chance(x) < 0.9  # last clean result was safe: no floor
    x[model._LAST_UNSAFE] = 1.0
    assert m.chance(x, 0.9) == 0.9
