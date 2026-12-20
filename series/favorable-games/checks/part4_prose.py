"""Recompute every number that Part 4 writes by hand, and test its claims.

The lab's numbers are checked by widgets/check_part4.mjs.
"""

import math
import random
from fractions import Fraction
from itertools import product

import numpy as np
from prosecheck import Checker, num

# Part 4 is five pages. A number may stand on any of them.
PAGES = (
    "favorable-games-martingales",
    "favorable-games-freeze-a-lead",
    "favorable-games-the-trader",
    "favorable-games-ratio-settles",
    "favorable-games-press-play-4",
)
c = Checker(*PAGES)
P, Q = 0.6, 0.4
SIX, FOUR = Fraction(6, 10), Fraction(4, 10)
FIFTH = Fraction(1, 5)


def factor(toss, f):
    """What one toss multiplies the ratio to Kelly by, when you stake f."""
    return (1 + f) / Fraction(12, 10) if toss == "H" else (1 - f) / Fraction(8, 10)


def path_of(strategy, tosses):
    ratio, out = Fraction(1), [Fraction(1)]
    for k, toss in enumerate(tosses):
        ratio *= factor(toss, strategy(tosses[:k]))
        out.append(ratio)
    return out


def ways(n):
    """Every way that n tosses can land, with its chance."""
    for w in product("HT", repeat=n):
        yield "".join(w), SIX ** w.count("H") * FOUR ** w.count("T")


# --- the tree ------------------------------------------------------------------------------------
def look_back(past):
    if past == "":
        return Fraction(1, 2)
    return Fraction(1) if past[-1] == "H" else Fraction(0)


box = {w: path_of(look_back, w)[-1] for n in range(3) for w, _ in ways(n)}
c.prose(
    "At the start of the tree we were left with the mean ratio of the whole game, and it was 1."
)
c.prose("That was one gambler and a game of two tosses.")
c.holds(
    "the four boxes add up to 1 exactly",
    sum(chance * box[w] for w, chance in ways(2)) == 1,
)
c.holds(
    "each fold gives back the number in the box, whatever the stake",
    all(
        SIX * factor("H", Fraction(k, 100)) + FOUR * factor("T", Fraction(k, 100)) == 1
        for k in range(101)
    ),
)
c.holds(
    "0.6/1.2 and 0.4/0.8 are both 1/2",
    SIX / Fraction(12, 10) == FOUR / Fraction(8, 10) == Fraction(1, 2),
)
c.prose("A tree with fifteen tosses ends in <> boxes", 2**15)
c.prose(
    r"the mean of the two is $0.45 \times 1.3 + 0.55 \times 0.7 = <>$",
    0.45 * 1.3 + 0.55 * 0.7,
)
c.prose(r"On a fair coin it is $0.5 \times 1.3 + 0.5 \times 0.7 = <>$", 1)
c.holds(
    "a bet without an edge never raises the mean, at any odds and stake",
    all(
        p * (1 + (o - 1) * f) + (1 - p) * (1 - f) <= 1 + 1e-12
        for p in np.linspace(0.01, 0.99, 50)
        for o in np.linspace(1.01, 1 / p, 20)
        for f in np.linspace(0, 1, 11)
    ),
)


def mean_ratio(
    strategy, tosses_left, past="", ratio=Fraction(1), chance=SIX, edge=True
):
    """The post's recursive function, in fractions, for a coin with or without an edge."""
    if tosses_left == 0:
        return ratio
    f = strategy(past)
    best = max(Fraction(0), 2 * chance - 1)
    head = ratio * (1 + f) / (1 + best)
    tail = ratio * (1 - f) / (1 - best)
    return chance * mean_ratio(strategy, tosses_left - 1, past + "H", head, chance) + (
        1 - chance
    ) * mean_ratio(strategy, tosses_left - 1, past + "T", tail, chance)


rng = random.Random(4)
made_up = []
for _ in range(60):
    table = {}

    def made(past, table=table):
        return table.setdefault(past, Fraction(rng.randint(0, 100), 100))

    made_up.append(made)
c.holds(
    "sixty strategies with stakes drawn at random: the mean is the ratio given, 1 or 0.7",
    all(
        mean_ratio(s, 6) == 1
        and mean_ratio(s, 5, ratio=Fraction(7, 10)) == Fraction(7, 10)
        for s in made_up
    ),
)
c.holds(
    "on other coins with an edge too, and never above 1 without an edge",
    all(
        mean_ratio(s, 5, chance=Fraction(k, 100)) == 1
        if k > 50
        else mean_ratio(s, 5, chance=Fraction(k, 100)) <= 1
        for s in made_up[:10]
        for k in (5, 30, 45, 50, 51, 55, 75, 95)
    ),
)


# --- ahead now, and ahead at some time -----------------------------------------------------------
def ahead(f, lead, last, marks):
    """Chance that a steady stake is `lead` times ahead right after toss n, and by toss n."""
    up = math.log((1 + f) / 1.2)
    down = math.log((1 - f) / 0.8) if f < 1 else -math.inf
    level = math.log(lead) - 1e-12
    not_yet, every, reached = np.zeros(last + 2), np.zeros(last + 2), 0.0
    not_yet[0] = every[0] = 1.0
    out = {}
    for n in range(1, last + 1):
        for a in (not_yet, every):
            a[1 : n + 1], a[0] = a[1 : n + 1] * Q + a[0:n] * P, a[0] * Q
        h = np.arange(n + 1)
        ratio = (
            h * up + (n - h) * down if f < 1 else np.where(h == n, n * up, -math.inf)
        )
        hit = ratio >= level
        reached += not_yet[: n + 1][hit].sum()
        not_yet[: n + 1][hit] = 0
        if n in marks:
            out[n] = (every[: n + 1][hit].sum(), reached)
    return out


half = ahead(0.5, 2, 1000, (10, 100, 1000))
for n, now, some in c.table("tbl-ever"):
    n = int(num(n))
    c.cell(f"tbl-ever {n}: right after", half[n][0], now)
    c.cell(f"tbl-ever {n}: at some time", half[n][1], some)
    c.holds(f"tbl-ever {n}: not above 50%", num(some) <= 0.5)
small = [(chance, path_of(lambda past: Fraction(1, 2), w)) for w, chance in ways(10)]
c.holds(
    "ten tosses, counted way by way",
    abs(float(sum(p for p, r in small if r[-1] >= 2)) - half[10][0]) < 1e-12
    and abs(float(sum(p for p, r in small if max(r) >= 2)) - half[10][1]) < 1e-12,
)
c.prose("Yet <> of them were so at some time.", half[1000][1], about=True)
c.holds("after 1,000 tosses almost nobody is twice as rich", half[1000][0] < 1e-4)

# --- freezing a lead -----------------------------------------------------------------------------
gambler, frozen = Fraction(1), Fraction(1)
done = False
for n, toss, plain, kept in c.table("tbl-freeze"):
    step = factor(toss[0].upper(), Fraction(1, 2))
    gambler *= step
    if not done:
        frozen *= step
        now_frozen = frozen >= 2
    c.cell(f"tbl-freeze {n}: gambler", float(gambler), plain)
    c.cell(f"tbl-freeze {n}: frozen", float(frozen), kept.split(",")[0])
    c.holds(
        f"tbl-freeze {n}: freezes at the fourth toss",
        ("freezes" in kept) == (now_frozen and not done),
    )
    done = now_frozen
c.holds(
    "the frozen version keeps the lead, the other loses it", gambler < 1 < 2 <= frozen
)


def freeze(strategy, lead):
    def new(past):
        return FIFTH if max(path_of(strategy, past)) >= lead else strategy(past)

    return new


def trade(strategy, low, high):
    def new(past):
        copying = False
        for r in path_of(strategy, past):
            copying = r < high if copying else r <= low
        return strategy(past) if copying else FIFTH

    return new


def climbs_in(path, low, high):
    count, copying = 0, False
    for r in path:
        if copying and r >= high:
            count, copying = count + 1, False
        elif not copying and r <= low:
            copying = True
    return count


ok_freeze = ok_ville = ok_climbs = ok_trader = True
for s in [
    *made_up[:12],
    lambda past: Fraction(1),
    lambda past: Fraction(1, 2),
    look_back,
]:
    for lead in (Fraction(3, 2), Fraction(2), Fraction(4)):
        at_some_time = at_the_end = Fraction(0)
        for w, chance in ways(7):
            old, new = path_of(s, w), path_of(freeze(s, lead), w)
            at_some_time += chance * (max(old) >= lead)
            at_the_end += chance * (new[-1] >= lead)
            ok_freeze &= (max(old) >= lead) == (new[-1] >= lead)
        ok_freeze &= at_some_time == at_the_end
        ok_ville &= at_some_time <= 1 / lead
    low, high = Fraction(4, 5), Fraction(1)
    by_count = [Fraction(0)] * 8
    for w, chance in ways(7):
        m = climbs_in(path_of(s, w), low, high)
        best = max(path_of(trade(s, low, high), w))
        ok_trader &= best >= (high / low) ** m
        for i in range(m + 1):
            by_count[i] += chance
    ok_climbs &= all(x <= (low / high) ** m for m, x in enumerate(by_count))
c.holds(
    "the frozen version is ahead at the end exactly when the old one was at some time",
    ok_freeze,
)
c.holds("the chance of ever being r times ahead is at most 1/r", ok_ville)
c.holds("m climbs bring the trader to (b/a)^m at least", ok_trader)
c.holds("the chance of m climbs is at most (a/b)^m", ok_climbs)


# --- one climb -----------------------------------------------------------------------------------
def steady_half(past):
    return Fraction(1, 2)


landed = "".join(row[1][0].upper() for row in c.table("tbl-trader"))
c.holds("three tails, seven heads, one tail", landed == "T" * 3 + "H" * 7 + "T")
rival = path_of(steady_half, landed)
trader = path_of(trade(steady_half, Fraction(1, 2), Fraction(1)), landed)
for n, toss, theirs, does, mine in c.table("tbl-trader"):
    k = int(n)
    c.cell(f"tbl-trader {k}: rival", float(rival[k]), theirs)
    c.cell(f"tbl-trader {k}: trader", float(trader[k]), mine)
    copies = trade(steady_half, Fraction(1, 2), Fraction(1))(landed[: k - 1]) != FIFTH
    c.holds(f"tbl-trader {k}: {does}", does == ("copies" if copies else "waits"))
c.prose("a head multiplies their ratio by $1.5/1.2 = <>$", 1.25)
c.prose("a tail multiplies it by $0.5/0.8 = <>$", 0.625)
c.prose("After toss 2 the rival's ratio is <>.", float(rival[2]))
c.prose("After toss 10 the rival's ratio is <>.", float(rival[10]))
c.prose(
    r"by $0.625 \times 1.25^7 = <>$, and so they multiplied the trader's ratio by <> too",
    0.625 * 1.25**7,
    0.625 * 1.25**7,
)
c.holds(
    "that is what the climb did to both",
    rival[10] / rival[2]
    == trader[10] / trader[2]
    == Fraction(5, 8) * Fraction(5, 4) ** 7,
)
c.prose("it is multiplied by at least $1/0.5 = <>$", 2)
c.prose("At toss <> the trader buys a fourth time", 388)
c.prose("this trader was <> times as rich as Kelly", 10.379)
c.prose("and their ratio falls from <> to <>.", 10.379, 4.90)

# --- the bounds ----------------------------------------------------------------------------------
for climbs, times, chance in c.table("tbl-bounds"):
    m = int(climbs.split()[0])
    c.cell(f"tbl-bounds {m}: times as rich", 2**m, times.split()[0])
    c.holds(f"tbl-bounds {m}: {chance}", chance == f"1 in {2**m:,}")
c.prose("a climb multiplies the trader's ratio by at least $1/0.8 = <>$", 1 / 0.8)
c.prose("by at least $1.25^2 = <>$", 1.25**2)
c.prose(
    "So the bound for two climbs is $1/1.5625 = 0.8^2 = <>$, and for three climbs it is $0.8^3 = <>$.",
    1 / 1.25**2,
    0.8**3,
)
c.holds("... and 0.8 cubed is 1 over 1.25 cubed", abs(0.8**3 - 1 / 1.25**3) < 1e-12)


def climb_chances(f, low, high, last, most=12):
    """Exact chances of at least 0, 1, 2, ... climbs within `last` tosses, for a steady stake."""
    up, down = math.log((1 + f) / 1.2), math.log((1 - f) / 0.8)
    la, lb = math.log(low) + 1e-12, math.log(high) - 1e-12
    waiting, copying = np.zeros((most + 1, last + 2)), np.zeros((most + 1, last + 2))
    (copying if 0 <= la else waiting)[0, 0] = 1.0
    for n in range(1, last + 1):
        for a in (waiting, copying):
            a[:, 1 : n + 1] = a[:, 1 : n + 1] * Q + a[:, 0:n] * P
            a[:, 0] *= Q
        h = np.arange(n + 1)
        ratio = h * up + (n - h) * down
        low_enough, high_enough = (
            np.flatnonzero(ratio <= la),
            np.flatnonzero(ratio >= lb),
        )
        sold = copying[:, high_enough].copy()
        copying[:, high_enough] = 0
        waiting[1:, high_enough] += sold[:-1]
        waiting[-1, high_enough] += sold[-1]
        copying[:, low_enough] += waiting[:, low_enough]
        waiting[:, low_enough] = 0
    total = waiting.sum(axis=1) + copying.sum(axis=1)
    return [total[m:].sum() for m in range(most + 1)]


exact = climb_chances(0.3, 0.5, 1, 2000)
for climbs, chance, bound in c.table("tbl-climbs"):
    m = int(climbs.split()[0])
    c.cell(f"tbl-climbs {m}: exact", exact[m], chance)
    c.cell(f"tbl-climbs {m}: bound", 0.5**m, bound)
    c.holds(f"tbl-climbs {m}: at most twice the exact chance", 0.5**m <= 2 * exact[m])
    c.holds(f"tbl-climbs {m}: one or two are close", m > 2 or 0.5**m <= 1.25 * exact[m])
c.holds("one climb: the bound is close", 0.5 / exact[1] < 1.11)
c.holds(
    "five climbs: the bound is about twice the chance", 1.85 < 0.5**5 / exact[5] < 2.1
)

# --- the program's lines -------------------------------------------------------------------------
for name, s in (
    ("the gambler", steady_half),
    ("the frozen version", freeze(steady_half, 2)),
    ("the trader", trade(steady_half, Fraction(1, 2), Fraction(1))),
):
    c.holds(
        f"{name}: mean 1 after ten tosses",
        sum(p * path_of(s, w)[-1] for w, p in ways(10)) == 1,
    )
ends = [(p, path_of(freeze(steady_half, 2), w)[-1]) for w, p in ways(10)]
high_chance = float(sum(p for p, r in ends if r >= 2))
high_part = float(sum(p * r for p, r in ends if r >= 2))
c.prose(
    "After ten tosses <> of the gamblers who play it are twice as rich as Kelly, and their mean ratio is <>.",
    high_chance,
    high_part / high_chance,
)
c.prose(
    "The mean ratio of the other <> is only <>.",
    1 - high_chance,
    (1 - high_part) / (1 - high_chance),
)
c.prose(
    r"$0.253 \times 2.403 + 0.747 \times 0.526 = <>$", 0.253 * 2.403 + 0.747 * 0.526
)


# --- the list of pairs of fractions --------------------------------------------------------------
def pairs_with_sum(total):
    """Pairs of two different fractions whose four numbers add up to this."""
    return [
        n
        for n in product(range(1, total), repeat=4)
        if sum(n) == total and Fraction(n[0], n[1]) != Fraction(n[2], n[3])
    ]


c.holds(
    "no two different fractions from four numbers that add up to 4",
    not pairs_with_sum(4),
)
c.holds("1/2 and 1/1 are among the first pairs", (1, 2, 1, 1) in pairs_with_sum(5))


# --- who may bet on what -------------------------------------------------------------------------
def after_one_toss(p, rival, kelly):
    """Mean ratio after one toss. A stake above 0 is on heads, and one below 0 is on tails."""
    return p * (1 + rival) / (1 + kelly) + (1 - p) * (1 - rival) / (1 - kelly)


c.holds(
    "bets on tails allowed, and Kelly makes them too: the mean of the ratio stays at 1",
    all(
        abs(after_one_toss(p, f, 2 * p - 1) - 1) < 1e-12
        for p in (0.3, 0.45, 0.5, 0.6)
        for f in (-0.9, -0.1, 0, 0.5, 0.9)
    ),
)
c.holds(
    "... but with Kelly sitting still on the 45% coin, 10% on tails lifts it to 1.01",
    abs(after_one_toss(0.45, -0.1, 0) - 1.01) < 1e-12,
)

# --- try it yourself -----------------------------------------------------------------------------
ends = {}
for w in product("HT", repeat=3):
    money = 0
    for toss in w:
        money += 1 if toss == "H" else -1
        if money == 1:
            break
    ends[money] = ends.get(money, 0) + Fraction(1, 8)
c.holds(
    "quit when ahead: +1, -1 and -3",
    ends == {1: Fraction(5, 8), -1: Fraction(1, 4), -3: Fraction(1, 8)},
)
c.holds("quit when ahead: mean 0", sum(k * v for k, v in ends.items()) == 0)
c.prose(r"So you win with a chance of $1/2 + 1/8 = 5/8$.")
c.prose(r"$5/8 \times 1 - 1/8 \times 1 - 1/8 \times 1 - 1/8 \times 3 = 0$")
c.prose(r"and a loss costs \$5/3 on average")
c.holds(
    "a loss costs 5/3 on average, and a win always brings 1",
    -sum(k * v for k, v in ends.items() if k < 0)
    / sum(v for k, v in ends.items() if k < 0)
    == Fraction(5, 3)
    and max(ends) == 1,
)
c.holds("5/8 - 1/8 - 1/8 - 3/8 = 0", Fraction(5 - 1 - 1 - 3, 8) == 0)
low, high = Fraction(7, 10), Fraction(12, 10)
landed = "TTHHHHHHT"
rival = path_of(steady_half, landed)
you = path_of(trade(steady_half, low, high), landed)
c.prose(
    "The rival's ratio goes <>, <>, <>, <>, <>, <>, <>, <>, <>.",
    *[float(x) for x in rival[1:]],
)
c.holds(
    "you copy tosses 2 to 8",
    [trade(steady_half, low, high)(landed[:k]) != FIFTH for k in range(9)]
    == [False] + [True] * 7 + [False],
)
c.holds(
    "after toss 7 the ratio is still below the upper level", rival[7] < high <= rival[8]
)
c.prose(r"so your ratio at the end is $0.625 \times 1.25^6 = <>$", float(you[-1]))
c.prose("by at least $1.2/0.7 = <>$", 1.2 / 0.7)
c.prose("is at most $(0.7/1.2)^3 = <>$, or about <>", (0.7 / 1.2) ** 3, 0.2)

# --- the theorem, and where ratios settle --------------------------------------------------------
growth = lambda f: 0.6 * math.log(1 + f) + 0.4 * math.log(1 - f)  # noqa: E731
c.holds("a steady 50% falls behind Kelly for ever", growth(0.5) < growth(0.2))
c.prose(
    r"one toss adds $0.6 \log 1.25 + 0.4 \log 0.625 = <>$",
    0.6 * math.log(1.25) + 0.4 * math.log(0.625),
)
c.holds(
    "the all-in-once gambler settles at 5/3 or 0",
    factor("H", 1) == Fraction(5, 3) and factor("T", 1) == 0,
)
c.prose(r"\$4 and \$1.44 for the all-in gambler after two heads")
c.holds(
    "$4 and $1.44, ratio 2.778",
    abs(4 / 1.44 - 2.778) < 5e-4 and abs(1.2**2 - 1.44) < 1e-12,
)
c.holds(
    "the closer has 8 to 12 words",
    8 <= len(c.raw.split("Fold. Trees.")[1].split("\n")[0].split()) + 2 <= 12,
)

# --- tbl-rv: the random variables and their distributions (2026-12-19) ---------------------------
for m, printed in enumerate(("54.4%", "25.0%", "11.5%", "5.2%", "2.3%")):
    c.cell(f"tbl-rv: exactly {m} climbs", exact[m] - exact[m + 1], printed)
c.cell("tbl-rv: 5 climbs or more", exact[5], "1.6%")
c.cell("tbl-rv: mean number of climbs", sum(exact[1:]), "0.82")
c.holds(
    "the chances of 13 climbs or more are too small to change that mean",
    exact[12] < 1e-5,
)
c.holds(
    "every chance of m climbs or more is below the fair coin's (1/2)^m",
    all(exact[m] < 0.5**m for m in range(1, 13)),
)
c.cell(
    "mean of the heads before the first tail", sum(0.5**m for m in range(1, 200)), "1"
)
# The variances of the same table. E[M^2] is the sum of (2m - 1) P(M >= m).
mean_m = sum(exact[1:])
c.cell(
    "tbl-rv: variance of the number of climbs",
    sum((2 * m - 1) * exact[m] for m in range(1, len(exact))) - mean_m**2,
    "1.40",
)
c.prose(r"On the 60% coin: ${<>\,x^2 (f - 0.2)^2}$ |", 1 / 2.4 + 1 / 1.6)
c.prose(
    r"On the 60% coin: ${<>\,x\,\lvert f - 0.2 \rvert}$ |", (1 / 2.4 + 1 / 1.6) ** 0.5
)
c.prose(r"All-in-once: $\sqrt{q/p}$ <br> On the 60% coin: <> <br>", (0.4 / 0.6) ** 0.5)
c.holds(
    "the next ratio: mean x and variance 1.042 x^2 (f - 0.2)^2, at every stake",
    all(
        abs(0.6 * (1 + f) / 1.2 + 0.4 * (1 - f) / 0.8 - 1) < 1e-12
        and abs(
            0.6 * ((1 + f) / 1.2) ** 2
            + 0.4 * ((1 - f) / 0.8) ** 2
            - 1
            - (1 / 2.4 + 1 / 1.6) * (f - 0.2) ** 2
        )
        < 1e-12
        for f in (0, 0.1, 0.2, 0.3, 0.5, 0.9, 1)
    ),
)
c.prose(
    "All-in-once: $q/p$ <br> On the 60% coin: <> <br>",
    0.6 * (5 / 3) ** 2 - 1,
)
frozen_at = {1.0: 1.0}  # the ratio of a steady 50%, frozen once it is 2 or more
for _ in range(10):
    after = {}
    for ratio, chance in frozen_at.items():
        moves = (
            ((ratio, 1.0),)
            if ratio >= 2
            else ((ratio * 1.25, 0.6), (ratio * 0.625, 0.4))
        )
        for value, share in moves:
            after[value] = after.get(value, 0) + chance * share
    frozen_at = after
mean_frozen = sum(v * p for v, p in frozen_at.items())
c.holds("tbl-rv: the frozen ratio has the mean 1", abs(mean_frozen - 1) < 1e-12)
c.cell(
    "tbl-rv: variance of the frozen ratio",
    sum((v - 1) ** 2 * p for v, p in frozen_at.items()),
    "0.77",
)
c.prose(
    "${P(F_{10} \\ge 2) = <>}$ <br> ${P(F_{10} < 2) = <>}$",
    sum(p for v, p in frozen_at.items() if v >= 2),
    sum(p for v, p in frozen_at.items() if v < 2),
)

# --- the five pages: the sentences that each page added (2026-12-20) ------------------------------------
# Part 4.1: the box, the caption of the tree, and the fourth exercise
c.prose(
    "On the 60% coin with a stake of 50% it is $0.6 \\times 1.25 + 0.4 \\times 0.625 = <>$.",
    1,
)
c.prose(
    "and you get $0.6 \\\\times 2.083 + 0.4 \\\\times 0 = <>$, the number in the box",
    float(SIX * box["HH"] + FOUR * box["HT"]),
)
c.holds(
    "... which is the box after one head",
    SIX * box["HH"] + FOUR * box["HT"] == box["H"],
)
from_the_box = sum(chance * path_of(look_back, "H" + w)[-1] for w, chance in ways(5))
c.prose("It returns <>.", float(from_the_box))
c.holds("... exactly the ratio in that box", from_the_box == box["H"] == Fraction(5, 4))


# Part 4.2: the figure of the frozen version, and the exercise with a lead of 1.5
def half(past):
    return Fraction(1, 2)


c.prose("and its ratio stays at <>.", 1.25**4)
c.prose("Two heads at the start bring it to $1.25^2 = <>$, which is.", 1.25**2)
c.prose("two heads bring it only to $0.625 \\times 1.25^2 = <>$", 0.625 * 1.25**2)
c.prose(
    "the ratio is $1.25 \\times 0.625 = <>$, and one more head brings it only to <> as well",
    1.25 * 0.625,
    1.25 * 0.625 * 1.25,
)
c.prose("So every other way stays at <> or below.", 1.25)
c.prose("and the chance is $0.6 \\times 0.6 = <>$", 0.36)
c.prose("with a ratio of $1.25^3 = <>$ and a chance of $0.6^3 = <>$", 1.25**3, 0.6**3)
c.prose("the ratio is back at $1.5625 \\times 0.625 = <>$", 1.5625 * 0.625)
LEAD = Fraction(3, 2)
some_time = {w for w, _ in ways(3) if max(path_of(half, w)) >= LEAD}
c.holds(
    "a lead of 1.5 in three tosses: only the ways that start with two heads",
    some_time == {"HHH", "HHT"},
)
c.holds(
    "... with a chance of 0.36",
    sum(ch for w, ch in ways(3) if w in some_time) == Fraction(36, 100),
)
c.holds(
    "... and at the end only three heads",
    {w for w, _ in ways(3) if path_of(half, w)[-1] >= LEAD} == {"HHH"},
)
ends = {}
for w, chance in ways(3):
    path = path_of(half, w)
    reached = [x for x in path if x >= LEAD]
    end = reached[0] if reached else path[-1]
    ends[end] = ends.get(end, 0) + chance
c.holds(
    "the frozen version ends at four values, with these chances",
    ends
    == {
        Fraction(25, 16): Fraction(36, 100),
        Fraction(125, 128): Fraction(288, 1000),
        Fraction(125, 256): Fraction(288, 1000),
        Fraction(125, 512): Fraction(64, 1000),
    },
)
c.prose("with a chance of $2 \\times 0.144 = <>$ together", 2 * 0.144)
c.prose(
    "One head and two tails end at $1.25 \\times 0.625^2 = <>$, in three ways, with a chance of $3 \\times 0.096 = <>$.",
    1.25 * 0.625**2,
    3 * 0.096,
)
c.prose("Three tails end at $0.625^3 = <>$, with a chance of <>.", 0.625**3, 0.4**3)
c.prose(
    "The mean is $0.36 \\times 1.5625 + 0.288 \\times 0.977 + 0.288 \\times 0.488 + 0.064 \\times 0.244 = <>$.",
    float(sum(v * ch for v, ch in ends.items())),
)
c.holds("... and it is 1 exactly", sum(v * ch for v, ch in ends.items()) == 1)
c.prose("is at most $1/1.5 = <>$, whatever the system", 1 / 1.5)

# Part 4.3: the box
c.prose(
    "At a stake of 30% they are $1.3/1.2 = <>$ and $0.7/0.8 = <>$.",
    1.3 / 1.2,
    0.7 / 0.8,
)

# Part 4.4: close levels, and three gamblers
c.prose("by at least $1/0.9 = <>$", 1 / 0.9)
c.prose("The bound for five climbs or more is $0.9^5 = <>$.", 0.9**5)
c.prose(
    "$0.9^{43} = <>$ is still above 1%, and $0.9^{44} = <>$ is below it. So it takes <> climbs.",
    0.9**43,
    0.9**44,
    44,
)
c.holds("... 44 is the first", 0.9**43 > 0.01 > 0.9**44)
c.prose(
    "$0.6 \\log(1.1/1.2) + 0.4 \\log(0.9/0.8) = <> + <> = <>$",
    0.6 * math.log(1.1 / 1.2),
    0.4 * math.log(0.9 / 0.8),
    0.6 * math.log(1.1 / 1.2) + 0.4 * math.log(0.9 / 0.8),
)
c.prose(
    "After 1,000 tosses with 600 heads this gambler holds <> times Kelly's money.",
    (1.1 / 1.2) ** 600 * (0.9 / 0.8) ** 400,
)
c.prose("would hold $3 \\times 10^{-24}$ times Kelly's money after the same tosses")
c.holds(
    "... a stake of 50% after 600 heads and 400 tails",
    round(1.25**600 * 0.625**400 / 1e-24) == 3,
)
c.prose("holds \\$4 against Kelly's \\$1.44, a ratio of <>", 4 / 1.44)
c.prose(
    "So it settles at <> with chance <> and at 0 with chance <>, and the mean is $0.36 \\times 2.778 = <>$.",
    4 / 1.44,
    0.6**2,
    1 - 0.6**2,
    float(SIX**2 * Fraction(4) / Fraction(144, 100)),
)

# --- after the reader's review of the five pages (2026-12-20) ------------------------------------
# Part 4.1: the folded number is the mean of the whole game
ends_41 = {"HH": 1.25 / 1.2 * 2, "HT": 0.0, "TH": 0.625 / 1.2, "TT": 0.625 / 0.8}
c.prose(
    "the last number is $0.36 \\times <> + 0.24 \\times 0 + 0.24 \\times <> + 0.16 \\times <> = 1$",
    ends_41["HH"],
    ends_41["TH"],
    ends_41["TT"],
)
c.holds(
    "... and it is 1",
    abs(0.36 * ends_41["HH"] + 0.24 * ends_41["TH"] + 0.16 * ends_41["TT"] - 1) < 1e-12,
)
c.prose("say the <> at the top", ends_41["HH"])

# Part 4.2: the other six ways of the exercise never get above 1.25
others = []
for way in product("HT", repeat=3):
    if way[:2] != ("H", "H"):
        x, top = 1.0, 1.0
        for toss in way:
            x *= 1.25 if toss == "H" else 0.625
            top = max(top, x)
        others.append(top)
c.holds("six other ways, none above 1.25", len(others) == 6 and max(others) == 1.25)

# Part 4.5: the "or more" chances add up to the mean, and the row of M adds up to the climb table
c.prose(
    "For the rival of the table it is $<> + <> + <> + <> + <> + \\dots = <>$.",
    exact[1],
    exact[2],
    exact[3],
    exact[4],
    exact[5],
    sum(exact[1:]),
)
c.holds(
    "the mean is the sum of the or-more chances",
    abs(
        sum(m * (exact[m] - exact[m + 1]) for m in range(1, 12))
        + 12 * exact[12]
        - sum(exact[1:])
    )
    < 1e-9,
)
c.prose("With the levels 0.5 and 1 that is $0.5/0.5 = <>$.", 0.5 / (1 - 0.5))
c.prose(
    "The chance of 4 or more is $<> + <> = <>$, so <>%.",
    exact[4] - exact[5],
    exact[5],
    exact[4],
    100 * exact[4],
)
c.prose(
    "The chance of 1 or more is $1 - <> = <>$, so <>%.",
    exact[0] - exact[1],
    exact[1],
    100 * exact[1],
)
c.prose("The chance of 5 climbs or more is <>%.", 100 * exact[5])
c.prose("With the levels 0.5 and 1 that is $1/2^m$.")
c.holds(
    "the climb lab is on the lab page, and the story page points at it",
    "{#climb-lab}" in c.raw and "favorable-games-press-play-4/#climb-lab" in c.raw,
)

c.finish()
