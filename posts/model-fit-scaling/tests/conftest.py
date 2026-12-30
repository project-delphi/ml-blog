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
def rng():
    """A fresh generator with the same seed in every test."""
    import numpy as np

    return np.random.default_rng(20261230)
