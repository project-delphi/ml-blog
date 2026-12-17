"""Shared matplotlib defaults for the series' static figures.

The palette is the one the other series use (``vencoding.plot``), so frozen figures
look alike across the blog. Figures draw in fixed colours on white, which the site
shows on a white card in both colour schemes (``.claude/rules/theme.md``).

The backend is left alone on purpose: inside a post's Jupyter kernel it is the inline
backend, which is what puts each figure on the page. Forcing Agg here would blank
every figure. Scripts that only save files can set ``MPLBACKEND=Agg`` themselves.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

INK = "#1F2430"
MUTED = "#5F6672"
RULE = "#D8DBE2"
PURPLE = "#4A3AA7"
AMBER = "#9A5B00"
BLUE = "#0072B2"
PINK = "#A8437A"
GREEN = "#2E7D4F"
TEAL = "#1D6E6E"
SERIES = [PURPLE, AMBER, BLUE, PINK, GREEN, TEAL]


def setup() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 140,
            "savefig.dpi": 140,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "font.size": 9,
            "axes.edgecolor": RULE,
            "axes.labelcolor": INK,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.prop_cycle": plt.cycler(color=SERIES),
            "legend.frameon": False,
        }
    )


def save_cover(
    fig, post_dir=".", width: float = 1200 / 140, height: float = 630 / 140
) -> None:
    """Write the post's cover.png at exactly 1200x630 from its own figure.

    No ``bbox_inches="tight"``: it crops the canvas, and the cover must be the full
    1200x630 that the Open Graph card expects. The figure is closed, so it does not
    also appear on the page.
    """
    fig.set_size_inches(width, height)
    fig.savefig(Path(post_dir) / "cover.png", dpi=140, facecolor="white")
    plt.close(fig)
