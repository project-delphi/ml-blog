"""Formatting numbers for inline ``{python}`` expressions and tables.

Every function returns a plain ``str``. A NumPy scalar left in an inline
expression renders as ``np.float64(...)``, and a numeric string handed to
``to_markdown`` is re-parsed and re-rounded unless ``disable_numparse`` is set.
"""

import pandas as pd
from IPython.display import Markdown


def num(x, digits: int = 2) -> str:
    return f"{float(x):.{digits}f}"


def pct(x, digits: int = 0) -> str:
    return f"{100 * float(x):.{digits}f}%"


def pval(p) -> str:
    """``p = 0.03``, or ``p < 0.001`` below a thousandth."""
    p = float(p)
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def span(values, digits: int = 2) -> str:
    """``lo–hi`` over several seeds, or one value when they agree to ``digits``."""
    lo, hi = num(min(values), digits), num(max(values), digits)
    return lo if lo == hi else f"{lo}–{hi}"


def md_table(df: pd.DataFrame, index: bool = True) -> Markdown:
    """A Markdown table that prints strings exactly as given."""
    return Markdown(df.to_markdown(index=index, disable_numparse=True))
