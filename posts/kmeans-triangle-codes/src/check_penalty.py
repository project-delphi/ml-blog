"""Two checks on the sweep, for the post-code normalization section.

1. Which fits hit lbfgs's iteration cap on Fashion-MNIST (standardize)?
   Re-run the sweep's own cells and record, for every fit, the encoding, C,
   and whether it converged. `run_cell` fits its encodings in a fixed order,
   six calls each (five C values and one refit), then 16 for the RBF code.
   The order is ORDER below.

2. Is column z-scoring's gain on Letter (raw inputs) a matter of the penalty's
   strength? For a linear model with an intercept, z-scoring changes only the
   penalty, from lambda sum_k w_k^2 to lambda sum_k s_k^2 w_k^2, the solver's
   path and the zeros. Fit triangle and triangle+col_z at every C of a
   half-decade grid and score the test split at each: the best of those is an
   upper bound on what tuning C can reach. If the raw code's bound still trails,
   no single C reproduces the per-column penalty.

    .venv-replearn/bin/python posts/kmeans-triangle-codes/src/check_penalty.py [convergence] [penalty]

With no arguments it runs both. Writes cache/convergence_check.csv and
cache/penalty_check.csv.
"""

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402
import warnings  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402
from sklearn.exceptions import ConvergenceWarning  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "src"))

import run_experiments as R  # noqa: E402
import triangle as T  # noqa: E402

TUNED = [
    "onehot",
    "triangle",
    "triangle+row_l2",
    "triangle_median",
    "input+onehot",
    "input+triangle",
    "triangle+col_z",
]
ORDER = [name for name in TUNED for _ in range(6)] + ["rbf"] * 16
C_FINE = {
    "triangle": 10.0 ** np.arange(0.0, 5.01, 0.5),
    "triangle+col_z": 10.0 ** np.arange(-1.0, 3.01, 0.5),
}


def convergence_cell(args):
    """Re-run one sweep cell, logging every fit's encoding, C and convergence."""
    dataset, prep, K, seed = args
    log = []
    real_fit = R._fit_lr

    def logging_fit(C, seed_, F, y):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ConvergenceWarning)
            clf = R._lr(C, seed_).fit(F, y)
        log.append(
            {
                "C": C,
                "converged": not R.stopped_at_cap(caught),
                "n_iter": int(np.max(clf.n_iter_)),
            }
        )
        return clf

    R._fit_lr = logging_fit
    try:
        rows = R.run_cell(dataset, prep, K, seed)
    finally:
        R._fit_lr = real_fit
    assert len(log) == len(ORDER), (len(log), len(ORDER))
    acc = {r["encoding"]: r["test_acc"] for r in rows}
    for i, entry in enumerate(log):
        entry.update(
            {
                "dataset": dataset,
                "prep": prep,
                "K": K,
                "seed": seed,
                "encoding": ORDER[i],
                "final_refit": (i % 6 == 5)
                if i < 6 * len(TUNED)
                else i == len(ORDER) - 1,
                "sweep_test_acc_rerun": acc[ORDER[i]],
            }
        )
    return log


def penalty_cell(args):
    """Test accuracy of one code on Letter/raw at one C, fitted on the full
    training split. The best over the grid bounds what tuning C can reach.
    """
    K, seed, name, C = args
    Xtr, ytr, Xte, yte, _ = R.prepped("letter", "raw", seed)
    km = KMeans(
        n_clusters=K,
        init="k-means++",
        n_init=1,
        max_iter=R.KMEANS_MAX_ITER,
        random_state=seed,
    ).fit(Xtr)
    Ftr = T.triangle(T.distances(Xtr, km.cluster_centers_))
    Fte = T.triangle(T.distances(Xte, km.cluster_centers_))
    if name == "triangle+col_z":
        cz = T.ColumnZ().fit(Ftr)
        Ftr, Fte = cz.transform(Ftr), cz.transform(Fte)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        clf = R._lr(C, seed).fit(Ftr, ytr)
    return {
        "dataset": "letter",
        "prep": "raw",
        "K": K,
        "seed": seed,
        "encoding": name,
        "C": C,
        "test_acc": float(clf.score(Fte, yte)),
        "converged": not R.stopped_at_cap(caught),
        "n_iter": int(np.max(clf.n_iter_)),
    }


def main(checks):
    conv_tasks = [("fmnist", "standardize", K, 0) for K in R.KS]
    pen_tasks = [
        (K, s, name, float(C))
        for K in (200, 400, 800)
        for s in R.SEEDS["letter"]
        for name, grid in C_FINE.items()
        for C in grid
    ]
    with ProcessPoolExecutor(max_workers=6) as ex:
        if "convergence" in checks:
            conv = [
                row for rows in ex.map(convergence_cell, conv_tasks) for row in rows
            ]
            pd.DataFrame(conv).to_csv(
                HERE / "cache" / "convergence_check.csv", index=False
            )
            print("wrote convergence_check.csv")
        if "penalty" in checks:
            pen = list(ex.map(penalty_cell, pen_tasks))
            pd.DataFrame(pen).to_csv(HERE / "cache" / "penalty_check.csv", index=False)
            print("wrote penalty_check.csv")


if __name__ == "__main__":
    main(sys.argv[1:] or ["convergence", "penalty"])
