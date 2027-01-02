"""Identities that the metrics must satisfy, whatever the data."""

import numpy as np
import pytest
from scipy import integrate, stats
from ts_metrics_eval import metrics as M
from ts_metrics_eval.seeds import rng


@pytest.fixture
def pair():
    gen = rng("test-metrics", "pair")
    y = gen.gamma(2.0, 50.0, 400)
    return y, y + gen.normal(0, 20, 400)


# ------------------------------------------------------------ point metrics


def test_mae_is_twice_the_pinball_loss_at_one_half(pair):
    y, f = pair
    assert M.mae(y, f) == pytest.approx(2 * M.pinball(y, f, 0.5), rel=1e-12)


def test_pinball_at_tau_costs_tau_above_and_one_minus_tau_below():
    # outcome 10, forecast 7: 3 above at 0.9 each. Forecast 12: 2 below at 0.1 each.
    assert M.pinball(np.array([10.0]), np.array([7.0]), 0.9) == pytest.approx(2.7)
    assert M.pinball(np.array([10.0]), np.array([12.0]), 0.9) == pytest.approx(0.2)


@pytest.mark.parametrize("scale", [0.001, 3.0, 1e6])
def test_scaled_errors_do_not_change_with_the_unit(pair, scale):
    y, f = pair
    train = rng("test-metrics", "train").gamma(2.0, 50.0, 200)
    for scaled in (M.mase, M.rmsse):
        for period in (1, 12):
            here = scaled(y, f, train, period)
            there = scaled(scale * y, scale * f, scale * train, period)
            assert there == pytest.approx(here, rel=1e-10)
    # MAE and RMSE do change, by exactly the factor.
    assert M.mae(scale * y, scale * f) == pytest.approx(scale * M.mae(y, f))
    assert M.rmse(scale * y, scale * f) == pytest.approx(scale * M.rmse(y, f))


def test_scaled_errors_do_not_change_with_a_shift_but_mape_does(pair):
    y, f = pair
    train = rng("test-metrics", "train").gamma(2.0, 50.0, 200)
    assert M.mase(y + 273.15, f + 273.15, train + 273.15, 12) == pytest.approx(
        M.mase(y, f, train, 12)
    )
    assert M.mape(y + 273.15, f + 273.15) < 0.9 * M.mape(y, f)


@pytest.mark.parametrize("period", [1, 4, 12])
def test_seasonal_naive_scores_one_on_its_own_training_series(period):
    train = rng("test-metrics", "own", period).normal(100, 10, 150)
    y, f = train[period:], train[:-period]
    assert M.mase(y, f, train, period) == pytest.approx(1.0)
    assert M.rmsse(y, f, train, period) == pytest.approx(1.0)


def test_scale_is_undefined_for_a_series_no_longer_than_its_period():
    assert np.isnan(M.naive_scale(np.arange(12.0), 12))
    assert np.isfinite(M.naive_scale(np.arange(13.0), 12))


def test_rmse_is_never_below_mae(pair):
    y, f = pair
    assert M.rmse(y, f) >= M.mae(y, f)


def test_constant_forecasts_median_wins_mae_and_mean_wins_mse():
    y = rng("test-metrics", "skew").lognormal(0.0, 1.0, 2001)
    grid = np.linspace(y.min(), np.quantile(y, 0.99), 4001)
    best_mae = grid[np.argmin([M.mae(y, c) for c in grid])]
    best_mse = grid[np.argmin([M.mse(y, c) for c in grid])]
    step = grid[1] - grid[0]
    assert best_mae == pytest.approx(np.median(y), abs=step)
    assert best_mse == pytest.approx(np.mean(y), abs=step)
    assert best_mae < best_mse  # a right-skewed sample


@pytest.mark.parametrize("tau", [0.1, 0.5, 0.9])
def test_constant_forecasts_the_tau_quantile_wins_the_pinball_loss(tau):
    y = rng("test-metrics", "quantile").lognormal(0.0, 1.0, 2001)
    grid = np.linspace(y.min(), np.quantile(y, 0.995), 4001)
    best = grid[np.argmin([M.pinball(y, c, tau) for c in grid])]
    assert best == pytest.approx(np.quantile(y, tau), abs=2 * (grid[1] - grid[0]))


def test_percentage_errors_at_zero():
    assert M.mape(np.array([0.0, 2.0]), np.array([1.0, 2.0])) == np.inf
    assert M.mape(np.array([0.0, 2.0]), np.array([0.0, 1.0])) == pytest.approx(25.0)
    # sMAPE gives the largest possible error to any miss of a zero.
    assert M.smape(np.array([0.0]), np.array([0.001])) == pytest.approx(200.0)
    assert M.smape(np.array([0.0]), np.array([0.0])) == 0.0


def test_smape_stays_between_0_and_200(pair):
    y, f = pair
    assert 0 <= M.smape(y, f) <= 200
    # A forecast of the wrong sign always costs the full 200.
    assert M.smape(y, -np.abs(f) - 1) == pytest.approx(200.0)


def test_mape_punishes_over_forecasts_more_than_under_forecasts():
    # The same absolute miss of 50, from below and from above.
    assert M.mape(np.array([100.0]), np.array([150.0])) == pytest.approx(50.0)
    assert M.mape(np.array([150.0]), np.array([100.0])) == pytest.approx(100 / 3)
    # An under-forecast can cost at most 100%, an over-forecast has no limit.
    assert M.mape(np.array([100.0]), np.array([0.0])) == pytest.approx(100.0)
    assert M.mape(np.array([100.0]), np.array([1000.0])) == pytest.approx(900.0)


# ------------------------------------------------------ quantiles, intervals


@pytest.mark.parametrize("alpha", [0.05, 0.2, 0.5])
def test_interval_score_is_the_sum_of_two_pinball_losses(alpha):
    gen = rng("test-metrics", "interval", alpha)
    y = gen.normal(0, 1, 500)
    lower, upper = gen.normal(-1, 0.3, 500), gen.normal(1, 0.3, 500)
    both = M.pinball(y, lower, alpha / 2) + M.pinball(y, upper, 1 - alpha / 2)
    assert M.interval_score(y, lower, upper, alpha) == pytest.approx(2 / alpha * both)
    each = M.interval_score_each(y, lower, upper, alpha)
    assert each.shape == y.shape
    assert each.mean() == pytest.approx(M.interval_score(y, lower, upper, alpha))


def test_interval_score_of_each_outcome_by_hand():
    # An 80% interval from 2 to 6 is 4 wide, and a miss costs 2 / 0.2 = 10 a unit.
    y = np.array([4.0, 2.0, 6.5, 1.0])
    each = M.interval_score_each(y, np.full(4, 2.0), np.full(4, 6.0), 0.2)
    np.testing.assert_allclose(each, [4.0, 4.0, 4.0 + 10 * 0.5, 4.0 + 10 * 1.0])
    # A table of outcomes keeps its shape: one score an entry.
    table = M.interval_score_each(y.reshape(2, 2), 2.0, 6.0, 0.2)
    np.testing.assert_allclose(table, each.reshape(2, 2))


def test_coverage_and_width():
    y = np.array([1.0, 2.0, 3.0, 4.0])
    lower, upper = np.array([0.0, 2.5, 3.0, 0.0]), np.array([2.0, 3.0, 3.0, 3.0])
    assert M.coverage(y, lower, upper) == 0.5
    assert M.width(lower, upper) == pytest.approx(5.5 / 4)


def test_the_right_normal_interval_covers_as_often_as_it_says():
    gen = rng("test-metrics", "coverage")
    mean, sd = gen.normal(0, 3, 20000), gen.uniform(0.5, 2.0, 20000)
    y = mean + sd * gen.standard_normal(20000)
    for level in (0.5, 0.8, 0.95):
        lower, upper = M.gaussian_interval(mean, sd, level)
        assert M.coverage(y, lower, upper) == pytest.approx(level, abs=0.01)


# ------------------------------------------------------- whole distributions


def test_crps_of_a_point_forecast_is_the_absolute_error(pair):
    y, f = pair
    point = np.repeat(f[:, None], 7, axis=1)  # seven equal members
    assert M.crps_samples(y, point) == pytest.approx(M.mae(y, f))
    assert M.crps_gaussian(y, f, np.full_like(f, 1e-9)) == pytest.approx(
        M.mae(y, f), rel=1e-6
    )


@pytest.mark.parametrize(
    "y, mean, sd", [(0.3, 0.0, 1.0), (-2.0, 1.0, 0.5), (5.0, 5.0, 3.0)]
)
def test_crps_normal_formula_matches_its_integral(y, mean, sd):
    # CRPS = integral over x of (F(x) - 1[x >= y])^2.
    def gap(x):
        return (stats.norm.cdf(x, mean, sd) - (x >= y)) ** 2

    left, _ = integrate.quad(gap, mean - 12 * sd - abs(y), y, limit=200)
    right, _ = integrate.quad(gap, y, mean + 12 * sd + abs(y), limit=200)
    assert M.crps_gaussian(np.array(y), np.array(mean), np.array(sd)) == pytest.approx(
        left + right, rel=1e-6
    )


def test_crps_is_twice_the_pinball_loss_averaged_over_all_quantiles():
    y, mean, sd = np.array([0.7]), np.array([0.0]), np.array([1.5])
    taus = np.linspace(0.0005, 0.9995, 2000)
    q = mean[:, None] + sd[:, None] * stats.norm.ppf(taus)[None, :]
    assert M.crps_quantiles(y, q, taus) == pytest.approx(
        M.crps_gaussian(y, mean, sd), rel=2e-3
    )


def test_crps_of_an_ensemble_matches_the_double_sum_and_the_normal_formula():
    gen = rng("test-metrics", "ensemble")
    y = gen.normal(0, 1, 5)
    members = gen.normal(0.5, 2.0, (5, 60))
    fast = M.crps_samples_each(y, members)
    slow = np.mean(np.abs(members - y[:, None]), axis=1) - 0.5 * np.mean(
        np.abs(members[:, :, None] - members[:, None, :]), axis=(1, 2)
    )
    np.testing.assert_allclose(fast, slow, rtol=1e-12)

    many = gen.normal(0.5, 2.0, (1, 200_000))
    one = np.array([0.2])
    assert M.crps_samples(one, many) == pytest.approx(
        M.crps_gaussian(one, np.array([0.5]), np.array([2.0])), rel=0.01
    )


def test_log_score_is_the_negative_log_density(pair):
    y, f = pair
    sd = np.full_like(f, 25.0)
    np.testing.assert_allclose(
        M.log_score_gaussian_each(y, f, sd), -stats.norm.logpdf(y, f, sd), rtol=1e-12
    )


def test_both_proper_scores_are_best_at_the_true_distribution():
    gen = rng("test-metrics", "proper")
    y = 2.0 + 1.5 * gen.standard_normal(20000)
    for score in (M.crps_gaussian, M.log_score_gaussian):
        truth = score(y, np.full_like(y, 2.0), np.full_like(y, 1.5))
        for mean in (1.6, 2.0, 2.4):
            for sd in (0.75, 1.5, 3.0):
                if (mean, sd) != (2.0, 1.5):
                    other = score(y, np.full_like(y, mean), np.full_like(y, sd))
                    assert other > truth


def test_log_score_punishes_overconfidence_harder_than_crps():
    # One outcome five true sds away, forecast with a tenth of the true spread.
    y, mean = np.array([5.0]), np.array([0.0])
    crps_ratio = M.crps_gaussian(y, mean, np.array([0.1])) / M.crps_gaussian(
        y, mean, np.array([1.0])
    )
    log_ratio = M.log_score_gaussian(y, mean, np.array([0.1])) / M.log_score_gaussian(
        y, mean, np.array([1.0])
    )
    assert crps_ratio < 1.2  # hardly worse: CRPS grows like the distance
    assert log_ratio > 90  # far worse: the log score grows like its square


def test_pit_is_uniform_for_the_true_forecast_and_not_for_a_narrow_one():
    gen = rng("test-metrics", "pit")
    mean, sd = gen.normal(0, 3, 5000), gen.uniform(0.5, 2.0, 5000)
    y = mean + sd * gen.standard_normal(5000)
    right = M.pit_gaussian(y, mean, sd)
    narrow = M.pit_gaussian(y, mean, sd / 2)
    assert stats.kstest(right, "uniform").pvalue > 0.01
    assert stats.kstest(narrow, "uniform").pvalue < 1e-6
    # Too narrow: outcomes pile up in the outer bins (a U shape).
    shares = M.pit_histogram(narrow, 10)
    assert shares[0] > 0.15 and shares[-1] > 0.15 and shares[4] < 0.08
    assert M.pit_histogram(right, 10).sum() == pytest.approx(1.0)
    # A value on an edge belongs to the bin that starts there; 1 to the last bin.
    on_edges = np.array([0.0, 0.3, 0.6, 0.7, 1.0])
    assert list(M.pit_histogram(on_edges, 10) * 5) == [1, 0, 0, 1, 0, 0, 1, 1, 0, 1]
    assert list(M.pit_histogram(np.array([0.25, 0.5]), 4)) == [0, 0.5, 0.5, 0]
    for bad in ([], [0.5, 1.1], [-0.1], [np.nan, 0.2]):
        with pytest.raises(ValueError):
            M.pit_histogram(np.array(bad), 10)


def test_pit_gap_is_the_kolmogorov_smirnov_distance():
    gen = rng("test-metrics", "pit-gap")
    for values in (gen.random(1), gen.random(7), gen.random(500), gen.beta(2, 5, 300)):
        expected = stats.kstest(values, "uniform").statistic
        assert float(M.pit_gap(values)) == pytest.approx(expected, rel=1e-12)
    # By hand: the values 0.1, 0.2 and 0.9. Two thirds of them are at or below
    # 0.2, against 0.2 itself: a gap of 2/3 - 0.2, and no level has a larger one.
    assert float(M.pit_gap(np.array([0.9, 0.1, 0.2]))) == pytest.approx(2 / 3 - 0.2)
    # Evenly spread values are as close as n values can be: 1 / (2n).
    even = (np.arange(50) + 0.5) / 50
    assert float(M.pit_gap(even)) == pytest.approx(1 / 100)
    # All in one place is as far as it gets.
    assert float(M.pit_gap(np.zeros(20))) == pytest.approx(1.0)


def test_pit_gap_of_a_table_is_one_distance_a_row():
    table = rng("test-metrics", "pit-gap-table").random((6, 40)) ** 1.5
    rows = [stats.kstest(row, "uniform").statistic for row in table]
    found = M.pit_gap(table)
    assert found.shape == (6,)
    np.testing.assert_allclose(found, rows, rtol=1e-12)
    # The order of the values does not matter.
    np.testing.assert_allclose(M.pit_gap(table[:, ::-1]), rows, rtol=1e-12)


def test_randomised_pit_is_uniform_for_counts():
    gen = rng("test-metrics", "pit-counts")
    rate = gen.uniform(0.2, 6.0, 8000)
    y = gen.poisson(rate)
    u = gen.random(8000)
    assert stats.kstest(M.pit_poisson(y, rate, u), "uniform").pvalue > 0.01
    # Without the random part the values pile up on the steps of the cdf.
    assert stats.kstest(stats.poisson.cdf(y, rate), "uniform").pvalue < 1e-6

    members = gen.poisson(rate[:, None], (8000, 200))
    assert stats.kstest(M.pit_samples(y, members, u), "uniform").pvalue > 0.01


def test_normal_quantiles_and_intervals_agree():
    mean, sd = np.array([1.0, -2.0]), np.array([2.0, 0.5])
    lower, upper = M.gaussian_interval(mean, sd, 0.9)
    np.testing.assert_allclose(lower, M.gaussian_quantile(mean, sd, 0.05))
    np.testing.assert_allclose(upper, M.gaussian_quantile(mean, sd, 0.95))
