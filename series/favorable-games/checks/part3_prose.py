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
    "favorable-games-fair-against-kelly",
    "favorable-games-big-lead",
    "favorable-games-fatou",
    "favorable-games-no-debt",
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
c.prose("so it multiplies the ratio by $2/1.2 = <>$, which is $5/3$", 2 / 1.2)
c.prose(
    "so it multiplies their ratio to Kelly by $2/1.2 = <>$, which is $5/3$", 2 / 1.2
)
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
    "If the first toss lands heads, they hold <> against Kelly's <>. That is a ratio of $5/3$, and it stays there",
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
for side, chance, mine, kelly, ratio in c.table("tbl-ratio"):
    sign = 1 if side == "heads" else -1
    c.cell(f"tbl-ratio {side}: chance", 0.6 if sign == 1 else 0.4, chance)
    c.cell(f"tbl-ratio {side}: you", 1 + sign * 0.5, mine)
    c.cell(f"tbl-ratio {side}: Kelly", 1 + sign * 0.2, kelly)
    worked, shown = c.equation(ratio)
    c.cell(f"tbl-ratio {side}: ratio", (1 + sign * 0.5) / (1 + sign * 0.2), shown)
    c.cell(f"tbl-ratio {side}: worked", worked, shown)
c.holds("the tail throws you further than the head", 1 - 0.625 > 1.25 - 1)
c.prose(
    "a stake of 50% on this toss lifts your mean from <> to <>.",
    1,
    0.6 * 1.5 + 0.4 * 0.5,
)
c.prose(
    "\\frac{0.6}{1.2} \\times <> + \\frac{0.4}{0.8} \\times <> = \\tfrac12 \\times 1.5 + \\tfrac12 \\times 0.5 = <> .",
    1.5,
    0.5,
    0.6 / 1.2 * 1.5 + 0.4 / 0.8 * 0.5,
)
c.prose("Kelly's two numbers, <> and <>, are twice the chances.", 2 * 0.6, 2 * 0.4)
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
c.prose("costs $10 \\times \\frac{1}{10} = <>$, and your budget is gone", 1)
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
    "A stake of 50% has a growth rate of <>, so that is $<> - <> = <>$ a toss, on average.",
    0.6 * math.log(1.5) + 0.4 * math.log(0.5),
    0.6 * math.log(1.5) + 0.4 * math.log(0.5),
    0.6 * math.log(1.2) + 0.4 * math.log(0.8),
    0.6 * math.log(1.25) + 0.4 * math.log(0.625),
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
    "After five tosses the chance of five heads is $0.6^5 = <>$, and the ratio is then $(5/3)^5 = <>$.",
    0.6**5,
    (5 / 3) ** 5,
)
c.prose("For a lead of 12.86 the bound is $1/12.86 = <>$.", 1 / 12.86)
c.prose(
    "The all-in gambler's ratio is <> or nothing, so nothing is wasted.", (5 / 3) ** 5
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
    "So with a chance of <> this gambler is <> richer than Kelly for ever. The price is a chance of <> to lose everything at the first toss.",
    0.6,
    2 / 1.2 - 1,
    0.4,
    about=True,
)
c.prose(
    "So with a chance of <> the lead is at most $1/0.9 = <>$ times Kelly's money. With a chance of <> it is at most <> times, which is just what the all-in-once gambler gets. And with a chance of <> it is at most ten times.",
    0.9,
    1 / 0.9,
    0.6,
    1 / 0.6,
    0.1,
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
# Part 3.3: the box, and the exercise on the 40% coin at odds of 3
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

# Part 3.4: a limit on debt, and one big bet on the 40% coin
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

# Part 3.1: the tree and the growth rates of the exercise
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

# Part 3.2: the furthest lead of the two programs, and the exercise
furthest = {}
for strategy in (chase, ride):
    furthest[strategy.__name__] = max(float(b) for _, _, b in play(strategy, 10))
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
c.prose("The ratio is <> or nothing, so nothing is wasted.", 2.5**2)
c.prose(
    "The rival's system would cost $4 \\times 0.3 = <>$, and the budget is 1.", 4 * 0.3
)
c.prose("which is <> at a stake of 50%", 1 + (0.5 - 0.2) ** 2 / (4 * 0.6 * 0.4))
c.prose(
    "What is left is the variance: $1.09375^{10} - 1 = <>$ after ten tosses.",
    1.09375**10 - 1,
)
c.prose(
    "the chance of being behind Kelly is <>", float(binom.cdf(6, 10, 0.6)), about=True
)
c.prose(
    "A head multiplies Kelly's money by $1 + f^* = 1 + p - q = 2p$, because $q = 1 - p$."
)


# --- the second pass: as n grows, with the number of heads -----------------------------------
# A steady stake f against Kelly on a coin at even money. After h heads in n tosses your ratio
# to Kelly is g(h)/g*(h) = e^(h a + (n - h) b). Each chance binom(n, h, p) times that ratio is
# binom(n, h, (1 + f)/2), a chance on another coin, so the mean is 1.
import numpy as np  # noqa: E402

WORLD_GDP = 1.17e14


def steps_of(f, p=0.6):
    """What a head and a tail add to the log of the ratio to Kelly."""
    a = math.log((1 + f) / (2 * p))
    b = math.log((1 - f) / (2 * (1 - p))) if f < 1 else -math.inf
    return a, b


def at_least(n, f, r=1.0, p=0.6, coin=None, complement=False):
    """P(ratio >= r) when the heads come from `coin` (the real coin by default)."""
    coin = p if coin is None else coin
    a, b = steps_of(f, p)
    if f >= 1:
        ok = n * a >= math.log(r) - 1e-12
        chance = coin**n if ok else 0.0
        return 1 - chance if complement else chance
    t = (math.log(r) - n * b) / (a - b)
    if a > b:
        k = math.ceil(t - 1e-9)
        return binom.cdf(k - 1, n, coin) if complement else binom.sf(k - 1, n, coin)
    k = math.floor(t + 1e-9)
    return binom.sf(k, n, coin) if complement else binom.cdf(k, n, coin)


def mu_even(f, p=0.6):
    return p * math.log1p(f) + (1 - p) * math.log1p(-f)


def sci(x):
    """Split x into a mantissa and a power of ten, the mantissa as the pages print it."""
    e = math.floor(math.log10(x))
    m = x / 10**e
    if round(m, 1) >= 10:
        m, e = m / 10, e + 1
    return m, e


def says_sci(before, x, after=""):
    m, e = sci(x)
    c.prose(f"{before}$<> \\times 10^{{{e}}}${after}", m)


def says_sci_complement(before, x, after=""):
    m, e = sci(x)
    c.prose(f"{before}$1 - <> \\times 10^{{{e}}}${after}", m)


def tables_n():
    """Every pipe table captioned {#tbl-n}, in page order: one each on 3.1 to 3.4."""
    lines = c.raw.splitlines()
    out = []
    for end, line in enumerate(lines):
        if "{#tbl-n}" not in line:
            continue
        while not lines[end].startswith("|"):
            end -= 1
        start = end
        while lines[start - 1].startswith("|"):
            start -= 1
        out.append(
            [
                [x.strip() for x in row.strip("|").split("|")]
                for row in lines[start + 2 : end + 1]
            ]
        )
    return out


T31, T32, T33, T34 = tables_n()

# 3.3: the mean of the ratio is 1 at every steady stake, by the binomial theorem
for n in (1, 5, 10, 40):
    for f in (0, 0.1, 0.3, 0.5, 0.8):
        a, b = steps_of(f)
        hs = np.arange(n + 1)
        mean = float(np.sum(binom.pmf(hs, n, 0.6) * np.exp(hs * a + (n - hs) * b)))
        tilted = binom.pmf(hs, n, (1 + f) / 2)
        c.holds(f"3.3: mean of the ratio is 1 (n {n}, f {f})", abs(mean - 1) < 1e-9)
        c.holds(
            f"3.3: binom(p) x ratio = binom((1+f)/2) (n {n}, f {f})",
            np.allclose(binom.pmf(hs, n, 0.6) * np.exp(hs * a + (n - hs) * b), tilted),
        )
c.prose("But $(1 + 0.5)/2 = <>$, so most of the mean sits", 0.75)
c.prose(
    "A head multiplies your ratio by $1.5/1.2 = <>$, and a tail by $0.5/0.8 = <>$.",
    1.25,
    0.625,
)
c.prose("Take logs, and use $1/0.625 = <>$", 1.6)
c.prose("\\frac{\\log 1.6}{\\log 2} = <> ,", math.log(1.6) / math.log(2))
c.holds("3.3: 1.25 x 1.6 = 2", abs(1.25 * 1.6 - 2) < 1e-12)
level = math.log(1.6) / math.log(2)
c.prose("On the real coin that is 60%, below <>, so the first sum goes to 0.", level)
c.prose(
    "On the coin of the ratio's mean it is 75%, above <>, so the second sum goes to 1.",
    level,
)
c.holds(
    "3.3: the crowd's 60% is below the level share, the mean's 75% above",
    0.6 < level < 0.75,
)
mid50 = math.exp(mu_even(0.5) - mu_even(0.2))
hold50 = math.exp(0.75 * math.log(1.25) + 0.25 * math.log(0.625))
row = {r[0]: r for r in T33}
c.cell(
    "3.3 tbl-n: middle",
    mid50,
    row["The ratio of the gambler in the middle"][2].strip("$").split("^")[0],
)
c.cell(
    "3.3 tbl-n: holder",
    hold50,
    row["The ratio of a gambler whose share of heads is $\\frac{1 + f}{2}$"][2]
    .split(",")[0]
    .strip("$")
    .split("^")[0],
)
c.cell(
    "3.3 tbl-n: crowd",
    at_least(100, 0.5),
    row["The share of the crowd at or above Kelly"][2].split()[0],
)
c.cell(
    "3.3 tbl-n: their part",
    at_least(100, 0.5, coin=0.75),
    row["The part of the mean that they hold"][2].split()[0],
)
c.prose(
    "After 100 tosses <> of them hold as much as Kelly or more. Add up the ratios of the whole crowd, and those few have <> of the sum.",
    at_least(100, 0.5),
    at_least(100, 0.5, coin=0.75),
    about=True,
)
c.prose(
    "After 1,000 tosses it is about one gambler in seven million, and still they have nearly all of it."
)
c.holds(
    "3.3: it takes longer when the stake is close to 20%",
    all(
        at_least(1000, near) > at_least(1000, far)
        for near, far in (
            (0.25, 0.3),
            (0.3, 0.4),
            (0.4, 0.5),
            (0.5, 0.8),
            (0.15, 0.1),
            (0.1, 0.05),
            (0.05, 0.01),
        )
    ),
)
c.holds(
    "3.3: at 1,000 tosses the middle is far behind at 50%",
    1000 * mu_even(0.5) - 1000 * mu_even(0.2) < math.log(1e-20),
)
says_sci(
    "After 1,000 tosses the share is ", at_least(1000, 0.5), ", and those gamblers hold"
)
c.holds("3.3: about one in seven million", round(1 / at_least(1000, 0.5) / 1e6) == 7)
says_sci(
    "those gamblers hold all of the mean but ",
    at_least(1000, 0.5, coin=0.75, complement=True),
    " of it",
)
c.prose("holds $0.947^{100} = <>$ times Kelly's money after 100 tosses", mid50**100)
# the steps of the lab
c.prose("To be level with Kelly you need <> heads.", level)
c.prose(
    "A share of <> of the crowd is at or above Kelly, and they hold <> of the mean.",
    at_least(100, 0.5),
    at_least(100, 0.5, coin=0.75),
)
says_sci("Slide $n$ to 1,000: now ", at_least(1000, 0.5), " of the crowd holds")
says_sci_complement(
    "of the crowd holds ",
    at_least(1000, 0.5, coin=0.75, complement=True),
    " of the mean.",
)
level30 = -steps_of(0.3)[1] / (steps_of(0.3)[0] - steps_of(0.3)[1])
c.prose(
    "Now you need <> heads, and the mean sits at <>, close to the crowd's 60%.",
    level30,
    0.65,
)
c.prose(
    "So the mean escapes more slowly: <> of the crowd holds <> of the mean.",
    at_least(1000, 0.3),
    at_least(1000, 0.3, coin=0.65),
)
c.holds(
    "3.3 step 4: more slowly than at 50%", at_least(1000, 0.3) > at_least(1000, 0.5)
)
says_sci("At 10,000 tosses it is ", at_least(10000, 0.3), " of the crowd.")
# exercise 4: the cautious gambler at 10%
c.prose(
    "so it multiplies the ratio by $1.1/1.2 = <>$. A tail multiplies it by $0.9/0.8 = <>$.",
    1.1 / 1.2,
    0.9 / 0.8,
)
level10 = math.log(1.125) / (math.log(1.125) + math.log(1.2 / 1.1))
c.holds(
    "3.3 ex 4: at most, because fewer heads are better",
    steps_of(0.1)[0] < 0 < steps_of(0.1)[1],
)
c.prose(
    "After 1,000 tosses <> of them are level with Kelly or ahead, those who threw the most tails, and they hold <> of the mean.",
    at_least(1000, 0.1),
    at_least(1000, 0.1, coin=0.55),
    about=True,
)

# 3.4: doubling the bet on credit
for q, coin in ((0.5, "fair"), (0.4, "60%"), (0.55, "45%")):
    for n in (1, 3, 10, 30):
        winnings, debts = 1 - q**n, q**n * (2**n - 1)
        c.holds(
            f"3.4: mean = 1 - (2q)^n on the {coin} coin, n {n}",
            abs(winnings - debts - (1 - (2 * q) ** n)) < 1e-9,
        )
        c.holds(
            f"3.4: debts = (2q)^n - q^n on the {coin} coin, n {n}",
            abs(debts - ((2 * q) ** n - q**n)) < 1e-9,
        )
row = {r[0]: r for r in T34}
c.holds(
    "3.4 tbl-n: debts",
    row["The debts, shared over the crowd"][2:]
    == ["$1 - 0.5^n$", "$0.8^n - 0.4^n$", "$1.1^n - 0.55^n$"],
)
c.holds("3.4 tbl-n: means", row["The mean"][2:] == ["0", "$1 - 0.8^n$", "$1 - 1.1^n$"])
c.prose(
    "which is $-\\$<>$ after ten tosses and $-\\$<>$ after 100.",
    1.1**10 - 1,
    1.1**100 - 1,
    about=True,
)
c.prose(
    "After 47 losses in a row a gambler owes $2^{47} - 1$ dollars, which is $<> \\times 10^{14}$.",
    (2**47 - 1) / 1e14,
)
c.holds(
    "3.4: 47 is the first run whose debt passes world GDP",
    2**47 - 1 > WORLD_GDP > 2**46 - 1,
)
c.prose(
    "the chance of 47 losses in a row is $0.5^{47} = <> \\times 10^{-15}$",
    0.5**47 / 1e-15,
)
says_sci(
    "The chance of still losing is ",
    0.5**10,
    ", one in 1,024, and each of those gamblers owes \\$1,023.",
)
c.prose(
    "Shared over the crowd, the debts come to \\$<>, the same as the winnings",
    1 - 0.5**10,
)
says_sci("The chance of still losing is ", 0.55**100, ".")
c.prose(
    "The debts, shared over the crowd, come to \\$<>, and the mean is −\\$<>.",
    1.1**100 - 0.55**100,
    1.1**100 - 1,
    about=True,
)
c.prose(
    "shared over the crowd they come to \\$<>, and the mean is \\$<>.",
    0.8**10 - 0.4**10,
    1 - 0.8**10,
)
# exercise 4: the limit of $1,000 on the 45% coin
c.holds("3.4 ex 4: stuck after nine losses", 2**9 - 1 <= 1000 < 2**10 - 1)
c.prose("On the 45% coin the chance of nine tails in a row is $0.55^9 = <>$.", 0.55**9)
c.prose(
    "$(1 - 0.55^9) \\times 1 - 0.55^9 \\times 511 = 1 - 512 \\times 0.55^9 = -\\$<>$",
    1.1**9 - 1,
)
c.prose(
    "On the fair coin the same sum is $1 - 512 \\times 0.5^9 = <>$.", 1 - 512 * 0.5**9
)
c.holds(
    "3.4: with a limit the system is fair on a fair coin, and loses on a coin against you",
    all(1 - 512 * (1 - p) ** 9 < 0 for p in (0.3, 0.4, 0.45, 0.49)),
)
c.prose(
    "The mean of those numbers is $0.6 \\times \\frac53 + 0.4 \\times 0 = <>$, the same as the mean after every toss.",
    1,
)
c.holds(
    "3.4 ex 4: the three forms agree",
    abs((1 - 0.55**9) - 0.55**9 * 511 - (1 - 1.1**9)) < 1e-12,
)

# 3.5: four questions for anyone who claims to beat Kelly
c.prose(
    '"A 30% chance of four times Kelly\'s money" makes $4 \\times 0.3 = <>$.', 4 * 0.3
)
c.prose(
    "A 60% chance of 1.5 times Kelly's money uses up $0.6 \\times 1.5 = <>$. That leaves at most <> for the other <>.",
    0.9,
    1 - 0.6 * 1.5,
    0.4,
)
c.holds("... a quarter of Kelly's money", abs((1 - 0.6 * 1.5) / 0.4 - 0.25) < 1e-12)
c.prose(
    "At a stake of 50% on the 60% coin it is <> times as large after 100 tosses.",
    (1.1 / 1.04) ** 100,
    about=True,
)
c.holds("... the middle has less than half a percent", 1.25**60 * 0.625**40 < 0.005)
c.prose(
    "about <> of them end up with nearly <> times Kelly's money. Ask the other <>",
    1000 * 0.6**5,
    (5 / 3) ** 5,
    1000 - round(1000 * 0.6**5),
    about=True,
)

# 3.1: three ways to compare yourself with Kelly
for n in (1, 4, 12):
    hs = np.arange(n + 1)
    for f in (0.1, 0.5, 0.9):
        fair = float(
            np.sum(binom.pmf(hs, n, 0.5) * (1 + f) ** hs * (1 - f) ** (n - hs))
        )
        c.holds(
            f"3.1: the mean of the ratio is the mean on a fair coin, 1 (n {n}, f {f})",
            abs(fair - 1) < 1e-12,
        )
row = {r[0]: r for r in T31}
cells = row["Your mean ÷ Kelly's mean"]
c.holds(
    "3.1 tbl-n: 1.02/1.04 and 1.10/1.04",
    "0.981^n" in cells[2] and "1.058^n" in cells[3],
)
c.holds(
    "3.1 tbl-n: the ratios round",
    f"{1.02 / 1.04:.3f}" == "0.981" and f"{1.1 / 1.04:.3f}" == "1.058",
)
cells = row["The ratio of the gambler in the middle"]
r10, r50 = mu_even(0.1) - mu_even(0.2), mu_even(0.5) - mu_even(0.2)
c.holds("3.1 tbl-n: the rates", f"{r10:.4f}" == "-0.0051" and f"{r50:.4f}" == "-0.0541")
c.holds(
    "3.1 tbl-n: as powers",
    f"{math.exp(r10):.3f}" == "0.995" and f"{math.exp(r50):.3f}" == "0.947",
)
c.holds("3.1 tbl-n: the cells say so", "0.995^n" in cells[2] and "0.947^n" in cells[3])
c.prose(
    "Every toss multiplies the mean of the crowd's money by <>, and the mean of Kelly's money by <>. After 100 tosses that makes $(1.10/1.04)^{100} = <>$ times the mean of Kelly's money.",
    0.6 * 1.5 + 0.4 * 0.5,
    0.6 * 1.2 + 0.4 * 0.8,
    (1.1 / 1.04) ** 100,
    about=True,
)
c.prose(
    "Their ratio is $1.25^{60} \\times 0.625^{40} = <>$, so Kelly holds",
    1.25**60 * 0.625**40,
)
c.prose("so Kelly holds <> times as much.", 1 / (1.25**60 * 0.625**40), about=True)
c.holds(
    "60 heads is the middle of 100 tosses of the 60% coin",
    binom(100, 0.6).cdf(59) < 0.5 <= binom(100, 0.6).cdf(60),
)
c.holds(
    "3.1: below Kelly's stake the mean in dollars looks worse than the middle",
    (1.02 / 1.04) ** 100 < math.exp(100 * r10),
)
says_sci("Your mean is now ", (1.1 / 1.04) ** 1000, " times Kelly's")
says_sci("holds ", math.exp(1000 * r50), " times as much as Kelly")
c.prose(
    "Your mean is ×<> Kelly's mean, but the gambler in the middle holds ×<> Kelly's money.",
    (1.02 / 1.04) ** 100,
    math.exp(100 * r10),
)
# exercise 4: the rival at 30% on the 40% coin at odds of 3
c.prose("A stake of 30% earns $0.2 \\times 0.3 = <>$ on average", 0.2 * 0.3)
c.prose(
    "so the rival's mean grows by a factor of $<>$ a bet, and Kelly's by $<>$.",
    1 + 0.2 * 0.3,
    1 + 0.2 * 0.1,
)
c.prose(
    "After 100 bets the rival's mean is $(1.06/1.02)^{100} = <>$ times Kelly's mean.",
    (1.06 / 1.02) ** 100,
)
rival = math.exp(
    100
    * (
        0.4 * math.log(1.6)
        + 0.6 * math.log(0.7)
        - 0.4 * math.log(1.2)
        - 0.6 * math.log(0.9)
    )
)
c.prose("And the rival in the middle of the crowd holds <> times Kelly's money", rival)

# 3.2: the chance of a lead of r, against the bound 1/r
for n in (1, 7, 20):
    for f in (0.3, 0.5, 1.0):
        for r in (1.5, 2, 10):
            c.holds(
                f"3.2: Markov for a steady stake (n {n}, f {f}, r {r})",
                at_least(n, f, r) <= 1 / r + 1e-12,
            )
NS = np.arange(1, 10001)


def chance_curve(f, r):
    """P(ratio >= r) at every n from 1 to 10,000, on the 60% coin."""
    a, b = steps_of(f)
    if f >= 1:
        return np.where(NS * a >= math.log(r) - 1e-12, 0.6**NS, 0.0)
    k = np.ceil((math.log(r) - NS * b) / (a - b) - 1e-9)
    return binom.sf(k - 1, NS, 0.6)


peaks = {}
for f in (0.3, 0.5, 1.0):
    curve = chance_curve(f, 10)
    i = int(np.argmax(curve))
    peaks[f] = (float(curve[i]), int(NS[i]))
row = [r for r in T32]
c.holds(
    "3.2 tbl-n: rows",
    [r[0] for r in row]
    == [
        "after 10 tosses",
        "after 100 tosses",
        "after 1,000 tosses",
        "the largest chance after any one toss, and when",
        "as $n$ grows",
    ],
)
for i, n in enumerate((10, 100, 1000)):
    for j, f in enumerate((0.3, 0.5, 1.0)):
        cell = row[i][j + 1]
        value = at_least(n, f, 10)
        if "times" in cell:
            m, e = sci(value)
            c.holds(f"3.2 tbl-n: {n} at {f}: {cell}", f"10^{{{e}}}" in cell)
            c.cell(f"3.2 tbl-n: {n} at {f}", m, cell.strip("$").split()[0])
        else:
            c.cell(f"3.2 tbl-n: {n} at {f}", value, cell)
for j, f in enumerate((0.3, 0.5, 1.0)):
    value, when = peaks[f]
    shown, after = row[3][j + 1].split(", after ")
    c.cell(f"3.2 tbl-n: peak at {f}", value, shown)
    c.holds(
        f"3.2 tbl-n: peak at {f} after {when}",
        after == f"{when} tosses" or after == f"{when:,} tosses",
    )
c.holds(
    "3.2: none of them gets to the bound of 0.1",
    all(v < 0.1 for v, _ in peaks.values()),
)
grid = [round(0.3 + 0.05 * i, 2) for i in range(15)]
grid_peaks = []
for f in grid:
    curve = chance_curve(f, 10)
    i = int(np.argmax(curve))
    grid_peaks.append((float(curve[i]), int(NS[i]), float(curve[999])))
c.holds(
    "3.2: of the three, bolder stakes peak higher",
    peaks[0.3][0] < peaks[0.5][0] < peaks[1.0][0],
)
c.holds(
    "3.2: of the three, bolder stakes peak sooner",
    peaks[0.3][1] > peaks[0.5][1] > peaks[1.0][1],
)
c.holds(
    "3.2: on a grid, a bolder stake never peaks lower",
    all(x[0] <= y[0] + 1e-12 for x, y in zip(grid_peaks, grid_peaks[1:])),
)
c.holds(
    "3.2: bolder stakes peak sooner",
    all(x[1] >= y[1] for x, y in zip(grid_peaks, grid_peaks[1:])),
)
c.holds(
    "3.2: bolder stakes have fallen further by 1,000 tosses",
    all(x[2] > y[2] for x, y in zip(grid_peaks, grid_peaks[1:])),
)
c.prose("After the fifth toss their ratio is $(5/3)^5 = <>$ or 0", (5 / 3) ** 5)
c.prose(
    "The bound is 0.1, and the chance is <>. Slide $n$, and watch the line climb to its peak of <> after <> tosses, and then fall out of the picture.",
    at_least(100, 0.5, 10),
    *peaks[0.5],
)
c.prose("ten heads in a row only make $1.25^{10} = <>$.", 1.25**10)
c.prose(
    "After <> tosses it is <>, and at no other toss is it larger. After 100 tosses it is <>, and after 1,000 tosses it is about one in twenty million.",
    peaks[0.5][1],
    peaks[0.5][0],
    at_least(100, 0.5, 10),
)
c.holds("3.2: one in twenty million", round(1 / at_least(1000, 0.5, 10) / 1e7) == 2)
c.holds(
    "3.2: no chance before the eleventh toss, then some",
    all(at_least(n, 0.5, 10) == 0 for n in range(1, 11)) and at_least(11, 0.5, 10) > 0,
)
c.holds("3.2 step 1: zero after ten tosses", at_least(10, 0.5, 10) == 0)


def ever_at_least(r, f, p=0.6, tosses=4000):
    """The chance that the ratio is r or more after some toss, followed head by head."""
    a, b = steps_of(f, p)
    k = np.arange(tosses + 1)
    here = np.zeros(tosses + 1)
    here[0], reached = 1.0, 0.0
    for n in range(1, tosses + 1):
        here = (1 - p) * here + p * np.concatenate(([0.0], here[:-1]))
        over = (k <= n) & (k * a + (n - k) * b >= math.log(r) - 1e-12)
        reached += here[over].sum()
        here[over] = 0.0
    return reached


c.prose(
    "The chance of being ten times ahead at some toss or other is <>.",
    ever_at_least(10, 0.5),
    about=True,
)
c.holds(
    "3.2: with a good chance of a lead you risk more than you win",
    all(
        chance * (lead - 1) / (1 - chance) > lead - 1
        for chance in (0.51, 0.6, 0.9)
        for lead in (1.01, 1 / chance)
    )
    and 1 - 0.75 / 0.8 > 1.25 / 1.2 - 1,
)
c.prose(
    "The chance is <>, which is $0.6^5$, and at no other toss is it larger.", 0.6**5
)
curve2 = chance_curve(0.5, 2)
i2 = int(np.argmax(curve2))
c.prose(
    "The chance is largest after <> tosses, <>. The bound is <>, so this gambler gets a third of it.",
    int(NS[i2]),
    float(curve2[i2]),
    0.5,
)
c.holds(
    "3.2 step 4: a third of the bound",
    round(3 * float(curve2[i2]) / 0.5) == 1
    and abs(float(curve2[i2]) / 0.5 - 1 / 3) < 0.02,
)
curve2all = chance_curve(1.0, 2)
# exercise 4: all in on the 40% coin at odds of 3, a lead of ten
c.prose(
    "so it is $2.5^2 = <>$ after two heads, which is not enough, and $2.5^3 = <>$ after three.",
    2.5**2,
    2.5**3,
)
c.prose("with a chance of $0.4^3 = <>$", 0.4**3)
c.prose("because $0.064 \\times 15.6 = <>$", 0.4**3 * 2.5**3)

# 3.5: the bullet
c.prose(
    "the share of the crowd at or above Kelly is <> after ten tosses, <> after 100",
    at_least(10, 0.5),
    at_least(100, 0.5),
)
says_sci("after 100 and ", at_least(1000, 0.5), " after 1,000.")
c.prose(
    "The part of the mean that they hold is <>, <> and",
    at_least(10, 0.5, coin=0.75),
    at_least(100, 0.5, coin=0.75),
)
says_sci_complement(
    "The part of the mean that they hold is 0.78, 0.96 and ",
    at_least(1000, 0.5, coin=0.75, complement=True),
    ".",
)
c.prose(
    "The gambler in the middle has a ratio of $<>^n$, while your mean in dollars is $<>^n$ times Kelly's",
    mid50,
    1.1 / 1.04,
)
c.prose(
    "And the chance of ten times Kelly's money is at most <>, after <> tosses",
    *peaks[0.5],
)

# --- the notation pass (Ravi, 2026-12-21) -----------------------------------------------
# Kelly's money is z_n(h; f^*), the same function at Kelly's stake; the coin of the ratio's
# mean is (1 + f)/2; no old form is left on a Part 3 page.
for snippet in (
    r"z_n(h; f^*) = (1 + f^*)^h (1 - f^*)^{n - h} = (2p)^h (2q)^{n - h}",
    r"Your ratio to Kelly is $z_n(N_n; f)/z_n(N_n; f^*)$, a function of $N_n$ alone.",
    "so we call it the **coin of the ratio's mean**",
    "The log of your ratio grows by your growth rate less Kelly's.",
    r"**Who decides what.** You decide your stake $f$. The coin gives $p$, and with it Kelly's stake $f^*(p) = p - q$",
    "**Who decides what.** You decide the rule: double the bet after every loss",
    r"**Who decides what.** You decide $f$. The coin gives $p$, and with it Kelly's stake $f^*(p)$.",
    "**Who decides what.** You decide your stake $f$, and the lead $r$ that you hope for.",
):
    c.prose(snippet)
# Kelly's money after h heads is the same function at Kelly's stake, on every coin
for p_, n_ in ((0.6, 10), (0.55, 7), (0.7, 12)):
    fk = 2 * p_ - 1
    c.holds(
        f"z_n(h; f*) = (2p)^h (2q)^(n - h) on the {p_:.0%} coin",
        all(
            math.isclose(
                (1 + fk) ** h * (1 - fk) ** (n_ - h),
                (2 * p_) ** h * (2 - 2 * p_) ** (n_ - h),
            )
            for h in range(n_ + 1)
        ),
    )
# 3.5's letters: z_2(2; 1) = 4 and z_2(2; f^*) = 1.44 on the 60% coin
# 3.3's row: the gambler with a share (1 + f)/2 of heads at 50% has a ratio of 1.051^n
c.holds(
    "3.3: share (1 + f)/2 = 75% at a stake of 50%, ratio 1.051^n",
    abs((1.5 / 1.2) ** 0.75 * (0.5 / 0.8) ** 0.25 - 1.051) < 5e-4,
)
for old in (
    r"\\mu\(f\)",
    r"\\sigma\(f\)",
    r"g\(N_n\)",
    r"(?<![a-z_])g\(h\)",
    r"(?<![a-z_])g\(np\)",
    r"g\^\*",
    r"\\mu\(0\.\d+\)",
    r"\\mu\(f\^\*\)",
    r"coin of the mean(?! for your money)",
):
    c.holds(f"no Part 3 page writes {old}", not re.search(old, c.raw))
for slug in PAGES:
    try:
        rows_n = Checker(slug).table("tbl-n")
    except StopIteration:
        continue
    head = Checker(slug).raw.split("{#tbl-n}")[0].rsplit("\n\n", 2)[-2]
    if "In letters" not in head:
        continue
    for row in rows_n:
        c.holds(
            f"{slug} tbl-n letters column has no decimals: {row[1][:40]}",
            not re.search(r"\d\.\d", row[1]),
        )

c.finish()
