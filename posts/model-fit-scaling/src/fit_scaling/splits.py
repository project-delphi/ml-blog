"""Splits that keep the rows a model is scored on away from the rows it learnt from.

Rows without a time order get stratified folds. Monthly rows get walk-forward splits or
purged folds. In a monthly table, row t holds what was known at the end of month t, and its
outcome covers months t + 1 to t + ``horizon``. Two rows less than ``horizon`` apart share
part of their outcomes, so a random split would hand the answer to the model.
"""

from __future__ import annotations

from typing import NamedTuple

import numpy as np


class Split(NamedTuple):
    """Row numbers to learn from and row numbers to score."""

    train: np.ndarray
    test: np.ndarray


def folds(
    y: np.ndarray, k: int, rng: np.random.Generator, stratify: bool
) -> list[Split]:
    """Cut the rows into k random folds; ``stratify`` keeps the class shares in each."""
    n = len(y)
    fold = np.empty(n, dtype=int)
    if stratify:
        # Deal the shuffled rows of each class round the folds, carrying on where the last
        # class stopped, so that the folds have equal sizes too.
        dealt = 0
        for label in np.unique(y):
            rows = rng.permutation(np.flatnonzero(y == label))
            fold[rows] = (np.arange(len(rows)) + dealt) % k
            dealt += len(rows)
    else:
        fold[rng.permutation(n)] = np.arange(n) % k
    return [
        Split(np.flatnonzero(fold != j), np.flatnonzero(fold == j)) for j in range(k)
    ]


def walk_forward(
    n: int, first: int, step: int, horizon: int = 1, window: int | None = None
) -> list[Split]:
    """Refit every ``step`` months on the past only.

    Each refit happens at the end of month ``start``. It may use row s only when the outcome
    of s is complete by then, that is when s + horizon <= start. ``window`` keeps the most
    recent rows (rolling); without it the past grows (expanding).
    """
    out = []
    for start in range(first, n, step):
        stop = start - horizon + 1
        begin = 0 if window is None else max(0, stop - window)
        out.append(
            Split(np.arange(begin, stop), np.arange(start, min(start + step, n)))
        )
    return out


def purged_folds(n: int, k: int, horizon: int = 1, embargo: int = 0) -> list[Split]:
    """Score k blocks of consecutive months, with a gap on both sides of each block.

    Purging drops every training row whose outcome shares a month with a scored outcome.
    The embargo drops ``embargo`` more rows after the block, because their features look
    back into it (López de Prado 2018, chapter 7).
    """
    cuts = np.linspace(0, n, k + 1).round().astype(int)
    rows, out = np.arange(n), []
    for a, b in zip(cuts[:-1], cuts[1:], strict=True):
        before = rows[: max(0, a - horizon + 1)]
        after = rows[min(n, b + horizon - 1 + embargo) :]
        out.append(Split(np.concatenate([before, after]), rows[a:b]))
    return out


def shared_months(split: Split, horizon: int) -> int:
    """How many training rows share an outcome month with a scored row: 0 when clean."""
    gap = np.abs(split.train[:, None] - split.test[None, :])
    return int((gap.min(axis=1) < horizon).sum())


def rows_from_the_future(split: Split, horizon: int) -> int:
    """Training rows whose outcome is not complete when the first forecast is made."""
    return int((split.train + horizon > split.test.min()).sum())
