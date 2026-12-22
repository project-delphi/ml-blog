"""Breiman's program (2.4) and the closed forms the series leans on.

Outcomes i = 0..s-1 occur with probabilities p_i. A bet on the set A_j at odds o_j returns
o_j per unit staked when the outcome lies in A_j (stake included) and nothing otherwise.
A strategy splits the whole fortune, lambda_j >= 0 with sum lambda_j = 1, so one play
multiplies the fortune by (M lambda)_i = sum over {j : i in A_j} of lambda_j o_j, and

    mu(lambda) = sum_i p_i log (M lambda)_i                                  (2.4)

is the expected log-growth per play, the growth rate; Breiman writes W(lambda). The posts
keep W for the random log factor, W_k = log V_k. Holding cash is the bet A = I at odds o = 1.
"""

from __future__ import annotations

import numpy as np
from scipy import optimize

LOG2 = float(np.log(2.0))


# --- the general program --------------------------------------------------------------


def payout_matrix(sets, odds, n_outcomes):
    """M[i, j] = o_j if outcome i lies in A_j, else 0."""
    M = np.zeros((n_outcomes, len(sets)))
    for j, (A, o) in enumerate(zip(sets, odds, strict=True)):
        M[sorted(A), j] = o
    return M


def growth(lam, p, M):
    """mu(lambda) of (2.4); -inf when an outcome of positive probability leaves nothing."""
    p = np.asarray(p, float)
    w = np.asarray(M, float) @ np.asarray(lam, float)
    pos = p > 0
    if np.any(w[pos] <= 0):
        return -np.inf
    return float(p[pos] @ np.log(w[pos]))


def marginal(lam, p, M):
    """dW/dlambda_j = sum_i p_i M_ij / (M lambda)_i."""
    p = np.asarray(p, float)
    M = np.asarray(M, float)
    return M.T @ (p / np.maximum(M @ np.asarray(lam, float), 1e-300))


def kkt_violation(lam, p, M, active=1e-7):
    """How far lambda is from optimal: 0 at a maximiser of (2.4).

    mu is concave and sum_j lambda_j dmu/dlambda_j = 1 at every lambda, so lambda is optimal
    exactly when every dW/dlambda_j <= 1, with equality wherever lambda_j > 0.
    """
    g = marginal(lam, p, M)
    lam = np.asarray(lam, float)
    return float(
        max(np.max(g - 1.0), np.max(np.abs(g[lam > active] - 1.0), initial=0.0))
    )


def _multiplicative(lam, p, M, iters, tol=1e-15):
    for _ in range(iters):
        new = lam * marginal(lam, p, M)
        new /= new.sum()  # exact in theory; this only stops rounding drift
        if np.max(np.abs(new - lam)) < tol:
            return new
        lam = new
    return lam


def solve(p, M, x0=None, tol=1e-15, warm=500):
    """Maximise mu over the simplex. Returns (lambda*, mu(lambda*)).

    Cover's multiplicative update (``warm`` steps from x0, uniform by default) walks
    toward the optimum without leaving the simplex, and solves a partition exactly in
    one step; SLSQP then polishes. SLSQP alone can report success well short of the
    optimum when a set carries little probability, so the better of the two is kept.
    """
    p = np.asarray(p, float)
    M = np.asarray(M, float)
    r = M.shape[1]
    x0 = np.full(r, 1.0 / r) if x0 is None else np.asarray(x0, float)
    x0 = _multiplicative(x0, p, M, warm)

    def f(lam):
        return -float(p @ np.log(np.maximum(M @ lam, 1e-300)))

    def g(lam):
        return -marginal(lam, p, M)

    res = optimize.minimize(
        f,
        x0,
        jac=g,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * r,
        constraints=[
            {
                "type": "eq",
                "fun": lambda lam: lam.sum() - 1.0,
                "jac": lambda lam: np.ones(r),
            }
        ],
        options={"ftol": tol, "maxiter": 2000},
    )
    lam = np.clip(res.x, 0.0, None)
    lam /= lam.sum()
    if growth(lam, p, M) < growth(x0, p, M):
        lam = x0
    return lam, growth(lam, p, M)


def solve_multiplicative(p, M, iters=200_000):
    """Cover's (1984) fixed-point iteration lambda_j <- lambda_j dW/dlambda_j alone.

    The update keeps lambda on the simplex (sum_j lambda_j dW/dlambda_j = 1) and never
    lowers mu. It needs no step size, which makes it a solver-independent cross-check.
    """
    p = np.asarray(p, float)
    M = np.asarray(M, float)
    lam = _multiplicative(np.full(M.shape[1], 1.0 / M.shape[1]), p, M, iters)
    return lam, growth(lam, p, M)


# --- the even-money coin ----------------------------------------------------------------


def coin_growth(lam, p):
    """mu(f) for staking the fraction f = lam on heads at even money: p log(1+f) + q log(1-f)."""
    lam = np.asarray(lam, float)
    return p * np.log1p(lam) + (1.0 - p) * np.log1p(-lam)


def coin_kelly(p):
    """f* = p - q, the Kelly fraction at even money."""
    return 2.0 * p - 1.0


def coin_growth_star(p):
    """mu* = mu(f*) = log 2 + p log p + q log q = log 2 - H(p), in nats."""
    q = 1.0 - p
    return LOG2 + p * np.log(p) + q * np.log(q)


def kl_bernoulli(a, b):
    """KL(Bern(a) || Bern(b)) in nats."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        t1 = np.where(a > 0, a * np.log(a / b), 0.0)
        t2 = np.where(a < 1, (1 - a) * np.log((1 - a) / (1 - b)), 0.0)
    return t1 + t2


def coin_critical(p):
    """The critical fraction f_c > f* at which growth falls to zero: mu(f_c) = 0.

    Solved for u = log(1 - f), since f_c sits within float resolution of 1
    once p is near 1. On u the growth is p log(2 - e^u) + q u: increasing in u up to
    log(2q), where it equals mu* > 0, and at most p log 2 + q u, below zero far left.
    """
    q = 1.0 - p
    hi = np.log(2.0 * q)
    lo = -(p * LOG2) / q - 1.0

    def f(u):
        return p * np.log(2.0 - np.exp(u)) + q * u

    u = optimize.brentq(f, lo, hi, xtol=1e-15, rtol=1e-15)
    return float(-np.expm1(u))


# --- one binary bet against a quoted market --------------------------------------------


def binary_kelly(p, o):
    """Kelly stake on one outcome of probability p at decimal odds o, rest in cash."""
    return max(0.0, (p * o - 1.0) / (o - 1.0))


def coin_growth_at_odds(f, p, o):
    """mu(f; p, o) = p log(1 + (o - 1) f) + q log(1 - f): staking f on heads at odds o > 1."""
    f = np.asarray(f, float)
    return p * np.log1p((o - 1.0) * f) + (1.0 - p) * np.log1p(-f)


def coin_growth_star_at_odds(p, o):
    """mu*(p, o) = p log(p o) + q log(q o / (o - 1)), the growth at f*(p, o); 0 without an edge."""
    if p * o <= 1.0:
        return 0.0
    q = 1.0 - p
    return float(p * np.log(p * o) + (q * np.log(q * o / (o - 1.0)) if q > 0 else 0.0))


def coin_critical_at_odds(p, o):
    """f_c(p, o): the fraction above f*(p, o) at which growth falls to zero; 0 without an edge.

    Needs 0 < p < 1 and o > 1. For a near-certain coin the zero lies within float
    resolution of 1 and comes back as 1.0. Solved for u = log(1 - f), as coin_critical is: on u the
    growth is p log(o - (o - 1) e^u) + q u, rising in u up to log(1 - f*), where it is
    mu* > 0, and at most p log o + q u, which is below zero for u < -p log(o) / q.
    """
    f_star = binary_kelly(p, o)
    if f_star == 0.0:
        return 0.0
    q = 1.0 - p

    def g(u):
        return p * np.log(o - (o - 1.0) * np.exp(u)) + q * u

    u = optimize.brentq(
        g, -p * np.log(o) / q - 1.0, np.log1p(-f_star), xtol=1e-15, rtol=1e-15
    )
    return float(-np.expm1(u))


def market_odds(pm, vig=0.0):
    """Decimal odds on (UP, DOWN) when the Market quotes P(UP) = pm and charges vig."""
    return 1.0 / (pm * (1.0 + vig)), 1.0 / ((1.0 - pm) * (1.0 + vig))


def two_sided_kelly(p, o_up, o_down):
    """Kelly stakes (on UP, on DOWN) with cash available.

    When 1/o_up + 1/o_down >= 1 (fair or worse) at most one side is positive: backing both
    p o_up > 1 and (1-p) o_down > 1 would need 1/o_up + 1/o_down < p + (1-p) = 1.
    """
    return binary_kelly(p, o_up), binary_kelly(1.0 - p, o_down)


def fair_market_log_growth(p_hat, pm, y):
    """Full-Kelly log-growth per bet at the Market's own fair odds.

    Proportional betting (Prop. 2) stakes p_hat on UP and 1 - p_hat on DOWN, so the
    fortune is multiplied by p_hat/pm after UP and (1-p_hat)/(1-pm) after DOWN. Its log is
    the Market's log-loss minus the bettor's log-loss on that outcome.
    """
    p_hat = np.asarray(p_hat, float)
    pm = np.asarray(pm, float)
    y = np.asarray(y)
    return np.where(y == 1, np.log(p_hat / pm), np.log((1 - p_hat) / (1 - pm)))


def fractional_equivalent(kappa, p_hat, pm):
    """At fair odds, kappa-fractional Kelly on p_hat is full Kelly on this probability.

    Holding 1 - kappa in cash is the same as staking it pm on UP and 1 - pm on DOWN (a
    bet that returns its stake either way), so the stakes become kappa p_hat + (1-kappa) pm.
    """
    return kappa * np.asarray(p_hat, float) + (1.0 - kappa) * np.asarray(pm, float)


# --- the small-step limit ---------------------------------------------------------------


def merton_fraction(mu, r, sigma):
    """(mu - r) / sigma^2: the Kelly fraction in a stock when returns are small and smooth."""
    return (mu - r) / sigma**2
