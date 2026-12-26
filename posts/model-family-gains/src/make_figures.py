"""Draw the post's figures and print every number it quotes.

Reads the per-dataset tables in ../data and writes the PNGs next to index.qmd.

    uv run --no-project --with pandas==3.1.2,matplotlib==3.11.2,tabulate python src/make_figures.py

The committed PNGs were drawn with those pinned versions.

Conventions:
- a gain in points is challenger minus baseline (x100), so positive = better;
- an error ratio is the challenger's error over the baseline's, so 0.8 means 20% less
  error and below 1 = better. Higher-is-better metrics are first turned into errors:
  1 - accuracy and 1 - AUC;
- ratios are drawn on a log2 axis, reversed so that right = better in every panel;
- median over datasets, 95% bootstrap interval for that median (datasets resampled),
  and the share of datasets where the challenger is strictly better.
"""

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

POST = Path(__file__).resolve().parent.parent
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
PAL = ["#f47230", "#00b894", "#ee7fac", "#f2a600"]
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.edgecolor": TXT2,
        "axes.labelcolor": TXT,
        "xtick.color": TXT2,
        "ytick.color": TXT2,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)
EPS = 1e-9
WEKA = [
    "random forest",
    "LogitBoost (stumps)",
    "AdaBoost (J48 trees)",
    "neural net (MLP)",
]
MODERN = [
    "random forest",
    "LightGBM",
    "XGBoost",
    "CatBoost",
    "MLP",
    "TabM",
    "TabPFN-3.5",
]
SR = {
    "Linear": "linear",
    "RandomForest": "random forest",
    "XGB": "XGBoost",
    "LGBM": "LightGBM",
    "MLP": "MLP",
}
SR_FAMS = ["random forest", "XGBoost", "LightGBM", "MLP"]
SPLIT_NAMES = {"random": "random (IID)", "temporal": "temporal", "grouped": "grouped"}


def read(name):
    return pd.read_csv(POST / "data" / f"{name}.csv")


def wide(df, col, index="dataset"):
    return df.pivot(index=index, columns="family", values=col)


def ratio(err, fam, base="linear"):
    """Challenger error over baseline error; undefined where the baseline makes none."""
    return (err[fam] / err[base].where(err[base] > EPS)).dropna()


def points(score, fam, base="linear"):
    return 100 * (score[fam] - score[base]).dropna()


def boot_ci(x, n=5000, seed=0):
    rng = np.random.default_rng(seed)
    x = np.asarray(x)
    return np.percentile(np.median(rng.choice(x, (n, len(x))), axis=1), [2.5, 97.5])


def cell_ratio(r):
    lo, hi = boot_ci(r)
    return f"{r.median():.2f}× [{lo:.2f}, {hi:.2f}] · {(r < 1).mean():.0%}"


def signed(x):
    return f"{round(float(x), 1) + 0.0:+.1f}"


def cell_points(d):
    lo, hi = boot_ci(d)
    return f"{signed(d.median())} [{signed(lo)}, {signed(hi)}] · {(d > 0).mean():.0%}"


def show(title, table):
    print(f"\n### {title}\n" + pd.DataFrame(table).to_markdown())


def ratio_axis(ax, lo, hi, axis="x"):
    """Log2 axis for error ratios, reversed on x so that right = better."""
    ticks = [t for t in (1 / 8, 1 / 4, 1 / 2, 1, 2, 4, 8) if lo <= t <= hi]
    names = {1 / 8: "⅛×", 1 / 4: "¼×", 1 / 2: "½×"}
    a = ax.xaxis if axis == "x" else ax.yaxis
    (ax.set_xscale if axis == "x" else ax.set_yscale)("log", base=2)
    a.set_major_locator(FixedLocator(ticks))
    a.set_minor_locator(NullLocator())
    a.set_major_formatter(FuncFormatter(lambda t, _: names.get(t, f"{t:g}×")))
    pad = (hi / lo) ** 0.03
    if axis == "x":
        ax.set_xlim(hi * pad, lo / pad)
    else:
        ax.set_ylim(hi * pad, lo / pad)


def boxdots(ax, series, names, cols, title, clip, fmt, log=False):
    shown = [np.clip(s.to_numpy(), *clip) for s in series]
    bp = ax.boxplot(
        shown,
        orientation="horizontal",
        widths=0.6,
        patch_artist=True,
        showfliers=False,
        medianprops={"color": TXT, "lw": 2},
        whiskerprops={"color": TXT2},
        capprops={"color": TXT2},
        boxprops={"lw": 0},
    )
    rng = np.random.default_rng(0)
    for i, (v, raw, n, patch) in enumerate(
        zip(shown, series, names, bp["boxes"]), start=1
    ):
        patch.set_facecolor(cols[n])
        patch.set_alpha(0.3)
        y = i + rng.uniform(-0.22, 0.22, len(v))
        ax.scatter(v, y, s=5, color=cols[n], alpha=0.55, lw=0, zorder=3)
        ax.text(
            1.01,
            i,
            f"{fmt(raw.median())}\nn={len(raw)}",
            transform=ax.get_yaxis_transform(),
            ha="left",
            va="center",
            fontsize=8,
            color=TXT,
        )
    ax.axvline(1 if log else 0, color=TXT, lw=1)
    ax.set_yticks(range(1, len(names) + 1), names)
    ax.invert_yaxis()
    ax.set_title(title, loc="left", fontsize=10.5, color=TXT)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    if log:
        ratio_axis(ax, *clip)
    else:
        span = clip[1] - clip[0]
        ax.set_xlim(clip[0] - 0.03 * span, clip[1] + 0.03 * span)
    n_out = sum(int(((s < clip[0]) | (s > clip[1])).sum()) for s in series)
    if n_out:
        ax.text(
            0,
            -0.17,
            f"{n_out} value(s) past the axis limits drawn at the edge",
            transform=ax.transAxes,
            fontsize=7.5,
            color=TXT2,
        )


weka = read("openml_weka").rename(columns={"data_name": "dataset"})
weka["family"] = weka.family.replace("logistic", "linear")
weka_all = weka
# 80 of the 512 are binarised fri_c sets, generated from Friedman's nonlinear functions;
# they get their own rows in the printout and stay out of every pooled number
made = weka.dataset.str.startswith("fri_")
friedman, weka = weka[made], weka[~made]
sr = read("srbench")
sr["family"] = sr.algorithm.map(SR)
arena = read("arena")
# as in the Weka half, leave out the generated BNG(...) datasets
talent = read("talent").loc[lambda d: ~d.dataset.str.contains("BNG(", regex=False)]
zilla = read("tabzilla")

real = sr.drop_duplicates("dataset").set_index("dataset").synthetic.map(lambda v: not v)


def arena_err(bench, metric=None, config="tuned", rows=None):
    """Error table with one configuration; TabPFN-3.5 has only its default."""
    d = arena[arena.benchmark == bench]
    if metric:
        d = d[d.metric == metric]
    if rows is not None:
        d = d[rows(d)]
    d = d[(d.config == config) | (d.family == "TabPFN-3.5")]
    return wide(d, "error")


t_cls, t_reg = (
    talent[talent.task != "regression"],
    talent[talent.task == "regression"],
)
ERR = {  # panel -> benchmark -> error table
    "Error rate (1 − accuracy)": {
        "OpenML/Weka": 1 - wide(weka, "accuracy"),
        "TALENT": 1 - wide(t_cls, "accuracy"),
    },
    "Ranking error (1 − AUC)": {
        "OpenML/Weka": 1 - wide(weka, "auc"),
        "TALENT": 1 - wide(t_cls, "auc"),
        "TabArena": arena_err("TabArena", "1 - AUC"),
        "BeyondArena": arena_err("BeyondArena", "1 - AUC"),
    },
    "RMSE": {
        "SRBench, real": wide(sr[sr.dataset.map(real)], "rmse_test"),
        "TALENT": wide(t_reg, "rmse"),
        "TabArena": arena_err("TabArena", "rmse"),
        "BeyondArena": arena_err("BeyondArena", "rmse"),
    },
}
BCOL = {
    "OpenML/Weka": "#8a8a8a",
    "SRBench, real": "#8a8a8a",
    "TALENT": PAL[3],
    "TabArena": PAL[1],
    "BeyondArena": PAL[0],
}

# ------------------------------------------------------------ gains across benchmarks
fig, axes = plt.subplots(1, 3, figsize=(10, 6.2), constrained_layout=True)
for ax, (panel, benches) in zip(axes, ERR.items()):
    for b, (bench, err) in enumerate(benches.items()):
        off = (b - (len(benches) - 1) / 2) * 0.19
        label = f"{bench} (n={len(err)})"
        for i, f in enumerate(MODERN):
            if f not in err or err[f].notna().sum() == 0:
                continue
            q = ratio(err, f).quantile([0.25, 0.5, 0.75]).to_numpy()
            ax.plot(q[[0, 2]], [i + off] * 2, color=BCOL[bench], lw=3, alpha=0.45)
            ax.plot(q[1], i + off, "o", color=BCOL[bench], ms=6.5, label=label)
            label = None
    ax.axvline(1, color=TXT, lw=1)
    ratio_axis(ax, 1 / 8, 1.5)
    ax.set_yticks(range(len(MODERN)), MODERN if ax is axes[0] else [""] * len(MODERN))
    ax.set_ylim(len(MODERN) - 0.5, -0.5)
    for i in range(len(MODERN) - 1):
        ax.axhline(i + 0.5, color=GRID, lw=0.8)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title(panel, loc="left", fontsize=11, color=TXT)
    ax.set_xlabel("error ÷ linear's (log scale)", color=TXT2, fontsize=9)
    ax.legend(
        frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(-0.02, -0.11)
    )
fig.savefig(POST / "bench-gains.png", dpi=110, bbox_inches="tight")

for panel, benches in ERR.items():
    show(
        f"Error ratio, {panel}",
        {
            f"{b} ({len(e)})": {
                f: cell_ratio(ratio(e, f)) if f in e and e[f].notna().any() else "—"
                for f in MODERN
            }
            for b, e in benches.items()
        },
    )
show(
    "Error ratio, all tasks, primary metric",
    {
        f"{b} {c}": {
            f: cell_ratio(ratio(arena_err(b, config=c), f))
            for f in MODERN
            if f in arena_err(b, config=c)
        }
        for b in ["TabArena", "BeyondArena"]
        for c in ["default", "tuned"]
    },
)
PTS = {
    "TALENT accuracy": wide(t_cls, "accuracy"),
    "TALENT AUC": wide(t_cls, "auc"),
    "TabArena AUC": 1 - ERR["Ranking error (1 − AUC)"]["TabArena"],
    "BeyondArena AUC": 1 - ERR["Ranking error (1 − AUC)"]["BeyondArena"],
}
show(
    "Gains in points",
    {
        k: {
            f: cell_points(points(s, f))
            for f in MODERN
            if f in s and s[f].notna().any()
        }
        for k, s in PTS.items()
    },
)
for f in ["random forest", "CatBoost", "TabPFN-3.5"]:
    d = points(PTS["TALENT accuracy"], f)
    print(
        f"TALENT accuracy, {f}: quartiles {d.quantile([0.25, 0.5, 0.75]).round(1).tolist()},",
        f"share gaining at least 2 points {(d >= 2).mean():.2f}, n={len(d)}",
    )
weka_acc = wide(weka, "accuracy")
print(
    "Weka accuracy, random forest: share gaining at least 2 points",
    round((points(weka_acc, "random forest") >= 2).mean(), 2),
)

# ------------------------------------------------------------ tuning
show(
    "Tuned error over the same family's default error",
    {
        b: {
            f: cell_ratio((p.tuned / p.default).dropna())
            for f in ["linear"] + MODERN[:-1]
            if len(
                p := arena[(arena.benchmark == b) & (arena.family == f)].pivot(
                    index="dataset", columns="config", values="error"
                )
            )
        }
        for b in ["TabArena", "BeyondArena"]
    },
)

for b in ["TabArena", "BeyondArena"]:
    d, t = arena_err(b, config="default"), arena_err(b)
    lin_gain = t.linear / d.linear
    print(
        f"{b}: tuned/default linear error, 10th percentile {lin_gain.quantile(0.1):.2f};",
        "CatBoost vs linear, both default",
        f"{ratio(d, 'CatBoost').median():.2f}, both tuned {ratio(t, 'CatBoost').median():.2f},",
        f"only CatBoost tuned {(t.CatBoost / d.linear).median():.2f}",
    )

# ------------------------------------------------------------ size and split regime
SIZES = [0, 1_000, 10_000, 100_000, 10**9]
SIZE_NAMES = ["≤ 1,000", "1,001–10,000", "10,001–100,000", "> 100,000"]
beyond = arena_err("BeyondArena")
info = (
    arena[arena.benchmark == "BeyondArena"]
    .drop_duplicates("dataset")
    .set_index("dataset")
)
size = pd.cut(info.n_train, SIZES, labels=SIZE_NAMES)
FAMS = ["random forest", "XGBoost", "LightGBM", "CatBoost", "TabM", "TabPFN-3.5"]
show(
    "BeyondArena by training rows, tuned",
    {
        f"{s} ({(size == s).sum()})": {
            f: cell_ratio(ratio(beyond[size.reindex(beyond.index) == s], f))
            for f in FAMS
        }
        for s in SIZE_NAMES
    },
)
show(
    "BeyondArena by split regime, tuned",
    {
        f"{name} ({(info.split_type == k).sum()})": {
            f: cell_ratio(ratio(beyond[info.split_type.reindex(beyond.index) == k], f))
            for f in FAMS
        }
        for k, name in SPLIT_NAMES.items()
    },
)
show(
    "BeyondArena, median training rows by split regime",
    {"rows": info.groupby("split_type").n_train.median()},
)

fig, axes = plt.subplots(
    1, 2, figsize=(11.5, 4.8), constrained_layout=True, sharey=True
)
for ax, f, col in zip(axes, ["CatBoost", "TabPFN-3.5"], [PAL[0], PAL[1]]):
    r = ratio(beyond, f)
    n = info.n_train.reindex(r.index)
    lo, hi = 1 / 8, 2
    ax.scatter(n, r.clip(lo, hi), s=16, color=col, alpha=0.55, lw=0)
    for a, b in zip(SIZES[:-1], SIZES[1:]):
        k = (n > a) & (n <= b)
        x = [max(a, 90), min(b, 1.3e6)]
        ax.plot(x, [r[k].median()] * 2, color=TXT, lw=2.5, solid_capstyle="butt")
        ax.text(
            np.sqrt(x[0] * x[1]),
            2 ** (np.log2(hi) - 0.12),
            f"{r[k].median():.2f}×",
            ha="center",
            va="center",
            fontsize=9.5,
            color=TXT,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
        )
    ax.axhline(1, color=TXT, lw=1)
    ax.set_xscale("log")
    ratio_axis(ax, lo, hi, axis="y")
    ax.set_xlim(90, 1.3e6)
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("training rows (log scale)", color=TXT2)
    ax.set_title(f"{f} vs tuned linear", loc="left", fontsize=11, color=TXT)
    out = int(((r < lo) | (r > hi)).sum())
    if out:
        ax.text(
            0,
            -0.2,
            f"{out} value(s) past the axis limits drawn at the edge",
            transform=ax.transAxes,
            fontsize=7.5,
            color=TXT2,
        )
axes[0].set_ylabel("error ÷ linear's (log scale; up = better)", color=TXT2)
fig.savefig(POST / "size-gains.png", dpi=110, bbox_inches="tight")

# ------------------------------------------------------------ a weak baseline (TabZilla)


def key(name):
    name = re.sub(r"^openml__|__\d+$", "", name).lower()
    return re.sub(r"[^a-z0-9]", "", name)


zd = zilla[zilla.config == "default"].assign(key=lambda d: d.dataset.map(key))
wd = weka.assign(key=weka.dataset.map(key))
zd, wd = (d.drop_duplicates(["key", "family"]) for d in (zd, wd))
meta = zd.drop_duplicates("key").set_index("key")
wmeta = wd.drop_duplicates("key").set_index("key")
same = meta.join(wmeta[["n_rows", "n_classes"]].add_suffix("_weka"), how="inner")
same = same[
    ((same.n_rows - same.n_rows_weka).abs() <= 0.01 * same.n_rows_weka + 2)
    & (same.n_classes == same.n_classes_weka)
]
j = (
    pd.DataFrame(
        {
            "own": 1 - wide(zd, "accuracy", "key").linear,
            "xgb": 1 - wide(zd, "accuracy", "key").XGBoost,
            "weka": 1 - wide(wd, "accuracy", "key").linear,
        }
    )
    .loc[same.index]
    .dropna()
)
j = j[(j.own > EPS) & (j.weka > EPS)]
cat = same.n_categorical.reindex(j.index) > 0
show(
    "XGBoost (TabZilla default) against two logistic baselines, same datasets",
    {
        f"{n} ({k.sum()})": {
            "vs TabZilla's logistic": cell_ratio((j.xgb / j.own)[k]),
            "vs Weka's logistic": cell_ratio((j.xgb / j.weka)[k]),
            "TabZilla's logistic vs Weka's": cell_ratio((j.own / j.weka)[k]),
        }
        for n, k in [
            ("all", cat | ~cat),
            ("with categorical columns", cat),
            ("numeric only", ~cat),
        ]
    },
)
for d in ["tictactoe"]:
    print(d, "accuracy:", (1 - j.loc[d]).round(3).to_dict())

# ------------------------------------------------------------ Weka, metric by metric
WCOL = dict(zip(WEKA, PAL))
pc = {
    m: wide(weka, m)
    for m in ["auc", "accuracy", "f1", "precision", "recall", "log_loss", "brier"]
}
RATIOS = {
    "ranking error (1 − AUC)": 1 - pc["auc"],
    "error rate (1 − accuracy)": 1 - pc["accuracy"],
    "log loss": pc["log_loss"],
    "Brier score": pc["brier"],
}
tab = {f: {} for f in WEKA}
for m in ["auc", "accuracy", "f1", "precision", "recall"]:
    for f in WEKA:
        tab[f][f"{m}, points"] = cell_points(points(pc[m], f))
for name, e in RATIOS.items():
    for f in WEKA:
        tab[f][f"{name}, ratio"] = cell_ratio(ratio(e, f))
show("Weka", tab)
fr = {m: wide(friedman, m) for m in ["accuracy", "auc"]}
al = {m: wide(weka_all, m) for m in ["accuracy", "auc"]}
show(
    "Weka forest: Friedman sets, the others, and pooled",
    {
        name: {
            "n": len(p["accuracy"]),
            "accuracy, points": cell_points(points(p["accuracy"], "random forest")),
            "error ratio": cell_ratio(ratio(1 - p["accuracy"], "random forest")),
            "AUC, points": cell_points(points(p["auc"], "random forest")),
            "ranking error ratio": cell_ratio(ratio(1 - p["auc"], "random forest")),
        }
        for name, p in [("others", pc), ("Friedman", fr), ("pooled", al)]
    },
)

fig, axes = plt.subplots(4, 2, figsize=(13, 12), constrained_layout=True)
ROWS = [
    ("ROC-AUC", "auc", "ranking error (1 − AUC)"),
    ("Accuracy", "accuracy", "error rate (1 − accuracy)"),
    ("Log loss", None, "log loss"),
    ("Brier score", None, "Brier score"),
]
for i, (title, score, err) in enumerate(ROWS):
    r = [ratio(RATIOS[err], f) for f in WEKA]
    if score:
        left, clip = [points(pc[score], f) for f in WEKA], (-30, 30)
        head, fmt = f"{title}: change in points", lambda v: f"{signed(v)} pts"
    else:
        left, clip = [100 * (1 - x) for x in r], (-100, 100)
        head, fmt = f"{title}: % reduction", lambda v: f"{signed(v)}%"
    boxdots(axes[i, 0], left, WEKA, WCOL, head, clip, fmt)
    boxdots(
        axes[i, 1],
        r,
        WEKA,
        WCOL,
        f"{err[0].upper() + err[1:]}: ratio to logistic, log scale",
        (1 / 8, 8),
        lambda v: f"{v:.2f}×",
        log=True,
    )
    axes[i, 1].set_yticklabels([])
fig.savefig(POST / "cls-gains.png", dpi=105, bbox_inches="tight")

print(
    "\nWeka datasets",
    weka.dataset.nunique(),
    "| binary share",
    round((weka.groupby("dataset").n_classes.first() == 2).mean(), 3),
    "| median rows",
    int(weka.groupby("dataset").n_rows.first().median()),
)
print("logistic medians", {m: round(pc[m].linear.median(), 3) for m in pc})
print("logistic error-free datasets:", int((1 - pc["accuracy"].linear <= EPS).sum()))
print("logistic AUC-perfect datasets:", int((1 - pc["auc"].linear <= EPS).sum()))

auc = pc["auc"]
g = pd.DataFrame(
    {
        "gain": points(auc, "random forest"),
        "ratio": ratio(1 - auc, "random forest"),
        "bin": pd.cut(auc.linear, [0, 0.7, 0.8, 0.9, 0.95, 1.0001]),
    }
).dropna(subset=["gain"])
by = g.groupby("bin", observed=True)
show(
    "Weka forest by logistic AUC",
    {
        "n": by.size(),
        "points": by.gain.median().round(1),
        "ratio": by.ratio.median().round(2),
        "win": by.gain.apply(lambda x: (x > 0).mean()).round(2),
    },
)
ll = pc["log_loss"]
print(
    "share with log loss > 1:", {f: round((ll[f].dropna() > 1).mean(), 3) for f in ll}
)
ad = ll[["random forest", "AdaBoost (J48 trees)"]].dropna()
print("shared forest/AdaBoost:", len(ad), {f: round((ad[f] > 1).mean(), 3) for f in ad})
shared = pc["accuracy"][["linear", "random forest", "AdaBoost (J48 trees)"]].dropna()
print(
    "accuracy points there:",
    {f: round(points(shared, f).median(), 1) for f in shared if f != "linear"},
)

# ------------------------------------------------------------ SRBench
RCOL = dict(zip(SR_FAMS, PAL))
pr = {m: wide(sr, m) for m in ["rmse_test", "mae_test", "r2_test"]}
isreal = real.reindex(pr["r2_test"].index).astype(bool)
for name, k in [("real", isreal), ("synthetic", ~isreal)]:
    show(
        f"SRBench {name} ({k.sum()})",
        {
            f: {
                "RMSE": cell_ratio(ratio(pr["rmse_test"][k], f)),
                "MAE": cell_ratio(ratio(pr["mae_test"][k], f)),
                "R², points": cell_points(points(pr["r2_test"][k], f)),
            }
            for f in SR_FAMS
        },
    )
print(
    "linear R² median real / synthetic",
    round(pr["r2_test"].linear[isreal].median(), 3),
    round(pr["r2_test"].linear[~isreal].median(), 3),
    "| pooled XGBoost RMSE ratio",
    round(ratio(pr["rmse_test"], "XGBoost").median(), 2),
)
fig, axes = plt.subplots(2, 2, figsize=(13, 8.6), constrained_layout=True)
for i, (m, title) in enumerate([("rmse_test", "RMSE"), ("mae_test", "MAE")]):
    names, sers, cols = [], [], {}
    for f in SR_FAMS:
        for kind, k in [("real", isreal), ("synthetic", ~isreal)]:
            names.append(f"{f} · {kind}")
            sers.append(ratio(pr[m][k], f))
            cols[names[-1]] = RCOL[f]
    pct = [100 * (1 - s) for s in sers]
    boxdots(
        axes[i, 0],
        pct,
        names,
        cols,
        f"{title}: % reduction",
        (-100, 100),
        lambda v: f"{signed(v)}%",
    )
    boxdots(
        axes[i, 1],
        sers,
        names,
        cols,
        f"{title}: ratio to linear, log scale",
        (1 / 8, 8),
        lambda v: f"{v:.2f}×",
        log=True,
    )
    axes[i, 1].set_yticklabels([])
fig.savefig(POST / "reg-gains.png", dpi=105, bbox_inches="tight")

# ------------------------------------------------------------ dataset counts
sets = {
    "Weka": weka_all.dataset,
    "TALENT": talent.dataset,
    "TabZilla": zilla.dataset,
    "TabArena": arena[arena.benchmark == "TabArena"].dataset,
    "BeyondArena": arena[arena.benchmark == "BeyondArena"].dataset,
    "SRBench": sr.dataset.str.replace(r"^\d+_", "", regex=True),
}
keys = {k: set(v.map(key)) for k, v in sets.items()}
print("\ndatasets", {k: v.nunique() for k, v in sets.items()})
print("distinct names over all six:", len(set().union(*keys.values())))
print(
    "TabArena names also in BeyondArena:", len(keys["TabArena"] & keys["BeyondArena"])
)
lin = wide(t_reg, "r2").linear
print(
    "TALENT least squares with R² below -1000:",
    int((lin < -1000).sum()),
    "of",
    len(lin),
)
med = {
    "Weka": weka.drop_duplicates("dataset").n_rows,
    "TALENT": talent.drop_duplicates("dataset").n_rows,
    "TabZilla": zilla.drop_duplicates("dataset").n_rows,
    "TabArena": arena[arena.benchmark == "TabArena"].drop_duplicates("dataset").n_rows,
    "BeyondArena": info.n_rows,
    "SRBench": sr.drop_duplicates("dataset").nsamples,
}
print("median rows", {k: int(v.median()) for k, v in med.items()})
print("TALENT tasks", talent.drop_duplicates("dataset").task.value_counts().to_dict())
print(
    arena.drop_duplicates(["benchmark", "dataset"])
    .groupby("benchmark")
    .metric.value_counts()
)
