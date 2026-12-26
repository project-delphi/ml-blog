"""Spike: stream the lambdaclass SPY options parquet with duckdb range reads."""

import time

import duckdb

URL = "https://github.com/lambdaclass/options_portfolio_backtester/releases/download/data-v1/SPY_options.parquet"
con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
t = time.time()
print(
    con.execute(f"DESCRIBE SELECT * FROM read_parquet('{URL}')").fetchdf().to_string()
)
print("schema secs", round(time.time() - t, 1))
t = time.time()
meta = con.execute(
    f"SELECT count(*) AS row_groups, sum(num_rows) FROM parquet_metadata('{URL}') WHERE column_id = 0"
).fetchall()
print("row groups / rows", meta, "secs", round(time.time() - t, 1))
