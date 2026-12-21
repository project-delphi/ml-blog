"""Recompute the numbers that Part 9 writes by hand.

.venv-favorable-games/bin/python series/favorable-games/checks/part9_prose.py [-v]

Nearly all of them are worked out here from cache/sp500-days.csv.gz, which has one row per
trading day. The test with costs and the redrawn pasts come from favgames.sp500 and from
cache/sp500.json, which favgames.runs.sp500_days writes.
"""

import json
import math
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
    r"the chance of heads minus the chance of tails, $f^* = p - q$. Here that is $<> - <> = <>$.",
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
c.prose(r"the best stake stays what it was: $0.093/0.186^2 = <>$.", 0.093 / 0.186**2)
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
    "And at a stake of <> you are back where you would be with the savings account.",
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
    "the decades that come out of it show you anything from <> to <>.",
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
c.prose(r"40 times 3.7 cents make <>.", 40 * 0.037)
c.prose(
    r"so after 40 days the usual move is $\sqrt{40} \times 1.17 = <>$ dollars",
    math.sqrt(40) * 1.17,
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
c.prose(
    "The seven wonderful years before 2000 were worth <> tosses.",
    len(before) / PER_TOSS,
    about=True,
)
c.prose(
    r"Here that is $\sqrt{44 \times 0.6 \times 0.4} = <>$. That is <> of 44.",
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
c.prose("It is 0.93 if $\\sqrt{n}$ is <>. So $n$ is <> years.", 18.6 / 0.93, 400)
c.holds("New York's stock exchange dates from 1792", 2026 - 1792 < 250)
c.prose(
    "We have 34 years, and they are worth <> tosses.", len(days) / PER_TOSS, about=True
)
c.prose(
    "Two economists collected the prices of <> stock markets, from the 1920s to 1996, and the American market grew faster than all the others",
    39,
)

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
    "the full stake is the best one: it earns <> a year more than the savings account. The half stake still earns <> more. That is three quarters of it.",
    above(BEST, EDGE_Y),
    above(BEST / 2, EDGE_Y),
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
c.prose("Then your worst fall is typically about <>.", typical[str(BEST)], about=True)
c.prose(
    "and your worst fall is typically about <>.", typical[str(BEST / 2)], about=True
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
    "15% against 4%. The difference is <> points.",
    100 * (wildest_group[0] - quiet[0]),
    about=True,
)
c.prose(
    r"So the give-or-take is $\sqrt{12^2 + 4^2} = <>$ points",
    math.hypot(12, 4),
    about=True,
)
c.holds(
    "the exact give-or-takes give 13 too",
    round(100 * math.hypot(quiet[1], wildest_group[1])) == 13,
)
c.holds(
    "the table prints 12 and 4 for the two give-or-takes",
    round(100 * wildest_group[1]) == 12 and round(100 * quiet[1]) == 4,
)
c.prose(
    "After one month your guess for the edge of a year is usually about <> points off",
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
    "We choose the stakes so that they are <> on average, which is half of 265%.", HALF
)
c.prose(
    "In the wild October of 2008 the stake went down to <>, and in the quiet October of 2017 it went up to <>.",
    follow[21:].min(),
    follow.max(),
    about=True,
)
c.prose(
    "American stocks fell by 20.5% in a single day. Meet such a day with a stake of 478%, and you lose <> of your money.",
    4.78 * 0.205,
    about=True,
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
c.prose("So we draw pieces of the past: <> days in a row,", 63)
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
    r"After 27 years the believer has <>. On the way they lost <> of their money.",
    ends["The believer", "2000"],
    0.98,
    about=True,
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
    "After one year it is <>, after ten years <>, and after 34 years <>.",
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
c.prose("In one year you gain <> on the holder on average.", lead.mean() * YEAR)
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
c.prose("And a life of 80 years is only about <> tosses long.", 500)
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
c.prose("The variance of a year is <>, as on", VARIANCE_Y)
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
    "On @fig-hill the hill is about <> high both at <> and at <>, against <> at the top and <> for the savings account.",
    rate(BEST / 2),
    BEST / 2,
    1.5 * BEST,
    rate(BEST),
    rate(0),
    about=True,
)
c.holds(
    "the hill is 0.12 high at one and a half times the best stake too",
    round(rate(1.5 * BEST), 2) == 0.12,
)
c.holds(
    "both keep about three quarters of the growth above the savings account",
    all(
        abs((rate(s) - rate(0)) / (rate(BEST) - rate(0)) - 0.75) < 0.02
        for s in (BEST / 2, 1.5 * BEST)
    ),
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
    "For the 34 years the interest is <>, the edge <> and the variance <>",
    rate(0),
    EDGE_Y,
    VARIANCE_Y,
)
c.prose(
    r"With 265% that is $2.65 \times 0.06 - 2.65^2 \times 0.0344/2 = <> - <> = <>$.",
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
    r"So $\frac14 - \frac{1}{32} = \frac{7}{32}$ is left, and that is $\frac{7}{16}$ of $\frac12$, or <>.",
    7 / 16,
    about=True,
)
c.holds("a quarter keeps 7/16", abs((0.25 - 0.25**2 / 2) / 0.5 - 7 / 16) < 1e-12)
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
c.prose("Those days moved four times as far as the days after the quietest tenth")
c.holds("four times", round(came.iloc[-1] / came.iloc[0]) == 4)
c.holds(
    "and the month said even more",
    told.iloc[-1] / told.iloc[0] > came.iloc[-1] / came.iloc[0],
)
c.prose(
    "From the fifth group on, the dots lie close to the diagonal: none of them is two give-or-takes away from it."
)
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
c.prose("The usual move of <> days is a little uncertain too.", len(quiet), about=True)
rng = np.random.default_rng(1961)
spread0 = np.std(
    [quiet[rng.integers(0, len(quiet), len(quiet))].std(ddof=1) for _ in range(20_000)]
)
c.prose(
    "Their usual move comes out as <>, give or take <>.", came.iloc[0], 100 * spread0
)
c.prose("The dot is six give-or-takes above the diagonal")
c.holds("six give-or-takes", 5.5 < (came.iloc[0] - told.iloc[0]) / spread0 < 7)
second = days.extra[known][group == 1].to_numpy()
spread1 = np.std(
    [
        second[rng.integers(0, len(second), len(second))].std(ddof=1)
        for _ in range(20_000)
    ]
)
c.prose(
    "In the second group of @fig-risk the month said <>, and the days moved <>, give or take <>.",
    told.iloc[1],
    came.iloc[1],
    100 * spread1,
)
c.prose(
    r"The gap is $0.64 - 0.53 = <>$ points, and that is almost five give-or-takes of 0.023.",
    0.64 - 0.53,
)
c.holds(
    "almost five",
    4.5 < (0.64 - 0.53) / 0.023 < 5
    and 4.5 < (came.iloc[1] - told.iloc[1]) / spread1 < 5.2,
)
c.prose(
    "The month forecasts <>. But in @fig-risk the days after such months had a usual move of <>.",
    told.iloc[1],
    came.iloc[1],
)
# the tails, in units of the month's usual move
units = (days.extra[known] / said[known]).to_numpy()
bell = [math.erfc(k / math.sqrt(2)) for k in (1, 2, 3, 4)]
beyond = [int(np.sum(np.abs(units) > k)) for k in (1, 2, 3, 4)]
c.prose(
    "about <> of the days would be more than one unit away from 0, <> more than two units, and <> more than three.",
    bell[0],
    bell[1],
    bell[2],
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
    "But moves of more than three units came on <> days, where the bell curve expects about <>, six times as many.",
    beyond[2],
    bell[2] * len(units),
    about=True,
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
c.prose("For the month's usual move it is <>.", penalty(said[known].to_numpy()))
c.prose(
    "A forecaster who always says the usual move of all the days so far gets <>.",
    penalty(so_far),
)
c.prose(
    "One who always says 1.17%, the usual move of all 34 years, gets <>,",
    penalty(np.full(len(y), MOVE)),
)
c.prose(
    "so the month wins by <> a day.",
    penalty(np.full(len(y), MOVE)) - penalty(said[known].to_numpy()),
)
c.prose(
    "it loses to the month by <> a day.",
    penalty(np.full(len(y), MOVE)) - penalty(said[known].to_numpy()),
)
c.prose("It has the blind spot of the forecaster who always says <> on", 0.416)
c.holds(
    "Part 8.5 says 41.6%",
    "always says 41.6% a perfect 0"
    in " ".join(
        (REPO / "posts/favorable-games-check-the-chances/index.qmd").read_text().split()
    ),
)

# 9.6: the follower's extremes, the 1987 crash, and the exercises
c.prose(
    "In the wild October of 2008 the stake went down to <>, and in the quiet October of 2017 it went up to <>.",
    follow[21:].min(),
    follow.max(),
    about=True,
)
c.prose(
    "Meet such a day with a stake of 478%, and you lose <> of your money.",
    4.78 * 0.205,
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
    r"so $24\% \times 1.549/1.144 = <>$. They lose $32.5\% \times 10.9\% = <>$. The steady gambler loses $132.5\% \times 10.9\% = <>$.",
    0.24 * 1.549 / 1.144,
    0.325 * 0.109,
    1.325 * 0.109,
)
c.holds(
    "the 24% and the 10.9% of March 16",
    round(follow["2020-03-16"], 2) == 0.24
    and round(-days.extra["2020-03-16"], 3) == 0.109,
)
c.prose("At 265% it was <> in these 34 years", fall(BEST), about=True)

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
c.prose(r"${P(\lvert Y_k/R_k \rvert > 1) = <>}$", beyond[0] / len(units))
c.prose(r"${P(\lvert Y_k/R_k \rvert > 2) = <>}$", beyond[1] / len(units))
c.prose(r"${P(\lvert Y_k/R_k \rvert > 3) = <>}$", beyond[2] / len(units))
c.prose("A bell curve would give <>, <> and <>", bell[0], bell[1], bell[2])
c.prose("close to 0 <br> <>", units.mean())
c.prose(
    "1 if the month's forecast came true <br> <> | 1 if the month's forecast came true <br> <>",
    units.var(),
    units.std(),
)
c.prose(
    "It has <>, a little more. But it lands more than 3 away from 0 on <> days",
    units.var(),
    beyond[2],
)
c.prose(
    "127 of the days are more than three usual moves of the whole bag, <>, away from the mean.",
    3 * MOVE,
)
c.prose(
    "the month's forecast of the risk of day $k$ | from <> to <> |",
    said.min(),
    said.max(),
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
    "A fall of 86% takes <> off the log of your money, and half of that, <>, is a fall of <>.",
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
    r"it is $18.6 \times \sqrt{12} = <>$ points off.", 18.6 * math.sqrt(12), about=True
)
# 9.6: the worst falls of the program, finding 35, and the edge by fifths, finding 36
said = days.extra.rolling(21).std().shift(1)
follower = 1 / said
follower = (1.325 * follower / follower.mean()).fillna(0)
log_follow = np.log(1 + days.bill + follower * days.extra)
log_steady = np.log(1 + days.bill + 1.325 * days.extra)
c.prose(
    "The follower's worst fall in the 34 years is <>, against <> for the steady gambler and <> for the full stake of 265%.",
    S.worst_fall(log_follow),
    S.worst_fall(log_steady),
    fall(BEST),
    about=True,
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

c.finish()
