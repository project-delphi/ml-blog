"""How fast does the program's own stake grow, if it has seen only a few years?

    .venv-favorable-games/bin/python -m favgames.runs.sp500_short_pasts

Part 9.3 draws a past of n years from the bag of all the days, asks the program for the best
stake, and looks up how fast this stake grows on the whole bag. This run does that for many
drawn pasts of each length and writes the averages to cache/sp500-short-pasts.json. The program
of the post tries the stakes from 0% to 700% in steps of 5%.

The same pasts are scored a second time for a market with a smaller edge, 6% a year: every day of
the bag is moved by the same tiny amount, as in the table of Part 9.4. There the program needs far
longer to draw level with the holder, so this market also gets pasts of more than 34 years.
"""

from __future__ import annotations

import json

import numpy as np

from favgames import sp500 as S
from favgames.paths import CACHE

STAKES = np.round(np.arange(141) / 20, 2)
YEARS = (1, 3, 5, 7, 8, 9, 10, 15, 20, 34)
MORE_YEARS = (45, 50, 51, 52, 53, 54, 55, 60)  # only for the smaller edge
SMALLER = 0.06
PASTS = 100_000
BATCH = 2_000
SEED = 1961


def bag(days, edge=None):
    """The log factor of every stake (rows) on every slip, and its growth rate per year.

    With an edge, every slip is moved so that the edge per year is this one.
    """
    extra, bill = days.extra.to_numpy(), days.bill.to_numpy()
    if edge is not None:
        extra = extra + edge / S.PER_YEAR - extra.mean()
    logs = np.log(1 + bill + STAKES[:, None] * extra)
    return logs.astype(np.float32), S.PER_YEAR * logs.mean(axis=1)


def short_pasts(days, years=YEARS, more=MORE_YEARS, pasts=PASTS, seed=SEED):
    slips = len(days)
    markets = {"as it was": bag(days), "smaller": bag(days, SMALLER)}
    rng = np.random.default_rng(seed)
    out = {name: {} for name in markets}
    for n in (*years, *more):
        play = markets if n in years else {"smaller": markets["smaller"]}
        got = {name: np.empty(pasts) for name in play}
        for start in range(0, pasts, BATCH):
            size = min(BATCH, pasts - start)  # the last batch can be a smaller one
            # which slips a past holds is all that matters, not their order
            draws = rng.integers(0, slips, (size, S.PER_YEAR * n), dtype=np.int32)
            count = np.empty((size, slips), dtype=np.float32)
            for row, drawn in enumerate(draws):
                count[row] = np.bincount(drawn, minlength=slips)
            for name, (logs, growth) in play.items():
                best = np.argmax(count @ logs.T, axis=1)
                got[name][start : start + size] = growth[best]
        for name, grown in got.items():
            holder = markets[name][1][STAKES == 1][0]
            out[name][str(n)] = {
                "growth": round(float(grown.mean()), 5),
                "error": round(float(grown.std() / np.sqrt(pasts)), 5),
                "behind_the_holder": round(float((grown < holder).mean()), 4),
            }

    def summary(name):
        growth = markets[name][1]
        return {
            "holder": round(float(growth[STAKES == 1][0]), 5),
            "top": round(float(growth.max()), 5),
            "years": out[name],
        }

    return {
        "pasts": pasts,
        **summary("as it was"),
        "smaller": {"edge": SMALLER, **summary("smaller")},
    }


if __name__ == "__main__":
    found = short_pasts(S.load())
    path = CACHE / "sp500-short-pasts.json"
    path.write_text(json.dumps(found, indent=1) + "\n")
    for market in (found, found["smaller"]):
        print("edge", market.get("edge", "as it was"))
        for n, row in market["years"].items():
            print(n, row)
        print("holder", market["holder"], "top", market["top"])
