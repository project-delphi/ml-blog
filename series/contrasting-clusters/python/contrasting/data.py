"""The series' three real datasets, each downloaded once and cached.

- :func:`penguins`: Palmer penguins (Gorman, Williams and Fraser 2014), a small
  table with four numeric measurements and three species. Committed with the
  series, because it is 14 kB.
- :func:`pbmc3k` / :func:`pbmc3k_processed`: 10x Genomics' 2,700 peripheral blood
  mononuclear cells, through Scanpy's dataset helpers.
- :func:`newsgroups`: 20 Newsgroups (Lang 1995), through scikit-learn.
- :func:`stock_returns`: daily log returns of four stocks and the S&P 500 since 1986,
  from Yahoo Finance's chart service. Its terms do not allow redistribution, so
  the prices are cached locally and never committed.
- :func:`kdd_connections`: normal web and mail connections from KDD Cup 1999,
  through scikit-learn, cached as a small Parquet file.

The downloads go to the git-ignored ``data/`` folder (see :mod:`paths`).
Every call reads from disk and returns a fresh object, because Scanpy's
preprocessing works in place and a shared object would leak one post cell's
normalisation into the next.
``python -m contrasting.data`` fetches them ahead of a render.
"""

import json
import time
import urllib.request
from datetime import UTC, datetime

import numpy as np
import pandas as pd

from .paths import data_dir

PENGUIN_FEATURES = [
    "bill_length_mm",
    "bill_depth_mm",
    "flipper_length_mm",
    "body_mass_g",
]


def penguins(complete: bool = True) -> pd.DataFrame:
    """Palmer penguins: one row per bird, 4 numeric features and 4 labels.

    Args:
        complete: drop the birds missing any numeric measurement or sex.
    """
    df = pd.read_csv(data_dir() / "penguins.csv")
    for col in ("species", "island", "sex"):
        df[col] = df[col].astype("category")
    if complete:
        df = df.dropna(subset=[*PENGUIN_FEATURES, "sex"]).reset_index(drop=True)
    return df


def _scanpy_dataset(name: str):
    import scanpy as sc

    sc.settings.datasetdir = data_dir() / "scanpy"
    return getattr(sc.datasets, name)()


def pbmc3k():
    """Raw UMI counts for 2,700 cells by 32,738 genes, as an AnnData object."""
    return _scanpy_dataset("pbmc3k")


def pbmc3k_processed():
    """Scanpy's tutorial output: 2,638 filtered cells with Louvain cell-type labels."""
    return _scanpy_dataset("pbmc3k_processed")


def newsgroups(subset: str = "all", categories=None):
    """20 Newsgroups posts with headers, signatures and quoted replies removed.

    Removing them keeps the classifier from separating groups by email address
    or by the quoted text of the post being answered.
    """
    from sklearn.datasets import fetch_20newsgroups

    return fetch_20newsgroups(
        data_home=data_dir() / "sklearn",
        subset=subset,
        categories=categories,
        remove=("headers", "footers", "quotes"),
    )


STOCKS = {
    "AAPL": "AAPL",
    "MSFT": "MSFT",
    "WMT": "WMT",
    "TGT": "TGT",
    "^GSPC": "S&P 500",
}
STOCK_START, STOCK_END = (
    "1986-03-13",
    "2026-12-01",
)  # end exclusive: last day 2026-11-30


def _yahoo_daily(ticker: str) -> pd.DataFrame:
    """Daily split- and dividend-adjusted closes for one ticker, cached as CSV."""
    path = data_dir() / "yahoo" / f"{ticker.lstrip('^')}.csv"
    if not path.exists():
        start, end = (
            int(datetime.fromisoformat(d).replace(tzinfo=UTC).timestamp())
            for d in (STOCK_START, STOCK_END)
        )
        url = (
            f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
            f"?period1={start}&period2={end}&interval=1d&events=div,split"
            "&includeAdjustedClose=true"
        )
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    chart = json.load(response)["chart"]["result"][0]
                break
            except (OSError, ValueError, KeyError, TypeError, IndexError) as err:
                if attempt == 3:
                    raise RuntimeError(
                        f"Yahoo returned no prices for {ticker}"
                    ) from err
                time.sleep(2 ** (attempt + 1))
        tz = chart["meta"]["exchangeTimezoneName"]
        days = pd.to_datetime(chart["timestamp"], unit="s", utc=True).tz_convert(tz)
        frame = pd.DataFrame(
            {
                "date": days.strftime("%Y-%m-%d"),
                "close": chart["indicators"]["quote"][0]["close"],
                "adjclose": chart["indicators"]["adjclose"][0]["adjclose"],
            }
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(path, index=False)
    return pd.read_csv(path, parse_dates=["date"]).set_index("date")


def stock_returns() -> pd.DataFrame:
    """Daily log returns, in percent, of AAPL, MSFT, WMT, TGT and the S&P 500.

    Trading days from 1986-03-14 to 2026-11-30 on which every series has a
    close. Prices are adjusted for splits and dividends, so a 20-for-1 split is
    not a 95% loss.
    """
    # each ticker's returns first, so a missing close drops returns, not merges them
    returns = {
        name: 100 * np.log(_yahoo_daily(t)["adjclose"]).diff()
        for t, name in STOCKS.items()
    }
    return pd.concat(returns, axis=1).dropna()


def kddcup(subset: str, percent10: bool = True) -> pd.DataFrame:
    """One KDD Cup 1999 subset (``"http"`` or ``"smtp"``), from the 10% sample or all.

    scikit-learn keeps the connections of that service and three features,
    each transformed to ``log(x + 0.1)``: ``duration`` (seconds),
    ``src_bytes`` (bytes from the client) and ``dst_bytes`` (bytes back from the
    server). ``label`` is ``normal`` or the attack's name.
    """
    from sklearn.datasets import fetch_kddcup99

    bunch = fetch_kddcup99(
        subset=subset, percent10=percent10, data_home=data_dir() / "sklearn"
    )
    frame = pd.DataFrame(bunch.data, columns=bunch.feature_names).astype(float)
    frame["label"] = pd.Series(bunch.target).astype(str).str.rstrip(".")
    return frame


def trading_days(seed: int = 20261206, window: int = 21) -> pd.DataFrame:
    """Daily returns with each day clustered as calm or turbulent.

    Each day is described by two numbers from the S&P 500's previous
    ``window`` trading days, which end the day before: the log of the standard
    deviation of its daily returns, and their sum. k-means with two clusters on
    those, standardised, splits the days; the cluster with the higher volatility
    is ``turbulent``. The day's own returns play no part in its label. Returns
    :func:`stock_returns` for the labelled days, ties broken by
    :func:`break_ties`, with a ``regime`` column.
    """
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler

    returns = stock_returns()
    index = returns["S&P 500"]
    past = pd.concat(
        {
            "log_vol": np.log(index.rolling(window).std().shift(1)),
            "trend": index.rolling(window).sum().shift(1),
        },
        axis=1,
    ).dropna()
    labels = KMeans(2, n_init=20, random_state=seed).fit_predict(
        StandardScaler().fit_transform(past)
    )
    stormy = past["log_vol"].groupby(labels).mean().idxmax()
    out = returns.loc[past.index].join(past)
    out["regime"] = np.where(labels == stormy, "turbulent", "calm")
    # about 2-3% of returns are exactly zero; break the ties so ranks exist
    cols = list(STOCKS.values())
    out[cols] = break_ties(out[cols].to_numpy(), seed)
    return out


def kdd_connections() -> pd.DataFrame:
    """Every normal web (http) and mail (smtp) connection in the full KDD Cup 1999 data.

    565,287 web and 95,126 mail connections, each with ``duration``,
    ``src_bytes`` and ``dst_bytes`` on scikit-learn's ``log(x + 0.1)`` scale and
    a ``service`` column. The first call loads the full data through
    scikit-learn (about four minutes and 6 GB of memory) and caches these rows
    as a small Parquet file; later calls read that file.
    """
    path = data_dir() / "kdd" / "http_smtp_normal.parquet"
    if not path.exists():
        frames = []
        for subset in ("http", "smtp"):
            frame = kddcup(subset, percent10=False)
            frame = frame[frame.label == "normal"].drop(columns="label")
            frames.append(frame.assign(service=subset))
        path.parent.mkdir(parents=True, exist_ok=True)
        pd.concat(frames, ignore_index=True).to_parquet(path)
    return pd.read_parquet(path)


def break_ties(X, seed: int) -> np.ndarray:
    """Add a uniform nudge of at most 1e-6 to every value.

    KDD's byte counts repeat often, and ranks of tied values are not defined.
    The nudge orders tied values at random and moves no value visibly.
    """
    X = np.asarray(X, float)
    return X + np.random.default_rng(seed).uniform(-1e-6, 1e-6, X.shape)


def fetch_all() -> None:
    """Download and cache every dataset, printing a line for each."""
    df = penguins(complete=False)
    print(f"penguins: {len(df)} rows")
    raw = pbmc3k()
    print(f"pbmc3k: {raw.n_obs} cells x {raw.n_vars} genes")
    proc = pbmc3k_processed()
    print(
        f"pbmc3k_processed: {proc.n_obs} cells, {proc.obs['louvain'].nunique()} labels"
    )
    news = newsgroups()
    print(f"newsgroups: {len(news.data)} posts in {len(news.target_names)} groups")
    returns = stock_returns()
    print(
        f"stock_returns: {len(returns)} days, {returns.index[0]:%Y-%m-%d} to "
        f"{returns.index[-1]:%Y-%m-%d}"
    )
    kdd = kdd_connections()
    print(f"kdd_connections: {kdd.service.value_counts().to_dict()}")


if __name__ == "__main__":
    fetch_all()
