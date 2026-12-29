"""Paired experiments for Parts 6–9. Run from the repository root."""

import argparse
import json
from itertools import product

import numpy as np
import sklearn
from common import (
    LEVELS,
    NEIGHBOURS,
    SIZE,
    SPLITS,
    STARTS,
    cv,
    folder,
    geometry,
    noise,
    rows,
    save,
    split,
    unit,
)
from scipy.spatial.distance import cdist, pdist, squareform
from sklearn.cluster import KMeans, kmeans_plusplus
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from threadpoolctl import threadpool_limits


def squared(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Use a Gram product for the largest noise blocks."""
    return np.maximum((x * x).sum(1)[:, None] + (y * y).sum(1) - 2 * (x @ y.T), 0)


def nearest(x: np.ndarray, z: np.ndarray) -> np.ndarray:
    return np.argsort(cdist(z, x, "sqeuclidean"), kind="stable")[:, :5]


def predict(labels: np.ndarray) -> np.ndarray:
    counts = np.stack([(labels == i).sum(1) for i in range(labels.max() + 1)], axis=1)
    return counts.argmax(1)


def neighbours() -> None:
    x, y = rows("Digits")
    t, v = split(y)
    queries = v[:20]
    original = x / 4
    columns = noise(len(x), max(LEVELS))
    grid = {}
    images = set(queries)
    for m in LEVELS:
        a = np.column_stack((original, columns[:, :m]))
        dis = np.sqrt(squared(a[v], a[t]))
        order = np.argsort(dis, kind="stable")[:, : max(NEIGHBOURS)]
        pairs = squared(a[t], a[t])[np.triu_indices(len(t), 1)]
        if m == 0:
            clean = order.copy()
        for k in NEIGHBOURS:
            ids = t[order[:, :k]]
            images.update(ids[: len(queries)].ravel())
            labels = y[ids]
            pred = predict(labels)
            kept = [
                len(set(i) & set(j))
                for i, j in zip(order[:, :k], clean[:, :k], strict=True)
            ]
            purity = (labels == y[v, None]).mean(1)
            cases = {}
            for i, q in enumerate(queries):
                lo, hi = dis[i].min(), dis[i].max()
                cases[int(q)] = dict(
                    ids=ids[i],
                    labels=labels[i],
                    distance=dis[i, order[i, :k]].round(6),
                    lo=lo,
                    hi=hi,
                    contrast=(hi - lo) / hi if hi else 0.0,
                    kept=kept[i],
                    purity=purity[i],
                    pred=pred[i],
                    truth=y[q],
                )
            grid[f"{m}/{k}"] = dict(
                cv=cv(pairs),
                accuracy=np.mean(pred == y[v]),
                kept=np.mean(kept) / k,
                purity=purity.mean(),
                cases=cases,
            )
    save(
        6,
        dict(
            grid=grid,
            queries=queries,
            train=len(t),
            validation=len(v),
            images={int(i): x[i].astype(int) for i in sorted(images)},
        ),
    )


def kernels() -> None:
    x, y = rows("Wine")
    t, v = split(y)
    t = t[np.argsort(y[t], kind="stable")]
    x = StandardScaler().fit(x[t]).transform(x)
    grid = {}
    for m in (0, 16, 128, 1024):
        a = np.column_stack((x, noise(len(x), m)))
        d = pdist(a[t], "sqeuclidean")
        med = np.median(d)
        scores = {}
        for factor in (0.0625, 0.25, 1, 4, 16):
            g = factor / med
            k = np.exp(-g * d)
            clf = SVC(kernel="rbf", C=10, gamma=g).fit(a[t], y[t])
            scores[str(factor)] = dict(
                mean=k.mean(), sd=k.std(), accuracy=clf.score(a[v], y[v]), gamma=g
            )
        grid[m] = dict(median=med, matrix=squareform(d / med).round(7), scores=scores)
    save(7, dict(grid=grid, sizes=np.bincount(y[t]), validation=len(v)))


def triangle(x: np.ndarray, c: np.ndarray) -> np.ndarray:
    distances = cdist(x, c)
    return np.maximum(0, distances.mean(1, keepdims=True) - distances)


def logistic() -> LogisticRegression:
    return LogisticRegression(alpha=1, solver="newton-cg", max_iter=500, tol=1e-6)


def centres() -> None:
    grid = {}
    for name in ("Digits", "Wine"):
        x, y = rows(name)
        t, v = split(y)
        x = StandardScaler().fit(x[t]).transform(x)
        for m, count, init in product((0, 128), SIZE, ("Uniform", "Greedy ++")):
            a = np.column_stack((x, noise(len(x), m)))
            train = a[t]
            repeats = []
            for seed in STARTS:
                if init == "Uniform":
                    start = train[
                        np.random.default_rng(seed).choice(len(t), count, replace=False)
                    ]
                else:
                    start, _ = kmeans_plusplus(
                        train, count, random_state=seed, n_local_trials=None
                    )
                fit = KMeans(
                    count,
                    init=start.copy(),
                    n_init=1,
                    max_iter=300,
                    tol=1e-4,
                    algorithm="lloyd",
                    random_state=seed,
                ).fit(train)
                pair = []
                for c in (start, fit.cluster_centers_):
                    dist = cdist(train, c, "sqeuclidean").min(1).mean()
                    clf = logistic().fit(triangle(a[t], c), y[t])
                    pair.append(
                        dict(
                            distortion=dist, accuracy=clf.score(triangle(a[v], c), y[v])
                        )
                    )
                assert pair[1]["distortion"] <= pair[0]["distortion"] + 1e-10
                repeats.append(pair)
            grid[f"{name}/{count}/{m}/{init}"] = repeats
    save(8, dict(grid=grid, version=sklearn.__version__, seeds=STARTS))


METHODS = ("Original", "Standardise", "PCA", "Whiten", "Unit rows", "Select")
MODELS = ("5-NN", "RBF-SVM", "Logistic", "Forest")


def transform(
    method: str, train: np.ndarray, target: np.ndarray, valid: np.ndarray
) -> tuple:
    """Fit each alternative anew on the training rows only."""
    if method == "Original":
        return train, valid
    if method == "Unit rows":
        return unit(train), unit(valid)
    use = train.std(0) > 0
    train, valid = train[:, use], valid[:, use]
    if method == "Select":
        # Perfect separation is a legitimate infinite F statistic.
        with np.errstate(divide="ignore", invalid="ignore"):
            score = f_classif(train, target)[0]
        score = np.where(np.isnan(score), -np.inf, score)
        ix = np.argsort(-score, kind="stable")[: min(24, max(1, len(score) // 2))]
        return train[:, ix], valid[:, ix]
    if method == "Standardise":
        s = StandardScaler().fit(train)
        return s.transform(train), s.transform(valid)
    p = PCA(n_components=0.90 if method == "PCA" else None, svd_solver="full").fit(
        train
    )
    scale = (
        1
        if method == "PCA"
        else np.sqrt(p.explained_variance_ + 0.1 * p.explained_variance_.mean())
    )
    return p.transform(train) / scale, p.transform(valid) / scale


def remedies() -> None:
    grid = {}
    for name in ("Digits", "Wine", "Weak signal"):
        x, y = rows(name)
        if name == "Digits":
            x = x / 4
        for m in (0, 128):
            a = np.column_stack((x, noise(len(x), m)))
            for seed in SPLITS:
                t, v = split(y, seed)
                ref = nearest(x[t], x[v])
                for method in METHODS:
                    train, valid = transform(method, a[t], y[t], a[v])
                    dim, spread = geometry(train)
                    ids = nearest(train, valid)
                    kept = np.mean((ids[:, :, None] == ref[:, None, :]).any(2))
                    scale = np.median(pdist(train, "sqeuclidean"))
                    fits = [
                        SVC(C=10, gamma=1 / scale),
                        logistic(),
                        RandomForestClassifier(n_estimators=100, random_state=0),
                    ]
                    acc = [np.mean(predict(y[t][ids]) == y[v])]
                    acc.extend(
                        model.fit(train, y[t]).score(valid, y[v]) for model in fits
                    )
                    grid.setdefault(f"{name}/{m}/{method}", []).append(
                        dict(
                            dim=dim,
                            cv=spread,
                            kept=kept,
                            accuracy=acc,
                            width=train.shape[1],
                        )
                    )
    save(9, dict(grid=grid, seeds=SPLITS, models=MODELS, methods=METHODS))


def final_comparison() -> None:
    """The only use of the test fifth. No tuning or grid export."""
    x, y = rows("Digits")
    t, v = split(y, final=True)
    x = np.column_stack((x / 4, noise(len(y), 128)))
    scores = {}
    for method in ("Original", "Select"):
        a, b = transform(method, x[t], y[t], x[v])
        assert a.shape[1] == (192 if method == "Original" else 24)
        scores[method] = int(np.sum(predict(y[t][nearest(a, b)]) == y[v]))
    (folder(9) / "holdout.json").write_text(
        json.dumps(dict(n=len(v), correct=scores)) + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--final", action="store_true")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        if args.final:
            final_comparison()
        else:
            for run in (neighbours, kernels, centres, remedies):
                print(run.__name__, flush=True)
                run()
