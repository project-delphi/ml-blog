"""Warning lights for designs with many columns."""

from __future__ import annotations

import numpy as np


def design_facts(z: np.ndarray) -> dict[str, float]:
    """Rank, condition number and variance inflation of a prepared training design.

    The condition number is the largest singular value over the smallest one that is not
    zero. A coefficient's variance inflation factor says how much its variance grows
    because the other columns resemble its own; it is infinite once p reaches n.
    """
    n, p = z.shape
    centred = z - z.mean(axis=0)
    gram = centred.T @ centred if p <= n else centred @ centred.T
    values = np.linalg.eigvalsh(gram)
    kept = values[values > values[-1] * 1e-10]
    facts = {
        "rank": float(len(kept)),
        "condition": float(np.sqrt(kept[-1] / kept[0])),
        "vif_median": float("inf"),
        "vif_max": float("inf"),
    }
    varying = np.ptp(z, axis=0) > 0
    if len(kept) == varying.sum():
        inner = gram[np.ix_(varying, varying)]
        inflation = np.diag(np.linalg.inv(inner)) * np.diag(inner)
        facts["vif_median"] = float(np.median(inflation))
        facts["vif_max"] = float(inflation.max())
    return facts


def first_perfect(p: np.ndarray, in_sample: np.ndarray) -> float:
    """The smallest p at which the training rows are fitted perfectly, or nan.

    ``in_sample`` is a training accuracy or a training R-squared. This is where a
    classifier separates its training rows and least squares starts to interpolate, and
    where the test error of an unpenalised model peaks.
    """
    p, in_sample = np.asarray(p), np.asarray(in_sample)
    perfect = p[in_sample > 1 - 1e-9]
    return float(perfect.min()) if len(perfect) else float("nan")


def second_descent(p: np.ndarray, loss: np.ndarray) -> dict[str, float]:
    """The peak of a test curve inside its range, and how far the curve falls after it."""
    order = np.argsort(p)
    p, loss = np.asarray(p)[order], np.asarray(loss)[order]
    top = int(np.argmax(loss))
    if top in (0, len(p) - 1):
        return {"peak": float("nan"), "fall": 0.0}
    return {"peak": float(p[top]), "fall": float(loss[top] - loss[top:].min())}
