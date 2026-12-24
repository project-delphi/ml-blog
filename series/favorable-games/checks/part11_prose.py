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
from prosecheck import REPO, Checker
from scipy.special import logsumexp
from scipy.stats import binom

PAGES = (
    "favorable-games-sell-a-bet",
    "favorable-games-the-band",
    "favorable-games-both-sides",
    "favorable-games-press-play-11",
)
c = Checker(*PAGES)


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

# --- 11.1: a lay is a bet on the other side -----------------------------------------------------
c.prose(
    "They offer \\$8 at the odds of 2.25. If Bea wins, their \\$8 become $8 \\times 2.25 = <>$ dollars, a profit of \\$<>.",
    8 * 2.25,
    8 * 2.25 - 8,
)
c.prose("The most that you can lose is \\$<>.", 8 * 1.25)
c.prose(
    "you get them back, and the stranger's \\$8 as well, so you hold \\$<>.", 10 + 8
)
c.prose("So a dollar that you put up becomes \\$<> if Ana wins", (10 + 8) / 10)
c.prose("For Bea that is $2.25/1.25 = <>$.", 2.25 / 1.25)
c.prose(
    "So your edge is $0.6 \\times 1.80 - 1 = <>$, and the profit on a winning dollar is <>.",
    0.6 * 1.8 - 1,
    0.8,
)
c.prose(
    "Your best share is $0.08/0.80 = <>$, so you put up <> of your money.",
    0.08 / 0.8,
    0.1,
)
c.prose(
    "For Bea the rule says $1 - 0.4 \\times 2.25 = <>$, the same <>.",
    1 - 0.4 * 2.25,
    0.1,
)
c.holds(
    "11.1: the lay of Bea and the back of Ana have the same Kelly share",
    abs(kelly(0.6, 1.8) - (1 - 0.4 * 2.25)) < 1e-12,
)
c.holds(
    "11.1: the formula 1 - p oL is Kelly's stake at the odds of the other side",
    all(
        abs((((1 - p) * lay / (lay - 1) - 1) / (lay / (lay - 1) - 1)) - (1 - p * lay))
        < 1e-12
        for p in (0.02, 0.1, 0.4)
        for lay in (1.5, 2.25, 8)
    ),
)
c.prose(
    "The stranger pays for Bea as if she won $1/2.25$ of the time, or <>.",
    1 / 2.25,
    about=True,
)
c.holds(
    "11.1: a lay never gets more than the chance that the outcome doesn't happen",
    all(
        1 - p * lay < 1 - p
        for p in (0.01, 0.1, 0.5, 0.9)
        for lay in (1.01, 1.5, 2.25, 8, 50)
    ),
)
c.prose(
    "Its backers pay as if it won one time in eight, which is <> of the time. A dollar that you put up becomes $8/7 = <>$ dollars",
    1 / 8,
    8 / 7,
)
long_rows = c.table("tbl-longlay")
c.holds("11.1 longlay: five rows", len(long_rows) == 5)
for row in long_rows:
    p = float(row[0].rstrip("%").replace("\\", "")) / 100
    c.cell(f"11.1 longlay at {p}: the mean", (1 - p) * 8 / 7, row[1])
    c.cell(f"11.1 longlay at {p}: the share", max(0, 1 - 8 * p), row[2])
    c.holds(
        f"11.1 longlay at {p}: the share is Kelly's for a back at 8/7",
        abs(kelly(1 - p, 8 / 7) - max(0, 1 - 8 * p)) < 1e-12,
    )
c.prose(
    "In the second row a dollar brings you less than <> cents on average. And still your best share is <>.",
    3,
    1 - 0.8,
)
c.holds("11.1: less than 3 cents", 0.9 * 8 / 7 - 1 < 0.03)
c.prose(
    "In the last row you think that the horse wins one time in 40, and you put up <> of your money.",
    1 - 8 / 40,
)
c.prose("The ceiling in this row is <>.", 1 - 1 / 40)
c.prose(
    "Your chance changes by only 2.5 points, and your share changes by <> points.",
    100 * 8 * 0.025,
)
c.prose("a mistake of 2.5 points moves the best stake by less than <> points.", 3)
c.holds(
    "11.1: 2.5 points of chance move a backer's stake by less than 3 points",
    2.5 * 8 / 7 < 3,
)

# the table of three layers, and how many won lays make up for a lost one
made = c.table("tbl-make-up")
c.holds("11.1 make-up: three rows", len(made) == 3)
needed = {}
for row, believed in zip(made, (0.10, 0.075, 0.05)):
    f = 1 - 8 * believed
    c.cell(
        f"11.1 make-up {believed}: the belief",
        believed,
        row[0].replace(" of the time", ""),
    )
    c.cell(f"11.1 make-up {believed}: the share", f, row[1])
    c.cell(f"11.1 make-up {believed}: a won lay", 1 + f / 7, row[2])
    c.cell(f"11.1 make-up {believed}: a lost lay", 1 - f, row[3])
    needed[f] = -math.log1p(-f) / math.log1p(f / 7)
    c.cell(f"11.1 make-up {believed}: won lays for a lost one", needed[f], row[4])
c.prose("So on average there are nine won lays for every lost one.")
c.holds(
    "11.1: nine is enough in the first row, and not in the others",
    [needed[k] < 9 for k in sorted(needed)] == [True, False, False],
)
c.holds(
    "11.1: nine won lays for a lost one is the same test as the growth rate",
    all((needed[k] < 9) == (mu(k, 0.9, 8 / 7) > 0) for k in needed),
)
c.holds(
    "11.1: in the long run the first layer grows without end, and the second goes to nothing",
    mu(0.2, 0.9, 8 / 7) > 0 > mu(0.4, 0.9, 8 / 7)
    and "your money grows without end. In the second row it is not quite enough, and in the long run your money goes to nothing."
    in c.text,
)
c.prose(
    "after 1,000 lays the gambler in the middle holds about two millionths of a cent of their dollar"
)
c.holds(
    "11.1: two millionths of a cent",
    1.5e-6 < 100 * math.exp(1000 * mu(0.6, 0.9, 8 / 7)) < 2.5e-6,
)
c.prose(
    "With a chance of <> they win their first five lays in a row", 0.9**5, about=True
)
c.prose("the third layer loses <> of their money.", 0.6)
c.prose(
    "Then 40% becomes <>, and that is the best share if the truth is 10%. And 60% becomes <>, where <> won lays make up for a lost one.",
    0.4 / 2,
    0.6 / 2,
    -math.log1p(-0.3) / math.log1p(0.3 / 7),
)
c.holds(
    "11.1: with half of their shares both layers grow again",
    mu(0.2, 0.9, 8 / 7) > 0 and mu(0.3, 0.9, 8 / 7) > 0,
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
c.prose(
    "at the growth rate <> it takes about <> lays to double the money",
    mu(0.2, 0.9, O1),
    round(math.log(2) / mu(0.2, 0.9, O1), -1),
    about=True,
)
c.prose("So their chance of being ahead is the chance of no loss yet, <>.", 0.9**10)
# 11.1 answers
c.prose(
    "the stranger's \\$5 become $5 \\times 6 = <>$ dollars, a profit of \\$<>, so your liability is \\$<>.",
    30,
    25,
    25,
)
c.prose("becomes $30/25 = <>$ dollars. That is the odds $6/5 = <>$", 30 / 25, 6 / 5)
c.prose(
    "Yes, because $0.1 < 1/6 = <>$. Your best share is $1 - 0.1 \\times 6 = <>$, so you put up <> of your money.",
    1 / 6,
    0.4,
    0.4,
)
c.prose(
    "A dollar that you put up becomes $0.9 \\times 1.20 = <>$ dollars on average, an edge of <> cents.",
    0.9 * 1.2,
    100 * (0.9 * 1.2 - 1),
)
c.prose("a back of Ana at $2.2/1.2 = <>$", 2.2 / 1.2)
c.prose(
    "Kelly's share for it is $1 - 0.4 \\times 2.2 = <>$, so you put up <>. (At the odds of 1.80 it would be <>.)",
    1 - 0.4 * 2.2,
    1 - 0.4 * 2.2,
    kelly(0.6, 1.8),
)
c.prose(
    "for a horse that you think wins 5% of the time, laid at 8, it is <> of your money",
    1 - 0.05 * 8,
)
c.prose(
    "A won lay multiplies your money by $1 + 0.2/4 = <>$, and a lost one by <>.",
    1 + 0.2 / 4,
    0.8,
)
c.prose(
    "You need $1.05^k = 1/0.8 = <>$, so $k = \\log 1.25/\\log 1.05 = <>$ won lays.",
    1 / 0.8,
    math.log(1.25) / math.log(1.05),
)
c.prose("so there are $85/15 = <>$ won lays for every lost one.", 85 / 15)
c.holds("11.1 answer 5: that is enough", mu(0.2, 0.85, 5 / 4) > 0)
c.prose("Kelly's share is $1 - 0.15 \\times 5 = <>$", 1 - 0.15 * 5)

# --- 11.2: the band and the commission ----------------------------------------------------------
c.prose("so if $p_1$ is above $1/1.80 = <>$.", 1 / 1.8)
c.prose("so if $p_1$ is below $1/2.00 = <>$.", 0.5)
c.prose(
    "Then a dollar in the back becomes $0.53 \\times 1.80 = <>$ dollars on average.",
    0.53 * 1.8,
)
c.prose("and it becomes $0.47 \\times 2.00 = <>$ dollars.", 0.47 * 2)
c.prose("buy a Yes on Ana for <> cents, or sell one for <>.", 100 / 1.8, 50, about=True)
c.prose("The best layer offers <>, and the best backer holds out for <>.", 1.8, 2)
c.prose(
    "To back Ana at 1.80 is to buy a Yes on her for $1/1.80$ dollars, or <> cents. To lay her at 2.00 is to sell a Yes on her for $1/2.00$ dollars, or <> cents.",
    100 / 1.8,
    50,
    about=True,
)
c.prose(
    "So you risk <> cents of your own to win the buyer's <>, and that is just what a No for <> cents does.",
    100 - 100 / 2,
    100 / 2,
    100 - 100 / 2,
)
c.prose("If you think that she wins <> times in 100, leave both alone.", 53)
c.holds("11.2: 53 cents is between the two prices", 100 / 2 < 53 < 100 / 1.8)
c.prose(
    "Say that you back Ana with \\$<> at 1.80, and you lay her with a liability of \\$<> at 2.00.",
    1 / 1.8,
    1 - 1 / 2,
)
c.prose("the back brings $0.556 \\times 1.80 = <>$ dollar", 0.556 * 1.8, about=True)
c.prose("the lay brings $0.50 \\times 2.00 = <>$ dollar", 0.5 * 2)
c.prose(
    "And you have paid $0.556 + 0.50 = <>$ dollars for it.", 1 / 1.8 + 0.5, about=True
)
D = 0.05
o_d = 1 + (1 - D) * (1.8 - 1)
lay_d = 1 + (1 - D) / (2.0 - 1)
c.prose(
    "A win used to bring you <> cents on the dollar. Now the exchange keeps 5% of that, which is <> cents, and you get <>.",
    80,
    80 * D,
    80 * (1 - D),
)
c.prose(
    "So a winning dollar becomes only \\$<>, and you need a chance above $1/1.76 = <>$.",
    o_d,
    1 / o_d,
)
c.prose("used to win a dollar, and now it wins <> cents.", 100 * (1 - D))
c.prose(
    "So it is a bet on Bea at the odds of <>, and Bea has to win more than $1/1.95 = <>$ of the time. For Ana this means less than <>.",
    lay_d,
    1 / lay_d,
    1 - 1 / lay_d,
)
c.prose(
    "It ran from <> to <>, and now it runs from <> to <>.",
    0.5,
    1 / 1.8,
    1 - 1 / lay_d,
    1 / o_d,
)
c.prose(
    "your best stake falls from <> to $0.056/0.76 = <>$.",
    kelly(0.6, 1.8),
    kelly(0.6, o_d),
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

# what the commission costs
rows = c.table("tbl-commission")
before = (1.8, 0.6 * 1.8 - 1, kelly(0.6, 1.8), mu(0.1, 0.6, 1.8))
after = (o_d, 0.6 * o_d - 1, kelly(0.6, o_d), mu(kelly(0.6, o_d), 0.6, o_d))
c.holds("11.2 commission: five rows", len(rows) == 5)
c.cell("11.2 commission: a winning dollar", before[0], rows[0][1])
c.cell("11.2 commission: a winning dollar, with it", after[0], rows[0][2])
c.cell("11.2 commission: edge", 100 * before[1], rows[1][1].replace(" cents", ""))
c.cell(
    "11.2 commission: edge, with it", 100 * after[1], rows[1][2].replace(" cents", "")
)
c.cell("11.2 commission: stake", before[2], rows[2][1])
c.cell("11.2 commission: stake, with it", after[2], rows[2][2])
c.cell("11.2 commission: growth", before[3], rows[3][1])
c.cell("11.2 commission: growth, with it", after[3], rows[3][2])
for k in (1, 2, 3):
    c.cell(
        f"11.2 commission: what is left, row {k}",
        after[k] / before[k],
        rows[k][3],
        about=True,
    )
c.cell("11.2 commission: matches", math.log(2) / before[3], rows[4][1], about=True)
c.cell(
    "11.2 commission: matches, with it", math.log(2) / after[3], rows[4][2], about=True
)
c.prose(
    "The exchange takes <> cents from every dollar that wins. Ana wins 60% of the time, so on average that is <> cents on every dollar that you stake.",
    4,
    0.6 * 4,
)
c.prose("But your edge was only <> cents, so <> of it is gone.", 8, 2.4 / 8)
c.prose(
    "You keep <> of <>, and that is <>.",
    after[1] / before[1],
    after[2] / before[2],
    0.70 * 0.74,
    about=True,
)
c.prose("then you grow at only <>.", mu(0.1, 0.6, o_d))
c.holds(
    "11.2: the old stake is a little worse than the new one",
    0 < mu(0.1, 0.6, o_d) < after[3],
)
c.holds("11.2: about half of the growth", 0.45 < after[3] / before[3] < 0.55)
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
c.prose("$\\tfrac12 \\times 0.08 \\times 0.10 = <>$", 0.5 * 0.08 * 0.1)
c.prose("$\\tfrac12 \\times 0.056 \\times 0.074 = <>$", 0.5 * 0.056 * 0.074, about=True)
c.prose("The third gambler grows at <>.", mu(0.1, 0.6, o_d))
loss = before[3] - mu(0.1, 0.6, o_d)
c.holds(
    "11.2: the right stake wins back only a small part of the loss",
    0 < (after[3] - mu(0.1, 0.6, o_d)) / loss < 0.2,
)
# 11.2 answers
c.prose(
    "Back it if your chance is above $1/5.0 = <>$, lay it if your chance is below $1/5.5 = <>$",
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
    "A back wins \\$<> on the dollar, and \\$<> after the commission, so the upper end is $1/4.8 = <>$.",
    4,
    4 * 0.95,
    1 / 4.8,
)
won55 = 0.95 / 4.5
c.prose(
    "a dollar that you put up wins $1/4.5 = <>$ dollars, and $0.95 \\times 0.222 = <>$ after the commission.",
    1 / 4.5,
    won55,
)
c.prose(
    "So the horse has to lose more than $1/1.211 = <>$ of the time, and the lower end is <>.",
    1 / (1 + won55),
    1 - 1 / (1 + won55),
)
c.holds(
    "11.2 answer 3: the lower end is the formula's",
    abs(1 - 1 / (1 + won55) - 0.95 / 5.45) < 1e-12,
)
c.prose(
    "Without the commission your edge is $0.57 \\times 1.80 - 1 = <>$, or <> cents on a dollar.",
    0.57 * 1.8 - 1,
    100 * (0.57 * 1.8 - 1),
)
c.prose(
    "With it your edge is $0.57 \\times 1.76 - 1 = <>$, about <> cents. So the commission takes <> of your edge.",
    0.57 * o_d - 1,
    100 * (0.57 * o_d - 1),
    1 - (0.57 * o_d - 1) / (0.57 * 1.8 - 1),
    about=True,
)
c.prose("Lay her, because 45% is below <>.", 1 - 1 / lay_d)
c.prose(
    "The edge is $0.55 \\times 1.95 - 1 = <>$, and the profit on a winning dollar is <>. So Kelly's share is $0.0725/0.95 = <>$, and you put up <> of your money.",
    0.55 * lay_d - 1,
    lay_d - 1,
    kelly(0.55, lay_d),
    kelly(0.55, lay_d),
)
c.holds(
    "11.2 answer 5: the formula of the box agrees",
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
c.holds("11.3 prices: three rows", len(prices) == 3)
for i, row in enumerate(prices):
    c.cell(f"11.3 prices row {i}: back", BACK[i], row[1])
    c.cell(f"11.3 prices row {i}: lay", LAY[i], row[2])
c.prose(
    "A back of the home team turns a dollar into \\$<> if the home team wins", BACK[0]
)
c.prose("into $3.6/2.6 = <>$ dollars if either team wins", 3.6 / 2.6)
c.prose("For a back of the home team it is $0.50 \\times 2.10 = <>$ dollars.", 1.05)
BELIEF = np.array([0.5, 0.22, 0.28])
menu_rows = c.table("tbl-menu")
c.holds("11.3 menu: four rows", len(menu_rows) == 4)
for i, row in enumerate(menu_rows[:3]):
    for j, cell in enumerate(row[1:]):
        c.cell(f"11.3 menu ({i}, {j})", MENU[i, j], cell)
means = BELIEF @ MENU
for j, cell in enumerate(menu_rows[3][1:]):
    c.cell(f"11.3 menu: the mean of bet {j}", means[j], cell.strip("*"))
    c.holds(
        f"11.3 menu: bet {j} is bold if and only if it has an edge",
        cell.startswith("**") == (means[j] > 1 + 1e-12),
    )
c.prose(
    "the back of the home team (<> cents on a dollar), the back of the away team (<> cents) and the lay of the draw (<> cents).",
    100 * (means[1] - 1),
    100 * (means[3] - 1),
    100 * (means[5] - 1),
)
c.holds("11.3: three of the seven bets have an edge", (means > 1 + 1e-12).sum() == 3)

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
ch, both, backs = best[0.22]
v_both, v_backs = MENU @ both, MENU[:, :4] @ backs
mu_both, mu_backs = growth(both, MENU, ch), growth(backs, MENU[:, :4], ch)
own = np.zeros(7)
own[1], own[3], own[5] = kelly(0.5, 2.1), kelly(0.28, 3.8), kelly(0.78, 3.6 / 2.6)
own[0] = 1 - own.sum()
c.prose("These stakes are <>, <> and <>.", own[1], own[3], own[5])
splits = c.table("tbl-splits")
c.holds("11.3 splits: three rows", len(splits) == 3)
for row, (name, split) in zip(
    splits,
    (
        ("backs only", np.append(backs, [0, 0, 0])),
        ("all three", own),
        ("the lay", both),
    ),
):
    for i, cell in enumerate(row[1:4]):
        c.cell(f"11.3 splits, {name}: outcome {i}", (MENU @ split)[i], cell)
    c.cell(f"11.3 splits, {name}: growth", growth(split, MENU, ch), row[4].strip("*"))
c.prose(
    "**Backs only:** <> on the home team and <> on the away team", backs[1], backs[3]
)
c.prose(
    "**All three:** <> on the home team, <> on the away team, and a lay of the draw with <>",
    own[1],
    own[3],
    own[5],
)
c.prose("**The lay of the draw and nothing else:** <>", both[5])
c.prose("They grow about twice as fast as the one who can only back.")
c.holds("11.3: about twice as fast", 1.7 < mu_both / mu_backs < 2.2)
c.holds(
    "11.3: the program adds nothing to the lay", (both[[1, 2, 3, 4, 6]] < 1e-6).all()
)

# the price: two backs or one lay
c.prose(
    "put <> cents on the home team, because $0.476 \\times 2.10 = <>$ dollar.",
    100 / 2.1,
    0.476 * 2.1,
    about=True,
)
c.prose(
    "And put <> cents on the away team, because $0.263 \\times 3.80 = <>$ dollar. Together you pay <> cents.",
    100 / 3.8,
    0.263 * 3.8,
    100 / 2.1 + 100 / 3.8,
    about=True,
)
c.prose(
    "put up <> cents, because $0.722 \\times 1.385 = <>$ dollar.",
    100 * (1 - 1 / 3.6),
    0.722 * 1.385,
    about=True,
)
c.prose("The lay is <> cents cheaper.", 100 * (1 / 2.1 + 1 / 3.8 - (1 - 1 / 3.6)))
c.prose(
    "In our match the three backs cost $0.476 + 0.294 + 0.263 = <>$ dollars, so the cut is <>.",
    (1 / BACK).sum(),
    (1 / BACK).sum() - 1,
)
c.prose("The band of the draw is only $0.294 - 0.278 = <>$ wide.", 1 / 3.4 - 1 / 3.6)
c.holds(
    "11.3: the rule for the cheaper lay agrees with the costs",
    all(
        ((1 / BACK[i] - 1 / LAY[i]) < (1 / BACK).sum() - 1)
        == ((1 - 1 / LAY[i]) < (1 / BACK).sum() - 1 / BACK[i])
        for i in range(3)
    ),
)
c.holds(
    "11.3: in this match each lay is cheaper than backs of the other two",
    all((1 - 1 / LAY[i]) < (1 / BACK).sum() - 1 / BACK[i] for i in range(3)),
)

# what a bet counts once you hold the lay
counts = (ch / v_both) @ MENU
c.prose("each of your dollars has already become \\$<>.", v_both[0])
c.prose("\\frac{1.05}{1.08} = <> .", 1.05 / 1.08)
c.prose("It counts as $1.064/1.08 = <>$", 1.064 / 1.08)
c.holds(
    "11.3: this is the mean of what a dollar brings over what you hold",
    abs(counts[1] - 1.05 / 1.08) < 1e-6 and abs(counts[3] - 1.064 / 1.08) < 1e-6,
)
c.prose(
    "A team wins with the chance <>, and then the dollar counts for only $1/1.08$.",
    ch[0] + ch[2],
)
c.prose(
    "A draw comes with the chance <>, and then it counts for $1/0.792$, because you hold only \\$<> for every dollar",
    ch[1],
    v_both[1],
)
c.prose("On average that is $0.78/1.08 + 0.22/0.792 = <>$.", 0.78 / 1.08 + 0.22 / 0.792)
c.prose("So a dollar in your pocket counts as just <>.", counts[0], about=True)
c.holds("11.3: a dollar that you keep counts as 1", abs(counts[0] - 1) < 1e-6)
c.holds("11.3: no bet counts more than 1", counts.max() < 1 + 1e-6)
for draw, (chances, split, _) in best.items():
    c.holds(
        f"11.3 at {draw}: a back of the home team counts less than 1",
        ((chances / (MENU @ split)) @ MENU)[1] < 1 - 1e-3,
    )
c.prose("<> billion, even in steps of 1%", math.comb(106, 6) / 1e9)
ch28, both28, _ = best[0.28]
c.prose(
    "A dollar in the lay of the draw brings back only <> cents on average, and still the program puts <> of your money there.",
    100 * 0.72 * 3.6 / 2.6,
    both28[5],
)
c.holds("11.3: at 28% the lay of the draw has no edge", 0.72 * 3.6 / 2.6 < 1)
v28 = MENU @ both28
c.holds("11.3: at 28% you hold the least after an away win", v28.argmin() == 2)
ratios = [growth(b, MENU, h) / growth(k, MENU[:, :4], h) for h, b, k in best.values()]
c.prose("between <> and <> times as fast", min(ratios), max(ratios))
# with a commission of 5%, for the lab of 11.4
lay_c = 1 + 0.95 / 2.6
menu_c = MENU.copy()
menu_c[[0, 2], 5] = lay_c
both_c = cover(menu_c, ch)
zero = np.array([0.0, 0.25, 0.25, 0.25, 0, 0, 0.25])
for _ in range(500):
    zero = zero * ((ch / (MENU @ zero)) @ MENU)
c.prose(
    "(But a share of 0 stays 0. That is why you start with something on every bet.)"
)
c.holds(
    "11.3: a share of 0 stays 0, and the split misses the best one",
    zero[0] == zero[4] == zero[5] == 0
    and abs(zero.sum() - 1) < 1e-9
    and growth(zero, MENU, ch) < mu_both - 1e-3,
)
c.prose(
    "The gambler who lays the draw has $v = (<>, <>, <>)$: they win <> whenever a team wins, and lose the <> when",
    *v_both,
    v_both[0] - 1,
    both[5],
    about=True,
)
c.prose(
    "The gambler who can only back has <> on the home team and <> on the away team, so $v = (<>, <>, <>)$.",
    backs[1],
    backs[3],
    *v_backs,
)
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
    "The gambler with both sides lays the draw with <>, and is ahead of the other one with a chance of <>.",
    both[5],
    math.exp(lead(10)[0]),
)
c.prose("and the chance of being ahead is nearly 1.")
c.holds("11.3: nearly 1 after 1,000 matches", math.exp(lead(1000)[0]) > 0.999)


def ahead_with(draws, n=10):
    """The chance that the lay is ahead after n matches with this many draws."""
    m = n - draws
    h = np.arange(m + 1)
    value = h * r[0] + draws * r[1] + (m - h) * r[2]
    return float(binom.pmf(h, m, 0.5 / 0.78)[value > 0].sum())


c.prose(
    "With two draws in the ten matches the gambler with both sides is nearly always ahead, and with three they are nearly always behind."
)
c.holds(
    "11.3: two draws in ten matches, and three",
    ahead_with(2) > 0.99 and ahead_with(3) < 0.05,
)
c.prose(
    "is ahead for all but <> pairs of gamblers in 100,000",
    1e5 * math.exp(lead(1000)[1]),
    about=True,
)
c.prose(
    "a draw costs them <>, and the other matches bring them <> or <>.",
    -r[1],
    r[0],
    r[2],
)
sd_lead = math.sqrt(float(ch @ r**2) - float(ch @ r) ** 2)
c.prose(
    "On average it rises by <> a match, give or take <>. So after 10 matches",
    float(ch @ r),
    sd_lead,
)
c.prose("and the chance of being ahead is only <>.", math.exp(lead(10)[0]))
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
c.prose("while the best split grows at <>.", mu_both)
c.holds(
    "11.3 answer 2: without the back of the away team the split is nearly the best",
    growth(np.array([0.8, 0, 0, 0, 0, 0.2, 0]), MENU, ch) > 0.99 * mu_both,
)
c.prose("The lay costs $1 - 1/4.00 = <>$ dollars.", 0.75)
c.prose(
    "The backs of the home team and the draw cost $1/2.10 + 1/3.40 = <>$ dollars. So the lay is <> cents cheaper.",
    1 / 2.1 + 1 / 3.4,
    round(100 * (1 / 2.1 + 1 / 3.4 - 0.75)),
)
ch30, both30, _ = best[0.30]
means30 = ch30 @ MENU
c.prose(
    "the back of the home team ($0.5 \\times 2.10 = <>$), the back of the draw ($0.3 \\times 3.40 = <>$) and the lay of the away team ($0.8 \\times 1.333 = <>$)",
    means30[1],
    means30[2],
    means30[6],
)
c.holds(
    "11.3 answer 4: these three and no other bet have an edge",
    [bool(m > 1 + 1e-12) for m in means30]
    == [False, True, True, False, False, False, True],
)
c.prose("Kelly's share for it is $1 - 0.2 \\times 4.00 = <>$.", 1 - 0.2 * 4)
c.holds("11.3 answer 4: the program takes only this lay", abs(both30[6] - 0.2) < 1e-6)
v30 = MENU @ both30
c.prose("With this lay you hold \\$<> for every dollar", v30[0])
c.prose(
    "count as only $1.05/1.067 = <>$ and $1.02/1.067 = <>$.",
    means30[1] / v30[0],
    means30[2] / v30[0],
)
c.prose(
    "the lay brings $0.208 \\times 1.385 = <>$ of the <> that you hold. That is a part of <>.",
    0.208 * 1.385,
    v_both[0],
    both[5] * 3.6 / 2.6 / v_both[0],
)
c.prose("The mean is $0.78 \\times 0.267 = <>$", 0.78 * both[5] * 3.6 / 2.6 / v_both[0])

# --- 11.4: five rules, the table of random variables, the lab, and the farewell ------------------
c.prose("Growth, if you are off by <> points |", 2.5)
rules = c.table("tbl-half")
c.holds("11.4 half: six rows", len(rules) == 6)
three = (
    ("back Ana", 0.60, 1.8),
    ("lay the horse", 0.925, 8 / 7),
    ("lay the draw", 0.78, 3.6 / 2.6),
)
kept, full_off, half_off = [], [], []
for k, (name, p, o) in enumerate(three):
    full = kelly(p, o)
    for row, share in zip(rules[2 * k : 2 * k + 2], (full, full / 2)):
        c.cell(
            f"11.4 half, {name}: the stake", share, row[2].replace("half of it, ", "")
        )
        c.cell(f"11.4 half, {name} at {share:.3f}: right", mu(share, p, o), row[3])
        c.cell(
            f"11.4 half, {name} at {share:.3f}: off", mu(share, p - 0.025, o), row[4]
        )
    kept.append(mu(full / 2, p, o) / mu(full, p, o))
    full_off.append(mu(full, p - 0.025, o))
    half_off.append(mu(full / 2, p - 0.025, o))
c.prose("half of the stake costs you a little more than a quarter of your growth.")
c.holds("11.4: a little more than a quarter", all(0.70 < k < 0.75 for k in kept))
c.prose(
    "the half stake still grows in all three bets, and the full stake shrinks your money in two of them."
)
c.holds(
    "11.4: every half stake grows if you are off, and two of the full ones do not",
    min(half_off) > 0 and sum(g < 0 for g in full_off) == 2,
)
c.prose(
    "On a bet with an edge of <> cents, 5% of your winnings took half of your growth.",
    100 * (0.6 * 1.8 - 1),
)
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
c.prose("the best split without the lays at $\\mu^{\\text{backs}} = <>$.", mu_backs)
c.prose("the lay of the draw about doubles it")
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
    "the top moves to <>, where the growth is +<>.",
    grid[curve_c.argmax()],
    curve_c.max(),
)
c.holds(
    "11.4: the lab's best lay with the commission is the program's",
    abs(grid[curve_c.argmax()] - both_c[5]) < 0.002,
)
c.holds(
    "11.4: the lab's top is the program's split",
    abs(grid[curve.argmax()] - both[5]) < 0.002,
)

# the farewell
farewell = c.raw[c.raw.index("## Eleven parts in eleven sentences") :]
sentences = farewell[: farewell.index("And if you want to keep only one line")]
c.holds(
    "the four roads come before the farewell, and there are four",
    c.raw.index("## Four good roads from here {#roads}")
    < c.raw.index("## Eleven parts in eleven sentences")
    and len(
        re.findall(
            r"^- \*\*",
            c.raw[c.raw.index("{#roads}") : c.raw.index("{#farewell}")],
            flags=re.M,
        )
    )
    == 4,
)
links = re.findall(r"\]\(\.\./(favorable-games-[a-z0-9-]+)/\)", sentences)
order = re.findall(
    r"^- part: ([\d.]+)\n(?:  .*\n)*?  slug: ([\w-]+)",
    (REPO / "series/favorable-games/parts.yml").read_text(),
    flags=re.M,
)
number = {slug: int(part.split(".")[0]) for part, slug in order}
c.holds(
    f"the farewell links one page of each part before this one, in order ({len(links)})",
    [number[slug] for slug in links] == list(range(1, 11)),
)
c.holds(
    "the farewell has eleven sentences",
    len(re.findall(r"^\d+\. ", sentences, flags=re.M)) == 11,
)
c.prose("twice the stake brings twice the gain but about four times the drag")
drag = [0.2 * f - mu(f, 0.6, 2) for f in (0.1, 0.2, 0.4)]
c.holds(
    "the farewell: twice the stake, about four times the drag",
    all(3.9 < drag[k + 1] / drag[k] < 4.4 for k in range(2)),
)
c.prose("so far enough above the best stake even a good bet makes you poorer.")
c.holds("the farewell: far above the best stake our coin shrinks", mu(0.5, 0.6, 2) < 0)
c.prose("nobody saves more than a tiny part of Kelly's time on average.")
c.holds(
    "the farewell: on the way to a million, that part is below 2%",
    math.log(1.2) / math.log(1e6) < 0.02,
)
linked = set(
    re.findall(r"\]\(\.\./((?:favorable-games|kelly|gamblers)[a-z0-9-]*)/", c.raw)
)
c.holds(
    f"every page that Part 11 links to exists ({len(linked)} pages)",
    all((REPO / "posts" / slug / "index.qmd").exists() for slug in linked),
)
edition = REPO / "series/favorable-games/edition/index.qmd"
c.holds(
    "the edition is linked, and each of its five sections names the part that unpacks it",
    "](../../series/favorable-games/edition/)" in c.raw
    and len(re.findall(r"^## \d\. ", edition.read_text(), flags=re.M))
    == edition.read_text().count("[Unpacked in [Part")
    == 5,
)
c.prose("It has only <> pages,", 78 - 65 + 1)
closer = "Bet. What. You. Know. Keep. Enough. To. Play. Again. Tomorrow."
c.holds("the closer has 10 words", closer in c.text and len(closer.split()) == 10)
c.finish()
