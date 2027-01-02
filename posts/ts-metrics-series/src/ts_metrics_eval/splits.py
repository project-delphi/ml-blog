"""Rolling-origin splits, and assertions that catch a look at the future.

A *fold* trains on the past and tests on what follows:

    |<------ train ------>|<- gap ->|<--- test --->|
    lo                 origin                origin + gap + horizon

``origin`` is the index of the last observation that the model may use. An
*expanding* window keeps ``lo`` at 0; a *sliding* window keeps the training length
fixed. The *gap* (or embargo) leaves out the steps between the two.

The assertions are for tests and for the top of an experiment. They raise
``LeakageError``, which is an ``AssertionError``.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass

import numpy as np

from .seeds import rng


class LeakageError(AssertionError):
    """A forecast used something that was not known at its origin."""


@dataclass(frozen=True)
class Fold:
    """One train/test split of a series, as positions in it."""

    lo: int
    origin: int
    gap: int
    horizon: int

    @property
    def train(self) -> np.ndarray:
        """Positions of the training observations, ``lo`` to ``origin``."""
        return np.arange(self.lo, self.origin + 1)

    @property
    def test(self) -> np.ndarray:
        """Positions of the test observations, after the gap."""
        start = self.origin + self.gap + 1
        return np.arange(start, start + self.horizon)


def rolling_origin(
    n: int,
    horizon: int,
    *,
    initial: int,
    step: int = 1,
    window: int | None = None,
    gap: int = 0,
) -> Iterator[Fold]:
    """Yield the folds of a rolling-origin evaluation, oldest first.

    Args:
        n: Length of the series.
        horizon: Number of test steps per fold.
        initial: Number of training observations in the first fold.
        step: How far the origin moves between folds.
        window: Fixed training length (a sliding window). ``None`` keeps every
            observation since the start (an expanding window).
        gap: Steps left out between the end of training and the start of testing.

    Yields:
        A ``Fold`` for every origin whose whole test block lies inside the series.
    """
    if initial < 1 or horizon < 1 or step < 1 or gap < 0:
        raise ValueError("initial, horizon and step must be positive, gap not negative")
    if window is not None and window > initial:
        raise ValueError(
            "a sliding window cannot be longer than the first training set"
        )
    origin = initial - 1
    while origin + gap + horizon <= n - 1:
        lo = 0 if window is None else origin - window + 1
        yield Fold(lo, origin, gap, horizon)
        origin += step


def kfold_random(n: int, k: int, *names: object) -> list[np.ndarray]:
    """Return k random test sets that partition 0..n-1. The wrong tool for a series.

    It is here so that Part 1 can measure what it does.
    """
    order = rng("kfold", *names).permutation(n)
    return [np.sort(part) for part in np.array_split(order, k)]


# ------------------------------------------------------------- assertions


def assert_ordered(fold: Fold, n: int | None = None) -> None:
    """Check that every training position precedes every test position."""
    if fold.lo < 0 or fold.origin < fold.lo:
        raise LeakageError(f"empty or negative training window in {fold}")
    if fold.train.max() >= fold.test.min():
        raise LeakageError(f"training reaches into the test block in {fold}")
    if fold.test.min() - fold.train.max() - 1 != fold.gap:
        raise LeakageError(f"the gap of {fold} is not {fold.gap} steps")
    if n is not None and fold.test.max() > n - 1:
        raise LeakageError(f"the test block of {fold} runs off the series")


def assert_labels_known(label_times: np.ndarray, origin: int) -> None:
    """Check that every training label had been observed by the origin.

    A row made at time s to predict h steps ahead has its label at s + h. It may be
    trained on only if s + h <= origin.
    """
    label_times = np.asarray(label_times)
    if label_times.size and label_times.max() > origin:
        late = int(np.sum(label_times > origin))
        raise LeakageError(
            f"{late} training labels lie after the origin {origin}: "
            f"the latest is at {int(label_times.max())}"
        )


def assert_fitted_on(seen: np.ndarray, fold: Fold) -> None:
    """Check that a preprocessing step was fitted on training positions only."""
    seen = np.asarray(seen)
    outside = np.setdiff1d(seen, fold.train)
    if outside.size:
        raise LeakageError(
            f"a step was fitted on {outside.size} positions outside the training "
            f"window, for example {int(outside[0])}"
        )


def assert_future_blind(
    forecast: Callable[[np.ndarray, int], np.ndarray],
    y: np.ndarray,
    origin: int,
    horizon: int,
    *names: object,
    atol: float = 1e-9,
) -> None:
    """Check that a forecast does not change when the future does.

    ``forecast(series, origin)`` must return the forecasts for the ``horizon`` steps
    after ``origin``, given the whole array. It is called twice: on ``y``, and on a
    copy whose values after the origin are replaced by noise. A procedure that
    respects the origin returns the same numbers both times. This catches any leak,
    whatever its cause: a scaler fitted on all rows, a label that overlaps the
    test block, a smoother that looks ahead, an input read at the hour it forecasts.

    ``y`` may be a table with one row per time and one column per reading. Then
    every column is replaced after the origin.
    """
    y = np.asarray(y, float)
    scrambled = y.copy()
    past = y[: origin + 1]
    spread = np.nanstd(past, axis=0)
    spread = np.where(spread > 0, spread, 1.0)
    noise = rng("future-blind", *names).standard_normal(y[origin + 1 :].shape)
    scrambled[origin + 1 :] = np.nanmean(past, axis=0) + 10 * spread * noise
    first = np.asarray(forecast(y, origin), float)
    second = np.asarray(forecast(scrambled, origin), float)
    if first.shape != (horizon,) or second.shape != (horizon,):
        raise ValueError(f"expected {horizon} forecasts, got {first.shape}")
    if not np.allclose(first, second, atol=atol, rtol=0, equal_nan=True):
        worst = float(np.nanmax(np.abs(first - second)))
        raise LeakageError(
            f"the forecast at origin {origin} moved by up to {worst:.4g} when only "
            "later values changed, so it used them"
        )
