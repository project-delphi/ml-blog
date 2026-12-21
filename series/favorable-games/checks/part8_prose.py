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
    and "On Ada it is exactly 1 dollar, and on Cobol only 80 cents." in c.text,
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
c.prose(
    "If you kept these \\$10 in your pocket, the growth rate would be <> and not <>.",
    0.3 * log(1.3) + 0.7 * log(0.9),
    growth((50, 30, 20)),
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
    "You bet \\$<> on heads and \\$<> on tails. A heap of \\$<> on heads and \\$<> on tails always brings back \\$<>. What is left is a bet of \\$<> on heads.",
    60,
    40,
    40,
    40,
    80,
    20,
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
c.prose("On this coin it is <>.", min(says))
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
    "55% earns three quarters of the truth",
    0.73 < earns[1] / earns[2] < 0.77
    and "A model that says 55% earns three quarters of what the truth would earn."
    in c.text,
)
c.prose(r"the stake is $0.55 - 0.45 = <>\%$", 10)
c.prose(r"Its penalty is $-\log \frac12 = <>$ for a head and for a tail", math.log(2))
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
    "It never gives a side more than <>, even if the Market is much surer and right.",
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
    "The truth has the log-loss <> and grows at $0.693 - 0.611 = <>$, so A earns $0.061/0.082$, about three quarters of it.",
    _L(0.7, 0.7),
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


def _ten(s):
    return 100 * (2 * s) ** 9 * 2 * (1 - s)


c.prose(r"So you hold $100 \times 1.8^9 \times 0.2 = <>$ dollars.", _ten(0.9))
c.prose(
    r"Your penalties are $-\log 0.9 = <>$ nine times and $-\log 0.1 = <>$ once, so your log-loss is $(9 \times 0.105 + 2.303)/10 = <>$.",
    -math.log(0.9),
    -math.log(0.1),
    (9 * 0.105 + 2.303) / 10,
)
c.holds(
    "the exact log-loss with 90% rounds to 0.325",
    round((9 * -math.log(0.9) - math.log(0.1)) / 10, 3) == 0.325,
)
c.prose(r"and you hold $100 \times 1.998^9 \times 0.002 = <>$ dollars.", _ten(0.999))
c.prose(
    r"Your log-loss is $(9 \times 0.001 + 6.908)/10 = <>$, just below the Market's <>.",
    (9 * 0.001 + 6.908) / 10,
    math.log(2),
)
c.prose("and you have earned \\$<>.", _ten(0.999) - 100)
c.prose("You hold \\$<>. Nine right bets at 99.99%", _ten(0.9999))
c.prose(r"It should win about $2\% \times 1{,}000 = <>$ times.", 20)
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
    r"you gave DOWN $0.25 \times 0.999 + 0.75 \times 0.20 = <>$, and your factor is $0.39975/0.20 = <>$.",
    0.39975,
    _f[1],
)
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
    "So its Brier score is $(8 \\times <>^2 + 2 \\times <>^2)/10 = <>$.",
    0.2,
    0.8,
    float(((1 - mkt) ** 2).mean()),
)
c.prose(
    "So your Brier score is $(9 \\times <>^2 + <>^2)/10 = <>$.",
    0.001,
    0.999,
    float(((1 - you) ** 2).mean()),
)
c.prose(
    "By the log-loss you are the worse one, <> against the Market's <>, and your \\$100 became \\$<>.",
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
    c.cell(f"tbl-scores {row[0]}: Brier", brier(q), row[3])
    c.cell(f"tbl-scores {row[0]}: log-loss", log_loss(q), row[4])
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
    "Say that a forecaster names <> every half-hour, which is the share of UPs among these bets.",
    came.mean(),
)
c.prose(
    "It is right only when DOWN comes, in <> of the bets. Its log-loss is <>,",
    right(always),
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
c.prose(
    r"a dot can be off by $\sqrt{0.5 \times 0.5/600} = <>$, two points,",
    math.sqrt(0.25 / 600),
)
c.holds(
    "1,000 trees has a middle group of about 600 bets",
    any(550 <= n <= 700 for n in np.bincount(group)[3:7]),
)
c.holds(
    "the model was right in 99% of the old half-hours",
    "[Part 8.4](../favorable-games-too-sure/) found the model with 1,000 trees right in 99% of them."
    in c.text,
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
rain = 30 * 0.8**2 + 70 * 0.2**2
c.prose(r"so these days cost $30 \times <> + 70 \times <> = <>$.", 0.64, 0.04, rain)
c.prose(r"so the Brier score is $44/200 = <>$.", 2 * rain / 200)
honest = 30 * 0.7**2 + 70 * 0.3**2
c.prose(
    r"and $30 \times <> + 70 \times <> = <>$ on each half, so a Brier score of $42/200 = <>$.",
    0.49,
    0.09,
    honest,
    2 * honest / 200,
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
    "The difference comes from the <> sure mistakes of",
    miss.sum(),
)
c.prose(
    "pays a Brier penalty of <> on average, and the Market, which was less sure, pays <>. In the log-loss the model pays <> and the Market <>. In the other <> bets",
    b_tree[miss].mean(),
    b_mkt[miss].mean(),
    l_tree[miss].mean(),
    l_mkt[miss].mean(),
    (~miss).sum(),
)
gain_b = (b_mkt - b_tree)[~miss].sum()
loss_b = (b_tree - b_mkt)[miss].sum()
gain_l = (l_mkt - l_tree)[~miss].sum()
loss_l = (l_tree - l_mkt)[miss].sum()
c.holds(
    f"in the other bets the model is better by both scores: Brier {gain_b:.1f}, log {gain_l:.1f}",
    gain_b > 0 and gain_l > 0,
)
c.holds(
    f"Brier charges the sure mistakes about as much as the gain: {loss_b:.1f} against {gain_b:.1f}",
    0.9 < loss_b / gain_b < 1.2,
)
c.holds(
    f"the log-loss charges them four times as much: {loss_l / gain_l:.2f}",
    round(loss_l / gain_l) == 4
    and "The log-loss charges them four times as much." in c.text,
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
    "The log-loss gave A <> and B <>.",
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
c.prose(
    "but it puts 1,000 trees only <> behind the Market, while your money falls by <> a half-hour.",
    brier(T[1000]) - brier(M),
    log_loss(T[1000]) - log_loss(M),
    about=True,
)
c.holds(
    "the Brier score ranks the four as the money does",
    brier(T[100]) < brier(M) < brier(T[1000]) < brier(always),
)
c.prose(
    "It gives one side less than 1% in <> bets, and the Market does so in <>.",
    int(((T[1000] < 0.01) | (T[1000] > 0.99)).sum()),
    int(((M < 0.01) | (M > 0.99)).sum()),
)
c.prose(
    "your one sure mistake, <>, costs less than the Market's two careful ones, $2 \\times 0.64 = <>$.",
    0.999**2,
    2 * 0.64,
)
c.prose("2% more money adds $\\log 1.02 = <>$ to the log.", log(1.02))
c.prose(
    "Their log-loss is 0.3096. That is better than *both*, and $0.3348 - 0.3096 = <>$ is the average step in the second row.",
    0.3348 - 0.3096,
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
    "A model of boosted trees bets <> times on the price of electricity.", len(bets)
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
    r"So the growth rate is half of Kelly's on the coin: $\frac12 \times <> = <>$.",
    MU60,
    race_mu(CHANCES),
)
c.holds(
    "8.1: the growth rate is exactly half of Kelly's",
    abs(race_mu(CHANCES) - MU60 / 2) < 1e-15,
)
C55 = math.log(1 / 0.8) / math.log(1.2 / 0.8)
c.prose("Byte wins with the chance $0.3/0.5 = <>$", 0.6)
c.prose(
    "you are ahead when Byte wins more than <> of the races that Ada doesn't win", C55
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
n_gdp = math.ceil(math.log(WORLD_GDP) / math.log(1.2))
c.holds(
    "8.1: 1.2^n first passes the world's GDP at 178 races",
    n_gdp == 178 and 1.2**177 < WORLD_GDP < 1.2**178,
)
c.prose(
    "the mean of a dollar passes the world's GDP for a year, about \\$117 trillion, after <> races",
    n_gdp,
)
sci_holds("8.1: 0.3^178", 178 * math.log10(0.3), r"8.5 \times 10^{-94}")
c.holds(
    "8.1: the page says 0.3^178 = 8.5 x 10^-94",
    says(r"$0.3^{178} = 8.5 \times 10^{-94}$"),
)
# the steps
c.prose(
    r"The mean of a dollar grows from ×<> to $\times 4.0 \times 10^{8}$ and $\times 1.0 \times 10^{86}$, and the gambler in the middle from ×<> to ×<> and $\times 5.3 \times 10^{43}$. The chance of ending ahead climbs from <> to <>, and then to $1 - 5.4 \times 10^{-13}$.",
    race_mean(CHANCES) ** 100,
    math.exp(100 * race_mu(CHANCES)),
    math.exp(1000 * race_mu(CHANCES)),
    math.exp(r81[CHANCES, 100][0]),
    math.exp(r81[CHANCES, 1000][0]),
    about=True,
)
sci_holds(
    "8.1 step 1: the mean at 1,000", 1000 * math.log10(1.02), r"4.0 \times 10^{8}"
)
sci_holds(
    "8.1 step 1: the mean at 10,000", 10000 * math.log10(1.02), r"1.0 \times 10^{86}"
)
sci_holds(
    "8.1 step 1: the middle at 10,000",
    10000 * race_mu(CHANCES) / LOG10,
    r"5.3 \times 10^{43}",
)
sci_holds(
    "8.1 step 2: the mean at 100 on Byte", 100 * math.log10(1.2), r"8.3 \times 10^{7}"
)
sci_holds(
    "8.1 step 2: the chance at 100 on Byte",
    r81[BYTE, 100][0] / LOG10,
    r"5.2 \times 10^{-53}",
)
c.prose(
    r"The growth rate per race is <>. With 100 races the mean is ×<>, the gambler in the middle holds ×<>, and the chance of ending ahead is <>.",
    race_mu(SPLIT4),
    race_mean(SPLIT4) ** 100,
    math.exp(100 * race_mu(SPLIT4)),
    math.exp(r81[SPLIT4, 100][0]),
    about=True,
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
    "That is more than 1 when $b$ is more than 55.0% of 480, which is <>. So Byte must win at least <> of them. Byte wins 60% of them on average, which is <>.",
    C55 * 480,
    math.floor(C55 * 480) + 1,
    0.6 * 480,
)
c.prose(
    r"that is, when $n > <>/<> = <>$. So after <> races.",
    math.log(WORLD_GDP),
    math.log(1.2),
    math.log(WORLD_GDP) / math.log(1.2),
    n_gdp,
)
c.holds(
    "8.1 exercise 6: the printed division round-trips",
    abs(32.39 / 0.1823 - 177.7) < 0.05,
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
    "The truth, $g = 60\\%$, has the smallest log-loss in the long run, <>.", loss(0.6)
)
c.holds(
    "8.2: the truth has the smallest log-loss of every g",
    all(loss(g) > loss(0.6) for g in np.linspace(0.5, 0.8, 301) if abs(g - 0.6) > 1e-9),
)
c.prose(
    "But after 100 tosses it is below the Market's in only <> of the games, less often than the model that says 55%, with its <>.",
    math.exp(below(100, 0.6)[0]),
    math.exp(below(100, 0.55)[0]),
)
c.prose(
    "so its log-loss wobbles twice as much, <> after 100 tosses against <>.",
    loss_sd(0.6) / 10,
    loss_sd(0.55) / 10,
)
c.holds("8.2: twice as much", 1.9 < loss_sd(0.6) / loss_sd(0.55) < 2.1)
c.prose(
    "Its log-loss settles at <>, just above the Market's. After 100 tosses it wobbles by <>, so it beats the Market in <> of the games, and after 10,000 tosses still in <>.",
    loss(0.7),
    loss_sd(0.7) / 10,
    math.exp(below(100, 0.7)[0]),
    math.exp(below(10000, 0.7)[0]),
)
c.prose(
    "Your log-loss is <> ± <>, then <> ± <> and <> ± <>. The band closes in on the line, far below the Market's dashed line at <>.",
    loss(0.55),
    loss_sd(0.55) / 10,
    loss(0.55),
    loss_sd(0.55) / math.sqrt(1000),
    loss(0.55),
    loss_sd(0.55) / 100,
    math.log(2),
)
c.prose(
    "Its log-loss settles lower, at <>, but it wobbles by <>. So it is below the Market's in only <> of the games. With 1,000 tosses it is <>.",
    loss(0.6),
    loss_sd(0.6) / 10,
    math.exp(below(100, 0.6)[0]),
    math.exp(below(1000, 0.6)[0]),
)
c.prose(
    "Its stake is <>, and its log-loss settles at <>, above the Market's. But with 100 tosses the chance that it is below the Market's is still <>. Slide on: <> with 1,000 tosses, <> with 10,000, and <> with 100,000.",
    2 * 0.7 - 1,
    loss(0.7),
    math.exp(below(100, 0.7)[0]),
    math.exp(below(1000, 0.7)[0]),
    math.exp(below(10000, 0.7)[0]),
    math.exp(below(100000, 0.7)[0]),
)
c.prose(
    "Their growth rates are <> and <> a toss. After 100 tosses the model that says 60% is below the Market's log-loss in <> of the games, and the model that says 80% in only <>.",
    math.log(2) - loss(0.6, 0.7),
    math.log(2) - loss(0.8, 0.7),
    math.exp(below(100, 0.6, 0.7)[0]),
    math.exp(below(100, 0.8, 0.7)[0]),
)
gap70 = loss(0.7) - math.log(2)
c.prose(
    "has a log-loss that settles at <>, which is <> above the Market's. One of its penalties has the standard deviation <>.",
    loss(0.7),
    gap70,
    loss_sd(0.7),
)
c.prose(
    r"It is as small as <> when $\sqrt{n} = <>/<> = <>$, so after about $<>^2 \approx <>$ tosses.",
    gap70,
    loss_sd(0.7),
    gap70,
    0.4151 / 0.00245,
    169.4,
    28700,
    about=True,
)
c.holds(
    "8.2 exercise 6: 169.4 squared is 28,700 to the hundred",
    round(169.4**2, -2) == 28700,
)
c.holds(
    "8.2 exercise 6: the exact crossing is near 28,700 too",
    abs((loss_sd(0.7) / gap70) ** 2 - 28700) < 300,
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
c.prose(
    "And from <> half-hours on, which is about six weeks, not a single stretch shrank.",
    1995,
)
c.holds("8.3: 1,995 half-hours are about six weeks", abs(1995 / 336 - 6) < 0.1)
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
mid1440 = float(np.median(stretch(1440)))
sci_holds("8.3: the middle stretch of 30 days", mid1440 / LOG10, r"2.2 \times 10^{16}")
c.holds("8.3: and that is more than the world's GDP", math.exp(mid1440) > WORLD_GDP)
c.prose(
    r"In the stretch in the middle \$1 became ×<>, and in the worst one $\times 3.0 \times 10^{-12}$. Your money shrank in <> of the stretches, while the bell curve says <>.",
    math.exp(float(np.median(stretch(336)))),
    shrank(336),
    bag(336),
    about=True,
)
c.prose(
    "For a day the two are close, <> and <>. A single bet lost money in <> of the half-hours",
    shrank(48),
    bag(48),
    shrank(1),
    about=True,
)
c.prose(
    r"The share of stretches that shrank falls from <> to <> and to <>, while the bell curve says <>, then $4.4 \times 10^{-4}$ and $4.4 \times 10^{-5}$. The worst stretch of 2,000 half-hours still turned \$1 into ×<>.",
    shrank(1000),
    shrank(1440),
    shrank(2000),
    bag(1000),
    math.exp(float(stretch(2000).min())),
)
sci_holds(
    "8.3 step 3: the bag at 30 days", math.log10(bag(1440)), r"4.4 \times 10^{-4}"
)
sci_holds(
    "8.3 step 4: the worst of 10,000",
    float(stretch(10000).min()) / LOG10,
    r"2.9 \times 10^{54}",
)
c.holds("8.3: 30 days are 1,440 half-hours", 30 * 48 == 1440)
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
c.prose(
    r"For a model that is right 90% of the time that is $\mu(0.8; 0.9) = <>$ a bet.",
    sure_mu(0.9),
)
c.prose(
    r"For a model that is right 90% of the time the brink is at $1 - g = <>$. At 0.1% you still grow, by <> a bet. At 0.01% you lose <> a bet.",
    brink(0.9),
    sure_mu(0.999),
    -sure_mu(0.9999),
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
    "The growth rate is <> a bet, and you end ahead with the chance <>, because you need nine or ten right bets.",
    sure_mu(0.999),
    math.exp(chance84[0.999, 10][0]),
)
c.holds(
    "8.4: nine or ten right bets",
    abs(math.exp(chance84[0.999, 10][0]) - binom_dist.sf(8, 10, 0.9)) < 1e-12,
)
c.prose(
    "The chance is <>, <>, <> and <>. It goes to 1, but very slowly.",
    math.exp(chance84[0.999, 100][0]),
    math.exp(chance84[0.999, 1000][0]),
    math.exp(chance84[0.999, 10000][0]),
    math.exp(chance84[0.999, 100000][0]),
)
c.prose(
    "The growth rate is <>, and after ten bets the gambler in the middle holds ×<>.",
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
    r"The growth rate is <>. After 100 bets the gambler in the middle holds $\times 1.3 \times 10^{-10}$, and the chance of ending ahead is <>. After 1,000 bets it is <>.",
    sure_mu(0.9999),
    math.exp(chance84[0.9999, 100][0]),
    math.exp(chance84[0.9999, 1000][0]),
)
sci_holds(
    "8.4 step 3: the middle after 100",
    100 * sure_mu(0.9999) / LOG10,
    r"1.3 \times 10^{-10}",
)
c.prose(
    "If you are right 90% of the time, the surest forecast that still grows gives the other side <>. If you are right 80% of the time, it gives it <>, and at 60% it gives it <>. So on the 60% coin the brink is at $g = <>$",
    brink(0.9),
    brink(0.8),
    brink(0.6),
    1 - brink(0.6),
    about=True,
)
c.holds(
    "8.4: the 70% model is just past the 60% coin's brink", 0.7 > 1 - brink(0.6) > 0.69
)
c.prose(
    r"So the growth rate is $0.8 \log 1.98 + 0.2 \log 0.02 = <> - <> = <>$",
    0.8 * math.log(1.98),
    -0.2 * math.log(0.02),
    sure_mu(0.99, 0.8),
)
c.holds(
    "8.4 exercise 6: the printed sum round-trips", abs(0.5465 - 0.7824 - -0.2359) < 1e-9
)
c.prose(
    r"and the growth rate is $0.8 \log 1.6 + 0.2 \log 0.4 = <> - <> = <>$.",
    0.8 * math.log(1.6),
    -0.2 * math.log(0.4),
    sure_mu(0.8, 0.8),
)
c.holds(
    "8.4 exercise 6: the calibrated sum round-trips",
    abs(0.3760 - 0.1833 - 0.1927) < 1e-9,
)
c.prose(
    "The lab says that the model grows as long as it gives the other side at least <>.",
    brink(0.8),
)
c.prose(
    "a model that is right 90% of the time and gives the other side less than <> loses",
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
    r"Take the group of 1,000 trees between 10% and 20%. The model said <> there, and let the true chance be <>.",
    G85,
    P85,
)
c.prose(
    'In a group of 10 bets the miss is only <> give-or-takes on average, and the test says "not luck" with the chance <>. In a group of 100 bets the miss is <> give-or-takes, and the chance is <>. In a group of 1,200, about the size of the real one, it is <> give-or-takes',
    (P85 - G85) / wobble(10, G85),
    caught(10, G85, P85)[0],
    (P85 - G85) / wobble(100, G85),
    caught(100, G85, P85)[0],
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
    "however large the group: the bell curve's chance beyond two give-or-takes is <>.",
    2 * norm.sf(2),
)
c.prose(
    "A forecaster that says 50% when the truth is 52% is caught in a group of 100 with the chance <>, no more often than a calibrated one. With 1,000 bets the chance is <>, and with 10,000 it is <>.",
    caught(100, 0.5, 0.52)[0],
    caught(1000, 0.5, 0.52)[0],
    caught(10000, 0.5, 0.52)[0],
)
c.holds(
    "8.5: at 100 bets the 52% forecaster is caught no more often than 0.05",
    caught(100, 0.5, 0.52)[0] < 0.055,
)
c.prose(
    'A calibrated dot\'s give-or-take is <> points, the miss is <> give-or-takes, and the test says "not luck" with the chance <>. Slide to 1,200 bets: <> points, <> give-or-takes',
    100 * wobble(100, G85),
    (P85 - G85) / wobble(100, G85),
    caught(100, G85, P85)[0],
    100 * wobble(1200, G85),
    (P85 - G85) / wobble(1200, G85),
)
c.prose(
    "Now the dot lands anywhere from <> to <>, and the test catches the wrong chance only with the chance <>.",
    binom_dist.ppf(0.025, 10, P85) / 10,
    binom_dist.ppf(0.975, 10, P85) / 10,
    caught(10, G85, P85)[0],
)
c.prose(
    'Still the test says "not luck" with the chance <> in a group of 100, <> in a group of 1,000, and <> in a group of 10,000.',
    caught(100, 0.5, 0.5)[0],
    caught(1000, 0.5, 0.5)[0],
    caught(10000, 0.5, 0.5)[0],
)
c.prose(
    "In a group of 100 the test catches it with the chance <>, and in a group of 600 with <>. It takes 10,000 bets to reach <>.",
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
r86[0.95, 100] = three_ahead(100, TEN_P, ten_logs(0.95))
r86[0.95, 10000] = three_ahead(10000, TEN_P, ten_logs(0.95))
r86[1, 81] = three_ahead(81, TEN_P, ten_logs(1))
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
n_gdp6 = math.ceil(math.log(WORLD_GDP) / math.log(ten_mean(1)))
c.prose(
    "Its mean of a dollar passes the world's GDP for a year, about \\$117 trillion, after <> bets, and no bookmaker could pay that.",
    n_gdp6,
)
c.holds(
    "8.6: 1.499^80 is below the world's GDP, 1.499^81 above",
    ten_mean(1) ** 80 < WORLD_GDP < ten_mean(1) ** 81,
)
sci_holds("8.6: the middle at 81 bets", 81 * ten_mu(1) / LOG10, r"1.9 \times 10^{-7}")
c.prose(
    r"and the chance of being ahead is <>. Nearly all of the mean, <> of it, comes from the gamblers on whom the model was never wrong in 81 bets, and they are $0.9^{81} = <>$ of all gamblers.",
    math.exp(r86[1, 81][0]),
    ((TEN_P[0] * TEN_F[0] + TEN_P[1] * TEN_F[1]) / ten_mean(1)) ** 81,
    0.9**81,
    about=True,
)
c.prose(
    r"The growth rate is <>, and the gambler in the middle holds ×<>, the \$14.77 of the ten bets. The mean is ×<>, and the chance of ending ahead is <>.",
    ten_mu(1),
    math.exp(10 * ten_mu(1)),
    ten_mean(1) ** 10,
    math.exp(r86[1, 10][0]),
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
    "But the chance of ending ahead is <>, a little less than with half.",
    math.exp(r86[0.65, 100][0]),
)
c.holds("8.6 step 3: a little less", r86[0.65, 100][1] > r86[0.5, 100][1])
c.prose(
    "At 95% the growth rate is still <>, and at 100% it is <>, so the brink lies between them. With 95% the chance of ending ahead is only <> after 100 bets",
    ten_mu(0.95),
    ten_mu(1),
    math.exp(r86[0.95, 100][0]),
)
c.holds("8.6 step 4: the brink lies between 95% and 100%", 0.95 < edge < 1)
sci_holds(
    "8.6 step 4: 95% after 10,000 misses 1 by",
    r86[0.95, 10000][1] / LOG10,
    r"3.9 \times 10^{-4}",
)
c.prose("if the ten bets go on and on, the top is at <>", top)
q4 = [0.8 * math.log(1.0622), 0.1 * math.log(1.99875), 0.1 * math.log(0.75125)]
c.prose(
    r"$\mu(\frac14; \vec p) = 0.8 \log 1.0622 + 0.1 \log 1.99875 + 0.1 \log 0.75125 = <> + <> - <> = <>$.",
    q4[0],
    q4[1],
    -q4[2],
    ten_mu(0.25),
)
c.holds(
    "8.6 exercise 4: the printed sum round-trips",
    abs(0.04827 + 0.06925 - 0.02860 - 0.0889) < 0.00005,
)
c.prose(
    r"and $e^{10 \times 0.0889} = <>$: the \$243 of question 1.",
    math.exp(10 * ten_mu(0.25)),
)
c.prose(
    r"The mean of one factor is $1 + 0.499 \times 0.25 = <>$, so after ten bets the mean is $<>^{10} = <>$ per dollar, more than the 2.43 in the middle.",
    ten_mean(0.25),
    ten_mean(0.25),
    ten_mean(0.25) ** 10,
)

# 8.7: the fifth thing, and the letters -------------------------------------------------------
c.prose(
    r"The mean of $Z_n$ is the mean of $V_k$ to the power $n$, here $<>^n$, and the gambler in the middle holds $e^{n\,\mathbb{E}[W_k]}$, here $e^{<>\,n}$.",
    race_mean(CHANCES),
    race_mu(CHANCES),
)
c.prose("After 100 tosses that is <>, give or take <>", loss(0.55), loss_sd(0.55) / 10)
c.prose("| <> for Byte in 100 races, on average |", 100 * 0.3)
c.prose("| <>, give or take <>, after 100 tosses |", loss(0.55), loss_sd(0.55) / 10)

# --- the notation pass (Ravi, 2026-12-21) -----------------------------------------------
# Every page says who decides what, a letters column holds symbols only, and no old form is left.
for snippet in (
    "g_n(N_{n,1}, N_{n,2}, N_{n,3}; \\vec\\lambda, \\vec o)",
    "**Who decides what.** You decide the split $\\vec\\lambda$.",
    "**Who decides what.** You decide the model, and with it $g$, the chance that it names,",
    "**Who decides what.** The model decides every bet, and the Market's prices are given.",
    "**Who decides what.** You decide $g$, and so the stake $2g - 1$.",
    "**Who decides what.** The forecaster decides $g$, the chance that it names.",
    "**Who decides what.** You decide $\\theta$, your share of the full bet.",
    "(The function $g_n$ and the model's chance $g$ are two different things: the function always carries its $n$.)",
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
