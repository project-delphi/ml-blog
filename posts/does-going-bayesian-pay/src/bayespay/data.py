"""The four data sets, each with the decision its predictions feed.

Every loader returns raw predictors: nothing here is fitted, so nothing can leak.
Scaling and basis expansion happen in `Prep`, on the training rows of each fit.
"""

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.datasets import load_breast_cancer, load_diabetes

DATA = Path(__file__).resolve().parents[2] / "data"


@dataclass(frozen=True)
class Dataset:
    name: str
    X: np.ndarray
    y: np.ndarray
    groups: np.ndarray  # rows that must stay on one side of every split
    binary: bool
    quadratic: bool  # linear models also see squares and pairwise products
    costly: str  # the ten-times mistake: "short", "over" (numeric) or "miss" (binary)
    sizes: tuple = field(default=())  # training rows in the learning curve


def diabetes():
    """Disease progression a year after baseline, 442 patients (Efron et al., 2004)."""
    f = load_diabetes(as_frame=True, scaled=False).frame
    X = f.drop(columns="target").to_numpy(float)
    return Dataset(
        "diabetes", X, f["target"].to_numpy(float), np.arange(len(f)), False, True,
        "short", (50, 100, 200),
    )  # fmt: skip


def concrete():
    """Compressive strength in MPa, 1,005 lab tests of 428 mixes (Yeh, 1998).

    A mix is tested at up to eight ages, so its rows form one group. Age enters as
    log days, which no tree can notice.
    """
    f = pd.read_csv(DATA / "concrete.csv").drop_duplicates()
    mix = f.iloc[:, :7].round(3).astype(str).agg("|".join, axis=1)
    X = f.iloc[:, :8].to_numpy(float)
    X[:, 7] = np.log(X[:, 7])
    return Dataset(
        "concrete", X, f["strength_mpa"].to_numpy(float), pd.factorize(mix)[0], False,
        True, "over", (50, 100, 200, 400),
    )  # fmt: skip


def cancer():
    """Malignant against benign, 569 breast masses (Street et al., 1993)."""
    b = load_breast_cancer()
    y = (b.target == list(b.target_names).index("malignant")).astype(float)
    return Dataset(
        "cancer", b.data, y, np.arange(len(y)), True, False, "miss", (50, 100, 200)
    )


def biodegradation():
    """Persistent against readily biodegradable, 1,052 chemicals (Mansouri, 2013)."""
    f = pd.read_csv(DATA / "biodegradation.csv").drop_duplicates()
    y = (f["label"] == "NRB").to_numpy(float)
    X = f.drop(columns="label").to_numpy(float)
    return Dataset(
        "biodegradation", X, y, np.arange(len(y)), True, False, "miss",
        (50, 100, 200, 400),
    )  # fmt: skip


LOADERS = {
    "diabetes": diabetes,
    "concrete": concrete,
    "cancer": cancer,
    "biodegradation": biodegradation,
}


class Prep:
    """Standardise; optionally add squares and pairwise products; standardise again.

    Every mean and spread comes from the rows passed to `fit`. A predictor with two
    values has a square that is a copy of itself, so that square is left out. One that
    is constant in those rows becomes zero, on new rows too: a penalised fit gives it
    no weight, and a Bayesian fit knows nothing about it but the prior.
    """

    def __init__(self, quadratic):
        self.quadratic = quadratic

    def fit(self, X):
        self.mean, self.sd = X.mean(0), _safe(X.std(0))
        if self.quadratic:
            two = np.array([len(np.unique(c)) <= 2 for c in X.T])
            i, j = np.triu_indices(X.shape[1])
            keep = (i != j) | ~two[i]
            self.i, self.j = i[keep], j[keep]
            Z = self._basis(X)
            self.mean2, self.sd2 = Z.mean(0), _safe(Z.std(0))
        return self

    def _basis(self, X):
        Z = (X - self.mean) / self.sd
        return np.column_stack([Z, Z[:, self.i] * Z[:, self.j]])

    def __call__(self, X):
        if self.quadratic:
            return (self._basis(X) - self.mean2) / self.sd2
        return (X - self.mean) / self.sd


def _safe(sd):
    """An infinite spread for a constant column, so that dividing by it gives zero."""
    return np.where(sd > 1e-12, sd, np.inf)
