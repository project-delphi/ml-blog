"""Part 8: the series' advice, applied all at once to the Adult income data.

Three input pipelines feed the same three models as the earlier parts, on the
same five seeds; a fourth row changes only the decision threshold:

- ``naive``: the seven categorical columns as integer codes in alphabetical
  order, 0 upwards and unscaled, the four numeric columns raw, and a
  threshold of 0.5. What a model gets when nobody chooses.
- ``default``: one-hot categories and standardised numbers (Parts 2 and 4).
- ``careful``: one-hot categories and cubic splines on all four numbers, so a
  linear model can bend (Part 4's best-scoring encoding). The capital columns
  are splined as they come, not logged first. In a trial run, logging them
  instead lowered F1 for logistic regression and the MLP; Part 4 found the
  log changes what a model believes about large gains, not its F1.
- ``tuned``: the ``careful`` model, with the threshold chosen on the
  validation rows to maximise F1 (Part 6).

Writes ``cache/head_to_head_scores.csv`` (the test scorecard, with confusion
counts) and ``cache/head_to_head_curves.csv.gz`` (validation loss per epoch
or round).

Run from series/variable-encoding/python as
``.venv-variable-encoding/bin/python -m vencoding.runs.head_to_head``;
``--seeds 0`` runs one seed and writes nothing.
"""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from .. import encoders as E
from .. import metrics as M
from .. import train as T
from ..data import ADULT_CAT, ADULT_NUM, adult
from .common import SEEDS, save

CAT, NUM = ADULT_CAT, ADULT_NUM
MODELS = ["logistic", "mlp", "gbdt"]
TRAINED = ["naive", "default", "careful"]
PIPELINES = ["naive", "default", "careful", "tuned"]
EPOCHS = 30
THRESHOLDS = np.round(np.arange(0.05, 0.951, 0.01), 2)


def make(name: str):
    if name == "naive":
        return E.Combined(E.IntegerCode(CAT, scale=False), E.Numeric(NUM, "raw"))
    if name == "default":
        return E.Combined(E.OneHot(CAT), E.Numeric(NUM, "standard"))
    return E.Combined(E.OneHot(CAT), E.Numeric(NUM, "spline"))


def fit_one(model, X, y, tr, va, seed):
    """Train one model; return its history and validation/test probabilities."""
    Xtr, Xva, Xte = X
    if model == "gbdt":
        hist, m = T.fit_gbdt(
            Xtr, y[tr], Xva, y[va], seed=seed, score=T.binary_score_probs
        )
        return hist, m.predict_proba(Xva)[:, 1], m.predict_proba(Xte)[:, 1]
    hidden = () if model == "logistic" else (64, 32)
    net = T.mlp(Xtr.shape[1], hidden=hidden)
    hist, net = T.fit_net(
        net,
        Xtr,
        y[tr],
        Xva,
        y[va],
        epochs=EPOCHS,
        lr=1e-2 if model == "logistic" else 1e-3,
        seed=seed,
        score=T.binary_score_logits,
    )
    return (
        hist,
        T.sigmoid(T.predict(net, Xva).ravel()),
        T.sigmoid(T.predict(net, Xte).ravel()),
    )


def tune(y, p) -> float:
    """The threshold on the grid with the best F1 on these rows."""
    return float(
        THRESHOLDS[int(np.argmax([M.binary(y, p, t)["f1"] for t in THRESHOLDS]))]
    )


def main(seeds=SEEDS, write: bool = True) -> None:
    df = adult()
    y = df["income"].to_numpy()
    curves, scores = [], []
    for seed in seeds:
        tr, va, te = T.split(len(df), y, seed)
        for name in TRAINED:
            enc = make(name).fit(df.iloc[tr])
            X = [enc.transform(df.iloc[i])[0] for i in (tr, va, te)]
            for model in MODELS:
                hist, p_va, p_te = fit_one(model, X, y, tr, va, seed)
                runs = [(name, 0.5)]
                if name == "careful":
                    runs.append(("tuned", tune(y[va], p_va)))
                for run, t in runs:
                    key = {"pipeline": run, "model": model, "seed": seed}
                    if run == name:
                        curves += [{**key, **row} for row in hist]
                    s = M.binary(y[te], p_te, threshold=t)
                    scores.append(
                        {
                            **key,
                            "columns": X[0].shape[1],
                            "threshold": t,
                            "seconds": hist[-1]["seconds"],
                            **s,
                        }
                    )
                    print(
                        seed,
                        run,
                        model,
                        f"t {t:.2f} f1 {s['f1']:.3f} acc {s['accuracy']:.3f}",
                        flush=True,
                    )
    if write:
        save(pd.DataFrame(curves), "head_to_head_curves.csv.gz")
        save(pd.DataFrame(scores), "head_to_head_scores.csv")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", help="a pilot: writes nothing")
    a = ap.parse_args()
    if a.seeds is not None:
        main(a.seeds, write=False)
    else:
        main()
