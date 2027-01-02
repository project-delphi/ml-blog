"""From a ``Piece`` to its rows: which people, which columns, which outcomes.

Three groups of rows never mix. The *ranking* rows decide the order in which real features
enter and train the teachers of the twins. The *training* rows are drawn afresh for every
seed. The *test* rows are used for nothing but the scores.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from sklearn.linear_model import lars_path

from . import data, glm
from .features import Prepare
from .oracle import BumpWorld, LinearWorld, Twin, entropy, noise_columns
from .sweeps import Draw, Piece, generator

RANKING_ROWS = {"mnist": 10_000, "fashion": 10_000, "adult": 6_000, "housing": 6_000}
BASE = {
    "synth-logit": 10,
    "synth-linear": 10,
    "synth-rbf": 5,
    "mnist": 100,
    "fashion": 100,
    "adult": 20,
    "housing": 20,
}


def make_draw(piece: Piece, test_rows: int = 4000) -> Draw:
    """The rows of any piece that is not a time series."""
    if piece.dataset.startswith("synth"):
        return _synthetic(piece, test_rows)
    if piece.dataset in ("mnist", "fashion"):
        return _vision(piece, test_rows)
    return _tabular(piece, test_rows)


def _pair(x: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    return x[:n], x[n:]


def _junk(
    piece: Piece, base: np.ndarray, covariance: np.ndarray | None = None
) -> np.ndarray:
    """The noise columns that this piece can need.

    They are drawn row by row, so two paths whose largest sizes differ get different ones.
    """
    if piece.path == "signal":
        return np.empty((len(base), 0))
    size = max(piece.ps)
    rng = generator(piece.dataset, piece.seed, piece.kind, "noise")
    return noise_columns(piece.kind, base, size, rng, covariance).astype(np.float32)


# ---- synthetic ----------------------------------------------------------------------------


@lru_cache(maxsize=1)
def _bumps() -> BumpWorld:
    return BumpWorld()


def world(dataset: str) -> LinearWorld | BumpWorld:
    """The world behind a synthetic data set."""
    if dataset == "synth-rbf":
        return _bumps()
    task = "binary" if dataset == "synth-logit" else "regression"
    return LinearWorld(task)


def _synthetic(piece: Piece, test_rows: int) -> Draw:
    place, base = world(piece.dataset), BASE[piece.dataset]
    rng = generator(piece.dataset, piece.seed, "rows")
    x = place.features(piece.n + test_rows, rng)
    y, truth = place.outcomes(x, rng)
    covariance = place.covariance(base) if piece.kind == "knockoff" else None
    junk = _junk(piece, x[:, :base], covariance)
    return Draw(
        task=place.task,
        real=_pair(x.astype(np.float32), piece.n),
        noise=_pair(junk, piece.n),
        y=_pair(y, piece.n),
        base=base,
        truth=_pair(truth, piece.n),
        best=place.best,
    )


# ---- images ---------------------------------------------------------------------------------


@lru_cache(maxsize=2)
def _pictures(name: str) -> dict[str, np.ndarray]:
    return data.table(name)


@lru_cache(maxsize=2)
def _pixel_order(name: str) -> np.ndarray:
    """Pixels from the most to the least variable, on the ranking rows."""
    rows = _pictures(name)["x_train"][: RANKING_ROWS[name]].astype(float)
    return np.argsort(-rows.var(axis=0), kind="stable")


@lru_cache(maxsize=2)
def _picture_teacher(name: str) -> Twin:
    """A ridge softmax on the 100 most variable pixels, fitted on the ranking rows."""
    tables, order = _pictures(name), _pixel_order(name)
    rows = slice(0, RANKING_ROWS[name])
    x = tables["x_train"][rows][:, order[: BASE[name]]] / 255.0
    y = tables["y_train"][rows].astype(int)
    ready = Prepare().fit(x)
    fitted = glm.softmax_path(ready.transform(x), y, 10, np.array([1e-3 * len(y)]))[0]
    return Twin("classes", lambda new: fitted.predict(ready.transform(new)))


def _vision(piece: Piece, test_rows: int) -> Draw:
    tables, name, base = _pictures(piece.dataset), piece.dataset, BASE[piece.dataset]
    rng = generator(name, piece.seed, "rows")
    pool = np.arange(RANKING_ROWS[name], len(tables["y_train"]))
    train = rng.choice(pool, piece.n, replace=False)
    # The first half of the MNIST test file is easier than the second, so mix the halves.
    test = generator(name, "test").permutation(len(tables["y_test"]))[:test_rows]
    x = np.vstack([tables["x_train"][train], tables["x_test"][test]])
    y = np.concatenate([tables["y_train"][train], tables["y_test"][test]]).astype(int)
    order = _pixel_order(name)
    if piece.order == "random":
        order = generator(name, piece.seed, "order").permutation(784)
    x = x[:, order].astype(np.float32) / 255
    truth = best = None
    if piece.labels == "twin":
        twin = _picture_teacher(name)
        y, truth = twin.outcomes(x[:, :base], generator(name, piece.seed, "twin"))
        scores = twin.best(truth[piece.n :])

        def best(k: int) -> dict[str, float]:
            return scores if k >= base else {}

    elif piece.labels == "shuffled":
        y, best = _shuffled(piece, y)
    return Draw(
        task="classes",
        real=_pair(x, piece.n),
        noise=_pair(_junk(piece, x[:, :base]), piece.n),
        y=_pair(y, piece.n),
        base=base,
        truth=None if truth is None else _pair(truth, piece.n),
        best=best,
        classes=10,
        components=piece.order == "pca",
    )


def _shuffled(piece: Piece, y: np.ndarray) -> tuple[np.ndarray, object]:
    """Deal the outcomes out again at random: every feature becomes noise."""
    rng, n = generator(piece.dataset, piece.seed, "shuffle"), piece.n
    y = np.concatenate([rng.permutation(y[:n]), rng.permutation(y[n:])])
    if piece.dataset == "housing":
        # The best forecast is the mean, for everybody.
        spread = float(y[n:].std())
        scores = {"rmse": spread, "mse": spread**2, "r2": 0.0}
        return y, lambda k: scores
    share = np.bincount(y) / len(y)
    scores = {
        "log_loss": float(-(share * np.log(share)).sum()),
        "brier": float((share * (1 - share)).sum()) / (2 if len(share) == 2 else 1),
    }
    if len(share) == 2:
        scores["log_loss"] = float(entropy(share[1]))
    return y, lambda k: scores


# ---- tables -----------------------------------------------------------------------------------


@lru_cache(maxsize=2)
def _columns(name: str) -> dict[str, np.ndarray]:
    """All the real columns of a table, best first, with rows split into three groups.

    A table is widened with products of its yes/no columns, as people do when they let a
    linear model bend. The order is the one in which least-angle regression picks the
    columns on the ranking rows, so a column that repeats an earlier one comes late.
    """
    tables, rows = data.table(name), RANKING_ROWS[name]
    if name == "adult":
        x = np.vstack([tables["x_train"], tables["x_test"]]).astype(float)
        y = np.concatenate([tables["y_train"], tables["y_test"]]).astype(int)
        first_test, names = len(tables["y_train"]), list(tables["names"])
        numbers, flags = x[:, :5], x[:, 5:]
        numbers = Prepare().fit(numbers[:rows]).transform(numbers)
        above, above_names = _steps(numbers[:, :3], names[:3], rows)
        flags = np.hstack([above, flags])
        names = [*names[:5], *above_names, *names[5:]]
    else:
        shuffle = generator(name, "rows").permutation(len(tables["y"]))
        x, y, first_test = tables["x"][shuffle], tables["y"][shuffle], 12_000
        numbers = Prepare().fit(x[:rows]).transform(x)
        flags, above_names = _steps(numbers, list(tables["names"]), rows)
        names = [*tables["names"], *above_names]
    pairs, pair_names = _products(flags, names[numbers.shape[1] :], rows)
    x, names = np.hstack([numbers, flags, pairs]), [*names, *pair_names]
    z = Prepare().fit(x[:rows]).transform(x[:rows])
    _, picked, _ = lars_path(z, y[:rows] - y[:rows].mean(), method="lar", max_iter=1000)
    picked = np.array(picked)
    return {
        "x": x[:, picked].astype(np.float32),
        "y": y,
        "names": np.array(names)[picked],
        "first_test": np.array(first_test),
    }


def _steps(x: np.ndarray, names: list[str], rows: int) -> tuple[np.ndarray, list[str]]:
    """Yes/no columns: is the value above the first, second, ... ninth tenth?"""
    out, labels = [], []
    for j, name in enumerate(names):
        cuts = np.unique(np.quantile(x[:rows, j], np.arange(0.1, 0.95, 0.1)))
        out.append((x[:, j, None] > cuts).astype(float))
        labels += [f"{name} above cut {c + 1}" for c in range(len(cuts))]
    return np.hstack(out), labels


def _products(
    flags: np.ndarray, names: list[str], rows: int, rare: float = 0.01
) -> tuple[np.ndarray, list[str]]:
    """Pairs of yes/no columns that are both "yes" for 1% to 99% of the ranking rows."""
    f = flags[:rows]
    share = f.T @ f / rows
    left, right = np.triu_indices(f.shape[1], k=1)
    alone = np.diag(share)
    keep = (
        (share[left, right] >= rare)
        & (share[left, right] <= 1 - rare)
        # A pair that never differs from one of its halves adds nothing.
        & (share[left, right] < np.minimum(alone[left], alone[right]))
    )
    left, right = left[keep], right[keep]
    labels = [f"{names[i]} and {names[j]}" for i, j in zip(left, right, strict=True)]
    return flags[:, left] * flags[:, right], labels


@lru_cache(maxsize=2)
def _table_teacher(name: str) -> Twin:
    """A ridge fit on the 20 best columns of the ranking rows."""
    table, rows = _columns(name), slice(0, RANKING_ROWS[name])
    x, y = table["x"][rows, : BASE[name]], table["y"][rows]
    ready = Prepare().fit(x)
    if name == "adult":
        fitted = glm.logistic_ridge(ready.transform(x), y)
        return Twin("binary", lambda new: fitted.predict(ready.transform(new)))
    line = glm.ridge(ready.transform(x), y)
    sd = float(np.sqrt(line.rss / (len(y) - line.d)))
    return Twin("regression", lambda new: line.predict(ready.transform(new)), sd)


def _tabular(piece: Piece, test_rows: int) -> Draw:
    table, name, base = _columns(piece.dataset), piece.dataset, BASE[piece.dataset]
    rng, first_test = generator(name, piece.seed, "rows"), int(table["first_test"])
    train = rng.choice(
        np.arange(RANKING_ROWS[name], first_test), piece.n, replace=False
    )
    later = np.arange(first_test, len(table["y"]))
    test = generator(name, "test").permutation(later)[:test_rows]
    rows = np.concatenate([train, test])
    x, y = table["x"][rows], table["y"][rows]
    task = "binary" if name == "adult" else "regression"
    truth = best = None
    if piece.labels == "twin":
        twin = _table_teacher(name)
        y, truth = twin.outcomes(x[:, :base], generator(name, piece.seed, "twin"))
        scores = twin.best(truth[piece.n :])

        def best(k: int) -> dict[str, float]:
            return scores if k >= base else {}

    elif piece.labels == "shuffled":
        y, best = _shuffled(piece, y)
    return Draw(
        task=task,
        real=_pair(x, piece.n),
        noise=_pair(_junk(piece, x[:, :base]), piece.n),
        y=_pair(y, piece.n),
        base=base,
        truth=None if truth is None else _pair(truth, piece.n),
        best=best,
    )
