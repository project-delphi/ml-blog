"""Recompute the numbers that Part 8 writes by hand.

.venv-favorable-games/bin/python series/favorable-games/checks/part8_prose.py [-v]

The horse race and the five bets are worked out here. The numbers about the electricity bets are
recomputed from cache/elec-bets.csv.gz (one row per bet) where that is possible, and otherwise
read from cache/elec-bets.json, which favgames.runs.elec_bets writes.
"""

import json
import math
import re
from itertools import product

import numpy as np
import pandas as pd
from favgames import elec as E
from favgames.paths import CACHE
from prosecheck import Checker, num
from scipy.optimize import brentq, minimize_scalar
from scipy.special import gammaln, logsumexp
from scipy.stats import binom as binom_dist
from scipy.stats import norm

PAGES = (
    "favorable-games-boosted-trees",
    "favorable-games-log-loss",
    "favorable-games-electricity",
    "favorable-games-too-sure",
    "favorable-games-check-the-chances",
    "favorable-games-bet-half",
    "favorable-games-press-play-8",
)
c = Checker(*PAGES)
log = math.log

# --- the race ------------------------------------------------------------------------------
P = np.array([0.5, 0.3, 0.2])
ODDS = np.array([2.0, 4.0, 4.0])


def growth(split, odds=ODDS, p=P):
    s = np.asarray(split, float)
    with np.errstate(divide="ignore"):
        return float((p * np.log(s / s.sum() * odds)).sum())


splits = ((0, 100, 0), (40, 50, 10), (100 / 3,) * 3, (50, 30, 20))
for row, split in zip(c.table("tbl-splits"), splits, strict=True):
    name = row[0]
    if "each" in name:
        c.cell(f"tbl-splits {name}: the bets", split[0], name.split()[0])
    else:
        c.holds(
            f"tbl-splits {name}: the bets",
            [num(v) for v in name.split(", ")] == list(split),
        )
    for horse, cell, value in zip("ABC", row[1:4], np.array(split) * ODDS, strict=True):
        c.cell(f"tbl-splits {name}: {horse} wins", value, cell, about=True)
    if split[0] == 0:
        c.holds(
            "everything on Byte goes broke",
            row[4] == "you go broke" and growth(split) == -math.inf,
        )
    else:
        c.cell(f"tbl-splits {name}: growth rate", growth(split), row[4])
c.holds(
    "Byte is the only horse with an edge",
    [p * o > 1 for p, o in zip(P, ODDS)] == [False, True, False],
)
c.prose(r"A dollar on Byte brings back $0.3 \times 4 = <>$ dollars on average", 0.3 * 4)
c.holds(
    "a dollar on Ada brings back 1 dollar, on Cobol 80 cents",
    np.allclose(P * ODDS, [1, 1.2, 0.8])
    and "On Ada it is 1 dollar, and on Cobol only 80 cents." in c.text,
)
c.prose("Byte loses <> of the races", 0.7)
c.prose(r"= 0 + <> - <> = <>", 0.3 * log(1.2), -0.2 * log(0.8), growth((50, 30, 20)))
best = max(
    ((a, b, 100 - a - b) for a, b in product(range(1, 99), repeat=2) if a + b < 100),
    key=growth,
)
c.holds("no other split in whole percent grows faster", best == (50, 30, 20))
best = max(
    ((a, b, 100 - a - b) for a, b in product(range(1, 99), repeat=2) if a + b < 100),
    key=lambda s: growth(s, np.array([2, 4, 10])),
)
c.holds(
    "and with odds of 10 on Cobol it is still the best",
    best == (50, 30, 20)
    and "If the bookmaker pays 10 for Cobol and not 4, you still put 20% of your money on Cobol."
    in c.text,
)

# the two heaps
pocket, real = np.array([40, 20, 20]), np.array([10, 10, 0])
c.holds("the two heaps are the split", (pocket + real).tolist() == [50, 30, 20])
c.holds("the first heap always comes back", (pocket * ODDS).tolist() == [80] * 3)
c.holds("and it is the Market's chances", np.allclose(pocket / 80, 1 / ODDS))
c.holds(
    "the $10 on Ada are worth it: without them the growth rate is lower",
    growth(pocket + np.array([0, 20, 0])) < growth((50, 30, 20)),
)
c.holds(
    "when Ada wins, the real bet comes back whole",
    real[0] * ODDS[0] == real.sum() == 20
    and "When Ada wins, your \\$10 on Byte are lost. But then Ada pays you \\$20, and that makes up for the loss."
    in c.text,
)
c.prose(
    "To get one dollar back whoever wins, you pay <> cents for Ada, <> for Byte and <> for Cobol. Together that is one dollar",
    *(100 / ODDS),
)
c.holds("no cut: the break-even chances add up to 1", abs((1 / ODDS).sum() - 1) < 1e-12)

# one dollar more
c.holds(
    "2% of 50, 3.33% of 30, 5% of 20",
    np.allclose(100 / np.array([50, 30, 20]), [2, 3.3333, 5], atol=1e-3),
)
c.holds("each is worth 1%", np.allclose(P * 100 / np.array([50, 30, 20]), 1))
c.prose("So the dollar brings you <> on Ada and only <> on Cobol.", 0.015, 0.006)
c.holds(
    "3% more on every horse, times 50% and 20%", np.allclose(P * 3, [1.5, 0.9, 0.6])
)
c.holds(
    "the log lies below its tangent at 1",
    all(log(x) <= x - 1 for x in np.linspace(0.01, 9, 400)),
)

# the coin as a race
c.prose(
    r"you bet \$<> on heads and \$<> on tails. Now make the two heaps again. A heap of \$<> on heads and \$<> on tails always brings back \$<>, so it is pocket money. What is left is a real bet of \$<> on heads.",
    60,
    40,
    40,
    40,
    80,
    20,
)
c.prose(
    r"You bet \$<> on heads and \$<> on tails. A heap of \$<> on heads and \$<> on tails always brings back \$<>, so it is pocket money. What is left is a real bet of \$<> on heads, which is",
    70,
    30,
    30,
    30,
    60,
    40,
)
c.prose(
    "**The second heap is the rest, \\$<>:** \\$<> on Ada and \\$<> on Byte.",
    20,
    10,
    10,
)

# --- the Market's chances ------------------------------------------------------------------
m = 1 / ODDS
c.holds(
    "the Market's chances are 50%, 25%, 25%",
    m.tolist() == [0.5, 0.25, 0.25] and m.sum() == 1,
)
c.holds("splitting by them returns the money", np.allclose(m * ODDS, 1))
c.prose(r"\frac{0.30}{0.25} \;=\; <>", 0.30 / 0.25)

market = np.array([0.60, 0.50, 0.80, 0.30, 0.25])
you = np.array([0.70, 0.40, 0.90, 0.20, 0.10])
up = np.array([1, 0, 1, 1, 0])
gm, gy = E.chance_given(market, up), E.chance_given(you, up)
money = 100 * np.cumprod(gy / gm)
for i, row in enumerate(c.table("tbl-five")):
    c.holds(
        f"tbl-five bet {i + 1}: inputs",
        (int(row[0]), num(row[1]), num(row[2]), row[3])
        == (i + 1, market[i], you[i], "UP" if up[i] else "DOWN"),
    )
    c.cell(
        f"tbl-five bet {i + 1}: factor",
        gy[i] / gm[i],
        row[4].strip("$").split("=")[-1].strip(),
    )
    c.holds(
        f"tbl-five bet {i + 1}: the fraction",
        abs(c.equation(row[4])[0] - gy[i] / gm[i]) < 1e-12,
    )
    c.cell(f"tbl-five bet {i + 1}: money", money[i], row[5])
c.prose("But after all five bets you have \\$<>.", 126)
c.holds("exactly $126", abs(money[-1] - 126) < 1e-9)
c.holds("a third of the money is lost in bet 4", abs(gy[3] / gm[3] - 2 / 3) < 1e-12)

# --- the log-loss --------------------------------------------------------------------------
for chance in (0.9, 0.5, 0.1, 0.01):
    c.prose(f"the penalty is $-\\log {chance:g} = <>$.", -log(chance))
rows = c.table("tbl-penalties")
steps = np.log(gy / gm)
for i, row in enumerate(rows[:5]):
    for what, value, cell in zip(
        (
            "Market's chance",
            "Market's penalty",
            "your chance",
            "your penalty",
            "log factor",
        ),
        (gm[i], -log(gm[i]), gy[i], -log(gy[i]), steps[i]),
        row[1:],
        strict=True,
    ):
        c.cell(f"tbl-penalties bet {i + 1}: {what}", value, cell)
    off = abs(num(row[2]) - num(row[4]) - num(row[5]))
    c.holds(
        f"tbl-penalties bet {i + 1}: the row works out up to the last digit ({off:.4f})",
        off < 0.0011,
    )
c.holds(
    "only in bet 5 the last digit is off by one",
    [
        i + 1
        for i, r in enumerate(rows[:5])
        if abs(num(r[2]) - num(r[4]) - num(r[5])) > 0.0005
    ]
    == [5]
    and "(In bet 5 the last digit is off by one" in c.text,
)
c.cell("tbl-penalties: the Market's log-loss", -np.log(gm).mean(), rows[5][2])
c.cell("tbl-penalties: your log-loss", -np.log(gy).mean(), rows[5][4])
c.cell("tbl-penalties: the average step", steps.mean(), rows[5][5])
c.prose(
    "In the five bets it is $<> - <> = <>$.",
    -np.log(gm).mean(),
    -np.log(gy).mean(),
    steps.mean(),
)
c.prose(
    r"Five bets with an average step of <> add $5 \times 0.0462 = <>$ to the log of your money. So your money is multiplied by $e^{0.231} = <>$, and \$100 become \$<>.",
    steps.mean(),
    5 * 0.0462,
    math.exp(0.231),
    126,
)

# --- closer than the Market ----------------------------------------------------------------
said = (0.50, 0.55, 0.60, 0.65, 0.70, 0.75)
earns = [0.6 * log(q / 0.5) + 0.4 * log((1 - q) / 0.5) for q in said]
says = [-0.6 * log(q) - 0.4 * log(1 - q) for q in said]
stakes, marks, rates = c.table("tbl-closer")
for q, mark, loss in zip(said, marks[1:], says, strict=True):
    c.cell(f"tbl-closer {q:.0%}: log-loss", loss, mark.strip("*"))
c.prose("The Market's log-loss is <>. {#tbl-closer}", says[0])
c.holds(
    "the last line is 0.6931 minus the log-loss, and only 70% is off by one",
    [
        round(0.6931 - num(m.strip("*")) - num(r.strip("*")), 4)
        for m, r in zip(marks[1:], rates[1:])
    ]
    == [0, 0, 0, 0, -0.0001, 0],
)
c.prose(
    r"has the log-loss $0.6 \times <> + 0.4 \times <> = <>$. So its growth rate",
    -log(0.55),
    -log(0.45),
    says[1],
)
c.prose("On this coin it is <>, and in the long run nobody gets below that.", min(says))
c.holds("the truth has the smallest log-loss", says.index(min(says)) == 2)
for q, stake, rate, g in zip(said, stakes[1:], rates[1:], earns, strict=True):
    c.holds(
        f"tbl-closer {q:.0%}: stake {stake}",
        abs(num(stake.strip("*")) - (2 * q - 1)) < 1e-9,
    )
    if q == 0.5:
        c.holds("tbl-closer 50%: no growth", rate == "0" and g == 0)
    else:
        c.cell(f"tbl-closer {q:.0%}: growth", g, rate.strip("*"))
c.holds(
    "55% grows about three quarters as fast as the truth",
    0.73 < earns[1] / earns[2] < 0.77
    and "The model that says 55% grows about three quarters as fast as the truth."
    in c.text,
)
c.holds(
    "being too sure costs more than being too careful by the same number of points, on every coin",
    all(
        -(p * log(p + d) + (1 - p) * log(1 - p - d))
        > -(p * log(p - d) + (1 - p) * log(1 - p + d))
        for p in np.arange(0.51, 0.995, 0.01)
        for d in np.arange(0.005, min(1 - p, p - 0.5) + 1e-9, 0.005)
        if p + d < 1
    )
    and "It charges more for being too sure than for being too careful by the same number of points."
    in c.text,
)
c.prose(r"the stake is $0.55 - 0.45 = <>\%$", 10)
c.prose(
    r"The Market's penalty is $-\log \frac12 = <>$ for a head and for a tail, so its log-loss is <>.",
    math.log(2),
    math.log(2),
)
c.prose(
    r"So its growth rate is $0.693 - 0.678 = <>$.",
    math.log(2) + 0.6 * math.log(0.55) + 0.4 * math.log(0.45),
)
c.holds("the printed difference gives 0.015", round(0.693 - 0.678, 3) == 0.015)
# the brink: where the growth rate of the 60% coin is back at 0 (Part 1)
brink = brentq(lambda f: 0.6 * log(1 + f) + 0.4 * log(1 - f), 0.3, 0.5)
c.holds(
    "40% is twice Kelly's stake, and just past the brink",
    0.385 < brink < 0.4 == 2 * 0.2,
)
c.holds(
    "wrong by ten points, like the Market, and it loses to the Market",
    earns[4] < 0 and abs(0.70 - 0.60) - abs(0.60 - 0.50) < 1e-12,
)

# === the electricity bets ==================================================================
found = json.loads((CACHE / "elec-bets.json").read_text())
bets = pd.read_csv(CACHE / "elec-bets.csv.gz")
table = E.load()
came = bets.up.to_numpy()
M = bets.market.to_numpy()
T = {100: bets.trees_100.to_numpy(), 1000: bets.trees_1000.to_numpy()}
sizes = [int(k) for k in found["trees"]]


def chance(q):
    """The chance that a forecast of UP gave to what happened."""
    return np.where(came == 1, q, 1 - np.asarray(q))


def average_step(q):
    return float(np.log(chance(q) / chance(M)).mean())


def log_loss(q):
    return float(-np.log(chance(q)).mean())


def right(q):
    return float(((np.asarray(q) > 0.5) == (came == 1)).mean())


c.holds(
    "the JSON agrees with the bets",
    all(
        abs(found["trees"][str(k)]["growth"] - average_step(q)) < 1e-6
        and abs(found["trees"][str(k)]["right"] - right(q)) < 1e-12
        for k, q in T.items()
    ),
)

# --- the data and the bet ------------------------------------------------------------------
c.prose("That is <> half-hours in a row.", len(table))
begins = pd.Timestamp("1996-05-07")
time_of = lambda half_hour: begins + pd.Timedelta(minutes=30 * int(half_hour))  # noqa: E731
weekday = table.day.to_numpy(int)
c.holds(
    "no day is missing: the weekdays follow each other",
    all(
        (weekday[48 * i] % 7) + 1 == weekday[48 * (i + 1)]
        for i in range(len(table) // 48 - 1)
    )
    and (weekday.reshape(-1, 48) == weekday[::48, None]).all(),
)
c.holds(
    "the first day is a Tuesday, as in the calendar",
    weekday[0] == 2 and begins.day_name() == "Tuesday",
)
c.holds(
    "the data end in December 1998",
    time_of(len(table) - 1).strftime("%B %Y") == "December 1998"
    and "from May 1996 to December 1998" in c.text,
)
price = table.nswprice.to_numpy(float)
mean48 = pd.Series(price).shift(1).rolling(48).mean().to_numpy()
is_up = (table["class"] == "UP").to_numpy()
c.holds(
    "UP is a price above the average of the 48 prices before it",
    ((price > mean48) == is_up)[48:].mean() > 0.999,
)
c.holds(
    "the three days of the picture are June 6 to 8, 1997",
    time_of(395 * 48).strftime("%B %-d, %Y") == "June 6, 1997"
    and "from June 6 to June 8, 1997" in c.text,
)
same = is_up[bets.half_hour] == is_up[bets.half_hour - 1]
c.prose(
    'Somebody who always says "the same as the last time" is right in <> of the bets that we are going to make.',
    same.mean(),
)
runs = np.diff(np.flatnonzero(np.r_[True, is_up[1:] != is_up[:-1], True]))
c.holds(f"long runs: {runs.mean():.1f} half-hours on average", runs.mean() > 5)
c.prose("it pays odds of $1/0.8 = <>$ on UP and $1/0.2 = <>$ on DOWN", 1 / 0.8, 1 / 0.2)
usual = -same.mean() * log(same.mean()) - (1 - same.mean()) * log(1 - same.mean())
c.prose(
    "If this person puts <> on their side every time, the penalty is <> when they are right and <> when they are wrong. That makes a log-loss of <>.",
    same.mean(),
    -log(same.mean()),
    -log(1 - round(same.mean(), 3)),  # worked out from the printed 85.9%
    usual,
)
c.prose("it is a serious opponent: its log-loss is <>.", log_loss(M))
c.holds(
    "the first bet is in May 1997",
    time_of(bets.half_hour.iloc[0]).strftime("%B %Y") == "May 1997"
    and "Before the first bet, in May 1997" in c.text,
)
c.holds(
    "2,000 half-hours are about six weeks",
    abs(E.STEP / 336 - 6) < 0.1 and E.STEP == 2000,
)
c.prose("In this way we get <> bets", len(bets))
c.holds("and the bets have no gap", (np.diff(bets.half_hour) == 1).all())
weights = found["pool_weights"]
c.prose(
    "The first forecaster gets between <> and <>, and the second one gets the rest.",
    min(weights["history"]),
    max(weights["history"]),
    about=True,
)
c.holds(
    "the rest",
    all(abs(a + b - 1) < 1e-3 for a, b in zip(weights["history"], weights["model"])),
)
c.prose(
    "The first one has a log-loss of <>, the second one has <>, and the mix has <>.",
    found["history_alone"]["log_loss"],
    found["model_alone"]["log_loss"],
    log_loss(M),
)

# --- who wins ------------------------------------------------------------------------------
rows = c.table("tbl-score")
c.cell("tbl-score: the last time", same.mean(), rows[0][1])
c.cell("tbl-score: its log-loss", usual, rows[0][2])
for row, q in zip(rows[1:], (M, T[100]), strict=True):
    c.cell(f"tbl-score {row[0]}: right", right(q), row[1])
    c.cell(f"tbl-score {row[0]}: log-loss", log_loss(q), row[2])
c.prose(
    "$$ <> - <> = <> . $$ This is your average step.",
    log_loss(M),
    log_loss(T[100]),
    average_step(T[100]),
)
c.prose("every half-hour adds <> to the log of your money", average_step(T[100]))
c.prose(
    "That multiplies your money by $e^{0.0310} = <>$. It is like <> of interest",
    math.exp(average_step(T[100])),
    math.exp(average_step(T[100])) - 1,
)
path = {k: np.cumsum(np.log(chance(q) / chance(M))) for k, q in T.items()}
tens = path[100][-1] / math.log(10)
c.prose(
    r"At the end you hold more than $10^{<>}$ dollars. That is a 1 with <> zeros",
    math.floor(tens),
    math.floor(tens),
)
c.prose(
    r"With 3.1% per half-hour, \$1 becomes more than everything that the whole world produced in 2025, its GDP of about \$117 trillion, in <> days.",
    math.log(1.17e14) / average_step(T[100]) / 48,  # world GDP in 2025
    about=True,
)
weeks = len(bets) // 336
weekly = np.log(chance(T[100]) / chance(M))[: weeks * 336].reshape(weeks, 336).sum(1)
c.prose("But it grew in <> of the <> weeks.", (weekly > 0).sum(), weeks)

# --- trained too long ----------------------------------------------------------------------
of = {k: found["trees"][str(k)] for k in sizes}
rows = c.table("tbl-long")
c.holds(
    "tbl-long: the Market",
    (rows[0][1], rows[0][2], rows[0][3]) == ("86.4%", "0.3348", ""),
)
for row in rows[1:]:
    k = int(row[0].split()[0].replace(",", ""))
    c.cell(f"tbl-long {k}: right", of[k]["right"], row[1])
    c.cell(f"tbl-long {k}: log-loss", of[k]["log_loss"], row[2])
    c.cell(f"tbl-long {k}: average step", of[k]["growth"], row[3])
off = [round(0.3348 - num(r[2]) - num(r[3]), 4) for r in rows[1:]]
c.holds(
    f"only the last line is off by one: {off}",
    off[:2] == [0, 0] and abs(off[2]) == 1e-4,
)
c.holds(
    "the log-loss is smallest with 70 trees",
    min(sizes, key=lambda k: of[k]["log_loss"]) == 70
    and "In hindsight, the best number of trees is about 70." in c.text,
)
c.holds(
    "with every number of trees it is right more often than the Market",
    all(s["right"] > right(M) for s in of.values()),
)
days = log(1e4) / -average_step(T[1000]) / 48
c.prose(
    "\\$100 are down to one cent after <> bets, in less than a week.",
    log(1e4) / -average_step(T[1000]),
    about=True,
)
c.holds(f"less than a week: {days:.1f} days", 5 < days < 7)
c.prose(
    "It never gives a side more than <>, even where the Market is much surer and right.",
    found["trees"]["10"]["surest"],
    about=True,
)
sure = np.maximum(M, 1 - M) > 0.95
c.holds(
    f"the Market is above 95% in {sure.mean():.0%} of the bets, and right in {(chance(M) > 0.5)[sure].mean():.1%} of these",
    (chance(M) > 0.5)[sure].mean() > 0.95 and sure.mean() > 0.2,
)
c.holds(
    "10 and 20 trees lose, 30 to 500 win, 700 and more lose",
    [k for k in sizes if of[k]["growth"] > 0] == [30, 50, 70, 100, 150, 200, 300, 500]
    and "with more than about 500 you lose" in c.text,
)

# ten bets
ten = c.table("tbl-ten")
factor = {
    "UP, as you said": 0.999 / 0.8,
    "DOWN, as you said": 0.999 / 0.2,
    "DOWN, and you had said UP": 0.001 / 0.2,
}
for row in ten:
    c.cell(f"tbl-ten {row[0]}: factor", factor[row[0]], row[4])
a, b, d = factor.values()
c.prose(
    "After the eight UPs you hold \\$<>. The DOWN that you saw coming makes it \\$<>.",
    100 * a**8,
    100 * a**8 * b,
    about=True,
)
c.prose(
    "It leaves you with \\$<>. A single mistake has taken <> of your money.",
    100 * a**8 * b * d,
    1 - d,
)
c.prose(
    "In penalties, the Market pays <> for each of its mistakes, and you pay <> for yours.",
    -log(0.2),
    -log(0.001),
)

# too sure
said_, won_ = c.table("tbl-confidence")
for column, k in ((1, 100), (2, 1000)):
    c.cell(
        f"tbl-confidence {k}: says", np.maximum(T[k], 1 - T[k]).mean(), said_[column]
    )
    c.cell(f"tbl-confidence {k}: wins", right(T[k]), won_[column])
rows = c.table("tbl-sure")
very_sure = {}
for column, k in ((1, 100), (2, 1000)):
    unlikely = np.minimum(T[k], 1 - T[k])
    won = chance(T[k]) < 0.5
    small = unlikely < 0.01
    c.cell(f"tbl-sure {k}: bets", small.sum(), rows[0][column])
    c.cell(f"tbl-sure {k}: on average", unlikely[small].mean(), rows[1][column])
    c.cell(
        f"tbl-sure {k}: should win",
        unlikely[small].sum(),
        rows[2][column].split()[0],
        about=True,
    )
    c.cell(
        f"tbl-sure {k}: wins",
        (won & small).sum(),
        rows[3][column].strip("*").split()[0],
    )
    if k == 1000:
        c.holds(
            f"wrong twelve times as often as it says ({(won & small).sum() / unlikely[small].sum():.1f})",
            11.5 < (won & small).sum() / unlikely[small].sum() < 12.5,
        )
        c.holds(
            "very sure in four times as many bets",
            4 < small.sum() / very_sure[100] < 4.6,
        )
    very_sure[k] = small.sum()
c.prose("<> of 2,689 bets are <> bets.", 0.0056, 2689 * 0.0056, about=True)
c.prose('The model with 100 trees says "<> times", and it happens <> times.', 15, 14)
i = int(
    np.flatnonzero(
        bets.half_hour == 48 * (pd.Timestamp("1997-06-25") - begins).days + 33
    )[0]
)
c.holds(
    "June 25, 1997 is a Wednesday, and the row is half past four",
    time_of(bets.half_hour[i]).strftime("%A %B %-d, %Y %H:%M")
    == "Wednesday June 25, 1997 16:30",
)
c.prose(
    "The model with 1,000 trees gives UP a chance of <>. The Market gives it <>. It comes UP.",
    T[1000][i],
    M[i],
)
c.holds("it comes UP", came[i] == 1)
c.prose(
    r"Your money is multiplied by $0.006/0.197 \approx <>$, and <> of it is gone",
    T[1000][i] / M[i],
    1 - T[1000][i] / M[i],
    about=True,
)
c.prose(
    "In <> of the <> bets you lose more than 90% of your money.",
    (chance(T[1000]) / chance(M) < 0.1).sum(),
    len(bets),
)

past = found["trees_on_past"]
losses = [past[str(k)]["log_loss"] for k in sizes]
c.holds(
    "the dashed curve goes down and down",
    all(x > y for x, y in zip(losses, losses[1:])),
)
at_three = is_up.reshape(-1, 48)[:, 6].mean()
c.holds(
    f"at three at night the price is hardly ever UP ({at_three:.0%})", at_three < 0.1
)
c.prose(
    "After 1,000 trees the model is right in <> of the old half-hours",
    past["1000"]["right"],
    about=True,
)
c.prose("But there it is right in only <> of the bets.", right(T[1000]), about=True)
c.prose(
    "If you say 90% and you are right, the penalty is <>. If you say 99.9% and you are right, it is only <>.",
    -log(0.9),
    -log(0.999),
)
c.prose(
    "Here it is only a little less accurate, <> instead of <>.",
    right(T[1000]),
    right(T[100]),
)
# the cover: down for 14 months, then up, with more than twice as many half-hours to learn from
low = int(np.argmin(path[1000]))
fell = (time_of(bets.half_hour[low]) - time_of(bets.half_hour[0])).days / 30.4
c.holds(
    f"the 1,000 trees fall for 14 months ({fell:.1f}), to 10^{path[1000][low] / log(10):.0f}, and then climb",
    13.5 < fell < 14.6
    and path[1000][-1] > path[1000][low] + 100
    and "the money of the model with 1,000 trees falls for 14 months, and then it climbs."
    in c.text,
)
c.holds(
    "by then it learns from more than twice as many half-hours",
    2 < (E.FIRST_BET + low // E.STEP * E.STEP) / E.FIRST_BET < 2.5,
)

# --- half of the bet -----------------------------------------------------------------------
c.prose(r"$\frac12 \times 1.24875 + \frac12 = <>$", a / 2 + 0.5)
for row in c.table("tbl-half"):
    c.cell(f"tbl-half {row[0]}: full", factor[row[0]], row[2])
    c.cell(f"tbl-half {row[0]}: half", factor[row[0]] / 2 + 0.5, row[3])
a2, b2, d2 = (f / 2 + 0.5 for f in (a, b, d))
c.prose(
    "Now you go from \\$100 to \\$<>, then to \\$<>, and then to \\$<>. With the full bet you were left with \\$<>.",
    100 * a2**8,
    100 * a2**8 * b2,
    100 * a2**8 * b2 * d2,
    100 * a**8 * b * d,
    about=True,
)
c.holds(
    "half of 0.70/0.60 and a half is 0.65/0.60, and for DOWN 0.35/0.40",
    abs(0.7 / 0.6 / 2 + 0.5 - 0.65 / 0.6) < 1e-12
    and abs(0.3 / 0.4 / 2 + 0.5 - 0.35 / 0.4) < 1e-12,
)
c.prose(
    "You believe in <> heads. The Market pays even money, so its forecast is <>. Your edge is <>, and that is your stake. Half of it is <>. But 10% is also the stake of somebody who believes in <> heads.",
    0.6,
    0.5,
    0.6 - 0.4,
    (0.6 - 0.4) / 2,
    (1 + 0.1) / 2,
)
c.holds(
    "55% is halfway between 60% and 50%",
    abs((0.6 + 0.5) / 2 - 0.55) < 1e-12
    and "55% is halfway between your 60% and the Market's 50%." in c.text,
)
c.prose(r"$\frac13 \times 70\% + \frac23 \times 60\% = <>\%$", 70 / 3 + 2 * 60 / 3)
c.holds(
    "with the share theta you bet the average of the two forecasts, for UP and for DOWN",
    all(
        abs(th * g / m + 1 - th - (th * g + (1 - th) * m) / m) < 1e-12
        for th in np.linspace(0, 1, 11)
        for g in (0.001, 0.3, 0.7, 0.999)
        for m in (0.2, 0.4, 0.6)
    ),
)
c.holds(
    "the average of 0.1% and 20% is about 10%", abs((0.001 + 0.2) / 2 - 0.1) < 0.001
)
for row in c.table("tbl-repair"):
    k = int(row[0].split()[0].replace(",", ""))
    full, half = (
        found["share_growth"][str(k)][found["shares"].index(s)] for s in (1.0, 0.5)
    )
    c.cell(f"tbl-repair {k}: full", full, row[1])
    c.cell(f"tbl-repair {k}: half", half, row[2])
    if k in T:
        c.holds(
            f"{k} trees: the averaged forecast earns that",
            abs(average_step((T[k] + M) / 2) - half) < 1e-6,
        )
c.prose(
    "The model alone has <>, and the Market alone has <>. Now average the two *forecasts* in every bet, and work out the penalties of these new forecasts. Their log-loss is <>.",
    log_loss(T[1000]),
    log_loss(M),
    log_loss((T[1000] + M) / 2),
)

best_share = {
    k: found["shares"][int(np.argmax(found["share_growth"][str(k)]))] for k in sizes
}
c.prose(
    "With 1,000 trees the top is at <>, and with 3,000 trees it is at <>. Even the good model with 100 trees does best with <> of its bet, because the Market knows something too.",
    best_share[1000],
    best_share[3000],
    best_share[100],
)
later = [best_share[k] for k in sizes if k >= 100]
c.holds(
    f"from 100 trees on, the more trees the smaller is the best share {later}",
    all(x >= y for x, y in zip(later, later[1:])) and later[0] > later[-1],
)
picked = {k: found["chosen_share"][str(k)]["growth"] for k in sizes}
c.prose(
    "Then the model with 1,000 trees earns <> per bet, nearly as much as with the best share. And the model with 100 trees earns <>, more than with the full bet.",
    picked[1000],
    picked[100],
)
c.holds(
    "nearly as much as with the best share, and more than the full bet",
    picked[1000] > 0.95 * max(found["share_growth"]["1000"])
    and picked[100] > average_step(T[100]),
)
c.holds(
    "with every number of trees the share from the past earns money",
    min(picked.values()) > 0,
)

c.prose(
    "We let both models make forecasts for <> half-hours before the first bet.",
    E.FIRST_BET - E.START,
)

# the lab
c.holds(
    "in the lab the money shrinks from 700 trees on",
    [k for k in sizes if k >= 100 and found["share_growth"][str(k)][-1] < 0][0] == 700
    and "from 700 trees on your money shrinks" in c.text,
)
c.holds(
    "a share of 0 leaves $1", all(found["share_growth"][str(k)][0] == 0 for k in sizes)
)
c.prose(
    "**Go to 10 trees, and look for the best share.** The hill is low, and its top is at <>.",
    best_share[10],
)
low = max(found["share_growth"]["10"])
c.holds(f"a low hill: {low:.4f}", low < 0.1 * max(found["share_growth"]["100"]))

# --- the closed boxes ----------------------------------------------------------------------
text = c.raw[
    c.raw.index("## Another repair") : c.raw.index("## When the Market takes a cut")
]
for line in re.findall(r"^\| (?:100|1,000) trees .*$", text, flags=re.M):
    name, full, platt, isotonic, mixed = (x.strip() for x in line.strip("|").split("|"))
    k = name.split()[0].replace(",", "")
    for what, value, cell in (
        ("full", found["trees"][k]["growth"], full),
        ("Platt", found["repaired"][f"platt {k}"]["growth"], platt),
        ("isotonic", found["repaired"][f"isotonic {k}"]["growth"], isotonic),
        ("mixed", picked[int(k)], mixed),
    ):
        c.cell(f"repairs, {k} trees: {what}", value, cell)
c.holds(
    "the average earns more than twice as much as a translation",
    picked[1000]
    > 2 * max(found["repaired"][f"{h} 1000"]["growth"] for h in ("platt", "isotonic")),
)

up_pays, down_pays = 1 / (0.60 * 1.05), 1 / (0.40 * 1.05)
c.prose(
    r"UP pays $1/(0.60 \times 1.05) = <>$ and not $<>$. DOWN pays $1/(0.40 \times 1.05) = <>$ and not $<>$.",
    up_pays,
    1 / 0.6,
    down_pays,
    1 / 0.4,
)
c.prose("you get back only \\$<>, whatever happens", 60 * up_pays)
c.holds("the same from DOWN", abs(40 * down_pays - 60 * up_pays) < 1e-12)
c.prose(r"Here that is $0.60 \times 1.05 = <>\%$", 63)
c.prose(
    r"above $0.40 \times 1.05 = <>\%$. That means a chance of UP below <>.", 42, 0.58
)
edge = 0.70 * up_pays - 1
c.prose(
    r"the edge is $0.70 \times 1.587 - 1 = <>$, and the profit is <>. So you stake <> of your money on UP. Without the cut it would be <>.",
    edge,
    up_pays - 1,
    edge / (up_pays - 1),
    (0.7 / 0.6 - 1) / (1 / 0.6 - 1),
)


def with_a_cut(q, cut):
    """Growth per half-hour and how often you bet, if the fair odds are divided by 1 + cut."""
    logs, played = 0.0, 0
    for chance_up, m, u in zip(q, M, came):
        for mine_, theirs, wins in (
            (chance_up, m, u == 1),
            (1 - chance_up, 1 - m, u == 0),
        ):
            odds = 1 / (theirs * (1 + cut))
            if mine_ * odds > 1 + 1e-12:
                stake = (mine_ * odds - 1) / (odds - 1)
                logs += log(1 + stake * (odds - 1)) if wins else log(1 - stake)
                played += 1
                break
    return logs / len(q), played / len(q)


text = c.raw[c.raw.index("## When the Market takes a cut") :]
shares_, rates_ = (
    re.search(rf"^\| {name}.*$", text, flags=re.M).group(0).strip("|").split("|")[1:]
    for name in ("Half-hours in which you bet", "Your average step")
)
for cut, how_often, rate in zip(
    (0, 0.01, 0.02, 0.05, 0.1), shares_, rates_, strict=True
):
    g, played = with_a_cut(T[100], cut)
    c.cell(
        f"a cut of {cut:.0%}: you bet in",
        played,
        how_often.split("%")[0].strip() + "%",
        about=True,
    )
    c.cell(f"a cut of {cut:.0%}: growth", g, rate.strip())

# --- try it yourself -----------------------------------------------------------------------
p4 = np.array([0.4, 0.3, 0.2, 0.1])
c.prose("Bet the chances: \\$<>, \\$<>, \\$<> and \\$<>.", *(200 * p4))
c.prose(
    "so you hold \\$<>, \\$<>, \\$<> or \\$<>. The factors are <>, <>, <> and <>",
    *(200 * p4 * 4),
    *(4 * p4),
)
c.prose(r"+ 0.1 \log 0.4 = <>$", float((p4 * np.log(4 * p4)).sum()))
c.prose("UP: $0.50/0.40 = <>$. DOWN: $0.50/0.60 = <>$.", 0.5 / 0.4, 0.5 / 0.6)
c.prose(
    r"$200 \times 0.02 = <>$, and $e^4 = <>$. So you hold \$<>.", 4, math.exp(4), 5460
)
c.holds("$5,460", abs(100 * math.exp(4) - 5460) < 0.5)
c.prose(
    r"$\frac13 \times 60\% + \frac23 \times 30\% = <>\%$. So UP gives $0.40/0.30 = <>$, and DOWN gives $0.60/0.70 = <>$.",
    40,
    0.4 / 0.3,
    0.6 / 0.7,
)
c.holds(
    "a third of the bet gives the same",
    abs((0.6 / 0.3) / 3 + 2 / 3 - 0.4 / 0.3) < 1e-12
    and abs((0.4 / 0.7) / 3 + 2 / 3 - 0.6 / 0.7) < 1e-12,
)

# --- the six pages (2026-12-20): numbers that the split added --------------------------------
# 8.1, odds of 3 on every horse
c.prose(r"The bet on Cobol brings back the least, $3 \times 20 = <>$ dollars.", 60)
c.holds(
    "a heap of $20 on each horse brings back $60",
    20 * 3 == 60 and 50 - 20 == 30 and 30 - 20 == 10,
)
c.prose(
    r"The factors are 1.5, 0.9 and 0.6, and the growth rate is $0.5 \log 1.5 + 0.3 \log 0.9 + 0.2 \log 0.6 = <> - <> - <> = <>$.",
    0.5 * math.log(1.5),
    -0.3 * math.log(0.9),
    -0.2 * math.log(0.6),
    0.5 * math.log(1.5) + 0.3 * math.log(0.9) + 0.2 * math.log(0.6),
)
c.holds(
    "displayed: 0.203 - 0.032 - 0.102 = 0.069",
    abs(0.203 - 0.032 - 0.102 - 0.069) < 1e-9,
)
# 8.1, the classmate's $40, $40 and $20
c.prose(r"One more dollar on Ada is $1/40 = <>\%$ more if Ada wins", 1 / 40 * 100)
c.prose("Ada wins half of the races, so it brings <> on average.", 0.5 / 40)
c.prose("Byte wins only 30% of the races, so it brings <>.", 0.3 / 40)
c.prose(r"On Cobol it is $1/20 = <>\%$, and 20% of that is <>.", 5, 0.2 / 20)
_g40 = [0.5 * math.log(0.8), 0.3 * math.log(1.6), 0.2 * math.log(0.8)]
c.prose(
    r"$0.5 \log 0.8 + 0.3 \log 1.6 + 0.2 \log 0.8 = <> + <> - <> = <>$.",
    _g40[0],
    _g40[1],
    -_g40[2],
    sum(_g40),
)
c.holds(
    "displayed: -0.1116 + 0.1410 - 0.0446 = -0.0152",
    abs(-0.1116 + 0.1410 - 0.0446 + 0.0152) < 1e-9,
)
c.prose(r"which is $p - q = 0.7 - 0.3 = <>\%$ of your money", 40)
# 8.2, three bets against a Market that says 50%
c.prose(
    r"So you hold $100 \times 1.2 \times 0.8 \times 1.2 = <>$ dollars.",
    100 * 1.2 * 0.8 * 1.2,
)
c.prose(
    r"Your penalties are $-\log 0.6 = <>$, $-\log 0.4 = <>$ and $-\log 0.6 = <>$, so your log-loss is $(0.511 + 0.916 + 0.511)/3 = <>$.",
    -math.log(0.6),
    -math.log(0.4),
    -math.log(0.6),
    (0.511 + 0.916 + 0.511) / 3,
)
c.prose(
    r"So your average step is the difference, <>. Check: $\log 1.152 = <>$, and $0.1415/3 = <>$.",
    0.693 - 0.646,
    math.log(1.152),
    0.1415 / 3,
)
c.holds(
    "the exact average step rounds to 0.047 too",
    round(math.log(2) - (2 * -math.log(0.6) - math.log(0.4)) / 3, 3) == 0.047,
)
# 8.2, the 70% coin
_L = lambda g, p: -p * math.log(g) - (1 - p) * math.log(1 - g)  # noqa: E731
c.prose(r"Model A has the log-loss $-0.7 \log 0.6 - 0.3 \log 0.4 = <>$", _L(0.6, 0.7))
c.prose(r"and model B has $-0.7 \log 0.8 - 0.3 \log 0.2 = <>$.", _L(0.8, 0.7))
c.prose(
    "So A grows at $0.693 - 0.632 = <>$ a toss and B at $0.693 - 0.639 = <>$.",
    0.693 - 0.632,
    0.693 - 0.639,
)
c.holds(
    "the exact growth rates round the same way",
    (round(math.log(2) - _L(0.6, 0.7), 3), round(math.log(2) - _L(0.8, 0.7), 3))
    == (0.061, 0.054),
)
c.prose(
    "The truth has the log-loss <> and grows at $0.693 - 0.611 = <>$. So A grows $<>/<>$ as fast as the truth, which is about three quarters.",
    _L(0.7, 0.7),
    0.693 - 0.611,
    0.693 - 0.632,
    0.693 - 0.611,
)
c.holds(
    "A earns about three quarters of the truth",
    0.70 < (math.log(2) - _L(0.6, 0.7)) / (math.log(2) - _L(0.7, 0.7)) < 0.78
    and round(math.log(2) - _L(0.7, 0.7), 3) == 0.082,
)
# 8.3, the forecaster who says "the same as the last time"
_r = 0.859


def _same(s):
    return _r * -math.log(s) + (1 - _r) * -math.log(1 - s)


c.prose(
    r"With 95% the penalty is $-\log 0.95 = <>$ when they are right and $-\log 0.05 = <>$ when they are wrong",
    -math.log(0.95),
    -math.log(0.05),
)
c.prose(
    r"so the log-loss is $0.859 \times 0.0513 + 0.141 \times 2.9957 = <>$.", _same(0.95)
)
c.prose(
    r"With 75% it is $0.859 \times 0.2877 + 0.141 \times 1.3863 = <>$.", _same(0.75)
)
c.prose("With 85.9% it is <>, the smallest of the three.", _same(0.859))
c.holds(
    "85.9% is the smallest of the three", _same(0.859) < min(_same(0.75), _same(0.95))
)
c.prose(
    r"that takes $0.693/0.0310$, about <> half-hours. That is <> hours.",
    0.693 / 0.0310,
    0.693 / 0.0310 / 2,
    about=True,
)
c.prose(r"UP: $0.85/0.70 = <>$.", 0.85 / 0.70)
c.prose(r"so $0.15/0.30 = <>$.", 0.5)
c.prose(
    r"the Market's penalty is $-\log 0.70 = <>$ and yours is $-\log 0.85 = <>$, and $0.357 - 0.163 = <> = \log 1.214$.",
    -math.log(0.7),
    -math.log(0.85),
    0.357 - 0.163,
)
c.prose(
    r"they are $-\log 0.30 = <>$ and $-\log 0.15 = <>$, and $1.204 - 1.897 = <> = \log 0.5$.",
    -math.log(0.3),
    -math.log(0.15),
    1.204 - 1.897,
)
c.holds(
    "log 1.214 is 0.194 and log 0.5 is -0.693",
    round(math.log(1.214), 3) == 0.194 and round(math.log(0.5), 3) == -0.693,
)
c.prose(
    r"About $81/2 = <>$ weeks, give or take $\sqrt{81 \times 0.5 \times 0.5} = <>$. 68 is <> weeks more than that, about six times the give-or-take.",
    40.5,
    math.sqrt(81 * 0.25),
    68 - 40.5,
)
c.holds("27.5 weeks are about six times 4.5", round((68 - 40.5) / 4.5) == 6)
c.holds(
    "the weeks that grew are in found",
    found["weeks_that_grew"]["100"] == 68 and found["weeks"] == 81,
)
# 8.4, ten bets against a Market that says 50%


def _ten(s, rights=8):
    """What $100 become in ten bets against 50%, if you give the share s to your side every time."""
    return 100 * (2 * s) ** rights * (2 * (1 - s)) ** (10 - rights)


def _ten_loss(s):
    return (8 * -math.log(s) + 2 * -math.log(1 - s)) / 10


c.prose(
    "A bet that you win multiplies your money by $0.8/0.5 = <>$, and one that you lose by $0.2/0.5 = <>$. So you hold $100 \\times 1.6^8 \\times 0.4^2 = <>$ dollars.",
    1.6,
    0.4,
    _ten(0.8),
)
c.prose(
    r"Your penalties are $-\log 0.8 = <>$ eight times and $-\log 0.2 = <>$ twice, so your log-loss is $(8 \times 0.223 + 2 \times 1.609)/10 = <>$. The Market's is $-\log 0.5 = <>$.",
    -math.log(0.8),
    -math.log(0.2),
    (8 * 0.223 + 2 * 1.609) / 10,
    math.log(2),
)
c.holds("the exact log-loss with 80% rounds to 0.500", round(_ten_loss(0.8), 3) == 0.5)
c.prose(
    r"Now the factors are <> and <>, and you hold $100 \times 1.98^8 \times 0.02^2 = <>$ dollars.",
    1.98,
    0.02,
    _ten(0.99),
)
c.holds(
    "more than 90% of the money is gone",
    _ten(0.99) < 10
    and "You were right eight times out of ten, and more than 90% of your money is gone."
    in c.text,
)
c.prose(
    r"Your log-loss is $(8 \times 0.010 + 2 \times 4.605)/10 = <>$, far above the Market's <>.",
    (8 * 0.010 + 2 * 4.605) / 10,
    math.log(2),
)
c.holds(
    "the exact log-loss with 99% rounds to 0.929", round(_ten_loss(0.99), 3) == 0.929
)
c.prose(
    r"With 96% you hold $100 \times 1.92^8 \times 0.08^2 = <>$ dollars, and with 97% only $100 \times 1.94^8 \times 0.06^2 = <>$.",
    _ten(0.96),
    _ten(0.97),
)
c.prose(r"It should win about $2\% \times 1{,}000 = <>$ times.", 20)
c.holds(
    "60 wins are three times as many",
    60 / 20 == 3 and "It wins three times as often." in c.text,
)
# 8.5, a quarter of the bet in the ten bets
_q_up = 0.25 * 0.999 + 0.75 * 0.80
_f = [
    _q_up / 0.80,
    (0.25 * 0.999 + 0.75 * 0.20) / 0.20,
    (0.25 * 0.001 + 0.75 * 0.20) / 0.20,
]
c.prose(r"$0.25 \times 0.999 + 0.75 \times 0.80 = <>$.", _q_up)
c.prose(r"After an UP your factor is $0.84975/0.80 = <>$.", _f[0])
c.prose(
    r"When it says DOWN, you bet as if DOWN had the chance $0.25 \times 0.999 + 0.75 \times 0.20 = <>$, so UP has <>.",
    0.39975,
    1 - 0.39975,
)
c.prose(r"After the DOWN that you saw coming it is $0.39975/0.20 = <>$.", _f[1])
c.prose(
    r"After the other DOWN it is $(0.25 \times 0.001 + 0.75 \times 0.20)/0.20 = <>$.",
    _f[2],
)
_m8 = 100 * _f[0] ** 8
c.prose(
    "So \\$100 become about \\$<> after the eight UPs, about \\$<> after the first DOWN, and about \\$<> at the end.",
    _m8,
    _m8 * _f[1],
    _m8 * _f[1] * _f[2],
    about=True,
)
_half = 100 * (0.5 * 1.24875 + 0.5) ** 8 * (0.5 * 4.995 + 0.5) * (0.5 * 0.005 + 0.5)
c.prose(
    "That is less than with half of the bet, \\$<>, and far more than with the full bet, \\$<>.",
    _half,
    100 * 1.24875**8 * 4.995 * 0.005,
    about=True,
)
c.holds(
    "a quarter ends below a half and above the full bet",
    14.77 < _m8 * _f[1] * _f[2] < _half,
)


# --- 8.5: the calibration plot, the calibration error and the Brier score (2026-12-20) ------
def brier(q):
    return float(((np.asarray(q) - came) ** 2).mean())


group = np.clip(np.digitize(T[1000], np.linspace(0, 1, 11)) - 1, 0, 9)
g1 = group == 1
c.prose(
    "between 10% and 20%. There are <> of them, and in them the model gives UP <> on average.",
    g1.sum(),
    T[1000][g1].mean(),
)
c.prose(
    "So UP should come in about $<> \\times <> = <>$ of them. It comes in <>, which is <>.",
    T[1000][g1].mean(),
    g1.sum(),
    round(round(T[1000][g1].mean(), 3) * g1.sum()),
    came[g1].sum(),
    came[g1].mean(),
)
c.holds(
    "nearly twice as often as the model says",
    1.8 < came[g1].mean() / T[1000][g1].mean() < 2,
)
c.prose(
    "Draw this group as one dot: <> across, for what the model said, and <> up,",
    T[1000][g1].mean(),
    came[g1].mean(),
)
g0 = group == 0
c.prose(
    "The model said <> on average, and UP came <> of the time. On the plot the gap is only <> points.",
    T[1000][g0].mean(),
    came[g0].mean(),
    100 * (round(came[g0].mean(), 3) - round(T[1000][g0].mean(), 3)),
)
c.holds(
    "UP came four times as often as the model said",
    round(came[g0].mean() / T[1000][g0].mean()) == 4
    and "But it means that UP came four times as often as the model said." in c.text,
)
c.holds("in that group the model put more than 90% on DOWN", T[1000][g0].max() < 0.1)

chances = (0.5, 0.2, 0.01, 0.001, 0.0001)
rows = c.table("tbl-two-penalties")
c.holds(
    "tbl-two-penalties: two rows",
    [r[0] for r in rows] == ["Brier penalty", "Log penalty"],
)
for ch, b, lg in zip(chances, rows[0][1:], rows[1][1:], strict=True):
    c.cell(f"tbl-two-penalties {ch}: Brier", (1 - ch) ** 2, b)
    c.cell(f"tbl-two-penalties {ch}: log", -log(ch), lg)
c.prose("every time you divide your chance by 10, it grows by <>.", log(10))

you = np.array([0.999] * 9 + [0.001])
mkt = np.array([0.8] * 8 + [0.2] * 2)
c.prose(
    "Its Brier score is $(8 \\times <>^2 + 2 \\times <>^2)/10 = <>$.",
    0.2,
    0.8,
    float(((1 - mkt) ** 2).mean()),
)
c.prose(
    "Your Brier score is $(9 \\times <>^2 + <>^2)/10 = <>$.",
    0.001,
    0.999,
    float(((1 - you) ** 2).mean()),
)
c.prose(
    "By the log-loss you are the worse one, <> against the Market's <>. Your money agrees with the log-loss: your \\$100 became \\$<>.",
    float(-np.log(you).mean()),
    float(-np.log(mkt).mean()),
    100 * float(np.prod(you / mkt)),
)

always = np.full(len(came), came.mean())


def calibration_error(q):
    q = np.asarray(q)
    k = np.clip(np.digitize(q, np.linspace(0, 1, 11)) - 1, 0, 9)
    return sum(
        (k == b).sum() * abs(q[k == b].mean() - came[k == b].mean())
        for b in range(10)
        if (k == b).any()
    ) / len(q)


rows = c.table("tbl-scores")
for row, q in zip(rows, (M, T[100], T[1000], always), strict=True):
    c.cell(f"tbl-scores {row[0]}: right", right(q), row[1])
    printed = row[2].replace(" points", "")
    c.cell(
        f"tbl-scores {row[0]}: calibration error", 100 * calibration_error(q), printed
    )
    c.cell(f"tbl-scores {row[0]}: log-loss", log_loss(q), row[3])
c.holds(
    "the last row names the share of UPs", rows[3][0] == f"always {came.mean():.1%}"
)
c.prose(
    "It is <> points for the Market, <> points for 100 trees, and <> points for 1,000 trees.",
    100 * calibration_error(M),
    100 * calibration_error(T[100]),
    100 * calibration_error(T[1000]),
)
c.prose(
    "Take one that names <> every half-hour, which is the share of UPs among these bets.",
    came.mean(),
)
c.prose(
    "Its log-loss is <>, so against the Market its average step would be",
    log_loss(always),
)
c.prose(
    "its average step would be $<> - <> = <>$ a half-hour",
    log_loss(M),
    log_loss(always),
    log_loss(M) - log_loss(always),
)
c.holds(
    "the log-loss ranks the four as the money does",
    log_loss(T[100]) < log_loss(M) < log_loss(T[1000]) < log_loss(always),
)
ends = {
    k: float(((q < 0.1) | (q >= 0.9)).mean())
    for k, q in (("market", M), ("trees", T[1000]))
}
c.holds(
    f"1,000 trees put three quarters of the bets in the end groups, the Market about half: {ends}",
    round(4 * ends["trees"]) == 3 and round(2 * ends["market"]) == 1,
)
c.holds("the bars fit under 14,000", max(np.bincount(group)) < 14_000)
lucky = math.sqrt(T[1000][g1].mean() * (1 - T[1000][g1].mean()) / g1.sum())
c.prose(
    r"For the group between 10% and 20%, that is $\sqrt{<> \times <>/<>} = <>$, one point. The dot of 1,000 trees sits <> points above the diagonal, thirteen times the give-or-take.",
    T[1000][g1].mean(),
    1 - T[1000][g1].mean(),
    g1.sum(),
    lucky,
    round(100 * (came[g1].mean() - T[1000][g1].mean())),
)
c.holds(
    f"thirteen times: {(came[g1].mean() - T[1000][g1].mean()) / lucky:.1f}",
    round((came[g1].mean() - T[1000][g1].mean()) / lucky) == 13,
)
c.holds(
    "the model was right in 99% of the old half-hours",
    round(past["1000"]["right"], 2) == 0.99
    and "The model with 1,000 trees is right in 99% of those." in c.text,
)
# the exercises of 8.5
c.prose(
    r"The give-or-take is $\sqrt{0.3 \times 0.7/400} = <>$, about <> points.",
    math.sqrt(0.21 / 400),
    100 * math.sqrt(0.21 / 400),
)
c.prose(
    r"UP came $150/400 = <>$ of the time, <> points above the diagonal. That is $7.5/2.3 = <>$ give-or-takes.",
    150 / 400,
    7.5,
    7.5 / 2.3,
)
c.holds(
    f"150 or more by luck: {binom_dist.sf(149, 400, 0.3):.5f}",
    binom_dist.sf(149, 400, 0.3) < 0.001,
)
rain = -0.3 * log(0.2) - 0.7 * log(0.8)
c.prose(
    r"So its log-loss on these days is $-0.3 \log 0.2 - 0.7 \log 0.8 = <>$. On the other 100 days it is the same, and so its log-loss is <>.",
    rain,
    rain,
)
c.prose(
    r"has a calibration error of 0 and a log-loss of $-0.3 \log 0.3 - 0.7 \log 0.7 = <>$.",
    -0.3 * log(0.3) - 0.7 * log(0.7),
)
c.prose(
    "The Brier score agrees that 100 trees beat the Market, <> against <>.",
    brier(T[100]),
    brier(M),
)
c.prose(
    "But it puts 1,000 trees level with the Market, <> against <>.",
    brier(T[1000]),
    brier(M),
)
c.holds(
    "the Brier score agrees that 100 trees beat the Market", brier(T[100]) < brier(M)
)

unlikely_side = np.minimum(T[1000], 1 - T[1000])
miss = (unlikely_side < 0.01) & (chance(T[1000]) < 0.5)
b_tree, b_mkt = (1 - chance(T[1000])) ** 2, (1 - chance(M)) ** 2
l_tree, l_mkt = -np.log(chance(T[1000])), -np.log(chance(M))
c.prose(
    "The difference comes from the <> bets of [Part 8.4](../favorable-games-too-sure/#too-sure) in which the model gave one side less than 1%, and that side won.",
    miss.sum(),
)
c.prose(
    "In each of them the model pays a Brier penalty of <> on average, and the Market, which was less sure, pays <>. That is a small difference. In the log-loss the model pays <> and the Market <>.",
    b_tree[miss].mean(),
    b_mkt[miss].mean(),
    l_tree[miss].mean(),
    l_mkt[miss].mean(),
)
c.holds("a Brier penalty is never more than 1", ((1 - chance(T[1000])) ** 2).max() <= 1)

# the two new exercises
# the 70% coin of 8.2's exercise 4: the Brier score can't tell models A and B apart (review of 2026-12-20)
for g_ in (0.6, 0.8):
    c.holds(
        f"Brier mean of g = {g_} on the 70% coin is 0.22",
        round(0.7 * (1 - g_) ** 2 + 0.3 * g_**2, 10)
        == round(0.21 + 0.1**2, 10)
        == 0.22,
    )
c.prose(
    "model A, with $g = 0.6$, gives $0.7 \\times 0.3 + 0.1^2 = <>$", 0.7 * 0.3 + 0.1**2
)
c.prose(
    "The log-loss can: it gave A <> and B <>, because B is too sure.",
    -0.7 * log(0.6) - 0.3 * log(0.4),
    -0.7 * log(0.8) - 0.3 * log(0.2),
)
# the Market's top groups fail the luck test (review of 2026-12-20)
mg = np.clip(np.digitize(M, np.linspace(0, 1, 11)) - 1, 0, 9)
m8 = mg == 8
m_sd = math.sqrt(M[m8].mean() * (1 - M[m8].mean()) / m8.sum())
c.prose(
    "Its group from 80% to 90% has <> bets. There the Market said <> on average, and UP came <> of the time.",
    m8.sum(),
    M[m8].mean(),
    came[m8].mean(),
)
c.prose(
    r"The give-or-take is $\sqrt{<> \times <>/<>} = <>$, less than one point.",
    round(M[m8].mean(), 3),
    1 - round(M[m8].mean(), 3),
    m8.sum(),
    m_sd,
)
c.prose(
    "So the miss of <> points is more than four give-or-takes.",
    100 * (M[m8].mean() - came[m8].mean()),
    about=True,
)
c.holds(
    f"more than four, and less than five: {(M[m8].mean() - came[m8].mean()) / m_sd:.2f}",
    4 < (M[m8].mean() - came[m8].mean()) / m_sd < 5,
)
m9 = mg == 9
c.holds(
    "the top group is too sure as well",
    (M[m9].mean() - came[m9].mean())
    / math.sqrt(M[m9].mean() * (1 - M[m9].mean()) / m9.sum())
    > 4,
)
c.holds(
    "the Brier score puts 1,000 trees level with the Market: within 0.0002 of it",
    0 < brier(T[1000]) - brier(M) < 0.0003,
)


def week_draws(q, lowest):
    """The simple give-or-take of a group's dot, the one with a whole week as one draw (the mean
    over every way to cut the bets into weeks), and the miss.
    """
    inside = (q >= lowest) & (q < lowest + 0.1)
    said, share = q[inside].mean(), came[inside].mean()
    left = np.where(inside, came - q - (share - said), 0.0)
    sizes_ = [
        math.sqrt((np.bincount((np.arange(len(q)) + k) // 336, left) ** 2).sum())
        / inside.sum()
        for k in range(0, 336, 7)
    ]
    return (
        math.sqrt(said * (1 - said) / inside.sum()),
        float(np.mean(sizes_)),
        abs(share - said),
    )


by_week = [week_draws(T[1000], 0.1), week_draws(M, 0.8)]
c.holds(
    f"with a week as one draw the give-or-takes are more than 1.5 times as large: {[w / s for s, w, _ in by_week]}",
    all(1.5 < w / s < 1.75 for s, w, _ in by_week)
    and "both give-or-takes are more than one and a half times as large." in c.text,
)
c.holds(
    f"and the misses are about eight of them, and two and a half: {[m / w for _, w, m in by_week]}",
    7.7 < by_week[0][2] / by_week[0][1] < 8.5
    and 2.4 < by_week[1][2] / by_week[1][1] < 2.7
    and "Then the miss of 1,000 trees is still about eight of them, but the Market's is only two and a half."
    in c.text,
)
c.prose(
    "2% more money adds $\\log 1.02 = <>$ to the log, and that is nearly <>.",
    log(1.02),
    0.02,
)
c.prose(
    "Their log-loss is 0.3096. That is better than *both*, and $0.3348 - 0.3096 = <>$ is the average step in the second row. The ten bets did the same: the model alone left you with \\$<>, the Market's forecast leaves you with \\$100, and the average of the two brought you \\$<>.",
    0.3348 - 0.3096,
    100 * float(np.prod(you / mkt)),
    100 * float(np.prod((you / mkt + 1) / 2)),
    about=True,
)
c.holds(
    "the average Brier penalty is pq + (g - p)^2 for every g",
    all(
        abs(p_ * (1 - g) ** 2 + (1 - p_) * g**2 - (p_ * (1 - p_) + (g - p_) ** 2))
        < 1e-12
        for g in np.linspace(0, 1, 21)
        for p_ in (0.6, 0.7)
    ),
)

# --- the front matter ----------------------------------------------------------------------
c.prose(
    "A model of boosted trees bets <> times on the price of electricity (", len(bets)
)
c.prose("A model of 100 boosted trees bets on that <> times", len(bets))
c.prose("bets on the price of electricity, <> times in a row.", len(bets))
closer = c.raw[c.raw.index("## Answers") :]
words = re.search(r"^((?:\w+\. ?){8,12})$", closer, flags=re.M).group(1).split()
c.holds(f"the closer has 8 to 12 words: {len(words)}", 8 <= len(words) <= 12)


# --- tbl-rv: the random variables and their distributions (2026-12-19) ---------------------------
def mean_sd(values, chances):
    mean = sum(v * w for v, w in zip(values, chances))
    return mean, math.sqrt(sum(v * v * w for v, w in zip(values, chances)) - mean**2)


c.cell("tbl-rv: a dollar on Byte, mean", mean_sd([4, 0], [0.3, 0.7])[0], "1.20")
c.cell("tbl-rv: a dollar on Byte, sd", mean_sd([4, 0], [0.3, 0.7])[1], "1.83")
horses = [0.5, 0.3, 0.2]
c.cell("tbl-rv: the factor, mean", mean_sd([1.0, 1.2, 0.8], horses)[0], "1.02")
c.cell("tbl-rv: the factor, sd", mean_sd([1.0, 1.2, 0.8], horses)[1], "0.14")
logs = [0.0, math.log(1.2), math.log(0.8)]
c.cell("tbl-rv: log of the factor after Byte", logs[1], "0.182")
c.cell("tbl-rv: log of the factor after Cobol", logs[2], "-0.223")
c.cell("tbl-rv: the log factor, mean", mean_sd(logs, horses)[0], "0.0101")
c.cell("tbl-rv: the log factor, sd", mean_sd(logs, horses)[1], "0.141")
penalties = [-math.log(0.55), -math.log(0.45)]
c.cell("tbl-rv: penalty after a head", penalties[0], "0.598")
c.cell("tbl-rv: penalty after a tail", penalties[1], "0.799")
c.cell("tbl-rv: the penalty, mean", mean_sd(penalties, [0.6, 0.4])[0], "0.678")
c.cell("tbl-rv: the penalty, sd", mean_sd(penalties, [0.6, 0.4])[1], "0.098")
c.holds(
    "everything on Byte goes broke, and betting the chances grows",
    0.7 > 0 and mean_sd(logs, horses)[0] > 0,
)


# --- the second pass: as the bets go on (2026-12-21) ----------------------------------------
# Every number of the sections "As the races go on", "As the tosses go on", "As the half-hours
# go on", "As the bets go on" and "As a group grows", their tables {#tbl-n}, the lab steps and
# the new exercises. The chances are sums over every count (the multinomial for three outcomes),
# done here without the conditioning that nkit.js uses, and the stretches of 8.3 come from
# cache/elec-bets.csv.gz. widgets/check_nlab.mjs checks the labs' tiles against the same numbers.
WORLD_GDP = 1.17e14
LOG10 = math.log(10)
SCI = re.compile(r"(\d+(?:\.\d+)?) \\times 10\^\{?([−-]?\d+)\}?")


def tables_n():
    """Every pipe table captioned {#tbl-n}, in page order: one each on 8.1 to 8.6."""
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


def sci_holds(what, log10v, printed):
    """Printed holds one m x 10^e, and it is the number whose log10 is log10v."""
    m = SCI.search(printed)
    ok = bool(m) and sci(log10v, float(m[1]), int(m[2].replace("−", "-")))
    c.holds(f"{what}: {printed}, computed 10^{log10v:.4f}", ok)


def money_cell(what, log_value, cell):
    r"""A cell such as ×7.24, ×2,200, $\\times 4.9 \\times 10^{-9}$ or 0, from the natural log."""
    if "times 10" in cell:
        sci_holds(what, log_value / LOG10, cell)
    elif cell.strip() == "0":
        c.holds(f"{what}: 0", log_value == -math.inf)
    else:
        plain = cell.replace("$", "").replace("\\times", "").replace("×", "").strip()
        c.cell(what, math.exp(log_value), plain, about=True)


def chance_cell(what, log_ahead, log_behind, cell):
    """A chance printed as 0.76, as 5.2 x 10^-53, or as 1 - 3.1 x 10^-4."""
    if cell.startswith("$1 - "):
        sci_holds(what, log_behind / LOG10, cell)
    elif "times 10" in cell:
        sci_holds(what, log_ahead / LOG10, cell)
    else:
        c.cell(what, math.exp(log_ahead), cell)


def three_ahead(n, pr, logs):
    """The logs of P(ahead) and P(not ahead) after n rounds with three outcomes: a sum over every
    pair of counts (a, b), c = n - a - b, of the multinomial chance, sorted by the sign of
    a log1 + b log2 + c log3.
    """
    lp = np.log(pr)
    lg = gammaln(np.arange(n + 2))
    up, down = [], []
    with np.errstate(invalid="ignore"):
        for a in range(n + 1):
            b = np.arange(n - a + 1)
            k = n - a - b
            w = lg[n + 1] - lg[a + 1] - lg[b + 1] - lg[k + 1]
            w = w + a * lp[0] + b * lp[1] + k * lp[2]
            tot = (a * logs[0] if a else 0.0) + np.where(b > 0, b * logs[1], 0.0)
            tot = tot + np.where(k > 0, k * logs[2], 0.0)
            ahead = tot > 1e-9
            if ahead.any():
                up.append(logsumexp(w[ahead]))
            if (~ahead).any():
                down.append(logsumexp(w[~ahead]))
    return (
        logsumexp(up) if up else -math.inf,
        logsumexp(down) if down else -math.inf,
    )


def two_ahead(n, p, win, lose):
    """The logs of P(ahead) and P(not ahead) when a right bet multiplies by win and a wrong one by
    lose, with N right bets ~ Binomial(n, p): the sum over every N.
    """
    h = np.arange(n + 1)
    w = binom_dist.logpmf(h, n, p)
    tot = h * math.log(win) + (n - h) * math.log(lose)
    ahead = tot > 1e-9
    return logsumexp(w[ahead]), logsumexp(w[~ahead])


T81, T82, T83, T84, T85, T86 = tables_n()

# 8.1: three horses, many races ---------------------------------------------------------------
RACE_P = [0.5, 0.3, 0.2]
RACE_O = [2.0, 4.0, 4.0]


def race_logs(split):
    with np.errstate(divide="ignore"):
        return [float(np.log(s * o)) for s, o in zip(split, RACE_O, strict=True)]


def race_mean(split):
    return sum(p * s * o for p, s, o in zip(RACE_P, split, RACE_O, strict=True))


def race_mu(split):
    logs = race_logs(split)
    if any(x == -math.inf for x in logs):
        return -math.inf
    return sum(p * x for p, x in zip(RACE_P, logs, strict=True))


CHANCES = (0.5, 0.3, 0.2)
BYTE = (0.0, 1.0, 0.0)
SPLIT4 = (0.4, 0.5, 0.1)
THIRDS = (1 / 3, 1 / 3, 1 / 3)
POCKET = (0.5, 0.25, 0.25)
r81 = {
    (s, n): three_ahead(n, RACE_P, race_logs(s))
    for s, n in [
        (CHANCES, 100),
        (CHANCES, 1000),
        (CHANCES, 10000),
        (BYTE, 100),
        (SPLIT4, 100),
        (SPLIT4, 1000),
        (THIRDS, 100),
        (POCKET, 100),
    ]
}
# the brute force against a plain loop over every sequence of 6 races
for s in (CHANCES, BYTE, SPLIT4, THIRDS):
    by_hand = sum(
        math.prod(RACE_P[i] for i in seq)
        for seq in product(range(3), repeat=6)
        if sum(race_logs(s)[i] for i in seq) > 1e-9
    )
    c.holds(
        f"8.1: three_ahead at 6 races agrees with every sequence, {s}",
        abs(math.exp(three_ahead(6, RACE_P, race_logs(s))[0]) - by_hand) < 1e-12,
    )
c.prose(
    r"in 100 races Byte wins 30 of them, give or take $\sqrt{100 \times 0.3 \times 0.7} = <>$",
    math.sqrt(21),
)
c.holds(
    "8.1: betting the chances, the mean of one race's factor is 1.02",
    abs(race_mean(CHANCES) - 1.02) < 1e-12,
)
c.prose(r"If you bet the chances, that is $e^{<> n}$.", race_mu(CHANCES))
MU60 = 0.6 * math.log(1.2) + 0.4 * math.log(0.8)
c.prose(
    "You toss it only in every second race, on average, so your money grows half as fast: <> is half of <>.",
    race_mu(CHANCES),
    MU60,
)
c.holds(
    "8.1: the growth rate is exactly half of Kelly's",
    abs(race_mu(CHANCES) - MU60 / 2) < 1e-15,
)
C55 = math.log(1 / 0.8) / math.log(1.2 / 0.8)
c.prose(
    "In the other half Byte wins 30 times for every 20 wins of Cobol, which is <> of the time, and your money goes up <> or down <>.",
    0.3 / 0.5,
    0.2,
    0.2,
)
c.prose("Byte wins <> of them on average.", 0.3 / 0.5)
c.prose(
    "You are ahead when Byte wins more than <> of the races that Ada doesn't win, the share of heads below which Kelly was behind the start",
    C55,
)
c.prose(
    r"So the chance that you are ahead goes to 1: it is <> after 100 races, <> after 1,000, and $1 - 5.4 \times 10^{-13}$ after 10,000.",
    math.exp(r81[CHANCES, 100][0]),
    math.exp(r81[CHANCES, 1000][0]),
)
sci_holds(
    "8.1: the miss at 10,000 races",
    r81[CHANCES, 10000][1] / LOG10,
    r"5.4 \times 10^{-13}",
)
for row, s in zip(T81, (BYTE, SPLIT4, THIRDS, CHANCES), strict=True):
    name = row[0]
    c.cell(f"tbl-n 8.1 {name}: the mean of one factor", race_mean(s), row[1])
    if s == BYTE:
        c.holds(
            "tbl-n 8.1 all on Byte: you go broke",
            row[2] == "you go broke" and race_mu(s) == -math.inf,
        )
    else:
        c.cell(f"tbl-n 8.1 {name}: the growth rate", race_mu(s), row[2])
    money_cell(
        f"tbl-n 8.1 {name}: the mean after 100", 100 * math.log(race_mean(s)), row[3]
    )
    money_cell(f"tbl-n 8.1 {name}: the middle after 100", 100 * race_mu(s), row[4])
    chance_cell(f"tbl-n 8.1 {name}: the chance after 100", *r81[s, 100], row[5])
# GDP: the mean of a dollar on Byte, 1.2^n
c.prose(
    "If you bet the chances, you are ahead after 100 races in <> games out of 100, and after 1,000 races in <>.",
    round(100 * math.exp(r81[CHANCES, 100][0])),
    round(100 * math.exp(r81[CHANCES, 1000][0])),
)
c.prose(
    r"the split that likes Byte best, \$<>, \$<> and \$<>. A race multiplies its money by <> on average, and yours only by <>.",
    40,
    50,
    10,
    race_mean(SPLIT4),
    race_mean(CHANCES),
)
c.holds(
    "8.1: after 1,000 races fewer than one in a million of them are ahead",
    r81[SPLIT4, 1000][0] < math.log(1e-6)
    and says(
        "after 1,000 races, fewer than one in a million of the gamblers who bet like that are ahead."
    ),
)
c.prose(
    "The lab starts with 50%, 30% and 20%, and a growth rate of <>.", race_mu(CHANCES)
)
c.holds(
    "8.1 step 1: every other split in whole percent grows more slowly",
    max(
        growth((a, b, 100 - a - b))
        for a, b in product(range(1, 99), repeat=2)
        if a + b < 100 and (a, b) != (50, 30)
    )
    < growth((50, 30, 20)),
)
c.holds(
    "8.1 step 2: no other split has a larger mean than everything on Byte",
    max(P * ODDS) == (P * ODDS)[1] and says("No other split has a larger mean."),
)
c.holds(
    "8.1: the two splits with the largest means shrink fastest",
    sorted((BYTE, SPLIT4, THIRDS, CHANCES), key=race_mean)[-2:]
    == sorted((BYTE, SPLIT4, THIRDS, CHANCES), key=race_mu, reverse=True)[-2:]
    and says("The two splits with the largest means are the two that shrink fastest."),
)
# the steps
sci_holds(
    "8.1 step 2: the mean at 100 on Byte", 100 * math.log10(1.2), r"8.3 \times 10^{7}"
)
sci_holds(
    "8.1 step 2: the chance at 100 on Byte",
    r81[BYTE, 100][0] / LOG10,
    r"5.2 \times 10^{-53}",
)
sci_holds(
    "8.1 step 3: the chance at 1,000",
    r81[SPLIT4, 1000][0] / LOG10,
    r"8.9 \times 10^{-7}",
)
c.holds(
    "8.1 step 4: 50/25/25 makes every factor 1, so the money never moves",
    race_logs(POCKET) == [0.0, 0.0, 0.0] and r81[POCKET, 100][0] == -math.inf,
)
# exercises 5 and 6
c.prose(
    r"So the log of your dollar is $270 \log 1.2 + 210 \log 0.8 = <> - <> = <>$, and the dollar has become $e^{2.37} = <>$ dollars.",
    270 * math.log(1.2),
    -210 * math.log(0.8),
    270 * math.log(1.2) + 210 * math.log(0.8),
    math.exp(2.37),
)
c.holds(
    "8.1 exercise 5: 49.23 - 46.86 = 2.37, and the exact end is 10.7 too",
    round(49.23 - 46.86, 2) == 2.37
    and round(1.2**270 * 0.8**210, 1) == 10.7
    and 520 + 270 + 210 == 1000,
)
c.prose(
    "Byte won 270 of the <> races that Ada lost, which is <>. That is less than the usual <>, and you are still ahead.",
    270 + 210,
    270 / 480,
    0.6,
    about=True,
)

# 8.2: many tosses ---------------------------------------------------------------------------


def loss(g, p=0.6):
    return -p * math.log(g) - (1 - p) * math.log(1 - g)


def loss_sd(g, p=0.6):
    return math.sqrt(p * (1 - p)) * abs(math.log(g / (1 - g)))


def below(n, g, p=0.6):
    """Logs of the chance that the log-loss after n tosses is below log 2, and of the rest."""
    return two_ahead(n, p, 2 * g, 2 * (1 - g))


def c_share(g):
    return math.log(1 / (2 * (1 - g))) / math.log(g / (1 - g))


c.prose(
    r"For the model that says 55% that is $<>/\sqrt{n}$: <> after 100 tosses, <> after 1,000, and <> after 10,000.",
    loss_sd(0.55),
    loss_sd(0.55) / 10,
    loss_sd(0.55) / math.sqrt(1000),
    loss_sd(0.55) / 100,
)
c.prose("For the model that says 55% it is <>.", c_share(0.55))
c.prose(
    r"0.94 after 100 tosses, and $1 - 9.2 \times 10^{-7}$ after 1,000.",
)
c.cell(
    "8.2: the 55% model below the Market after 100",
    math.exp(below(100, 0.55)[0]),
    "0.94",
)
sci_holds("8.2: the miss at 1,000", below(1000, 0.55)[1] / LOG10, r"9.2 \times 10^{-7}")
sci_holds(
    "8.2: the miss at 10,000", below(10000, 0.55)[1] / LOG10, r"2.7 \times 10^{-52}"
)
c.cell("tbl-n 8.2: the log-loss", loss(0.55), T82[1][2].split()[0])
c.cell(
    "tbl-n 8.2: its give-or-take after 100", loss_sd(0.55) / 10, T82[2][2].split()[0]
)
c.cell("tbl-n 8.2: the average step", math.log(2) - loss(0.55), T82[3][2].split()[0])
c.cell(
    "tbl-n 8.2: the chance after 100",
    math.exp(below(100, 0.55)[0]),
    T82[4][2].split()[0],
)
c.prose(r"and here $c(2g - 1) = <>$", c_share(0.55))
c.prose(
    "Its penalty is <> for a head and <> for a tail, and between the two lies <>.",
    -math.log(0.55),
    -math.log(0.45),
    math.log(0.55 / 0.45),
)
c.prose(
    "A toss brings <> heads, give or take <> (",
    0.6,
    math.sqrt(0.24),
)
c.prose(
    r"So one penalty is <> on average, give or take $0.49 \times 0.201 = <>$.",
    loss(0.55),
    loss_sd(0.55),
)
c.holds("8.2: the printed product gives 0.098", round(0.49 * 0.201, 3) == 0.098)
c.prose(
    r"its give-or-take is only $<>/\sqrt{n}$, which is <> after 100 tosses.",
    loss_sd(0.55),
    loss_sd(0.55) / 10,
)
c.prose(
    "The gap to the Market's log-loss is <>.",
    math.log(2) - loss(0.55),
)
c.prose(
    "So after 100 tosses luck can still hide it: the model's log-loss is below the Market's in <> games out of 100.",
    round(100 * math.exp(below(100, 0.55)[0])),
)
c.holds(
    "8.2: the truth has the smallest log-loss of every g",
    all(loss(g) > loss(0.6) for g in np.linspace(0.5, 0.8, 301) if abs(g - 0.6) > 1e-9),
)
c.prose(
    "It has the smallest log-loss in the long run. And yet, after 100 tosses it is below the Market's in only <> games out of 100.",
    round(100 * math.exp(below(100, 0.6)[0])),
)
c.holds(
    "8.2: the truth stakes twice as much, so its log-loss wobbles twice as much",
    says("It stakes twice as much, so its log-loss wobbles twice as much."),
)
c.holds("8.2: twice as much", 1.9 < loss_sd(0.6) / loss_sd(0.55) < 2.1)
c.prose(
    "After 100 tosses its log-loss is below the Market's in <> games out of 100, and after 10,000 tosses still in <>.",
    round(100 * math.exp(below(100, 0.7)[0])),
    round(100 * math.exp(below(10000, 0.7)[0])),
)


def twice(g):
    """The tosses after which the gap is twice its give-or-take."""
    return (2 * loss_sd(g) / (math.log(2) - loss(g))) ** 2


c.prose(
    "For the model that says 55% that takes about <> tosses, and for the truth about <>.",
    round(twice(0.55), -1),
    round(twice(0.6), -1),
)
c.holds(
    "8.2: with a gap twice its give-or-take, luck shows the wrong sign in 2 to 3 games of 100",
    0.97 < math.exp(below(171, 0.55)[0]) < 0.98
    and 0.97 < math.exp(below(389, 0.6)[0]) < 0.98
    and 0.02 < math.exp(below(115109, 0.7)[0]) < 0.03,
)
c.prose(
    "With 100 tosses the chance that it is below the Market's is <>, and with 1,000 tosses there is hardly any doubt left.",
    math.exp(below(100, 0.55)[0]),
)
c.holds("8.2 step 1: hardly any doubt", below(1000, 0.55)[1] < math.log(1e-5))
c.prose(
    "Its log-loss settles at <>, just above the Market's <>. But the chance that it is below the Market's is still <> with 100 tosses, <> with 1,000, <> with 10,000 and <> with 100,000.",
    loss(0.7),
    math.log(2),
    math.exp(below(100, 0.7)[0]),
    math.exp(below(1000, 0.7)[0]),
    math.exp(below(10000, 0.7)[0]),
    math.exp(below(100000, 0.7)[0]),
)
c.prose(
    "The careful one grows by <> a toss, and the sure one by <>. And the careful one is below the Market's log-loss in <> of the games, the sure one in only <>.",
    math.log(2) - loss(0.6, 0.7),
    math.log(2) - loss(0.8, 0.7),
    math.exp(below(100, 0.6, 0.7)[0]),
    math.exp(below(100, 0.8, 0.7)[0]),
)
c.prose(
    "The model that says 70% needs <> heads, and the coin brings <>.",
    c_share(0.7),
    0.6,
)
gap70 = loss(0.7) - math.log(2)
c.prose(
    "has a log-loss that settles at <>, which is <> above the Market's. One of its penalties has a give-or-take of <>.",
    loss(0.7),
    gap70,
    loss_sd(0.7),
)
c.prose(
    r"and twice that is $<>/\sqrt{n}$. It is as small as <> when $\sqrt{n} = <>/<> = <>$, so after about $<>^2 \approx <>$ tosses.",
    2 * loss_sd(0.7),
    gap70,
    2 * loss_sd(0.7),
    gap70,
    0.8302 / 0.00245,
    338.9,
    115000,
    about=True,
)
c.holds(
    "8.2 exercise 6: 338.9 squared is 115,000 to the thousand",
    round(338.9**2, -3) == 115000,
)
c.holds(
    "8.2 exercise 6: the exact crossing is near 115,000 too",
    abs(twice(0.7) - 115000) < 500,
)

# 8.3: stretches of the real bets -------------------------------------------------------------
_up = bets.up.to_numpy()
_given = lambda q: np.where(_up == 1, q, 1 - q)  # noqa: E731
STEPS83 = np.log(_given(bets.trees_100.to_numpy())) - np.log(
    _given(bets.market.to_numpy())
)
CS83 = np.concatenate([[0.0], np.cumsum(STEPS83)])


def stretch(n):
    """The sums of the steps over every stretch of n bets in a row."""
    return CS83[n:] - CS83[:-n]


m83, s83 = float(STEPS83.mean()), float(STEPS83.std())
bag = lambda n: norm.cdf(-m83 * math.sqrt(n) / s83)  # noqa: E731
c.prose(r"Over all <> bets the average step is $\overline{w} = <>$.", len(STEPS83), m83)
c.prose(
    r"it is $\overline{w}$ on average, give or take $s = <>$, more than eleven times as much.",
    s83,
)
c.holds("8.3: the give-or-take is more than eleven times the mean", 11 < s83 / m83 < 12)
c.prose(
    r"the steps of $n$ bets would add up to $n\overline{w}$, give or take $s\sqrt{n}$.",
)
c.prose(
    r"which is $n\overline{w} / (s\sqrt{n}) = \sqrt{n}\,\overline{w}/s = <>\sqrt{n}$ give-or-takes below its mean.",
    m83 / s83,
)
c.prose(
    r"27% for a day of 48 half-hours, <> for a week of 336, <> for 1,000 half-hours, and $4.4 \times 10^{-5}$ for 2,000.",
    bag(336),
    bag(1000),
)
c.cell("8.3: the bag for a day", bag(48), "27%", about=True)
sci_holds("8.3: the bag for 2,000", math.log10(bag(2000)), r"4.4 \times 10^{-5}")
shrank = lambda n: float((stretch(n) < 0).mean())  # noqa: E731
c.prose("For a day it is <>, close to the bell curve.", shrank(48))
c.prose(
    "For a week it is <>, more than twice the bell curve's <>.", shrank(336), bag(336)
)
c.holds(
    "8.3: a week shrinks more than twice as often as the bag says",
    shrank(336) > 2 * bag(336),
)
c.prose(
    "For 1,000 half-hours it is <>, more than ten times its <>.",
    shrank(1000),
    bag(1000),
)
c.holds(
    "8.3: 1,000 half-hours shrink more than ten times as often",
    shrank(1000) > 10 * bag(1000),
)
worst_min = np.array([stretch(n).min() for n in range(1994, len(STEPS83) + 1)])
c.holds(
    "8.3: some stretch of 1,994 shrank, and none from 1,995 on",
    worst_min[0] < 0 and (worst_min[1:] > 0).all(),
)
c.prose("And from <> half-hours on, not a single stretch shrank.", 1995)
c.prose(
    "And of all the stretches of <> bets or more, which is about six weeks, not a single one did.",
    1995,
)
c.holds("8.3: 1,995 half-hours are about six weeks", abs(1995 / 336 - 6) < 0.1)
c.prose(
    "One step is <> on average, give or take <>, so a single bet is mostly luck.",
    m83,
    s83,
)
c.prose(
    "the 336 steps of a week would add up to <>, give or take <>. A week would lose only if luck took away more than <>, which is <> give-or-takes. The bell curve gives that a chance of <>. So only about <> of the <> weeks would lose.",
    336 * m83,
    s83 * math.sqrt(336),
    336 * m83,
    336 * m83 / (s83 * math.sqrt(336)),
    bag(336),
    81 * bag(336),
    81,
    about=True,
)
c.prose(
    "You lost money in <> of them, although your model was right in <>.",
    shrank(1),
    right(T[100]),
)
c.holds(
    "8.3: many bets are right and still lose",
    0.3 < ((STEPS83 < 0) & (_given(bets.trees_100.to_numpy()) > 0.5)).mean() < 0.4,
)
c.prose("So <> weeks went wrong.", 81 - 68)
c.holds(
    "8.3: 13 weeks are three times as many as 4",
    round((81 - 68) / round(81 * bag(336)), 0) == 3
    and says("You lost in three times as many."),
)
_worse = STEPS83 < math.log(0.5)
c.prose(
    "In <> of all bets you lose more than half of your money. But right after such a bet, the next one does the same in <> of the cases.",
    float(_worse.mean()),
    float(_worse[1:][_worse[:-1]].mean()),
)
c.prose(
    "Take every stretch of 1,000 bets in a row, about three weeks: only <> of them lost money.",
    shrank(1000),
)
c.holds("8.3: 1,000 half-hours are about three weeks", abs(1000 / 336 - 3) < 0.05)
for col, n in zip(range(2, 6), (48, 336, 1000, 2000), strict=True):
    money_cell(f"tbl-n 8.3 n = {n}: the average step", n * m83, T83[0][col])
    money_cell(
        f"tbl-n 8.3 n = {n}: the middle stretch",
        float(np.median(stretch(n))),
        T83[1][col],
    )
    money_cell(
        f"tbl-n 8.3 n = {n}: the worst stretch", float(stretch(n).min()), T83[2][col]
    )
    c.cell(f"tbl-n 8.3 n = {n}: the share that shrank", shrank(n), T83[3][col])
    b = bag(n)
    if "times 10" in T83[4][col]:
        sci_holds(f"tbl-n 8.3 n = {n}: the bag", math.log10(b), T83[4][col])
    else:
        c.cell(f"tbl-n 8.3 n = {n}: the bag", b, T83[4][col], about=True)
c.prose(
    r"The steps average $\overline{w} = <>$, give or take $s = <>$. {#tbl-n}", m83, s83
)
c.prose("The worst single bet multiplied your money by <>,", math.exp(STEPS83.min()))
sci_holds(
    "8.3: the worst week", float(stretch(336).min()) / LOG10, r"3.0 \times 10^{-12}"
)
c.prose(
    r"In the stretch in the middle \$1 became ×<>, and in the worst one $\times 3.0 \times 10^{-12}$. Your money shrank in <> of the stretches. The bell curve treats the steps as independent, and it says <>.",
    math.exp(float(np.median(stretch(336)))),
    shrank(336),
    bag(336),
    about=True,
)
c.prose(
    "The share of the stretches that shrank falls to <>, and then to <>.",
    shrank(1000),
    shrank(2000),
)
n520 = (2 * s83 / m83) ** 2
c.prose(
    r"so $\sqrt{n} = <>/<> = <>$ and $n = <>^2 \approx <>$ half-hours, about 11 days.",
    2 * s83,
    m83,
    0.708 / 0.0310,
    22.8,
    520,
    about=True,
)
c.holds("8.3 exercise 6: 22.8 squared is 520 to the ten", round(22.8**2, -1) == 520)
c.holds("8.3 exercise 6: the exact n is near 520 too", abs(n520 - 520) < 10)
c.prose(
    "The bell curve gives such a stretch a chance of <> to lose. In the data, stretches of that length lost in <> of the cases.",
    norm.cdf(-2),
    shrank(520),
)
c.holds(
    "8.3 exercise 6: more than three times as often", shrank(520) > 3 * norm.cdf(-2)
)

# 8.4: right 90% of the time, and too sure ------------------------------------------------------


def sure_mu(g, p=0.9):
    return p * math.log(2 * g) + (1 - p) * math.log(2 * (1 - g))


def brink(p):
    """The chance 1 - g given to the other side at which the growth rate is 0."""
    return brentq(lambda x: sure_mu(1 - x, p), 1e-12, 1 - p)


chance84 = {
    (g, n): two_ahead(n, 0.9, 2 * g, 2 * (1 - g))
    for g in (0.9, 0.999, 0.9999)
    for n in (10, 100, 1000, 10000, 100000)
}
for row, g in zip(c.table("tbl-how-sure"), (0.9, 0.99, 0.999, 0.9999), strict=True):
    c.cell(f"tbl-how-sure {g}: your side", g, row[0].strip("*"))
    c.cell(f"tbl-how-sure {g}: the other side", 1 - g, row[1])
    c.cell(f"tbl-how-sure {g}: a right bet", 2 * g, row[2].strip("×"))
    c.cell(f"tbl-how-sure {g}: a wrong bet", 2 * (1 - g), row[3].strip("×"))
    c.cell(f"tbl-how-sure {g}: growth", sure_mu(g), row[4].strip("*"))
c.holds(
    "tbl-how-sure: with every line a wrong bet leaves a tenth",
    all(
        abs((1 - a) / (1 - b) - 10) < 1e-6
        for a, b in ((0.9, 0.99), (0.99, 0.999), (0.999, 0.9999))
    )
    and says(
        "But with every line a wrong bet leaves you only a tenth of what it left you before."
    ),
)
c.prose("The brink lies between the last two lines, at <>.", 1 - brink(0.9))
c.prose(
    "If you are right in 80% of the bets, you may not say more than <>. If you are right in 60% of them, you may not say more than <>.",
    1 - brink(0.8),
    1 - brink(0.6),
)
c.holds(
    "8.4: the less often you are right, the less sure you may be",
    all(
        brink(a) > brink(b)
        for a, b in zip(np.arange(0.55, 0.96, 0.05), np.arange(0.6, 1.0, 0.05))
    ),
)
c.prose(
    "It is the <> of the page, because eight right bets in ten are <>.",
    1 - brink(0.8),
    0.8,
)
c.prose(
    r"The growth rate is $\mu(2g - 1; p) = p \log 2g + q \log 2(1 - g)$, which is the Market's log-loss, $\log 2$, minus yours.",
)
c.holds(
    "8.4: the growth rate is largest at g = p",
    all(sure_mu(g) <= sure_mu(0.9) for g in np.linspace(0.5, 0.9999, 2000)),
)
c.prose(
    "If you give the other side 0.1%, it is <>, just below the 90% that you get.",
    c_share(0.999),
)
c.prose(
    "it is <> after 100 bets, <> after 1,000, and still <> after 100,000.",
    math.exp(chance84[0.999, 100][0]),
    math.exp(chance84[0.999, 1000][0]),
    math.exp(chance84[0.999, 100000][0]),
)
c.prose(
    "If you give it 0.01%, $c(2g - 1)$ is <>, above your 90%, and the chance goes to 0: <> after 100 bets, and <> after 1,000.",
    c_share(0.9999),
    math.exp(chance84[0.9999, 100][0]),
    math.exp(chance84[0.9999, 1000][0]),
)
for col, g in zip(range(2, 5), (0.9, 0.999, 0.9999), strict=True):
    c.holds(
        f"tbl-n 8.4 g = {g}: the factors",
        f"{2 * g:g}^{{N_n}}" in T84[0][col].replace(" ", ""),
    )
    c.cell(f"tbl-n 8.4 g = {g}: growth", sure_mu(g), T84[1][col])
    c.cell(f"tbl-n 8.4 g = {g}: the share needed", c_share(g), T84[2][col])
    chance_cell(f"tbl-n 8.4 g = {g}: after 100", *chance84[g, 100], T84[3][col])
    chance_cell(f"tbl-n 8.4 g = {g}: after 1,000", *chance84[g, 1000], T84[4][col])
c.prose(
    "Your growth rate is just above 0. The chance of ending ahead is <>. Now slide $n$ up. With 1,000 bets the chance is <>, and with 100,000 it is still only <>.",
    math.exp(chance84[0.999, 10][0]),
    math.exp(chance84[0.999, 1000][0]),
    math.exp(chance84[0.999, 100000][0]),
)
c.holds("8.4 step 1: just above 0", 0 < sure_mu(0.999) < 0.002)
c.prose(
    "The growth rate jumps to <>, and after ten bets the gambler in the middle holds ×<>.",
    sure_mu(0.9),
    math.exp(10 * sure_mu(0.9)),
)
sci_holds(
    "8.4 step 2: the miss after 100",
    chance84[0.9, 100][1] / LOG10,
    r"1.2 \times 10^{-6}",
)
sci_holds(
    "tbl-n 8.4: the calibrated miss after 1,000",
    chance84[0.9, 1000][1] / LOG10,
    r"3.6 \times 10^{-51}",
)
c.prose(
    "It shows the least that you may give the other side: <> if you are right 90% of the time, <> at 80%, and <> at 60%.",
    brink(0.9),
    brink(0.8),
    brink(0.6),
    about=True,
)
c.holds(
    "8.4: the 70% model is just past the 60% coin's brink", 0.7 > 1 - brink(0.6) > 0.69
)
c.prose(
    "a model that is right 90% of the time and gives the other side less than <> goes broke in the long run.",
    brink(0.9),
)

# 8.5: one dot of a calibration plot -----------------------------------------------------------


def wobble(n, g):
    return math.sqrt(g * (1 - g) / n)


def caught(n, g, p):
    """The chance that N/n is more than two give-or-takes off g, and the chance that it isn't,
    each summed over its own counts.
    """
    k = np.arange(n + 1)
    off = np.abs(k / n - g) > 2 * wobble(n, g) + 1e-12
    pmf = binom_dist.pmf(k, n, p)
    return float(pmf[off].sum()), float(pmf[~off].sum())


G85, P85 = 0.145, 0.275
c.prose(
    "In the group of 1,000 trees between 10% and 20%, the model said <>. Let the true chance be <>.",
    G85,
    P85,
)
c.prose(
    "In a group of 1,200, about the size of the real one, the miss is <> give-or-takes, and the test says",
    (P85 - G85) / wobble(1200, G85),
)
sci_holds(
    "8.5: the chance at 1,200 misses 1 by",
    math.log10(caught(1200, G85, P85)[1]),
    r"1.8 \times 10^{-19}",
)
for col, n in zip(range(2, 5), (10, 100, 1200), strict=True):
    lo, hi = binom_dist.ppf(0.025, n, P85) / n, binom_dist.ppf(0.975, n, P85) / n
    band = T85[0][col].split(" to ")
    c.cell(f"tbl-n 8.5 n = {n}: the band's bottom", lo, band[0])
    c.cell(f"tbl-n 8.5 n = {n}: the band's top", hi, band[1])
    c.cell(
        f"tbl-n 8.5 n = {n}: the give-or-take",
        100 * wobble(n, G85),
        T85[1][col].split()[0],
    )
    c.cell(f"tbl-n 8.5 n = {n}: the miss", (P85 - G85) / wobble(n, G85), T85[2][col])
    got, rest = caught(n, G85, P85)
    if T85[3][col].startswith("$1 - "):
        sci_holds(f"tbl-n 8.5 n = {n}: the chance", math.log10(rest), T85[3][col])
    else:
        c.cell(f"tbl-n 8.5 n = {n}: the chance", got, T85[3][col])
c.prose(
    "It stays near <>, the bell curve's chance beyond two give-or-takes, however large the group is.",
    2 * norm.sf(2),
)
c.holds(
    "8.5: more than two give-or-takes off in about one group in twenty, by luck",
    all(
        0.02 < caught(n, g, g)[0] < 0.08
        for n in (100, 200, 600, 1251, 2711, 10000)
        for g in (0.15, 0.3, 0.5, 0.854)
    )
    and says(
        "Often the line is drawn at two. Luck alone crosses that line in about one group in twenty."
    ),
)
c.prose(
    "In a group of 100 bets the test catches this with the chance <>, and in a group of 10,000 bets with the chance <>.",
    caught(100, 0.5, 0.52)[0],
    caught(10000, 0.5, 0.52)[0],
)
c.holds(
    "8.5: as the group grows, the chance goes to 1",
    all(
        caught(b, 0.5, 0.52)[0] > caught(a, 0.5, 0.52)[0]
        for a, b in ((600, 2_000), (2_000, 10_000), (10_000, 20_000))
    )
    and caught(20_000, 0.5, 0.52)[1] < 1e-3
    and says("As the group grows, the chance goes to 1."),
)
c.holds(
    "8.5: at 100 bets the 52% forecaster is caught hardly more often than a calibrated one",
    0 < caught(100, 0.5, 0.52)[0] - caught(100, 0.5, 0.5)[0] < 0.02,
)
c.prose(
    'The miss is <> give-or-takes on average, and the test says "not luck" with the chance <>. In a group of 10 bets, the chance is only <>.',
    (P85 - G85) / wobble(100, G85),
    caught(100, G85, P85)[0],
    caught(10, G85, P85)[0],
)
c.prose(
    'Still the test says "not luck" with the chance <> in a group of 100 bets, <> in a group of 1,000, and <> in a group of 10,000.',
    caught(100, 0.5, 0.5)[0],
    caught(1000, 0.5, 0.5)[0],
    caught(10000, 0.5, 0.5)[0],
)
c.prose(
    "In a group of 100 the test catches it with the chance <>, and in a group of 600 with <>. Keep sliding, and at 10,000 bets it is <>.",
    caught(100, 0.5, 0.52)[0],
    caught(600, 0.5, 0.52)[0],
    caught(10000, 0.5, 0.52)[0],
)
c.prose(
    r"Two give-or-takes are 3 points when $\sqrt{n} = 2\sqrt{0.21}/0.03 = <>$, which is $n = <>$.",
    2 * math.sqrt(0.21) / 0.03,
    (2 * math.sqrt(0.21) / 0.03) ** 2,
    about=True,
)
c.holds("8.5 exercise 5: about half of the time", 0.4 < caught(933, 0.3, 0.33)[0] < 0.6)

# 8.6: the ten bets, on and on -----------------------------------------------------------------
TEN_P = [0.8, 0.1, 0.1]
TEN_F = [0.999 / 0.8, 0.999 / 0.2, 0.001 / 0.2]


def ten_logs(th):
    return [math.log1p(th * (f - 1)) for f in TEN_F]


def ten_mu(th):
    return sum(p * x for p, x in zip(TEN_P, ten_logs(th), strict=True))


def ten_mean(th):
    return sum(p * (1 + th * (f - 1)) for p, f in zip(TEN_P, TEN_F, strict=True))


r86 = {
    (th, n): three_ahead(n, TEN_P, ten_logs(th))
    for th in (1, 0.65, 0.5, 0.25)
    for n in (10, 100, 1000)
}
top = minimize_scalar(
    lambda th: -ten_mu(th), bounds=(0, 1), method="bounded", options={"xatol": 1e-10}
).x
edge = brentq(ten_mu, top, 1)
c.holds(
    "8.6: the factors of the full bet are 1.24875, 4.995 and 0.005",
    np.allclose(TEN_F, [1.24875, 4.995, 0.005], atol=1e-12),
)
c.prose(r"$\theta \times <> + (1 - \theta) = 1 + <>\,\theta$", TEN_F[0], TEN_F[0] - 1)
c.holds(
    "8.6: Z_n's three bases",
    says(
        r"(1 + 0.24875\,\theta)^{N_{n,1}} \, (1 + 3.995\,\theta)^{N_{n,2}} \, (1 - 0.995\,\theta)^{N_{n,3}}"
    )
    and np.allclose([f - 1 for f in TEN_F], [0.24875, 3.995, -0.995], atol=1e-12),
)
c.holds(
    "8.6: the mean of one factor is 1 + 0.499 theta",
    all(abs(ten_mean(th) - (1 + 0.499 * th)) < 1e-12 for th in np.linspace(0, 1, 21)),
)
c.holds(
    "8.6: the ten bets are the gambler in the middle",
    [round(10 * p) for p in TEN_P] == [8, 1, 1],
)
c.prose(
    r"With the full bet $\mu(1; \vec p) = <>$, and $e^{10\mu(1; \vec p)} = <>$: \$100 end as \$<>. With half of it $\mu(\frac12; \vec p) = <>$, and $e^{10\mu(\frac12; \vec p)} = <>$: \$100 end as \$<>.",
    ten_mu(1),
    math.exp(10 * ten_mu(1)),
    100 * math.exp(10 * ten_mu(1)),
    ten_mu(0.5),
    math.exp(10 * ten_mu(0.5)),
    100 * math.exp(10 * ten_mu(0.5)),
    about=True,
)
c.prose(
    r"Its top is at $\theta = <>$, where $\mu(\theta; \vec p) = <>$.", top, ten_mu(top)
)
c.prose(r"Past the top it falls, through 0 at a brink, $\theta = <>$.", edge)
c.holds(
    "8.6: on and on, the full bet goes to nothing, and half of it grows without end",
    ten_mu(1.0) < 0 < ten_mu(0.5)
    and "the full bet takes your money down to nothing, and half of it makes your money grow without end."
    in c.text,
)
c.prose(
    "With the full bet it is <> after 10 bets, <> after 100, and $1.6 \\times 10^{-4}$ after 1,000. With half of it, it is <>, $1 - 3.1 \\times 10^{-4}$ and $1 - 1.0 \\times 10^{-27}$.",
    math.exp(r86[1, 10][0]),
    math.exp(r86[1, 100][0]),
    math.exp(r86[0.5, 10][0]),
)
sci_holds(
    "8.6: the full bet after 1,000", r86[1, 1000][0] / LOG10, r"1.6 \times 10^{-4}"
)
sci_holds(
    "8.6: half after 100 misses 1 by", r86[0.5, 100][1] / LOG10, r"3.1 \times 10^{-4}"
)
sci_holds(
    "8.6: half after 1,000 misses 1 by",
    r86[0.5, 1000][1] / LOG10,
    r"1.0 \times 10^{-27}",
)
for col, th in zip(range(2, 6), (1, 0.65, 0.5, 0.25), strict=True):
    c.cell(f"tbl-n 8.6 theta = {th}: the mean of one factor", ten_mean(th), T86[0][col])
    c.cell(f"tbl-n 8.6 theta = {th}: growth", ten_mu(th), T86[1][col])
    money_cell(
        f"tbl-n 8.6 theta = {th}: the mean after 100",
        100 * math.log(ten_mean(th)),
        T86[2][col],
    )
    money_cell(
        f"tbl-n 8.6 theta = {th}: the middle after 100", 100 * ten_mu(th), T86[3][col]
    )
    chance_cell(f"tbl-n 8.6 theta = {th}: after 100", *r86[th, 100], T86[4][col])
    chance_cell(f"tbl-n 8.6 theta = {th}: after 1,000", *r86[th, 1000], T86[5][col])
c.holds(
    "tbl-n 8.6: a smaller share is surer to be ahead, at 100 and at 1,000 bets",
    all(
        r86[1, n][1] > r86[0.65, n][1] > r86[0.5, n][1] > r86[0.25, n][1]
        for n in (100, 1000)
    ),
)
c.holds(
    "tbl-n 8.6: and its middle grows slower",
    ten_mu(0.65) > ten_mu(0.5) > ten_mu(0.25) > 0 > ten_mu(1),
)
c.prose(
    "After 100 bets, <> of its mean comes from the gamblers for whom the model was never wrong, and that is only one gambler in about <>.",
    ((TEN_P[0] * TEN_F[0] + TEN_P[1] * TEN_F[1]) / ten_mean(1)) ** 100,
    round(1 / 0.9**100, -3),
    about=True,
)
c.prose(
    r"The gambler in the middle holds ×<>, the \$14.77 of the ten bets, while the mean is ×<>.",
    math.exp(10 * ten_mu(1)),
    ten_mean(1) ** 10,
)
sci_holds(
    "8.6 step 1: the mean at 100", 100 * math.log10(ten_mean(1)), r"3.8 \times 10^{17}"
)
sci_holds(
    "8.6 step 1: the mean at 1,000",
    1000 * math.log10(ten_mean(1)),
    r"6.3 \times 10^{175}",
)
c.prose(
    "You bet as if UP had <>, the average of 99.9% and the Market's 80%. The gambler in the middle holds ×<>, the \\$385 of @tbl-half, and the chance of ending ahead is <>.",
    0.5 * 0.999 + 0.5 * 0.8,
    math.exp(10 * ten_mu(0.5)),
    math.exp(r86[0.5, 10][0]),
)
grid = np.round(np.arange(0, 1.0001, 0.05), 2)
c.holds(
    "8.6 step 3: on the slider the growth rate is largest at 65%",
    grid[np.argmax([ten_mu(th) for th in grid])] == 0.65,
)
c.prose("It is largest at 65%, <>.", ten_mu(0.65))
sci_holds(
    "8.6 step 3: the middle at 100", 100 * ten_mu(0.65) / LOG10, r"1.8 \times 10^{6}"
)
ratio = math.exp(100 * (ten_mu(0.65) - ten_mu(0.5)))
c.holds(
    f"8.6 step 3: two and a half times as much as with half ({ratio:.2f})",
    2.4 < ratio < 2.6,
)
c.prose(
    "It is largest at 65%, <>. At 95% it is still <>, and at 100% it is <>. So the brink lies between these two.",
    ten_mu(0.65),
    ten_mu(0.95),
    ten_mu(1),
)
c.holds("8.6 step 4: the brink lies between 95% and 100%", 0.95 < edge < 1)
c.prose(
    r"With the full bet it is $0.8 \log <> + 0.1 \log <> + 0.1 \log <> = <>$, and you go broke. With half of it, it is $0.8 \log <> + 0.1 \log <> + 0.1 \log <> = <>$. With a quarter it is $0.8 \log <> + 0.1 \log <> + 0.1 \log <> = <>$.",
    *TEN_F,
    ten_mu(1),
    *(1 + 0.5 * (f - 1) for f in TEN_F),
    ten_mu(0.5),
    *(1 + 0.25 * (f - 1) for f in TEN_F),
    ten_mu(0.25),
)
c.holds(
    "8.6 exercise 4: the printed factors give the printed sums",
    [
        round(0.8 * math.log(a) + 0.1 * math.log(b) + 0.1 * math.log(d), 4)
        for a, b, d in (
            (1.24875, 4.995, 0.005),
            (1.124375, 2.9975, 0.5025),
            (1.0622, 1.99875, 0.75125),
        )
    ]
    == [-0.1913, 0.1347, 0.0889],
)
c.prose(
    r"So $e^{10 \times 0.1347} = <>$ is the \$<> of @tbl-half again.) [The box about the long run](#long-run) finds the top of this hill, at <>.",
    math.exp(10 * 0.1347),
    385,
    top,
    about=True,
)

# 8.7: the fifth thing, and the letters -------------------------------------------------------
c.prose(
    r"The mean of $Z_n$ is the mean of $V_k$ to the power $n$, here $<>^n$, and the gambler in the middle holds $e^{n\,\mathbb{E}[W_k]}$, here $e^{<>\,n}$.",
    race_mean(CHANCES),
    race_mu(CHANCES),
)
c.prose(
    "the model with 1,000 trees was right <> times in 100. On new ones it was right <> times.",
    round(100 * past["1000"]["right"]),
    round(100 * right(T[1000])),
)
c.prose(
    "On the 60% coin a model that says 70% loses in a long game, and still it beats the Market in <> out of 100 tests with 100 tosses each.",
    round(100 * math.exp(below(100, 0.7)[0])),
)
advice = c.table("tbl-three-shares")
for col, k in ((1, 100), (2, 1000), (3, 3000)):
    grew = found["share_growth"][str(k)]
    c.cell(f"tbl-three-shares {k}: all of it", grew[-1], advice[0][col])
    c.cell(
        f"tbl-three-shares {k}: half", grew[found["shares"].index(0.5)], advice[1][col]
    )
    c.cell(f"tbl-three-shares {k}: from the past", picked[k], advice[2][col])
c.holds(
    "8.7: with more trees the model gets surer of itself",
    [found["trees"][str(k)]["surest"] for k in (100, 1000, 3000)]
    == sorted(found["trees"][str(k)]["surest"] for k in (100, 1000, 3000)),
)
c.holds(
    "8.7: every word ruins you with 1,000 and 3,000 trees, and both other rows make you rich",
    all(
        num(advice[0][k]) < 0 < min(num(advice[1][k]), num(advice[2][k]))
        for k in (2, 3)
    ),
)
c.holds(
    "8.7: the model with 100 trees does best with the share from the past",
    num(advice[2][1]) > max(num(advice[0][1]), num(advice[1][1])),
)
c.prose("After 100 tosses that is <>, give or take <>", loss(0.55), loss_sd(0.55) / 10)

# --- the notation pass (Ravi, 2026-12-21) -----------------------------------------------
# Every page says who decides what, a letters column holds symbols only, and no old form is left.
for snippet in (
    "z_n(N_{n,1}, N_{n,2}, N_{n,3}; \\vec\\lambda, \\vec o)",
    "**Who decides what.** You decide the split $\\vec\\lambda$.",
    "**Who decides what.** You decide the model, and with it $g$, the chance that it names,",
    "**Who decides what.** The model decides every bet, and the Market's prices are given.",
    "**Who decides what.** You decide $g$, and so the stake $2g - 1$.",
    "**Who decides what.** The forecaster decides $g$, the chance that it names.",
    "**Who decides what.** You decide $\\theta$, your share of the full bet.",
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
    "\\$c = \\\\log",
    "h > c\\\\,n",
    "\\$c\\$ is",
    "\\\\mu = [-+]?0\\.\\d",
):
    c.holds(f"no Part 8 page writes {old}", not re.search(old, c.raw))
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
