"""Synthetic controls and empirical measurements for Parts 1–5."""

from itertools import product

import numpy as np
from common import DIMS, REAL, SEED, cv, rows, save, split, unit
from scipy.spatial.distance import pdist
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits


def boxes() -> None:
    rng = np.random.default_rng(SEED)
    x = rng.random((1000, 100)).round(7)
    radius = np.maximum.accumulate(2 * abs(x - 0.5), axis=1)
    dims = [2, 5, 10, 50, 100]
    a, y = rows("Digits")
    t, v = split(y)
    q = v[0]
    dis = np.linalg.norm(a[t] - a[q], axis=1) / 4
    save(
        1,
        dict(
            xy=x[:, :2],
            radii={d: radius[:, d - 1].round(7) for d in dims},
            query=q,
            truth=y[q],
            nearest=t[dis.argmin()],
            lo=dis.min(),
            hi=dis.max(),
        ),
    )


def pairs() -> None:
    rng = np.random.default_rng(SEED + 2)
    grid = {}
    for name, d in product(("Bits", "Gaussian"), DIMS):
        if name == "Bits":
            pair = rng.binomial(d, 0.5, 4096)
            q = rng.integers(2, size=d)
            candidates = rng.integers(2, size=(2048, d))
            scale = np.sqrt(d / 2)
        else:
            pair = 2 * rng.chisquare(d, 4096)
            q = rng.normal(size=d)
            candidates = rng.normal(size=(2048, d))
            scale = np.sqrt(2 * d)
        dis = np.linalg.norm(candidates - q, axis=1)
        counts, edges = np.histogram(
            np.sqrt(pair), bins=32, range=(0, max(np.sqrt(pair.max()), dis.max()))
        )
        grid[f"{name}/{d}"] = dict(
            counts=counts,
            right=edges[-1],
            scale=scale,
            cv=cv(pair),
            extremes={n: [dis[:n].min(), dis[:n].max()] for n in (8, 128, 2048)},
        )
    x, y = rows("Digits")
    t, v = split(y)
    dis = np.linalg.norm(x[t] - x[v[0]], axis=1) / 4
    save(
        2,
        dict(
            grid=grid,
            digits=dict(
                cv=cv(pdist(x[t], "sqeuclidean")),
                lo=dis.min(),
                hi=dis.max(),
                query=v[0],
            ),
        ),
    )


def spectra() -> None:
    rng = np.random.default_rng(SEED + 3)
    grid = {}

    def record(key: str, e: np.ndarray, x: np.ndarray) -> None:
        share = e / e.sum()
        grid[key] = dict(
            spectrum=share,
            dim=1 / (share @ share),
            cv=cv(pdist(x, "sqeuclidean")),
            n=len(x),
            rank=np.linalg.matrix_rank(x - x.mean(0)),
        )

    for d in DIMS:
        z = rng.normal(size=(160, d))
        for rho in (0, 0.1, 0.5, 0.9):
            e = np.r_[1 + (d - 1) * rho, np.full(d - 1, 1 - rho)]
            record(f"{d}/{rho}", e, z * np.sqrt(e))
    for name in REAL:
        x, y = rows(name)
        t, _ = split(y)
        for style in ("Raw", "Standardised"):
            a = x[t] if style == "Raw" else StandardScaler().fit_transform(x[t])
            e = np.linalg.eigvalsh(np.cov(a.T, bias=True)).clip(0)[::-1]
            record(f"{name}/{style}", e, a)
    save(3, dict(grid=grid))


KURT = {
    "Signs": -2,
    "Uniform": -1.2,
    "Gaussian": 0,
    "Laplace": 3,
    "t(5)": 6,
    "t(3)": None,
}


def sample(rng: np.random.Generator, name: str, shape: tuple) -> np.ndarray:
    """Centre at zero and set population variance to one."""
    if name == "Signs":
        return 2 * rng.integers(2, size=shape) - 1
    if name == "Uniform":
        return rng.uniform(-np.sqrt(3), np.sqrt(3), shape)
    if name == "Gaussian":
        return rng.normal(size=shape)
    if name == "Laplace":
        return rng.laplace(scale=np.sqrt(0.5), size=shape)
    df = 5 if name == "t(5)" else 3
    return rng.standard_t(df, shape) * np.sqrt((df - 2) / df)


def tails() -> None:
    rng = np.random.default_rng(SEED + 4)
    grid = {}
    for name, d in product(KURT, (4, 16, 64, 128)):
        values = []
        for _ in range(16):
            x, y = sample(rng, name, (2, 4096, d))
            ds = ((x - y) ** 2).sum(1)
            values.append([cv(ds[:n]) for n in (128, 1024, 4096)])
        for n, est in zip((128, 1024, 4096), np.array(values).T, strict=True):
            grid[f"{name}/{d}/{n}"] = est
    save(4, dict(grid=grid, kurtosis=KURT))


def scaled(
    z: np.ndarray, sign: np.ndarray, a: float, shared: bool, normalise: bool
) -> np.ndarray:
    x = z * np.sqrt(1 + a * (sign[:, :, :1] if shared else sign))
    if normalise:
        x = unit(x.reshape(-1, x.shape[-1])).reshape(x.shape) * np.sqrt(x.shape[-1])
    return ((x[0] - x[1]) ** 2).mean(1) / 2


def mixtures() -> None:
    rng = np.random.default_rng(SEED + 5)
    grid = {}
    for d in (8, 32, 128, 512):
        z = rng.normal(size=(2, 6000, d))
        sign = 2 * rng.integers(2, size=z.shape, dtype=np.int8) - 1
        for a, norm in product((0, 0.3, 0.6, 0.9), (False, True)):
            pair = []
            for shared in (True, False):
                w = scaled(z, sign, a, shared, norm)
                counts, _ = np.histogram(w.clip(max=2.5), bins=60, range=(0, 2.5))
                pair.append(dict(counts=counts, cv=cv(w)))
            grid[f"{a}/{d}/{int(norm)}"] = pair
    x, y = rows("Digits")
    t, _ = split(y)
    save(5, dict(grid=grid, ink=np.percentile(x[t].sum(1), [10, 50, 90])))


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        for run in (boxes, pairs, spectra, tails, mixtures):
            print(run.__name__, flush=True)
            run()
