"""Section 3's race and Hayes's counterexample to (5.18), in exact arithmetic."""

from fractions import Fraction as F
from math import gcd, log

import numpy as np
import pytest
from favgames import race as R


def test_rational_p_never_gives_a_lattice_walk():
    for n in range(3, 41):
        for m in range(n // 2 + 1, n):
            if gcd(m, n) == 1:
                assert R.lattice_witness(m, n, max_exp=12) is None


def test_golden_p_gives_a_lattice_walk():
    p = R.GOLDEN_P
    assert 2 * log(2 * p) + log(2 * (1 - p)) == pytest.approx(0, abs=1e-14)


def test_hayes_lemma_3_1():
    # Kelly from 2^-k needs 3k plays on average, and nothing does better
    for k in range(1, 9):
        assert R.hayes_threshold_T(F(1, 2**k), F(1, 2)) == 3 * k


def test_hayes_lemma_3_3():
    assert R.hayes_threshold_T(F(2, 3), F(1, 2)) == 2
    assert R.hayes_threshold_T(F(7, 9), F(1, 2)) == F(5, 3)


def test_every_threshold_strategy_needs_14_thirds_from_7_18():
    for k in range(121, 181):  # xi0 = k/360 sweeps (1/3, 1/2]
        assert R.hayes_threshold_T(F(7, 18), F(k, 360)) == F(14, 3)


def test_a_first_bet_of_5_36_needs_13_thirds():
    assert R.hayes_first_bet_T(F(7, 18), F(5, 36)) == F(13, 3)


@pytest.fixture(scope="module")
def hayes_grid():
    G = 9 * 2**9
    T, stake = R.hayes_policy_iteration(G)
    return G, T, stake


def test_policy_iteration_reproduces_hayes(hayes_grid):
    G, T, _ = hayes_grid

    def at(x):
        return T[int(x * G)]

    assert at(F(1, 4)) == pytest.approx(6, abs=1e-9)
    assert at(F(2, 3)) == pytest.approx(2, abs=1e-9)
    assert at(F(7, 18)) <= 13 / 3 + 1e-9
    # the optimum is never worse than any threshold strategy, and strictly better at 7/18
    xs = [F(i, 72) for i in range(25, 72)]  # (1/3, 1) on the grid
    best_threshold = [
        min(R.hayes_threshold_T(x, F(k, 360)) for k in range(121, 181)) for x in xs
    ]
    opt = np.array([at(x) for x in xs])
    assert np.all(opt <= np.array([float(b) for b in best_threshold]) + 1e-9)
    assert at(F(7, 18)) < 14 / 3 - 0.3


def test_on_the_lattice_the_overshoot_is_fixed_by_y():
    # steps +h and -2h: the walk can only pass y by an up-step, so it lands on the
    # first multiple of h at or above y, and the overshoot cycles as y grows
    p = R.GOLDEN_P
    h = log(2 * p)
    for y in (1.0, 1.3, 2.0):
        _, over = R.kelly_hitting(p, y, n_paths=500, seed=1)
        assert np.allclose(over, np.ceil(y / h) * h - y, atol=1e-9)


def test_off_the_lattice_the_overshoot_is_spread_and_below_one_up_step():
    p = 0.6
    _, over = R.kelly_hitting(p, 5.0, n_paths=2000, seed=2)
    assert np.all(over >= 0) and np.all(over < log(2 * p))
    assert len(np.unique(np.round(over, 9))) > 50
