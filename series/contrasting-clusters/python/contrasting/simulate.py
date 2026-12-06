"""Synthetic data where the true answer is known.

The null generators draw from one population, so any difference a method reports
between the clusters found in them is an artefact of having clustered first.
"""

import numpy as np
from sklearn.cluster import KMeans


def null_blob(n: int, p: int, seed: int) -> np.ndarray:
    """``n`` rows from one standard normal in ``p`` dimensions: nothing to find."""
    return np.random.default_rng(seed).standard_normal((n, p))


def cluster_null(n: int, p: int, k: int, seed: int):
    """One Gaussian blob, then k-means into ``k`` clusters.

    Returns:
        ``(X, labels)``.
    """
    X = null_blob(n, p, seed)
    labels = KMeans(k, n_init=10, random_state=seed).fit_predict(X)
    return X, labels


def shifted_groups(n: int, p: int, shift: float, informative: int, seed: int):
    """Two equal groups; the first ``informative`` features differ by ``shift`` SDs.

    Returns:
        ``(X, group)``, with ``group`` in {0, 1}.
    """
    rng = np.random.default_rng(seed)
    group = np.repeat([0, 1], [n // 2, n - n // 2])
    X = rng.standard_normal((n, p))
    X[group == 1, :informative] += shift
    return X, group
