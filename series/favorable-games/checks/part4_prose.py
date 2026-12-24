"""Recompute every number that Part 4 writes by hand, and test its claims.

The lab's numbers are checked by widgets/check_part4.mjs.
"""

import math
import random
import re
from fractions import Fraction
from itertools import product

import numpy as np
from favgames import ride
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

# Page 4.1 opens with the quitter: $1 a toss on a fair coin, three tosses at most.
HALF = Fraction(1, 2)


def quitter_ends(n, stop=1, coin=HALF):
    """Every end of the quitter's game in n tosses, with its chance: dollars -> chance."""
    out = {}
    for w in product("HT", repeat=n):
        money, chance = 0, coin ** w.count("H") * (1 - coin) ** w.count("T")
        for toss in w:
            money += 1 if toss == "H" else -1
            if money == stop:
                break
        out[money] = out.get(money, 0) + chance
    return out


ways_quit = {
    "heads": (HALF, 1),
    "tails, heads, heads": (Fraction(1, 8), 1),
    "tails, heads, tails": (Fraction(1, 8), -1),
    "tails, tails, heads": (Fraction(1, 8), -1),
    "tails, tails, tails": (Fraction(1, 8), -3),
}
listed = {}
for tosses, chance, _, end in c.table("tbl-quit"):
    share, dollars = ways_quit.pop(tosses)
    c.holds(f"tbl-quit {tosses}: the chance", num(chance.strip("$")) == share)
    where = f"\\${abs(dollars)} {'ahead' if dollars > 0 else 'behind'}"
    c.holds(f"tbl-quit {tosses}: ends {where}", end == where)
    c.holds(
        f"tbl-quit {tosses}: its chance is one half for each toss",
        share == HALF ** len(tosses.split(", ")),
    )
    listed[dollars] = listed.get(dollars, 0) + share
c.holds("tbl-quit: all five rows", not ways_quit)
c.holds("tbl-quit: the ends are those of all eight ways", listed == quitter_ends(3))
c.holds("the quitter wins five times in eight", listed[1] == Fraction(5, 8))
c.holds("... and nothing on average", sum(k * v for k, v in listed.items()) == 0)
c.prose(r"So the chance of a win is $\frac12 + \frac18 = \frac58$.")
c.prose(
    r"\tfrac12 \times 1 + \tfrac18 \times 1 - \tfrac18 \times 1 - \tfrac18 \times 1 - \tfrac18 \times 3 = \tfrac58 - \tfrac58 = 0 ."
)
# The folds of the tree, from right to left, as the text reads them out.
tree = {}
for n in (3, 2, 1, 0):
    for w in product("HT", repeat=n):
        here, quit_at = 0, None
        for k, toss in enumerate(w):
            here += 1 if toss == "H" else -1
            if here == 1:
                quit_at = k + 1
                break
        if quit_at is None or quit_at == n:
            tree["".join(w)] = here
c.prose(
    "The two boxes at the top right hold +1 and −1. Their mean is 0, and that is the number in the box that they come from."
)
c.holds(
    "... the boxes after tails, heads",
    (tree["THH"], tree["THT"], tree["TH"]) == (1, -1, 0),
)
c.prose(
    "The two under them hold −1 and −3. Their mean is −2, and that is in their box already."
)
c.holds(
    "... the boxes after tails, tails",
    (tree["TTH"], tree["TTT"], tree["TT"]) == (-1, -3, -2),
)
c.prose(
    "One step to the left, 0 and −2 make −1. And +1 and −1 make 0, the number at the start."
)
c.holds("... the first two folds", (tree["T"], tree["H"], tree[""]) == (-1, 1, 0))
c.holds(
    "4.1: a fold on a fair coin gives back the number, whatever the bet",
    all((x + b) / 2 + (x - b) / 2 == x for x in range(-5, 6) for b in range(12)),
)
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
c.prose("The tree of a game with fifteen tosses ends in <> boxes", 2**15)

c.prose(
    r"p \times x\,\frac{1 + f}{2p} + q \times x\,\frac{1 - f}{2q} = x\,\Bigl[\tfrac12 (1 + f) + \tfrac12 (1 - f)\Bigr] = x ."
)
c.prose(r"A fold gives $x\,[p(1 + f) + q(1 - f)] = x\,[1 + (p - q)f]$.")
c.holds(
    "4.1: with an edge the stake drops out, and without one a fold never raises the mean",
    all(
        abs(p * (1 + f) / (2 * p) + (1 - p) * (1 - f) / (2 * (1 - p)) - 1) < 1e-12
        if p > 0.5
        else p * (1 + f) + (1 - p) * (1 - f) <= 1 + 1e-12
        and abs(p * (1 + f) + (1 - p) * (1 - f) - (1 + (2 * p - 1) * f)) < 1e-12
        for p in np.linspace(0.02, 0.98, 49)
        for f in np.linspace(0, 1, 21)
    ),
)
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
c.prose(
    "And yet <> of them did so at some time along the way.", half[1000][1], about=True
)
KELLY_DOUBLES = math.log(2) / (0.6 * math.log(1.2) + 0.4 * math.log(0.8))
c.prose(
    "On the 60% coin Kelly's money doubles about every <> tosses, so if you simply stop betting",
    KELLY_DOUBLES,
    about=True,
)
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
c.prose(
    "For a gambler who stakes 50%, a head multiplies the ratio by <>, and a tail multiplies it by <>.",
    1.5 / 1.2,
    0.5 / 0.8,
)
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
c.prose(
    "When the third climb ended, this trader held <> times as much as Kelly", 10.379
)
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
c.prose(
    "Only <> of such rivals make five climbs or more, and the bound for five climbs is <>.",
    exact[5],
    0.5**5,
)
c.prose("Then the chance that $M$ is $m$ or more is at most $1/2^m$")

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
    "After ten tosses <> of the frozen gamblers hold twice as much as Kelly or more, <> times as much on average.",
    high_chance,
    high_part / high_chance,
)

c.prose(
    "The other <> never had the lead, and they hold only <> times as much as Kelly on average.",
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
# 1. The quitter the other way round: stop at $1 behind.
mirror = quitter_ends(3, stop=-1)
c.holds(
    "4.1, exercise 1: ends at -1, +1 and +3",
    mirror == {-1: Fraction(5, 8), 1: Fraction(1, 4), 3: Fraction(1, 8)},
)
c.prose("So you end ahead with a chance of only $3/8$.")
c.holds("... 3/8", mirror[1] + mirror[3] == Fraction(3, 8))
c.prose(r"The mean is $-\frac12 - \frac18 + \frac18 + \frac18 + \frac38 = 0$.")
c.holds("... 0", sum(k * v for k, v in mirror.items()) == 0)
# 2. $1 ahead before $b behind, on a fair coin: b in b + 1, from the mean of 0.
for b in (3, 99):
    win = Fraction(b, b + 1)
    c.holds(f"4.1, exercise 2: mean 0 at $1 against ${b}", win * 1 - (1 - win) * b == 0)
    level = np.zeros(b + 2)  # dollars above -b
    level[b], won_b = 1.0, 0.0
    for _ in range(60 * (b + 1) ** 2):
        new = np.zeros_like(level)
        new[1:] += 0.5 * level[:-1]
        new[:-1] += 0.5 * level[1:]
        won_b += new[b + 1]
        new[b + 1] = new[0] = 0.0
        level = new
    c.holds(f"... and the program agrees, ${b}", abs(won_b - float(win)) < 1e-9)
c.prose(
    "That is 3 times in 4. A gambler who is ready to lose \\$99 wins 99 times in 100"
)
# 3. One loss pays for 19 wins of $1.
c.prose("what the 19 wins have brought in, which is \\$19.")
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

# --- the five pages: the sentences that each page added (2026-12-20) ------------------------------------
# Part 4.1: the box, the caption of the tree, and the fourth exercise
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
    "For a rival who stakes 30% on the 60% coin, with $a = 0.5$ and $b = 1$, over 2,000 tosses, it is $<> + <> + <> + <> + <> + \\dots = <>$.",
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

c.holds(
    "the climb lab is on page 4.3, and nowhere else",
    c.raw.count("{#climb-lab}") == 1
    and "{#climb-lab}" in Checker("favorable-games-the-trader").raw
    and c.raw.count("climbLab = {") == 1,
)

# --- the second pass: as n grows (2026-12-21) -------------------------------------------------
# Each of 4.1 to 4.4 gained a section on long games with a {#tbl-n} table and a lab. The lab's
# tiles are checked by widgets/check_nlab.mjs; here every hand-written number is recomputed
# with code that shares nothing with the lab's JavaScript.
from math import comb  # noqa: E402

from scipy.stats import binom  # noqa: E402

# The lead after toss n of the lab steps, and the levels, are read off the same sentences as
# the numbers, so a reworded step fails here as well as in check_nlab.mjs.


def tables_n():
    """Every pipe table captioned {#tbl-n}, in page order: one each on 4.1 to 4.4."""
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


T41, T42, T43, T44 = tables_n()


def sci_cell(what, value, printed):
    """A cell in scientific notation, to the digits of its mantissa."""
    body = printed.strip("$")
    mantissa, power = body.split("\\times 10^{")
    e = int(power.rstrip("}"))
    c.cell(what, value / 10**e, mantissa.strip())


def ratio_steps(f, p=0.6):
    """What a head and a tail add to the log of the ratio to Kelly, at even money."""
    kelly = 2 * p - 1
    a = math.log1p(f) - math.log1p(kelly)
    b = math.log1p(-f) - math.log1p(-kelly) if f < 1 else -math.inf
    return a, b


def mu_even(f, p=0.6):
    return p * math.log1p(f) + (1 - p) * math.log1p(-f)


# 4.1: the quitter. Winnings w <= 0 not yet ahead; a head at w = 0 ends the game $1 ahead.
def quitter(p, n):
    """(P(quit $1 ahead by toss n), mean winnings, P(not ahead), average loss of the rest)."""
    dist = np.zeros(n + 2)  # dist[i]: the chance of winnings i - n, not yet ahead
    dist[n] = 1.0
    won = 0.0
    for _ in range(n):
        won += p * dist[n]
        up = np.zeros_like(dist)
        up[1 : n + 1] = dist[0:n]
        down = np.zeros_like(dist)
        down[0 : n + 1] = dist[1 : n + 2]
        dist = p * up + (1 - p) * down
    w = np.arange(n + 2) - n
    rest = dist.sum()
    return won, won + float((w * dist).sum()), rest, -float((w * dist).sum()) / rest


# brute force over every way that ten tosses of a fair coin can land
won10, mean10 = Fraction(0), Fraction(0)
for way in product("HT", repeat=10):
    x = 0
    for toss in way:
        x += 1 if toss == "H" else -1
        if x == 1:
            break
    won10 += Fraction(1, 2**10) * (x == 1)
    mean10 += Fraction(x, 2**10)
c.holds(
    "4.1: ten tosses, P(win) = 1 - C(10,5)/2^10",
    won10 == 1 - Fraction(comb(10, 5), 2**10),
)
c.holds("4.1: ten tosses, the mean of the winnings is exactly 0", mean10 == 0)
for n in (1, 2, 3, 7, 10, 25, 100):
    dp = quitter(0.5, n)
    c.holds(
        f"4.1: the program agrees with the formula at n = {n}",
        abs(dp[0] - (1 - comb(n, n // 2) / 2**n)) < 1e-12 and abs(dp[1]) < 1e-12,
    )
c.prose("$$ p\\,(x + 1) + q\\,(x - 1) = x + (p - q) . $$")
c.prose(
    "After ten tosses it is $\\binom{10}{5}/2^{10} = <>/<> = <>$. So the quitter has won with a chance of <>.",
    comb(10, 5),
    2**10,
    comb(10, 5) / 2**10,
    1 - comb(10, 5) / 2**10,
)
for n in (100, 1000, 10000):
    middle = comb(n, n // 2) / 2**n
    c.holds(
        f"4.1: C(n, n/2)/2^n is close to 0.8/sqrt(n) at n = {n}",
        abs(middle * math.sqrt(n) - 0.8) < 0.005,
    )
    c.holds(
        f"4.1: ... and to sqrt(2/(pi n)) at n = {n}",
        abs(middle / math.sqrt(2 / (math.pi * n)) - 1) < 0.003,
    )
    c.holds(
        f"4.1: four times the tosses halves the chance of not winning, at n = {n}",
        abs(comb(4 * n, 2 * n) / 2 ** (4 * n) / middle - 0.5) < 0.002,
    )
    c.holds(
        f"4.1: the average loss is about 1.25 sqrt(n) - 1 at n = {n}",
        abs((1 / middle - 1) / (1.25 * math.sqrt(n) - 1) - 1) < 0.01,
    )
c.prose("here $<>/(\\sqrt n/2)$.]", 0.399)
c.holds("4.1: 0.399 x 2 = 0.798, about 0.8", round(0.399 * 2, 1) == 0.8)

c.holds("4.1 tbl-n has five rows", len(T41) == 5)
for row in T41:
    n = int(num(row[0]))
    won, mean, rest, loss = quitter(0.5, n)
    c.cell(f"4.1 tbl-n {n}: won", won, row[1])
    c.cell(f"4.1 tbl-n {n}: mean", mean, row[2])
    c.cell(f"4.1 tbl-n {n}: average loss", loss, row[3])
    c.holds(
        f"4.1 tbl-n {n}: the loss is P(win)/P(not ahead)",
        abs(loss - won / rest) < 1e-6 * loss,
    )
won100, _, rest100, loss100 = quitter(0.5, 100)
c.prose(
    "After 100 tosses <> quitters in 100 have their dollar.", 100 * won100, about=True
)
c.prose(
    "The 92 have won \\$92 between them, and the other <> must have lost as much.",
    100 * rest100,
    about=True,
)
c.prose("That is about \\$<> each.", 92 / 8)
c.holds("4.1: \\$11.50 is close to the exact loss", abs(92 / 8 - loss100) < 0.1)
c.prose(
    "In a long game, four times as many tosses cut the chance of no win in half.^[In a long game of $n$ tosses it is about $0.8/\\sqrt n$."
)
won55 = quitter(0.55, 100)

played = sum(
    1 - quitter(0.55, k)[0] for k in range(100)
)  # toss k + 1 is played if not ahead yet
c.prose(
    "On the 55% coin a quitter who may play 100 tosses plays <> of them on average, and $0.1 \\times 8.35 = <>$ dollars.",
    played,
    won55[1],
)
c.cell("4.1: the same from the printed numbers", 0.1 * 8.35, "0.84")
c.holds(
    "4.1: the mean is the edge times the mean number of tosses",
    abs(0.1 * played - won55[1]) < 1e-9,
)
c.prose(
    "On this coin every \\$1 bet adds <> cents to the mean, so a gambler who plays all 100 tosses wins \\$<> on average.",
    100 * (0.55 - 0.45),
    100 * (0.55 - 0.45),
    about=True,
)
c.prose(
    "The chance of ever doing so is only $p/q$, which is $<>/<> = <>$ on the 45% coin.",
    0.45,
    0.55,
    0.45 / 0.55,
)
roots = sorted(np.roots([0.55, -1, 0.45]))
c.holds(
    "4.1: chance = p + q chance^2 has the roots p/q and 1",
    np.allclose(roots, [0.45 / 0.55, 1]),
)
q45 = {n: quitter(0.45, n) for n in (100, 1000, 10000)}
c.holds(
    "4.1: on the 45% coin the chance of a win levels off at p/q",
    abs(q45[10000][0] - 0.45 / 0.55) < 1e-3,
)
c.prose("The other <>% play every toss", 100 * (1 - 0.45 / 0.55), about=True)
c.holds(
    "4.1: those not ahead lose about 10 cents a toss",
    abs(q45[10000][3] / 10000 - 0.10) < 0.005,
)
c.prose(
    "the mean of the winnings falls without limit: $<>$ after 100 tosses, $<>$ after 1,000 and $<>$ after 10,000.",
    q45[100][1],
    q45[1000][1],
    q45[10000][1],
    about=True,
)


# 4.2: a lead at some time. Heads counted; the ones that reach r are absorbed, with their ratio.
def ever(f, r, upto, p=0.6, marks=(100, 1000, 10000)):
    """Chances of a lead of r by each mark, and the mean ratio when r is first reached.

    At the last toss, Ville's inequality started again gives an upper bound on the chance of ever.
    """
    a, b = ratio_steps(f, p)
    dist = np.zeros(upto + 2)
    dist[0] = 1.0
    reached = at_reach = 0.0
    out = {}
    lr_r = math.log(r) - 1e-12
    for n in range(1, upto + 1):
        new = np.zeros_like(dist)
        new[1 : n + 1] += p * dist[0:n]
        new[0:n] += (1 - p) * dist[0:n]
        h = np.arange(n + 1)
        with np.errstate(invalid="ignore"):
            lr = h * a + (n - h) * b if f < 1 else np.where(h == n, n * a, -np.inf)
        hit = (lr >= lr_r) & (new[: n + 1] > 0)
        reached += new[: n + 1][hit].sum()
        at_reach += (new[: n + 1][hit] * np.exp(lr[hit])).sum()
        new[: n + 1][hit] = 0
        dist = new
        if n in marks:
            out[n] = reached
    tail = float(np.sum(dist[: upto + 1] * np.exp(np.minimum(0.0, lr - math.log(r)))))
    return out, at_reach / reached if reached else math.nan, reached, reached + tail


def at_least(n, f, r, p=0.6, coin=None, complement=False):
    """P(ratio after toss n >= r), with the heads from `coin` (the real coin by default)."""
    coin = p if coin is None else coin
    a, b = ratio_steps(f, p)
    if f >= 1:
        chance = coin**n if n * a >= math.log(r) - 1e-12 else 0.0
        return 1 - chance if complement else chance
    if abs(a - b) < 1e-15:  # Kelly's stake: the ratio is 1
        chance = 1.0 if r <= 1 else 0.0
        return 1 - chance if complement else chance
    t = (math.log(r) - n * b) / (a - b)
    if a > b:
        k = math.ceil(t - 1e-9)
        return binom.cdf(k - 1, n, coin) if complement else binom.sf(k - 1, n, coin)
    k = math.floor(t + 1e-9)
    return binom.sf(k, n, coin) if complement else binom.cdf(k, n, coin)


stakes = {"25%": 0.25, "30%": 0.3, "50%": 0.5, "all in": 1.0}
runs = {name: ever(f, 2, 40000 if f < 0.3 else 10000) for name, f in stakes.items()}
for row in T42:
    name = row[0]
    if name == "Kelly's 20%":
        c.holds(
            "4.2 tbl-n Kelly: the ratio stays 1, so the lead never comes",
            row[1:5] == ["0", "0", "0", "0"] and at_least(1000, 0.2, 2) == 0,
        )
        continue
    f = stakes[name]
    marks, mean_at, low, high = runs[name]
    if row[1].startswith("$"):
        sci_cell(f"4.2 tbl-n {name}: right after 1,000", at_least(1000, f, 2), row[1])
    else:
        c.cell(f"4.2 tbl-n {name}: right after 1,000", at_least(1000, f, 2), row[1])
    for k, n in ((2, 100), (3, 1000), (4, 10000)):
        c.cell(f"4.2 tbl-n {name}: at some time in {n}", marks[n], row[k])
    shown, chance = c.equation(row[5])
    ratio_shown = row[5].strip("$").split("=")[0].split("/")[1].strip()
    c.cell(
        f"4.2 tbl-n {name}: the mean ratio when the lead is reached",
        mean_at,
        ratio_shown,
    )
    c.cell(f"4.2 tbl-n {name}: 1 over it", shown, chance)
    c.cell(f"4.2 tbl-n {name}: the chance of ever, from below", low, chance)
    c.cell(f"4.2 tbl-n {name}: the chance of ever, from above", high, chance)
    c.holds(f"4.2 tbl-n {name}: chance x mean ratio = 1", abs(low * mean_at - 1) < 1e-3)
order = [runs[k] for k in ("25%", "30%", "50%", "all in")]
c.holds(
    "4.2: of these stakes, the closer to Kelly's, the closer to the bound in the long run",
    all(x[2] > y[2] for x, y in zip(order, order[1:])),
)
c.holds(
    "4.2: ... and the longer it takes (the share of the long run reached by toss 100 grows)",
    all(x[0][100] / x[2] < y[0][100] / y[2] for x, y in zip(order, order[1:])),
)
c.prose(
    "A head multiplies the ratio by $2/1.2 = 5/3$, and a tail makes it 0. One head brings it to <>,",
    5 / 3,
)
c.prose(
    "Two heads bring it to $(5/3)^2 = <>$. So the lead is reached only by two heads at the start, with a chance of $0.6^2 = <>$, and $<> \\times <> = 1$.",
    (5 / 3) ** 2,
    0.36,
    0.36,
    (5 / 3) ** 2,
)
c.prose(
    "On average the ratio is <> at the moment it first reaches 2, so the chance is $1/<> = <>$.",
    runs["50%"][1],
    runs["50%"][1],
    1 / 2.323,
)
c.prose(
    "A head multiplies the ratio by only $1.25/1.2 = <>$, so it can overshoot by <>% at most.",
    1.25 / 1.2,
    100 * (1.25 / 1.2 - 1),
)
c.prose(
    "The mean ratio at the moment is <>, and the chance is $1/<> = <>$, close to the bound.",
    runs["25%"][1],
    runs["25%"][1],
    1 / 2.038,
)

# Far behind: from a share x of Kelly's money, the chance of ever being level again is at most x.
c.prose(
    "**If you are down to a share $x$ of Kelly's money, your chance of ever being level with Kelly again is at most $x$, whatever you do.**"
)
for x in (Fraction(9, 10), HALF, Fraction(36, 100), Fraction(1, 10)):
    worst = Fraction(0)
    for strategy in [
        *made_up[:12],
        lambda past: Fraction(1),
        lambda past: HALF,
        look_back,
    ]:
        back = sum(ch for w, ch in ways(7) if x * max(path_of(strategy, w)) >= 1)
        worst = max(worst, back)
    c.holds(
        f"4.2: from {float(x)} of Kelly's money, level again with {float(worst):.3f} at most",
        worst <= x,
    )
c.holds(
    "4.2: ... and all in from 0.36 reaches the bound",
    sum(
        ch
        for w, ch in ways(7)
        if Fraction(36, 100) * max(path_of(lambda past: Fraction(1), w)) >= 1
    )
    == Fraction(36, 100),
)
c.prose(
    "no strategy has more than a chance of $1/20$ of ever doing so. That is <>, and not two times out of three.",
    1 / 20,
)
c.prose("so that chance is at most $1/40$, or <>.", 1 / 40)


# 4.3: the climbs of a rival with a steady stake, levels a and 1, and the trader's ratio.
def climbs(f, low, upto, p=0.6, most=3):
    """P(M_n >= m) for m = 1..most at n = 100, 1000 and upto.

    Also the trader's mean ratio at the end of the m-th climb, among those who make it.
    """
    a, b = ratio_steps(f, p)
    layers = 2 * (most + 1)  # 2m: waiting after m climbs, 2m + 1: copying
    prob = np.zeros((layers, upto + 2))
    wealth = np.zeros((layers, upto + 2))  # chance times the trader's ratio
    prob[0, 0] = wealth[0, 0] = 1.0
    sold_p = np.zeros(most + 1)
    sold_w = np.zeros(most + 1)
    out = {}
    head = math.exp(a)
    tail = math.exp(b) if f < 1 else 0.0
    for n in range(1, upto + 1):
        new_p = np.zeros_like(prob)
        new_w = np.zeros_like(wealth)
        new_p[:, 1 : n + 1] += p * prob[:, 0:n]
        new_p[:, 0:n] += (1 - p) * prob[:, 0:n]
        for layer in range(layers):
            up, down = (head, tail) if layer % 2 else (1.0, 1.0)
            new_w[layer, 1 : n + 1] += p * up * wealth[layer, 0:n]
            new_w[layer, 0:n] += (1 - p) * down * wealth[layer, 0:n]
        h = np.arange(n + 1)
        with np.errstate(invalid="ignore"):
            lr = h * a + (n - h) * b if f < 1 else np.where(h == n, n * a, -np.inf)
        for m in range(most + 1):
            wait, copy = 2 * m, 2 * m + 1
            if m < most:
                sell = lr >= -1e-12
                moved_p, moved_w = (
                    new_p[copy, : n + 1] * sell,
                    new_w[copy, : n + 1] * sell,
                )
                sold_p[m + 1] += moved_p.sum()
                sold_w[m + 1] += moved_w.sum()
                new_p[2 * m + 2, : n + 1] += moved_p
                new_w[2 * m + 2, : n + 1] += moved_w
                new_p[copy, : n + 1] -= moved_p
                new_w[copy, : n + 1] -= moved_w
            buy = lr <= math.log(low) + 1e-12
            moved_p, moved_w = new_p[wait, : n + 1] * buy, new_w[wait, : n + 1] * buy
            new_p[copy, : n + 1] += moved_p
            new_w[copy, : n + 1] += moved_w
            new_p[wait, : n + 1] -= moved_p
            new_w[wait, : n + 1] -= moved_w
        prob, wealth = new_p, new_w
        if n in (100, 1000, upto):
            out[n] = sold_p.copy()
    return out, sold_w / np.where(sold_p > 0, sold_p, 1), float(wealth.sum())


rivals = {"50%": climbs(0.5, 0.5, 4000), "30%": climbs(0.3, 0.5, 10000)}
for name, (chances, at_sale, total) in rivals.items():
    c.holds(f"4.3: the trader's mean ratio stays 1 ({name})", abs(total - 1) < 1e-9)
for row in T43:
    name, m = row[0], int(row[1].split()[0])
    chances, at_sale, _ = rivals[name]
    last = max(chances)
    if row[2].startswith("$"):
        sci_cell(f"4.3 tbl-n {name} {m}: after 100", chances[100][m], row[2])
    else:
        c.cell(f"4.3 tbl-n {name} {m}: after 100", chances[100][m], row[2])
    c.cell(f"4.3 tbl-n {name} {m}: after 1,000", chances[1000][m], row[3])
    shown, chance = c.equation(row[4])
    ratio_shown = row[4].strip("$").split("=")[0].split("/")[1].strip()
    c.cell(
        f"4.3 tbl-n {name} {m}: the trader's mean ratio at the end of climb {m}",
        at_sale[m],
        ratio_shown,
    )
    c.cell(f"4.3 tbl-n {name} {m}: 1 over it", shown, chance)
    c.cell(f"4.3 tbl-n {name} {m}: the whole game", chances[last][m], chance)
    c.holds(
        f"4.3 tbl-n {name} {m}: chance x mean ratio = 1",
        abs(chances[last][m] * at_sale[m] - 1) < 1e-4,
    )
    c.cell(f"4.3 tbl-n {name} {m}: the bound", 0.5**m, row[5])
    c.holds(
        f"4.3 tbl-n {name} {m}: rises with n, never past the bound",
        chances[100][m] <= chances[1000][m] <= chances[last][m] <= 0.5**m,
    )
c.prose(
    "so that climb multiplied the trader's ratio by $1.164/0.391 = <>$.",
    float(
        path_of(lambda past: Fraction(1, 2), "TTTHHHHHHH")[-1]
        / path_of(lambda past: Fraction(1, 2), "TT")[-1]
    ),
)
c.prose(
    "the trader's ratio at the end of the first climb is <> on average, so $P(M \\ge 1) = 1/<> = <>$.",
    rivals["50%"][1][1],
    rivals["50%"][1][1],
    rivals["50%"][0][4000][1],
)
c.holds(
    "4.3: the 50% rival's chances after 1,000 tosses are the whole game's, to three decimals",
    all(
        round(rivals["50%"][0][1000][m], 3) == round(rivals["50%"][0][4000][m], 3)
        for m in (1, 2, 3)
    ),
)
c.holds(
    "4.3: the 30% rival is still climbing after 1,000 tosses, and ends closer to the bounds",
    all(
        rivals["30%"][0][10000][m] - rivals["30%"][0][1000][m] > 0.01
        and rivals["30%"][0][10000][m] > rivals["50%"][0][4000][m]
        for m in (1, 2, 3)
    ),
)
c.holds(
    "4.3, 4.5: the first purchase is the last in at least half of the games",
    all(climbs(f, 0.5, 4000)[0][4000][1] <= 0.5 for f in (0.05, 0.1, 0.3, 0.5, 0.8))
    and all(
        "at least half of the games" in Checker(slug).raw
        for slug in ("favorable-games-the-trader", "favorable-games-press-play-4")
    ),
)
all_in = climbs(1.0, 0.5, 200)
c.holds("4.3: an all-in rival never climbs", all_in[0][200][1] == 0)
c.prose(
    "4. The chance is 0. A head multiplies this rival's ratio by $2/1.2 = 5/3$, and a tail makes it 0."
)
c.prose("Whatever the trader does next, the mean of their ratio stays at <>", 10.379)


# 4.4: after toss n, Ville's inequality started again bounds the chance of ever eps or more.
def settle(n, f, eps, p=0.6):
    """(P(ratio >= eps right after toss n), the bound, the bound summed directly over h)."""
    now = at_least(n, f, eps, p)
    bound = min(
        1.0, now + at_least(n, f, eps, p, coin=(1 + f) / 2, complement=True) / eps
    )
    a, b = ratio_steps(f, p)
    h = np.arange(n + 1)
    lr = h * a + (n - h) * b
    direct = float(
        np.sum(np.exp(binom.logpmf(h, n, p) + np.minimum(0.0, lr - math.log(eps))))
    )
    return now, bound, min(1.0, direct)


for row in T44[:6]:
    n = int(num(row[0].split()[0]))
    for col, f in ((1, 0.5), (3, 0.1)):
        now, bound, direct = settle(n, f, 1e-3)
        c.holds(
            f"4.4: the coin of the ratio's mean gives the direct sum (n {n}, f {f})",
            abs(bound - direct) <= 1e-9 * max(direct, 1e-300) + 1e-300,
        )
        for k, value in ((col, now), (col + 1, bound)):
            if row[k].startswith("$"):
                sci_cell(f"4.4 tbl-n {n} f {f} column {k}", value, row[k])
            else:
                c.cell(f"4.4 tbl-n {n} f {f} column {k}", value, row[k])
c.holds("4.4 tbl-n: the last row", T44[6][1:] == ["goes to 0"] * 4)


def first_below(f, eps, start=1, stop=20000):
    return next(n for n in range(start, stop) if settle(n, f, eps)[1] <= 0.01)


n50 = {k: first_below(0.5, 10.0**-k) for k in (1, 3, 6)}
n10 = first_below(0.1, 1e-3, start=3000)
c.holds(
    "4.4: the 10% bound is above 1% at toss 3,000", settle(3000, 0.1, 1e-3)[1] > 0.01
)
c.prose(
    "The bound for the stake of 50% falls to 1% after <> tosses, and the bound for 10% after <>: about ten times as many, as the two growth rates of the ratio, $<>$ and $<>$, would suggest.",
    n50[3],
    n10,
    mu_even(0.5) - mu_even(0.2),
    mu_even(0.1) - mu_even(0.2),
)
c.holds(
    "4.4: ... about ten times",
    9 < n10 / n50[3] < 11.5
    and 9 < (mu_even(0.5) - mu_even(0.2)) / (mu_even(0.1) - mu_even(0.2)) < 11.5,
)
c.prose(
    "For the stake of 50% the bound falls to 1% after <> tosses at a level of a tenth, after <> at a thousandth, and after <> at a millionth.",
    n50[1],
    n50[3],
    n50[6],
)
c.holds(
    "4.4: a thousand times smaller costs fewer than 200 more tosses",
    n50[6] - n50[3] < 200,
)

now500, bound500, _ = settle(500, 0.5, 1e-3)
c.prose(
    "After 500 tosses the chance that they still hold that much is only <>.", now500
)
c.prose(
    "the chance that this gambler *ever* holds a thousandth of Kelly's money again is at most <>.",
    bound500,
)
c.prose(
    "The log of the ratio falls by <> a toss on average, about a tenth of the <> at a stake of 50%, and so it takes about ten times as many tosses.",
    mu_even(0.2) - mu_even(0.1),
    mu_even(0.2) - mu_even(0.5),
)
c.prose(
    "and one toss adds $0.75 \\log 1.25 + 0.25 \\log 0.625 = <>$ to the log of the ratio on average.",
    0.75 * math.log(1.25) + 0.25 * math.log(0.625),
)
c.prose(
    "For a stake of 10% it lands heads with chance <>, and one toss adds <>.",
    0.55,
    0.55 * math.log(1.1 / 1.2) + 0.45 * math.log(0.9 / 0.8),
)
c.holds(
    "4.4: on the coin of the ratio's mean the log of the ratio rises at every stake but Kelly's",
    all(
        (1 + f) / 2 * ratio_steps(f)[0] + (1 - f) / 2 * ratio_steps(f)[1] > 0
        for f in np.linspace(0.001, 0.999, 999)
        if abs(f - 0.2) > 1e-9
    ),
)
c.prose(
    "From toss 500 on, the ratio would have to be multiplied by $0.001/0.0002 = <>$. That is a lead of 5 in a new game that starts at toss 500, and by Ville's inequality the chance of ever having it is at most $1/5 = <>$.",
    0.001 / 0.0002,
    0.2,
)


# The bound is a bound: follow the 50% gambler on from toss 300 until the rest is negligible.
def ever_again(n, f, eps, more, p=0.6):
    a, b = ratio_steps(f, p)
    dist = np.zeros(n + more + 2)
    dist[: n + 1] = binom.pmf(np.arange(n + 1), n, p)
    lr = np.arange(n + 1) * a + (n - np.arange(n + 1)) * b
    hit = lr >= math.log(eps)
    reached = dist[: n + 1][hit].sum()
    dist[: n + 1][hit] = 0
    for k in range(n + 1, n + more + 1):
        new = np.zeros_like(dist)
        new[1 : k + 1] += p * dist[0:k]
        new[0:k] += (1 - p) * dist[0:k]
        h = np.arange(k + 1)
        hit = h * a + (k - h) * b >= math.log(eps)
        reached += new[: k + 1][hit].sum()
        new[: k + 1][hit] = 0
        dist = new
    return reached


now300, bound300, _ = settle(300, 0.5, 1e-3)
true300 = ever_again(300, 0.5, 1e-3, 3000)
c.holds(
    f"4.4: from toss 300 on, the chance of ever a thousandth again ({true300:.4f}) lies between {now300:.4f} and the bound {bound300:.4f}",
    now300 <= true300 <= bound300,
)

# 4.5: the new bullet and the two new letters
c.prose(
    "at a stake of 50% on the 60% coin, it is below a thousandth for good from toss 500 on, with a chance of at least <>%",
    100 * (1 - settle(500, 0.5, 1e-3)[1]),
)

c.prose(
    "Then you win <> times in 100. The other <> times you lose \\$<> on average, and all in all you win nothing.",
    100 * won100,
    100 * rest100,
    round(loss100, 2),
    about=True,
)
c.prose(
    "On the 60% coin Kelly's money doubles about every <> tosses, so a lead of two is soon gone.",
    KELLY_DOUBLES,
    about=True,
)
c.prose(
    "your chance of *ever* holding ten times as much as Kelly is at most one in ten."
)
c.prose(
    "Once you are down to a tenth of Kelly's money, your chance of ever being level again is at most one in ten, whatever you do."
)

# --- the notation pass (Ravi, 2026-12-21) -----------------------------------------------
# Kelly's money is z_n(h; f^*); every page says who decides what; no old form is left.
for snippet in (
    r"**Who decides what.** You decide when to quit. The coin gives $p$.",
    r"**Who decides what.** You decide the stake $f$ and the lead $r$. The coin gives $p$, and with it Kelly's stake $f^*(p)$.",
    "**Who decides what.** The rival decides their stake, and the trader decides when to buy and when to sell.",
    r"**Who decides what.** You decide the stake $f$, and the level $\varepsilon$ is yours to pick.",
    "coin of the ratio's mean",
):
    c.prose(snippet)
for old in (
    r"\\mu\(f\)",
    r"\\sigma\(f\)",
    r"g\(N_n\)",
    r"(?<![a-z_])g\(h\)",
    r"g\^\*",
    r"\\mu\(0\.\d+\)",
    r"\\mu\(f\^\*\)",
    r"f\^\* = p - q",
    r"coin of the mean(?! for your money)",
):
    c.holds(f"no Part 4 page writes {old}", not re.search(old, c.raw))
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

# Page 4.2: how deep Kelly can fall (2026-12-24). Page 1.5 states both rules.
fall = {x: ride.ever_down(0.2, 0.6, x, [10_000])[10_000] for x in (0.5, 0.25, 0.1)}
c.prose(
    "On the 60% coin the exact chances are <> for a half, <> for a quarter, and <> for a tenth.",
    *fall.values(),
)
c.holds(
    "4.2: each is a little below its share",
    all(0.85 * x < v < x for x, v in fall.items()),
)
c.prose(
    "**At the best stake, the chance that your money is ever down to a share $x$ of the start is at most $x$.**"
)
c.prose("when you are down to half, it is $1/0.5^3 = <>$", 1 / 0.5**3)
c.prose(
    "A head multiplies this number by $1/1.1^3 = <>$, and a tail multiplies it by $1/0.9^3 = <>$.",
    1 / 1.1**3,
    1 / 0.9**3,
)
c.prose(r"0.6 \times 0.7513 + 0.4 \times 1.3717 = <> ,", 0.6 / 1.1**3 + 0.4 / 0.9**3)
c.cell("4.2: the same from the printed numbers", 0.6 * 0.7513 + 0.4 * 1.3717, "0.9995")
half_stake = ride.ever_down(0.1, 0.6, 0.5, [10_000])[10_000]
c.prose(
    "On our coin the exact chance for a half is <>, and the bound is <>.",
    half_stake,
    0.5**3,
)
for t in (0.005, 0.1, 0.25, 0.4, 0.499):
    left = (0.5 + t) / (1 + t) ** 3 + (0.5 - t) / (1 - t) ** 3
    top, below = 1 - 3 * t**2 - 2 * t**4, 1 - 3 * t**2 + 3 * t**4 - t**6
    c.holds(
        f"4.2: the average factor of 1/S^3 at half of Kelly's stake, t = {t}",
        math.isclose(left, top / (1 - t**2) ** 3)
        and math.isclose(below, (1 - t**2) ** 3)
        and top < below,
    )

c.finish()
