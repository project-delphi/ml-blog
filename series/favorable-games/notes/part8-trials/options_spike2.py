"""Spike: how big is the LEAPS slice, and how fast is a filtered range read?"""

import time

import duckdb

URL = "https://github.com/lambdaclass/options_portfolio_backtester/releases/download/data-v1/SPY_options.parquet"
con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
t = time.time()
md = con.execute(
    f"SELECT row_group_id, row_group_num_rows, stats_min, stats_max, path_in_schema FROM parquet_metadata('{URL}') WHERE path_in_schema = 'date'"
).fetchdf()
print(
    "row groups",
    len(md),
    "rows",
    int(md.row_group_num_rows.sum()),
    "secs",
    round(time.time() - t, 1),
)
print(md.head(3).to_string())
print(md.tail(2).to_string())
t = time.time()
q = f"""
SELECT date_trunc('year', date) AS yr, count(*) AS n, count(DISTINCT date) AS days, count(DISTINCT expiration) AS expiries
FROM read_parquet('{URL}')
WHERE type = 'call' AND date_diff('day', date, expiration) BETWEEN 250 AND 730
GROUP BY 1 ORDER BY 1
"""
r = con.execute(q).fetchdf()
print(r.to_string())
print("filtered scan secs", round(time.time() - t, 1))
