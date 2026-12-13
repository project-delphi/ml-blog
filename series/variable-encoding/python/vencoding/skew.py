"""Skewed targets: transforms, links, and back-transformation bias."""

from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from sklearn.metrics import mean_absolute_error, mean_squared_error


def boxcox(y):
    return stats.boxcox(np.asarray(y, float))


def yeojohnson(y):
    return stats.yeojohnson(np.asarray(y, float))


def smearing(residuals) -> float:
    return float(np.mean(np.exp(np.asarray(residuals, float))))


def fit_log_ols(df: pd.DataFrame, y: str, xs: list[str]):
    X = sm.add_constant(df[xs])
    model = sm.OLS(np.log(df[y]), X).fit()
    return model


def gamma_glm(df: pd.DataFrame, y: str, xs: list[str]):
    X = sm.add_constant(df[xs])
    return sm.GLM(
        df[y], X, family=sm.families.Gamma(link=sm.families.links.Log())
    ).fit()


def regression_metrics(y_true, y_pred) -> dict:
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    return {
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "mean_bias": float(np.mean(y_pred - y_true)),
        "median_bias": float(np.median(y_pred - y_true)),
    }


def backtransform_curve(
    sigma, lambdas=(0.0, 0.25, 0.5, 0.75, 1.0), n: int = 200_000, seed: int = 0
):
    """Bias of exp(mean log y) under lognormal noise, by transform and sigma."""
    rng = np.random.default_rng(seed)
    z = rng.normal(0, 1, n)
    rows = []
    for lam in lambdas:
        y = np.exp(sigma * z)  # lognormal with median 1
        if lam == 0:
            t = np.log(y)
        else:
            t = (y**lam - 1) / lam
        naive = np.exp(t.mean()) if lam == 0 else (lam * t.mean() + 1) ** (1 / lam)
        smear = np.mean(np.exp(t)) if lam == 0 else np.mean((lam * t + 1) ** (1 / lam))
        rows.append(
            {
                "lambda": lam,
                "naive": float(naive),
                "smearing": float(smear),
                "truth": float(np.mean(y)),
            }
        )
    return pd.DataFrame(rows)
