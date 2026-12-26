"""The series' figure theme.

Colours are the light-theme values of the site's ``--w-*`` tokens
(``theme/light.scss``). Figures are rasters on a white card, so they keep these
values in the dark theme too, as the site's other matplotlib figures do.
"""

import matplotlib as mpl
import matplotlib.pyplot as plt

INK = "#1F2430"
MUTED = "#5F6672"
RULE = "#D8DBE2"
PAPER = "#F4F5F7"
# Categorical series c1-c6, in token order.
SERIES = ["#4A3AA7", "#1D6E6E", "#9A5B00", "#A8437A", "#0072B2", "#009E73"]


def setup() -> None:
    """Apply the theme to every figure drawn after this call."""
    mpl.rcParams.update(
        {
            "figure.dpi": 140,
            "savefig.dpi": 140,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "font.size": 9,
            "axes.titlesize": 9,
            "axes.titlelocation": "left",
            "axes.labelcolor": INK,
            "axes.edgecolor": MUTED,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "text.color": INK,
            "legend.frameon": False,
            "axes.prop_cycle": mpl.cycler(color=SERIES),
        }
    )


def colors(labels) -> dict:
    """Map each distinct label, in sorted order, to a series colour."""
    levels = sorted(
        set(labels),
        key=lambda v: (isinstance(v, str), str(v) if isinstance(v, str) else float(v)),
    )
    if len(levels) > len(SERIES):
        raise ValueError(f"{len(levels)} groups, but only {len(SERIES)} series colours")
    return dict(zip(levels, SERIES, strict=False))


def despine(ax) -> None:
    ax.spines[["top", "right"]].set_visible(False)


__all__ = [
    "INK",
    "MUTED",
    "PAPER",
    "RULE",
    "SERIES",
    "colors",
    "despine",
    "plt",
    "setup",
]
