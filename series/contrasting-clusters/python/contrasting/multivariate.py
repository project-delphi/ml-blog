"""Comparing two clusters' spread and shape across many features at once."""

import numpy as np
from scipy.spatial.distance import cdist


def _sums_within(D2, L):
    """Sum of squared distances within each permuted group, one row of ``L`` each."""
    return 0.5 * np.einsum("pi,ij,pj->p", L, D2, L)


def permanova(A, B, resamples: int = 999, seed: int = 0) -> dict:
    """Anderson's PERMANOVA pseudo-F for two clusters on Euclidean distances.

    The null hypothesis is that the clusters share a centroid, but the statistic
    also responds to unequal dispersion, so read it beside :func:`permdisp`. Every
    permutation reassigns rows to clusters keeping the cluster sizes; the p-value
    is ``(1 + k) / (resamples + 1)``, with ``k`` permutations at least as extreme.
    """
    X = np.vstack([A, B])
    n, n_a = len(X), len(A)
    D2 = cdist(X, X, "sqeuclidean")
    rng = np.random.default_rng(seed)
    base = np.r_[np.ones(n_a), np.zeros(n - n_a)]
    L = np.vstack([base] + [rng.permutation(base) for _ in range(resamples)])
    ss_total = D2.sum() / (2 * n)
    ss_within = _sums_within(D2, L) / n_a + _sums_within(D2, 1 - L) / (n - n_a)
    F = (ss_total - ss_within) / (ss_within / (n - 2))
    return {"F": float(F[0]), "p": float((1 + (F[1:] >= F[0]).sum()) / (resamples + 1))}


def permdisp(A, B, resamples: int = 999, seed: int = 0) -> dict:
    """Anderson's test of equal multivariate dispersion for two clusters.

    Each row's Euclidean distance to its own cluster's centroid, then a one-way
    ANOVA F on those distances, with the distances permuted between clusters.
    Returns the F, the p-value and each cluster's mean distance to its centroid.
    """
    A, B = np.asarray(A, float), np.asarray(B, float)
    z = np.r_[
        np.linalg.norm(A - A.mean(0), axis=1), np.linalg.norm(B - B.mean(0), axis=1)
    ]
    n, n_a = len(z), len(A)
    rng = np.random.default_rng(seed)
    perms = np.vstack([z] + [rng.permutation(z) for _ in range(resamples)])
    za, zb = perms[:, :n_a], perms[:, n_a:]
    grand = z.mean()
    between = n_a * (za.mean(1) - grand) ** 2 + (n - n_a) * (zb.mean(1) - grand) ** 2
    within = ((za - za.mean(1, keepdims=True)) ** 2).sum(1) + (
        (zb - zb.mean(1, keepdims=True)) ** 2
    ).sum(1)
    F = between / (within / (n - 2))
    return {
        "F": float(F[0]),
        "p": float((1 + (F[1:] >= F[0]).sum()) / (resamples + 1)),
        "spread_a": float(z[:n_a].mean()),
        "spread_b": float(z[n_a:].mean()),
    }


def contrastive_directions(target, background, alpha: float = 1.0, k: int = 1):
    """Abid and colleagues' contrastive PCA: the leading eigenvectors of
    ``cov(target) - alpha * cov(background)``, directions along which the target
    cluster varies more than the background does. Columns are the directions,
    largest contrast first; the eigenvalues come second.
    """
    diff = np.cov(target, rowvar=False) - alpha * np.cov(background, rowvar=False)
    values, vectors = np.linalg.eigh(diff)
    order = np.argsort(values)[::-1][:k]
    return vectors[:, order], values[order]


def mmd_witness(points, A, B, bandwidth: float | None = None) -> np.ndarray:
    """The witness function of the Gaussian-kernel MMD, evaluated at ``points``.

    Mean kernel similarity to cluster A's rows minus mean similarity to B's:
    positive where A's rows are denser, negative where B's are. The bandwidth
    defaults to the median distance between rows of the two clusters together.
    """
    if bandwidth is None:
        X = np.vstack([A, B])
        bandwidth = np.median(cdist(X, X)[np.triu_indices(len(X), 1)])
    gamma = 1 / (2 * bandwidth**2)
    k_a = np.exp(-gamma * cdist(points, A, "sqeuclidean")).mean(1)
    k_b = np.exp(-gamma * cdist(points, B, "sqeuclidean")).mean(1)
    return k_a - k_b
