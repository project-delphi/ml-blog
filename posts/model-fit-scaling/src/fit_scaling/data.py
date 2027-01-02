"""Download, check and cache the public data sets.

``data/manifest.json`` records where every file came from and its SHA-256. A file that no
longer matches stops the run: either the download is broken or the source has changed, and
both would change the results in silence.

The finance files are different, because their owners add a month every month. There the
check that counts is on the cached table, which is cut at a fixed last month: a longer
download gives the same table unless the publisher has revised the past.

    python -m fit_scaling.data             # fetch what is missing and check it all
    python -m fit_scaling.data --accept    # adopt files that differ from the manifest
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import tarfile
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

HOME = Path(__file__).resolve().parents[2]
DATA = HOME / "data"
MANIFEST = DATA / "manifest.json"

FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
DIGITS = "https://ossci-datasets.s3.amazonaws.com/mnist/"
CLOTHES = "http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/"
IDX = [
    "train-images-idx3-ubyte.gz",
    "train-labels-idx1-ubyte.gz",
    "t10k-images-idx3-ubyte.gz",
    "t10k-labels-idx1-ubyte.gz",
]
LAST_MONTH = "2026-10"  # the finance table ends here, whatever the sources add later

SOURCES: dict[str, dict] = {
    "mnist": {
        "files": {name: DIGITS + name for name in IDX},
        "about": "Handwritten digits, LeCun, Cortes and Burges (1998)",
    },
    "fashion": {
        "files": {name: CLOTHES + name for name in IDX},
        "about": "Zalando article images, Xiao, Rasul and Vollgraf (2017), MIT licence",
    },
    "adult": {
        "files": {"adult.zip": "https://archive.ics.uci.edu/static/public/2/adult.zip"},
        "about": "1994 US census extract, Becker and Kohavi (1996), CC BY 4.0",
    },
    "housing": {
        "files": {"cal_housing.tgz": "https://ndownloader.figshare.com/files/5976036"},
        "about": "California block groups in the 1990 census, Pace and Barry (1997)",
    },
    "finance": {
        "living": True,
        "files": {
            "factors.zip": FRENCH + "F-F_Research_Data_5_Factors_2x3_CSV.zip",
            "momentum.zip": FRENCH + "F-F_Momentum_Factor_CSV.zip",
            "industries.zip": FRENCH + "49_Industry_Portfolios_CSV.zip",
            "GS10.csv": FRED + "GS10",
            "TB3MS.csv": FRED + "TB3MS",
            "BAA.csv": FRED + "BAA",
            "AAA.csv": FRED + "AAA",
        },
        "about": "Factors and industries from Kenneth French's data library; yields from FRED",
    },
}


class ChangedData(RuntimeError):
    """A source or a cached table no longer matches the manifest."""


# ---- the manifest ------------------------------------------------------------------------


def read_manifest() -> dict:
    """The recorded hashes; an empty record when there is none yet."""
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text())
    return {"version": 1, "files": {}, "tables": {}}


def write_manifest(manifest: dict) -> None:
    """Save the record with sorted keys, so that a rerun gives the same bytes."""
    DATA.mkdir(exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")


def file_hash(path: Path) -> str:
    """SHA-256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table_hash(arrays: dict[str, np.ndarray]) -> str:
    """SHA-256 of named arrays: names, types, shapes and values.

    Saved archives carry time stamps, so the arrays are hashed and not the archive.
    """
    digest = hashlib.sha256()
    for name in sorted(arrays):
        a = np.ascontiguousarray(arrays[name])
        digest.update(f"{name}|{a.dtype.str}|{a.shape}|".encode())
        digest.update(a.tobytes())
    return digest.hexdigest()


def fetch(name: str, accept: bool = False) -> dict[str, Path]:
    """Download the files of one data set unless they are here, and check every hash.

    A file that is here is never replaced, not even with ``accept``: move it away first.
    """
    source, manifest = SOURCES[name], read_manifest()
    folder = DATA / "raw" / name
    folder.mkdir(parents=True, exist_ok=True)
    paths = {}
    for file, url in source["files"].items():
        path, key = folder / file, f"{name}/{file}"
        if not path.exists():
            with urllib.request.urlopen(url, timeout=120) as reply:
                body = reply.read()
            part = path.with_suffix(path.suffix + ".part")
            part.write_bytes(body)
            part.rename(path)
        found, known = file_hash(path), manifest["files"].get(key)
        if known is None or (accept and known["sha256"] != found):
            manifest["files"][key] = {
                "url": url,
                "sha256": found,
                "bytes": path.stat().st_size,
                "retrieved": date.today().isoformat(),
                "about": source["about"],
            }
            write_manifest(manifest)
        elif known["sha256"] != found and not source.get("living"):
            raise ChangedData(
                f"{key} differs from data/manifest.json. Delete {path} and run again; if "
                f"the source has really changed, rerun with --accept and redo the sweeps."
            )
        paths[file] = path
    return paths


def table(name: str, accept: bool = False) -> dict[str, np.ndarray]:
    """The arrays of one data set: from the cache, or built from the raw files."""
    cache = DATA / "cache" / f"{name}.npz"
    known = read_manifest()["tables"].get(name)
    if cache.exists() and not accept:
        with np.load(cache, allow_pickle=False) as saved:
            arrays = {key: saved[key] for key in saved.files}
        if known and table_hash(arrays) == known["sha256"]:
            return arrays
    arrays = BUILDERS[name](fetch(name, accept))
    found = table_hash(arrays)
    if known and known["sha256"] != found and not accept:
        raise ChangedData(
            f"the {name} table differs from data/manifest.json: the source has revised its "
            f"history, or the code that builds the table has changed. Rerun with --accept "
            f"to adopt it, then redo the sweeps."
        )
    if known is None or known["sha256"] != found:
        manifest = read_manifest()
        shapes = {key: list(a.shape) for key, a in sorted(arrays.items())}
        manifest["tables"][name] = {"sha256": found, "arrays": shapes}
        write_manifest(manifest)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache, **arrays)
    return arrays


# ---- images -----------------------------------------------------------------------------------


def _images(paths: dict[str, Path]) -> dict[str, np.ndarray]:
    """28 x 28 images as rows of 784 bytes, with their labels."""

    def read(file: str, offset: int) -> np.ndarray:
        with gzip.open(paths[file]) as stream:
            return np.frombuffer(stream.read(), dtype=np.uint8, offset=offset)

    return {
        "x_train": read(IDX[0], 16).reshape(-1, 784),
        "y_train": read(IDX[1], 8),
        "x_test": read(IDX[2], 16).reshape(-1, 784),
        "y_test": read(IDX[3], 8),
    }


# ---- census tables ------------------------------------------------------------------------------

ADULT_COLUMNS = [
    "age",
    "workclass",
    "fnlwgt",
    "education",
    "education_num",
    "marital",
    "occupation",
    "relationship",
    "race",
    "sex",
    "capital_gain",
    "capital_loss",
    "hours",
    "country",
    "income",
]


def _adult(paths: dict[str, Path]) -> dict[str, np.ndarray]:
    """One row per adult: five numbers and a yes/no column per level of every category.

    The survey weight (fnlwgt) is dropped: it says how many people a row stands for, not
    what the person earns. "education" repeats "education_num" and is dropped too. Unknown
    entries keep a level of their own.
    """
    frames = []
    with zipfile.ZipFile(paths["adult.zip"]) as archive:
        for member, skip in (("adult.data", 0), ("adult.test", 1)):
            text = archive.read(member).decode()
            frame = pd.read_csv(
                io.StringIO(text),
                names=ADULT_COLUMNS,
                skiprows=skip,
                skipinitialspace=True,
            )
            frames.append(frame.dropna(subset=["income"]))
    both = pd.concat(frames, keys=["train", "test"])
    y = both["income"].str.startswith(">50K").to_numpy().astype(np.uint8)
    numbers = both[["age", "education_num", "hours"]].astype(float)
    # The capital columns are almost always 0 with a long tail, so take logs.
    numbers["capital_gain"] = np.log1p(both["capital_gain"].astype(float))
    numbers["capital_loss"] = np.log1p(both["capital_loss"].astype(float))
    columns = [
        "workclass",
        "marital",
        "occupation",
        "relationship",
        "race",
        "sex",
        "country",
    ]
    levels = pd.get_dummies(both[columns].replace("?", "unknown"), prefix_sep=" = ")
    x = pd.concat([numbers, levels.astype(float)], axis=1)
    train = both.index.get_level_values(0) == "train"
    return {
        "x_train": x[train].to_numpy(np.float32),
        "y_train": y[train],
        "x_test": x[~train].to_numpy(np.float32),
        "y_test": y[~train],
        "names": np.array(x.columns, dtype="U60"),
    }


def _housing(paths: dict[str, Path]) -> dict[str, np.ndarray]:
    """One row per block group: eight features and the median value in $100,000."""
    with tarfile.open(paths["cal_housing.tgz"]) as archive:
        stream = archive.extractfile("CaliforniaHousing/cal_housing.data")
        raw = np.loadtxt(io.TextIOWrapper(stream), delimiter=",")
    longitude, latitude, age, rooms, bedrooms, people, homes, income, value = raw.T
    columns = {
        "median income": income,
        "house age": age,
        "rooms per home": np.log(rooms / homes),
        "bedrooms per home": np.log(bedrooms / homes),
        "people": np.log(people),
        "people per home": np.log(people / homes),
        "latitude": latitude,
        "longitude": longitude,
    }
    return {
        "x": np.column_stack(list(columns.values())),
        "y": value / 1e5,
        "names": np.array(list(columns), dtype="U60"),
    }


# ---- months ----------------------------------------------------------------------------------------


def _french(path: Path) -> pd.DataFrame:
    """The first monthly table of one of French's files, in percent; gaps become NaN."""
    with zipfile.ZipFile(path) as archive:
        lines = archive.read(archive.namelist()[0]).decode("latin-1").splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip()[:6].isdigit())
    stop = start
    while stop < len(lines) and lines[stop].strip()[:6].isdigit():
        stop += 1
    header = [cell.strip() for cell in lines[start - 1].split(",")]
    rows = [[cell.strip() for cell in line.split(",")] for line in lines[start:stop]]
    frame = pd.DataFrame(rows, columns=["month", *header[1:]])
    months = pd.PeriodIndex(pd.to_datetime(frame.pop("month"), format="%Y%m"), freq="M")
    frame = frame.astype(float).set_index(months)
    return frame.mask(frame <= -99)


def _yield(path: Path, name: str) -> pd.Series:
    """One monthly FRED series, in percent a year."""
    frame = pd.read_csv(path)
    months = pd.PeriodIndex(pd.to_datetime(frame.iloc[:, 0]), freq="M")
    values = pd.to_numeric(frame.iloc[:, 1], errors="coerce").to_numpy()
    return pd.Series(values, index=months, name=name)


def _finance(paths: dict[str, Path]) -> dict[str, np.ndarray]:
    """Monthly factors, industries and yields from July 1963, in percent.

    The yields are market prices. They are known at the end of the month and never revised,
    so using today's file does not leak the future into the past.
    """
    factors = _french(paths["factors.zip"]).join(_french(paths["momentum.zip"]))
    factors.columns = ["MKT", "SMB", "HML", "RMW", "CMA", "RF", "MOM"]
    industries = _french(paths["industries.zip"]).loc["1963-07":LAST_MONTH]
    industries = industries.loc[:, industries.notna().all()]
    yields = pd.concat(
        [
            _yield(paths[f"{name}.csv"], name)
            for name in ("GS10", "TB3MS", "BAA", "AAA")
        ],
        axis=1,
    )
    months = factors.loc["1963-07":LAST_MONTH].index
    f, y = factors.loc[months], yields.reindex(months)
    if f.isna().any().any() or y.isna().any().any() or len(industries) != len(months):
        raise ValueError(
            "a finance series has a gap between July 1963 and the last month"
        )
    order = ["MKT", "SMB", "HML", "RMW", "CMA", "MOM", "RF"]
    return {
        "months": np.array([str(month) for month in months], dtype="U7"),
        "factors": f[order].to_numpy(),
        "factor_names": np.array(order, dtype="U12"),
        "industries": industries.to_numpy(),
        "industry_names": np.array(industries.columns, dtype="U12"),
        "yields": y.to_numpy(),
        "yield_names": np.array(y.columns, dtype="U12"),
    }


BUILDERS = {
    "mnist": _images,
    "fashion": _images,
    "adult": _adult,
    "housing": _housing,
    "finance": _finance,
}


def main() -> None:
    """Fetch and check the data sets named on the command line, or all of them."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "names", nargs="*", default=[], help=f"from {', '.join(SOURCES)}"
    )
    parser.add_argument(
        "--accept",
        action="store_true",
        help="adopt files on disk that differ from the manifest",
    )
    options = parser.parse_args()
    for name in options.names or SOURCES:
        arrays = table(name, options.accept)
        shapes = ", ".join(f"{key} {a.shape}" for key, a in arrays.items())
        print(f"{name}: {shapes}")


if __name__ == "__main__":
    main()
