"""The hand-written solvers against scikit-learn, exact refits, ArviZ and theory."""

import numpy as np
import pytest
from fit_scaling import criteria, glm, models
from scipy.special import expit, softmax
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge

SMALL = models.Size(trees=20, rounds=15, epochs=60, hidden=8, draws=400)


@pytest.fixture(params=[8, 60, 300], ids=["p=8", "p=60", "p=300"])
def problem(request, rng):
    """150 rows with fewer, almost as many, and more columns than rows."""
    x = rng.normal(size=(150, request.param))
    eta = x[:, :5] @ np.array([1.0, -0.8, 0.6, 0.4, 0.2])
    y = (rng.random(150) < expit(eta)).astype(int)
    return x, y, eta + rng.normal(size=150), rng.normal(size=(40, request.param))


# ---- solvers -----------------------------------------------------------------------------


def test_logistic_ridge_matches_scikit_learn(problem):
    """The same penalty gives the same chances on new rows."""
    x, y, _, new = problem
    ours = glm.logistic_path(x, y, np.array([3.0]))[0]
    theirs = LogisticRegression(alpha=3.0, tol=1e-10, max_iter=5000).fit(x, y)
    np.testing.assert_allclose(
        ours.predict(new), theirs.predict_proba(new)[:, 1], atol=1e-5
    )


def test_softmax_ridge_matches_scikit_learn(rng):
    """Four classes."""
    x, new = rng.normal(size=(200, 12)), rng.normal(size=(50, 12))
    y = softmax(x @ rng.normal(size=(12, 4)), axis=1).argmax(axis=1)
    ours = glm.softmax_path(x, y, 4, np.array([2.0]), tolerance=1e-14)[0]
    theirs = LogisticRegression(alpha=2.0, tol=1e-10, max_iter=5000).fit(x, y)
    np.testing.assert_allclose(ours.predict(new), theirs.predict_proba(new), atol=1e-4)


def test_ridge_and_least_squares_match_scikit_learn(problem):
    """Including the smallest-norm solution when there are more columns than rows."""
    x, _, y, new = problem
    ours = glm.linear_path(x, y, np.array([4.0]))[0]
    theirs = Ridge(alpha=4.0, solver="svd").fit(x, y)
    np.testing.assert_allclose(ours.predict(new), theirs.predict(new), atol=1e-8)
    ours, theirs = glm.least_squares(x, y), LinearRegression().fit(x, y)
    np.testing.assert_allclose(ours.predict(new), theirs.predict(new), atol=1e-6)


def test_leave_one_out_shortcuts_match_refits(problem):
    """Exact for squared error; good to 0.01 nats for the log loss."""
    x, y, z, _ = problem
    n, lam = len(y), np.array([15.0])
    line, curve = glm.linear_path(x, z, lam)[0], glm.logistic_path(x, y, lam)[0]
    squared, logs = [], []
    for i in range(n):
        rest, row = np.arange(n) != i, x[i : i + 1]
        squared.append(
            (z[i] - glm.linear_path(x[rest], z[rest], lam)[0].predict(row)) ** 2
        )
        chance = glm.logistic_path(x[rest], y[rest], lam)[0].predict(row)
        logs.append(-np.log(chance if y[i] else 1 - chance))
    assert line.left_out == pytest.approx(np.mean(squared), rel=1e-8)
    assert curve.left_out == pytest.approx(np.mean(logs), abs=0.01)


def test_effective_parameters(problem, rng):
    """The trace of the smoother: p + 1 without a penalty, less with one."""
    x, _, y, _ = problem
    n, p = x.shape
    assert glm.least_squares(x, y).d == pytest.approx(min(p + 1, n))
    fitted = glm.linear_path(x, y, np.array([20.0]))[0]
    centred = x - x.mean(axis=0)
    inner = centred.T @ centred
    trace = 1 + np.trace(np.linalg.solve(inner + 20 * np.eye(p), inner))
    assert fitted.d == pytest.approx(trace)
    assert fitted.hat.sum() == pytest.approx(trace)


def test_softmax_effective_parameters(rng):
    """The random estimate agrees with the exact trace of a small problem."""
    x = rng.normal(size=(250, 6))
    y = softmax(x @ rng.normal(size=(6, 3)), axis=1).argmax(axis=1)
    fitted = glm.softmax_path(x, y, 3, np.array([5.0]))[0]
    z = np.column_stack([np.ones(250), fitted.space.train])
    f = fitted.predict(x)
    inner = np.zeros((21, 21))
    for a in range(3):
        for b in range(3):
            w = f[:, a] * ((a == b) - f[:, b])
            inner[a * 7 : (a + 1) * 7, b * 7 : (b + 1) * 7] = (z * w[:, None]).T @ z
    penalty = np.tile(np.append(1e-6, np.full(6, 5.0)), 3)
    exact = np.trace(np.linalg.solve(inner + np.diag(penalty), inner))
    assert glm.softmax_d(fitted, rng, probes=400) == pytest.approx(exact, rel=0.03)


# ---- criteria --------------------------------------------------------------------------------


def test_criteria_are_the_textbook_ones_per_row(rng):
    """AIC / 2n and friends, from the usual formulas on the deviance scale."""
    n, d, loss = 200, 13, 0.61
    likelihood = -n * loss
    aic = -2 * likelihood + 2 * d
    assert criteria.aic(loss, d, n) == pytest.approx(aic / (2 * n))
    corrected = aic + 2 * d * (d + 1) / (n - d - 1)
    assert criteria.aicc(loss, d, n) == pytest.approx(corrected / (2 * n))
    bic = -2 * likelihood + d * np.log(n)
    assert criteria.bic(loss, d, n) == pytest.approx(bic / (2 * n))
    assert criteria.aicc(loss, n - 1, n) == np.inf


def test_bigger_models_pay_more():
    """At equal fit, every criterion prefers fewer parameters; small n costs extra."""
    for d in range(1, 90):
        for charge in (criteria.aic, criteria.aicc, criteria.bic):
            assert charge(0.5, d + 1, 100) > charge(0.5, d, 100)
        assert criteria.aicc(0.5, d, 100) > criteria.aic(0.5, d, 100)


@pytest.mark.parametrize("task", ["binary", "classes", "regression"])
def test_columns_that_repeat_others_are_not_parameters(task, rng):
    """A copy, a sum and a constant change neither the fit nor what any criterion charges."""
    x = rng.normal(size=(150, 4))
    more = np.column_stack([x, x[:, 0], x[:, 1] + x[:, 2], np.ones(150)])
    score = x[:, 0] + rng.normal(size=150)
    y, classes = {
        "binary": ((score > 0).astype(int), 2),
        "classes": (np.digitize(score, [-0.7, 0.7]), 3),
        "regression": (score, 2),
    }[task]
    lean, wide = (
        models.fit("mle", task, z, y, 0, SMALL, classes).facts for z in (x, more)
    )
    assert lean["d"] == pytest.approx(
        5 * (classes - 1)
    )  # four weights and an intercept
    for name in ("d", "aic", "aicc", "bic"):
        assert wide[name] == pytest.approx(lean[name], rel=1e-4), name


def test_mallows_cp_is_unbiased_for_fresh_outcomes(rng):
    """Averaged over many samples, Cp equals the error on new outcomes at the same rows."""
    x, noise = rng.normal(size=(60, 10)), 2.0
    mean = x @ np.linspace(1, 0.1, 10)
    guess, truth = [], []
    for _ in range(3000):
        y, fresh = (mean + np.sqrt(noise) * rng.normal(size=60) for _ in range(2))
        fitted = glm.least_squares(x[:, :6], y)
        guess.append(criteria.mallows_cp(fitted.rss / 60, noise, fitted.d, 60))
        truth.append(np.mean((fresh - fitted.fitted) ** 2))
    assert np.mean(guess) == pytest.approx(np.mean(truth), rel=0.02)


def test_waic_and_loo_match_arviz(rng):
    """The same numbers as the reference implementation, k-hat included."""
    arviz = pytest.importorskip("arviz")
    x = rng.normal(size=(80, 30))
    y = (rng.random(80) < expit(x[:, 0])).astype(int)
    draws = glm.bayes_logistic(x, y, rng, 1200).draws
    idata = arviz.from_dict(
        {
            "posterior": {"mu": np.zeros((4, 300))},
            "log_likelihood": {"y": draws.reshape(4, 300, 80)},
        }
    )
    theirs = arviz.loo(idata, pointwise=True, reff=1.0)
    ours = criteria.psis_loo(draws)
    assert ours["loo"] == pytest.approx(-float(theirs.elpd) / 80, abs=1e-8)
    np.testing.assert_allclose(ours["khat"], np.asarray(theirs.pareto_k), atol=1e-6)


def test_loo_tracks_exact_refits(rng):
    """PSIS-LOO of a Bayesian linear regression against 60 honest refits."""
    x = rng.normal(size=(60, 5))
    y = x[:, 0] + rng.normal(size=60)
    found = glm.bayes_linear(x, y, rng, draws=4000)
    ours = criteria.psis_loo(found.draws)
    exact = []
    for i in range(60):
        rest = np.arange(60) != i
        path = glm.bayes_linear(x[rest], y[rest], rng, draws=10)
        mean, sd = path.predict(x[i : i + 1])
        exact.append(
            0.5 * np.log(2 * np.pi * sd[0] ** 2)
            + (y[i] - mean[0]) ** 2 / sd[0] ** 2 / 2
        )
    assert ours["khat_bad"] == 0
    assert ours["loo"] == pytest.approx(np.mean(exact), abs=0.03)


# ---- the six families behind one interface ------------------------------------------------------


@pytest.mark.parametrize("family", list(models.FAMILIES))
@pytest.mark.parametrize("task", ["binary", "classes", "regression"])
def test_every_family_fits_every_task(family, task, rng):
    """Chances add up to one, spreads are positive, and a rerun gives the same numbers."""
    if (family, task) == ("bayes", "classes"):
        pytest.skip("no normal approximation for many classes")
    x, new = rng.normal(size=(120, 6)), rng.normal(size=(30, 6))
    y = x[:, 0] + rng.normal(size=120)
    if task == "binary":
        y = (y > 0).astype(int)
    elif task == "classes":
        y = np.digitize(y, [-0.7, 0.7])
    classes = 3 if task == "classes" else 2
    first, again = (
        models.fit(family, task, x, y, 11, SMALL, classes).predict(new)
        for _ in range(2)
    )
    if task == "regression":
        mean, sd = first
        assert mean.shape == sd.shape == (30,)
        assert (sd > 0).all()
        np.testing.assert_array_equal(mean, again[0])
        assert np.corrcoef(mean, new[:, 0])[0, 1] > 0.6
        return
    np.testing.assert_array_equal(first, again)
    if task == "classes":
        np.testing.assert_allclose(first.sum(axis=1), 1, atol=1e-6)
    assert first.min() >= 0
    assert first.max() <= 1


def test_a_perfect_fit_has_no_likelihood_criterion(rng):
    """Least squares through every row: zero spread, and no AIC."""
    x, y = rng.normal(size=(30, 50)), rng.normal(size=30)
    fitted = models.fit("mle", "regression", x, y, 0, SMALL)
    assert "aic" not in fitted.facts
    assert (fitted.predict(x)[1] == 0).all()
    np.testing.assert_allclose(fitted.predict(x)[0], y, atol=1e-8)
