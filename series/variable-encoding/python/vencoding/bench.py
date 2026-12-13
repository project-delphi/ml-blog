"""Leakage-free encoding benchmark for the series' closing post."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import accuracy_score, mean_squared_error, roc_auc_score
from sklearn.model_selection import KFold, StratifiedKFold
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from . import data, hashing

CACHE = data.CACHE
M_SMOOTH = 10.0


def _datasets():
    heart = data.heart()
    heart = heart.assign(
        cp=heart.cp.astype(str),
        thal=heart.thal.astype(str),
        slope=heart.slope.astype(str),
        sex=heart.sex.astype(str),
    )
    peng = data.penguins()
    ames = data.ames()
    ames_hi = ames.assign(nbhd_ext=ames.Neighborhood + ": " + ames.Exterior1st)
    adult = data.adult()
    adult_hi = adult.assign(country_occ=adult.native_country + ": " + adult.occupation)
    wine = data.wine()
    return {
        "heart": dict(
            df=heart,
            target="disease",
            task="binary",
            cats=["sex", "cp", "thal", "slope"],
            nums=["age", "trestbps", "chol", "thalach", "oldpeak", "ca"],
        ),
        "penguins": dict(
            df=peng,
            target="species",
            task="multiclass",
            cats=["island", "sex"],
            nums=[
                "bill_length_mm",
                "bill_depth_mm",
                "flipper_length_mm",
                "body_mass_g",
            ],
        ),
        "adult": dict(
            df=adult,
            target="income",
            task="binary",
            cats=["native_country", "occupation", "marital_status", "sex", "race"],
            nums=[
                "age",
                "education_num",
                "hours_per_week",
                "capital_gain",
                "capital_loss",
            ],
        ),
        "ames": dict(
            df=ames,
            target="log_price",
            task="regression",
            cats=[
                "Neighborhood",
                "Exterior1st",
                "CentralAir",
                "KitchenQual",
                "MSZoning",
                "BldgType",
                "HouseStyle",
            ],
            nums=[
                "GrLivArea",
                "LotArea",
                "YearBuilt",
                "YearRemodAdd",
                "OverallQual",
                "OverallCond",
                "TotRmsAbvGrd",
                "Fireplaces",
                "GarageCars",
            ],
        ),
        "ames_hi": dict(
            df=ames_hi,
            target="log_price",
            task="regression",
            cats=["nbhd_ext"],
            nums=[
                "GrLivArea",
                "LotArea",
                "YearBuilt",
                "YearRemodAdd",
                "OverallQual",
                "OverallCond",
            ],
        ),
        "adult_hi": dict(
            df=adult_hi,
            target="income",
            task="binary",
            cats=["country_occ"],
            nums=[
                "age",
                "education_num",
                "hours_per_week",
                "capital_gain",
                "capital_loss",
            ],
        ),
        "wine": dict(
            df=wine,
            target="quality",
            task="multiclass",
            cats=[],
            nums=[c for c in wine.columns if c != "quality"],
        ),
    }


def _map(train, col, y, m, apply_to):
    prior = float(np.mean(y))
    g = pd.DataFrame({"c": train[col].astype(str), "y": np.asarray(y)}).groupby("c")[
        "y"
    ]
    tab = pd.DataFrame({"n": g.size(), "mean": g.mean()})
    tab["enc"] = (tab["n"] * tab["mean"] + m * prior) / (tab["n"] + m)
    return apply_to[col].astype(str).map(tab["enc"]).fillna(prior).to_numpy()


def _target_encode(train, valid, cats, y, task, m=M_SMOOTH):
    """Out-of-fold target statistics for train, full-train statistics for valid."""
    folds = list(KFold(5, shuffle=True, random_state=0).split(train))
    tr_parts, va_parts = [], []
    for c in cats:
        if task == "multiclass":
            for cls in sorted(pd.unique(y)):
                yb = (np.asarray(y) == cls).astype(float)
                arr = np.full(len(train), np.mean(yb))
                for tr_idx, va_idx in folds:
                    tab = _map(train.iloc[tr_idx], c, yb[tr_idx], m, train.iloc[va_idx])
                    arr[va_idx] = tab
                tr_parts.append(arr)
                va_parts.append(_map(train, c, yb, m, valid))
        else:
            prior = float(np.mean(y))
            arr = np.full(len(train), prior)
            for tr_idx, va_idx in folds:
                arr[va_idx] = _map(
                    train.iloc[tr_idx], c, np.asarray(y)[tr_idx], m, train.iloc[va_idx]
                )
            tr_parts.append(arr)
            va_parts.append(_map(train, c, np.asarray(y), m, valid))
    return np.column_stack(tr_parts), np.column_stack(va_parts)


def _matrix(train, valid, spec, encoding):
    cats, nums = spec["cats"], spec["nums"]
    if encoding == "onehot":
        pre = ColumnTransformer(
            [
                (
                    "cat",
                    OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                    cats,
                ),
                (
                    "num",
                    Pipeline(
                        [
                            ("imp", SimpleImputer(strategy="median")),
                            ("sc", StandardScaler()),
                        ]
                    ),
                    nums,
                ),
            ]
        )
        return pre.fit_transform(train), pre.transform(valid)
    if encoding == "ordinal":
        pre = ColumnTransformer(
            [
                (
                    "cat",
                    OrdinalEncoder(
                        handle_unknown="use_encoded_value", unknown_value=-1
                    ),
                    cats,
                ),
                (
                    "num",
                    Pipeline(
                        [
                            ("imp", SimpleImputer(strategy="median")),
                            ("sc", StandardScaler()),
                        ]
                    ),
                    nums,
                ),
            ]
        )
        return pre.fit_transform(train), pre.transform(valid)
    if encoding == "hash":
        tr = [hashing.hash_matrix(train[c].astype(str), 64, salt=c) for c in cats]
        va = [hashing.hash_matrix(valid[c].astype(str), 64, salt=c) for c in cats]
        imp = SimpleImputer(strategy="median").fit(train[nums])
        sc = StandardScaler().fit(imp.transform(train[nums]))
        tr.append(sc.transform(imp.transform(train[nums])))
        va.append(sc.transform(imp.transform(valid[nums])))
        return np.column_stack(tr), np.column_stack(va)
    if encoding == "target":
        imp = SimpleImputer(strategy="median").fit(train[nums])
        sc = StandardScaler().fit(imp.transform(train[nums]))
        num_tr = sc.transform(imp.transform(train[nums]))
        num_va = sc.transform(imp.transform(valid[nums]))
        if not cats:
            return num_tr, num_va
        te_tr, te_va = _target_encode(
            train, valid, cats, train[spec["target"]].to_numpy(), spec["task"]
        )
        return np.column_stack([te_tr, num_tr]), np.column_stack([te_va, num_va])
    raise ValueError(encoding)


def _model(task, family):
    if task in {"binary", "multiclass"}:
        return (
            LogisticRegression(max_iter=2000)
            if family == "linear"
            else HistGradientBoostingClassifier(max_iter=120, random_state=0)
            if family == "gbdt"
            else MLPClassifier(
                hidden_layer_sizes=(32,),
                max_iter=600,
                learning_rate_init=0.01,
                random_state=0,
            )
        )
    return (
        Ridge(alpha=1.0)
        if family == "linear"
        else HistGradientBoostingRegressor(max_iter=150, random_state=0)
        if family == "gbdt"
        else MLPRegressor(
            hidden_layer_sizes=(32,),
            max_iter=600,
            learning_rate_init=0.01,
            random_state=0,
        )
    )


def _score(task, y, pred, proba=None):
    if task == "binary":
        return roc_auc_score(y, proba[:, 1])
    if task == "multiclass":
        return accuracy_score(y, pred)
    return float(np.sqrt(mean_squared_error(y, pred)))


def run(
    encodings=("onehot", "ordinal", "target", "hash"),
    families=("linear", "gbdt", "mlp"),
    folds: int = 3,
) -> pd.DataFrame:
    rows = []
    for name, spec in _datasets().items():
        df = spec["df"].reset_index(drop=True)
        y = df[spec["target"]].to_numpy()
        if spec["task"] in {"binary", "multiclass"}:
            splits = list(
                StratifiedKFold(folds, shuffle=True, random_state=0).split(df, y)
            )
        else:
            splits = list(KFold(folds, shuffle=True, random_state=0).split(df))
        K = int(df[spec["cats"]].nunique().max()) if spec["cats"] else 1
        for encoding in encodings:
            for family in families:
                scores = []
                for tr, va in splits:
                    train, valid = df.iloc[tr], df.iloc[va]
                    Xtr, Xva = _matrix(train, valid, spec, encoding)
                    if family in {"linear", "mlp"} and encoding != "onehot":
                        scale = StandardScaler().fit(Xtr)
                        Xtr, Xva = scale.transform(Xtr), scale.transform(Xva)
                    model = _model(spec["task"], family)
                    model.fit(Xtr, train[spec["target"]])
                    pred = model.predict(Xva)
                    proba = (
                        model.predict_proba(Xva)
                        if hasattr(model, "predict_proba")
                        else None
                    )
                    scores.append(
                        _score(spec["task"], valid[spec["target"]], pred, proba)
                    )
                rows.append(
                    {
                        "dataset": name,
                        "task": spec["task"],
                        "K": K,
                        "N": len(df),
                        "N_over_K": len(df) / K,
                        "encoding": encoding,
                        "model": family,
                        "metric": {
                            "binary": "AUC",
                            "multiclass": "accuracy",
                            "regression": "RMSE",
                        }[spec["task"]],
                        "score": float(np.mean(scores)),
                    }
                )
    out = pd.DataFrame(rows)
    out["rank"] = 0
    for (_, _), idx in out.groupby(["dataset", "model"]).groups.items():
        sub = out.loc[idx]
        ascending = sub["metric"].iloc[0] == "RMSE"
        out.loc[idx, "rank"] = (
            sub["score"].rank(ascending=ascending, method="min").astype(int)
        )
    return out


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True)
    result = run()
    result.to_csv(CACHE / "benchmark.csv", index=False)
    print(result.to_string(index=False))
