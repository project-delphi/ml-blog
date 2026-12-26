"""Real betting odds for the companion posts: horse racing, tennis and golf.

    uv run --no-project --with pandas --with openpyxl --with lxml --with html5lib --with beautifulsoup4 \
        python series/favorable-games/python/favgames/runs/betting_tables.py

Reads three downloads that are NOT committed (data/betting/, see its README in the post that
uses them) and writes three small files of counts and averages that are:

    cache/betting-hk.json       Hong Kong Jockey Club races, win and place pools
    cache/betting-tennis.json   ATP matches with the odds of several bookmakers
    cache/betting-golf.json     the four majors, odds on the whole field

The script needs only numpy and pandas, so it does not import the rest of favgames.
"""

from __future__ import annotations

import io
import json
from pathlib import Path

import numpy as np
import pandas as pd

SERIES = Path(__file__).resolve().parents[3]
RAW = SERIES / "data" / "betting"
CACHE = SERIES / "cache"

HK_FROM, HK_TO = "2008-01-01", "2018-06-27"
TENNIS_YEARS = range(2019, 2026)
GOLF_YEARS = range(2015, 2026)
MAJORS = {
    "mast": "Masters",
    "pga": "PGA Championship",
    "us": "U.S. Open",
    "brit": "Open Championship",
}


# --- small tools ----------------------------------------------------------------------


def rounded(x, digits=5):
    """Plain Python numbers, rounded, so that the JSON is short and stable."""
    if isinstance(x, dict):
        return {k: rounded(v, digits) for k, v in x.items()}
    if isinstance(x, list | tuple):
        return [rounded(v, digits) for v in x]
    if isinstance(x, np.ndarray):
        return rounded(x.tolist(), digits)
    if isinstance(x, bool | np.bool_):
        return bool(x)
    if isinstance(x, int | np.integer):
        return int(x)
    if isinstance(x, float | np.floating):
        return round(float(x), digits)
    return x


def bisect(fun, lo, hi, steps=200):
    """A root of an increasing or decreasing function between lo and hi."""
    flo = fun(lo)
    for _ in range(steps):
        mid = (lo + hi) / 2
        if (fun(mid) > 0) == (flo > 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def proportional(odds):
    """Divide every 1/odds by their sum."""
    raw = 1 / np.asarray(odds, float)
    return raw / raw.sum()


def power(odds):
    """Raise every 1/odds to the same power k, chosen so that they add up to 1."""
    raw = 1 / np.asarray(odds, float)
    if abs(raw.sum() - 1) < 1e-12:
        return raw
    k = bisect(lambda k: (raw**k).sum() - 1, 0.2, 5.0)
    return raw**k


def shin(odds):
    """Shin's method: a share z of the money comes from people who know the winner."""
    raw = 1 / np.asarray(odds, float)
    book = raw.sum()
    if book <= 1 + 1e-12:
        return raw / book

    def chances(z):
        return (np.sqrt(z * z + 4 * (1 - z) * raw * raw / book) - z) / (2 * (1 - z))

    z = bisect(lambda z: chances(z).sum() - 1, 0.0, 0.5)
    return chances(z)


def best_split(chances, odds):
    """Kelly with a reserve: the stakes that grow the fastest, and the share kept."""
    chances, odds = np.asarray(chances, float), np.asarray(odds, float)
    order = np.argsort(-chances * odds)
    reserve, sum_p, sum_r = 1.0, 0.0, 0.0
    for i in order:
        if chances[i] * odds[i] <= reserve or sum_r + 1 / odds[i] >= 1:
            break
        sum_p += chances[i]
        sum_r += 1 / odds[i]
        reserve = (1 - sum_p) / (1 - sum_r)
    stakes = np.maximum(chances - reserve / odds, 0.0)
    return stakes, 1 - stakes.sum()


def harville_place(chances, places=3):
    """The chance of each runner to finish in the first three, by Harville's rule.

    The rule: once a horse has won, the others share the next place in proportion to their
    chances of winning.
    """
    p = np.asarray(chances, float)
    n = len(p)
    out = p.copy()
    for i in range(n):
        second = p[i] * p / (1 - p[i])
        second[i] = 0.0
        out += second
        if places == 3:
            for j in range(n):
                if j == i:
                    continue
                third = second[j] * p / (1 - p[i] - p[j])
                third[i] = third[j] = 0.0
                out += third
    return out


def bands(frame, column, edges, value, won, stake=None):
    """Runners sorted into bands of a column: how many, what the odds said, how many won."""
    rows = []
    cut = pd.cut(frame[column], edges, right=False)
    for band, part in frame.groupby(cut, observed=True):
        row = {
            "from": band.left,
            "to": band.right,
            "runners": len(part),
            "said": part[value].mean(),
            "won": part[won].mean(),
        }
        if stake is not None:
            row["back_per_dollar"] = (part[won] * part[stake]).mean()
        rows.append(row)
    return rows


# --- Hong Kong ------------------------------------------------------------------------


def hong_kong():
    runs = pd.read_csv(RAW / "hk" / "performances.csv.gz", low_memory=False)
    runs = runs[runs.race_country == "HK"].copy()
    runs["day"] = runs.race_date.str[:10]
    runs["odds"] = pd.to_numeric(runs.winning_odds, errors="coerce")
    runs["place"] = pd.to_numeric(runs.final_placing, errors="coerce")
    runs["number"] = pd.to_numeric(runs.horse_no, errors="coerce")
    runs = runs[(runs.day >= HK_FROM) & (runs.day <= HK_TO) & (runs.odds > 1)]
    runs["race"] = runs.day + "#" + runs.race_no.astype(int).astype(str)

    by_race = runs.groupby("race")
    races = by_race.agg(
        runners=("odds", "size"),
        book=("odds", lambda o: (1 / o).sum()),
        winners=("place", lambda x: int((x == 1).sum())),
    )
    whole = races[
        (races.winners == 1) & (races.runners >= 5) & races.book.between(1.19, 1.27)
    ]
    runs = runs[runs.race.isin(whole.index)].copy()
    runs["book"] = runs.race.map(whole.book)
    runs["raw"] = 1 / runs.odds
    runs["market"] = runs.raw / runs.book
    runs["won"] = (runs.place == 1).astype(float)
    runs["rank"] = runs.groupby("race").odds.rank(method="first")

    out = {
        "source": "github.com/eprochasson/horserace_data (scraped from the Hong Kong Jockey Club)",
        "from": runs.day.min(),
        "to": runs.day.max(),
        "races_found": len(races),
        "races": len(whole),
        "runners": len(runs),
        "runners_per_race": whole.runners.mean(),
        "book_median": whole.book.median(),
        "book_low": whole.book.quantile(0.05),
        "book_high": whole.book.quantile(0.95),
        "back_per_dollar_every_horse": 1 / whole.book.mean(),
        "back_per_dollar_one_each": (runs.won * runs.odds).mean(),
        "favourite_wins": runs[runs["rank"] == 1].won.mean(),
        "favourite_market": runs[runs["rank"] == 1].market.mean(),
        "favourite_odds_median": runs[runs["rank"] == 1].odds.median(),
        "favourite_back_per_dollar": (
            runs[runs["rank"] == 1].won * runs[runs["rank"] == 1].odds
        ).mean(),
        "by_rank": [
            {
                "rank": int(r),
                "wins": part.won.mean(),
                "market": part.market.mean(),
                "odds_median": part.odds.median(),
                "back_per_dollar": (part.won * part.odds).mean(),
                "runners": len(part),
            }
            for r, part in runs[runs["rank"] <= 14].groupby("rank")
        ],
        "by_chance": bands(
            runs,
            "market",
            [0, 0.01, 0.02, 0.04, 0.07, 0.10, 0.15, 0.20, 0.30, 0.45, 1.0],
            "market",
            "won",
            "odds",
        ),
    }

    # How well does each way of removing the cut predict the winner? Mean log of the chance
    # given to the horse that won (larger is better).
    scores = {"proportional": [], "power": [], "shin": []}
    longshot = {"proportional": [], "power": [], "shin": []}
    sample = whole.index[:: max(1, len(whole) // 4000)]
    for _race, part in runs[runs.race.isin(sample)].groupby("race"):
        o, w = part.odds.to_numpy(), part.won.to_numpy() == 1
        for name, way in (
            ("proportional", proportional),
            ("power", power),
            ("shin", shin),
        ):
            q = way(o)
            scores[name].append(np.log(q[w][0]))
            longshot[name].append((q[o >= 50].sum(), w[o >= 50].sum()))
    out["devig"] = {
        name: {
            "races": len(v),
            "mean_log_chance": float(np.mean(v)),
            "longshots_said": float(np.sum([a for a, _ in longshot[name]])),
            "longshots_won": int(np.sum([b for _, b in longshot[name]])),
        }
        for name, v in scores.items()
    }

    # Can a bettor who knows the long-run bias beat the cut? The model has one number k: your
    # chance for a horse is its market chance to the power k, scaled so that a race adds up to 1.
    # Fit k on the first half of the races, bet the second half with the reserve rule.
    first = runs[runs.day < "2013-07-01"]
    second = runs[runs.day >= "2013-07-01"]

    def mean_log(frame, k):
        q = frame.market**k
        q = q / q.groupby(frame.race).transform("sum")
        return float(np.log(q[frame.won == 1]).mean())

    grid = np.round(np.arange(0.90, 1.2001, 0.01), 2)
    k = float(grid[int(np.argmax([mean_log(first, k) for k in grid]))])
    bets = races_bet = 0
    log_growth = []
    best_edge = []
    for _race, part in second.groupby("race"):
        o = part.odds.to_numpy()
        mine = part.market.to_numpy() ** k
        mine = mine / mine.sum()
        stakes, reserve = best_split(mine, o)
        best_edge.append((mine * o).max())
        if stakes.sum() > 0:
            races_bet += 1
            bets += int((stakes > 0).sum())
        win = part.won.to_numpy() == 1
        log_growth.append(np.log(reserve + (stakes * o)[win].sum()))
    out["bias_bettor"] = {
        "power": k,
        "fitted_on_races": first.race.nunique(),
        "tested_on_races": second.race.nunique(),
        "mean_log_chance_market": mean_log(second, 1.0),
        "mean_log_chance_model": mean_log(second, k),
        "races_with_a_bet": races_bet,
        "bets": bets,
        "largest_chance_times_odds": float(np.max(best_edge)),
        "median_best_chance_times_odds": float(np.median(best_edge)),
        "mean_log_growth": float(np.mean(log_growth)),
    }

    # The place pool, from the odds captured just before each race (2016 to 2018).
    live = pd.read_csv(RAW / "hk" / "live_odds.csv.gz")
    live = live[live.race_country == "HK"].sort_values("capture_time")
    last = live.groupby(["race_date", "race_no"]).tail(1)
    rows = []
    for rec in last.itertuples():
        board = json.loads(rec.data)
        race = f"{rec.race_date[:10]}#{int(rec.race_no)}"
        for number, win in board.get("win", {}).items():
            pla = board.get("pla", {}).get(number)
            try:
                rows.append((race, int(number), float(win), float(pla)))
            except (TypeError, ValueError):
                continue
    board = pd.DataFrame(rows, columns=["race", "number", "live_win", "live_place"])
    board = board[(board.live_win > 1) & (board.live_place > 1)]
    both = runs.merge(board, on=["race", "number"])
    full = both.groupby("race").filter(
        lambda g: (
            len(g) == whole.runners[g.name]
            and len(g) >= 7
            and (g.place <= 3).sum() == 3
        )
    )
    full = full.sort_values(["race", "number"]).copy()
    full["placed"] = (full.place <= 3).astype(float)
    per = full.groupby("race")
    place_book = per.live_place.apply(lambda o: (1 / o).sum())
    win_book = per.live_win.apply(lambda o: (1 / o).sum())
    full["harville"] = np.concatenate(
        [harville_place(proportional(g.live_win.to_numpy())) for _, g in per]
    )
    full["place_market"] = 3 * (1 / full.live_place) / full.race.map(place_book)
    out["place"] = {
        "from": full.day.min(),
        "to": full.day.max(),
        "races": int(per.ngroups),
        "runners": len(full),
        "win_book_median": win_book.median(),
        "place_book_median": place_book.median(),
        "win_back_per_dollar_one_each": (full.won * full.live_win).mean(),
        "place_back_per_dollar_one_each": (full.placed * full.live_place).mean(),
        "final_against_live_median_ratio": (full.odds / full.live_win).median(),
        "by_harville": bands(
            full,
            "harville",
            [0, 0.05, 0.10, 0.20, 0.30, 0.45, 0.60, 0.80, 1.01],
            "harville",
            "placed",
            "live_place",
        ),
        "favourite_placed": full[full["rank"] == 1].placed.mean(),
        "favourite_harville": full[full["rank"] == 1].harville.mean(),
        "favourite_place_market": full[full["rank"] == 1].place_market.mean(),
    }

    # A few whole races to show in the posts: the smallest fields of the last season on file.
    last_season = full[full.day >= "2017-09-01"]
    sizes = last_season.groupby("race").size().sort_values(kind="stable")
    examples = []
    for race in list(sizes.index[:3]) + list(sizes.index[-1:]):
        g = last_season[last_season.race == race].sort_values("number")
        examples.append(
            {
                "day": race.split("#")[0],
                "race_no": int(race.split("#")[1]),
                "horses": [
                    {
                        "number": int(r.number),
                        "name": str(r.horse_name).title(),
                        "win_odds": float(r.odds),
                        "live_win": float(r.live_win),
                        "live_place": float(r.live_place),
                        "placing": int(r.place),
                    }
                    for r in g.itertuples()
                ],
            }
        )
    out["examples"] = examples
    return out


# --- tennis ---------------------------------------------------------------------------


def tennis():
    frames = []
    for year in TENNIS_YEARS:
        frame = pd.read_excel(RAW / "tennis" / f"{year}.xlsx")
        frame["year"] = year
        frames.append(frame)
    games = pd.concat(frames, ignore_index=True)
    found = len(games)
    cols = ["PSW", "PSL", "B365W", "B365L", "MaxW", "MaxL", "AvgW", "AvgL"]
    for c in cols:
        games[c] = pd.to_numeric(games[c], errors="coerce")
    games = games[
        (games.Comment == "Completed")
        & games[cols].notna().all(axis=1)
        & (games[cols] > 1).all(axis=1)
    ]
    games = games[(games.MaxW >= games.PSW) & (games.MaxL >= games.PSL)].reset_index(
        drop=True
    )

    def book(a, b):
        return 1 / games[a] + 1 / games[b]

    games["ps_book"] = book("PSW", "PSL")
    games["b365_book"] = book("B365W", "B365L")
    games["avg_book"] = book("AvgW", "AvgL")
    games["max_book"] = book("MaxW", "MaxL")
    games["TwoW"] = games[["PSW", "B365W"]].max(
        axis=1
    )  # the better of two named bookmakers
    games["TwoL"] = games[["PSL", "B365L"]].max(axis=1)
    games["two_book"] = book("TwoW", "TwoL")
    games["p_win"] = (
        1 / games.PSW
    ) / games.ps_book  # the sharp book's chance for the winner

    out = {
        "source": "tennis-data.co.uk, ATP men's tour",
        "years": [TENNIS_YEARS[0], TENNIS_YEARS[-1]],
        "matches_found": found,
        "matches": len(games),
        "book_median": {
            "pinnacle": games.ps_book.median(),
            "bet365": games.b365_book.median(),
            "average": games.avg_book.median(),
            "best": games.max_book.median(),
        },
        "best_book_under_one": float((games.max_book < 1).mean()),
        "two_book_median": games.two_book.median(),
        "two_book_under_one": float((games.two_book < 1).mean()),
        "two_book_under_one_matches": int((games.two_book < 1).sum()),
        "two_book_smallest": games.two_book.min(),
        "bet365_better_on_a_side": float(
            ((games.B365W > games.PSW) | (games.B365L > games.PSL)).mean()
        ),
        "best_book_under_one_matches": int((games.max_book < 1).sum()),
        "best_book_smallest": games.max_book.min(),
    }

    # Is the sharp book's chance a good chance? Both players of every match, in bands.
    sides = pd.concat(
        [
            pd.DataFrame(
                {
                    "chance": games.p_win,
                    "won": 1.0,
                    "ps": games.PSW,
                    "b365": games.B365W,
                    "best": games.MaxW,
                    "power": np.nan,
                }
            ),
            pd.DataFrame(
                {
                    "chance": 1 - games.p_win,
                    "won": 0.0,
                    "ps": games.PSL,
                    "b365": games.B365L,
                    "best": games.MaxL,
                    "power": np.nan,
                }
            ),
        ],
        ignore_index=True,
    )
    edges = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    out["by_chance"] = bands(sides, "chance", edges, "chance", "won", "ps")
    for row, b365, best in zip(
        out["by_chance"],
        bands(sides, "chance", edges, "chance", "won", "b365"),
        bands(sides, "chance", edges, "chance", "won", "best"),
        strict=True,
    ):
        row["bet365_back_per_dollar"] = b365["back_per_dollar"]
        row["best_back_per_dollar"] = best["back_per_dollar"]
    out["back_per_dollar_one_each"] = {
        "pinnacle": (sides.won * sides.ps).mean(),
        "bet365": (sides.won * sides.b365).mean(),
        "best": (sides.won * sides.best).mean(),
    }

    # Three ways to remove the cut, scored on who won.
    devig = {}
    for name, way in (("proportional", proportional), ("power", power), ("shin", shin)):
        for label, a, b in (("pinnacle", "PSW", "PSL"), ("bet365", "B365W", "B365L")):
            q = np.array(
                [way([w, lo])[0] for w, lo in zip(games[a], games[b], strict=True)]
            )
            devig[f"{label}_{name}"] = float(np.log(q).mean())
    out["devig_mean_log_chance"] = devig

    # Kelly with a reserve. Your chances: Pinnacle's, with its cut removed in proportion.
    def run(odds_w, odds_l, scale=1.0, floor=1.0):
        logs, plans, bets, staked, back = [], [], 0, 0.0, 0.0
        for p, ow, ol in zip(games.p_win, games[odds_w], games[odds_l], strict=True):
            chances = np.array([p, 1 - p])
            odds = np.array([ow, ol])
            if (chances * odds).max() <= floor:
                logs.append(0.0)
                continue
            stakes, _ = best_split(chances, odds)
            stakes = stakes * scale
            bets += int((stakes > 0).sum())
            staked += stakes.sum()
            back += stakes[0] * ow
            logs.append(np.log(1 - stakes.sum() + stakes[0] * ow))
            plans.append(float(chances @ np.log(1 - stakes.sum() + stakes * odds)))
        logs = np.array(logs)
        return {
            "matches_with_a_bet": int((logs != 0).sum()),
            "bets": bets,
            "mean_stake_when_betting": staked / max(1, int((logs != 0).sum())),
            "back_per_dollar_staked": back / staked if staked else None,
            "mean_log_growth": float(logs.mean()),
            "sd_log_growth": float(logs.std(ddof=1)),
            "total_planned": float(np.sum(plans)),
            "noise_of_total": float(logs.std(ddof=1) * np.sqrt(len(logs))),
            "total_log_growth": float(logs.sum()),
            "final_factor": float(np.exp(logs.sum())),
            "by_year": {
                int(y): float(np.exp(logs[(games.year == y).to_numpy()].sum()))
                for y in sorted(games.year.unique())
            },
        }

    out["kelly"] = {
        "best_odds": run("MaxW", "MaxL"),
        "best_odds_half": run("MaxW", "MaxL", scale=0.5),
        "bet365": run("B365W", "B365L"),
        "bet365_half": run("B365W", "B365L", scale=0.5),
        "average": run("AvgW", "AvgL"),
        "two_books": run("TwoW", "TwoL"),
        "two_books_half": run("TwoW", "TwoL", scale=0.5),
    }
    planned = []
    for p, ow, ol in zip(games.p_win, games.MaxW, games.MaxL, strict=True):
        chances, odds = np.array([p, 1 - p]), np.array([ow, ol])
        stakes, reserve = best_split(chances, odds)
        planned.append(
            float(chances @ np.log(reserve + stakes * odds)) if stakes.sum() else 0.0
        )
    out["kelly"]["best_odds"]["mean_log_growth_planned"] = float(np.mean(planned))

    # One match to show: the one whose best odds add up to the least.
    g = games.loc[games.max_book.idxmin()]
    out["example_best"] = {
        "day": str(g.Date)[:10],
        "tournament": str(g.Tournament),
        "round": str(g.Round),
        "winner": str(g.Winner),
        "loser": str(g.Loser),
        **{c: float(g[c]) for c in cols},
    }
    # And an ordinary one: the first final of the last year.
    finals = games[
        (games.year == TENNIS_YEARS[-1])
        & (games.Round == "The Final")
        & (games.Series == "Grand Slam")
    ]
    g = finals.iloc[0]
    out["example_plain"] = {
        "day": str(g.Date)[:10],
        "tournament": str(g.Tournament),
        "round": str(g.Round),
        "winner": str(g.Winner),
        "loser": str(g.Loser),
        **{c: float(g[c]) for c in cols},
    }
    return out


# --- golf -----------------------------------------------------------------------------


def american(x):
    """+900 pays 9 for 1 and your dollar back; -125 pays 1 for 1.25."""
    x = float(x)
    return 1 + x / 100 if x > 0 else 1 + 100 / -x


def golf():
    events, fields = [], []
    for year in GOLF_YEARS:
        for key, name in MAJORS.items():
            path = RAW / "golf" / f"{key}{year}.html"
            page = path.read_text(encoding="utf-8", errors="replace")
            if "<table" not in page:  # the 2020 Open Championship was not played
                continue
            tables = pd.read_html(io.StringIO(page))
            table = max(tables, key=len)
            flat = [
                " | ".join(str(c) for c in col) if isinstance(col, tuple) else str(col)
                for col in table.columns
            ]
            table.columns = flat
            player = next(c for c in flat if "Player" in c)
            result = next(c for c in flat if "Result" in c)
            start = [c for c in flat if "Round 1" in c]
            if not start:
                continue
            board = table[[player, start[0], result]].copy()
            board.columns = ["player", "line", "result"]
            board["line"] = pd.to_numeric(board.line, errors="coerce")
            board = board.dropna(subset=["line"])
            board = board[board.line != 0]
            board["odds"] = board.line.map(american)
            board["won"] = board.result.astype(str).str.contains("WINNER").astype(float)
            if board.won.sum() != 1 or len(board) < 40:
                continue
            board["event"] = f"{year} {name}"
            board["book"] = (1 / board.odds).sum()
            board["market"] = (1 / board.odds) / board.book
            board["power"] = power(board.odds.to_numpy())
            board["shin"] = shin(board.odds.to_numpy())
            board["rank"] = board.odds.rank(method="first")
            fields.append(board)
            top = board.sort_values("odds").head(8)
            events.append(
                {
                    "event": f"{year} {name}",
                    "players": len(board),
                    "book": float(board.book.iloc[0]),
                    "winner": str(board[board.won == 1].player.iloc[0]),
                    "winner_odds": float(board[board.won == 1].odds.iloc[0]),
                    "winner_rank": int(board[board.won == 1]["rank"].iloc[0]),
                    "favourite": str(top.player.iloc[0]),
                    "favourite_odds": float(top.odds.iloc[0]),
                    "top": [
                        {
                            "player": str(r.player),
                            "odds": float(r.odds),
                            "won": bool(r.won),
                        }
                        for r in top.itertuples()
                    ],
                    "longest_odds": float(board.odds.max()),
                }
            )
    everyone = pd.concat(fields, ignore_index=True)
    books = np.array([e["book"] for e in events])
    winners = everyone[everyone.won == 1]
    out = {
        "source": "covers.com/sportsoddshistory, odds before the first round",
        "years": [GOLF_YEARS[0], GOLF_YEARS[-1]],
        "events": len(events),
        "players": len(everyone),
        "players_per_event": len(everyone) / len(events),
        "book_median": float(np.median(books)),
        "book_low": float(books.min()),
        "book_high": float(books.max()),
        "back_per_dollar_every_player": float(np.mean(1 / books)),
        "back_per_dollar_one_each": (everyone.won * everyone.odds).mean(),
        "favourite_wins": int(winners[winners["rank"] == 1].shape[0]),
        "favourite_market": everyone[everyone["rank"] == 1].market.mean(),
        "winner_odds_median": winners.odds.median(),
        "winner_at_50_or_more": int((winners.odds >= 51).sum()),
        "by_odds": [],
        "mean_log_chance": {
            "proportional": float(np.log(winners.market).mean()),
            "power": float(np.log(winners.power).mean()),
            "shin": float(np.log(winners.shin).mean()),
        },
        "list": events,
    }
    edges = [1, 11, 26, 51, 101, 251, 100000]
    for band, part in everyone.groupby(
        pd.cut(everyone.odds, edges, right=False), observed=True
    ):
        out["by_odds"].append(
            {
                "from": band.left,
                "to": band.right,
                "players": len(part),
                "wins": int(part.won.sum()),
                "raw_said": (1 / part.odds).sum(),
                "proportional_said": part.market.sum(),
                "power_said": part.power.sum(),
                "shin_said": part.shin.sum(),
                "back_per_dollar": (part.won * part.odds).mean(),
            }
        )
    return out


def main():
    CACHE.mkdir(exist_ok=True)
    for name, build in (("hk", hong_kong), ("tennis", tennis), ("golf", golf)):
        table = rounded(build())
        path = CACHE / f"betting-{name}.json"
        path.write_text(json.dumps(table, indent=1) + "\n")
        print(path.name, path.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
