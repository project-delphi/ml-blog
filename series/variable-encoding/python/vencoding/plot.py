"""Shared plotting defaults and cover writer."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK = "#1F2430"
MUTED = "#5F6672"
RULE = "#D8DBE2"
PURPLE = "#4A3AA7"
AMBER = "#9A5B00"
BLUE = "#0072B2"
PINK = "#A8437A"
GREEN = "#2E7D4F"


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
    fig, post_dir: str | Path, width: float = 8.57, height: float = 4.5
) -> None:
    """Write the post's cover.png at 1200x630 from its own figure."""
    fig.set_size_inches(width, height)
    fig.savefig(
        Path(post_dir) / "cover.png", dpi=140, bbox_inches="tight", facecolor="white"
    )
    plt.close(fig)
