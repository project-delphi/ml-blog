"""Data loaders for the Variable Encoding series.

Every post and experiment reads a committed file from
``series/variable-encoding/data/`` (provenance in its README). Nothing here
touches the network.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SERIES = Path(__file__).resolve().parents[2]
DATA = SERIES / "data"
CACHE = SERIES / "cache"


# The Adult columns Part 2 encodes. native_country (41 levels) waits for Part 3;
# education_num is education's rank as a number, so it is left out.
ADULT_CAT = [
    "workclass",
    "education",
    "marital_status",
    "occupation",
    "relationship",
    "race",
    "sex",
]
ADULT_NUM = ["age", "hours_per_week", "capital_gain", "capital_loss"]


def adult() -> pd.DataFrame:
    """UCI Adult: 30,162 complete rows, binary ``income`` (1 = over $50K)."""
    return pd.read_csv(DATA / "adult.csv.gz")


def ames() -> pd.DataFrame:
    df = pd.read_csv(DATA / "ames.csv")
    df["log_price"] = np.log(df["SalePrice"])
    return df


def wine() -> pd.DataFrame:
    return pd.read_csv(DATA / "wine.csv")


def yeast() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(DATA / "yeast.csv.gz")
    labels = [c for c in df.columns if c.startswith("label_")]
    X = df.drop(columns=labels)
    Y = df[labels].astype(int)
    Y.columns = [c.replace("label_", "") for c in Y.columns]
    return X, Y
