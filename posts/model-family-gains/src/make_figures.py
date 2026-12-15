"""Draw the post's figures and print every number it quotes.

Reads the two per-dataset tables in ../data and writes the PNGs next to index.qmd.

    uv run --no-project --with pandas==3.1.2,matplotlib==3.11.2,tabulate python src/make_figures.py

The committed PNGs were drawn with those pinned versions.

Conventions:
- every difference is challenger minus baseline, signed so that positive = better;
- higher-is-better metrics (AUC, accuracy, F1, precision, recall, R^2): points (x100);
- accuracy also as error-rate reduction, (e_base - e) / e_base;
- lower-is-better metrics (log loss, Brier, RMSE, MAE): % reduction, (m_base - m) / m_base;
- median over datasets, 95% bootstrap interval for that median (datasets resampled),
  and the share of datasets where the challenger is strictly better.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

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

CLS_BASE = "logistic"
CLS = [
    "random forest",
    "LogitBoost (stumps)",
    "AdaBoost (J48 trees)",
    "neural net (MLP)",
]
REG_NAMES = {
    "Linear": "linear regression",
    "RandomForest": "random forest",
    "XGB": "XGBoost",
    "LGBM": "LightGBM",
    "MLP": "MLP",
}
REG_BASE = REG_NAMES["Linear"]
REG = [REG_NAMES[k] for k in ["RandomForest", "XGB", "LGBM", "MLP"]]
CCOL = dict(zip(CLS, PAL))
RCOL = dict(zip(REG, PAL))

cls = pd.read_csv(POST / "data" / "openml_weka.csv")
reg = pd.read_csv(POST / "data" / "srbench.csv")
reg["family"] = reg.algorithm.map(REG_NAMES)


def signed(x):
    """One-decimal signed number without a negative zero."""
    return f"{round(float(x), 1) + 0.0:+.1f}"


def wide(df, index, col):
    return df.pivot_table(index=index, columns="family", values=col, aggfunc="first")


def diff(p, base, fam, kind):
    if kind == "pts":
        d = 100 * (p[fam] - p[base])
    elif kind == "er":
        e0, e1 = 1 - p[base], 1 - p[fam]
        d = 100 * (e0 - e1) / e0.where(e0 > 1e-9)
    else:
        d = 100 * (p[base] - p[fam]) / p[base].where(p[base] > 1e-9)
    return d.dropna()


def boot_ci(x, n=5000, seed=0):
    rng = np.random.default_rng(seed)
    x = np.asarray(x)
    return np.percentile(np.median(rng.choice(x, (n, len(x))), axis=1), [2.5, 97.5])


def boxdots(ax, series, names, cols, title, clip, unit):
    vals = [s.to_numpy() for s in series]
    shown = [np.clip(v, *clip) for v in vals]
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
    for i, (v, n, patch) in enumerate(zip(shown, names, bp["boxes"]), start=1):
        patch.set_facecolor(cols[n])
        patch.set_alpha(0.3)
        ax.scatter(
            v,
            i + rng.uniform(-0.22, 0.22, len(v)),
            s=5,
            color=cols[n],
            alpha=0.55,
            lw=0,
            zorder=3,
        )
        raw = vals[i - 1]
        ax.text(
            1.01,
            i,
            f"{signed(np.median(raw))}{unit}\nn={len(raw)}",
            transform=ax.get_yaxis_transform(),
            ha="left",
            va="center",
            fontsize=8,
            color=TXT,
        )
    ax.axvline(0, color=TXT, lw=1)
    ax.set_yticks(range(1, len(names) + 1), names)
    ax.invert_yaxis()
    ax.set_title(title, loc="left", fontsize=10.5, color=TXT)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    span = clip[1] - clip[0]
    ax.set_xlim(clip[0] - 0.03 * span, clip[1] + 0.03 * span)
    n_out = sum(int(((v < clip[0]) | (v > clip[1])).sum()) for v in vals)
    if n_out:
        ax.text(
            0,
            -0.17,
            f"{n_out} value(s) outside [{clip[0]:g}, {clip[1]:g}] drawn at the edge",
            transform=ax.transAxes,
            fontsize=7.5,
            color=TXT2,
        )


def ecdf(ax, series, names, cols, title, clip, ls="-", label=True):
    for s, n in zip(series, names):
        x = np.sort(np.clip(s.to_numpy(), *clip))
        ax.step(
            x,
            np.arange(1, len(x) + 1) / len(x),
            where="post",
            color=cols[n],
            lw=2 if ls == "-" else 1.4,
            ls=ls,
            label=n if label else None,
        )
    ax.axvline(0, color=TXT, lw=1)
    for q in (0.25, 0.5, 0.75):
        ax.axhline(q, color=GRID, lw=0.8, zorder=0)
    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0", ".25", ".5", ".75", "1"])
    ax.set_ylabel("share of datasets ≤ x", fontsize=8.5, color=TXT2)
    ax.set_title(title, loc="left", fontsize=10.5, color=TXT)
    span = clip[1] - clip[0]
    ax.set_xlim(clip[0] - 0.03 * span, clip[1] + 0.03 * span)


rows = []


def record(source, label, fams, fam_diffs):
    for f, s in zip(fams, fam_diffs):
        lo, hi = boot_ci(s)
        rows.append(
            {
                "source": source,
                "comparison": label,
                "family": f,
                "n": len(s),
                "median": np.median(s),
                "ci_lo": lo,
                "ci_hi": hi,
                "win": (s > 0).mean(),
            }
        )


# ---------------------------------------------------------------- classification
pc = {
    m: wide(cls, "data_name", m)
    for m in ["auc", "accuracy", "f1", "precision", "recall", "log_loss", "brier"]
}
n_cls = cls.data_name.nunique()
CDIF = [
    ("auc", "pts", "ROC-AUC: change in points", (-30, 30)),
    ("accuracy", "pts", "Accuracy: change in points", (-30, 30)),
    ("accuracy", "er", "Accuracy: error-rate reduction %", (-100, 100)),
    ("f1", "pts", "F1: change in points", (-30, 30)),
    ("precision", "pts", "Precision: change in points", (-30, 30)),
    ("recall", "pts", "Recall: change in points", (-30, 30)),
    ("log_loss", "rel", "Log loss: reduction %", (-100, 100)),
    ("brier", "rel", "Brier score: reduction %", (-100, 100)),
]
cser = {}
for m, kind, t, clip in CDIF:
    cser[t] = [diff(pc[m], CLS_BASE, f, kind) for f in CLS]
    record("OpenML", t, CLS, cser[t])

SHOW = [
    "ROC-AUC: change in points",
    "Accuracy: error-rate reduction %",
    "F1: change in points",
    "Log loss: reduction %",
]
fig, axes = plt.subplots(
    len(SHOW),
    2,
    figsize=(12.5, 3.0 * len(SHOW)),
    constrained_layout=True,
    gridspec_kw={"width_ratios": [1.2, 1]},
)
for i, t in enumerate(SHOW):
    _, kind, _, clip = next(c for c in CDIF if c[2] == t)
    unit = " pts" if kind == "pts" else "%"
    boxdots(axes[i, 0], cser[t], CLS, CCOL, t + " (positive = better)", clip, unit)
    ecdf(axes[i, 1], cser[t], CLS, CCOL, t + ", ECDF", clip)
h, lab = axes[0, 1].get_legend_handles_labels()
fig.legend(
    h, lab, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.03)
)
fig.savefig(POST / "cls-gains.png", dpi=105, bbox_inches="tight")

fig, axes = plt.subplots(1, 2, figsize=(11, 5.4), constrained_layout=True)
for ax, (m, title, lower, lim) in zip(
    axes,
    [
        ("auc", "ROC-AUC ↑: dots above the line, challenger better", False, (0.4, 1.0)),
        (
            "err",
            "Error rate ↓ (symlog, linear below 1%): dots below the line, challenger better",
            True,
            (0, 0.6),
        ),
    ],
):
    p = 1 - pc["accuracy"] if m == "err" else pc[m]
    for f in CLS:
        q = p[[CLS_BASE, f]].dropna()
        ax.scatter(q[CLS_BASE], q[f], s=7, color=CCOL[f], alpha=0.5, lw=0, label=f)
    ax.plot(lim, lim, color=TXT, lw=1)
    ax.set_xlim(*lim)
    ax.set_ylim(*lim)
    pairs = pd.concat(
        [p[[CLS_BASE, f]].dropna().set_axis(["x", "y"], axis=1) for f in CLS]
    )
    hidden = int(((pairs < lim[0]) | (pairs > lim[1])).any(axis=1).sum())
    if hidden:
        ax.text(
            0,
            -0.13,
            f"{hidden} dataset-challenger pair(s) outside the axes are not drawn",
            transform=ax.transAxes,
            fontsize=7.5,
            color=TXT2,
        )
    if m == "err":
        ax.set_xscale("symlog", linthresh=0.01)
        ax.set_yscale("symlog", linthresh=0.01)
    ax.set_aspect("equal")
    ax.set_xlabel("logistic", color=TXT2)
    ax.set_ylabel("challenger", color=TXT2)
    ax.set_title(title, loc="left", fontsize=10.5, color=TXT)
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
h, lab = axes[0].get_legend_handles_labels()
fig.legend(
    h,
    lab,
    loc="lower center",
    ncol=4,
    frameon=False,
    bbox_to_anchor=(0.5, -0.07),
    markerscale=3,
)
fig.savefig(POST / "cls-scatter.png", dpi=110, bbox_inches="tight")

# ---------------------------------------------------------------- regression
pr = {m: wide(reg, "dataset", m) for m in ["rmse_test", "mae_test", "r2_test"]}
real = (
    reg.drop_duplicates("dataset").set_index("dataset").synthetic.map(lambda v: not v)
)
n_reg, n_real = len(real), int(real.sum())
RDIF = [
    ("rmse_test", "rel", "RMSE: reduction %", (-100, 100)),
    ("mae_test", "rel", "MAE: reduction %", (-100, 100)),
    ("r2_test", "pts", "R²: change in points", (-50, 100)),
]
rser = {}
for m, kind, t, clip in RDIF:
    fam_diffs = [diff(pr[m], REG_BASE, f, kind) for f in REG]
    is_real = [real.reindex(s.index).astype(bool).to_numpy() for s in fam_diffs]
    rser[t] = (
        [s[k] for s, k in zip(fam_diffs, is_real)],
        [s[~k] for s, k in zip(fam_diffs, is_real)],
    )
    record(f"SRBench real ({n_real})", t, REG, rser[t][0])
    record(f"SRBench synthetic ({n_reg - n_real})", t, REG, rser[t][1])

fig, axes = plt.subplots(
    2,
    2,
    figsize=(12.5, 8.6),
    constrained_layout=True,
    gridspec_kw={"width_ratios": [1.2, 1]},
)
for i, t in enumerate(["RMSE: reduction %", "MAE: reduction %"]):
    real_s, syn_s = rser[t]
    names, sers, cols = [], [], {}
    for f, a, b in zip(REG, real_s, syn_s):
        names += [f"{f} · real", f"{f} · synthetic"]
        sers += [a, b]
        cols[f"{f} · real"] = cols[f"{f} · synthetic"] = RCOL[f]
    boxdots(
        axes[i, 0],
        sers,
        names,
        cols,
        t + " vs Linear (positive = better)",
        (-100, 100),
        "%",
    )
    ecdf(
        axes[i, 1],
        real_s,
        REG,
        RCOL,
        t + ", ECDF: solid real, dashed synthetic",
        (-100, 100),
    )
    ecdf(
        axes[i, 1],
        syn_s,
        REG,
        RCOL,
        t + ", ECDF: solid real, dashed synthetic",
        (-100, 100),
        ls="--",
        label=False,
    )
h, lab = axes[0, 1].get_legend_handles_labels()
fig.legend(
    h, lab, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.04)
)
fig.savefig(POST / "reg-gains.png", dpi=105, bbox_inches="tight")

# ---------------------------------------------------------------- numbers quoted in the post
s = pd.DataFrame(rows)
s["cell"] = s.apply(
    lambda q: (
        f"{signed(q['median'])} [{signed(q.ci_lo)}, {signed(q.ci_hi)}] · {q.win:.0%}"
    ),
    axis=1,
)
for src in s.source.unique():
    t = s[s.source == src].pivot_table(
        index="comparison", columns="family", values="cell", aggfunc="first", sort=False
    )
    print(f"\n### {src}\n" + t.to_markdown())
print(
    "\nclassification datasets",
    n_cls,
    "| binary share",
    round((cls.groupby("data_name").n_classes.first() == 2).mean(), 3),
    "| median rows",
    int(cls.groupby("data_name").n_rows.first().median()),
)
print(
    "pairs per family",
    {f: int(pc["auc"][[CLS_BASE, f]].dropna().shape[0]) for f in CLS},
)
print("logistic medians", {m: round(pc[m][CLS_BASE].median(), 3) for m in pc})
print("regression datasets", n_reg, "real", n_real)
print(
    "linear R² median real / synthetic",
    round(pr["r2_test"][REG_BASE][real].median(), 3),
    round(pr["r2_test"][REG_BASE][~real].median(), 3),
)

# random forest vs logistic, by logistic's AUC and by logistic's error rate
auc_gain = 100 * (pc["auc"]["random forest"] - pc["auc"][CLS_BASE])
by_auc = pd.cut(pc["auc"][CLS_BASE], [0, 0.7, 0.8, 0.9, 0.95, 1.0001])
t = (
    pd.DataFrame({"gain": auc_gain, "bin": by_auc})
    .dropna()
    .groupby("bin", observed=True)
    .gain
)
print(
    "\nforest AUC gain by logistic AUC\n"
    + pd.DataFrame(
        {
            "n": t.size(),
            "median": t.median().round(1),
            "win": t.apply(lambda x: (x > 0).mean()).round(2),
        }
    ).to_markdown()
)
e0 = 1 - pc["accuracy"][CLS_BASE]
e1 = 1 - pc["accuracy"]["random forest"]
# keep datasets where logistic makes no errors in the counts and points; error-rate
# reduction is undefined there, so only its median skips them
t = pd.DataFrame(
    {
        "pts": 100 * (e0 - e1),
        "er": 100 * (e0 - e1) / e0.where(e0 > 0),
        "bin": pd.cut(e0, [-1e-9, 0.02, 0.05, 0.1, 0.2, 1]),
    }
).dropna(subset=["pts"])
g = t.groupby("bin", observed=True)
print(
    "\nforest accuracy gain by logistic error\n"
    + pd.DataFrame(
        {
            "n": g.size(),
            "pts_median": g.pts.median().round(1),
            "er_n": g.er.count(),
            "er_median": g.er.median().round(1),
        }
    ).to_markdown()
)
ll = pc["log_loss"]
print(
    "\nshare of datasets with log loss > 1:",
    {f: round((ll[f].dropna() > 1).mean(), 3) for f in [CLS_BASE] + CLS},
)

# head-to-head on shared datasets, and the pooled regression medians quoted in the text
shared = pc["accuracy"][[CLS_BASE, "random forest", "AdaBoost (J48 trees)"]].dropna()
print(
    "\nshared forest/AdaBoost datasets",
    len(shared),
    "accuracy gain medians:",
    {
        f: round(100 * (shared[f] - shared[CLS_BASE]).median(), 1)
        for f in ["random forest", "AdaBoost (J48 trees)"]
    },
)
print(
    "logistic error-free datasets dropped from error-rate reduction:",
    int((1 - pc["accuracy"][CLS_BASE] <= 1e-9).sum()),
)
pooled = {
    f: round(np.median(diff(pr["rmse_test"], REG_BASE, f, "rel")), 1) for f in REG
}
print("pooled (all 122) RMSE reduction medians:", pooled)
ad = pc["log_loss"][["random forest", "AdaBoost (J48 trees)"]].dropna()
print(
    "log loss > 1 on the shared forest/AdaBoost datasets:",
    len(ad),
    {f: round((ad[f] > 1).mean(), 3) for f in ad},
)
