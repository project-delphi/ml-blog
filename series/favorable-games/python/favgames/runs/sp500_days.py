"""Write what Part 9 reads: the daily series, the numbers of the post and the data of its lab.

    .venv-favorable-games-pipeline/bin/python -m favgames.runs.fetch_sp500   (once)
    .venv-favorable-games/bin/python -m favgames.runs.sp500_days

Writes cache/sp500-days.csv.gz, cache/sp500.json and widgets/sp500-lab.json.
"""

from __future__ import annotations

import json
from math import erf, sqrt

import numpy as np
import pandas as pd

from favgames import sp500 as S
from favgames.paths import CACHE, WIDGETS

PERIODS = {
    "1993–1999": ("1993", "1999"),
    "2000–2009": ("2000", "2009"),
    "2010–2019": ("2010", "2019"),
    "2020–2026": ("2020", "2026"),
}
# From the high of the fund to its low, both with dividends
CRASHES = {
    "2000–2002": ("2000-03-24", "2002-10-09"),
    "2007–2009": ("2007-10-09", "2009-03-09"),
    "2020": ("2020-02-19", "2020-03-23"),
    "2022": ("2022-01-03", "2022-10-12"),
}
SEED = 1961


def rounded(value, digits=6):
    if isinstance(value, dict):
        return {str(k): rounded(v, digits) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [rounded(v, digits) for v in value]
    if isinstance(value, (float, np.floating)):
        return None if not np.isfinite(value) else float(f"{value:.{digits}g}")
    if isinstance(value, np.integer):
        return int(value)
    return value


def facts(days):
    extra, bill = days.extra.to_numpy(), days.bill.to_numpy()
    fund = extra + bill
    edge, move = extra.mean(), np.sqrt(np.mean(extra**2))
    per_toss = (0.2 / (edge / move)) ** 2  # the 60% coin's edge is 0.2 of its move
    return {
        "days": len(days),
        "first": str(days.index[0].date()),
        "last": str(days.index[-1].date()),
        "fund_dollar": np.prod(1 + fund),
        "bill_dollar": np.prod(1 + bill),
        "up": np.mean(fund > 0),
        "mean_up": fund[fund > 0].mean(),
        "mean_down": fund[fund < 0].mean(),
        "worst_day": fund.min(),
        "worst_day_date": str(days.index[int(fund.argmin())].date()),
        "edge_day": edge,
        "move_day": move,
        "edge_year": edge * S.PER_YEAR,
        "move_year": move * sqrt(S.PER_YEAR),
        "edge_by_variance": edge / move**2,
        "coin": 0.5 + edge / move / 2,
        "days_per_toss": per_toss,
        "tosses_per_year": S.PER_YEAR / per_toss,
        "tosses": len(days) / per_toss,
    }


def hill(days):
    rates = np.array([S.growth(f, days) for f in S.STAKES])
    best = int(np.argmax(rates))
    past = S.STAKES > S.STAKES[best]
    return {
        "stakes": S.STAKES,
        "growth": rates,
        "best": S.STAKES[best],
        "best_growth": rates[best],
        "stocks": S.growth(1, days),
        "savings": S.growth(0, days),
        "half": S.growth(S.STAKES[best] / 2, days),
        "as_savings_again": S.STAKES[past & (rates < rates[0])][0],
        "nothing_again": S.STAKES[past & (rates < 0)][0],
    }


def other_edges(days, edges=(0.0, 0.03, 0.06, None, 0.12)):
    """What each stake would earn above the savings account if the edge were another one.

    Every day is moved by the same small amount, so that the mean becomes the new edge.
    """
    mean = days.extra.mean()
    out = {}
    for edge in edges:
        year = mean * S.PER_YEAR if edge is None else edge
        moved = days.assign(extra=days.extra - mean + year / S.PER_YEAR)
        saved = S.growth(0, moved)
        out["as it was" if edge is None else edge] = {
            "edge": year,
            "best": S.best_stake(moved),
            "growth": {
                f: S.growth(f, moved) - saved for f in (0.5, 1, 1.325, 2, 2.65, 4)
            },
        }
    return out


def redrawn(days, size, times=1_000):
    """Draw so many days out of the bag, again and again, and look for the best stake each time."""
    rng = np.random.default_rng(SEED)
    logs = np.log(np.maximum(1 + S.STAKES[::2, None] * days.extra.to_numpy(), 1e-300))
    tops = []
    for _ in range(times):
        count = np.bincount(rng.integers(0, len(days), size), minlength=len(days))
        tops.append(S.STAKES[::2][int(np.argmax(logs @ count))])
    low, middle, high = np.percentile(tops, [2.5, 50, 97.5])
    return {"low": low, "middle": middle, "high": high, "spread": np.std(tops)}


def decades(days, times=1_000):
    """The edge and the usual move of decades that are all drawn from the same bag."""
    rng = np.random.default_rng(SEED)
    x = days.extra.to_numpy()
    drawn = x[rng.integers(0, len(x), (times, 10 * S.PER_YEAR))]
    edges = drawn.mean(axis=1) * S.PER_YEAR
    moves = np.sqrt((drawn**2).mean(axis=1) * S.PER_YEAR)
    return {
        "edges": np.round(edges, 4),
        "edge_range": np.percentile(edges, [2.5, 97.5]),
        "move_range": np.percentile(moves, [2.5, 97.5]),
    }


def typical_falls(days, stakes, times=2_000):
    """The middle one of the worst falls, if every day is drawn from the bag."""
    rng = np.random.default_rng(SEED)
    logs = np.array([S.play(f, days) for f in stakes])
    falls = []
    for _ in range(times):
        drawn = logs[:, rng.integers(0, len(days), len(days))]
        falls.append([S.worst_fall(row) for row in drawn])
    return dict(zip(stakes, np.median(falls, axis=0)))


def ahead(days, best):
    """The chance that Kelly is ahead of stocks only after so many years like these."""
    lead = S.play(best, days) - S.play(1.0, days)
    mean, spread = lead.mean(), lead.std()

    def chance(years):
        n = years * S.PER_YEAR
        return 0.5 * (1 + erf(mean * sqrt(n) / spread / sqrt(2)))

    return {
        "lead_per_year": mean * S.PER_YEAR,
        "spread_per_year": spread * sqrt(S.PER_YEAR),
        "chance": {y: chance(y) for y in (1, 5, 10, 34, 50, 100)},
        "years_to_95": (1.6449 * spread / mean) ** 2 / S.PER_YEAR,
    }


def by_wildness(days):
    """Five groups of days by the wildness before them: the move and the edge that followed."""
    wild = S.wildness(days)
    group = pd.qcut(wild, 5, labels=False)
    rows = []
    for g in range(5):
        chosen = days.extra[group == g]
        rows.append(
            {
                "days": len(chosen),
                "wild_from": wild[group == g].min(),
                "wild_to": wild[group == g].max(),
                "move": np.sqrt(np.mean(chosen**2)),
                "edge_year": chosen.mean() * S.PER_YEAR,
                "edge_error": chosen.std() / sqrt(len(chosen)) * S.PER_YEAR,
            }
        )
    month = days.extra.groupby(days.index.to_period("M")).std()
    years = days.extra.rolling(5 * S.PER_YEAR).mean()
    following = years.shift(-5 * S.PER_YEAR)
    return {
        "groups": rows,
        "this_month_and_next": np.corrcoef(month[:-1], month[1:])[0, 1],
        "five_years_and_next": years.corr(following),
    }


def crashes(days, best):
    strategies = {
        "stocks": 1.0,
        "half": best / 2,
        "half_by_wildness": S.follow_wildness(days, best / 2),
        "kelly": best,
    }
    out = {}
    for name, stake in strategies.items():
        logs = pd.Series(S.play(stake, days), index=days.index)
        out[name] = {
            **{k: np.expm1(logs[a:b].iloc[1:].sum()) for k, (a, b) in CRASHES.items()},
            "growth": logs.mean() * S.PER_YEAR,
            "worst_fall": S.worst_fall(logs),
            "largest_stake": float(np.max(stake)),
        }
    return out


def with_today(days, stake):
    """The follower's growth rate if today is among the 21 days: too good to be true."""
    inverse = 1 / days.extra.rolling(S.LOOK_BACK).std()
    f = (stake * inverse / inverse.mean()).fillna(0)
    return S.play(f, days).mean() * S.PER_YEAR


def same_risk(days, stake, block=63, times=4_000):
    """Let the follower stake so much that their own money moves as far as with a fixed stake.

    Then count in how many redrawn pasts their money grows more slowly. The pasts are made of whole
    quarters (63 days), because wild days come in groups.
    """
    unit = S.follow_wildness(days, 1.0)
    average = stake * days.extra.std() / (unit * days.extra).std()
    fixed, follows = S.play(stake, days), S.play(unit * average, days)
    rng = np.random.default_rng(SEED)
    starts = rng.integers(0, len(days) - block, (times, len(days) // block))
    total = np.r_[0.0, np.cumsum(follows - fixed)]
    ahead_by = (total[starts + block] - total[starts]).sum(axis=1)
    own = unit * stake * days.extra
    return {
        "own_move_fixed": stake * days.extra.std(),
        "own_move_same_average": own.std(),
        "average_stake": average,
        "growth": follows.mean() * S.PER_YEAR,
        "worst_fall": S.worst_fall(follows),
        "slower_in": np.mean(ahead_by < 0),
        "growth_with_costs": {
            "fixed": S.play(stake, days, S.LOAN, S.TRADE).mean() * S.PER_YEAR,
            "follows": S.play(unit * average, days, S.LOAN, S.TRADE).mean()
            * S.PER_YEAR,
        },
    }


def tests(days, asked):
    """The learners, who know only the past, with the costs of loans and trades."""
    rules = {
        "savings": pd.Series(0.0, index=days.index),
        "stocks": pd.Series(1.0, index=days.index),
        "learned": asked,
        "half": asked / 2,
        "half_by_wildness": S.follow_so_far(days, asked / 2),
    }
    out = {}
    for start in ("1998", "2000", "2003", "2008"):
        rest = days[start:]
        out[start] = {}
        for name, stake in rules.items():
            logs = S.play(stake[start:], rest, S.LOAN, S.TRADE)
            out[start][name] = {
                "dollar": np.exp(logs.sum()),
                "worst_fall": S.worst_fall(logs),
                "first_stake": stake[start:].iloc[0],
                "mean_stake": stake[start:].mean(),
                "largest_stake": stake[start:].max(),
            }
    return out


def gambler_of_2000(days):
    stake = S.best_stake(days[:"1999"])
    logs = pd.Series(S.play(stake, days["2000":]), index=days["2000":].index)
    money = np.exp(logs.cumsum())
    return {
        "stake": stake,
        "growth_before": S.growth(stake, days[:"1999"]),
        "dollar_before": np.exp(S.play(stake, days[:"1999"]).sum()),
        "end_of_2000": money[:"2000"].iloc[-1],
        "october_2002": money[:"2002-10-09"].iloc[-1],
        "today": money.iloc[-1],
        "stocks_october_2002": np.exp(S.play(1.0, days["2000":"2002-10-09"]).sum()),
    }


def main():
    days = S.from_prices()
    S.DAYS.parent.mkdir(exist_ok=True)
    days.round(7).to_csv(
        S.DAYS, date_format="%Y-%m-%d", compression={"method": "gzip", "mtime": 0}
    )
    days = S.load()
    top = hill(days)
    best = float(top["best"])
    asked = S.learned(days)
    starts = S.month_starts(days.index)
    result = {
        "facts": facts(days),
        "hill": top,
        "periods": {
            name: {
                **{
                    k: facts(days[a:b])[k]
                    for k in ("edge_year", "move_year", "fund_dollar", "bill_dollar")
                },
                "best": S.best_stake(days[a:b]),
            }
            for name, (a, b) in PERIODS.items()
        },
        "gambler_of_2000": gambler_of_2000(days),
        "other_edges": other_edges(days),
        "redrawn": redrawn(days, len(days)),
        "redrawn_ten_years": redrawn(days, 10 * S.PER_YEAR),
        "decades": decades(days),
        "typical_worst_fall": typical_falls(days, (1.0, best / 2, best)),
        "ahead": ahead(days, best),
        "by_wildness": by_wildness(days),
        "crashes": crashes(days, best),
        "with_today": with_today(days, best / 2),
        "same_risk": same_risk(days, best / 2),
        "tests": tests(days, asked),
        "learned": {
            "date": [str(d.date()) for d in days.index[starts]],
            "stake": asked.iloc[starts].tolist(),
        },
        "with_costs": {
            f: S.play(f, days, S.LOAN, S.TRADE).mean() * S.PER_YEAR
            for f in (1, 1.325, 2, 2.4, 2.65)
        },
    }
    (CACHE / "sp500.json").write_text(json.dumps(rounded(result), indent=1) + "\n")
    years = days.index.year
    lab = {
        "extra": np.round(days.extra.to_numpy() * 1e5).astype(int).tolist(),
        "bill": np.round(days.bill.to_numpy() * 1e7).astype(int).tolist(),
        "first_year": int(years[0]),
        "year_starts": [
            int(np.argmax(years == y)) for y in range(years[0], years[-1] + 1)
        ],
        "stakes": np.round(np.arange(0, 7.01, 0.05), 2).tolist(),
    }
    path = WIDGETS / "sp500-lab.json"
    path.write_text(json.dumps(lab, separators=(",", ":")) + "\n")
    print(json.dumps(rounded(result["facts"], 5), indent=1))
    print("best", best, "lab", path.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
