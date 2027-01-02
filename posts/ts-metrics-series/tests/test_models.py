"""Baselines, lag models, transforms, diagnostics and aggregation rules."""

import numpy as np
import pytest
from scipy import stats
from ts_metrics_eval import aggregate, baselines, diagnostics, models, transforms
from ts_metrics_eval.seeds import rng
from ts_metrics_eval.synth import Spec, generate

# ---------------------------------------------------------------- baselines


def test_baselines_on_a_series_small_enough_to_check_by_hand():
    train = np.array([3.0, 5.0, 4.0, 8.0, 6.0, 9.0])
    np.testing.assert_allclose(baselines.naive(train, 3), [9, 9, 9])
    np.testing.assert_allclose(baselines.seasonal_naive(train, 5, 3), [8, 6, 9, 8, 6])
    # From 3 to 9 in five steps is 1.2 a step.
    np.testing.assert_allclose(baselines.drift(train, 3), [10.2, 11.4, 12.6])
    np.testing.assert_allclose(baselines.rolling_mean(train, 2, 3), [23 / 3, 23 / 3])
    np.testing.assert_allclose(baselines.mean(train, 1), [35 / 6])


def test_seasonal_naive_with_a_short_history_falls_back_on_naive():
    np.testing.assert_allclose(
        baselines.seasonal_naive(np.array([1.0, 2.0]), 3, 12), [2, 2, 2]
    )


# --------------------------------------------------------------- lag models


def ar2(n=600):
    gen = rng("test-models", "ar2")
    y = np.zeros(n)
    for t in range(2, n):
        y[t] = 1.2 * y[t - 1] - 0.5 * y[t - 2] + gen.standard_normal()
    return y


def test_the_table_has_no_label_after_the_series_ends():
    y = np.arange(40.0)
    model = models.LagModel(lags=3, period=12)
    for h in (1, 5, 13):
        X, label, when = model.table(y, h)
        assert when.max() == len(y) - 1 and len(X) == len(label) == len(when)
        # first column is y[s], the seasonal column is one season before the label
        np.testing.assert_allclose(X[:, 0] + h, label)
        back = 12 * int(np.ceil(h / 12))
        np.testing.assert_allclose(X[:, 3], label - back)


def test_ridge_on_lags_recovers_an_autoregression():
    y = ar2()
    model = models.LagModel(lags=2, kind="ridge", alpha=1e-6).fit(y, 1)
    ridge = model.fitted[1][-1]
    scale = model.fitted[1][0].scale_
    np.testing.assert_allclose(ridge.coef_ / scale, [1.2, -0.5], atol=0.08)

    forecasts, sd = models.ar_least_squares(y, 5, 2)
    np.testing.assert_allclose(model.predict(y, 5), forecasts, atol=0.05)
    assert sd == pytest.approx(1.0, abs=0.08)


@pytest.mark.parametrize("kind", ["ridge", "gbdt"])
def test_recursive_and_direct_agree_at_one_step_and_differ_later(kind):
    y = generate(Spec(n=300, period=12, season=0.3, ar=0.7), "strategies").y
    recursive = models.LagModel(lags=12, period=12, kind=kind, strategy="recursive")
    direct = models.LagModel(lags=12, period=12, kind=kind, strategy="direct")
    a, b = recursive.forecast(y, 6), direct.forecast(y, 6)
    assert a.shape == b.shape == (6,)
    assert a[0] == pytest.approx(b[0])
    assert not np.allclose(a[1:], b[1:])
    assert len(recursive.fitted) == 1 and len(direct.fitted) == 6
    # The same call gives the same numbers.
    np.testing.assert_array_equal(b, direct.forecast(y, 6))


def test_trees_follow_a_trend_only_when_they_learn_differences():
    y = 100 + 2.0 * np.arange(200) + rng("test-models", "trend").normal(0, 1, 200)
    level = models.LagModel(lags=4, kind="gbdt").forecast(y, 20)
    change = models.LagModel(lags=4, kind="gbdt", difference=True).forecast(y, 20)
    truth = 100 + 2.0 * np.arange(200, 220)
    assert level.max() <= y.max() + 1  # cannot go above what it has seen
    assert np.abs(change - truth).mean() < 0.2 * np.abs(level - truth).mean()


def test_ets_and_arima_return_a_mean_and_a_growing_sd():
    y = generate(Spec(n=120, period=12, trend=0.01, season=0.2, ar=0.4), "stat").y
    for mean, sd in (
        models.ets(y, 12, 12),
        models.arima(y, 12, (1, 1, 1), (0, 1, 1, 12)),
    ):
        assert mean.shape == sd.shape == (12,)
        assert np.all(sd > 0) and sd[-1] > sd[0]
        assert np.all(np.isfinite(mean))


# --------------------------------------------------------------- transforms


@pytest.mark.parametrize("lam", [0.0, 0.5, 1.0, -0.5])
def test_box_cox_round_trip(lam):
    y = rng("test-models", "boxcox").uniform(0.5, 50, 100)
    np.testing.assert_allclose(transforms.inverse(transforms.forward(y, lam), lam), y)


def test_box_cox_refuses_values_that_are_not_positive():
    with pytest.raises(ValueError):
        transforms.forward(np.array([1.0, 0.0]), 0.0)


def test_going_back_from_the_log_gives_the_median_and_the_correction_the_mean():
    gen = rng("test-models", "lognormal")
    mu, sd = 3.0, 0.6
    y = np.exp(mu + sd * gen.standard_normal(400_000))
    back = float(transforms.inverse(np.array(mu), 0.0))
    fixed = float(transforms.inverse_mean(np.array(mu), np.array(sd), 0.0))
    assert back == pytest.approx(np.median(y), rel=0.01)
    assert fixed == pytest.approx(np.mean(y), rel=0.01)
    assert fixed / back == pytest.approx(np.exp(sd**2 / 2))
    q90 = float(transforms.inverse_quantile(np.array(mu), np.array(sd), 0.0, 0.9))
    assert q90 == pytest.approx(np.quantile(y, 0.9), rel=0.01)


def test_the_second_order_correction_is_close_for_the_square_root():
    gen = rng("test-models", "sqrt")
    mu, sd, lam = 20.0, 2.0, 0.5
    w = mu + sd * gen.standard_normal(400_000)
    y = transforms.inverse(w, lam)
    fixed = float(transforms.inverse_mean(np.array(mu), np.array(sd), lam))
    assert fixed == pytest.approx(np.mean(y), rel=1e-3)
    assert float(transforms.inverse(np.array(mu), lam)) < np.mean(y)


def test_guerrero_picks_the_log_for_a_series_whose_swings_grow_with_its_level():
    growing = Spec(n=240, period=12, level=100, trend=0.02, season=0.25, noise=0.03,
                   multiplicative=True)  # fmt: skip
    steady = growing.with_(multiplicative=False)
    assert abs(transforms.guerrero(generate(growing, "g").y, 12)) <= 0.3
    assert transforms.guerrero(generate(steady, "g").y, 12) >= 0.7


# -------------------------------------------------------------- diagnostics


def test_acf_and_ljung_box_match_statsmodels():
    from statsmodels.stats.diagnostic import acorr_ljungbox
    from statsmodels.tsa.stattools import acf as sm_acf

    x = ar2(300)
    np.testing.assert_allclose(
        diagnostics.acf(x, 10), sm_acf(x, nlags=10)[1:], rtol=1e-10
    )
    q, p = diagnostics.ljung_box(x, 10, fitted=2)
    theirs = acorr_ljungbox(x, lags=[10], model_df=2)
    assert q == pytest.approx(float(theirs["lb_stat"].iloc[0]))
    assert p == pytest.approx(float(theirs["lb_pvalue"].iloc[0]))


def test_ljung_box_keeps_its_size_on_white_noise():
    gen = rng("test-models", "white")
    rejected = [
        diagnostics.ljung_box(gen.standard_normal(200), 10)[1] < 0.05
        for _ in range(2000)
    ]
    assert np.mean(rejected) == pytest.approx(0.05, abs=0.015)
    inside = np.abs(
        diagnostics.acf(gen.standard_normal(5000), 40)
    ) < diagnostics.white_band(5000)
    assert inside.mean() >= 0.875


def test_correlated_series_are_worth_fewer_independent_ones():
    assert diagnostics.effective_count(20, 0.0) == 20
    assert diagnostics.effective_count(20, 1.0) == pytest.approx(1.0)
    assert diagnostics.effective_count(20, 0.5) == pytest.approx(20 / 10.5)

    gen = rng("test-models", "equicorrelated")
    k, rho = 8, 0.4
    shared = gen.standard_normal((50_000, 1))
    errors = np.sqrt(rho) * shared + np.sqrt(1 - rho) * gen.standard_normal((50_000, k))
    assert diagnostics.mean_correlation(errors) == pytest.approx(rho, abs=0.01)
    assert diagnostics.effective_count_matrix(errors) == pytest.approx(
        diagnostics.effective_count(k, rho), rel=0.02
    )
    # The direct meaning: the variance of the mean of the k columns.
    assert errors.mean(axis=1).var() == pytest.approx(
        1 / diagnostics.effective_count(k, rho), rel=0.03
    )


# --------------------------------------------------------------- aggregation


def test_the_plain_mean_follows_the_largest_series_and_the_others_do_not():
    # Three small series where method 0 wins, one huge series where it loses.
    errors = np.array([[1.0, 2.0], [1.0, 2.0], [1.0, 2.0], [900.0, 500.0]])
    assert np.argmin(aggregate.mean(errors)) == 1
    assert np.argmin(aggregate.median(errors)) == 0
    assert np.argmin(aggregate.mean_rank(errors)) == 0
    np.testing.assert_allclose(aggregate.mean_rank(errors), [1.25, 1.75])
    np.testing.assert_allclose(aggregate.share_best(errors), [0.75, 0.25])


def test_geometric_mean_treats_halving_and_doubling_alike():
    errors = np.array([[1.0, 0.5], [1.0, 2.0]])
    np.testing.assert_allclose(aggregate.geometric_mean_relative(errors, 0), [1.0, 1.0])
    # The arithmetic mean of the same ratios says the second method is 25% worse.
    np.testing.assert_allclose(
        aggregate.mean(aggregate.relative(errors, 0)), [1.0, 1.25]
    )
    # Whichever method is the baseline, the verdict is the same.
    np.testing.assert_allclose(aggregate.geometric_mean_relative(errors, 1), [1.0, 1.0])


def test_ratios_that_are_undefined_are_left_out():
    errors = np.array([[0.0, 1.0], [2.0, 1.0], [4.0, 1.0]])
    with_zero = aggregate.geometric_mean_relative(errors, 1)
    assert with_zero[0] == pytest.approx(np.sqrt(8.0))
    assert stats.gmean([2.0, 4.0]) == pytest.approx(with_zero[0])


# ------------------------------------------------- fit once, apply many times


def daily(n: int = 24 * 40) -> np.ndarray:
    """A series with a daily pattern and noise that carries over."""
    spec = Spec(n=n, period=24, level=10, season=0.3, noise=0.05, ar=0.8)
    return generate(spec, "apply").y


def test_a_direct_model_fits_only_the_steps_it_is_given():
    y = daily()
    model = models.LagModel(
        lags=6, period=24, harmonics=1, strategy="direct", horizons=(1, 4, 9)
    )
    forecast = model.forecast(y, 6)  # step 9 lies past the horizon
    assert sorted(model.fitted) == [1, 4]
    assert np.isfinite(forecast[[0, 3]]).all()
    assert np.isnan(forecast[[1, 2, 4, 5]]).all()
    every = models.LagModel(lags=6, period=24, harmonics=1, strategy="direct")
    np.testing.assert_allclose(every.forecast(y, 6)[[0, 3]], forecast[[0, 3]])


ORDER, SEASONAL = (1, 0, 1), (0, 1, 1, 24)


def test_arima_applied_where_it_was_fitted_repeats_the_fit():
    y = daily()
    params = models.arima_params(y, ORDER, SEASONAL)
    mean, _ = models.arima(y, 12, ORDER, SEASONAL)
    np.testing.assert_allclose(
        models.arima_apply(y, params, 12, ORDER, SEASONAL), mean, rtol=1e-6, atol=1e-6
    )


def test_arima_apply_estimates_nothing():
    # The same parameters on a later stretch: no value after its end is used,
    # and the forecast follows the stretch, not the one the parameters came from.
    y = daily()
    params = models.arima_params(y[:600], ORDER, SEASONAL)
    stretch = y[300:800]
    forecast = models.arima_apply(stretch, params, 24, ORDER, SEASONAL)
    assert forecast.shape == (24,)
    assert np.mean(np.abs(forecast - y[800:824])) < np.mean(
        np.abs(y[800 - 24 : 800] - y[800:824])
    ) + 0.5 * np.std(y)
    changed = stretch.copy()
    changed[-1] += 1.0
    assert not np.allclose(
        models.arima_apply(changed, params, 24, ORDER, SEASONAL), forecast
    )


def test_arima_from_every_origin_matches_one_origin_at_a_time():
    y = daily()
    params = models.arima_params(y[:600], ORDER, SEASONAL)
    steps = (1, 6, 24)
    every = models.arima_apply_every(y[:900], params, steps, ORDER, SEASONAL)
    assert every.shape == (900, 3)
    for origin in (500, 640, 899):
        one = models.arima_apply(y[: origin + 1], params, 24, ORDER, SEASONAL)
        np.testing.assert_allclose(
            every[origin], one[[h - 1 for h in steps]], rtol=1e-6, atol=1e-6
        )


def test_ets_applied_where_it_was_fitted_repeats_the_fit():
    y = daily()
    params = models.ets_params(y, 24)
    again = models.ets_apply(y, params, 12, 24)
    assert again.shape == (12,)
    assert np.isfinite(again).all()
    # The weights carry over to another stretch, and only its own values count.
    later = models.ets_apply(y[200:700], params, 12, 24)
    assert np.mean(np.abs(later - y[700:712])) < 3 * np.std(y)
    moved = models.ets_apply(y[200:700] + 5.0, params, 12, 24)
    np.testing.assert_allclose(moved, later + 5.0, rtol=1e-6, atol=1e-6)
