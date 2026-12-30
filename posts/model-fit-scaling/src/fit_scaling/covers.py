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
from matplotlib.figure import Figure

from . import report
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
    return fig


def cover_01() -> Figure:
    """Squared error peaks where the features are as many as the rows."""
    fig, (ax,) = canvas()
    grid = load("synth-linear", family="mle", split="test", kind="gaussian")
    for path, color in (("signal", report.SIGNAL), ("noise", report.NOISE)):
        mean = report.line(ax, grid[grid["path"] == path], "mse", color)
        name(ax, mean.index[-1], mean.iloc[-1], f"{path} only", xytext=(12, 0))
    best = load("synth-linear", "designs", path="signal", seed=0)
    report.reference(ax, best["p"], best["best_mse"], lw=3)
    name(ax, 4000, best["best_mse"].iloc[-1], "best possible", xytext=(12, 0))
    report.features_axis(ax, [1, 10, 100, 1000, 4000])
    ax.set_yscale("log")
    ax.set_title("Mean squared error on fresh rows")
    return fig


def cover_02() -> Figure:
    """What a model sees of two test pictures, and how often it names the right class."""
    from .data import table
    from .draws import _pixel_order

    sizes, pictures = (10, 50, 100, 300, 784), {"mnist": 30, "fashion": 28}
    fig, axes = plt.subplots(2, len(sizes), figsize=(12, 6.3))
    fig.subplots_adjust(0.02, 0.09, 0.98, 0.9, wspace=0.06, hspace=0.3)
    ink = plt.get_cmap("gray_r").copy()
    ink.set_bad("#DCE3EC")
    for row, (dataset, number) in zip(axes, pictures.items(), strict=True):
        order = _pixel_order(dataset)
        picture = table(dataset)["x_test"][number].astype(float)
        accuracy = load(
            dataset,
            family="forest",
            split="test",
            path="signal",
            order="variance",
            labels="real",
        ).groupby("p")["accuracy"]
        for ax, p in zip(row, sizes, strict=True):
            seen = np.full(784, np.nan)
            seen[order[:p]] = picture[order[:p]]
            ax.imshow(seen.reshape(28, 28), cmap=ink, vmin=0, vmax=255)
            ax.set(xticks=[], yticks=[])
            ax.grid(visible=False)
            ax.spines[:].set_visible(False)
            ax.set_xlabel(f"{100 * accuracy.mean()[p]:.0f}% right", color=report.INK)
            if dataset == "mnist":
                ax.set_title(f"{p} pixels", loc="center")
    return fig


COVERS: dict[str, Callable[[], Figure]] = {
    "00": cover_00,
    "01": cover_01,
    "02": cover_02,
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
