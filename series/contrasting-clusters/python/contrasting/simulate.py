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


PAIR_KINDS = ("none", "spread", "copula", "swapped")


def pair_clusters(kind: str, seed: int, n: int = 500, rho: float = 0.7):
    """Two clusters of two features: the worked example of Parts 13-16.

    Cluster A has normal marginals joined by a Gaussian copula with correlation
    ``rho``. Cluster B differs by ``kind``:

    - ``"none"``: B is drawn like A.
    - ``"spread"``: B's features are 1.5 times as wide; same copula.
    - ``"copula"``: B has a Clayton copula with A's Kendall's tau, so the same
      marginals and nearly the same correlation, but the features fall together.
    - ``"swapped"``: the copula difference with the clusters' roles swapped (A is
      the Clayton one).

    A is drawn with ``seed`` and B with ``seed + 1``. Returns ``(A, B)``.
    """
    theta = clayton_matching(rho)
    gauss = copula_pair(n, "gaussian", rho, seed)
    if kind == "none":
        return gauss, copula_pair(n, "gaussian", rho, seed + 1)
    if kind == "spread":
        return gauss, copula_pair(n, "gaussian", rho, seed + 1, (1.5, 1.5))
    if kind == "copula":
        return gauss, copula_pair(n, "clayton", theta, seed + 1)
    if kind == "swapped":
        return copula_pair(n, "clayton", theta, seed), copula_pair(
            n, "gaussian", rho, seed + 1
        )
    raise ValueError(f"unknown kind {kind!r}")


def rejection_rates(tests: dict, kinds, studies: int = 200, seed: int = 0, alpha=0.05):
    """Share of simulated studies in which each test rejects at ``alpha``.

    ``tests`` maps a name to ``f(A, B, seed) -> p``. Study ``i`` of every kind
    draws its clusters with :func:`pair_clusters` at seed ``seed + 2 i``, so two
    posts that run the same tests on the same seeds report the same rates.
    Studies run in parallel. Returns a DataFrame, kinds by tests.
    """
    import pandas as pd
    from joblib import Parallel, delayed

    def one(kind, i):
        A, B = pair_clusters(kind, seed + 2 * i)
        return {name: f(A, B, i) <= alpha for name, f in tests.items()}

    rows = {}
    for kind in kinds:
        hits = Parallel(n_jobs=-1)(delayed(one)(kind, i) for i in range(studies))
        rows[kind] = pd.DataFrame(hits).mean()
    return pd.DataFrame(rows).T
