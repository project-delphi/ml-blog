"""Draw cover.png for each of the five posts, 1200 x 630, from the posts' own numbers.

    .venv-linear-scm/bin/python series/linear-scm-mixed-effects/checks/make_covers.py [part ...]

Each cover is the picture of its post's main claim. The posts are run first (posts.py), so a
number in a cover is the number in the prose. Look at a cover after redrawing it.
"""

import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap

from posts import ROOT, SLUGS, run

PURPLE, AMBER, MAGENTA, GREEN = "#4A3AA7", "#9A5B00", "#A8437A", "#009E73"
INK, MUTED, RULE, GREY = "#1B1E27", "#5A6070", "#DFE2E8", "#9AA0AB"
STYLE = {
    "font.size": 19,
    "axes.edgecolor": RULE,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.spines.top": False,
    "axes.spines.right": False,
}


def canvas(title: str):
    fig, ax = plt.subplots(figsize=(12, 6.3))
    fig.suptitle(title, fontsize=26, fontweight="bold", color=INK, y=0.965)
    fig.subplots_adjust(left=0.085, right=0.975, top=0.875, bottom=0.125)
    ax.grid(axis="y", color=RULE)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    return fig, ax


def label(ax, x, y, text, colour, **more):
    more = {"fontsize": 22, "fontweight": "bold", **more}
    ax.text(
        x,
        y,
        text,
        color=colour,
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.8, "pad": 2},
        **more,
    )


def program(s: dict):
    """Part 1: the fitted line against the causal effect, students shaded by their parents."""
    E, X, Y = (v[:700] for v in (s["E"], s["X"], s["Y"]))
    naive = s["ols"](s["Y"], s["X"])[1]
    fig, ax = canvas(
        f"The line says {naive:.1f} points. An hour is worth {s['beta1']}."
    )
    shades = LinearSegmentedColormap.from_list("parents", ["#E4E1F3", PURPLE])
    ax.scatter(X, Y, c=E, cmap=shades, s=40, linewidths=0, vmin=-2.2, vmax=2.2)
    ends, (mx, my) = np.array([1.6, 10.4]), (6, 52)
    ax.plot(ends, my + naive * (ends - mx), color=AMBER, lw=6)
    ax.plot(ends, my + s["beta1"] * (ends - mx), color=GREEN, lw=6)
    label(ax, 10.55, my + naive * 4.4, "what we see", AMBER, va="center")
    label(ax, 10.55, my + s["beta1"] * 4.4, "what an hour does", GREEN, va="center")
    ax.set(xlim=(1.2, 14.6), ylim=(29, 74), xlabel="study hours", ylabel="score")
    ax.set_xticks([2, 4, 6, 8, 10])
    return fig


def hidden_parent(s: dict):
    """Part 2: world B, inside schools and between schools."""
    Y, X, school = s["B"]
    _, inside, between = s["three_slopes"](Y, X, school)
    n = np.bincount(school)
    xm, ym = np.bincount(school, X) / n, np.bincount(school, Y) / n
    fig, ax = canvas(
        f"Between schools {between:.1f} points, among schoolmates {inside:.0f}"
    )
    lo, hi = (
        np.array([f(X[school == j]) for j in range(len(n))]) for f in (np.min, np.max)
    )
    ends = [
        [(a, y + inside * (a - x)), (b, y + inside * (b - x))]
        for a, b, x, y in zip(lo, hi, xm, ym)
    ]
    ax.add_collection(LineCollection(ends, colors=GREEN, linewidths=2.6, alpha=0.75))
    ax.scatter(
        xm,
        ym,
        marker="D",
        s=62,
        color=MAGENTA,
        edgecolor="white",
        linewidths=1,
        zorder=3,
    )
    line = np.array([xm.min() - 0.3, xm.max() + 0.3])
    ax.plot(
        line,
        Y.mean() + between * (line - X.mean()),
        color=MAGENTA,
        lw=5,
        ls=(0, (3, 1.4)),
        zorder=4,
    )
    label(
        ax,
        2.7,
        64.2,
        "each short line:\none school’s students",
        GREEN,
        ha="center",
        va="center",
    )
    label(
        ax,
        9.2,
        36.4,
        "each diamond:\none school’s average",
        MAGENTA,
        ha="center",
        va="center",
    )
    ax.set(xlim=(0.6, 11.4), ylim=(29, 70), xlabel="study hours", ylabel="score")
    return fig


def one_dial(s: dict):
    """Part 3: a gauge that runs from pooled OLS to fixed effects."""
    B = s["B"]
    theta = float(s["dial"](*B)[0])
    fig, ax = canvas("One dial: how much of the school’s average to take off")
    ax.set_axis_off()
    ax.set_position([0.0, 0.02, 1.0, 0.88])

    def angle(t):
        return np.pi * (1 - np.asarray(t, dtype=float))  # 0 on the left, 1 on the right

    mix = LinearSegmentedColormap.from_list("dial", [AMBER, "#B9A24A", GREEN])
    steps = np.linspace(0, 1, 181)
    arc = np.column_stack([np.cos(angle(steps)), np.sin(angle(steps))])
    rim = LineCollection(
        [arc[i : i + 4] for i in range(len(arc) - 1)],
        colors=mix(steps[:-1]),
        linewidths=40,
    )
    rim.set_capstyle("butt")
    ax.add_collection(rim)
    for t in np.linspace(0, 1, 11):
        c, n = np.cos(angle(t)), np.sin(angle(t))
        ax.plot([0.8 * c, 0.86 * c], [0.8 * n, 0.86 * n], color=MUTED, lw=2.4)
    c, n = np.cos(angle(theta)), np.sin(angle(theta))
    ax.plot([0, 0.84 * c], [0, 0.84 * n], color=PURPLE, lw=9, solid_capstyle="round")
    ax.scatter([0], [0], s=620, color=PURPLE, zorder=3)
    big = {"fontsize": 25, "ha": "center"}
    label(ax, -1, -0.17, "pooled OLS", AMBER, **big)
    label(ax, 1, -0.17, "fixed effects", GREEN, **big)
    label(ax, -1.24, 0.98, "random effects", PURPLE, **big)
    small = {"fontsize": 19, "fontweight": "normal", "ha": "center"}
    label(ax, -1, -0.29, f"none of it: {s['pooled_ols'](*B):.2f}", MUTED, **small)
    label(ax, 1, -0.29, f"all of it: {s['fixed_effects'](*B):.2f}", MUTED, **small)
    label(
        ax, -1.24, 0.86, f"a part of it: {s['random_effects'](*B):.2f}", MUTED, **small
    )
    ax.set(xlim=(-1.75, 1.75), ylim=(-0.42, 1.2), aspect="equal")
    return fig


def extra_column(s: dict):
    """Part 4: 500 answers of random effects in world B, and of the repaired model."""
    answers = s["many"]["World B, an arrow"]
    fig, ax = canvas("One extra column centres 500 answers on the truth")
    ax.grid(visible=False)
    bins = np.linspace(0.6, 4.4, 58)
    rows = [
        (1.15, 1, PURPLE, "random effects", 0.62, "left"),
        (0, 3, GREEN, "with the extra column", 4.38, "right"),
    ]
    for base, k, colour, words, x, side in rows:
        height = np.histogram(answers[:, k], bins)[0]
        ax.stairs(
            base + height / 62, bins, baseline=base, fill=True, color=colour, alpha=0.85
        )
        ax.plot([0.55, 4.4], [base, base], color=RULE, lw=2, zorder=0)
        label(ax, x, base + 0.42, words, colour, fontsize=25, ha=side)
    ax.axvline(s["beta1"], color=INK, lw=3.4, ls=(0, (4, 2.4)))
    label(ax, s["beta1"] - 0.05, 2.06, "the true effect", INK, ha="right", fontsize=21)
    ax.set(xlim=(0.55, 4.4), ylim=(-0.02, 2.22), xlabel="estimated points per hour")
    ax.set_yticks([])
    ax.set_xticks([1, 2, 3, 4])
    ax.spines[["left", "bottom"]].set_visible(False)
    return fig


def varying(s: dict):
    """Part 5: each real school's own line, and the average effect."""
    X, Y, school, slope = s["X"], s["Y"], s["school"], s["slope"]
    n = np.bincount(school)
    xm, ym = np.bincount(school, X) / n, np.bincount(school, Y) / n
    average = s["average_effect"](slope, s["se"], s["tau1"])[0]
    fig, ax = canvas("23 real schools, 23 slopes")
    for j in np.argsort(-np.abs(slope)):
        own = X[school == j]
        ends = np.array([own.min(), own.max()])
        colour = GREEN if slope[j] > 0 else MAGENTA
        ax.plot(
            ends,
            ym[j] + slope[j] * (ends - xm[j]),
            color=colour,
            lw=4,
            alpha=0.8,
            solid_capstyle="round",
        )
    ends = np.array([0, 10.0])
    ax.plot(
        ends,
        Y.mean() + average * (ends - X.mean()),
        color=PURPLE,
        lw=7,
        ls=(0, (2.4, 1.2)),
    )
    label(
        ax,
        10.15,
        Y.mean() + average * (10 - X.mean()),
        f"on average:\n{average:.1f} points\nan hour",
        PURPLE,
        va="center",
    )
    label(ax, 5.2, 78.5, f"{np.sum(slope > 0)} schools climb", GREEN, va="center")
    label(ax, 5.2, 31.5, f"{np.sum(slope < 0)} schools fall", MAGENTA, va="center")
    ax.set(
        xlim=(-0.2, 12.8),
        ylim=(26, 84),
        xlabel="hours of maths homework a week",
        ylabel="maths score",
    )
    ax.set_xticks([0, 2, 4, 6, 8, 10])
    return fig


COVERS = [program, hidden_parent, one_dial, extra_column, varying]


def main() -> None:
    for part in [int(a) for a in sys.argv[1:]] or range(1, 6):
        slug = SLUGS[part - 1]
        space = run(slug)[0]
        with plt.rc_context(STYLE):
            fig = COVERS[part - 1](space)
            fig.savefig(ROOT / "posts" / slug / "cover.png", dpi=100)
        plt.close("all")
        print("wrote", slug)


if __name__ == "__main__":
    main()
