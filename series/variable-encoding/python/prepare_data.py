"""Build the small, committed datasets the series reads.

Run once from the repository root:

    .venv-variable-encoding/bin/python series/variable-encoding/python/prepare_data.py

Raw downloads live in ``series/variable-encoding/data/raw/`` (git-ignored).  The
script writes the compact CSVs the posts read, so a render never touches the
network.  Provenance is recorded in ``data/README.md``.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

SERIES = Path(__file__).resolve().parents[1]
DATA = SERIES / "data"
RAW = DATA / "raw"
DATA.mkdir(exist_ok=True)
RAW.mkdir(exist_ok=True)


def adult() -> None:
    """All 30,162 complete rows of the UCI Adult training file.

    Download ``adult.data`` from the UCI repository into ``data/raw/`` first.
    ``fnlwgt`` (a survey weight, not a person's attribute) is dropped; the
    text ``education`` column is kept beside its integer ``education_num``,
    because Part 2 compares the two.
    """
    cols = [
        "age",
        "workclass",
        "fnlwgt",
        "education",
        "education_num",
        "marital_status",
        "occupation",
        "relationship",
        "race",
        "sex",
        "capital_gain",
        "capital_loss",
        "hours_per_week",
        "native_country",
        "income",
    ]
    df = pd.read_csv(
        RAW / "adult.data",
        header=None,
        names=cols,
        na_values="?",
        skipinitialspace=True,
    )
    df = df.dropna().drop(columns=["fnlwgt"]).reset_index(drop=True)
    df["income"] = (df["income"].str.strip() == ">50K").astype(int)
    df.to_csv(DATA / "adult.csv.gz", index=False, compression="gzip")
    print("adult", df.shape)


def ames() -> None:
    from sklearn.datasets import fetch_openml

    bunch = fetch_openml(data_id=42165, as_frame=True, parser="auto")
    df = bunch.frame
    keep = [
        "Neighborhood",
        "Exterior1st",
        "CentralAir",
        "KitchenQual",
        "MSZoning",
        "BldgType",
        "HouseStyle",
        "SalePrice",
        "GrLivArea",
        "LotArea",
        "YearBuilt",
        "YearRemodAdd",
        "OverallQual",
        "OverallCond",
        "TotRmsAbvGrd",
        "Fireplaces",
        "GarageCars",
    ]
    df = df[keep].copy()
    for c in [
        "Neighborhood",
        "Exterior1st",
        "CentralAir",
        "KitchenQual",
        "MSZoning",
        "BldgType",
        "HouseStyle",
    ]:
        df[c] = df[c].astype(str)
    df = df.dropna(subset=["SalePrice", "GrLivArea", "Neighborhood"])
    df.to_csv(DATA / "ames.csv", index=False)
    print("ames", df.shape)


def wine() -> None:
    df = pd.read_csv(DATA / "winequality-red.csv", sep=";")
    df.columns = [c.replace(" ", "_") for c in df.columns]
    df.to_csv(DATA / "wine.csv", index=False)
    print("wine", df.shape)


def yeast() -> None:
    from sklearn.datasets import fetch_openml

    bunch = fetch_openml(data_id=40597, as_frame=True, parser="auto")
    X, Y = bunch.data, bunch.target
    Y = Y.apply(pd.to_numeric, errors="coerce").fillna(0).astype(int)
    # Keep the 40 highest-variance attributes; the labels are what this series
    # demonstrates, and 40 columns keep the committed file small.
    keep = X.var().sort_values(ascending=False).head(40).index.tolist()
    out = pd.concat([X[keep].reset_index(drop=True), Y.reset_index(drop=True)], axis=1)
    out.columns = [f"x{i}" for i in range(len(keep))] + [
        f"label_{c}" for c in Y.columns
    ]
    out.to_csv(DATA / "yeast.csv.gz", index=False, compression="gzip")
    print("yeast", out.shape, "labels", Y.sum().astype(int).to_dict())


if __name__ == "__main__":
    adult()
    ames()
    wine()
    yeast()
