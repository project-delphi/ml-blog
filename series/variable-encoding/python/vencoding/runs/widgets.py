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
from ..data import adult, yeast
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
    # Encoders fitted on seed 0's training rows see every level of these rows.
    assert np.isin(EXAMPLE_ROWS, tr).all(), "example rows must be training rows"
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
        "tokens": {k: R.TOKENS[k] for k in ORDER},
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
    payload = {
        "thresholds": out,
        "labels": {k: R.LABELS[k] for k in ["integer", "onehot", "logistic", "mlp"]},
        "tokens": {k: R.TOKENS[k] for k in ORDER},
    }
    print(write_widget_data("variable-encoding-what-a-model-sees", payload))


LEAK = ["naive", "smoothed", "crossfit"]


def part3() -> None:
    """The leakage widget: three columns of rising rarity, three target encodings."""
    from .leakage import COLUMNS

    curves = R.load("leakage_curves")
    scores = R.load("leakage_scores")
    cols = ["accuracy", "precision", "recall", "f1", "train_f1", "train_recall"]
    payload: dict = {
        "columns": COLUMNS,
        "order": LEAK,
        "labels": {
            k: R.LABELS[k] for k in LEAK + COLUMNS + ["logistic", "mlp", "gbdt"]
        },
        "tokens": {k: R.TOKENS[k] for k in LEAK},
        "curves": {},
        "scores": {},
        "rarity": {},
    }
    for c in COLUMNS:
        payload["curves"][c] = R.curve_payload(
            curves[curves.column == c], cols=("val_loss", "train_loss")
        )
        payload["scores"][c] = R.score_payload(scores[scores.column == c], cols)
        d = scores[scores.column == c]
        payload["rarity"][c] = {
            "levels": int(d.levels.iloc[0]),
            "alone": round(float(d.alone.mean()), 3),
        }
    print(write_widget_data("variable-encoding-many-levels", payload))


def part4() -> None:
    """The numeric widget: the columns each encoding hands a model, and what a line learns."""
    from .numeric import ENCODINGS, GRID, NAMES, empirical, make

    df = adult()
    tr, _, _ = T.split(len(df), df["income"].to_numpy(), 0)
    train = df.iloc[tr]
    effects = R.load("numeric_effects")
    scores = R.load("numeric_scores")
    columns = ["age", "education_num", "hours_per_week", "capital_gain"]
    payload: dict = {
        "columns": columns,
        "order": ENCODINGS,
        "names": {c: NAMES[c] for c in columns},
        "labels": {k: R.LABELS[k] for k in ENCODINGS + ["logistic", "mlp", "gbdt"]},
        "tokens": {k: R.TOKENS[k] for k in ENCODINGS},
        "x": {},
        "basis": {},
        "effect": {},
        "empirical": {},
        "f1": R.score_payload(scores, ["f1"]),
    }

    def axis(c, v):  # capital gain is drawn on log10(1 + $)
        v = np.asarray(v, float)
        return np.round(np.log10(1 + v) if c == "capital_gain" else v, 4).tolist()

    for c in columns:
        grid = GRID[c]
        frame = pd.DataFrame({c: grid})
        payload["x"][c] = axis(c, grid)
        payload["basis"][c] = {}
        payload["effect"][c] = {}
        for e in ENCODINGS:
            B = make(e, [c]).fit(train).transform(frame)[0]
            payload["basis"][c][e] = np.round(B.T, 4).tolist()
            d = effects[(effects.column == c) & (effects.encoding == e)]
            g = d.groupby("x").effect
            payload["effect"][c][e] = {
                "y": np.round(g.mean().to_numpy(), 3).tolist(),
                "lo": np.round(g.min().to_numpy(), 3).tolist(),
                "hi": np.round(g.max().to_numpy(), 3).tolist(),
            }
        ex, ey = empirical(train, c)
        payload["empirical"][c] = {"x": axis(c, ex), "y": np.round(ey, 3).tolist()}
    print(write_widget_data("variable-encoding-numeric-inputs", payload))


def part5() -> None:
    """The class-target widget: confusion matrices and per-grade recall."""
    from .class_targets import ENCODINGS, GRADES

    scores = R.load("class_scores")
    conf = R.load("class_confusion")
    cols = ["accuracy", "macro_f1", "off_by_2"] + [f"recall_{g}" for g in GRADES]
    payload: dict = {
        "grades": GRADES,
        "order": ENCODINGS,
        "labels": {k: R.LABELS[k] for k in ENCODINGS + ["logistic", "mlp", "gbdt"]},
        "tokens": {k: R.TOKENS[k] for k in ENCODINGS},
        "scores": R.score_payload(scores, cols),
        "confusion": {},
        "rare": {},
    }
    for (model, enc), d in conf.groupby(["model", "encoding"], sort=False):
        m = (
            d.groupby(["true", "pred"])
            .n.sum()
            .unstack()
            .reindex(index=GRADES, columns=GRADES)
        )
        m = m.fillna(0) / d.seed.nunique()
        payload["confusion"].setdefault(model, {})[enc] = np.round(
            m.to_numpy(), 1
        ).tolist()
        rare = [3, 4, 8]
        payload["rare"].setdefault(model, {})[enc] = round(
            float(m[rare].to_numpy().sum()), 1
        )
    truth = conf[(conf.model == "logistic") & (conf.encoding == "onehot")]
    true_rare = truth[truth.true.isin([3, 4, 8])].n.sum() / truth.seed.nunique()
    payload["true_rare"] = round(float(true_rare), 1)
    print(write_widget_data("variable-encoding-class-targets", payload))


def part6() -> None:
    """The multilabel widget: scores as one shared threshold moves."""
    from .multilabel import THRESHOLDS

    sweep = R.load("multilabel_thresholds")
    _, Y = yeast()
    cols = [
        "micro_precision",
        "micro_recall",
        "micro_f1",
        "macro_precision",
        "macro_recall",
        "macro_f1",
        "labels_per_row",
    ]
    order = ["sigmoid", "weighted"]
    payload: dict = {
        "thresholds": [float(t) for t in THRESHOLDS],
        "order": order,
        "labels": {
            k: R.labels("multilabel")[k] for k in order + ["logistic", "mlp", "gbdt"]
        },
        "true_labels": round(float(Y.to_numpy().sum(axis=1).mean()), 1),
        "sweep": {},
    }
    for (model, enc), d in sweep.groupby(["model", "encoding"], sort=False):
        g = d.groupby("threshold")
        payload["sweep"].setdefault(model, {})[enc] = {
            c: {
                "y": np.round(g[c].mean().to_numpy(), 6).tolist(),
                "lo": np.round(g[c].min().to_numpy(), 4).tolist(),
                "hi": np.round(g[c].max().to_numpy(), 4).tolist(),
            }
            for c in cols
        }
    print(write_widget_data("variable-encoding-multilabel-targets", payload))


def price_bands(price) -> tuple[np.ndarray, list[str]]:
    """Fifths of the sale price, cut on every house, with "$35k–$124k" labels."""
    _, edges = pd.qcut(price, 5, retbins=True)
    names = [f"${edges[i] / 1000:.0f}k–${edges[i + 1] / 1000:.0f}k" for i in range(5)]
    return edges, names


def part7() -> None:
    """The regression widget: predicted against actual price, and error by price band."""
    from ..data import ames
    from .regression import ENCODINGS, MODELS

    scores = R.load("regression_scores")
    preds = R.load("regression_preds")
    edges, names = price_bands(ames()["SalePrice"].to_numpy(float))
    preds["band"] = np.clip(np.searchsorted(edges, preds.price, side="right") - 1, 0, 4)
    preds["ape"] = (preds.pred - preds.price).abs() / preds.price
    names_ = R.labels("regression")
    payload: dict = {
        "order": ENCODINGS,
        "models": MODELS,
        "labels": {k: names_[k] for k in ENCODINGS + MODELS},
        "tokens": {**{k: R.TOKENS[k] for k in ENCODINGS}, "log": "c3"},
        "bands": names,
        "scores": R.score_payload(scores, ["rmse", "mae", "within_10", "bias", "r2"]),
        "price": [],
        "pred": {},
        "band_error": {},
    }
    first = preds[preds.seed == 0]
    for (model, enc), d in first.groupby(["model", "encoding"], sort=False):
        d = d.sort_values("row")
        if not payload["price"]:
            payload["price"] = d.price.round().astype(int).tolist()
        payload["pred"].setdefault(model, {})[enc] = d.pred.round().astype(int).tolist()
    by_seed = preds.groupby(["model", "encoding", "band", "seed"]).ape.mean()
    for (model, enc), d in by_seed.groupby(["model", "encoding"], sort=False):
        g = d.groupby("band")
        payload["band_error"].setdefault(model, {})[enc] = {
            "mean": np.round(g.mean().to_numpy(), 4).tolist(),
            "lo": np.round(g.min().to_numpy(), 4).tolist(),
            "hi": np.round(g.max().to_numpy(), 4).tolist(),
        }
    print(write_widget_data("variable-encoding-regression-targets", payload))


def part8() -> None:
    """The head-to-head widget: each pipeline's confusion matrix and scores."""
    from .head_to_head import MODELS, PIPELINES

    scores = R.load("head_to_head_scores")
    names = R.labels("head_to_head")
    payload: dict = {
        "order": PIPELINES,
        "models": MODELS,
        "labels": {k: names[k] for k in PIPELINES + MODELS},
        "tokens": R.PIPELINE_TOKENS,
        "scores": {},
        "confusion": {},
    }
    cols = ["accuracy", "precision", "recall", "f1", "auc", "threshold"]
    for (model, pipe), d in scores.groupby(["model", "pipeline"], sort=False):
        payload["scores"].setdefault(model, {})[pipe] = {
            c: {
                "mean": round(float(d[c].mean()), 6),
                "lo": round(float(d[c].min()), 4),
                "hi": round(float(d[c].max()), 4),
            }
            for c in cols
        }
        m = d[["tn", "fp", "fn", "tp"]].mean()
        payload["confusion"].setdefault(model, {})[pipe] = [
            [round(float(m.tn)), round(float(m.fp))],
            [round(float(m.fn)), round(float(m.tp))],
        ]
    print(write_widget_data("variable-encoding-head-to-head", payload))


def main() -> None:
    part1()
    part2()
    part3()
    part4()
    part5()
    part6()
    part7()
    part8()


if __name__ == "__main__":
    pd.set_option("display.width", 120)
    main()
