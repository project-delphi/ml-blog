"""Rolling-origin evaluation: every method forecasts from the same origins.

``run`` calls each forecaster once per fold with the fold's training values and
keeps the forecasts beside the values that came true. Scores are then plain array
arithmetic on ``(folds, horizon)`` tables, so two methods can only ever be compared
on the same origins and the same steps.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

import numpy as np

from . import metrics
from .splits import Fold, assert_ordered

Forecaster = Callable[[np.ndarray, int], "np.ndarray | tuple[np.ndarray, np.ndarray]"]


@dataclass
class Backtest:
    """Forecasts and outcomes of one series, fold by fold.

    Attributes:
        actual: What happened, one row per fold, one column per step ahead.
        origins: Position of the last training value of each fold.
        scale: In-sample mean absolute error of the seasonal naive forecast on each
            fold's training values: the denominator of MASE.
        scale2: The root mean squared counterpart: the denominator of RMSSE.
        mean: Point forecasts by method, shaped like ``actual``.
        sd: Forecast standard deviations, for the methods that state one.
    """

    actual: np.ndarray
    origins: np.ndarray
    scale: np.ndarray
    scale2: np.ndarray
    mean: dict[str, np.ndarray] = field(default_factory=dict)
    sd: dict[str, np.ndarray] = field(default_factory=dict)

    @property
    def methods(self) -> list[str]:
        """The names of the methods, in the order they were given."""
        return list(self.mean)

    def error(self, method: str) -> np.ndarray:
        """Return outcome minus forecast, per fold and step."""
        return self.actual - self.mean[method]

    def mae(self, method: str, steps: slice = slice(None)) -> float:
        """Mean absolute error over all folds and the chosen steps."""
        return float(np.mean(np.abs(self.error(method)[:, steps])))

    def rmse(self, method: str, steps: slice = slice(None)) -> float:
        """Root mean squared error over all folds and the chosen steps."""
        return float(np.sqrt(np.mean(self.error(method)[:, steps] ** 2)))

    def mase(self, method: str, steps: slice = slice(None)) -> float:
        """Mean absolute scaled error: each fold is scaled by its own training set."""
        scaled = np.abs(self.error(method)[:, steps]) / self.scale[:, None]
        return float(np.mean(scaled))

    def rmsse(self, method: str, steps: slice = slice(None)) -> float:
        """Root mean squared scaled error, scaled fold by fold."""
        scaled = self.error(method)[:, steps] ** 2 / self.scale2[:, None] ** 2
        return float(np.sqrt(np.mean(scaled)))

    def by_horizon(self, method: str, kind: str = "mae") -> np.ndarray:
        """Return the error at each step ahead, averaged over the folds."""
        e = self.error(method)
        if kind == "mae":
            return np.mean(np.abs(e), axis=0)
        if kind == "rmse":
            return np.sqrt(np.mean(e**2, axis=0))
        if kind == "bias":
            return np.mean(-e, axis=0)
        raise ValueError(kind)

    def by_origin(self, method: str) -> np.ndarray:
        """Return the mean absolute error of each fold."""
        return np.mean(np.abs(self.error(method)), axis=1)


def run(
    y: np.ndarray,
    forecasters: dict[str, Forecaster],
    folds: Iterable[Fold],
    period: int = 1,
) -> Backtest:
    """Forecast every fold with every method.

    Args:
        y: The series.
        forecasters: By name, a function of (training values, steps) that returns
            the forecasts for the next ``steps`` values, or a pair (mean, sd).
        folds: The splits, as ``splits.rolling_origin`` yields them.
        period: Seasonal period m of the scale in MASE and RMSSE.

    Returns:
        The ``Backtest``. With a gap, a method forecasts ``gap + horizon`` steps
        and only the last ``horizon`` are kept.
    """
    y = np.asarray(y, float)
    folds = list(folds)
    if not folds:
        raise ValueError("no fold fits in the series")
    horizon = folds[0].horizon
    out = Backtest(
        actual=np.array([y[f.test] for f in folds]),
        origins=np.array([f.origin for f in folds]),
        scale=np.empty(len(folds)),
        scale2=np.empty(len(folds)),
    )
    for name in forecasters:
        out.mean[name] = np.empty((len(folds), horizon))
    for i, fold in enumerate(folds):
        assert_ordered(fold, len(y))
        train = y[fold.train]
        out.scale[i] = metrics.naive_scale(train, period, 1)
        out.scale2[i] = metrics.naive_scale(train, period, 2)
        for name, forecast in forecasters.items():
            got = forecast(train, fold.gap + fold.horizon)
            if isinstance(got, tuple):
                mean, sd = got
                if name not in out.sd:
                    out.sd[name] = np.empty((len(folds), horizon))
                out.sd[name][i] = np.asarray(sd, float)[fold.gap :]
            else:
                mean = got
            out.mean[name][i] = np.asarray(mean, float)[fold.gap :]
    return out
