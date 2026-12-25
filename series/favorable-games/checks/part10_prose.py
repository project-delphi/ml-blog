"""Recompute the numbers that Part 10 writes by hand.

.venv-favorable-games/bin/python series/favorable-games/checks/part10_prose.py [-v]

The bets come from cache/leaps-bets.csv (one row for each option) and the years from
cache/sp500-days.csv.gz. The dollar prices of single options, the splits of the test and the
prices of January 2013 come from cache/leaps.json, which favgames.runs.leaps_years writes.
The numbers under the lab of Part 10.2 are checked by widgets/check_part10.mjs.
"""

import json
import math
import re
from types import SimpleNamespace

import numpy as np
import pandas as pd
from favgames import leaps as L
from favgames import sp500 as S
from favgames.paths import CACHE
from prosecheck import REPO, Checker, num

np.seterr(divide="ignore")
PAGES = (
    "favorable-games-spy-leaps",
    "favorable-games-the-ceiling",
    "favorable-games-hidden-loan",
    "favorable-games-how-wild",
    "favorable-games-several-bets",
    "favorable-games-worth-its-price",
    "favorable-games-options-test",
    "favorable-games-press-play-10",
)
c = Checker(*PAGES)
found = json.loads((CACHE / "leaps.json").read_text())
days = S.load()
january = L.load_bets().set_index("year")
deals = {int(y): SimpleNamespace(**d) for y, d in found["dollars"].items()}
option, stocks, savings = january.option, january.stocks, january.savings


def header(label):
    """The first line of a pipe table, which Checker.table leaves out."""
    lines = c.raw.splitlines()
    i = next(i for i, line in enumerate(lines) if f"{{#{label}}}" in line)
    while not lines[i].startswith("|"):
        i -= 1
    while lines[i - 1].startswith("|"):
        i -= 1
    return [cell.strip() for cell in lines[i].strip("|").split("|")]


# --- the two deals at the beginning ----------------------------------------------------------------
lucky, unlucky = deals[2013], deals[2008]
for year, deal in deals.items():
    pays = max(deal.final - deal.strike, 0)
    c.holds(
        f"{year}: the file agrees with the deal",
        abs(pays / deal.ask - option[year]) < 2e-3 * max(option[year], 1),
    )
c.holds(
    "both first days are January 2",
    january.day[2013] == "2013-01-02" and january.day[2008] == "2008-01-02",
)
c.prose(
    "one piece of our stock fund from [Part 9.1](../favorable-games-sp500/) costs <>.",
    lucky.spot,
)
c.prose(
    r"You pay <> for a right: on the last day of the year you may buy one piece for <>,",
    lucky.ask,
    lucky.strike,
)
c.prose("On December 31 a piece costs <>.", lucky.final)
c.prose("You buy it for <>, sell it at once for <>,", lucky.strike, lucky.final)
c.prose("keep the difference of <>.", lucky.final - lucky.strike)
c.prose("Your <> have become more than four times as much.", lucky.ask)
c.holds("more than four times", 4 < option[2013] < 4.5)
c.prose(
    "they paid <> for the right to buy a piece for <>.", unlucky.ask, unlucky.strike
)
c.prose("On the last day of that year a piece cost <>.", unlucky.final)
c.prose("and the <> were gone.", unlucky.ask)
c.prose(
    "a dollar in the January option became <> on average, and that five of the <> options paid nothing.",
    option.mean(),
    len(january),
)
c.holds("five of them", (option == 0).sum() == 5)
c.holds("everything in options: broke after the first year", option[2008] == 0)

# --- what an option pays --------------------------------------------------------------------------
PRICE = 8
ends = [num(x) for x in header("tbl-payoff")[1:]]
pays, in_stocks, in_options = c.table("tbl-payoff")
for k, end in enumerate(ends, 1):
    payoff = max(end - 100, 0)
    c.cell(f"tbl-payoff {end}: the option pays", payoff, pays[k])
    c.cell(f"tbl-payoff {end}: stocks", end / 100, in_stocks[k])
    c.cell(f"tbl-payoff {end}: options", payoff / PRICE, in_options[k])
c.holds("$8 is the mean cost for a fund of $100", round(100 * january.cost.mean()) == 8)
c.prose("That was also the average price of our <> options.", len(january))
c.prose("So if the fund ends at <>, your profit is $16 - 8 = <>$ dollars.", 116, 16 - 8)
c.prose("If the option pays <>, your eighth brings <>.", 16, 16 / 8)
c.prose(r"The fund has to rise by <> before you have your money back.", PRICE / 100)

# --- the 18 Januaries -------------------------------------------------------------------------------
lost = list(option.index[option == 0])
c.prose("In <>, <>, <>, <> and <> the dollar was lost.", *lost)
moves = pd.Series({y: d.final / d.spot - 1 for y, d in deals.items()})
c.prose("In both years the fund ended only about <> below its price", 0.01)
c.holds(
    "2011 and 2015: about 1% below",
    all(-0.015 < moves[y] < -0.005 for y in (2011, 2015)),
)
won = option[option > 0]
c.prose("The other <> dollars all became more than a dollar.", len(won))
c.holds("all of them more than a dollar", won.min() > 1)
c.prose("The best one, from <>, became <>.", option.idxmax(), option.max())
c.prose("The average of all <> is <>.", len(option), option.mean())
c.prose(
    "a dollar in stocks became <> on average, and a dollar in the savings account <>.",
    stocks.mean(),
    savings.mean(),
)
c.holds(
    "the picture: stocks lie along a straight line",
    (stocks - 1 - moves).abs().max() < 0.07,
)


# --- the hill with a hole -----------------------------------------------------------------------------
def dollar(share):
    return float(((1 - share) * savings + share * option).prod())


def best_share(option, savings, step=0.01):
    shares = np.arange(0, 1 + step / 2, step)
    logs = np.log(np.outer(1 - shares, savings) + np.outer(shares, option))
    return shares[np.argmax(logs.mean(axis=1))]


c.prose(
    "Take a stake of <>. In 2013 a dollar in the option became <>.", 0.20, option[2013]
)
c.prose(
    "<> cents stayed in the savings account, and the other <> cents became <> cents.",
    80 * savings[2013],
    20,
    20 * option[2013],
    about=True,
)
c.prose(
    "Together this is <>, and your factor was <>.",
    0.8 * savings[2013] + 0.2 * option[2013],
    0.8 * savings[2013] + 0.2 * option[2013],
)
c.holds("2013 from its printed inputs", round(0.80 + 0.86, 2) == 1.66)
c.prose(
    "The 80 cents earned a little interest, and your factor was <>.",
    0.8 * savings[2008] + 0.2 * option[2008],
)
top = best_share(option, savings)
c.prose("The top is at <>. With this stake, \\$1 becomes <>", top, dollar(0.48))
c.prose(
    "With a stake of <> it becomes <>, and with <> it becomes <> cents.",
    0.20,
    dollar(0.20),
    0.90,
    100 * dollar(0.90),
    about=True,
)
c.prose("(With everything in stocks it becomes <>.)", stocks.prod())
c.holds("at 100% nothing is left", dollar(1.0) == 0)

# --- long shots ------------------------------------------------------------------------------------------
c.holds(
    "the first long shot by hand",
    "$0.1 \\times 11 = 1.10$" in c.text
    and "your edge is 10 cents on the dollar." in c.text
    and "$0.10/10 = 1\\%$" in c.text,
)
for row in c.table("tbl-longshots"):
    odds = num(row[0])
    c.cell(f"tbl-longshots {row[0]}: on average", 0.1 * odds, row[1])
    c.cell(f"tbl-longshots {row[0]}: best stake", L.long_shot(0.1, odds), row[2])
c.prose("In the last row a dollar becomes <> on average.", 0.1 * 1_000_000)
c.holds(
    "the ceiling in letters: p - q/(o - 1), and 0.1 - 0.9/(o - 1) for every row",
    r"\frac{po - 1}{o - 1} \;=\; \frac{p\,(o - 1) + p - 1}{o - 1} \;=\; p - \frac{q}{o - 1}"
    in c.text
    and all(
        math.isclose(0.1 - 0.9 / (num(row[0]) - 1), L.long_shot(0.1, num(row[0])))
        and math.isclose(
            (0.1 * (num(row[0]) - 1) + 0.1 - 1) / (num(row[0]) - 1),
            L.long_shot(0.1, num(row[0])),
        )
        for row in c.table("tbl-longshots")
    ),
)
c.prose("For a prize of <> it is $0.1 - 0.9/19 = 0.1 - 0.047$,", 20)
c.prose("and that is <>.", round(0.1 - 0.047, 3))
c.holds("0.9/19 is 0.047", round(0.9 / 19, 3) == 0.047)
c.prose("even if it pays you only <> for your <>.", 4, 8)
c.prose("somebody who stakes <> there loses money in the long run.", 0.10)
c.holds(
    "in the first row a stake of 10% shrinks the money",
    0.1 * math.log(0.9 + 0.1 * 11) + 0.9 * math.log(0.9) < 0,
)
c.holds(
    "the lead and the cost, from their printed inputs",
    "$\\log 2 = 0.69$" in c.text
    and round(math.log(2), 2) == 0.69
    and "$0.1 \\times 0.69 = 0.069$" in c.text
    and "$\\log(0.90/0.80) = 0.118$" in c.text
    and round(math.log(0.9 / 0.8), 3) == 0.118
    and "$0.9 \\times 0.118 = 0.106$" in c.text
    and round(0.9 * 0.118, 3) == 0.106,
)
for odds in (1e3, 1e6, 1e9):
    g = [0.1 * math.log(1 - f + f * odds) + 0.9 * math.log(1 - f) for f in (0.1, 0.2)]
    c.holds(f"a prize of {odds:g}: staking 20% grows more slowly than 10%", g[1] < g[0])
    lead = math.log((0.8 + 0.2 * odds) / (0.9 + 0.1 * odds))
    c.holds(f"a prize of {odds:g}: the lead is log 2", abs(lead - math.log(2)) < 0.005)
c.prose(
    "In <> Januaries it won <> times, which is <>, and the best stake was <>.",
    len(january),
    len(won),
    len(won) / 18,
    top,
    about=True,
)

# --- eighteen slips are not enough --------------------------------------------------------------------
shares = np.arange(101) / 100
logs = np.log(np.outer(1 - shares, savings) + np.outer(shares, option))
broke = np.isneginf(logs)
spread = []
for seed in (11, 12, 13):
    drawn = np.random.default_rng(seed).multinomial(18, np.full(18, 1 / 18), 20_000).T
    rates = np.where(broke, 0, logs) @ drawn
    rates[broke.astype(int) @ drawn > 0] = -np.inf
    spread.append(np.quantile(shares[rates.argmax(axis=0)], [0.025, 0.975]))
c.prose(
    "<> of the answers lie between <> and <>.",
    0.95,
    found["slips_again"][0],
    found["slips_again"][2],
)
c.holds(
    f"other draws say nearly the same ({np.round(spread, 2).tolist()})",
    all(abs(lo - 0.09) < 0.021 and abs(hi - 0.81) < 0.021 for lo, hi in spread),
)

# --- stocks with a hidden loan ----------------------------------------------------------------------------
rows = {r[0]: r[1:] for r in c.table("tbl-build")}
for k, end in enumerate((120, 80)):
    c.cell(f"tbl-build {end}: half", end / 2, rows["Your half is worth"][k])
    c.cell(f"tbl-build {end}: loan", -40, rows["You pay back the loan"][k])
    c.cell(f"tbl-build {end}: left", end / 2 - 40, rows["**You have**"][k].strip("*"))
    c.cell(f"tbl-build {end}: option", max(end - 100, 0), rows["The option pays"][k])
c.prose("With <> of your own, you hold <> in stocks.", 10, 50)
c.prose("this is a stake of <>.", 50 / 10)
lever = found["lever"]
c.prose(
    "In our data, when the fund moved by <> in a day, an option like ours moved by <> or <>.",
    0.01,
    0.06,
    0.07,
)
c.holds(
    f"measured: {lever['slope']} and {lever['middle_ratio']}",
    round(lever["slope"]) == 6 and round(lever["middle_ratio"]) == 7,
)
c.holds("Kelly on the coin of Part 1", math.isclose(L.long_shot(0.6, 2), 0.2))
c.holds(
    "20% in options and 100% in stocks are the same bet",
    [80 + 2 * max(e - 100, 0) for e in (120, 80)] == [120, 80],
)
c.holds(
    "one cell of tbl-lens by hand",
    "$0.45 \\times 1.20 + 0.55 \\times 0.80 = 0.98$" in c.text
    and round(0.45 * 1.20 + 0.55 * 0.80, 2) == 0.98,
)
for row in c.table("tbl-lens"):
    up = num(row[0])
    c.cell(f"tbl-lens {row[0]}: stocks", up * 1.2 + (1 - up) * 0.8, row[1])
    c.cell(f"tbl-lens {row[0]}: options", up * 20 / 10, row[2])
c.prose("is its **right price**. Here it is <>.", 0.5 * 20)
c.prose("and \\$1 in options becomes $0.45 \\times 2 = <>$ dollars.", 0.45 * 2)
c.holds(
    "tbl-lens in letters: a dollar in stocks and a dollar in options, for every chance",
    r"$1.2\,p + 0.8\,q = (p + q) + 0.2\,(p - q)$" in c.text
    and r"$2p = (p + q) + (p - q)$" in c.text
    and all(
        math.isclose(1.2 * p + 0.8 * (1 - p), 1 + 0.2 * (2 * p - 1))
        and math.isclose(2 * p, 1 + (2 * p - 1))
        for p in (0.45, 0.5, 0.55, 0.6, 0.7)
    ),
)
c.prose(
    "If stocks have an edge of <>, the option has an edge of <>.", 0.04, 0.6 * 2 - 1
)
c.prose("But if stocks lose <>, the option loses <>.", 0.02, 1 - 0.45 * 2)
for row in c.table("tbl-swing"):
    up, down = (num(x) for x in row[0].split(" or "))
    c.cell(f"tbl-swing {row[0]}: half, up", up / 2, row[1].split(" or ")[0])
    c.cell(f"tbl-swing {row[0]}: half, down", down / 2, row[1].split(" or ")[1])
    c.cell(f"tbl-swing {row[0]}: loan", down / 2, row[2])
    c.cell(f"tbl-swing {row[0]}: costs", 50 - down / 2, row[3])
    c.holds(f"tbl-swing {row[0]}: it pays the same", up / 2 - down / 2 == up - 100)
c.prose(
    "In January <>, after a very quiet year, our option cost <> for a fund of",
    2018,
    100 * january.cost[2018],
)
c.prose(
    "So the Market expected a move of about <>. In January <>, in the middle of a great crisis, the option cost <>, and that is a move of about <>.",
    2 * 100 * january.cost[2018],
    2009,
    100 * january.cost[2009],
    2 * 100 * january.cost[2009],
    about=True,
)
c.prose(
    "(Then the fund moved by <> in 2018, and by <> in 2009. A forecast is not a promise.)",
    abs(moves[2018]),
    abs(moves[2009]),
    about=True,
)
c.holds(
    "these are the cheapest and the dearest January",
    january.cost.idxmin() == 2018 and january.cost.idxmax() == 2009,
)
by_year = days.extra.groupby(days.index.year).std()
c.holds(
    "2017 was the quietest year before an option",
    by_year.loc[2007:2024].idxmin() == 2017,
)
built, real, left = c.table("tbl-insurance")
for k, end in enumerate([num(x) for x in header("tbl-insurance")[1:]], 1):
    c.cell(f"tbl-insurance {end}: built", end / 2 - 40, built[k])
    c.cell(f"tbl-insurance {end}: real", max(end - 100, 0), real[k])
    c.cell(
        f"tbl-insurance {end}: the seller", (end / 2 - 40) - max(end - 100, 0), left[k]
    )
c.prose(
    "The fund has crashed to <>, so your half is worth <>. But you owe <>, and you have to find another <>.",
    50,
    25,
    40,
    15,
)
c.prose("Your own option leaves you <>, and the real one leaves you nothing.", 10)
seller = {
    end: (end / 2 - 40) - max(end - 100, 0)
    for end in (num(x) for x in header("tbl-insurance")[1:])
}
c.prose(
    "If the fund jumps to <>, your half is worth <>, and after the loan you have <>. The real option pays <>.",
    140,
    140 / 2,
    140 / 2 - 40,
    140 - 100,
)
c.prose(
    r"If the fund ends at <>, for example, that is $10 - 40/2 = <>$ dollars.",
    140,
    seller[140],
)
c.holds(
    "the seller keeps the price and loses half of the move, in every column",
    all(seller[end] == 10 - abs(end - 100) / 2 for end in seller),
)
c.holds(
    "the seller is short in wild years on both sides, and the quiet years pay",
    all(seller[end] < 0 for end in (50, 140)) and seller[100] > 0,
)
c.holds(
    "at the two ends of the small world the seller is even",
    seller[80] == seller[120] == 0,
)

# --- several bets at the same time ------------------------------------------------------------------
world = np.array([[1, 0.75, 0.0], [1, 1.0, 0.0], [1, 1.25, 2.5]])
believed = np.array([0.25, 0.20, 0.55])
money = np.array([20, 70, 10])
for row, outcome, chance in zip(c.table("tbl-split"), world, believed):
    c.cell(f"tbl-split {row[0]}: the fund", 100 * outcome[1], row[0])
    c.cell(f"tbl-split {row[0]}: chance", chance, row[1])
    for k in range(3):
        c.cell(f"tbl-split {row[0]}: bet {k}", money[k] * outcome[k], row[2 + k])
    c.cell(f"tbl-split {row[0]}: all", money @ outcome, row[5])
factors = world @ (money / 100)
c.prose("So your factor is <>, <> or <>.", *factors)
rate = believed @ np.log(factors)
c.holds("the growth rate of the split is 0.053", round(rate, 3) == 0.053)
c.holds(
    "the formula shows the same numbers",
    r"0.25 \log 0.725 + 0.20 \log 0.90 + 0.55 \log 1.325 \;=\; 0.053" in c.text,
)


def best(outcomes, chances, n=20):
    splits = np.array(
        [(n - s - o, s, o) for s in range(n + 1) for o in range(n + 1 - s)]
    )
    rates = np.log(outcomes @ (splits / n).T)
    return splits[np.argmax(chances @ rates)] / n


for chances, split in (
    ((0.40, 0.20, 0.40), (1, 0, 0)),
    ((0.35, 0.20, 0.45), (0.5, 0.5, 0)),
    ((0.30, 0.20, 0.50), (0, 1, 0)),
    ((0.25, 0.20, 0.55), (0, 0.9, 0.1)),
    ((0.20, 0.20, 0.60), (0, 0.8, 0.2)),
):
    c.holds(
        f"the small world with {chances}: {split}",
        np.allclose(best(world, np.array(chances)), split)
        and str(tuple(f"{x:.2f}" for x in chances)).replace("'", "") in c.raw,
    )
c.holds("the five edges", [round(x @ world[:, 1] - 1, 3) for x in np.array([(0.4, 0.2, 0.4), (0.35, 0.2, 0.45), (0.3, 0.2, 0.5), (0.25, 0.2, 0.55), (0.2, 0.2, 0.6)])] == [0, 0.025, 0.05, 0.075, 0.1])  # fmt: skip
c.prose("with a chance of <> it pays <>, and that is <> on average.", 0.4, 25, 0.4 * 25)
for x in ((0.4, 0.2, 0.4), (0.35, 0.2, 0.45), (0.3, 0.2, 0.5), (0.25, 0.2, 0.55), (0.2, 0.2, 0.6)):  # fmt: skip
    in_stocks, in_options = (np.array(x) @ world[:, k] - 1 for k in (1, 2))
    c.holds(f"{x}: $1 in options has the edge of $5 in stocks", math.isclose(5 * in_stocks, in_options, abs_tol=1e-12))  # fmt: skip
second = np.array([0.35, 0.20, 0.45])
same = {"stocks": np.array([0.5, 0.5, 0]), "options": np.array([0.9, 0, 0.1])}
rows = c.table("tbl-same")
for k, name in enumerate(same, 2):
    you = world @ same[name]
    for row, chance, factor in zip(rows, second, you):
        c.cell(f"tbl-same {row[0]}: chance", chance, row[1])
        c.cell(f"tbl-same {row[0]}: {name}", 100 * factor, row[k])
    c.cell(f"tbl-same {name}: mean", 100 * second @ you, rows[3][k].strip("*"))
    c.cell(f"tbl-same {name}: rate", second @ np.log(you), rows[4][k].strip("*"))
c.prose(
    "The stocks bring <> of <>, and that is <>.", second @ world[:, 1] - 1, 50, 1.25
)
c.holds("2.5% of $50", math.isclose(50 * (second @ world[:, 1] - 1), 1.25))
c.holds(
    "a dollar in options with the second belief, and what $10 of them bring",
    r"$0.45 \times 2.50 = 1.125$ dollars on average, so \$10 in options bring \$1.25 too."
    in c.text
    and math.isclose(second @ world[:, 2], 1.125)
    and math.isclose(10 * (second @ world[:, 2] - 1), 1.25),
)
c.holds(
    "the option: better if the fund moves, worse if it stays",
    [x > y for x, y in zip(world @ same["options"], world @ same["stocks"])]
    == [True, False, True],
)
c.prose("(In our example, $o_{32} = <>$:", world[2, 1])
c.prose(
    "If only one year in ten is quiet, the right price of the option is <>.", 25 * 0.45
)
c.holds(
    "with one quiet year in ten the program buys options without an edge",
    best(world, np.array([0.45, 0.10, 0.45]))[2] > 0
    and "the program buys options even without an edge, for the insurance in them."
    in c.text,
)
for quiet in (0.20, 0.25, 0.30):
    for edge in (0, 0.01, 0.025, 0.04):
        up = (1 - quiet) / 2 + 2 * edge
        split = best(world, np.array([1 - quiet - up, quiet, up]))
        c.holds(
            f"a quiet chance of {quiet:.0%}, an edge of {edge:.1%}: no option while the stocks can be paid for",
            split[2] == 0 and split[1] < 1,
        )
swing_stocks, swing_options = (
    math.sqrt(second @ (world @ same[name]) ** 2 - (second @ world @ same[name]) ** 2)
    for name in ("stocks", "options")
)
c.holds(
    f"tbl-same: with the option your money swings more ({swing_options:.3f} against {swing_stocks:.3f})",
    swing_options > swing_stocks
    and "For the same average, more swing means less growth." in c.text,
)
c.prose("**With an edge of <>,** half of your money goes into stocks.", 0.025)
c.prose("**With an edge of <>,** all your money is in stocks.", 0.05)
c.prose("**With an edge of <> or <>,** you would like to have more stocks", 0.075, 0.10)

# --- the bag of years ------------------------------------------------------------------------------------
path = ((1 + days.bill + days.extra) / (1 + days.bill)).cumprod()
years = (path / path.shift(252)).dropna().to_numpy()
past = years.mean() - 1
c.prose(
    "In [Part 9.1](../favorable-games-sp500/) we had <> trading days, and <> of them make a year.",
    len(days),
    252,
)
c.prose("Our program finds <> such years", len(years))
c.prose(
    "In this bag, stocks have an edge of <> a year, nearly the same as in [Part 9.1](../favorable-games-sp500/).",
    past,
)
c.holds("nearly the same as in Part 9", abs(past - days.extra.mean() * 252) < 0.002)


def bag(edge, years=years):
    moved = years / years.mean() * (1 + edge)
    call = np.maximum(moved - 1, 0) / 0.08
    table = np.column_stack([np.ones(len(moved)), moved, call])
    return call.mean(), best(table, np.full(len(moved), 1 / len(moved)))


means = {e: bag(e) for e in (0, 0.02, 0.03, 0.047, 0.05, 0.06, 0.094, 0.12)}
c.holds(
    "the program tries these edges",
    "for edge in (0, 0.02, 0.03, 0.047, 0.06, 0.094, 0.12):" in c.raw,
)
c.holds(
    "first the savings become stocks, and the options come in at 6%",
    all(means[e][1][2] == 0 for e in (0, 0.02, 0.03, 0.047, 0.05))
    and all(means[e][1][2] > 0 and means[e][1][0] == 0 for e in (0.06, 0.094, 0.12)),
)
c.prose("At <> all of it is there.", 0.03)
c.holds("at 3% everything is in stocks", means[0.03][1].tolist() == [0, 1, 0])
c.prose("Here they come in only at <>. Why so late?", 0.06)
first = min(e for e in np.arange(0.047, 0.07, 0.001) if bag(e, years)[1][2] > 0)
c.holds("the first edge with an option at $8 in the old bag", 0.055 <= first < 0.065)
alone = [np.log(1 + f * (years / years.mean() * 1.03 - 1)).mean() for f in (1.0, 1.05)]
c.holds("at 3% you already want more stocks than you can pay for", alone[1] > alone[0])
c.prose(
    "you get back only about <> cents for your dollar.", 100 * means[0][0], about=True
)
c.prose(
    "So the option that costs <> pays back only <> on average. This is its right price in our bag.",
    8,
    8 * means[0][0],
)
move = (
    100 * np.abs(years / years.mean() - 1).mean()
)  # the average move without the edge
c.prose(
    "Without an edge, the years of our bag move the fund by <> on average, and half of that is <>. But <> pays for a move of <>.",
    move,
    8 * means[0][0],
    8,
    2 * 8,
    about=True,
)
c.holds(
    "the right price is half of the average move, in both bags and for every wildness between them",
    all(
        math.isclose(
            np.maximum(b / b.mean() - 1, 0).mean(), np.abs(b / b.mean() - 1).mean() / 2
        )
        for b in (years, *(L.wilder(years, k) for k in (1.1, 1.3, 1.47, 1.7)))
    ),
)
c.prose("If you believe in an edge of <>, the mean has to be <>.", 0.02, 1.02)
c.prose("Now look at the row with <>. This is the doubter.", past / 2)
c.prose(
    "For them \\$1 in options becomes <> on average, and \\$1 in stocks only <>.",
    means[0.047][0],
    1.047,
)
c.holds("with 4.7% everything is in stocks", means[0.047][1].tolist() == [0, 1, 0])
times = L.times_for_price(years, 1.0, 0.08)
c.holds(f"about one and a half times as large ({times:.2f})", 1.42 < times < 1.55)
wild = L.wilder(years, times)
c.holds("in the wilder bag $8 is the right price", abs(bag(0, wild)[0] - 1) < 1e-3)
c.prose(
    "the good years get better, and the bad ones worse, until the average move is <>.",
    100 * np.abs(wild / wild.mean() - 1).mean(),
    about=True,
)
c.prose("move it <> times as far from the average log as it was.", times, about=True)


def rate_in(b, split):
    moved = b / b.mean() * 1.047
    call = np.maximum(moved - 1, 0) / 0.08
    table = np.column_stack([np.ones(len(moved)), moved, call])
    return np.log(table @ split).mean()


def call_of(b, price=0.08):
    """What $1 in options becomes in every year of this bag, with an edge of 4.7%."""
    return np.maximum(b / b.mean() * 1.047 - 1, 0) / price


five = np.array([0, 0.95, 0.05])
c.prose("Move <> cents of every dollar from stocks to options.", 5)
more = 100 * (0.95 * 1.047 + 0.05 * call_of(years).mean() - 1.047)
c.holds(f"on average only a quarter of a cent more ({more:.2f})", 0.22 < more < 0.28)
c.prose(
    "But in <> of the years these <> cents are gone.",
    (call_of(years) == 0).mean(),
    5,
    about=True,
)
c.prose(
    "your growth rate falls from <> to <>.",
    rate_in(years, np.array([0, 1, 0])),
    rate_in(years, five),
)


def answer(b, price, edge=0.047):
    """What the program on the page says for this bag of years and this price."""
    moved = b / b.mean() * (1 + edge)
    table = np.column_stack([np.ones(len(b)), moved, np.maximum(moved - 1, 0) / price])
    return best(table, np.full(len(b), 1 / len(b)))


RIGHT = 0.08 * means[0][0]  # the right price in the old bag, for a fund of $1
at_right = answer(years, RIGHT)
c.prose(
    "Let the option cost <>, and ask the program again, with the same bag and the same edge. Now it puts <> into options, and it leaves the other <> in the savings account.",
    100 * RIGHT,
    at_right[2],
    at_right[0],
)
rows = c.table("tbl-price")
for row, (b, price) in zip(rows, ((years, 0.08), (years, RIGHT), (wild, 0.08))):
    own = np.maximum(b / b.mean() - 1, 0).mean()
    c.cell(
        f"tbl-price {row[0]} {row[2]}: the right price", 100 * own, row[1], about=True
    )
    c.cell(f"tbl-price {row[0]} {row[2]}: the price", 100 * price, row[2], about=True)
    for k, share in enumerate(answer(b, price), 3):
        c.cell(f"tbl-price {row[0]} {row[2]}: share {k}", share, row[k])
c.holds("tbl-price has these three rows", len(rows) == 3)
c.holds(
    "the rule holds further out: near or below the right price there are options, far above it there are none",
    all(answer(years, p / 100)[2] > 0 for p in (4, 5, 5.45, 6))
    and all(answer(wild, p / 100)[2] > 0 for p in (5.45, 7, 8, 8.5))
    and all(answer(years, p / 100)[2] == 0 for p in (8, 9, 10))
    and all(answer(wild, p / 100)[2] == 0 for p in (9.5, 11)),
)
c.holds(
    "and at the right price it holds for every edge of the program's list",
    all(
        answer(b, p, edge)[2] > 0
        for b, p in ((years, RIGHT), (wild, 0.08))
        for edge in (0.02, 0.03, 0.047, 0.06, 0.094, 0.12)
    ),
)
SPLITS = {
    "100% in stocks": np.array([0, 1, 0]),
    "95% in stocks, 5% in options": five,
    "20% in options, 80% in savings": np.array([0.8, 0, 0.2]),
}
costs = {}
for row in c.table("tbl-mistake"):
    for name, b, printed in (("real", years, row[1]), ("wilder", wild, row[2])):
        costs[row[0], name] = rate_in(b, SPLITS[row[0]])
        c.cell(f"tbl-mistake {row[0]}, {name}", costs[row[0], name], printed.strip("*"))
        chances = np.full(len(b), 1 / len(b))
        moved = b / b.mean() * 1.047
        top_split = best(np.column_stack([np.ones(len(b)), moved, call_of(b)]), chances)
        c.holds(
            f"tbl-mistake {row[0]}, {name}: bold if it is the best split",
            printed.startswith("**") == np.allclose(top_split, SPLITS[row[0]]),
        )
stock_row, five_row, option_row = (
    [costs[name, b] for b in ("real", "wilder")] for name in SPLITS
)
printed = [[num(x.strip("*")) for x in row[1:]] for row in c.table("tbl-mistake")]
c.prose(
    "you get <> a year and not <>. This mistake costs you <>.",
    stock_row[1],
    option_row[1],
    printed[2][1] - printed[0][1],
)
c.prose(
    "you get <> and not <>. This mistake costs you <>, more than twice as much.",
    option_row[0],
    stock_row[0],
    printed[0][0] - printed[2][0],
)
c.holds(
    "stocks beat the savings account in both bags, options only in the wilder one",
    min(stock_row) > 0 and option_row[0] < 0 < option_row[1],
)
c.holds(
    "the second mistake costs more than twice as much",
    2 < (stock_row[0] - option_row[0]) / (option_row[1] - stock_row[1]) < 3
    and 2 < (printed[0][0] - printed[2][0]) / (printed[2][1] - printed[0][1]) < 3,
)
c.prose("The split with <> in options is never the best one.", 0.05)
for what, (stocks_in, five_in, options_in) in (
    ("computed", (stock_row, five_row, option_row)),
    ("printed", printed),
):
    c.holds(
        f"whichever bag is right, 5% in options cost less than either mistake, {what}",
        max(stocks_in[0] - five_in[0], options_in[1] - five_in[1])
        < min(options_in[1] - stocks_in[1], stocks_in[0] - options_in[0]) - 0.003,
    )
c.holds(
    "the two best ones are nearly the same, and both bags poured together say it too",
    abs(np.mean(stock_row) - np.mean(five_row)) < 0.0005
    and np.mean(option_row) < np.mean(stock_row) - 0.01
    and answer(np.concatenate([b / b.mean() for b in (years, wild)]), 0.08).tolist()
    == [0, 1, 0],
)
worst = {
    name: (b / b.mean() * 1.047).min() - 1
    for name, b in (("old", years), ("new", wild))
}
c.holds(
    f"the worst year of the old bag: {worst['old']:.3f}", abs(worst["old"] + 0.5) < 0.01
)
c.prose("In the wilder bag it takes <> of them.", -worst["new"], about=True)

# two bets that bring nearly the same on average, with the slips of the wilder bag
slips = wild / wild.mean() * 1.047
twelve = 0.88 + 0.12 * call_of(wild)
rows = c.table("tbl-crash")
for k, you in ((1, slips), (2, twelve)):
    c.cell(f"tbl-crash {k}: the worst year", 100 * you.min(), rows[0][k], about=True)
    c.cell(f"tbl-crash {k}: the fund does not move", (100, 88)[k - 1], rows[1][k])
    c.cell(f"tbl-crash {k}: on average", 100 * you.mean(), rows[2][k].strip("*"))
    c.cell(f"tbl-crash {k}: growth rate", np.log(you).mean(), rows[3][k].strip("*"))
c.holds(
    "12% is the share that comes closest",
    abs(0.047 / (call_of(wild).mean() - 1) - 0.12) < 0.005,
)
c.prose(
    "with the edge of <> they bring you <>. In the second one you buy options. In this bag \\$1 in options becomes <> on average. So <> in options are enough:",
    0.047,
    100 * (slips.mean() - 1),
    call_of(wild).mean(),
    12,
)
c.prose(
    r"they bring you $12 \times 0.397 = <>$ dollars. The other <> stay",
    100 * (twelve.mean() - 1),
    88,
)
c.holds("the printed product", math.isclose(12 * 0.397, 4.764))
lead = np.log(twelve) - np.log(slips)
bad = slips < world[0, 1]
c.prose("Here it is the option, by <> a year.", lead.mean())
c.prose("In the small world stocks never lost more than <>.", 1 - world[0, 1])
c.holds(
    "25% was the worst year of the small world",
    world[0, 1] == world[:, 1].min() == 0.75,
)
c.prose(
    "In this bag they lose more than that in <> years out of 100. These years bring the option a lead of <>.",
    100 * bad.mean(),
    lead[bad].sum() / len(lead),
    about=True,
)
c.prose(
    "In these years together the option falls <> behind.", -lead[~bad].sum() / len(lead)
)
c.holds("the two printed parts make up the lead", math.isclose(0.041 - 0.031, 0.010))
c.prose("So <> bad years outweigh <> others.", 11, 89)
c.holds(
    "in most of the other years the option is behind",
    np.mean(lead[~bad] < 0) > 0.6,
)
c.holds(
    "the lead of the worst year",
    r"you have \$88 and not \$35, and for this one year that is a lead of $\log(88/35) = 0.92$"
    in c.text
    and round(math.log(88 / 35), 2) == 0.92
    and abs(lead.max() - 0.92) < 0.01,
)
five_percent_edge = np.array([0.30, 0.20, 0.50])
c.holds(
    "in the small world stocks are the better one of such a pair, also with everything in stocks",
    math.isclose(
        five_percent_edge @ world[:, 1], five_percent_edge @ (0.8 + 0.2 * world[:, 2])
    )
    and five_percent_edge @ np.log(world[:, 1])
    > five_percent_edge @ np.log(0.8 + 0.2 * world[:, 2]),
)

# Robert Shiller's monthly averages of the prices, June 1931 to June 1932, and the dividends of a year
# (http://www.econ.yale.edu/~shiller/data/ie_data.xls, read on 2026-12-19)
prices = [
    13.87,
    14.33,
    13.90,
    11.83,
    10.25,
    10.39,
    8.44,
    8.30,
    8.23,
    8.26,
    6.28,
    5.51,
    4.77,
]
dividends = [
    0.900,
    0.8867,
    0.8733,
    0.86,
    0.8467,
    0.8333,
    0.82,
    0.7933,
    0.7667,
    0.74,
    0.7133,
    0.6867,
    0.66,
]
left = math.prod((prices[k] + dividends[k] / 12) / prices[k - 1] for k in range(1, 13))
c.prose(
    "From June 1931 to June 1932, American stocks lost more than <> of their value",
    0.60,
)
c.prose("With the dividends counted in, it was <>.", 1 - left, about=True)
c.holds(f"more than 60%: {1 - left:.3f}", 1 - left > 0.60)
c.holds(
    "no year of the old bag is as bad", worst["old"] > left - 1 and years.min() > left
)

# --- the test --------------------------------------------------------------------------------------------
NAMES = {"The saver": "saver", "The holder": "holder", "The doubter": "doubter", "The believer": "believer"}  # fmt: skip
MONTHS = (1, 4, 7, 10)
test = {}
for row in c.table("tbl-test"):
    for month, printed in zip(MONTHS, row[1:]):
        game = L.load_bets(1.0, month)
        split = np.array(found["test"][str(month)][NAMES[row[0]]]["splits"])
        factor = (
            (1 - split.sum(axis=1)) * game.savings
            + split[:, 0] * game.stocks
            + split[:, 1] * game.option
        )
        test[NAMES[row[0]], month] = (factor.to_numpy(), split)
        c.cell(f"tbl-test {row[0]}, month {month}", factor.prod(), printed)
for who, share in (("believer", 1.0), ("doubter", 0.5)):
    decided = []
    for year in january.index:
        offer = SimpleNamespace(**found["offers"][str(year)])
        offer.day = pd.Timestamp(january.day[year])
        decided.append(L.decide(days, offer, share))
    c.holds(
        f"the {who}'s splits, decided again",
        np.allclose(decided, test[who, 1][1]),
    )
ends = {key: value[0].prod() for key, value in test.items()}
best_of = {m: max(NAMES.values(), key=lambda w: ends[w, m]) for m in MONTHS}
c.holds("the believer wins all four games", set(best_of.values()) == {"believer"})
lead = [
    ends["believer", m] / max(ends["doubter", m], ends["holder", m]) for m in MONTHS
]
c.holds(f"two of them by far ({np.round(lead, 1).tolist()})", sum(x > 3 for x in lead) == 2 and max(sorted(lead)[:2]) < 2)  # fmt: skip
believer = np.array([test["believer", m][1][:, 1] for m in MONTHS])
doubter = np.array([test["doubter", m][1][:, 1] for m in MONTHS])
c.prose(
    "On average they had <> of their money in options, and in some years more than half.",
    believer.mean(),
    about=True,
)
c.holds("more than half in some years", (believer > 0.5).sum() >= 3)
k = 2018 - 2008
c.prose(
    "The program put <> of their money into it, and the rest into the savings account.",
    test["believer", 1][1][k, 1],
)
c.holds(
    "2018: no stocks, and the option paid nothing",
    test["believer", 1][1][k, 0] == 0 and option[2018] == 0,
)
c.holds(
    "2018: the cheapest January, and the fund ended a little lower",
    january.cost.idxmin() == 2018 and -0.08 < moves[2018] < -0.04,
)
paid = np.array([L.load_bets(1.0, m).cost for m in MONTHS])
cheap, buys = paid < 0.07, doubter > 0
c.holds(
    f"the doubter bought mostly when options were cheap: {(buys & cheap).sum()} of {buys.sum()} times below $7,"
    f" with {(doubter * cheap).sum() / doubter.sum():.0%} of the money",
    (buys & cheap).sum() / buys.sum() > 0.7
    and (doubter * cheap).sum() / doubter.sum() > 0.75
    and (buys & cheap).sum() / cheap.sum() > 3 * (buys & ~cheap).sum() / (~cheap).sum(),
)
for price in (0.0545, 0.06, 0.065, 0.07):
    moved = years / years.mean() * 1.047
    table = np.column_stack(
        [np.ones(len(moved)), moved, np.maximum(moved - 1, 0) / price]
    )
    c.holds(
        f"at ${100 * price:.2f} the program buys options even with an edge of 4.7%",
        best(table, np.full(len(moved), 1 / len(moved)))[2] > 0,
    )
c.prose(
    "So the believer lost <> of their money, while the holder lost only <>.",
    1 - test["believer", 1][0][k],
    1 - test["holder", 1][0][k],
    about=True,
)
# a low price after a quiet year: the same bag, but only the years that began after the quietest times
before = days.extra.rolling(252).std().shift(252)
ended = path / path.shift(252)
known = before.notna() & ended.notna()
quiet = ended[known & (before <= before[known].quantile(1 / 3))].to_numpy()
quiet_price = 100 * np.maximum(quiet / quiet.mean() - 1, 0).mean()
c.holds(
    "a low price is no bargain: after a quiet year the right price is below the $5.45 of January 2018",
    quiet_price < 100 * january.cost[2018] < 100 * RIGHT,
)
c.holds(
    "a low price doesn't say which way: the same move up would have paid more than the price",
    100 * abs(moves[2018]) > 100 * january.cost[2018]
    and "A low price only says that the Market expects a small move. It doesn't say which way."
    in c.text,
)
for share in (0.1, 0.2, 0.25):
    some = ended[known & (before <= before[known].quantile(share))].to_numpy()
    c.holds(
        f"another third would say the same ({share:.0%})",
        100 * np.maximum(some / some.mean() - 1, 0).mean() < 4,
    )
c.holds(
    "the year before 2018 had been the quietest of all",
    before["2018-12-31"] == before[known].min()
    or (before[known] < before["2018-12-31"]).mean() < 0.001,
)
every_bet = pd.concat([L.load_bets(1.0, m) for m in MONTHS])
after = (every_bet.stocks / every_bet.savings).map(math.log)
c.holds(
    "low prices came before quiet years",
    after[every_bet.cost < 0.06].std() < 0.5 * after[every_bet.cost > 0.09].std(),
)
c.prose(
    "In the four games they had to decide <> times, and in <> of these cases the program bought no options for them.",
    doubter.size,
    (doubter == 0).sum(),
)
c.prose(
    "In the other <> it bought some, mostly when they cost less than <>.",
    (doubter > 0).sum(),
    8,
)
c.holds(
    f"mostly below $8: {(buys & (paid < 0.08)).sum()} of {buys.sum()}",
    (buys & (paid < 0.08)).sum() / buys.sum() > 0.7,
)
c.prose("On average the doubter had <> in options,", doubter.mean(), about=True)
c.holds("at $8 the doubter buys none, and many options were cheaper", means[0.047][1][2] == 0 and (paid < 0.08).mean() > 0.4)  # fmt: skip
ratio = {m: ends["doubter", m] / ends["holder", m] for m in MONTHS}
c.holds(
    f"the doubter: twice about a quarter above, once level, once 12% below ({ratio})",
    sum(1.2 < r < 1.3 for r in ratio.values()) == 2
    and sum(abs(r - 1) < 0.02 for r in ratio.values()) == 1
    and sum(round(r, 2) == 0.88 for r in ratio.values()) == 1,
)
believed_edges = found["past_edge"].values()
c.prose(
    "the past showed them edges between <> and <>.",
    min(believed_edges),
    max(believed_edges),
)
c.prose(
    "In these <> years they brought <> a year more than the savings account.",
    18,
    (stocks / savings - 1).mean(),
    about=True,
)
c.holds(
    "more than the past had ever shown",
    (stocks / savings - 1).mean() > max(believed_edges),
)
three = found["three_bad_years"]["years"]
c.holds(
    "2000, 2001 and 2002: the fund ended lower each time, so the options paid nothing",
    list(three) == ["2000", "2001", "2002"]
    and all(y["fund_price"] < 0 for y in three.values()),
)
early = found["from_2000"]["0.1"]
c.prose(
    "let us say that each of them cost <> for a fund of <>.", 100 * early["price"], 100
)
seen, nothing, on_the_page, better, interests = [], [], [], [], []
page_left = 1.0
for year, split, edge in zip(three, early["splits"], early["edges"]):
    first = days.index[days.index.year == int(year)][0]
    before = days[days.index < first]
    c.holds(
        f"the past of January {year} shows {edge:.3f}",
        abs(L.years_of(before).mean() - 1 - edge) < 1e-5,
    )
    row = three[year]
    # what the savings account pays on that day: it stands in the next row, for a few calendar days
    following = days.index[days.index > first][0]
    interest = (1 + days.bill[following]) ** (365 / (following - first).days)
    offer = SimpleNamespace(
        day=first,
        strike=1.0,
        ask=early["price"],
        savings=interest,
        forward=interest - row["dividends"],
    )
    again = L.decide(days, offer, 1.0)
    c.holds(
        f"{year}: the program says {again}, and the post {split}",
        np.allclose(again, split),
    )
    slips = L.years_of(before)
    with_interest = L.forecast(slips, offer)[1]
    nothing.append(np.mean(with_interest == 0))
    # the same decision with the program on the page, which knows no interest and no dividends
    plain = np.maximum(slips - 1, 0) / early["price"]
    page = L.best_split(slips, plain, 1.0)
    on_the_page.append(page[1])
    page_left *= (1 - sum(page)) * row["savings"] + page[0] * row["stocks"]
    better.append(with_interest.mean() > plain.mean())
    interests.append(interest - 1)
    seen.append(
        (1 - sum(split)) * row["savings"] + split[0] * row["stocks"]
    )  # the option ended at nothing
c.prose(
    "The past showed an edge of <>, and in the believer's bag",
    early["edges"][0],
    about=True,
)
c.prose(
    "So the program puts <> of their money into options and the other <> into stocks.",
    early["splits"][0][1],
    early["splits"][0][0],
)
c.prose(
    "In 2001 the program put <> into options and in 2002 <>, and the rest into stocks each time.",
    early["splits"][1][1],
    early["splits"][2][1],
)
c.holds(
    "the rest is in stocks",
    all(math.isclose(sum(split), 1) for split in early["splits"]),
)
c.holds(
    f"hardly a year in which the option paid nothing ({nothing[0]:.3f})",
    nothing[0] < 0.01,
)
c.holds(
    f"one cent is left ({100 * np.prod(seen):.2f} cents)",
    "has one cent left of their dollar" in c.text
    and round(100 * np.prod(seen)) == 1
    and abs(np.prod(seen) - early["dollar"]) < 1e-4,
)
c.holds(
    "with options for $8 or $12 at most five cents are left",
    all(found["from_2000"][price]["dollar"] < 0.05 for price in ("0.08", "0.12")),
)
c.prose(
    "The holder has <> cents.",
    100 * np.prod([y["stocks"] for y in three.values()]),
    about=True,
)
c.holds(
    "2008 to 2025 was a lucky time: the edge was larger than in the whole bag",
    (stocks / savings - 1).mean() > past,
)
c.prose(
    "It has the prices of <> of them: four starting months, three strikes, and <> years.",
    len(pd.read_csv(L.BETS)),
    len(january),
)
c.holds("10.2: 4 x 3 x 18", len(pd.read_csv(L.BETS)) == 4 * 3 * 18)

# --- the boxes ------------------------------------------------------------------------------------------
rng = np.random.default_rng(5)
worse = []
for _ in range(2_000):
    p = rng.uniform(0.02, 0.95)
    f = rng.uniform(p, 1)
    prizes = rng.lognormal(0, 1.5, 50)
    mine = p * np.log(1 - p + p * prizes).mean() + (1 - p) * np.log(1 - p)
    theirs = p * np.log(1 - f + f * prizes).mean() + (1 - p) * np.log(1 - f)
    bound = (1 - p) * np.log((1 - p) / (1 - f)) + p * np.log(p / f)
    worse.append(mine - theirs >= bound - 1e-12 and bound >= 0)
c.holds("the proof: 2,000 bets with many prizes", all(worse))
# Several bets at the same time: at the best split, the share of a bet is the mean of its part of the money.
tops = best(world, believed, n=100)
c.prose(
    "take the best split for the chances of @tbl-split: <> in stocks and <> in options.",
    *(100 * tops[1:]),
)
c.prose(
    "If the fund ends at <>, you have <> from the stocks and <> from the options.",
    125,
    100 * tops[1] * world[2, 1],
    100 * tops[2] * world[2, 2],
)
c.holds(
    "the mean of the part is the share",
    r"$0.55 \times \frac{25}{137.50} = 0.10$" in c.text
    and math.isclose(believed[2] * 25 / 137.5, 0.10)
    and math.isclose(believed[2] * 25 / 137.5, tops[2]),
)
for name, b, edge, price in (
    ("the wilder bag", wild, 0.047, 0.08),
    ("the old bag at $5.45", years, 0.047, january.cost[2018]),
    ("the old bag with the whole edge", years, past, 0.08),
):
    moved = b / b.mean() * (1 + edge)
    bets = np.column_stack([np.ones(len(b)), moved, np.maximum(moved - 1, 0) / price])
    split = best(bets, np.full(len(b), 1 / len(b)), n=100)
    parts = (bets * split / (bets @ split)[:, None]).mean(axis=0)
    c.holds(
        f"{name}: the shares {split.tolist()} are the mean parts {parts.round(3).tolist()}",
        np.allclose(parts, split, atol=0.006),
    )
    c.holds(
        f"{name}: no share is larger than the chance that the bet pays",
        all(split <= (bets > 0).mean(axis=0)),
    )

quotes = {int(k): v for k, v in found["prices_of_2013"]["prices"].items()}
c.prose(
    "The one with the strike <> cost <>, and the one with the strike <> cost <>.",
    140,
    quotes[140],
    150,
    quotes[150],
)
c.prose(
    "You buy the first one for <>. And you sell the second one: you get <> today",
    quotes[140],
    quotes[150],
)
c.holds(
    "the pair costs 5.74",
    "$12.55 - 6.81 = 5.74$" in c.text and round(12.55 - 6.81, 2) == 5.74,
)
c.prose("It costs <> and pays <>.", 5.74, 10)
c.prose("is its price divided by its prize, and that is <>.", 5.74 / 10, about=True)
bounds = [num(x) for x in header("tbl-market")[1:]]
for bound, printed in zip(bounds, c.table("tbl-market")[0][1:]):
    chance = (quotes[int(bound - 5)] - quotes[int(bound + 5)]) / 10
    c.cell(f"tbl-market above {bound}", chance, printed, about=True)
c.prose("The fund cost <> on that day.", lucky.spot)
c.prose("The fund ended the year at <>.", lucky.final)
c.prose(
    "The Market had given only <> to an end above <>.",
    (quotes[180] - quotes[185]) / 5,
    182.5,
    about=True,
)
last = pd.to_datetime(january.end)
late = last[(last.dt.month == 12) & (last.dt.day >= 29)]
c.holds(
    "the last days of the options",
    sorted(set(january.index) - set(late.index)) == [2009, 2010]
    and january.end[2009] == "2009-12-18"
    and january.end[2010] == "2010-12-17",
)
every = pd.read_csv(L.BETS, parse_dates=["day", "end"])
later = every.groupby(["month", "wanted"]).day.shift(-1)
short = every[(later - every.end).dt.days > 31]
c.holds(
    f"one option of the lab ended three months early ({len(short)})",
    "the one of July 2010 with the strike of 90%" in c.text
    and len(short) == 1
    and short[["month", "year", "wanted"]].iloc[0].tolist() == [7, 2010, 0.9]
    and 85 < (later - every.end).dt.days.max() < 95,
)
ends = pd.to_datetime(january.end)
last_days = {year: day.day for year, day in ends.items()}
c.holds(
    "the last days of the options",
    "we took the ones that ended on December 18 and 17." in c.text
    and (ends.dt.month == 12).all()
    and [last_days[2009], last_days[2010]] == [18, 17],
)
c.holds(
    f"in most years one of the last three days of December ({sum(d >= 29 for d in last_days.values())} of 18)",
    sum(d >= 29 for d in last_days.values()) > 9,
)
c.prose(
    "You have to take <> at once. So the option of 2013 cost <>, and the one of 2008 cost <>.",
    100,
    100 * lucky.ask,
    100 * unlucky.ask,
)
paid_out = found["paid_out"]
c.prose(
    "the dividends were <> a year and the interest was <>.",
    paid_out["options"]["dividends"],
    paid_out["options"]["interest"],
)
c.prose(
    "In all the years of the bag they were <> and <>.",
    paid_out["bag"]["dividends"],
    paid_out["bag"]["interest"],
)
c.holds(
    "the interest of the 18 years, from the bets",
    abs(savings.prod() ** (1 / 18) - 1 - paid_out["options"]["interest"]) < 5e-4,
)
c.prose("The <> years overlap.", len(years))
c.prose("the one that begins tomorrow have <> days in common.", 251)
c.prose("more than <> separate years would.", len(days) // 252)
c.prose("from the middle by <>, counted in logs.", times)
single = found["single_days"]
c.holds(
    "years made of single days are a little wilder",
    1.05 < days.extra.std() * math.sqrt(252) / np.log(years).std() < 1.25,
)
rng = np.random.default_rng(21)
factors = ((1 + days.bill + days.extra) / (1 + days.bill)).to_numpy()
made = np.concatenate(
    [rng.choice(factors, (2_000, 252)).prod(axis=1) for _ in range(20)]
)
worth = np.maximum(made / made.mean() - 1, 0).mean()
c.prose(
    "The right price for them is about <>, and not <>. So at <> the option is still too expensive,",
    100 * single["option"],
    8 * means[0][0],
    8,
)
c.holds(
    f"40,000 other years of single days: {100 * worth:.2f}",
    abs(100 * worth - 7.36) < 0.12,
)
c.prose("and with an edge of <> the program still buys none.", past / 2)
made_split = best(
    np.column_stack([np.ones(len(made)), made / made.mean() * 1.047, call_of(made)]),
    np.full(len(made), 1 / len(made)),
)
c.holds(
    f"no options with years of single days ({made_split.tolist()})",
    single["half"][1] == 0 and made_split[2] == 0,
)
c.holds(
    "the test's program in a formula",
    r"$x \times (1 + \text{interest} - \text{dividends})$" in c.text,
)
c.holds(
    f"January 2000: interest above 5% ({interests[0]:.4f})",
    "the interest was above 5%" in c.text and interests[0] > 0.05,
)
c.holds("with interest the option looks better", better[0])
c.prose(
    "the believer would have put <>, <> and <> into options, and they would have <> cents left.",
    *on_the_page,
    100 * page_left,
    about=True,
)
c.prose("So the option of 2013 cost <>", 100 * lucky.ask)
c.prose("the one of 2008 cost <>.", 100 * unlucky.ask)

# --- exercises ----------------------------------------------------------------------------------------------
c.prose("so \\$1 becomes $12/5 = <>$ dollars.", 12 / 5)
c.prose("for that the fund has to end at <>.", 105)
c.prose(
    "On average \\$1 becomes $0.03 \\times 50 = <>$ dollars, so the edge is <>.",
    1.5,
    0.5,
)
c.prose("$0.5/49 = <>$.", 0.5 / 49, about=True)
c.prose("it is multiplied by $0.5 + 25 = <>$.", 0.5 + 0.5 * 50)
c.holds(
    "the classmate's growth rate",
    "$0.97 \\log 0.5 + 0.03 \\log 25.5 = -0.575$" in c.text
    and round(0.97 * math.log(0.5) + 0.03 * math.log(25.5), 3) == -0.575,
)
part, loan = 30 / 40, 30 / 40 * 90
c.prose(
    "That costs <>, and it is worth <> or <> at the end. You can borrow <>.",
    100 * part,
    130 * part,
    90 * part,
    loan,
)
c.prose("So it costs $75 - 67.50 = <>$ dollars.", 100 * part - loan)
c.holds("it pays 30 or nothing", (130 * part - loan, 90 * part - loan) == (30, 0))
final = world @ np.array([0, 0.9, 0.1])
c.prose(
    "The factors are $0.9 \\times 0.75 = <>$, then <>, and $0.9 \\times 1.25 + 0.1 \\times 2.5 = <>$.",
    *final,
)
c.holds(
    "its growth rate is 0.056",
    "$0.25 \\log 0.675 + 0.20 \\log 0.90 + 0.55 \\log 1.375 = 0.056$" in c.text
    and round(believed @ np.log(final), 3) == 0.056,
)

# --- the pages of Part 10 (2026-12-20): exercises and summaries that the split added ------------------
# 10.1
c.holds(
    "the $10 option: nothing at $90, $1 at $110, $3 at $130",
    [max(e - 100, 0) / 10 for e in (90, 110, 130)] == [0, 1, 3],
)
c.prose(
    "In 2011 the fund ended about <> below the price of its first day.",
    1 - deals[2011].final / deals[2011].spot,
    about=True,
)
c.holds("the option of 2011 paid nothing", option[2011] == 0)
c.holds(
    "the first January, 2008, is one of the five",
    option[2008] == 0 and (option == 0).sum() == 5,
)
c.prose(
    "2. A dollar in an option that costs \\$8 for a fund of \\$100 doubles if the fund rises by <>, comes back if it rises by <>,",
    0.16,
    0.08,
)
c.holds(
    "$8 option: +16% doubles, +8% breaks even",
    abs(16 / 8 - 2) < 1e-12 and abs(8 / 8 - 1) < 1e-12,
)
# 10.2
c.prose("So the best stake is $1.5/9 = <>$.", 1.5 / 9)
c.prose(
    "With the other formula it is $0.25 - 0.75/9 = 0.25 - <> = <>$ again.",
    0.75 / 9,
    0.25 - 0.75 / 9,
)
win = math.log((0.9 + 0.1 * 1e6) / (0.95 + 0.05 * 1e6))
c.prose(
    "a lead of $\\log 2 = <>$, and that happens one time in ten: $0.1 \\times 0.69 = <>$.",
    win,
    0.1 * 0.69,
)
c.prose(
    "and that costs $\\log(0.95/0.90) = <>$, nine times in ten: $0.9 \\times 0.054 = <>$.",
    math.log(0.95 / 0.90),
    0.9 * 0.054,
)
c.holds(
    f"10% wins by about 0.02 ({0.1 * win - 0.9 * math.log(0.95 / 0.9):.4f})",
    round(0.1 * win - 0.9 * math.log(0.95 / 0.9), 2) == 0.02,
)
c.holds(
    "for a million the best stake is a hair below 10%",
    0.0999 < 0.1 - 0.9 / (1e6 - 1) < 0.1,
)
c.prose(
    "With $o = 20$ the best stake is $0.3 - 0.7/19 = <>$, or about <>.",
    0.3 - 0.7 / 19,
    0.3 - 0.7 / 19,
    about=True,
)
# 10.3
c.holds(
    "$130/$90: three quarters of a piece, a loan of $67.50, a price of $7.50",
    30 / 40 == 0.75 and 0.75 * 90 == 67.5 and 75 - 67.5 == 7.5,
)
c.prose("so Kelly's stake is $p - q = 0.55 - 0.45 = <>$, or 10%.", 0.55 - 0.45)
c.holds(
    "10% in options is 50% in stocks",
    (20 + 90, 0 + 90) == (50 * 1.2 + 50, 50 * 0.8 + 50),
)
c.prose(
    "A dollar in stocks becomes $0.70 \\times 1.20 + 0.30 \\times 0.80 = <>$ dollars on average, an edge of <>. A dollar in options becomes $0.70 \\times 2 = <>$ dollars, an edge of <>.",
    0.7 * 1.2 + 0.3 * 0.8,
    0.7 * 1.2 + 0.3 * 0.8 - 1,
    0.7 * 2,
    0.7 * 2 - 1,
)
# 10.4
c.holds(
    "a = 25: borrow $37.50, pay $12.50, magnify 4 times",
    50 - 25 / 2 == 37.5 and 25 / 2 == 12.5 and 100 / 25 == 4,
)
for end, built, real in ((60, -10, 0), (130, 25, 30)):
    c.holds(
        f"the fund ends at ${end}: built {built}, real {real}",
        end / 2 - 40 == built and max(end - 100, 0) == real,
    )
c.prose(
    "In January <> our option cost <> for a fund of \\$100. How far did the Market expect the fund to move? The fund ended the year <> higher.",
    2023,
    100 * january.cost[2023],
    moves[2023],
    about=True,
)
c.prose(
    r"so the Market expected about <>. The fund moved by <>, a little further than that. The seller keeps the price and loses half of the move, $11.42 - 12.40 = <>$ dollars.",
    2 * 100 * january.cost[2023],
    100 * 0.248,  # the 24.8% of the exercise
    11.42 - 12.40,
    about=True,
)
c.holds(
    "2023: the exact cents too, with the strike of that January",
    round(100 * january.cost[2023] - 100 * moves[2023] / 2, 2) == -0.98
    and abs(deals[2023].strike / deals[2023].spot - 1) < 0.001,
)
# 10.5
c.prose(
    "$0.25 \\log 0.75 + 0.20 \\log 1 + 0.55 \\log 1.25 = <> + 0 + <> = <>$.",
    0.25 * math.log(0.75),
    0.55 * math.log(1.25),
    0.25 * math.log(0.75) + 0.55 * math.log(1.25),
)
c.prose("a part of $1.125/1.375 = <>$.", 1.125 / 1.375)
c.prose(
    "The mean is $0.25 \\times 1 + 0.20 \\times 1 + 0.55 \\times 0.818 = <>$, just the share that you put into stocks.",
    0.25 + 0.20 + 0.55 * 0.818,
)
c.holds(
    "and the share in stocks is 90%",
    abs(0.25 + 0.20 + 0.55 * 1.125 / 1.375 - 0.9) < 1e-12,
)
# 10.6
cheap = 100 * january.cost[2017]
c.prose("In January 2017 our option cost <> for a fund of \\$100.", cheap)
c.prose(
    "The move is twice the price, <>. The old bag moves the fund by <> on average, and the wilder one by <>.",
    2 * 6.04,
    move,
    16,
    about=True,
)
c.prose(
    "the option cost about <> more than its right price there.",
    6.04 / 5.57 - 1,
    about=True,
)
at_604 = answer(years, 0.0604)
c.prose(
    "with the old bag and an edge of <> it puts <> into options, <> into stocks, and <> into the savings account.",
    past / 2,
    at_604[2],
    at_604[1],
    at_604[0],
)
c.prose(
    "On average the insurance pays back $300{,}000/500 = <>$ dollars a year,",
    300_000 / 500,
)
c.prose(
    "so your growth rate is $0.002 \\log 0.25 = <>$ a year.", 0.002 * math.log(0.25)
)
c.prose(
    "so your growth rate is $\\log(399{,}000/400{,}000) = <>$.", math.log(399 / 400)
)
c.holds("the insurance grows faster", math.log(399 / 400) > 0.002 * math.log(0.25))
mistake = {
    row[0]: [float(v.strip("*").replace("−", "-")) for v in row[1:]]
    for row in c.table("tbl-mistake")
}
c.holds(f"tbl-mistake as read: {mistake}", len(mistake) == 3)
stay, wilder_ = zip(*mistake.values())
c.prose(
    "they get <> and not <>, so they give up <>. If they get wilder, they get <> and not <>, so they give up about <>.",
    stay[1],
    max(stay),
    max(stay) - stay[1],
    wilder_[1],
    max(wilder_),
    max(stock_row[1], option_row[1]) - five_row[1],
    about=True,
)
c.prose(
    "Without rounding, the two losses are <> and <>.)",
    max(stock_row[0], option_row[0]) - five_row[0],
    max(stock_row[1], option_row[1]) - five_row[1],
)
c.prose(
    "The two mistakes of the page cost <> and <>.",
    max(wilder_) - wilder_[0],
    max(stay) - stay[2],
)
c.holds(
    "5% in options has the smallest worst case",
    max(max(stay) - stay[1], max(wilder_) - wilder_[1])
    < min(
        max(max(stay) - stay[0], max(wilder_) - wilder_[0]),
        max(max(stay) - stay[2], max(wilder_) - wilder_[2]),
    ),
)
# 10.7
c.prose(
    "For the believer that is $\\log 25.37 / 18 = <>$, and for the holder $\\log 6.58 / 18 = <>$.",
    math.log(25.37) / 18,
    math.log(6.58) / 18,
)
s18 = float(january.savings[2018])
c.prose("into the savings account, which paid <> that year.", s18 - 1)
c.holds("the option of 2018 paid nothing", option[2018] == 0)
c.prose("The 45% grew to $0.45 \\times 1.0197 = <>$ dollars", 0.45 * s18)
c.prose("So the believer lost <> in this year.", 1 - 0.45 * s18, about=True)
c.prose(
    "they would have kept $0.70 \\times 1.0197 = <>$ dollars, a loss of <>.",
    0.70 * s18,
    1 - 0.70 * s18,
    about=True,
)
c.prose(
    "so after three years you have $0.95^3 = <>$ dollars. With 20% you have $0.8^3 = <>$ dollars,",
    0.95**3,
    0.8**3,
)
# 10.8 and the three sentences repeat numbers that are checked above; make sure that they repeat them exactly
for said in (
    "a dollar in the option became \\$1.75 on average, and nothing five times.",
    "Eighteen slips are too few to know your chance of winning or the best stake: they leave the best stake anywhere from 9% to 81%.",
    "In a bag of 8,264 years cut from 34 real ones the option is worth \\$5.57 and costs \\$8,",
    "the best stake of the 18 Januaries is 48%",
    "they lost 54% of their money in one year.",
):
    c.holds(f"repeated as checked: {said[:50]}", said in c.text)

# --- the end ------------------------------------------------------------------------------------------------
links = [part for part in c.raw.split("](../")[1:]]
slugs = [part.split("/")[0] for part in links if not part.startswith("../series/")]
c.holds(
    f"every page that Part 10 links to exists ({len(set(slugs))} pages)",
    all((REPO / "posts" / s / "index.qmd").exists() for s in set(slugs)),
)
CLOSER = "Never. Mind. The. Prize. Ask. What. The. Price. Expects."
c.holds("the closer has 9 words", CLOSER in c.text and len(CLOSER.split()) == 9)

# --- 10.8: how much of your money belongs in an option ----------------------------------------------------
c.prose(
    "An option that costs <> for a fund of \\$100 pays for a move of <>, twice its price.",
    8,
    2 * 8,
)
c.prose("For the years since 1993 that is a move of about <> on average.", round(move))
c.holds("the bag of years begins in 1993", days.index[0].year == 1993)
pays_something = [(b / b.mean() * 1.047 > 1).mean() for b in (years, wild)]
c.prose(
    "In the 18 Januaries this chance was <>, and in the two bags of [Part 10.6](../favorable-games-worth-its-price/) it was <> and <>.",
    len(won) / 18,
    *pays_something,
    about=True,
)
c.prose(
    "When the fund moved by <> in a day, an option like ours moved by <> or <>. So <> of your money in options is a bet as large as <> to <> in stocks.",
    0.01,
    0.06,
    0.07,
    0.20,
    0.20 * 6,
    0.20 * 7,
)
c.prose(
    "The 18 Januaries said <>. With half the edge of the past, this stake shrinks your money in both bags.",
    top,
)
SIX = {
    "All in the savings account": np.array([1, 0, 0]),
    "100% in stocks": np.array([0, 1, 0]),
    "95% in stocks, 5% in options": np.array([0, 0.95, 0.05]),
    "10% in options, the rest in savings": np.array([0.90, 0, 0.10]),
    "20% in options, the rest in savings": np.array([0.80, 0, 0.20]),
    "48% in options, the rest in savings": np.array([0.52, 0, 0.48]),
}
six = {}
rows = c.table("tbl-six-splits")
c.holds("tbl-six-splits has these six rows", [row[0] for row in rows] == list(SIX))
for row in rows:
    split = SIX[row[0]]
    for k, b in enumerate((years, wild), 1):
        six[row[0], k] = rate_in(b, split)
        c.cell(f"tbl-six-splits {row[0]}: growth {k}", six[row[0], k], row[k])
    least = []
    for b in (years, wild):
        moved = b / b.mean() * 1.047
        least.append(
            100 * (np.column_stack([np.ones(len(b)), moved, call_of(b)]) @ split).min()
        )
    printed_worst = row[3].split(", or ")
    if len(printed_worst) == 1:
        c.holds(
            f"tbl-six-splits {row[0]}: one worst year for both",
            abs(least[0] - least[1]) < 1e-9,
        )
    for a, b in zip(least, printed_worst):
        c.cell(f"tbl-six-splits {row[0]}: the worst year", a, b, about=True)
c.holds(
    "tbl-six-splits: stocks are the best row in the old bag, 20% in options in the wilder one",
    max(SIX, key=lambda name: six[name, 1]) == "100% in stocks"
    and max(SIX, key=lambda name: six[name, 2])
    == "20% in options, the rest in savings",
)
floor = {name: min(six[name, 1], six[name, 2]) for name in SIX}
c.prose(
    'And with <> in options, the "very few" of rule 5, you are never the best, but you grow at <> a year or more in both bags, and no other split in the table does that.',
    0.05,
    floor["95% in stocks, 5% in options"],
    about=True,
)
c.holds(
    "tbl-six-splits: 5% in options has the best worst case, also as printed",
    max(floor, key=floor.get) == "95% in stocks, 5% in options"
    and sorted(round(v, 3) for v in floor.values())[-2] < 0.024,
)
c.holds(
    "tbl-six-splits: 48% shrinks your money in both bags",
    max(six["48% in options, the rest in savings", k] for k in (1, 2)) < 0,
)
FORTY8 = "48% in options, the rest in savings"
c.holds(
    "the last row of tbl-six-splits is rule 4's 48%",
    rows[-1][0] == FORTY8
    and "4. **Don't take your stake from a good run of years.** The 18 Januaries said 48%."
    in c.text
    and "The last row is rule 4. With 48% your money shrinks in both bags." in c.text,
)
# the gambler in the middle after 34 years is the median of 34 independent years, and that is not exp(34 x rate)
middle = {}
for k, b in enumerate((years, wild), 1):
    logs = np.log(
        np.column_stack([np.ones(len(b)), b / b.mean() * 1.047, call_of(b)])
        @ SIX[FORTY8]
    )
    middle[k] = [
        100
        * math.exp(
            np.median(
                np.random.default_rng(seed).choice(logs, size=(100_000, 34)).sum(axis=1)
            )
        )
        for seed in (1961, 2026)
    ]
    middle[k].append(100 * math.exp(34 * six[FORTY8, k]))
c.holds(
    f"48% for 34 years, the years as they were: the middle holds between 5 and 6 cents ({min(middle[1]):.2f} to {max(middle[1]):.2f})",
    all(5 < v < 6 for v in middle[1]),
)
c.holds(
    f"48% for 34 years, wilder years: a little under half a dollar ({min(middle[2]):.1f} to {max(middle[2]):.1f} cents)",
    all(44 < v < 50 for v in middle[2]),
)
c.holds(
    "10.8 says where the gambler in the middle is after 34 years",
    "After 34 years the gambler in the middle holds between 5 and 6 cents for every dollar of a saver, or a little under half a dollar if the years were wilder."
    in c.text,
)
# the lighter page (2026-12-25): the rules are tried on the table, and the lab's world is built in dollars
STOCKS, TWENTY, FIVE = (
    "100% in stocks",
    "20% in options, the rest in savings",
    "95% in stocks, 5% in options",
)
c.holds(
    "tbl-six-splits tries six splits, as the sentence above it says",
    len(SIX) == 6 and "@tbl-six-splits tries six splits in both bags." in c.text,
)
c.prose(
    "Your edge is <>: you believe that stocks gain that much more than the savings account in an average year, half of what the past has shown. The option costs <>.",
    past / 2,
    100 * 0.08,
)
c.holds(
    "the table's edge of 4.7% is half of the past's, and its option costs $8 of $100",
    abs(past / 2 - 0.047) < 0.0005
    and math.isclose(
        rate_in(years, SIX[STOCKS]), np.log(years / years.mean() * 1.047).mean()
    )
    and math.isclose(
        call_of(years).mean() * 0.08,
        np.maximum(years / years.mean() * 1.047 - 1, 0).mean(),
    ),
)
too_many = six[STOCKS, 1] - six[TWENTY, 1]
printed6 = {
    row[0]: row for row in rows
}  # the cells of tbl-six-splits as the page prints them
too_few = six[TWENTY, 2] - six[STOCKS, 2]
c.prose(
    "Too many options: with <> you grow at <> a year if the years stay as they were, <> behind stocks alone.",
    SIX[TWENTY][2],
    six[TWENTY, 1],
    too_many,
)
c.prose(
    "Stocks alone: you grow at <> if the years get wilder, only <> behind the <>.",
    six[STOCKS, 2],
    too_few,
    SIX[TWENTY][2],
)
c.holds(
    "rule 5 on the table: too many options is a costlier mistake than stocks alone, also with the printed rates",
    too_many > too_few
    and round(num(printed6[STOCKS][1]) - num(printed6[TWENTY][1]), 3) == 0.038
    and round(num(printed6[TWENTY][2]) - num(printed6[STOCKS][2]), 3) == 0.015
    and max(SIX, key=lambda name: six[name, 1]) == STOCKS
    and max(SIX, key=lambda name: six[name, 2]) == TWENTY
    and "Between our two bags, too many options was a costlier mistake than stocks alone."
    in c.text
    and "So compare the two mistakes of rule 5." in c.text,
)
c.holds(
    "rule 1 on its own example: $8 pays for a much larger move than the years since 1993 made",
    2 * 8 > 1.3 * move
    and "So \\$8 pays for a much larger move than those years made." in c.text,
)
c.holds(
    "one threshold in rule 1, in the bold line and in the last section, and the last section keeps the doubter's condition",
    "If the price pays for a much larger move than you expect, leave the option alone."
    in c.text
    and "nothing if the price pays for a much larger move than you expect, and if you can't tell, none or very few.**"
    in c.text
    and "An option can have a place in your split. But if you don't trust a large edge, it has none when its price pays for a much larger move than the years will bring."
    in c.text
    and means[0.047][1].tolist() == [0, 1, 0],
)
worst_of = {}
for name in (STOCKS, TWENTY, FIVE):
    worst_of[name] = [
        100
        * (
            np.column_stack([np.ones(len(b)), b / b.mean() * 1.047, call_of(b)])
            @ SIX[name]
        ).min()
        for b in (years, wild)
    ]
c.prose(
    "With <> in options and the rest in savings, no year leaves you less than <>, and this split is the best one if the years get wilder.",
    SIX[TWENTY][2],
    min(worst_of[TWENTY]),
)
c.prose(
    "Next to <> in stocks, <> in options leave <> in the worst year, where stocks alone leave <>: the stocks fall as before, and the options are gone as well.",
    SIX[FIVE][1],
    SIX[FIVE][2],
    worst_of[FIVE][0],
    worst_of[STOCKS][0],
    about=True,
)
c.holds(
    "next to stocks, 5% in options make the worst year worse in both bags: the stocks fall as before, and the options are gone",
    all(a < b for a, b in zip(worst_of[FIVE], worst_of[STOCKS]))
    and all(
        math.isclose(a, SIX[FIVE][1] * b)
        for a, b in zip(worst_of[FIVE], worst_of[STOCKS])
    )
    and "But the insurance covers only the options' own money." in c.text,
)
c.holds(
    "rule 2: winning means that the option pays anything at all, as on 10.2",
    "*Winning* means that the option pays anything at all." in c.text
    and "*Winning* means here that the bet pays anything at all." in c.text,
)
# the small world of the lab, in dollars
ends, chances3 = np.array([75, 100, 125]), np.array([0.25, 0.20, 0.55])
begin = np.array([20, 70, 10])
c.prose("You start with <> in savings, <> in stocks and <> in options.", *begin)
have = begin[0] + begin[1] * ends / 100 + begin[2] * np.maximum(ends - 100, 0) / 10
c.holds(
    "the lab's world in dollars: $72.50, $90 and $132.50, the factors 0.725, 0.90 and 1.325",
    np.allclose(have, [72.5, 90, 132.5])
    and "$20 + 87.50 + 25 = 132.50$ dollars, so the year multiplies your money by 1.325."
    in c.text
    and "$20 + 70 + 0 = 90$ dollars, and your factor is 0.90." in c.text
    and "$20 + 52.50 + 0 = 72.50$ dollars, and your factor is 0.725." in c.text
    and "At the end of the year it costs \\$75 with a chance of 25%, \\$100 with 20%, or \\$125 with 55%."
    in c.text
    and "An option costs \\$10. It pays \\$25 if the fund ends at \\$125, and nothing otherwise."
    in c.text,
)
# the best share of the option in the lab's world, from the three ends and their chances
grid = np.arange(0, 0.80, 0.0001)


def lab_rates(stocks, chances=chances3, price=10.0):
    """The growth rate at every share of the option on the grid; the rest is in savings, or a loan."""
    pays = np.maximum(ends - 100, 0) / price
    factor = (1 - stocks - grid[:, None]) + stocks * ends / 100 + grid[:, None] * pays
    return np.log(factor) @ chances


def top_of(rates):
    return float(grid[np.argmax(rates)])


def below_from(rates):
    """The first whole percent from which the curve stays below 0."""
    whole = rates[::100]
    first = int(np.argmax(whole < 0))
    assert (whole[first:] < 0).all() and (whole[:first] >= 0).all()
    return float(grid[::100][first])


next_to, alone = lab_rates(0.70), lab_rates(0.0)
c.prose(
    "Its top is at <>, and from <> on it is below 0.",
    top_of(next_to),
    below_from(next_to),
    about=True,
)
c.prose("(From <> on the lab lends you what is missing.)", 1 - begin[1] / 100)
c.prose(
    "So next to <> of stocks, <> in options grow fastest.",
    begin[1],
    top_of(next_to),
    about=True,
)
c.prose(
    "The top moves to <>, and the curve is below 0 from <> on.",
    top_of(alone),
    below_from(alone),
    about=True,
)
c.prose(
    "Next to <> of stocks the option deserves only <>, because the option and the stocks win in the same years.",
    begin[1],
    top_of(next_to),
    about=True,
)
c.holds(
    "the split of 10.5 grows at 0.053, and the lab's curve at 10% agrees",
    abs(float(chances3 @ np.log(have / 100)) - next_to[1000]) < 1e-12
    and round(float(next_to[1000]), 3) == 0.053,
)
# the warning before the lab: every fact in it, and what it concludes
lab_edge = float(chances3 @ ends) / 100 - 1
c.prose(
    "Stocks gain <> in an average year, where the table had <>.",
    lab_edge,
    past / 2,
)
even = np.array([0.40, 0.20, 0.40])
c.prose(
    "And the option is not dear: with <> each for a rise and a fall, it would pay back just its <> on average.",
    even[0],
    float(even @ np.maximum(ends - 100, 0)),
)
c.holds(
    "40% each for a rise and a fall is the lab's world without an edge: the quiet year keeps its 20%, and the fund ends at $100 on average",
    math.isclose(float(even @ ends), 100)
    and even[1] == chances3[1]
    and even[0] == even[2]
    and math.isclose(even.sum(), 1),
)
c.holds(
    "the fund of the lab falls by a quarter at most, and the page says so",
    ends.min() == 75
    and "You know its chances, and how deep the fund can fall: by a quarter." in c.text,
)
doubter = np.array([0.306, 0.20, 0.494])  # the same ends, with the table's edge of 4.7%
dear = 10 / means[0][0]  # as dear as the table's option: $8 for what is worth $5.57
c.holds(
    "the lab finds larger shares than rule 5's very few, and less of an edge or a dear option would shrink them",
    min(top_of(next_to), top_of(alone)) > SIX[FIVE][2] + 0.05
    and math.isclose(float(doubter @ ends) / 100 - 1, 0.047)
    and top_of(lab_rates(0.70, doubter)) < top_of(next_to) - 0.05
    and top_of(lab_rates(0.0, doubter)) < top_of(alone) - 0.05
    and top_of(lab_rates(0.70, price=dear)) == 0
    and top_of(lab_rates(0.0, price=dear)) == 0
    and "This world is kinder than the years of the table." in c.text
    and 'So the lab finds larger shares for the option than the "none, or very few" of rule 5.'
    in c.text,
)
c.prose(
    "So after four years your dollar is $0.725 \\times 0.725 \\times 1.325 \\times 0.90 = <>$ dollars, and the option has paid once.",
    0.725 * 0.725 * 1.325 * 0.90,
)
c.prose(
    "Your chance of winning is $p = <>$, and a winning dollar becomes $o = <>$ dollars, so $f^*(p, o) = (po - 1)/(o - 1) = <>/<> = <>$.",
    0.55,
    2.5,
    0.55 * 2.5 - 1,
    2.5 - 1,
    (0.55 * 2.5 - 1) / (2.5 - 1),
)
c.holds(
    "the option alone: the formula's 25% is the top of the lab's curve, below the chance of winning, 55%, and far below it",
    abs(top_of(alone) - (0.55 * 2.5 - 1) / (2.5 - 1)) < 1e-4
    and (0.55 * 2.5 - 1) / (2.5 - 1) < 0.55 / 2
    and "That is below your chance of winning, as rule 2 demands, and far below it."
    in c.text,
)
c.holds(
    "eighteen slips don't fix the chance of winning either: give or take more than 20 points",
    1.96 * math.sqrt(13 / 18 * 5 / 18 / 18) > 0.20 and len(won) == 13,
)
kit = (REPO / "series/favorable-games/widgets/playkit.js").read_text()
c.holds(
    "the lab follows 100 gamblers and you are number 1, as the lab's own caption says",
    "The lab follows 100 gamblers, and you are gambler number 1." in c.text
    and "After the rules, a lab plays a small world with a hundred gamblers, and you are one of them."
    in c.text
    and "Then a hundred gamblers split their money between savings, stocks and an option, and you are one of them."
    in c.text
    and "for each of 100 gamblers" in kit
    and "for you, gambler number 1" in kit,
)
c.holds(
    "the world with two ends is the one of 10.3, where the letter a is how far the fund can rise or fall",
    "in the world with two ends a stake $f$ in options and $5f$ in stocks are the same function of $N_n$"
    in c.text
    and "in the world with two ends: how many dollars the fund can rise or fall"
    in c.text,
)


page108 = c.posts[-1].read_text()


def box_of(label):
    """The text of the box with this label on 10.8."""
    return page108.split("::: {#" + label, 1)[1].split("\n:::\n", 1)[0]


c.holds(
    "10.8 has four closed boxes: one with a line for each of the seven pages so far, and three more",
    c.posts[-1].parent.name == "favorable-games-press-play-10"
    and page108.count('collapse="true"') == 4
    and len(re.findall(r"^\d+\. ", box_of("seven-lines"), re.M)) == len(PAGES) - 1 == 7
    and "This closed box has one line for each page so far." in page108
    and "Three more closed boxes: the letters that Part 10 added, a table with six of its random variables, and six things that the table's formulas hide."
    in page108
    and "Closed boxes at the end hold Part 10 in seven lines, its letters, and a table of its random variables."
    in page108,
)
c.holds(
    "the table of 10.8 has six random variables, and the box after it has six things",
    len(c.table("tbl-rv")) == 6
    and len(re.findall(r"^- \*\*", box_of("six-things"), re.M)) == 6,
)


# --- tbl-rv: the random variables and their distributions (2026-12-19) ---------------------------
def mean_sd(values, chances):
    mean = sum(v * w for v, w in zip(values, chances))
    return mean, math.sqrt(sum(v * v * w for v, w in zip(values, chances)) - mean**2)


c.cell("tbl-rv: slips", len(january), "18")
c.cell("tbl-rv: slips that say $0", int((january.option == 0).sum()), "5")
c.holds(
    "tbl-rv: \\$0 has the chance 5/18",
    "(Five slips say \\$0, so the option pays nothing with the chance 5/18.)" in c.text,
)
c.cell("tbl-rv: the largest option slip", january.option.max(), "4.29")
c.cell("tbl-rv: mean of the option's dollar", january.option.mean(), "1.75")
c.cell("tbl-rv: sd of the option's dollar", january.option.std(ddof=0), "1.34")
c.cell("tbl-rv: the smallest stocks slip", january.stocks.min(), "0.66")
c.cell("tbl-rv: the largest stocks slip", january.stocks.max(), "1.32")
c.cell("tbl-rv: mean of the stocks' dollar", january.stocks.mean(), "1.13")
c.cell("tbl-rv: sd of the stocks' dollar", january.stocks.std(ddof=0), "0.17")
world = [0.25, 0.20, 0.55]
world_stocks, world_options = [0.75, 1.0, 1.25], [0.0, 0.0, 2.5]
c.cell("tbl-rv: small world, stocks, mean", mean_sd(world_stocks, world)[0], "1.075")
c.cell("tbl-rv: small world, stocks, sd", mean_sd(world_stocks, world)[1], "0.21")
c.cell("tbl-rv: small world, options, mean", mean_sd(world_options, world)[0], "1.375")
c.cell("tbl-rv: small world, options, sd", mean_sd(world_options, world)[1], "1.24")
world_factor = [0.2 + 0.7 * s + 0.1 * o for s, o in zip(world_stocks, world_options)]
for value, printed in zip(world_factor, ("0.725", "0.90", "1.325")):
    c.cell(f"tbl-rv: the factor {printed}", value, printed)
c.cell("tbl-rv: the factor, mean", mean_sd(world_factor, world)[0], "1.09")
c.cell("the means add", 0.2 * 1 + 0.7 * 1.075 + 0.1 * 1.375, "1.09")
c.cell("tbl-rv: the factor, sd", mean_sd(world_factor, world)[1], "0.27")
c.cell(
    "the sd if stocks and options were independent",
    math.hypot(
        0.7 * mean_sd(world_stocks, world)[1], 0.1 * mean_sd(world_options, world)[1]
    ),
    "0.19",
)
world_logs = [math.log(v) for v in world_factor]
for value, printed in zip(world_logs, ("−0.322", "−0.105", "0.281")):
    c.cell(f"tbl-rv: the log {printed}", value, printed.replace("−", "-"))
log_mean, log_sd = mean_sd(world_logs, world)
c.cell("tbl-rv: the log factor, mean", log_mean, "0.053")
c.cell("tbl-rv: the log factor, variance", log_sd**2, "0.069")
c.cell("tbl-rv: the log factor, sd", log_sd, "0.26")
c.cell("tbl-rv: the factor, variance", mean_sd(world_factor, world)[1] ** 2, "0.071")
c.cell(
    "tbl-rv: small world, stocks, variance",
    mean_sd(world_stocks, world)[1] ** 2,
    "0.044",
)
c.holds(
    "the ceiling on the coin of Part 1: 0.6 - 0.4/1 = 0.2",
    "$0.6 - 0.4/1 = 0.2$" in c.text and math.isclose(L.long_shot(0.6, 2), 0.2),
)
# An option on a fund that ends at 100 + a or 100 - a: half a piece and a loan of 50 - a/2.
for a, times in ((10, 10), (20, 5), (40, 2.5)):
    cost = 50 - (50 - a / 2)
    c.holds(f"a = {a}: the option costs a/2", math.isclose(cost, a / 2))
    for p in (0.45, 0.55, 0.6):
        stocks_edge = p * (1 + a / 100) + (1 - p) * (1 - a / 100) - 1
        option_edge = p * a / cost - 1
        c.holds(
            f"a = {a}, p = {p}: the option's edge is p - q, {times} times the stocks'",
            math.isclose(option_edge, 2 * p - 1)
            and math.isclose(option_edge, times * stocks_edge),
        )
c.holds(
    "the three magnifications are in the post: the $50 of stocks over the price",
    "For \\$5 the calm option holds \\$50 in stocks, ten times its price. Ours holds five times its price, and the wild one two and a half times."
    in c.text
    and [50 / (a / 2) for a in (10, 20, 40)] == [10, 5, 2.5],
)
c.cell("the square root of 18", math.sqrt(18), "4.24")
c.cell("sd of the mean of 18 slips", january.option.std(ddof=0) / math.sqrt(18), "0.32")
c.cell("the same from the printed numbers", 1.34 / 4.24, "0.32")
c.cell("years of days in the big bag", 8516 / 252, "34", about=True)
c.holds("the big bag has one year for nearly every day", 8516 - 252 == 8264)


# --- the reader's review of the split (split-part10-reader.md) ------------------------------------
# 10.5: the best stake with stocks and a loan alone, finding 22
three = np.array(
    [[1, 0.75, 0.0], [1, 1.0, 0.0], [1, 1.25, 2.5]]
)  # the small world of 10.5
grid = np.arange(0, 3.0001, 0.005)
alone = []
for x in ((0.35, 0.2, 0.45), (0.3, 0.2, 0.5), (0.25, 0.2, 0.55), (0.2, 0.2, 0.6)):
    rates = np.array(x) @ np.log(1 + np.outer(three[:, 1] - 1, grid))
    alone.append(round(float(grid[np.argmax(rates)]), 3))
c.holds(f"stocks and a loan alone: {alone}", alone == [0.5, 1.0, 1.5, 2.0])
c.prose("the best stake would be <>, <>, <> and <> for the four edges.)", *alone)
# 10.6: the wilder bag, finding 7
stretch = found["wilder_bag"]["times"]
c.prose("and move it <> times as far from the average log as it was.", stretch)
toy = np.array([0.6, 0.9, 1.1, 1.3, 1.5])
log_toy = np.log(toy)
by_hand = np.exp(log_toy.mean() + stretch * (log_toy - log_toy.mean()))
by_hand = by_hand / by_hand.mean() * toy.mean()
c.holds(
    "the recipe in words is the one of favgames.leaps.wilder",
    np.allclose(by_hand, L.wilder(toy, stretch)),
)
# 10.8: the spread of the factor if stocks and options were independent, finding 37
small = np.array([0.25, 0.20, 0.55])
var_stocks = small @ three[:, 1] ** 2 - (small @ three[:, 1]) ** 2
var_option = small @ three[:, 2] ** 2 - (small @ three[:, 2]) ** 2
c.cell("the variance of stocks in the small world", var_stocks, "0.044")
c.cell("the variance of options in the small world", var_option, "1.55")
c.prose(
    r"would give $\sqrt{0.7^2 \times 0.044 + 0.1^2 \times 1.55} = <>$.",
    math.sqrt(0.49 * var_stocks + 0.01 * var_option),
)
c.holds(
    "the same from the printed numbers",
    round(math.sqrt(0.49 * 0.044 + 0.01 * 1.55), 2) == 0.19,
)

# --- the second pass: as the years go on (2026-12-21) ------------------------------------------------
# Every number of the new sections "As the years go on" and "As the bets go on", their tables
# {#tbl-n}, the lab steps, the new exercises 5 and the new lines of 10.8. Worked out here from
# the caches with numpy and scipy, without the tables that nkit.js carries; widgets/check_nlab.mjs
# checks the labs' tiles against the same numbers.
from scipy.optimize import brentq  # noqa: E402
from scipy.stats import binom, norm  # noqa: E402

LOG10 = math.log(10)
SCI = re.compile(r"(\d+(?:\.\d+)?) \\times 10\^\{?([−-]?\d+)\}?")


def tables_n():
    """Every pipe table captioned {#tbl-n}, in page order: one each on 10.1 to 10.7."""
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


def sci_holds(what, log10v, printed):
    """Printed holds one m x 10^e, and it is the number whose log10 is log10v."""
    m = SCI.search(printed)
    ok = False
    if m:
        e = math.floor(log10v)
        ok = (
            e == int(m[2].replace("−", "-"))
            and abs(10 ** (log10v - e) - float(m[1])) <= 0.05 + 1e-9
        )
    c.holds(f"{what}: {printed}, computed 10^{log10v:.4f}", ok)


def money_cell(what, log_value, cell):
    r"""A cell such as ×1.14, \$0.68, ×11,096 or $\times 2.2 \times 10^{16}$, from the natural log."""
    if "times 10" in cell:
        sci_holds(what, log_value / LOG10, cell)
    else:
        printed = cell.replace("$", "").replace("×", "").replace("\\", "").strip()
        c.cell(what, math.exp(log_value), printed, about=True)


def chance_cell(what, p_ahead, p_behind, cell):
    """A chance printed as 0.79, as 1.4 x 10^-4, or as 1 - 2.1 x 10^-5."""
    if cell.startswith("$1 - "):
        sci_holds(what, math.log10(p_behind), cell)
    elif "times 10" in cell:
        sci_holds(what, math.log10(p_ahead), cell)
    else:
        c.cell(what, p_ahead, cell, about=True)


def first_n(log_at, limit, start=1):
    """The first whole n at which log_at(n) is above limit."""
    n = start
    while log_at(n) <= limit:
        n += 1
    return n


def counted(n, a, b, p):
    """P(N a + (n - N) b > 0) and P(<= 0), with N ~ Binomial(n, p): ahead, as a function of N_n."""
    h = np.arange(n + 1)
    up = h * a + (n - h) * b > 0
    pmf = binom.pmf(h, n, p)
    return float(pmf[up].sum()), float(pmf[~up].sum())


TBL = tables_n()
c.holds("seven tables {#tbl-n}, one on each of 10.1 to 10.7", len(TBL) == 7)
NS = {0: (1, 3, 10, 18), 1: (10, 30, 100, 1000), 2: (10, 30, 100, 1000)}
NS |= {3: (1, 10, 100, 1000), 4: (10, 100, 1000, 10000), 5: (10, 34, 100, 1000)}
NS |= {6: (18, 50, 100, 1000)}
for k in NS:
    c.holds(
        f"10.{k + 1} tbl-n has five columns of values", all(len(r) == 7 for r in TBL[k])
    )

# --- 10.1: all in, year after year, from the bag of the 18 Januaries ---
SLIP = option.to_numpy()
V = stocks.to_numpy()
c.holds(
    "10.1: the bag holds 18 slips, 13 of them paid",
    len(SLIP) == 18 and (SLIP > 0).sum() == 13,
)
EO, P1, EV, MU1 = SLIP.mean(), (SLIP > 0).mean(), V.mean(), np.log(V).mean()
PAID = SLIP[SLIP > 0].mean()
MID1 = np.median(SLIP)
c.prose(r"so $\mathbb{E}[Z_n] = \mathbb{E}[O]^n = <>^n$.", EO, about=True)
c.prose("It is 1 with the chance $p = 13/18 = <>$.", 13 / 18, about=True)
c.prose("P(Z_n > 0) = P(N_n = n) = p^n = <>^n .", P1, about=True)
c.prose("After 3 years, $(13/18)^3 = <>$.", (13 / 18) ** 3, about=True)
c.prose(
    r"turned a dollar into $1.75 \times 18/13 = <>$ dollars on average.",
    1.75 * 18 / 13,
    about=True,
)
c.holds("10.1: a paying slip makes 2.42 of a dollar on average", round(PAID, 2) == 2.42)
c.prose(
    r"\mathbb{E}[Z_n] = P(N_n = n) \times 2.42^n = <>^n \times <>^n = <>^n .",
    P1,
    PAID,
    EO,
    about=True,
)
c.holds("10.1: 0.722 x 2.42 is 1.75 again", round(0.722 * 2.42, 2) == 1.75)
c.prose("In the worst year, 2008, it was <>.", V.min(), about=True)
c.holds("10.1: the worst year of stocks is 2008", int(stocks.idxmin()) == 2008)
c.prose(r"The mean grows like $\mathbb{E}[V]^n = <>^n$.", EV, about=True)
c.prose(
    r"$\mu = \mathbb{E}[\log V] = <>$, in every year, so they hold $e^{n\mu} = <>^n$.",
    MU1,
    math.exp(MU1),
    about=True,
)
c.prose(
    "After 18 years that is ×<>, just what a dollar in stocks became in the 18 real years",
    math.exp(18 * MU1),
    about=True,
)
c.holds(
    "10.1: e^(18 mu) is the product of the 18 slips",
    math.isclose(math.exp(18 * MU1), V.prod()),
)
t = TBL[0]
for j, n in enumerate(NS[0]):
    money_cell(f"10.1 tbl-n option mean, n = {n}", n * math.log(EO), t[0][2 + j])
    c.cell(f"10.1 tbl-n holds anything, n = {n}", P1**n, t[1][2 + j], about=True)
    if n == 1:
        money_cell("10.1 tbl-n option middle, n = 1", math.log(MID1), t[2][2])
    else:
        c.holds(
            f"10.1 tbl-n option middle, n = {n}: $0",
            t[2][2 + j] == "\\$0" and P1**n < 0.5,
        )
    money_cell(f"10.1 tbl-n stocks mean, n = {n}", n * math.log(EV), t[3][2 + j])
    money_cell(f"10.1 tbl-n stocks middle, n = {n}", n * MU1, t[4][2 + j])
c.holds("10.1: half hold anything at 2 years, fewer at 3", P1**2 >= 0.5 > P1**3)
c.prose(
    r"$\mathbb{E}[O] = <>$, $p = 13/18$, $\mathbb{E}[V] = <>$ and $\mu = <>$.",
    EO,
    EV,
    MU1,
    about=True,
)
c.prose(
    "In a single year the mean and the middle slip of the option both happen to be about \\$<>.",
    EO,
    about=True,
)
c.holds("10.1: the middle slip is about 1.75 too", round(MID1, 2) == 1.75)
c.prose("(The gambler in the middle happens to hold the same <>.)", MID1)
c.prose(
    "All in the option, a dollar becomes \\$<> on average, and <> of the gamblers hold anything.",
    EO,
    P1,
    about=True,
)
c.prose(
    "The average is ×<>, but the chance of holding anything has fallen to <>.",
    EO**3,
    P1**3,
    about=True,
)
c.prose(
    "The average is ×<>, and the chance of holding anything is <>. If you are all in stocks, no slip takes everything, and the gambler in the middle holds ×<>.",
    EO**18,
    P1**18,
    math.exp(18 * MU1),
    about=True,
)
c.prose(
    "Of the <> slips, <> paid something. So a year pays something with a chance of $13/18$, or <>.",
    len(SLIP),
    (SLIP > 0).sum(),
    P1,
    about=True,
)
c.prose(
    r"After three years the chance of that is $(13/18)^3 = <>$. After ten years it is <>, and after 18 years <>.",
    P1**3,
    P1**10,
    P1**18,
    about=True,
)
c.prose(
    "After $n$ years it is $<>^n$, so after 18 years a dollar has become <> on average.",
    EO,
    EO**18,
    about=True,
)
c.holds(
    "10.1: of 1,000 gamblers about three have anything left",
    round(1000 * P1**18) == 3
    and "of 1,000 gamblers only about three have anything left" in c.text,
)
WORLD_GDP = 1.17e14  # what the whole world produced in 2025, as in widgets/nkit.js
c.prose(
    r"Go on to <> years, and the average is more than everything that the whole world produced in 2025, its GDP of about \$<> trillion.",
    math.ceil(math.log(WORLD_GDP) / math.log(EO)),
    WORLD_GDP / 1e12,
)
c.holds(
    "10.1: after 58 years about 50 of 8 billion hold anything, and nobody could pay them",
    48 < 8e9 * P1**58 < 53
    and 8e9 * EO**58 > WORLD_GDP
    and "If 8 billion people played, about 50 of them would still hold anything"
    in c.text,
)
c.prose(
    r"A January like 2013 multiplies it by $0.5 + 0.5 \times 4.29 = <>$.",
    0.5 + 0.5 * 4.29,
)
c.holds(
    "10.1: half in the option, an empty January halves the money", 0.5 + 0.5 * 0 == 0.5
)
c.prose(
    "After 14 years it is $0.722^{14} = <>$, still above 1%, and after 15 years it is $0.722^{15} = <>$.",
    0.722**14,
    0.722**15,
    about=True,
)
c.holds(
    "10.1: the exact chance crosses 1% between 14 and 15 years", P1**14 > 0.01 > P1**15
)
c.holds(
    "10.1: 1.75^15 is about $4,400",
    round(EO**15, -2) == 4400 and round(1.75**15, -2) == 4400,
)
c.prose("but the chance of holding anything shrinks like $<>^n$.", P1, about=True)

# --- 10.2: the long shot, bet again and again ---
P2, O2 = 0.1, 100
Q2 = 1 - P2
longshots = c.table("tbl-longshots")
c.holds(
    f"10.2: the third row of tbl-longshots is a prize of $100 at a chance of 10% ({longshots[2]})",
    longshots[2][0] == "\\$100" and "a chance of 10%" in c.text,
)


def mu2(f, o=O2):
    return P2 * math.log1p((o - 1) * f) + Q2 * math.log1p(-f)


def cut2(f, o=O2):
    return -math.log1p(-f) / (math.log1p((o - 1) * f) - math.log1p(-f))


def ahead2(n, f, o=O2):
    return counted(n, math.log1p((o - 1) * f), math.log1p(-f), P2)


def kelly2(o):
    return P2 - Q2 / (o - 1)


c.prose(
    "After 10 bets <> of the gamblers have not won once, and after 22 bets still <>.",
    Q2**10,
    Q2**22,
    about=True,
)
c.prose(
    "@tbl-n compares a stake of <>, close to Kelly's <>, with a stake of <>.",
    0.09,
    kelly2(O2),
    0.5,
    about=True,
)
t = TBL[1]
for j, n in enumerate(NS[1]):
    for r, f in ((0, 0.09), (3, 0.5)):
        money_cell(
            f"10.2 tbl-n mean f = {f}, n = {n}",
            n * math.log1p((P2 * O2 - 1) * f),
            t[r][2 + j],
        )
        money_cell(f"10.2 tbl-n middle f = {f}, n = {n}", n * mu2(f), t[r + 1][2 + j])
        chance_cell(
            f"10.2 tbl-n ahead f = {f}, n = {n}", *ahead2(n, f), t[r + 2][2 + j]
        )
    chance_cell(f"10.2 tbl-n no win yet, n = {n}", Q2**n, 1 - Q2**n, t[6][2 + j])
c.holds("10.2: c is below p at 9% and above it at 50%", cut2(0.09) < P2 < cut2(0.5))
c.prose(
    r"With a stake of 9%, $\mu(0.09; 0.1, 100) = <>$ and $c(0.09; 100) = <>$; with a stake of 50%, $\mu(0.5; 0.1, 100) = <>$ and $c(0.5; 100) = <>$.",
    mu2(0.09),
    cut2(0.09),
    mu2(0.5),
    cut2(0.5),
    about=True,
)
c.prose(
    "With a stake of 50%, a win multiplies your money by <>, so its mean grows like $<>^n$.",
    1 + (O2 - 1) * 0.5,
    1 + (P2 * O2 - 1) * 0.5,
)
c.holds(
    "10.2: after 20 bets the middle at 50% holds less than a cent",
    math.exp(20 * mu2(0.5)) < 0.01,
)
c.holds(
    "10.2: at a stake of 50%, the middle holds less than a cent after 20 bets",
    math.exp(20 * mu2(0.5)) < 0.01
    and "After 20 bets they hold less than a cent of their dollar." in c.text,
)
CEIL2 = brentq(mu2, 0.2, 0.9)
c.prose("Here, anything up to <>.", CEIL2, about=True)
c.holds(
    "10.2: a prize of a million keeps Kelly's stake below 10% and lets 50% grow",
    kelly2(1e6) < 0.1 and mu2(0.5, 1e6) > 0,
)
c.holds(
    "10.2: a prize of a million: the stake of 50% grows in the middle, so the tile turns",
    mu2(0.5, 1e6) > 0 > mu2(0.5),
)
c.prose(
    "The gambler in the middle holds ×<>. The chance of being ahead is <>, and the chance that no bet has won yet is <>.",
    math.exp(10 * mu2(0.09)),
    ahead2(10, 0.09)[0],
    Q2**10,
    about=True,
)
c.prose(
    r"the gambler in the middle holds $<> \times 10^{-101}$ of their dollar, and the chance of being ahead falls to $<> \times 10^{-7}$.",
    10 ** (1000 * mu2(0.5) / LOG10 + 101),
    ahead2(1000, 0.5)[0] * 1e7,
    about=True,
)
c.prose(
    "But Kelly's stake is <>, still below 10%, the chance of winning.",
    kelly2(1e6),
    about=True,
)
c.prose(
    "After 13 bets it is $0.95^{13} = <>$, and after 14 bets it is $0.95^{14} = <>$.",
    0.95**13,
    0.95**14,
    about=True,
)
c.prose(
    "Fourteen losses with a stake of 4% leave $0.96^{14} = <>$ of your dollar",
    0.96**14,
    about=True,
)
c.holds("10.2: 0.565 is a little more than half", 0.5 < 0.96**14 < 0.6)

# --- 10.3: the small world, year after year ---


def mu3(f, p):
    return p * math.log1p(f) + (1 - p) * math.log1p(-f)


def cut3(f):
    return -math.log1p(-f) / (math.log1p(f) - math.log1p(-f))


def ahead3(n, f, p):
    return counted(n, math.log1p(f), math.log1p(-f), p)


c.holds(
    "10.3: f in options and 5f in stocks: 1 + 0.2 (5f) = 1 + f",
    all(math.isclose(1 + 0.2 * 5 * f, 1 + f) for f in (0.1, 0.2, 0.5)),
)
t = TBL[2]
for j, n in enumerate(NS[2]):
    for r, f in ((0, 0.2), (3, 0.5)):
        money_cell(
            f"10.3 tbl-n mean f = {f}, n = {n}", n * math.log1p(0.2 * f), t[r][2 + j]
        )
        money_cell(
            f"10.3 tbl-n middle f = {f}, n = {n}", n * mu3(f, 0.6), t[r + 1][2 + j]
        )
        chance_cell(
            f"10.3 tbl-n ahead f = {f}, n = {n}", *ahead3(n, f, 0.6), t[r + 2][2 + j]
        )
c.prose(
    r"With 20% in options, $\mu(0.2; 0.6) = <>$ and $c(0.2) = <>$; with 50%, $\mu(0.5; 0.6) = <>$ and $c(0.5) = <>$.",
    mu3(0.2, 0.6),
    cut3(0.2),
    mu3(0.5, 0.6),
    cut3(0.5),
    about=True,
)
BRINK3 = brentq(lambda f: mu3(f, 0.6), 0.1, 0.9)
c.prose(
    "at about <> in options, which is about <> in stocks.",
    BRINK3,
    5 * BRINK3,
    about=True,
)
c.holds(
    "10.3: with no edge, mu(f) = log(1 - f^2)/2",
    all(math.isclose(mu3(f, 0.5), 0.5 * math.log(1 - f * f)) for f in (0.1, 0.2, 0.7)),
)
c.prose(
    "With 20% in options, the gambler in the middle holds <> cents of their dollar after 100 years, and the chance of being ahead is <>.",
    100 * math.exp(100 * mu3(0.2, 0.5)),
    ahead3(100, 0.2, 0.5)[0],
    about=True,
)
c.prose(
    "The gambler in the middle holds ×<>, and the chance of being ahead is <>.",
    math.exp(10 * mu3(0.2, 0.6)),
    ahead3(10, 0.2, 0.6)[0],
    about=True,
)
c.prose(
    r"That is the same as <> in stocks, and it is too much. The gambler in the middle holds $\times <> \times 10^{-15}$.",
    5 * 0.5,
    math.exp(1000 * mu3(0.5, 0.6)) * 1e15,
    about=True,
)
c.prose(
    r"The mean stays ×<>, but the gambler in the middle holds $\times <> \times 10^{-9}$ after 1,000 years.",
    1.0,
    math.exp(1000 * mu3(0.2, 0.5)) * 1e9,
    about=True,
)
c.prose(
    r"$\mu(0.1; 0.55) = 0.55 \log 1.1 + 0.45 \log 0.9 = <> - <> = <>$ a year.",
    0.55 * math.log(1.1),
    -0.45 * math.log(0.9),
    mu3(0.1, 0.55),
    about=True,
)
c.holds("10.3: Kelly's stake at 55% is 10%", math.isclose(0.55 - 0.45, 0.1))
c.prose("so $n = 0.693/0.00501 = <>$ and a bit", math.floor(0.693 / 0.00501))
c.prose(
    "the gambler in the middle passes twice their money after <> years.",
    first_n(lambda n: n * mu3(0.1, 0.55), math.log(2)),
)

# --- 10.4: the seller, year after year ---


def seller4(c4, w):
    return c4 - 5 * (1 - w) - 20 * w


def ahead4(n, c4, w):
    return counted(n, -(20 - c4), c4 - 5, w)


swing = c.table("tbl-swing")
c.holds(
    f"10.4: tbl-swing runs from a move of $10 to a move of $40 ({swing[0][0]}, {swing[-1][0]})",
    swing[0][0] == "\\$110 or \\$90" and swing[-1][0] == "\\$140 or \\$60",
)
c.holds(
    "10.4: the rule 10 - |x - 100|/2 leaves 5 in a quiet year and -10 in a wild one",
    10 - 10 / 2 == 5 and 10 - 40 / 2 == -10,
)
c.prose(
    r"the fund moves $\tfrac23 \times 10 + \tfrac13 \times 40 = <>$ dollars on average",
    20,
)
t = TBL[3]
for j, n in enumerate(NS[3]):
    for r, w in ((0, 0.25), (2, 0.4)):
        c.cell(f"10.4 tbl-n mean, w = {w}, n = {n}", n * seller4(10, w), t[r][2 + j])
        chance_cell(
            f"10.4 tbl-n ahead, w = {w}, n = {n}", *ahead4(n, 10, w), t[r + 1][2 + j]
        )
c.prose(
    r"With $p_{\text{wild}} = 1/4$ the fund moves \$<> on average, and with $p_{\text{wild}} = 2/5$ it moves \$<>.",
    10 + 30 * 0.25,
    10 + 30 * 0.4,
)
c.prose(
    "In a single year the seller is ahead with a chance of <>", ahead4(1, 10, 0.4)[0]
)
c.prose(
    r"The fund moves \$<> on average, less than the \$<> that the price pays for. The seller makes \$<> on average, and is ahead with a chance of <>.",
    17.5,
    20,
    seller4(10, 0.25),
    ahead4(1, 10, 0.25)[0],
)
c.prose(
    r"A quiet year moves the fund by <>, up or down, and leaves you $10 - 5 = <>$ dollars. A wild year moves it by <>, and leaves you $10 - 20 = <>$ dollars.",
    10,
    seller4(10, 0),
    40,
    seller4(10, 1),
)
c.holds(
    "10.4: two quiet years pay for one wild year, and then the fund moves $20 on average",
    2 * seller4(10, 0) + seller4(10, 1) == 0
    and abs(seller4(10, 1 / 3)) < 1e-12
    and math.isclose((2 * 10 + 40) / 3, 20)
    and "Then the fund moves by \\$20 on average, which is just twice your price."
    in c.text,
)
c.holds(
    "10.4: with one wild year in four the seller has the edge, and 60% lost in a wild year shrinks their money",
    seller4(10, 0.25) > 0
    and 0.75 * math.log(1 + 0.6 * 5 / 10) + 0.25 * math.log(1 - 0.6) < 0
    and "a wild year costs them 60% of their money" in c.text,
)
c.prose(
    "What if two years in five are wild? Then the fund moves by <> on average, and <> is too little. After one year you are ahead with a chance of <> all the same",
    10 + 30 * 0.4,
    10,
    ahead4(1, 10, 0.4)[0],
)
c.prose(
    "After 100 years your chance of being ahead is <>",
    ahead4(100, 10, 0.4)[0],
    about=True,
)
c.prose(
    r"Now the fund moves \$<> on average. The seller's mean is −\$<>, and the chance that they are ahead is $<> \times 10^{-6}$.",
    22,
    -1000 * seller4(10, 0.4),
    ahead4(1000, 10, 0.4)[0] * 1e6,
    about=True,
)
c.prose(
    r"It pays for a move of \$<>, more than the \$<> that comes. The seller's mean turns to \$<>, and they are ahead almost for sure.",
    24,
    22,
    1000 * seller4(12, 0.4),
    about=True,
)
c.holds("10.4: almost for sure", ahead4(1000, 12, 0.4)[1] < 2e-5)
c.prose(
    "A quiet year leaves the seller $12 - 5 = <>$ dollars, and a wild year $12 - 20 = <>$ dollars.",
    7,
    -8,
)
c.prose(
    r"On average that is $\tfrac23 \times 7 - \tfrac13 \times 8 = <>$ dollars a year, and \$<> in 100 years.",
    seller4(12, 1 / 3),
    100 * seller4(12, 1 / 3),
    about=True,
)
c.prose(
    r"The price of \$<> pays for a move of \$<>, and the years move \$<> on average.",
    12,
    24,
    10 + 30 / 3,
)

# --- 10.5: three counts ---
WORLD5 = np.array(
    [[1, 0.75, 0.0], [1, 1.0, 0.0], [1, 1.25, 2.5]]
)  # world was reused above
V5 = {name: WORLD5 @ split for name, split in same.items()}


def chances5(e):
    return np.array([0.4 - 2 * e, 0.2, 0.4 + 2 * e])


def growth5(p, v):
    return float(p @ np.log(v))


def ahead5(n, p):
    """P(sum_i N_i d_i > 0), the counts multinomial: N_2 binomial, then N_1 given N_2."""
    d = np.log(V5["stocks"] / V5["options"])
    k = np.arange(n + 1)  # N_2
    rest = n - k
    # N_1 d_1 + k d_2 + (rest - N_1) d_3 > 0, and d_1 < d_3, so N_1 < (k d_2 + rest d_3) / (d_3 - d_1)
    x = (k * d[1] + rest * d[2]) / (d[2] - d[0])
    top = np.minimum(np.ceil(x - 1e-12) - 1, rest)
    inner = np.where(top >= 0, binom.cdf(top, rest, p[0] / (p[0] + p[2])), 0.0)
    return float(binom.pmf(k, n, p[1]) @ inner)


P5 = chances5(0.025)
c.holds(
    "10.5: d_1 is below d_3, so the stocks lead falls with N_1",
    np.log(V5["stocks"] / V5["options"])[0] < np.log(V5["stocks"] / V5["options"])[2],
)
c.prose(
    "One holds 50% in stocks, so $v = (<>, <>, <>)$. The other holds 10% in options, so $v = (<>, <>, <>)$. With the chances $(<>, <>, <>)$ both have the mean factor <>, so both means are $<>^n$. But their gamblers in the middle grow at <> and at <> a year.",
    *V5["stocks"],
    *V5["options"],
    *P5,
    P5 @ V5["stocks"],
    P5 @ V5["options"],
    growth5(P5, V5["stocks"]),
    growth5(P5, V5["options"]),
    about=True,
)
D5 = np.log(V5["stocks"] / V5["options"])
M5 = float(P5 @ D5)
S5 = math.sqrt(P5 @ D5**2 - M5**2)
c.holds(
    "10.5: only the middle factor of the quotient is above 1",
    list(D5 > 0) == [False, True, False],
)
c.prose(
    "In logs the quotient gains <> a year on average, give or take <>.",
    M5,
    S5,
    about=True,
)
c.holds(
    f"10.5: the give-or-take is about 40 times the gain ({S5 / M5:.1f}, and 0.052/0.0013 = 40)",
    round(S5 / M5, -1) == 40
    and round(0.052 / 0.0013) == 40
    and "the give-or-take is about 40 times the gain" in c.text,
)
AHEAD5 = {n: ahead5(n, P5) for n in NS[4]}
t = TBL[4]
for j, n in enumerate(NS[4]):
    money_cell(
        f"10.5 tbl-n mean, n = {n}", n * math.log(P5 @ V5["stocks"]), t[0][2 + j]
    )
    money_cell(
        f"10.5 tbl-n stocks middle, n = {n}", n * growth5(P5, V5["stocks"]), t[1][2 + j]
    )
    money_cell(
        f"10.5 tbl-n options middle, n = {n}",
        n * growth5(P5, V5["options"]),
        t[2][2 + j],
    )
    c.cell(f"10.5 tbl-n stocks ahead, n = {n}", AHEAD5[n], t[3][2 + j], about=True)
c.prose(
    r"Their growth rates are $\mu(\vec\lambda; \vec p, o) = <>$ with stocks and <> with options.",
    growth5(P5, V5["stocks"]),
    growth5(P5, V5["options"]),
    about=True,
)
c.prose(
    "it is <> after 10 years and <> after 100.", AHEAD5[10], AHEAD5[100], about=True
)
c.holds(
    "10.5: stocks are ahead for 95 in 100 first at 4,168 years, about 4,200",
    ahead5(4167, P5) < 0.95 <= ahead5(4168, P5)
    and "Only after about 4,200 years" in c.text,
)
c.prose("The option's insurance costs only <> a year in logs", M5, about=True)
c.prose(
    "After 1,000 years, stocks are ahead of options for <> gamblers in 100.",
    100 * AHEAD5[1000],
    about=True,
)
c.prose(
    "The mean is ×<> for both, and the chance that stocks are ahead is <>.",
    (P5 @ V5["stocks"]) ** 10,
    AHEAD5[10],
    about=True,
)
c.prose(
    "The gambler in the middle with stocks holds ×<>, the one with options ×<>, and the chance that stocks are ahead is <>.",
    math.exp(1000 * growth5(P5, V5["stocks"])),
    math.exp(1000 * growth5(P5, V5["options"])),
    AHEAD5[1000],
    about=True,
)
P50 = chances5(0)
c.prose("The mean stays ×<>.", P50 @ V5["stocks"], about=True)
c.holds(
    "10.5: with no edge both middles shrink, the one with options faster",
    growth5(P50, V5["options"]) < growth5(P50, V5["stocks"]) < 0,
)
c.prose("and stocks are ahead with the chance <>.", ahead5(1000, P50), about=True)
c.prose("Its growth rate is <>. Starting from", rate, about=True)
c.prose(
    r"$e^{10 \times 0.0533} = e^{<>} = <>$ dollars.",
    10 * 0.0533,
    math.exp(0.533),
    about=True,
)
c.prose(
    r"$n \times 0.0533 = \log 10^6 = <>$, so $n = 13.82/0.0533 = <>$ and a bit.",
    math.log(1e6),
    math.floor(13.82 / 0.0533),
    about=True,
)
c.prose(
    "They pass a million dollars after <> years.",
    first_n(lambda n: n * rate, math.log(1e6)),
)

# --- 10.6: what a mistake costs over n years ---
BAG6 = L.years_of(days)
c.holds("10.6: 8,264 slips, the years of Part 10.6", len(BAG6) == 8264)
WILD6 = L.wilder(BAG6, L.times_for_price(BAG6, 1.0, 0.08))
SPLITS6 = {"stocks": np.array([0, 1, 0]), "five": np.array([0, 0.95, 0.05]), "opt20": np.array([0.8, 0, 0.2])}  # fmt: skip


def logs6(b, split, edge=0.047, price=0.08):
    moved = b / b.mean() * (1 + edge)
    call = np.maximum(moved - 1, 0) / price
    return np.log(np.column_stack([np.ones(len(b)), moved, call]) @ split)


def price6(b):
    return 100 * np.maximum(b / b.mean() - 1, 0).mean()


def gap6(b, better, worse):
    g = logs6(b, SPLITS6[better]) - logs6(b, SPLITS6[worse])
    return g.mean(), g.std()


M_OLD, S_OLD = gap6(BAG6, "stocks", "opt20")
M_WILD, S_WILD = gap6(WILD6, "opt20", "stocks")
c.holds("10.6: the costs are positive both ways", M_OLD > 0 and M_WILD > 0)
t = TBL[5]
for j, n in enumerate(NS[5]):
    z_old, z_wild = M_OLD * math.sqrt(n) / S_OLD, M_WILD * math.sqrt(n) / S_WILD
    money_cell(f"10.6 tbl-n old share, n = {n}", -n * M_OLD, t[0][2 + j])
    chance_cell(
        f"10.6 tbl-n old ahead, n = {n}", norm.cdf(z_old), norm.sf(z_old), t[1][2 + j]
    )
    money_cell(f"10.6 tbl-n wild share, n = {n}", -n * M_WILD, t[2][2 + j])
    chance_cell(
        f"10.6 tbl-n wild ahead, n = {n}",
        norm.cdf(z_wild),
        norm.sf(z_wild),
        t[3][2 + j],
    )
c.prose(
    "In the old bag the best split, 100% in stocks, gains <> a year on 20% in options, give or take <>. In the wilder bag the best split, 20% in options, gains <> a year on 100% in stocks, give or take <>.",
    M_OLD,
    S_OLD,
    M_WILD,
    S_WILD,
    about=True,
)
c.prose(
    "Too many options in years like the old ones costs <> a year, give or take <>. After 34 years, as long as our data, <> gamblers in 100 would see stocks ahead. Too few options in wilder years costs <> a year, give or take <>. After 34 years only <> in 100 would see the options ahead, and after 100 years still only <>.",
    M_OLD,
    S_OLD,
    100 * norm.cdf(M_OLD * math.sqrt(34) / S_OLD),
    M_WILD,
    S_WILD,
    100 * norm.cdf(M_WILD * math.sqrt(34) / S_WILD),
    100 * norm.cdf(M_WILD * 10 / S_WILD),
    about=True,
)
F_OLD = logs6(BAG6, SPLITS6["stocks"]).mean() - logs6(BAG6, SPLITS6["five"]).mean()
F_WILD = logs6(WILD6, SPLITS6["opt20"]).mean() - logs6(WILD6, SPLITS6["five"]).mean()
c.prose(
    "It gives up <> a year in the old bag and <> in the wilder one. So after 34 years its gambler in the middle holds <> of the best split's money in the old bag, and about two thirds in the wilder one.",
    F_OLD,
    F_WILD,
    math.exp(-34 * F_OLD),
    about=True,
)
c.holds(
    "10.6: two thirds, from the exact cost and from the printed 0.0116",
    abs(math.exp(-34 * F_WILD) - 2 / 3) < 0.01
    and abs(math.exp(-34 * 0.0116) - 2 / 3) < 0.01,
)
c.prose("The right price is \\$<>.", price6(BAG6), about=True)
# --- the fresh readers (2026-12-24): the seller, the condition on the quiet years, the turning point ---
c.prose("so they tell us no more than <> separate years would.)", len(days) // 252)
c.prose(
    "if the fund falls to <>, you lose $65/2 - 8 = <>$ dollars on an option that you sold for <>.",
    35,
    65 / 2 - 8,
    8,
)
c.holds(
    "10.6: in the old bag the seller has the edge, and no slip of it falls to $35",
    100 * np.abs(BAG6 / BAG6.mean() - 1).mean() < 16
    and 100 * (BAG6 / BAG6.mean()).min() > 40
    and 100 * (WILD6 / WILD6.mean() * 1.047).min() < 35.5,
)


def mistakes6(t, edge=0.047):
    """What too few and too many options cost, if the wilder bag is t times as wild."""
    w = L.wilder(BAG6, t)
    few = (logs6(w, SPLITS6["opt20"], edge) - logs6(w, SPLITS6["stocks"], edge)).mean()
    many = (
        logs6(BAG6, SPLITS6["stocks"], edge) - logs6(BAG6, SPLITS6["opt20"], edge)
    ).mean()
    return few, many


TURN6 = brentq(lambda t: mistakes6(t)[0] - mistakes6(t)[1], 1.47, 2.0)
turned = L.wilder(BAG6, TURN6)
c.prose(
    "From an average move of about <> on, too few options is the costlier mistake.)",
    100 * np.abs(turned / turned.mean() - 1).mean(),
    about=True,
)
c.holds(
    f"10.6: before that, too many options is the costlier one, over the whole range of the lab (turns at x{TURN6:.2f})",
    TURN6 > 1.6
    and all(mistakes6(t)[0] < mistakes6(t)[1] for t in (1.0, 1.2, 1.47, 1.6)),
)
c.prose(
    "(Without rounding, the two lose <> and <> a year against the stocks.)",
    M_OLD,
    F_OLD,
)
MU6 = {t6: {k: logs6(L.wilder(BAG6, t6) if t6 != 1 else BAG6, s).mean() for k, s in SPLITS6.items()} for t6 in (1, 1.47, 1.33)}  # fmt: skip
c.prose(
    "The gambler in the middle with 100% in stocks holds ×<>, the one with 20% in options ×<>, and the chance that stocks are ahead is <>.",
    math.exp(10 * MU6[1]["stocks"]),
    math.exp(10 * MU6[1]["opt20"]),
    norm.cdf(M_OLD * math.sqrt(10) / S_OLD),
    about=True,
)
c.prose(
    "After 34 years, as long as our data, it has left the gambler in the middle <> cents for every dollar of the best split. With the other mistake it is <> cents.",
    100 * math.exp(-34 * M_OLD),
    100 * math.exp(-34 * M_WILD),
    about=True,
)
M147, S147 = gap6(L.wilder(BAG6, 1.47), "stocks", "opt20")
c.prose(
    "The right price is \\$<>, nearly the \\$8 that the option costs. Now the gambler in the middle with options holds ×<> and the one with stocks ×<>. But the chance that stocks are ahead is still <>.",
    price6(L.wilder(BAG6, 1.47)),
    math.exp(34 * MU6[1.47]["opt20"]),
    math.exp(34 * MU6[1.47]["stocks"]),
    norm.cdf(M147 * math.sqrt(34) / S147),
    about=True,
)
c.prose(
    "The right price is \\$<>, a little less than the \\$8 that you pay. Now the two gamblers in the middle hold nearly the same, ×<> with stocks and ×<> with options.",
    price6(L.wilder(BAG6, 1.33)),
    math.exp(34 * MU6[1.33]["stocks"]),
    math.exp(34 * MU6[1.33]["opt20"]),
    about=True,
)
c.prose(
    "so $n = \\log 2 / 0.0378 = 0.693/0.0378 = <>$. After <> years",
    0.693 / 0.0378,
    first_n(lambda n: n * M_OLD, math.log(2)),
    about=True,
)
c.prose(
    "With 5% in options the loss is <> a year, so $n = 0.693/0.0045 = <>$ years.",
    F_OLD,
    0.693 / 0.0045,
    about=True,
)
c.holds(
    "10.6: more than eight times as long",
    154 / 18.3 > 8 and math.log(2) / F_OLD / (math.log(2) / M_OLD) > 8,
)

# --- 10.7: the test, from a bag of its own years ---
LEAD7 = {m: np.log(test["believer", m][0] / test["holder", m][0]) for m in MONTHS}
M7 = {m: v.mean() for m, v in LEAD7.items()}
S7 = {m: v.std() for m, v in LEAD7.items()}
Z95 = norm.ppf(0.95)


def sure7(m):
    return (Z95 * S7[m] / M7[m]) ** 2


def bell7(n, m):
    z = M7[m] * math.sqrt(n) / S7[m]
    return norm.cdf(z), norm.sf(z)


c.prose(
    r"Over the 18 slips, a term is <> on average, give or take <>. So by [Part 1.4](../favorable-games-growth-beats-luck/), the sum is $<>\,n$ on average, give or take $<>\sqrt{n}$.",
    M7[1],
    S7[1],
    M7[1],
    S7[1],
    about=True,
)
c.prose(
    r"holds $e^{<>\,n}$ times as much as the holder in the middle. After 18 years that is ×<>, which is just what really happened",
    M7[1],
    math.exp(18 * M7[1]),
    about=True,
)
c.holds(
    "10.7: e^(18 m) is the believer's end over the holder's, and e^(18 x 0.07495) prints the same",
    math.isclose(
        math.exp(18 * M7[1]),
        test["believer", 1][0].prod() / test["holder", 1][0].prod(),
    )
    and round(math.exp(18 * 0.07495), 2) == round(math.exp(18 * M7[1]), 2),
)
c.holds(
    "10.7: a year's give-or-take is more than four times the lead",
    4 < S7[1] / M7[1] < 5,
)
c.prose("So the bell curve gives the believer only <> after 18 years, and 95% after about <> years.", bell7(18, 1)[0], sure7(1), about=True)  # fmt: skip
c.prose(
    "In the April game the lead was only <> a year, give or take <>, and there 95% would take about <> years.",
    M7[4],
    S7[4],
    sure7(4),
    about=True,
)
c.holds(
    "10.7: the printed April numbers give 334 years too",
    round((Z95 * 0.260 / 0.0234) ** 2) == round(sure7(4)) == 334,
)
DEEP7 = test["believer", 1][0] < 0.5
c.holds(
    "10.7: one January year, 2018, lost more than half",
    DEEP7.sum() == 1 and january.index[DEEP7][0] == 2018,
)
c.prose(
    "That is <> after 18 years and <> after 50.",
    1 - (17 / 18) ** 18,
    1 - (17 / 18) ** 50,
    about=True,
)
t = TBL[6]
for j, n in enumerate(NS[6]):
    money_cell(f"10.7 tbl-n believer per holder, n = {n}", n * M7[1], t[0][2 + j])
    chance_cell(f"10.7 tbl-n believer ahead, n = {n}", *bell7(n, 1), t[1][2 + j])
    chance_cell(
        f"10.7 tbl-n a deep year, n = {n}",
        1 - (17 / 18) ** n,
        (17 / 18) ** n,
        t[2][2 + j],
    )
c.prose(
    "A year's log lead of the believer over the holder is <> on average, with a standard deviation of <>,",
    M7[1],
    S7[1],
    about=True,
)
c.prose(
    "The believer in the middle holds ×<> for every dollar of the holder, and the chance that the believer is ahead is <>. To be 95% sure takes about <> years.",
    math.exp(18 * M7[1]),
    bell7(18, 1)[0],
    sure7(1),
    about=True,
)
c.prose(
    "the believer's lead over the holder now grows by <> a year on average, give or take <>.",
    M7[1],
    S7[1],
    about=True,
)
c.prose(
    "After 18 years they are ahead with a chance of <>. The chance goes to 1 as the years go on, but it takes about <> years until it is 95%. In the April game the lead was smaller. There it takes about <> years.",
    bell7(18, 1)[0],
    sure7(1),
    sure7(4),
    about=True,
)
c.prose(
    "In 50 years you draw it at least once with a chance of <>.",
    1 - (17 / 18) ** 50,
    about=True,
)
c.prose(
    "If the believer's money grew as in the January game year after year, then after about <> years one dollar would be worth more than everything that the whole world produced in 2025, its GDP of about \\$<> trillion.",
    math.log(WORLD_GDP) / np.log(test["believer", 1][0]).mean(),
    WORLD_GDP / 1e12,
    about=True,
)
c.prose(
    "The lead is only <> a year, so the believer holds ×<>, and the chance is <>. To be 95% sure takes about <> years.",
    M7[4],
    math.exp(18 * M7[4]),
    bell7(18, 4)[0],
    sure7(4),
    about=True,
)
c.prose(
    "The lead is <> a year, the chance is <>, and to be 95% sure takes about <> years.",
    M7[10],
    bell7(18, 10)[0],
    sure7(10),
    about=True,
)
c.prose(
    "In the October game the believer's log lead over the holder was <> a year on average, give or take <>.",
    M7[10],
    S7[10],
    about=True,
)
c.prose(
    r"so $\sqrt{n} = 0.576/0.077 = <>$, and $n$ is about <> years.",
    0.576 / 0.077,
    (0.576 / 0.077) ** 2,
    about=True,
)
c.holds(
    "10.7: about three times as long as the test", round((0.576 / 0.077) ** 2 / 18) == 3
)
c.holds(
    "10.7 summary: the believer would need about 50 years for 95%",
    round(sure7(1)) == 50
    and "the believer would need about 50 years to be ahead with a chance of 95%"
    in c.text,
)

# --- 10.8: the new bullet and the new letters ---
c.holds(
    "10.8: stocks need about 4,200 years, the believer about 50",
    "stocks need about 4,200 years to be ahead of options for 95 gamblers in 100"
    in c.text
    and "the believer about 50 years to be ahead of the holder" in c.text,
)
c.prose("while the mean grows like $<>^n$", EO, about=True)

# --- the notation pass (Ravi, 2026-12-21) -----------------------------------------------
# Every page says who decides what, a letters column holds symbols only, and no old form is left.
for snippet in (
    "z_n(N_{n,1}, N_{n,2}, N_{n,3}; \\vec\\lambda, o)",
    "$o$ without subscripts stands for all the $o_{ij}$ together, the menu.",
    "**Who decides what.** You decide one thing: to put all your money into the option",
    "**Who decides what.** You decide the stake $f$. The bet gives the chance $p$",
    "**Who decides what.** The seller decides to sell, every year,",
    "**Who decides what.** In the real game the believer chose a new split every January,",
    "These are the counts $N_{n,1}, \\ldots, N_{n,18}$ of",
):
    c.prose(snippet)
for old in (
    "\\\\mu\\(f\\)",
    "\\\\sigma\\(f\\)",
    "g\\(N_n\\)",
    "(?<![a-z_\\\\])g\\(h\\)",
    "g\\^\\*",
    "\\\\mu\\(0\\.\\d+\\)",
    "\\\\mu\\(f\\^\\*\\)",
    "f\\^\\* = p - q",
    "\\\\boldsymbol\\\\lambda",
    "\\$c\\$ is",
    "> c\\\\,n",
    "f\\^\\* = \\(po",
    "a number \\$c\\$",
):
    c.holds(f"no Part 10 page writes {old}", not re.search(old, c.raw))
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
