"""Read the experiment cache back as tables, figures and widget payloads.

Experiment scores are reported as the mean over seeds with the range from the
lowest seed to the highest. In Parts 1 to 3, the threshold sweeps behind the
confusion matrices and the threshold widget come from one split (seed 0), and
the posts say so wherever they quote them; Part 6's sweep covers all five
seeds.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import plot
from .data import CACHE

LABELS = {
    "integer": "integer, alphabetical",
    "integer_frequency": "integer, by frequency",
    "integer_ordered": "integer, education in order",
    "onehot": "one-hot",
    "dummy": "dummy (drop first)",
    "onehot_rare": "one-hot, rare levels lumped",
    "target": "target, cross-fitted",
    "hash64": "hashed, 64 columns",
    "hash1024": "hashed, 1,024 columns",
    "embed8": "embedding, 8 numbers",
    "naive": "target, own label in",
    "smoothed": "target, smoothed, own label in",
    "crossfit": "target, cross-fitted",
    "job": "job (727 levels)",
    "job_age": "job and age",
    "job_age_hours": "job, age and hours",
    "raw": "raw",
    "standard": "standardised",
    "minmax": "min-max, 0 to 1",
    "log": "standardised, capital logged",
    "bins": "8 quantile bins",
    "spline": "cubic splines",
    "number": "grade as a number",
    "smooth": "one-hot, smoothed labels",
    "weighted": "one-hot, rare grades weighted",
    "ordinal": "ordinal, 5 yes/no columns",
    "sigmoid": "14 sigmoids",
    "tuned": "14 sigmoids, thresholds tuned",
    "softmax": "one softmax, top 4",
    "powerset": "one class per combination",
    "log_standard": "log, standardised",
    "smeared": "log, standardised, smeared",
    "logistic": "logistic regression",
    "linear": "linear regression",
    "mlp": "MLP",
    "gbdt": "boosted trees",
}

COLOURS = {
    "integer": plot.PINK,
    "integer_frequency": plot.AMBER,
    "integer_ordered": plot.PURPLE,
    "onehot": plot.BLUE,
    "dummy": plot.GREEN,
    "onehot_rare": plot.GREEN,
    "target": plot.PINK,
    "hash64": plot.AMBER,
    "hash1024": plot.PURPLE,
    "embed8": plot.TEAL,
    "naive": plot.PINK,
    "smoothed": plot.AMBER,
    "crossfit": plot.BLUE,
    "raw": plot.PINK,
    "standard": plot.BLUE,
    "minmax": plot.AMBER,
    "log": plot.TEAL,
    "bins": plot.GREEN,
    "spline": plot.PURPLE,
    "number": plot.PINK,
    "smooth": plot.AMBER,
    "weighted": plot.GREEN,
    "ordinal": plot.PURPLE,
    "sigmoid": plot.BLUE,
    "tuned": plot.PINK,
    "softmax": plot.AMBER,
    "powerset": plot.PURPLE,
    "log_standard": plot.GREEN,
    "smeared": plot.PURPLE,
}

TOKENS = {
    "integer": "c4",
    "integer_frequency": "c3",
    "integer_ordered": "c1",
    "onehot": "c5",
    "dummy": "c6",
    "onehot_rare": "c6",
    "target": "c4",
    "hash64": "c3",
    "hash1024": "c1",
    "embed8": "c2",
    "naive": "c4",
    "smoothed": "c3",
    "crossfit": "c5",
    "raw": "c4",
    "standard": "c5",
    "minmax": "c3",
    "log": "c2",
    "bins": "c6",
    "spline": "c1",
    "number": "c4",
    "smooth": "c3",
    "weighted": "c6",
    "ordinal": "c1",
    "sigmoid": "c5",
    "tuned": "c4",
    "softmax": "c3",
    "powerset": "c1",
    "log_standard": "c6",
    "smeared": "c1",
}

# Parts that reuse a short name for a different idea say so here.
PART_LABELS = {
    "multilabel": {"weighted": "14 sigmoids, rare labels weighted"},
    "regression": {
        "raw": "raw dollars",
        "standard": "dollars, standardised",
        "log": "log dollars",
    },
    "head_to_head": {
        "naive": "integer codes, raw numbers",
        "default": "one-hot, standardised",
        "careful": "one-hot, splines",
        "tuned": "one-hot, splines, threshold tuned",
    },
}

# Part 8's pipelines reuse names the earlier parts coloured differently.
PIPELINE_COLOURS = {
    "naive": plot.PINK,
    "default": plot.BLUE,
    "careful": plot.PURPLE,
    "tuned": plot.TEAL,
}
PIPELINE_TOKENS = {"naive": "c4", "default": "c5", "careful": "c1", "tuned": "c2"}


def labels(part: str) -> dict:
    """LABELS with one part's own names in place of the shared ones."""
    return {**LABELS, **PART_LABELS.get(part, {})}


def load(name: str) -> pd.DataFrame:
    """A cached result by name, from ``cache/<name>.csv`` or ``cache/<name>.csv.gz``."""
    path = CACHE / f"{name}.csv"
    return pd.read_csv(path if path.exists() else path.with_suffix(".csv.gz"))


def spread(df: pd.DataFrame, by: list[str], cols: list[str]) -> pd.DataFrame:
    """Mean, min and max over seeds for each column, one row per group."""
    g = df.groupby(by, sort=False)[cols]
    out = g.mean().add_suffix("")
    lo = g.min().add_suffix("_lo")
    hi = g.max().add_suffix("_hi")
    return pd.concat([out, lo, hi], axis=1).reset_index()


def fmt(mean: float, lo: float, hi: float, digits: int = 3) -> str:
    return f"{mean:.{digits}f} ({lo:.{digits}f}–{hi:.{digits}f})"


def md(df: pd.DataFrame, index: bool = True):
    """A table as Markdown.

    An HTML DataFrame output makes Quarto load require.js on the page, which then
    throws "Mismatched anonymous define()" in the console.
    """
    from IPython.display import Markdown

    return Markdown(df.to_markdown(index=index, disable_numparse=True))


def score_table(
    scores: pd.DataFrame, model: str, order: list[str], cols=None, names=None, digits=3
):
    """The scorecard for one model: one row per encoding, 'mean (lo–hi)' cells."""
    cols = cols or ["accuracy", "precision", "recall", "f1"]
    names = names or LABELS
    s = spread(scores[scores.model == model], ["encoding"], cols).set_index("encoding")
    rows = []
    for enc in order:
        r = s.loc[enc]
        rows.append(
            {
                "encoding": names.get(enc, enc),
                **{c: fmt(r[c], r[c + "_lo"], r[c + "_hi"], digits) for c in cols},
            }
        )
    return pd.DataFrame(rows).set_index("encoding")


def mean_of(scores: pd.DataFrame, model: str, enc: str, col: str) -> float:
    s = scores[(scores.model == model) & (scores.encoding == enc)][col]
    return float(s.mean())


def range_of(
    scores: pd.DataFrame, model: str, enc: str, col: str
) -> tuple[float, float]:
    s = scores[(scores.model == model) & (scores.encoding == enc)][col]
    return float(s.min()), float(s.max())


def curve_band(curves: pd.DataFrame, model: str, enc: str, col: str = "val_loss"):
    d = curves[(curves.model == model) & (curves.encoding == enc)]
    g = d.groupby("epoch")[col]
    return (
        g.mean().index.to_numpy(),
        g.mean().to_numpy(),
        g.min().to_numpy(),
        g.max().to_numpy(),
    )


def curve_payload(curves: pd.DataFrame, cols=("val_loss", "train_loss", "f1")) -> dict:
    """{model: {encoding: {col: {x, y, lo, hi}}}} rounded for a widget."""
    out: dict = {}
    for (model, enc), d in curves.groupby(["model", "encoding"], sort=False):
        g = d.groupby("epoch")
        entry = {}
        for c in cols:
            if c not in d:
                continue
            entry[c] = {
                "x": g[c].mean().index.tolist(),
                "y": np.round(g[c].mean().to_numpy(), 4).tolist(),
                "lo": np.round(g[c].min().to_numpy(), 4).tolist(),
                "hi": np.round(g[c].max().to_numpy(), 4).tolist(),
            }
        out.setdefault(model, {})[enc] = entry
    return out


def score_payload(scores: pd.DataFrame, cols) -> dict:
    """{model: {encoding: {col: {mean, lo, hi}}}} for a widget."""
    out: dict = {}
    for (model, enc), d in scores.groupby(["model", "encoding"], sort=False):
        out.setdefault(model, {})[enc] = {
            c: {
                "mean": round(float(d[c].mean()), 4),
                "lo": round(float(d[c].min()), 4),
                "hi": round(float(d[c].max()), 4),
            }
            for c in cols
        }
    return out
