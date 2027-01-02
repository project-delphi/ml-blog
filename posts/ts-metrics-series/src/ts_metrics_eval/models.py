"""The models of the series: regressions on lagged values, ETS and ARIMA.

``LagModel`` turns a series into a table. The row made at time s holds the values
known at s, and its label is y[s + h]. Two ways of forecasting several steps:

- *recursive*: fit one model for h = 1 and feed its forecasts back in as inputs;
- *direct*: fit a separate model for every h.

Everything that is estimated (the scaler, the weights) is fitted by ``fit`` on the
rows it is given, and ``splits.assert_future_blind`` tests that.
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass, field

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .seeds import seed_for
from .splits import assert_labels_known


def season_position(t: np.ndarray, period: int, harmonics: int) -> np.ndarray:
    """Return sines and cosines of the position of time t in its season."""
    if period <= 1 or harmonics < 1:
        return np.empty((len(t), 0))
    angle = 2 * np.pi * (np.asarray(t) % period)[:, None] / period
    k = np.arange(1, harmonics + 1)[None, :]
    return np.hstack([np.sin(k * angle), np.cos(k * angle)])


@dataclass
class LagModel:
    """A regression of y[s + h] on the values known at time s.

    Attributes:
        lags: How many recent values to use: y[s], y[s-1], ..., y[s-lags+1].
        period: Seasonal period m. With m > 1 the row also gets the value one
            season before the target, y[s + h - m * ceil(h / m)].
        harmonics: Number of sine and cosine pairs for the target's position in
            the season. The calendar is known ahead, so this is no leak.
        kind: "ridge" (scaled inputs, then ridge regression) or "gbdt"
            (scikit-learn's histogram gradient boosting).
        strategy: "recursive" or "direct".
        alpha: Ridge penalty.
        difference: Learn y[s + h] - y[s] and add y[s] back. Trees need this on
            a series with a trend, because a tree cannot forecast a value that is
            larger than any it has seen.
        name: Seeds the boosted trees.
        horizons: For a direct model, the horizons to fit. ``None`` fits every
            one. ``predict`` returns NaN at a horizon that has no model.
    """

    lags: int
    period: int = 1
    harmonics: int = 0
    kind: str = "ridge"
    strategy: str = "recursive"
    alpha: float = 1.0
    difference: bool = False
    name: str = "lag-model"
    horizons: tuple[int, ...] | None = None
    fitted: dict = field(default_factory=dict, repr=False)

    # ------------------------------------------------------------ the table

    @property
    def first_row(self) -> int:
        """The earliest time with a full row, for any horizon."""
        return max(self.lags - 1, self.period - 1 if self.period > 1 else 0)

    def row(self, y: np.ndarray, s: np.ndarray, h: int) -> np.ndarray:
        """Return the inputs of the rows made at times ``s`` for horizon ``h``."""
        y, s = np.asarray(y, float), np.asarray(s)
        base = y[s] if self.difference else 0.0
        columns = [y[s - k] - base for k in range(self.lags)]
        if self.period > 1:
            back = self.period * int(np.ceil(h / self.period))
            columns.append(y[s + h - back] - base)
        X = np.column_stack(columns)
        return np.hstack([X, season_position(s + h, self.period, self.harmonics)])

    def table(self, y: np.ndarray, h: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Return inputs, labels and label times of every row that y allows."""
        y = np.asarray(y, float)
        s = np.arange(self.first_row, len(y) - h)
        label = y[s + h] - (y[s] if self.difference else 0.0)
        return self.row(y, s, h), label, s + h

    # ------------------------------------------------------------- fitting

    def _new(self, h: int):
        if self.kind == "ridge":
            return make_pipeline(StandardScaler(), Ridge(alpha=self.alpha))
        if self.kind == "gbdt":
            return HistGradientBoostingRegressor(
                max_iter=200,
                learning_rate=0.08,
                max_leaf_nodes=15,
                min_samples_leaf=10,
                l2_regularization=1.0,
                random_state=seed_for(self.name, h) % (2**31),
            )
        raise ValueError(self.kind)

    def fit(self, train: np.ndarray, horizon: int) -> LagModel:
        """Fit on a training series whose last value is the forecast origin."""
        train = np.asarray(train, float)
        origin = len(train) - 1
        steps = [1] if self.strategy == "recursive" else range(1, horizon + 1)
        if self.strategy == "direct" and self.horizons is not None:
            steps = [h for h in self.horizons if h <= horizon]
        self.fitted = {}
        for h in steps:
            X, label, when = self.table(train, h)
            # No label may lie after the origin. The table cannot make one, and
            # the check keeps it that way if the table is ever changed.
            assert_labels_known(when, origin)
            self.fitted[h] = self._new(h).fit(X, label)
        return self

    def predict(self, history: np.ndarray, horizon: int) -> np.ndarray:
        """Forecast steps 1..horizon after the end of ``history``."""
        history = np.asarray(history, float)
        if self.strategy == "direct":
            s = np.array([len(history) - 1])
            base = history[-1] if self.difference else 0.0
            return np.array(
                [
                    base + self.fitted[h].predict(self.row(history, s, h))[0]
                    if h in self.fitted
                    else np.nan
                    for h in range(1, horizon + 1)
                ]
            )
        path = np.concatenate([history, np.empty(horizon)])
        for i in range(horizon):
            s = np.array([len(history) - 1 + i])
            base = path[s[0]] if self.difference else 0.0
            path[s[0] + 1] = base + self.fitted[1].predict(self.row(path, s, 1))[0]
        return path[len(history) :]

    def forecast(self, train: np.ndarray, horizon: int) -> np.ndarray:
        """Fit on ``train`` and forecast the next ``horizon`` steps."""
        return self.fit(train, horizon).predict(train, horizon)


# ------------------------------------------------------------------ ETS, ARIMA


def ets(
    train: np.ndarray,
    horizon: int,
    period: int = 1,
    *,
    trend: str | None = "add",
    damped: bool = True,
    seasonal: str | None = "add",
    error: str = "add",
) -> tuple[np.ndarray, np.ndarray]:
    """Forecast with exponential smoothing. Return the mean and sd at each step.

    The sd comes from the model's own 68.27% interval, which is exact for additive
    errors without multiplicative parts and simulated otherwise (with a fixed seed).
    """
    import pandas as pd
    from statsmodels.tsa.exponential_smoothing.ets import ETSModel

    if period <= 1 or len(train) < 2 * period:
        seasonal = None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = ETSModel(
            # A pandas series: the prediction code reads an index off its result.
            pd.Series(np.asarray(train, float)),
            error=error,
            trend=trend,
            damped_trend=damped and trend is not None,
            seasonal=seasonal,
            seasonal_periods=period if seasonal else None,
        )
        fit = model.fit(disp=False, maxiter=2000)
        n = len(train)
        prediction = fit.get_prediction(
            start=n,
            end=n + horizon - 1,
            simulate_repetitions=2000,
            random_state=seed_for("ets", n) % (2**31),
        )
        mean = np.asarray(prediction.predicted_mean, float)
        band = np.asarray(prediction.pred_int(alpha=1 - 0.6827), float)
    return mean, (band[:, 1] - band[:, 0]) / 2


def arima(
    train: np.ndarray,
    horizon: int,
    order: tuple[int, int, int],
    seasonal_order: tuple[int, int, int, int] = (0, 0, 0, 0),
    *,
    trend: str | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Forecast with a (seasonal) ARIMA model. Return the mean and sd at each step."""
    from statsmodels.tsa.arima.model import ARIMA

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = ARIMA(
            np.asarray(train, float),
            order=order,
            seasonal_order=seasonal_order,
            trend=trend,
        ).fit()
        ahead = fit.get_forecast(horizon)
    return np.asarray(ahead.predicted_mean, float), np.asarray(ahead.se_mean, float)


def arima_params(
    train: np.ndarray,
    order: tuple[int, int, int],
    seasonal_order: tuple[int, int, int, int] = (0, 0, 0, 0),
) -> np.ndarray:
    """Fit a (seasonal) ARIMA model and return its parameters."""
    from statsmodels.tsa.arima.model import ARIMA

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = ARIMA(
            np.asarray(train, float), order=order, seasonal_order=seasonal_order
        ).fit()
    return np.asarray(fit.params, float)


def arima_apply(
    history: np.ndarray,
    params: np.ndarray,
    horizon: int,
    order: tuple[int, int, int],
    seasonal_order: tuple[int, int, int, int] = (0, 0, 0, 0),
) -> np.ndarray:
    """Forecast from ``history`` with parameters that were fitted earlier.

    Nothing is estimated here. The Kalman filter runs over ``history`` to find the
    state at its end, so ``history`` only needs to be long enough for that.
    """
    from statsmodels.tsa.arima.model import ARIMA

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = ARIMA(
            np.asarray(history, float), order=order, seasonal_order=seasonal_order
        )
        return np.asarray(model.smooth(params).forecast(horizon), float)


def arima_apply_every(
    history: np.ndarray,
    params: np.ndarray,
    steps: tuple[int, ...],
    order: tuple[int, int, int],
    seasonal_order: tuple[int, int, int, int] = (0, 0, 0, 0),
) -> np.ndarray:
    """Forecast from every time in ``history`` at once, with fitted parameters.

    Row t holds the forecasts of y[t + h], for each h in ``steps``, made with
    y[0], ..., y[t]. One pass of the Kalman filter gives the state a[t] at every
    t, and the forecast h steps on is Z T^h a[t]: T moves the state one step, and
    Z reads the series off it. The first rows, where the filter has seen little
    of the series, are poor and should be dropped.
    """
    from statsmodels.tsa.arima.model import ARIMA

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = ARIMA(
            np.asarray(history, float), order=order, seasonal_order=seasonal_order
        )
        kalman = model.filter(params).filter_results
    reads, moves = kalman.design[:, :, 0], kalman.transition[:, :, 0]
    state = kalman.filtered_state  # one column per time
    return np.column_stack(
        [(reads @ np.linalg.matrix_power(moves, h) @ state)[0] for h in steps]
    )


def _ets_model(train: np.ndarray, period: int):
    import pandas as pd
    from statsmodels.tsa.exponential_smoothing.ets import ETSModel

    # The starting level, slope and season come from the first seasons of the
    # series by a fixed rule, so the only parameters are the smoothing weights and
    # they carry over to another stretch of the series.
    return ETSModel(
        pd.Series(np.asarray(train, float)),
        error="add",
        trend="add",
        damped_trend=True,
        seasonal="add",
        seasonal_periods=period,
        initialization_method="heuristic",
    )


def ets_params(train: np.ndarray, period: int) -> np.ndarray:
    """Fit additive damped-trend exponential smoothing; return its weights."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = _ets_model(train, period).fit(disp=False, maxiter=2000)
    return np.asarray(fit.params, float)


def ets_apply(
    history: np.ndarray, params: np.ndarray, horizon: int, period: int
) -> np.ndarray:
    """Forecast from ``history`` with smoothing weights that were fitted earlier."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        result = _ets_model(history, period).smooth(params)
        return np.asarray(result.forecast(horizon), float)


def ar_least_squares(
    train: np.ndarray, horizon: int, p: int
) -> tuple[np.ndarray, float]:
    """Fit an AR(p) with a constant by least squares and iterate it forward.

    Returns:
        The forecasts for steps 1..horizon, and the sd of the one-step residuals.
    """
    y = np.asarray(train, float)
    X = np.column_stack(
        [np.ones(len(y) - p)] + [y[p - k : len(y) - k] for k in range(1, p + 1)]
    )
    beta, *_ = np.linalg.lstsq(X, y[p:], rcond=None)
    sd = float(np.std(y[p:] - X @ beta, ddof=p + 1))
    path = np.concatenate([y, np.empty(horizon)])
    for i in range(len(y), len(y) + horizon):
        path[i] = beta[0] + beta[1:] @ path[i - p : i][::-1]
    return path[len(y) :], sd
