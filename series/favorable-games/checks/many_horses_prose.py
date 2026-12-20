"""Recompute the numbers that "Many Horses, One Wallet" writes by hand.

.venv-favorable-games/bin/python series/favorable-games/checks/many_horses_prose.py [-v]

The invented race is worked out here, the rule of the reserve is compared with Breiman's
general solver, and the comparisons that the post makes about the real odds are tested on
cache/betting-*.json. The post prints the real numbers itself, from the same files.
"""

import json
import math
from math import comb, log

import numpy as np
from favgames import kelly as K
from favgames.paths import CACHE
from prosecheck import Checker

c = Checker("kelly-many-horses")

P = np.array([0.5, 0.3, 0.2])
ODDS = np.array([1.95, 3.80, 3.60])


def rule(p, o):
    """The rule of the reserve: the stakes and the reserve."""
    p, o = np.asarray(p, float), np.asarray(o, float)
    if (1 / o).sum() < 1:
        return p.copy(), 0.0
    reserve, sp, sr = 1.0, 0.0, 0.0
    for i in np.argsort(-p * o):
        if p[i] * o[i] <= reserve:
            break
        sp, sr = sp + p[i], sr + 1 / o[i]
        reserve = (1 - sp) / (1 - sr)
    return np.maximum(p - reserve / o, 0), reserve


def growth(stakes, p, o):
    stakes = np.asarray(stakes, float)
    return float(p @ np.log(1 - stakes.sum() + stakes * o))


def solver(p, o):
    """Breiman's program with one more bet: the whole race at odds of 1, which is your pocket."""
    n = len(p)
    M = K.payout_matrix([{i} for i in range(n)] + [set(range(n))], [*o, 1.0], n)
    lam = K.solve(p, M)[0]
    return lam, K.growth(lam, p, M)


# --- the multinomial ---------------------------------------------------------------------
c.prose(
    "One order has the chance $0.5^5 \\times 0.3^3 \\times 0.2^2 = <>$",
    0.5**5 * 0.3**3 * 0.2**2,
)
orders = comb(10, 5) * comb(5, 3)
c.prose("and there are <> orders", orders)
c.prose(
    "$\\binom{10}{5} \\times \\binom{5}{3} = <> \\times <> = <>$",
    comb(10, 5),
    comb(5, 3),
    orders,
)
c.prose("\\times 0.2^2 = <> .", orders * 0.5**5 * 0.3**3 * 0.2**2)
c.prose("give or take $\\sqrt{100 \\times 0.3 \\times 0.7} = <>$", math.sqrt(21))

# --- the cut -----------------------------------------------------------------------------
market = 1 / ODDS
for row, p, o in zip(c.table("tbl-race"), P, ODDS, strict=False):
    c.cell(f"tbl-race {row[0]}: the Market's chance", 1 / o, row[3])
    c.cell(f"tbl-race {row[0]}: a dollar brings back", p * o, row[4])
c.cell("tbl-race: the sum", market.sum(), c.table("tbl-race")[3][3])
c.prose("add up to <>, and not to 1", market.sum())
c.prose("The extra <> is the cut", market.sum() - 1)
bet_all = float(P @ np.log(P * ODDS))
c.prose("+ 0.2 \\log 0.72 = <> .", bet_all)
c.prose(
    "is left with $0.975^5 \\times 1.14^3 \\times 0.72^2 = <>$",
    0.975**5 * 1.14**3 * 0.72**2,
)
c.prose("had a growth rate of $<>$", float(P @ np.log(P * np.array([2, 4, 4.0]))))

# --- two plans and the rule --------------------------------------------------------------
only = (0.3 * 3.8 - 1) / 2.8
c.prose("= \\frac{0.14}{2.80} = <> .", only)
g_only = growth([0, only, 0], P, ODDS)
c.prose("$0.3 \\log 1.14 + 0.7 \\log 0.95 = <>$", g_only)
stakes, reserve = rule(P, ODDS)
g_best = growth(stakes, P, ODDS)
c.prose("Take <> cents of every dollar and put them on Ada", stakes[0] * 100)
c.prose("raise the stake on Byte to <> cents", stakes[1] * 100)
c.prose("The other <> cents stay in your pocket", reserve * 100)
plans = c.table("tbl-plans")
c.cell("tbl-plans: only Byte", g_only, plans[0][4])
c.cell("tbl-plans: the best split", g_best, plans[1][4])
for j, (a, b) in enumerate(zip(plans[0][1:4], plans[1][1:4], strict=True)):
    c.cell(
        f"tbl-plans only Byte, horse {j}",
        1 - only + (only * ODDS[1] if j == 1 else 0),
        a,
    )
    c.cell(f"tbl-plans best, horse {j}", reserve + stakes[j] * ODDS[j], b)
c.prose(
    "has turned \\$1 into \\$<> with the first plan, and into \\$<> with the second",
    math.exp(1000 * g_only),
    math.exp(1000 * g_best),
    about=True,
)
c.prose("$\\dfrac{1 - 0.3}{1 - 0.263} = <>$", 0.7 / (1 - market[1]))
c.prose("$\\dfrac{1 - 0.8}{1 - 0.776} = <>$", reserve)
c.prose("and $0.263 + 0.513 = <>$ for the Market", market[0] + market[1])
c.prose(
    "So the reserve is <>. The stake on Byte is $0.3 - 0.893 \\times 0.263 = <>$, and the stake on Ada is $0.5 - 0.893 \\times 0.513 = <>$",
    reserve,
    stakes[1],
    stakes[0],
)
c.holds(
    "Ada loses on average but beats the reserve after Byte",
    P[0] * ODDS[0] < 1 and P[0] * ODDS[0] > 0.7 / (1 - market[1]),
)
c.holds("the best split grows faster than Byte alone", g_best > g_only > 0 > bet_all)

lam, g_solver = solver(P, ODDS)
c.holds(
    "the rule agrees with Breiman's solver",
    np.allclose(lam[:3], stakes, atol=1e-6) and abs(g_solver - g_best) < 1e-10,
)
rng = np.random.default_rng(7)
worst = 0.0
for _ in range(300):
    n = int(rng.integers(2, 9))
    p = rng.dirichlet(np.ones(n))
    o = (1 / rng.dirichlet(np.ones(n))) / rng.uniform(1.0, 1.4)
    s, _ = rule(p, o)
    worst = max(worst, abs(solver(p, o)[1] - growth(s, p, o)))
c.holds(f"and in 300 random races with a cut (largest gap {worst:.1e})", worst < 1e-8)

# --- the three checks and the two bookmakers ---------------------------------------------
for p, o in ((0.6, 2.0), (0.4, 3.0), (0.3, 3.8)):
    s, _ = rule([p, 1 - p], [o, 1.0000001])
    c.holds(
        f"one horse: the rule gives Part 2's stake at p = {p}, o = {o}",
        abs(s[0] - (p * o - 1) / (o - 1)) < 1e-9,
    )
c.holds(
    "no cut: the Market's chances add up to 1", abs(1 / 2 + 1 / 4 + 1 / 4 - 1) < 1e-12
)
c.prose(
    "\\$<> if Ada wins, \\$<> if Byte wins and \\$<> if Cobol wins, for every dollar",
    0.5 * 2,
    0.3 * 4,
    0.2 * 4,
)
best = np.array([2.10, 4.20, 4.50])
c.prose(
    "the Market's chances are <>, <> and <>, and they add up to <>",
    *(1 / best),
    (1 / best).sum(),
)
c.prose("Here that is $1/0.937 = <>$ dollars", 1 / (1 / best).sum())
c.prose("That is <> for certain", 1 / (1 / best).sum() - 1)
c.prose(
    "Your factors are <>, <> and <>, and the growth rate is <>, which is even better than the <> of the sure thing",
    *(P * best),
    float(P @ np.log(P * best)),
    log(1 / (1 / best).sum()),
)
lam, g = solver(P, best)
c.holds(
    "with a gap, the solver bets everything by the chances",
    lam[3] < 1e-6 and abs(g - float(P @ np.log(P * best))) < 1e-9,
)

# --- try it yourself ---------------------------------------------------------------------
p4, o4 = np.array([0.4, 0.3, 0.2, 0.1]), np.array([2.60, 3.00, 4.00, 12.00])
c.prose("= <> + <> + <> + <> = <>$. The cut is about 5%", *(1 / o4), (1 / o4).sum())
s4, r4 = rule(p4, o4)
c.prose("the new reserve is $(1 - 0.1)/(1 - 0.083) = <>$", 0.9 / (1 - 1 / 12))
c.prose("the reserve becomes $(1 - 0.5)/(1 - 0.083 - 0.385) = <>$", r4)
c.prose(
    "The stakes are $0.4 - 0.940/2.60 = <>$ on the first horse and $0.1 - 0.940/12 = <>$ on the fourth, and <> stays in your pocket",
    s4[0],
    s4[3],
    r4,
)
alone = 0.1 - (0.9 / (1 - 1 / 12)) / 12
c.prose("the stake is $0.1 - 0.982/12 = <>$", alone)
g_alone = growth([0, 0, 0, alone], p4, o4)
c.prose("$0.1 \\log 1.2 + 0.9 \\log 0.982 = <>$", g_alone)
c.prose("$0.4 \\log 1.04 + 0.1 \\log 1.2 + 0.5 \\log 0.9398 = <>$", growth(s4, p4, o4))
c.holds(
    "the classmate gives up about 40% of the growth",
    0.39 < 1 - g_alone / growth(s4, p4, o4) < 0.41 and round(r4, 4) == 0.9398,
)
c.holds(
    "the four-horse answer agrees with the solver",
    abs(solver(p4, o4)[1] - growth(s4, p4, o4)) < 1e-10,
)

# --- the random variables ----------------------------------------------------------------
rv = c.table("tbl-rv")
c.cell(
    "tbl-rv: SD of the count of Byte in 100",
    math.sqrt(21),
    rv[1][4].split("<br>")[1].split()[0],
)
c.cell(
    "tbl-rv: variance of the count of Byte in 100",
    21,
    rv[1][3].split("<br>")[1].split()[0],
)


def pair(cell):
    """The two illustrations under a formula: "$p_i o_i$ <br> 1.14 and 0.975"."""
    first, second = cell.split("<br>")[-1].split(" and ")
    return first.strip(), second.strip()


c.holds(
    "tbl-rv gives the general case first: P(I = i) = p_i, P(D_i = o_i) = p_i, P(V_k = v_i) = p_i",
    "P(I = i) = p_i" in rv[0][1]
    and "P(D_i = o_i) = p_i" in rv[3][1]
    and "P(V_k = v_i) = p_i" in rv[4][1]
    and "v_i = f_i\\,o_i + b" in rv[4][1]
    and "\\sum_i p_i\\,v_i" in rv[4][2]
    and "\\mu = \\sum_i p_i \\log v_i" in rv[5][2],
)
c.cell("tbl-rv: mean of a dollar on Byte", 0.3 * 3.8, pair(rv[3][2])[0])
c.cell("tbl-rv: variance of a dollar on Byte", 3.8**2 * 0.21, pair(rv[3][3])[0])
c.cell("tbl-rv: SD of a dollar on Byte", 3.8 * math.sqrt(0.21), pair(rv[3][4])[0])
c.cell("tbl-rv: mean of a dollar on Ada", 0.5 * 1.95, pair(rv[3][2])[1])
c.cell("tbl-rv: variance of a dollar on Ada", (1.95 * 0.5) ** 2, pair(rv[3][3])[1])
c.cell("tbl-rv: SD of a dollar on Ada", 1.95 * 0.5, pair(rv[3][4])[1])
factors = np.array(
    [reserve + stakes[0] * ODDS[0], reserve + stakes[1] * ODDS[1], reserve]
)
mean_v = float(P @ factors)
c.prose(
    r"With the best split: <> with chance 0.5, <> with chance 0.3, and <> with chance 0.2 | ${\sum_i p_i\,v_i}$ <br> <> | ${\sum_i p_i\,v_i^2}$ <br> ${{} - \mathbb{E}[V_k]^2}$ <br> <> | ${\sqrt{\operatorname{Var}[V_k]}}$ <br> <> |",
    *factors,
    mean_v,
    float(P @ (factors - mean_v) ** 2),
    math.sqrt(float(P @ (factors - mean_v) ** 2)),
)
logs = np.log(factors)
c.prose(
    r"With the best split: ${<>}$ with chance 0.5, ${<>}$ with chance 0.3, and ${<>}$ with chance 0.2 | the growth rate <br> ${\mu = \sum_i p_i \log v_i}$ <br> <> | ${\sum_i p_i\,(\log v_i)^2}$ <br> ${{} - \mu^2}$ <br> <> | ${\sqrt{\operatorname{Var}[W_k]}}$ <br> <> |",
    *logs,
    g_best,
    float(P @ (logs - g_best) ** 2),
    math.sqrt(float(P @ (logs - g_best) ** 2)),
)
sd_w = math.sqrt(float(P @ (logs - g_best) ** 2))
c.holds(
    f"growth and luck are level after about 500 races ({(sd_w / g_best) ** 2:.0f})",
    450 < (sd_w / g_best) ** 2 < 550,
)

# --- the real odds: the comparisons that the prose makes ---------------------------------
hk, tn, gf = (
    json.loads((CACHE / f"betting-{n}.json").read_text())
    for n in ("hk", "tennis", "golf")
)
race = np.array([h["win_odds"] for h in hk["examples"][0]["horses"]])
c.holds(
    "the Hong Kong race has seven horses, on 2017-09-03, race 3",
    len(race) == 7
    and hk["examples"][0]["day"] == "2017-09-03"
    and hk["examples"][0]["race_no"] == 3,
)
c.holds(
    "its cut is about four times the invented one",
    3.5 < ((1 / race).sum() - 1) / (market.sum() - 1) < 4.5,
)
c.prose("the chances add up to $1/0.825 = <>$", 1 / 0.825)
bands = hk["by_chance"]
c.holds(
    "the longest shots bring back the least, the favourites about the most",
    bands[0]["back_per_dollar"] == min(b["back_per_dollar"] for b in bands)
    and bands[0]["won"] < bands[0]["said"],
)
c.holds(
    "no horse beat a dollar in the second half",
    hk["bias_bettor"]["largest_chance_times_odds"] < 1
    and hk["bias_bettor"]["bets"] == 0,
)
c.holds("the fitted power is above 1", hk["bias_bettor"]["power"] > 1)
m = tn["example_plain"]
c.holds(
    "the tennis example is the French Open final of 2025-06-08",
    m["day"] == "2025-06-08" and m["tournament"] == "French Open",
)
mine = (1 / m["PSW"]) / (1 / m["PSW"] + 1 / m["PSL"])
c.holds("no bet on the winner of the final at Bet365", mine * m["B365W"] < 1)
c.holds(
    "Pinnacle takes the smaller cut",
    tn["book_median"]["pinnacle"] < tn["book_median"]["bet365"],
)
a = tn["kelly"]["bet365"]
c.holds(
    "at Bet365 the dollar shrank, though the plan said it would grow",
    a["final_factor"] < 1 < math.exp(a["total_planned"]),
)
c.holds(
    "half stakes lost less",
    a["final_factor"] < tn["kelly"]["bet365_half"]["final_factor"] < 1,
)
c.holds(
    "the best-odds column is under 1 about four times in ten",
    0.35 < tn["best_book_under_one"] < 0.45,
)
c.holds(
    "43 golf tournaments; most fields have 156 players",
    gf["events"] == 43 and sum(e["players"] == 156 for e in gf["list"]) > 21,
)
c.holds(
    "the three sums in the closing line are in rising order",
    tn["book_median"]["pinnacle"] < hk["book_median"] < gf["book_median"],
)
mast = next(e for e in gf["list"] if e["event"] == "2025 Masters")
c.holds(
    "McIlroy won the 2025 Masters at 7.5",
    mast["winner"] == "Rory McIlroy" and mast["winner_odds"] == 7.5,
)
c.prose(
    "A dollar on McIlroy brings back $0.16 \\times 7.5 = <>$ on average", 0.16 * 7.5
)
c.prose("the edge of 0.20, divided by the profit of <> on a winning dollar", 7.5 - 1)
c.holds(
    "one horse in: the rule is Part 2's formula",
    abs((0.16 - (0.84 / (1 - 1 / 7.5)) / 7.5) - 0.2 / 6.5) < 1e-12,
)
c.holds("the Market's chance for McIlroy rounds to 0.133", round(1 / 7.5, 3) == 0.133)

c.finish()
