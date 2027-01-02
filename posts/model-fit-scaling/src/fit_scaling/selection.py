"""Let each metric choose a number of features, and price the choice on test rows."""

from __future__ import annotations

from itertools import product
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
    slack: float = 0.0  # take the smallest size that comes this close to the best
    flags: str = ""  # skip the sizes at which this share of the rows is above FLAGGED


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
    "Out-of-bag log loss": Rule("fits", "oob"),
    "5-fold log loss": Rule("scores", "log_score", FOLDS),
    "5-fold RMSE": Rule("scores", "rmse", FOLDS),
}


# What the playbook compares: the rules above and two variants. One rounds the size down. The
# other skips the sizes that PSIS-LOO itself flags as unreliable, by a k-hat above 0.7.
PLAYBOOK = [
    *("Training log loss", "AIC", "AICc", "BIC", "WAIC"),
    *("PSIS-LOO", "PSIS-LOO, flagged sizes skipped"),
    *("Out-of-bag log loss", "5-fold log loss", "5-fold log loss, rounded down"),
    *("5-fold AUC", "5-fold accuracy"),
]
SLACK = 0.005
FLAGGED = 0.1


def regret(
    dataset: str,
    family: str,
    path: str,
    rules: dict[str, Rule] | None = None,
    kind: str = "gaussian",
    loss: str = "",
    **keep: object,
) -> pd.DataFrame:
    """The size that each rule picks in each seed, and what the choice costs.

    ``regret`` is the loss on test rows at the chosen size, minus the lowest loss on
    those rows at any size. ``loss`` names the column that prices the choice: the log loss,
    unless another is given. With "recalibrated" it is the log loss after a recalibration
    on the dev rows. A tie goes to the smaller size.
    """
    keep = {"family": family, "path": path, "labels": "real", **keep}
    if path != "signal":
        keep["kind"] = kind
    scores = artifacts.load(dataset, "scores", **keep)
    fits = artifacts.load(dataset, "fits", **keep)
    fresh = scores[scores["split"] == "test"]
    if loss == "recalibrated":
        fresh = artifacts.load(dataset, loss, **keep)
    keep.pop("family")
    designs = artifacts.load(dataset, "designs", **keep)
    binary = "log_loss" in scores
    loss = loss or ("log_loss" if binary else "log_score")
    rules = rules or (CLASSIFICATION if binary else REGRESSION)
    fresh = fresh.pivot(index="p", columns="seed", values=loss)
    junk = designs.pivot(index="p", columns="seed", values="noise")
    out = []
    for name, rule in rules.items():
        table = fits if rule.table == "fits" else scores
        if rule.split:
            table = table[table["split"] == rule.split]
        if rule.column not in table or table[rule.column].isna().all():
            continue
        values = rule.sign * table.pivot(index="p", columns="seed", values=rule.column)
        if rule.flags:
            share = table.pivot(index="p", columns="seed", values=rule.flags)
            values = values.where(share <= FLAGGED)
        values = values.replace([np.inf, -np.inf], np.nan).dropna(axis=1, how="all")
        chosen = (values <= values.min() + rule.slack).idxmax()  # the first True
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


def bills(datasets: list[str], families: list[str]) -> pd.DataFrame:
    """The choices of every rule in ``PLAYBOOK``, along all three paths."""
    out = []
    for dataset in datasets:
        number = dataset in ("synth-linear", "housing")
        known = dict(REGRESSION if number else CLASSIFICATION)
        folds, loo = known["5-fold log loss"], known["PSIS-LOO"]
        known["5-fold log loss, rounded down"] = folds._replace(slack=SLACK)
        known["PSIS-LOO, flagged sizes skipped"] = loo._replace(flags="khat_bad")
        rules = {name: known[name] for name in PLAYBOOK if name in known}
        for family, path in product(families, ("signal", "noise", "interleaved")):
            found = regret(dataset, family, path, rules)
            out.append(found.assign(dataset=dataset, family=family, path=path))
    return pd.concat(out, ignore_index=True)


def price_list(bills: pd.DataFrame) -> pd.DataFrame:
    """Average regret in thousandths of a nat: one row per rule, one column per family.

    Every data set and every path counts the same.
    """
    cells = bills.groupby(["rule", "family", "dataset", "path"])["regret"].mean()
    table = 1000 * cells.groupby(["rule", "family"]).mean().unstack()
    return table.reindex(PLAYBOOK)
