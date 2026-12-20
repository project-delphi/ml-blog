"""Recompute every number that Part 3 writes by hand, and test its claims.

The lab's numbers are checked by widgets/check_part3.mjs.
"""

import math
import random
import re
from fractions import Fraction
from itertools import product

from prosecheck import Checker
from scipy.stats import binom

# Part 3 is five pages. A number may stand on any of them.
PAGES = (
    "favorable-games-fatou",
    "favorable-games-no-debt",
    "favorable-games-fair-against-kelly",
    "favorable-games-big-lead",
    "favorable-games-press-play-3",
)
c = Checker(*PAGES)
HALF, FIFTH = Fraction(1, 2), Fraction(1, 5)
SIX, FOUR = Fraction(6, 10), Fraction(4, 10)


def kelly_stake(p, o=2):
    return max(Fraction(0), (p * o - 1) / (Fraction(o) - 1))


def ratio_factors(f, p, o=2):
    """What a win and a loss multiply the ratio to Kelly by, when you stake f."""
    best = kelly_stake(p, o)
    return (1 + (o - 1) * f) / (1 + (o - 1) * best), (1 - f) / (1 - best)


def mean_factor(f, p, o=2):
    win, loss = ratio_factors(f, p, o)
    return p * win + (1 - p) * loss


# --- the all-in gambler against Kelly --------------------------------------------------------
c.prose("The mean of their money grows by <> at every toss, without end.", 0.6 * 2 - 1)
c.prose("the mean of the all-in gambler grows by <> at every toss", 0.6 * 2 - 1)
c.prose("Our example is the 60% coin again, where Kelly stakes <>.", 0.2)
c.prose("On the 60% coin Kelly's factor is <>, and each head multiplies the ratio", 1.2)
c.prose("each head multiplies the ratio by $2/1.2 = <>$, which is $5/3$", 2 / 1.2)
for n, chance, all_in, kelly, ratio, mean in c.table("tbl-allin"):
    n = int(n)
    c.cell(f"tbl-allin {n}: chance", 0.6**n, chance)
    c.cell(f"tbl-allin {n}: all-in", 2.0**n, all_in)
    c.cell(f"tbl-allin {n}: Kelly", 1.2**n, kelly)
    c.cell(f"tbl-allin {n}: ratio", (2 / 1.2) ** n, ratio)
    c.cell(f"tbl-allin {n}: chance times ratio", 0.6**n * (2 / 1.2) ** n, mean)
c.holds("5/3 x 0.6 = 1", Fraction(5, 3) * SIX == 1)

# --- the line of 1,000 gamblers ---------------------------------------------------------------
c.prose(
    "After one toss the first <> in the line still held money, and each of them had <> times as much",
    1000 * 0.6,
    5 / 3,
)
c.prose(
    "After two tosses it was the first <>, with <> times as much. After three it was the first <>, with <> times as much.",
    360,
    (5 / 3) ** 2,
    216,
    (5 / 3) ** 3,
)
c.holds(
    "every block has the same area",
    all(1000 * SIX**n * Fraction(5, 3) ** n == 1000 for n in range(60)),
)
c.holds("number 300 is in two blocks only", 1000 * SIX**2 >= 300 > 1000 * SIX**3)
c.prose(
    "Number 300 has <> times Kelly's money after one toss, and <> times after two. After three tosses only the first <> still hold money.",
    5 / 3,
    (5 / 3) ** 2,
    216,
)

c.prose(
    "Our line of 1,000 runs out of lucky gamblers at about the <>th toss. By then the chances leave <> of a gambler.",
    14,
    1000 * 0.6**14,
)
c.holds(
    "the lab rounds, so its gambler number 1 lasts one toss longer",
    0.6**15 <= (1 - 0.5) / 1000 < 0.6**14,
)
c.holds(
    "1,000 gamblers: somebody is left after 13 tosses, nobody after 14",
    1000 * SIX**13 >= 1 > 1000 * SIX**14,
)
c.holds(
    "a million: somebody is left after 27 tosses, nobody after 28",
    10**6 * SIX**27 >= 1 > 10**6 * SIX**28,
)
c.prose(
    "After <> tosses the chance of nothing but heads is one in <> million, the ratio is <> million",
    28,
    (5 / 3) ** 28 / 1e6,
    (5 / 3) ** 28 / 1e6,
)

# --- the crowd that doubles its bets ----------------------------------------------------------
c.prose("you are down $1 + 2 + 4 = <>$ dollars, and your next bet is <>.", 7, 8)
c.holds("a win at the fourth toss: 8 - 7 = 1", 8 - (1 + 2 + 4) == 1)
for n, won, ahead, losing, owes, mean in c.table("tbl-doubling"):
    n = int(n)
    c.cell(f"tbl-doubling {n}: have won", 1000 * (1 - 0.5**n), won)
    c.cell(f"tbl-doubling {n}: ahead by", 1, ahead)
    c.cell(f"tbl-doubling {n}: still losing", 1000 * 0.5**n, losing)
    c.cell(f"tbl-doubling {n}: owes", 2**n - 1, owes)
    c.cell(f"tbl-doubling {n}: mean", (1 - 0.5**n) - 0.5**n * (2**n - 1), mean)
c.prose(
    "<> gamblers are ahead by \\$1 each, and <> gamblers owe <> each, which is <> too",
    875,
    125,
    7,
    125 * 7,
)
c.prose(
    "After ten losses in a row you owe <>, and the chance of that is one in <>.",
    2**10 - 1,
    2**10,
)
c.holds(
    "... which cancels the winnings: 1,023 winners of $1 each",
    (1024 - 1) * 1 == 2**10 - 1,
)
c.prose(
    "Say that nobody may owe more than <>. After nine losses in a row you owe <>. The next bet would be <>",
    1000,
    2**9 - 1,
    2**9,
)
c.holds("... and losing it would take you over the limit", 511 + 512 > 1000 >= 511)
c.holds("about two gamblers in the 1,000 end like that", round(1000 / 2**9) == 2)
c.holds(
    "what they owe cancels what the others have won",
    Fraction(1, 512) * 511 == 1 - Fraction(1, 512),
)

# --- the all-in-once gambler, and the cap in the box ---------------------------------------------
c.prose(
    "On the 60% coin the winners hold <> against Kelly's <>, a ratio of $5/3$",
    2,
    1.2,
)
c.holds(
    "2/1.2 = 5/3, and 0.6 x 5/3 + 0.4 x 0 = 1",
    2 / Fraction(12, 10) == Fraction(5, 3) and SIX * Fraction(5, 3) == 1,
)
c.prose(
    "If one gambler in 1,000 is late, that is $0.01 + 0.1 = <>$. If one in a million is late, it is <>.",
    0.01 + 100 / 1000,
    0.01 + 100 / 1e6,
)

# --- one toss ------------------------------------------------------------------------------------
c.prose("it multiplies your ratio to Kelly by $1.5/1.2 = <>$", 1.5 / 1.2)
c.prose("it multiplies the ratio by $0.5/0.8 = <>$. The mean of the two is", 0.5 / 0.8)
c.prose("0.6 \\times <> + 0.4 \\times <> = <> + <> = <> .", 1.25, 0.625, 0.75, 0.25, 1)
for stake, head, tail, mean in c.table("tbl-onetoss"):
    f = Fraction(stake.split("%")[0]) / 100
    for side, cell, true in zip(("head", "tail"), (head, tail), ratio_factors(f, SIX)):
        worked, shown = c.equation(cell)
        c.cell(f"tbl-onetoss {stake}: {side}", float(true), shown)
        c.holds(
            f"tbl-onetoss {stake}: {side} is worked as {cell}",
            abs(worked - true) < 1e-12,
        )
    c.cell(f"tbl-onetoss {stake}: mean", float(mean_factor(f, SIX)), mean)
c.holds(
    "with an edge, the mean is 1 for every stake, chance and odds",
    all(
        mean_factor(Fraction(i, 20), Fraction(j, 40), o) == 1
        for i in range(21)
        for j in range(1, 40)
        for o in (Fraction(11, 10), Fraction(3, 2), 2, 3, 7)
        if Fraction(j, 40) * o > 1
    ),
)
c.holds(
    "without one it is 1 + (po - 1)f, so at most 1, and below 1 if the coin is against you and you bet",
    all(
        mean_factor(Fraction(i, 20), Fraction(j, 40), o)
        == 1 + (Fraction(j, 40) * o - 1) * Fraction(i, 20)
        <= 1
        for i in range(21)
        for j in range(1, 40)
        for o in (Fraction(11, 10), Fraction(3, 2), 2, 3, 7)
        if Fraction(j, 40) * o <= 1
    )
    and all(
        mean_factor(Fraction(i, 20), Fraction(j, 40), o) < 1
        for i in range(1, 21)
        for j in range(1, 40)
        for o in (Fraction(11, 10), Fraction(3, 2), 2, 3, 7)
        if Fraction(j, 40) * o < 1
    ),
)
c.holds(
    "Kelly's money: a head multiplies it by 2p and a tail by 2q",
    all(
        1 + kelly_stake(p) == 2 * p and 1 - kelly_stake(p) == 2 * (1 - p)
        for p in (Fraction(i, 40) for i in range(20, 41))
    ),
)
c.holds(
    "at any odds: a win multiplies it by po and a loss by qo/(o - 1)",
    all(
        1 + (o - 1) * kelly_stake(p, o) == p * o
        and 1 - kelly_stake(p, o) == (1 - p) * o / (o - 1)
        for p, o in ((SIX, 2), (FOUR, 3), (Fraction(9, 10), Fraction(4, 3)), (FIFTH, 7))
    ),
)
c.prose("0.45\\,(1 + f) + 0.55\\,(1 - f) = 1 - <> f", 0.1)
c.holds(
    "... as the formula says",
    mean_factor(HALF, Fraction(45, 100)) == 1 - Fraction(1, 10) * HALF,
)


# --- many tosses ---------------------------------------------------------------------------------
def play(strategy, tosses, p=SIX):
    """Every way that the tosses can land: its chance and the ratio to Kelly, exactly."""
    win, loss = 1 + kelly_stake(p), 1 - kelly_stake(p)
    for way in product("HT", repeat=tosses):
        chance = ratio = Fraction(1)
        for k, toss in enumerate(way):
            f = strategy(way[:k])
            chance *= p if toss == "H" else 1 - p
            ratio *= (1 + f) / win if toss == "H" else (1 - f) / loss
        yield way, chance, ratio


def looks_back(past):
    """50% first; then everything after a head, and nothing after a tail."""
    if not past:
        return HALF
    return Fraction(1) if past[0] == "H" else Fraction(0)


two = {"".join(w): (chance, ratio) for w, chance, ratio in play(looks_back, 2)}
for name, chance, mine, kelly, ratio, part in c.table("tbl-two"):
    way = "".join({"heads": "H", "tails": "T"}[t] for t in name.split(", "))
    true_chance, true_ratio = two[way]
    c.cell(f"tbl-two {way}: chance", float(true_chance), chance)
    worked, shown = c.equation(mine)
    c.cell(f"tbl-two {way}: gambler", worked, shown)
    worked_kelly, shown = c.equation(kelly)
    c.cell(f"tbl-two {way}: Kelly", worked_kelly, shown)
    c.holds(
        f"tbl-two {way}: the two divide to the ratio",
        abs(worked / worked_kelly - true_ratio) < 1e-12,
    )
    c.cell(f"tbl-two {way}: ratio", float(true_ratio), ratio)
    c.cell(f"tbl-two {way}: chance times ratio", float(true_chance * true_ratio), part)
c.holds(
    "tbl-two: the last column adds up to 1", sum(a * b for a, b in two.values()) == 1
)
c.prose(
    "**After a head** the ratio is <>. The second toss turns it into <> or <>.",
    1.25,
    1.25 * 2 / 1.2,
    0,
)
c.prose(
    "The mean of those is $0.6 \\times <> + 0.4 \\times 0 = <>$", 2.5 / 1.2, 0.6 * 2.083
)
c.prose(
    "**After a tail** the ratio is <>. The second toss turns it into <> or <>.",
    0.625,
    0.625 / 1.2,
    0.625 / 0.8,
)
c.prose(
    "or 0.781. The mean of those is $0.6 \\times <> + 0.4 \\times <> = <>$",
    0.625 / 1.2,
    0.625 / 0.8,
    0.6 * 0.521 + 0.4 * 0.781,
)
c.prose("It goes through all $2^{10} = <>$ ways", 2**10)

rng = random.Random(1961)
for trial in range(12):
    book = {}

    def any_stake(past, book=book):
        return book.setdefault(past, Fraction(rng.randrange(0, 101), 100))

    p = Fraction(rng.randrange(51, 100), 100)
    c.holds(
        f"a strategy with a random stake after every past, p = {p}: mean 1",
        sum(chance * ratio for _, chance, ratio in play(any_stake, 7, p)) == 1,
    )


def all_in(past):
    return Fraction(1)


def chase(past):
    return Fraction(4, 10) if past and past[-1] == "T" else Fraction(1, 10)


def ride(past):
    return Fraction(4, 10) if past and past[-1] == "H" else Fraction(1, 10)


leads, far_leads = {}, {}
for strategy in (all_in, chase, ride):
    results = list(play(strategy, 10))
    c.holds(
        f"{strategy.__name__}: the mean ratio after ten tosses is 1",
        sum(a * b for _, a, b in results) == 1,
    )
    ahead = float(sum(a for _, a, b in results if b > 1))
    far = float(sum(a for _, a, b in results if b >= 10))
    print(f"   {strategy.__name__:>6}: ahead {ahead:.1%}, ten times ahead {far:.1%}")
    leads[strategy.__name__], far_leads[strategy.__name__] = ahead, far
    c.holds(f"{strategy.__name__}: ten times ahead at most one time in ten", far <= 0.1)
c.prose(
    "Many strategies stay far below the bound: the program's `chase` and `ride` are never ten times ahead after ten tosses."
)
c.holds("... exactly never", far_leads["chase"] == far_leads["ride"] == 0)
c.prose(
    "After ten tosses, `chase` is ahead of Kelly with a chance of <>.", leads["chase"]
)
c.holds(
    "the all-in-once gambler does better still",
    max(leads.values()) == leads["chase"] < 0.6,
)


def chase_ahead(tosses, p=0.6):
    """The chance that `chase` is ahead of Kelly. Its ratio needs only two counts: the tails that
    follow a head (or start the game) and the tails that follow a tail.
    """
    now = {("H", 0, 0): 1.0}
    for _ in range(tosses):
        later = {}
        for (last, first_tails, more_tails), chance in now.items():
            tail = (
                ("T", first_tails + 1, more_tails)
                if last == "H"
                else ("T", first_tails, more_tails + 1)
            )
            for state, part in ((("H", first_tails, more_tails), p), (tail, 1 - p)):
                later[state] = later.get(state, 0.0) + chance * part
        now = later
    ahead = 0.0
    for (last, b, d), chance in now.items():
        after_tail = (
            b if last == "H" else b - 1
        )  # heads that follow a tail, at a stake of 40%
        log_ratio = (
            (tosses - b - d - after_tail) * math.log(1.1 / 1.2)
            + b * math.log(0.9 / 0.8)
            + after_tail * math.log(1.4 / 1.2)
            + d * math.log(0.6 / 0.8)
        )
        ahead += chance * (log_ratio > 1e-12)
    return ahead


c.holds(
    "the short way of counting agrees with the long one",
    abs(chase_ahead(10) - leads["chase"]) < 1e-12,
)
c.prose(
    "After 100 tosses it is <>, and after 400 tosses it is <>.",
    chase_ahead(100),
    chase_ahead(400),
    about=True,
)
c.prose("That was $0.6 \\times <> + 0.4 \\times <> = <>$.", 1.25, 0.625, 1)
c.prose("still the ratio moves, from <> to <> or <>.", 0.625, 0.625 / 1.2, 0.625 / 0.8)
c.holds(
    "the tree folded in two steps is the last column of the table added up",
    0.6 * (0.6 * 2.083 + 0)
    + 0.4 * (0.6 * 0.521 + 0.4 * 0.781)
    - (0.36 * 2.083 + 0.24 * 0.521 + 0.16 * 0.781)
    < 1e-12,
)
c.holds(
    "you are the challenger: the limit sign stays inside the box on Fatou's lemma",
    c.raw.count("\\lim") == 1
    and c.raw.index("\\lim") > c.raw.index("## Fatou's lemma, in letters"),
)
c.holds(
    "... and it fades from 10 to 50, 100, 200 and 400 tosses",
    chase_ahead(10)
    > chase_ahead(50)
    > chase_ahead(100)
    > chase_ahead(200)
    > chase_ahead(400),
)
MU = {f: 0.6 * math.log(1 + f) + 0.4 * math.log(1 - f) for f in (0.1, 0.2, 0.4)}
c.holds(
    "`chase` grows more slowly than Kelly",
    0.6 * MU[0.1] + 0.4 * MU[0.4] < MU[0.2],
)
c.prose(
    "their growth rate is $0.6 \\log 1.5 + 0.4 \\log 0.5 = <>$, with the natural log as before, and Kelly's is <>",
    0.6 * math.log(1.5) + 0.4 * math.log(0.5),
    0.6 * math.log(1.2) + 0.4 * math.log(0.8),
)
c.holds(
    "every other steady stake grows more slowly than 20%",
    all(
        0.6 * math.log(1 + f) + 0.4 * math.log(1 - f)
        < 0.6 * math.log(1.2) + 0.4 * math.log(0.8)
        for f in (i / 1000 for i in range(1000) if i != 200)
    ),
)
c.prose(
    "After five tosses of the 60% coin, <> of them hold <> times as much as Kelly",
    0.6**5,
    (5 / 3) ** 5,
)

# --- Markov's inequality -------------------------------------------------------------------------
c.prose(
    "At most <>, because <> gamblers with <> each have all the money there is.",
    100,
    100,
    10,
)
c.holds("100 gamblers with $10 each hold the $1,000", 100 * 10 == 1000)
c.prose(
    "For twice as much the chance is at most $1/2$, and for a hundred times as much it is at most $1/100$."
)
worst = 0.0
for stake in (0.0, 0.05, 0.1, 0.15, 0.25, 0.3, 0.4, 0.5, 0.7, 0.9, 0.99, 1.0):
    head, tail = ((1 + stake) / 1.2, (1 - stake) / 0.8)
    for n in (1, 2, 3, 4, 5, 8, 10, 20, 50, 100, 300, 1000):
        for lead in (2, 10, 100):
            chance = 0.0
            for heads in range(n + 1):
                if tail == 0:
                    log_ratio = heads * math.log(head) if heads == n else -math.inf
                else:
                    log_ratio = heads * math.log(head) + (n - heads) * math.log(tail)
                if log_ratio >= math.log(lead):
                    chance += binom.pmf(heads, n, 0.6)
            worst = max(worst, chance * lead)
c.holds(
    f"steady stakes: chance of a lead, times the lead, is at most 1 (largest {worst:.3f})",
    0.5 < worst <= 1 + 1e-9,
)

# --- a good chance of a small lead ------------------------------------------------------------------
c.prose(
    "With a chance of <> they end up <> richer than Kelly. The price is a chance of <> to lose everything",
    0.6,
    2 / 1.2 - 1,
    0.4,
    about=True,
)
c.prose(
    "So a chance of <> needs $r$ to be <> or less. A chance of <> needs <> or less, which is just what the all-in-once gambler gets. And a chance of <> needs <> or less.",
    0.9,
    1 / 0.9,
    0.6,
    1 / 0.6,
    0.1,
    10,
)
c.prose("The chance of being four times as rich is at most $1/4$")
c.holds("a 30% chance of four times as much breaks the rule", 0.3 * 4 > 1)
once = list(play(lambda past: FIFTH if past else Fraction(1), 8))
c.holds(
    "all in once, then Kelly: the ratio is 5/3 or 0",
    {b for _, _, b in once} == {Fraction(5, 3), Fraction(0)},
)
c.holds(
    "... 5/3 with chance 0.6, and the mean is 1",
    sum(a for _, a, b in once if b) == SIX and sum(a * b for _, a, b in once) == 1,
)
c.holds(
    "a lead of 1.05 can be had with chance 0.9 at the risk of ending at about half",
    (1 - 0.9 * 1.05) / 0.1 > 0.5,
)

# --- try it yourself: the 40% coin at odds of 3 -------------------------------------------------------
c.prose(
    "The Kelly gambler stakes <>, so a head multiplies their money by <> and a tail by <>.",
    0.1,
    1.2,
    0.9,
)
win, loss = ratio_factors(Fraction(3, 10), FOUR, 3)
c.prose(
    "A head multiplies the rival's money by $1 + 2 \\times 0.3 = <>$, so it multiplies the ratio by $1.6/1.2 = <>$.",
    1.6,
    float(win),
)
c.prose("A tail multiplies it by $0.7/0.9 = <>$.", float(loss))
c.prose(
    "$0.4 \\times <> + 0.6 \\times <> = <> + <> = 1$",
    float(win),
    float(loss),
    float(FOUR * win),
    float(SIX * loss),
)
c.prose("They need three heads in a row, which has chance $0.4^3 = <>$.", 0.4**3)
c.prose(
    "Each head multiplies their money by 3 and Kelly's by 1.2, so it multiplies the ratio by <>.",
    3 / 1.2,
)
c.prose(
    "After three heads the ratio is $2.5^3 = <>$. (The mean is $<> \\times <> = 1$.)",
    2.5**3,
    0.064,
    15.625,
)
c.holds("0.064 x 15.625 = 1", FOUR**3 * Fraction(5, 2) ** 3 == 1)
c.prose("The chance of being four times as rich is at most $1/4$, or <>.", 0.25)

# --- the letters, and the sentences that later parts quote ------------------------------------------------
c.prose(
    "the money of the gambler we are judging, after $n$ tosses | <> after two heads |",
    4,
)
c.prose(
    "the Kelly gambler's money after the same $n$ tosses | <> after two heads |", 1.2**2
)
c.prose("| the ratio to Kelly | <> after two heads |", (5 / 3) ** 2)
for sentence in (
    "The mean of the long run can differ from the means along the way.",
    "If a quantity can never go below 0, and its means along the way are never above 1, then the mean of the long run is not above 1 either.",
    "Measured against Kelly, a bet is fair at best. It never raises the mean of your ratio.",
    "In the long run too, no strategy has more than a one-in-ten chance of ending up ten times as rich as Kelly.",
    "No strategy's ratio to Kelly has a mean above 1, after any number of tosses.",
    "After any number of tosses, no strategy has more than a one-in-ten chance of holding ten times as much as Kelly.",
):
    c.prose(sentence)


# --- tbl-rv: the ratio to Kelly as a random variable (2026-12-19) ------------------------------------------------------
def spread(values, chances):
    """Mean and standard deviation of a distribution."""
    mean = sum(v * w for v, w in zip(values, chances))
    return mean, math.sqrt(sum(v * v * w for v, w in zip(values, chances)) - mean**2)


c.cell("tbl-rv: one toss at 50%, mean", spread([1.25, 0.625], [0.6, 0.4])[0], "1")
c.cell("tbl-rv: one toss at 50%, sd", spread([1.25, 0.625], [0.6, 0.4])[1], "0.306")
c.cell("tbl-rv: sd per unit of distance from Kelly", 1 / (2 * math.sqrt(0.24)), "1.021")
for stake in (0.0, 0.1, 0.2, 0.35, 0.5, 1.0):
    one = spread([(1 + stake) / 1.2, (1 - stake) / 0.8], [0.6, 0.4])
    c.holds(
        f"one toss at {stake}: mean 1, sd 1.021 times the distance from 20%",
        abs(one[0] - 1) < 1e-12
        and abs(one[1] - abs(stake - 0.2) / (2 * math.sqrt(0.24))) < 1e-9,
    )
for tosses, printed in ((1, "0.82"), (3, "1.9"), (10, "12.8")):
    allin = spread([(5 / 3) ** tosses, 0], [0.6**tosses, 1 - 0.6**tosses])
    c.cell(f"tbl-rv: all-in after {tosses} tosses, sd", allin[1], printed)
    c.cell(
        f"tbl-rv: all-in after {tosses} tosses, sd by formula",
        math.sqrt((5 / 3) ** tosses - 1),
        printed,
    )
    c.holds(f"all-in after {tosses} tosses: mean 1", abs(allin[0] - 1) < 1e-12)
c.cell("tbl-rv: all-in ratio after ten heads", (5 / 3) ** 10, "165.4")
c.cell("tbl-rv: chance of ten heads", 0.6**10, "0.006")
ten = [1.25**h * 0.625 ** (10 - h) for h in range(11)]
ten_chances = [binom(10, 0.6).pmf(h) for h in range(11)]
c.holds(
    "steady 50% after ten tosses: mean 1", abs(spread(ten, ten_chances)[0] - 1) < 1e-9
)
c.cell("tbl-rv: steady 50% after ten tosses, sd", spread(ten, ten_chances)[1], "1.20")
c.cell("the middle of the 50% gamblers after ten tosses", 1.25**6 * 0.625**4, "0.58")
c.holds(
    "6 heads is the middle of ten tosses",
    binom(10, 0.6).cdf(5) < 0.5 <= binom(10, 0.6).cdf(6),
)
c.cell(
    "gamblers in 100 behind Kelly after ten tosses at 50%",
    100 * sum(w for v, w in zip(ten, ten_chances) if v < 1),
    "62",
    about=True,
)

# --- the five pages: the sentences that each page added (2026-12-20) ------------------------------------
# Part 3.1: the box, and the exercise on the 40% coin at odds of 3
c.prose("the mean is $0.3 \\times 10 + 0.7 \\times 0 = <>$ dollars", 0.3 * 10)
c.prose(
    "After one toss of the 60% coin the mean of their money is $0.6 \\times 2 = <>$ dollars",
    0.6 * 2,
)
c.prose(
    "After ten tosses it is <>, although <> of the crowd hold <> each and the rest hold nothing.",
    1.2**10,
    0.6**10,
    2**10,
)
c.holds("... which is chance times value", abs(0.6**10 * 2**10 - 1.2**10) < 1e-12)
c.prose(
    "After two tosses $1{,}000 \\times 0.4^2 = <>$ gamblers hold money, and each has $2.5^2 = <>$ times as much as Kelly.",
    1000 * 0.4**2,
    2.5**2,
)
c.prose("The area of the block is $160 \\times 6.25 = <>$.", 160 * 6.25)
c.prose("because $1{,}000 \\times 0.4^7 = <>$", 1000 * 0.4**7)
c.holds("the 40% line runs out at the 8th toss", 1000 * FOUR**7 >= 1 > 1000 * FOUR**8)
c.prose(
    "So the line runs out at the <>th toss. On the 60% coin it took until the <>th.",
    8,
    14,
)
c.prose(
    "After twenty tosses it rests on one gambler in <> million.",
    0.4**-20 / 1e6,
    about=True,
)
c.prose("and $0.4 \\times 2.5 = <>$, so the mean is 1 after every toss", 1)

# Part 3.2: a limit on debt, and one big bet on the 40% coin
c.prose("the gambler owes $1 + 2 + 4 + 8 + 16 + 32 = <>$ dollars", 2**6 - 1)
c.prose(
    "The next bet would be <>, and losing it would bring the debt to <>, which is over the limit.",
    2**6,
    2**6 - 1 + 2**6,
)
c.holds("... and five losses are not enough to be stuck", 31 + 32 <= 100 < 63 + 64)
c.prose("The chance of six losses in a row is $1/64$.")
c.holds(
    "the mean of the long run under the limit is 0",
    Fraction(63, 64) * 1 - Fraction(1, 64) * 63 == 0,
)
c.prose(
    "the gambler holds <> against Kelly's <>, which is a ratio of <>",
    3,
    1.2,
    3 / 1.2,
)
c.prose("The mean of the long run is $0.4 \\times 2.5 + 0.6 \\times 0 = <>$", 1)
c.holds(
    "all in once on the 40% coin at odds of 3: ratio 5/2 with chance 0.4, mean 1",
    Fraction(3) / Fraction(12, 10) == Fraction(5, 2) and FOUR * Fraction(5, 2) == 1,
)

# Part 3.3: the tree and the growth rates of the exercise
head, tail = Fraction(16, 10) / Fraction(12, 10), Fraction(7, 10) / Fraction(9, 10)
c.prose(
    "so the ratio becomes $1.333 \\times 3/1.2 = <>$",
    float(head * 3 / Fraction(12, 10)),
)
c.prose(
    "the ratio becomes $0.778/1.2 = <>$ after a head, and $0.778/0.9 = <>$ after a tail",
    float(tail / Fraction(12, 10)),
    float(tail / Fraction(9, 10)),
)
c.prose("The upper pair gives $0.4 \\times 3.333 + 0.6 \\times 0 = <>$.", float(head))
c.prose(
    "The lower pair gives $0.4 \\times 0.648 + 0.6 \\times 0.864 = <> + <> = <>$.",
    float(FOUR * tail / Fraction(12, 10)),
    float(SIX * tail / Fraction(9, 10)),
    float(tail),
)
c.holds(
    "the exercise's tree folds to 1, exactly",
    FOUR * (FOUR * head * 3 / Fraction(12, 10))
    + SIX * (FOUR * tail / Fraction(12, 10) + SIX * tail / Fraction(9, 10))
    == 1,
)
mu_rival = 0.4 * math.log(1.6) + 0.6 * math.log(0.7)
mu_kelly3 = 0.4 * math.log(1.2) + 0.6 * math.log(0.9)
c.prose(
    "The rival's growth rate is $0.4 \\log 1.6 + 0.6 \\log 0.7 = <> - <> = <>$.",
    0.4 * math.log(1.6),
    -0.6 * math.log(0.7),
    mu_rival,
)
c.prose(
    "Kelly's is $0.4 \\log 1.2 + 0.6 \\log 0.9 = <> - <> = <>$.",
    0.4 * math.log(1.2),
    -0.6 * math.log(0.9),
    mu_kelly3,
)
c.prose(
    "So the log of the ratio falls by $0.0260 + 0.0097 = <>$ a toss",
    mu_kelly3 - mu_rival,
)
c.prose(
    "holds $1.333^{40} \\times 0.778^{60} = <>$ times Kelly's money",
    float(head) ** 40 * float(tail) ** 60,
)
c.holds(
    "40 heads is the middle of 100 tosses of the 40% coin",
    binom(100, 0.4).cdf(39) < 0.5 <= binom(100, 0.4).cdf(40),
)


def brink3(p=0.4, o=3):
    left, right = 0.1, 1.0
    for _ in range(60):
        half = (left + right) / 2
        if p * math.log(1 + (o - 1) * half) + (1 - p) * math.log(1 - half) > 0:
            left = half
        else:
            right = half
    return left


c.prose(
    "called the stake where that starts the *brink*. On this coin it is <>.)", brink3()
)
c.holds("... so the rival's own growth rate is below 0", mu_rival < 0 < mu_kelly3)

# Part 3.4: the furthest lead of the two programs, and the exercise
furthest = {}
for strategy in (chase, ride):
    furthest[strategy.__name__] = max(float(b) for _, _, b in play(strategy, 10))
c.prose(
    "The furthest that either of them gets is <> times Kelly's money.",
    max(furthest.values()),
)
c.prose(
    "For a lead of 6.25 the bound is $1/6.25 = <>$, and that is the all-in gambler's chance exactly.",
    1 / 6.25,
)
c.holds(
    "... 0.4 squared, and 2.5 squared",
    FOUR**2 == Fraction(16, 100) == 1 / Fraction(5, 2) ** 2,
)
c.prose(
    "A chance of 50% needs $1/r$ to be at least 0.5, so $r$ is <> or less.", 1 / 0.5
)
c.prose(
    "The bound for a lead of 2.5 is $1/2.5 = <>$, so this gambler is on the bound too.",
    1 / 2.5,
)
c.prose("The price is a chance of <> of losing everything at the first toss.", 0.6)
for n in range(1, 6):
    c.holds(
        f"all-in after {n} tosses lies on the bound 1/r",
        SIX**n == 1 / Fraction(5, 3) ** n,
    )

# every page keeps the sentences that the series quotes, and the lab page has the four rows
c.holds(
    "the table of Part 3 has four rows",
    len(
        re.findall(
            r"^\| \$(?:V_k / V_k\^\*\$,|S_n/S_n\^\*\$ (?:for|in) )",
            c.posts[4].read_text(),
            flags=re.M,
        )
    )
    == 4,
)
c.holds(
    "the letters box and the play lab have their anchors on the lab page",
    "{#letters .callout-note" in c.posts[4].read_text()
    and "{#play-lab}" in c.posts[4].read_text(),
)

# --- after the reader review of the five pages (2026-12-20) ----------------------------------------------
c.prose(
    "The path climbs for nine tosses, to $(5/3)^9 = <>$ times Kelly's money.",
    (5 / 3) ** 9,
)
c.prose(
    "about <> gamblers who are 1 dollar ahead, against about <> who owe <> dollars each",
    1000 - 1000 * 0.5**5,
    1000 * 0.5**5,
    2**5 - 1,
    about=True,
)
c.prose(
    "After one toss they are <> gamblers who owe 1 dollar and <> who are 1 dollar ahead.",
    500,
    500,
)
c.prose(
    "That alone is a mean of $r \\times 1/r = <>$, which is all the mean there is.", 1
)
c.prose("The all-in gambler's ratio is <> or nothing.", 2.5**2)
c.prose("which is <> at a stake of 50%", 1 + (0.5 - 0.2) ** 2 / (4 * 0.6 * 0.4))
c.prose(
    "What is left is the variance: $1.09375^{10} - 1 = <>$ after ten tosses.",
    1.09375**10 - 1,
)
c.prose(
    "the chance of being behind Kelly is <>", float(binom.cdf(6, 10, 0.6)), about=True
)
c.prose("a head multiplies Kelly's money by $1 + f^* = 2p$, because $q = 1 - p$")

c.finish()
