"""Single-threaded timings for the triangle-code post: k-means, distances, encoders.

The sweep (run_experiments.py) times its cells while six of them run at once,
which is fine for comparing encodings within a cell and poor for absolute
cost. This script times one thing at a time, on one thread, so the runtime
table measures the O(N K d) arithmetic and not contention:

    k-means fit        Lloyd iterations on the training split, O(N K d) each
    distances          z = ||x - c||, one (n_test, d) x (d, K) matrix product
    onehot / triangle / triangle_median / rbf / row_l2 / col_z
                       the step from z (or f) to the code, O(n_test K)

Each encoder time is the median of REPEATS runs. Data, splits and the
preprocessing come from run_experiments.py (prep = standardize, seed 0), so the
codebooks are the sweep's own.

    .venv-replearn/bin/python posts/kmeans-triangle-codes/src/time_encoders.py

Writes cache/timing.csv.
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

import csv  # noqa: E402
import platform  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402
from threadpoolctl import threadpool_limits  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "src"))

import run_experiments as R  # noqa: E402
import triangle as T  # noqa: E402

REPEATS = 5
PREP = "standardize"
SEED = 0


def median_time(fn, repeats=REPEATS):
    out, times = None, []
    for _ in range(repeats):
        t0 = time.perf_counter()
        out = fn()
        times.append(time.perf_counter() - t0)
    return out, float(np.median(times))


def cpu_name():
    try:
        return subprocess.run(
            ["sysctl", "-n", "machdep.cpu.brand_string"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return platform.processor()


def main():
    rows = []
    with threadpool_limits(limits=1):
        for ds in R.DATASETS:
            Xtr, _ytr, Xte, _yte, _eps = R.prepped(ds, PREP, SEED)
            for K in R.KS:
                t0 = time.perf_counter()
                km = KMeans(
                    n_clusters=K,
                    init="k-means++",
                    n_init=1,
                    max_iter=R.KMEANS_MAX_ITER,
                    random_state=SEED,
                ).fit(Xtr)
                kmeans_s = time.perf_counter() - t0
                C = km.cluster_centers_
                Ztr = T.distances(Xtr, C)
                Z, dist_s = median_time(lambda: T.distances(Xte, C))
                F = T.triangle(Z)
                cz = T.ColumnZ().fit(T.triangle(Ztr))
                # held-out rows, here the test split against this codebook (the
                # sweep uses validation rows against its tuning codebook): at
                # large K most training rows are their own centroid, median 0
                sigma = T.sigma_for(Z)
                assert sigma > 0, sigma
                _, one_s = median_time(lambda: T.onehot(Z))
                _, tri_s = median_time(lambda: T.triangle(Z))
                _, med_s = median_time(lambda: T.triangle_median(Z))
                _, rbf_s = median_time(lambda: T.rbf(Z, sigma))
                _, l2_s = median_time(lambda: T.row_l2(F))
                _, cz_s = median_time(lambda: cz.transform(F))
                rows.append(
                    {
                        "dataset": ds,
                        "prep": PREP,
                        "seed": SEED,
                        "K": K,
                        "n_train": Xtr.shape[0],
                        "n_test": Xte.shape[0],
                        "d": Xtr.shape[1],
                        "kmeans_s": round(kmeans_s, 5),
                        "kmeans_iter": int(km.n_iter_),
                        "distances_s": round(dist_s, 6),
                        "onehot_s": round(one_s, 6),
                        "triangle_s": round(tri_s, 6),
                        "triangle_median_s": round(med_s, 6),
                        "rbf_s": round(rbf_s, 6),
                        "row_l2_s": round(l2_s, 6),
                        "col_z_s": round(cz_s, 6),
                    }
                )
                print(
                    f"{ds} K={K}: kmeans {kmeans_s:.2f}s ({km.n_iter_} it), "
                    f"dist {dist_s * 1e3:.1f} ms, tri {tri_s * 1e3:.2f} ms, "
                    f"median {med_s * 1e3:.2f} ms",
                    flush=True,
                )
    out = HERE / "cache" / "timing.csv"
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (HERE / "cache" / "timing_machine.txt").write_text(
        f"{cpu_name()}; {platform.platform()}; numpy {np.__version__}; one thread\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
