"""Recalibrate on the dev set and score on the test rows.

The sweeps store, for every set of rows, the recalibration that fits those rows best. That
describes the forecasts, but it has seen the outcomes that it is scored on. A model that
is to be used cannot be corrected that way. Here the correction is learnt from the 5-fold
forecasts of the training rows and then applied to the forecasts for the test rows.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import expit, log_softmax, logit, softmax

from . import metrics, models
from .features import Prepare, mix, out_of_fold
from .splits import folds
from .sweeps import FOLDS, Draw, Piece, generator, seed_for, stack


def learn(f: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """The intercept and the slope that give the lowest log loss.

    Forecasts for more than two classes get a slope only, which is temperature scaling.
    """
    if np.ndim(f) == 1:
        alpha, beta, _ = metrics.recalibrate_binary(f, y)
        return alpha, beta
    logs, rows = np.log(metrics.clip_rows(f)), np.arange(len(y))

    def loss(log_slope: float) -> float:
        return -log_softmax(np.exp(log_slope) * logs, axis=1)[rows, y].mean()

    found = minimize_scalar(loss, bounds=(-5, 5), method="bounded")
    return 0.0, float(np.exp(found.x))


def correct(f: np.ndarray, alpha: float, beta: float) -> np.ndarray:
    """Forecasts with the corrected odds: e to the alpha, times the odds to the power beta."""
    if np.ndim(f) == 1:
        return expit(alpha + beta * logit(np.clip(f, metrics.CLIP, 1 - metrics.CLIP)))
    return softmax(beta * np.log(metrics.clip_rows(f)), axis=1)


def run(piece: Piece, draw: Draw) -> list[dict]:
    """The log loss on the test rows, before and after the correction, at every size.

    The folds and the seeds are those of ``sweeps.grow``, so the models are the same ones.
    """
    (y, y_test), out = draw.y, []
    rng = generator(piece.dataset, piece.seed, "folds")
    splits = folds(y, FOLDS["cv5"], rng, stratify=True)
    for p in piece.ps:
        k, m = mix(piece.path, p, draw.base)
        if k > draw.real[0].shape[1]:
            break
        x, x_test = (
            np.hstack([real[:, :k], junk[:, :m]])
            for real, junk in zip(draw.real, draw.noise, strict=True)
        )
        ready = Prepare().fit(x)
        for family in piece.families:

            def fit(
                z: np.ndarray,
                target: np.ndarray,
                fold: int | str,
                name: tuple = (piece.dataset, piece.seed, p, family),
            ) -> models.Fitted:
                seed = seed_for(*name, fold)
                shape = {"size": piece.size, "classes": draw.classes}
                return models.fit(name[-1], draw.task, z, target, seed, **shape)

            dev = out_of_fold(lambda *rows: fit(*rows).predict, x, y, splits)
            alpha, beta = learn(stack(dev, splits, len(y)), y)
            f = fit(ready.transform(x), y, "all").predict(ready.transform(x_test))
            out.append(
                {
                    **piece.key,
                    "p": p,
                    "family": family,
                    "alpha": alpha,
                    "beta": beta,
                    "log_loss": metrics.log_loss(f, y_test),
                    "recalibrated": metrics.log_loss(correct(f, alpha, beta), y_test),
                }
            )
    return out
