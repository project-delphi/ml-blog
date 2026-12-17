"""Small helpers for putting numbers into prose and tables.

Tables are emitted as Markdown (``output: asis``), never as HTML DataFrames: an HTML
table output makes Quarto inject require.js, which throws in the browser console.
Numbers are converted to plain Python floats before formatting, because a NumPy
scalar renders as ``np.float64(...)`` in an inline expression.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import pandas as pd


def md_table(
    df: pd.DataFrame, floatfmt: str | Sequence[str] = ".3f", index: bool = False
) -> str:
    """A pipe table of numbers, each formatted with ``floatfmt``.

    Number parsing stays on, since ``floatfmt`` applies only to values tabulate parses
    as numbers. It also re-parses strings that look like numbers ("1.20" prints as
    "1.200"), so a table of pre-formatted strings goes through ``md_table_text``.
    """
    return df.to_markdown(index=index, floatfmt=floatfmt, disable_numparse=False)


def md_table_text(df: pd.DataFrame, index: bool = False) -> str:
    """A pipe table of already-formatted strings, printed verbatim."""
    return df.to_markdown(index=index, disable_numparse=True)


def f(x: float, digits: int = 3) -> str:
    """Fixed-point text for an inline number."""
    return f"{float(x):.{digits}f}"


def pct(x: float, digits: int = 1) -> str:
    return f"{100 * float(x):.{digits}f}%"


def sig(x: float, digits: int = 3) -> str:
    """Significant-figure text, without scientific notation for ordinary sizes."""
    x = float(x)
    if x == 0 or not math.isfinite(x):
        return str(x)
    mag = math.floor(math.log10(abs(x)))
    return f"{x:.{max(digits - 1 - mag, 0)}f}"


def comma(n: float) -> str:
    return f"{int(round(float(n))):,}"
