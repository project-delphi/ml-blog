"""Where the series keeps its data, its R scripts and its R interpreter.

Posts never name a path. They import this package, and this module finds the
series folder from its own location, so the same code runs unchanged from the
blog, a microsite or a book. Two environment variables override the defaults:

- ``CONTRASTING_DATA``: the data folder (default: ``<series>/data``).
- ``CONTRASTING_RSCRIPT``: the ``Rscript`` to call (default: the series' conda
  environment if it exists, else the first ``Rscript`` on ``PATH``).
"""

import os
import shutil
from pathlib import Path

SERIES_DIR = Path(__file__).resolve().parents[2]
R_DIR = SERIES_DIR / "R"


def data_dir() -> Path:
    """The data folder, created on first use."""
    path = Path(os.environ.get("CONTRASTING_DATA", SERIES_DIR / "data"))
    path.mkdir(parents=True, exist_ok=True)
    return path


def rscript() -> Path | None:
    """The ``Rscript`` executable for the series' R steps, or None if absent."""
    override = os.environ.get("CONTRASTING_RSCRIPT")
    if override:
        if not Path(override).exists():
            raise FileNotFoundError(
                f"CONTRASTING_RSCRIPT={override} does not exist; unset it or fix it"
            )
        return Path(override)
    # The repo keeps one environment per series at its root; see README.md.
    for parent in SERIES_DIR.parents:
        candidate = parent / ".renv-contrasting-clusters" / "bin" / "Rscript"
        if candidate.exists():
            return candidate
    found = shutil.which("Rscript")
    return Path(found) if found else None
