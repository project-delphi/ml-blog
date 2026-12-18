"""Section 5: the best chance of reaching a goal within n plays of an even-money coin.

Fortunes are rescaled so the goal is 1 (5.1). With n plays left and fortune xi,

    phi_n(xi) = sup P{S_n >= 1 | S_0 = xi}                            (5.2)
    phi_0(xi) = 1{xi >= 1}                                            (5.3)
    phi_n(xi) = sup_{0 <= z <= xi} [p phi_{n-1}(xi + z) + q phi_{n-1}(xi - z)]   (5.5)

The exact functions use Fractions throughout. A fair-coin argument gives the closed form:
under a fair coin every strategy's fortune is a martingale, so the set of n-toss paths
on which it reaches 1 has fair probability at most xi, which is at most floor(2^n xi)
paths; and any such set can be replicated by a strategy that never bets more than it
has. The best set is the floor(2^n xi) most likely paths under p.
"""

from __future__ import annotations

from fractions import Fraction
from functools import cache
from math import ceil, comb, log

import numpy as np
from scipy import stats

# --- the staircase (5.8) ------------------------------------------------------------------


def path_groups(p, n):
    """The 2^n path probabilities in descending order (p > 1/2), grouped by tails j:
    [(p^(n-j) q^j, C(n, j)) for j = 0..n].
    """
    q = 1 - p
    return [(p ** (n - j) * q**j, comb(n, j)) for j in range(n + 1)]


def top_sum(p, n, k):
    """The sum of the k largest of the 2^n path probabilities."""
    total = Fraction(0) if isinstance(p, Fraction) else 0.0
    for prob, mult in path_groups(p, n):
        if k <= 0:
            break
        take = min(k, mult)
        total += take * prob
        k -= take
    return total


def _floor_scaled(x, n):
    x = Fraction(x)
    return (x.numerator * 2**n) // x.denominator


def phi(p, n, x):
    """phi_n(x), exactly: the floor(2^n x) largest path probabilities, and 1 once x >= 1."""
    if x >= 1:
        return Fraction(1)
    return top_sum(p, n, _floor_scaled(x, n))


def phi_as_printed(p, n, x):
    """(5.8) read literally: I_k = [k/2^n, (k+1)/2^n] and phi_n = sum_{j<k} P_j on I_k,
    with P_1 = p^n the largest. On [1/2^n, 2/2^n) this gives 0 where phi_n = p^n.
    """
    if x >= 1:
        return Fraction(1)
    return top_sum(p, n, _floor_scaled(x, n) - 1)


def dp(p, horizon, N=None):
    """phi_0, ..., phi_horizon on the grid {i / 2^N : i = 0..2^N} by the recursion (5.5).

    Bets are restricted to the grid. That loses nothing at grid points while N >= horizon:
    each phi_m jumps only at multiples of 2^-m, the value of a bet z is a step function of
    z whose breakpoints then all lie on the grid, and on each step it is attained at a grid
    point. Returns (values, best) with values[m][i] = phi_m(i/2^N) and best[m][i] the set of
    optimal grid bets (as numerators over 2^N).
    """
    N = horizon if N is None else N
    if N < horizon:
        raise ValueError("the grid must be at least as fine as 2^-horizon")
    G = 2**N
    q = 1 - p
    values = [[Fraction(int(i >= G)) for i in range(G + 1)]]
    best = [[set() for _ in range(G + 1)]]
    for _ in range(horizon):
        prev = values[-1]
        cur, arg = [], []
        for i in range(G + 1):
            if i == G:
                cur.append(Fraction(1))
                arg.append({0})
                continue
            vals = {
                z: p * prev[i + z] + q * prev[i - z] for z in range(min(i, G - i) + 1)
            }
            v = max(vals.values())
            cur.append(v)
            arg.append({z for z, w in vals.items() if w == v})
        values.append(cur)
        best.append(arg)
    return values, best


# --- the tent strategy (Figure 2) -----------------------------------------------------


def binomial_endpoints(n):
    """0 = e_0 < ... < e_{n+1} = 1, the endpoints of I_0^(n), ..., I_n^(n); |I_k^(n)| = C(n,k)/2^n."""
    e = [Fraction(0)]
    for k in range(n + 1):
        e.append(e[-1] + Fraction(comb(n, k), 2**n))
    return e


def midpoints(n):
    e = binomial_endpoints(n)
    return [(a + b) / 2 for a, b in zip(e, e[1:], strict=False)]


def tent(n, x):
    """The side of the 45-degree isosceles triangle standing on the I^(n) interval holding x.

    Breiman's z_{n+1}: the stake with n + 1 plays left. Figure 2 draws tent(2, .), whose
    triangles stand on [0, 1/4], [1/4, 3/4], [3/4, 1].
    """
    x = Fraction(x)
    if x >= 1:
        return Fraction(0)
    e = binomial_endpoints(n)
    for a, b in zip(e, e[1:], strict=False):
        if a <= x <= b:
            return min(x - a, b - x)
    raise ValueError(x)


def tent_policy(plays_left, x):
    """Bet z_m(x) = tent(m - 1, x) with m plays left."""
    return tent(plays_left - 1, x)


def policy_value(p, policy, plays, x):
    """P{S_plays >= 1 | S_0 = x} when, with m plays left and fortune y, we stake policy(m, y)."""
    p = Fraction(p)
    q = 1 - p

    @cache
    def V(m, y):
        if y >= 1:
            return Fraction(1)
        if m == 0:
            return Fraction(0)
        z = Fraction(policy(m, y))
        if not 0 <= z <= y:
            raise ValueError(f"stake {z} at fortune {y}")
        return p * V(m - 1, y + z) + q * V(m - 1, y - z)

    return V(plays, Fraction(x))


# --- Theorem 4: Lambda* is asymptotically as good --------------------------------------


def phi_star(p, n, x):
    """phi*_n(x) = P{S*_n >= 1 | S_0 = x} when Lambda* stakes the fraction p - q every play.

    Exact for Fraction p and x: the fortune after h heads is x (2p)^h (2q)^(n-h).
    """
    p, x = Fraction(p), Fraction(x)
    q = 1 - p
    if x >= 1:
        return Fraction(1)
    if x <= 0:
        return Fraction(0)
    total = Fraction(0)
    for h in range(n + 1):
        if x * (2 * p) ** h * (2 * q) ** (n - h) >= 1:
            total += comb(n, h) * p**h * q ** (n - h)
    return total


def sup_gap_exact(p, n):
    """sup_x [phi_n(x) - phi*_n(x)], exactly. Both are non-decreasing right-continuous step
    functions, so the sup is a max over their merged breakpoints in [0, 1).
    """
    p = Fraction(p)
    q = 1 - p
    pts = {Fraction(k, 2**n) for k in range(2**n)}
    for h in range(n + 1):
        b = 1 / ((2 * p) ** h * (2 * q) ** (n - h))
        if b < 1:
            pts.add(b)
    return max(phi(p, n, b) - phi_star(p, n, b) for b in pts)


def sup_gap(p, n):
    """sup_x [phi_n(x) - phi*_n(x)] in floats, for large n.

    phi*_n jumps at x_h = (2p)^-h (2q)^-(n-h), where h heads become enough; between jumps it
    is flat while phi_n keeps rising (its steps are path probabilities, at most p^n). So the
    sup is the max over h of phi_n(x_h) - P{H >= h + 1}, to within p^n.

    Everything that can be smaller than a float stays a logarithm (x_h is, for n = 100,000).
    """
    q = 1.0 - p
    a, b = log(2 * p), log(2 * q)
    counts = np.arange(n + 1)
    log_fair = np.logaddexp.accumulate(
        stats.binom.logpmf(counts, n, 0.5)
    )  # P{tails <= j}, fair coin
    p_cdf = stats.binom.cdf(counts, n, q)  # P{tails <= j} under p
    more = stats.binom.sf(counts, n, p)  # P{H >= h + 1}
    logx = -(counts * a + (n - counts) * b)
    gap = 0.0
    for h in np.flatnonzero(logx < 0):
        J = int(np.searchsorted(log_fair, logx[h], side="right"))  # x in [F(J-1), F(J))
        phi_n = p_cdf[J - 1] if J > 0 else 0.0
        if J <= n:  # the tickets with J tails that the rest of the money pays for
            each = (n - J) * a + J * b
            phi_n += np.exp(logx[h] + each) - (
                np.exp(log_fair[J - 1] + each) if J > 0 else 0.0
            )
        gap = max(gap, min(1.0, phi_n) - more[h])
    # the last flat stretch [x_h, 1): phi_n climbs to 1 - q^n just below the goal
    h_end = next(h for h in range(n + 1) if h * a + (n - h) * b > 0)
    return float(max(gap, 1.0 - q**n - stats.binom.sf(h_end - 1, n, p)))


def heads_needed(p, n, x):
    """Fewest heads in n plays that carry Lambda* from x to 1."""
    a, b = log(2 * p), log(2 * (1 - p))
    return max(0, ceil((-log(x) - n * b) / (a - b) - 1e-12))
