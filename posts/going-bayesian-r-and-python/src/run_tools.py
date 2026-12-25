"""CPU seconds and effective draws of every tool on one posterior.

From the post's folder, on a machine that is doing as little else as possible:

    caffeinate -i ../../.venv-going-bayesian/bin/python src/run_tools.py

Writes `cache/tools.csv`. Every number is CPU time of a whole process and its children,
so it does not depend on how many chains run side by side. Each stage runs `PASSES`
times and the fastest counts: other work on the machine can only slow a pass down.
"""

import argparse
import os
import resource
import subprocess
import sys
from pathlib import Path

import arviz as az
import numpy as np
import pandas as pd
import python_tools
import shared

CACHE = shared.POST / "cache"
PASSES = 3
TOOLS = {  # name in the post: (language, name in tools.py or tools.R)
    "scikit-learn": ("Python", "scikit_learn"),
    "glmnet": ("R", "glmnet"),
    "Part 1's sampler": ("Python", "part_1"),
    "PyStan": ("Python", "pystan"),
    "CmdStanPy": ("Python", "cmdstanpy"),
    "PyMC": ("Python", "pymc"),
    "NumPyro": ("Python", "numpyro"),
    "Bambi": ("Python", "bambi"),
    "brms": ("R", "brms"),
    "rstanarm": ("R", "rstanarm"),
}
ONE = {
    f"{k}_THREADS": "1"
    for k in ("VECLIB_MAXIMUM", "OPENBLAS_NUM", "OMP_NUM", "MKL_NUM")
}


def cpu():
    used = resource.getrusage(resource.RUSAGE_CHILDREN)
    return used.ru_utime + used.ru_stime


def run(language, tool, stage, work):
    here = Path(__file__).parent
    env = os.environ | ONE | {"CMDSTAN": str(shared.RSCRIPT.parent / "cmdstan")}
    if tool in ("cmdstanpy", "brms"):  # both build with the R environment's compiler
        env["PATH"] = f"{shared.RSCRIPT.parent}:{env['PATH']}"
    # a new folder for PyTensor's compiled code, so that no pass reuses an old one
    env["PYTENSOR_FLAGS"] = f"base_compiledir={work}/pytensor-{os.urandom(4).hex()}"
    command = (
        [sys.executable, "-W", "ignore", here / "tools.py"]
        if language == "Python"
        else [shared.RSCRIPT, "--vanilla", here / "tools.R"]
    )
    start = cpu()
    done = subprocess.run(
        [*command, tool, stage, work], env=env, capture_output=True, text=True
    )
    if done.returncode:
        raise RuntimeError(f"{tool} {stage}\n{done.stderr[-3000:]}")
    return cpu() - start


def draws(language, tool, work, p):
    if language == "Python":
        path = work / f"{tool}.npy"
        return np.load(path) if path.exists() else None
    path = work / f"{tool}.bin"
    if not path.exists():
        return None
    return np.fromfile(path, "<f8").reshape((4, 1000, p), order="F")


def gaps(work, p):
    """The widest distance between a tool's average coefficients and PyStan's, in SDs."""
    kept = {label: draws(*tool, work, p) for label, tool in TOOLS.items()}
    kept = {label: b.reshape(-1, p) for label, b in kept.items() if b is not None}
    ref = kept["PyStan"]
    return {
        label: np.abs((b.mean(0) - ref.mean(0)) / ref.std(0)).max()
        for label, b in kept.items()
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tools", nargs="*", default=list(TOOLS))
    parser.add_argument("--passes", type=int, default=PASSES)
    args = parser.parse_args()
    split = shared.load("biodegradation", 0, 0)
    lam = python_tools.tune(
        split.Z, split.z, split.folds, split.grid("L1"), "L1", True
    )[1]
    work = CACHE / "parts" / "tools"
    shared.write(split, work, {"L1": lam})
    p, rows = split.Z.shape[1], []
    for label in args.tools:
        language, tool = TOOLS[label]
        best = {
            stage: min(run(language, tool, stage, work) for _ in range(args.passes))
            for stage in ("load", "compile", "sample")
        }
        b = draws(language, tool, work, p)
        row = dict(tool=label, language=language, load=best["load"])
        row["compile"] = max(best["compile"] - best["load"], 0)
        row["sample"] = max(best["sample"] - max(best["compile"], best["load"]), 0)
        if b is not None:
            row["ess"] = min(float(az.ess(b[..., j])) for j in range(p))
        rows.append(row)
        print(
            {k: round(v, 2) if isinstance(v, float) else v for k, v in row.items()},
            flush=True,
        )
    out, path = pd.DataFrame(rows).set_index("tool"), CACHE / "tools.csv"
    if path.exists():  # the tools that did not run keep their rows
        old = pd.read_csv(path, index_col="tool")
        out = pd.concat([out, old.drop(index=out.index, errors="ignore")])
    out = out.reindex([label for label in TOOLS if label in out.index])
    out["gap"] = out.index.map(gaps(work, p))
    print(out.round(3).to_string())
    if args.passes < PASSES:
        print("Too few passes: the cache file is left as it was.")
        return
    out.to_csv(path, float_format="%.4g")


if __name__ == "__main__":
    main()
