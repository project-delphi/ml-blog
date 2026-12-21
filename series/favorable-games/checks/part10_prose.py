"""Recompute the numbers that Part 10 writes by hand.

.venv-favorable-games/bin/python series/favorable-games/checks/part10_prose.py [-v]

The bets come from cache/leaps-bets.csv (one row for each option) and the years from
cache/sp500-days.csv.gz. The dollar prices of single options, the splits of the test and the
prices of January 2013 come from cache/leaps.json, which favgames.runs.leaps_years writes.
The numbers under the lab are checked by widgets/check_part10.mjs.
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
c.prose("Buy one every January, and five of the <> end at nothing.", len(january))
c.holds("five of them", (option == 0).sum() == 5)
c.prose("But on average a dollar becomes <>.", option.mean())
c.prose("gave you only <> for a dollar.", 0.6 * 2)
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
c.prose(
    "The option of 2013 cost <> for a fund of <>, which is <> for a fund of \\$100.",
    lucky.ask,
    lucky.spot,
    100 * lucky.ask / lucky.spot,
)
c.prose(
    "Counted like this, our <> options cost \\$8 on average.",
    len(january),
)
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
    and "your edge is 0.1." in c.text
    and "$0.1/10 = 1\\%$" in c.text,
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
c.prose("<> of them were wins, which is <>, and the best stake was <>.", len(won), len(won) / 18, top, about=True)  # fmt: skip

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
c.prose("Here the right price is <>.", 0.5 * 20)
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
    "In January <>, in the middle of a great crisis, it cost <>.",
    2009,
    100 * january.cost[2009],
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
    "After this crash they are <> short, and after this jump they are <> short. After a quiet year <> are left for them.",
    -seller[50],
    -seller[140],
    seller[100],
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
    "The option costs <>, but in these years it pays only <> on average. So <> would be the right price, and at <> you pay far too much.",
    8,
    8 * means[0][0],
    8 * means[0][0],
    8,
)
c.prose("If you believe in an edge of <>, the mean has to be <>.", 0.02, 1.02)
c.prose("The row with <> is the one for the doubter of", past / 2)
c.prose(
    "Here \\$1 in options becomes <> on average, and \\$1 in stocks only <>.",
    means[0.047][0],
    1.047,
)
c.holds("with 4.7% everything is in stocks", means[0.047][1].tolist() == [0, 1, 0])
times = L.times_for_price(years, 1.0, 0.08)
c.holds(f"about one and a half times as large ({times:.2f})", 1.42 < times < 1.55)
wild = L.wilder(years, times)
c.holds("in the wilder bag $8 is the right price", abs(bag(0, wild)[0] - 1) < 1e-3)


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
    "Let the option cost <>, its right price, and ask the program again, with the same bag and the same edge of <>. Now it puts <> into options, and it leaves the other <> in the savings account.",
    100 * RIGHT,
    past / 2,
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
    "you get <> and not <>. This mistake costs you <>.",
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
    quiet_price < 100 * january.cost[2018] < 100 * RIGHT
    and "A low price is no bargain if the Market expects a quiet year, and the Market is right."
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
c.prose("The lab has the prices of all <> options", len(pd.read_csv(L.BETS)))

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
c.prose("The pair costs $10 - 6 = <>$ dollars.", 4)
c.prose("The break-even chance is the price divided by the prize, $4/10 = <>$.", 0.4)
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
c.prose(
    "so the \\$8 option pays back $8 \\times 0.70 = <>$ dollars on average.", 8 * 0.70
)
c.prose(
    "With the unrounded mean, <>, it is \\$<>, the right price of this page.",
    means[0][0],
    8 * means[0][0],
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
    "18 slips leave the best stake anywhere from 9% to 81%.",
    "In a bag of 8,264 years cut from 34 real ones the option is worth \\$5.57 and costs \\$8,",
    "the best stake of the 18 Januaries is 48%",
    "they lost 54% of their money in one year.",
):
    c.holds(f"repeated as checked: {said[:50]}", said in c.text)

# --- the end ------------------------------------------------------------------------------------------------
links = [part for part in c.raw.split("](../")[1:]]
slugs = [part.split("/")[0] for part in links if not part.startswith("../series/")]
edition = REPO / "series/favorable-games/edition/index.qmd"
c.holds(
    "the edition is linked, and each of its five sections names the part that unpacks it",
    "](../../series/favorable-games/edition/)" in c.raw
    and len(re.findall(r"^## \d\. ", edition.read_text(), flags=re.M))
    == edition.read_text().count("[Unpacked in [Part")
    == 5,
)
ten = c.raw[c.raw.index("## Ten parts in ten sentences") :].split(
    "If you want to go on from here"
)[0]
ten_slugs = re.findall(r"\]\(\.\./(favorable-games-[a-z0-9-]+)/\)", ten)
c.holds(
    f"the ten sentences link the first pages of the nine other parts ({len(ten_slugs)})",
    len(ten_slugs) == len(set(ten_slugs)) == 9,
)
c.holds(
    f"every page that Part 10 links to exists ({len(set(slugs))} pages)",
    all((REPO / "posts" / s / "index.qmd").exists() for s in set(slugs)),
)
c.prose("It has only <> pages,", 78 - 65 + 1)
c.holds("the closer has 10 words", "Bet. What. You. Know. Keep. Enough. To. Play. Again. Tomorrow." in c.text)  # fmt: skip


# --- tbl-rv: the random variables and their distributions (2026-12-19) ---------------------------
def mean_sd(values, chances):
    mean = sum(v * w for v, w in zip(values, chances))
    return mean, math.sqrt(sum(v * v * w for v, w in zip(values, chances)) - mean**2)


c.cell("tbl-rv: slips", len(january), "18")
c.cell("tbl-rv: slips that say $0", int((january.option == 0).sum()), "5")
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
c.holds("tbl-rv: the three logs are printed", "−0.322, −0.105 and 0.281" in c.raw)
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
    "the three magnifications are in the post",
    "ten times for the calm fund, five times for ours, and two and a half times for the wild one"
    in c.text,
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

c.finish()
