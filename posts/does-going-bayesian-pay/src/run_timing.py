"""CPU seconds from training rows to decisions, one method at a time on one core.

From the post's folder, on a machine that is doing as little else as possible:

    caffeinate -i ../../.venv-bayes-pays/bin/python src/run_timing.py

Writes `cache/timing.csv`, the fastest of `PASSES` passes for each split and method:
other work on the machine can only slow a pass down. `point` stops when the prediction behind the RMSE or the
log loss exists. `decide` runs on until a decision can be taken: for a numeric target
the penalised side still needs its conformal bounds, while the Bayesian side already
has them. Each side pays for everything it uses, so a Bayesian model that borrows the
tuned penalty is charged for the tuning too.
"""

import os

for _name in ("VECLIB_MAXIMUM", "OPENBLAS_NUM", "OMP_NUM", "NUMBA_NUM"):
    os.environ[f"{_name}_THREADS"] = "1"

import warnings  # noqa: E402
from pathlib import Path  # noqa: E402
from time import process_time  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from bayespay import pipelines  # noqa: E402
from bayespay.data import LOADERS  # noqa: E402
from bayespay.penalised import K_TUNE, Bagged, design  # noqa: E402
from bayespay.splits import make_folds, outer_splits  # noqa: E402

CACHE = Path(__file__).resolve().parents[1] / "cache"
PASSES = 2
KEYS = ["data", "fold", "family", "side"]


def clock(run):
    start = process_time()
    out = run()
    return out, process_time() - start


def time_split(data, rows, test):
    """Yield (family, side, point, decide) for one training set."""
    X, y, g, X_new = data.X[rows], data.y[rows], data.groups[rows], data.X[test]
    folds = make_folds(y, g, K_TUNE, np.random.default_rng(0), data.binary)

    def use(pred):  # what the decision and the interval read
        return pred if data.binary else (pred.quantile(10 / 11), pred.interval(0.9))

    for family in pipelines.FAMILIES:
        fit, tuning = clock(
            lambda family=family: pipelines.fit_penalised(family, data, X, y, folds)
        )
        _, predicting = clock(lambda fit=fit: fit.predict(X_new))
        point = tuning + predicting
        decide = point
        if not data.binary:

            def refit(X, y, folds, family=family):
                return pipelines.fit_penalised(family, data, X, y, folds)

            _, bounds = clock(
                lambda refit=refit: use(
                    pipelines.conformal(refit, data, X, y, g, folds, X_new, None, 0)
                )
            )
            decide += bounds
        yield family, "penalised", point, decide
        if family == "tree":
            _, s = clock(
                lambda: use(pipelines.predict_bayes_tree(data, X, y, X_new, 0))
            )
            yield family, "bayes", s, s
            continue
        _, s = clock(
            lambda family=family, fit=fit: use(
                pipelines.predict_bayes(family, data, fit, X_new, False, 0)
            )
        )
        yield family, "bayes", tuning + s, tuning + s

        def alone(family=family):
            blank = design(X, y, data.binary, data.quadratic)
            return use(pipelines.predict_bayes(family, data, blank, X_new, True, 0))

        _, s = clock(alone)
        yield family, "own", s, s
    _, point = clock(lambda: Bagged(X, y, data.binary, 0).predict(X_new))
    _, decide = clock(
        lambda: (
            pipelines.predict_bagged(data, X, y, g, folds, X_new, 0)
            if data.binary
            else use(pipelines.predict_bagged(data, X, y, g, folds, X_new, 0))
        )
    )
    yield "tree", "bagged", point, decide


def main():
    warnings.simplefilter("ignore")
    rows, sets = [], {name: load() for name, load in LOADERS.items()}
    for data in sets.values():  # compile first, unmeasured
        _, _, train, test = next(outer_splits(data, 1, 5))
        list(time_split(data, train[:60], test))
    for k in range(PASSES):
        for name, data in sets.items():
            for _, f, train, test in outer_splits(data, 1, 5):
                for family, side, point, decide in time_split(data, train, test):
                    rows.append((name, f, family, side, k, point, decide))
        print(f"pass {k + 1} of {PASSES} done", flush=True)
    runs = pd.DataFrame(rows, columns=[*KEYS, "pass", "point", "decide"])
    wide = runs.pivot(index=KEYS, columns="pass", values="decide")
    print("slowest over fastest pass, by cell:")
    print((wide.max(axis=1) / wide.min(axis=1)).describe().round(2).to_string())
    best = runs.groupby(KEYS, sort=False)[["point", "decide"]].min()
    print(best.groupby(["data", "family", "side"]).median().round(2).to_string())
    best.reset_index().to_csv(CACHE / "timing.csv", index=False, float_format="%.4g")


if __name__ == "__main__":
    main()
