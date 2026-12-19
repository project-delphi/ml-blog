"""Download the daily data behind Part 9: SPY, the VIX and the three-month Treasury bill.

    .venv-favorable-games-pipeline/bin/python -m favgames.runs.fetch_sp500

SPY is a fund that holds the S&P 500, and its adjusted close counts the dividends. The prices
come from Yahoo Finance, whose terms do not allow redistribution, so they stay in the
git-ignored data/yahoo/. The bill yields come from the US Treasury (public domain) and are
committed as data/treasury-3m.csv. The window is fixed, so a second run finds the same days.
"""

import csv
import io
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime

import pandas as pd

from favgames.paths import DATA

START, END = (
    "1993-01-01",
    "2026-12-01",
)  # the end is exclusive: the last day is 2026-11-30
YAHOO = DATA / "yahoo"
BILLS = DATA / "treasury-3m.csv"
AGENT = {"User-Agent": "Mozilla/5.0"}


def get(url):
    for attempt in range(5):
        try:
            request = urllib.request.Request(url, headers=AGENT)
            with urllib.request.urlopen(request, timeout=40) as response:
                return response.read().decode("utf-8")
        except OSError:
            if attempt == 4:
                raise
            time.sleep(2 ** (attempt + 1))


def prices(ticker, level=False):
    start, end = (
        int(datetime.fromisoformat(d).replace(tzinfo=UTC).timestamp())
        for d in (START, END)
    )
    chart = json.loads(
        get(
            f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?period1={start}&period2={end}"
            "&interval=1d&events=div,split&includeAdjustedClose=true"
        )
    )["chart"]["result"][0]
    zone = chart["meta"]["exchangeTimezoneName"]
    days = pd.to_datetime(chart["timestamp"], unit="s", utc=True).tz_convert(zone)
    quote = chart["indicators"]["quote"][0]
    frame = pd.DataFrame(
        {
            "date": days.strftime("%Y-%m-%d"),
            **{k: quote[k] for k in ("open", "high", "low", "close")},
            "adjclose": chart["indicators"]["adjclose"][0]["adjclose"],
        }
    )
    if level:  # an index that is read day by day: holidays come as empty rows
        return frame.dropna(subset=["close"])
    missing = frame.date[frame.adjclose.isna()].tolist()
    if missing:  # dropping a day would turn the next return into a two-day move
        raise RuntimeError(f"{ticker}: no adjusted close on {missing}")
    return frame


def bill_yields(year):
    url = (
        "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
        f"daily-treasury-rates.csv/{year}/all?type=daily_treasury_yield_curve"
        f"&field_tdr_date_value={year}&page&_format=csv"
    )
    rows = csv.DictReader(io.StringIO(get(url)))
    return [
        (datetime.strptime(r["Date"], "%m/%d/%Y").strftime("%Y-%m-%d"), r["3 Mo"])
        for r in rows
        if r["3 Mo"]
    ]


def main():
    YAHOO.mkdir(parents=True, exist_ok=True)
    for ticker, name, level in (("SPY", "SPY", False), ("%5EVIX", "VIX", True)):
        frame = prices(ticker, level)
        frame.to_csv(YAHOO / f"{name}.csv", index=False)
        print(name, len(frame), frame.date.iloc[0], frame.date.iloc[-1])
    years = range(1993, 2027)
    with ThreadPoolExecutor(4) as pool:
        rows = sorted({row for year in pool.map(bill_yields, years) for row in year})
    bills = pd.DataFrame(rows, columns=["date", "percent_per_year"])
    bills = bills[bills.date < END]
    bills.to_csv(BILLS, index=False)
    print("bills", len(bills), bills.date.iloc[0], bills.date.iloc[-1])


if __name__ == "__main__":
    main()
