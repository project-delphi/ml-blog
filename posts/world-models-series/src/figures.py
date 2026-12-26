"""Regenerate the synthetic experiment figures used by the World Models lessons."""

from pathlib import Path

import matplotlib as mpl
import numpy as np

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

OUT = Path(__file__).resolve().parents[1]
ink, green, red, pale, bg = "#192e44", "#007d78", "#d25430", "#d6e1df", "#f8f7f1"
plt.rcParams.update(
    {
        "font.size": 16,
        "text.color": ink,
        "axes.labelcolor": ink,
        "axes.edgecolor": pale,
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "lines.linewidth": 4,
        "axes.facecolor": bg,
        "figure.facecolor": bg,
    }
)


def figure():
    fig, ax = plt.subplots(figsize=(10, 5.25))
    fig.subplots_adjust(left=0.11, bottom=0.2, top=0.9, right=0.95)
    ax.grid(axis="y", color=pale)
    ax.set_axisbelow(True)
    return fig, ax


def save(fig, name):
    fig.savefig(OUT / (name + ".png"), dpi=120)
    plt.close(fig)


def rooms():
    for name in ["routes", "moves", "memory"]:
        fig, axes = plt.subplots(1, 2, figsize=(10, 5.25))
        fig.subplots_adjust(left=0.035, right=0.965, top=0.85, bottom=0.10, wspace=0.09)
        for i, ax in enumerate(axes):
            door = [2, 5][i]
            label = {
                "moves": ["Predicted", "Observed"],
                "routes": ["Row 2", "Row 5"],
                "memory": ["Remember 0 · up", "Remember 1 · down"],
            }[name][i]
            colour = [green, red][i]
            ax.set_title(label, color=colour, weight="bold", pad=16, fontsize=19)
            ax.set(xlim=(0.38, 8.62), ylim=(6.62, 0.38), aspect="equal")
            ax.axis("off")
            for x in range(1, 9):
                for y in range(1, 7):
                    ax.add_patch(
                        Rectangle((x - 0.48, y - 0.48), 0.96, 0.96, fc="#e7ede9")
                    )
            for a, b in [(0.5, door - 0.5), (door + 0.5, 6.5)]:
                ax.plot([4.5] * 2, [a, b], lw=7, c=ink, solid_capstyle="butt")
            points = [(4, 3), (4, 2), (5, 2), (5, 3), (5, 4)]
            if i:
                points = [(4, 3), (4, 4), (4, 5), (5, 5), (5, 4)]
                if name == "moves":
                    points = [(4, 3), (4, 2), (4, 2), (4, 3), (4, 4)]
                    ax.scatter(4, 2, marker="x", color=red, s=200, lw=4, zorder=4)
            if name == "memory":
                points = points[:2]
            ax.plot(*zip(*points), color=colour, lw=5)
            ax.scatter(*points[-1], s=120, color=colour, zorder=3)
            ax.scatter(4, 3, s=190, color=bg, edgecolor=colour, lw=4, zorder=4)
            ax.scatter(5, 4, s=180, color=ink, marker="D", zorder=4)
        save(fig, name)


def curves():
    fig, ax = figure()
    ticks = np.arange(11)
    for a, col, label in [(1.1, red, "Model · 1.10"), (1, green, "Cart · 1.00")]:
        ax.plot(
            ticks, np.r_[0, np.cumsum(a ** ticks[:-1])], "o-", color=col, label=label
        )
    ax.set(xlabel="Ticks", ylabel="Position (m)")
    ax.legend(frameon=False)
    save(fig, "drift")

    fig, ax = figure()
    w = np.linspace(0, 1, 200)
    ax.plot(w, 0.5 * (2 * w - 1) ** 2, color=green)
    ax.scatter([0.25, 0.45], [0.125, 0.005], s=160, zorder=3, color=red)
    ax.annotate(
        "0.25",
        (0.25, 0.125),
        (0.25, 0.3),
        arrowprops={"arrowstyle": "->", "color": ink},
    )
    ax.annotate(
        "0.45",
        (0.45, 0.005),
        (0.51, 0.16),
        arrowprops={"arrowstyle": "->", "color": ink},
    )
    ax.set(xlabel="Controller weight", ylabel="Predicted cost")
    save(fig, "gradient")

    fig, ax = figure()
    x = np.linspace(-4, 4, 500)
    density = sum(np.exp(-0.5 * ((x - c) / 0.4) ** 2) for c in [-2, 2]) / (
        0.8 * np.sqrt(2 * np.pi)
    )
    ax.plot(x, density, color=green)
    ax.fill_between(x, density, color=green, alpha=0.15)
    ax.axvline(0, color=red, ls="--", lw=3)
    ax.text(0.15, 0.38, "Mean", color=red)
    ax.set(xlabel="Landing (m)", ylabel="Density", ylim=(0, 0.54))
    save(fig, "mixture")

    fig, ax = figure()
    for offset, values, c, name in [
        (-0.17, [5 / 3, 1 / 3, 0], green, "Model"),
        (0.17, [5 / 3, 1 / 3, 3], red, "Motor"),
    ]:
        ax.bar(np.arange(1, 4) + offset, values, 0.32, label=name, color=c)
    ax.set(xlabel="Command cap", ylabel="Mean squared error", xticks=[1, 2, 3])
    ax.legend(frameon=False)
    save(fig, "transfer")


def diagrams():
    fig, ax = figure()
    ax.axis("off")
    ax.set(xlim=(-0.5, 8.5), ylim=(-0.7, 5.7), aspect="equal")
    for i, pos in enumerate([2, 3, 4, 6, 5, 4]):
        for x in range(9):
            ax.add_patch(
                Rectangle(
                    (x - 0.46, 5 - i - 0.41),
                    0.92,
                    0.82,
                    fc=(green if i < 3 else red) if x == pos else pale,
                )
            )
    save(fig, "camera")

    fig, ax = figure()
    ax.axis("off")
    ax.set(xlim=(-0.3, 2.5), ylim=(-0.7, 3.75))
    for x, y, dy in [(0, 1.5, 1), (1, 2.5, 0.5), (1, 0.5, 0.5)]:
        for sign in [-1, 1]:
            active = y >= 1.5 and sign == 1
            ax.plot(
                [x, x + 1], [y, y + sign * dy], color=green if active else pale, lw=6
            )
    for x, y, label in [
        (0, 1.5, "0"),
        (1, 2.5, "+1"),
        (1, 0.5, "−1"),
        (2, 3, "+2"),
        (2, 2, "0"),
        (2, 1, "0"),
        (2, 0, "−2"),
    ]:
        ax.scatter(x, y, s=1900, c=green if y == 3 else ink, zorder=3)
        ax.text(x, y, label, color=bg, ha="center", va="center", zorder=4)
    for x in range(3):
        ax.text(x, -0.55, ["Start", "Pulse 1", "Pulse 2"][x], ha="center")
    save(fig, "tree")

    fig, ax = figure()
    ax.axis("off")
    ax.set(xlim=(-0.4, 8), ylim=(-0.5, 3.7), aspect="equal")
    for position in [0, 1]:
        for lamp in [0, 1]:
            x, y = 4 * position, 2 * lamp
            ax.add_patch(Rectangle((x, y), 3.5, 1.45, fc="#e7ede9"))
            ax.plot([x + 0.35, x + 3.15], [y + 0.4] * 2, c=ink, lw=3)
            ax.scatter(x + 0.65 + position * 2.2, y + 0.4, s=420, color=green, zorder=3)
            ax.scatter(x + 1.75, y + 1, s=320, color=red if lamp else bg, edgecolor=ink)
    save(fig, "lamp")


if __name__ == "__main__":
    rooms()
    curves()
    diagrams()
