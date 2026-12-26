"""Read the cached benchmark and set the two sides of each pair against each other."""

from pathlib import Path

import pandas as pd

from .evaluate import paired, verdict

CACHE = Path(__file__).resolve().parents[2] / "cache"
DATA = ("diabetes", "concrete", "cancer", "biodegradation")
FAMILIES = ("L1", "L2", "tree")


def load():
    return pd.read_csv(CACHE / "cells.csv"), pd.read_csv(CACHE / "timing.csv")


def compare(cells, metric, side="bayes", against="penalised", other=None):
    """`side` minus `against` on the same splits, for every data set, family and size.

    `other` names the opponent's column when it differs, such as a tuned threshold.
    Percentages are of the opponent's average.
    """
    keys = ["data", "family", "n_index", "repeat", "fold"]
    c = cells.assign(n_index=cells.n.where(~cells.full, 10**6))
    a = c[c.side == side].set_index(keys)
    b = c[c.side == against].set_index(keys)[other or metric]
    both = a[[metric, "n", "full"]].join(b.rename("b"), how="inner")
    rows = []
    for (data, family, _), g in both.groupby(level=[0, 1, 2]):
        if g[metric].isna().any() or g.b.isna().any():
            continue
        mean, lo, hi = paired(g[metric] - g.b)
        base = g.b.mean()
        rows.append(
            dict(
                data=data, family=family, n=int(g.n.mean()), full=bool(g.full.all()),
                before=base, after=g[metric].mean(), diff=mean, lo=lo, hi=hi,
                verdict=verdict(lo, hi), pct=100 * mean / base, pct_lo=100 * lo / base,
                pct_hi=100 * hi / base, splits=len(g),
            )
        )  # fmt: skip
    out = pd.DataFrame(rows)
    out["data"] = pd.Categorical(out.data, DATA)
    out["family"] = pd.Categorical(out.family, FAMILIES)
    return out.sort_values(["family", "data", "n"], ignore_index=True)
