"""Part 4: numeric inputs, on the Adult income data.

Only the five numeric Adult columns go in, so the one thing that changes
between runs is how the numbers are written:

- ``raw``: as recorded (age in years, capital gain in dollars).
- ``standard``: minus the training mean, over the training standard deviation.
- ``minmax``: squeezed onto 0 to 1 by the training minimum and maximum.
- ``log``: standardised, after ``log1p`` of the two skewed capital columns.
- ``bins``: eight quantile bins per column, one-hot.
- ``spline``: eight cubic B-spline columns per column, knots at quantiles.

Writes ``cache/numeric_curves.csv.gz`` (one row per epoch or round),
``cache/numeric_scores.csv`` (the test scorecard, and the training scorecard
with a ``train_`` prefix) and ``cache/numeric_effects.csv`` (what logistic
regression learned about each column: the change in log-odds as one column
moves over a grid and the others stay at their training medians).

Run from series/variable-encoding/python as
``.venv-variable-encoding/bin/python -m vencoding.runs.numeric``;
``--seeds 0`` runs one seed and writes nothing.
"""

from __future__ import annotations

import argparse
import warnings

import numpy as np
import pandas as pd

from .. import encoders as E
from .. import metrics as M
from .. import train as T
from ..data import adult
from .common import SEEDS, save

NUM = ["age", "education_num", "hours_per_week", "capital_gain", "capital_loss"]
SKEW = ["capital_gain", "capital_loss"]
PLAIN = [c for c in NUM if c not in SKEW]
MODELS = ["logistic", "mlp", "gbdt"]
ENCODINGS = ["raw", "standard", "minmax", "log", "bins", "spline"]
EPOCHS = 30
GRID = {
    "age": np.arange(17, 91),
    "education_num": np.arange(1, 17),
    "hours_per_week": np.arange(1, 100),
    "capital_gain": np.unique(np.round(np.expm1(np.linspace(0, np.log1p(99_999), 60)))),
}


NAMES = {
    "age": "age",
    "education_num": "years of education",
    "hours_per_week": "hours a week",
    "capital_gain": "capital gain",
    "capital_loss": "capital loss",
}


def empirical(train: pd.DataFrame, c: str, min_rows: int = 30):
    """Raw log-odds of a high income at each value of ``c``, centred on its median.

    Values with fewer than ``min_rows`` training rows are dropped; capital gain
    is grouped into ranges first.
    """
    v = train[c]
    if c == "capital_gain":
        cut = pd.cut(v, [-1, 0, 2000, 4000, 7000, 10000, 20000, 100000])
        g = train.groupby(cut, observed=True).agg(
            x=(c, "median"), p=("income", "mean"), n=(c, "size")
        )
    else:
        g = train.groupby(c).agg(x=(c, "first"), p=("income", "mean"), n=(c, "size"))
    g = g[g.n >= min_rows]
    p = g.p.clip(0.005, 0.995)
    logit = np.log(p / (1 - p))
    ref = logit.iloc[np.abs(g.x.to_numpy() - v.median()).argmin()]
    return g.x.to_numpy(float), (logit - ref).to_numpy()


def make(name: str, columns=NUM):
    """A fresh encoder for one encoding of ``columns``."""
    if name == "log":
        plain = [c for c in columns if c not in SKEW]
        skew = [c for c in columns if c in SKEW]
        parts = ([E.Numeric(plain)] if plain else []) + (
            [E.Numeric(skew, "log")] if skew else []
        )
        return parts[0] if len(parts) == 1 else E.Combined(*parts)
    return E.Numeric(columns, name)


def fit_one(model, X, y, tr, va, seed):
    """Train one model; return its history, itself, and test/train probabilities."""
    Xtr, Xva, Xte = X
    if model == "gbdt":
        hist, m = T.fit_gbdt(
            Xtr, y[tr], Xva, y[va], seed=seed, score=T.binary_score_probs
        )
        return hist, m, m.predict_proba(Xtr)[:, 1], m.predict_proba(Xte)[:, 1]
    hidden = () if model == "logistic" else (64, 32)
    net = T.mlp(Xtr.shape[1], hidden=hidden)
    lr = 1e-2 if model == "logistic" else 1e-3
    hist, net = T.fit_net(
        net,
        Xtr,
        y[tr],
        Xva,
        y[va],
        epochs=EPOCHS,
        lr=lr,
        seed=seed,
        score=T.binary_score_logits,
    )
    p_tr = T.sigmoid(T.predict(net, Xtr).ravel())
    p_te = T.sigmoid(T.predict(net, Xte).ravel())
    return hist, net, p_tr, p_te


def effects(enc, net, train: pd.DataFrame) -> list[dict]:
    """Logistic regression's log-odds as each column moves, the rest at medians."""
    base = train[NUM].median()
    out = []
    for c, grid in GRID.items():
        frame = pd.DataFrame([base] * len(grid))
        frame[c] = grid
        logit = T.predict(net, enc.transform(frame)[0]).ravel()
        mid = pd.DataFrame([base])
        ref = T.predict(net, enc.transform(mid)[0]).ravel()[0]
        out += [
            {"column": c, "x": float(x), "effect": float(v - ref)}
            for x, v in zip(grid, logit)
        ]
    return out


def main(seeds=SEEDS, write: bool = True) -> None:
    warnings.filterwarnings("ignore", message=".*[Bb]ins whose width.*")
    df = adult()
    y = df["income"].to_numpy()
    curves, scores, effs = [], [], []
    for seed in seeds:
        tr, va, te = T.split(len(df), y, seed)
        for name in ENCODINGS:
            enc = make(name).fit(df.iloc[tr])
            X = [enc.transform(df.iloc[i])[0] for i in (tr, va, te)]
            for model in MODELS:
                hist, fitted, p_tr, p_te = fit_one(model, X, y, tr, va, seed)
                key = {"encoding": name, "model": model, "seed": seed}
                curves += [{**key, **row} for row in hist]
                best = int(np.argmin([r["val_loss"] for r in hist]))
                s, s_tr = M.binary(y[te], p_te), M.binary(y[tr], p_tr)
                scores.append(
                    {
                        **key,
                        "columns": X[0].shape[1],
                        "seconds": hist[-1]["seconds"],
                        "best_epoch": int(hist[best]["epoch"]),
                        "train_loss": hist[-1]["train_loss"],
                        "val_loss": hist[-1]["val_loss"],
                        **s,
                        **{f"train_{k}": v for k, v in s_tr.items()},
                    }
                )
                if model == "logistic":
                    effs += [{**key, **e} for e in effects(enc, fitted, df.iloc[tr])]
                print(seed, name, model, f"f1 {s['f1']:.3f}", flush=True)
    if write:
        save(pd.DataFrame(curves), "numeric_curves.csv.gz")
        save(pd.DataFrame(scores), "numeric_scores.csv")
        save(pd.DataFrame(effs), "numeric_effects.csv")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", help="a pilot: writes nothing")
    a = ap.parse_args()
    if a.seeds is not None:
        main(a.seeds, write=False)
    else:
        main()
