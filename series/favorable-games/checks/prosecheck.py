"""Compare the numbers that a post writes by hand with the numbers we compute.

Used by the checks/partN_prose.py scripts from Part 3 on:

    c = Checker("favorable-games-fatou")
    c.prose("After one toss the first <> in the line", 600)   # the sentence and its number
    c.cell("tbl-allin row 3: ratio", (5 / 3) ** 3, "4.630")   # one cell of a table
    c.holds("the block with no tails keeps its area", area == 1000)
    c.finish()

A part that is cut into pages gives every page: Checker("slug-of-3.1", "slug-of-3.2"). The
pages are read as one text, so a number may stand on any of them.

A number passes when it agrees with the computed one to the last digit that the post prints.
Run a script with -v to see every check. Without it only the failures are printed.
"""

import re
import sys
from fractions import Fraction
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
NUMBER = r"([−+-]?(?:\\?\$)?\d+(?:(?:,|\{,\})\d{3})*(?:\.\d+)?(?:\\?%)?)"


def num(printed):
    r"""A number as a post prints it: \$2.09, 38.9%, −0.0845, 1{,}024, 4/3."""
    s = printed.replace("{,}", "").replace(",", "").replace("\\", "").replace("$", "")
    s = s.replace("−", "-").replace("+", "").strip()
    if s.endswith("%"):
        return float(s[:-1]) / 100
    return float(Fraction(s)) if "/" in s else float(s)


def last_digit(printed):
    """One unit in the last digit that is printed: 0.001 for 1.667, 0.01 for 5%, 1 for 300."""
    s = printed.replace("\\", "").strip()
    scale = 0.01 if s.endswith("%") else 1.0
    s = s.rstrip("%")
    return scale * 10.0 ** -(len(s.split(".")[1]) if "." in s else 0)


def agrees(value, printed, about=False):
    """Does the printed number match? One without decimals must be exact unless it says "about"."""
    exact = "/" in printed or "." not in printed
    if exact and not about:
        return abs(value - num(printed)) <= 1e-9 * max(1.0, abs(value))
    return abs(value - num(printed)) <= 0.5000001 * last_digit(printed)


class Checker:
    def __init__(self, *slugs):
        self.posts = [REPO / "posts" / slug / "index.qmd" for slug in slugs]
        self.raw = "\n".join(post.read_text() for post in self.posts)
        self.text = " ".join(self.raw.split())
        self.results = []
        self.verbose = "-v" in sys.argv[1:]

    def holds(self, what, ok):
        self.results.append(bool(ok))
        if self.verbose or not ok:
            print(f"{'ok  ' if ok else 'FAIL'} {what}")

    def prose(self, sentence, *values, about=False):
        """The post has this sentence, and the number at each <> is the computed one."""
        pattern = re.escape(" ".join(sentence.split())).replace("<>", NUMBER)
        found = re.search(pattern, self.text)
        if not found:
            self.holds(f"in the post: {sentence}", False)
            return
        printed = found.groups()
        if len(printed) != len(values):
            self.holds(
                f"{len(printed)} numbers, {len(values)} values: {sentence}", False
            )
            return
        for shown, value in zip(printed, values):
            self.holds(
                f"{sentence}: prints {shown}, computed {value:.8g}",
                agrees(value, shown, about),
            )
        if not values:
            self.holds(f"in the post: {sentence}", True)

    def cell(self, what, value, printed, about=False):
        """One cell of a table, to the digits that it prints."""
        self.holds(
            f"{what}: prints {printed}, computed {value:.8g}",
            agrees(value, printed, about),
        )

    def table(self, label):
        """The cells of a pipe table, without its header, found by its caption's label."""
        lines = self.raw.splitlines()
        end = next(i for i, line in enumerate(lines) if f"{{#{label}}}" in line)
        while not lines[end].startswith("|"):
            end -= 1
        start = end
        while lines[start - 1].startswith("|"):
            start -= 1
        return [
            [c.strip() for c in line.strip("|").split("|")]
            for line in lines[start + 2 : end + 1]
        ]

    def equation(self, cell):
        """A cell such as $1.5/1.2 = 1.250$: what it works out, and what it prints after =."""
        left, right = cell.strip("$").split("=")
        expression = left.replace("\\times", "*").replace("{,}", "")
        if not re.fullmatch(r"[\d\s.+*/()-]+", expression):
            raise ValueError(f"not a sum: {cell}")
        return eval(expression), right.strip()  # noqa: S307 - digits and signs only

    def finish(self):
        print(f"{sum(self.results)}/{len(self.results)} checks passed")
        raise SystemExit(0 if all(self.results) else 1)
