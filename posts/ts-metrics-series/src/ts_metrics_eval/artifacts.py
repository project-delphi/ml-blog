"""Read and write the saved results that the pages and the widgets show.

An experiment writes JSON under ``artifacts/``. The pages print from these files, so
a render repeats no experiment. Every file carries a ``meta`` block that says which
data went in and whether any of it was a synthetic stand-in.

Numbers are rounded to a few significant digits on the way out. That keeps the
files small and makes a rerun on the same machine write the same bytes.
"""

from __future__ import annotations

import json
import platform
from pathlib import Path
from typing import Any

import numpy as np

from . import ARTIFACTS, __version__
from .data import SOURCES, Collection, Series, raw_path, sha256

DIGITS = 5


def _round(value: float, digits: int) -> float | int | None:
    if not np.isfinite(value):
        return None
    if value == 0:
        return 0
    out = float(f"{value:.{digits}g}")
    return int(out) if out.is_integer() and abs(out) < 1e15 else out


def clean(value: Any, digits: int = DIGITS) -> Any:
    """Turn arrays and NumPy scalars into rounded JSON values. NaN becomes null."""
    if isinstance(value, dict):
        return {str(k): clean(v, digits) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [clean(v, digits) for v in value]
    if isinstance(value, np.ndarray):
        if value.dtype.kind in "iub":
            return value.tolist()
        return clean(value.tolist(), digits)
    if isinstance(value, bool | np.bool_):
        return bool(value)
    if isinstance(value, int | np.integer):
        return int(value)
    if isinstance(value, float | np.floating):
        return _round(float(value), digits)
    return value


def stored(values: np.ndarray, digits: int = DIGITS) -> np.ndarray:
    """Return an array as a saved file holds it: every number rounded.

    A widget computes from the file. A number on the page that a reader can set
    beside the widget has to come from the same rounded values. Scored at full
    precision, an outcome at the very edge of an interval can fall on the other
    side, and the page and the widget then differ by one day.
    """
    return np.array(clean(np.asarray(values, dtype=float), digits), dtype=float)


def describe(*data: Series | Collection) -> dict:
    """Return the ``meta`` block for an artifact built from these data."""
    import scipy
    import sklearn
    import statsmodels

    used = {}
    for item in data:
        source = SOURCES[item.name]
        # Hash each file as it is on disk, which is what the experiment read. The
        # manifest can hold another hash: some addresses return other bytes later.
        paths = [raw_path(item.name, file) for file, _ in source.files]
        used[item.name] = {
            "source": item.source,
            "about": source.about,
            "licence": source.licence,
            "credit": source.credit,
            "sha256": [sha256(path) if path.exists() else None for path in paths]
            if item.source == "download"
            else [],
        }
    return {
        "package": __version__,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "scikit-learn": sklearn.__version__,
        "statsmodels": statsmodels.__version__,
        "data": used,
    }


def path_of(name: str) -> Path:
    """Where the artifact called ``name`` lives; ``name`` may contain a folder."""
    return ARTIFACTS / f"{name}.json"


def save(name: str, payload: dict, digits: int = DIGITS) -> Path:
    """Write one artifact. Returns its path."""
    path = path_of(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(clean(payload, digits), ensure_ascii=False, separators=(",", ":"))
    path.write_text(text + "\n", encoding="utf-8")
    return path


def load(name: str) -> dict:
    """Read one artifact."""
    return json.loads(path_of(name).read_text(encoding="utf-8"))


def synthetic(payload: dict) -> list[str]:
    """Return the names of the data sets that were synthetic stand-ins."""
    data = payload.get("meta", {}).get("data", {})
    return [name for name, info in data.items() if info.get("source") == "synthetic"]
