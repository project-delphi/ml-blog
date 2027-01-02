"""Run the experiments: ``make artifacts``, or ``make artifacts PARTS="part01 part02"``."""

import sys

from . import PARTS, run

if __name__ == "__main__":
    names = sys.argv[1:]
    unknown = [name for name in names if name not in PARTS]
    if unknown:
        sys.exit(f"unknown part: {', '.join(unknown)}. Known: {', '.join(PARTS)}")
    run(names or None)
