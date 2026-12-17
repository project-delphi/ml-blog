"""Where the series keeps its data, results and widget kit."""

from __future__ import annotations

from pathlib import Path

PKG = Path(__file__).resolve().parent
SERIES = PKG.parents[1]  # series/favorable-games
ROOT = SERIES.parents[1]  # the repository
DATA = SERIES / "data"
CACHE = SERIES / "cache"
WIDGETS = SERIES / "widgets"
POSTS = ROOT / "posts"


def post_dir(part_slug: str) -> Path:
    return POSTS / part_slug
