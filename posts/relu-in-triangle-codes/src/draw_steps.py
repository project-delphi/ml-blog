"""Draw cover.png, which is also the post's Figure 1: a triangle code in three steps.

    .venv-replearn/bin/python posts/relu-in-triangle-codes/src/draw_steps.py

2400 x 1260 pixels, twice the usual cover, so that the labels stay sharp at page width.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

plt.switch_backend("agg")  # the macOS window backend rounds the figure's size

INK, MUTED, RULE, PURPLE, GREY = "#1F2430", "#5F6672", "#C9CDD4", "#4A3AA7", "#A9AEB8"
STYLE = {
    "font.size": 10,
    "mathtext.fontset": "stix",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.spines.bottom": False,
}
SHOPS = np.array([0, 3, 6, 9])  # km along the road
YOU = 2


def steps():
    """Distances, how much nearer than average, and the code."""
    z = np.abs(YOU - SHOPS)
    a = z.mean() - z
    return z, a, np.maximum(0, a)


def draw():
    z, a, code = steps()
    near = a > 0
    colours = np.where(near, PURPLE, GREY)
    fig, axes = plt.subplots(1, 3, figsize=(7.5, 3.9375))
    panels = [
        (z, "Distance", r"$z_k$", "{:g}"),
        (a, "Nearer than average by", r"$\bar{z}-z_k$", "{:+g}"),
        (code, "After ReLU: the code", r"$\mathrm{ReLU}(\bar{z}-z_k)$", "{:g}"),
    ]
    at = np.arange(len(SHOPS))
    for ax, (bars, title, formula, fmt) in zip(axes, panels):
        ax.bar(at, bars, width=0.62, color=colours, zorder=2)
        ax.axhline(0, color=INK, lw=0.9, zorder=3)
        for i, v in enumerate(bars):
            up = v >= 0
            ax.text(
                i, v + (0.18 if up else -0.18), fmt.format(v).replace("-", "\u2212"),
                ha="center", va="bottom" if up else "top", color=INK if near[i] else MUTED,
            )  # fmt: skip
        ax.set_xticks(at, [f"{s} km" for s in SHOPS], color=INK)
        ax.set_yticks([])
        ax.tick_params(length=0, pad=3)
        ax.set_xlabel("shop at", color=MUTED, labelpad=2)
        ax.set_xlim(-0.55, len(SHOPS) - 0.45)
        ax.set_title(
            title, color=INK, fontsize=11, fontweight="bold", loc="left", pad=24
        )
        ax.text(0, 1.035, formula, transform=ax.transAxes, color=PURPLE, fontsize=12)
    # One scale for all three panels, so that a bar keeps its height from step to step.
    axes[0].set_ylim(0, 8.4)
    axes[1].set_ylim(-4.2, 4.2)
    axes[2].set_ylim(-4.2, 4.2)
    axes[0].axhline(z.mean(), color=INK, lw=1, ls="--", zorder=4)
    axes[0].text(-0.5, z.mean() + 0.15, f"average {z.mean():g}", color=INK, va="bottom")
    fig.subplots_adjust(left=0.025, right=0.985, top=0.83, bottom=0.115, wspace=0.12)
    return fig


if __name__ == "__main__":
    z, a, code = steps()
    assert z.tolist() == [2, 1, 4, 7] and z.mean() == 3.5, (
        "the post quotes these distances"
    )
    assert a.tolist() == [1.5, 2.5, -0.5, -3.5] and code.tolist() == [1.5, 2.5, 0, 0]
    out = Path(__file__).resolve().parent.parent / "cover.png"
    with plt.rc_context(STYLE):
        draw().savefig(out, dpi=320, facecolor="white")
    print(out)
