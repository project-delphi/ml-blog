"""Recompute the numbers that "Where the Cut Hides" writes by hand.

.venv-favorable-games/bin/python series/favorable-games/checks/the_cut_prose.py [-v]

The post prints the numbers about real odds itself, from cache/betting-*.json and
cache/options-spread.json. Here are the invented examples, and a test for every comparison
that the prose makes about the real numbers.
"""

import json
import math
from math import log, sqrt

from favgames.paths import CACHE
from prosecheck import Checker

c = Checker("kelly-where-the-cut-hides")


def best(p, o):
    return (p * o - 1) / (o - 1)


def growth(f, p, o):
    return p * log(1 + (o - 1) * f) + (1 - p) * log(1 - f)


# --- the coin with the fee -----------------------------------------------------------------
c.prose("comes back as $0.5 \\times 19 = <>$ dollars", 0.5 * 19)
c.prose("the Market's chance of heads is $1/1.9 = <>$", 1 / 1.9)
c.prose("Together they are <>.", 2 / 1.9)
c.prose("The extra <> is one way to measure the cut", 2 / 1.9 - 1)
c.prose("Here that is $1/1.053$, or <> cents.", 100 / (2 / 1.9), about=True)
c.prose("A book of 1.40 is a cut of <>, and not of 40%", 1 - 1 / 1.40, about=True)

# --- the four places -----------------------------------------------------------------------
c.prose("brings back $0.825/0.2 = <>$ dollars", 0.825 / 0.2)
c.prose("and that is $1/0.825 = <>$", 1 / 0.825)
c.holds(
    "in a pool the cut is the club's share", abs(1 - 1 / (1 / 0.825) - 0.175) < 1e-12
)
c.holds("odds of 2 become 1.95 at a commission of 5%", abs(1 + 0.95 * 1 - 1.95) < 1e-12)
c.holds(
    "at 1.1 you pay half a cent, at 20 you pay 95 cents",
    abs(0.05 * 0.1 - 0.005) < 1e-12 and abs(0.05 * 19 - 0.95) < 1e-12,
)
c.prose(
    "that is <> cents at odds of 1.1, and <> cents at odds of 20",
    5 * (1 - 1 / 1.1),
    5 * (1 - 1 / 20),
)
c.holds(
    "a longshot pays ten times as much as a strong favourite",
    9.5 < (1 - 1 / 20) / (1 - 1 / 1.1) < 11,
)

# --- the growth table ----------------------------------------------------------------------
c.prose("Here the book is $2/1.91 = <>$, and the cut is <>.", 2 / 1.91, 1 - 1.91 / 2)
rows = c.table("tbl-growth")
for row, o in zip(rows, (2.0, 1.91), strict=True):
    f = best(0.55, o)
    c.cell(f"tbl-growth {row[0]}: a dollar brings back", 0.55 * o, row[2])
    eq = (
        row[3]
        .strip("$")
        .replace("\\dfrac{", "(")
        .replace("}{", ")/(")
        .replace("}", ")")
        .replace("\\%", "%")
    )
    left, right = eq.split("=")
    c.cell(f"tbl-growth {row[0]}: the stake as printed", eval(left), right.strip())  # noqa: S307
    c.cell(f"tbl-growth {row[0]}: the best stake", f, right.strip())
    c.cell(f"tbl-growth {row[0]}: the growth rate", growth(f, 0.55, o), row[4])
c.cell("tbl-growth: the cut", 1 - 1.91 / 2, rows[1][0].split()[-1])
lost = 1 - growth(best(0.55, 1.91), 0.55, 1.91) / growth(0.1, 0.55, 2)
c.prose("It takes away <> of the growth", lost, about=True)
c.holds(
    "half the stake on half the edge earns about a quarter",
    0.2 < 1 - lost < 0.3 and 0.5 < best(0.55, 1.91) / 0.1 < 0.6,
)
c.prose("you need more than $1/1.91 = <>$ before you bet at all", 1 / 1.91)

# --- try it yourself -----------------------------------------------------------------------
book = 1 / 1.8 + 1 / 2.1
c.prose(
    "$1/1.80 + 1/2.10 = <> + <> = <>$. The cut is $1 - 1/1.032 = <>$",
    1 / 1.8,
    1 / 2.1,
    book,
    1 - 1 / book,
)
c.prose("gets $0.80/0.25 = <>$", 0.8 / 0.25)
c.prose("$1 + 0.95 \\times 4 = <>$", 1 + 0.95 * 4)
c.prose(
    "$(0.54 \\times 1.91 - 1)/0.91 = <>/0.91 = <>$. At 2: $(0.54 \\times 2 - 1)/1 = <>$",
    0.54 * 1.91 - 1,
    best(0.54, 1.91),
    best(0.54, 2),
)
c.holds("the cut more than halves the stake", best(0.54, 1.91) < best(0.54, 2) / 2)

# --- the random variables ------------------------------------------------------------------
rv = c.table("tbl-rv")
root = sqrt(0.55 * 0.45)
c.prose("$\\sqrt{pq}$ is $\\sqrt{0.55 \\times 0.45} = <>$", root)
for p_, o_ in ((0.55, 2.0), (0.55, 1.91), (0.3, 4.0), (0.7, 1.6)):
    f_, q_ = best(p_, o_), 1 - p_
    direct = p_ * math.log(1 + (o_ - 1) * f_) + q_ * math.log(1 - f_)
    c.holds(
        f"p = {p_}, o = {o_}: the best stake makes the factors po and qo/(o - 1)",
        math.isclose(1 + (o_ - 1) * f_, p_ * o_)
        and math.isclose(1 - f_, q_ * o_ / (o_ - 1)),
    )
    c.holds(
        f"p = {p_}, o = {o_}: the growth rate is p log(po) + q log(qo/(o - 1))",
        math.isclose(
            direct, p_ * math.log(p_ * o_) + q_ * math.log(q_ * o_ / (o_ - 1))
        ),
    )
    spread = math.sqrt(p_ * q_) * (math.log(1 + (o_ - 1) * f_) - math.log(1 - f_))
    c.holds(
        f"p = {p_}, o = {o_}: the SD of the log factor is sqrt(pq) log(p(o - 1)/q)",
        math.isclose(spread, math.sqrt(p_ * q_) * math.log(p_ * (o_ - 1) / q_)),
    )
for p_, o_ in ((0.55, 2.0), (0.55, 1.91), (0.52, 2.0)):
    f_, q_ = best(p_, o_), 1 - p_
    direct = p_ * math.log(p_ * o_) + q_ * math.log(q_ * o_ / (o_ - 1))
    c.holds(
        f"p = {p_}, o = {o_}: for a small edge the growth rate is close to half the stake times the edge",
        abs(0.5 * f_ * (p_ * o_ - 1) / direct - 1) < 0.02,
    )


def pair(cell):
    """The two illustrations under a formula: "$po$ <br> 1.10 and 1.05"."""
    first, second = cell.split("<br>")[-1].split(" and ")
    return first.strip(), second.strip()


c.holds("tbl-rv has one row for the dollar and one for the log factor", len(rv) == 2)
c.holds(
    "tbl-rv gives the general case first: P(D = o) = p, and the best stake in letters",
    "P(D = o) = p" in rv[0][1] and "f^*(p, o) = (po - 1)/(o - 1)" in rv[1][0],
)
stats = []
for k, o in enumerate((2.0, 1.91)):
    c.cell(f"tbl-rv dollar at {o}: mean", 0.55 * o, pair(rv[0][2])[k])
    c.cell(f"tbl-rv dollar at {o}: variance", (o * root) ** 2, pair(rv[0][3])[k])
    c.cell(f"tbl-rv dollar at {o}: SD", o * root, pair(rv[0][4])[k])
    f = best(0.55, o)
    up, down = log(1 + (o - 1) * f), log(1 - f)
    c.holds(
        f"tbl-rv log factor at {o}: the two values",
        f"+{up:.4f}" in rv[1][1] and f"-{-down:.4f}" in rv[1][1],
    )
    c.cell(f"tbl-rv log factor at {o}: mean", growth(f, 0.55, o), pair(rv[1][2])[k])
    c.cell(
        f"tbl-rv log factor at {o}: variance",
        ((up - down) * root) ** 2,
        pair(rv[1][3])[k],
    )
    c.cell(f"tbl-rv log factor at {o}: SD", (up - down) * root, pair(rv[1][4])[k])
    stats.append((growth(f, 0.55, o), (up - down) * root))
c.prose(
    "falls by <>, and its standard deviation by <>",
    1 - stats[1][0] / stats[0][0],
    1 - stats[1][1] / stats[0][1],
    about=True,
)
c.holds(
    "level after about 400 and about 1,400 tosses",
    380 < (stats[0][1] / stats[0][0]) ** 2 < 420
    and 1300 < (stats[1][1] / stats[1][0]) ** 2 < 1500,
)
c.holds(
    "three and a half times as long",
    3.2 < (stats[1][1] / stats[1][0]) ** 2 / (stats[0][1] / stats[0][0]) ** 2 < 3.8,
)

# --- the comparisons about real odds -------------------------------------------------------
hk, tn, gf = (
    json.loads((CACHE / f"betting-{n}.json").read_text())
    for n in ("hk", "tennis", "golf")
)
op = json.loads((CACHE / "options-spread.json").read_text())["rows"]
c.holds("the pool's book is a little more than 1.212", 1.212 < hk["book_median"] < 1.25)
c.holds(
    "the pool's book is steadier than golf's",
    hk["book_high"] - hk["book_low"] < 0.05 < gf["book_high"] - gf["book_low"],
)
c.holds(
    "books in rising order: Pinnacle, Bet365, the pool, golf",
    tn["book_median"]["pinnacle"]
    < tn["book_median"]["bet365"]
    < hk["book_median"]
    < gf["book_median"],
)
bands = hk["by_chance"]
c.holds(
    "the longest shots in Hong Kong bring back the least and win less than the odds say",
    bands[0]["back_per_dollar"] == min(b["back_per_dollar"] for b in bands)
    and bands[0]["won"] < bands[0]["said"],
)
for years in ("2010 to 2012", "2023 to 2025"):
    month = [r for r in op if r["years"] == years and r["runs_for"] == "a month"]
    c.holds(
        f"options {years}: the least likely have the widest gap",
        month[0]["gap_share_of_price"] == max(r["gap_share_of_price"] for r in month),
    )
    c.holds(
        f"options {years}: a cheap option has a small gap in cents",
        month[0]["gap_dollars"] == min(r["gap_dollars"] for r in month),
    )
last = gf["by_odds"][-1]
c.holds(
    "more than half of the golfers start at 251 or more; the odds promise more winners than there were",
    last["players"] > gf["players"] / 2
    and last["proportional_said"] > last["wins"] == 1,
)
c.holds(
    "golf: a dollar brings back less, band by band, from 11 upwards",
    all(
        a["back_per_dollar"] > b["back_per_dollar"]
        for a, b in zip(gf["by_odds"][1:], gf["by_odds"][2:], strict=False)
    ),
)
d = tn["devig_mean_log_chance"]
c.holds(
    "tennis: the three ways are within 0.001",
    max(d[f"pinnacle_{k}"] for k in ("proportional", "power", "shin"))
    - min(d[f"pinnacle_{k}"] for k in ("proportional", "power", "shin"))
    < 0.001,
)
g = gf["mean_log_chance"]
c.holds(
    "golf: Shin's method is best, then the power, then in proportion",
    g["shin"] > g["power"] > g["proportional"],
)
h = {k: v["mean_log_chance"] for k, v in hk["devig"].items()}
c.holds(
    "the pool: the power wins by a hair and Shin's method is last",
    h["power"] > h["proportional"] > h["shin"]
    and h["power"] - h["proportional"] < 0.001,
)
c.holds("golf has 43 tournaments", gf["events"] == 43)
c.holds(
    "the footnote's delta band exists",
    any(r["delta_from"] == 0.3 and r["delta_to"] == 0.7 for r in op),
)

c.finish()
