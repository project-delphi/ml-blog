"""Synthetic data where the true answer is known.

The null generators draw from one population, so any difference a method reports
between the clusters found in them is an artefact of having clustered first.
"""

import numpy as np
from scipy import stats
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


def copula_pair(n: int, family: str, theta: float, seed: int, scale=(1.0, 1.0)):
    """``n`` rows of two features with normal marginals joined by a chosen copula.

    ``family`` is ``"gaussian"`` (``theta`` is the correlation of the normal
    scores) or ``"clayton"`` (``theta > 0``; the features fall together, with
    lower tail dependence ``2 ** (-1 / theta)`` and Kendall's tau
    ``theta / (theta + 2)``). ``scale`` multiplies each feature's SD, which
    changes the marginals and leaves the copula alone.
    """
    rng = np.random.default_rng(seed)
    if family == "gaussian":
        Z = rng.multivariate_normal([0, 0], [[1, theta], [theta, 1]], n)
    elif family == "clayton":
        u, w = rng.uniform(size=(2, n))
        v = ((w ** (-theta / (1 + theta)) - 1) * u ** (-theta) + 1) ** (-1 / theta)
        Z = stats.norm.ppf(np.column_stack([u, v]))
    else:
        raise ValueError(f"unknown copula family {family!r}")
    return Z * np.asarray(scale, float)


def clayton_matching(rho: float) -> float:
    """The Clayton parameter with the same Kendall's tau as a Gaussian copula ``rho``."""
    tau = 2 / np.pi * np.arcsin(rho)
    return 2 * tau / (1 - tau)
