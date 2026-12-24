"""How fast does the program's own stake grow, if it has seen only a few years?

    .venv-favorable-games/bin/python -m favgames.runs.sp500_short_pasts

Part 9.3 draws a past of n years from the bag of all the days, asks the program for the best
stake, and looks up how fast this stake grows on the whole bag. This run does that for many
drawn pasts of each length and writes the averages to cache/sp500-short-pasts.json. The program
of the post tries the stakes from 0% to 700% in steps of 5%.
"""

from __future__ import annotations

import json

import numpy as np

from favgames import sp500 as S
from favgames.paths import CACHE

STAKES = np.round(np.arange(141) / 20, 2)
YEARS = (1, 3, 5, 7, 8, 9, 10, 15, 20, 34)
PASTS = 100_000
BATCH = 2_000
SEED = 1961


def short_pasts(days, years=YEARS, pasts=PASTS, seed=SEED):
    extra, bill = days.extra.to_numpy(), days.bill.to_numpy()
    logs = np.log(1 + bill + STAKES[:, None] * extra)
    growth = S.PER_YEAR * logs.mean(axis=1)  # of every stake, on the whole bag
    holder = growth[STAKES == 1][0]
    small = logs.astype(np.float32)
    rng = np.random.default_rng(seed)
    out = {}
    for n in years:
        got = np.empty(pasts)
        for start in range(0, pasts, BATCH):
            # which slips a past holds is all that matters, not their order
            draws = rng.integers(0, len(extra), (BATCH, S.PER_YEAR * n), dtype=np.int32)
            count = np.empty((BATCH, len(extra)), dtype=np.float32)
            for row, slips in enumerate(draws):
                count[row] = np.bincount(slips, minlength=len(extra))
            got[start : start + BATCH] = growth[np.argmax(count @ small.T, axis=1)]
        out[str(n)] = {
            "growth": round(float(got.mean()), 5),
            "error": round(float(got.std() / np.sqrt(pasts)), 5),
            "behind_the_holder": round(float((got < holder).mean()), 4),
        }
    return {
        "pasts": pasts,
        "holder": round(float(holder), 5),
        "top": round(float(growth.max()), 5),
        "years": out,
    }


if __name__ == "__main__":
    found = short_pasts(S.load())
    path = CACHE / "sp500-short-pasts.json"
    path.write_text(json.dumps(found, indent=1) + "\n")
    for n, row in found["years"].items():
        print(n, row)
    print("holder", found["holder"], "top", found["top"])
