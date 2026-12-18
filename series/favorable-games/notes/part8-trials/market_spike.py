"""Spike: can we fetch SPY, ^VIX, ^IRX, ^SKEW (yfinance) and DTB3 (FRED)?"""

import io
import sys
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for t in ["SPY", "^VIX", "^IRX", "^SKEW", "^VIX3M"]:
    try:
        d = yf.download(
            t, start="1993-01-01", auto_adjust=False, progress=False, threads=False
        )
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d.to_parquet(out / f"{t.strip('^')}.parquet")
        print(
            t,
            d.shape,
            d.index.min().date(),
            d.index.max().date(),
            list(d.columns),
            "NaN rows",
            int(d.isna().any(axis=1).sum()),
        )
    except Exception as e:  # noqa: BLE001
        print(t, "FAILED", repr(e)[:200])
r = requests.get(
    "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3",
    timeout=60,
    headers={"User-Agent": "research-script"},
)
print("FRED status", r.status_code, len(r.text))
f = pd.read_csv(io.StringIO(r.text))
print(f.columns.tolist(), f.shape, f.iloc[0].tolist(), f.iloc[-1].tolist())
f.to_csv(out / "DTB3.csv", index=False)
