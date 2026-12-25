"""Run every method on every split and write the scores the post reads.

From the post's folder:

    ../../.venv-bayes-pays/bin/python src/run_benchmark.py --workers 6

Writes `cache/cells.csv` (one row per data set, split, training size and method) and
`cache/chances.csv.gz` (out-of-fold chances at the full training size, for the
calibration plot). A finished split is kept in `cache/parts/`, so an interrupted run
picks up where it stopped. The folder is named after the code and the data, so a change
to either starts again, as does `--fresh`.
"""

import os

for _name in ("VECLIB_MAXIMUM", "OPENBLAS_NUM", "OMP_NUM", "NUMBA_NUM"):
    os.environ[f"{_name}_THREADS"] = "1"

import argparse  # noqa: E402
import hashlib  # noqa: E402
import shutil  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from bayespay import evaluate, pipelines  # noqa: E402
from bayespay.data import LOADERS  # noqa: E402
from bayespay.penalised import K_TUNE, design  # noqa: E402
from bayespay.splits import make_folds, outer_splits  # noqa: E402
from joblib import Parallel, delayed  # noqa: E402

POST = Path(__file__).resolve().parents[1]
CACHE = POST / "cache"
REPEATS, FOLDS = 5, 5


def fingerprint():
    """A short name for the code and the data behind a result."""
    files = [Path(__file__), *POST.glob("src/bayespay/*.py"), *POST.glob("data/*.csv")]
    digest = hashlib.sha256()
    for f in sorted(files):
        digest.update(f.read_bytes())
    return digest.hexdigest()[:12]


class Baseline:
    """Ignore the predictors: the training mean and the training quantiles."""

    def __init__(self, y, m):
        self.y, self.mean = y, np.full(m, y.mean())

    def quantile(self, q):
        return np.full(len(self.mean), np.quantile(self.y, q))

    def interval(self, level):
        return self.quantile(0.5 - level / 2), self.quantile(0.5 + level / 2)


def methods(data, X, y, groups, folds, X_new, seed, full):
    """Yield (family, side, predictions, tuned fit) for one training set."""
    yield "none", "baseline", Baseline(y, len(X_new)), None
    for family in pipelines.FAMILIES:
        fit, pred = pipelines.predict_penalised(
            family, data, X, y, groups, folds, X_new, seed
        )
        yield family, "penalised", pred, fit
        if family == "tree":
            pred = pipelines.predict_bayes_tree(data, X, y, X_new, seed)
            yield family, "bayes", pred, None
            continue
        yield (
            family, "bayes",
            pipelines.predict_bayes(family, data, fit, X_new, False, seed, True), None,
        )  # fmt: skip
        blank = design(X, y, data.binary, data.quadratic)
        yield (
            family, "own",
            pipelines.predict_bayes(family, data, blank, X_new, True, seed, True), None,
        )  # fmt: skip
    if full:
        pred = pipelines.predict_bagged(data, X, y, groups, folds, X_new, seed)
        yield "tree", "bagged", pred, None
        for side, changes in pipelines.TREE_CHECKS.items():
            pred = pipelines.predict_bayes_tree(data, X, y, X_new, seed, **changes)
            yield "tree", side, pred, None


def one_split(parts, name, r, f):
    done = parts / f"{name}-{r}-{f}.csv"
    if done.exists():
        return
    start = time.time()
    data = LOADERS[name]()
    _, _, train, test = list(outer_splits(data, REPEATS, FOLDS))[r * FOLDS + f]
    y_test, cells = data.y[test], []
    chances = {"data": name, "repeat": r, "row": test, "y": y_test.astype(int)}
    for n in (*data.sizes, len(train)):
        rows, full = train[:n], n == len(train)
        X, y, groups = data.X[rows], data.y[rows], data.groups[rows]
        seed = int(np.random.SeedSequence([2026, r, f, n]).generate_state(1)[0])
        folds = make_folds(y, groups, K_TUNE, np.random.default_rng(seed), data.binary)
        for family, side, pred, fit in methods(
            data, X, y, groups, folds, data.X[test], seed, full
        ):
            oof = getattr(fit, "oof", None)
            cells.append(
                dict(
                    data=name,
                    repeat=r,
                    fold=f,
                    n=n,
                    full=full,
                    family=family,
                    side=side,
                )
                | evaluate.score(data, pred, y_test, oof, y)
                | {"rhat": getattr(pred, "rhat", np.nan)}
            )
            if full and data.binary:
                chances[f"{family}_{side}"] = pred.mean
    if data.binary:
        pd.DataFrame(chances).to_csv(parts / f"{name}-{r}-{f}.chances", index=False)
    temp = done.with_suffix(".tmp")
    pd.DataFrame(cells).to_csv(temp, index=False)
    temp.rename(done)
    print(f"{name} repeat {r} fold {f}: {time.time() - start:.0f} s", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--data", nargs="*", default=list(LOADERS))
    parser.add_argument("--splits", type=int, default=REPEATS * FOLDS)
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()
    parts = CACHE / "parts" / fingerprint()
    if args.fresh:
        shutil.rmtree(parts, ignore_errors=True)
    parts.mkdir(parents=True, exist_ok=True)
    jobs = [(d, *divmod(k, FOLDS)) for k in range(args.splits) for d in args.data]
    Parallel(args.workers)(delayed(one_split)(parts, *j) for j in jobs)
    if args.splits < REPEATS * FOLDS or set(args.data) != set(LOADERS):
        print("Partial run: the cache files are left as they were.")
        return
    done = [parts / f"{d}-{r}-{f}.csv" for d, r, f in sorted(jobs)]
    cells = pd.concat([pd.read_csv(p) for p in done])
    cells.to_csv(CACHE / "cells.csv", index=False, float_format="%.6g")
    chances = [p.with_suffix(".chances") for p in done]
    chances = pd.concat([pd.read_csv(p) for p in chances if p.exists()])
    # fixed decimals: significant digits would round chances near 1 up to 1
    chances.to_csv(CACHE / "chances.csv.gz", index=False, float_format="%.8f")
    print(f"{len(cells):,} cells, {len(chances):,} rows of chances")


if __name__ == "__main__":
    main()
