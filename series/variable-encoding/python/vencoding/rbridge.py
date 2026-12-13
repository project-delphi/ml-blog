"""Run R code with the series' own R and show it next to its output.

The posts are Jupyter documents, so R runs as a subprocess: a cell holds the
R source as a string, prints it as an ``r`` code block, runs it with the
Rscript in ``.renv-variable-encoding`` (R 4.5 with recipes and embed; see
``R/environment.yml``), and prints what R printed. The code a reader sees is
the code that ran.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from .data import DATA, SERIES

ROOT = SERIES.parents[1]


def rscript() -> Path:
    env = ROOT / ".renv-variable-encoding" / "bin" / "Rscript"
    if env.exists():
        return env
    raise FileNotFoundError(
        "Build the series R environment first: see series/variable-encoding/R/environment.yml"
    )


def run(code: str, timeout: int = 300) -> str:
    """Run ``code`` with the series Rscript from the data folder; return stdout."""
    env = dict(os.environ, R_LIBS_USER="", LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
    result = subprocess.run(
        [str(rscript()), "--vanilla", "-e", code],
        cwd=DATA,
        capture_output=True,
        text=True,
        timeout=timeout,
        env=env,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-2000:])
    return result.stdout.rstrip()


def show(code: str) -> str:
    """Print ``code`` as an R block and its output as a plain block (``output: asis``).

    Returns what R printed, so a post can quote a number from it. Assign the
    result, or Jupyter will display the string a second time.
    """
    out = run(code)
    print("```r\n" + code.strip() + "\n```\n")
    print("```\n" + out + "\n```\n")
    return out
