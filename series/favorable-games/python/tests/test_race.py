"""Section 3's race and Hayes's counterexample to (5.18), in exact arithmetic."""

import json
from fractions import Fraction as F
from math import gcd, log

import numpy as np
import pytest
from favgames import kelly as K
from favgames import race as R
from favgames.paths import CACHE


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


def test_thresholds_above_one_half_need_no_less():
    for k in range(181, 360):  # 14/3 up to xi0 = 2/3, then 5, then 6 (Kelly throughout)
        need = F(14, 3) if F(k, 360) <= F(2, 3) else 5 if F(k, 360) <= F(7, 9) else 6
        assert R.hayes_threshold_T(F(7, 18), F(k, 360)) == need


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


# --- (5.18) at even money, by hand on the golden coin ----------------------------------------


def test_the_golden_start_lies_halfway_between_two_landing_places():
    phi = 2 * R.GOLDEN_P
    win, lose = phi / 2, phi**-3  # 0.809, where a lost bet to the goal leaves 1 / phi
    assert R.GOLDEN_START == pytest.approx((win + lose) / 2, abs=1e-14)
    assert 2 * win - 1 == pytest.approx(1 / phi, abs=1e-14)
    assert R.golden_rung() == pytest.approx(1 + 3 / 5**0.5, abs=1e-12)


def test_every_threshold_strategy_loses_on_the_golden_coin_at_even_money():
    q, s, x = 1 - R.GOLDEN_P, R.golden_rung(), R.GOLDEN_START
    # the four cases of the post's table, and where each ends
    cases = [
        (x, 1 + q * (6 * s + 1 + q * s)),
        (0.5 + (2 * R.GOLDEN_P) ** -2 / 2, s + 1 + q * (1 + q * 2 * s)),
        (x * 2 * R.GOLDEN_P, s + 1 + q * s),
        (1.0, 2 * s),
    ]
    for xi0 in np.linspace(0.5, 1, 2001)[1:]:
        need = next(T for top, T in cases if xi0 <= top)
        assert R.golden_threshold_T(x, xi0) == pytest.approx(need, abs=1e-9), xi0
    best = min(T for _, T in cases)
    phi = 2 * R.GOLDEN_P
    trick = R.golden_first_bet_T(x, phi / 4 - phi**-3 / 2, then_xi0=0.8)
    assert trick == pytest.approx(1 + R.GOLDEN_P * (1 + q * s) + q * 3 * s, abs=1e-9)
    assert best == pytest.approx(3.7034, abs=1e-4) and trick == pytest.approx(
        3.5125, abs=1e-4
    )
    assert best - trick == pytest.approx(q, abs=1e-9)


def test_the_golden_race_times_agree_with_simulated_races():
    rng = np.random.default_rng(5)
    p, x0, up = R.GOLDEN_P, R.GOLDEN_START, 2 * R.GOLDEN_P
    z0 = up / 4 - up**-3 / 2
    for first, need in ((None, 3.70344), (z0, 3.51246)):
        x, plays = np.full(200_000, x0), np.zeros(200_000)
        racing, toss = np.ones(len(x), bool), 0
        while racing.any():
            at = x[racing]
            stake = np.where(at >= 0.65, 1 - at, (2 * p - 1) * at)  # threshold 0.65
            if first is not None:
                stake = (
                    np.full(len(at), first)
                    if toss == 0
                    else np.where(at >= 0.8, 1 - at, (2 * p - 1) * at)
                )
            head = rng.random(len(at)) < p
            x[racing] = at + np.where(head, stake, -stake)
            plays[racing] += 1
            racing, toss = x < 1 - 1e-9, toss + 1
        assert abs(plays.mean() - need) < 5 * plays.std() / np.sqrt(len(plays))


def test_on_the_golden_coin_one_odd_bet_can_beat_kelly_to_a_far_goal():
    # stake half the fortune once, then play Kelly: faster whenever the goal sits just
    # above a rung, so Theorem 1's limit cannot hold on a lattice coin
    p, up, s = R.GOLDEN_P, 2 * R.GOLDEN_P, R.golden_rung()
    for rung in (30, 60, 90):
        goal = up ** (rung + 0.1)
        kelly = np.ceil(log(goal) / log(up)) * s
        after = {w: np.ceil(log(goal / w) / log(up)) * s for w in (1.5, 0.5)}
        odd = 1 + p * after[1.5] + (1 - p) * after[0.5]
        assert kelly - odd == pytest.approx(0.447, abs=0.001)


# --- the exact race (Part 6) ---------------------------------------------------------------

P = 0.6
MU = float(K.coin_growth_star(P))
MILLION = log(1e6)


@pytest.fixture(scope="module")
def million():
    """The four bettors Part 6 races from $1 to $1,000,000 on the 60% coin."""
    bettors = {
        "kelly": R.kelly(P),
        "two-coin": R.learner("twocoin", P),
        "plug-in": R.learner("plugin", P),
        "30%": R.fixed(P, 0.3),
    }
    return {name: R.race(b, P, MILLION) for name, b in bettors.items()}


def test_the_race_times_the_post_quotes(million):
    expect = {"kelly": 690.27, "two-coin": 724.69, "plug-in": 818.76, "30%": 944.80}
    for name, plays in expect.items():
        assert million[name].plays == pytest.approx(plays, abs=0.006), name
    assert million["kelly"].sd == pytest.approx(259.2, abs=0.1)


def test_breimans_3_7_time_is_climb_plus_overshoot_plus_shortfalls(million):
    # the shortfalls are added up bet by bet inside the race, not read off the formula
    for name, r in million.items():
        assert r.plays == pytest.approx(
            (MILLION + r.overshoot + r.shortfall) / MU, rel=1e-9
        ), name
    assert million["kelly"].shortfall == 0


def test_no_strategy_beats_the_floor_and_kelly_is_within_3_3(million):
    floor = MILLION / MU
    assert floor == pytest.approx(686.13, abs=0.005)
    kelly = million["kelly"].plays
    assert kelly - floor == pytest.approx(million["kelly"].overshoot / MU)
    assert kelly - floor < log(1.2) / MU < 9.06
    for r in million.values():
        assert r.plays > floor


def test_theorem_1_the_two_coin_learners_delay_tends_to_log_2_over_mu():
    limit = log(2) / MU
    assert limit == pytest.approx(34.42, abs=0.005)
    delays = []
    for goal in (1e3, 1e6, 1e9, 1e12):
        y = log(goal)
        kelly = R.race(R.kelly(P), P, y).plays
        delays.append(R.race(R.learner("twocoin", P), P, y).plays - kelly)
    assert all(abs(d - limit) < 0.1 for d in delays)


def test_theorem_1_the_plug_in_learners_delay_keeps_growing():
    delays = [
        R.race(R.learner("plugin", P), P, log(g)).plays
        - R.race(R.kelly(P), P, log(g)).plays
        for g in (1e3, 1e6, 1e9, 1e12)
    ]
    assert np.all(np.diff(delays) > 5)


def test_kellys_overshoot_settles_on_the_renewal_limit():
    limit = R.overshoot_limit(P)
    assert limit / MU == pytest.approx(4.122, abs=0.001)
    for goal in (1e6, 1e9, 1e12):
        assert R.race(R.kelly(P), P, log(goal)).overshoot == pytest.approx(
            limit, abs=6e-4
        )


def test_on_the_golden_coin_the_delay_never_settles():
    p = R.GOLDEN_P
    mu = float(K.coin_growth_star(p))
    span = log(2 * p)
    delays = set()
    for y in np.arange(3.0, 12.0, 0.37):
        kelly = R.race(R.kelly(p), p, y).plays
        assert kelly == pytest.approx(np.ceil(y / span) * span / mu, rel=1e-9)
        two = R.race(R.learner("twocoin", p), p, y).plays
        spans = (two - kelly) * mu / span
        assert spans == pytest.approx(
            round(spans), abs=1e-3
        )  # its lead has all but settled
        delays.add(round(spans))
    assert delays == {1, 2}  # whole spans, while log 2 / span = 1.44
    assert log(2) / span == pytest.approx(1.44, abs=0.005)


def test_the_exact_race_agrees_with_simulated_races():
    y = log(100)
    exact = R.race(R.kelly(P), P, y)
    plays, over = R.kelly_hitting(P, y, n_paths=20_000, seed=3)
    assert abs(plays.mean() - exact.plays) < 5 * exact.sd / np.sqrt(len(plays))
    assert abs(over.mean() - exact.overshoot) < 5 * over.std() / np.sqrt(len(over))


# --- Breiman's conjecture on the even-money coin -------------------------------------------


@pytest.fixture(scope="module")
def coarse_grid():
    b = R.BestRace(P, 1000, 50)
    T, stake = b.best()
    return b, T, stake


def test_best_race_lies_between_the_floor_and_kelly(coarse_grid):
    b, T, _ = coarse_grid
    for i in range(b.C, b.G):
        assert T[i] >= -log(i / b.G) / MU - 1e-6
    for x in (0.1, 0.3, 0.5, 0.7, 0.9):
        kelly = R.race(R.kelly(P), P, -log(x)).plays
        assert T[round(x * b.G)] < kelly - 1


def test_every_threshold_strategy_loses_to_the_best(coarse_grid):
    b, T, _ = coarse_grid
    values = np.array([b.threshold(k / b.G) for k in range(b.G // 2 + 1, b.G, 5)])
    loss = values[:, b.C : b.G] - T[b.C : b.G]
    assert loss.min() > -1e-6  # no threshold strategy beats the best
    at = round(0.644 * b.G) - b.C
    assert (
        loss[:, at].min() > 0.1
    )  # and from 0.644 of the goal each loses over 0.1 play


def test_the_cached_run_matches_a_fresh_coarse_grid(coarse_grid):
    b, T, _ = coarse_grid
    cached = json.loads((CACHE / "race-best.json").read_text())
    assert cached["grids_differ"] < 0.002
    for x, plays in cached["fine"]["quoted"].items():
        assert T[round(float(x) * b.G)] == pytest.approx(plays, abs=0.03), x
    assert cached["fine"]["per_start_worst"] == pytest.approx(0.129, abs=0.001)
    assert cached["fine"]["plays_from_1e_6"] == pytest.approx(686.19, abs=0.005)
    # Breiman's guess with the best single threshold, from $1 to $1,000,000
    assert cached["fine"]["threshold_from_1e_6"] == pytest.approx(686.28, abs=0.01)
    assert cached["fine"]["bets_to_goal_from"] == pytest.approx(0.778, abs=0.002)
    # races whose fortunes are not rounded to a grid find the same largest gap
    sim = cached["simulated"]
    assert sim["se"] < 0.004
    assert abs(sim["gap"] - cached["fine"]["single_worst"]) < 4 * sim["se"]
