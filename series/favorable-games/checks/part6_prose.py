"""Recompute every number Part 6's prose and captions write by hand, next to the text that quotes it.

The lab's tiles and the widget's panels are checked by widgets/check_part6.mjs. The numbers
about the fastest strategy come from cache/race-best.json, which favgames.runs.race_best
writes and tests/test_race.py checks against a fresh grid.
"""

import json
import math
import re
from fractions import Fraction as F
from pathlib import Path

import numpy as np
from favgames import kelly as K
from favgames import race as Rc
from favgames.paths import CACHE

POST = Path(__file__).resolve().parents[3] / "posts/favorable-games-race/index.qmd"
TEXT = re.sub(r"\s+", " ", POST.read_text())
EDITION = (Path(__file__).resolve().parents[1] / "edition/index.qmd").read_text()
ln = math.log
rows = []


def say(text, value, quoted, tol):
    ok = abs(value - quoted) <= tol
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {text:<66} {value:.7g}  (prose {quoted})")


def holds(text, ok):
    rows.append(bool(ok))
    print(f"{'ok  ' if ok else 'FAIL'} {text}")


def appears(snippet, count=1):
    n = TEXT.count(re.sub(r"\s+", " ", snippet))
    rows.append(n >= count)
    print(f"{'ok  ' if n >= count else 'FAIL'} in the post: {snippet[:74]}")


p, q = 0.6, 0.4
mu = float(K.coin_growth_star(p))
y = ln(1e6)
kelly = Rc.race(Rc.kelly(p), p, y)
best = json.loads((CACHE / "race-best.json").read_text())
fine, coarse = best["fine"], best["coarse"]

# --- the opening -----------------------------------------------------------------------------
say("Kelly's average race time, $1 to $1,000,000", kelly.plays, 690.3, 0.05)
say("the floor", y / mu, 686.1, 0.05)
say("the fastest strategy", fine["plays_from_1e_6"], 686.2, 0.05)
say("Kelly's growth rate", mu, 0.0201, 5e-5)
say("... to three figures more", mu, 0.0201355, 5e-8)
say("log 1,000,000", y, 13.8155, 5e-5)
say("13.8155/0.0201355", 13.8155 / 0.0201355, 686.1, 0.05)
appears(
    "takes 690.3 tosses on average. Breiman's race formula shows that no strategy can take fewer than 686.1"
)
appears("$13.8155/0.0201355 = 686.1$ tosses")

# --- the climb and the overshoot ---------------------------------------------------------------
say("log 1.2", ln(1.2), 0.182, 5e-4)
say("-log 0.8", -ln(0.8), 0.223, 5e-4)
rng = np.random.default_rng(1961)
ends = []
for _ in range(3):
    climb = np.where(rng.random(4_000) < p, ln(1.2), ln(0.8)).cumsum()
    last = int(np.argmax(climb >= y))
    ends.append(
        (last + 1, round(math.exp(climb[last - 1])), round(math.exp(climb[last])))
    )
holds(
    f"the three races end at tosses 483, 637 and 1,006: {sorted(ends)}",
    sorted(e[0] for e in ends) == [483, 637, 1006],
)
holds(
    "the second goes from $964,440 to $1,157,328", ends[1] == (637, 964_440, 1_157_328)
)
going, n, at = np.array([1.0]), 0, []
while going.sum() > 1e-13:
    n += 1
    going = q * np.append(going, 0) + p * np.append(0, going)
    h = np.arange(n + 1)
    done = ln(1.2) * h + ln(0.8) * (n - h) >= y
    at.append(going[done].sum())
    going[done] = 0
cdf = np.cumsum(at)
by = lambda t: cdf[t - 1]  # noqa: E731  the chance that the race is over by toss t
holds(
    f"half the races are over by toss 643 ({by(642):.4f}, {by(643):.4f})",
    by(642) < 0.5 <= by(643),
)
holds(
    f"nine in ten end between tosses 356 and 1,179 ({by(1179) - by(355):.4f})",
    by(355) < 0.05 <= by(356) and by(1178) < 0.95 <= by(1179),
)
say(
    "the race time spreads by hundreds of tosses (its standard deviation)",
    kelly.sd,
    259,
    0.5,
)
land = np.exp(kelly.over)
say(
    "Kelly finishes with $1,088,467 on average",
    1e6 * float(kelly.chance @ land),
    1_088_467,
    0.5,
)
holds("... and between $1,000,000 and $1,200,000", land.min() >= 1 and land.max() < 1.2)

# --- fixed stakes --------------------------------------------------------------------------------
t = {f: Rc.race(Rc.fixed(p, f), p, y) for f in (0.1, 0.2, 0.3)}
for f, r in t.items():
    speed = p * ln(1 + f) + q * ln(1 - f)
    holds(
        f"stake {f:.0%}: race time {r.plays:.4f} = (y + overshoot)/speed",
        abs((y + r.overshoot) / speed - r.plays) < 1e-6,
    )
holds(
    "the 10% stake lands closest to the goal",
    t[0.1].overshoot < t[0.2].overshoot < t[0.3].overshoot,
)
say(
    "Kelly is about 230 tosses sooner than the 10% stake",
    t[0.1].plays - t[0.2].plays,
    230,
    5,
)
holds(
    "Kelly's stake has the highest speed of the three",
    mu > K.coin_growth(0.1, p) and mu > K.coin_growth(0.3, p),
)

# --- the bill ------------------------------------------------------------------------------------
rivals = {
    "two": Rc.learner("twocoin", p),
    "plug": Rc.learner("plugin", p),
    "30": Rc.fixed(p, 0.3),
}
bill = {"kelly": kelly} | {k: Rc.race(b, p, y) for k, b in rivals.items()}
for name, r in bill.items():
    cells = [round(v, 2) for v in (y / mu, r.overshoot / mu, r.shortfall / mu, r.plays)]
    holds(
        f"table row {name}: {cells[0]} + {cells[1]} + {cells[2]} = {cells[3]} to within 0.01",
        abs(sum(cells[:3]) - cells[3]) < 0.0101,
    )
    holds(
        f"... and (3.7) holds exactly for {name}",
        abs((y + r.overshoot + r.shortfall) / mu - r.plays) < 1e-6,
    )
say("the floor, two decimals", y / mu, 686.13, 0.005)
say("Kelly's overshoot at $1,000,000", kelly.overshoot / mu, 4.14, 0.005)
say("log 1.2/mu*", ln(1.2) / mu, 9.05, 0.005)
holds(
    "so it saves less than 9.05 tosses: no, less than log 1.2/mu* = 9.0547 (rounded)",
    ln(1.2) / mu < 9.055,
)
worst = max(
    Rc.race(Rc.kelly(p), p, v).overshoot / mu for v in np.arange(0.005, 8, 0.005)
)
holds(
    f"Kelly's average overshoot costs less than 9.05 tosses at every goal (most: {worst:.2f})",
    worst < 9.05,
)
appears("it saves less than 9.05 tosses on Kelly")

# --- delays --------------------------------------------------------------------------------------
say("log 2/mu*", ln(2) / mu, 34.4, 0.05)
delay = {
    (name, goal): Rc.race(b, p, ln(goal)).plays
    - Rc.race(Rc.kelly(p), p, ln(goal)).plays
    for name, b in rivals.items()
    for goal in (10, 1e6, 1e11, 1e12)
}
for goal in (10, 1e12):
    say(f"two-coin learner's delay at ${goal:,.0f}", delay["two", goal], 34.4, 0.05)
say("plug-in learner's delay at $10", delay["plug", 10], 82, 0.5)
say("... at $1,000,000", delay["plug", 1e6], 128, 0.5)
say("... at $1 trillion", delay["plug", 1e12], 145, 0.5)
say("30% stake: tosses per extra zero", delay["30", 1e12] - delay["30", 1e11], 42, 0.5)
say(
    "... the long-run rate, log 10 (1/mu(0.3) - 1/mu*)",
    ln(10) * (1 / K.coin_growth(0.3, p) - 1 / mu),
    42,
    0.5,
)

# --- records ---------------------------------------------------------------------------------------
first = Rc.race(Rc.kelly(p), p, 1e-12)
J, c = first.over + 1e-12, first.chance
say(
    "a record step is log 1.2 with chance 0.6",
    float(c[np.isclose(J, ln(1.2))].sum()),
    0.6,
    1e-12,
)
holds("... and less otherwise", bool((J[~np.isclose(J, ln(1.2))] < ln(1.2)).all()))
limit = float(c @ J**2 / (2 * c @ J))
say("E J^2/(2 E J)", limit, 0.0830, 5e-5)
say("... in tosses", limit / mu, 4.12, 0.005)
say(
    "the overshoot at $1 trillion agrees",
    Rc.race(Rc.kelly(p), p, ln(1e12)).overshoot,
    limit,
    3e-4,
)

# --- the golden coin ---------------------------------------------------------------------------------
g = Rc.GOLDEN_P
gold = 2 * g
mu_g = float(K.coin_growth_star(g))
say("golden p", g, 0.809, 5e-4)
say("golden factor on a head", gold, 1.618, 5e-4)
say("golden factor on a tail", 2 * (1 - g), 0.382, 5e-4)
say("... is 1/1.618^2", gold**-2, 2 * (1 - g), 1e-12)
say("28 rungs up", gold**28, 710_647, 0.5)
say("29 rungs up", gold**29, 1_149_851, 0.5)
for goal in (8e5, 1e6):
    r = Rc.race(Rc.kelly(g), g, ln(goal))
    say(f"race to ${goal:,.0f} on the golden coin", r.plays, 67.9, 0.05)
    holds(
        "... always ends with $1,149,851",
        np.allclose(goal * np.exp(r.over), 1_149_851, atol=0.01),
    )
for goal, quoted in ((8e5, 43.7), (1e6, 15.0), (1.2e6, 55.0)):
    r = Rc.race(Rc.kelly(g), g, ln(goal))
    say(
        f"the golden bar at ${goal:,.0f}, % past the goal",
        100 * float(r.chance @ np.expm1(r.over)),
        quoted,
        0.05,
    )
    appears(f"{quoted:.1f}%")
span = ln(gold)
say("a factor of 2 is 1.44 rungs", ln(2) / span, 1.44, 0.005)
say("tosses a rung", span / mu_g, 2.34, 0.005)
say("two rungs", 2 * span / mu_g, 4.68, 0.005)
say("the formula's value", ln(2) / mu_g, 3.37, 0.005)
two_g = Rc.learner("twocoin", g)
late = [
    Rc.race(two_g, g, v).plays - Rc.race(Rc.kelly(g), g, v).plays
    for v in np.linspace(ln(1e3), ln(1e12), 120)
]
rungs = np.array(late) / (span / mu_g)
holds(
    "the learner's delay past $1,000 is one rung or two, never between",
    np.allclose(rungs, np.round(rungs), atol=2e-3)
    and set(np.round(rungs)) == {1.0, 2.0},
)


def kelly_from(start, goal):
    """Kelly's average race on the golden coin, from `start` to `goal` dollars."""
    return math.ceil(ln(goal / start) / span - 1e-9) * span / mu_g


for above in (0.05, 0.25, 0.5):  # how far up the gap between two rungs the goal lies
    goal = gold ** (40 + above)
    odd = 1 + g * kelly_from(1.5, goal) + (1 - g) * kelly_from(0.5, goal)
    say(
        "half the fortune once, then Kelly: sooner by",
        kelly_from(1, goal) - odd,
        0.45,
        0.005,
    )
say("Kelly's stake on the golden coin, %", 100 * (2 * g - 1), 61.8, 0.05)
long_race = Rc.race(Rc.kelly(0.9), 0.9, ln(1e12))
tails = 0.1 * long_race.plays  # Wald's identity: tails = chance of a tail x tosses
holds(
    f"at p = 0.90 a race to $1 trillion has seven or eight tails ({tails:.2f})",
    7 <= tails <= 8,
)
holds(
    "p = 3/5, 11/20, 7/10, 9/10 are not lattice",
    all(Rc.lattice_witness(*f) is None for f in ((3, 5), (11, 20), (7, 10), (9, 10))),
)

# --- near the goal: Hayes ------------------------------------------------------------------------------
T = lambda v, xi0=F(1, 2): Rc.hayes_threshold_T(F(v), xi0)  # noqa: E731
for v, want in (
    ("1/2", 3),
    ("1/4", 6),
    ("2/3", 2),
    ("7/9", F(5, 3)),
    ("1/12", 11),
    ("7/36", F(23, 3)),
    ("7/18", F(14, 3)),
):
    holds(f"T({v}) = {want}", T(v) == want)
start = F(7, 18)
holds(
    "to the goal from 7/18: stake 11/36, a loss leaves 1/12",
    (1 - start) / 2 == F(11, 36) and start - F(11, 36) == F(1, 12),
)
holds(
    "Kelly's half from 7/18: a win leaves 7/9, a loss 7/36",
    2 * start == F(7, 9) and start / 2 == F(7, 36),
)
holds(
    "5/36 from 7/18: a win leaves 2/3, a loss 1/4",
    start + 2 * F(5, 36) == F(2, 3) and start - F(5, 36) == F(1, 4),
)
holds("row 1: 1 + 11/3 = 14/3", 1 + F(1, 3) * 11 == F(14, 3))
holds(
    "row 2: T = 1 + (2/3)(5/3) + (1/3)(3 + T) at T = 14/3",
    1 + F(2, 3) * F(5, 3) + F(1, 3) * (3 + F(14, 3)) == F(14, 3),
)
holds(
    "row 3: 1 + 4/3 + 2 = 13/3",
    1 + F(2, 3) * 2 + F(1, 3) * 6 == F(13, 3)
    and Rc.hayes_first_bet_T(start, F(5, 36)) == F(13, 3),
)
grid = [F(1, 3) + F(2, 3) * F(k, 600) for k in range(1, 600)]
holds(
    "thresholds in (1/3, 2/3] give 14/3",
    all(T(start, v) == F(14, 3) for v in grid if v <= F(2, 3)),
)
holds("higher ones give 5 or 6", {T(start, v) for v in grid if v > F(2, 3)} == {5, 6})
appears(
    "Any $\\xi_0$ between 1/3 and 2/3 gives 14/3. A higher one leaves more of the race to Kelly and takes 5 or 6 plays."
)

# --- near the goal: the golden coin ------------------------------------------------------------------------
r, q_g, start = Rc.golden_rung(), 1 - g, Rc.GOLDEN_START
for k, quoted in ((1, 0.618), (2, 0.382), (3, 0.236)):
    say(f"the rung {k} below the goal", gold**-k, quoted, 5e-4)
say("the start", start, 0.5225, 5e-5)
say("the first stake", (g - gold**-3) / 2, 0.2865, 5e-5)
say("a win lands on", start + (g - gold**-3) / 2, 0.809, 5e-4)
say("a loss lands on", start - (g - gold**-3) / 2, 0.236, 5e-4)
say("a lost bet to the goal from there lands on", 2 * g - 1, 0.618, 5e-4)
say("tosses to climb a rung", r, 2.34, 0.005)
say("... exactly 1 + 3/sqrt 5", r, 1 + 3 / 5**0.5, 1e-12)
say("the trick's race", 1 + g * (1 + q_g * r) + q_g * 3 * r, 3.51, 0.005)
say(
    "... agrees with the chain",
    Rc.golden_first_bet_T(start, (g - gold**-3) / 2, 0.8),
    3.51,
    0.005,
)
say("the next stops on the way up", start * gold, 0.845, 5.1e-4)
say("...", start * gold**2, 1.368, 5e-4)
say("a lost bet from 0.5225 leaves", 2 * start - 1, 0.045, 5e-4)
say("... six rungs below 0.809", (2 * start - 1) * gold**6, g, 1e-12)
say("a lost bet from 0.845 leaves", 2 * start * gold - 1, 0.691, 5e-4)
say("a lost bet from 0.691 leaves", 4 * start * gold - 3, gold**-2, 1e-12)
for top, formula, quoted in (
    (0.5225, 1 + q_g * (6 * r + 1 + q_g * r), 3.96),
    (0.6909, r + 1 + q_g * (1 + q_g * 2 * r), 3.70),
    (0.8454, r + 1 + q_g * r, 3.79),
    (1.0, 2 * r, 4.68),
):
    say(f"thresholds up to {top}", formula, quoted, 0.005)
    say("... agrees with the chain", Rc.golden_threshold_T(start, top), formula, 1e-9)
least = min(Rc.golden_threshold_T(start, v) for v in np.linspace(0.5001, 1, 4001))
say("no threshold rule takes fewer than", least, 3.70, 0.005)

# --- near the goal: the 60% coin ---------------------------------------------------------------------------
holds(
    "Kelly stakes $180,000 of $900,000; $100,000 reaches the goal",
    round(0.2 * 900_000) == 180_000,
)
holds("grids of 8,000 and 4,000 steps", fine["G"] == 8000 and coarse["G"] == 4000)
say("the two grids' times differ by at most", best["grids_differ"], 0.0015, 5e-5)
say(
    "from here up the fastest strategy bets to the goal",
    fine["bets_to_goal_from"],
    0.778,
    5e-4,
)
xi, stake = np.array(best["xi"]), np.array(best["stake"])
short = (xi > 0.5) & (xi < fine["bets_to_goal_from"])
say("the stake saws between", stake[short].min(), 0.16, 0.005)
say("... and", stake[short].max(), 0.23, 0.005)
bend = lambda lo, hi: np.abs(stake[(xi >= lo) & (xi < hi)] - 0.2).max()  # noqa: E731
holds(
    f"... less and less the further away the goal is ({bend(0.64, 0.778):.3f}, {bend(0.53, 0.64):.3f}, {bend(0.44, 0.53):.3f}, {bend(0.36, 0.44):.3f}, {bend(0.2, 0.36):.3f})",
    bend(0.64, 0.778)
    > bend(0.53, 0.64)
    > bend(0.44, 0.53)
    > bend(0.36, 0.44)
    > bend(0.2, 0.36),
)
for k, quoted in ((1, 0.833), (2, 0.694), (3, 0.579)):
    say(f"stepping stone 1/1.2^{k}", 1.2**-k, quoted, 5e-4)
stones = np.array([1.2**-k for k in range(14)])
near = lambda v: np.abs(np.log(v)[:, None] - np.log(stones)).min(1)  # noqa: E731
bent = short & (np.abs(stake - 0.2) > 0.002)
better = near(xi[bent] * (1 + stake[bent])) <= near(xi[bent] * 1.2) + 1e-9
holds(
    f"bent stakes mostly land a win nearer a stone than Kelly's ({better.sum()} of {bent.sum()})",
    better.mean() > 0.9,
)
losses = near(xi[bent] * (1 - stake[bent])) <= near(xi[bent] * 0.8) + 1e-9
holds(
    f"... and their losses less often ({losses.sum()} of {bent.sum()})",
    losses.mean() < 0.5,
)
# the jumps: a win under the new stake lands nearer the next stone up than under the old one
up = [
    i
    for i in range(len(xi) - 1)
    if 0.5 < xi[i] < 0.75 and stake[i + 1] - stake[i] > 0.012
]
holds(
    f"at each big jump the win moves up the ladder ({[float(xi[i]) for i in up]})",
    all((1 + stake[i + 1]) * xi[i + 1] > (1 + stake[i]) * xi[i] + 0.008 for i in up)
    and len(up) >= 2,
)
say("fastest strategy from 0.644 of the goal", fine["quoted"]["0.644"], 21.97, 0.005)
say("every threshold loses about 0.13 or more", fine["per_start_worst"], 0.13, 0.002)
say("... at", fine["per_start_worst_at"], 0.644, 5e-4)
say("the closest rule's threshold", fine["xi0"], 0.773, 5e-4)
holds(
    f"... never loses more than 0.13 ({fine['single_worst']:.5f}, {coarse['single_worst']:.5f})",
    fine["single_worst"] <= 0.13 and coarse["single_worst"] <= 0.13,
)
sim = best["simulated"]
holds(
    "30 million simulated pairs from 0.644",
    (sim["runs"], sim["start"]) == (30_000_000, 0.644),
)
say("... the rule's delay", sim["gap"], 0.125, 5e-4)
say("... on the grid", fine["single_worst"], 0.129, 5e-4)
say("... give or take", sim["se"], 0.003, 5e-4)
holds(
    "... agrees with the grid to within 3 standard errors",
    abs(sim["gap"] - fine["single_worst"]) < 3 * sim["se"],
)
for at, bet, win, kelly_win, stone in (
    (0.635, 17.8, 0.748, 0.762, 0.694),
    (0.640, 23.2, 0.789, None, 0.833),
):
    i = int(np.argmin(np.abs(xi - at)))
    say(f"from {at} the fastest stakes, %", 100 * stake[i], bet, 0.05)
    say("... a win lands at", xi[i] * (1 + stake[i]), win, 5.1e-4)
    if kelly_win:
        say("... Kelly's win lands at", 1.2 * xi[i], kelly_win, 5e-4)
    holds(
        f"... nearer the stone at {stone} than Kelly's win is",
        abs(ln(xi[i] * (1 + stake[i]) / stone)) < abs(ln(1.2 * xi[i] / stone)),
    )
say("the closest rule from $1", fine["threshold_from_1e_6"], 686.28, 0.005)
say("the fastest strategy from $1", fine["plays_from_1e_6"], 686.19, 0.005)
single = np.array(best["single_loss"])
mid = lambda a, b: single[(xi > a) & (xi < b)]  # noqa: E731
holds(
    "the rule loses most in the middle of the gaps and least by the stones",
    all(
        mid(0.94 * b, 1.03 * b).min() < 0.75 * mid(a * 1.03, b * 0.97).max()
        for a, b in ((1.2**-3, 1.2**-2), (1.2**-2, 1.2**-1), (1.2**-4, 1.2**-3))
    ),
)

# --- the close ---------------------------------------------------------------------------------------------
say(
    "planning the landing saves about 4 tosses",
    kelly.plays - fine["plays_from_1e_6"],
    4,
    0.15,
)
holds(
    f"the fastest strategy's shortfalls cost under 0.1 toss ({fine['plays_from_1e_6'] - y / mu:.3f})",
    0 < fine["plays_from_1e_6"] - y / mu < 0.1,
)
holds(
    f"an unlucky race runs past 1,000 tosses ({1 - by(1000):.3f} do)",
    0.05 < 1 - by(1000) < 0.2,
)

# --- quotations, against the edition ---------------------------------------------------------------------------
flat = re.sub(r"\s+", " ", re.sub(r"\[\\\[p\. \d+\\\]\]\{[^}]*\}", "", EDITION))
for quote in (
    "a result very close to Wald's identity",
    "a little number-theoretic juggling",
    "a device due to Blackwell",
    "the expected time under $\\Lambda^*$ to amass $x$ becomes less than that under any other strategy",
    "We have not been able to solve this problem, but we hopefully conjecture that an optimal strategy is: there is a number $\\xi_0$, with $0 < \\xi_0 < 1$, such that if our fortune is less than $\\xi_0$, we use $\\Lambda^*$, and if our fortune is greater than or equal to $\\xi_0$, we bet to 1, that is, we bet an amount such that, upon winning, our fortune would be unity.",
):
    holds(f"in the edition: {quote[:60]}", quote in flat)
appears("very close to Wald's identity")
appears("a little number-theoretic juggling")
appears("a device due to Blackwell")
appears(
    "the expected time under $\\Lambda^*$ to amass $x$ becomes less than that under any other strategy"
)
appears(
    "we hopefully conjecture that an optimal strategy is: there is a number $\\xi_0$, with $0 < \\xi_0 < 1$"
)

print(f"\n{sum(rows)}/{len(rows)} checks passed")
raise SystemExit(0 if all(rows) else 1)
