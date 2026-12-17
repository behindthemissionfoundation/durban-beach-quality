"""The test bench: hand-checked measures, the no-peeking rule, folds and the report."""

import datetime as dt
from collections import Counter

import pytest
from hypothesis import given
from hypothesis import strategies as st
from typer.testing import CliRunner

from swimrisk import cli
from swimrisk.beaches import register
from swimrisk.domain import Indicator, Measurement
from swimrisk.evaluation import bench, cwqm, measures, report
from swimrisk.results import Copy, merge

D = dt.date


# --- measures ---------------------------------------------------------------------------------------------------


def test_penalty_counts_misses_five_times():
    p = [0.0, 0.5, 0.2, 0.1]
    y = [True, False, True, False]
    # warn at 1/6: day 1 missed (5), day 2 false alarm (1), day 3 caught, day 4 quiet.
    assert measures.penalty(p, y, 1 / 6, 5) == pytest.approx(6 / 4)


def test_roc_auc_by_hand():
    assert measures.roc_auc([0.9, 0.8, 0.3, 0.1], [True, False, True, False]) == pytest.approx(0.75)
    assert measures.roc_auc([0.5, 0.5], [True, False]) == pytest.approx(0.5)  # a tie counts half
    assert measures.roc_auc([0.5, 0.2], [True, True]) is None


def test_pr_auc_by_hand():
    # Ranked: unsafe, safe, unsafe, safe -> precision 1 at the first hit, 2/3 at the second.
    assert measures.pr_auc([0.9, 0.8, 0.3, 0.1], [True, False, True, False]) == pytest.approx((1 + 2 / 3) / 2)
    assert measures.pr_auc([0.4, 0.4], [False, False]) is None
    # Ties do not depend on the order of the input.
    assert measures.pr_auc([0.5, 0.5, 0.1], [True, False, False]) == measures.pr_auc(
        [0.5, 0.5, 0.1], [False, True, False]
    )


def test_calibration_and_reliability():
    p = [0.0] * 5 + [1.0] * 5
    y = [False] * 5 + [True] * 5
    assert measures.calibration_error(p, y, bins=2) == 0
    assert measures.reliability(p, y, bins=2) == [(5, 0.0, 0.0), (5, 1.0, 1.0)]
    assert measures.calibration_error([0.5] * 4, [True, False, False, False], bins=1) == pytest.approx(0.25)


def test_score_collects_everything():
    s = measures.score([0.0, 0.5, 0.2, 0.1], [True, False, True, False], 1 / 6, 5)
    assert (s.n, s.unsafe, s.warnings, s.misses, s.false_alarms) == (4, 2, 2, 1, 1)
    assert s.sensitivity == 0.5 and s.specificity == 0.5
    assert s.brier == pytest.approx((1 + 0.25 + 0.64 + 0.01) / 4)
    nobody_unsafe = measures.score([0.1], [False], 0.5, 5)
    assert nobody_unsafe.sensitivity is None and nobody_unsafe.roc_auc is None


@pytest.mark.parametrize(("p", "y"), [([], []), ([0.1], [True, False]), ([1.5], [True]), ([float("nan")], [True])])
def test_bad_input_is_refused(p, y):
    with pytest.raises(ValueError, match="chances"):
        measures.score(p, y, 0.5, 5)


def test_block_bootstrap_is_repeatable_and_resamples_whole_blocks():
    values = [1.0, 1.0, 0.0, 0.0]

    def mean(rows):
        return {"mean": sum(values[i] for i in rows) / len(rows)}

    a = measures.block_bootstrap(["w1", "w1", "w2", "w2"], mean, 200, seed=7)
    assert a == measures.block_bootstrap(["w1", "w1", "w2", "w2"], mean, 200, seed=7)
    lo, hi = a["mean"]
    assert (lo, hi) == (0.0, 1.0)  # each week is all-or-nothing, so both extremes occur


@given(st.lists(st.tuples(st.floats(0, 1), st.booleans()), min_size=1, max_size=40))
def test_measures_stay_in_range(rows):
    p = [r[0] for r in rows]
    y = [r[1] for r in rows]
    s = measures.score(p, y, 1 / 6, 5)
    assert 0 <= s.brier <= 1 and 0 <= s.calibration_error <= 1 and 0 <= s.penalty <= 5
    for v in (s.roc_auc, s.pr_auc):
        assert v is None or 0 <= v <= 1


# --- bench ------------------------------------------------------------------------------------------------------


def _day(beach, day, unsafe, public_by=None):
    return bench.BeachDay(beach_id=beach, day=day, unsafe=unsafe, public_by=public_by or day + dt.timedelta(days=3))


def test_targets_keep_city_ecoli_and_leave_out_undecidable_limits():
    def copy(lab, indicator, printed):
        return Copy(
            lab=lab,
            beach_id="north",
            indicator=indicator,
            sample_date=D(2024, 1, 1),
            measurement=Measurement.parse(printed),
            printed=printed,
            public_by=D(2024, 1, 3),
            where="x",
        )

    results = merge(
        [
            copy("city", Indicator.ECOLI, "600"),
            copy("talbot", Indicator.ECOLI, "900"),
            copy("city", Indicator.ENTEROCOCCI, "900"),
        ]
    ) + merge([copy("city", Indicator.ECOLI, ">200").model_copy(update={"beach_id": "south"})])
    days, left = bench.targets(results, 500)
    assert [(d.beach_id, d.unsafe) for d in days] == [("north", True)]
    assert sum(left.values()) == 1


def test_folds_are_half_years():
    names = [(f.name, f.start, f.end) for f in bench.folds(D(2024, 4, 10), D(2023, 4, 1))]
    assert names == [
        ("2023 winter", D(2023, 4, 1), D(2023, 9, 30)),
        ("2023/24 summer", D(2023, 10, 1), D(2024, 3, 31)),
        ("2024 winter", D(2024, 4, 1), D(2024, 4, 10)),
    ]


def test_no_peeking_a_result_public_on_the_issue_day_is_not_used():
    days = [_day("a", D(2024, 1, 1), True, public_by=D(2024, 1, 10))]
    k = bench.Knowledge(days)
    assert k.known("a", D(2024, 1, 10)) == []  # published that very day: not yet known
    assert k.known("a", D(2024, 1, 11)) == [(D(2024, 1, 1), True)]
    fit = bench.Persistence(after_unsafe=0.9, after_safe=0.1, base=0.3)
    assert bench.same_as_last_time("a", D(2024, 1, 10), k, fit) == 0.3
    assert bench.same_as_last_time("a", D(2024, 1, 11), k, fit) == 0.9


def test_status_is_known_only_after_it_was_published():
    k = bench.Knowledge([], [("a", D(2024, 1, 5), "closed"), ("a", D(2024, 1, 9), "OPEN")])
    fit = bench.Persistence(after_unsafe=0.9, after_safe=0.1, base=0.3)
    assert bench.city_status("a", D(2024, 1, 5), k, fit) is None
    assert bench.city_status("a", D(2024, 1, 6), k, fit) == 1.0
    assert bench.city_status("a", D(2024, 1, 10), k, fit) == 0.0


def test_persistence_is_fitted_only_on_what_was_public_before():
    days = [
        _day("a", D(2024, 1, 1), True),
        _day("a", D(2024, 1, 8), True),
        _day("a", D(2024, 1, 15), False),
        _day("a", D(2024, 1, 22), True),  # public 25 Jan: after the cut
    ]
    fit = bench.fit_persistence(days, D(2024, 1, 20))
    # Pairs: unsafe->unsafe, unsafe->safe. After unsafe: (1+1)/(2+2); after safe: no pairs, (0+1)/(0+2).
    assert fit.after_unsafe == pytest.approx(0.5)
    assert fit.after_safe == pytest.approx(0.5)
    assert fit.base == pytest.approx((2 + 1) / (3 + 2))


def test_track_record_pulls_toward_the_coast():
    days = [_day("a", D(2024, 1, d), True) for d in (1, 8)] + [_day("b", D(2024, 1, d), False) for d in (1, 8)]
    k = bench.Knowledge(days)
    fit = bench.Persistence(after_unsafe=0.9, after_safe=0.1, base=0.3)
    # a: 2 of 2 unsafe; coast 2 of 4 -> (2 + 4 * 0.5) / (2 + 4)
    assert bench.track_record("a", D(2024, 2, 1), k, fit) == pytest.approx(4 / 6)
    # Nothing known anywhere: the trained base rate.
    assert bench.track_record("a", D(2023, 1, 1), k, fit) == pytest.approx(0.3)


def test_run_walks_forward_and_skips_what_cannot_be_said():
    days = [_day("a", D(2023, 1, 1), False), _day("a", D(2023, 5, 1), True), _day("a", D(2023, 10, 2), False)]
    fold_list = bench.folds(D(2023, 12, 31), D(2023, 4, 1))
    out = bench.run(days, bench.Knowledge(days), fold_list, leads=[0, 3])
    scored = {(f.forecaster, f.lead, f.day) for f in out}
    assert ("Always safe", 3, D(2023, 5, 1)) in scored
    assert not any(f.forecaster == "City open/closed status" for f in out)  # no statuses published
    assert {f.day for f in out} == {D(2023, 5, 1), D(2023, 10, 2)}  # the January day is training only
    assert {f.fold for f in out} == {"2023 winter", "2023/24 summer"}


def test_soon_after_another():
    days = [_day("a", D(2024, 1, 1), True), _day("a", D(2024, 1, 4), False), _day("a", D(2024, 1, 20), False)]
    assert bench.soon_after_another(days) == {("a", D(2024, 1, 4))}


def test_statuses_from_copies():
    c = Copy(
        lab="city",
        beach_id="a",
        indicator=Indicator.ECOLI,
        sample_date=D(2024, 1, 1),
        measurement=Measurement.parse("10"),
        printed="10",
        public_by=D(2024, 1, 3),
        where="x",
        status="CLOSED",
    )
    assert bench.statuses_from([c, c.model_copy(update={"status": None})]) == [("a", D(2024, 1, 3), "CLOSED")]


# --- report and command ----------------------------------------------------------------------------------------


def _small_bench():
    days = []
    for week in range(60):
        day = D(2023, 1, 2) + dt.timedelta(weeks=week)
        for beach, every in (("a", 3), ("b", 7)):
            days.append(_day(beach, day, week % every == 0))
    statuses = [(d.beach_id, d.public_by, "CLOSED" if d.unsafe else "OPEN") for d in days if d.beach_id == "a"]
    fold_list = bench.folds(D(2024, 2, 20), D(2023, 4, 1))
    forecasts = bench.run(days, bench.Knowledge(days, statuses), fold_list, [0, 1])
    return days, fold_list, forecasts


def test_report_has_every_section():
    days, fold_list, forecasts = _small_bench()
    text = report.write(
        forecasts,
        days,
        Counter({"limit '>200'": 2}),
        fold_list,
        bench.soon_after_another(days),
        report.Setup(
            warn_at=1 / 6,
            miss_cost=5,
            threshold=500,
            rounds=50,
            seed=1,
            leads=(0, 1),
            beach_names={"a": "Alpha"},
            today=D(2024, 3, 1),
        ),
    )
    for heading in (
        "## Lead 0 (today)",
        "## Lead 1 (1 day ahead)",
        "## Sampling-bias check",
        "## Per beach",
        "## Reliability",
        "## Per period",
    ):
        assert heading in text
    assert "| Alpha |" in text and "| b |" in text
    assert "(subset)" in text  # city status covers only beach a
    assert "2 x limit '>200'" in text


def test_evaluate_command(tmp_path, monkeypatch):
    days, _, _ = _small_bench()
    monkeypatch.setattr(cli, "gather", lambda *_: ([], Counter()))
    monkeypatch.setattr(cli.bench, "targets", lambda *_: (days, Counter()))
    out = tmp_path / "y.md"
    r = CliRunner().invoke(
        cli.app,
        [
            "evaluate",
            "run",
            "--out",
            str(out),
            "--site-summary",
            str(tmp_path / "a.json"),
            "--until",
            "2024-02-20",
            "--rounds",
            "20",
        ],
    )
    assert r.exit_code == 0, r.output
    assert "## Lead 3 (3 days ahead)" in out.read_text()


def test_cwqm_replay(tmp_path):
    f = tmp_path / "r.csv"
    f.write_text(
        "sample_date,beach,version,samples_used,at_sample_hour,at_noon,day_max\n"
        "2024-01-01,North,lagged,0,600,1,1\n2024-01-01,North,none,0,1,1,1\n2024-01-08,North,lagged,0,20,1,1\n"
    )
    est = cwqm.load([f], register())
    north = register().resolve("North")
    assert est == {(north, D(2024, 1, 1)): 600.0, (north, D(2024, 1, 8)): 20.0}
    days = [_day(north, D(2024, 1, 1), True), _day(north, D(2024, 1, 8), True), _day(north, D(2024, 1, 15), False)]
    out = cwqm.forecasts(est, days, bench.folds(D(2024, 2, 1), D(2023, 10, 1)), 500)
    assert [(f.day, f.chance) for f in out] == [(D(2024, 1, 1), 1.0), (D(2024, 1, 8), 0.0)]
