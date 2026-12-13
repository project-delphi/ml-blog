"""Ordinal targets: cumulative logits, thresholds and CORAL."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import cohen_kappa_score


def cumulative_probs(eta: float, cuts) -> np.ndarray:
    cuts = np.asarray(cuts, float)
    c = 1.0 / (1.0 + np.exp(-(cuts - eta)))
    return np.r_[c, 1.0]


def class_probs(eta: float, cuts) -> np.ndarray:
    c = cumulative_probs(eta, cuts)
    return np.diff(c)


def ols_round(eta: float, cuts) -> int:
    return int(np.argmin(np.abs(np.asarray(cuts + [np.inf]) - eta)))


def coral_targets(y) -> np.ndarray:
    y = np.asarray(y)
    k = int(y.max()) + 1
    return (y[:, None] > np.arange(k - 1)[None, :]).astype(int)


def qwk(y_true, y_pred) -> float:
    y_true = np.asarray(y_true, dtype=int)
    y_pred = np.asarray(y_pred, dtype=int)
    return float(cohen_kappa_score(y_true, y_pred, weights="quadratic"))


def fit_proportional_odds(X, y, dist="logit"):
    """Fit a cumulative-link model with statsmodels' OrderedModel."""
    from statsmodels.miscmodels.ordinal_model import OrderedModel

    model = OrderedModel(y, X, distr=dist)
    return model.fit(method="bfgs", disp=False, maxiter=500)


def predict_ordinal(result, X, levels=None) -> np.ndarray:
    p = result.predict(X)
    codes = np.asarray(p).argmax(axis=1)
    if levels is None:
        return codes
    return np.asarray(levels)[codes]
