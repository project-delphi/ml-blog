"""Download the three public datasets and count their rows, once.

From the post's folder (about 1 GB, a few minutes):

    ../../.venv-going-bayesian/bin/python src/fetch_data.py

Everything lands in `data/`, which git ignores. The downloads are checked against the
hashes in this file. The counts are all that the other scripts read:

    films.csv       one row per film and year: ratings, and how many gave 4 stars or more
    flights.csv     one row per flight and month: trips, and how many were late
    headlines.csv   one row per version of a story: views and clicks

Sources: MovieLens 32M (GroupLens; its terms allow research use and ask for a citation),
the US Bureau of Transportation Statistics' on-time table for 2025 (public domain) and the
Upworthy Research Archive (CC BY 4.0).
"""

import hashlib
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
MOVIELENS = "https://files.grouplens.org/datasets/movielens/ml-32m.zip"
FLIGHTS = (
    "https://transtats.bts.gov/PREZIP/"
    "On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_{}.zip"
)
SOURCES = {  # name: address and SHA-256
    "ml-32m.zip": (
        MOVIELENS,
        "e4a68655d7386b8f95f2f2424b2ff975dfdd15ffd59e0d864a14dca43e99d6ee",
    ),
    "exploratory.csv": (
        "https://osf.io/download/3vqmp/",
        "8368313b060f4015a0c6fb34e6d788163cee29554144aba9390b14922eb9d8ce",
    ),
    "holdout.csv": (
        "https://osf.io/download/ynf3k/",
        "93832660b831aca16bbe314c60dba4a6815b0a5f9cdded1217671cfbfa5186ea",
    ),
    "confirmatory.csv": (
        "https://osf.io/download/vy8mj/",
        "b2a88288c88f2b67d40413c9bdbebe79a1c0b5d9a9354180549f59f3bfff685f",
    ),
} | {
    f"flights-{month:02d}.zip": (FLIGHTS.format(month), digest)
    for month, digest in enumerate(
        [
            "868387dcedaef1b8d8392e608e642219fde50d594c3cf2094aec858167629ccf",
            "12dc8dbdb3c8b3c20d4c00a8b188196ae202f781a8760871ae502a9c733d0ecd",
            "9c80fbc2112cdbf3f0613ec2001ba019b3ad75511cd69657080736e7eda9cef4",
            "f3718431e988e2afd53a1714dfca37f67355b6fc06b02eb506bffa39300d608c",
            "17c3419d7169b313b2bc8ddd3fd57e1e2d4d959c35f2da17f6a5610d4bac7d63",
            "087b75e4e059516ca1181e58955d062f341933adb2706e5b2404ed10c9ecbdc6",
            "74309a3a734d5104b4c212390c06eb3acacff15124b9cea49ba7d69a609a0d19",
            "405668b8a807266236a635efbc1e9364abfb756db1a5c895e45abc9c7b7684f1",
            "adc722b1c14944451b20ddcdbeec69bbc092310ab8044f758b8f4b82fde8d017",
            "05d14d3fd67fa3e04b97c4d6bc7386f4a6c1cda13d2506cf0e9f0a6c620ed111",
            "6d5b68eea3ebb25f3cb2843e701a6c809b5455301b3bbd7802a20d522ed770c8",
            "a2af96d186bc9997fef47382b8589198281c9a722286d88f30032af8ee7dcd0f",
        ],
        start=1,
    )
}


def download():
    for name, (address, digest) in SOURCES.items():
        path = DATA / name
        file = path if path.exists() else DATA / f"{name}.part"
        if file != path:
            print("downloading", name, flush=True)
            urllib.request.urlretrieve(address, file)
        with file.open("rb") as f:
            found = hashlib.file_digest(f, "sha256").hexdigest()
        if found != digest:
            raise SystemExit(f"{file}: not the file this post was built on ({found})")
        file.rename(path)  # only now, so that a bad download is fetched again


def films():
    with zipfile.ZipFile(DATA / "ml-32m.zip") as z:
        with z.open("ml-32m/ratings.csv") as f:
            r = pd.read_csv(f, usecols=["movieId", "rating", "timestamp"])
        with z.open("ml-32m/movies.csv") as f:
            titles = pd.read_csv(f).set_index("movieId").title
    r["year"] = pd.to_datetime(r.timestamp, unit="s").dt.year
    r["liked"] = (r.rating >= 4).astype(int)
    out = r.groupby(["movieId", "year"]).liked.agg(n="size", yes="sum").reset_index()
    out = out.rename(columns={"movieId": "film"})
    return out.assign(title=out.film.map(titles)), len(r)


def flights():
    """Late: 15 minutes or more behind schedule at the gate, cancelled or diverted."""
    use = {
        "FlightDate": "month", "Reporting_Airline": "airline",
        "Flight_Number_Reporting_Airline": "number", "Origin": "origin",
        "Dest": "dest", "CRSDepTime": "hour", "ArrDel15": "late",
    }  # fmt: skip
    months, rows = [], 0
    for month in range(1, 13):
        with zipfile.ZipFile(DATA / f"flights-{month:02d}.zip") as z:
            name = next(n for n in z.namelist() if n.endswith(".csv"))
            with z.open(name) as f:
                d = pd.read_csv(f, usecols=list(use), low_memory=False)
        d, rows = d.rename(columns=use), rows + len(d)
        d["month"] = month
        d["late"] = (d.late != 0).astype(int)  # blank when it never arrived
        hour = d.hour.astype(int) // 100
        d["hour"] = hour.where(hour.between(5, 23), 23)  # after midnight counts as 23
        key = ["month", "airline", "number", "origin", "dest"]
        d = d.groupby(key).agg(
            n=("late", "size"), yes=("late", "sum"), hour=("hour", "median")
        )
        months.append(d.reset_index().astype({"hour": int}))
    return pd.concat(months, ignore_index=True), rows


def headlines():
    """Stories with two versions or more, less the months with faulty randomisation."""
    d = pd.concat(
        pd.read_csv(DATA / f"{name}.csv", low_memory=False)
        for name in ("exploratory", "holdout", "confirmatory")
    )
    d = d.rename(
        columns={"clickability_test_id": "story", "impressions": "n", "clicks": "yes"}
    )
    day = pd.to_datetime(d.created_at, format="mixed").dt.strftime("%Y-%m-%d")
    faulty = d.story[day.between("2013-06-25", "2014-01-10")]
    d = d[~d.story.isin(faulty) & (d.n > 0)]
    d = d[d.groupby("story").yes.transform("size") >= 2]
    d = d.sort_values(["story", "created_at", "headline", "eyecatcher_id"])
    return d[["story", "n", "yes", "headline"]], d.n.sum()


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    download()
    for make in (films, flights, headlines):
        table, rows = make()
        table.to_csv(DATA / f"{make.__name__}.csv", index=False)
        print(f"{make.__name__}: {rows:,} rows counted into {len(table):,}", flush=True)
