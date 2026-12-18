"""Recompute every number that Part 5 writes by hand, and test its claims.

The lab's numbers are checked by widgets/check_part5.mjs.
"""

import math
import random
from itertools import product

import numpy as np
from prosecheck import Checker, num
from scipy.integrate import quad
from scipy.stats import binom, norm

c = Checker("favorable-games-magnitude")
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
near = float(np.sum(binom.pmf(h, 1000, P)[np.abs(2 * (h + 1) / 1002 - 1.2) <= 0.04]))
c.prose(
    "After 1,000 tosses you usually stake between 16% and 24%, and that is close to Kelly's 20%."
)
c.holds(f"usually: in {near:.0%} of all games", near > 0.75)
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
    r"the gap at the end is $1.2 \times 0.8 \times 1.2 \times 1.2 = <>$",
    1.2 * 0.8 * 1.2 * 1.2,
)
c.holds(
    "the missed tosses were a head, a tail, a head and a head",
    missed == [1.2, 0.8, 1.2, 1.2],
)


def typical_kelly(n):
    """The Kelly gambler in the middle after n tosses of the 60% coin."""
    h = np.arange(n + 1)
    return median(1.2**h * 0.8 ** (n - h), binom.pmf(h, n, P))


c.prose(
    r"For 10 tosses that is $10 \times 0.0201 = <>$, and the money is $e^{0.201} = <>$ dollars. So after 10 missed tosses, the gap in the middle game is <>.",
    10 * BEST,
    math.exp(10 * BEST),
    typical_kelly(10),
)
c.prose(
    "After 100 missed tosses the typical gap is <>,",
    typical_kelly(100),
)
c.prose("and after 200 it is <>.", typical_kelly(200), about=True)
doubles = [2**e for e in range(40) if 2**e <= 10**6]
c.prose("Among the first million tosses they miss only <>.", len(doubles))
c.prose("After a million tosses the typical gap is only <>", typical_kelly(20))
c.prose("a number with <> digits", len(str(2**99)))
c.holds("the hundredth miss is toss 2^99", [2**e for e in range(100)][99] == 2**99)

# --- the shortfall -------------------------------------------------------------------------------
c.prose("is multiplied by $1.2/1.3 = <>$, and it gets smaller", 1.2 / 1.3)
c.prose("is multiplied by $0.8/0.7 = <>$, and it gets larger", 0.8 / 0.7)
c.prose(
    r"A head adds $\log(1.2/1.3) = <>$ to the log of the gap, and a tail adds $\log(0.8/0.7) = <>$",
    math.log(1.2 / 1.3),
    math.log(0.8 / 0.7),
)
c.prose(r"0.6 \times (<>) + 0.4 \times <> = <> .", -0.0800, 0.1335, shortfall(0.3))
c.holds("the printed sum is right", abs(0.6 * -0.0800 + 0.4 * 0.1335 - 0.0054) < 5.1e-5)
c.prose(
    "This gives <> for a stake of 20%, and <> for a stake of 30%. The difference is <>.",
    BEST,
    growth(0.3),
    shortfall(0.3),
)
c.prose(r"Here $\mu^*$ is the best growth rate, the <> that belongs", BEST)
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
c.prose(
    "the two together cost $<> + <> = <>$ on average.",
    shortfall(0.3),
    shortfall(0.1),
    shortfall(0.3) + shortfall(0.1),
)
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
c.prose("Turn the log back into a factor: $e^{0.0054} = <>$.", math.exp(0.0054))
c.holds("about half a percent per toss", abs(math.exp(shortfall(0.3)) - 1.005) < 0.0005)
c.prose(r"it is $1{,}000 \times 0.0054 = <>$", 1000 * shortfall(0.3))
middle = 600 * math.log(1.2 / 1.3) + 400 * math.log(0.8 / 0.7)
c.prose(r"is $600 \times (-0.0800) + 400 \times 0.1335 = <>$", middle)
c.holds(
    "the printed inputs give the same", abs(600 * -0.0800 + 400 * 0.1335 - 5.4) < 0.051
)
c.holds("the middle game has 600 heads", median(h, binom.pmf(h, 1000, P)) == 600)
c.prose("which is about <>.", 220)
c.holds("about 220", abs(math.exp(middle) - 220) < 5 and abs(math.exp(5.4) - 220) < 5)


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
c.prose(r"about $0.16/(1.92\,k) = <>/k$", 0.16 / 1.92)
c.prose("so the shortfall is about $<>/k^2$", 0.16 / 1.92)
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
c.prose(r"and $\log 2 = <>$. So after $n$ terms", math.log(2))
c.holds(
    "doubling the number of terms adds about 0.7",
    all(
        abs(sum(1 / j for j in range(2**e, 2 ** (e + 1))) - 0.7) < 0.03
        for e in range(3, 15)
    ),
)
c.holds(
    "the harmonic sum is log n plus a number between 0 and 1",
    0 < np.sum(1 / k) - math.log(10**6) < 1,
)
c.prose("Every missed toss has a shortfall of <>", shortfall(0))
c.prose(r"and the gap stays at $1.2/2 = <>$ for ever", 1.2 / 2)
c.prose(
    r"this is $\mu(0.3) = <>$. If they have chosen 10%, it is $\mu(0.1) = <>$.",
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


c.prose("because $1.2/0.8 = <>$", 1.2 / 0.8)
c.prose("the heads gambler has $1.5^{10} = <>$ times as much", 1.5**10, about=True)
c.prose(r"your stake is $\frac{58 - 1}{58 + 1} \times 20\% = <>$", split_stake(10))
c.holds("the printed fraction gives the same", abs(57 / 59 * 0.2 - 0.193) < 5e-4)
c.prose("they are typically twenty ahead, and then your stake is <>.", split_stake(20))
for n, ahead in ((50, 10), (100, 20)):
    k = np.arange(n + 1)
    c.holds(
        f"heads are typically {ahead} ahead after {n} tosses",
        median(2 * k - n, binom.pmf(k, n, P)) == ahead,
    )
k = np.arange(1, 10**6 + 1)
c.holds(
    "the splitter is about a hundredth of a point off, and the learner needs more than 60 million tosses",
    0.005 < 100 * (0.2 - split_stake(20)) < 0.015
    and (0.98 / (0.2 - split_stake(20))) ** 2 > 60e6,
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
for (toss, side, bet, cost_, money_, theirs, lead), played in zip(
    c.table("tbl-learner-game"), c.table("tbl-splitter")[1:]
):
    c.holds(
        f"tbl-learner-game {toss}: the same toss",
        (toss, side) == (played[0], played[1]),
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
c.prose(
    "On the 60% coin that is a bad mistake, and it costs you <>.", shortfall(-1 / 3)
)
c.holds("before toss 4: two heads in three tosses, guess 3/5", past[:3].count("H") == 2)
c.prose(
    "After eight tosses your shortfalls add up to <>, and Kelly is <> times as rich as you.",
    spent,
    kelly / mine,
)
c.holds("the printed shortfalls add up to 0.22", f"{printed_sum:.2f}" == "0.22")

typical, total = {}, {}
for tosses, added, lead in c.table("tbl-learner"):
    n = int(num(tosses))
    pmf, _, log_l = learner(n)
    typical[n], total[n] = (
        math.exp(median(log_l, pmf)),
        float(np.sum(pmf * log_l)),
    )
    c.cell(f"tbl-learner {n}: sum", total[n], added)
    c.cell(f"tbl-learner {n}: typical lead", typical[n], lead)
rows = [10, 100, 1000, 10_000, 100_000]
c.holds(
    "from row to row the sum goes up by a little more than 1",
    all(1 < total[b] - total[a] < 1.2 for a, b in zip(rows, rows[1:])),
)
c.holds(
    "from row to row the typical lead gets about three times as large",
    all(2.9 < typical[b] / typical[a] < 3.3 for a, b in zip(rows, rows[1:])),
)
c.prose(
    "After 1,000 tosses Kelly is typically <> times as rich as you,",
    typical[1000],
    about=True,
)
c.prose(
    "and after 100,000 tosses <> times. There is no sign",
    typical[100_000],
    about=True,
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
c.prose(r"$\sqrt{n \times 0.6 \times 0.4} = <>\sqrt{n}$", math.sqrt(0.24))
c.prose(
    "the share of heads is usually about $<>/\\sqrt{n}$ away from 60%", math.sqrt(0.24)
)
c.prose(
    "That is <> points after 100 tosses, and half a point after 10,000.",
    100 * 0.49 / 10,
)
c.prose("by about $<>/\\sqrt{n}$.", 2 * math.sqrt(0.24))
c.prose("The square of $0.98/\\sqrt{n}$ is $<>/n$", 0.98**2)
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
c.prose(
    "So the fixed number is about $<>$.)",
    total[10_000] - 0.5 * math.log(10_000),
)
c.holds(
    "the fixed number is about -0.7 from 100 tosses on, and close to it at 10",
    all(abs(total[n] - 0.5 * math.log(n) + 0.7) < 0.1 for n in rows),
)
c.prose(
    r"$\frac12 \log n$ is <>, and @tbl-learner has <>.",
    0.5 * math.log(1000),
    total[1000],
)
c.prose(
    r"the typical gap is about $<>\sqrt{n}$. Ten times",
    typical[100_000] / math.sqrt(100_000),
)
c.prose(r"about $\sqrt{10} = <>$ times as large", math.sqrt(10))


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
c.prose(
    r"the 0.96 is $4 \times 0.6 \times 0.4$ and the 1.92 is $8 \times 0.6 \times 0.4$"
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
    r"a chance of about $0.399/(0.49\sqrt{n}) = <>/\sqrt{n}$, and the gap is never more than about $n$ times that, $<>\sqrt{n}$.",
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
c.prose(r"a factor of ten adds about $\frac12 \log 10 = <>$", 0.5 * math.log(10))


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
c.prose("and so the stake is again <>.", pair(tossed))
c.holds("heads are four ahead", tossed.count("H") - tossed.count("T") == 4)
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
u, v = 1.3 / 1.2, 0.7 / 0.8
z = P * math.sqrt(u) + Q * math.sqrt(v)
half = 1.2 * math.sqrt(u) / z - 1
extra = 1 / z**2
c.prose(
    "A head multiplies the gap by <>, and a tail multiplies it by <>. Both",
    1 / u,
    1 / v,
)
c.prose(r"\quad <> = <> \times <> , \qquad", 1 / u, 1 / u / extra, extra)
c.prose(r"\quad <> = <> \times <> .", 1 / v, 1 / v / extra, extra)
c.prose(
    "**The helper.** Where do the two numbers <> and <> come from?",
    1 / u / extra,
    1 / v / extra,
)
c.holds(
    "the printed products are right to four decimals",
    f"{0.9206 * 1.0027:.4f}" == "0.9231" and f"{1.1398 * 1.0027:.4f}" == "1.1429",
)
c.prose("and always stakes <>. That is almost exactly halfway", half)
c.holds("almost exactly halfway between 30% and 20%", abs(half - 0.25) < 0.001)
c.holds(
    "one toss moves the log of the lead over the helper about half as far",
    all(
        0.45
        < math.log(a / (1.2 if up else 0.8)) / math.log(b / (1.2 if up else 0.8))
        < 0.55
        for up, a, b in ((True, 1 + half, 1.3), (False, 1 - half, 0.7))
    ),
)


def result(cell):
    """The number after the last equals sign of a cell."""
    return cell.split("=")[-1].strip(" $")


helper, square, ours, quotient = c.table("tbl-interest")
for side, to_helper, to_ours in (
    (1, 1.2 / (1 + half), 1.2 / 1.3),
    (2, 0.8 / (1 - half), 0.8 / 0.7),
):
    c.cell(f"tbl-interest {side}: helper", to_helper, result(helper[side]))
    c.cell(f"tbl-interest {side}: square", to_helper**2, square[side])
    c.cell(f"tbl-interest {side}: our gambler", to_ours, ours[side])
    c.cell(f"tbl-interest {side}: quotient", to_ours / to_helper**2, quotient[side])
    c.holds(
        f"tbl-interest {side}: the printed numbers give the same quotient",
        f"{num(ours[side]) / num(square[side]):.4f}" == quotient[side],
    )
c.holds(
    "the printed stake gives the printed numbers",
    f"{1.2 / 1.25067:.5f}" == result(helper[1])
    and f"{0.8 / 0.74933:.5f}" == result(helper[2]),
)
c.holds(
    "the quotient is exactly the same after a head and after a tail",
    abs((1.2 / 1.3) / (1.2 / (1 + half)) ** 2 - (0.8 / 0.7) / (0.8 / (1 - half)) ** 2)
    < 1e-12,
)
c.prose("it makes the gap <> larger.", extra - 1)
c.prose(
    "After 1,000 tosses the interest has multiplied the gap by about <>,",
    extra**1000,
    about=True,
)
c.prose("and after 10,000 tosses by about 400 billion")
c.holds(
    "about 400 billion",
    3.8e11 < extra**10_000 < 4.2e11 and 3.8e11 <= 1.00267**10_000 < 4.2e11,
)
c.prose(
    "the interest of the 30% stake is <> per toss. That is half of its shortfall, <>,",
    math.log(extra),
    shortfall(0.3),
)
c.prose(r"is $0.6 \times 1.3/1.2 + 0.4 \times 0.7/0.8 = <>$", P * u + Q * v)
c.prose(r"0.4 \times \sqrt{0.7/0.8} = <> ,", z)
c.prose(
    "That gives <> and <>, and now the mean is 1 again",
    math.sqrt(u) / z,
    math.sqrt(v) / z,
)
c.prose(
    "because $1.25067/1.2 = <>$ and $0.74933/0.8 = <>$",
    math.sqrt(u) / z,
    math.sqrt(v) / z,
)
c.holds(
    "the printed quotients of the helper",
    f"{1.25067 / 1.2:.5f} {0.74933 / 0.8:.5f}" == "1.04222 0.93666",
)
c.prose("$1/0.998666^2 = <>$", extra)


def leak(f, p=P):
    a, b = (1 + f) / (2 * p), (1 - f) / (2 * (1 - p))
    return -2 * math.log(p * math.sqrt(a) + (1 - p) * math.sqrt(b))


cost_row, leak_row = c.table("tbl-leak")
for stake, printed, out in zip(
    (0, 0.1, 0.3, 0.5, 0.9, 0.97, 1.0), cost_row[1:], leak_row[1:]
):
    if printed == "infinite":
        c.holds("only the bet of everything has an infinite shortfall", stake == 1.0)
    else:
        c.cell(f"tbl-leak {stake}: shortfall", shortfall(stake), printed)
    c.cell(f"tbl-leak {stake}: interest", leak(stake), out)
grid = [f for f in np.linspace(-0.999999, 0.999999, 200_001) if abs(f - 0.2) > 1e-4]
c.holds(
    "the interest is at least 0.33 times the shortfall, or 0.33 when the shortfall is above 1",
    all(leak(f) >= 0.33 * min(shortfall(f), 1) for f in grid),
)
c.holds(
    "near 20% the interest is about half the shortfall",
    all(
        0.45 < leak(f) / shortfall(f) < 0.55
        for f in (0.0, 0.1, 0.15, 0.19, 0.21, 0.3, 0.4)
    ),
)
c.holds(
    "far from 20% it is a smaller part",
    leak(0.99) / shortfall(0.99) < leak(0.9) / shortfall(0.9) < 0.45,
)
c.holds("every stake but Kelly's brings interest", all(leak(f) > 0 for f in grid))
c.holds(
    "1 and 3: the square of the mean is 4, the mean of the squares 5",
    ((1 + 3) / 2) ** 2 == 4 and (1 + 9) / 2 == 5,
)


def halfway(strategy):
    """The halfway gambler of a strategy."""

    def new(past):
        f = strategy(past)
        a, b = (1 + f) / 1.2, (1 - f) / 0.8
        return 1.2 * math.sqrt(a) / (P * math.sqrt(a) + Q * math.sqrt(b)) - 1

    return new


draw = random.Random(5)
made_up = []
for _ in range(25):
    table = {}

    def made(past, table=table):
        return table.setdefault(past, draw.uniform(-0.95, 0.95))

    made_up.append(made)


def ratio(strategy, past):
    return money(strategy, past) / money(kelly_for(0.6), past)


c.holds(
    "strategies that look back: the lead is the lead over the helper squared, times all the interest",
    all(
        abs(
            ratio(s, w)
            / (
                ratio(halfway(s), w) ** 2
                * math.exp(-sum(leak(s(w[:j])) for j in range(len(w))))
            )
            - 1
        )
        < 1e-9
        for s in made_up
        for w, _ in ways(6)
    ),
)

# --- a finite sum --------------------------------------------------------------------------------
c.prose(r"These games alone add nearly $0.1 \times 70 = <>$ to the mean.", 0.1 * 70)
c.prose("So the other games must pull it down by nearly <>.", 0.1 * 70 - 5)
c.prose(
    r"wait until the log is above 700 in place of 70, and $0.01 \times 700$ is 7 again"
)
c.prose(
    "Then the gap is $1/3$, and its log is $<>$. So this game pulls with <>.",
    math.log(1 / 3),
    math.log(3),
)
c.holds("0.1 x 70 is more than 5 + 1", 0.1 * 70 > 5 + 1)
c.holds("700 does the same for one game in a hundred", round(700 * 0.01, 9) == 7)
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
    "the shortfalls add up to <>, and in the middle game the gap is about $e^{2.16} = <>$",
    100 * (best70 - growth(0.2, 0.7)),
    math.exp(100 * (best70 - growth(0.2, 0.7))),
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
c.prose(
    r"Your guess is $(2 + 1)/(3 + 2) = 3/5$. So you stake $2 \times 3/5 - 1 = <>$",
    laplace("HHT"),
)
c.holds(
    "from toss 1,000,000 to 2,000,000 the costs add up to half of log 2",
    abs(sum(1 / (2 * j) for j in range(10**6, 2 * 10**6)) - 0.5 * math.log(2)) < 1e-6,
)
c.prose(
    r"= \frac12 \log 2 = <>$. That multiplies the gap by about $e^{0.35} = <>$.",
    0.5 * math.log(2),
    math.sqrt(2),
)

# --- the last table, and the closer --------------------------------------------------------------
table = {row[0]: row for row in c.table("tbl-all")}


def row_of(start):
    return next(cells for what, cells in table.items() if what.startswith(start))


c.cell("tbl-all: 30%", shortfall(0.3), row_of("You always")[1])
c.cell("tbl-all: a missed toss", shortfall(0), row_of("You sit out")[1].split()[0])
c.cell("tbl-all: 20% + 40%/k", sums["fast"][-1], row_of("You are the fast")[2])
c.cell(
    "tbl-all: sitting out 1, 2, 4, 8",
    shortfall(0),
    row_of("You sit out")[2].split("infinity: ")[1].split()[0],
)
c.cell("tbl-all: the splitter", math.log(2), row_of("You split")[2].split()[0])


def typical_in(start):
    """The factor that the last column gives for the gap after 1,000 tosses."""
    return row_of(start)[3].split("typically ")[1].split()[0]


middle = median(
    np.arange(1001) * math.log(1.2 / 1.3)
    + (1000 - np.arange(1001)) * math.log(0.8 / 0.7),
    binom.pmf(np.arange(1001), 1000, P),
)
missed = sum(1 for i in range(1, 1001) if i & (i - 1) == 0)
c.cell(
    "tbl-all: 30%, the gap after 1,000 tosses",
    round(math.exp(middle) / 10) * 10,
    typical_in("You always"),
)
c.cell("tbl-all: the learner's gap", round(typical[1000]), typical_in("You learn"))
c.cell("tbl-all: ten missed tosses", typical_kelly(missed), typical_in("You sit out"))
closer = next(line for line in c.raw.splitlines() if line.startswith("Guess. Better."))
c.holds("the closer has 8 to 12 words", 8 <= len(closer.split()) <= 12)
c.holds("nothing happens 'in the mean'", "in the mean" not in c.text)

c.finish()
