"""Part 7: encoding a number to predict, on Ames house prices.

The inputs are the same in every run: the Ames numeric columns standardised
(living area and lot area logged first, as Part 4 recommends) and the
categorical columns one-hot. What changes is how the sale price, the answer,
is written for the model to learn:

- ``raw``: dollars, fitted with squared error.
- ``standard``: dollars minus the training mean, over the training standard
  deviation; predictions are mapped back to dollars.
- ``log``: the natural log of the price; a prediction is ``exp`` of the
  model's output.
- ``log_standard``: the log, then standardised.

``smeared`` is not trained: it is the ``log_standard`` model with Duan's
smearing correction, ``exp`` of the prediction times the mean of ``exp`` of
the residuals, which turns a prediction of the typical price (the median)
into one of the average price (the mean). The linear model's residuals are
its training residuals, as Duan proposed. The MLP and the trees use their
validation residuals: a model that can bend to its training rows leaves
them residuals that say little about a new house.

Every model is scored at the epoch (networks) or round (trees) where its
validation RMSE in dollars was lowest, so an encoding that converges fast is
not then penalised for overfitting in the epochs it didn't need.

Writes ``cache/regression_curves.csv.gz`` (training loss and validation
error in dollars per epoch or round), ``cache/regression_scores.csv`` (the
test scorecard) and ``cache/regression_preds.csv.gz`` (every test
prediction, for the figures and the widget).

Run from series/variable-encoding/python as
``.venv-variable-encoding/bin/python -m vencoding.runs.regression``;
``--seeds 0`` runs one seed and writes nothing.
"""

from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd
from torch.nn import functional as F

from .. import encoders as E
from .. import train as T
from ..data import ames
from .common import SEEDS, save

CAT = [
    "Neighborhood",
    "Exterior1st",
    "CentralAir",
    "KitchenQual",
    "MSZoning",
    "BldgType",
    "HouseStyle",
]
LOGGED = ["GrLivArea", "LotArea"]
PLAIN = [
    "YearBuilt",
    "YearRemodAdd",
    "OverallQual",
    "OverallCond",
    "TotRmsAbvGrd",
    "Fireplaces",
    "GarageCars",
]
MODELS = ["linear", "mlp", "gbdt"]
TRAINED = ["raw", "standard", "log", "log_standard"]
ENCODINGS = ["raw", "standard", "log", "log_standard", "smeared"]
EPOCHS = 200
BATCH = 64
ROUNDS = 200


def inputs():
    return E.Combined(E.Numeric(PLAIN), E.Numeric(LOGGED, "log"), E.OneHot(CAT))


class Target:
    """One way of writing the price, fitted on the training prices."""

    def __init__(self, name: str):
        self.name = name

    def fit(self, price):
        v = np.log(price) if self.name.startswith("log") else np.asarray(price, float)
        self.mean, self.sd = v.mean(), v.std()
        return self

    def encode(self, price):
        v = np.log(price) if self.name.startswith("log") else np.asarray(price, float)
        if self.name in {"standard", "log_standard"}:
            v = (v - self.mean) / self.sd
        return v

    def decode(self, out):
        v = np.asarray(out, float).reshape(-1)
        if self.name in {"standard", "log_standard"}:
            v = v * self.sd + self.mean
        return np.exp(np.clip(v, -50, 50)) if self.name.startswith("log") else v


def scorecard(price, pred) -> dict:
    err = pred - price
    rel = np.abs(err) / price
    return {
        "rmse": float(np.sqrt(np.mean(err**2))),
        "mae": float(np.mean(np.abs(err))),
        "mape": float(np.mean(rel)),
        "within_10": float(np.mean(rel <= 0.10)),
        "bias": float(np.mean(err)),
        "r2": float(1 - np.sum(err**2) / np.sum((price - price.mean()) ** 2)),
    }


def fit_net(name, model, X, price, tr, va, seed):
    tgt = Target(name).fit(price[tr])
    hidden = () if model == "linear" else (64, 32)
    net = T.mlp(X[0].shape[1], 1, hidden)

    def score(_, out):
        s = scorecard(price[va], tgt.decode(out))
        return {"val_rmse": s["rmse"], "val_within_10": s["within_10"]}

    hist, net = T.fit_net(
        net,
        X[0],
        tgt.encode(price[tr]),
        X[1],
        tgt.encode(price[va]),
        loss=lambda o, t: F.mse_loss(o.squeeze(-1), t),
        epochs=EPOCHS,
        lr=1e-2 if model == "linear" else 1e-3,
        batch=BATCH,
        seed=seed,
        score=score,
        best="val_rmse",
    )
    return hist, tgt, [T.predict(net, x).reshape(-1) for x in X]


def fit_trees(name, X, price, tr, va, seed):
    from sklearn.ensemble import HistGradientBoostingRegressor

    tgt = Target(name).fit(price[tr])
    start = time.perf_counter()
    m = HistGradientBoostingRegressor(
        max_iter=ROUNDS, learning_rate=0.1, early_stopping=False, random_state=seed
    ).fit(X[0], tgt.encode(price[tr]))
    elapsed = time.perf_counter() - start
    hist = []
    stages = zip(m.staged_predict(X[0]), m.staged_predict(X[1]))
    for r, (o_tr, o_va) in enumerate(stages, start=1):
        s = scorecard(price[va], tgt.decode(o_va))
        hist.append(
            {
                "epoch": r,
                "train_loss": float(np.mean((o_tr - tgt.encode(price[tr])) ** 2)),
                "val_loss": float(np.mean((o_va - tgt.encode(price[va])) ** 2)),
                "seconds": elapsed * r / ROUNDS,
                "val_rmse": s["rmse"],
                "val_within_10": s["within_10"],
            }
        )
    stop = int(
        np.argmin([h["val_rmse"] for h in hist])
    )  # the best round, counted from 0

    def at_best(x):
        for r, out in enumerate(m.staged_predict(x)):
            if r == stop:
                return out

    return hist, tgt, [at_best(x) for x in X]


def main(seeds=SEEDS, write: bool = True) -> None:
    df = ames()
    price = df["SalePrice"].to_numpy(float)
    curves, scores, preds = [], [], []
    for seed in seeds:
        bands = pd.qcut(price, 5, labels=False)  # stratify the split on price
        tr, va, te = T.split(len(df), bands, seed)
        enc = inputs().fit(df.iloc[tr])
        X = [enc.transform(df.iloc[i])[0] for i in (tr, va, te)]
        for model in MODELS:
            for name in TRAINED:
                if model == "gbdt":
                    hist, tgt, (o_tr, o_va, o_te) = fit_trees(
                        name, X, price, tr, va, seed
                    )
                else:
                    hist, tgt, (o_tr, o_va, o_te) = fit_net(
                        name, model, X, price, tr, va, seed
                    )
                runs = [(name, 1.0)]
                if name == "log_standard":
                    rows, out = (tr, o_tr) if model == "linear" else (va, o_va)
                    resid = tgt.encode(price[rows]) - out
                    runs.append(("smeared", float(np.mean(np.exp(resid * tgt.sd)))))
                for run, factor in runs:
                    key = {"encoding": run, "model": model, "seed": seed}
                    if run == name:
                        curves += [{**key, **row} for row in hist]
                    p_te = tgt.decode(o_te) * factor
                    p_tr = tgt.decode(o_tr) * factor
                    s, s_tr = scorecard(price[te], p_te), scorecard(price[tr], p_tr)
                    scores.append(
                        {
                            **key,
                            "seconds": hist[-1]["seconds"],
                            "best_epoch": min(hist, key=lambda h: h["val_rmse"])[
                                "epoch"
                            ],
                            "smear": factor,
                            **s,
                            **{f"train_{k}": v for k, v in s_tr.items()},
                        }
                    )
                    preds += [
                        {
                            **key,
                            "row": int(i),
                            "price": float(a),
                            "pred": round(float(b), 2),
                        }
                        for i, a, b in zip(te, price[te], p_te)
                    ]
                    print(
                        seed,
                        model,
                        run,
                        f"rmse {s['rmse']:,.0f} mae {s['mae']:,.0f}",
                        f"within10 {s['within_10']:.3f} bias {s['bias']:,.0f} r2 {s['r2']:.3f}",
                        flush=True,
                    )
    if write:
        save(pd.DataFrame(curves), "regression_curves.csv.gz")
        save(pd.DataFrame(scores), "regression_scores.csv")
        save(pd.DataFrame(preds), "regression_preds.csv.gz")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", help="a pilot: writes nothing")
    a = ap.parse_args()
    if a.seeds is not None:
        main(a.seeds, write=False)
    else:
        main()
