"""Let each metric choose a number of features, and price the choice on fresh test rows."""

from __future__ import annotations

from typing import NamedTuple

import numpy as np
import pandas as pd

from . import artifacts


class Rule(NamedTuple):
    """Choose the size at which one metric is best."""

    table: str
    column: str
    split: str = ""
    sign: int = 1  # 1 when lower is better, -1 when higher is better


TRAINING, FOLDS = "train", "cv5"
CLASSIFICATION = {
    "Training log loss": Rule("scores", "log_loss", TRAINING),
    "AIC": Rule("fits", "aic"),
    "AICc": Rule("fits", "aicc"),
    "BIC": Rule("fits", "bic"),
    "WAIC": Rule("fits", "waic"),
    "PSIS-LOO": Rule("fits", "loo"),
    "Out-of-bag log loss": Rule("fits", "oob"),
    "5-fold log loss": Rule("scores", "log_loss", FOLDS),
    "5-fold Brier score": Rule("scores", "brier", FOLDS),
    "5-fold AUC": Rule("scores", "auc", FOLDS, -1),
    "5-fold accuracy": Rule("scores", "accuracy", FOLDS, -1),
}
REGRESSION = {
    "Training log loss": Rule("scores", "log_score", TRAINING),
    "AIC": Rule("fits", "aic"),
    "AICc": Rule("fits", "aicc"),
    "BIC": Rule("fits", "bic"),
    "Mallows's Cp": Rule("fits", "cp"),
    "WAIC": Rule("fits", "waic"),
    "PSIS-LOO": Rule("fits", "loo"),
    "Out-of-bag squared error": Rule("fits", "oob"),
    "5-fold log loss": Rule("scores", "log_score", FOLDS),
    "5-fold RMSE": Rule("scores", "rmse", FOLDS),
}


def regret(
    dataset: str,
    family: str,
    path: str,
    rules: dict[str, Rule] | None = None,
    kind: str = "gaussian",
    **keep: object,
) -> pd.DataFrame:
    """The size that each rule picks in each seed, and what the choice costs.

    ``regret`` is the log loss on fresh test rows at the chosen size, minus the lowest log
    loss on those rows at any size. A tie goes to the smaller size.
    """
    keep = {"family": family, "path": path, "labels": "real", **keep}
    if path != "signal":
        keep["kind"] = kind
    scores = artifacts.load(dataset, "scores", **keep)
    fits = artifacts.load(dataset, "fits", **keep)
    keep.pop("family")
    designs = artifacts.load(dataset, "designs", **keep)
    loss = "log_loss" if "log_loss" in scores else "log_score"
    rules = rules or (CLASSIFICATION if loss == "log_loss" else REGRESSION)
    fresh = scores[scores["split"] == "test"].pivot(
        index="p", columns="seed", values=loss
    )
    junk = designs.pivot(index="p", columns="seed", values="noise")
    out = []
    for name, rule in rules.items():
        table = fits if rule.table == "fits" else scores
        if rule.split:
            table = table[table["split"] == rule.split]
        if rule.column not in table or table[rule.column].isna().all():
            continue
        values = rule.sign * table.pivot(index="p", columns="seed", values=rule.column)
        chosen = values.replace([np.inf, -np.inf], np.nan).idxmin()
        for seed, p in chosen.items():
            out.append(
                {
                    "rule": name,
                    "seed": seed,
                    "p": int(p),
                    "noise": int(junk.at[p, seed]),
                    "log_loss": float(fresh.at[p, seed]),
                    "regret": float(fresh.at[p, seed] - fresh[seed].min()),
                    "best_p": int(fresh[seed].idxmin()),
                }
            )
    return pd.DataFrame(out)
