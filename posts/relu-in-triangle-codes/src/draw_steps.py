"""Draw cover.png, which is also the post's Figure 1: from one input to its triangle code.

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
X = np.array([[2, 8]])  # one input, so every matrix but C and H has one row
C = np.array([[2, 10], [1, 8], [6, 5], [2, 0]])  # four centroids, one per row


def steps():
    """The distances Z, the pre-activations -ZH and the code ReLU(-ZH)."""
    Z = np.linalg.norm(X - C, axis=1)[None, :]
    H = np.eye(len(C)) - 1 / len(C)  # the centering matrix
    return Z, -Z @ H, np.maximum(0, -Z @ H)


def draw():
    distances, before, code = (matrix[0] for matrix in steps())
    near = before > 0
    colours = np.where(near, PURPLE, GREY)
    fig, axes = plt.subplots(1, 4, figsize=(7.5, 3.9375), width_ratios=[1.05, 1, 1, 1])

    def dot(ax, x, y, k, transform):
        """The dot of one centroid, with its row number in C."""
        ax.plot(
            x, y, "o", ms=13, color=colours[k], transform=transform, clip_on=False, zorder=2
        )  # fmt: skip
        ax.text(
            x, y, str(k + 1), transform=transform, color="white" if near[k] else INK,
            fontsize=8.5, fontweight="bold", ha="center", va="center_baseline", zorder=3,
        )  # fmt: skip

    plane, x = axes[0], X[0]
    for k, c in enumerate(C):
        plane.plot(*zip(x, c), color=colours[k], lw=1.6, zorder=1)
        dot(plane, *c, k, plane.transData)
    plane.plot(*x, "s", ms=8, color=INK, zorder=3)
    plane.text(
        x[0] + 0.6, x[1] + 0.15, r"$\mathbf{X}$", va="center", color=INK, fontsize=13
    )
    plane.set(
        xlim=(-0.7, 7.5),
        ylim=(-0.9, 11),
        xticks=[],
        yticks=[],
        aspect="equal",
        anchor="W",
    )

    panels = [
        (distances, "Distances", r"$\mathbf{Z}\in\mathbb{R}^{1\times 4}$", "{:g}"),
        (before, "Pre-activations", r"$-\mathbf{Z}\mathbf{H}$", "{:+g}"),
        (
            code,
            "Triangle code",
            r"$\mathbf{F}=\mathrm{ReLU}(-\mathbf{Z}\mathbf{H})$",
            "{:g}",
        ),
    ]
    for ax, (bars, title, formula, fmt) in zip(axes[1:], panels):
        ax.bar(np.arange(4), bars, width=0.62, color=colours, zorder=2)
        ax.axhline(0, color=INK, lw=0.9, zorder=3)
        for k, v in enumerate(bars):
            up = v >= 0
            ax.text(
                k, v + (0.18 if up else -0.18), fmt.format(v).replace("-", "\u2212"),
                ha="center", va="bottom" if up else "top", color=INK if near[k] else MUTED,
            )  # fmt: skip
            dot(ax, k, -0.055, k, ax.get_xaxis_transform())
        ax.set(xticks=[], yticks=[], xlim=(-0.55, 3.55))
    # One scale for the three matrices, so that a bar keeps its height from step to step.
    axes[1].set_ylim(0, 9.4)
    axes[2].set_ylim(-4.7, 4.7)
    axes[3].set_ylim(-4.7, 4.7)
    axes[1].axhline(distances.mean(), color=INK, lw=1, ls="--", zorder=4)
    axes[1].text(
        -0.5, distances.mean() + 0.15, f"mean {distances.mean():g}", color=INK, va="bottom"
    )  # fmt: skip
    fig.subplots_adjust(left=0.02, right=0.985, top=0.83, bottom=0.09, wspace=0.14)
    sizes = (
        r"$\mathbf{X}\in\mathbb{R}^{1\times 2},\ \mathbf{C}\in\mathbb{R}^{4\times 2}$"
    )
    heads = [("Input and centroids", sizes)] + [(t, f) for _, t, f, _ in panels]
    for ax, (title, formula) in zip(axes, heads):
        left = ax.get_subplotspec().get_position(fig).x0
        fig.text(left, 0.925, title, color=INK, fontsize=11, fontweight="bold")
        fig.text(left, 0.862, formula, color=PURPLE, fontsize=12)
    return fig


if __name__ == "__main__":
    distances, before, code = steps()
    assert distances.tolist() == [[2, 1, 5, 8]] and distances.mean() == 4, (
        "the post quotes these distances"
    )
    assert before.tolist() == [[2, 3, -1, -4]] and code.tolist() == [[2, 3, 0, 0]]
    out = Path(__file__).resolve().parent.parent / "cover.png"
    with plt.rc_context(STYLE):
        draw().savefig(out, dpi=320, facecolor="white")
    print(out)
