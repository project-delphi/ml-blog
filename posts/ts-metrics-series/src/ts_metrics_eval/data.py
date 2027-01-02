"""The data of the series: where each file comes from, and how to read it.

``load(name)`` returns one series and ``load_collection(name)`` a list of them.
Both look for the file under ``data/raw/<name>/``, try to download it when it is
missing, and fall back on a synthetic stand-in when that fails. The stand-in has
the length and the rough shape of the real series, and ``source`` says which one
you got, so that no page can pass synthetic numbers off as real ones.

    make data          # download what is missing, check hashes
    make data-accept   # record the hashes of what is there
"""

from __future__ import annotations

import csv
import hashlib
import http.client
import io
import json
import os
import sys
import urllib.request
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import DATA, RAW
from .seeds import rng
from .synth import Spec, generate, intermittent

MANIFEST = DATA / "manifest.json"
# Set TSM_OFFLINE=1 to forbid downloads, for instance in a test.
OFFLINE = "TSM_OFFLINE"


@dataclass(frozen=True)
class Source:
    """One download: its address, its terms, and whom to credit."""

    files: tuple[tuple[str, str], ...]  # (file name, address)
    licence: str
    credit: str
    about: str
    # Sent as the User-Agent. The default names this package.
    agent: str = "ts-metrics-eval/1.0 (data fetch)"
    # False when a later download of the same address returns other bytes.
    stable: bool = True


RDATASETS = "https://vincentarelbundock.github.io/Rdatasets/csv"
BROWNLEE = "https://raw.githubusercontent.com/jbrownlee/Datasets/master"
ZENODO = "https://zenodo.org/api/records"
R_TERMS = "GPL-2 or later (R's own datasets package), via Rdatasets"
FORECAST_TERMS = "GPL-3 (R package forecast), via Rdatasets"
TSDL_TERMS = "none stated; Time Series Data Library, via a public mirror"

SOURCES: dict[str, Source] = {
    "airpassengers": Source(
        (("AirPassengers.csv", f"{RDATASETS}/datasets/AirPassengers.csv"),),
        R_TERMS,
        "Box, Jenkins and Reinsel (1976), Time Series Analysis, series G",
        "international airline passengers per month, in thousands, 1949 to 1960",
    ),
    "lynx": Source(
        (("lynx.csv", f"{RDATASETS}/datasets/lynx.csv"),),
        R_TERMS,
        "Campbell and Walker (1977); Hudson's Bay Company records",
        "Canadian lynx trapped per year in the Mackenzie River district, 1821 to 1934",
    ),
    "sunspots": Source(
        (("sunspots.csv", f"{RDATASETS}/datasets/sunspots.csv"),),
        R_TERMS,
        "Andrews and Herzberg (1985); Swiss Federal Observatory and Tokyo Observatory",
        "mean relative sunspot number per month, 1749 to 1983",
    ),
    "wineind": Source(
        (("wineind.csv", f"{RDATASETS}/forecast/wineind.csv"),),
        FORECAST_TERMS,
        "Australian Bureau of Statistics, via the Time Series Data Library",
        "Australian wine sales per month by makers, in bottles of up to 1 litre, "
        "1980 to 1994",
    ),
    "woolyrnq": Source(
        (("woolyrnq.csv", f"{RDATASETS}/forecast/woolyrnq.csv"),),
        FORECAST_TERMS,
        "Australian Bureau of Statistics, via the Time Series Data Library",
        "Australian woollen yarn made per quarter, in tonnes, 1965 to 1994",
    ),
    "births": Source(
        (
            (
                "daily-total-female-births.csv",
                f"{BROWNLEE}/daily-total-female-births.csv",
            ),
        ),
        TSDL_TERMS,
        "Newton (1988), TIMESLAB",
        "girls born per day in California, 1959",
    ),
    "melbourne": Source(
        (("daily-min-temperatures.csv", f"{BROWNLEE}/daily-min-temperatures.csv"),),
        TSDL_TERMS,
        "Australian Bureau of Meteorology",
        "lowest temperature of the day in Melbourne, in degrees Celsius, 1981 to 1990",
    ),
    "shampoo": Source(
        (("shampoo.csv", f"{BROWNLEE}/shampoo.csv"),),
        TSDL_TERMS,
        "Makridakis, Wheelwright and Hyndman (1998), Forecasting: Methods and "
        "Applications",
        "sales of a shampoo per month over three years",
    ),
    "etth1": Source(
        (
            (
                "ETTh1.csv",
                "https://raw.githubusercontent.com/zhouhaoyi/ETDataset/main/ETT-small/ETTh1.csv",
            ),
        ),
        "CC BY-ND 4.0",
        "Zhou et al. (2021), Informer, AAAI",
        "oil temperature and six load readings of an electricity transformer in "
        "China per hour, July 2016 to June 2018",
    ),
    "jena": Source(
        (
            (
                "mpi_roof_2020a.zip",
                "https://www.bgc-jena.mpg.de/wetter/data/mpi_roof_2020a.zip",
            ),
            (
                "mpi_roof_2020b.zip",
                "https://www.bgc-jena.mpg.de/wetter/data/mpi_roof_2020b.zip",
            ),
        ),
        "CC BY 4.0",
        "Max Planck Institute for Biogeochemistry, Jena, weather station on the roof",
        "21 weather readings every 10 minutes in Jena, Germany, 2020",
    ),
    "m4_hourly": Source(
        (
            (
                "m4_hourly_dataset.zip",
                f"{ZENODO}/4656589/files/m4_hourly_dataset.zip/content",
            ),
        ),
        "CC BY 4.0",
        "Makridakis, Spiliotis and Assimakopoulos (2020); Monash Time Series "
        "Forecasting Repository (Godahewa et al. 2021)",
        "the 414 hourly series of the M4 competition",
    ),
    "m4_weekly": Source(
        (
            (
                "m4_weekly_dataset.zip",
                f"{ZENODO}/4656522/files/m4_weekly_dataset.zip/content",
            ),
        ),
        "CC BY 4.0",
        "Makridakis, Spiliotis and Assimakopoulos (2020); Monash Time Series "
        "Forecasting Repository (Godahewa et al. 2021)",
        "the 359 weekly series of the M4 competition",
    ),
    "m4_yearly": Source(
        (
            (
                "m4_yearly_dataset.zip",
                f"{ZENODO}/4656379/files/m4_yearly_dataset.zip/content",
            ),
        ),
        "CC BY 4.0",
        "Makridakis, Spiliotis and Assimakopoulos (2020); Monash Time Series "
        "Forecasting Repository (Godahewa et al. 2021)",
        "the 23,000 yearly series of the M4 competition",
    ),
    "car_parts": Source(
        (
            (
                "car_parts_dataset_without_missing_values.zip",
                f"{ZENODO}/4656021/files/car_parts_dataset_without_missing_values.zip/content",
            ),
        ),
        "CC BY 4.0",
        "Hyndman et al. (2008), Forecasting with Exponential Smoothing; Monash "
        "Time Series Forecasting Repository (Godahewa et al. 2021)",
        "monthly sales of 2,674 car parts, January 1998 to March 2002",
    ),
}


@dataclass
class Series:
    """One time series, with what a forecaster needs to know about it.

    Attributes:
        name: Key in ``SOURCES``.
        y: The observations, oldest first.
        period: Seasonal period m, in steps; 1 when there is none.
        step: What one step is: "month", "year", "quarter", "day", "hour", ...
        start: Date of the first observation, as text.
        unit: Unit of ``y``.
        source: "download" for the real file, "synthetic" for the stand-in.
        covariates: Other series on the same clock, by name.
        missing: Positions of ``y`` that the source left empty and ``load`` filled
            with the last value before them; ``None`` when there were none.
    """

    name: str
    y: np.ndarray
    period: int
    step: str
    start: str
    unit: str
    source: str = "download"
    covariates: dict[str, np.ndarray] = field(default_factory=dict)
    missing: np.ndarray | None = None

    def __len__(self) -> int:
        return len(self.y)


# Part 11: two portfolios of ten S&P 500 stocks, each with its Yahoo symbol.
# The ten largest companies in the index by market value at the end of 2006, ...
STOCKS_2006 = {
    "XOM": "Exxon Mobil",
    "GE": "General Electric",
    "MSFT": "Microsoft",
    "C": "Citigroup",
    "BAC": "Bank of America",
    "T": "AT&T",
    "PG": "Procter & Gamble",
    "WMT": "Walmart",
    "JNJ": "Johnson & Johnson",
    "PFE": "Pfizer",
}
# ... and the ten largest at the end of 2026 among those listed since 2007. Three
# larger ones were not listed yet: Broadcom, Meta Platforms and Tesla.
STOCKS_2026 = {
    "AAPL": "Apple",
    "GOOGL": "Alphabet",
    "MSFT": "Microsoft",
    "NVDA": "NVIDIA",
    "AMZN": "Amazon",
    "LLY": "Eli Lilly",
    "BRK-B": "Berkshire Hathaway",
    "WMT": "Walmart",
    "JPM": "JPMorgan Chase",
    "MU": "Micron Technology",
}
STOCK_DAYS = ("2007-01-01", "2027-01-01")  # the end is exclusive: 20 years


def _yahoo(symbol: str) -> str:
    start, end = (int(np.datetime64(day, "s").astype("int64")) for day in STOCK_DAYS)
    return (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
        f"?period1={start}&period2={end}&interval=1d&events=div,split"
        "&includeAdjustedClose=true"
    )


SOURCES["stocks"] = Source(
    tuple(
        (f"{symbol}.json", _yahoo(symbol))
        for symbol in dict.fromkeys([*STOCKS_2006, *STOCKS_2026])
    ),
    "Yahoo's terms of service: personal use, no redistribution",
    "Yahoo Finance, chart service",
    "adjusted closing prices of 18 S&P 500 stocks per trading day, 2007 to 2026",
    # The service answers a browser and turns away a client it does not know.
    agent="Mozilla/5.0",
    # A dividend paid later rescales every earlier adjusted close.
    stable=False,
)


# ------------------------------------------------------------------ download


def raw_path(name: str, file: str) -> Path:
    return RAW / name / file


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_manifest() -> dict:
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}


def fetch(name: str, *, quiet: bool = False) -> bool:
    """Download the files of one source that are missing. Return whether all are there."""
    source = SOURCES[name]
    for file, url in source.files:
        path = raw_path(name, file)
        if path.exists():
            continue
        if os.environ.get(OFFLINE):
            return False
        path.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(url, headers={"User-Agent": source.agent})
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                body = response.read()
        except (OSError, http.client.HTTPException) as problem:
            # HTTPException: the server closed the connection partway through.
            if not quiet:
                print(f"{name}: could not download {file} ({problem})", file=sys.stderr)
            return False
        # Write under a temporary name: a half-written file must not look complete.
        partial = path.with_suffix(path.suffix + ".part")
        partial.write_bytes(body)
        partial.replace(path)
    return True


def check(name: str) -> list[str]:
    """Compare the files of one source with the manifest. Return the complaints.

    A source that is not ``stable`` may differ from the manifest: its address
    returns other bytes on another day. ``changed`` lists those files.
    """
    recorded = read_manifest().get(name, {}).get("files", {})
    problems = []
    for file, _ in SOURCES[name].files:
        path = raw_path(name, file)
        if not path.exists():
            problems.append(f"{name}/{file} is missing")
        elif file not in recorded:
            problems.append(f"{name}/{file} is not in the manifest")
        elif SOURCES[name].stable and recorded[file]["sha256"] != sha256(path):
            problems.append(f"{name}/{file} differs from the manifest")
    return problems


def changed(name: str) -> list[str]:
    """The files of a source that are there but differ from the manifest."""
    recorded = read_manifest().get(name, {}).get("files", {})
    return [
        file
        for file, _ in SOURCES[name].files
        if raw_path(name, file).exists()
        and file in recorded
        and recorded[file]["sha256"] != sha256(raw_path(name, file))
    ]


def write_manifest() -> None:
    """Record address, size, hash and terms of every file that is there.

    A file that is not there keeps the entry it had: one download that failed
    must not erase what is recorded about it.
    """
    before = read_manifest()
    manifest = {}
    for name, source in SOURCES.items():
        kept = before.get(name, {}).get("files", {})
        files = {}
        for file, url in source.files:
            path = raw_path(name, file)
            if path.exists():
                files[file] = {
                    "url": url,
                    "bytes": path.stat().st_size,
                    "sha256": sha256(path),
                }
            elif file in kept:
                files[file] = kept[file]
        manifest[name] = {
            "about": source.about,
            "credit": source.credit,
            "licence": source.licence,
            "files": files,
        }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")


# ------------------------------------------------------------------- parsing


def _column(path: Path, column: str) -> np.ndarray:
    with path.open(newline="") as handle:
        return np.array([float(row[column]) for row in csv.DictReader(handle)])


def _zip_text(path: Path, encoding: str = "utf-8") -> str:
    """Return the text of the only member of a zip, without unpacking it to disk."""
    with zipfile.ZipFile(path) as archive:
        (member,) = archive.namelist()
        return archive.read(member).decode(encoding, errors="replace")


def read_tsf(text: str) -> list[np.ndarray]:
    """Read the series of a Monash ``.tsf`` file. Missing values become NaN.

    A data line holds the attributes and then the values, separated by colons:
    ``T1:1998-01-01 00-00-00:0,2,0,1``.
    """
    series, in_data = [], False
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.lower().startswith("@data"):
            in_data = True
        elif in_data:
            values = line.rsplit(":", 1)[1].split(",")
            series.append(np.array([np.nan if v == "?" else float(v) for v in values]))
    return series


JENA_TARGET = "T (degC)"
# The oil temperature of the transformer, as the ETT files name the column.
ETT_TARGET = "OT"  # codespell:ignore ot


def read_jena(paths: list[Path]) -> tuple[list[str], np.ndarray, np.ndarray]:
    """Read the 10-minute Jena files.

    Returns:
        The channel names, the hour of the year that each row belongs to, and an
        (n, 21) array of readings. A stamp closes its ten minutes, so 00:10 to
        01:00 make up hour 0.
    """
    names: list[str] = []
    hours, rows = [], []
    for path in paths:
        reader = csv.reader(io.StringIO(_zip_text(path, "latin-1")))
        header = next(reader)
        names = [h.strip() for h in header[1:]]
        for row in reader:
            if not row:
                continue
            stamp = np.datetime64(
                f"{row[0][6:10]}-{row[0][3:5]}-{row[0][0:2]}T{row[0][11:19]}"
            )
            since = stamp - np.datetime64("2020-01-01T00:00:00")
            hours.append((int(since / np.timedelta64(1, "m")) - 10) // 60)
            rows.append([float(v) for v in row[1:]])
    values = np.array(rows)
    # The station writes -9999 for a reading it did not take.
    values[values <= -9000] = np.nan
    return names, np.array(hours), values


def hourly_mean(hours: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Average the readings of each clock hour. An hour without readings is NaN."""
    keep = hours >= 0
    hours, values = hours[keep], values[keep]
    n = int(hours.max()) + 1
    seen = ~np.isnan(values)
    total = np.zeros((n, values.shape[1]))
    count = np.zeros((n, values.shape[1]))
    np.add.at(total, hours, np.where(seen, values, 0.0))
    np.add.at(count, hours, seen)
    return np.where(count > 0, total / np.maximum(count, 1), np.nan)


def carry_forward(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Fill each missing value with the last one observed before it.

    This uses the past only. Interpolating across a gap would use the value after
    it, which a forecast made inside the gap could not have known.

    Returns:
        The filled array and the positions that were filled. Missing values before
        the first observation take that first observation.
    """
    x = np.asarray(x, float)
    missing = np.isnan(x)
    if not missing.any():
        return x, np.array([], dtype=int)
    last = np.maximum.accumulate(np.where(missing, -1, np.arange(len(x))))
    first = int(np.argmax(~missing))
    return x[np.where(last < 0, first, last)], np.flatnonzero(missing)


# ------------------------------------------------------------------- loading

# name -> (column, period, step, start, unit)
_SINGLE = {
    "airpassengers": ("value", 12, "month", "1949-01", "thousand passengers"),
    "lynx": ("value", 1, "year", "1821", "lynx trapped"),
    "sunspots": ("value", 12, "month", "1749-01", "sunspot number"),
    "wineind": ("value", 12, "month", "1980-01", "units sold"),
    "woolyrnq": ("value", 4, "quarter", "1965-Q1", "tonnes"),
    "births": ("Births", 7, "day", "1959-01-01", "births"),
    "melbourne": ("Temp", 365, "day", "1981-01-01", "degrees Celsius"),
    "shampoo": ("Sales", 12, "month", "year 1, month 1", "sales"),
}


def load(name: str) -> Series:
    """Return one series: the real file when it can be had, else a stand-in."""
    have = fetch(name, quiet=True)
    if not have:
        print(
            f"{name}: no file and no download, using a synthetic stand-in",
            file=sys.stderr,
        )
        return _stand_in(name)
    if name in _SINGLE:
        column, period, step, start, unit = _SINGLE[name]
        y = _column(raw_path(name, SOURCES[name].files[0][0]), column)
        return Series(name, y, period, step, start, unit)
    if name == "etth1":
        path = raw_path(name, "ETTh1.csv")
        columns = ["HUFL", "HULL", "MUFL", "MULL", "LUFL", "LULL"]
        return Series(
            name,
            _column(path, ETT_TARGET),
            24,
            "hour",
            "2016-07-01",
            "degrees Celsius",
            covariates={c: _column(path, c) for c in columns},
        )
    if name == "jena":
        names, hours, values = read_jena(
            [raw_path(name, f) for f, _ in SOURCES[name].files]
        )
        hourly = hourly_mean(hours, values)
        target = names.index(JENA_TARGET)
        y, missing = carry_forward(hourly[:, target])
        return Series(
            name,
            y,
            24,
            "hour",
            "2020-01-01",
            "degrees Celsius",
            covariates={
                n: carry_forward(hourly[:, j])[0]
                for j, n in enumerate(names)
                if j != target
            },
            missing=missing,
        )
    raise KeyError(name)


# name -> (period, forecast horizon of the competition, step)
_COLLECTIONS = {
    "m4_hourly": (24, 48, "hour"),
    "m4_weekly": (1, 13, "week"),
    "m4_yearly": (1, 6, "year"),
    "car_parts": (12, 12, "month"),
}


@dataclass
class Collection:
    """Many series of one kind, of possibly different lengths."""

    name: str
    series: list[np.ndarray]
    period: int
    horizon: int
    step: str
    source: str = "download"

    def __len__(self) -> int:
        return len(self.series)


def load_collection(name: str) -> Collection:
    """Return a set of series: the real file when it can be had, else a stand-in."""
    period, horizon, step = _COLLECTIONS[name]
    if fetch(name, quiet=True):
        text = _zip_text(raw_path(name, SOURCES[name].files[0][0]), "latin-1")
        return Collection(name, read_tsf(text), period, horizon, step)
    print(
        f"{name}: no file and no download, using a synthetic stand-in", file=sys.stderr
    )
    gen = rng("stand-in", name)
    if name == "car_parts":
        return Collection(
            name, intermittent(2674, 51, name), period, horizon, step, "synthetic"
        )
    count = {"m4_hourly": 414, "m4_weekly": 359, "m4_yearly": 2000}[name]
    series = []
    for i in range(count):
        length = int(gen.integers(8 * max(period, 4), 40 * max(period, 4)))
        spec = Spec(
            n=length,
            period=period,
            level=float(np.exp(gen.uniform(np.log(20), np.log(20000)))),
            trend=float(gen.normal(0, 0.002)),
            season=float(gen.uniform(0.05, 0.4)) if period > 1 else 0.0,
            noise=float(gen.uniform(0.02, 0.1)),
            ar=float(gen.uniform(0.3, 0.95)),
        )
        series.append(np.maximum(generate(spec, name, i).y, 0.0))
    return Collection(name, series, period, horizon, step, "synthetic")


# ---------------------------------------------------------------- stand-ins

# What the stand-in of each series is made of. Lengths and periods match the real
# files; levels and swings are rough. They keep the pipeline and the tests running
# without a network, and nothing more.
_STAND_INS = {
    "airpassengers": Spec(
        n=144, period=12, level=120, trend=0.02, season=0.18, noise=0.03, ar=0.6,
        multiplicative=True,
    ),
    "lynx": Spec(n=114, period=10, level=1500, season=0.9, noise=0.35, ar=0.5),
    "sunspots": Spec(n=2820, period=132, level=50, season=0.8, noise=0.3, ar=0.8),
    "wineind": Spec(n=176, period=12, level=22000, trend=0.001, season=0.35, noise=0.08),
    "woolyrnq": Spec(n=119, period=4, level=6500, trend=-0.002, season=0.1, noise=0.06),
    "births": Spec(n=365, period=7, level=42, trend=0.0004, season=0.03, noise=0.17),
    "melbourne": Spec(n=3650, period=365, level=11, season=0.45, noise=0.25, ar=0.6),
    "shampoo": Spec(n=36, period=12, level=200, trend=0.06, noise=0.25),
    "etth1": Spec(
        n=17420, period=24, level=15, season=0.15, noise=0.04, ar=0.97,
        changepoints=((0.55, -0.5),), hetero=2.0,
    ),
    "jena": Spec(n=8782, period=24, level=10, season=0.35, noise=0.06, ar=0.97),
}  # fmt: skip


def _stand_in(name: str) -> Series:
    spec = _STAND_INS[name]
    made = generate(spec, "stand-in", name)
    y = made.y
    if name == "lynx":
        # The real counts run from 39 to 6,991 and never reach zero, and Parts 3
        # and 8 take their logarithm. So the swing is made on the log scale.
        y = spec.level * np.exp(y / spec.level - 1)
    elif name in {"airpassengers", "births", "shampoo"}:
        y = np.maximum(y, 1.0)  # counts and sales that are never zero
    elif name == "sunspots":
        y = np.maximum(y, 0.0)
    if name == "births":
        y = np.round(y)
    covariates = {}
    if name == "jena":
        # The channels that Parts 7 and 8 name. Some follow the temperature, the
        # pressure and the wind do not, and the sunlight follows the clock.
        gen = rng("stand-in", name, "covariates")
        covariates = {
            "Tdew (degC)": y - 4 + gen.normal(0, 1.0, len(y)),
            "Tpot (K)": y + 283.5 + gen.normal(0, 0.1, len(y)),
            "p (mbar)": 990 + 8 * generate(Spec(n=len(y), ar=0.99), name, "p").y / 100,
            "rh (%)": np.clip(
                75 - 2 * (y - y.mean()) + gen.normal(0, 5, len(y)), 5, 100
            ),
        }
        # Drawn after the others, so that adding them changed none of those.
        sun = np.maximum(0.0, np.sin(2 * np.pi * (np.arange(len(y)) % 24 - 6) / 24))
        covariates["wv (m/s)"] = np.abs(2 + gen.normal(0, 1.5, len(y)))
        covariates["SWDR (W/m²)"] = 600 * sun * gen.uniform(0.3, 1.0, len(y))
    if name == "etth1":
        gen = rng("stand-in", name, "covariates")
        covariates = {
            c: 5 + gen.normal(0, 1, len(y))
            for c in ["HUFL", "HULL", "MUFL", "MULL", "LUFL", "LULL"]
        }
    period = 1 if name == "lynx" else (12 if name == "sunspots" else spec.period)
    if name in _SINGLE:
        _, period, step, start, unit = _SINGLE[name]
    else:
        step, start, unit = "hour", "synthetic", "degrees Celsius"
    return Series(name, y, period, step, start, unit, "synthetic", covariates)


# ------------------------------------------------------------------- stocks


@dataclass
class Prices:
    """Adjusted closing prices of several stocks on the same trading days.

    Attributes:
        symbols: The Yahoo symbols, in the order of the columns.
        names: The company names, in the same order.
        days: The trading days, as ISO dates.
        close: Adjusted closes, one row per day and one column per stock. An
            adjusted close already holds dividends and splits, so the ratio of two
            of them is a total return.
        source: "download" for the real files, "synthetic" for the stand-in.
    """

    symbols: list[str]
    names: list[str]
    days: list[str]
    close: np.ndarray
    source: str = "download"
    name: str = "stocks"

    def __len__(self) -> int:
        return len(self.days)


def read_chart(path: Path) -> tuple[list[str], np.ndarray]:
    """Read one file of the chart service: the days and the adjusted closes."""
    from datetime import datetime
    from zoneinfo import ZoneInfo

    chart = json.loads(path.read_text())["chart"]["result"][0]
    zone = ZoneInfo(chart["meta"]["exchangeTimezoneName"])
    days = [
        datetime.fromtimestamp(stamp, zone).date().isoformat()
        for stamp in chart["timestamp"]
    ]
    close = chart["indicators"]["adjclose"][0]["adjclose"]
    # A missing close would turn the next return into a move over two days.
    missing = [day for day, value in zip(days, close) if value is None]
    if missing:
        raise ValueError(f"{path.name}: no adjusted close on {missing[:5]}")
    return days, np.array(close, float)


def load_prices(stocks: dict[str, str]) -> Prices:
    """Return the prices of the given stocks: the real files, else a stand-in."""
    symbols, names = list(stocks), list(stocks.values())
    if not fetch("stocks", quiet=True):
        print(
            "stocks: no files and no download, using a synthetic stand-in",
            file=sys.stderr,
        )
        return _stand_in_prices(symbols, names)
    columns, days = [], None
    for symbol in symbols:
        these, close = read_chart(raw_path("stocks", f"{symbol}.json"))
        if days is not None and these != days:
            raise ValueError(f"{symbol}: its trading days differ from the others'")
        days = these
        columns.append(close)
    return Prices(symbols, names, days, np.column_stack(columns))


def _stand_in_prices(symbols: list[str], names: list[str]) -> Prices:
    """Made-up prices with a shared market move, for a machine without a network."""
    start, end = (np.datetime64(day) for day in STOCK_DAYS)
    days = np.arange(start, end)
    days = days[np.is_busday(days)]
    gen = rng("stand-in", "stocks")
    market = gen.normal(0.0003, 0.009, len(days))
    market[400:520] -= 0.006  # one long fall
    out = []
    for symbol in symbols:
        own = rng("stand-in", "stocks", symbol).normal(0.0001, 0.012, len(days))
        out.append(100 * np.exp(np.cumsum(market + own)))
    return Prices(
        symbols, names, [str(d) for d in days], np.column_stack(out), "synthetic"
    )


# --------------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    accept = "--accept" in args
    failed = [name for name in SOURCES if not fetch(name)]
    if accept or not MANIFEST.exists():
        write_manifest()
        print(f"wrote {MANIFEST.relative_to(DATA.parent)}")
    problems = [p for name in SOURCES if name not in failed for p in check(name)]
    for name, source in SOURCES.items():
        if not source.stable and changed(name):
            print(
                f"{name}: {len(changed(name))} files differ from the manifest, as "
                "a new download of this source does; --accept records them"
            )
    for name in failed:
        print(f"{name}: not downloaded; its pages would use a synthetic stand-in")
    for problem in problems:
        print(problem)
    if problems:
        print("Run with --accept to take the files as they are.")
    if not failed and not problems:
        print(f"data: {len(SOURCES)} sources match the manifest")
    return 1 if failed or problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
