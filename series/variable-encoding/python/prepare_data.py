"""Rebuild the small, committed datasets the series reads.

The committed files are what the posts and the cache were built from, so this
is only for regenerating them. Name the datasets to rebuild, from the
repository root:

    .venv-variable-encoding/bin/python series/variable-encoding/python/prepare_data.py adult wine

Adult and wine read files you download first into
``series/variable-encoding/data/raw/`` (git-ignored); the URLs are in ``RAW_URLS``.
Ames and yeast download from OpenML over the network. A render never runs this.
Provenance is recorded in ``data/README.md``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

SERIES = Path(__file__).resolve().parents[1]
DATA = SERIES / "data"
RAW = DATA / "raw"
DATA.mkdir(exist_ok=True)
RAW.mkdir(exist_ok=True)
UCI = "https://archive.ics.uci.edu/ml/machine-learning-databases"
RAW_URLS = {
    "adult.data": f"{UCI}/adult/adult.data",
    "winequality-red.csv": f"{UCI}/wine-quality/winequality-red.csv",
}
# mtime 0 so a rebuild of the same rows gives the same bytes.
GZIP = {"method": "gzip", "mtime": 0}


def _raw(name: str) -> Path:
    path = RAW / name
    if not path.exists():
        sys.exit(f"missing {path}: download {RAW_URLS[name]} into {RAW}")
    return path


def adult() -> None:
    """All 30,162 complete rows of the UCI Adult training file.

    Reads ``data/raw/adult.data`` (see ``RAW_URLS``).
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
        _raw("adult.data"),
        header=None,
        names=cols,
        na_values="?",
        skipinitialspace=True,
    )
    df = df.dropna().drop(columns=["fnlwgt"]).reset_index(drop=True)
    df["income"] = (df["income"].str.strip() == ">50K").astype(int)
    df.to_csv(DATA / "adult.csv.gz", index=False, compression=GZIP)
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
    # Drop missing rows first: astype(str) would turn a missing category into "nan".
    categories = [
        "Neighborhood",
        "Exterior1st",
        "CentralAir",
        "KitchenQual",
        "MSZoning",
        "BldgType",
        "HouseStyle",
    ]
    df = df[keep].dropna(subset=["SalePrice", "GrLivArea", *categories]).copy()
    for c in categories:
        df[c] = df[c].astype(str)
    df.to_csv(DATA / "ames.csv", index=False)
    print("ames", df.shape)


def wine() -> None:
    df = pd.read_csv(_raw("winequality-red.csv"), sep=";")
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
    out.to_csv(DATA / "yeast.csv.gz", index=False, compression=GZIP)
    print("yeast", out.shape, "labels", Y.sum().astype(int).to_dict())


BUILDERS = {"adult": adult, "ames": ames, "wine": wine, "yeast": yeast}

if __name__ == "__main__":
    names = sys.argv[1:]
    unknown = [n for n in names if n not in BUILDERS]
    if not names or unknown:
        sys.exit(f"usage: prepare_data.py {{{','.join(BUILDERS)}}} ...")
    for n in names:
        BUILDERS[n]()
