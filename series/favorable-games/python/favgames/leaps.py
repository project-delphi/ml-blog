"""One-year options on the S&P 500: what they cost, what they paid, and how many Kelly buys.

**The bet.** On the first trading day of a quarter you pay for the right to buy the fund (SPY) at
a fixed price, the strike, when a year is over. If the fund is then worth more than the strike,
you get the difference, and otherwise you get nothing. The rest of your money is in the fund or in
the savings account. Nobody changes anything before the year is over.

**The data.** ``runs/fetch_options.py`` downloads the option prices (not committed).
``runs/leaps_years.py`` turns them into ``cache/leaps-bets.csv``, one row for each bet.

**The bag of years.** A year is 252 trading days in a row. One begins on every day of Part 9's
data, so there are more than 8,000 of them, with all their crashes. Each slip says what stocks
became in that year, compared with the savings account. A gambler may change the edge of the bag,
and nothing else. No gambler here sees the future; ``tests/test_leaps.py`` scrambles it and checks
that no split moves.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from favgames.paths import CACHE
from favgames.sp500 import PER_YEAR

BETS = CACHE / "leaps-bets.csv"
STRIKES = (0.9, 1.0, 1.1)  # as a share of the fund's price on the day you buy
QUARTERS = (1, 4, 7, 10)  # the months in which a game can start
FIRST, LAST = 2008, 2025  # the years in which somebody buys
NEAR = 0.012  # a strike counts if it is this close to the one we want
PRICE = 0.08  # the option of the mean January: $8 if the fund costs $100


# --- which option -----------------------------------------------------------------------------


def first_days(index, month):
    """The first trading day of this month in every year, and one more at the end."""
    days = [
        index[(index.year == y) & (index.month == month)][0]
        for y in range(FIRST, LAST + 1)
    ]
    later = index[(index.year == LAST + 1) & (index.month == month)]
    return [*days, later[0]]


def choose(quotes, spot, until, strike):
    """The option that ends last, but not after `until`, and whose strike is the nearest one.

    `quotes` are all options of one day (type, strike, expiration, bid, ask). An expiry counts if
    it has a strike close to the wanted one and at least ten strikes around today's price.
    """
    calls = quotes[(quotes.type == "call") & (quotes.expiration <= until)]
    for end in sorted(calls.expiration.unique(), reverse=True):
        chain = calls[calls.expiration == end]
        share = chain.strike / spot
        if (share.between(0.8, 1.2)).sum() < 10 or (share - strike).abs().min() > NEAR:
            continue
        return chain.loc[(share - strike).abs().idxmin()]
    raise LookupError(
        f"no option with a strike of {strike:.0%} that ends before {until}"
    )


def settle(option, close):
    """What the option pays: the fund's last price up to its end minus the strike, or nothing."""
    end = close.index[close.index <= option.expiration][-1]
    return end, max(float(close[end]) - option.strike, 0.0)


# --- the bag of years -------------------------------------------------------------------------


def years_of(days):
    """What $1 in stocks became, divided by what $1 in savings became, for every 252 days in a row."""
    path = ((1 + days.bill + days.extra) / (1 + days.bill)).cumprod()
    return (path / path.shift(PER_YEAR)).dropna().to_numpy()


def with_edge(years, edge):
    """The same years, moved up or down together until their mean is 1 plus the edge."""
    return years / years.mean() * (1 + edge)


def wilder(years, times):
    """Every move of the years is `times` as large, and the mean stays."""
    log = np.log(years)
    moved = np.exp(log.mean() + times * (log - log.mean()))
    return moved / moved.mean() * years.mean()


def times_for_price(years, strike, price):
    """How much wilder must the years be until an option is worth its price without an edge?"""
    fair = with_edge(years, 0)
    low, high = 0.1, 5.0
    for _ in range(60):
        times = (low + high) / 2
        worth = np.maximum(wilder(fair, times) - strike, 0).mean()
        low, high = (times, high) if worth < price else (low, times)
    return times


# --- how to split the money ---------------------------------------------------------------------


def growth(in_stocks, in_options, stocks, options, savings):
    """The mean of the log factor. The arguments with an s are what $1 becomes in every outcome."""
    factor = (
        (1 - in_stocks - in_options) * savings
        + in_stocks * stocks
        + in_options * options
    )
    with np.errstate(divide="ignore"):
        return np.mean(np.log(np.maximum(factor, 0)))


def best_split(stocks, options, savings, step=0.05, no_stocks=False):
    """Try every split of the money between savings, stocks and options, and keep the best."""
    n = round(1 / step)
    splits = [
        (s / n, o / n)
        for s in range(1 if no_stocks else n + 1)
        for o in range(n + 1 - s)
    ]
    return max(splits, key=lambda split: growth(*split, stocks, options, savings))


def best_loan(stocks, savings, step=0.05, most=6.0):
    """The best stake in stocks alone, if a loan costs what the savings account pays."""
    stakes = np.arange(0, most + step / 2, step)
    with np.errstate(divide="ignore"):
        rates = [
            np.mean(np.log(np.maximum(savings + f * (stocks - savings), 0)))
            for f in stakes
        ]
    return float(stakes[int(np.argmax(rates))])


def forecast(years, offer):
    """What $1 becomes in stocks and in the option, for every year in the bag.

    `offer` holds the strike, the ask, the forward price and the savings factor, all as shares of
    the fund's price on the day of the bet. The forward price is where the fund's price ends if
    stocks do as well as the savings account. The dividends go to those who own stocks.
    """
    end = offer.forward * years
    dividends = offer.savings - offer.forward
    return end + dividends, np.maximum(end - offer.strike, 0) / offer.ask


def decide(days, offer, share):
    """The split of a gambler who fills the bag with the years so far and keeps this share of the edge."""
    years = years_of(days[days.index < offer.day])
    years = with_edge(years, share * (years.mean() - 1))
    return best_split(*forecast(years, offer), offer.savings)


# --- reading the prices ---------------------------------------------------------------------------


def chance_above(prices):
    """The Market's chance of an end above the middle between two strikes.

    `prices` maps strikes to option prices. Buy one option and sell its neighbour: if the fund
    ends above both strikes, you get their distance for sure. So the price of the pair, divided by
    the distance, is the chance. (A year's interest is left out.)
    """
    prices = pd.Series(prices).sort_index()
    strikes = prices.index.to_numpy(dtype=float)
    return pd.Series(
        (prices.to_numpy()[:-1] - prices.to_numpy()[1:]) / np.diff(strikes),
        index=(strikes[:-1] + strikes[1:]) / 2,
    )


def long_shot(chance, odds):
    """Part 2's rule: the best stake on a bet that pays `odds` for each dollar, or nothing."""
    return max(0.0, (chance * odds - 1) / (odds - 1))


def load_bets(strike=1.0, month=1):
    bets = pd.read_csv(BETS)
    chosen = bets[(bets.wanted == strike) & (bets.month == month)]
    return chosen.drop(columns=["wanted", "month"]).reset_index(drop=True)
