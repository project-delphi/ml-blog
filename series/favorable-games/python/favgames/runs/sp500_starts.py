"""Write what page 9.7 draws: its gamblers, started on the first trading day of every January.

    PYTHONPATH=series/favorable-games/python .venv-favorable-games/bin/python -m favgames.runs.sp500_starts

Reads only cache/sp500-days.csv.gz, which is in git, so it needs no download. The rules, the
price of a loan and the price of a trade are the ones of tbl-test. Writes
cache/sp500-starts.json: for every start, what became of $1 by the last day, and where the
believer stood against the holder on March 9, 2009, the low of the second crash.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from favgames import sp500 as S
from favgames.paths import CACHE

FIRST, LAST = 1994, 2025
LOW = "2009-03-09"


def rules(days):
    asked = S.learned(days)
    return {
        "saver": pd.Series(0.0, index=days.index),
        "holder": pd.Series(1.0, index=days.index),
        "believer": asked,
        "doubter": asked / 2,
        "careful": S.follow_so_far(days, asked / 2),
    }


def starts(days):
    out = []
    stakes = rules(days)
    for year in range(FIRST, LAST + 1):
        at = days.index.searchsorted(pd.Timestamp(f"{year}-01-01"))
        part = days[at:]
        logs = {
            who: pd.Series(S.play(stake[at:], part, S.LOAN, S.TRADE), index=part.index)
            for who, stake in stakes.items()
        }
        row = {"year": year, "first": str(part.index[0].date())}
        row |= {who: float(np.exp(v.sum())) for who, v in logs.items()}
        if year <= 2009:
            lead = logs["believer"][:LOW].sum() - logs["holder"][:LOW].sum()
            row["believer_over_holder_at_the_low"] = float(np.exp(lead))
        out.append(row)
    return out


def main() -> None:
    days = S.load()
    found = {
        "last": str(days.index[-1].date()),
        "low": LOW,
        "starts": [
            {
                k: (float(f"{v:.6g}") if isinstance(v, float) else v)
                for k, v in row.items()
            }
            for row in starts(days)
        ],
    }
    (CACHE / "sp500-starts.json").write_text(json.dumps(found, indent=1) + "\n")
    for row in found["starts"]:
        print(
            row["first"],
            *(
                f"{who} {row[who]:.2f}"
                for who in ("holder", "believer", "doubter", "careful")
            ),
            f"believer/holder {row['believer'] / row['holder']:.3f}",
            f"at the low {row.get('believer_over_holder_at_the_low', float('nan')):.3f}",
        )


if __name__ == "__main__":
    main()
