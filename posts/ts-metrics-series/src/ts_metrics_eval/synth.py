"""A synthetic series with a known truth, for auditing metrics.

The generator writes a series as signal plus noise,

    y[t] = signal[t] + u[t],        u[t] = ar * u[t-1] + sd[t] * eps[t],

with ``eps`` standard normal. Because ``signal``, ``ar`` and ``sd`` are known, so is
the best possible forecast: ``oracle`` returns its mean and standard deviation at
every horizon. A metric that ranks some model above the oracle is wrong on that
series, and this is how Part 10 tests metrics.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

from .seeds import rng

INPUT_AR = 0.8  # AR(1) coefficient of an irrelevant covariate


@dataclass(frozen=True)
class Spec:
    """What the series is made of. Every field has a neutral default.

    Attributes:
        n: Number of observations.
        period: Seasonal period m, in steps.
        level: Mean of the series at t = 0.
        trend: Rise per step, as a fraction of ``level``.
        season: Seasonal swing, as a fraction of ``level`` (peak to mean).
        changepoints: Pairs (position in [0, 1], jump as a fraction of ``level``).
        slope_changes: Pairs (position in [0, 1], change of ``trend``).
        noise: Standard deviation of the innovations, as a fraction of ``level``.
        ar: AR(1) coefficient of the noise, in (-1, 1).
        hetero: Ratio of the noise sd in loud stretches to that in quiet ones.
        loud: Pairs (start, end) in [0, 1] that mark the loud stretches.
        n_irrelevant: Number of covariates that have nothing to do with ``y``.
        multiplicative: Grow season and noise in proportion to the level.
    """

    n: int = 360
    period: int = 12
    level: float = 100.0
    trend: float = 0.0
    season: float = 0.0
    changepoints: tuple[tuple[float, float], ...] = ()
    slope_changes: tuple[tuple[float, float], ...] = ()
    noise: float = 0.05
    ar: float = 0.0
    hetero: float = 1.0
    loud: tuple[tuple[float, float], ...] = ((0.5, 1.0),)
    n_irrelevant: int = 0
    multiplicative: bool = False

    def with_(self, **changes: object) -> Spec:
        """Return a copy with some fields changed."""
        return replace(self, **changes)


@dataclass(frozen=True)
class Synthetic:
    """A generated series and the truth behind it."""

    y: np.ndarray
    signal: np.ndarray
    sd: np.ndarray
    ar: float
    period: int
    irrelevant: np.ndarray
    spec: Spec = field(repr=False)


def seasonal_profile(period: int) -> np.ndarray:
    """Return one fixed seasonal shape of the given period: mean 0, peak 1."""
    if period <= 1:
        return np.zeros(1)
    t = np.arange(period) / period
    shape = np.sin(2 * np.pi * t) + 0.4 * np.sin(4 * np.pi * t + 0.7)
    shape -= shape.mean()
    return shape / np.abs(shape).max()


def signal_of(spec: Spec) -> np.ndarray:
    """Return the noise-free path: level, trend, jumps and season."""
    t = np.arange(spec.n)
    slope = np.full(spec.n, spec.trend)
    for where, change in spec.slope_changes:
        slope[int(round(where * spec.n)) :] += change
    base = spec.level * (1 + np.concatenate([[0.0], np.cumsum(slope[1:])]))
    for where, jump in spec.changepoints:
        base[int(round(where * spec.n)) :] += spec.level * jump
    season = seasonal_profile(spec.period)[t % max(spec.period, 1)]
    scale = base if spec.multiplicative else spec.level
    return base + spec.season * scale * season


def sd_of(spec: Spec, signal: np.ndarray) -> np.ndarray:
    """Return the standard deviation of the innovation at each step."""
    sd = np.full(spec.n, spec.noise * spec.level)
    if spec.multiplicative:
        sd = spec.noise * np.abs(signal)
    if spec.hetero != 1.0:
        for start, end in spec.loud:
            sd[int(round(start * spec.n)) : int(round(end * spec.n))] *= spec.hetero
    return sd


def generate(spec: Spec, *names: object) -> Synthetic:
    """Draw one series from the spec. The names seed the draw."""
    gen = rng("synth", *names)
    signal = signal_of(spec)
    sd = sd_of(spec, signal)

    # The covariates and the noise have separate generators, so that adding a
    # covariate never changes y.
    irrelevant = np.empty((spec.n, spec.n_irrelevant))
    for j in range(spec.n_irrelevant):
        irrelevant[:, j] = _ar1(gen, spec.n, INPUT_AR)

    eps = rng("synth-noise", *names).standard_normal(spec.n)
    u = np.empty(spec.n)
    # Start the noise in its stationary distribution.
    u[0] = sd[0] * eps[0] / np.sqrt(1 - spec.ar**2)
    for t in range(1, spec.n):
        u[t] = spec.ar * u[t - 1] + sd[t] * eps[t]
    return Synthetic(
        y=signal + u,
        signal=signal,
        sd=sd,
        ar=spec.ar,
        period=spec.period,
        irrelevant=irrelevant,
        spec=spec,
    )


def _ar1(gen: np.random.Generator, n: int, phi: float) -> np.ndarray:
    """Return a stationary AR(1) path with variance 1."""
    eps = gen.standard_normal(n) * np.sqrt(1 - phi**2)
    x = np.empty(n)
    x[0] = gen.standard_normal()
    for t in range(1, n):
        x[t] = phi * x[t - 1] + eps[t]
    return x


def oracle(
    series: Synthetic, origin: int, horizon: int
) -> tuple[np.ndarray, np.ndarray]:
    """Return the true forecast mean and sd for steps origin+1 .. origin+horizon.

    ``origin`` is the index of the last observed value. The oracle knows the signal
    and the noise law, and has seen ``y`` up to the origin:

        mean[h] = signal[origin+h] + ar**h * u[origin]
        var[h]  = sum over j < h of ar**(2j) * sd[origin+h-j]**2
    """
    u_now = series.y[origin] - series.signal[origin]
    steps = np.arange(1, horizon + 1)
    mean = series.signal[origin + steps] + series.ar**steps * u_now
    var = np.empty(horizon)
    for i, h in enumerate(steps):
        j = np.arange(h)
        var[i] = np.sum(series.ar ** (2 * j) * series.sd[origin + h - j] ** 2)
    return mean, np.sqrt(var)


def oracle_steps(
    series: Synthetic, first: int, last: int
) -> tuple[np.ndarray, np.ndarray]:
    """Return the true one-step forecast of each of y[first], ..., y[last - 1].

    The numbers of ``oracle(series, t - 1, 1)`` for every t, in one pass:

        mean[t] = signal[t] + ar * u[t-1],        sd[t] = sd of the shock at t

    The outcome minus this mean is the shock ``sd[t] * eps[t]`` and nothing else,
    which is why no forecast made at t - 1 can do better.
    """
    if not 1 <= first <= last <= len(series.y):
        raise ValueError("need 1 <= first <= last <= the length of the series")
    t = np.arange(first, last)
    u = series.y[t - 1] - series.signal[t - 1]
    return series.signal[t] + series.ar * u, series.sd[t].copy()


def intermittent(
    n_series: int,
    n: int,
    *names: object,
    mean_gap: tuple[float, float] = (2.0, 20.0),
    mean_size: tuple[float, float] = (1.0, 4.0),
) -> list[np.ndarray]:
    """Return demand series that are mostly zeros.

    A sale happens in a month with probability 1 / gap, and its size is one plus a
    Poisson count. Each series draws its own gap and size, on a log scale.
    """
    gen = rng("intermittent", *names)
    out = []
    for _ in range(n_series):
        gap = np.exp(gen.uniform(*np.log(mean_gap)))
        size = np.exp(gen.uniform(*np.log(mean_size)))
        sold = gen.random(n) < 1.0 / gap
        out.append(np.where(sold, 1 + gen.poisson(size - 1, n), 0).astype(float))
    return out
