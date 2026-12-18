"""Section 3's race to a goal, and the conjecture (5.18).

* Under Lambda* on the even-money coin the log-fortune is a random walk with steps
  log 2p (probability p) and log 2q (probability q). N(y) is the first n at which it has
  climbed y. When the two steps are commensurable (the walk is *lattice*) the overshoot
  past y cycles with y; when they are not, it settles to a limit law (Prop. 4).
* Hayes (2011) disproved (5.18) in a game that pays 2:1 with p = 2/3, where Kelly stakes
  half the fortune, so the fortune exactly doubles or halves. Everything about that game
  below is exact rational arithmetic.
"""

from __future__ import annotations

from fractions import Fraction
from math import gcd

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve

# --- lattice or not -----------------------------------------------------------------------


def lattice_witness(m, n, max_exp=40):
    """For p = m/n, look for positive integers a, b with (2p)^b (2q)^a = 1, which would make
    log(2p)/log(2q) = -a/b rational (a lattice walk). Returns (a, b) or None.

    No witness exists for rational p != 1/2: clearing denominators gives
    (2m)^b (2(n-m))^a = n^(a+b); every prime factor of n divides neither m nor n - m, so
    n is a power of 2, then m and n - m are odd, forcing m = n - m = 1 and p = 1/2.
    """
    if gcd(m, n) != 1:
        raise ValueError("p = m/n must be in lowest terms")
    for a in range(1, max_exp + 1):
        for b in range(1, max_exp + 1):
            if (2 * m) ** b * (2 * (n - m)) ** a == n ** (a + b):
                return a, b
    return None


GOLDEN_P = (
    1 + 5**0.5
) / 4  # 2p = golden ratio phi, 2q = 1/phi^2: a lattice walk with span log phi


def kelly_hitting(p, y, n_paths, seed, max_steps=1_000_000):
    """First passage of Lambda*'s log-fortune above y > 0 on the even-money coin.

    Returns (N, overshoot): the number of plays and how far past y the walk landed.
    """
    rng = np.random.default_rng(seed)
    up, down = np.log(2 * p), np.log(2 * (1 - p))
    pos = np.zeros(n_paths)
    N = np.zeros(n_paths, dtype=np.int64)
    alive = np.ones(n_paths, dtype=bool)
    for _ in range(max_steps):
        k = int(alive.sum())
        if k == 0:
            break
        idx = np.flatnonzero(alive)
        pos[idx] += np.where(rng.random(k) < p, up, down)
        N[idx] += 1
        alive[idx[pos[idx] >= y]] = False
    if alive.any():
        raise RuntimeError("some paths never crossed y")
    return N, pos - y


# --- Hayes's game: pays 2:1, p = 2/3 ------------------------------------------------------

HAYES_P = Fraction(2, 3)


def hayes_threshold_T(x, xi0, max_chain=10_000):
    """Expected plays to reach 1 from x under Breiman's conjectured strategy in Hayes's game:
    below xi0 stake half the fortune (Kelly: it doubles or halves), at or above xi0 bet to 1
    (stake (1 - y)/2, so a win lands exactly on 1 and a loss on (3y - 1)/2).

    Each fortune has one successor that is not the goal: a loss from y >= xi0, or, below xi0,
    the first doubling y 2^d >= xi0. A lattice walk with up-probability 2/3 needs 3d plays on
    average to climb d levels, with no overshoot. So T(y) = c(y) + a(y) T(next(y)), and the
    chain either reaches 1, cycles (solved in closed form), or wanders on forever. In the
    last case every bet-to-1 step multiplies the weight of what follows by 1/3, so the
    chain is cut once that weight is below 1e-40; the result is then exact to ~1e-35.
    The values the tests and posts quote (14/3, 13/3, ...) all close exactly.
    """
    x, xi0 = Fraction(x), Fraction(xi0)
    if xi0 <= Fraction(1, 3):
        raise ValueError("betting to 1 below 1/3 stakes more than the fortune")
    chain, seen = [], {}
    y = x
    weight = Fraction(1)
    cut = Fraction(1, 10**40)
    while y < 1 and y not in seen and weight > cut:
        seen[y] = len(chain)
        if y >= xi0:
            nxt, c, a = (3 * y - 1) / 2, Fraction(1), Fraction(1, 3)
        else:
            d, nxt = 0, y
            while nxt < xi0:
                nxt, d = 2 * nxt, d + 1
            c, a = Fraction(3 * d), Fraction(1)
        chain.append((c, a))
        weight *= a
        y = nxt
        if len(chain) > max_chain:
            raise RuntimeError("chain too long")
    if y >= 1 or y not in seen:
        after = Fraction(0)
    else:  # y repeats chain[j]: T_j = C + A T_j around the cycle
        j = seen[y]
        C, A = Fraction(0), Fraction(1)
        for c, a in chain[j:]:
            C += A * c
            A *= a
        after = C / (1 - A)
    for c, a in reversed(chain):
        after = c + a * after
    return after


def hayes_first_bet_T(x, z, then_xi0=Fraction(1, 2)):
    """Stake z first, then follow the threshold strategy with xi0 = then_xi0."""
    x, z = Fraction(x), Fraction(z)
    win, lose = x + 2 * z, x - z
    t_win = Fraction(0) if win >= 1 else hayes_threshold_T(win, then_xi0)
    return 1 + HAYES_P * t_win + (1 - HAYES_P) * hayes_threshold_T(lose, then_xi0)


def hayes_policy_iteration(G=9 * 2**9, cutoff=None, max_iter=200):
    """Least expected plays to reach 1 in Hayes's game, over stakes on the grid {i/G}.

    Below the cutoff (default G/64) the strategy is Kelly, whose doubling-or-halving walk
    reaches the first level >= cutoff after exactly 3d plays on average. That is exact for
    every i (doubling keeps i/G on the grid), and it makes the answer an upper bound on the
    true optimum that loses almost nothing: Kelly is optimal at the dyadic points 2^-k.
    Returns (T, stake): arrays over i = 0..G, with T[i] = inf below the cutoff unused.
    """
    p = 2.0 / 3.0
    q = 1.0 - p
    C = G // 64 if cutoff is None else cutoff
    states = np.arange(C, G)  # decision states
    S = len(states)

    def lift(j):
        """Map fortunes j (array, 0 < j < G) to (extra plays, state index >= C)."""
        j = np.asarray(j, dtype=np.int64).copy()
        extra = np.zeros_like(j, dtype=float)
        low = j < C
        while low.any():
            j[low] *= 2
            extra[low] += 3.0
            low = j < C
        return extra, j

    def evaluate(z):
        win = np.minimum(G, states + 2 * z)
        extra, lose = lift(states - z)
        rows = np.arange(S)
        A = sparse.lil_matrix((S, S))
        A.setdiag(1.0)
        rhs = 1.0 + q * extra
        w_in = win < G
        A[rows[w_in], win[w_in] - C] = -p
        lose_cols = lose - C
        for r_, c_ in zip(rows, lose_cols, strict=True):
            A[r_, c_] -= q
        return spsolve(A.tocsr(), rhs)

    # start from the threshold strategy with xi0 = 1/2: proper, never ruined
    z = np.where(states >= G // 2, (G - states + 1) // 2, states // 2)
    z = np.maximum(z, 1)
    for _ in range(max_iter):
        T = evaluate(z)
        full = np.full(G + 1, np.inf)
        full[C:G] = T
        full[G] = 0.0
        best_val = np.full(S, np.inf)
        best_z = z.copy()
        for cand in range(1, (G + 1) // 2 + 1):
            ok = cand < states  # a loss must leave something
            if not ok.any():
                continue
            s = states[ok]
            win = np.minimum(G, s + 2 * cand)
            extra, lose = lift(s - cand)
            val = 1.0 + p * full[win] + q * (extra + full[lose])
            better = val < best_val[ok] - 1e-12
            idx = np.flatnonzero(ok)[better]
            best_val[idx] = val[better]
            best_z[idx] = cand
        # keep the current stake on ties so the iteration terminates
        cur = (
            1.0
            + p * full[np.minimum(G, states + 2 * z)]
            + q * (lift(states - z)[0] + full[lift(states - z)[1]])
        )
        keep = best_val >= cur - 1e-12
        best_z[keep] = z[keep]
        if np.array_equal(best_z, z):
            break
        z = best_z
    T = evaluate(z)
    full_T = np.full(G + 1, np.inf)
    full_T[C:G] = T
    full_T[G] = 0.0
    stake = np.zeros(G + 1, dtype=np.int64)
    stake[C:G] = z
    return full_T, stake
