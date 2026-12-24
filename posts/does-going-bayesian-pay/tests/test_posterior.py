"""The Bayesian linear models, against brute-force integration in two dimensions.

With two coefficients the posterior can be summed on a fine grid, so each sampler is
compared with numbers that no sampler produced.
"""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from bayespay import penalised as P  # noqa: E402
from bayespay import posterior as B  # noqa: E402
from bayespay.data import LOADERS  # noqa: E402
from bayespay.mode import posterior_mode  # noqa: E402
from bayespay.splits import make_folds, outer_splits  # noqa: E402

T = np.exp(np.linspace(np.log(1e-4), np.log(1e4), 600))  # prior scales to sum over


def toy(binary, l1, seed=5, n=40):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 2)) @ np.array([[1.0, 0.6], [0.0, 0.8]])
    eta = 0.5 + 0.9 * X[:, 0] - 0.3 * X[:, 1]
    if binary:
        y = (rng.random(n) < expit(eta)).astype(float)
    else:
        y = 3 + 2 * (eta + rng.normal(size=n))
    folds = make_folds(y, np.arange(n), 10, rng, binary)
    fit = P.fit_linear(X, y, folds, binary, False, l1)
    fit.lam = 4.0  # strong enough for the prior to matter
    return fit, rng.normal(size=(6, 2))


def coefficient_grid(half=2.5, m=400):
    """An even count, so no point sits on zero, where a learned prior is infinite."""
    g = np.linspace(-half, half, m)
    b1, b2 = np.meshgrid(g, g, indexing="ij")
    return b1, b2, np.abs(b1) + np.abs(b2), b1**2 + b2**2


def rss_grid(fit, b1, b2):
    G, c = fit.Z.T @ fit.Z, fit.Z.T @ fit.z
    quad = G[0, 0] * b1**2 + 2 * G[0, 1] * b1 * b2 + G[1, 1] * b2**2
    return fit.z @ fit.z - 2 * (c[0] * b1 + c[1] * b2) + quad


def normalise(logp):
    w = np.exp(logp - logp.max())
    return w / w.sum()


def numeric_weights(fit, l1, learned):
    """Posterior weight of each grid point, with the noise variance integrated out."""
    b1, b2, size, sq = coefficient_grid()
    n, p, rss = len(fit.z), 2, rss_grid(fit, b1, b2)
    if not learned:
        power, bend = (((n - 1) / 2 + p), 2 * fit.lam * size) if l1 else (
            (n - 1 + p) / 2, fit.lam * sq
        )  # fmt: skip
        return b1, b2, normalise(-power * np.log(rss + bend))
    s = np.exp(np.linspace(np.log(0.3), np.log(4), 90))  # the noise sd
    total = np.zeros_like(rss)
    top = -(n - 1) * np.log(0.9) - rss.min() / (2 * 0.81)
    for si in s:  # p(sigma^2) / sigma^2 is uniform on the log scale
        like = -(n - 1) * np.log(si) - rss / (2 * si**2) - top
        r = size / si if l1 else np.sqrt(sq) / si
        total += np.exp(like + scale_prior(r, p, l1) - p * np.log(si))
    return b1, b2, total / total.sum()


def scale_prior(r, p, l1, binary=False):
    """log p(b) at size r, with the prior scale t summed out."""
    table_r = np.exp(np.linspace(np.log(1e-6), np.log(1e3), 1500))
    kernel = table_r[:, None] / T if l1 else 0.5 * (table_r[:, None] / T) ** 2
    # the log-spaced grid contributes a factor t
    w = T ** (1.0 - p) * (np.exp(-(T**2) / 12.5) if binary else 1 / (1 + T**2))
    table = np.log((np.exp(-kernel) * w).sum(1))
    return np.interp(np.log(np.maximum(r, 1e-6)), np.log(table_r), table)


@pytest.mark.parametrize("l1", [True, False])
def test_numeric_matched_prior(l1):
    fit, X_new = toy(False, l1)
    b1, b2, w = numeric_weights(fit, l1, learned=False)
    Zn = fit.prep(X_new)
    mean = np.array([(w * b1).sum(), (w * b2).sum()])
    exact = fit.centre + fit.scale * Zn @ mean
    pred = B.lasso(fit, X_new, False, 1) if l1 else B.ridge_matched(fit, X_new)
    np.testing.assert_allclose(pred.mean, exact, atol=0.02 * fit.scale)
    if l1:
        b, s2 = B.lasso_posterior(fit, False, seed=2, keep=20_000)
        sd = np.sqrt([(w * (g - m) ** 2).sum() for g, m in zip((b1, b2), mean)])
        np.testing.assert_allclose(b.reshape(-1, 2).std(0), sd, rtol=0.03)
        rss = rss_grid(fit, b1, b2)
        size = np.abs(b1) + np.abs(b2)
        a = (len(fit.z) - 1) / 2 + 2
        s2_exact = (w * (rss / 2 + fit.lam * size) / (a - 1)).sum()
        np.testing.assert_allclose(s2.mean(), s2_exact, rtol=0.02)
        assert B.split_rhat(b).max() < 1.01


@pytest.mark.parametrize("l1", [True, False])
def test_numeric_learned_prior(l1):
    fit, X_new = toy(False, l1)
    b1, b2, w = numeric_weights(fit, l1, learned=True)
    mean = np.array([(w * b1).sum(), (w * b2).sum()])
    exact = fit.centre + fit.scale * fit.prep(X_new) @ mean
    pred = B.lasso(fit, X_new, True, 1) if l1 else B.ridge_learned(fit, X_new, 1)
    np.testing.assert_allclose(pred.mean, exact, atol=0.02 * fit.scale)


def test_ridge_spread_matches_simulation():
    """The closed-form predictive spread, against drawing every unknown in turn."""
    fit, X_new = toy(False, False)
    rng = np.random.default_rng(0)
    n, m = len(fit.z), 400_000
    A = fit.Z.T @ fit.Z + fit.lam * np.eye(2)
    b = np.linalg.solve(A, fit.Z.T @ fit.z)
    ss = fit.z @ fit.z - fit.z @ fit.Z @ b
    s2 = ss / rng.chisquare(n - 1, m)
    L = np.linalg.cholesky(np.linalg.inv(A))
    sd = np.sqrt(s2)[:, None]
    beta = b + sd * (rng.normal(size=(m, 2)) @ L.T)
    level = sd[:, 0] / np.sqrt(n) * rng.normal(size=m)
    pred = B.ridge_matched(fit, X_new)
    for i, z in enumerate(fit.prep(X_new)):
        y = fit.centre + fit.scale * (level + beta @ z + sd[:, 0] * rng.normal(size=m))
        for q in (1 / 11, 0.5, 0.95):
            assert abs(np.quantile(y, q) - pred.quantile(q)[i]) < 0.01 * fit.scale


def test_polya_gamma_draws_at_large_inputs():
    """The package's default method is off by a factor of 60 or more at 200."""
    rng = np.random.default_rng(0)
    eta = np.repeat([0.5, 5.0, 50.0, 200.0, 800.0], 100_000)
    out = np.empty(len(eta))
    B._draw_omega(rng, eta, out)
    got = out.reshape(5, -1).mean(1)
    z = eta.reshape(5, -1)[:, 0]
    np.testing.assert_allclose(got, np.tanh(z / 2) / (2 * z), rtol=0.01)


@pytest.mark.parametrize("l1", [True, False])
@pytest.mark.parametrize("learned", [True, False])
def test_binary_posterior(l1, learned):
    fit, X_new = toy(True, l1)
    b1, b2, size, sq = coefficient_grid(half=3.0, m=260)
    r = size if l1 else np.sqrt(sq)
    if learned:
        prior = scale_prior(r, 2, l1, binary=True)
    else:
        prior = -fit.lam * size if l1 else -0.5 * fit.lam * sq
    levels = np.linspace(-2.5, 4.0, 90)
    slope = np.tensordot(fit.Z, np.stack([b1, b2]), 1)  # row, grid, grid
    logp = np.empty((len(levels),) + b1.shape)
    for k, b0 in enumerate(levels):
        eta = b0 + slope
        logp[k] = (fit.z[:, None, None] * eta - np.logaddexp(0, eta)).sum(0) + prior
        logp[k] -= b0**2 / 200 if learned else 0.0
    w = normalise(logp)
    exact = []
    for z in fit.prep(X_new):
        eta = z[0] * b1 + z[1] * b2
        exact.append(sum((w[k] * expit(b0 + eta)).sum() for k, b0 in enumerate(levels)))
    got = B.logistic(fit, X_new, l1, learned, seed=3).mean
    np.testing.assert_allclose(got, exact, atol=0.01)


@pytest.mark.parametrize("name", list(LOADERS))
@pytest.mark.parametrize("l1", [True, False])
def test_posterior_mode_is_the_penalised_fit(name, l1):
    """Climb the log posterior on real data and land on the tuned fit."""
    data = LOADERS[name]()
    rows = next(outer_splits(data, 1, 5))[2][:200]
    y = data.y[rows]
    folds = make_folds(
        y, data.groups[rows], P.K_TUNE, np.random.default_rng(0), data.binary
    )
    fit = P.fit_linear(data.X[rows], y, folds, data.binary, data.quadratic, l1)
    level, b = posterior_mode(fit, l1)
    np.testing.assert_allclose(fit.Z @ b, fit.Z @ fit.coef, atol=0.01)
    assert abs(level - fit.intercept) < 0.01
