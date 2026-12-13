"""Target encoding, smoothing, and leakage experiments."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.model_selection import KFold
from sklearn.tree import DecisionTreeRegressor


def smooth_table(
    df: pd.DataFrame, group: str, y: str, m: float, prior: float | None = None
) -> pd.DataFrame:
    prior = df[y].mean() if prior is None else prior
    g = df.groupby(group, observed=True)[y]
    tab = pd.DataFrame({"n": g.size(), "raw": g.mean()}).reset_index()
    tab["weight"] = tab["n"] / (tab["n"] + m)
    tab["encoded"] = tab["weight"] * tab["raw"] + (1 - tab["weight"]) * prior
    tab["prior"] = prior
    return tab.sort_values("encoded").reset_index(drop=True)


def encode_naive(
    train: pd.DataFrame,
    test: pd.DataFrame,
    group: str,
    y: str,
    m: float,
    prior: float | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    prior = train[y].mean() if prior is None else prior
    tab = smooth_table(train, group, y, m, prior).set_index(group)["encoded"]
    return (
        train[group].map(tab).fillna(prior).to_numpy(),
        test[group].map(tab).fillna(prior).to_numpy(),
    )


def encode_oof(
    train: pd.DataFrame,
    test: pd.DataFrame,
    group: str,
    y: str,
    m: float,
    folds: int = 5,
    seed: int = 0,
    prior: float | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    prior = train[y].mean() if prior is None else prior
    out = np.full(len(train), prior)
    kf = KFold(folds, shuffle=True, random_state=seed)
    for tr, va in kf.split(train):
        tab = smooth_table(train.iloc[tr], group, y, m, prior).set_index(group)[
            "encoded"
        ]
        out[va] = train.iloc[va][group].map(tab).fillna(prior).to_numpy()
    tab = smooth_table(train, group, y, m, prior).set_index(group)["encoded"]
    return out, test[group].map(tab).fillna(prior).to_numpy()


def cv_leakage(
    df: pd.DataFrame, group: str, y: str, m_grid, folds: int = 5, seed: int = 0
) -> pd.DataFrame:
    """Train and validation RMSE for naive full-fit versus out-of-fold encoding.

    The model is a deep regression tree on the encoded column alone, so any
    validation optimism has to come from the encoding rather than from the
    model's flexibility.
    """
    rows = []
    kf = KFold(folds, shuffle=True, random_state=seed)
    for m in m_grid:
        err = {"naive_train": [], "naive_test": [], "oof_train": [], "oof_test": []}
        for tr, va in kf.split(df):
            train, test = df.iloc[tr], df.iloc[va]
            prior = train[y].mean()

            x_tr, x_va = encode_naive(train, test, group, y, m, prior)
            model = DecisionTreeRegressor(random_state=seed)
            model.fit(x_tr.reshape(-1, 1), train[y])
            err["naive_train"].append(
                np.sqrt(np.mean((model.predict(x_tr.reshape(-1, 1)) - train[y]) ** 2))
            )
            err["naive_test"].append(
                np.sqrt(np.mean((model.predict(x_va.reshape(-1, 1)) - test[y]) ** 2))
            )

            x_tr, x_va = encode_oof(train, test, group, y, m, folds, seed, prior)
            model = DecisionTreeRegressor(random_state=seed)
            model.fit(x_tr.reshape(-1, 1), train[y])
            err["oof_train"].append(
                np.sqrt(np.mean((model.predict(x_tr.reshape(-1, 1)) - train[y]) ** 2))
            )
            err["oof_test"].append(
                np.sqrt(np.mean((model.predict(x_va.reshape(-1, 1)) - test[y]) ** 2))
            )
        rows.append({"m": m, **{k: float(np.mean(v)) for k, v in err.items()}})
    return pd.DataFrame(rows)
