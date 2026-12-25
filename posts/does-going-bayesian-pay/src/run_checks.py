"""Two side checks behind the post's claims, written to `cache/checks.json`.

From the post's folder:

    ../../.venv-bayes-pays/bin/python src/run_checks.py --workers 6

- `mix`: why Bayesian intervals miss too often on concrete. Test errors within one mix
  are correlated, and coverage recovers when mixes may sit on both sides of a split.
- `seed_noise`: how far a Bayesian score moves when only the sampler's seed changes,
  as a percentage of the score, on five splits at the full training size.
"""

import os

for _name in ("VECLIB_MAXIMUM", "OPENBLAS_NUM", "OMP_NUM", "NUMBA_NUM"):
    os.environ[f"{_name}_THREADS"] = "1"

import argparse  # noqa: E402
import dataclasses  # noqa: E402
import json  # noqa: E402
import warnings  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from bayespay import evaluate, pipelines  # noqa: E402
from bayespay.data import LOADERS  # noqa: E402
from bayespay.penalised import K_TUNE  # noqa: E402
from bayespay.splits import make_folds, outer_splits  # noqa: E402
from joblib import Parallel, delayed  # noqa: E402

CACHE = Path(__file__).resolve().parents[1] / "cache"
SEEDS = 5


def within_group_correlation(e, group):
    """One-way ANOVA estimate of the correlation between two errors of one group."""
    _, g, n = np.unique(group, return_inverse=True, return_counts=True)
    mean = np.bincount(g, e) / n
    k, total = len(n), len(e)
    between = (n * (mean - e.mean()) ** 2).sum() / (k - 1)
    within = ((e - mean[g]) ** 2).sum() / (total - k)
    size = (total - (n**2).sum() / total) / (k - 1)
    return (between - within) / (between + (size - 1) * within)


def mix_check(share_mixes):
    """Bayesian ridge on concrete, with whole mixes held out or with rows held out."""
    data = LOADERS["concrete"]()
    mixes = data.groups
    if share_mixes:
        data = dataclasses.replace(data, groups=np.arange(len(data.y)))
    inside, errors, groups = [], [], []
    for r, f, train, test in outer_splits(data, 10, 5):
        X, y = data.X[train], data.y[train]
        rng = np.random.default_rng([r, f])
        folds = make_folds(y, data.groups[train], K_TUNE, rng, False)
        fit = pipelines.fit_penalised("L2", data, X, y, folds)
        pred = pipelines.predict_bayes("L2", data, fit, data.X[test], False, 0)
        lo, hi = pred.interval(0.9)
        inside.append(((lo <= data.y[test]) & (data.y[test] <= hi)).mean())
        errors.append(data.y[test] - pred.mean)
        groups.append(mixes[test] + 1000 * len(groups))
    corr = within_group_correlation(np.concatenate(errors), np.concatenate(groups))
    return {"coverage": float(np.mean(inside)), "correlation": float(corr)}


def seed_noise(name, f):
    warnings.simplefilter("ignore")
    data = LOADERS[name]()
    _, _, train, test = list(outer_splits(data, 1, 5))[f]
    X, y, X_new = data.X[train], data.y[train], data.X[test]
    rng = np.random.default_rng(0)
    folds = make_folds(y, data.groups[train], K_TUNE, rng, data.binary)
    out = {}
    for family in pipelines.FAMILIES:
        if family == "tree":

            def run(seed):
                return pipelines.predict_bayes_tree(data, X, y, X_new, seed)
        else:
            fit = pipelines.fit_penalised(family, data, X, y, folds)

            def run(seed, family=family, fit=fit):
                return pipelines.predict_bayes(family, data, fit, X_new, False, seed)

        s = [evaluate.score(data, run(k), data.y[test])["score"] for k in range(SEEDS)]
        out[family] = 100 * np.std(s, ddof=1) / np.mean(s)
    return name, out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=6)
    pool = Parallel(parser.parse_args().workers)
    apart, shared = pool(delayed(mix_check)(s) for s in (False, True))
    noise = pool(delayed(seed_noise)(d, f) for d in LOADERS for f in range(5))
    percent = {
        family: {
            d: round(
                float(np.sqrt(np.mean([o[family] ** 2 for n, o in noise if n == d]))), 3
            )
            for d in LOADERS
        }
        for family in pipelines.FAMILIES
    }
    out = {"mix": {"apart": apart, "shared": shared}, "seed_noise_percent": percent}
    (CACHE / "checks.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
