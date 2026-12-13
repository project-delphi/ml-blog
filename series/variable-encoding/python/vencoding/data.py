"""Data loaders for the variable-encoding series.

Every post reads a committed CSV from ``series/variable-encoding/data/`` or a
dataset bundled with scikit-learn.  Nothing here touches the network.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SERIES = Path(__file__).resolve().parents[2]
DATA = SERIES / "data"
CACHE = SERIES / "cache"

PENGUIN_NUM = ["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"]


def penguins() -> pd.DataFrame:
    df = pd.read_csv(DATA / "penguins.csv")
    return df.dropna(subset=PENGUIN_NUM + ["sex"]).reset_index(drop=True)


def heart() -> pd.DataFrame:
    df = pd.read_csv(DATA / "heart.csv")
    df["sex"] = df["sex"].map({0: "female", 1: "male"})
    df["cp"] = df["cp"].map(
        {1: "typical angina", 2: "atypical angina", 3: "non-anginal", 4: "asymptomatic"}
    )
    df["thal"] = df["thal"].map(
        {3: "normal", 6: "fixed defect", 7: "reversible defect"}
    )
    return df


def ames() -> pd.DataFrame:
    df = pd.read_csv(DATA / "ames.csv")
    df["log_price"] = np.log(df["SalePrice"])
    return df


def wine() -> pd.DataFrame:
    return pd.read_csv(DATA / "wine.csv")


def adult() -> pd.DataFrame:
    return pd.read_csv(DATA / "adult.csv.gz")


def yeast() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(DATA / "yeast.csv.gz")
    labels = [c for c in df.columns if c.startswith("label_")]
    X = df.drop(columns=labels)
    Y = df[labels].astype(int)
    Y.columns = [c.replace("label_", "") for c in Y.columns]
    return X, Y


def california(n: int | None = None, seed: int = 0) -> pd.DataFrame:
    """The committed 3,000-row sample of the 1990 California census tracts."""
    df = pd.read_csv(DATA / "california.csv")
    if n is not None and n < len(df):
        df = df.sample(n=n, random_state=seed).reset_index(drop=True)
    return df


def cardinality_table() -> pd.DataFrame:
    """Category counts for the high-cardinality examples the posts quote."""
    rows = []
    for name, s in {
        "penguins: species": penguins()["species"],
        "penguins: island": penguins()["island"],
        "ames: Neighborhood": ames()["Neighborhood"],
        "ames: Exterior1st": ames()["Exterior1st"],
        "adult: native_country": adult()["native_country"],
        "adult: occupation": adult()["occupation"],
    }.items():
        counts = s.value_counts()
        rows.append(
            {
                "variable": name,
                "K": len(counts),
                "N": len(s),
                "N_over_K": len(s) / len(counts),
                "min_count": int(counts.min()),
                "median_count": float(counts.median()),
            }
        )
    return pd.DataFrame(rows)
