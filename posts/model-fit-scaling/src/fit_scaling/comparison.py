"""Compare a small model with a large one, metric by metric, on training and held-out rows."""

from __future__ import annotations

from typing import NamedTuple

import numpy as np
import pandas as pd

from . import artifacts

TRAINING, FOLDS = "train", "cv5"
CLOSE = 0.0005  # a smaller change than this is no change


class Metric(NamedTuple):
    """One metric, and the value that a better model brings it closer to."""

    kind: str
    name: str
    column: str
    goal: float  # -inf when lower is better, inf when higher is better
    family: str = "mle"
    table: str = "scores"


LOW, HIGH = -np.inf, np.inf
PENALISED = (
    Metric("Information criteria", "AIC", "aic", LOW, table="fits"),
    Metric("Information criteria", "AICc", "aicc", LOW, table="fits"),
    Metric("Information criteria", "BIC", "bic", LOW, table="fits"),
)
BAYESIAN = (
    Metric("Information criteria", "WAIC", "waic", LOW, "bayes", "fits"),
    Metric("Information criteria", "PSIS-LOO", "loo", LOW, "bayes", "fits"),
)
CLASSIFICATION = (
    Metric("Proper score", "Log loss", "log_loss", LOW),
    Metric("Proper score", "Log skill score", "log_skill", HIGH),
    Metric("Proper score", "Brier score", "brier", LOW),
    Metric("Proper score", "Brier skill score", "brier_skill", HIGH),
    Metric("Calibration", "ECE, equal-width groups", "ece_width", LOW),
    Metric("Calibration", "ECE, equal-count groups", "ece_count", LOW),
    Metric("Calibration", "Intercept, size of α", "alpha", 0.0),
    Metric("Calibration", "Slope β", "beta", 1.0),
    Metric("Ranking and accuracy", "AUC", "auc", HIGH),
    Metric("Ranking and accuracy", "PR-AUC", "pr_auc", HIGH),
    Metric("Ranking and accuracy", "Accuracy", "accuracy", HIGH),
    *PENALISED,
    *BAYESIAN,
)
REGRESSION = (
    Metric("Proper score", "Log loss", "log_score", LOW),
    Metric("Proper score", "CRPS", "crps", LOW),
    Metric("Proper score", "RPS, nine thresholds", "rps", LOW),
    Metric("Calibration", "Intercept, size of α", "alpha", 0.0),
    Metric("Calibration", "Slope β", "beta", 1.0),
    Metric("Distance", "RMSE", "rmse", LOW),
    Metric("Distance", "MAE", "mae", LOW),
    Metric("Distance", "R²", "r2", HIGH),
    *PENALISED,
    Metric("Information criteria", "Mallows's Cp", "cp", LOW, table="fits"),
    *BAYESIAN,
)


def distance(values: pd.DataFrame, goal: float) -> pd.DataFrame:
    """How far a metric is from its best value: lower is better for every metric."""
    if np.isinf(goal):
        return -values if goal > 0 else values
    return (values - goal).abs()


def verdict(change: np.ndarray) -> str:
    """What the metric says about the larger model, if every seed says the same."""
    if (change > CLOSE).all():
        return "worse"
    if (change < -CLOSE).all():
        return "better"
    return "no change" if (np.abs(change) <= CLOSE).all() else "seeds differ"


def compare(
    dataset: str, metrics: tuple[Metric, ...], small: int, large: int, **keep: object
) -> pd.DataFrame:
    """Every metric at two sizes, on the training rows and on the held-out rows.

    ``small`` and ``large`` hold averages over the seeds. For the intercept α, whose sign
    differs from seed to seed, they are averages of its size.
    """
    tables = {
        name: artifacts.load(dataset, name, **keep) for name in ("scores", "fits")
    }
    out = []
    for metric in metrics:
        frame = tables[metric.table]
        frame = frame[frame["family"] == metric.family]
        rows = {"Training": frame}
        if metric.table == "scores":
            rows = {
                "Training": frame[frame["split"] == TRAINING],
                "Held-out": frame[frame["split"] == FOLDS],
            }
        for where, part in rows.items():
            values = part.pivot(index="p", columns="seed", values=metric.column)
            few, many = distance(values, metric.goal).loc[[small, large]].to_numpy()
            shown = values.abs() if metric.goal == 0 else values
            out.append(
                {
                    "kind": metric.kind,
                    "metric": metric.name,
                    "rows": where,
                    "small": float(shown.loc[small].mean()),
                    "large": float(shown.loc[large].mean()),
                    "verdict": verdict(many - few),
                }
            )
    return pd.DataFrame(out)
