"""Selecting the features that separate two clusters, alone or in correlated groups."""

import numpy as np
import pandas as pd
from scipy.cluster import hierarchy
from scipy.spatial.distance import squareform
from sklearn.linear_model import LogisticRegression


def correlation_groups(X, names, cut: float = 0.5) -> pd.Series:
    """Group features whose absolute correlations average at least ``1 - cut``.

    Average-linkage clustering on the distance ``1 - |r|``, cut at ``cut``. Returns
    each feature's group number, indexed by ``names``.
    """
    dist = 1 - np.abs(np.corrcoef(np.asarray(X, float), rowvar=False))
    np.fill_diagonal(dist, 0)
    tree = hierarchy.linkage(squareform(dist, checks=False), "average")
    return pd.Series(hierarchy.fcluster(tree, cut, "distance"), index=list(names))


def stability_selection(
    Z, y, names, C: float = 0.05, resamples: int = 100, seed: int = 0, groups=None
) -> pd.Series:
    """How often a lasso logistic regression keeps each feature, over half-samples.

    Meinshausen and Buhlmann's stability selection: fit on ``resamples`` random
    halves of the rows and count how often each coefficient is nonzero. ``Z``
    should be standardised so one penalty ``C`` treats every feature alike. With
    ``groups`` (a Series from :func:`correlation_groups`), a group counts as kept
    when any of its members is, and the result is indexed by group.
    """
    Z, y = np.asarray(Z, float), np.asarray(y)
    rng = np.random.default_rng(seed)
    labels = (
        pd.Series(range(Z.shape[1]), index=list(names)) if groups is None else groups
    )
    kept = pd.Series(0.0, index=sorted(labels.unique()))
    for _ in range(resamples):
        rows = rng.choice(len(y), len(y) // 2, replace=False)
        lasso = LogisticRegression(
            l1_ratio=1.0, solver="liblinear", C=C, random_state=0
        )
        nonzero = lasso.fit(Z[rows], y[rows]).coef_[0] != 0
        kept[labels[nonzero].unique()] += 1
    if groups is None:
        kept.index = list(names)
    return kept / resamples
