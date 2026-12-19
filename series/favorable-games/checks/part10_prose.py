"""Recompute the numbers that Part 10 writes by hand.

.venv-favorable-games/bin/python series/favorable-games/checks/part10_prose.py [-v]

The bets come from cache/leaps-bets.csv (one row for each option) and the years from
cache/sp500-days.csv.gz. The dollar prices of single options, the splits of the test and the
prices of January 2013 come from cache/leaps.json, which favgames.runs.leaps_years writes.
The numbers under the lab are checked by widgets/check_part10.mjs.
"""

import json
import math
from types import SimpleNamespace

import numpy as np
import pandas as pd
from favgames import leaps as L
from favgames import sp500 as S
from favgames.paths import CACHE
from prosecheck import REPO, Checker, num

np.seterr(divide="ignore")
c = Checker("favorable-games-spy-leaps")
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
c.prose("one piece of our stock fund from Part 9 costs <>.", lucky.spot)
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
    "the ceiling in letters: 0.1 - 0.9/(o - 1), for every row",
    r"\frac{0.1\,o - 1}{o - 1} \;=\; 0.1 - \frac{0.9}{o - 1}" in c.text
    and all(
        math.isclose(0.1 - 0.9 / (num(row[0]) - 1), L.long_shot(0.1, num(row[0])))
        for row in c.table("tbl-longshots")
    ),
)
c.prose("For a prize of <> it is $0.1 - 0.9/19 = 0.1 - 0.047$,", 20)
c.prose("and that is <>.", round(0.1 - 0.047, 3))
c.holds("0.9/19 is 0.047", round(0.9 / 19, 3) == 0.047)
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
built, real = c.table("tbl-insurance")
for k, end in enumerate([num(x) for x in header("tbl-insurance")[1:]], 1):
    c.cell(f"tbl-insurance {end}: built", end / 2 - 40, built[k])
    c.cell(f"tbl-insurance {end}: real", max(end - 100, 0), real[k])
c.prose(
    "The fund has crashed to <>, so your half is worth <>. But you owe <>, and you have to find another <>.",
    50,
    25,
    40,
    15,
)
c.prose("Your own option leaves you <>, and the real one leaves you nothing.", 10)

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
c.prose("In Part 9 we had <> days. Take any <> of them in a row", len(days), 252)
c.prose("Our program finds <> such years", len(years))
c.prose(
    "In this bag, stocks have an edge of <> a year. (In Part 9 it was <>.",
    past,
    days.extra.mean() * 252,
)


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
c.prose("The options come in only in the last three rows, from <> on.", 0.06)
c.prose("you get back only <> cents for your dollar.", 100 * means[0][0], about=True)
c.prose("On average it pays <>, and it costs <>.", 8 * means[0][0], 8)
c.prose("If you believe in an edge of <>, the mean has to be <>.", 0.02, 1.02)
c.prose(
    "With an edge of <>, a dollar in options still brings back less than a dollar.",
    0.03,
)
c.holds("less than a dollar at 3%", means[0.03][0] < 1)
c.prose("The row with <> is the one for a careful gambler.", past / 2)
c.prose(
    "Here \\$1 in options becomes <> on average, and \\$1 in stocks only <>.",
    means[0.047][0],
    1.047,
)
c.holds("with 4.7% everything is in stocks", means[0.047][1].tolist() == [0, 1, 0])
times = L.times_for_price(years, 1.0, 0.08)
c.prose("^[<> times, counted in logs from the middle of all the years.]", times)
wild = L.wilder(years, times)
c.holds("in the wilder bag $8 is the right price", abs(bag(0, wild)[0] - 1) < 1e-3)
c.prose(
    "with an edge of <>. It puts <> into options, it leaves <> in the savings account",
    past / 2,
    bag(0.047, wild)[1][2],
    bag(0.047, wild)[1][0],
)
c.holds("and it buys no stocks", bag(0.047, wild)[1][1] == 0)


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
c.holds(
    "on average you win a little more",
    0 < 0.95 * 1.047 + 0.05 * call_of(years).mean() - 1.047 < 0.005,
)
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
c.prose("In January 2018 it cost only <>.", 100 * january.cost[2018])
cheap_split = best(
    np.column_stack(
        [
            np.ones(len(years)),
            years / years.mean() * 1.047,
            call_of(years, january.cost[2018]),
        ]
    ),
    np.full(len(years), 1 / len(years)),
)
c.prose(
    "For this price the program puts <> into options, even with the old bag and an edge of <>.",
    cheap_split[2],
    past / 2,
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
    "stocks are the smaller mistake",
    option_row[1] - stock_row[1] < stock_row[0] - option_row[0],
)
c.holds(
    "5% in options: a little worse in the old bag, a little better in the wilder one",
    0 < stock_row[0] - five_row[0] < 0.006 and 0 < five_row[1] - stock_row[1] < 0.006,
)
worst = {
    name: (b / b.mean() * 1.047).min() - 1
    for name, b in (("old", years), ("new", wild))
}
c.holds(
    f"the worst year of the old bag: {worst['old']:.3f}", abs(worst["old"] + 0.5) < 0.01
)
c.prose("the worst year takes away <> of them.", -worst["new"], about=True)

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
c.prose("the program put <> of their money into it.", test["believer", 1][1][k, 1])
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
c.prose("On average the doubter had <> in options.", doubter.mean(), about=True)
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
seen = []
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
    seen.append(
        (1 - sum(split)) * row["savings"] + split[0] * row["stocks"]
    )  # the option ended at nothing
c.prose("the past showed an edge of <>.", early["edges"][0], about=True)
c.prose(
    "So the program puts <> of the believer's money into options. A year later it is <>, and then <>.",
    *(split[1] for split in early["splits"]),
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

quotes = {int(k): v for k, v in found["prices_of_2013"]["prices"].items()}
c.prose(
    "the option with the strike <> cost <>, and the one with the strike <> cost <>.",
    140,
    quotes[140],
    150,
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
c.prose(
    "we worked out the usual move of a year from single days, and it was <>.",
    days.extra.std() * math.sqrt(252),
)
c.prose("The real years in our bag move only <>,", np.log(years).std())
rng = np.random.default_rng(21)
factors = ((1 + days.bill + days.extra) / (1 + days.bill)).to_numpy()
made = np.concatenate(
    [rng.choice(factors, (2_000, 252)).prod(axis=1) for _ in range(20)]
)
worth = np.maximum(made / made.mean() - 1, 0).mean()
c.prose(
    "Then the option pays <> on average without an edge, and not <>.",
    100 * single["option"],
    8 * means[0][0],
)
c.holds(
    f"40,000 other years of single days: {100 * worth:.2f}",
    abs(100 * worth - 7.36) < 0.12,
)
c.prose("And with an edge of <> the program still buys none.", past / 2)
made_split = best(
    np.column_stack([np.ones(len(made)), made / made.mean() * 1.047, call_of(made)]),
    np.full(len(made), 1 / len(made)),
)
c.holds(
    f"no options with years of single days ({made_split.tolist()})",
    single["half"][1] == 0 and made_split[2] == 0,
)
c.prose("You have to take <> at once.", 100)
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

# --- the end ------------------------------------------------------------------------------------------------
links = [part for part in c.raw.split("](../")[1:]]
slugs = [part.split("/")[0] for part in links]
c.holds(
    f"nine links to the other parts, and all of them exist ({len(slugs)})",
    len(slugs) == 9 and all((REPO / "posts" / s / "index.qmd").exists() for s in slugs),
)
c.prose("It has only <> pages.", 78 - 65 + 1)
c.holds("the closer has 10 words", "Bet. What. You. Know. Keep. Enough. To. Play. Again. Tomorrow." in c.text)  # fmt: skip

c.finish()
