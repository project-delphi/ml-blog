"""Recompute the numbers that Part 7 writes by hand.

.venv-favorable-games/bin/python series/favorable-games/checks/part7_prose.py [-v]

The short games are worked out in fractions, twice: with the tickets of the post, and with a
program of its own that tries every bet and has never heard of tickets. The long games count
tails with exact binomial sums. The lab is checked by widgets/check_part7.mjs.
"""

import math
import re
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import comb
from pathlib import Path

import numpy as np
from favgames import dp
from prosecheck import Checker, num
from scipy.stats import binom

c = Checker("favorable-games-sawtooth")
EDITION = (Path(__file__).resolve().parents[1] / "edition/index.qmd").read_text()
P = F(3, 5)
GOAL = 1000


# --- two ways to the best chance -----------------------------------------------------------
def chance_of(seq, p=P):
    return math.prod(p if s == "H" else 1 - p for s in seq)


def sequences(n):
    """All sequences of n tosses, the likeliest first, as the post buys them."""
    return sorted(
        ("".join(s) for s in product("HT", repeat=n)), key=lambda s: s.count("T")
    )


def by_tickets(money, n, p=P, goal=GOAL):
    return sum(chance_of(s, p) for s in sequences(n)[: int(F(money) * 2**n / goal)])


@cache
def by_trying(money, n, p=P, goal=GOAL, step=25):
    """The best chance when every bet in steps is tried. No tickets in here."""
    if money >= goal:
        return F(1)
    if n == 0:
        return F(0)
    return max(after_bet(money, b, n, p, goal, step) for b in range(0, money + 1, step))


def after_bet(money, bet, n, p=P, goal=GOAL, step=25):
    return p * by_trying(money + bet, n - 1, p, goal, step) + (1 - p) * by_trying(
        money - bet, n - 1, p, goal, step
    )


for n in range(1, 5):
    for money in range(0, GOAL, 25):
        a, b = by_tickets(money, n), by_trying(money, n)
        c.holds(
            f"tickets and trying agree: ${money}, {n} tosses",
            a == b == dp.phi(P, n, F(money, GOAL)),
        )


def stones(n, goal=GOAL):
    """What an allowance of 0, 1, ..., n tails costs with n tosses left."""
    return [sum(comb(n, i) for i in range(j + 1)) * F(goal, 2**n) for j in range(n + 1)]


def rule(money, n, goal=GOAL):
    """Breiman's bet: the distance to the nearest stone of the next row, $0 included."""
    return min(abs(F(money) - s) for s in [F(0), *stones(n - 1, goal)])


def play(money, tosses, bet=rule):
    """Follow a rule along one sequence of tosses."""
    amounts = [F(money)]
    for i, t in enumerate(tosses):
        b = bet(amounts[-1], len(tosses) - i)
        amounts.append(amounts[-1] + (b if t == "H" else -b))
    return amounts


# --- the top -------------------------------------------------------------------------------
front = c.raw.split("---")[1]
c.holds(
    "front matter: 60% and 64.8%",
    "a chance of 60%" in front and "a chance of 64.8%" in front,
)
c.prose("That works with a chance of <>.", 0.6)
c.prose(
    "they hold only $500 \\times 1.2^3 = <>$ dollars at the end.", 500 * F(6, 5) ** 3
)
c.prose(
    "There is a way to bet that gets you to \\$1,000 with a chance of <>, and no strategy has a better chance.",
    by_trying(500, 3),
)
c.holds(
    "Kelly can't make it in three tosses",
    500 * F(6, 5) ** 3 < GOAL and dp.phi_star(P, 3, F(1, 2)) == 0,
)

# --- tickets -------------------------------------------------------------------------------
c.prose(
    "Three tosses can come out in eight ways: HHH, HHT, HTH, HTT, THH, THT, TTH and TTT."
)
c.holds(
    "these are the eight",
    {"HHH", "HHT", "HTH", "HTT", "THH", "THT", "TTH", "TTT"} == set(sequences(3)),
)
c.prose("you need \\$<> before this toss.", 500)
c.prose(
    "you need \\$<> before it. - **The first toss has to be a head.** To hold \\$250 after it, you need \\$<> before it.",
    250,
    125,
)
c.holds("an eighth of the goal", F(GOAL, 8) == 125 and 125 * 2**3 == GOAL)
rows = c.table("tbl-tickets")
total_cost, total_chance = 0, F(0)
for row, tails in zip(rows, range(4), strict=True):
    group = [s for s in sequences(3) if s.count("T") == tails]
    c.holds(
        f"tbl-tickets row {tails}: the sequences",
        sorted(row[0].split(", ")) == sorted(group),
    )
    c.cell(
        f"tbl-tickets row {tails}: chance",
        float(chance_of(group[0])),
        row[1].strip("$").split("=")[1].strip(),
    )
    total_cost += 125 * len(group)
    total_chance += sum(map(chance_of, group))
    c.cell(f"tbl-tickets row {tails}: cost", total_cost, row[2])
    c.cell(f"tbl-tickets row {tails}: chance so far", float(total_chance), row[3])
c.prose("0.216 + 3 \\times 0.144 = <> .", 0.648)
first_toss = [s for s in sequences(3) if s[0] == "H"]
c.holds(
    "everything on the first toss wins with HHH, HHT, HTH and HTT",
    sorted(first_toss) == ["HHH", "HHT", "HTH", "HTT"],
)
c.holds("and that is 60%", sum(map(chance_of, first_toss)) == P)
c.prose(
    "But one of them is HTT, with a chance of only <>. For the same price you could have had THH, with a chance of <>.",
    chance_of("HTT"),
    chance_of("THH"),
)
c.holds(
    "that is the whole difference",
    by_trying(500, 3) - P == chance_of("THH") - chance_of("HTT"),
)
c.prose("w \\times \\frac18 \\times 1{,}000 = w \\times <> \\text{ dollars.}", 125)
c.holds("w is at most 4", F(500, 125) == 4)
c.prose(
    "So your best chance is $0.216 + 0.144 = <>$, the same as with \\$250.",
    by_trying(300, 3),
)
c.holds("the same as with $250", by_trying(250, 3) == by_trying(300, 3))
c.prose(
    "With \\$499 your best chance is <>, and one dollar more lifts it to <>.",
    by_tickets(499, 3),
    by_tickets(500, 3),
)
c.prose(
    "Ten tosses have $2^{10} = <>$ sequences, and a ticket costs only \\$1,000 divided by 1,024, about <> cents.",
    1024,
    100 * GOAL / 1024,
    about=True,
)
c.prose(
    "With \\$500 you can buy <> of them, half of all the tickets,", 500 * 1024 // 1000
)
c.prose("A program adds up their chances, and the sum is <>.", by_tickets(500, 10))
c.prose(
    "For $n = 3$ and $\\xi = 0.3$ we get $2^3 \\times 0.3 = <>$, so $K = <>$.", 2.4, 2
)
c.prose("it gives $\\phi_3(0.3) = 0.216 + 0.144 = <>$.", by_trying(300, 3))
sizes = sorted(
    {sum(comb(10, i) for i in range(j + 1)) for j in range(11)}
)  # all the tickets with at most j tails
ten = [by_tickets(F(1000 * k, 1024), 10) for k in range(1025)]
rises = [b - a for a, b in zip(ten, ten[1:])]
c.holds(
    "the curve for ten tosses bends where the next tickets have one tail more",
    [k for k in range(1, 1024) if rises[k] != rises[k - 1]] == sizes[:-1],
)
c.holds(
    "the staircase for three tosses is Figure 1",
    "Graph of $\\phi_n(\\xi)$ for the case $n = 3$" in EDITION,
)

# --- the bets ------------------------------------------------------------------------------
c.prose("What is left is a bet of $375 - 125 = <>$ dollars on heads.", 250)
c.holds("the first letters", [s[0] for s in sequences(3)[:4]].count("H") == 3)
for row, (left, hold, own) in zip(
    c.table("tbl-play"),
    [
        (3, 500, "HHH, HHT, HTH, THH"),
        (2, 750, "HH, HT, TH"),
        (2, 250, "HH"),
        (1, 500, "H"),
    ],
    strict=True,
):
    price = F(GOAL, 2**left)
    tickets = own.split(", ")
    on_heads = sum(price for s in tickets if s[0] == "H")
    on_tails = sum(price for s in tickets if s[0] == "T")
    bet = on_heads - on_tails
    c.holds(
        f"tbl-play ${hold}, {left} left: the row",
        row[:3] == [str(left), f"\\${hold}", own],
    )
    c.holds(
        f"tbl-play ${hold}, {left} left: the tickets are the likeliest, and cost all the money",
        sorted(tickets) == sorted(sequences(left)[: len(tickets)])
        and price * len(tickets) == hold,
    )
    c.cell(
        f"tbl-play ${hold}, {left} left: the bet",
        float(bet),
        row[3].strip("$").split("=")[-1].strip(),
    )
    c.cell(f"tbl-play ${hold}, {left} left: after a head", float(hold + bet), row[4])
    c.cell(f"tbl-play ${hold}, {left} left: after a tail", float(hold - bet), row[5])
    c.holds(
        f"tbl-play ${hold}, {left} left: it is a best bet",
        after_bet(hold, int(bet), left) == by_trying(hold, left),
    )
c.holds("HTH: 750, 500, 1,000", play(500, "HTH") == [500, 750, 500, 1000])
c.holds("HTT: 500 again, then nothing", play(500, "HTT") == [500, 750, 500, 0])

for row, n in zip(c.table("tbl-stones"), (3, 2, 1, 0), strict=True):
    c.holds(
        f"tbl-stones row {n}",
        row[0] == str(n)
        and [num(x) for x in row[1:] if x] == [0, *(float(s) for s in stones(n))],
    )
c.prose("So the stones are at \\$250 and at $3 \\times 250 = <>$ dollars.", 750)
for n in (3, 2, 1):
    here, below = stones(n), [F(0), *stones(n - 1)]
    c.holds(
        f"every stone with {n} left lies in the middle",
        all(here[j] == (below[j] + below[j + 1]) / 2 for j in range(n)),
    )
c.prose(
    "\\$875 lies in the middle between \\$750 and \\$1,000, and there the best bet is \\$<>.",
    125,
)
c.holds(
    "the best bets on the stones",
    [rule(m, 3) for m in (125, 500, 875)] == [125, 250, 125],
)
c.holds("from $125 you bet everything", rule(125, 3) == 125)
c.prose(
    "With \\$600, for example, the nearest stone of the next row is \\$<>, so you bet \\$<>.",
    750,
    rule(600, 3),
)
c.holds(
    "$600: the stone is above you", min(stones(2), key=lambda s: abs(s - 600)) == 750
)
c.holds(
    "from $300 every bet from $0 to $50 keeps both tickets",
    all(after_bet(300, b, 3, step=1) == by_tickets(300, 3) for b in (0, 10, 25, 49, 50))
    and after_bet(300, 51, 3, step=1) < by_tickets(300, 3),
)
c.prose("**After a head** you hold \\$<>, with two tosses left.", 350)
c.prose("The nearest one is \\$500, so you bet \\$<>.", 150)
c.prose(
    "After a tail you hold \\$<> with one toss left, and that is not enough any more.",
    200,
)
c.holds(
    "the bets from $300",
    (rule(300, 3), rule(350, 2), rule(250, 2), rule(500, 1)) == (50, 150, 250, 500),
)
wins = sorted(s for s in sequences(3) if play(300, s)[-1] >= GOAL)
c.holds("from $300 you win with HHH and THH", wins == ["HHH", "THH"])
c.prose("Your chance is $0.144 + 0.216 = <>$, just as the staircase says.", 0.36)

# the rule is a best bet everywhere, for every coin and up to eight tosses, in fractions
for p in (F(51, 100), P, F(9, 10), F(99, 100)):
    bad = [
        (n, k)
        for n in range(1, 9)
        for k in range(2 ** (n + 1))
        for x in [F(k, 2 ** (n + 1))]
        for z in [dp.tent(n - 1, x)]
        if p * dp.phi(p, n - 1, x + z) + (1 - p) * dp.phi(p, n - 1, x - z)
        != dp.phi(p, n, x)
    ]
    c.holds(
        f"Breiman's rule is a best bet, {float(p):.0%} coin, one to eight tosses",
        not bad,
    )
c.holds(
    "the rule of the post is Breiman's",
    all(
        rule(F(m, 8), n) == GOAL * dp.tent(n - 1, F(m, 8000))
        for n in range(1, 8)
        for m in range(0, 8001, 7)
    ),
)


def allowed(money, n, goal=GOAL):
    """The allowance that the money pays for (-1 for none)."""
    return sum(F(money) >= s for s in stones(n, goal)) - 1


def box_claim(n, money):
    """The box: the nearest stone of the next row is the one for the allowance that you have."""
    j, below = allowed(money, n), [F(0), *stones(n - 1)]
    near = min(abs(money - s) for s in below)
    return abs(money - below[min(j + 1, n)]) == near


def leftovers(n, money):
    """The box: the leftover is 0 on one side of the toss, and twice as much on the other."""
    price, bet = F(GOAL, 2**n), rule(money, n)
    sides = sorted(((money + bet) % (2 * price), (money - bet) % (2 * price)))
    return sides == [0, 2 * (money % price)]


c.holds(
    "the box: the leftover money doubles on one side",
    all(leftovers(n, F(m, 4)) for n in range(1, 8) for m in range(4000)),
)
c.holds(
    "from $300: $50 left over, then $100 with a ticket at $250",
    300 % 125 == 50 and 350 % 250 == 100,
)
c.holds(
    "the box: which stone is the nearest",
    all(box_claim(n, F(m, 4)) for n in range(1, 8) for m in range(4000)),
)

# --- the triangles -------------------------------------------------------------------------
c.holds(
    "no bet on a stone of the next row, a dollar for a dollar",
    [rule(m, 3) for m in (0, 250, 750, 1000)] == [0] * 4
    and rule(251, 3) == 1
    and rule(300, 3) == 50,
)
c.holds(
    "the tops are above the stones of your own row",
    [rule(m, 3) for m in (124, 125, 126, 499, 500, 501, 874, 875, 876)]
    == [124, 125, 124, 249, 250, 249, 124, 125, 124],
)
c.prose(
    "Its triangles are \\$<>, \\$<> and \\$<> wide",
    *np.diff([0, *map(float, stones(2))]),
)
widths = np.diff([0, *map(float, stones(5))])
c.holds(
    "the lower ones are as 1 to 5 to 10 to 10 to 5 to 1",
    (widths / widths[0]).tolist() == [1, 5, 10, 10, 5, 1]
    and "they are as 1 to 5 to 10 to 10 to 5 to 1" in c.text,
)
c.holds("this is Figure 2", "with bases 1/4, 1/2 and 1/4" in EDITION)
c.holds(
    "'jockeying for position' is his",
    'preliminary "jockeying for position,"' in EDITION
    and "jockeying for position" in c.text,
)

# --- the mystery ---------------------------------------------------------------------------
for row, pc in zip(c.table("tbl-coins"), (51, 60, 75, 90, 99), strict=True):
    p = F(pc, 100)
    best = by_tickets(500, 3, p)
    c.holds(f"tbl-coins {pc}%: the coin", row[0] == f"{pc}% of the time")
    c.cell(f"tbl-coins {pc}%: best chance", float(best), row[2])
    top = [
        b
        for b in range(501)
        if p * by_tickets(500 + b, 2, p) + (1 - p) * by_tickets(500 - b, 2, p) == best
    ]
    c.holds(
        f"tbl-coins {pc}%: $250 is the only best bet in whole dollars",
        top == [250] and row[1] == "\\$250",
    )
    top = [
        b
        for b in range(301)
        if p * by_tickets(300 + b, 2, p) + (1 - p) * by_tickets(300 - b, 2, p)
        == by_tickets(300, 3, p)
    ]
    c.holds(
        f"{pc}% coin, $300: $0 to $50 and $200 to $300",
        top == [*range(51), *range(200, 301)],
    )
c.prose(
    "you would fail in one game out of <>. With an allowance of one tail you fail in only <> games out of 10,000.",
    100,
    10_000 * (1 - by_tickets(500, 3, F(99, 100))),
    about=True,
)
c.prose(
    "On these five coins they stake <>, <>, <>, <> and <>.",
    *(2 * x - 1 for x in (0.51, 0.6, 0.75, 0.9, 0.99)),
)
c.prose(
    "Then \\$500 buy four tickets out of eight, and your best chance is <>.",
    by_tickets(500, 3, F(1, 2)),
)
c.holds(
    "$0 is right for HHH and THH, $250 for HHH with HHT or HTH",
    after_bet(300, 0, 3) == after_bet(300, 250, 3) == by_trying(300, 3),
)

# --- the lab's sentences -------------------------------------------------------------------
c.prose(
    "Up to a bet of \\$50 your chance is <>. With 50 cents more it falls to <>, because after a tail you would hold \\$249.50, and the ticket HH costs \\$250. From \\$200 on your chance is <> again.",
    *(
        P * by_tickets(300 + b, 2) + (1 - P) * by_tickets(300 - b, 2)
        for b in (50, F(101, 2), 200)
    ),
)
c.prose(
    "**Hold \\$500, and go from three tosses to four.** Your best chance stays at <>, and Breiman's bet is \\$<>.",
    by_tickets(500, 4),
    rule(500, 4),
)
c.holds(
    "the extra toss is worth nothing",
    by_tickets(500, 4) == by_tickets(500, 3) and 500 in stones(3),
)

# --- Kelly ---------------------------------------------------------------------------------
kelly = {
    s: 500 * F(6, 5) ** s.count("H") * F(4, 5) ** s.count("T") for s in sequences(3)
}
c.prose("if you put $864/8 = <>$ dollars into the ticket HHH.", 108)
for row, tails in zip(c.table("tbl-kelly"), range(4), strict=True):
    s = next(s for s in sequences(3) if s.count("T") == tails)
    c.holds(
        f"tbl-kelly row {tails}: the sequences",
        sorted(row[0].split(", "))
        == sorted(x for x in sequences(3) if x.count("T") == tails),
    )
    c.cell(f"tbl-kelly row {tails}: at the end", float(kelly[s]), row[1].split()[0])
    c.cell(
        f"tbl-kelly row {tails}: in the ticket", float(kelly[s] / 8), row[2].split()[0]
    )
    c.cell(f"tbl-kelly row {tails}: the chance", float(chance_of(s)), row[3].split()[0])
    c.holds(
        f"tbl-kelly row {tails}: the share is the chance",
        kelly[s] / 8 / 500 == chance_of(s),
    )
c.prose("$108 + 3 \\times 72 + 3 \\times 48 + 32 = <>$", sum(kelly.values()) / 8)
c.prose(
    "\\$108 is <> of \\$500, and <> is the chance of HHH. \\$72 is <> of \\$500, and so on.",
    F(108, 500),
    chance_of("HHH"),
    F(72, 500),
)
c.holds("none of the pieces is a full ticket", max(kelly.values()) / 8 < 125)


def allowance(n, tickets):
    """How many tails the best strategy allows with this many tickets, and its chance."""
    j, left, chance = -1, tickets, 0.0
    while j < n and left >= comb(n, j + 1):
        j += 1
        left -= comb(n, j)
        chance += binom.pmf(j, n, 0.4)
    return j, chance + (
        left / comb(n, j + 1) * binom.pmf(j + 1, n, 0.4) if j < n else 0
    )


def kelly_holds(start, n, tails):
    return start * math.exp((n - tails) * math.log(1.2) + tails * math.log(0.8))


def kelly_allowance(log_need, n):
    """The largest number of tails with which Kelly's log money has grown by log_need."""
    return max(
        (
            j
            for j in range(n + 1)
            if (n - j) * math.log(1.2) + j * math.log(0.8) >= log_need - 1e-9
        ),
        default=-1,
    )


def touched(goal, n):
    """The chance that Kelly has held the goal at some toss up to n, starting from $1."""
    racing, done = np.array([1.0]), 0.0
    for t in range(1, n + 1):
        racing = 0.4 * np.append(racing, 0) + 0.6 * np.append(0, racing)
        h = np.arange(t + 1)
        there = h * math.log(1.2) + (t - h) * math.log(0.8) >= math.log(goal)
        done += racing[there].sum()
        racing[there] = 0
    return done


# from $500 to $1,000 in 100 and in 1,000 tosses
half = {n: allowance(n, 2 ** (n - 1)) for n in (100, 1000)}
kellys = {n: kelly_allowance(math.log(2), n) for n in (100, 1000)}
c.prose(
    "So the likelier half are all the tickets with at most <> tails, and half of those with exactly <>. The allowance is <> tails, and sometimes <>.",
    half[100][0],
    50,
    half[100][0],
    50,
)
c.holds(
    "and half of those with 50",
    2**99 - sum(comb(100, i) for i in range(50)) == comb(100, 50) // 2,
)
c.prose(
    "With 43 tails they hold \\$<> at the end. With one tail more they hold only \\$<>. So Kelly's allowance is <> tails.",
    round(kelly_holds(500, 100, 43), -1),
    round(kelly_holds(500, 100, 44), -1),
    kellys[100],
)
c.prose(
    "**The coin** lands tails about <> times in 100 tosses, give or take <>.",
    40,
    math.sqrt(100 * 0.24),
    about=True,
)
c.prose(
    "The best strategy makes it with a chance of <>, and Kelly with a chance of <>.",
    half[100][1],
    binom.cdf(kellys[100], 100, 0.4),
)
c.prose("If they stopped there, their chance would be <>.", touched(2, 100))
c.prose(
    "In this game these are the numbers from <> to <>, and sometimes <>.",
    kellys[100] + 1,
    half[100][0],
    50,
)
c.prose(
    "The coin brings about <> tails, give or take <>. The best strategy allows <>, and Kelly allows <>.",
    400,
    math.sqrt(1000 * 0.24),
    half[1000][0],
    kellys[1000],
    about=True,
)
c.prose(
    "So now both of them win nearly always, Kelly with a chance of <>.",
    binom.cdf(kellys[1000], 1000, 0.4),
)
c.holds("both win nearly always", half[1000][1] > 0.999)

# the hard starts: an allowance of exactly 40% tails, and not one ticket more
hard, pmf, need = {}, {}, {}
for row, n in zip(c.table("tbl-hard"), (100, 1000, 10_000), strict=True):
    j = 2 * n // 5
    tickets = sum(comb(n, i) for i in range(j + 1))
    log_need = n * math.log(2) - math.log(tickets)
    k = kelly_allowance(log_need, n)
    hard[n], pmf[n] = j - k, binom.pmf(j, n, 0.4)
    best, kelly_chance = binom.cdf(j, n, 0.4), binom.cdf(k, n, 0.4)
    c.holds(f"tbl-hard {n}: tosses", num(row[0]) == n)
    c.holds(
        f"tbl-hard {n}: allowances",
        (num(row[1].split()[0]), num(row[2].split()[0])) == (j, k),
    )
    c.cell(f"tbl-hard {n}: numbers of tails", j - k, row[3].split()[0])
    c.cell(f"tbl-hard {n}: the likeliest", pmf[n], row[4])
    times, chance, product_ = re.fullmatch(
        r"\$(\d+) \\times ([\d.]+)\\% \\approx (\d+)\\%\$", row[5]
    ).groups()
    c.holds(
        f"tbl-hard {n}: the product",
        int(times) == j - k
        and chance + "%" == row[4]
        and round((j - k) * pmf[n] * 100) == int(product_),
    )
    c.holds(
        f"tbl-hard {n}: the difference is smaller than that ({best - kelly_chance:.4f})",
        0 < best - kelly_chance < (j - k) * pmf[n],
    )
    c.holds(
        f"tbl-hard {n}: 40% is the likeliest number",
        binom.pmf([j - 1, j, j + 1], n, 0.4).argmax() == 1,
    )
    c.holds(
        f"tbl-hard {n}: the best strategy wins about half of its games ({best:.3f})",
        0.5 < best < 0.55,
    )
    start = GOAL * math.exp(-log_need)
    if n == 100:
        c.prose(
            "In a game of 100 tosses that is \\$<>, if you need \\$1,000.",
            start,
            about=True,
        )
    else:
        c.holds(f"{n}: much less than a cent", start < 1e-5)
    need[n] = math.exp(log_need - (n - j) * math.log(1.2) - j * math.log(0.8))
    c.holds(
        f"{n}: Kelly needs at most 1.25 sqrt(n) times as much",
        need[n] <= 1 / pmf[n] <= 1.25 * math.sqrt(n),
    )
c.prose("first <> tails, then <>, then <>.", *hard.values())
c.prose("first <>, then <>, then <>.", *pmf.values())
c.prose(
    "So the product in the last column shrinks, from <> to <> to <>.",
    *(hard[n] * pmf[n] for n in hard),
    about=True,
)
c.prose(
    "Even the likeliest one, 4,000, has a chance of only <>. So all ten together have a chance of at most <>.",
    pmf[10_000],
    10 * pmf[10_000],
)
c.prose("$1.2/0.8 = <>$", 1.5)
c.prose(
    "$1/0.0081 \\approx <>$ times as much as the best strategy. (A computer says that it is <> times.)",
    1 / 0.0081,
    need[10_000],
    about=True,
)
c.holds("which is right without rounding too", abs(1 / pmf[10_000] - 123) < 0.5)
c.prose("$1.5^{12} \\approx <>$ is more than <>.", 1.5**12, 1 / pmf[10_000], about=True)
c.holds(
    "eleven tails would not do",
    1.5**11 < 1 / pmf[10_000] < 1.5**12 and hard[10_000] == 10,
)


def race(p, n):
    """From half of the goal: the best chance and Kelly's, for any coin."""
    tails = np.arange(n + 1)
    log_money = (
        math.log(0.5) + (n - tails) * math.log(2 * p) + tails * math.log(2 * (1 - p))
    )
    return binom.cdf(n // 2 - 1, n, 1 - p) + binom.pmf(n // 2, n, 1 - p) / 2, binom.pmf(
        tails[log_money >= -1e-9], n, 1 - p
    ).sum()


c.holds(
    "the two ways to the best chance agree",
    abs(race(0.6, 100)[0] - half[100][1]) < 1e-12,
)
c.prose(
    "With 1,000 tosses of this coin the best strategy has a chance of <>, and Kelly has only <>. With 10,000 tosses it is <> against <>.",
    *race(0.51, 1000),
    *race(0.51, 10_000),
)
c.prose("so Kelly stakes only <> on it", 2 * 0.51 - 1)
gaps = [
    float(dp.sup_gap_exact(P, 3)),
    *(dp.sup_gap(0.6, n) for n in (100, 1000, 10_000, 100_000)),
]
c.prose(
    "this largest difference is <> points with 3 tosses, <> with 100, <> with 1,000, <> with 10,000 and <> with 100,000.",
    *(100 * g for g in gaps),
    about=True,
)
c.prose(
    "For example, $\\phi_3(0.5) = <>$ and $\\phi_3^*(0.5) = <>$.", by_trying(500, 3), 0
)
c.holds(
    "'not without gratification' is his",
    "the following result is not without gratification" in EDITION
    and "not without gratification" in c.text,
)
c.holds(
    "'somewhat tedious' is his",
    "The proof is somewhat tedious" in EDITION and "somewhat tedious" in c.text,
)
c.holds(
    "0.8/sqrt(n)",
    abs(1 / math.sqrt(2 * math.pi * 0.24) - 0.8) < 0.02
    and all(abs(pmf[n] * math.sqrt(n) - 0.8) < 0.02 for n in pmf),
)

# --- try it yourself -----------------------------------------------------------------------
G4 = 1600
c.prose(
    "There are $2^4 = <>$ sequences, so a ticket costs $1{,}600/16 = <>$ dollars.",
    16,
    100,
)
c.holds(
    "one, four and six tickets",
    [comb(4, j) for j in (0, 1, 2)] == [1, 4, 6]
    and "One ticket has no tail, four have one tail, and six have two." in c.text,
)
c.prose(
    "$0.6^4 + 4 \\times 0.6^3 \\times 0.4 = <> + <> = <>$.",
    0.1296,
    0.3456,
    by_tickets(500, 4, goal=G4),
)
c.holds(
    "trying every bet agrees",
    by_trying(500, 4, P, G4) == by_tickets(500, 4, goal=G4)
    and by_trying(450, 4, P, G4) == by_tickets(450, 4, goal=G4),
)
c.prose(
    "So you bet $400 - 100 = <>$ dollars on heads. After a head you hold \\$<>, and you are still allowed one tail. After a tail you hold \\$<>,",
    rule(500, 4, G4),
    800,
    200,
)
c.holds(
    "the allowances after the first toss",
    (allowed(800, 3, G4), allowed(200, 3, G4)) == (1, 0),
)
c.prose(
    "$0.75^4 + 4 \\times 0.75^3 \\times 0.25 = <> + <> = <>$.",
    0.75**4,
    0.75**3,
    by_tickets(500, 4, F(3, 4), G4),
)
c.prose(
    "So your chance is $0.1296 + 3 \\times 0.0864 = <>$.", by_tickets(450, 4, goal=G4)
)
c.prose(
    "With three tosses left a ticket costs \\$200, so the stones of the next row are at \\$<>, \\$<>, \\$<>, \\$<> and \\$<>.",
    0,
    *stones(3, G4),
)
c.prose("It is \\$250 away, so Breiman's rule bets \\$<>.", rule(450, 4, G4))
c.prose(
    "The chance of HHHH is <>, so $0.1296 \\times 500 = <>$ dollars are on that ticket. A full ticket costs $1{,}000/16 = <>$ dollars.",
    0.1296,
    64.8,
    62.5,
)
c.prose(
    "After four heads they hold \\$<>, and their chance is <>. The best strategy has <>.",
    500 * 1.2**4,
    dp.phi_star(P, 4, F(1, 2)),
    by_tickets(500, 4),
)
c.prose(
    "You can buy four tickets, and they win with a chance of <>. Bet \\$<> now. After a head you hold \\$<>, and then you may still have one tail. After a tail you hold \\$<>,",
    by_tickets(550, 3),
    rule(550, 3),
    750,
    350,
)
c.holds(
    "with $750 one tail is allowed, with $350 two heads are enough",
    allowed(750, 2) == 1 and allowed(350, 2) == 0,
)
c.holds("the friend's plan has 60%", after_bet(550, 450, 3) == P)

# --- the letters and the closer ------------------------------------------------------------
c.prose("$\\phi_3(0.3) = <>$", dp.phi(P, 3, F(3, 10)))
c.prose("$\\phi_3^*(0.5) = <>$", dp.phi_star(P, 3, F(1, 2)))
closer = re.search(r"\n((?:[A-Z][a-z']*\. ?){8,12})\n", c.raw)
c.holds("the closer has 8 to 12 words", closer is not None)
c.finish()
