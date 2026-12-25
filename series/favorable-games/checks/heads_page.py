"""The Python block of the page "Count the Heads", run as the page prints it.

    .venv-favorable-games/bin/python series/favorable-games/checks/heads_page.py

It takes the block out of the page, runs it, and checks three things: that each `print` gives
the number in its comment, that `learner_lead` agrees with exact arithmetic in fractions, and
that no count of heads in a long game makes it fail.
"""

from __future__ import annotations

import contextlib
import io
import re
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

PAGE = Path(__file__).resolve().parents[1] / "count-the-heads" / "index.qmd"

checks = 0
fails = 0


def ok(cond: bool, msg: str) -> None:
    global checks, fails
    checks += 1
    if not cond:
        fails += 1
        print("FAIL " + msg)


def exact(n: int, h: int, g: Fraction) -> Fraction:
    """The learner's money over the money of Kelly's full stake, in fractions."""
    return 1 / ((n + 1) * comb(n, h) * g**h * (1 - g) ** (n - h))


def main() -> int:
    text = PAGE.read_text()
    blocks = re.findall(r"^```python\n(.*?)^```", text, flags=re.M | re.S)
    ok(len(blocks) == 1, f"the page has one Python block ({len(blocks)})")
    if not blocks:
        return 1
    block = blocks[0]
    space: dict = {}
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(block, str(PAGE), "exec"), space)  # noqa: S102  the page's own block
    printed = out.getvalue().split()
    said = re.findall(r"^print\(.*\)\s+# (\S+)$", block, flags=re.M)
    ok(
        len(said) == 3 and printed == said,
        f"each print gives the number in its comment: {printed} against {said}",
    )

    lead = space["learner_lead"]
    for g in (Fraction(11, 20), Fraction(3, 5), Fraction(7, 10)):
        for n in (1, 2, 6, 20, 100, 400, 1000):
            for h in sorted({0, 1, n // 4, n // 2, round(n * g), n - 1, n}):
                want = exact(n, h, g)
                if want > 10**300:
                    continue  # beyond the cap of the block
                got = lead(n, h, float(g))
                ok(
                    abs(got / float(want) - 1) < 1e-9,
                    f"learner_lead({n}, {h}, {float(g)}) = {got}, and exactly {float(want)}",
                )
    # the numbers of the page's text and of its exercise
    for (n, h, g), shown in {
        (6, 0, 0.6): "34.9",
        (100, 52, 0.6): "0.46",
        (100, 44, 0.6): "22.3",
        (400, 196, 0.55): "1.13",
        (400, 186, 0.55): "20.6",
        (400, 187, 0.55): "14.7",
    }.items():
        digits = len(shown.split(".")[1])
        ok(
            f"{lead(n, h, g):.{digits}f}" == shown,
            f"learner_lead({n}, {h}, {g}) prints as {shown} ({lead(n, h, g)})",
        )
    # no count of heads breaks it, however long the game
    fine = True
    for n in (1000, 5000, 100_000):
        for h in (0, 1, n // 10, n // 2, n - 1, n):
            try:
                value = lead(n, h, 0.6)
            except (ArithmeticError, ValueError):
                fine = False
                continue
            if not value > 0:
                fine = False
    ok(
        fine,
        "learner_lead gives a positive number for every count of heads, up to 100,000 tosses",
    )
    ok(
        lead(1000, 150, 0.6) > 20 and lead(1100, 660, 0.6) < 1,
        "far counts and long games give an answer: stop at 150 heads in 1,000, play on at 660 in 1,100",
    )

    print(f"{checks - fails}/{checks} checks passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
