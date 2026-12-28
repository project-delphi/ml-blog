"""Draw cover.png, which is also the post's Figure 1: from an input vector to its triangle code.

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
X = np.array([2, 8])  # the input
C = np.array([[2, 10], [1, 8], [6, 5], [2, 0]])  # four centroids, one per row


def steps():
    """The vector of distances, the pre-activations and the code."""
    z = np.linalg.norm(X - C, axis=1)
    a = z.mean() - z
    return z, a, np.maximum(0, a)


def draw():
    z, a, code = steps()
    near = a > 0
    colours = np.where(near, PURPLE, GREY)
    names = [rf"$\mathbf{{c}}_{k}$" for k in range(1, 5)]
    fig, axes = plt.subplots(1, 4, figsize=(7.5, 3.9375), width_ratios=[1.05, 1, 1, 1])

    plane = axes[0]
    for c, name, colour, dist, on in zip(C, names, colours, z, near):
        plane.plot(*zip(X, c), color=colour, lw=1.6, zorder=1)
        plane.plot(*c, "o", ms=9, color=colour, zorder=2)
        side = -1 if c[0] < X[0] else 1  # the label goes on the side away from x
        plane.text(
            c[0] + 0.55 * side, c[1], name, color=INK, fontsize=12,
            va="center", ha="left" if side > 0 else "right",
        )  # fmt: skip
    plane.plot(*X, "s", ms=8, color=INK, zorder=3)
    plane.text(
        X[0] + 0.6, X[1] + 0.15, r"$\mathbf{x}$", va="center", color=INK, fontsize=13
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
        (z, "Distances", r"$z_k=\Vert\mathbf{x}-\mathbf{c}_k\Vert$", "{:g}"),
        (a, "Pre-activations", r"$\mathbf{a}=\bar{z}\,\mathbf{1}-\mathbf{z}$", "{:+g}"),
        (
            code,
            "Triangle code",
            r"$\mathbf{f}(\mathbf{x})=\mathrm{ReLU}(\mathbf{a})$",
            "{:g}",
        ),
    ]
    at = np.arange(4)
    for ax, (bars, title, formula, fmt) in zip(axes[1:], panels):
        ax.bar(at, bars, width=0.62, color=colours, zorder=2)
        ax.axhline(0, color=INK, lw=0.9, zorder=3)
        for i, v in enumerate(bars):
            up = v >= 0
            ax.text(
                i, v + (0.18 if up else -0.18), fmt.format(v).replace("-", "\u2212"),
                ha="center", va="bottom" if up else "top", color=INK if near[i] else MUTED,
            )  # fmt: skip
        ax.set_xticks(at, names, color=INK, fontsize=12)
        ax.set_yticks([])
        ax.tick_params(length=0, pad=3)
        ax.set_xlim(-0.55, 3.55)
    # One scale for the three vectors, so that a bar keeps its height from step to step.
    axes[1].set_ylim(0, 9.4)
    axes[2].set_ylim(-4.7, 4.7)
    axes[3].set_ylim(-4.7, 4.7)
    axes[1].axhline(z.mean(), color=INK, lw=1, ls="--", zorder=4)
    axes[1].text(
        -0.5, z.mean() + 0.15, rf"$\bar{{z}}={z.mean():g}$", color=INK, va="bottom"
    )
    fig.subplots_adjust(left=0.02, right=0.985, top=0.83, bottom=0.09, wspace=0.14)
    heads = [("Input and centroids", r"$\mathbf{x},\,\mathbf{c}_k\in\mathbb{R}^d$")] + [
        (t, f) for _, t, f, _ in panels
    ]
    for ax, (title, formula) in zip(axes, heads):
        left = ax.get_subplotspec().get_position(fig).x0
        fig.text(left, 0.925, title, color=INK, fontsize=11, fontweight="bold")
        fig.text(left, 0.862, formula, color=PURPLE, fontsize=12)
    return fig


if __name__ == "__main__":
    z, a, code = steps()
    assert z.tolist() == [2, 1, 5, 8] and z.mean() == 4, (
        "the post quotes these distances"
    )
    assert a.tolist() == [2, 3, -1, -4] and code.tolist() == [2, 3, 0, 0]
    out = Path(__file__).resolve().parent.parent / "cover.png"
    with plt.rc_context(STYLE):
        draw().savefig(out, dpi=320, facecolor="white")
    print(out)
