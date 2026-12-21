"""Recompute the numbers that Part 6 writes by hand.

.venv-favorable-games/bin/python series/favorable-games/checks/part6_prose.py [-v]

The races are counted exactly: favgames.race.race spreads the chance of every number of heads
toss by toss. The two-thirds game is worked out in fractions. The numbers about the fastest
strategy come from cache/race-best.json, which favgames.runs.race_best writes and
tests/test_race.py checks against a fresh grid. The lab is checked by widgets/check_part6.mjs.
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
from prosecheck import Checker, num

PAGES = (
    "favorable-games-race",
    "favorable-games-the-bill",
    "favorable-games-the-floor",
    "favorable-games-bet-to-the-goal",
    "favorable-games-nearly-right",
    "favorable-games-press-play-6",
)
c = Checker(*PAGES)
EDITION = (Path(__file__).resolve().parents[1] / "edition/index.qmd").read_text()
log = math.log
mu = float(K.coin_growth_star(0.6))
GOAL = 1_000_000
Y = log(GOAL)
best = json.loads((CACHE / "race-best.json").read_text())

BETTORS = {
    "Kelly": Rc.kelly(0.6),
    "splitter": Rc.learner("twocoin", 0.6),
    "learner": Rc.learner("plugin", 0.6),
    "30%": Rc.fixed(0.6, 0.3),
    "25%": Rc.fixed(0.6, 0.25),
    "19%": Rc.fixed(0.6, 0.19),
}
seen = {}


def race(name, goal=GOAL):
    if (name, goal) not in seen:
        seen[name, goal] = Rc.race(BETTORS[name], 0.6, log(goal))
    return seen[name, goal]


def later(name, goal=GOAL):
    """How many tosses later than Kelly, on average."""
    return race(name, goal).plays - race("Kelly", goal).plays


# --- the top of the post -------------------------------------------------------------------
front = c.raw.split("---")[1]
floor = Y / mu
c.holds(
    "the front matter's race times",
    "in 690 tosses" in front
    and "needs 690 tosses on average" in front
    and "no strategy has a mean below the floor of 686.13" in c.text,
)
c.holds(
    "690 and 686 are the rounded race times",
    round(race("Kelly").plays) == 690 and math.floor(floor) == 686,
)
c.holds(
    "the learners arrive 34 and 128 tosses later",
    "a fixed 34 tosses for the splitter" in c.text
    and "## The learner's bill is 128 tosses longer than Kelly's" in c.raw,
)
c.holds(
    "34 and 128 are rounded",
    (round(later("splitter")), round(later("learner"))) == (34, 128),
)
c.prose(
    "the Kelly gambler needs only <> tosses on average. And there is no strategy at all whose mean is below <>.",
    race("Kelly").plays,
    686,
    about=True,
)

# --- the two-thirds game -------------------------------------------------------------------
p, odds = F(2, 3), 3
c.holds(
    "Kelly's stake in the two-thirds game is 1/2",
    (p * odds - 1) / (odds - 1) == F(1, 2),
)
c.holds(
    "a win doubles the money, a loss halves it",
    1 + 2 * F(1, 2) == 2 and 1 - F(1, 2) == F(1, 2),
)
m = F(3)
c.holds("m = 1 + 1/3 x 2m has the solution 3", m == 1 + F(1, 3) * 2 * m)
c.prose(r"and $m = 1/(\frac23 - \frac13) = <>$.", 3)
c.prose(
    "To get from \\$1 to \\$1,024 you need ten doublings, and that race takes <> plays on average.",
    10 * m,
)
speed = F(2, 3) - F(1, 3)
c.holds("the speed is 1/3 of a doubling", speed == F(1, 3))
c.prose(r"= \frac{10}{1/3} = <> .", F(10) / speed)
c.holds("ten doublings make 1,024", 2**10 == 1024)

# --- past the goal -------------------------------------------------------------------------
c.prose(r"$\log 1{,}000{,}000 = <>$", Y)
c.prose(r"it would be $\log 1{,}000{,}000 - \log 100 = <>$.", Y - log(100))
c.prose(r"On the 60% coin $\mu^* = <>$. This is the <> of Part 1", mu, mu)
c.prose(r"\frac{13.8155}{0.0201355} = <> \text{ tosses.}", floor)
c.prose(
    "and it is <> tosses. So <> tosses are missing.",
    race("Kelly").plays,
    race("Kelly").plays - floor,
)
c.holds(
    "1.2^h 0.8^t is never 1,000,000: there is a 3 in it", all(GOAL % 3 for _ in [0])
)
rng = np.random.default_rng(1961)
lasts, zoom = [], None
for i in range(3):
    climb = np.where(rng.random(4_000) < 0.6, log(1.2), log(0.8)).cumsum()
    last = int(np.argmax(climb >= Y))
    lasts.append(last + 1)
    if i == 1:
        zoom = (math.exp(climb[last - 1]), math.exp(climb[last]))
c.prose("The three races in the figure take <>, <> and <> tosses.", *sorted(lasts))
c.holds("the close-up is the race of 637 tosses", lasts[1] == 637)
c.prose(
    "After toss <> this gambler holds \\$964,440. Toss <> is a head, and now they hold \\$1,157,328.",
    lasts[1] - 1,
    lasts[1],
)
c.holds(
    "964,440 and 1,157,328", (round(zoom[0]), round(zoom[1])) == (964_440, 1_157_328)
)
c.holds("and a head is times 1.2", abs(zoom[1] / zoom[0] - 1.2) < 1e-9)
c.prose(r"$\log 1{,}157{,}328 - \log 1{,}000{,}000 = <>$", log(1.157328))
over = race("Kelly").overshoot
c.prose("and for Kelly it is <> on average.", over)
c.holds(
    "a smaller bet would have been enough, and after a tail they would have more left",
    2 * round(zoom[0]) - GOAL > 0.8 * round(zoom[0])
    and GOAL - round(zoom[0]) < 0.2 * round(zoom[0]),
)
c.prose("$13.8155 + 0.0835 = <>$", round(Y, 4) + round(over, 4))
c.prose(r"\frac{13.8990}{0.0201355} = <> .", 13.8990 / 0.0201355)
c.holds(
    "which is the mean race time",
    round(13.8990 / 0.0201355, 2) == round(race("Kelly").plays, 2),
)


def still_racing():
    """The share of Kelly's crowd that makes toss 1, 2, 3, ..., counted here once more."""
    racing, n, out = np.array([1.0]), 0, []
    while racing.sum() > 1e-12:
        out.append(racing.sum())
        racing = 0.4 * np.append(racing, 0) + 0.6 * np.append(0, racing)
        n += 1
        h = np.arange(n + 1)
        racing[h * log(1.2) + (n - h) * log(0.8) >= Y] = 0
    return np.array(out)


share = still_racing()
c.holds(
    "the shares add up to the mean race time",
    abs(share.sum() - race("Kelly").plays) < 1e-6,
)
median = int(np.argmax(1 - share[1:] >= 0.5)) + 1
c.prose(
    "Half of all Kelly races are over after <> tosses, and about <> in 100 take more than 1,000.",
    median,
    100 * share[1000],
    about=True,
)
c.holds("12 in 100", round(100 * share[1000]) == 12)


# --- the mean as the judge -----------------------------------------------------------------
c.holds(
    "at most one race in ten takes ten times as long as the mean",
    share[int(10 * race("Kelly").plays) :].max(initial=0.0) <= 0.1
    and "at most one race in ten takes ten times as long as the mean" in c.text,
)
c.holds(
    "the mean would hide this: always 28% wins the middle race to $10 and loses on the mean",
    Rc.race(Rc.fixed(0.6, 0.28), 0.6, log(10)).plays
    > Rc.race(BETTORS["Kelly"], 0.6, log(10)).plays,
)


# --- the bill ------------------------------------------------------------------------------
def heads_in_finished_races():
    """The mean share of heads in a race, and the share of heads among all tosses of the crowd."""
    racing, n = np.array([1.0]), 0
    share = heads = tosses = 0.0
    while racing.sum() > 1e-12:
        racing = 0.4 * np.append(racing, 0) + 0.6 * np.append(0, racing)
        n += 1
        h = np.arange(n + 1)
        done = h * log(1.2) + (n - h) * log(0.8) >= Y
        share += (racing[done] * h[done]).sum() / n
        heads += (racing[done] * h[done]).sum()
        tosses += racing[done].sum() * n
        racing[done] = 0
    return share, heads / tosses


per_race, per_toss = heads_in_finished_races()
c.prose(
    "<> of the tosses in a race are heads on average, and not 60%", round(per_race, 3)
)
c.holds(
    "and 60% of all the tosses of the crowd are heads",
    abs(per_toss - 0.6) < 1e-9
    and "If you count *all* the tosses of the whole crowd, 60% of them are heads on average"
    in c.raw,
)
c.prose(
    "say toss 500. By then some of them have reached the goal and gone home. About <> are still racing.",
    round(1000 * share[499], -1),
)
short30 = mu - float(K.coin_growth(0.3, 0.6))
c.prose(
    "and for 30% that is <>. So a toss is worth only $<> - <> = <>$ on average",
    short30,
    mu,
    short30,
    mu - short30,
)
c.holds(
    "with the overshoot it is the mean race time of the table",
    abs((Y + race("30%").overshoot) / (mu - short30) - race("30%").plays) < 1e-6,
)
for row, name in zip(
    c.table("tbl-bill"), ("Kelly", "splitter", "learner", "30%"), strict=True
):
    r = race(name)
    c.cell(f"tbl-bill {name}: the way to the goal", floor, row[1])
    c.cell(f"tbl-bill {name}: the way past it", r.overshoot / mu, row[2])
    c.cell(f"tbl-bill {name}: the shortfalls", r.shortfall / mu, row[3])
    c.cell(f"tbl-bill {name}: mean number of tosses", r.plays, row[4])
    total = sum(num(v) for v in row[1:4])
    off = abs(total - num(row[4]))
    c.holds(
        f"tbl-bill {name}: the row adds up ({total:.2f})",
        off < (0.0101 if name == "30%" else 0.0001),
    )
    c.holds(
        f"tbl-bill {name}: the bill is the count",
        abs(floor + (r.overshoot + r.shortfall) / mu - r.plays) < 1e-6,
    )
c.prose(
    r"a shortfall of <> on every toss. In <> tosses that adds up to $944.80 \times 0.005387 = <>$.",
    short30,
    race("30%").plays,
    944.80 * 0.005387,
)
c.prose("and you get the <> tosses of the table.", 5.09 / 0.0201355)
c.prose("and for our goal that is <>.", (Y + log(1.2)) / mu)
c.holds(
    '"a result very close to Wald\'s identity" is on p. 69 of the paper',
    "we use a result very close to Wald's identity" in EDITION,
)

# --- nobody beats Kelly --------------------------------------------------------------------
c.prose("the race to \\$1,000,000 takes at least <> tosses", floor)
c.prose(r"\log 1.2 = <>$, and that is", log(1.2))
c.prose(r"\frac{0.1823}{0.0201355} = <> \text{ tosses.}", log(1.2) / mu)
c.holds(
    "never more than about 9",
    9 < log(1.2) / mu < 9.06
    and "never more than about 9 tosses above the floor" in c.text,
)
goals = np.exp(np.linspace(0.001, log(1e12), 900))
worst = max(Rc.race(BETTORS["Kelly"], 0.6, log(g)).overshoot for g in goals[::3]) / mu
c.holds(
    f"Kelly stays less than 9.06 tosses above the floor at 300 goals (most {worst:.2f})",
    worst < 9.06,
)
c.prose("There Kelly is only <> tosses above the floor.", race("Kelly").plays - floor)

# --- how late ------------------------------------------------------------------------------
c.prose(r"$\log 2 = <>$ on average", log(2))
c.prose(
    "which is $0.693/0.0201355 = <>$ on our coin. So the splitter arrives about <> tosses after Kelly",
    0.693 / 0.0201355,
    later("splitter"),
    about=True,
)
for g in (10, 1_000, GOAL, 10**9, 10**12):
    c.holds(
        f"the splitter at {g:,}: about 34 ({later('splitter', g):.2f})",
        round(later("splitter", g)) == 34,
    )
c.holds(
    "the splitter's shortfalls never add up to more than log 2",
    all(
        race("splitter", g).shortfall <= log(2) + 1e-9
        for g in (10, 1_000, GOAL, 10**12)
    ),
)
c.prose(
    "It is <> tosses for a goal of \\$10, <> for \\$1,000,000 and <> for \\$1 trillion.",
    *(round(later("learner", g)) for g in (10, GOAL, 10**12)),
)
zeros = [later("30%", 10 ** (e + 1)) - later("30%", 10**e) for e in range(1, 12)]
c.holds(
    f"every extra zero costs about 42 tosses ({min(zeros):.1f} to {max(zeros):.1f})",
    all(round(z) in (41, 42) for z in zeros) and "another 42 tosses" in c.text,
)
c.prose(
    "At \\$1 trillion they arrive <> tosses after Kelly.", round(later("30%", 10**12))
)
c.holds(
    "the overshoots differ by less than two tosses",
    "less than two tosses" in c.text
    and all(
        abs(race(b, g).overshoot - race("Kelly", g).overshoot) / mu < 2
        for b in ("splitter", "learner", "30%")
        for g in np.logspace(1, 12, 23)
    ),
)
c.holds(
    "so the delay is the shortfalls, up to a toss or two",
    all(
        abs(later(b, g) - race(b, g).shortfall / mu) < 2
        for b in ("splitter", "learner", "30%")
        for g in np.logspace(1, 12, 23)
    ),
)
longer = [
    [race(b, 10 ** (e + 1)).plays - race(b, 10**e).plays for e in range(1, 12)]
    for b in ("30%", "Kelly")
]
c.prose(
    "At 30% that is $2.3026/0.014749 = <>$ tosses more, and for Kelly only $2.3026/0.0201355 = <>$.",
    round(log(10) / (mu - short30)),
    round(log(10) / mu),
)
c.holds(
    f"per zero: {min(longer[0]):.1f} to {max(longer[0]):.1f} and {min(longer[1]):.1f} to {max(longer[1]):.1f}",
    all(abs(v - 156) < 1.6 for v in longer[0])
    and all(abs(v - 114) < 1.6 for v in longer[1]),
)
delays = [later("learner", 10**e) for e in range(1, 13)]
c.holds(
    "the learner's delay grows with every zero, and by less and less",
    all(b > a for a, b in zip(delays, delays[1:]))
    and all(x > y for x, y in zip(np.diff(delays), np.diff(delays)[1:])),
)

# --- Theorem 1 and its box -----------------------------------------------------------------
c.holds(
    "Theorem 1 as printed",
    "are nonlattice, then for any strategy*" in EDITION
    and "there is a constant $\\alpha$, independent of $\\Lambda$ and $x$ such that*"
    in EDITION,
)
c.holds(
    "the post quotes it",
    "are nonlattice, then for any strategy" in c.text
    and "there is a constant $\\alpha$, independent of $\\Lambda$ and $x$ such that"
    in c.text,
)
c.holds(
    "(3.2) in both",
    all(
        "\\lim_{x \\to \\infty} [ET(x) - ET^*(x)] = \\frac{1}{W} \\sum_1^\\infty (W - EW_n)"
        in t
        for t in (EDITION, c.raw)
    ),
)
c.holds(
    "(3.3) in both",
    all("ET^*(x) - ET(x) \\leqq \\alpha" in t for t in (EDITION, c.raw)),
)
c.holds(
    "10 is such a number",
    log(1.2) / mu < 10 and "For the 60% coin, 10 is such a number." in c.text,
)
c.prose("On the 60% coin the mean overshoot settles at <>.", Rc.overshoot_limit(0.6))
c.holds(
    "and it has settled for far goals",
    all(
        abs(race("Kelly", g).overshoot - Rc.overshoot_limit(0.6)) < 0.0005
        for g in (10**9, 10**12)
    ),
)
c.holds("a goal of 1,025 lands on 2,048", 1024 < 1025 < 2048 and 2048 / 1025 > 1.99)
c.holds(
    "on the coin of the last box one tail takes back two heads",
    abs(2 * Rc.GOLDEN_P * 2 * Rc.GOLDEN_P * 2 * (1 - Rc.GOLDEN_P) - 1) < 1e-12,
)
c.holds("and 60% is no lattice coin", Rc.lattice_witness(3, 5) is None)
c.holds(
    '"becomes less than that under any other strategy"',
    "becomes less than that under any other strategy" in EDITION
    and '"becomes less than that under any other strategy"' in c.text,
)

# --- the three things to try ---------------------------------------------------------------
c.prose(
    "the floor goes up from <> to <> tosses. But Kelly's extra tosses stay where they are, at <>",
    floor,
    log(1e12) / mu,
    race("Kelly").overshoot / mu,
)
c.holds("4.1 at a trillion too", round(race("Kelly", 10**12).overshoot / mu, 1) == 4.1)
extra = [
    (race(b, 10**12).overshoot + race(b, 10**12).shortfall)
    / (race(b).overshoot + race(b).shortfall)
    for b in ("splitter", "learner", "30%")
]
c.holds(
    f"the splitter's bar stays, the learner's grows a little, the last one nearly doubles {[round(v, 2) for v in extra]}",
    abs(extra[0] - 1) < 0.001 and 1.05 < extra[1] < 1.2 and 1.9 < extra[2] < 2,
)
c.prose(
    "In a short race the learner comes last, <> tosses after Kelly",
    later("learner", 10),
)
c.holds(
    "the learner is last at $10",
    race("learner", 10).plays > max(race("30%", 10).plays, race("splitter", 10).plays),
)
first = next(
    g
    for g in (10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100, 120, 150, 200, 250, 300, 400)
    if race("learner", g).plays < race("30%", g).plays
)
c.prose("From \\$<> on, the learner arrives before your gambler.", first)
c.holds(
    "and stays before them",
    all(
        race("learner", g).plays < race("30%", g).plays
        for g in (300, 400, 500, 800, 1_000, 10_000, GOAL, 10**9, 10**12)
    ),
)
c.prose(
    "With 30% your gambler arrives <> tosses after Kelly, and with 25% only <> tosses.",
    later("30%"),
    later("25%"),
)
c.prose("With 19% it is <> tosses.", later("19%"))
c.holds(
    "half the mistake costs about a quarter per toss",
    0.24 < (mu - float(K.coin_growth(0.25, 0.6))) / short30 < 0.26,
)
c.holds("and the race is shorter", race("25%").plays < race("30%").plays)
c.holds("about a fifth", 0.18 < later("25%") / later("30%") < 0.22)

# --- near the goal -------------------------------------------------------------------------
c.prose(
    "Kelly needs <> tosses, and the floor is at <>. The <> tosses in between",
    race("Kelly").plays,
    floor,
    race("Kelly").plays - floor,
)
c.prose(
    "The Kelly gambler stakes 20% as always, which is \\$<>. If it is a head, they land on \\$<>. That is \\$<> more than they need",
    180_000,
    1_080_000,
    80_000,
)
c.prose(
    "Then you still hold \\$<>, and the Kelly gambler is down to \\$<>.",
    800_000,
    720_000,
)
guess = "We have not been able to solve this problem, but we hopefully conjecture that an optimal strategy is: there is a number $\\xi_0$, with $0 < \\xi_0 < 1$, such that if our fortune is less than $\\xi_0$, we use $\\Lambda^*$, and if our fortune is greater than or equal to $\\xi_0$, we bet to 1, that is, we bet an amount such that, upon winning, our fortune would be unity."
c.holds("the guess is quoted word for word", guess in EDITION and guess in c.raw)

# --- $14 to $36 ----------------------------------------------------------------------------
HALF = F(1, 2)


def plays(dollars_held, threshold=HALF):
    return Rc.hayes_threshold_T(F(dollars_held, 36), threshold)


rows = c.table("tbl-times")
for row, held, value in zip(
    rows, (18, 9, 24, 28, 3), (3, 6, 2, F(5, 3), 11), strict=True
):
    c.holds(f"tbl-times \\${held}: {row[0]}", row[0] == f"\\${held}")
    c.holds(f"tbl-times \\${held}: {value} plays", plays(held) == value)
    shown = row[2].strip("$").split("=")[-1].strip()
    shown = re.sub(r"\\frac(\d)(\d)", r"\1/\2", shown)
    c.holds(f"tbl-times \\${held}: prints {shown}", F(shown) == value)
c.holds(
    "the bets to the goal: 6 from 24, 4 from 28, 11 from 14",
    all(h + 2 * z == 36 for h, z in ((24, 6), (28, 4), (14, 11))),
)
c.holds("their losses: 18, 24, 3", (24 - 6, 28 - 4, 14 - 11) == (18, 24, 3))
c.holds("from 3 it is three doublings to 24", 3 * 2**3 == 24)
c.holds("to the goal from 14: 14/3", 1 + F(1, 3) * plays(3) == F(14, 3))
half = F(14, 3)
c.holds(
    "half from 14: 14/3 solves the equation",
    half == 1 + F(2, 3) * F(5, 3) + F(1, 3) * (3 + half),
)
c.holds("with a threshold of $20 it is this race", plays(14, F(20, 36)) == half)
from14 = lambda dollars_threshold: plays(14, F(dollars_threshold) / 36)  # noqa: E731
rules = c.table("tbl-rules")
c.holds("tbl-rules has five rows", len(rules) == 5)
for row, lo, hi, value in zip(
    rules[1:],
    (12, 14, 24, 28),
    (14, 24, 28, 36),
    (F(14, 3), F(14, 3), 5, 6),
    strict=True,
):
    inside = [F(lo) + F(k, 8) * (hi - lo) for k in range(1, 9)]
    c.holds(
        f"tbl-rules above {lo} up to {hi}: {float(value):.2f}",
        all(from14(v) == value for v in inside if v < 36)
        and row[1].startswith("4.67 plays" if value == half else f"{value} plays"),
    )
    c.holds(
        f"tbl-rules names the threshold {lo}",
        f"above \\${lo}" in row[0] and (hi == 36 or f"up to \\${hi}" in row[0]),
    )
c.holds(
    "at $12 the bet to the goal is everything, and the way up from $3 leads there",
    12 + 2 * 12 == 36 and 3 * 2 * 2 == 12 and rules[0][1].startswith("No end"),
)
c.holds("two doublings from 14 land on 56", 14 * 4 == 56)
c.holds("1 + 10/9 + 1 = 28/9", 1 + F(2, 3) * F(5, 3) + 1 == F(28, 9))
c.prose(r"1 + \frac13 \times 11 = \frac{14}{3} = <> \text{ plays.}", F(14, 3))
c.prose(
    "So with a threshold rule the race from \\$14 takes at least <> plays.", F(14, 3)
)
least = min(Rc.hayes_threshold_T(F(14, 36), F(k, 720)) for k in range(241, 720))
c.holds("no threshold above 1/3 does better than 14/3", least == F(14, 3))
c.holds(
    "thresholds between $12 and $24 give exactly 14/3",
    all(
        Rc.hayes_threshold_T(F(14, 36), F(k, 360)) == F(14, 3) for k in range(121, 241)
    ),
)
c.holds(
    "higher ones give 5 or 6",
    {Rc.hayes_threshold_T(F(14, 36), F(k, 360)) for k in range(241, 360)} == {5, 6},
)
c.holds("at $12 a bet to the goal is everything", 12 + 2 * 12 == 36)
five = Rc.hayes_first_bet_T(F(14, 36), F(5, 36))
c.holds("5 from 14: 13/3", five == F(13, 3) == 1 + F(2, 3) * 2 + F(1, 3) * 6)
c.prose(
    r"1 + \frac23 \times 2 + \frac13 \times 6 = \frac{13}{3} = <> \text{ plays.}", five
)
c.holds("a third of a play less", half - five == F(1, 3))


def doubling_game_at_its_best(per=2):
    """The fastest strategy to $36 on a grid, improved from Kelly's own time, an upper bound."""
    G = 36 * per
    v = np.zeros(3 * G + 1)
    v[0] = np.inf
    v[1:G] = [3 * math.ceil(math.log2(G / i) - 1e-12) for i in range(1, G)]
    while True:
        new = v.copy()
        for i in range(2, G):
            b = np.arange(1, min(i, (G - i + 1) // 2 + 1))
            if len(b):
                new[i] = min(v[i], (1 + 2 / 3 * v[i + 2 * b] + 1 / 3 * v[i - b]).min())
        if np.abs(new[1:G] - v[1:G]).max() < 1e-12:
            return v
        v = new


D = doubling_game_at_its_best()


def take(held, bet):
    """Plays to the goal from `held` if you bet this now and play on as well as possible."""
    win, lose = D[2 * (held + 2 * bet)], D[2 * (held - bet)]
    return 1 + 2 / 3 * win + 1 / 3 * lose


c.holds(
    "from 14 nothing beats the bet of 5",
    abs(D[2 * 14] - 13 / 3) < 1e-9 and abs(take(14, 5) - 13 / 3) < 1e-9,
)
c.holds(
    f"from 22 the bet to the goal ({take(22, 7):.2f}) is faster than the bets to the stepping stones 18 and 9 ({take(22, 4):.2f}, {take(22, 13):.2f})",
    take(22, 7) < min(take(22, 4), take(22, 13))
    and "From \\$22, for instance, the bet to the goal is faster." in c.raw,
)

# --- the 60% coin --------------------------------------------------------------------------
fine, coarse = best["fine"], best["coarse"]
c.holds(
    "8,000 and 4,000 amounts",
    fine["G"] == 8000
    and coarse["G"] == 4000
    and "The computer works with 8,000 amounts of money" in c.text
    and "with 4,000 amounts in place of 8,000" in c.text,
)
c.prose("The threshold rule stakes 20% up to <> of the goal", round(fine["xi0"], 2))
c.prose(
    "From about <> of the goal on, the fastest strategy bets to the goal",
    round(fine["bets_to_goal_from"], 2),
)
xi, stake = np.array(best["xi"]), np.array(best["stake"])
below = (xi >= 0.4) & (xi < fine["bets_to_goal_from"] - 1e-9)
c.prose(
    "its stake goes up to <> and down to <>.",
    round(stake[below].max(), 2),
    round(stake[below].min(), 2),
)
c.prose(
    "At 78% this bet is a stake of <>, so it is even larger than Kelly's.",
    round(1 / 0.78 - 1, 2),
)
c.holds("from 78%, 20% needs two heads", 0.78 * 1.2 < 1 < 0.78 * 1.2**2)
c.prose("On the 60% coin that is <> of the goal,", round(1 / 1.2, 3))
c.prose("One stepping stone is at <> of the goal, one head away", round(1 / 1.2, 3))
c.prose("Another one is at <>, two heads away.", round(1 / 1.44, 3))
c.prose(
    "and the bet to the goal is a stake of <>, which is a lot.", round(1 / 0.77 - 1, 2)
)
c.holds("from 77%, 20% does not reach the goal", 0.77 * 1.2 < 1)
c.prose(r"a head takes you to $64\% \times 1.2 = <>$", round(0.64 * 1.2, 2))
s64 = float(np.interp(0.64, xi, stake))
c.prose(
    "The fastest strategy stakes <>, and then a head takes you to <>.",
    round(s64, 2),
    round(0.64 * (1 + s64), 2),
)
above_floor = lambda z: float(np.interp(z, xi, best["best_plays"])) - log(1 / z) / mu  # noqa: E731
quick = Rc.BestRace(0.6, 2000, 100)
T, quickest = quick.best()
at = lambda z: T[round(z * 2000)] - log(1 / (round(z * 2000) / 2000)) / mu  # noqa: E731
c.holds(
    f"above the floor: 69.4% {at(0.6945):.3f} and 83.3% {at(0.8335):.3f} are below 0.05",
    at(0.6945) < 0.05
    and at(0.8335) < 0.05
    and "that is less than 0.05 of a toss" in c.text,
)
c.prose("At 77% it is <>, and at 79% it is <>.", round(at(0.77), 2), round(at(0.79), 2))
late = quickest.copy()
row_of = np.arange(quick.C, quick.G)
late[row_of < 0.5 * quick.G] = quick.kelly_stakes()[row_of < 0.5 * quick.G]
cost = quick.value(late) - T
c.holds(
    f"hearing the goal at half of it costs less than 0.01 of a toss (at most {np.nanmax(cost[quick.C : quick.G]):.4f}; from far away {quick.plays_from(1e-6, quick.value(late)) - quick.plays_from(1e-6, T):.4f})",
    np.nanmax(cost[quick.C : quick.G]) < 0.01
    and "costs you less than a hundredth of a toss" in c.text,
)
c.holds(
    f"over the whole record too ({stake[xi < fine['bets_to_goal_from']].min():.3f} to {stake[xi < fine['bets_to_goal_from']].max():.3f})",
    round(stake[xi < fine["bets_to_goal_from"] - 1e-9].min(), 2) == 0.16,
)
above = xi >= fine["bets_to_goal_from"]
c.holds(
    "above it, both bet to the goal",
    np.allclose(stake[above], 1 / xi[above] - 1, atol=2e-4),
)
c.prose("the best threshold rule is never more than <> of a toss slower", 0.13)
c.holds(
    f"which is safe ({fine['single_worst']:.4f})", 0.12 < fine["single_worst"] < 0.13
)
c.holds(
    "starting points from 5% of the goal up",
    min(xi) == 0.05 and "from 5% of the goal up" in c.text,
)
c.prose("the race times change by less than <> of a toss", 0.002)
c.holds(f"which is safe ({best['grids_differ']:.5f})", best["grids_differ"] < 0.002)
sim = best["simulated"]
c.holds(
    "a simulation agrees: 0.125 from 64.4%",
    sim["start"] == 0.644 == fine["single_worst_at"]
    and abs(sim["gap"] - fine["single_worst"]) < 3 * sim["se"],
)

# --- the coin with a ladder ----------------------------------------------------------------
g = Rc.GOLDEN_P
q = 1 - g
rung = Rc.golden_rung()
c.prose(
    r"$p = (1 + \sqrt5)/4 = <>$. Kelly stakes $p - q = <>$ of their money. A head multiplies the money by <>, and a tail multiplies it by <>.",
    g,
    2 * g - 1,
    2 * g,
    2 * q,
)
c.holds("0.382 = 1/1.618^2", abs(2 * q - (2 * g) ** -2) < 1e-12)
c.prose(
    r"So $m_{\text{step}} = 1 + <> \times 3\,m_{\text{step}}$, and this gives $m_{\text{step}} = <>$.",
    q,
    rung,
)
c.holds(
    "that is the rung",
    abs(rung - (1 + q * 3 * rung)) < 1e-12
    and abs(rung - (1 + 3 / math.sqrt(5))) < 1e-12,
)
c.prose(
    "They are at <> (one step), <> (two steps), <> (three steps), and so on.",
    *((2 * g) ** -k for k in (1, 2, 3)),
)
c.prose("Start with <>.", Rc.GOLDEN_START)
c.holds("the exact start", abs(Rc.GOLDEN_START - (5 * math.sqrt(5) - 7) / 8) < 1e-12)
start = Rc.GOLDEN_START
tbl = [
    r
    for r in c.raw.split("**A threshold rule** can do five things")[1].splitlines()
    if r.startswith("- **Threshold")
]
tests = ((0.51, 3.96), (0.6, 3.70), (0.8, 3.79), (0.9, 4.68))
c.holds("five kinds of thresholds", len(tbl) == 5)
for line, (threshold, shown) in zip(tbl, tests, strict=False):
    value = Rc.golden_threshold_T(start, threshold)
    c.holds(
        f"golden threshold {threshold}: {value:.4f}",
        round(value, 2) == shown and f"= {shown:.2f}$" in line,
    )
c.holds(
    "from 0.045 the way up leads to exactly 0.5",
    abs((2 * start - 1) * (2 * g) ** 5 - 0.5) < 1e-12,
)
limits = (0.5, start, 2 * start - 1, 2 * g * start)
c.holds(
    "where the four kinds change: 0.5225, 0.691, 0.845",
    (round(start, 4), round(2 * (2 * g * start) - 1, 3), round(2 * g * start, 3))
    == (0.5225, 0.691, 0.845),
)
c.holds(
    "0.045 is six rungs below 0.809",
    round(2 * start - 1, 3) == 0.045 and abs((2 * start - 1) * (2 * g) ** 6 - g) < 1e-9,
)
c.holds(
    "no threshold does better than 3.70",
    min(Rc.golden_threshold_T(start, k / 1000) for k in range(501, 1000)) > 3.70,
)
first_stake = g - start
c.prose(
    "**A better way.** Bet <> of the goal. (This is an amount, and not a share of your money.) A head takes you to <>",
    first_stake,
    g,
)
c.prose("and no threshold rule does it in fewer than <>.", 3.70)
c.holds("a tail leaves the third rung", abs(start - first_stake - (2 * g) ** -3) < 1e-9)
c.prose(
    r"+ 0.191 \times 3m_{\text{step}} = <> \text{ tosses,}",
    1 + g * (1 + q * rung) + q * 3 * rung,
)

# --- the list of everybody -----------------------------------------------------------------
values = (
    floor,
    fine["plays_from_1e_6"],
    fine["threshold_from_1e_6"],
    race("Kelly").plays,
    race("splitter").plays,
    race("learner").plays,
    race("30%").plays,
)
for row, value in zip(c.table("tbl-all"), values, strict=True):
    c.cell(f"tbl-all {row[0]}", value, row[1])
c.holds(
    "looking at the goal saves four tosses in 690",
    round(race("Kelly").plays - fine["plays_from_1e_6"]) == 4,
)
c.holds("the best threshold rule never overshoots", fine["xi0"] * 1.2 < 1)

# --- try it yourself -----------------------------------------------------------------------
mu75 = 0.75 * log(1.5) + 0.25 * log(0.5)
c.prose(r"and a tail by 0.5, and the growth rate is $\mu^* = <>$.", mu75)
c.prose(
    r"$\log 1{,}000 = <>$, and the speed is <>. So the floor is $6.908/0.1308 = <>$ tosses.",
    log(1000),
    mu75,
    log(1000) / mu75,
)
c.prose(
    r"$\log 1.5 = <>$. That is worth $0.405/0.1308 = <>$ tosses.",
    log(1.5),
    log(1.5) / mu75,
)
c.prose(r"That is worth $0.693/0.1308 = <>$ tosses.", log(2) / mu75)
c.prose(
    r"The distance to \$50 is $\log_2 50 = <>$ doublings. At a speed of 1/3 of a doubling per play that gives $3 \times 5.64 = <>$ plays.",
    math.log2(50),
    3 * 5.64,
)
c.holds("64 is six doublings, 18 plays", 2**6 == 64 and 6 * m == 18 and 32 < 50 < 64)
c.holds(
    "from 20: the bet to the goal takes 8/3",
    20 + 2 * 8 == 36 and 1 + F(1, 3) * (3 + plays(24)) == F(8, 3),
)
c.holds("from 20: half takes 3", F(3) == 1 + F(1, 3) * (3 + 3) and 20 + 2 * 10 > 36)
c.prose(
    "just as you would be with Kelly's bet of \\$<>. If it is a tail, you still hold \\$<>, and not \\$<>.",
    190_000,
    900_000,
    760_000,
)
c.holds(
    "both stakes reach the goal", 950_000 + 50_000 == GOAL and 950_000 * 1.2 >= GOAL
)

# --- the closer ----------------------------------------------------------------------------
closer = re.search(r"\n((?:\w+\. ){7,11}\w+\.)\n", c.raw)
c.holds(
    "the closer has 8 to 12 one-word sentences",
    closer is not None and 8 <= len(closer.group(1).split()) <= 12,
)


# --- tbl-rv: the random variables and their distributions (2026-12-19) ---------------------------
def race_lengths(goal=1e6, last=20_000):
    """Exact chances of every length of Kelly's race on the 60% coin, and the mean overshoot."""
    up, down, far = math.log(1.2), math.log(0.8), math.log(goal)
    racing, chances, over = {0: 1.0}, [0.0] * (last + 1), 0.0
    for n in range(1, last + 1):
        still = {}
        for heads, weight in racing.items():
            for h, w in ((heads + 1, 0.6 * weight), (heads, 0.4 * weight)):
                log_money = h * up + (n - h) * down
                if log_money >= far - 1e-12:
                    chances[n] += w
                    over += w * (log_money - far)
                else:
                    still[h] = still.get(h, 0.0) + w
        racing = still
        if sum(racing.values()) < 1e-13:
            break
    return chances, over


def doubling_lengths(last=4_000):
    """Exact chances of every number of plays that one doubling takes in the two-thirds game."""
    behind, chances = {0: 1.0}, [0.0] * (last + 1)
    for n in range(1, last + 1):
        still = {}
        for level, weight in behind.items():
            if level == 0:
                chances[n] += weight * 2 / 3
            else:
                still[level + 1] = still.get(level + 1, 0.0) + weight * 2 / 3
            still[level - 1] = still.get(level - 1, 0.0) + weight / 3
        behind = still
    return chances


def mean_sd(chances):
    mean = sum(n * w for n, w in enumerate(chances))
    return mean, math.sqrt(sum(n * n * w for n, w in enumerate(chances)) - mean**2)


def when(chances, share):
    total = 0.0
    for n, w in enumerate(chances):
        total += w
        if total >= share:
            return n


c.cell("tbl-rv: sd of one play, in doublings", math.sqrt(1 - (1 / 3) ** 2), "0.943")
one = doubling_lengths()
for plays, printed in ((1, "0.667"), (3, "0.148"), (5, "0.066"), (7, "0.037")):
    c.cell(f"tbl-rv: chance that a doubling takes {plays} plays", one[plays], printed)
c.holds(
    "a doubling never takes an even number of plays", all(w == 0 for w in one[0::2])
)
c.cell("tbl-rv: mean plays for a doubling", mean_sd(one)[0], "3", about=True)
c.cell("tbl-rv: sd of the plays for a doubling", mean_sd(one)[1], "4.9")
c.cell("variance of the plays for a doubling", mean_sd(one)[1] ** 2, "24", about=True)
c.cell(
    "tbl-rv: sd of the plays for ten doublings", math.sqrt(10) * mean_sd(one)[1], "15.5"
)
lengths, overshoot = race_lengths()
c.holds("the race: the chances add up to 1", abs(sum(lengths) - 1) < 1e-9)
c.cell("tbl-rv: mean length of the race", mean_sd(lengths)[0], "690.27")
c.cell("tbl-rv: sd of the length", mean_sd(lengths)[1], "259", about=True)
c.cell(
    "tbl-rv: the shortest race", next(n for n, w in enumerate(lengths) if w > 0), "76"
)
c.holds("76 heads in a row reach the goal, and 75 do not", 1.2**75 < 1e6 <= 1.2**76)
c.cell("tbl-rv: half of the races are over after", when(lengths, 0.5), "643")
c.cell("tbl-rv: one race in ten is over after", when(lengths, 0.1), "405")
c.cell("tbl-rv: nine in ten are over after", when(lengths, 0.9), "1035")
c.cell("tbl-rv: mean overshoot", overshoot, "0.0835")
c.cell("luck after 690 tosses", 0.199 * math.sqrt(690), "5.2")
c.holds(
    "... is the distance of about 260 tosses",
    255 < 0.199 * math.sqrt(690) / 0.0201 < 265,
)

# --- the six pages (2026-12-20): the numbers of the new exercises ---------------------------
# Part 6.1
c.holds("a game with 3/4 and 1/4: m = 2 solves m = 1 + 2m/4", 2 == 1 + F(1, 4) * 2 * 2)
c.prose(r"so it takes $10/\frac12 = <>$ plays on average.", 20)
c.prose(
    r"which is $\log_2(64/50) = <>$ doublings past the goal, and those cost $3 \times 0.356 = <>$ plays more.",
    math.log2(64 / 50),
    3 * math.log2(64 / 50),
)
mu70 = float(K.coin_growth_star(0.7))
kelly70 = Rc.race(Rc.kelly(0.7), 0.7, Y)
c.prose(r"On this coin Kelly stakes 40%, and the growth rate is $\mu^* = <>$.", mu70)
c.prose(r"In this race Kelly's mean overshoot is <>.", kelly70.overshoot)
c.prose(
    r"so the distance divided by the speed is $13.8155/0.08228 = <>$ tosses.", Y / mu70
)
c.prose(
    r"With the overshoot the distance is $13.8155 + 0.1587 = <>$, and the mean length of the race is $13.9742/0.08228 = <>$ tosses.",
    Y + kelly70.overshoot,
    kelly70.plays,
)
c.prose(
    r"A race of 3,000 tosses is $3{,}000/690.27 = <>$ times as long as the mean. So the chance of such a race is at most $1/4.35 = <>$,",
    3000 / race("Kelly").plays,
    race("Kelly").plays / 3000,
)
c.holds(
    "the three races of the cover and the figure",
    "The three races in the figure take 483, 637 and 1,006 tosses." in c.text,
)

# Part 6.2
ten, quarter = Rc.race(Rc.fixed(0.6, 0.1), 0.6, Y), Rc.race(Rc.fixed(0.6, 0.25), 0.6, Y)
short10 = mu - float(K.coin_growth(0.1, 0.6))
short25 = mu - float(K.coin_growth(0.25, 0.6))
c.prose(
    r"The shortfall of that stake is <>, and the race takes <> tosses on average.",
    short10,
    ten.plays,
)
c.prose(
    r"The shortfalls add up to $921.43 \times 0.0050936 = <>$ on average. Divided by Kelly's speed that is $4.693/0.0201355 = <>$ tosses.",
    ten.shortfall,
    ten.shortfall / mu,
)
c.prose(
    r"so the way past the goal costs $921.43 - 686.13 - 233.09 = <>$ tosses.",
    ten.overshoot / mu,
)
c.prose(r"and the overshoot is always less than $\log 1.1 = <>$.", log(1.1))
c.prose(
    r"The shortfall of that stake is <>, and the way past the goal costs <> tosses.",
    short25,
    quarter.overshoot / mu,
)
c.prose(
    r"and that is worth $t \times 0.001322/0.0201355 = <>\,t$ tosses.",
    0.001322 / 0.0201355,
)
c.prose(r"and $0.93434\,t = <>$. So $t = <>$ tosses.", 686.13 + 5.01, quarter.plays)
c.prose(r"The shortfalls cost $739.71 - 691.14 = <>$ of them.", quarter.shortfall / mu)
c.prose(
    r"is its growth rate, $0.0201355 - 0.0050936 = <>$, and that is three quarters of Kelly's speed.",
    mu - short10,
)
c.holds(
    "a 10% stake: three quarters of the speed, a third longer, 921 against 690",
    abs((mu - short10) / mu - 0.75) < 0.01
    and abs(ten.plays / race("Kelly").plays - 4 / 3) < 0.01
    and (round(ten.plays), round(race("Kelly").plays)) == (921, 690)
    and "921 tosses against 690" in c.text,
)

# Part 6.3
steps = np.arange(1, 2_000_001)
fast_sum = float(np.sum(mu - K.coin_growth(0.2 + 0.4 / steps, 0.6)))
c.holds(
    "the fast gambler's shortfalls add up to 0.161",
    round(fast_sum, 3) == 0.161 and "add up to 0.161, however long they play" in c.text,
)
c.prose(r"It is $0.161/0.0201355 = <>$ tosses.", fast_sum / mu)
c.prose(r"The growth rate of that stake is <>.", mu - short10)
c.prose(
    r"For this gambler that takes $2.3026/0.015042 = <>$ tosses, and for Kelly $2.3026/0.0201355 = <>$.",
    log(10) / (mu - short10),
    log(10) / mu,
)
c.prose(
    r"So they fall back by another $153.1 - 114.4 = <>$ tosses with every zero.",
    log(10) / (mu - short10) - log(10) / mu,
)
far = (
    Rc.race(Rc.fixed(0.6, 0.1), 0.6, log(1e9)).plays
    - Rc.race(Rc.kelly(0.6), 0.6, log(1e9)).plays
)
c.holds(
    "three more zeros cost the 10% gambler three times 38.7 tosses",
    abs((far - (ten.plays - race("Kelly").plays)) / 3 - 38.7) < 0.1,
)

# Part 6.4
c.holds(
    "goal 72 from 28: the bet of 10 leads to 48 or 18, and takes 13/3",
    28 + 2 * 10 == 48
    and 48 + 2 * 12 == 72
    and 48 - 12 == 36
    and 28 - 10 == 18
    and 1 + F(2, 3) * (1 + F(1, 3) * 3) + F(1, 3) * 6 == F(13, 3),
)
c.prose(
    r"= \frac{13}{3} = <>$ plays, where every threshold rule needs <> or more.",
    13 / 3,
    14 / 3,
)
c.holds(
    "stepping stones for a goal of 100",
    "At \\$50, \\$25 and \\$12.50." in c.raw
    and (100 / 2, 100 / 4, 100 / 8) == (50, 25, 12.5),
)

# Part 6.5
c.holds(
    "on the 70% coin Kelly stakes 40%, and a head multiplies by 1.4",
    round(2 * 0.7, 12) == 1.4,
)
c.prose(
    r"The highest stone is one head from the goal, at $500{,}000/1.4 = <>$ dollars.",
    5e5 / 1.4,
    about=True,
)
c.prose(
    r"Two heads multiply the money by $1.4^2 = <>$, and three heads by $1.4^3 = <>$.",
    1.4**2,
    1.4**3,
)
c.prose(
    r"So the next two are at $500{,}000/1.96 = <>$ and $500{,}000/2.744 = <>$ dollars.",
    5e5 / 1.96,
    5e5 / 2.744,
    about=True,
)
c.prose(r"and $220{,}000/780{,}000 = <>$.", 220 / 780)
c.holds(
    "from 800,000 the bet to the goal is 25%",
    200_000 / 800_000 == 0.25 and "you need \\$200,000, which is 25%" in c.raw,
)
c.prose(
    r"Bet A takes $1 + 0.6 \times 10 + 0.4 \times 14 = <>$ tosses on average, and bet B takes $1 + 0.6 \times 9 + 0.4 \times 16 = <>$.",
    1 + 0.6 * 10 + 0.4 * 14,
    1 + 0.6 * 9 + 0.4 * 16,
)
c.prose(
    r"Kelly needs <> tosses, and the fastest strategy <>.",
    race("Kelly").plays,
    fine["plays_from_1e_6"],
)
c.holds(
    "four tosses are less than 1% of the race",
    (race("Kelly").plays - fine["plays_from_1e_6"]) / race("Kelly").plays < 0.01,
)

# --- the reader review of 2026-12-20 -------------------------------------------------------
# 6.1: the cover's division holds to the last printed digit
c.holds(
    "6.1 cover: 13.82 / 0.02014 = 686",
    round(log(1e6), 2) == 13.82
    and round(mu, 5) == 0.02014
    and round(13.82 / 0.02014) == 686
    and "13.82 / 0.02014 = 686 tosses" in c.raw,
)
c.holds("6.1: the race climbed 13.8155 + 0.1461", "climbed $13.8155 + 0.1461$" in c.raw)
# 6.3: a steady stake's own growth rate is its speed
c.prose(r"On the 60% coin $\mu(0.3) = <>$ ([Part 6.2]", mu - short30)
c.holds(
    "6.3: a steady stake's bill: T mu* = way + overshoot + T (mu* - mu(f)) gives T = (way + overshoot) / mu(f)",
    abs(race("30%").plays * (mu - short30) - (log(GOAL) + race("30%").overshoot))
    < 0.05,
)
c.holds(
    "6.3 cover: the dashed line is 9.05 tosses below Kelly",
    round(log(1.2) / mu, 2) == 9.05,
)
c.holds(
    "6.3: no rival's overshoot moves it two tosses, whatever the goal",
    "whatever the goal" in c.text,
)
# 6.4: the threshold rule between $24 and $28
c.holds(
    "6.4: from $28 a loss leaves $24, one doubling (3 plays), so $28 takes 2 and $14 takes 5",
    1 + F(1, 3) * 3 == 2
    and 1 + F(2, 3) * 2 + F(1, 3) * (3 + 5) == 5
    and 28 - F(36 - 28, 2) == 24
    and Rc.hayes_threshold_T(F(14, 36), F(26, 36)) == 5
    and r"$1 + \frac13 \times 3 = 2$ plays, and \$14 take 5" in c.raw,
)
c.holds(
    "6.4: below $12 the bet to the goal is more than you have",
    (36 - 11) / 2 > 11 and (36 - 12) / 2 == 12,
)
# 6.5: the fastest strategy leaves Kelly's 20% from about 44% of the goal on
leaves = min(
    x for x, s in zip(best["xi"], best["stake"], strict=True) if abs(s - 0.2) > 0.005
)
c.holds(f"6.5: the fastest stake leaves 20% at {leaves:.4f}", round(leaves, 2) == 0.44)
c.holds(
    "6.5: the golden box writes m_step throughout",
    "\\,m)" not in c.raw and "6m +" not in c.raw,
)
# 6.6: the formula for the variance of T(x), next to the exact one
approx = 0.24 * log(1.5) ** 2 / mu**2 * race("Kelly").plays
c.prose("which gives <> <br> exactly 67,160", approx, about=True)

c.finish()
