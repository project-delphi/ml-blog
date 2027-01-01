"""The spread of a forecast from earlier errors: right, and blind to the future."""

import numpy as np
import pytest
from ts_metrics_eval.seeds import rng
from ts_metrics_eval.spread import expanding_rms, rolling_rms


def errors(n=200):
    return rng("test-spread").standard_normal(n) * np.linspace(1, 3, n)


def test_expanding_rms_matches_a_loop_over_earlier_errors():
    e = errors()
    got = expanding_rms(e, 10)
    assert np.isnan(got[:10]).all()
    for i in (10, 11, 57, 199):
        assert got[i] == pytest.approx(np.sqrt(np.mean(e[:i] ** 2)))


def test_rolling_rms_matches_a_loop_over_the_window():
    e = errors()
    got = rolling_rms(e, 30, 10)
    assert np.isnan(got[:10]).all()
    # Before the window is full it uses what there is.
    assert got[10] == pytest.approx(np.sqrt(np.mean(e[:10] ** 2)))
    for i in (30, 31, 120, 199):
        assert got[i] == pytest.approx(np.sqrt(np.mean(e[i - 30 : i] ** 2)))


@pytest.mark.parametrize(
    "spread", [lambda e: expanding_rms(e, 5), lambda e: rolling_rms(e, 20, 5)]
)
def test_a_spread_never_uses_its_own_error_or_a_later_one(spread):
    e = errors()
    before = spread(e)
    changed = e.copy()
    changed[100:] = 1e6  # the error of position 100, and everything after it
    after = spread(changed)
    np.testing.assert_array_equal(before[:101], after[:101])
    assert (after[101:] > before[101:]).all()


def test_a_constant_error_gives_that_spread():
    np.testing.assert_allclose(expanding_rms(np.full(50, -2.0), 1)[1:], 2.0)
    np.testing.assert_allclose(rolling_rms(np.full(50, -2.0), 7, 1)[1:], 2.0)


def test_no_spread_before_the_first_error():
    with pytest.raises(ValueError):
        expanding_rms(np.ones(5), 0)
    with pytest.raises(ValueError):
        rolling_rms(np.ones(5), 0, 1)
