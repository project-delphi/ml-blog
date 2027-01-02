"""Keep the slow half of an experiment between runs: the forecasts themselves.

An experiment that fits hundreds of models saves their forecasts under
``data/cache/``, which git ignores. The file's name carries a hash of everything
the forecasts depend on, so a change to the settings or to the code of a model
makes a new file and never reads an old one. Set ``TSM_FRESH=1`` to recompute
anyway. The artifacts under ``artifacts/`` are always written again.
"""

from __future__ import annotations

import hashlib
import inspect
import os
from collections.abc import Callable
from types import ModuleType

import numpy as np

from . import DATA

CACHE = DATA / "cache"


def signature(*parts: object) -> str:
    """Hash settings, functions and modules: the source of code, the repr of the rest."""
    digest = hashlib.sha256()
    for part in parts:
        if isinstance(part, ModuleType) or callable(part):
            text = inspect.getsource(part)
        else:
            text = repr(part)
        digest.update(text.encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()[:16]


def digest(values: np.ndarray) -> str:
    """Hash an array's numbers, so that changed data makes a new cache file."""
    values = np.ascontiguousarray(np.asarray(values, float))
    return hashlib.sha256(values.tobytes()).hexdigest()[:16]


def cached(
    name: str, key: str, compute: Callable[[], dict[str, np.ndarray]]
) -> dict[str, np.ndarray]:
    """Return ``compute()``'s arrays, from the cache when ``key`` is unchanged."""
    path = CACHE / f"{name}-{key}.npz"
    if path.exists() and not os.environ.get("TSM_FRESH"):
        with np.load(path) as saved:
            return {field: saved[field] for field in saved.files}
    out = compute()
    CACHE.mkdir(parents=True, exist_ok=True)
    for old in CACHE.glob(f"{name}-*.npz"):
        old.unlink()
    np.savez_compressed(path, **out)
    return out
