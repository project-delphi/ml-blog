"""Every letter of the series on one page, gathered from the boxes of the eleven parts.

    .venv-favorable-games/bin/python series/favorable-games/checks/letters.py          check
    .venv-favorable-games/bin/python series/favorable-games/checks/letters.py write    rebuild the page

The last page of each part has a closed box, `#letters`, with the letters that the part added.
This script reads the eleven boxes from the posts' sources, sorts their rows by letter, and
writes `series/favorable-games/letters/index.qmd`. A row that explains two letters stands there
twice, once under each. It checks that

- every row of a box has a letter that this script can place,
- no two parts have the same row,
- every page of Parts 2 to 11 links to the page once, and
- the page is what this script would write today.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PAGE = REPO / "series/favorable-games/letters/index.qmd"
PARTS_YML = REPO / "series/favorable-games/parts.yml"
LINK = "](../../series/favorable-games/letters/)"
FIRST = "favorable-games-press-play"

GREEK = {
    r"\alpha": "α",
    r"\gamma": "γ",
    r"\delta": "δ",
    r"\varepsilon": "ε",
    r"\theta": "θ",
    r"\kappa": "κ",
    r"\lambda": "λ",
    r"\Lambda": "Λ",
    r"\mu": "μ",
    r"\xi": "ξ",
    r"\pi": "π",
    r"\sigma": "σ",
    r"\tau": "τ",
    r"\phi": "φ",
}
GROUPS = ("small", "capital", "greek", "sign")
TITLES = {
    "small": "Small letters",
    "capital": "Capital letters",
    "greek": "Greek letters",
    "sign": "Signs, and short formulas with a name",
}

HEAD = r"""---
title: "Every Letter of Favorable Games"
subtitle: "The letters of the eleven parts on one page, in the order of the alphabet: what each one stands for, and in which part"
description: "Every letter of the Favorable Games series in one place, in the order of the alphabet. The same letter can stand for different things in different parts, so each row names its part."
author: "Ravi Kalia"
title-block-banner: true
toc: true
---

<!-- Written by series/favorable-games/checks/letters.py. Edit the boxes in the posts, then run it with `write`. -->

```{=html}
<style>
/* One block for each letter: a line above its first row, and none between its rows. */
.letters table { font-size: 0.92em; }
.letters table > tbody > tr > td,
.letters table > thead > tr > th { padding: 0.4rem 0.6rem; vertical-align: top; border-bottom: 0; }
.letters table > tbody > tr:has(> td:first-child:not(:empty)) > td { border-top: 1px solid var(--bs-border-color); }
.letters:not(.signs) table > tbody > tr > td:first-child { font-weight: 700; }
.letters span[id] { scroll-margin-top: 6rem; }
</style>
```

This page has the letters of all eleven parts of [Favorable Games](../). The same letter can
stand for different things in different parts. So find the letter first, and then the row with
the number of your part. If your part has no row, the last row before it still holds.

**How to read a letter.** A capital letter is random: you don't know it until the coin has
landed. The same letter written small is a number that you do know. (There are a few
exceptions: $S_0$, the money at the start, $K$, the number of outcomes, $C_i$, one of the
outcomes, and the letters of Breiman's paper.) A letter without a number belongs to any one toss,
because one toss is like another: $V$ is the factor of a toss. A number says which toss is meant, so
$V_3$ is the factor of the third toss. And a small $n$ says how many tosses there have been: $Z_n$ is
what every dollar has become after $n$ of them. A Greek letter is a fixed number. A bar over a
letter marks an average, and an arrow marks a list. A star marks the best stake, and everything
that belongs to the gambler who makes it. A function shows what goes in before a semicolon, and
what is held fixed after it. So $\mu(f; p)$ is the growth rate of the stake $f$ on a coin with
the chance $p$.

A few closed boxes use a letter of their own, for a few lines. You won't find it here, because
the box says what it means.

For a random variable with its chances, its mean and its spread, look on the page with
[every random variable](../variables/).
"""


def parts():
    """The parts and the slugs of the pages, in the order of the series."""
    return re.findall(
        r"^- part: ([\d.]+)\n(?:  .*\n)*?  slug: ([\w-]+)",
        PARTS_YML.read_text(),
        flags=re.M,
    )


def source(slug):
    return (REPO / "posts" / slug / "index.qmd").read_text()


def box(slug):
    """The rows of a post's box of letters: the cell with the letters, and what they stand for."""
    text = source(slug)
    start = text.index("::: {#letters ")
    lines = text[start : text.index("\n:::\n", start)].split("\n")
    head = next(i for i, ln in enumerate(lines) if ln.startswith("| Letter |"))
    rows = [ln for ln in lines[head + 2 :] if ln.startswith("|")]
    return [
        tuple(c.strip() for c in ln.strip().strip("|").split(" | ", 1)) for ln in rows
    ]


def outside_brackets(symbol):
    """The symbol without what stands in round brackets."""
    before = None
    while before != symbol:
        before, symbol = symbol, re.sub(r"\([^()]*\)", "", symbol)
    return symbol


def place(symbol):
    """Where a symbol belongs: its group, and the letter that it is built on."""
    if re.match(r"1/|\\(frac|log|mathbb|operatorname|sim)\b|P\(", symbol):
        return "sign", ""
    if re.search(r" [-+] ", outside_brackets(symbol)):
        return "sign", ""
    bare = re.sub(r"\\(overline|vec)\b", " ", symbol)
    letter = re.search(r"\\[A-Za-z]+|[A-Za-z]", bare).group(0)
    if letter.startswith("\\"):
        return "greek", GREEK[letter]
    return ("small" if letter.islower() else "capital"), letter


def localise(text, slug):
    """Links and cross-references as they have to be on this page."""
    text = text.replace("](../", "](../../../posts/")
    return text.replace(
        "@tbl-rv", f"[the part's table](../../../posts/{slug}/#random-variables)"
    )


def gather():
    """Every row under every letter that it explains: {(group, letter): [(part, slug, cell, text)]}."""
    found = {}
    for part, slug in parts():
        if not slug.startswith(FIRST):
            continue
        for cell, text in box(slug):
            symbols = re.findall(r"\$([^$]+)\$", cell)
            for key in dict.fromkeys(place(s) for s in symbols):
                found.setdefault(key, []).append((part.split(".")[0], slug, cell, text))
    return found


def ordered(found, group):
    letters = [letter for g, letter in found if g == group]
    if group == "greek":
        return sorted(letters, key=lambda x: (x.lower(), x.isupper()))
    return sorted(letters)


def anchor(group, letter):
    """The id of a letter's first row, in plain ASCII."""
    names = {sign: name.strip("\\") for name, sign in GREEK.items()}
    return f"{group}-{names.get(letter, letter)}"


def build():
    found = gather()
    out = [HEAD]
    for group in GROUPS:
        out.append(f"\n## {TITLES[group]}\n")
        letters = ordered(found, group)
        if group != "sign":
            jump = " ".join(f"[{x}](#{anchor(group, x)})" for x in letters)
            out.append(f"Jump to {jump}\n")
        # The signs have no letter of their own, so their table has no first column.
        plain = group == "sign"
        out.append("::: {.letters .signs}\n" if plain else "::: {.letters}\n")
        out.append(
            ("" if plain else "| ") + "| In the text | Part | What it stands for |"
        )
        out.append(
            ("" if plain else "|:--") + "|:------|:-:|:------------------------|"
        )
        for letter in letters:
            first = f"[{letter}]{{#{anchor(group, letter)}}}" if letter else ""
            for part, slug, cell, text in found[group, letter]:
                number = f"[{part}](../../../posts/{slug}/#letters)"
                line = f"| {localise(cell, slug)} | {number} | {localise(text, slug)} |"
                out.append(line if plain else f"| {first} {line}")
                first = ""
        out.append("\n:::\n")
    return "\n".join(out)


def check():
    good = bad = 0

    def holds(what, ok):
        nonlocal good, bad
        good += bool(ok)
        bad += not ok
        if not ok:
            print("FAIL", what)

    seen = {}
    placed = True
    lab_pages = [slug for _, slug in parts() if slug.startswith(FIRST)]
    holds(f"eleven boxes of letters ({len(lab_pages)})", len(lab_pages) == 11)
    for slug in lab_pages:
        rows = box(slug)
        holds(f"{slug}: at least five rows ({len(rows)})", len(rows) >= 5)
        for row in rows:
            cell, text = row
            symbols = re.findall(r"\$([^$]+)\$", cell)
            holds(f"{slug}: {cell}: a letter, then words", symbols and len(text) > 5)
            for symbol in symbols:
                try:
                    group, letter = place(symbol)
                    holds(f"{slug}: {symbol} has a place", group in GROUPS)
                except (KeyError, AttributeError):
                    placed = False
                    holds(f"{slug}: {symbol} has a place", False)
            holds(f"{slug}: {cell}: not the row of {seen.get(row)}", row not in seen)
            seen[row] = slug
    for part, slug in parts():
        links = source(slug).count(LINK)
        want = 0 if part.startswith("1.") else 1
        holds(
            f"{part} {slug}: {want} link(s) to the page, found {links}", links == want
        )
    # with a symbol that has no place the page can't be built, so there is nothing to compare
    if placed:
        holds(
            "the page with every letter is up to date (run this script with `write`)",
            PAGE.exists() and PAGE.read_text() == build(),
        )
    print(f"{good}/{good + bad} checks passed, {len(seen)} rows in the eleven boxes")
    return bad


if __name__ == "__main__":
    if sys.argv[1:] == ["write"]:
        PAGE.parent.mkdir(parents=True, exist_ok=True)
        PAGE.write_text(build())
        print("wrote", PAGE.relative_to(REPO), len(build().split()), "words")
    else:
        sys.exit(1 if check() else 0)
