"""Section 3's race to a goal, and the conjecture (5.18).

* Under Lambda* on the even-money coin the log-fortune is a random walk with steps
  log 2p (probability p) and log 2q (probability q). N(y) is the first n at which it has
  climbed y. When the two steps are commensurable (the walk is *lattice*) the overshoot
  past y cycles with y; when they are not, it settles to a limit law (Prop. 4).
* Hayes (2011) disproved (5.18) in a game that pays 2:1 with p = 2/3, where Kelly stakes
  half the fortune, so the fortune exactly doubles or halves. Everything about that game
  below is exact rational arithmetic.
* The same trick disproves it at even money, on the golden (lattice) coin: from
  ``GOLDEN_START`` every threshold strategy needs 3.703 plays or more, and a first stake
  that lands every first loss on a rung needs 3.512 (``golden_threshold_T``).
* ``race`` computes the law of the race time exactly for any bettor whose log-fortune
  depends only on the counts of heads and tails: Kelly, a fixed stake, and Part 5's two
  learners. ``BestRace`` finds the fewest average plays any strategy can need, on a grid.

Breiman writes N(y) for the race time to a climb of y, and T(x) for the time to a fortune x;
the posts write tau(y), Part 4's letter for a stopping time.
"""

from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction
from math import gcd
from typing import NamedTuple

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve

from favgames import kelly as K
from favgames import learners as Lr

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


# --- the race, exactly --------------------------------------------------------------------


class Bettor(NamedTuple):
    """A bettor whose log-fortune and next bet depend only on the counts so far."""

    climb: Callable  # (heads, tails) -> log(S_n / S_0)
    shortfall: Callable  # (heads, tails) -> mu* - mu(the bet placed next)


def kelly(p):
    up = np.log(2 * p)
    zero = lambda h, t: np.zeros(np.shape(h))  # noqa: E731
    if p == GOLDEN_P:  # steps of +1 and -2 spans, kept exact on the lattice
        return Bettor(lambda h, t: up * (h - 2.0 * t), zero)
    down = np.log(2 * (1 - p))
    return Bettor(lambda h, t: up * h + down * t, zero)


def fixed(p, f):
    """Stakes the fraction f on heads at every toss."""
    up, down = np.log1p(f), np.log1p(-f)
    short = float(K.coin_growth_star(p) - K.coin_growth(f, p))
    return Bettor(
        lambda h, t: up * h + down * t, lambda h, t: np.full(np.shape(h), short)
    )


def learner(name, p):
    """Part 5's learners: their climb is Kelly's minus Kelly's log lead."""
    k = kelly(p)
    return Bettor(
        lambda h, t: k.climb(h, t) - Lr.log_lead(name, h + t, h, p),
        lambda h, t: Lr.kl_from_gap(p, Lr.belief_gap(name, h + t, h, p)),
    )


class Race(NamedTuple):
    plays: float  # the average race time, E tau(y)
    sd: float  # its standard deviation
    overshoot: float  # the average of log(S_tau/S_0) - y
    shortfall: float  # the average of D_1 + ... + D_tau
    over: np.ndarray  # the overshoot's values
    chance: np.ndarray  # and their chances
    unfinished: float  # chance still racing when the sum was cut off


def race(bettor, p, y, tol=1e-13, max_plays=1_000_000):
    """The law of tau(y), the first play after which the log-fortune has climbed y or more.

    ``alive[i]`` is the chance of lo + i heads in n tosses without having reached the goal
    at any toss. A toss spreads it, and what lands at or above y finishes the race.
    """
    q = 1 - p
    alive, lo, n = np.array([1.0]), 0, 0
    plays = second = past = short = 0.0
    over, chance = [], []
    while n < max_plays:
        h = lo + np.arange(len(alive))
        short += float(alive @ bettor.shortfall(h, n - h))
        n += 1
        step = np.zeros(len(alive) + 1)
        step[:-1] += q * alive
        step[1:] += p * alive
        h = lo + np.arange(len(step))
        climb = bettor.climb(h, n - h)
        done = climb >= y
        if done.any():
            mass, beyond = step[done], climb[done] - y
            plays += n * mass.sum()
            second += n * n * mass.sum()
            past += float(mass @ beyond)
            over.append(beyond)
            chance.append(mass)
            step[done] = 0.0
        if step.sum() < tol:
            break
        keep = np.flatnonzero(step > 1e-20)
        lo += int(keep[0])
        alive = step[keep[0] : keep[-1] + 1]
    else:
        raise RuntimeError("the race was cut off before it finished")
    return Race(
        float(plays),
        float(np.sqrt(max(second - plays**2, 0.0))),
        past,
        short,
        np.concatenate(over),
        np.concatenate(chance),
        float(step.sum()),
    )


def overshoot_limit(p):
    """The average of Proposition 4's limit law for Kelly's overshoot: E[H^2] / (2 E[H]),
    with H the height at which the log-fortune first climbs above 0.

    On a lattice coin the overshoot never settles, so there is no limit.
    """
    if p == GOLDEN_P:
        raise ValueError("a lattice coin's overshoot has no limit law")
    r = race(kelly(p), p, 1e-12)
    H = r.over + 1e-12
    return float(r.chance @ H**2 / (2 * r.chance @ H))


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


# --- the golden coin: race times by hand at even money ---------------------------------------

GOLDEN_START = (
    5 * 5**0.5 - 7
) / 8  # 0.52254 of the goal, halfway between phi^-3 and phi / 2


def golden_rung():
    """Average plays Kelly takes to climb one rung of the golden coin's ladder: it goes up
    one with chance p and down two with chance q, so 1 / (p - 2q) = 1 + 3 / sqrt 5.
    """
    return 1 / (GOLDEN_P - 2 * (1 - GOLDEN_P))


def golden_threshold_T(x, xi0):
    """Average plays from the share x of the goal under Breiman's conjectured strategy.

    Kelly climbs one rung at a time and falls two, so from x < xi0 it always lands on the
    first rung of x's own ladder at or above xi0. From x >= xi0 the bet to the goal leaves
    2x - 1 after a loss. So each fortune has one successor that is not the goal, and what
    follows a loss carries the weight q = 0.19: the chain is cut at a weight of 1e-17.
    """
    if not 0.5 < xi0 <= 1:
        raise ValueError("at even money, betting to the goal from half of it risks all")
    rung, up, eps = golden_rung(), 2 * GOLDEN_P, 1e-12
    plays, weight = 0.0, 1.0
    while weight > 1e-17 and x < 1 - eps:
        while x < xi0 - eps:
            x *= up
            plays += weight * rung
        if x < 1 - eps:
            plays += weight
            weight *= 1 - GOLDEN_P
            x = 2 * x - 1
    return plays


def golden_first_bet_T(x, z, then_xi0):
    """Stake z first, then follow the threshold strategy with threshold then_xi0."""
    win, lose = golden_threshold_T(x + z, then_xi0), golden_threshold_T(x - z, then_xi0)
    return 1 + GOLDEN_P * win + (1 - GOLDEN_P) * lose


# --- the fewest average plays on the even-money coin ----------------------------------------


class BestRace:
    """The fewest average plays any strategy needs to multiply a fortune up to the goal.

    Fortunes are i/G of the goal. From i/G with C <= i < G any stake j/G is allowed, so
    every move stays on the grid; stakes past the one that lands a win on the goal only
    add to the loss. Below C/G the bettor plays Kelly until the fortune is back at C/G,
    where the value is read between grid points by linear interpolation. Both restrict
    the choice of bets, so up to the interpolation the answers are upper bounds on the
    true least average; tests and the cached run compare two grids.
    """

    def __init__(self, p, G, C):
        self.p, self.q, self.G, self.C = p, 1 - p, G, C
        self.low_plays = np.full(C, np.inf)  # from i/G to C/G by Kelly; 0 is ruin
        rows, cols, w = [], [], []
        for i in range(1, C):
            r = race(kelly(p), p, np.log(C / i))
            self.low_plays[i] = r.plays
            x = np.minimum(C * np.exp(r.over), G - 1)
            j = np.minimum(np.floor(x).astype(int), G - 2)
            part = x - j
            share = r.chance / r.chance.sum()
            for jj, ff, ss in zip(j, part, share, strict=True):
                rows += [i, i]
                cols += [jj, jj + 1]
                w += [(1 - ff) * ss, ff * ss]
        self.low_weights = sparse.csr_matrix((w, (rows, cols)), shape=(C, G + 1))

    def _with_low(self, T):
        T[: self.C] = self.low_plays + self.low_weights @ T
        T[0] = np.inf
        return T

    def value(self, stake):
        """Average plays to the goal from every i/G, staking stake[i - C]/G at i/G."""
        G, C, p, q = self.G, self.C, self.p, self.q
        i = np.arange(C, G)
        r = np.arange(len(i))
        win, lose = i + stake, i - stake
        rows, cols, vals = [r], [r], [np.ones(len(i))]
        m = win < G
        rows.append(r[m])
        cols.append(win[m] - C)
        vals.append(np.full(m.sum(), -p))
        m = lose >= C
        rows.append(r[m])
        cols.append(lose[m] - C)
        vals.append(np.full(m.sum(), -q))
        rhs = np.ones(len(i))
        low = ~m
        rhs[low] += q * self.low_plays[lose[low]]
        W = self.low_weights[lose[low]][:, C:G].tocoo()
        rows.append(r[low][W.row])
        cols.append(W.col)
        vals.append(-q * W.data)
        A = sparse.csc_matrix(
            (np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
            shape=(len(i), len(i)),
        )
        T = np.zeros(G + 1)
        T[C:G] = spsolve(A, rhs)
        return self._with_low(T)

    def kelly_stakes(self):
        i = np.arange(self.C, self.G)
        return np.maximum(1, np.round((2 * self.p - 1) * i).astype(int))

    def threshold(self, xi0):
        """Breiman's conjectured form: Kelly below xi0, from there on bet to the goal."""
        if xi0 <= 0.5:
            raise ValueError(
                "at even money, betting to the goal from half of it risks all"
            )
        i = np.arange(self.C, self.G)
        stake = self.kelly_stakes()
        up = i >= xi0 * self.G - 1e-9
        stake[up] = self.G - i[up]
        return self.value(stake)

    def one_play(self, T, stake):
        """The average plays if every state stakes `stake` once, then does as T does."""
        i = np.arange(self.C, self.G)
        Tw = np.concatenate([T[: self.G], np.zeros(self.G + 1)])
        return 1 + self.p * Tw[i + stake] + self.q * T[i - stake]

    def best(self, tie=1e-11, max_iter=100):
        """Policy iteration: value the current stakes, improve each, until none changes."""
        G, C = self.G, self.C
        i = np.arange(C, G)
        stake = self.kelly_stakes()
        up = i >= 0.75 * G
        stake[up] = G - i[up]
        stake = np.minimum(stake, i - 1)
        for _ in range(max_iter):
            T = self.value(stake)
            Tw = np.concatenate([T[:G], np.zeros(G + 1)])
            best = self.one_play(T, stake)
            new = stake.copy()
            for j in range(1, G // 2 + 1):
                i0 = max(C, j + 1)
                if i0 >= G:
                    break
                val = 1 + self.p * Tw[i0 + j : G + j] + self.q * T[i0 - j : G - j]
                seg = slice(i0 - C, G - C)
                better = val < best[seg] - tie
                best[seg] = np.where(better, val, best[seg])
                new[seg] = np.where(better, j, new[seg])
            if np.array_equal(new, stake):
                return T, stake
            stake = new
        raise RuntimeError("policy iteration did not settle")

    def near_best_stakes(self, T, slack):
        """The smallest and largest stake from each state whose one-play value is within
        `slack` plays of the best, and the one among them closest to Kelly's.
        """
        G, C = self.G, self.C
        i = np.arange(C, G)
        Tw = np.concatenate([T[:G], np.zeros(G + 1)])
        target = (2 * self.p - 1) * i
        lo = np.zeros(len(i), int)
        hi = np.zeros(len(i), int)
        near = np.zeros(len(i), int)
        for a, state in enumerate(i):
            j = np.arange(1, min(state - 1, G - state) + 1)
            val = 1 + self.p * Tw[state + j] + self.q * T[state - j]
            ok = j[val <= val.min() + slack]
            lo[a], hi[a] = ok[0], ok[-1]
            near[a] = ok[np.argmin(np.abs(ok - target[a]))]
        return lo, hi, near

    def plays_from(self, x, T):
        """Average plays from a fortune x < C/G: Kelly up to C/G, then as T does."""
        r = race(kelly(self.p), self.p, np.log(self.C / self.G / x))
        land = self.C * np.exp(r.over)
        return float(
            r.plays + r.chance @ np.interp(land, np.arange(self.G), T[: self.G])
        )
