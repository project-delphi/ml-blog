"""Draw the figure at the top of every page, from the saved results.

    python -m ts_metrics_eval.covers            # all of them
    python -m ts_metrics_eval.covers part01     # one

Each figure carries its part's main result and is saved at 2400 x 1260 pixels, the
shape of a link preview. It is drawn 8 inches wide, so that its 9-point labels are
still readable when the page shows it 760 pixels wide. ``cover.png``, for the
guide, is a copy of Part 1's.
"""

from __future__ import annotations

import shutil
import sys

import matplotlib

matplotlib.use("Agg")  # a script, never imported by a page

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from . import FIGS, ROOT, artifacts, report  # noqa: E402
from .report import FIRST, FOURTH, INK, MUTED, RULE, SECOND, THIRD  # noqa: E402, F401

SIZE = (8, 4.2)


def _save(fig: plt.Figure, name: str) -> None:
    FIGS.mkdir(exist_ok=True)
    fig.savefig(FIGS / f"{name}.png", dpi=300)
    plt.close(fig)


def _bars(ax: plt.Axes, names: list[str], values: list[float], color: str, fmt: str):
    """Horizontal bars, the first name on top, each with its value at its end."""
    where = np.arange(len(names))[::-1]
    ax.barh(where, values, color=color, height=0.62)
    ax.set_yticks(where, names)
    ax.tick_params(axis="y", length=0, labelcolor=INK)
    ax.grid(axis="y", visible=False)
    top = max(values)
    for at, value in zip(where, values):
        ax.text(value + 0.015 * top, at, fmt.format(value), va="center", color=INK)
    ax.set_xlim(0, top * 1.16)


# ---------------------------------------------------------------------- parts


def part01() -> None:
    """Folds of a rolling origin, and what each shortcut hides."""
    p = artifacts.load("part01")
    fig, (left, right) = plt.subplots(
        1, 2, figsize=SIZE, gridspec_kw={"width_ratios": [1, 1], "wspace": 0.95}
    )
    setup, n = p["setup"], p["series"]["n"]
    origins = range(setup["initial"] - 1, n - setup["horizon"], 12)
    for row, origin in enumerate(origins):
        at = len(origins) - 1 - row
        left.barh(at, origin + 1, left=0, color=FIRST, height=0.55)
        left.barh(at, setup["horizon"], left=origin + 1, color=SECOND, height=0.55)
    left.set_yticks(
        range(len(origins))[::-1], [f"fold {1 + 12 * i}" for i in range(len(origins))]
    )
    left.tick_params(axis="y", length=0, labelcolor=INK)
    left.set_xticks(
        range(0, n + 1, 24), [str(1949 + i // 12) for i in range(0, n + 1, 24)]
    )
    left.set_xlim(0, n)
    left.grid(axis="y", visible=False)
    left.set_title("Train on the past, test on the next year")
    left.text(2, len(origins) - 0.35, "train", color=FIRST, fontweight="bold")
    left.text(
        n - 2, len(origins) - 0.35, "test", color=SECOND, fontweight="bold", ha="right"
    )
    left.set_ylim(-0.6, len(origins) + 0.1)

    names = {
        "scaler": "Scaler, all months",
        "kfold_ridge": "5-fold, ridge on lags",
        "interpolation": "Holes filled, both sides",
        "seasonal": "Seasonal index, all months",
        "no_gap": "Rows split, no gap",
        "trend": "Two-sided trend filter",
        "kfold_trees": "5-fold, trees on lags",
        "kfold_calendar": "5-fold, trees on calendar",
    }
    hidden = {
        k: 100 * (1 - p["leaks"][k]["reported"] / p["leaks"][k]["honest"])
        for k in names
    }
    order = sorted(names, key=lambda k: hidden[k])
    _bars(
        right,
        [names[k] for k in order],
        [max(hidden[k], 0.0) for k in order],
        THIRD,
        "{:.0f}%",
    )
    right.set_title("Error that each shortcut hides")
    right.set_xlabel("reported error below the honest one, %")
    fig.subplots_adjust(left=0.09, right=0.98, top=0.91, bottom=0.13)
    _save(fig, "part-01")


def part02() -> None:
    """MASE of four baselines and a ridge on eight series: the line at 1 is no test."""
    p = artifacts.load("part02")
    fig, ax = plt.subplots(figsize=SIZE)
    names = list(p["series"])
    marks = {"naive": "o", "snaive": "s", "drift": "^", "mean": "D"}
    for row, name in enumerate(names):
        s = p["series"][name]
        at = len(names) - 1 - row
        ax.plot(
            [min(s["mase"].values()), max(s["mase"].values())],
            [at, at],
            color=RULE,
            lw=1.2,
            zorder=1,
        )
        for key, mark in marks.items():
            best = key == s["best"]
            ax.scatter(
                s["mase"][key],
                at,
                marker=mark,
                s=46 if best else 30,
                facecolor=FIRST if best else "white",
                edgecolor=FIRST,
                linewidth=1.3,
                zorder=3,
            )
        ax.scatter(
            s["mase"]["ridge"],
            at,
            marker="*",
            s=130,
            color=SECOND,
            zorder=4,
        )
    ax.axvline(1, color=MUTED, lw=1.2, ls=(0, (5, 3)), zorder=0)
    ax.text(1.02, len(names) - 0.42, "MASE = 1", color=MUTED, fontsize=8)
    ax.set_yticks(
        range(len(names))[::-1], [p["series"][name]["label"] for name in names]
    )
    ax.tick_params(axis="y", length=0, labelcolor=INK)
    ax.grid(axis="y", visible=False)
    ax.set_ylim(-0.6, len(names) - 0.2)
    ax.set_xlabel("MASE over the horizon (filled marker: the best baseline)")
    ax.set_title("A model must beat the best baseline, not the line at 1")
    handles = [
        Line2D([], [], ls="", marker=mark, mfc="white", mec=FIRST, mew=1.3, ms=6)
        for mark in marks.values()
    ] + [Line2D([], [], ls="", marker="*", color=SECOND, ms=11)]
    labels = [p["methods"][key] for key in marks] + [p["methods"]["ridge"]]
    ax.legend(handles, labels, loc="lower right", handletextpad=0.3, borderaxespad=0.2)
    fig.subplots_adjust(left=0.2, right=0.97, top=0.91, bottom=0.14)
    _save(fig, "part-02")


def part03() -> None:
    """The forecast each metric likes best on the lynx, and MAPE in three units."""
    p = artifacts.load("part03")
    w = artifacts.load("widgets/part03")["series"]["lynx"]
    fig, (left, right) = plt.subplots(
        1, 2, figsize=SIZE, gridspec_kw={"width_ratios": [1.45, 1], "wspace": 0.28}
    )
    values = np.repeat(w["values"], w["counts"])
    left.hist(values, bins=28, color=RULE, edgecolor="white")
    best = p["constant"]["lynx"]["best"]
    top = left.get_ylim()[1]
    lines = [
        ("mape", "MAPE is lowest at 108", FOURTH, 0.95),
        ("mae", "MAE at 771, the median", FIRST, 0.83),
        ("rmse", "RMSE at 1,538, the mean", SECOND, 0.71),
    ]
    for key, text, color, height in lines:
        left.axvline(best[key], color=color, lw=2)
        # The names stand to the right of all three lines, where the bars are low.
        left.text(2000, top * height, text, color=color, va="center", fontweight="bold")
    left.set_xlabel("lynx trapped in a year")
    left.set_ylabel("years")
    left.set_title("One forecast for all 114 years: each metric's favourite")

    units = p["units"]
    names = ["Celsius", "Fahrenheit", "kelvin"]
    shown = [30.0, units["fahrenheit"]["mape"], units["kelvin"]["mape"]]
    where = np.arange(3)[::-1]
    right.barh(where, shown, color=[FOURTH, THIRD, THIRD], height=0.55)
    right.set_yticks(where, names)
    right.tick_params(axis="y", length=0, labelcolor=INK)
    right.grid(axis="y", visible=False)
    labels = ["infinite", f"{shown[1]:.1f}%", f"{shown[2]:.2f}%"]
    for at, value, label in zip(where, shown, labels):
        right.text(value + 0.6, at, label, va="center", color=INK)
    right.set_xlim(0, 40)
    right.set_xticks([0, 10, 20])
    right.set_xlabel("MAPE of the same forecasts, %")
    right.set_title("Melbourne lows: change the unit")
    fig.subplots_adjust(left=0.08, right=0.98, top=0.91, bottom=0.14)
    _save(fig, "part-03")


PARTS = {
    name: function
    for name, function in list(globals().items())
    if name.startswith("part") and name[4:].isdigit()
}


def main(argv: list[str] | None = None) -> int:
    """Draw the named covers, or all of them."""
    report.style()
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10})
    names = (argv if argv is not None else sys.argv[1:]) or list(PARTS)
    for name in names:
        if not artifacts.path_of(name).exists():
            print(f"{name}: no results yet, skipped")
            continue
        PARTS[name]()
        print(f"{name}: drew figs/part-{name[-2:]}.png")
    first = FIGS / "part-01.png"
    if first.exists():
        shutil.copyfile(first, ROOT / "cover.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
