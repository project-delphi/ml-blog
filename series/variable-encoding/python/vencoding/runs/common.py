"""Shared pieces of the experiment scripts."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from ..data import CACHE, SERIES

POSTS = SERIES.parents[1] / "posts"
SEEDS = range(5)


def write_widget_data(slug: str, payload: dict) -> Path:
    """Write ``posts/<slug>/widget-data/data.js`` as ``window.WK_DATA = {...}``."""
    out = POSTS / slug / "widget-data" / "data.js"
    out.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, separators=(",", ":"), default=_jsonable)
    out.write_text("window.WK_DATA = " + text + ";\n")
    return out


def save(df: pd.DataFrame, name: str) -> Path:
    CACHE.mkdir(exist_ok=True)
    path = CACHE / name
    # A cache over the repo's 500 kB cap is written gzipped (name ends in .csv.gz),
    # with mtime 0 so a rerun with the same numbers gives the same bytes.
    compression = {"method": "gzip", "mtime": 0} if name.endswith(".gz") else None
    df.to_csv(path, index=False, float_format="%.6g", compression=compression)
    return path


def _jsonable(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return round(float(x), 5)
    if isinstance(x, np.ndarray):
        return x.tolist()
    raise TypeError(type(x))


def round_floats(obj, digits=4):
    if isinstance(obj, float):
        return round(obj, digits)
    if isinstance(obj, dict):
        return {k: round_floats(v, digits) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [round_floats(v, digits) for v in obj]
    return obj
