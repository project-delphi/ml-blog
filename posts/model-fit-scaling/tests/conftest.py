"""Make ``src/`` importable and keep the numerical libraries on one thread."""

import os
import sys
from pathlib import Path

import pytest

for name in ("VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(name, "1")

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "src"))


@pytest.fixture
def downloaded():
    """Call it with the name of a table to skip the test where `make data` has not run."""
    from fit_scaling import data

    def check(name):
        if not (data.DATA / "cache" / f"{name}.npz").exists():
            pytest.skip(f"needs the {name} table: run `make data`")

    return check


@pytest.fixture
def returns(downloaded):
    """The finance module, where its table is on disk."""
    from fit_scaling import finance

    downloaded("finance")
    return finance


@pytest.fixture
def rng():
    """A fresh generator with the same seed in every test."""
    import numpy as np

    return np.random.default_rng(20261230)
