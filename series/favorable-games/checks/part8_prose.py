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
from scipy.optimize import brentq
from scipy.stats import binom as binom_dist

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

c.finish()
