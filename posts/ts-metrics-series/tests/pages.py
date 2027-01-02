"""Read a page the way the render does: run its cells, fill in its inline values.

A page of the series types no result by hand in its body: every number there is an
inline ``{python}`` value or a table built from the saved results. Its description,
the text under its cover and its Takeaway are typed, because the site reads them
where no code runs. ``read`` returns both kinds, so that a test can hold the typed
numbers against the computed ones.

To print what a page computes, from the series folder and with its own interpreter:

    ../../.venv-ts-metrics/bin/python -P tests/pages.py part-10-stress-tests.qmd
"""

from __future__ import annotations

import ast
import contextlib
import io
import os
import re
import sys
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CELL = re.compile(r"^```\{python\}\n(.*?)^```[ \t]*$", re.S | re.M)
INLINE = re.compile(r"`\{python\} (.+?)`")
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
# 1,234.5 or 0.05 or 80%, with a true minus sign or a hyphen in front of it.
NUMBER = re.compile(r"(?<![\w.,])[−-]?\d[\d,]*(?:\.\d+)?%?")


@dataclass
class Page:
    """One page, with its code run.

    Attributes:
        path: The ``.qmd`` file.
        front: Its front matter, as text.
        body: Its text with every cell replaced by what the cell returns and every
            inline value filled in, as a reader sees it.
        values: Each inline expression with its value, in the order of the page.
        tables: What each cell returned, as text.
    """

    path: Path
    front: str
    body: str
    values: list[tuple[str, str]] = field(default_factory=list)
    tables: list[str] = field(default_factory=list)

    def meta(self, key: str) -> str:
        """One quoted line of the front matter, such as the description."""
        found = re.search(rf'^{key}: "(.*)"$', self.front, re.M)
        return found.group(1) if found else ""

    def section(self, heading: str) -> str:
        """The text under one ``##`` heading, up to the next heading or shortcode."""
        found = re.search(
            rf"^## {re.escape(heading)}\n(.*?)(?=^## |^\{{\{{< meta|\Z)",
            self.body,
            re.S | re.M,
        )
        return found.group(1).strip() if found else ""

    def alt(self) -> str:
        """The description of the cover, for a reader who cannot see it."""
        found = re.search(r'\{fig-alt="(.*?)"\}', self.body, re.S)
        return found.group(1) if found else ""

    def without(self, *parts: str) -> str:
        """The body with some pieces of it taken out."""
        text = self.body
        for part in parts:
            if part:
                text = text.replace(part, " ")
        return text


def _shown(value: object) -> str:
    if value is None:
        return ""
    return str(getattr(value, "data", value))


def _run_cell(source: str, names: dict) -> str:
    """Run one cell and return what the render shows for it.

    That is what the cell prints, then the value of its last line if that line is
    an expression: a table, for most cells of the series.
    """
    tree = ast.parse(source)
    last = tree.body[-1] if tree.body else None
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        if isinstance(last, ast.Expr):
            rest = ast.Module(body=tree.body[:-1], type_ignores=[])
            exec(compile(rest, "<cell>", "exec"), names)
            value = eval(compile(ast.Expression(last.value), "<cell>", "eval"), names)
        else:
            exec(compile(tree, "<cell>", "exec"), names)
            value = None
    return printed.getvalue() + _shown(value)


def read(path: Path | str) -> Page:
    """Run the cells of a page in order and fill in its inline values."""
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    text = path.read_text(encoding="utf-8")
    front = FRONT.match(text)
    page = Page(path, front.group(1) if front else "", "")
    rest = text[front.end() :] if front else text
    names: dict = {"__name__": "__page__"}
    out, at = [], 0

    def fill(piece: str) -> str:
        def value(found: re.Match) -> str:
            shown = _shown(eval(found.group(1), names))
            page.values.append((found.group(1), shown))
            return shown

        return INLINE.sub(value, piece)

    with (
        open(os.devnull, "w") as quiet,
        contextlib.chdir(path.parent),
        contextlib.redirect_stderr(quiet),
    ):
        for cell in CELL.finditer(rest):
            out.append(fill(rest[at : cell.start()]))
            shown = _run_cell(cell.group(1), names)
            page.tables.append(shown)
            out.append(shown)
            at = cell.end()
        out.append(fill(rest[at:]))
    page.body = "".join(out)
    return page


def numbers(text: str) -> list[str]:
    """Every number written in a text, as written: ``1,234``, ``0.05``, ``80%``."""
    return [found.group(0).rstrip(",") for found in NUMBER.finditer(text)]


def _parts(token: str) -> tuple[Decimal, int, bool]:
    percent = token.endswith("%")
    digits = token.rstrip("%").replace(",", "").replace("−", "-")
    decimals = len(digits.split(".")[1]) if "." in digits else 0
    # The size only: "272 too low" is typed for a computed −272.
    return Decimal(digits).copy_abs(), decimals, percent


def agrees(typed: str, computed: str) -> bool:
    """Whether a typed number is a computed one, perhaps with fewer decimals.

    "95%" agrees with "95.4%", and "0.19" with "0.187". A percentage never agrees
    with a bare number. A computed number that ends in a 5 one decimal further on
    is not taken: it was rounded once already, and a second rounding of a tie can
    land on the wrong side.
    """
    a, a_decimals, a_percent = _parts(typed)
    b, b_decimals, b_percent = _parts(computed)
    if a_percent != b_percent or b_decimals < a_decimals:
        return False
    if b_decimals == a_decimals:
        return a == b
    step = Decimal(1).scaleb(-a_decimals)
    if (b - b.quantize(step, rounding=ROUND_HALF_UP)).copy_abs() == step / 2:
        return False
    return b.quantize(step, rounding=ROUND_HALF_UP) == a


def unmatched(typed: str, computed: str, allowed: tuple[str, ...] = ()) -> list[str]:
    """The numbers of one text that no number of another agrees with."""
    have = numbers(computed)
    return [
        token
        for token in numbers(typed)
        if token not in allowed and not any(agrees(token, other) for other in have)
    ]


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "src"))
    for name in sys.argv[1:]:
        page = read(name)
        print(f"== {page.path.name}")
        for expression, shown in page.values:
            print(f"  {shown!r:>28}  {expression}")
