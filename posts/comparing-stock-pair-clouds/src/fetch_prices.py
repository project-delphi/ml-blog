"""Download daily adjusted closes for the four stocks the post compares.

Run once before the first render:

    .venv-stock-pairs/bin/python posts/comparing-stock-pair-clouds/src/fetch_prices.py

Prices come from Yahoo Finance's chart service, whose terms do not allow
redistribution, so they are cached in the post's git-ignored ``data/`` and never
committed. The published page is rebuilt from ``_freeze/``, which holds only the
computed results. The window is fixed, so a re-fetch returns the same days.
"""

import json
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

TICKERS = ("GOOGL", "META", "WMT", "AMZN")
START, END = "2022-06-01", "2026-12-01"  # end exclusive: last day 2026-11-30
DATA = Path(__file__).resolve().parent.parent / "data"


def fetch(ticker: str) -> pd.DataFrame:
    start, end = (
        int(datetime.fromisoformat(d).replace(tzinfo=UTC).timestamp())
        for d in (START, END)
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
                raise RuntimeError(f"Yahoo returned no prices for {ticker}") from err
            time.sleep(2 ** (attempt + 1))
    tz = chart["meta"]["exchangeTimezoneName"]
    days = pd.to_datetime(chart["timestamp"], unit="s", utc=True).tz_convert(tz)
    frame = pd.DataFrame(
        {
            "date": days.strftime("%Y-%m-%d"),
            "adjclose": chart["indicators"]["adjclose"][0]["adjclose"],
        }
    )
    # A missing close would be dropped later and turn the next return into a
    # two-day move, so refuse it here.
    missing = frame.date[frame.adjclose.isna()].tolist()
    if missing:
        raise RuntimeError(f"{ticker}: no adjusted close on {missing}")
    return frame


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    for t in TICKERS:
        frame = fetch(t)
        frame.to_csv(DATA / f"{t}.csv", index=False)
        print(f"{t}: {len(frame)} days, {frame.date.iloc[0]} to {frame.date.iloc[-1]}")
