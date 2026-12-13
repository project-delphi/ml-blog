"""Contrast matrices, design matrices and ridge paths."""

from __future__ import annotations

import numpy as np
import pandas as pd


def contrast_matrix(kind: str, k: int) -> np.ndarray:
    """Return a (k-1, k) contrast matrix whose rows sum to zero.

    ``treatment`` uses the first level as reference and is not row-centred in
    the sum-to-zero sense; its rows are the K-1 indicator contrasts.
    """
    if k < 2:
        raise ValueError("need at least two levels")
    if kind == "treatment":
        # Indicators for levels 1..K-1; level 0 is the reference.
        return np.eye(k)[1:]
    if kind == "sum":
        c = np.zeros((k - 1, k))
        c[:, : k - 1] = np.eye(k - 1)
        c[:, -1] = -1.0
        return c
    if kind == "helmert":
        # R's contr.helmert: rows [-1, ..., -1, i, 0, ...].
        c = np.zeros((k - 1, k))
        for i in range(1, k):
            c[i - 1, :i] = -1.0
            c[i - 1, i] = float(i)
        return c
    if kind == "poly":
        # Orthogonal polynomial contrasts on equally spaced levels, as R's
        # contr.poly.  QR on the Vandermonde matrix gives the same span.
        x = np.arange(k) - (k - 1) / 2
        v = np.vander(x, k, increasing=True)
        q, _ = np.linalg.qr(v)
        # Drop the constant column, then orient so the linear term increases.
        c = q[:, 1:].T
        for i in range(c.shape[0]):
            if c[i, -1] < 0:
                c[i] *= -1
        return c
    if kind == "onehot":
        return np.eye(k)
    raise ValueError(f"unknown contrast {kind!r}")


def design(groups, kind: str = "treatment", intercept: bool = True, levels=None):
    """Design matrix for a single categorical variable.

    ``treatment``, ``sum``, ``helmert`` and ``poly`` give K columns with an
    intercept (full rank).  ``onehot`` gives K columns without an intercept.
    """
    levels = list(pd.unique(groups)) if levels is None else list(levels)
    idx = pd.Categorical(groups, categories=levels).codes
    if kind == "onehot":
        X = np.eye(len(levels))[idx]
        names = [f"{kind}[{lv}]" for lv in levels]
        return X, names, levels
    c = contrast_matrix(kind, len(levels))
    X = np.column_stack([np.ones(len(idx)), c.T[idx]])
    names = ["(Intercept)"] + [f"{kind}[{lv}]" for lv in levels[:-1]]
    if kind == "treatment":
        names = ["(Intercept)"] + [f"{lv}" for lv in levels[1:]]
    if kind == "poly":
        names = ["(Intercept)"] + [f"poly[{i + 1}]" for i in range(len(levels) - 1)]
    return X, names, levels


def fit_ols(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta


def ridge_path(X: np.ndarray, y: np.ndarray, lambdas, intercept_col: int | None = 0):
    """Ridge coefficients with the intercept unpenalised, for a lambda grid."""
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    n, p = X.shape
    xm = X.mean(axis=0)
    ym = y.mean()
    Xc = X - xm
    yc = y - ym
    if intercept_col is not None:
        Xc[:, intercept_col] = 0.0
    out = []
    for lam in np.atleast_1d(lambdas):
        a = Xc.T @ Xc + lam * np.eye(p)
        beta = np.linalg.solve(a, Xc.T @ yc)
        beta[intercept_col] = ym - xm @ beta if intercept_col is not None else 0.0
        out.append(beta)
    return np.asarray(out)


def group_table(df: pd.DataFrame, group: str, value: str) -> pd.DataFrame:
    g = df.groupby(group, observed=True)[value]
    return pd.DataFrame({"n": g.size(), "mean": g.mean(), "sd": g.std()}).reset_index()
