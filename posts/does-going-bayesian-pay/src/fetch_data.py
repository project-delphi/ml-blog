"""Download the two UCI files the benchmark reads and write them as CSV.

Run once, from the repository root (a render never downloads):

    uv run --no-project --python 3.12 --with pandas --with python-calamine \
      python -I posts/does-going-bayesian-pay/src/fetch_data.py

The rows are kept as published, duplicates included: `bayespay.data` removes them,
so that step is visible in the analysis. The diabetes and breast cancer data ship
with scikit-learn and need no download.
"""

import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data"
UCI = "https://archive.ics.uci.edu/static/public/"
# archive, the file inside it, and that file's sha256 on 2026-12-24
FILES = {
    "concrete": (
        UCI + "165/concrete+compressive+strength.zip",
        "Concrete_Data.xls",
        "710076c66b9ca3f8050e7942f3dcbdbe04013534daeb0077ffd3079a52d8e0c4",
    ),
    "biodegradation": (
        UCI + "254/qsar+biodegradation.zip",
        "biodeg.csv",
        "c66ac1a23aba11fb166fd5054fea14ac97b8e4f7e4940ae679dc863d1cc4b3c9",
    ),
}
CONCRETE = [
    "cement", "slag", "fly_ash", "water", "superplasticizer", "coarse_aggregate",
    "fine_aggregate", "age_days", "strength_mpa",
]  # fmt: skip


def member(name):
    """The bytes of the one file we need inside a UCI archive, checked by hash."""
    url, inner, sha256 = FILES[name]
    with urllib.request.urlopen(url, timeout=120) as r:
        content = zipfile.ZipFile(io.BytesIO(r.read())).read(inner)
    found = hashlib.sha256(content).hexdigest()
    if found != sha256:
        raise SystemExit(f"{inner} has changed at UCI: sha256 {found}")
    return io.BytesIO(content)


def main():
    OUT.mkdir(exist_ok=True)
    concrete = pd.read_excel(member("concrete"), engine="calamine")
    concrete.columns = CONCRETE
    concrete.round(6).to_csv(OUT / "concrete.csv", index=False)

    biodeg = pd.read_csv(member("biodegradation"), sep=";", header=None)
    biodeg.columns = [f"x{i:02d}" for i in range(1, 42)] + ["label"]
    biodeg.to_csv(OUT / "biodegradation.csv", index=False)
    for name in FILES:
        f = pd.read_csv(OUT / f"{name}.csv")
        print(f"{name}: {f.shape}, exact duplicates {f.duplicated().sum()}")


if __name__ == "__main__":
    main()
