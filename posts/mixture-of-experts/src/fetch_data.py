"""Download four of the six data sets into data/, which git ignores.

The digits and the breast tumours come with scikit-learn, so there is nothing to fetch.

    .venv-ensembles/bin/python posts/mixture-of-experts/src/fetch_data.py
"""

import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd
from sklearn.datasets import fetch_california_housing, fetch_covtype

POST = Path(__file__).resolve().parents[1]
DATA = POST / "data"
CRASH = "https://vincentarelbundock.github.io/Rdatasets/csv/MASS/mcycle.csv"
BIKES = "https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip"
ROWS = {"crash": 133, "bikes": 17379, "houses": 20640, "forest": 10000}


def main():
    DATA.mkdir(exist_ok=True)
    with urllib.request.urlopen(BIKES, timeout=60) as reply:
        hours = zipfile.ZipFile(io.BytesIO(reply.read())).read("hour.csv")
    # A random 10,000 of the 581,012 patches, so that few of them are neighbours, with the
    # ten measured inputs; the other 44 are flags for the area and the type of soil.
    patches = fetch_covtype(data_home=DATA, as_frame=True).frame
    flags = [c for c in patches if c.startswith(("Wilderness", "Soil"))]
    tables = {
        "crash": pd.read_csv(CRASH, index_col=0),
        "bikes": pd.read_csv(io.BytesIO(hours), index_col=0),
        "houses": fetch_california_housing(data_home=DATA, as_frame=True).frame,
        "forest": patches.drop(columns=flags).sample(ROWS["forest"], random_state=0),
    }
    for name, table in tables.items():
        assert len(table) == ROWS[name], f"{name}: {len(table)} rows"
        table.to_csv(DATA / f"{name}.csv", index=False)
        print(name, table.shape, list(table.columns))
    # The post itself trains on the crash, so it carries that small table with it.
    tables["crash"].to_csv(POST / "cache" / "crash.csv", index=False)


if __name__ == "__main__":
    main()
