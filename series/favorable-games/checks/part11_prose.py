"""Recompute the numbers that Part 11 writes by hand.

.venv-favorable-games/bin/python series/favorable-games/checks/part11_prose.py [-v]

Every number is worked out again here from the prices on the pages: the lay odds of 2.25 and 8,
the screen of 1.80 and 2.00, and the football match at 2.10, 3.40 and 3.80 to back and 2.20,
3.60 and 4.00 to lay. The chances of being ahead are sums of the binomial and of the
multinomial, done in logs. The numbers under the labs are checked by widgets/check_nlab.mjs
and widgets/check_play.mjs.
"""

import math
import re

import numpy as np
from prosecheck import Checker
from scipy.special import logsumexp
from scipy.stats import binom

PAGES = (
    "favorable-games-sell-a-bet",
    "favorable-games-the-band",
    "favorable-games-both-sides",
    "favorable-games-press-play-11",
)
c = Checker(*PAGES)
LOG_GDP = math.log(1.17e14)


def page_table(slug, label):
    """A table of one page: the labels tbl-n repeat from page to page."""
    return Checker(slug).table(label)


def mu(f, p, o):
    """Part 2.1's growth rate of a stake f at the odds o, with the chance p of winning."""
    return p * math.log1p((o - 1) * f) + (1 - p) * math.log1p(-f)


def kelly(p, o):
    return max(0.0, (p * o - 1) / (o - 1))


def level(f, o):
    """c(f; o): the share of wins that leaves you where you started."""
    return -math.log1p(-f) / (math.log1p((o - 1) * f) - math.log1p(-f))


def ahead(n, f, p, o):
    """Log P(N_n > c n) and log P(N_n <= c n), with N_n ~ Binomial(n, p)."""
    k = math.floor(level(f, o) * n + 1e-9)
    return float(binom.logsf(k, n, p)), float(binom.logcdf(k, n, p))


def printed_log(cell):
    r"""A cell as the page prints it, as (log10 of the value, how many decimals its digits carry).
    Reads ×1.06, ×6,167, $\times 5.6 \times 10^{24}$, 0.74, $7.4 \times 10^{-10}$.
    """
    s = (
        cell.replace("$", "")
        .replace("\\times", "×")
        .replace("{,}", "")
        .replace(",", "")
        .strip()
    )
    s = s.lstrip("×").strip()
    m = re.fullmatch(r"([\d.]+)\s*×\s*10\^\{(-?\d+)\}", s)
    if m:
        mant, e = m.groups()
        return math.log10(float(mant)) + int(e), mant
    return math.log10(float(s)), s


def agrees_log(log_e, cell):
    """Does a value given by its natural log print as this cell?"""
    lg, digits = printed_log(cell)
    places = len(digits.split(".")[1]) if "." in digits else 0
    exponent = math.floor(lg + 1e-12) if "10^" in cell else 0
    value = 10 ** (log_e / math.log(10) - exponent)
    return abs(value - float(digits)) <= 0.5000001 * 10**-places


def chance_cell(what, logp, logq, cell):
    r"""A chance: 0.74, 0.99996, $7.4 \times 10^{-10}$ or $1 - 1.6 \times 10^{-30}$."""
    s = cell.strip("$ ")
    if s.startswith("1 - "):
        c.holds(
            f"{what}: prints {cell}, computed 1 - {math.exp(logq):.3g}",
            agrees_log(logq, s[4:]),
        )
    else:
        c.holds(
            f"{what}: prints {cell}, computed {math.exp(logp):.6g}", agrees_log(logp, s)
        )


def money_cell(what, log_value, cell):
    c.holds(
        f"{what}: prints {cell}, computed e^{log_value:.6g}",
        agrees_log(log_value, cell),
    )


NS = (10, 100, 1000, 10000)

# --- 11.1: a lay is a back of the other side ---------------------------------------------------
c.prose(
    "If Bea wins, their \\$8 become $8 \\times 2.25 = <>$ dollars, a profit of \\$<>.",
    8 * 2.25,
    8 * 2.25 - 8,
)
c.prose("So a dollar that you put up becomes \\$<> if Ana wins", (10 + 8) / 10)
c.prose("For Bea that is $2.25/1.25 = <>$.", 2.25 / 1.25)
c.prose(
    "For Bea it is $1 - 0.4 \\times 2.25 = <>$, so you put up <> of your money.",
    1 - 0.4 * 2.25,
    1 - 0.4 * 2.25,
)
c.prose("$(0.6 \\times 1.8 - 1)/0.8 = <>$", (0.6 * 1.8 - 1) / 0.8)
c.holds(
    "11.1: the lay of Bea and the back of Ana have the same Kelly share",
    abs(kelly(0.6, 1.8) - (1 - 0.4 * 2.25)) < 1e-12,
)
c.prose("the stranger pays as if Bea won <> of the time", 1 / 2.25, about=True)
c.prose(
    "which is <> of the time. A dollar that you put up becomes $8/7 = <>$ dollars",
    1 / 8,
    8 / 7,
)
for row in c.table("tbl-longlay"):
    p = float(row[0].rstrip("%").replace("\\", "")) / 100
    c.cell(f"11.1 longlay at {p}: the mean", (1 - p) * 8 / 7, row[1])
    c.cell(f"11.1 longlay at {p}: the share", max(0, 1 - 8 * p), row[2])
    c.holds(
        f"11.1 longlay at {p}: the share is Kelly's for a back at 8/7",
        abs(kelly(1 - p, 8 / 7) - max(0, 1 - 8 * p)) < 1e-12,
    )
c.prose("brings back less than <> cents more than it cost", 3)
c.holds("11.1: less than 3 cents", 0.9 * 8 / 7 - 1 < 0.03)
c.prose(
    "If you think that the long shot wins one time in 40, it is <> of your money. The ceiling in that row is the chance that the long shot loses, <>.",
    1 - 8 / 40,
    1 - 1 / 40,
)

# 11.1 as n grows
P1, O1 = 0.1, 8 / 7
rows = page_table(PAGES[0], "tbl-n")
for f, base in ((0.2, 0), (0.6, 3)):
    for j, n in enumerate(NS):
        money_cell(
            f"11.1 tbl-n f={f}, n={n}: the mean",
            n * math.log1p(((1 - P1) * O1 - 1) * f),
            rows[base][2 + j],
        )
        money_cell(
            f"11.1 tbl-n f={f}, n={n}: the middle",
            n * mu(f, 1 - P1, O1),
            rows[base + 1][2 + j],
        )
        chance_cell(
            f"11.1 tbl-n f={f}, n={n}: ahead",
            *ahead(n, f, 1 - P1, O1),
            rows[base + 2][2 + j],
        )
for j, n in enumerate(NS):
    lp = n * math.log(1 - P1)
    chance_cell(
        f"11.1 tbl-n, n={n}: no loss yet", lp, math.log(-math.expm1(lp)), rows[6][2 + j]
    )
c.prose(
    "With a share of 20%, $\\mu(0.2; 0.9, 8/7) = <>$ and $c(0.2; 8/7) = <>$.",
    mu(0.2, 0.9, O1),
    level(0.2, O1),
)
c.prose(
    "With a share of 60%, $\\mu(0.6; 0.9, 8/7) = <>$ and $c(0.6; 8/7) = <>$.",
    mu(0.6, 0.9, O1),
    level(0.6, O1),
)
c.holds(
    "11.1: c is below 0.9 at 20% and above it at 60%",
    level(0.2, O1) < 0.9 < level(0.6, O1),
)
lost, won = math.log(0.4), math.log1p(0.6 / 7)
c.prose("it takes twelve won lays to make up for it")
c.holds("11.1: twelve won lays make up for a lost one", math.ceil(-lost / won) == 12)
c.holds(
    "11.1: after 10 bets the 60% layer is ahead only with ten wins",
    math.floor(level(0.6, O1) * 10 + 1e-9) == 9,
)
gdp60 = next(
    n for n in range(1, 10000) if n * math.log1p((0.9 * O1 - 1) * 0.6) > LOG_GDP
)
c.prose(
    "it passes what the whole world produces in a year after about <> bets",
    round(gdp60, -2),
    about=True,
)
c.holds(
    "11.1: two millionths of a cent",
    1.5e-6 < 100 * math.exp(1000 * mu(0.6, 0.9, O1)) < 2.5e-6,
)
c.prose(
    "at the growth rate 0.0030 it takes about <> bets to double the money",
    round(math.log(2) / mu(0.2, 0.9, O1), -1),
    about=True,
)
# 11.1 answers
c.prose("so your liability is \\$<>.", 5 * 6 - 5)
c.prose("becomes $30/25 = <>$ dollars. That is the odds $6/5 = <>$", 30 / 25, 6 / 5)
c.prose(
    "Yes, because $0.1 < 1/6 = <>$. The best share is $1 - 0.1 \\times 6 = <>$, so you put up <> of your money.",
    1 / 6,
    0.4,
    0.4,
)
c.prose("brings back $0.9 \\times 1.20 = <>$ dollars on average", 0.9 * 1.2)
c.prose("a back of Ana at $2.2/1.2 = <>$", 2.2 / 1.2)
c.prose(
    "Kelly's share for it is $1 - 0.4 \\times 2.2 = <>$, so you put up <>.",
    1 - 0.4 * 2.2,
    1 - 0.4 * 2.2,
)
c.prose(
    "A lost lay leaves <> of their money, and a won lay multiplies it by $1 + 0.2/7 = <>$.",
    0.8,
    1 + 0.2 / 7,
)
c.prose(
    "They need $1.0286^k \\ge 1/0.8 = <>$, so $k \\ge \\log 1.25/\\log 1.0286 = <>$. Eight",
    1.25,
    math.log(1.25) / math.log(1.0286),
)
c.holds(
    "11.1 answer 5: eight won lays",
    math.ceil(math.log(1.25) / math.log1p(0.2 / 7)) == 8,
)

# --- 11.2: the band ---------------------------------------------------------------------------
c.prose("when $p_1$ is above $1/1.80 = <>$.", 1 / 1.8)
c.prose("when $p_1$ is below $1/2.00 = <>$.", 0.5)
c.prose("To lay Ana at 2.00 is to back Bea at $2/1 = <>$", 2.0)
c.prose(
    "Say that you back Ana with \\$<> at 1.80, and lay her with a liability of \\$<> at 2.00.",
    1 / 1.8,
    1 - 1 / 2,
)
c.prose("the back brings $0.556 \\times 1.8 = <>$ dollar", 0.556 * 1.8, about=True)
c.prose(
    "And you have paid $0.556 + 0.50 = <>$ dollars for it.", 1 / 1.8 + 0.5, about=True
)
D = 0.05
o_d = 1 + (1 - D) * (1.8 - 1)
lay_d = 1 + (1 - D) / (2.0 - 1)
c.prose(
    "For Ana the back odds become $1 + 0.95 \\times 0.80 = <>$, and the lay becomes a back of Bea at $1 + 0.95/1.00 = <>$.",
    o_d,
    lay_d,
)
c.prose("\\frac{0.95}{1.95} = <>", (1 - D) / (2.0 - D))
c.prose("\\frac{1}{1.76} = <>", 1 / o_d)
c.holds(
    "11.2: the lay's end of the band is 1 - 1/1.95",
    abs((1 - D) / (2 - D) - (1 - 1 / lay_d)) < 1e-12,
)
for p in (0.4, 0.49, 0.53, 0.56, 0.6):
    for delta in (0, D):
        back, lay = kelly(p, 1 + (1 - delta) * 0.8), kelly(1 - p, 1 + (1 - delta))
        formula_back = max(0, p - (1 - p) / ((1 - delta) * 0.8))
        formula_lay = max(0, (1 - p) - p * 1.0 / (1 - delta))
        c.holds(
            f"11.2: the shares of the box at p={p}, delta={delta}",
            abs(back - formula_back) < 1e-12 and abs(lay - formula_lay) < 1e-12,
        )
c.holds(
    "11.2: 49% lays and 56% backs without the commission, both nothing with it",
    kelly(0.51, 2) > 0
    and kelly(0.56, 1.8) > 0
    and kelly(0.51, lay_d) == 0
    and kelly(0.56, o_d) == 0,
)
c.prose(
    "with 60% your back shrinks from <> to <>, and with 40% your lay shrinks from <> to <>.",
    kelly(0.6, 1.8),
    kelly(0.6, o_d),
    kelly(0.6, 2),
    kelly(0.6, lay_d),
)
c.prose("With $\\delta = 5\\%$, $o_\\delta = <>$.", o_d)
f_d = kelly(0.6, o_d)
rows = page_table(PAGES[1], "tbl-n")
for j, n in enumerate(NS):
    money_cell(
        f"11.2 tbl-n n={n}: no commission", n * mu(0.1, 0.6, 1.8), rows[0][2 + j]
    )
    money_cell(
        f"11.2 tbl-n n={n}: Kelly after the commission",
        n * mu(f_d, 0.6, o_d),
        rows[1][2 + j],
    )
    chance_cell(f"11.2 tbl-n n={n}: ahead", *ahead(n, f_d, 0.6, o_d), rows[2][2 + j])
    money_cell(
        f"11.2 tbl-n n={n}: 10% after the commission",
        n * mu(0.1, 0.6, o_d),
        rows[3][2 + j],
    )
c.prose("Without a commission, $\\mu(0.1; 0.6, 1.8) = <>$.", mu(0.1, 0.6, 1.8))
c.prose(
    "Kelly's stake is <>, $\\mu(0.0737; 0.6, 1.76) = <>$ and $c(0.0737; 1.76) = <>$; at 10%, $\\mu(0.1; 0.6, 1.76) = <>$.",
    f_d,
    mu(f_d, 0.6, o_d),
    level(f_d, o_d),
    mu(0.1, 0.6, o_d),
)
c.prose(
    "and now it is $0.6 \\times 1.76 - 1 = <>$, so the commission took <> of your edge.",
    0.6 * o_d - 1,
    1 - (0.6 * o_d - 1) / 0.08,
)
c.prose("$\\tfrac12 \\times 0.08 \\times 0.10 = <>$", 0.5 * 0.08 * 0.1)
c.prose("$\\tfrac12 \\times 0.056 \\times 0.074 = <>$", 0.5 * 0.056 * 0.074, about=True)
c.prose(
    "The gambler in the middle needed <> matches to double their money, and now needs <>.",
    round(math.log(2) / mu(0.1, 0.6, 1.8)),
    round(math.log(2) / mu(f_d, 0.6, o_d)),
    about=True,
)
c.prose("the growth rate falls to <>.", mu(0.1, 0.6, o_d))
c.holds(
    "11.2: about half of the growth",
    0.45 < mu(f_d, 0.6, o_d) / mu(0.1, 0.6, 1.8) < 0.55,
)
# 11.2 answers
c.prose(
    "Back when your chance is above $1/5.0 = <>$, lay when it is below $1/5.5 = <>$",
    1 / 5,
    1 / 5.5,
)
c.prose(
    "A lay with a liability of $1 - 1/5.5 = <>$ dollars brings $0.818 \\times 5.5/4.5 = <>$ dollar",
    1 - 1 / 5.5,
    0.818 * 5.5 / 4.5,
    about=True,
)
c.prose(
    "Together that is $<>$ dollars for a sure dollar. The fee of <> cents",
    1 / 5 + 1 - 1 / 5.5,
    100 * (1 / 5 - 1 / 5.5),
)
c.prose(
    "$(1 - \\delta)/(o^{\\text{lay}} - \\delta) = 0.95/5.45 = <>$ to $1/(1 + 0.95 \\times 4) = 1/4.8 = <>$.",
    0.95 / 5.45,
    1 / 4.8,
)
c.prose(
    "Kelly's share is $(1 - 0.45) - 0.45 \\times 1.00/0.95 = 0.55 - <> = <>$, so you put up <> of your money.",
    0.45 / 0.95,
    0.55 - 0.45 / 0.95,
    0.55 - 0.45 / 0.95,
)
c.holds(
    "11.2 answer 5: Kelly's lay share equals Part 2.1 at the odds 1.95",
    abs(kelly(0.55, lay_d) - (0.55 - 0.45 / 0.95)) < 1e-12,
)

# --- 11.3: seven bets ---------------------------------------------------------------------------
BACK = np.array([2.10, 3.40, 3.80])
LAY = np.array([2.20, 3.60, 4.00])
MENU = np.hstack([np.ones((3, 1)), np.diag(BACK), (1 - np.eye(3)) * LAY / (LAY - 1)])


def cover(menu, chances, rounds=20000):
    split = np.full(menu.shape[1], 1 / menu.shape[1])
    for _ in range(rounds):
        split = split * ((chances / (menu @ split)) @ menu)
    return split


def growth(split, menu, chances):
    return float(chances @ np.log(menu @ split))


prices = c.table("tbl-prices")
for i, row in enumerate(prices[:3]):
    c.cell(f"11.3 prices row {i}: back", BACK[i], row[1])
    c.cell(f"11.3 prices row {i}: back chance", 1 / BACK[i], row[3])
    c.cell(f"11.3 prices row {i}: lay chance", 1 / LAY[i], row[4])
c.cell("11.3 prices: backs add up", (1 / BACK).sum(), prices[3][3].strip("*"))
c.cell("11.3 prices: lays add up", (1 / LAY).sum(), prices[3][4].strip("*"))
c.prose("you would pay \\$<> for a sure dollar", (1 / BACK).sum())
for i, row in enumerate(c.table("tbl-menu")):
    for j, cell in enumerate(row[1:]):
        c.cell(f"11.3 menu ({i}, {j})", MENU[i, j], cell)
c.prose("$2.2/1.2 = <>$, $3.6/2.6 = <>$ and $4/3 = <>$", 2.2 / 1.2, 3.6 / 2.6, 4 / 3)
c.prose("Back home with \\$<> and away with \\$<>.", 1 / 2.1, 1 / 3.8)
c.prose("\\frac{1}{2.10} + \\frac{1}{3.80} = <>", 1 / 2.1 + 1 / 3.8)
c.prose(
    "with a liability of $1 - 1/3.60 = <>$ dollars, which brings $0.722 \\times 1.385 = <>$ dollar",
    1 - 1 / 3.6,
    0.722 * 1.385,
    about=True,
)
c.prose("That is <> cents cheaper.", 100 * (1 / 2.1 + 1 / 3.8 - (1 - 1 / 3.6)))
c.prose(
    "For the draw the band is $0.294 - 0.278 = <>$, and the cut is $1.033 - 1 = <>$.",
    1 / 3.4 - 1 / 3.6,
    (1 / BACK).sum() - 1,
)
c.holds(
    "11.3: the rule for the cheaper lay agrees with the costs",
    all(
        ((1 / BACK[i] - 1 / LAY[i]) < (1 / BACK).sum() - 1)
        == ((1 - 1 / LAY[i]) < (1 / BACK).sum() - 1 / BACK[i])
        for i in range(3)
    ),
)
best = {}
for draw in (0.30, 0.28, 0.26, 0.24, 0.22, 0.20, 0.18):
    ch = np.array([0.5, draw, 0.5 - draw])
    both, backs = cover(MENU, ch), cover(MENU[:, :4], ch)
    best[draw] = (ch, both, backs)
    c.holds(
        f"11.3 at {draw}: never backs and lays one outcome",
        all(min(both[1 + i], both[4 + i]) < 5e-4 for i in range(3)),
    )
    c.holds(f"11.3 at {draw}: never backs home", both[1] < 5e-4)
    c.holds(
        f"11.3 at {draw}: both sides grow faster",
        growth(both, MENU, ch) > growth(backs, MENU[:, :4], ch),
    )
homes = [best[d][2][1] for d in best]
c.prose(
    "The gambler who may only back puts <> to <> into it.",
    min(homes),
    max(homes),
    about=True,
)
ch28, both28, _ = best[0.28]
c.prose(
    "In the line for 28%, a dollar in the lay of the draw brings back <> cents on average, and the lay still gets <>.",
    100 * 0.72 * 3.6 / 2.6,
    both28[5],
)
c.holds("11.3: at 28% the lay of the draw has no edge", 0.72 * 3.6 / 2.6 < 1)
ch, both, backs = best[0.22]
v_both, v_backs = MENU @ both, MENU[:, :4] @ backs
mu_both, mu_backs = growth(both, MENU, ch), growth(backs, MENU[:, :4], ch)
c.prose(
    "At a draw of 22% the best split lays the draw with <> of your money and keeps the rest. It grows at <> per match, and the gambler who may only back grows at <>.",
    both[5],
    mu_both,
    mu_backs,
)
c.prose("which you think happens <> of the time, and its share is <>.", 0.78, both[5])
lay_c = 1 + 0.95 / 2.6
c.prose("bring back $1 + 0.95/2.6 = <>$ dollars, not <>.", lay_c, 3.6 / 2.6)
ch_c = np.array([0.5, 0.22, 0.28])
menu_c = MENU.copy()
menu_c[[0, 2], 5] = lay_c
both_c = cover(menu_c, ch_c)
c.prose(
    "The best share falls from <> to <>, and the growth rate from <> to <>.",
    both[5],
    both_c[5],
    mu_both,
    growth(both_c, menu_c, ch_c),
)
c.prose("who backs home with <> and away with <>.", backs[1], backs[3])
c.prose("The gambler who lays the draw has $v = (<>, <>, <>)$", *v_both)
c.prose("The gambler who backs has $v = (<>, <>, <>)$.", *v_backs)
rows = page_table(PAGES[2], "tbl-n")
mean_both, mean_backs = float(ch @ v_both), float(ch @ v_backs)
r = np.log(v_both / v_backs)


def lead(n):
    """Log P(both ahead of backs) and log P(not), conditioning on the draws."""
    q = 0.5 / 0.78
    up, down = [], []
    for d in range(n + 1):
        ld = binom.logpmf(d, n, 0.22)
        m = n - d
        h = np.arange(m + 1)
        val = h * r[0] + d * r[1] + (m - h) * r[2]
        lh = binom.logpmf(h, m, q)
        if (val > 0).any():
            up.append(ld + logsumexp(lh[val > 0]))
        if (val <= 0).any():
            down.append(ld + logsumexp(lh[val <= 0]))
    return float(logsumexp(up)), float(logsumexp(down))


for j, n in enumerate(NS):
    money_cell(f"11.3 tbl-n n={n}: both mean", n * math.log(mean_both), rows[0][2 + j])
    money_cell(f"11.3 tbl-n n={n}: both middle", n * mu_both, rows[1][2 + j])
    money_cell(
        f"11.3 tbl-n n={n}: backs mean", n * math.log(mean_backs), rows[2][2 + j]
    )
    money_cell(f"11.3 tbl-n n={n}: backs middle", n * mu_backs, rows[3][2 + j])
    chance_cell(f"11.3 tbl-n n={n}: ahead", *lead(n), rows[4][2 + j])
c.prose(
    "Both sides: $\\mu(\\vec\\lambda; \\vec p, o) = <>$. Backs only: $\\mu(\\vec\\lambda; \\vec p, o) = <>$.",
    mu_both,
    mu_backs,
)
c.prose(
    "they are ahead of the one who backs for all but <> gamblers in 100,000",
    1e5 * math.exp(lead(1000)[1]),
    about=True,
)
gdp3 = next(n for n in range(1, 10000) if n * math.log(mean_both) > LOG_GDP)
c.prose(
    "Their mean passes what the whole world produces in a year after about <> matches.",
    round(gdp3, -1),
    about=True,
)
c.prose(
    "Their log quotient falls by <> in a draw and rises by <> or <> in the other matches.",
    -r[1],
    r[0],
    r[2],
)
sd_lead = math.sqrt(float(ch @ r**2) - float(ch @ r) ** 2)
c.prose(
    "On average it rises by <> a match, give or take <>, so after 10 matches",
    float(ch @ r),
    sd_lead,
)
c.prose(
    "and after a thousand matches the chance that they are ahead is <>.",
    math.exp(lead(1000)[0]),
)
c.holds("11.3: about twice as fast", 1.7 < mu_both / mu_backs < 2.2)
# 11.3 answers
c.prose("If the home team wins: $70 + 20 \\times 1.385 = <>$ dollars.", 70 + 20 * 1.385)
c.prose(
    "If the away team wins: $70 + 20 \\times 1.385 + 10 \\times 3.80 = <>$ dollars.",
    70 + 20 * 1.385 + 38,
)
v1 = np.array([0.7 + 0.2 * 3.6 / 2.6, 0.7, 0.7 + 0.2 * 3.6 / 2.6 + 0.1 * 3.8])
terms = ch * np.log(v1)
c.prose("The factors are <>, <> and <>", *v1)
c.prose(
    "$0.5 \\log 0.977 + 0.22 \\log 0.70 + 0.28 \\log 1.357 = <> - <> + <> = <>$",
    terms[0],
    -terms[1],
    terms[2],
    terms.sum(),
)
c.prose("A lay of the away team costs $1 - 1/4.00 = <>$ dollars", 0.75)
c.prose(
    "Backs of home and the draw cost $1/2.10 + 1/3.40 = <>$ dollars. So the lay is cheaper, by <> cents.",
    1 / 2.1 + 1 / 3.4,
    round(100 * (1 / 2.1 + 1 / 3.4 - 0.75)),
)
c.prose(
    "The band of the away team is $0.263 - 0.25 = <>$, narrower than the cut of <>.",
    1 / 3.8 - 0.25,
    (1 / BACK).sum() - 1,
)
c.prose(
    "the lay brings $0.208 \\times 1.385 = <>$ of the <> that you hold, which is a part of <>.",
    0.208 * 1.385,
    v_both[0],
    both[5] * 3.6 / 2.6 / v_both[0],
)
c.prose("The mean is $0.78 \\times 0.267 = <>$", 0.78 * both[5] * 3.6 / 2.6 / v_both[0])

# --- 11.4: the table of random variables, and the lab --------------------------------------------
w = np.log(v_both)
c.prose(
    "It becomes \\$<> on average, give or take \\$<>.", 0.9 * O1, O1 * math.sqrt(0.09)
)
c.prose(
    "would become \\$<> on average, give or take \\$<>.",
    0.1 * 7.5,
    7.5 * math.sqrt(0.09),
)
c.prose(
    "Kelly's share is <> here, and <> for a layer who believes",
    kelly(0.9, O1),
    kelly(0.95, O1),
)
c.prose(
    "a commission of 5% turns the mean from \\$<> into \\$<>, so the edge falls from <> cents to <> cents.",
    0.6 * 1.8,
    0.6 * o_d,
    100 * (0.6 * 1.8 - 1),
    100 * (0.6 * o_d - 1),
)
c.prose(
    "Kelly's share falls from <> to <>, and the growth rate to about half.",
    kelly(0.6, 1.8),
    f_d,
)
c.prose(
    "The gambler who lays <> of their money on the draw has $v = (<>, <>, <>)$.",
    both[5],
    *v_both,
)
c.prose("grows at $\\mu^{\\text{both}} = <>$ a match", mu_both)
c.prose("at $\\mu^{\\text{backs}} = <>$.", mu_backs)
c.prose(
    "The last row grows by $<>$ a match on average, give or take $<>$.",
    float(ch @ r),
    sd_lead,
)
c.prose(
    "it is <> after 10 matches and <> after 1,000",
    math.exp(lead(10)[0]),
    math.exp(lead(1000)[0]),
)


def lab_growth(h, d, a, delta):
    """The lab of 11.4: back home at 2.10, lay the draw at 3.60 and the away team at 4.00."""
    out = []
    for i in range(3):
        net = (
            h * ((2.1 if i == 0 else 0) - 1)
            + d * ((0 if i == 1 else 3.6 / 2.6) - 1)
            + a * ((0 if i == 2 else 4 / 3) - 1)
        )
        out.append(1 + (net * (1 - delta) if net > 0 else net))
    return float(ch @ np.log(out))


grid = np.round(np.arange(0, 0.5001, 0.002), 3)
curve = np.array([lab_growth(0, d, 0, 0) for d in grid])
c.prose(
    "Its top is at <>, and from about <> on it is below 0.",
    grid[curve.argmax()],
    grid[curve < 0][0],
    about=True,
)
c.prose(
    "a dollar on it becomes $0.5 \\times 2.10 = <>$ dollars on average, and alone it would be worth a stake of <>.",
    1.05,
    kelly(0.5, 2.1),
)
c.prose(
    "But the growth per match falls from +<> to +<>.",
    lab_growth(0, 0.208, 0, 0),
    lab_growth(0.05, 0.208, 0, 0),
)
c.prose("The growth per match falls to +<>.", lab_growth(0, 0.208, 0, D))
curve_c = np.array([lab_growth(0, d, 0, D) for d in grid])
c.prose(
    "the top moves to <>, where the growth is +<>, as on",
    grid[curve_c.argmax()],
    curve_c.max(),
)
c.holds(
    "11.4: the lab's best lay with the commission is the program's",
    abs(grid[curve_c.argmax()] - both_c[5]) < 0.002,
)
c.prose("the lay of the draw doubles it")
c.holds(
    "11.4: the lab's top is the program's split",
    abs(grid[curve.argmax()] - both[5]) < 0.002,
)
c.finish()
