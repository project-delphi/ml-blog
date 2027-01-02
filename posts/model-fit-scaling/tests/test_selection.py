"""Each rule picks the size at which its own metric is best, and test rows set the price."""

import numpy as np
import pandas as pd
import pytest
from fit_scaling import selection

SIZES = [10, 20, 40]
TEST_LOSS = [0.50, 0.55, 0.70]


@pytest.fixture
def tables(monkeypatch):
    """Two seeds of a sweep in which the training rows flatter the largest model."""
    key = {"labels": "real", "path": "noise", "kind": "gaussian", "family": "mle"}
    scores, fits, designs = [], [], []
    for seed in (0, 1):
        for i, p in enumerate(SIZES):
            row = {**key, "seed": seed, "p": p}
            scores += [
                {**row, "split": "train", "log_loss": 0.4 - 0.1 * i, "auc": 0.8},
                {**row, "split": "cv5", "log_loss": [0.52, 0.51, 0.9][i], "auc": 0.7},
                {**row, "split": "test", "log_loss": TEST_LOSS[i], "auc": 0.7},
            ]
            fits.append(
                {
                    **row,
                    "aic": [0.5, 0.6, np.inf][i],
                    "bic": np.nan,
                    "loo": [0.52, 0.55, 0.3][i],
                    "khat_bad": [0.0, 0.02, 0.6][i],
                }
            )
            designs.append({**row, "noise": p - 10})
    # In the second seed the ranking of the held-out rows prefers the middle size.
    scores[-5]["auc"] = 0.9
    made = {"scores": scores, "fits": fits, "designs": designs}

    def load(dataset, table="scores", **keep):
        frame = pd.DataFrame(made[table])
        for column, value in keep.items():
            frame = frame[frame[column] == value]
        return frame.reset_index(drop=True)

    monkeypatch.setattr(selection.artifacts, "load", load)


def test_every_rule_picks_its_own_best_size(tables):
    found = selection.regret("made-up", "mle", "noise")
    chosen = found.pivot(index="rule", columns="seed", values="p")
    assert list(chosen.loc["Training log loss"]) == [40, 40]
    assert list(chosen.loc["AIC"]) == [10, 10]
    assert list(chosen.loc["5-fold log loss"]) == [20, 20]
    # AUC counts upwards, and a tie goes to the smaller size.
    assert list(chosen.loc["5-fold AUC"]) == [10, 20]
    # A criterion that the family does not have leaves no row.
    assert "BIC" not in chosen.index


def test_slack_buys_a_smaller_model(tables):
    rules = {
        f"slack {slack}": selection.Rule("scores", "log_loss", "cv5", slack=slack)
        for slack in (0, 0.005, 0.02)
    }
    found = selection.regret("made-up", "mle", "noise", rules)
    assert list(found.groupby("rule", sort=False)["p"].max()) == [20, 20, 10]


def test_flagged_sizes_can_be_skipped(tables):
    loo = selection.Rule("fits", "loo")
    rules = {"trusting": loo, "careful": loo._replace(flags="khat_bad")}
    found = selection.regret("made-up", "mle", "noise", rules)
    assert list(found.groupby("rule", sort=False)["p"].max()) == [40, 10]


def test_the_price_is_the_loss_on_test_rows(tables):
    found = selection.regret("made-up", "mle", "noise").set_index(["rule", "seed"])
    row = found.loc[("5-fold log loss", 0)]
    assert row["log_loss"] == pytest.approx(0.55)
    assert row["regret"] == pytest.approx(0.05)
    assert row["noise"] == 10
    assert (found["best_p"] == 10).all()
    assert (found["regret"] >= 0).all()
