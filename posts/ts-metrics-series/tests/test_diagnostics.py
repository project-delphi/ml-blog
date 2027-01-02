"""What the errors still hold: autocorrelation, overlap and the tests built on them."""

from __future__ import annotations

import numpy as np
import pytest
from scipy import stats
from ts_metrics_eval import diagnostics
from ts_metrics_eval.seeds import rng


def ar1(n: int, phi: float, name: str) -> np.ndarray:
    """An AR(1) series with unit innovations, after a burn-in."""
    shocks = rng(name).standard_normal(n + 500)
    x = np.empty_like(shocks)
    x[0] = shocks[0]
    for t in range(1, len(x)):
        x[t] = phi * x[t - 1] + shocks[t]
    return x[500:]


def test_acf_of_an_ar1_is_phi_to_the_lag():
    r = diagnostics.acf(ar1(200_000, 0.6, "acf"), 4)
    assert r == pytest.approx(0.6 ** np.arange(1, 5), abs=0.01)


def test_acf_ignores_the_level_and_the_unit():
    x = ar1(500, 0.5, "acf-scale")
    assert diagnostics.acf(3.0 * x + 40.0, 10) == pytest.approx(diagnostics.acf(x, 10))


def test_ljung_box_matches_its_formula_on_a_small_case():
    x = np.array([1.0, 3.0, 2.0, 5.0, 4.0, 6.0, 5.0, 8.0])
    n, centred = len(x), x - x.mean()
    r1 = float(centred[1:] @ centred[:-1]) / float(centred @ centred)
    r2 = float(centred[2:] @ centred[:-2]) / float(centred @ centred)
    q = n * (n + 2) * (r1**2 / (n - 1) + r2**2 / (n - 2))
    got, p = diagnostics.ljung_box(x, 2)
    assert got == pytest.approx(q)
    assert p == pytest.approx(stats.chi2.sf(q, 2))


def test_ljung_box_takes_fitted_parameters_off_the_degrees_of_freedom():
    x = ar1(400, 0.0, "lb-dof")
    q, p = diagnostics.ljung_box(x, 10, fitted=3)
    assert p == pytest.approx(stats.chi2.sf(q, 7))
    with pytest.raises(ValueError):
        diagnostics.ljung_box(x, 3, fitted=3)


def test_ljung_box_finds_an_ar1():
    assert diagnostics.ljung_box(ar1(300, 0.4, "lb-power"), 10)[1] < 1e-3


def test_white_band_holds_95_percent_of_white_noise_autocorrelations():
    n = 400
    band = diagnostics.white_band(n)
    assert band == pytest.approx(1.96 / np.sqrt(n), rel=1e-3)
    r = np.concatenate(
        [diagnostics.acf(rng("band", i).standard_normal(n), 20) for i in range(200)]
    )
    assert 0.93 < np.mean(np.abs(r) <= band) < 0.97


def test_long_run_variance_without_lags_is_the_variance():
    x = ar1(1_000, 0.5, "lrv-0")
    assert diagnostics.long_run_variance(x, 0) == pytest.approx(np.var(x))
    with pytest.raises(ValueError):
        diagnostics.long_run_variance(x, -1)


def test_long_run_variance_of_an_ar1():
    # Innovations of variance 1: the long-run variance is 1 / (1 - phi)^2.
    x = ar1(400_000, 0.5, "lrv")
    assert diagnostics.long_run_variance(x, 200) == pytest.approx(4.0, rel=0.05)


def test_long_run_variance_is_never_negative():
    # Alternating signs: every odd autocovariance is strongly negative.
    x = np.tile([1.0, -1.0], 50) + 0.01 * rng("lrv-sign").standard_normal(100)
    for lags in (1, 2, 5, 20):
        assert diagnostics.long_run_variance(x, lags) >= 0


def test_effective_length_of_independent_and_of_correlated_values():
    n = 200_000
    assert diagnostics.effective_length(ar1(n, 0.0, "eff-0"), 50) == pytest.approx(
        n, rel=0.05
    )
    # For an AR(1) the ratio is (1 - phi) / (1 + phi): a third at phi = 0.5.
    assert diagnostics.effective_length(ar1(n, 0.5, "eff-5"), 200) == pytest.approx(
        n / 3, rel=0.06
    )


def test_diebold_mariano_without_lags_is_the_paired_z_test():
    a = np.abs(rng("dm", "a").standard_normal(500)) + 0.1
    b = np.abs(rng("dm", "b").standard_normal(500))
    got = diagnostics.diebold_mariano(a, b, 0)
    d = a - b
    assert got["mean"] == pytest.approx(d.mean())
    assert got["se"] == pytest.approx(d.std() / np.sqrt(len(d)))
    assert got["statistic"] == pytest.approx(d.mean() / (d.std() / np.sqrt(len(d))))
    assert got["p"] == pytest.approx(2 * stats.norm.sf(abs(got["statistic"])))


def test_diebold_mariano_changes_sign_when_the_forecasts_swap():
    a = np.abs(rng("dm-swap", "a").standard_normal(200))
    b = np.abs(rng("dm-swap", "b").standard_normal(200))
    one, other = (
        diagnostics.diebold_mariano(a, b, 4),
        diagnostics.diebold_mariano(b, a, 4),
    )
    assert one["statistic"] == pytest.approx(-other["statistic"])
    assert one["p"] == pytest.approx(other["p"])


def test_diebold_mariano_on_equal_and_on_shifted_losses():
    loss = np.arange(50.0)  # whole numbers, so the shift below is exact
    same = diagnostics.diebold_mariano(loss, loss, 3)
    assert (same["statistic"], same["p"]) == (0.0, 1.0)
    shifted = diagnostics.diebold_mariano(loss + 1.0, loss, 3)
    assert shifted["statistic"] == np.inf
    assert shifted["p"] == 0.0


def test_overlapping_losses_fool_the_test_without_lags():
    # Two forecasts of equal skill whose loss difference is a moving average of
    # twelve shocks, as the losses of overlapping 12-step forecasts are.
    plain, robust = [], []
    for i in range(400):
        shocks = rng("dm-size", i).standard_normal(311)
        d = np.convolve(shocks, np.ones(12), mode="valid")  # 300 values
        zero = np.zeros_like(d)
        plain.append(diagnostics.diebold_mariano(d, zero, 0)["p"] < 0.05)
        robust.append(diagnostics.diebold_mariano(d, zero, 24)["p"] < 0.05)
    assert np.mean(plain) > 0.4  # far above one time in twenty
    assert np.mean(robust) < 0.12


def test_effective_count_of_equally_correlated_series():
    assert diagnostics.effective_count(10, 0.0) == pytest.approx(10)
    assert diagnostics.effective_count(10, 1.0) == pytest.approx(1)
    assert diagnostics.effective_count(21, 0.5) == pytest.approx(21 / 11)


def test_effective_count_matrix_agrees_with_the_equal_case():
    k, rho, n = 6, 0.4, 200_000
    common = rng("eff-matrix", "common").standard_normal((n, 1))
    own = rng("eff-matrix", "own").standard_normal((n, k))
    errors = np.sqrt(rho) * common + np.sqrt(1 - rho) * own
    assert diagnostics.mean_correlation(errors) == pytest.approx(rho, abs=0.01)
    assert diagnostics.effective_count_matrix(errors) == pytest.approx(
        diagnostics.effective_count(k, rho), rel=0.03
    )


def test_the_test_from_autocorrelations_is_the_test_from_the_values():
    x = ar1(800, 0.3, "ljung-box-of")
    assert diagnostics.ljung_box_of(diagnostics.acf(x, 12), len(x)) == pytest.approx(
        diagnostics.ljung_box(x, 12)
    )
    with pytest.raises(ValueError, match="more lags"):
        diagnostics.ljung_box_of(np.array([0.1, 0.2]), 100, fitted=2)


def test_effective_length_from_autocorrelations_is_the_same_number():
    x = ar1(1_500, 0.7, "effective-of")
    for lags in (1, 10, 40):
        assert diagnostics.effective_length_of(
            diagnostics.acf(x, lags), len(x)
        ) == pytest.approx(diagnostics.effective_length(x, lags))


def test_overlap_band_one_step_ahead_is_the_band_of_white_noise():
    r = np.array([0.5, 0.4, 0.3])
    assert diagnostics.overlap_band(r, 400, 1) == diagnostics.white_band(400)
    assert diagnostics.overlap_band(r, 400, 3) == pytest.approx(
        diagnostics.white_band(400) * np.sqrt(1 + 2 * (0.5**2 + 0.4**2))
    )
    with pytest.raises(ValueError, match="at least 1"):
        diagnostics.overlap_band(r, 400, 0)
    with pytest.raises(ValueError, match="up to lag"):
        diagnostics.overlap_band(r, 400, 6)


def test_overlap_band_holds_the_errors_of_a_best_forecast_six_steps_ahead():
    # The best forecast of white noise summed over 6 steps misses by a moving sum
    # of 6 shocks: correlated up to lag 5, and not at all from lag 6 on.
    step, n, lags = 6, 2_000, 30
    plain = wide = 0
    for i in range(300):
        shocks = rng(f"overlap-{i}").standard_normal(n + step - 1)
        errors = np.convolve(shocks, np.ones(step), mode="valid")
        r = diagnostics.acf(errors, lags)
        later = np.abs(r[step - 1 :])
        plain += int(np.sum(later > diagnostics.white_band(n)))
        wide += int(np.sum(later > diagnostics.overlap_band(r, n, step)))
    judged = 300 * (lags - step + 1)
    assert 0.03 < wide / judged < 0.07
    assert plain / judged > 0.3
