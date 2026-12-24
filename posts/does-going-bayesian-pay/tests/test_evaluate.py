"""Decision costs, the corrected interval and the calibration measures."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.special import expit, logit
from scipy.stats import t as student

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from bayespay import evaluate as E  # noqa: E402


@pytest.mark.parametrize("costly", ["short", "over"])
@pytest.mark.parametrize("ratio", [3, 10, 30])
def test_best_quantile_is_the_cheapest_action(costly, ratio):
    y = np.random.default_rng(0).gamma(3, 10, 40_000)

    def cost(action):
        hurt, mild = E.numeric_mistakes(action, y, costly)
        return (ratio * hurt + mild).mean()

    best = cost(np.quantile(y, E.best_quantile(costly, ratio)))
    assert (
        best <= min(cost(a) for a in np.quantile(y, np.linspace(0.01, 0.99, 99))) + 1e-9
    )
    assert best < cost(y.mean())


def test_costly_side_is_the_one_the_story_names():
    # reserving 10 when 12 is needed leaves us 2 short; quoting 12 for 10 is 2 over
    assert E.numeric_mistakes(np.array([10.0]), np.array([12.0]), "short")[0] == 2
    assert E.numeric_mistakes(np.array([12.0]), np.array([10.0]), "over")[0] == 2


def test_binary_threshold_is_the_cheapest_for_honest_chances():
    rng = np.random.default_rng(1)
    p = rng.beta(0.5, 0.5, 200_000)
    y = (rng.random(len(p)) < p).astype(float)
    cost = {}
    for t in np.linspace(0.01, 0.6, 60):
        hurt, mild = E.binary_mistakes(p, y, t)
        cost[t] = (10 * hurt + mild).mean()
    hurt, mild = E.binary_mistakes(p, y, 1 / 11)
    assert (10 * hurt + mild).mean() < min(cost.values()) * 1.01


def test_tuned_threshold_matches_brute_force():
    rng = np.random.default_rng(2)
    for _ in range(200):
        n = rng.integers(5, 40)
        p = np.round(rng.random(n), 1)  # many ties
        y = (rng.random(n) < p).astype(float)
        if y.min() == y.max():
            continue
        t = E.tuned_threshold(p, y, 10)
        cost = {}
        for c in np.linspace(-0.05, 1.05, 111):
            hurt, mild = E.binary_mistakes(p, y, c)
            cost[c] = (10 * hurt + mild).sum()
        hurt, mild = E.binary_mistakes(p, y, t)
        assert (10 * hurt + mild).sum() == min(cost.values())


def test_paired_interval_formula():
    d = np.random.default_rng(3).normal(0.3, 1, 50)
    mean, lo, hi = E.paired(d)
    half = student.ppf(0.975, 49) * np.sqrt((1 / 50 + 1 / 4) * d.var(ddof=1))
    np.testing.assert_allclose(
        [mean, lo, hi], [d.mean(), d.mean() - half, d.mean() + half]
    )


def test_verdict_reads_smaller_as_better():
    assert E.verdict(-3, -1) == "win"
    assert E.verdict(1, 3) == "loss"
    assert E.verdict(-1, 1) == "tie"


def test_calibration_measures_on_known_forecasts():
    rng = np.random.default_rng(4)
    truth = expit(rng.normal(0, 1.5, 100_000))
    y = (rng.random(len(truth)) < truth).astype(float)
    assert abs(E.calibration_slope(truth, y) - 1) < 0.03
    assert E.calibration_error(truth, y) < 0.01
    # log-odds doubled: overconfident, so the slope halves
    loud = expit(2 * logit(truth))
    assert abs(E.calibration_slope(loud, y) - 0.5) < 0.02
    assert E.calibration_error(loud, y) > 0.05
