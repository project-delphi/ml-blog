"""Draw the figure at the top of every page, from the saved results.

    make covers                   # all of them
    make covers PARTS=part01      # one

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

from . import FIGS, ROOT, artifacts, diagnostics, report  # noqa: E402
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


def part04() -> None:
    """Two intervals with the same coverage, and one that is far too narrow."""
    p = artifacts.load("part04")
    w = artifacts.load("widgets/part04")["series"]["melbourne"]
    fig, (left, right) = plt.subplots(
        1, 2, figsize=SIZE, gridspec_kw={"width_ratios": [1.25, 1], "wspace": 0.85}
    )
    days, z = 60, p["z"]["0.8"]
    x = np.arange(days)
    table = p["table"]["melbourne"]
    for key, color, alpha in (("climate", MUTED, 0.25), ("ridge", FIRST, 0.45)):
        mean = np.array(w["by"][key]["tail"]["mean"][-days:])
        sd = np.array(w["by"][key]["tail"]["sd"][-days:])
        left.fill_between(
            x, mean - z * sd, mean + z * sd, color=color, alpha=alpha, lw=0
        )
    left.plot(x, w["tail"]["actual"][-days:], "o", ms=2.6, color=INK)
    left.set_ylim(0, 27)
    left.set_xticks([0, 29, 59], ["2 Nov", "1 Dec", "31 Dec 1990"])
    left.set_ylabel("lowest temperature of the day, °C")
    left.text(
        1,
        25.3,
        f"long-run average: {table['climate']['0.8']['width']:.1f} °C wide",
        color=MUTED,
        fontweight="bold",
        va="center",
    )
    left.text(
        1,
        23.1,
        f"ridge: {table['ridge']['0.8']['width']:.1f} °C wide",
        color=FIRST,
        fontweight="bold",
        va="center",
    )
    # In the order of the two labels above: the long-run average, then the ridge.
    held = [report.pct(table[k]["0.8"]["coverage"], 1) for k in ("climate", "ridge")]
    left.set_title(f"Two 80% intervals that hold {held[0]} and {held[1]} of days")

    births = p["table"]["births"]
    names = [
        "Ridge",
        "Trees, spread\nfrom the fit",
        "Trees, spread\nfrom past errors",
        "Long-run\naverage",
    ]
    keys = ["ridge", "trees_fit", "trees_past", "climate"]
    values = [100 * births[key]["0.8"]["coverage"] for key in keys]
    where = np.arange(len(keys))[::-1]
    right.barh(where, values, color=[FIRST, SECOND, FIRST, MUTED], height=0.6)
    right.set_yticks(where, names)
    right.tick_params(axis="y", length=0, labelcolor=INK)
    right.grid(axis="y", visible=False)
    for at, value in zip(where, values):
        right.text(value + 2, at, f"{value:.1f}%", va="center", color=INK)
    right.axvline(80, color=INK, lw=1, ls=(0, (4, 3)))
    right.set_xlim(0, 112)
    right.set_xticks([0, 40, 80])
    right.set_xlabel("outcomes inside an 80% interval, %")
    right.set_title("Births: where the spread comes from", loc="right")
    fig.subplots_adjust(left=0.075, right=0.985, top=0.91, bottom=0.14)
    _save(fig, "part-04")


def part05() -> None:
    """One spread for every day: its PIT histogram on all, quiet and loud days."""
    p = artifacts.load("part05")
    rows = p["synthetic"]["table"]["one"]
    fig, axes = plt.subplots(
        1, 3, figsize=SIZE, sharey=True, gridspec_kw={"wspace": 0.1}
    )
    names = {"all": "All days", "quiet": "Quiet days", "loud": "Loud days"}
    colors = {"all": MUTED, "quiet": FIRST, "loud": SECOND}
    edges = np.linspace(0, 1, p["bins"] + 1)
    for ax, (key, name) in zip(axes, names.items()):
        share = 100 * np.array(rows[key]["pit"])
        ax.bar(
            edges[:-1],
            share,
            width=0.1,
            align="edge",
            color=colors[key],
            edgecolor="white",
            linewidth=0.8,
        )
        ax.axhline(10, color=INK, lw=1, ls=(0, (4, 3)))
        inside = report.num(100 * rows[key]["coverage"], 1)
        ax.set_title(f"{name}: {inside}% inside")
        ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
        ax.set_xlim(0, 1)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("share of outcomes, %")
    axes[1].set_xlabel("where the outcome fell in its forecast distribution (PIT)")
    axes[0].set_yticks([0, 5, 10, 15, 20])
    axes[2].text(
        0.52, 11.0, "flat: the forecast is right", color=INK, fontsize=8, ha="center"
    )
    fig.suptitle(
        "One spread for every day, asked for 80%: right on the whole, wrong in each half",
        x=0.53,
        y=0.975,
        fontsize=10,
        color=INK,
    )
    fig.subplots_adjust(left=0.075, right=0.985, top=0.83, bottom=0.14)
    _save(fig, "part-05")


def part06() -> None:
    """The error at each step ahead, and the same step from two times of day."""
    p = artifacts.load("part06")
    fig, (left, right) = plt.subplots(
        1, 2, figsize=SIZE, gridspec_kw={"width_ratios": [1.7, 1], "wspace": 0.42}
    )
    steps = np.arange(1, p["setup"]["horizon"] + 1)
    look = {
        "snaive": ("same hour yesterday", INK, "-", 2.0),
        "ridge_rec": ("ridge, recursive", FIRST, "-", 2.0),
        "trees_rec": ("trees, recursive", SECOND, "-", 2.0),
        "trees_dir": ("trees, direct", SECOND, (0, (4, 2)), 2.0),
        "sarima": ("SARIMA", THIRD, "-", 2.0),
    }
    for key, (name, color, dash, width) in look.items():
        mae = np.array(p["curves"][key]["mae"], float)
        left.plot(steps, mae, color=color, ls=dash, lw=width, label=name)
    left.set_xticks([1, 6, 12, 18, 24, 30, 36, 42, 48])
    left.set_xlim(1, 48)
    left.set_ylim(0, 4.4)
    left.set_xlabel("hours ahead")
    left.set_ylabel("mean absolute error, °C")
    left.legend(loc="lower right", frameon=False, fontsize=8, handlelength=2.6)
    left.set_title("Jena temperature: near 24 hours, yesterday matches the models")

    blocks = p["origin_hour"]
    names = ["night", "morning", "afternoon", "evening"]
    values = [blocks[name]["mae"]["ridge_rec"][11] for name in names]
    _bars(right, [name.capitalize() for name in names], values, FIRST, "{:.2f}")
    right.set_xlabel("ridge, error 12 hours ahead, °C")
    right.set_title("The same step, by when\nthe forecast was made", loc="right")
    fig.subplots_adjust(left=0.075, right=0.985, top=0.86, bottom=0.14)
    _save(fig, "part-06")


def part07() -> None:
    """Three sets of autocorrelations: nothing left, overlap, and a day left."""
    by = artifacts.load("widgets/part07")["by"]
    panels = [
        ("True model, 1 hour ahead:\nnothing is left", by["truth"]["1"], 1, MUTED),
        (
            "True model, 24 hours ahead:\nthe forecasts overlap",
            by["truth"]["24"],
            24,
            THIRD,
        ),
        ("Jena, a ridge on 2 hours:\nthe day is left", by["short"]["1"], 1, SECOND),
    ]
    fig, axes = plt.subplots(1, 3, figsize=SIZE, gridspec_kw={"wspace": 0.3})
    for ax, (title, stored, step, color) in zip(axes, panels):
        r = np.array(stored["acf"][:48], float)
        # The band starts at the first lag at which two forecasts share no hour.
        band = diagnostics.overlap_band(r, stored["n"], step)
        ax.bar(np.arange(1, len(r) + 1), r, width=0.8, color=color)
        for edge in (-band, band):
            ax.plot(
                [step - 0.5, len(r) + 0.5], [edge, edge],
                color=INK, lw=1, ls=(0, (4, 3)),
            )  # fmt: skip
        ax.axhline(0, color=INK, lw=0.8)
        ax.set_title(title)
        ax.set_xticks([1, 12, 24, 36, 48])
        ax.set_xlim(0, len(r) + 1)
        # room for the band on both sides, and no empty half below a one-sided set
        ax.set_ylim(min(1.25 * r.min(), -2.2 * band), max(1.15 * r.max(), 2.2 * band))
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("autocorrelation of the errors")
    axes[1].set_xlabel(
        "lag, in hours (dashed: where 95% of the bars fall if nothing is left)"
    )
    fig.subplots_adjust(left=0.085, right=0.985, top=0.86, bottom=0.14)
    _save(fig, "part-07")


def part08() -> None:
    """A leak that looks like a good feature, and the way back from the log."""
    p = artifacts.load("part08")
    inputs, lynx = p["inputs"], p["scale"]["lynx"]["by"]["0"]
    fig, (left, right) = plt.subplots(
        1, 2, figsize=SIZE, gridspec_kw={"width_ratios": [1.25, 1], "wspace": 0.8}
    )
    keys = ["own", "past", "future", "alias"]
    names = [
        "its own last 24 hours",
        "+ four readings,\nat the origin",
        "+ four readings,\nat the hour being forecast",
        "+ potential temperature,\nat the hour being forecast",
    ]
    _bars(left, names, [inputs["mae"][k] for k in keys], FIRST, "{:.2f}")
    for bar, key in zip(left.patches, keys):
        if not inputs["blind"][key]["passes"]:
            bar.set_color(SECOND)
    left.set_xlabel("mean absolute error, °C")
    left.set_title("Temperature 6 hours ahead,\nby what the model read", loc="left")
    left.legend(
        handles=[
            Line2D([], [], color=FIRST, lw=6, label="known at the origin"),
            Line2D([], [], color=SECOND, lw=6, label="not known: a leak"),
        ],
        loc="lower right",
        bbox_to_anchor=(1.04, 0.0),
        frameon=False,
        fontsize=8,
        handlelength=1.0,
    )
    ways = ["brought back", "brought back\nand corrected"]
    low = [-lynx["plain"]["bias"], -lynx["corrected"]["bias"]]
    _bars(right, ways, low, THIRD, "{:.0f}")
    right.set_xlabel("lynx too few, on average")
    right.set_title("Lynx, modelled on the log\nscale and scored in lynx", loc="right")
    fig.subplots_adjust(left=0.235, right=0.975, top=0.84, bottom=0.14)
    _save(fig, "part-08")


def part11() -> None:
    """Two portfolios over twenty years, and how often an 80% interval held."""
    p = artifacts.load("part11")
    fig, (left, right) = plt.subplots(
        1, 2, figsize=SIZE, gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.85}
    )
    lines = (
        (
            "hindsight",
            SECOND,
            "the ten largest of 2026,\nchosen with hindsight",
            "2008-03-01",
            22,
        ),
        ("chosen", FIRST, "the ten largest of 2006", "2012-06-30", 0.62),
    )
    for name, color, label, where, height in lines:
        wealth = p["wealth"][name]
        days = np.array(wealth["days"], dtype="datetime64[D]")
        value = np.array(wealth["value"], float)
        left.plot(days, value, color=color, lw=2)
        left.text(
            np.datetime64(where), height, label, color=color, fontsize=8, va="center"
        )
        left.text(
            days[-1] + np.timedelta64(120, "D"),
            value[-1],
            f"×{report.num(value[-1], 0 if value[-1] >= 10 else 1)}",
            color=color,
            va="center",
        )
    left.set_yscale("log")
    left.set_yticks(
        [0.5, 1, 2, 5, 10, 20, 50], ["0.5", "1", "2", "5", "10", "20", "50"]
    )
    left.minorticks_off()
    left.set_xlim(np.datetime64("2007-01-01"), np.datetime64("2029-06-30"))
    left.set_xticks(
        [np.datetime64(f"{year}-01-01") for year in (2007, 2012, 2017, 2022, 2027)],
        ["2007", "2012", "2017", "2022", "2027"],
    )
    left.set_ylabel("value of 1 unit, log scale")
    left.set_title("Equal money in ten stocks, held for 20 years", loc="left")

    rows = p["table"]["chosen"]
    names = {
        "all": "all earlier days",
        "bootstrap": "earlier days, drawn again",
        "one": "the last year",
        "mixed": "mean: all days,\nspread: last year",
        "independent": "last year, stocks\ntaken as unrelated",
    }
    inside = [100 * rows[key]["month"]["0.8"]["coverage"] for key in names]
    _bars(right, list(names.values()), inside, THIRD, "{:.0f}%")
    right.axvline(80, color=INK, lw=1, ls=(0, (4, 3)))
    right.set_xlim(0, 112)
    right.set_xticks([0, 40, 80])
    right.set_xlabel("outcomes inside the 80% interval, %")
    right.set_title(
        "One month ahead, by the past\nthe projection was built from", loc="right"
    )
    fig.subplots_adjust(left=0.08, right=0.975, top=0.84, bottom=0.14)
    _save(fig, "part-11")


def part09() -> None:
    """Seven rules and three winners, and a forecast of nothing that wins."""
    p = artifacts.load("part09")
    fig, (left, right) = plt.subplots(
        1, 2, figsize=SIZE, gridspec_kw={"width_ratios": [1.1, 1], "wspace": 0.95}
    )
    weekly, labels = p["rules"]["m4_weekly"], p["sets"]["m4_weekly"]["labels"]
    rows = [
        ("mean MAE", "mae", "mean"),
        ("median MAE", "mae", "median"),
        ("mean scaled MAE", "scaled", "mean"),
        ("median scaled MAE", "scaled", "median"),
        ("geometric mean\nof ratios", "mae", "gmean"),
        ("mean rank", "mae", "rank"),
        ("series won", "mae", "best"),
    ]
    colour = {"ses": FIRST, "theta": SECOND, "drift": THIRD, "naive": MUTED}
    where = np.arange(len(rows))[::-1]
    for at, (_, error, rule) in zip(where, rows):
        verdict = weekly[error][rule]
        share = 100 * verdict["winner_first"]
        left.barh(at, share, color=colour[verdict["winner"]], height=0.62)
        left.text(
            share + 2,
            at,
            f"{labels[verdict['winner']]}, {report.num(share, 1)}%",
            va="center",
            color=INK,
        )
    left.set_yticks(where, [name for name, _, _ in rows])
    left.tick_params(axis="y", length=0, labelcolor=INK)
    left.grid(axis="y", visible=False)
    left.set_xlim(0, 146)
    left.set_xticks([0, 25, 50, 75, 100])
    left.set_xlabel("bootstrap samples in which it stays first, %")
    left.set_title("359 weekly series:\nseven rules, three winners", loc="left")

    zeros = p["zeros"]
    order = sorted(zeros["methods"], key=lambda k: zeros["methods"][k]["mae"])
    names = {
        "zero": "nothing",
        "naive": "last month",
        "mean": "mean of the history",
        "ses": "SES",
        "croston": "Croston",
        "quantile": "90% point\nof the history",
    }
    _bars(
        right,
        [names[k] for k in order],
        [zeros["methods"][k]["mae"] for k in order],
        MUTED,
        "{:.2f}",
    )
    right.patches[0].set_color(INK)  # not a colour of the left panel
    right.set_xlabel("mean absolute error, parts a month")
    right.set_title("2,674 car parts: forecasting\nnothing scores best", loc="right")
    fig.subplots_adjust(left=0.175, right=0.975, top=0.84, bottom=0.14)
    _save(fig, "part-09")


def part10() -> None:
    """One made-up series with two damaged forecasts, and the table of alarms."""
    from matplotlib.colors import LinearSegmentedColormap

    p, w = artifacts.load("part10"), artifacts.load("widgets/part10")
    s, e = p["setup"], p["example"]
    fig, (left, right) = plt.subplots(
        1, 2, figsize=SIZE, gridspec_kw={"width_ratios": [1, 1.3], "wspace": 0.5}
    )

    hour = np.arange(s["test"])
    gap = np.array(e["y"], float) - np.array(e["centre"], float)
    half, late = np.array(e["half"], float), np.array(e["late"], float)
    left.plot(hour, gap, ".", color=MUTED, ms=1.6, alpha=0.55, zorder=1)
    for sign in (-1, 1):
        left.step(hour, sign * half, where="post", color=INK, lw=1.1, zorder=3)
        left.plot(
            hour, np.full(len(hour), sign * e["one"]),
            color=SECOND, lw=1.3, ls=(0, (4, 3)), zorder=2,
        )  # fmt: skip
    # The late centre is the clean one everywhere but in the hours after the jump.
    off = np.abs(late) > 0.02 * float(half.min())
    left.plot(hour[off], late[off], color=THIRD, lw=2, zorder=4)
    # Room for every outcome, and above them for the names of the stretches.
    top = 1.2 * float(np.abs(gap).max())
    left.set_ylim(-top, top)
    left.set_xlim(0, s["test"])
    left.set_xticks([0, s["jump_at"], s["loud_at"], s["test"]])
    left.axvline(s["jump_at"], color=RULE, lw=1, zorder=0)
    left.axvline(s["loud_at"], color=RULE, lw=1, zorder=0)
    plate = {"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 1.5}
    for at, name in (
        (s["jump_at"] / 2, "calm"),
        ((s["jump_at"] + s["loud_at"]) / 2, "calm"),
        ((s["loud_at"] + s["test"]) / 2, "loud"),
    ):
        left.text(at, 0.95 * top, name, ha="center", va="top", color=MUTED, bbox=plate)
    left.text(
        s["jump_at"] + 16, -0.5 * top, "learns the\njump late",
        color=THIRD, va="center", bbox=plate,
    )  # fmt: skip
    left.grid(visible=False)
    left.set_xlabel("hour of the test")
    left.set_ylabel("outcome minus the clean centre")
    left.legend(
        handles=[
            Line2D([], [], color=INK, lw=1.1, label="clean 80% interval"),
            Line2D([], [], color=SECOND, lw=1.3, ls=(0, (4, 3)), label="one spread"),
        ],
        loc="lower left", handlelength=1.8, borderaxespad=0.2, frameon=True,
        facecolor="white", framealpha=0.85, edgecolor="none",
    )  # fmt: skip
    left.set_title("One made-up series,\ntwo damaged forecasts", loc="left")

    faults, names = w["faults"], [w["metric_labels"][m] for m in w["metrics"]]
    table = np.array([f["power"]["whole"][f["shown"]] for f in faults.values()], float)
    shade = LinearSegmentedColormap.from_list("alarm", ["#FFFFFF", FIRST])
    right.imshow(table, cmap=shade, vmin=0, vmax=1.25, aspect="auto")
    for i in range(table.shape[0]):
        for j in range(table.shape[1]):
            right.text(
                j, i, report.num(100 * table[i, j], 0),
                ha="center", va="center",
                color="white" if table[i, j] > 0.6 else INK,
            )  # fmt: skip
    right.xaxis.tick_top()
    right.set_xticks(
        range(len(names)), names, rotation=32, ha="left", rotation_mode="anchor"
    )
    right.set_yticks(
        range(len(faults)),
        [f"{f['label']}\n{f['sizes'][f['shown']]}" for f in faults.values()],
    )
    right.tick_params(length=0, labelcolor=INK)
    right.grid(visible=False)
    for side in right.spines.values():
        side.set_visible(False)
    right.set_xlabel("series that raise the alarm, %")
    fig.subplots_adjust(left=0.075, right=0.965, top=0.8, bottom=0.13)
    _save(fig, "part-10")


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
