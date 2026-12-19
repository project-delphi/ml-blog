"""Download the option prices behind Part 10.

    .venv-favorable-games-pipeline/bin/python -m favgames.runs.fetch_options

One file with all SPY options at the end of every trading day from January 2, 2008 to December 12,
2025 (632 MB). It is the release data-v1 of lambdaclass/options_portfolio_backtester on GitHub.
Where the prices came from in the first place is not documented there, and the file is meant for
research and teaching, so it stays in the git-ignored data/options/. Only results are committed.
"""

import hashlib
import shutil
import urllib.request

from favgames.paths import DATA

URL = (
    "https://github.com/lambdaclass/options_portfolio_backtester/releases/download/"
    "data-v1/SPY_options.parquet"
)
FILE = DATA / "options" / "SPY_options.parquet"
SIZE = 631_738_559


def main():
    FILE.parent.mkdir(parents=True, exist_ok=True)
    if not FILE.exists() or FILE.stat().st_size != SIZE:
        with (
            urllib.request.urlopen(URL, timeout=60) as response,
            FILE.open("wb") as out,
        ):
            shutil.copyfileobj(response, out)
    if FILE.stat().st_size != SIZE:
        raise RuntimeError(f"{FILE} has {FILE.stat().st_size} bytes and not {SIZE}")
    with FILE.open("rb") as file:
        print(FILE.name, SIZE, hashlib.file_digest(file, "sha256").hexdigest())


if __name__ == "__main__":
    main()
