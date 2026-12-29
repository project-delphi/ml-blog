"""Numerical checks independent of the browser and of Quarto."""

from itertools import product

import numpy as np
from applications import transform, triangle
from common import (
    DIMS,
    LEVELS,
    NEIGHBOURS,
    SEED,
    SPLITS,
    cv,
    noise,
    read,
    rows,
    split,
    unit,
)
from geometry import KURT, scaled
from numpy.testing import assert_allclose
from scipy.spatial.distance import cdist, pdist
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from threadpoolctl import threadpool_limits


def identity(x: np.ndarray) -> None:
    x = x - x.mean(0)
    n = len(x)
    sigma = x.T @ x / n
    t = np.trace(sigma)
    s = np.sum(sigma**2)
    r = np.sum(x * x, 1)
    full = cdist(x, x, "sqeuclidean")
    k = np.mean(r**2) - t**2 - 2 * s
    cross = (x**2).T @ (x**2) / n
    assert_allclose(
        k,
        np.sum(cross - np.outer(sigma.diagonal(), sigma.diagonal()) - 2 * sigma**2),
        atol=1e-10,
    )
    assert_allclose(full.mean(), 2 * t)
    assert_allclose(full.var(), 2 * r.var() + 4 * s)
    assert_allclose(cv(full) ** 2, 2 * s / t**2 + k / (2 * t**2))
    distinct = pdist(x, "sqeuclidean")
    assert_allclose(distinct.mean(), 2 * t * n / (n - 1))
    assert_allclose(1 + cv(full) ** 2, (1 + cv(distinct) ** 2) * n / (n - 1))


def theory() -> None:
    rng = np.random.default_rng(SEED + 10)
    a = read(1)
    xy = np.array(a["xy"])
    raw = np.random.default_rng(SEED).random((1000, 100)).round(7)
    for d, n, f in product([2, 5, 10, 50, 100], [100, 500, 1000], [0.001, 0.01, 0.1]):
        s = f ** (1 / d)
        assert_allclose(s**d, f)
        assert_allclose(-np.expm1(n * np.log1p(-f)), 1 - (1 - f) ** n)
        seen = (2 * abs(xy[:n] - 0.5) <= s).all(1)
        hit = np.array(a["radii"][str(d)])[:n] <= s
        assert not np.any(hit & ~seen)
        assert np.array_equal(hit, (2 * abs(raw[:n, :d] - 0.5) <= s).all(1))
        if d == 2:
            assert np.array_equal(hit, seen)
    assert_allclose(pdist([[0, 1], [4, 2], [7, 5]], "sqeuclidean"), [17, 65, 18])
    assert np.sum((np.array([1, 0, 1, 1]) - np.array([0, 0, 1, 0])) ** 2) == 2
    for key, row in read(2)["grid"].items():
        assert sum(row["counts"]) == 4096
        lo, hi = np.array(list(row["extremes"].values())).T
        assert (np.diff(lo) <= 0).all() and (np.diff(hi) >= 0).all()
        name, d = key.split("/")
        assert_allclose(
            row["cv"], np.sqrt((1 if name == "Bits" else 2) / int(d)), rtol=0.06
        )
    for d in DIMS:
        for rho in [0, 0.1, 0.5, 0.9]:
            r = read(3)["grid"][f"{d}/{rho}"]
            assert_allclose(r["dim"], d / (1 + (d - 1) * rho * rho))
            assert r["rank"] == min(d, 159)
    x = rng.normal(size=(80, 5))
    identity(np.c_[x, x[:, 0] * x[:, 1], x[:, 1] ** 2])
    identity(np.array([[0, 1], [4, 2], [7, 5.0]]))
    assert_allclose(pdist(np.tile(x, 10)), np.sqrt(10) * pdist(x))
    for name in ["Digits", "Iris", "Wine"]:
        a, y = rows(name)
        t, _ = split(y)
        identity(a[t])
    for key, vals in read(4)["grid"].items():
        name, d, n = key.split("/")
        assert len(vals) == 16 and min(vals) > 0
        if int(n) == 4096 and KURT[name] is not None:
            pred = np.sqrt((4 + KURT[name]) / (2 * int(d)))
            assert_allclose(
                np.median(vals), pred, rtol=0.18 if name == "t(5)" else 0.06
            )
    for key, pair in read(5)["grid"].items():
        a, d, norm = map(float, key.split("/"))
        for i, r in enumerate(pair):
            assert sum(r["counts"]) == 6000
            variance = (2 / d + a * a * (1 + 2 / d) / 2, (4 + 3 * a * a) / (2 * d))[i]
            target = 1 / np.sqrt(d) if norm else np.sqrt(variance)
            assert_allclose(r["cv"], target, rtol=0.06)
    z = rng.normal(size=(2, 10000, 24))
    signs = rng.choice([-1, 1], size=z.shape)
    assert_allclose(scaled(z, signs, 0.9, True, True), scaled(z, signs, 0, True, True))
    assert_allclose(unit(np.array([[0, 0], [3, 4]])), [[0, 0], [0.6, 0.8]])
    print(
        "Boxes, bits, Gaussian spectra, empirical identities, tails and scale mixtures passed."
    )


def applications() -> None:
    x, y = rows("Digits")
    t, v = split(y)
    assert not set(t) & set(v)
    data = read(6)
    assert data["queries"] == v[:20].tolist()
    for name in ("Wine", "Digits", "Iris", "Weak signal"):
        _, labels = rows(name)
        dev, holdout = split(labels, final=True)
        assert not np.intersect1d(dev, holdout).size
        for seed in SPLITS:
            train, valid = split(labels, seed)
            assert not np.intersect1d(train, valid).size
            assert np.array_equal(np.union1d(train, valid), dev)
    assert_allclose(noise(10, 128), noise(10, 512)[:, :128])
    original = np.argsort(cdist(x[v], x[t]), kind="stable")
    for m in LEVELS:
        a = np.column_stack((x / 4, noise(len(y), m)))
        dis = cdist(a[v], a[t])
        ranks = np.argsort(dis, kind="stable")
        spread = cv(pdist(a[t], "sqeuclidean"))
        for k in NEIGHBOURS:
            g = data["grid"][f"{m}/{k}"]
            ids = t[ranks[:, :k]]
            votes = [np.bincount(y[nn]).argmax() for nn in ids]
            retained = [
                len(set(left) & set(right)) / k
                for left, right in zip(ranks[:, :k], original[:, :k], strict=True)
            ]
            assert_allclose(g["cv"], spread)
            assert_allclose(g["accuracy"], np.mean(votes == y[v]))
            assert_allclose(g["purity"], np.mean(y[ids] == y[v, None]))
            assert_allclose(g["kept"], np.mean(retained))
            for q, ds in zip(v[:20], dis[:20], strict=True):
                r = g["cases"][str(q)]
                ids = t[np.argsort(ds, kind="stable")[:k]]
                assert q not in ids and ids.tolist() == r["ids"]
                assert r["pred"] == np.bincount(y[ids]).argmax()
                assert_allclose(np.sort(ds)[:k], r["distance"], atol=1e-6)
                assert_allclose(r["contrast"], 1 - ds.min() / ds.max())
                assert_allclose(r["purity"], np.mean(y[ids] == y[q]))
                for idx in [q, *ids]:
                    assert np.array_equal(x[idx], data["images"][str(idx)])
    for copies in (2, 9, 65):
        ds = cdist(np.tile(x[v[:3]], copies), np.tile(x[t], copies))
        orig = cdist(x[v[:3]], x[t])
        assert_allclose(ds, np.sqrt(copies) * orig)
        assert np.array_equal(
            np.argsort(ds, kind="stable"), np.argsort(orig, kind="stable")
        )
    assert_allclose(np.exp(-np.log(2) * np.array([1, 4])), [0.5, 0.0625])
    x, y = rows("Wine")
    t, v = split(y)
    t = t[np.argsort(y[t], kind="stable")]
    x = StandardScaler().fit(x[t]).transform(x)
    for m, r in read(7)["grid"].items():
        a = np.column_stack((x, noise(len(y), int(m))))
        for factor, u in r["scores"].items():
            gram = np.exp(-float(factor) * np.array(r["matrix"]))
            assert_allclose(np.diag(gram), 1)
            vals = gram[np.triu_indices(len(t), 1)]
            assert_allclose([vals.mean(), vals.std()], [u["mean"], u["sd"]], atol=1e-7)
            svc = SVC(C=10, gamma=u["gamma"]).fit(a[t], y[t])
            assert svc.score(a[v], y[v]) == u["accuracy"]
    toy = np.array([[0], [2], [8], [10]])
    for c, want in [([[0], [8]], 2), ([[1], [9]], 1)]:
        assert cdist(toy, c, "sqeuclidean").min(1).mean() == want
    assert_allclose(triangle(np.array([[2]]), np.array([[0], [8]])), [[2, 0]])
    runs = read(8)["grid"]
    assert len(runs) == 16
    for group in runs.values():
        assert len(group) == 8
        assert all(b["distortion"] <= a["distortion"] for a, b in group)
    r = read(9)
    assert len(r["grid"]) == 36
    for group in r["grid"].values():
        assert len(group) == 3
        for row in group:
            assert 1 - 1e-9 <= row["dim"] <= row["width"] + 1e-9
            assert 0 <= row["kept"] <= 1 and all(0 <= s <= 1 for s in row["accuracy"])
    x, y = rows("Weak signal")
    t, v = split(y)
    for method in r["methods"]:
        left, _ = transform(method, x[t], y[t], x[v])
        right, _ = transform(method, x[t], y[t], 100 * x[v])
        assert_allclose(left, right)
    print(
        "All query settings, duplicate controls, Wine kernels, Lloyd pairs and validation grids passed."
    )


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        theory()
        applications()
