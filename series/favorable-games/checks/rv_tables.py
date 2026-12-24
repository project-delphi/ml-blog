"""The random-variable tables of the series: check them, and gather them on one page.

    .venv-favorable-games/bin/python series/favorable-games/checks/rv_tables.py          check
    .venv-favorable-games/bin/python series/favorable-games/checks/rv_tables.py write    rebuild the page

Every part of the series closes with a table of its random variables, `@tbl-rv`, and so do four
companion posts. This script reads the fifteen tables from the frozen records, where the inline
code is already worked out, so render a post before you run it. It checks that

- every row names a symbol and says in words what it is,
- every row writes the random variable as a function of what chance decides, such as the tosses,
- every row gives its values and their chances as an equation,
- no cell holds the numbers of an example: the tables are in letters only, and
- `series/favorable-games/variables/index.qmd`, the page with all fifteen tables, is what this
  script would write today.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PAGE = REPO / "series/favorable-games/variables/index.qmd"

# The numbers of an example: a decimal, a percentage or an amount of dollars. Whole numbers
# may stay, because formulas need them: 1 - f, 4pq, the 18 slips of a bag.
EXAMPLE = re.compile(r"\d\.\d|%|\\\$\s*\d")

POSTS = [
    ("favorable-games-press-play", "Part 1"),
    ("favorable-games-press-play-2", "Part 2"),
    ("favorable-games-press-play-3", "Part 3"),
    ("favorable-games-press-play-4", "Part 4"),
    ("favorable-games-press-play-5", "Part 5"),
    ("favorable-games-press-play-6", "Part 6"),
    ("favorable-games-press-play-7", "Part 7"),
    ("favorable-games-press-play-8", "Part 8"),
    ("favorable-games-press-play-9", "Part 9"),
    ("favorable-games-press-play-10", "Part 10"),
    ("favorable-games-press-play-11", "Part 11"),
    ("kelly-many-horses", "Real odds"),
    ("kelly-where-the-cut-hides", "Real odds"),
    ("kelly-overlapping-bets", "Real odds"),
    ("kelly-and-mean-variance", "Real odds"),
]

# Paragraphs that the page says at the top, in its own words.
AT_THE_TOP = ("**$H$, $V$ and $W$ belong to one toss",)

# Sentences that every box repeats. The page says them once, at the top.
REPEATED = (
    r"^As in Parts? \d",
    r"^Part 1 showed how to describe",
    r"^A distribution says which values",
    r"^The (second|third) column (writes|gives) every distribution",
    r"^As in Part 1, \$P\(X = x\)\$",
    r"^\$P\(X = x\)\$ is the chance that",
    r"^So the (first|second) row",
    r"^@tbl-rv (does that|lists every random variable of this part with)",
)

HEAD = """---
title: "Every Random Variable of Favorable Games"
subtitle: "The fifteen tables of the series on one page: what each random variable is, how it follows from the tosses or the outcomes, the equation for its values and their chances, its mean, its variance and its standard deviation"
description: "Every random variable of the Favorable Games series in one place. Each row names the variable, writes it as a function of the tosses or the outcomes, gives an equation for its values and their chances, and lists its mean, variance and standard deviation."
author: "Ravi Kalia"
title-block-banner: true
toc: true
include-in-header:
  - text: '<script src="../../../widget-kit/kit.js"></script>'
---

<!-- Written by series/favorable-games/checks/rv_tables.py. Edit the posts, then run it with `write`. -->

{{< include ../_rv-table.qmd >}}

```{=html}
<style>
/* In a post the table sits in a callout, which sets smaller type. Here it does not, so the
   type is set smaller by hand. Without this the widest tables run past the page. */
[id^="tbl-rv"] table { font-size: 0.86em; }
</style>
```

Every part of [Favorable Games](../) closes with a table of the random variables that it
introduced, and so do four companion posts. This page gathers the fifteen tables, so that you can
look up a random variable without remembering which part it came from. On its own page each table
has a lab under it, where the same rows move when you press *Play*. If you only want to know what
a letter stands for, look on the page with [every letter](../letters/). And before the tables,
[a lab](#whole-distribution) draws the whole distribution of the eight random variables of Part 1,
at the odds of Part 2: every value with its chance.

**How to read a row.** A *random variable* is a number that chance has not decided yet. Its
*distribution* says which values it can take, and what the chance of each value is. The first
column names the random variable, and under its name writes it as a function of what chance
decides: a toss, or the outcome of a race or a year. The second column writes the distribution
as equations: $P(X = x)$ is the chance that the random variable $X$ takes the value $x$. So
$P(H = 1) = p$ says that a toss is a head with chance $p$. The tables are in letters only: the
numbers of the examples are in the posts.

**One toss has no number.** In most games of the series every toss is the same bet, so one toss
is like another. A letter without a number belongs to any one of them. $H$ is the toss itself, 1
for a head and 0 for a tail. $V$ is its *factor*, the number by which the toss multiplies your
money. $W = \\log V$ is its *log factor*. A number beside the letter says which toss is meant:
$V_3$ is the factor of the third toss. You will see numbers where a formula has to tell the tosses
apart, as $N_n = H_1 + \\cdots + H_n$ does when it counts the heads, and where the bet itself changes
from toss to toss.

**A small $n$ says how many tosses there have been.** $Z_n = V_1 V_2 \\cdots V_n$ is your
*multiple*: what every dollar that you started with has become after $n$ tosses. Your fortune, the
money that you hold, is $S_n = S_0 Z_n$. And $L_n = \\log Z_n = W_1 + \\cdots + W_n$ is your total growth.

- $\\mathbb{E}$ is the **mean**: the average over very many repeats.
- $\\operatorname{Var}$ is the **variance**: the mean of the squared distance from the mean. It is
  in squared units, dollars squared for a variable in dollars.
- $\\operatorname{SD}$ is the **standard deviation**: the square root of the variance, and the
  usual distance from the mean. It is in the units of the variable itself.
- $\\operatorname{binom}(n, h, p) = \\binom{n}{h}\\, p^h (1 - p)^{n-h}$ is the **binomial probability**:
  the chance of exactly $h$ heads in $n$ tosses of a coin that lands heads with chance $p$.
  Several tables use it, also for tails and for the wins of a horse.

**How to read a letter.** A capital letter is a random variable, something that chance has not
decided yet: $S_n$, $\\overline{W}_n$. The same letter written small is a known number, a value
that the variable took or could take: $h$ heads, a slip $y_i$. A Greek letter is a fixed number
that belongs to the game and that no toss changes: $\\mu$, $\\sigma$. A bar over a letter is an
average, and a star marks the Kelly gambler: $S_n^*$.

**How to read a function.** A function lists what varies before a semicolon and what is held
fixed after it. $\\mu(f; p, o)$ is the growth rate of the stake $f$ on a bet that you win with
chance $p$ at the odds $o$: you choose $f$, and the bet gives $p$ and $o$. At even money the odds
are left out, $\\mu(f; p)$, and Kelly's stake is $f^*(p) = p - q$, or $f^*$ for short.
$z_n(h; f, o)$ is what a dollar becomes after $h$ wins in $n$ bets, and $N_n = N(\\vec H) = H_1 +
\\cdots + H_n$ counts the wins in the record $\\vec H$ of the bets. So your multiple is a function
of a function of the record, $Z_n = z_n(N(\\vec H); f, o)$: you decide $f$, the bet gives $p$ and
$o$, and chance decides $\\vec H$. A stake changes the values that $Z_n$ takes, and never the
chances of $N_n$ ([Part 1.3](../../../posts/favorable-games-stake-your-edge/#stake-not-coin)).
Bets with $K$ outcomes $C_1, \\dots, C_K$, with chances $p_i$, odds $o_i$ and stakes $f_i$ that may
change from bet to bet, use the same letters, and an arrow marks a list: $\\vec\\lambda$ is a split,
$\\vec p$ the list of chances. [Part 1.1](../../../posts/favorable-games-wealthy-friend/#general-case)
has them in one box.

## See one random variable whole {#whole-distribution}

A table gives a random variable three numbers: its mean, its variance and its standard deviation.
Three numbers can't show a shape. A fortune that is nearly always small and now and then huge can
have the same mean as one that hardly moves. So this lab draws the whole distribution of the
eight random variables of [Part 1](../../../posts/favorable-games-press-play/), at the odds of
[Part 2](../../../posts/favorable-games-press-play-2/): every value that the random variable can
take, with its chance. Under the picture it lists what a statistician reads off a distribution: the
mean, the median, the mode, the quartiles, the variance, the skewness and more.

The bet is the bet of Part 2. A coin lands heads with chance $p$, and you stake the share $f$ of
your money at the odds $o$. So a head multiplies your money by $1 + (o - 1)f$, and a tail by
$1 - f$. The buttons choose the random variable, the number of tosses $n$, the coin, the odds and
the stake. Every number is worked out from the chances of the tosses, and nothing is simulated.

```{ojs}
//| echo: false
import {distLab} from "../widgets/distlab.js"
```

```{ojs}
//| echo: false
distLab()
```

The lab opens on your multiple $Z_n$ after 100 tosses of the 60% coin at even money, at the best
stake of 20%. Five things to try:

1. **Read the mean and the median.** The mean is ×50.5, and the median is ×7.49. The median is the
   gambler in the middle of [Part 1.1](../../../posts/favorable-games-wealthy-friend/). Only 18
   games in 100 end at the mean or above it. The skewness of 108 and the kurtosis of 110,484 say
   why: a few very lucky games carry the mean, and still fewer carry the variance.
2. **Click $L_n$, the log of your multiple.** The bars stay where they are, because the picture
   drew $Z_n$ on a log scale already. What moves is the mean: from the right of the heap onto the
   median. Both are 2.014. Counted in logs, the game is a bell: the skewness is −0.0408 and the
   kurtosis 2.982, and a bell curve has 0 and 3. That is why the series counts in logs from
   [Part 1.2](../../../posts/favorable-games-growth-rate/) on.
3. **Go back to $Z_n$, and set $n$ to 1,000.** The median is $5.6 \\times 10^8$ and the mean
   $1.1 \\times 10^{17}$. Now one game in a thousand ends at the mean or above it, and after 100
   tosses it was 18 in 100. In a long game the mean says little about your own game.
4. **Set $n$ to 10 and the stake to 100%.** Two values are left. 994 games in 1,000 end with
   nothing, and the other six end at ×1,024. The mean is ×6.192, and no game ends there.
5. **Try a long shot.** Set $p$ to 0.25, the odds to 5 and $n$ to 100. That is the horse of
   [Part 2.4](../../../posts/favorable-games-press-play-2/#what-to-do), which wins one race in
   four. Its edge is 25%, but its best stake is only 6.25%. At a stake of 5% the median is ×2.036.
   At 20%, the best stake of the 60% coin at even money, the median is ×0.13, while the mean is
   ×131.5. The gambler in the middle has lost 87% of their money on a bet with a large edge,
   because the stake is past the brink.
"""


def frozen(slug):
    """The post's markdown after its code has run, and its title."""
    record = REPO / "_freeze/posts" / slug / "index/execute-results/html.json"
    text = json.loads(record.read_text())["result"]["markdown"]
    title = re.search(r'^title: "(.*)"$', text, flags=re.M).group(1)
    return title, text


def split_row(line):
    """The cells of one row of a pipe table. A pipe inside maths does not occur in these tables."""
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def box(slug):
    """The intro, the header, the rows and the caption of a post's table of random variables."""
    title, text = frozen(slug)
    lines = text.split("\n")
    head = next(i for i, ln in enumerate(lines) if ln.startswith("| Random variable,"))
    cap = next(i for i in range(head, len(lines)) if "{#tbl-rv}" in lines[i])
    top = max(i for i in range(head) if lines[i].startswith("## "))
    intro = [ln for ln in lines[top + 1 : head] if ln.strip()]
    rows = [ln for ln in lines[head + 2 : cap] if ln.startswith("|")]
    return {
        "slug": slug,
        "title": title,
        "intro": intro,
        "header": lines[head],
        "rule": lines[head + 1],
        "rows": rows,
        "caption": lines[cap],
    }


def check():
    good = bad = searched = 0

    def holds(what, ok):
        nonlocal good, bad
        good += bool(ok)
        bad += not ok
        if not ok:
            print("FAIL", what)

    for slug, _ in POSTS:
        table = box(slug)
        width = len(split_row(table["header"]))
        holds(f"{slug}: the table has a variance column", "Variance" in table["header"])
        holds(
            f"{slug}: the first column writes each variable as a function, under its name",
            split_row(table["header"])[0].startswith(
                "Random variable, as a function of"
            ),
        )
        holds(
            f"{slug}: the caption holds no example numbers",
            EXAMPLE.search(table["caption"].replace("{#tbl-rv}", "")) is None,
        )
        for row in table["rows"]:
            cells = split_row(row)
            name = cells[0][:40]
            holds(f"{slug}: {name}: {width} cells", len(cells) == width)
            holds(
                f"{slug}: {name}: a symbol, then words",
                re.match(r"^\$[^$]+\$.*[a-z]{3}", cells[0]) is not None,
            )
            holds(
                f"{slug}: {name}: under its name, a function of the outcomes",
                bool(cells[0].partition(" <br> ")[2].strip()),
            )
            maths = "".join(re.findall(r"\$[^$]*\$", cells[1]))
            holds(
                f"{slug}: {name}: an equation for its values and their chances",
                any(sign in maths for sign in ("=", "\\le", "\\ge", "\\approx", "<")),
            )
            for index, cell in enumerate(cells):
                found = EXAMPLE.search(cell if index else cell.replace("\\$1 ", ""))
                holds(
                    f"{slug}: {name}: column {index + 1} holds no example numbers"
                    + (f" ({found.group(0)!r})" if found else ""),
                    found is None,
                )
                searched += 1
    holds(f"every cell was searched for example numbers ({searched})", searched >= 375)
    formulas(holds)
    want = build()
    holds(
        "the page with every table is up to date (run this script with `write`)",
        PAGE.exists() and PAGE.read_text() == want,
    )
    print(
        f"{good}/{good + bad} checks passed, {searched} cells searched for example numbers"
    )
    return bad


def formulas(holds):
    """The formulas that the tables give in letters, tried on several coins and stakes."""
    from fractions import Fraction as Fr
    from itertools import product
    from math import comb, isclose, log

    sys.path.insert(0, str(REPO / "series/favorable-games/python"))
    from favgames.dp import phi

    def moments(values, chances):
        mean = sum(v * c for v, c in zip(values, chances))
        return mean, sum((v - mean) ** 2 * c for v, c in zip(values, chances))

    for p, f in product((0.55, 0.6, 2 / 3, 0.8), (0.05, 0.3, 0.5, 0.9)):
        q, best = 1 - p, 2 * p - 1
        tag = f"p = {p:.3f}, f = {f}"

        def mu(s):
            return p * log(1 + s) + q * log(1 - s)

        # Parts 3 and 4: one toss of the ratio to Kelly.
        one = (f - best) ** 2 / (4 * p * q)
        mean, var = moments([(1 + f) / (1 + best), (1 - f) / (1 - best)], [p, q])
        holds(
            f"{tag}: the ratio's factor has the mean 1 and the variance (f - f*)^2 / 4pq",
            isclose(mean, 1) and isclose(var, one, abs_tol=1e-12),
        )
        holds(
            f"{tag}: Kelly's factors are 2p and 2q",
            isclose(1 + best, 2 * p) and isclose(1 - best, 2 * q),
        )
        # Part 3: the all-in gambler, and a steady stake, after n tosses.
        n = 6
        mean, var = moments([1 / p**n, 0], [p**n, 1 - p**n])
        holds(
            f"{tag}: all in, the ratio has the mean 1 and the variance 1/p^n - 1",
            isclose(mean, 1) and isclose(var, 1 / p**n - 1),
        )
        heads = range(n + 1)
        chances = [comb(n, h) * p**h * q ** (n - h) for h in heads]
        values = [
            ((1 + f) / (1 + best)) ** h * ((1 - f) / (1 - best)) ** (n - h)
            for h in heads
        ]
        mean, var = moments(values, chances)
        holds(
            f"{tag}: a steady stake, variance (1 + the variance of one toss)^n - 1",
            isclose(mean, 1) and isclose(var, (1 + one) ** n - 1, abs_tol=1e-12),
        )
        # Part 4: the all-in-once gambler's final ratio.
        mean, var = moments([1 / p, 0], [p, q])
        holds(
            f"{tag}: all in once, the final ratio has the variance q/p",
            isclose(mean, 1) and isclose(var, q / p),
        )
        # Part 5: the gap's factor and its log.
        mean, var = moments([(1 + best) / (1 + f), (1 - best) / (1 - f)], [p, q])
        holds(
            f"{tag}: the gap's factor has the mean 2p^2/(1+f) + 2q^2/(1-f)",
            isclose(mean, 2 * p * p / (1 + f) + 2 * q * q / (1 - f)),
        )
        steps = [log((1 + best) / (1 + f)), log((1 - best) / (1 - f))]
        mean, var = moments(steps, [p, q])
        holds(
            f"{tag}: the log of the gap grows by the shortfall, variance pq (distance)^2",
            isclose(mean, mu(best) - mu(f))
            and isclose(var, p * q * (steps[0] - steps[1]) ** 2),
        )
        # Part 5: the learner's guess and stake.
        n = 9
        guesses = [(h + 1) / (n + 2) for h in range(n + 1)]
        chances = [comb(n, h) * p**h * q ** (n - h) for h in range(n + 1)]
        mean, var = moments(guesses, chances)
        holds(
            f"{tag}: the guess has the mean (np+1)/(n+2) and the variance npq/(n+2)^2",
            isclose(mean, (n * p + 1) / (n + 2))
            and isclose(var, n * p * q / (n + 2) ** 2),
        )
        mean, var = moments([2 * g - 1 for g in guesses], chances)
        holds(
            f"{tag}: the stake has the mean n(p-q)/(n+2) and the variance 4npq/(n+2)^2",
            isclose(mean, n * (p - q) / (n + 2))
            and isclose(var, 4 * n * p * q / (n + 2) ** 2),
        )
        # Part 5: the splitter's gap.
        h, t = 6, 3
        kelly = (2 * p) ** h * (2 * q) ** t
        splitter = 0.5 * kelly + 0.5 * (2 * q) ** h * (2 * p) ** t
        holds(
            f"{tag}: the splitter's gap is 2 / (1 + (q/p)^(h-t))",
            isclose(kelly / splitter, 2 / (1 + (q / p) ** (h - t))),
        )
        # Part 6: one play of the doubling game, and the plays for one doubling.
        mean, var = moments([1, -1], [p, q])
        holds(
            f"{tag}: a play adds p - q doublings, with the variance 4pq",
            isclose(mean, p - q) and isclose(var, 4 * p * q),
        )
        chance, term = [], p
        for j in range(4000):  # the next term is the last one times 2(2j+1)/(j+2) pq
            chance.append(term)
            term *= 2 * (2 * j + 1) / (j + 2) * p * q
        mean = sum((2 * j + 1) * c for j, c in enumerate(chance))
        var = sum((2 * j + 1 - mean) ** 2 * c for j, c in enumerate(chance))
        holds(
            f"{tag}: one doubling takes 1/(p-q) plays, with the variance 4pq/(p-q)^3",
            isclose(sum(chance), 1, abs_tol=1e-6)
            and isclose(mean, 1 / (p - q), rel_tol=1e-4)
            and isclose(var, 4 * p * q / (p - q) ** 3, rel_tol=1e-3),
        )
        # Part 7: three tosses from half of the goal, and Kelly's money.
        exact = Fr(p).limit_denominator(1000)
        holds(
            f"{tag}: from half of the goal, the best chance in three tosses is p^3 + 3p^2q",
            phi(exact, 3, Fr(1, 2)) == exact**3 + 3 * exact**2 * (1 - exact),
        )
        values = [(1 + best) ** (3 - t) * (1 - best) ** t for t in range(4)]
        mean, var = moments(
            values, [comb(3, t) * q**t * p ** (3 - t) for t in range(4)]
        )
        holds(
            f"{tag}: Kelly's multiple after three tosses has the mean (1 + f*^2)^3"
            " and the variance (1 + 3f*^2)^3 - (1 + f*^2)^6",
            isclose(mean, (1 + best**2) ** 3)
            and isclose(
                var, (1 + 3 * best**2) ** 3 - (1 + best**2) ** 6, abs_tol=1e-12
            ),
        )
        win = p**3 + 3 * p**2 * q
        _, var = moments([2, 0], [win, 1 - win])
        holds(
            f"{tag}: the best money after three tosses, from S_0 = 1, has the variance"
            " 4 p^2 q^2 (p + 3q)(3p + q)",
            isclose(var, 4 * p * p * q * q * (p + 3 * q) * (3 * p + q)),
        )
        # The first column: every random variable as a function of the tosses.
        for h in (0, 1):
            o = 1 + 3 * f  # any odds above 1
            holds(
                f"{tag}, H = {h}: V = (1+f)^H (1-f)^(1-H) = 1 - f + 2fH, and its log is"
                " log(1-f) + H log((1+f)/(1-f))",
                isclose((1 + f) ** h * (1 - f) ** (1 - h), 1 - f + 2 * f * h)
                and isclose(
                    h * log(1 + f) + (1 - h) * log(1 - f),
                    log(1 - f) + h * log((1 + f) / (1 - f)),
                ),
            )
            holds(
                f"{tag}, H = {h}: at odds of o, V = 1 - f + ofH",
                isclose((1 + (o - 1) * f) ** h * (1 - f) ** (1 - h), 1 - f + o * f * h),
            )
            holds(
                f"{tag}, H = {h}: the Brier penalty is (H - g)^2, and the doublings 2H - 1",
                isclose((h - f) ** 2, (1 - f) ** 2 if h else f**2)
                and (2 * h - 1) == (1 if h else -1),
            )
        n = 9
        holds(
            f"{tag}: L_n = n log(1-f) + N_n log((1+f)/(1-f)) has the mean n mu(f; p)",
            isclose(n * log(1 - f) + n * p * log((1 + f) / (1 - f)), n * mu(f)),
        )
        for h in range(n + 1):
            holds(
                f"{tag}, N = {h}: the learner's stake 2G - 1 is (2N - n)/(n + 2)",
                isclose(2 * (h + 1) / (n + 2) - 1, (2 * h - n) / (n + 2)),
            )
        # Part 8.5: the Brier penalty on a toss of the coin, if the model says heads with chance g = f.
        mean, var = moments([(1 - f) ** 2, f**2], [p, q])
        holds(
            f"{tag}: the Brier penalty has the mean pq + (g - p)^2 and the variance pq (1 - 2g)^2",
            isclose(mean, p * q + (f - p) ** 2)
            and isclose(var, p * q * (1 - 2 * f) ** 2),
        )
        # Kelly and Markowitz: the return of one toss.
        mean, var = moments([f, -f], [p, q])
        holds(
            f"{tag}: the return has the mean (p-q)f and the variance 4pq f^2",
            isclose(mean, (p - q) * f) and isclose(var, 4 * p * q * f * f),
        )
    # Where the Cut Hides: the best stake at odds of o.
    for p, o in ((0.55, 2.0), (0.55, 1.91), (0.4, 3.0)):
        grid = [k / 10000 for k in range(1, 9999)]
        top = max(grid, key=lambda s: p * log(1 + (o - 1) * s) + (1 - p) * log(1 - s))
        holds(
            f"p = {p}, o = {o}: the best stake is (po - 1)/(o - 1)",
            abs(top - (p * o - 1) / (o - 1)) < 2e-4,
        )


def sentences(text):
    """Split a paragraph at full stops that are followed by a capital, a dollar or an at sign."""
    return re.split(r"(?<=[.!?])\s+(?=[A-Z$@(])", text)


def localise(text, slug):
    """Cross-references work only inside their own post. Turn them into links to it."""
    url = f"../../../posts/{slug}/"
    # Links to other posts first: the links made below already start at this page.
    text = text.replace("](../", "](../../../posts/")
    text = re.sub(r"(^|[.!?] )@tbl-rv", r"\1The table", text)
    text = text.replace("@tbl-rv", "the table")
    text = re.sub(r"@(tbl-[\w-]+)", rf"[a table of the post]({url}#\1)", text)
    return re.sub(r"@(fig-[\w-]+)", rf"[a figure of the post]({url}#\1)", text)


def build():
    out = [HEAD]
    seen_companion = False
    for index, (slug, kind) in enumerate(POSTS, 1):
        table = box(slug)
        url = f"../../../posts/{slug}/"
        if kind == "Real odds" and not seen_companion:
            seen_companion = True
            out.append("\n# The four posts with real odds\n")
        elif index == 1:
            out.append("\n# The eleven parts\n")
        # A part's own title already begins "Favorable Games, Part N: ".
        label = table["title"].removeprefix("Favorable Games, ")
        out.append(f"\n## {label}\n")
        kept = []
        for paragraph in table["intro"]:
            if paragraph.startswith(("`", ":", "<", "|", "#", *AT_THE_TOP)):
                continue
            keep = [
                s
                for s in sentences(paragraph)
                if not any(re.search(p, s) for p in REPEATED)
            ]
            if keep:
                kept.append(" ".join(keep))
        if kept:
            out.append(localise("\n\n".join(kept), slug) + "\n")
        out.append(localise(table["header"], slug))
        out.append(table["rule"])
        out.extend(localise(row, slug) for row in table["rows"])
        caption = table["caption"].replace("{#tbl-rv}", f"{{#tbl-rv-{index}}}")
        out.append("\n" + localise(caption, slug) + "\n")
        out.append(
            f"[Read the post, and press *Play* on this table]({url}#play-lab){{.fg-more}}\n"
        )
    return "\n".join(out)


if __name__ == "__main__":
    if sys.argv[1:] == ["write"]:
        PAGE.parent.mkdir(parents=True, exist_ok=True)
        PAGE.write_text(build())
        print("wrote", PAGE.relative_to(REPO), len(build().split()), "words")
    else:
        sys.exit(1 if check() else 0)
