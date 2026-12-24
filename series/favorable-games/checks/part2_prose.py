"""Recompute every number Part 2's prose, tables and captions write by hand.

The tables are read from the post itself, so a cell that changes there is checked here. The
lab's numbers are checked by widgets/check_part2.mjs.
"""

import math
import re
from fractions import Fraction
from pathlib import Path

import numpy as np
from favgames import kelly as K
from prosecheck import Checker
from scipy.stats import binom

# Part 2 is four pages. A number may stand on any of them.
PAGES = (
    "favorable-games-fractions",
    "favorable-games-the-brink",
    "favorable-games-one-bet-at-a-time",
    "favorable-games-press-play-2",
)
POSTS = [
    Path(__file__).resolve().parents[3] / "posts" / slug / "index.qmd" for slug in PAGES
]
RAW = "\n".join(post.read_text() for post in POSTS)
TEXT = re.sub(r"\s+", " ", RAW)
ln = math.log
rows = []


def say(text, value, quoted, tol):
    ok = abs(value - quoted) <= tol
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {text:<66} {value:.6g}  (prose {quoted:g})")


def holds(text, ok):
    rows.append(bool(ok))
    print(f"{'ok  ' if ok else 'FAIL'} {text}")


def appears(snippet):
    ok = re.sub(r"\s+", " ", snippet) in TEXT
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} in the post: {snippet[:76]}")


def table(label):
    """The cells of a pipe table, without its header, found from its caption's label."""
    lines = RAW.splitlines()
    end = next(i for i, line in enumerate(lines) if f"{{#{label}}}" in line)
    while not lines[end].startswith("|"):
        end -= 1
    start = end
    while lines[start - 1].startswith("|"):
        start -= 1
    body = lines[start + 2 : end + 1]
    return [[c.strip() for c in line.strip("|").split("|")] for line in body]


def num(cell):
    """A number as the post prints it: $2.09 with its backslash, 38.9%, −0.0845, +0.2, 4/3."""
    s = (
        cell.replace("\\$", "")
        .replace("\u2212", "-")
        .replace("+", "")
        .replace(",", "")
        .strip()
    )
    if s.endswith("%"):
        return float(s[:-1]) / 100
    return float(Fraction(s)) if "/" in s else float(s)


def decimals(cell):
    """Half a unit in the last printed digit, so a rounded cell passes and a wrong one fails."""
    s = cell.replace("\\$", "").strip()
    scale = 0.01 if s.endswith("%") else 1.0
    s = s.rstrip("%")
    places = len(s.split(".")[1]) if "." in s else 0
    return 0.5000001 * 10**-places * scale


def cell(text, value, printed):
    say(
        text,
        value,
        num(printed),
        decimals(printed) if "/" not in printed and "." in printed else 1e-9,
    )


def mu(f, p, o=2.0):
    return p * ln(1 + (o - 1) * f) + (1 - p) * ln(1 - f)


def middle(f, p, o, heads, tails):
    return (1 + (o - 1) * f) ** heads * (1 - f) ** tails


def best(p, o):
    return max(0.0, (p * o - 1) / (o - 1))


crit = K.coin_critical_at_odds

# --- is it a good bet? ---------------------------------------------------------------------------
say("ten bets: 4 wins of $2 less 6 losses of $1", 4 * 2 - 6 * 1, 2, 0)
say("20 cents for every dollar", 2 / 10, 0.2, 1e-12)
say("edge of the 40% coin", 0.4 * 3 - 1, 0.2, 1e-12)
say("edge of the 60% coin", 0.6 * 2 - 1, 0.2, 1e-12)
holds(
    "at even money po - 1 = p - q",
    all(
        abs((2 * x - 1) - (x - (1 - x))) < 1e-12
        for x in (Fraction(1, 3), 0.45, 0.6, 0.9)
    ),
)
for name, p, o, even, edge in table("tbl-edges"):
    p, o = num(p), num(o)
    cell(f"tbl-edges: {name[:34]}: break-even", 1 / o, even)
    cell(f"tbl-edges: {name[:34]}: edge", p * o - 1, edge)
say("nine wins at 5 cents", 9 * 0.05, 0.45, 1e-12)
holds("... do not pay for one lost dollar", 9 * 0.05 < 1)

# --- the best stake ------------------------------------------------------------------------------
say("20% on the 40% coin: a head", 0.80 + 0.2 * 3, 1.40, 1e-12)
say("10% on the 40% coin: a head", 0.90 + 0.1 * 3, 1.2, 1e-12)
say("1.4^40 x 0.8^60", middle(0.2, 0.4, 3, 40, 60), 1.07, 0.005)
say("1.2^40 x 0.9^60", middle(0.1, 0.4, 3, 40, 60), 2.64, 0.005)
holds(
    "the middle of 100 tosses of the 40% coin is 40 heads",
    binom(100, 0.4).median() == 40,
)
stakes = {}
for f, head, tail, end in table("tbl-stakes"):
    f = num(f)
    cell(f"tbl-stakes {f:.0%}: a head", 1 + 2 * f, head)
    cell(f"tbl-stakes {f:.0%}: a tail", 1 - f, tail)
    cell(f"tbl-stakes {f:.0%}: the middle", middle(f, 0.4, 3, 40, 60), end)
    stakes[f] = middle(f, 0.4, 3, 40, 60)
holds("the best of these stakes is 10%", max(stakes, key=stakes.get) == 0.1)
say("mean factor of the 60% coin at 20%", 0.6 * 1.2 + 0.4 * 0.8, 1.04, 1e-12)
say("mean factor of the 40% coin at 20%", 0.4 * 1.4 + 0.6 * 0.8, 1.04, 1e-12)
say("its two results are 0.6 apart", 1.4 - 0.8, 0.6, 1e-12)
say("those of the 60% coin 0.4 apart", 1.2 - 0.8, 0.4, 1e-12)
say("1 + 2 x 0.2", 1 + 2 * 0.2, 1.4, 1e-12)
holds(
    "at half the stake a win adds the same share on both coins",
    abs(2 * 0.10 - 1 * 0.20) < 1e-12,
)
grid = [
    (p, o)
    for p in np.linspace(0.05, 0.95, 19)
    for o in (1.1, 1.5, 2, 3, 5, 8)
    if p * o > 1.0001
]
h = 1e-6
holds(
    "the slope formula is the slope",
    all(
        abs(
            (p * (o - 1) / (1 + (o - 1) * f) - (1 - p) / (1 - f))
            - (mu(f + h, p, o) - mu(f - h, p, o)) / (2 * h)
        )
        < 1e-5
        for p, o in grid
        for f in (0.05, 0.3, 0.6)
    ),
)
for name, at in (
    ("first log", lambda f, o: ln(1 + (o - 1) * f)),
    ("second log", lambda f, o: ln(1 - f)),
):
    slope = {
        "first log": lambda f, o: (o - 1) / (1 + (o - 1) * f),
        "second log": lambda f, o: -1 / (1 - f),
    }[name]
    holds(
        f"the slope of the {name}",
        all(
            abs((at(f + h, o) - at(f - h, o)) / (2 * h) - slope(f, o)) < 1e-5
            for f in (0.05, 0.3, 0.6)
            for o in (1.5, 2, 3, 6)
        ),
    )
for p, o, f in ((0.6, 2, 0.2), (0.4, 3, 0.1), (0.2, 6, 0.04), (0.9, 4 / 3, 0.6)):
    q = 1 - p
    sides = (
        (p * (o - 1) / (1 + (o - 1) * f), q / (1 - f)),
        (p * (o - 1) * (1 - f), q * (1 + (o - 1) * f)),
        (p * (o - 1) - p * (o - 1) * f, q + q * (o - 1) * f),
        (p * (o - 1) - q, p * (o - 1) * f + q * (o - 1) * f),
        (p * (o - 1) - q, (o - 1) * f),
        (p * o - 1, (o - 1) * f),
    )
    holds(
        f"every line of the algebra balances at p={p}",
        all(abs(a - b) < 1e-9 for a, b in sides),
    )
holds(
    "with no edge the curve only goes down from a stake of 0",
    all(
        np.all(np.diff([mu(f, p, o) for f in np.linspace(0, 0.99, 200)]) < 0)
        for p, o in ((0.45, 2), (0.4, 2), (0.9, 1.05), (0.5, 2), (1 / 3, 3))
    ),
)
holds(
    "f* is the top of the curve",
    all(
        mu(best(p, o), p, o)
        >= max(mu(f, p, o) for f in np.arange(0, 0.999, 0.001)) - 1e-12
        for p, o in grid
    ),
)
holds(
    "at the best stake a win grows your money by exactly your edge",
    all(abs((o - 1) * best(p, o) - (p * o - 1)) < 1e-12 for p, o in grid),
)
say("0.2/2", 0.2 / 2, 0.1, 1e-12)
same = []
for p, o, profit, stake, win, end in table("tbl-same"):
    p, o = num(p), num(o)
    say(f"tbl-same p={p}: the edge of the caption", p * o - 1, 0.2, 1e-9)
    say(
        f"tbl-same p={p}: after 100 bets",
        math.exp(100 * mu(best(p, o), p, o)),
        num(end),
        0.5 if num(end) > 100 else 0.005,
    )
    same.append((p, best(p, o), mu(best(p, o), p, o)))
    say(f"tbl-same p={p}: profit", o - 1, num(profit), 1e-9)
    say(f"tbl-same p={p}: best stake", best(p, o), num(stake), 1e-9)
    cell(f"tbl-same p={p}: a win multiplies by", 1 + (o - 1) * best(p, o), win)

holds(
    "tbl-same: the rarer the win, the smaller the stake and the slower the growth",
    len(same) == 4
    and all(
        a[0] > b[0] and a[1] > b[1] and a[2] > b[2] for a, b in zip(same, same[1:])
    ),
)
# the bold line of that section holds at every edge, and not only at 0.2
for edge in (0.01, 0.05, 0.2, 0.5, 1.0, 3.0):
    bets = [
        (p, (1 + edge) / p)
        for p in np.linspace(0.01, 0.995, 300)
        if (1 + edge) / p > 1.0001
    ]
    ok = [(best(p, o), mu(best(p, o), p, o)) for p, o in bets if 0 < best(p, o) < 1]
    holds(
        f"among bets with an edge of {edge}, a higher chance gives a larger stake and faster growth ({len(ok)} bets)",
        len(ok) > 50 and all(b[0] > a[0] and b[1] > a[1] for a, b in zip(ok, ok[1:])),
    )

# --- why twice -------------------------------------------------------------------------------------
say("brink of the 60% coin", crit(0.6, 2), 0.389, 5e-4)
say("brink of the 40% coin", crit(0.4, 3), 0.204, 5e-4)
costs, gains = {}, {}
for name, gain, cost, rate in table("tbl-cost"):
    p, o = (0.6, 2) if "60% coin" in name else (0.4, 3)
    f = num(name.split(",")[-1])
    which = "twice" if "twice" in name else "half" if "half" in name else "best"
    cell(f"tbl-cost {name[4:12]} {f:.0%}: gain", (p * o - 1) * f, gain)
    cell(f"tbl-cost {name[4:12]} {f:.0%}: growth rate", mu(f, p, o), rate)
    cell(f"tbl-cost {name[4:12]} {f:.0%}: cost", 0.2 * f - mu(f, p, o), cost)
    say(
        f"tbl-cost {name[4:12]} {f:.0%}: the printed row adds up",
        num(gain) - num(rate),
        num(cost),
        1.01e-4,
    )
    holds(
        f"tbl-cost {name[4:12]} {f:.0%}: the row says what it is",
        abs(f - best(p, o) * {"half": 0.5, "best": 1, "twice": 2}[which]) < 1e-12,
    )
    costs[p, which] = 0.2 * f - mu(f, p, o)
    gains[p, which] = 0.2 * f
holds("the table has both coins at all three stakes", len(costs) == 6)
holds(
    "at half of the best stake the cost is about a quarter, on both coins",
    all(abs(costs[p, "half"] / costs[p, "best"] - 0.25) < 0.01 for p in (0.6, 0.4)),
)
holds(
    "the 40% coin's gain at the best stake is half as large, and it grows at about half the rate",
    abs(gains[0.4, "best"] / gains[0.6, "best"] - 0.5) < 1e-9
    and abs(mu(0.1, 0.4, 3) / mu(0.2, 0.6) - 0.5) < 0.02,
)
holds(
    "the cost of the 60% coin goes up about four times",
    4 < costs[0.6, "twice"] / costs[0.6, "best"] < 4.2,
)
holds(
    "the cost of the 40% coin goes up nearly four times",
    3.8 < costs[0.4, "twice"] / costs[0.4, "best"] < 4,
)
holds(
    "at the best stake the cost is about half of the gain, on both coins",
    all(abs(costs[p, "best"] / gains[p, "best"] - 0.5) < 0.02 for p in (0.6, 0.4)),
)
say("e^0.0201", math.exp(0.0201), 1.0203, 5e-5)
say("the pair at 10%", 1 - 1.1 * 0.9, 0.01, 1e-12)
say("the pair at 20%", 1 - 1.2 * 0.8, 0.04, 1e-12)
say("0.2^2/2", 0.2**2 / 2, 0.02, 1e-12)
holds(
    "on the 60% coin the growth rate is close to 0.2 f - f^2/2",
    all(
        abs(mu(f, 0.6) - (0.2 * f - f * f / 2)) < 0.0025
        for f in np.arange(0, 0.41, 0.01)
    ),
)
parabola = lambda f: 0.2 * f - f * f / 2  # noqa: E731
holds(
    "the parabola is 0 at 0 and at 40%, and its top is at 20%",
    parabola(0) == 0
    and abs(parabola(0.4)) < 1e-15
    and abs(max(np.arange(0, 0.41, 0.001), key=parabola) - 0.2) < 1e-9,
)
small = [
    (p, o)
    for o in np.concatenate(
        [np.arange(1.02, 2, 0.02), np.arange(2, 16, 0.25), [20, 50, 100]]
    )
    for edge in np.arange(0.002, 0.0501, 0.002)
    for p in [(1 + edge) / o]
    if p < 1 and best(p, o) <= 0.05
]
spread = [crit(p, o) / (2 * best(p, o)) for p, o in small]
holds(
    f"edge and best stake both under 5%: the brink is within 2% of the double ({min(spread):.4f} to {max(spread):.4f}, {len(small)} bets)",
    len(small) > 500 and 0.98 < min(spread) and max(spread) < 1.02,
)
say("the first bet of tbl-same: its brink", crit(0.9, 4 / 3), 0.91, 0.005)
say(
    "... one and a half times its best stake",
    crit(0.9, 4 / 3) / best(0.9, 4 / 3),
    1.5,
    0.05,
)
holds(
    "on a strong favourite the growth is gone before twice the best stake",
    all(
        crit(p, o) < 1.9 * best(p, o)
        for p, o in ((0.9, 4 / 3), (0.93, 1.1), (0.97, 1.05))
    ),
)
holds(
    "at even money, twice the best stake is always past the brink",
    all(mu(2 * (2 * p - 1), p) < 0 for p in np.arange(0.501, 0.7496, 0.0005)),
)
for d in (0.02, 0.2, 0.4):
    x = 2 * d
    half_sum = -sum(x ** (2 * k) / (2 * k) for k in range(1, 4000))
    difference = 2 * sum(x ** (2 * k - 1) / (2 * k - 1) for k in range(1, 4000))
    say(
        f"half of the sum of the logs, d={d}",
        half_sum,
        (ln(1 + x) + ln(1 - x)) / 2,
        1e-9,
    )
    say(f"the difference of the logs, d={d}", difference, ln(1 + x) - ln(1 - x), 1e-9)
    series = sum(
        (1 / (2 * (2 * k - 1)) - 1 / (2 * k)) * x ** (2 * k) for k in range(1, 4000)
    )
    say(
        f"the box's series is the growth rate at 2d, d={d}",
        series,
        mu(x, (1 + d) / 2),
        1e-9,
    )
say("... on the 60% coin", mu(0.4, 0.6), -0.0024, 5e-5)

# --- the binary search -----------------------------------------------------------------------------
left, right = 0.2, 1.0
for step, between, half_, rate, side in table("tbl-search"):
    half = (left + right) / 2
    a, b = (num(x) for x in between.split(" and "))
    holds(
        f"tbl-search step {step}: between {between}",
        abs(a - left) < 1e-9 and abs(b - right) < 1e-9,
    )
    say(f"tbl-search step {step}: halfway", half, num(half_), 1e-9)
    cell(f"tbl-search step {step}: growth rate", mu(half, 0.6), rate)
    up = mu(half, 0.6) > 0
    holds(
        f"tbl-search step {step}: {side}",
        side == ("further right" if up else "further left"),
    )
    left, right = (half, right) if up else (left, half)
holds(
    "after five steps it is between 37.5% and 40%",
    abs(left - 0.375) < 1e-9 and abs(right - 0.4) < 1e-9,
)
holds("after 50 steps the range is narrower than 10^-15", 1 / 2**50 < 1e-15)
holds(
    "the brackets of the box: 1/2 - 1/2, 1/6 - 1/4, 1/10 - 1/6",
    [Fraction(1, 2 * (2 * k - 1)) - Fraction(1, 2 * k) for k in (1, 2, 3)]
    == [0, Fraction(1, 6) - Fraction(1, 4), Fraction(1, 10) - Fraction(1, 6)],
)
holds(
    "past the best stake the curve only goes down",
    all(
        np.all(np.diff([mu(f, p, o) for f in np.linspace(best(p, o), 0.999, 400)]) < 0)
        for p, o in grid
    ),
)
say("brink of p = 0.2 at odds of 6", crit(0.2, 6), 0.084, 5e-4)

# --- try it yourself ---------------------------------------------------------------------------------
say("edge at p = 0.5, o = 3", 0.5 * 3 - 1, 0.5, 1e-12)
say("best stake", best(0.5, 3), 0.25, 1e-12)
say("1.5^5 x 0.75^5", middle(0.25, 0.5, 3, 5, 5), 1.80, 0.005)
say("2^5 x 0.5^5", middle(0.5, 0.5, 3, 5, 5), 1, 1e-12)
say("twice the best stake is the brink", crit(0.5, 3), 0.5, 1e-9)

# --- bets that change ----------------------------------------------------------------------------------
say("edge of the 45% coin", 0.45 * 2 - 1, -0.1, 1e-12)
heads = np.convolve(binom.pmf(range(101), 100, 0.6), binom.pmf(range(101), 100, 0.45))
holds(
    "the middle number of heads with both coins is 60 + 45",
    int(np.searchsorted(np.cumsum(heads), 0.5)) == 105,
)
for name, first, second, total in table("tbl-plans"):
    f = {"Each": 0.2, "5% o": 0.05, "20% ": 0.2}[name[:4]]
    a = middle(f, 0.6, 2, 60, 40)
    b = 1.0 if name.startswith("Each") else middle(f, 0.45, 2, 45, 55)
    for printed, value in ((first, a), (second, b)):
        shown = printed.strip("$").split("=")[-1].strip()
        say(
            f"tbl-plans: {name[:12]}",
            value,
            float(shown),
            decimals(shown) if "." in shown else 1e-9,
        )
    cell(f"tbl-plans: {name[:12]}: total", a * b, total)
    shown = [float(c.strip("$").split("=")[-1]) for c in (first, second)]
    say(
        f"tbl-plans: {name[:12]}: the printed row multiplies",
        shown[0] * shown[1],
        num(total),
        0.005,
    )
both = lambda f: (mu(f, 0.6) + mu(f, 0.45)) / 2  # noqa: E731
grid_f = np.arange(0, 0.5, 0.001)
say(
    "the best single stake for both coins",
    grid_f[np.argmax([both(f) for f in grid_f])],
    0.05,
    1e-9,
)
holds(
    "... because the two curves average to the 52.5% coin's",
    all(abs(both(f) - mu(f, 0.525)) < 1e-12 for f in (0.05, 0.2, 0.4)),
)
say("the first strategy earns $6.49", middle(0.2, 0.6, 2, 60, 40) - 1, 6.49, 0.005)
for (name, first, second, average), f in zip(table("tbl-rates"), (0.2, 0.05, 0.2)):
    x, y = mu(f, 0.6), 0.0 if name.startswith("20% and nothing") else mu(f, 0.45)
    cell(f"tbl-rates: {name}: 60% coin", x, first)
    if y:
        cell(f"tbl-rates: {name}: 45% coin", y, second)
    else:
        holds(f"tbl-rates: {name}: 45% coin is 0", num(second) == 0)
    cell(f"tbl-rates: {name}: average", (x + y) / 2, average)
    say(
        f"tbl-rates: {name}: the printed row averages",
        (num(first) + num(second)) / 2,
        num(average),
        5.1e-6,
    )
    dollars = num(
        next(
            r
            for r in table("tbl-plans")
            if r[0][:2] == {"20% and nothing": "Ea"}.get(name, name[:2])
        )[-1]
    )
    say(
        f"tbl-rates: {name}: 200 tosses at the printed average",
        math.exp(200 * num(average)),
        dollars,
        0.005,
    )

# --- one toss in numbers and in letters ------------------------------------------------------------------
chance, factor, log_factor = table("tbl-general")
say("toss 7: chance of a win", 0.4, num(chance[3]), 1e-12)
say("toss 7: chance of a loss", 0.6, num(chance[4]), 1e-12)
cell("toss 7: factor of a win", 1 + (3 - 1) * 0.1, factor[3])
cell("toss 7: factor of a loss", 1 - 0.1, factor[4])
cell("toss 7: log factor of a win", ln(1.2), log_factor[3])
cell("toss 7: log factor of a loss", ln(0.9), log_factor[4])
say("toss 7: growth rate", 0.4 * ln(1.2) + 0.6 * ln(0.9), 0.0097, 5e-5)
say("toss 7: growth rate, as printed", 0.4 * 0.1823 + 0.6 * -0.1054, 0.0097, 5e-5)
say("growth rate of 45%", mu(0.45, 0.6), -0.0162, 5e-5)
say("average of 20% and 45%", (mu(0.2, 0.6) + mu(0.45, 0.6)) / 2, 0.0020, 5e-5)
say("(0.0201 - 0.0162)/2 (as printed)", (0.0201 - 0.0162) / 2, 0.0020, 5.1e-5)
holds(
    "ten times more slowly than a steady 20%",
    9.5 < mu(0.2, 0.6) / ((mu(0.2, 0.6) + mu(0.45, 0.6)) / 2) < 10.5,
)
say("growth rate of 60%", mu(0.6, 0.6), -0.0845, 5e-5)
say("average of 20% and 60%", (mu(0.2, 0.6) + mu(0.6, 0.6)) / 2, -0.0322, 5e-5)
say("(0.0201 - 0.0845)/2 (as printed)", (0.0201 - 0.0845) / 2, -0.0322, 1e-9)
say("mu(0.1) on the 40% coin", mu(0.1, 0.4, 3), 0.0097, 5e-5)
say("a 5% cut on even money", 2 / 1.05, 1.905, 5e-4)
say("the edge after it, in cents", 100 * (0.6 * 2 / 1.05 - 1), 14, 0.5)
say("the edge after a 20% cut", 0.6 * 2 / 1.2 - 1, 0, 1e-12)

# --- the puzzle that ends the part --------------------------------------------------------------------------
say("gamblers who still hold money after ten tosses", 0.6**10, 0.006, 5e-4)
say("the mean of their money", 1.2**10, 6.19, 0.005)

# a simulation of the law for changing bets: two coins in turn, 20% and nothing
rng = np.random.default_rng(1961)
h60 = rng.binomial(500_000, 0.6, 2_000)
steps = (h60 * ln(1.2) + (500_000 - h60) * ln(0.8)) / 1_000_000
holds(
    f"after a million tosses the average step is near 0.0101 ({steps.min():.4f} to {steps.max():.4f})",
    abs(steps.min() - 0.01007) < 8e-4 and abs(steps.max() - 0.01007) < 8e-4,
)
for sentence in (
    "At the best stake, a win grows your money by exactly your edge.",
    "Doubling the stake doubles the gain and about quadruples the drag.",
    "A strategy's growth rate is the average of the growth rates of its bets.",
):
    appears(sentence)


# --- tbl-rv: the random variables and their distributions (2026-12-19) ----------------------------------------------
def two_point(win, loss, chance):
    """Mean and standard deviation of a variable with two values."""
    mean = chance * win + (1 - chance) * loss
    return mean, math.sqrt(chance * win**2 + (1 - chance) * loss**2 - mean**2)


say("tbl-rv: mean of the dollar, 40% coin", two_point(3, 0, 0.4)[0], 1.20, 1e-9)
say("tbl-rv: sd of the dollar, 40% coin", two_point(3, 0, 0.4)[1], 1.47, 0.005)
say("tbl-rv: sd of the dollar by formula", 3 * math.sqrt(0.24), 1.47, 0.005)
say("the dollar on the 60% coin: mean", two_point(2, 0, 0.6)[0], 1.20, 1e-9)
say("the dollar on the 60% coin: sd", two_point(2, 0, 0.6)[1], 0.98, 0.005)
say("tbl-rv: mean of V", two_point(1.2, 0.9, 0.4)[0], 1.02, 1e-9)
say("tbl-rv: sd of V", two_point(1.2, 0.9, 0.4)[1], 0.147, 0.0005)
say("tbl-rv: sd of V by formula", 3 * 0.1 * math.sqrt(0.24), 0.147, 0.0005)
say("tbl-rv: mean of W", two_point(ln(1.2), ln(0.9), 0.4)[0], 0.0097, 0.00005)
say("tbl-rv: sd of W", two_point(ln(1.2), ln(0.9), 0.4)[1], 0.141, 0.0005)
say(
    "tbl-rv: sd of W by formula",
    math.sqrt(0.24) * (ln(1.2) - ln(0.9)),
    0.141,
    0.0005,
)
sd_20 = two_point(ln(1.2), ln(0.8), 0.6)[1]
say("sd of a log factor at 20% on the 60% coin", sd_20, 0.199, 0.0005)
say(
    "mean of the average step over 200 tosses",
    two_point(ln(1.2), ln(0.8), 0.6)[0] / 2,
    0.0101,
    0.00005,
)
say("its sd, exactly", math.sqrt(100 * sd_20**2) / 200, 0.0099, 0.00005)
say("its sd, from the printed 0.199", math.sqrt(100 * 0.199**2) / 200, 0.0099, 0.00006)

# --- the four pages: the sentences that each page added (2026-12-20) -----------------------------
# Part 2.1: the figure of every stake, and the exercise
for f, dollars in (
    (0.05, 2.09),
    (0.10, 2.64),
    (0.15, 2.10),
    (0.20, 1.07),
    (0.25, 0.35),
):
    say(
        f"fig-stakes: the dot at {f:.0%}", math.exp(100 * mu(f, 0.4, 3)), dollars, 0.005
    )
say("fig-stakes: the top of the 40% coin", math.exp(100 * mu(0.1, 0.4, 3)), 2.64, 0.005)
say("fig-stakes: the top of the 60% coin", math.exp(100 * mu(0.2, 0.6, 2)), 7.49, 0.005)
holds(
    "fig-stakes: e^{100 mu} is the middle gambler's money",
    abs(math.exp(100 * mu(0.1, 0.4, 3)) - middle(0.1, 0.4, 3, 40, 60)) < 1e-9,
)
say("the 50% coin at odds of 3: edge", 0.5 * 3 - 1, 0.5, 1e-12)
say("... best stake", best(0.5, 3), 0.25, 1e-12)
say("... ten tosses at the best stake", middle(0.25, 0.5, 3, 5, 5), 1.80, 0.005)
say("the horse: break-even chance", 1 / 5, 0.2, 1e-12)
say("the horse: a dollar brings back", 0.25 * 5, 1.25, 1e-12)
say("the horse: best stake", best(0.25, 5), 0.0625, 1e-12)
say("the horse: a win multiplies by", 1 + 4 * 0.0625, 1.25, 1e-12)
holds(
    "the horse: a win grows your money by the edge",
    abs((5 - 1) * best(0.25, 5) - (0.25 * 5 - 1)) < 1e-12,
)
appears("so the best stake is $0.25/4 = 6.25\\%$")
appears(
    "So the best stake is $0.25/4 = 6.25\\%$ of your money, and half of that is about 3%."
)
# Part 2.2: the exercise
say("the 50% coin: gain at the best stake", 0.5 * 0.25, 0.125, 1e-12)
say("... 0.5 log 1.5", 0.5 * ln(1.5), 0.2027, 0.00005)
say("... 0.5 log 0.75", -0.5 * ln(0.75), 0.1438, 0.00005)
say("... growth rate at the best stake", mu(0.25, 0.5, 3), 0.0589, 0.00005)
say("... the drag", 0.5 * 0.25 - mu(0.25, 0.5, 3), 0.0661, 0.00005)
holds(
    "... a little more than half of the gain",
    0.5 < (0.125 - mu(0.25, 0.5, 3)) / 0.125 < 0.55,
)
say("... ten tosses at 50%", middle(0.5, 0.5, 3, 5, 5), 1, 1e-12)
say("... growth rate at 50%", mu(0.5, 0.5, 3), 0, 1e-12)
say("... the brink", crit(0.5, 3), 0.5, 1e-9)
say("... search step 1: halfway", (0.25 + 1) / 2, 0.625, 1e-12)
say("... the factors there", 1 + 2 * 0.625, 2.25, 1e-12)
say("... 0.5 log 2.25", 0.5 * ln(2.25), 0.4055, 0.00005)
say("... 0.5 log 0.375", -0.5 * ln(0.375), 0.4904, 0.00005)
say("... growth rate at 62.5%", mu(0.625, 0.5, 3), -0.0849, 0.00005)
say("... search step 2: halfway", (0.25 + 0.625) / 2, 0.4375, 1e-12)
say("... the factors there", 1 + 2 * 0.4375, 1.875, 1e-12)
say("... 0.5 log 1.875", 0.5 * ln(1.875), 0.3143, 0.00005)
say("... 0.5 log 0.5625", -0.5 * ln(0.5625), 0.2877, 0.00005)
say("... growth rate at 43.75%", mu(0.4375, 0.5, 3), 0.0266, 0.00005)
appears(
    "the growth rate is $0.5 \\log 1.5 + 0.5 \\log 0.75 = 0.2027 - 0.1438 = 0.0589$"
)
appears("the tiles read 25.0% for the best stake and 50.0% for the brink")
# Part 2.3: the exercise
say("two coins: edge of the 45% coin", 0.45 * 2 - 1, -0.1, 1e-12)
say(
    "two coins: the total growth of 20 tosses",
    10 * mu(0.25, 0.5, 3) + 10 * 0,
    0.589,
    0.0005,
)
say("two coins: after 20 tosses, as printed", math.exp(0.589), 1.80, 0.005)
say("two coins: after 20 tosses", math.exp(20 * mu(0.25, 0.5, 3) / 2), 1.80, 0.005)
say("two coins: 0.45 log 1.25", 0.45 * ln(1.25), 0.1004, 0.00005)
say("two coins: 0.55 log 0.75", -0.55 * ln(0.75), 0.1582, 0.00005)
say("two coins: 25% on the 45% coin", mu(0.25, 0.45, 2), -0.0578, 0.00005)
say(
    "two coins: 25% on both",
    (mu(0.25, 0.5, 3) + mu(0.25, 0.45, 2)) / 2,
    0.0005,
    0.00005,
)
holds(
    "two coins: about fifty times more slowly",
    45 < (mu(0.25, 0.5, 3) / 2) / ((mu(0.25, 0.5, 3) + mu(0.25, 0.45, 2)) / 2) < 60,
)
appears("which is about 0.0005")
# Part 2.4: the table has the four random variables that its opening counts
table_rows = re.findall(
    r"^\| \$[^|]*\| (\$\{|[^|]*P(\(|\\bigl))", POSTS[3].read_text(), flags=re.M
)
say("rows in the table of random variables", len(table_rows), 4, 0)
appears("Part 2 used four random variables. One is new: what a dollar brings back.")
for slug in PAGES[1:]:
    holds(f"Part 2.1 links to {slug}", f"(../{slug}/)" in POSTS[0].read_text())

# --- after the reader review of the four pages (2026-12-20) ----------------------------------------------
# Part 2.1: the mean factor of any bet, and the summary that holds only among bets with the same edge
appears("Together that is $1 - f + pof = 1 + (po - 1)f$.")
holds(
    "the mean factor is 1 plus the edge times the stake, on any bet",
    all(
        abs(p * (1 + (o - 1) * f) + (1 - p) * (1 - f) - (1 + (p * o - 1) * f)) < 1e-12
        for p in (0.2, 0.4, 0.6, 0.9)
        for o in (1.5, 2, 3, 10)
        for f in (0.05, 0.2, 0.7)
    ),
)
appears(
    "So among bets with the same edge, the rarer the win, the smaller the stake, and the slower your money grows"
)
holds(
    "... and not among all bets: the exercise coin wins less often and stakes more",
    best(0.5, 3) > best(0.6, 2),
)
# Part 2.2: the drag at other odds, and half of the gain at the best stake
say(
    "the number in the drag of the 40% coin", (0.4 * (3 - 1) ** 2 + 0.6) / 2, 1.1, 1e-12
)
appears(
    "At a stake of 10% that gives $1.1 \\times 0.1^2 = 0.011$, and the table says 0.0103."
)
say("the gain at the best stake of the 60% coin", 0.2 * 0.2, 0.04, 1e-12)
appears(
    "On the 60% coin that makes a gain of $0.2^2 = 0.04$ and a drag of $0.2^2/2 = 0.02$, and the table says 0.0400 and 0.0199."
)
appears("the brink falls from 38.9% to 30.9%")
# Part 2.4: the variance of one log factor of the strategy, and two rows of letters
say(
    "the distance between the two logs of the 60% coin at 20%",
    ln(1.2) - ln(0.8),
    0.4055,
    5e-5,
)
say(
    "the variance of one log factor there",
    0.24 * (ln(1.2) - ln(0.8)) ** 2,
    0.0395,
    5e-5,
)
appears("$0.24 \\times (\\log 1.2 - \\log 0.8)^2 = 0.24 \\times 0.4055^2 = 0.0395$")
say(
    "sigma(0.1) on the 40% coin at odds of 3",
    math.sqrt(0.24) * (ln(1.2) - ln(0.9)),
    0.141,
    5e-4,
)
say("the strategy of Part 2.3 grows at", (mu(0.2, 0.6) + 0) / 2, 0.0101, 5e-5)
appears("is 0.0101, the $\\overline{\\mu}_{200}$ of Part 2.3, give or take 0.0099")

# --- the second pass: as the bets go on (Ravi, 2026-12-20) ------------------------------
# Every number below is worked out again from scipy's binomial, independently of nkit.js.


def share_ahead(f, o):
    """The share of wins above which g(h) = (1 + (o - 1)f)^h (1 - f)^(n - h) is above 1."""
    return -math.log1p(-f) / (math.log1p((o - 1) * f) - math.log1p(-f))


def share_mean(f, p, o):
    """The share of wins at or above which g(h) is at least the mean [1 + (po - 1)f]^n."""
    return (math.log1p((p * o - 1) * f) - math.log1p(-f)) / (
        math.log1p((o - 1) * f) - math.log1p(-f)
    )


def p_ahead(n, f, p, o):
    return float(binom.sf(math.floor(share_ahead(f, o) * n + 1e-9), n, p))


def p_at_mean(n, f, p, o):
    return float(binom.sf(math.ceil(share_mean(f, p, o) * n - 1e-9) - 1, n, p))


def first_past(rate, level):
    return math.floor(math.log(level) / rate) + 1


WORLD_GDP = 1.17e14

# 2.1: the mean of g(N_n) at odds o, by brute force against the binomial theorem
for n, f, pp, o in ((12, 0.1, 0.4, 3), (30, 0.2, 0.6, 2), (25, 0.04, 0.2, 6)):
    g = [(1 + (o - 1) * f) ** h * (1 - f) ** (n - h) for h in range(n + 1)]
    by_sum = sum(g[h] * binom.pmf(h, n, pp) for h in range(n + 1))
    holds(
        f"2.1: E[g(N_n)] = [1 + (po - 1)f]^n at n={n}, p={pp}, o={o}",
        math.isclose(by_sum, (1 + (pp * o - 1) * f) ** n, rel_tol=1e-9),
    )
say("2.1: growth rate, 40% coin at 10%", mu(0.1, 0.4, 3), 0.0097, 5e-5)
say("2.1: growth rate, 60% coin at 20%", mu(0.2, 0.6, 2), 0.0201, 5e-5)
say("2.1: the 40% coin's middle per bet", math.exp(mu(0.1, 0.4, 3)), 1.0098, 5e-5)
say("2.1: the 60% coin's middle per bet", math.exp(mu(0.2, 0.6, 2)), 1.0203, 5e-5)
for label, f, pp, o, c_q, d_q in (
    ("60% coin", 0.2, 0.6, 2, 0.550, 0.647),
    ("40% coin", 0.1, 0.4, 3, 0.366, 0.435),
):
    say(f"2.1: {label}, the share to end ahead", share_ahead(f, o), c_q, 5e-4)
    say(f"2.1: {label}, the share to reach the mean", share_mean(f, pp, o), d_q, 5e-4)
holds(
    "2.1: 1,000 times, 60% coin after 344 bets",
    first_past(mu(0.2, 0.6, 2), 1000) == 344,
)
holds(
    "2.1: 1,000 times, 40% coin after 712 bets",
    first_past(mu(0.1, 0.4, 3), 1000) == 712,
)
holds(
    "2.1: the world's GDP, 60% coin after 1,609",
    first_past(mu(0.2, 0.6, 2), WORLD_GDP) == 1609,
)
holds(
    "2.1: the world's GDP, 40% coin after 3,336",
    first_past(mu(0.1, 0.4, 3), WORLD_GDP) == 3336,
)
appears("after 344 bets on the 60% coin, and after 712 bets on the 40% coin")
appears("after 1,609 and after 3,336")
say("2.1: P(ahead) 40% coin at 10%, 100 bets", p_ahead(100, 0.1, 0.4, 3), 0.76, 0.005)
say(
    "2.1: P(ahead) 40% coin at 10%, 1,000 bets", p_ahead(1000, 0.1, 0.4, 3), 0.985, 5e-4
)
say("2.1: 1 - P(ahead), 10,000 bets", 1 - p_ahead(10000, 0.1, 0.4, 3), 2.2e-12, 5e-14)
for n, q_, tol in ((100, 0.24, 0.005), (1000, 0.011, 5e-4), (10000, 5.3e-13, 5e-15)):
    say(f"2.1: P(mean) 40% coin at 10%, {n:,} bets", p_at_mean(n, 0.1, 0.4, 3), q_, tol)
say("2.1: the share to end ahead, 40% coin at 20%", share_ahead(0.2, 3), 0.399, 5e-4)
for n, q_ in ((100, 0.54), (1000, 0.54), (10000, 0.60)):
    say(
        f"2.1: P(ahead) 40% coin at 20%, {n:,} bets", p_ahead(n, 0.2, 0.4, 3), q_, 0.005
    )
for n, f, pp, o, q_ in (
    (100, 0.1, 0.4, 3, 2.64),
    (100, 0.2, 0.6, 2, 7.49),
    (100, 0.2, 0.4, 3, 1.07),
    (1000, 0.2, 0.4, 3, 2.02),
    (100, 0.04, 0.2, 6, 1.46),
    (1000, 0.04, 0.2, 6, 45.0),
):
    say(
        f"2.1 lab: the middle, p={pp}, o={o}, f={f}, n={n:,}",
        math.exp(n * mu(f, pp, o)),
        q_,
        0.005,
    )
say(
    "2.1 lab: the middle, 40% coin, 10,000 bets, in 1e42",
    math.exp(10000 * mu(0.1, 0.4, 3) - 42 * math.log(10)),
    1.5,
    0.05,
)
say(
    "2.1 lab: the middle, 60% coin, 10,000 bets, in 1e87",
    math.exp(10000 * mu(0.2, 0.6, 2) - 87 * math.log(10)),
    2.8,
    0.05,
)
say("2.1 exercise 4: log(4/3)/log 2", math.log(4 / 3) / math.log(2), 0.415, 5e-4)
holds(
    "2.1 exercise 4: equals the share for p = 0.5, o = 3, f = 25%",
    math.isclose(share_ahead(0.25, 3), math.log(4 / 3) / math.log(2)),
)

# 2.2: below the brink, at it, past it, on the 60% coin
fc = K.critical_at_odds(0.6, 2.0) if hasattr(K, "critical_at_odds") else None
if fc is None:
    lo, hi = 0.2, 0.999
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mu(mid, 0.6) > 0 else (lo, mid)
    fc = (lo + hi) / 2
say("2.2: the brink of the 60% coin", fc, 0.389, 5e-4)
say("2.2: the brink over the best stake", fc / 0.2, 1.95, 0.005)
say("2.2: the mean factor at the brink", 1 + 0.2 * fc, 1.0779, 5e-5)
say("2.2: the share to end ahead at the brink", share_ahead(fc, 2), 0.600, 5e-4)
say("2.2: the share to end ahead at 40%", share_ahead(0.4, 2), 0.603, 5e-4)
say("2.2: the share to end ahead at 20%", share_ahead(0.2, 2), 0.550, 5e-4)
say("2.2: P(ahead) at 20%, 100 bets", p_ahead(100, 0.2, 0.6, 2), 0.82, 0.005)
for n, q_, tol in ((100, 0.46, 0.005), (1000, 0.49, 0.005), (10000, 0.50, 0.005)):
    say(
        f"2.2: P(N_n > 0.6 n), {n:,} bets",
        float(binom.sf(math.floor(0.6 * n), n, 0.6)),
        q_,
        tol,
    )
for n, q_ in ((100, 0.46), (1000, 0.44), (10000, 0.28)):
    say(f"2.2: P(ahead) at 40%, {n:,} bets", p_ahead(n, 0.4, 0.6, 2), q_, 0.005)
say("2.2 lab: gain at 40%", 0.2 * 0.4, 0.0800, 5e-5)
say("2.2 lab: drag at 40%", 0.2 * 0.4 - mu(0.4, 0.6), 0.0824, 5e-5)
say("2.2 lab: growth at 40%", mu(0.4, 0.6), -0.0024, 5e-5)
say("2.2 lab: the middle at 40%, 100 bets", math.exp(100 * mu(0.4, 0.6)), 0.783, 5e-4)
say(
    "2.2 lab: the middle at 40%, 10,000 bets, in 1e-11",
    math.exp(10000 * mu(0.4, 0.6) + 11 * math.log(10)),
    2.4,
    0.05,
)
say("2.2 lab: drag at 20%", 0.2 * 0.2 - mu(0.2, 0.6), 0.0199, 5e-5)
say("2.2 lab: growth at 38%", mu(0.38, 0.6), 0.0020, 5e-5)
say("2.2 lab: growth at 39%", mu(0.39, 0.6), -0.0001, 5e-5)
say(
    "2.2 lab: the middle at 38%, 10,000 bets, in 1e8",
    math.exp(10000 * mu(0.38, 0.6) - 8 * math.log(10)),
    6.9,
    0.05,
)
say(
    "2.2 lab: the middle at 39%, 10,000 bets",
    math.exp(10000 * mu(0.39, 0.6)),
    0.256,
    5e-4,
)
lo, hi = 0.1, 0.999
for _ in range(200):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if mu(mid, 0.4, 3) > 0 else (lo, mid)
say(
    "2.2 lab: the 40% coin's brink over its best stake",
    (lo + hi) / 2 / 0.1,
    2.04,
    0.005,
)
say("2.2 lab: growth, 40% coin at 20%", mu(0.2, 0.4, 3), 0.0007, 5e-5)
say(
    "2.2 lab: the middle, 40% coin at 20%, 10,000 bets",
    math.exp(10000 * mu(0.2, 0.4, 3)),
    1127,
    0.5,
)
say(
    "2.2 exercise 4: the middle at the brink of p = 0.5, o = 3",
    2**500 * 0.5**500,
    1,
    1e-12,
)

# 2.3: two coins in turn, by brute force over the heads of each coin


def two_ahead(n, p1, f1, p2, f2):
    m1, m2 = (n + 1) // 2, n // 2
    a = np.arange(m1 + 1)[:, None]
    b = np.arange(m2 + 1)[None, :]
    log_z = (
        a * math.log1p(f1)
        + (m1 - a) * math.log1p(-f1)
        + b * math.log1p(f2)
        + (m2 - b) * math.log1p(-f2)
    )
    chance = np.outer(
        binom.pmf(np.arange(m1 + 1), m1, p1), binom.pmf(np.arange(m2 + 1), m2, p2)
    )
    return float(chance[log_z > 1e-12].sum())


say("2.3: E[N_200]", 100 * 0.6 + 100 * 0.45, 105, 1e-9)
say("2.3: Var[N_200]", 100 * 0.24 + 100 * 0.45 * 0.55, 48.75, 1e-9)
say("2.3: a binomial's variance with that mean", 200 * 0.525 * 0.475, 49.875, 1e-9)
say("2.3: the share to end ahead at 5%", share_ahead(0.05, 2), 0.5125, 5e-5)
for n, q_, tol in ((200, 0.64, 0.005), (1000, 0.79, 0.005), (10000, 0.9941, 5e-5)):
    say(
        f"2.3: P(ahead), 5% on both, {n:,} tosses",
        two_ahead(n, 0.6, 0.05, 0.45, 0.05),
        q_,
        tol,
    )
for n, q_, tol in ((200, 0.22, 0.005), (1000, 0.051, 5e-4), (10000, 1.4e-7, 5e-9)):
    say(
        f"2.3: P(ahead), 20% on both, {n:,} tosses",
        two_ahead(n, 0.6, 0.2, 0.45, 0.2),
        q_,
        tol,
    )
say(
    "2.3: P(ahead), 20% and nothing, 200 tosses",
    two_ahead(200, 0.6, 0.2, 0.45, 0.0),
    0.82,
    0.005,
)
say(
    "2.3: 1 - P(ahead), 20% and nothing, 10,000",
    1 - two_ahead(10000, 0.6, 0.2, 0.45, 0.0),
    5.0e-13,
    5e-14,
)
for n, q_ in ((200, 0.53), (10000, 0.71)):
    say(
        f"2.3: P(ahead), 20% and 45% on a 60% coin, {n:,}",
        two_ahead(n, 0.6, 0.2, 0.6, 0.45),
        q_,
        0.005,
    )
say("2.3: the mean factor of a pair, 20% on both", 1.04 * 0.98, 1.0192, 1e-9)
say("2.3 lab: the mean after 200, 20% on both", (1.04 * 0.98) ** 100, 6.70, 0.005)
for label, rate, q_ in (
    ("20% and nothing", (mu(0.2, 0.6) + 0) / 2, 0.01007),
    ("5% on both", (mu(0.05, 0.6) + mu(0.05, 0.45)) / 2, 0.00125),
    ("20% on both", (mu(0.2, 0.6) + mu(0.2, 0.45)) / 2, -0.01027),
    ("20% and 45%", (mu(0.2, 0.6) + mu(0.45, 0.6)) / 2, 0.00197),
):
    say(f"2.3: the growth rate of {label}", rate, q_, 5e-6)
say("2.3 lab: 45% on the 60% coin", mu(0.45, 0.6), -0.01620, 5e-6)
say(
    "2.3 lab: the middle, 20% and 45%... 20% and nothing at 10,000, in 1e43",
    math.exp(5000 * mu(0.2, 0.6) - 43 * math.log(10)),
    5.3,
    0.05,
)
say(
    "2.3 lab: the middle, 5% on both, 200",
    math.exp(100 * (mu(0.05, 0.6) + mu(0.05, 0.45))),
    1.28,
    0.005,
)
say(
    "2.3 lab: the middle, 5% on both, 10,000",
    math.exp(5000 * (mu(0.05, 0.6) + mu(0.05, 0.45))),
    269740,
    5,
)
say(
    "2.3 lab: the middle, 20% on both, 200",
    math.exp(100 * (mu(0.2, 0.6) + mu(0.2, 0.45))),
    0.128,
    5e-4,
)

# 2.4: the new bullet
say(
    "2.4: sigma of the 40% coin at 10%",
    math.sqrt(0.24) * (math.log(1.2) - math.log(0.9)),
    0.141,
    5e-4,
)
say(
    "2.4: SD of the average step after 100",
    math.sqrt(0.24) * (math.log(1.2) - math.log(0.9)) / 10,
    0.014,
    5e-4,
)
say(
    "2.4: SD of the average step after 10,000",
    math.sqrt(0.24) * (math.log(1.2) - math.log(0.9)) / 100,
    0.0014,
    5e-5,
)
appears("Five things worth knowing about this table")

# --- the notation pass (Ravi, 2026-12-21) -----------------------------------------------
# Functions are written in full, the cut is gamma, and no old form is left on a Part 2 page.
c = Checker(*PAGES)
sigma_40 = math.sqrt(0.24) * (ln(1.2) - ln(0.9))
c.prose(r"$c(0.2; 2) = <>$", share_ahead(0.2, 2))
c.prose(r"$c(0.1; 3) = <>$", share_ahead(0.1, 3))
c.prose(r"$d(0.2; 0.6, 2) = <>$", share_mean(0.2, 0.6, 2))
c.prose(r"$d(0.1; 0.4, 3) = <>$", share_mean(0.1, 0.4, 3))
c.prose(r"$f^*(0.4, 3) = 0.2/2 = <>$", (0.4 * 3 - 1) / (3 - 1))
# the factors that a page writes for z_n at a stake and odds
for f, o, win, loss in ((0.1, 3, "1.2", "0.9"),):
    c.holds(
        f"z_n(h; {f}, {o}): a win is {win}", math.isclose(1 + (o - 1) * f, float(win))
    )
    c.holds(f"z_n(h; {f}, {o}): a loss is {loss}", math.isclose(1 - f, float(loss)))
    c.prose(rf"$z_n(h; {f}, {o}) = {win}^h \times {loss}^{{n - h}}$")
# the shares c(f; o) and d(f; p, o): c is the same for every coin, d moves with the coin
c.holds(
    "c(f; o) does not depend on p, d(f; p, o) does",
    share_mean(0.1, 0.4, 3) != share_mean(0.1, 0.5, 3),
)
# at the brink c(f_c; o) = p: the share of wins that you need is the coin's own
lo, hi = 0.2, 0.999
for _ in range(80):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if mu(mid, 0.6) > 0 else (lo, mid)
c.holds("c(f_c; 2) = p = 0.6 at the brink", abs(share_ahead(lo, 2) - 0.6) < 1e-9)
for snippet in (
    r"$$ \mu(f; p, o) = p \log\bigl(1 + (o - 1) f\bigr) + q \log(1 - f) . $$",
    r"$\mu(f; p, 2)$ is the $\mu(f; p)$ of Part 1.2",
    r"f^*(p, o) = \frac{po - 1}{o - 1}",
    r"Z_n = \frac{S_n}{S_0} = z_n(N_n; f, o)",
    r"z_n(np; f, o) = e^{n\mu(f; p, o)}",
    r"\mu_k = \mu(f_k; p_k, o_k) = p_k",
    r"f_k^* = f^*(p_k, o_k) = \frac{p_k o_k - 1}{o_k - 1}",
    r"A cut divides your odds by $1 + \gamma$.",
    "**Who decides what.** You decide the stake $f$. The bet gives the chance $p$ and the odds $o$.",
    "**Who decides what.** You decide the stake $f$, the bet gives $p$ and $o$",
    r"**Who decides what.** You decide the stakes $f_1, f_2, \dots$",
    "(../favorable-games-stake-your-edge/#stake-not-coin)",
    "(../favorable-games-wealthy-friend/#general-case)",
):
    c.prose(snippet)
# no page of Part 2 keeps an old form
for old in (
    r"\\mu\(f\)",
    r"\\sigma\(f\)",
    r"g\(N_n\)",
    r"(?<![a-z_])g\(h\)",
    r"(?<![a-z_])g\(np\)",
    r"\\mu\(0\.\d+\)",
    r"\\sigma\(0\.\d+\)",
    r"\\mu\(x\)",
    r"\\mu\(2f\^\*\)",
    r"\$1 \+ c\$",
    r"we write it \$c\$",
    r"cut of \$c\$",
    r"The friend's cut, c\"",
):
    c.holds(f"no Part 2 page writes {old}", not re.search(old, c.raw))
# the letters column of every tbl-n with one holds symbols only
for slug in PAGES[:2]:
    for row in Checker(slug).table("tbl-n"):
        c.holds(
            f"{slug} tbl-n letters column has no decimals: {row[1][:40]}",
            not re.search(r"\d\.\d", row[1]),
        )
# --- the lighter pass (Ravi, 2026-12-24): the passages that Part 2 gained ------------------
# 2.1: what one win pays for
c.prose("After a win and a loss you hold $1.2 \\times 0.9 = <>$ times", 1.2 * 0.9)
c.prose(
    "a win and two losses you hold $1.2 \\times 0.9 \\times 0.9 = <>$", 1.2 * 0.9**2
)
c.prose("A win adds $\\log 1.2 = <>$ to the log of your money", ln(1.2))
c.prose("a loss takes away $-\\log 0.9 = <>$", -ln(0.9))
c.prose("a win pays for $0.1823/0.1054 = <>$ losses", 0.1823 / 0.1054)
c.holds("... and so do the exact logs", round(ln(1.2) / -ln(0.9), 2) == 1.73)
c.prose(
    "You need one win in every <> bets, and that is a share of <>",
    1 + ln(1.2) / -ln(0.9),
    share_ahead(0.1, 3),
)
c.holds("... as printed: 1/2.73 = 36.6%", round(100 / 2.73, 1) == 36.6)
c.holds(
    "37 wins in a hundred are enough, and 36 are not",
    1.2**37 * 0.9**63 > 1 > 1.2**36 * 0.9**64,
)
c.prose("## You lose six bets in ten, and 37 wins in a hundred are enough")
c.prose(
    "After 100 bets it is <>, and after 1,000 bets it is <>.",
    p_ahead(100, 0.1, 0.4, 3),
    p_ahead(1000, 0.1, 0.4, 3),
)
c.prose(
    "you need <> wins, and the coin gives you hardly more than that. So after 100 bets your chance of being ahead is only <>",
    share_ahead(0.2, 3),
    p_ahead(100, 0.2, 0.4, 3),
)
c.holds(
    "the larger the stake, the more often you have to win, on every bet",
    all(
        np.all(np.diff([share_ahead(f, o) for f in np.linspace(0.01, 0.99, 200)]) > 0)
        for o in (1.1, 4 / 3, 2, 3, 6, 20)
    ),
)
c.prose(
    "so one win pays for $0.4055/0.2877 = <>$ losses. You need one win in every <> bets, which is a share of <>",
    ln(1.5) / -ln(0.75),
    1 + ln(1.5) / -ln(0.75),
    share_ahead(0.25, 3),
)
c.holds(
    "... as printed", round(0.4055 / 0.2877, 2) == 1.41 and round(100 / 2.41, 1) == 41.5
)
c.prose(
    "There one win pays for <> losses, and you have to win <> of the time",
    ln(1.5) / -ln(0.75),
    share_ahead(0.25, 3),
)
# 2.2: at the brink, below it and past it
for n in (100, 10000):
    c.holds(
        f"at the brink the middle stays at 1 after {n}", abs(n * mu(fc, 0.6)) < 1e-6
    )
c.holds(
    "the chance of ending ahead: to 1 below the brink, to 0 past it",
    p_ahead(10**6, 0.35, 0.6, 2) > 0.999 and p_ahead(10**6, 0.43, 0.6, 2) < 1e-3,
)
# 2.2: half of the best stake
c.prose(
    "On the 60% coin the gain is cut in half, from <> to <>. But the drag falls to a quarter, from <> to <>. So the growth rate only falls from <> to <>.",
    0.04,
    0.02,
    0.04 - mu(0.2, 0.6),
    0.02 - mu(0.1, 0.6),
    mu(0.2, 0.6),
    mu(0.1, 0.6),
)
halves = [mu(best(p, o) / 2, p, o) / mu(best(p, o), p, o) for p, o in small]
c.holds(
    f"edge and best stake both under 5%: half grows three quarters as fast ({min(halves):.3f} to {max(halves):.3f})",
    0.74 < min(halves) and max(halves) < 0.76,
)
c.holds(
    "... and on both coins of the page",
    all(
        abs(mu(best(p, o) / 2, p, o) / mu(best(p, o), p, o) - 0.75) < 0.01
        for p, o in ((0.6, 2), (0.4, 3))
    ),
)
c.prose(
    "at odds of 4/3 grows only <> times as fast at half of its best stake",
    mu(0.3, 0.9, 4 / 3) / mu(0.6, 0.9, 4 / 3),
)
c.holds(
    "a coin of 55%: its edge and its best stake are 10%",
    abs(best(0.55, 2) - 0.1) < 1e-12,
)
c.holds("... and at 20% its growth is gone", -0.0002 < mu(0.2, 0.55) < 0)
c.prose(
    "On our coin that means about <> heads and <> heads, where you believed in 60%",
    share_ahead(0.2, 2),
    share_ahead(0.1, 2),
    about=True,
)
c.holds(
    "half of the edge, and a quarter of it, for small bets at any odds",
    all(
        abs(crit((1 + e / 2) / o, o) / best((1 + e) / o, o) - 1) < 0.03
        and abs(crit((1 + e / 4) / o, o) / (best((1 + e) / o, o) / 2) - 1) < 0.03
        for o in (2, 3, 6)
        for e in (0.02, 0.05)
    ),
)
# 2.2: the cut
odds5 = 2 / 1.05
c.prose(
    "A dollar now brings back $0.6 \\times 1.905 = <>$ dollars on average, so your edge drops from 20 cents to <>.",
    0.6 * odds5,
    100 * (0.6 * odds5 - 1),
    about=True,
)
c.prose(
    "The best stake falls from <> to <>, and the brink falls from <> to <>.",
    0.2,
    best(0.6, odds5),
    crit(0.6, 2),
    crit(0.6, odds5),
)
c.prose(
    "the growth rate falls from <> to <>.",
    mu(0.2, 0.6),
    mu(best(0.6, odds5), 0.6, odds5),
)
c.prose(
    "That took the gambler in the middle about $0.693/0.0201 = <>$ tosses, and now it takes about <>.",
    ln(2) / mu(0.2, 0.6),
    ln(2) / mu(best(0.6, odds5), 0.6, odds5),
    about=True,
)
c.holds(
    "... from the printed rates",
    round(ln(2) / 0.0201) == 34 and round(ln(2) / 0.0114) == 61,
)
c.holds(
    "the growth suffers most: it falls by a larger share than the edge, the stake and the brink",
    mu(best(0.6, odds5), 0.6, odds5) / mu(0.2, 0.6)
    < min(
        (0.6 * odds5 - 1) / 0.2, best(0.6, odds5) / 0.2, crit(0.6, odds5) / crit(0.6, 2)
    ),
)
# 2.2: the exercise at half of the best stake
c.prose(
    "the gain is $0.5 \\times 0.125 = <>$ and the growth rate is $0.5 \\log 1.25 + 0.5 \\log 0.875 = <> - <> = <>$.",
    0.0625,
    0.5 * ln(1.25),
    -0.5 * ln(0.875),
    mu(0.125, 0.5, 3),
)
c.prose(
    "So the drag is <>, about a quarter of what it was, and the money grows $0.0448/0.0589 = <>$ times as fast",
    0.0625 - mu(0.125, 0.5, 3),
    0.0448 / 0.0589,
)
c.holds(
    "... about a quarter",
    0.23 < (0.0625 - mu(0.125, 0.5, 3)) / (0.125 - mu(0.25, 0.5, 3)) < 0.28,
)
# 2.3: toss 7 in the open text
c.prose("$\\mu_7 = 0.4 \\log 1.2 + 0.6 \\log 0.9 = <>$", mu(0.1, 0.4, 3))
c.holds(
    "the sign of the average decides the long run",
    two_ahead(10000, 0.6, 0.2, 0.45, 0.0) > 0.99
    and two_ahead(10000, 0.6, 0.05, 0.45, 0.05) > 0.99
    and two_ahead(10000, 0.6, 0.2, 0.45, 0.2) < 0.01,
)
# the fresh reader's points (notes/reviews-2026-12-24/parts-2-3.md)
c.prose("Doubling your money adds $\\log 2 = <>$ to its log.", ln(2))
c.prose(
    "(The break-even chance of <> is enough only for a tiny stake. The swings of a 10% stake cost you the other <> points.)",
    1 / 3,
    100 * (ln(1 / 0.9) / ln(1.2 / 0.9) - 1 / 3),
)
c.holds(
    "... a stake of 1% needs hardly more than that",
    ln(1 / 0.99) / ln(1.02 / 0.99) < 0.337,
)
# the lab of 2.2, step 2: how high the sheet stands over the surface, on the lab's map
ratio = [
    (best(p / 100, o / 20), crit(p / 100, o / 20))
    for p in range(5, 96)
    for o in range(21, 101)
    if p / 100 * o / 20 - 1 > 0.01
]
c.holds(
    "where the surface is low, the sheet stands about twice as high",
    all(1.8 < b / f < 2.2 for f, b in ratio if f < 0.3)
    and sum(f < 0.3 for f, b in ratio) > 800,
)
c.holds(
    "... and where it is high there is no room for that",
    all(b / f < 1.65 for f, b in ratio if f > 0.6) and all(b < 1 for f, b in ratio),
)
rows.extend(c.results)
print(f"notation pass and lighter pass: {sum(c.results)}/{len(c.results)}")

print(f"\n{sum(rows)}/{len(rows)} checks passed")
raise SystemExit(0 if all(rows) else 1)
