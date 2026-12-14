"""Shared plotting defaults and cover writer.

The backend is left alone on purpose: inside a post's Jupyter kernel it is
the inline backend, which is what puts each figure on the page. Forcing Agg
here made every ``plt.show()`` in the posts draw nothing. Scripts that only
save files can set ``MPLBACKEND=Agg`` themselves.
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
        }
    )


def save_cover(
    fig, post_dir: str | Path, width: float = 1200 / 140, height: float = 630 / 140
) -> None:
    """Write the post's cover.png at exactly 1200x630 from its own figure.

    No ``bbox_inches="tight"``: it crops the canvas, and the cover must be the
    full 1200x630 that the Open Graph card expects.
    """
    fig.set_size_inches(width, height)
    fig.savefig(Path(post_dir) / "cover.png", dpi=140, facecolor="white")
    plt.close(fig)
