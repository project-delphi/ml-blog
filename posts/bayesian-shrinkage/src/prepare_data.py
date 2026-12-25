"""Download and trim the post's two data files. A render reads only `data/`.

.venv-bayesian-shrinkage/bin/python posts/bayesian-shrinkage/src/prepare_data.py
"""

from pathlib import Path

import pandas as pd

RADON = "https://raw.githubusercontent.com/pymc-devs/pymc-examples/main/examples/data/srrs2.dat"
BASEBALL = "https://vincentarelbundock.github.io/Rdatasets/csv/pscl/EfronMorris.csv"
DATA = Path(__file__).resolve().parents[1] / "data"


def radon() -> pd.DataFrame:
    raw = pd.read_csv(RADON, skipinitialspace=True)
    raw.columns = raw.columns.str.strip()
    # floor 0 is a basement reading; first-floor readings run lower, so mixing
    # the two would confuse a county's level with where its meters stood.
    keep = (raw["state"].str.strip() == "MN") & (raw["floor"] == 0)
    out = raw.loc[keep, ["county", "activity"]]
    out = out.assign(county=out["county"].str.strip().str.title())
    return out.rename(columns={"activity": "pci_per_litre"})


def baseball() -> pd.DataFrame:
    raw = pd.read_csv(BASEBALL)
    # The table's Williams is Chicago, American League: Walt, not Billy (Cubs).
    raw["name"] = raw["name"].replace("Billy Williams", "Walt Williams")
    names = {"r": "early_hits", "n": "rest_at_bats", "p": "rest_average"}
    return raw.rename(columns=names)[["name", "team", "league", *names.values()]]


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    radon().to_csv(DATA / "radon_mn_basements.csv", index=False)
    baseball().to_csv(DATA / "baseball_1970.csv", index=False)
