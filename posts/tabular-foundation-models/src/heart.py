"""Load the UCI heart-disease data: 920 patients from four sites.

Run as a script to fetch the four files again; the post reads the committed copies.
"""

import hashlib
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
URL = "https://archive.ics.uci.edu/static/public/45/heart+disease.zip"
SHA256 = "b17cd273da9ce1caa4710fce80227ea454d4dbf9fcbc8e6a9121672751563adc"

# In the order the documentation lists them.
HOSPITALS = {
    "cleveland": "Cleveland",
    "hungarian": "Budapest",
    "switzerland": "Switzerland",
    "va": "Long Beach",
}
FEATURES = [
    "age",
    "sex",
    "cp",
    "trestbps",
    "chol",
    "fbs",
    "restecg",
    "thalach",
    "exang",
    "oldpeak",
    "slope",
    "ca",
    "thal",
]


def load(folder: Path = DATA) -> pd.DataFrame:
    """Return the 13 features, the hospital, and a 0/1 `sick` label."""
    parts = []
    for stem, hospital in HOSPITALS.items():
        part = pd.read_csv(
            folder / f"processed.{stem}.data",
            names=[*FEATURES, "num"],
            na_values="?",
        )
        part["hospital"] = hospital
        parts.append(part)
    patients = pd.concat(parts, ignore_index=True)
    # Nobody has zero cholesterol or zero blood pressure: these are blanks.
    for column in ("chol", "trestbps"):
        patients[column] = patients[column].replace(0, np.nan)
    patients["sick"] = (patients.pop("num") > 0).astype(int)
    return patients


def fetch() -> None:
    """Download the archive, check its hash, and keep the four files used."""
    with urllib.request.urlopen(URL) as reply:
        raw = reply.read()
    found = hashlib.sha256(raw).hexdigest()
    if found != SHA256:
        sys.exit(f"unexpected archive: sha256 {found}")
    DATA.mkdir(exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        for stem in HOSPITALS:
            name = f"processed.{stem}.data"
            (DATA / name).write_bytes(archive.read(name))


if __name__ == "__main__":
    fetch()
    print(load().groupby("hospital", sort=False).sick.agg(["size", "sum", "mean"]))
