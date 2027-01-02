"""Six model families behind one interface.

``fit`` returns a ``Fitted`` with two things: ``predict``, which gives probabilities (or the
mean and the standard deviation of a normal forecast), and ``facts``, the fit criteria and
the complexity of the model where they are defined. Criteria are in nats per row; see
``criteria``.
"""

from __future__ import annotations

import warnings
from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np

from . import criteria, glm
from .splits import folds

FAMILIES = {
    "mle": "Unpenalised GLM",
    "ridge": "Ridge GLM",
    "bayes": "Bayesian GLM",
    "forest": "Random forest",
    "boost": "Boosted trees",
    "mlp": "Neural network",
}


@dataclass(frozen=True)
class Size:
    """How large the fitted machines are; the smoke run uses small ones."""

    trees: int = 200
    rounds: int = 100
    epochs: int = 100
    hidden: int = 64
    draws: int = 1000


@dataclass
class Fitted:
    """A fitted model."""

    predict: Callable[[np.ndarray], np.ndarray | tuple[np.ndarray, np.ndarray]]
    facts: dict[str, float] = field(default_factory=dict)


def fit(
    family: str,
    task: str,
    x: np.ndarray,
    y: np.ndarray,
    seed: int,
    size: Size = Size(),
    classes: int = 2,
    space: glm.RowSpace | None = None,
    noise: float | None = None,
) -> Fitted:
    """Fit one family. ``task`` is "binary", "classes" or "regression".

    ``space`` is the row space of x, shared by the linear families. ``noise`` is the error
    variance that Mallows' Cp charges for.
    """
    if family in ("mle", "ridge", "bayes"):
        space = space or glm.RowSpace(x)
        rng = np.random.default_rng(seed)
        if task == "classes":
            return _class_glm(family, x, y, rng, space, classes)
        if task == "regression":
            return _linear_model(family, x, y, rng, space, size, noise)
        return _binary_glm(family, x, y, rng, space, size)
    if family in ("forest", "boost", "mlp"):
        return _machine(family, task, x, y, seed, size, classes)
    raise ValueError(f"unknown family: {family}")


def charged(loss: float, d: float, n: int) -> dict[str, float]:
    """In-sample loss per row plus what every criterion charges for d parameters."""
    return {
        "d": float(d),
        "aic": criteria.aic(loss, d, n),
        "aicc": criteria.aicc(loss, d, n),
        "bic": criteria.bic(loss, d, n),
    }


def sampled(draws: np.ndarray) -> dict[str, float]:
    """WAIC and PSIS-LOO from the log-likelihoods of posterior draws."""
    loo = criteria.psis_loo(draws)
    keep = ("loo", "loo_d", "khat_bad", "khat_max")
    return {**criteria.waic(draws), **{key: loo[key] for key in keep}}


# ---- generalised linear models -------------------------------------------------------------


def _count(space: glm.RowSpace) -> int:
    """Free parameters of an unpenalised fit: the rank of the design, and an intercept.

    A column that repeats others, or adds them up, gives the fit nothing new to choose. The
    rank is the one that ``design_facts`` stores and that least squares charges for.
    """
    values = np.linalg.eigvalsh(space.train.T @ space.train)
    return int((values > values[-1] * 1e-10).sum()) + 1


def _binary_glm(
    family: str,
    x: np.ndarray,
    y: np.ndarray,
    rng: np.random.Generator,
    space: glm.RowSpace,
    size: Size,
) -> Fitted:
    n = len(y)
    if family == "bayes":
        found = glm.bayes_logistic(x, y, rng, size.draws, space)
        facts = {
            **sampled(found.draws),
            "d": found.fit.d,
            "penalty": found.fit.lam / n,
        }
        return Fitted(found.predict, facts)
    if family == "mle":
        found = glm.logistic(x, y, space)
        return Fitted(found.predict, charged(found.loss / n, _count(space), n))
    found = glm.logistic_ridge(x, y, space)
    facts = charged(found.loss / n, found.d, n)
    return Fitted(found.predict, {**facts, "penalty": found.lam / n})


def _class_glm(
    family: str,
    x: np.ndarray,
    y: np.ndarray,
    rng: np.random.Generator,
    space: glm.RowSpace,
    classes: int,
) -> Fitted:
    n = len(y)
    if family == "mle":
        found = glm.softmax_mle(x, y, classes, space)
        d = (classes - 1) * _count(space)
        return Fitted(found.predict, charged(found.loss / n, d, n))
    if family == "bayes":
        # With ten separable classes the posterior is too lopsided for the normal
        # approximation: its WAIC came out at 30 nats where the test loss was near 1.
        raise ValueError("the Bayesian family has two classes or a numeric outcome")
    found = glm.softmax_ridge(x, y, classes, folds(y, 3, rng, stratify=True), space)
    facts = charged(found.loss / n, glm.softmax_d(found, rng), n)
    return Fitted(found.predict, {**facts, "penalty": found.lam / n})


def _linear_model(
    family: str,
    x: np.ndarray,
    y: np.ndarray,
    rng: np.random.Generator,
    space: glm.RowSpace,
    size: Size,
    noise: float | None,
) -> Fitted:
    n = len(y)
    if family == "bayes":
        found = glm.bayes_linear(x, y, rng, size.draws, space)
        facts = {
            **sampled(found.draws),
            "d": found.fit.d,
            "penalty": found.fit.lam / n,
        }
        return Fitted(found.predict, facts)
    found = (
        glm.least_squares(x, y, space) if family == "mle" else glm.ridge(x, y, space)
    )
    # Once p reaches n - 1 the residuals are rounding errors and the likelihood is infinite,
    # so no criterion that starts from the likelihood is defined.
    left = found.rss / n if found.rss / n > 1e-12 * np.var(y) else 0.0
    # Least squares states the spread that AIC assumes, the one that maximises the
    # likelihood. Ridge states the spread of its leave-one-out errors.
    sd = np.sqrt(left if family == "mle" else found.left_out)
    facts = {
        "d": found.d,
        "penalty": found.lam / n,
        "d_new": found.new_row_parameters(x),
    }
    if left > 0:
        loss = 0.5 * (np.log(2 * np.pi * left) + 1)
        facts.update(charged(float(loss), found.d, n))
        if noise is not None:
            facts["cp"] = criteria.mallows_cp(left, noise, found.d, n)

    def predict(new: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return found.predict(new), np.full(len(new), sd)

    return Fitted(predict, facts)


# ---- machines that are not linear --------------------------------------------------------------


def _booster(task: str, seed: int, size: Size) -> object:
    import lightgbm

    options = {
        "n_estimators": size.rounds,
        "learning_rate": 0.1,
        "num_leaves": 8,
        "min_child_samples": 10,
        "colsample_bytree": 0.5,
        "max_bin": 31,
        "n_jobs": 1,
        "deterministic": True,
        "force_col_wise": True,
        "random_state": seed,
        "verbosity": -1,
    }
    if task == "regression":
        return lightgbm.LGBMRegressor(**options)
    return lightgbm.LGBMClassifier(**options)


def _forest(task: str, seed: int, size: Size, scored: bool = True) -> object:
    from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

    options = {"n_estimators": size.trees, "oob_score": scored, "random_state": seed}
    if task == "regression":
        return RandomForestRegressor(max_features="sqrt", **options)
    return RandomForestClassifier(**options)


def _network(task: str, seed: int, size: Size) -> object:
    from sklearn.neural_network import MLPClassifier, MLPRegressor

    options = {
        "hidden_layer_sizes": (size.hidden,),
        "alpha": 1e-3,
        "batch_size": 32,
        "max_iter": size.epochs,
        "random_state": seed,
    }
    return (MLPRegressor if task == "regression" else MLPClassifier)(**options)


def _machine(
    family: str,
    task: str,
    x: np.ndarray,
    y: np.ndarray,
    seed: int,
    size: Size,
    classes: int,
) -> Fitted:
    make = {"boost": _booster, "forest": _forest, "mlp": _network}[family]
    with warnings.catch_warnings():
        # Networks stop after a fixed number of passes, and LightGBM was given no names.
        warnings.simplefilter("ignore")
        if task == "regression":
            return _regression_machine(family, make, x, y, seed, size)
        model = make(task, seed, size).fit(x, y)
    if len(model.classes_) < classes:
        raise ValueError("a training fold lacks one of the classes")
    share = np.bincount(y, minlength=classes) / len(y)

    def soften(raw: np.ndarray) -> np.ndarray:
        # One extra tree that votes the class shares, so that no forest says "never".
        return (
            (size.trees * raw + share) / (size.trees + 1) if family == "forest" else raw
        )

    def predict(new: np.ndarray) -> np.ndarray:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            raw = soften(model.predict_proba(new))
        return raw[:, 1] if task == "binary" else raw

    facts = {}
    if family == "forest":
        # A forest averages training outcomes, so the trace of its smoother is the average
        # number of leaves; with K classes there are K - 1 free smoothers.
        leaves = np.mean([tree.get_n_leaves() for tree in model.estimators_])
        votes = model.oob_decision_function_
        seen = np.isfinite(votes).all(
            axis=1
        )  # a row can be in every bag of a tiny forest
        chance = soften(votes[seen])[np.arange(seen.sum()), y[seen]]
        facts = {
            "d": float((classes - 1) * leaves),
            "oob": float(-np.log(chance).mean()),
        }
    return Fitted(predict, facts)


def _regression_machine(
    family: str, make: Callable, x: np.ndarray, y: np.ndarray, seed: int, size: Size
) -> Fitted:
    """A mean from the machine and a spread from rows that the machine did not see."""
    centre, scale = float(y.mean()), float(y.std())
    z = (y - centre) / scale
    model = make("regression", seed, size).fit(x, z)
    facts = {}
    if family == "forest":
        errors = z - model.oob_prediction_
        errors = errors[np.isfinite(errors)]
        sd = float(np.sqrt(np.mean(errors**2)))
        leaves = np.mean([tree.get_n_leaves() for tree in model.estimators_])
        loss = 0.5 * np.log(2 * np.pi * (sd * scale) ** 2) + 0.5
        facts = {"d": float(leaves), "oob": float(loss)}
    else:
        order = np.random.default_rng(seed).permutation(len(y))
        hold = order[: len(y) // 5]
        rest = order[len(y) // 5 :]
        trial = make("regression", seed, size).fit(x[rest], z[rest])
        sd = float(np.sqrt(np.mean((z[hold] - trial.predict(x[hold])) ** 2)))

    def predict(new: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            mean = model.predict(new)
        return centre + scale * mean, np.full(len(new), sd * scale)

    return Fitted(predict, facts)
