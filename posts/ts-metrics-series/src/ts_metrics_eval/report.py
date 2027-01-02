"""What the pages share: loading a part's results, tables, and the look of figures.

A page imports this module, so it must not pick a Matplotlib backend: Quarto sets
the inline one, and a second choice here would blank every figure.
"""

from __future__ import annotations

from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal

import numpy as np
from IPython.display import Markdown

from . import artifacts

INK, MUTED, RULE = "#1F2430", "#5F6672", "#D8DBE2"
# One colour per role, the same in every figure: the outcome, then the methods.
ACTUAL, FIRST, SECOND, THIRD, FOURTH = INK, "#0072B2", "#D55E00", "#009E73", "#A8437A"
TRAIN, TEST, GAP = "#DCE6F2", "#FBE3D3", "#ECECEC"


def style() -> None:
    """Set the look of every figure on a page."""
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            # Quarto ignores a cell's fig-format; this is what makes figures sharp.
            "figure.dpi": 200,
            "savefig.dpi": 200,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "font.size": 10,
            "text.color": INK,
            "axes.titlesize": 10.5,
            "axes.titlecolor": INK,
            "axes.titlelocation": "left",
            "axes.labelcolor": MUTED,
            "axes.edgecolor": RULE,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.color": RULE,
            "grid.linewidth": 0.6,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "lines.linewidth": 2,
            "lines.solid_capstyle": "round",
            "legend.frameon": False,
        }
    )


def load(name: str) -> dict:
    """Read the saved results of one part."""
    return artifacts.load(name)


def notice(*payloads: dict) -> Markdown:
    """Return a warning when a page shows results from stand-in data, else nothing."""
    names = sorted(
        {name for payload in payloads for name in artifacts.synthetic(payload)}
    )
    if not names:
        return Markdown("")
    text = (
        "The numbers on this page are not results. These data sets could not be "
        "downloaded, and synthetic stand-ins took their place: "
        + ", ".join(names)
        + ". Run `make data` with a network connection, then `make artifacts`."
    )
    return Markdown(f"::: {{.callout-warning}}\n{text}\n:::")


def real(*payloads: dict) -> bool:
    """Whether none of these results was built on a stand-in."""
    return not any(artifacts.synthetic(payload) for payload in payloads)


def num(value: float | None, digits: int = 2) -> str:
    """Format a number with a fixed count of decimals and a true minus sign.

    A tie is rounded away from zero, as JavaScript's ``toFixed`` does it: 60.25
    becomes 60.3 on the page and in a widget alike. Python's own ``round`` would
    give 60.2.
    """
    if value is None or not np.isfinite(value):
        return "undefined" if value is None or np.isnan(value) else "∞"
    rounded = Decimal(float(value)).quantize(
        Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP
    )
    if rounded == 0:
        rounded = abs(rounded)  # no minus sign on a zero
    return f"{rounded:,.{digits}f}".replace("-", "−")


def pct(value: float, digits: int = 0) -> str:
    """Format a share (0.12) as a percentage (12%)."""
    return num(100 * value, digits) + "%"


def table(
    rows: Sequence[Sequence[object]],
    header: Sequence[str],
    align: str | None = None,
    bold: int | Sequence[tuple[int, int]] | None = None,
) -> Markdown:
    """Return a Markdown table. Cells are printed as given: format numbers first.

    Args:
        rows: The body, one sequence per row.
        header: The column headings. Every column needs one.
        align: One letter per column, "l" or "r". Default: text left, rest right.
        bold: Index of a row to print in bold (the reference row), or the
            (row, column) pairs of the cells to print in bold.
    """
    if any(not str(h).strip() for h in header):
        raise ValueError("every column needs a heading")
    align = align or "l" + "r" * (len(header) - 1)
    # Pandoc sets the width of a column from the length of its dashes once a row
    # is longer than a line, so each column gets dashes as long as its longest cell.
    widths = [
        max(len(str(header[j])), *(len(str(row[j])) for row in rows), 3)
        for j in range(len(header))
    ]
    marks = {"l": ":{}", "r": "{}:", "c": ":{}:"}
    lines = [
        "| " + " | ".join(str(h) for h in header) + " |",
        "| "
        + " | ".join(marks[a].format("-" * w) for a, w in zip(align, widths))
        + " |",
    ]
    whole_row = bold if isinstance(bold, int) else None
    marked = set() if bold is None or isinstance(bold, int) else set(map(tuple, bold))
    for i, row in enumerate(rows):
        cells = [str(c) for c in row]
        if i == whole_row:
            cells = [f"**{c}**" for c in cells]
        else:
            cells = [
                f"**{c}**" if (i, j) in marked and c else c for j, c in enumerate(cells)
            ]
        lines.append("| " + " | ".join(cells) + " |")
    return Markdown("\n".join(lines))
