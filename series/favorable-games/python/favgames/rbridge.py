"""Run R code with the series' own R and show it next to its output.

The posts are Jupyter documents, so R runs as a subprocess: a cell holds the R source
as a string, prints it as an ``r`` code block, runs it with the Rscript in
``.renv-favorable-games`` (R 4.5; see ``R/environment.yml``), and prints what R
printed. The code a reader sees is the code that ran.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from .paths import ROOT, SERIES


def rscript() -> Path:
    env = ROOT / ".renv-favorable-games" / "bin" / "Rscript"
    if env.exists():
        return env
    raise FileNotFoundError(
        "Build the series R environment first: see series/favorable-games/R/environment.yml"
    )


def run(code: str, timeout: int = 600) -> str:
    """Run ``code`` with the series Rscript from the series folder; return stdout."""
    env = dict(os.environ, R_LIBS_USER="", LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
    result = subprocess.run(
        [str(rscript()), "--vanilla", "-e", code],
        cwd=SERIES,
        capture_output=True,
        text=True,
        timeout=timeout,
        env=env,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-2000:])
    return result.stdout.rstrip()


def show(code: str, earlier: str = "") -> str:
    """Print ``code`` as an R block and its output as a plain block (``output: asis``).

    ``earlier`` is code that the page has shown already and that this block goes on from,
    such as the functions of the program above. It runs first, and is not shown again.

    Returns what R printed, so a post can quote a number from it. Assign the result, or
    Jupyter will display the string a second time.
    """
    out = run(earlier + "\n" + code if earlier else code)
    print("```r\n" + code.strip() + "\n```\n")
    print("```\n" + out + "\n```\n")
    return out
