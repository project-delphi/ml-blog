"""Section 5 in exact arithmetic: the staircase, the tents, Theorem 4, and three errata."""

from fractions import Fraction as F
from math import log, sqrt

import pytest
from favgames import dp

PS = [F(3, 5), F(2, 3), F(7, 10), F(4, 5)]


@pytest.mark.parametrize("p", PS)
def test_dynamic_programme_matches_the_staircase(p):
    values, _ = dp.dp(p, 7)
    for m, row in enumerate(values):
        for i, v in enumerate(row):
            assert v == dp.phi(p, m, F(i, 2**7))


def test_a_finer_grid_changes_nothing():
    p = F(2, 3)
    values, _ = dp.dp(p, 4, N=8)
    for m, row in enumerate(values):
        assert all(v == dp.phi(p, m, F(i, 2**8)) for i, v in enumerate(row))


def test_figure_1():
    p = F(2, 3)
    q = 1 - p
    steps = [0, p**3, p**3 + p**2 * q, p**3 + 2 * p**2 * q, p**3 + 3 * p**2 * q]
    steps += [
        p**3 + 3 * p**2 * q + p * q**2,
        p**3 + 3 * p**2 * q + 2 * p * q**2,
        1 - q**3,
    ]
    for k, v in enumerate(steps):
        # each step holds from its left end, where it starts, through its middle
        for x in (F(k, 8), F(2 * k + 1, 16)):
            assert dp.phi(p, 3, x) == v
    assert dp.phi(p, 3, F(1)) == 1


def test_erratum_5_8_intervals_are_off_by_one():
    p = F(2, 3)
    for n in range(1, 8):
        x = F(3, 2 ** (n + 1))  # inside [1/2^n, 2/2^n)
        assert dp.phi(p, n, x) == p**n  # what Figure 1 draws and the recursion gives
        assert dp.phi_as_printed(p, n, x) == 0  # (5.8) read literally


@pytest.mark.parametrize("p", PS)
def test_the_tents_satisfy_5_6_whatever_p_is(p):
    q = 1 - p
    G = 2**9
    for n in range(0, 7):  # z_{n+1} = tent on I^(n) against phi_n
        for i in range(G + 1):
            x = F(i, G)
            z = dp.tent(n, x)
            assert 0 <= z <= x
            assert p * dp.phi(p, n, x + z) + q * dp.phi(p, n, x - z) == dp.phi(
                p, n + 1, x
            )


@pytest.mark.parametrize("p", [F(3, 5), F(4, 5)])
def test_following_the_tents_attains_phi(p):
    G = 2**7
    for m in range(1, 8):
        for i in range(0, G + 1, 3):
            x = F(i, G)
            assert dp.policy_value(p, dp.tent_policy, m, x) == dp.phi(p, m, x)


def test_erratum_figure_2_is_the_case_n_equals_2():
    # Figure 2 draws triangles on [0, 1/4], [1/4, 3/4], [3/4, 1] and labels the axis z_3
    assert dp.binomial_endpoints(2) == [0, F(1, 4), F(3, 4), 1]
    assert [dp.tent(2, m) for m in dp.midpoints(2)] == [F(1, 8), F(1, 4), F(1, 8)]
    p, G = F(2, 3), 2**8
    q = 1 - p
    xs = [F(i, G) for i in range(G)]

    def attains(n_tent, n_phi):
        return all(
            p * dp.phi(p, n_phi, x + dp.tent(n_tent, x))
            + q * dp.phi(p, n_phi, x - dp.tent(n_tent, x))
            == dp.phi(p, n_phi + 1, x)
            for x in xs
        )

    assert attains(2, 2)  # the drawn triangles are the optimal stakes with 3 plays left
    assert not attains(2, 3)  # and not with 4 plays left, the caption's "n = 3"


def test_erratum_preferred_positions():
    # with m plays left, stakes from the midpoints of I^(m-1) land on midpoints of I^(m-2)
    for m in range(2, 9):
        targets = set(dp.midpoints(m - 2)) | {F(0), F(1)}
        for x in dp.midpoints(m - 1):
            z = dp.tent(m - 1, x)
            assert {x + z, x - z} <= targets
    # read as printed (midpoints of I^(m) with m plays left) the system is not kept
    m = 3
    keep = set(dp.midpoints(m - 1)) | {F(0), F(1)}
    assert any(
        {x + dp.tent(m - 1, x), x - dp.tent(m - 1, x)} - keep for x in dp.midpoints(m)
    )


def test_binomial_intervals():
    for n in range(0, 9):
        e = dp.binomial_endpoints(n)
        assert e[0] == 0 and e[-1] == 1 and len(e) == n + 2
        # the interior endpoints of I^(n) are the midpoints of I^(n-1)
        if n >= 1:
            assert e[1:-1] == dp.midpoints(n - 1)


def test_theorem_4_exact():
    p = F(2, 3)
    for n in range(1, 13):
        gap = dp.sup_gap_exact(p, n)
        assert gap >= 0
        assert abs(float(gap) - dp.sup_gap(float(p), n)) <= float(p) ** n + 1e-12


@pytest.mark.parametrize("p", [0.6, 2 / 3, 0.8])
def test_theorem_4_gap_shrinks_like_log_n_over_root_n(p):
    ns = [25, 100, 400, 1600]
    gaps = [dp.sup_gap(p, n) for n in ns]
    assert all(a > b for a, b in zip(gaps, gaps[1:], strict=False))
    for n, g in zip(ns[1:], gaps[1:], strict=True):
        assert 0.2 < g * sqrt(n) / log(n) < 2.0
