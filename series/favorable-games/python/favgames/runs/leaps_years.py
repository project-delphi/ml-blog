"""Every number of Part 10: the one-year options, the bag of years, and the test.

    .venv-favorable-games-pipeline/bin/python -m favgames.runs.leaps_years

Reads the option prices (data/options/, not committed), the fund's prices (data/yahoo/, not
committed) and Part 9's days. Writes cache/leaps-bets.csv (one row for each bet), cache/leaps.json
(what the post quotes) and widgets/leaps-lab.json.
"""

import json
from types import SimpleNamespace

import duckdb
import numpy as np
import pandas as pd

from favgames import leaps as L
from favgames import sp500 as S
from favgames.paths import CACHE, DATA, WIDGETS
from favgames.runs.fetch_options import FILE
from favgames.runs.sp500_days import rounded

EDGES = (0.0, 0.01, 0.02, 0.03, 0.04, "half", 0.05, 0.06, 0.08, "past", 0.12)
SHARES = np.round(np.arange(0, 1.0001, 0.01), 2)


def quotes_on(dates, shortest=250, longest=400):
    """All options of these days that end in about a year, if somebody buys and somebody sells."""
    frame = (
        duckdb.connect()
        .execute(
            f"""SELECT CAST(date AS DATE) AS day, CAST(expiration AS DATE) AS expiration,
                       type, strike, bid, ask
                FROM '{FILE}'
                WHERE CAST(date AS DATE) IN (SELECT unnest(?::DATE[])) AND bid > 0 AND ask > bid
                  AND date_diff('day', CAST(date AS DATE), CAST(expiration AS DATE))
                      BETWEEN {shortest} AND {longest}""",
            [[d.date() for d in dates]],
        )
        .df()
    )
    frame["day"] = pd.to_datetime(frame.day)
    frame["expiration"] = pd.to_datetime(frame.expiration)
    return frame


def offer_on(day, quotes, option, spot, yearly):
    """What a gambler sees on the day: the option's price, interest, and the dividends to come."""
    put = quotes[
        (quotes.type == "put")
        & (quotes.expiration == option.expiration)
        & (quotes.strike == option.strike)
    ].iloc[0]
    years = (option.expiration - day).days / 365
    savings = (1 + yearly) ** years
    middle = (option.bid + option.ask) / 2
    forward = option.strike + (middle - (put.bid + put.ask) / 2) * savings
    return SimpleNamespace(
        day=day,
        strike=option.strike / spot,
        ask=option.ask / spot,
        forward=forward / spot,
        savings=savings,
    )


def make_bets(days, close, yearly):
    """One row for each start, strike and year, and the offers at the money."""
    rows, offers = [], {}
    for month in L.QUARTERS:
        starts = L.first_days(days.index, month)
        all_quotes = quotes_on(starts[:-1])
        for day, following in zip(starts[:-1], starts[1:]):
            quotes = all_quotes[all_quotes.day == day]
            spot = float(close[day])
            year = days[(days.index > day) & (days.index <= following)]
            savings = float((1 + year.bill).prod())
            stocks = float((1 + year.bill + year.extra).prod())
            for wanted in L.STRIKES:
                option = L.choose(
                    quotes, spot, following - pd.Timedelta(days=1), wanted
                )
                end, pays = L.settle(option, close)
                after = float((1 + year.bill[year.index > end]).prod())
                rows.append(
                    {
                        "month": month,
                        "wanted": wanted,
                        "year": day.year,
                        "day": str(day.date()),
                        "end": str(end.date()),
                        "strike": option.strike / spot,
                        "cost": option.ask / spot,
                        "option": pays / option.ask * after,
                        "stocks": stocks,
                        "savings": savings,
                    }
                )
                if wanted == 1.0:
                    offers[month, day.year] = offer_on(
                        day,
                        quotes,
                        option,
                        spot,
                        float(yearly[yearly.index <= day].iloc[-1]),
                    )
                    offers[month, day.year].dollars = {
                        "spot": spot,
                        "strike": option.strike,
                        "ask": option.ask,
                        "final": float(close[end]),
                        "pays": pays,
                    }
    return pd.DataFrame(rows), offers


def hindsight(bets):
    """The hill of one game: every share in the options, the rest in the savings account."""
    option, savings = bets.option.to_numpy(), bets.savings.to_numpy()
    rates = np.array([L.growth(0, f, 1, option, savings) for f in SHARES])
    best = int(np.argmax(rates))
    behind = (SHARES > SHARES[best]) & (rates < rates[0])
    splits = L.best_split(bets.stocks.to_numpy(), option, savings)
    return {
        "years": len(bets),
        "mean": option.mean(),
        "worthless": int((option == 0).sum()),
        "lost_money": int((option < 1).sum()),
        "best": SHARES[best],
        "growth": rates,
        "as_savings_again": SHARES[behind][0],
        "dollar": {
            f"{f:.0%}": np.prod((1 - f) * savings + f * option)
            for f in (0.1, 0.2, 0.3, 0.5, 0.7, 0.9, SHARES[best])
        },
        "stocks": bets.stocks.prod(),
        "stocks_growth": np.log(bets.stocks).mean(),
        "savings": savings.prod(),
        "best_split": splits,
        "edge_by_move": (option - savings).mean() / option.std(),
    }


def beliefs(years):
    """The best split for every edge, if an option that costs $8 is the only one for sale."""
    past = years.mean() - 1
    rows = []
    for name in EDGES:
        edge = {"half": past / 2, "past": past}.get(name, name)
        stocks = L.with_edge(years, edge)
        options = np.maximum(stocks - 1, 0) / L.PRICE
        split = L.best_split(stocks, options, 1.0)
        alone = L.best_split(stocks, options, 1.0, no_stocks=True)
        loan = L.best_loan(stocks, 1.0)
        rows.append(
            {
                "name": str(name),
                "edge": edge,
                "option_mean": options.mean(),
                "worthless": np.mean(options == 0),
                "split": split,
                "growth": L.growth(*split, stocks, options, 1.0),
                "growth_stocks_only": L.growth(1, 0, stocks, options, 1.0),
                "options_alone": alone[1],
                "growth_options_alone": L.growth(*alone, stocks, options, 1.0),
                "loan": loan,
                "growth_loan": np.mean(np.log(1 + loan * (stocks - 1))),
            }
        )
    return {
        "years": len(years),
        "edge": past,
        "usual_move": years.std(),
        "worst": years.min() - 1,
        "best": years.max() - 1,
        "worst_without_edge": L.with_edge(years, 0).min() - 1,
        "best_without_edge": L.with_edge(years, 0).max() - 1,
        "beliefs": rows,
    }


def play_the_test(days, bets, offers):
    """Believer and doubter decide every year with the days so far. The others never think."""
    out = {}
    for month in L.QUARTERS:
        game = bets[(bets.month == month) & (bets.wanted == 1.0)].reset_index(drop=True)
        rules = {
            "saver": [(0.0, 0.0)] * len(game),
            "holder": [(1.0, 0.0)] * len(game),
            "all in": [(0.0, 1.0)] * len(game),
            "believer": [L.decide(days, offers[month, y], 1.0) for y in game.year],
            "doubter": [L.decide(days, offers[month, y], 0.5) for y in game.year],
        }
        out[month] = {}
        for name, splits in rules.items():
            split = np.array(splits)
            factor = (
                (1 - split.sum(axis=1)) * game.savings
                + split[:, 0] * game.stocks
                + split[:, 1] * game.option
            )
            path = np.r_[1.0, np.cumprod(factor)]
            out[month][name] = {
                "dollar": path[-1],
                "worst_year": 1 - factor.min(),
                "worst_fall": 1 - (path / np.maximum.accumulate(path)).min(),
                "splits": splits,
                "path": path,
            }
    return out


def paid_out(days, close):
    """Dividends and interest a year: in the 18 years of the options, and in all years of the bag.

    The dividends are what stocks with their dividends made, divided by the price alone.
    """
    out = {}
    starts = L.first_days(days.index, 1)
    everything = [close.index[close.index < days.index[0]][-1], days.index[-1]]
    for name, cuts in (("options", starts), ("bag", everything)):
        part = days[(days.index > cuts[0]) & (days.index <= cuts[-1])]
        count = len(part) / S.PER_YEAR
        stocks, savings = (1 + part.bill + part.extra).prod(), (1 + part.bill).prod()
        price = close[cuts[-1]] / close[cuts[0]]
        out[name] = {
            "dividends": (stocks / price) ** (1 / count) - 1,
            "interest": savings ** (1 / count) - 1,
        }
    return out


def years_of_single_days(days, times=200_000, seed=10):
    """A year made of 252 days that are drawn one by one, as Part 9 does it."""
    rng = np.random.default_rng(seed)
    factor = ((1 + days.bill + days.extra) / (1 + days.bill)).to_numpy()
    years = np.concatenate(
        [
            rng.choice(factor, (5_000, S.PER_YEAR)).prod(axis=1)
            for _ in range(times // 5_000)
        ]
    )
    past = L.years_of(days).mean() - 1
    out = {
        "usual_move": years.std(),
        "option": float(np.maximum(L.with_edge(years, 0) - 1, 0).mean()),
    }
    for name, edge in (("half", past / 2), ("0.03", 0.03)):
        stocks = L.with_edge(years, edge)
        out[name] = L.best_split(stocks, np.maximum(stocks - 1, 0) / L.PRICE, 1.0)
    return out


def believer_from_2000(days, three, yearly, price=0.10):
    """Nobody sells us the option prices of 2000 to 2002. Say that each option cost $10 of $100."""
    splits, edges, dollar = [], [], 1.0
    for year, row in three["years"].items():
        day = days.index[days.index.year == year][0]
        savings = 1 + float(yearly[yearly.index <= day].iloc[-1])
        offer = SimpleNamespace(
            day=day,
            strike=1.0,
            ask=price,
            savings=savings,
            forward=savings - row["dividends"],
        )
        in_stocks, in_options = L.decide(days, offer, 1.0)
        splits.append((in_stocks, in_options))
        edges.append(L.years_of(days[days.index < day]).mean() - 1)
        # the option ended at nothing, so only stocks and savings are left
        dollar *= (1 - in_stocks - in_options) * row["savings"] + in_stocks * row[
            "stocks"
        ]
    return {"price": price, "splits": splits, "edges": edges, "dollar": dollar}


def slips_again(bets, times=200_000, seed=10):
    """Draw 18 slips from the 18 slips, again and again: which stake is the best one each time?"""
    rng = np.random.default_rng(seed)
    option, savings = bets.option.to_numpy(), bets.savings.to_numpy()
    with np.errstate(divide="ignore"):
        logs = np.log(np.outer(1 - SHARES, savings) + np.outer(SHARES, option))
    broke = np.isneginf(logs)  # a stake of 100% meets an option that ends at nothing
    logs = np.where(broke, 0, logs)
    best, n = [], len(bets)
    for _ in range(times // 5_000):
        drawn = rng.multinomial(
            n, np.full(n, 1 / n), size=5_000
        ).T  # how often each slip came
        rates = np.where(broke.astype(int) @ drawn > 0, -np.inf, logs @ drawn)
        best.append(SHARES[rates.argmax(axis=0)])
    return np.quantile(np.concatenate(best), [0.025, 0.5, 0.975])


def three_bad_years(days, close, january):
    """2000, 2001 and 2002: the fund ended every year below its start."""
    rows = {}
    for year in (2000, 2001, 2002):
        inside = close[close.index.year == year]
        start, following = (
            days.index[days.index.year == y][0] for y in (year, year + 1)
        )
        part = days[(days.index > start) & (days.index <= following)]
        rows[year] = {
            "fund_price": inside.iloc[-1] / inside.iloc[0] - 1,
            "stocks": (1 + part.bill + part.extra).prod(),
            "savings": (1 + part.bill).prod(),
        }
        price = close[following] / close[start]
        rows[year]["dividends"] = rows[year]["stocks"] / price - 1
    frame = pd.DataFrame(rows).T
    # three more slips for the bag of the 18 Januaries: every option ended at nothing
    option = np.r_[january.option, np.zeros(3)]
    savings = np.r_[january.savings, frame.savings]
    rates = [L.growth(0, f, 1, option, savings) for f in SHARES]
    return {
        "years": rows,
        "best_with_them": SHARES[int(np.argmax(rates))],
        "stocks_only": frame.stocks.prod(),
        "80/20": (0.8 * frame.stocks).prod(),
        "savings": frame.savings.prod(),
    }


def lever(close):
    """By how much the one-year option at the money moves if the fund moves by 1% in a day."""
    frame = (
        duckdb.connect()
        .execute(
            f"""SELECT CAST(date AS DATE) AS day, contract_id, strike, (bid + ask) / 2 AS middle,
                       (ask - bid) / (bid + ask) * 2 AS gap,
                       date_diff('day', CAST(date AS DATE), CAST(expiration AS DATE)) AS left_days
                FROM '{FILE}'
                WHERE type = 'call' AND bid > 0 AND ask > bid
                  AND date_diff('day', CAST(date AS DATE), CAST(expiration AS DATE)) BETWEEN 330 AND 400"""
        )
        .df()
    )
    frame["day"] = pd.to_datetime(frame.day)
    frame["spot"] = close.reindex(frame.day).to_numpy()
    frame = frame.sort_values(["contract_id", "day"])
    later = frame.groupby("contract_id").shift(-1)
    one_day = (later.day - frame.day).dt.days.between(1, 4)
    near = (
        ((frame.strike / frame.spot - 1).abs() < 0.01)
        & (frame.gap < 0.04)
        & (later.gap < 0.04)
    )
    chosen = frame[one_day & near].assign(
        option=later.middle / frame.middle - 1, fund=later.spot / frame.spot - 1
    )
    chosen = chosen.dropna().groupby("day")[["option", "fund"]].mean()
    moved = chosen[chosen.fund.abs() > 0.005]
    return {
        "days": len(chosen),
        "slope": (chosen.option * chosen.fund).sum() / (chosen.fund**2).sum(),
        "middle_ratio": (moved.option / moved.fund).median(),
    }


def prices_of_2013(offers):
    """One day's prices, strike by strike, and the chances that the Market read into them."""
    day = offers[1, 2013].day
    quotes = quotes_on([day])
    end = pd.Timestamp("2013-12-31")
    calls = quotes[(quotes.type == "call") & (quotes.expiration == end)].set_index(
        "strike"
    )
    middle = ((calls.bid + calls.ask) / 2).sort_index()
    wide = middle[[float(k) for k in range(110, 190, 10)]]
    narrow = middle[[float(k) for k in range(110, 190, 5)]]
    return {
        "prices": {str(int(k)): v for k, v in narrow.items()},
        "above": {str(k): v for k, v in L.chance_above(wide).items()},
        "above_narrow": {str(k): v for k, v in L.chance_above(narrow).items()},
        "final": offers[1, 2013].dollars["final"],
        "spot": offers[1, 2013].dollars["spot"],
    }


def main():
    days = S.load()
    fund = pd.read_csv(DATA / "yahoo/SPY.csv", parse_dates=["date"]).set_index("date")
    close = fund.close
    yearly = (
        pd.read_csv(DATA / "treasury-3m.csv", parse_dates=["date"])
        .set_index("date")
        .percent_per_year
        / 100
    )
    bets, offers = make_bets(days, close, yearly)
    bets.round(6).to_csv(L.BETS, index=False)
    bets = pd.read_csv(L.BETS)
    january = L.load_bets()
    years = L.years_of(days)
    times = L.times_for_price(years, 1.0, L.PRICE)
    three = three_bad_years(days, close, january)
    result = {
        "january": hindsight(january),
        "games": {
            f"{month} {strike}": hindsight(L.load_bets(strike, month))
            for month in L.QUARTERS
            for strike in L.STRIKES
        },
        "dollars": {str(y): offers[1, y].dollars for y in range(L.FIRST, L.LAST + 1)},
        "offers": {
            str(y): {
                k: getattr(offers[1, y], k)
                for k in ("strike", "ask", "forward", "savings")
            }
            for y in range(L.FIRST, L.LAST + 1)
        },
        "mean_cost": january.cost.mean(),
        "paid_out": paid_out(days, close),
        "bag": beliefs(years),
        "wilder_bag": {"times": times, **beliefs(L.wilder(years, times))},
        "test": play_the_test(days, bets, offers),
        "past_edge": {
            str(y): L.years_of(days[days.index < offers[1, y].day]).mean() - 1
            for y in range(L.FIRST, L.LAST + 1)
        },
        "edge_since_2008": days["2008":].extra.mean() * S.PER_YEAR,
        "three_bad_years": three,
        "from_2000": {
            str(price): believer_from_2000(days, three, yearly, price)
            for price in (0.08, 0.10, 0.12)
        },
        "single_days": years_of_single_days(days),
        "slips_again": slips_again(january),
        "lever": lever(close),
        "prices_of_2013": prices_of_2013(offers),
    }
    (CACHE / "leaps.json").write_text(json.dumps(rounded(result), indent=1) + "\n")
    lab = {
        "first": L.FIRST,
        "months": list(L.QUARTERS),
        "strikes": list(L.STRIKES),
        "games": {
            f"{month}-{round(100 * strike)}": [
                [round(v, 4) for v in row]
                for row in L.load_bets(strike, month)[["option", "stocks", "savings"]]
                .to_numpy()
                .tolist()
            ]
            for month in L.QUARTERS
            for strike in L.STRIKES
        },
    }
    path = WIDGETS / "leaps-lab.json"
    path.write_text(json.dumps(lab, separators=(",", ":")) + "\n")
    print("lab", path.stat().st_size, "bytes; bets", len(bets))


if __name__ == "__main__":
    main()
