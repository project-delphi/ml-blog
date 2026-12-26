"""Part 5's learners: the closed forms for Kelly's lead, the tower rule, and (4.9)."""

from fractions import Fraction as F

import numpy as np
import pytest
from favgames import kelly as K
from favgames import learners as Lr

PS = (0.51, 0.6, 0.75, 0.9)


@pytest.mark.parametrize("p", PS)
@pytest.mark.parametrize("seed", (1, 1961, 2026))
def test_betting_toss_by_toss_gives_the_closed_forms(p, seed):
    heads = (np.random.default_rng(seed).random(3000) < p).astype(int)
    followed = Lr.follow(heads, p)
    n = np.arange(1, len(heads) + 1)
    h = np.cumsum(heads)
    for learner in Lr.LEARNERS:
        np.testing.assert_allclose(
            followed[learner], Lr.log_lead(learner, n, h, p), atol=1e-9
        )


def test_heads_then_tails_by_hand():
    p, q = F(3, 5), F(2, 5)
    # plug-in: 1/2 on the head, then 1/3 on the tail (Laplace's rule after one head is 2/3)
    learner = F(1, 2) * F(1, 3)
    kelly = p * q
    assert (4 * kelly) / (4 * learner) == F(
        36, 25
    )  # S*_2 / S_2 with S_0 = 1: 0.96 / (2/3)
    assert F(36, 25) == 3 * 2 * p * q  # (n + 1) C(2, 1) p q
    assert np.isclose(np.exp(Lr.plugin_log_lead(2, 1, 0.6)), 1.44)
    # two-coin: 1/2 on the head, then 0.6 * 0.4 + 0.4 * 0.6 = 0.48 on the tail: Kelly's chance
    two = F(1, 2) * (F(3, 5) * q + F(2, 5) * p)
    assert two == kelly
    assert np.isclose(np.exp(Lr.two_coin_log_lead(2, 1, 0.6)), 1.0)


@pytest.mark.parametrize("p", PS)
def test_two_coin_lead_never_passes_2(p):
    for n in range(0, 300):
        h = np.arange(n + 1)
        assert np.all(Lr.two_coin_log_lead(n, h, p) <= np.log(2) + 1e-15)


@pytest.mark.parametrize("p", (0.55, 0.6, 0.8))
@pytest.mark.parametrize("learner", Lr.LEARNERS)
def test_average_log_lead_is_the_sum_of_average_shortfalls(learner, p):
    total = 0.0
    for k in range(1, 401):
        total += Lr.average_shortfall(learner, k, p)
        if k in (1, 2, 5, 50, 400):
            assert np.isclose(
                total, Lr.average_log_lead(learner, k, p), rtol=1e-10, atol=1e-12
            )


def test_first_toss_shortfall_is_kelly_growth():
    # Both learners start at 50:50, a stake of 0, so their first shortfall is all of mu*.
    for learner in Lr.LEARNERS:
        assert np.isclose(
            Lr.average_shortfall(learner, 1, 0.6), K.coin_growth_star(0.6)
        )


def test_two_coin_total_shortfall_tends_to_log_2():
    for p in (0.55, 0.6, 0.9):
        assert abs(Lr.average_log_lead("twocoin", 5000, p) - np.log(2)) < 1e-6


def test_plugin_grows_like_half_log_n():
    p, q = 0.6, 0.4
    for n in (1000, 10_000, 100_000):
        approx = 0.5 * np.log(n / (2 * np.pi * np.e * p * q))
        assert abs(Lr.average_log_lead("plugin", n, p) - approx) < 2e-3
    for k in (1000, 4000):
        assert abs(2 * k * Lr.average_shortfall("plugin", k, p) - 1) < 3e-3


def test_median_and_largest_plugin_lead():
    # the prose's numbers for the 60% coin
    assert round(Lr.median_lead("plugin", 2000, 0.6)) == 29
    assert round(Lr.median_lead("plugin", 100_000, 0.6)) == 205
    assert round(Lr.max_plugin_lead(2000, 0.6)) == 36
    assert np.isclose(Lr.median_lead("twocoin", 2000, 0.6), 2.0, atol=5e-3)


def test_fixed_stake_shortfall_is_kl_of_the_beliefs_behind_it():
    for p in PS:
        for f in (-0.4, 0.0, 0.1, 0.3, 0.7):
            shortfall = K.coin_growth_star(p) - K.coin_growth(f, p)
            assert np.isclose(shortfall, K.kl_bernoulli(p, (1 + f) / 2))
    assert round(float(K.kl_bernoulli(0.6, 0.65)), 6) == 0.005387


def gaps(p, f):
    """W*_k - W_k on a head and on a tail, for a stake f against Kelly's p - q."""
    q = 1 - p
    return np.log(2 * p) - np.log1p(f), np.log(2 * q) - np.log1p(-f)


def test_breiman_49_bound_fails_but_a_finite_one_holds():
    """(4.9) says a play whose shortfall is below M cannot fall behind Kelly by more than M/p_min.

    The coin at p = 0.6 is a counterexample: a stake of 0.5 has shortfall 0.054 < M = 0.06, but
    a tail puts it log(0.8/0.5) = 0.470 behind, past M/p_min = 0.15. Every outcome's gap is at
    least alpha - beta, which gives the bound (M + beta - alpha)/p_min, and the proof needs
    only some finite bound.
    """
    p, eta = 0.6, 0.06
    p_min = min(p, 1 - p)
    shortfall = float(K.coin_growth_star(p) - K.coin_growth(0.5, p))
    head_gap, tail_gap = gaps(p, 0.5)
    assert shortfall < eta
    assert round(shortfall, 4) == 0.0541
    assert round(tail_gap, 4) == 0.4700 and tail_gap > eta / p_min
    alpha = np.log(2 * (1 - p))  # the log of Kelly's smallest factor, 0.8
    beta = np.log(2.0)  # the log of the largest odds
    for p in (0.51, 0.6, 0.75, 0.9):
        p_min = min(p, 1 - p)
        alpha = np.log(2 * min(p, 1 - p))
        for f in np.linspace(-0.999, 0.999, 3997):
            d = K.coin_growth_star(p) - K.coin_growth(f, p)
            for eta in (0.01, 0.06, 0.3):
                if d < eta:
                    assert max(gaps(p, f)) <= (eta + beta - alpha) / p_min + 1e-12
                    assert min(gaps(p, f)) >= alpha - beta - 1e-12


def test_kl_from_gap_keeps_its_digits():
    for a in (0.3, 0.6, 0.9):
        for g in (0.2, 0.05, 1e-3, 2e-4):
            assert np.isclose(Lr.kl_from_gap(a, g), K.kl_bernoulli(a, a - g), rtol=1e-9)
        for g in (1e-5, 1e-9, 1e-20, -1e-12):
            quadratic = g * g / (2 * a * (1 - a))
            assert np.isclose(Lr.kl_from_gap(a, g), quadratic, rtol=1e-4)
    # the two-coin learner's shortfall keeps falling, never rounding to 0 or going negative
    values = [Lr.average_shortfall("twocoin", k, 0.6) for k in (100, 1000, 3000)]
    assert all(v > 0 for v in values) and values[0] > values[1] > values[2]
