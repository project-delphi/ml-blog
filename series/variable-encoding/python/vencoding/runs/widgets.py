"""Write each post's ``widget-data/data.js`` from the experiment cache.

Separate from the experiments, so a widget can be rebuilt without retraining:

    .venv-variable-encoding/bin/python -m vencoding.runs.widgets
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .. import encoders as E
from .. import report as R
from .. import train as T
from ..data import adult
from .categorical import CAT, EXAMPLE_ROWS, education_order
from .common import write_widget_data

ORDER = ["integer", "integer_frequency", "integer_ordered", "onehot", "dummy"]


def categorical_blocks() -> dict:
    """Six example rows, one variable at a time, under every encoding.

    Integer codes are shown as the integers themselves (counting from 0), as a
    reader would see them in a toolkit's output; the experiments standardise
    them before training, which changes their scale but not their order.
    """
    df = adult()
    y = df["income"].to_numpy()
    tr, _, _ = T.split(len(df), y, 0)
    train = df.iloc[tr]
    rows = df.iloc[EXAMPLE_ROWS]
    encs = {
        "integer": E.IntegerCode(CAT, scale=False),
        "integer_frequency": E.IntegerCode(CAT, by="frequency", scale=False),
        "integer_ordered": E.IntegerCode(
            CAT, order={"education": education_order(df)}, scale=False
        ),
        "onehot": E.OneHot(CAT),
        "dummy": E.OneHot(CAT, drop_first=True),
    }
    out = {"raw": rows[CAT].to_dict("records"), "variables": CAT, "blocks": {}}
    for name, enc in encs.items():
        enc.fit(train)
        X, names = enc.transform(rows)
        for var in CAT:
            keep = [
                i for i, n in enumerate(names) if n == var or n.startswith(var + "=")
            ]
            cols = [names[i].split("=", 1)[-1] for i in keep]
            if name.startswith("integer"):
                cols = [var + " code"]
            out["blocks"].setdefault(name, {})[var] = {
                "columns": cols,
                "values": np.round(X[:, keep], 3).tolist(),
            }
        out.setdefault("width", {})[name] = sum(
            len(out["blocks"][name][v]["columns"]) for v in CAT
        )
    return out


def part2() -> None:
    curves = R.load("categorical_curves")
    scores = R.load("categorical_scores")
    payload = {
        "order": ORDER,
        "labels": {k: R.LABELS[k] for k in ORDER + ["logistic", "mlp", "gbdt"]},
        "tokens": R.TOKENS,
        "examples": categorical_blocks(),
        "curves": R.curve_payload(curves, cols=("val_loss", "f1")),
        "scores": R.score_payload(
            scores,
            [
                "accuracy",
                "precision",
                "recall",
                "f1",
                "auc",
                "best_epoch",
                "seconds",
                "columns",
            ],
        ),
    }
    print(write_widget_data("variable-encoding-categorical-inputs", payload))


def part1() -> None:
    th = R.load("categorical_thresholds")
    th = th[th.encoding.isin(["integer", "onehot"])]
    out: dict = {}
    for (model, enc), d in th.groupby(["model", "encoding"], sort=False):
        out.setdefault(model, {})[enc] = (
            d[["threshold", "tp", "fp", "fn", "tn"]].to_numpy().tolist()
        )
    curves = R.load("categorical_curves")
    curves = curves[curves.encoding.isin(["integer", "onehot"])]
    payload = {
        "thresholds": out,
        "curves": R.curve_payload(curves, cols=("val_loss",)),
        "labels": {k: R.LABELS[k] for k in ["integer", "onehot", "logistic", "mlp"]},
        "tokens": R.TOKENS,
    }
    print(write_widget_data("variable-encoding-what-a-model-sees", payload))


def main() -> None:
    part1()
    part2()


if __name__ == "__main__":
    pd.set_option("display.width", 120)
    main()
