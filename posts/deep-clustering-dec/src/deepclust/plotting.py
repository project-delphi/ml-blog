"""House figure style for the deep-clustering series.

Figures sit on a white card in both site themes (``post.css``), so they use the light
half of the site's tokens (``theme/light.scss``). A method keeps its style (colour,
line and marker) in every figure of the three posts; two methods can share a
colour (SimCLR + k-means and SCAN both use C5), so a row or legend label always
carries identity. Ten classes are more than a categorical palette can carry,
so class identity is a direct text label at the class median, and colour encodes one
binary fact per point (clustered correctly or not).
"""

from __future__ import annotations

import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .data import CACHE_DIR

INK, MUTED, RULE, PAPER = "#1F2430", "#5F6672", "#D8DBE2", "#F4F5F7"
C1, C2, C3, C4, C5, C6 = (
    "#4A3AA7",
    "#1D6E6E",
    "#9A5B00",
    "#A8437A",
    "#0072B2",
    "#009E73",
)

# method -> (colour, linestyle, marker, display name)
METHODS: dict[str, tuple[str, str, str, str]] = {
    "kmeans_raw": (MUTED, ":", "x", "k-means on inputs"),
    "ae_kmeans": (MUTED, "-", "o", "k-means on AE codes"),
    "dec": (C1, "-", "o", "DEC"),
    "dec_adam": (C5, "--", "o", "DEC, IDEC's optimiser"),
    "idec": (C2, "-", "s", "IDEC"),
    "vade": (C3, "-", "D", "VaDE"),
    "simclr_kmeans": (C5, ":", "^", "k-means on SimCLR features"),
    "scan": (C5, "-", "^", "SCAN"),
    "cc": (C4, "-", "v", "CC"),
}
DATASETS = {"mnist": "MNIST", "fmnist": "Fashion-MNIST", "20ng": "20 Newsgroups"}


def setup() -> None:
    plt.rcParams.update(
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
            "text.color": INK,
            "axes.grid": True,
            "grid.color": RULE,
            "grid.linewidth": 0.6,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "legend.frameon": False,
            "lines.linewidth": 1.8,
            "lines.markersize": 4,
        }
    )


def style(method: str) -> dict:
    c, ls, mk, name = METHODS[method]
    return dict(color=c, linestyle=ls, marker=mk, label=name)


def runs(datasets=("mnist", "fmnist", "20ng")) -> pd.DataFrame:
    """One row per (dataset, method, seed) with the final scores."""
    rows = []
    for ds in datasets:
        for p in sorted((CACHE_DIR / "runs" / ds).glob("*_s[0-9].json")):
            r = json.loads(p.read_text())
            if "final" not in r:
                continue
            rows.append(
                {
                    "dataset": ds,
                    "method": r["method"],
                    "seed": r["seed"],
                    **r["final"],
                    "seconds": r.get("seconds"),
                }
            )
    return pd.DataFrame(rows)


def run(ds: str, method: str, seed: int = 0) -> dict:
    return json.loads((CACHE_DIR / "runs" / ds / f"{method}_s{seed}.json").read_text())


def summary(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    g = df.groupby(["dataset", "method"])[metric]
    return g.agg(mean="mean", lo="min", hi="max", n="count").reset_index()


def fmt_range(mean: float, lo: float, hi: float) -> str:
    """'0.84 (0.83–0.86)': the mean over seeds and the range of the seeds."""
    if hi - lo < 0.005:
        return f"{mean:.2f}"
    return f"{mean:.2f} ({lo:.2f}–{hi:.2f})"


def embedding_panel(ax, Y, correct, labels, names, title=""):
    """2-D map: grey for correctly clustered points, C4 for errors, class names at medians."""
    ax.scatter(
        Y[correct, 0],
        Y[correct, 1],
        s=3,
        c="#B9BDC6",
        lw=0,
        rasterized=True,
        label="clustered with its class",
    )
    ax.scatter(
        Y[~correct, 0],
        Y[~correct, 1],
        s=4,
        c=C4,
        lw=0,
        rasterized=True,
        label="clustered with another class",
    )
    # Two classes whose medians nearly coincide (MNIST's 4s and 9s) would print one
    # label on top of the other, so a label that lands on an earlier one moves down.
    span = np.ptp(Y, axis=0)
    placed: list[np.ndarray] = []
    for c in np.unique(labels):
        m = np.median(Y[labels == c], axis=0)
        while any(np.all(np.abs(m - p) < span * [0.04, 0.035]) for p in placed):
            m = m - [0, span[1] * 0.045]
        placed.append(m)
        ax.text(
            m[0],
            m[1],
            names[c],
            ha="center",
            va="center",
            fontsize=9,
            color=INK,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.75),
        )
    ax.set_xticks([]), ax.set_yticks([])
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_title(title)


SEED_MARKERS = ["o", "s", "^"]


def seed_strip(
    ax,
    df: pd.DataFrame,
    ds: str,
    methods: list[str],
    metric: str = "acc",
    reruns: dict | None = None,
) -> None:
    """One row per method: a dot per seed (marker = seed), a bar at the mean.

    The point is the comparison the table hides: is the gap between two methods
    wider than the scatter of one method over seeds? ``reruns`` (from
    cache/analysis/reruns.json) adds hollow dots for repeats of seed 0, whose
    spread is the GPU's non-determinism alone.
    """
    col = {"acc": 0, "nmi": 1, "ari": 2}[metric]
    for i, m in enumerate(methods):
        c = METHODS[m][0]
        v = df[(df.dataset == ds) & (df.method == m)].sort_values("seed")
        for _, row in v.iterrows():
            ax.scatter(
                row[metric],
                i,
                marker=SEED_MARKERS[int(row["seed"]) % 3],
                s=34,
                color=c,
                zorder=3,
                label=f"seed {int(row['seed'])}" if i == 0 else None,
            )
        if len(v):
            ax.plot(
                [v[metric].mean()] * 2,
                [i - 0.28, i + 0.28],
                color=INK,
                lw=1.4,
                zorder=2,
            )
        if reruns and m in reruns:
            xs = [r[col] for r in reruns[m]["reruns"]]
            ax.scatter(
                xs,
                [i - 0.22] * len(xs),
                marker="o",
                s=30,
                facecolors="none",
                edgecolors=c,
                lw=1.1,
                zorder=3,
                label="seed 0 rerun"
                if not any(t.get_label() == "seed 0 rerun" for t in ax.collections)
                else None,
            )
    ax.set_yticks(range(len(methods)), [METHODS[m][3] for m in methods])
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_xlabel({"acc": "accuracy", "nmi": "NMI", "ari": "ARI"}[metric])
    ax.set_title(DATASETS[ds])
