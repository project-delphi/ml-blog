"""Score cluster-assignment features against two baselines on three data sets.

For every data set and seed: rescale the inputs (fitted on the training
split; standardised for rings and digits, quantile-mapped to a normal for
California housing, whose population and occupancy columns have long tails),
fit M independent k-means clusterings with k clusters each, one-hot encode
every assignment, and fit a linear head (ridge or logistic regression) on the
stacked indicators. The penalty is chosen on a 20%
validation split of the training data, then the head is refitted on all of it.

Writes ../cache/sweep.csv, which the post reads. Takes a few minutes. Run from
the repo root:

    .venv-replearn/bin/python posts/cluster-assignments-as-features/src/run_sweep.py
"""

import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.cluster import KMeans
from sklearn.datasets import load_digits, make_circles
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
)
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import QuantileTransformer, StandardScaler

warnings.filterwarnings("ignore")
POST = Path(__file__).resolve().parents[1]
KS = [8, 32, 128, 512]
MS = [1, 4, 16, 64]
SEEDS = [0, 1, 2]
PENALTIES = np.logspace(-2, 3, 6)  # ridge alpha; logistic C = 1 / alpha


def load(name, seed):
    if name == "rings":
        X, y = make_circles(2000, factor=0.4, noise=0.08, random_state=seed)
        return X, y, "clf"
    if name == "digits":
        d = load_digits()
        return d.data, d.target, "clf"
    cal = pd.read_csv(POST / "data" / "california_housing.csv.gz")
    return (
        cal.drop(columns="MedHouseVal").to_numpy(),
        cal["MedHouseVal"].to_numpy(),
        "reg",
    )


def head(task, penalty):
    if task == "reg":
        return Ridge(penalty, solver="sparse_cg")
    return LogisticRegression(C=1 / penalty, max_iter=3000)


def tuned_score(task, A, ytr, B, yte, seed):
    by_class = ytr if task == "clf" else None
    a, v, ya, yv = train_test_split(
        A, ytr, test_size=0.2, random_state=seed, stratify=by_class
    )
    best = max(PENALTIES, key=lambda p: head(task, p).fit(a, ya).score(v, yv))
    return head(task, best).fit(A, ytr).score(B, yte)


def onehot(labels, k):
    n = len(labels)
    return sp.csr_matrix((np.ones(n), (np.arange(n), labels)), shape=(n, k))


def main():
    rows = []
    for name in ["rings", "digits", "california"]:
        for seed in SEEDS:
            t0 = time.time()
            X, y, task = load(name, seed)
            Xtr, Xte, ytr, yte = train_test_split(
                X,
                y,
                test_size=0.3,
                random_state=seed,
                stratify=y if task == "clf" else None,
            )
            if name == "california":
                scale = QuantileTransformer(
                    output_distribution="normal", n_quantiles=1000, random_state=seed
                )
            else:
                scale = StandardScaler()
            scale.fit(Xtr)
            Xtr, Xte = scale.transform(Xtr), scale.transform(Xte)

            def add(rep, k, M, score):
                rows.append(
                    dict(
                        data=name, task=task, seed=seed, rep=rep, k=k, M=M, score=score
                    )
                )

            add("linear on inputs", 0, 0, tuned_score(task, Xtr, ytr, Xte, yte, seed))
            gb = (
                HistGradientBoostingClassifier
                if task == "clf"
                else HistGradientBoostingRegressor
            )
            add(
                "gradient boosting",
                0,
                0,
                gb(random_state=seed).fit(Xtr, ytr).score(Xte, yte),
            )

            for k in KS:
                if (
                    k > len(Xtr) / 4
                ):  # keep clusters at four or more training points on average
                    continue
                Ftr, Fte = [], []
                for m in range(max(MS)):
                    km = KMeans(k, n_init=1, random_state=10_000 * seed + m).fit(Xtr)
                    Ftr.append(onehot(km.labels_, k))
                    Fte.append(onehot(km.predict(Xte), k))
                for M in MS:
                    A, B = sp.hstack(Ftr[:M]).tocsr(), sp.hstack(Fte[:M]).tocsr()
                    add("clusters", k, M, tuned_score(task, A, ytr, B, yte, seed))
                    if M == max(MS):
                        A2 = sp.hstack([A, sp.csr_matrix(Xtr)]).tocsr()
                        B2 = sp.hstack([B, sp.csr_matrix(Xte)]).tocsr()
                        add(
                            "clusters + inputs",
                            k,
                            M,
                            tuned_score(task, A2, ytr, B2, yte, seed),
                        )
            print(f"{name} seed {seed}: {time.time() - t0:.0f}s", flush=True)

    out = POST / "cache" / "sweep.csv"
    out.parent.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False, float_format="%.5f")
    print(out)


if __name__ == "__main__":
    main()
