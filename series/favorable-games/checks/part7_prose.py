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
from scipy.stats import binom, norm

PAGES = (
    "favorable-games-sawtooth",
    "favorable-games-nearest-stone",
    "favorable-games-the-triangles",
    "favorable-games-kelly-catches-up",
    "favorable-games-last-theorem",
    "favorable-games-press-play-7",
)
c = Checker(*PAGES)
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
    "On the 60% coin the two chances are <> and <>, and that is the whole difference",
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
    "For $n = 3$ and $\\xi = 0.3$ we get $2^3 \\times 0.3 = <>$, so $\\kappa = <>$.",
    2.4,
    2,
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
    "On these five coins that makes <>, <>, <>, <> and <>.",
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
    c.cell(f"tbl-kelly row {tails}: at the end", float(kelly[s]), row[1])
    c.cell(f"tbl-kelly row {tails}: in the ticket", float(kelly[s] / 8), row[2])
    c.cell(f"tbl-kelly row {tails}: the chance", float(chance_of(s)), row[3])
    c.holds(
        f"tbl-kelly row {tails}: the share is the chance",
        kelly[s] / 8 / 500 == chance_of(s),
    )
c.prose("even three heads give them only \\$<>.", kelly["HHH"])
c.prose("You get the same \\$864 if you put $864/8 = <>$ dollars", kelly["HHH"] / 8)
c.prose("$108 + 3 \\times 72 + 3 \\times 48 + 32 = <>$", sum(kelly.values()) / 8)
c.prose(
    "\\$108 is <> of \\$500, and <> is the chance of HHH. \\$72 is <> of \\$500, and so on.",
    F(108, 500),
    chance_of("HHH"),
    F(72, 500),
)
c.holds("none of the pieces is a full ticket", max(kelly.values()) / 8 < 125)
c.holds(
    "the footnote's factors, on both coins",
    [1 + s for s in (F(1, 5), F(1, 2))] == [2 * F(3, 5), 2 * F(3, 4)]
    and [1 - s for s in (F(1, 5), F(1, 2))] == [2 * F(2, 5), 2 * F(1, 4)]
    and "$1.2 = 2 \\times 0.6$, and a tail by $0.8 = 2 \\times 0.4$" in c.text
    and "$1.5 = 2 \\times 0.75$ and $0.5 = 2 \\times 0.25$" in c.text,
)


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


def kelly_holds(start, n, tails, up=1.2, down=0.8):
    return start * math.exp((n - tails) * math.log(up) + tails * math.log(down))


def kelly_allowance(log_need, n, p=0.6):
    """The largest number of tails with which Kelly's log money has grown by log_need."""
    up, down = math.log(2 * p), math.log(2 * (1 - p))
    return max(
        (j for j in range(n + 1) if (n - j) * up + j * down >= log_need - 1e-9),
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


def race(p, n):
    """From half of the goal: usual tails, give or take, both allowances and both chances."""
    q, tails = 1 - p, np.arange(n + 1)
    k = kelly_allowance(math.log(2), n, p)
    best = binom.cdf(n // 2 - 1, n, q) + binom.pmf(n // 2, n, q) / 2
    assert n % 2 == 0 and tails[-1] == n
    return n * q, math.sqrt(n * p * q), k, n // 2 - 1, binom.cdf(k, n, q), best


# four tosses: the first full ticket
four = kelly_allowance(math.log(2), 4)
c.prose(
    "Now there are $2^4 = <>$ sequences, so a full ticket costs only $1{,}000/16 = <>$ dollars.",
    16,
    62.5,
)
c.prose(
    "HHHH has a chance of $0.6^4 = <>$, so Kelly puts $0.1296 \\times 500 = <>$ dollars into this ticket. That is a full ticket and a little more. After four heads Kelly holds \\$<>.",
    0.6**4,
    64.8,
    500 * 1.2**4,
)
c.holds("with one tail the piece is too small", four == 0 and 0.6**3 * 0.4 * 500 < 62.5)
c.prose(
    "That gives them a chance of <>. The best strategy has <>.",
    0.6**4,
    by_tickets(500, 4),
)

# from $500 to $1,000 in 100 and in 1,000 tosses
half = {n: allowance(n, 2 ** (n - 1)) for n in (100, 1000)}
c.prose(
    "With 43 tails there are <> heads, and when the bell rings Kelly holds $500 \\times 1.2^{57} \\times 0.8^{43} \\approx <>$ dollars. With 44 tails it is only \\$<>. So Kelly's allowance is <> tails.",
    57,
    round(kelly_holds(500, 100, 43), -1),
    round(kelly_holds(500, 100, 44), -1),
    race(0.6, 100)[2],
)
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
    "so about <> times in 100 tosses,",
    40,
)
c.prose(
    "and the standard deviation is $\\sqrt{100 \\times 0.6 \\times 0.4} \\approx <>$ tails. So the coin brings <> tails, *give or take* <>.",
    math.sqrt(100 * 0.24),
    40,
    math.sqrt(100 * 0.24),
    about=True,
)
inside = binom.cdf(45, 100, 0.4) - binom.cdf(34, 100, 0.4)
c.prose(
    "In about three games out of four the number of tails is between <> and <>.", 35, 45
)
c.holds(f"about three games out of four: {inside:.3f}", abs(inside - 0.75) < 0.02)
c.prose(
    "and you get Kelly's chance, <>. For the best strategy you add up all the bars up to <> tails, and half of the bar at <>. That gives <>.",
    race(0.6, 100)[4],
    49,
    50,
    half[100][1],
)
c.prose("their chance would be <>.", touched(2, 100))
c.holds(
    "the two ways to the best chance agree",
    all(abs(race(0.6, n)[5] - half[n][1]) < 1e-12 for n in half),
)
for label, coin, rows in (
    ("tbl-time", 0.6, (100, 1000)),
    ("tbl-far", 0.51, (1000, 10_000)),
):
    for row, n in zip(c.table(label), rows, strict=True):
        usual, spread, k, b, kelly_chance, best = race(coin, n)
        c.holds(f"{label} {n}: tosses", num(row[0]) == n)
        tails_, give = re.fullmatch(
            r"([\d,]+) tails,<br>give or take (\d+)", row[1]
        ).groups()
        c.cell(f"{label} {n}: the usual number", usual, tails_)
        c.cell(f"{label} {n}: give or take", spread, give, about=True)
        c.holds(
            f"{label} {n}: allowances",
            (num(row[2].split()[0]), num(row[3].split()[0])) == (k, b),
        )
        c.cell(f"{label} {n}: Kelly's chance", kelly_chance, row[4])
        if row[5] == "nearly 100%":
            c.holds(f"{label} {n}: nearly 100%", best > 0.9995)
        else:
            c.cell(f"{label} {n}: the best chance", best, row[5])
c.prose(
    "With 100 tosses it is $43 - 40 = <>$ tails. The give-or-take is <>,",
    race(0.6, 100)[2] - 40,
    race(0.6, 100)[1],
    about=True,
)
c.prose(
    "With 1,000 tosses the cushion is $447 - 400 = <>$ tails, and the give-or-take is only <>.",
    race(0.6, 1000)[2] - 400,
    race(0.6, 1000)[1],
    about=True,
)
c.holds(
    "three times its typical bad luck, one game out of a thousand",
    abs(47 / race(0.6, 1000)[1] - 3) < 0.1
    and abs(1 - race(0.6, 1000)[4] - 0.001) < 0.0003
    and "about three times its usual bad luck. That happens in only about one game out of a thousand."
    in c.text,
)
cushion = {n: race(0.6, n)[2] - 0.4 * n for n in (1000, 10_000, 100_000)}
c.holds(
    "the cushion grows roughly in step with the tosses",
    all(abs(cushion[10 * n] / cushion[n] / 10 - 1) < 0.07 for n in (1000, 10_000)),
)
c.holds(
    "ten times as many tosses, three times the give-or-take",
    abs(math.sqrt(10) - 3) < 0.2,
)

# how far away is far away?
c.prose("so Kelly stakes only <> on it", 2 * 0.51 - 1)
c.prose(
    "The coin usually brings <> tails, and Kelly allows only <>.",
    race(0.51, 1000)[0],
    race(0.51, 1000)[2],
)
c.holds(
    "about one game out of five",
    abs(race(0.51, 1000)[4] - 0.2) < 0.02
    and "makes it in only about one game out of five" in c.text,
)
c.prose(
    "there is a cushion of <> tails, but the give-or-take is <>.",
    race(0.51, 10_000)[2] - 4900,
    race(0.51, 10_000)[1],
    about=True,
)
c.holds(
    "about as good as 100 tosses of the 60% coin",
    abs(race(0.51, 10_000)[4] - race(0.6, 100)[4]) < 0.025,
)


def far(p, most):
    """The number of tosses from which on the cushion is always twice the give-or-take."""
    n = np.arange(1, most)
    k = np.floor((n * math.log(2 * p) - math.log(2)) / math.log(p / (1 - p)) + 1e-9)
    near = k - n * (1 - p) < 2 * np.sqrt(n * p * (1 - p))
    last = int(n[near][-1])
    return last + 1, binom.cdf(k[last], n[last], 1 - p)


(n60, c60), (n51, c51) = far(0.6, 5000), far(0.51, 200_000)
c.prose(
    "Then Kelly makes it in about <> games out of 100",
    100 * (c60 + c51) / 2,
    about=True,
)
c.holds("98 on each of the two coins", round(100 * c60) == round(100 * c51) == 98)
c.prose(
    "the test holds for good from about <> tosses of the 60% coin, but from about <> tosses of the 51% coin.",
    round(n60, -1),
    round(n51, -3),
)
_n = np.arange(1, 5000)
_k = np.floor((_n * math.log(1.2) - math.log(2)) / math.log(1.5) + 1e-9)
_first = int(_n[_k - 0.4 * _n >= 2 * np.sqrt(0.24 * _n)][0])
c.prose("On the 60% coin it holds from <> tosses on now and then,", _first)
c.holds(
    f"it fails again after {_first}, and holds for good from {n60}", _first < n60 - 1
)
_mu = 0.6 * math.log(1.2) + 0.4 * math.log(0.8)
c.prose(
    "On the 60% coin that is $<>\\,n - <>$ tails.",
    _mu / math.log(1.5),
    math.log(2) / math.log(1.5),
)
c.holds(
    "the cushion formula gives the page's 3 and 47 tails, after rounding the allowance down",
    math.floor(100 * math.log(1.2) / math.log(1.5) - math.log(2) / math.log(1.5) + 1e-9)
    - 40
    == 3
    and math.floor(
        1000 * math.log(1.2) / math.log(1.5) - math.log(2) / math.log(1.5) + 1e-9
    )
    - 400
    == 47,
)
c.holds(f"nearly a hundred times as many: {n51 / n60:.1f}", 90 < n51 / n60 < 100)
c.prose("Kelly's stake on the 51% coin is ten times smaller, <> and not <>.", 0.02, 0.2)

# the worst start with three tosses, by going through every amount


def both_chances(money, n=3):
    fortunes = {
        s: money * F(6, 5) ** s.count("H") * F(4, 5) ** s.count("T") for s in kelly
    }
    return by_tickets(money, n), sum(
        chance_of(s) for s, m in fortunes.items() if m >= 1000
    )


c.prose(
    "From \\$300 the best chance is <>, and Kelly has none. That is a difference of <> percentage points.",
    both_chances(300)[0],
    100 * both_chances(300)[0],
)
c.prose(
    "From \\$900 the best chance is <>, and Kelly has <>. That is a difference of only <> points.",
    *both_chances(900),
    100 * (both_chances(900)[0] - both_chances(900)[1]),
)
gap3 = {m: both_chances(m)[0] - both_chances(m)[1] for m in range(0, 1001, 5)}
c.prose(
    "The largest difference of all is the one from our \\$500. It is <> points.",
    100 * max(gap3.values()),
)
c.holds(
    "Kelly has none from $300, and $500 is a worst start",
    both_chances(300)[1] == 0
    and gap3[500] == max(gap3.values()) == dp.sup_gap_exact(P, 3),
)

# the hard starts: an allowance of exactly 40% tails, and not one ticket more
hard, pmf, need, gap = {}, {}, {}, {}
for row, n in zip(c.table("tbl-hard"), (100, 1000, 10_000), strict=True):
    j = 2 * n // 5
    tickets = sum(comb(n, i) for i in range(j + 1))
    log_need = n * math.log(2) - math.log(tickets)
    k = kelly_allowance(log_need, n)
    hard[n], pmf[n] = j - k, binom.pmf(j, n, 0.4)
    best, kelly_chance = binom.cdf(j, n, 0.4), binom.cdf(k, n, 0.4)
    gap[n] = best - kelly_chance
    c.holds(f"tbl-hard {n}: tosses", num(row[0]) == n)
    c.holds(
        f"tbl-hard {n}: allowances",
        (num(row[1].split()[0]), num(row[2].split()[0])) == (j, k),
    )
    c.holds(
        f"tbl-hard {n}: between the two",
        row[3] == f"{k + 1:,} to {j:,}:<br>{j - k} numbers",
    )
    c.cell(f"tbl-hard {n}: the likeliest", pmf[n], row[4])
    c.cell(f"tbl-hard {n}: all together", (j - k) * pmf[n], row[5], about=True)
    c.holds(
        f"tbl-hard {n}: the gap is smaller than that", 0 < gap[n] < (j - k) * pmf[n]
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
            "The hard start is \\$<>, the price of all the tickets with at most 40 tails. With the same money Kelly is allowed only <> tails.",
            start,
            k,
            about=True,
        )
        c.prose(
            "the four numbers have a chance of <>. The best strategy wins with <>, and Kelly with <>.",
            gap[n],
            best,
            kelly_chance,
        )
    else:
        c.holds(f"{n}: far less than a cent", start < 1e-5)
    need[n] = math.exp(log_need - (n - j) * math.log(1.2) - j * math.log(0.8))
    c.holds(
        f"{n}: Kelly needs at most 1.23 sqrt(n) times as much",
        need[n] <= 1 / pmf[n] and abs(1 / pmf[n] / math.sqrt(n) - 1.23) < 0.01,
    )
    c.holds(
        f"{n}: 0.81/sqrt(n) is the chance in the table",
        abs(0.81 / math.sqrt(n) - pmf[n])
        < 0.6 * 10 ** -(len(row[4].split(".")[1]) + 1),
    )
c.prose(
    "So all four together have a chance of at most $4 \\times 8.1\\% \\approx <>$.",
    4 * pmf[100],
    about=True,
)
c.prose("The likeliest of them is <>, and it has a chance of <>.", 40, pmf[100])
grown = math.exp(1000 * (0.6 * math.log(1.2) + 0.4 * math.log(0.8)))
c.holds(
    f"Kelly's money typically grows more than 500 million times: {grown:.3g}",
    5e8 < grown < 6e8 and "more than 500 million times" in c.text,
)
c.prose("between the two allowances: <>, then <>, then <>.", *hard.values())
c.prose("gets much less likely: <>, then <>, then <>.", *pmf.values())
c.prose(
    "So the last column shrinks, from <> to <> to <>.",
    *(hard[n] * pmf[n] for n in hard),
    about=True,
)
c.prose("a game that is ten times as long adds only <>.", hard[1000] - hard[100])
c.holds(
    "adds 3 each time, and divides the chance by about 3",
    hard[10_000] - hard[1000] == 3
    and all(3 < pmf[n] / pmf[10 * n] < 3.3 for n in (100, 1000))
    and "divides it by about 3." in c.text,
)
shared = binom.cdf(4049, 10_000, 0.4) - binom.cdf(3950, 10_000, 0.4)
c.prose("it brings 4,000 tails, give or take <>.", math.sqrt(2400), about=True)
c.holds(
    "ten and a hundred numbers share most of the chance", min(inside, shared) > 0.66
)
c.prose(
    "To be allowed 4,000 tails as well, Kelly would need <> times as much money.",
    need[10_000],
    about=True,
)
c.prose("$1.2/0.8 = <>$", 1.5)
c.prose(
    "ten tails less make them $1.5^{10} \\approx <>$ times as rich.",
    1.5**10,
    about=True,
)
c.holds("nine would not do", 1.5**9 < need[10_000] < 1.5**10)
c.prose("<> and <> with 1,000 tosses.", race(0.6, 1000)[2], half[1000][0])


def best_from(money, n):
    """The best allowance and chance from this much money, with n tosses."""
    return allowance(n, int(F(money) / 1000 * 2**n))


def kelly_from(money, n):
    return binom.cdf(kelly_allowance(math.log(1000 / float(money)), n), n, 0.4)


worst = max(
    (best_from(F(m, 10), 100)[1] - kelly_from(F(m, 10), 100), m / 10)
    for m in range(50, 5000)
)
c.prose(
    "With 100 tosses the worst start is about \\$<>. There the best strategy is allowed <> tails, and sometimes 42. The best chance is <>, and Kelly has <>.",
    worst[1],
    best_from(F(round(10 * worst[1]), 10), 100)[0],
    kelly_from(worst[1], 100)
    + dp.sup_gap(0.6, 100),  # at the worst start itself, not 10 cents off
    kelly_from(worst[1], 100),
    about=True,
)
c.holds(
    "10 cents off the worst start the best chance moves by less than 0.0002",
    abs(
        best_from(F(round(10 * worst[1]), 10), 100)[1]
        - kelly_from(worst[1], 100)
        - dp.sup_gap(0.6, 100)
    )
    < 2e-4,
)
gaps = [
    float(dp.sup_gap_exact(P, 3)),
    *(dp.sup_gap(0.6, n) for n in (100, 1000, 10_000, 100_000)),
]
c.prose(
    "the largest difference is <> percentage points with 3 tosses, <> with 100, <> with 1,000, <> with 10,000 and <> with 100,000.",
    *(100 * g for g in gaps),
    about=True,
)
c.holds(
    "a little more than in the table",
    all(0 < g - hard[n] * pmf[n] < 0.05 for g, n in zip(gaps[1:3], (100, 1000))),
)
c.prose(
    "For example, $\\phi_3(0.5) = <>$ and $\\phi_3^*(0.5) = <>$.", by_trying(500, 3), 0
)

# the second box
c.prose(
    "get <> of Kelly's money, because that is the chance of 4,000 tails", pmf[10_000]
)
c.prose(
    "So Kelly needs at most $1/0.0081 \\approx <>$ times as much money as the best strategy. (The true number is <>,",
    1 / 0.0081,
    need[10_000],
    about=True,
)
c.holds("which is right without rounding too", abs(1 / pmf[10_000] - 123) < 0.5)
c.prose(
    "<> tails less make them $1.5^{12} \\approx <>$ times as rich. That is more than <>. So Kelly's allowance is at most <> tails smaller than 4,000. (The true number is <>.)",
    12,
    1.5**12,
    1 / pmf[10_000],
    12,
    hard[10_000],
    about=True,
)
c.holds("eleven tails would not do", 1.5**11 < 1 / pmf[10_000] < 1.5**12)
c.prose("for 10,000 tosses it gives $0.81/100 = <>$", 0.0081)
c.prose("$\\sqrt n$ gets about <> times as large", math.sqrt(10))
c.prose("because $1.5^3 \\approx <>$", 1.5**3)
c.holds(
    "0.81 is the constant of the 60% coin",
    abs(1 / math.sqrt(2 * math.pi * 0.24) - 0.8143) < 1e-3,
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
    "The stones of the next row are at \\$<>, \\$<>, \\$<>, \\$<> and \\$<>. The nearest one is \\$<>, which is \\$<> away.",
    0,
    *stones(3, G4),
    200,
    rule(450, 4, G4),
)
c.prose("(\\$800 is \\$<> away.) So you bet \\$<>.", 800 - 450, rule(450, 4, G4))
c.prose(
    "With 6 tails there are <> heads, and Kelly ends with $500 \\times 1.5^{14} \\times 0.5^6 \\approx <>$ dollars. With 7 tails it is only \\$<>. So Kelly is allowed <> tails.",
    14,
    round(kelly_holds(500, 20, 6, 1.5, 0.5)),
    round(kelly_holds(500, 20, 7, 1.5, 0.5)),
    kelly_allowance(math.log(2), 20, 0.75),
)
c.prose(
    "The coin usually brings <> tails, give or take $\\sqrt{20 \\times 0.75 \\times 0.25} \\approx <>$. So the cushion is <> tail.",
    20 * 0.25,
    math.sqrt(20 * 0.1875),
    6 - 5,
    about=True,
)
c.prose(
    "Kelly stakes <> on it, so a head multiplies Kelly's money by <> and a tail by <>.",
    2 * 0.75 - 1,
    2 * 0.75,
    2 * 0.25,
)


def kelly_who_stops(tosses, start=500, goal=1000):
    """The chance of a Kelly gambler on the 60% coin who stops as soon as they hold the goal."""
    playing, there = {0: 1.0}, 0.0  # heads so far: chance of still playing
    for n in range(1, tosses + 1):
        after = {}
        for heads, chance in playing.items():
            for new, p in ((heads + 1, 0.6), (heads, 0.4)):
                if start * 1.2**new * 0.8 ** (n - new) >= goal:
                    there += chance * p
                else:
                    after[new] = after.get(new, 0.0) + chance * p
        playing = after
    return there


stops = kelly_who_stops(100)
c.prose("If they stopped at \\$1,000 as well, their chance would be <>.", stops)
c.holds(
    "most of the difference between Kelly and the best strategy comes from that rule",
    stops - race(0.6, 100)[4] > 0.5 * (race(0.6, 100)[5] - race(0.6, 100)[4]),
)
c.holds(
    "exercise 7: four numbers with 100 tosses, ten with 10,000",
    (hard[100], hard[10_000]) == (4, 10)
    and "four numbers of tails make a difference in a game of 100 tosses, and ten in a game of 10,000"
    in c.text,
)
c.prose(
    "each one is much less likely, at most <> and not <>. So all together their chance goes down, from at most <> to at most <>.",
    pmf[10_000],
    pmf[100],
    hard[100] * pmf[100],
    hard[10_000] * pmf[10_000],
    about=True,
)
c.prose(
    r"have a chance of at most $10 \times 0.81\% \approx <>$.",
    hard[10_000] * pmf[10_000],
    about=True,
)
c.prose(
    "The nearest one is \\$<>, so the first bet is \\$<>. After a head they hold \\$<> and stand on a stone, and they may still have one tail. After a tail they hold \\$<>. Then the nearest stone of the next row is \\$<>, so they bet \\$<>,",
    750,
    rule(550, 3),
    550 + rule(550, 3),
    550 - rule(550, 3),
    500,
    rule(350, 2),
)
c.prose("That is a chance of <>, and not 60%.", by_tickets(550, 3))
c.prose(
    "A ticket costs \\$125, so you can buy four, and the four likeliest win with a chance of <>.",
    by_tickets(550, 3),
)
c.holds(
    "with $750 one tail is allowed, with $350 two heads are enough",
    allowed(750, 2) == 1 and allowed(350, 2) == 0,
)
c.holds("the friend's plan has 60%", after_bet(550, 450, 3) == P)

# --- the six pages (2026-12-20): numbers that the split added --------------------------------
c.prose(
    "With \\$499 your best chance is <>, and one dollar more lifts it to <>.",
    by_tickets(499, 3),
    by_tickets(500, 3),
)
# 7.2, the $450 played to the end
c.holds(
    "the $450 with four tosses: the bets of the answer are Breiman's",
    (rule(700, 3, G4), rule(1000, 2, G4), rule(1200, 1, G4)) == (300, 200, 400)
    and stones(2, G4) == [400, 1200, 1600]
    and stones(1, G4) == [800, 1600],
)
c.holds(
    "the $450 with four tosses wins with HHHH and three sequences with one tail",
    by_trying(450, 4, P, G4) == P**4 + 3 * P**3 * (1 - P),
)
# 7.3, the stones and the triangles of the $1,600 game
c.prose(
    "So the stones are at \\$<>, \\$<>, \\$<> and \\$<>, with \\$0 and \\$1,600 at the two ends.",
    *stones(4, G4)[:4],
)
c.prose(
    "So the stones are at \\$<>, \\$<> and \\$<>, again with \\$0 and \\$1,600.",
    *stones(3, G4)[:3],
)
_feet, _tops = [0, *stones(3, G4)], stones(4, G4)[:4]
c.holds(
    "the triangles of the $1,600 game: heights 100, 300, 300, 100 and widths 200, 600, 600, 200",
    [rule(top, 4, G4) for top in _tops] == [100, 300, 300, 100]
    and [b - a for a, b in zip(_feet, _feet[1:])] == [200, 600, 600, 200]
    and "so the heights are \\$100, \\$300, \\$300 and \\$100. The widths are \\$200, \\$600, \\$600 and \\$200."
    in c.text,
)
c.holds(
    "the 40% coin: bet $250 on tails, and the best chance is 64.8% again",
    sum(sorted(chance_of(s, 1 - P) for s in sequences(3))[-4:]) == by_tickets(500, 3, P)
    and "so you bet $375 - 125 = 250$ dollars on tails" in c.text,
)
# 7.4, Kelly's tickets on the 75% coin
_hhh, _one = 500 * 1.5**3 / 8, 500 * 1.5**2 * 0.5 / 8
c.prose(
    "that is the same as $1{,}687.50/8 = <>$ dollars in the ticket HHH. It is <> of the \\$500, and $0.75^3 = <>$ is the chance of HHH.",
    _hhh,
    _hhh / 500,
    0.75**3,
)
c.prose(
    "which is \\$<> in the ticket. That is <> of the \\$500, and $0.75^2 \\times 0.25 = <>$.",
    _one,
    _one / 500,
    0.75**2 * 0.25,
)
c.prose(
    "its chance is $0.75^3 + 3 \\times 0.75^2 \\times 0.25 = <> + <> = <>$.",
    0.75**3,
    3 * 0.75**2 * 0.25,
    by_tickets(500, 3, F(3, 4)),
)
n55 = far(0.55, 20_000)[0]
c.holds(
    f"the rule of thumb on the 55% coin: 4 x 490 is about 2,000, and the count is {n55}",
    round(4 * 490, -3) == 2000
    and round(n55, -2) == 1900
    and "$4 \\times 490 \\approx 2{,}000$ tosses. (Counted exactly, it is about 1,900.)"
    in c.text,
)
# 7.5, the starts with three tosses
c.prose("From \\$300 the best chance is <>, and Kelly has none.", both_chances(300)[0])
c.holds("Kelly has none from $300", both_chances(300)[1] == 0)
c.prose(
    "From \\$900 the best chance is <>, and Kelly has <>. That is a difference of only <> points.",
    *both_chances(900),
    100 * (both_chances(900)[0] - both_chances(900)[1]),
)
c.holds(
    "the largest difference with three tosses is the 64.8 points of the $500",
    dp.sup_gap_exact(P, 3)
    == both_chances(500)[0] - both_chances(500)[1]
    == F(648, 1000)
    and "It is 64.8 points. So \\$500 is a *worst start* for Kelly in this game."
    in c.text,
)
c.prose(
    "The best chance is $0.216 + 3 \\times 0.144 + 0.096 = <>$.", both_chances(700)[0]
)
c.prose(
    "Kelly ends with $700 \\times 1.2^3 = <>$ dollars after HHH, and with only $700 \\times 1.2^2 \\times 0.8 = <>$ dollars",
    700 * 1.2**3,
    700 * 1.2**2 * 0.8,
)
c.prose(
    "So Kelly's chance is <>. The difference is $74.4 - 21.6 = <>$ points.",
    both_chances(700)[1],
    100 * (both_chances(700)[0] - both_chances(700)[1]),
)
c.prose("The chance is $0.81/31.6 = <>$, so in step 1", 0.81 / math.sqrt(1000))
c.prose(
    "Kelly needs at most $1/0.0256 = <>$ times as much money", 1 / 0.0256, about=True
)
c.prose(
    "In step 2, $1.5^9 = <>$ is not enough and $1.5^{10} = <>$ is.", 1.5**9, 1.5**10
)
c.holds("nine factors are not enough for 39, ten are", 1.5**9 < 1 / 0.0256 < 1.5**10)
c.prose(
    "The true number is <>, because Kelly really needs only <> times as much money, and $1.5^7 = <>$ is more than that.",
    hard[1000],
    need[1000],
    1.5**7,
)
c.holds("six factors would not do", 1.5**6 < need[1000] < 1.5**7)
c.prose(
    "Seven tails less make Kelly $1.5^7 \\approx <>$ times as rich", 1.5**7, about=True
)
c.prose("Eight make them $1.5^8 \\approx <>$ times as rich", 1.5**8, about=True)
c.holds(
    "eight tails make up for 20 times too little, and seven do not",
    1.5**7 < 20 < 1.5**8,
)
# the largest difference, drawn on 7.5
for _n, _points in (
    (3, 65),
    (4, 69),
    (5, 67),
    (100, 37),
    (1_000, 19),
    (10_000, 8),
    (100_000, 3),
):
    _gap = float(dp.sup_gap_exact(P, _n)) if _n <= 10 else dp.sup_gap(0.6, _n)
    c.holds(
        f"the largest difference with {_n:,} tosses is {_points} points",
        round(100 * _gap) == _points,
    )

# --- the letters and the closer ------------------------------------------------------------
c.prose("$\\phi_3(0.3) = <>$", dp.phi(P, 3, F(3, 10)))
c.prose("$\\phi_3^*(0.5) = <>$", dp.phi_star(P, 3, F(1, 2)))
closer = re.search(r"\n((?:[A-Z][a-z']*\. ?){8,12})\n", c.raw)
c.holds("the closer has 8 to 12 words", closer is not None)


# --- tbl-rv: the random variables and their distributions (2026-12-19) ---------------------------
def _mean_sd(values, chances):
    mean = sum(v * w for v, w in zip(values, chances))
    return mean, math.sqrt(sum(v * v * w for v, w in zip(values, chances)) - mean**2)


_best = _mean_sd([1000, 0], [0.648, 0.352])
c.cell("tbl-rv: best strategy, mean money", _best[0], "648")
c.cell("tbl-rv: best strategy, sd", _best[1], "478", about=True)
_kelly_money = [500 * 1.2 ** (3 - t) * 0.8**t for t in range(4)]
_kelly_chances = [binom(3, 0.4).pmf(t) for t in range(4)]
for money, chance, printed_money, printed_chance in zip(
    _kelly_money,
    _kelly_chances,
    ("864", "576", "384", "256"),
    ("0.216", "0.432", "0.288", "0.064"),
):
    c.cell(f"tbl-rv: Kelly holds {printed_money}", money, printed_money)
    c.cell(f"tbl-rv: ... with chance {printed_chance}", chance, printed_chance)
c.cell(
    "tbl-rv: Kelly, mean money",
    _mean_sd(_kelly_money, _kelly_chances)[0],
    "562",
    about=True,
)
c.cell(
    "tbl-rv: Kelly, sd", _mean_sd(_kelly_money, _kelly_chances)[1], "187", about=True
)
c.cell("tbl-rv: mean tails in 100 tosses", binom(100, 0.4).mean(), "40")
c.cell("tbl-rv: sd of the tails in 100 tosses", binom(100, 0.4).std(), "4.9")
c.cell(
    "Kelly's chance is the chance of at most 43 tails",
    binom(100, 0.4).cdf(43),
    "76.3%",
)
c.cell(
    "the best chance: at most 49 tails, and half of 50",
    binom(100, 0.4).cdf(49) + 0.5 * binom(100, 0.4).pmf(50),
    "97.8%",
)
c.cell("the normal curve below the mean plus two sd", norm.cdf(2), "98%", about=True)

# --- the second pass: as the deadline moves away (2026-12-21) ------------------------------
# Every number of the sections "As the deadline moves away", their tables {#tbl-n}, the lab
# steps and the new exercises, recomputed with binomial sums. The lab's tiles are checked
# against the same numbers by widgets/check_nlab.mjs.
WORLD_GDP = 1.17e14
MU60 = 0.6 * math.log(1.2) + 0.4 * math.log(0.8)


def tables_n():
    """Every pipe table captioned {#tbl-n}, in page order: one each on 7.1 to 7.5."""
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


def sci(log10v, mantissa, exponent):
    """Does mantissa x 10^exponent print the number whose log10 is log10v?"""
    e = math.floor(log10v)
    return e == exponent and abs(10 ** (log10v - e) - mantissa) <= 0.05 + 1e-9


def says(phrase):
    return " ".join(phrase.split()) in c.text


def best_half(n, p=0.6):
    """The best chance from $500: the heads outnumber the tails, and half of a tie."""
    more = binom.sf(n // 2, n, p)
    return more + (0.5 * binom.pmf(n // 2, n, p) if n % 2 == 0 else 0.0)


def best_half_miss(n, p=0.6):
    """1 - best_half, without the rounding of 1 - (something near 1)."""
    tie = binom.pmf(n // 2, n, p) if n % 2 == 0 else 0.0
    return binom.cdf(n // 2, n, p) - tie + 0.5 * tie


def log_fair_cdf(n):
    """Log P(at most j tails) on a fair coin, for j = 0..n."""
    t = np.arange(n + 1)
    return np.logaddexp.accumulate(binom.logpmf(t, n, 0.5))


def allowance_of(n, x):
    """The most tails j with which every sequence is bought: the fair chance of at most j
    tails is at most x/1000 (-1: not even the ticket with no tail).
    """
    lf = log_fair_cdf(n)
    ok = np.flatnonzero(lf <= math.log(x / GOAL) + 1e-12)
    return int(ok[-1]) if ok.size else -1


def kelly_allowance(n, x, p):
    """The most tails with which x (2p)^heads (2q)^tails is still $1,000 (-1: none)."""
    q = 1 - p
    t = (n * math.log(2 * p) - math.log(GOAL / x)) / math.log(p / q)
    return max(-1, math.floor(t + 1e-12))


def cushion(n, p):
    q = 1 - p
    return (kelly_allowance(n, 500, p) - n * q) / math.sqrt(n * p * q)


def hard_start(n, p):
    """The stone of nq tails (rounded): log10 of its price, Kelly's allowance from there,
    the numbers in between, the chance of the likeliest number of tails, both chances.
    """
    q = 1 - p
    j0 = round(n * q)
    lf = log_fair_cdf(n)[j0]
    kj = math.floor((n * math.log(2 * p) + lf) / math.log(p / q) + 1e-12)
    top = binom.pmf(math.floor((n + 1) * q), n, q)
    return {
        "log10": 3 + lf / math.log(10),
        "j0": j0,
        "kj": kj,
        "between": j0 - kj,
        "top": top,
        "best": binom.cdf(j0, n, q),
        "kelly": binom.cdf(kj, n, q),
    }


def tallest(n):
    return 500 * binom.pmf((n - 1) // 2, n - 1, 0.5)


T71, T72, T73, T74, T75 = tables_n()

# 7.1: the likeliest half of the tickets ---------------------------------------------------
for n in range(1, 21):
    c.holds(
        f"7.1: best_half({n}) is dp.phi(3/5, {n}, 1/2), exactly",
        abs(best_half(n) - float(dp.phi(P, n, F(1, 2)))) < 1e-12,
    )
for n in (100, 101, 1000):
    c.holds(
        f"7.1: best_half({n}) is dp.phi at $500",
        abs(best_half(n) - dp.phi(0.6, n, F(1, 2))) < 1e-12,
    )
# when n is odd the sequences with more heads are exactly half; when even, half of the rest
for n in range(1, 30):
    more = sum(comb(n, t) for t in range(n + 1) if t < n - t)
    tie = comb(n, n // 2) if n % 2 == 0 else 0
    c.holds(
        f"7.1: {n} tosses: more heads + half the ties is half", 2 * more + tie == 2**n
    )
c.prose(
    "With three tosses that is the chance of two or three heads, <>, as before.",
    binom.sf(1, 3, 0.6),
)
c.prose(
    r"With ten tosses that is $<> + \frac12 \times <> = <>$, the 73.3% that the program found above.",
    binom.sf(5, 10, 0.6),
    binom.pmf(5, 10, 0.6),
    best_half(10),
)
c.prose(
    r"With 100 tosses left it is <>, and with 1,000 tosses left it misses 1 by $8.4 \times 10^{-11}$, less than once in ten billion games.",
    best_half(100),
)
c.holds(
    "7.1: the miss at 1,000 tosses is 8.4e-11, under one in ten billion",
    sci(math.log10(best_half_miss(1000)), 8.4, -11) and best_half_miss(1000) < 1e-10,
)
c.prose(
    r"In 100 tosses the coin brings <> heads on average, give or take $\sqrt{npq} = \sqrt{<>} = <>$.",
    60,
    24,
    math.sqrt(24),
)
c.holds(
    "7.1: a tie is two give-or-takes below 60 heads",
    abs((60 - 50) / math.sqrt(24) - 2) < 0.1,
)
c.holds(
    "7.1: the bell curve: about 2 games in 100 that far below",
    0.015 < norm.cdf(-2) < 0.025,
)
c.holds(
    "7.1: six and a half give-or-takes with 1,000 tosses",
    abs((0.6 - 0.5) * 1000 / math.sqrt(240) - 6.5) < 0.1,
)
c.cell(
    "tbl-n 7.1: a ticket with 10 tosses left, in cents",
    100 * GOAL / 2**10,
    "98",
    about=True,
)
c.holds(
    "7.1: a ticket costs less than a cent from 17 tosses on",
    GOAL / 2**16 >= 0.01 > GOAL / 2**17,
)
c.holds("tbl-n 7.1: the cells of the price row", T71[0][2] == "98 cents")
c.cell("tbl-n 7.1: tickets that $500 buy", 2**9, T71[1][2])
c.cell("tbl-n 7.1: the most tails allowed", allowance_of(10, 500), T71[2][2])
c.holds(
    "7.1: the allowance is (n-1)/2 for odd n and n/2 - 1 for even n",
    all(allowance_of(n, 500) == (n - 1) // 2 for n in range(1, 400, 2))
    and all(allowance_of(n, 500) == n // 2 - 1 for n in range(2, 400, 2)),
)
c.cell("tbl-n 7.1: the best chance", best_half(10), T71[3][2])
c.prose(
    r"Four tosses are worth no more than three: from \$500 the best chance is <> both times.",
    best_half(4),
)
for p in (F(51, 100), P, F(3, 4)):
    ok = all(
        dp.phi(p, 2 * m, F(1, 2)) == dp.phi(p, 2 * m - 1, F(1, 2)) for m in range(1, 16)
    )
    c.holds(
        f"7.1: from $500 an even number of tosses is worth the odd one below, exactly, p = {p}",
        ok,
    )
for p in (0.51, 0.6, 0.75):
    ok = all(
        abs(best_half(2 * m, p) - best_half(2 * m - 1, p)) < 1e-12
        for m in range(1, 1001)
    )
    c.holds(f"7.1: ... and in floats up to 2,000 tosses, p = {p}", ok)
phi10_100 = dp.phi(0.6, 100, F(1, 100))
phi10_1000 = dp.phi(0.6, 1000, F(1, 100))
phi1_1000 = dp.phi(0.6, 1000, F(1, 1000))
c.prose(
    r"With \$10 and 100 tosses left, your money buys every ticket with at most <> tails, and your best chance is <>.",
    allowance_of(100, 10),
    phi10_100,
)
c.prose(
    r"With 1,000 tosses left the same \$10 buy every ticket with at most <> tails, and some with <>, and you miss the goal in only <> games out of a million.",
    allowance_of(1000, 10),
    allowance_of(1000, 10) + 1,
    round(1e6 * (1 - phi10_1000)),
)
c.holds(
    "7.1: $10 buys some tickets with 463 tails",
    10 / GOAL > math.exp(log_fair_cdf(1000)[462]),
)
c.prose(
    r"Even \$1 buys every ticket with at most <> tails, and wins with a chance of <>.",
    allowance_of(1000, 1),
    phi1_1000,
)
first = next(n for n in range(1, 400) if allowance_of(n, 10) / n > 0.4)
c.holds(
    f"7.1: with $10 the share passes 40% at about 150 tosses ({first})",
    145 <= first <= 155,
)
c.holds(
    "7.1: ... and never reaches one half up to 1,000 tosses",
    all(allowance_of(n, 10) / n < 0.5 for n in range(1, 1001, 7)),
)
c.prose(
    r"With 1,000 tosses left the best chance is only <>. The coin brings <> tails on average, give or take <>, and your tickets allow <>, less than one give-or-take more.",
    best_half(1000, 0.51),
    490,
    math.sqrt(1000 * 0.51 * 0.49),
    allowance_of(1000, 500),
)
c.holds(
    "7.1: 499 is less than one give-or-take above 490",
    (499 - 490) / math.sqrt(249.9) < 1,
)
c.prose("With 10,000 tosses left it is <>.", best_half(10_000, 0.51))
c.prose(
    "in 101 tosses the coin brings <> heads on average, give or take <>.",
    101 * 0.6,
    math.sqrt(101 * 0.24),
)
c.prose(r"51 heads are $(60.6 - 51)/4.9 = <>$ give-or-takes", (60.6 - 51) / 4.9)
c.prose("A program says <>.", best_half(101))
c.prose(
    "With 100 tosses left the chance of more heads than tails is <>, but the best chance is <>.",
    binom.sf(50, 100, 0.6),
    best_half(100),
)
c.prose(
    r"The chance of a tie is <>, and half of it is <> points. That makes $<> + <> = <>$.",
    binom.pmf(50, 100, 0.6),
    0.5 * binom.pmf(50, 100, 0.6) * 100,
    binom.sf(50, 100, 0.6),
    0.5 * binom.pmf(50, 100, 0.6),
    best_half(100),
)

# 7.2: a stone costs a fair coin's chance, and wins with your coin's ------------------------
stones_ok = []
for n in range(1, 16):
    for j in range(0, n + 1):
        x = F(
            sum(comb(n, t) for t in range(j + 1)), 2**n
        )  # the stone, as a share of the goal
        win = sum(comb(n, t) * P ** (n - t) * (1 - P) ** t for t in range(j + 1))
        fair = sum(F(comb(n, t), 2**n) for t in range(j + 1))
        stones_ok.append(x == fair and dp.phi(P, n, x) == win)
c.holds(
    "7.2: every stone costs a fair coin's chance and wins with the coin's, n up to 15",
    all(stones_ok),
)
c.holds(
    "7.2: with three tosses, at most one tail: 1/8 + 3/8 = 1/2",
    F(1, 8) + F(3, 8) == F(1, 2),
)


def stone(n, j):
    return GOAL * binom.cdf(j, n, 0.5)


c.prose(
    r"With 1,000 tosses left, the stone of 450 tails costs <> cents, and it wins with a chance of <>.",
    100 * stone(1000, 450),
    binom.cdf(450, 1000, 0.4),
    about=True,
)
c.holds(
    "tbl-n 7.2: a ticket with 1,000 tosses left",
    sci(3 - 1000 * math.log10(2), 9.3, -299)
    and r"$\$9.3 \times 10^{-299}$" in T72[0][2],
)
c.cell(
    "tbl-n 7.2: the stone of 450 tails, in cents",
    100 * stone(1000, 450),
    T72[1][2].split()[0],
    about=True,
)
c.cell("tbl-n 7.2: its chance", binom.cdf(450, 1000, 0.4), T72[2][2])
c.holds("tbl-n 7.2: the tails the coin brings", T72[3][2] == "400, give or take 15.5")
c.cell("tbl-n 7.2: give or take", math.sqrt(240), "15.5")
c.holds(
    "7.2: the stone of half the tosses closes in on $500 from above",
    stone(100, 50) > stone(1000, 500) > stone(100_000, 50_000) > 500,
)
c.holds(
    "7.2: at the coin's share the chance closes in on one half",
    binom.cdf(40, 100, 0.4)
    > binom.cdf(400, 1000, 0.4)
    > binom.cdf(40_000, 100_000, 0.4)
    > 0.5,
)
c.holds("7.2: an allowance of 55% closes in on $1,000", stone(1000, 550) > 999)
c.prose(
    r"The allowance is one tail, its stone is \$<>, and it wins with a chance of <>.",
    stone(3, 1),
    binom.cdf(1, 3, 0.4),
)
c.holds("7.2: 34% of 3 tosses is one tail", math.floor(0.34 * 3) == 1)
c.prose(
    r"The price falls from \$<> to <> cents, and the chance climbs from <> to <>.",
    stone(100, 45),
    100 * stone(1000, 450),
    binom.cdf(45, 100, 0.4),
    binom.cdf(450, 1000, 0.4),
    about=True,
)
c.prose(
    r"The stone of half of the tosses costs \$<> with 100 tosses left, and \$<> with 1,000.",
    stone(100, 50),
    stone(1000, 500),
)
c.prose(
    r"It wins with a chance of <>, and then $1 - 6.7 \times 10^{-11}$.",
    binom.cdf(50, 100, 0.4),
)
c.holds(
    "7.2: ... misses 1 by 6.7e-11", sci(math.log10(binom.sf(500, 1000, 0.4)), 6.7, -11)
)
c.prose(
    r"The price still goes to \$0: \$<> with 100 tosses left, and $\$1.4 \times 10^{-7}$ with 1,000.",
    stone(100, 40),
)
c.holds(
    "7.2: the stone of 400 tails costs 1.4e-7",
    sci(math.log10(stone(1000, 400)), 1.4, -7),
)
c.prose(
    "But the chance stays near one half, at <> and then <>.",
    binom.cdf(40, 100, 0.4),
    binom.cdf(400, 1000, 0.4),
)
c.holds(
    "7.2: the stone of 350 tails costs 8.1e-19 and wins with 6.5e-4",
    sci(3 + log_fair_cdf(1000)[350] / math.log(10), 8.1, -19)
    and sci(math.log10(binom.cdf(350, 1000, 0.4)), 6.5, -4),
)
c.holds(
    "7.2: on the 70% coin it wins with 1 - 2.9e-4",
    sci(math.log10(binom.sf(350, 1000, 0.3)), 2.9, -4),
)
c.prose(
    r"But this coin brings only <> tails on average",
    300,
)
c.prose(
    r"Your coin brings 400 tails on average, give or take $\sqrt{1{,}000 \times 0.6 \times 0.4} = <>$. So 450 tails are $(450 - 400)/15.5 = <>$ give-or-takes above the average.",
    math.sqrt(240),
    50 / 15.5,
)
c.prose(
    r"A fair coin brings 500 tails on average, give or take $\sqrt{1{,}000}/2 = <>$. So 450 tails are $(500 - 450)/15.8 = <>$ give-or-takes below its average",
    math.sqrt(1000) / 2,
    50 / 15.8,
)
c.holds(
    "7.2: more than three give-or-takes in about 1 game in 1,000; both sides below 1 in 1,000",
    0.0005 < norm.sf(3) < 0.002
    and binom.sf(450, 1000, 0.4) < 0.001
    and binom.cdf(450, 1000, 0.5) < 0.001,
)

# 7.3: the triangles get lower ---------------------------------------------------------------
tall_ok = []
for n in range(1, 31):
    m = n - 1
    widest = max(dp.tent(m, x) for x in dp.midpoints(m))
    tall_ok.append(GOAL * widest == F(500 * comb(m, m // 2), 2**m))
c.holds(
    "7.3: the tallest triangle is $500 binom(n - 1, middle, 1/2), n up to 30, exactly",
    all(tall_ok),
)
foot_ok = []
for n in range(1, 41):
    half = F(1, 2)
    if n % 2:  # $500 is a stone of the own row
        foot_ok.append(
            sum(F(comb(n, t), 2**n) for t in range((n - 1) // 2 + 1)) == half
        )
    else:  # $500 is a stone of the next row, a foot
        foot_ok.append(
            sum(F(comb(n - 1, t), 2 ** (n - 1)) for t in range(n // 2)) == half
        )
    foot_ok.append((dp.tent(n - 1, half) == 0) == (n % 2 == 0))
c.holds("7.3: $500 is a top for odd n and a foot for even n, n up to 40", all(foot_ok))
c.holds(
    "7.3: from $500 with odd n you bet the tallest triangle",
    all(
        abs(GOAL * float(dp.tent(n - 1, F(1, 2))) - tallest(n)) < 1e-9
        for n in range(1, 41, 2)
    ),
)
c.holds(
    "7.3: three tosses: 500 binom(2, 1, 1/2) = 250",
    500 * comb(2, 1) / 4 == 250,
)
c.holds("7.3: 500 x 0.399 x 2 is 399", abs(500 * 0.399 * 2 - 399) < 1e-9)
c.prose(
    r"With 100 tosses left that gives $399/\sqrt{99} = <>$ dollars, and the exact height is \$<>.",
    399 / math.sqrt(99),
    tallest(100),
)
c.prose(r"With 10,000 tosses left both are \$<>.", tallest(10_000))
c.holds("7.3: ... and the formula too", round(399 / math.sqrt(9999), 2) == 3.99)
c.cell("tbl-n 7.3: the middle width at 100", 2 * tallest(100), T73[1][2].split()[0])
c.cell("tbl-n 7.3: the middle height at 100", tallest(100), T73[2][2].split()[0])
c.cell("tbl-n 7.3: the tallest at 100", tallest(100), T73[3][2])
c.holds(
    "tbl-n 7.3: the best bet from $500 at 100 is $0",
    T73[4][2] == r"\$0" and dp.tent(99, F(1, 2)) == 0,
)
c.holds("tbl-n 7.3: Kelly's bet", T73[5][2] == r"\$100")
c.holds(
    "7.3: the tallest triangle never grows, and is first below $100 at 16 tosses",
    all(tallest(n) <= tallest(n - 1) * (1 + 1e-12) for n in range(2, 3000))
    and tallest(15) > 100 > tallest(16),
)
c.prose(
    r"With 10,000 tosses left the tallest triangle is \$<>, a twenty-fifth of Kelly's \$100.",
    tallest(10_000),
)
c.holds("7.3: a twenty-fifth", round(100 / tallest(10_000)) == 25)
c.prose(
    r"The tallest triangle is \$<>, then \$<>, \$<> and \$<>.",
    tallest(10),
    tallest(100),
    tallest(1000),
    tallest(10_000),
)
c.holds(
    "7.3: a hundredfold n, about ten times lower",
    all(9 < tallest(n) / tallest(100 * n) < 11 for n in (10, 100)),
)
c.prose(
    r"\$<>, \$<>, \$<>, \$<>, and then \$<> with 15 tosses left.",
    tallest(3),
    tallest(5),
    tallest(7),
    tallest(9),
    tallest(15),
)
c.prose(r"With 25 tosses left it is \$<>, which is less.", tallest(25))
c.holds("7.3: more than sixty times", 250 / tallest(10_000) > 60)
c.prose(
    r"On the bell curve that chance is about $0.399/10 = <>$, so the bet is about $500 \times 0.0399 = <>$ dollars. The program says \$<>.",
    0.0399,
    500 * 0.0399,
    tallest(401),
)
c.holds("7.3: 400 tosses: 200 tails, give or take 10", math.sqrt(400 * 0.25) == 10)
c.holds("7.3: five times as much", round(100 / tallest(401)) == 5)

# 7.4: Kelly's allowance closes in on 45% -----------------------------------------------------
pq = P * P + (1 - P) * (1 - P)
c.holds(
    "7.4: p 2p + q 2q = 2p^2 + 2q^2 = 1 + (p - q)^2 = 1.04",
    2 * pq == 1 + (2 * P - 1) ** 2 == F(104, 100),
)
log_mean = math.log(500) + 1000 * math.log(1.04)
# the same mean, summed over the heads
h = np.arange(1001)
log_terms = binom.logpmf(h, 1000, 0.6) + h * math.log(1.2) + (1000 - h) * math.log(0.8)
c.holds(
    "7.4: the mean of Kelly's money at 1,000 tosses, by the heads and by the formula: 5.4e19",
    abs(math.log(500) + np.logaddexp.reduce(log_terms) - log_mean) < 1e-9
    and sci(log_mean / math.log(10), 5.4, 19),
)
c.holds(
    "7.4: the mean passes the world's GDP at 668 tosses",
    500 * 1.04**667 < WORLD_GDP < 500 * 1.04**668,
)
c.holds(
    "7.4: the middle game passes it at 1,301",
    500 * math.exp(1300 * MU60) < WORLD_GDP < 500 * math.exp(1301 * MU60),
)
c.holds(
    "7.4: the middle game at 1,000 tosses: 2.8e11",
    sci(math.log10(500) + 1000 * MU60 / math.log(10), 2.8, 11),
)
c.prose(r"with $\mu^* = <>$ on the 60% coin", MU60)
c.prose(
    r"With 100 tosses of the 60% coin it is $(100 \times <> - <>)/<> = <>$, so 43 tails, as above.",
    math.log(1.2),
    math.log(2),
    math.log(1.5),
    (100 * 0.18232 - 0.69315) / 0.40547,
)
share = math.log(1.2) / math.log(1.5)
c.prose(r"\frac{\log 2p}{\log(p/q)} = \frac{\log 1.2}{\log 1.5} = <>", share)
c.prose(r"That is the <> of [Part 6.1]", 1 - share)
for p in (0.51, 0.6, 0.75):
    ok = all(
        kelly_allowance(n, 500, p) == max(-1, n - dp.heads_needed(p, n, 0.5))
        for n in range(1, 3001)
    )
    c.holds(
        f"7.4: Kelly's allowance by the formula and by dp.heads_needed, p = {p}", ok
    )
c.holds(
    "7.4: the best strategy's margin is twice Kelly's",
    abs((0.5 - 0.4) / (share - 0.4) - 2) < 0.05,
)
c.holds(
    "tbl-n 7.4: the two money cells",
    T74[0][2] == r"$\$5.4 \times 10^{19}$" and T74[1][2] == r"$\$2.8 \times 10^{11}$",
)
c.cell(
    "tbl-n 7.4: Kelly's allowance",
    kelly_allowance(1000, 500, 0.6),
    T74[2][2].split()[0],
)
c.cell("tbl-n 7.4: the best allowance", allowance_of(1000, 500), T74[3][2].split()[0])
c.cell("tbl-n 7.4: the cushion", cushion(1000, 0.6), T74[4][2])
c.cell("tbl-n 7.4: Kelly's chance", binom.cdf(447, 1000, 0.4), T74[5][2])
c.holds("tbl-n 7.4: the best chance", T74[6][2] == r"$1 - 8.4 \times 10^{-11}$")
c.prose(
    "Kelly allows <> tails, and then <>. The best strategy allows <>, and then <>. Kelly's cushion grows from <> give-or-takes to <>, and Kelly's chance from <> to <>.",
    kelly_allowance(100, 500, 0.6),
    kelly_allowance(1000, 500, 0.6),
    allowance_of(100, 500),
    allowance_of(1000, 500),
    cushion(100, 0.6),
    cushion(1000, 0.6),
    binom.cdf(43, 100, 0.4),
    binom.cdf(447, 1000, 0.4),
)
c.prose(
    "it is <>, and then <>. Kelly's chance passes 98% on the way, from <> to <>.",
    cushion(400, 0.6),
    cushion(500, 0.6),
    binom.cdf(kelly_allowance(400, 500, 0.6), 400, 0.4),
    binom.cdf(kelly_allowance(500, 500, 0.6), 500, 0.4),
)
c.holds(
    "7.4: the middle money at 1,200 and 1,500 tosses: 1.6e13 and 6.5e15",
    sci(math.log10(500) + 1200 * MU60 / math.log(10), 1.6, 13)
    and sci(math.log10(500) + 1500 * MU60 / math.log(10), 6.5, 15),
)
c.prose(
    "With 100,000 tosses left Kelly allows <> tails, <> of them, and the cushion is <> give-or-takes.",
    kelly_allowance(100_000, 500, 0.6),
    kelly_allowance(100_000, 500, 0.6) / 100_000,
    cushion(100_000, 0.6),
)
c.holds(
    "7.4: Kelly's chance at 100,000 misses 1 by 5.6e-223",
    sci(
        math.log10(binom.sf(kelly_allowance(100_000, 500, 0.6), 100_000, 0.4)),
        5.6,
        -223,
    ),
)
share51 = math.log(1.02) / math.log(51 / 49)
c.prose(
    "Now Kelly's allowance closes in on <> of the tosses, only half a point above the 49% of tails",
    share51,
)
c.prose(
    "With 1,000 tosses left the cushion is <>, and Kelly's chance is <>. With 10,000 it is <>, and <>.",
    cushion(1000, 0.51),
    binom.cdf(kelly_allowance(1000, 500, 0.51), 1000, 0.49),
    cushion(10_000, 0.51),
    binom.cdf(kelly_allowance(10_000, 500, 0.51), 10_000, 0.49),
)
c.prose(
    "The cushion passes 2 between 40,000 and 50,000 tosses, where it is <> and then <>. With 100,000 tosses left it is <>, and Kelly's chance is <>.",
    cushion(40_000, 0.51),
    cushion(50_000, 0.51),
    cushion(100_000, 0.51),
    binom.cdf(kelly_allowance(100_000, 500, 0.51), 100_000, 0.49),
)
share75 = math.log(1.5) / math.log(3)
c.prose(
    r"\log 1.5/\log 3 = <>/<> = <>",
    math.log(1.5),
    math.log(3),
    share75,
)
c.prose(
    "so Kelly's share is <> points above it. On the 60% coin the two shares are <> and 40%, only <> points apart.",
    100 * (share75 - 0.25),
    share,
    100 * (share - 0.4),
)
c.holds(
    "7.4: on the 75% coin the cushion grows more than twice as fast",
    (share75 - 0.25) / math.sqrt(0.1875) > 2 * (share - 0.4) / math.sqrt(0.24)
    and (share75 - 0.25) > 2 * (share - 0.4),
)
c.prose(
    "With 100 tosses left it is already <> give-or-takes, and Kelly's chance is <>.",
    cushion(100, 0.75),
    binom.cdf(kelly_allowance(100, 500, 0.75), 100, 0.25),
)
c.prose(
    r"1.17 \times 10^{14}/500 = <> \times 10^{11}$",
    1.17e14 / 500 / 1e11,
)
c.prose(
    r"\log(2.34 \times 10^{11}) = <>$",
    math.log(2.34e11),
)
c.prose(
    r"So $n > 26.179/0.0201355 = <>$, and it happens from <> tosses on.",
    26.179 / 0.0201355,
    math.floor(math.log(2.34e11) / MU60) + 1,
)

# 7.5: the hard start in letters -------------------------------------------------------------
HS = {
    (p, n): hard_start(n, p)
    for p in (0.6, 0.51)
    for n in (100, 1000, 10_000, 100_000, 1_000_000)
}
GAP = {
    (p, n): dp.sup_gap(p, n) for p in (0.6, 0.51) for n in (100, 1000, 10_000, 100_000)
}
c.holds(
    "7.5: dp.sup_gap is within p^n of dp.sup_gap_exact, n up to 12",
    all(
        abs(dp.sup_gap(float(p), n) - float(dp.sup_gap_exact(p, n)))
        <= float(p) ** n + 1e-12
        for n in range(1, 13)
        for p in (F(51, 100), P)
    ),
)
h6 = HS[(0.6, 100_000)]
c.holds(
    "tbl-n 7.5: the hard start at 100,000 tosses is 2.6e-874",
    sci(h6["log10"], 2.6, -874) and T75[0][2] == r"$\$2.6 \times 10^{-874}$",
)
c.cell("tbl-n 7.5: the best chance from there", h6["best"], T75[1][2])
c.cell("tbl-n 7.5: Kelly's chance from there", h6["kelly"], T75[2][2])
c.cell("tbl-n 7.5: the numbers in between", h6["between"], T75[3][2])
c.cell("tbl-n 7.5: the likeliest number of tails", h6["top"], T75[4][2])
c.cell("tbl-n 7.5: all together, at most", h6["between"] * h6["top"], T75[5][2])
c.cell("tbl-n 7.5: the largest difference", GAP[(0.6, 100_000)], T75[6][2])
c.holds(
    "7.5: the bound holds the difference from the hard start",
    all(
        HS[(0.6, n)]["best"] - HS[(0.6, n)]["kelly"]
        <= HS[(0.6, n)]["between"] * HS[(0.6, n)]["top"] + 1e-12
        for n in (100, 1000, 10_000, 100_000, 1_000_000)
    ),
)
c.holds(
    "7.5: from the hard start both chances close in on one half",
    all(
        abs(HS[(0.6, n)]["best"] - 0.5) < abs(HS[(0.6, 100)]["best"] - 0.5) + 1e-12
        for n in (1000, 10_000, 100_000)
    )
    and abs(HS[(0.6, 1_000_000)]["kelly"] - 0.5) < 0.02,
)
c.prose(r"which is $<>/\sqrt{n}$ on the 60% coin", 0.399 / math.sqrt(0.24))
c.prose(r"$p/q = 51/49 = <>$", 51 / 49)
c.prose(
    "28 with 1,000 tosses, 44 with 10,000, and 70 with 100,000",
)
c.holds(
    "7.5: 28, 44 and 70 numbers on the 51% coin",
    [HS[(0.51, n)]["between"] for n in (1000, 10_000, 100_000)] == [28, 44, 70],
)
c.holds(
    "7.5: each about as likely as on the 60% coin",
    all(
        abs(HS[(0.51, n)]["top"] / HS[(0.6, n)]["top"] - 1) < 0.03
        for n in (1000, 10_000, 100_000)
    ),
)
c.prose(
    "it is <> with 1,000 tosses, <> with 10,000, and still <> with 100,000. That is about where the 60% coin was with 1,000 tosses.",
    GAP[(0.51, 1000)],
    GAP[(0.51, 10_000)],
    GAP[(0.51, 100_000)],
)
c.holds("7.5: about where", abs(GAP[(0.51, 100_000)] - GAP[(0.6, 1000)]) < 0.02)
c.prose(
    "The largest difference is <>, then <>, <> and <>.",
    *(GAP[(0.6, n)] for n in (100, 1000, 10_000, 100_000)),
)
c.prose(
    "From the hard start, <> numbers of tails lie between the two allowances, then <>, <> and <>.",
    *(HS[(0.6, n)]["between"] for n in (100, 1000, 10_000, 100_000)),
)
c.prose(
    "The likeliest number of tails has a chance of <>, then <>, <> and <>.",
    *(HS[(0.6, n)]["top"] for n in (100, 1000, 10_000, 100_000)),
)
c.prose(
    "So all the numbers in between together have a chance of at most <>, then <>, <> and <>.",
    *(
        HS[(0.6, n)]["between"] * HS[(0.6, n)]["top"]
        for n in (100, 1000, 10_000, 100_000)
    ),
)
c.prose(
    "The largest difference is <>, then <>, and then <>. A game of four tosses is the worst for Kelly.",
    *(float(dp.sup_gap_exact(P, n)) for n in (3, 4, 5)),
)
c.holds(
    "7.5: four tosses is the largest of all",
    all(dp.sup_gap_exact(P, 4) >= dp.sup_gap_exact(P, n) for n in range(1, 13)),
)
c.prose(
    r"It is \$<> with 100 tosses left, $\$1.4 \times 10^{-7}$ with 1,000, and $\$8.7 \times 10^{-87}$ with 10,000.",
    10 ** HS[(0.6, 100)]["log10"],
)
c.holds(
    "7.5: the hard starts at 1,000 and 10,000 tosses",
    sci(HS[(0.6, 1000)]["log10"], 1.4, -7)
    and sci(HS[(0.6, 10_000)]["log10"], 8.7, -87),
)
c.prose(
    "With 1,000 tosses left the largest difference is <>, and <> numbers of tails lie between the two allowances. With 10,000 it is <>, with <> numbers, and with 100,000 it is <>, with <>.",
    GAP[(0.51, 1000)],
    HS[(0.51, 1000)]["between"],
    GAP[(0.51, 10_000)],
    HS[(0.51, 10_000)]["between"],
    GAP[(0.51, 100_000)],
    HS[(0.51, 100_000)]["between"],
)
h1m = HS[(0.6, 1_000_000)]
c.prose(
    r"The likeliest number of tails has a chance of about $0.81/\sqrt{1{,}000{,}000} = 0.81/1{,}000 = <>$. So all of them together have a chance of at most $15 \times 0.081\% \approx <>$",
    0.81 / 1000,
    15 * 0.00081,
)
c.prose(
    "A program finds exactly <> numbers, from <> to <> tails, and a difference of <> from the hard start.",
    h1m["between"],
    h1m["kj"] + 1,
    h1m["j0"],
    h1m["best"] - h1m["kelly"],
)
c.holds(
    "7.5: about three more numbers per tenfold, 12 + 3 = 15",
    HS[(0.6, 100_000)]["between"] + 3 == h1m["between"],
)
c.prose(
    "and 3.1% with 100,000 tosses; on the 51% coin, where one tail less makes Kelly only 1.04 times as rich, the largest difference is still <> with 100,000 tosses.",
    GAP[(0.51, 100_000)],
)
c.holds(
    "7.5: the 3.1% of the summary", round(100 * h6["between"] * h6["top"], 1) == 3.1
)

# 7.6: the bullet ----------------------------------------------------------------------------
c.prose(
    r"plus half the chance of a tie when $n$ is even: <> with 3 tosses left, and <> with 100",
    best_half(3),
    best_half(100),
)
c.prose(
    "is more than the world's GDP for a year from <> tosses on, but the chance asks only whether Kelly holds",
    668,
)
c.prose(
    "so Kelly's chance goes to 1 as well: <> with 100 tosses left, and <> with 1,000",
    binom.cdf(43, 100, 0.4),
    binom.cdf(447, 1000, 0.4),
)
c.prose(
    "And from the worst start the two chances differ by <> points with 100 tosses left, and by <> points with 100,000",
    100 * GAP[(0.6, 100)],
    100 * GAP[(0.6, 100_000)],
    about=True,
)

# --- the notation pass (Ravi, 2026-12-21) -----------------------------------------------
# Kelly's money is z_n(h; f^*), never g^*; every page says who decides what; no old form is left.
for snippet in (
    r"S_n^* = 500\, z_n(N_n; f^*), \qquad \text{where } z_n(h; f^*) = (2p)^h (2q)^{n - h}",
    r"From $x$ dollars Kelly holds $x\, z_n(N_n; f^*)$ when the bell rings",
    "**Who decides what.** You decide which tickets to buy, and that is the whole plan:",
    r"**Who decides what.** You decide the allowance $j$, and with it the stone that you buy.",
    "**Who decides what.** You decide every bet, and Breiman's best bet depends only on the money",
    r"**Who decides what.** Kelly decides nothing: the stake is $f^*(p)$ on every toss, whatever the deadline.",
    r"**Who decides what.** You decide the strategy, Kelly's or the best one, and the start $x$ is given.",
):
    c.prose(snippet)
# the chance of a record of n tosses with h heads is p^h q^(n - h): the sum over records is 1,
# and grouped by h it is binom(n, h, p)

for n_ in (3, 10):
    by_h = {}
    for rec in product((0, 1), repeat=n_):
        h = sum(rec)
        by_h[h] = by_h.get(h, 0) + 0.6**h * 0.4 ** (n_ - h)
    c.holds(
        f"7.1: records grouped by their heads give binom(n, h, p), n = {n_}",
        all(
            abs(by_h[h] - math.comb(n_, h) * 0.6**h * 0.4 ** (n_ - h)) < 1e-12
            for h in by_h
        ),
    )
# 7.4: Kelly's allowance is the floor of (n log 2p - log 2)/log(p/q): 447 at 1,000 tosses
c.holds(
    "7.4: floor((1000 log 1.2 - log 2)/log 1.5) = 447",
    math.floor((1000 * math.log(1.2) - math.log(2)) / math.log(1.5)) == 447,
)
# 7.5: the likeliest number of tails at 100,000 tosses: max_t binom(n, t, q) is about 0.399/sqrt(npq)
c.holds(
    "7.5: max_t binom(100000, t, 0.4) is within 0.1% of 0.399/sqrt(npq)",
    abs(binom.pmf(40_000, 100_000, 0.4) / (0.39894 / math.sqrt(24_000)) - 1) < 1e-3,
)
for old in (
    r"\\mu\(f\)",
    r"\\sigma\(f\)",
    r"g\(N_n\)",
    r"(?<![a-z_])g\(h\)",
    r"g\^\*",
    r"\\mu\(0\.\d+\)",
    r"\\mu\(f\^\*\)",
    r"f\^\* = p - q",
):
    c.holds(f"no Part 7 page writes {old}", not re.search(old, c.raw))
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
