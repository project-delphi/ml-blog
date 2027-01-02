"""Compare a small model with a large one, metric by metric, on three sets of rows."""

from __future__ import annotations

from typing import NamedTuple

import numpy as np
import pandas as pd

from . import artifacts

ROWS = {"Training": "train", "Dev": "cv5", "Test": "test"}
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
    Metric(
        "Information criteria",
        "AIC, Akaike’s information criterion",
        "aic",
        LOW,
        table="fits",
    ),
    Metric(
        "Information criteria",
        "AICc, which adds more to large models",
        "aicc",
        LOW,
        table="fits",
    ),
    Metric(
        "Information criteria",
        "BIC, which adds 3.45 times as much as AIC",
        "bic",
        LOW,
        table="fits",
    ),
)
BAYESIAN = (
    Metric(
        "Information criteria",
        "WAIC, Bayesian model (Part 5)",
        "waic",
        LOW,
        "bayes",
        "fits",
    ),
    Metric(
        "Information criteria",
        "PSIS-LOO, Bayesian model (Part 5)",
        "loo",
        LOW,
        "bayes",
        "fits",
    ),
)
CLASSIFICATION = (
    Metric("Proper score", "Log loss", "log_loss", LOW),
    Metric(
        "Proper score",
        "Log skill score: 1 is perfect, 0 no better than forecasting 50% for everyone",
        "log_skill",
        HIGH,
    ),
    Metric("Proper score", "Brier score", "brier", LOW),
    Metric(
        "Proper score",
        "Brier skill score: the same for the Brier score",
        "brier_skill",
        HIGH,
    ),
    Metric("Ranking and accuracy", "AUC", "auc", HIGH),
    Metric(
        "Ranking and accuracy",
        "PR-AUC, average share of yes among the top forecasts",
        "pr_auc",
        HIGH,
    ),
    Metric("Ranking and accuracy", "Accuracy", "accuracy", HIGH),
    Metric(
        "Calibration",
        "Expected calibration error (ECE), average distance of the reliability curve "
        "from the diagonal, groups of equal width",
        "ece_width",
        LOW,
    ),
    Metric("Calibration", "ECE, groups of equal count", "ece_count", LOW),
    Metric("Calibration", "Intercept α, without its sign", "alpha", 0.0),
    Metric("Calibration", "Slope β", "beta", 1.0),
    *PENALISED,
    *BAYESIAN,
)
REGRESSION = (
    Metric(
        "Proper score",
        "Log loss, −log of the height of a normal curve around the forecast, "
        "at the outcome",
        "log_score",
        LOW,
    ),
    Metric(
        "Proper score",
        "CRPS, the Brier score of “is *y* below *t*?”, added up over all *t*",
        "crps",
        LOW,
    ),
    Metric("Proper score", "RPS, the same over nine values of *t*", "rps", LOW),
    Metric("Distance", "RMSE", "rmse", LOW),
    Metric("Distance", "MAE", "mae", LOW),
    Metric("Distance", "R²", "r2", HIGH),
    Metric("Calibration", "Intercept α, without its sign", "alpha", 0.0),
    Metric("Calibration", "Slope β", "beta", 1.0),
    *PENALISED,
    Metric(
        "Information criteria",
        "Mallows's Cp, AIC for squared error",
        "cp",
        LOW,
        table="fits",
    ),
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
    """Every metric at two sizes, on the training rows, the dev rows and the test rows.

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
                name: frame[frame["split"] == split] for name, split in ROWS.items()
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
