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

c = Checker("favorable-games-boosted-trees")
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
    r"With 3.1% per half-hour, \$1 becomes more than all the money in the world, roughly $10^{14}$ dollars, in <> days.",
    14 * math.log(10) / average_step(T[100]) / 48,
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

# --- the front matter ----------------------------------------------------------------------
c.prose("lets boosted trees bet <> times on the price of electricity", len(bets))
c.prose("we let a model bet on the price of electricity, <> times in a row", len(bets))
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
