"""Recompute every number that Part 5 writes by hand, and test its claims.

The lab's numbers are checked by widgets/check_part5.mjs.
"""

import math
import random
import re
from itertools import product

import numpy as np
from prosecheck import REPO, Checker, num
from scipy.integrate import quad
from scipy.special import gammaln
from scipy.stats import binom, norm

PAGES = (
    "favorable-games-magnitude",
    "favorable-games-the-splitter",
    "favorable-games-the-learner",
    "favorable-games-endless-list",
    "favorable-games-shortfalls-add-up",
    "favorable-games-the-helper",
    "favorable-games-press-play-5",
)
c = Checker(*PAGES)
P, Q = 0.6, 0.4


def growth(f, p=P):
    """The growth rate of a stake; a stake below 0 is a bet on tails."""
    return p * math.log(1 + f) + (1 - p) * math.log(1 - f)


BEST = growth(0.2)


def shortfall(f):
    return BEST - growth(f)


def median(values, chances):
    order = np.argsort(values, kind="stable")
    total = np.cumsum(np.asarray(chances)[order])
    return float(np.asarray(values)[order][np.searchsorted(total, 0.5 * total[-1])])


# --- the introduction ----------------------------------------------------------------------------
h = np.arange(1001)
near = float(np.sum(binom.pmf(h, 1000, P)[np.abs(2 * (h + 1) / 1002 - 1.2) <= 0.03]))
c.prose(
    "After 1,000 tosses you usually stake between 17% and 23%, and that is close to Kelly's 20%."
)
c.holds(f"usually means about two games in three: {near:.0%}", 0.64 < near < 0.72)
c.holds(
    "half a dollar, a quarter, an eighth ... never add up to more than one dollar",
    sum(0.5**j for j in range(1, 60)) <= 1,
)

# --- sitting out ---------------------------------------------------------------------------------
mine = kelly = 1.0
missed = []
for toss, side, does, money, theirs, lead in c.table("tbl-sitting"):
    step = 1.2 if side == "head" else 0.8
    kelly *= step
    if does == "plays":
        mine *= step
    else:
        missed.append(step)
    c.cell(f"tbl-sitting {toss}: gambler", mine, money)
    c.cell(f"tbl-sitting {toss}: Kelly", kelly, theirs)
    c.cell(f"tbl-sitting {toss}: lead", kelly / mine, lead)
    c.holds(
        f"tbl-sitting {toss}: misses tosses 1, 2, 4, 8",
        (does == "sits out") == (int(toss) in (1, 2, 4, 8)),
    )
    c.holds(
        f"tbl-sitting {toss}: the lead is the product of the missed factors",
        abs(math.prod(missed) - kelly / mine) < 1e-12,
    )
c.prose(
    r"so after eight tosses the gap is $1.2 \times 0.8 \times 1.2 \times 1.2 = <>$",
    1.2 * 0.8 * 1.2 * 1.2,
)
c.holds(
    "the missed tosses were a head, a tail, a head and a head",
    missed == [1.2, 0.8, 1.2, 1.2],
)


c.prose("a number with <> digits", len(str(2**99)))
c.holds("the hundredth miss is toss 2^99", [2**e for e in range(100)][99] == 2**99)

# --- the shortfall -------------------------------------------------------------------------------
c.prose("so it multiplies the gap by $1.2/1.3 = <>$.", 1.2 / 1.3)
c.prose("so it multiplies the gap by $0.8/0.7 = <>$.", 0.8 / 0.7)
c.prose(
    r"A head adds $\log(1.2/1.3) = <>$ to the log of the gap, and a tail adds $\log(0.8/0.7) = <>$",
    math.log(1.2 / 1.3),
    math.log(0.8 / 0.7),
)
c.prose(r"0.6 \times (<>) + 0.4 \times <> = <> .", -0.0800, 0.1335, shortfall(0.3))
c.holds("the printed sum is right", abs(0.6 * -0.0800 + 0.4 * 0.1335 - 0.0054) < 5.1e-5)
c.prose(
    "Kelly's growth rate is <>, and at a stake of 30% yours is <>. The difference is <>. That is the 0.0054 again",
    BEST,
    growth(0.3),
    shortfall(0.3),
)
c.holds("the printed rates give the printed difference", 2014 - 1475 == 539)
for stake, distance, rate, cost in c.table("tbl-shortfall"):
    f = num(stake)
    c.cell(f"tbl-shortfall {stake}: distance", 100 * abs(f - 0.2), distance.split()[0])
    c.cell(f"tbl-shortfall {stake}: growth", growth(f), rate)
    c.cell(f"tbl-shortfall {stake}: shortfall", abs(shortfall(f)), cost)
c.holds(
    "half as far off costs about a quarter",
    abs(shortfall(0.15) / shortfall(0.10) - 0.25) < 0.01,
)
c.holds(
    "a tenth as far off costs about a hundredth",
    abs(shortfall(0.19) / shortfall(0.10) - 0.01) < 0.0005,
)
c.holds(
    "no stake beats Kelly's",
    all(shortfall(k / 1000) > 0 for k in range(-999, 1000) if k != 200),
)
eps = 1e-4
for p in (0.6, 0.7, 0.9):
    top = 2 * p - 1
    second = (growth(top + eps, p) - 2 * growth(top, p) + growth(top - eps, p)) / eps**2
    by_hand = -p / (1 + top) ** 2 - (1 - p) / (1 - top) ** 2
    c.holds(
        f"the second derivative at the top is -1/(4pq), p = {p}",
        abs(second + 1 / (4 * p * (1 - p))) < 1e-5
        and abs(by_hand + 1 / (4 * p * (1 - p))) < 1e-12,
    )
c.prose(r"$8pq = 8 \times 0.6 \times 0.4 = <>$", 8 * P * Q)
c.prose(
    "the rule gives $0.1^2/1.92 = <>$. The exact number is <>.",
    0.1**2 / 1.92,
    shortfall(0.1),
)

# --- adding up -----------------------------------------------------------------------------------
two_tosses = sum(
    (P if a else Q)
    * (P if b else Q)
    * (
        math.log(1.2 / 1.3 if a else 0.8 / 0.7)
        + math.log(1.2 / 1.1 if b else 0.8 / 0.9)
    )
    for a in (True, False)
    for b in (True, False)
)
c.holds(
    "the mean log of the gap after the two tosses is the sum of the shortfalls",
    abs(two_tosses - shortfall(0.3) - shortfall(0.1)) < 1e-12,
)
c.prose(
    "Turn the log back into a factor, and you get $e^{0.0054} = <>$.", math.exp(0.0054)
)
c.holds("about half a percent per toss", abs(math.exp(shortfall(0.3)) - 1.005) < 0.0005)
c.holds("the middle game has 600 heads", median(h, binom.pmf(h, 1000, P)) == 600)


# --- costs that shrink ---------------------------------------------------------------------------
def slow(k):
    return 0.2 + 0.4 / np.sqrt(k)


def fast(k):
    return 0.2 + 0.4 / k


c.prose(
    "That makes <> on toss 4, <> on toss 100, and <> on toss 10,000. - The *fast* gambler",
    slow(4),
    slow(100),
    slow(10_000),
)
c.prose(
    "That makes <> on toss 4, <> on toss 100, and <> on toss 10,000. Neither",
    fast(4),
    fast(100),
    fast(10_000),
)
k = np.arange(1, 10**6 + 1)
sums = {}
for name, stake in (("slow", slow), ("fast", fast)):
    f = stake(k)
    sums[name] = np.cumsum(BEST - P * np.log1p(f) - Q * np.log1p(-f))
marks = (1, 10, 100, 1000, 10_000, 100_000)
for name, row in zip(("slow", "fast"), c.table("tbl-sums")):
    c.holds(f"tbl-sums: the {name} row", name in row[0])
    for n, cell in zip(marks, row[1:]):
        c.cell(f"tbl-sums {name} {n}", sums[name][n - 1], cell)
c.holds(
    "the slow sum goes up by about 0.2 for every factor of ten",
    all(
        abs(sums["slow"][10 * n - 1] - sums["slow"][n - 1] - 0.2) < 0.026
        for n in (1, 10, 100, 1000, 10_000, 100_000)
    ),
)
c.holds(
    "the fast sum never gets to 0.162",
    sums["fast"][-1] + 0.09 / 10**6 < 0.162 and abs(sums["fast"][-1] - 0.161) < 5e-4,
)
c.prose(
    "The square of that is $0.16/k$, and divided by 1.92 it makes $<>/k$.", 0.16 / 1.92
)
c.prose(
    "The square of that is $0.16/k^2$, and divided by 1.92 it makes $<>/k^2$.",
    0.16 / 1.92,
)
c.holds(
    "both rules are right for large k",
    abs(shortfall(slow(10**5)) * 10**5 / (0.16 / 1.92) - 1) < 0.01
    and abs(shortfall(fast(1000)) * 10**6 / (0.16 / 1.92) - 1) < 0.01,
)
for (block, first, adds1, second, adds2), size in zip(
    c.table("tbl-blocks"), (1, 2, 4, 8, 16)
):
    ks = range(size, 2 * size)
    c.holds(f"tbl-blocks: {block}", int(block.split()[0]) == size == len(ks))
    c.cell(f"tbl-blocks {block}: 1/k", sum(1 / j for j in ks), adds1)
    c.cell(f"tbl-blocks {block}: 1/k^2", sum(1 / j**2 for j in ks), adds2)
    if size > 1:
        ends = [str(ks[0]), str(ks[-1])]
        c.holds(f"tbl-blocks {block}: its terms", all(e in first for e in ends))
        squares = [str(ks[0] ** 2), str(ks[-1] ** 2)]
        c.holds(
            f"tbl-blocks {block}: the squared terms", all(e in second for e in squares)
        )
for e in range(1, 18):
    ks = np.arange(2**e, 2 ** (e + 1), dtype=float)
    c.holds(
        f"block of {2**e}: more than 1/2",
        np.sum(1 / ks) > 0.5 and (1 / ks).min() > 0.5 ** (e + 1),
    )
    c.holds(
        f"block of {2**e}: at most {0.5**e:.3g} for the squares",
        np.sum(1 / ks**2) <= 0.5**e and (1 / ks**2).max() <= 0.25**e,
    )
c.prose("**The second sum stays below <>.**", 2)
c.prose("Every miss costs <>.", shortfall(0))
c.prose(r"and the gap stays at $1.2/2 = <>$ for ever", 1.2 / 2)
c.prose(
    r"this is $\mu(0.3; 0.6) = <>$. If they have chosen 10%, it is $\mu(0.1; 0.6) = <>$.",
    growth(0.3),
    growth(0.1),
)

# --- the splitter --------------------------------------------------------------------------------
heads_money = tails_money = 0.5
kelly = 1.0
for toss, side, first, second, both, theirs, lead in c.table("tbl-splitter"):
    if toss != "start":
        up, down, step = (1.2, 0.8, 1.2) if side == "head" else (0.8, 1.2, 0.8)
        heads_money, tails_money, kelly = (
            heads_money * up,
            tails_money * down,
            kelly * step,
        )
    you = heads_money + tails_money
    for what, value, cell in (
        ("heads gambler", heads_money, first),
        ("tails gambler", tails_money, second),
        ("together", you, both),
        ("Kelly", kelly, theirs),
        ("lead", kelly / you, lead),
    ):
        c.cell(f"tbl-splitter {toss}: {what}", value, cell)
    c.holds(
        f"tbl-splitter {toss}: the heads gambler has half of Kelly's money",
        abs(heads_money - kelly / 2) < 1e-12,
    )


def split_lead(ahead):
    """Kelly's lead over the splitter when heads are this far ahead of tails."""
    return 2 / (1 + (2 / 3) ** ahead)


def split_stake(ahead):
    x = (2 / 3) ** ahead
    return 0.2 * (1 - x) / (1 + x)


c.prose("On our coin that is $1.2/0.8 = <>$.", 1.2 / 0.8)
c.prose("the heads gambler has $1.5^{10} = <>$ times as much", 1.5**10, about=True)
c.prose(r"so your stake is $\frac{57}{59} \times 20\% = <>$", split_stake(10))
c.holds("the printed fraction gives the same", abs(57 / 59 * 0.2 - 0.193) < 5e-4)
c.prose("they are typically twenty ahead, and then your stake is <>.", split_stake(20))
for n, ahead in ((50, 10), (100, 20)):
    k = np.arange(n + 1)
    c.holds(
        f"heads are typically {ahead} ahead after {n} tosses",
        median(2 * k - n, binom.pmf(k, n, P)) == ahead,
    )
c.holds("the table's last lead", abs(split_lead(4) - kelly / you) < 1e-12)
c.holds("the lead is always below 2", all(split_lead(d) < 2 for d in range(-60, 60)))
c.prose(
    r"The heads gambler holds <> and puts 20% of it on heads. That is <>.",
    heads_money,
    0.2 * heads_money,
)
c.prose(
    r"The tails gambler holds <> and puts 20% of it on tails. That is <>.",
    tails_money,
    0.2 * tails_money,
)
net = 0.2 * (heads_money - tails_money)
c.prose(r"a bet of <> on heads, and that is <> of your <>.", net, net / you, you)
c.holds("the printed inputs give 13.4%", abs(0.153 / 1.144 - 0.134) < 5e-4)


def fund(chances, true, h, t):
    """Kelly's lead on the true coin over an even split between these candidates."""
    each = [(2 * p) ** h * (2 * (1 - p)) ** t for p in chances]
    return (2 * true) ** h * (2 * (1 - true)) ** t / (sum(each) / len(each))


ten = [0.05 + 0.1 * i for i in range(10)]
c.holds(
    "ten candidates: never more than ten times as rich",
    all(
        fund(ten, p, h, n - h) <= 10
        for p in ten
        for n in range(1, 80)
        for h in range(n + 1)
    ),
)

# --- the learner ---------------------------------------------------------------------------------
c.prose(
    "after one head $2/3$, and after 60 heads in 100 tosses $61/102 = <>$", 61 / 102
)
c.prose(
    r"After 60 heads in 100 tosses it is $2 \times 0.598 - 1 = <>$.", 2 * 61 / 102 - 1
)


def learner(n):
    """The exact law of the learner after n tosses: the chance, stake and log lead for each count."""
    h = np.arange(n + 1)
    pmf = binom.pmf(h, n, P)
    return pmf, 2 * (h + 1) / (n + 2) - 1, np.log(n + 1) + binom.logpmf(h, n, P)


past, mine, kelly, spent, printed_sum = "", 1.0, 1.0, 0.0, 0.0
for (toss, guess_, bet, side, cost_, money_, theirs, lead), played in zip(
    c.table("tbl-learner-game"), c.table("tbl-splitter")[1:]
):
    c.holds(
        f"tbl-learner-game {toss}: the same toss",
        (toss, side) == (played[0], played[1]),
    )
    c.holds(
        f"tbl-learner-game {toss}: the guess is {guess_}",
        guess_ == f"{past.count('H') + 1}/{len(past) + 2}",
    )
    f = 2 * (past.count("H") + 1) / (len(past) + 2) - 1
    what = (
        "nothing"
        if abs(f) < 1e-12
        else f"{abs(f):.0%} on {'heads' if f > 0 else 'tails'}"
    )
    c.holds(f"tbl-learner-game {toss}: stakes {what}", bet == what)
    up = side == "head"
    mine *= (1 + f) if up else (1 - f)
    kelly *= 1.2 if up else 0.8
    spent += abs(shortfall(f))
    printed_sum += num(cost_)
    c.cell(f"tbl-learner-game {toss}: shortfall", abs(shortfall(f)), cost_)
    c.cell(f"tbl-learner-game {toss}: money", mine, money_)
    c.cell(f"tbl-learner-game {toss}: Kelly", kelly, theirs)
    c.cell(f"tbl-learner-game {toss}: lead", kelly / mine, lead)
    past += "H" if up else "T"
tails_bet = P * math.log(2 / 3) + Q * math.log(4 / 3)
c.prose(
    r"So the growth rate is $0.6 \log \frac23 + 0.4 \log \frac43 = <>$, and the shortfall is $<> + 0.128 = <>$.",
    tails_bet,
    BEST,
    BEST - tails_bet,
)
c.holds("a bet of a third on tails", abs(growth(-1 / 3) - tails_bet) < 1e-12)
c.holds("before toss 4: two heads in three tosses, guess 3/5", past[:3].count("H") == 2)
c.prose("After eight tosses Kelly is <> times as rich as you.", kelly / mine)

typical, total = {}, {}
for tosses, gap_, behind_ in c.table("tbl-learner"):
    n = int(num(tosses))
    pmf, _, log_l = learner(n)
    typical[n], total[n] = (
        math.exp(median(log_l, pmf)),
        float(np.sum(pmf * log_l)),
    )
    c.cell(f"tbl-learner {n}: typical gap", typical[n], gap_)
    c.cell(
        f"tbl-learner {n}: tosses behind",
        math.log(typical[n]) / BEST,
        behind_,
        about=True,
    )
rows = [10, 100, 1000, 10_000, 100_000]
c.holds(
    "from row to row the sum goes up by a little more than 1",
    all(1 < total[b] - total[a] < 1.2 for a, b in zip(rows, rows[1:])),
)
c.holds(
    "from row to row the typical lead gets about three times as large",
    all(2.9 < typical[b] / typical[a] < 3.3 for a, b in zip(rows, rows[1:])),
)


def cost(n):
    """What the toss after n others costs the learner, on average."""
    pmf, stake, _ = learner(n)
    return float(np.sum(pmf * (BEST - P * np.log1p(stake) - Q * np.log1p(-stake))))


c.holds(
    "the mean shortfalls of 200 tosses add up to the mean of the log of the lead",
    abs(sum(cost(n) for n in range(200)) - np.sum(learner(200)[0] * learner(200)[2]))
    < 1e-10,
)
c.prose("On the 60% coin that is $<>/\\sqrt{n}$: 4.9 points", math.sqrt(0.24))
c.prose(
    "$0.49/\\sqrt{n}$: <> points after 100 tosses, and half a point after 10,000.",
    100 * 0.49 / 10,
)
c.prose("On the 60% coin that is $<>/\\sqrt{n}$.", 2 * math.sqrt(0.24))
c.prose("On the 60% coin the same division reads $(<>/n)/1.92$", 0.98**2)
c.holds(
    "the general rule gives the same numbers: 2 sqrt(pq) and 8pq",
    abs(2 * math.sqrt(0.24) - 0.98) < 5e-3 and abs(8 * 0.24 - 1.92) < 1e-12,
)
c.prose(
    r"On the 60% coin the typical gap is about $<>\sqrt{n}$.",
    typical[100_000] / math.sqrt(100_000),
)
c.prose(
    r"2. On every coin the typical gap to the learner is about $<>\sqrt{n/(pq)}$.",
    norm.pdf(norm.ppf(0.75)),
)
c.holds("0.96/1.92 is one half", abs(0.96 / 1.92 - 0.5) < 1e-12)
c.prose(
    r"toss 100 costs you about $\frac1{200}$, and toss 1,000 about $\frac1{2{,}000}$"
)
c.holds(
    "toss 100 and toss 1,000",
    abs(cost(99) * 200 - 1) < 0.02 and abs(cost(999) * 2000 - 1) < 0.01,
)
c.prose(
    "The first few tosses cost less than this rule says: <>, <>, <> and <> on average.",
    cost(0),
    cost(1),
    cost(2),
    cost(3),
)
c.holds(
    "they cost less than 1/(2k)", all(cost(j - 1) < 1 / (2 * j) for j in range(1, 5))
)
c.holds(
    "from about toss 50 on the rule is good",
    all(abs(cost(j - 1) * 2 * j - 1) < 0.04 for j in range(50, 400, 10)),
)
c.holds(
    "the shortfalls add up to half of log n and a fixed number, about -0.7",
    all(abs(total[n] - 0.5 * math.log(n) + 0.7) < 0.1 for n in rows),
)
c.prose(
    "The game with the middle number of heads has the *largest* gap, <> after 1,000 tosses. The typical gap is <>, and the shortfalls add up to <> on average, which would make a gap of only $e^{2.75} = <>$.",
    1001 * binom.pmf(600, 1000, P),
    typical[1000],
    total[1000],
    math.exp(2.75),
)
c.prose("because the highest point is only $1/0.8 = <>$ times the typical gap", 1 / 0.8)
c.holds(
    "no game has a gap far above the typical one",
    all(
        math.exp(np.max(learner(n)[2])) / typical[n] < 1.28
        for n in (1000, 10_000, 100_000)
    ),
)


def chance_below(limit, n):
    pmf, _, log_l = learner(n)
    return float(np.sum(pmf[log_l < math.log(limit)]))


below = [chance_below(10, 10**e) for e in (3, 4, 5, 6)]
c.prose(
    "the chance that the gap is below 10. It is <> after 1,000 tosses, <> after 10,000, <> after 100,000 and <> after a million",
    *below,
)
c.holds("it shrinks", all(a > 3 * b for a, b in zip(below, below[1:])))
c.holds("it shrinks below one game out of fifty", below[2] < 1 / 50)
later = [chance_below(100, 10**e) for e in (5, 6, 7)]
c.holds(
    "with 100 in the place of 10 it shrinks too, only later",
    later[0] > 3 * later[1] > 9 * later[2],
)
c.holds(
    "the chances cancel",
    abs(4 * P * Q - 0.96) < 1e-12 and abs(8 * P * Q - 1.92) < 1e-12,
)


def ways(n):
    for w in product("HT", repeat=n):
        yield "".join(w), P ** w.count("H") * Q ** w.count("T")


def laplace(past):
    return 2 * (past.count("H") + 1) / (len(past) + 2) - 1


def money(strategy, past):
    total = 1.0
    for j, toss in enumerate(past):
        f = strategy(past[:j])
        total *= 1 + f if toss == "H" else 1 - f
    return total


c.holds(
    "the exact formula, against betting toss by toss",
    all(
        abs(
            1.2 ** w.count("H") * 0.8 ** w.count("T") / money(laplace, w)
            - (len(w) + 1) * binom.pmf(w.count("H"), len(w), P)
        )
        < 1e-9
        for n in range(1, 9)
        for w, _ in ways(n)
    ),
)
c.holds("head, head, tail: $2/3", abs(money(laplace, "HHT") - 2 / 3) < 1e-12)
c.holds("head, tail, head: the same", abs(money(laplace, "HTH") - 2 / 3) < 1e-12)
c.prose("with a chance of <>. So after six heads", binom.pmf(6, 10, P))
c.prose(r"the gap is $11 \times 0.2508 = <>$", 11 * binom.pmf(6, 10, P))
c.holds(
    "six heads are the likeliest", int(np.argmax(binom.pmf(np.arange(11), 10, P))) == 6
)
c.prose("Its highest point is <> divided by the standard deviation.", norm.pdf(0))
c.prose(
    r"a chance of about $0.399/(0.49\sqrt{n}) = <>/\sqrt{n}$, the gap is never more than about $<>\sqrt{n}$,",
    norm.pdf(0) / math.sqrt(0.24),
    norm.pdf(0) / math.sqrt(0.24),
)
c.prose("the number of heads is less than <> standard deviations away", norm.ppf(0.75))
c.prose(
    "the curve has come down to <> of its highest point",
    norm.pdf(norm.ppf(0.75)) / norm.pdf(0),
    about=True,
)
c.prose(
    r"about $0.8 \times 0.81\sqrt{n} = <>\sqrt{n}$",
    typical[100_000] / math.sqrt(100_000),
)
c.holds(
    "the typical lead is not e to the power of the sum",
    all(math.exp(total[n]) < 0.85 * typical[n] for n in rows),
)
pmf, _, log_l = learner(1000)
c.holds(
    "the lead is never much above the typical one",
    math.exp(float(log_l.max())) < 1.3 * typical[1000],
)
c.holds(
    "for an unusual number of heads the lead is very small",
    math.exp(float(log_l[500])) < 1e-3,
)

# --- the lab's text ------------------------------------------------------------------------------


def sum_on(p, n):
    h = np.arange(n + 1)
    pmf = binom.pmf(h, n, p)
    return float(np.sum(pmf * (np.log(n + 1) + binom.logpmf(h, n, p))))


c.holds(
    "on every coin of the lab a factor of ten adds about 1.15 to the learner's sum",
    all(
        abs(sum_on(p, 100_000) - sum_on(p, 10_000) - 1.1513) < 0.01
        for p in (0.52, 0.55, 0.6, 0.7, 0.8, 0.9)
    ),
)


# --- the program ---------------------------------------------------------------------------------
def kelly_for(chance):
    return lambda past: 2 * chance - 1


def split(strategies):
    def together(past):
        shares = [money(s, past) for s in strategies]
        return sum(x * s(past) for x, s in zip(shares, strategies)) / sum(shares)

    return together


tossed = "HHTHHHTHTH"
many = split([kelly_for(i / 100) for i in range(101)])
pair = split([kelly_for(0.6), kelly_for(0.4)])
c.holds(
    "5.4: the splitter that we know stakes after the ten tosses what the printed inputs of 5.2 give, 13.4%",
    abs(pair(tossed) - 0.153 / 1.144) < 5e-4
    and "The first line is the splitter that we know, with its two candidates."
    in c.text,
)
c.prose("this splitter stakes <>, and so does the learner", many(tossed))
c.holds(
    "Laplace's rule stakes the same", f"{many(tossed):.3f}" == f"{laplace(tossed):.3f}"
)
c.holds(
    "with a longer list they come closer still",
    all(
        abs(split([kelly_for(i / 1000) for i in range(1001)])(w) - laplace(w))
        < abs(split([kelly_for(i / 10) for i in range(11)])(w) - laplace(w))
        for w in (tossed, "HT", "HHHHH", "THTTH")
    ),
)
c.holds(
    "the even split over all chances makes what the learner makes",
    all(
        abs(
            quad(lambda x: (2 * x) ** a * (2 * (1 - x)) ** b, 0, 1)[0]
            - money(laplace, "H" * a + "T" * b)
        )
        < 1e-9
        for a, b in ((7, 3), (2, 1), (0, 4), (5, 5))
    ),
)
c.holds(
    "after n tosses the splitter's money is the mean of the two gamblers' money",
    all(
        abs(money(pair, w) - (money(kelly_for(0.6), w) + money(kelly_for(0.4), w)) / 2)
        < 1e-12
        for w, _ in ways(7)
    ),
)

# --- the helper and the interest ------------------------------------------------------------------
c.prose(
    r"$$ 1.25 \times 1.25 \;=\; 1.30 \times 1.20 \times <> , $$",
    1.25 * 1.25 / (1.30 * 1.20),
)
c.prose(
    r"after a tail $0.75 \times 0.75 = 0.70 \times 0.80 \times <>$.",
    0.75 * 0.75 / (0.70 * 0.80),
)


def halfway(f):
    """The stake halfway between this one and Kelly's."""
    return (f + 0.2) / 2


def interest(f, head):
    """By how much the helper's square is larger than your number times Kelly's, as a factor."""
    side = 1 if head else -1
    return (1 + side * halfway(f)) ** 2 / ((1 + side * f) * (1 + side * 0.2))


for (what, you_, kelly_, helper_, both, squared), side in zip(
    c.table("tbl-interest"), (1, -1)
):
    c.cell(f"tbl-interest {what}: you", 1 + side * 0.3, you_)
    c.cell(f"tbl-interest {what}: Kelly", 1 + side * 0.2, kelly_)
    c.cell(f"tbl-interest {what}: the helper", 1 + side * 0.25, helper_)
    c.cell(
        f"tbl-interest {what}: you times Kelly",
        (1 + side * 0.3) * (1 + side * 0.2),
        both,
    )
    c.cell(f"tbl-interest {what}: the square", (1 + side * 0.25) ** 2, squared)
    c.holds(
        f"tbl-interest {what}: the printed numbers work out",
        abs(num(you_) * num(kelly_) - num(both)) < 1e-9
        and abs(num(helper_) ** 2 - num(squared)) < 1e-9
        and abs((num(you_) + num(kelly_)) / 2 - num(helper_)) < 1e-9,
    )
c.prose(
    "After a head it is larger by <>, and after a tail by <>.",
    interest(0.3, True) - 1,
    interest(0.3, False) - 1,
)
c.prose(
    r"The helper has $1.25 \times 0.75 = <>$ dollars, and the square of that is <>.",
    1.25 * 0.75,
    (1.25 * 0.75) ** 2,
)
c.prose(
    r"You have $1.3 \times 0.7 = <>$ dollars and Kelly has $1.2 \times 0.8 = <>$, and that makes $0.91 \times 0.96 = <>$.",
    1.3 * 0.7,
    1.2 * 0.8,
    0.91 * 0.96,
)
c.prose(
    r"The interest is $<> \times <> = <>$. And $0.8736 \times 1.0061$ is <>.",
    interest(0.3, True),
    interest(0.3, False),
    interest(0.3, True) * interest(0.3, False),
    0.8736 * 1.0061,
)
c.prose(
    "Each toss multiplies it by at least <>.",
    min(interest(0.3, True), interest(0.3, False)),
)
c.prose(
    "Then the interest is <> after a head and <> after a tail.",
    interest(0.22, True),
    interest(0.22, False),
)
c.holds(
    "about 25 times smaller",
    all(
        22 < (interest(0.3, s) - 1) / (interest(0.22, s) - 1) < 29
        for s in (True, False)
    ),
)


def sure(f):
    """The log of the interest, on the side of the coin that brings less of it."""
    return min(
        math.log(interest(f, s)) for s in (True, False) if abs(f) < 1 or (f > 0) == s
    )


cost_row, sure_row = c.table("tbl-leak")
for stake, printed, out in zip(
    (0, 0.1, 0.3, 0.5, 0.9, 0.97, 1.0), cost_row[1:], sure_row[1:]
):
    if printed == "infinite":
        c.holds("only the bet of everything has an infinite shortfall", stake == 1.0)
    else:
        c.cell(f"tbl-leak {stake}: shortfall", shortfall(stake), printed)
    c.cell(f"tbl-leak {stake}: sure interest", sure(stake), out)
c.prose(
    "But if a head comes up, the interest is only <>.", math.log(interest(1.0, True))
)
grid = [f for f in np.linspace(-0.999999, 0.999999, 200_001) if abs(f - 0.2) > 1e-4]
c.holds(
    "the sure interest is at least 0.06 times the shortfall, or 0.06 when the shortfall is above 1",
    all(sure(f) >= 0.06 * min(shortfall(f), 1) for f in grid),
)
c.holds(
    "close to 20% the sure interest is about a third of the shortfall",
    all(
        0.28 < sure(f) / shortfall(f) < 0.38 for f in (0.1, 0.15, 0.19, 0.21, 0.25, 0.3)
    ),
)
c.holds(
    "far from 20% it is a smaller part",
    sure(0.9) / shortfall(0.9) < sure(0.5) / shortfall(0.5) < 0.25,
)
c.holds(
    "every stake but Kelly's brings interest on both sides",
    all(sure(f) > 0 for f in grid),
)


def helper_of(strategy):
    """The gambler who always stakes halfway between this one and Kelly."""
    return lambda past: halfway(strategy(past))


draw = random.Random(5)
made_up = []
for _ in range(25):
    table = {}

    def made(past, table=table):
        return table.setdefault(past, draw.uniform(-0.95, 0.95))

    made_up.append(made)


def ratio(strategy, past):
    return money(strategy, past) / money(kelly_for(0.6), past)


def all_interest(strategy, past):
    return math.prod(
        interest(strategy(past[:j]), past[j] == "H") for j in range(len(past))
    )


c.holds(
    "the helper's money squared is your money times Kelly's times all the interest, "
    "in every game, also for strategies that look back",
    all(
        abs(
            money(helper_of(s), w) ** 2
            / (money(s, w) * money(kelly_for(0.6), w) * all_interest(s, w))
            - 1
        )
        < 1e-9
        for s in [*made_up, lambda past: 0.3]
        for w, _ in ways(6)
    ),
)
c.holds(
    "the same line with ratios to Kelly",
    all(
        abs(ratio(helper_of(s), w) ** 2 / (ratio(s, w) * all_interest(s, w)) - 1) < 1e-9
        for s in made_up
        for w, _ in ways(6)
    ),
)

# --- a finite sum --------------------------------------------------------------------------------
c.holds("one game in ten with a log of 100 lifts the mean by 10", 0.1 * 100 == 10)
c.prose(
    r"Then the log of the gap is $\log \frac13 = <>$, so this game pulls with a strength of <>.",
    math.log(1 / 3),
    math.log(3),
)
c.prose(
    r"Then wait until the log is above 1,000, and $0.01 \times 1{,}000$ is <> again.",
    0.01 * 1000,
)
pulls, sums_ok = [], True
for s in [*made_up, kelly_for(1.0 - 1e-9), kelly_for(0.5), laplace]:
    logs = [(p, -math.log(ratio(s, w)), w) for w, p in ways(8)]
    pulls.append(-sum(p * min(x, 0.0) for p, x, _ in logs))
    added = sum(p * sum(shortfall(s(w[:j])) for j in range(8)) for p, _, w in logs)
    sums_ok &= abs(added - sum(p * x for p, x, _ in logs)) < 1e-6
c.holds(
    "games in which the gambler is ahead pull the mean down by less than 1",
    max(pulls) < 1,
)
c.holds(
    "the mean of the log of the lead is the mean of the sum of the shortfalls", sums_ok
)


def cautious(strategy, cap):
    def new(past):
        spent = 0.0
        for j in range(len(past) + 1):
            spent += shortfall(strategy(past[:j]))
            if spent > cap:
                return 0.2
        return strategy(past)

    return new


ok_cap = ok_same = True
for s in made_up:
    for cap in (0.5, 1.5):
        careful = cautious(s, cap)
        for w, _ in ways(7):
            own = [shortfall(s(w[:j])) for j in range(7)]
            kept = [shortfall(careful(w[:j])) for j in range(7)]
            ok_cap &= sum(kept) <= cap + 1e-12
            if sum(own) <= cap:
                ok_same &= own == kept
c.holds("the cautious version's shortfalls never add up to more than the cap", ok_cap)
c.holds(
    "it does the same as the gambler wherever the gambler stays below the cap", ok_same
)

# --- try it yourself -----------------------------------------------------------------------------
best70 = growth(0.4, 0.7)
c.prose(r"the best growth rate is $\mu^* = <>$", best70)
c.prose(r"$0.7 \log 1.2 + 0.3 \log 0.8 = <>$", growth(0.2, 0.7))
c.prose("So the shortfall is $0.0823 - 0.0607 = <>$.", best70 - growth(0.2, 0.7))
c.prose(
    "So after 100 tosses the gap is about $e^{100 \\times 0.0216} = e^{2.16} = <>$.",
    math.exp(100 * (best70 - growth(0.2, 0.7))),
)
c.holds(
    "... which is the game with 70 heads",
    abs(
        70 * math.log(1.4 / 1.2)
        + 30 * math.log(0.6 / 0.8)
        - 100 * (best70 - growth(0.2, 0.7))
    )
    < 1e-12,
)
h = np.arange(101)
c.holds(
    "the typical lead after 100 tosses",
    abs(
        median(
            h * math.log(1.4 / 1.2) + (100 - h) * math.log(0.6 / 0.8),
            binom.pmf(h, 100, 0.7),
        )
        - 100 * (best70 - growth(0.2, 0.7))
    )
    < 0.01,
)
c.prose(
    "There are <> square numbers up to 10,000",
    sum(1 for i in range(1, 200) if i * i <= 10_000),
)
c.holds(
    "the guess after two heads in three tosses is 3/5, a stake of 20%",
    abs(laplace("HHT") - 0.2) < 1e-12,
)
c.holds(
    "from toss 1,000,000 to 2,000,000 the costs add up to half of log 2",
    abs(sum(1 / (2 * j) for j in range(10**6, 2 * 10**6)) - 0.5 * math.log(2)) < 1e-6,
)
c.prose(
    "So from toss 1,000,000 to toss 2,000,000 they lose about <> in the log. That multiplies the gap by about $e^{0.35} = <>$.",
    0.5 * math.log(2),
    math.sqrt(2),
)

# --- the last table, and the closer --------------------------------------------------------------


closer = next(line for line in c.raw.splitlines() if line.startswith("Guess. Better."))
c.holds("the closer has 8 to 12 words", 8 <= len(closer.split()) <= 12)
c.holds("nothing happens 'in the mean'", "in the mean" not in c.text)


# --- tbl-rv: the random variables and their distributions (2026-12-19) ---------------------------
def two_values(first, second):
    """Mean and standard deviation of a variable that is `first` after a head and `second` after a tail."""
    mean = 0.6 * first + 0.4 * second
    return mean, math.sqrt(0.6 * first**2 + 0.4 * second**2 - mean**2)


gap_factor = two_values(1.2 / 1.3, 0.8 / 0.7)
c.cell("tbl-rv: mean of the gap's factor", gap_factor[0], "1.011")
c.cell("tbl-rv: sd of the gap's factor", gap_factor[1], "0.108")
gap_step = two_values(math.log(1.2 / 1.3), math.log(0.8 / 0.7))
c.cell("tbl-rv: mean step of the log gap", gap_step[0], "0.0054")
c.holds("... and it is the shortfall", abs(gap_step[0] - shortfall(0.3)) < 1e-12)
c.cell("tbl-rv: sd of the step", gap_step[1], "0.105")
c.cell("tbl-rv: log gap after 100 tosses, mean", 100 * gap_step[0], "0.54")
c.cell("tbl-rv: log gap after 100 tosses, sd", 10 * gap_step[1], "1.05")
c.cell("log gap after 10,000 tosses, mean", 10_000 * gap_step[0], "54", about=True)
c.cell("log gap after 10,000 tosses, sd", 100 * gap_step[1], "10", about=True)
c.holds(
    "growth and luck are level after about 380 tosses",
    370 < (gap_step[1] / gap_step[0]) ** 2 < 390,
)
c.holds(
    "many 30% gamblers are ahead of Kelly after 100 tosses, and nobody after 10,000",
    norm.cdf(-100 * gap_step[0] / (10 * gap_step[1])) > 0.25
    and norm.cdf(-10_000 * gap_step[0] / (100 * gap_step[1])) < 1e-6,
)
for h, t in ((6, 2), (60, 40), (0, 8), (5, 5)):
    together = 0.5 * 1.2**h * 0.8**t + 0.5 * 0.8**h * 1.2**t
    c.holds(
        f"the splitter's gap after {h} heads and {t} tails is 2/(1 + (2/3)^(h-t)), below 2",
        abs(1.2**h * 0.8**t / together - 2 / (1 + (2 / 3) ** (h - t))) < 1e-9
        and 1.2**h * 0.8**t / together < 2,
    )
c.cell("the splitter's gap after 6 heads and 2 tails", 2 / (1 + (2 / 3) ** 4), "1.670")
for n, guess, guess_sd, stake, stake_sd in (
    (100, "0.598", "0.048", "19.6%", "9.6%"),
    (10_000, None, None, "20.0%", "1.0%"),
):
    guesses = [(h + 1) / (n + 2) for h in range(n + 1)]
    chances = binom(n, 0.6).pmf(range(n + 1))
    mean = float(sum(g * w for g, w in zip(guesses, chances)))
    sd = math.sqrt(float(sum(g * g * w for g, w in zip(guesses, chances))) - mean**2)
    c.holds(
        f"guess after {n} tosses: the formulas for mean and sd",
        abs(mean - (0.6 * n + 1) / (n + 2)) < 1e-9
        and abs(sd - math.sqrt(0.24 * n) / (n + 2)) < 1e-9,
    )
    if guess:
        c.cell(f"tbl-rv: mean guess after {n} tosses", mean, guess)
        c.cell(f"tbl-rv: sd of the guess after {n} tosses", sd, guess_sd)
    c.cell(f"mean stake after {n} tosses", 2 * mean - 1, stake)
    c.cell(f"sd of the stake after {n} tosses", 2 * sd, stake_sd)

# --- capital mu: the learner's random growth rate (2026-12-19) -----------------------------------
c.prose(r"took the value $\mu(-1/3; 0.6) = <>$", growth(-1 / 3))
for n, mean_, sd_, short_ in (
    (100, "0.0153", "0.0070", "0.0049"),
    (1000, "0.0196", "0.0007", "0.0005"),
):
    pmf, stake, _ = learner(n)
    rates = np.array([growth(f) for f in stake])
    mean = float(np.sum(pmf * rates))
    sd = math.sqrt(float(np.sum(pmf * rates**2)) - mean**2)
    c.cell(f"capital mu after {n} tosses: mean", mean, mean_)
    c.cell(f"capital mu after {n} tosses: sd", sd, sd_)
    c.cell(f"capital mu after {n} tosses: mean shortfall", growth(0.2) - mean, short_)
    c.holds(
        f"capital mu after {n} tosses is never above the best growth rate",
        rates.max() <= growth(0.2) + 1e-12,
    )
    c.holds(
        f"... and its mean shortfall is the cost of toss {n}",
        abs(growth(0.2) - mean - cost(n)) < 1e-12,
    )

# --- the seven pages (2026-12-20): what the cut added ---------------------------------------------
short70 = best70 - growth(0.2, 0.7)
# Part 5.1, the exercise
c.prose("On this coin $8pq = 8 \\times 0.7 \\times 0.3 = <>$.", 8 * 0.7 * 0.3)
c.prose("so the rule gives $0.1^2/1.68 = <>$", 0.1**2 / 1.68)
c.prose("and the rule gives $0.05^2/1.68 = <>$", 0.05**2 / 1.68)
c.prose(
    "(The exact shortfalls are <> and <>.)",
    best70 - growth(0.3, 0.7),
    best70 - growth(0.35, 0.7),
)
c.prose("one toss costs only <>", best70 - growth(0.35, 0.7))
c.prose(
    "After 1,000 tosses that makes $e^{1.44} = <>$",
    math.exp(1000 * (best70 - growth(0.35, 0.7))),
)
c.holds(
    "after 10,000 tosses it is more than a million",
    math.exp(10_000 * (best70 - growth(0.35, 0.7))) > 1e6,
)
c.holds(
    "half the distance, a quarter of the cost",
    abs((0.1**2 / 1.68) / (0.05**2 / 1.68) - 4) < 1e-9,
)

# Part 5.5, the figure and the exercise
c.prose("A stake of 20% has a shortfall of <>.", short70)
c.prose("The shortfalls add up to $10 \\times 0.0216 = <>$", 10 * short70)
c.prose(
    "A head multiplies the gap by $1.4/1.2 = 7/6 = <>$, and a tail by $0.6/0.8 = <>$.",
    1.4 / 1.2,
    0.6 / 0.8,
)
c.holds(
    "the gap of seven heads and three tails is e^0.216", "which is $e^{0.216}$" in c.raw
)
c.holds(
    "... and that is e to the sum",
    abs((1.4 / 1.2) ** 7 * 0.75**3 - math.exp(10 * short70)) < 1e-9,
)
c.prose(
    "The fast gambler's sum stops at <>.",
    sum(shortfall(fast(k)) for k in range(1, 100_001)),
)
c.holds(
    "the slow gambler's sum goes up by about 0.2 for every factor of ten",
    all(
        0.17 < sum(shortfall(slow(k)) for k in range(a + 1, 10 * a + 1)) < 0.21
        for a in (1, 10, 100, 1000, 10_000)
    ),
)

# Part 5.6, the figure and the exercise
c.holds(
    "the helper's squared ratio sinks about half as fast as your ratio",
    0.45 < 2 * shortfall(0.25) / shortfall(0.3) < 0.55,
)
c.prose(
    "Then $1.1 \\times 1.2 = <>$ and $1.15^2 = <>$, so the interest is $1.3225/1.32 = <>$.",
    1.1 * 1.2,
    1.15**2,
    1.15**2 / 1.32,
)
c.prose(
    "Then $0.9 \\times 0.8 = <>$ and $0.85^2 = <>$, so the interest is $0.7225/0.72 = <>$.",
    0.9 * 0.8,
    0.85**2,
    0.85**2 / 0.72,
)
c.prose(
    "Its log is <>, so 1,000 tosses bring at least <> in logs",
    math.log(1.15**2 / 1.32),
    1000 * math.log(1.15**2 / 1.32),
)
c.prose(
    "all the interest is at least $e^{1.89} = <>$",
    math.exp(1000 * math.log(1.15**2 / 1.32)),
)
c.prose(
    "one toss adds $0.65 \\times (-0.0800) + 0.35 \\times 0.1335 = <>$ to the log of the gap",
    0.65 * math.log(1.2 / 1.3) + 0.35 * math.log(0.8 / 0.7),
)
c.prose(
    "and every toss brings interest of at least <>, lucky or not.",
    1.25**2 / (1.3 * 1.2),
)
c.holds("... and a tail brings more", 0.75**2 / (0.7 * 0.8) > 1.25**2 / (1.3 * 1.2))

# Part 5.2, the formulas, the figure and the exercise
c.prose(
    "With $h - t = 4$ on our coin, $(p/q)^4 = 1.5^4 = <>$, and the stake is $20\\% \\times 4.06/6.06 = <>\\%$",
    1.5**4,
    100 * 0.2 * (1.5**4 - 1) / (1.5**4 + 1),
)
c.prose(
    "With $h - t = 4$ on our coin that is $2/(1 + (2/3)^4) = <>$, the last number of @tbl-splitter.",
    2 / (1 + (2 / 3) ** 4),
)
c.holds(
    "the two formulas are the stake and the gap of the splitter",
    abs(split_stake(4) - 0.2 * (1.5**4 - 1) / (1.5**4 + 1)) < 1e-12
    and abs(split_lead(4) - 2 / (1 + (2 / 3) ** 4)) < 1e-12,
)
c.prose(
    "With heads twenty ahead it stakes <>%.", 100 * 0.2 * (1.5**20 - 1) / (1.5**20 + 1)
)
hg, tg = 0.5 * 1.4**3 * 0.6, 0.5 * 0.6**3 * 1.4
kelly70 = 1.4**3 * 0.6
c.prose("the heads gambler holds $0.5 \\times 1.4^3 \\times 0.6 = <>$ dollars", hg)
c.prose("and the tails gambler $0.5 \\times 0.6^3 \\times 1.4 = <>$ dollars", tg)
c.prose("Together that is \\$<>.", hg + tg)
c.prose(
    "Kelly holds $1.4^3 \\times 0.6 = <>$ dollars, so the gap is $1.646/0.974 = <>$.",
    kelly70,
    kelly70 / (hg + tg),
)
c.prose(
    "which is \\$<> on heads when the two are put together. That is <>% of your money.",
    0.4 * (hg - tg),
    100 * 0.4 * (hg - tg) / (hg + tg),
)
c.prose(
    "Heads are 2 ahead, and $(p/q)^2 = (7/3)^2 = <>$. So the stake is $40\\% \\times 4.44/6.44 = <>\\%$.",
    (7 / 3) ** 2,
    100 * 0.4 * ((7 / 3) ** 2 - 1) / ((7 / 3) ** 2 + 1),
)
c.prose(
    "tails are ahead after ten tosses with a chance of <>%",
    100 * float(binom.cdf(4, 10, 0.6)),
)
c.prose(
    "$0.6 \\log 0.8 + 0.4 \\log 1.2 = <>$, so its shortfall is $0.0201 + 0.0610 = <>$",
    growth(-0.2),
    shortfall(-0.2),
)
c.holds(
    "e to the 8.11 is more than 3,000", 3000 < math.exp(100 * shortfall(-0.2)) < 3500
)

# Part 5.3, the exercise
h70 = np.arange(10_001)
gap70 = (10_001) * binom.pmf(h70, 10_000, 0.7)
c.prose(
    "$\\sqrt{n/(pq)} = \\sqrt{10{,}000/0.21} = <>$, and the typical gap is about $0.32 \\times 218 = <>$",
    math.sqrt(10_000 / 0.21),
    0.32 * math.sqrt(10_000 / 0.21),
    about=True,
)
c.prose("(The exact number is <>.)", median(gap70, binom.pmf(h70, 10_000, 0.7)))

# Part 5.4, the exercise
i = np.arange(101) / 100
c.prose(
    "With the 101 candidates of this page the same sum gives <>%.",
    100 * float((i * (2 * i - 1)).sum() / i.sum()),
)
c.prose(
    "so after about $1{,}540^2$ tosses, which is about <> million",
    (1001 / 0.65) ** 2 / 1e6,
)
c.prose("when $\\sqrt{n} = 1{,}001/0.65 = <>$", 1001 / 0.65, about=True)

# --- the reader review (2026-12-20): numbers that the fixes added ---------------------------------
c.prose(
    r"With seven heads and three tails the gap stops at $(7/6)^7 \times 0.75^3 = <>$",
    (7 / 6) ** 7 * 0.75**3,
)
c.prose(r"After ten heads it stops at $(7/6)^{10} = <>$.", (7 / 6) ** 10)

# 5.6: the game of fig-interest

# 5.2: the tie
c.prose(
    "tails are ahead after ten tosses with a chance of <>, and the two are level with a chance of <>.",
    binom.cdf(4, 10, P),
    binom.pmf(5, 10, P),
)
c.prose(
    r"So the classmate picks the wrong side with a chance of $<>\% + <>\%/2$, which is about <>.",
    100 * binom.cdf(4, 10, P),
    100 * binom.pmf(5, 10, P),
    binom.cdf(4, 10, P) + binom.pmf(5, 10, P) / 2,
    about=True,
)

# 5.3: the dive in fig-learner
marks = np.unique(np.round(np.logspace(0, 5, 161)).astype(int))
games = np.cumsum(np.random.default_rng(1961).random((6, 100_000)) < 0.6, axis=1)[
    :, marks - 1
]


def plugin_gap(n, heads):
    """Kelly's money over the learner's: (n + 1) times the chance of these heads."""
    return (n + 1) * binom.pmf(heads, n, P)


dives = plugin_gap(marks, games)
late = marks >= 50
low = np.unravel_index(np.argmin(np.where(late, dives, np.inf)), dives.shape)
off = abs(games[low] / marks[low[1]] - P) / math.sqrt(P * Q / marks[low[1]])
c.holds(
    f"fig-learner has a thin line that dives far below 1: {dives[low]:.3f} at toss {marks[low[1]]}, with the share of heads {off:.1f} usual distances away",
    dives[low] < 0.5 and off > 2,
)
c.prose(
    r"so your guess is $(2 + 1)/(5 + 2) = 3/7$. The stake on heads is $2 \times 3/7 - 1 = -1/7$, which is <> on tails.",
    1 / 7,
)
c.prose(
    r"Its growth rate on the 60% coin is $0.6 \log\frac67 + 0.4 \log\frac87 = <>$, so its shortfall is $<> + <> = <>$.",
    growth(-1 / 7),
    BEST,
    -growth(-1 / 7),
    shortfall(-1 / 7),
)
h90 = np.arange(10_001)
gap90 = median(10_001 * binom.pmf(h90, 10_000, 0.9), binom.pmf(h90, 10_000, 0.9))
c.prose(
    "on a coin with 90% heads the typical gap after 10,000 tosses is about <>.",
    gap90,
    about=True,
)
c.holds(
    "about three times as large whenever the game gets ten times as long",
    round(math.sqrt(10)) == 3,
)

# 5.4: the learner is a splitter over every chance between 0 and 1, exactly
for heads, tails in ((3, 1), (7, 3), (0, 5)):
    spread = (
        2 ** (heads + tails)
        * quad(lambda x, a=heads, b=tails: x**a * (1 - x) ** b, 0, 1)[0]
    )
    exact = (
        2 ** (heads + tails)
        * math.factorial(heads)
        * math.factorial(tails)
        / math.factorial(heads + tails + 1)
    )
    c.holds(
        f"equal shares over every chance hold the learner's money after {heads} heads and {tails} tails",
        abs(spread - exact) < 1e-12,
    )

# 5.7: practically nobody is ahead after 10,000 tosses at 30%
h_all = np.arange(10_001)
ahead = binom.pmf(h_all, 10_000, P)[
    h_all * math.log(1.2 / 1.3) + (10_000 - h_all) * math.log(0.8 / 0.7) < 0
].sum()
c.holds(
    f"about one gambler in nine million: one in {1 / ahead:,.0f}",
    round(1 / ahead / 1e6) == 9,
)
c.holds(
    "the slow gambler costs about 0.083/k", abs(0.4**2 / (8 * P * Q) - 0.083) < 0.0005
)


# --- the second pass: as n grows (2026-12-21) -------------------------------------------------
# Each of 5.1 to 5.6 gained a section on long games, with a {#tbl-n} table and a lab, and 5.7 a
# sixth thing worth knowing. The labs' tiles are checked by widgets/check_nlab.mjs; here every
# hand-written number is recomputed with code that shares nothing with the labs' JavaScript.
from scipy.special import logsumexp  # noqa: E402


def tables_n():
    """Every pipe table captioned {#tbl-n}, in page order: one each on 5.1 to 5.6."""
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


T51, T52, T53, T54, T55, T56 = tables_n()


def mid_heads(n, p=P):
    """The middle number of heads: the smallest h with P(N_n <= h) >= 1/2."""
    return int(binom.ppf(0.5, n, p))


def growth_at(f, p):
    return p * math.log1p(f) + (1 - p) * math.log1p(-f)


def shortfall_at(f, p):
    return growth_at(2 * p - 1, p) - growth_at(f, p)


def mantissa(log_value, power):
    """The number in front of 10^power, for a value given by its natural log."""
    return 10 ** (log_value / math.log(10) - power)


# 5.1: the sitter-out misses tosses 1, 2, 4, 8, ..., so by toss n the bits of n count the misses
def misses(n):
    return int(n).bit_length()


def sit_share(p=P):
    """The share of heads among the misses at which the sitter-out's gap is 1."""
    return math.log(1 / (2 * (1 - p))) / math.log(p / (1 - p))


def sit_log_typical(m, p=P):
    h = mid_heads(m, p)
    return h * math.log(2 * p) + (m - h) * math.log(2 * (1 - p))


def sit_ahead(m, p=P):
    h = np.arange(m + 1)
    return binom.pmf(h, m, p)[h < sit_share(p) * m - 1e-12].sum()


def steady_log(n, h, f, p=P):
    return h * math.log(2 * p / (1 + f)) + (n - h) * math.log(2 * (1 - p) / (1 - f))


def steady_log_typical(n, f, p=P):
    # heads make the gap smaller, so the game in the middle by gap has the middle number of heads
    return steady_log(n, mid_heads(n, p), f, p)


def steady_ahead(n, f, p=P):
    h = np.arange(n + 1)
    return binom.pmf(h, n, p)[steady_log(n, h, f, p) < 0].sum()


c.holds(
    "10 misses by toss 1,000 and 20 by toss 1,000,000",
    (misses(1000), misses(10**6)) == (10, 20),
)
c.prose(
    r"which is $<> + <> = <>$ on our coin.", 2 * P**2, 2 * Q**2, 2 * P**2 + 2 * Q**2
)
c.prose(
    r"$1.04^{10} = <>$ after 1,000 tosses, and $1.04^{20} = <>$ after a million.",
    1.04**10,
    1.04**20,
)
c.prose(
    r"After 1,000 tosses that is <> heads among <> misses, and the typical gap is $1.2^6 \times 0.8^4 = <>$. After a million tosses it is <> heads among <>, and the typical gap is $1.2^{12} \times 0.8^8 = <>$.",
    mid_heads(10),
    misses(1000),
    math.exp(sit_log_typical(10)),
    mid_heads(20),
    misses(10**6),
    math.exp(sit_log_typical(20)),
)
c.prose(
    r"The gap is below 1 when fewer than <> of the missed tosses are heads.",
    sit_share(),
)
c.prose(
    r"$1.2^{<>} \times 0.8^{<>} = <>$.",
    sit_share(),
    1 - sit_share(),
    1.2**0.550 * 0.8**0.450,
)
c.prose(
    "After a million tosses it means <> heads or fewer among the 20 misses, and the chance of that is <>.",
    math.ceil(sit_share() * 20) - 1,
    sit_ahead(20),
)
at_least_1pc = [m for m in range(1, 6001) if sit_ahead(m) >= 0.01]
last_1pc = max(at_least_1pc)
c.prose(
    r"The chance of being ahead falls below 1% for good only after <> misses, and miss number <> is toss $2^{<>}$, a number with <> digits.",
    last_1pc + 1,
    last_1pc + 1,
    last_1pc,
    len(str(2**last_1pc)),
)
c.holds(
    "after 6,000 misses the chance is far below 1%, and only falls further",
    sit_ahead(6000) < 1e-12,
)
for row in c.table("tbl-misses")[:4]:
    m = int(row[0])
    by = 10**30 if "10^{30}" in row[1] else int(num(row[1]))
    c.holds(f"tbl-misses: {m} misses by toss {row[1]}", misses(by) == m)
    c.cell(
        f"tbl-misses typical gap at {m} misses", math.exp(sit_log_typical(m)), row[2]
    )
    c.cell(f"tbl-misses mean gap at {m} misses", 1.04**m, row[3])
    c.cell(f"tbl-misses chance at {m} misses", sit_ahead(m), row[4])

steady_mean = P * 1.2 / 1.3 + Q * 0.8 / 0.7
c.prose(
    r"which is $<>^{N_n} \times <>^{n - N_n}$ at a stake of 30% on our coin.",
    1.2 / 1.3,
    0.8 / 0.7,
)
c.prose(
    r"which is $<> + <> = <>$, so the mean gap is $<>^n$.",
    P * 1.2 / 1.3,
    Q * 0.8 / 0.7,
    steady_mean,
    steady_mean,
)
c.prose(
    "After 100 tosses it is $e^{0.539} = <>$, and after 1,000 tosses it is $e^{5.39} = <>$.",
    math.exp(steady_log_typical(100, 0.3)),
    math.exp(steady_log_typical(1000, 0.3)),
    about=True,
)
share30 = math.log(0.8 / 0.7) / (math.log(0.8 / 0.7) - math.log(1.2 / 1.3))
c.prose(
    r"At 30% you are ahead of Kelly when more than <> of the tosses are heads. The chance of that is <> after 100 tosses, <> after 1,000, and $<> \times 10^{-7}$ after 10,000.",
    share30,
    steady_ahead(100, 0.3),
    steady_ahead(1000, 0.3),
    steady_ahead(10_000, 0.3) / 1e-7,
)
c.prose(r"| $<>^n$ at 30% | grows without limit |", steady_mean)
c.prose(
    r"| <> after 1,000 tosses at 30% |",
    math.exp(steady_log_typical(1000, 0.3)),
    about=True,
)
c.prose(
    r"| <> after 1,000 tosses at 30%, which needs more than <> heads |",
    steady_ahead(1000, 0.3),
    share30,
)
c.prose(
    r"| typically <> after 1,000 tosses | grows without limit, about like $n^{<>}$ |",
    math.exp(sit_log_typical(10)),
    BEST / math.log(2),
)
c.prose(
    r"| $1.04^{10} = <>$ after 1,000 tosses | grows without limit, about like $n^{<>}$ |",
    1.04**10,
    math.log(1.04) / math.log(2),
)
c.prose(
    r"| <> after 1,000 tosses, with $c(f^*) = <>$ |",
    sit_ahead(10),
    sit_share(),
)
c.prose(
    r"At a stake of 30% that is $<> \times n$. For the sitter-out it is $<> \times (\lfloor \log_2 n \rfloor + 1)$.",
    shortfall(0.3),
    BEST,
)
c.prose(r"$e^{0.0201 \log_2 n} = n^{0.0201/\log 2} = n^{<>}$.", BEST / math.log(2))
c.holds(
    f"each miss costs almost four times as much: {BEST / shortfall(0.3):.2f}",
    3.5 < BEST / shortfall(0.3) < 4,
)
# 5.1 steps


def behind(n, f, p=P):
    """How many tosses a steady stake is behind Kelly: the log of the typical gap over mu*."""
    return steady_log_typical(n, f, p) / growth_at(2 * p - 1, p)


c.prose(
    "The sitter-out has missed <> tosses, then <>. You are <> tosses behind, then <>.",
    misses(1000),
    misses(10**6),
    round(behind(1000, 0.3)),
    round(behind(10**6, 0.3)),
)
c.prose(
    "(In between it can fall for a while. After 10,000 tosses there are <> misses, and the middle game has <> heads among them, which is <>%. Then the typical gap is <>.)",
    misses(10_000),
    mid_heads(14),
    100 * mid_heads(14) / 14,
    math.exp(sit_log_typical(14)),
    about=True,
)
c.prose(
    "Now you are only <> tosses behind, and a little luck can hide that. Your chance of being ahead of Kelly is <>. After 10,000 tosses it is still <>.",
    behind(1000, 0.21),
    steady_ahead(1000, 0.21),
    steady_ahead(10_000, 0.21),
)
c.prose(
    r"After a million tosses you are <> tosses behind, and the chance is $<> \times 10^{-7}$.",
    round(behind(10**6, 0.21)),
    steady_ahead(10**6, 0.21) / 1e-7,
)
c.prose(
    "At 38% you are <> behind, and at 39% you are <> behind. The brink lies between them.",
    round(behind(1000, 0.38)),
    round(behind(1000, 0.39)),
)


# 5.5: the stake f* + 0.4/k^a on toss k
def power_parts(a, n, p=P):
    k = np.arange(1, n + 1)
    f = (2 * p - 1) + 0.4 / k**a
    return f, np.log(2 * p / (1 + f)), np.log(2 * (1 - p) / (1 - f))


def power_sums(a, n, p=P):
    """The sum of the shortfalls, the SD of the log of the gap, and the log of the mean gap."""
    _, A, B = power_parts(a, n, p)
    q = 1 - p
    return (
        np.cumsum(p * A + q * B),
        np.sqrt(np.cumsum(p * q * (A - B) ** 2)),
        np.cumsum(np.log(p * np.exp(A) + q * np.exp(B))),
    )


def log1p_less(u):
    """log(1 + u) - u, by its series where the subtraction would lose the digits."""
    if abs(u) < 1e-3:
        return -(u**2) / 2 + u**3 / 3 - u**4 / 4 + u**5 / 5
    return math.log1p(u) - u


def power_limits(a, p=P, n=10**6):
    """The three sums to infinity: the first n terms, and the rest as an integral."""
    s, sd, lm = power_sums(a, n, p)
    q = 1 - p

    def terms(x):
        # far out the stake is within d of Kelly's, and the first-order parts cancel exactly:
        # with u = d/2p and v = d/2q, pu = qv = d/2
        d = 0.4 / x**a
        u, v = d / (2 * p), d / (2 * q)
        A, B = -math.log1p(u), -math.log1p(-v)
        mean = -p * log1p_less(u) - q * log1p_less(-v)
        return (
            mean,
            p * q * (A - B) ** 2,
            math.log1p(d / 2 * (u + v) / ((1 + u) * (1 - v))),
        )

    # the rest as an integral from n + 1/2, in the log of x, where it dies away like e^(-0.1s)
    m = n + 0.5
    rest = [
        quad(
            lambda s, i=i: terms(m * math.exp(s))[i] * m * math.exp(s),
            0,
            600,
            limit=500,
        )[0]
        for i in range(3)
    ]
    return s[-1] + rest[0], math.sqrt(sd[-1] ** 2 + rest[1]), math.exp(lm[-1] + rest[2])


def power_ahead(a, marks, p=P, step=1e-3, lo=-25.0, hi=35.0):
    """P(log of the gap < 0) after each toss count in marks, on a fine grid.

    Each step's mass is split between the two grid points around it, which keeps the mean exact.
    """
    _, A, B = power_parts(a, max(marks), p)
    size = int(round((hi - lo) / step)) + 1
    zero = int(round(-lo / step))
    dist = np.zeros(size)
    dist[zero] = 1.0
    out = {}
    for k in range(len(A)):
        new = np.zeros(size)
        for shift, w in ((A[k], p), (B[k], 1 - p)):
            s = shift / step
            i = math.floor(s)
            r = s - i
            new += w * (1 - r) * np.roll(dist, i) + w * r * np.roll(dist, i + 1)
        dist = new
        if k + 1 in marks:
            out[k + 1] = dist[:zero].sum() + 0.5 * dist[zero]
    return out


MARKS = (10, 100, 1000, 10_000)
slow_f, _, _ = power_parts(0.5, 1000)
c.holds("both gamblers stake 60% on toss 1", abs(slow_f[0] - 0.6) < 1e-12)
c.prose(r"a head multiplies the gap by $1.2/1.6 = <>$.", 1.2 / 1.6)
c.prose(
    r"On toss 1,000 the slow gambler stakes <>, and a head multiplies it by $1.2/1.2126 = <>$.",
    slow_f[999],
    1.2 / 1.2126,
)
_, A1000, B1000 = power_parts(0.5, 1000)
step_var = P * Q * (A1000[-1] - B1000[-1]) ** 2
c.holds(
    "near Kelly's stake the variance of a step is twice its shortfall",
    abs(step_var / (P * A1000[-1] + Q * B1000[-1]) - 2) < 0.05,
)
rows = {}
for name, a in (("Slow", 0.5), ("Fast", 1.0)):
    s, sd, lm = power_sums(a, 10_000)
    chance = power_ahead(a, MARKS)
    rows[name] = (s, sd, lm, chance)
    printed_rows = [r for r in T55 if r[0].startswith(name)]
    c.holds(f"5.5 tbl-n has four rows for {name}", len(printed_rows) == 4)
    for row, values in zip(
        printed_rows,
        (
            [s[n - 1] for n in MARKS],
            [sd[n - 1] for n in MARKS],
            [math.exp(lm[n - 1]) for n in MARKS],
            [chance[n] for n in MARKS],
        ),
    ):
        for n, value, printed in zip(MARKS, values, row[1:5]):
            c.cell(f"5.5 {row[0]} after {n}", value, printed)
fast_limits = power_limits(1.0)
fast_row = [r for r in T55 if r[0].startswith("Fast")]
for limit, row in zip(fast_limits, fast_row):
    c.cell(f"5.5 {row[0]}: where it stops", limit, row[5].removeprefix("stops at "))
fast_chance = rows["Fast"][3]
c.prose("| stops at about <> |", fast_chance[10_000])
c.holds(
    "after 10,000 tosses the fast gambler's log gap has almost nothing left to move",
    math.sqrt(fast_limits[1] ** 2 - rows["Fast"][1][-1] ** 2) < 0.01,
)
c.prose(
    "But the sum grows by only about <> with every factor of ten",
    0.4**2 / (8 * P * Q) * math.log(10),
)
c.prose(
    "After 10,000 tosses the slow gambler has paid <>, and that is about <> tosses. And still they are ahead of Kelly in <> games out of a hundred.",
    rows["Slow"][0][-1],
    rows["Slow"][0][-1] / BEST,
    100 * rows["Slow"][3][10_000],
    about=True,
)
c.prose(
    "The fast gambler's sum stops at <>, so the gap settles, at another number in every game. In about <> games out of a hundred that number is below 1.",
    fast_limits[0],
    100 * fast_chance[10_000],
    about=True,
)
c.prose(
    "Your costs add up to <>, and then to <>. Your chance of being ahead of Kelly falls only from <> to <>.",
    rows["Slow"][0][9],
    rows["Slow"][0][-1],
    rows["Slow"][3][10],
    rows["Slow"][3][10_000],
)
c.prose(
    "Your costs stop at <>, and your chance of being ahead of Kelly stays at <>. So <> out of a hundred fast gamblers end up ahead of Kelly for good.",
    fast_limits[0],
    fast_chance[10_000],
    100 * fast_chance[10_000],
    about=True,
)
s55, _, _ = power_sums(0.55, 10_000)
c.prose("Your costs add up to <>, and they are still climbing.", s55[-1])
c.prose(
    r"The costs shrink like $1/k^{<>}$, a little faster than $1/k$. The next block has twice as many of them, but each is less than half as large. So every block adds about <>% less than the one before, and such a sum has a limit. Your costs stop, at <>.",
    2 * 0.55,
    100 * (1 - 2**-0.1),
    power_limits(0.55)[0],
    about=True,
)
late_blocks = [s55[2 ** (e + 1) - 2] - s55[2**e - 2] for e in range(9, 13)]
c.holds(
    "at the power 0.55 a late block adds about 7% less than the one before",
    all(0.92 < b / a < 0.94 for a, b in zip(late_blocks, late_blocks[1:])),
)


# 5.6: the interest, the helper and your ratio, at a stake of 30%
def interests(f, p=P):
    """What a head and a tail multiply the interest by, as logs."""
    fs = 2 * p - 1
    h = (f + fs) / 2
    head = 2 * math.log1p(h) - math.log1p(f) - math.log1p(fs)
    tail = 2 * math.log1p(-h) - math.log1p(-f) - math.log1p(-fs)
    return head, tail


iH, iT = interests(0.3)
c.holds(
    "the interest of a head is 1.5625/1.56 and of a tail 0.5625/0.56",
    abs(iH - math.log(1.5625 / 1.56)) < 1e-12
    and abs(iT - math.log(0.5625 / 0.56)) < 1e-12,
)
c.prose(
    r"which is about $<>^{N_n} \times <>^{n - N_n}$.",
    math.exp(iH),
    math.exp(iT),
)
c.prose(
    r"$: <> after 1,000 tosses, and $<> \times 10^6$ after 10,000.",
    math.exp(1000 * iH),
    math.exp(10_000 * iH) / 1e6,
)
m53 = mid_heads(1000)
interest_mid = m53 * iH + (1000 - m53) * iT
helper_mid = 2 * (m53 * math.log(1.25 / 1.2) + (1000 - m53) * math.log(0.75 / 0.8))
ratio_mid = m53 * math.log(1.3 / 1.2) + (1000 - m53) * math.log(0.7 / 0.8)
c.holds(
    "your ratio is the helper's squared ratio divided by the interest",
    abs(ratio_mid - (helper_mid - interest_mid)) < 1e-9,
)
c.prose(
    r"After 1,000 tosses that is the game with <> heads. There the interest is <>, the helper's squared ratio is <>, and your ratio is $<>/<> = <>$.",
    m53,
    math.exp(interest_mid),
    math.exp(helper_mid),
    math.exp(helper_mid),
    math.exp(interest_mid),
    math.exp(ratio_mid),
)
c.prose(
    r"$<> \times <> + <> \times <> = <>$ a toss, about half the shortfall of <>.",
    P,
    iH,
    Q,
    iT,
    P * iH + Q * iT,
    shortfall(0.3),
)
c.holds(
    f"about half the shortfall: {(P * iH + Q * iT) / shortfall(0.3):.2f}",
    0.4 < (P * iH + Q * iT) / shortfall(0.3) < 0.6,
)
c.prose(
    r"After 1,000 tosses this ceiling is <>, and after 10,000 it is $<> \times 10^{-4}$.",
    math.exp(-500 * iH),
    math.exp(-5000 * iH) / 1e-4,
)
c.holds("5.6 tbl-n has five rows", len(T56) == 5)
for row, value in zip(
    T56,
    (
        math.exp(interest_mid),
        math.exp(helper_mid),
        math.exp(ratio_mid),
        steady_ahead(1000, 0.3),
        math.exp(-500 * iH),
    ),
):
    c.cell(f"5.6 tbl-n: {row[0]}", value, row[2].removeprefix("at most "))
c.holds(
    "the helper's squared ratio sinks about half as fast as yours",
    0.4 < 2 * shortfall(0.25) / shortfall(0.3) < 0.6,
)
c.prose(
    r"All the interest is at least ×<>, then ×<>, and then $<> \times 10^6$. The chance that you are ever level with Kelly again is at most <>, then <>, and then $<> \times 10^{-4}$.",
    math.exp(100 * iH),
    math.exp(1000 * iH),
    math.exp(10_000 * iH) / 1e6,
    math.exp(-50 * iH),
    math.exp(-500 * iH),
    math.exp(-5000 * iH) / 1e-4,
)
c.prose(
    r"so by now all the interest is at least $1.0016^{10{,}000}$, about <> million.",
    math.exp(10_000 * iH) / 1e6,
    about=True,
)
c.prose(
    "Then the helper has at least <> times as much as Kelly.",
    math.exp(5000 * iH),
    about=True,
)
c.holds(
    "at most 1 in 3,000",
    f"{math.exp(5000 * iH):.2g}" == "3e+03"
    and "the chance that anybody ever gets to 3,000 times Kelly's money is at most 1 in 3,000"
    in c.text,
)
iH25, iT25 = interests(0.25)
c.prose(
    "All of it together is at least ×<>, and the chance is at most <>.",
    math.exp(10_000 * min(iH25, iT25)),
    math.exp(-5000 * min(iH25, iT25)),
)
c.holds(
    "at 25% a toss brings about a quarter of the interest that it brings at 30%",
    all(0.22 < a / b < 0.28 for a, b in ((iH25, iH), (iT25, iT))),
)
iH10, iT10 = interests(0.1)
c.prose("No interest comes in, and your ratio stays ×<>.", 1)
c.holds("at Kelly's stake both interests are 1", max(map(abs, interests(0.2))) < 1e-15)
c.holds(
    "at 10% the head brings the smaller interest, 1.3225/1.32",
    iH10 < iT10 and abs(iH10 - math.log(1.3225 / 1.32)) < 1e-12,
)
c.prose(
    r"Every toss brings at least <>, which is <> in logs, and $\log 10{,}000 = <>$. That takes $9.21/0.00189 = <>$ tosses, so about <>.",
    math.exp(iH10),
    iH10,
    math.log(10_000),
    9.21 / 0.00189,
    round(math.log(10_000) / iH10, -2),
    about=True,
)
c.holds(
    "a helper at 100 times Kelly's money has the chance 1/100, and 100 squared is 10,000",
    abs(math.exp(-(math.log(10_000) / iH10) * iH10 / 2) - 0.01) < 1e-12,
)


# 5.2: the splitter between the true coin and one other
def split_gaps(n, p2, p=P):
    h = np.arange(n + 1)
    log_r = h * math.log(p2 / p) + (n - h) * math.log((1 - p2) / (1 - p))
    with np.errstate(
        over="ignore"
    ):  # a game of tails only: the gap is 0 to every digit
        return h, 2 / (1 + np.exp(log_r)), log_r


def split_typical(n, p2, p=P):
    h, gap, _ = split_gaps(n, p2, p)
    return median(gap, binom.pmf(h, n, p))


def split_logs(n, p2=Q, p=P):
    """The log of the splitter's typical gap."""
    return math.log(split_typical(n, p2, p))


def split_mean(n, p2=Q, p=P):
    h, gap, _ = split_gaps(n, p2, p)
    return (binom.pmf(h, n, p) * gap).sum()


c.prose(r"On our coin that is $(2/3)^{0.2n} = e^{-<>\,n}$.", -0.2 * math.log(2 / 3))
c.holds(
    "the 0.0811 is the shortfall of a stake of 20% on tails",
    abs(shortfall(-0.2) + 0.2 * math.log(2 / 3)) < 1e-12,
)
c.prose(
    "So the typical gap closes in on 2 fast: it is <> after 10 tosses and <> after 100. The mean gap is slower, <> after 10 tosses and <> after 100",
    split_typical(10, Q),
    split_typical(100, Q),
    split_mean(10),
    split_mean(100),
)
c.prose(
    r"$P(2N_n \le n)$: <> after 100 tosses, and $<> \times 10^{-10}$ after 1,000.",
    binom.cdf(50, 100, P),
    binom.cdf(500, 1000, P) / 1e-10,
)
c.cell("5.2 tbl-n: the typical gap", split_typical(100, Q), T52[0][2].split()[1])
c.cell("5.2 tbl-n: the mean gap", split_mean(100), T52[3][2].split()[0])
c.cell("5.2 tbl-n: level or ahead", binom.cdf(50, 100, P), T52[4][2].split()[0])
_, _, log_r1000 = split_gaps(1000, Q)
c.prose(
    r"The typical gap goes from <> to <>, and then to $2 - <> \times 10^{-35}$",
    split_typical(10, Q),
    split_typical(100, Q),
    mantissa(math.log(2) + log_r1000[mid_heads(1000)], -35),
)
c.prose(
    r"falls from <> to <>, and then to $<> \times 10^{-10}$.",
    binom.cdf(5, 10, P),
    binom.cdf(50, 100, P),
    binom.cdf(500, 1000, P) / 1e-10,
)
c.prose(
    "The typical gap is <>, and it takes 1,000 tosses to get to <>.",
    split_typical(100, 0.55),
    split_typical(1000, 0.55),
)
c.holds(
    "the gambler for 55% grows about three quarters as fast as Kelly",
    abs(growth(0.1) / BEST - 0.75) < 0.01,
)
c.prose("The gap stays <>.", split_typical(100, P))


# 5.3: the learner's gap, (n + 1) binom(n, N_n, p)
def learn(n, p=P):
    h = np.arange(n + 1)
    w = binom.pmf(h, n, p)
    gap = (n + 1) * w
    log_gap = math.log(n + 1) + binom.logpmf(h, n, p)
    return {
        "typical": median(gap, w),
        "largest": gap.max(),
        "mean": (w * gap).sum(),
        "mean log": (w * log_gap).sum(),
        "below 10": w[gap < 10].sum(),
        "ahead": w[gap < 1].sum(),
    }


L5 = {n: learn(n) for n in (100, 1000, 10_000, 100_000)}
c.prose(
    r"After 100 tosses that ceiling is <>, and after 1,000 it is <>. It grows like $<>\sqrt{n/(pq)}$, which is $<>\sqrt{n}$ on our coin.",
    L5[100]["largest"],
    L5[1000]["largest"],
    1 / math.sqrt(2 * math.pi),
    1 / math.sqrt(2 * math.pi * P * Q),
)
c.prose(
    "It is <> after 100 tosses and <> after 1,000, *below* the typical gap of <> and <>.",
    L5[100]["mean"],
    L5[1000]["mean"],
    L5[100]["typical"],
    L5[1000]["typical"],
)
c.prose(
    r"<> after 100 tosses and <> after 1,000. It is about $\frac12 \log n - <>$ on our coin.",
    L5[100]["mean log"],
    L5[1000]["mean log"],
    0.5 * math.log(2 * math.pi * math.e * P * Q),
)
c.holds(
    "the mean log is close to half log n - 0.71 after 1,000 tosses",
    abs(L5[1000]["mean log"] - (0.5 * math.log(1000) - 0.71)) < 0.01,
)
c.prose(r"with $pq = <>$", P * Q)
c.prose(
    r"It is <> after 1,000 tosses, <> after 10,000, and $<> \times 10^{-4}$ after 100,000.",
    L5[1000]["ahead"],
    L5[10_000]["ahead"],
    L5[100_000]["ahead"] / 1e-4,
)
TYPICAL_C = math.exp(-(norm.ppf(0.75) ** 2) / 2) / math.sqrt(2 * math.pi)
MEAN_C = 1 / (2 * math.sqrt(math.pi))
for row, value, rate in zip(
    T53,
    (
        L5[1000]["typical"],
        L5[1000]["largest"],
        L5[1000]["mean"],
        L5[1000]["mean log"],
        L5[1000]["below 10"],
        L5[1000]["ahead"],
    ),
    (TYPICAL_C, 1 / math.sqrt(2 * math.pi), MEAN_C, None, None, None),
):
    c.cell(f"5.3 tbl-n: {row[0]}", value, row[2].removeprefix("typically "))
    if rate is not None:
        printed = row[3].split("like $")[1].split("\\sqrt")[0]
        c.cell(f"5.3 tbl-n: {row[0]} grows like", rate, printed)
L5_behind = {n: math.log(L5[n]["typical"]) / BEST for n in L5}
c.prose(
    "The learner is <> tosses behind, and then <>, <> and <>. The gambler at 30% is <> behind, and then <>, <> and <>.",
    *(round(L5_behind[n]) for n in (100, 1000, 10_000, 100_000)),
    *(round(behind(n, 0.3)) for n in (100, 1000, 10_000, 100_000)),
)
c.prose(
    "At 27% the steady gambler is <> tosses behind, and at 28% they are <> behind.",
    round(behind(1000, 0.27)),
    round(behind(1000, 0.28)),
)
c.holds(
    "the learner after 1,000 tosses lies between the two",
    behind(1000, 0.27) < L5_behind[1000] < behind(1000, 0.28),
)
c.prose(
    "After 100,000 tosses one point is enough: a stake of 21% is then <> tosses behind.",
    round(behind(100_000, 0.21)),
)
c.prose(
    "It is <> now. But on this coin Kelly's money grows so slowly that it takes them <> tosses to make such a gap. On a coin with 75% heads it takes them <>.",
    learn(1000, 0.55)["typical"],
    math.log(learn(1000, 0.55)["typical"]) / growth_at(0.1, 0.55),
    math.log(learn(1000, 0.75)["typical"]) / growth_at(0.5, 0.75),
    about=True,
)
h10 = np.arange(11)
w10 = binom.pmf(h10, 10, P)
c.holds(
    "the learner is ahead after 10 tosses with 0 to 3, 9 or 10 heads",
    list(h10[11 * w10 < 1]) == [0, 1, 2, 3, 9, 10],
)
c.prose(
    "so when the binomial chance is below $1/11 = <>$. That holds for <> heads or fewer, where 3 heads have the chance <>, and for 9 or 10 heads, with <> and <>. It does not hold for 4 heads (<>) or 8 (<>). The chances of 0, 1, 2, 3, 9 and 10 heads add up to <>.",
    1 / 11,
    3,
    w10[3],
    w10[9],
    w10[10],
    w10[4],
    w10[8],
    w10[11 * w10 < 1].sum(),
)


# 5.4: lists of candidates spread evenly from 0% to 100%, against the learner
def held(n, p=P):
    """The numbers of heads within 12 standard deviations of np; the rest have no weight."""
    sd = math.sqrt(n * p * (1 - p))
    return np.arange(
        max(0, math.floor(n * p - 12 * sd)), min(n, math.ceil(n * p + 12 * sd)) + 1
    )


def list_logs(n, K, p=P):
    """The log of the gap for each number of heads that matters, and the log of (length - gap)."""
    h = held(n, p)
    t = n - h
    terms = []
    for j in range(K + 1):
        x = j / K
        with np.errstate(divide="ignore", invalid="ignore"):
            terms.append(
                np.where(h == 0, 0.0, h * np.log(x))
                + np.where(t == 0, 0.0, t * np.log1p(-x))
            )
    terms = np.array(terms)
    bottom = logsumexp(terms, axis=0)
    gap = np.log(K + 1) + h * math.log(p) + t * math.log1p(-p) - bottom
    true = round(p * K)
    on = abs(p * K - true) < 1e-9
    under = (
        np.log(K + 1) + logsumexp(np.delete(terms, true, axis=0), axis=0) - bottom
        if on
        else None
    )
    return h, gap, under


def learner_logs(n, h, p=P):
    return math.log(n + 1) + binom.logpmf(h, n, p)


def list_stats(n, K, p=P):
    h, gap, under = list_logs(n, K, p)
    w = binom.pmf(h, n, p)
    out = {
        "typical": median(gap, w),
        "better": w[gap < learner_logs(n, h, p) - 1e-12].sum(),
        "learner": median(learner_logs(n, h, p), w),
    }
    if under is not None:
        # games a hair below the length tie as gaps, so line them up by the distance instead
        out["under"] = median(under, w)
    return out


S101 = {n: list_stats(n, 100) for n in (1000, 10_000, 20_000, 50_000, 100_000)}
c.prose(
    "On the list of 101, the slowest to fall behind are the gamblers for <> and <>, who stake <> and <>. Those stakes have shortfalls of only <>,",
    0.59,
    0.61,
    2 * 0.59 - 1,
    2 * 0.61 - 1,
    shortfall(2 * 0.59 - 1),
)
c.cell("the shortfall of the stake for 61%", shortfall(2 * 0.61 - 1), "0.00021")
c.holds(
    "every other candidate on the list of 101 falls behind faster than 59% and 61%",
    min(shortfall(2 * j / 100 - 1) for j in range(1, 100) if j not in (59, 60, 61))
    > shortfall(2 * 0.61 - 1),
)
c.holds(
    "these two fall behind by a factor of e about every 4,800 tosses",
    {round(1 / shortfall(2 * x - 1), -2) for x in (0.59, 0.61)} == {4800},
)
c.prose(
    r"In the typical game the true coin's gambler holds <> of the money after 20,000 tosses, where the gap is <>, and all but a share of $<> \times 10^{-8}$ after 100,000 tosses, where the gap is $101 - <> \times 10^{-6}$.",
    math.exp(S101[20_000]["typical"]) / 101,
    math.exp(S101[20_000]["typical"]),
    mantissa(S101[100_000]["under"] - math.log(101), -8),
    mantissa(S101[100_000]["under"], -6),
    about=True,
)
c.prose(
    "The gambler for 50% stakes nothing and has a shortfall of <>, and the gambler for 75% has <>, so the gambler for 50% wins.",
    shortfall(0),
    shortfall(0.5),
)
c.holds(
    "on the 5-candidate list the 50% gambler has the smallest shortfall",
    shortfall(0) < min(shortfall(0.5), shortfall(-0.5)),
)
S5 = {n: list_stats(n, 4) for n in (100, 1000)}
c.prose(
    r"After 1,000 tosses the typical game has <> heads, and the gap is $5 \times 1.2^{600} \times 0.8^{400} = 5\,e^{1{,}000 \times <>} = <> \times 10^9$.",
    mid_heads(1000),
    BEST,
    mantissa(S5[1000]["typical"], 9),
)
c.holds(
    "5 x 1.2^600 x 0.8^400 is the typical gap of the 5-candidate list",
    abs(math.log(5) + 600 * math.log(1.2) + 400 * math.log(0.8) - S5[1000]["typical"])
    < 1e-6,
)
h1000, gap1000, _ = list_logs(1000, 100)
ratio1000 = np.exp(gap1000 - learner_logs(1000, h1000))[(h1000 >= 500) & (h1000 <= 700)]
c.holds(
    "after 1,000 tosses the list's gap is 1% larger than the learner's, from 500 to 700 heads",
    np.abs(ratio1000 - 1.01).max() < 1e-6,
)
c.prose(
    "and the list's gap is <> larger in practically every game: <> against <>.",
    0.01,
    math.exp(S101[1000]["typical"]),
    math.exp(S101[1000]["learner"]),
    about=True,
)
c.holds("practically 0 after 1,000 tosses", S101[1000]["better"] < 1e-100)
c.prose(
    "It is <> after 10,000 tosses, <> after 20,000 and <> after 100,000.",
    S101[10_000]["better"],
    S101[20_000]["better"],
    S101[100_000]["better"],
)
S6 = {n: list_stats(n, 5) for n in (100, 1000)}
c.cell(
    "5.4 tbl-n: 101 candidates", math.exp(S101[1000]["typical"]), T54[0][2].split()[1]
)
c.cell("5.4 tbl-n: the learner", math.exp(S101[1000]["learner"]), T54[1][2].split()[1])
c.cell(
    "5.4 tbl-n: 6 candidates",
    mantissa(S6[1000]["under"], -34),
    T54[2][2].split("- ")[1].split(" \\times")[0],
)
c.cell(
    "5.4 tbl-n: 5 candidates",
    mantissa(S5[1000]["typical"], 9),
    T54[3][2].split("$")[1].split(" \\times")[0],
)
c.cell("5.4 tbl-n: grows like", BEST, T54[3][3].split("e^{")[1].split(" n}")[0])
c.prose(
    r"The typical gap with the list reads <>, <>, <>, then $101 - <>$ at 50,000 tosses and $101 - <> \times 10^{-6}$ at 100,000. The learner's reads <>, <>, <>, <> and <>. The chance that the list does better reads <> at 1,000 tosses, then <>, <>, <> and <>.",
    *(math.exp(S101[n]["typical"]) for n in (1000, 10_000, 20_000)),
    math.exp(S101[50_000]["under"]),
    mantissa(S101[100_000]["under"], -6),
    *(math.exp(S101[n]["learner"]) for n in (1000, 10_000, 20_000, 50_000, 100_000)),
    *(S101[n]["better"] for n in (1000, 10_000, 20_000, 50_000, 100_000)),
    about=True,
)
c.prose(
    r"At 100 tosses the typical gap is $6 - <>$, and the chance that the list does better than the learner is <>. At 1,000 tosses the gap is $6 - <> \times 10^{-34}$, and the chance is <>.",
    math.exp(S6[100]["under"]),
    S6[100]["better"],
    mantissa(S6[1000]["under"], -34),
    S6[1000]["better"],
)
c.prose(
    r"At 100 tosses the typical gap is <>, against the learner's <>, and the chance that the list does better is <>. At 1,000 tosses the gap is $<> \times 10^9$, and the chance is $<> \times 10^{-6}$.",
    math.exp(S5[100]["typical"]),
    math.exp(S5[100]["learner"]),
    S5[100]["better"],
    mantissa(S5[1000]["typical"], 9),
    S5[1000]["better"] / 1e-6,
)
S1001 = list_stats(100_000, 1000)
c.prose(
    "The typical gap is <>, and the learner's <>, and the chance that the list does better is <>. The neighbours of the true coin on this list are <> and <>, whose gamblers stake <> and <>. Those stakes have shortfalls of about <>,",
    math.exp(S1001["typical"]),
    math.exp(S1001["learner"]),
    S1001["better"],
    0.599,
    0.601,
    2 * 0.599 - 1,
    2 * 0.601 - 1,
    shortfall(2 * 0.599 - 1),
    about=True,
)
c.cell("the shortfall of the stake for 60.1%", shortfall(2 * 0.601 - 1), "0.0000021")
c.holds(
    "these two fall behind by a factor of e about every 480,000 tosses",
    {round(1 / shortfall(2 * x - 1), -4) for x in (0.599, 0.601)} == {480_000},
)
c.holds(
    "after 100,000 tosses they have hardly started: the factor is still above 0.8",
    math.exp(-100_000 * shortfall(2 * 0.601 - 1)) > 0.8,
)
mu7 = growth_at(0.4, 0.7)
c.prose("Kelly's growth rate there is <>.", mu7)
c.prose("so the whole <> is their shortfall.", mu7)
c.prose(
    r"which grows at $0.7 \log 1.5 + 0.3 \log 0.5 = <>$ a toss, a shortfall of only $0.0823 - 0.0759 = <>$.",
    growth_at(0.5, 0.7),
    shortfall_at(0.5, 0.7),
)
typical_70 = math.exp(list_stats(1000, 4, 0.7)["typical"])
c.prose(
    r"So after 1,000 tosses the gap is about $5 \times e^{6.4} = <>$.",
    5 * math.exp(6.4),
    about=True,
)
c.holds(
    f"the typical gap itself is close to that: {typical_70:.0f}",
    abs(typical_70 / 3009 - 1) < 0.01,
)
c.holds("700 heads is the typical game on the 70% coin", mid_heads(1000, 0.7) == 700)

for K in (2, 4, 5, 10, 20, 100, 1000):
    early = []
    for n in range(2, 11):
        h, gap, _ = list_logs(n, K)
        early.append(list(h[gap < learner_logs(n, h) - 1e-12]) == [0, n])
    c.holds(
        f"over the first ten tosses the list of {K + 1} does better only with all heads or all tails",
        all(early),
    )
c.prose(
    "Their chance is $p^n + q^n$: <> after 2 tosses, and <> after 10.",
    P**2 + Q**2,
    P**10 + Q**10,
)

# 5.7: the sixth thing worth knowing
c.prose(
    r"so the gap depends on the number of heads alone, and its mean is $<>^n$ at a stake of 30%.",
    steady_mean,
)


# --- the lighter pass (2026-12-24): tosses behind, and the tables that came with it ---------------
def money_in(cell):
    return cell.replace("\\$", "")


# 5.1: five tosses
yours_, kelly_, heads_ = 1.0, 1.0, 0
for toss, side, money_, theirs, lead in c.table("tbl-five"):
    up = side == "head"
    heads_ += up
    yours_ *= 1.3 if up else 0.7
    kelly_ *= 1.2 if up else 0.8
    c.cell(f"tbl-five {toss}: your money", yours_, money_)
    c.cell(f"tbl-five {toss}: Kelly's money", kelly_, theirs)
    c.cell(f"tbl-five {toss}: the gap", kelly_ / yours_, lead)
c.holds("three of the five tosses are heads", heads_ == 3)
c.prose("Kelly has <>% more than you.", 100 * (kelly_ / yours_ - 1))
c.holds(
    "2.7% in five tosses is about half a percent for each",
    abs((kelly_ / yours_) ** 0.2 - 1 - 0.005) < 0.0005,
)
c.prose(
    "Each toss adds <> to the log of the gap on average. That makes <> after 100 tosses, and <> after 1,000.",
    shortfall(0.3),
    100 * shortfall(0.3),
    1000 * shortfall(0.3),
)
c.prose(
    "Kelly typically has <> times as much as you. How long does it take Kelly to multiply a dollar by 219? The log of 219 is <>, and a toss adds <> to the log of Kelly's money on average. So it takes about $5.39/0.0201 = <>$ tosses.",
    round(math.exp(steady_log_typical(1000, 0.3))),
    math.log(219),
    BEST,
    round(5.39 / 0.0201),
)
c.prose("We say that you are **<> tosses behind Kelly**.", round(behind(1000, 0.3)))
c.prose(
    "For each toss at 30% you fall $0.0054/0.0201 = <>$ tosses behind.",
    shortfall(0.3) / BEST,
)
c.holds("the printed inputs give 0.27", round(0.0054 / 0.0201, 2) == 0.27)
for stake, after100, after1000, tosses in c.table("tbl-behind"):
    f = num(stake)
    c.cell(f"tbl-behind {stake}: 100", math.exp(steady_log_typical(100, f)), after100)
    value = math.exp(steady_log_typical(1000, f))
    if after1000.endswith(" billion"):
        c.cell(f"tbl-behind {stake}: 1,000", value / 1e9, after1000.split()[0])
    else:
        c.cell(f"tbl-behind {stake}: 1,000", value, after1000, about=True)
    c.cell(f"tbl-behind {stake}: tosses", behind(1000, f), tosses, about=True)
c.holds("40% is past the brink", growth(0.4) < 0 < growth(0.38))
c.prose("That costs <>, almost four times as much as a stake of 30%.", shortfall(0))
for (after, yours_, theirs), n in zip(c.table("tbl-sitter"), (10, 100, 1000, 10**6)):
    c.holds(f"tbl-sitter: the row of {n}", after == f"{n:,} tosses")
    c.cell(
        f"tbl-sitter {n}: at 30%",
        n * shortfall(0.3) / BEST,
        yours_.split()[0],
        about=True,
    )
    c.cell(f"tbl-sitter {n}: the sitter-out", misses(n), theirs.split()[0])
c.holds(
    "after 10 tosses the sitter-out has paid more, after 100 you have paid almost four times as much, after 1,000 27 times",
    10 * shortfall(0.3) / BEST < misses(10)
    and 3.7 < 100 * shortfall(0.3) / BEST / misses(100) < 4
    and round(1000 * shortfall(0.3) / BEST / misses(1000)) == 27,
)
mu70 = growth(0.4, 0.7)
c.prose(
    "Every toss puts them $0.0216/0.0823 = <>$ tosses behind, so after 100 tosses they are about <> tosses behind Kelly.",
    0.0216 / 0.0823,
    100 * short70 / mu70,
    about=True,
)
c.holds("... and before rounding it is close", abs(short70 / mu70 - 0.262) < 0.001)
c.prose(
    r"The first classmate is about $10{,}000 \times 0.262 = <>$ tosses behind by then.",
    10_000 * 0.262,
)
c.holds(
    "71.7% is the brink of the 70% coin, so its shortfall is all of the best growth rate",
    growth(0.7165, 0.7) > 0 > growth(0.7175, 0.7),
)
c.prose(
    "after 1,000 tosses at 30% on the 60% coin you are about <> tosses behind Kelly, while a gambler who sits out ten of the tosses is only <> behind.",
    round(behind(1000, 0.3)),
    misses(1000),
)

# 5.2: the splitter in tosses, and lists of any length
c.holds(
    "a wrong guess costs about four tosses a toss",
    abs(shortfall(-0.2) / BEST - 4) < 0.1,
)
c.prose(
    "On the 60% coin Kelly needs about <> tosses to double their money.",
    round(math.log(2) / BEST),
)
c.prose(
    "So you are never more than about <> tosses behind Kelly,",
    round(math.log(2) / BEST),
)
c.prose(
    "On the 60% coin Kelly makes ten dollars out of one in about <> tosses.",
    round(math.log(10) / BEST),
)
for size, limit, tosses in c.table("tbl-list"):
    c.holds(f"tbl-list {size}: the gap never passes the length", size == limit)
    c.cell(f"tbl-list {size}: tosses", math.log(num(size)) / BEST, tosses, about=True)
c.prose(
    "even a list of 1,000 coins puts you at most about <> tosses behind.",
    round(math.log(1000) / BEST),
)
c.prose(
    "Kelly doubles their money in about <> tosses. So the new coins cost you about <> tosses at most",
    round(math.log(2) / BEST),
    round((math.log(2000) - math.log(1000)) / BEST),
)

# 5.3: the learner in tosses
c.prose(
    "after 1,000 tosses, the learner is typically only <> tosses behind Kelly. Somebody who knows the coin, and stakes 30% on every toss, is <> tosses behind by then.",
    round(L5_behind[1000]),
    round(behind(1000, 0.3)),
)
c.prose(
    "By then you are typically <> tosses behind, almost as many as you have played.",
    round(L5_behind[100]),
)
c.prose(
    "The next 900 tosses cost you only <> more, and so do the 9,000 after them.",
    round(L5_behind[1000] - L5_behind[100]),
)
c.holds(
    "... and so do the 9,000 after them",
    round(L5_behind[10_000] - L5_behind[1000]) == 56,
)
c.prose(
    "After 100 tosses they are only <> tosses behind. But they pay the same price for every toss, and at about <> tosses you catch up with them. After 1,000 tosses they are <> behind, and you are <> behind.",
    round(behind(100, 0.3)),
    500,
    round(behind(1000, 0.3)),
    round(L5_behind[1000]),
)
meet = [
    n
    for n in range(400, 700)
    if math.log(learn(n)["typical"]) < steady_log_typical(n, 0.3)
]
c.holds(
    f"the learner meets the 30% gambler at about 500 tosses: {meet[0]}",
    470 < meet[0] < 530,
)
late_n = np.unique(np.logspace(math.log10(700), 5, 25).astype(int))
c.holds(
    "from there on the learner stays ahead",
    all(
        math.log(learn(int(n))["typical"]) < steady_log_typical(int(n), 0.3)
        for n in late_n
    ),
)
h_ = np.arange(1001)


def watched(n, watch, p):
    """The learner who only watches and counts for the first tosses, and bets from then on:
    the typical log of the gap and the typical money after n tosses, both exact.
    """
    a, b = np.arange(watch + 1)[:, None], np.arange(n - watch + 1)[None, :]
    chances = (binom.pmf(a, watch, p) * binom.pmf(b, n - watch, p)).ravel()

    def money(h, m):
        return m * math.log(2) + gammaln(h + 1) + gammaln(m - h + 1) - gammaln(m + 2)

    have = (money(a + b, n) - money(a, watch)).ravel()
    kelly = ((a + b) * math.log(2 * p) + (n - a - b) * math.log(2 - 2 * p)).ravel()
    return median(kelly - have, chances), math.exp(median(have, chances))


c.prose(
    "If you only watch and count for the first 20 tosses, and bet from then on, you are typically <> tosses behind after 1,000 tosses, and not <>.",
    watched(1000, 20, P)[0] / BEST,
    watched(1000, 0, P)[0] / BEST,
    about=True,
)
c.prose(
    "the learner's typical gap of <> says that they have <> cents left of a dollar.",
    math.exp(watched(1000, 0, 0.5)[0]),
    100 * watched(1000, 0, 0.5)[1],
    about=True,
)
c.prose(
    "somebody who stakes the whole guess from the start typically has <> cents of a dollar left after 1,000 tosses.",
    100 * watched(1000, 0, 0.5)[1],
    about=True,
)


def paid(n, share):
    """What the first n tosses cost, on average, if you stake this share of what the guess says."""
    total = 0.0
    for m in range(n):
        h = np.arange(m + 1)
        f = share * (2 * (h + 1) / (m + 2) - 1)
        rate = P * np.log1p(f) + Q * np.log1p(-f)
        total += BEST - (binom.pmf(h, m, P) * rate).sum()
    return total


c.holds(
    "5.7: half the guess, or watching, costs less than the whole guess in a short game, and half the guess more in a long one",
    paid(100, 0.5) < 0.7 * paid(100, 1)
    and paid(1000, 0.5) > 1.5 * paid(1000, 1)
    and watched(100, 20, P)[0] < 0.6 * watched(100, 0, P)[0],
)
c.holds(
    "5.1: near a stake of everything, a little too much costs far more than a little too little",
    shortfall_at(0.99, 0.95) > 4 * shortfall_at(0.81, 0.95)
    and shortfall_at(0.999, 0.99) > 2 * shortfall_at(0.961, 0.99),
)
c.holds(
    "5.2: the wrong side is twice as far off as no bet, and costs about four times as much",
    abs(shortfall(-0.2) / shortfall(0.0) - 4) < 0.05,
)
c.prose(
    "On the 60% coin the second one costs up to <> tosses, and the eleventh only up to <>.",
    math.log(2) / BEST,
    math.log(11 / 10) / BEST,
    about=True,
)
after_ten = [binom.pmf(h, 10, P) for h in range(11)]
c.prose(
    "(In <> games out of 100 the classmate does end up richer than the splitter. But in <> they are on the wrong side for ever.)",
    100
    * sum(
        w * (0.5 if h == 5 else 1.0)
        for h, w in enumerate(after_ten)
        if h >= 5 and 1.2**h * 0.8 ** (10 - h) < 2
    ),
    100 * (sum(after_ten[:5]) + after_ten[5] / 2),
    about=True,
)
printed_behind = [int(row[2]) for row in c.table("tbl-learner")]
c.holds(
    "ten times as long is another 56 or 57 tosses, as the table prints them",
    {b - a for a, b in zip(printed_behind, printed_behind[1:])} == {56, 57}
    and "you fall another 56 or 57 tosses behind" in c.text,
)
c.prose(
    r"and all of them together cost <>.^[Exactly, it is close to $\frac12 \log 2 = <>$.",
    sum(1 / (2 * j) for j in range(1001, 2001)),
    0.5 * math.log(2),
)
c.holds(
    "tosses 1,000 to 2,000 and 2,000 to 4,000 cost the learner 0.35 each",
    all(
        round(learn(2 * n)["mean log"] - learn(n)["mean log"], 2) == 0.35
        for n in (1000, 2000)
    ),
)
c.prose("That amount is $0.35/0.0201 = <>$ tosses.", round(0.35 / 0.0201))
c.prose(
    r"A step of 0.3466 in the log multiplies the gap by $e^{0.3466} = <>$, which is $\sqrt2$.",
    math.exp(0.3466),
)

# 5.4: lists that hold the coin, and lists that miss it
c.holds(
    "5.4 opens with the two of them: two coins on a list and a gap below 2, no list and further behind at every doubling (the log of the gap on average, from 1 toss on; the typical gap dips once, from 1 toss to 2)",
    all(
        learn(2 * n)["mean log"] > learn(n)["mean log"]
        for n in (2**i for i in range(16))
    )
    and learn(2)["typical"] < learn(1)["typical"]
    and all(
        learn(2 * n)["typical"] > learn(n)["typical"]
        for n in (2**i for i in range(1, 9))
    )
    and "had two coins on a list, and Kelly never got to be twice as rich as that splitter."
    in c.text
    and "had no list, and fell further behind Kelly every time the number of tosses doubled."
    in c.text
    and all(
        learn(2 * n)["typical"] > learn(n)["typical"]
        for n in (100, 1000, 10_000, 50_000)
    ),
)
c.prose(
    "After 1,000 tosses the typical gap is <> for both of them, and after 20,000 tosses it is still almost the same, <> for the learner and <> for the splitter.",
    math.exp(S101[1000]["typical"]),
    math.exp(S101[20_000]["learner"]),
    math.exp(S101[20_000]["typical"]),
    about=True,
)
c.prose("after 100,000 tosses it is typically <>.", typical[100_000], about=True)
log_5 = math.log(5) + 1000 * BEST
c.prose(
    "After 1,000 tosses Kelly has typically made \\$<> million out of a dollar, and you have <> cents.",
    1.2**600 * 0.8**400 / 1e6,
    100 / 5,
    about=True,
)
c.holds(
    "the five candidates on the 60% coin: two bet everything, one bets on tails, one bets far too much, one never bets",
    [2 * x - 1 for x in (0, 0.25, 0.5, 0.75, 1)] == [-1, -0.5, 0, 0.5, 1]
    and P * math.log(1.5) + (1 - P) * math.log(0.5) < 0
    and P * math.log(0.5) + (1 - P) * math.log(1.5) < 0
    and "The gamblers for 0% and 100% bet everything, and the first toss that goes against them takes it all. The gambler for 25% bets on tails. The gambler for 75% bets half of the money on heads at every toss. That is far too much for this coin, so that money shrinks too. Only the gambler for the fair coin, who never bets, keeps a fifth of your dollar."
    in c.text,
)
list_rows = c.table("tbl-lists")
for row, (K, p) in zip(
    list_rows,
    ((5, 0.6), (100, 0.6), (100, 0.605), (20, 0.625), (4, 0.6), (None, 0.6)),
):
    c.holds(
        f"tbl-lists: {row[0]}, {row[1]}",
        (row[0].startswith("no list") if K is None else row[0].startswith(f"{K + 1} "))
        and row[1].startswith(f"{100 * p:g}%"),
    )
    for n, printed in zip((1000, 10_000, 100_000), row[2:]):
        log_gap = (
            math.log(learn(n)["typical"])
            if K is None
            else list_stats(n, K, p)["typical"]
        )
        name = f"tbl-lists: {row[0]}, {row[1]}, after {n}"
        if printed.endswith(" billion"):
            c.cell(name, math.exp(log_gap) / 1e9, printed.split()[0])
        elif printed.endswith(" million"):
            c.cell(name, math.exp(log_gap) / 1e6, printed.split()[0])
        elif printed.startswith("$10^{"):
            c.holds(
                f"{name}: {printed}",
                math.floor(log_gap / math.log(10)) == int(printed[5:-2]),
            )
        elif "10^{" in printed:
            front, power = printed.strip("$").split(r" \times 10^{")
            c.cell(name, mantissa(log_gap, int(power[:-1])), front)
        else:
            c.cell(name, math.exp(log_gap), printed, about=True)
c.holds(
    "with a coin halfway between two candidates you notice nothing after 10,000 tosses, and a lot after 100,000",
    abs(list_stats(10_000, 100, 0.605)["typical"] - S101[10_000]["typical"]) < 0.05
    and list_stats(100_000, 100, 0.605)["typical"] - S101[100_000]["typical"] > 3,
)


# 5.4, the lighter page (2026-12-25): how far the coin is from the nearest candidate, and what that costs
def miss(K, p):
    """How many points the coin is from the nearest candidate on a list of K + 1."""
    return min(abs(100 * p - 100 * j / K) for j in range(K + 1))


c.holds(
    "tbl-lists has six rows, and three of them say how far the coin is from a candidate",
    len(list_rows) == 6
    and math.isclose(miss(100, 0.605), 0.5)
    and math.isclose(miss(20, 0.625), 2.5)
    and math.isclose(miss(4, 0.6), 10)
    and list_rows[2][1] == "60.5%, half a point from a candidate"
    and list_rows[3][1] == "62.5%, 2.5 points from a candidate"
    and list_rows[4][1] == "60%, 10 points from a candidate"
    and [row[0] for row in list_rows[:5]]
    == [f"{K + 1} candidates: 0%, {100 // K}%, …, 100%" for K in (5, 100, 100, 20, 4)]
    and len({row[0] for row in list_rows[:5]}) == 4
    and ": Four lists and the learner. {#tbl-lists}" in c.raw
    and "this list does as well as one that holds the true coin. @tbl-lists shows how long. "
    in c.text
    and "other lists" not in c.text,
)
c.holds(
    "a list that holds the true coin has a limit, its length in every game that the checker follows (12 standard deviations around the middle), and the short list's is the lower one: 6 against 101, both reached by 100,000 tosses",
    all(
        list_logs(n, K)[1].max() <= math.log(K + 1) + 1e-9
        for K in (5, 100)
        for n in (1000, 10_000, 100_000)
    )
    and abs(list_stats(100_000, 5)["typical"] - math.log(6)) < 1e-6
    and abs(S101[100_000]["typical"] - math.log(101)) < 1e-4
    and list_stats(100_000, 5)["typical"] < S101[100_000]["typical"]
    and "A list that holds the true coin has a limit, and a short list has a low one."
    in c.text,
)
c.holds(
    "a list that misses the coin has no limit: after 100,000 tosses each of the three is past its length",
    all(
        list_stats(100_000, K, p)["typical"] > math.log(K + 1)
        for K, p in ((100, 0.605), (20, 0.625), (4, 0.6))
    )
    and "A list that misses it has none. Then the money gathers with the gambler who falls behind Kelly most slowly, so what counts is how far the coin is from the nearest candidate."
    in c.text,
)


def shares(n, K, p):
    """Each gambler's share of the splitter's money, in the game with the typical number of heads."""
    h = round(n * p)
    x = np.arange(K + 1) / K
    with np.errstate(divide="ignore"):
        logs = h * np.log(x) + (n - h) * np.log1p(-x)
    return np.exp(logs - logsumexp(logs))


def falls_behind(p, x):
    """How far the gambler for the coin x falls behind Kelly at every toss of the coin p."""
    return p * math.log(p / x) + (1 - p) * math.log((1 - p) / (1 - x))


slowest5 = min((0.25, 0.5, 0.75), key=lambda x: falls_behind(P, x))
c.holds(
    "the money gathers with the gambler who falls behind Kelly most slowly: with five candidates on the 60% coin that is the gambler for 50%, who holds all but a millionth after 1,000 tosses, and from then on the log of the gap grows by that gambler's shortfall at every toss; on the 70% coin of problem 4 it is the gambler for 75%",
    slowest5 == 0.5
    and int(np.argmax(shares(1000, 4, P))) == 2
    and shares(1000, 4, P)[2] > 1 - 1e-6
    and abs(
        (list_stats(100_000, 4)["typical"] - list_stats(10_000, 4)["typical"]) / 90_000
        - falls_behind(P, 0.5)
    )
    < 1e-4
    and min((0.25, 0.5, 0.75), key=lambda x: falls_behind(0.7, x)) == 0.75
    and int(np.argmax(shares(1000, 4, 0.7))) == 3
    and "as fast as the best candidate falls behind Kelly" in c.text,
)
c.holds(
    "half a point costs nothing for 10,000 tosses",
    "Half a point costs nothing for 10,000 tosses." in c.text
    and abs(list_stats(10_000, 100, 0.605)["typical"] - S101[10_000]["typical"]) < 0.05,
)
c.prose(
    "Half a point costs nothing for 10,000 tosses. With <> points the gap is <> million by then.",
    miss(20, 0.625),
    math.exp(list_stats(10_000, 20, 0.625)["typical"]) / 1e6,
    about=True,
)
c.holds(
    "with 10 points the gap is in the billions after 1,000 tosses",
    1e9 < math.exp(list_stats(1000, 4, 0.6)["typical"]) < 1e10
    and "With 10 points it is in the billions after 1,000." in c.text,
)
c.holds(
    "the further the coin is from a candidate, the larger the gap, at every length of game in the table",
    all(
        list_stats(n, 100, 0.605)["typical"]
        < list_stats(n, 20, 0.625)["typical"]
        < list_stats(n, 4, 0.6)["typical"]
        for n in (1000, 10_000, 100_000)
    )
    and "**So leave no large hole in your list." in c.text,
)


def added(K_short, K_long, p, n):
    """Is the gap of the list with more candidates at most (longer / shorter) times the old gap, in every game?"""
    assert (
        K_long % K_short == 0
    )  # the longer list holds every candidate of the shorter one
    return bool(
        np.all(
            list_logs(n, K_long, p)[1]
            <= list_logs(n, K_short, p)[1]
            + math.log((K_long + 1) / (K_short + 1))
            + 1e-9
        )
    )


c.holds(
    "adding candidates only raises the limit: in every game that the checker follows (12 standard deviations around the middle) the gap is at most (longer / shorter) times what it was, on a coin that the list holds and on one that it misses; a longer list that is not made by adding can lose the coin (7 evenly spread candidates against 6 on the 60% coin)",
    all(
        added(K_short, K_long, p, n)
        for K_short, K_long in ((5, 10), (20, 100), (4, 100), (5, 100))
        for p in (0.6, 0.605, 0.625)
        for n in (1000, 10_000, 100_000)
    )
    and list_stats(1000, 6)["typical"]
    > list_stats(1000, 5)["typical"] + math.log(7 / 6) + 5
    and "**So leave no large hole in your list. Adding candidates only raises the limit. A hole takes the limit away.**"
    in c.text,
)
# the lab of 5.4: which splitter it is, and what the lower panel shows
c.holds(
    "the lab's splitter has the coin and its mirror image on the list, as the lab's own note says",
    "This splitter has two candidates: the coin itself, and the same coin with heads and tails swapped. So the true coin is always on its list."
    in c.text
    and "The splitter knows that it is this coin or the same coin with heads and tails swapped"
    in c.raw,
)
c.holds(
    "the lower panel is the log of the gap on average over all games, which is what the shortfalls add up to (5.3 says so)",
    "The lower panel shows the log of the gap, on average over all games: what the shortfalls have added up to so far."
    in c.text
    and "It is what the shortfalls add up to on average" in c.text,
)
# every setting of the lab's two sliders: the coins 51% to 90%, and the 13 lengths of game that it reads
below = [
    math.log(run["typical"]) - run["mean log"]
    for run in (
        learn(n, p)
        for p in (round(0.51 + i / 100, 2) for i in range(40))
        for n in (
            10,
            20,
            50,
            100,
            200,
            500,
            1000,
            2000,
            5000,
            10_000,
            20_000,
            50_000,
            100_000,
        )
    )
]
kit5 = (REPO / "series/favorable-games/widgets/favkit.js").read_text()
c.holds(
    f"the learner's lower line runs a little below the log of its typical gap, at all {len(below)} settings of the lab ({min(below):.3f} to {max(below):.2f})",
    len(below) == 520
    and 0 < min(below)
    and max(below) < 0.5
    and "LEARNER_PS = Array.from({ length: 40 }, (_, i) => Math.round(51 + i) / 100)"
    in kit5
    and "READ_TOSSES = [10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000]"
    in kit5
    and "The learner's line runs a little below the log of its gap above: this line is the average of all games, and the thick line above is the gap in the middle."
    in c.text
    and "(Our $\\log$ is the natural logarithm.)" in c.text,
)
c.prose(
    "The splitter's line climbs to <> and then stays there. Why <>? Because the splitter's gap comes closer and closer to <>, and $\\log 2 = <>$.",
    math.log(2),
    math.log(2),
    2,
    math.log(2),
)
c.prose("So the splitter's line gets to <> much later", math.log(2))


def pair_gap(n, h, p=P):
    """Kelly's money over the money of the lab's splitter, who has the coin and its mirror image on the list."""
    return 2 / (1 + math.exp(min((2 * h - n) * math.log((1 - p) / p), 700)))


c.holds(
    "the lab's splitter: in no game is the gap above 2, and in the typical game it is 2.000 from 1,000 tosses on; the subtitle, the description and the heading say that it stops at 2",
    all(
        pair_gap(n, h, p) <= 2
        for p in (0.51, 0.6, 0.9)
        for n in (10, 100, 1000)
        for h in range(n + 1)
    )
    and all(round(pair_gap(n, round(n * P)), 3) == 2 for n in (1000, 10_000, 100_000))
    and pair_gap(10, 6) < 1.5
    and math.isclose(
        pair_gap(10, 7),
        money(kelly_for(0.6), tossed)
        / ((money(kelly_for(0.6), tossed) + money(kelly_for(0.4), tossed)) / 2),
    )
    and "The splitter's gap to Kelly stops at 2, and the learner's goes on." in c.text
    and "In a lab the splitter's gap stops at 2, and the learner's goes on growing."
    in c.text
    and "## The splitter's gap stops at 2, and the learner's goes on" in c.raw,
)
c.holds(
    "on both panels of the lab every step to the right is ten times as many tosses: the labels are 1, 10, …, 100,000 at equal distances",
    "On both panels every step to the right is ten times as many tosses." in c.text
    and 'for (let e = 0; e <= X_HI; e++) text(svg, x(e), h - B + 16, (10 ** e).toLocaleString("en-US"));'
    in c.raw
    and "const xAt = (n) => x(Math.log10(n));" in c.raw
    and "const X_HI = 5;" in c.raw,
)
# the reason for the limit, in the open text
h101, gap101, _ = list_logs(1000, 100)
c.holds(
    "one of the 101 gamblers is Kelly with 1/101 of the dollar, so the gap never gets above 101",
    gap101.max() <= math.log(101) + 1e-9
    and "One of the splitter's 101 gamblers is Kelly: the gambler for the true coin, who started with 1/101 of your dollar. So you always hold at least 1/101 of what Kelly holds, and the gap never gets above 101, the length of the list."
    in c.text,
)
c.prose("With <> candidates the limit is <>.", 1001, 1001)
S1001 = list_stats(100_000, 1000)
c.holds(
    "a longer list plays like the learner for longer, and its limit is higher: after 100,000 tosses 1,001 candidates still have the learner's gap, twice the 101 at which the shorter list stopped, and no game of theirs is past 1,001",
    abs(S1001["typical"] - S1001["learner"]) < 0.02
    and S1001["learner"] - S101[100_000]["typical"] > 0.5
    and math.log(101) < S1001["typical"] <= math.log(1001)
    and list_logs(100_000, 1000)[1].max() <= math.log(1001) + 1e-9
    and "The longer the list, the longer its splitter plays like the learner. But the gambler for the true coin starts with a smaller share of your money, so the limit is higher."
    in c.text,
)
c.holds(
    "summary 1: the learner and the 101 candidates have nearly the same typical gap up to 20,000 tosses, and no longer at 50,000",
    all(
        abs(S101[n]["typical"] - S101[n]["learner"]) < 0.03
        for n in (1000, 10_000, 20_000)
    )
    and S101[50_000]["learner"] - S101[50_000]["typical"] > 0.3
    and "and the two have nearly the same typical gap for the first 20,000 tosses."
    in c.text,
)
# how several gamblers' bets become one stake: the page's own function, and one head on the list of 101
held_hht = [
    0.5 * 1.2 * 1.2 * 0.8,
    0.5 * 0.8 * 0.8 * 1.2,
]  # the gamblers for 60% and 40% after H, H, T
c.holds(
    "the splitter's stake is the average of the gamblers' stakes, weighted by their money: 4% after H, H, T, and a stake below 0 is on tails",
    "return sum(bets) / sum(holds)" in c.raw
    and "Its stake is the average of their stakes, weighted by the money that each one holds. (A stake below 0 is a bet on tails.)"
    in c.text
    and math.isclose(
        pair("HHT"), (held_hht[0] * 0.2 + held_hht[1] * -0.2) / sum(held_hht)
    )
    and math.isclose(pair("HHT"), 0.04)
    and kelly_for(0.4)("") < 0,
)
c.holds(
    "after one head the 101 candidates stake 34.0%, and after our ten tosses they agree with the learner to three decimals",
    round(100 * many("H"), 1) == 34.0
    and "With the 101 candidates of this page the same sum gives 34.0%." in c.text
    and f"{many(tossed):.3f}" == f"{laplace(tossed):.3f}"
    and "After our ten tosses the learner stakes what a splitter with 101 candidates stakes, to three decimals,"
    in c.text,
)

# 5.5: the costs in tosses, the verdict table, and luck
c.prose(
    "All the mistakes that the fast gambler ever makes cost only eight tosses together."
)
c.holds("eight tosses together", round(fast_limits[0] / BEST) == 8)
c.holds(
    "the slow gambler pays another nine or ten tosses whenever the game gets ten times as long",
    all(
        8.5 < (sums["slow"][10 * n - 1] - sums["slow"][n - 1]) / BEST < 10.5
        for n in (10, 100, 1000, 10_000)
    )
    and "pays another nine or ten tosses whenever the game gets ten times as long"
    in c.text,
)
verdict = c.table("tbl-verdict")
c.holds("tbl-verdict has six gamblers", len(verdict) == 6)
c.cell("tbl-verdict: 30%", shortfall(0.3), verdict[0][1])
c.cell("tbl-verdict: a miss", shortfall(0), verdict[1][1].split()[0])
c.holds("tbl-verdict: the learner", verdict[2][1] == "about $1/(2k)$ on average")
c.cell("tbl-verdict: slow", 0.16 / 1.92, verdict[3][1].split("$")[1].split("/")[0])
c.cell("tbl-verdict: fast", 0.16 / 1.92, verdict[4][1].split("$")[1].split("/")[0])
c.cell("tbl-verdict: the fast sum", fast_limits[0], verdict[4][2])
c.cell("tbl-verdict: the splitter's sum", math.log(2), verdict[5][2].split()[0])
c.holds(
    "tbl-verdict: infinity goes with no limit, a finite sum with settling",
    all((row[2] == "infinity") == (row[3] == "grows without limit") for row in verdict)
    and all(row[3].startswith("settles") for row in verdict[4:]),
)
h_ = np.arange(1001)
splitter_mean = float(np.sum(binom.pmf(h_, 1000, P) * np.log(split_gaps(1000, Q)[1])))
c.holds("the splitter's costs add up to log 2", abs(splitter_mean - math.log(2)) < 1e-3)
c.prose(
    "The slow gambler stakes <>% on it, and on average that costs <>. But a head takes <> away from the log of the gap, and a tail adds <>.",
    100 * slow(1000),
    shortfall(slow(1000)),
    math.log((1 + slow(1000)) / 1.2),
    math.log(0.8 / (1 - slow(1000))),
    about=True,
)
c.holds(
    "both are more than a hundred times as large as the cost",
    math.log((1 + slow(1000)) / 1.2) > 100 * shortfall(slow(1000))
    and math.log(0.8 / (1 - slow(1000))) > 100 * shortfall(slow(1000)),
)

# 5.5: the exercise with the learner who stops counting
c.prose(
    r"After 1,000 tosses the next toss costs about $\frac{1}{2 \times 1{,}000} = <>$ on average.",
    1 / 2000,
)
c.holds("... and exactly almost the same", abs(cost(1000) - 0.0005) < 2e-5)
c.prose(
    r"The next 99,000 tosses cost about $99{,}000 \times 0.0005 = <>$, and that is $49.5/0.0823 = <>$ tosses.",
    99_000 * 0.0005,
    round(49.5 / 0.0823),
)
c.prose("every doubling of the game costs <>", 0.5 * math.log(2))
goes_on = 0.5 * math.log(100)
c.prose(
    "From 1,000 tosses to 100,000 the game doubles between six and seven times, and that makes about <>, or <> tosses.",
    goes_on,
    round(2.3 / 0.0823),
)
c.holds("between six and seven doublings", 6 < math.log2(100) < 7)
c.holds("more than twenty times as much", 49.5 / goes_on > 20)

# 5.7: the advice in tosses
cost_rows = c.table("tbl-costs")
c.holds("tbl-costs has six rows", len(cost_rows) == 6)
for row, of in zip(
    cost_rows,
    (
        lambda n: behind(n, 0.19),
        lambda n: split_logs(n) / BEST,
        lambda n: list_stats(n, 100)["typical"] / BEST,
        lambda n: L5_behind[n],
        lambda n: behind(n, 0.3),
        lambda n: list_stats(n, 4)["typical"] / BEST,
    ),
):
    for n, printed in zip((1000, 100_000), row[1:]):
        c.cell(f"tbl-costs: {row[0]}, after {n}", of(n), printed, about=True)
c.prose(
    "On the 60% coin, 19% on every toss puts you <> tosses behind after 1,000 tosses. But 30% on every toss puts you <> behind.",
    behind(1000, 0.19),
    round(behind(1000, 0.3)),
)
c.prose(
    "With two coins on your list Kelly never gets to be twice as rich as you, and with a hundred coins never more than a hundred times. (On the 60% coin that is at most about <> tosses, and about <>.)",
    round(math.log(2) / BEST),
    round(math.log(100) / BEST),
)
c.holds(
    "after 100,000 tosses the learner and the gambler at 19% are about equally far behind",
    abs(L5_behind[100_000] / behind(100_000, 0.19) - 1) < 0.05,
)


# --- the notation pass (Ravi, 2026-12-21) -----------------------------------------------
# Kelly's money is z_n(h; f^*); every page says who decides what; no old form is left.
for snippet in (
    r"\frac{S_n^*}{S_n} = \frac{z_n(N_n; f^*)}{z_n(N_n; f)}",
    r"**Who decides what.** You decide your stakes. The coin gives $p$, and with it Kelly's stake $f^*(p)$.",
    r"**Who decides what.** You decide the stake of every toss, $f_k$, and here it follows the clock.",
    "**Who decides what.** You decide your stake, 30% here, and the helper's stake is fixed by yours and Kelly's",
    "**Who decides what.** You decide the split: half of your dollar to each gambler, once, before the first toss.",
    r"**Who decides what.** The learner decides only the rule: stake $2G_n - 1$ on toss $n + 1$",
    "**Who decides what.** You decide the list and split your dollar evenly over it, once.",
):
    c.prose(snippet)
# 5.2: at even money a stake f1 on heads and f2 on tails is one stake f1 - f2 on heads
for f1, f2 in ((0.3, 0.1), (0.25, 0.25), (0.05, 0.4)):
    c.holds(
        f"5.2: heads {f1}, tails {f2} is one stake {f1 - f2:+.2f} on heads",
        math.isclose(1 - f1 - f2 + 2 * f1, 1 + (f1 - f2))
        and math.isclose(1 - f1 - f2 + 2 * f2, 1 - (f1 - f2)),
    )
for old in (
    r"\\mu\(f\)",
    r"\\sigma\(f\)",
    r"g\(N_n\)",
    r"(?<![a-z_])g\(h\)",
    r"g\^\*",
    r"\\mu\(0\.\d+\)",
    r"\\mu\(-1/3\)",
    r"\\mu\(f\^\*\)",
    r"\\sigma\(f\^\*\)",
    r"\\mu\(2G_n - 1\)",
    r"f\^\* = p - q",
):
    c.holds(f"no Part 5 page writes {old}", not re.search(old, c.raw))
for slug in PAGES:
    page = Checker(slug)
    if "{#tbl-n}" not in page.raw:
        continue
    head = page.raw.split("{#tbl-n}")[0].rsplit("\n\n", 2)[-2]
    if "In letters" not in head:
        continue
    for row in page.table("tbl-n"):
        c.holds(
            f"{slug} tbl-n letters column has no decimals: {row[1][:40]}",
            not re.search(r"\d\.\d", row[1]),
        )

c.finish()
