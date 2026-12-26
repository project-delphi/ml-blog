"""Part 6: encoding a target with many labels, on the yeast gene data.

Each of 2,417 yeast genes belongs to some of 14 functional classes (four on
average). The inputs are 40 gene measurements, standardised, in every run;
what changes is how the set of labels is written for the model to learn:

- ``sigmoid``: multi-hot, a 0 or 1 per label, and 14 independent yes/no
  outputs (sigmoid and binary cross-entropy). A label is predicted when its
  probability reaches 0.5.
- ``weighted``: the same, with each label's positive rows weighted by its
  ratio of negative to positive training rows (``pos_weight`` in PyTorch), so
  a rare label's misses cost as much as a common label's.
- ``softmax``: the multi-hot row divided by its sum, and one softmax over the
  14 labels, as if a gene had one class; the four most probable labels are
  predicted, four being the training rows' average.
- ``powerset``: each combination of labels seen in training becomes one
  class of a single softmax; the predicted combination is the answer.

``tuned`` is not trained: it is the ``sigmoid`` model with each label's
threshold chosen on the validation rows to maximise that label's F1.

Boosted trees fit one classifier per label for ``sigmoid``, ``weighted``
and ``tuned``, and one multiclass model for ``powerset``; a softmax over
labels is a network's idea, so trees skip ``softmax``.

Writes ``cache/multilabel_curves.csv.gz`` (validation scores per epoch or
round), ``cache/multilabel_scores.csv`` (the test scorecard),
``cache/multilabel_labels.csv`` (per-label test precision and recall, and
the threshold used, blank for softmax and powerset, which apply none) and
``cache/multilabel_thresholds.csv`` (test scores as one shared threshold
moves, for the sigmoid and weighted runs).

Run from series/variable-encoding/python as
``.venv-variable-encoding/bin/python -m vencoding.runs.multilabel``;
``--seeds 0`` runs one seed and writes nothing.
"""

from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd
import torch
from torch.nn import functional as F

from .. import encoders as E
from .. import metrics as M
from .. import train as T
from ..data import yeast
from .common import SEEDS, save

MODELS = ["logistic", "mlp", "gbdt"]
TRAINED = ["sigmoid", "weighted", "softmax", "powerset"]
ENCODINGS = ["sigmoid", "tuned", "weighted", "softmax", "powerset"]
THRESHOLDED = {"sigmoid", "weighted", "tuned"}  # the runs that apply a threshold
EPOCHS = 60
BATCH = 64
ROUNDS = 100
TOP_K = 4
THRESHOLDS = np.round(np.arange(0.05, 0.96, 0.05), 2)


def combos(Y: np.ndarray) -> tuple[list[str], np.ndarray]:
    """Each row's label set as a string key, and the distinct keys."""
    keys = ["".join(map(str, r)) for r in Y]
    return keys, np.array(sorted(set(keys)))


def scorecard(Y: np.ndarray, Yhat: np.ndarray) -> dict:
    s = M.multilabel(Y, Yhat)
    out = {k: v for k, v in s.items() if not isinstance(v, np.ndarray)}
    out["exact_match"] = float((Y == Yhat).all(axis=1).mean())
    out["hamming_loss"] = float((Y != Yhat).mean())
    return out


def decode(name, out, classes=None, thresholds=0.5):
    """A 0/1 label matrix from a model's raw output."""
    out = np.asarray(out)
    if name in THRESHOLDED:
        return (T.sigmoid(out) >= thresholds).astype(int)
    if name == "softmax":
        top = np.argsort(-out, axis=1)[:, :TOP_K]
        Yhat = np.zeros_like(out, dtype=int)
        np.put_along_axis(Yhat, top, 1, axis=1)
        return Yhat
    keys = classes[out.argmax(axis=1)]  # powerset
    return np.array([[int(ch) for ch in k] for k in keys])


def tune(P: np.ndarray, Y: np.ndarray) -> np.ndarray:
    """Per label, the threshold on the grid with the best validation F1."""
    best = np.full(Y.shape[1], 0.5)
    for j in range(Y.shape[1]):
        f1 = [M.binary(Y[:, j], P[:, j], t)["f1"] for t in THRESHOLDS]
        best[j] = THRESHOLDS[int(np.argmax(f1))]
    return best


def target(name, Y, classes=None):
    if name in {"sigmoid", "weighted"}:
        return Y.astype(float)
    if name == "softmax":
        return Y / Y.sum(axis=1, keepdims=True)
    keys, _ = combos(Y)
    idx = {k: i for i, k in enumerate(classes)}
    # A validation row whose combination the training split never had is
    # given class 0 here. That only skews the logged powerset val_loss, which
    # nothing reads: training runs a fixed number of epochs, and the scores
    # compare decoded label sets with the true ones.
    return np.eye(len(classes))[[idx.get(k, 0) for k in keys]]


def fit_net(name, model, X, Y, tr, va, classes, seed):
    hidden = () if model == "logistic" else (64, 32)
    d_out = len(classes) if name == "powerset" else Y.shape[1]
    net = T.mlp(X[0].shape[1], d_out, hidden)
    if name == "weighted":
        pos = Y[tr].sum(axis=0)
        w = torch.as_tensor((len(tr) - pos) / np.maximum(pos, 1), dtype=torch.float32)

        def loss(o, t):
            return F.binary_cross_entropy_with_logits(o, t, pos_weight=w)
    elif name == "sigmoid":

        def loss(o, t):
            return F.binary_cross_entropy_with_logits(o, t)
    else:

        def loss(o, t):
            return F.cross_entropy(o, t)

    def score(_, out):
        s = scorecard(Y[va], decode(name, out, classes))
        return {k: s[k] for k in ("micro_f1", "macro_f1", "labels_per_row")}

    hist, net = T.fit_net(
        net,
        X[0],
        target(name, Y[tr], classes),
        X[1],
        target(name, Y[va], classes),
        loss=loss,
        epochs=EPOCHS,
        lr=1e-2 if model == "logistic" else 1e-3,
        batch=BATCH,
        seed=seed,
        score=score,
    )
    return hist, [T.predict(net, x) for x in X]


def fit_trees(name, X, Y, tr, va, classes, seed):
    from sklearn.ensemble import HistGradientBoostingClassifier

    kw = dict(
        max_iter=ROUNDS, learning_rate=0.1, early_stopping=False, random_state=seed
    )
    start = time.perf_counter()
    if name == "powerset":
        keys, _ = combos(Y[tr])
        models = [HistGradientBoostingClassifier(**kw).fit(X[0], keys)]
    else:
        models = []
        for j in range(Y.shape[1]):
            y = Y[tr, j]
            sw = None
            if name == "weighted":
                sw = np.where(y == 1, (len(y) - y.sum()) / max(y.sum(), 1), 1.0)
            models.append(
                HistGradientBoostingClassifier(**kw).fit(X[0], y, sample_weight=sw)
            )
    elapsed = time.perf_counter() - start

    def raw(probs):
        if name == "powerset":
            p = np.full((len(probs[0]), len(classes)), 1e-9)
            cols = np.searchsorted(classes, models[0].classes_)
            p[:, cols] = probs[0]
            return np.log(p)
        P = np.column_stack([q[:, 1] for q in probs])
        P = np.clip(P, 1e-7, 1 - 1e-7)
        return np.log(P / (1 - P))  # logits, so decode() can apply the sigmoid

    hist = []
    staged = zip(*[m.staged_predict_proba(X[1]) for m in models])
    for r, probs in enumerate(staged, start=1):
        s = scorecard(Y[va], decode(name, raw(probs), classes))
        hist.append(
            {
                "epoch": r,
                "seconds": elapsed * r / ROUNDS,
                **{k: s[k] for k in ("micro_f1", "macro_f1", "labels_per_row")},
            }
        )
    return hist, [raw([m.predict_proba(x) for m in models]) for x in X]


def main(seeds=SEEDS, write: bool = True) -> None:
    X_all, Y_df = yeast()
    Y = Y_df.to_numpy()
    labels = list(Y_df.columns)
    curves, scores, per_label, sweeps = [], [], [], []
    for seed in seeds:
        tr, va, te = T.split(len(Y), np.zeros(len(Y)), seed)
        enc = E.Numeric(list(X_all.columns)).fit(X_all.iloc[tr])
        X = [enc.transform(X_all.iloc[i])[0] for i in (tr, va, te)]
        _, classes = combos(Y[tr])
        for model in MODELS:
            for name in TRAINED:
                if model == "gbdt" and name == "softmax":
                    continue
                if model == "gbdt":
                    hist, outs = fit_trees(name, X, Y, tr, va, classes, seed)
                else:
                    hist, outs = fit_net(name, model, X, Y, tr, va, classes, seed)
                out_tr, out_va, out_te = outs
                runs = [(name, 0.5)]
                if name == "sigmoid":
                    runs.append(("tuned", tune(T.sigmoid(out_va), Y[va])))
                for run, th in runs:
                    key = {"encoding": run, "model": model, "seed": seed}
                    # softmax keeps the top TOP_K and powerset the likeliest
                    # combination: neither has a threshold to record.
                    th_rec = (
                        np.broadcast_to(th, (len(labels),))
                        if run in THRESHOLDED
                        else np.full(len(labels), np.nan)
                    )
                    if run == name:
                        curves += [{**key, **row} for row in hist]
                    Yhat = decode(run, out_te, classes, th)
                    s = scorecard(Y[te], Yhat)
                    s_tr = scorecard(Y[tr], decode(run, out_tr, classes, th))
                    scores.append(
                        {
                            **key,
                            "seconds": hist[-1]["seconds"],
                            "classes": len(classes),
                            **s,
                            **{f"train_{k}": v for k, v in s_tr.items()},
                        }
                    )
                    full = M.multilabel(Y[te], Yhat)
                    per_label += [
                        {
                            **key,
                            "label": lab,
                            "positives": int(Y[te, j].sum()),
                            "precision": float(full["precision"][j]),
                            "recall": float(full["recall"][j]),
                            "f1": float(full["f1"][j]),
                            "threshold": float(th_rec[j]),
                        }
                        for j, lab in enumerate(labels)
                    ]
                    print(
                        seed,
                        model,
                        run,
                        f"micro {s['micro_f1']:.3f} macro {s['macro_f1']:.3f}",
                        f"P {s['micro_precision']:.3f} R {s['micro_recall']:.3f}",
                        f"labels/row {s['labels_per_row']:.2f} exact {s['exact_match']:.3f}",
                        flush=True,
                    )
                if name in {"sigmoid", "weighted"}:
                    for t in THRESHOLDS:
                        s = scorecard(Y[te], decode(name, out_te, classes, t))
                        sweeps.append(
                            {
                                "encoding": name,
                                "model": model,
                                "seed": seed,
                                "threshold": t,
                                **{
                                    k: s[k]
                                    for k in (
                                        "micro_precision",
                                        "micro_recall",
                                        "micro_f1",
                                        "macro_precision",
                                        "macro_recall",
                                        "macro_f1",
                                        "labels_per_row",
                                    )
                                },
                            }
                        )
    if write:
        save(pd.DataFrame(curves), "multilabel_curves.csv.gz")
        save(pd.DataFrame(scores), "multilabel_scores.csv")
        save(pd.DataFrame(per_label), "multilabel_labels.csv")
        save(pd.DataFrame(sweeps), "multilabel_thresholds.csv")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", help="a pilot: writes nothing")
    a = ap.parse_args()
    if a.seeds is not None:
        main(a.seeds, write=False)
    else:
        main()
