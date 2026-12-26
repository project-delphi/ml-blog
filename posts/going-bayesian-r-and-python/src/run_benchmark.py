"""Four tools on the 25 splits of Part 1's benchmark, at the full training size.

From the post's folder:

    caffeinate -i ../../.venv-going-bayesian/bin/python src/run_benchmark.py --workers 6

Each split goes through scikit-learn and PyStan here, then through glmnet and brms in
src/r_tools.R. Both Bayesian tools get the penalty scikit-learn tuned. Part 1's code
scores every prediction. Writes `cache/cells.csv`, one row per data set, split, penalty
and tool. A finished split is kept in `cache/parts/`, in a folder named after the code
and the data, so an interrupted run picks up where it stopped.
"""

import os

for _name in ("VECLIB_MAXIMUM", "OPENBLAS_NUM", "OMP_NUM", "NUMBA_NUM"):
    os.environ[f"{_name}_THREADS"] = "1"

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import python_tools  # noqa: E402
import shared  # noqa: E402
from bayespay import evaluate  # noqa: E402
from bayespay.data import LOADERS  # noqa: E402
from bayespay.posterior import Chance, Draws, split_rhat  # noqa: E402
from scipy import special  # noqa: E402
from sklearn.exceptions import ConvergenceWarning  # noqa: E402

CACHE = shared.POST / "cache"


def fingerprint():
    """A short name for the code, the data and the tool versions behind a result."""
    part1 = shared.POST.parent / "does-going-bayesian-pay"
    here = Path(__file__).parent
    files = [
        *(here / f for f in ("run_benchmark.py", "shared.py", "python_tools.py")),
        here / "r_tools.R", *part1.glob("src/bayespay/*.py"), *part1.glob("data/*.csv"),
        *(shared.ROOT / "series" / "going-bayesian").glob("*/*.*"),  # tool versions
    ]  # fmt: skip
    digest = hashlib.sha256()
    for f in sorted(files):
        digest.update(f.read_bytes())
    return digest.hexdigest()[:12]


class Point:
    """A forecast with no spread: enough for an error, not for a decision."""

    def __init__(self, mean):
        self.mean = mean


def score(split, pred):
    y = split.y_new
    if split.data.binary or not isinstance(pred, Point):
        return evaluate.score(split.data, pred, y)
    return {"score": np.sqrt(((y - pred.mean) ** 2).mean())}


def python_side(split, seed):
    """Yield (penalty, tool, prediction, extras) and return the tuned penalties."""
    binary, rows, lams = split.data.binary, [], {}
    for family in shared.FAMILIES:
        with warnings.catch_warnings():  # weak penalties at the end of the path
            warnings.simplefilter("ignore", ConvergenceWarning)
            fit, lam = python_tools.tune(
                split.Z, split.z, split.folds, split.grid(family), family, binary
            )
        lams[family] = lam
        p = python_tools.predict(fit, split.Z_new, binary)
        rows.append((family, "scikit-learn", p, None, {"lam": lam}))
        d = python_tools.sample(split.Z, split.z, lam, family, binary, seed)
        eta = d["a"][:, None] + d["b"].T @ split.Z_new.T
        extras = dict(
            lam=lam,
            # PyStan stores draw 1 of every chain, then draw 2 of every chain
            rhat=split_rhat(d["b"].T.reshape(-1, 4, len(d["b"])).swapaxes(0, 1)).max(),
            divergent=int(d["fit"]["divergent__"].sum()),
        )
        if binary:
            rows.append((family, "PyStan", special.expit(eta).mean(0), None, extras))
        else:
            noise = np.random.default_rng(seed).standard_normal(eta.shape)
            draws = eta + d["sigma"][:, None] * noise
            rows.append((family, "PyStan", eta.mean(0), draws, extras))
    return rows, lams


def r_side(split, folder, stan_cache):
    env = os.environ | {
        "PATH": f"{shared.RSCRIPT.parent}:{os.environ['PATH']}",
        "CMDSTAN": str(shared.RSCRIPT.parent / "cmdstan"),
        "STAN_CACHE": str(stan_cache),
    }
    env.pop("CPLUS_INCLUDE_PATH", None)  # set for PyStan's compiler, not for R's
    script = Path(__file__).with_name("r_tools.R")
    run = subprocess.run(
        [str(shared.RSCRIPT), "--vanilla", str(script), str(folder)],
        env=env, capture_output=True, text=True,
    )  # fmt: skip
    if run.returncode:
        raise RuntimeError(run.stderr[-3000:])
    info, m, rows = json.loads((folder / "r.json").read_text()), len(split.y_new), []
    for family in shared.FAMILIES:
        for tool, rule, key in (
            ("glmnet", "lambda.min", "min"),
            ("glmnet, 1se", "lambda.1se", "se1"),
        ):
            p = np.fromfile(folder / f"glmnet_{family}_{rule}.bin", "<f8")
            rows.append((family, tool, p, None, {"lam": info[f"glmnet_{family}"][key]}))
    for family in (*shared.FAMILIES, "flat"):
        mean = np.fromfile(folder / f"brms_{family}_mean.bin", "<f8")
        path = folder / f"brms_{family}_draws.bin"
        draws = shared.read(path, m) if path.exists() else None
        tool = "brms, flat" if family == "flat" else "brms"
        rows.append((family, tool, mean, draws, info[f"brms_{family}"]))
    return rows


def folders():
    parts, stan_cache = CACHE / "parts" / fingerprint(), CACHE / "parts" / "stan"
    for folder in (parts, stan_cache):
        folder.mkdir(parents=True, exist_ok=True)
    return parts, stan_cache


def one_split(name, r, f):
    parts, stan_cache = folders()
    done = parts / f"{name}-{r}-{f}.csv"
    if done.exists():
        return
    start, folder = time.time(), parts / f"{name}-{r}-{f}"
    split = shared.load(name, r, f)
    rows, lams = python_side(split, 2026)
    shared.write(split, folder, lams)
    rows += r_side(split, folder, stan_cache)
    cells = []
    for family, tool, mean, draws, extras in rows:
        if split.data.binary:
            pred = Chance(mean)
        else:
            mean = split.centre + split.scale * mean
            pred = Point(mean)
            if draws is not None:
                pred = Draws(mean, split.centre + split.scale * draws)
        cells.append(
            dict(data=name, repeat=r, fold=f, family=family, tool=tool)
            | score(split, pred)
            | extras
        )
    temp = done.with_suffix(".tmp")
    pd.DataFrame(cells).to_csv(temp, index=False)
    temp.rename(done)
    shutil.rmtree(folder)
    print(f"{name} repeat {r} fold {f}: {time.time() - start:.0f} s")


def launch(job):
    """One split in a process of its own.

    PyStan names a compiled model after the path of the Python that asks for it, and it
    leaves helper processes running, so a pool of workers would compile every model
    again, at the same moment, and might never finish.
    """
    command = [sys.executable, "-W", "ignore", __file__, "--one", *map(str, job)]
    done = subprocess.run(command, capture_output=True, text=True)
    last = (done.stdout.splitlines() or [f"{job}: kept from an earlier run"])[-1]
    print(done.stderr[-3000:] if done.returncode else last, flush=True)
    return done.returncode


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--data", nargs="*", default=list(LOADERS))
    parser.add_argument("--splits", type=int, default=shared.REPEATS * shared.FOLDS)
    parser.add_argument("--one", nargs=3, metavar=("DATA", "REPEAT", "FOLD"))
    args = parser.parse_args()
    if args.one:
        return one_split(args.one[0], *map(int, args.one[1:]))
    parts, _ = folders()
    jobs = [
        (d, *divmod(k, shared.FOLDS)) for k in range(args.splits) for d in args.data
    ]
    # one numeric and one binary split first, so that every model compiles once
    first = [(d, 0, 0) for d in dict.fromkeys((args.data[0], args.data[-1]))]
    with ThreadPoolExecutor(args.workers) as pool:
        failed = sum(pool.map(launch, first)) or sum(pool.map(launch, jobs))
    if failed:
        raise SystemExit("A split failed. Run this again to retry the missing ones.")
    if args.splits < shared.REPEATS * shared.FOLDS or set(args.data) != set(LOADERS):
        print("Partial run: the cache file is left as it was.")
        return
    cells = pd.concat(
        [pd.read_csv(parts / f"{d}-{r}-{f}.csv") for d, r, f in sorted(jobs)]
    )
    cells.to_csv(CACHE / "cells.csv", index=False, float_format="%.6g")
    print(f"{len(cells):,} cells")


if __name__ == "__main__":
    main()
