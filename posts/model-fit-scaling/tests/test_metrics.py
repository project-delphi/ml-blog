"""Orientation of the scores, the decomposition identities, and agreement with scikit-learn."""

import numpy as np
import pytest
from fit_scaling import metrics
from scipy.special import expit, logit, softmax
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    roc_auc_score,
)
from sklearn.metrics import log_loss as sklearn_log_loss


@pytest.fixture
def binary(rng):
    """Outcomes with known chances, and an overconfident forecast of them."""
    truth = expit(rng.normal(0, 1.5, 4000))
    y = (rng.random(4000) < truth).astype(int)
    return truth, y, expit(2 * logit(truth) + 0.3)


@pytest.fixture
def ten(rng):
    """Outcomes with ten classes, their chances, and an overconfident forecast."""
    scores = rng.normal(0, 1.2, (3000, 10))
    truth = softmax(scores, axis=1)
    y = (rng.random(3000)[:, None] > truth.cumsum(axis=1)).sum(axis=1).clip(0, 9)
    return truth, y, softmax(1.7 * scores, axis=1)


# ---- orientation: the truth must win ----------------------------------------------------


@pytest.mark.parametrize("score", [metrics.expected_log_loss, metrics.expected_brier])
def test_no_forecast_beats_the_truth_on_average(score, binary, ten, rng):
    """A proper score is lowest, in expectation, when the forecast states the truth."""
    for truth, _, _ in (binary, ten):
        best = score(truth, truth)
        for size in (0.05, 0.3, 1.0):
            logs = np.log(
                truth if truth.ndim == 2 else np.column_stack([1 - truth, truth])
            )
            moved = softmax(logs + rng.normal(0, size, logs.shape), axis=1)
            assert score(moved if truth.ndim == 2 else moved[:, 1], truth) > best


def test_every_chance_is_its_own_best_forecast():
    """The two scores are strictly proper: the minimum sits exactly at the true chance."""
    grid = np.linspace(0.001, 0.999, 999)
    for chance in (0.1, 0.35, 0.5, 0.9):
        for score in (metrics.expected_log_loss, metrics.expected_brier):
            each = [score(np.array([f]), np.array([chance])) for f in grid]
            assert grid[int(np.argmin(each))] == pytest.approx(chance, abs=1e-9)


def test_lower_is_better_and_skill_is_the_other_way_round(binary):
    """Scores fall and skills rise as a forecast improves."""
    truth, y, loud = binary
    base = np.full(len(y), y.mean())
    good, bad = (metrics.score_classification(f, y, base) for f in (truth, loud))
    for name in ("log_loss", "brier", "ece_width", "ece_count"):
        assert good[name] < bad[name]
    for name in ("log_skill", "brier_skill"):
        assert good[name] > bad[name]
    flat = metrics.score_classification(base, y, base)
    assert flat["log_skill"] == pytest.approx(0)
    assert flat["brier_skill"] == pytest.approx(0)


def test_distribution_scores_reward_the_true_distribution(rng):
    """CRPS, log score and RPS are lowest for the distribution that made the data."""
    mean = rng.normal(0, 1, 60_000)
    y = mean + rng.normal(0, 0.8, len(mean))
    edges = np.quantile(y, np.arange(0.1, 0.95, 0.1))
    ones = np.ones_like(mean)

    def scores(m, sd):
        return np.array(
            [
                metrics.crps_gaussian(m, sd * ones, y),
                metrics.gaussian_log_score(m, sd * ones, y),
                metrics.rps_gaussian(m, sd * ones, y, edges),
            ]
        )

    best = scores(mean, 0.8)
    for m, sd in ((mean + 0.3, 0.8), (0.5 * mean, 0.8), (mean, 0.5), (mean, 1.4)):
        assert (scores(m, sd) > best).all()


def test_auc_and_accuracy_do_not_see_overconfidence(binary):
    """Stretching the log-odds hurts the log loss and leaves the ranking alone."""
    truth, y, _ = binary
    loud = expit(3 * logit(truth))
    assert metrics.log_loss(loud, y) > 1.2 * metrics.log_loss(truth, y)
    assert metrics.roc_auc(loud, y) == metrics.roc_auc(truth, y)
    assert ((loud > 0.5) == (truth > 0.5)).all()


# ---- identities ----------------------------------------------------------------------------


@pytest.mark.parametrize("strategy", ["width", "count"])
@pytest.mark.parametrize("bins", [3, 10, 40])
def test_murphy_parts_add_up_to_the_brier_score(strategy, bins, binary, ten):
    """Brier = reliability - resolution + uncertainty + within, to rounding error."""
    for truth, y, loud in (binary, ten):
        for f in (truth, loud):
            part = metrics.brier_decomposition(f, y, bins, strategy)
            total = part["reliability"] - part["resolution"]
            total += part["uncertainty"] + part["within"]
            assert total == pytest.approx(metrics.brier(f, y), abs=1e-12)
            assert min(part["reliability"], part["resolution"]) >= 0


def test_murphy_has_no_within_term_when_forecasts_are_round(rng):
    """With one forecast per bin the split is Murphy's original three parts."""
    f = rng.choice(np.arange(0.05, 1, 0.1), 5000)
    y = (rng.random(5000) < f**1.5).astype(int)
    part = metrics.murphy(f, y)
    assert part["within"] == pytest.approx(0, abs=1e-12)
    three = part["reliability"] - part["resolution"] + part["uncertainty"]
    assert three == pytest.approx(metrics.brier(f, y), abs=1e-12)


def test_the_same_split_holds_for_squared_error(rng):
    """For a regression the uncertainty is the variance of the outcome."""
    y = rng.normal(3, 2, 2000)
    f = 0.4 * y + rng.normal(0, 1, 2000)
    part = metrics.murphy(f, y, strategy="count")
    total = (
        part["reliability"] - part["resolution"] + part["uncertainty"] + part["within"]
    )
    assert total == pytest.approx(np.mean((f - y) ** 2), abs=1e-10)
    assert part["uncertainty"] == pytest.approx(y.var())


def test_split_without_bins_tells_the_same_story(binary):
    """The isotonic split agrees with ten bins to within a few thousandths."""
    for f in (binary[0], binary[2]):
        smooth, binned = metrics.corp_brier(f, binary[1]), metrics.murphy(f, binary[1])
        total = (
            smooth["miscalibration"] - smooth["discrimination"] + smooth["uncertainty"]
        )
        assert total == pytest.approx(metrics.brier(f, binary[1]), abs=1e-12)
        assert smooth["miscalibration"] == pytest.approx(
            binned["reliability"], abs=0.006
        )


def test_binary_brier_is_half_the_two_class_brier(binary):
    """The two conventions differ by a factor of two, as their docstrings say."""
    truth, y, _ = binary
    two = np.column_stack([1 - truth, truth])
    assert metrics.brier(two, y) == pytest.approx(2 * metrics.brier(truth, y))


# ---- recalibration ----------------------------------------------------------------------------


def test_recalibration_undoes_a_known_distortion(rng):
    """A forecast made too bold by a factor of two gets a slope of one half."""
    truth = expit(rng.normal(0, 1.5, 200_000))
    y = (rng.random(len(truth)) < truth).astype(int)
    alpha, beta, repaired = metrics.recalibrate_binary(expit(2 * logit(truth) + 0.3), y)
    assert beta == pytest.approx(0.5, abs=0.01)
    assert alpha == pytest.approx(-0.15, abs=0.02)
    assert repaired == pytest.approx(metrics.log_loss(truth, y), abs=2e-3)


def test_recalibration_matches_logistic_regression(binary):
    """Same coefficients as an unpenalised logistic regression on the log-odds."""
    _, y, loud = binary
    alpha, beta, _ = metrics.recalibrate_binary(loud, y)
    model = LogisticRegression(alpha=0, tol=1e-10, max_iter=1000)
    model.fit(logit(loud)[:, None], y)
    assert alpha == pytest.approx(model.intercept_[0], abs=1e-4)
    assert beta == pytest.approx(model.coef_[0, 0], abs=1e-4)


def test_class_recalibration_finds_the_temperature(ten):
    """Ten classes made too bold by 1.7 get a slope of 1 / 1.7."""
    _, y, loud = ten
    size, beta, repaired = metrics.recalibrate_classes(loud, y)
    assert beta == pytest.approx(1 / 1.7, abs=0.05)
    assert size < 0.15
    assert repaired < metrics.log_loss(loud, y)


def test_repair_never_hurts_on_its_own_rows(binary, ten):
    """The repair can always choose to change nothing."""
    for truth, y, loud in (binary, ten):
        for f in (truth, loud):
            assert metrics.recalibrate(f, y)[2] <= metrics.log_loss(f, y) + 1e-9


def test_a_constant_forecast_has_no_slope():
    """There is nothing to regress on when everybody gets the same chance."""
    y = np.array([0, 1, 1, 0, 1])
    alpha, beta, _ = metrics.recalibrate_binary(np.full(5, 0.5), y)
    assert np.isnan(beta)
    assert alpha == pytest.approx(np.log(0.6 / 0.4))


# ---- agreement with scikit-learn --------------------------------------------------------------


def test_matches_scikit_learn(binary, ten):
    """Scores and ranking metrics equal the library's."""
    _, y, loud = binary
    assert metrics.log_loss(loud, y) == pytest.approx(sklearn_log_loss(y, loud))
    assert metrics.brier(loud, y) == pytest.approx(brier_score_loss(y, loud))
    assert metrics.roc_auc(loud, y) == pytest.approx(roc_auc_score(y, loud))
    assert metrics.pr_auc(loud, y) == pytest.approx(average_precision_score(y, loud))
    _, y, loud = ten
    assert metrics.log_loss(loud, y) == pytest.approx(sklearn_log_loss(y, loud))
    ovr = roc_auc_score(y, loud, multi_class="ovr", average="macro")
    assert metrics.roc_auc(loud, y) == pytest.approx(ovr)


def test_crps_matches_its_definition(rng):
    """The closed form equals the integral of the squared gap between the two steps."""
    grid = np.linspace(-12, 12, 40_001)
    for mean, sd, y in ((0.0, 1.0, 0.7), (1.0, 0.3, -0.5), (-2.0, 2.0, 3.0)):
        gap = (norm.cdf((grid - mean) / sd) - (grid >= y)) ** 2
        exact = np.trapezoid(gap, grid)
        found = metrics.crps_gaussian(np.array([mean]), np.array([sd]), np.array([y]))
        assert found == pytest.approx(exact, abs=1e-3)


def test_a_forecast_without_spread(rng):
    """CRPS becomes the absolute error and the log score becomes infinite."""
    y, f = rng.normal(size=50), rng.normal(size=50)
    assert metrics.crps_gaussian(f, np.zeros(50), y) == pytest.approx(
        np.abs(f - y).mean()
    )
    assert metrics.gaussian_log_score(f, np.zeros(50), y) == np.inf


def test_ece_by_hand():
    """Two bins, one off by 0.1 and one by 0.3."""
    f = np.repeat([0.15, 0.85], 10)
    y = np.array([0] * 8 + [1] * 2 + [1] * 5 + [0] * 5)
    assert metrics.ece(f, y) == pytest.approx((0.05 + 0.35) / 2)


def test_equal_count_bins_never_split_ties(rng):
    """Equal forecasts share a bin."""
    f = rng.choice([0.2, 0.4, 0.9], 1000)
    bins = metrics.bin_index(f, 10, "count")
    for value in np.unique(f):
        assert len(np.unique(bins[f == value])) == 1
