"""The random-variable tables of the series: check them, and gather them on one page.

    .venv-favorable-games/bin/python series/favorable-games/checks/rv_tables.py          check
    .venv-favorable-games/bin/python series/favorable-games/checks/rv_tables.py write    rebuild the page

Every post of the series closes with a table of its random variables, `@tbl-rv`. This script
reads the fourteen tables from the frozen records, where the inline code is already worked out,
so render a post before you run it. It checks that

- every row names a symbol and says in words what it is,
- every row gives its values and their chances as an equation,
- a variance is the square of the standard deviation next to it, and
- `series/favorable-games/variables/index.qmd`, the page with all fourteen tables, is what this
  script would write today.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PAGE = REPO / "series/favorable-games/variables/index.qmd"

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
    ("kelly-many-horses", "Real odds"),
    ("kelly-where-the-cut-hides", "Real odds"),
    ("kelly-overlapping-bets", "Real odds"),
    ("kelly-and-mean-variance", "Real odds"),
]

# Sentences that every box repeats. The page says them once, at the top.
REPEATED = (
    r"^As in Parts? \d",
    r"^Part 1 showed how to describe",
    r"^A distribution says which values",
    r"^The second column writes every distribution",
    r"^As in Part 1, \$P\(X = x\)\$",
    r"^\$P\(X = x\)\$ is the chance that",
    r"^So the (first|second) row",
    r"^@tbl-rv (does that|lists every random variable of this part with)",
)

HEAD = """---
title: "Every Random Variable of Favorable Games"
subtitle: "The fourteen tables of the series on one page: what each random variable is, the equation for its values and their chances, its mean, its variance and its standard deviation"
description: "Every random variable of the Favorable Games series in one place. Each row names the variable, gives an equation for its values and their chances, and lists its mean, variance and standard deviation."
author: "Ravi Kalia"
title-block-banner: true
toc: true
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

Every post of [Favorable Games](../) closes with a table of the random variables that it
introduced. This page gathers the fourteen tables, so that you can look up a letter without
remembering which part it came from. Under each table in its own post there is a lab, where the
same rows move when you press *Play*.

**How to read a row.** A *random variable* is a number that chance has not decided yet. Its
*distribution* says which values it can take, and what the chance of each value is. The second
column writes the distribution as equations: $P(X = x)$ is the chance that the random variable
$X$ takes the value $x$. So $P(H_k = 1) = p$ says that toss $k$ is a head with chance $p$.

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
    head = next(i for i, ln in enumerate(lines) if ln.startswith("| Random variable |"))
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


def number(cell):
    """The last number of a cell, as a fraction: 1.17% is 0.0117. None if the cell has none,
    or if it holds a formula in n next to no number.
    """
    text = re.sub(r"\$[^$]*\$", " ", cell.replace("\\$", "USD "))
    text = re.sub(r"\\([.,])", r"\1", text)  # the frozen record escapes a printed dot
    text = text.split("<br>")[-1]
    text = text.replace(
        "the 60% coin", "our coin"
    )  # the name of the coin, not a number
    found = re.findall(r"(?<![\w.])(\d[\d,]*\.?\d*)\s*(%?)", text)
    if len(found) != 1:
        return None
    digits, percent = found[0]
    value = float(digits.replace(",", ""))
    if "." in digits:
        places = len(digits.split(".")[1])
    else:  # "about 228,000" is rounded to the thousand
        whole = digits.replace(",", "")
        places = -(len(whole) - len(whole.rstrip("0"))) if len(whole) > 3 else 0
    scale = 0.01 if percent else 1.0
    return value * scale, 0.5 * 10**-places * scale


def check():
    good = bad = squares = 0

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
        for row in table["rows"]:
            cells = split_row(row)
            name = cells[0][:40]
            holds(f"{slug}: {name}: {width} cells", len(cells) == width)
            holds(
                f"{slug}: {name}: a symbol, then words",
                re.match(r"^\$[^$]+\$.*[a-z]{3}", cells[0]) is not None,
            )
            maths = "".join(re.findall(r"\$[^$]*\$", cells[1]))
            holds(
                f"{slug}: {name}: an equation for its values and their chances",
                any(sign in maths for sign in ("=", "\\le", "\\ge", "\\approx", "<")),
            )
            if width == 5 and "after" not in cells[3] + cells[4]:
                var, sd = number(cells[3]), number(cells[4])
                if var and sd:
                    squares += 1
                    low = max(sd[0] - sd[1], 0) ** 2
                    high = (sd[0] + sd[1]) ** 2
                    holds(
                        f"{slug}: {name}: the variance {var[0]:g} is the square of the SD {sd[0]:g}",
                        low - var[1] <= var[0] <= high + var[1],
                    )
    holds(
        f"a variance was compared with its SD in many rows ({squares})", squares >= 30
    )
    formulas(holds)
    want = build()
    holds(
        "the page with every table is up to date (run this script with `write`)",
        PAGE.exists() and PAGE.read_text() == want,
    )
    print(
        f"{good}/{good + bad} checks passed, {squares} variances compared with their SD"
    )
    return bad


def formulas(holds):
    """The formulas that the tables give in letters, tried on several coins and stakes."""
    from fractions import Fraction as Fr
    from itertools import product
    from math import comb, isclose, log, sqrt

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
        values = [500 * (1 + best) ** (3 - t) * (1 - best) ** t for t in range(4)]
        mean, _ = moments(values, [comb(3, t) * q**t * p ** (3 - t) for t in range(4)])
        holds(
            f"{tag}: Kelly's money after three tosses has the mean 500 (1 + (p-q)^2)^3",
            isclose(mean, 500 * (1 + (p - q) ** 2) ** 3),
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
    holds(
        "the 60% coin: 1/(4pq) is 1.042 and its root 1.021",
        isclose(1 / 0.96, 1.042, abs_tol=5e-4)
        and isclose(sqrt(1 / 0.96), 1.021, abs_tol=5e-4),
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
            out.append("\n# The ten parts\n")
        # A part's own title already begins "Favorable Games, Part N: ".
        label = table["title"].removeprefix("Favorable Games, ")
        out.append(f"\n## {label}\n")
        kept = []
        for paragraph in table["intro"]:
            if paragraph.startswith(("`", ":", "<", "|", "#")):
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
