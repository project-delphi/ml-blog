"""Part 3: how target encoding leaks the label, and what stops it.

One many-level column is target-encoded three ways, on three versions of
the column that get rarer: the job description from ``runs.many_levels``
(727 levels), the job joined with age, and the job joined with age and hours
worked a week (most of its levels hold one person). The few-level columns are
one-hot and the numeric columns standardised, as in ``runs.many_levels``.
Native country is left out, unlike ``runs.many_levels``, so the column under
test is the only target-encoded input.

Target encodings:

- ``naive``: each level's share of high earners over all the training rows,
  so a training row's own label is inside its own feature.
- ``smoothed``: the same shares shrunk toward the overall share
  (scikit-learn's ``smooth="auto"``), with the row's own label still inside.
- ``crossfit``: scikit-learn's ``TargetEncoder.fit_transform``; each training
  row is encoded with smoothed shares from the other four folds.

Validation and test rows are always encoded with shares from all the
training rows, so the validation curve and the test scorecard are honest;
the training scorecard is what leaks.

Writes ``cache/leakage_curves.csv.gz`` and ``cache/leakage_scores.csv``.
Run from series/variable-encoding/python as
``.venv-variable-encoding/bin/python -m vencoding.runs.leakage``.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .. import encoders as E
from .. import metrics as M
from .. import train as T
from ..data import adult
from .common import SEEDS, save
from .many_levels import MODELS, dense, fit_one, with_job

COLUMNS = ["job", "job_age", "job_age_hours"]
ENCODINGS = ["naive", "smoothed", "crossfit"]


def with_rare(df: pd.DataFrame) -> pd.DataFrame:
    """Adult plus ``job`` and two rarer versions of it."""
    df = with_job(df)
    df["job_age"] = df["job"] + "|" + df["age"].astype(str)
    df["job_age_hours"] = df["job_age"] + "|" + df["hours_per_week"].astype(str)
    return df


def target(column: str, name: str, seed: int):
    """One target encoding of ``column``, beside the shared dense columns.

    No native country: ``dense`` gets only this one many-level column.
    """
    smooth = 0.0 if name == "naive" else "auto"
    enc = E.TargetMean([column], smooth=smooth, crossfit=name == "crossfit", seed=seed)
    return dense(enc)


def main() -> None:
    df = with_rare(adult())
    y = df["income"].to_numpy()
    curves, scores = [], []
    for seed in SEEDS:
        tr, va, te = T.split(len(df), y, seed)
        for column in COLUMNS:
            counts = df[column].iloc[tr].value_counts()
            alone = float((df[column].iloc[tr].map(counts) == 1).mean())
            for name in ENCODINGS:
                enc = target(column, name, seed)
                Xtr, _ = E.fit_transform(enc, df.iloc[tr], y[tr])
                X = [Xtr, enc.transform(df.iloc[va])[0], enc.transform(df.iloc[te])[0]]
                for model in MODELS:
                    hist, p_tr, p_te = fit_one(model, X, y, tr, va, None, seed)
                    key = {"column": column, "encoding": name, "model": model}
                    for row in hist:
                        curves.append({**key, "seed": seed, **row})
                    best = int(np.argmin([r["val_loss"] for r in hist]))
                    s = M.binary(y[te], p_te)
                    s_tr = M.binary(y[tr], p_tr)
                    scores.append(
                        {
                            **key,
                            "seed": seed,
                            "levels": int(df[column].nunique()),
                            "alone": alone,
                            "best_epoch": int(hist[best]["epoch"]),
                            "train_loss": hist[-1]["train_loss"],
                            "val_loss": hist[-1]["val_loss"],
                            **s,
                            **{f"train_{k}": v for k, v in s_tr.items()},
                        }
                    )
                    print(
                        seed,
                        column,
                        name,
                        model,
                        f"train f1 {s_tr['f1']:.3f}",
                        f"test f1 {s['f1']:.3f}",
                        flush=True,
                    )
    save(pd.DataFrame(curves), "leakage_curves.csv.gz")
    save(pd.DataFrame(scores), "leakage_scores.csv")


if __name__ == "__main__":
    main()
