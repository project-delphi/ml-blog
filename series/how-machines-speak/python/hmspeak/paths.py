"""Where the series keeps its files, found from this package's own location.

The package is installed editable, so ``__file__`` sits inside the repository.
"""

from __future__ import annotations

from pathlib import Path

SERIES = Path(__file__).resolve().parents[2]
REPO = SERIES.parents[1]
AUDIO = SERIES / "audio"
WIDGETS = SERIES / "widgets"
CACHE = SERIES / "cache"
RAW = SERIES / "data" / "raw"

#: The real recording that every part follows.
CLIP_ID = "LJ020-0104"
CLIP = AUDIO / f"{CLIP_ID}.wav"
