"""Grow a model along a path and score it at every size.

A ``Piece`` is one unit of work: one data set, one way of growing, one random seed. Its
result is four tables:

* ``scores``: every metric, for each size p, family and split (the training rows, fresh
  test rows, or out-of-fold forecasts);
* ``curves``: the reliability curve behind each row of ``scores``;
* ``fits``: the fit criteria and the complexity of each full fit;
* ``designs``: the condition of each design, and the best scores that it allows.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import asdict, dataclass, field

import numpy as np

from . import glm, metrics, models
from .diagnostics import design_facts
from .features import Prepare, mix, out_of_fold
from .splits import Split, folds

FOLDS = {"cv5": 5, "cv2": 2}
CLASSIFIERS = ("mle", "ridge", "bayes", "forest", "boost", "mlp")


@dataclass(frozen=True)
class Piece:
    """One unit of work."""

    dataset: str
    seed: int
    ps: tuple[int, ...]
    path: str = "signal"
    kind: str = "gaussian"  # the noise columns of the "noise" and "interleaved" paths
    order: str = "importance"  # how the real features are ranked
    labels: str = "real"  # "real", "twin" (redrawn, truth known) or "shuffled"
    families: tuple[str, ...] = CLASSIFIERS
    schemes: tuple[str, ...] = ("cv5", "cv2")
    n: int = 1000
    size: models.Size = models.Size()

    @property
    def key(self) -> dict[str, str | int]:
        """The columns that identify this piece in every table."""
        keep = ("dataset", "labels", "path", "order", "kind", "seed")
        return {name: value for name, value in asdict(self).items() if name in keep}


@dataclass
class Draw:
    """The rows of one piece.

    Pairs hold the training rows first and the test rows second. A time series has no test
    rows. It brings its own splits, and the months that every split is scored on.
    """

    task: str
    real: tuple[np.ndarray, np.ndarray | None]  # real features, in the order they enter
    noise: tuple[np.ndarray, np.ndarray | None]
    y: tuple[np.ndarray, np.ndarray | None]
    base: int  # how many real features the noise path keeps
    truth: tuple[np.ndarray, np.ndarray | None] | None = None
    best: Callable[[int], dict[str, float]] | None = None
    classes: int = 2
    components: bool = False  # turn the real features into principal components
    schemes: dict[str, list[Split]] | None = None
    scored: np.ndarray | None = None


@dataclass
class Tables:
    """The rows of the four result tables."""

    scores: list[dict] = field(default_factory=list)
    curves: list[dict] = field(default_factory=list)
    fits: list[dict] = field(default_factory=list)
    designs: list[dict] = field(default_factory=list)


def seed_for(*parts: str | int) -> int:
    """A seed that depends only on its name, the same on every machine and every run."""
    text = "|".join(str(part) for part in parts)
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:4], "big")


def generator(*parts: str | int) -> np.random.Generator:
    """A random generator with a named seed."""
    return np.random.default_rng(seed_for(*parts))


def scorecard(
    task: str,
    forecast: np.ndarray | tuple[np.ndarray, np.ndarray],
    y: np.ndarray,
    base: np.ndarray,
    truth: np.ndarray | None,
    edges: np.ndarray | None,
) -> tuple[dict[str, float], dict[str, np.ndarray]]:
    """Every metric of one set of forecasts, and its reliability curve."""
    if task == "regression":
        mean, sd = forecast
        card = metrics.score_regression(mean, sd, y, base, edges)
        if truth is not None:
            card["mse_exact"] = float(np.mean((mean - truth) ** 2))
        return card, metrics.reliability_curve(mean, y, strategy="count")
    card = metrics.score_classification(forecast, y, base, truth)
    return card, metrics.reliability_curve(*metrics.top_label(forecast, y))


def reference(task: str, y: np.ndarray, classes: int) -> np.ndarray:
    """The forecast of somebody who has seen the outcomes but no features."""
    if task == "regression":
        return np.asarray(y.mean())
    share = np.bincount(y, minlength=classes) / len(y)
    return share if task == "classes" else share[1]


def stack(parts: list, splits: list, n: int) -> np.ndarray | tuple:
    """Put the forecasts of the folds back in the order of the rows."""
    if isinstance(parts[0], tuple):
        return tuple(stack([part[j] for part in parts], splits, n) for j in range(2))
    out = np.full((n, *parts[0].shape[1:]), np.nan)
    for split, part in zip(splits, parts, strict=True):
        out[split.test] = part
    return out


def grow(piece: Piece, draw: Draw) -> Tables:
    """Run one piece."""
    tables, task = Tables(), draw.task
    (y, y_test), n = draw.y, len(draw.y[0])
    truth = draw.truth or (None, None)
    edges = None
    if task == "regression":
        edges = np.unique(np.quantile(y, np.arange(0.1, 0.95, 0.1)))
    split_rng = generator(piece.dataset, piece.seed, "folds")
    schemes = draw.schemes or {
        name: folds(y, FOLDS[name], split_rng, stratify=task != "regression")
        for name in piece.schemes
    }
    scored = np.arange(n) if draw.scored is None else draw.scored
    everybody = reference(task, y, draw.classes)
    noise = _noise_variance(piece, draw) if task == "regression" else None

    for p in piece.ps:
        k, m = mix(piece.path, p, draw.base)
        components = k if draw.components else None
        if draw.components:
            k = draw.real[0].shape[1]
        elif k > draw.real[0].shape[1]:
            break
        x, x_test = (
            None if real is None else np.hstack([real[:, :k], junk[:, :m]])
            for real, junk in zip(draw.real, draw.noise, strict=True)
        )

        def prepare(components: int | None = components) -> Prepare:
            return Prepare(components)

        def learn(
            z: np.ndarray, target: np.ndarray, fold: int | str, p: int = p
        ) -> dict[str, models.Fitted]:
            space = glm.RowSpace(z)
            return {
                family: models.fit(
                    family,
                    task,
                    z,
                    target,
                    seed_for(piece.dataset, piece.seed, p, family, fold),
                    piece.size,
                    draw.classes,
                    space,
                    noise,
                )
                for family in piece.families
            }

        def predictor(z: np.ndarray, target: np.ndarray, fold: int) -> Callable:
            fitted = learn(z, target, fold)
            return lambda new: {name: f.predict(new) for name, f in fitted.items()}

        ready = prepare().fit(x)
        z = ready.transform(x)
        name = {**piece.key, "p": p}
        design = {**name, "real": components or k, "noise": m, **design_facts(z)}
        if draw.best is not None:
            design |= {
                f"best_{key}": v for key, v in draw.best(components or k).items()
            }
        tables.designs.append(design)

        def record(
            family: str,
            split: str,
            forecast: np.ndarray | tuple,
            target: np.ndarray,
            base: np.ndarray,
            known: np.ndarray | None,
            name: dict = name,
        ) -> None:
            card, curve = scorecard(task, forecast, target, base, known, edges)
            row = {**name, "family": family, "split": split}
            tables.scores.append({**row, **card})
            tables.curves.append({**row, **curve})

        for family, model in learn(z, y, "all").items():
            tables.fits.append({**name, "family": family, **model.facts})
            record(family, "train", model.predict(z), y, everybody, truth[0])
            if x_test is not None:
                forecast = model.predict(ready.transform(x_test))
                record(family, "test", forecast, y_test, everybody, truth[1])
        for scheme, splits in schemes.items():
            parts = out_of_fold(predictor, x, y, splits, prepare)
            base = np.empty((n, *np.shape(everybody)))
            for split in splits:
                base[split.test] = reference(task, y[split.train], draw.classes)
            known = None if truth[0] is None else truth[0][scored]
            for family in piece.families:
                forecast = stack([part[family] for part in parts], splits, n)
                late = (
                    tuple(part[scored] for part in forecast)
                    if isinstance(forecast, tuple)
                    else forecast[scored]
                )
                record(family, scheme, late, y[scored], base[scored], known)
    return tables


def _noise_variance(piece: Piece, draw: Draw) -> float:
    """The error variance that Mallows' Cp charges for.

    It should come from a model with little bias. Here that is least squares on the first
    200 real features, or on n / 5 of them when n is small, whatever the path.
    """
    y = draw.y[0]
    k = min(200, len(y) // 5, draw.real[0].shape[1])
    fitted = glm.least_squares(draw.real[0][:, :k], y)
    return fitted.rss / (len(y) - fitted.d)
