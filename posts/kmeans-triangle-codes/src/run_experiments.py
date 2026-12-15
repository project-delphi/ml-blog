"""The sweep behind "Triangle codes": k-means codes under eight encodings.

For every (dataset, upstream preprocessing, K, seed) it fits a k-means
codebook, reads every encoding off the same distance matrix

    z_k = ||x - c_k||_2,   mu(z) = (1/K) sum_k z_k,

and scores a multinomial logistic regression on the resulting codes:

    onehot            h_k(x) = 1 if k = argmin_j z_j else 0
    triangle          f_k(x) = max(0, mu(z) - z_k)
    triangle_median   max(0, m(z) - z_k), m(z) the median of the row
    triangle+row_l2   f / ||f||_2 per row
    triangle+col_z    (f - mean_train) / std_train per column
    input+onehot      [x, h]: the preprocessed inputs with the one-hot code beside them
    input+triangle    [x, f]: the same with the triangle code
    rbf               exp(-z_k^2 / (2 sigma^2)), sigma = s * median nearest-centroid
                      distance of the validation rows

A `linear` row is the baseline: the same classifier on the preprocessed inputs
with no codes at all.

Nothing is chosen on the test split. Each cell carves a stratified 20%
validation split out of its training split and fits a tuning codebook on the
other 80% alone, so the validation rows are as unseen as the test rows. It picks
C (and s for RBF) on the validation codes, then fits a second codebook on the
whole training split, refits the classifier with that value, and scores the
test split.

    .venv-replearn/bin/python posts/kmeans-triangle-codes/src/run_experiments.py
    ... --workers 6 > posts/kmeans-triangle-codes/cache/sweep.log   # parallel cells
    ... --cell fmnist:standardize:800:0   # time one cell, print it, write nothing

The log's running count of fits that stopped at lbfgs's iteration cap is the
only per-cell record of them; meta.json keeps the total.

The committed cache/results.csv, meta.json and sweep.log came from this script
at commit 94f3ce2e. Later edits change only messages, comments and guards that
the cached data never trips (sweep.log still says "rows" where it now says
"cells"), so a rerun reproduces the numbers.

Resumable: a cell whose rows are already in cache/results.csv is skipped. A
resumed run does not write meta.json, whose unconverged count would cover only
that run; start from an empty results.csv for a complete meta.json and log.
"""

# ruff: noqa: E402  (the thread limits below must be set before numpy loads)
import os

# One BLAS thread per worker: the parallelism is across cells, and without this
# sklearn's k-means OpenMP loop and BLAS both grab every core in every worker.
for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import csv
import json
import platform
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.datasets import load_digits
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_info, threadpool_limits

HERE = Path(__file__).resolve().parents[1]  # posts/kmeans-triangle-codes
SRC = HERE / "src"
DATA = HERE / "data"
CACHE = HERE / "cache"
sys.path.insert(0, str(SRC))

import triangle as T  # noqa: E402

DATASETS = ("digits", "letter", "fmnist")
PREPS = ("raw", "standardize", "zca")
KS = (25, 50, 100, 200, 400, 800)
SEEDS = {"digits": (0, 1, 2, 3, 4), "letter": (0, 1, 2), "fmnist": (0, 1, 2)}
C_GRID = (0.01, 0.1, 1.0, 10.0, 100.0)
RBF_SCALES = (0.5, 1.0, 2.0)
KMEANS_MAX_ITER = 300
LR_MAX_ITER = 3000
VAL_FRAC = 0.2

# Fashion-MNIST sizes. The protocol asks for 12000 train / 5000 test drawn from
# the canonical 60000/10000 split; these are the knobs to turn first if the
# budget forces a cut (never K or the seed count). `CUTS` records what was cut.
FMNIST_TRAIN = 12000
FMNIST_TEST = 5000
CUTS = []

FIELDS = [
    "dataset",
    "prep",
    "K",
    "encoding",
    "seed",
    "n_train",
    "n_test",
    "d",
    "C",
    "rbf_scale",
    "val_acc",
    "test_acc",
    "nnz_frac",
    "active_frac",
    "active_count_mean",
    "active_count_min",
    "active_count_max",
    "l1_mean",
    "rel_contrast",
    "kmeans_s",
    "encode_s",
    "clf_s",
]

# --------------------------------------------------------------------- data
_RAW = {}
_PREP = {}


def _raw_splits(dataset, seed):
    """(X_pool_train, y_pool_train, X_test, y_test) in the data's own units."""
    key = (dataset, seed)
    if key in _RAW:
        return _RAW[key]
    if dataset == "digits":
        d = load_digits()
        X = d.data.astype(np.float32)
        y = d.target.astype(np.int64)
        Xtr, Xte, ytr, yte = train_test_split(
            X, y, test_size=0.3, stratify=y, random_state=seed
        )
    elif dataset == "letter":
        d = np.load(DATA / "letter.npz")
        X = d["X"].astype(np.float32)
        y = d["y"].astype(np.int64)
        Xtr, Xte, ytr, yte = train_test_split(
            X, y, train_size=16000, test_size=4000, stratify=y, random_state=seed
        )
    elif dataset == "fmnist":
        d = np.load(DATA / "fmnist.npz")
        X = d["X"].astype(np.float32)
        y = d["y"].astype(np.int64)
        pool_X, pool_y = X[:60000], y[:60000]
        test_X, test_y = X[60000:], y[60000:]
        Xtr, _, ytr, _ = train_test_split(
            pool_X, pool_y, train_size=FMNIST_TRAIN, stratify=pool_y, random_state=seed
        )
        Xte, _, yte, _ = train_test_split(
            test_X, test_y, train_size=FMNIST_TEST, stratify=test_y, random_state=seed
        )
    else:
        raise ValueError(dataset)
    out = (
        np.ascontiguousarray(Xtr),
        np.ascontiguousarray(ytr),
        np.ascontiguousarray(Xte),
        np.ascontiguousarray(yte),
    )
    _RAW.clear()  # one seed's arrays at a time: fmnist is 40 MB a copy
    _RAW[key] = out
    return out


def _zca_fit(Xtr):
    """W = V diag(1/sqrt(lambda + eps)) V^T with eps = 0.1 * mean(lambda)."""
    mean = Xtr.mean(axis=0)
    Xc = Xtr - mean
    cov = (Xc.T @ Xc) / (Xtr.shape[0] - 1)
    lam, V = np.linalg.eigh(cov)
    eps = 0.1 * float(lam.mean())
    W = (V * (1.0 / np.sqrt(lam + eps))) @ V.T
    return mean, W, eps


# Full-scale value of each dataset's features: digit pixels are counts 0-16,
# Letter's attributes are integers 0-15, Fashion-MNIST pixels are 0-255.
# Dividing by one constant per dataset leaves every distance ratio, hence the
# k-means solution and the codes, unchanged up to that constant (k-means++ and
# sklearn's relative tolerance are scale-free, and so is ZCA with eps relative
# to the mean eigenvalue). It keeps lbfgs well conditioned on the `raw` inputs,
# which at 0-255 hit the iteration cap and would compare solvers, not codes.
FULL_SCALE = {"digits": 16.0, "letter": 15.0, "fmnist": 255.0}


def prepped(dataset, prep, seed):
    """Preprocessed (Xtr, ytr, Xte, yte); every transform is fitted on train only.

    `raw` is the inputs divided by the dataset's full-scale constant: one number
    for every feature, so no feature is reweighted against another.
    """
    key = (dataset, prep, seed)
    if key in _PREP:
        return _PREP[key]
    Xtr, ytr, Xte, yte = _raw_splits(dataset, seed)
    Xtr = (Xtr / FULL_SCALE[dataset]).astype(np.float32)
    Xte = (Xte / FULL_SCALE[dataset]).astype(np.float32)
    eps = None
    if prep == "raw":
        A, B = Xtr, Xte
    elif prep == "standardize":
        sc = StandardScaler().fit(Xtr)
        A = sc.transform(Xtr).astype(np.float32)
        B = sc.transform(Xte).astype(np.float32)
    elif prep == "zca":
        mean, W, eps = _zca_fit(Xtr.astype(np.float64))
        A = ((Xtr - mean) @ W).astype(np.float32)
        B = ((Xte - mean) @ W).astype(np.float32)
    else:
        raise ValueError(prep)
    out = (np.ascontiguousarray(A), ytr, np.ascontiguousarray(B), yte, eps)
    _PREP.clear()
    _PREP[key] = out
    return out


# ------------------------------------------------------------------ fitting
def _lr(C, seed):
    return LogisticRegression(C=C, max_iter=LR_MAX_ITER, random_state=seed)


# lbfgs can stop at the iteration cap on a large code matrix, which is worth
# knowing about rather than hiding, but the warning is printed once per fit.
# Count it instead: `unconverged_fits` in cache/meta.json.
_UNCONV = [0]


def stopped_at_cap(caught):
    """True if a fit's recorded warnings include lbfgs's ConvergenceWarning.

    Other warnings (a RuntimeWarning from a matmul, say) are not a stopped fit.
    """
    return any(issubclass(w.category, ConvergenceWarning) for w in caught)


def _fit_lr(C, seed, F, y):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        clf = _lr(C, seed).fit(F, y)
    if stopped_at_cap(caught):
        _UNCONV[0] += 1
    return clf


def _tune(
    Ftr_tune, ytr_tune, Fval, yval, Ftr_full, ytr_full, Fte, yte, candidates, seed
):
    """Pick the candidate with the best validation accuracy, then refit on all
    of the training split and score the test split.
    """
    best = None
    for cand in candidates:
        clf = _fit_lr(cand, seed, Ftr_tune, ytr_tune)
        acc = float(clf.score(Fval, yval))
        if best is None or acc > best[1]:
            best = (cand, acc)
    cand, val_acc = best
    t0 = time.perf_counter()
    clf = _fit_lr(cand, seed, Ftr_full, ytr_full)
    clf_s = time.perf_counter() - t0
    return cand, val_acc, float(clf.score(Fte, yte)), clf_s


def _active_stats(Z, threshold="mean"):
    """a(x) = #{k : z_k < t} for t the mean or the median of the row."""
    t = T.mu(Z) if threshold == "mean" else T.median(Z)
    a = np.count_nonzero(Z < t, axis=1)
    return {
        "active_frac": float(a.sum() / Z.size),
        "active_count_mean": float(a.mean()),
        "active_count_min": int(a.min()),
        "active_count_max": int(a.max()),
    }


def _rel_contrast(Z):
    lo = Z.min(axis=1)
    hi = Z.max(axis=1)
    # A test row that coincides with a centroid has lo = 0; leave it out
    # rather than let one inf decide the mean.
    # float32 distances leave a small residue rather than an exact 0, so
    # compare against the row's own scale.
    keep = lo > 1e-3 * hi
    return float(np.mean((hi[keep] - lo[keep]) / lo[keep]))


def _kmeans(X, K, seed):
    return KMeans(
        n_clusters=K,
        init="k-means++",
        n_init=1,
        max_iter=KMEANS_MAX_ITER,
        random_state=seed,
    ).fit(X)


def run_cell(dataset, prep, K, seed, out_rows=None):
    """One (dataset, prep, K, seed) cell: two codebooks, eight encodings.

    Hyperparameters are chosen on a validation split, and the validation rows
    must be as unseen by the codebook as the test rows are. So a tuning codebook
    is fitted on the tuning rows alone and every validation code is read off it;
    the chosen settings are then refitted with a codebook on the whole training
    split, which also encodes the test split. Without the split, at large K a
    validation row can sit in a cluster of its own, and its one-hot column has
    no training rows to learn a weight from.
    """
    Xtr, ytr, Xte, yte, _eps = prepped(dataset, prep, seed)
    n_train, d = Xtr.shape
    n_test = Xte.shape[0]

    idx = np.arange(n_train)
    tr_idx, val_idx = train_test_split(
        idx, test_size=VAL_FRAC, stratify=ytr, random_state=seed
    )
    y_tune, y_val = ytr[tr_idx], ytr[val_idx]

    C_tune = _kmeans(Xtr[tr_idx], K, seed).cluster_centers_
    Z_tune = T.distances(Xtr[tr_idx], C_tune)
    Z_val = T.distances(Xtr[val_idx], C_tune)

    t0 = time.perf_counter()
    km = _kmeans(Xtr, K, seed)
    kmeans_s = time.perf_counter() - t0
    C = km.cluster_centers_
    Ztr = T.distances(Xtr, C)
    Zte = T.distances(Xte, C)

    # Sigma for the RBF code: median nearest-centroid distance of the validation
    # rows, which the tuning codebook never saw, so it measures how far an unseen
    # point sits from its centroid, as a test point does. A training point's own
    # distance is no use at large K: most of them are their own centroid, and
    # the median is 0. The same sigma serves tuning and the final refit.
    sig = T.sigma_for(Z_val)
    assert sig > 0, (dataset, prep, K, seed)

    base = {
        "dataset": dataset,
        "prep": prep,
        "K": K,
        "seed": seed,
        "n_train": n_train,
        "n_test": n_test,
        "d": d,
        "kmeans_s": round(kmeans_s, 4),
        "rel_contrast": round(_rel_contrast(Zte), 6),
    }

    # Each encoding's incremental step on the test split, timed separately:
    # distances() above is shared by all of them and is not charged twice, and
    # an encoding built on another (row L2 and column z on the triangle code,
    # [x, h] and [x, f] on their code) is charged only for its own last step.
    def timed(fn):
        t = time.perf_counter()
        out = fn()
        return out, time.perf_counter() - t

    Ftr = T.triangle(Ztr)
    Fte, enc_tri = timed(lambda: T.triangle(Zte))
    F_tune, F_val = T.triangle(Z_tune), T.triangle(Z_val)
    H_test, enc_one = timed(lambda: T.onehot(Zte))
    Rte, enc_row = timed(lambda: T.row_l2(Fte))
    Gte, enc_med = timed(lambda: T.triangle_median(Zte))
    act_mean = _active_stats(Zte, "mean")
    act_med = _active_stats(Zte, "median")

    # name, (tuning rows, validation rows, full training split, test split)
    variants = [
        (
            "onehot",
            (T.onehot(Z_tune), T.onehot(Z_val), T.onehot(Ztr), H_test),
            None,
            enc_one,
        ),
        ("triangle", (F_tune, F_val, Ftr, Fte), act_mean, enc_tri),
        (
            "triangle+row_l2",
            (T.row_l2(F_tune), T.row_l2(F_val), T.row_l2(Ftr), Rte),
            act_mean,
            enc_row,
        ),
        (
            "triangle_median",
            (
                T.triangle_median(Z_tune),
                T.triangle_median(Z_val),
                T.triangle_median(Ztr),
                Gte,
            ),
            act_med,
            enc_med,
        ),
    ]

    # The code beside the inputs, not instead of them: [x, h] and [x, f], with one
    # penalty over both blocks. Every row of each matrix is the same row of x.
    def beside(codes):
        inputs = (Xtr[tr_idx], Xtr[val_idx], Xtr, Xte)
        return tuple(np.hstack([x, c]) for x, c in zip(inputs, codes))

    variants += [
        (
            "input+onehot",
            beside(variants[0][1]),
            None,
            enc_one,
        ),
        (
            "input+triangle",
            beside(variants[1][1]),
            None,
            enc_tri,
        ),
    ]

    def code_row(name, best_c, val_acc, test_acc, clf_s, B, active, enc_s):
        row = dict(
            base,
            encoding=name,
            C=best_c,
            rbf_scale="",
            val_acc=round(val_acc, 6),
            test_acc=round(test_acc, 6),
            nnz_frac=round(float(np.count_nonzero(B) / B.size), 6),
            encode_s=round(enc_s, 4),
            clf_s=round(clf_s, 4),
        )
        if active is not None:
            row.update(
                {
                    k: (round(v, 6) if isinstance(v, float) else v)
                    for k, v in active.items()
                }
            )
            # the mass of the code that was scored, after any normalization
            row["l1_mean"] = round(float(np.abs(B).sum(axis=1).mean()), 6)
        return row

    rows = []
    for name, (A_tune, A_val, A, B), active, enc_s in variants:
        best_c, val_acc, test_acc, clf_s = _tune(
            A_tune, y_tune, A_val, y_val, A, ytr, B, yte, list(C_GRID), seed
        )
        rows.append(code_row(name, best_c, val_acc, test_acc, clf_s, B, active, enc_s))

    # triangle + column z: each standardizer is fitted on the rows its model is
    # fitted on, so the validation codes never see the validation rows' statistics.
    cz_tune = T.ColumnZ().fit(F_tune)
    cz_full = T.ColumnZ().fit(Ftr)
    Fte_cz, enc_colz = timed(lambda: cz_full.transform(Fte))
    best_c, val_acc, test_acc, clf_s = _tune(
        cz_tune.transform(F_tune),
        y_tune,
        cz_tune.transform(F_val),
        y_val,
        cz_full.transform(Ftr),
        ytr,
        Fte_cz,
        yte,
        list(C_GRID),
        seed,
    )
    rows.append(
        code_row(
            "triangle+col_z",
            best_c,
            val_acc,
            test_acc,
            clf_s,
            Fte_cz,
            act_mean,
            enc_colz,
        )
    )

    # RBF: sigma scale s and C chosen jointly on the validation split.
    best = None
    for s in RBF_SCALES:
        A_tune = T.rbf(Z_tune, s * sig)
        A_val = T.rbf(Z_val, s * sig)
        for c in C_GRID:
            acc = float(_fit_lr(c, seed, A_tune, y_tune).score(A_val, y_val))
            if best is None or acc > best[1]:
                best = ((s, c), acc)
    (s_best, c_best), val_acc = best
    B_full, enc_rbf = timed(lambda: T.rbf(Zte, s_best * sig))
    A_full = T.rbf(Ztr, s_best * sig)
    t0 = time.perf_counter()
    clf = _fit_lr(c_best, seed, A_full, ytr)
    clf_s = time.perf_counter() - t0
    test_acc = float(clf.score(B_full, yte))
    rows.append(
        dict(
            base,
            encoding="rbf",
            C=c_best,
            rbf_scale=s_best,
            val_acc=round(val_acc, 6),
            test_acc=round(test_acc, 6),
            nnz_frac=round(float(np.count_nonzero(B_full) / B_full.size), 6),
            encode_s=round(enc_rbf, 4),
            clf_s=round(clf_s, 4),
        )
    )

    if out_rows is not None:
        out_rows.extend(rows)
    return rows


def run_linear(dataset, prep, seed):
    """Baseline: logistic regression on the preprocessed inputs, no codes."""
    Xtr, ytr, Xte, yte, _eps = prepped(dataset, prep, seed)
    idx = np.arange(Xtr.shape[0])
    tr_idx, val_idx = train_test_split(
        idx, test_size=VAL_FRAC, stratify=ytr, random_state=seed
    )
    best_c, val_acc, test_acc, clf_s = _tune(
        Xtr[tr_idx],
        ytr[tr_idx],
        Xtr[val_idx],
        ytr[val_idx],
        Xtr,
        ytr,
        Xte,
        yte,
        list(C_GRID),
        seed,
    )
    return [
        {
            "dataset": dataset,
            "prep": prep,
            "K": "",
            "encoding": "linear",
            "seed": seed,
            "n_train": Xtr.shape[0],
            "n_test": Xte.shape[0],
            "d": Xtr.shape[1],
            "C": best_c,
            "rbf_scale": "",
            "val_acc": round(val_acc, 6),
            "test_acc": round(test_acc, 6),
            "nnz_frac": "",
            "active_frac": "",
            "active_count_mean": "",
            "active_count_min": "",
            "active_count_max": "",
            "l1_mean": "",
            "rel_contrast": "",
            "kmeans_s": "",
            "encode_s": "",
            "clf_s": round(clf_s, 4),
        }
    ]


# ------------------------------------------------------------------- driver
def _group_task(dataset, prep, seed, done):
    """All K cells for one (dataset, prep, seed), skipping the ones already done."""
    _UNCONV[0] = 0
    rows = []
    for K in KS:
        if (dataset, prep, K, seed) in done:
            continue
        rows.extend(run_cell(dataset, prep, K, seed))
    return rows, _UNCONV[0]


def _group_linear(dataset, prep, seed):
    _UNCONV[0] = 0
    return run_linear(dataset, prep, seed), _UNCONV[0]


def _read_done(path):
    done = set()
    if not path.exists():
        return done
    with path.open(newline="") as fh:
        for r in csv.DictReader(fh):
            if r["encoding"] == "linear":
                done.add((r["dataset"], r["prep"], "linear", int(r["seed"])))
            else:
                done.add((r["dataset"], r["prep"], int(r["K"]), int(r["seed"])))
    return done


def _write_meta(path, extra):
    import matplotlib
    import pandas
    import scipy
    import sklearn  # noqa: E401

    meta = {
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "pandas": pandas.__version__,
        "scikit_learn": sklearn.__version__,
        "scipy": scipy.__version__,
        "matplotlib": matplotlib.__version__,
        "platform": platform.platform(),
        "cpu_count": os.cpu_count(),
        "threadpoolctl": threadpool_info(),
        "seeds": {k: list(v) for k, v in SEEDS.items()},
        "K_grid": list(KS),
        "preps": list(PREPS),
        "C_grid": list(C_GRID),
        "rbf_scales": list(RBF_SCALES),
        "val_frac": VAL_FRAC,
        "kmeans": {"init": "k-means++", "n_init": 1, "max_iter": KMEANS_MAX_ITER},
        "logreg": {"solver": "lbfgs", "max_iter": LR_MAX_ITER},
        "fmnist_sizes": {"train": FMNIST_TRAIN, "test": FMNIST_TEST},
        "sizes": {},
        "zca_eps": {},
        "cuts": CUTS,
    }
    for ds in DATASETS:
        for seed in SEEDS[ds]:
            Xtr, _, Xte, _, _ = prepped(ds, "raw", seed)
            meta["sizes"].setdefault(ds, {})[str(seed)] = {
                "n_train": int(Xtr.shape[0]),
                "n_test": int(Xte.shape[0]),
                "d": int(Xtr.shape[1]),
            }
            _mean, _W, eps = _zca_fit(Xtr.astype(np.float64))
            meta["zca_eps"].setdefault(ds, {})[str(seed)] = float(eps)
    meta.update(extra)
    path.write_text(json.dumps(meta, indent=2, default=float) + "\n")


def main(argv):
    args = argv[1:]
    workers = 6
    cell = None
    if "--workers" in args:
        workers = int(args[args.index("--workers") + 1])
    if "--cell" in args:
        cell = args[args.index("--cell") + 1]

    CACHE.mkdir(parents=True, exist_ok=True)
    results = CACHE / "results.csv"

    if cell:
        ds, prep, K, seed = cell.split(":")
        _UNCONV[0] = 0
        t0 = time.perf_counter()
        rows = run_cell(ds, prep, int(K), int(seed))
        dt = time.perf_counter() - t0
        for r in rows:
            print(
                f"  {r['encoding']:16s} C={r['C']:<6} s={r['rbf_scale']!s:<4} "
                f"val {r['val_acc']:.4f} test {r['test_acc']:.4f} "
                f"kmeans {r['kmeans_s']}s clf {r['clf_s']}s"
            )
        print(f"cell {cell}: {dt:.1f}s total, {_UNCONV[0]} fits hit max_iter")
        return 0

    t_start = time.perf_counter()
    done = _read_done(results)
    new_file = not results.exists() or results.stat().st_size == 0

    tasks = []
    for ds in ("fmnist", "letter", "digits"):  # biggest first, for balance
        for prep in PREPS:
            for seed in SEEDS[ds]:
                if (ds, prep, "linear", seed) not in done:
                    tasks.append(("linear", ds, prep, seed))
                if any((ds, prep, K, seed) not in done for K in KS):
                    tasks.append(("cell", ds, prep, seed))

    print(
        f"{len(tasks)} tasks, {workers} workers, {sum(k[2] != 'linear' for k in done)} cells already done",
        flush=True,
    )
    total_unconv = [0]
    with results.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        with (
            threadpool_limits(limits=1),
            ProcessPoolExecutor(max_workers=workers) as ex,
        ):
            futs = {}
            for kind, ds, prep, seed in tasks:
                if kind == "linear":
                    fut = ex.submit(_group_linear, ds, prep, seed)
                else:
                    fut = ex.submit(_group_task, ds, prep, seed, done)
                futs[fut] = (kind, ds, prep, seed)
            for i, fut in enumerate(as_completed(futs), 1):
                kind, ds, prep, seed = futs[fut]
                rows, n_unconv = fut.result()
                total_unconv[0] += n_unconv
                w.writerows(rows)
                fh.flush()
                print(
                    f"[{i}/{len(tasks)}] {kind} {ds}/{prep}/seed{seed}: "
                    f"{len(rows)} rows, {total_unconv[0]} unconverged fits, "
                    f"{time.perf_counter() - t_start:.0f}s",
                    flush=True,
                )

    # Sort for a diff-friendly file, then write the meta.
    with results.open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    order = {ds: i for i, ds in enumerate(DATASETS)}
    rows.sort(
        key=lambda r: (
            order[r["dataset"]],
            PREPS.index(r["prep"]),
            r["encoding"] != "linear",
            int(r["K"]) if r["K"] else -1,
            r["encoding"],
            int(r["seed"]),
        )
    )
    with results.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)

    wall = time.perf_counter() - t_start
    if done:
        # This run skipped finished cells, so its unconverged count and the log
        # cover only part of the sweep. A meta.json written now would present
        # that part as the whole.
        print(
            f"resumed run: {sum(k[2] != 'linear' for k in done)} cells were already done, so meta.json is "
            "not written; rerun from an empty cache/results.csv for a complete "
            "meta.json and sweep.log",
            flush=True,
        )
        return 0
    _write_meta(
        CACHE / "meta.json",
        {
            "total_wall_s": round(wall, 1),
            "n_rows": len(rows),
            "unconverged_fits": total_unconv[0],
            "results_bytes": results.stat().st_size,
        },
    )
    print(f"done: {len(rows)} rows in {wall:.0f}s -> {results}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
