"""Comparing two clusters on more features than rows."""

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


class ModuleScore(BaseEstimator, TransformerMixin):
    """One score per row: the mean of the ``k`` features most raised in class 1,
    minus the mean of the ``k`` most lowered, each standardised.

    The features are chosen in ``fit`` by Welch's t statistic, so inside a
    scikit-learn pipeline they are chosen from the training rows alone.
    """

    def __init__(self, k: int = 25):
        self.k = k

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y)
        if 2 * self.k > X.shape[1]:
            raise ValueError(
                f"k={self.k} needs {2 * self.k} features, got {X.shape[1]}"
            )
        a, b = X[y == 1], X[y == 0]
        se = np.sqrt(a.var(0, ddof=1) / len(a) + b.var(0, ddof=1) / len(b))
        with np.errstate(invalid="ignore", divide="ignore"):
            t = np.nan_to_num((a.mean(0) - b.mean(0)) / se)
        order = np.argsort(t)
        self.up_, self.down_ = order[-self.k :], order[: self.k]
        self.mean_, self.sd_ = X.mean(0), X.std(0)
        self.sd_[self.sd_ == 0] = 1.0
        return self

    def transform(self, X):
        Z = (np.asarray(X, float) - self.mean_) / self.sd_
        return (Z[:, self.up_].mean(1) - Z[:, self.down_].mean(1))[:, None]


def shrunken_genes(model) -> np.ndarray:
    """Which features a fitted shrunken-centroid model still uses.

    ``model`` is a fitted ``sklearn.neighbors.NearestCentroid`` with a
    ``shrink_threshold``; a feature is dropped when every class's shrunken
    deviation from the overall centroid is zero.
    """
    return (np.abs(model.deviations_) > 0).any(axis=0)
