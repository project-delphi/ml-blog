"""Comparing how features move together in two clusters."""

import itertools

import numpy as np
import pandas as pd
from scipy import stats


def pseudo_observations(X) -> np.ndarray:
    """Each column's ranks divided by ``n + 1``: an estimate of the copula's sample.

    The result keeps how the features move together and discards each feature's
    own distribution, so any increasing transform of a column leaves it unchanged.
    """
    X = np.asarray(X, float)
    return stats.rankdata(X, axis=0) / (len(X) + 1)


def fisher_z_test(r_a: float, n_a: int, r_b: float, n_b: int) -> dict:
    """Two-sided test that two independent samples share a Pearson correlation.

    Fisher's transform makes each ``arctanh(r)`` roughly normal with variance
    ``1 / (n - 3)`` when the data are bivariate normal.
    """
    z = (np.arctanh(r_a) - np.arctanh(r_b)) / np.sqrt(1 / (n_a - 3) + 1 / (n_b - 3))
    return {"z": float(z), "p": float(2 * stats.norm.sf(abs(z)))}


def differential_correlation(A, B, names) -> pd.DataFrame:
    """Every pair of features: each cluster's Pearson and Spearman correlation,
    and Fisher's z test of the difference in Pearson correlation.
    """
    A, B = np.asarray(A, float), np.asarray(B, float)
    rows = []
    for i, j in itertools.combinations(range(A.shape[1]), 2):
        r_a = np.corrcoef(A[:, i], A[:, j])[0, 1]
        r_b = np.corrcoef(B[:, i], B[:, j])[0, 1]
        rows.append(
            {
                "pair": f"{names[i]} – {names[j]}",
                "r_a": r_a,
                "r_b": r_b,
                "rho_a": stats.spearmanr(A[:, i], A[:, j])[0],
                "rho_b": stats.spearmanr(B[:, i], B[:, j])[0],
                **fisher_z_test(r_a, len(A), r_b, len(B)),
            }
        )
    return pd.DataFrame(rows).set_index("pair")
