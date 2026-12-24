"""Recompute the numbers that Part 9 writes by hand.

.venv-favorable-games/bin/python series/favorable-games/checks/part9_prose.py [-v]

Nearly all of them are worked out here from cache/sp500-days.csv.gz, which has one row per
trading day. The test with costs and the redrawn pasts come from favgames.sp500 and from
cache/sp500.json, which favgames.runs.sp500_days writes.
"""

import json
import math
import re
from datetime import date

import numpy as np
import pandas as pd
from favgames import sp500 as S
from favgames.paths import CACHE
from prosecheck import REPO, Checker, num

PAGES = (
    "favorable-games-sp500",
    "favorable-games-best-stake",
    "favorable-games-six-tosses",
    "favorable-games-wrong-belief",
    "favorable-games-wild-days",
    "favorable-games-follow-the-risk",
    "favorable-games-the-test",
    "favorable-games-press-play-9",
)
c = Checker(*PAGES)
days = S.load()
found = json.loads((CACHE / "sp500.json").read_text())
extra, bill = days.extra.to_numpy(), days.bill.to_numpy()
fund = days.extra + days.bill
EDGE, MOVE = extra.mean(), extra.std()
COIN = math.sqrt(
    np.mean(extra**2)
)  # the move of the coin with this edge and this spread
YEAR = 252
EDGE_Y, MOVE_Y = EDGE * YEAR, MOVE * math.sqrt(YEAR)
VARIANCE_Y = MOVE_Y**2
BEST = S.best_stake(days)


def dollar(stake, part=days):
    return math.exp(S.play(stake, part).sum())


def rate(stake, part=days):
    return S.growth(stake, part)


def fall(stake, part=days):
    return S.worst_fall(S.play(stake, part))


# --- the gambler of January 2000 -----------------------------------------------------------------
before, after = days[:"1999"], days["2000":]
c.holds(
    "January 3, 2000 is the first trading day",
    str(after.index[0].date()) == "2000-01-03",
)
c.prose("It tries every stake on each of the <> days of those seven years", len(before))
best_before = S.best_stake(before)
c.prose("Its answer is <> of what you own.", best_before)
c.prose(r"for every dollar of your own, borrow <> more", best_before - 1)
c.prose(
    r"With that stake, \$1 would have become <> in the seven years.",
    dollar(best_before, before),
    about=True,
)
c.prose(
    r"At the end of the year you have <>.",
    1000 * dollar(best_before, days["2000":"2000"]),
    about=True,
)
c.prose(
    "On October 9, 2002, you have <> cents.",
    100_000 * dollar(best_before, days["2000":"2002-10-09"]),
    about=True,
)
c.holds(
    "99.9% of the money",
    0.9985 < 1 - dollar(best_before, days["2000":"2002-10-09"]) < 0.9995,
)

# --- a day is a toss -------------------------------------------------------------------------------
c.holds("until November 30, 2026", str(days.index[-1].date()) == "2026-11-30")
c.prose("Those are <> trading days, a little less than 34 years", len(days))
c.holds("a little less than 34 years", 33.5 < len(days) / YEAR < 34)
c.prose(r"Stocks won by far: <> against <>.", dollar(1), dollar(0))


def crash(a, b, stake=1.0):
    logs = pd.Series(S.play(stake, days), index=days.index)
    return -math.expm1(logs[a:b].iloc[1:].sum())


CRASHES = [
    ("2000-03-24", "2002-10-09"),
    ("2007-10-09", "2009-03-09"),
    ("2020-02-19", "2020-03-23"),
    ("2022-01-03", "2022-10-12"),
]
money = (1 + fund).cumprod()
for a, b in CRASHES:
    window = money[a:b]
    c.holds(
        f"{a} to {b}: from the top to the bottom",
        money[:b].idxmax() == window.index[0] and window.idxmin() == window.index[-1],
    )
c.prose(
    "From March 2000 to October 2002 stocks lost <> of their value, and from October 2007 to March 2009 they lost <>.",
    crash(*CRASHES[0]),
    crash(*CRASHES[1]),
    about=True,
)
c.prose("On average this is <> a day.", EDGE)
c.prose(
    "your edge is <> cents a day. In a year of 252 days that adds up to <>.",
    10_000 * EDGE,
    EDGE_Y,
)
c.prose(
    r"the standard deviation, is <> a day. That is <> for your \$100.", MOVE, 100 * MOVE
)
c.prose("The move is <> times as large.", MOVE / EDGE, about=True)
c.holds(
    "four days out of five move less than the usual move",
    0.78 < (np.abs(extra) < MOVE).mean() < 0.82
    and "Four days out of five move less" in c.text,
)
wildest = np.sort(extra**2)[-len(extra) // 20 :]
c.holds(
    "a few wild days count a lot: one day in twenty makes more than half of the variance",
    wildest.sum() > 0.5 * np.sum(extra**2),
)

# --- a stake of more than 100% ---------------------------------------------------------------------
for row in c.table("tbl-loan"):
    words = row[0].split()
    change = num(words[-1]) * (1 if words[0] == "up" else -1)
    c.cell(f"tbl-loan {row[0]}: stocks", 200 * (1 + change), row[1])
    c.cell(f"tbl-loan {row[0]}: own", 200 * (1 + change) - 100, row[3])
    c.cell(f"tbl-loan {row[0]}: moved", 2 * change, row[4])
c.prose(
    r"In the evening you have <> in stocks, and you own <>. That is a stake of <>, and not 200% any more. "
    r"So in the evening you sell stocks for <> and pay back \$2 of the loan. Then you have <> in stocks, twice your \$98.",
    198,
    98,
    round(198 / 98, 2),
    2,
    2 * 98,
)
c.holds("after the good day you buy: the stake has fallen", 202 / 102 < 2)
c.prose(r"That leaves <>.", 2 * 0.01 - 0.0001)
c.prose(
    r"On this day stocks brought <> *more* than the savings account.", 0.01 - 0.0001
)
c.prose(r"$0.01\% + 2 \times 0.99\% = <>$", 0.0001 + 2 * 0.0099)
c.prose(r"0.516 \times 1.17\% - 0.484 \times 1.17\% = <>", EDGE)
heads = 0.5 + EDGE / COIN / 2
c.prose(
    "So $p - q$ is $0.037/1.17 = <>$, and the coin has to land heads <> of the time",
    EDGE / COIN,
    heads,
)
c.prose(
    r"the best stake is the chance of heads minus the chance of tails. Here that is $<> - <> = <>$.",
    heads,
    1 - heads,
    2 * heads - 1,
)
c.prose(r"you should *risk* <> on every toss", 3.20)
c.holds("3.2% of $100", abs(100 * (2 * heads - 1) - 3.16) < 0.005)
c.prose(r"You need $3.20/1.17 = <>$ times \$100.", 3.20 / 1.17)
c.holds("the exact stake is 2.7 too", round((2 * heads - 1) / COIN, 1) == 2.7)
c.holds("the 3.2% are 0.037/1.17", round(0.037 / 1.17, 3) == 0.032)
c.prose("In a year the edge is 252 times as large, and that makes <>.", EDGE_Y)
c.prose(r"so for a year it is $\sqrt{252} \times 1.17\% = <>$", MOVE_Y)
c.prose(
    "The variance is the square of that number (before we rounded it), <>. So it is 252 times as large as the variance of a day.",
    VARIANCE_Y,
)
c.prose(r"the best stake stays what it was: $0.093/0.0344 = <>$.", 0.093 / 0.0344)
c.prose(
    "On March 16, 2020, stocks fell by <> in one day. On October 13, 2008, they rose by <>.",
    -fund["2020-03-16"],
    fund["2008-10-13"],
)
c.holds(
    "the worst and the best day",
    fund.idxmin().date() == date(2020, 3, 16)
    and fund.idxmax().date() == date(2008, 10, 13),
)
c.prose("Think of a bag with <> slips of paper", len(days))
c.prose("The bag says <>, and the coin said 270%.", BEST)
c.holds("the coin says 270%", round((2 * heads - 1) / COIN, 2) == 2.70)
c.prose(
    "the growth rate is <> per year. That multiplies your money by $e^{0.1011} = <>$ in a year, so you earn <>.",
    rate(1),
    math.exp(0.1011),
    math.expm1(0.1011),
)
c.prose("At the top it is <>, and you earn <>.", rate(BEST), math.expm1(rate(BEST)))
c.prose(
    "At a stake of <>, twice the best one, you are back where you would be with the savings account.",
    2 * BEST,
)
c.holds("at 530% you grow like the savings account", abs(rate(5.3) - rate(0)) < 0.004)
c.prose(
    "stands even further to the right, at <>. There the growth rate is <>, and the money shrinks.",
    best_before,
    rate(best_before),
)
c.prose(r"With a stake of 265%, \$1 would have become <>.", dollar(BEST), about=True)
c.prose(r"Should you borrow <> for every \$100 that you own?", 100 * (BEST - 1))

# --- four bags ---------------------------------------------------------------------------------------
for row in c.table("tbl-decades"):
    years = [int(w) for w in row[0].split() if w.isdigit() and len(w) == 4]
    part = days[str(years[0]) : str(years[1])] if years else days
    c.cell(f"tbl-decades {row[0]}: edge", part.extra.mean() * YEAR, row[1])
    c.cell(f"tbl-decades {row[0]}: move", part.extra.std() * math.sqrt(YEAR), row[2])
    c.cell(f"tbl-decades {row[0]}: best", S.best_stake(part), row[3])
c.holds(
    "the first bag and the last one hold only seven years",
    [len(days[a:b]) // YEAR for a, b in (("1993", "1999"), ("2020", "2026"))] == [6, 6],
)
c.prose("Draw <> slips from it, as many as ten years have days", 10 * YEAR)
decades = found["decades"]
low, high = decades["edge_range"]
c.prose("The edge of the bag is <>.", EDGE_Y)
c.prose(
    "But 95% of the decades that come out of it have an edge between <> and <>.",
    low,
    high,
    about=True,
)
PERIODS = (("1993", "1999"), ("2000", "2009"), ("2010", "2019"), ("2020", "2026"))
real_edges = [days.extra[a:b].mean() * YEAR for a, b in PERIODS]
real_moves = [days.extra[a:b].std() * math.sqrt(YEAR) for a, b in PERIODS]
c.holds(
    "our four real edges all lie in this range", all(low < e < high for e in real_edges)
)
c.prose(
    "Luck alone can make the edges of two decades as different as <> and <>.",
    max(real_edges),
    min(real_edges),
    about=True,
)
c.holds(
    "decades as far apart as 16% and -1% do come out of one bag",
    np.mean(np.array(decades["edges"]) >= max(real_edges)) > 0.05
    and np.mean(np.array(decades["edges"]) <= min(real_edges)) > 0.03,
)
c.prose(
    "In 95% of our thousand decades it lies between <> and <>,",
    *decades["move_range"],
    about=True,
)
c.prose(
    "it goes from <> to <> and back to <>. So the risk really did change",
    real_moves[0],
    real_moves[1],
    real_moves[2],
)
bag = np.random.default_rng(99)
seven = extra[bag.integers(0, len(extra), (4000, len(before)))]
seven_moves = np.sqrt((seven**2).mean(axis=1) * YEAR)
c.holds(
    "not even seven years from the bag are as quiet as 1993 to 1999, or ten as wild as 2000 to 2009",
    np.mean(seven_moves <= real_moves[0]) < 0.001
    and real_moves[1] > 1.1 * decades["move_range"][1],
)
all_years = found["redrawn"]
c.prose(
    "Draw 34 years from the bag, a thousand times, and ask the program for the best stake each time. "
    "Then 95% of its answers lie between <> and <>.",
    all_years["low"],
    all_years["high"],
)

# --- one year is worth six tosses ----------------------------------------------------------------------
c.prose("So the edge is only <> of the move.", EDGE / MOVE, about=True)
c.prose(
    r"It reaches a fifth when $\sqrt{n} \times 0.032 = 0.2$, and that gives $n = (0.2/0.032)^2$, which is about <> days.",
    round((0.2 / 0.032) ** 2, -1),
)
c.holds("$1.48 is a fifth of $7.40", abs(1.48 / 7.40 - 0.2) < 1e-12)
table = c.table("tbl-forty")
for row, (edge, move) in zip(
    table,
    ((0.2, 1.0), (100 * EDGE, 100 * MOVE), (4000 * EDGE, 1.17 * math.sqrt(40))),
    strict=True,
):
    c.cell(f"tbl-forty {row[0]}: edge", edge, row[1])
    c.cell(f"tbl-forty {row[0]}: move", move, row[2])
    c.cell(f"tbl-forty {row[0]}: ratio", edge / move, row[3])
PER_TOSS = (0.2 / (EDGE / MOVE)) ** 2
c.holds("40 days are one toss", round(PER_TOSS) == 40)
c.holds("a year is worth about six tosses", 6 <= YEAR / PER_TOSS < 6.5)
PER_TOSS_AT_6 = (0.2 / (0.06 / YEAR / MOVE)) ** 2
c.prose(
    "If the true one is <>, it takes about <> days to be worth one toss, and a year is worth fewer than three.",
    0.06,
    PER_TOSS_AT_6,
    about=True,
)
c.holds("fewer than three", 2.5 < YEAR / PER_TOSS_AT_6 < 3)
c.prose(
    "The seven wonderful years before 2000 had about <> trading days. At <> days for a toss, that is <> tosses.",
    round(len(before), -1),
    round(PER_TOSS),
    round(1750 / 40),
)
c.holds("44 tosses with the exact numbers too", round(len(before) / PER_TOSS) == 44)
c.prose(
    r"The number of heads is usually $\sqrt{44 \times 0.6 \times 0.4} = <>$ away from the middle, and that is <> of 44.",
    math.sqrt(44 * 0.24),
    math.sqrt(44 * 0.24) / 44,
    about=True,
)
c.prose("So a 60% coin will often show you <> heads, or only <>.", 0.67, 0.53)
c.prose(
    "If you believe in the 67%, you stake <> of your money and not <>.",
    2 * 0.67 - 1,
    0.2,
)
c.prose(
    "In a year stocks usually end up <> percentage points away from the middle.",
    100 * MOVE_Y,
)
c.prose(
    r"Over seven years that makes $\sqrt{7} \times 18.6 = <>$ points in all. "
    r"Share them out over the seven years, and you are <> points off for every year.",
    math.sqrt(7) * 18.6,
    18.6 / math.sqrt(7),
    about=True,
)
c.holds("49 over 7 is 7", 49 / 7 == 7)
c.prose("Then seven years will often show you an edge of <>, or one of <>.", 0.16, 0.02)
c.holds("9.3 plus and minus 7.0", round(9.3 + 7.0) == 16 and round(9.3 - 7.0) == 2)
c.prose("They showed <>.", before.extra.mean() * YEAR)
off = abs(before.extra.mean() * YEAR - EDGE_Y) / (
    MOVE_Y / math.sqrt(len(before) / YEAR)
)
c.holds("as far off as it usually is", 0.8 < off < 1.1)
c.prose("which is <> points", 0.93)
c.holds("the tenth of the edge", round(100 * EDGE_Y / 10, 2) == 0.93)
c.prose(
    "This goes to 0 as the years go on, but slowly. It is 0.93 if $\\sqrt{n}$ is <>. So $n$ is <> years.",
    18.6 / 0.93,
    400,
)
c.holds("New York's stock exchange dates from 1792", 2026 - 1792 < 250)
c.prose(
    "We have 34 years, and they are worth <> tosses.", len(days) / PER_TOSS, about=True
)
c.prose(
    "Two economists collected the prices of <> stock markets, from the 1920s to 1996, and the American market grew faster than all the others",
    39,
)

# 9.3: what the program's own stake grows at, if it has seen only n years
short = json.loads((CACHE / "sp500-short-pasts.json").read_text())
grown = {int(n): row["growth"] for n, row in short["years"].items()}
smaller = short["smaller"]  # the same pasts, if the true edge is 6% a year
grown6 = {int(n): row["growth"] for n, row in smaller["years"].items()}


def own_stake(n, pasts, seed=9, edge=None):
    """The growth on the whole bag of the stake that a drawn past of n years shows: mean, error."""
    moves = extra if edge is None else extra - extra.mean() + edge / YEAR
    logs = np.log(1 + bill + (np.arange(141) / 20)[:, None] * moves)
    hill = YEAR * logs.mean(axis=1)
    rng = np.random.default_rng(seed)
    got = [
        hill[logs[:, rng.integers(0, len(extra), YEAR * n)].mean(axis=1).argmax()]
        for _ in range(pasts)
    ]
    return np.mean(got), np.std(got) / math.sqrt(pasts)


for n, pasts in ((1, 4000), (7, 2000), (9, 2000), (34, 600)):
    for run, edge in ((grown, None), (grown6, 0.06)):
        mean, error = own_stake(n, pasts, edge=edge)
        c.holds(
            f"9.3: {n} years, edge {edge or 'as it was'}, {pasts} pasts of our own give {mean:.4f} +- {error:.4f}, the run says {run[n]:.4f}",
            abs(mean - run[n]) < 4 * error,
        )
c.prose(
    "Do both a hundred thousand times, and take the average. It is <> a year.",
    grown[7],
)
c.holds("a hundred thousand pasts", short["pasts"] == 100_000)
c.prose("borrows nothing, and asks nobody. They grow at <> a year.", rate(1))
c.prose("until the edge of the bag is <> a year.", smaller["edge"])
c.prose("| Years of the past | 1 | 3 | 5 | 7 | 9 | 20 | 34 | The holder |")


def rate_at(stake, edge):
    """The growth rate per year of a stake, if the bag is moved until this is its edge."""
    moved_by = edge / YEAR - days.extra.mean()
    return YEAR * np.log(1 + days.bill + stake * (days.extra + moved_by)).mean()


for row, run, edge in zip(
    c.table("tbl-cost"), (grown, grown6), (EDGE_Y, 0.06), strict=True
):
    c.cell(f"tbl-cost: the edge of {row[0]}", edge, row[0].split()[-1])
    for n, cell in zip((1, 3, 5, 7, 9, 20, 34), row[1:8], strict=True):
        c.cell(f"tbl-cost, edge {edge:.3f}, {n} years", run[n], cell)
    c.cell(f"tbl-cost, edge {edge:.3f}, the holder", rate_at(1, edge), row[8])
c.prose("in a drawn past, on average over <> pasts.", short["pasts"])
c.holds(
    "it takes about nine years to draw level with the holder, if the edge is the one of the past",
    grown[8] < rate(1) - 0.004
    and abs(grown[9] - rate(1)) < 0.001
    and grown[10] > rate(1) + 0.003,
)
even = min(n for n, g in grown6.items() if g > rate_at(1, 0.06))
c.holds(
    f"and about fifty if it is 6% (it draws level at {even}), so even 34 years are not enough",
    50 <= even <= 55 and grown6[34] < rate_at(1, 0.06) - 0.004,
)
c.holds(
    "the bold rule and the summary both say nine and fifty",
    "the program needs about nine years to do as well, on average, as the holder, who asks nobody. If it is 6%, it needs about fifty.**"
    in c.text
    and "the program needs about nine years to draw level if the true edge is 9.3%, and about fifty if it is 6%."
    in c.text,
)


def level_years(edge):
    """The closed box of 9.3: the years after which 1/(2n) is the step from the holder to the top."""
    return VARIANCE_Y / (edge - VARIANCE_Y) ** 2


c.prose(
    "With an edge of 9.3% that is <> years, and with 6% it is <>.",
    level_years(EDGE_Y),
    level_years(0.06),
    about=True,
)
for edge in (EDGE_Y, 0.06):
    top = edge**2 / (2 * VARIANCE_Y)
    holder = edge - VARIANCE_Y / 2
    c.holds(
        f"9.3's box: the step from the holder to the top, edge {edge:.3f}",
        abs(top - holder - (edge - VARIANCE_Y) ** 2 / (2 * VARIANCE_Y)) < 1e-12
        and abs(top - holder - 1 / (2 * level_years(edge))) < 1e-12,
    )
c.holds("in January 2000 there were seven", 6.9 < len(before) / YEAR < 7)

# --- what a wrong belief costs ---------------------------------------------------------------------------


def moved(edge):
    return days.assign(extra=days.extra - EDGE + edge / YEAR)


def above(stake, edge):
    part = moved(edge)
    return rate(stake, part) - rate(0, part)


for row in c.table("tbl-belief"):
    edge = EDGE_Y if "past" in row[0] else num(row[0])
    c.cell(f"tbl-belief {row[0]}: best", S.best_stake(moved(edge)), row[1])
    for stake, cell in zip((BEST, BEST / 2, 1), row[2:], strict=True):
        c.cell(f"tbl-belief {row[0]}, stake {stake}", above(stake, edge), cell)
c.prose(
    "the full stake is the best one. It grows <> a year faster than the savings account, and the half stake only <>.",
    above(BEST, EDGE_Y),
    above(BEST / 2, EDGE_Y),
)
c.prose(
    "So say that the gain is 4 and the drag is 2, and 2 are left. Now bet half. The gain is cut in half, to 2. But the drag goes with the *square* of the stake, so it falls to a quarter, to <>. So <> are left, and that is three quarters of 2. @tbl-belief agrees: <> is about three quarters of <>.",
    2 / 4,
    2 - 2 / 4,
    above(BEST / 2, EDGE_Y),
    above(BEST, EDGE_Y),
)
c.holds(
    "three quarters", abs(above(BEST / 2, EDGE_Y) / above(BEST, EDGE_Y) - 0.75) < 0.01
)
c.holds(
    "at 6% half earns more than the full stake",
    above(BEST / 2, 0.06) > above(BEST, 0.06),
)
c.holds(
    "at 3% the full stake loses to the savings account, half wins a little",
    above(BEST, 0.03) < 0 < above(BEST / 2, 0.03) < 0.02,
)


# the edge at which a stake is level with the savings account: half, and a quarter, of the belief
def needs(stake):
    """The true edge at which this stake grows like the savings account."""
    low, high = 0.0, EDGE_Y
    for _ in range(40):
        mid = (low + high) / 2
        low, high = (mid, high) if above(stake, mid) < 0 else (low, mid)
    return high


c.prose(
    r"so your money moves by $2.65 \times 18.6\% = <>$. Counted in logs, that multiplies it by $e^{0.49} = <>$ in a good year, and divides it by <> in a bad one.",
    2.65 * 0.186,
    math.exp(0.49),
    math.exp(0.49),
    about=True,
)
c.holds(
    "and by the days themselves",
    round(
        math.exp((np.log(1 + days.bill + 2.65 * days.extra)).std() * math.sqrt(YEAR)), 1
    )
    == 1.6,
)
level = {stake: needs(stake) for stake in (BEST, BEST / 2)}
c.prose(
    "You believed in <>. So the full stake needs a true edge of <> a year, and half of it needs <>.",
    EDGE_Y,
    level[BEST],
    level[BEST / 2],
)
c.holds(
    "about half of the belief for the full stake, and about a quarter for half of it",
    abs(level[BEST] / EDGE_Y - 0.5) < 0.01
    and abs(level[BEST / 2] / EDGE_Y - 0.25) < 0.01,
)
c.holds(
    "at 3%, a stake of 100% beats the savings account by a little more than half of 265%",
    above(BEST / 2, 0.03) < above(1, 0.03) < above(BEST / 2, 0.03) + 0.01,
)
c.holds(
    "half the edge, half the stake",
    abs(S.best_stake(moved(EDGE_Y / 2)) - BEST / 2) < 0.03,
)
c.holds(
    "the best stake lost 96% from March 2000 to March 2009",
    round(crash("2000-03-24", "2009-03-09", BEST), 2) == 0.96,
)
c.prose(
    "you would have lost <> of your money, from March 2000 to March 2009.",
    fall(BEST),
    about=True,
)


typical = found["typical_worst_fall"]
c.prose("Then your worst fall is typically <>.", typical[str(BEST)], about=True)
c.prose(
    "**Half the stake cuts the typical worst fall from <> to <>.**^[Why not to <>, which is half of 86%?",
    typical[str(BEST)],
    typical[str(BEST / 2)],
    0.86 / 2,
    about=True,
)
happened, drawn_fall = c.table("tbl-fall")
for j, stake in enumerate((BEST, BEST / 2)):
    c.cell(f"tbl-fall: happened, {stake}", fall(stake), happened[1 + j], about=True)
    c.cell(
        f"tbl-fall: typically, {stake}",
        typical[str(stake)],
        drawn_fall[1 + j],
        about=True,
    )
c.holds(
    "half the stake: every move of your money is half as large", BEST / 2 / BEST == 0.5
)

# --- the risk ----------------------------------------------------------------------------------------------
wild = S.wildness(days)
group = pd.qcut(wild, 5, labels=False)
rows = c.table("tbl-wild")
moves = []
for g, row in enumerate(rows):
    part, inside = days.extra[group == g], wild[group == g]
    limits = [num(w) for w in row[0].split() if w.endswith("%")]
    if g == 0 or g == 4:
        c.cell(
            f"tbl-wild group {g}: limit",
            inside.max() if g == 0 else inside.min(),
            f"{100 * limits[0]:.2f}%",
        )
    else:
        c.cell(f"tbl-wild group {g}: from", inside.min(), f"{100 * limits[0]:.2f}%")
        c.cell(f"tbl-wild group {g}: to", inside.max(), f"{100 * limits[1]:.2f}%")
    c.cell(f"tbl-wild group {g}: next day", part.std(), row[1])
    words = row[2].split()
    c.cell(
        f"tbl-wild group {g}: edge",
        part.mean() * YEAR,
        words[0].rstrip(","),
        about=True,
    )
    c.cell(
        f"tbl-wild group {g}: error",
        part.std() / math.sqrt(len(part)) * YEAR * 100,
        words[-1],
        about=True,
    )
    moves.append(part.std())
c.prose("Each group has <> days.", (group == 0).sum())
c.prose(
    "After the quietest fifth of the months the next day moves by <>, and after the wildest fifth by <>. That is three times as much.",
    moves[0],
    moves[4],
    about=True,
)
c.holds("three times as much", 3 <= moves[4] / moves[0] < 3.5)
edges = [
    (
        days.extra[group == g].mean() * YEAR,
        days.extra[group == g].std() / math.sqrt((group == g).sum()) * YEAR,
    )
    for g in range(5)
]
c.holds(
    "no two groups can be told apart by their edges",
    all(abs(a - b) < 2 * math.hypot(x, y) for a, x in edges for b, y in edges),
)
quiet, wildest_group = edges[0], edges[4]
c.prose(
    "After the wildest months it is <>, and after the quietest ones <>.",
    wildest_group[0],
    quiet[0],
    about=True,
)
c.prose(
    "The 15% alone is usually <> points off, and that is more than the whole difference.",
    100 * wildest_group[1],
    about=True,
)
c.holds(
    "it is more than the whole difference",
    wildest_group[1] > wildest_group[0] - quiet[0] and 12 > 15 - 4,
)
c.holds(
    "the table prints 12 and 4 for the two give-or-takes",
    round(100 * wildest_group[1]) == 12 and round(100 * quiet[1]) == 4,
)
c.prose(
    "After one month your guess of the edge of a year is usually about <> points off.",
    100 * MOVE_Y / math.sqrt(21 / YEAR),
    about=True,
)
big = (days.extra.abs() > 0.03).to_numpy()
soon = np.array([big[i + 1 : i + 6].any() for i in range(len(big) - 5)])
c.holds(
    "a wild day rarely comes alone",
    soon[big[:-5]].mean() > 0.5 > 5 * soon[~big[:-5]].mean(),
)
by_year = days.extra.groupby(days.index.year).std()
c.holds(
    "1995 and 2017 were quiet years", set(by_year.nsmallest(4).index) >= {1995, 2017}
)
by_month = days.extra.groupby(days.index.to_period("M")).std()
c.holds(
    "October 2008 and March 2020 were the wildest months, and April 2025 was wild too",
    {str(p) for p in by_month.nlargest(3).index} >= {"2008-10", "2020-03"}
    and "2025-04" in {str(p) for p in by_month.nlargest(8).index},
)

# --- following the risk ---------------------------------------------------------------------------------------
HALF = BEST / 2
follow = S.follow_wildness(days, HALF)
c.prose(
    "we choose their stakes so that they are <> on average too.",
    HALF,
)
c.prose(
    "In the wild October of 2008 the stake went down to <>, and in the quiet October of 2017 it went up to <>.",
    follow[21:].min(),
    follow.max(),
    about=True,
)
JUMP = "2007-02-27"
own_day = {
    name: -(days.bill[JUMP] + stake * days.extra[JUMP])
    for name, stake in (
        ("follower", follow[JUMP]),
        ("steady", HALF),
        ("largest", follow.max()),
    )
}
c.prose(
    "The month before had been so quiet that their stake was up at <>. Then stocks fell by <> in one day, ten times the usual move of that month. The follower lost <> of their money, and the steady gambler only <>.",
    follow[JUMP],
    -fund[JUMP],
    own_day["follower"],
    own_day["steady"],
    about=True,
)
c.prose(
    "With the <> of October 2017, a day like that would have cost them <>.",
    follow.max(),
    own_day["largest"],
    about=True,
)
c.holds(
    "9.6: it was the follower's worst day of all",
    (days.bill + follow * days.extra).idxmin().date() == date(2007, 2, 27),
)
inverse = 1 / days.extra.rolling(21).std()
knows = (HALF * inverse / inverse.mean()).fillna(0)
c.prose(
    "Then the growth rate is <> and not <>, and that is too good to be true.",
    S.play(knows, days).mean() * YEAR,
    S.play(follow, days).mean() * YEAR,
)
c.holds(
    "the months of the largest and the smallest stake",
    str(follow.idxmax())[:7] == "2017-10"
    and str(follow[21:].idxmin())[:7] == "2008-10",
)
for row, stake in zip(c.table("tbl-crashes"), (1.0, HALF, follow), strict=True):
    for (a, b), cell in zip(CRASHES, row[1:5], strict=True):
        c.cell(f"tbl-crashes {row[0]}, {a[:4]}", -crash(a, b, stake), cell, about=True)
    c.cell(
        f"tbl-crashes {row[0]}: growth",
        rate(1.0)
        if np.isscalar(stake) and stake == 1
        else S.play(stake, days).mean() * YEAR,
        row[5],
    )
losses = {
    k: [crash(a, b, s) for a, b in CRASHES]
    for k, s in (("one", 1.0), ("fixed", HALF), ("follow", follow))
}
c.holds(
    "the follower lost less in every crash",
    all(x < y for x, y in zip(losses["follow"], losses["fixed"])),
)
c.holds(
    "less than with no loan in all four, in the first one only by a hair",
    all(x < y for x, y in zip(losses["follow"], losses["one"]))
    and losses["one"][0] - losses["follow"][0] < 0.01
    and all(y - x > 0.02 for x, y in list(zip(losses["follow"], losses["one"]))[1:]),
)
c.prose(
    "On February 19, the day of the top, the follower's stake was <>.",
    follow["2020-02-19"],
    about=True,
)
c.prose(
    "it was down to <>. So this day cost the follower less than 3% of their money. It cost the steady gambler more than <>.",
    follow["2020-03-16"],
    0.14,
    about=True,
)
c.holds("less than 3%", 0.02 < -follow["2020-03-16"] * days.extra["2020-03-16"] < 0.03)
c.holds("more than 14%", 0.14 < -HALF * days.extra["2020-03-16"] < 0.15)
c.holds(
    "every wild day of that crash made the next stake smaller",
    all(
        follow.iloc[i + 1] < follow.iloc[i]
        for i in range(len(days))
        if "2020-02-19" <= str(days.index[i].date()) <= "2020-03-13"
        and abs(extra[i]) > 0.02
    ),
)
risk = found["same_risk"]
c.prose(
    "The money of the follower grew a little more slowly, at <> in place of <>.",
    S.play(follow, days).mean() * YEAR,
    rate(HALF),
)
more = S.follow_wildness(days, risk["average_stake"])
INTEREST = bill.mean() * YEAR
c.holds("the interest is 0.025 a year", round(INTEREST, 3) == 0.025)
accounts = c.table("tbl-follower-accounts")
for row, books, stake, average in zip(
    c.table("tbl-follower"),
    accounts,
    (HALF, follow, more),
    (HALF, HALF, risk["average_stake"]),
    strict=True,
):
    who = row[0]
    c.holds(f"tbl-follower {who}: the same gambler in both tables", books[0] == who)
    own = stake * days.extra
    grows = S.play(stake, days).mean() * YEAR
    takes = own.mean() * YEAR
    drag = 0.5 * own.std() ** 2 * YEAR
    c.cell(f"tbl-follower {who}: stake on average", average, row[1], about=True)
    c.cell(f"tbl-follower {who}: usual move", own.std(), row[2])
    c.cell(f"tbl-follower {who}: growth", grows, row[3])
    c.cell(f"tbl-follower-accounts {who}: interest", INTEREST, books[1])
    c.cell(f"tbl-follower-accounts {who}: the edge brings in", takes, books[2])
    c.cell(f"tbl-follower-accounts {who}: the drag", drag, books[3])
    c.cell(f"tbl-follower-accounts {who}: growth", grows, books[4])
    c.holds(
        f"tbl-follower-accounts {who}: the printed row adds up",
        round(num(books[1]) + num(books[2]) - num(books[3]), 3) == num(books[4]),
    )
    c.holds(
        f"tbl-follower-accounts {who}: the formula is within 0.0005 of the program",
        abs(INTEREST + takes - drag - grows) < 0.0005,
    )
steady_books, follower_books, more_books = accounts
c.prose(
    r"so for them this is the stake times the edge of a year, $1.325 \times 0.093 = <>$.",
    HALF * days.extra.mean() * YEAR,
)
c.holds("the printed product gives 0.123", round(1.325 * 0.093, 3) == 0.123)
c.prose(
    r"For the steady gambler it is $\frac12 \times 0.01549^2 \times 252 = <>$.",
    0.5 * 0.01549**2 * 252,
)
c.prose(
    r"For the follower it is $\frac12 \times 0.01144^2 \times 252 = <>$.",
    0.5 * 0.01144**2 * 252,
)
c.prose(
    "The follower gets <> less out of the edge. But their drag is smaller by <>, about half of the steady gambler's. So their growth rate is lower by only <>.",
    num(steady_books[2]) - num(follower_books[2]),
    num(steady_books[3]) - num(follower_books[3]),
    num(steady_books[4]) - num(follower_books[4]),
)
c.holds(
    "the follower's drag is about half of the steady gambler's",
    0.45 < num(follower_books[3]) / num(steady_books[3]) < 0.6,
)
c.prose(
    "and gets <> out of the edge in place of <>.",
    (more * days.extra).mean() * YEAR,
    HALF * days.extra.mean() * YEAR,
)
c.prose(
    r"That makes $132.5\% \times \frac{1.549}{1.144} = <>$ on average, and now their money moves as far in a day as the steady gambler's. With the same risk, the follower's money would have grown *faster*, at <>.",
    risk["average_stake"],
    risk["growth"],
    about=True,
)
c.holds("the printed fraction gives 179%", round(1.325 * 1.549 / 1.144, 2) == 1.79)
# the cause that the text gives, tested by taking it away: the days after the wildest months with the edge of the others
month = days.extra.rolling(21).std().shift(1)
seen = month.notna()
fifth = pd.qcut(month[seen], 5, labels=False)
on = days[seen]
by_fifth = on.extra.groupby(fifth).mean()
c.holds(
    "the days after a wild month had the largest edge, and on them the follower holds the fewest stocks",
    by_fifth.idxmax() == 4 and follow[seen].groupby(fifth).mean().idxmin() == 4,
)
tamed = on.copy()
tamed.loc[fifth == 4, "extra"] += on.extra[fifth != 4].mean() - by_fifth[4]


def growth_of(stake, table):
    return YEAR * np.log(1 + table.bill + stake * table.extra).mean()


c.holds(
    "with the edge of the other days on these days, the follower grows faster even without a larger stake",
    growth_of(follow[seen], on) < growth_of(HALF, on) - 0.005
    and growth_of(follow[seen], tamed) > growth_of(HALF, tamed) + 0.001,
)
# the reason, and its limit: the same edge on every day, and an edge that grows like the square of the wildness
stakes = S.follow_wildness(days, risk["average_stake"])
wildness = 1 / stakes
even, steep = np.ones(len(days)), wildness**2
c.holds(
    "with the same edge every day the follower gets more of it",
    (stakes * even).mean() > 1.3 * (HALF * even).mean(),
)
c.holds(
    "with a much larger edge on the wild days they get less",
    (stakes * steep).mean() < (HALF * steep).mean(),
)
c.holds(
    "the same risk",
    abs(
        (S.follow_wildness(days, risk["average_stake"]) * days.extra).std()
        - HALF * MOVE
    )
    < 1e-6,
)
c.prose(
    "In nearly four in five of these pasts, the follower with <> grows faster than the steady gambler. In more than one in five, they grow more slowly.",
    risk["average_stake"],
    about=True,
)
c.holds("nearly four in five", 0.75 < 1 - risk["slower_in"] < 0.8)
c.prose("That is why the drawn pasts keep the days in quarters, <> in a row.", 63)
c.holds("these pieces make 34 years", abs(len(days) // 63 * 63 / 252 - 34) < 0.3)
c.holds("more than one in five", 0.2 < risk["slower_in"] < 0.25)

# --- the test ----------------------------------------------------------------------------------------------------
asked = S.learned(days)
rules = {
    "The saver": pd.Series(0.0, index=days.index),
    "The holder": pd.Series(1.0, index=days.index),
    "The believer": asked,
    "The doubter": asked / 2,
    "The careful doubter": S.follow_so_far(days, asked / 2),
}
ends = {}
for row in c.table("tbl-test"):
    for start, at in (("2000", 1), ("2003", 3)):
        logs = S.play(rules[row[0]][start:], days[start:], S.LOAN, S.TRADE)
        ends[row[0], start] = math.exp(logs.sum())
        c.cell(f"tbl-test {row[0]} from {start}", ends[row[0], start], row[at])
        c.cell(
            f"tbl-test {row[0]} from {start}: worst fall",
            S.worst_fall(logs),
            row[at + 1],
            about=True,
        )
c.holds(
    "January 2, 2003 is the first trading day",
    str(days["2003":].index[0].date()) == "2003-01-02",
)
c.prose(
    r"After 27 years the believer has <>, and on the way they lost <> of their money.",
    ends["The believer", "2000"],
    0.98,
    about=True,
)
c.holds(
    "98% is the believer's worst fall",
    round(S.worst_fall(S.play(asked["2000":], days["2000":], S.LOAN, S.TRADE)), 2)
    == 0.98,
)
c.holds(
    "the holder made nearly eight dollars out of one, and the believer of 2003 more than twice what the holder made",
    7.9 < ends["The holder", "2000"] < 8
    and ends["The believer", "2003"] > 2 * ends["The holder", "2003"]
    and "more than twice what the holder made" in c.text,
)
c.prose(
    "never asked the program again. By October 2002 they had lost <>.",
    1 - np.exp(S.play(6.30, days["2000":"2002-10-09"]).sum()),
    about=True,
)
c.holds(
    "the saver did better", ends["The saver", "2000"] > ends["The believer", "2000"]
)
c.prose(
    "And this time the believer wins by far, with <>.", ends["The believer", "2003"]
)
c.prose(
    "It said <> in January 2001, <> a year later, and <> in January 2003.",
    asked["2001-01-02"],
    asked["2002-01-02"],
    asked["2003-01-02"],
)
c.prose(
    "the results of the believer differ by a factor of <>.",
    ends["The believer", "2003"] / ends["The believer", "2000"],
    about=True,
)
c.prose("it was worth <> tosses of a coin", len(after) / PER_TOSS, about=True)

# The same gamblers from the first trading day of every January (fig-starts). Played here again,
# and compared with the cache that the figure reads.
CRASH_TOP, CRASH_LOW, SECOND_LOW = "2000-03-24", "2002-10-09", "2009-03-09"
cached = json.loads((CACHE / "sp500-starts.json").read_text())
ratio, first_day, lost_in_crash, at_low = {}, {}, {}, {}
for year in range(1994, 2026):
    at = days.index.searchsorted(pd.Timestamp(f"{year}-01-01"))
    first_day[year] = days.index[at]
    logs = {
        who: pd.Series(
            S.play(rules[who][at:], days[at:], S.LOAN, S.TRADE), days.index[at:]
        )
        for who in rules
    }
    for who in ("The believer", "The doubter", "The careful doubter"):
        ratio[who, year] = math.exp(logs[who].sum() - logs["The holder"].sum())
    if year <= 2000:
        lost_in_crash[year] = -math.expm1(
            logs["The believer"][CRASH_TOP:CRASH_LOW].iloc[1:].sum()
        )
    if year <= 2009:
        at_low[year] = (
            logs["The believer"][:SECOND_LOW].sum()
            - logs["The holder"][:SECOND_LOW].sum()
        )
years = range(1994, 2026)
c.holds(
    "one start in every January from 1994 to 2025",
    all(d.year == y and d.month == 1 for y, d in first_day.items()),
)
c.holds(
    "the figure's cache holds the same 32 starts",
    [row["year"] for row in cached["starts"]] == list(years)
    and cached["last"] == "2026-11-30"
    and all(
        abs(row[who] / row["holder"] / ratio[name, row["year"]] - 1) < 1e-4
        for row in cached["starts"]
        for who, name in (
            ("believer", "The believer"),
            ("doubter", "The doubter"),
            ("careful", "The careful doubter"),
        )
    ),
)
wins = {
    who: [y for y in years if ratio[who, y] > 1]
    for who in ("The believer", "The doubter", "The careful doubter")
}
c.prose(
    "From all <> Januaries since 2002 the believer ends ahead, at best with about three times the holder's money.",
    len(wins["The believer"]),
)
c.holds(
    "the eight Januaries up to 2001 behind, all since 2002 ahead",
    wins["The believer"] == list(range(2002, 2026)),
)
c.holds(
    "from seven of the eight with less than a third",
    sum(ratio["The believer", y] < 1 / 3 for y in range(1994, 2002)) == 7,
)
c.holds(
    "at best about three times",
    2.9 < max(ratio["The believer", y] for y in years) < 3.3,
)
c.prose(
    "The doubter ends ahead from <> of the <>.", len(wins["The doubter"]), len(years)
)
c.holds(
    "the careful doubter from none",
    not wins["The careful doubter"]
    and "The careful doubter ends behind the holder from every one of them" in c.text,
)
c.prose(
    "So does the believer win <> games out of <>?",
    len(wins["The believer"]),
    len(years),
)
c.prose(
    "From <> Januaries it wins <> times, and that is still one game, seen from <> seats.",
    len(years),
    len(wins["The believer"]),
    len(years),
)
c.prose(
    "A believer who was in the game when it began lost <> of their money in it,",
    lost_in_crash[2000],
    about=True,
)
c.holds(
    "and so did everyone who started from 1994 on",
    len({round(v, 2) for v in lost_in_crash.values()}) == 1,
)
c.prose(
    "all <> believers who had started by then stood behind the holder.", len(at_low)
)
c.holds(
    "behind on March 9, 2009, from every start until then", max(at_low.values()) < 0
)
c.prose(
    "the holder grows at <> a year, and half of Kelly's stake at <>. And from most of the seats",
    rate(1),
    rate(HALF),
)
c.prose(
    r"an edge of about <> a year, because $0.6 \times <> = <>$.",
    0.6 * VARIANCE_Y,
    VARIANCE_Y,
    0.6 * 0.0344,
    about=True,
)
c.holds("the bank's advice from the printed inputs", round(0.6 * 0.0344, 4) == 0.0206)
c.holds(
    "the doubter ends behind the holder both times",
    all(ends["The doubter", s] < ends["The holder", s] for s in ("2000", "2003")),
)
c.prose("In January 2000 half of 630% was <>,", asked["2000-01-03"] / 2)
c.holds(
    "half of the program's stake was still behind the top of the hill of all years",
    asked["2000-01-03"] / 2 > BEST,
)
falls = {
    (who, s): S.worst_fall(S.play(rules[who][s:], days[s:], S.LOAN, S.TRADE))
    for who in ("The doubter", "The careful doubter")
    for s in ("2000", "2003")
}
c.holds(
    "the careful doubter's ride was calmer both times",
    all(
        falls["The careful doubter", s] < falls["The doubter", s] - 0.05
        for s in ("2000", "2003")
    ),
)
c.holds(
    "once a little richer than the doubter, once poorer",
    0 < ends["The careful doubter", "2000"] - ends["The doubter", "2000"] < 0.1
    and ends["The careful doubter", "2003"] < ends["The doubter", "2003"],
)
lead = S.play(BEST, days) - S.play(1.0, days)


def ahead(years):
    return 0.5 * (
        1 + math.erf(lead.mean() * math.sqrt(years * YEAR) / lead.std() / math.sqrt(2))
    )


c.prose(
    "After one year the chance is <>, after ten years <>, and after 34 years <>.",
    ahead(1),
    ahead(10),
    ahead(34),
    about=True,
)
c.prose(
    "To be 95% sure, you have to play for <> years.",
    (1.6449 * lead.std() / lead.mean()) ** 2 / YEAR,
    about=True,
)
# what the United States and the whole world produced in 2025 (WORLD_GDP in widgets/nkit.js)
USA_GDP, WORLD_GDP = 3.1e13, 1.17e14
c.prose(
    "With 265% the gambler in the middle grows at <> a year. After about <> years their one dollar would be worth more than everything that the United States produced in 2025, its GDP of about \\$<> trillion. After about <> years it would be worth more than the GDP of the whole world, about \\$<> trillion.",
    rate(BEST),
    math.log(USA_GDP) / rate(BEST),
    USA_GDP / 1e12,
    math.log(WORLD_GDP) / rate(BEST),
    WORLD_GDP / 1e12,
    about=True,
)
c.prose(
    "With 265% you gain <> on the holder in a year, on average.", lead.mean() * YEAR
)
c.prose("You hold <> times your money in stocks,", BEST)
c.prose("So you have <> times your money more in stocks, and stocks have a usual move of <> a year.", BEST - 1, MOVE * math.sqrt(YEAR))  # fmt: skip
c.prose(r"That makes $1.65 \times 0.186 = <>$.", lead.std() * math.sqrt(YEAR))
c.holds(
    "from the printed inputs",
    round(1.65 * 0.186, 2) == 0.31 and round(0.049 / 0.31, 2) == 0.16,
)
c.prose(
    "The mean gain is only <> times as large as that.",
    lead.mean() / lead.std() * math.sqrt(YEAR),
)
c.prose("and <> gives <>.", 0.16, 0.5 * (1 + math.erf(0.16 / math.sqrt(2))), about=True)
rng = np.random.default_rng(9)
sums = np.array([lead[rng.integers(0, len(lead), YEAR)].sum() for _ in range(40_000)])
c.holds(
    "the bell is right for one year, the bag says the same",
    abs((sums > 0).mean() - ahead(1)) < 0.012,
)
c.prose(
    "And even with the edge of the past, a life of 80 years is only about <> tosses long.",
    500,
)
c.holds("80 years", 490 < 80 * YEAR / PER_TOSS < 515)

# --- the left side of the hill -------------------------------------------------------------------------------------
c.holds(
    "near the top it is flat",
    rate(BEST) - min(rate(BEST - 0.5), rate(BEST + 0.5)) < 0.006,
)
c.holds(
    "behind the brink even the savings account is better",
    all(rate(s) < rate(0) for s in np.arange(5.35, 8.5, 0.05)),
)
c.prose(
    "The variance of a year is <>. So if your edge is <> a year", VARIANCE_Y, VARIANCE_Y
)
c.prose(
    r"So if your edge is <> a year, the best stake is $0.0344/0.0344 = <>$, and that is 100%.",
    VARIANCE_Y,
    1,
)
c.prose("The growth rate is <> in both places.", rate(BEST - 1))
c.holds(
    "the same 100 points to the right",
    round(rate(BEST + 1), 2) == round(rate(BEST - 1), 2) == 0.13,
)
c.prose(r"This makes <>. Is it far enough to the left?", HALF)
c.prose("With an edge of 3% the best stake is <>,", S.best_stake(moved(0.03)))
c.prose(r"With every edge above <> the holder is on the left side.", VARIANCE_Y)
calm = S.play(0.6, days)
c.prose(
    "your worst fall in these 34 years would have been <> and not <>. Your growth rate would have been <> and not <>.",
    S.worst_fall(calm),
    fall(1.0),
    calm.mean() * YEAR,
    rate(1),
    about=True,
)
c.holds("the variance of a year is about 3.5%", abs(VARIANCE_Y - 0.035) < 0.001)
c.holds(
    "at an edge of 4% a stake of 100% is on the left, at 3% on the right",
    S.best_stake(moved(0.04)) > 1 > S.best_stake(moved(0.03)),
)
c.holds("the 630% of 2000 needs an edge of more than 20%", 6.3 * VARIANCE_Y > 0.2)

# --- the boxes -----------------------------------------------------------------------------------------------------------
grid = np.round(np.arange(0, 5.001, 0.05), 2)
costly = [S.play(f, days, S.LOAN, S.TRADE).mean() * YEAR for f in grid]
k = int(np.argmax(costly))
c.prose(
    "moves from 265% to <>, and its height falls from <> to <>.",
    grid[k],
    rate(BEST),
    costly[k],
)
c.holds(
    "a stake of 100% costs nothing",
    abs(S.play(1.0, days, S.LOAN, S.TRADE).sum() - S.play(1.0, days).sum()) < 1e-9,
)
c.prose(
    "For a stake of 100% it gives $0.025 + 0.093 - 0.0344/2 = <>$, as in the program.",
    0.025 + 0.093 - 0.0344 / 2,
)
c.holds(
    "the variance with one more digit",
    round(days.extra.var() * YEAR, 4) in (0.0344, 0.0345, 0.0346),
)
c.holds("the interest is 0.025", round(rate(0), 3) == 0.025)
c.holds(
    "the formula is close to the program",
    all(
        abs(rate(0) + f * EDGE_Y - f * f * VARIANCE_Y / 2 - rate(f)) < 0.004
        for f in np.arange(0, 4.01, 0.1)
    ),
)

# --- the exercises ---------------------------------------------------------------------------------------------------------
c.prose(
    r"The variance is $0.2 \times 0.2 = <>$. So the best stake is $0.04/0.04 = 1$, which is <>. With half of the edge it is $0.02/0.04 = <>$",
    0.04,
    1.0,
    0.5,
)
c.prose(
    r"With 100% you have <> left. With 265% you lose $2.65 \times 20.5\% = <>$, so <> are left.",
    79.50,
    2.65 * 0.205,
    100 * (1 - 2.65 * 0.205),
)
c.prose("That is a stake of $1/0.205 = <>$, or <>.", 1 / 0.205, round(1 / 0.205, 2))
c.prose(r"You want 0.2, so $\sqrt{n} = <>$, and $n = <>$.", 0.2 / 0.02, 100)
c.prose(
    r"the edge that you see is usually $20/\sqrt{5} = <>$ points away from the true one",
    20 / math.sqrt(5),
)
c.holds("the program says 85% too", S.best_stake(moved(0.03)) == 0.85)
c.holds("100% loses next to nothing there", above(0.85, 0.03) - above(1, 0.03) < 0.0005)

# --- the pages of 2026-12-20: openings, boxes and exercises ----------------------------------------------
c.prose("everything has to pass a test: <> years", round(len(after) / YEAR), about=True)

# 9.1, exercise 2: a stake of 300% on a day of +2%, with interest 0.01%
c.prose(r"your \$300 in stocks become <>.", 300 * 1.02)
c.prose(r"$200 \times 0.0001 = <>$ dollars", 200 * 0.0001)
c.prose(r"So you own $306 - 200.02 = <>$ dollars.", 306 - 200.02)
c.prose(r"the extra is $2\% - 0.01\% = <>$", 0.02 - 0.0001)
c.prose(
    r"so the factor is $1 + 0.0001 + 3 \times 0.0199 = <>$", 1 + 0.0001 + 3 * 0.0199
)
c.holds(
    "the two ways agree", abs(100 * (1 + 0.0001 + 3 * 0.0199) - (306 - 200.02)) < 1e-9
)
# 9.1, exercise 3: the growth rates of the 34 years
YEARS = len(days) / YEAR
c.prose("in the 8,516 trading days, which are <> years", YEARS)
c.prose(
    r"For stocks it is $\log 30.47 / 33.8 = <>/33.8 = <>$ a year.",
    math.log(30.47),
    math.log(30.47) / 33.8,
)
c.prose(
    r"For the savings account it is $\log 2.34 / 33.8 = <>/33.8 = <>$.",
    math.log(2.34),
    math.log(2.34) / 33.8,
)
c.holds(
    "they are the growth rates of the program",
    round(rate(1), 3) == round(math.log(30.47) / 33.8, 3)
    and round(rate(0), 3) == 0.025,
)

# 9.2, exercises 2 and 3
c.prose(
    r"The variance of a day is $0.01 \times 0.01 = <>$, so the best stake is $0.0002/0.0001 = <>$",
    0.0001,
    2,
)
c.prose(r"In a year the edge is $252 \times 0.02\% = <>$", 252 * 0.0002)
c.prose(r"and the usual move is $\sqrt{252} \times 1\% = <>$", math.sqrt(252) * 0.01)
c.prose(r"Then the best stake is $0.0504/0.1587^2 = <>$ again.", 0.0504 / 0.1587**2)
c.prose(r"$p - q = 0.02/1 = <>$, so the coin lands heads <> of the time.", 0.02, 0.51)
c.prose(
    "In @fig-hill, find the two stakes at which your growth rate is <>.", rate(1.35)
)
c.prose(
    "They are about <>, on the left of the top, and about <>, on the right.", 1.35, 3.95
)
c.holds(
    "the hill is 0.12 high at both, and the left stake moves your money a third as far",
    round(rate(1.35), 2) == round(rate(3.95), 2) == 0.12 and 0.32 < 1.35 / 3.95 < 0.35,
)
c.holds(
    "the hill meets the savings account near 530%", abs(rate(5.30) - rate(0)) < 0.003
)

# 9.3, exercises 2 and 4
c.prose(r"so 2,520 days are worth $2{,}520/40 = <>$ tosses.", 2520 / 40)
c.prose(
    r"is usually $\sqrt{63 \times 0.6 \times 0.4} = <>$ away from the middle, and that is <> of 63.",
    math.sqrt(63 * 0.24),
    math.sqrt(63 * 0.24) / 63,
)
c.prose(
    "and the coin's edge $p - q$ twice as much, about <> points. That is <> of its 20 points.",
    2 * math.sqrt(0.24 / 63) * 100,
    2 * math.sqrt(0.24 / 63) / 0.2,
    about=True,
)
c.prose(
    r"is usually $18.6/\sqrt{10} = <>$ points off, and that is <> of its 9.3 points.",
    18.6 / math.sqrt(10),
    MOVE_Y / math.sqrt(10) / EDGE_Y,
    about=True,
)
c.holds("the decade is worth 63 tosses", round(2520 / PER_TOSS) == 63)
c.prose(
    r"4. $18.6/\sqrt{34} = <>$ points. So the true edge could well be <> or <>,",
    18.6 / math.sqrt(34),
    EDGE_Y - MOVE_Y / math.sqrt(34),
    EDGE_Y + MOVE_Y / math.sqrt(34),
    about=True,
)

# 9.4, the box and the exercises
c.prose(
    r"With 265% it is $2.65 \times 0.06 - 2.65^2 \times 0.0344/2 = <> - <> = <>$.",
    2.65 * 0.06,
    2.65**2 * 0.0344 / 2,
    round(2.65 * 0.06, 3) - round(2.65**2 * 0.0344 / 2, 3),
)
c.prose(
    r"With 132.5% it is $1.325 \times 0.06 - 1.325^2 \times 0.0344/2 = <> - <> = <>$.",
    1.325 * 0.06,
    1.325**2 * 0.0344 / 2,
    1.325 * 0.06 - 1.325**2 * 0.0344 / 2,
)
c.prose("@tbl-belief has <> and <>.", above(2.65, 0.06), above(1.325, 0.06))
c.prose(
    "With a quarter of the stake the gain is 1. The drag is a sixteenth of 2, which is <>. So <> are left, and that is <> of 2.",
    2 / 16,
    1 - 2 / 16,
    (1 - 2 / 16) / 2,
    about=True,
)
c.holds("a quarter keeps 7/16", abs((0.25 - 0.25**2 / 2) / 0.5 - 7 / 16) < 1e-12)
c.prose(
    "And half the stake typically falls <> on the way, not <>.",
    typical[str(HALF)],
    typical[str(BEST)],
    about=True,
)
c.prose(r"and that is $2 \times 0.03/0.0344 = <>$.", 2 * 0.03 / 0.0344, about=True)
c.holds(
    "with the days moved to an edge of 3%, a stake of 174% is level with the savings account too",
    abs(above(1.74, 0.03)) < 0.001 and above(HALF, 0.03) > 0 > above(BEST, 0.03),
)
c.prose(r"From \$250 down to \$50 you lose $200/250 = <>$.", 200 / 250)
c.holds(
    "the worst fall of the path",
    abs(S.worst_fall(np.diff(np.log([100, 250, 50, 300, 150]))) - 0.8) < 1e-9,
)
c.prose("yes: <> in place of <>.", above(HALF, EDGE_Y), above(BEST, EDGE_Y))

# 9.5: the month's forecast of the risk
said = days.extra.rolling(21).std().shift(1)
known = said.notna()
group = pd.qcut(said[known], 10, labels=False)
told = said[known].groupby(group).mean()
came = days.extra[known].groupby(group).std()
c.prose("Take the <> days that have 21 days before them.", int(known.sum()))
c.prose(
    "After the wildest tenth of the months the month said <>, and the days moved <>.",
    told.iloc[-1],
    came.iloc[-1],
)
c.prose("From the fifth group on, the dots lie close to the diagonal.")
redraw = np.random.default_rng(1961)
misses = []
for k in range(10):
    v = days.extra[known][group == k].to_numpy()
    spread = np.std(
        [v[redraw.integers(0, len(v), len(v))].std(ddof=1) for _ in range(2_000)]
    )
    misses.append((v.std(ddof=1) - told.iloc[k]) / spread)
c.holds(
    f"the fourth group is more than two give-or-takes off, the later ones less: {np.round(misses, 2)}",
    misses[3] > 2 and all(abs(m) < 2 for m in misses[4:]),
)
c.holds(
    "the first three groups are further off",
    all(came.iloc[i] / told.iloc[i] - 1 > 0.15 for i in range(3)),
)
c.prose(
    "In the quietest group the month said <>, and the days moved <>.",
    told.iloc[0],
    came.iloc[0],
)
quiet = days.extra[known][group == 0].to_numpy()
rng = np.random.default_rng(1961)
spread0 = np.std(
    [quiet[rng.integers(0, len(quiet), len(quiet))].std(ddof=1) for _ in range(20_000)]
)
c.prose(
    "That is not luck, because the <> is uncertain by only <>.",
    came.iloc[0],
    100 * spread0,
)
c.holds("six give-or-takes", 5.5 < (came.iloc[0] - told.iloc[0]) / spread0 < 7)
second = days.extra[known][group == 1].to_numpy()
spread1 = np.std(
    [
        second[rng.integers(0, len(second), len(second))].std(ddof=1)
        for _ in range(20_000)
    ]
)
c.prose(
    "In that second group the days moved <>, and this number is uncertain by <>. Is the gap to <> luck?",
    came.iloc[1],
    100 * spread1,
    told.iloc[1],
)
c.prose(
    r"The gap is $0.64 - 0.53 = <>$ points, and that is almost five times <>.",
    0.64 - 0.53,
    100 * spread1,
)
c.holds(
    "almost five",
    4.5 < (0.64 - 0.53) / 0.023 < 5
    and 4.5 < (came.iloc[1] - told.iloc[1]) / spread1 < 5.2,
)
c.prose(
    "The month forecasts <>. But in @fig-risk the days after such months had a usual move a little above 0.6%.",
    told.iloc[1],
)
c.prose("Exercise 2 has the exact number, <>.", came.iloc[1])
c.holds("a little above 0.6%", 0.006 < came.iloc[1] < 0.0065)
# the tails, in units of the month's usual move
units = (days.extra[known] / said[known]).to_numpy()
bell = [math.erfc(k / math.sqrt(2)) for k in (1, 2, 3, 4)]
beyond = [int(np.sum(np.abs(units) > k)) for k in (1, 2, 3, 4)]
c.prose(
    "If the moves were spread like a bell curve, <> of them would be surprises, on about <> days.",
    bell[2],
    bell[2] * len(units),
    about=True,
)
rows = c.table("tbl-tails")
for row, b, n in zip(rows, bell, beyond, strict=False):
    c.cell(f"tbl-tails {row[0]}: bell", b, row[1].split(" ")[0].rstrip(","))
    c.cell(f"tbl-tails {row[0]}: came", n / len(units), row[2].split(",")[0])
c.cell(
    "tbl-tails: the bell's days beyond three", bell[2] * len(units), "23", about=True
)
c.cell("tbl-tails: days beyond three", beyond[2], "139")
c.prose(
    "But surprises came on <> days, six times as many as the bell curve expects.",
    beyond[2],
)
c.holds(
    f"about four a year ({beyond[2] / (len(units) / YEAR):.2f}), as 9.5, 9.6 and 9.8 say",
    3.8 < beyond[2] / (len(units) / YEAR) < 4.3
    and c.text.count("about four times a year") >= 5,
)
size = pd.Series(np.abs(units), index=days.index[known])
month_said = said[known]
c.holds(
    "February 27, 2007 was the largest surprise",
    size.idxmax().date() == date(2007, 2, 27),
)
c.prose(
    "Stocks fell by <> on that day, after a month in which they had usually moved by only <>. So this fall counts ten.",
    -fund["2007-02-27"],
    month_said["2007-02-27"],
)
c.holds("it counts ten", round(size["2007-02-27"]) == 10)
c.prose(
    "On March 16, 2020, stocks fell by <>, but in the month before they had usually moved by <> a day, so that fall counts only <>.",
    -fund["2020-03-16"],
    month_said["2020-03-16"],
    size["2020-03-16"],
)
c.holds(
    "after the quietest tenth of the months 1.4 times the risk came that the month said",
    round(came.iloc[0] / told.iloc[0], 1) == 1.4
    and round(came.iloc[1] / told.iloc[1], 1) == 1.2,
)
c.prose(
    "After a very quiet month, expect about <> times the risk that the month showed.",
    1.4,
)
c.holds("six times", round(beyond[2] / (bell[2] * len(units))) == 6)
c.prose(
    "(A bell curve puts <> of its weight more than four standard deviations from its middle.)",
    bell[3],
)
c.prose(
    r"$8{,}495 \times 0.000063 = <>$, about half a day. <> days are about <> times as many.",
    8495 * 0.000063,
    beyond[3],
    beyond[3] / (8495 * 0.000063),
    about=True,
)
# the log-loss of a forecast of the risk
y = days.extra[known].to_numpy()


def penalty(r):
    return float(np.mean(np.log(r) + y**2 / (2 * r**2) + 0.5 * math.log(2 * math.pi)))


so_far = days.extra.expanding().std().shift(1)[known].to_numpy()
c.prose(
    "The penalty sees the difference: this forecaster's is worse than the month's by <>.",
    penalty(np.full(len(y), MOVE)) - penalty(said[known].to_numpy()),
)
c.holds(
    "all the days so far are worse than the 1.17% that nobody knew in advance",
    penalty(so_far) > penalty(np.full(len(y), MOVE)),
)
c.prose("It has the blind spot of the forecaster who always says <> on", 0.416)
c.holds(
    "Part 8.5 says 41.6%",
    "always says 41.6% a perfect 0"
    in " ".join(
        (REPO / "posts/favorable-games-check-the-chances/index.qmd").read_text().split()
    ),
)

# 9.6: the follower's extremes, and the exercises
c.prose(
    "In the wild October of 2008 the stake went down to <>, and in the quiet October of 2017 it went up to <>.",
    follow[21:].min(),
    follow.max(),
    about=True,
)
c.prose(
    r"so for 1% they can take $132.5\% \times 1/1.549 = <>$.", 1.325 / 1.549, about=True
)
c.prose(
    r"so they can take $132.5\% \times 1/1.144 = <>$ on average.",
    1.325 / 1.144,
    about=True,
)
c.prose(
    r"So on that day it is $24\% \times 1.549/1.144 = <>$, and this follower loses $32.5\% \times 10.9\% = <>$ of their money. The steady gambler loses $132.5\% \times 10.9\% = <>$.",
    0.24 * 1.549 / 1.144,
    0.325 * 0.109,
    1.325 * 0.109,
)
c.holds(
    "the 24% and the 10.9% of March 16",
    round(follow["2020-03-16"], 2) == 0.24
    and round(-days.extra["2020-03-16"], 3) == 0.109,
)

# 9.7: exercises
c.prose(
    "The best stake would be $0.03/0.0344 = <>$, or <>.",
    0.03 / 0.0344,
    0.03 / 0.0344,
    about=True,
)
c.prose(
    "which tries stakes in steps of 5%, says <>.)",
    S.best_stake(moved(0.03)),
)
c.prose(r"2. $0.05/0.0344 = <>$, or <>.", 0.05 / 0.0344, 0.05 / 0.0344, about=True)
c.prose(
    r"The two are equal when $\sqrt{n} = 0.31/0.049 = <>$, so after about <> years.",
    0.31 / 0.049,
    40,
    about=True,
)
c.prose(
    r"$0.025 + 0.6 \times 0.093 - 0.6^2 \times 0.0344/2 = 0.025 + <> - <> = <>$, which is <>.",
    0.6 * 0.093,
    0.36 * 0.0344 / 2,
    0.025 + 0.0558 - 0.0062,
    calm.mean() * YEAR,
)

# 9.8: the new row of tbl-rv, its bullet, and the letters
c.prose(
    "It has <>, a little more. But it lands more than 3 away from 0 on <> days",
    units.var(),
    beyond[2],
)
c.prose(
    "127 of the days are more than three usual moves of the whole bag, <>, away from the mean.",
    3 * MOVE,
)

closer = next(line for line in c.raw.splitlines() if line.startswith("If. You. Can't."))
c.holds("the closer has 8 to 12 words", 8 <= len(closer.split()) <= 12)
c.holds("nothing happens 'in the mean'", "in the mean" not in c.text)
# --- tbl-rv: the random variables and their distributions (2026-12-19) ---------------------------
c.cell("tbl-rv: slips in the bag", len(extra), "8516")
c.cell("tbl-rv: the smallest slip", extra.min(), "-10.9%")
c.cell("tbl-rv: the largest slip", extra.max(), "14.5%")
c.cell("tbl-rv: mean of a day", EDGE, "0.037%")
c.cell("tbl-rv: sd of a day", MOVE, "1.17%")
coin_mean = 0.516 * 0.0117 - 0.484 * 0.0117
coin_sd = math.sqrt(0.0117**2 - coin_mean**2)
c.cell("tbl-rv: mean of the coin", coin_mean, "0.037%")
c.cell("tbl-rv: sd of the coin", coin_sd, "1.17%")
c.cell("tbl-rv: mean of a year", EDGE_Y, "9.3%")
c.cell("tbl-rv: sd of a year", MOVE_Y, "18.6%")
c.cell(
    "tbl-rv: sd of a decade's edge, by the square-root rule",
    MOVE_Y / math.sqrt(10),
    "5.9%",
)
c.cell("the same from the printed 18.6%", 0.186 / math.sqrt(10), "5.9%")
c.holds(
    "the thousand drawn decades have that spread",
    abs(np.std(decades["edges"]) - MOVE_Y / math.sqrt(10)) < 0.004,
)
c.cell("the mean edge of the drawn decades", float(np.mean(decades["edges"])), "9.3%")
far = int(np.sum(np.abs(extra - EDGE) > 3 * MOVE))
c.cell("days more than three usual moves from the mean", far, "127")
c.cell(
    "a bell curve would have",
    len(extra) * math.erfc(3 / math.sqrt(2)),
    "23",
    about=True,
)
c.cell("the coin's best stake, 270%", EDGE / MOVE**2, "2.7")
c.cell("the bag's best stake", BEST, "265%")


# --- the reader's review of the split (split-part9-reader.md) -------------------------------------
# 9.4: a fall in logs, finding 6
full, half = typical["2.65"], typical["1.325"]
c.prose(
    "A fall of 86% takes <> off the log of your money. Half of that is <>, and that is a fall of <>.",
    -math.log(1 - full),
    -math.log(1 - full) / 2,
    1 - math.sqrt(1 - full),
    about=True,
)
c.holds("half the stake falls less than half the log", half < 1 - math.sqrt(1 - full))
# 9.5: two months in three look calmer than the bag, finding 31
rng = np.random.default_rng(1961)
months = extra[rng.integers(0, len(extra), (200_000, 21))]
calmer = float(np.mean(months.std(axis=1, ddof=1) < extra.std()))
c.prose("and two months in three look calmer than the bag.")
c.holds(f"two in three: {calmer:.3f}", 0.62 < calmer < 0.71)
c.prose(
    r"After a year the guess is <> points off, so by the square-root rule of [Part 1.4](../favorable-games-growth-beats-luck/) it is $18.6 \times \sqrt{12} = <>$ points off after a month.",
    100 * MOVE_Y,
    18.6 * math.sqrt(12),
    about=True,
)
# 9.6: the worst falls of the program, finding 35, and the edge by fifths, finding 36
said = days.extra.rolling(21).std().shift(1)
follower = 1 / said
follower = (1.325 * follower / follower.mean()).fillna(0)
log_follow = np.log(1 + days.bill + follower * days.extra)
log_steady = np.log(1 + days.bill + 1.325 * days.extra)
c.prose(
    "The follower's worst fall in the 34 years is <>, against <> for the steady gambler.",
    S.worst_fall(log_follow),
    S.worst_fall(log_steady),
    about=True,
)


# 9.3 and 9.6: the steps of the lab with the years and the stake
def lab_years(stake, a="1993", b="2026", follows=False):
    """The tiles of the lab: the growth rate and the worst fall."""
    stakes = S.follow_wildness(days, stake)[a:b] if follows else stake
    logs = S.play(stakes, days[a:b])
    return YEAR * logs.mean(), S.worst_fall(logs)


opens, follows = lab_years(1.35), lab_years(1.35, follows=True)
c.prose(
    'The lab opens with a stake of 135% on every day. (Its slider moves in steps of 5%, so it has no 132.5%.) Your worst fall is <>, and you grow at <> a year. Now switch to "less when it is wild". The worst fall is only <>, and you grow at <>.',
    opens[1],
    opens[0],
    follows[1],
    follows[0],
    about=True,
)
more_stake = lab_years(1.8, follows=True)
c.prose(
    "Raise the stake to 180%. You grow at <>, and your worst fall is <>, still less than the <> of the steady gambler.",
    more_stake[0],
    more_stake[1],
    opens[1],
    about=True,
)
c.prose(
    "Set the years to 1996 and 2002. Now you grow at <>. Go back to a stake of 135% that is the same every day, and it is <>.",
    lab_years(1.8, "1996", "2002", follows=True)[0],
    lab_years(1.35, "1996", "2002")[0],
)
c.prose(
    r"a stake of 265%, the best one. Your \$1 becomes <>.", dollar(BEST), about=True
)
c.holds(
    "9.3: with 630%, a dollar of January 2000 is less than a hundredth of a cent after ten years",
    dollar(6.3, days["2000":"2009"]) < 1e-4
    and "Less than a hundredth of a cent." in c.text,
)
tops = [S.best_stake(days[str(y) : str(y + 9)]) for y in range(1993, 2018)]
c.prose("It jumps between 0% and more than 500%.")
c.holds(
    f"9.3: ten years in a row give {min(tops):.0%} to {max(tops):.0%}",
    min(tops) == 0 and max(tops) > 5,
)
gain = YEAR * (follower - 1.325) * days.extra
fifth = pd.qcut(said, 5, labels=False)
share = [gain[fifth == k].sum() / len(days) for k in range(5)]
c.prose(
    "On the days after the wildest fifth of the months the follower gets <> a year less from the edge than the steady gambler, and after the next fifth <> less.",
    -share[4],
    -share[3],
)
c.prose(
    "After the two quietest fifths their large stakes bring <> more.",
    share[0] + share[1],
)
c.holds(
    "with the middle fifth and the first 21 days that makes the 0.022",
    round(gain.mean(), 3) == -0.022
    and abs(sum(share) + gain[said.isna()].sum() / len(days) - gain.mean()) < 1e-12,
)
# 9.7: the subtitle, finding 1
c.prose(
    "and the believer falls <> on the way and ends with <> dollars, less than the saver.",
    S.worst_fall(S.play(asked["2000":], days["2000":], S.LOAN, S.TRADE)),
    ends["The believer", "2000"],
    about=True,
)
c.holds("less than the saver", ends["The believer", "2000"] < ends["The saver", "2000"])

# --- the second pass: as the days go on (2026-12-21) -------------------------------------------------
# Every number of the sections "As the days go on", "As the years of the past go on", "As the
# years go on", "As the look-back grows" and "As the stretches get longer", their tables
# {#tbl-n}, the lab steps and the new exercises. Worked out here from the days with pandas and
# scipy, without the tables that nkit.js carries; widgets/check_nlab.mjs checks the labs' tiles
# against the same numbers.

from scipy.stats import binom, norm  # noqa: E402

LOG10 = math.log(10)
SCI = re.compile(r"(\d+(?:\.\d+)?) \\times 10\^\{?([−-]?\d+)\}?")


def tables_n():
    """Every pipe table captioned {#tbl-n}, in page order: one each on 9.1 to 9.7."""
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
    r"""A cell such as ×1.14, ×11,096 or $\times 2.2 \times 10^{16}$, from the natural log."""
    if "times 10" in cell:
        sci_holds(what, log_value / LOG10, cell)
    else:
        c.cell(
            what,
            math.exp(log_value),
            cell.replace("$", "").replace("×", "").strip(),
            about=True,
        )


def chance_cell(what, p_ahead, p_behind, cell):
    """A chance printed as 0.79, as 1.4 x 10^-4, or as 1 - 2.1 x 10^-5."""
    if cell.startswith("$1 - "):
        sci_holds(what, math.log10(p_behind), cell)
    elif "times 10" in cell:
        sci_holds(what, math.log10(p_ahead), cell)
    else:
        c.cell(what, p_ahead, cell, about=True)


TBL = tables_n()
c.holds("seven tables {#tbl-n}, one on each of 9.1 to 9.7", len(TBL) == 7)
DATES = (
    days.index
    if isinstance(days.index, pd.DatetimeIndex)
    else pd.to_datetime(days["date"])
)
N_DAYS = len(extra)
LS = np.log1p(bill + extra)  # a day of stocks, in logs
LB = np.log1p(bill)  # a day of the savings account
GAP = LS - LB
CS = np.r_[0.0, np.cumsum(LS)]
CG = np.r_[0.0, np.cumsum(GAP)]


def stretches(cum, n):
    return cum[n:] - cum[:-n]


# --- 9.1 ---
MEAN_FACTOR = np.mean(1 + bill + extra)
MU = LS.mean()
c.prose("The mean factor of a slip is <>, so", MEAN_FACTOR, about=True)
c.prose(
    "$\\mathbb{E}[Z_n] = 1.00047^n$, which is $e^{<>}$ in a year.",
    YEAR * math.log(MEAN_FACTOR),
    about=True,
)
c.prose(
    "The gambler in the middle has the mean log in every day, $\\mu = <>$, so they hold $e^{n\\mu}$, which is $e^{<>}$ in a year.",
    MU,
    YEAR * MU,
    about=True,
)
c.prose(
    "The mean grows faster than the middle, by <> a year. That is half of the variance of a year, $<>/2$",
    YEAR * (math.log(MEAN_FACTOR) - MU),
    YEAR * np.var(bill + extra),
    about=True,
)
c.holds(
    "9.1: the drag is half the variance of the factor of a year, to 0.0001",
    abs(YEAR * (math.log(MEAN_FACTOR) - MU) - YEAR * np.var(bill + extra) / 2) < 1e-4,
)
c.prose(
    r"Over the bag this gain is $\overline{a} = <>$ a day on average, give or take $s_a = <>$ ($a$ for *ahead*).",
    GAP.mean(),
    GAP.std(),
    about=True,
)
c.prose(
    r"$n\overline{a} / (s_a\sqrt{n}) = \sqrt{n}\,\overline{a}/s_a = <>\sqrt{n}$ give-or-takes",
    0.0003013 / 0.01169,
    about=True,
)
c.holds(
    "9.1: 0.0258 is also the unrounded ratio",
    round(GAP.mean() / GAP.std(), 4) == 0.0258,
)
BELL1 = {
    n: norm.cdf(-GAP.mean() / GAP.std() * math.sqrt(n)) for n in (252, 1260, 2520, 5040)
}
c.prose(
    "The bell curve gives the chance of that: <> for a year, <> for five years, <> for ten years and <> for 20.",
    *BELL1.values(),
    about=True,
)
c.prose(
    "the chance would go to 0 too, but slowly: after 20 years it would still be <>.",
    BELL1[5040],
    about=True,
)
c.prose(
    "At <> a year, one dollar in stocks would be worth more than everything that the United States produced in 2025, its GDP of about \\$<> trillion, after about <> years. After about <> years it would be worth more than the GDP of the whole world, about \\$<> trillion.",
    YEAR * MU,
    USA_GDP / 1e12,
    math.log(USA_GDP) / (YEAR * MU),
    math.log(WORLD_GDP) / (YEAR * MU),
    WORLD_GDP / 1e12,
    about=True,
)
SHARE1 = {
    n: np.mean(stretches(CG, n) < 0) for n in (1, 21, 252, 1260, 2520, 3024, 3528, 5040)
}
for n, cell in zip(
    (1, 21, 252, 1260, 2520, 3528), c.table("tbl-stretches")[0][1:], strict=True
):
    c.cell(f"tbl-stretches, {n} days", SHARE1[n], cell)
NONE1 = 1 + max(n for n in range(1, N_DAYS) if stretches(CG, n).min() < 0)
c.prose(
    "And from <> days on, which is about <> years, they never lost, where the bell curve still says <> for 20 years.",
    NONE1,
    NONE1 / YEAR,
    BELL1[5040],
    about=True,
)
t = TBL[0]
for j, n in enumerate((252, 1260, 2520, 5040)):
    s = stretches(CS, n)
    money_cell(f"9.1 tbl-n mean, n = {n}", n * math.log(MEAN_FACTOR), t[0][2 + j])
    money_cell(f"9.1 tbl-n middle of the bag, n = {n}", n * MU, t[1][2 + j])
    money_cell(f"9.1 tbl-n real middle, n = {n}", np.median(s), t[2][2 + j])
    money_cell(f"9.1 tbl-n real worst, n = {n}", s.min(), t[3][2 + j])
    c.cell(f"9.1 tbl-n share behind, n = {n}", SHARE1[n], t[4][2 + j], about=True)
    c.cell(f"9.1 tbl-n bell, n = {n}", BELL1[n], t[5][2 + j], about=True)
c.holds(
    "9.1 tbl-n: the worst beats savings from 3,569 days on, and 0% from 3,569 days on",
    t[3][6] == f"beat savings from {NONE1:,} days on"
    and t[4][6] == f"0% from {NONE1:,} days on",
)
c.prose("$\\mathbb{E}[V_k]$, is <>, and $\\mu$ is <>.", MEAN_FACTOR, MU, about=True)
c.prose(
    "Over a year stocks lost to savings less often than the bell curve says, <> against <>. Over five years they lost more often, <> against <>.",
    SHARE1[252],
    BELL1[252],
    SHARE1[1260],
    BELL1[1260],
    about=True,
)
c.holds(
    "9.1: 34 years hold two 14-year stretches that don't overlap",
    N_DAYS // 3528 == 2
    and "The 34 years hold only two stretches of 14 years that don't overlap" in c.text,
)
CRASH_DAYS = [(pd.Timestamp(a), pd.Timestamp(b)) for a, b in CRASHES[:2]]


def crashes_met(n):
    """For each stretch of n days that lost to savings: how many of the two crashes it meets."""
    return [
        sum(DATES[i] <= b and DATES[i + n - 1] > a for a, b in CRASH_DAYS)
        for i in np.flatnonzero(stretches(CG, n) < 0)
    ]


c.prose(
    "Every stretch of five years that lost ran into one of them, and every stretch of ten years that lost ran into both."
)
c.holds(
    "9.1: five years meet one crash, ten years both",
    set(crashes_met(1260)) == {1} and set(crashes_met(2520)) == {2},
)
c.holds(
    "9.1: most years are calmer than a year drawn from the bag",
    np.mean(by_year < MOVE) > 0.6,
)
W1 = stretches(CG, NONE1 - 1)
i1 = int(W1.argmin())
c.prose(
    "The worst stretch of <> days, from July 31, 1997 to October 3, 2011, ended <> behind the savings account.",
    NONE1 - 1,
    -math.expm1(W1.min()),
    about=True,
)
c.holds(
    "9.1: that stretch runs from 1997-07-31 to 2011-10-03",
    (DATES[i1].date(), DATES[i1 + NONE1 - 2].date())
    == (date(1997, 7, 31), date(2011, 10, 3)),
)
c.holds(
    "9.1: over five years stocks lost to savings a little more often than over one",
    0.02 < SHARE1[1260] - SHARE1[252] < 0.05
    and "**Over five years stocks lost to the savings account even a little more often than over one.**"
    in c.text,
)
c.holds(
    "9.1's heading: one in four stretches of five years",
    0.22 < SHARE1[1260] < 0.28,
)
c.prose("Stocks did worse than savings in <> of the stretches.", SHARE1[252])
s252 = stretches(CS, 252)
c.prose(
    "In the stretch in the middle \\$1 in stocks became <>, and in the worst one <> cents.",
    math.exp(np.median(s252)),
    100 * math.exp(s252.min()),
    about=True,
)
c.prose(
    "Now stocks did worse in <> of the stretches. The worst one turned \\$1 into <> cents.",
    SHARE1[1260],
    100 * math.exp(stretches(CS, 1260).min()),
    about=True,
)
c.prose(
    "At 12 years <> of the stretches still lost to savings. At 14 years none did, and even the worst stretch turned \\$1 into <>.",
    SHARE1[3024],
    math.exp(stretches(CS, 3528).min()),
    about=True,
)
c.prose("And of the stretches of 12 years, <> lost.", SHARE1[3024])
c.holds("9.1: at 14 years, 3,528 days, none did", SHARE1[3528] == 0)

# --- 9.2: the coin that looks like the stock market, counted against the savings account ---
P_COIN = 0.5 + EDGE / (2 * COIN)
INTEREST_Y = YEAR * LB.mean()


def level(f):
    """c(fs): the share of heads that leaves the money where it started."""
    a = f * COIN
    return math.log(1 / (1 - a)) / math.log((1 + a) / (1 - a))


def coin_mu(f):
    a = f * COIN
    return P_COIN * math.log1p(a) + (1 - P_COIN) * math.log1p(-a)


def coin_ahead(n, f):
    """P(N_n > c(fs) n) and its complement, by the binomial."""
    k = math.floor(level(f) * n)
    return binom.sf(k, n, P_COIN), binom.cdf(k, n, P_COIN)


def coin_mean_log(n, f):
    return n * math.log1p((2 * P_COIN - 1) * f * COIN)


lo, hi = 1.0, 9.0
for _ in range(200):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if coin_mu(mid) > 0 else (lo, mid)
BRINK2 = lo
KELLY2 = (2 * P_COIN - 1) / COIN  # the stake fs = p - q, as on Part 1
c.prose("where $s = <>$ is the usual move and $f$ is your stake.", COIN, about=True)
c.prose(
    "With $f = 270\\%$ it is a stake of $2.7 \\times 1.17\\% = <>$, the <> that Kelly risks.",
    2.7 * 0.0117,
    2.7 * COIN,
    about=True,
)
c.prose(
    "Every day lands heads with the chance $p = <>$, independently", P_COIN, about=True
)
c.prose("And $(p - q)\\,s$ is the edge, <>.", (2 * P_COIN - 1) * COIN, about=True)
c.holds(
    "9.2: (p - q) s is the mean extra of a day",
    abs((2 * P_COIN - 1) * COIN - EDGE) < 1e-15,
)
c.prose(
    "At $f = 270\\%$ that is $\\mu(fs; p) = <>$ a day, or <> a year above the savings account. $\\mu$ is above 0 up to a stake of <>, the brink, twice Kelly's <>",
    coin_mu(2.7),
    YEAR * coin_mu(2.7),
    BRINK2,
    KELLY2,
    about=True,
)
c.holds(
    f"9.2: the brink of the coin, {BRINK2:.4f}, rounds to 540%, and so does twice Kelly's stake, {2 * KELLY2:.4f}",
    round(BRINK2, 1) == 5.4 and round(2 * KELLY2, 1) == 5.4,
)
c.prose(
    "At 270%, $c(fs)$ is <>, and the coin gives <>.", level(2.7), P_COIN, about=True
)
t = TBL[1]
for j, f in enumerate((1.0, 2.7, 6.0)):
    up, down = coin_ahead(2520, f)
    c.cell(f"9.2 tbl-n c(fs), {f}", level(f), t[0][2 + j], about=True)
    money_cell(f"9.2 tbl-n mean, {f}", coin_mean_log(2520, f), t[1][2 + j])
    money_cell(f"9.2 tbl-n middle, {f}", 2520 * coin_mu(f), t[2][2 + j])
    c.cell(f"9.2 tbl-n chance, {f}", up, t[3][2 + j], about=True)
    up, down = coin_ahead(25200, f)
    chance_cell(f"9.2 tbl-n chance after 100 years, {f}", up, down, t[4][2 + j])
c.holds(
    "9.2 tbl-n: the coin gives 51.58%",
    t[0][5].endswith(f"the coin gives {100 * P_COIN:.2f}%"),
)
c.prose(
    "$p = <>$ and $s = <>$, counted against the savings account.",
    P_COIN,
    COIN,
    about=True,
)
c.prose(
    "Read the last two rows across. The holder, at 100%, is ahead of the savings account sooner and more surely than Kelly: <> against <> after ten years. Kelly grows faster in the middle, ×<> against ×<>.",
    coin_ahead(2520, 1)[0],
    coin_ahead(2520, 2.7)[0],
    math.exp(2520 * coin_mu(2.7)),
    math.exp(2520 * coin_mu(1)),
    about=True,
)
c.prose(
    "At 600% the mean is ×<>, but the gambler in the middle has lost almost half, and the chance of being ahead falls as the years go on, from <> after ten years to <> after 100.",
    math.exp(coin_mean_log(2520, 6)),
    coin_ahead(2520, 6)[0],
    coin_ahead(25200, 6)[0],
    about=True,
)
c.holds(
    "9.2: at 600% the middle has lost between 40% and 50%",
    0.5 <= math.exp(2520 * coin_mu(6)) <= 0.6,
)
c.prose(
    "The gambler in the middle has ×<>, and the chance of being ahead of the savings account is <>.",
    math.exp(2520 * coin_mu(2.7)),
    coin_ahead(2520, 2.7)[0],
    about=True,
)
c.prose(
    "The middle grows more slowly, to ×<>, but the chance of being ahead rises to <>.",
    math.exp(2520 * coin_mu(1)),
    coin_ahead(2520, 1)[0],
    about=True,
)
c.prose(
    "The mean is ×<>, more than with any smaller stake. But the gambler in the middle has only ×<>, so they have lost almost half against the savings account, and the chance of being ahead is <>. Slide to 400 years, and the chance is <>.",
    math.exp(coin_mean_log(2520, 6)),
    math.exp(2520 * coin_mu(6)),
    coin_ahead(2520, 6)[0],
    coin_ahead(100800, 6)[0],
    about=True,
)
c.prose(
    "every stake below <> ends ahead of the savings account in the long run, and 270% grows fastest.",
    BRINK2,
    about=True,
)
c.prose(
    "Yes: <> against Kelly's <>. But the middle holds more with Kelly's stake, ×<> against ×<>.",
    coin_ahead(2520, 2)[0],
    coin_ahead(2520, 2.7)[0],
    math.exp(2520 * coin_mu(2.7)),
    math.exp(2520 * coin_mu(2)),
    about=True,
)

# --- 9.3: the best stake that n years of the past show ---
RMS_Y = COIN * math.sqrt(YEAR)  # the usual move of a year, as the root-mean-square
VAR_RMS = RMS_Y**2
BEST3 = EDGE_Y / VAR_RMS
TOP3 = INTEREST_Y + EDGE_Y**2 / (2 * VAR_RMS)
HOLDER3 = INTEREST_Y + EDGE_Y - VAR_RMS / 2
Z3 = EDGE_Y / RMS_Y


def wrong3(n):
    return 2 * norm.cdf(-Z3 * math.sqrt(n))


def grow3(n):
    return TOP3 - 1 / (2 * n)


c.prose(
    "Its edge is <> a year and its usual move <> a year, so by the hill as a formula of [Part 9.2](../favorable-games-best-stake/#hill-formula) the best stake is $0.093/0.0344 = <>$, or <>.",
    EDGE_Y,
    RMS_Y,
    0.093 / 0.0344,
    BEST3,
    about=True,
)
c.prose(
    "The edge of $n$ years is usually $<>/\\sqrt{n}$ points off. (To four digits the usual move of a year is <>.)",
    100 * RMS_Y,
    RMS_Y,
    about=True,
)
c.prose(
    "So the stake that the past shows is usually $1/(<>\\sqrt{n})$ off, which is about $<>\\%/\\sqrt{n}$. After the seven years before 2000 that is <>, after our 34 years <>, and after 400 years <>.",
    RMS_Y,
    100 / RMS_Y,
    1 / (RMS_Y * math.sqrt(7)),
    1 / (RMS_Y * math.sqrt(34)),
    1 / (RMS_Y * math.sqrt(400)),
    about=True,
)
c.prose(
    "That is <> points below the truth, and the give-or-take is $18.56/\\sqrt{n}$ points, so it is $<>\\sqrt{n}$ give-or-takes.",
    100 * EDGE_Y,
    Z3,
    about=True,
)
c.prose(
    "when the past shows an edge of more than <>. That is <> points above the truth, again $<>\\sqrt{n}$ give-or-takes.",
    2 * EDGE_Y,
    100 * EDGE_Y,
    Z3,
    about=True,
)
c.holds(
    f"9.3: twice the best stake, {2 * BEST3:.4f}, is about 540%",
    round(2 * BEST3, 1) == 5.4,
)
c.prose(
    "It is <> after one year, <> after seven, and <> after 34, and it goes to 0.",
    wrong3(1),
    wrong3(7),
    wrong3(34),
    about=True,
)
c.prose(
    "with seven years it grows at <> on average, where the rule has <>. From 15 years on the two agree to within 0.001.",
    grown[7],
    grow3(7),
)
c.holds(
    "9.3: the rule and the program agree to within 0.001 from 15 years on, not at 10",
    all(abs(grown[n] - grow3(n)) < 0.001 for n in (15, 20, 34))
    and abs(grown[10] - grow3(10)) > 0.001,
)
c.holds(
    "9.3: with a short past the program does better than the rule",
    all(grown[n] > grow3(n) for n in (1, 3, 5, 7, 8, 9, 10)),
)
c.holds(
    "9.3: the past beats the holder on average from ten years on, not at nine",
    grow3(10) > HOLDER3 > grow3(9),
)
c.holds(
    "9.3: the holder of the box is the holder of the days, to three digits",
    round(HOLDER3, 3) == round(YEAR * MU, 3),
)
t = TBL[2]
for j, n in enumerate((1, 7, 34, 400)):
    c.cell(
        f"9.3 tbl-n edge off, {n}",
        100 * RMS_Y / math.sqrt(n),
        t[0][2 + j].replace(" points", ""),
        about=True,
    )
    c.cell(
        f"9.3 tbl-n stake off, {n}", 1 / (RMS_Y * math.sqrt(n)), t[1][2 + j], about=True
    )
    if "times 10" in t[2][2 + j]:
        sci_holds(
            f"9.3 tbl-n chance, {n}",
            math.log10(2) + norm.logcdf(-Z3 * math.sqrt(n)) / LOG10,
            t[2][2 + j],
        )
    else:
        c.cell(f"9.3 tbl-n chance, {n}", wrong3(n), t[2][2 + j], about=True)
    c.cell(f"9.3 tbl-n growth, {n}", grow3(n), t[3][2 + j], about=True)
    c.cell(f"9.3 tbl-n holder, {n}", HOLDER3, t[4][2 + j], about=True)
c.prose(
    r"The best stake that $n$ years of the past show, if the market never changes: its edge is $252\,\overline{y} = <>$ a year and its usual move $s\sqrt{252} = <>$,",
    EDGE_Y,
    RMS_Y,
    about=True,
)
c.prose(
    "The stake that they show is 270%, give or take <>. With the chance <> it is 0% or less",
    1 / (RMS_Y * math.sqrt(7)),
    wrong3(7),
    about=True,
)
c.prose(
    "With ten years you can expect <> a year by the rule, as much as the holder has. With 34 it is <>, and the stake is still <>, give or take <>.",
    grow3(10),
    grow3(34),
    BEST3,
    1 / (RMS_Y * math.sqrt(34)),
    about=True,
)
c.holds("9.3: as much as the holder has", round(grow3(10), 3) == round(HOLDER3, 3))
c.prose(
    "Give or take <>, and you can expect <>, nearly the top of the hill.",
    1 / (RMS_Y * math.sqrt(400)),
    grow3(400),
    about=True,
)
c.prose(
    r"5. It is usually $18.6/\sqrt{20} = <>$ points off. So the 20 years may well show an edge of <>, and then the best stake is $0.051/0.0344 = <>$. Or they show <>, and then it is $0.135/0.0344 = <>$.",
    18.6 / math.sqrt(20),
    0.093 - 0.042,
    0.051 / 0.0344,
    0.093 + 0.042,
    0.135 / 0.0344,
    about=True,
)


# --- 9.4: three gamblers when the true edge is e: the bag of days moved ---
def lead4(stake, edge):
    """The mean and the SD of a year of log(money / savings), from the moved days."""
    moved = extra - EDGE + edge / YEAR
    lead = np.log1p(bill + stake * moved) - LB
    return YEAR * lead.mean(), math.sqrt(YEAR) * lead.std()


def ahead4(stake, edge, n):
    m, s = lead4(stake, edge)
    return norm.cdf(m * math.sqrt(n) / s), norm.cdf(-m * math.sqrt(n) / s)


B4, H4, O4 = (lead4(f, 0.03) for f in (2.65, 1.325, 1.0))
c.prose(
    "Over $n$ years the log of the believer's money over the savings account's adds up to $<>\\,n$ on average.",
    B4[0],
    about=True,
)
c.prose(
    "In a year it moves this log by <>, give or take. That is about 2.65 times the <> of stocks",
    B4[1],
    RMS_Y,
    about=True,
)
c.prose(
    "and divides it by <> in a bad one. The wrong belief costs you only <> a year against the savings account.",
    math.exp(B4[1]),
    -B4[0],
    about=True,
)
c.holds(
    "9.4: 0.495 is within 1% of 2.65 times 18.6%",
    abs(B4[1] / (2.65 * RMS_Y) - 1) < 0.01,
)
c.prose(
    "So after $n$ years the log is $<>\\,n$, give or take $<>\\sqrt{n}$.",
    B4[0],
    B4[1],
    about=True,
)
c.prose(
    "the chance below $-0.042\\sqrt{n}/0.495 = <>\\sqrt{n}$.",
    -0.042 / 0.495,
    about=True,
)
c.holds("9.4: -0.085 also from the unrounded rates", round(B4[0] / B4[1], 3) == -0.085)
c.prose(
    "The doubter grows at $<>$ a year above the savings account, give or take <> in a year, and the holder at $<>$, give or take <>. So their chances are the bell curve's below $<>\\sqrt{n}$ and $<>\\sqrt{n}$.",
    H4[0],
    H4[1],
    O4[0],
    O4[1],
    H4[0] / H4[1],
    O4[0] / O4[1],
    about=True,
)
t = TBL[3]
for j, n in enumerate((1, 10, 34, 100)):
    for row, (m, s) in ((0, B4), (2, H4), (4, O4)):
        money_cell(f"9.4 tbl-n money row {row}, {n} years", m * n, t[row][2 + j])
        c.cell(
            f"9.4 tbl-n chance row {row + 1}, {n} years",
            norm.cdf(m * math.sqrt(n) / s),
            t[row + 1][2 + j],
            about=True,
        )
c.prose(
    "The believer's chance of beating the savings account goes to 0, and the other two chances go to 1."
)
c.holds(
    "9.4: at a true edge of 3% the believer grows below the savings account, the other two above it",
    B4[0] < 0 < H4[0] < O4[0],
)
c.holds(
    "9.4: after 34 years nearly one believer in three is ahead",
    0.28 <= ahead4(2.65, 0.03, 34)[0] < 1 / 3,
)
c.prose(
    "after 34 years the believer is ahead with the chance <>, the doubter with <>, and the holder with <>.",
    *(ahead4(f, 0, 34)[0] for f in (2.65, 1.325, 1)),
    about=True,
)
c.holds(
    "9.4: at a true edge of 6% all three grow above the savings account",
    all(lead4(f, 0.06)[0] > 0 for f in (2.65, 1.325, 1)),
)
c.holds(
    "9.4: at a true edge of 0 all three grow below it, the larger stake faster",
    lead4(2.65, 0)[0] < lead4(1.325, 0)[0] < lead4(1, 0)[0] < 0,
)
c.prose(
    "The believer is ahead of the savings account with the chance <>, the doubter with <>, and the holder with <>.",
    *(ahead4(f, 0.03, 34)[0] for f in (2.65, 1.325, 1)),
    about=True,
)
c.prose(
    "The believer's chance falls to <> and then to <>. The doubter's rises to <> and then to <>.",
    ahead4(2.65, 0.03, 100)[0],
    ahead4(2.65, 0.03, 1000)[0],
    ahead4(1.325, 0.03, 100)[0],
    ahead4(1.325, 0.03, 1000)[0],
    about=True,
)
c.prose(
    "The three chances are <>, <> and <>. The believer grows fastest, and is still the least sure to be ahead.",
    *(ahead4(f, EDGE_Y, 34)[0] for f in (2.65, 1.325, 1)),
    about=True,
)

# --- 9.5: the forecast of the risk from the last n days ---
X5 = pd.Series(extra)
HALF_LOG_2PI = 0.5 * math.log(2 * math.pi)


def penalty5(n):
    """The average penalty over the days with 21 before them, looking back n days (or all so far)."""
    r = X5.rolling(n, min_periods=2).std().shift(1).to_numpy()
    pen = np.log(r) + extra**2 / (2 * r**2) + HALF_LOG_2PI
    return pen[21:].mean()


PEN5 = {n: penalty5(n) for n in (5, 15, 21, 63, 252, 1260)}
PEN_ALL5 = penalty5(N_DAYS)
SCAN5 = {n: penalty5(n) for n in range(10, 60)}
BEST5 = min(SCAN5, key=SCAN5.get)
c.prose("Average the penalty over the <> days.", N_DAYS - 21)
c.prose(
    "The month wins by <> a day against all the days so far. Like the 0.0310 of",
    PEN_ALL5 - PEN5[21],
)
c.holds(
    "9.5: Part 8.3 has a difference of two log-losses of 0.0310",
    "0.0310" in (REPO / "posts/favorable-games-electricity/index.qmd").read_text(),
)
t = TBL[4]
for j, n in enumerate((5, 21, 252, 1260)):
    c.cell(f"9.5 tbl-n penalty, {n}", PEN5[n], t[0][2 + j], about=True)
    c.cell(
        f"9.5 tbl-n against the month, {n}",
        PEN5[n] - PEN5[21],
        t[1][2 + j] if t[1][2 + j] != "0" else "0.000",
        about=True,
    )
    c.cell(
        f"9.5 tbl-n edge off, {n}",
        100 * RMS_Y * math.sqrt(YEAR / n),
        t[2][2 + j].replace(" points", ""),
        about=True,
    )
    c.cell(
        f"9.5 tbl-n edge off by the printed formula, {n}",
        18.56 * math.sqrt(YEAR / n),
        t[2][2 + j].replace(" points", ""),
        about=True,
    )
c.holds(
    "9.5 tbl-n: settles at -3.027 and +0.180",
    t[0][6].startswith(f"settles at −{-PEN_ALL5:.3f}")
    and t[1][6] == f"settles at +{PEN_ALL5 - PEN5[21]:.3f}",
)
c.prose("scored on the <> days with 21 days before them", N_DAYS - 21, about=True)
c.prose(
    "The best look-back is <> days, and the month's 21 days come within <> of it.",
    BEST5,
    PEN5[21] - SCAN5[BEST5],
    about=True,
)
c.holds(
    f"9.5: the month is within 0.002 of the best ({PEN5[21] - SCAN5[BEST5]:.5f})",
    0 < PEN5[21] - SCAN5[BEST5] <= 0.002,
)
c.prose(
    "As the look-back grows, it turns into all the days so far, and the penalty settles at <>.",
    PEN_ALL5,
)
c.prose(
    "The edge per year that they show is usually $<>\\sqrt{252/n}$ points off.",
    100 * RMS_Y,
)
c.holds(
    "9.5: to a tenth of the edge takes 400 years",
    round((10 * RMS_Y / EDGE_Y) ** 2, -2) == 400,
)
c.prose(
    "With <> days the penalty is worse by only <>, and with <> days, three months, by only <>.",
    15,
    PEN5[15] - PEN5[21],
    63,
    PEN5[63] - PEN5[21],
)
c.prose("Now the penalty is worse by <>.", PEN5[5] - PEN5[21])
c.holds("9.5: a week is worse than all the days so far", PEN5[5] > PEN_ALL5)
c.prose(
    "The penalty is worse by <>, and then by <>.",
    PEN5[252] - PEN5[21],
    PEN_ALL5 - PEN5[21],
)
c.prose("your trees beat the Market by <>.)", 0.031)
c.holds(
    "9.5's closed box: a bell curve can be higher than 1",
    0.399 / month_said.median() > 1
    and "The height of a bell curve can be more than 1, unlike a chance." in c.text,
)
c.prose(
    "your guess of the edge is now <> points off, where it was <> after a month.",
    100 * RMS_Y * math.sqrt(YEAR / (N_DAYS - 1)),
    100 * RMS_Y * math.sqrt(12),
    about=True,
)
c.holds(
    "9.5: 3.2 points is about a third of the edge",
    abs(100 * RMS_Y * math.sqrt(YEAR / (N_DAYS - 1)) / (100 * EDGE_Y) - 1 / 3) < 0.03,
)
c.prose(
    r"After $n$ years the guess is usually $18.6/\sqrt{n}$ points off. That is 2 if $\sqrt{n} = <>$, so $n$ is about <> years.",
    18.6 / 2,
    (18.6 / 2) ** 2,
    about=True,
)
c.prose(
    "Its penalty is worse than the month's by <>.",
    PEN_ALL5 - PEN5[21],
)

# --- 9.6: the follower with the steady gambler's ride, stretch by stretch ---
DIFF6 = np.asarray(S.play(more, days)) - np.asarray(S.play(HALF, days))
CD6 = np.r_[0.0, np.cumsum(DIFF6)]
LEAD6, LUCK6 = YEAR * DIFF6.mean(), math.sqrt(YEAR) * DIFF6.std()
REAL6 = {n: np.mean(stretches(CD6, n) > 0) for n in (252, 1260, 2520, 5040, 6048, 7560)}
ALL6 = 1 + max(n for n in range(1, N_DAYS) if stretches(CD6, n).min() < 0)
RNG6 = np.random.default_rng(2026)  # not the seed of the lab's table


def drawn6(n, draws=200_000, chunk=20_000):
    """The share of pasts of n days, drawn in quarters of 63 days in a row, in which the follower is ahead."""
    whole, rest = divmod(n, 63)
    ahead = 0
    for _ in range(draws // chunk):
        tot = np.zeros(chunk)
        if whole:
            st = RNG6.integers(0, N_DAYS - 63 + 1, (chunk, whole))
            tot += (CD6[st + 63] - CD6[st]).sum(axis=1)
        if rest:
            st = RNG6.integers(0, N_DAYS - rest + 1, chunk)
            tot += CD6[st + rest] - CD6[st]
        ahead += int((tot > 0).sum())
    return ahead / draws


DRAWN6 = {n: drawn6(n) for n in (252, 1260, 2520, 5040, 6048, 7560)}


def drawn_holds(what, n, printed):
    """A share of drawn pasts printed as a whole percent: within one point of another 200,000 draws."""
    c.holds(
        f"{what}: prints {printed}, another seed gives {100 * DRAWN6[n]:.2f}%",
        abs(100 * DRAWN6[n] - float(printed.rstrip("%"))) <= 1.0,
    )


c.prose(
    "with the steady gambler's ride the follower would have grown faster, at <> against <>.",
    S.play(more, days).mean() * YEAR,
    S.play(HALF, days).mean() * YEAR,
)
c.prose(
    "Over the 34 years this lead is <> a year on average. If the days were independent, the luck of a single year would be <>, ten times as large.",
    LEAD6,
    LUCK6,
    about=True,
)
c.holds("9.6: the luck is ten times the lead", round(LUCK6 / LEAD6) == 10)
c.prose(
    "after $n$ years the lead would be $<>\\,n$, give or take $<>\\sqrt{n}$.",
    LEAD6,
    LUCK6,
    about=True,
)
c.prose(
    "only when $\\sqrt{n} = 2 \\times 0.137/0.0137 = <>$, after about <> years.",
    2 * 0.137 / 0.0137,
    (2 * 0.137 / 0.0137) ** 2,
    about=True,
)
c.holds(
    "9.6: with the unrounded lead and luck, two give-or-takes take about 400 years",
    round((2 * LUCK6 / LEAD6) ** 2, -2) == 400,
)
t = TBL[5]
for j, n in enumerate((252, 1260, 2520, 5040)):
    s = stretches(CD6, n)
    money_cell(f"9.6 tbl-n at the lead, {n}", LEAD6 * n / YEAR, t[0][2 + j])
    money_cell(f"9.6 tbl-n real middle, {n}", np.median(s), t[1][2 + j])
    money_cell(f"9.6 tbl-n real worst, {n}", s.min(), t[2][2 + j])
    c.cell(f"9.6 tbl-n real share, {n}", REAL6[n], t[3][2 + j], about=True)
    drawn_holds(f"9.6 tbl-n drawn share, {n}", n, t[4][2 + j])
c.holds(
    "9.6 tbl-n: above 1 and 100% from 5,959 days on",
    t[2][6] == f"above 1 from {ALL6:,} days on"
    and t[3][6] == f"100% from {ALL6:,} days on",
)
c.prose(
    "The follower with larger stakes, <> on average, against the steady gambler with <>: every stretch of $n$ trading days among the <>",
    risk["average_stake"],
    HALF,
    N_DAYS,
    about=True,
)
c.holds(
    "9.6: three ten-year stretches that don't overlap, one of 24 years",
    N_DAYS // 2520 == 3
    and N_DAYS // 6048 == 1
    and "hold only three stretches of ten years that don't overlap, and only one of 24 years"
    in c.text,
)
c.holds(
    "9.6: about three chances in four after 30 years, nearly one in four behind",
    0.72 <= DRAWN6[7560] <= 0.78,
)
found6 = re.search(
    r"With more years the first share goes to 1, but slowly: after 10 years it is (\d+%), and after 30 years (\d+%)\.",
    c.text,
)
c.holds("9.6: the sentence on the shares after 10 and 30 years", bool(found6))
if found6:
    drawn_holds("9.6 open text, after 10 years", 2520, found6[1])
    drawn_holds("9.6 open text, after 30 years", 7560, found6[2])
c.holds(
    "9.6: the share rises with the years",
    sorted(DRAWN6.values()) == list(DRAWN6.values()),
)
c.prose(
    "The follower grew faster in <> of the real stretches and in",
    REAL6[252],
    about=True,
)
c.prose(
    "The real share rises to <> and <>, and the drawn pasts to",
    REAL6[1260],
    REAL6[2520],
    about=True,
)
for n, printed in (
    (252, "52%"),
    (1260, "60%"),
    (2520, "65%"),
    (6048, "74%"),
    (7560, "77%"),
):
    drawn_holds(f"9.6 lab step, n = {n}", n, printed)
c.holds("9.6: at 24 years, 6,048 days, every real stretch", REAL6[6048] == 1)

# --- 9.7: every stake against the holder, with the days drawn from the bag ---
HOLD7 = np.asarray(S.play(1.0, days))


def over7(f, against=HOLD7):
    """The mean and the usual move in a year of log(your money / theirs)."""
    d = np.asarray(S.play(f, days)) - against
    return YEAR * d.mean(), math.sqrt(YEAR) * d.std()


def ahead7(f, n, against=HOLD7):
    m, s = over7(f, against)
    return norm.cdf(m * math.sqrt(n) / s), norm.cdf(-m * math.sqrt(n) / s)


def sure7(f):
    m, s = over7(f)
    return (norm.ppf(0.95) * s / m) ** 2 if m > 0 else math.inf


def growth7(f):
    return S.play(f, days).mean() * YEAR


lo, hi = 3.0, 6.0
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if growth7(mid) > growth7(1.0) else (lo, mid)
CROSS7 = lo
c.holds(
    f"9.7: the stakes past 100% that beat the holder end at {CROSS7:.4f}, about 430%",
    round(CROSS7, 1) == 4.3,
)
c.holds(
    "9.7: no stake below 100% beats the holder",
    all(growth7(f) < growth7(1.0) for f in np.arange(0.05, 1.0, 0.05)),
)
c.prose(
    "The mean in a year is your growth rate minus the holder's, <>.",
    growth7(1.0),
    about=True,
)
t = TBL[6]
for j, f in enumerate((0.6, 1.325, 2.65, 4.5)):
    c.cell(f"9.7 tbl-n growth, {f}", growth7(f), t[0][1 + j], about=True)
    for row, n in ((1, 10), (2, 34), (3, 106)):
        up, down = ahead7(f, n)
        chance_cell(f"9.7 tbl-n chance after {n} years, {f}", up, down, t[row][1 + j])
    want = "goes to 1" if over7(f)[0] > 0 else "goes to 0"
    c.holds(f"9.7 tbl-n limit, {f}", t[4][1 + j] == want)
    yrs = sure7(f)
    c.holds(
        f"9.7 tbl-n years to 95%, {f}: {t[5][1 + j]} against {yrs:.2f}",
        t[5][1 + j] == ("never" if yrs == math.inf else f"{round(yrs)}"),
    )
c.prose("Growth rate per year (the holder: <>)", growth7(1.0), about=True)
c.prose(
    "you are 95% sure to be ahead of the holder after <> years, where Kelly needs <>.",
    sure7(1.325),
    sure7(2.65),
    about=True,
)
c.prose(
    "At 265% you hold <> times your money more in stocks than the holder, and at 132.5% only <> times, so your luck against the holder is about five times smaller.",
    2.65 - 1,
    1.325 - 1,
    about=True,
)
c.holds(
    "9.7: the luck at 265% is between 4.5 and 5.5 times the luck at 132.5%",
    4.5 < over7(2.65)[1] / over7(1.325)[1] < 5.5,
)
c.holds(
    "9.7: the lead shrinks less than the luck",
    over7(2.65)[0] / over7(1.325)[0] < over7(2.65)[1] / over7(1.325)[1],
)
c.prose(
    "You are ahead of the holder with the chance <>. To be 95% sure, you need <> years.",
    ahead7(2.65, 34)[0],
    sure7(2.65),
    about=True,
)
c.prose(
    "Kelly's stake would need about a century to be 95% sure of beating the holder. Half of it would need <> years.",
    sure7(1.325),
    about=True,
)
c.prose(
    "Now the chance is <>, and <> years are enough to be 95% sure.",
    ahead7(1.325, 34)[0],
    sure7(1.325),
    about=True,
)
c.prose(
    "After 34 years the chance is <> and then <>, and both go to 0",
    ahead7(0.6, 34)[0],
    ahead7(4.5, 34)[0],
    about=True,
)

# --- 9.8: the table of what to keep ---
c.prose(
    "With all your money in stocks that is ×<> and ×<> in a year",
    math.exp(YEAR * math.log(MEAN_FACTOR)),
    math.exp(YEAR * MU),
    about=True,
)
c.holds("9.8: about a century for Kelly's stake", round(sure7(2.65), -2) == 100)
c.prose(
    "The variance of a year was <>. So with an edge of 5% your best stake is $0.05/0.0344 = <>$, and with 3% it is <>.",
    VARIANCE_Y,
    0.05 / 0.0344,
    0.03 / 0.0344,
    about=True,
)
c.prose(
    "The seven years before 2000 said that you should stake <>, and the next ten said <>. Even all 34 years are usually off by <> points, a third of the edge that they show.",
    best_before,
    S.best_stake(days["2000":"2009"]),
    100 * MOVE_Y / math.sqrt(len(days) / YEAR),
)
c.holds(
    "9.8: 3.2 points are about a third of the edge",
    0.32 < MOVE_Y / math.sqrt(len(days) / YEAR) / EDGE_Y < 0.36,
)
c.prose(
    "you are on the left side of the hill for every edge above <> a year.", VARIANCE_Y
)
c.prose(
    "With 60% in stocks and the rest in savings, the worst fall of the 34 years was <>. With 100% it was <>.",
    fall(0.6),
    fall(1.0),
    about=True,
)
c.holds(
    "9.8, rule 3: half of the best stake for the past's edge is more than you own",
    EDGE_Y / VARIANCE_Y / 2 > 1,
)
c.prose("For a fund with a best stake of <>, the limit is <>.", 0.67, 0.33)
c.holds(
    "9.8, rule 4: the careful doubter against the doubter, once a little richer and once poorer",
    "in the test the careful doubter once ended a little richer than the doubter, and once poorer."
    in c.text,
)
four = c.table("tbl-four-stakes")
if_past, if_three = {}, {}
for row, stake in zip(four, (0, 0.6, 1, HALF, BEST), strict=True):
    c.holds(f"tbl-four-stakes: the row of {stake}", num(row[0].split(",")[0]) == stake)
    if_past[stake], if_three[stake] = rate(stake), rate(stake, moved(0.03))
    c.cell(f"tbl-four-stakes {stake}: the past", if_past[stake], row[1])
    c.cell(f"tbl-four-stakes {stake}: 3%", if_three[stake], row[2])
    c.cell(f"tbl-four-stakes {stake}: fall", fall(stake), row[3], about=True)
    if stake:
        c.cell(f"tbl-four-stakes {stake}: needs", needs(stake), row[4])
    else:
        c.holds("tbl-four-stakes 0: no edge needed", row[4] == "")
c.holds(
    "9.8: if the past was right, Kelly's stake grows fastest",
    max(if_past, key=if_past.get) == BEST,
)
c.holds(
    "9.8: at 3% Kelly's stake is the only one that shrinks your money, and none grows faster than 100%",
    [k for k, v in if_three.items() if v < 0] == [BEST]
    and max(if_three, key=if_three.get) == 1,
)

# --- the subtitles and descriptions, which the prose checks don't read by themselves ---
c.prose(
    "Four periods of the same stock market give four best stakes, from <> to <>, and four edges, from <> to <>.",
    S.best_stake(days["2000":"2009"]),
    best_before,
    min(real_edges),
    max(real_edges),
    about=True,
)
c.prose(
    "and it says <>, <>, <> and <>.", *(S.best_stake(days[a:b]) for a, b in PERIODS)
)
c.prose(
    "so 40 days are worth one toss of the 60% coin, and 34 years are worth <> tosses.",
    len(days) / PER_TOSS,
    about=True,
)


# --- the notation pass (Ravi, 2026-12-21) -----------------------------------------------
# Every page says who decides what, a letters column holds symbols only, and no old form is left.
for snippet in (
    "z_n(N_n; fs) , \\qquad\\text{where}\\qquad z_n(h; fs) = (1 + fs)^h \\, (1 - fs)^{n - h} .",
    "**Who decides what.** You decide the stake, here 100%, and how long you hold.",
    "**Who decides what.** You decide the stake $f$, and with it the coin's stake $fs$.",
    "**Who decides what.** You decide only how many years $n$ of the past to look at,",
    "**Who decides what.** The believer and the doubter decide a stake from the edge that they believe,",
    "**Who decides what.** You decide the look-back $n$, and with it every forecast $r$.",
    "**Who decides what.** The steady gambler decides one stake, 132.5%.",
    "**Who decides what.** You decide the stake $f$, and the holder stakes 100%.",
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
    "C_k",
    "\\\\mu = 0\\.000500",
    "with \\$\\\\mu = 0\\.000401\\$ \\|",
):
    c.holds(f"no Part 9 page writes {old}", not re.search(old, c.raw))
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
