"""The known-truth worlds: exact best scores, useless columns, and large-sample theory."""

import numpy as np
import pytest
from fit_scaling import glm, metrics, oracle, theory
from fit_scaling.sweeps import Piece


@pytest.mark.parametrize("p", [1, 5, 40])
def test_best_binary_scores_match_a_simulation(p, rng):
    """Quadrature against 200,000 rows scored with the best forecast itself."""
    world = oracle.LinearWorld(size=60)
    x = world.features(200_000, rng)
    y, truth = world.outcomes(x, rng)
    f, best = world.forecast(x[:, :p]), world.best(p)
    assert metrics.expected_log_loss(f, truth) == pytest.approx(
        best["log_loss"], abs=2e-3
    )
    assert metrics.expected_brier(f, truth) == pytest.approx(best["brier"], abs=1e-3)
    assert metrics.roc_auc(f, y) == pytest.approx(best["auc"], abs=4e-3)
    assert metrics.recalibrate(f, y)[1] == pytest.approx(1, abs=0.02)


def test_best_regression_scores_match_a_simulation(rng):
    """The unseen features act as extra noise."""
    world = oracle.LinearWorld("regression", size=50)
    x = world.features(200_000, rng)
    y, _ = world.outcomes(x, rng)
    for p in (1, 8):
        best = world.best(p)
        f, sd = world.forecast(x[:, :p]), np.full(len(y), best["rmse"])
        assert np.mean((f - y) ** 2) == pytest.approx(best["mse"], rel=0.01)
        assert metrics.crps_gaussian(f, sd, y) == pytest.approx(best["crps"], rel=0.01)
        assert metrics.gaussian_log_score(f, sd, y) == pytest.approx(
            best["log_score"], abs=0.01
        )


def test_more_real_features_never_hurt_the_best_forecast():
    """The reference line falls as p grows."""
    world = oracle.LinearWorld()
    losses = [world.best(p)["log_loss"] for p in (1, 2, 5, 10, 100, 1000, 4000)]
    assert (np.diff(losses) < 0).all()


def test_nobody_beats_the_bumps(rng):
    """The averaged best score of the curved world agrees with a fresh sample."""
    world = oracle.BumpWorld()
    x = world.features(100_000, rng)
    _, truth = world.outcomes(x, rng)
    best = world.best(5)["log_loss"]
    assert metrics.expected_log_loss(truth, truth) == pytest.approx(best, abs=4e-3)
    assert world.best(4) == {}


def test_twin_outcomes_follow_their_teacher(rng):
    """Redrawn labels have the stated chances, for two classes and for more."""
    base = rng.normal(size=(100_000, 2))
    two = oracle.Twin("binary", lambda x: 1 / (1 + np.exp(-x[:, 0])))
    y, truth = two.outcomes(base, rng)
    assert metrics.recalibrate(truth, y)[1] == pytest.approx(1, abs=0.03)
    three = oracle.Twin("classes", lambda x: np.tile([0.2, 0.5, 0.3], (len(x), 1)))
    y, truth = three.outcomes(base, rng)
    np.testing.assert_allclose(np.bincount(y) / len(y), [0.2, 0.5, 0.3], atol=0.01)
    assert three.best(truth)["accuracy"] == pytest.approx(0.5)


@pytest.mark.parametrize("dataset", ["ff-direction", "ff-forecast"])
def test_redrawn_returns_know_their_best_forecast(returns, dataset):
    """The reference line is the true forecast, scored on the months the models get."""
    piece = Piece(
        dataset,
        0,
        (6, 20),
        path="noise",
        labels="twin",
        schemes=("expanding",),
    )
    draw = returns.make_draw(piece)
    truth, y = draw.truth[0][draw.scored], draw.y[0][draw.scored]
    best = draw.best(6)
    if dataset == "ff-direction":
        assert best["log_loss"] == pytest.approx(metrics.log_loss(truth, y))
    else:
        assert best["mse"] == pytest.approx(np.mean((truth - y) ** 2))
        assert truth.var() / y.var() == pytest.approx(0.01, abs=0.005)
    # Without all six predictors nobody can state the truth.
    assert draw.best(5) == {}


# ---- useless columns ---------------------------------------------------------------------------


def test_knockoffs_have_the_right_correlations(rng):
    """Copies look like the originals to each other, and overlap with them by design."""
    world = oracle.LinearWorld(size=4)
    x, sigma = world.features(200_000, rng), world.covariance(4)
    fake = oracle.knockoffs(x, sigma, 2, rng)
    both = np.corrcoef(np.hstack([x, fake]).T)
    gap = 0.999 * np.linalg.eigvalsh(sigma)[0]
    cross = sigma - gap * np.eye(4)
    np.testing.assert_allclose(both[4:8, 4:8], sigma, atol=0.01)
    np.testing.assert_allclose(both[8:, 8:], sigma, atol=0.01)
    np.testing.assert_allclose(both[:4, 4:8], cross, atol=0.01)
    np.testing.assert_allclose(both[4:8, 8:], cross, atol=0.01)


@pytest.mark.parametrize("kind", ["gaussian", "uniform", "permuted", "knockoff"])
def test_noise_says_nothing_given_the_real_features(kind, rng):
    """With the real features in the model, every noise coefficient is about zero."""
    world = oracle.LinearWorld("regression", size=3)
    x = world.features(100_000, rng)
    y, _ = world.outcomes(x, rng)
    noise = oracle.noise_columns(kind, x, 6, rng, world.covariance(3))
    assert noise.shape == (100_000, 6)
    np.testing.assert_allclose(noise.mean(axis=0), 0, atol=0.02)
    np.testing.assert_allclose(noise.std(axis=0), 1, atol=0.02)
    weights = np.linalg.lstsq(np.hstack([x, noise]), y, rcond=None)[0]
    np.testing.assert_allclose(weights[:3], world.beta, atol=0.03)
    np.testing.assert_allclose(weights[3:], 0, atol=0.03)


# ---- theory --------------------------------------------------------------------------------------


@pytest.mark.parametrize("p", [50, 250, 700])
def test_linear_theory_matches_simulation(p, rng):
    """Least squares on both sides of p = n: test error and slope."""
    n, reps = 400, 12
    weights = np.append(np.full(5, 0.6), np.zeros(p - 5))
    expected = theory.linear_theory(np.ones(p), weights, 1.0, n - 1)
    errors, slopes = [], []
    for _ in range(reps):
        x = rng.normal(size=(n + 2000, p))
        y = x @ weights + rng.normal(size=len(x))
        f = glm.least_squares(x[:n], y[:n]).predict(x[n:])
        errors.append(np.mean((f - y[n:]) ** 2))
        slopes.append(metrics.mincer_zarnowitz(f, y[n:])[1])
    assert np.mean(errors) == pytest.approx(expected["mse"], rel=0.08)
    assert np.mean(slopes) == pytest.approx(expected["slope"], abs=0.05)


def test_logistic_theory_matches_simulation(rng):
    """Maximum likelihood at one feature for every five rows."""
    n, p, gamma = 1000, 200, 1.4
    expected = theory.logistic_theory(p / n, gamma**2)
    losses, slopes = [], []
    for _ in range(8):
        x = rng.normal(size=(n + 4000, p))
        truth = oracle.expit(gamma * x[:, :4].sum(axis=1) / 2)
        y = (rng.random(len(x)) < truth).astype(int)
        f = glm.logistic(x[:n], y[:n]).predict(x[n:])
        losses.append(metrics.expected_log_loss(f, truth[n:]))
        slopes.append(metrics.recalibrate(f, y[n:])[1])
    assert np.mean(losses) == pytest.approx(expected["log_loss"], rel=0.05)
    assert np.mean(slopes) == pytest.approx(expected["slope"], abs=0.04)


def test_separation_happens_where_it_should(rng):
    """Below the predicted share few samples separate, above it nearly all do."""
    n, gamma = 600, 1.4
    share = theory.separation_share(gamma**2)
    separated = {}
    for side, p in (("below", int(0.85 * share * n)), ("above", int(1.15 * share * n))):
        count = 0
        for _ in range(8):
            x = rng.normal(size=(n, p))
            y = (rng.random(n) < oracle.expit(gamma * x[:, 0])).astype(int)
            f = glm.logistic(x, y).predict(x)
            count += int(((f > 0.5) == (y == 1)).all())
        separated[side] = count
    assert separated["below"] <= 1
    assert separated["above"] >= 7


def test_without_signal_half_is_enough():
    """Cover (1965): random labels separate once p passes n / 2."""
    assert theory.separation_share(1e-12) == pytest.approx(0.5, abs=1e-3)
