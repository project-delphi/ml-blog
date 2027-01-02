"""The made-up series and the forecast that is known to be best for it."""

import numpy as np
import pytest
from ts_metrics_eval import splits, synth
from ts_metrics_eval.seeds import rng
from ts_metrics_eval.synth import Spec

SPEC = Spec(
    n=600,
    period=24,
    level=100.0,
    trend=0.0002,
    season=0.1,
    changepoints=((0.5, 0.08),),
    noise=0.02,
    ar=0.6,
    hetero=3.0,
    loud=((0.75, 1.0),),
    n_irrelevant=2,
)


def test_the_same_names_give_the_same_series_and_other_names_another():
    first, again = synth.generate(SPEC, "a", 1), synth.generate(SPEC, "a", 1)
    np.testing.assert_array_equal(first.y, again.y)
    np.testing.assert_array_equal(first.irrelevant, again.irrelevant)
    assert not np.allclose(first.y, synth.generate(SPEC, "a", 2).y)


def test_adding_a_covariate_never_changes_the_series():
    bare = synth.generate(SPEC.with_(n_irrelevant=0), "covariates")
    more = synth.generate(SPEC.with_(n_irrelevant=3), "covariates")
    np.testing.assert_array_equal(bare.y, more.y)
    assert bare.irrelevant.shape == (SPEC.n, 0)
    assert more.irrelevant.shape == (SPEC.n, 3)


def test_the_signal_is_level_trend_jump_and_season():
    flat = Spec(n=100, period=1, level=50.0)
    np.testing.assert_allclose(synth.signal_of(flat), 50.0)
    # A trend of 1% of the level a step.
    rising = synth.signal_of(flat.with_(trend=0.01))
    np.testing.assert_allclose(np.diff(rising), 0.5)
    # A changepoint is a jump of the level, from its position on.
    jumped = synth.signal_of(flat.with_(changepoints=((0.4, 0.1),)))
    np.testing.assert_allclose(jumped[:40], 50.0)
    np.testing.assert_allclose(jumped[40:], 55.0)
    # A slope change bends the trend instead.
    bent = synth.signal_of(flat.with_(slope_changes=((0.4, 0.02),)))
    np.testing.assert_allclose(np.diff(bent)[:39], 0.0, atol=1e-12)
    np.testing.assert_allclose(np.diff(bent)[39:], 1.0)
    # The season repeats every period, averages nothing, and peaks at its share.
    season = synth.signal_of(Spec(n=96, period=24, level=50.0, season=0.2)) - 50.0
    np.testing.assert_allclose(season[:24], season[24:48])
    assert season[:24].mean() == pytest.approx(0.0, abs=1e-12)
    assert np.abs(season).max() == pytest.approx(0.2 * 50.0)


def test_the_noise_is_louder_only_in_the_loud_stretch():
    sd = synth.sd_of(SPEC, synth.signal_of(SPEC))
    np.testing.assert_allclose(sd[:450], 2.0)
    np.testing.assert_allclose(sd[450:], 6.0)
    # In proportion to the level when the series is multiplicative.
    grown = SPEC.with_(multiplicative=True, hetero=1.0)
    signal = synth.signal_of(grown)
    np.testing.assert_allclose(synth.sd_of(grown, signal), 0.02 * np.abs(signal))


def test_the_irrelevant_input_is_an_ar1_with_variance_one():
    x = synth.generate(Spec(n=60_000, n_irrelevant=1), "input").irrelevant[:, 0]
    assert x.var() == pytest.approx(1.0, abs=0.05)
    assert np.corrcoef(x[1:], x[:-1])[0, 1] == pytest.approx(synth.INPUT_AR, abs=0.02)


def test_the_one_step_oracle_misses_by_the_shock_and_nothing_else():
    series = synth.generate(SPEC, "oracle-steps")
    mean, sd = synth.oracle_steps(series, 1, SPEC.n)
    # The generator's own draw: y[t] = signal[t] + u[t], u[t] = ar u[t-1] + sd[t] eps[t].
    eps = rng("synth-noise", "oracle-steps").standard_normal(SPEC.n)
    np.testing.assert_allclose(series.y[1:] - mean, series.sd[1:] * eps[1:], atol=1e-9)
    np.testing.assert_array_equal(sd, series.sd[1:])
    # The copy is the caller's: changing it leaves the series alone.
    sd[:] = 0.0
    assert series.sd.min() > 0


def test_oracle_steps_is_the_oracle_one_step_ahead_at_every_origin():
    series = synth.generate(SPEC, "oracle-both")
    first, last = 300, 460  # across the jump and into the loud stretch
    mean, sd = synth.oracle_steps(series, first, last)
    assert mean.shape == sd.shape == (last - first,)
    for i, t in enumerate(range(first, last)):
        one_mean, one_sd = synth.oracle(series, t - 1, 1)
        assert mean[i] == pytest.approx(one_mean[0], rel=1e-12)
        assert sd[i] == pytest.approx(one_sd[0], rel=1e-12)


def test_oracle_steps_refuses_a_step_with_no_past():
    series = synth.generate(SPEC, "oracle-range")
    with pytest.raises(ValueError, match="need 1 <= first"):
        synth.oracle_steps(series, 0, 10)
    with pytest.raises(ValueError, match="need 1 <= first"):
        synth.oracle_steps(series, 10, SPEC.n + 1)
    with pytest.raises(ValueError, match="need 1 <= first"):
        synth.oracle_steps(series, 10, 9)
    assert synth.oracle_steps(series, 10, 10)[0].shape == (0,)


def test_the_oracle_does_not_see_the_future():
    series = synth.generate(SPEC, "oracle-blind")

    def several(y, origin):
        seen = synth.Synthetic(
            y=y, signal=series.signal, sd=series.sd, ar=series.ar,
            period=series.period, irrelevant=series.irrelevant, spec=series.spec,
        )  # fmt: skip
        return synth.oracle(seen, origin, 12)[0]

    def one(y, origin):
        seen = synth.Synthetic(
            y=y, signal=series.signal, sd=series.sd, ar=series.ar,
            period=series.period, irrelevant=series.irrelevant, spec=series.spec,
        )  # fmt: skip
        return synth.oracle_steps(seen, origin + 1, origin + 2)[0]

    splits.assert_future_blind(several, series.y, 300, 12, "oracle")
    splits.assert_future_blind(one, series.y, 300, 1, "oracle-steps")

    # A forecast of y[t] that reads y[t] is caught by the same check.
    def peeks(y, origin):
        return (
            one(y, origin + 1) - series.signal[origin + 2] + series.signal[origin + 1]
        )

    with pytest.raises(splits.LeakageError):
        splits.assert_future_blind(peeks, series.y, 300, 1, "oracle-peeks")


def test_the_oracle_spread_grows_with_the_horizon_as_the_ar1_says():
    quiet = SPEC.with_(hetero=1.0)
    series = synth.generate(quiet, "oracle-spread")
    _, sd = synth.oracle(series, 100, 30)
    steps = np.arange(1, 31)
    expected = 2.0 * np.sqrt((1 - 0.6 ** (2 * steps)) / (1 - 0.6**2))
    np.testing.assert_allclose(sd, expected, rtol=1e-12)


def test_the_oracle_is_right_about_its_own_mean_and_spread():
    # Many series that share one past: the noise law is the same, the draws differ.
    series = synth.generate(SPEC.with_(hetero=1.0), "oracle-law")
    origin, horizon, runs = 200, 6, 40_000
    mean, sd = synth.oracle(series, origin, horizon)
    gen = rng("test-synth", "oracle-law")
    u = np.full(runs, series.y[origin] - series.signal[origin])
    for h in range(horizon):
        u = series.ar * u + series.sd[origin + 1 + h] * gen.standard_normal(runs)
        y = series.signal[origin + 1 + h] + u
        assert y.mean() == pytest.approx(mean[h], abs=4 * sd[h] / np.sqrt(runs))
        assert y.std() == pytest.approx(sd[h], rel=0.02)


def test_intermittent_demand_is_mostly_zeros_and_repeats():
    first = synth.intermittent(30, 120, "demand")
    again = synth.intermittent(30, 120, "demand")
    assert len(first) == 30
    for a, b in zip(first, again, strict=True):
        np.testing.assert_array_equal(a, b)
        assert a.shape == (120,)
        assert np.all(a >= 0) and np.all(a == np.round(a))
    zeros = np.mean([np.mean(a == 0) for a in first])
    assert 0.5 < zeros < 0.95
