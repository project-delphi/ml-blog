"""Part 5: encoding a class target, on red-wine quality.

The inputs are the eleven wine measurements, standardised, in every run; what
changes is how the answer, a quality grade from 3 to 8, is written for the
model to learn:

- ``number``: the grade as a number, fitted with squared error; a prediction
  is rounded to the nearest grade.
- ``onehot``: one column per grade, a 1 in the right one; softmax and
  cross-entropy.
- ``smooth``: the same, with label smoothing 0.1 (the 1 becomes 0.917 and
  each 0 becomes 0.017).
- ``weighted``: one-hot, with each grade's term in the loss weighted by the
  inverse of its share of the training rows (scikit-learn's
  ``class_weight="balanced"``), so the rare grades count as much as the
  common ones.
- ``ordinal``: five yes/no columns, "better than 3", ..., "better than 7";
  the networks share one score and learn five cut-points (a proportional-odds
  model), the trees fit one classifier per column. The predicted grade is 3
  plus the number of yes answers.

scikit-learn's boosted trees have no label smoothing, so ``smooth`` is run
for the two networks only.

Writes ``cache/class_curves.csv.gz`` (validation scores after every epoch or
round), ``cache/class_scores.csv`` (the test scorecard) and
``cache/class_confusion.csv`` (test confusion counts per run).

Run from series/variable-encoding/python as
``.venv-variable-encoding/bin/python -m vencoding.runs.class_targets``;
``--seeds 0`` runs one seed and writes nothing.
"""

from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.nn import functional as F

from .. import encoders as E
from .. import metrics as M
from .. import train as T
from ..data import wine
from .common import SEEDS, save

GRADES = [3, 4, 5, 6, 7, 8]
K = len(GRADES)
FEATURES = [
    "fixed_acidity",
    "volatile_acidity",
    "citric_acid",
    "residual_sugar",
    "chlorides",
    "free_sulfur_dioxide",
    "total_sulfur_dioxide",
    "density",
    "pH",
    "sulphates",
    "alcohol",
]
MODELS = ["logistic", "mlp", "gbdt"]
ENCODINGS = ["number", "onehot", "smooth", "weighted", "ordinal"]
EPOCHS = 100
BATCH = 64
SMOOTH = 0.1
ROUNDS = 200


def target(name: str, q: np.ndarray) -> np.ndarray:
    """The grade ``q`` written the way encoding ``name`` hands it to a model."""
    idx = np.searchsorted(GRADES, q)
    if name == "number":
        return q.astype(float)
    if name in {"onehot", "smooth", "weighted"}:
        return np.eye(K)[idx]
    return (q[:, None] > np.array(GRADES[:-1])[None, :]).astype(float)  # ordinal


def decode(name: str, out: np.ndarray) -> np.ndarray:
    """A grade from a model's raw output under encoding ``name``."""
    out = np.asarray(out)
    if name == "number":
        return np.clip(np.rint(out.reshape(-1)), GRADES[0], GRADES[-1]).astype(int)
    if name in {"onehot", "smooth", "weighted"}:
        return np.array(GRADES)[out.argmax(axis=1)]
    return GRADES[0] + (out > 0).sum(axis=1)  # ordinal logits: yes when > 0


def probs(name: str, out: np.ndarray):
    """Probability of each grade, or None for ``number`` (it has none)."""
    out = np.asarray(out, float)
    if name == "number":
        return None
    if name == "ordinal":
        c = 1 / (1 + np.exp(-out))  # P(grade > 3), ..., P(grade > 7)
        upper = np.column_stack([np.ones(len(c)), c])
        lower = np.column_stack([c, np.zeros(len(c))])
        p = np.clip(upper - lower, 0, None)
    else:
        p = np.exp(out - out.max(axis=1, keepdims=True))
    return p / p.sum(axis=1, keepdims=True)


def calibration(name: str, out: np.ndarray, q: np.ndarray) -> dict:
    """Test log loss and the mean probability given to the predicted grade."""
    p = probs(name, out)
    if p is None:
        return {"log_loss": np.nan, "confidence": np.nan}
    true = p[np.arange(len(q)), np.searchsorted(GRADES, q)]
    return {
        "log_loss": float(-np.log(np.clip(true, 1e-7, 1)).mean()),
        "confidence": float(p.max(axis=1).mean()),
    }


class Ordinal(nn.Module):
    """One score per row, and K-1 learned cut-points: logit_k = score - cut_k."""

    def __init__(self, body: nn.Module):
        super().__init__()
        self.body = body
        self.cuts = nn.Parameter(torch.linspace(-2, 2, K - 1))

    def forward(self, x):
        return self.body(x) - self.cuts


def balanced(q: np.ndarray) -> np.ndarray:
    """scikit-learn's "balanced" class weights: n / (K * rows of that grade)."""
    counts = np.array([(q == g).sum() for g in GRADES], float)
    return len(q) / (K * np.maximum(counts, 1))


def loss_for(name: str, q_train=None):
    if name == "number":
        return lambda o, t: F.mse_loss(o.squeeze(-1), t)
    if name == "onehot":
        return lambda o, t: F.cross_entropy(o, t)
    if name == "smooth":
        return lambda o, t: F.cross_entropy(o, t, label_smoothing=SMOOTH)
    if name == "weighted":
        w = torch.as_tensor(balanced(q_train), dtype=torch.float32)
        return lambda o, t: F.cross_entropy(o, t, weight=w)
    return lambda o, t: F.binary_cross_entropy_with_logits(o, t)


def scorecard(q: np.ndarray, qhat: np.ndarray) -> dict:
    s = M.multiclass(q, qhat, GRADES)
    out = {k: s[k] for k in ("accuracy", "macro_precision", "macro_recall", "macro_f1")}
    out["mae"] = float(np.abs(q - qhat).mean())
    out["off_by_2"] = float((np.abs(q - qhat) >= 2).mean())
    for g, r, p in zip(GRADES, s["recall"], s["precision"]):
        out[f"recall_{g}"] = float(r)
        out[f"precision_{g}"] = float(p)
    return out


def fit_net(name, model, X, q, tr, va, seed):
    hidden = () if model == "logistic" else (64, 32)
    d_out = 1 if name in {"number", "ordinal"} else K
    net = T.mlp(X[0].shape[1], d_out, hidden)
    if name == "ordinal":
        net = Ordinal(net)
    lr = 1e-2 if model == "logistic" else 1e-3

    def score(_, out):
        s = scorecard(q[va], decode(name, out))
        return {k: s[k] for k in ("accuracy", "macro_f1", "macro_recall")}

    torch.manual_seed(seed)
    if name == "ordinal":
        with torch.no_grad():
            net.cuts.copy_(torch.linspace(-2, 2, K - 1))
    hist, net = T.fit_net(
        net,
        X[0],
        target(name, q[tr]),
        X[1],
        target(name, q[va]),
        loss=loss_for(name, q[tr]),
        epochs=EPOCHS,
        lr=lr,
        batch=BATCH,
        seed=seed,
        score=score,
    )
    return hist, T.predict(net, X[2]), T.predict(net, X[0])


def fit_trees(name, X, q, tr, va, seed):
    """Boosted trees for ``number``, ``onehot`` or ``ordinal``; staged val scores."""
    from sklearn.ensemble import (
        HistGradientBoostingClassifier,
        HistGradientBoostingRegressor,
    )

    kw = dict(
        max_iter=ROUNDS, learning_rate=0.1, early_stopping=False, random_state=seed
    )
    start = time.perf_counter()
    if name == "number":
        models = [HistGradientBoostingRegressor(**kw).fit(X[0], q[tr])]
    elif name in {"onehot", "weighted"}:
        cw = "balanced" if name == "weighted" else None
        models = [
            HistGradientBoostingClassifier(class_weight=cw, **kw).fit(X[0], q[tr])
        ]
    else:
        Y = target("ordinal", q[tr])
        models = [
            HistGradientBoostingClassifier(**kw).fit(X[0], Y[:, j])
            for j in range(K - 1)
        ]
    elapsed = time.perf_counter() - start

    def raw(stage_outputs):
        if name == "number":
            return stage_outputs[0]
        if name in {"onehot", "weighted"}:
            p = np.zeros((len(stage_outputs[0]), K))
            cls = np.searchsorted(GRADES, models[0].classes_)
            p[:, cls] = stage_outputs[0]
            return np.log(np.clip(p, 1e-9, 1))
        return np.column_stack(
            [np.log(p[:, 1] / np.clip(p[:, 0], 1e-9, 1)) for p in stage_outputs]
        )

    def staged(m, Xs):
        return m.staged_predict(Xs) if name == "number" else m.staged_predict_proba(Xs)

    hist = []
    for r, outs in enumerate(zip(*[staged(m, X[1]) for m in models]), start=1):
        s = scorecard(q[va], decode(name, raw(outs)))
        hist.append(
            {
                "epoch": r,
                "seconds": elapsed * r / ROUNDS,
                **{k: s[k] for k in ("accuracy", "macro_f1", "macro_recall")},
            }
        )

    def final(Xs):
        if name == "number":
            return models[0].predict(Xs)
        if name in {"onehot", "weighted"}:
            return raw([models[0].predict_proba(Xs)])
        return raw([m.predict_proba(Xs) for m in models])

    return hist, final(X[2]), final(X[0])


def main(seeds=SEEDS, write: bool = True) -> None:
    df = wine()
    q = df["quality"].to_numpy()
    curves, scores, confusion = [], [], []
    for seed in seeds:
        tr, va, te = T.split(len(df), q, seed)
        enc = E.Numeric(FEATURES).fit(df.iloc[tr])
        X = [enc.transform(df.iloc[i])[0] for i in (tr, va, te)]
        for name in ENCODINGS:
            for model in MODELS:
                if model == "gbdt" and name == "smooth":
                    continue
                if model == "gbdt":
                    hist, out, out_tr = fit_trees(name, X, q, tr, va, seed)
                else:
                    hist, out, out_tr = fit_net(name, model, X, q, tr, va, seed)
                key = {"encoding": name, "model": model, "seed": seed}
                curves += [{**key, **row} for row in hist]
                qhat = decode(name, out)
                s, s_tr = scorecard(q[te], qhat), scorecard(q[tr], decode(name, out_tr))
                s.update(calibration(name, out, q[te]))
                scores.append(
                    {
                        **key,
                        "seconds": hist[-1]["seconds"],
                        **s,
                        **{f"train_{k}": v for k, v in s_tr.items()},
                    }
                )
                cm = M.multiclass(q[te], qhat, GRADES)["confusion"]
                confusion += [
                    {**key, "true": a, "pred": b, "n": int(cm[i, j])}
                    for i, a in enumerate(GRADES)
                    for j, b in enumerate(GRADES)
                ]
                print(
                    seed,
                    name,
                    model,
                    f"acc {s['accuracy']:.3f} macroF1 {s['macro_f1']:.3f} mae {s['mae']:.3f} off2 {s['off_by_2']:.3f}",
                    f"rec3..8 {[round(s[f'recall_{g}'], 2) for g in GRADES]}",
                    flush=True,
                )
    if write:
        save(pd.DataFrame(curves), "class_curves.csv.gz")
        save(pd.DataFrame(scores), "class_scores.csv")
        save(pd.DataFrame(confusion), "class_confusion.csv")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", help="a pilot: writes nothing")
    a = ap.parse_args()
    if a.seeds is not None:
        main(a.seeds, write=False)
    else:
        main()
