"""Part 3: categorical inputs with many levels, on the Adult income data.

Adult has no column with hundreds of levels, so this part builds one the way
such columns usually arrive: a job description joining occupation, education
and type of employer ("Prof-specialty|Masters|Private"). Native country, with
41 levels, is the second many-level column. The few-level columns are one-hot
and the four numeric columns standardised in every run, so only the encoding
of the two many-level columns changes.

Encodings of the two many-level columns:

- ``onehot``: one column per level.
- ``onehot_rare``: one column per level with at least ``MIN_COUNT`` training
  rows, and one ``other`` column for the rest.
- ``target``: each level's share of high earners, shrunk toward the overall
  share for rare levels, and cross-fitted (scikit-learn's ``TargetEncoder``
  with its defaults). ``runs.leakage`` compares it with the leaky versions.
- ``hash64`` and ``hash1024``: signed hashing into 64 or 1,024 columns.
- ``embed8``: a learned table of 8 numbers per level (networks only).

Writes ``cache/many_levels_curves.csv.gz`` (one row per epoch or round) and
``cache/many_levels_scores.csv`` (the scorecard on the test rows, and the
same scorecard on the training rows with a ``train_`` prefix).

Run from series/variable-encoding/python as
``.venv-variable-encoding/bin/python -m vencoding.runs.many_levels``;
``--seeds 0`` runs one seed and writes nothing (a timing pilot);
``--only embed8`` reruns the named encodings on every seed and replaces just
their rows in the cache.
"""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from .. import encoders as E
from .. import metrics as M
from .. import train as T
from ..data import ADULT_NUM, adult
from .common import CACHE, SEEDS, save

MANY = ["job", "native_country"]
FEW = ["marital_status", "relationship", "race", "sex"]
NUM = ADULT_NUM
MODELS = ["logistic", "mlp", "gbdt"]
ENCODINGS = ["onehot", "onehot_rare", "target", "hash64", "hash1024", "embed8"]
EPOCHS = 30
EMBED_DIM = 8
MIN_COUNT = 20


def with_job(df: pd.DataFrame) -> pd.DataFrame:
    """Adult plus the many-level ``job`` column."""
    df = df.copy()
    df["job"] = df["occupation"] + "|" + df["education"] + "|" + df["workclass"]
    return df


def dense(*many):
    """The columns every run shares, after an encoding of the many-level ones."""
    return E.Combined(*many, E.OneHot(FEW), E.Numeric(NUM))


def make(name: str, seed: int):
    """A fresh encoder for one encoding of the many-level columns."""
    return {
        "onehot": lambda: dense(E.OneHot(MANY)),
        "onehot_rare": lambda: dense(E.OneHot(MANY, min_count=MIN_COUNT)),
        "target": lambda: dense(
            E.TargetMean(MANY, smooth="auto", crossfit=True, seed=seed)
        ),
        "hash64": lambda: dense(E.Hashed(MANY, 64)),
        "hash1024": lambda: dense(E.Hashed(MANY, 1024)),
    }[name]()


def encode(name, df, y, tr, va, te, seed):
    """Encode the three splits; the encoder only ever sees the training rows.

    Returns the three encoded splits and, for ``embed8``, the size of each
    embedding table. An ``embed8`` split is a pair: (codes, dense columns).
    """
    if name == "embed8":
        codes = E.Codes(MANY).fit(df.iloc[tr])
        rest = dense().fit(df.iloc[tr])
        out = [
            (codes.transform(df.iloc[i])[0], rest.transform(df.iloc[i])[0])
            for i in (tr, va, te)
        ]
        return out, codes.sizes
    enc = make(name, seed)
    Xtr, _ = E.fit_transform(enc, df.iloc[tr], y[tr])
    return [Xtr, enc.transform(df.iloc[va])[0], enc.transform(df.iloc[te])[0]], None


def fit_one(model, X, y, tr, va, sizes, seed):
    """Train one model; return its history and probabilities on train and test."""
    Xtr, Xva, Xte = X
    if model == "gbdt":
        hist, m = T.fit_gbdt(
            Xtr, y[tr], Xva, y[va], seed=seed, score=T.binary_score_probs
        )
        return hist, m.predict_proba(Xtr)[:, 1], m.predict_proba(Xte)[:, 1]
    hidden = () if model == "logistic" else (64, 32)
    if sizes is not None:
        net = T.EmbedNet(sizes, EMBED_DIM, Xtr[1].shape[1], hidden=hidden)
    else:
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
    return hist, p_tr, p_te


def width(X) -> int:
    """Columns the model sees (an embedding counts its looked-up numbers)."""
    if isinstance(X, tuple):
        return EMBED_DIM * X[0].shape[1] + X[1].shape[1]
    return X.shape[1]


def main(seeds=SEEDS, write: bool = True, only=None) -> None:
    df = with_job(adult())
    y = df["income"].to_numpy()
    curves, scores = [], []
    for seed in seeds:
        tr, va, te = T.split(len(df), y, seed)
        for name in only or ENCODINGS:
            X, sizes = encode(name, df, y, tr, va, te, seed)
            for model in MODELS:
                if name == "embed8" and model == "gbdt":
                    continue
                hist, p_tr, p_te = fit_one(model, X, y, tr, va, sizes, seed)
                for row in hist:
                    curves.append(
                        {"encoding": name, "model": model, "seed": seed, **row}
                    )
                best = int(np.argmin([r["val_loss"] for r in hist]))
                s = M.binary(y[te], p_te)
                s_tr = M.binary(y[tr], p_tr)
                scores.append(
                    {
                        "encoding": name,
                        "model": model,
                        "seed": seed,
                        "columns": width(X[0]),
                        "seconds": hist[-1]["seconds"],
                        "best_epoch": int(hist[best]["epoch"]),
                        "train_loss": hist[-1]["train_loss"],
                        "val_loss": hist[-1]["val_loss"],
                        **s,
                        **{f"train_{k}": v for k, v in s_tr.items()},
                    }
                )
                print(
                    seed,
                    name,
                    model,
                    f"test f1 {s['f1']:.3f}",
                    f"train f1 {s_tr['f1']:.3f}",
                    f"{hist[-1]['seconds']:.0f}s",
                    flush=True,
                )
    if not write:
        return
    curves, scores = pd.DataFrame(curves), pd.DataFrame(scores)
    if only:
        curves, scores = (
            _splice(curves, "many_levels_curves.csv.gz", only),
            _splice(scores, "many_levels_scores.csv", only),
        )
    save(curves, "many_levels_curves.csv.gz")
    save(scores, "many_levels_scores.csv")


def _splice(new: pd.DataFrame, name: str, only) -> pd.DataFrame:
    """The cached table with the rows of the ``only`` encodings replaced."""
    old = pd.read_csv(CACHE / name)
    out = pd.concat([old[~old.encoding.isin(only)], new], ignore_index=True)
    rank = {e: i for i, e in enumerate(ENCODINGS)}
    keys = pd.DataFrame(
        {
            "seed": out.seed,
            "encoding": out.encoding.map(rank),
            "model": out.model.map(MODELS.index),
        }
    )
    return out.loc[keys.sort_values(list(keys), kind="stable").index].reset_index(
        drop=True
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", help="a pilot: writes nothing")
    ap.add_argument("--only", nargs="+", choices=ENCODINGS, help="rerun these, splice")
    a = ap.parse_args()
    if a.seeds is not None:
        main(a.seeds, write=False, only=a.only)
    else:
        main(only=a.only)
