"""Clustering scores against held-back labels.

ACC is accuracy after the best one-to-one matching of clusters to classes
(Hungarian algorithm), the convention of the DEC, IDEC, VaDE, SCAN and CC papers.
NMI and ARI need no matching. Labels are never used in training.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score


def confusion(y: np.ndarray, pred: np.ndarray) -> np.ndarray:
    k = max(int(y.max()), int(pred.max())) + 1
    m = np.zeros((k, k), dtype=np.int64)
    np.add.at(m, (pred, y), 1)
    return m


def matching(y: np.ndarray, pred: np.ndarray) -> dict[int, int]:
    """Cluster id -> class id that maximises total agreement."""
    m = confusion(y, pred)
    rows, cols = linear_sum_assignment(-m)
    return {int(r): int(c) for r, c in zip(rows, cols)}


def acc(y: np.ndarray, pred: np.ndarray) -> float:
    m = confusion(y, pred)
    rows, cols = linear_sum_assignment(-m)
    return float(m[rows, cols].sum() / len(y))


def scores(y: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    return {
        "acc": acc(y, pred),
        "nmi": float(normalized_mutual_info_score(y, pred)),
        "ari": float(adjusted_rand_score(y, pred)),
    }


def neighbour_purity(
    Z: np.ndarray, y: np.ndarray, ks=(1, 5, 10, 20, 50), metric: str = "euclidean"
) -> dict[int, float]:
    """Fraction of each point's k nearest neighbours that share its label."""
    from sklearn.neighbors import NearestNeighbors

    kmax = max(ks)
    nn = NearestNeighbors(n_neighbors=kmax + 1, metric=metric).fit(Z)
    idx = nn.kneighbors(Z, return_distance=False)[:, 1:]
    same = y[idx] == y[:, None]
    return {int(k): float(same[:, :k].mean()) for k in ks}


def neighbour_overlap(A: np.ndarray, B: np.ndarray, k: int = 10) -> float:
    """Mean fraction of each point's k nearest neighbours in A that are also in B's."""
    from sklearn.neighbors import NearestNeighbors

    ia = NearestNeighbors(n_neighbors=k + 1).fit(A).kneighbors(A, return_distance=False)
    ib = NearestNeighbors(n_neighbors=k + 1).fit(B).kneighbors(B, return_distance=False)
    ia, ib = ia[:, 1:], ib[:, 1:]
    return float(np.mean([len(set(a) & set(b)) / k for a, b in zip(ia, ib)]))
