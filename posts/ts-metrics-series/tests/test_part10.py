"""Part 10's stress test: the faults it plants and the alarm it counts."""

import numpy as np
import pytest
from scipy import special, stats
from ts_metrics_eval import metrics as M
from ts_metrics_eval import synth
from ts_metrics_eval.experiments import part10 as P
from ts_metrics_eval.seeds import rng


@pytest.fixture(scope="module")
def sd():
    return P.spread()


@pytest.fixture(scope="module")
def shocks():
    return rng("test-part10", "shocks").standard_normal((300, P.TEST))


def test_the_series_is_calm_then_loud_with_a_jump_of_four_calm_sds(sd):
    assert sd.shape == (P.TEST,)
    np.testing.assert_allclose(sd[: P.LOUD_AT], P.NOISE * 100.0)
    np.testing.assert_allclose(sd[P.LOUD_AT :], P.LOUD * P.NOISE * 100.0)
    # The jump is in the signal, at its hour of the test, and nowhere else.
    with_jump = synth.signal_of(P.spec())[P.HISTORY :]
    without = synth.signal_of(P.spec(jump=0.0))[P.HISTORY :]
    np.testing.assert_allclose((with_jump - without)[: P.JUMP_AT], 0.0, atol=1e-9)
    np.testing.assert_allclose(
        (with_jump - without)[P.JUMP_AT :], P.JUMP * sd[0], atol=1e-9
    )


def test_the_parts_of_the_test_do_not_overlap_and_leave_nothing_out():
    where = P.regimes()
    assert list(where) == list(P.REGIMES)
    assert where["whole"].all()
    together = where["calm"].astype(int) + where["after"] + where["loud"]
    np.testing.assert_array_equal(together, 1)
    assert where["after"].sum() == P.AFTER
    assert where["after"][P.JUMP_AT] and not where["after"][P.JUMP_AT - 1]
    assert where["loud"].sum() == P.TEST - P.LOUD_AT


def test_one_spread_holds_the_promised_share_of_the_whole_test(sd):
    c = P.one_spread(sd)
    assert sd.min() < c < sd.max()
    z = special.ndtri(0.5 + P.LEVEL / 2)
    held = (
        2 * stats.norm.cdf(z * c / sd) - 1
    )  # chance that each hour's outcome is inside
    assert held.mean() == pytest.approx(P.LEVEL, abs=1e-9)
    # Right on the whole, and wrong in both parts.
    assert held[0] > P.LEVEL + 0.1 and held[-1] < P.LEVEL - 0.1
    # With one noise level there is nothing to get wrong.
    assert P.one_spread(np.full(50, 2.5)) == pytest.approx(2.5)


def test_one_spread_in_a_draw(sd, shocks):
    err = sd * shocks
    half = special.ndtri(0.5 + P.LEVEL / 2) * P.one_spread(sd)
    inside = np.abs(err) <= half
    assert inside.mean() == pytest.approx(P.LEVEL, abs=0.01)
    assert inside[:, : P.LOUD_AT].mean() > 0.93
    assert inside[:, P.LOUD_AT :].mean() < 0.53


def test_each_fault_changes_what_it_says_and_nothing_else(sd):
    x = rng("test-part10", "input").standard_normal((4, P.TEST))

    shift, width = P.damage("shift", 0.2, sd, x)
    np.testing.assert_allclose(shift, 0.2 * sd)
    assert width is sd

    for fault, size in (("narrow", 0.8), ("wide", 1.25)):
        shift, width = P.damage(fault, size, sd, x)
        assert shift == 0.0
        np.testing.assert_allclose(width, size * sd)

    shift, width = P.damage("one", 3.0, sd, x)
    assert shift == 0.0
    np.testing.assert_allclose(width, P.one_spread(sd))
    assert width.shape == sd.shape

    shift, width = P.damage("input", 0.3, sd, x)
    np.testing.assert_allclose(shift, 0.3 * sd * x)
    assert width is sd

    with pytest.raises(ValueError, match="unknown fault"):
        P.damage("other", 1.0, sd, x)


def test_the_late_forecast_misses_the_jump_and_learns_a_share_each_hour(sd):
    shift, width = P.damage("late", 4.0, sd, np.zeros((1, P.TEST)))
    assert width is sd
    np.testing.assert_array_equal(shift[: P.JUMP_AT], 0.0)
    # At the hour of the jump it is the whole jump too low.
    assert shift[P.JUMP_AT] == pytest.approx(-4.0 * sd[P.JUMP_AT - 1])
    after = shift[P.JUMP_AT : P.JUMP_AT + 20]
    np.testing.assert_allclose(after[1:] / after[:-1], 1 - P.LEARN)
    # Nearly all of it is inside the part called "after the jump".
    inside = np.sum(shift[P.regimes()["after"]] ** 2)
    assert inside / np.sum(shift**2) > 1 - 1e-9


def test_every_metric_of_a_run_is_the_metric_of_the_package(sd, shocks):
    err = (sd * shocks)[:6]
    x = rng("test-part10", "scored").standard_normal((6, P.TEST))
    shift, width = P.damage("input", 0.5, sd, x)
    where = P.regimes()["loud"]
    found = P.scored(err, shift, 1.3 * width, where)
    for run in range(6):
        y, centre, spread = err[run, where], shift[run, where], 1.3 * width[where]
        lower, upper = M.gaussian_interval(centre, spread, P.LEVEL)
        expected = {
            "mae": M.mae(y, centre),
            "rmse": M.rmse(y, centre),
            "bias": abs(np.mean(centre - y)),
            "coverage": abs(M.coverage(y, lower, upper) - P.LEVEL),
            "interval": M.interval_score(y, lower, upper, 1 - P.LEVEL),
            "crps": M.crps_gaussian(y, centre, spread),
            "log": M.log_score_gaussian(y, centre, spread),
            "pit": stats.kstest(M.pit_gaussian(y, centre, spread), "uniform").statistic,
            "inside": M.coverage(y, lower, upper),
        }
        assert set(found) == set(expected)
        for name, value in expected.items():
            assert found[name][run] == pytest.approx(value, rel=1e-10), name


def test_a_fault_of_the_spread_leaves_the_point_metrics_where_they_were(sd, shocks):
    err = sd * shocks
    where = P.regimes()["whole"]
    clean = P.scored(err, 0.0, sd, where)
    for fault, size in (("narrow", 0.8), ("wide", 1.25), ("one", 3.0)):
        shift, width = P.damage(fault, size, sd, np.zeros((1, P.TEST)))
        damaged = P.scored(err, shift, width, where)
        for point in ("mae", "rmse", "bias"):
            np.testing.assert_array_equal(damaged[point], clean[point])
        # So the alarm of a point metric rings exactly as often as on clean runs.
        assert P.power(damaged["mae"], clean["mae"]) == P.power(
            clean["mae"], clean["mae"]
        )
        assert not np.array_equal(damaged["crps"], clean["crps"])


def test_power_is_the_share_beyond_the_clean_level():
    clean = np.arange(100.0)  # the level that 5% exceed is 94.05
    assert P.power(clean, clean) == pytest.approx(0.05)
    assert P.power(clean + 1000, clean) == 1.0
    assert P.power(clean - 1000, clean) == 0.0
    assert P.power(np.array([94.0, 94.1, 95.0, 0.0]), clean) == 0.5
    # A metric that takes few values rings on fewer clean runs than 5%, never more.
    few = np.repeat([0.0, 1.0, 2.0], [60, 37, 3])
    assert P.power(few, few) == pytest.approx(0.03)
    assert P.power(few, few) <= P.ALARM


def test_the_clean_forecast_raises_the_alarm_on_one_run_in_twenty(sd, shocks):
    where = P.regimes()["whole"]
    clean = P.scored(sd * shocks, 0.0, sd, where)
    for name in P.METRICS:
        assert P.power(clean[name], clean[name]) <= P.ALARM + 1e-12, name
    for name in ("mae", "rmse", "bias", "interval", "crps", "log", "pit"):
        assert P.power(clean[name], clean[name]) == pytest.approx(P.ALARM, abs=0.004)


def test_the_proper_scores_are_worse_for_every_damaged_forecast(sd):
    eps = rng("test-part10", "proper").standard_normal((1500, P.TEST))
    x = rng("test-part10", "proper-input").standard_normal((1500, P.TEST))
    where = {"whole": P.regimes()["whole"]}
    clean = P.scored_runs(eps, x, None, 0.0, sd, where)["whole"]
    for fault, setting in P.FAULTS.items():
        damaged = P.scored_runs(eps, x, fault, setting["shown"], sd, where)["whole"]
        for score in ("interval", "crps", "log"):
            assert damaged[score].mean() > clean[score].mean(), (fault, score)


def test_scoring_in_chunks_is_scoring_at_once(sd, monkeypatch):
    eps = rng("test-part10", "chunks").standard_normal((50, P.TEST))
    x = rng("test-part10", "chunks-input").standard_normal((50, P.TEST))
    where = P.regimes()
    whole = P.scored_runs(eps, x, "input", 0.3, sd, where)
    monkeypatch.setattr(P, "CHUNK", 7)
    pieces = P.scored_runs(eps, x, "input", 0.3, sd, where)
    for part in where:
        for name in whole[part]:
            np.testing.assert_allclose(
                pieces[part][name], whole[part][name], rtol=1e-12
            )
            assert pieces[part][name].shape == (50,)


def test_the_example_series_is_the_generators_own(sd):
    e = P.example()
    assert all(len(e[key]) == P.TEST for key in ("y", "centre", "half", "late"))
    series = synth.generate(P.spec(), "part10")
    # The outcome minus the clean centre is that hour's shock.
    eps = rng("synth-noise", "part10").standard_normal(P.HISTORY + P.TEST)[P.HISTORY :]
    np.testing.assert_allclose(e["y"] - e["centre"], sd * eps, atol=1e-9)
    np.testing.assert_array_equal(e["y"], series.y[P.HISTORY :])
    z = special.ndtri(0.5 + P.LEVEL / 2)
    np.testing.assert_allclose(e["half"], z * sd)
    assert e["one"] == pytest.approx(z * P.one_spread(sd))


def test_a_small_run_has_the_shape_the_page_and_the_widget_read(monkeypatch):
    monkeypatch.setattr(P, "RUNS", 400)
    monkeypatch.setattr(P, "CHUNK", 150)
    built = P.build()
    assert set(built) == {"part10", "widgets/part10"}
    page, widget = built["part10"], built["widgets/part10"]
    assert widget["metrics"] == list(P.METRICS)
    assert list(widget["faults"]) == list(P.FAULTS) == list(page["faults"])
    assert page["setup"]["parts"] == {
        "whole": 720,
        "calm": 432,
        "after": 48,
        "loud": 240,
    }
    assert page["setup"]["calm_sd"] == pytest.approx(2.0)
    assert page["setup"]["loud_sd"] == pytest.approx(6.0)
    assert page["proper"] is True
    point = [widget["metrics"].index(m) for m in ("mae", "rmse", "bias")]
    for fault, found in widget["faults"].items():
        assert len(found["sizes"]) == 7
        assert found["sizes"][found["shown"]] == page["faults"][fault]["size"]
        for part, rows in found["power"].items():
            table = np.array(rows)
            assert table.shape == (7, len(P.METRICS)), (fault, part)
            assert np.all((table >= 0) & (table <= 1))
            assert len(found["coverage"][part]) == 7
            if fault in ("narrow", "wide", "one"):
                # Exactly the share of clean runs beyond the level: 20 of 400.
                np.testing.assert_allclose(table[:, point], P.ALARM)
    # Larger faults are louder: the extreme sizes against the mildest.
    for fault, metric in (("shift", "bias"), ("narrow", "coverage"), ("wide", "pit")):
        column = np.array(widget["faults"][fault]["power"]["whole"])[
            :, widget["metrics"].index(metric)
        ]
        assert column[-1] == 1.0 and column[0] < 0.5
