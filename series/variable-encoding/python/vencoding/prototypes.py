"""Vector quantisation and prototype encodings."""

from __future__ import annotations

import numpy as np
from sklearn.cluster import KMeans
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold


def centroids(X, k: int, seed: int = 0):
    return KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X).cluster_centers_


def distances(X, C) -> np.ndarray:
    return np.linalg.norm(np.asarray(X)[:, None, :] - np.asarray(C)[None, :, :], axis=2)


def hard(z: np.ndarray) -> np.ndarray:
    return np.eye(z.shape[1])[np.argmin(z, axis=1)]


def triangle(z: np.ndarray) -> np.ndarray:
    return np.maximum(0.0, z.mean(axis=1, keepdims=True) - z)


def rbf(z: np.ndarray, bandwidth: float | None = None) -> np.ndarray:
    bandwidth = np.median(z) if bandwidth is None else bandwidth
    return np.exp(-(z**2) / (2 * bandwidth**2))


def encode(X, C, kind: str, bandwidth: float | None = None) -> np.ndarray:
    z = distances(X, C)
    if kind == "hard":
        return hard(z)
    if kind == "triangle":
        return triangle(z)
    if kind == "rbf":
        return rbf(z, bandwidth)
    raise ValueError(kind)


def cv_score(X, y, C, kind: str, alpha: float = 1.0, folds: int = 5, seed: int = 0):
    F = encode(X, C, kind)
    scores = []
    for tr, va in KFold(folds, shuffle=True, random_state=seed).split(F):
        model = Ridge(alpha=alpha).fit(F[tr], y[tr])
        scores.append(model.score(F[va], y[va]))
    return float(np.mean(scores))


def sweep_k(X, y, ks=range(2, 13), kinds=("hard", "triangle", "rbf"), seed: int = 0):
    rows = []
    for k in ks:
        C = centroids(X, k, seed)
        for kind in kinds:
            rows.append(
                {"k": k, "kind": kind, "r2": cv_score(X, y, C, kind, seed=seed)}
            )
    return rows


def region_grid(C, kind: str, xlim, ylim, n: int = 60, bandwidth: float | None = None):
    xs = np.linspace(xlim[0], xlim[1], n)
    ys = np.linspace(ylim[0], ylim[1], n)
    xx, yy = np.meshgrid(xs, ys)
    P = np.column_stack([xx.ravel(), yy.ravel()])
    z = distances(P, C)
    if kind == "hard":
        val = np.argmin(z, axis=1)
    elif kind == "triangle":
        val = triangle(z).max(axis=1)
    elif kind == "rbf":
        val = rbf(z, bandwidth).max(axis=1)
    else:
        raise ValueError(kind)
    return xs, ys, val.reshape(n, n)
