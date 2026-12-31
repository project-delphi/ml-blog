"""Draw the cover of every page, 1200 x 630 pixels, from the stored results.

    python -m fit_scaling.covers          # all of them
    python -m fit_scaling.covers 01 03    # some of them

Each cover shows the main result of its page. Look at a cover after drawing it again.
"""

from __future__ import annotations

import sys
from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure

from . import report, selection
from .artifacts import load
from .data import HOME

LARGE = {
    "font.size": 19,
    "axes.titlesize": 22,
    "axes.titleweight": "bold",
    "axes.titlepad": 14,
    "axes.labelsize": 18,
    "lines.linewidth": 4,
    "grid.linewidth": 1,
}


def canvas(columns: int = 1, **more: object) -> tuple[Figure, list[Axes]]:
    """An empty cover with one or more charts side by side."""
    fig, axes = plt.subplots(1, columns, figsize=(12, 6.3), squeeze=False, **more)
    fig.set_layout_engine("constrained", w_pad=0.25, h_pad=0.25, wspace=0.04)
    for ax in axes[0]:
        ax.tick_params(length=0, pad=8)
    return fig, list(axes[0])


def name(ax: Axes, x: float, y: float, text: str, **style: object) -> None:
    """The name of a line, in bold letters."""
    report.name(ax, x, y, text, **{"fontsize": 19, "fontweight": "bold", **style})


def bands(ax: Axes, x: float, y: float, end: str = " ", **style: object) -> None:
    """Say in small print what the bands are; ``end`` may break the line."""
    text = f"bands: lowest to{end}highest of 10 seeds"
    ax.text(
        x, y, text, transform=ax.transAxes, fontsize=15, color=report.MUTED, **style
    )


def stated_and_right(dataset: str, family: str) -> dict[int, tuple[float, float]]:
    """By number of pixels: the average top probability, and the share of it that came true."""
    keep = {"path": "signal", "order": "variance", "labels": "real", "split": "test"}
    out = {}
    for curve in load(dataset, "curves", family=family, **keep).itertuples():
        share = curve.count / curve.count.sum()
        out[curve.p] = (float(share @ curve.forecast), float(share @ curve.outcome))
    return out


def cover_00() -> Figure:
    """Training rows and held-out rows part company as noise columns join."""
    fig, (ax,) = canvas()
    grid = load("synth-logit", family="mle", path="noise", kind="gaussian")
    grid = grid[grid["p"] <= 200].assign(added=lambda f: f["p"] - 10)
    for split, text, color in (
        ("cv5", "held-out rows", report.INK),
        ("train", "training rows", report.NOISE),
    ):
        mean = report.over_seeds(grid[grid["split"] == split], "log_loss", "added")
        ax.fill_between(
            mean.index, mean["min"], mean["max"], color=color, alpha=0.15, lw=0
        )
        ax.plot(mean.index, mean["mean"], color=color)
        name(ax, 190, mean.loc[190, "mean"], text, xytext=(12, 0))
    ax.set(
        ylim=(0.35, 0.95),
        xlim=(0, 190),
        xlabel="useless features added to ten good ones",
    )
    ax.set_title("Log loss, nats per row")
    bands(ax, 0.02, 0.04)
    return fig


def cover_01() -> Figure:
    """Squared error peaks where the features are as many as the rows."""
    fig, (ax,) = canvas()
    grid = load("synth-linear", family="mle", split="test", kind="gaussian")
    for path, color, up in (
        ("signal", report.SIGNAL, -8),
        ("noise", report.NOISE, 16),
    ):
        mine = grid[grid["path"] == path]
        middle = report.line(ax, mine, "mse", color, middle="median")
        name(ax, 4000, middle[4000], f"{path} only", xytext=(12, up))
    best = load("synth-linear", "designs", path="signal", seed=0)
    report.reference(ax, best["p"], best["best_mse"], lw=3)
    name(ax, 4000, best["best_mse"].iloc[-1], "best possible", xytext=(12, -4))
    report.features_axis(ax, [1, 10, 100, 1000, 4000])
    ax.set(yscale="log", ylim=(0.8, 1500))
    report.plain_log(ax.yaxis, [1, 10, 100, 1000])
    ax.set_title("Mean squared error on fresh rows")
    bands(ax, 0.02, 0.84)
    return fig


def cover_02() -> Figure:
    """Two test pictures by their first pixels; how sure a forest is, and how often right."""
    from .data import table
    from .draws import _pixel_order

    sizes, pictures = (10, 50, 100, 300, 784), {"mnist": 30, "fashion": 28}
    fig, axes = plt.subplots(2, len(sizes), figsize=(12, 6.3))
    fig.subplots_adjust(0.09, 0.2, 0.99, 0.91, wspace=0.02, hspace=0.5)
    ink = plt.get_cmap("gray_r").copy()
    ink.set_bad("#DCE3EC")
    for row, (dataset, number) in zip(axes, pictures.items(), strict=True):
        order = _pixel_order(dataset)
        picture = table(dataset)["x_test"][number].astype(float)
        shares = stated_and_right(dataset, "forest")
        for ax, p in zip(row, sizes, strict=True):
            seen = np.full(784, np.nan)
            seen[order[:p]] = picture[order[:p]]
            ax.imshow(seen.reshape(28, 28), cmap=ink, vmin=0, vmax=255)
            ax.set(xticks=[], yticks=[])
            ax.grid(visible=False)
            ax.spines[:].set_visible(False)
            for lower, share, color in zip(
                (0.05, 0.24), shares[p], (report.NOISE, report.INK), strict=True
            ):
                place = {"xy": (0.5, -lower), "xycoords": "axes fraction"}
                ax.annotate(
                    f"{100 * share:.0f}%",
                    **place,
                    ha="center",
                    va="top",
                    fontsize=21,
                    fontweight="bold",
                    color=color,
                )
            if dataset == "mnist":
                ax.set_title(f"{p} pixels", loc="center")
        for lower, word, color in (
            (0.05, "sure", report.NOISE),
            (0.24, "right", report.INK),
        ):
            row[0].annotate(
                word,
                (-0.02, -lower),
                xycoords="axes fraction",
                ha="right",
                va="top",
                fontsize=21,
                fontweight="bold",
                color=color,
            )
    fig.text(
        0.985,
        0.03,
        "a random forest: how sure it is of its favourite class, and how often that is right",
        ha="right",
        fontsize=15,
        color=report.MUTED,
    )
    return fig


def cover_03() -> Figure:
    """Models made from random numbers: no skill, and Sharpe ratios on both sides of the market's."""
    fig, (ax,) = canvas()
    zoo = load("ff-zoo", "zoo")
    useless = zoo[(zoo["how"] == "random") & (zoo["p"] == 20)]
    market = zoo[zoo["how"] == "market"]["sharpe_hold"].iloc[0]
    ax.scatter(
        useless["brier_skill"],
        useless["sharpe_hold"],
        s=70,
        color=report.NOISE,
        alpha=0.35,
        lw=0,
    )
    ax.axvline(0, color=report.MUTED, lw=3, ls=(0, (5, 3)))
    ax.axhline(market, color=report.INK, lw=3)
    ax.set(xlabel="Brier skill score", xlim=(None, 0.02))
    ax.set_title("Sharpe ratio of 1,000 models made from random numbers")
    name(ax, 0.02, market, "the market", xytext=(12, 0))
    name(ax, 0, 0.34, "no skill", xytext=(-12, 0), ha="right")
    return fig


def cover_04() -> Figure:
    """The same forecasts, scored by log loss and by AUC, are best at different sizes."""
    fig, axes = canvas(2)
    grid = load("adult", family="mlp", path="interleaved", split="test")
    for ax, value, title, pick in (
        (axes[0], "log_loss", "Log loss keeps {} features", "idxmin"),
        (axes[1], "auc", "AUC keeps {}", "idxmax"),
    ):
        mean = report.line(ax, grid, value, report.INK)
        best = getattr(mean, pick)()
        ax.axvline(best, color=report.MUTED, lw=3, ls=(0, (5, 3)), zorder=1)
        ax.plot(best, mean[best], "o", ms=20, color=report.OTHER, zorder=3)
        report.features_axis(ax, [2, 4, 20, 200, 1300], "features of a neural network")
        ax.set_title(title.format(best))
    bands(axes[0], 0.98, 0.06, "\n", ha="right")
    return fig


def cover_05() -> Figure:
    """What it costs to let each rule choose the size: the darker, the more expensive."""
    sets = ["synth-logit", "synth-linear", "adult", "housing"]
    models = {
        "mle": "no\npenalty",
        "ridge": "ridge",
        "forest": "random\nforest",
        "boost": "boosted\ntrees",
        "mlp": "neural\nnetwork",
    }
    rules = ["Training log loss", "AIC", "AICc", "BIC", "5-fold log loss", "5-fold AUC"]
    cost = selection.price_list(selection.bills(sets, list(models)))
    cost = cost.loc[rules, list(models)]
    fig, (ax,) = canvas()
    shade = LinearSegmentedColormap.from_list("cost", ["#EAF2F8", "#0072B2", "#00324F"])
    ax.pcolormesh(
        np.log10(cost.clip(1, 1000).to_numpy()),
        cmap=shade,
        vmin=0,
        vmax=3,
        ec="white",
        lw=4,
    )
    for (i, j), value in np.ndenumerate(cost.to_numpy()):
        if np.isfinite(value):
            text = "> 500" if value > 500 else f"{value:.0f}"
            dark = value > 15
            ax.text(
                j + 0.5,
                i + 0.5,
                text,
                ha="center",
                va="center",
                color="white" if dark else report.INK,
            )
    ax.set_yticks(np.arange(len(rules)) + 0.5, rules, color=report.INK)
    ax.set_xticks(np.arange(len(models)) + 0.5, models.values(), color=report.INK)
    ax.grid(visible=False)
    ax.spines[:].set_visible(False)
    ax.invert_yaxis()
    ax.set_title("What a rule's choice costs, thousandths of a nat")
    return fig


COVERS: dict[str, Callable[[], Figure]] = {
    "00": cover_00,
    "01": cover_01,
    "02": cover_02,
    "03": cover_03,
    "04": cover_04,
    "05": cover_05,
}


def main() -> None:
    """Draw the covers named on the command line, or all of them."""
    plt.switch_backend("Agg")
    report.style()
    plt.rcParams.update(LARGE)
    folder = HOME / "figs"
    folder.mkdir(exist_ok=True)
    for part in sys.argv[1:] or COVERS:
        path = folder / f"{part}-cover.png"
        COVERS[part]().savefig(path, dpi=100, facecolor="white")
        plt.close("all")
        print(f"{path.relative_to(HOME)}, {path.stat().st_size / 1e3:.0f} kB")


if __name__ == "__main__":
    main()
