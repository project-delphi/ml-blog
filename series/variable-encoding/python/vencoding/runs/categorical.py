"""Part 2: few-level categorical inputs on the Adult income data.

Five encodings of the seven categorical columns (integer codes in alphabetical
order as scikit-learn and R number them, integer codes in frequency order as
Keras numbers them, integer codes with education in its natural order,
one-hot, and dummy coding) feed three models (logistic regression, a small MLP, gradient-boosted
trees). The four numeric columns are standardised the same way every time, so
the categorical encoding is the only thing that changes. Each configuration
runs on five seeds; a seed reshuffles the train/validation/test split and the
model's initial weights.

Writes ``cache/categorical_curves.csv.gz`` (one row per epoch),
``cache/categorical_scores.csv`` (the test scorecard),
and ``cache/categorical_thresholds.csv`` (seed-0 confusion counts by threshold,
for Part 1). The widgets' six example rows are rebuilt by ``runs.widgets``.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .. import encoders as E
from .. import metrics as M
from .. import train as T
from ..data import adult
from .common import SEEDS, save

CAT = [
    "workclass",
    "education",
    "marital_status",
    "occupation",
    "relationship",
    "race",
    "sex",
]
NUM = ["age", "hours_per_week", "capital_gain", "capital_loss"]
MODELS = ["logistic", "mlp", "gbdt"]
EPOCHS = 30


def education_order(df: pd.DataFrame) -> list[str]:
    return (
        df.drop_duplicates("education")
        .sort_values("education_num")["education"]
        .tolist()
    )


def encoders(df: pd.DataFrame) -> dict:
    order = {"education": education_order(df)}
    return {
        "integer": lambda: E.Combined(E.IntegerCode(CAT), E.Numeric(NUM)),
        "integer_frequency": lambda: E.Combined(
            E.IntegerCode(CAT, by="frequency"), E.Numeric(NUM)
        ),
        "integer_ordered": lambda: E.Combined(
            E.IntegerCode(CAT, order=order), E.Numeric(NUM)
        ),
        "onehot": lambda: E.Combined(E.OneHot(CAT), E.Numeric(NUM)),
        "dummy": lambda: E.Combined(E.OneHot(CAT, drop_first=True), E.Numeric(NUM)),
    }


def fit_one(model, Xtr, ytr, Xva, yva, Xte, seed):
    if model == "gbdt":
        hist, m = T.fit_gbdt(Xtr, ytr, Xva, yva, seed=seed, score=T.binary_score_probs)
        return hist, m.predict_proba(Xte)[:, 1]
    net = T.logistic(Xtr.shape[1]) if model == "logistic" else T.mlp(Xtr.shape[1])
    lr = 1e-2 if model == "logistic" else 1e-3
    hist, net = T.fit_net(
        net,
        Xtr,
        ytr,
        Xva,
        yva,
        epochs=EPOCHS,
        lr=lr,
        seed=seed,
        score=T.binary_score_logits,
    )
    return hist, T.sigmoid(T.predict(net, Xte).ravel())


def main() -> None:
    df = adult()
    y = df["income"].to_numpy()
    curves, scores, thresholds = [], [], []
    for seed in SEEDS:
        tr, va, te = T.split(len(df), y, seed)
        for name, make in encoders(df).items():
            enc = make().fit(df.iloc[tr])
            Xtr, _ = enc.transform(df.iloc[tr])
            Xva, _ = enc.transform(df.iloc[va])
            Xte, _ = enc.transform(df.iloc[te])
            for model in MODELS:
                hist, p = fit_one(model, Xtr, y[tr], Xva, y[va], Xte, seed)
                for row in hist:
                    curves.append(
                        {"encoding": name, "model": model, "seed": seed, **row}
                    )
                s = M.binary(y[te], p)
                scores.append(
                    {
                        "encoding": name,
                        "model": model,
                        "seed": seed,
                        "columns": Xtr.shape[1],
                        "seconds": hist[-1]["seconds"],
                        # The epoch (or boosting round) with the lowest validation
                        # loss. Network histories start at epoch 0, boosting at round 1.
                        "best_epoch": int(
                            hist[int(np.argmin([r["val_loss"] for r in hist]))]["epoch"]
                        ),
                        **s,
                    }
                )
                if seed == 0 and model in ("logistic", "mlp"):
                    for t in np.round(np.arange(0.05, 0.951, 0.01), 2):
                        c = M.binary(y[te], p, threshold=t)
                        thresholds.append(
                            {
                                "encoding": name,
                                "model": model,
                                "threshold": t,
                                **{k: c[k] for k in ("tp", "fp", "fn", "tn")},
                            }
                        )
                print(seed, name, model, round(s["f1"], 4), flush=True)
    save(pd.DataFrame(curves), "categorical_curves.csv.gz")
    save(pd.DataFrame(scores), "categorical_scores.csv")
    save(pd.DataFrame(thresholds), "categorical_thresholds.csv")


EXAMPLE_ROWS = [0, 1, 2, 3, 4, 5]


if __name__ == "__main__":
    main()
