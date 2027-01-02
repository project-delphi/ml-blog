"""What the pages share: the look of the figures, averages over seeds, and tables."""

from __future__ import annotations

from collections.abc import Sequence

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Markdown
from matplotlib.axes import Axes
from matplotlib.axis import Axis
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

from . import artifacts

INK, MUTED, RULE = "#1F2430", "#5F6672", "#D8DBE2"
# One colour per meaning, the same in every figure and in the widget.
SIGNAL, NOISE, OTHER, HOLD = "#0072B2", "#9A5B00", "#A8437A", "#009E73"


def style() -> None:
    """Set the look of every figure on a page."""
    plt.rcParams.update(
        {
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


def over_seeds(frame: pd.DataFrame, value: str, by: str = "p") -> pd.DataFrame:
    """Mean, median, lowest and highest value over the seeds, at every size."""
    return frame.groupby(by)[value].agg(["mean", "median", "min", "max"])


def confidence_and_accuracy(
    dataset: str, family: str, path: str = "signal"
) -> dict[int, tuple[float, float]]:
    """The probability a model gives to its answer, and how often that answer is right.

    By number of columns, for test pictures: averages of the bins of the reliability curve.
    """
    keep = {"order": "variance", "labels": "real", "split": "test", "kind": "gaussian"}
    curves = artifacts.load(dataset, "curves", family=family, path=path, **keep)
    out = {}
    for curve in curves.itertuples():
        share = curve.count / curve.count.sum()
        out[curve.p] = (float(share @ curve.forecast), float(share @ curve.outcome))
    return out


def line(
    ax: Axes,
    frame: pd.DataFrame,
    value: str,
    color: str,
    middle: str = "mean",
    **style: object,
) -> pd.Series:
    """Draw the mean over the seeds, on a band from the lowest seed to the highest.

    ``middle="median"`` is for values that a single seed can throw off.
    """
    table = over_seeds(frame, value)
    ax.fill_between(
        table.index, table["min"], table["max"], color=color, alpha=0.15, lw=0
    )
    ax.plot(table.index, table[middle], color=color, **style)
    return table[middle]


def reference(
    ax: Axes, x: Sequence[float], y: Sequence[float], **style: object
) -> None:
    """Draw a dashed line that is known rather than measured."""
    ax.plot(x, y, **{"color": MUTED, "lw": 1.5, "ls": (0, (5, 3)), **style})


def plain_log(axis: Axis, ticks: Sequence[int]) -> None:
    """Put plain numbers on a logarithmic axis, 1,000 rather than a power of ten."""
    axis.set_major_locator(FixedLocator(ticks))
    axis.set_minor_locator(NullLocator())
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))


def features_axis(ax: Axes, ticks: Sequence[int], label: str = "features p") -> None:
    """A logarithmic axis for the number of features."""
    ax.set_xscale("log")
    plain_log(ax.xaxis, ticks)
    ax.set_xlabel(label)


def name(ax: Axes, x: float, y: float, text: str, **style: object) -> None:
    """Write the name of a line next to it, in ink."""
    ax.annotate(
        text,
        (x, y),
        **{
            "xytext": (6, 0),
            "textcoords": "offset points",
            "va": "center",
            "color": INK,
            "fontsize": 9,
            "annotation_clip": False,
            **style,
        },
    )


def names(
    ax: Axes,
    x: float,
    ends: dict[str, float],
    gap: float = 0.065,
    colors: dict[str, str] | None = None,
) -> None:
    """Name several lines at their right ends, pushed apart where the names would collide.

    ``gap`` is the smallest distance between two names, as a share of the axis. Set the limits
    of the axis before calling this. ``colors`` puts a sample of each line before its name, so
    that a reader can find the line again in the other panels.
    """
    to_share = ax.transData + ax.transAxes.inverted()
    order = sorted(ends, key=ends.get)
    heights = [to_share.transform((x, ends[text]))[1] for text in order]
    for _ in range(100):
        for i in range(len(heights) - 1):
            push = (gap - heights[i + 1] + heights[i]) / 2
            if push > 0:
                heights[i], heights[i + 1] = heights[i] - push, heights[i + 1] + push
    place = {"xycoords": ax.get_xaxis_transform()}
    for text, height in zip(order, heights, strict=True):
        if colors:
            name(ax, x, height, "\N{BLACK RECTANGLE}", color=colors[text], **place)
        name(ax, x, height, text, xytext=(18 if colors else 6, 0), **place)


def size(p: int) -> str:
    """A heading for the column of a table that holds one number of features."""
    return f"$p={p:,}$".replace(",", "{,}")


def table(frame: pd.DataFrame, numbers: bool = False) -> Markdown:
    """A data frame as a Markdown table, with its text left alone.

    With ``numbers``, every column but the first is set flush right.
    """
    align = ["left", *["right" if numbers else "left"] * (frame.shape[1] - 1)]
    return Markdown(
        frame.to_markdown(index=False, disable_numparse=True, colalign=align)
    )


def notice(*datasets: str) -> Markdown:
    """A warning when the page shows a smoke run or results that the code has outgrown."""
    states = artifacts.state(list(datasets))
    wrong = [
        f"{name}: {state}" for name, state in states.items() if state != "full run"
    ]
    if not wrong:
        return Markdown("")
    text = "These numbers are not results. " + "; ".join(wrong) + "."
    return Markdown(f"::: {{.callout-warning}}\n{text}\n:::")


def rounded(value: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals and a true minus sign."""
    if not np.isfinite(value):
        return "∞" if value > 0 else "none"
    value = round(float(value), digits) + 0.0  # turns −0.0 into 0.0
    return f"{value:,.{digits}f}".replace("-", "−")
