"""Breiman's program (2.4): the solver against every closed form the posts quote."""

import numpy as np
import pytest
from favgames import kelly as K

PS = np.linspace(0.51, 0.95, 12)


def coin():
    return K.payout_matrix([{0}, {1}], [2.0, 2.0], 2)


@pytest.mark.parametrize("p", PS)
def test_coin_solver_matches_closed_form(p):
    lam, W = K.solve([p, 1 - p], coin())
    assert lam[0] - lam[1] == pytest.approx(K.coin_kelly(p), abs=1e-6)
    assert lam[0] == pytest.approx(p, abs=1e-6)  # Prop. 2: stake P(heads) on heads
    assert W == pytest.approx(K.coin_growth_star(p), abs=1e-12)


def test_prop2_partitions_are_bet_proportionally():
    rng = np.random.default_rng(1961)
    for _ in range(50):
        s = int(rng.integers(3, 9))
        r = int(rng.integers(2, s + 1))
        labels = np.r_[np.arange(r), rng.integers(0, r, s - r)]
        rng.shuffle(labels)
        sets = [set(np.flatnonzero(labels == j).tolist()) for j in range(r)]
        odds = rng.uniform(1.05, 12.0, r)  # any odds at all, fair or not
        p = rng.dirichlet(np.ones(s))
        M = K.payout_matrix(sets, odds, s)
        lam, _ = K.solve(p, M)
        P_A = np.array([p[sorted(A)].sum() for A in sets])
        assert np.allclose(lam, P_A, atol=1e-6)
        assert K.kkt_violation(lam, p, M) < 1e-6


def test_prop1_maximisers_share_their_outcome_multipliers():
    # A bet on {0, 1} at o3 = 1/(1/o1 + 1/o2) is a blend of bets on {0} and {1}, so W is
    # flat along a segment of strategies; Prop. 1 says they all pay the same per outcome.
    o1, o2 = 3.0, 2.5
    o3 = 1 / (1 / o1 + 1 / o2)
    sets = [{0}, {1}, {0, 1}, {2}, {0, 1, 2}]
    M = K.payout_matrix(sets, [o1, o2, o3, 4.0, 1.0], 3)
    p = np.array([0.45, 0.35, 0.20])
    rng = np.random.default_rng(7)
    sols = [K.solve(p, M, x0=rng.dirichlet(np.ones(5)))[0] for _ in range(20)]
    mult = np.array([M @ lam for lam in sols])
    assert np.ptp(mult, axis=0).max() < 1e-6
    assert max(np.abs(a - b).max() for a in sols for b in sols) > 1e-3


@pytest.mark.parametrize("p", [0.55, 0.6, 0.75, 0.9])
def test_growth_shortfall_is_a_kl_divergence(p):
    lams = np.linspace(-0.95, 0.95, 39)
    gap = K.coin_growth_star(p) - K.coin_growth(lams, p)
    assert np.allclose(gap, K.kl_bernoulli(p, (1 + lams) / 2), atol=1e-13)


@pytest.mark.parametrize("p", [0.505, 0.55, 0.6, 0.75, 0.9])
def test_critical_fraction(p):
    lc = K.coin_critical(p)
    assert K.coin_kelly(p) < lc < 1
    assert K.coin_growth(lc, p) == pytest.approx(0, abs=1e-12)
    assert K.coin_growth(lc + (1 - lc) / 2, p) < 0


def test_betting_twice_kelly_kills_growth_when_the_edge_is_small():
    # mu(f) ~ f (p - q) - f^2 / 2 near zero, so f_c ~ 2 f*
    for p in (0.501, 0.51, 0.52):
        assert K.coin_critical(p) / K.coin_kelly(p) == pytest.approx(2, rel=0.01)


ODDS_GAMES = [
    (p, o)
    for o in (1.5, 2.0, 3.0, 5.0)
    for p in (0.1, 0.25, 0.4, 0.55, 0.6, 0.75, 0.9, 0.95)
]


@pytest.mark.parametrize("p", [0.505, 0.55, 0.6, 0.75, 0.9, 0.99])
def test_critical_at_even_money_is_the_coin_critical(p):
    assert K.coin_critical_at_odds(p, 2.0) == pytest.approx(
        K.coin_critical(p), abs=1e-12
    )
    assert K.coin_growth_at_odds(0.3, p, 2.0) == pytest.approx(
        K.coin_growth(0.3, p), abs=1e-15
    )


@pytest.mark.parametrize(("p", "o"), ODDS_GAMES)
def test_kelly_and_critical_at_any_odds(p, o):
    fs, fc = K.binary_kelly(p, o), K.coin_critical_at_odds(p, o)
    fine = np.linspace(0, 1 - 1e-9, 200_001)
    mu = K.coin_growth_at_odds(fine, p, o)
    if p * o <= 1:
        # no edge: every positive stake shrinks the fortune, so both fractions are 0
        assert fs == 0 and fc == 0
        assert np.all(mu[1:] < 0)
        assert K.coin_growth_star_at_odds(p, o) == 0
        return
    # f* is the peak of the grid's curve, and the closed form gives its height
    assert abs(fine[np.argmax(mu)] - fs) <= 1e-5
    star = float(K.coin_growth_at_odds(fs, p, o))
    assert K.coin_growth_star_at_odds(p, o) == pytest.approx(star, rel=1e-12)
    assert np.all(mu <= star + 1e-15)
    # f_c is the one zero past f*: growth is positive between 0 and f_c, negative past it.
    # Near p = 1 the zero sits within 1e-9 of 1, where a float f keeps only a few digits of
    # 1 - f, so the zero is checked by the sign change across it.
    assert fs < fc < 1
    d = max(1e-6 * (1 - fc), 4 * np.spacing(1.0))
    assert fc + d < 1
    assert K.coin_growth_at_odds(fc - d, p, o) > 0 > K.coin_growth_at_odds(fc + d, p, o)
    if 1 - fc > 1e-4:
        assert K.coin_growth_at_odds(fc, p, o) == pytest.approx(0, abs=1e-12)
    inside = (fine > 0) & (fine < fc - 1e-9)
    past = fine > fc + 1e-9
    assert np.all(mu[inside] > 0) and np.all(mu[past] < 0)


@pytest.mark.parametrize("o", [1.5, 2.0, 3.0, 5.0])
def test_critical_is_about_twice_kelly_near_break_even(o):
    for p in (1 / o + 1e-3, 1 / o + 5e-3):
        ratio = K.coin_critical_at_odds(p, o) / K.binary_kelly(p, o)
        assert ratio == pytest.approx(2, rel=0.02)


def test_critical_of_a_near_certain_coin_rounds_towards_1():
    # the zero lies within float resolution of 1, so f_c can come back as 1.0 itself
    for p, o in [(0.97, 3.0), (0.97, 5.0), (0.999, 2.0)]:
        assert 1 - 1e-12 <= K.coin_critical_at_odds(p, o) <= 1


def test_critical_is_below_twice_kelly_at_even_money_only():
    # at even money f_c < 2 f* for every favourable coin; at long odds it can exceed it
    for p in np.linspace(0.501, 0.999, 500):
        assert K.coin_critical_at_odds(p, 2.0) < 2 * K.binary_kelly(p, 2.0)
    assert K.coin_critical_at_odds(0.4, 3.0) > 2 * K.binary_kelly(0.4, 3.0)
    assert K.coin_critical_at_odds(0.25, 5.0) > 2 * K.binary_kelly(0.25, 5.0)


def test_two_solvers_agree():
    rng = np.random.default_rng(42)
    for _ in range(10):
        s, r = 4, 6
        sets = [
            set(rng.choice(s, int(rng.integers(1, s)), replace=False).tolist())
            for _ in range(r - 1)
        ]
        sets.append(set(range(s)))  # cash
        odds = np.r_[rng.uniform(1.2, 6.0, r - 1), 1.0]
        p = rng.dirichlet(np.ones(s))
        M = K.payout_matrix(sets, odds, s)
        lam1, W1 = K.solve(p, M)
        _, W2 = K.solve_multiplicative(p, M, iters=50_000)
        assert W2 <= W1 + 1e-9
        assert W1 - W2 < 1e-6
        assert K.kkt_violation(lam1, p, M) < 1e-5


def test_full_kelly_growth_at_fair_odds_is_the_log_loss_gap():
    rng = np.random.default_rng(3)
    p_hat, pm = rng.uniform(0.05, 0.95, 1000), rng.uniform(0.05, 0.95, 1000)
    y = rng.integers(0, 2, 1000)

    def ll(q):
        return -(y * np.log(q) + (1 - y) * np.log(1 - q))

    assert np.allclose(
        K.fair_market_log_growth(p_hat, pm, y), ll(pm) - ll(p_hat), atol=1e-12
    )
    for i in range(20):  # and it is what the solver bets, cash or no cash
        M = K.payout_matrix([{0}, {1}, {0, 1}], [1 / pm[i], 1 / (1 - pm[i]), 1.0], 2)
        _, W = K.solve([p_hat[i], 1 - p_hat[i]], M)
        assert W == pytest.approx(float(K.kl_bernoulli(p_hat[i], pm[i])), abs=1e-10)


@pytest.mark.parametrize("kappa", [0.25, 0.5, 0.75])
def test_fractional_kelly_is_kelly_on_a_probability_shrunk_toward_the_market(kappa):
    p_hat, pm = 0.7, 0.55
    o_up, o_dn = K.market_odds(pm)
    f_up, f_dn = K.two_sided_kelly(p_hat, o_up, o_dn)
    assert f_dn == 0
    up = 1 - kappa * f_up + kappa * f_up * o_up
    dn = 1 - kappa * f_up
    m = K.fractional_equivalent(kappa, p_hat, pm)
    assert up == pytest.approx(m / pm)
    assert dn == pytest.approx((1 - m) / (1 - pm))


def test_two_sided_closed_form_matches_solver():
    rng = np.random.default_rng(11)
    for _ in range(40):
        p, pm, vig = (
            rng.uniform(0.1, 0.9),
            rng.uniform(0.1, 0.9),
            rng.uniform(0.0, 0.05),
        )
        o_up, o_dn = K.market_odds(pm, vig)
        f_up, f_dn = K.two_sided_kelly(p, o_up, o_dn)
        assert min(f_up, f_dn) == 0
        M = K.payout_matrix([{0}, {1}, {0, 1}], [o_up, o_dn, 1.0], 2)
        lam, _ = K.solve([p, 1 - p], M)
        assert lam[0] == pytest.approx(f_up, abs=1e-6)
        assert lam[1] == pytest.approx(f_dn, abs=1e-6)


def test_merton_is_the_small_step_limit():
    # one step of a stock that moves mu dt +- sigma sqrt(dt), against cash at r dt
    mu, r, sig, dt = 0.08, 0.03, 0.4, 1e-4
    up, dn = 1 + mu * dt + sig * dt**0.5, 1 + mu * dt - sig * dt**0.5
    M = np.array([[up, 1 + r * dt], [dn, 1 + r * dt]])
    lam, _ = K.solve([0.5, 0.5], M)
    assert lam[0] == pytest.approx(K.merton_fraction(mu, r, sig), rel=1e-2)


def test_erratum_4_9_gap_bound_fails_when_gaps_go_negative():
    """(4.9) bounds the gap by M/p_min on a play whose shortfall is below M (Part 5's eta).

    That would need every gap to be non-negative, and gaps can be negative, so the bound
    fails on the 60% coin. Using the floor alpha - beta gives (M + beta - alpha)/p_min.
    """
    p, q, eta = 0.6, 0.4, 0.06
    stakes = np.linspace(-0.999, 0.999, 3997)  # f on heads; negative backs tails
    shortfall = K.coin_growth_star(p) - K.coin_growth(stakes, p)
    within = shortfall < eta
    head_gap = np.log(2 * p) - np.log1p(stakes)  # Kelly's log factor minus the rival's
    tail_gap = np.log(2 * q) - np.log1p(-stakes)
    largest = np.maximum(head_gap, tail_gap)[within].max()
    assert largest > eta / min(p, q)  # Breiman's bound fails
    alpha, beta = np.log(2 * min(p, q)), np.log(2.0)  # (4.10) on the even-money coin
    assert largest < (eta + beta - alpha) / min(p, q)  # the corrected bound holds
    # Part 5's example: a stake of 0.5 falls short by less than eta, yet a tail
    # leaves it log(0.8/0.5) behind Kelly
    assert K.coin_growth_star(p) - K.coin_growth(0.5, p) < eta
    assert np.log(2 * q / 0.5) > eta / min(p, q)
