"""How far apart are the two prices of an option? For the post about the bookmaker's cut.

    uv run --no-project --with duckdb python series/favorable-games/python/favgames/runs/options_spread.py

Reads the option prices (data/options/, not committed) and writes cache/options-spread.json:
for calls on SPY, the gap between the price to buy (ask) and the price to sell (bid) as a share
of the price in the middle, by how likely the option is to pay (its delta) and by how long it
has to run.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb

SERIES = Path(__file__).resolve().parents[3]
FILE = SERIES / "data" / "options" / "SPY_options.parquet"
OUT = SERIES / "cache" / "options-spread.json"

BANDS = [(0.02, 0.10), (0.10, 0.30), (0.30, 0.70), (0.70, 0.90), (0.90, 0.98)]
TERMS = {"a month": (20, 40), "a year": (250, 400)}
YEARS = {"2010 to 2012": (2010, 2012), "2023 to 2025": (2023, 2025)}


def main():
    con = duckdb.connect()
    out = {"source": "SPY options, daily closing bid and ask, calls only", "rows": []}
    for era, (first, last) in YEARS.items():
        for term, (shortest, longest) in TERMS.items():
            for low, high in BANDS:
                n, gap, mid, cents = con.execute(
                    f"""SELECT count(*), median((ask - bid) / ((ask + bid) / 2)), median((ask + bid) / 2),
                               median(ask - bid)
                        FROM '{FILE}'
                        WHERE type = 'call' AND bid > 0 AND ask > bid
                          AND year(date) BETWEEN {first} AND {last}
                          AND date_diff('day', CAST(date AS DATE), CAST(expiration AS DATE))
                              BETWEEN {shortest} AND {longest}
                          AND delta >= {low} AND delta < {high}"""
                ).fetchone()
                out["rows"].append(
                    {
                        "years": era,
                        "runs_for": term,
                        "delta_from": low,
                        "delta_to": high,
                        "quotes": int(n),
                        "gap_share_of_price": round(float(gap), 5),
                        "price": round(float(mid), 3),
                        "gap_dollars": round(float(cents), 3),
                    }
                )
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    for row in out["rows"]:
        print(row)


if __name__ == "__main__":
    main()
