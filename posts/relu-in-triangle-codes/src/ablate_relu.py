"""What does the ReLU add to a triangle code? The same centres and the same linear model, with it and without it.

For centres c_1..c_K and distances z_k = |x - c_k|, the two codes are

    with ReLU       max(0, mean(z) - z_k)     the triangle code
    without ReLU    mean(z) - z_k             the same numbers, negatives kept

and a linear model on the inputs themselves is the yardstick. Each code gets four measurements on test rows:

    score           of the linear model that reads it (accuracy, AUC or R^2)
    nonlinearity    the share of the code's variance that no linear function of the inputs explains: 1 - R^2 of a
                    least-squares fit of the code on the inputs, fitted on training rows
    noise_mse       the mean squared error in the code when the inputs get noise of 0.1 standard deviations
    variance        the code's variance, summed over its columns; over noise_mse, it is the signal-to-noise ratio
    noise_0.1, _0.3 the score when the test inputs get noise of 0.1 and 0.3 standard deviations

The set-up is the one of "Clustering Features Without Clustering" (Kalia, 2026), whose package does the loading, the
standardizing, the splitting and the tuning: 4 sets of centres at each K in 8, 32, 128, 512 (2,720 columns), each block
divided by its largest training entry, an L2 logistic or ridge regression with its penalty picked on a validation split,
and 3 seeds. Training sets are capped at 20,000 rows. This ablation is an afterthought to that study, so it stays on the
eight datasets the study explored on and leaves alone the 22 it held out.

`--check` compares the triangle codes of the committed table with scores the study stored, given a clone of its
repository: around random centres they repeat its E18 "mean" arm, and around k-means centres its E12 "learned@4" arm.

From this folder, in about two hours on a 10-core laptop (it resumes where it stopped):

    uv run --no-project --python 3.12 --with "classification-by-clustering[research]==0.2.0" \
        --with "scikit-learn==1.9.1" python ablate_relu.py

scikit-learn 1.10 fits other k-means centres from the same seeds, so the study's version is pinned. The script downloads
the datasets to $CBC_DATA_HOME (default: ../data, which git ignores), keeps one JSON file per fit in $ABLATE_PARTS
(default: ../data/parts) and, once every fit is there, writes ../cache/ablation.csv.
"""

import argparse
import csv
import json
import os
import time
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("CBC_DATA_HOME", str(HERE.parent / "data"))
PARTS = Path(os.environ.get("ABLATE_PARTS", HERE.parent / "data" / "parts"))
OUT = HERE.parent / "cache" / "ablation.csv"

import numpy as np  # noqa: E402
from cbc import data  # noqa: E402
from cbc.encoders import KMeansEncoder  # noqa: E402
from cbc.experiments.common import cap_split  # noqa: E402
from cbc.heads import default_grid, linear_head, select_and_fit, select_ridge_path  # noqa: E402
from cbc.metrics import primary_score  # noqa: E402
from cbc.stack import ClusterStackFeaturizer, cap_bank  # noqa: E402
from joblib import Parallel, delayed  # noqa: E402
from threadpoolctl import threadpool_limits  # noqa: E402

DATASETS = [
    "kin8nm",
    "cas_reserving",
    "california",
    "phoneme",
    "letter",
    "credit_default",
    "higgs",
    "covertype",
]
SEEDS = [0, 1, 2]
KS = [8, 32, 128, 512]
DRAWS = 4
CODES = {"random": ["with", "without", "inputs"], "k-means": ["with", "without"]}
FIELDS = [
    "dataset", "metric", "rows", "inputs", "seed", "centres", "relu",
    "score", "noise_0.1", "noise_0.3", "nonlinearity", "noise_mse", "variance", "zeros", "penalty",
]  # fmt: skip


def nearer(X, C):
    """How much nearer than average each centre is."""
    z2 = (X * X).sum(1)[:, None] - 2.0 * X @ C.T + (C * C).sum(1)[None, :]
    z = np.sqrt(np.maximum(0.0, z2))
    return z.mean(axis=1, keepdims=True) - z


def encode(relu, X, centres, scales):
    """The blocks of one code side by side.

    Call it on the training inputs first: they set each block's scale.
    """
    if relu == "inputs":
        return X
    blocks = []
    for j, C in enumerate(centres):
        a = nearer(X, C)
        a = a / scales.setdefault(j, float(a.max()) or 1.0)
        blocks.append((np.maximum(0.0, a) if relu == "with" else a).astype(np.float32))
    return np.hstack(blocks)


def nonlinearity(A, F, B, G):
    """1 - R^2 on test rows of a linear regression of the code on the inputs."""
    A1 = np.c_[A, np.ones(len(A))].astype(np.float64)
    B1 = np.c_[B, np.ones(len(B))].astype(np.float64)
    W = np.linalg.lstsq(A1, F.astype(np.float64), rcond=None)[0]
    return float(((G - B1 @ W) ** 2).sum() / ((G - G.mean(axis=0)) ** 2).sum())


def random_centres(X, ks, seed):
    # The random stream of the study's E18.
    rng = np.random.default_rng(seed + 303)
    return [
        X[rng.choice(len(X), min(k, len(X)), replace=False)]
        for _ in range(DRAWS)
        for k in ks
    ]


def kmeans_centres(X, ks, seed):
    # The random stream of the study's E12, which first draws eight random sets.
    rng = np.random.default_rng(seed + 202)
    for _ in range(8):
        for k in ks:
            rng.choice(len(X), min(k, len(X)), replace=False)
    km = KMeansEncoder(
        ks, seeds=list(range(8)), encoding="triangle", minibatch_above=10**12
    ).fit(X, rng)
    return [
        m.cluster_centers_.astype(np.float32)
        for r in range(DRAWS)
        for _, s, m, _ in km.models
        if s == r
    ]


def setting(name, seed, how):
    """One setting: its split, training and test inputs, centres and noise."""
    table = data.load(name)
    split = cap_split(data.split_dataset(table, seed), seed)
    space = ClusterStackFeaturizer({}, pca_dim=64, random_state=seed).fit(split.X_train)
    A, B = space._space(split.X_train), space._space(split.X_test)
    ks = cap_bank({"kmeans": {"ks": KS}}, len(A))["kmeans"]["ks"]
    centres = (random_centres if how == "random" else kmeans_centres)(A, ks, seed)
    rng = np.random.default_rng(seed + 909)
    noise = rng.standard_normal(B.shape).astype(np.float32)
    return len(table.y), split, A, B, centres, noise


def shape(relu, A, B, centres, noise, scales):
    """The code itself, whoever reads it: nonlinearity, noise, variance and share of zeros."""
    F, G = encode(relu, A, centres, scales), encode(relu, B, centres, scales)
    shaken = encode(relu, B + 0.1 * noise, centres, scales)
    return {
        "nonlinearity": 0.0 if relu == "inputs" else nonlinearity(A, F, B, G),
        "noise_mse": float(((shaken - G) ** 2).sum(axis=1).mean()),
        "variance": float(((G - G.mean(axis=0)) ** 2).sum(axis=1).mean()),
        "zeros": float((F == 0).mean()),
    }


def part(name, seed, how, relu):
    return PARTS / f"{name}__{seed}__{how}__{relu}.json"


def run(name, seed, how, threads):
    todo = [r for r in CODES[how] if not part(name, seed, how, r).exists()]
    if not todo:
        return
    warnings.filterwarnings("ignore")
    with threadpool_limits(threads):
        rows, split, A, B, centres, noise = setting(name, seed, how)
        scales, grid = {}, default_grid(split.task, "l2", True)
        for relu in todo:
            t0 = time.perf_counter()
            F = encode(relu, A, centres, scales)
            if split.task == "regression":
                best = select_ridge_path(F, split.y_train, grid, seed)
            else:
                best = select_and_fit(
                    lambda c: linear_head(split.task, "l2", c, seed, wide=True),
                    grid, F, split.y_train, split.task, seed, metric=split.metric, densify=True, tiebreak=True,
                )  # fmt: skip
            clean, small, large = (
                primary_score(
                    split.task,
                    split.y_test,
                    best.model,
                    encode(relu, B + s * noise, centres, scales),
                    split.metric,
                )
                for s in (0.0, 0.1, 0.3)
            )
            row = {
                "dataset": name, "metric": split.metric, "rows": rows, "inputs": A.shape[1], "seed": seed,
                "centres": how if relu != "inputs" else "none", "relu": relu if relu != "inputs" else "none",
                "score": clean, "noise_0.1": small, "noise_0.3": large, "penalty": best.param,
                **shape(relu, A, B, centres, noise, scales),
            }  # fmt: skip
            # Written aside and renamed, so that a run killed here leaves no half file.
            PARTS.mkdir(parents=True, exist_ok=True)
            done = part(name, seed, how, relu)
            aside = done.with_suffix(".tmp")
            aside.write_text(json.dumps(row))
            os.replace(aside, done)
            print(
                f"{name:15s} {seed} {how:8s} {relu:8s} {clean:.4f}  nonlinearity {row['nonlinearity']:.3f}  {time.perf_counter() - t0:.0f}s",
                flush=True,
            )


def collect():
    """All the fits, in a fixed order, as one table; an incomplete set writes nothing."""
    parts = [
        part(d, s, how, relu)
        for d in DATASETS for how in CODES for relu in CODES[how] for s in SEEDS
    ]  # fmt: skip
    missing = [p.stem for p in parts if not p.exists()]
    if missing:
        print(f"{OUT.name} left alone: {len(missing)} of {len(parts)} fits missing")
        return
    rows = [json.loads(p.read_text()) for p in parts]
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(
            {k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()}
            for r in rows
        )
    print(f"{len(rows)} fits -> {OUT}")


def check(study):
    """The largest gap to the scores that the study stored for the same codes."""
    arms = {
        "random": ("tri_threshold", "mean"),
        "k-means": ("soft_random", "learned@4"),
    }
    with open(OUT, newline="") as f:
        table = [r for r in csv.DictReader(f) if r["relu"] == "with"]
    for how, (folder, variant) in arms.items():
        gaps = []
        for r in table:
            if r["centres"] == how:
                name = f"dataset={r['dataset']}__seed={r['seed']}.json"
                stored = json.loads((study / "results/raw" / folder / name).read_text())
                same = next(s for s in stored["rows"] if s["variant"] == variant)
                gaps.append(abs(float(r["score"]) - same["score"]))
        print(f"{how} centres: {len(gaps)} fits, largest gap {max(gaps):.6f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--datasets", default=",".join(DATASETS))
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument(
        "--check",
        type=Path,
        metavar="CLONE",
        help="compare with the study's stored results and stop",
    )
    args = ap.parse_args()
    if args.check:
        check(args.check)
    else:
        jobs = [
            (d, s, how)
            for how in CODES
            for d in args.datasets.split(",")
            for s in SEEDS
        ]
        Parallel(n_jobs=args.workers)(
            delayed(run)(d, s, how, args.threads) for d, s, how in jobs
        )
        collect()
