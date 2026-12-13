"""Binning, thermometer, tent and B-spline bases."""

from __future__ import annotations

import numpy as np
from scipy.interpolate import BSpline
from sklearn.model_selection import KFold


def edges_equal(x, k: int) -> np.ndarray:
    return np.linspace(np.min(x), np.max(x), k + 1)


def edges_quantile(x, k: int) -> np.ndarray:
    return np.unique(np.quantile(x, np.linspace(0, 1, k + 1)))


def onehot_bins(x, edges) -> np.ndarray:
    idx = np.clip(np.searchsorted(edges, x, side="right") - 1, 0, len(edges) - 2)
    return np.eye(len(edges) - 1)[idx]


def thermometer(x, edges) -> np.ndarray:
    """Cumulative threshold indicators, one column per interior cut."""
    cuts = np.asarray(edges)[1:-1]
    return (x[:, None] > cuts[None, :]).astype(float)


def tent(x, knots) -> np.ndarray:
    """Piecewise-linear triangular basis on a knot sequence."""
    knots = np.asarray(knots, float)
    out = np.zeros((len(x), len(knots)))
    for j, t in enumerate(knots):
        left = (x - knots[j - 1]) / (t - knots[j - 1]) if j > 0 else 0.0
        right = (knots[j + 1] - x) / (knots[j + 1] - t) if j < len(knots) - 1 else 0.0
        out[:, j] = np.maximum(0, np.minimum(left, right))
    return out


def bspline(x, df: int) -> np.ndarray:
    """Cubic B-spline basis with exactly ``df`` columns (df >= 4)."""
    if df < 4:
        raise ValueError("cubic B-spline needs df >= 4")
    x = np.asarray(x, float)
    lo, hi = x.min(), x.max()
    inner = np.quantile(x, np.linspace(0, 1, df - 2))[1:-1]
    t = np.r_[[lo] * 4, inner, [hi] * 4]
    return BSpline.design_matrix(x, t, 3).toarray()


def basis_matrix(x, kind: str, k: int) -> np.ndarray:
    if kind == "equal":
        return onehot_bins(x, edges_equal(x, k))
    if kind == "quantile":
        return onehot_bins(x, edges_quantile(x, k))
    if kind == "thermometer":
        return thermometer(x, edges_equal(x, k))
    if kind == "tent":
        return tent(x, np.linspace(np.min(x), np.max(x), k))
    if kind == "bspline":
        return bspline(x, k)
    raise ValueError(kind)


def fit_basis(x, y, kind: str, k: int, grid=None, folds: int = 5, seed: int = 0):
    B = basis_matrix(np.asarray(x), kind, k)
    beta, *_ = np.linalg.lstsq(B, y, rcond=None)
    pred = B @ beta
    rmse = float(np.sqrt(np.mean((pred - y) ** 2)))
    cv = []
    for tr, va in KFold(folds, shuffle=True, random_state=seed).split(B):
        b, *_ = np.linalg.lstsq(B[tr], y[tr], rcond=None)
        cv.append(np.mean((B[va] @ b - y[va]) ** 2))
    out = {
        "kind": kind,
        "k": k,
        "rmse": rmse,
        "cv_rmse": float(np.sqrt(np.mean(cv))),
        "beta": beta,
        "B": B,
    }
    if grid is not None:
        out["grid"] = np.asarray(grid)
        out["grid_pred"] = basis_matrix(np.asarray(grid), kind, k) @ beta
    return out


def sweep(
    x,
    y,
    kinds=("equal", "quantile", "thermometer", "tent", "bspline"),
    ks=range(2, 13),
    folds: int = 5,
) -> list[dict]:
    return [fit_basis(x, y, kind, k, folds=folds) for kind in kinds for k in ks]
