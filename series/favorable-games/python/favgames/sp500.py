"""The S&P 500 as a game: a day is a toss, and you may stake more than you own.

**The bet.** You split your money every evening. The share f (the stake) goes into a fund that
holds the S&P 500, and the rest stays in a savings account, the three-month Treasury bill. If f
is above 1, the rest is a loan. A day multiplies your money by 1 + bill + f x extra, where
*extra* is what a dollar in the fund brought more than a dollar in the savings account.

**The data.** ``runs/fetch_sp500.py`` downloads the prices (Yahoo Finance, not committed) and the
bill yields (US Treasury, public domain). ``runs/sp500_days.py`` turns them into
``cache/sp500-days.csv.gz``, one row per trading day with the two numbers above, and writes
what the post and its lab read. Every stake here is known before its day begins;
``tests/test_sp500.py`` scrambles the future and checks that no stake moves.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from favgames.paths import CACHE, DATA

DAYS = CACHE / "sp500-days.csv.gz"
PER_YEAR = 252  # trading days
STAKES = np.round(np.arange(0, 12.001, 0.05), 2)  # what the program tries
LOOK_BACK = 21  # days, about a month: how wild has it been?
LOAN = 0.01  # a loan costs the bill rate plus 1% a year
TRADE = 0.0002  # buying or selling for $100 costs 2 cents


def from_prices():
    """One row per trading day: what the fund brought more than the bill, and the bill."""
    fund = pd.read_csv(DATA / "yahoo/SPY.csv", parse_dates=["date"]).set_index("date")
    bills = pd.read_csv(DATA / "treasury-3m.csv", parse_dates=["date"]).set_index(
        "date"
    )
    yearly = bills.percent_per_year / 100
    yearly = yearly.reindex(fund.index.union(yearly.index)).ffill().reindex(fund.index)
    calendar_days = fund.index.to_series().diff().dt.days
    bill = (1 + yearly.shift(1)) ** (calendar_days / 365) - 1  # yesterday's yield
    extra = fund.adjclose.pct_change() - bill
    return pd.DataFrame({"extra": extra, "bill": bill}).iloc[1:]


def load():
    return pd.read_csv(DAYS, parse_dates=["date"]).set_index("date")


def growth(stake, days):
    """The growth rate per year if you stake the same share every day."""
    factor = 1 + days.bill.to_numpy() + stake * days.extra.to_numpy()
    if factor.min() <= 0:
        return -np.inf  # you go broke
    return PER_YEAR * np.mean(np.log(factor))


def best_stake(days, stakes=STAKES):
    """The program of the post: try every stake on every day, and keep the best."""
    return float(stakes[int(np.argmax([growth(f, days) for f in stakes]))])


def wildness(days):
    """The typical size of a day's move over the last 21 days, known before the day begins."""
    return days.extra.rolling(LOOK_BACK).std().shift(1)


def month_starts(index):
    month = index.to_period("M")
    return np.flatnonzero(np.r_[True, month[1:] != month[:-1]])


def learned(days, least=PER_YEAR):
    """Once a month, the best stake on all the days so far. 0 in the first year."""
    log_factor = [
        np.log(np.maximum(1 + (days.bill + f * days.extra).to_numpy(), 1e-300))
        for f in STAKES
    ]
    return _once_a_month(days, np.array(log_factor), STAKES, least)


def follow_so_far(days, stake):
    """Twice as wild as usual, half the stake, for somebody who knows only the past.

    `stake` holds one stake for every day, known before the day begins. *Usual* is the average of
    1/wildness over all the days so far, so nothing here comes from a later day.
    """
    inverse = 1 / wildness(days)
    return (stake * inverse / inverse.expanding().mean()).fillna(0)


def _once_a_month(days, log_factor, stakes, least):
    """stakes[row] where row has the largest sum of logs over all the days before the month."""
    so_far = np.cumsum(log_factor, axis=1)
    out = np.zeros(len(days))
    starts = month_starts(days.index)
    for k, i in enumerate(starts):
        until = starts[k + 1] if k + 1 < len(starts) else len(days)
        if i >= least:
            out[i:until] = stakes[int(np.argmax(so_far[:, i - 1]))]
    return pd.Series(out, index=days.index)


def follow_wildness(days, stake):
    """Twice as wild, half the stake. The average over *all* days is the stake that was asked for.

    The average knows the whole history. It sets the size of every stake, not their pattern.
    """
    inverse = 1 / wildness(days)
    return (stake * inverse / inverse.mean()).fillna(0)


def play(stake, days, loan=0.0, trade=0.0):
    """The log of your factor on every day. The costs are those of a loan and of trading."""
    f = np.broadcast_to(np.asarray(stake, float), len(days)).copy()
    bill, extra = days.bill.to_numpy(), days.extra.to_numpy()
    factor = 1 + bill + f * extra - np.maximum(f - 1, 0) * loan / PER_YEAR
    if factor.min() <= 0:
        raise ValueError("broke")
    moved_to = f * (1 + bill + extra) / factor  # the stake after the day's move
    traded = np.abs(np.r_[f[1:], moved_to[-1]] - moved_to)
    return np.log(factor) + np.log(1 - trade * traded)


def worst_fall(logs):
    """The largest loss from any earlier high."""
    path = np.r_[0.0, np.cumsum(logs)]
    return float(1 - np.exp((path - np.maximum.accumulate(path)).min()))
